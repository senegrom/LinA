"""Cross-validated sign readers: five classifiers trained like v3, each without one fifth of the Linear A tablets, each
reading only the tablets it never saw.

Why. A reader can check a transcription (collation) or an image map (are the boxes on the signs they are labelled
with?) only on images it did not train on: on its own training images it has learnt the labels, right or wrong. The
held-out split covers 24 documents; five folds cover all 1,448 tablets of lineara.xyz.

Folds are drawn by tablet (all faces and images of a tablet together). The SigLA drawings of a fold's tablets are left
out of that fold's training too, since 567 of SigLA's 661 tablets are also in lineara.xyz. Linear B crops stay in every
fold. The recipe is v3's (ConvNeXt-Tiny at 224 px, canvases on the GPU): stage 1 on Linear A + SigLA + Linear B, then
stage 2 on Linear A + SigLA. v3's class list is used, so the five models share one label space. There is no model
selection: each stage keeps its last epoch (OneCycle ends at a low rate), so nothing is chosen on the held-out tablets.
Seeds are fixed per fold.
Usage: train_classifier_kfold.py [EPOCHS1] [EPOCHS2] [--folds 0,1,2,3,4].
Outputs: models/cls_kfold{f}.pt; results/kfold/probs_f{f}.npz (per held-out box: image key, position, label, kind,
doc, and log-probabilities over the Linear A classes); results/kfold/summary.json.
"""
import json
import random
import sys
import time
from collections import Counter, defaultdict

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from config import WORK, stem
from train_classifier import CTX, build_model
from train_classifier_v2 import load_index
from train_classifier_v3 import ARCH, BATCH, CANVAS, EVAL_MARGIN, SIZE, Split
from train_classifier_v4 import build_store

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
EPOCHS1 = int(ARGS[0]) if len(ARGS) > 0 and ARGS[0].isdigit() else 12
EPOCHS2 = int(ARGS[1]) if len(ARGS) > 1 and ARGS[1].isdigit() else 8
K = 5
FOLDS = ([int(x) for x in sys.argv[sys.argv.index("--folds") + 1].split(",")] if "--folds" in sys.argv
         else list(range(K)))
LR1, LR2, WD, MIXUP = 3e-4, 1e-4, 0.05, 0.2
SEED = 7140
OUT = WORK / "results" / "kfold"


def fold_of_stems(stems: list) -> dict:
    order = sorted(stems)
    random.Random(SEED).shuffle(order)
    return {s: i % K for i, s in enumerate(order)}


def fit(model, split: Split, epochs: int, lr: float, tag: str, t0: float) -> None:
    """v3's training loop (class-balanced draws, mixup, label smoothing, AdamW + OneCycle) without per-epoch
    selection."""
    counts = Counter(split.y.tolist())
    weights = torch.tensor([1.0 / counts[c] ** 0.5 for c in split.y.tolist()], dtype=torch.float64)
    steps = len(split) // BATCH
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=WD)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=epochs * steps, pct_start=0.05)
    crit = nn.CrossEntropyLoss(label_smoothing=0.1)
    for ep in range(epochs):
        model.train()
        draw = torch.multinomial(weights, steps * BATCH, replacement=True).numpy()
        tl = 0.0
        for b in range(steps):
            x, y = split.batch(draw[b * BATCH:(b + 1) * BATCH], True)
            lam = float(np.random.beta(MIXUP, MIXUP))
            perm = torch.randperm(x.shape[0], device=x.device)
            x = lam * x + (1 - lam) * x[perm]
            with torch.autocast("cuda", dtype=torch.bfloat16):
                out = model(x)
                loss = lam * crit(out, y) + (1 - lam) * crit(out, y[perm])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step(); sched.step()
            tl += loss.item()
        print(f"  {tag} ep {ep + 1:>2} loss {tl / steps:.3f} ({time.time() - t0:.0f}s)", flush=True)


@torch.no_grad()
def log_probs(model, split: Split, la_cols: torch.Tensor) -> np.ndarray:
    model.eval()
    out = []
    for s in range(0, len(split), 128):
        x, _ = split.batch(np.arange(s, min(s + 128, len(split))), False)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = model(x).float()
        out.append(F.log_softmax(lg[:, la_cols], 1).cpu())
    return torch.cat(out).numpy().astype(np.float16)


