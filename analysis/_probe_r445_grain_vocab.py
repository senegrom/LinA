"""Probe: map the full GRA-bearing vocabulary, ligatures, and grain-cluster tokens."""
import collections
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    data = json.load(f)

WORD_DIV = "\U00010101"
DAMAGE = "\U0001076b"

# All tokens whose base is GRA or contains GRA
gra_variants = collections.Counter()
gra_tablets = set()
# All ligature/adjunct forms with '+'
plus_forms = collections.Counter()

# Grain-cluster tokens from R340
CLUSTER = ["DI-DE-RU", "DA-ME", "MI-NU-TE", "QE-RA2-U", "KU-NI-SU", "SA-RU", "A-KA-RU"]
cluster_tablets = collections.defaultdict(set)

# possible barley/cereal logograms
HORDEUM_CANDS = ["HORD", "FAR", "*120", "*121", "*122", "*123", "*124", "*125",
                 "*126", "*127", "*128", "*129", "*130", "*131", "GRA+PA", "KI-RE-TA",
                 "KI-RE-TA2", "KI-RE-TA-NA"]
hord_ct = collections.Counter()
hord_tablets = collections.defaultdict(set)

# all logogram-ish tokens (uppercase-leading or *NNN)
LOGO_RE = re.compile(r"^([A-Z]{2,}|\*\d+)")

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for t in tw:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if not ts or ts in (WORD_DIV, "\n"):
            continue
        base = ts.split("+")[0]
        if base == "GRA" or ts.startswith("GRA"):
            gra_variants[ts] += 1
            gra_tablets.add(tid)
        if "+" in ts:
            plus_forms[ts] += 1
        if ts in CLUSTER:
            cluster_tablets[ts].add(tid)
        for h in HORDEUM_CANDS:
            if ts == h or base == h:
                hord_ct[ts] += 1
                hord_tablets[h].add(tid)

print("=== GRA variants (token form -> count) ===")
for t, n in gra_variants.most_common():
    print(f"  {t!r:30} {n}")
print(f"\nTotal GRA-bearing tablets: {len(gra_tablets)}")
print(f"Total GRA token attestations: {sum(gra_variants.values())}")

print("\n=== R340 grain-cluster tokens (#tablets) ===")
for t in CLUSTER:
    print(f"  {t:12} {len(cluster_tablets[t])} tablets: {sorted(cluster_tablets[t])[:12]}")

print("\n=== Candidate barley/other-cereal logograms present ===")
for h in HORDEUM_CANDS:
    if hord_tablets[h]:
        print(f"  {h:12} {len(hord_tablets[h])} tablets: {sorted(hord_tablets[h])[:10]}")

print("\n=== All '+' ligature forms (top 60) ===")
for t, n in plus_forms.most_common(60):
    print(f"  {t!r:30} {n}")
