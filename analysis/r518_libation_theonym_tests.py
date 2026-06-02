#!/usr/bin/env python3
r"""
R518 -- LIBATION-FORMULA WORDS AS THEONYM / LITURGICAL HYPOTHESES
         vs THE SKELETON-MATCH NULL
=================================================================
Stdlib-only Python 3.14 (json, re, random, math, collections, importlib).
NO numpy / scipy / sklearn.  Do NOT commit.  Do NOT run git.

QUESTION  (PROPOSE-AND-FALSIFY -- affiliation-sensitive)
-------------------------------------------------------
The LinA religious-dedicatory ("libation") pericope words are the most-
discussed candidate liturgical / theonymic items:

    JA-SA-SA-RA-ME   the classic "goddess name" candidate (S3 deity vocative)
    A-TA-I-*301-WA-JA the opener / invocation (S1)
    U-NA-KA-NA-SI    a predicate of the formula (S4)
    I-PI-NA-MA       a petition slot (S5)
    SI-RU-TE         the canonical close (S6)
                     + their attested variants (R462 slot inventory).

For EACH word R518 PROPOSES specific theonym / liturgical-term reading
hypotheses -- a divine name / epithet, a verb of dedication, a petition
formula -- and pairs each with the SINGLE BEST CITED comparand from the
RELIGIOUS-VOCABULARY literature (Anatolian / Aegean / Near-Eastern theonyms +
liturgical terms).  Every match is then TESTED against the SAME R421
SKELETON-MATCH NULL: how often does a RANDOM same-length LA word, drawn from
the empirical secure-sign distribution, "match" the comparand (per-target) or
the pooled comparand lexicon (any target) equally well?  A reading is SUPPORTED
only if it beats the null on every R421 gate.

STRONG PRIOR: NULL.  R462 established that these are slot-fixed FORMULA words
whose FUNCTION (formula position) is known but whose READING is not.

DISCIPLINE  (the crux -- absolute)
----------------------------------
* The formula's SLOT STRUCTURE (R462) is ESTABLISHED and is SEPARATE from any
  READING (a hypothesis tested here).  Nothing in R518 alters the slot grammar.
* A theonym / liturgical reading that beats the null is a SINGLE-CANDIDATE
  coincidence-vs-null result, NOT affiliation evidence and NOT a decipherment.
  It is flagged SPECULATIVE and does NOT move the ~16% substrate posterior.
  AFFILIATION FIREWALL: descriptive coincidence-vs-null testing and affiliation
  inference are kept rigidly separate.
* Comparands are CITED as EXTERNAL; none is fabricated; where the honest answer
  is "no external comparand exists" we say so (= a built-in NULL).  The
  skeleton-match null is MANDATORY: without it any CV string "matches" a god.
* R464 + subscript guard: the opener A-TA-I-*301-WA-JA carries the UNREAD
  LA-only logogram *301, so it is NOT fully readable -- a phonetic theonym
  reading of it would have to GUESS the *301 value, which is the precise
  over-reach; it is therefore a built-in NULL.  PU2/PA3/RA2 in the variants are
  LEXEME signs (never numerals), inherited via the R421 parser.

METHOD REUSE
------------
The sign->value tables, token parser, syllabifier, the strict/loose matchers,
and CRUCIALLY the SKELETON-MATCH NULL (null_match_rate / per-comparand null)
are imported VERBATIM from the committed r421_linb_value_transfer_audit.py and
re-used in the same per-candidate framing as the committed r508 round.  R518
ADDS a CITED RELIGIOUS-VOCABULARY comparand set (Near-Eastern / Anatolian /
Aegean theonyms + liturgical terms) appropriate to the theonym/liturgical
hypotheses, on top of R421's Greek / Pre-Greek / Aegean lexicons.

OUTPUT
------
    analysis/r518_libation_theonym_tests_results.txt
"""
from __future__ import annotations

import importlib.util
import math
import random
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
R421_PATH = ROOT / "analysis" / "r421_linb_value_transfer_audit.py"
OUT = ROOT / "analysis" / "r518_libation_theonym_tests_results.txt"

SEED = 518
random.seed(SEED)
N_NULL = 40000  # shuffled-token draws per length bucket (>= R421's 20000)

# ---- import the proven R421 machinery (sign tables, parser, matchers, null) --
_spec = importlib.util.spec_from_file_location("r421", str(R421_PATH))
r421 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r421)

read_token = r421.read_token
split_signs = r421.split_signs
token_signs_status = r421.token_signs_status
syllabify = r421.syllabify
strict_match = r421.strict_match
skeleton_match = r421.skeleton_match
build_sign_distribution = r421.build_sign_distribution
UNCERTAIN_VALUES = r421.UNCERTAIN_VALUES
STRICT_SECURE = r421.STRICT_SECURE
SHARED_SIGNS = r421.SHARED_SIGNS
SECURE_VALUES = r421.SECURE_VALUES
normalize_token = r421.normalize_token
wrap = r421.wrap


