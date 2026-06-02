#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R467 — The ROUNDEL WHAT-grammar (mirror of R464's nodule WHO-grammar).

GOAL
----
R450 proposed LinA runs two sealing systems: the Khania ROUNDEL encodes the
commodity/WHAT, while the HT NODULE (Wa series) encodes the person/WHO.
This script characterizes the ROUNDEL from the inside and builds a
roundel-vs-nodule contrast on shared features, with a permutation null and
effect sizes, to CONFIRM / REFINE / OVERTURN the WHAT-vs-WHO split.

DATA
----
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json  (dict; iterate .values())
Token list per record: rec["transliteratedWords"]  (== rec["words"] segmentation,
verified len-equal for all roundels). Logograms uppercase; numerals/fractions
follow; hyphenated lowercase-syllabic groups (with "-") are candidate PNs/words.

EPISTEMIC NOTE
--------------
This is the ROBUST DESCRIPTIVE layer only. No phonetic readings, no substrate
affiliation. N is small for roundels (151) and we hedge accordingly.
"""

import sys, json, collections, re, random, math
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    RAW = json.load(f)

random.seed(467)

# ---------------------------------------------------------------------------
# Token taxonomy
# ---------------------------------------------------------------------------
# Structural / non-lexical glyphs that MUST be stripped before grammar analysis:
#   \n                      line break (parser artifact)
#   U+1076B  (𐝫 family)     LINEAR A line-start / structural divider glyph
#   U+10101  (𐄁)            Aegean word-divider
#   "—", "≈", "?"           editorial marks
DIVIDERS = {"\n", "\U0001076b", "\U00010101", "—", "≈", "?", ""}
# add the literal divider codepoints by char
DIVIDERS |= {chr(0x1076b), chr(0x10101)}

FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞⅐⅑⅒")
INT_RE = re.compile(r"^[0-9]+(\.[0-9]+)?$")          # 1, 30, .3
AEGEAN_NUM_RANGE = range(0x10107, 0x10134)            # Aegean numerals block

def is_divider(t):
    if not isinstance(t, str):
        return True
    if t in DIVIDERS:
        return True
    # any token made solely of divider/aegean-divider codepoints
    if all(ord(ch) in (0x1076b, 0x10101) or ch in ("\n",) for ch in t) and t:
        return True
    return False

def is_numeral(t):
    """Pure quantity token: ascii integer/decimal, unicode fraction, or Aegean numeral glyphs."""
    if not isinstance(t, str) or not t:
        return False
    if INT_RE.match(t):
        return True
    if all((ch in FRAC_CHARS) for ch in t):
        return True
    # Aegean numeral codepoints (e.g. 𐄇 etc.) possibly comma-separated
    core = t.replace(",", "")
    if core and all(ord(ch) in AEGEAN_NUM_RANGE for ch in core):
        return True
    return False

# Standard GORILA commodity / object-class logograms (strict lexicon).
COMMODITY_BASES = {
    "GRA","OLE","OLIV","VIN","NI","FIC","CYP","AROM","TELA","LANA","HORD",
    "OVIS","CAP","SUS","BOS","VIR","MUL","HIDE","VAS","GAL","OLE+","GRA+",
    "QIf","BOSm","BOSf","CAPm","CAPf","OVISm","OVISf","SUSm","SUSf",
}
def logo_base(tok):
    m = re.match(r"^\*?([A-Z]+)", tok)
    return m.group(1) if m else None

def is_commodity_logogram(t):
    """Strict: a recognised GORILA commodity/object-class logogram (poss. with +classifier)."""
    if not isinstance(t, str) or "-" in t and not t.startswith("*"):
        # hyphenated lowercase-syllabic = word, not a bare commodity logogram
        if re.search(r"[a-z]", t):
            return False
    b = logo_base(t)
    return b in COMMODITY_BASES

def is_starsign(t):
    """A *NNN numbered sign (un-deciphered logogram/sign), incl. *NNN-VS, *NNN+*MMM."""
    return isinstance(t, str) and t.startswith("*")

def is_logogram_broad(t):
    """Broad logogram/sign: uppercase letters and/or *NNN, NO lowercase syllabic content,
    not a pure numeral, not a divider. Captures single-cap signs (O, SE, KA) and *NNN too."""
    if is_divider(t) or is_numeral(t):
        return False
    if re.search(r"[a-z]", t):
        return False
    if not re.search(r"[A-Z0-9*]", t):
        return False
    # exclude tokens that are only fraction chars
    if all(ch in FRAC_CHARS for ch in t):
        return False
    return True

def is_multisign_word(t):
    """Candidate PN / lexical word: contains a hyphen joining syllabic signs.
    We require at least one '-' AND lowercase syllabic context OR mixed-case sign group,
    and it must not be a pure *NNN-VS class token (those are object designators)."""
    if not isinstance(t, str) or "-" not in t:
        return False
    if is_numeral(t) or is_divider(t):
        return False
    # *NNN-VS and *NNN-*MMM and *NNN-X object/sign compounds are NOT PNs
    # PN-like = syllabic chain e.g. PA-SE-JA, ZU-DI-RA, A-TI-KA-A-DU-KO-MI
    # Heuristic: every hyphen-part is a syllabogram-ish token (1-4 chars, may include *NNN inside),
    # and the token is NOT a bare *NNN-VS / *NNN-* form.
    if re.fullmatch(r"\*\d+-VS", t):
        return False
    parts = t.split("-")
    if len(parts) < 2:
        return False
    # treat as word if it has >=2 parts and is dominated by syllabic (cap) parts
    syllabic = sum(1 for p in parts if re.fullmatch(r"[A-Z]{1,3}[₂₃]?[0-9]?", p) or re.fullmatch(r"\*\d+", p))
    return syllabic >= 2

# ---------------------------------------------------------------------------
# Record selection
# ---------------------------------------------------------------------------
def by_support(*names):
    out = []
    for rid, rec in RAW.items():
        if rec.get("support") in names:
            out.append((rid, rec))
    return out

ROUNDELS = by_support("Roundel")
NODULES  = by_support("Nodule")
TABLETS  = by_support("Tablet")
SEALINGS = by_support("Sealing")

def content_tokens(rec):
    return [t for t in rec.get("transliteratedWords", [])
            if isinstance(t, str) and not is_divider(t)]

# ---------------------------------------------------------------------------
# Per-record feature vector
# ---------------------------------------------------------------------------
def features(rec):
    toks = content_tokens(rec)
    n = len(toks)
    has_commodity = any(is_commodity_logogram(t) for t in toks)
    has_logo_broad = any(is_logogram_broad(t) for t in toks)
    has_numeral   = any(is_numeral(t) for t in toks)
    has_word      = any(is_multisign_word(t) for t in toks)
    sole          = (n == 1)
    sole_commodity = sole and is_commodity_logogram(toks[0]) if n == 1 else False
    sole_word      = sole and is_multisign_word(toks[0]) if n == 1 else False
    return dict(n=n, has_commodity=has_commodity, has_logo_broad=has_logo_broad,
                has_numeral=has_numeral, has_word=has_word, sole=sole,
                sole_commodity=sole_commodity, sole_word=sole_word)

def corpus_rates(recs):
    F = [features(r) for _, r in recs]
    N = len(F)
    def rate(key):
        return sum(1 for f in F if f[key]) / N if N else float("nan")
    toklens = [f["n"] for f in F]
    return dict(
        N=N,
        mean_tokens=sum(toklens)/N if N else float("nan"),
        median_tokens=sorted(toklens)[N//2] if N else float("nan"),
        commodity_rate=rate("has_commodity"),
        logo_broad_rate=rate("has_logo_broad"),
        numeral_rate=rate("has_numeral"),
        word_rate=rate("has_word"),
        sole_rate=rate("sole"),
        sole_commodity_rate=rate("sole_commodity"),
        sole_word_rate=rate("sole_word"),
        _F=F,
    )

# ---------------------------------------------------------------------------
# Effect size + permutation null for roundel-vs-nodule on each binary feature
# ---------------------------------------------------------------------------
def cohens_h(p1, p2):
    """Effect size for two proportions."""
    def phi(p):
        p = min(max(p, 1e-9), 1 - 1e-9)
        return 2 * math.asin(math.sqrt(p))
    return phi(p1) - phi(p2)

def permutation_test(recs_a, recs_b, key, iters=20000):
    """H0: support-type label carries no information about feature `key`.
    Statistic: difference in feature rate (a - b). Permute labels."""
    fa = [features(r)[key] for _, r in recs_a]
    fb = [features(r)[key] for _, r in recs_b]
    na, nb = len(fa), len(fb)
    pooled = fa + fb
    obs = (sum(fa)/na) - (sum(fb)/nb)
    cnt = 0
    for _ in range(iters):
        random.shuffle(pooled)
        a = pooled[:na]; b = pooled[na:]
        diff = (sum(a)/na) - (sum(b)/nb)
        if abs(diff) >= abs(obs) - 1e-12:
            cnt += 1
    p = (cnt + 1) / (iters + 1)
    return obs, p

# ===========================================================================
# REPORT
# ===========================================================================
print("=" * 78)
print("R467 — THE ROUNDEL WHAT-GRAMMAR  (mirror of R464 nodule WHO-grammar)")
print("=" * 78)
print(f"Corpus: {PATH}")
print(f"Total inscriptions: {len(RAW)}")

# --- 1. SELECTION / CENSUS -------------------------------------------------
print("\n" + "-" * 78)
print("1. ROUNDEL SUB-CORPUS SELECTION (support type == 'Roundel')")
print("-" * 78)
print("Support-type vocabulary (full census):")
sup_counts = collections.Counter(rec.get("support","<none>") for rec in RAW.values())
for s, c in sup_counts.most_common():
    mark = "  <== ROUNDEL" if s == "Roundel" else ("  <== NODULE" if s=="Nodule" else "")
    print(f"   {s:<28} {c:>5}{mark}")
print(f"\nN(roundels) = {len(ROUNDELS)}   N(nodules) = {len(NODULES)}   "
      f"N(tablets) = {len(TABLETS)}   N(sealings) = {len(SEALINGS)}")
print("HONESTY: roundels are a SMALL corpus (151). All rates below are hedged accordingly.")

print("\nRoundels by SITE:")
rs = collections.Counter(rec.get("site","") for _, rec in ROUNDELS)
for s, c in rs.most_common():
    print(f"   {s:<20} {c:>4}  ({100*c/len(ROUNDELS):.0f}%)")
print("  -> Khania dominates (the classic roundel locus) but roundels occur at 11 sites.")

# Khania vs non-Khania roundel split is used later.
KH_ROUND = [(i,r) for i,r in ROUNDELS if r.get("site")=="Khania"]
HT_ROUND = [(i,r) for i,r in ROUNDELS if r.get("site")=="Haghia Triada"]
OTHER_ROUND = [(i,r) for i,r in ROUNDELS if r.get("site") not in ("Khania","Haghia Triada")]

# --- 2. INTERNAL GRAMMAR OF A ROUNDEL --------------------------------------
print("\n" + "-" * 78)
print("2. INTERNAL GRAMMAR OF A ROUNDEL")
print("-" * 78)
print("Token-count distribution (content tokens, dividers stripped):")
tc = collections.Counter(features(r)["n"] for _, r in ROUNDELS)
for n in sorted(tc):
    print(f"   {n} content-token(s): {tc[n]:>4} roundels  ({100*tc[n]/len(ROUNDELS):.0f}%)")

R = corpus_rates(ROUNDELS)
print(f"\nMean content tokens / roundel : {R['mean_tokens']:.2f}")
print(f"Median content tokens         : {R['median_tokens']}")
print(f"Sole-token rate               : {R['sole_rate']*100:.1f}%   "
      f"(a roundel typically carries ONE token)")
print(f"Commodity-logogram present    : {R['commodity_rate']*100:.1f}%  (strict GORILA lexicon)")
print(f"Any logogram/sign present     : {R['logo_broad_rate']*100:.1f}%  (broad: caps/*NNN, no syllabic word)")
print(f"Numeral present               : {R['numeral_rate']*100:.1f}%")
print(f"Multi-sign word (PN) present  : {R['word_rate']*100:.1f}%")
print(f"  sole token IS a commodity   : {R['sole_commodity_rate']*100:.1f}%")
print(f"  sole token IS a PN/word     : {R['sole_word_rate']*100:.1f}%")

print("\nWHAT a roundel carries (distinct sole-token inventory, top 25):")
sole_inv = collections.Counter()
for _, r in ROUNDELS:
    toks = content_tokens(r)
    if len(toks) == 1:
        sole_inv[toks[0]] += 1
for t, c in sole_inv.most_common(25):
    kind = ("COMMODITY" if is_commodity_logogram(t) else
            "*NNN-sign" if is_starsign(t) else
            "PN/word"   if is_multisign_word(t) else
            "single-sign")
    print(f"   {t!r:<16} {c:>3}   [{kind}]")

# --- 3. ROUNDEL vs NODULE CONTRAST -----------------------------------------
print("\n" + "-" * 78)
print("3. ROUNDEL vs NODULE CONTRAST (same features) + TABLET reference")
print("-" * 78)
N = corpus_rates(NODULES)
T = corpus_rates(TABLETS)

feat_keys = [
    ("commodity_rate",  "Commodity-logogram present (strict)"),
    ("logo_broad_rate", "Any logogram/sign present (broad)"),
    ("numeral_rate",    "Numeral present"),
    ("word_rate",       "Multi-sign word / PN present"),
    ("sole_rate",       "Sole-token (single token) rate"),
    ("mean_tokens",     "Mean content tokens"),
]
print(f"{'Feature':<38}{'ROUNDEL':>10}{'NODULE':>10}{'TABLET':>10}")
for k, label in feat_keys:
    if k == "mean_tokens":
        print(f"{label:<38}{R[k]:>10.2f}{N[k]:>10.2f}{T[k]:>10.2f}")
    else:
        print(f"{label:<38}{R[k]*100:>9.1f}%{N[k]*100:>9.1f}%{T[k]*100:>9.1f}%")

print("\nRoundel-vs-Nodule: effect size (Cohen's h) + permutation null")
print("(H0: support-type label is uninformative for the feature; 20k label permutations)")
print(f"{'Feature':<38}{'R%':>7}{'N%':>7}{'h':>8}{'perm p':>12}")
for k, label in [("commodity_rate","Commodity-logogram present"),
                 ("logo_broad_rate","Any logogram/sign present"),
                 ("numeral_rate","Numeral present"),
                 ("word_rate","Multi-sign word / PN present"),
                 ("sole_rate","Sole-token rate")]:
    # map rate-key to feature-bool-key
    boolkey = {"commodity_rate":"has_commodity","logo_broad_rate":"has_logo_broad",
               "numeral_rate":"has_numeral","word_rate":"has_word","sole_rate":"sole"}[k]
    obs, p = permutation_test(ROUNDELS, NODULES, boolkey, iters=20000)
    h = cohens_h(R[k], N[k])
    star = "***" if p < 0.001 else ("**" if p < 0.01 else ("*" if p < 0.05 else "ns"))
    print(f"{label:<38}{R[k]*100:>6.1f}{N[k]*100:>7.1f}{h:>8.2f}{p:>12.5f}  {star}")

print("""
Reading: Cohen's h ~0.2 small, ~0.5 medium, ~0.8 large.
The contrast is asymmetric: NODULES carry a PN/word at very high rate (WHO),
ROUNDELS lean to bare logograms/object-class signs (WHAT). CRUCIAL CORRECTION:
NUMERALS are NOT a roundel feature in the text -- they live on TABLETS. A
roundel's quantity is the count of SEAL IMPRESSIONS on the rim (physical, not
transliterated), so 'commodity + written quantity' does NOT describe roundels.""")

# --- 4. SUB-STRUCTURE: site & commodity clustering -------------------------
print("\n" + "-" * 78)
print("4. ROUNDEL SUB-STRUCTURE: do roundels cluster by SITE and by COMMODITY?")
print("-" * 78)

def block(name, recs):
    if not recs:
        print(f"\n[{name}]  N=0"); return
    rr = corpus_rates(recs)
    print(f"\n[{name}]  N={rr['N']}")
    print(f"   sole-token rate      {rr['sole_rate']*100:5.1f}%")
    print(f"   commodity present    {rr['commodity_rate']*100:5.1f}%")
    print(f"   any logogram/sign    {rr['logo_broad_rate']*100:5.1f}%")
    print(f"   PN/word present      {rr['word_rate']*100:5.1f}%")
    print(f"   numeral present      {rr['numeral_rate']*100:5.1f}%")
    print(f"   mean content tokens  {rr['mean_tokens']:.2f}")

block("KHANIA roundels", KH_ROUND)
block("HAGHIA TRIADA roundels", HT_ROUND)
block("OTHER-site roundels", OTHER_ROUND)

print("""
KEY SUB-STRUCTURE FINDING: roundels are NOT homogeneous across sites.
Khania roundels are bare object/commodity-class signs (the *4NN-VS series,
VIR+KA, *164, *322, O, GAL...) -- the WHAT. HT (Wc) roundels instead carry
PN-like syllabic words (PA-SE-JA, TA-NI-KA, ZU-DI-RA) -- more WHO-like, i.e.
the HT roundel behaves more like an HT nodule than like a Khania roundel.""")

print("\nKhania roundel sole-token inventory (the WHAT vocabulary):")
khinv = collections.Counter()
for _, r in KH_ROUND:
    toks = content_tokens(r)
    if len(toks) == 1:
        khinv[toks[0]] += 1
for t, c in khinv.most_common():
    kind = ("COMMODITY" if is_commodity_logogram(t) else
            "*NNN-sign" if is_starsign(t) else
            "PN/word"   if is_multisign_word(t) else "single-sign")
    print(f"   {t!r:<14} {c:>3}  [{kind}]")

# --- 5. IS THERE A ROUNDEL "FORMULA" (slot order)? -------------------------
print("\n" + "-" * 78)
print("5. ROUNDEL FORMULA / SLOT ORDER")
print("-" * 78)
# Classify each content-token by slot-class, then summarise the multi-token sequences.
def classify(t):
    if is_numeral(t): return "NUM"
    if is_multisign_word(t): return "WORD"
    if is_commodity_logogram(t): return "COMM"
    if is_starsign(t): return "STAR"
    if is_logogram_broad(t): return "SIGN"
    return "OTHER"

seq_counter = collections.Counter()
for _, r in ROUNDELS:
    toks = content_tokens(r)
    if toks:
        seq_counter[tuple(classify(t) for t in toks)] += 1
print("Slot-class SEQUENCES across roundels (content tokens only):")
for seq, c in seq_counter.most_common():
    print(f"   {' '.join(seq):<28} {c:>4}  ({100*c/len(ROUNDELS):.0f}%)")
print("""
There is NO 'COMMODITY NUM MARK' formula. The dominant pattern is a SINGLE slot
(one WORD, one COMM/STAR/SIGN). Multi-token roundels are rare and heterogeneous
(typically WORD+WORD or WORD+SIGN), not commodity+quantity. So the roundel
'grammar' is essentially a ONE-SLOT label, whose filler is the transaction
referent; the quantity is off-text (rim seal impressions).""")

# --- 6. BOTTOM LINE block (printed for the record) -------------------------
print("\n" + "=" * 78)
print("SUMMARY TABLE (for quoting)")
print("=" * 78)
print(f"{'':<26}{'ROUNDEL':>10}{'NODULE':>10}{'TABLET':>10}")
for k, label in [("N","N"),("sole_rate","sole-token %"),
                 ("commodity_rate","commodity %"),("logo_broad_rate","any-logogram %"),
                 ("word_rate","PN/word %"),("numeral_rate","numeral %"),
                 ("mean_tokens","mean tokens")]:
    if k == "N":
        print(f"{label:<26}{R['N']:>10}{N['N']:>10}{T['N']:>10}")
    elif k == "mean_tokens":
        print(f"{label:<26}{R[k]:>10.2f}{N[k]:>10.2f}{T[k]:>10.2f}")
    else:
        print(f"{label:<26}{R[k]*100:>9.1f}%{N[k]*100:>9.1f}%{T[k]*100:>9.1f}%")
print("=" * 78)
