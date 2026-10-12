"""Sign classifier v3: ConvNeXt-Tiny (ImageNet weights) at 224 px, trained like v2 -- pretrain on Linear A
(lineara.xyz + SigLA) and Linear B (linearb.xyz) crops together, then fine-tune on Linear A only -- with mixup
(alpha 0.2) and label smoothing 0.1. v1 and v2 are ResNet-34s at 112 px; the benchmark against BOTHROS showed that
our first choice lags while the top 5 does not, which a larger input and a stronger backbone usually help.

The input pipeline needs almost no CPU or host memory (the machine it was built on is often CPU-saturated and short of
RAM, and background jobs run at idle priority): every sign is rendered once into a CANVAS x CANVAS context canvas (the
box plus CTX context, square-padded, resized) in a store under <WORK>/cache/, the stores are copied to the GPU, and all
per-sample work -- the window around the box, jitter, rotation, shear, scale, autocontrast, brightness / contrast,
blur, erasing -- runs batched on the GPU (`windows`). The reader uses the same canvas and window code, so training
and reading prepare crops identically.

Model selection on the lineara.xyz val split (mean of the photo and drawing top-1); the test split is scored once at
the end with ground-truth boxes. The seed is SEED plus LINA_SEED_OFFSET (config.seed_offset; 0 when unset, recorded in
the results when set). Usage: train_classifier_v3.py [EPOCHS1] [EPOCHS2].
Outputs: models/cls_v3.pt, results/classifier_v3_results.json.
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

from config import WORK, seed_offset
from train_classifier import CTX, build_model
from train_classifier_v2 import EXCLUDE, MIN_TRAIN, load_index

ARCH, SIZE, CANVAS = "convnext_tiny", 224, 224
EPOCHS1 = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 15
EPOCHS2 = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 10
LR1, LR2, WD = 3e-4, 1e-4, 0.05
MIXUP = 0.2
BATCH = 96
EVAL_MARGIN = 0.12   # window margin at evaluation and reading (fraction of the box, each side), as in v1 / v2
SEED = 709
CACHE = WORK / "cache"


# ----------------------------------------------------------------------------- canvases (CPU, once per sign)

def context_canvas(gray: Image.Image, box) -> tuple[np.ndarray, tuple]:
    """The box plus CTX context on each side, square-padded with the median of its top and bottom rows and resized
    to CANVAS x CANVAS; returns (uint8 array, box in canvas coordinates)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    ex0, ey0 = int(max(0, x0 - CTX * w)), int(max(0, y0 - CTX * h))
    ex1, ey1 = int(min(gray.width, math.ceil(x1 + CTX * w))), int(min(gray.height, math.ceil(y1 + CTX * h)))
    c = gray.crop((ex0, ey0, max(ex1, ex0 + 1), max(ey1, ey0 + 1)))
    a = np.asarray(c)
    fill = int(np.median(a[[0, -1], :])) if a.size else 128
    side = max(c.size)
    canvas = Image.new("L", (side, side), fill)
    ox, oy = (side - c.width) // 2, (side - c.height) // 2
    canvas.paste(c, (ox, oy))
    s = CANVAS / side
    canvas = canvas.resize((CANVAS, CANVAS), Image.BILINEAR)
    cb = ((x0 - ex0 + ox) * s, (y0 - ey0 + oy) * s, (x1 - ex0 + ox) * s, (y1 - ey0 + oy) * s)
    return np.asarray(canvas, dtype=np.uint8), cb


def build_store(groups: dict) -> dict:
    """groups: name -> list of (index images, source, splits). Writes <CACHE>/v3_<name>.npy (N, CANVAS, CANVAS) and
    returns name -> {'path', 'box' (N, 4), 'label', 'kind', 'source'}."""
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
        path = CACHE / f"v3_{name}.npy"
        mm = np.lib.format.open_memmap(path, mode="w+", dtype=np.uint8, shape=(n, CANVAS, CANVAS))
        meta = {"path": str(path), "box": np.zeros((n, 4), np.float32), "label": [], "kind": [], "source": []}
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
                i += 1
        mm.flush()
        del mm
        meta["n"] = i
        meta["box"] = meta["box"][:i]
        out[name] = meta
    return out


