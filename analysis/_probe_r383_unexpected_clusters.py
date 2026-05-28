"""Probe candidate UNEXPECTED clusters from r383: DU-RE-ZA-SE/KU-RA/SA-MA/PA-JA-RE
and KI/NE/A-RA/TA-NA-TI clusters, list representative inscriptions."""
import json
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

with open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

target_sets = [
    ("DU-RE-ZA-SE_cluster", {"DU-RE-ZA-SE", "KU-RA", "PA-JA-RE", "RU-MA-TA",
                              "SA-MA", "*131B", "MI"}),
    ("KI_NE_cluster",       {"KI", "NE", "A-RA", "TA-NA-TI", "*21F-TU-NE",
                              "DI-KI-SE", "AU"}),
    ("TA_RE_cluster",       {"TA", "RE", "CYP+D", "*560", "*131C", "JU"}),
    ("PA_22F_cluster",      {"PA", "*22F", "*305", "*21F", "MA-DI", "*412+E",
                              "*904", "I-JA"}),
]

for name, signs in target_sets:
    print(f"\n=== {name}  (signs: {sorted(signs)}) ===")
    matches = []
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        if not tw:
            continue
        toks = {str(w).strip() for w in tw}
        hits = signs & toks
        if len(hits) >= 2:
            matches.append((tid, rec.get("site", ""), rec.get("support", ""),
                            sorted(hits), tw))
    matches.sort(key=lambda x: -len(x[3]))
    print(f"  Total inscriptions with >=2 signature signs: {len(matches)}")
    for (tid, site, sup, hits, tw) in matches[:8]:
        print(f"  {tid:8s} {site:18s} {sup:18s} hits={hits}")
        print(f"    tw: {tw}")
