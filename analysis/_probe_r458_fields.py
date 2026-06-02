"""R458 probe: learn exact field names, the `context` (dating) distribution,
site<->context cross-tab, support-type distribution, and a few sample records.
Goal: establish a DEFENSIBLE early/late partition before the main analysis."""
import io
import json
import re
import sys
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    raw = json.load(f)

print("type(raw) =", type(raw).__name__, " len =", len(raw))
print()

# Keys of one record
first_id = next(iter(raw))
print("First record id:", first_id)
print("Field keys of first record:", sorted(raw[first_id].keys()))
print()

# Distribution of the `context` (dating) field
ctx = Counter()
support = Counter()
site = Counter()
prefix_re = re.compile(r"^([A-Za-z]+)")
prefix = Counter()
ctx_by_prefix = defaultdict(Counter)
prefix_by_ctx = defaultdict(Counter)
site_by_ctx = defaultdict(Counter)

for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    c = str(rec.get("context") or "").strip() or "(none)"
    s = str(rec.get("site") or "").strip() or "(none)"
    sup = str(rec.get("support") or "").strip() or "(none)"
    name = str(rec.get("name") or tid)
    m = prefix_re.match(name)
    pref = m.group(1).upper() if m else "?"
    ctx[c] += 1
    support[sup] += 1
    site[s] += 1
    prefix[pref] += 1
    ctx_by_prefix[pref][c] += 1
    prefix_by_ctx[c][pref] += 1
    site_by_ctx[c][s] += 1

print("=== `context` (dating) DISTRIBUTION (record counts) ===")
for c, n in ctx.most_common():
    print(f"  {n:>5d}  {c}")
print()

print("=== `support` DISTRIBUTION (record counts) ===")
for s, n in support.most_common():
    print(f"  {n:>5d}  {s}")
print()

print("=== `site` DISTRIBUTION (record counts) ===")
for s, n in site.most_common(25):
    print(f"  {n:>5d}  {s}")
print()

print("=== ID-PREFIX DISTRIBUTION (top 25) ===")
for p, n in prefix.most_common(25):
    print(f"  {n:>5d}  {p}")
print()

print("=== context -> site cross-tab (for each context, top sites) ===")
for c, n in ctx.most_common():
    top = site_by_ctx[c].most_common(4)
    print(f"  {c:<10s} (n={n}): {top}")
print()

print("=== context -> prefix cross-tab (for each context, top prefixes) ===")
for c, n in ctx.most_common():
    top = prefix_by_ctx[c].most_common(6)
    print(f"  {c:<10s} (n={n}): {top}")
print()

# For the key EARLY candidate prefixes (PH, PE, ARKH, etc.) what context do they carry?
print("=== prefix -> context (early-candidate prefixes) ===")
for pref in ["PH", "PE", "PETRAS", "ARKH", "KN", "MA", "PK", "ZA", "HT", "KH", "GO", "TY"]:
    if pref in ctx_by_prefix:
        print(f"  {pref:<8s}: {ctx_by_prefix[pref].most_common()}")
print()

# Sample two records fully (one HT, one non-HT early-ish)
print("=== SAMPLE RECORD: first id ===")
print(json.dumps(raw[first_id], indent=1, ensure_ascii=False)[:1500])
print()

# find a Phaistos record
for tid, rec in raw.items():
    if isinstance(rec, dict) and str(rec.get("name", "")).startswith("PH"):
        print("=== SAMPLE PHAISTOS-prefix RECORD:", tid, "===")
        print(json.dumps(rec, indent=1, ensure_ascii=False)[:1800])
        break
print()
# find a Petras record
for tid, rec in raw.items():
    if isinstance(rec, dict) and str(rec.get("name", "")).upper().startswith("PE"):
        print("=== SAMPLE PE-prefix RECORD:", tid, "===")
        print(json.dumps(rec, indent=1, ensure_ascii=False)[:1500])
        break
