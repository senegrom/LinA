"""Throwaway probe: corpus structure + a couple of affiliation-relevant counts.
Guards the R464 numeral pitfall: NEVER treat numeral/fraction codepoints as words.
"""
import json
import sys
sys.stdout.reconfigure(encoding="utf-8")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
print("records:", len(raw))
recs = list(raw.values())
print("sample keys:", sorted(recs[0].keys()))

# Show a couple of records to understand the 'words' field
for r in recs[:3]:
    print("---")
    for k in ("name", "site", "support", "words"):
        if k in r:
            val = r[k]
            print(f"  {k}: {repr(val)[:160]}")
