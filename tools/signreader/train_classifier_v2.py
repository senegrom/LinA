"""Sign classifier v2: pretrain on Linear A (lineara.xyz + SigLA) and Linear B (linearb.xyz) sign crops together, then
fine-tune on Linear A only. Linear B-only classes ('LB:...') are auxiliary targets during pretraining and masked out at
inference. Model selection on the lineara.xyz val split; the test split (blind-reading documents, all faces; SigLA
tracings of the same documents are also excluded) is scored once at the end with ground-truth boxes.
The seed is SEED plus LINA_SEED_OFFSET (config.seed_offset; 0 when unset, recorded in the results when set).
Outputs: models/cls_v2.pt, results/classifier_v2_results.json.
"""
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from PIL import Image, ImageOps
from torch.utils.data import DataLoader, WeightedRandomSampler

from train_classifier import Crops, build_model, SIZE, CTX  # noqa: E402
from config import WORK, seed_offset  # noqa: E402

ROOT = WORK
EPOCHS1 = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 18
EPOCHS2 = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 12
MIN_TRAIN = 8
MAX_SIDE = 192
EXCLUDE = {"UNIDENTIFIED", "LB:UNLABELLED", "LB:OTHER"}
SEED = 709


def load_index(name):
    d = json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))
    return d["images"]


def crops_from(images, source, splits, max_side=MAX_SIDE):
    out, cache = [], {}
    for name, im in images.items():
        if im["split"] not in splits:
            continue
        if im["path"] not in cache:
            cache.clear()
            try:
                cache[im["path"]] = ImageOps.grayscale(Image.open(im["path"]))
            except OSError:
                continue
        g = cache[im["path"]]
        W, H = g.size
        for b in im["boxes"]:
            x0, y0, x1, y1, lab = b[:5]
            if lab in EXCLUDE or x1 - x0 < 3 or y1 - y0 < 3:
                continue
            w, h = x1 - x0, y1 - y0
            mx, my = int(CTX * w), int(CTX * h)
            ex0, ey0, ex1, ey1 = max(0, x0 - mx), max(0, y0 - my), min(W, x1 + mx), min(H, y1 + my)
            c = g.crop((ex0, ey0, ex1, ey1))
            s = 1.0
            if max(c.size) > max_side:
                s = max_side / max(c.size)
                c = c.resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.BILINEAR)
            out.append({"arr": np.asarray(c, dtype=np.uint8),
                        "box": (round((x0 - ex0) * s), round((y0 - ey0) * s), round((x1 - ex0) * s), round((y1 - ey0) * s)),
                        "label": lab, "kind": im["kind"], "doc": im["doc"], "source": source, "split": im["split"]})
    return out


def make_loader(items, train, batch=128, workers=6):
    if train:
        counts = Counter(it["y"] for it in items)
        weights = [1.0 / math.sqrt(counts[it["y"]]) for it in items]
        sampler = WeightedRandomSampler(weights, num_samples=len(items), replacement=True)
        return DataLoader(Crops(items, True), batch_size=batch, sampler=sampler, num_workers=workers,
                          persistent_workers=True, pin_memory=True, drop_last=True)
    return DataLoader(Crops(items, False), batch_size=256, num_workers=3, persistent_workers=True)


@torch.no_grad()
def evaluate(model, loader, items, device, mask):
    model.eval()
    logits_all = []
    for x, _ in loader:
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits_all.append(model(x.to(device, non_blocking=True)).float().cpu())
    logits = torch.cat(logits_all)
    logits[:, ~mask] = -1e9
    pred = logits.argmax(1).numpy()
    top5 = logits.topk(5, dim=1).indices.numpy()
    res = defaultdict(lambda: [0, 0, 0])
    for it, p, t5 in zip(items, pred, top5):
        for key in (it["kind"], "all"):
            r = res[key]
            r[0] += 1; r[1] += int(p == it["y"]); r[2] += int(it["y"] in t5)
    return {k: {"n": v[0], "top1": v[1] / v[0], "top5": v[2] / v[0]} for k, v in res.items()}


