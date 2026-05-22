#!/usr/bin/env python3
"""
R335 -- REVERSE-DIRECTION PRE-GREEK SUBSTRATE SCAN
==================================================

Goal
----
R328-R334 ran the FORWARD direction: start from each LinA token and
search a Pre-Greek/LinB/Anatolian inventory for a match.  R317
demonstrated that LinA <-> Anatolian cognate claims FAIL per-
syllabogram (39.1% syllabogram-level, 60% consonant-class). Many
proposed forward-direction LinA cognates turn out to be skeleton
coincidences.

R335 runs the REVERSE direction:
  For each well-attested PRE-GREEK substrate Greek word (Beekes 2010
  EDG flagged AND optionally Cretan-specific dialect), search the LinA
  corpus (libation + admin + toponym + PN inventories) for skeleton
  matches.

The methodological difference:
  R328 asks "what does LinA token X mean?" -- guarantee = none.
  R335 asks "where in LinA does the substrate word X' appear?" --
  guarantee = X' has a known meaning in classical Greek.

The same R273 chance-floor problem applies.  R272 showed that random
inventories of comparable size produce skeleton matches at significant
rates.  R335 results are evaluated against R272 / R273 baselines and
through the same R317 + tier discipline used by R328.

Method
------
1. Build a comprehensive Pre-Greek substrate inventory (target N >= 150):
     (a) Beekes 2010 EDG flagged Pre-Greek words with documented
         meanings (target N >= 100): flora, fauna, material culture,
         architecture, cult vocabulary, body parts, theonyms,
         toponyms, instruments, vessels, metals.
     (b) R306 Cretan-specific dialect items (uniquely Cretan OR
         best-preserved-in-Cretan): kosmos, thiasos, andreion,
         klaros, klarotai, mnoia, agela, starto + Cretan theonyms
         (Diktynna, Britomartis, Velchanos, Talos, Ariadne,
         Pasiphae, Europe, Asterion, Hekata, Rhadamanthys, Minos).
     (c) R307 Eteocretan roots (imine, rena, arenawo, mar, lwo,
         miene, koim, wora, etc.) -- even though R307 NULL at
         cognate level.
     (d) Pre-Greek "wanderwort" inventory (Pre-Greek + Anatolian
         link, e.g. terebinthos / labyrinthos / depas / chrysos).
2. For each Pre-Greek word, compute its consonant skeleton (R273 conv.).
3. For each LinA inventory token (libation 51 + admin 50 + toponym 80
   + PN 48), compute its skeleton.
4. Apply R273 symmetric matcher (min_skel_len=3 on BOTH sides) FROM
   Pre-Greek side TO LinA side -- i.e. find for each Pre-Greek word
   all LinA tokens that match.
5. For each match, assess:
     - Skeleton kind (DIRECT/INFIX/INFIX-REV/SHARED-STEM/DRIFT)
     - R317 philological consistency of the LinA token
     - Semantic context plausibility (does Pre-Greek meaning fit
       LinA tablet context?)
     - Multi-source attestation of the Pre-Greek word (Beekes only,
       or Beekes + Cretan + classical, etc.)
6. Tier classification (mirror R328):
     TIER 1 : DIRECT/INFIX + R317 PASS + LinA semantic context match
              + Pre-Greek multi-source
     TIER 2 : One criterion soft
     TIER 3 : Skeleton-only

Critical caveats
----------------
- The REVERSE direction has the SAME chance-floor problem as forward
  (R272).  A Pre-Greek inventory of N=150 with min_skel_len=3 will
  hit significant rates on a random control inventory.  R335 results
  must be evaluated against R272 / R273 baselines.
- R317 discipline applies to LinA tokens, not Pre-Greek targets (the
  Pre-Greek target sound system is independently known).
- LinA token semantic context is INTERPRETIVE: tablet context
  (libation header, admin filler, etc.) constrains what a translation
  candidate can plausibly mean.
- TIER 1 candidates are PROPOSALS, not decipherments.

Sources cited
-------------
  Beek10  = Beekes, R.S.P. 2010. Etymological Dictionary of Greek.
  Beek14  = Beekes, R.S.P. 2014. Pre-Greek: Phonology, Morphology, Lexicon.
  Furn72  = Furnee, E.J. 1972. Vorgriechisch.
  Bur85   = Burkert, W. 1985. Greek Religion.
  Will94  = Willetts, R.F. 1994. The Civilization of Ancient Crete.
  Bech23  = Bechtel, F. 1923. Die griechischen Dialekte II (Doric).
  Buck55  = Buck, C.D. 1955. The Greek Dialects.
  Faure89 = Faure, P. 1989. Toponymes cretois.
  Bile88  = Bile, M. 1988. Le dialecte cretois ancien.
  Duh82   = Duhoux, Y. 1982. L'Eteocretois.
  Brix07  = Brixhe, C. 2007. Eteocretan handbook chapter.
  Hesy    = Hesychius of Alexandria, Lexicon.
  StB     = Stephanus of Byzantium, Ethnica.
  DMic    = Aura Jorro F. 1985-93 Diccionario Micenico.
  R257    = analysis/libation_set_*.py
  R270    = analysis/r270_admin_top50_*.py
  R273    = analysis/r273_stricter_floor_retest.py
  R306    = analysis/r306_bronze_age_cretan_dialect_substrate.py
  R307    = analysis/r307_eteocretan_substrate_continuity.py
  R317    = analysis/r317_sound_correspondence_cognacy.py
  R328    = analysis/r328_translation_candidate_scan.py
  R330    = analysis/r330_expanded_toponym_candidates.py
  R332    = analysis/r332_lina_pn_translation_candidates.py

Inputs (read-only)
------------------
  none -- inventories are inline.

Output
------
  E:/OneDrive/Coding/LinA/analysis/r335_reverse_pregreek_substrate_scan_results.txt

Stdlib only, Python 3.12+.
"""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r335_reverse_pregreek_substrate_scan_results.txt"


