"""Word-boundary classifier: looks at the stretch between two adjacent syllabic signs (from the centre of the left
sign to the centre of the right one) plus the relative gap width, and predicts whether a word break lies between
them (it learns visible dividers and spacing together). ResNet-18 (ImageNet weights) on 64x128 crops.
Baseline: the reader's spacing rule (gap > 0.45 median sign widths). Model selection on val; test scored once.
The seed is SEED plus LINA_SEED_OFFSET (config.seed_offset; 0 when unset, recorded in the results when set).
Outputs: models/boundary_resnet18.pt, results/boundary_results.json.
"""
import json
import random
import sys
import time
from collections import defaultdict

import numpy as np
import torch
import torch.nn as nn
import torchvision
from PIL import Image, ImageOps
from torch.utils.data import DataLoader, Dataset
from torchvision.transforms import v2 as T

from config import WORK, seed_offset
from layout import WORD_GAP

EPOCHS = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 25
H, W = 64, 128
SEED = 709


def gap_crop(gray, left, right):
    cx0 = (left[0] + left[2]) / 2
    cx1 = (right[0] + right[2]) / 2
    y0, y1 = min(left[1], right[1]), max(left[3], right[3])
    if cx1 - cx0 < 4:
        cx0, cx1 = min(left[2], right[0]) - 4, max(left[2], right[0]) + 4
    c = gray.crop((int(max(0, cx0)), int(max(0, y0)), int(min(gray.width, cx1)), int(min(gray.height, y1))))
    c = ImageOps.autocontrast(c, cutoff=1).resize((W, H), Image.BILINEAR)
    return c


class Pairs(Dataset):
    def __init__(self, pairs, train):
        self.pairs, self.train = pairs, train
        self.cache = {}
        self.aug = T.Compose([T.ColorJitter(brightness=0.3, contrast=0.3),
                              T.RandomApply([T.GaussianBlur(3, sigma=(0.2, 1.0))], p=0.2)])

    def __len__(self):
        return len(self.pairs)

    def __getitem__(self, i):
        p = self.pairs[i]
        gray = self.cache.get(p["path"])
        if gray is None:
            if len(self.cache) > 64:
                self.cache.clear()
            gray = self.cache[p["path"]] = ImageOps.grayscale(Image.open(p["path"]))
        left, right = p["left"], p["right"]
        if self.train:  # jitter the box edges a little
            j = lambda b: [b[0] + random.uniform(-2, 2), b[1], b[2] + random.uniform(-2, 2), b[3]]  # noqa: E731
            left, right = j(left), j(right)
        t = T.functional.to_dtype(T.functional.to_image(gap_crop(gray, left, right)), torch.float32, scale=True)
        if self.train:
            t = self.aug(t)
        t = ((t - 0.5) / 0.25).expand(3, -1, -1)
        return t, torch.tensor([p["gap_rel"]], dtype=torch.float32), p["label"]


class Net(nn.Module):
    def __init__(self, pretrained=True):  # pretrained=False when a trained state_dict is loaded right after
        super().__init__()
        m = torchvision.models.resnet18(weights=torchvision.models.ResNet18_Weights.IMAGENET1K_V1 if pretrained else None)
        m.fc = nn.Identity()
        self.trunk = m
        self.head = nn.Sequential(nn.Linear(512 + 1, 64), nn.ReLU(), nn.Dropout(0.2), nn.Linear(64, 1))

    def forward(self, x, g):
        return self.head(torch.cat([self.trunk(x), g.clamp(-3, 5)], 1)).squeeze(1)


def prf(pred, gold):
    tp = sum(1 for p, g in zip(pred, gold) if p and g)
    fp = sum(1 for p, g in zip(pred, gold) if p and not g)
    fn = sum(1 for p, g in zip(pred, gold) if not p and g)
    pr = tp / (tp + fp) if tp + fp else 0.0
    rc = tp / (tp + fn) if tp + fn else 0.0
    return {"precision": pr, "recall": rc, "f1": 2 * pr * rc / (pr + rc) if pr + rc else 0.0, "n": len(gold),
            "breaks": sum(gold)}


@torch.no_grad()
def probs(model, pairs, device):
    model.eval()
    dl = DataLoader(Pairs(pairs, False), batch_size=256, num_workers=2)
    out = []
    for x, g, _ in dl:
        with torch.autocast("cuda", dtype=torch.bfloat16):
            out.append(torch.sigmoid(model(x.to(device), g.to(device)).float()).cpu())
    return torch.cat(out).numpy()


def by_kind(pairs, pred):
    res = {}
    for kind in ("photo", "drawing", "all"):
        idx = [i for i, p in enumerate(pairs) if kind == "all" or p["kind"] == kind]
        res[kind] = prf([pred[i] for i in idx], [pairs[i]["label"] for i in idx])
    return res


def main():
    offset = seed_offset()
    seed = SEED + offset
    if offset:
        print(f"seed {seed} (LINA_SEED_OFFSET {offset})", flush=True)
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    data = json.loads((WORK / "data" / "boundaries.json").read_text(encoding="utf-8"))["pairs"]
    split = defaultdict(list)
    for p in data:
        split[p["split"]].append(p)
    device = torch.device("cuda")
    model = Net().to(device)
    pos = sum(p["label"] for p in split["train"])
    crit = nn.BCEWithLogitsLoss(pos_weight=torch.tensor((len(split["train"]) - pos) / max(pos, 1), device=device))
    dl = DataLoader(Pairs(split["train"], True), batch_size=64, shuffle=True, num_workers=4, persistent_workers=True,
                    drop_last=True)
    opt = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.02)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=3e-4, total_steps=EPOCHS * len(dl), pct_start=0.1)
    best, best_state, best_thr, t0 = -1, None, 0.5, time.time()
    for ep in range(EPOCHS):
        model.train()
        for x, g, y in dl:
            with torch.autocast("cuda", dtype=torch.bfloat16):
                loss = crit(model(x.to(device), g.to(device)).float(), y.float().to(device))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step(); sched.step()
        pv = probs(model, split["val"], device)
        f1, thr = max((prf([q >= t for q in pv], [p["label"] for p in split["val"]])["f1"], t)
                      for t in np.arange(0.2, 0.9, 0.05))
        print(f"ep {ep+1:>2} val F1 {f1:.3f} @ {thr:.2f} ({time.time()-t0:.0f}s)", flush=True)
        if f1 > best:
            best, best_thr, best_state = f1, float(thr), {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    model.load_state_dict(best_state)
    pt = probs(model, split["test"], device)
    res = {"model": by_kind(split["test"], [q >= best_thr for q in pt]),
           "spacing_rule": by_kind(split["test"], [p["gap_rel"] > WORD_GAP for p in split["test"]]),
           "threshold": best_thr, "val_best_f1": best, "epochs": EPOCHS}
    if offset:
        res["seed_offset"] = offset
    torch.save({"state_dict": best_state, "threshold": best_thr, "size": [H, W]}, WORK / "models" / "boundary_resnet18.pt")
    (WORK / "results" / "boundary_results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for k in ("photo", "drawing", "all"):
        m, s = res["model"][k], res["spacing_rule"][k]
        print(f"TEST {k:<7} model P {m['precision']:.3f} R {m['recall']:.3f} F1 {m['f1']:.3f} | spacing rule P "
              f"{s['precision']:.3f} R {s['recall']:.3f} F1 {s['f1']:.3f} (breaks {m['breaks']} of {m['n']})", flush=True)


if __name__ == "__main__":
    main()
