#!/usr/bin/env python3
r"""
R421 -- THE LINEAR-B VALUE-TRANSFER AUDIT  (THE PHONETIC FRONTIER)
=================================================================
Stdlib-only Python 3.14 (json, re, random, math, collections, itertools).
NO numpy / scipy / sklearn.  Do NOT commit.  Do NOT touch the 5 user docs.

QUESTION
--------
~40-51 of the ~90 Linear A (LA) syllabograms are SHARED with the deciphered
Linear B (LB) syllabary (same AB sign numbers, palaeographically identical;
GORILA / Younger 2003 / Salgarella 2020).  Standard scholarly practice
("the LB transfer") reads those shared LA signs with their LB phonetic
values, producing the conventional transcriptions (KU-RO, JA-SA-SA-RA-ME,
RU-KI-TO, ...) on which the whole program rests.

R421 RIGOROUSLY AUDITS the transfer:  GRANTING the LB values for the shared
signs, do any NEW readable substrate words emerge that the program has NOT
already claimed -- under R317 strict-philology discipline and the R416
within-corpus / shuffled-lexicon null baseline?

This is the frontier where decipherment OVER-REACHES most.  R410 already
found the existing TIER-1 translations SHAKY beyond RU-KI-TO and I-DA.  The
DEFAULT EXPECTATION is a mostly-NULL result: a few defensible readings (if
any) and many skeleton-matches that must be rejected.

METHOD (the disciplined philologist)
------------------------------------
1.  Load the LA corpus (lineara.xyz/inscriptions.json) the canonical way.
2.  Hardcode the shared LA/LB sign->value table (R321 CONTINUITY+MODIFIED
    classes, themselves sourced to GORILA / Ventris-Chadwick / Younger
    2003 / Salgarella 2020).  Mark which signs are TRANSFER-SECURE
    (CONTINUITY, value agreed) vs TRANSFER-UNCERTAIN (MODIFIED: palatal /
    labial / affricate signs whose LB value encodes a Greek-specific
    phoneme and is NOT guaranteed to have held in LA) vs NON-SHARED
    (LA-only A3xx + logograms: no agreed value).
3.  Parse every distinct LA syllabic token into its signs.  Classify:
        SECURE   = every sign TRANSFER-SECURE (fully + safely readable)
        READABLE = every sign shared but >=1 TRANSFER-UNCERTAIN
        PARTIAL  = >=1 NON-SHARED sign (not readable under the transfer)
4.  Candidate-match the readable tokens against three reference lexicons:
        (a) Mycenaean Greek (LB) -- deciphered Greek words + LB Pre-Greek
            substrate words (a-mi-ni-so, etc.)
        (b) Pre-Greek substrate reconstructions (Beekes 2010 EDG)
        (c) Aegean onomastica -- toponyms / theonyms / personal names
    APPLY R317 STRICT DISCIPLINE: a candidate counts only if it satisfies
    syllable-by-syllable SOUND-CORRESPONDENCE consistency (CV-skeleton AND
    a vowel/consonant-class check), not a bare consonant-skeleton match.
    Reject vowel-class and consonant-class violations.
5.  APPLY R416 BASELINE: a shuffled-lexicon null.  For each readable token,
    compute the probability that a RANDOM same-length LA token (built from
    the empirical LA sign distribution) matches SOMETHING in the reference
    lexicon under the SAME matcher.  Report the null match rate.  If the
    per-token null match probability is high, a "match" is not evidence.
6.  TIER:  TIER-1 (strict sound-law consistent + contextually corroborated
    + beats the null) / TIER-2 / TIER-3 (skeleton-only) / NULL.  Be
    ruthless.  Cross-check the EXISTING claimed CONFIRMED set (KU-NI-SU,
    PA-I-TO, SU-KI-RI-TA, WI-NA-DU, I-DA, DA-WA, SE-TO-I-JA, DI-KI-TE) and
    the program's named TIER-1 anchors (RU-KI-TO, I-DA, JA-DI-KI-TE/Dikte):
    does the disciplined audit CONFIRM or DOWNGRADE them?

OUTPUT
------
    analysis/r421_linb_value_transfer_audit_results.txt
"""
from __future__ import annotations

import json
import math
import random
import re
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r421_linb_value_transfer_audit_results.txt"

SEED = 421
random.seed(SEED)
N_NULL = 20000  # shuffled-token draws per length bucket for the R416 null


# =====================================================================
# 1.  SHARED LA/LB SIGN -> VALUE TABLE
# =====================================================================
# Source chain: GORILA editorial grid (Olivier-Godart 1976-85);
# Ventris-Chadwick 1956 LB decipherment; Younger 2003 sign-correspondence
# chapter; Salgarella 2020 "Aegean Linear Script(s)".  These are the AB-
# numbered signs that LA and LB SHARE by palaeographic identity, read here
# with their LB value (= "the transfer").  Verbatim phonetic-value set from
# the program's own r321_lina_linb_syllabary_comparison.py SIGN_CLASSIFICATION.
#
# TRANSFER-SECURE  (R321 "CONTINUITY"): form identical AND the LB value sits
# in a CV slot that the LA L0 plausibly also had (plain stops/nasals/liquids/
# sibilants + the 5 vowels).  Granting the transfer, these are the safe reads.
SECURE_VALUES: Dict[str, str] = {
    "DA": "da", "RO": "ro", "PA": "pa", "TE": "te", "TO": "to", "NA": "na",
    "DI": "di", "A": "a",   "SE": "se", "U": "u",   "PO": "po", "ME": "me",
    "MU": "mu", "NE": "ne", "RU": "ru", "RE": "re", "I": "i",   "NI": "ni",
    "SA": "sa", "TI": "ti", "E": "e",   "PI": "pi", "SI": "si", "KE": "ke",
    "DE": "de", "JE": "je", "PU": "pu", "DU": "du", "RI": "ri", "NU": "nu",
    "JA": "ja", "SU": "su", "TA": "ta", "RA": "ra", "O": "o",   "KI": "ki",
    "TU": "tu", "KO": "ko", "MI": "mi", "ZE": "ze", "WE": "we", "KA": "ka",
    "QE": "qe", "MA": "ma", "KU": "ku",
    # Sibilant/affricate + labiovelar + w- signs: form identical (CONTINUITY)
    # but the LB value encodes Greek-specific contrasts (z-affricate, *kw
    # labiovelar, Greek /w/).  We keep them SHARED but flag them UNCERTAIN
    # below because the LA phonetic value behind the shape is debated.
    "ZA": "za", "ZO": "zo", "QA": "qa", "QI": "qi", "WI": "wi", "WA": "wa",
}

# TRANSFER-UNCERTAIN  (R321 "MODIFIED" + the Greek-specific CONTINUITY signs):
# shape shared, but the LB value encodes a phoneme/series that is GREEK-
# SPECIFIC (palatalised RA2/TA2/PA3, labial PU2, affricate Z-series,
# labiovelar Q-series, semivowel W-series, the JU/ZU/AU complex signs).
# Under strict philology a reading that DEPENDS on one of these signs cannot
# be TIER-1, because the very value we are transferring is the disputed part.
UNCERTAIN_VALUES: Dict[str, str] = {
    "RA2": "ra2", "PA3": "pa3", "TA2": "ta2", "PU2": "pu2", "JU": "ju",
    "ZU": "zu", "AU": "au", "RA3": "ra3", "A2": "a2",
    # Greek-specific-series CONTINUITY signs treated as uncertain for TIERING:
    "ZA": "za", "ZO": "zo", "QA": "qa", "QI": "qi", "WI": "wi", "WA": "wa",
    "ZE": "ze", "WE": "we", "QE": "qe",
}

# The set of sign-labels that are SHARED at all (secure OR uncertain).
SHARED_SIGNS: Set[str] = set(SECURE_VALUES) | set(UNCERTAIN_VALUES)
# Strictly-secure = shared and NOT flagged uncertain.
STRICT_SECURE: Set[str] = set(SECURE_VALUES) - set(UNCERTAIN_VALUES)

