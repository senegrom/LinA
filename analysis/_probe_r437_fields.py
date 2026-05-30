"""Probe inscriptions.json for site/provenance fields and how to map tablet IDs to sites."""
import io
import json
import sys
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

with open(INSCR_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

vals = list(data.values())
print("n_records (all values):", len(vals))

# keys of first few dict records
dict_recs = [v for v in vals if isinstance(v, dict)]
print("n dict records:", len(dict_recs))
print("keys of first dict record:", sorted(dict_recs[0].keys()))
print()

# Look at the keys of the top-level dict (the IDs)
top_keys = list(data.keys())
print("first 20 top-level keys:", top_keys[:20])
print()

# Print a full sample record
print("=== SAMPLE RECORD 0 ===")
for k, v in dict_recs[0].items():
    sv = str(v)
    if len(sv) > 200:
        sv = sv[:200] + "..."
    print(f"  {k!r}: {sv}")
print()
print("=== SAMPLE RECORD 5 ===")
for k, v in dict_recs[5].items():
    sv = str(v)
    if len(sv) > 200:
        sv = sv[:200] + "..."
    print(f"  {k!r}: {sv}")
print()

# Look for any field that might hold a site code
candidate_fields = set()
for v in dict_recs:
    for k in v.keys():
        candidate_fields.add(k)
print("ALL field names present across records:", sorted(candidate_fields))
print()

# Check 'name' / 'id' / 'site' style fields
for fld in ["name", "id", "site", "provenance", "findspot", "location", "siteName", "inscription", "tablet"]:
    if fld in candidate_fields:
        sample_vals = [str(v.get(fld)) for v in dict_recs[:30]]
        print(f"field {fld!r} samples:", sample_vals[:15])
