"""Sign classifier v3r: v3's recipe (train_classifier_v3.py) with INSCRIBE's relit 3D renders as an extra Linear A
source (INSCRIBE-derived: the renders and every model trained on them stay local; the default reader does not use
them -- see README.md, "Data").

Usage: train_classifier_v3r.py TAG [--src-weight W] [--no-renders] [--epochs E1 E2]
- Train store: lineara.xyz + SigLA + Linear B train canvases as in v3, plus the train split of
  <WORK>/data/index_inscribe.json (build_inscribe.py) unless --no-renders.
- Classes: labels with >= MIN_TRAIN train canvases from the non-render sources, so the renders (one sign under many
  lights) never change the class space and every run on the same indexes shares it.
- Sampling: each canvas is drawn with weight w / views / sqrt(effective class count), where w is --src-weight for
  renders and 1 otherwise, views is a render's number of lights (1 for every other image) and a render canvas counts
  1/views towards its class: each physical sign counts once, however many lights it was rendered under. An epoch has
  as many draws as there are effective canvases.
- Stage 1 uses every source, stage 2 every source but Linear B (the renders stay), as in v3; the best epoch of
  either stage on the lineara.xyz val split (mean of photo and drawing top-1) is kept.
- Test, once at the end, with ground-truth boxes: lineara.xyz test (photo, drawing), and the render test split (the
  held-out tablets KH5 and PH6) reported separately. Per-canvas predictions are saved for paired comparisons.
Outputs: <WORK>/models/cls_v3r_<TAG>.pt, <WORK>/results/classifier_v3r_<TAG>.json, cache <WORK>/cache/v3r_<TAG>_*.
"""
import argparse
import json
import random
import sys
import time
from collections import Counter, defaultdict

import numpy as np
import torch
import torch.nn as nn
from PIL import Image, ImageOps

from config import WORK
from train_classifier import CTX, build_model
from train_classifier_v2 import EXCLUDE, MIN_TRAIN, load_index
from train_classifier_v3 import (ARCH, BATCH, CANVAS, EVAL_MARGIN, LR1, LR2, MIXUP, SEED, SIZE, WD, context_canvas,
                                 to_gpu, windows)

CACHE = WORK / "cache"


def build_store(groups: dict, tag: str) -> dict:
    """As train_classifier_v3.build_store, with each canvas's views (n_views of its image, else 1) and document."""
    CACHE.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, specs in groups.items():
        todo = []
        for images, source, splits in specs:
            for im in images.values():
                if im["split"] not in splits:
                    continue
                boxes = [b for b in im["boxes"] if b[4] not in EXCLUDE and b[2] - b[0] >= 3 and b[3] - b[1] >= 3]
                if boxes:
                    todo.append((im, source, boxes))
        n = sum(len(b) for _, _, b in todo)
        path = CACHE / f"v3r_{tag}_{name}.npy"
        mm = np.lib.format.open_memmap(path, mode="w+", dtype=np.uint8, shape=(max(n, 1), CANVAS, CANVAS))
        meta = {"path": str(path), "box": np.zeros((max(n, 1), 4), np.float32), "label": [], "kind": [],
                "source": [], "views": [], "doc": []}
        i = 0
        for im, source, boxes in todo:
            try:
                gray = ImageOps.grayscale(Image.open(im["path"]))
            except OSError:
                continue
            for b in boxes:
                arr, cb = context_canvas(gray, b[:4])
                mm[i] = arr
                meta["box"][i] = cb
                meta["label"].append(b[4]); meta["kind"].append(im["kind"]); meta["source"].append(source)
                meta["views"].append(int(im.get("n_views", 1))); meta["doc"].append(im["doc"])
                i += 1
        mm.flush()
        del mm
        meta["n"] = i
        meta["box"] = meta["box"][:max(i, 1)]
        out[name] = meta
    return out