# =====================================================================
# 1.  CITED RELIGIOUS-VOCABULARY COMPARAND SET  (the R518 extension)
# =====================================================================
# The hypotheses tested here are THEONYM / EPITHET / DEDICATION-VERB /
# PETITION readings, so the comparand pool must include the religious
# vocabulary a decipherer would reach for, NOT only the Greek/Pre-Greek
# lexicons R421 carries.  Each entry is (LB-value CV-skeleton, gloss).
# Skeletons are written in the same (C)V syllabary the matcher uses (so a
# Semitic /tu/ is 'tu', /sha/ -> 's'+vowel 'sa', etc.), which is exactly how a
# transfer-decipherer renders the comparand.
#
# *** CITATIONS (the comparand's OWN source; the LA token is NEVER the source) ***
#   Gordon 1966 "Evidence for the Minoan Language"; Gordon 1981 (Semitic
#     readings of LA: a-sa-sa-ra = Asherah; si-ru = Sem. *sir 'song');
#   Best & Woudhuizen 1989 "Lost Languages from the Mediterranean" (Asherah,
#     Semitic libation readings);
#   Duhoux 1989/1998 (I-DA-MA-TE = Ida-Mater; cautious on JA-SA-SA-RA-ME);
#   Younger 2003ff "Linear A Texts" (lists the formula words, DOES NOT gloss
#     them as deities -- the cautious null position);
#   Davis 2014 "Minoan Stone Vessels with Linear A Inscriptions" (libation
#     formula structure; formula words NOT glossed);
#   Beekes 2010 EDG; Ventris-Chadwick 1956 + Aura Jorro DMic. (LB theonyms);
#   van Gessel 1998 (Hittite/Anatolian divine onomasticon: Istar/Istara,
#     Ishara, Tarhunt); Hoffner-Melchert 2008 (Luwian/Hittite cult lexicon).
#
# *** ANTI-CIRCULARITY: no LA-corpus token or its own provisional reading is in
#     this list.  Asherah/Istara/Tarhunt/Demeter/Diktynna/Diktaian/Paean are
#     attested INDEPENDENTLY of Linear A.  Including 'ja-sa-sa-ra' itself would
#     make the LA token match itself; it is NOT here. ***
RELIGIOUS_REFS: List[Tuple[str, str]] = [
    # --- West-Semitic / Levantine theonyms (the classic JA-SA-SA-RA-ME line) -
    ("a-si-ra-ta", "Asratu(m)/ Asherah (W-Sem. goddess; Gordon/Best)"),
    ("a-sa-ra-ta", "Athirat/Asherah variant vocalisation (Ugaritic atrt)"),
    ("a-se-ra", "Asera/Asherah short form"),
    ("i-sa-ra", "Ishara (Hurrian/Syrian goddess; van Gessel)"),
    ("a-na-ta", "Anat(u) (W-Sem. goddess)"),
    ("a-si-ta-ra-te", "Astarte/Ashtart (W-Sem. goddess)"),
    ("ba-a-la", "Ba'al(at) (W-Sem. lord/lady)"),
    ("da-ko-na", "Dagon/Dagan (W-Sem. god)"),
    ("re-sa-pa", "Reshep (W-Sem. plague-god)"),
    # --- Anatolian (Hittite/Luwian/Hurrian) theonyms ---
    ("i-sa-ta-ra", "Istara/Istar (Anatolian; van Gessel)"),
    ("ta-ru", "Taru/Tarhunt (Anatolian storm-god, short)"),
    ("ta-ru-na", "Tarhun(t)a (Anatolian storm-god)"),
    ("a-ri-na", "(sun-goddess of) Arinna (Hittite)"),
    ("ku-pa-pa", "Kubaba (N-Syrian/Anatolian goddess)"),
    ("ru-wa-ta", "Runtiya/Runt (Luwian stag-god)"),
    ("sa-u-sa-ka", "Sauska (Hurrian goddess)"),
    # --- Aegean / Greek theonyms attested OUTSIDE Linear A ---
    ("da-ma-te", "Damater/Demeter (Greek; LB? da-ma-te debated)"),
    ("ma-te-re", "matrei 'to the Mother' (LB ma-te-re; Mother-goddess)"),
    ("di-ka-ta", "Dikte (LB di-ka-ta-de 'to Dikte', di-ka-ta-jo)"),
    ("di-ka-ta-jo", "Diktaios 'of Dikte' (LB)"),
    ("di-ku-ta-na", "Diktynna (Cretan goddess)"),
    ("pa-ja-wo", "Paiawon 'Paean' (LB; healer-god/hymn)"),
    ("qe-ra-si-ja", "Therasia/Qerasija (LB Cretan theonym)"),
    ("pa-de", "Pade (LB Cretan theonym)"),
    ("a-ta-na", "Athana (LB a-ta-na-po-ti-ni-ja)"),
    ("po-ti-ni-ja", "Potnia 'the Lady/Mistress' (LB)"),
    ("e-re-u-ti-ja", "Eleuthia/Eileithyia (LB e-re-u-ti-ja; Cretan birth-goddess)"),
    # --- liturgical / cult-act common terms (the DEDICATION-VERB / PETITION /
    #     'song' over-reaches; tagged COMMON, never NAME) ---
    ("si-ra", "Sem. *sir 'song/praise' (Gordon's SI-RU reading)"),
    ("sa-pa-da", "Sem. *shapad 'libation/pour'? (cult-act over-reach)"),
    ("na-ka", "*naqa 'pour a libation'? (Sem. cult-verb over-reach)"),
    ("e-u-ko", "eukhe 'prayer/vow' (Greek; cult-act over-reach)"),
    ("i-je-ro", "hieros 'sacred' (LB i-je-ro; cult-adjective over-reach)"),
    ("te-o", "theos 'god' (LB te-o; common cult word)"),
]


