"""Quick probe: find RA2 occurrences and -RA2-final tokens in the corpus."""
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, "r", encoding="utf-8") as f:
    d = json.load(f)

ct = 0
ra2_final_tokens = {}
ra2_anywhere = {}
samples = []

for tid, rec in d.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for w in tw:
        s = str(w).strip()
        if "RA2" in s:
            ct += 1
            ra2_anywhere[s] = ra2_anywhere.get(s, 0) + 1
            if len(samples) < 25:
                samples.append((tid, s))
        if "-" in s:
            parts = s.split("-")
            if len(parts) >= 2 and parts[-1] == "RA2":
                ra2_final_tokens[s] = ra2_final_tokens.get(s, 0) + 1

print("Tokens containing 'RA2':", ct)
print()
print("ANYWHERE-RA2 token frequency (top 30):")
for t, c in sorted(ra2_anywhere.items(), key=lambda kv: -kv[1])[:30]:
    print(f"  {t:<20} {c}")
print()
print("-RA2-FINAL tokens (length>=2 syllabograms):")
for t, c in sorted(ra2_final_tokens.items(), key=lambda kv: -kv[1]):
    print(f"  {t:<20} {c}")
print()
print(f"Total distinct -RA2-final tokens: {len(ra2_final_tokens)}")
print(f"Total -RA2-final occurrences:     {sum(ra2_final_tokens.values())}")
print()
print("Sample raw matches (first 25):")
for t, s in samples:
    print(f"  [{t}] {s}")