class Split:
    """Canvases of one store on the GPU (optionally a subset sharing another Split's tensor)."""

    def __init__(self, meta: dict, cidx: dict, device, subset=None, data=None):
        self.data = data if data is not None else to_gpu(meta["path"], meta["n"], device)
        idx = np.arange(meta["n"]) if subset is None else np.asarray(subset, dtype=np.int64)
        self.idx = torch.tensor(idx, device=device)
        self.box = torch.tensor(meta["box"][idx], device=device)
        self.y = torch.tensor([cidx.get(meta["label"][i], cidx["RARE"]) for i in idx], device=device)
        self.kind = [meta["kind"][i] for i in idx]
        self.source = [meta["source"][i] for i in idx]
        self.views = np.array([meta["views"][i] for i in idx], dtype=np.float64)
        self.doc = [meta["doc"][i] for i in idx]
        self.label = [meta["label"][i] for i in idx]
        self.device = device

    def __len__(self):
        return len(self.idx)

    def batch(self, pos, train: bool):
        pos_t = torch.from_numpy(np.asarray(pos)).to(self.device)
        return windows(self.data[self.idx[pos_t]], self.box[pos_t], train), self.y[pos_t]


@torch.no_grad()
def predict(model, split: Split, mask):
    model.eval()
    logits = []
    for s in range(0, len(split), 128):
        x, _ = split.batch(np.arange(s, min(s + 128, len(split))), False)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits.append(model(x).float())
    lg = torch.cat(logits)
    lg[:, ~mask.to(lg.device)] = -1e9
    return lg.argmax(1).cpu().numpy(), lg.topk(5, dim=1).indices.cpu().numpy(), split.y.cpu().numpy()


def summarise(split: Split, pred, top5, y) -> dict:
    res = defaultdict(lambda: [0, 0, 0])
    for k, p, t5, t in zip(split.kind, pred, top5, y):
        for key in (k, "all"):
            r = res[key]
            r[0] += 1; r[1] += int(p == t); r[2] += int(t in t5)
    return {k: {"n": v[0], "top1": v[1] / v[0], "top5": v[2] / v[0]} for k, v in res.items()}


