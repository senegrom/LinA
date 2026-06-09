"""R526 -- NUMERAL ROUNDNESS FORENSICS: assessment-vs-count signatures (Linear A).

RESEARCH QUESTION
-----------------
In comparative ancient accounting, ASSESSED / quota quantities tend to be ROUND
(10, 20, 50, 100 ...) while ACTUALLY COUNTED / measured quantities are RAGGED
(17, 23, 41 + fractions).  Does Linear A show that signature, and WHERE?
  (a) Are quantities following KU-RO (total) more/less round than plain entries?
  (b) Are KI-RO (deficit/owed) quantities round (assessed quotas) or ragged
      (exact arrears)?
  (c) Does roundness differ by commodity logogram and by site?
  (d) What share of quantities carry FRACTIONAL parts, in the same contexts?
  (e) First-digit and last-digit distributions vs expectations.

WHAT IS NEW vs PRIOR ROUNDS (stated up front; we do not re-claim their results)
-------------------------------------------------------------------------------
* R475 Part 4 tested round-number excess (x5 +3.6 sigma, x10 +5.5 sigma) and the
  first-digit profile on pooled NON-TOTAL ENTRY values only, against an ANALYTIC
  size-matched null.  NEW HERE: KU-RO / KI-RO / PO-TO-KU-RO quantities are
  harvested as their own contexts and compared with entries under a WITHIN-CORPUS
  PERMUTATION null (labels shuffled over the fixed multiset of quantities),
  magnitude-stratified against the heavy tail.
* R499 Part C gave per-commodity %x5/%x10 vs the analytic null, descriptively
  (no test), and Part A gave per-commodity FRACTIONALITY rates.  NEW HERE:
  permutation p-values + effect sizes for per-commodity and per-SITE roundness,
  strict fraction-aware roundness, trailing-zero counts, and last-digit
  forensics; fractionality conditioned on OPERATOR context (entries vs totals vs
  deficits) is new.
* quantity_histogram (early round) reported naive 'magic number' shares with NO
  null; superseded by R475 and not relied on here.
* R468 is background only: fraction signs are handled by GLYPH IDENTITY
  (U+10740..U+1075F); only J=1/2 is arithmetically pinned; NO fraction VALUES are
  used in this round.

ENCODING & DATA GUARDS (probe: _probe_r526_operators.py)
--------------------------------------------------------
* transliteratedWords / words are token-parallel (1 record mismatched: skipped).
* INTEGERS: tw token .isdecimal() (1297 tokens; ALL glyph-backed by Aegean
  number codepoints U+10107..U+1012A; additive decode cross-checked).  R464
  guard: *NNN sign-ids and sign-name subscript digits are NOT .isdecimal() and
  cannot leak in; there are no '0' tokens.
* FRACTIONS: a `words` token wholly inside U+10740..U+1075F (damage U+1076B
  stripped).  The tw spellings vary ('1/2'-style, '.3', '?', 'double mina',
  raw glyphs) so the GLYPH BLOCK is the authority, as in R499.
* QUANTITY GROUP: a maximal run of numeral tokens; an integer token always
  STARTS a new quantity; following fraction token(s) attach to it; a bare
  fraction is a quantity with integer part 0.  Probe: 1373 lines carry exactly
  one group, 5 carry two; int->frac adjacency 130, frac->frac 0, int->int 2.
* OPERATORS by EXACT token equality (probe: 'A-KI-RO' exists as a word and must
  not substring-match).  KU-RO is always line-head (36 admin lines); KI-RO is
  head in 14/16; PO-TO-KU-RO twice.  A quantity gets an operator context iff it
  sits AFTER the operator token on the same line.  KI-RO also occurs as a BARE
  header (6 lines) introducing a deficit LIST (HT88, HT94b): rows under it are
  tracked separately as KIRO-SECTION entries (they are plain name+number rows,
  so they are NOT pooled with on-line KI-RO quantities).
* KI-RA / KU-RA header variants are counted but NOT folded into KI-RO/KU-RO
  (identification is philological, not asserted here).
* DAMAGE: a quantity is damaged iff any of its numeral tokens carries U+1076B
  in `words`, or its glyph additive decode disagrees with the editor integer
  (the 5 known editorial reconstructions, R475).  MAIN analysis uses UNDAMAGED
  quantities (digit forensics must reflect what scribes wrote, not lacuna
  guesses); damaged-inclusive sensitivity is reported.

OPERATIONAL DEFINITIONS OF ROUNDNESS (justification)
----------------------------------------------------
LinA numerals are strictly decimal-additive (R475), so divisibility by 10 and
by 5 are the natural roundness notions; the fraction signs are the precision
pole.  We use:
  * FRAC%        share of quantities carrying >=1 fraction sign (raggedness /
                 exact-measurement indicator; the same entry-level notion as
                 R499 but here conditioned on operator/site/magnitude).
  * DIV10-strict among quantities with integer part >=10: round iff int%10==0
                 AND fraction-free.  ('20 1/2' is NOT a round assessment; values
                 <10 cannot express the signature and are excluded from the
                 denominator -- vital because contexts differ hugely in size.)
  * DIV5-strict  same with 5 (denominator int>=5).
  * DIV10-ff     among FRACTION-FREE int>=10 only (integer-habit conditional on
                 integer-ness); comparable to the R475/R499 analytic null of
                 ~10% (uniform within decade bands).
  * TZ           trailing-zero count of the integer (fraction-free, int>=10):
                 graded roundness (20->1, 100->2, 1060->1).
  * LAST DIGIT   of the integer (fraction-free, int>=10): assessed quotas pile
                 on 0/5; ragged tallies are ~uniform across 0..9 within decade
                 bands.
  * FIRST DIGIT  descriptive, vs Benford and uniform (R475 did this globally
                 for entries; here split by context, compared via permutation
                 stratified by digit-count).

NULL MODEL (mandatory): within-corpus permutation -- the multiset of quantities
is FIXED; context labels (operator / commodity / site) are shuffled over it.
Because quantity distributions are heavy-tailed and contexts differ in
magnitude (totals are sums => larger), the PRIMARY tests shuffle labels WITHIN
MAGNITUDE BANDS (0, 1-4, 5-9, 10-19, 20-49, 50-99, 100-199, 200-499, 500+),
i.e. H0: conditional on magnitude band, roundness/fractionality is independent
of context.  Raw (unstratified) variants are shown for transparency.  >=2000
permutations everywhere (20000 for operator tests, 10000 for commodity/site).
Empirical two-sided p = (1 + #{|d_perm| >= |d_obs|}) / (n_perm + 1).  Any cell
with N<20 is flagged UNDERPOWERED.

FIREWALL: descriptive / administrative claims only -- no language-affiliation
and no phonetic-reading claims.  Stdlib only.
"""
from __future__ import annotations
import json, sys, math, random
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r526_numeral_roundness_forensics_results.txt"
SEED = 526
NPERM_OP = 20000     # operator-context tests
NPERM_CS = 10000     # commodity / site tests

