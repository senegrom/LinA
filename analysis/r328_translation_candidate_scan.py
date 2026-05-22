#!/usr/bin/env python3
"""
R328 -- COMPREHENSIVE LinA TOKEN -> PRE-GREEK LEXICON CANDIDATE SCAN
====================================================================

Goal
----
Generate the strongest defensible candidate set of LinA token -> meaning
proposals by systematic skeleton-match against:
  (1) Beekes 2010 EDG Pre-Greek substrate lexicon + Furnee 1972
  (2) Mycenaean LinB cult/admin vocabulary
  (3) R319 attested Anatolian-IE -> Greek toponyms
  (4) R290 LBA religious koine (Sharruma chain)

This is HONEST CANDIDATE GENERATION, not decipherment. Every candidate is
flagged with R317 philological-consistency status:

  TIER 1 = STRONG candidate
    - DIRECT or INFIX skeleton match, both skel >= 3 (symmetric R273 floor)
    - PASS philology (sound-correspondence pattern internally consistent)
    - Semantic role match (proposed meaning fits attested LinA context)

  TIER 2 = PARTIAL candidate
    - Skeleton match (DIRECT/INFIX) but one of:
        - philological consistency PARTIAL
        - semantic role mismatch or uncertain
        - LinA-attested but uncritical
    - OR: SHARED-STEM (>=3 char substring) + PASS philology + semantic match

  TIER 3 = SPECULATIVE
    - skeleton-only (DRIFT or SHARED-STEM) with no philological backing
    - or PARTIAL skeleton + multiple philological FAILs

R317 found that LinA <-> Anatolian cognate claims FAIL per-syllabogram
consistency (39.1% syllabogram-level, 60% consonant-class). Many of the
Anatolian-IE candidates from R251/R263 thus drop to TIER 2/3 honestly.

Pre-Greek substrate is the better-supported target (R306 +31.7pp Cretan
classification; R323 LinA->LinB sign continuity 61.5% in substrate-loss
band). Even there, R317's discipline applies symmetrically: a Pre-Greek
target token must pass the same skeleton + philology + semantic checks.

R319 INSULATION PRINCIPLE: R251 substratum-loss chain operates on
Anatolian-IE -> Greek sound laws (e.g. Wilusa -> Ilios), not on LinA-
side cognates. The chain's stratum-validation does not propagate to
LinA-side decipherment candidates.

Method (R273 SYMMETRIC matcher)
-------------------------------
  - Compute skeleton(lina) and skeleton(target) per R273 conventions
  - Apply min_skel_len = 3 to BOTH sides (symmetric)
  - DIRECT > INFIX > INFIX-REV > SHARED-STEM(>=3) > DRIFT(>=2) > NONE
  - Tier assignment by R317 status + semantic plausibility

Stdlib only. Python 3.14.

Inputs (read-only):
  none -- inventories are inline (sourced from R257, R270, R279, R293,
  R317, la_core_pregreek_glossary_overlap.py)

Output:
  E:/OneDrive/Coding/LinA/analysis/r328_translation_candidate_scan_results.txt

Sources cited
-------------
  Beek10  = Beekes, R.S.P. 2010. Etymological Dictionary of Greek. Brill.
  Beek14  = Beekes, R.S.P. 2014. Pre-Greek: Phonology, Morphology, Lexicon.
            Brill.
  Furn72  = Furnee, E.J. 1972. Die wichtigsten konsonantischen
            Erscheinungen des Vorgriechischen. The Hague: Mouton.
  Bur85   = Burkert, W. 1985. Greek Religion. Harvard.
  DMic    = Aura Jorro, F. 1985-93. Diccionario Micenico (DMic). Madrid.
  VC73    = Ventris-Chadwick 1973. Documents in Mycenaean Greek (2nd ed.)
  Pal03   = Palaima, T. 2003. Reviewing Mycenaean texts (=Pal03).
  Bryce05 = Bryce, T. 2005. The Kingdom of the Hittites. Oxford UP.
  Hesy    = Hesychius of Alexandria, Lexicon (5th c. CE).
  StB     = Stephanus of Byzantium, Ethnica.
  Younger = J. Younger, https://people.ku.edu/~jyounger/LinearA/
  GORILA  = Godart-Olivier 1976-85, Recueil des inscriptions en
            Lineaire A.
  Davis14 = Davis, B. 2014. Minoan Stone Vessels (Aegaeum 36).
  Schoep02= Schoep, I. 2002. The Administration of Neopalatial Crete.
  R317    = analysis/r317_sound_correspondence_cognacy.py
  R319    = analysis/r319_r251_re_examination_post_r317.py
"""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


# =====================================================================
# 0. PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r328_translation_candidate_scan_results.txt"


