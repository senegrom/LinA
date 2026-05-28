"""R399 probe: detection of *301 sign and unicode encoding."""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

# Show example token forms in the early sub-corpus to understand encoding
EARLY_TAGS = {"MMI", "MMIA", "MMIB", "MMII", "MMIIA", "MMIIB",
              "MMIII", "MMIIIA", "MMIIIB"}

# Find any *301 mentions
star_301 = []
ata_i = []
ja_sa = []
una_ka = []
i_pi = []
si_ru = []
me_endings = []  # -ME / -JE final phonetic
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for t in tw:
        ts = str(t).strip()
        if "*301" in ts or "301" in ts:
            star_301.append((tid, ts))
        if "A-TA-I" in ts:
            ata_i.append((tid, ts))
        if "JA-SA-SA" in ts:
            ja_sa.append((tid, ts))
        if "U-NA-KA" in ts:
            una_ka.append((tid, ts))
        if "I-PI-NA" in ts:
            i_pi.append((tid, ts))
        if "SI-RU-TE" in ts:
            si_ru.append((tid, ts))

print(f"*301-bearing tokens: {len(star_301)}")
for tid, t in star_301[:30]:
    print(f"   {tid:14s}  {t}")

print(f"\nA-TA-I... tokens: {len(ata_i)}")
for tid, t in collections.Counter([(t,) for tid, t in ata_i]).most_common(20):
    print(f"   {t}")

print(f"\nJA-SA-SA... tokens: {len(ja_sa)}")
for tid, t in ja_sa[:20]:
    print(f"   {tid:14s}  {t}")

print(f"\nU-NA-KA... tokens: {len(una_ka)}")
for tid, t in una_ka[:20]:
    print(f"   {tid:14s}  {t}")

print(f"\nI-PI-NA... tokens: {len(i_pi)}")
for tid, t in i_pi[:20]:
    print(f"   {tid:14s}  {t}")

print(f"\nSI-RU-TE tokens: {len(si_ru)}")
for tid, t in si_ru[:20]:
    print(f"   {tid:14s}  {t}")

# Phaistos MM II - what tokens?
print("\n--- PHAISTOS MM II TOKENS (sample) ---")
for tid, rec in list(inscr.items()):
    if not isinstance(rec, dict):
        continue
    if rec.get("site") != "Phaistos":
        continue
    if (rec.get("context") or "").strip() != "MMII":
        continue
    tw = rec.get("transliteratedWords") or []
    sup = rec.get("support") or ""
    nonempty = [str(t).strip() for t in tw if str(t).strip() and str(t).strip() not in {"𐄁", "—", "\n"}]
    print(f"\n{tid}  sup={sup}")
    print(f"   tokens: {nonempty[:30]}")
