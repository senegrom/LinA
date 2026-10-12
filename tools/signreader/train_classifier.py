"""Sign classifier: ResNet-34 (ImageNet weights) fine-tuned on sign crops from photos and drawings.

Crops come from data/index.json (lineara.xyz sign maps). Training uses train-split boxes of both domains; model selection
on val; the test split (the blind-reading documents, all faces) is scored once at the end with ground-truth boxes.
The seed is SEED plus LINA_SEED_OFFSET (config.seed_offset; 0 when unset, recorded in the results when set).
Outputs: models/cls_resnet34.pt, results/classifier_results.json.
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
import torchvision
from PIL import Image, ImageOps
from torch.utils.data import DataLoader, Dataset, WeightedRandomSampler
from torchvision.transforms import v2 as T
from config import WORK, seed_offset  # noqa: E402

ROOT = WORK
SIZE = 112
CTX = 0.40          # context cached around each box (fraction of box size, each side)
EPOCHS = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 30
BATCH = 128
SEED = 709


def load_crops(index: dict, split: str):
    """Cache enlarged grayscale crops (box + CTX margin) as uint8 arrays with the box position inside the crop."""
    out = []
    cache = {}
    for name, im in index["images"].items():
        if im["split"] != split:
            continue
        if im["path"] not in cache:
            cache.clear()
            cache[im["path"]] = ImageOps.grayscale(Image.open(im["path"]))
        g = cache[im["path"]]
        for x0, y0, x1, y1, lab, ci in im["boxes"]:
            w, h = x1 - x0, y1 - y0
            mx, my = int(CTX * w), int(CTX * h)
            ex0, ey0 = max(0, x0 - mx), max(0, y0 - my)
            ex1, ey1 = min(im["width"], x1 + mx), min(im["height"], y1 + my)
            arr = np.asarray(g.crop((ex0, ey0, ex1, ey1)), dtype=np.uint8)
            out.append({"arr": arr, "box": (x0 - ex0, y0 - ey0, x1 - ex0, y1 - ey0), "y": ci, "kind": im["kind"],
                        "doc": im["doc"], "label": lab})
    return out


def square_pad(img: Image.Image, fill: int) -> Image.Image:
    w, h = img.size
    s = max(w, h)
    canvas = Image.new("L", (s, s), fill)
    canvas.paste(img, ((s - w) // 2, (s - h) // 2))
    return canvas


class Crops(Dataset):
    def __init__(self, items, train: bool, size: int = SIZE):
        self.items, self.train, self.size = items, train, size
        self.aug = T.Compose([
            T.RandomAffine(degrees=8, translate=(0.04, 0.04), scale=(0.9, 1.1), shear=4),
            T.ColorJitter(brightness=0.35, contrast=0.35),
            T.RandomApply([T.GaussianBlur(5, sigma=(0.2, 1.5))], p=0.3),
        ])
        self.erase = T.RandomErasing(p=0.25, scale=(0.02, 0.12), value=0.5)

    def __len__(self):
        return len(self.items)

    def arr(self, it):
        return it["arr"]

    def __getitem__(self, i):
        it = self.items[i]
        arr = self.arr(it)
        bx0, by0, bx1, by1 = it["box"]
        w, h = bx1 - bx0, by1 - by0
        if self.train:  # jitter the crop window around the box
            m = random.uniform(0.05, 0.25)
            jx, jy = random.uniform(-0.08, 0.08) * w, random.uniform(-0.08, 0.08) * h
        else:
            m, jx, jy = 0.12, 0.0, 0.0
        cx0 = int(max(0, bx0 - m * w + jx)); cy0 = int(max(0, by0 - m * h + jy))
        cx1 = int(min(arr.shape[1], bx1 + m * w + jx)); cy1 = int(min(arr.shape[0], by1 + m * h + jy))
        img = Image.fromarray(arr[cy0:cy1, cx0:cx1] if cy1 > cy0 + 2 and cx1 > cx0 + 2 else arr)
        img = ImageOps.autocontrast(img, cutoff=1)
        fill = int(np.median(np.asarray(img)[[0, -1], :]))
        img = square_pad(img, fill).resize((self.size, self.size), Image.BILINEAR)
        t = T.functional.to_image(img)
        t = T.functional.to_dtype(t, torch.float32, scale=True)
        if self.train:
            t = self.aug(t)
            t = self.erase(t)
        t = (t - 0.5) / 0.25
        return t.expand(3, -1, -1), it["y"]


def build_model(n_classes: int, arch: str = "resnet34", pretrained: bool = True) -> nn.Module:
    """ImageNet-initialised backbone with a fresh head (pretrained=False when a trained state_dict follows)."""
    if arch == "resnet34":
        m = torchvision.models.resnet34(weights=torchvision.models.ResNet34_Weights.IMAGENET1K_V1 if pretrained else None)
        m.fc = nn.Sequential(nn.Dropout(0.2), nn.Linear(m.fc.in_features, n_classes))
    elif arch == "convnext_tiny":
        m = torchvision.models.convnext_tiny(
            weights=torchvision.models.ConvNeXt_Tiny_Weights.IMAGENET1K_V1 if pretrained else None)
        m.classifier[2] = nn.Sequential(nn.Dropout(0.2), nn.Linear(m.classifier[2].in_features, n_classes))
    else:
        raise ValueError(f"unknown arch {arch}")
    return m


@torch.no_grad()
def evaluate(model, loader, items, device, n_classes):
    model.eval()
    logits_all = []
    for x, _ in loader:
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits_all.append(model(x.to(device, non_blocking=True)).float().cpu())
    logits = torch.cat(logits_all)
    pred = logits.argmax(1).numpy()
    top5 = logits.topk(5, dim=1).indices.numpy()
    res = defaultdict(lambda: [0, 0, 0])
    for it, p, t5 in zip(items, pred, top5):
        for key in (it["kind"], "all"):
            r = res[key]
            r[0] += 1
            r[1] += int(p == it["y"])
            r[2] += int(it["y"] in t5)
    return {k: {"n": v[0], "top1": v[1] / v[0], "top5": v[2] / v[0]} for k, v in res.items()}, logits


def main():
    offset = seed_offset()
    seed = SEED + offset
    if offset:
        print(f"seed {seed} (LINA_SEED_OFFSET {offset})", flush=True)
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    index = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))
    classes = index["classes"]
    t0 = time.time()
    train, val, test = (load_crops(index, s) for s in ("train", "val", "test"))
    print(f"crops: train {len(train)} val {len(val)} test {len(test)}; classes {len(classes)}; {time.time()-t0:.0f}s", flush=True)
    counts = Counter(it["y"] for it in train)
    weights = [1.0 / math.sqrt(counts[it["y"]]) for it in train]
    sampler = WeightedRandomSampler(weights, num_samples=len(train), replacement=True)
    dl_train = DataLoader(Crops(train, True), batch_size=BATCH, sampler=sampler, num_workers=6, persistent_workers=True,
                          pin_memory=True, drop_last=True)
    dl_val = DataLoader(Crops(val, False), batch_size=256, num_workers=4, persistent_workers=True)
    dl_test = DataLoader(Crops(test, False), batch_size=256, num_workers=2)
    device = torch.device("cuda")
    model = build_model(len(classes)).to(device).to(memory_format=torch.channels_last)
    opt = torch.optim.AdamW(model.parameters(), lr=5e-4, weight_decay=0.02)
    steps = EPOCHS * len(dl_train)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=5e-4, total_steps=steps, pct_start=0.05)
    crit = nn.CrossEntropyLoss(label_smoothing=0.1)
    best, best_state, history = -1.0, None, []
    for ep in range(EPOCHS):
        model.train()
        tl, n = 0.0, 0
        for x, y in dl_train:
            x, y = x.to(device, non_blocking=True).to(memory_format=torch.channels_last), y.to(device)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                loss = crit(model(x), y)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step(); sched.step()
            tl += loss.item() * len(y); n += len(y)
        vres, _ = evaluate(model, dl_val, val, device, len(classes))
        score = (vres["photo"]["top1"] + vres["drawing"]["top1"]) / 2
        history.append({"epoch": ep + 1, "loss": tl / n, "val": vres})
        print(f"ep {ep+1:>2} loss {tl/n:.3f} val top1 photo {vres['photo']['top1']:.3f} drawing {vres['drawing']['top1']:.3f} "
              f"top5 photo {vres['photo']['top5']:.3f} ({time.time()-t0:.0f}s)", flush=True)
        if score > best:
            best, best_state = score, {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    model.load_state_dict(best_state)
    (ROOT / "models").mkdir(exist_ok=True)
    torch.save({"state_dict": best_state, "classes": classes, "size": SIZE, "arch": "resnet34"}, ROOT / "models" / "cls_resnet34.pt")
    tres, logits = evaluate(model, dl_test, test, device, len(classes))
    # per-class test accuracy for the most frequent classes
    pred = logits.argmax(1).numpy()
    per = defaultdict(lambda: [0, 0])
    for it, p in zip(test, pred):
        per[classes[it["y"]]][0] += 1
        per[classes[it["y"]]][1] += int(p == it["y"])
    per_sorted = sorted(((c, n, k / n) for c, (n, k) in per.items()), key=lambda r: -r[1])
    out = {"classes": len(classes), "epochs": EPOCHS, "best_val_mean_top1": best, "test": tres,
           "test_per_class_top": [[c, n, round(a, 3)] for c, n, a in per_sorted[:40]], "history": history}
    if offset:
        out["seed_offset"] = offset
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "classifier_results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("TEST (ground-truth boxes):", json.dumps(tres), flush=True)


if __name__ == "__main__":
    main()