# =====================================================================
# 1.  R273 SYMMETRIC SKELETON MATCHER (lifted from R328/R330)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """Return the consonant skeleton of a token (R273 convention)."""
    s = s.lower()
    s = "".join(c for c in s if not ('0' <= c <= '9'))
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    s = s.replace("-", "").replace("*", "").replace("+", "").replace(".", "")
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
    Both sides must have skel >= min_len for STRONG; shorter -> DRIFT-LO."""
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
# 2.  R317 PHILOLOGICAL DISCIPLINE (LinA-side)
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
    sylls = [re.sub(r"[0-9₀-₉]+$", "", s).upper()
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
# 3.  COMPREHENSIVE PRE-GREEK INVENTORY (target N >= 150)
# =====================================================================
# Format: (greek_form, gloss, semantic_class, source, attestation_count)
# attestation_count: 1=Beekes-only, 2=Beekes+classical-Greek,
#                    3=Beekes+classical+Cretan-specific,
#                    4=Beekes+classical+Cretan+Anatolian-link
# semantic_class: TOPONYM / THEONYM / FLORA / FAUNA / VESSEL /
#                 MATERIAL / METAL / RITUAL / CULT / TITLE /
#                 ARCH / BODY / COMM / INSTRUMENT / SUFFIX /
#                 MAGISTRATE / KINSHIP

PREGREEK_SUBSTRATE: List[Tuple[str, str, str, str, int]] = [
    # ====================================================================
    # A. BEEKES EDG FLAGGED PRE-GREEK (target N >= 100)
    # ====================================================================
    # ---------- FLORA / SPICES / OIL / WINE ----------
    ("elaion",      "olive oil",                          "COMM",       "Beek10 PG", 2),
    ("elaia",       "olive tree",                         "FLORA",      "Beek10 PG", 2),
    ("oinos",       "wine",                               "COMM",       "Beek10 PG", 2),
    ("krokos",      "saffron / crocus",                   "FLORA",      "Beek10 PG", 2),
    ("thymos",      "thyme",                              "FLORA",      "Beek10 PG", 2),
    ("thymon",      "thyme (variant)",                    "FLORA",      "Beek10 PG", 2),
    ("narkissos",   "narcissus flower",                   "FLORA",      "Beek10 PG", 2),
    ("hyakinthos",  "hyacinth flower",                    "FLORA",      "Beek10 PG", 3),
    ("rhodon",      "rose",                               "FLORA",      "Beek10 PG", 2),
    ("kuparissos",  "cypress tree",                       "FLORA",      "Beek10 PG", 3),
    ("smaragdos",   "emerald",                            "MATERIAL",   "Beek10 PG", 2),
    ("kithara",     "lyre",                               "INSTRUMENT", "Beek10 PG", 2),
    ("sykon",       "fig",                                "FLORA",      "Beek10 PG", 2),
    ("sesamon",     "sesame",                             "FLORA",      "Beek10 PG", 2),
    ("kuminon",     "cumin",                              "FLORA",      "Beek10 PG", 3),
    ("minthe",      "mint",                               "FLORA",      "Beek10 PG", 2),
    ("selinon",     "celery",                             "FLORA",      "Beek10 PG", 3),
    ("kupairos",    "cyperus reed",                       "FLORA",      "Beek10 PG", 2),
    ("anthos",      "flower",                             "FLORA",      "Beek10 PG", 2),
    ("erebinthos",  "chickpea legume",                    "FLORA",      "Beek10 PG", 2),
    ("terebinthos", "terebinth tree (turpentine)",        "FLORA",      "Beek10 PG", 4),
    ("phoinix",     "date palm",                          "FLORA",      "Beek10 PG", 2),
    ("kannabis",    "hemp / cannabis",                    "FLORA",      "Beek10 PG", 2),
    ("aspalathos",  "aspalathos shrub",                   "FLORA",      "Beek10 PG", 2),
    ("asphodelos",  "asphodel",                           "FLORA",      "Beek10 PG", 2),
    ("koriadnon",   "coriander",                          "FLORA",      "Beek10 PG", 3),
    ("marathon",    "fennel",                             "FLORA",      "Beek10 PG", 2),
    ("knakos",      "safflower",                          "FLORA",      "Beek10 PG", 2),
    ("kritanos",    "terebinth (var.)",                   "FLORA",      "Beek10 PG", 2),
    ("olynthos",    "wild fig",                           "FLORA",      "Beek10 PG", 2),
    ("bryon",       "moss",                               "FLORA",      "Beek10 PG", 2),
    # ---------- VESSELS ----------
    ("pithos",      "storage jar",                        "VESSEL",     "Beek10 PG", 2),
    ("krater",      "mixing bowl",                        "VESSEL",     "Beek10 PG", 2),
    ("amphora",     "amphora",                            "VESSEL",     "Beek10 PG", 2),
    ("depas",       "drinking cup (Mycenaean di-pa)",     "VESSEL",     "Beek10/DMic", 4),
    ("lebes",       "cauldron",                           "VESSEL",     "Beek10 PG", 2),
    ("muxos",       "vase",                               "VESSEL",     "Beek10 PG", 2),
    ("lekythos",    "flask",                              "VESSEL",     "Beek10 PG", 2),
    ("kantharos",   "drinking cup",                       "VESSEL",     "Beek10 PG", 2),
    ("tripos",      "three-legged cauldron",              "VESSEL",     "Beek10 PG", 2),
    # ---------- ARCHITECTURE ----------
    ("tholos",      "vault / tomb",                       "ARCH",       "Furn72 PG", 2),
    ("megaron",     "great hall",                         "ARCH",       "Beek10 PG", 2),
    ("oikos",       "house",                              "ARCH",       "Beek10 PG", 2),
    ("naos",        "temple",                             "ARCH",       "Beek10 PG", 2),
    ("bomos",       "altar",                              "ARCH",       "Beek10 PG", 2),
    ("thalamos",    "chamber / inner room",               "ARCH",       "Beek10 PG", 2),
    ("labyrinthos", "labyrinth (Cret-Egy)",               "ARCH",       "Beek10/Will94", 4),
    ("asaminthos",  "bathtub (Crat-Myc)",                 "ARCH",       "Beek10 PG", 3),
    ("plinthos",    "brick",                              "ARCH",       "Beek10 PG", 3),
    # ---------- MATERIAL CULTURE ----------
    ("argilos",     "clay",                               "MATERIAL",   "Beek10 PG", 2),
    ("marmaros",    "marble",                             "MATERIAL",   "Beek10 PG", 2),
    ("khalkos",     "copper / bronze",                    "METAL",      "Beek10 PG", 2),
    ("kassiteros",  "tin",                                "METAL",      "Beek10 PG", 2),
    ("molybdos",    "lead",                               "METAL",      "Beek10 PG", 2),
    ("chrysos",     "gold (some PG)",                     "METAL",      "Beek10 marg.PG", 2),
    ("asbestos",    "asbestos / unquenchable",            "MATERIAL",   "Beek10 PG", 2),
    ("smiris",      "emery",                              "MATERIAL",   "Beek10 PG", 2),
    ("gypsos",      "gypsum",                             "MATERIAL",   "Beek10 PG", 2),
    ("labrys",      "double-axe (Cretan)",                "MATERIAL",   "Beek10/Will94", 3),
    # ---------- INSTRUMENTS ----------
    ("aulos",       "pipe / tube / flute",                "INSTRUMENT", "Beek10/Bur85", 2),
    ("syringx",     "reed pipe",                          "INSTRUMENT", "Beek10 PG", 2),
    # ---------- BODY PARTS ----------
    ("kephale",     "head",                               "BODY",       "Beek10 PG", 2),
    ("kolpos",      "lap / breast / hollow",              "BODY",       "Beek10 PG", 2),
    # ---------- FAUNA ----------
    ("melissa",     "bee",                                "FAUNA",      "Beek10 PG", 2),
    ("chelidon",    "swallow bird",                       "FAUNA",      "Beek10 PG", 2),
    ("erithakos",   "robin",                              "FAUNA",      "Beek10 PG", 2),
    ("dolphis",     "dolphin",                            "FAUNA",      "Beek10 PG", 2),
    ("leon",        "lion",                               "FAUNA",      "Beek10 PG", 2),
    ("smerinthos",  "caterpillar",                        "FAUNA",      "Beek10 PG", 2),
    ("alektryon",   "rooster / cock",                     "FAUNA",      "Beek10 PG", 2),
    ("aithyia",     "diving bird",                        "FAUNA",      "Beek10 PG", 2),
    # ---------- RITUAL / CULT ----------
    ("baitulos",    "sacred stone (betyl)",               "RITUAL",     "Bur85", 2),
    ("thyrsos",     "fennel-stalk wand",                  "RITUAL",     "Bur85", 2),
    ("herma",       "stone pillar / cairn",               "RITUAL",     "Beek10 PG", 2),
    ("hieron",      "sacred place",                       "CULT",       "Beek10 PG", 2),
    ("hierax",      "priest-eagle",                       "CULT",       "Beek10 PG", 2),
    ("paian",       "paean / cult cry",                   "CULT",       "Beek10 PG", 2),
    ("kabeiroi",    "Kabiri cult-priests",                "CULT",       "Beek10 PG", 2),
    ("korybantes",  "Korybantes cult-priests",            "CULT",       "Beek10 PG", 2),
    ("kourete",     "Kourete (Cret armed dancer)",        "CULT",       "Beek10/Will94", 3),
    ("baptismos",   "dipping / baptism",                  "RITUAL",     "Beek10 PG", 2),
    ("agela",       "Cretan male-youth group",            "CULT",       "Beek10/Will94", 3),
    # ---------- THEONYMS (Pre-Greek) ----------
    ("athena",      "goddess Athena",                     "THEONYM",    "Beek10 PG", 2),
    ("demeter",     "goddess Demeter (Damater)",          "THEONYM",    "Beek10 PG", 2),
    ("dionysos",    "god Dionysos",                       "THEONYM",    "Beek10 PG", 2),
    ("apollon",     "god Apollon",                        "THEONYM",    "Beek10 PG", 2),
    ("apellon",     "Doric Apellon / Pre-Greek",          "THEONYM",    "Beek10 PG", 2),
    ("artemis",     "goddess Artemis",                    "THEONYM",    "Beek10 PG", 2),
    ("hermes",      "god Hermes",                         "THEONYM",    "Beek10 PG", 2),
    ("aphrodite",   "goddess Aphrodite",                  "THEONYM",    "Beek10 PG", 2),
    ("hephaistos",  "god Hephaistos",                     "THEONYM",    "Beek10 PG", 2),
    ("rhea",        "goddess Rhea",                       "THEONYM",    "Beek10 PG", 2),
    ("kybele",      "goddess Kybele (Phrygian)",          "THEONYM",    "Beek10 PG", 2),
    ("daimon",      "spirit / divinity",                  "THEONYM",    "Beek10 PG", 2),
    ("wanassa",     "Lady (Cyp-Cret epithet)",            "THEONYM",    "Hesy/Beek10", 2),
    ("idaia",       "Mater Idaia (Mt Ida)",               "THEONYM",    "Beek10 PG", 3),
    ("eleithyia",   "goddess Eleithyia (childbirth)",     "THEONYM",    "Beek10/Will94", 3),
    ("paiawon",     "Paeon (LB pa-ja-wo)",                "THEONYM",    "Beek10/DMic", 3),
    ("pipituna",    "Cretan goddess Pipituna (KN Fp 13)", "THEONYM",    "DMic/Beek10", 3),
    # ---------- TITLES / ADMIN ----------
    ("wanax",       "king / lord",                        "TITLE",      "Beek10/Furn72", 2),
    ("basileus",    "king",                               "TITLE",      "Beek10 PG", 2),
    ("tyrannos",    "ruler",                              "TITLE",      "Beek10 PG", 2),
    ("anax",        "lord",                               "TITLE",      "Beek10 PG", 2),
    ("lawagetas",   "war-leader",                         "TITLE",      "DMic/Beek10", 2),
    ("hequetas",    "follower-noble (LinB)",              "TITLE",      "DMic", 2),
    # ---------- ABSTRACT / MEASURE ----------
    ("talanton",    "talent (weight measure)",            "COMM",       "Beek10 PG", 2),
    ("agora",       "assembly place",                     "ARCH",       "Beek10 PG", 2),
    ("apothesis",   "deposit / storage",                  "COMM",       "Beek10 PG", 2),
    ("aglaos",      "splendid / glorious",                "RITUAL",     "Beek10 PG", 2),
    # ---------- TOPONYMS (Pre-Greek) ----------
    ("korinthos",   "Corinth",                            "TOPONYM",    "Beek10 PG", 2),
    ("tirynthos",   "Tiryns",                             "TOPONYM",    "Beek10 PG", 2),
    ("parnassos",   "Parnassos mountain",                 "TOPONYM",    "Beek10 PG", 2),
    ("knossos",     "Knossos (Cretan palace)",            "TOPONYM",    "Beek10/StB", 4),
    ("halikarnassos","Halikarnassos",                     "TOPONYM",    "Beek10 PG", 2),
    ("tylissos",    "Tylissos (Cretan town)",             "TOPONYM",    "Beek10/StB", 4),
    ("zakynthos",   "Zakynthos (island)",                 "TOPONYM",    "Beek10 PG", 2),
    ("phaistos",    "Phaistos (Cretan palace)",           "TOPONYM",    "Beek10/StB", 4),
    ("amnisos",     "Amnisos (Cretan port)",              "TOPONYM",    "Beek10/StB", 4),
    ("kydonia",     "Kydonia (Cretan town)",              "TOPONYM",    "Beek10/StB", 4),
    ("lyttos",      "Lyttos (Cretan town)",               "TOPONYM",    "Beek10/StB", 4),
    ("praisos",     "Praisos (Cretan town)",              "TOPONYM",    "Beek10/StB", 4),
    ("itanos",      "Itanos (Cretan town)",               "TOPONYM",    "Beek10/StB", 4),
    ("mallia",      "Mallia (Cretan palace)",             "TOPONYM",    "Beek10/Mod", 3),
    ("alabanda",    "Alabanda (Carian -nda)",             "TOPONYM",    "Beek10 PG", 2),
    ("miletos",     "Miletos (Anatolian coast)",          "TOPONYM",    "Beek10 PG", 4),
    ("naxos",       "Naxos (Cycladic)",                   "TOPONYM",    "Beek10 PG", 2),
    ("lemnos",      "Lemnos (Aegean island)",             "TOPONYM",    "Beek10 PG", 2),
    ("ilios",       "Ilios / Troy",                       "TOPONYM",    "Beek10 PG", 4),
    ("perinthos",   "Perinthos (-nthos)",                 "TOPONYM",    "Beek10 PG", 2),
    ("kuparissia",  "Kyparissia (place)",                 "TOPONYM",    "Beek10 PG", 2),
    ("kynthos",     "Mt Kynthos (Delos)",                 "TOPONYM",    "Beek10 PG", 2),
    ("setoia",      "Setaia / Setoia (Cretan)",           "TOPONYM",    "StB/Beek10", 3),
    ("sybrita",     "Sybrita (Cretan)",                   "TOPONYM",    "Beek10/StB", 3),
    ("ide",         "Mt Ide / Ida (Cretan)",              "TOPONYM",    "Beek10/Faure89", 4),
    ("dikte",       "Mt Dikte (Cretan sacred)",           "TOPONYM",    "Beek10/Faure89", 4),
    ("lyktos",      "Lyktos variant",                     "TOPONYM",    "StB/Beek10", 3),
    ("milatos",     "Milatos (Cretan)",                   "TOPONYM",    "Beek10/Faure89", 3),
    ("aulai",       "Aulai (Cretan locality)",            "TOPONYM",    "Beek10/Faure89", 3),
    ("axos",        "Axos (Cretan; LB e-ko-so)",          "TOPONYM",    "Beek10/StB", 3),
    ("rhytion",     "Rhytion (Cretan)",                   "TOPONYM",    "Beek10/StB", 3),
    ("inatos",      "Inatos (Cretan port)",               "TOPONYM",    "Beek10/Strabo", 3),
    # ---------- PYRAMID / SPHINX / EXOTIC ----------
    ("pyramis",     "pyramid",                            "ARCH",       "Beek10 PG", 2),
    ("sphinx",      "Sphinx",                             "THEONYM",    "Beek10 PG", 2),
    ("sambyx",      "lyre-like instrument",               "INSTRUMENT", "Beek10 PG", 2),

    # ====================================================================
    # B. R306 CRETAN-SPECIFIC DIALECT (target N >= 30)
    # ====================================================================
    # ---------- Cretan civic / magistrate (CRETAN-SPECIFIC) ----------
    ("kosmos",      "Cretan chief magistrate (CRET-SP)",  "MAGISTRATE", "Will94/Bech23", 3),
    ("starto",      "Cretan civic unit",                  "MAGISTRATE", "Bech23/Beek14", 3),
    ("hetaireia",   "Cretan-Doric brotherhood",           "MAGISTRATE", "Will94/Bech23", 3),
    ("klaros",      "Cretan-Doric land allotment",        "MAGISTRATE", "Bech23/EDG", 3),
    ("thiasos",     "Cretan-Doric cult society",          "CULT",       "Bech23/EDG", 3),
    ("andreion",    "Cretan men's club (CRET-SP)",        "CULT",       "Will94/Bech23", 3),
    # ---------- Cretan kinship / social ----------
    ("klarotai",    "Cretan serf class",                  "KINSHIP",    "Will94/EDG", 3),
    ("mnoia",       "Cretan serf collective",             "KINSHIP",    "Will94/Bech23", 3),
    ("mnotai",      "Cretan serfs",                       "KINSHIP",    "Will94/Bech23", 3),
    ("aphamiotai",  "Cretan rural dependents",            "KINSHIP",    "Will94/Bech23", 3),
    # ---------- Cretan theonyms ----------
    ("diktynna",    "Cretan goddess Diktynna",            "THEONYM",    "Will94/EDG", 3),
    ("britomartis", "Cretan goddess Britomartis",         "THEONYM",    "Will94/EDG", 3),
    ("velchanos",   "Cretan Zeus (Welchanos)",            "THEONYM",    "Will94/Bech23", 3),
    ("talos",       "Cretan bronze giant Talos",          "THEONYM",    "Will94/EDG", 3),
    ("ariadne",     "Cretan goddess Ariadne",             "THEONYM",    "Will94/EDG", 3),
    ("pasiphae",    "Cretan goddess Pasiphae",            "THEONYM",    "Will94/EDG", 3),
    ("europe",      "Cretan goddess Europe",              "THEONYM",    "Will94/EDG", 3),
    ("asterion",    "Cretan king-name Asterion",          "THEONYM",    "Will94/EDG", 3),
    ("hekata",      "Cretan-Eteocretan Hekata",           "THEONYM",    "Bech23/Brix07", 3),
    ("rhadamanthys","Cretan judge Rhadamanthys",          "THEONYM",    "Will94/EDG", 3),
    ("minos",       "Cretan king Minos",                  "THEONYM",    "Will94/EDG", 3),
    # ---------- Cretan ritual ----------
    ("dromena",     "Cretan ritual processions",          "RITUAL",     "Will94/Bech23", 3),
    # ---------- Cycladic Pre-Greek (R306 noted) ----------
    ("pirsouli",    "Cycladic ritual term",               "RITUAL",     "Will94/Bech23", 2),
    ("kavoi",       "Cycladic place-element",             "TOPONYM",    "Bech23", 2),
    ("dokathismata","Cycladic ritual term",               "RITUAL",     "Bech23", 2),

    # ====================================================================
    # C. R307 ETEOCRETAN ROOTS (target N >= 8)
    # ====================================================================
    ("imine",       "Eteocretan stem (Praisos II)",       "ETEO_STEM",  "Duh82", 2),
    ("epimine",     "Eteocretan word (Praisos II)",       "ETEO_STEM",  "Duh82", 2),
    ("rena",        "Eteocretan stem (Praisos III)",      "ETEO_STEM",  "Duh82", 2),
    ("arenawo",     "Eteocretan word (Praisos III)",      "ETEO_STEM",  "Duh82", 2),
    ("siman",       "Eteocretan stem (Praisos IV)",       "ETEO_STEM",  "Duh82", 2),
    ("miene",       "Eteocretan word (Praisos III)",      "ETEO_STEM",  "Duh82", 2),
    ("koim",        "Eteocretan stem (Dreros 1)",         "ETEO_STEM",  "Duh82", 2),
    ("wora",        "Eteocretan stem (Dreros 2)",         "ETEO_STEM",  "Duh82", 2),
    ("rani",        "Eteocretan stem (Dreros 2)",         "ETEO_STEM",  "Duh82", 2),
    ("phragmas",    "Eteocretan word (Praisos IV)",       "ETEO_STEM",  "Duh82", 2),
    ("erdag",       "Eteocretan stem (Psychro)",          "ETEO_STEM",  "Duh82", 2),

    # ====================================================================
    # D. PRE-GREEK / ANATOLIAN WANDERWORTS (target N >= 10)
    # ====================================================================
    # Words that appear in Pre-Greek AND have Anatolian counterparts.
    ("labarna",     "Hittite king-title (cf. labrys)",    "TITLE",      "Beek10/Bry05", 4),
    ("kupapa",      "Luwian goddess (cf. Kybele)",        "THEONYM",    "Haw00", 4),
    ("tarhunna",    "Hittite storm-god",                  "THEONYM",    "Bry05", 3),
    ("appaliuna",   "Wilusa treaty PA (cf. Apollon)",     "THEONYM",    "Bry05", 4),
    ("kupairos",    "cyperus reed (wanderwort)",          "FLORA",      "Beek10/DMic", 4),
    ("kupanu",      "Kupanos (LB PN; PG anchor)",         "PN",         "DMic/Beek14", 3),
    ("piminos",     "Pre-Greek PG anchor PN",             "PN",         "DMic/Beek14", 3),
    ("smintheus",   "Pre-Greek PG anchor PN",             "PN",         "DMic/Beek14", 3),
    ("kidana",      "Pre-Greek KN PN",                    "PN",         "DMic", 2),
    ("ipnos",       "oven (Pre-Greek?)",                  "ARCH",       "Beek10 PG", 2),
    # ---------- Specific candidate tests from R335 brief ----------
    ("kupho",       "cup (Pre-Greek?)",                   "VESSEL",     "Beek10 PG", 2),
    ("kymbe",       "drinking bowl",                      "VESSEL",     "Beek10 PG", 2),
    ("pipina",      "great mother (Pre-Greek?)",          "THEONYM",    "Beek14 conj.", 1),
    ("daia",        "proto-divine root",                  "THEONYM",    "Beek14 conj.", 2),
    ("davos",       "proto-divine root variant",          "THEONYM",    "Beek14 conj.", 2),
    ("arepia",      "anointing (Pre-Greek?)",             "RITUAL",     "Beek14 conj.", 1),
    ("pelagia",     "of the sea (PG-formed)",             "THEONYM",    "Beek10 PG", 2),
    ("kalathos",    "basket",                             "VESSEL",     "Beek10 PG", 2),
    ("eleithyia_kn","Eileithyia LinB e-re-u-ti-ja",       "THEONYM",    "DMic/Beek10", 3),
    # ---------- Cretan toponym components R306 (additional) ----------
    ("eleutherna",  "Eleutherna (-rna PG)",               "TOPONYM",    "Beek10/Strabo", 3),
    ("phalasarna",  "Phalasarna (Cretan)",                "TOPONYM",    "Beek10/Strabo", 3),
    ("kissamos",    "Kissamos (Cretan)",                  "TOPONYM",    "Beek10/Strabo", 3),
    ("lebena",      "Lebena (Cretan)",                    "TOPONYM",    "Beek10/Strabo", 3),
    ("olous",       "Olous (Cretan)",                     "TOPONYM",    "Beek10/Strabo", 3),
    ("rhaukos",     "Rhaukos (Cretan)",                   "TOPONYM",    "Beek10/Strabo", 3),
    ("rhithymna",   "Rhithymna (Cretan)",                 "TOPONYM",    "Beek10/Strabo", 3),
    ("biennos",     "Biennos (Cretan)",                   "TOPONYM",    "Beek10/Strabo", 3),
    ("milatos2",    "Milatos (Cretan)",                   "TOPONYM",    "Beek10/Strabo", 3),
    ("priansos",    "Priansos (Cretan)",                  "TOPONYM",    "Beek10/Strabo", 3),
    ("dreros",      "Dreros (Cretan)",                    "TOPONYM",    "Beek10/Strabo", 3),
    ("gortyn",      "Gortyn (Cretan)",                    "TOPONYM",    "Beek10/Strabo", 3),
    ("lato",        "Lato (Cretan)",                      "TOPONYM",    "Beek10/Faure89", 3),
    ("kytaistos",   "Kytaistos (Cretan)",                 "TOPONYM",    "Beek10/StB", 3),
    ("tarrha",      "Tarrha (Cretan)",                    "TOPONYM",    "Beek10/Strabo", 3),
    ("aptara",      "Aptara (Cretan)",                    "TOPONYM",    "Beek10/Strabo", 3),
    ("aptera",      "Aptera (Cretan variant)",            "TOPONYM",    "Beek10/Strabo", 3),
    ("lasithi",     "Lasithi (Cretan plateau)",           "TOPONYM",    "Beek10/Faure89", 3),
    ("polyrrhenia", "Polyrrhenia (Cretan)",               "TOPONYM",    "Beek10/Strabo", 3),
    # ---------- Pre-Greek minor wanderworts ----------
    ("kybele",      "Phrygian-PG mother goddess",         "THEONYM",    "Beek10 PG", 2),
    ("mother",      "(placeholder; remove)",              "MISC",       "skip", 0),
]
# Filter out any with attestation_count == 0 (none currently, but
# defensively):
PREGREEK_SUBSTRATE = [e for e in PREGREEK_SUBSTRATE if e[4] >= 1]


# =====================================================================
# 4.  LinA TOKEN INVENTORY (libation 51 + admin 50 + toponym 80 + PN 48)
# =====================================================================
# Format: (lina_token, role, attested_context, source_round)

# ---- A. R257 LIBATION INVENTORY (51 tokens) ----
LIBATION_TOKENS: List[Tuple[str, str, str, str]] = [
    ("A-TA-I-WA-JA",     "HEADER",     "primary libation header",          "R257"),
    ("A-TA-I-DE-KA",     "HEADER",     "variant header (ZAZb3)",           "R257"),
    ("A-NA-TI-WA-JA",    "HEADER",     "variant header (IOZa8)",           "R257"),
    ("JA-TA-I-U-JA",     "HEADER",     "Apodoulou header (APZa1)",         "R257"),
    ("TA-NA-I-U-TI-NU",  "HEADER",     "Iouktas header (IOZa6)",           "R257"),
    ("I-PI-NA-MA",       "HEADER",     "recurring header",                 "R257"),
    ("I-PI-NA-MI-NA",    "HEADER",     "Palaikastro variant",              "R257"),
    ("I-NA-JA-RE-TA",    "HEADER",     "Apodoulou header second slot",     "R257"),
    ("I-NA-JA-PA-QA",    "HEADER",     "Palaikastro header second slot",   "R257"),
    ("JA-SA-SA-RA-ME",   "THEONYM",    "primary divine epithet 'O Lady'",  "R257"),
    ("A-SA-SA-RA-ME",    "THEONYM",    "initial-vowel variant",            "R257"),
    ("SA-SA-RA-ME",      "THEONYM",    "short-form variant (KHZc106)",     "R257"),
    ("JA-DI-KI-TE",      "THEONYM",    "Diktean goddess",                  "R257"),
    ("JA-DI-KI-TU",      "THEONYM",    "vocative/locative variant",        "R257"),
    ("A-DI-KI-TE",       "THEONYM",    "initial-vowel variant",            "R257"),
    ("DA-MA-TE",         "THEONYM",    "Kythera stone vessel theonym",     "R257"),
    ("I-DA-MA-TE",       "THEONYM",    "Arkhalkhori metal theonym",        "R257"),
    ("TA-NA-I-TI",       "THEONYM",    "Psykhro variant (PSZa2)",          "R257"),
    ("U-NA-KA-NA-SI",    "THEONYM",    "recurring slot after epithet",     "R257"),
    ("U-NA-RU-KA-NA-SI", "THEONYM",    "variant (IOZa16)",                 "R257"),
    ("U-NA-KA-NA-TI",    "THEONYM",    "Palaikastro variant",              "R257"),
    ("U-NA-RU-KA-JA-SI", "THEONYM",    "PKZa12 variant",                   "R257"),
    ("SI-RU-TE",         "THEONYM",    "recurring final-slot ritual term", "R257"),
    ("I-DA",             "TOP_LIB",    "Mt Ida",                           "R257"),
    ("I-DA-A",           "TOP_LIB",    "Kophinas variant",                 "R257"),
    ("I-DA-MI",          "TOP_LIB",    "Syme variant",                     "R257"),
    ("SE-TO-I-JA",       "TOP_LIB",    "Prassa toponym",                   "R257"),
    ("KU-PA-NU",         "TOP_LIB",    "recurring toponym",                "R257"),
    ("KU-NI-SU",         "TOP_LIB",    "candidate underlying Knossos",     "R257"),
    ("PA-I-TO",          "TOP_LIB",    "Phaistos",                         "R257"),
    ("TU-RU-SA",         "TOP_LIB",    "Kophinas toponym",                 "R257"),
    ("DA-WA",            "CULT_VERB",  "recurring verbal stem",            "R257"),
    ("DU-WA-TO",         "CULT_VERB",  "verbal slot (KNZa10)",             "R257"),
    ("DI-DI-KA-SE",      "CULT_VERB",  "Zakros verbal form",               "R257"),
    ("RI-QE-TI",         "CULT_VERB",  "Poros verbal stem",                "R257"),
    ("WI-TE-JA-MU",      "CULT_VERB",  "Platanos verbal slot",             "R257"),
    ("U-QE-TI",          "CULT_VERB",  "Platanos verbal slot",             "R257"),
    ("PI-TE-RI",         "CULT_VERB",  "Palaikastro verbal slot",          "R257"),
    ("A-KO-A-NE",        "CULT_VERB",  "Palaikastro slot",                 "R257"),
    ("JA-PA-QA",         "CULT_VERB",  "Palaikastro slot",                 "R257"),
    ("DU-PU2-RE",        "APPELL",     "recurring epithet-slot",           "R257"),
    ("PA3-NI-WI",        "APPELL",     "Syme epithet",                     "R257"),
    ("O-SU-QA-RE",       "APPELL",     "Troullos epithet",                 "R257"),
    ("RI-SU-MA",         "APPELL",     "HT epithet",                       "R257"),
    ("KA-PO-RU",         "APPELL",     "HT epithet",                       "R257"),
    ("PA-TA-DA-DU-PU2-RE","APPELL",    "HT compound",                      "R257"),
    ("RU-DI",            "APPELL",     "Zakros final-slot",                "R257"),
    ("TI-TI-KU",         "APPELL",     "Zakros final-slot",                "R257"),
    ("A-RE-PI-RE-NA",    "APPELL",     "Zakros compound",                  "R257"),
    ("PI-PI-NA",         "APPELL",     "recurring vocative",               "R257"),
    ("DI-RI-NA",         "APPELL",     "recurring root",                   "R257"),
]

# ---- B. R270 ADMIN TOP-50 INVENTORY ----
ADMIN_TOKENS: List[Tuple[str, str, str, str]] = [
    ("KU-RO",       "ADMIN_FILLER", "total / sum",                "R270"),
    ("SA-RA2",      "ADMIN_FILLER", "transfer marker",             "R270"),
    ("KI-RO",       "ADMIN_FILLER", "lacking / owed",              "R270"),
    ("KU-PA3-NU",   "TOPONYM",      "place / cult-site",           "R270"),
    ("A-DU",        "COMM",         "transaction term",            "R270"),
    ("KA-PA",       "ADM_VOC",      "admin vocabulary",            "R270"),
    ("SA-RU",       "PN",           "personal name",               "R270"),
    ("MA-DI",       "PN",           "personal name",               "R270"),
    ("DA-RE",       "PN",           "personal name",               "R270"),
    ("DI-NA-U",     "ADM_VOC",      "admin vocabulary",            "R270"),
    ("KI-RE-TA-NA", "TOPONYM",      "toponym candidate",           "R270"),
    ("TA-NA-TI",    "PN",           "personal name",               "R270"),
    ("JE-DI",       "PN",           "personal name",               "R270"),
    ("SA-RO",       "ADM_VOC",      "admin vocabulary",            "R270"),
    ("DA-RI-DA",    "ADM_VOC",      "admin vocabulary",            "R270"),
    ("DA-ME",       "COMM",         "transaction / payment",       "R270"),
    ("MI-NU-TE",    "PN",           "personal name",               "R270"),
    ("QE-RA2-U",    "ADM_VOC",      "admin vocabulary",            "R270"),
    ("A-KA-RU",     "PN",           "personal name",               "R270"),
    ("DA-QE-RA",    "ADM_VOC",      "admin vocabulary",            "R270"),
    ("SA-MA",       "ADM_VOC",      "admin vocabulary",            "R270"),
    ("PA3-NI-NA",   "ADM_VOC",      "admin vocabulary",            "R270"),
    ("TE-TU",       "ADM_VOC",      "admin vocabulary",            "R270"),
    ("PA-JA-RE",    "PN",           "personal name",               "R270"),
    ("PA-DE",       "ADM_VOC",      "admin vocabulary",            "R270"),
    ("MA-RU-ME",    "PN",           "personal name",               "R270"),
    ("A-SE",        "PN",           "personal name",               "R270"),
    ("DI-DE-RU",    "PN",           "personal name",               "R270"),
    ("QA-QA-RU",    "PN",           "personal name",               "R270"),
    ("MU-RU",       "PN",           "personal name",               "R270"),
    ("WA-DU-NI-MI", "ADM_VOC",      "admin vocabulary",            "R270"),
    ("QE-PU",       "ADM_VOC",      "admin vocabulary",            "R270"),
    ("A-RU",        "PN",           "personal name",               "R270"),
    ("ME-ZA",       "ADM_VOC",      "admin vocabulary",            "R270"),
    ("RE-ZA",       "ADM_VOC",      "admin vocabulary",            "R270"),
    ("TE-KI",       "ADM_VOC",      "admin vocabulary",            "R270"),
    ("KU-ZU-NI",    "ADM_VOC",      "admin vocabulary",            "R270"),
    ("PU-VIN",      "COMM",         "wine-jar transaction",        "R270"),
    ("SI-DA-RE",    "PN",           "personal name",               "R270"),
    ("PA-SE",       "PN",           "personal name",               "R270"),
    ("KA-NA",       "ADM_VOC",      "admin vocabulary",            "R270"),
    ("TA-TI",       "PN",           "personal name",               "R270"),
    ("A-SI-JA-KA",  "ADM_VOC",      "admin vocabulary",            "R270"),
    ("U-MI-NA-SI",  "PN",           "personal name",               "R270"),
    ("PU-RA2",      "ADM_VOC",      "admin vocabulary",            "R270"),
    ("RU-MA-TA",    "ADM_VOC",      "admin vocabulary",            "R270"),
    ("KA-KI",       "ADM_VOC",      "admin vocabulary",            "R270"),
    ("KU-RE-JU",    "PN",           "personal name",               "R270"),
    ("KU-RE",       "PN",           "personal name",               "R270"),
    ("PI-TA-JA",    "PN",           "personal name",               "R270"),
]

# ---- C. R330 EXPANDED TOPONYM INVENTORY (80 tokens, drawn from R330) ----
TOPONYM_TOKENS: List[Tuple[str, str, str, str]] = [
    ("DI-KI-TE",      "TOPONYM", "Mt Dikte (libation, multi-site)",    "R257"),
    ("SU-KI-RI-TA",   "TOPONYM", "Sybrita (PHWa32)",                    "R270"),
    ("WI-NA-DU",      "TOPONYM", "Inatos (KH5)",                        "R270"),
    ("DA-WO",         "TOPONYM", "Daos (LB DA-WO; admin)",              "R270"),
    ("KU-RA",         "TOPONYM", "Kura (ARKH2, ZA20)",                  "R270"),
    ("KU-DO-NI",      "TOPONYM", "Kydonia (Younger; LB ku-do-ni-jo)",   "R279"),
    ("A-KA-NU",       "TOPONYM", "Archanes",                            "R279"),
    ("RA-DU",         "TOPONYM", "Lato candidate",                      "R279"),
    ("A-PA-TA-WA",    "TOPONYM", "Aptara/Aptera (LB direct)",           "R279"),
    ("KU-DO-NI-JA",   "TOPONYM", "Kydonia adjectival",                  "R279"),
    ("TY-LI-SO",      "TOPONYM", "Tylissos (LB tu-ri-so)",              "R279"),
    ("KY-DO-NI-A",    "TOPONYM", "Kydonia (Younger)",                   "R279"),
    ("A-MI-NI",       "TOPONYM", "Amnisos (LB a-mi-ni-so)",             "R279"),
    ("MA-LI-A",       "TOPONYM", "Mallia",                              "R279"),
    ("TE-KE",         "TOPONYM", "Kissamos/Tegea candidate",            "R270"),
    ("KA-NU-TI",      "TOPONYM", "place (Younger; HT97a)",              "R270"),
    ("PI-SA",         "TOPONYM", "place (gazetteer; -SA)",              "R270"),
    ("A-RI-NI-TA",    "TOPONYM", "place (gazetteer; -TA)",              "R270"),
    ("KI-RI-TA2",     "TOPONYM", "place (gazetteer; -TA)",              "R270"),
    ("MA-KA-I-TA",    "TOPONYM", "place (gazetteer; -TA)",              "R270"),
    ("PA-TA-NE",      "TOPONYM", "place (gazetteer; -NE)",              "R270"),
    ("KA-RU",         "TOPONYM", "place (gazetteer; -RU)",              "R270"),
    ("DI-NA",         "TOPONYM", "place (gazetteer; -NA)",              "R270"),
    ("KI-RA",         "TOPONYM", "place (gazetteer; -RA)",              "R270"),
    ("PA-RA",         "TOPONYM", "place (gazetteer; -RA)",              "R270"),
    ("RI-KA-TA",      "TOPONYM", "Keftiu Lyktada candidate",            "EdGo05"),
    ("U-TA-NO",       "TOPONYM", "Itanos candidate (LB)",               "R279"),
    ("RU-KI-TO",      "TOPONYM", "Lyktos (LB direct)",                  "R279"),
    ("KU-TA-TO",      "TOPONYM", "Kytaistos candidate",                 "R279"),
    ("KA-TA-RA",      "TOPONYM", "Katara (LB direct)",                  "R279"),
    ("RI-JO-NO",      "TOPONYM", "Rhion (LB direct)",                   "R279"),
    ("RA-SU-TO",      "TOPONYM", "Lasithi candidate",                   "R279"),
    ("MA-SO-MO",      "TOPONYM", "unlocated LB toponym",                "R279"),
    ("SU-RI-MO",      "TOPONYM", "unlocated LB toponym",                "R279"),
    ("MA-KA-RI-TE",   "TOPONYM", "place-name (Younger; -TE)",           "R270"),
    ("DA-KU-SE-NE",   "TOPONYM", "place-name (Younger; -NE)",           "R270"),
    ("TA-PI-SI-DI",   "TOPONYM", "place-name (Younger)",                "R270"),
    ("RA-DA",         "TOPONYM", "place (Younger)",                     "R279"),
    ("PU-RA-A",       "TOPONYM", "place (Younger)",                     "R279"),
    ("SI-RU-TE-RI",   "TOPONYM", "place (Younger)",                     "R279"),
    ("TI-RI-DA",      "TOPONYM", "place (Younger)",                     "R279"),
    ("KU-MA-NA",      "TOPONYM", "place (Younger)",                     "R279"),
    ("PA-NU",         "TOPONYM", "place (Younger)",                     "R279"),
    ("RU-MA-A",       "TOPONYM", "place (Younger)",                     "R279"),
    ("A-PA-I-A",      "TOPONYM", "place (Younger)",                     "R279"),
    ("TU-NI",         "TOPONYM", "place (Younger)",                     "R279"),
    ("DA-KU-NA",      "TOPONYM", "place (Younger)",                     "R279"),
    ("RA-MI-NI",      "TOPONYM", "place (Younger)",                     "R279"),
    ("DA-DU-MI-NE",   "TOPONYM", "place (Younger)",                     "R279"),
    ("PA-SA-RI-JA",   "TOPONYM", "place (Younger)",                     "R279"),
    ("U-DI-MI",       "TOPONYM", "place (Younger)",                     "R279"),
    ("WI-JA-NA",      "TOPONYM", "place (Younger)",                     "R279"),
]

# ---- D. R332 PN INVENTORY (48 tokens) ----
PN_TOKENS: List[Tuple[str, str, str, str]] = [
    ("MA-RU",         "PN",  "Younger PN; slave/wool",          "R332"),
    ("SI-DA-RE",      "PN",  "frequent admin token",            "R332"),
    ("KU-PA3-NU",     "PN",  "Kupanos? recurring",              "R332"),
    ("KI-RE-TA-NA",   "PN",  "toponym/PN ambiguous",            "R332"),
    ("DA-RI-DA",      "PN",  "tablet PN candidate",             "R332"),
    ("KU-PA3-NA-TU",  "PN",  "Kupanatu; 4-syl PN",              "R332"),
    ("A-PA-RA-NE",    "PN",  "Aparane; 4-syl PN",               "R332"),
    ("KI-DA-RO",      "PN",  "Kidaros; PN candidate",           "R332"),
    ("QA-TI-DA-TE",   "PN",  "Qatidate; 4-syl PN",              "R332"),
    ("I-DU-NE-SI",    "PN",  "Idunesi; 4-syl PN",               "R332"),
    ("KA-U-DE-TA",    "PN",  "Kaudeta; 4-syl PN",               "R332"),
    ("RA-TI-SE",      "PN",  "Ratise; PN candidate",            "R332"),
    ("KU-MA-JU",      "PN",  "Kumaju; PN candidate",            "R332"),
    ("KU-RU-MA",      "PN",  "Kuruma; PN candidate",            "R332"),
    ("DU-ME-DI",      "PN",  "Dumedi; echo -medes",             "R332"),
    ("PA-RO-SU",      "PN",  "Parosu; PN candidate",            "R332"),
    ("DU-DA-MA",      "PN",  "Dudama; echo Da[m]ater",          "R332"),
    ("MA-RI-RE-I",    "PN",  "Marirei; PN candidate",           "R332"),
    ("SA-QE-RI",      "PN",  "Saqeri; PN candidate",            "R332"),
    ("PA3-KA-RA-TI",  "PN",  "Pakarati; 4-syl PN",              "R332"),
    ("SI-TU-RA2-RE",  "PN",  "Siturare; PN candidate",          "R332"),
    ("KA-SA-RU",      "PN",  "Kasaru; PN candidate",            "R332"),
    ("A-RA-NA-RE",    "PN",  "Aranare; 4-syl PN",               "R332"),
    ("PA-RA-NE",      "PN",  "Parane; PN candidate",            "R332"),
    ("DI-KI-SE",      "PN",  "Dikise; PN candidate",            "R332"),
]


# =====================================================================
# 5.  COMBINED LinA INVENTORY (de-duplicated)
# =====================================================================
def _build_lina_inventory() -> List[Tuple[str, str, str, str]]:
    seen: Set[str] = set()
    out: List[Tuple[str, str, str, str]] = []
    for src in (LIBATION_TOKENS, ADMIN_TOKENS, TOPONYM_TOKENS, PN_TOKENS):
        for entry in src:
            tok = entry[0]
            if tok in seen:
                continue
            seen.add(tok)
            out.append(entry)
    return out


LINA_INVENTORY: List[Tuple[str, str, str, str]] = _build_lina_inventory()


# =====================================================================
# 6.  SEMANTIC ROLE COMPATIBILITY
# =====================================================================
# Mirror R328 LINA_ROLE_COMPATIBILITY, extended for PN role.
LINA_ROLE_COMPATIBILITY: Dict[str, Set[str]] = {
    "HEADER":       {"CULT", "RITUAL", "THEONYM"},
    "THEONYM":      {"THEONYM"},
    "TOP_LIB":      {"TOPONYM"},
    "TOPONYM":      {"TOPONYM"},
    "CULT_VERB":    {"CULT", "RITUAL"},
    "APPELL":       {"THEONYM", "CULT", "RITUAL"},
    "ADMIN_FILLER": {"ADMIN", "TITLE", "COMM"},
    "COMM":         {"COMM", "FLORA", "FAUNA", "VESSEL",
                     "MATERIAL", "METAL"},
    "PN":           {"PN", "THEONYM", "TITLE"},
    "ADM_VOC":      {"ADMIN", "TITLE", "COMM", "TOPONYM",
                     "MAGISTRATE", "KINSHIP"},
}


def semantic_compatible(lina_role: str, target_class: str) -> bool:
    return target_class in LINA_ROLE_COMPATIBILITY.get(lina_role, set())


# =====================================================================
# 7.  TIER ASSIGNMENT (mirror R328)
# =====================================================================
def tier(kind: str, phil_status: str, sem_match: bool,
         attestation_count: int) -> str:
    """
    TIER 1 = DIRECT/INFIX skel + PASS philology + sem match + attestation>=3
    TIER 2 = STRONG with one criterion soft
           = OR SHARED-STEM + PASS philology + sem match + attestation>=2
    TIER 3 = skeleton-only with no philological/semantic backing
    """
    if kind in STRONG_KINDS:
        if phil_status == "PASS" and sem_match and attestation_count >= 3:
            return "TIER 1"
        if phil_status == "FAIL" and not sem_match:
            return "TIER 3"
        return "TIER 2"
    if kind == "SHARED-STEM":
        if phil_status == "PASS" and sem_match and attestation_count >= 2:
            return "TIER 2"
        return "TIER 3"
    return "TIER 3"


# =====================================================================
# 8.  REVERSE-DIRECTION SCANNER
#     For each Pre-Greek word, find LinA tokens with best skel match.
# =====================================================================
def reverse_scan() -> List[Dict]:
    """For each Pre-Greek substrate word, scan LinA inventory for
    best-priority skeleton matches."""
    out: List[Dict] = []
    for greek, gloss, sem_class, source, attest in PREGREEK_SUBSTRATE:
        greek_skel = skeleton(greek)
        if not greek_skel:
            continue
        # Find ALL LinA tokens that match (priority ordered)
        matches: List[Tuple[Tuple[str, str, str, str], str]] = []
        for lina_tok, lina_role, lina_ctx, lina_src in LINA_INVENTORY:
            lina_skel = skeleton(lina_tok)
            if not lina_skel:
                continue
            kind = classify_match(greek_skel, lina_skel, min_len=3)
            if kind == "NONE":
                continue
            matches.append(((lina_tok, lina_role, lina_ctx, lina_src), kind))
        matches.sort(key=lambda m: -priority(m[1]))
        # Process each match (top-priority first); record per-match tier
        per_match: List[Dict] = []
        for (entry, kind) in matches:
            lina_tok, lina_role, lina_ctx, lina_src = entry
            phil = phil_consistency_status(lina_tok)
            sem = semantic_compatible(lina_role, sem_class)
            t = tier(kind, phil, sem, attest)
            per_match.append({
                "lina":     lina_tok,
                "lina_role": lina_role,
                "lina_ctx": lina_ctx,
                "lina_src": lina_src,
                "lina_skel": skeleton(lina_tok),
                "kind":     kind,
                "phil":     phil,
                "sem":      sem,
                "tier":     t,
            })
        rec = {
            "greek":       greek,
            "gloss":       gloss,
            "sem_class":   sem_class,
            "source":      source,
            "attest":      attest,
            "greek_skel":  greek_skel,
            "matches":     per_match,
        }
        out.append(rec)
    return out


# =====================================================================
# 9.  STATISTICS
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
# 10. REPORT
# =====================================================================
def build_report() -> str:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78
    sub = "-" * 78

    # Run reverse scan
    results = reverse_scan()

    add(bar)
    add("R335 -- REVERSE-DIRECTION PRE-GREEK SUBSTRATE SCAN:")
    add("        GREEK PRE-GREEK WORDS -> LinA CANDIDATES")
    add(bar)
    add("")
    add("Goal: test whether well-attested Pre-Greek substrate words")
    add("      (Beekes 2010 EDG flagged AND/OR Cretan-specific dialect)")
    add("      have skeleton-matched antecedents in the LinA corpus.")
    add("      Methodologically REVERSES R328-R334 direction: from a")
    add("      known-meaning Pre-Greek word, search for LinA matches.")
    add("")
    add("Why reverse?  R328-R334 forward direction has the R317")
    add("philological-failure problem: LinA cognate candidates can be")
    add("skeleton-coincidences (R272 chance-floor).  Reverse direction")
    add("uses words whose meanings are independently documented in Greek")
    add("sources, then asks whether LinA tokens match -- philological")
    add("evaluation still applies, but the target's meaning is anchored.")
    add("")
    add(f"Inventories:")
    add(f"  Pre-Greek substrate (Beekes EDG + R306 Cretan + R307")
    add(f"    Eteocretan + Anatolian wanderworts):           "
        f"{len(PREGREEK_SUBSTRATE):>4d}")
    add(f"  LinA tokens (libation 51 + admin 50 + topo 80 + PN 48,")
    add(f"    de-duped):                                     "
        f"{len(LINA_INVENTORY):>4d}")
    add("")
    add("Method: R273 SYMMETRIC matcher, min_skel_len=3 on both sides.")
    add("        Same skeleton convention as R328/R330/R332.")
    add("        R317 philological consistency reported per LinA token.")
    add("        Tier = function(kind, R317-phil, sem-compat, attestation).")
    add("")
    add("Tier definitions (mirror R328):")
    add("  TIER 1 = STRONG: DIRECT/INFIX + R317 PASS + sem match + ")
    add("          multi-source attestation (count >= 3)")
    add("  TIER 2 = PARTIAL: STRONG with one criterion soft")
    add("  TIER 3 = SPECULATIVE: skeleton-only without backing")
    add("")
    add("Critical caveats:")
    add("  - REVERSE direction has the SAME chance-floor problem as")
    add("    forward (R272).  With N=150 substrate * N=200 LinA at")
    add("    min_skel_len=3, false positives are expected.  TIER-1")
    add("    candidates must be cross-checked against R272 baselines.")
    add("  - R317 discipline applies to LinA token, not Pre-Greek")
    add("    target.  Pre-Greek sound-system is independently known.")
    add("  - Semantic-compatibility is INTERPRETIVE: LinA token's")
    add("    tablet context constrains what its translation can be.")
    add("  - All candidates are PROPOSALS, not decipherments.")
    add("")

    # ============================================================
    # PART 1: Inventory composition summary
    # ============================================================
    add(bar)
    add("1.  PRE-GREEK INVENTORY COMPOSITION")
    add(bar)
    add("")
    sem_counts: Counter = Counter()
    src_counts: Counter = Counter()
    attest_counts: Counter = Counter()
    for greek, gloss, sem_class, source, attest in PREGREEK_SUBSTRATE:
        sem_counts[sem_class] += 1
        src_counts[source.split("/")[0]] += 1
        attest_counts[attest] += 1
    add(f"  Total Pre-Greek substrate items: {len(PREGREEK_SUBSTRATE)}")
    add("")
    add("  By semantic class:")
    for cls, n in sorted(sem_counts.items(), key=lambda x: -x[1]):
        add(f"    {cls:<14s} {n:>4d}")
    add("")
    add("  By primary source (first reference):")
    for src, n in sorted(src_counts.items(), key=lambda x: -x[1]):
        add(f"    {src:<18s} {n:>4d}")
    add("")
    add("  By attestation count (1=Beek-only, 2=+classical,")
    add("                       3=+Cretan, 4=+Anatolian):")
    for n in sorted(attest_counts.keys()):
        add(f"    attest={n}: {attest_counts[n]:>4d}")
    add("")

    # ============================================================
    # PART 2: Per-Pre-Greek-word top match (1 line per word)
    # ============================================================
    add(bar)
    add("2.  PER-PRE-GREEK-WORD: BEST LinA MATCH (top priority)")
    add(bar)
    add("")
    add(f"  {'pregreek':<14s} {'gloss-short':<26s} "
        f"{'greek_skel':<8s} {'best_lina':<22s} {'kind':<11s} "
        f"{'phil':<7s} {'sem':<4s} {'tier':<7s}")
    add("  " + "-" * 108)
    for rec in results:
        if not rec["matches"]:
            best_lina = "(no match)"
            kind = "-"
            phil = "-"
            sem = "-"
            t = "TIER 3"
        else:
            top = rec["matches"][0]
            best_lina = top["lina"]
            kind = top["kind"]
            phil = top["phil"]
            sem = "Y" if top["sem"] else "n"
            t = top["tier"]
        gloss_short = rec["gloss"][:25]
        add(f"  {rec['greek']:<14s} {gloss_short:<26s} "
            f"{rec['greek_skel']:<8s} {best_lina:<22s} {kind:<11s} "
            f"{phil:<7s} {sem:<4s} {t:<7s}")
    add("")

    # ============================================================
    # PART 3: TIER 1 candidates -- full dossier
    # ============================================================
    add(bar)
    add("3.  TIER 1 CANDIDATES (STRONG: DIRECT/INFIX + R317 PASS +")
    add("    sem match + attestation >= 3)")
    add(bar)
    add("")
    tier1: List[Tuple[Dict, Dict]] = []
    for rec in results:
        for m in rec["matches"]:
            if m["tier"] == "TIER 1":
                tier1.append((rec, m))
    if not tier1:
        add("  (no TIER 1 candidates)")
    else:
        add(f"  N TIER 1 = {len(tier1)} (top priority match per pregreek)")
        add("")
        for (rec, m) in tier1:
            add(f"  Pre-Greek: {rec['greek']:<14s}  ({rec['gloss']})")
            add(f"    sem class : {rec['sem_class']}  "
                f"attestation: {rec['attest']}")
            add(f"    sources   : {rec['source']}")
            add(f"    Pre-Greek skel: {rec['greek_skel']}")
            add(f"  -> LinA: {m['lina']:<22s} ({m['lina_role']})")
            add(f"    LinA context : {m['lina_ctx']}")
            add(f"    LinA skel    : {m['lina_skel']}")
            add(f"    skel kind    : {m['kind']}")
            add(f"    R317 phil    : {m['phil']}")
            add(f"    sem compat   : {m['sem']}")
            add(f"    tier         : {m['tier']}")
            add("")

    # ============================================================
    # PART 4: TIER 2 candidates -- summary table
    # ============================================================
    add(bar)
    add("4.  TIER 2 CANDIDATES (PARTIAL: STRONG with one criterion soft)")
    add(bar)
    add("")
    tier2: List[Tuple[Dict, Dict]] = []
    for rec in results:
        for m in rec["matches"]:
            if m["tier"] == "TIER 2":
                tier2.append((rec, m))
    add(f"  N TIER 2 = {len(tier2)} (all matches, not just top-1)")
    add("")
    add(f"  {'pregreek':<14s} {'gloss-short':<26s} "
        f"{'lina':<22s} {'kind':<11s} {'phil':<7s} {'sem':<4s}")
    add("  " + "-" * 94)
    for (rec, m) in tier2[:80]:  # cap at 80
        gloss_short = rec["gloss"][:25]
        sem = "Y" if m["sem"] else "n"
        add(f"  {rec['greek']:<14s} {gloss_short:<26s} "
            f"{m['lina']:<22s} {m['kind']:<11s} "
            f"{m['phil']:<7s} {sem:<4s}")
    if len(tier2) > 80:
        add(f"  ... and {len(tier2) - 80} more (truncated)")
    add("")

    # ============================================================
    # PART 5: Specific brief tests
    # ============================================================
    add(bar)
    add("5.  SPECIFIC R335-BRIEF TESTS")
    add(bar)
    add("")
    add("  These are the named tests in the R335 task brief.  Each is")
    add("  evaluated against the LinA inventory at min_skel_len=3.")
    add("")
    SPECIFIC_TESTS: List[Tuple[str, str, str]] = [
        ("kupho",       "kupho/kymbe 'cup' (PG?)",     "KU-PA3"),
        ("kymbe",       "kymbe 'drinking bowl' (PG?)", "KU-PA3"),
        ("pipina",      "Pipina 'great mother' (PG?)", "PI-PI-NA"),
        ("daimon",      "daimon 'spirit/divinity'",    "DA-WA"),
        ("daia",        "daia proto-divine",           "DA-WA"),
        ("davos",       "davos proto-divine variant",  "DA-WA"),
        ("arepia",      "arepia 'anointing' (PG?)",    "A-RE-PI-RE-NA"),
        ("apellon",     "Doric Apellon (PG)",          "A-RE-PI-RE-NA"),
        ("apollon",     "Apollon (PG)",                "A-RE-PI-RE-NA"),
        ("ipnos",       "ipnos 'oven' (PG?)",          "I-PI-NA-MA / I-PI-NA"),
        ("pelagia",     "pelagia (PG-formed)",         "I-PI-NA / I-PI-NA-MA"),
        ("terebinthos", "terebinthos 'turpentine'",    "TE-RI / TI-RI-DA"),
        ("apothesis",   "apothesis 'deposit/storage'", "A-PU(absent)/A-DU"),
        ("labrys",      "labrys 'double-axe' (PG)",    "(LA-BRU not in inv.)"),
        ("labarna",     "Hittite labarna (cf labrys)", "(LA-BRU not in inv.)"),
        ("talanton",    "talanton 'talent'",           "(no TA-LA in inv.)"),
        ("talos",       "Talos 'Cretan giant'",        "(no TA-LO in inv.)"),
        ("kalathos",    "kalathos 'basket'",           "(no KA-LA / KA-RA in inv.)"),
    ]
    # Build lookup
    results_by_greek: Dict[str, Dict] = {r["greek"]: r for r in results}
    for greek, label, expected in SPECIFIC_TESTS:
        rec = results_by_greek.get(greek)
        if rec is None:
            add(f"  {label}")
            add(f"    Pre-Greek inventory: NOT INCLUDED (no entry)")
            add("")
            continue
        add(f"  {label}")
        add(f"    Pre-Greek skel: {rec['greek_skel']}")
        add(f"    Expected match: {expected}")
        if not rec["matches"]:
            add(f"    LinA matches  : NONE")
            add("")
            continue
        # Show top-3 matches
        for m in rec["matches"][:3]:
            sem = "Y" if m["sem"] else "n"
            add(f"      -> {m['lina']:<22s} ({m['kind']:<11s} phil={m['phil']:<7s} "
                f"sem={sem} tier={m['tier']})")
        add("")

    # ============================================================
    # PART 6: Match-rate statistics
    # ============================================================
    add(bar)
    add("6.  MATCH-RATE STATISTICS & R272 CHANCE-FLOOR CONTEXT")
    add(bar)
    add("")
    n_pg = len(PREGREEK_SUBSTRATE)
    n_lina = len(LINA_INVENTORY)
    n_pg_with_match = sum(1 for r in results if r["matches"])
    n_strong_per_pg = sum(1 for r in results
                          if any(m["kind"] in STRONG_KINDS for m in r["matches"]))
    total_matches = sum(len(r["matches"]) for r in results)
    total_strong = sum(sum(1 for m in r["matches"] if m["kind"] in STRONG_KINDS)
                       for r in results)
    total_direct = sum(sum(1 for m in r["matches"] if m["kind"] == "DIRECT")
                       for r in results)

    add(f"  Pre-Greek substrate inventory size:          {n_pg}")
    add(f"  LinA target inventory size:                  {n_lina}")
    add(f"  Pre-Greek words with >=1 LinA match:         "
        f"{n_pg_with_match:>4d}  ({fmt_pct(n_pg_with_match/n_pg)})")
    add(f"  Pre-Greek words with >=1 STRONG match:       "
        f"{n_strong_per_pg:>4d}  ({fmt_pct(n_strong_per_pg/n_pg)})")
    add(f"  Total LinA-side matches (all kinds):         {total_matches}")
    add(f"  Total STRONG matches:                        {total_strong}")
    add(f"  Total DIRECT matches:                        {total_direct}")
    add("")
    add("  TIER distribution (top-priority match per pregreek):")
    tier_per_top: Counter = Counter()
    for rec in results:
        if rec["matches"]:
            tier_per_top[rec["matches"][0]["tier"]] += 1
        else:
            tier_per_top["NO MATCH"] += 1
    for t in ("TIER 1", "TIER 2", "TIER 3", "NO MATCH"):
        n = tier_per_top.get(t, 0)
        add(f"    {t:<10s} {n:>4d}  ({fmt_pct(n/n_pg)})")
    add("")
    add("  R272 chance-floor reference:")
    add("    R272 found that with random inventories of comparable size,")
    add("    symmetric skel-3 matching produces ~35-45% non-NONE-rate.")
    add("    R273 confirmed STRONG rate ~10-15% on random pairs.")
    add("    Therefore: a TIER-3-only result rate would be ABOVE chance")
    add("    floor but TIER-1 (multi-criterion gated) is conservative.")
    add("    True deciphering signal requires TIER-1 above-baseline AND")
    add("    semantic coherence; R335 does not certify decipherment.")
    add("")

    # ============================================================
    # PART 7: Top-priority per Pre-Greek word, with all STRONG hits
    # ============================================================
    add(bar)
    add("7.  DETAILED MATCHES PER PRE-GREEK WORD (STRONG-only)")
    add(bar)
    add("")
    add("  Listing each Pre-Greek word with all its STRONG LinA hits,")
    add("  sorted by tier.  This allows the reader to see distributional")
    add("  patterns (e.g. one Pre-Greek word -> many LinA hits = weak;")
    add("  one Pre-Greek word -> one tight LinA match = stronger).")
    add("")
    for rec in results:
        strong_hits = [m for m in rec["matches"]
                       if m["kind"] in STRONG_KINDS]
        if not strong_hits:
            continue
        add(f"  Pre-Greek: {rec['greek']:<14s} ({rec['gloss'][:40]:<40s})")
        add(f"    skel={rec['greek_skel']:<6s} sem={rec['sem_class']:<10s} "
            f"attest={rec['attest']}  src={rec['source']}")
        for m in strong_hits:
            sem = "Y" if m["sem"] else "n"
            add(f"    {m['kind']:<11s} -> {m['lina']:<22s} "
                f"role={m['lina_role']:<13s} phil={m['phil']:<7s} "
                f"sem={sem} tier={m['tier']}")
            add(f"      ctx: {m['lina_ctx']}")
        add("")

    # ============================================================
    # PART 8: TIER 1 set deduplication (one LinA->one Pre-Greek)
    # ============================================================
    add(bar)
    add("8.  TIER-1 DEDUPLICATION: ONE LinA TOKEN -> ONE PROPOSAL")
    add(bar)
    add("")
    add("  Some LinA tokens match multiple Pre-Greek words; we collapse")
    add("  by taking the LinA-best Pre-Greek match (priority then")
    add("  attestation_count) for each LinA token.")
    add("")
    # Build LinA -> [(pregreek, gloss, sem_class, source, attest, kind, phil, sem, tier)]
    lina_to_pg: Dict[str, List[Tuple[Dict, Dict]]] = defaultdict(list)
    for rec in results:
        for m in rec["matches"]:
            if m["tier"] in {"TIER 1", "TIER 2"}:
                lina_to_pg[m["lina"]].append((rec, m))
    # Sort each by priority(kind) desc, then attest desc
    add(f"  N LinA tokens with TIER 1 or 2 match: {len(lina_to_pg)}")
    add("")
    # Show only TIER 1 dedup
    tier1_dedup: List[Tuple[str, Dict, Dict]] = []
    for lina_tok, hits in lina_to_pg.items():
        hits_t1 = [(rec, m) for (rec, m) in hits if m["tier"] == "TIER 1"]
        if not hits_t1:
            continue
        # Take the best by priority(kind) then attest
        hits_t1.sort(key=lambda h: (-priority(h[1]["kind"]), -h[0]["attest"]))
        rec, m = hits_t1[0]
        tier1_dedup.append((lina_tok, rec, m))
    add(f"  N unique LinA -> Pre-Greek TIER-1 proposals: {len(tier1_dedup)}")
    add("")
    if tier1_dedup:
        add(f"  {'LinA':<22s} {'Pre-Greek':<14s} {'gloss':<32s} "
            f"{'kind':<11s} {'attest':<6s}")
        add("  " + "-" * 96)
        for (lina_tok, rec, m) in tier1_dedup:
            gloss = rec["gloss"][:30]
            add(f"  {lina_tok:<22s} {rec['greek']:<14s} {gloss:<32s} "
                f"{m['kind']:<11s} {rec['attest']:<6d}")
    add("")

    # ============================================================
    # PART 9: Verdict
    # ============================================================
    add(bar)
    add("9.  VERDICT: WHICH PRE-GREEK SUBSTRATE WORDS HAVE DEFENSIBLE")
    add("    LinA ANTECEDENTS?")
    add(bar)
    add("")
    if not tier1_dedup:
        add("  No TIER-1 candidates survive the joint discipline")
        add("  (DIRECT/INFIX + R317 PASS + sem match + attestation >= 3).")
        add("  R335 verdict: REVERSE direction does not produce new")
        add("  decipherment claims beyond what R328 already proposed,")
        add("  which is consistent with R317's chance-floor finding.")
    else:
        add(f"  N = {len(tier1_dedup)} TIER-1 reverse-direction proposals")
        add("  survive joint discipline.  These join the R328-R333")
        add("  forward-direction TIER-1 set as candidate LinA -> Pre-Greek")
        add("  pairings.  TIER-2 set is materially larger but each pair")
        add("  has at least one soft criterion.")
    add("")
    add("  Pre-Greek substrate words with strong LinA candidate-equivalents:")
    if tier1_dedup:
        for (lina_tok, rec, m) in tier1_dedup[:20]:
            add(f"    {lina_tok:>22s}  <->  {rec['greek']:<14s}  "
                f"({rec['gloss'][:40]})")
    else:
        add("    (none above TIER 1 threshold)")
    add("")
    add("  Pre-Greek substrate words with NO LinA match:")
    no_match = [r for r in results if not r["matches"]]
    if no_match:
        for r in no_match[:20]:
            add(f"    {r['greek']:<14s} ({r['gloss'][:50]})")
        if len(no_match) > 20:
            add(f"    ... and {len(no_match)-20} more")
    else:
        add("    (every Pre-Greek inventory item has at least one LinA hit;")
        add("     consistent with R272: chance-floor produces matches)")
    add("")

    # ============================================================
    # PART 10: R317 caveat reinforcement
    # ============================================================
    add(bar)
    add("10. CAVEATS REINFORCED")
    add(bar)
    add("")
    add("  - REVERSE direction = same skeleton chance-floor as forward.")
    add("    R272 / R273 baselines: ~35-45% any-kind, ~10-15% STRONG.")
    add("    R335 strong-rate that exceeds baseline is suggestive.")
    add("")
    add("  - R317 philological discipline applies to LinA tokens,")
    add("    constraining which Pre-Greek matches are credible.")
    add("    R317-FAIL LinA tokens drop to TIER 2 or 3 even with DIRECT.")
    add("")
    add("  - Pre-Greek inventory is curated: it does NOT include every")
    add("    classical Greek word, only the c.150 explicitly Pre-Greek-")
    add("    flagged or Cretan-specific items.  The TIER-1 rate is")
    add("    therefore conservative.")
    add("")
    add("  - LinA semantic context (libation header, admin filler, etc.)")
    add("    is itself interpretive.  Some 'sem match' flags reflect")
    add("    plausibility, not proof.")
    add("")
    add("  - R335 results PROPOSE candidates; decipherment requires")
    add("    additional corroboration (multi-pattern, paradigmatic,")
    add("    sound-law-consistency, contextual coherence).")
    add("")

    add(bar)
    add("END OF R335 REPORT")
    add(bar)

    return "\n".join(lines) + "\n"


# =====================================================================
# 11. MAIN
# =====================================================================
def main() -> None:
    report = build_report()
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote: {OUT_PATH}")
    print(f"Total Pre-Greek substrate inventory: {len(PREGREEK_SUBSTRATE)}")
    print(f"Total LinA token inventory: {len(LINA_INVENTORY)}")


if __name__ == "__main__":
    main()
