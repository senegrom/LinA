"""Sign classifier v4: classifier v3 fine-tuned for photographs by cross-view distillation.

Why. With the true boxes of the held-out documents, v3 names 85 % of the signs on drawings but 69 % on photographs.
The gap is not resolution: photo accuracy is flat across box sizes (62-70 % by quartile). Nor is it only rare classes:
it is 10-30 points in every frequency band. On 1,535 held-out signs seen in both views, the drawing is right and the
photograph wrong 317 times, and the reverse happens 46 times.

The photograph and the drawing of a tablet carry the same boxes in the same order in the image maps (1,448 of the 1,480
documents that have both), so every training sign seen in both views gives a pair. v4 starts from v3's weights and
fine-tunes on Linear A (lineara.xyz + SigLA) with:
  * v3's supervised loss (label smoothing 0.1, mixup 0.2), with photographs drawn twice as often;
  * photo-style augmentation (a smooth illumination field, gamma, reduced contrast, surface texture, sensor noise, then
    autocontrast as at reading time) on 60 % of drawing crops and 30 % of photograph crops;
  * cross-view distillation on pairs. Frozen v3 reads the drawing (evaluation window); the student must reproduce that
    distribution (temperature 2) when it reads the photograph (training window). The photograph's label also enters
    with weight 0.5.
`--no-kd` trains the same schedule, pairs and photo-label term included, without the distillation term: the ablation.

Selection is on the lineara.xyz val split, as for v3 (mean of photo and drawing top-1); the epoch-0 score (v3 itself)
is recorded, so a run that never beats v3 says so. The test split is scored once, for v3 and for the chosen state,
with the true boxes, and on its paired signs.
Usage: train_classifier_v4.py [EPOCHS] [--no-kd].
Outputs: models/cls_v4.pt (--no-kd: cls_v4_nokd.pt), results/classifier_v4_results.json (classifier_v4_nokd_...).
"""
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, ImageOps

from config import WORK
from train_classifier import CTX, build_model
from train_classifier_v2 import EXCLUDE, load_index
from train_classifier_v3 import (ARCH, BATCH, CACHE, CANVAS, EVAL_MARGIN, SIZE, Split, _u, context_canvas, evaluate,
                                 windows)

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
EPOCHS = int(ARGS[0]) if ARGS and ARGS[0].isdigit() else 12
KD = "--no-kd" not in sys.argv
TAG = "v4" if KD else "v4_nokd"
LR, WD = 5e-5, 0.05
MIXUP = 0.2
PHOTO_WEIGHT = 2.0
P_AUG_DRAWING, P_AUG_PHOTO = 0.6, 0.3
KD_T, KD_WEIGHT, PAIR_LABEL_WEIGHT, PAIR_BATCH = 2.0, 1.0, 0.5, 48
SEED = 714


# ----------------------------------------------------------------------------- canvases with image key and position

def build_store(name: str, specs) -> dict:
    """v3's canvas store for one split, with each row's image key, box position and document recorded (for pairing).
    The metadata is written last, next to the canvases, and marks the store complete; a rerun reuses it."""
    CACHE.mkdir(parents=True, exist_ok=True)
    path, meta_path = CACHE / f"v4_{name}.npy", CACHE / f"v4_{name}.meta.json"
    if path.exists() and meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta["box"] = np.asarray(meta["box"], np.float32)
        return meta
    todo = []
    for images, source, splits in specs:
        for key, im in images.items():
            if im["split"] not in splits:
                continue
            boxes = [(pos, b) for pos, b in enumerate(im["boxes"])
                     if b[4] not in EXCLUDE and b[2] - b[0] >= 3 and b[3] - b[1] >= 3]
            if boxes:
                todo.append((key, im, source, boxes))
    n = sum(len(b) for *_, b in todo)
    mm = np.lib.format.open_memmap(path, mode="w+", dtype=np.uint8, shape=(max(n, 1), CANVAS, CANVAS))
    meta = {"path": str(path), "box": [], "label": [], "kind": [], "source": [], "key": [], "pos": [], "doc": []}
    i = 0
    for key, im, source, boxes in todo:
        try:
            gray = ImageOps.grayscale(Image.open(im["path"]))
        except OSError:
            continue
        for pos, b in boxes:
            arr, cb = context_canvas(gray, b[:4])
            mm[i] = arr
            meta["box"].append([float(v) for v in cb])
            meta["label"].append(b[4]); meta["kind"].append(im["kind"]); meta["source"].append(source)
            meta["key"].append(key); meta["pos"].append(pos); meta["doc"].append(im.get("doc", ""))
            i += 1
    mm.flush()
    del mm
    meta["n"] = i
    meta_path.write_text(json.dumps(meta), encoding="utf-8")
    meta["box"] = np.asarray(meta["box"], np.float32)
    return meta