# ----------------------------------------------------------------------------- windows (GPU, batched)

def _u(n, lo, hi, device):
    return torch.empty(n, device=device).uniform_(lo, hi)


def windows(canv: torch.Tensor, boxes: torch.Tensor, train: bool, margin: float = EVAL_MARGIN) -> torch.Tensor:
    """canv: (B, CANVAS, CANVAS) uint8 on the GPU; boxes: (B, 4) canvas coordinates. Returns (B, 3, SIZE, SIZE) float,
    normalised as in v1 / v2. Evaluation: a square window of side max(w, h) * (1 + 2 * margin) around the box,
    autocontrast (1 % cutoff). Training adds v1's augmentation, batched: margin 0.05-0.25, jitter +-8 %, rotation
    +-8 deg, shear +-4 deg, scale 0.9-1.1, translation +-4 %, brightness / contrast +-35 %, blur (p 0.3), erasing
    (p 0.25)."""
    B, dev = canv.shape[0], canv.device
    x = canv.float().unsqueeze(1) / 255.0
    cx, cy = (boxes[:, 0] + boxes[:, 2]) / 2, (boxes[:, 1] + boxes[:, 3]) / 2
    w, h = (boxes[:, 2] - boxes[:, 0]).clamp_min(2), (boxes[:, 3] - boxes[:, 1]).clamp_min(2)
    if train:
        m = _u(B, 0.05, 0.25, dev)
        cx = cx + _u(B, -0.08, 0.08, dev) * w
        cy = cy + _u(B, -0.08, 0.08, dev) * h
        rot, shear = torch.deg2rad(_u(B, -8, 8, dev)), torch.deg2rad(_u(B, -4, 4, dev))
        scale = _u(B, 0.9, 1.1, dev)
        tx, ty = _u(B, -0.04, 0.04, dev), _u(B, -0.04, 0.04, dev)
    else:
        m = torch.full((B,), margin, device=dev)
        rot = shear = tx = ty = torch.zeros(B, device=dev)
        scale = torch.ones(B, device=dev)
    half = torch.maximum(w, h) * (1 + 2 * m) / CANVAS          # half-side in normalised input units
    ccx, ccy = (cx / CANVAS) * 2 - 1, (cy / CANVAS) * 2 - 1
    cos, sin, tsh = torch.cos(rot), torch.sin(rot), torch.tan(shear)
    a11, a12 = cos / scale, (-sin + cos * tsh) / scale
    a21, a22 = sin / scale, (cos + sin * tsh) / scale
    theta = torch.stack([torch.stack([half * a11, half * a12, ccx + 2 * half * tx], 1),
                         torch.stack([half * a21, half * a22, ccy + 2 * half * ty], 1)], 1)
    grid = F.affine_grid(theta, (B, 1, SIZE, SIZE), align_corners=False)
    x = F.grid_sample(x, grid, mode="bilinear", padding_mode="border", align_corners=False)
    flat = x.flatten(1)
    lo = torch.quantile(flat, 0.01, dim=1).view(B, 1, 1, 1)
    hi = torch.quantile(flat, 0.99, dim=1).view(B, 1, 1, 1)
    x = ((x - lo) / (hi - lo).clamp_min(1 / 255)).clamp(0, 1)
    if train:
        x = (x * _u(B, 0.65, 1.35, dev).view(B, 1, 1, 1)).clamp(0, 1)
        mean = x.mean(dim=(1, 2, 3), keepdim=True)
        c = _u(B, 0.65, 1.35, dev).view(B, 1, 1, 1)
        x = (mean + (x - mean) * c).clamp(0, 1)
        blur = torch.rand(B, device=dev) < 0.3
        if blur.any():
            sig = _u(B, 0.2, 1.5, dev)
            k = torch.arange(-2, 3, device=dev, dtype=torch.float32)
            ker = torch.exp(-(k.view(1, 5) ** 2) / (2 * sig.view(B, 1) ** 2))
            ker = ker / ker.sum(1, keepdim=True)
            y = x.transpose(0, 1)                                   # (1, B, S, S): one group per sample
            y = F.conv2d(F.pad(y, (2, 2, 0, 0), mode="reflect"), ker.view(B, 1, 1, 5), groups=B)
            y = F.conv2d(F.pad(y, (0, 0, 2, 2), mode="reflect"), ker.view(B, 1, 5, 1), groups=B)
            x = torch.where(blur.view(B, 1, 1, 1), y.transpose(0, 1), x)
        erase = torch.rand(B, device=dev) < 0.25
        if erase.any():
            area = _u(B, 0.02, 0.12, dev) * SIZE * SIZE
            ratio = torch.exp(_u(B, math.log(0.3), math.log(3.3), dev))
            eh = torch.sqrt(area * ratio).clamp(1, SIZE - 1)
            ew = torch.sqrt(area / ratio).clamp(1, SIZE - 1)
            top, left = torch.rand(B, device=dev) * (SIZE - eh), torch.rand(B, device=dev) * (SIZE - ew)
            r = torch.arange(SIZE, device=dev, dtype=torch.float32)
            inside = (((r.view(1, SIZE, 1) >= top.view(B, 1, 1)) & (r.view(1, SIZE, 1) < (top + eh).view(B, 1, 1)))
                      & ((r.view(1, 1, SIZE) >= left.view(B, 1, 1)) & (r.view(1, 1, SIZE) < (left + ew).view(B, 1, 1))))
            x = torch.where((inside & erase.view(B, 1, 1)).unsqueeze(1), torch.full_like(x, 0.5), x)
    x = (x - 0.5) / 0.25
    return x.expand(-1, 3, -1, -1).contiguous(memory_format=torch.channels_last)


