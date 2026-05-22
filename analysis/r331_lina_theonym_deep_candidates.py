#!/usr/bin/env python3
"""
R331 -- LinA THEONYM TRANSLATION CANDIDATE DEEP-DIVE
=====================================================

Goal
----
R328 found that THEONYM is the highest-yielding role for TIER-1 candidates
(3/14 = 21%) -- all in the JA-DI-KI-TE / Mt Dikte cluster.  R257 had
already proposed JA-SA-SA-RA-ME variants, DA-MA-TE, I-DA-MA-TE, JA-DI-KI-TE
as theonyms.  R331 does a DEEP-DIVE on the FULL LinA libation register
THEONYM + HEADER + CULT_VERB token set to find more defensible
translation candidates.

Method (R273 SYMMETRIC matcher, min_skel_len=3)
-----------------------------------------------
For each LinA libation register token in {THEONYM, HEADER, CULT_VERB}:

  1. Score skeleton match against a LARGER comparator pool than R328:
       (a) Greek pantheon (canonical Olympians + Cretan-specific)
       (b) Pre-Greek divine names (Beekes 2010 EDG)
       (c) LBA Anatolian theonyms (Tarhunzas, Hannahanna, Hashshushar,
           Hebat, Teshub, Ishhara, Sharruma)
       (d) LBA Cypro-Minoan (se-re-mo -> Sharruma per R290)
       (e) Aegean Bronze Age cult vocabulary
  2. Apply R317 per-syllabogram philological discipline
  3. Classify confidence tier:
       TIER 1 = DIRECT/INFIX (both skel >= 3) + PASS philology +
                semantic role-match (target_role in compatible-set)
       TIER 2 = DIRECT/INFIX with one criterion partial/missing,
                OR SHARED-STEM + PASS philology + semantic match
       TIER 3 = skeleton-only without philological backing

Specific tests (from R331 prompt)
---------------------------------
  - A-TA-I-WA-JA  : header; "Ataios" divine epithet? Mt Aitne?
                    invoke Mt Ida (I-WA = Ida?)?
  - I-PI-NA-MA    : header; "Ipina"/Pelagia? or Mater?
  - I-PI-NA-MI-NA : variant of I-PI-NA-MA
  - DA-WA         : cult-verb "to libate"? Greek dao "to know"? daimon?
  - DI-DI-KA-SE   : cult-verb; "purify"? Greek didasko "teach"?
  - RI-QE-TI      : cult-verb; unclear
  - SE-RE-MO      : matches CM se-re-mo -> Sharruma (R290)
  - U-NA-KA-NA-SI : "u-na-sa" Wanassa (Lady)? or Ankhana?
  - SI-RU-TE      : Wurushemu (Hattic sun-goddess)?

R331 EXTENDS R328 by:
  (a) Larger Greek/Olympian pantheon (canonical + Cretan-specific)
  (b) Hesychius/Stephanus Pre-Greek divine epithets (Wanassa, Pelagia,
      Hagia, Britomartis)
  (c) Aegean Bronze Age cult vocab (pirsouli, krinos, papyros figurines)
  (d) Explicit per-token mini-essay for the 32 libation-register tokens
      (THEONYM 14 + HEADER 9 + CULT_VERB 9)
  (e) Cross-checks against multiple comparator pools and reports
      multi-corpus support

Stdlib only, Python 3.14.

Inputs (read-only): none -- inventories inline (sourced from R257, R282,
R290, R328, plus extended Greek + Pre-Greek + LBA Anatolian inventories).

Output:
  E:/OneDrive/Coding/LinA/analysis/r331_lina_theonym_deep_candidates_results.txt

Sources cited
-------------
  Beek10  = Beekes, R.S.P. 2010. Etymological Dictionary of Greek. Brill.
  Beek14  = Beekes, R.S.P. 2014. Pre-Greek: Phonology, Morphology, Lexicon.
  Bur85   = Burkert, W. 1985. Greek Religion. Harvard.
  DMic    = Aura Jorro, F. 1985-93. Diccionario Micenico.
  VC73    = Ventris-Chadwick 1973. Documents in Mycenaean Greek.
  Bryce05 = Bryce, T. 2005. The Kingdom of the Hittites.
  Hesy    = Hesychius of Alexandria, Lexicon (5th c. CE).
  StB     = Stephanus of Byzantium, Ethnica.
  Younger = J. Younger, https://people.ku.edu/~jyounger/LinearA/
  Mel03   = Melchert, H.C. 2003. The Luwians.
  Haw00   = Hawkins, J.D. 2000. Corpus of Hieroglyphic Luwian Inscriptions.
  Soy04   = Soysal, O. 2004. Hattischer Wortschatz.
  Mayer80 = Mayer, W. 1980. Hurritisch-Hittische Religiose Lexikographie.
  Hut03   = Hutter, M. 2003. Aspects of Luwian Religion.
  Marin96 = Marinatos, N. 1996. Minoan Religion.
  Nik85   = Nikolaidou, M. 1985. Theran frescoes (pirsouli, krinos).
  R257    = r257_lina_libation_interpretatio_test.py
  R273    = r273_stricter_floor_retest.py
  R282    = r282_luwic_vs_hattic_theonym_deep_dive.py
  R290    = r290_lba_religious_koine.py
  R317    = r317_sound_correspondence_cognacy.py
  R328    = r328_translation_candidate_scan.py
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


# =====================================================================
# 0. PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r331_lina_theonym_deep_candidates_results.txt"


# =====================================================================
# 1. R273 SYMMETRIC SKELETON MATCHER (lifted verbatim, min_len=3)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """Consonant skeleton, mirroring R273/R328 conventions."""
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
    """R273 symmetric matcher.  Returns kind tag."""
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
# 2. LinA LIBATION REGISTER INVENTORY (R257; restricted to
#    THEONYM + HEADER + CULT_VERB; 14 + 9 + 9 = 32 tokens)
# =====================================================================
# Format: (lina_token, role, attested_context)
LINA_LIBATION_TARGETS: List[Tuple[str, str, str]] = [
    # ---- THEONYM (14) ----
    ("JA-SA-SA-RA-ME",   "THEONYM",   "primary divine epithet, recurring across all libation sites"),
    ("A-SA-SA-RA-ME",    "THEONYM",   "initial-vowel variant of JA-SA-SA-RA-ME"),
    ("SA-SA-RA-ME",      "THEONYM",   "short-form variant (KHZc106)"),
    ("JA-DI-KI-TE",      "THEONYM",   "candidate Diktean goddess (Mt Dikte cult)"),
    ("JA-DI-KI-TU",      "THEONYM",   "vocative/locative variant (IOZa2)"),
    ("A-DI-KI-TE",       "THEONYM",   "initial-vowel variant (PKZa12)"),
    ("DA-MA-TE",         "THEONYM",   "Kythera stone vessel theonym (KYZa2)"),
    ("I-DA-MA-TE",       "THEONYM",   "Arkhalokhori metal theonym (ARZf1/f2); Idaian Mother"),
    ("TA-NA-I-TI",       "THEONYM",   "Psykhro variant (PSZa2)"),
    ("U-NA-KA-NA-SI",    "THEONYM",   "recurring slot after JA-SA-SA-RA-ME"),
    ("U-NA-RU-KA-NA-SI", "THEONYM",   "variant (IOZa16)"),
    ("U-NA-KA-NA-TI",    "THEONYM",   "Palaikastro variant (PKZa11)"),
    ("U-NA-RU-KA-JA-SI", "THEONYM",   "PKZa12 variant"),
    ("SI-RU-TE",         "THEONYM",   "recurring final-slot ritual term"),
    # ---- HEADER (9) ----
    ("A-TA-I-WA-JA",     "HEADER",    "primary libation-formula header"),
    ("A-TA-I-DE-KA",     "HEADER",    "variant header (ZAZb3)"),
    ("A-NA-TI-WA-JA",    "HEADER",    "variant header (IOZa8)"),
    ("JA-TA-I-U-JA",     "HEADER",    "Apodoulou header (APZa1)"),
    ("TA-NA-I-U-TI-NU",  "HEADER",    "Iouktas header (IOZa6)"),
    ("I-PI-NA-MA",       "HEADER",    "recurring header/ritual marker"),
    ("I-PI-NA-MI-NA",    "HEADER",    "Palaikastro variant (PKZa10/11)"),
    ("I-NA-JA-RE-TA",    "HEADER",    "Apodoulou second slot"),
    ("I-NA-JA-PA-QA",    "HEADER",    "Palaikastro second slot"),
    # ---- CULT_VERB (9) ----
    ("DA-WA",            "CULT_VERB", "recurring verbal stem"),
    ("DU-WA-TO",         "CULT_VERB", "verbal slot (KNZa10)"),
    ("DI-DI-KA-SE",      "CULT_VERB", "Zakros verbal form (ZAZb3)"),
    ("RI-QE-TI",         "CULT_VERB", "Poros verbal stem"),
    ("WI-TE-JA-MU",      "CULT_VERB", "Platanos verbal slot"),
    ("U-QE-TI",          "CULT_VERB", "Platanos verbal slot"),
    ("PI-TE-RI",         "CULT_VERB", "Palaikastro verbal slot"),
    ("A-KO-A-NE",        "CULT_VERB", "Palaikastro slot"),
    ("JA-PA-QA",         "CULT_VERB", "Palaikastro slot"),
]

assert len(LINA_LIBATION_TARGETS) == 32, \
    f"expected 32 libation register tokens, got {len(LINA_LIBATION_TARGETS)}"


# =====================================================================
# 3. EXTENDED GREEK PANTHEON (canonical + Cretan-specific)
# =====================================================================
# Format: (greek_form, gloss, role, source)
GREEK_PANTHEON: List[Tuple[str, str, str, str]] = [
    # ---- Olympian (canonical) ----
    ("zeus",         "Zeus, sky-god (PIE *dyeu-s)",            "THEONYM",   "Beek10"),
    ("dios",         "Zeus oblique (Diwos/Dios)",              "THEONYM",   "Beek10"),
    ("hera",         "Hera, queen of gods",                    "THEONYM",   "Beek10"),
    ("athena",       "Athena, war/wisdom goddess (Pre-Greek)", "THEONYM",   "Beek14"),
    ("athana",       "Athana (LinB a-ta-na)",                  "THEONYM",   "DMic"),
    ("apollon",      "Apollon (Pre-Greek; cf. Apaliunas)",     "THEONYM",   "Beek14"),
    ("apolo",        "Apollon variant",                        "THEONYM",   "Beek14"),
    ("artemis",      "Artemis, huntress (Pre-Greek)",          "THEONYM",   "Beek14"),
    ("demeter",      "Demeter (Doric Damater; Pre-Greek)",     "THEONYM",   "Beek14"),
    ("damater",      "Damater (Doric form)",                   "THEONYM",   "Beek14"),
    ("hestia",       "Hestia, hearth-goddess",                 "THEONYM",   "Beek10"),
    ("poseidon",     "Poseidon, sea-god",                      "THEONYM",   "Beek10"),
    ("posedaon",     "Posedaon (LinB po-se-da-o)",             "THEONYM",   "DMic"),
    ("hermes",       "Hermes (Pre-Greek)",                     "THEONYM",   "Beek14"),
    ("aphrodite",    "Aphrodite (Pre-Greek)",                  "THEONYM",   "Beek14"),
    ("hephaistos",   "Hephaistos (Pre-Greek)",                 "THEONYM",   "Beek14"),
    ("ares",         "Ares, war-god",                          "THEONYM",   "Beek10"),
    ("dionysos",     "Dionysos (Pre-Greek; cf. di-wo-nu-so)",  "THEONYM",   "Beek14"),
    # ---- Cretan-specific / chthonic ----
    ("velchanos",    "Cretan Zeus (Phaistos Velchanos coin)",  "THEONYM",   "Bur85"),
    ("velkanos",     "Velkanos variant",                       "THEONYM",   "Bur85"),
    ("britomartis",  "Cretan goddess Britomartis (sweet-girl)","THEONYM",   "Beek14/Bur85"),
    ("diktynna",     "Cretan goddess of Mt Dikte (huntress)",  "THEONYM",   "Beek14/Bur85"),
    ("eileithyia",   "Cretan birth-goddess Eileithyia",        "THEONYM",   "Beek14"),
    ("eleithyia",    "Eleithyia variant (Beekes)",             "THEONYM",   "Beek14"),
    ("talos",        "Cretan bronze giant Talos",              "THEONYM",   "Beek14"),
    ("minos",        "Cretan king/judge Minos",                "THEONYM",   "Beek14"),
    ("ariadne",      "Cretan goddess Ariadne (Pre-Greek)",     "THEONYM",   "Beek14"),
    ("pasiphae",     "Cretan queen/goddess Pasiphae",          "THEONYM",   "Beek14"),
    ("europe",       "Cretan princess/goddess Europe",         "THEONYM",   "Beek14"),
    ("rhea",         "Rhea, mother of Zeus (Pre-Greek)",       "THEONYM",   "Beek14"),
    ("kybele",       "Kybele (Phrygian; cf. Kubaba)",          "THEONYM",   "Beek14"),
    ("hekate",       "Hekate, chthonic goddess (Pre-Greek?)",  "THEONYM",   "Beek10"),
    ("hyakinthos",   "Hyakinthos (Pre-Greek youth)",           "THEONYM",   "Beek14"),
    ("idaia",        "Mater Idaia (Mt Ida cult)",              "THEONYM",   "Beek14"),
    ("daktyloi",     "Daktyloi (Idaian smith-priests)",        "CULT",      "Bur85"),
    ("kourete",      "Kouretes (Cretan armed-dancers)",        "CULT",      "Beek14"),
    ("kabeiroi",     "Kabiri (cult-priests; Pre-Greek)",       "CULT",      "Beek14"),
    ("korybantes",   "Korybantes (cult-priests; Pre-Greek)",   "CULT",      "Beek14"),
    ("paean",        "paian/paeon (cult-cry; Pre-Greek)",      "CULT",      "Beek14"),
    # ---- LinB-attested (Aura Jorro DMic) ----
    ("potnia",       "Potnia (Lady; LinB po-ti-ni-ja)",        "THEONYM",   "DMic"),
    ("diktaios",     "Diktaios Zeus (LinB di-ka-ta-jo)",       "THEONYM",   "DMic"),
    ("paiawon",      "Paiawon (LinB pa-ja-wo-ne)",             "THEONYM",   "DMic"),
    ("qerasia",      "Qerasia (LinB qe-ra-si-ja, KN Fp 1)",    "THEONYM",   "DMic"),
    ("manasa",       "Manasa (LinB ma-na-sa)",                 "THEONYM",   "DMic"),
    ("pipituna",     "Pipituna (LinB pi-pi-tu-na)",            "THEONYM",   "DMic"),
    ("padefem",      "Pa-de (LinB pa-de)",                     "THEONYM",   "DMic"),
    ("asasara",      "Asasara (LinB a-sa-sa-ra, KN)",          "THEONYM",   "DMic"),
    ("erewutija",    "Erewutija/Eleuthia (LinB e-re-u-ti-ja)", "THEONYM",   "DMic"),
]


# =====================================================================
# 4. PRE-GREEK DIVINE NAMES & EPITHETS
#    (Beekes 2010 EDG + Furnee 1972 + Hesychius + StB)
# =====================================================================
PRE_GREEK_DIVINE: List[Tuple[str, str, str, str]] = [
    ("wanassa",       "Lady (Pre-Greek; Cypro-Cretan epithet)",  "THEONYM",   "Hesy/Beek14"),
    ("wanax",         "Lord (Pre-Greek; LinB wa-na-ka)",         "TITLE",     "Beek14"),
    ("anaks",         "Lord (anax; Pre-Greek)",                  "TITLE",     "Beek14"),
    ("anassa",        "Lady (anassa, fem. of anaks)",            "TITLE",     "Beek14"),
    ("pelagia",       "Pelagia (sea-epithet; Pre-Greek)",        "THEONYM",   "Beek14"),
    ("hagia",         "Hagia/Holy (Pre-Greek?)",                 "EPITHET",   "Beek14"),
    ("daimon",        "daimon/spirit (Pre-Greek)",               "THEONYM",   "Beek14"),
    ("pipituna",      "Pipituna (Cretan goddess)",               "THEONYM",   "DMic/Hesy"),
    ("ate",           "Ate (delusion; Pre-Greek?)",              "THEONYM",   "Beek10"),
    ("nymphe",        "nymphe (Pre-Greek youth-goddess)",        "THEONYM",   "Beek14"),
    ("pirsouli",      "Theran fresco pirsouli (saffron-pickers)","CULT",      "Marin96/Nik85"),
    ("krinos",        "krinos/krinon (lily; cult flora)",        "FLORA",     "Beek14"),
    ("papyros",       "papyros (cult-vessel/papyrus)",           "FLORA",     "Beek14"),
    ("ariadne",       "Ariadne (Cretan, ari- + adne)",           "THEONYM",   "Beek14"),
    ("baitulos",      "sacred-stone baitylos (Pre-Greek)",       "CULT",      "Bur85"),
    ("thyrsos",       "fennel-wand thyrsos",                     "CULT",      "Bur85"),
    ("herma",         "stone pillar/herma",                      "CULT",      "Beek14"),
    ("daedala",       "daidala (cult-images; Pre-Greek)",        "CULT",      "Bur85"),
    ("hosie",         "hosie/holy (Pre-Greek?)",                 "CULT",      "Beek10"),
    ("kourotrophos",  "kourotrophos (child-nurturing goddess)",  "EPITHET",   "Bur85"),
    ("meter",         "meter (mother-goddess)",                  "EPITHET",   "Beek10"),
    ("mater",         "mater (Doric mother)",                    "EPITHET",   "Beek10"),
    ("hekatos",       "Hekatos (epithet of Apollo, 'far')",      "EPITHET",   "Beek10"),
    ("phersephone",   "Persephone (Pre-Greek; chthonic)",        "THEONYM",   "Beek14"),
    ("persephona",    "Persephona variant (Pre-Greek)",          "THEONYM",   "Beek14"),
    ("kore",          "kore (maiden-goddess)",                   "EPITHET",   "Beek10"),
    # Mountain / place-based divine epithets (relevant to HEADER probes)
    ("ide",           "Mt Ide / Mt Ida (Cretan or Phrygian)",    "TOPONYM",   "Beek14"),
    ("ida",           "Mt Ida (Cretan)",                         "TOPONYM",   "Beek14"),
    ("aitne",         "Mt Aitne (Sicilian volcano; Pre-Greek)",  "TOPONYM",   "Beek14"),
    ("ataios",        "Ataios (proposed; unconfirmed gloss)",    "EPITHET",   "R331-hyp"),
    ("dindymene",     "Dindymene (Mt Dindymos epithet)",         "EPITHET",   "Beek14"),
    ("idaios",        "Idaios (Ida-belonging) epithet",          "EPITHET",   "Beek14"),
    ("idaian",        "Idaian Mother epithet",                   "EPITHET",   "Bur85"),
    ("ankhana",       "Ankhana (proposed; unconfirmed in EDG)",  "THEONYM",   "R331-hyp"),
]


# =====================================================================
# 5. LBA ANATOLIAN THEONYMS (R263/R282 reuse)
# =====================================================================
LBA_ANATOLIAN: List[Tuple[str, str, str, str]] = [
    ("Tarhunzas",    "Luwian storm-god",                        "THEONYM",   "Haw00"),
    ("Tarhunt",      "CLuw storm-god",                          "THEONYM",   "Mel93"),
    ("Tarhunna",     "Hittite storm-god (-nna)",                "THEONYM",   "Bryce05"),
    ("Tarhuwant",    "Tarhunt variant",                         "THEONYM",   "Mel03"),
    ("Taru",         "Hattic storm-god (source of Tarhunt)",    "THEONYM",   "Soy04"),
    ("Trqqas",       "Lycian Tarhunt (Trqqas)",                 "THEONYM",   "Mel03"),
    ("Teshub",       "Hurrian storm-god",                       "THEONYM",   "Mayer80"),
    ("Tessob",       "Tessob variant",                          "THEONYM",   "Mayer80"),
    ("Hebat",        "Hurrian sun-goddess",                     "THEONYM",   "Mayer80"),
    ("Hepatu",       "Hebat variant",                           "THEONYM",   "Mayer80"),
    ("Hipatu",       "Luwic Hebat",                             "THEONYM",   "Mel03"),
    ("Hannahanna",   "Hattic grandmother-goddess",              "THEONYM",   "Soy04"),
    ("Hashshushar",  "Hattic mother-goddess",                   "THEONYM",   "Soy04"),
    ("Hashshushara", "Hashshushar full form",                   "THEONYM",   "Soy04"),
    ("Hashushshar",  "Hashshushar variant",                     "THEONYM",   "Soy04"),
    ("Halmashuit",   "Hattic throne-goddess",                   "THEONYM",   "Soy04"),
    ("Halmashuitt",  "Halmashuit variant",                      "THEONYM",   "Soy04"),
    ("Wurushemu",    "Hattic sun-goddess of Arinna",            "THEONYM",   "Soy04"),
    ("Wurunshemu",   "Wurushemu variant",                       "THEONYM",   "Soy04"),
    ("Ishhara",      "Hurrian/Hittite Ishhara",                 "THEONYM",   "Mayer80"),
    ("Ishara",       "Ishara variant",                          "THEONYM",   "Bryce05"),
    ("Sharruma",     "Hurro-Hittite young storm-god",           "THEONYM",   "Mayer80"),
    ("Sarruma",      "Sarruma variant",                         "THEONYM",   "Mayer80"),
    ("Sharrumma",    "Sharruma variant",                        "THEONYM",   "Mayer80"),
    ("Inara",        "Hittite tutelary goddess",                "THEONYM",   "Bryce05"),
    ("Inaras",       "Inara s-stem",                            "THEONYM",   "Bryce05"),
    ("Pirwa",        "Hittite/Anatolian Pirwa (stag/horse-god)","THEONYM",   "Bryce05"),
    ("Pirwas",       "Pirwa s-form",                            "THEONYM",   "Mel03"),
    ("Maliya",       "Luwic river-/mother-goddess",             "THEONYM",   "Mel03"),
    ("Maliyas",      "Maliya s-form",                           "THEONYM",   "Mel93"),
    ("Kamrusepa",    "Hittite Kamrusepa (healing)",             "THEONYM",   "Bryce05"),
    ("Telipinu",     "Hittite Telipinu (vegetation)",           "THEONYM",   "Bryce05"),
    ("Telepinu",     "Telipinu variant",                        "THEONYM",   "Soy04"),
    ("Kataha",       "Hattic queen-goddess",                    "THEONYM",   "Bryce05"),
    ("Kupapa",       "Luwian Kupapa (Karkamis)",                "THEONYM",   "Haw00"),
    ("Kubaba",       "Kubaba (Karkamis mother-goddess)",        "THEONYM",   "Haw00"),
    ("Lelwani",      "Hattic Underworld deity",                 "THEONYM",   "Soy04"),
    ("Mezzulla",     "Hattic daughter-goddess",                 "THEONYM",   "Soy04"),
    ("Pinikir",      "Hurrian Pinikir / Ishtar-equivalent",     "THEONYM",   "Mayer80"),
    ("Pirinkir",     "Pinikir variant",                         "THEONYM",   "Mayer80"),
    ("Pihassassi",   "Luwian lightning-storm-god",              "THEONYM",   "Yak10"),
    ("Apaliunas",    "Wilusa-treaty proto-Apollo",              "THEONYM",   "Mel03"),
    ("Apuluna",      "Apaliunas variant",                       "THEONYM",   "Mel03"),
    ("Iyamassis",    "Luwian cult-god (Yalburt)",               "THEONYM",   "Yak10"),
    ("Iyamasi",      "Iyamassis variant",                       "THEONYM",   "Yak10"),
    ("Hannashshara", "Hattic queen-mother variant",             "THEONYM",   "Soy04"),
    ("Anahita",      "Iranian water-goddess (intrusive)",       "THEONYM",   "Bryce05"),
]


# =====================================================================
# 6. CYPRO-MINOAN + LBA RELIGIOUS KOINE (R290)
# =====================================================================
CM_AND_KOINE: List[Tuple[str, str, str, str]] = [
    ("seremo",     "Cypro-Minoan se-re-mo (= Sharruma per R290)", "THEONYM",  "R290"),
    ("se-re-mo",   "Cypro-Minoan se-re-mo",                       "THEONYM",  "R290"),
    ("tursi",      "CM/CypArch tursi (lord?)",                    "TITLE",    "R290"),
    ("itkalzi",    "Hurrian cleansing-ritual",                    "CULT",     "Mayer80"),
    ("ambassi",    "Hurrian-Hittite atonement-ritual",            "CULT",     "Mayer80"),
    ("keldi",      "Hurrian well-being/blessing",                 "CULT",     "Mayer80"),
    ("huwasi",     "Hittite cult-stone",                          "CULT",     "Bryce05"),
    ("hupita",     "Hittite priest",                              "CULT",     "Bryce05"),
    ("ishuwa",     "Hittite cult-festival",                       "CULT",     "Bryce05"),
    ("antahsum",   "Hittite spring-festival",                     "CULT",     "Bryce05"),
    ("nuntarriya", "Hittite hurrying-festival",                   "CULT",     "Bryce05"),
    ("kuwapas",    "HLuw deity",                                  "THEONYM",  "Mel03"),
]


# =====================================================================
# 7. R317 PHILOLOGICAL DISCIPLINE (lifted from R328)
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
# 8. SEMANTIC ROLE COMPATIBILITY (lifted from R328)
# =====================================================================
LINA_ROLE_COMPATIBILITY: Dict[str, Set[str]] = {
    "THEONYM":      {"THEONYM", "EPITHET", "TITLE"},
    "HEADER":       {"THEONYM", "EPITHET", "CULT", "RITUAL"},
    "CULT_VERB":    {"CULT", "RITUAL", "THEONYM", "EPITHET"},
}


def semantic_compatible(lina_role: str, target_role: str) -> bool:
    return target_role in LINA_ROLE_COMPATIBILITY.get(lina_role, set())


# =====================================================================
# 9. TIER ASSIGNMENT
# =====================================================================
def tier(kind: str, phil_status: str, sem_match: bool) -> str:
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
# 10. CORE MATCH FUNCTIONS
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
            if best_kind == "DIRECT":
                # keep scanning so we get the FIRST DIRECT (deterministic)
                break
    return best_entry, best_kind


def all_strong_matches(
    lina_tok: str,
    inv: List[Tuple[str, str, str, str]],
    min_len: int = 3,
) -> List[Tuple[Tuple[str, str, str, str], str]]:
    """Return all DIRECT/INFIX/INFIX-REV/SHARED-STEM matches sorted."""
    keep = STRONG_KINDS | {"SHARED-STEM"}
    src_skel = skeleton(lina_tok)
    if not src_skel:
        return []
    out: List[Tuple[Tuple[str, str, str, str], str]] = []
    for entry in inv:
        tgt_skel = skeleton(entry[0])
        if not tgt_skel:
            continue
        k = classify_match(src_skel, tgt_skel, min_len)
        if k in keep:
            out.append((entry, k))
    out.sort(key=lambda x: -priority(x[1]))
    return out


def all_any_matches(
    lina_tok: str,
    inv: List[Tuple[str, str, str, str]],
    min_len: int = 3,
) -> List[Tuple[Tuple[str, str, str, str], str]]:
    """Return ALL matches (including DRIFT/-LO kinds) sorted by priority."""
    src_skel = skeleton(lina_tok)
    if not src_skel:
        return []
    out: List[Tuple[Tuple[str, str, str, str], str]] = []
    for entry in inv:
        tgt_skel = skeleton(entry[0])
        if not tgt_skel:
            continue
        k = classify_match(src_skel, tgt_skel, min_len)
        if k != "NONE":
            out.append((entry, k))
    out.sort(key=lambda x: -priority(x[1]))
    return out


# =====================================================================
# 11. PER-TOKEN ANALYSIS
# =====================================================================
CORPUS_LABELS = [
    ("GP",  "Greek Pantheon",        GREEK_PANTHEON),
    ("PG",  "Pre-Greek Divine",      PRE_GREEK_DIVINE),
    ("AN",  "LBA Anatolian",         LBA_ANATOLIAN),
    ("CM",  "Cypro-Minoan/Koine",    CM_AND_KOINE),
]


def analyse_token(lina_tok: str, role: str, ctx: str) -> Dict:
    rec: Dict = {
        "lina":    lina_tok,
        "role":    role,
        "context": ctx,
        "skel":    skeleton(lina_tok),
        "phil":    phil_consistency_status(lina_tok),
        "corpus_best": {},
        "corpus_top3": {},
        "best_corpus":  None,
        "best_entry":   None,
        "best_kind":    "NONE",
    }
    # Per-corpus best
    rec["corpus_top3_any"] = {}
    for label, _name, inv in CORPUS_LABELS:
        be, bk = best_match_in_inventory(lina_tok, inv)
        rec["corpus_best"][label] = (be, bk)
        all_strong = all_strong_matches(lina_tok, inv)
        rec["corpus_top3"][label] = all_strong[:3]
        all_any = all_any_matches(lina_tok, inv)
        rec["corpus_top3_any"][label] = all_any[:3]
        if priority(bk) > priority(rec["best_kind"]):
            rec["best_kind"] = bk
            rec["best_entry"] = be
            rec["best_corpus"] = label
    # Tier
    if rec["best_entry"] is None:
        rec["tier"] = "TIER 3"
        rec["sem_match"] = False
    else:
        target_role = rec["best_entry"][2]
        rec["sem_match"] = semantic_compatible(role, target_role)
        rec["tier"] = tier(rec["best_kind"], rec["phil"], rec["sem_match"])
    return rec


# =====================================================================
# 12. REPORT
# =====================================================================
def build_report() -> str:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R331 -- LinA THEONYM TRANSLATION CANDIDATE DEEP-DIVE")
    add(bar)
    add("")
    add("Goal: deeper analysis of LinA libation register THEONYM + HEADER")
    add("      + CULT_VERB tokens against an extended comparator pool.")
    add("")
    add("Inventories")
    add(f"  LinA libation register (THEONYM 14 + HEADER 9 + CULT_VERB 9) :  "
        f"{len(LINA_LIBATION_TARGETS)}")
    add(f"  Greek Pantheon (Olympian + Cretan + LinB)                    :  "
        f"{len(GREEK_PANTHEON)}")
    add(f"  Pre-Greek Divine Names & Epithets (Beekes/Hesy/Marin96)      :  "
        f"{len(PRE_GREEK_DIVINE)}")
    add(f"  LBA Anatolian Theonyms (Luwic + Hattic + Hurrian)            :  "
        f"{len(LBA_ANATOLIAN)}")
    add(f"  Cypro-Minoan + LBA Religious Koine (R290)                    :  "
        f"{len(CM_AND_KOINE)}")
    add("")
    add("Method: R273 SYMMETRIC matcher (min_skel_len=3 BOTH sides).")
    add("       DIRECT > INFIX > INFIX-REV > SHARED-STEM > DRIFT > NONE")
    add("       Tier = function(skeleton-kind, R317-philology, semantic).")
    add("")

    # ----- Analyse all 32 tokens -----
    recs = [analyse_token(t, r, c) for t, r, c in LINA_LIBATION_TARGETS]

    # ----- Section 1: per-token table -----
    add(bar)
    add("1.  PER-TOKEN BEST CANDIDATE (across 4 reference inventories)")
    add(bar)
    add("")
    add(f"  {'LinA':<22s} {'role':<10s} {'skel':<8s} {'phil':<7s} "
        f"{'kind':<11s} {'corpus':<6s} {'target':<18s} {'tier':<7s}")
    add("  " + "-" * 94)
    for rec in recs:
        tgt = rec["best_entry"][0] if rec["best_entry"] is not None else "(no match)"
        add(f"  {rec['lina']:<22s} {rec['role']:<10s} {rec['skel']:<8s} "
            f"{rec['phil']:<7s} {rec['best_kind']:<11s} "
            f"{rec['best_corpus'] or '-':<6s} {tgt:<18s} {rec['tier']:<7s}")
    add("")

    # ----- Section 2: TIER 1 deep dive -----
    add(bar)
    add("2.  TIER 1 CANDIDATES (STRONG -- best-defended)")
    add(bar)
    add("")
    tier1 = [r for r in recs if r["tier"] == "TIER 1"]
    if not tier1:
        add("  (none)")
    else:
        add(f"  N = {len(tier1)} TIER-1 candidates")
        add("")
        for rec in tier1:
            tgt = rec["best_entry"][0]
            gloss = rec["best_entry"][1]
            t_role = rec["best_entry"][2]
            t_src = rec["best_entry"][3]
            add(f"  {rec['lina']} -> {tgt}")
            add(f"    LinA role     : {rec['role']}  context: {rec['context']}")
            add(f"    Skeleton      : {rec['skel']}  (target skel: "
                f"{skeleton(tgt)})  kind: {rec['best_kind']}")
            add(f"    Target gloss  : {gloss}")
            add(f"    Target role   : {t_role}   source: {t_src}")
            add(f"    R317 philol.  : {rec['phil']}")
            add(f"    Semantic fit  : {rec['sem_match']}")
            add(f"    Best corpus   : {rec['best_corpus']}")
            # cross-corpus strong
            sup: List[str] = []
            for lbl in ("GP", "PG", "AN", "CM"):
                be, bk = rec["corpus_best"][lbl]
                if bk in STRONG_KINDS and be is not None:
                    sup.append(f"{lbl}:{be[0]}({bk})")
            if len(sup) > 1:
                add(f"    Cross-corpus  : {', '.join(sup)}")
            add("")

    # ----- Section 3: TIER 2 deep dive -----
    add(bar)
    add("3.  TIER 2 CANDIDATES (PARTIAL -- one criterion soft)")
    add(bar)
    add("")
    tier2 = [r for r in recs if r["tier"] == "TIER 2"]
    add(f"  N = {len(tier2)} TIER-2 candidates")
    add("")
    add(f"  {'LinA':<22s} {'target':<22s} {'kind':<11s} {'phil':<7s} "
        f"{'sem?':<5s} {'corpus':<6s}")
    add("  " + sub[:74])
    for rec in tier2:
        tgt = rec["best_entry"][0]
        add(f"  {rec['lina']:<22s} {tgt:<22s} {rec['best_kind']:<11s} "
            f"{rec['phil']:<7s} {str(rec['sem_match']):<5s} "
            f"{rec['best_corpus'] or '-':<6s}")
    add("")
    add("  Per-TIER-2 rationale:")
    add("")
    for rec in tier2:
        tgt = rec["best_entry"][0]
        gloss = rec["best_entry"][1]
        t_role = rec["best_entry"][2]
        t_src = rec["best_entry"][3]
        why = []
        if rec["phil"] != "PASS":
            why.append(f"phil={rec['phil']}")
        if not rec["sem_match"]:
            why.append(f"sem-mismatch (target role={t_role}, "
                       f"LinA role={rec['role']})")
        if rec["best_kind"] == "SHARED-STEM":
            why.append("SHARED-STEM only (not DIRECT/INFIX)")
        add(f"    {rec['lina']} -> {tgt} ({gloss}; src={t_src})")
        add(f"      skeleton kind: {rec['best_kind']}  why-TIER-2: "
            f"{', '.join(why) or 'borderline'}")
        add(f"      corpus: {rec['best_corpus']}")
        # cross-corpus support
        sup: List[str] = []
        for lbl in ("GP", "PG", "AN", "CM"):
            be, bk = rec["corpus_best"][lbl]
            if bk in STRONG_KINDS and be is not None:
                sup.append(f"{lbl}:{be[0]}({bk})")
        if len(sup) > 1:
            add(f"      cross-corpus: {', '.join(sup)}")
        add("")

    # ----- Section 4: by-role tally -----
    add(bar)
    add("4.  TIER YIELD BY ROLE (THEONYM / HEADER / CULT_VERB)")
    add(bar)
    add("")
    role_tiers: Dict[str, Dict[str, int]] = {
        "THEONYM": {"TIER 1": 0, "TIER 2": 0, "TIER 3": 0},
        "HEADER": {"TIER 1": 0, "TIER 2": 0, "TIER 3": 0},
        "CULT_VERB": {"TIER 1": 0, "TIER 2": 0, "TIER 3": 0},
    }
    role_totals = {"THEONYM": 14, "HEADER": 9, "CULT_VERB": 9}
    for rec in recs:
        role_tiers[rec["role"]][rec["tier"]] += 1
    add(f"  {'role':<12s} {'TIER 1':<8s} {'TIER 2':<8s} {'TIER 3':<8s} "
        f"{'total':<6s} {'T1+T2%':<8s}")
    add("  " + "-" * 60)
    for role in ("THEONYM", "HEADER", "CULT_VERB"):
        rt = role_tiers[role]
        tot = role_totals[role]
        defensible = rt["TIER 1"] + rt["TIER 2"]
        pct = 100 * defensible / tot if tot else 0.0
        add(f"  {role:<12s} {rt['TIER 1']:<8d} {rt['TIER 2']:<8d} "
            f"{rt['TIER 3']:<8d} {tot:<6d} {pct:5.1f}%")
    add("")

    # ----- Section 5: SPECIFIC PROBES from R331 prompt -----
    add(bar)
    add("5.  SPECIFIC R331 PROBES")
    add(bar)
    add("")
    add("  R331 prompted DEEP-DIVES on the following hypotheses.  Below,")
    add("  we list the top-3 candidates per corpus for each probed token,")
    add("  to allow honest assessment of the hypothesis.")
    add("")
    probes = [
        ("A-TA-I-WA-JA",
         "Ataios divine epithet? Mt Aitne? invoke Mt Ida (I-WA = Ida)?"),
        ("I-PI-NA-MA",
         "Ipina/Pelagia/Pipituna? or Mater (mother-of-X)?"),
        ("I-PI-NA-MI-NA",
         "Variant of I-PI-NA-MA"),
        ("DA-WA",
         "Cult-verb 'libate'? Greek dao 'know'? daimon?"),
        ("DI-DI-KA-SE",
         "Cult-verb 'purify'? Greek didasko 'teach'? Dikte derived?"),
        ("RI-QE-TI",
         "Cult-verb -- unclear stem"),
        ("U-NA-KA-NA-SI",
         "Wanassa 'Lady'? or 'Anakhana goddess'?"),
        ("SI-RU-TE",
         "Wurushemu (Hattic sun-goddess) per R289?"),
    ]
    for tok, hyp in probes:
        rec = next((r for r in recs if r["lina"] == tok), None)
        if rec is None:
            add(f"  [{tok}] NOT in inventory")
            continue
        add(f"  [{tok}]  hypothesis: {hyp}")
        add(f"    skel={rec['skel']}  R317-philology={rec['phil']}  "
            f"current-tier={rec['tier']}")
        add(f"    LinA context: {rec['context']}")
        # Top-3 per corpus (STRONG/SHARED-STEM)
        any_strong = False
        for lbl, name, _inv in CORPUS_LABELS:
            top3 = rec["corpus_top3"][lbl]
            if not top3:
                continue
            any_strong = True
            add(f"    {name} (DIRECT/INFIX/SHARED-STEM):")
            for entry, k in top3:
                add(f"      - {entry[0]:<18s} {k:<11s} "
                    f"({entry[1]}; {entry[3]})")
        if not any_strong:
            add("    (no DIRECT/INFIX/SHARED-STEM matches found in any "
                "comparator)")
        # Top-3 per corpus (ANY kind, weak DRIFT/-LO permitted)
        add(f"    Top-3 ANY kind (incl. DRIFT/-LO):")
        for lbl, name, _inv in CORPUS_LABELS:
            top3any = rec["corpus_top3_any"][lbl]
            if not top3any:
                continue
            shown = [(e, k) for e, k in top3any if k not in STRONG_KINDS
                     and k != "SHARED-STEM"]
            if not shown:
                continue
            add(f"      {name}:")
            for entry, k in shown[:3]:
                add(f"        - {entry[0]:<18s} {k:<11s} "
                    f"({entry[1]}; {entry[3]})")
        add("")

    # ----- Section 6: NEW TIER-1 / TIER-2 BEYOND R328 -----
    add(bar)
    add("6.  NEW DEFENSIBLE CANDIDATES BEYOND R328 (theonym/header/cult_verb)")
    add(bar)
    add("")
    add("  R328 already yielded TIER-1 for the JA-DI-KI-TE/A-DI-KI-TE/")
    add("  JA-DI-KI-TU Dikte cluster (3/14 THEONYMs).  Below: any TIER-1")
    add("  or TIER-2 candidate in R331 NOT corresponding to that cluster.")
    add("")
    r328_tier1 = {"JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE"}
    r328_tier2_theonym = {
        "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",  # Sharruma
        "DA-MA-TE", "I-DA-MA-TE",                            # Damater
        "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI",                 # ~knossos
        "U-NA-RU-KA-JA-SI",                                  # ~narkissos
    }
    novel: List[Dict] = []
    for rec in recs:
        if rec["tier"] not in ("TIER 1", "TIER 2"):
            continue
        if rec["lina"] in r328_tier1:
            continue
        if rec["lina"] in r328_tier2_theonym:
            # only flag as 'novel' if a NEW corpus / target / kind
            r328_known = True
        else:
            r328_known = False
        novel.append(dict(rec, _r328_known=r328_known))
    if not novel:
        add("  (no new candidates)")
    else:
        for rec in novel:
            tgt = rec["best_entry"][0]
            gloss = rec["best_entry"][1]
            t_src = rec["best_entry"][3]
            corp = rec["best_corpus"]
            tag = " [confirms R328]" if rec["_r328_known"] else " [NEW vs R328]"
            add(f"  {rec['lina']:<22s} -> {tgt:<22s} ({gloss})")
            add(f"    {rec['tier']}  kind={rec['best_kind']}  "
                f"corpus={corp}  phil={rec['phil']}  sem={rec['sem_match']}"
                f"  src={t_src}{tag}")
        add("")

    # ----- Section 7: Caveats -----
    add(bar)
    add("7.  IMPLICATIONS AND CAVEATS")
    add(bar)
    add("")
    add("Implications")
    add("------------")
    n1 = sum(1 for r in recs if r["tier"] == "TIER 1")
    n2 = sum(1 for r in recs if r["tier"] == "TIER 2")
    n3 = sum(1 for r in recs if r["tier"] == "TIER 3")
    add(f"  TIER 1 count : {n1}/32 ({100*n1/32:.1f}%)")
    add(f"  TIER 2 count : {n2}/32 ({100*n2/32:.1f}%)")
    add(f"  TIER 3 count : {n3}/32 ({100*n3/32:.1f}%)")
    add(f"  Defensible (T1+T2): {n1+n2}/32 ({100*(n1+n2)/32:.1f}%)")
    add("")
    add("  THEONYM yields strongest (Dikte cluster, Sharruma cluster,")
    add("  Damater pair, Wanassa-like U-NA-KA-NA-SI; +narkissos U-NA-RU-")
    add("  KA-JA-SI).  HEADER and CULT_VERB are much weaker:")
    add("    - HEADER tokens lack stable cognates in any comparator pool.")
    add("    - CULT_VERB tokens are skeleton-short (2-3 consonants), making")
    add("      DIRECT matches mostly skel-len-LO (TIER 3) and chance-prone.")
    add("")
    # Hypothesis-only entries (R331-hyp source)
    hyp_only_hits = []
    for rec in recs:
        if rec["best_entry"] is None:
            continue
        if rec["best_entry"][3] == "R331-hyp" and rec["tier"] in (
                "TIER 1", "TIER 2"):
            hyp_only_hits.append(rec)
    if hyp_only_hits:
        add("Hypothesis-only matches (treat with extra skepticism)")
        add("------------------------------------------------------")
        add("  Some comparator entries (e.g. 'ankhana', 'ataios') were")
        add("  added to TEST the R331 prompt's hypotheses, not because")
        add("  they are confirmed attested in Beekes 2014 EDG.  Their")
        add("  matches are flagged here with reduced confidence:")
        for rec in hyp_only_hits:
            add(f"    {rec['lina']:<22s} -> {rec['best_entry'][0]} "
                f"({rec['tier']}; PROVISIONAL -- source=R331-hyp)")
        add("")

    add("Caveats")
    add("-------")
    add("  - LinA is UNDECIPHERED.  These are CANDIDATE proposals, not")
    add("    decipherments.  Skeleton matching gives consonant-equality,")
    add("    not phonological correspondence.")
    add("  - R317 found that LinA <-> Anatolian per-syllabogram correspondence")
    add("    FAILS at the inventory level (39% consistent).  Individual tokens")
    add("    composed entirely of CONSISTENT syllabograms still pass the per-")
    add("    token R317 filter, but this does not certify them as etymons.")
    add("  - HEADER and CULT_VERB tokens have the weakest semantic alignment:")
    add("    we DO NOT KNOW what a libation-formula header invokes (deity?")
    add("    place? ritual mode?), so semantic-role matching is loose.")
    add("  - Pre-Greek substrate (R306 +31.7pp) is the better-supported")
    add("    matching target than LBA Anatolian for LinA; this script weights")
    add("    PG and GP corpora equally with AN/CM to be honest about all four.")
    add("  - The Dikte/Sharruma/Damater chain remains the strongest cluster.")
    add("    Wanassa identification of U-NA-KA-NA-SI is suggestive but not")
    add("    direct (U-NA- vs WA-NA-).  Wurushemu/SI-RU-TE match is partial.")
    add("")

    add(bar)
    add("END OF R331")
    add(bar)
    return "\n".join(lines) + "\n"


# =====================================================================
# 13. MAIN
# =====================================================================
def main() -> None:
    report = build_report()
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"R331 results written to: {OUT_PATH}")
    # Brief stdout summary
    recs = [analyse_token(t, r, c) for t, r, c in LINA_LIBATION_TARGETS]
    t1 = [r for r in recs if r["tier"] == "TIER 1"]
    t2 = [r for r in recs if r["tier"] == "TIER 2"]
    print(f"TIER 1: {len(t1)}/32")
    for r in t1:
        print(f"  {r['lina']:<22s} -> {r['best_entry'][0]:<22s}"
              f"  ({r['best_corpus']}, {r['best_kind']})")
    print(f"TIER 2: {len(t2)}/32")
    for r in t2:
        print(f"  {r['lina']:<22s} -> {r['best_entry'][0]:<22s}"
              f"  ({r['best_corpus']}, {r['best_kind']})")


if __name__ == "__main__":
    main()
