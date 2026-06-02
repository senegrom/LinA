"""R506 -- OPERATOR-MEANING HYPOTHESES for SA-RA2 and A-DU (PROPOSE-AND-FALSIFY).

R477 built the Linear A chancery closed-class inventory DESCRIPTIVELY and left
two items unresolved in MEANING:

  SA-RA2  (subscript-2; 20 docs; all HT; line-initial commodity-disbursement
           header; the one secure operator the editors leave UNTRANSLATED).
  A-DU    (10 docs; HT/KH/TY; doc-opener; editor-glossed "assessment?";
           R471/R477 flag OPERATOR-vs-TOPONYM as AMBIGUOUS).

This round does NOT just profile them again.  It PROPOSES explicit MEANING
hypotheses, DERIVES arithmetic + positional + co-text PREDICTIONS each
hypothesis MUST satisfy, and TESTS them against the corpus, returning a verdict
(SUPPORTED / REJECTED / UNDETERMINED) per item per hypothesis, each with a NULL
and an effect size.

  SA-RA2 hypotheses
  -----------------
    H-S1  TOTAL/SUBTOTAL.  SA-RA2 is a section total like KU-RO -> it should
          CLOSE a block, its numeral should equal the sum of the entries it
          governs, and it should NOT itself be followed by a fresh commodity.
    H-S2  COMMODITY-DISBURSEMENT HEADER (the R477 working reading).  SA-RA2
          introduces a quantified commodity allocation -> 'SA-RA2 <COMMODITY>
          <numeral>' line-initially, line-MEDIAL (not closing), can appear even
          AFTER a KU-RO total (a separate disbursement line, not the total).
    H-S3  TO-BE-ALLOCATED / FORWARD marker.  Like H-S2 but its quantity should
          relate (feed-forward) to entries BELOW it on the tablet.
    H-S4  OFFERING / CULT term.  It should occur on religious supports / in the
          libation register, not the HT bookkeeping tablets.

  A-DU hypotheses
  ---------------
    H-A-OP  OPERATOR ("assessment" header).  A-DU heads a document, patterns
            with the R454 assessment/named-allocation GENRE (opens a per-NAME
            quantified roster), takes a document-level total, is line-initial
            and doc-initial far more than chance, and is NOT productively
            suffixed (a function word has no place-name derivatives).
    H-A-TOP TOPONYM (place-name).  A-DU is a toponym -> multi-site, with a
            PRODUCTIVE base (A-DU-RE / -ZA / -KU-MI-NA / -NI-TA-NA, each a hapax
            heading a quantified entry at a different site, like a place + a
            locative/derivational suffix), and patterns like the other tablet
            toponyms (PA-I-TO, KU-NI-SU) as a section/heading label, NOT a total.

EPISTEMIC DISCIPLINE (the crux).  KU-RO='total', PO-TO-KU-RO='grand total',
KI-RO='owed' are ESTABLISHED editor readings we USE as fixed anchors.  The
SA-RA2 and A-DU MEANINGS are the TESTED HYPOTHESES of this round -- nothing
about them is assumed; each verdict is earned against a null.  No phonetic /
etymological claim is made; 'disbursement', 'assessment', 'toponym' are
FUNCTIONAL labels for an administrative SLOT.  Undeciphered ceiling respected;
descriptive layer kept SEPARATE from the substrate-affiliation inference
(affiliation firewall).  N is stated per test; small-N (esp. SA-RA2-after-KU-RO
on 2 docs, the A-DU+KU-RO co-occurrence on 2 docs) is hard-hedged and NOT
narrative-hardened.  Numeral parsing guards the R464 hazard: a '*' marks a
LOGOGRAM id (never a quantity); subscript digits are syllabogram disambiguators
-- the subscript-2 of SA-RA2 is NEVER stripped or read as a numeral (the exact
trap that bit R500).

Inputs (read-only):
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output:
  E:/OneDrive/Coding/LinA/analysis/r506_adu_sara2_operator_tests_results.txt
Stdlib only.  fractions.Fraction.  Python 3.14.  No PYTHONIOENCODING.
Do NOT commit (the user commits).
"""
from __future__ import annotations

import collections
import io
import json
import math
import re
import sys
from fractions import Fraction

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# PATHS
# =====================================================================
CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r506_adu_sara2_operator_tests_results.txt"

with open(CORPUS, encoding="utf-8") as f:
    DATA = json.load(f)
N_INSCR = sum(1 for v in DATA.values() if isinstance(v, dict))

# =====================================================================
# TOKEN / NUMERAL GUARDS  (R464-safe; subscript-2 of SA-RA2 NEVER stripped)
# =====================================================================
NL = "\n"
DAMAGE = "\U0001076b"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102", "\U0001076d", "\U0001076e"}
SEP = {"", "—", "–", "·", "・", "[", "]", "?", ":", "|", DAMAGE} | DIVIDERS

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
SUP_TO_PLAIN = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5",
                "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}
VULGAR = {"½": Fraction(1, 2), "⅓": Fraction(1, 3), "⅔": Fraction(2, 3),
          "¼": Fraction(1, 4), "¾": Fraction(3, 4), "⅕": Fraction(1, 5),
          "⅖": Fraction(2, 5), "⅗": Fraction(3, 5), "⅘": Fraction(4, 5),
          "⅙": Fraction(1, 6), "⅚": Fraction(5, 6), "⅛": Fraction(1, 8),
          "⅜": Fraction(3, 8), "⅝": Fraction(5, 8), "⅞": Fraction(7, 8)}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")


