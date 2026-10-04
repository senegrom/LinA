"""Cross-validated readers with and without INSCRIBE renders (INSCRIBE-derived; models and outputs stay local).

The question: do relit 3D renders of Khania and Phaistos tablets (build_inscribe.py) improve reading of the
photographs and drawings of tablets the reader never saw? The held-out split has too few Khania and Phaistos signs
(KH5, PH6) to tell, so this runs train_classifier_kfold.py's design -- five folds by tablet, each model reading only
the tablets it never saw -- twice on the same indexes:
- TAG with renders: every render of a fold's tablets is left out of that fold's training, like its images and SigLA
  drawings; renders are drawn with weight w / views as in train_classifier_v3r.py (each physical sign once);
- TAG with --no-renders: the same folds, seeds, classes and schedule without them.
Folds are train_classifier_kfold.fold_of_stems over the lineara.xyz tablets (seed 7140), so they match the collation
readers'. Classes: the v3r base model's (models/cls_v3r_base.pt), shared by both arms. No model selection (each stage
keeps its last epoch).
Usage: train_classifier_kfold_v3r.py TAG [--no-renders] [--src-weight W] [--epochs E1 E2] [--folds 0,1,2,3,4]
Outputs: results/kfold_v3r_<TAG>/probs_f{f}.npz (per held-out lineara.xyz box: doc, kind, label, top-1, top-5) and
summary.json.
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

from config import WORK, stem
from train_classifier import build_model
from train_classifier_kfold import K, fold_of_stems
from train_classifier_v2 import load_index
from train_classifier_v3 import ARCH, BATCH, MIXUP, WD
from train_classifier_v3r import Split, build_store, predict

LR1, LR2 = 3e-4, 1e-4
SEED = 7140


def fit(model, split: Split, epochs: int, lr: float, src_weight: float, tag: str, t0: float) -> None:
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tag")
    ap.add_argument("--no-renders", action="store_true")
    ap.add_argument("--src-weight", type=float, default=1.0)
    ap.add_argument("--epochs", type=int, nargs=2, default=(12, 8))
    ap.add_argument("--folds", default=",".join(str(i) for i in range(K)))
    a = ap.parse_args()
    t0 = time.time()
    la, sg, lb = load_index("index.json"), load_index("index_sigla.json"), load_index("index_lb.json")
    ins = {} if a.no_renders else json.loads((WORK / "data" / "index_inscribe.json").read_text(encoding="utf-8"))["images"]
    specs = [(la, "lineara", {"train", "val", "test"}), (sg, "sigla", {"train", "val", "test"}), (lb, "lb", {"train", "val"})]
    if ins:
        specs.append((ins, "inscribe", {"train", "val", "test"}))
    meta = build_store({"all": specs}, f"kfold_{a.tag}")["all"]
    ck = torch.load(WORK / "models" / "cls_v3r_base.pt", map_location="cpu", weights_only=False)
    classes = ck["classes"]
    cidx = {c: i for i, c in enumerate(classes)}
    mask = torch.tensor(ck["la_mask"])
    src = meta["source"]
    stems = [stem(d) for d in meta["doc"]]
    fold = fold_of_stems(sorted({s for s, x in zip(stems, src) if x == "lineara"}))
    device = torch.device("cuda")
    everything = Split(meta, cidx, device)
    print(f"canvases {meta['n']} {dict(Counter(src))}; {len(fold)} tablets in {K} folds; {time.time() - t0:.0f}s",
          flush=True)
    out_dir = WORK / "results" / f"kfold_v3r_{a.tag}"
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_path = out_dir / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    summary["meta"] = {"renders": bool(ins), "src_weight": a.src_weight, "epochs": list(a.epochs)}
    for f in [int(x) for x in a.folds.split(",")]:
        seed = SEED + f
        random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
        held = [i for i in range(meta["n"]) if src[i] == "lineara" and fold.get(stems[i]) == f]
        s1 = [i for i in range(meta["n"]) if src[i] == "lb" or fold.get(stems[i], -1) != f]
        s2 = [i for i in s1 if src[i] != "lb"]
        print(f"fold {f}: held-out boxes {len(held)}, stage 1 {len(s1)}, stage 2 {len(s2)}", flush=True)
        model = build_model(len(classes), ARCH).to(device).to(memory_format=torch.channels_last)
        fit(model, Split(meta, cidx, device, s1, data=everything.data), a.epochs[0], LR1, a.src_weight, f"f{f} s1", t0)
        fit(model, Split(meta, cidx, device, s2, data=everything.data), a.epochs[1], LR2, a.src_weight, f"f{f} s2", t0)
        test = Split(meta, cidx, device, held, data=everything.data)
        pred, top5, y = predict(model, test, mask)
        top1_ok = pred == y
        top5_ok = np.array([t in t5 for t, t5 in zip(y, top5)])
        np.savez_compressed(out_dir / f"probs_f{f}.npz", doc=np.array(test.doc), kind=np.array(test.kind),
                            label=np.array(test.label), top1=top1_ok, top5=top5_ok,
                            pred=np.array([classes[int(p)] for p in pred]))
        acc = defaultdict(lambda: [0, 0])
        for k, ok in zip(test.kind, top1_ok):
            acc[k][0] += 1; acc[k][1] += int(ok)
        summary[str(f)] = {"held_out_boxes": len(held), "top1": {k: ok / n for k, (n, ok) in acc.items()}}
        print(f"fold {f}: " + ", ".join(f"{k} {ok / n:.3f} (n={n})" for k, (n, ok) in acc.items()), flush=True)
        summary_path.write_text(json.dumps(summary, indent=1), encoding="utf-8")
        del model, test
        torch.cuda.empty_cache()
    print(f"done ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
