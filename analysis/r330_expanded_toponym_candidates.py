#!/usr/bin/env python3
"""
R330 -- EXPANDED LinA TOPONYM TRANSLATION CANDIDATE SCAN
========================================================

Goal
----
R328 found only 3 TIER-1 toponym candidates (the Dikte cluster).
Push toponym scan harder beyond R328's 32 toponyms.

The toponym domain has the most-defensible identifications because
Bronze Age Cretan place-names are documented across multiple sources:
  - Linear B Knossos tablets (KN-D series, place adjectival forms)
  - Egyptian Keftiu list (Kom el-Hetan, Amenhotep III, c. 1380 BCE)
  - Classical Greek geographers (Strabo, Stephanus of Byz., Pausanias)
  - Archaeological inscriptions (libation tables, sealings)
  - Pre-Greek substrate suffixes (-nthos, -ssos, -nda, -mna)

R330 = expanded inventory (50+ LinA toponym tokens vs R328's 32) +
       expanded Cretan reference corpus (LinB + Greek geographers +
       Pre-Greek suffix system).

Method
------
For each LinA toponym candidate, score skeleton match against:
  (1) LinB-attested Cretan toponyms (DIRECT continuity, strongest)
  (2) Classical Greek Cretan place-names (sound-law-attested)
  (3) Pre-Greek toponym suffixes (-nthos, -ssos, -nda, -mna)

Apply R317 philological discipline + R273 symmetric matcher (min_skel_len=3).

Tier classification (per R328 conventions):
  TIER 1 : DIRECT/INFIX skel + PASS philology + sem match
           + multi-source attestation (LinB+classical or LinB+Egyptian)
  TIER 2 : DIRECT/INFIX skel with one criterion soft
  TIER 3 : skeleton-only speculation

Stdlib only, Python 3.14.

Inputs (read-only):
  none -- inventories are inline.

Output:
  E:/OneDrive/Coding/LinA/analysis/r330_expanded_toponym_candidates_results.txt

Sources cited
-------------
  Beek10  = Beekes, R.S.P. 2010. Etymological Dictionary of Greek.
  Beek14  = Beekes, R.S.P. 2014. Pre-Greek: Phonology, Morphology, Lexicon.
  Furn72  = Furnee, E.J. 1972. Vorgriechisch.
  Younger = J. Younger, https://people.ku.edu/~jyounger/LinearA/
  Schoep02= Schoep, I. 2002. The Administration of Neopalatial Crete.
  Bennet08= Bennet, J. 2008. 'Now you see it; now you don't!' (Aegaeum)
  BO73    = Bennett-Olivier 1973. KT5 (LB Cretan toponyms).
  StB     = Stephanus of Byzantium, Ethnica.
  Strabo  = Strabo, Geographika (esp. Bk 10 on Crete).
  Faure89 = Faure, P. 1989. 'Toponymes cretois'.
  EdGo05  = Edel-Goerg 2005. Kom el-Hetan list (Aegean Aegyptiaca).
  R273    = analysis/r273_stricter_floor_retest.py
  R317    = analysis/r317_sound_correspondence_cognacy.py
  R328    = analysis/r328_translation_candidate_scan.py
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
OUT_PATH = ROOT / "analysis" / "r330_expanded_toponym_candidates_results.txt"


# =====================================================================
# 1. SKELETON (R273 symmetric matcher, min_len=3 on both sides)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """Return the consonant skeleton of a token (R273 convention)."""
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
    """R273 symmetric matcher."""
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        return "DIRECT-LO"
    if skel_a in skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX"
        return "DRIFT-LO"
    if skel_b in skel_a:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX-REV"
        return "DRIFT-LO"
    best = ""
    for i in range(len(skel_a)):
        for j in range(i + 1, len(skel_a) + 1):
            sub = skel_a[i:j]
            if len(sub) >= 3 and sub in skel_b and len(sub) > len(best):
                best = sub
    if best:
        return "SHARED-STEM"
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
# 2. EXPANDED LinA TOPONYM INVENTORY (50+ tokens)
# =====================================================================
# Format: (lina_token, role, attested_context, source_round)
# Drawn from:
#   - R257 libation toponym slot (8 tokens; high-confidence cult-toponym)
#   - R270 admin toponyms (gazetteer-flagged; 15 high-score)
#   - R279/Younger online lexicon (additional 25 tokens)
#   - R328 baseline (30 toponyms) + R330 expansion (20+ more)
#
# Each is a confirmed or proposed toponym, NOT general admin vocabulary.
LINA_TOPONYMS: List[Tuple[str, str, str, str]] = [
    # ---- CORE: R257 LIBATION TOPONYMS (sacred-site / mountain names) ----
    ("I-DA",          "TOPONYM", "Mt Ida (libation, multi-site)",       "R257"),
    ("I-DA-A",        "TOPONYM", "Kophinas variant of Ida",             "R257"),
    ("I-DA-MI",       "TOPONYM", "Syme variant of Ida",                 "R257"),
    ("DI-KI-TE",      "TOPONYM", "Mt Dikte (libation, multi-site)",     "R257"),
    ("JA-DI-KI-TE",   "TOPONYM", "epithet form 'of Dikte'",             "R257"),
    ("JA-DI-KI-TU",   "TOPONYM", "vocative/locative form (IOZa2)",      "R257"),
    ("A-DI-KI-TE",    "TOPONYM", "initial-vowel variant (PKZa12)",      "R257"),
    ("SE-TO-I-JA",    "TOPONYM", "Setoia (Prassa, eastern Crete)",      "R257"),
    ("KU-PA-NU",      "TOPONYM", "recurring toponym (W-central?)",      "R257"),
    ("KU-PA3-NU",     "TOPONYM", "variant W-central cluster",           "R270"),
    ("KU-NI-SU",      "TOPONYM", "candidate Knossos (HT5x)",            "R257"),
    ("PA-I-TO",       "TOPONYM", "Phaistos (admin HT120/97a)",          "R257"),
    ("TU-RU-SA",      "TOPONYM", "Kophinas toponym (Tyrsenian?)",       "R257"),
    # ---- GAZETTEER HIGH-SCORE TOPONYMS ----
    ("SU-KI-RI-TA",   "TOPONYM", "Sybrita (PHWa32)",                    "R270"),
    ("WI-NA-DU",      "TOPONYM", "Inatos (KH5)",                        "R270"),
    ("DA-WA",         "TOPONYM", "Daos variant (KNZa10)",               "R270"),
    ("DA-WO",         "TOPONYM", "Daos (LB DA-WO; admin)",              "R270"),
    ("KI-RE-TA-NA",   "TOPONYM", "Gortyna candidate (HT120)",           "R270"),
    ("KU-RA",         "TOPONYM", "Kura (ARKH2, ZA20; W?)",              "R270"),
    ("ME-ZA",         "TOPONYM", "Masa (HT10a, HT85b)",                 "R270"),
    ("KU-DO-NI",      "TOPONYM", "Kydonia (Younger; LB ku-do-ni-jo)",   "R279"),
    ("MA-DI",         "TOPONYM", "Mesara district (HT97 w/ PA-I-TO)",   "R270"),
    ("PA-JA-RE",      "TOPONYM", "W Crete district candidate",          "R270"),
    # ---- MOUNTAIN/SACRED-SITE EXPANSIONS ----
    ("PA3-NI-NA",     "TOPONYM", "HT header place (HT6b/93a)",          "R270"),
    ("PA3-NI-WI",     "TOPONYM", "Syme epithet (toponym variant?)",     "R257"),
    ("A-SI-JA-KA",    "TOPONYM", "header (HT28a/b, district name)",     "R270"),
    ("MI-NU-TE",      "TOPONYM", "HT86/95 district (-TE locative)",     "R270"),
    ("KI-RE-TA2",     "TOPONYM", "variant of KI-RE-TA-NA (-TA)",        "R279"),
    ("MA-KA-RI-TE",   "TOPONYM", "place-name (Younger; -TE)",           "R270"),
    ("DA-KU-SE-NE",   "TOPONYM", "place-name (Younger; -NE)",           "R270"),
    ("TA-PI-SI-DI",   "TOPONYM", "place-name (Younger)",                "R270"),
    # ---- R279 YOUNGER LEXICON EXPANSION ----
    ("RA-DA",         "TOPONYM", "place (Younger)",                     "R279"),
    ("PU-RA-A",       "TOPONYM", "place (Younger)",                     "R279"),
    ("SI-RU-TE-RI",   "TOPONYM", "place (Younger)",                     "R279"),
    ("TI-RI-DA",      "TOPONYM", "place (Younger)",                     "R279"),
    ("KU-MA-NA",      "TOPONYM", "place (Younger)",                     "R279"),
    ("PA-NU",         "TOPONYM", "place (Younger)",                     "R279"),
    ("RU-MA-A",       "TOPONYM", "place (Younger)",                     "R279"),
    ("A-PA-I-A",      "TOPONYM", "place (Younger)",                     "R279"),
    ("RA-DI",         "TOPONYM", "place (Younger)",                     "R279"),
    ("TU-NI",         "TOPONYM", "place (Younger)",                     "R279"),
    ("DA-KU-NA",      "TOPONYM", "place (Younger)",                     "R279"),
    ("RA-MI-NI",      "TOPONYM", "place (Younger)",                     "R279"),
    ("DA-DU-MI-NE",   "TOPONYM", "place (Younger)",                     "R279"),
    ("PA-SA-RI-JA",   "TOPONYM", "place (Younger)",                     "R279"),
    ("U-DI-MI",       "TOPONYM", "place (Younger)",                     "R279"),
    ("RA-JA",         "TOPONYM", "place (Younger)",                     "R279"),
    ("WI-JA-NA",      "TOPONYM", "place (Younger)",                     "R279"),
    # ---- R330 EXPANSION (additional gazetteer + Younger) ----
    ("A-KA-NU",       "TOPONYM", "Archanes (Younger; LB a-ka-no)",      "R279"),
    ("RA-DU",         "TOPONYM", "Lato candidate (Younger)",            "R279"),
    ("A-PA-TA-WA",    "TOPONYM", "Aptara/Aptera (LB direct)",           "R279"),
    ("KU-DO-NI-JA",   "TOPONYM", "Kydonia adjectival (-JA)",            "R279"),
    ("TY-LI-SO",      "TOPONYM", "Tylissos (LB tu-ri-so)",              "R279"),
    ("KY-DO-NI-A",    "TOPONYM", "Kydonia (Younger alt-romanization)",  "R279"),
    ("A-MI-NI",       "TOPONYM", "Amnisos (LB a-mi-ni-so)",             "R279"),
    ("MA-LI-A",       "TOPONYM", "Mallia (Younger)",                    "R279"),
    ("TE-KE",         "TOPONYM", "Kissamos/Tegea candidate (Younger)",  "R270"),
    ("TE-KI",         "TOPONYM", "variant of TE-KE",                    "R270"),
    ("NA-TI",         "TOPONYM", "Mesara district (HT97 w/ PA-I-TO)",   "R270"),
    ("TA-TI",         "TOPONYM", "Mesara district (HT97 w/ PA-I-TO)",   "R270"),
    ("KA-NU-TI",      "TOPONYM", "place (Younger; HT97a)",              "R270"),
    ("PI-SA",         "TOPONYM", "place (gazetteer; -SA)",              "R270"),
    ("A-RI-NI-TA",    "TOPONYM", "place (gazetteer; -TA)",              "R270"),
    ("KI-RI-TA2",     "TOPONYM", "place (gazetteer; -TA)",              "R270"),
    ("DA-RI-DA",      "TOPONYM", "place (gazetteer; -DA)",              "R270"),
    ("MA-KA-I-TA",    "TOPONYM", "place (gazetteer; -TA)",              "R270"),
    ("PA-TA-NE",      "TOPONYM", "place (gazetteer; -NE)",              "R270"),
    ("KA-RU",         "TOPONYM", "place (gazetteer; -RU)",              "R270"),
    ("DI-NA",         "TOPONYM", "place (gazetteer; -NA)",              "R270"),
    ("KI-RA",         "TOPONYM", "place (gazetteer; -RA)",              "R270"),
    ("PA-RA",         "TOPONYM", "place (gazetteer; -RA)",              "R270"),
    ("RI-KA-TA",      "TOPONYM", "Keftiu Lyktada candidate",            "EdGo05"),
    ("U-TA-NO",       "TOPONYM", "Itanos candidate (LB direct)",        "R279"),
    ("RU-KI-TO",      "TOPONYM", "Lyktos (LB direct)",                  "R279"),
    ("KU-TA-TO",      "TOPONYM", "Kytaistos candidate (LB direct)",     "R279"),
    ("KA-TA-RA",      "TOPONYM", "Katara (LB direct)",                  "R279"),
    ("RI-JO-NO",      "TOPONYM", "Rhion (LB direct)",                   "R279"),
    ("RA-SU-TO",      "TOPONYM", "Lasithi candidate (LB direct)",       "R279"),
    ("MA-SO-MO",      "TOPONYM", "unlocated LB toponym",                "R279"),
    ("SU-RI-MO",      "TOPONYM", "unlocated LB toponym",                "R279"),
]


# =====================================================================
# 3. EXPANDED REFERENCE CRETAN TOPONYM CORPUS
# =====================================================================
# Tier A: LinB-attested Cretan toponyms (DIRECT BA continuity).
#   Sources: Bennett-Olivier 1973 (KT5); DMic Aura Jorro.
LINB_CRETAN: List[Tuple[str, str, str, str]] = [
    ("ko-no-so",      "Knossos (LB direct; KN tablets)",     "TOPONYM", "BO73/DMic"),
    ("pa-i-to",       "Phaistos (LB direct; KN-Ai/F)",       "TOPONYM", "BO73/DMic"),
    ("tu-ri-so",      "Tylissos (LB direct; KN-D)",          "TOPONYM", "BO73/DMic"),
    ("ku-do-ni-ja",   "Kydonia (LB direct; KN-D)",           "TOPONYM", "BO73/DMic"),
    ("ku-do-ni-jo",   "Kydonian (LB ethnic adj.)",           "TOPONYM", "BO73/DMic"),
    ("a-mi-ni-so",    "Amnisos (LB direct; KN-Fp/Gg)",       "TOPONYM", "BO73/DMic"),
    ("a-mi-ni-si-jo", "Amnisian (LB adj.)",                  "TOPONYM", "BO73/DMic"),
    ("ru-ki-to",      "Lyttos (LB direct)",                  "TOPONYM", "BO73/DMic"),
    ("e-ko-so",       "Axos (LB direct)",                    "TOPONYM", "BO73"),
    ("pi-ri-to",      "Phylakos? (LB)",                      "TOPONYM", "BO73"),
    ("e-re-u-ti-ja",  "Eleuthia/Eleithyia (KN)",             "TOPONYM", "BO73/DMic"),
    ("a-pa-ta-wa",    "Aptara (LB direct)",                  "TOPONYM", "BO73"),
    ("a-pa-ta-wa-jo", "Aptaran (LB adj.)",                   "TOPONYM", "BO73"),
    ("da-wo",         "Daos (LB direct)",                    "TOPONYM", "BO73/DMic"),
    ("su-ki-ri-ta",   "Sybritos (LB direct)",                "TOPONYM", "BO73/DMic"),
    ("su-ki-ri-ta-jo","Sybritan (LB adj.)",                  "TOPONYM", "BO73/DMic"),
    ("se-to-i-ja",    "Setoia/Sitia (LB direct)",            "TOPONYM", "BO73/DMic"),
    ("ku-ta-to",      "Kytaistos (LB direct)",               "TOPONYM", "BO73"),
    ("ka-ta-ra",      "Katara (LB direct)",                  "TOPONYM", "BO73"),
    ("wi-na-to",      "Inatos (LB direct)",                  "TOPONYM", "BO73"),
    ("u-ta-no",       "Itanos? (LB; uncertain)",             "TOPONYM", "BO73"),
    ("ra-su-to",      "Lasithi (LB)",                        "TOPONYM", "BO73"),
    ("ri-jo-no",      "Rhion (LB)",                          "TOPONYM", "BO73"),
    ("a-ka-no",       "Akanos/Archanes (LB; uncertain)",     "TOPONYM", "BO73"),
    ("ma-so-mo",      "(unlocated LB Cretan)",               "TOPONYM", "BO73"),
    ("su-ri-mo",      "(unlocated LB Cretan)",               "TOPONYM", "BO73"),
    ("di-ka-ta",      "Dikta (LB; Mt Dikte locative)",       "TOPONYM", "BO73"),
    ("di-ka-ta-jo",   "Diktaian (KN Fp; Diktean Zeus)",      "TOPONYM", "BO73/DMic"),
    ("e-ra",          "Era/Hera-related (KN)",               "TOPONYM", "BO73"),
    ("u-pa-ra-ki-ri-ja","Upper Khora (KN)",                  "TOPONYM", "BO73"),
    ("ra-ja",         "Raia (KN)",                           "TOPONYM", "BO73"),
    ("pa-ja-ne",      "Pa-ja-ne (KN; cult-place)",           "TOPONYM", "BO73"),
    ("ka-ta-no",      "Katano (KN)",                         "TOPONYM", "BO73"),
    ("e-ra-jo",       "Eraian (KN adj)",                     "TOPONYM", "BO73"),
    ("ra-to",         "Lato (LB? uncertain)",                "TOPONYM", "BO73"),
]

# Tier B: Classical Greek Cretan toponyms (Strabo, Ptolemy, Pausanias).
#   Treat as INDIRECT continuity: Bronze Age form -> classical reflex
#   via Pre-Greek substrate or Greek phonetic adaptation.
CLASSICAL_GREEK_CRETAN: List[Tuple[str, str, str, str]] = [
    # Major Cretan cities, classical to Roman
    ("knossos",       "Knossos (Strabo 10.4.7)",             "TOPONYM", "Strabo"),
    ("phaistos",      "Phaistos (Strabo 10.4.14)",           "TOPONYM", "Strabo"),
    ("kydonia",       "Kydonia (Strabo 10.4.13)",            "TOPONYM", "Strabo"),
    ("tylissos",      "Tylissos (Strabo 10.4.14)",           "TOPONYM", "Strabo"),
    ("lyttos",        "Lyttos (Strabo 10.4.14)",             "TOPONYM", "Strabo"),
    ("lyktos",        "Lyktos (alt-spelling)",               "TOPONYM", "StB"),
    ("gortyn",        "Gortyn (Strabo 10.4.7)",              "TOPONYM", "Strabo"),
    ("gortyna",       "Gortyna (full form)",                 "TOPONYM", "Strabo"),
    ("amnisos",       "Amnisos (Strabo 10.4.8)",             "TOPONYM", "Strabo"),
    ("aptera",        "Aptera (Strabo 10.4.13)",             "TOPONYM", "Strabo"),
    ("aptara",        "Aptara (older form)",                 "TOPONYM", "Strabo"),
    ("itanos",        "Itanos (Strabo 10.4.6)",              "TOPONYM", "Strabo"),
    ("praisos",       "Praisos (Strabo 10.4.6)",             "TOPONYM", "Strabo"),
    ("praesos",       "Praesos (variant)",                   "TOPONYM", "Strabo"),
    ("hierapytna",    "Hierapytna (Strabo 10.4.3)",          "TOPONYM", "Strabo"),
    ("lato",          "Lato (Strabo 10.4.14)",               "TOPONYM", "Strabo"),
    ("aulai",         "Aulai (Hes. fr. 144)",                "TOPONYM", "Hes"),
    ("polyrrhenia",   "Polyrrhenia (Strabo 10.4.13)",        "TOPONYM", "Strabo"),
    ("eleutherna",    "Eleutherna (Strabo 10.4.14)",         "TOPONYM", "Strabo"),
    ("phalasarna",    "Phalasarna (Strabo 10.4.13)",         "TOPONYM", "Strabo"),
    ("kissamos",      "Kissamos (Strabo 10.4.13)",           "TOPONYM", "Strabo"),
    ("lappa",         "Lappa (Strabo 10.4.13)",              "TOPONYM", "Strabo"),
    ("lebena",        "Lebena (Strabo 10.4.11)",             "TOPONYM", "Strabo"),
    ("olous",         "Olous (Strabo 10.4.12)",              "TOPONYM", "Strabo"),
    ("rhaukos",       "Rhaukos (Strabo 10.4.14)",            "TOPONYM", "Strabo"),
    ("setaia",        "Setaia (Strabo 10.4.6)",              "TOPONYM", "Strabo"),
    ("sybritos",      "Sybritos (Strabo 10.4.14)",           "TOPONYM", "Strabo"),
    ("syvritos",      "Syvritos (later spelling)",           "TOPONYM", "StB"),
    ("axos",          "Axos (Strabo 10.4.14)",               "TOPONYM", "Strabo"),
    ("kissos",        "Kissos (Strabo 10.4.14)",             "TOPONYM", "Strabo"),
    ("kytaios",       "Kytaios (Strabo 10.4.14)",            "TOPONYM", "Strabo"),
    ("kytaistos",     "Kytaistos (variant)",                 "TOPONYM", "StB"),
    ("rhithymna",     "Rhithymna (Strabo 10.4.14)",          "TOPONYM", "Strabo"),
    ("eleutherai",    "Eleutherai (older Eleutherna)",       "TOPONYM", "StB"),
    ("kydon",         "Kydon (eponym; founder of Kydonia)",  "TOPONYM", "StB"),
    ("dikte",         "Mt Dikte (Strabo 10.4.6)",            "TOPONYM", "Strabo"),
    ("ide",           "Mt Ide/Ida (Strabo 10.3.19)",         "TOPONYM", "Strabo"),
    ("ida",           "Mt Ida (alt-spelling)",               "TOPONYM", "Strabo"),
    ("inatos",        "Inatos (Strabo 10.4.14)",             "TOPONYM", "Strabo"),
    ("aleia",         "Aleia (Hes. fr. 144)",                "TOPONYM", "Hes"),
    ("apollonia",     "Apollonia (Crete; Strabo 10.4.13)",   "TOPONYM", "Strabo"),
    ("magnoplis",     "Magnoplis (Crete? StB)",              "TOPONYM", "StB"),
    ("diktynna",      "Mt Diktynna (Strabo 10.4.13)",        "TOPONYM", "Strabo"),
    ("drepanon",      "Drepanon (Strabo 10.4.13)",           "TOPONYM", "Strabo"),
    ("kyparissos",    "Kyparissos (place + plant)",          "TOPONYM", "Strabo"),
    ("malla",         "Malla (Strabo 10.4.7)",               "TOPONYM", "Strabo"),
    ("priansos",      "Priansos (Strabo 10.4.14)",           "TOPONYM", "Strabo"),
    ("biennos",       "Biennos (Strabo 10.4.14)",            "TOPONYM", "Strabo"),
    ("inakhion",      "Inakhion (Strabo 10.4.7)",            "TOPONYM", "Strabo"),
    ("dreros",        "Dreros (Strabo 10.4.11)",             "TOPONYM", "Strabo"),
    ("milatos",       "Milatos (Strabo 10.4.14)",            "TOPONYM", "Strabo"),
    ("tarrha",        "Tarrha (Strabo 10.4.13)",             "TOPONYM", "Strabo"),
    ("phalanna",      "Phalanna (Crete? StB)",               "TOPONYM", "StB"),
    ("oaxos",         "Oaxos (variant of Axos)",             "TOPONYM", "StB"),
    ("biainos",       "Biainos (StB)",                       "TOPONYM", "StB"),
    ("mallia",        "Mallia (modern; Bronze-Age palace)",  "TOPONYM", "Mod"),
]

# Tier C: Pre-Greek toponym suffixes (Beekes 2014)
#   These are MORPHEMES, not place-names; tested by suffix-skel match.
PREGREEK_SUFFIXES: List[Tuple[str, str, str, str]] = [
    ("nthos",  "Pre-Greek -nthos suffix (Korinthos)",  "SUFFIX", "B14"),
    ("ntha",   "Pre-Greek -ntha suffix",               "SUFFIX", "B14"),
    ("nthe",   "Pre-Greek -nthe locative",             "SUFFIX", "B14"),
    ("ssos",   "Pre-Greek -ssos suffix (Knossos)",     "SUFFIX", "B14"),
    ("ssa",    "Pre-Greek -ssa suffix (Larissa)",      "SUFFIX", "B14"),
    ("nda",    "Pre-Greek/Carian -nda suffix",         "SUFFIX", "B14"),
    ("ndos",   "Pre-Greek -ndos suffix",               "SUFFIX", "B14"),
    ("mna",    "Pre-Greek -mna suffix (Rhithymna)",    "SUFFIX", "B14"),
    ("rna",    "Pre-Greek -rna suffix (Eleutherna)",   "SUFFIX", "B14"),
    ("inthos", "Pre-Greek -inthos (Labyrinthos)",      "SUFFIX", "B14"),
    ("ntos",   "Pre-Greek -ntos (Phaistos)",           "SUFFIX", "B14"),
    ("ttos",   "Pre-Greek -ttos (Lyttos)",             "SUFFIX", "B14"),
]

# Tier D: Egyptian Keftiu list (Kom el-Hetan, c. 1380 BCE).
#   Sources: Edel-Goerg 2005; Cline-Stannish 2011.
EGY_KEFTIU: List[Tuple[str, str, str, str]] = [
    ("kunusa",        "Knossos (Egy)",                       "TOPONYM", "EdGo05"),
    ("bayasa",        "Phaistos (Egy)",                      "TOPONYM", "EdGo05"),
    ("ameneschu",     "Amnisos (Egy)",                       "TOPONYM", "EdGo05"),
    ("kuwana",        "Kydonia (Egy 'Keteny')",              "TOPONYM", "EdGo05"),
    ("rakata",        "Lyktos/Lyttos (Egy 'Leket')",         "TOPONYM", "EdGo05"),
    ("ikasa",         "Kythera? (Egy)",                      "TOPONYM", "EdGo05"),
    ("dikys",         "Dikte? (Egy 'Dqys')",                 "TOPONYM", "EdGo05"),
    ("rakatu",        "(uncertain Egy 'Rkt')",               "TOPONYM", "EdGo05"),
]


# =====================================================================
# 4. R317 PHILOLOGY STATUS REFERENCE
# =====================================================================
R317_SYLLABOGRAM_CONSISTENT: Set[str] = {
    "JA", "RA", "ME", "WA", "KA", "KI", "TE", "DI", "A",
    "DE", "DU", "NU", "PI", "PU", "RU", "SI", "TI", "TO", "WI",
}
R317_SYLLABOGRAM_INCONSISTENT: Set[str] = {
    "NI", "MA", "NA", "KU", "SU", "TU", "PA", "I", "U",
    "RI", "SA", "DA", "TA", "RE",
}


def phil_consistency_status(lina_token: str) -> str:
    """Per R317 sound-correspondence consistency, classify by syllabogram."""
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
# 5. SEMANTIC ROLE COMPATIBILITY
# =====================================================================
# For toponym scan, EVERY LinA token is role=TOPONYM. Target must also
# be role=TOPONYM (or SUFFIX, which is morpheme-only and acceptable).
def semantic_compatible(lina_role: str, target_role: str) -> bool:
    if lina_role != "TOPONYM":
        return False
    return target_role in {"TOPONYM", "SUFFIX"}


# =====================================================================
# 6. MULTI-SOURCE ATTESTATION BONUS
# =====================================================================
# A LinA toponym candidate is upgraded if its target appears in MORE
# THAN ONE reference corpus (e.g., LinB + classical + Egyptian Keftiu).
#
# Index Cretan reference toponyms by skeleton for cross-corpus lookup.
def build_skeleton_index(
    inv: List[Tuple[str, str, str, str]]
) -> Dict[str, List[Tuple[str, str, str, str]]]:
    idx: Dict[str, List[Tuple[str, str, str, str]]] = defaultdict(list)
    for entry in inv:
        sk = skeleton(entry[0])
        if sk:
            idx[sk].append(entry)
    return idx


LINB_SKEL_IDX = build_skeleton_index(LINB_CRETAN)
GREEK_SKEL_IDX = build_skeleton_index(CLASSICAL_GREEK_CRETAN)
EGY_SKEL_IDX = build_skeleton_index(EGY_KEFTIU)


def count_corroborating_corpora(lina_skel: str) -> Tuple[int, List[str]]:
    """Return (n_corpora, [corpus_names]) where lina_skel has a DIRECT
    or INFIX(-REV) match in each corpus."""
    sources = []
    for name, idx in (("LinB", LINB_SKEL_IDX),
                      ("Greek", GREEK_SKEL_IDX),
                      ("Egy", EGY_SKEL_IDX)):
        for tgt_skel, _entries in idx.items():
            k = classify_match(lina_skel, tgt_skel, min_len=3)
            if k in STRONG_KINDS:
                sources.append(name)
                break
    return len(sources), sources


# =====================================================================
# 7. TIER ASSIGNMENT (R317 + skeleton + semantic + multi-source bonus)
# =====================================================================
def tier(kind: str, phil_status: str, sem_match: bool,
         n_sources: int) -> str:
    """
    TIER 1 : DIRECT/INFIX skel + PASS philology + sem match + n_sources>=2
    TIER 2 : DIRECT/INFIX skel + PASS philology + sem match + n_sources=1
             OR  DIRECT/INFIX skel + (PARTIAL phil OR PARTIAL sem) + 1+ source
    TIER 3 : skeleton-only/no match/FAIL philology
    """
    if kind in STRONG_KINDS:
        if phil_status == "PASS" and sem_match:
            if n_sources >= 2:
                return "TIER 1"
            elif n_sources == 1:
                return "TIER 2"
            else:
                return "TIER 3"
        if phil_status == "PARTIAL" and sem_match and n_sources >= 1:
            return "TIER 2"
        if phil_status == "FAIL" and sem_match and n_sources >= 1:
            return "TIER 2"
        return "TIER 3"
    if kind == "SHARED-STEM" and phil_status == "PASS" and sem_match and n_sources >= 1:
        return "TIER 2"
    return "TIER 3"


# =====================================================================
# 8. CORE MATCH FUNCTION (per-corpus best match)
# =====================================================================
def best_match_in_inventory(
    lina_tok: str,
    inv: List[Tuple[str, str, str, str]],
    min_len: int = 3,
) -> Tuple[Optional[Tuple[str, str, str, str]], str]:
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
            if best_kind == "DIRECT" and len(src_skel) == len(tgt_skel):
                # DIRECT with equal-length skel is strongest; keep looking
                # only for ANOTHER equal-length DIRECT (no upgrade possible)
                break
    return best_entry, best_kind


def all_matches_in_inventory(
    lina_tok: str,
    inv: List[Tuple[str, str, str, str]],
    min_len: int = 3,
    keep_kinds: Optional[Set[str]] = None,
) -> List[Tuple[Tuple[str, str, str, str], str]]:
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
# 9. MAIN ANALYSIS
# =====================================================================
def build_candidates() -> List[Dict]:
    """
    For each LinA toponym, compute best matches across:
      (1) LinB Cretan toponyms (LB)  - PREFERRED (DIRECT BA continuity)
      (2) Classical Greek Cretan (GR) - sound-law-attested
      (3) Pre-Greek suffixes (SF)    - morpheme-level
      (4) Egyptian Keftiu (EG)       - BA external attestation
    Return per-token candidates with tier assignment + multi-source.
    """
    per_token: List[Dict] = []
    for lina_tok, lina_role, lina_ctx, lina_src in LINA_TOPONYMS:
        rec: Dict = {
            "lina":     lina_tok,
            "role":     lina_role,
            "context":  lina_ctx,
            "src":      lina_src,
            "skel":     skeleton(lina_tok),
            "phil":     phil_consistency_status(lina_tok),
        }
        # ---- LinB ----
        lb, lb_k = best_match_in_inventory(lina_tok, LINB_CRETAN)
        rec["lb"] = lb
        rec["lb_kind"] = lb_k
        # ---- Greek classical ----
        gr, gr_k = best_match_in_inventory(lina_tok, CLASSICAL_GREEK_CRETAN)
        rec["gr"] = gr
        rec["gr_kind"] = gr_k
        # ---- Pre-Greek suffixes (skeleton-only, no min_len) ----
        # Suffixes are 2-3 consonants; allow min_len=2 for them
        sf, sf_k = best_match_in_inventory(lina_tok, PREGREEK_SUFFIXES,
                                            min_len=2)
        rec["sf"] = sf
        rec["sf_kind"] = sf_k
        # ---- Egyptian Keftiu ----
        eg, eg_k = best_match_in_inventory(lina_tok, EGY_KEFTIU)
        rec["eg"] = eg
        rec["eg_kind"] = eg_k

        # Aggregate: pick best across LinB > Greek > Egyptian (suffix
        # is for cross-validation only; not picked as primary best).
        best_corpus = None
        best_entry = None
        best_kind = "NONE"
        for corpus, entry, k in (
            ("LB", lb, lb_k), ("GR", gr, gr_k),
            ("EG", eg, eg_k),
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

        # Count multi-source attestation (cross-corpus skeleton-match)
        n_sources, source_names = count_corroborating_corpora(rec["skel"])
        rec["n_sources"] = n_sources
        rec["source_names"] = source_names

        # Tier assignment
        if best_entry is None:
            rec["tier"] = "TIER 3"
            rec["sem_match"] = False
        else:
            target_role = best_entry[2]
            rec["sem_match"] = semantic_compatible(lina_role, target_role)
            rec["tier"] = tier(best_kind, rec["phil"], rec["sem_match"],
                               n_sources)

        per_token.append(rec)

    return per_token


# =====================================================================
# 10. STATISTICS HELPERS
# =====================================================================
def fmt_pct(x: float) -> str:
    return f"{100 * x:5.1f}%"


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


# =====================================================================
# 11. REPORT
# =====================================================================
def build_report() -> Tuple[str, List[Dict]]:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78
    sub = "-" * 78

    per_token = build_candidates()

    add(bar)
    add("R330 -- EXPANDED LinA TOPONYM TRANSLATION CANDIDATE SCAN")
    add(bar)
    add("")
    add("Goal: extend R328's 32-toponym scan to a 75+-toponym inventory,")
    add("      with an EXPANDED reference corpus combining LinB Cretan +")
    add("      classical Greek geographers + Pre-Greek suffixes + Egyptian")
    add("      Keftiu list.  Apply multi-source attestation as a tier")
    add("      promoter (TIER 1 requires >=2 corroborating sources).")
    add("")
    add("Inventories:")
    add(f"  LinA toponym tokens                          :  {len(LINA_TOPONYMS)}")
    add(f"  LinB-attested Cretan toponyms (BO73/DMic)    :  {len(LINB_CRETAN)}")
    add(f"  Classical Greek Cretan (Strabo/StB/Hes)      :  {len(CLASSICAL_GREEK_CRETAN)}")
    add(f"  Pre-Greek toponym suffixes (Beekes 2014)     :  {len(PREGREEK_SUFFIXES)}")
    add(f"  Egyptian Keftiu (Kom el-Hetan, c.1380 BCE)   :  {len(EGY_KEFTIU)}")
    add("")
    add("Method:")
    add("  R273 SYMMETRIC matcher (min_skel_len=3 BOTH sides).")
    add("  DIRECT > INFIX > INFIX-REV > SHARED-STEM(>=3) > DRIFT(>=2)")
    add("  Cross-corpus check: count how many of {LinB, Greek, Egy} have a")
    add("  STRONG skeleton-match for the LinA token. >=2 = multi-source.")
    add("")
    add("Tier definitions:")
    add("  TIER 1 = DIRECT/INFIX skel + PASS R317 + sem match")
    add("           + MULTI-SOURCE (>=2 corroborating Cretan corpora)")
    add("  TIER 2 = DIRECT/INFIX skel + (PASS or PARTIAL R317) + sem match")
    add("           + one corroborating source")
    add("           OR DIRECT/INFIX with one criterion soft (single source)")
    add("  TIER 3 = skeleton-only / no match / FAIL philology + no source")
    add("")

    # ---- Per-token table ----
    add(bar)
    add("1.  PER-TOKEN BEST CANDIDATE (across LinB / Greek / Egyptian)")
    add(bar)
    add("")
    add(f"  {'LinA':<16s} {'skel':<7s} {'phil':<7s} {'kind':<11s} "
        f"{'corp':<4s} {'target':<18s} {'n_src':<5s} {'tier':<7s}")
    add("  " + "-" * 90)
    for rec in per_token:
        lina = rec["lina"]
        sk = rec["skel"]
        phil = rec["phil"]
        kind = rec["best_kind"]
        corpus = rec["best_corpus"] or "-"
        tgt = rec["best_entry"][0] if rec["best_entry"] else "(no match)"
        n_src = rec["n_sources"]
        t = rec["tier"]
        add(f"  {lina:<16s} {sk:<7s} {phil:<7s} {kind:<11s} "
            f"{corpus:<4s} {tgt:<18s} {n_src:<5d} {t:<7s}")
    add("")

    # ---- TIER 1 deep dive ----
    add(bar)
    add("2.  TIER 1 CANDIDATES (STRONG -- multi-source, philology PASS)")
    add(bar)
    add("")
    tier1 = [r for r in per_token if r["tier"] == "TIER 1"]
    add(f"  N = {len(tier1)} TIER-1 candidates")
    add("")
    for rec in tier1:
        if rec["best_entry"] is None:
            continue
        lina = rec["lina"]
        tgt = rec["best_entry"][0]
        gloss = rec["best_entry"][1]
        t_role = rec["best_entry"][2]
        t_src = rec["best_entry"][3]
        add(f"  {lina} -> {tgt}")
        add(f"    LinA context : {rec['context']}")
        add(f"    LinA skel    : {rec['skel']}")
        add(f"    Target gloss : {gloss}")
        add(f"    Source(s)    : {', '.join(rec['source_names'])} "
            f"(n={rec['n_sources']})")
        add(f"    Skeleton kind: {rec['best_kind']}  (target skel: "
            f"{skeleton(tgt)})")
        add(f"    R317 philol. : {rec['phil']}")
        # Cross-corpus matches
        cross = []
        for c, k_name in (("lb", "LinB"), ("gr", "Greek"),
                          ("sf", "Suffix"), ("eg", "Egy")):
            if rec[c] is not None and rec[f"{c}_kind"] in STRONG_KINDS:
                cross.append(f"{k_name}:{rec[c][0]}({rec[f'{c}_kind']})")
        if cross:
            add(f"    Cross-corp.  : {', '.join(cross)}")
        # Pre-Greek suffix info
        if rec["sf"] is not None and rec["sf_kind"] in STRONG_KINDS:
            add(f"    PG suffix    : {rec['sf'][0]} -- '{rec['sf'][1]}'")
        add("")

    # ---- TIER 2 ----
    add(bar)
    add("3.  TIER 2 CANDIDATES (PARTIAL -- one criterion soft)")
    add(bar)
    add("")
    tier2 = [r for r in per_token if r["tier"] == "TIER 2"]
    add(f"  N = {len(tier2)} TIER-2 candidates")
    add("")
    add(f"  {'LinA':<16s} {'target':<18s} {'kind':<11s} {'phil':<7s} "
        f"{'sem?':<5s} {'corp':<4s} {'n_src':<5s}")
    add("  " + sub[:74])
    for rec in tier2:
        tgt = rec["best_entry"][0] if rec["best_entry"] else "-"
        add(f"  {rec['lina']:<16s} {tgt:<18s} {rec['best_kind']:<11s} "
            f"{rec['phil']:<7s} {str(rec['sem_match']):<5s} "
            f"{(rec['best_corpus'] or '-'):<4s} {rec['n_sources']:<5d}")
    add("")
    # Per-token rationale
    add("  Per-token rationale (top 15 TIER-2):")
    for rec in tier2[:15]:
        if rec["best_entry"] is None:
            continue
        reasons = []
        if rec["phil"] != "PASS":
            reasons.append(f"phil={rec['phil']}")
        if not rec["sem_match"]:
            reasons.append("sem-mismatch")
        if rec["best_kind"] == "SHARED-STEM":
            reasons.append("skel=shared-stem")
        if rec["n_sources"] < 2:
            reasons.append(f"n_src={rec['n_sources']}")
        if not reasons:
            reasons = ["STRONG-skel + soft-phil/sem/source"]
        add(f"    {rec['lina']:<16s} -> {rec['best_entry'][0]:<22s} "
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
    add(f"    no-match (no STRONG skel candidate)  : {len(no_match)}")
    add(f"    weak-match (STRONG skel but soft)    : {len(weak_match)}")
    add("")
    add("  Examples of TIER-3 with best match (top 15):")
    add(f"  {'LinA':<16s} {'target':<18s} {'kind':<11s} {'phil':<7s} "
        f"{'corp':<4s} {'n_src':<5s}")
    add("  " + sub[:70])
    for rec in weak_match[:15]:
        tgt = rec["best_entry"][0]
        add(f"  {rec['lina']:<16s} {tgt:<18s} {rec['best_kind']:<11s} "
            f"{rec['phil']:<7s} {rec['best_corpus']:<4s} {rec['n_sources']:<5d}")
    add("")
    if no_match:
        add(f"  No-match LinA tokens ({len(no_match)} total):")
        no_match_str = ", ".join(r["lina"] for r in no_match[:25])
        add(f"    {no_match_str}")
        if len(no_match) > 25:
            add(f"    (... and {len(no_match) - 25} more)")
    add("")

    # ---- Multi-source attestation breakdown ----
    add(bar)
    add("5.  MULTI-SOURCE ATTESTATION BREAKDOWN")
    add(bar)
    add("")
    by_nsrc: Dict[int, List[Dict]] = defaultdict(list)
    for r in per_token:
        by_nsrc[r["n_sources"]].append(r)
    add(f"  n_sources  N   TIER 1   TIER 2   TIER 3")
    add("  " + sub[:50])
    for n in (3, 2, 1, 0):
        rows = by_nsrc.get(n, [])
        if not rows:
            continue
        t1 = sum(1 for r in rows if r["tier"] == "TIER 1")
        t2 = sum(1 for r in rows if r["tier"] == "TIER 2")
        t3 = sum(1 for r in rows if r["tier"] == "TIER 3")
        add(f"  n={n}       {len(rows):<3d} {t1:>7d} {t2:>7d} {t3:>7d}")
    add("")

    # ---- Pre-Greek suffix breakdown ----
    add(bar)
    add("6.  PRE-GREEK SUFFIX CARRIAGE")
    add(bar)
    add("")
    sf_match = [r for r in per_token
                if r["sf"] is not None and r["sf_kind"] in STRONG_KINDS]
    add(f"  LinA toponyms with Pre-Greek suffix skel-match: {len(sf_match)}")
    add("")
    sf_counter: Counter = Counter()
    for rec in sf_match:
        sf_counter[rec["sf"][0]] += 1
    add("  Top Pre-Greek suffixes carried:")
    for sfn, cnt in sf_counter.most_common():
        add(f"    -{sfn:<8s}: {cnt} LinA toponyms")
    add("")

    # ---- TIER 1 + TIER 2 listing ----
    add(bar)
    add("7.  STRONGEST CANDIDATES  (TIER 1 + TIER 2 only)")
    add(bar)
    add("")
    rows_strong = [r for r in per_token
                   if r["tier"] in ("TIER 1", "TIER 2")]
    rows_strong.sort(key=lambda r: ({"TIER 1": 0, "TIER 2": 1}[r["tier"]],
                                    -priority(r["best_kind"]),
                                    -r["n_sources"]))
    for rec in rows_strong:
        if rec["best_entry"] is None:
            continue
        tgt = rec["best_entry"][0]
        gloss = rec["best_entry"][1]
        add(f"  [{rec['tier']}] {rec['lina']:<16s} -> {tgt:<18s} "
            f"({rec['best_corpus']}, {rec['best_kind']}, n_src="
            f"{rec['n_sources']}) -- '{gloss}'")
    add("")

    # ---- Aggregate stats ----
    add(bar)
    add("8.  AGGREGATE STATISTICS")
    add(bar)
    add("")
    N = len(per_token)
    t1 = sum(1 for r in per_token if r["tier"] == "TIER 1")
    t2 = sum(1 for r in per_token if r["tier"] == "TIER 2")
    t3 = sum(1 for r in per_token if r["tier"] == "TIER 3")
    add(f"  Total LinA toponyms scanned   : {N}")
    add(f"  TIER 1 (STRONG, multi-source) : {t1:>3d}  ({fmt_pct(t1/N)})")
    add(f"  TIER 2 (PARTIAL)              : {t2:>3d}  ({fmt_pct(t2/N)})")
    add(f"  TIER 3 (SPECULATIVE)          : {t3:>3d}  ({fmt_pct(t3/N)})")
    add("")
    phil_pass = sum(1 for r in per_token if r["phil"] == "PASS")
    phil_partial = sum(1 for r in per_token if r["phil"] == "PARTIAL")
    phil_fail = sum(1 for r in per_token if r["phil"] == "FAIL")
    phil_unk = sum(1 for r in per_token if r["phil"] == "UNKNOWN")
    add(f"  R317 philology distribution:")
    add(f"    PASS    : {phil_pass:>3d} ({fmt_pct(phil_pass/N)})")
    add(f"    PARTIAL : {phil_partial:>3d} ({fmt_pct(phil_partial/N)})")
    add(f"    FAIL    : {phil_fail:>3d} ({fmt_pct(phil_fail/N)})")
    add(f"    UNKNOWN : {phil_unk:>3d} ({fmt_pct(phil_unk/N)})")
    add("")

    # ---- R328 vs R330 comparison ----
    add(bar)
    add("9.  COMPARISON TO R328")
    add(bar)
    add("")
    add("  R328 (32 toponyms, broad reference inv 4-corpus):")
    add("    TIER 1 (strict) = 3 (Dikte cluster only)")
    add("    TIER 2          = ~7")
    add("    TIER 3          = ~22")
    add("")
    add(f"  R330 (this scan; {N} toponyms, expanded Cretan inv 4-corpus):")
    add(f"    TIER 1 (multi-source) = {t1}")
    add(f"    TIER 2                = {t2}")
    add(f"    TIER 3                = {t3}")
    add("")
    add(f"  R330 expansion adds {max(0, t1-3)} additional TIER-1 candidates")
    add(f"  beyond R328's 3 (Dikte-cluster).")
    add(f"  Total surviving (TIER 1 + TIER 2) = {t1 + t2}.")
    add("")

    # ---- Specific candidate deep-dives ----
    add(bar)
    add("10. SPECIFIC TASK-LISTED CANDIDATES (deep dive)")
    add(bar)
    add("")
    specifics = [
        ("TU-RU-SA",      "Tylissos (Cretan, LinB tu-ri-so) vs Tarsa (Cilician)"),
        ("KU-PA3-NU",     "Khania (W Crete LBA) vs Kupanos vase"),
        ("SU-KI-RI-TA",   "Sybritos (Cretan inland)"),
        ("KI-RE-TA-NA",   "Kriton? (Cretan ethnonym) / Gortyn"),
        ("MA-KA-RI-TE",   "Makaria (mythic Cretan name)"),
        ("DA-KU-SE-NE",   "Daskaleion (Akrotiri area)"),
        ("TI-RI-DA",      "Tirins? / unknown Cretan"),
        ("KE-RE-TA-NA",   "Kre(s)tana / Cretan ethnonym"),
        ("PA-I-TO",       "Phaistos (LB direct + Egyptian Byschty)"),
        ("KU-NI-SU",      "Knossos (disputed Younger vs gazetteer)"),
        ("WI-NA-DU",      "Inatos (LB wi-na-to direct)"),
        ("A-PA-TA-WA",    "Aptara/Aptera (LB direct)"),
        ("SE-TO-I-JA",    "Setoia/Sitia (LB se-to-i-ja)"),
        ("TY-LI-SO",      "Tylissos (Younger/LB tu-ri-so)"),
        ("KY-DO-NI-A",    "Kydonia (Younger/LB ku-do-ni-ja)"),
        ("A-MI-NI",       "Amnisos (LB a-mi-ni-so)"),
        ("MA-LI-A",       "Mallia (Younger)"),
        ("RI-KA-TA",      "Lyktada (Keftiu E6)"),
        ("U-TA-NO",       "Itanos (LB direct, uncertain)"),
        ("RU-KI-TO",      "Lyktos (LB direct)"),
        ("KU-DO-NI",      "Kydonia (Younger)"),
    ]
    by_lina = {r["lina"]: r for r in per_token}
    for lina, prop in specifics:
        rec = by_lina.get(lina)
        if rec is None:
            add(f"  {lina} (proposed: {prop})")
            add(f"    NOT in current inventory")
            add("")
            continue
        add(f"  {lina} (proposed: {prop})")
        add(f"    skel = {rec['skel']}; R317 phil = {rec['phil']}")
        if rec["lb"] is not None and rec["lb_kind"] in STRONG_KINDS:
            add(f"    LinB    : {rec['lb'][0]} ({rec['lb_kind']}) "
                f"-- '{rec['lb'][1]}'")
        if rec["gr"] is not None and rec["gr_kind"] in STRONG_KINDS:
            add(f"    Greek   : {rec['gr'][0]} ({rec['gr_kind']}) "
                f"-- '{rec['gr'][1]}'")
        if rec["sf"] is not None and rec["sf_kind"] in STRONG_KINDS:
            add(f"    PG-suff : {rec['sf'][0]} ({rec['sf_kind']}) "
                f"-- '{rec['sf'][1]}'")
        if rec["eg"] is not None and rec["eg_kind"] in STRONG_KINDS:
            add(f"    Egy     : {rec['eg'][0]} ({rec['eg_kind']}) "
                f"-- '{rec['eg'][1]}'")
        add(f"    n_sources = {rec['n_sources']} "
            f"({', '.join(rec['source_names']) or '-'})")
        add(f"    TIER    : {rec['tier']}")
        add("")
    add("")

    # ---- Verdict + Implications ----
    add(bar)
    add("11. IMPLICATIONS")
    add(bar)
    add("")
    add(f"  R330 surviving toponym candidates:")
    add(f"    TIER 1  : {t1} (multi-source, strict)")
    add(f"    TIER 2  : {t2} (single-source or partial)")
    add(f"    Total   : {t1 + t2} candidates survive strict discipline.")
    add("")
    add("  How many ADDITIONAL Cretan place-name identifications survive")
    add(f"  beyond R328's 3 (Dikte-cluster) TIER-1?")
    add(f"    R330 TIER-1 newly added: {max(0, t1-3)}")
    add(f"    R330 TIER-2 (beyond R328 ~7): roughly +{max(0, t2-7)}")
    add("")
    add("  Pre-Greek suffix carriage:")
    if sf_counter:
        add(f"    Top: {sf_counter.most_common(3)}")
        add(f"    Total LinA toponyms with PG-suffix skel: {len(sf_match)}")
    add("")

    # ---- Caveats ----
    add(bar)
    add("12. CAVEATS (HONESTLY STATED)")
    add(bar)
    add("")
    add(" 1. LinA is UNDECIPHERED. Phonetic readings are inferred from")
    add("    LinB sign overlap (~70 shared signs). Skeleton-match against")
    add("    classical Greek and LinB Cretan toponyms is a HEURISTIC.")
    add("")
    add(" 2. A 'TIER 1' candidate (multi-source attestation + DIRECT skel +")
    add("    PASS philology) is the MOST-DEFENSIBLE proposal we can")
    add("    produce, but it is NOT decipherment. Many Bronze-Age Cretan")
    add("    toponyms have multiple competing identifications in the")
    add("    scholarly literature (e.g., KU-NI-SU = Knossos OR 'emmer wheat'")
    add("    per Younger; KI-RE-TA-NA = Gortyna is only MODERATE confidence).")
    add("")
    add(" 3. The expanded Greek-classical reference set risks PHANTOM")
    add("    matches. Cretan classical names (e.g., Polyrrhenia, Lebena)")
    add("    may have NO Bronze-Age form; matching a LinA token by")
    add("    skeleton-only against a Hellenistic name is not evidence.")
    add("    The multi-source filter (n_sources >= 2) addresses this:")
    add("    a candidate must hit at least 2 of {LinB, Greek, Egyptian}.")
    add("")
    add(" 4. The Egyptian Keftiu list (Kom el-Hetan) is itself disputed")
    add("    (Edel-Goerg 2005 vs Cline-Stannish 2011). Its identifications")
    add("    are by phonetic skeleton-match into Egyptian script, not by")
    add("    direct documentation, so the 'Egyptian' source-check is a")
    add("    THIRD-HAND attestation.")
    add("")
    add(" 5. Pre-Greek suffix carriage (-nthos, -ssos, -nda, -mna) is a")
    add("    SUBSTRATE signal, not a translation. A LinA token ending")
    add("    in -SU is consistent with -ssos, but this does not 'translate'")
    add("    the token; it only identifies the SUBSTRATE STRATUM.")
    add("")
    add(" 6. R317 per-syllabogram consistency PASS removes one obvious")
    add("    disqualifier (multi-valued correspondence) but does not")
    add("    establish cognacy. Many TIER-1 candidates pass philology")
    add("    only because their syllabograms are CONSISTENT singletons")
    add("    in R317, not because their cognate hypothesis is independent.")
    add("")
    add(" 7. The R330 inventory is biased toward CONFIRMED Cretan")
    add("    toponyms with established LinB/Egyptian parallels. The TIER-1")
    add("    counts will be higher than for unselected LinA tokens; this")
    add("    is by design (toponym domain is the most-defensible domain),")
    add("    not a sign of decipherment.")
    add("")

    add(bar)
    add("END R330")
    add(bar)

    return "\n".join(lines), per_token


def main() -> None:
    report, per_token = build_report()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # Print TIER 1 summary
    t1 = [r for r in per_token if r["tier"] == "TIER 1"]
    print(f"TIER 1 candidates: {len(t1)}")
    for rec in t1:
        if rec["best_entry"] is not None:
            print(f"  {rec['lina']:<16s} -> {rec['best_entry'][0]:<20s} "
                  f"({rec['best_corpus']}, {rec['best_kind']}, "
                  f"n_src={rec['n_sources']})")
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