def train_stage(model, split: Split, epochs, lr, val: Split, mask, t0, tag, src_weight: float):
    eff = defaultdict(float)
    for c, v in zip(split.y.tolist(), split.views):
        eff[c] += 1.0 / v
    w = np.array([(src_weight if s == "inscribe" else 1.0) / v / eff[c] ** 0.5
                  for c, s, v in zip(split.y.tolist(), split.source, split.views)])
    weights = torch.tensor(w, dtype=torch.float64)
    steps = int(round((1.0 / split.views).sum())) // BATCH
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=WD)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=epochs * steps, pct_start=0.05)
    crit = nn.CrossEntropyLoss(label_smoothing=0.1)
    best, best_state, hist = -1.0, None, []
    for ep in range(epochs):
        model.train()
        draw = torch.multinomial(weights, steps * BATCH, replacement=True).numpy()
        tl = n = 0
        for b in range(steps):
            x, y = split.batch(draw[b * BATCH:(b + 1) * BATCH], True)
            lam = float(np.random.beta(MIXUP, MIXUP)) if MIXUP > 0 else 1.0
            perm = torch.randperm(x.shape[0], device=x.device)
            x = lam * x + (1 - lam) * x[perm]
            with torch.autocast("cuda", dtype=torch.bfloat16):
                out = model(x)
                loss = lam * crit(out, y) + (1 - lam) * crit(out, y[perm])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step(); sched.step()
            tl += loss.item() * len(y); n += len(y)
        v = summarise(val, *predict(model, val, mask))
        score = (v["photo"]["top1"] + v["drawing"]["top1"]) / 2
        hist.append({"stage": tag, "epoch": ep + 1, "loss": tl / n, "val": v})
        print(f"{tag} ep {ep+1:>2} loss {tl/n:.3f} val top1 photo {v['photo']['top1']:.3f} drawing "
              f"{v['drawing']['top1']:.3f} ({time.time()-t0:.0f}s)", flush=True)
        if score > best:
            best, best_state = score, {k: t.detach().cpu().clone() for k, t in model.state_dict().items()}
    return best, best_state, hist


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tag")
    ap.add_argument("--src-weight", type=float, default=1.0)
    ap.add_argument("--no-renders", action="store_true")
    ap.add_argument("--epochs", type=int, nargs=2, default=(15, 10))
    a = ap.parse_args()
    random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)
    t0 = time.time()
    la, sg, lb = load_index("index.json"), load_index("index_sigla.json"), load_index("index_lb.json")
    ins = {} if a.no_renders else json.loads((WORK / "data" / "index_inscribe.json").read_text(encoding="utf-8"))["images"]
    train_specs = [(la, "lineara", {"train"}), (sg, "sigla", {"train"}), (lb, "lb", {"train"})]
    groups = {"train": train_specs + ([(ins, "inscribe", {"train"})] if ins else []),
              "val": [(la, "lineara", {"val"})], "test": [(la, "lineara", {"test"})]}
    if ins:
        groups["test_render"] = [(ins, "inscribe", {"test"})]
    meta = build_store(groups, a.tag)
    tr = meta["train"]
    counts = Counter(l for l, s in zip(tr["label"], tr["source"]) if s != "inscribe")
    classes = sorted(l for l, c in counts.items() if c >= MIN_TRAIN) + ["RARE"]
    cidx = {c: i for i, c in enumerate(classes)}
    mask = torch.tensor([not c.startswith("LB:") for c in classes])
    src = Counter(tr["source"])
    eff_ins = sum(1.0 / v for s, v in zip(tr["source"], tr["views"]) if s == "inscribe")
    print(f"canvases: {dict(src)} (renders = {eff_ins:.0f} physical signs) | val {meta['val']['n']} test "
          f"{meta['test']['n']}; classes {len(classes)}; {time.time()-t0:.0f}s", flush=True)
    device = torch.device("cuda")
    train_all = Split(tr, cidx, device)
    train_la = Split(tr, cidx, device, [i for i, s in enumerate(tr["source"]) if s != "lb"], data=train_all.data)
    val = Split(meta["val"], cidx, device)
    model = build_model(len(classes), ARCH).to(device).to(memory_format=torch.channels_last)
    b1, s1, h1 = train_stage(model, train_all, a.epochs[0], LR1, val, mask, t0, "stage1", a.src_weight)
    model.load_state_dict(s1)
    b2, s2, h2 = train_stage(model, train_la, a.epochs[1], LR2, val, mask, t0, "stage2", a.src_weight)
    best_state, best = (s2, b2) if b2 >= b1 else (s1, b1)
    model.load_state_dict(best_state)
    (WORK / "models").mkdir(exist_ok=True)
    torch.save({"state_dict": best_state, "classes": classes, "la_mask": mask.tolist(), "size": SIZE, "arch": ARCH,
                "canvas": CANVAS, "ctx": CTX, "eval_margin": EVAL_MARGIN, "pipeline": "v3_canvas",
                "inscribe_derived": bool(ins), "src_weight": a.src_weight}, WORK / "models" / f"cls_v3r_{a.tag}.pt")
    out = {"tag": a.tag, "renders": bool(ins), "src_weight": a.src_weight, "classes": len(classes),
           "train_canvases": dict(src), "render_physical_signs": eff_ins,
           "best_val_mean_top1": {"stage1": b1, "stage2": b2}, "chosen": "stage2" if b2 >= b1 else "stage1",
           "history": h1 + h2}
    for name in ("test", "test_render"):
        if name in meta and meta[name]["n"]:
            sp = Split(meta[name], cidx, device)
            pred, top5, y = predict(model, sp, mask)
            out[name] = summarise(sp, pred, top5, y)
            out[name + "_items"] = [{"doc": d, "kind": k, "label": lab, "pred": classes[int(p)],
                                     "top1": bool(p == t), "top5": bool(t in t5)}
                                    for d, k, lab, p, t5, t in zip(sp.doc, sp.kind, sp.label, pred, top5, y)]
    (WORK / "results").mkdir(exist_ok=True)
    (WORK / "results" / f"classifier_v3r_{a.tag}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("TEST:", json.dumps(out.get("test")), "| RENDER TEST:", json.dumps(out.get("test_render")), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