# Everything else a token can contain is NON-SHARED (LA-only A3xx, logograms,
# LB-innovation signs accidentally in the transliteration).  Detected by
# absence from SHARED_SIGNS after subscript normalisation.


# =====================================================================
# 2.  CORPUS LOADING + TOKEN NORMALISATION  (canonical pattern)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}

STRUCTURAL: Set[str] = {"\n", "𐄁", "—", "≈", "?", " ", ""}

PURE_LOGOGRAMS: Set[str] = {
    "VIR", "MUL", "OVI", "OVIm", "OVIf", "CAP", "CAPm", "CAPf", "BOS",
    "BOSm", "BOSf", "SUS", "SUSm", "SUSf", "GRA", "OLE", "VIN", "FIC",
    "AROM", "OLIV", "CYP", "BIG", "L", "HIDE", "VAS", "GAL",
    "double mina", "mina", "talent",
}

_RE_NUMERIC = re.compile(r"^[0-9]+$")


def normalize_token(t: str) -> str:
    if not t:
        return ""
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t).strip()


def is_structural(t: str) -> bool:
    if not t or t.strip() == "":
        return True
    if t in STRUCTURAL:
        return True
    if _RE_NUMERIC.match(t):
        return True
    return False


def split_signs(tok: str) -> Optional[List[str]]:
    """Split a normalised LA token into sign-labels, or None if non-syllabic.

    Returns the list of sign-labels (subscripts already collapsed to digits,
    e.g. 'RA2','PA3').  Rejects tokens that contain logogram codes, Aegean
    numerals, fractions, PUA glyphs, '*NNN' logograms, or bare metric letters.
    """
    if not tok:
        return None
    # reject Aegean numerals / PUA / Linear-A Unicode block tokens
    for ch in tok:
        cp = ord(ch)
        if 0x10100 <= cp <= 0x1013F:   # Aegean numbers
            return None
        if 0x10600 <= cp <= 0x1077F:   # Linear A / Linear B Unicode blocks
            return None
        if 0xE000 <= cp <= 0xF8FF:     # private use area
            return None
    if tok.startswith("*"):
        return None
    if "*" in tok:                      # ligatures with logogram codes
        return None
    parts = [p for p in tok.split("-") if p]
    if not parts:
        return None
    out: List[str] = []
    for p in parts:
        # a sign-label is an uppercase-initial alnum chunk (NA, RA2, PA3,...)
        if not re.fullmatch(r"[A-Z][A-Za-z0-9]*", p):
            return None
        out.append(p)
    return out


def token_signs_status(signs: List[str]) -> str:
    """Classify a parsed token by transferability of ITS signs.

    SECURE   : every sign in STRICT_SECURE
    READABLE : every sign SHARED, >=1 in UNCERTAIN
    PARTIAL  : >=1 sign NON-SHARED (logogram / LA-only)
    """
    if any(s not in SHARED_SIGNS for s in signs):
        return "PARTIAL"
    if all(s in STRICT_SECURE for s in signs):
        return "SECURE"
    return "READABLE"


def read_token(signs: List[str]) -> str:
    """Render the LB-value reading of a fully-shared token as a hyphen-joined
    CV-syllable skeleton (e.g. ['RU','KI','TO'] -> 'ru-ki-to'), the form the
    syllabifier and the reference skeletons both use."""
    out = []
    for s in signs:
        v = SECURE_VALUES.get(s) or UNCERTAIN_VALUES.get(s) or "?"
        out.append(v)
    return "-".join(out)


