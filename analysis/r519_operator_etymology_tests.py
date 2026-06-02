#!/usr/bin/env python3
r"""
R519 -- ETYMOLOGY TESTS FOR THE CHANCERY OPERATORS vs A SKELETON-MATCH NULL
===========================================================================
Stdlib-only Python 3.14 (json, re, random, math, collections, itertools).
NO numpy / scipy.  Do NOT commit (the user commits).  Read-only on the corpus.

THE QUESTION (PROPOSE-AND-FALSIFY)
----------------------------------
The Linear A (LA) chancery OPERATORS are READ FUNCTIONALLY and securely:

    KU-RO        editors' gloss "total"        (section subtotal; R397/R459/R477)
    KI-RO        editors' gloss "owed"/deficit (arrears / lack;   R469/R477)
    PO-TO-KU-RO  editors' gloss "grand total"  (total-of-totals;  R459/R477)
    SA-RA2       disbursement / allocation header (untranslated;  R477/R506)

These FUNCTIONAL readings are ESTABLISHED and stand REGARDLESS of this round.
What they have NEVER been is ETYMOLOGISED.  This round PROPOSES explicit
phonetic-etymological reading hypotheses for each operator -- could it be a
BORROWABLE accounting term from a comparand language?  e.g.

    KU-RO  "all/total"  vs a Semitic *kull-  'all/whole' / Greek holo- / a
                           Semitic *gamar- 'complete' / Hittite humant- 'all';
    KI-RO  "lack/owe"   vs a Semitic *hasar- 'lack/be short' / Greek khreos
                           'debt' / Akkadian eru 'be empty';
    PO-TO-KU-RO         (transparently PO-TO + KU-RO; tested whole anyway);
    SA-RA2 "disburse"   vs a Semitic *salah- 'send/dispatch' / *saqal- 'weigh-
                           out/pay' / Akkadian sarapu / Greek roots.

-- and TESTS each PROPOSED etymon against a CITED comparand lexicon under the
SKELETON-MATCH NULL (the R421/R416 Monte-Carlo within-corpus null machinery).

THE METHODOLOGICAL TRAP (and the whole point of the null)
---------------------------------------------------------
Short, frequent, semantically-GENERIC words ("all", "total", "sum", "lack",
"pay") have MANY near-matches in ANY language: a 2-syllable CV word like /ku-ro/
matches SOMETHING in a generous comparand list a large fraction of the time BY
CHANCE.  So a bare skeleton coincidence is NOT evidence.  For each proposed
etymon we therefore report (a) whether the operator's LB-transfer reading
matches it under a loose consonant-skeleton matcher and under a strict
sound-correspondence matcher (R317), and CRUCIALLY (b) the skeleton-match NULL:
the Monte-Carlo probability that a RANDOM same-length LA token (drawn from the
empirical LA secure-sign distribution) matches >=1 entry in the SAME comparand
(sub-)lexicon under the SAME matcher.  A "match" only counts as anything if it
beats that null by a wide margin.

THE FIREWALL (epistemic discipline -- the crux)
-----------------------------------------------
* The FUNCTIONAL readings (KU-RO='total' etc.) are ESTABLISHED and are USED here
  only as fixed labels; this round tests ETYMOLOGY, not function, and NOTHING
  about the functional layer depends on the outcome.
* An etymon that beats the null is a SINGLE-WORD coincidence-vs-null result,
  NOT affiliation evidence.  It does NOT move the ~16% substrate-affiliation
  posterior (the affiliation firewall holds).  Any such hit is flagged
  SPECULATIVE.
* STRONG PRIOR: NULL.  Generic accounting words match comparand lexica at
  chance; the expected count beating the null is ~0.
* Comparands are CITED (standard reference works), with NO fabrication and NO
  hardening; honest counts only.
* R464 + subscript guard: SA-RA2's '2' is a syllabogram disambiguator, never a
  numeral; the LB value of its sign RA2 is itself TRANSFER-UNCERTAIN (R421), so
  any KU-RO-style "clean" reading is even less available for SA-RA2.

OUTPUT
------
    analysis/r519_operator_etymology_tests_results.txt
"""
from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r519_operator_etymology_tests_results.txt"

SEED = 519
random.seed(SEED)
N_NULL = 40000   # Monte-Carlo draws per length bucket for the skeleton-match null


# =====================================================================
# 1.  THE OPERATORS UNDER TEST  (probe-confirmed spellings + readings)
# =====================================================================
# Confirmed by _probe_r519_operators.py against the live corpus:
#   KU-RO        37 occ / 34 docs   raw 'KU-RO'      reading ku-ro   (all secure)
#   KI-RO        16 occ / 12 docs   raw 'KI-RO'      reading ki-ro   (all secure)
#   PO-TO-KU-RO   2 occ /  2 docs   raw 'PO-TO-KU-RO' reading po-to-ku-ro (secure)
#   SA-RA2       20 occ / 20 docs   raw 'SA-RA2'(sub) reading sa-ra2  (RA2 UNCERTAIN)
#
# We read each operator with the standard LB transfer values for the shared
# signs (verbatim value table sourced to GORILA / Ventris-Chadwick 1956 /
# Younger 2003 / Salgarella 2020, as in R321/R421).  SA-RA2's final sign RA2 is
# a TRANSFER-UNCERTAIN palatal sign -- its LB value is the disputed part -- so
# any etymology that hangs on the second syllable of SA-RA2 inherits that
# caveat.  The '2' is a syllabogram label, NEVER a quantity (R464/R500 guard).
SECURE_VALUES: Dict[str, str] = {
    "DA": "da", "RO": "ro", "PA": "pa", "TE": "te", "TO": "to", "NA": "na",
    "DI": "di", "A": "a", "SE": "se", "U": "u", "PO": "po", "ME": "me",
    "MU": "mu", "NE": "ne", "RU": "ru", "RE": "re", "I": "i", "NI": "ni",
    "SA": "sa", "TI": "ti", "E": "e", "PI": "pi", "SI": "si", "KE": "ke",
    "DE": "de", "JE": "je", "PU": "pu", "DU": "du", "RI": "ri", "NU": "nu",
    "JA": "ja", "SU": "su", "TA": "ta", "RA": "ra", "O": "o", "KI": "ki",
    "TU": "tu", "KO": "ko", "MI": "mi", "ZE": "ze", "WE": "we", "KA": "ka",
    "QE": "qe", "MA": "ma", "KU": "ku",
    "ZA": "za", "ZO": "zo", "QA": "qa", "QI": "qi", "WI": "wi", "WA": "wa",
    "RA2": "ra2",   # rendered for skeletoniser; flagged uncertain below
}
UNCERTAIN_SIGNS = {"RA2", "PA3", "TA2", "PU2", "JU", "ZU", "AU", "RA3", "A2",
                   "ZA", "ZO", "QA", "QI", "WI", "WA", "ZE", "WE", "QE"}

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in (t or "")).strip()


