"""Verify the across-word boundary count is genuine, not a tokenizer bug.

Count, per inscription, runs of >=2 consecutive TOKEN entries (these are the
only places a token|token boundary bigram can form).  If almost every section
is a single token (PN then NUMERAL/LOGO), the low across-word count is REAL
structure (tabular ledger: one word per cell), not a parser artifact.
"""
from __future__ import annotations
import json, re, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
import importlib.util
spec = importlib.util.spec_from_file_location(
    "r496", "E:/OneDrive/Coding/LinA/analysis/r496_sign_collocation_ngram.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

records, n_records, _ = m.load()
sec_lengths = Counter()      # how many tokens per section
runs2plus = 0
total_sections = 0
example_runs = []
for r in records:
    for sec in r["sections"]:
        total_sections += 1
        sec_lengths[len(sec)] += 1
        if len(sec) >= 2:
            runs2plus += 1
            if len(example_runs) < 25:
                example_runs.append((r["id"], r["reg"],
                                     ["-".join(t) for t in sec]))

print("total token-sections:", total_sections)
print("section length (in #tokens) distribution:",
      dict(sorted(sec_lengths.items())))
print("sections with >=2 adjacent tokens:", runs2plus,
      f"({100*runs2plus/total_sections:.1f}% of sections)")
print("\nExample multi-token sections (where across-word bigrams form):")
for rid, reg, toks in example_runs:
    print(f"  [{rid:<10} {reg:<5}] {toks}")

# also: confirm across-word bigram total matches the main script
aw = m.across_word_bigrams(records)
print("\nacross-word boundary bigram occurrences:", sum(aw.values()),
      "types:", len(aw))
print("top across-word boundary bigrams:", aw.most_common(15))
