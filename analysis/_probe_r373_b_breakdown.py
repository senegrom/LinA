"""Diagnostic: break down Hypothesis B (plural/collective) by token.
Is the B PASS driven entirely by SA-RA₂'s tablet context, or do other
-RA₂ tokens also show plural/multi-entity context?
"""
import json
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
RA2 = "RA₂"

with open(DATA, "r", encoding="utf-8") as f:
    data = json.load(f)

# Re-extract -RA2-final tokens per tablet
import re
re_int = re.compile(r"^\d+$")

def is_int(s):
    if re_int.fullmatch(s): return True
    # also LinA numeric Unicode
    return any(0x10740 <= ord(c) <= 0x1077F for c in s)

per_token = Counter()
per_token_nums = {}  # token -> list of (tid, n_nums, max_int)

for tid, rec in data.items():
    if not isinstance(rec, dict): continue
    tw = rec.get("transliteratedWords") or []
    # collect numerals and tokens
    nums = []
    tokens = []
    for w in tw:
        s = str(w).strip()
        if not s: continue
        if is_int(s):
            nums.append(s)
            continue
        if "-" in s:
            parts = s.split("-")
            if len(parts) >= 2 and parts[-1] == RA2:
                tokens.append(s)
    # Compute max int
    max_int = 0
    for n in nums:
        try:
            v = int(n)
            if v > max_int: max_int = v
        except ValueError:
            pass
    for tok in tokens:
        per_token[tok] += 1
        per_token_nums.setdefault(tok, []).append((tid, len(nums), max_int))

print("Per-token plural-context breakdown:")
print(f"{'TOKEN':<22} {'OCC':>4} {'#TBL-W-NUM':>11} {'%MULTI-NUM':>11} {'%MAX>=2':>9}")
print("-" * 72)
for tok in sorted(per_token, key=lambda t: -per_token[t]):
    rows = per_token_nums[tok]
    with_num = [r for r in rows if r[1] >= 1]
    multi = [r for r in rows if r[1] >= 2]
    high = [r for r in rows if r[2] >= 2]
    n = len(rows)
    print(f"{tok:<22} {n:>4} {len(with_num):>11} "
          f"{(len(multi)/max(len(with_num),1))*100:>10.1f}% "
          f"{(len(high)/max(len(with_num),1))*100:>8.1f}%")

# What does B look like if we EXCLUDE SA-RA2 (the dominant carrier)?
excluded_token = "SA-RA₂"
n_total_excl = 0
n_with_num_excl = 0
n_with_multi_excl = 0
n_with_high_excl = 0
for tok, rows in per_token_nums.items():
    if tok == excluded_token: continue
    for tid, n_nums, max_int in rows:
        n_total_excl += 1
        if n_nums >= 1:
            n_with_num_excl += 1
            if n_nums >= 2: n_with_multi_excl += 1
            if max_int >= 2: n_with_high_excl += 1

print()
print(f"Excluding SA-RA₂ (the dominant carrier):")
print(f"  Total non-SA-RA₂ -RA₂ occurrences         : {n_total_excl}")
print(f"  With numerals on tablet                    : {n_with_num_excl}")
print(f"    of those, with multiple numerals         : {n_with_multi_excl} "
      f"({(n_with_multi_excl/max(n_with_num_excl,1))*100:.1f}%)")
print(f"    of those, with any numeral >=2            : {n_with_high_excl} "
      f"({(n_with_high_excl/max(n_with_num_excl,1))*100:.1f}%)")
