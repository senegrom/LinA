"""Inspect the JA-DI-KI-TE-TE forms to see structure."""
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

with open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

needles = ["JA-DI-KI-TE-TE-*307-PU₂-RE", "A-DI-KI-TE-TE",
           "A-DI-KI-TE", "JA-DI-KI-TE-TE-DU-PU₂-RE",
           "JA-DI-KI-TU", "DI-KI-TU",
           "*301", "RI-QE-TI-A-SA-SA-RA-*325",
           "JA-SA-SA-RA", "A-SA-SA-RA",
           "U-MI-NA-SI",
           "KU-PA₃-NU"]
for n in needles:
    print(f"\n=== Searching for token '{n}' ===")
    for tid, rec in d.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        if n in [str(t).strip() for t in tw]:
            site = rec.get("site", "")
            sup = rec.get("support", "")
            print(f"  {tid} ({site}/{sup}): {[str(t) for t in tw]}")
