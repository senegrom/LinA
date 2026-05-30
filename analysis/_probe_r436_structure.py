"""Probe inscriptions.json structure + OLE-bearing tokens for R436."""
from __future__ import annotations
import json
import sys
import collections
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.load(open(DATA, encoding="utf-8"))
print("type", type(INSCR), "len", len(INSCR))
vals = list(INSCR.values())
print("rec0 keys:", list(vals[0].keys()))
# show a few records that contain OLE
n_with_ole = 0
shown = 0
ole_tokens = collections.Counter()
arepa_recs = []
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    toks = rec.get("transliteratedWords") or []
    joined = " ".join(str(t) for t in toks)
    has_ole = any("OLE" in str(t) for t in toks)
    if has_ole:
        n_with_ole += 1
        for t in toks:
            ts = str(t)
            if "OLE" in ts:
                ole_tokens[ts] += 1
        if shown < 6:
            print("---", tid, "site=", rec.get("site"), "support=", rec.get("support"))
            print("   toks:", toks)
            shown += 1
    # A-RE-PA scan (various forms)
    up = joined.upper().replace(" ", "")
    if "A-RE-PA" in joined.upper() or "ARE-PA" in joined.upper():
        arepa_recs.append((tid, rec.get("site"), toks))

print()
print("n inscriptions with OLE substring:", n_with_ole)
print()
print("distinct OLE-bearing tokens (top 60):")
for t, c in ole_tokens.most_common(60):
    print(f"   {t!r:30s} {c}")
print()
print("A-RE-PA records found:", len(arepa_recs))
for tid, site, toks in arepa_recs[:20]:
    print("  ", tid, site, toks)
