"""Find variant spellings of TIER-1 tokens (e.g. RU-KI-TO, JA-DI-KI-TE, KA-NA-KO, DI-KI-TE)."""
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

with open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

# collect every distinct token
all_tokens = {}
for tid, rec in d.items():
    if not isinstance(rec, dict):
        continue
    for t in rec.get("transliteratedWords") or []:
        s = str(t).strip()
        if not s or s in ("\n", "𐄁", "—"):
            continue
        all_tokens[s] = all_tokens.get(s, 0) + 1

print(f"Distinct token types: {len(all_tokens)}")
# search substrings
needles = ["DI-KI-TE", "DIKITE", "DIKITU", "RU-KI-TO", "RUKITO",
           "KA-NA-KO", "KANAKO", "MI-NA-SI", "MINASI",
           "JA-DI", "DI-KI",
           "I-DA-", "IDA",
           "JA-SA-SA", "SA-SA-RA",
           "I-PI-NA", "IPINA",
           "PA-TA-NE", "PATANE",
           "PA-RO", "PARO",
           "I-DU-NE", "IDUNE",
           "SI-RU", "MI-NU",
           "*301",
           "MA-RU",
           "KU-PA", "KIRE-TA",
           "KI-RE", "I-DA-MA"]
for n in needles:
    hits = sorted([(k, v) for k, v in all_tokens.items() if n in k], key=lambda x: -x[1])[:15]
    print(f"\nSubstring '{n}':  {len(hits)} hits")
    for k, v in hits:
        print(f"  {k}  x{v}")
