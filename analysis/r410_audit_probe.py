"""
R410 audit probe -- re-check three specific numbers a hostile reviewer cares about.
Stdlib only. Read-only on the corpus.

(1) KU-RO closure null model (R397): is 15.8x an artifact of a WEAK random-pairing
    null? Re-run with (a) the R397 random-pairing null and (b) a MAGNITUDE-AWARE
    null where the candidate "total" is drawn from a distribution matched to the
    observed subtotal magnitudes. A claim is only impressive if it beats a null
    that already knows the rough scale of the numbers.
(2) Theran corpus size (R403): confirm n=18 and count how many carry >=2 syllabic
    tokens (i.e. how many are actually informative for a "different cult system" claim).
(3) *301 cult attestation count (R387): confirm the 23-ish cult compounds vs ~250 admin.
"""
import json, io, sys, random, math
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DATA = r"E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
d = json.load(open(DATA, encoding="utf-8"))
print("corpus type", type(d).__name__, "n=", len(d))
sample = d[0] if isinstance(d, list) else next(iter(d.values()))
print("record keys:", list(sample.keys()) if isinstance(sample, dict) else "n/a")

# ---------------------------------------------------------------------------
# (1) KU-RO closure null sensitivity.
# We do NOT re-derive the parse (that is R397's job); we re-use R397's OWN
# reported testable pairs (subtotal, kuro) to ask: how strong is the null?
# The 25 testable sections from r397 results, (sigma_lineitems, kuro):
# Taken verbatim from the R397 results file PER-TABLET DETAIL + MISMATCH table.
pairs = [
    (95, 95), (10, 10), (180, 180), (93.5, 93.5), (25.417, 25.167),
    (52, 52), (66, 66), (6, 6), (87, 87), (24, 24), (5, 5),
    (131, 130.5), (111, 110), (31, 31.75),                      # CLOSED (15)
    (21, 100), (28, 100), (15, 65), (50, 30), (322, 335),
    (1070, 1060), (22, 31), (28.942, 20), (6, 10), (158, 160),  # MISMATCH (10)
]
subtotals = [p[0] for p in pairs]
kuros = [p[1] for p in pairs]
n = len(pairs)

def closure_rate(sub, kur, tol=1.0):
    return sum(1 for s, k in zip(sub, kur) if abs(s - k) <= tol) / len(sub)

obs = closure_rate(subtotals, kuros, 1.0)
print("\n(1) KU-RO closure audit  (n=%d testable sections)" % n)
print("    observed closure @ +/-1 :", round(obs * 100, 1), "%")

rng = random.Random(12345)
TRIALS = 20000

# Null A: R397's random-pairing null (shuffle kuro across subtotals)
hits = 0
for _ in range(TRIALS):
    shuf = kuros[:]
    rng.shuffle(shuf)
    hits += sum(1 for s, k in zip(subtotals, shuf) if abs(s - k) <= 1.0)
nullA = hits / (TRIALS * n)

# Null B: MAGNITUDE-AWARE null. For each subtotal s, draw a "total" uniformly
# from [0.5*s, 1.5*s] (a dumb estimator that already knows the scale). This is
# the honest null: does KU-RO close better than a scale-aware random guess?
hits = 0
for _ in range(TRIALS):
    h = 0
    for s in subtotals:
        guess = rng.uniform(0.5 * s, 1.5 * s)
        if abs(s - guess) <= 1.0:
            h += 1
    hits += h
nullB = hits / (TRIALS * n)

# Null C: order-of-magnitude null. Draw total from same empirical kuro list but
# only among kuros within a factor of 2 of s (scale-class shuffle).
hits = 0
for _ in range(TRIALS):
    h = 0
    for s in subtotals:
        cands = [k for k in kuros if 0.5 * s <= k <= 2.0 * s] or kuros
        if abs(s - rng.choice(cands)) <= 1.0:
            h += 1
    hits += h
nullC = hits / (TRIALS * n)

rA = (obs / nullA) if nullA else float('inf')
rB = (obs / nullB) if nullB else float('inf')
rC = (obs / nullC) if nullC else float('inf')
print("    null A (random pairing, R397's null)        : {:.2f} pct  ratio {:.1f}x".format(nullA * 100, rA))
print("    null B (scale-aware uniform +/- 50 pct)     : {:.2f} pct  ratio {:.1f}x".format(nullB * 100, rB))
print("    null C (within-factor-2 scale-class shuffle): {:.2f} pct  ratio {:.1f}x".format(nullC * 100, rC))
print("    NOTE: an exactly-summing total should close ~100%; observed is 60%.")
print("    The 40%% non-closure is the substantive issue, not the null ratio.")

# ---------------------------------------------------------------------------
# (2) Theran corpus.
def recs(d):
    return d if isinstance(d, list) else list(d.values())

def get(r, *keys):
    for k in keys:
        if isinstance(r, dict) and k in r and r[k]:
            return r[k]
    return None

records = recs(d)
# find the site/region field
fields = set()
for r in records[:50]:
    if isinstance(r, dict):
        fields |= set(r.keys())
print("\n(2) Theran corpus audit")

def tokens(r):
    # corpus stores syllabic transliteration in 'transliteratedWords'
    w = r.get("transliteratedWords") or []
    return [str(t) for t in w if t]

def site_of(r):
    s = r.get("site") or ""
    return s if isinstance(s, str) else str(s)

# exact site match (substring 'thera' would wrongly catch 'Kythera')
thera = [r for r in records if site_of(r).strip().lower() == "thera"]
print("    Theran inscriptions (site=='Thera', exact):", len(thera))
# how many carry >=2 syllabic-looking tokens (token with a hyphen = multi-sign)
def syllabic(t):
    return ("-" in t) and not any(c.isdigit() for c in t)
multi = [r for r in thera if sum(1 for t in tokens(r) if syllabic(t)) >= 2]
print("    Theran inscriptions with >=2 multi-sign syllabic tokens:", len(multi))
allsyl = set()
for r in thera:
    for t in tokens(r):
        if syllabic(t):
            allsyl.add(t)
print("    distinct multi-sign syllabic token TYPES across all Theran:", len(allsyl))
print("    -> the 'different cult system' (R403) rests on this token inventory")

# (3) *301 register split
print("\n(3) *301 register audit")
has301 = [r for r in records if any("*301" in t for t in tokens(r))]
if not has301:  # fall back to raw transcription glyph search
    has301 = [r for r in records if "*301" in (r.get("parsedInscription") or "")]
print("    inscriptions containing *301:", len(has301))
standalone = sum(1 for r in has301 for t in tokens(r) if t.strip() == "*301")
compound = sum(1 for r in has301 for t in tokens(r) if "*301" in t and t.strip() != "*301")
print("    standalone '*301' token occurrences :", standalone)
print("    compound  *301-bearing token occ.   :", compound)
nodule = sum(1 for r in has301 if "nodule" in (r.get("support") or "").lower())
print("    *301 inscriptions on nodules        :", nodule)
print("    -> R387 reads ~230 nodule (admin) vs ~23 cult-compound; confirm direction")

