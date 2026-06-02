"""Probe: learn exact field names + *301 encoding (bare vs in-compound).
Print every *301-bearing record's id, site, support, and the *301 tokens.
GUARD: *301 is a SIGN id (token "*301"), NOT the number 301.
"""
import sys, json, re
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.loads(open(PATH, encoding="utf-8").read())

# --- learn structure ---
vals = [r for r in raw.values() if isinstance(r, dict)]
print(f"total records (dict values): {len(vals)}")
print(f"sample keys of first record: {sorted(vals[0].keys())}")
print()

# field name audit: which records have transliteratedWords?
has_tw = sum(1 for r in vals if "transliteratedWords" in r)
print(f"records with 'transliteratedWords': {has_tw}")
# other candidate fields
for f in ("words", "glyph", "glyphs", "site", "support", "period", "scribe",
          "findspot", "context", "transliteration"):
    n = sum(1 for r in vals if f in r)
    print(f"  field {f!r}: present in {n}")
print()

TARGET = "*301"

# How does *301 appear? bare token vs inside hyphen/plus compound.
bare = Counter()           # token == "*301"
in_compound = Counter()    # token contains "*301" but != "*301"
host_ids = defaultdict(list)
n_records = 0
for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    toks = [str(t).strip() for t in tw]
    hit = [t for t in toks if TARGET in t]
    if not hit:
        continue
    n_records += 1
    for t in hit:
        if t == TARGET:
            bare[t] += 1
        else:
            in_compound[t] += 1
        host_ids[t].append(tid)

print(f"records bearing '*301' anywhere: {n_records}")
print(f"BARE '*301' token occurrences: {sum(bare.values())}")
print(f"IN-COMPOUND '*301' token-type count: {len(in_compound)}, "
      f"occurrences: {sum(in_compound.values())}")
print()
print("=== ALL in-compound *301 token forms (type -> count) ===")
for t, c in in_compound.most_common():
    print(f"  {c:4d}  {t}")
print()

# CRITICAL trap check: does the literal string "301" ever appear NOT as part of "*301"?
# (e.g. a numeral 301, or a sign like 'A301' without star). Scan for "301" without preceding '*'.
print("=== TRAP CHECK: any token containing '301' but NOT '*301'? ===")
trap = Counter()
for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if "301" in s and "*301" not in s:
            trap[s] += 1
if trap:
    for s, c in trap.most_common():
        print(f"  {c:4d}  {s!r}")
else:
    print("  NONE -- every '301' in the corpus is the sign '*301'. (no numeral-301 trap present)")
print()

# Also: are there sign-variants like *301a / *301bis / *301+something with letter suffix?
print("=== *301 with letter/variant suffix (e.g. *301a) ===")
varsuf = Counter()
for t in list(bare) + list(in_compound):
    for m in re.findall(r"\*301[A-Za-z]?", t):
        varsuf[m] += 1
print(f"  distinct *301-glyph spellings: {dict(varsuf)}")
print()

# sites & supports of *301-bearing records
sites = Counter()
sups = Counter()
for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    if any(TARGET in str(t) for t in (rec.get("transliteratedWords") or [])):
        sites[(rec.get("site") or "?").strip()] += 1
        sups[(rec.get("support") or "?").strip()] += 1
print("=== sites of *301-bearing records ===")
for s, c in sites.most_common():
    print(f"  {c:4d}  {s}")
print()
print("=== supports of *301-bearing records ===")
for s, c in sups.most_common():
    print(f"  {c:4d}  {s}")