def pairs_of(meta: dict) -> np.ndarray:
    """(photograph row, drawing row) for signs seen in both views: documents with exactly one lineara.xyz photograph
    and one drawing whose kept boxes carry the same label sequence, paired by position."""
    by_doc = defaultdict(lambda: defaultdict(list))
    kind_of = {}
    for i in range(meta["n"]):
        if meta["source"][i] == "lineara":
            by_doc[meta["doc"][i]][meta["key"][i]].append((meta["pos"][i], i))
            kind_of[meta["key"][i]] = meta["kind"][i]
    out = []
    for keys in by_doc.values():
        ph = [k for k in keys if kind_of[k] == "photo"]
        dr = [k for k in keys if kind_of[k] == "drawing"]
        if len(ph) != 1 or len(dr) != 1:
            continue
        p = [i for _, i in sorted(keys[ph[0]])]
        d = [i for _, i in sorted(keys[dr[0]])]
        if [meta["label"][i] for i in p] == [meta["label"][i] for i in d]:
            out += list(zip(p, d))
    return np.asarray(out, dtype=np.int64).reshape(-1, 2)


# ----------------------------------------------------------------------------- photo-style augmentation (GPU)

def photo_aug(x: torch.Tensor, apply: torch.Tensor) -> torch.Tensor:
    """x: windows() output (B, 3, SIZE, SIZE), normalised; apply: (B,) bool. Makes the selected crops look more like
    photographs of clay: a smooth illumination field, gamma, reduced contrast, surface texture and sensor noise, then
    the reading-time autocontrast (1 % cutoff) again."""
    if not bool(apply.any()):
        return x
    B, dev = x.shape[0], x.device
    y = (x[:, :1].float() * 0.25 + 0.5).clamp(0, 1)
    field = F.interpolate(torch.empty(B, 1, 3, 3, device=dev).uniform_(0.7, 1.15), size=(SIZE, SIZE), mode="bicubic",
                          align_corners=False)
    y = (y * field).clamp(1e-4, 1)
    y = y ** torch.exp(_u(B, math.log(0.7), math.log(1.5), dev)).view(B, 1, 1, 1)
    mean = y.mean(dim=(1, 2, 3), keepdim=True)
    y = mean + (y - mean) * _u(B, 0.45, 1.0, dev).view(B, 1, 1, 1)
    tex = F.interpolate(torch.randn(B, 1, 24, 24, device=dev), size=(SIZE, SIZE), mode="bilinear", align_corners=False)
    y = y + tex * _u(B, 0.0, 0.06, dev).view(B, 1, 1, 1)
    y = y + torch.randn_like(y) * _u(B, 0.0, 0.04, dev).view(B, 1, 1, 1)
    flat = y.flatten(1)
    lo = torch.quantile(flat, 0.01, dim=1).view(B, 1, 1, 1)
    hi = torch.quantile(flat, 0.99, dim=1).view(B, 1, 1, 1)
    y = ((y - lo) / (hi - lo).clamp_min(1 / 255)).clamp(0, 1)
    y = ((y - 0.5) / 0.25).expand(-1, 3, -1, -1)
    return torch.where(apply.view(B, 1, 1, 1), y, x.float()).contiguous(memory_format=torch.channels_last)


# ----------------------------------------------------------------------------- evaluation on paired signs

