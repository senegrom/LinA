"""Probe *301 HT Wa nodules to understand the data structure."""
import json
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

with open(CORPUS_PATH, encoding="utf-8") as f:
    data = json.load(f)

ht_wa = {k: v for k, v in data.items() if k.startswith("HTWa")}
print(f"Total HTWa entries: {len(ht_wa)}")

# Find *301 nodules
star301 = {}
for k, v in ht_wa.items():
    tw = v.get("transliteratedWords", []) or []
    if "*301" in tw:
        star301[k] = v
print(f"HTWa with *301: {len(star301)}")

# Print 20 sample records with full structure
print("\n===== SAMPLE RECORDS =====")
items = list(star301.items())
for i, (k, v) in enumerate(items[:20]):
    print(f"\n--- {k} ---")
    for key, val in v.items():
        if key == "transliteratedWords":
            print(f"  transliteratedWords: {val}")
        else:
            print(f"  {key}: {val!r}")

# What fields appear?
print("\n===== FIELDS PRESENT =====")
all_fields = Counter()
for v in star301.values():
    for key in v.keys():
        all_fields[key] += 1
for f, c in all_fields.most_common():
    print(f"  {f}: {c}")

# Sample non-301 HTWa for comparison
non_301 = {k: v for k, v in ht_wa.items() if "*301" not in (v.get("transliteratedWords", []) or [])}
print(f"\nNon-*301 HTWa: {len(non_301)}")
print("Sample 5 non-*301:")
for k, v in list(non_301.items())[:5]:
    print(f"  {k}: tw={v.get('transliteratedWords')}")

# Examine the quantity pattern for *301
print("\n===== *301 + QUANTITY PATTERNS =====")
qty_patterns = Counter()
for k, v in star301.items():
    tw = v.get("transliteratedWords", []) or []
    # find *301 positions
    for i, t in enumerate(tw):
        if t == "*301":
            ctx = tw[max(0, i-3):i+4]
            qty_patterns[tuple(ctx)] += 1

for pat, c in qty_patterns.most_common(40):
    print(f"  {c:>4}  {pat}")