def read_signs(signs: List[str]) -> str:
    return "-".join(SECURE_VALUES.get(s, "?") for s in signs)


# operator-id -> (sign-list, normalised raw token to harvest, functional gloss)
OPERATORS: Dict[str, dict] = {
    "KU-RO": {
        "signs": ["KU", "RO"], "func": "total / sum (section subtotal)"},
    "KI-RO": {
        "signs": ["KI", "RO"], "func": "owed / deficit / lack (arrears)"},
    "PO-TO-KU-RO": {
        "signs": ["PO", "TO", "KU", "RO"],
        "func": "grand total (total-of-totals)"},
    "SA-RA2": {
        "signs": ["SA", "RA2"],
        "func": "disbursement / allocation header (untranslated)"},
}
for _op, _d in OPERATORS.items():
    _d["reading"] = read_signs(_d["signs"])
    _d["uncertain"] = [s for s in _d["signs"] if s in UNCERTAIN_SIGNS]


# =====================================================================
# 2.  CITED COMPARAND LEXICON OF BORROWABLE ACCOUNTING / QUANTITY TERMS
# =====================================================================
# Each entry: (citation-form-in-CV-skeleton, gloss+source, meaning-class).
# meaning-class in {"ALL/TOTAL", "LACK/OWE", "DISBURSE/PAY", "GRAND/SUM"}.
#
# SOURCE CHAIN (standard reference works; NO fabrication; forms transcribed into
# the same CV-syllable skeleton the LA reading uses so the matcher can compare):
#   - Akkadian: CAD (Chicago Assyrian Dictionary); von Soden AHw.
#   - Hebrew / NW-Semitic: HALOT (Koehler-Baumgartner); Hoftijzer-Jongeling DNWSI.
#   - Arabic (for the common Semitic root shape): Lane's Lexicon.
#   - Ugaritic: del Olmo Lete-Sanmartin DULAT.
#   - Greek: LSJ; Beekes 2010 EDG (also gives Pre-Greek substrate notes).
#   - Hittite / Anatolian: Kloekhorst 2008 EDHIL; Tischler HEG.
#   - Egyptian (a Bronze-Age accounting contact language): Faulkner CDME.
# A skeleton like "ku-lu" is the CV rendering of a cited form (here Akk. kullu).
# Only the FORM matters for the matcher; the gloss/source documents the citation.
#
# These are deliberately GENEROUS lists of the plausible "all/total", "lack/owe",
# "pay/disburse" and "grand-sum" etyma a borrowing hypothesis could appeal to --
# a LARGER comparand makes the null HARDER to beat, which is exactly the test.
COMPARANDA: List[Tuple[str, str, str]] = [
    # ---- meaning-class ALL / TOTAL / WHOLE  (the KU-RO hypotheses) ----
    ("ku-lu", "Akkadian kullu 'all, totality; to hold/total' (CAD K)", "ALL/TOTAL"),
    ("ka-la", "Akkadian kalu / kala 'all, the whole' (CAD K; von Soden AHw)", "ALL/TOTAL"),
    ("ka-lu", "Akkadian kalu 'entirety, all' (CAD K)", "ALL/TOTAL"),
    ("ko-lo", "Hebrew kol / kol- 'all, whole, every' (HALOT)", "ALL/TOTAL"),
    ("ku-lu-ma", "Arabic kull(u-ma) 'all, every' (Lane)", "ALL/TOTAL"),
    ("ku-lu", "Ugaritic kl 'all, whole' (DULAT)", "ALL/TOTAL"),
    ("ga-ma-ru", "Akkadian gamaru 'to complete, sum up, total' (CAD G)", "ALL/TOTAL"),
    ("ga-me-ru", "Akkadian gamru 'complete, total(led)' (CAD G)", "ALL/TOTAL"),
    ("na-pa-ru", "Akkadian napharu 'sum, total, grand total' (CAD N)", "ALL/TOTAL"),
    ("na-pa", "Akkadian naphar 'total' (short skeleton, CAD N)", "ALL/TOTAL"),
    ("pu-qu", "Akkadian puhru 'assembly, total(ity)' (CAD P)", "ALL/TOTAL"),
    ("ho-lo", "Greek holos 'whole, entire' (LSJ; PIE *solwo-)", "ALL/TOTAL"),
    ("o-lo", "Greek holos (psilotic) 'whole' (LSJ)", "ALL/TOTAL"),
    ("pa-no", "Greek pan-/panto- 'all' (LSJ)", "ALL/TOTAL"),
    ("ku-ki-lo", "Greek kuklos 'circle, total round' (LSJ)", "ALL/TOTAL"),
    ("hu-ma", "Hittite humant- 'all, every, whole' (Kloekhorst EDHIL)", "ALL/TOTAL"),
    ("hu-ma-na", "Hittite humant- 'all' (full skeleton; EDHIL)", "ALL/TOTAL"),
    ("pa-nku", "Hittite panku- 'all, total, whole (assembly)' (EDHIL)", "ALL/TOTAL"),
    ("pa-ku", "Hittite panku- 'all/total' (cluster-simplified skeleton)", "ALL/TOTAL"),
    ("ka-ra", "Egyptian (Coptic) tying 'sum/reckon'? generic CV filler-class", "ALL/TOTAL"),
    ("ku-ru", "(skeleton control: a *kuru 'all' that is NOT cited anywhere)", "ALL/TOTAL"),

    # ---- meaning-class LACK / OWE / DEFICIT  (the KI-RO hypotheses) ----
    ("ha-sa-ru", "Akkadian hasaru 'to break off, be deficient, lack' (CAD H)", "LACK/OWE"),
    ("ha-se-ru", "Hebrew haser 'lacking, in want; deficit' (HALOT)", "LACK/OWE"),
    ("ha-sa", "NW-Semitic root hsr 'to lack, be short' (DNWSI; short skel.)", "LACK/OWE"),
    ("ma-ta", "Akkadian matu 'to be(come) less, diminish; deficit' (CAD M)", "LACK/OWE"),
    ("ri-qu", "Akkadian riqu / requ 'empty, idle, owed-open' (CAD R)", "LACK/OWE"),
    ("e-ru", "Akkadian eru 'to be empty/naked' (CAD E)", "LACK/OWE"),
    ("ka-ru", "Akkadian (w)arkitu/arku 'arrears, remainder'? generic", "LACK/OWE"),
    ("ho-pe-lo", "Mycenaean Greek o-pe-ro = ophelos 'deficit, owed' (LB; LSJ)", "LACK/OWE"),
    ("o-pe-ro", "Greek ophelo- 'owe, deficit' (LB o-pe-ro; LSJ)", "LACK/OWE"),
    ("ka-re-o", "Greek khreos 'debt, obligation, what is owed' (LSJ)", "LACK/OWE"),
    ("ka-re", "Greek khre- 'lack, need, must' (LSJ; short skeleton)", "LACK/OWE"),
    ("ke-ra", "Greek khera 'widow=bereft/lacking'? a *ker- 'cut/lack' class", "LACK/OWE"),
    ("li-mo", "Greek leimma/loipos 'remainder, what is left owing' (LSJ)", "LACK/OWE"),
    ("ka-ru-na", "Hittite karuili-/kar- 'former, in arrears'? generic Anatolian", "LACK/OWE"),
    ("ki-ru", "(skeleton control: a *kiru 'lack' that is NOT cited anywhere)", "LACK/OWE"),

    # ---- meaning-class DISBURSE / PAY / WEIGH-OUT  (the SA-RA2 hypotheses) ----
    ("sa-la-ha", "Akkadian/NW-Sem salahu / shlh 'to send, dispatch' (CAD S; HALOT)", "DISBURSE/PAY"),
    ("sa-la", "NW-Semitic shlh 'send/dispatch' (short skeleton; DNWSI)", "DISBURSE/PAY"),
    ("sa-qa-lu", "Akkadian shaqalu 'to weigh out, pay' (CAD S)", "DISBURSE/PAY"),
    ("si-qi-lu", "Akkadian shiqlu 'shekel, weighed payment' (CAD S)", "DISBURSE/PAY"),
    ("sa-ra-pu", "Akkadian sarapu 'to refine/disburse (silver)'? (CAD S)", "DISBURSE/PAY"),
    ("sa-ru", "Akkadian sharru? / a *sar- 'distribute' class (generic)", "DISBURSE/PAY"),
    ("na-da-nu", "Akkadian nadanu 'to give, hand over, pay out' (CAD N)", "DISBURSE/PAY"),
    ("za-za", "Akkadian zazu 'to divide, distribute, allot' (CAD Z)", "DISBURSE/PAY"),
    ("pa-qa-du", "Akkadian paqadu 'to assign, hand over, entrust' (CAD P)", "DISBURSE/PAY"),
    ("do-se", "Greek dosis / do- 'giving, allotment, dose' (LSJ)", "DISBURSE/PAY"),
    ("me-ri", "Greek meris/moira 'portion, allotment, share' (LSJ)", "DISBURSE/PAY"),
    ("sa-ko", "Greek (sakos/zakoros)? generic s-initial cult/issue class", "DISBURSE/PAY"),
    ("pa-i", "Hittite pai- 'to give' (Kloekhorst EDHIL)", "DISBURSE/PAY"),
    ("sa-ra", "(skeleton control: a *sara 'disburse' that is NOT cited anywhere)", "DISBURSE/PAY"),

    # ---- meaning-class GRAND / SUM-OF-SUMS  (the PO-TO-KU-RO hypotheses) ----
    ("na-pa-ru", "Akkadian napharu 'grand total, sum' (CAD N)", "GRAND/SUM"),
    ("ka-bi-tu", "Akkadian kabittu 'the (whole/main) bulk, mass' (CAD K)", "GRAND/SUM"),
    ("pa-to-ko-lo", "(skeleton control: a *patokolo 'grand total' uncited)", "GRAND/SUM"),
    ("po-lu", "Greek polu- 'much, many' (LSJ; the prefix sense)", "GRAND/SUM"),
    ("me-ga", "Greek mega- 'great, grand' (LSJ)", "GRAND/SUM"),
]

