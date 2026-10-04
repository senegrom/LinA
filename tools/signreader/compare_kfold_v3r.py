"""Paired comparison of two cross-validated v3r runs (train_classifier_kfold_v3r.py) on the same held-out signs
(INSCRIBE-derived statistics when either run used renders).

Usage: compare_kfold_v3r.py [TAG_A TAG_B]   (default: kbase kren -- without and with the INSCRIBE renders)

Fixed before the render arm was run:
- primary: the Khania and Phaistos tablets (series KH and PH), photographs and drawings pooled, top-1 of B minus
  top-1 of A, two-sided p from a tablet-level sign-flip test (each tablet's difference in correct signs flipped as a
  block, 200,000 flips): signs of one tablet share a hand, a photograph and a drawing, so they are not independent
  trials;
- secondary: the same for each of the two series and for each view, the exact sign-level McNemar beside it;
- no harm: every document outside Khania and Phaistos pooled (49 of the 57 rendered faces are Khania and Phaistos
  tablets), same tests; Khania and Phaistos roundels, nodules and Za inscriptions (KHW, PHW, KHZ, PHZ) are reported
  per site only;
- effect sizes: the difference with a 95% percentile interval from 10,000 tablet bootstrap resamples.
Every fold's model reads only tablets it never saw, so the comparison covers all of lineara.xyz's tablets; a fold's
renders are left out with its tablet, so a Khania tablet is never read with the help of its own relief.
Output: <WORK>/results/compare_kfold_v3r_A_vs_B.json.
"""
import json
import sys
from collections import defaultdict

import numpy as np

from compare_v3r import mcnemar, site
from config import WORK, stem
from train_classifier_kfold import K

FLIPS, BOOT, SEED = 200_000, 10_000, 20261004
RENDER_SITES = {"KH", "PH"}


def load(tag: str) -> dict:
    out = {k: [] for k in ("doc", "kind", "label", "top1", "top5")}
    for f in range(K):
        d = np.load(WORK / "results" / f"kfold_v3r_{tag}" / f"probs_f{f}.npz")
        for k in out:
            out[k].extend(d[k].tolist())
    return out


def tablet_tests(rows: list, rng: np.random.Generator) -> dict:
    """rows: (tablet, a_ok, b_ok). Sign-flip p on per-tablet differences and a tablet-bootstrap interval."""
    diff, size = defaultdict(int), defaultdict(int)
    for t, a, b in rows:
        diff[t] += int(b) - int(a)
        size[t] += 1
    tabs = sorted(diff)
    d = np.array([diff[t] for t in tabs], dtype=np.float64)
    n = np.array([size[t] for t in tabs], dtype=np.float64)
    obs = d.sum()
    nz = d[d != 0]
    if len(nz) == 0:
        p = 1.0
    elif len(nz) <= 16:
        signs = ((np.arange(2 ** len(nz))[:, None] >> np.arange(len(nz))) & 1) * 2 - 1
        p = float(np.mean(np.abs(signs @ nz) >= abs(obs) - 1e-9))
    else:
        hits = 0
        for s in range(0, FLIPS, 20_000):
            signs = rng.integers(0, 2, size=(min(20_000, FLIPS - s), len(nz))) * 2 - 1
            hits += int(np.sum(np.abs(signs @ nz) >= abs(obs) - 1e-9))
        p = (hits + 1) / (FLIPS + 1)
    idx = rng.integers(0, len(tabs), size=(BOOT, len(tabs)))
    boot = d[idx].sum(1) / n[idx].sum(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"tablets": len(tabs), "tablets_changed": int(len(nz)), "signflip_p": p,
            "diff_ci95": [float(lo), float(hi)]}


def main():
    a_tag, b_tag = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ("kbase", "kren")
    A, B = load(a_tag), load(b_tag)
    if [(x, y, z) for x, y, z in zip(A["doc"], A["kind"], A["label"])] != \
            [(x, y, z) for x, y, z in zip(B["doc"], B["kind"], B["label"])]:
        raise SystemExit("the two runs scored different signs")
    rng = np.random.default_rng(SEED)
    groups = defaultdict(list)
    for i, doc in enumerate(A["doc"]):
        s, k = site(doc), A["kind"][i]
        keys = [f"all|{k}", "all|both", f"{s}|{k}", f"{s}|both"]
        if s in RENDER_SITES:
            keys += [f"KH+PH|{k}", "KH+PH|both"]
        elif not doc.startswith(("KH", "PH")):
            keys += [f"other|{k}", "other|both"]
        for key in keys:
            groups[key].append(i)
    res = {}
    for g, ids in sorted(groups.items()):
        n = len(ids)
        a1 = [A["top1"][i] for i in ids]; b1 = [B["top1"][i] for i in ids]
        only_a = sum(x and not y for x, y in zip(a1, b1)); only_b = sum(y and not x for x, y in zip(a1, b1))
        r = {"n": n, "top1_a": sum(a1) / n, "top1_b": sum(b1) / n,
             "top5_a": sum(A["top5"][i] for i in ids) / n, "top5_b": sum(B["top5"][i] for i in ids) / n,
             "diff_top1": (sum(b1) - sum(a1)) / n, "only_a": only_a, "only_b": only_b,
             "mcnemar_p": mcnemar(only_a, only_b)}
        if n >= 30:
            r.update(tablet_tests([(stem(A["doc"][i]), A["top1"][i], B["top1"][i]) for i in ids], rng))
        res[g] = r
    out = {"a": a_tag, "b": b_tag, "primary": "KH+PH|both", "no_harm": "other|both", "groups": res}
    path = WORK / "results" / f"compare_kfold_v3r_{a_tag}_vs_{b_tag}.json"
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    order = ["KH+PH|both", "KH+PH|photo", "KH+PH|drawing", "KH|both", "KH|photo", "KH|drawing", "PH|both",
             "PH|photo", "PH|drawing", "other|both", "other|photo", "other|drawing", "all|both", "all|photo",
             "all|drawing"]
    for g in order + sorted(k for k in res if k not in order and k.endswith("|both") and res[k]["n"] >= 100):
        if g not in res:
            continue
        r = res[g]
        extra = (f"  tablets {r['tablets']:>4} sign-flip p {r['signflip_p']:.4f}  diff {r['diff_top1']:+.3f} "
                 f"[{r['diff_ci95'][0]:+.3f}, {r['diff_ci95'][1]:+.3f}]") if "signflip_p" in r else ""
        print(f"{g:<14} n {r['n']:>5}  top1 {r['top1_a']:.3f} -> {r['top1_b']:.3f}  top5 {r['top5_a']:.3f} -> "
              f"{r['top5_b']:.3f}  only A {r['only_a']:>4} only B {r['only_b']:>4}  McNemar p {r['mcnemar_p']:.4f}"
              + extra)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