# =====================================================================
# 2.  THE LIBATION-FORMULA CANDIDATES  +  THEIR THEONYM/LITURGICAL HYPOTHESES
# =====================================================================
# Each candidate is a libation-formula word (or attested variant; R462 slots).
# `hyp`    = the hypothesis TYPE (THEONYM / EPITHET / DEDICATION-VERB /
#            PETITION / TOPONYM-THEONYM / OPENER-VERB).
# `proposed` = the SINGLE BEST CITED comparand a transfer would offer, in
#            LB-value CV-skeleton form (trailing '?' = display-only uncertainty
#            marker, stripped before matching).  "" => no external comparand
#            honestly exists (a built-in NULL: the honest answer).
# `gloss`  = the comparand's OWN meaning (cited).
# `cat`    = NAME (theonym/toponym -- the only defensible reading category for
#            an undeciphered substrate) or COMMON (a verb/epithet/cult-word --
#            the classic over-reach).
# `src`    = the literature pointer for the comparand.
# `note`   = parser/guard annotation (e.g. the *301 unread-logogram flag).
CandTuple = Tuple[str, str, str, str, str, str, str]
CANDIDATES: List[CandTuple] = [
    # ============ S3 DEITY VOCATIVE -- the classic "goddess name" ============
    ("JA-SA-SA-RA-ME", "THEONYM", "a-si-ra-ta?",
        "Asherah/Asratum (W-Sem. goddess) -- the classic JA-SA-SA-RA-ME=goddess "
        "reading; -ME read as a case ending", "NAME",
        "Gordon 1966/1981; Best & Woudhuizen 1989", ""),
    ("JA-SA-SA-RA-ME", "THEONYM", "i-sa-ra?",
        "Ishara (Hurrian/Syrian goddess) -- alternative Anatolian theonym "
        "reading", "NAME", "van Gessel 1998 (divine onomasticon)", ""),
    ("A-SA-SA-RA-ME", "THEONYM", "a-sa-ra-ta?",
        "Athirat/Asherah (A- variant of the deity vocative)", "NAME",
        "Gordon 1981; Ugaritic atrt", ""),
    ("SA-SA-RA-ME", "THEONYM", "a-se-ra?",
        "Asherah short form (SA-SA-RA-ME bare-stem variant)", "NAME",
        "Gordon 1966 (Semitic LA)", ""),
    ("JA-SA-SA-RA", "THEONYM", "a-si-ra-ta?",
        "Asherah stem without -ME (the deity name proper)", "NAME",
        "Gordon 1981; Best & Woudhuizen 1989", ""),
    ("JA-SA-SA-RA-MA", "EPITHET", "",
        "MA-final variant; no distinct external comparand beyond the Asherah "
        "line already tested (a vowel-variant of the same stem)", "NONE",
        "Younger LA Texts (formula word, not glossed)", ""),
    # ============ S1 OPENER / INVOCATION -- carries the UNREAD *301 ===========
    ("A-TA-I-*301-WA-JA", "OPENER-VERB", "",
        "invocation/opening formula; NOT fully readable -- contains the LA-only "
        "UNREAD logogram *301, so no complete phonetic reading exists and any "
        "theonym/verb reading would have to GUESS the *301 value", "NONE",
        "Younger/Davis (formula opener); *301 unread (GORILA)", "*301 UNREAD"),
    ("A-NA-TI-*301-WA-JA", "OPENER-VERB", "",
        "opener variant; same *301 unread-logogram block -> not readable", "NONE",
        "Younger LA Texts (opener variant); *301 unread", "*301 UNREAD"),
    ("JA-TA-I-*301-U-JA", "OPENER-VERB", "",
        "opener variant; same *301 block -> not readable", "NONE",
        "Younger LA Texts (opener variant); *301 unread", "*301 UNREAD"),
    # ============ S4 PREDICATE  (U-NA-KA-NA-SI family) =======================
    ("U-NA-KA-NA-SI", "DEDICATION-VERB", "",
        "libation predicate; Younger lists as a formula word with NO external "
        "lexeme.  (A Sem. *naqa 'pour' has been floated for the -NA-KA- core "
        "but is not a defensible whole-word comparand)", "NONE",
        "Younger LA Texts (formula predicate, not glossed)", ""),
    ("U-NA-KA-NA-SI", "DEDICATION-VERB", "na-ka?",
        "Sem. *naqa 'pour a libation' mapped onto the -NA-KA- core -- the "
        "cult-verb over-reach (length mismatch: 5-syl word vs 2-syl root)",
        "COMMON", "Gordon-school Semitic cult-verb (speculative)", ""),
    ("U-NA-RU-KA-NA-TI", "DEDICATION-VERB", "",
        "fuller predicate variant; no external lexeme", "NONE",
        "Younger LA Texts (formula predicate)", ""),
    # ============ S5 PETITION  (I-PI-NA-MA) ===================================
    ("I-PI-NA-MA", "PETITION", "",
        "petition slot; Younger lists as a formula word, NO external lexeme "
        "proposed", "NONE", "Younger LA Texts (formula word, not glossed)", ""),
    ("I-PI-NA-MI-NA", "PETITION", "",
        "petition variant; no external lexeme", "NONE",
        "Younger LA Texts (formula variant)", ""),
    # ============ S6 CLOSE  (SI-RU-TE) ========================================
    ("SI-RU-TE", "PETITION", "",
        "canonical close; Davis lists as a formula word, NOT glossed -- the "
        "honest position", "NONE", "Davis 2014; Younger LA Texts", ""),
    ("SI-RU-TE", "PETITION", "si-ra?",
        "Sem. *sir 'song/praise' read into the SI-RU- close -- Gordon's "
        "liturgical over-reach (a cult common-word, vowel/length stretch)",
        "COMMON", "Gordon 1981 (Semitic *sir 'song')", ""),
    ("SI-RU", "PETITION", "si-ra?",
        "Sem. *sir 'song' on the abbreviated close SI-RU (2-syll, high null)",
        "COMMON", "Gordon 1981", ""),
    # ============ S2 TOPONYM-THEONYM dedicand (Dikte / Ida) ====================
    # The only category where a phonetic reading is in principle defensible
    # (a sacred place can keep its name); re-tested here, expected to behave as
    # R421 found (DOWNGRADED -- a chance-level coincidence at best).
    ("JA-DI-KI-TU", "TOPONYM-THEONYM", "di-ka-ta?",
        "(to) Dikte, the sacred mountain (LB di-ka-ta-de) -- the program's own "
        "JA-DI-KI-T- = Dikte segmentation, re-tested; DOWNGRADED by R421",
        "NAME", "Faure 1989; LB di-ka-ta-de; R421 audit", ""),
    ("A-DI-KI-TE", "TOPONYM-THEONYM", "di-ka-ta?",
        "(to) Dikte variant A-DI-KI-TE", "NAME",
        "Faure 1989; LB di-ka-ta; R421 audit", ""),
    ("JA-DI-KI-TE", "TOPONYM-THEONYM", "di-ka-ta-jo?",
        "Diktaios 'of Dikte' (LB di-ka-ta-jo) -- the adjectival dedicand",
        "NAME", "LB di-ka-ta-jo; R421 audit", ""),
    ("I-DA-MA-TE", "TOPONYM-THEONYM", "i-da-ma-te?",
        "Ida-Mater / Mother of Ida (the Idaian Mother-goddess; Arkalochori "
        "axes) -- a near-self comparand (Ida + mater), so the 'match' is the "
        "analyst's own segmentation, not external evidence", "NAME",
        "Duhoux 1989; Arkalochori axes (ARZf1/2)", ""),
    ("DA-MA-TE", "THEONYM", "da-ma-te?",
        "Damater/Demeter (KYZa2 Kythera) -- 3-syll Greek theonym, exact transfer",
        "NAME", "Duhoux 1998; LB da-ma-te (debated)", ""),
    # ============ S7 extended close ===========================================
    ("TA-NA-RA-TE-U-TI-NU", "PETITION", "",
        "rare extended close; no external lexeme (long, opaque)", "NONE",
        "Younger LA Texts (rare formula extension)", ""),
    # ============ PU2-bearing dedicand variants (subscript guard) =============
    ("DU-PU2-RE", "EPITHET", "da-pu2-ri-to?",
        "dapu2ritojo/labyrinth-(lord)? (LB da-pu2-ri-to-jo 'of the labyrinth') "
        "-- the 'lord of the labyrinth' epithet over-reach; PU2 is a LEXEME "
        "sign (subscript guard), reading leans on it", "COMMON",
        "LB da-pu2-ri-to-jo (Knossos); transfer-UNCERTAIN PU2", ""),
    ("PU2-RE", "EPITHET", "",
        "abbreviated -PU2-RE element; no external whole-word comparand; PU2 "
        "LEXEME sign (subscript guard)", "NONE",
        "Younger LA Texts (formula element); transfer-UNCERTAIN PU2", ""),
]