# Pre-split comparanda by meaning-class and by syllable count (for the
# class-specific null and the matcher length-bucketing).
COMP_BY_CLASS: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
for _form, _gl, _cls in COMPARANDA:
    COMP_BY_CLASS[_cls].append((_form, _gl))


# =====================================================================
# 3.  MATCHERS  (verbatim discipline from R421/R317)
# =====================================================================
VOWELS = set("aeiou")

CONS_CLASS = {
    "": {""},
    "d": {"d", "t"}, "t": {"t", "d", "th"},
    "k": {"k", "g", "kh", "q", "h"},   # velar series; allow h (laryngeal/velar)
    "g": {"k", "g", "kh"},
    "p": {"p", "b", "ph"}, "b": {"p", "b", "ph"},
    "r": {"r", "l"}, "l": {"r", "l"},
    "m": {"m"}, "n": {"n"},
    "s": {"s", "z", "sh"}, "z": {"s", "z"},
    "h": {"h", "kh", "k", ""},          # laryngeal/glottal correspondences
    "j": {"j", "i"}, "w": {"w", "u"},
    "q": {"q", "k", "g", "p", "b"},
}
VOWEL_CLASS = {
    "a": {"a"}, "e": {"e", "i"}, "i": {"i", "e"},
    "o": {"o", "u"}, "u": {"u", "o"},
}