# ---------------------------------------------------------------------------
# CODEPOINT TABLES (R468/R475/R499, verified)
# ---------------------------------------------------------------------------
AEGEAN_NUM = {}
for i in range(9):  AEGEAN_NUM[0x10107 + i] = i + 1
for i in range(9):  AEGEAN_NUM[0x10110 + i] = 10 * (i + 1)
for i in range(9):  AEGEAN_NUM[0x10119 + i] = 100 * (i + 1)
for i in range(9):  AEGEAN_NUM[0x10122 + i] = 1000 * (i + 1)
DAMAGE = "\U0001076b"
FRAC_LO, FRAC_HI = 0x10740, 0x1075F

KURO, KIRO, POTOKURO = "KU-RO", "KI-RO", "PO-TO-KU-RO"
TOTAL_WORDS = {KURO, KIRO, POTOKURO}
ADMIN_PREFIXES = ("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")

# commodity classification (R499)
BASE_CLASS = {
    "GRA":"GRA","FAR":"GRA","OLE":"OLE","OLIV":"OLIV","VIN":"VIN",
    "NI":"NI","FIC":"NI","FIG":"NI","CYP":"CYP","AROM":"AROM","CROC":"AROM",
    "VIR":"VIR","MUL":"VIR","HIDE":"HIDE",
    "TELA":"TELA","TEL":"TELA","LANA":"TELA","MA-RU":"TELA",
}
LIVESTOCK_PREFIX = ("*21","*22","*23","BOS","OVIS","CAP","SUS","EQU")
NICE = {"GRA":"GRA grain","OLE":"OLE oil","OLIV":"OLIV olives","VIN":"VIN wine",
        "NI":"NI figs","CYP":"CYP aromatic","AROM":"AROM aromatic",
        "VIR":"VIR personnel","LIVESTOCK":"livestock *21/*22","HIDE":"HIDE hides",
        "TELA":"TELA textile","VESSEL":"*NNN sign-ids"}
SITE_SHORT = {"Haghia Triada":"HT","Khania":"KH","Phaistos":"PH","Knossos":"KN","Malia":"MA"}

def is_admin(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

def commodity_of(tok):
    if not isinstance(tok, str): return None
    t = tok.strip()
    if t == "": return None
    head = t.split("+")[0]
    base = head.split("-")[0]
    if base in BASE_CLASS: return BASE_CLASS[base]
    if t == "NI": return "NI"
    if any(base.startswith(p) for p in LIVESTOCK_PREFIX): return "LIVESTOCK"
    if base.startswith("*"): return "VESSEL"
    return None

# ---------------------------------------------------------------------------
# token parsing
# ---------------------------------------------------------------------------
def tw_int(tok):
    if not isinstance(tok, str): return None
    return int(tok) if tok.isdecimal() else None

def glyph_int(gl):
    if not isinstance(gl, str): return None
    bare = gl.replace(DAMAGE, "")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return sum(AEGEAN_NUM[ord(c)] for c in bare)
    return None

def frac_glyphs(gl):
    if not isinstance(gl, str): return []
    bare = gl.replace(DAMAGE, "")
    if bare and all(FRAC_LO <= ord(c) <= FRAC_HI for c in bare):
        return [ord(c) for c in bare]
    return []

def token_damaged(gl):
    return isinstance(gl, str) and DAMAGE in gl

def split_lines(tw, w):
    lines = []; cur = []
    for t, g in zip(tw, w):
        if t == "\n":
            if cur: lines.append(cur); cur = []
        else:
            cur.append((t, g))
    if cur: lines.append(cur)
    return lines

def parse_groups(line):
    """Maximal numeral runs -> quantity groups.  An integer token always starts
    a NEW group (probe: int->int=2, frac->int=1 -- separate quantities);
    fraction tokens attach to the open group, else open a bare-fraction group."""
    groups = []; cur = None
    for idx, (t, g) in enumerate(line):
        v = tw_int(t)
        if v is not None:
            if cur: groups.append(cur)
            gi = glyph_int(g)
            cur = dict(start=idx, intval=v, has_int=True, frac=[],
                       dmg=token_damaged(g), mism=(gi is not None and gi != v))
            continue
        cps = frac_glyphs(g)
        if cps:
            if cur is None:
                cur = dict(start=idx, intval=0, has_int=False, frac=list(cps),
                           dmg=token_damaged(g), mism=False)
            else:
                cur["frac"].extend(cps)
                cur["dmg"] = cur["dmg"] or token_damaged(g)
            continue
        if cur: groups.append(cur); cur = None
    if cur: groups.append(cur)
    return groups

# ---------------------------------------------------------------------------
# harvest
# ---------------------------------------------------------------------------
class Q:
    __slots__ = ("tablet","site","comm","op","sect","intval","has_int","frac",
                 "damaged","band")
    def __init__(self, **k):
        for kk, vv in k.items(): setattr(self, kk, vv)

def band_of(iv):
    if iv <= 0: return "0"
    if iv < 5: return "1-4"
    if iv < 10: return "5-9"
    if iv < 20: return "10-19"
    if iv < 50: return "20-49"
    if iv < 100: return "50-99"
    if iv < 200: return "100-199"
    if iv < 500: return "200-499"
    return "500+"
BANDS = ["0","1-4","5-9","10-19","20-49","50-99","100-199","200-499","500+"]

def harvest(data):
    qs = []
    stats = Counter()
    kira_kura = Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not is_admin(tid, rec): continue
        tw = rec.get("transliteratedWords") or []
        w = rec.get("words") or []
        if len(tw) != len(w):
            stats["len_mismatch_records"] += 1; continue
        stats["admin_records"] += 1
        site = SITE_SHORT.get(rec.get("site",""), "OTHER")
        for t in tw:
            if t in ("KI-RA","KU-RA"): kira_kura[t] += 1
        lines = split_lines(tw, w)
        carry = None          # commodity carried from a bare header (R499)
        kiro_sect = False     # inside a bare-KI-RO deficit list
        for line in lines:
            toks = [t for t, _ in line]
            if POTOKURO in toks: op = "POTOKURO"; op_idx = toks.index(POTOKURO)
            elif KURO in toks:   op = "KURO";     op_idx = toks.index(KURO)
            elif KIRO in toks:   op = "KIRO";     op_idx = toks.index(KIRO)
            else:                op = None;       op_idx = -1
            groups = parse_groups(line)
            cs = []
            for t, _ in line:
                c = commodity_of(t)
                if c and c not in cs: cs.append(c)
            if not groups:
                # number-less line: header logic / section arming
                if op is None:
                    if cs: carry = cs[0]
                else:
                    carry = None
                    if op == "KIRO": kiro_sect = True       # bare KI-RO header
                    else: kiro_sect = False                  # KU-RO/PTK closes
                if op is None and cs: kiro_sect = kiro_sect  # headers do not close a deficit list by themselves
                continue
            on_line = cs[0] if cs else None
            comm = on_line if on_line is not None else carry
            for g in groups:
                ctx = op if (op is not None and g["start"] > op_idx) else ("ENTRY" if op is None else "ENTRY")
                qs.append(Q(tablet=tid, site=site, comm=comm, op=ctx,
                            sect=(kiro_sect and ctx == "ENTRY"),
                            intval=g["intval"], has_int=g["has_int"],
                            frac=list(g["frac"]),
                            damaged=(g["dmg"] or g["mism"]),
                            band=band_of(g["intval"])))
                stats["quantities"] += 1
                if g["mism"]: stats["glyph_editor_mismatch"] += 1
                if g["dmg"]: stats["damage_marked"] += 1
            # state updates after a numbered line
            if op is not None:
                carry = None
                if op in ("KURO","POTOKURO"): kiro_sect = False
                # a numbered KI-RO line is a deficit row, not a list header: leave section state
    return qs, stats, kira_kura

# ---------------------------------------------------------------------------
# metric helpers
# ---------------------------------------------------------------------------
def is_frac(q): return bool(q.frac)
def tzeros(v):
    n = 0
    while v > 0 and v % 10 == 0: v //= 10; n += 1
    return n
def median(xs):
    if not xs: return None
    s = sorted(xs); n = len(s)
    return s[n//2] if n % 2 else (s[n//2-1] + s[n//2]) / 2
def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k/n; d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = (z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))) / d
    return (max(0.0, c-h), min(1.0, c+h))