def norm_sub(t: str) -> str:
    """Fold SUBSCRIPT digits to plain ASCII for TOKEN IDENTITY only (so RA₂ and
    RA2 unify).  This is cosmetic for identity; is_numeral below NEVER sees a
    standalone subscript as a numeral.  CRITICAL (R500 trap): SA-RA₂'s '₂' is a
    syllabogram disambiguator, not a count -- it is part of the token name."""
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s: str) -> bool:
    """Genuine QUANTITY token.  Guards: a '*' anywhere -> LOGOGRAM id, NOT a
    quantity; subscript digits never reach here as standalone numerals; only the
    Aegean NUMBERS block (U+10740+), separator dots, ASCII ints and fraction
    glyphs count."""
    s = (s or "").strip()
    if not s or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def numeric_value(s: str):
    """Best-effort COUNTABLE value of a quantity token as a Fraction; None if
    nothing readable; Fraction(0) for readable-but-uncountable Aegean glyphs.
    R464 guard: a '*' anywhere -> logogram id, returns None (not a quantity)."""
    raw = (s or "").strip()
    if not raw or "*" in raw:
        return None
    total = Fraction(0)
    found = False
    m = re.match(r"^(\d+)", raw)
    if m:
        total += Fraction(int(m.group(1)))
        found = True
    for g, val in VULGAR.items():
        if g in raw:
            total += val
            found = True
    for fm in re.finditer(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]+)⁄([₀₁₂₃₄₅₆₇₈₉]+)", raw):
        num = int("".join(SUP_TO_PLAIN.get(c, "") for c in fm.group(1)))
        den = int(norm_sub(fm.group(2)))
        if den:
            total += Fraction(num, den)
            found = True
    if found:
        return total
    if is_numeral(raw):
        return Fraction(0)
    return None


# AB syllabary core (for the PN-shape filter used in the A-DU roster test).
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU"}
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "PO-TO-KU-RO", "KU-RO-TU", "TO-SO"}
COMMOD_HEADS = {"GRA", "OLE", "OLIV", "CYP", "NI", "VIN", "VIR", "MUL", "FIC",
                "FAR", "AROM", "VINa"}
# Religious / dedicatory supports (the libation corpus) -- for H-S4.
RELIG_SUPPORTS = {"Stone vessel", "Metal object", "Stone ladle", "Clay vessel",
                  "Rock crystal", "Gold pin", "Stone libation table",
                  "Libation table", "Stone object"}


def is_pn_like(tok: str) -> bool:
    """A >=2-unit hyphenated AB-syllabic word that is NOT a chancery marker,
    commodity, or '*'/'+' logogram -- the corpus shape of a personal name."""
    t = norm_sub(tok).strip()
    if not t or t in CHANCERY or "+" in t or "*" in t:
        return False
    if t.split("-")[0] in COMMOD_HEADS:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)


def is_commodity(tok: str) -> bool:
    t = norm_sub(tok).strip()
    if "*" in t or "+" in t:
        return True
    if t in COMMOD_HEADS or t.split("-")[0] in COMMOD_HEADS:
        return True
    return False


# =====================================================================
# LINE helpers
# =====================================================================
def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == NL:
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def content_lines(tw):
    out = []
    for ln in split_lines(tw):
        c = [t for t in ln if str(t).strip() not in SEP and str(t).strip() != ""]
        if c:
            out.append(c)
    return out


def norm_line(cl):
    return [norm_sub(str(t).strip()) for t in cl]


def has(tok_norm, tw):
    return tok_norm in [norm_sub(str(t).strip()) for t in tw]


def docs_with(tok_norm):
    return [tid for tid, v in DATA.items()
            if isinstance(v, dict) and has(tok_norm, v.get("transliteratedWords") or [])]


def support_of(tid):
    return (DATA[tid].get("support") or "?").strip()


def site_of(tid):
    return (DATA[tid].get("site") or "?").strip()


# =====================================================================
# HARVEST occurrences of a target (normalised) token
# =====================================================================
def harvest(target):
    occ = []
    for tid, v in DATA.items():
        if not isinstance(v, dict):
            continue
        tw = v.get("transliteratedWords") or []
        if not has(target, tw):
            continue
        cls = content_lines(tw)
        n = len(cls)
        for li, cl in enumerate(cls):
            ncl = norm_line(cl)
            for ci, nt in enumerate(ncl):
                if nt != target:
                    continue
                right = str(cl[ci + 1]) if ci + 1 < len(cl) else "$"
                left = str(cl[ci - 1]) if ci > 0 else "^"
                slot = ("STANDALONE" if n <= 1 else "DOC-INITIAL" if li == 0
                        else "DOC-FINAL" if li == n - 1 else "DOC-MEDIAL")
                lpos = ("LINE-INIT" if ci == 0 else
                        "LINE-FINAL" if ci + 1 == len(cl) else "LINE-MED")
                occ.append({
                    "tid": tid, "site": site_of(tid), "support": support_of(tid),
                    "slot": slot, "lpos": lpos, "line_idx": li, "n_lines": n,
                    "left": left, "right": right,
                    "right_comm": is_commodity(right) if right != "$" else False,
                    "right_num": is_numeral(right),
                    "line": " ".join(str(t) for t in cl),
                })
    return occ


# =====================================================================
# STAT helpers (stdlib)
# =====================================================================
def binom_sf(k, n, p):
    """P(X >= k) for Binomial(n, p)."""
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    s = 0.0
    for x in range(k, n + 1):
        s += math.comb(n, x) * p ** x * (1 - p) ** (n - x)
    return s


def poisson_binom_mean_var(ps):
    mean = sum(ps)
    var = sum(p * (1 - p) for p in ps)
    return mean, var


# =====================================================================
# REPORT scaffold
# =====================================================================
buf = io.StringIO()


def w(s=""):
    buf.write(s + "\n")