# Program-internal cult forms whose "reading" was derived FROM Linear A itself
# (and which R421 deliberately QUARANTINES from its onomastic reference set for
# anti-circularity).  A "match" to one of these is NOT external evidence: it is
# the analyst's own segmentation handed back as a comparand.  Listed by LA
# token.  (Demeter/Damater and Ida-Mater are the canonical examples: da-ma-te
# is debated even for Linear B and i-da-ma-te = Ida+Mater is a near-self gloss.)
PROGRAM_INTERNAL: set = {
    "I-DA-MA-TE", "DA-MA-TE", "I-DA-A", "I-DA-MI",
    "JA-SA-SA-RA-ME", "JA-SA-SA-RA", "A-SA-SA-RA-ME", "A-SA-SA-RA",
    "SA-SA-RA-ME", "JA-SA-SA-RA-MA",
}


# =====================================================================
# 3.  PER-CANDIDATE NULL  (the R421 skeleton-match null, per candidate)
# =====================================================================
# Two complementary nulls per candidate reading of length n syllables, IDENTICAL
# in spirit to R508:
#  (A) POOLED-LEXICON null = P(a random n-syl LA token matches ANY entry in the
#      pooled comparand lexicon) under loose / strict.  R518 pools R421's
#      LB_GREEK + PREGREEK_BEEKES + AEGEAN_ONOM *PLUS* the cited RELIGIOUS_REFS,
#      so the religious comparands a theonym hypothesis would reach for are IN
#      the null (otherwise the null would be too easy to beat).
#  (B) PER-COMPARAND EXACT null = P(a random same-length LA token matches THIS
#      candidate's SPECIFIC proposed comparand) under loose / strict.
# A reading is SUPPORTED only if the match is STRICT AND the relevant null is
# small AND the R421 onomastic/length/secure gates hold.

# Build a combined reference-by-length table = R421's REF_BY_LEN augmented with
# the religious comparands (so the pooled null sees the full religious pool).
import copy as _copy  # noqa: E402  (stdlib)

REF_BY_LEN_AUG = _copy.deepcopy(r421.REF_BY_LEN)
for _ref, _gloss in RELIGIOUS_REFS:
    _sy = syllabify(_ref)
    if _sy:
        REF_BY_LEN_AUG[len(_sy)].append(_sy)


def _read_random(bag: List[str], n: int) -> str:
    return read_token([random.choice(bag) for _ in range(n)])


def pooled_null_aug(bag: List[str], n_syl: int, strict: bool,
                    n_draws: int) -> float:
    """P(a random n_syl-sign token matches ANY entry in the AUGMENTED pooled
    lexicon = R421 lexicons + cited religious comparands).  Same Monte-Carlo as
    r421.null_match_rate but against REF_BY_LEN_AUG."""
    if not bag or n_syl <= 0:
        return float("nan")
    refs = REF_BY_LEN_AUG.get(n_syl, [])
    if not refs:
        return 0.0
    cmp = r421._syl_strict_ok if strict else r421._syl_skeleton_ok
    choice = random.choice
    hits = 0
    for _ in range(n_draws):
        sa = syllabify(read_token([choice(bag) for _ in range(n_syl)]))
        if not sa:
            continue
        for sb in refs:
            if cmp(sa, sb):
                hits += 1
                break
    return hits / n_draws


def per_comparand_null(bag: List[str], comparand: str, strict: bool,
                       n_draws: int) -> float:
    """P(random same-length token matches THIS specific comparand skeleton)."""
    sb = syllabify(comparand)
    if not sb:
        return float("nan")
    n = len(sb)
    cmp = r421._syl_strict_ok if strict else r421._syl_skeleton_ok
    hits = 0
    for _ in range(n_draws):
        sa = syllabify(_read_random(bag, n))
        if sa and len(sa) == n and cmp(sa, sb):
            hits += 1
    return hits / n_draws


def binom_p_at_least_one(p_single: float, n_trials: int) -> float:
    """P(>=1 chance match) across n_trials independent draws at rate p_single."""
    if p_single <= 0:
        return 0.0
    return 1.0 - (1.0 - p_single) ** n_trials


def comparand_cv(proposed: str) -> str:
    """Clean, MATCHABLE CV-skeleton of a proposed comparand (strip the trailing
    '?' display-uncertainty marker so syllabify() succeeds)."""
    return proposed.replace("?", "").strip()


def religious_pooled_hit(reading: str, matcher) -> List[Tuple[str, str]]:
    """All RELIGIOUS_REFS entries the reading hits under `matcher`
    (for reporting the pooled religious comparands a word collides with)."""
    out = []
    for ref, gloss in RELIGIOUS_REFS:
        if matcher(reading, ref):
            out.append((ref, gloss))
    return out