def main():
    t0 = time.time()
    la, sg, lb = load_index("index.json"), load_index("index_sigla.json"), load_index("index_lb.json")
    meta = build_store("kfold_all", [(la, "lineara", {"train", "val", "test"}), (sg, "sigla", {"train", "val", "test"}),
                                     (lb, "lb", {"train", "val"})])
    ck = torch.load(WORK / "models" / "cls_v3.pt", map_location="cpu", weights_only=False)
    classes = ck["classes"]
    cidx = {c: i for i, c in enumerate(classes)}
    la_mask = torch.tensor(ck["la_mask"])
    la_cols = torch.nonzero(la_mask).flatten()
    la_classes = [classes[i] for i in la_cols.tolist()]
    src = meta["source"]
    stems = [stem(d) if d else "" for d in meta["doc"]]
    fold = fold_of_stems(sorted({s for s, x in zip(stems, src) if x == "lineara"}))
    device = torch.device("cuda")
    everything = Split(meta, cidx, device)
    print(f"canvases {meta['n']} (lineara {src.count('lineara')}, sigla {src.count('sigla')}, lb {src.count('lb')}); "
          f"{len(fold)} tablets in {K} folds; {time.time() - t0:.0f}s", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    summary_path = OUT / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    for f in FOLDS:
        seed = SEED + f
        random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
        held = [i for i in range(meta["n"]) if src[i] == "lineara" and fold.get(stems[i]) == f]
        out_of_fold = lambda i: src[i] == "lb" or fold.get(stems[i], -1) != f  # noqa: E731 (SigLA of held tablets out)
        s1 = [i for i in range(meta["n"]) if out_of_fold(i)]
        s2 = [i for i in s1 if src[i] != "lb"]
        print(f"fold {f}: held-out boxes {len(held)}, stage 1 {len(s1)}, stage 2 {len(s2)}", flush=True)
        model = build_model(len(classes), ARCH).to(device).to(memory_format=torch.channels_last)
        fit(model, Split(meta, cidx, device, s1, data=everything.data), EPOCHS1, LR1, f"f{f} stage1", t0)
        fit(model, Split(meta, cidx, device, s2, data=everything.data), EPOCHS2, LR2, f"f{f} stage2", t0)
        test = Split(meta, cidx, device, held, data=everything.data)
        lp = log_probs(model, test, la_cols.to(device))
        pred = [la_classes[j] for j in lp.argmax(1)]
        acc = defaultdict(lambda: [0, 0])
        for i, p in zip(held, pred):
            acc[meta["kind"][i]][0] += 1
            acc[meta["kind"][i]][1] += int(p == meta["label"][i])
        summary[str(f)] = {"held_out_boxes": len(held), "stage1_rows": len(s1), "stage2_rows": len(s2),
                           "top1": {k: ok / n for k, (n, ok) in acc.items()}}
        print(f"fold {f}: held-out top-1 " + ", ".join(f"{k} {ok / n:.3f} (n={n})" for k, (n, ok) in acc.items()),
              flush=True)
        np.savez_compressed(OUT / f"probs_f{f}.npz", logp=lp, classes=np.array(la_classes),
                            key=np.array([meta["key"][i] for i in held]), pos=np.array([meta["pos"][i] for i in held]),
                            label=np.array([meta["label"][i] for i in held]),
                            kind=np.array([meta["kind"][i] for i in held]), doc=np.array([meta["doc"][i] for i in held]))
        torch.save({"state_dict": {k: v.cpu() for k, v in model.state_dict().items()}, "classes": classes,
                    "la_mask": la_mask.tolist(), "size": SIZE, "arch": ARCH, "canvas": CANVAS, "ctx": CTX,
                    "eval_margin": EVAL_MARGIN, "pipeline": "v3_canvas", "fold": f, "k": K,
                    "held_out_stems": sorted(s for s, g in fold.items() if g == f)},
                   WORK / "models" / f"cls_kfold{f}.pt")
        summary_path.write_text(json.dumps(summary, indent=1), encoding="utf-8")
        del model, test
        torch.cuda.empty_cache()
    print(f"done ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
