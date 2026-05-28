"""Final probe: enumerate every -RA2-final TOKEN (length>=2 syllabograms)
using the canonical sign-name 'RA₂'.
"""
import json
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, "r", encoding="utf-8") as f:
    d = json.load(f)

RA2 = "RA₂"  # 'RA₂'

ra2_final_tokens = Counter()
single_ra2 = 0
ra2_total_in_token_pos = 0

for tid, rec in d.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        # check sign sequence
        if "-" in s:
            parts = s.split("-")
            if RA2 in parts:
                ra2_total_in_token_pos += parts.count(RA2)
            if len(parts) >= 2 and parts[-1] == RA2:
                ra2_final_tokens[s] += 1
        else:
            if s == RA2:
                single_ra2 += 1
                ra2_total_in_token_pos += 1

print(f"Single-sign tokens 'RA₂': {single_ra2}")
print(f"RA₂ sign in multi-sign tokens (any position): {ra2_total_in_token_pos}")
print(f"Distinct -RA₂-final TOKENS (N>=2): {len(ra2_final_tokens)}")
print(f"Occurrences of -RA₂-final tokens: {sum(ra2_final_tokens.values())}")
print()
print("Distinct -RA₂-final tokens sorted by occurrence:")
for t, c in sorted(ra2_final_tokens.items(), key=lambda kv: (-kv[1], kv[0])):
    print(f"  {t:<22} {c}")
