"""Probe R376 - look at metrogram baseline signs in corpus."""
import json
import sys
import collections
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.load(open(DATA, encoding="utf-8"))

# Find tokens like L, J, B, K (alone), and DD-type fractions in corpus
tokens = collections.Counter()
for tid, rec in d.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for w in tw:
        tokens[str(w).strip()] += 1

# Look for known metrogram candidates
print("Single-char tokens:")
for t, c in tokens.most_common(200):
    if len(t.strip()) == 1 and not t.strip().isdigit():
        print(f"  {t!r:12s}: {c}")
print()

# Look for fractions and L/J/B/K-like tokens
print("Tokens of length 1-3 that could be fractions/metrograms:")
target = ["L", "J", "B", "K", "DD"]
for t in target:
    c = tokens.get(t, 0)
    print(f"  {t!r}: {c}")
print()

# Most common tokens overall
print("Top 30 tokens overall:")
for t, c in tokens.most_common(30):
    print(f"  {t!r:20s}: {c}")