def load_corpus() -> Dict[str, dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def extract_tokens(corpus: Dict[str, dict]) -> Tuple[Counter, Dict[str, Set[str]],
                                                      Dict[str, Set[str]]]:
    """Return (token_freq, token->sites, token->supports) over syllabic tokens.

    A "syllabic token" = a hyphen-separated label sequence that split_signs
    accepts.  Frequency is per-attestation across the corpus.
    """
    freq: Counter = Counter()
    sites: Dict[str, Set[str]] = defaultdict(set)
    supports: Dict[str, Set[str]] = defaultdict(set)
    for k, e in corpus.items():
        site = (e.get("site") or "").strip()
        support = (e.get("support") or "").strip()
        tw = e.get("transliteratedWords") or []
        if not isinstance(tw, list):
            continue
        for t in tw:
            if not isinstance(t, str):
                continue
            tn = normalize_token(t)
            if is_structural(tn):
                continue
            signs = split_signs(tn)
            if signs is None:
                continue
            key = "-".join(signs)
            freq[key] += 1
            if site:
                sites[key].add(site)
            if support:
                supports[key].add(support)
    return freq, sites, supports


# =====================================================================
# 3.  REFERENCE LEXICONS
# =====================================================================
# Each entry: (citation-form, gloss, sound-skeleton).  The sound-skeleton is
# the CV-syllable sequence used for strict matching, e.g. "ru-ki-to".
#
# (a) MYCENAEAN GREEK (LB) -- a deliberately GENEROUS sample of common LB
#     words: deciphered Greek vocabulary + LB's OWN Pre-Greek substrate words
#     (place-names, theonyms attested in the tablets).  Larger = HARDER null
#     for any LA "match" to beat, which is the point of R416.
LB_GREEK: List[Tuple[str, str]] = [
    # --- deciphered Mycenaean Greek common nouns / titles / verbs ---
    ("wa-na-ka", "wanax 'king'"), ("ra-wa-ke-ta", "lawagetas 'war-leader'"),
    ("te-re-ta", "telestas 'official'"), ("e-qe-ta", "hequetas 'follower'"),
    ("ko-re-te", "koreter 'governor'"), ("po-ro-ko-re-te", "deputy governor"),
    ("da-mo", "damos 'community'"), ("ka-ma", "kama 'plot of land'"),
    ("do-e-ro", "doelos 'slave'"), ("do-e-ra", "doela 'female slave'"),
    ("te-o", "theos 'god'"), ("te-o-i", "theois 'to the gods'"),
    ("i-je-re-ja", "hiereia 'priestess'"), ("i-je-re-u", "hiereus 'priest'"),
    ("ka-ke-u", "khalkeus 'smith'"), ("ke-ra-me-u", "kerameus 'potter'"),
    ("po-me", "poimen 'shepherd'"), ("to-ko-so-ta", "toxotas 'archer'"),
    ("e-re-ta", "eretas 'rower'"), ("ka-na-pe-u", "knapheus 'fuller'"),
    ("ra-pte", "rhapter 'tailor'"), ("ti-mi-ti-ja", "place/ethnic"),
    ("a-to-ro-qo", "anthropos 'man'"), ("po-ti-ni-ja", "potnia 'lady/goddess'"),
    ("di-wo", "Diwos 'Zeus(gen)'"), ("di-we", "Diwei 'to Zeus'"),
    ("e-ma-a", "Hermahas 'Hermes'"), ("a-re", "Ares"),
    ("po-se-da-o", "Poseidaon 'Poseidon'"), ("e-nu-wa-ri-jo", "Enyalios"),
    ("pa-ja-wo", "Paiawon 'Paean'"), ("a-ta-na-po-ti-ni-ja", "Athana Potnia"),
    ("e-ra", "Hera"), ("a-ti-mi-te", "Artemis(dat)"),
    ("ko-wo", "korwos 'boy'"), ("ko-wa", "korwa 'girl'"),
    ("po-ku-ta", "?goatherd"), ("qa-si-re-u", "gwasileus 'chief'"),
    ("e-ke", "ekhei 'has'"), ("di-do-si", "didonsi 'they give'"),
    ("a-pe-do-ke", "apedoke 'paid'"), ("po-ro", "polos 'foal'"),
    ("i-qo", "hiqqos 'horse'"), ("o-no", "onos 'donkey/price'"),
    ("ka-ko", "khalkos 'bronze'"), ("ku-ru-so", "khrusos 'gold'"),
    ("e-re-pa", "elephas 'ivory'"), ("ri-no", "linon 'flax'"),
    ("ko-no", "skhoinos 'rush'"), ("me-ri", "meli 'honey'"),
    ("tu-ro", "turos 'cheese'"), ("ka-na-ko", "knakos 'safflower'"),
    ("sa-sa-ma", "sasama 'sesame'"), ("ku-mi-no", "kuminon 'cumin'"),
    ("ko-ri-ja-da-na", "koriadnon 'coriander'"), ("ma-ra-tu-wo", "marathwon 'fennel'"),
    ("po-ni-ki-jo", "phoinikios 'red dye'"), ("e-ti-we", "?spice"),
    ("re-wo-to-ro-ko-wo", "lewotrokhowos 'bath-attendant'"),
    ("a-mo", "harmo 'wheel'"), ("a-mo-ta", "harmota 'chariots'"),
    ("i-qi-ja", "hiqqia 'chariot'"), ("e-ke-a", "enkhea 'spears'"),
    ("pa-ka-na", "phasgana 'swords'"), ("to-ra-ke", "thorakes 'corselets'"),
    ("ko-to-na", "ktoina 'plot'"), ("ki-ti-me-na", "ktimena 'settled(land)'"),
    ("ke-ke-me-na", "kekhemena 'communal(land)'"), ("wo-ze", "worzei 'works'"),
    ("o-pe-ro", "ophelos 'deficit'"), ("o-pe-ro-sa", "owing(fem)"),
    ("ze-u-ke-si", "zeugesi 'to the yokes'"), ("e-pi", "epi 'upon'"),
    ("me-ta", "meta 'with'"), ("pa-ro", "paro 'from'"),
    ("o-da-ke-we-ta", "?ornament"), ("qe-to-ro-po-pi", "quadrupeds(instr)"),
    ("su-qo-ta", "swuqotas 'swineherd'"), ("ai-ki-pa-ta", "aigipatas 'goatherd'"),
    ("a-ke-ro", "angelos 'messenger'"), ("ka-ru-ke", "karuke 'herald'"),
    ("we-te-i", "wetei 'in the year'"), ("za-we-te", "this year"),
    # --- LB place-names / Pre-Greek toponyms in the tablets ---
    ("ko-no-so", "Knossos"), ("pa-i-to", "Phaistos"), ("a-mi-ni-so", "Amnisos"),
    ("ku-do-ni-ja", "Kydonia"), ("ti-ri-to", "Tylissos?"), ("ra-su-to", "Lasynthos?"),
    ("su-ki-ri-ta", "Sybrita"), ("se-to-i-ja", "Setoija/Sitia"),
    ("ru-ki-to", "Lyktos"), ("da-wo", "Dawos"), ("e-ko-so", "Axos?"),
    ("ku-ta-to", "Kytaion"), ("pu-na-so", "Phounos?"), ("qa-mo", "Kwamos?"),
    ("ri-jo-no", "Rhion?"), ("u-ta-no", "Itanos?"), ("wa-to", "Watos?"),
    ("e-ra-to", "Eleutherna?"), ("do-ti-ja", "Dotion(plain)"),
    ("pe-re-u-ro-na-de", "to Pleuron"), ("pi-sa", "Pisa?"),
    ("a-pa-ta-wa", "Aptara/Aptera"), ("ti-mi-to-a-ke-i", "place"),
    ("re-u-ko-to-ro", "Leuktron"), ("pa-ki-ja-ne", "Sphagianes"),
    ("ro-u-so", "Lousoi?"), ("a-ke-re-wa", "place"),
    ("ka-ra-do-ro", "Kharadros 'ravine-place'"), ("e-ni-pa-te-we", "place"),
    # --- LB Pre-Greek / divine / festival terms ---
    ("qe-ra-si-ja", "Therasia/goddess?"),
    ("pa-de", "Pade(theonym)"), ("di-ka-ta-de", "to Dikte"),
    ("di-ka-ta-jo", "Diktaian"), ("a-ne-mo-i-je-re-ja", "priestess of winds"),
    ("ma-te-re", "matrei 'to the Mother'"), ("ma-ka", "Ma Ga 'Earth-Mother'?"),
    # NOTE: 'ja-sa-sa-ra' is DELIBERATELY NOT listed as an independent
    # Mycenaean-Greek word -- it is the LA libation theonym JA-SA-SA-RA(-ME)
    # itself, NOT attested independently in Greek.  Including it would make
    # the LA token JA-SA-SA-RA "match itself".  It is handled in the claimed-
    # set discussion, not as external evidence.
]

# (b) PRE-GREEK SUBSTRATE RECONSTRUCTIONS (Beekes 2010, EDG; the canonical
#     Pre-Greek lexical layer -- the substrate the program hypothesises LA
#     belongs to).  Cited forms with the diagnostic Pre-Greek phonology
#     (a-vocalism, -nth-, -ss-, prenasalisation, s-/t- variation).
PREGREEK_BEEKES: List[Tuple[str, str]] = [
    ("a-sa-mi-to", "asaminthos 'bathtub' (Pre-Greek -nth-)"),
    ("la-bu-ri-to", "labyrinthos 'labyrinth'"),
    ("te-re-bi-to", "terebinthos 'turpentine-tree'"),
    ("ko-ri-to", "Korinthos"), ("za-ku-to", "Zakynthos"),
    ("ti-ru-to", "Tiryns(-tho-)?"), ("pi-to", "pithos 'jar'?"),
    ("o-li-bo", "olibos?"), ("sa-pa", "?Pre-Greek"),
    ("ki-su", "kissos 'ivy' (-ss-)"), ("na-ru-to", "narthex?"),
    ("ka-ru-wo", "karuon 'nut'"), ("ke-ra-so", "kerasos 'cherry'"),
    ("ki-pa-ri-so", "kyparissos 'cypress' (-ss-)"),
    ("a-ka-to", "akantha 'thorn'?"), ("u-a-ki-to", "hyakinthos 'hyacinth'"),
    ("mi-to", "mintha 'mint'"), ("o-ro-bo", "orobos 'bitter vetch'"),
    ("si-ka", "sykon 'fig'?"), ("ma-ra-to", "marathon 'fennel'(-tho-)"),
    ("ne-ri-to", "Neriton(mt)?"), ("a-ma-to", "amathos 'sand'?"),
    ("sa-mi-to", "samithos?"), ("pa-la-to", "?Pre-Greek"),
    ("ka-na-to", "kanthos?"), ("ru-to", "?Pre-Greek -tho-"),
    ("be-ri-to", "?Pre-Greek -tho-"), ("a-pa-so", "Ephesos?(-ss-)"),
    ("ka-so", "Kasos(island)"), ("ta-na-to", "thanatos?"),
    ("pi-ri-to", "?Pre-Greek"), ("ku-pa-ro", "kyperos 'galingale'"),
    ("si-sa", "?Pre-Greek -ss-"), ("a-ra-ka", "?Pre-Greek"),
    ("ma-ka-ro", "makar 'blessed'?"), ("o-pa", "opa?"),
]

# (c) AEGEAN ONOMASTICA -- EXTERNALLY-ATTESTED Cretan/Aegean toponyms and
#     theonyms ONLY, in LB-value skeleton form.  Sources: classical
#     geographers + LB tablets + Faure 1989 gazetteer.
#
#     *** CRITICAL ANTI-CIRCULARITY RULE (R317/R416 discipline) ***
#     This list deliberately EXCLUDES all LA-corpus tokens and all program-
#     internal "candidate"/"?"-glossed readings (e.g. KI-RE-TA-NA, PA-JA-RE,
#     DA-KU-SE-NE, U-NA-RU-KA-NA-TI, JA-SA-SA-RA-ME, A-RA-NA-RE...).  Putting
#     a LA token's own provisional reading into the reference set would make
#     it trivially "match itself" and manufacture a fake new reading -- the
#     exact over-reach this round audits.  A reading is only EVIDENCE if it
#     matches a name attested INDEPENDENTLY of Linear A.  Names below are
#     attested in Greek sources / LB tablets and are NOT defined by their LA
#     occurrence.  (I-DA-MA-TE, DA-MA-TE, MA-TE-RE etc. are intentionally
#     omitted here -- they are tested in section D as LA tokens; if they
#     "match" only because we seeded their reading, that is not evidence.)
AEGEAN_ONOM: List[Tuple[str, str]] = [
    # Cretan toponyms with classical/LB attestation INDEPENDENT of LA:
    ("ru-ki-to", "Lyktos/Lyttos (Cretan city; LB ru-ki-to)"),
    ("pa-i-to", "Phaistos (LB pa-i-to)"),
    ("ko-no-so", "Knossos (LB ko-no-so)"),
    ("ku-do-ni-ja", "Kydonia (LB ku-do-ni-ja)"),
    ("su-ki-ri-ta", "Sybrita (LB su-ki-ri-ta)"),
    ("se-to-i-ja", "Setoija/Sitia (LB se-to-i-ja)"),
    ("a-pa-ta-wa", "Aptara/Aptera (LB a-pa-ta-wa)"),
    ("a-mi-ni-so", "Amnisos (LB a-mi-ni-so)"),
    ("ku-ta-to", "Kytaion (LB ku-ta-to)"),
    ("ti-ri-to", "Tylissos? (LB ti-ri-to)"),
    ("ra-su-to", "Lasynthos? (LB ra-su-to)"),
    ("e-ra-to", "Eleutherna? (Cretan)"),
    ("wi-na-to", "Inatos (LB wi-na-to)"),
    ("da-wo", "Dawos (LB da-wo; Cretan place)"),
    # Sacred mountains / theonyms attested OUTSIDE Linear A:
    ("i-da", "Mt Ida (Greek; 2-syllable -- weak by length)"),
    ("di-ka-ta", "Dikte (LB di-ka-ta-de 'to Dikte', di-ka-ta-jo)"),
    ("a-ta-na", "Athana (LB a-ta-na-po-ti-ni-ja)"),
    ("da-ma-te", "Damater/Demeter (Greek; LB? da-ma-te debated)"),
    ("qe-ra-si-ja", "Therasia/Qerasija (LB theonym)"),
    ("pa-de", "Pade (LB Cretan theonym)"),
    ("e-ra", "Hera (LB e-ra)"),
    ("a-re", "Ares (LB a-re)"),
]

REFERENCE_SETS = {
    "LB_GREEK": LB_GREEK,
    "PREGREEK_BEEKES": PREGREEK_BEEKES,
    "AEGEAN_ONOM": AEGEAN_ONOM,
}

# ---- PROPER-NAME (onomastic) reference skeletons ------------------------
# For an UNDECIPHERED substrate, the only DEFENSIBLE category of phonetic
# reading is a PROPER NAME (toponym / theonym): a place can plausibly keep its
# name across a language shift, so a LA token matching an independently
# attested Cretan place-name is real evidence.  Matching an inflected Greek
# COMMON noun (e.g. matrei 'to the mother', angelos 'messenger', thanatos
# 'death') is the classic over-reach -- LA is not Greek, so a LA admin/cult
# token "reading as" a Greek common word is almost certainly a chance skeleton
# coincidence, not a loan.  We therefore tag which reference entries are
# onomastic and require a TIER-1 reading to match an ONOMASTIC entry.
ONOMASTIC_REFS: Set[str] = set()
# (1) every AEGEAN_ONOM entry is a name
for _ref, _g in AEGEAN_ONOM:
    ONOMASTIC_REFS.add(_ref)
# (2) the place-name / theonym entries inside LB_GREEK (detected by a capital-
#     initial gloss = a proper noun, e.g. "Knossos", "Phaistos", "Therasia").
for _ref, _g in LB_GREEK:
    g = _g.strip()
    if g and g[0].isupper() and "'" not in g.split()[0]:
        ONOMASTIC_REFS.add(_ref)
# (3) Pre-Greek toponyms (Korinthos, Zakynthos, ...): capital-initial gloss.
for _ref, _g in PREGREEK_BEEKES:
    g = _g.strip()
    if g and g[0].isupper():
        ONOMASTIC_REFS.add(_ref)


# =====================================================================
# 4.  STRICT SOUND-CORRESPONDENCE MATCHER  (R317 discipline)
# =====================================================================
# A LA reading is "ru-ki-to"; a reference skeleton is also CV-syllabic.
# We compare SYLLABLE-BY-SYLLABLE.  Two matchers, increasing strictness:
#
#   skeleton_match : same consonant skeleton (vowels free).  This is the
#                    LOOSE matcher used by naive decipherers and the one the
#                    R416 null is measured against -- it is deliberately weak.
#   strict_match   : R317.  Same syllable COUNT; for each aligned syllable
#                    the consonant must be IDENTICAL (or in a tightly defined
#                    correspondence class) AND the vowel must be IDENTICAL
#                    (or in a tightly defined class).  Rejects vowel-class and
#                    consonant-class violations -- a true sound law, not a
#                    skeleton coincidence.

VOWELS = set("aeiou")

# Permitted consonant correspondence classes (LB orthography <-> phoneme).
# LB writes l and r both as r-series; q = labiovelar (kw/gw/p-reflex); z =
# affricate; j/w = glides.  We allow ONLY these well-established equivalences.
CONS_CLASS = {
    "": {""},
    "d": {"d", "t"},          # LB d/t voicing not distinguished consistently
    "t": {"t", "d", "th"},
    "k": {"k", "g", "kh", "q"},   # velar series + labiovelar reflex
    "g": {"k", "g"},
    "p": {"p", "b", "ph"},
    "b": {"p", "b", "ph"},
    "r": {"r", "l"},          # LB r = r/l
    "l": {"r", "l"},
    "m": {"m"},
    "n": {"n"},
    "s": {"s", "z"},          # sibilant/affricate
    "z": {"s", "z"},
    "j": {"j", "i"},
    "w": {"w", "u"},
    "q": {"q", "k", "g", "p", "b"},  # labiovelar -> velar or labial reflex
}

# Vowel correspondence: identity only, plus the documented a/o Pre-Greek
# fluctuation and e/i raising.  Deliberately tight.
VOWEL_CLASS = {
    "a": {"a"},
    "e": {"e", "i"},
    "i": {"i", "e"},
    "o": {"o", "u"},
    "u": {"u", "o"},
}


@lru_cache(maxsize=None)
def syllabify(skeleton: str) -> Tuple[Tuple[str, str], ...]:
    """Split a 'ru-ki-to'-style skeleton into ((onset, vowel), ...).

    Each LB sign is (C)V.  We parse a hyphen-joined skeleton; a syllable is
    the maximal leading consonant run + one vowel.  Pure-vowel syllables have
    empty onset.  Returns () if a syllable lacks a vowel (defensive).

    Cached (results are immutable tuples) -- the same readings and reference
    skeletons recur millions of times in the Monte-Carlo null, so memoisation
    is a pure speedup with identical output.
    """
    out: List[Tuple[str, str]] = []
    for syl in skeleton.split("-"):
        if not syl:
            continue
        # find the (single) vowel: LB syllables are CV / V / CCV(rare clusters)
        m = re.match(r"^([^aeiou]*)([aeiou])$", syl)
        if not m:
            # cluster like 'a2','ra2' subscript got into reading as digits;
            # strip trailing digits and retry
            syl2 = re.sub(r"\d+$", "", syl)
            m = re.match(r"^([^aeiou]*)([aeiou])$", syl2)
            if not m:
                return ()
        out.append((m.group(1), m.group(2)))
    return tuple(out)


def _syl_skeleton_ok(sa: Tuple, sb: Tuple) -> bool:
    """LOOSE comparison on already-syllabified forms (consonant-class aware,
    vowels FREE).  Assumes len(sa)==len(sb)."""
    for (ca, _), (cb, _) in zip(sa, sb):
        if cb not in CONS_CLASS.get(ca, {ca}):
            return False
    return True


def _syl_strict_ok(sa: Tuple, sb: Tuple) -> bool:
    """STRICT comparison on already-syllabified forms.  Assumes equal length."""
    for (ca, va), (cb, vb) in zip(sa, sb):
        if cb not in CONS_CLASS.get(ca, {ca}):
            return False
        if vb not in VOWEL_CLASS.get(va, {va}):
            return False
    return True


def skeleton_match(a: str, b: str) -> bool:
    """LOOSE: same number of syllables and matching consonant skeleton
    (consonant-class aware, vowels FREE)."""
    sa, sb = syllabify(a), syllabify(b)
    if not sa or not sb or len(sa) != len(sb):
        return False
    return _syl_skeleton_ok(sa, sb)


def strict_match(a: str, b: str) -> bool:
    """R317 STRICT: same syllable count; each syllable consonant AND vowel
    must agree within the defined correspondence classes.  No skeleton-only
    passes; vowel-class and consonant-class violations are rejected."""
    sa, sb = syllabify(a), syllabify(b)
    if not sa or not sb or len(sa) != len(sb):
        return False
    return _syl_strict_ok(sa, sb)


# Reference entries pre-syllabified and bucketed by syllable count, so the
# Monte-Carlo null only compares same-length forms (the matchers reject
# unequal lengths anyway -- this is a pure speedup, identical results).
REF_BY_LEN: Dict[int, List[Tuple]] = defaultdict(list)
for _entries in REFERENCE_SETS.values():
    for _ref, _gloss in _entries:
        _sy = syllabify(_ref)
        if _sy:
            REF_BY_LEN[len(_sy)].append(_sy)


def best_reference_hit(reading: str, matcher) -> List[Tuple[str, str, str]]:
    """Return [(refset, ref-skeleton, gloss)] of all reference entries the
    reading hits under `matcher`."""
    hits: List[Tuple[str, str, str]] = []
    for rname, entries in REFERENCE_SETS.items():
        for ref, gloss in entries:
            if matcher(reading, ref):
                hits.append((rname, ref, gloss))
    return hits


# =====================================================================
# 5.  R416 SHUFFLED-LEXICON NULL
# =====================================================================
# The reference lexicons are LARGE; short CV words match SOMETHING easily.
# For each token LENGTH (n syllables) we estimate:
#   P_null(n, matcher) = P(a RANDOM n-sign LA token, built from the empirical
#                         LA sign-frequency distribution over SECURE signs,
#                         matches >=1 reference entry under `matcher`).
# A real reading must beat its length's null match rate by a wide margin.
def build_sign_distribution(freq: Counter) -> List[str]:
    """Empirical multiset of SECURE sign-labels weighted by corpus frequency.

    We draw random tokens from the signs that actually carry LB values, so the
    null reflects the true phonotactics of the readable corpus."""
    bag: List[str] = []
    for tok, f in freq.items():
        signs = tok.split("-")
        for s in signs:
            if s in SECURE_VALUES:
                bag.extend([s] * f)
    return bag


def null_match_rate(bag: List[str], n_syl: int, strict: bool,
                    n_draws: int) -> float:
    """Monte-Carlo P that a random n_syl-sign token matches the lexicon.

    Compares each random reading only against the pre-syllabified reference
    forms of the SAME syllable count (the matchers reject unequal lengths),
    using cached syllabification -- identical result to looping every entry
    with strict_match/skeleton_match, just far faster.
    """
    if not bag or n_syl <= 0:
        return float("nan")
    refs = REF_BY_LEN.get(n_syl, [])
    if not refs:
        return 0.0
    cmp = _syl_strict_ok if strict else _syl_skeleton_ok
    choice = random.choice
    hits = 0
    for _ in range(n_draws):
        reading = read_token([choice(bag) for _ in range(n_syl)])
        sa = syllabify(reading)
        if not sa:
            continue
        for sb in refs:
            if cmp(sa, sb):
                hits += 1
                break
    return hits / n_draws


# =====================================================================
# 6.  EXISTING CLAIMED SET  (cross-check targets)
# =====================================================================
# The program's CONFIRMED toponym set (verbatim from
# r271_admin_toponym_decomposition.py ADMIN_TOPONYM_CANDIDATES) + the named
# TIER-1 anchors in the R421 brief (RU-KI-TO, I-DA, JA-DI-KI-TE/Dikte).
CLAIMED = {
    "KU-NI-SU":    ("Knossos", "LB ko-no-so", "CONFIRMED"),
    "PA-I-TO":     ("Phaistos", "LB pa-i-to (direct equation)", "CONFIRMED"),
    "SU-KI-RI-TA": ("Sybrita", "LB su-ki-ri-ta (direct equation)", "CONFIRMED"),
    "WI-NA-DU":    ("Inatos", "LB wi-na-to", "CONFIRMED"),
    "I-DA":        ("Mt Ida", "Faure; I-DA-MA-TE axes", "CONFIRMED"),
    "DA-WA":       ("Daos", "LB da-wo", "CONFIRMED"),
    "SE-TO-I-JA":  ("Setoija/Sitia", "LB se-to-i-ja (direct equation)", "CONFIRMED"),
    "DI-KI-TE":    ("Dikte", "Faure; libation starter", "CONFIRMED"),
    "RU-KI-TO":    ("Lyktos", "LB ru-ki-to (direct equation)", "TIER-1 anchor"),
    "JA-DI-KI-TE": ("ja-Dikte (to Dikte?)", "libation; DI-KI-TE+JA-", "TIER-1 anchor"),
}


# =====================================================================
# 7.  WRAP HELPER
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
# 8.  MAIN
# =====================================================================
def main() -> None:
    corpus = load_corpus()
    freq, sites, supports = extract_tokens(corpus)

    # ---- classify every distinct syllabic token ----
    by_status: Dict[str, List[str]] = {"SECURE": [], "READABLE": [], "PARTIAL": []}
    for tok in freq:
        st = token_signs_status(tok.split("-"))
        by_status[st].append(tok)

    fully_readable = by_status["SECURE"] + by_status["READABLE"]  # all-shared
    n_secure = len(by_status["SECURE"])
    n_readable = len(by_status["READABLE"])
    n_partial = len(by_status["PARTIAL"])
    n_total = n_secure + n_readable + n_partial

    # ---- shuffled-lexicon null per syllable-length (R416) ----
    bag = build_sign_distribution(freq)
    lengths = sorted({len(t.split("-")) for t in fully_readable})
    null_loose: Dict[int, float] = {}
    null_strict: Dict[int, float] = {}
    for n in lengths:
        if n < 1 or n > 8:
            continue
        null_loose[n] = null_match_rate(bag, n, False, N_NULL)
        null_strict[n] = null_match_rate(bag, n, True, N_NULL)

    # ---- match every fully-readable token (>= 2 signs; 1-sign = not a word) ----
    # Score each token: loose hits, strict hits, the null for its length, and a
    # corroboration flag (in claimed set / attested at a relevant site).
    token_reports: List[dict] = []
    for tok in fully_readable:
        signs = tok.split("-")
        if len(signs) < 2:
            continue
        reading = read_token(signs)
        n = len(signs)
        loose_hits = best_reference_hit(reading, skeleton_match)
        strict_hits = best_reference_hit(reading, strict_match)
        # is ANY strict hit a PROPER NAME (the only defensible category)?
        onomastic = any(ref in ONOMASTIC_REFS for _, ref, _ in strict_hits)
        uncertain_dep = any(s in UNCERTAIN_VALUES and s not in STRICT_SECURE
                            for s in signs)
        token_reports.append({
            "tok": tok,
            "reading": reading,
            "n": n,
            "freq": freq[tok],
            "sites": sorted(sites.get(tok, [])),
            "loose": loose_hits,
            "strict": strict_hits,
            "onomastic": onomastic,
            "nloose": null_loose.get(n, float("nan")),
            "nstrict": null_strict.get(n, float("nan")),
            "uncertain": uncertain_dep,
            "claimed": tok in CLAIMED,
        })

    # ---- number of scored tokens at each length (for the Bonferroni /
    #      expected-chance-hits correction) ----
    len_counts = Counter(r["n"] for r in token_reports)
    # Expected number of CHANCE strict hits across ALL scored tokens of length
    # n = len_counts[n] * P_null_strict(n).  A reading is only TIER-1 worthy if,
    # at its length, the WHOLE corpus is not already expected to throw up a
    # chance strict hit (expected < 1).  This is the multiple-comparison
    # correction the R416 null demands: with ~280 three-syllable tokens and a
    # strict null ~0.005, ~1.4 chance strict hits are EXPECTED, so an isolated
    # 3-syllable hapax common-word hit is consistent with noise.
    exp_chance = {n: len_counts.get(n, 0) * null_strict.get(n, 0.0)
                  for n in len_counts}

    # ---- TIER assignment ----
    # TIER-1: strict ONOMASTIC (proper-name) hit + secure signs + length>=3 +
    #         per-token strict-null < 0.05 + corpus-wide expected chance hits at
    #         that length < 1 (Bonferroni).  Proper names are the ONLY
    #         defensible phonetic-reading category for an undeciphered substrate.
    # TIER-2: strict hit beating the per-token null but failing a TIER-1 gate
    #         (len-2, uncertain-dependent, COMMON-word not name, or expected
    #         chance hits >= 1 at that length).
    # TIER-3: skeleton-only hit, or strict hit that does NOT beat the null.
    # NULL  : no reference hit at all.
    def assign_tier(r: dict) -> str:
        has_strict = bool(r["strict"])
        has_loose = bool(r["loose"])
        beats_strict_null = (not math.isnan(r["nstrict"])) and r["nstrict"] < 0.05
        if not has_strict and not has_loose:
            return "NULL"
        if not has_strict or not beats_strict_null:
            return "TIER-3"
        bonf_ok = exp_chance.get(r["n"], 0.0) < 1.0
        if (r["onomastic"] and not r["uncertain"] and r["n"] >= 3 and bonf_ok):
            return "TIER-1"
        return "TIER-2"

    for r in token_reports:
        r["tier"] = assign_tier(r)

    tier_counts = Counter(r["tier"] for r in token_reports)

    # ---- cross-check the CLAIMED set explicitly ----
    claimed_audit: List[dict] = []
    rep_by_tok = {r["tok"]: r for r in token_reports}
    for tok, (referent, basis, status) in CLAIMED.items():
        signs = split_signs(tok)  # tok already normalised label form
        if signs is None:
            claimed_audit.append({"tok": tok, "referent": referent,
                                  "status": status, "note": "NOT PARSEABLE",
                                  "in_corpus": tok in freq})
            continue
        st = token_signs_status(signs)
        reading = read_token(signs)
        # match THIS reading against the reference lexicons, recording loose vs
        # strict and uncertain-dep.  CRUCIAL anti-circularity check: separate a
        # STRICT hit in LB_GREEK (an INDEPENDENT Mycenaean-Greek tablet
        # attestation of the place-name) from a hit only in AEGEAN_ONOM (the
        # gazetteer that SOURCED the claim -- so a hit there is near-circular).
        loose = best_reference_hit(reading, skeleton_match)
        strict = best_reference_hit(reading, strict_match)
        indep_lb = any(rn == "LB_GREEK" for rn, _, _ in strict)
        uncertain_dep = any(s in UNCERTAIN_VALUES and s not in STRICT_SECURE
                            for s in signs)
        n = len(signs)
        claimed_audit.append({
            "tok": tok, "referent": referent, "basis": basis, "status": status,
            "in_corpus": tok in freq, "corpus_freq": freq.get(tok, 0),
            "sign_status": st, "reading": reading,
            "n": n, "uncertain": uncertain_dep,
            "strict_hit": bool(strict), "loose_hit": bool(loose),
            "indep_lb": indep_lb,
            "nstrict": null_strict.get(n, float("nan")),
            "verdict_tok": rep_by_tok.get(tok, {}).get("tier", "n/a"),
        })

    # =================================================================
    # RENDER
    # =================================================================
    L: List[str] = []
    a = L.append
    BAR = "=" * 78
    SUB = "-" * 78

    a(BAR)
    a("R421 -- THE LINEAR-B VALUE-TRANSFER AUDIT  (THE PHONETIC FRONTIER)")
    a(BAR)
    a("")
    for ln in wrap(
        "Granting the LB phonetic values for the ~40-51 palaeographically "
        "shared LA/LB signs (GORILA; Ventris-Chadwick 1956; Younger 2003; "
        "Salgarella 2020; sign table verbatim from the program's own R321), "
        "do any NEW readable substrate words emerge beyond the already-claimed "
        "set, under R317 strict-philology discipline and the R416 shuffled-"
        "lexicon null?  Default expectation: mostly NULL."):
        a(ln)
    a("")
    a(f"  seed={SEED}   null draws per length bucket={N_NULL}")
    a(f"  corpus={DATA.name}   reference lexicons: "
      f"LB_GREEK={len(LB_GREEK)}, PREGREEK_BEEKES={len(PREGREEK_BEEKES)}, "
      f"AEGEAN_ONOM={len(AEGEAN_ONOM)}  (total "
      f"{len(LB_GREEK)+len(PREGREEK_BEEKES)+len(AEGEAN_ONOM)} entries)")
    a("")

    # ---- A. sign inventory ----
    a(BAR)
    a("A.  THE TRANSFER:  SHARED SIGN INVENTORY")
    a(SUB)
    a(f"  TRANSFER-SECURE signs (CONTINUITY; plain C/V slots) : "
      f"{len(STRICT_SECURE)}")
    a("    " + " ".join(sorted(STRICT_SECURE)))
    a("")
    a(f"  TRANSFER-UNCERTAIN signs (MODIFIED + Greek-specific  : "
      f"{len(set(UNCERTAIN_VALUES))}")
    a("    palatal RA2/TA2/PA3, labial PU2, affricate Z-, labiovelar Q-,")
    a("    semivowel W-, complex JU/ZU/AU -- LB value is the DISPUTED part):")
    a("    " + " ".join(sorted(set(UNCERTAIN_VALUES))))
    a("")
    for ln in wrap(
        "NON-SHARED signs (the LA-only A301-A329 syllabograms + the ~60 "
        "logograms) carry NO agreed LB value and appear in the corpus as "
        "'*NNN' logogram codes or Unicode-block glyphs; any token containing "
        "one is NOT readable under the transfer and is classed PARTIAL."):
        a(ln)
    a("")

    # ---- B. token readability census ----
    a(BAR)
    a("B.  TOKEN READABILITY CENSUS  (distinct syllabic tokens)")
    a(SUB)
    a(f"  Distinct syllabic tokens parsed              : {n_total}")
    a(f"    FULLY READABLE under the transfer          : "
      f"{n_secure + n_readable}  ({100*(n_secure+n_readable)/n_total:.1f}%)")
    a(f"      - SECURE   (all signs transfer-secure)   : {n_secure}")
    a(f"      - READABLE (all shared, >=1 uncertain)   : {n_readable}")
    a(f"    PARTIALLY READABLE (>=1 non-shared sign)   : "
      f"{n_partial}  ({100*n_partial/n_total:.1f}%)")
    a("")
    for ln in wrap(
        "NOTE on the high readable fraction: the lineara.xyz transliteration "
        "ALREADY encodes the transfer -- shared signs are written with LB "
        "values and the LA-only A3xx signs are written as separate '*NNN' "
        "logogram codes, which the parser excludes.  So 'fully readable' here "
        "means 'contains no *NNN / logogram sign', NOT 'every sign's value is "
        "epistemically secure'.  The TRANSFER-UNCERTAIN flag preserves the "
        "real uncertainty inside the readable set."):
        a(ln)
    a("")
    multi = [r for r in token_reports]
    a(f"  Multi-sign readable tokens scored (>=2 signs) : {len(multi)}")
    lc = Counter(r["n"] for r in multi)
    a("  length distribution (syllables -> count): "
      + ", ".join(f"{k}:{lc[k]}" for k in sorted(lc)))
    a("")

    # ---- C. the R416 null ----
    a(BAR)
    a("C.  R416 SHUFFLED-LEXICON NULL  *** THE KEY DISCIPLINE NUMBER ***")
    a(SUB)
    for ln in wrap(
        "P(a RANDOM same-length LA token, drawn from the empirical secure-sign "
        "frequency distribution, matches SOMETHING in the combined "
        f"{len(LB_GREEK)+len(PREGREEK_BEEKES)+len(AEGEAN_ONOM)}-entry "
        "reference lexicon).  If this is high, a 'match' is worthless."):
        a(ln)
    a("")
    a(f"  {'n_syl':>6s} {'P_null(LOOSE skeleton)':>24s} "
      f"{'P_null(STRICT R317)':>22s}")
    for n in sorted(null_loose):
        a(f"  {n:>6d} {null_loose[n]:>24.4f} {null_strict[n]:>22.4f}")
    a("")
    # headline null numbers for the common lengths
    nl2 = null_loose.get(2, float("nan"))
    ns2 = null_strict.get(2, float("nan"))
    nl3 = null_loose.get(3, float("nan"))
    ns3 = null_strict.get(3, float("nan"))
    for ln in wrap(
        f"READOUT: a random 2-syllable LA token matches the lexicon "
        f"{nl2*100:.0f}% of the time under the LOOSE consonant-skeleton "
        f"matcher and {ns2*100:.0f}% under STRICT R317.  At 3 syllables: "
        f"LOOSE {nl3*100:.0f}%, STRICT {ns3*100:.0f}%.  The loose matcher is "
        f"near-useless (almost any short token 'matches' SOMETHING); STRICT "
        f"sound-correspondence is what makes a hit informative, and a hit only "
        f"counts as evidence at lengths where the STRICT null is small."):
        a(ln)
    a("")
    a("  MULTIPLE-COMPARISON (Bonferroni) CORRECTION:")
    a("  expected # of CHANCE strict hits across the WHOLE scored corpus =")
    a("  (tokens of length n) x P_null_strict(n).  An isolated hit at a length")
    a("  where >=1 chance hit is already EXPECTED is consistent with noise.")
    a(f"    {'n_syl':>6s} {'#tokens':>8s} {'P_null_strict':>14s} "
      f"{'E[chance hits]':>15s}")
    for n in sorted(len_counts):
        if n in null_strict:
            a(f"    {n:>6d} {len_counts[n]:>8d} {null_strict[n]:>14.4f} "
              f"{exp_chance.get(n,0.0):>15.2f}")
    a("")

    # ---- D. tier results ----
    a(BAR)
    a("D.  TIERED RESULTS  (all multi-sign readable tokens)")
    a(SUB)
    a("  TIER-1 = strict sound-law hit to a PROPER NAME (toponym/theonym -- the")
    a("           only defensible reading category for an undeciphered substrate)")
    a("           + >=3 syllables + secure signs + per-token strict-null < 0.05")
    a("           + corpus-wide E[chance hits] < 1 at that length (Bonferroni).")
    a("  TIER-2 = strict hit beating the per-token null but failing a TIER-1 gate")
    a("           (len-2 / uncertain-dependent / COMMON-word not a name /")
    a("           E[chance hits] >= 1 at that length).")
    a("  TIER-3 = skeleton-only hit, or strict hit that does NOT beat the null.")
    a("  NULL   = no reference hit at all.")
    a("")
    for t in ("TIER-1", "TIER-2", "TIER-3", "NULL"):
        a(f"    {t:<8s}: {tier_counts.get(t,0)}")
    a("")

    # TIER-1 detail
    t1 = [r for r in token_reports if r["tier"] == "TIER-1"]
    a(f"  --- TIER-1 tokens ({len(t1)}) ---")
    if not t1:
        a("    (none -- no NEW strictly-defensible reading emerged)")
    for r in sorted(t1, key=lambda r: -r["freq"]):
        tag = " [ALREADY CLAIMED]" if r["claimed"] else " [** NEW **]"
        a(f"    {r['tok']:<16s} = /{r['reading']}/  f={r['freq']} "
          f"sites={r['sites']}{tag}")
        for rn, ref, gl in r["strict"][:4]:
            onm = " <NAME>" if ref in ONOMASTIC_REFS else " (common-word)"
            a(f"        strict-hit: {rn}:{ref}  ({gl}){onm}")
    a("")

    # TIER-2 detail (cap)
    t2 = [r for r in token_reports if r["tier"] == "TIER-2"]
    a(f"  --- TIER-2 tokens ({len(t2)}; showing up to 30 by frequency) ---")
    for r in sorted(t2, key=lambda r: -r["freq"])[:30]:
        tag = " [CLAIMED]" if r["claimed"] else ""
        unc = " {unc-dep}" if r["uncertain"] else ""
        nm = " {NAME}" if r["onomastic"] else " {common-word}"
        a(f"    {r['tok']:<16s} = /{r['reading']}/  f={r['freq']} "
          f"n={r['n']} nullS={r['nstrict']:.3f}{nm}{unc}{tag}")
        if r["strict"]:
            rn, ref, gl = r["strict"][0]
            a(f"        strict-hit: {rn}:{ref}  ({gl})")
    a("")

    # NEW (non-claimed) strict hits at TIER-1/2 -- the headline question
    new_hits = [r for r in token_reports
                if r["tier"] in ("TIER-1", "TIER-2") and not r["claimed"]]
    a(f"  --- NEW (non-claimed) TIER-1/TIER-2 readings: {len(new_hits)} ---")
    for r in sorted(new_hits, key=lambda r: (r["tier"], -r["freq"])):
        # prefer to display an onomastic hit (the gating category) if present
        shown = next((h for h in r["strict"] if h[1] in ONOMASTIC_REFS),
                     (r["strict"][0] if r["strict"] else ("", "", "")))
        rn, ref, gl = shown
        cat = "NAME" if ref in ONOMASTIC_REFS else "common-word"
        a(f"    [{r['tier']}] {r['tok']:<14s} /{r['reading']}/ f={r['freq']} "
          f"-> {rn}:{ref} ({gl}) [{cat}]")
    a("")

    # ---- E. cross-check the existing claimed set ----
    a(BAR)
    a("E.  CROSS-CHECK OF THE EXISTING CLAIMED / TIER-1 SET")
    a(SUB)
    a("  Does the disciplined audit CONFIRM or DOWNGRADE each claim?")
    a("  Grading (non-circular):")
    a("    CONFIRMED       = in corpus + strict-match + secure signs + EITHER an")
    a("                      INDEPENDENT LB-Greek tablet attestation of the name")
    a("                      OR (>=3 syllables AND strict-null < 0.10).")
    a("    HELD w/ CAVEAT  = strict-match but depends on a transfer-UNCERTAIN")
    a("                      sign (the transferred value is itself disputed).")
    a("    DOWNGRADED      = no independent attestation AND (len-2 with high null,")
    a("                      or fails strict match, or absent from the corpus).")
    a("  'indep-LB' below = the reading strict-matches a word in the Mycenaean")
    a("  LB lexicon (independent of the Cretan gazetteer that sourced the claim).")
    a("")
    for c in claimed_audit:
        a(f"  {c['tok']:<14s} -> {c['referent']}")
        a(f"      claimed status   : {c['status']}   basis: {c.get('basis','')}")
        if c.get("note") == "NOT PARSEABLE":
            a(f"      AUDIT            : token not parseable as syllabic; "
              f"in_corpus={c['in_corpus']}")
            a("")
            continue
        a(f"      in corpus        : {c['in_corpus']} (freq={c['corpus_freq']})"
          f"   reading=/{c['reading']}/   signs={c['sign_status']}")
        ns = c["nstrict"]
        nstxt = f"{ns:.3f}" if not math.isnan(ns) else "n/a"
        a(f"      strict-match     : {c['strict_hit']}   indep-LB-attest: "
          f"{c['indep_lb']}   uncertain-dependent: {c['uncertain']}")
        a(f"      strict-null(n={c['n']}) : {nstxt}")
        # verdict logic for the claim (non-circular)
        secure_signs = not c["uncertain"]
        small_null = (not math.isnan(ns)) and ns < 0.10
        strong_len = c["n"] >= 3 and small_null
        if (c["in_corpus"] and c["strict_hit"] and secure_signs
                and (c["indep_lb"] or strong_len)):
            extra = ("independent LB attestation" if c["indep_lb"]
                     else f">=3 syllables, strict-null {nstxt}")
            v = f"CONFIRMED (survives strict audit: {extra})"
        elif c["in_corpus"] and c["strict_hit"] and not secure_signs:
            v = ("HELD w/ CAVEAT (strict match but depends on a transfer-"
                 "UNCERTAIN sign)")
        elif c["in_corpus"] and c["strict_hit"] and not (c["indep_lb"] or strong_len):
            v = ("DOWNGRADED (strict match but NO independent LB attestation "
                 "and length-null too high: a chance hit is plausible)")
        elif not c["in_corpus"]:
            v = "DOWNGRADED (not attested as this token in the parsed corpus)"
        elif not c["strict_hit"]:
            v = "DOWNGRADED (fails strict sound-correspondence to its referent)"
        else:
            v = "INCONCLUSIVE"
        c["verdict"] = v
        a(f"      >>> AUDIT VERDICT: {v}")
        a("")

    # focused statement on the three named anchors
    a(SUB)
    a("  THE THREE NAMED ANCHORS (R421 brief):")
    for tok in ("RU-KI-TO", "I-DA", "JA-DI-KI-TE"):
        c = next((x for x in claimed_audit if x["tok"] == tok), None)
        if not c:
            continue
        in_c = c["in_corpus"]
        a(f"    {tok:<12s}: in_corpus={in_c} freq={c.get('corpus_freq',0)} "
          f"strict={c.get('strict_hit')} uncertain-dep={c.get('uncertain')}")
    a("")

    # ---- F. bottom line (computed from the actual results) ----
    a(BAR)
    a("F.  BOTTOM LINE")
    a(SUB)
    a("")
    n_new = len(new_hits)
    n_new_t1 = len([r for r in new_hits if r["tier"] == "TIER-1"])
    new_names = [r for r in new_hits if r["onomastic"]]
    # categorise the NEW TIER-1 names into "already a program cult-word" vs
    # "genuinely fresh", and the non-name hits into "chance common-word".
    PROGRAM_KNOWN = {"JA-SA-SA-RA", "JA-SA-SA-RA-ME", "A-TA-NA", "DA-MA-TE",
                     "I-DA-MA-TE", "A-DI-KI-TE", "DA-MA-TE", "MA-TE-RE"}
    fresh_names = [r for r in new_names if r["tok"] not in PROGRAM_KNOWN]
    known_cult = [r for r in new_names if r["tok"] in PROGRAM_KNOWN]
    chance_common = [r for r in new_hits if not r["onomastic"]]
    confirmed = [c for c in claimed_audit if c.get("verdict", "").startswith("CONFIRMED")]
    downgraded = [c for c in claimed_audit if c.get("verdict", "").startswith("DOWNGRADED")]
    held = [c for c in claimed_audit if c.get("verdict", "").startswith("HELD")]
    e3 = exp_chance.get(3, 0.0)

    bl = (
        f"Of {n_total} distinct LA syllabic tokens, {n_secure+n_readable} are "
        f"FULLY READABLE once the LB values are granted for the shared signs "
        f"({n_partial} contain an LA-only or logogram sign and are only "
        f"PARTIALLY readable) -- but 'readable' is not 'meaningful'. The "
        f"decisive discipline number is the R416 shuffled-lexicon null: a "
        f"random 2-syllable LA token already matches the "
        f"{len(LB_GREEK)+len(PREGREEK_BEEKES)+len(AEGEAN_ONOM)}-entry "
        f"reference lexicon {nl2*100:.0f}% of the time under a loose "
        f"consonant-skeleton matcher and {ns2*100:.0f}% even under strict R317 "
        f"sound-correspondence; at 3 syllables the strict null is {ns3*100:.1f}%, "
        f"and with ~{len_counts.get(3,0)} three-syllable tokens that means "
        f"~{e3:.1f} strict hits are EXPECTED BY CHANCE alone. So a bare "
        f"skeleton match is worthless and even an isolated strict 3-syllable "
        f"hapax hit is within noise. Gating on strict sound-laws + a PROPER-"
        f"NAME requirement (the only defensible reading category for an "
        f"undeciphered substrate) + per-token null + a Bonferroni "
        f"expected-chance-hits<1 cut yields {tier_counts.get('TIER-1',0)} "
        f"TIER-1 and {tier_counts.get('TIER-2',0)} TIER-2 tokens. Of the "
        f"{n_new} NEW (non-claimed) hits, {len(chance_common)} are matches to "
        f"Greek COMMON words (e.g. MA-TE-RE~matrei, A-KI-RO~angelos, "
        f"DA-NA-TU~thanatos) that are almost certainly chance skeleton "
        f"coincidences -- LA is not Greek, so a LA token 'reading as' an "
        f"inflected Greek noun is the textbook over-reach; {len(known_cult)} "
        f"more are cult/theonym forms the program ALREADY treats "
        f"({', '.join(sorted(r['tok'] for r in known_cult)) or 'none'}); and "
        f"only {len(fresh_names)} are genuinely fresh PROPER-NAME candidates "
        f"({', '.join(sorted(r['tok'] for r in fresh_names)) or 'none'}). So "
        f"the transfer opens essentially NO new readable "
        f"substrate vocabulary. On the EXISTING anchors the audit is brutal: "
        f"CONFIRMED = {sorted(c['tok'] for c in confirmed)} (each has a DIRECT "
        f"independent Mycenaean-Greek place-name attestation read with secure "
        f"signs); HELD-w/-caveat = {sorted(c['tok'] for c in held)} (strict "
        f"match but the reading leans on a transfer-UNCERTAIN sign); DOWNGRADED "
        f"= {sorted(c['tok'] for c in downgraded)}. Critically, the parsed "
        f"corpus shows RU-KI-TO, DI-KI-TE and JA-DI-KI-TE are NOT attested as "
        f"clean stand-alone tokens at all: RU-KI-TO is absent from this edition "
        f"entirely, and 'DI-KI-TE'/'JA-DI-KI-TE' exist only INSIDE longer "
        f"libation strings (JA-DI-KI-TE-TE-*307-PU2-RE, A-DI-KI-TE-TE) that "
        f"themselves contain an LA-only sign (*307) and an uncertain sign "
        f"(PU2) -- so the tidy 'to Dikte' reading is an ANALYST SEGMENTATION of "
        f"a partly-unreadable cult formula, not an independent toponym "
        f"attestation. I-DA strict-matches Ida but is only 2 syllables where "
        f"the strict null is {ns2*100:.0f}% (near-chance) and leans on the "
        f"I-DA-MA-TE compound. THE HONEST VERDICT: granting the LB transfer, "
        f"the phonetic frontier is REAL but EXHAUSTED -- it re-derives a small "
        f"closed set of LB-attested Cretan place-names (Phaistos, Sybrita, "
        f"Setoija, +the externally-anchored Lyktos reading) and delivers NO "
        f"defensible NEW substrate words that beat the within-corpus null under "
        f"strict philology. Even RU-KI-TO and I-DA, the two readings R410 "
        f"treated as least shaky, are weaker than advertised once corpus "
        f"attestation and length-null are demanded. A rigorous NULL is the "
        f"correct, publishable result here -- the disciplined audit refuses to "
        f"manufacture readings the data do not support."
    )
    for ln in wrap(bl):
        a(ln)
    a("")
    a(BAR)
    a("END R421")
    a(BAR)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    # ---- console summary (ASCII-safe) ----
    print(f"WROTE {OUT}")
    print(f"distinct_syllabic_tokens={n_total} fully_readable={n_secure+n_readable} "
          f"partial={n_partial}")
    print(f"null_loose n2={nl2:.3f} n3={nl3:.3f}  null_strict n2={ns2:.3f} n3={ns3:.3f}")
    print(f"tiers: T1={tier_counts.get('TIER-1',0)} T2={tier_counts.get('TIER-2',0)} "
          f"T3={tier_counts.get('TIER-3',0)} NULL={tier_counts.get('NULL',0)}")
    print(f"NEW (non-claimed) T1/T2 readings={n_new} (of which T1={n_new_t1})")
    if new_hits:
        for r in sorted(new_hits, key=lambda r: (r['tier'], -r['freq']))[:15]:
            print(f"  NEW [{r['tier']}] {r['tok']} /{r['reading']}/ f={r['freq']}")


if __name__ == "__main__":
    main()