# =====================================================================
# 1. SKELETON (R273 symmetric matcher, min_len=3 on both sides)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """Return the consonant skeleton of a token.
    Mirrors R273: lowercase, strip digits/subscripts/hyphens, normalise
    digraphs (ch->k, th->t, ph->p, rh->r), drop vowels & semi-vowels,
    collapse repeated consonants."""
    s = s.lower()
    s = "".join(c for c in s if not ('0' <= c <= '9'))
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    s = s.replace("-", "").replace("*", "").replace("+", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s")
           .replace("kh", "k"))
    out: List[str] = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


def classify_match(skel_a: str, skel_b: str, min_len: int = 3) -> str:
    """R273 symmetric matcher.
    DIRECT > INFIX > INFIX-REV > SHARED-STEM(>=3) > DRIFT(>=2) > NONE
    Both sides must have skel >= min_len for STRONG; shorter -> DRIFT-LO.
    """
    if not skel_a or not skel_b:
        return "NONE"

    # DIRECT
    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        return "DIRECT-LO"

    # INFIX (source in target)
    if skel_a in skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX"
        return "DRIFT-LO"

    # INFIX-REV (target in source)
    if skel_b in skel_a:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX-REV"
        return "DRIFT-LO"

    # SHARED-STEM (>=3 char common substring)
    best = ""
    for i in range(len(skel_a)):
        for j in range(i + 1, len(skel_a) + 1):
            sub = skel_a[i:j]
            if len(sub) >= 3 and sub in skel_b and len(sub) > len(best):
                best = sub
    if best:
        return "SHARED-STEM"

    # DRIFT (>=2 char shared bigram)
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"

    return "NONE"


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
WEAK_KINDS = {"SHARED-STEM", "DRIFT", "DIRECT-LO", "DRIFT-LO"}


def priority(kind: str) -> int:
    return {"DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
            "SHARED-STEM": 4, "DRIFT": 3,
            "DIRECT-LO": 2, "DRIFT-LO": 1,
            "NONE": 0}[kind]


# =====================================================================
# 2. LinA TOKEN INVENTORY (libation 51 + admin 50 + 30 toponyms)
# =====================================================================
# Format: (lina_token, role_hint, attested_context, source_round)
#   role_hint = THEONYM / HEADER / CULT_VERB / APPELL / TOPONYM /
#               ADMIN_FILLER / COMM / PN / ADM_VOC / TOP_LIB
#   attested_context = short description of where it appears in the
#       LinA corpus (libation table, admin tablet, etc.)

# ---- A. R257 LIBATION INVENTORY (51 tokens) ----
LIBATION_TOKENS: List[Tuple[str, str, str, str]] = [
    # HEADER
    ("A-TA-I-WA-JA",   "HEADER",     "primary libation-formula header",       "R257"),
    ("A-TA-I-DE-KA",   "HEADER",     "variant header (ZAZb3)",                "R257"),
    ("A-NA-TI-WA-JA",  "HEADER",     "variant header (IOZa8)",                "R257"),
    ("JA-TA-I-U-JA",   "HEADER",     "Apodoulou header (APZa1)",              "R257"),
    ("TA-NA-I-U-TI-NU","HEADER",     "Iouktas header (IOZa6)",                "R257"),
    ("I-PI-NA-MA",     "HEADER",     "recurring header / ritual marker",      "R257"),
    ("I-PI-NA-MI-NA",  "HEADER",     "Palaikastro variant (PKZa10/11)",       "R257"),
    ("I-NA-JA-RE-TA",  "HEADER",     "Apodoulou header second slot",          "R257"),
    ("I-NA-JA-PA-QA",  "HEADER",     "Palaikastro header second slot",        "R257"),
    # THEONYM
    ("JA-SA-SA-RA-ME", "THEONYM",    "primary divine epithet 'O Lady'",       "R257"),
    ("A-SA-SA-RA-ME",  "THEONYM",    "initial-vowel variant of JA-SA-SA-RA-ME","R257"),
    ("SA-SA-RA-ME",    "THEONYM",    "short-form variant (KHZc106)",          "R257"),
    ("JA-DI-KI-TE",    "THEONYM",    "candidate Diktean goddess (Mt Dikte cult)","R257"),
    ("JA-DI-KI-TU",    "THEONYM",    "vocative/locative variant (IOZa2)",     "R257"),
    ("A-DI-KI-TE",     "THEONYM",    "initial-vowel variant (PKZa12)",        "R257"),
    ("DA-MA-TE",       "THEONYM",    "Kythera stone vessel theonym (KYZa2)",  "R257"),
    ("I-DA-MA-TE",     "THEONYM",    "Arkhalkhori metal theonym (ARZf1/f2)",  "R257"),
    ("TA-NA-I-TI",     "THEONYM",    "Psykhro variant (PSZa2)",               "R257"),
    ("U-NA-KA-NA-SI",  "THEONYM",    "recurring slot after JA-SA-SA-RA-ME",   "R257"),
    ("U-NA-RU-KA-NA-SI","THEONYM",   "variant (IOZa16)",                      "R257"),
    ("U-NA-KA-NA-TI",  "THEONYM",    "Palaikastro variant (PKZa11)",          "R257"),
    ("U-NA-RU-KA-JA-SI","THEONYM",   "PKZa12 variant",                        "R257"),
    ("SI-RU-TE",       "THEONYM",    "recurring final-slot ritual term",      "R257"),
    # TOPONYM (in libation register)
    ("I-DA",           "TOP_LIB",    "Mt Ida (massif of central Crete)",      "R257"),
    ("I-DA-A",         "TOP_LIB",    "Kophinas variant I-DA-A",               "R257"),
    ("I-DA-MI",        "TOP_LIB",    "Syme variant I-DA-MI",                  "R257"),
    ("SE-TO-I-JA",     "TOP_LIB",    "Prassa toponym SE-TO-I-JA",             "R257"),
    ("KU-PA-NU",       "TOP_LIB",    "recurring toponym KU-PA-NU",            "R257"),
    ("KU-NI-SU",       "TOP_LIB",    "candidate underlying Knossos",          "R257"),
    ("PA-I-TO",        "TOP_LIB",    "Phaistos toponym",                      "R257"),
    ("TU-RU-SA",       "TOP_LIB",    "Kophinas toponym (Tyrsenian-candidate)","R257"),
    # CULT_VERB
    ("DA-WA",          "CULT_VERB",  "recurring verbal stem",                 "R257"),
    ("DU-WA-TO",       "CULT_VERB",  "verbal slot (KNZa10)",                  "R257"),
    ("DI-DI-KA-SE",    "CULT_VERB",  "Zakros verbal form (ZAZb3)",            "R257"),
    ("RI-QE-TI",       "CULT_VERB",  "Poros verbal stem",                     "R257"),
    ("WI-TE-JA-MU",    "CULT_VERB",  "Platanos verbal slot",                  "R257"),
    ("U-QE-TI",        "CULT_VERB",  "Platanos verbal slot",                  "R257"),
    ("PI-TE-RI",       "CULT_VERB",  "Palaikastro verbal slot",               "R257"),
    ("A-KO-A-NE",      "CULT_VERB",  "Palaikastro slot",                      "R257"),
    ("JA-PA-QA",       "CULT_VERB",  "Palaikastro slot",                      "R257"),
    # APPELL
    ("DU-PU2-RE",      "APPELL",     "recurring epithet-slot",                "R257"),
    ("PA3-NI-WI",      "APPELL",     "Syme epithet (SYZa4)",                  "R257"),
    ("O-SU-QA-RE",     "APPELL",     "Troullos epithet (TLZa1)",              "R257"),
    ("RI-SU-MA",       "APPELL",     "HT epithet (HT115a)",                   "R257"),
    ("KA-PO-RU",       "APPELL",     "HT epithet (HT115a)",                   "R257"),
    ("PA-TA-DA-DU-PU2-RE","APPELL",  "HT compound (HTZb160)",                 "R257"),
    ("RU-DI",          "APPELL",     "Zakros final-slot (ZAZb34)",            "R257"),
    ("TI-TI-KU",       "APPELL",     "Zakros final-slot (ZAZb3)",             "R257"),
    ("A-RE-PI-RE-NA",  "APPELL",     "Zakros compound (ZAZb3)",               "R257"),
    ("PI-PI-NA",       "APPELL",     "recurring vocative-style token",        "R257"),
    ("DI-RI-NA",       "APPELL",     "recurring root DI-RI-NA",               "R257"),
]

# ---- B. R270 ADMIN TOP-50 INVENTORY ----
ADMIN_TOKENS: List[Tuple[str, str, str, str]] = [
    ("KU-RO",          "ADMIN_FILLER", "total / sum",                          "R270"),
    ("SA-RA2",         "ADMIN_FILLER", "transfer / 'up-to' marker",            "R270"),
    ("KI-RO",          "ADMIN_FILLER", "lacking / outstanding / owed",         "R270"),
    ("KU-PA3-NU",      "TOPONYM",      "place / cult-site",                    "R270"),
    ("A-DU",           "COMM",         "transaction term",                     "R270"),
    ("KA-PA",          "ADM_VOC",      "uncatalogued admin vocabulary",        "R270"),
    ("SA-RU",          "PN",           "personal name",                        "R270"),
    ("MA-DI",          "PN",           "personal name (cf. LinB ma-di-ru)",    "R270"),
    ("DA-RE",          "PN",           "personal name",                        "R270"),
    ("DI-NA-U",        "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("KU-NI-SU",       "TOPONYM",     "Knossos",                               "R270"),
    ("KI-RE-TA-NA",    "TOPONYM",     "toponym candidate",                     "R270"),
    ("TA-NA-TI",       "PN",          "personal name",                         "R270"),
    ("JE-DI",          "PN",          "personal name",                         "R270"),
    ("SA-RO",          "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("DA-RI-DA",       "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("DA-ME",          "COMM",        "transaction / payment term",            "R270"),
    ("MI-NU-TE",       "PN",          "personal name",                         "R270"),
    ("QE-RA2-U",       "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("A-KA-RU",        "PN",          "personal name",                         "R270"),
    ("DA-QE-RA",       "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("SA-MA",          "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("PA3-NI-NA",      "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("TE-TU",          "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("PA-JA-RE",       "PN",          "personal name",                         "R270"),
    ("PA-DE",          "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("MA-RU-ME",       "PN",          "personal name",                         "R270"),
    ("A-SE",           "PN",          "personal name",                         "R270"),
    ("DI-DE-RU",       "PN",          "personal name",                         "R270"),
    ("QA-QA-RU",       "PN",          "personal name",                         "R270"),
    ("MU-RU",          "PN",          "personal name",                         "R270"),
    ("WA-DU-NI-MI",    "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("QE-PU",          "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("A-RU",           "PN",          "personal name",                         "R270"),
    ("ME-ZA",          "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("RE-ZA",          "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("TE-KI",          "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("KU-ZU-NI",       "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("PU-VIN",         "COMM",        "wine-jar transaction (commodity)",      "R270"),
    ("SI-DA-RE",       "PN",          "personal name",                         "R270"),
    ("PA-SE",          "PN",          "personal name",                         "R270"),
    ("KA-NA",          "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("TA-TI",          "PN",          "personal name",                         "R270"),
    ("A-SI-JA-KA",     "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("U-MI-NA-SI",     "PN",          "personal name",                         "R270"),
    ("PU-RA2",         "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("RU-MA-TA",       "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("KA-KI",          "ADM_VOC",     "uncatalogued admin vocabulary",         "R270"),
    ("KU-RE-JU",       "PN",          "personal name",                         "R270"),
    ("KU-RE",          "PN",          "personal name",                         "R270"),
]

# ---- C. ADDITIONAL 30 LinA TOPONYMS (Younger online; R279) ----
EXTRA_TOPONYMS: List[Tuple[str, str, str, str]] = [
    ("TY-LI-SO",       "TOPONYM",     "Tylissos (Younger; cf. LinB tu-ri-so)",  "R279"),
    ("KY-DO-NI-A",     "TOPONYM",     "Kydonia (Younger; cf. ku-do-ni-jo)",     "R279"),
    ("A-MI-NI",        "TOPONYM",     "Amnisos (Younger; cf. a-mi-ni-so)",      "R279"),
    ("MA-LI-A",        "TOPONYM",     "Mallia (Younger)",                       "R279"),
    ("SU-KI-RI-TA",    "TOPONYM",     "Sybritos (Younger; cf. su-ki-ri-ta)",    "R279"),
    ("DI-KI-TE",       "TOPONYM",     "Mt Dikte (libation)",                    "R279"),
    ("WI-NA-DU",       "TOPONYM",     "Inatos / wi-na-to (Driessen-Schoep)",    "R270"),
    ("MA-KA-RI-TE",    "TOPONYM",     "place (Younger archive)",                "R270"),
    ("DA-KU-SE-NE",    "TOPONYM",     "place (Younger archive)",                "R270"),
    ("TA-PI-SI-DI",    "TOPONYM",     "toponym candidate (Younger archive)",    "R270"),
    ("KI-RE-TA2",      "TOPONYM",     "place suffix variant (Younger)",         "R279"),
    ("RA-DA",          "TOPONYM",     "place name (Younger)",                   "R279"),
    ("PU-RA-A",        "TOPONYM",     "place name (Younger)",                   "R279"),
    ("KU-DO-NI",       "TOPONYM",     "Kydonia variant",                        "R279"),
    ("DA-WO",          "TOPONYM",     "Daos (Stephanus; admin)",                "R279"),
    ("SI-RU-TE-RI",    "TOPONYM",     "place (Younger)",                        "R279"),
    ("TI-RI-DA",       "TOPONYM",     "place (Younger)",                        "R279"),
    ("KU-MA-NA",       "TOPONYM",     "place (Younger)",                        "R279"),
    ("PA-NU",          "TOPONYM",     "place (Younger)",                        "R279"),
    ("RU-MA-A",        "TOPONYM",     "place (Younger)",                        "R279"),
    ("A-PA-I-A",       "TOPONYM",     "place (Younger)",                        "R279"),
    ("RA-DI",          "TOPONYM",     "place (Younger)",                        "R279"),
    ("TU-NI",          "TOPONYM",     "place (Younger)",                        "R279"),
    ("DA-KU-NA",       "TOPONYM",     "place (Younger)",                        "R279"),
    ("RA-MI-NI",       "TOPONYM",     "place (Younger)",                        "R279"),
    ("DA-DU-MI-NE",    "TOPONYM",     "place (Younger)",                        "R279"),
    ("PA-SA-RI-JA",    "TOPONYM",     "place (Younger)",                        "R279"),
    ("U-DI-MI",        "TOPONYM",     "place (Younger)",                        "R279"),
    ("RA-JA",          "TOPONYM",     "place (Younger)",                        "R279"),
    ("WI-JA-NA",       "TOPONYM",     "place (Younger)",                        "R279"),
]

# Combine. De-duplicate by LinA form (preferring earlier source).
def _build_lina_inventory() -> List[Tuple[str, str, str, str]]:
    seen: Set[str] = set()
    out: List[Tuple[str, str, str, str]] = []
    for src in (LIBATION_TOKENS, ADMIN_TOKENS, EXTRA_TOPONYMS):
        for entry in src:
            tok = entry[0]
            if tok in seen:
                continue
            seen.add(tok)
            out.append(entry)
    return out

LINA_INVENTORY: List[Tuple[str, str, str, str]] = _build_lina_inventory()


# =====================================================================
# 3. PRE-GREEK INVENTORY (Beekes 2010/2014 EDG + Furnee 1972)
# =====================================================================
# Format: (greek_form, gloss, semantic_classes, source)
# Selection: explicit Pre-Greek tags + suffix-attested substrate
# (-nthos, -ssos, -nda, -ene); cult/religious vocabulary; material
# culture; flora/fauna; place-elements.

PREGREEK: List[Tuple[str, str, str, str]] = [
    # ----- TOPONYMS (B14 explicit) -----
    ("korinthos",   "Corinth (place)",                   "TOPONYM",     "B14"),
    ("tirynthos",   "Tiryns (place)",                    "TOPONYM",     "B14"),
    ("parnassos",   "Parnassos (mountain)",              "TOPONYM",     "B14"),
    ("knossos",     "Knossos (Cretan palace)",           "TOPONYM",     "B14"),
    ("halikarnassos","Halikarnassos",                    "TOPONYM",     "B14"),
    ("tylissos",    "Tylissos (Cretan town)",            "TOPONYM",     "B14"),
    ("labyrinthos", "labyrinth (Cretan/Egyptian)",       "ARCH",        "B14"),
    ("zakynthos",   "Zakynthos (island)",                "TOPONYM",     "B14"),
    ("phaistos",    "Phaistos (Cretan palace)",          "TOPONYM",     "B14"),
    ("amnisos",     "Amnisos (Cretan port)",             "TOPONYM",     "B14"),
    ("kydonia",     "Kydonia (Cretan town)",             "TOPONYM",     "B14"),
    ("lyttos",      "Lyttos (Cretan town)",              "TOPONYM",     "B14"),
    ("praisos",     "Praisos (Cretan town)",             "TOPONYM",     "B14"),
    ("itanos",      "Itanos (Cretan town)",              "TOPONYM",     "B14"),
    ("mallia",      "Mallia (Cretan palace)",            "TOPONYM",     "B14"),
    ("alabanda",    "Alabanda (Carian -nda)",            "TOPONYM",     "B14"),
    ("miletos",     "Miletos (Anatolian coast)",         "TOPONYM",     "B14"),
    ("naxos",       "Naxos (Cycladic island)",           "TOPONYM",     "B14"),
    ("lemnos",      "Lemnos (Aegean island)",            "TOPONYM",     "B14"),
    ("ilios",       "Ilios / Troy",                      "TOPONYM",     "B14"),
    ("perinthos",   "Perinthos (-nthos)",                "TOPONYM",     "B14"),
    ("kuparissia",  "Kyparissia (place)",                "TOPONYM",     "B14"),
    ("kynthos",     "Mt Kynthos (Delos)",                "TOPONYM",     "B14"),
    ("lassiti",     "Lasithi (Cretan plateau)",          "TOPONYM",     "B14"),
    ("setoia",      "Setaia / Setoia (Cretan town)",     "TOPONYM",     "StB/B14"),
    ("sybrita",     "Sybrita (Cretan town)",             "TOPONYM",     "B14"),
    # ----- THEONYMS (B14 explicit) -----
    ("athena",      "goddess Athena",                    "THEONYM",     "B14"),
    ("demeter",     "goddess Demeter (Damater Doric)",   "THEONYM",     "B14"),
    ("dionysos",    "god Dionysos",                      "THEONYM",     "B14"),
    ("apollon",     "god Apollon",                       "THEONYM",     "B14"),
    ("artemis",     "goddess Artemis",                   "THEONYM",     "B14"),
    ("hermes",      "god Hermes",                        "THEONYM",     "B14"),
    ("aphrodite",   "goddess Aphrodite",                 "THEONYM",     "B14"),
    ("hephaistos",  "god Hephaistos",                    "THEONYM",     "B14"),
    ("rhea",        "goddess Rhea (mother of Zeus)",     "THEONYM",     "B14"),
    ("kybele",      "goddess Kybele (Phrygian)",         "THEONYM",     "B14"),
    ("ariadne",     "Cretan goddess Ariadne",            "THEONYM",     "B14"),
    ("pasiphae",    "Cretan queen/goddess Pasiphae",     "THEONYM",     "B14"),
    ("europe",      "Cretan goddess Europe",             "THEONYM",     "B14"),
    ("talos",       "Cretan bronze giant Talos",         "THEONYM",     "B14"),
    ("minos",       "Cretan king Minos",                 "THEONYM",     "B14"),
    ("diktynna",    "Cretan goddess of Mt Dikte",        "THEONYM",     "B14/Bur85"),
    ("eleithyia",   "goddess Eleithyia (childbirth)",    "THEONYM",     "B14"),
    ("daimon",      "spirit / divinity",                 "THEONYM",     "B14"),
    ("wanassa",     "Lady (Cypro-Cretan epithet)",       "THEONYM",     "Hesy/B14"),
    ("idaia",       "Mater Idaia (Mt Ida cult)",         "THEONYM",     "B14"),
    ("hyakinthos",  "youth/flower Hyakinthos",           "THEONYM",     "B14"),
    ("pipituna",    "Cretan goddess Pipituna (KN Fp 13)","THEONYM",     "DMic"),
    # ----- FLORA / SPICE -----
    ("kuparissos",  "cypress tree",                      "FLORA",       "B14"),
    ("elaia",       "olive tree",                        "FLORA",       "B14"),
    ("sykon",       "fig",                               "FLORA",       "B14"),
    ("sesamon",     "sesame",                            "FLORA",       "B14"),
    ("kuminon",     "cumin",                             "FLORA",       "B14"),
    ("krokos",      "saffron / crocus",                  "FLORA",       "B14"),
    ("narkissos",   "narcissus flower",                  "FLORA",       "B14"),
    ("rhodon",      "rose",                              "FLORA",       "B14"),
    ("minthe",      "mint",                              "FLORA",       "B14"),
    ("thymon",      "thyme",                             "FLORA",       "B14"),
    ("selinon",     "celery",                            "FLORA",       "B14"),
    ("kupairos",    "cyperus reed",                      "FLORA",       "B14"),
    ("anthos",      "flower",                            "FLORA",       "B14"),
    ("erebinthos",  "chickpea legume",                   "FLORA",       "B14"),
    ("terebinthos", "terebinth tree",                    "FLORA",       "B14"),
    ("phoinix",     "date palm",                         "FLORA",       "B14"),
    ("kannabis",    "hemp / cannabis",                   "FLORA",       "B14"),
    ("olivon",      "olive",                             "FLORA",       "B14"),
    # ----- MATERIAL CULTURE -----
    ("argilos",     "clay",                              "MATERIAL",    "B14"),
    ("marmaros",    "marble",                            "MATERIAL",    "B14"),
    ("khalkos",     "copper",                            "METAL",       "B14"),
    ("kassiteros", "tin",                                "METAL",       "B14"),
    ("molybdos",    "lead",                              "METAL",       "B14"),
    ("asbestos",    "asbestos / unquenchable",           "MATERIAL",    "B14"),
    ("smiris",      "emery",                             "MATERIAL",    "B14"),
    ("gypsos",      "gypsum",                            "MATERIAL",    "B14"),
    ("baptismos",   "dipping / baptism",                 "RITUAL",      "B14"),
    ("aulos",       "pipe / tube / flute",               "INSTRUMENT",  "B14/Bur85"),
    ("kithara",     "lyre",                              "INSTRUMENT",  "B14"),
    ("syringx",     "reed pipe",                         "INSTRUMENT",  "B14"),
    ("baitulos",    "sacred stone",                      "RITUAL",      "Bur85"),
    ("thyrsos",     "fennel-stalk wand",                 "RITUAL",      "Bur85"),
    ("herma",       "stone pillar",                      "RITUAL",      "B14"),
    # ----- ARCHITECTURE -----
    ("tholos",      "vault / tomb",                      "ARCH",        "F72"),
    ("megaron",     "hall",                              "ARCH",        "B14"),
    ("oikos",       "house",                             "ARCH",        "B14"),
    ("naos",        "temple",                            "ARCH",        "B14"),
    ("bomos",       "altar",                             "ARCH",        "B14"),
    ("pithos",      "storage jar",                       "VESSEL",      "B14"),
    ("krater",      "mixing bowl",                       "VESSEL",      "B14"),
    ("amphora",     "amphora",                           "VESSEL",      "B14"),
    ("depas",       "drinking cup (LinB di-pa)",         "VESSEL",      "DMic"),
    ("lekythos",    "flask",                             "VESSEL",      "B14"),
    ("kantharos",   "drinking cup",                      "VESSEL",      "B14"),
    # ----- ANIMALS / INSECTS -----
    ("melissa",     "bee",                               "FAUNA",       "B14"),
    ("chelidon",    "swallow bird",                      "FAUNA",       "B14"),
    ("dolphis",     "dolphin",                           "FAUNA",       "B14"),
    ("leon",        "lion",                              "FAUNA",       "B14"),
    ("smerinthos",  "caterpillar",                       "FAUNA",       "B14"),
    # ----- BODY PARTS -----
    ("kephale",     "head",                              "BODY",        "B14"),
    ("thalamos",    "chamber / womb",                    "BODY",        "B14"),
    ("kolpos",      "lap / breast / hollow",             "BODY",        "B14"),
    # ----- ADMIN / TITLES -----
    ("wanax",       "king / lord",                       "TITLE",       "B14/F72"),
    ("basileus",    "king",                              "TITLE",       "B14"),
    ("tyrannos",    "ruler",                             "TITLE",       "B14"),
    ("anax",        "lord",                              "TITLE",       "B14"),
    ("lawagetas",   "war-leader",                        "TITLE",       "VC73"),
    # ----- CULT VOCAB -----
    ("hieron",      "sacred",                            "CULT",        "B14"),
    ("hierax",      "priest-eagle",                      "CULT",        "B14"),
    ("paian",       "paean / cult cry",                  "CULT",        "B14"),
    ("kabeiroi",    "Kabiri cult-priests",               "CULT",        "B14"),
    ("korybantes",  "Korybantes cult-priests",           "CULT",        "B14"),
    ("kourete",     "Kouretes (Cretan armed dancers)",   "CULT",        "B14"),
    # ----- WINE / OIL -----
    ("oinos",       "wine",                              "COMM",        "B14"),
    ("elaion",      "olive oil",                         "COMM",        "B14"),
    # ----- PLACE-ELEMENTS / SUFFIXES (treat as morphemes) -----
    ("ntha",        "Pre-Greek -ntha/-nthos suffix",     "SUFFIX",      "B14"),
    ("nthos",       "Pre-Greek -nthos suffix",           "SUFFIX",      "B14"),
    ("ssos",        "Pre-Greek -ssos suffix",            "SUFFIX",      "B14"),
    ("nda",         "Carian/Pre-Greek -nda suffix",      "SUFFIX",      "B14"),
]


# =====================================================================
# 4. MYCENAEAN LinB CULT/ADMIN INVENTORY (R293 reuse, DMic Aura Jorro)
# =====================================================================
LINB: List[Tuple[str, str, str, str]] = [
    # KN THEONYMS (LinB)
    ("po-ti-ni-ja",   "Potnia (Lady)",                  "THEONYM",    "DMic II 152"),
    ("di-we",         "Zeus dat. (KN F)",               "THEONYM",    "DMic I 177"),
    ("a-ta-na",       "Athana (KN V 52)",               "THEONYM",    "DMic I 116"),
    ("di-ka-ta-jo",   "Diktaian Zeus (KN Fp)",          "THEONYM",    "DMic I 178"),
    ("e-re-u-ti-ja",  "Eleithyia (KN Gg 705)",          "THEONYM",    "DMic I 244"),
    ("pi-pi-tu-na",   "Pipituna (KN Fp 13)",            "THEONYM",    "DMic II 124"),
    ("qe-ra-si-ja",   "Qerasia (KN Fp 1)",              "THEONYM",    "DMic II 199"),
    ("pa-de",         "Pa-de (KN F-series)",            "THEONYM",    "DMic II 64"),
    ("a-sa-sa-ra",    "Asasara (KN)",                   "THEONYM",    "DMic I 134"),
    ("da-ma-te",      "Damater (Demeter, PY)",          "THEONYM",    "DMic I 162"),
    ("po-se-da-o",    "Poseidon (PY Tn 316)",           "THEONYM",    "DMic II 145"),
    ("e-ra",          "Hera (PY An 1281)",              "THEONYM",    "DMic I 235"),
    ("a-re",          "Ares (PY)",                      "THEONYM",    "DMic I 110"),
    ("di-wo-nu-so",   "Dionysos (PY)",                  "THEONYM",    "DMic I 188"),
    ("ma-na-sa",      "Manasa (PY)",                    "THEONYM",    "DMic II 175"),
    ("pa-ja-wo-ne",   "Paeon (KN V 52)",                "THEONYM",    "DMic II 65"),
    # ADMIN TITLES
    ("wa-na-ka",      "wanax / king",                   "TITLE",      "DMic II 414"),
    ("qa-si-re-u",    "gwasileus (KN Pre-Greek)",       "TITLE",      "DMic II 190"),
    ("ra-wa-ke-ta",   "lawagetas (PY Tn 316)",          "TITLE",      "DMic II 195"),
    ("ko-re-te",      "koreter",                        "TITLE",      "DMic I 385"),
    ("e-qe-ta",       "hequetas",                       "TITLE",      "DMic I 232"),
    ("te-re-ta",      "telestas",                       "TITLE",      "DMic II 343"),
    # COMMODITIES
    ("ku-pa-ro",      "kupairos (cyperus)",             "COMM",       "DMic I 404"),
    ("sa-sa-ma",      "sasama (sesame)",                "COMM",       "DMic II 274"),
    ("ku-mi-no",      "kuminon (cumin)",                "COMM",       "DMic I 401"),
    ("se-ri-no",      "selinon (celery)",               "COMM",       "DMic II 286"),
    ("ka-na-ko",      "knakos (safflower)",             "COMM",       "DMic I 318"),
    ("ki-ta-no",      "kritanos (terebinth)",           "COMM",       "DMic I 360"),
    ("e-ra-wo",       "elaiwon (olive oil)",            "COMM",       "DMic I 235"),
    ("wo-no",         "wine (oinos)",                   "COMM",       "DMic II 451"),
    ("me-ri",         "honey (meli)",                   "COMM",       "DMic II 230"),
    ("ka-ko",         "khalkos (bronze)",               "COMM",       "DMic I 313"),
    ("ka-si-te-ro",   "kassiteros (tin)",               "COMM",       "DMic I 333"),
    ("ti-ri-po",      "tripos (3-leg cauldron)",        "VESSEL",     "DMic II 358"),
    ("to-pe-za",      "torpeza (table)",                "FURN",       "DMic II 367"),
    ("ka-pa",         "karpos (fruit; matches LA KA-PA)","COMM",      "DMic I 327"),
    ("mi-ta",         "mintha (mint; matches LA MI-TA?)","COMM",      "DMic II 33"),
    ("di-pa",         "depas (cup)",                    "VESSEL",     "DMic I 173"),
    # TOPONYMS (KN)
    ("ko-no-so",      "Knossos",                        "TOPONYM",    "DMic"),
    ("pa-i-to",       "Phaistos",                       "TOPONYM",    "DMic"),
    ("tu-ri-so",      "Tylissos",                       "TOPONYM",    "DMic"),
    ("ku-do-ni-jo",   "Kydonia",                        "TOPONYM",    "DMic"),
    ("a-mi-ni-so",    "Amnisos",                        "TOPONYM",    "DMic"),
    ("su-ki-ri-ta",   "Sybritos",                       "TOPONYM",    "DMic"),
    ("ra-su-to",      "Lasythos",                       "TOPONYM",    "DMic"),
]


# =====================================================================
# 5. R319 ATTESTED ANATOLIAN-IE -> GREEK TOPONYMS (sound-law-attested)
# =====================================================================
# These are STRICT-ACCEPTED Anatolian-IE -> Greek pairs from R319.
# Format: (anat_form, greek_form, gloss, source)
ATTESTED_ANAT_GREEK: List[Tuple[str, str, str, str]] = [
    ("Wilusa",   "Wilios/Ilios",  "Troy (Hittite Wilusa -> Greek Wilios/Ilios)",        "Bry05/Mel93"),
    ("Apasa",    "Ephesos",       "Apasa -> Ephesos (Arzawa capital)",                   "Bry05/Mel93"),
    ("Lukka",    "Lykia",         "Lukka -> Lykia",                                       "Bry05/Mel03"),
    ("Karkisa",  "Karia",         "Karkisa -> Karia",                                     "Bry05"),
    ("Millawanda","Miletos",      "Millawanda -> Miletos (Mel93)",                        "Bry05/Mel93"),
    ("Apaliunas","Apollon",       "Apaliunas -> Apollon (Wilusa treaty; disputed)",       "Bry05/Mel93"),
    ("Tarsa",    "Tarsos",        "Cilician Tarsa -> Tarsos",                             "Mel93"),
    ("Adaniya",  "Adana",         "Adaniya -> Adana",                                     "Mel93"),
    ("Halpa",    "Halpa/Aleppo",  "Halpa -> Halpa/Aleppo",                                "Bry05"),
    ("Hattusa",  "Hattusa",       "Hattusa (Hittite capital, retained)",                  "Bry05"),
    ("Kanesh",   "Kanesh",        "Kanesh (Old Assyr. colony)",                           "Bry05"),
    ("Ide",      "Ide/Ida",       "Mt Ide / Mt Ida",                                      "Bry05"),
]


# =====================================================================
# 6. R290 LBA RELIGIOUS KOINE INVENTORY (Hurrian-Hittite-Mitanni)
# =====================================================================
LBA_KOINE: List[Tuple[str, str, str, str]] = [
    # THEONYMS
    ("Sharruma",   "Hurrian-Hittite young storm god",       "THEONYM",  "Mayer80"),
    ("Sarruma",    "Hurrian-Hittite Sarruma (variant)",     "THEONYM",  "Mayer80"),
    ("Teshub",     "Hurrian-Hittite storm god",             "THEONYM",  "Mayer80"),
    ("Tarhunna",   "Hittite storm god",                     "THEONYM",  "Bry05"),
    ("Tarhunzas",  "Luwian storm god",                      "THEONYM",  "Haw00"),
    ("Hebat",      "Hurrian sun goddess Hebat",             "THEONYM",  "Mayer80"),
    ("Hepatu",     "Hurrian Hepatu (Hebat variant)",        "THEONYM",  "Mayer80"),
    ("Ishara",     "Hittite Ishara goddess",                "THEONYM",  "Bry05"),
    ("Inara",      "Hittite Inara goddess",                 "THEONYM",  "Bry05"),
    ("Pirwa",      "Hittite/Anatolian Pirwa",               "THEONYM",  "Bry05"),
    ("Kamrusepa", "Hittite Kamrusepa",                      "THEONYM",  "Bry05"),
    ("Telipinu",   "Hittite Telipinu (vegetation)",         "THEONYM",  "Bry05"),
    ("Kataha",     "Hattic Kataha (mother goddess)",        "THEONYM",  "Bry05"),
    ("Hannahanna", "Hattic Hannahanna (mother goddess)",    "THEONYM",  "Bry05"),
    ("Wurushemu",  "Hattic Wurushemu (sun goddess)",        "THEONYM",  "Bry05"),
    ("Kupapa",     "Luwian Kupapa (Karkamis)",              "THEONYM",  "Haw00"),
    ("Pinikir",    "Hurrian Pinikir",                       "THEONYM",  "Mayer80"),
    ("Nupatik",    "Hurrian Nupatik",                       "THEONYM",  "Mayer80"),
    # CULT VOCAB
    ("itkalzi",    "Hurrian cleansing-ritual",              "CULT",     "Mayer80"),
    ("ambassi",    "Hurrian-Hittite atonement",             "CULT",     "Mayer80"),
    ("keldi",      "Hurrian well-being",                    "CULT",     "Mayer80"),
    ("huwasi",     "Hittite cult-stone",                    "CULT",     "Bry05"),
    ("hupita",     "Hittite priest",                        "CULT",     "Bry05"),
]


# =====================================================================
# 7. R317 PHILOLOGY STATUS REFERENCE
# =====================================================================
# Per-syllabogram correspondence pattern from R317.
# A LinA syllabogram is CONSISTENT if its dominant correspondence to
# Anatolian-area is >=70% across cognate pairs.  Otherwise INCONSISTENT.
# (R317 result: 9 / 23 syllabograms consistent = 39%; FAIL overall.)
R317_SYLLABOGRAM_CONSISTENT: Set[str] = {
    "JA", "RA", "ME", "WA", "KA", "KI", "TE", "DI", "A",
    # plus singleton-only (uniquely-mapped) syllabograms
    "DE", "DU", "NU", "PI", "PU", "RU", "SI", "TI", "TO", "WI",
}

# R317 INCONSISTENT (multi-valued mapping with dominant <70%)
R317_SYLLABOGRAM_INCONSISTENT: Set[str] = {
    "NI", "MA", "NA", "KU", "SU", "TU", "PA", "I", "U",
    "RI", "SA", "DA", "TA", "RE",
}


def phil_consistency_status(lina_token: str) -> str:
    """Per R317 sound-correspondence consistency: classify the LinA
    token by aggregating its syllabograms.  Returns:
      PASS    = all syllabograms are R317-CONSISTENT
      PARTIAL = mixed (some CONSISTENT, some INCONSISTENT)
      FAIL    = majority INCONSISTENT
      UNKNOWN = no testable syllabograms

    NOTE: this is the R317 per-token rollup; R317 itself had FAIL at
    the LinA-Anatolian inventory level, but individual tokens can be
    composed entirely of CONSISTENT syllabograms.
    """
    sylls = [re.sub(r"[0-9]+$", "", s).upper()
             for s in lina_token.split("-") if s]
    sylls = [s for s in sylls if s]
    cons = sum(1 for s in sylls if s in R317_SYLLABOGRAM_CONSISTENT)
    incons = sum(1 for s in sylls if s in R317_SYLLABOGRAM_INCONSISTENT)
    total = cons + incons
    if total == 0:
        return "UNKNOWN"
    if incons == 0:
        return "PASS"
    if cons == 0:
        return "FAIL"
    if cons >= 2 * incons:
        return "PASS"
    if incons >= 2 * cons:
        return "FAIL"
    return "PARTIAL"


# =====================================================================
# 8. SEMANTIC ROLE MATCH (does proposed meaning fit attested context?)
# =====================================================================
# LinA roles (libation/admin) vs target roles (Pre-Greek/LinB/Anat/Koine).
# We define a compatibility matrix.
LINA_ROLE_COMPATIBILITY: Dict[str, Set[str]] = {
    "HEADER":       {"CULT", "RITUAL", "THEONYM"},       # opener invokes deity
    "THEONYM":      {"THEONYM"},                          # divine name
    "TOP_LIB":      {"TOPONYM"},                          # libation toponym
    "TOPONYM":      {"TOPONYM"},                          # toponym (admin)
    "CULT_VERB":    {"CULT", "RITUAL"},                   # ritual verb
    "APPELL":       {"THEONYM", "CULT", "RITUAL"},        # epithet / unclassified
    "ADMIN_FILLER": {"ADMIN", "TITLE", "COMM"},           # chancery filler
    "COMM":         {"COMM", "FLORA", "FAUNA", "VESSEL",
                     "MATERIAL", "METAL"},                # commodity
    "PN":           {"THEONYM", "TITLE"},                 # personal name
    "ADM_VOC":      {"ADMIN", "TITLE", "COMM", "TOPONYM"},
}


def semantic_compatible(lina_role: str, target_role: str) -> bool:
    return target_role in LINA_ROLE_COMPATIBILITY.get(lina_role, set())


# =====================================================================
# 9. TIER ASSIGNMENT (R317 + skeleton + semantic role)
# =====================================================================
def tier(kind: str, phil_status: str, sem_match: bool) -> str:
    """
    TIER 1 = DIRECT/INFIX skeleton + PASS philology + semantic match
    TIER 2 = DIRECT/INFIX skeleton with one criterion partial/missing
           = OR SHARED-STEM + PASS philology + semantic match
    TIER 3 = skeleton-only (SHARED-STEM/DRIFT) without backing,
             or any STRONG with both philology FAIL and no sem match.
    """
    if kind in STRONG_KINDS:
        if phil_status == "PASS" and sem_match:
            return "TIER 1"
        if phil_status == "FAIL" and not sem_match:
            return "TIER 3"
        return "TIER 2"
    if kind == "SHARED-STEM" and phil_status == "PASS" and sem_match:
        return "TIER 2"
    if kind in ("SHARED-STEM", "DRIFT", "DIRECT-LO", "DRIFT-LO"):
        return "TIER 3"
    return "TIER 3"


# =====================================================================
# 10. CORE MATCH FUNCTION
# =====================================================================
def best_match_in_inventory(
    lina_tok: str,
    inv: List[Tuple[str, str, str, str]],
    min_len: int = 3,
) -> Tuple[Optional[Tuple[str, str, str, str]], str]:
    """Find best match for lina_tok against the given inventory.
    Returns (best_entry, kind).  best_entry is None if no match found
    or skel too short to test."""
    src_skel = skeleton(lina_tok)
    if not src_skel:
        return None, "NONE"
    best_kind = "NONE"
    best_entry: Optional[Tuple[str, str, str, str]] = None
    for entry in inv:
        tgt_skel = skeleton(entry[0])
        if not tgt_skel:
            continue
        k = classify_match(src_skel, tgt_skel, min_len)
        if priority(k) > priority(best_kind):
            best_kind = k
            best_entry = entry
            if best_kind == "DIRECT":
                # but keep looking for an even more semantically-relevant
                # DIRECT hit -- but no: priority break on DIRECT
                break
    return best_entry, best_kind


def all_matches_in_inventory(
    lina_tok: str,
    inv: List[Tuple[str, str, str, str]],
    min_len: int = 3,
    keep_kinds: Optional[Set[str]] = None,
) -> List[Tuple[Tuple[str, str, str, str], str]]:
    """Return ALL matches (kind in keep_kinds) sorted by priority."""
    if keep_kinds is None:
        keep_kinds = STRONG_KINDS | {"SHARED-STEM"}
    src_skel = skeleton(lina_tok)
    if not src_skel:
        return []
    out: List[Tuple[Tuple[str, str, str, str], str]] = []
    for entry in inv:
        tgt_skel = skeleton(entry[0])
        if not tgt_skel:
            continue
        k = classify_match(src_skel, tgt_skel, min_len)
        if k in keep_kinds:
            out.append((entry, k))
    out.sort(key=lambda x: -priority(x[1]))
    return out


# =====================================================================
# 11. MAIN ANALYSIS
# =====================================================================
def build_candidates():
    """
    For each LinA token, compute best matches across:
      (1) Pre-Greek inventory (PG)
      (2) LinB cult/admin inventory (LB)
      (3) Anat->Greek attested (AG)
      (4) LBA koine (KO)
    Return per-token candidates and tier assignment.
    """
    per_token: List[Dict] = []
    for lina_tok, lina_role, lina_ctx, lina_src in LINA_INVENTORY:
        rec: Dict = {
            "lina":     lina_tok,
            "role":     lina_role,
            "context":  lina_ctx,
            "src":      lina_src,
            "skel":     skeleton(lina_tok),
            "phil":     phil_consistency_status(lina_tok),
        }
        # ---- Pre-Greek ----
        pg, pg_k = best_match_in_inventory(lina_tok, PREGREEK)
        rec["pg"] = pg
        rec["pg_kind"] = pg_k
        # ---- LinB ----
        lb, lb_k = best_match_in_inventory(lina_tok, LINB)
        rec["lb"] = lb
        rec["lb_kind"] = lb_k
        # ---- R319 attested Anat-Greek ----
        # Match LinA against BOTH anat and greek forms; prefer greek if found
        ag_anat = [(a, b, c, d) for a, b, c, d in ATTESTED_ANAT_GREEK]
        ag_greek_inv = [(b, b, c, d) for a, b, c, d in ATTESTED_ANAT_GREEK]
        ag1, ag1_k = best_match_in_inventory(lina_tok, ag_anat)
        ag2, ag2_k = best_match_in_inventory(lina_tok, ag_greek_inv)
        if priority(ag2_k) >= priority(ag1_k):
            rec["ag"] = ag2
            rec["ag_kind"] = ag2_k
        else:
            rec["ag"] = ag1
            rec["ag_kind"] = ag1_k
        # ---- LBA koine ----
        ko, ko_k = best_match_in_inventory(lina_tok, LBA_KOINE)
        rec["ko"] = ko
        rec["ko_kind"] = ko_k

        # Aggregate: pick the best single candidate across all 4.
        # Preference order: PG > LB > AG > KO (Pre-Greek is most-defensible
        # given R317 FAIL for LinA-Anatolian and R306 +31.7pp Cretan PG)
        best_corpus = None
        best_entry = None
        best_kind = "NONE"
        for corpus, entry, k in (
            ("PG", pg, pg_k), ("LB", lb, lb_k),
            ("AG", rec["ag"], rec["ag_kind"]), ("KO", ko, ko_k),
        ):
            if entry is None:
                continue
            if priority(k) > priority(best_kind):
                best_kind = k
                best_entry = entry
                best_corpus = corpus
        rec["best_corpus"] = best_corpus
        rec["best_entry"] = best_entry
        rec["best_kind"] = best_kind

        # Tier assignment using best candidate
        if best_entry is None:
            rec["tier"] = "TIER 3"  # no candidate
            rec["sem_match"] = False
        else:
            target_role = best_entry[2]
            rec["sem_match"] = semantic_compatible(lina_role, target_role)
            rec["tier"] = tier(best_kind, rec["phil"], rec["sem_match"])

        per_token.append(rec)

    return per_token


# =====================================================================
# 12. STATISTICS HELPERS
# =====================================================================
def chisq_independence(table: List[List[int]]) -> Tuple[float, int, float]:
    rows = len(table)
    cols = len(table[0]) if rows else 0
    row_tot = [sum(r) for r in table]
    col_tot = [sum(table[r][c] for r in range(rows)) for c in range(cols)]
    grand = sum(row_tot)
    chi2 = 0.0
    for r in range(rows):
        for c in range(cols):
            exp = row_tot[r] * col_tot[c] / grand if grand else 0
            if exp > 0:
                chi2 += (table[r][c] - exp) ** 2 / exp
    dof = (rows - 1) * (cols - 1)
    if dof <= 0 or chi2 <= 0:
        return chi2, dof, 1.0
    x = chi2 / dof
    h = 2.0 / (9.0 * dof)
    z = (x ** (1.0 / 3.0) - (1.0 - h)) / math.sqrt(h)
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return chi2, dof, p


def fmt_pct(x: float) -> str:
    return f"{100 * x:5.1f}%"


# =====================================================================
# 13. REPORT
# =====================================================================
def build_report():
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78
    sub = "-" * 78

    per_token = build_candidates()

    add(bar)
    add("R328 -- COMPREHENSIVE LinA TOKEN -> PRE-GREEK LEXICON")
    add("        CANDIDATE SCAN")
    add(bar)
    add("")
    add("Goal: generate the strongest defensible candidate set of LinA")
    add("      token -> meaning proposals.  HONEST CANDIDATE GENERATION,")
    add("      not decipherment.  Every candidate flagged with R317")
    add("      philological-consistency status.")
    add("")
    add("Inventories:")
    add(f"  LinA tokens (libation {len(LIBATION_TOKENS)} + admin {len(ADMIN_TOKENS)} + ")
    add(f"               topo {len(EXTRA_TOPONYMS)}, de-duped) :  {len(LINA_INVENTORY)}")
    add(f"  Pre-Greek (Beekes 2010/2014 EDG + Furnee 1972)    :  {len(PREGREEK)}")
    add(f"  Mycenaean LinB cult/admin (DMic Aura Jorro)       :  {len(LINB)}")
    add(f"  R319 Anatolian -> Greek attested toponyms         :  {len(ATTESTED_ANAT_GREEK)}")
    add(f"  R290 LBA religious koine (Hurr-Hitt-Mitanni)      :  {len(LBA_KOINE)}")
    add("")
    add("Method: R273 SYMMETRIC matcher (min_skel_len=3 on BOTH sides).")
    add("       DIRECT > INFIX > INFIX-REV > SHARED-STEM(>=3) > DRIFT(>=2)")
    add("       Tier = function(kind, R317-philology, semantic-role-match)")
    add("")
    add("Tier definitions:")
    add("  TIER 1 = STRONG candidate")
    add("    - DIRECT/INFIX skeleton + PASS philology + semantic match")
    add("  TIER 2 = PARTIAL candidate")
    add("    - DIRECT/INFIX skeleton + one criterion partial/missing")
    add("    - OR SHARED-STEM + PASS philology + semantic match")
    add("  TIER 3 = SPECULATIVE")
    add("    - skeleton-only with no philological backing")
    add("")

    # ---- Per-token table ----
    add(bar)
    add("1.  PER-TOKEN BEST CANDIDATE (across 4 reference inventories)")
    add(bar)
    add("")
    add(f"  {'LinA':<22s} {'role':<13s} {'skel':<8s} {'phil':<7s}  "
        f"{'kind':<11s} {'corpus':<6s} {'target':<22s} {'tier':<7s}")
    add("  " + "-" * 96)
    for rec in per_token:
        lina = rec["lina"]
        role = rec["role"]
        sk = rec["skel"]
        phil = rec["phil"]
        kind = rec["best_kind"]
        corpus = rec["best_corpus"] or "-"
        if rec["best_entry"] is not None:
            tgt = rec["best_entry"][0]
        else:
            tgt = "(no match)"
        t = rec["tier"]
        add(f"  {lina:<22s} {role:<13s} {sk:<8s} {phil:<7s}  "
            f"{kind:<11s} {corpus:<6s} {tgt:<22s} {t:<7s}")
    add("")

    # ---- TIER 1 deep dive ----
    add(bar)
    add("2.  TIER 1 CANDIDATES (STRONG -- best-defended)")
    add(bar)
    add("")
    tier1 = [r for r in per_token if r["tier"] == "TIER 1"]
    if not tier1:
        add("  (no TIER 1 candidates -- all proposals require")
        add("   philological discipline to qualify)")
    else:
        add(f"  N = {len(tier1)} TIER-1 candidates")
        add("")
        for rec in tier1:
            lina = rec["lina"]
            tgt = rec["best_entry"][0]
            gloss = rec["best_entry"][1]
            t_role = rec["best_entry"][2]
            t_src = rec["best_entry"][3]
            add(f"  {lina} -> {tgt}")
            add(f"    LinA context : {rec['context']}")
            add(f"    LinA role    : {rec['role']}  (skel {rec['skel']})")
            add(f"    Target gloss : {gloss}")
            add(f"    Target role  : {t_role}")
            add(f"    Skeleton kind: {rec['best_kind']}  (target skel: "
                f"{skeleton(tgt)})")
            add(f"    Corpus       : {rec['best_corpus']} ({t_src})")
            add(f"    R317 philol. : {rec['phil']}  (per-syllabogram "
                f"consistency)")
            add(f"    Semantic fit : {rec['sem_match']}")
            # Cross-inventory corroboration
            sup: List[str] = []
            for corpus in ("pg", "lb", "ag", "ko"):
                k = rec[f"{corpus}_kind"]
                if k in STRONG_KINDS and rec[corpus] is not None:
                    sup.append(f"{corpus.upper()}:{rec[corpus][0]}({k})")
            if len(sup) > 1:
                add(f"    Cross-corp.  : {', '.join(sup)}")
            add("")

    # ---- TIER 2 ----
    add(bar)
    add("3.  TIER 2 CANDIDATES (PARTIAL -- one criterion soft)")
    add(bar)
    add("")
    tier2 = [r for r in per_token if r["tier"] == "TIER 2"]
    add(f"  N = {len(tier2)} TIER-2 candidates")
    add("")
    add(f"  {'LinA':<22s} {'target':<22s} {'kind':<11s} {'phil':<7s} "
        f"{'sem?':<5s} {'corpus':<6s}")
    add("  " + sub[:74])
    for rec in tier2:
        tgt = rec["best_entry"][0] if rec["best_entry"] else "-"
        add(f"  {rec['lina']:<22s} {tgt:<22s} {rec['best_kind']:<11s} "
            f"{rec['phil']:<7s} {str(rec['sem_match']):<5s} "
            f"{rec['best_corpus'] or '-':<6s}")
    add("")
    # Explanation per token for TIER 2 (brief)
    add("  Per-token rationale (top 10 TIER-2):")
    for rec in tier2[:10]:
        if rec["best_entry"] is None:
            continue
        reasons = []
        if rec["phil"] != "PASS":
            reasons.append(f"phil={rec['phil']}")
        if not rec["sem_match"]:
            reasons.append("sem-mismatch")
        if rec["best_kind"] == "SHARED-STEM":
            reasons.append("skel=shared-stem")
        if not reasons:
            reasons = ["STRONG-skel + soft-phil/sem"]
        add(f"    {rec['lina']:<22s} -> {rec['best_entry'][0]:<22s} "
            f"({', '.join(reasons)})")
    add("")

    # ---- TIER 3 summary ----
    add(bar)
    add("4.  TIER 3 CANDIDATES (SPECULATIVE -- skeleton-only or no match)")
    add(bar)
    add("")
    tier3 = [r for r in per_token if r["tier"] == "TIER 3"]
    no_match = [r for r in tier3 if r["best_entry"] is None]
    weak_match = [r for r in tier3 if r["best_entry"] is not None]
    add(f"  N = {len(tier3)} TIER-3 candidates total")
    add(f"    no-match (no candidate found)        : {len(no_match)}")
    add(f"    weak-match (skeleton-only, no phil)  : {len(weak_match)}")
    add("")
    add(f"  Examples of skeleton-only TIER-3 (top 15):")
    add(f"  {'LinA':<22s} {'target':<22s} {'kind':<11s} {'phil':<7s} "
        f"{'corpus':<6s}")
    add("  " + sub[:74])
    for rec in weak_match[:15]:
        tgt = rec["best_entry"][0]
        add(f"  {rec['lina']:<22s} {tgt:<22s} {rec['best_kind']:<11s} "
            f"{rec['phil']:<7s} {rec['best_corpus']:<6s}")
    add("")
    add(f"  No-match LinA tokens (no skeleton-3+ candidate at all): "
        f"{len(no_match)}")
    if no_match:
        no_match_str = ", ".join(r["lina"] for r in no_match[:25])
        add(f"    {no_match_str}")
        if len(no_match) > 25:
            add(f"    (... and {len(no_match) - 25} more)")
    add("")

    # ---- Per-category breakdown ----
    add(bar)
    add("5.  PER-LinA-ROLE BREAKDOWN")
    add(bar)
    add("")
    by_role: Dict[str, List[Dict]] = defaultdict(list)
    for r in per_token:
        by_role[r["role"]].append(r)
    add(f"  {'role':<14s} {'N':>3s}  {'TIER 1':>7s} {'TIER 2':>7s} "
        f"{'TIER 3':>7s}  {'%T1':>5s}  {'%T1+T2':>7s}")
    add("  " + sub[:70])
    for role in ("HEADER", "THEONYM", "TOP_LIB", "TOPONYM", "CULT_VERB",
                 "APPELL", "ADMIN_FILLER", "COMM", "PN", "ADM_VOC"):
        rows = by_role.get(role, [])
        n = len(rows)
        if n == 0:
            continue
        t1 = sum(1 for r in rows if r["tier"] == "TIER 1")
        t2 = sum(1 for r in rows if r["tier"] == "TIER 2")
        t3 = sum(1 for r in rows if r["tier"] == "TIER 3")
        p1 = t1 / n if n else 0.0
        p12 = (t1 + t2) / n if n else 0.0
        add(f"  {role:<14s} {n:>3d}  {t1:>7d} {t2:>7d} {t3:>7d}  "
            f"{fmt_pct(p1):>5s}  {fmt_pct(p12):>7s}")
    add("")

    # ---- Per-corpus tier distribution ----
    add(bar)
    add("6.  PER-REFERENCE-CORPUS BEST-MATCH TIER")
    add(bar)
    add("")
    by_corpus: Dict[str, List[Dict]] = defaultdict(list)
    for r in per_token:
        if r["best_corpus"]:
            by_corpus[r["best_corpus"]].append(r)
    add("  PG = Pre-Greek (Beekes/Furnee)")
    add("  LB = Mycenaean LinB (DMic)")
    add("  AG = R319 Anat-Greek attested")
    add("  KO = R290 LBA religious koine")
    add("")
    add(f"  {'corpus':<6s} {'N':>3s}  {'TIER 1':>7s} {'TIER 2':>7s} "
        f"{'TIER 3':>7s}  {'%T1':>5s}")
    add("  " + sub[:50])
    for corpus in ("PG", "LB", "AG", "KO"):
        rows = by_corpus.get(corpus, [])
        n = len(rows)
        if n == 0:
            add(f"  {corpus:<6s} {n:>3d}  {0:>7d} {0:>7d} {0:>7d}  "
                f"{fmt_pct(0):>5s}")
            continue
        t1 = sum(1 for r in rows if r["tier"] == "TIER 1")
        t2 = sum(1 for r in rows if r["tier"] == "TIER 2")
        t3 = sum(1 for r in rows if r["tier"] == "TIER 3")
        p1 = t1 / n if n else 0.0
        add(f"  {corpus:<6s} {n:>3d}  {t1:>7d} {t2:>7d} {t3:>7d}  "
            f"{fmt_pct(p1):>5s}")
    add("")

    # ---- Aggregate stats ----
    add(bar)
    add("7.  AGGREGATE STATISTICS")
    add(bar)
    add("")
    N = len(per_token)
    t1 = sum(1 for r in per_token if r["tier"] == "TIER 1")
    t2 = sum(1 for r in per_token if r["tier"] == "TIER 2")
    t3 = sum(1 for r in per_token if r["tier"] == "TIER 3")
    add(f"  Total LinA tokens scanned     : {N}")
    add(f"  TIER 1 (STRONG)               : {t1:>3d}  ({fmt_pct(t1/N)})")
    add(f"  TIER 2 (PARTIAL)              : {t2:>3d}  ({fmt_pct(t2/N)})")
    add(f"  TIER 3 (SPECULATIVE)          : {t3:>3d}  ({fmt_pct(t3/N)})")
    add("")
    # Philology distribution
    phil_pass = sum(1 for r in per_token if r["phil"] == "PASS")
    phil_partial = sum(1 for r in per_token if r["phil"] == "PARTIAL")
    phil_fail = sum(1 for r in per_token if r["phil"] == "FAIL")
    phil_unk = sum(1 for r in per_token if r["phil"] == "UNKNOWN")
    add("  R317 per-syllabogram philology distribution:")
    add(f"    PASS    : {phil_pass:>3d} ({fmt_pct(phil_pass/N)})")
    add(f"    PARTIAL : {phil_partial:>3d} ({fmt_pct(phil_partial/N)})")
    add(f"    FAIL    : {phil_fail:>3d} ({fmt_pct(phil_fail/N)})")
    add(f"    UNKNOWN : {phil_unk:>3d} ({fmt_pct(phil_unk/N)})")
    add("")

    # ---- Specific candidates required by task ----
    add(bar)
    add("8.  SPECIFIC TASK-LISTED CANDIDATES")
    add(bar)
    add("")
    SPECIFIC = [
        ("DA-MA-TE",      "Demeter / Damater (LinB da-ma-te attested)"),
        ("I-DA-MA-TE",    "Idaian Mater (Mt Ida cult)"),
        ("JA-DI-KI-TE",   "Diktynna (Cretan goddess of Mt Dikte)"),
        ("KU-PA-NU",      "Kybele? (Phrygian mother-goddess)"),
        ("A-SA-SA-RA-ME", "Wanassa (Lady; Hesychius)"),
        ("I-PI-NA-MA",    "Idaian Mother header element?"),
        ("DI-PA",         "dipa 'cup' (LinB-attested)"),
        ("KA-PA",         "kapa 'weighing measure'"),
        ("DA-RO-PA-WA",   "?"),
    ]
    add("  task-listed LinA token -> proposed meaning")
    add("")
    by_lina = {r["lina"]: r for r in per_token}
    for lina, prop in SPECIFIC:
        rec = by_lina.get(lina)
        if rec is None:
            # not in our inventory; manually evaluate
            sk = skeleton(lina)
            add(f"  {lina:<14s} (proposed: {prop})")
            add(f"    skel = {sk} ; NOT in current inventory")
            add(f"    R317 philology = {phil_consistency_status(lina)}")
            # Try matches against PG/LB
            for corp_name, inv in (("PG", PREGREEK), ("LB", LINB),
                                    ("AG (Greek)", [(b, b, c, d) for a, b, c, d in ATTESTED_ANAT_GREEK]),
                                    ("KO", LBA_KOINE)):
                m, k = best_match_in_inventory(lina, inv)
                if m and k in STRONG_KINDS:
                    add(f"    {corp_name}: {lina} ~ {m[0]} ({k}) -- '{m[1]}'")
            add("")
            continue

        add(f"  {lina:<14s} (proposed: {prop})")
        add(f"    skel = {rec['skel']}")
        add(f"    R317 philology    = {rec['phil']}")
        # PG match
        if rec["pg"] is not None and rec["pg_kind"] in (STRONG_KINDS | {"SHARED-STEM"}):
            add(f"    PG match : {rec['pg'][0]} ({rec['pg_kind']}) -- '{rec['pg'][1]}'")
        else:
            add(f"    PG match : (no match >=3-consonant skel)")
        # LB match
        if rec["lb"] is not None and rec["lb_kind"] in (STRONG_KINDS | {"SHARED-STEM"}):
            add(f"    LB match : {rec['lb'][0]} ({rec['lb_kind']}) -- '{rec['lb'][1]}'")
        else:
            add(f"    LB match : (no match >=3-consonant skel)")
        # AG match
        if rec["ag"] is not None and rec["ag_kind"] in (STRONG_KINDS | {"SHARED-STEM"}):
            add(f"    AG match : {rec['ag'][0]} ({rec['ag_kind']}) -- '{rec['ag'][1]}'")
        # KO match
        if rec["ko"] is not None and rec["ko_kind"] in (STRONG_KINDS | {"SHARED-STEM"}):
            add(f"    KO match : {rec['ko'][0]} ({rec['ko_kind']}) -- '{rec['ko'][1]}'")
        # Verdict
        add(f"    TIER     : {rec['tier']}")
        add("")
    add("")

    # ---- TIER 1 + TIER 2 listing for thematic synthesis ----
    add(bar)
    add("9.  STRONGEST CANDIDATES BY ROLE  (TIER 1 + TIER 2 only)")
    add(bar)
    add("")
    role_groups = ("THEONYM", "TOP_LIB", "TOPONYM", "HEADER",
                   "CULT_VERB", "APPELL", "COMM", "ADMIN_FILLER",
                   "ADM_VOC", "PN")
    for role in role_groups:
        rows = [r for r in per_token
                if r["role"] == role and r["tier"] in ("TIER 1", "TIER 2")]
        if not rows:
            continue
        add(f"  -- {role} ({len(rows)} candidates) --")
        for rec in rows:
            if rec["best_entry"] is None:
                continue
            tgt = rec["best_entry"][0]
            gloss = rec["best_entry"][1]
            add(f"    [{rec['tier']}] {rec['lina']:<22s} -> "
                f"{tgt} ({rec['best_corpus']}) -- '{gloss}'")
        add("")

    # ---- Comparison to R257 / R263 ----
    add(bar)
    add("10. COMPARISON TO R257 / R263 CANDIDATE SETS")
    add(bar)
    add("")
    add("R257 (libation interpretatio-graeca, 51 tokens):")
    add("  Original STRONG matches (matcher + conservative overrides):")
    add("    JA-DI-KI-TE -> Diktynna   (Cretan goddess of Mt Dikte)")
    add("    DA-MA-TE    -> Damater    (Demeter)")
    add("    I-DA-MA-TE  -> Idaian Mater  (Mater Idaia)")
    add("    I-DA / I-DA-A -> Ide / Idaia (Mt Ida / adjective)")
    add("    KU-NI-SU    -> Knossos    (toponym)")
    add("    PA-I-TO     -> Phaistos   (toponym)")
    add("")
    add("R317 discipline (per-syllabogram consistency) downgrades:")
    add("  Cognate set FAILS at 39% syllabogram-level consistency.")
    add("  Many R263 Anat-LinA pairs lose to skeleton-only status.")
    add("")
    add("R328 RESULT under R273 symmetric + R317 philology + sem-match:")
    add(f"  TIER 1 count        : {t1}  (= STRONG survivors)")
    add(f"  TIER 1 fraction     : {fmt_pct(t1/N)}")
    add(f"  TIER 1+2 fraction   : {fmt_pct((t1+t2)/N)}")
    add("")
    add("Comparison row-by-row (R257 STRONG -> R328 tier):")
    r257_strong = ["JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE", "DA-MA-TE",
                   "I-DA-MA-TE", "I-DA", "I-DA-A", "KU-NI-SU", "PA-I-TO"]
    add(f"  {'LinA':<18s} {'R257':<8s}  R328")
    add("  " + sub[:60])
    for tok in r257_strong:
        rec = by_lina.get(tok)
        if rec is None:
            add(f"  {tok:<18s} {'STRONG':<8s}  (not in R328 inventory)")
            continue
        if rec["best_entry"] is not None:
            tgt = rec["best_entry"][0]
            corpus = rec["best_corpus"]
            add(f"  {tok:<18s} {'STRONG':<8s}  "
                f"{rec['tier']} -> {tgt} ({corpus})")
        else:
            add(f"  {tok:<18s} {'STRONG':<8s}  TIER 3 (no candidate)")
    add("")

    # ---- Verdict ----
    add(bar)
    add("11. VERDICT")
    add(bar)
    add("")
    if t1 == 0:
        verdict = "ZERO TIER-1 (no candidate survives all 3 criteria)"
    elif t1 <= 5:
        verdict = f"VERY SMALL TIER-1 (N={t1}; rare set)"
    elif t1 <= 10:
        verdict = f"SMALL TIER-1 (N={t1}; expected sparse-survival)"
    else:
        verdict = f"MODERATE TIER-1 (N={t1}; richer than expected)"
    add(f"  Result: {verdict}")
    add("")
    add("Interpretation")
    add("--------------")
    add("  Even under R273 symmetric + R317 philology + sem-role-match,")
    add(f"  ONLY {t1} of {N} LinA tokens survive all three criteria.")
    add("  This is HONEST: LinA is undeciphered, and any 'translation'")
    add("  candidate that passes all three filters is unusually robust.")
    add("")
    add("  The TIER-1 candidates (if any) are the MOST-DEFENSIBLE")
    add("  LinA -> meaning proposals at this point in the project. They")
    add("  do NOT constitute decipherment; they are skeleton+philology+")
    add("  semantic-role triangulated candidates.")
    add("")
    add("  The remaining tokens stay TIER 2 (one criterion soft) or")
    add("  TIER 3 (skeleton-only or no candidate).  This is the honest")
    add("  state of the field, not a failure.")
    add("")

    # ---- Caveats ----
    add(bar)
    add("12. CAVEATS (HONESTLY STATED)")
    add(bar)
    add("")
    add(" 1. LinA is UNDECIPHERED.  Phonetic readings of syllabograms are")
    add("    inferred from LinB sign overlap (~70 shared signs).  Unshared")
    add("    signs remain hypothetical reads (e.g., *301, *56, *305).")
    add("")
    add(" 2. Skeleton matching is a coarse phonotactic heuristic.  Even")
    add("    DIRECT skeleton-equality at 3+ consonants does not prove")
    add("    cognacy.  Pre-Greek is a HETEROGENEOUS substrate inventory")
    add("    drawn from Beekes 2010, which itself triangulates from")
    add("    Greek-attested substrate words.  Some Beekes Pre-Greek may")
    add("    itself be loan from Anatolian-IE or other sources.")
    add("")
    add(" 3. R317 per-syllabogram consistency PASS at the per-token level")
    add("    does NOT prove the proposed cognate is genuine.  It only")
    add("    removes one obvious disqualifier (multi-valued correspondence)")
    add("")
    add(" 4. The semantic role match is heuristic: 'THEONYM' role in LinA")
    add("    formula slot does not prove the meaning is divine.  Many")
    add("    libation slots are unanalyzed.")
    add("")
    add(" 5. Pre-Greek inventory N=" + str(len(PREGREEK)) + " is INCOMPLETE.")
    add("    Beekes 2010 EDG has ~1100 Pre-Greek-flagged lemmata; we use a")
    add("    curated subset weighted toward cult/material-culture/toponym.")
    add("    Additions may upgrade or downgrade individual candidates.")
    add("")
    add(" 6. R319 INSULATION PRINCIPLE: R251 substratum-loss chain")
    add("    operates on Anatolian-IE -> Greek sound laws.  R328's TIER")
    add("    classification does NOT propagate to or from the chain")
    add("    validation; chain stands independently.")
    add("")
    add(" 7. None of these candidates is a DECIPHERMENT.  Decipherment")
    add("    requires reading whole inscriptions and demonstrating")
    add("    morphological / syntactic regularity.  These are token-level")
    add("    semantic proposals, suitably hedged.")
    add("")

    add(bar)
    add("END R328")
    add(bar)

    return "\n".join(lines), per_token


def main():
    report, per_token = build_report()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # Print TIER 1 summary
    t1 = [r for r in per_token if r["tier"] == "TIER 1"]
    print(f"TIER 1 candidates: {len(t1)}")
    for rec in t1:
        if rec["best_entry"] is not None:
            print(f"  {rec['lina']:<22s} -> {rec['best_entry'][0]:<22s} "
                  f"({rec['best_corpus']}, {rec['best_kind']})")
    # Aggregate summary
    N = len(per_token)
    t1c = len(t1)
    t2c = sum(1 for r in per_token if r["tier"] == "TIER 2")
    t3c = sum(1 for r in per_token if r["tier"] == "TIER 3")
    print(f"N = {N};  TIER 1 = {t1c} ({100*t1c/N:.1f}%),  "
          f"TIER 2 = {t2c} ({100*t2c/N:.1f}%),  "
          f"TIER 3 = {t3c} ({100*t3c/N:.1f}%)")


if __name__ == "__main__":
    main()