# ----------------------------------------------------------------------------- training

def to_gpu(path: str, n: int, device, chunk: int = 2048) -> torch.Tensor:
    """Copy a canvas store to the GPU once (read sequentially), so batches need no host memory, disk reads or page
    faults: on a machine short of RAM, random reads from the memory-mapped file stalled training."""
    mm = np.load(path, mmap_mode="r")
    out = torch.empty((n, CANVAS, CANVAS), dtype=torch.uint8, device=device)
    for s in range(0, n, chunk):
        out[s:s + chunk] = torch.from_numpy(np.array(mm[s:min(s + chunk, n)])).to(device)
    del mm
    return out


class Split:
    """Canvases of one store on the GPU (optionally a subset, sharing another Split's tensor), with labels as class
    indices."""

    def __init__(self, meta: dict, cidx: dict, device, subset=None, data=None):
        self.data = data if data is not None else to_gpu(meta["path"], meta["n"], device)
        idx = np.arange(meta["n"]) if subset is None else np.asarray(subset)
        self.idx = torch.tensor(idx, device=device)
        self.box = torch.tensor(meta["box"][idx], device=device)
        self.y = torch.tensor([cidx.get(meta["label"][i], cidx["RARE"]) for i in idx], device=device)
        self.kind = [meta["kind"][i] for i in idx]
        self.device = device

    def __len__(self):
        return len(self.idx)

    def batch(self, pos: np.ndarray, train: bool):
        pos_t = torch.from_numpy(np.asarray(pos)).to(self.device)
        return windows(self.data[self.idx[pos_t]], self.box[pos_t], train), self.y[pos_t]


@torch.no_grad()
def evaluate(model, split: Split, mask):
    model.eval()
    logits = []
    for s in range(0, len(split), 128):
        pos = np.arange(s, min(s + 128, len(split)))
        x, _ = split.batch(pos, False)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits.append(model(x).float())
    lg = torch.cat(logits)
    lg[:, ~mask.to(lg.device)] = -1e9
    pred = lg.argmax(1).cpu().numpy()
    top5 = lg.topk(5, dim=1).indices.cpu().numpy()
    y = split.y.cpu().numpy()
    res = defaultdict(lambda: [0, 0, 0])
    for k, p, t5, t in zip(split.kind, pred, top5, y):
        for key in (k, "all"):
            r = res[key]
            r[0] += 1; r[1] += int(p == t); r[2] += int(t in t5)
    return {k: {"n": v[0], "top1": v[1] / v[0], "top5": v[2] / v[0]} for k, v in res.items()}


