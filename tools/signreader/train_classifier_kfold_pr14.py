"""PR #14 comparison, step 2 (training): cross-validated readers trained on one arm's lineara.xyz maps and pictures.
Each fold's model reads the tablets it never saw, under both label sets. The design is registered in
compare_kfold_pr14.py; the data come from build_pr14.py (<WORK>/pr14).

Usage: train_classifier_kfold_pr14.py ARM TAG [--seed-offset N] [--epochs E1 E2] [--folds 0,1,2,3,4]
  ARM a (lineara.xyz 9c81beb) or b (PR #14). TAG names the run; the registered runs are
  `a a`, `b b` and `a a2 --seed-offset 100` (the noise control).

The recipe is the kbase run of train_classifier_kfold_v3r.py (no renders), with the same code:
- canvases: v3's (ConvNeXt-Tiny at 224 px, train_classifier_v3.context_canvas), held on the GPU;
- folds: <WORK>/pr14/folds.json (train_classifier_kfold.fold_of_stems over arm a's tablets, identical to kbase's);
- classes: <WORK>/pr14/classes.json, shared by every run;
- training: stage 1 lineara.xyz + SigLA + Linear B, 12 epochs at LR 3e-4; stage 2 without Linear B, 8 epochs at
  1e-4 (train_classifier_kfold_v3r.fit: class-balanced draws, mixup 0.2, label smoothing 0.1, AdamW + OneCycle);
- no model selection: each stage keeps its last epoch;
- seed 7140 + N + fold.
A fold's tablets are left out of its training in every Linear A source (lineara.xyz images and SigLA drawings).
Linear B stays in every fold. The two arms differ only in the lineara.xyz index (and thus in the training crops).

Evaluation: each fold's model reads two sets of its held-out tablets. The crops of each set are identical in every
run:
  new  every kept box of arm b's index (PR #14's boxes, labels and pictures): the corrected labels;
  old  every kept box of arm a's index (9c81beb's): the old labels.
Images that differ between the arms (build_pr14.py's changed images) are rendered from both indexes. The other
arm's version of each is an evaluation-only row, never trained on. Every other image is identical in both arms, and
its rows serve both sets.
Outputs: <WORK>/pr14/results/kfold_<TAG>/probs_f{f}.npz (per evaluation record: set, key, pos, doc, kind, label,
pred, top1, top5) and summary.json; canvases in <WORK>/pr14/cache/kfold_<TAG>.npy.
"""
import argparse
import json
import random
import sys
import time
from collections import Counter, defaultdict

import numpy as np
import torch
from PIL import Image, ImageOps

import build_pr14
import train_classifier_kfold
import train_classifier_v2
from config import WORK, stem
from train_classifier import build_model
from train_classifier_kfold_v3r import LR1, LR2, fit
from train_classifier_v3 import ARCH, CANVAS, context_canvas
from train_classifier_v3r import Split, predict

PR14 = build_pr14.PR14
CACHE = PR14 / "cache"
TRAIN_SOURCES = ("lineara", "sigla", "lb")


def check_inputs(folds: dict, manifest: dict) -> None:
    """build_pr14 copies these constants to stay torch-free; they must agree with the trainers'. The indexes must be
    the ones build_pr14 wrote, and the SigLA and Linear B indexes the pinned ones."""
    if build_pr14.EXCLUDE != train_classifier_v2.EXCLUDE or build_pr14.MIN_TRAIN != train_classifier_v2.MIN_TRAIN:
        raise SystemExit("build_pr14.EXCLUDE / MIN_TRAIN differ from train_classifier_v2's")
    if build_pr14.K != train_classifier_kfold.K or build_pr14.FOLD_SEED != train_classifier_kfold.SEED:
        raise SystemExit("build_pr14.K / FOLD_SEED differ from train_classifier_kfold's")
    if train_classifier_kfold.fold_of_stems(sorted(folds)) != folds:
        raise SystemExit("folds.json is not train_classifier_kfold.fold_of_stems of its tablets")
    for arm in ("a", "b"):
        if build_pr14.sha256((PR14 / "data" / f"index_{arm}.json").read_bytes()) != manifest["index_sha256"][arm]:
            raise SystemExit(f"index_{arm}.json changed after build_pr14.py wrote it")
    for name, key in (("index_sigla.json", "sigla_index_sha256"), ("index_lb.json", "lb_index_sha256")):
        if build_pr14.sha256((WORK / "data" / name).read_bytes()) != manifest["pinned"][key] and not manifest["unpinned"]:
            raise SystemExit(f"{name} differs from the pinned index")


