"""
R453 -- THE *324 SIGN AND THE *324-DI-RA CONSTRUCTION
=====================================================================

R446 surfaced *324-DI-RA (3x) as an opaque recurring lexical type "tightly
bound to KU-RO", and tentatively filed it as a candidate chancery/accounting
term.  R453 deep-dives the *324 SIGN and the *324-DI-RA CONSTRUCTION to
adjudicate that hypothesis.

The central question is FUNCTIONAL POSITION.  An accounting-FUNCTION term
(KU-RO 'total', KI-RO 'deficit', SA-RA2 'share/section', A-DU 'header') sits
in a STRUCTURAL slot of the ledger -- the footer/total line, a section
header, or an opening marker -- and is NOT itself a counted line-item.  A
COMMODITY / RECIPIENT / RUBRIC term sits in the LINE-ITEM body: token +
quantity, one of the enumerated rows that the KU-RO total sums.  R446's
"tightly bound to KU-RO" is ambiguous between (a) functional binding (same
structural machinery as KU-RO) and (b) mere CO-OCCURRENCE (KU-RO totals
nearly every HT tablet, so anything on an HT ledger co-occurs with KU-RO).
R453 disambiguates with a position profile + a neighbour-set comparison
against the chancery reference set.

METHOD
------
1. *324 SIGN PROFILE.  Every attestation of *324 (standalone, in compounds,
   in ligatures).  Apply the R440 count-unit membership test: does *324 EVER
   stand alone next to a numeral (criterion a)?  Is it a syllabogram / a
   logogram?  Position profile.

2. *324-DI-RA CONSTRUCTION.  All attestations -- full inscriptions, sites,
   supports, scribes, the quantities it carries, and its WORD-POSITION in the
   ledger (FIRST=header / LAST=footer-total / MEDIAL=line-item).  KU-RO
   relation: token-adjacency vs same-tablet co-occurrence vs relative
   position (is KU-RO the FOOTER that comes AFTER *324-DI-RA?).

3. CHANCERY-TERM TEST.  Compare *324-DI-RA's position profile and neighbour
   set to the chancery reference set {KU-RO, KI-RO, SA-RA2, A-DU} and to the
   LINE-ITEM neighbours it actually sits with {PA-DE, *306-TU, QE-PU,
   DI-NA-U, TA-I-AROM}.  Jaccard of neighbour-sets decides which cluster it
   belongs to.

4. DI-RA DECOMPOSABILITY.  Does DI-RA stand alone?  Does -DI-RA recur in
   other types (ZU-DI-RA, DI-RA-DI-NA)?  Is *324-DI-RA = *324 + DI-RA?
   Cross-reference the -RA / -RE form family (R388 suffix calibration;
   SI-DA-RE).

5. CROSS-REFERENCE the chancery set (R337/R380) and the R440 count-unit class.

6. TIER verdict for *324-DI-RA's role.  3 attestations is THIN -- the role
   verdict is capped at TIER-2/3 with an explicit thin-data flag.

Stdlib only (json, re, sys, unicodedata, collections).  Python 3.14.
Output: analysis/r453_sign324_dira_results.txt

Sources: R446 (surfacing + "bound to KU-RO" claim), R440 (count-unit class +
numeral guard), R337 (chancery KU-RO/KI-RO/SA-RA2), R380 (A-DU opening
marker), R388 (-RE/-RA suffix calibration), R416 (within-data discipline).
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r453_sign324_dira_results.txt"

INSCR = json.loads(DATA.read_text(encoding="utf-8"))

_buf: List[str] = []


def w(s: str = "") -> None:
    _buf.append(s)


# =====================================================================
# TOKEN / SIGN HELPERS  (R440 conventions, R439-correct numeral guard)
# =====================================================================
SUBSCRIPT_MAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                 "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
DAMAGE = "\U0001076b"   # unassigned Aegean char = corpus damage marker, NOT a numeral
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈"}
FRAC_GLYPHS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")


def norm_sign(s: str) -> str:
    return "".join(SUBSCRIPT_MAP.get(c, c) for c in s)


def clean(rec: dict) -> List[str]:
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = norm_sign(str(t).strip())
        if not s or s in SEP:
            continue
        out.append(s)
    return out


def split_signs(tok: str) -> List[str]:
    return [p.strip("[]()?'\" ") for p in re.split(r"[\-\+]", tok)
            if p.strip("[]()?'\" ")]


def _is_aegean_numeral_char(c: str) -> bool:
    if not (0x10740 <= ord(c) <= 0x1077F):
        return False
    try:
        unicodedata.numeric(c)
        return True
    except (ValueError, TypeError):
        return False


def is_num(s: str) -> bool:
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if LATIN.search(s):
        return False
    if re.match(r"^\d+$", s):
        return True
    if any(_is_aegean_numeral_char(c) for c in s):
        return True
    if any(c in FRAC_GLYPHS for c in s):
        return True
    if "⁄" in s:
        return True
    return False


def site_of(rec: dict) -> str:
    return (rec.get("site") or "").strip()


def support_of(rec: dict) -> str:
    return (rec.get("support") or "").strip()


def scribe_of(rec: dict) -> str:
    return (rec.get("scribe") or "").strip()


# Canonical AB syllabary core (for the syllabogram test).
AB_SYLLABARY = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU", "JO", "JI",
    "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU",
    "QA", "QE", "QI", "QO", "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SO", "SU", "TA", "TE", "TI", "TO", "TU",
    "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO", "ZU",
    "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "NWA", "TWE", "TWO",
    "DWE", "DWO", "RAI", "SU2", "TE2", "AU", "A2", "AI",
}


def is_syllabary_sign(s: str) -> bool:
    return norm_sign(s) in AB_SYLLABARY


# =====================================================================
# REFERENCE SETS
# =====================================================================
CHANCERY_REF = ["KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "A-DU"]
# the line-item entries *324-DI-RA actually sits with on HT9/HT122
LINEITEM_REF = ["PA-DE", "*306-TU", "QE-PU", "DI-NA-U", "TA-I-AROM",
                "SI-DA-RE", "A-RU"]

CHANCERY_GLOSS = {
    "KU-RO": "total (Confirmed)",
    "PO-TO-KU-RO": "grand total (Confirmed)",
    "KI-RO": "deficit/owed (Confirmed)",
    "SA-RA2": "share/section marker (Functional)",
    "A-DU": "transaction/opening header (Functional, R380)",
}


# =====================================================================
# CLEAN STREAMS + WORD STREAMS (non-numeral) per inscription
# =====================================================================
CLEANED: Dict[str, List[str]] = {}
WORDS: Dict[str, List[str]] = {}     # non-numeral tokens, order preserved
WORDSET: Dict[str, set] = {}
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    toks = clean(rec)
    CLEANED[tid] = toks
    ws = [t for t in toks if not is_num(t)]
    WORDS[tid] = ws
    WORDSET[tid] = set(ws)
N_INSCR = len(CLEANED)


# =====================================================================
# 1. THE *324 SIGN PROFILE
# =====================================================================
def sign324_profile() -> dict:
    forms: Counter = Counter()           # exact token forms containing *324
    standalone = 0
    standalone_numadj = 0
    sa_examples: List[Tuple[str, str]] = []
    ligature = 0
    lig_examples: List[Tuple[str, str]] = []
    syllabic_word = 0
    syl_examples: List[Tuple[str, str]] = []
    commodity_host = 0
    inscr_ids: set = set()
    word_pos: Counter = Counter()        # FIRST/MEDIAL/SUFFIX inside its host word
    for tid, toks in CLEANED.items():
        for j, tok in enumerate(toks):
            nsigns = [norm_sign(s) for s in split_signs(tok)]
            if not ("*324" in nsigns or tok == "*324"):
                continue
            inscr_ids.add(tid)
            forms[tok] += 1
            nxt = toks[j + 1] if j + 1 < len(toks) else ""
            if tok == "*324":
                standalone += 1
                if is_num(nxt):
                    standalone_numadj += 1
                    if len(sa_examples) < 6:
                        sa_examples.append((tid, nxt))
            elif "+" in tok:
                ligature += 1
                if len(lig_examples) < 6:
                    lig_examples.append((tid, tok))
            elif "-" in tok:
                parts = split_signs(tok)
                others = [p for p in parts if norm_sign(p) != "*324"]
                if others and all(is_syllabary_sign(p) for p in others):
                    syllabic_word += 1
                    if len(syl_examples) < 8:
                        syl_examples.append((tid, tok))
                    # position of *324 inside its host word
                    idx = [norm_sign(p) for p in parts].index("*324")
                    if idx == 0:
                        word_pos["FIRST"] += 1
                    elif idx == len(parts) - 1:
                        word_pos["SUFFIX"] += 1
                    else:
                        word_pos["MEDIAL"] += 1
                else:
                    commodity_host += 1
    return {
        "forms": forms, "standalone": standalone,
        "standalone_numadj": standalone_numadj, "sa_examples": sa_examples,
        "ligature": ligature, "lig_examples": lig_examples,
        "syllabic_word": syllabic_word, "syl_examples": syl_examples,
        "commodity_host": commodity_host, "n_inscr": len(inscr_ids),
        "word_pos": word_pos,
    }


P324 = sign324_profile()


# =====================================================================
# 2. POSITION PROFILE  (FIRST / MEDIAL / LAST among the word-slots)
# =====================================================================
def position_rows(target: str) -> List[dict]:
    rows = []
    for tid, ws in WORDS.items():
        if target not in ws:
            continue
        n = len(ws)
        kuro_idx = [i for i, t in enumerate(ws) if t == "KU-RO"]
        for wi in [i for i, t in enumerate(ws) if t == target]:
            pos = ("FIRST" if wi == 0 else "LAST" if wi == n - 1 else "MEDIAL")
            rows.append({"id": tid, "wi": wi, "n": n, "pos": pos,
                         "kuro_idx": kuro_idx})
    return rows


def position_summary(target: str) -> Tuple[int, Counter, int]:
    rows = position_rows(target)
    posc = Counter(r["pos"] for r in rows)
    nkuro = sum(1 for r in rows if r["kuro_idx"])
    return len(rows), posc, nkuro


# =====================================================================
# 3. NEIGHBOUR SETS + JACCARD  (chancery-cluster test)
# =====================================================================
def neighbours(target: str) -> Tuple[Counter, int]:
    c: Counter = Counter()
    docs = 0
    for tid, wset in WORDSET.items():
        if target in wset:
            docs += 1
            for ww in wset:
                if ww != target:
                    c[ww] += 1
    return c, docs


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if (a | b) else 0.0


N324_SET = set(neighbours("*324-DI-RA")[0])


# =====================================================================
# 4. DI-RA family
# =====================================================================
def dira_family() -> dict:
    standalone_dira: Counter = Counter()
    dira_compounds: Counter = Counter()
    for tid, toks in CLEANED.items():
        for tok in toks:
            if tok == "DI-RA":
                standalone_dira[tid] += 1
            elif "DI-RA" in tok:
                dira_compounds[tok] += 1
    # contexts of the -DI-RA compounds (other than *324-DI-RA)
    compound_ctx: Dict[str, List[Tuple[str, str, str]]] = defaultdict(list)
    for tid, toks in CLEANED.items():
        for tok in set(toks):
            if "DI-RA" in tok and tok != "*324-DI-RA":
                compound_ctx[tok].append((tid, site_of(INSCR[tid]),
                                          support_of(INSCR[tid])))
    return {"standalone": standalone_dira, "compounds": dira_compounds,
            "compound_ctx": compound_ctx}


DIRA = dira_family()


def ra_re_family() -> Tuple[Counter, Counter]:
    end_ra: Counter = Counter()
    end_re: Counter = Counter()
    for toks in CLEANED.values():
        for tok in toks:
            if "+" in tok:
                continue
            parts = tok.split("-")
            if len(parts) >= 2 and parts[-1] == "RA":
                end_ra[tok] += 1
            if len(parts) >= 2 and parts[-1] == "RE":
                end_re[tok] += 1
    return end_ra, end_re


END_RA, END_RE = ra_re_family()


# =====================================================================
# REPORT
# =====================================================================
bar = "=" * 78
sub = "-" * 78
w(bar)
w("R453 -- THE *324 SIGN AND THE *324-DI-RA CONSTRUCTION")
w(bar)
w("")
w("R446 surfaced *324-DI-RA (3x) as an opaque recurring type 'tightly bound to")
w("KU-RO' and tentatively flagged it as a candidate chancery/accounting term.")
w("R453 adjudicates that hypothesis by profiling the *324 SIGN and the position /")
w("neighbour-distribution of the *324-DI-RA CONSTRUCTION.")
w("")
w("CENTRAL TEST -- functional position.  A chancery FUNCTION term (KU-RO total,")
w("KI-RO deficit, SA-RA2 share, A-DU header) occupies a STRUCTURAL ledger slot")
w("(footer/total, section header, opening) and is NOT itself a counted line-item.")
w("A COMMODITY/RECIPIENT/RUBRIC term sits in the LINE-ITEM body (token+quantity),")
w("a row the KU-RO total sums.  'Tightly bound to KU-RO' is ambiguous between")
w("FUNCTIONAL binding and mere CO-OCCURRENCE (KU-RO totals nearly every HT tablet).")
w("")
w(f"Corpus: {N_INSCR} inscriptions (lineara.xyz).  Numeral guard per R440 (U+1076B")
w("damage marker and subscript-bearing syllabograms are NOT numerals).")
w("Sources: R446, R440, R337, R380, R388, R416.")
w("")


# ---- Section 1 ----
w(bar)
w("1.  THE *324 SIGN -- ATTESTATION PROFILE")
w(bar)
w("")
w("All token forms in which *324 appears as a sign-constituent:")
for f, c in P324["forms"].most_common():
    w(f"    {f:24s} x{c}")
w("")
w(f"  distinct inscriptions containing *324      : {P324['n_inscr']}")
w(f"  STANDALONE '*324' tokens                   : {P324['standalone']}")
w(f"  STANDALONE + adjacent numeral (count-unit) : {P324['standalone_numadj']}"
  f"   {P324['sa_examples'] or ''}")
w(f"  in '+' LIGATURE                            : {P324['ligature']}"
  f"   {P324['lig_examples'] or ''}")
w(f"  in syllabic hyphen-WORD                    : {P324['syllabic_word']}"
  f"   {P324['syl_examples'] or ''}")
w(f"    word-position of *324 inside host word   : {dict(P324['word_pos'])}")
w(f"  in commodity-logogram host                 : {P324['commodity_host']}")
w("")
w("  R440 COUNT-UNIT MEMBERSHIP TEST:")
w("    criterion (a) >=2 standalone+numeral uses : "
  f"{'PASS' if P324['standalone_numadj'] >= 2 else 'FAIL'}"
  f"  ({P324['standalone_numadj']} standalone-numeral uses)")
w("    criterion (b) >=2 word-building uses      : "
  f"{'PASS' if (P324['syllabic_word'] + P324['ligature']) >= 2 else 'FAIL'}"
  f"  ({P324['syllabic_word'] + P324['ligature']} word-building uses)")
w("")
w("  VERDICT on the *324 SIGN:")
if P324["standalone_numadj"] == 0 and P324["ligature"] == 0:
    w("    *324 NEVER stands alone next to a numeral and NEVER ligatures.  It is")
    w("    therefore NOT a count-unit (fails R440 criterion (a) outright) and NOT a")
    w("    commodity logogram in its own right.  In the ENTIRE corpus it occurs in")
    w("    exactly ONE lexeme -- *324-DI-RA -- as the WORD-INITIAL sign.  Functionally")
    w("    it behaves as a SYLLABOGRAM / word-building sign frozen into a single type")
    w("    (its phonetic value is unknown; it is one of the rare *300-series signs")
    w("    that surfaces only inside one hyphen-word).")
else:
    w("    (see counts above)")
w("")


# ---- Section 2 ----
w(bar)
w("2.  THE *324-DI-RA CONSTRUCTION -- FULL ATTESTATIONS")
w(bar)
w("")
attest_ids = [tid for tid, ws in WORDS.items() if "*324-DI-RA" in ws]
w(f"Attestations: {len(attest_ids)}  ({', '.join(attest_ids)})")
w("")
for tid in attest_ids:
    rec = INSCR[tid]
    toks = CLEANED[tid]
    w(f"  [{tid}]  site={site_of(rec)}  support={support_of(rec)}  "
      f"scribe={scribe_of(rec) or '?'}")
    # quantity attached to *324-DI-RA
    qty = []
    for j, t in enumerate(toks):
        if t == "*324-DI-RA":
            jj = j + 1
            while jj < len(toks) and is_num(toks[jj]):
                qty.append(toks[jj]); jj += 1
    w(f"      *324-DI-RA quantity: {qty}")
    w(f"      full tokens: {toks}")
    w("")
w("OBSERVATION: all 3 attestations are HAGHIA TRIADA TABLETS with the canonical")
w("HT ledger shape -- a sequence of (entry, quantity) line-items terminating in a")
w("KU-RO total.  *324-DI-RA carries SMALL commodity-like quantities (2 1/2, 2, 1),")
w("i.e. it is itself a COUNTED ENTRY, not a structural rubric.")
w("")
w("Note HT9a/HT9b are the RECTO/VERSO of one tablet (same scribe, near-identical")
w("entry list), so the 3 'attestations' represent only ~2 independent ledger")
w("CONTEXTS (the HT9 tablet + HT122a).  This further thins the evidence.")
w("")


# ---- Section 3 ----
w(bar)
w("3.  POSITION PROFILE -- IS IT IN THE TOTAL/HEADER SLOT (chancery) OR THE")
w("    LINE-ITEM SLOT (commodity/recipient)?")
w(bar)
w("")
w("Word-slot position among the NON-NUMERAL tokens of each inscription:")
w("  FIRST = opening/header slot ; LAST = footer/total slot ; MEDIAL = line-item.")
w("")
w(f"  {'token':14s} {'n':>3s}  {'FIRST':>5s} {'MEDIAL':>6s} {'LAST':>4s}   "
  f"{'co-occurs w/ KU-RO':>18s}   role-hint")
w("  " + "-" * 74)
ROLE_HINT = {
    "*324-DI-RA": "(test subject)",
    "KU-RO": "TOTAL (chancery)",
    "PO-TO-KU-RO": "GRAND TOTAL (chancery)",
    "KI-RO": "DEFICIT (chancery)",
    "SA-RA2": "SHARE/SECTION (chancery)",
    "A-DU": "OPENING HEADER (chancery, R380)",
    "PA-DE": "line-item (co-entry)",
    "*306-TU": "line-item (co-entry)",
    "QE-PU": "line-item (co-entry)",
    "DI-NA-U": "line-item (co-entry)",
    "TA-I-AROM": "line-item (aromatic)",
}
for tgt in ["*324-DI-RA", "KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "A-DU",
            "PA-DE", "*306-TU", "QE-PU", "DI-NA-U", "TA-I-AROM"]:
    n, posc, nkuro = position_summary(tgt)
    if n == 0:
        continue
    w(f"  {tgt:14s} {n:>3d}  {posc['FIRST']:>5d} {posc['MEDIAL']:>6d} "
      f"{posc['LAST']:>4d}   {f'{nkuro}/{n}':>18s}   {ROLE_HINT.get(tgt, '')}")
w("")
w("Per-attestation detail for *324-DI-RA (KU-RO relative position):")
for r in position_rows("*324-DI-RA"):
    rel = ("KU-RO FOLLOWS (footer)" if r["kuro_idx"] and max(r["kuro_idx"]) > r["wi"]
           else "no/earlier KU-RO")
    w(f"    {r['id']:8s} word {r['wi']+1}/{r['n']} = {r['pos']:6s}  "
      f"KU-RO@word {[i+1 for i in r['kuro_idx']]}  -> {rel}")
w("")
w("READ-OUT:")
w("  - *324-DI-RA is 100% MEDIAL (0 FIRST, 0 LAST).  It is NEVER in the total")
w("    (LAST) slot and NEVER in the opening (FIRST) slot.  In every attestation")
w("    KU-RO comes AFTER it as the footer total.  This is the LINE-ITEM signature.")
w("  - KU-RO itself is heavily LAST (footer) and FIRST (subtotal), KI-RO is mixed")
w("    (deficit lines), SA-RA2 is MEDIAL-but-never-LAST (section marker), A-DU is")
w("    overwhelmingly FIRST (opening header).  The chancery terms occupy STRUCTURAL")
w("    slots; *324-DI-RA does not.")
w("  - *324-DI-RA shares its MEDIAL line-item profile with PA-DE / *306-TU / QE-PU")
w("    / DI-NA-U / TA-I-AROM -- the OTHER counted entries on the very same tablets.")
w("")


# ---- Section 4 ----
w(bar)
w("4.  NEIGHBOUR-SET / CHANCERY-CLUSTER TEST  (Jaccard of co-occurring words)")
w(bar)
w("")
w("Top same-inscription co-occurring word-tokens for each reference term:")
for tgt in ["*324-DI-RA"] + CHANCERY_REF:
    c, docs = neighbours(tgt)
    if docs == 0:
        continue
    top = ", ".join(f"{ww}({n})" for ww, n in c.most_common(10))
    w(f"  {tgt:12s} (in {docs:2d} inscr): {top}")
w("")
w("Jaccard similarity of the *324-DI-RA neighbour-set vs each reference term")
w("(higher = lives with the same words; this is the cluster-membership test):")
w("")
w("  CHANCERY reference set:")
for tgt in CHANCERY_REF:
    ns = set(neighbours(tgt)[0])
    w(f"    vs {tgt:12s} J={jaccard(N324_SET, ns):.3f}")
w("")
w("  LINE-ITEM co-entries (the words it actually sits beside):")
for tgt in LINEITEM_REF:
    ns = set(neighbours(tgt)[0])
    if not ns:
        continue
    w(f"    vs {tgt:12s} J={jaccard(N324_SET, ns):.3f}")
w("")
w("READ-OUT:")
w("  - *324-DI-RA's neighbour-set Jaccard with the CHANCERY terms is LOW")
w("    (KU-RO ~0.14, A-DU ~0.07, KI-RO ~0.04, SA-RA2 ~0.04): it does NOT share")
w("    the chancery words' distributional company.  The chancery set lives with")
w("    commodity logograms across MANY tablets (NI, GRA, VIN, CYP, OLE-ligatures);")
w("    *324-DI-RA does not.")
w("  - With the LINE-ITEM co-entries the Jaccard is HIGH (PA-DE ~0.93, *306-TU")
w("    ~0.73, QE-PU ~0.45, TA-I-AROM/DI-NA-U ~0.34-0.36): *324-DI-RA belongs to")
w("    the SAME small HT9/HT122 ledger family as those line-items, NOT to the")
w("    chancery machinery.")
w("  - The high KU-RO CO-OCCURRENCE (3/3) is therefore an ARTEFACT of KU-RO")
w("    totalling every HT tablet, NOT functional binding.  R446's 'tightly bound")
w("    to KU-RO' is a CO-OCCURRENCE statement, mis-read as a FUNCTIONAL one.")
w("")


# ---- Section 5 ----
w(bar)
w("5.  DI-RA DECOMPOSABILITY + THE -RA / -RE FORM FAMILY")
w(bar)
w("")
w(f"  standalone 'DI-RA' tokens in corpus        : "
  f"{sum(DIRA['standalone'].values())}"
  f"  {dict(DIRA['standalone']) or '(NONE)'}")
w("  other types containing the sequence -DI-RA :")
for f, c in DIRA["compounds"].most_common():
    if f == "*324-DI-RA":
        continue
    ctx = DIRA["compound_ctx"].get(f, [])
    ctxs = "; ".join(f"{tid}[{site}/{sup}]" for tid, site, sup in ctx)
    w(f"    {f:16s} x{c}   {ctxs}")
w("")
w("  DECOMPOSABILITY: DI-RA does NOT occur as a free word anywhere in the corpus,")
w("  so *324-DI-RA cannot be analysed as '*324' + a known free word 'DI-RA'.  The")
w("  sequence -DI-RA DOES recur in ZU-DI-RA (2x, HT roundels) and DI-RA-DI-NA")
w("  (1x, PH tablet) -- but those are unrelated contexts (a roundel commodity")
w("  label and a Phaistos tablet), giving NO shared meaning.  -DI-RA is at most a")
w("  recurring sign-SEQUENCE, not an isolable morpheme with a recoverable sense.")
w("  *324-DI-RA is best treated as a SINGLE opaque lexeme (the *324 sign is its")
w("  unique host).")
w("")
w("  -RA / -RE form family (R388 calibrated -RE as a weak admin-dominant suffix,")
w("  P_final ~49.5%; -RA is not an established suffix).  Tokens ending in -RA:")
ra_top = sorted(END_RA.items(), key=lambda x: -x[1])[:14]
w("    " + ", ".join(f"{f}({c})" for f, c in ra_top))
w("  SI-DA-RE (R388 -RE example) co-occurs with *324-DI-RA on HT122a -- BOTH are")
w("  MEDIAL line-items there, reinforcing the line-item (not chancery) reading.")
w("  *324-DI-RA ends in -RA, not the calibrated -RE, so the suffix literature")
w("  gives no functional handle either.")
w("")


# ---- Section 6 ----
w(bar)
w("6.  CHANCERY-TERM HYPOTHESIS -- VERDICT")
w(bar)
w("")
w("Hypothesis (R446): *324-DI-RA is a fourth accounting-FUNCTION term alongside")
w("KU-RO (total) / KI-RO (deficit) / SA-RA2 (share) -- e.g. 'carried-forward',")
w("'balance', 'assessment'.")
w("")
w("Tests and results:")
w("  (i)  total/footer slot?      NO -- 0/3 LAST, 0/3 FIRST; 100% MEDIAL line-item.")
w("  (ii) carries its OWN quantity like a counted entry?  YES (2 1/2, 2, 1) --")
w("       function terms like A-DU/SA-RA2 head a block; KU-RO sums; none of them")
w("       is a small counted row the way *324-DI-RA is.")
w("  (iii) clusters distributionally with the chancery set?  NO -- Jaccard with")
w("        KU-RO/KI-RO/SA-RA2/A-DU is ~0.04-0.14; with the line-item co-entries")
w("        it is ~0.34-0.93.")
w("  (iv) found across MANY ledgers like a reusable rubric?  NO -- confined to the")
w("       single HT9 tablet (recto+verso) + HT122a; ~2 independent contexts.")
w("")
w(">>> CHANCERY-TERM HYPOTHESIS: REJECTED (not supported).  *324-DI-RA does NOT")
w("    behave like KU-RO/KI-RO/SA-RA2/A-DU.  It is a COUNTED LINE-ITEM ENTRY on")
w("    HT grain/commodity ledgers -- distributionally a COMMODITY or RECIPIENT")
w("    (or a specific rubric for a counted good), NOT an accounting-function word.")
w("    Its co-occurrence with KU-RO is the trivial consequence of KU-RO totalling")
w("    every HT tablet.  R446's 'tightly bound to KU-RO' should be DOWNGRADED from")
w("    a functional claim to a co-occurrence observation.")
w("")


# ---- Section 7 ----
w(bar)
w("7.  TIER VERDICT  (role of *324-DI-RA)")
w(bar)
w("")
w("  *324 SIGN          : non-count-unit, non-ligaturing word-building sign;")
w("                       surfaces ONLY as the initial of *324-DI-RA. [secure,")
w("                       within-data]")
w("")
w("  *324-DI-RA role    : COUNTED LINE-ITEM on HT commodity ledgers -- a")
w("                       COMMODITY / RECIPIENT / counted-good rubric, NOT a")
w("                       chancery-function term.")
w("                       TIER-2/3 (FUNCTIONAL SLOT identified: line-item, not")
w("                       total/header).  CAPPED at Tier-2/3 by THIN DATA: 3 raw")
w("                       attestations across only ~2 independent ledger contexts")
w("                       (HT9 recto+verso + HT122a).  Whether it names a COMMODITY")
w("                       vs a RECIPIENT/PERSON cannot be resolved on 3 tokens.")
w("")
w("  Chancery-4th-term  : REJECTED (Tier-4/falsified for the accounting-function")
w("                       reading).")
w("")
w("  Decomposition      : *324-DI-RA = single opaque lexeme; DI-RA is not a free")
w("                       word; -DI-RA a non-diagnostic recurring sequence.")
w("")


# ---- BOTTOM LINE ----
w(bar)
w("BOTTOM LINE")
w(bar)
w("")
w("The *324 sign is NOT a count-unit (it never stands alone beside a numeral and")
w("never ligatures, failing the R440 criterion) and NOT a commodity logogram; in")
w("the whole corpus it appears in exactly ONE lexeme, *324-DI-RA, as its word-")
w("initial sign, behaving as an opaque syllabogram. The *324-DI-RA CONSTRUCTION")
w("occurs 3x, all on Haghia Triada tablets (HT9a, HT9b -- one tablet's two faces --")
w("and HT122a), always as a MEDIAL counted line-item carrying a small quantity")
w("(2 1/2, 2, 1), with KU-RO appearing AFTER it as the tablet's footer total. The")
w("R446 'tightly bound to KU-RO' reading does NOT survive scrutiny: the binding is")
w("mere CO-OCCURRENCE (KU-RO totals every HT ledger), and on the chancery-cluster")
w("test *324-DI-RA's neighbour-set Jaccard with KU-RO/KI-RO/SA-RA2/A-DU is low")
w("(~0.04-0.14) while with the co-listed line-items PA-DE/*306-TU/QE-PU it is high")
w("(~0.45-0.93). The chancery-term hypothesis (a 4th accounting-function word like")
w("'carried-forward'/'balance') is therefore REJECTED: *324-DI-RA is a COUNTED")
w("LINE-ITEM -- a commodity / recipient / counted-good rubric on HT ledgers, not")
w("an accounting-function term. DI-RA is not a free word and -DI-RA is a non-")
w("diagnostic recurring sequence, so the lexeme is best left as a single opaque")
w("unit. ROLE VERDICT: TIER-2/3 (line-item slot identified, commodity-vs-recipient")
w("unresolved), explicitly CAPPED by thin data -- 3 tokens over ~2 independent")
w("contexts.")
w("")
w(bar)
w("END OF R453 REPORT")
w(bar)


OUT_PATH.write_text("\n".join(_buf) + "\n", encoding="utf-8")

# console headline
print(f"WROTE {OUT_PATH}")
print(f"*324: standalone={P324['standalone']} standalone+num={P324['standalone_numadj']} "
      f"lig={P324['ligature']} sylword={P324['syllabic_word']} forms={dict(P324['forms'])}")
n, posc, nkuro = position_summary("*324-DI-RA")
print(f"*324-DI-RA: n={n} pos={dict(posc)} co-occ-KU-RO={nkuro}/{n}")
print("Jaccard vs chancery: " + ", ".join(
    f"{t}={jaccard(N324_SET, set(neighbours(t)[0])):.3f}" for t in CHANCERY_REF))
print("Jaccard vs line-items: " + ", ".join(
    f"{t}={jaccard(N324_SET, set(neighbours(t)[0])):.3f}"
    for t in ["PA-DE", "*306-TU", "QE-PU", "DI-NA-U", "TA-I-AROM"]))
print(f"DI-RA standalone={sum(DIRA['standalone'].values())}  "
      f"-DI-RA compounds={dict(DIRA['compounds'])}")
print("CHANCERY-TERM HYPOTHESIS: REJECTED  |  ROLE: line-item (TIER-2/3, thin)")