def train_stage(model, items, epochs, lr, device, val_items, dl_val, mask, t0, tag):
    dl = make_loader(items, True)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.02)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=epochs * len(dl), pct_start=0.05)
    crit = nn.CrossEntropyLoss(label_smoothing=0.1)
    best, best_state, hist = -1.0, None, []
    for ep in range(epochs):
        model.train()
        tl = n = 0
        for x, y in dl:
            x, y = x.to(device, non_blocking=True).to(memory_format=torch.channels_last), y.to(device)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                loss = crit(model(x), y)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step(); sched.step()
            tl += loss.item() * len(y); n += len(y)
        v = evaluate(model, dl_val, val_items, device, mask)
        score = (v["photo"]["top1"] + v["drawing"]["top1"]) / 2
        hist.append({"stage": tag, "epoch": ep + 1, "loss": tl / n, "val": v})
        print(f"{tag} ep {ep+1:>2} loss {tl/n:.3f} val top1 photo {v['photo']['top1']:.3f} drawing {v['drawing']['top1']:.3f} "
              f"top5 photo {v['photo']['top5']:.3f} ({time.time()-t0:.0f}s)", flush=True)
        if score > best:
            best, best_state = score, {k: t.detach().cpu().clone() for k, t in model.state_dict().items()}
    return best, best_state, hist


def main():
    offset = seed_offset()
    seed = SEED + offset
    if offset:
        print(f"seed {seed} (LINA_SEED_OFFSET {offset})", flush=True)
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    t0 = time.time()
    la = load_index("index.json")
    sg = load_index("index_sigla.json")
    lb = load_index("index_lb.json")
    tr_la, tr_sg, tr_lb = crops_from(la, "lineara", {"train"}), crops_from(sg, "sigla", {"train"}), crops_from(lb, "lb", {"train"})
    val = crops_from(la, "lineara", {"val"})
    test = crops_from(la, "lineara", {"test"})
    counts = Counter(it["label"] for it in tr_la + tr_sg + tr_lb)
    classes = sorted(l for l, c in counts.items() if c >= MIN_TRAIN) + ["RARE"]
    cidx = {c: i for i, c in enumerate(classes)}
    mask = torch.tensor([not c.startswith("LB:") for c in classes])
    for it in tr_la + tr_sg + tr_lb + val + test:
        it["y"] = cidx.get(it["label"], cidx["RARE"])
    print(f"crops: lineara {len(tr_la)} sigla {len(tr_sg)} lb {len(tr_lb)} | val {len(val)} test {len(test)}; "
          f"classes {len(classes)} (LA-eligible {int(mask.sum())}); {time.time()-t0:.0f}s", flush=True)
    device = torch.device("cuda")
    model = build_model(len(classes)).to(device).to(memory_format=torch.channels_last)
    dl_val = make_loader(val, False)
    b1, s1, h1 = train_stage(model, tr_la + tr_sg + tr_lb, EPOCHS1, 5e-4, device, val, dl_val, mask, t0, "stage1")
    model.load_state_dict(s1)
    b2, s2, h2 = train_stage(model, tr_la + tr_sg, EPOCHS2, 2e-4, device, val, dl_val, mask, t0, "stage2")
    best_state, best = (s2, b2) if b2 >= b1 else (s1, b1)
    model.load_state_dict(best_state)
    torch.save({"state_dict": best_state, "classes": classes, "la_mask": mask.tolist(), "size": SIZE, "arch": "resnet34"},
               ROOT / "models" / "cls_v2.pt")
    tres = evaluate(model, make_loader(test, False), test, device, mask)
    out = {"classes": len(classes), "la_eligible": int(mask.sum()), "train_crops": {"lineara": len(tr_la), "sigla": len(tr_sg),
           "lb": len(tr_lb)}, "best_val_mean_top1": {"stage1": b1, "stage2": b2}, "chosen": "stage2" if b2 >= b1 else "stage1",
           "test": tres, "history": h1 + h2}
    if offset:
        out["seed_offset"] = offset
    (ROOT / "results" / "classifier_v2_results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("TEST (ground-truth boxes):", json.dumps(tres), flush=True)


if __name__ == "__main__":
    main()