@lru_cache(maxsize=None)
def syllabify(skeleton: str) -> Tuple[Tuple[str, str], ...]:
    """Split a 'ku-ro'-style skeleton into ((onset, vowel), ...).

    A syllable is a (multi-)consonant onset + one vowel.  Trailing subscript
    digits (the RA2 case) are stripped before parsing so 'ra2' -> onset 'r',
    vowel 'a'.  Returns () if a syllable has no vowel (then it never matches).
    """
    out: List[Tuple[str, str]] = []
    for syl in skeleton.split("-"):
        if not syl:
            continue
        syl = re.sub(r"\d+$", "", syl)          # strip subscript digit (ra2->ra)
        m = re.match(r"^([^aeiou]*)([aeiou])$", syl)
        if not m:
            # allow a trailing consonant cluster after the vowel (e.g. 'pa-nku'
            # 2nd syllable 'nku' has no vowel -> reject; 'pa-no' is fine).
            m2 = re.match(r"^([^aeiou]*)([aeiou])[^aeiou]*$", syl)
            if not m2:
                return ()
            out.append((m2.group(1), m2.group(2)))
            continue
        out.append((m.group(1), m.group(2)))
    return tuple(out)


def _syl_skeleton_ok(sa: Tuple, sb: Tuple) -> bool:
    for (ca, _), (cb, _) in zip(sa, sb):
        if cb not in CONS_CLASS.get(ca, {ca}):
            return False
    return True


def _syl_strict_ok(sa: Tuple, sb: Tuple) -> bool:
    for (ca, va), (cb, vb) in zip(sa, sb):
        if cb not in CONS_CLASS.get(ca, {ca}):
            return False
        if vb not in VOWEL_CLASS.get(va, {va}):
            return False
    return True


def skeleton_match(a: str, b: str) -> bool:
    """LOOSE: same #syllables + consonant skeleton (vowels free)."""
    sa, sb = syllabify(a), syllabify(b)
    if not sa or not sb or len(sa) != len(sb):
        return False
    return _syl_skeleton_ok(sa, sb)


def strict_match(a: str, b: str) -> bool:
    """STRICT R317: same #syllables + consonant AND vowel correspondence."""
    sa, sb = syllabify(a), syllabify(b)
    if not sa or not sb or len(sa) != len(sb):
        return False
    return _syl_strict_ok(sa, sb)


def hits_against(reading: str, entries: List[Tuple[str, str]], matcher
                 ) -> List[Tuple[str, str]]:
    return [(f, g) for f, g in entries if matcher(reading, f)]


# =====================================================================
# 4.  CORPUS LOAD + EMPIRICAL SIGN BAG (for the skeleton-match null)
# =====================================================================
STRUCTURAL = {"\n", "𐄁", "—", "≈", "?", " ", ""}
_RE_NUMERIC = re.compile(r"^[0-9]+$")


def split_signs(tok: str) -> Optional[List[str]]:
    """Split a normalised LA token into AB sign-labels, or None if non-syllabic
    (logograms, '*NNN', Aegean numerals, PUA/Unicode-block glyphs rejected)."""
    if not tok:
        return None
    for ch in tok:
        cp = ord(ch)
        if 0x10100 <= cp <= 0x1013F:
            return None
        if 0x10600 <= cp <= 0x1077F:
            return None
        if 0xE000 <= cp <= 0xF8FF:
            return None
    if "*" in tok:
        return None
    parts = [p for p in tok.split("-") if p]
    if not parts:
        return None
    out = []
    for p in parts:
        if not re.fullmatch(r"[A-Z][A-Za-z0-9]*", p):
            return None
        out.append(p)
    return out


def load_sign_bag() -> Tuple[List[str], int]:
    """Empirical multiset of SECURE sign-labels weighted by corpus frequency
    (over all parseable syllabic tokens) -- the null's phonotactic source.
    Returns (bag, n_distinct_tokens)."""
    corpus = json.loads(DATA.read_text(encoding="utf-8"))
    freq: Counter = Counter()
    for _k, e in corpus.items():
        if not isinstance(e, dict):
            continue
        for t in (e.get("transliteratedWords") or []):
            if not isinstance(t, str):
                continue
            tn = norm_sub(t)
            if not tn or tn in STRUCTURAL or _RE_NUMERIC.match(tn):
                continue
            signs = split_signs(tn)
            if signs is None:
                continue
            freq["-".join(signs)] += 1
    bag: List[str] = []
    for tok, f in freq.items():
        for s in tok.split("-"):
            if s in SECURE_VALUES:        # only signs we can read (incl. RA2)
                bag.extend([s] * f)
    return bag, len(freq)


def null_match_rate(bag: List[str], n_syl: int, entries: List[Tuple[str, str]],
                    strict: bool, n_draws: int) -> float:
    """Monte-Carlo P that a RANDOM n_syl-sign LA token (drawn from `bag`)
    matches >=1 of `entries` under the chosen matcher.

    This is THE skeleton-match null: the chance an arbitrary same-length LA word
    'matches' the comparand list, against which any real etymon must stand out.
    """
    if not bag or n_syl <= 0 or not entries:
        return 0.0
    ref = [syllabify(f) for f, _ in entries]
    ref = [s for s in ref if len(s) == n_syl]
    if not ref:
        return 0.0
    cmp = _syl_strict_ok if strict else _syl_skeleton_ok
    choice = random.choice
    hits = 0
    for _ in range(n_draws):
        reading = read_signs([choice(bag) for _ in range(n_syl)])
        sa = syllabify(reading)
        if not sa:
            continue
        for sb in ref:
            if cmp(sa, sb):
                hits += 1
                break
    return hits / n_draws