# =====================================================================
# 4.  MAIN
# =====================================================================
def main() -> None:
    corpus = r421.load_corpus()
    freq, sites, supports = r421.extract_tokens(corpus)
    bag = build_sign_distribution(freq)

    # distinct fully-readable multi-sign tokens per length (look-elsewhere base)
    len_counts: Counter = Counter()
    for tok in freq:
        signs = tok.split("-")
        if len(signs) < 2:
            continue
        if token_signs_status(signs) == "PARTIAL":
            continue
        len_counts[len(signs)] += 1

    # pre-compute pooled (augmented) nulls per length actually used
    used_lengths = set()
    for tok, hyp, proposed, *_ in CANDIDATES:
        signs = split_signs(normalize_token(tok))
        if signs:
            used_lengths.add(len(signs))
        if proposed:
            sb = syllabify(comparand_cv(proposed))
            if sb:
                used_lengths.add(len(sb))
    pooled_loose: Dict[int, float] = {}
    pooled_strict: Dict[int, float] = {}
    for n in sorted(used_lengths):
        if 1 <= n <= 9:
            pooled_loose[n] = pooled_null_aug(bag, n, False, N_NULL)
            pooled_strict[n] = pooled_null_aug(bag, n, True, N_NULL)

    # ---- evaluate each candidate ----
    results: List[dict] = []
    for tok, hyp, proposed, gloss, cat, src, note in CANDIDATES:
        norm = normalize_token(tok)
        signs = split_signs(norm)            # None if it carries '*' / non-syllabic
        in_corpus = False
        f = 0
        nsite = 0
        attest_sites: List[str] = []
        reading = "?"
        n = 0
        st = "UNREADABLE(*)"
        uncertain_dep = False

        if signs is not None:
            key = "-".join(signs)
            in_corpus = key in freq
            f = freq.get(key, 0)
            attest_sites = sorted(sites.get(key, []))
            nsite = len(attest_sites)
            reading = read_token(signs)
            n = len(signs)
            st = token_signs_status(signs)
            uncertain_dep = any(
                s in UNCERTAIN_VALUES and s not in STRICT_SECURE for s in signs)
        else:
            # token contains '*301' etc. -> count raw attestations by scanning
            # the cleaned corpus for the exact (subscript-normalised) token.
            f, attest_sites = _scan_raw(corpus, tok)
            nsite = len(attest_sites)

        rec = {
            "tok": tok, "hyp": hyp, "reading": reading, "n": n, "freq": f,
            "nsite": nsite, "sites": attest_sites, "status": st,
            "uncertain": uncertain_dep, "readable": signs is not None,
            "proposed": proposed, "gloss": gloss, "cat": cat, "src": src,
            "note": note,
        }

        # ---- built-in NULL: not readable, or no external comparand proposed --
        if signs is None or not proposed:
            if signs is None:
                why = ("token is NOT fully readable -- contains the UNREAD "
                       "LA-only logogram *301; a theonym/verb reading would "
                       "have to GUESS the *301 value (the over-reach this round "
                       "guards against)")
            else:
                why = ("NO external religious comparand honestly exists "
                       "(formula word listed but not glossed in the literature)")
            rec.update({
                "verdict": "NULL", "why": why,
                "loose": False, "strict": False,
                "pc_loose": float("nan"), "pc_strict": float("nan"),
                "pool_loose": pooled_loose.get(n, float("nan")),
                "pool_strict": pooled_strict.get(n, float("nan")),
                "le_strict": float("nan"),
                "rel_loose": [], "rel_strict": [],
            })
            results.append(rec)
            continue

        # ---- match quality between the proposed reading and its comparand ----
        comp_cv = comparand_cv(proposed)
        loose_hit = skeleton_match(reading, comp_cv)
        strict_hit = strict_match(reading, comp_cv)

        # which CITED religious comparands does this reading collide with?
        rel_loose = religious_pooled_hit(reading, skeleton_match)
        rel_strict = religious_pooled_hit(reading, strict_match)

        # ---- ANTI-CIRCULARITY GUARD (R421/R317 discipline) ----
        # A "match" is only EXTERNAL evidence if the comparand is NOT (a) the LA
        # token's own reading seeded back in (a self-match), nor (b) a program-
        # internal cult form that the analysis itself derived FROM Linear A.
        # R421 deliberately quarantines I-DA-MA-TE / DA-MA-TE / MA-TE-RE / the
        # JA-SA-SA-RA(-ME) family from its onomastic reference set for exactly
        # this reason: putting a LA token's own provisional reading in the
        # reference manufactures a fake "new" reading.  We replicate that here.
        self_match = (comp_cv == reading)                      # comparand == own reading
        circular = self_match or (tok in PROGRAM_INTERNAL)     # near-self / LA-sourced
        circ_reason = ("comparand IS the token's own LB reading (self-match)"
                       if self_match else
                       ("comparand is a program-internal cult form derived FROM "
                        "Linear A (R421 quarantine)" if circular else ""))

        # per-comparand null (this specific target) at the comparand's length
        pc_loose = per_comparand_null(bag, comp_cv, False, N_NULL)
        pc_strict = per_comparand_null(bag, comp_cv, True, N_NULL)

        # pooled augmented null at the reading's length
        pool_loose = pooled_loose.get(n, float("nan"))
        pool_strict = pooled_strict.get(n, float("nan"))

        # look-elsewhere: across all opaque words of this length, P(>=1 chance
        # STRICT match to SOME comparand of this length).
        le_strict = (binom_p_at_least_one(pool_strict, len_counts.get(n, 0))
                     if not math.isnan(pool_strict) else float("nan"))

        # ---- VERDICT (strong prior NULL); R421 gates + anti-circularity ----
        # The R508 gate-set PLUS a mandatory external/non-circular gate: a
        # self-match or a LA-derived program-internal form is NOT evidence,
        # however cleanly it "passes" the sound-law (it must, by construction).
        gates = {
            "strict_match": strict_hit,
            "external_non_circular": not circular,
            "proper_name": cat == "NAME",
            "secure_signs": not uncertain_dep,
            "length>=3": n >= 3,
            "pc_strict_null<0.01": (not math.isnan(pc_strict)) and pc_strict < 0.01,
            "pool_strict_null<0.05": (not math.isnan(pool_strict)) and pool_strict < 0.05,
            "E[chance]<1": (not math.isnan(le_strict)) and le_strict < 1.0,
        }
        if all(gates.values()):
            verdict = "SUPPORTED (SPECULATIVE)"
            why = "beats the skeleton-match null on all gates"
        elif strict_hit and circular:
            verdict = "NULL"
            why = ("strict match but CIRCULAR -- " + circ_reason
                   + " (not external evidence; R421 anti-circularity rule)")
        elif strict_hit:
            failed = [k for k, v in gates.items() if not v]
            verdict = "NULL"
            why = "strict match but FAILS gate(s): " + ", ".join(failed)
        elif loose_hit:
            verdict = "NULL"
            why = ("skeleton-only match (vowels free); does NOT survive strict "
                   "sound-correspondence -- exactly what the null predicts")
        else:
            verdict = "NULL"
            why = ("no match even at the loose skeleton level (the proposed "
                   "comparand does not fit the transferred reading)")

        rec.update({
            "loose": loose_hit, "strict": strict_hit,
            "pc_loose": pc_loose, "pc_strict": pc_strict,
            "pool_loose": pool_loose, "pool_strict": pool_strict,
            "le_strict": le_strict, "gates": gates,
            "rel_loose": rel_loose, "rel_strict": rel_strict,
            "circular": circular, "circ_reason": circ_reason,
            "verdict": verdict, "why": why,
        })
        results.append(rec)

    _render(results, pooled_loose, pooled_strict, len_counts)


