"""R399 probe: A-TA-I-*301-WA-JA full enumeration + supports."""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

ata_i_full = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for t in tw:
        ts = str(t).strip()
        if "A-TA-I" in ts or ts.startswith("*301-WA"):
            ata_i_full.append((tid, ts, rec.get("site"), rec.get("context"),
                               rec.get("support")))

print(f"A-TA-I... full attestations: {len(ata_i_full)}")
for tid, t, site, ctx, sup in ata_i_full:
    print(f"   {tid:14s}  {t:30s}  site={site:20s}  ctx={ctx or '':8s}  sup={sup or ''}")

# Get the full token set
counts = collections.Counter([t for _, t, _, _, _ in ata_i_full])
print("\nA-TA-I form counts:")
for t, n in counts.most_common():
    print(f"   {n:3d}  {t}")

# Cross-check: any -ME / -JE-final phonetic in early sub-corpus?
EARLY_TAGS = {"MMI", "MMIA", "MMIB", "MMII", "MMIIA", "MMIIB",
              "MMIII", "MMIIIA", "MMIIIB"}


def is_early(rec):
    ctx = (rec.get("context") or "").strip()
    return ctx in EARLY_TAGS


me_je_tokens = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    if not is_early(rec):
        continue
    tw = rec.get("transliteratedWords") or []
    for t in tw:
        ts = str(t).strip()
        if not ts:
            continue
        # phonetic word ending -ME or -JE
        if (ts.endswith("-ME") or ts.endswith("-JE")) and "-" in ts:
            me_je_tokens.append((tid, ts, rec.get("site"), rec.get("context")))

print(f"\n-ME / -JE-final tokens in early sub-corpus: {len(me_je_tokens)}")
for tid, t, site, ctx in me_je_tokens:
    print(f"   {tid:14s}  {t:30s}  site={site:20s}  ctx={ctx}")

# Now: do any cult tokens appear in the broader early sub-corpus?
EARLY_SITES_ALL = []  # all records to test
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    if is_early(rec):
        EARLY_SITES_ALL.append((tid, rec))
    elif rec.get("site") == "Petras" and tid not in {"PEZb3", "PEZb7", "PEZb8",
                                                      "PEZc4", "PEZg5"}:
        EARLY_SITES_ALL.append((tid, rec))
print(f"\nEARLY records (MM* tag + Petras-archaic): {len(EARLY_SITES_ALL)}")
seen = set()
for tid, rec in EARLY_SITES_ALL:
    seen.add(tid)
print(f"   unique IDs: {len(seen)}")

# Search cult tokens across this combined early sub-corpus
CULT_PATTERNS = ["A-TA-I", "JA-SA", "U-NA-KA", "I-PI-NA", "SI-RU-TE", "*301"]
cult_hits = []
for tid, rec in EARLY_SITES_ALL:
    tw = rec.get("transliteratedWords") or []
    for t in tw:
        ts = str(t).strip()
        for pat in CULT_PATTERNS:
            if pat in ts:
                cult_hits.append((tid, ts, pat, rec.get("site"),
                                  rec.get("context"), rec.get("support")))
print(f"\nCult-pattern attestations in early sub-corpus: {len(cult_hits)}")
for tid, t, pat, site, ctx, sup in cult_hits:
    print(f"   {tid:14s}  [{pat:8s}]  {t:30s}  site={site:18s} ctx={ctx or '':7s} sup={sup or ''}")
