"""R462 probe: support-type vocabulary, site distribution, context field, and
formula-token presence by support. Learn the corpus shape before main analysis."""
import json
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.load(open(DATA, encoding="utf-8"))

print("TOTAL records:", len(data))
print()

sup = Counter()
for v in data.values():
    sup[(v.get("support") or "?").strip()] += 1
print("SUPPORT TYPES:")
for k, c in sup.most_common():
    print(f"  {c:5d}  {k!r}")
print()

# stone-vessel sites
site = Counter()
for v in data.values():
    if (v.get("support") or "").strip() == "Stone vessel":
        site[(v.get("site") or "?").strip()] += 1
print("SITES among 'Stone vessel':")
for k, c in site.most_common():
    print(f"  {c:3d}  {k}")
print()

# context field values (chronology)
ctx = Counter()
for v in data.values():
    ctx[(v.get("context") or "").strip()] += 1
print("CONTEXT values (top 20):")
for k, c in ctx.most_common(20):
    print(f"  {c:5d}  {k!r}")
print()

# Formula-token presence by support type (which supports carry the formula?)
FORMULA_MARKERS = [
    "A-TA-I-*301", "TA-NA-I-*301", "JA-TA-I-*301", "A-NA-TI-*301",
    "JA-SA-SA-RA", "A-SA-SA-RA", "SA-SA-RA",
    "U-NA-KA-NA", "U-NA-RU-KA",
    "I-PI-NA-MA", "I-PI-NA-MI", "I-PI-NA",
    "SI-RU-TE", "SI-RU",
    "JA-DI-KI-TE", "A-DI-KI-TE", "JA-DI-KI-TU",
    "*301-WA", "*301-U",
]
def norm(s):
    return s.replace("₂", "2").replace("₃", "3")
markers = [norm(m) for m in FORMULA_MARKERS]

by_support = defaultdict(int)
formula_ids_by_support = defaultdict(list)
for name, insc in data.items():
    words = insc.get("transliteratedWords", []) or []
    text = norm(" ".join(w for w in words if isinstance(w, str) and w != "\n"))
    if any(m in text for m in markers):
        s = (insc.get("support") or "?").strip()
        by_support[s] += 1
        formula_ids_by_support[s].append(name)

print("FORMULA-MARKER-bearing inscriptions, by support:")
for s in sorted(by_support, key=lambda k: -by_support[k]):
    print(f"  {by_support[s]:3d}  {s!r}")
print()
print("Non-stone-vessel formula bearers (to inspect for register leakage):")
for s, ids in sorted(formula_ids_by_support.items()):
    if s != "Stone vessel":
        print(f"  {s!r}: {ids}")
