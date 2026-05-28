"""Quick probe: enumerate every token ending in -JE in the LinA corpus, with
site distribution. Also check for A-TA-NA and related stems."""
from __future__ import annotations
import json
from collections import Counter, defaultdict
from pathlib import Path

INSCR_PATH = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.load(INSCR_PATH.open(encoding="utf-8"))

# collect all syllabic-looking tokens ending in -JE
je_final = Counter()
je_site = defaultdict(Counter)
ata_na = Counter()
ata_na_site = defaultdict(Counter)
all_token_total = 0
all_tokens_set = set()

for tab_id, entry in data.items():
    if not isinstance(entry, dict):
        continue
    site = entry.get("site") or "?"
    tw = entry.get("transliteratedWords") or []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        all_tokens_set.add(s)
        all_token_total += 1
        if s.endswith("-JE") or s == "JE":
            je_final[s] += 1
            je_site[s][site] += 1
        if "A-TA-NA" in s or s.startswith("TA-NA") or s == "A-TA":
            ata_na[s] += 1
            ata_na_site[s][site] += 1

print(f"All token occurrences: {all_token_total}; distinct types: {len(all_tokens_set)}")
print("")
print(f"-JE final / JE tokens:")
for t, c in je_final.most_common():
    sites = ", ".join(f"{s}:{n}" for s, n in je_site[t].most_common())
    print(f"  {t:<24s} occ={c:<3d}  {sites}")

print("")
print("A-TA-NA / TA-NA-* / A-TA tokens:")
for t, c in ata_na.most_common():
    sites = ", ".join(f"{s}:{n}" for s, n in ata_na_site[t].most_common())
    print(f"  {t:<24s} occ={c:<3d}  {sites}")
