"""Choose the reader's classifier set on the validation split. Every non-empty subset of the trained classifiers
(v1, v2, v3, where present; v3 also with test-time windows at several margins, 'v3tta') is scored by per-box top-1
on the val split's true boxes, probabilities averaged as the reader averages them; the criterion is the mean of the
photo and drawing accuracy, as in training (ties go to the smaller set). The test split is not touched.
Output: results/classifier_choice.json (reader.py's default classifier set and v3 window margins).
"""
import itertools
import json
import sys
from collections import defaultdict

import torch
from PIL import Image, ImageOps

from config import WORK
from reader import CHOICE, CLASSIFIERS, TTA_MARGINS, Ensemble
from train_classifier_v3 import EVAL_MARGIN


def main():
    index = json.loads((WORK / "data" / "index.json").read_text(encoding="utf-8"))
    avail = [v for v, f in CLASSIFIERS.items() if (WORK / "models" / f).exists()]
    members = {v: Ensemble((v,)) for v in avail}
    if "v3" in avail:
        members["v3tta"] = Ensemble(("v3",), TTA_MARGINS)
    labels = sorted(set().union(*(m.labels for m in members.values())))
    lidx = {l: i for i, l in enumerate(labels)}
    rows, probs = [], {v: [] for v in members}
    for im in index["images"].values():
        if im["split"] != "val" or not im["boxes"]:
            continue
        gray = ImageOps.grayscale(Image.open(im["path"]))
        boxes = [tuple(b[:4]) for b in im["boxes"]]
        for v, m in members.items():
            full = torch.zeros(len(boxes), len(labels))
            full[:, [lidx[l] for l in m.labels]] = m.probs(gray, boxes)
            probs[v].append(full)
        rows += [(im["kind"], b[4]) for b in im["boxes"]]
    probs = {v: torch.cat(p) for v, p in probs.items()}
    results = {}
    for r in range(1, len(members) + 1):
        for combo in itertools.combinations(members, r):
            if "v3" in combo and "v3tta" in combo:
                continue
            pred = (sum(probs[v] for v in combo) / len(combo)).argmax(1).tolist()
            acc = defaultdict(lambda: [0, 0])
            for (kind, gold), k in zip(rows, pred):
                acc[kind][0] += 1
                acc[kind][1] += int(labels[k] == gold)
            res = {kind: ok / n for kind, (n, ok) in acc.items()}
            res["score"] = (res["photo"] + res["drawing"]) / 2
            results["+".join(combo)] = res
    best = max(results, key=lambda c: (round(results[c]["score"], 12), -c.count("+"), -c.count("tta")))
    for c, res in sorted(results.items(), key=lambda kv: -kv[1]["score"]):
        print(f"{c:<16} val top-1 photo {res['photo']:.4f} drawing {res['drawing']:.4f} mean {res['score']:.4f}"
              + ("   <- chosen" if c == best else ""))
    chosen = best.split("+")
    out = {"versions": ["v3" if v == "v3tta" else v for v in chosen],
           "tta_margins": list(TTA_MARGINS) if "v3tta" in chosen else [EVAL_MARGIN],
           "criterion": "val per-box top-1, mean of photo and drawing (true boxes)",
           "n_val_boxes": len(rows), "candidates": results}
    CHOICE.parent.mkdir(exist_ok=True)
    CHOICE.write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