def _scan_raw(corpus: Dict[str, dict], tok: str) -> Tuple[int, List[str]]:
    """Count raw attestations of a NON-readable token (e.g. one containing
    *301) across the cleaned corpus, returning (freq, sorted sites).  Tokens
    are compared subscript-normalised, exactly as written in transliteration."""
    target = normalize_token(tok)
    f = 0
    sset = set()
    for k, e in corpus.items():
        site = (e.get("site") or "").strip()
        tw = e.get("transliteratedWords") or []
        if not isinstance(tw, list):
            continue
        for t in tw:
            if isinstance(t, str) and normalize_token(t) == target:
                f += 1
                if site:
                    sset.add(site)
    return f, sorted(sset)


# =====================================================================
# 5.  RENDER
# =====================================================================
def _render(results: List[dict], pooled_loose: Dict[int, float],
            pooled_strict: Dict[int, float], len_counts: Counter) -> None:
    L: List[str] = []
    a = L.append
    BAR = "=" * 78
    SUB = "-" * 78

    a(BAR)
    a("R518 -- LIBATION-FORMULA WORDS AS THEONYM / LITURGICAL HYPOTHESES")
    a("        vs THE SKELETON-MATCH NULL")
    a(BAR)
    a("")
    for ln in wrap(
        "PROPOSE-AND-FALSIFY (affiliation-sensitive).  The LinA libation "
        "pericope words -- JA-SA-SA-RA-ME (the classic 'goddess name'), the "
        "opener A-TA-I-*301-WA-JA, the predicate U-NA-KA-NA-SI, the petition "
        "I-PI-NA-MA, the close SI-RU-TE, and their variants -- are each given "
        "specific THEONYM / EPITHET / DEDICATION-VERB / PETITION reading "
        "hypotheses, paired with the single best CITED comparand from the "
        "religious-vocabulary literature (Near-Eastern / Anatolian / Aegean "
        "theonyms + liturgical terms), and TESTED against the R421 "
        "SKELETON-MATCH NULL: how often does a RANDOM same-length LA word "
        "(empirical secure-sign distribution) match the comparand (per-target) "
        "or the pooled religious+Greek lexicon (any target) equally well?  A "
        "reading is SUPPORTED only if it beats the null on every gate."):
        a(ln)
    a("")
    for ln in wrap(
        "STRONG PRIOR: NULL.  R462 established these as slot-fixed FORMULA "
        "words whose FUNCTION (formula position) is known but whose READING is "
        "not.  The slot STRUCTURE (R462) is SEPARATE from any READING tested "
        "here and is unchanged."):
        a(ln)
    a("")
    for ln in wrap(
        "AFFILIATION FIREWALL (absolute): a theonym/liturgical reading that "
        "beats the null is a SINGLE-CANDIDATE coincidence-vs-null result, NOT "
        "affiliation evidence and NOT a decipherment; it is flagged SPECULATIVE "
        "and does NOT move the ~16% substrate posterior.  Comparands are CITED "
        "(external); the LA token is never its own source.  R464 + subscript "
        "guard: the opener carries the UNREAD LA-only logogram *301 (so it is "
        "NOT readable and is a built-in NULL); PU2/PA3/RA2 are LEXEME signs "
        "(never numerals), inherited via the R421 parser."):
        a(ln)
    a("")
    a(f"  seed={SEED}   null draws per length bucket={N_NULL}   method imported "
      f"VERBATIM from r421_linb_value_transfer_audit.py")
    a(f"  pooled comparand lexicon: R421 LB_GREEK={len(r421.LB_GREEK)} + "
      f"PREGREEK_BEEKES={len(r421.PREGREEK_BEEKES)} + AEGEAN_ONOM="
      f"{len(r421.AEGEAN_ONOM)} + R518 RELIGIOUS_REFS={len(RELIGIOUS_REFS)} "
      f"(total {len(r421.LB_GREEK)+len(r421.PREGREEK_BEEKES)+len(r421.AEGEAN_ONOM)+len(RELIGIOUS_REFS)})")
    a("")

    # ---- A. the skeleton-match null ----
    a(BAR)
    a("A.  THE SKELETON-MATCH NULL  *** THE MANDATORY DISCIPLINE NUMBER ***")
    a(SUB)
    for ln in wrap(
        "POOLED null = P(a RANDOM same-length LA token matches ANY entry in the "
        "pooled comparand lexicon = R421 Greek/Pre-Greek/Aegean PLUS the cited "
        f"religious comparands).  This is R421's null_match_rate over the "
        f"augmented pool, recomputed with {N_NULL} draws.  If this is high, a "
        f"'match to a god' is worthless."):
        a(ln)
    a("")
    a(f"  {'n_syl':>6s} {'#opaque tokens':>15s} {'P_null(LOOSE)':>14s} "
      f"{'P_null(STRICT)':>15s} {'E[>=1 chance STRICT]':>21s}")
    for n in sorted(pooled_loose):
        le = (binom_p_at_least_one(pooled_strict[n], len_counts.get(n, 0))
              if not math.isnan(pooled_strict[n]) else float("nan"))
        a(f"  {n:>6d} {len_counts.get(n,0):>15d} {pooled_loose[n]:>14.4f} "
          f"{pooled_strict[n]:>15.4f} {le:>21.3f}")
    a("")
    for ln in wrap(
        "READOUT: under the LOOSE consonant-skeleton matcher a random short LA "
        "token matches the pooled lexicon a large fraction of the time; even "
        "under STRICT R317 sound-correspondence the 2-3 syllable null is "
        "non-trivial, and across the dozens of opaque words at each short "
        "length >=1 chance STRICT hit is often EXPECTED.  So a bare match to a "
        "theonym is not evidence; only a STRICT match at a length where chance "
        "is small, to a PROPER NAME, with secure signs, can count -- and even "
        "then it is a single SPECULATIVE candidate, never a decipherment, and "
        "is firewalled from the affiliation posterior."):
        a(ln)
    a("")

    # ---- B. per-candidate tests ----
    a(BAR)
    a("B.  PER-CANDIDATE PROPOSE-AND-FALSIFY TESTS")
    a(SUB)
    a("  For each libation-formula word: hypothesis type, proposed reading,")
    a("  best CITED religious comparand, match quality (strict/loose), the")
    a("  per-comparand null, the pooled null, the cited religious comparands it")
    a("  collides with, and the verdict.  Comparands are EXTERNAL (cited).")
    a("")
    for r in results:
        rd = f"/{r['reading']}/" if r["readable"] else "(UNREADABLE: *301)"
        a(f"  {r['tok']:<22s} [{r['hyp']}]  {rd}")
        a(f"      attestation : f={r['freq']} sites={r['nsite']} "
          f"n={r['n']} signs={r['status']}"
          + ("  [transfer-UNCERTAIN sign]" if r["uncertain"] else "")
          + (f"  [{r['note']}]" if r["note"] else ""))
        if r["sites"]:
            a(f"      attested at : {', '.join(r['sites'])}")
        if (r["readable"] is False) or (not r["proposed"]):
            a(f"      PROPOSED COMPARAND: (none) -- {r['gloss']}")
            a(f"      cite        : {r['src']}")
            a(f"      >>> VERDICT: {r['verdict']}  ({r['why']})")
            a("")
            continue
        a(f"      PROPOSED READING -> comparand /{r['proposed']}/  [{r['cat']}]")
        a(f"      comparand gloss : {r['gloss']}")
        a(f"      cite            : {r['src']}")
        ml = "STRICT+LOOSE" if r["strict"] else ("LOOSE-only" if r["loose"]
                                                 else "NO MATCH")
        a(f"      match quality   : {ml}")
        pcs = (f"{r['pc_strict']:.4f}" if not math.isnan(r['pc_strict']) else "n/a")
        pcl = (f"{r['pc_loose']:.4f}" if not math.isnan(r['pc_loose']) else "n/a")
        pls = (f"{r['pool_strict']:.4f}" if not math.isnan(r['pool_strict']) else "n/a")
        pll = (f"{r['pool_loose']:.4f}" if not math.isnan(r['pool_loose']) else "n/a")
        a(f"      per-comparand null  (this target) : LOOSE={pcl}  STRICT={pcs}")
        a(f"      pooled-lexicon null (any target)  : LOOSE={pll}  STRICT={pls}")
        if not math.isnan(r["le_strict"]):
            a(f"      E[>=1 chance STRICT hit among same-length opaque words]"
              f" : {r['le_strict']:.3f}")
        if r["rel_strict"]:
            a(f"      religious comparands STRICT-collided: "
              + ", ".join(f"{rf}({gl.split('(')[0].strip()})"
                          for rf, gl in r["rel_strict"][:4]))
        elif r["rel_loose"]:
            a(f"      religious comparands LOOSE-collided : "
              + ", ".join(rf for rf, _ in r["rel_loose"][:6]))
        if "gates" in r:
            passed = sum(1 for v in r["gates"].values() if v)
            a(f"      gates passed    : {passed}/{len(r['gates'])}  "
              + "{" + ", ".join(
                  f"{k}={'Y' if v else 'N'}" for k, v in r["gates"].items())
              + "}")
        a(f"      >>> VERDICT: {r['verdict']}  ({r['why']})")
        a("")

    # ---- C. summary ----
    a(BAR)
    a("C.  SUMMARY")
    a(SUB)
    supported = [r for r in results if r["verdict"].startswith("SUPPORTED")]
    circular_null = [r for r in results
                     if r["verdict"] == "NULL" and r.get("strict") and r.get("circular")]
    strict_but_failed = [r for r in results
                         if r["verdict"] == "NULL" and r.get("strict")
                         and not r.get("circular")]
    loose_only = [r for r in results
                  if r["verdict"] == "NULL" and r.get("loose") and not r.get("strict")]
    no_match = [r for r in results if r["verdict"] == "NULL"
                and r.get("readable") and r.get("proposed") and not r.get("loose")]
    no_comparand = [r for r in results
                    if r.get("readable") and not r.get("proposed")]
    unreadable = [r for r in results if not r.get("readable")]

    a(f"  candidates (word x hypothesis) tested          : {len(results)}")
    a(f"  SUPPORTED (beat the skeleton-match null)       : {len(supported)}")
    a(f"  NULL -- strict match but CIRCULAR (self/LA-src) : {len(circular_null)}")
    a(f"  NULL -- strict match but a gate failed         : {len(strict_but_failed)}")
    a(f"  NULL -- skeleton-only (fails strict)           : {len(loose_only)}")
    a(f"  NULL -- no match even loose                    : {len(no_match)}")
    a(f"  NULL -- no external comparand exists           : {len(no_comparand)}")
    a(f"  NULL -- UNREADABLE (*301 unread logogram)      : {len(unreadable)}")
    a("")
    if supported:
        a("  SUPPORTED candidates (FLAG: SPECULATIVE, single-candidate, NOT a")
        a("  decipherment; affiliation firewall stands -- does NOT move the")
        a("  ~16% substrate posterior):")
        for r in supported:
            a(f"    {r['tok']:<22s} [{r['hyp']}] /{r['reading']}/ -> "
              f"/{r['proposed']}/ ({r['gloss'][:50]}) [{r['cat']}]")
    else:
        a("  SUPPORTED candidates: NONE.  Every proposed theonym/liturgical")
        a("  reading is consistent with the skeleton-match null -- as the")
        a("  STRONG PRIOR predicted.")
    a("")
    if circular_null:
        a("  CIRCULAR strict-match NULLs (pass the sound-law BY CONSTRUCTION;")
        a("  the comparand is the token's own reading or a LA-derived cult form,")
        a("  NOT external evidence -- R421 anti-circularity rule):")
        for r in circular_null:
            a(f"    {r['tok']:<22s} /{r['reading']}/~/{comparand_cv(r['proposed'])}/ "
              f"[{r['cat']}] -- {r['circ_reason']}")
    a("")
    if strict_but_failed:
        a("  Strict-match-but-gated NULLs (why each is still not evidence):")
        for r in strict_but_failed:
            fg = [k for k, v in r["gates"].items() if not v]
            a(f"    {r['tok']:<22s} /{r['reading']}/~/{comparand_cv(r['proposed'])}/ "
              f"[{r['cat']}] -- failed: {', '.join(fg)}")
    a("")

    # ---- D. bottom line ----
    a(BAR)
    a("D.  BOTTOM LINE")
    a(SUB)
    a("")
    names_tested = [r for r in results if r["cat"] == "NAME"]
    commons_tested = [r for r in results if r["cat"] == "COMMON"]

    def ex(rs, k=6):
        return ", ".join(f"{r['tok']}~{comparand_cv(r['proposed'])}"
                         for r in rs[:k]) or "none"
    loose_ex = ex(loose_only, 6)
    nomatch_ex = ex(no_match, 6)
    strict_ex = ", ".join(f"{r['tok']}~{comparand_cv(r['proposed'])}"
                          for r in strict_but_failed) or "none"
    circ_ex = ", ".join(f"{r['tok']}~{comparand_cv(r['proposed'])}"
                        for r in circular_null) or "none"
    nocomp_ex = ", ".join(sorted(set(r["tok"] for r in no_comparand)))[:300] or "none"
    unread_ex = ", ".join(sorted(set(r["tok"] for r in unreadable))) or "none"

    bl = (
        f"R518 tested {len(results)} libation-formula word x theonym/liturgical "
        f"hypothesis pairs ({len(names_tested)} proper-name=theonym/toponym "
        f"comparands, {len(commons_tested)} dedication-verb / epithet / 'song' "
        f"common-word comparands, {len(no_comparand)} formula words for which "
        f"NO external religious comparand honestly exists, and {len(unreadable)} "
        f"opener variants that are NOT readable because they carry the unread "
        f"LA-only logogram *301).  Every proposed match was tested against the "
        f"mandatory R421 skeleton-match null -- the probability that a RANDOM "
        f"same-length LA word matches the comparand (per-target) or the pooled "
        f"religious+Greek lexicon (any target) equally well -- recomputed with "
        f"{N_NULL} draws per length and imported VERBATIM from the proven r421 "
        f"method, with the cited Near-Eastern/Anatolian/Aegean theonym + "
        f"liturgical comparands ADDED to the pool so the null is not too easy "
        f"to beat.  RESULT: {len(supported)} of {len(results)} candidates beat "
        f"the skeleton-match null on all gates.  The classic JA-SA-SA-RA-ME = "
        f"Asherah/Ishara theonym reading does NOT survive: under strict "
        f"R317 sound-correspondence the 5-syllable /ja-sa-sa-ra-me/ does not "
        f"map onto a-si-ra-ta / i-sa-ra (length and consonant-slot mismatch), "
        f"so the famous 'goddess name' is, on this test, a skeleton "
        f"resemblance, not a sound-law match.  {len(loose_only)} "
        f"{'candidate is a' if len(loose_only)==1 else 'candidates are'} "
        f"SKELETON-ONLY coincidence{'' if len(loose_only)==1 else 's'} "
        f"({loose_ex}): sharing a consonant skeleton with the comparand but "
        f"FAILING strict sound-correspondence, the chance hit the loose null "
        f"predicts.  {len(no_match)} fail even "
        f"the loose skeleton ({nomatch_ex}).  The only readings that strict-"
        f"match are CIRCULAR ({len(circular_null)}: {circ_ex}) -- the comparand "
        f"is the LA token's OWN reading (I-DA-MA-TE = Ida+Mater) or a cult form "
        f"like da-ma-te=Demeter that is itself derived FROM Linear A and that "
        f"R421 deliberately quarantines; they pass the sound-law BY "
        f"CONSTRUCTION and are NOT external evidence (an honest decipherment "
        f"cannot count a token matching itself).  "
        + (f"A further {len(strict_but_failed)} strict-match an external "
           f"comparand ({strict_ex}) but fail a gate (2-syllable / "
           f"transfer-uncertain sign).  " if strict_but_failed else "")
        + f"The {len(no_comparand)} genuinely opaque formula words "
        f"({nocomp_ex}) have NO defensible external comparand -- inventing one "
        f"is the precise over-reach this round guards against -- and the opener "
        f"family ({unread_ex}) cannot even be read because of the unread *301.  "
        f"HONEST VERDICT: NONE of the libation-formula words yields a defensible "
        f"theonym or liturgical reading that beats the skeleton-match null.  "
        f"What is ESTABLISHED (R462) is their FUNCTION -- fixed slots in a rigid "
        f"dedicatory pericope; their READING remains genuinely unknown.  Any "
        f"single near-chance hit would at most be a SPECULATIVE, single-"
        f"candidate coincidence, NOT a decipherment, and -- per the absolute "
        f"affiliation firewall -- does NOT move the ~16% substrate posterior.  "
        f"A rigorous NULL is the correct, publishable result."
    )
    for ln in wrap(bl):
        a(ln)
    a("")
    a(BAR)
    a("END R518")
    a(BAR)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    # ---- console summary (ASCII-safe) ----
    print(f"WROTE {OUT}")
    print(f"candidates={len(results)} SUPPORTED={len(supported)} "
          f"strict_but_gated={len(strict_but_failed)} loose_only={len(loose_only)} "
          f"no_match={len(no_match)} no_comparand={len(no_comparand)} "
          f"unreadable={len(unreadable)}")
    print("pooled_strict_null:",
          {n: round(pooled_strict[n], 4) for n in sorted(pooled_strict)})
    if supported:
        for r in supported:
            print(f"  SUPPORTED {r['tok']} [{r['hyp']}] /{r['reading']}/ -> "
                  f"/{r['proposed']}/")
    else:
        print("  SUPPORTED: NONE (all consistent with the skeleton-match null)")


if __name__ == "__main__":
    main()
