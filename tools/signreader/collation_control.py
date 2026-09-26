"""Collation, with a positive control: can the reader find wrong labels in a transcription?

For every box of the held-out documents (never seen in training), the chosen classifier set gives a probability for
each sign. A box is flagged when the reader prefers another sign by a log-probability ratio of at least THETA:
log p(top) - log p(transcribed label) >= THETA, where a label outside the reader's classes counts as unreadable (never
flagged).

Positive control. Copies of the held-out transcriptions are corrupted at a known rate: a fraction of the boxes get a
wrong label, drawn in two regimes:
  * 'random': a different sign among the 40 most frequent Linear A training labels;
  * 'near': numerals one stroke off (3 -> 4, 20 -> 30, ...), else a different syllabogram of the same series
    (same consonant in the transferred Linear B value, e.g. RO -> RA), else random.
Recall = planted errors flagged / planted; false flags = unmodified boxes flagged, per 1,000 signs. Both are reported
by image kind (photo, drawing) and threshold, with the precision a flag list would have at natural error rates of
1 %, 2 % and 5 %. Twenty draws per regime and kind; seeds fixed.

The unmodified labels' own flags (the reader disagreeing with the corpus with no corruption) are listed for inspection:
they are reader errors or real errata, and only the images can tell which.
Usage: collation_control.py [--cls v1,v3]. Outputs: results/collation_control.json, results/collation_flags.tsv.
"""
import json
import math
import random
import sys
from collections import Counter, defaultdict

import numpy as np
import torch
from PIL import Image, ImageOps

from config import WORK
from reader import Ensemble, default_choice

THETAS = (0.5, 1.0, 1.5, 2.0, 3.0, 4.0)
RATE = 0.05          # planted error rate per box
DRAWS = 20
SEED = 714
NUMERAL_STEPS = {"1": ("2",), "2": ("1", "3"), "3": ("2", "4"), "4": ("3", "5"), "5": ("4", "6"), "6": ("5", "7"),
                 "7": ("6", "8"), "8": ("7", "9"), "9": ("8",), "10": ("20",), "20": ("10", "30"),
                 "30": ("20", "40"), "40": ("30", "50"), "50": ("40", "60"), "60": ("50", "70"), "70": ("60", "80"),
                 "80": ("70", "90"), "90": ("80",), "100": ("200",), "200": ("100", "300"), "300": ("200", "400")}


def consonant(label: str) -> str | None:
    """The consonant series of a syllabogram label (RO -> R, A -> ''), None for anything else."""
    if not label.isalpha() or not label.isupper() or len(label) > 3:
        return None
    return label[:-1] if label[-1] in "AEIOU" else None


def corrupt(label: str, regime: str, frequent: list, by_series: dict, rng: random.Random) -> str:
    if regime == "near":
        if label in NUMERAL_STEPS:
            return rng.choice(NUMERAL_STEPS[label])
        c = consonant(label)
        if c is not None and len(by_series.get(c, [])) > 1:
            return rng.choice([x for x in by_series[c] if x != label])
    return rng.choice([x for x in frequent if x != label])


def main():
    versions = default_choice()[0]
    if "--cls" in sys.argv:
        versions = tuple(sys.argv[sys.argv.index("--cls") + 1].split(","))
    ens = Ensemble(versions)
    labels = ens.labels
    lidx = {l: i for i, l in enumerate(labels)}
    index = json.loads((WORK / "data" / "index.json").read_text(encoding="utf-8"))["images"]
    train_counts = Counter(b[4] for im in index.values() if im["split"] == "train" for b in im["boxes"])
    frequent = [l for l, _ in train_counts.most_common() if l in lidx and l != "RARE"][:40]
    by_series = defaultdict(list)
    for l in labels:
        c = consonant(l)
        if c is not None and train_counts.get(l, 0) >= 8:
            by_series[c].append(l)
    rows = []        # (image key, kind, doc, box index, gold label)
    logp = []
    for key, im in index.items():
        if im["split"] != "test" or not im["boxes"]:
            continue
        gray = ImageOps.grayscale(Image.open(im["path"]))
        p = ens.probs(gray, [tuple(b[:4]) for b in im["boxes"]]).clamp_min(1e-9).log()
        logp.append(p)
        rows += [(key, im["kind"], im["doc"], i, b[4]) for i, b in enumerate(im["boxes"])]
    logp = torch.cat(logp)
    top_lp, top_i = logp.max(1)

    def margin(i: int, label: str) -> float:
        """log p(top) - log p(label); None when the label is outside the reader's classes."""
        j = lidx.get(label)
        return None if j is None else float(top_lp[i] - logp[i, j])

    base = [margin(i, r[4]) for i, r in enumerate(rows)]
    out = {"classifiers": list(versions), "rate": RATE, "draws": DRAWS, "thetas": list(THETAS), "n_boxes": len(rows),
           "readable": sum(m is not None for m in base), "by_kind": {}}
    for kind in ("photo", "drawing"):
        idx = [i for i, r in enumerate(rows) if r[1] == kind and base[i] is not None]
        res = {"n": len(idx)}
        for regime in ("random", "near"):
            rng = random.Random(SEED + (regime == "near"))
            tallies = {t: [0, 0, 0, 0] for t in THETAS}      # planted, caught, clean, false flags
            for _ in range(DRAWS):
                planted = set(rng.sample(idx, max(1, round(RATE * len(idx)))))
                for i in idx:
                    if i in planted:
                        wrong = corrupt(rows[i][4], regime, frequent, by_series, rng)
                        m = margin(i, wrong)
                        for t in THETAS:
                            tallies[t][0] += 1
                            tallies[t][1] += int(m is not None and m >= t)
                    else:
                        for t in THETAS:
                            tallies[t][2] += 1
                            tallies[t][3] += int(base[i] >= t)
            curve = {}
            for t, (pl, ca, cl, ff) in tallies.items():
                recall, fpr = ca / pl, ff / cl
                curve[str(t)] = {"recall": recall, "false_flags_per_1000": 1000 * fpr,
                                 "precision_at": {f"{r:.0%}": (r * recall / (r * recall + (1 - r) * fpr)
                                                              if r * recall + (1 - r) * fpr else None)
                                                  for r in (0.01, 0.02, 0.05)}}
            res[regime] = curve
        out["by_kind"][kind] = res
    flags = sorted(((base[i], rows[i], labels[int(top_i[i])], float(top_lp[i].exp()))
                    for i in range(len(rows)) if base[i] is not None and base[i] >= 2.0), key=lambda f: -f[0])
    with (WORK / "results" / "collation_flags.tsv").open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("margin\timage\tkind\tdoc\tbox\ttranscribed\treader\treader_p\n")
        for m, (key, kind, doc, bi, gold), pred, pp in flags:
            fh.write(f"{m:.2f}\t{key}\t{kind}\t{doc}\t{bi}\t{gold}\t{pred}\t{pp:.3f}\n")
    out["natural_flags_at_2.0"] = Counter(f[1][1] for f in flags)
    (WORK / "results" / "collation_control.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for kind, res in out["by_kind"].items():
        print(f"{kind} (n = {res['n']} readable boxes)")
        for regime in ("random", "near"):
            print("  " + regime + ": " + " | ".join(
                f"theta {t}: recall {c['recall']:.2f}, false/1000 {c['false_flags_per_1000']:.0f}, prec@2% "
                f"{(c['precision_at']['2%'] or 0):.2f}" for t, c in res[regime].items()))
    print("natural flags at theta 2.0:", dict(out["natural_flags_at_2.0"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
