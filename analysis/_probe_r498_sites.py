#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R498 probe 4: confirm full site vocabulary so OFF_ISLAND set is complete,
and verify PH11 stroke-token + the HTW231d/e/f 'None' artifact in raw."""
import sys, json, collections
sys.stdout.reconfigure(encoding="utf-8")
RAW = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))

sites = collections.Counter(r.get("site") for r in RAW.values() if isinstance(r, dict))
print("ALL SITES (full census):")
for s, c in sites.most_common():
    print(f"  {str(s):24s} {c}")

# Off-Crete identification: list sites that are islands/non-Crete
print("\nKnown non-Crete (Aegean) findspots present:")
for s in ("Thera", "Kea", "Keos", "Samothrace", "Milos", "Melos", "Kythera",
          "Naxos", "Mikonos", "Delos"):
    if s in sites:
        print(f"  {s}: {sites[s]}")

# raw of the artifacts / oddities
for rid in ("HTW231a", "HTW231b", "HTW231c", "HTW231d", "HTW231e", "HTW231f",
            "PH11", "THEtab.5", "SAMWe4"):
    rec = RAW.get(rid)
    if rec:
        print(f"\n[{rid}] support={rec.get('support')!r} site={rec.get('site')!r}")
        print(f"   transliteratedWords = {rec.get('transliteratedWords')!r}")
        print(f"   words = {rec.get('words')!r}")
        print(f"   translatedWords = {rec.get('translatedWords')!r}")
        print(f"   transcription = {rec.get('transcription')!r}")
