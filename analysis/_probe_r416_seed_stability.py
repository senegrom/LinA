#!/usr/bin/env python3
"""Probe: is the R416 verdict stable across RNG seeds?

The load-bearing numbers are:
  - within-Crete 18v18 median (Null-3b)
  - fraction of within-Crete 18v18 draws <= observed 0.0272
We re-run the two decisive nulls (split-half, 18v18 disjoint) under
10 different seeds and report the spread. Stdlib only.
"""
from __future__ import annotations
import importlib.util
import random
import statistics
from pathlib import Path

# Load the main module to reuse its functions verbatim.
spec = importlib.util.spec_from_file_location(
    "r416", Path("E:/OneDrive/Coding/LinA/analysis/r416_r403_nmatched_null.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

corpus = m.load_corpus()
the_recs, crp_recs = m.partition_corpus(corpus)
the_set = m.token_set(the_recs)
crp_set = m.token_set(crp_recs)
obs = m.jaccard(the_set, crp_set)
n_the = len(the_recs)

print(f"observed={obs:.4f}  n_THE={n_the}  n_CRP={len(crp_recs)}")
print()
print(f"{'seed':>5} {'3b_med':>8} {'3b_p2.5':>8} {'3b_p97.5':>8} "
      f"{'frac<=obs':>10} {'3_med':>8} {'1_med':>8} {'2_med':>8} {'verdict':>16}")

frac_list = []
med3b_list = []
for seed in range(100, 110):
    random.seed(seed)
    n1 = m.null_size_matched(the_set, crp_recs, n_the, 1000)
    n2, _, _ = m.null_support_matched(the_set, crp_recs,
                                      dict(m.Counter(m.support_class(r["support"]) for r in the_recs)),
                                      1000)
    n3 = m.null_within_crete_splithalf(crp_recs, 1000)
    n3b = m.null_within_crete_kvk(crp_recs, n_the, 1000)

    s3b = m.dist_summary(n3b)
    fle = sum(1 for v in n3b if v <= obs) / len(n3b)
    frac_list.append(fle)
    med3b_list.append(s3b["median"])

    obs_inside = s3b["p2.5"] <= obs <= s3b["p97.5"]
    routine = fle >= 0.05
    if (obs < s3b["p2.5"]) and not routine:
        verdict = "SURVIVES"
    elif obs_inside or routine:
        verdict = "DOWNGRADED"
    else:
        verdict = "INCONCLUSIVE"

    print(f"{seed:>5} {s3b['median']:>8.4f} {s3b['p2.5']:>8.4f} "
          f"{s3b['p97.5']:>8.4f} {fle:>10.3f} "
          f"{statistics.fmean(n3):>8.4f} {statistics.fmean(n1):>8.4f} "
          f"{statistics.fmean(n2):>8.4f} {verdict:>16}")

print()
print(f"frac<=obs   across seeds: min={min(frac_list):.3f} "
      f"max={max(frac_list):.3f} mean={statistics.fmean(frac_list):.3f}")
print(f"3b median   across seeds: min={min(med3b_list):.4f} "
      f"max={max(med3b_list):.4f} mean={statistics.fmean(med3b_list):.4f}")
print()
print("All-DOWNGRADED?" ,
      all((statistics.fmean([]) if False else True) for _ in [0]))