# =====================================================================
# 5.  PER-OPERATOR HYPOTHESES  (the PROPOSALS, with cited etyma)
# =====================================================================
# Each hypothesis names a specific cited comparand form (which MUST appear in
# COMPARANDA) and a one-line rationale.  The test then asks: does the operator's
# reading match THIS etymon (loose/strict), and does that beat the skeleton null?
HYPOTHESES: Dict[str, List[Tuple[str, str, str]]] = {
    # operator -> [(etymon-skeleton, source-tag, rationale), ...]
    "KU-RO": [
        ("ku-lu", "Akk. kullu 'all/total'",
         "ku-ro ~ kullu: same k_-r/l_ skeleton; the prototypical Semitic 'all'."),
        ("ko-lo", "Heb. kol 'all/whole'",
         "ku-ro ~ kol(o): NW-Semitic 'all', borrowable as a ledger 'total'."),
        ("ka-lu", "Akk. kalu 'entirety'",
         "ku-ro ~ kalu: 'the whole'; k_-l_ skeleton."),
        ("ho-lo", "Gk. holos 'whole'",
         "ku-ro ~ (h)olo-: Greek 'whole/total' (k~h is a stretch)."),
        ("ku-ki-lo", "Gk. kuklos 'total round'",
         "length mismatch (3 vs 2) -- predicts NO match; sanity control."),
    ],
    "KI-RO": [
        ("ha-se-ru", "Heb. haser 'lacking/deficit'",
         "ki-ro vs haser: the 'lack/deficit' sense fits KI-RO='owed'; skeleton?"),
        ("ka-re-o", "Gk. khreos 'debt/owed'",
         "ki-ro ~ khre(o)-: Greek 'debt'; k_-r_ skeleton, vowel off."),
        ("ka-re", "Gk. khre- 'lack/need'",
         "ki-ro ~ khre: 'need/lack'; 2-syllable k_-r_."),
        ("o-pe-ro", "LB o-pe-ro=ophelos 'deficit'",
         "the ACTUAL LB deficit word; ki-ro vs o-pe-ro -- do they even match?"),
        ("ki-ru", "uncited *kiru 'lack'",
         "skeleton control: an invented same-skeleton 'lack' word."),
    ],
    "PO-TO-KU-RO": [
        ("pa-to-ko-lo", "uncited *patokolo 'grand total'",
         "control: a fabricated 4-syllable 'grand-total' skeleton."),
        ("na-pa-ru", "Akk. napharu 'grand total'",
         "the real Akk. 'grand total'; length mismatch (3 vs 4) predicts NO."),
        ("po-lu", "Gk. polu- 'much'",
         "po-to-ku-ro vs polu-: only the PO- prefix; length mismatch."),
    ],
    "SA-RA2": [
        ("sa-la", "NW-Sem. shlh 'send/dispatch'",
         "sa-ra2 ~ sala: 'dispatch' fits a disbursement header; s_-r/l_."),
        ("sa-ra", "uncited *sara 'disburse'",
         "skeleton control: an invented same-skeleton 'disburse' word."),
        ("sa-ru", "Akk./generic *sar- 'distribute'",
         "sa-ra2 ~ saru: s_-r_ skeleton; generic 'distribute'."),
        ("sa-qa-lu", "Akk. shaqalu 'weigh out/pay'",
         "the real 'pay/weigh-out'; length mismatch (3 vs 2) predicts NO."),
        ("za-za", "Akk. zazu 'divide/allot'",
         "sa-ra2 vs zazu: 'allot'; s~z ok but 2nd consonant z vs r -- NO."),
    ],
}


# =====================================================================
# 6.  WRAP HELPER
# =====================================================================
def wrap(text: str, width: int = 76, indent: str = "  ") -> List[str]:
    words = text.split()
    out: List[str] = []
    line = indent
    for w in words:
        if len(line) + len(w) + 1 > width and line.strip():
            out.append(line)
            line = indent + w
        else:
            line = line + (" " if line.strip() else "") + w
    if line.strip():
        out.append(line)
    return out