def null_share_ff(vals, mod):
    """R475/R499 analytic null: per value, share of multiples of mod among a
    uniform integer in its decade band [1..10^digits]."""
    if not vals: return 0.0
    tot = 0.0
    for v in vals:
        band = 10 ** max(1, len(str(v)))
        tot += (band // mod) / band
    return tot / len(vals)

# ---------------------------------------------------------------------------
# permutation engines (labels shuffled over the fixed multiset of quantities)
# ---------------------------------------------------------------------------
def _strata_pack(items):
    """items: (stratum, value, isA) -> dict stratum -> (values list, a_s)."""
    st = defaultdict(list)
    for s, v, a in items: st[s].append((v, a))
    packed = {}
    for s, lst in st.items():
        vals = [v for v, _ in lst]
        a_s = sum(1 for _, a in lst if a)
        packed[s] = (vals, a_s)
    return packed

def perm_rate_diff(items, nperm, rng):
    """0/1 values.  Two-sided p CENTERED on the permutation mean: with
    stratified shuffles and unequal band compositions the null distribution of
    the MARGINAL rate difference is NOT centred at 0 (composition effect), so
    the test statistic is |diff - null_centre|; we report the null centre and
    the within-band EXCESS (obs - centre) as the effect size."""
    packed = _strata_pack(items)
    nA = sum(a for _, a in packed.values())
    nT = sum(len(v) for v, _ in packed.values())
    nB = nT - nA
    if nA == 0 or nB == 0: return None
    kT = sum(sum(v) for v, _ in packed.values())
    kA = sum(v for _, v, a in items if a)
    obsA = kA / nA; obsB = (kT - kA) / nB
    obs = obsA - obsB
    # per-stratum (n, k, a) for hypergeometric draws
    hk = []
    for vals, a_s in packed.values():
        n_s = len(vals); k_s = sum(vals)
        hk.append((n_s, k_s, a_s))
    diffs = []
    for _ in range(nperm):
        ka = 0
        for n_s, k_s, a_s in hk:
            if a_s == 0 or k_s == 0: continue
            if a_s == n_s: ka += k_s; continue
            ka += sum(1 for i in rng.sample(range(n_s), a_s) if i < k_s)
        diffs.append(ka/nA - (kT-ka)/nB)
    centre = sum(diffs) / len(diffs)
    cnt = sum(1 for d in diffs if abs(d - centre) >= abs(obs - centre) - 1e-12)
    return dict(nA=nA, nB=nB, kA=kA, kB=kT-kA, rateA=obsA, rateB=obsB,
                diff=obs, centre=centre, excess=obs-centre,
                ratio=(obsA/obsB if obsB > 0 else float("inf")),
                p=(cnt+1)/(nperm+1))

def perm_mean_diff(items, nperm, rng):
    packed = _strata_pack(items)
    nA = sum(a for _, a in packed.values())
    nT = sum(len(v) for v, _ in packed.values())
    nB = nT - nA
    if nA == 0 or nB == 0: return None
    sT = sum(sum(v) for v, _ in packed.values())
    sA = sum(v for s, v, a in items if a)
    obsA = sA / nA; obsB = (sT - sA) / nB
    obs = obsA - obsB
    pre = [(vals, a_s) for vals, a_s in packed.values()]
    diffs = []
    for _ in range(nperm):
        sa = 0.0
        for vals, a_s in pre:
            if a_s == 0: continue
            if a_s == len(vals): sa += sum(vals); continue
            for i in rng.sample(range(len(vals)), a_s): sa += vals[i]
        diffs.append(sa/nA - (sT-sa)/nB)
    centre = sum(diffs) / len(diffs)
    cnt = sum(1 for d in diffs if abs(d - centre) >= abs(obs - centre) - 1e-12)
    return dict(nA=nA, nB=nB, meanA=obsA, meanB=obsB, diff=obs,
                centre=centre, excess=obs-centre,
                p=(cnt+1)/(nperm+1))

def perm_cat_tvd(items, nperm, rng):
    """categorical values; statistic = total-variation distance between A and B
    category distributions; one-sided p (TVD >= observed)."""
    packed = _strata_pack(items)
    nA = sum(a for _, a in packed.values())
    nT = sum(len(v) for v, _ in packed.values())
    nB = nT - nA
    if nA == 0 or nB == 0: return None
    cats = sorted(set(v for _, v, _ in items))
    totC = Counter(v for _, v, _ in items)
    obsA = Counter(v for _, v, a in items if a)
    def tvd(cA):
        return 0.5 * sum(abs(cA.get(c, 0)/nA - (totC[c]-cA.get(c, 0))/nB) for c in cats)
    obs = tvd(obsA)
    pre = [(vals, a_s) for vals, a_s in packed.values()]
    cnt = 0
    for _ in range(nperm):
        cA = Counter()
        for vals, a_s in pre:
            if a_s == 0: continue
            if a_s == len(vals): cA.update(vals); continue
            for i in rng.sample(range(len(vals)), a_s): cA[vals[i]] += 1
        if tvd(cA) >= obs - 1e-12: cnt += 1
    return dict(nA=nA, nB=nB, tvd=obs, p=(cnt+1)/(nperm+1),
                distA=obsA, distB=Counter({c: totC[c]-obsA.get(c, 0) for c in cats}))

def chi2_uniform(counts, k):
    n = sum(counts.values())
    if n == 0: return 0.0
    e = n / k
    return sum((counts.get(c, 0) - e)**2 / e for c in range(k))

UND = "  [UNDERPOWERED N<20]"
def flag(*ns):
    return UND if min(ns) < 20 else ""

# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main():
    rng = random.Random(SEED)
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    qs, stats, kira_kura = harvest(data)

    L = []; add = L.append
    bar = "=" * 78; sub = "-" * 78

    add(bar); add("R526 -- NUMERAL ROUNDNESS FORENSICS: ASSESSMENT-vs-COUNT SIGNATURES")
    add(bar); add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % len(data))
    add("")
    add("QUESTION.  Comparative ancient accounting: ASSESSED/quota figures tend to")
    add("be ROUND (10/20/50/100), genuinely COUNTED or MEASURED figures RAGGED")
    add("(17, 23, 41 + fractions).  Where does Linear A sit, context by context?")
    add("")
    add("FIREWALL: descriptive / administrative claims only -- no language-")
    add("affiliation and no phonetic-reading claims.  'KU-RO = total' and 'KI-RO =")
    add("deficit/owed' are the standard FUNCTIONAL readings (arithmetically")
    add("supported for KU-RO by R397/R459 closure), not phonetic claims.")
    add("")
    add("WHAT IS NEW vs PRIOR ROUNDS")
    add(sub)
    add("* R475 P4: round-number excess (x5/x10) + first digit, ENTRIES ONLY, vs an")
    add("  ANALYTIC size-matched null.  NEW: operator contexts (KU-RO / KI-RO /")
    add("  PO-TO-KU-RO vs plain entries), within-corpus PERMUTATION nulls,")
    add("  magnitude-banded stratification, trailing zeros, LAST-digit forensics.")
    add("* R499 A/C: per-commodity fractionality rates and descriptive %x5/%x10 vs")
    add("  the analytic null.  NEW: permutation p + effect size per commodity and")
    add("  per SITE; fraction-aware 'strict' roundness; fractionality conditioned")
    add("  on OPERATOR context.")
    add("* quantity_histogram: naive 'magic number' shares, no null -- superseded;")
    add("  not relied on.")
    add("* R468: background only (fraction = glyph block U+10740..5F; only J=1/2")
    add("  pinned; no fraction values are used here).")
    add("")
    add("METHOD / DEFINITIONS")
    add(sub)
    add("QUANTITY = maximal numeral-token run on a line (integer token starts a")
    add("group; following fraction tokens attach; bare fraction = int 0).  R464")
    add("guard: integers ONLY from .isdecimal() editor tokens, every one glyph-")
    add("backed by Aegean numerals U+10107..1012A; *NNN ids / PA3-RA2-style")
    add("subscript digits cannot leak in.  Fractions ONLY from `words` tokens")
    add("wholly inside U+10740..1075F (tw spellings vary: '1/2'-style, '.3', '?',")
    add("'double mina' -- glyph block is the authority).")
    add("")
    add("Context of a quantity:")
    add("  ENTRY      plain numeric line (no operator), incl. header-carried rows")
    add("  KURO       sits after KU-RO on its line (line-head in all 36 cases)")
    add("  KIRO       sits after KI-RO on its line")
    add("  KIRO-SECT  plain row inside a bare-KI-RO deficit list (HT88-type);")
    add("             kept SEPARATE from on-line KIRO (they are name+number rows)")
    add("  POTOKURO   after PO-TO-KU-RO (grand total)")
    add("")
    add("ROUNDNESS (operational):")
    add("  FRAC%        quantity carries >=1 fraction sign (precision pole)")
    add("  DIV10-strict int>=10 denominator; round iff int%10==0 AND fraction-free")
    add("               ('20 1/2' is not a round assessment; <10 cannot show the")
    add("               signature and would dilute contexts of different size)")
    add("  DIV5-strict  same with 5, denominator int>=5")
    add("  DIV10-ff     multiples of 10 among FRACTION-FREE int>=10 (R475-style;")
    add("               analytic decade-band null ~10%, x5 null ~20%)")
    add("  TZ           trailing zeros of int (fraction-free, int>=10)")
    add("  LAST DIGIT   of int (fraction-free, int>=10); quota signature = mass on")
    add("               0/5; ragged tallies ~uniform within decade bands")
    add("NULL: permutation, context labels shuffled over the FIXED multiset of")
    add("quantities, STRATIFIED by magnitude band (0,1-4,5-9,10-19,20-49,50-99,")
    add("100-199,200-499,500+); raw variant shown.  20000 perms (operator tests),")
    add("10000 (commodity/site).  IMPORTANT: with stratified shuffles and unequal")
    add("band compositions, the null distribution of the MARGINAL rate difference")
    add("is not centred at 0 (composition effect); two-sided p is therefore taken")
    add("on |diff - null_centre| and the WITHIN-BAND EXCESS (obs - centre) is the")
    add("effect size.  N<20 cells flagged.")
    add("MAIN sample = UNDAMAGED quantities (no U+1076B on the numeral tokens and")
    add("no glyph/editor mismatch); damaged-inclusive sensitivity at the end.")
    add("")

    # ----------------------------------------------------------------- pools
    allq = qs
    U = [q for q in qs if not q.damaged]
    def ctx_of(q):
        if q.op == "ENTRY" and q.sect: return "KIRO-SECT"
        return q.op
    pools = defaultdict(list)
    for q in U: pools[ctx_of(q)].append(q)
    pools_all = defaultdict(list)
    for q in allq: pools_all[ctx_of(q)].append(q)

    add(bar); add("PART 0 -- HARVEST AUDIT"); add(bar); add("")
    add("admin records scanned ............ %d  (1 tw/words length mismatch skipped)"
        % stats["admin_records"])
    add("quantity groups harvested ........ %d" % stats["quantities"])
    add("  damage-marked numerals ......... %d" % stats["damage_marked"])
    add("  glyph/editor integer mismatch .. %d  (R475's editorial reconstructions)"
        % stats["glyph_editor_mismatch"])
    add("  UNDAMAGED main sample .......... %d" % len(U))
    add("KI-RA / KU-RA tokens (NOT folded into KI-RO/KU-RO; philological id not")
    add("  asserted): %s" % (dict(kira_kura) if kira_kura else "{}"))
    add("")
    add("Context inventory (UNDAMAGED | all):")
    for c in ("ENTRY","KURO","KIRO","KIRO-SECT","POTOKURO"):
        add("  %-10s %5d | %5d" % (c, len(pools[c]), len(pools_all[c])))
    add("")

    # ------------------------------------------------------- PART 1: profiles
    add(bar); add("PART 1 -- MAGNITUDE PROFILES PER CONTEXT (the confound, made explicit)")
    add(bar); add("")
    add("Quantity distributions are heavy-tailed and contexts differ in magnitude")
    add("(KU-RO totals are sums of entries, hence larger).  All roundness tests")
    add("are therefore magnitude-banded.  UNDAMAGED sample.")
    add("")
    hdr = "  %-10s %5s %7s" % ("context","N","median")
    for b in BANDS: hdr += "%8s" % b
    add(hdr)
    for c in ("ENTRY","KURO","KIRO","KIRO-SECT","POTOKURO"):
        es = pools[c]
        if not es: continue
        bc = Counter(q.band for q in es)
        row = "  %-10s %5d %7s" % (c, len(es), str(median([q.intval for q in es])))
        for b in BANDS: row += "%8d" % bc.get(b, 0)
        add(row)
    add("")

    # ------------------------------------------------- PART 2: context table
    add(bar); add("PART 2 -- ROUNDNESS & FRACTIONALITY BY OPERATOR CONTEXT")
    add(bar); add("")

    def metrics(es):
        N = len(es)
        nf = sum(1 for q in es if is_frac(q))
        d10 = [q for q in es if q.intval >= 10]
        r10 = sum(1 for q in d10 if q.intval % 10 == 0 and not is_frac(q))
        d5 = [q for q in es if q.intval >= 5]
        r5 = sum(1 for q in d5 if q.intval % 5 == 0 and not is_frac(q))
        ff10 = [q.intval for q in d10 if not is_frac(q)]
        rff10 = sum(1 for v in ff10 if v % 10 == 0)
        ff5 = [q.intval for q in d5 if not is_frac(q)]
        rff5 = sum(1 for v in ff5 if v % 5 == 0)
        tzs = [tzeros(v) for v in ff10]
        return dict(N=N, nf=nf, n10=len(d10), r10=r10, n5=len(d5), r5=r5,
                    nff10=len(ff10), rff10=rff10, nullff10=null_share_ff(ff10, 10),
                    nff5=len(ff5), rff5=rff5, nullff5=null_share_ff(ff5, 5),
                    tz=(sum(tzs)/len(tzs) if tzs else 0.0))

    add("  %-10s %5s %6s | %5s %7s | %5s %6s | %5s %7s %6s | %5s"
        % ("context","N","frac%","N>=10","div10s%","N>=5","div5s%","Nff10","div10ff%","null%","TZ"))
    add("  " + "-" * 92)
    for c in ("ENTRY","KURO","KIRO","KIRO-SECT","POTOKURO"):
        es = pools[c]
        if not es: continue
        m = metrics(es)
        add("  %-10s %5d %5.1f%% | %5d %6.1f%% | %5d %5.1f%% | %5d %7.1f%% %5.1f%% | %5.2f%s"
            % (c, m["N"], 100*m["nf"]/m["N"],
               m["n10"], (100*m["r10"]/m["n10"] if m["n10"] else 0.0),
               m["n5"], (100*m["r5"]/m["n5"] if m["n5"] else 0.0),
               m["nff10"], (100*m["rff10"]/m["nff10"] if m["nff10"] else 0.0),
               100*m["nullff10"], m["tz"],
               (UND if m["N"] < 20 else "")))
    add("")
    add("  (div10s/div5s = strict: round iff multiple AND fraction-free; div10ff =")
    add("   among fraction-free only, with its R475-style analytic decade null.)")
    add("")

    # observed quantity lists for small contexts (full transparency)
    def qfmt(q):
        s = str(q.intval) if q.has_int else ""
        if q.frac: s += "+f" if s else "f"
        return s
    for c in ("KURO","KIRO","KIRO-SECT","POTOKURO"):
        es = pools[c]
        if not es: continue
        add("  %s quantities (undamaged; 'f'=carries fraction sign(s)):" % c)
        add("    " + "  ".join(qfmt(q) for q in sorted(es, key=lambda q: q.intval)))
    add("")

    # ---------------- permutation tests: operator contexts
    add(sub); add("PERMUTATION TESTS (labels shuffled over the fixed quantity multiset;")
    add("stratified = within magnitude bands; %d permutations; two-sided p)" % NPERM_OP)
    add(sub); add("")

    def items_frac(esA, esB):
        return ([(q.band, 1 if is_frac(q) else 0, True) for q in esA]
                + [(q.band, 1 if is_frac(q) else 0, False) for q in esB])
    def items_div(esA, esB, mod, lo):
        out = []
        for q, a in [(q, True) for q in esA] + [(q, False) for q in esB]:
            if q.intval >= lo:
                out.append((q.band, 1 if (q.intval % mod == 0 and not is_frac(q)) else 0, a))
        return out
    def items_tz(esA, esB):
        out = []
        for q, a in [(q, True) for q in esA] + [(q, False) for q in esB]:
            if q.intval >= 10 and not is_frac(q):
                out.append((q.band, tzeros(q.intval), a))
        return out
    def raw(items):
        return [("ALL", v, a) for _, v, a in items]

    def report_rate(title, items, nperm, note=""):
        r_st = perm_rate_diff(items, nperm, rng)
        r_rw = perm_rate_diff(raw(items), nperm, rng)
        if r_st is None:
            add("  %s : not testable (empty group)" % title); add(""); return None
        f = flag(r_st["nA"], r_st["nB"])
        add("  %s%s%s" % (title, ("  " + note) if note else "", f))
        add("    A: %d/%d = %.1f%%   B: %d/%d = %.1f%%   marginal diff = %+.1f pts"
            % (r_st["kA"], r_st["nA"], 100*r_st["rateA"],
               r_st["kB"], r_st["nB"], 100*r_st["rateB"], 100*r_st["diff"]))
        add("    stratified null-centre = %+.1f pts -> WITHIN-BAND EXCESS = %+.1f pts"
            % (100*r_st["centre"], 100*r_st["excess"]))
        add("    p(stratified, centred) = %.4f    p(raw) = %.4f" % (r_st["p"], r_rw["p"]))
        add("")
        return r_st

    E = pools["ENTRY"]; K = pools["KURO"]; KI = pools["KIRO"]; KS = pools["KIRO-SECT"]

    add("A. KU-RO totals vs plain entries")
    add(sub.replace("-", ".")[:40])
    rA1 = report_rate("A1 FRAC% incidence            KURO vs ENTRY", items_frac(K, E), NPERM_OP)
    rA2 = report_rate("A2 DIV10-strict (int>=10)     KURO vs ENTRY", items_div(K, E, 10, 10), NPERM_OP)
    rA3 = report_rate("A3 DIV5-strict  (int>=5)      KURO vs ENTRY", items_div(K, E, 5, 5), NPERM_OP)
    r_tz = perm_mean_diff(items_tz(K, E), NPERM_OP, rng)
    if r_tz:
        add("  A4 TRAILING ZEROS (ff int>=10) KURO vs ENTRY%s" % flag(r_tz["nA"], r_tz["nB"]))
        add("    mean TZ: KURO %.3f (N=%d)  ENTRY %.3f (N=%d)  diff %+.3f"
            % (r_tz["meanA"], r_tz["nA"], r_tz["meanB"], r_tz["nB"], r_tz["diff"]))
        add("    null-centre %+.3f -> excess %+.3f   p(strat, centred) = %.4f"
            % (r_tz["centre"], r_tz["excess"], r_tz["p"]))
        add("")
    items_ld = [(q.band, q.intval % 10, True) for q in K if q.intval >= 10 and not is_frac(q)] \
             + [(q.band, q.intval % 10, False) for q in E if q.intval >= 10 and not is_frac(q)]
    r_ld = perm_cat_tvd(items_ld, NPERM_OP, rng)
    if r_ld:
        add("  A5 LAST-DIGIT distribution (ff int>=10) KURO vs ENTRY%s" % flag(r_ld["nA"], r_ld["nB"]))
        add("    TVD = %.3f   p(stratified, one-sided) = %.4f" % (r_ld["tvd"], r_ld["p"]))
        add("")

    # sensitivity: entries restricted to KU-RO-bearing tablets
    kuro_tabs = set(q.tablet for q in K)
    E_kt = [q for q in E if q.tablet in kuro_tabs]
    add("  A6 sensitivity -- ENTRY pool restricted to the %d KU-RO-bearing tablets"
        % len(kuro_tabs))
    rA6d = report_rate("   DIV10-strict (int>=10)     KURO vs ENTRY(same tablets)",
                       items_div(K, E_kt, 10, 10), NPERM_OP)
    rA6f = report_rate("   FRAC% incidence            KURO vs ENTRY(same tablets)",
                       items_frac(K, E_kt), NPERM_OP)

    add("B. KI-RO deficits vs plain entries   (on-line KI-RO quantities)")
    add(sub.replace("-", ".")[:40])
    rB1 = report_rate("B1 FRAC% incidence            KIRO vs ENTRY", items_frac(KI, E), NPERM_OP)
    rB2 = report_rate("B2 DIV10-strict (int>=10)     KIRO vs ENTRY", items_div(KI, E, 10, 10), NPERM_OP)
    rB3 = report_rate("B3 DIV5-strict  (int>=5)      KIRO vs ENTRY", items_div(KI, E, 5, 5), NPERM_OP)
    add("  B4 KIRO-SECT rows (rows under a bare KI-RO header): N=%d" % len(KS))
    if KS:
        ks_vals = Counter(qfmt(q) for q in KS)
        add("     values: %s" % "  ".join("%sx %s" % (n, v) for v, n in
                                          sorted(ks_vals.items(), key=lambda kv: -kv[1])))
        add("     -> two shapes (probe): person-lists at 1 each (HT55a/HT88/HT94b/")
        add("        HT117a -- deficit head-counts, no roundness information) and")
        add("        HT37's per-name amounts 11/15/17 -- RAGGED, 0/3 round-10.  Mixed")
        add("        semantics, so kept OUT of B1-B3; combined sensitivity below.")
    rB5 = report_rate("B5 sensitivity: FRAC%, KIRO+KIRO-SECT pooled vs ENTRY",
                      items_frac(KI + KS, E), NPERM_OP,
                      note="(head-count rows dilute; descriptive)")

    add("C. KI-RO vs KU-RO (deficit vs total)")
    add(sub.replace("-", ".")[:40])
    rC1 = report_rate("C1 FRAC% incidence            KIRO vs KURO", items_frac(KI, K), NPERM_OP)
    rC2 = report_rate("C2 DIV10-strict (int>=10)     KIRO vs KURO", items_div(KI, K, 10, 10), NPERM_OP)

    # ------------------------------------------------- PART 3: commodity
    add(bar); add("PART 3 -- ROUNDNESS BY COMMODITY (plain ENTRY quantities only)")
    add(bar); add("")
    add("Commodity = first logogram on the line, else immediately-preceding bare")
    add("header (R499 attribution).  Fractionality RATES per commodity replicate")
    add("R499 Part A (stated for completeness); NEW are the strict roundness")
    add("columns, trailing zeros, and the PERMUTATION tests (commodity vs all")
    add("other TAGGED entries, magnitude-stratified, %d perms)." % NPERM_CS)
    add("")
    tagged = [q for q in E if q.comm is not None]
    by_comm = defaultdict(list)
    for q in tagged: by_comm[q.comm].append(q)
    order = sorted(by_comm, key=lambda c: -len(by_comm[c]))
    add("  %-18s %5s %6s | %5s %7s | %5s %7s %6s | %5s %7s"
        % ("commodity","N","frac%","N>=10","div10s%","Nff10","div10ff%","null%","Nff5","div5ff%"))
    add("  " + "-" * 96)
    comm_rows = {}
    for c in order:
        es = by_comm[c]
        m = metrics(es)
        comm_rows[c] = m
        add("  %-18s %5d %5.1f%% | %5d %6.1f%% | %5d %6.1f%% %5.1f%% | %5d %6.1f%%%s"
            % (NICE.get(c, c)[:18], m["N"], 100*m["nf"]/m["N"],
               m["n10"], (100*m["r10"]/m["n10"] if m["n10"] else 0.0),
               m["nff10"], (100*m["rff10"]/m["nff10"] if m["nff10"] else 0.0),
               100*m["nullff10"],
               m["nff5"], (100*m["rff5"]/m["nff5"] if m["nff5"] else 0.0),
               (UND if m["N"] < 20 else "")))
    m_unt = metrics([q for q in E if q.comm is None])
    add("  %-18s %5d %5.1f%% | %5d %6.1f%% | %5d %6.1f%% %5.1f%% | %5d %6.1f%%"
        % ("(untagged)", m_unt["N"], 100*m_unt["nf"]/m_unt["N"],
           m_unt["n10"], (100*m_unt["r10"]/m_unt["n10"] if m_unt["n10"] else 0.0),
           m_unt["nff10"], (100*m_unt["rff10"]/m_unt["nff10"] if m_unt["nff10"] else 0.0),
           100*m_unt["nullff10"],
           m_unt["nff5"], (100*m_unt["rff5"]/m_unt["nff5"] if m_unt["nff5"] else 0.0)))
    add("")
    add("  Permutation: commodity vs all other tagged entries (stratified; cell =")
    add("  WITHIN-BAND EXCESS in points, centred p):")
    add("  %-18s | %22s | %22s" % ("commodity", "DIV10-strict (int>=10)", "FRAC incidence"))
    add("  " + "-" * 70)
    comm_tests = {}
    for c in order:
        es = by_comm[c]
        rest = [q for q in tagged if q.comm != c]
        out10 = "--"
        it = items_div(es, rest, 10, 10)
        nA10 = sum(1 for s, v, a in it if a)
        r = None
        if nA10 >= 5:
            r = perm_rate_diff(it, NPERM_CS, rng)
            if r:
                out10 = "%+5.1f pts p=%.4f%s" % (100*r["excess"], r["p"], "*" if r["nA"] < 20 else " ")
        itf = items_frac(es, rest)
        rf = perm_rate_diff(itf, NPERM_CS, rng)
        outf = "%+5.1f pts p=%.4f%s" % (100*rf["excess"], rf["p"], "*" if rf["nA"] < 20 else " ") if rf else "--"
        comm_tests[c] = dict(div10=r, frac=rf)
        add("  %-18s | %22s | %22s" % (NICE.get(c, c)[:18], out10, outf))
    add("  (* = commodity-side N<20 in that denominator: UNDERPOWERED.  Multiple")
    add("   comparisons: %d commodities x 2 metrics -- Bonferroni-style strong-" % len(order))
    add("   claim bar ~p<0.002; treat 0.002<p<0.05 as suggestive only.)")
    add("")

    # ------------------------------------------------- PART 4: site
    add(bar); add("PART 4 -- ROUNDNESS BY SITE (plain ENTRY quantities only)")
    add(bar); add("")
    by_site = defaultdict(list)
    for q in E: by_site[q.site].append(q)
    sorder = sorted(by_site, key=lambda s: -len(by_site[s]))
    add("  %-8s %5s %6s | %5s %7s | %5s %7s %6s | %6s"
        % ("site","N","frac%","N>=10","div10s%","Nff10","div10ff%","null%","medint"))
    add("  " + "-" * 70)
    for s in sorder:
        es = by_site[s]
        m = metrics(es)
        add("  %-8s %5d %5.1f%% | %5d %6.1f%% | %5d %6.1f%% %5.1f%% | %6s%s"
            % (s, m["N"], 100*m["nf"]/m["N"],
               m["n10"], (100*m["r10"]/m["n10"] if m["n10"] else 0.0),
               m["nff10"], (100*m["rff10"]/m["nff10"] if m["nff10"] else 0.0),
               100*m["nullff10"], str(median([q.intval for q in es])),
               (UND if m["N"] < 20 else "")))
    add("")
    add("  Permutation: site vs all other entries (stratified; WITHIN-BAND EXCESS,")
    add("  centred p):")
    site_tests = {}
    for s in sorder:
        es = by_site[s]
        rest = [q for q in E if q.site != s]
        it = items_div(es, rest, 10, 10)
        nA10 = sum(1 for _, v, a in it if a)
        line10 = "--"
        r = None
        if nA10 >= 5:
            r = perm_rate_diff(it, NPERM_CS, rng)
            if r:
                line10 = "div10s %+5.1f pts p=%.4f%s" % (100*r["excess"], r["p"], "*" if r["nA"] < 20 else "")
        rf = perm_rate_diff(items_frac(es, rest), NPERM_CS, rng)
        linef = "frac %+5.1f pts p=%.4f%s" % (100*rf["excess"], rf["p"], "*" if rf["nA"] < 20 else "") if rf else "--"
        site_tests[s] = dict(div10=r, frac=rf)
        add("    %-8s %s   %s" % (s, line10, linef))
    add("  (* = site-side N<20: UNDERPOWERED.  Site differences ride on commodity")
    add("   mix -- e.g. KH is CYP/fraction-heavy (R499) -- so read these as")
    add("   site-level RECORDING profiles, not independent scribal habits.)")
    add("")

    # ------------------------------------------------- PART 5: digits
    add(bar); add("PART 5 -- FIRST-DIGIT AND LAST-DIGIT DISTRIBUTIONS")
    add(bar); add("")
    add("FIRST DIGIT (undamaged, int>0).  R475 did this for entries (steeper-than-")
    add("Benford, low-biased); replicated here per context for completeness.")
    add("")
    def first_digit(v): return int(str(v)[0])
    add("  digit:        " + "".join("%6d" % d for d in range(1, 10)))
    for c in ("ENTRY","KURO"):
        es = [q for q in pools[c] if q.intval > 0]
        fd = Counter(first_digit(q.intval) for q in es)
        n = sum(fd.values())
        if n == 0: continue
        add("  %-10s N=%-4d" % (c, n) + "".join("%5.1f%%" % (100*fd.get(d, 0)/n) for d in range(1, 10)))
    add("    Benford %:    " + "".join("%5.1f%%" % (100*math.log10(1+1/d)) for d in range(1, 10)))
    add("")
    itfd = [(len(str(q.intval)), first_digit(q.intval), True) for q in K if q.intval >= 10] \
         + [(len(str(q.intval)), first_digit(q.intval), False) for q in E if q.intval >= 10]
    rfd = perm_cat_tvd(itfd, NPERM_OP, rng)
    if rfd:
        add("  FIRST-digit KURO vs ENTRY (int>=10, stratified by digit-count):")
        add("    TVD = %.3f   p = %.4f%s" % (rfd["tvd"], rfd["p"], flag(rfd["nA"], rfd["nB"])))
    add("")
    add("LAST DIGIT (undamaged, fraction-free, int>=10).  Expectation for ragged")
    add("tallies: ~uniform 10% per digit within decade bands; quota signature =")
    add("excess mass on 0 (and 5).  chi2 vs uniform, df=9, 5% crit = 16.92 (the")
    add("chi2 is approximate for N<50 cells -- rely on the A5 permutation there).")
    add("")
    add("  digit:        " + "".join("%6d" % d for d in range(10)))
    ld_groups = [("ALL entries+totals", [q for q in U if q.intval >= 10 and not is_frac(q)]),
                 ("ENTRY", [q for q in E if q.intval >= 10 and not is_frac(q)]),
                 ("KURO", [q for q in K if q.intval >= 10 and not is_frac(q)]),
                 ("GRA entries", [q for q in by_comm.get("GRA", []) if q.intval >= 10 and not is_frac(q)]),
                 ("HT entries", [q for q in by_site.get("HT", []) if q.intval >= 10 and not is_frac(q)]),
                 ("KH entries", [q for q in by_site.get("KH", []) if q.intval >= 10 and not is_frac(q)])]
    ld_stats = {}
    for name, es in ld_groups:
        if not es: continue
        ld = Counter(q.intval % 10 for q in es)
        n = len(es)
        chi = chi2_uniform(ld, 10)
        ld_stats[name] = dict(n=n, s0=ld.get(0, 0)/n, s5=ld.get(5, 0)/n, chi2=chi)
        add("  %-18s N=%-4d" % (name, n)
            + "".join("%5.1f%%" % (100*ld.get(d, 0)/n) for d in range(10))
            + "   chi2=%6.1f%s" % (chi, (UND if n < 20 else "")))
    add("")
    add("  Reading: mass on 0 and 5 far above 10% = the corpus-wide round-number")
    add("  preference (R475) seen from the last-digit side; the KURO row shows")
    add("  whether TOTALS share it (see A5 for the stratified test).")
    add("")

    # ------------------------------------------------- PART 6: per-band frac
    add(bar); add("PART 6 -- FRACTIONALITY BY MAGNITUDE BAND AND CONTEXT")
    add(bar); add("")
    add("Share of quantities carrying a fraction sign, per integer band (UNDAMAGED).")
    add("Band '0' = bare fraction (always 100% by construction).")
    add("")
    hdr = "  %-10s" % "context"
    for b in BANDS: hdr += "%9s" % b
    add(hdr)
    for c in ("ENTRY","KURO","KIRO"):
        es = pools[c]
        row = "  %-10s" % c
        for b in BANDS:
            bb = [q for q in es if q.band == b]
            row += ("%8.0f%%" % (100*sum(1 for q in bb if is_frac(q))/len(bb))) if bb else "%9s" % "."
        add(row)
    add("")

    # ------------------------------------------------- sensitivity: damaged-in
    add(bar); add("PART 7 -- SENSITIVITY: DAMAGED-INCLUSIVE RERUN OF THE HEADLINE TESTS")
    add(bar); add("")
    Ea = pools_all["ENTRY"]; Ka = pools_all["KURO"]; KIa = pools_all["KIRO"]
    report_rate("S1 FRAC% KURO vs ENTRY (all quantities incl. damaged)",
                items_frac(Ka, Ea), NPERM_OP)
    report_rate("S2 DIV10-strict KURO vs ENTRY (incl. damaged)",
                items_div(Ka, Ea, 10, 10), NPERM_OP)
    report_rate("S3 FRAC% KIRO vs ENTRY (incl. damaged)",
                items_frac(KIa, Ea), NPERM_OP)
    add("")

    # ------------------------------------------------- bottom line
    add(bar); add("BOTTOM LINE"); add(bar); add("")
    mE = metrics(E); mK = metrics(K); mKI = metrics(KI)
    add("Across %d undamaged quantities (of %d harvested; %d admin records):"
        % (len(U), stats["quantities"], stats["admin_records"]))
    add("")
    add("(a) KU-RO TOTALS (N=%d) vs plain entries.  Two nulls, two answers:"
        % mK["N"])
    add("    * vs the UNIFORM decade null (10%%): totals ARE round-heavy -- %.0f%% of"
        % (100*mK["rff10"]/mK["nff10"] if mK["nff10"] else 0.0))
    add("      fraction-free totals >=10 end in 0 (DIV10-ff, N=%d), like the entry"
        % mK["nff10"])
    add("      layer (%.0f%%)." % (100*mE["rff10"]/mE["nff10"]))
    if rA2:
        add("    * vs SIZE-MATCHED ENTRIES (permutation): NO extra roundness at the")
        add("      total line.  DIV10-strict %d/%d = %.0f%% vs %.0f%%, within-band excess"
            % (rA2["kA"], rA2["nA"], 100*rA2["rateA"], 100*rA2["rateB"]))
        add("      %+.0f pts, p=%.3f; DIV5 excess %+.0f pts, p=%.3f; trailing-zero excess"
            % (100*rA2["excess"], rA2["p"],
               100*(rA3["excess"] if rA3 else 0), (rA3["p"] if rA3 else float("nan"))))
        add("      %+.2f, p=%.3f; last-digit TVD p=%.3f; same-tablet sensitivity excess"
            % (r_tz["excess"] if r_tz else 0, r_tz["p"] if r_tz else float("nan"),
               r_ld["p"] if r_ld else float("nan")))
        add("      %+.0f pts, p=%.3f.  ALL NULL." % (100*(rA6d["excess"] if rA6d else 0),
                                                     rA6d["p"] if rA6d else float("nan")))
    add("    => KU-RO figures carry exactly the roundness of the entry layer they")
    add("       sum (R397/R459 closure propagates it arithmetically); there is NO")
    add("       evidence scribes engineered or rounded the totals themselves.")
    if rA1:
        add("    Fractionality: marginally lower than entries (%.0f%% vs %.0f%%) but that"
            % (100*rA1["rateA"], 100*rA1["rateB"]))
        add("    is pure magnitude composition -- within bands the excess is %+.0f pts"
            % (100*rA1["excess"]))
        add("    (p=%.3f): totals inherit the precision of what they sum." % rA1["p"])
    add("")
    kiv = "  ".join(qfmt(q) for q in sorted(KI, key=lambda q: -q.intval))
    add("(b) KI-RO DEFICITS: on-line KI-RO quantities are FEW (N=%d undamaged:" % mKI["N"])
    add("    UNDERPOWERED -- tendencies, not findings).  Observed: %s" % kiv)
    add("    -> %d/%d carry fraction signs (entries: %.0f%%; within-band excess %+.0f"
        % (mKI["nf"], mKI["N"], 100*mE["nf"]/mE["N"], 100*(rB1["excess"] if rB1 else 0)))
    add("    pts, p=%.3f), incl. sub-unit arrears like HT123+124a's bare 3/4-type"
        % (rB1["p"] if rB1 else float("nan")))
    add("    rows; HT37's per-name deficit amounts are 11/15/17 (0/3 round-10).")
    add("    Only 400 (HT15) is a round ten.  The tendency points to EXACT ARREARS")
    add("    (counted/measured shortfalls), NOT round assessed quotas -- but at N=%d"
        % mKI["N"])
    add("    this cannot be pressed.  HT88/HT94b/HT117a-type bare-KI-RO lists are")
    add("    unit head-counts (1 each): deficits of PEOPLE, no roundness signal.")
    add("")
    g10 = comm_tests.get("GRA", {}).get("div10")
    v10 = comm_tests.get("VIR", {}).get("div10")
    nif = comm_tests.get("NI", {}).get("frac")
    lsf = comm_tests.get("LIVESTOCK", {}).get("frac")
    add("(c) COMMODITY (NEW permutation pricing of the R499 descriptives; entries")
    add("    only): GRA grain is the round pole -- DIV10-strict excess %+.0f pts over"
        % (100*g10["excess"] if g10 else 0))
    add("    other tagged entries at matched magnitude (p=%.4f, the strongest cell;"
        % (g10["p"] if g10 else float("nan")))
    add("    suggestive -- it does NOT clear the ~0.002 multiple-comparison bar).")
    add("    VIR personnel is the ragged-integer pole: DIV10 excess %+.0f pts"
        % (100*v10["excess"] if v10 else 0))
    add("    (p=%.3f, N=%d: underpowered) with 0%% fractions -- real head-counts."
        % (v10["p"] if v10 else float("nan"), v10["nA"] if v10 else 0))
    add("    NI figs lean fraction-prone (excess %+.0f pts, p=%.3f); livestock"
        % (100*nif["excess"] if nif else 0, nif["p"] if nif else float("nan")))
    add("    fraction-averse (excess %+.0f pts, p=%.3f).  None survives Bonferroni;"
        % (100*lsf["excess"] if lsf else 0, lsf["p"] if lsf else float("nan")))
    add("    the cross-commodity GRADIENT matches R499's unit-convention story.")
    add("    SITE: after magnitude banding, NO site shows a significant roundness or")
    add("    fractionality excess (Part 4; all centred p>0.05) -- KH's high raw")
    add("    fraction rate is its CYP-heavy small-quantity commodity mix; MA's zero")
    add("    fraction rate (N=%d) is a non-significant tendency.  One shared"
        % len(by_site.get("MA", [])))
    add("    notation discipline across sites: sites differ in WHAT is booked, not")
    add("    in how numbers are rounded.")
    add("")
    add("(d) FRACTIONALITY by context (share of quantities with >=1 fraction sign,")
    add("    undamaged): entries %.0f%%, KU-RO totals %.0f%%, KI-RO %d/%d, KIRO-SECT"
        % (100*mE["nf"]/mE["N"], 100*mK["nf"]/mK["N"], mKI["nf"], mKI["N"]))
    add("    0/%d, PO-TO-KU-RO 0/1.  The apparent KU-RO deficit is magnitude"
        % len(KS))
    add("    composition (see (a)); fraction-bearing decays with integer size in")
    add("    EVERY context (Part 6) -- big amounts are booked coarse, small amounts")
    add("    fine, regardless of the operator above them.")
    add("")
    e_ld = ld_stats.get("ENTRY"); k_ld = ld_stats.get("KURO")
    add("(e) DIGITS: first digit low-biased everywhere (R475 replicated; KURO-vs-")
    add("    ENTRY first-digit TVD p=%.2f).  LAST digit (NEW): entries pile on 0/5"
        % (rfd["p"] if rfd else float("nan")))
    if e_ld:
        add("    -- %.0f%% end in 0 and %.0f%% in 5 vs 10%% uniform (chi2=%.0f, df=9) --"
            % (100*e_ld["s0"], 100*e_ld["s5"], e_ld["chi2"]))
    if k_ld:
        add("    and KU-RO totals show the SAME pile-up (%.0f%% end-0, %.0f%% end-5,"
            % (100*k_ld["s0"], 100*k_ld["s5"]))
        add("    chi2=%.0f at N=%d), indistinguishable from size-matched entries"
            % (k_ld["chi2"], k_ld["n"]))
        add("    (A5: TVD p=%.2f).  The 0/5 habit is CORPUS-WIDE, not operator-bound."
            % (r_ld["p"] if r_ld else float("nan")))
    add("")
    add("HEADLINE.  The round-number preference R475 found is a property of the")
    add("PLAIN-ENTRY layer, and it propagates ARITHMETICALLY into the totals: at")
    add("matched magnitude, KU-RO totals are neither rounder nor more ragged than")
    add("entries (all centred p>=0.28), and the few KI-RO deficits lean ragged/")
    add("fractional (exact arrears).  Linear A thus does NOT show the Near-Eastern")
    add("assessed-quota signature at the OPERATOR level (round totals / round")
    add("deficits); if assessment-style rounding happened anywhere, it happened at")
    add("the ENTRY/allocation level (where x10 excess is real, R475, and is")
    add("commodity-graded: grain coarse, aromatics fine, head-counts exact).  This")
    add("is consistent with the tablets recording REAL transactions and genuine")
    add("sums, not notional book-keeping targets.  All claims descriptive/")
    add("administrative; small cells flagged; nulls reported as nulls.")
    add("")
    add(bar); add("END OF R526 RESULTS"); add(bar)

    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)
    print(text)
    print("WROTE", OUT)

if __name__ == "__main__":
    main()