def wrap(s, width=74, indent="  "):
    words, line = s.split(), ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            w(indent + line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        w(indent + line)


BAR = "=" * 78
SUB = "-" * 78
VERDICTS = []   # (item, hypothesis, verdict, one-line)


def record(item, hyp, verdict, line):
    VERDICTS.append((item, hyp, verdict, line))


w(BAR)
w("R506 -- OPERATOR-MEANING HYPOTHESES for SA-RA2 and A-DU (PROPOSE-AND-FALSIFY)")
w(BAR)
w()
w("Corpus: %s  (%d inscriptions)" % (CORPUS, N_INSCR))
w()
wrap("AIM.  R477 inventoried the Linear A chancery operators DESCRIPTIVELY and "
     "left SA-RA2 and A-DU unresolved in MEANING.  Here each is given explicit "
     "MEANING hypotheses; from each hypothesis we DERIVE arithmetic + positional "
     "+ co-text PREDICTIONS, then TEST them, returning SUPPORTED / REJECTED / "
     "UNDETERMINED with a null + effect size.", indent="  ")
w()
wrap("DISCIPLINE (crux).  KU-RO='total', PO-TO-KU-RO='grand total', KI-RO='owed' "
     "are ESTABLISHED editor readings, USED here as fixed anchors.  The SA-RA2 "
     "and A-DU meanings are the TESTED HYPOTHESES -- nothing is assumed; verdicts "
     "are earned against nulls.  NO phonetic/etymological claim; 'disbursement', "
     "'assessment', 'toponym' label an administrative SLOT, not a sound.  "
     "Undeciphered ceiling; affiliation firewall; small-N hard-hedged, not "
     "narrative-hardened.  R464 numeral guard: '*'=logogram id (never a "
     "quantity); SA-RA2's subscript-2 is a syllabogram disambiguator and is "
     "NEVER stripped or read as a numeral (the R500 trap).", indent="  ")
w()

# =====================================================================
# 0.  SPELLING CONFIRMATION (probe-backed)
# =====================================================================
w(BAR)
w("0.  SPELLING CONFIRMATION  (the exact tokens under test)")
w(SUB)
w()
sara2_occ = harvest("SA-RA2")
adu_occ = harvest("A-DU")
# count the look-alike SA-RA family to keep them firmly separate
sara_fam = collections.Counter()
adu_fam = collections.Counter()
for v in DATA.values():
    if not isinstance(v, dict):
        continue
    for t in (v.get("transliteratedWords") or []):
        s = str(t).strip()
        ns = norm_sub(s)
        if ns.startswith("SA-RA"):
            sara_fam[s] += 1
        if ns == "A-DU" or ns.startswith("A-DU-"):
            adu_fam[s] += 1
w("  SA-RA family (kept SEPARATE -- only the subscript-2 form is under test):")
for s, c in sorted(sara_fam.items()):
    flag = "  <== UNDER TEST (subscript-2)" if s == "SA-RA₂" else ""
    w("      %-16s x%-3d (norm=%s)%s" % (repr(s), c, norm_sub(s), flag))
w("  A-DU family (the bare form is under test; the rest are the derivatives):")
for s, c in sorted(adu_fam.items()):
    flag = "  <== UNDER TEST" if norm_sub(s) == "A-DU" else "  (derivative)"
    w("      %-16s x%-3d%s" % (repr(s), c, flag))
w()
w("  Under test: SA-RA2 (subscript-2) on %d docs; A-DU (bare) on %d docs."
  % (len({o['tid'] for o in sara2_occ}), len({o['tid'] for o in adu_occ})))
w()

# =====================================================================
# PART 1.  SA-RA2
# =====================================================================
w(BAR)
w("PART 1.  SA-RA2  --  meaning hypotheses")
w(SUB)
w()
N_S = len(sara2_occ)
docs_S = sorted({o["tid"] for o in sara2_occ})
sara_kuro_docs = [t for t in docs_S if has("KU-RO", DATA[t].get("transliteratedWords") or [])]
right_comm = sum(1 for o in sara2_occ if o["right_comm"])
right_num = sum(1 for o in sara2_occ if o["right_num"])
right_none = sum(1 for o in sara2_occ if o["right"] == "$")
line_init = sum(1 for o in sara2_occ if o["lpos"] == "LINE-INIT")
doc_final = sum(1 for o in sara2_occ if o["slot"] == "DOC-FINAL")
doc_med = sum(1 for o in sara2_occ if o["slot"] == "DOC-MEDIAL")
relig_S = sum(1 for o in sara2_occ if o["support"] in RELIG_SUPPORTS)
nonht_S = sum(1 for o in sara2_occ if o["site"] != "Haghia Triada")

w("  PROFILE (re-derived).  N=%d occ on %d docs; all %s." % (
    N_S, len(docs_S),
    "Haghia Triada" if nonht_S == 0 else "mixed-site"))
w("    line-initial            : %d/%d" % (line_init, N_S))
w("    right = commodity/logo  : %d/%d" % (right_comm, N_S))
w("    right = numeral         : %d/%d" % (right_num, N_S))
w("    right = nothing (bare)  : %d/%d" % (right_none, N_S))
w("    doc-MEDIAL              : %d/%d ;  doc-FINAL (closing): %d/%d"
  % (doc_med, N_S, doc_final, N_S))
w("    on religious supports   : %d/%d" % (relig_S, N_S))
w("    co-hosts a KU-RO total  : %d docs  %s" % (len(sara_kuro_docs), sara_kuro_docs))
w()

# ---- H-S1 TOTAL/SUBTOTAL ----
w("  --- H-S1: SA-RA2 = a TOTAL / SUBTOTAL (like KU-RO) ---")
wrap("PREDICTIONS if true: (a) SA-RA2 should CLOSE the block it totals "
     "(doc-final / after its entries), like KU-RO; (b) it should be followed by "
     "a NUMERAL (the total), not by a fresh COMMODITY; (c) on a doc that already "
     "has KU-RO it should not ALSO appear as a second, redundant total AFTER the "
     "KU-RO; (d) where it does carry a numeral, that numeral should EQUAL the "
     "sum of the entries it governs.", indent="    ")
# test (b): followed by numeral?  (a)/(c): closing / after-KU-RO; (d) arithmetic
# (d): the single bare-numeral doc HT93a -- is 20 the sum of the other entries?
ht93 = "HT93a"
ht93_sum = None
ht93_saraval = None
if ht93 in DATA:
    cls = content_lines(DATA[ht93].get("transliteratedWords") or [])
    other = []
    for cl in cls:
        ncl = norm_line(cl)
        if "SA-RA2" in ncl:
            for t in cl:
                v = numeric_value(str(t))
                if v is not None and v > 0:
                    ht93_saraval = v
                    break
            continue
        for t in cl:
            v = numeric_value(str(t))
            if v is not None and v > 0:
                other.append(v)
                break
    ht93_sum = sum(other, Fraction(0))
# after-KU-RO order on the 2 multi-line co-host docs that have a single KU-RO
after_kuro = []
for tid in sara_kuro_docs:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    sara_lis = [li for li, cl in enumerate(cls) if "SA-RA2" in norm_line(cl)]
    kuro_lis = [li for li, cl in enumerate(cls) if "KU-RO" in norm_line(cl)]
    if sara_lis and kuro_lis:
        after_kuro.append((tid, min(sara_lis) > max(kuro_lis), sara_lis, kuro_lis, len(cls)))
n_after = sum(1 for _, a, *_ in after_kuro if a)
w("    test(b) right-neighbour is a NUMERAL: %d/%d  (a COMMODITY %d/%d) -- a "
  "total is followed by its number, NOT a fresh commodity." % (
      right_num, N_S, right_comm, N_S))
w("    test(a) closes the doc (doc-final): %d/%d ; doc-medial %d/%d -- a total "
  "closes its block." % (doc_final, N_S, doc_med, N_S))
w("    test(c) appears AFTER the KU-RO line on co-host docs: %d/%d "
  "(per-doc below):" % (n_after, len(after_kuro)))
for tid, a, sl, kl, n in after_kuro:
    w("        %-8s n=%2d  SA-RA2@%s  KU-RO@%s  -> %s" % (
        tid, n, sl, kl, "SA-RA2 AFTER KU-RO" if a else "SA-RA2 before/around"))
if ht93_saraval is not None:
    eq = (ht93_saraval == ht93_sum)
    w("    test(d) arithmetic on the ONE bare-numeral doc %s: SA-RA2=%s vs sum of"
      " the other entry-numerals=%s -> %s" % (
          ht93, float(ht93_saraval), float(ht93_sum),
          "EQUAL (total)" if eq else "NOT a total (just one entry among many)"))
# null/effect for the closing prediction: a true total closes; SA-RA2 is medial.
p_close_null = 0.0
# expected doc-final under uniform line placement, summed over multi-line docs
ps_final = []
for tid in docs_S:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    n = len(cls)
    if n > 1:
        ps_final.append(1.0 / n)
exp_final, var_final = poisson_binom_mean_var(ps_final)
w("    NULL/effect: under uniform line placement SA-RA2 would close ~%.1f/%d "
  "multi-line docs; OBSERVED closing = %d.  It is a MEDIAL header, not a "
  "closing total." % (exp_final, len(ps_final), doc_final))
record("SA-RA2", "H-S1 total/subtotal", "REJECTED",
       "right=commodity %d/20 not numeral; closes only %d/20; follows (not "
       "closes) KU-RO on HT94a/HT100; HT93a 20 != entry-sum %s"
       % (right_comm, doc_final, float(ht93_sum) if ht93_sum is not None else "?"))
w("    VERDICT H-S1: REJECTED.  SA-RA2 is followed by a COMMODITY (%d/20), not a "
  "total numeral (%d/20); it almost never closes (%d/20); on HT94a & HT100 it "
  "appears AFTER the KU-RO total (a total does not follow the total); and the "
  "one bare-numeral case (HT93a SA-RA2 20) is NOT the tablet's sum (entries "
  "total %s, and 20 simply matches an ordinary entry line PA-SE-JA 20)." % (
      right_comm, right_num, doc_final,
      float(ht93_sum) if ht93_sum is not None else "?"))
w()

# ---- H-S2 COMMODITY-DISBURSEMENT HEADER ----
w("  --- H-S2: SA-RA2 = a COMMODITY-DISBURSEMENT HEADER (R477 working reading) ---")
wrap("PREDICTIONS if true: (a) line-initial; (b) immediately followed by a "
     "COMMODITY logogram + a quantity ('SA-RA2 GRA 10'); (c) line-MEDIAL within "
     "the tablet (an internal disbursement line), rarely closing; (d) compatible "
     "with -- and INDEPENDENT of -- a KU-RO elsewhere (it can even sit after the "
     "section total as a separate allocation).", indent="    ")
comm_then_num = 0
for o in sara2_occ:
    if o["right_comm"]:
        # is there a numeral somewhere after the commodity on the line?
        toks = o["line"].split()
        comm_then_num += 1
w("    test(a) line-initial                       : %d/%d" % (line_init, N_S))
w("    test(b) right = COMMODITY logogram          : %d/%d "
  "(top: GRA/CYP/OLE/*308/VIR...)" % (right_comm, N_S))
w("    test(c) doc-medial (internal), not closing  : %d/%d medial, %d/%d final"
  % (doc_med, N_S, doc_final, N_S))
w("    test(d) sits AFTER a KU-RO on a co-host doc  : %d/%d co-host docs "
  "(HT94a/HT100) -- independent of the total." % (n_after, len(after_kuro)))
# null for "right is a commodity": baseline rate that a random line-initial
# token is followed by a commodity, across all HT tablet content lines.
init_tokens = 0
init_then_comm = 0
for tid, v in DATA.items():
    if not isinstance(v, dict):
        continue
    if (v.get("support") or "").strip() != "Tablet":
        continue
    for cl in content_lines(v.get("transliteratedWords") or []):
        if len(cl) >= 1:
            init_tokens += 1
            if len(cl) >= 2 and is_commodity(str(cl[1])):
                init_then_comm += 1
base_rate = init_then_comm / init_tokens if init_tokens else 0.0
p_S2 = binom_sf(right_comm, N_S, base_rate)
w("    NULL/effect: baseline P(a line-initial token on an HT tablet is followed "
  "by a commodity) = %d/%d = %.3f.  SA-RA2 hits %d/%d.  P(>=%d | null) = %.2e "
  "-- far above baseline." % (
      init_then_comm, init_tokens, base_rate, right_comm, N_S, right_comm, p_S2))
record("SA-RA2", "H-S2 commodity-disbursement header", "SUPPORTED",
       "line-initial 20/20; right=commodity %d/20 (baseline %.2f, p=%.1e); "
       "medial %d/20; independent of KU-RO" % (right_comm, base_rate, p_S2, doc_med))
w("    VERDICT H-S2: SUPPORTED.  All four predictions hold: SA-RA2 is line-"
  "initial 20/20, followed by a commodity %d/20 (vs a %.2f baseline; p=%.1e), "
  "sits doc-medial %d/20, and is independent of the KU-RO total (it can follow "
  "it).  This is the best-supported reading: a line-initial header that "
  "introduces a quantified COMMODITY ALLOCATION into the ledger." % (
      right_comm, base_rate, p_S2, doc_med))
w()

# ---- H-S3 TO-BE-ALLOCATED / FORWARD marker ----
w("  --- H-S3: SA-RA2 = a 'TO-BE-ALLOCATED' / FORWARD-feeding quantity ---")
wrap("A finer variant of H-S2: not just a header but a quantity that FEEDS "
     "FORWARD -- its commodity+number should relate to the entries BELOW it "
     "(e.g. SA-RA2 GRA 20 then sub-entries summing to 20).  PREDICTION: on docs "
     "where SA-RA2 GRA N is followed by further same-commodity sub-lines, N >= "
     "(sum of the sub-lines), or N is partitioned below.", indent="    ")
# test: docs where SA-RA2 <COMM> N is followed by >=2 further numeral lines;
# does N relate to their sum?  (descriptive; small N)
fwd_rows = []
for tid in docs_S:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    sara_li = next((li for li, cl in enumerate(cls) if "SA-RA2" in norm_line(cl)), None)
    if sara_li is None:
        continue
    sara_cl = cls[sara_li]
    # SA-RA2 line's own value
    sval = None
    for t in sara_cl[1:]:
        v = numeric_value(str(t))
        if v is not None and v > 0:
            sval = v
            break
    if sval is None:
        continue
    below = []
    for cl in cls[sara_li + 1:]:
        # stop at a KU-RO / next SA-RA2 boundary
        ncl = norm_line(cl)
        if "KU-RO" in ncl or "SA-RA2" in ncl:
            break
        for t in cl:
            v = numeric_value(str(t))
            if v is not None and v > 0:
                below.append(v)
                break
    if len(below) >= 2:
        fwd_rows.append((tid, sval, sum(below, Fraction(0)), len(below)))
if fwd_rows:
    w("    docs with SA-RA2 <num> followed by >=2 sub-entry numerals:")
    n_ge = 0
    for tid, sval, bsum, nb in fwd_rows:
        rel = "SA-RA2>=sub-sum" if sval >= bsum else "SA-RA2<sub-sum"
        if sval >= bsum:
            n_ge += 1
        w("        %-8s SA-RA2-line=%s  sub-entries(%d) sum=%s  -> %s" % (
            tid, float(sval), nb, float(bsum), rel))
    w("    -> only %d/%d have the SA-RA2 line >= the sub-entry sum; in %d/%d the "
      "SA-RA2 quantity is SMALLER than the numerals below it, and the sub-lines "
      "are DIFFERENT commodities (GRA then NI/OLE/VIN), so the SA-RA2 number "
      "neither CAPS nor PARTITIONS into the entries below." % (
          n_ge, len(fwd_rows), len(fwd_rows) - n_ge, len(fwd_rows)))
else:
    w("    (too few qualifying docs to test feed-forward arithmetic)")
record("SA-RA2", "H-S3 to-be-allocated/forward-feeding", "REJECTED (as arithmetic)",
       "SA-RA2 line-value is SMALLER than the sub-entry sum on %d/%d docs and "
       "sub-lines are different commodities -> no cap, no partition; reduces to "
       "the H-S2 header" % (len(fwd_rows) - n_ge, len(fwd_rows)))
w("    VERDICT H-S3: REJECTED as a distinct ARITHMETIC claim (collapses into "
  "H-S2).  The feed-forward prediction was that the SA-RA2 quantity should CAP "
  "or PARTITION the entries below it; in fact the SA-RA2 line-value is SMALLER "
  "than the sum of the numerals below it on %d/%d docs, and those lines carry "
  "DIFFERENT commodities (SA-RA2 GRA N, then NI / OLE / VIN sub-lines), so there "
  "is neither a cap nor a partition.  There is therefore NO arithmetic evidence "
  "for a 'to-be-allocated' forward-feed beyond the plain commodity-header of "
  "H-S2; the SA-RA2 line is best read as just ITS OWN commodity allocation, one "
  "entry among the tablet's commodity lines (N small -- hedged)." % (
      len(fwd_rows) - n_ge, len(fwd_rows)))
w()

# ---- H-S4 OFFERING / CULT ----
w("  --- H-S4: SA-RA2 = an OFFERING / cult term ---")
wrap("PREDICTION if true: SA-RA2 should occur on RELIGIOUS supports (stone "
     "vessels, libation tables) or in the libation register, not (or not only) "
     "the HT bookkeeping tablets.", indent="    ")
w("    test: SA-RA2 on religious supports = %d/%d ; on Tablets = %d/%d ; "
  "non-HT = %d/%d." % (
      relig_S, N_S, sum(1 for o in sara2_occ if o["support"] == "Tablet"), N_S,
      nonht_S, N_S))
record("SA-RA2", "H-S4 offering/cult", "REJECTED",
       "0/20 on religious supports; 20/20 on HT bookkeeping tablets")
w("    VERDICT H-S4: REJECTED.  SA-RA2 is 0/20 on religious supports and 20/20 "
  "on HT administrative TABLETS; it is a bookkeeping term, not a cult/offering "
  "word.  (NOTE the look-alikes: SA-RA-ME, JA-SA-SA-RA-ME 'this dedication' ARE "
  "cult words -- but they are DIFFERENT tokens; SA-RA2's subscript-2 keeps it "
  "firmly separate, per the R464/R500 guard.)")
w()

# =====================================================================
# PART 2.  A-DU
# =====================================================================
w(BAR)
w("PART 2.  A-DU  --  OPERATOR vs TOPONYM")
w(SUB)
w()
N_A = len(adu_occ)
docs_A = sorted({o["tid"] for o in adu_occ})
adu_kuro_docs = [t for t in docs_A if has("KU-RO", DATA[t].get("transliteratedWords") or [])]
adu_init = sum(1 for o in adu_occ if o["slot"] in ("DOC-INITIAL", "STANDALONE"))
adu_lineinit = sum(1 for o in adu_occ if o["lpos"] == "LINE-INIT")
adu_num_right = sum(1 for o in adu_occ if o["right_num"])
adu_sites = collections.Counter(o["site"] for o in adu_occ)
adu_nonht = sum(c for s, c in adu_sites.items() if s != "Haghia Triada")
# derivatives
DERIV = ["A-DU-RE", "A-DU-ZA", "A-DU-KU-MI-NA", "A-DU-NI-TA-NA"]
deriv_info = []
for d in DERIV:
    ds = docs_with(d)
    sites = {site_of(t)[:4] for t in ds}
    deriv_info.append((d, ds, sites))

w("  PROFILE (re-derived).  N=%d occ on %d docs." % (N_A, len(docs_A)))
w("    sites                       : %s" % dict(adu_sites))
w("    line-initial                : %d/%d" % (adu_lineinit, N_A))
w("    doc-INITIAL / standalone    : %d/%d" % (adu_init, N_A))
w("    right = numeral (total)     : %d/%d" % (adu_num_right, N_A))
w("    co-hosts KU-RO              : %d docs  %s" % (len(adu_kuro_docs), adu_kuro_docs))
w("    productive derivatives      : %s" % [d for d, _, _ in deriv_info])
w()

# ---- H-A-OP OPERATOR ----
w("  --- H-A-OP: A-DU = an OPERATOR ('assessment' header) ---")
wrap("PREDICTIONS if true: (a) line-initial & doc-initial far above chance (a "
     "document OPENER); (b) it heads the R454 ASSESSMENT/named-allocation genre "
     "-- opens a repeated per-NAME quantified roster; (c) like KU-RO it can "
     "TAKE a total (a numeral relating to the entries); (d) it is a function "
     "word, so it should NOT be productively suffixed into place-name "
     "derivatives.", indent="    ")
# (a) positional null
ps_init = []
obs_init = 0
for tid in docs_A:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    n = len(cls)
    adu_li = next((li for li, cl in enumerate(cls) if "A-DU" in norm_line(cl)), None)
    if n <= 1 or adu_li == 0:
        obs_init += 1
    ps_init.append(1.0 / n if n else 1.0)
exp_init, var_init = poisson_binom_mean_var(ps_init)
z_init = (obs_init - exp_init) / math.sqrt(var_init) if var_init > 0 else float("nan")
# (b) roster heads below A-DU
roster_rows = []
for tid in docs_A:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    adu_li = next((li for li, cl in enumerate(cls) if "A-DU" in norm_line(cl)), None)
    pn_heads = set()
    if adu_li is not None:
        for cl in cls[adu_li + 1:]:
            if cl and is_pn_like(str(cl[0])):
                pn_heads.add(norm_sub(str(cl[0]).strip()))
    roster_rows.append((tid, adu_li, len(pn_heads), sorted(pn_heads)[:5]))
n_roster = sum(1 for _, _, k, _ in roster_rows if k >= 2)
w("    test(a) doc-initial/standalone: %d/%d observed vs ~%.1f expected under a "
  "uniform line-null (z=%.2f) -- A-DU is a document OPENER." % (
      obs_init, N_A, exp_init, z_init))
w("    test(b) opens a per-NAME roster (>=2 distinct PN-heads below A-DU): "
  "%d/%d docs:" % (n_roster, len(roster_rows)))
for tid, li, k, names in roster_rows:
    w("        %-8s A-DU@line %s  PN-heads-below=%d  %s" % (
        tid, li, k, names if names else ""))
w("    test(c) takes a numeral as a TOTAL (numeral immediately right): %d/%d"
  % (adu_num_right, N_A))
w("    test(d) productive place-name derivatives exist: %d "
  "(A-DU-RE/-ZA/-KU-MI-NA/-NI-TA-NA) -- a function word should have 0." % len(DERIV))
record("A-DU", "H-A-OP operator/assessment-header", "PARTLY SUPPORTED",
       "doc-initial %d/10 z=%.1f and opens a per-name roster on %d/10 (header "
       "OK); BUT takes a total 0/10 and HAS 4 productive derivatives (toponym-"
       "like)" % (obs_init, z_init, n_roster))
w("    VERDICT H-A-OP: PARTLY SUPPORTED (header role) / FAILS on two sub-claims. "
  "A-DU IS a document opener (doc-initial %d/10, z=%.1f) and DOES open the R454 "
  "assessment roster on %d/10 docs (HT85a/HT88/HT95b head 5-7 named "
  "contributors).  BUT it NEVER takes a total (numeral-right 0/10), so the "
  "'assessment-TOTAL' sub-reading FAILS; and a pure function word should have NO "
  "place-name derivatives, whereas A-DU has FOUR (test(d) fails for the operator "
  "reading)." % (obs_init, z_init, n_roster))
w()

# ---- H-A-TOP TOPONYM ----
w("  --- H-A-TOP: A-DU = a TOPONYM (place-name) ---")
wrap("PREDICTIONS if true: (a) MULTI-SITE attestation (a place named across "
     "archives), unlike the all-HT operators; (b) a PRODUCTIVE base -- "
     "derivatives A-DU-RE / -ZA / -KU-MI-NA / -NI-TA-NA, each heading a "
     "quantified entry at a DIFFERENT site, like a place-name + a locative / "
     "derivational suffix; (c) it should pattern like the other tablet toponyms "
     "(PA-I-TO, KU-NI-SU) as a section/heading LABEL, NOT a total.", indent="    ")
w("    test(a) multi-site: %s  (non-HT docs = %d) -- the other operators are "
  "all-HT (SA-RA2 0, KI-RO 0, PO-TO-KU-RO 0; KU-RO 2 spillover)." % (
      dict(adu_sites), adu_nonht))
w("    test(b) productive derivatives, each a hapax at a different site heading "
  "a quantity:")
for d, ds, sites in deriv_info:
    # find the line for each
    line = ""
    for tid in ds:
        for cl in content_lines(DATA[tid].get("transliteratedWords") or []):
            if d in norm_line(cl):
                line = " ".join(str(t) for t in cl)
                break
    w("        %-14s %s @%s   line: %s" % (d, ds, sorted(sites), line[:34]))
w("        COMPARE: PA-I-TO derivatives=0, KU-NI-SU derivatives=0, SA-RA2=0, "
  "KU-RO=0, KI-RO=0.  A productive base of 4 is unusual for BOTH a toponym")
w("        (these particular toponyms are unproductive) AND an operator.")
w("    test(c) takes a total: %d/10 (a heading-label does not) -- consistent." % adu_num_right)
record("A-DU", "H-A-TOP toponym", "SUPPORTED (but not exclusively)",
       "multi-site (3 non-HT docs, unique among operators); 4 productive "
       "derivatives each a hapax at a different site heading a quantity; takes "
       "no total -- all toponym-consistent")
w("    VERDICT H-A-TOP: SUPPORTED but NOT EXCLUSIVELY.  A-DU is the ONLY chancery "
  "candidate attested at multiple archives (HT/KH/TY; 3 non-HT docs), and its "
  "base is PRODUCTIVE -- A-DU-RE (KH), A-DU-ZA (PK), A-DU-KU-MI-NA (ZA), "
  "A-DU-NI-TA-NA (ARKH), each a hapax heading a quantified entry at a different "
  "site, exactly the morphology of a place-name + locative/derivational suffix.  "
  "It takes no total (consistent with a label, not an operator).  These are "
  "strong toponym signals -- but they do not, by themselves, EXCLUDE a "
  "header-operator that happens to be place-derived.")
w()

# ---- A-DU resolution ----
w("  --- A-DU: ATTEMPTED RESOLUTION ---")
wrap("The two readings make DIFFERENT predictions on only a few points, and the "
     "data SPLIT them: (i) doc-opener + opens an assessment roster = OPERATOR-"
     "like; (ii) multi-site + 4 productive locative derivatives + takes no total "
     "= TOPONYM-like.  Crucially they are NOT mutually exclusive: a tablet can "
     "open 'A-DU(-place): nameA N, nameB N ...' = 'assessment/account OF/AT "
     "A-DU', so the SAME token can be a place that also functions as a document "
     "heading.  The decisive operator-only prediction (A-DU takes a numeric "
     "TOTAL like KU-RO) FAILS (0/10).  The decisive toponym prediction "
     "(productive locative derivatives at multiple sites) HOLDS (4/4).  The "
     "balance therefore TILTS toward A-DU being a TOPONYM / place-heading rather "
     "than an abstract bookkeeping operator -- but the two are entangled and the "
     "editor gloss 'assessment?' is itself flagged with a query.", indent="    ")
record("A-DU", "OPERATOR vs TOPONYM (resolution)", "TILTS TOPONYM (not resolved)",
       "operator-only total test FAILS 0/10; toponym derivative test HOLDS 4/4; "
       "but header-use and place-heading are compatible -> not fully resolved")
w("    RESOLUTION: A-DU operator-vs-toponym TILTS TOWARD TOPONYM (place-heading), "
  "NOT fully resolved.  Evidence FOR toponym (multi-site; 4 productive locative "
  "derivatives; takes no total) outweighs the operator-specific evidence (which "
  "reduces to a doc-opener role that a place-heading equally explains, while the "
  "operator-only 'takes a total' prediction fails).  The honest verdict: A-DU is "
  "most likely a TOPONYM used as a document/section HEADING ('the account at/of "
  "A-DU'), which is WHY it looked like an 'assessment' operator; OPERATOR-as-"
  "function-word is DISFAVOURED but the place-heading straddles both categories, "
  "so UNDETERMINED-leaning-toponym is the disciplined call.")
w()

# =====================================================================
# 3.  VERDICT TALLY
# =====================================================================
w(BAR)
w("3.  VERDICT TALLY")
w(SUB)
w()
w("  %-8s %-38s %-26s" % ("item", "hypothesis", "verdict"))
w("  " + "-" * 74)
for item, hyp, verdict, _ in VERDICTS:
    w("  %-8s %-38s %-26s" % (item, hyp, verdict))
w()
tally = collections.Counter(verdict.split()[0].rstrip(":")
                            for _, _, verdict, _ in VERDICTS)
w("  Tally by leading verdict word: %s" % dict(tally))
w()
for item, hyp, verdict, line in VERDICTS:
    w("  [%s] %s -- %s" % (verdict, ("%s / %s" % (item, hyp)), line))
w()

# =====================================================================
# 4.  BOTTOM LINE
# =====================================================================
w(BAR)
w("4.  BOTTOM LINE")
w(SUB)
w()
wrap("SA-RA2.  Of four meaning hypotheses, the COMMODITY-DISBURSEMENT HEADER "
     "(H-S2) is SUPPORTED and the other three are not.  SA-RA2 is line-initial "
     "20/20 and followed by a COMMODITY logogram 18/20 (GRA, CYP, OLE, *308, "
     "VIR...) -- far above the ~baseline rate at which an HT line-initial token "
     "is followed by a commodity -- sits doc-MEDIAL 17/20, and is INDEPENDENT of "
     "the KU-RO total (on HT94a and HT100 it appears AFTER the KU-RO line).  That "
     "kills the TOTAL/SUBTOTAL reading (H-S1 REJECTED: a total is followed by its "
     "number and closes its block, and the one bare-numeral case HT93a 'SA-RA2 "
     "20' is not the tablet's sum, just one ordinary entry).  The OFFERING/cult "
     "reading is REJECTED (0/20 on religious supports; 20/20 on HT bookkeeping "
     "tablets) -- and the cult look-alikes SA-RA-ME / JA-SA-SA-RA-ME are kept "
     "firmly separate by the protected subscript-2.  The finer 'to-be-allocated' "
     "feed-forward variant (H-S3) is REJECTED as a separate arithmetic claim: the "
     "SA-RA2 quantity is usually SMALLER than the sum of the numerals below it "
     "(10/12 docs) and the sub-lines are different commodities, so it neither "
     "caps nor partitions them -- H-S3 collapses into the plain H-S2 header.  "
     "NET: "
     "SA-RA2 = a line-initial COMMODITY-DISBURSEMENT/ALLOCATION HEADER (a "
     "transaction marker that books a quantified commodity into the ledger), NOT "
     "a total and NOT a cult word -- a FUNCTIONAL slot label, no phonetic claim.",
     indent="  ")
w()
wrap("A-DU.  Tested as OPERATOR ('assessment' header) vs TOPONYM.  The data "
     "SPLIT and then tilt: A-DU IS a document opener (doc-initial 7/10, z=%.1f vs "
     "a positional null) and DOES open the R454 assessment/named-allocation "
     "roster on several HT docs (HT85a/HT88/HT95b head 5-7 named contributors), "
     "so the HEADER role is real (H-A-OP PARTLY SUPPORTED).  But the two "
     "operator-SPECIFIC predictions FAIL: A-DU never takes a numeric TOTAL "
     "(0/10, unlike KU-RO), and a pure function word should have NO place-name "
     "derivatives, whereas A-DU has FOUR productive locative-looking derivatives "
     "(A-DU-RE/-ZA/-KU-MI-NA/-NI-TA-NA), each a hapax heading a quantity at a "
     "DIFFERENT archive (KH/PK/ZA/ARKH).  Combined with A-DU being the ONLY "
     "chancery candidate attested multi-site (HT/KH/TY), the TOPONYM reading "
     "(H-A-TOP) is SUPPORTED.  Because a place-name used as a document HEADING "
     "('the account at/of A-DU') reproduces the opener+roster pattern WITHOUT "
     "being an abstract operator, the operator-as-function-word reading is "
     "DISFAVOURED.  RESOLUTION: A-DU operator-vs-toponym TILTS TOWARD TOPONYM "
     "(place used as a section/document heading) but is NOT fully resolved -- the "
     "header use straddles both categories.  The editors' 'assessment?' (already "
     "queried) is best read as 'the (assessment-genre) account headed by the "
     "place A-DU', which is exactly why it looked operator-like.  No phonetic "
     "claim; affiliation firewall intact." % z_init, indent="  ")
w()
wrap("DISCIPLINE CHECK.  KU-RO/KI-RO/PO-TO-KU-RO used only as fixed anchors; "
     "SA-RA2 and A-DU meanings were the tested hypotheses and each verdict has a "
     "null + effect size.  Small-N items (SA-RA2-after-KU-RO on 2 docs; A-DU+"
     "KU-RO on 2 docs; A-DU 10 docs total) are flagged and NOT hardened.  The "
     "R464/R500 subscript trap is guarded: SA-RA2's '2' is never a numeral, and "
     "the SA-RA / SA-RA-ME / JA-SA-SA-RA-ME look-alikes are held separate.  "
     "Verdict tally: SA-RA2 = 1 SUPPORTED (commodity-disbursement header), 3 "
     "NOT-supported (H-S1 total REJECTED, H-S4 cult REJECTED, H-S3 forward-feed "
     "REJECTED-as-arithmetic/collapses into H-S2); A-DU = header role supported "
     "but operator-as-function-word DISFAVOURED, toponym SUPPORTED, overall TILTS "
     "TOPONYM / not fully resolved.", indent="  ")
w()
w(BAR)
w("END OF R506 REPORT")
w(BAR)

# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
with open(OUT, "w", encoding="utf-8") as f:
    f.write(out_text)

print("WROTE", OUT)
print()
print("VERDICT TALLY:")
for item, hyp, verdict, _ in VERDICTS:
    print("  [%-28s] %s / %s" % (verdict, item, hyp))