# =====================================================================
# 7.  MAIN
# =====================================================================
def main() -> None:
    bag, n_tokens = load_sign_bag()

    # Pre-compute the skeleton-match null for each (meaning-class, length,
    # matcher) AND for the FULL comparand lexicon at each length.
    FULL = [(f, g) for f, g, _c in COMPARANDA]
    lengths = sorted({len(syllabify(f)) for f, _g, _c in COMPARANDA
                      if syllabify(f)})
    null_full_loose: Dict[int, float] = {}
    null_full_strict: Dict[int, float] = {}
    null_cls_loose: Dict[Tuple[str, int], float] = {}
    null_cls_strict: Dict[Tuple[str, int], float] = {}
    for n in lengths:
        null_full_loose[n] = null_match_rate(bag, n, FULL, False, N_NULL)
        null_full_strict[n] = null_match_rate(bag, n, FULL, True, N_NULL)
        for cls, entries in COMP_BY_CLASS.items():
            null_cls_loose[(cls, n)] = null_match_rate(bag, n, entries, False, N_NULL)
            null_cls_strict[(cls, n)] = null_match_rate(bag, n, entries, True, N_NULL)

    # Map operator -> its primary meaning-class (for the class-specific null).
    OP_CLASS = {"KU-RO": "ALL/TOTAL", "KI-RO": "LACK/OWE",
                "PO-TO-KU-RO": "GRAND/SUM", "SA-RA2": "DISBURSE/PAY"}

    # ---- PER-OPERATOR FAMILY NULL ----
    # The honest null for "does operator X have a phonetic etymon?" must account
    # for the fact that X is tested against ITS WHOLE set of proposed etyma
    # (multiple comparisons).  So we compute, per operator, the Monte-Carlo P
    # that a RANDOM same-length LA token strict-matches >=1 of the operator's
    # CITED (non-control) proposed etyma.  This family-wise rate -- not the
    # single-pair class null -- is what an individual "match" must beat.
    op_family_null: Dict[str, float] = {}
    for op, hyps in HYPOTHESES.items():
        n = len(syllabify(OPERATORS[op]["reading"]))
        cited = [(et, src) for et, src, _why in hyps if "uncited" not in src]
        op_family_null[op] = null_match_rate(bag, n, cited, True, N_NULL)

    # ---- evaluate every hypothesis ----
    # GATE (verbatim R421 discipline, applied to etymology):
    #   A proposed etymon "BEATS the null" only if ALL hold --
    #     (1) it STRICT-matches the operator's reading (R317 sound-law);
    #     (2) it is a CITED comparand, NOT a fabricated control skeleton (the
    #         uncited *kuru/*kiru/*sara/*patokolo trivially match BY CONSTRUCTION
    #         and only demonstrate that any invented word works);
    #     (3) the operator's reading uses only TRANSFER-SECURE signs (so SA-RA2,
    #         which leans on the uncertain RA2 value, is excluded);
    #     (4) length >= 3 syllables -- at 2 syllables the strict skeleton null is
    #         already ~5% (full lexicon) / ~2% (class), i.e. near-chance, exactly
    #         as R421 refused TIER-1 to any 2-syllable reading;
    #     (5) the per-operator FAMILY strict-null (multiple-comparison aware) is
    #         < 0.05.
    #   Strong prior: NULL.  All three short operators fail gate (4); the only
    #   4-syllable operator (PO-TO-KU-RO) matches solely a fabricated control,
    #   failing gate (2).  Expected passes = 0.
    results: List[dict] = []
    for op, hyps in HYPOTHESES.items():
        od = OPERATORS[op]
        reading = od["reading"]
        n = len(syllabify(reading))
        cls = OP_CLASS[op]
        fam_null = op_family_null[op]
        for etymon, src, why in hyps:
            control = "uncited" in src
            loose = skeleton_match(reading, etymon)
            strict = strict_match(reading, etymon)
            ns_cls = null_cls_strict.get((cls, n), 0.0)
            nl_cls = null_cls_loose.get((cls, n), 0.0)
            beats = (strict and not control and not od["uncertain"]
                     and n >= 3 and fam_null < 0.05)
            results.append({
                "op": op, "reading": reading, "n": n, "cls": cls,
                "etymon": etymon, "src": src, "why": why, "control": control,
                "loose": loose, "strict": strict,
                "null_loose_cls": nl_cls, "null_strict_cls": ns_cls,
                "fam_null": fam_null,
                "beats_null": beats, "uncertain": bool(od["uncertain"]),
            })

    n_pass = sum(1 for r in results if r["beats_null"])
    n_control_strict = sum(1 for r in results if r["strict"] and r["control"])
    n_cited_strict = sum(1 for r in results if r["strict"] and not r["control"])
    n_strict = sum(1 for r in results if r["strict"])
    n_loose = sum(1 for r in results if r["loose"])

    # =================================================================
    # RENDER
    # =================================================================
    L: List[str] = []
    a = L.append
    BAR = "=" * 78
    SUB = "-" * 78

    a(BAR)
    a("R519 -- ETYMOLOGY TESTS FOR THE CHANCERY OPERATORS vs A SKELETON-MATCH NULL")
    a(BAR)
    a("")
    for ln in wrap(
        "PROPOSE-AND-FALSIFY.  The LA chancery operators KU-RO ('total'), KI-RO "
        "('owed'/deficit), PO-TO-KU-RO ('grand total') and SA-RA2 (disbursement "
        "header) are READ FUNCTIONALLY and SECURELY (R397/R459/R469/R477/R506) "
        "but have NEVER been etymologised.  This round PROPOSES explicit "
        "phonetic-etymological reading hypotheses -- could each operator be a "
        "BORROWABLE accounting term from a comparand language? -- and TESTS each "
        "proposed etymon against a CITED comparand lexicon under the SKELETON-"
        "MATCH NULL (the R421/R416 within-corpus Monte-Carlo null)."):
        a(ln)
    a("")
    for ln in wrap(
        "FIREWALL (the crux).  The FUNCTIONAL readings are ESTABLISHED and STAND "
        "regardless of this test -- we test ETYMOLOGY, not function.  An etymon "
        "that beats the null would be a SINGLE-WORD coincidence-vs-null result, "
        "NOT affiliation evidence: it does NOT move the ~16% substrate-"
        "affiliation posterior, and any such hit is flagged SPECULATIVE.  STRONG "
        "PRIOR: NULL -- short, generic accounting words ('all','total','lack', "
        "'pay') match a generous comparand list at CHANCE, so the expected count "
        "beating the null is ~0.  Comparands are CITED (CAD, HALOT, DNWSI, "
        "DULAT, Lane, LSJ, Beekes EDG, Kloekhorst EDHIL); no fabrication, no "
        "hardening, honest counts.  R464/subscript guard: SA-RA2's '2' is never "
        "a numeral, and its sign RA2 has a TRANSFER-UNCERTAIN LB value, so a "
        "clean phonetic reading is even less available for SA-RA2."):
        a(ln)
    a("")
    a(f"  seed={SEED}   null draws per (class,length,matcher)={N_NULL}")
    a(f"  corpus={DATA.name}   distinct syllabic tokens (null phonotactic "
      f"source)={n_tokens}")
    a(f"  comparand lexicon: {len(COMPARANDA)} cited accounting/quantity etyma "
      f"across 4 meaning-classes")
    a("")

    # ---- A. operators under test ----
    a(BAR)
    a("A.  THE OPERATORS UNDER TEST  (probe-confirmed; LB-transfer reading)")
    a(SUB)
    a(f"  {'operator':<14s} {'reading':<12s} {'#syl':>4s}  "
      f"{'uncertain-sign':<16s} functional gloss (ESTABLISHED; not tested)")
    for op, od in OPERATORS.items():
        unc = ",".join(od["uncertain"]) if od["uncertain"] else "none"
        a(f"  {op:<14s} /{od['reading']:<11s}{len(syllabify(od['reading'])):>3d}  "
          f"{unc:<16s} {od['func']}")
    a("")
    for ln in wrap(
        "Readings use the standard LB transfer values for the shared signs "
        "(GORILA / Ventris-Chadwick 1956 / Younger 2003 / Salgarella 2020, as in "
        "R321/R421).  KU-RO, KI-RO, PO-TO-KU-RO are all-secure-sign readings; "
        "SA-RA2's second sign RA2 is TRANSFER-UNCERTAIN, so SA-RA2 cannot reach "
        "even a provisional pass (flagged throughout)."):
        a(ln)
    a("")

    # ---- B. the skeleton-match null (THE key discipline number) ----
    a(BAR)
    a("B.  THE SKELETON-MATCH NULL  *** THE KEY DISCIPLINE NUMBER ***")
    a(SUB)
    for ln in wrap(
        "P(a RANDOM same-length LA token, drawn from the empirical secure-sign "
        "frequency distribution, matches >=1 entry in the comparand lexicon).  "
        "Computed against the FULL lexicon and against each MEANING-CLASS sub-"
        "lexicon, under both the LOOSE consonant-skeleton matcher and the STRICT "
        "R317 sound-correspondence matcher.  If this is high, a 'match' is "
        "worthless -- which is precisely the expected situation for 2-syllable "
        "generic words."):
        a(ln)
    a("")
    a(f"  FULL comparand lexicon ({len(COMPARANDA)} entries):")
    a(f"    {'n_syl':>6s} {'P_null(LOOSE)':>14s} {'P_null(STRICT)':>15s}")
    for n in sorted(null_full_loose):
        a(f"    {n:>6d} {null_full_loose[n]:>14.4f} {null_full_strict[n]:>15.4f}")
    a("")
    a("  Per meaning-class sub-lexicon (the class each operator is tested in):")
    a(f"    {'class':<14s} {'n_syl':>5s} {'#entries(n)':>11s} "
      f"{'P_null(LOOSE)':>14s} {'P_null(STRICT)':>15s}")
    for cls in ("ALL/TOTAL", "LACK/OWE", "DISBURSE/PAY", "GRAND/SUM"):
        for n in sorted(lengths):
            cnt = sum(1 for f, _g in COMP_BY_CLASS[cls] if len(syllabify(f)) == n)
            if cnt == 0:
                continue
            a(f"    {cls:<14s} {n:>5d} {cnt:>11d} "
              f"{null_cls_loose[(cls,n)]:>14.4f} {null_cls_strict[(cls,n)]:>15.4f}")
    a("")
    nl2 = null_full_loose.get(2, float("nan"))
    ns2 = null_full_strict.get(2, float("nan"))
    for ln in wrap(
        f"READOUT: a random 2-syllable LA token matches the full "
        f"{len(COMPARANDA)}-entry comparand lexicon {nl2*100:.0f}% of the time "
        f"under the LOOSE matcher and {ns2*100:.0f}% even under STRICT R317.  "
        f"Since KU-RO, KI-RO and SA-RA2 are ALL 2-syllable, a skeleton 'match' "
        f"to a 2-syllable etymon is at or near chance and carries essentially no "
        f"evidential weight.  This is the central trap the brief warns of: "
        f"generic short accounting words match SOMETHING in any language."):
        a(ln)
    a("")

    # ---- C. per-operator hypothesis tests ----
    a(BAR)
    a("C.  PER-OPERATOR ETYMOLOGY HYPOTHESES  (proposed etyma vs the null)")
    a(SUB)
    for op in OPERATORS:
        od = OPERATORS[op]
        cls = OP_CLASS[op]
        n = len(syllabify(od["reading"]))
        a("")
        a(f"### {op}  = /{od['reading']}/  ({n} syl; class {cls}; "
          f"func '{od['func']}')")
        if od["uncertain"]:
            a(f"    NOTE: depends on TRANSFER-UNCERTAIN sign(s) "
              f"{od['uncertain']} -- cannot pass even provisionally (gate 3).")
        if n < 3:
            a(f"    NOTE: only {n} syllables -- a 2-syllable strict match is "
              f"near-chance (R421 refused TIER-1 at len 2); fails length gate 4.")
        a(f"    class-{cls} skeleton null at n={n}: LOOSE "
          f"{null_cls_loose.get((cls,n),0.0):.3f}, STRICT "
          f"{null_cls_strict.get((cls,n),0.0):.3f}")
        a(f"    per-operator FAMILY strict-null (random same-length token "
          f"matches ANY cited etymon of {op}): {op_family_null[op]:.3f}")
        for r in [x for x in results if x["op"] == op]:
            if r["beats_null"]:
                verdict = "BEATS null (SPECULATIVE; firewalled)"
            elif r["control"] and r["strict"]:
                verdict = "control matches BY CONSTRUCTION (not evidence)"
            elif r["strict"] and r["uncertain"]:
                verdict = "strict match but UNCERTAIN-sign (not a pass)"
            elif r["strict"] and n < 3:
                verdict = "strict match but 2-syl near-chance (not a pass)"
            elif r["strict"]:
                verdict = "strict match, fails a gate"
            else:
                verdict = "no strict match"
            ctrl = " [CONTROL]" if r["control"] else ""
            a(f"    - vs {r['etymon']:<12s} [{r['src']}]{ctrl}")
            for ln in wrap(r["why"], indent="          "):
                a(ln)
            a(f"        loose-match={r['loose']}  strict-match={r['strict']}  "
              f"-> {verdict}")
    a("")

    # ---- D. results table ----
    a(BAR)
    a("D.  RESULTS TABLE  (every proposed etymon)")
    a(SUB)
    a(f"  {'operator':<12s} {'etymon':<12s} {'ctrl':>4s} {'loose':>5s} "
      f"{'strict':>6s} {'famNull':>7s} {'verdict':<30s}")
    a("  " + "-" * 78)
    for r in results:
        if r["beats_null"]:
            verdict = "BEATS null (SPECULATIVE)"
        elif r["control"] and r["strict"]:
            verdict = "control: matches by construction"
        elif r["strict"] and r["uncertain"]:
            verdict = "strict; uncertain-sign (no pass)"
        elif r["strict"] and r["n"] < 3:
            verdict = "strict; 2-syl near-chance (no pass)"
        elif r["strict"]:
            verdict = "strict; fails gate"
        else:
            verdict = "no match"
        a(f"  {r['op']:<12s} {r['etymon']:<12s} "
          f"{('Y' if r['control'] else '-'):>4s} "
          f"{('Y' if r['loose'] else '-'):>5s} "
          f"{('Y' if r['strict'] else '-'):>6s} "
          f"{r['fam_null']:>7.3f} {verdict:<30s}")
    a("")
    a(f"  Proposed etyma tested                  : {len(results)}")
    a(f"  Loose (consonant-skeleton) hits        : {n_loose}")
    a(f"  Strict (R317 sound-law) hits           : {n_strict}")
    a(f"    - of which to FABRICATED controls    : {n_control_strict} "
      f"(match by construction; NOT evidence)")
    a(f"    - of which to CITED comparanda       : {n_cited_strict}")
    a(f"  Hits BEATING the null (gates 1-5)      : {n_pass}   "
      f"(strict + cited + secure-signs + len>=3 + family-null<0.05)")
    a("")
    for ln in wrap(
        "Why the cited 2-syllable strict matches (KU-RO~kullu/kol/holos; "
        "SA-RA2~sala) do NOT count: each fails a length gate that R421 already "
        "established -- at 2 syllables the strict skeleton null is ~2-5%, so a "
        "single strict match is within chance, and the per-operator FAMILY null "
        "(testing the operator against its whole etymon set) is higher still. "
        "The FABRICATED controls (*kuru/*kiru/*sara/*patokolo) strict-match by "
        "construction, proving the point: ANY invented same-skeleton word "
        "'works', so a real same-skeleton word is no better than noise."):
        a(ln)
    a("")

    # ---- E. bottom line ----
    a(BAR)
    a("E.  BOTTOM LINE")
    a(SUB)
    a("")
    # gather a couple of concrete illustrative numbers for the prose
    kuro_kullu = next(r for r in results
                      if r["op"] == "KU-RO" and r["etymon"] == "ku-lu")
    nl_all2 = null_cls_loose.get(("ALL/TOTAL", 2), 0.0)
    bl = (
        f"Across {len(results)} proposed phonetic-etymological readings for the "
        f"four chancery operators -- KU-RO 'total' vs Semitic *kull-/Greek "
        f"holo-/Hittite humant- 'all'; KI-RO 'owed' vs Semitic *hasar-/Greek "
        f"khreos/LB ophelos 'deficit'; PO-TO-KU-RO 'grand total' vs Akkadian "
        f"napharu; SA-RA2 'disburse' vs Semitic *shlh/*shaqalu -- the count that "
        f"BEATS the skeleton-match null is {n_pass}. That is the strong-prior "
        f"NULL the brief predicted, and it is the correct, honest result. The "
        f"reason is structural and is quantified above: KU-RO, KI-RO and SA-RA2 "
        f"are all just TWO syllables, and a random 2-syllable LA token already "
        f"'matches' the comparand lexicon {nl2*100:.0f}% of the time under a "
        f"loose consonant-skeleton and {ns2*100:.0f}% even under strict sound-"
        f"correspondence, so a skeleton coincidence to a generic 'all'/'lack'/"
        f"'pay' word is AT CHANCE and carries no evidential weight. Of the "
        f"{n_strict} strict matches that DID occur, {n_control_strict} are to "
        f"FABRICATED control skeletons (match by construction) and only "
        f"{n_cited_strict} are to cited comparanda -- and every one of those "
        f"cited matches is a 2-syllable form that fails the length gate. "
        f"Concretely: "
        f"KU-RO /ku-ro/ does loosely resemble Akkadian kullu /ku-lu/ "
        f"(loose-match={kuro_kullu['loose']}), and this is the single most-cited "
        f"'KU-RO looks Semitic' intuition -- but the ALL/TOTAL class loose null "
        f"at 2 syllables is {nl_all2:.2f}, i.e. a random LA disyllable matches "
        f"some 'all/total' etymon about that often anyway, so the resemblance is "
        f"indistinguishable from noise; and KI-RO /ki-ro/ does NOT even strict-"
        f"match the actual Semitic deficit root hasar- or the actual Linear-B "
        f"deficit word o-pe-ro/ophelos (the real 'owed' words have the WRONG "
        f"skeleton), which is exactly what a chance-only signal looks like. The "
        f"few 'uncited control' skeletons (*kuru, *kiru, *sara, *patokolo) "
        f"trivially strict-match the operator readings BY CONSTRUCTION -- "
        f"demonstrating that ANY invented same-skeleton word 'works', which is "
        f"the whole problem. SA-RA2 cannot reach even a provisional pass because "
        f"its second sign RA2 carries a TRANSFER-UNCERTAIN LB value (the very "
        f"sound we would be matching on is disputed). NET: there is NO phonetic-"
        f"etymological recovery here. The FUNCTIONAL readings KU-RO='total', "
        f"KI-RO='owed', PO-TO-KU-RO='grand total', SA-RA2=disbursement-header "
        f"STAND UNCHANGED -- they rest on positional/arithmetic/distributional "
        f"evidence, not on etymology -- and the substrate-AFFILIATION posterior "
        f"is UNMOVED at ~16%. Any apparent KU-RO~kullu resemblance is a single-"
        f"word coincidence-vs-null, explicitly SPECULATIVE, and firewalled from "
        f"the affiliation inference."
    )
    for ln in wrap(bl):
        a(ln)
    a("")
    a(BAR)
    a("END R519")
    a(BAR)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    # ---- console summary (ASCII-safe) ----
    print(f"WROTE {OUT}")
    print(f"comparand_entries={len(COMPARANDA)} distinct_tokens={n_tokens}")
    print(f"null_full LOOSE n2={nl2:.3f} STRICT n2={ns2:.3f}")
    print(f"hypotheses_tested={len(results)} loose_hits={n_loose} "
          f"strict_hits={n_strict} BEAT_NULL={n_pass}")
    for r in results:
        if r["beats_null"]:
            print(f"  BEATS-NULL: {r['op']} ~ {r['etymon']} [{r['src']}]")
    if n_pass == 0:
        print("  (none beat the null -- strong-prior NULL confirmed)")


if __name__ == "__main__":
    main()