@torch.no_grad()
def predictions(model, split: Split, mask) -> np.ndarray:
    model.eval()
    out = []
    for s in range(0, len(split), 128):
        x, _ = split.batch(np.arange(s, min(s + 128, len(split))), False)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = model(x).float()
        lg[:, ~mask.to(lg.device)] = -1e9
        out.append(lg.argmax(1).cpu())
    return torch.cat(out).numpy()


def paired_counts(pred: np.ndarray, split: Split, pairs: np.ndarray) -> dict:
    ok = pred == split.y.cpu().numpy()
    p, d = ok[pairs[:, 0]], ok[pairs[:, 1]]
    return {"pairs": int(len(pairs)), "both": int((p & d).sum()), "photo_only": int((p & ~d).sum()),
            "drawing_only": int((~p & d).sum()), "neither": int((~p & ~d).sum())}


# ----------------------------------------------------------------------------- training

def main():
    random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)
    t0 = time.time()
    la, sg = load_index("index.json"), load_index("index_sigla.json")
    tr = build_store("train", [(la, "lineara", {"train"}), (sg, "sigla", {"train"})])
    va = build_store("val", [(la, "lineara", {"val"})])
    te = build_store("test", [(la, "lineara", {"test"})])
    ck = torch.load(WORK / "models" / "cls_v3.pt", map_location="cpu", weights_only=False)
    classes = ck["classes"]
    cidx = {c: i for i, c in enumerate(classes)}
    mask = torch.tensor(ck["la_mask"])
    device = torch.device("cuda")
    train, val, test = Split(tr, cidx, device), Split(va, cidx, device), Split(te, cidx, device)
    pairs, test_pairs = pairs_of(tr), pairs_of(te)
    is_photo = torch.tensor([k == "photo" for k in train.kind], device=device)
    src = Counter(tr["source"])
    print(f"[{TAG}] canvases: train {len(train)} (lineara {src['lineara']}, sigla {src['sigla']}; photos "
          f"{int(is_photo.sum())}), val {len(val)}, test {len(test)}; training pairs {len(pairs)}, test pairs "
          f"{len(test_pairs)}; {time.time() - t0:.0f}s", flush=True)

    def load(state):
        m = build_model(len(classes), ARCH, pretrained=False)
        m.load_state_dict(state)
        return m.to(device).to(memory_format=torch.channels_last)

    teacher = load(ck["state_dict"]).eval()
    for p in teacher.parameters():
        p.requires_grad_(False)
    model = load(ck["state_dict"])
    base_val = evaluate(model, val, mask)
    base_score = (base_val["photo"]["top1"] + base_val["drawing"]["top1"]) / 2
    print(f"[{TAG}] epoch 0 (v3) val top1 photo {base_val['photo']['top1']:.3f} drawing "
          f"{base_val['drawing']['top1']:.3f}", flush=True)
    counts = Counter(train.y.tolist())
    w = torch.tensor([(PHOTO_WEIGHT if ph else 1.0) / counts[c] ** 0.5
                      for c, ph in zip(train.y.tolist(), is_photo.tolist())], dtype=torch.float64)
    steps = len(train) // BATCH
    opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=WD)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=EPOCHS * steps, pct_start=0.1)
    crit = nn.CrossEntropyLoss(label_smoothing=0.1)
    keep = mask.to(device)
    best, best_state, best_epoch, hist = base_score, None, 0, []
    for ep in range(EPOCHS):
        model.train()
        draw = torch.multinomial(w, steps * BATCH, replacement=True).numpy()
        sums = defaultdict(float)
        for b in range(steps):
            pos = draw[b * BATCH:(b + 1) * BATCH]
            x, y = train.batch(pos, True)
            ph = is_photo[torch.from_numpy(pos).to(device)]
            p_aug = torch.where(ph, torch.full_like(ph, P_AUG_PHOTO, dtype=torch.float32),
                                torch.full_like(ph, P_AUG_DRAWING, dtype=torch.float32))
            x = photo_aug(x, torch.rand(len(pos), device=device) < p_aug)
            lam = float(np.random.beta(MIXUP, MIXUP))
            perm = torch.randperm(x.shape[0], device=device)
            x = lam * x + (1 - lam) * x[perm]
            pp = pairs[np.random.randint(len(pairs), size=PAIR_BATCH)]
            xp, yp = train.batch(np.ascontiguousarray(pp[:, 0]), True)
            xp = photo_aug(xp, torch.rand(PAIR_BATCH, device=device) < P_AUG_PHOTO)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                out = model(x)
                loss_sup = lam * crit(out, y) + (1 - lam) * crit(out, y[perm])
                zs = model(xp).float()
            loss_pair = crit(zs, yp)
            loss = loss_sup + PAIR_LABEL_WEIGHT * loss_pair
            if KD:
                with torch.no_grad():
                    xd, _ = train.batch(np.ascontiguousarray(pp[:, 1]), False)
                    with torch.autocast("cuda", dtype=torch.bfloat16):
                        zt = teacher(xd).float()
                zt = zt.masked_fill(~keep, -1e4)
                zsm = zs.masked_fill(~keep, -1e4)
                loss_kd = F.kl_div(F.log_softmax(zsm / KD_T, 1), F.softmax(zt / KD_T, 1),
                                   reduction="batchmean") * KD_T ** 2
                loss = loss + KD_WEIGHT * loss_kd
                sums["kd"] += loss_kd.item()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step(); sched.step()
            sums["sup"] += loss_sup.item(); sums["pair"] += loss_pair.item()
        v = evaluate(model, val, mask)
        score = (v["photo"]["top1"] + v["drawing"]["top1"]) / 2
        hist.append({"epoch": ep + 1, "loss": {k: s / steps for k, s in sums.items()}, "val": v})
        print(f"[{TAG}] ep {ep + 1:>2} " + " ".join(f"{k} {s / steps:.3f}" for k, s in sums.items())
              + f" | val top1 photo {v['photo']['top1']:.3f} drawing {v['drawing']['top1']:.3f} top5 photo "
                f"{v['photo']['top5']:.3f} ({time.time() - t0:.0f}s)", flush=True)
        if score > best:
            best, best_epoch = score, ep + 1
            best_state = {k: t.detach().cpu().clone() for k, t in model.state_dict().items()}
    result = {"tag": TAG, "kd": KD, "epochs": EPOCHS, "lr": LR, "photo_weight": PHOTO_WEIGHT,
              "p_aug": {"drawing": P_AUG_DRAWING, "photo": P_AUG_PHOTO},
              "kd_temperature": KD_T, "kd_weight": KD_WEIGHT if KD else 0.0, "pair_label_weight": PAIR_LABEL_WEIGHT,
              "train_crops": len(train), "train_pairs": int(len(pairs)), "val_v3": base_val, "val_v3_score": base_score,
              "best_val_score": best, "best_epoch": best_epoch, "history": hist}
    test_v3 = evaluate(teacher, test, mask)
    result["test_v3"] = test_v3
    result["test_pairs_v3"] = paired_counts(predictions(teacher, test, mask), test, test_pairs)
    if best_state is None:
        print(f"[{TAG}] no epoch beat v3 on val ({base_score:.4f}); no model written", flush=True)
    else:
        model.load_state_dict(best_state)
        tres = evaluate(model, test, mask)
        result["test"] = tres
        result["test_pairs"] = paired_counts(predictions(model, test, mask), test, test_pairs)
        (WORK / "models").mkdir(exist_ok=True)
        torch.save({"state_dict": best_state, "classes": classes, "la_mask": mask.tolist(), "size": SIZE,
                    "arch": ARCH, "canvas": CANVAS, "ctx": CTX, "eval_margin": EVAL_MARGIN, "pipeline": "v3_canvas",
                    "finetuned_from": "cls_v3.pt", "kd": KD}, WORK / "models" / f"cls_{TAG}.pt")
        print(f"[{TAG}] TEST (true boxes) v3 photo {test_v3['photo']['top1']:.3f} drawing "
              f"{test_v3['drawing']['top1']:.3f} -> {TAG} photo {tres['photo']['top1']:.3f} drawing "
              f"{tres['drawing']['top1']:.3f}; pairs v3 {result['test_pairs_v3']} -> {result['test_pairs']}", flush=True)
    (WORK / "results").mkdir(exist_ok=True)
    (WORK / "results" / f"classifier_{TAG}_results.json").write_text(json.dumps(result, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