def train_stage(model, split: Split, epochs, lr, val: Split, mask, t0, tag):
    counts = Counter(split.y.tolist())
    weights = torch.tensor([1.0 / counts[c] ** 0.5 for c in split.y.tolist()], dtype=torch.float64)
    steps = len(split) // BATCH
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
        v = evaluate(model, val, mask)
        score = (v["photo"]["top1"] + v["drawing"]["top1"]) / 2
        hist.append({"stage": tag, "epoch": ep + 1, "loss": tl / n, "val": v})
        print(f"{tag} ep {ep+1:>2} loss {tl/n:.3f} val top1 photo {v['photo']['top1']:.3f} drawing "
              f"{v['drawing']['top1']:.3f} top5 photo {v['photo']['top5']:.3f} ({time.time()-t0:.0f}s)", flush=True)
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
    la, sg, lb = load_index("index.json"), load_index("index_sigla.json"), load_index("index_lb.json")
    meta = build_store({"train": [(la, "lineara", {"train"}), (sg, "sigla", {"train"}), (lb, "lb", {"train"})],
                        "val": [(la, "lineara", {"val"})], "test": [(la, "lineara", {"test"})]})
    tr = meta["train"]
    counts = Counter(tr["label"])
    classes = sorted(l for l, c in counts.items() if c >= MIN_TRAIN) + ["RARE"]
    cidx = {c: i for i, c in enumerate(classes)}
    mask = torch.tensor([not c.startswith("LB:") for c in classes])
    src = Counter(tr["source"])
    print(f"canvases: lineara {src['lineara']} sigla {src['sigla']} lb {src['lb']} | val {meta['val']['n']} "
          f"test {meta['test']['n']}; classes {len(classes)} (LA-eligible {int(mask.sum())}); {time.time()-t0:.0f}s",
          flush=True)
    device = torch.device("cuda")
    train_all = Split(tr, cidx, device)
    train_la = Split(tr, cidx, device, [i for i, s in enumerate(tr["source"]) if s != "lb"], data=train_all.data)
    val, test = Split(meta["val"], cidx, device), Split(meta["test"], cidx, device)
    model = build_model(len(classes), ARCH).to(device).to(memory_format=torch.channels_last)
    b1, s1, h1 = train_stage(model, train_all, EPOCHS1, LR1, val, mask, t0, "stage1")
    model.load_state_dict(s1)
    b2, s2, h2 = train_stage(model, train_la, EPOCHS2, LR2, val, mask, t0, "stage2")
    best_state, best = (s2, b2) if b2 >= b1 else (s1, b1)
    model.load_state_dict(best_state)
    (WORK / "models").mkdir(exist_ok=True)
    torch.save({"state_dict": best_state, "classes": classes, "la_mask": mask.tolist(), "size": SIZE, "arch": ARCH,
                "canvas": CANVAS, "ctx": CTX, "eval_margin": EVAL_MARGIN, "pipeline": "v3_canvas"},
               WORK / "models" / "cls_v3.pt")
    tres = evaluate(model, test, mask)
    out = {"arch": ARCH, "size": SIZE, "mixup": MIXUP, "classes": len(classes), "la_eligible": int(mask.sum()),
           "train_crops": {k: src[k] for k in ("lineara", "sigla", "lb")},
           "best_val_mean_top1": {"stage1": b1, "stage2": b2}, "chosen": "stage2" if b2 >= b1 else "stage1",
           "test": tres, "history": h1 + h2}
    if offset:
        out["seed_offset"] = offset
    (WORK / "results").mkdir(exist_ok=True)
    (WORK / "results" / "classifier_v3_results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("TEST (ground-truth boxes):", json.dumps(tres), flush=True)


if __name__ == "__main__":
    main()