def build_store(specs: list, tag: str) -> dict:
    """One canvas per box that v3's store keeps, in spec and index order (as train_classifier_v3r.build_store), with
    each row's image key and box position recorded. specs: (images, source, splits)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    todo = []
    for images, source, splits in specs:
        for key, im in images.items():
            if im["split"] in splits:
                pos = build_pr14.classifier_boxes(im)
                if pos:
                    todo.append((key, im, source, pos))
    n = sum(len(p) for *_, p in todo)
    path = CACHE / f"kfold_{tag}.npy"
    mm = np.lib.format.open_memmap(path, mode="w+", dtype=np.uint8, shape=(max(n, 1), CANVAS, CANVAS))
    meta = {"path": str(path), "box": np.zeros((max(n, 1), 4), np.float32), "label": [], "kind": [], "source": [],
            "views": [], "doc": [], "key": [], "pos": []}
    i = 0
    for key, im, source, pos in todo:
        try:
            gray = ImageOps.grayscale(Image.open(im["path"]))
        except OSError:
            if source in ("lineara", "eval_other"):
                raise SystemExit(f"cannot read {im['path']}: the evaluation sets would differ between runs")
            continue
        for p in pos:
            arr, cb = context_canvas(gray, im["boxes"][p][:4])
            mm[i] = arr
            meta["box"][i] = cb
            meta["label"].append(im["boxes"][p][4]); meta["kind"].append(im["kind"]); meta["source"].append(source)
            meta["views"].append(1); meta["doc"].append(im["doc"]); meta["key"].append(key); meta["pos"].append(p)
            i += 1
    mm.flush()
    del mm
    meta["n"] = i
    meta["box"] = meta["box"][:max(i, 1)]
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arm", choices=("a", "b"))
    ap.add_argument("tag")
    ap.add_argument("--seed-offset", type=int, default=0)
    ap.add_argument("--epochs", type=int, nargs=2, default=(12, 8))
    ap.add_argument("--folds", default=",".join(str(i) for i in range(build_pr14.K)))
    a = ap.parse_args()
    t0 = time.time()
    read = lambda name: json.loads((PR14 / name).read_text(encoding="utf-8"))  # noqa: E731
    folds = read("folds.json")["fold"]
    manifest = read("manifest.json")
    check_inputs(folds, manifest)
    cl = read("classes.json")
    classes, mask = cl["classes"], torch.tensor(cl["la_mask"])
    cidx = {c: i for i, c in enumerate(classes)}
    changed = set(read("eval_sets.json")["changed_images"])
    index = {arm: read(f"data/index_{arm}.json")["images"] for arm in ("a", "b")}
    own, other = index[a.arm], index["b" if a.arm == "a" else "a"]
    for key in (set(own) | set(other)) - changed:
        x, y = own.get(key), other.get(key)
        if not (x and y and x["path"] == y["path"] and [b[:5] for b in x["boxes"]] == [b[:5] for b in y["boxes"]]):
            raise SystemExit(f"{key} differs between the arms but is not among build_pr14's changed images")
    sigla = train_classifier_v2.load_index("index_sigla.json")
    lb = train_classifier_v2.load_index("index_lb.json")
    every = {"train", "val", "test"}
    specs = [(own, "lineara", every), (sigla, "sigla", every), (lb, "lb", {"train", "val"}),
             ({k: other[k] for k in sorted(changed) if k in other}, "eval_other", every)]
    meta = build_store(specs, a.tag)
    src = meta["source"]
    stems = [stem(d) for d in meta["doc"]]
    missing = sorted({s for s, x in zip(stems, src) if x in ("lineara", "eval_other") and s not in folds})
    if missing:
        raise SystemExit(f"lineara.xyz tablets without a fold: {missing[:5]}")
    device = torch.device("cuda")
    everything = Split(meta, cidx, device)
    print(f"arm {a.arm} tag {a.tag}: canvases {meta['n']} {dict(Counter(src))}; {len(folds)} tablets in "
          f"{build_pr14.K} folds; classes {len(classes)}; {time.time() - t0:.0f}s", flush=True)
    own_set, other_set = ("old", "new") if a.arm == "a" else ("new", "old")
    out_dir = PR14 / "results" / f"kfold_{a.tag}"
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_path = out_dir / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    summary["meta"] = {"arm": a.arm, "seed_offset": a.seed_offset, "epochs": list(a.epochs), "classes": len(classes),
                       "canvases": dict(Counter(src)), "index_sha256": manifest["index_sha256"]}
    for f in [int(x) for x in a.folds.split(",")]:
        seed = train_classifier_kfold.SEED + a.seed_offset + f
        random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
        s1 = [i for i in range(meta["n"]) if src[i] == "lb" or (src[i] in TRAIN_SOURCES and folds.get(stems[i], -1) != f)]
        s2 = [i for i in s1 if src[i] != "lb"]
        held = [i for i in range(meta["n"]) if src[i] in ("lineara", "eval_other") and folds[stems[i]] == f]
        print(f"fold {f}: stage 1 {len(s1)}, stage 2 {len(s2)}, evaluation rows {len(held)}", flush=True)
        model = build_model(len(classes), ARCH).to(device).to(memory_format=torch.channels_last)
        fit(model, Split(meta, cidx, device, s1, data=everything.data), a.epochs[0], LR1, 1.0, f"f{f} s1", t0)
        fit(model, Split(meta, cidx, device, s2, data=everything.data), a.epochs[1], LR2, 1.0, f"f{f} s2", t0)
        test = Split(meta, cidx, device, held, data=everything.data)
        pred, top5, y = predict(model, test, mask)
        rec = defaultdict(list)
        acc = defaultdict(lambda: [0, 0])
        for r, i in enumerate(held):
            sets = [other_set] if src[i] == "eval_other" else ([own_set] if meta["key"][i] in changed
                                                                else [own_set, other_set])
            for s in sets:
                for k, v in (("set", s), ("key", meta["key"][i]), ("pos", meta["pos"][i]), ("doc", meta["doc"][i]),
                             ("kind", meta["kind"][i]), ("label", meta["label"][i]),
                             ("pred", classes[int(pred[r])]), ("top1", bool(pred[r] == y[r])),
                             ("top5", bool(y[r] in top5[r]))):
                    rec[k].append(v)
                acc[(s, meta["kind"][i])][0] += 1
                acc[(s, meta["kind"][i])][1] += int(pred[r] == y[r])
        np.savez_compressed(out_dir / f"probs_f{f}.npz", **{k: np.array(v) for k, v in rec.items()})
        summary[str(f)] = {"stage1_rows": len(s1), "stage2_rows": len(s2), "evaluation_rows": len(held),
                           "top1": {f"{s}|{k}": ok / n for (s, k), (n, ok) in sorted(acc.items())}}
        print(f"fold {f}: " + ", ".join(f"{s}|{k} {ok / n:.3f} (n={n})" for (s, k), (n, ok) in sorted(acc.items())),
              flush=True)
        summary_path.write_text(json.dumps(summary, indent=1), encoding="utf-8")
        del model, test
        torch.cuda.empty_cache()
    print(f"done ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
