"""Probe: inspect OLIV / OLE token forms in the corpus before R448."""
import collections
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))
print("N inscriptions:", len(data))

# sample record structure
k = list(data.keys())[0]
print("sample key:", repr(k))
print("sample keys:", sorted(data[k].keys()))
print()

# Collect all tokens containing OLE or OLIV
ole_forms = collections.Counter()
oliv_forms = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for t in tw:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if "OLIV" in ts:
            oliv_forms[ts] += 1
        elif "OLE" in ts:
            ole_forms[ts] += 1

print("=== OLIV token forms ===")
for f, n in oliv_forms.most_common():
    print(f"  {f!r:30} {n}")
print("  TOTAL OLIV attestations:", sum(oliv_forms.values()))
print()
print("=== OLE token forms (OLE not OLIV) ===")
for f, n in ole_forms.most_common():
    print(f"  {f!r:30} {n}")
print("  TOTAL OLE attestations:", sum(ole_forms.values()))
print()

# tablets bearing each
ole_tablets = set()
oliv_tablets = set()
both_tablets = set()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    has_ole = any(isinstance(t, str) and "OLE" in t and "OLIV" not in t for t in tw)
    has_oliv = any(isinstance(t, str) and "OLIV" in t for t in tw)
    if has_ole:
        ole_tablets.add(tid)
    if has_oliv:
        oliv_tablets.add(tid)
    if has_ole and has_oliv:
        both_tablets.add(tid)

print("OLE-bearing tablets:", len(ole_tablets))
print("OLIV-bearing tablets:", len(oliv_tablets))
print("BOTH OLE and OLIV:", len(both_tablets), sorted(both_tablets))
