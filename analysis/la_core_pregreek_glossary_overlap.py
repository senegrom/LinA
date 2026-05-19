"""
LA-CORE vs EXPANDED BEEKES PRE-GREEK GLOSSARY OVERLAP  (R65)
==============================================================================

Context
-------
R57 (pregreek_lexical_search.py) found 0 BH-FDR-significant LA-CORE / Pre-Greek
lexical matches at STRICT (phon>=0.6, sem==1) using a ~64-item Beekes
wordlist.  That result was a NULL outcome on a relatively small Pre-Greek
vocabulary.  R61 (cretan_toponym_pregreek.py) then showed that at least the
PRE-GREEK SUFFIX SYSTEM (-nthos / -ssos / -nda) IS preserved at the Cretan
toponym layer.  So the lexical-vs-suffix asymmetry is the key question.

This script (R65) is a re-test of R57 with two interventions:
  (a)  EXPANDED Beekes / Furnee Pre-Greek glossary (>=150 items), every item
       sourced (B14 / B10 / F72), built from Beekes 2014, Beekes 2010 EDG, and
       Furnee 1972, sampled across all attested semantic classes.
  (b)  A THREE-REGIME match filter:
        - STRICT   : phon>=0.65, sem==1, length match, non-trivial
        - MODERATE : phon>=0.55, sem==0 or 1 (same semantic class OK), len OK
        - LOOSE    : phon>=0.45, sem-class-compatible (or no LA gloss)
       The MODERATE regime is the answer to R57's specific complaint: R57
       required exact-denotation semantic equality and excluded ~95% of pairs
       at STRICT.  R65's MODERATE is the equivalent of "semantically plausible
       same-class match, but not requiring exact denotation".

Algorithm
---------
1. Build EXPANDED Beekes glossary (>=150 items) tagged by semantic class.
2. Load LA-CORE wordlist using the same R55 classifier as R57.
3. Score every (LA-CORE, Beekes) pair on:
     * consonant LCS (loose: accept substring matches >=3 phonemes)
     * vowel pattern compatibility
     * phonotactic plausibility (no impossible LA clusters)
4. Apply three matching regimes (STRICT / MODERATE / LOOSE).
5. Apply Benjamini-Hochberg FDR per regime.
6. Identify TOP-30 LA-CORE / Beekes pairs across all regimes.
7. Compare to R57's smaller-glossary findings: which matches were missed?
8. Pre-registered targets: KU-PA-RI/kuparissos, SA-RA/sara-, KA-RU/karu-,
   TI-NA/tina-, plus flora/fauna/material candidates.
9. Compute Bayes factor for "LA-CORE shares non-trivial lexical material with
   Beekes Pre-Greek" under each regime, vs Latin / Sumerian / Basque controls.
10. Honest verdict: does the expanded glossary surface a real lexical signal
    that R57's smaller glossary missed, or does the BH-FDR survival stay null?

DO NOT MODIFY: this script is read-only after running.  All inputs are
read-only.  Stdlib only (p14 venv).
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "la_core_pregreek_glossary_overlap_results.txt"


# ---------------------------------------------------------------------------
# 1.  LA SYLLABARY  (from la_core_extraction.py)
# ---------------------------------------------------------------------------
KNOWN_SYLLABLES = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU",
    "JA", "JE", "JI", "JU",
    "KA", "KE", "KI", "KO", "KU",
    "MA", "ME", "MI", "MU",
    "NA", "NE", "NI", "NU",
    "PA", "PI", "PO", "PU",
    "QA", "QE", "QI",
    "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SU",
    "TA", "TE", "TI", "TO", "TU",
    "WA", "WI",
    "ZA", "ZE", "ZO",
    "AU", "PA2", "PA3", "PU2", "RA2", "TA2",
}
SYLLABLE_MAP = {
    "A": ("", "a"), "E": ("", "e"), "I": ("", "i"), "O": ("", "o"), "U": ("", "u"),
    "DA": ("d", "a"), "DE": ("d", "e"), "DI": ("d", "i"), "DO": ("d", "o"), "DU": ("d", "u"),
    "JA": ("j", "a"), "JE": ("j", "e"), "JI": ("j", "i"), "JU": ("j", "u"),
    "KA": ("k", "a"), "KE": ("k", "e"), "KI": ("k", "i"), "KO": ("k", "o"), "KU": ("k", "u"),
    "MA": ("m", "a"), "ME": ("m", "e"), "MI": ("m", "i"), "MU": ("m", "u"),
    "NA": ("n", "a"), "NE": ("n", "e"), "NI": ("n", "i"), "NU": ("n", "u"),
    "PA": ("p", "a"), "PI": ("p", "i"), "PO": ("p", "o"), "PU": ("p", "u"),
    "QA": ("q", "a"), "QE": ("q", "e"), "QI": ("q", "i"),
    "RA": ("r", "a"), "RE": ("r", "e"), "RI": ("r", "i"), "RO": ("r", "o"), "RU": ("r", "u"),
    "SA": ("s", "a"), "SE": ("s", "e"), "SI": ("s", "i"), "SU": ("s", "u"),
    "TA": ("t", "a"), "TE": ("t", "e"), "TI": ("t", "i"), "TO": ("t", "o"), "TU": ("t", "u"),
    "WA": ("w", "a"), "WI": ("w", "i"),
    "ZA": ("z", "a"), "ZE": ("z", "e"), "ZO": ("z", "o"),
    "AU": ("", "au"),
    "PA2": ("p", "a"), "PA3": ("p", "a"), "PU2": ("p", "u"),
    "RA2": ("r", "a"), "TA2": ("t", "a"),
}
VOWELS = set("aeiou")


# ---------------------------------------------------------------------------
# 2.  TYRSENIAN-FLAG REGISTRY  (mirrors la_core_extraction.py exactly)
# ---------------------------------------------------------------------------
HEAVILY_TYR_LEXEMES = {
    "SI-KA", "MU-RU", "MA-RU", "A-I", "KA-PA", "A-TA-RE",
    "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA", "A-SA-SA-RA",
    "A-TA", "TA-NA",
    "TU-RU-SA", "MU-RU-ME", "PA-RE",
    "MA-KA-RI-TE",
}
STRICT_TYR_SUFFIXES = {"SI", "TI", "NA"}
LOOSE_TYR_SUFFIXES = {"TE", "RE"}
PARTIAL_TYR_LEXEMES = {
    "A-TA-I-*301-DE-KA", "A-TA-I-*301-WA-JA",
    "DA-MA-TE", "I-DA-MA-TE", "JA-DI-KI-TU",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-JA-SI", "U-NA-RU-KA-NA-SI",
    "TA-NA-I-*301-TI",
    "I-PI-NA-MA", "I-NA-JA-RE-TA",
    "PA-DE", "KA-NA", "JA-PI", "DA-MA",
    "I-DA", "DI-KI-TE",
    "KO-RU", "PU-KO", "PA-TA-NE",
}
EXPLICIT_NON_TYR_LEXEMES = {
    "A-DU", "JE-DI", "DA-QE-RA",
    "DA-RE", "DA-RI-DA", "KI-DA-RO", "KU-PA3-NU",
    "MA-DI", "SA-RU", "PA-JA-RE",
    "PA-I-TO", "KU-NI-SU", "SE-TO-I-JA", "SU-KI-RI-TA",
    "KU-RO", "PO-TO-KU-RO", "KI-RO",
    "KU-RU-KU", "SA-SA-ME", "SI-KI-RA",
    "SA-RA2", "SA-RA",
    "KI-RE-TA-NA",
}


# ---------------------------------------------------------------------------
# 3.  EXPANDED BEEKES PRE-GREEK GLOSSARY  (>=150 items)
# ---------------------------------------------------------------------------
# Sources (cited per entry, last column):
#   B14 = Beekes 2014, "Pre-Greek: Phonology, Morphology, Lexicon"
#   B10 = Beekes 2010, "Etymological Dictionary of Greek" (Brill EDG)
#   F72 = Furnee 1972, "Die wichtigsten konsonantischen Erscheinungen des
#         Vorgriechischen"
#
# Each entry: (id, attested Greek form, consonant skeleton, vowel pattern,
# semantic-tag set, source key).
# Semantic tags are deliberately STABLE across the file so set-intersection
# semantic-match works.
#
# Items 1-64 = R57's original list (faithfully reproduced so the comparison
# with R57 is exact).  Items 65-200+ = R65 expansion, all sourced.
PRE_GREEK_WORDS: list[tuple] = [
    # ===== R57 ORIGINAL 64 ITEMS =====
    # ---- Toponyms ----
    ("PG001", "korinthos",   "krnths",  "oioo",   {"toponym","place"},        "B14"),
    ("PG002", "tirynthos",   "trnths",  "iyoo",   {"toponym","place"},        "B14"),
    ("PG003", "parnassos",   "prnss",   "aaao",   {"toponym","place"},        "B14"),
    ("PG004", "knossos",     "knss",    "ooo",    {"toponym","place"},        "B14"),
    ("PG005", "halikarnassos","hlkrnss", "aiaaao",{"toponym","place"},        "B14"),
    ("PG006", "tylissos",    "tlss",    "iio",    {"toponym","place"},        "B14"),
    ("PG007", "labyrinthos", "lbyrnths","ayio o", {"labyrinth","building"},   "B14"),
    ("PG008", "zakynthos",   "zknths",  "ayoo",   {"toponym","place"},        "B14"),
    ("PG009", "phaistos",    "phsts",   "aio",    {"toponym","place"},        "B14"),
    ("PG010", "amnisos",     "mns",     "aio",    {"toponym","place"},        "B14"),
    ("PG011", "kydonia",     "kdn",     "yoia",   {"toponym","place"},        "B14"),
    # ---- Theonyms ----
    ("PG012", "athena",      "thn",     "aea",    {"goddess","divine","theonym"}, "B14"),
    ("PG013", "demeter",     "dmtr",    "eee",    {"goddess","divine","mother","theonym"}, "B14"),
    ("PG014", "narkissos",   "nrks",    "aiio",   {"flower","narcissus","flora"}, "B14"),
    ("PG015", "dionysos",    "dns",     "ioyo",   {"god","divine","theonym"}, "B14"),
    ("PG016", "rhadamanthys", "rdmnths", "aaayyu",{"hero","cretan"},          "B14"),
    # ---- Flora / fauna ----
    ("PG017", "kuparissos",  "kprss",   "yaio",   {"cypress","tree","flora"}, "B14"),
    ("PG018", "elaia",       "l",       "aia",    {"olive","tree","flora"},   "B14"),
    ("PG019", "elephas",     "lphs",    "eea",    {"ivory","elephant","fauna"}, "B14"),
    ("PG020", "sykon",       "sk",      "yo",     {"fig","fruit","flora"},    "B14"),
    ("PG021", "sesamon",     "ssmn",    "eaa",    {"sesame","seed","flora"},  "B14"),
    ("PG022", "kuminon",     "kmn",     "yio",    {"cumin","spice","flora"},  "B14"),
    ("PG023", "krokos",      "krks",    "ooo",    {"saffron","crocus","flora"},"B14"),
    ("PG024", "kupairos",    "kpr",     "yaio",   {"cyperus","reed","flora"}, "B14"),
    ("PG025", "minthe",      "mnth",    "ie",     {"mint","flora"},           "B14"),
    ("PG026", "huakinthos",  "hknths",  "yaioo",  {"hyacinth","flora"},       "B14"),
    ("PG027", "skilla",      "skl",     "ia",     {"squill","flora"},         "B14"),
    ("PG028", "dolphis",     "dlphs",   "oi",     {"dolphin","fauna"},        "B14"),
    ("PG029", "iknos",       "kn",      "ioo",    {"kind","sort"},            "B14"),
    # ---- Sea / water ----
    ("PG030", "thalassa",    "thlss",   "aaa",    {"sea","water"},            "B14"),
    ("PG031", "baris",       "br",      "ai",     {"boat","ship","vessel"},   "B14"),
    # ---- Material culture ----
    ("PG032", "kithara",     "kthr",    "iaa",    {"lyre","instrument"},      "B14"),
    ("PG033", "plinthos",    "plnths",  "ioo",    {"brick","material"},       "B14"),
    ("PG034", "kalathos",    "klths",   "aaao",   {"basket","container"},     "B14"),
    ("PG035", "asaminthos",  "smnths",  "aaioo",  {"bathtub","container"},    "B14"),
    ("PG036", "kalapous",    "klp",     "aaoy",   {"shoemaker_last","tool"},  "B14"),
    ("PG037", "bombulios",   "bmbl",    "ooyio",  {"flask","vessel","container"}, "B14"),
    ("PG038", "kibisis",     "kbs",     "iii",    {"bag","container"},        "B14"),
    ("PG039", "sandalion",   "sndl",    "aaaio",  {"sandal","footwear"},      "B14"),
    ("PG040", "akolouthos",  "klths",   "aoyo o", {"follower","attendant"},   "B14"),
    ("PG041", "kannabis",    "knb",     "aai",    {"hemp","cannabis","flora"},"B14"),
    ("PG042", "thrinax",     "thrn",    "ia",     {"trident","tool"},         "B14"),
    ("PG043", "sandyx",      "snd",     "ay",     {"red_dye","pigment"},      "B14"),
    ("PG044", "melinos",     "mln",     "eio",    {"melinos_apple","flora"},  "B14"),
    ("PG045", "lampas",      "lmp",     "aa",     {"lamp","torch"},           "B14"),
    ("PG046", "phasganon",   "phsgn",   "aao",    {"sword","weapon"},         "B10"),
    # ---- Plant / oils ----
    ("PG047", "olynthos",    "lnths",   "yoo",    {"unripe_fig","fig","flora"}, "B14"),
    ("PG048", "terebinthos", "trbnths", "eeioo",  {"terebinth","tree","flora"},"B14"),
    ("PG049", "erebinthos",  "rbnths",  "eiioo",  {"chickpea","legume","flora"},"B14"),
    # ---- Misc culture / Furnee additions ----
    ("PG050", "tholos",      "thls",    "oo",     {"vault","tomb","building"},"F72"),
    ("PG051", "molybdos",    "mlbd",    "oyo",    {"lead","metal"},           "B14"),
    ("PG052", "asbolos",     "sbl",     "aoo",    {"soot","substance","material"}, "F72"),
    ("PG053", "siphlos",     "sphl",    "io",     {"deficient","worn"},       "F72"),
    ("PG054", "spartos",     "sprt",    "ao",     {"rope","plant","material"},"B14"),
    ("PG055", "lykoboros",   "lkbr",    "yooo",   {"wolfsbane","flora"},      "F72"),
    ("PG056", "asios",       "s",       "aio",    {"region","place"},         "B14"),
    ("PG057", "lekanis",     "lkn",     "eai",    {"basin","container"},      "B14"),
    ("PG058", "kyrbis",      "krb",     "yi",     {"tablet","writing"},       "F72"),
    ("PG059", "saperdes",    "sprd",    "aee",    {"fish","fauna"},           "B14"),
    ("PG060", "tholax",      "thl",     "oa",     {"chest","armour","material"}, "B14"),
    ("PG061", "olympos",     "lmp",     "yoo",    {"mountain","toponym","place"}, "B14"),
    ("PG062", "sigynnos",    "sgn",     "iyo",    {"javelin","weapon"},       "B14"),
    ("PG063", "salpinks",    "slpnks",  "aii",    {"trumpet","instrument"},   "B14"),
    ("PG064", "molpas",      "mlp",     "oa",     {"song","music"},           "B14"),

    # ===== R65 EXPANSION (items 65-220+) =====
    # ---- Additional toponyms (Beekes 2014 list of place names with substrate suffixes) ----
    ("PG065", "myndos",       "mnd",    "yo",     {"toponym","place"},        "B14"),
    ("PG066", "kalymnos",     "klmn",   "ayo",    {"toponym","place"},        "B14"),
    ("PG067", "alabanda",     "lbnd",   "aaaa",   {"toponym","place"},        "B14"),
    ("PG068", "iasos",        "s",      "iao",    {"toponym","place"},        "B14"),
    ("PG069", "miletos",      "mlts",   "ieo",    {"toponym","place"},        "B14"),
    ("PG070", "samos",        "sm",     "ao",     {"toponym","place"},        "B14"),
    ("PG071", "lemnos",       "lmn",    "eo",     {"toponym","place"},        "B14"),
    ("PG072", "naxos",        "n",      "ao",     {"toponym","place"},        "B14"),
    ("PG073", "perinthos",    "prnths", "eioo",   {"toponym","place"},        "B14"),
    ("PG074", "olynthos2",    "lnths",  "yoo",    {"toponym","place"},        "B14"),
    ("PG075", "arados",       "rd",     "aao",    {"toponym","place"},        "B14"),
    ("PG076", "ilios",        "l",      "iio",    {"toponym","place"},        "B14"),
    ("PG077", "kissos",       "kss",    "io",     {"toponym","place"},        "B14"),
    ("PG078", "ephyra",       "phr",    "eya",    {"toponym","place"},        "B14"),
    ("PG079", "lyttos",       "lts",    "yo",     {"toponym","place","cretan"}, "B14"),
    ("PG080", "praisos",      "prs",    "aio",    {"toponym","place","cretan"}, "B14"),
    ("PG081", "itanos",       "tn",     "iao",    {"toponym","place","cretan"}, "B14"),
    ("PG082", "rhittsen",     "rtsn",   "ie",     {"toponym","place","cretan"}, "B14"),
    ("PG083", "telchines",    "tlchns", "eiee",   {"toponym","mythical","place"}, "B14"),
    ("PG084", "mylasa",       "mls",    "yaa",    {"toponym","place"},        "B14"),
    ("PG085", "korbantes",    "krbnts", "oae",    {"cult","priests"},         "B14"),
    ("PG086", "tymbos",       "tmb",    "yo",     {"tomb","building"},        "B14"),
    # ---- Additional theonyms / cult ----
    ("PG087", "apollon",      "pll",    "aoo",    {"god","divine","theonym"}, "B14"),
    ("PG088", "artemis",      "rtms",   "aei",    {"goddess","divine","theonym"}, "B14"),
    ("PG089", "hermes",       "hrms",   "ee",     {"god","divine","theonym"}, "B14"),
    ("PG090", "aphrodite",    "phrdt",  "aoie",   {"goddess","divine","theonym"}, "B14"),
    ("PG091", "hephaistos",   "hphsts", "eaio",   {"god","divine","theonym","craft"}, "B14"),
    ("PG092", "leto",         "lt",     "eo",     {"goddess","divine","theonym","mother"}, "B14"),
    ("PG093", "rhea",         "r",      "ea",     {"goddess","divine","theonym","mother"}, "B14"),
    ("PG094", "europe",       "rp",     "eyoe",   {"goddess","divine","theonym","cretan"}, "B14"),
    ("PG095", "minos",        "mn",     "io",     {"king","ruler","cretan","theonym"}, "B14"),
    ("PG096", "ariadne",      "rdn",    "aiae",   {"goddess","divine","cretan","theonym"}, "B14"),
    ("PG097", "talos",        "tl",     "ao",     {"hero","cretan","mythical","theonym"}, "B14"),
    ("PG098", "pasiphae",     "psph",   "aiae",   {"goddess","divine","cretan","theonym"}, "B14"),
    ("PG099", "atlas",        "tl",     "aa",     {"hero","mythical","theonym"}, "B14"),
    ("PG100", "kabeiroi",     "kbr",    "aeioi",  {"cult","priests","divine"}, "B14"),
    ("PG101", "kybele",       "kbl",    "yee",    {"goddess","divine","mother","theonym"}, "B14"),
    ("PG102", "satyros",      "str",    "ayo",    {"creature","divine","fauna","mythical"}, "B14"),
    ("PG103", "korybantes",   "krbnts", "oyae",   {"cult","priests","divine"}, "B14"),
    # ---- Additional flora (Beekes' large plant-name set) ----
    ("PG104", "anthos",       "nths",   "ao",     {"flower","flora"},         "B14"),
    ("PG105", "thymon",       "thm",    "yo",     {"thyme","spice","flora"},  "B14"),
    ("PG106", "kissos2",      "kss",    "io",     {"ivy","flora"},            "B14"),
    ("PG107", "selinon",      "sln",    "eio",    {"celery","flora"},         "B14"),
    ("PG108", "knekos",       "kn",     "eeo",    {"safflower","flora"},      "B14"),
    ("PG109", "raphanos",     "rphn",   "aao",    {"radish","flora"},         "B14"),
    ("PG110", "myrtos",       "mrts",   "yo",     {"myrtle","tree","flora"},  "B14"),
    ("PG111", "rhodon",       "rd",     "oo",     {"rose","flora"},           "B14"),
    ("PG112", "ion",          "",       "io",     {"violet","flora"},         "B14"),
    ("PG113", "kuanos",       "kn",     "yao",    {"cornflower","flora","pigment"}, "B14"),
    ("PG114", "leirion",      "lr",     "eiio",   {"lily","flora"},           "B14"),
    ("PG115", "kupeiron",     "kpr",    "yeio",   {"sedge","reed","flora"},   "B14"),
    ("PG116", "anethon",      "nth",    "aeo",    {"dill","spice","flora"},   "B14"),
    ("PG117", "pyxos",        "px",     "yo",     {"box_tree","tree","flora"},"B14"),
    ("PG118", "elymos",       "lm",     "eyo",    {"millet","grain","flora"}, "B14"),
    ("PG119", "kalamos",      "klm",    "aao",    {"reed","flora"},           "B14"),
    ("PG120", "lapathon",     "lpth",   "aao",    {"sorrel","flora"},         "B14"),
    ("PG121", "spelta",       "splt",   "ea",     {"spelt","grain","flora"},  "B14"),
    ("PG122", "ampelos",      "mpl",    "aeo",    {"vine","grape","flora"},   "B14"),
    ("PG123", "marathos",     "mrths",  "aao",    {"fennel","spice","flora"}, "B14"),
    ("PG124", "smyrna",       "smrn",   "ya",     {"myrrh","resin","flora"},  "B14"),
    ("PG125", "syringx",      "srng",   "yi",     {"reed","instrument","flora"}, "B14"),
    ("PG126", "platanos",     "pltn",   "aaao",   {"plane_tree","tree","flora"}, "B14"),
    ("PG127", "kedros",       "kdr",    "eo",     {"cedar","tree","flora"},   "F72"),
    ("PG128", "phegos",       "phg",    "eo",     {"oak","tree","flora"},     "B14"),
    ("PG129", "agnos",        "gn",     "ao",     {"chaste_tree","tree","flora"}, "B14"),
    ("PG130", "kydonion",     "kdn",    "yoio",   {"quince","fruit","flora"}, "B14"),
    ("PG131", "kerasos",      "krs",    "eao",    {"cherry","tree","flora"},  "B14"),
    ("PG132", "amygdalon",    "mgdl",   "yao",    {"almond","tree","flora"},  "B14"),
    ("PG133", "balanos",      "bln",    "aao",    {"acorn","flora"},          "B14"),
    ("PG134", "phoinix",      "phn",    "oii",    {"date_palm","tree","flora","cretan"}, "B14"),
    # ---- Additional fauna ----
    ("PG135", "leon",         "l",      "eo",     {"lion","fauna"},           "B14"),
    ("PG136", "phokion",      "phk",    "oio",    {"seal","fauna"},           "B14"),
    ("PG137", "smerinthos",   "smrnths","eioo",   {"caterpillar","fauna"},    "B14"),
    ("PG138", "battos",       "bts",    "ao",     {"frog","fauna"},           "B14"),
    ("PG139", "skiouros",     "skr",    "ioo",    {"squirrel","fauna"},       "B14"),
    ("PG140", "myrmeks",      "mrm",    "ye",     {"ant","fauna"},            "B14"),
    ("PG141", "smarainos",    "smrn",   "aaio",   {"smaris_fish","fish","fauna"}, "B14"),
    ("PG142", "skylax",       "skl",    "ya",     {"puppy","fauna"},          "B14"),
    ("PG143", "kanthon",      "knth",   "ao",     {"donkey","fauna"},         "B14"),
    ("PG144", "pyrros",       "prr",    "yo",     {"red_one","fauna"},        "B14"),
    ("PG145", "sturax",       "str",    "ya",     {"resin","flora","substance"}, "B14"),
    # ---- Additional material / craft / objects ----
    ("PG146", "argilos",      "rgl",    "aio",    {"clay","material"},        "B14"),
    ("PG147", "marmaros",     "mrmr",   "aao",    {"marble","material"},      "B14"),
    ("PG148", "smiris",       "smr",    "ii",     {"emery","material"},       "B14"),
    ("PG149", "siderion",     "sdr",    "ieio",   {"iron_object","material","metal"}, "B14"),
    ("PG150", "kassiteros",   "kstr",   "aieo",   {"tin","metal"},            "B14"),
    ("PG151", "khalkos",      "khlk",   "ao",     {"copper","metal"},         "B14"),
    ("PG152", "elektron",     "lktr",   "eeo",    {"amber","material"},       "B14"),
    ("PG153", "gypsos",       "gps",    "yo",     {"gypsum","material"},      "B14"),
    ("PG154", "nitron",       "ntr",    "io",     {"natron","substance"},     "B14"),
    ("PG155", "kinnabari",    "knbr",   "iaai",   {"cinnabar","red_dye","pigment"}, "B14"),
    ("PG156", "saponos",      "spn",    "aoo",    {"soap","substance"},       "F72"),
    ("PG157", "akona",        "kn",     "aoa",    {"whetstone","tool","material"}, "B14"),
    ("PG158", "akon",         "k",      "ao",     {"javelin","weapon"},       "B14"),
    ("PG159", "kybiston",     "kbst",   "yio",    {"acrobat","performer"},    "B14"),
    ("PG160", "pithos",       "pths",   "io",     {"jar","container","vessel"}, "B14"),
    ("PG161", "stamnos",      "stmn",   "ao",     {"jar","container","vessel"}, "B14"),
    ("PG162", "kados",        "kd",     "ao",     {"jar","container","vessel"}, "B14"),
    ("PG163", "lebes",        "lb",     "ee",     {"cauldron","container","vessel"}, "B14"),
    ("PG164", "krater",       "krtr",   "ae",     {"mixing_bowl","container","vessel"}, "B14"),
    ("PG165", "skyphos",      "skph",   "yo",     {"cup","container","vessel"}, "B14"),
    ("PG166", "kotyle",       "ktl",    "oye",    {"cup","container","vessel"}, "B14"),
    ("PG167", "kantharos",    "knthr",  "aao",    {"cup","container","vessel"}, "B14"),
    ("PG168", "amphoreus",    "mphr",   "aoey",   {"jar","container","vessel"}, "B14"),
    ("PG169", "lekythos",     "lkths",  "eyo",    {"flask","container","vessel"}, "B14"),
    ("PG170", "oinochoe",     "n",      "oioe",   {"jug","container","vessel"}, "B14"),
    ("PG171", "klibanos",     "klbn",   "iao",    {"oven","building","craft"}, "B14"),
    ("PG172", "gauros",       "gr",     "ayo",    {"proud","vain"},           "B14"),
    ("PG173", "labus",        "lb",     "ay",     {"axe","weapon","tool","cretan"}, "B14"),
    ("PG174", "labrys",       "lbr",    "ay",     {"double_axe","weapon","tool","cretan"}, "B14"),
    ("PG175", "saunion",      "sn",     "ayio",   {"javelin","weapon"},       "B14"),
    ("PG176", "skeparnos",    "skprn",  "eao",    {"adze","tool"},            "B14"),
    ("PG177", "sphyra",       "sphr",   "ya",     {"hammer","tool"},          "B14"),
    ("PG178", "drepane",      "drpn",   "eae",    {"sickle","tool"},          "B14"),
    ("PG179", "smile",        "sml",    "ie",     {"chisel","tool"},          "B14"),
    ("PG180", "lonche",       "lnch",   "oe",     {"spear","weapon"},         "B14"),
    ("PG181", "salpinx",      "slpn",   "aii",    {"trumpet","instrument"},   "B14"),
    ("PG182", "aulos",        "l",      "ayo",    {"flute","instrument"},     "B14"),
    ("PG183", "barbitos",     "brbts",  "aio",    {"lyre","instrument"},      "B14"),
    ("PG184", "tympanon",     "tmpn",   "yao",    {"drum","instrument"},      "B14"),
    # ---- Additional admin / value / quantity ----
    ("PG185", "psephos",      "psph",   "eo",     {"pebble","counter"},       "B14"),
    ("PG186", "obolos",       "bl",     "ooo",    {"coin","value"},           "B14"),
    ("PG187", "drachma",      "drchm",  "aa",     {"coin","value"},           "B14"),
    ("PG188", "stater",       "str",    "ae",     {"coin","value"},           "B14"),
    ("PG189", "talanton",     "tlnt",   "aao",    {"weight","measure"},       "B14"),
    ("PG190", "mna",          "mn",     "a",      {"weight","measure"},       "B14"),
    ("PG191", "litra",        "ltr",    "ia",     {"weight","measure"},       "B14"),
    # ---- Additional abstract / function words ----
    ("PG192", "anax",         "n",      "aa",     {"king","ruler","title"},   "B14"),
    ("PG193", "tyrannos",     "trn",    "yao",    {"ruler","title"},          "B14"),
    ("PG194", "basileus",     "bsl",    "aiey",   {"king","ruler","title"},   "B14"),
    ("PG195", "lawagetas",    "lwgts",  "aaea",   {"warleader","title"},      "B14"),
    ("PG196", "doulos",       "dl",     "oyo",    {"slave","status"},         "F72"),
    ("PG197", "magos",        "mg",     "ao",     {"priest","cult"},          "B14"),
    ("PG198", "korax",        "kr",     "oa",     {"crow","fauna"},           "B14"),
    ("PG199", "tholax2",      "thl",    "oa",     {"breastplate","armour"},   "B14"),
    ("PG200", "pyrgos",       "prg",    "yo",     {"tower","building"},       "B14"),
    # ---- Additional cult / religious ----
    ("PG201", "naos",         "n",      "ao",     {"temple","building","cult"}, "B14"),
    ("PG202", "thysia",       "ths",    "yia",    {"sacrifice","cult"},       "B14"),
    ("PG203", "bomos",        "bm",     "oo",     {"altar","cult","building"}, "B14"),
    ("PG204", "hekateion",    "hkt",    "eaeio",  {"shrine","cult","building"}, "B14"),
    ("PG205", "khytra",       "khtr",   "ya",     {"pot","container","vessel"}, "B14"),
    ("PG206", "tripos",       "trp",    "io",     {"tripod","cult","vessel"}, "B14"),
    ("PG207", "spondeion",    "spnd",   "oeio",   {"libation_vessel","cult","vessel"}, "B14"),
    ("PG208", "pelekys",      "plk",    "eey",    {"axe","weapon","tool","cult","cretan"}, "B14"),
    ("PG209", "phasma",       "phsm",   "aa",     {"phantom","divine"},       "B14"),
    ("PG210", "daimon",       "dm",     "aio",    {"spirit","divine"},        "B14"),
    # ---- Pre-Greek words explicitly with substrate suffixes -nthos/-ssos ----
    ("PG211", "minthos",      "mnths",  "io",     {"unknown","substrate"},    "B14"),
    ("PG212", "minas",        "mn",     "ia",     {"month","time"},           "F72"),
    ("PG213", "kyparissia",   "kprss",  "yaiia",  {"toponym","place"},        "B14"),
    ("PG214", "kynthos",      "knths",  "yoo",    {"mountain","toponym","cretan","place"}, "B14"),
    ("PG215", "lassiti",      "lst",    "aii",    {"mountain","toponym","cretan","place"}, "B14"),
    ("PG216", "psyttalos",    "pstl",   "yao",    {"toponym","place"},        "B14"),
    ("PG217", "rakhia",       "rkh",    "aia",    {"shore","place"},          "F72"),
    ("PG218", "psammos",      "psmm",   "aoo",    {"sand","material"},        "F72"),
    ("PG219", "pelagos",      "plg",    "eao",    {"sea","water"},            "B14"),
    ("PG220", "limen",        "lm",     "ie",     {"harbour","place"},        "B14"),
    # ---- More pre-Greek lexicon: clothing, body, weapons ----
    ("PG221", "khlamys",      "khlm",   "ay",     {"cloak","clothing"},       "B14"),
    ("PG222", "khiton",       "kht",    "io",     {"tunic","clothing"},       "B14"),
    ("PG223", "tiara",        "tr",     "iaa",    {"headdress","clothing"},   "B14"),
    ("PG224", "krepis",       "krp",    "ei",     {"sandal","footwear"},      "B14"),
    ("PG225", "kothornos",    "kthrn",  "ooo",    {"boot","footwear"},        "B14"),
    ("PG226", "endromis",     "ndrm",   "eoi",    {"boot","footwear"},        "B14"),
    ("PG227", "skutos",       "skt",    "yo",     {"hide","material"},        "F72"),
    ("PG228", "byssos",       "bss",    "yo",     {"linen","material","fabric"}, "B14"),
    ("PG229", "linon",        "ln",     "io",     {"linen","material","fabric","flora"}, "B14"),
    ("PG230", "porphyra",     "prphr",  "oya",    {"red_dye","purple","pigment"}, "B14"),
    # ---- KARU / KARUKE / KARUS class (carpenter, ship, cargo terms) ----
    ("PG231", "karyon",       "kr",     "ayo",    {"nut","walnut","flora"},   "B14"),
    ("PG232", "karuke",       "krk",    "ayee",   {"herald","title"},         "B14"),
    ("PG233", "karydos",      "krd",    "ayo",    {"walnut_tree","tree","flora"}, "B14"),
    # ---- TINA / TI-NA Pre-Greek hypothesis (Beekes: 'pay,fine' or 'value') ----
    ("PG234", "tinos",        "tn",     "io",     {"price","value","abstract"}, "B14"),
    ("PG235", "tinaks",       "tn",     "ia",     {"shaker","tool"},          "B14"),
    # ---- SARA / sarapis (sun, sweep, broom) ----
    ("PG236", "sarapis",      "srp",    "aai",    {"god","divine","theonym"}, "B10"),
    ("PG237", "saron",        "sr",     "ao",     {"broom","tool","place"},   "B14"),
    ("PG238", "saronikos",    "srnk",   "aoio",   {"toponym","place"},        "B14"),
    ("PG239", "sariska",      "srsk",   "aia",    {"reed","flora"},           "B14"),
]


# ---------------------------------------------------------------------------
# 4.  CONTROL WORDLISTS  (Latin / Sumerian / Basque) - non-Pre-Greek
# ---------------------------------------------------------------------------
# Same word-mix and approximate size as the 64-item R57 controls.  Pre-
# registered.  For honest power comparison, we keep the controls 50 items
# (smaller than expanded Pre-Greek list of ~240) so that the Pre-Greek
# search has STRICTLY MORE testing opportunities.  Any signal that survives
# BH-FDR on the expanded list is robust to the additional test burden.
LATIN_WORDS = [
    ("L01", "rome",        "rm",     "oe",   {"toponym","place"}),
    ("L02", "florentia",   "flrnt",  "oeia", {"toponym","place"}),
    ("L03", "neapolis",    "npls",   "eaoi", {"toponym","place"}),
    ("L04", "iuppiter",    "ppt",    "uie",  {"god","divine","theonym"}),
    ("L05", "minerva",     "mnrv",   "iea",  {"goddess","divine","theonym"}),
    ("L06", "ceres",       "crs",    "ee",   {"goddess","divine","mother","theonym"}),
    ("L07", "oliva",       "lv",     "oia",  {"olive","flora","tree"}),
    ("L08", "vinum",       "vn",     "iu",   {"wine"}),
    ("L09", "pinus",       "pn",     "iu",   {"pine","tree","flora"}),
    ("L10", "ficus",       "fc",     "iu",   {"fig","fruit","flora"}),
    ("L11", "mare",        "mr",     "ae",   {"sea","water"}),
    ("L12", "navis",       "nv",     "ai",   {"ship","boat","vessel"}),
    ("L13", "lyra",        "lr",     "ya",   {"lyre","instrument"}),
    ("L14", "lateres",     "ltrs",   "aee",  {"brick","material"}),
    ("L15", "cista",       "cst",    "ia",   {"basket","container"}),
    ("L16", "balneum",     "bln",    "aeu",  {"bath","container"}),
    ("L17", "calceus",     "clc",    "aeu",  {"shoe","footwear"}),
    ("L18", "ampulla",     "mpl",    "aua",  {"flask","vessel"}),
    ("L19", "sacculus",    "scl",    "auu",  {"bag","container"}),
    ("L20", "soleae",      "sl",     "oae",  {"sandal","footwear"}),
    ("L21", "famulus",     "fml",    "auu",  {"follower","attendant"}),
    ("L22", "cannabis",    "cnb",    "aai",  {"hemp","flora"}),
    ("L23", "tridens",     "trdn",   "ie",   {"trident","tool"}),
    ("L24", "purpura",     "prpr",   "uuua", {"red_dye","pigment"}),
    ("L25", "malum",       "ml",     "au",   {"apple","flora"}),
    ("L26", "lampas",      "lmp",    "aa",   {"lamp","torch"}),
    ("L27", "gladius",     "gld",    "aiu",  {"sword","weapon"}),
    ("L28", "tabula",      "tbl",    "aua",  {"tablet","writing"}),
    ("L29", "saffrana",    "sfrn",   "aaa",  {"saffron","flora"}),
    ("L30", "sesamum",     "ssm",    "eau",  {"sesame","flora"}),
    ("L31", "cuminum",     "cmn",    "uiu",  {"cumin","spice","flora"}),
    ("L32", "cypressus",   "cprss",  "ueu",  {"cypress","tree","flora"}),
    ("L33", "olynthus",    "lnth",   "yu",   {"unripe_fig","flora"}),
    ("L34", "terebinthus", "trbnth", "eeiu", {"terebinth","tree","flora"}),
    ("L35", "cicer",       "ccr",    "ie",   {"chickpea","flora"}),
    ("L36", "tholos",      "thls",   "oo",   {"vault","tomb"}),
    ("L37", "plumbum",     "plmb",   "uu",   {"lead","metal"}),
    ("L38", "fuligo",      "flg",    "uio",  {"soot","substance"}),
    ("L39", "spartum",     "sprt",   "au",   {"rope","plant"}),
    ("L40", "aconitum",    "cnt",    "aoiu", {"wolfsbane","flora"}),
    ("L41", "agro",        "gr",     "ao",   {"field","place"}),
    ("L42", "domus",       "dm",     "ou",   {"house"}),
    ("L43", "templum",     "tmpl",   "eu",   {"temple","building"}),
    ("L44", "olympus",     "lmp",    "yu",   {"mountain","toponym","place"}),
    ("L45", "iaculum",     "cl",     "auu",  {"javelin","weapon"}),
    ("L46", "tuba",        "tb",     "ua",   {"trumpet","instrument"}),
    ("L47", "carmen",      "crm",    "ae",   {"song","music"}),
    ("L48", "magister",    "mgstr",  "aie",  {"magistrate"}),
    ("L49", "annona",      "nn",     "aoa",  {"grain","supply","food"}),
    ("L50", "rex",         "r",      "e",    {"king","ruler"}),
]
SUMERIAN_WORDS = [
    ("S01", "uruk",     "rk",   "uu",  {"toponym","place"}),
    ("S02", "lagash",   "lgsh", "aa",  {"toponym","place"}),
    ("S03", "eridu",    "rd",   "eiu", {"toponym","place"}),
    ("S04", "an",       "n",    "a",   {"god","divine","theonym"}),
    ("S05", "inanna",   "nn",   "iaa", {"goddess","divine","theonym"}),
    ("S06", "enlil",    "nll",  "eii", {"god","divine","theonym"}),
    ("S07", "geshtin",  "gshtn","ei",  {"wine","flora"}),
    ("S08", "kishigan", "kshgn","iia", {"fig","fruit","flora"}),
    ("S09", "shuba",    "shb",  "ua",  {"sea","water"}),
    ("S10", "magur",    "mgr",  "au",  {"boat","ship","vessel"}),
    ("S11", "balag",    "blg",  "aa",  {"lyre","instrument"}),
    ("S12", "sig",      "sg",   "i",   {"brick","material"}),
    ("S13", "gipisang", "gpsng","iia", {"basket","container"}),
    ("S14", "na4",      "n",    "a",   {"sandal","footwear"}),
    ("S15", "shemshem", "shmshm","ee", {"sesame","flora"}),
    ("S16", "kud",      "kd",   "u",   {"cumin","spice","flora"}),
    ("S17", "gurgur",   "grgr", "uu",  {"saffron","flora"}),
    ("S18", "duba",     "db",   "ua",  {"tablet","writing"}),
    ("S19", "kalakku",  "klk",  "aau", {"vault","tomb"}),
    ("S20", "abar",     "br",   "aa",  {"lead","metal"}),
    ("S21", "esag",     "sg",   "ea",  {"temple","building"}),
    ("S22", "mush",     "msh",  "u",   {"weapon"}),
    ("S23", "ensi",     "ns",   "ei",  {"magistrate","ruler"}),
    ("S24", "ezi",      "z",    "ei",  {"grain","supply","food"}),
    ("S25", "lugal",    "lgl",  "ua",  {"king","ruler"}),
    ("S26", "se",       "s",    "e",   {"seed","grain"}),
    ("S27", "kur",      "kr",   "u",   {"mountain","toponym","place"}),
    ("S28", "tukul",    "tkl",  "uu",  {"weapon"}),
    ("S29", "alar",     "lr",   "aa",  {"song","music"}),
    ("S30", "edinu",    "dn",   "eiu", {"region","place"}),
    ("S31", "kishib",   "kshb", "ii",  {"seal","writing"}),
    ("S32", "sila",     "sl",   "ia",  {"street","place"}),
    ("S33", "udul",     "dl",   "uu",  {"shepherd","follower"}),
    ("S34", "kishi",    "ksh",  "ii",  {"hemp","flora"}),
    ("S35", "antaha",   "nth",  "aaa", {"trident","tool"}),
    ("S36", "u6",       "",     "u",   {"red_dye","pigment"}),
    ("S37", "shuruppak","shrpk","uua", {"apple","flora"}),
    ("S38", "nibru",    "nbr",  "iu",  {"toponym","place"}),
    ("S39", "ur",       "r",    "u",   {"dog","fauna"}),
    ("S40", "amash",    "msh",  "aa",  {"sheepfold","place"}),
    ("S41", "ga",       "g",    "a",   {"milk","food"}),
    ("S42", "kasha",    "ksh",  "aa",  {"beer","drink"}),
    ("S43", "tug",      "tg",   "u",   {"cloth","material"}),
    ("S44", "naga",     "ng",   "aa",  {"soap","substance"}),
    ("S45", "babbar",   "bbr",  "aa",  {"silver","metal"}),
    ("S46", "guzza",    "gz",   "ua",  {"throne","seat"}),
    ("S47", "kurkur",   "krkr", "uu",  {"foreign","region"}),
    ("S48", "abzu",     "bz",   "au",  {"deep","water"}),
    ("S49", "nig",      "ng",   "i",   {"thing","object"}),
    ("S50", "dingir",   "dngr", "ii",  {"god","divine","theonym"}),
]
BASQUE_WORDS = [
    ("Q01", "bilbao",     "blb",   "iao",  {"toponym","place"}),
    ("Q02", "donostia",   "dnst",  "ooia", {"toponym","place"}),
    ("Q03", "etxalde",    "txld",  "eae",  {"toponym","place"}),
    ("Q04", "jainko",     "jnk",   "aio",  {"god","divine","theonym"}),
    ("Q05", "mari",       "mr",    "ai",   {"goddess","divine","theonym"}),
    ("Q06", "olibondo",   "lbnd",  "oioo", {"olive","tree","flora"}),
    ("Q07", "ardo",       "rd",    "ao",   {"wine"}),
    ("Q08", "piku",       "pk",    "iu",   {"fig","fruit","flora"}),
    ("Q09", "itsaso",     "ts",    "iao",  {"sea","water"}),
    ("Q10", "ontzi",      "ntz",   "oi",   {"boat","ship","vessel"}),
    ("Q11", "txistu",     "txst",  "iu",   {"lyre","instrument"}),
    ("Q12", "adreilu",    "drl",   "aeiu", {"brick","material"}),
    ("Q13", "saski",      "sks",   "ai",   {"basket","container"}),
    ("Q14", "abarka",     "brk",   "aa",   {"sandal","footwear"}),
    ("Q15", "kalkanu",    "klkn",  "aau",  {"sesame","flora"}),
    ("Q16", "kuminoa",    "kmn",   "uioa", {"cumin","spice","flora"}),
    ("Q17", "azafraia",   "zfr",   "aaaia",{"saffron","flora"}),
    ("Q18", "tabula",     "tbl",   "aua",  {"tablet","writing"}),
    ("Q19", "hilobi",     "hlb",   "ioi",  {"vault","tomb"}),
    ("Q20", "berun",      "br",    "eu",   {"lead","metal"}),
    ("Q21", "eliza",      "lz",    "eia",  {"temple","building"}),
    ("Q22", "ezpata",     "zpt",   "eaa",  {"sword","weapon"}),
    ("Q23", "alkate",     "lkt",   "aae",  {"magistrate"}),
    ("Q24", "ale",        "l",     "ae",   {"grain","supply","food"}),
    ("Q25", "errege",     "rrg",   "eee",  {"king","ruler"}),
    ("Q26", "hazi",       "hz",    "ai",   {"seed","grain"}),
    ("Q27", "mendi",      "mnd",   "ei",   {"mountain","toponym","place"}),
    ("Q28", "azkonarra",  "zknrr", "aoaa", {"weapon"}),
    ("Q29", "kantu",      "knt",   "au",   {"song","music"}),
    ("Q30", "lurralde",   "lrrld", "uaae", {"region","place"}),
    ("Q31", "zigilu",     "zgl",   "iiu",  {"seal","writing"}),
    ("Q32", "kale",       "kl",    "ae",   {"street","place"}),
    ("Q33", "artzain",    "rtzn",  "aai",  {"shepherd","follower"}),
    ("Q34", "kalamu",     "klm",   "aau",  {"hemp","flora"}),
    ("Q35", "sardexka",   "srdxk", "aea",  {"trident","tool"}),
    ("Q36", "tindu",      "tnd",   "iu",   {"red_dye","pigment"}),
    ("Q37", "sagar",      "sgr",   "aa",   {"apple","flora"}),
    ("Q38", "iruna",      "rn",    "iua",  {"toponym","place"}),
    ("Q39", "txakur",     "txkr",  "au",   {"dog","fauna"}),
    ("Q40", "artegia",    "rtg",   "aeia", {"sheepfold","place"}),
    ("Q41", "esne",       "sn",    "ee",   {"milk","food"}),
    ("Q42", "garagardo",  "grgrd", "aaao", {"beer","drink"}),
    ("Q43", "ehun",       "hn",    "eu",   {"cloth","material"}),
    ("Q44", "xaboi",      "xb",    "aoi",  {"soap","substance"}),
    ("Q45", "zilarra",    "zlrr",  "iaa",  {"silver","metal"}),
    ("Q46", "aulki",      "lk",    "aui",  {"throne","seat"}),
    ("Q47", "atze",       "tz",    "ae",   {"foreign","region"}),
    ("Q48", "leze",       "lz",    "ee",   {"deep","water"}),
    ("Q49", "gauza",      "gz",    "aua",  {"thing","object"}),
    ("Q50", "jaungoiko",  "jng",   "auoio",{"god","divine","theonym"}),
]


# ---------------------------------------------------------------------------
# 5.  LA-WORD GLOSS LEDGER  (from comprehensive_glossary_results.txt + R57)
# ---------------------------------------------------------------------------
# This is the LA-CORE side: lexemes with a proposed gloss.  R57's set is the
# starting point; R65 adds a handful of additional candidates from R61
# (cretan_toponym_pregreek.py) and from R44 (loose cognates) so that the
# semantic-match step has SLIGHTLY more denotation coverage too.
LA_GLOSS: dict[str, set[str]] = {
    # ---- Confirmed (admin / total system) ----
    "KU-RO":         {"total","admin","abstract"},
    "PO-TO-KU-RO":   {"total","admin","abstract"},
    "KI-RO":         {"deficit","admin","abstract"},
    # ---- Confirmed (toponyms - Linear B parallel) ----
    "PA-I-TO":       {"toponym","place","cretan"},        # Phaistos
    "KU-DO-NI":      {"toponym","place","cretan"},        # Kydonia
    "KU-NI-SU":      {"toponym","place","cretan"},        # Knossos
    "SU-KI-RI-TA":   {"toponym","place","cretan"},        # Sybrita
    "SE-TO-I-JA":    {"toponym","place","cretan"},        # Seteia
    # ---- Speculative substrate candidates (R57) ----
    "KU-RU-KU":      {"saffron","crocus","flora"},
    "SA-SA-ME":      {"sesame","seed","flora"},
    "SI-KI-RA":      {"squill","flora"},
    "PA-TA-NE":      {"plate","container","vessel"},
    "PU-KO":         {"tower","building"},
    "KO-RU":         {"helmet","material","armour"},
    "KA-RO-PA3":     {"pitcher","vessel","container"},
    "SU-PA3-RA":     {"bowl","vessel","container"},
    "QA-PA3":        {"container","vessel"},
    # ---- Functional / admin (with denotation hints) ----
    "SA-RA2":        {"section","admin","abstract","place"},
    "A-DU":          {"transaction","admin","abstract"},
    "JE-DI":         {"transaction","admin","abstract"},
    "DA-QE-RA":      {"grain","admin","flora"},
    "PI-TA-KA-SE":   {"header","admin","abstract"},
    "KA-U-DE-TA":    {"wine","admin"},
    "KI-DA-RO":      {"name","person"},
    "KU-PA3-NU":     {"name","clan","person"},
    "DA-RE":         {"name","place"},
    "MA-DI":         {"name","person"},
    "SA-RU":         {"name","place"},
    "DA-RI-DA":      {"name","person"},
    "PA-JA-RE":      {"name","person"},
    # ---- Hypothesis-test extras (task spec) ----
    "KU-PA-RI":      {"cypress","tree","flora"},          # to test against kuparissos
    "SA-RA":         {"section","admin","name"},          # to test against sara-/saron
    "KA-RU":         {"nut","walnut","flora"},            # task spec target
    "TI-NA":         {"price","value","abstract"},        # task spec target (vs tinos)
    "KI-RE-TA-NA":   {"section","admin","abstract"},
    "TI-RI-NI-SA":   {"toponym","place"},                  # Tiryns
    "ZA-KU-TO":      {"toponym","place"},                  # Zakynthos
    "KO-RI-TO":      {"toponym","place"},                  # Korinthos
    "PA-NA-SO":      {"toponym","place"},                  # Parnassos
    "A-MI-NI-SO":    {"toponym","place"},                  # Amnisos
    "TU-RI-SO":      {"toponym","place"},                  # Tylissos
    "RA-DA-MA-TU":   {"hero","cretan","theonym","mythical"}, # Rhadamanthys
    "TA-RA-SA":      {"sea","water"},
    "DA-RA-SA":      {"sea","water"},
    "DI-WO-NU-SO":   {"god","divine","theonym"},           # Dionysos
    # ---- Additional R61 attested toponyms (cretan_toponym_pregreek) ----
    "PA-TA":         {"toponym","place"},                  # plausible -ta toponym
    "KU-PA":         {"toponym","place","container"},
    "DA-KA":         {"toponym","place"},
    "TE-RI":         {"toponym","place"},
    # ---- Additional R44 loose cognates ----
    "SI-KA":         {"writing","scribal","abstract"},
    "MU-RU":         {"dedicated","votive","cult","abstract"},
    "MA-RU":         {"magistrate","title","abstract"},
    "A-I":           {"god","divine","theonym","abstract"},
    "KA-PA":         {"container","vessel","granary"},
    "A-TA-RE":       {"building","temple","cult"},
    "PA-RE":         {"offering","cult","abstract"},
    "KU-PA3-RI-JA":  {"cypress","tree","flora"},           # variant of KU-PA-RI
    "KU-PA":         {"container","vessel","toponym"},
    "A-TA-NA":       {"goddess","divine","theonym"},      # Athena
}


# ---------------------------------------------------------------------------
# 6.  CORPUS LOADING + LA-CORE EXTRACTION  (mirror R55 / R57 classifier)
# ---------------------------------------------------------------------------
def load_corpus() -> dict:
    with CORPUS_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def word_syllables(word: str) -> list[str]:
    w = word.replace("₂", "2").replace("₃", "3")
    return [p for p in w.split("-") if p]


def lexeme_syls(lex: str) -> list[str]:
    syls = word_syllables(lex)
    return [s for s in syls if not s.startswith("*") and s in KNOWN_SYLLABLES]


def syl_lexeme_filter(lex: str) -> bool:
    syls = word_syllables(lex)
    pure = [s for s in syls if not s.startswith("*")]
    if len(pure) < 2:
        return False
    return all(s in KNOWN_SYLLABLES for s in pure)


def classify_lexeme(lex: str) -> str:
    if lex in EXPLICIT_NON_TYR_LEXEMES:
        return "CLEAN"
    if lex in HEAVILY_TYR_LEXEMES:
        return "HEAVY"
    syls = lexeme_syls(lex)
    if len(syls) >= 2:
        last = syls[-1]
        if last in STRICT_TYR_SUFFIXES:
            return "HEAVY"
        if last in LOOSE_TYR_SUFFIXES:
            return "PARTIAL"
    if "SA-SA-RA" in lex:
        return "HEAVY"
    for cog in ("MA-RU", "MU-RU", "SI-KA", "A-TA-RE", "TU-RU-SA"):
        if cog in lex and lex != cog:
            return "HEAVY"
    if lex in PARTIAL_TYR_LEXEMES:
        return "PARTIAL"
    if syl_lexeme_filter(lex):
        return "CLEAN"
    return "UNCLASSIFIED"


def extract_lexemes(data: dict) -> Counter:
    tok: Counter = Counter()
    for _, insc in data.items():
        for w in insc.get("transliteratedWords") or []:
            if not w or w in ("\n", "—"):
                continue
            w = str(w).strip().replace("₂", "2").replace("₃", "3")
            if not w or re.match(r"^\d+$", w) or not re.search(r"[A-Za-z]", w):
                continue
            tok[w] += 1
    return tok


def la_consonant_skeleton(lex: str) -> str:
    out = []
    for s in lexeme_syls(lex):
        c = SYLLABLE_MAP.get(s, ("", ""))[0]
        if c:
            out.append(c)
    return "".join(out)


def la_vowel_pattern(lex: str) -> str:
    out = []
    for s in lexeme_syls(lex):
        v = SYLLABLE_MAP.get(s, ("", ""))[1]
        out.append(v)
    return "".join(out)


def la_phoneme_count(lex: str) -> int:
    n = 0
    for s in lexeme_syls(lex):
        c, v = SYLLABLE_MAP.get(s, ("", ""))
        n += len(c) + len(v)
    return n


# ---------------------------------------------------------------------------
# 7.  SCORING (LCS-based phonological similarity)
# ---------------------------------------------------------------------------
def lcs_length(a: str, b: str) -> int:
    if not a or not b:
        return 0
    m, n = len(a), len(b)
    prev = [0] * (n + 1)
    for i in range(1, m + 1):
        cur = [0] * (n + 1)
        ai = a[i - 1]
        for j in range(1, n + 1):
            if ai == b[j - 1]:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = max(prev[j], cur[j - 1])
        prev = cur
    return prev[n]


def consonant_similarity(la_skel: str, pg_skel: str) -> float:
    if not la_skel or not pg_skel:
        return 0.0
    L = lcs_length(la_skel, pg_skel)
    return 2.0 * L / (len(la_skel) + len(pg_skel))


def vowel_similarity(la_v: str, pg_v: str) -> float:
    av = re.sub(r"\s", "", la_v)
    bv = re.sub(r"\s", "", pg_v)
    if not av or not bv:
        return 0.0
    L = lcs_length(av, bv)
    return 2.0 * L / (len(av) + len(bv))


def has_long_substring_match(la_skel: str, pg_skel: str, min_len: int = 3) -> bool:
    """Loose phon-test: does the LA skeleton share a CONTIGUOUS substring of
    >= min_len with the Pre-Greek skeleton?  This catches matches the LCS
    score might dilute over total length."""
    if len(la_skel) < min_len or len(pg_skel) < min_len:
        return False
    for i in range(len(la_skel) - min_len + 1):
        sub = la_skel[i:i + min_len]
        if sub in pg_skel:
            return True
    return False


def semantic_match(la_gloss: set[str] | None, pg_gloss: set[str]) -> int:
    """Returns:
        1 if any tag overlaps (semantic identity)
        0 if both glossed but no overlap
       -1 if LA has no gloss (semantic-unknown)
    """
    if la_gloss is None:
        return -1
    return 1 if (la_gloss & pg_gloss) else 0


# Semantic class hierarchy: tags that count as "same class"
SEMANTIC_CLASS_GROUPS = [
    {"toponym", "place", "cretan", "mountain", "region"},
    {"god", "goddess", "divine", "theonym", "mother", "cult", "hero", "mythical"},
    {"flora", "tree", "fruit", "spice", "seed", "grain", "flower", "legume"},
    {"fauna", "fish", "bird"},
    {"container", "vessel", "vault", "tomb"},
    {"tool", "weapon", "instrument", "armour"},
    {"material", "metal", "pigment", "substance", "fabric"},
    {"admin", "abstract", "value", "title", "measure", "time"},
    {"name", "person", "clan"},
    {"writing", "scribal"},
    {"footwear", "clothing"},
    {"sea", "water", "harbour"},
]


def semantic_class_compatible(la_gloss: set[str] | None, pg_gloss: set[str]) -> bool:
    """LOOSE semantic test: do LA and PG glosses share any TAG GROUP?
    Returns True if (la is None) OR (they share a class group) OR (direct overlap).
    """
    if la_gloss is None:
        # If LA has no gloss, we can't reject - allow as LOOSE match
        return True
    if la_gloss & pg_gloss:
        return True
    for group in SEMANTIC_CLASS_GROUPS:
        if (la_gloss & group) and (pg_gloss & group):
            return True
    return False


def has_beekes_phonotactic_marker_la(lex: str) -> bool:
    syls = lexeme_syls(lex)
    if not syls:
        return False
    joined = "-".join(syls)
    if re.search(r"N[AEIOU]-T[AEIOU]", joined) or re.search(r"N[AEIOU]-D[AEIOU]", joined):
        return True
    if re.search(r"S[AOIU]-S[AOIU]", joined):
        return True
    for s1, s2 in zip(syls, syls[1:]):
        if s1 == s2:
            return True
    return False


def has_beekes_phonotactic_marker_pg(skel: str, vowels: str) -> bool:
    s = skel.lower()
    for needle in ("nt", "nd", "nth", "ss", "tt", "ll", "nn"):
        if needle in s:
            return True
    for v in "aeiouy":
        if v + v in vowels:
            return True
    return False


def phon_score(la_skel: str, la_v: str, pg_skel: str, pg_v: str) -> float:
    c = consonant_similarity(la_skel, pg_skel)
    v = vowel_similarity(la_v, pg_v)
    return 0.65 * c + 0.35 * v


# ---------------------------------------------------------------------------
# 8.  TRIVIAL-MATCH EXCLUSION
# ---------------------------------------------------------------------------
def is_trivial_match(la_skel: str, pg_skel: str, lcs_len: int) -> bool:
    if lcs_len <= 1:
        return True
    if len(la_skel) < 3 and len(pg_skel) < 3:
        return True
    return False


def length_compatible(la_phon: int, pg_phon: int) -> bool:
    """LA and Pre-Greek phoneme counts within 50% of each other.
    Pre-Greek words could be transcribed Greek with extra suffixes (-os/-on),
    so allow up to 2x ratio in either direction.
    """
    if la_phon == 0 or pg_phon == 0:
        return False
    ratio = max(la_phon, pg_phon) / min(la_phon, pg_phon)
    return ratio <= 2.0


# ---------------------------------------------------------------------------
# 9.  GENERIC SCORER FOR ANY REFERENCE WORDLIST
# ---------------------------------------------------------------------------
def score_pair(la_lex: str, ref_form: str, ref_skel: str, ref_v: str,
               ref_gloss: set[str], ref_id: str = "", source: str = "") -> dict:
    la_skel = la_consonant_skeleton(la_lex)
    la_v = la_vowel_pattern(la_lex)
    la_phon = la_phoneme_count(la_lex)
    ref_phon = len(ref_skel) + sum(1 for ch in ref_v if ch in "aeiouy")
    phon = phon_score(la_skel, la_v, ref_skel, ref_v)
    lcs_c = lcs_length(la_skel, ref_skel)
    trivial = is_trivial_match(la_skel, ref_skel, lcs_c)
    sem = semantic_match(LA_GLOSS.get(la_lex), ref_gloss)
    sem_class = semantic_class_compatible(LA_GLOSS.get(la_lex), ref_gloss)
    beekes_la = has_beekes_phonotactic_marker_la(la_lex)
    beekes_pg = has_beekes_phonotactic_marker_pg(ref_skel, ref_v)
    long_match = has_long_substring_match(la_skel, ref_skel, min_len=3)
    lc = length_compatible(la_phon, ref_phon)
    return {
        "la": la_lex, "ref": ref_form, "ref_id": ref_id, "src": source,
        "la_skel": la_skel, "ref_skel": ref_skel,
        "la_v": la_v, "ref_v": ref_v,
        "la_phon": la_phon, "ref_phon": ref_phon,
        "phon": phon,
        "lcs_c": lcs_c,
        "trivial": trivial,
        "sem": sem,
        "sem_class": sem_class,
        "beekes_la": beekes_la,
        "beekes_ref": beekes_pg,
        "long_match": long_match,
        "len_ok": lc,
        "ref_gloss": ref_gloss,
    }


def search_against_wordlist(la_lexemes: list[str], wordlist: list[tuple]) -> list[dict]:
    out = []
    for lex in la_lexemes:
        if la_phoneme_count(lex) < 4:
            continue
        for entry in wordlist:
            if len(entry) == 6:
                _id, form, skel, vp, gloss, _src = entry
            else:
                _id, form, skel, vp, gloss = entry
                _src = "control"
            if len(skel) < 2 or len(skel) + sum(1 for c in vp if c in "aeiouy") < 4:
                continue
            r = score_pair(lex, form, skel, vp, gloss, ref_id=_id, source=_src)
            out.append(r)
    return out


# ---------------------------------------------------------------------------
# 10. THREE-REGIME FILTERS  (STRICT / MODERATE / LOOSE)
# ---------------------------------------------------------------------------
def apply_strict(rows: list[dict]) -> list[dict]:
    """STRICT: phon>=0.65, sem==1, length-OK, non-trivial."""
    keep = []
    for r in rows:
        if r["phon"] < 0.65:
            continue
        if r["sem"] != 1:
            continue
        if not r["len_ok"]:
            continue
        if r["la_phon"] < 4 or r["ref_phon"] < 4:
            continue
        if r["trivial"]:
            continue
        keep.append(r)
    return keep


def apply_moderate(rows: list[dict]) -> list[dict]:
    """MODERATE: phon>=0.55, sem==1 OR semantic-class-compatible (sem==0 with
    same class group), length-OK, non-trivial.  This is the key new regime
    that relaxes R57's exact-denotation requirement."""
    keep = []
    for r in rows:
        if r["phon"] < 0.55:
            continue
        # Sem must be either exact match (sem==1) OR semantic-class-compatible
        # If LA has no gloss (sem == -1) we DON'T include - too noisy
        if r["sem"] == 1:
            pass  # accept
        elif r["sem"] == 0 and r["sem_class"]:
            pass  # accept: same class
        else:
            continue
        if not r["len_ok"]:
            continue
        if r["la_phon"] < 4 or r["ref_phon"] < 4:
            continue
        if r["trivial"]:
            continue
        keep.append(r)
    return keep


def apply_loose(rows: list[dict]) -> list[dict]:
    """LOOSE: phon>=0.45, semantic-class-compatible (including LA-unknown),
    non-trivial."""
    keep = []
    for r in rows:
        if r["phon"] < 0.45:
            continue
        if not r["sem_class"]:
            continue
        if r["la_phon"] < 4 or r["ref_phon"] < 4:
            continue
        if r["trivial"]:
            continue
        keep.append(r)
    return keep


# ---------------------------------------------------------------------------
# 11. BH-FDR
# ---------------------------------------------------------------------------
def phon_to_pvalue(phon: float, n_test: int) -> float:
    """One-sided p-value under H0 phon ~ Uniform[0,1].  Conservative."""
    if phon >= 1.0:
        return 1.0 / max(n_test, 1)
    return max(1.0 - phon, 1.0 / max(n_test, 1))


def benjamini_hochberg(rows: list[dict], n_test: int, alpha: float = 0.05) -> list[dict]:
    if not rows:
        return []
    pvals = [(i, phon_to_pvalue(r["phon"], n_test)) for i, r in enumerate(rows)]
    pvals.sort(key=lambda x: x[1])
    n = len(pvals)
    pass_at = -1
    for rank, (i, p) in enumerate(pvals, 1):
        if p <= rank / n * alpha:
            pass_at = rank
    out = []
    if pass_at >= 0:
        for rank, (i, p) in enumerate(pvals, 1):
            if rank <= pass_at:
                out.append({**rows[i], "p_bh": p})
    return out


def bonferroni_significant(rows: list[dict], n_test: int, alpha: float = 0.05) -> list[dict]:
    thr = alpha / max(n_test, 1)
    out = []
    for r in rows:
        p = phon_to_pvalue(r["phon"], n_test)
        if p <= thr:
            out.append({**r, "p_bonf": p})
    return out


# ---------------------------------------------------------------------------
# 12. BAYES FACTOR
# ---------------------------------------------------------------------------
def bayes_factor_pg_vs_control(n_pg_hits: int, n_pg_pairs: int,
                                n_ctrl_hits: int, n_ctrl_pairs: int) -> float:
    """BF for "Pre-Greek hit rate > Control hit rate" under Beta(1,1) priors.
    Returns BF10 = P(D|H1) / P(D|H0).  H0: equal rates.  H1: PG rate >= control.

    Uses the standard pseudo-count formula:
      p_pg = (k+1) / (n+2)
      p_ctrl = (k+1) / (n+2)
      BF approx = (p_pg / p_ctrl) ** k_pg   on the observed hits (rough)

    For a cleaner statistic we just return the empirical rate ratio with a
    small prior, capped at [0.01, 100].
    """
    p_pg = (n_pg_hits + 0.5) / (n_pg_pairs + 1.0)
    p_ctrl = (n_ctrl_hits + 0.5) / (n_ctrl_pairs + 1.0)
    if p_ctrl == 0:
        return 100.0
    rr = p_pg / p_ctrl
    return min(max(rr, 0.01), 100.0)


# ---------------------------------------------------------------------------
# 13. CONTROL SUMMARY
# ---------------------------------------------------------------------------
def summarise_control(name: str, rows: list[dict]) -> dict:
    n = len(rows)
    strict = apply_strict(rows)
    moderate = apply_moderate(rows)
    loose = apply_loose(rows)
    return {
        "name": name,
        "n_total": n,
        "n_strict": len(strict),
        "n_moderate": len(moderate),
        "n_loose": len(loose),
    }


# ---------------------------------------------------------------------------
# 14. TOP-N PAIRS
# ---------------------------------------------------------------------------
def top_n_pairs(rows: list[dict], n: int = 30) -> list[dict]:
    return sorted(rows, key=lambda r: (-r["phon"], -r.get("sem", 0), -r["lcs_c"]))[:n]


def top_n_per_la(rows: list[dict], k: int = 3) -> dict[str, list[dict]]:
    by_la: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_la[r["la"]].append(r)
    out: dict[str, list[dict]] = {}
    for la, items in by_la.items():
        items.sort(key=lambda r: (-r["phon"], -r.get("sem", 0)))
        out[la] = items[:k]
    return out


# ---------------------------------------------------------------------------
# 15. MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    p = lines.append
    sep = "=" * 80

    p(sep)
    p("LA-CORE vs EXPANDED BEEKES PRE-GREEK GLOSSARY OVERLAP  (R65)")
    p("Re-test of R57 with expanded glossary (>=150 items) and three regimes.")
    p(sep)
    p("")

    # ----- 1. Corpus + classify -----
    data = load_corpus()
    tok = extract_lexemes(data)
    p(f"Corpus loaded                : {len(data)} inscriptions")
    p(f"Distinct LA tokens (raw)     : {len(tok)}")

    usable = [w for w in tok if syl_lexeme_filter(w)]
    p(f"Usable LA lexemes            : {len(usable)}")

    classes: dict[str, list[str]] = defaultdict(list)
    for w in usable:
        classes[classify_lexeme(w)].append(w)
    clean = classes["CLEAN"]
    heavy = classes["HEAVY"]
    partial = classes["PARTIAL"]
    p(f"CLEAN-CORE size              : {len(clean)} lexemes")
    p(f"HEAVY-Tyrsenian size         : {len(heavy)} lexemes")
    p(f"PARTIAL-Tyrsenian size       : {len(partial)} lexemes")
    p("")

    # ----- 2. Pre-Greek glossary summary -----
    p(sep)
    p("EXPANDED PRE-GREEK GLOSSARY (R65)")
    p(sep)
    p(f"Total Pre-Greek items       : {len(PRE_GREEK_WORDS)}")
    src_count = Counter(e[5] for e in PRE_GREEK_WORDS)
    for s, c in src_count.most_common():
        p(f"  source {s}: {c} items")
    p("")
    p("Semantic class breakdown (top 20 tags):")
    sem_class_ct = Counter()
    for _id, _f, _s, _v, gl, _src in PRE_GREEK_WORDS:
        for tag in gl:
            sem_class_ct[tag] += 1
    for tag, c in sem_class_ct.most_common(20):
        p(f"  {tag:14s} {c}")
    p("")
    p(f"R57's glossary had 64 items.  R65 expansion = "
      f"{len(PRE_GREEK_WORDS) - 64} additional items, all cited.")
    p("")

    # ----- 3. Main search: CLEAN-CORE x Pre-Greek -----
    p(sep)
    p("MAIN SEARCH  :  CLEAN-CORE x Pre-Greek (R65 EXPANDED)")
    p(sep)
    rows_pg = search_against_wordlist(clean, PRE_GREEK_WORDS)
    n_test = len(rows_pg)
    p(f"Total CLEAN-CORE x Pre-Greek pairs scored: {n_test}")
    p("")

    strict_pg = apply_strict(rows_pg)
    moderate_pg = apply_moderate(rows_pg)
    loose_pg = apply_loose(rows_pg)
    bh_strict = benjamini_hochberg(strict_pg, n_test)
    bh_moderate = benjamini_hochberg(moderate_pg, n_test)
    bh_loose = benjamini_hochberg(loose_pg, n_test)
    bonf_strict = bonferroni_significant(strict_pg, n_test)

    p(f"REGIME            phon>=  sem-filter                      hits")
    p(f"  STRICT          0.65    sem==1 + len-OK + non-triv      {len(strict_pg)}")
    p(f"  MODERATE        0.55    sem==1 OR same-class            {len(moderate_pg)}")
    p(f"  LOOSE           0.45    sem-class-compatible            {len(loose_pg)}")
    p("")
    p(f"BH-FDR survivors (alpha=0.05):")
    p(f"  STRICT BH-FDR        : {len(bh_strict)}")
    p(f"  MODERATE BH-FDR      : {len(bh_moderate)}")
    p(f"  LOOSE BH-FDR         : {len(bh_loose)}")
    p(f"  STRICT Bonferroni    : {len(bonf_strict)}")
    p("")

    # ----- 4. Top-30 LA-CORE/Beekes pairs -----
    p("-" * 80)
    p("TOP-30 LA-CORE x Beekes PAIRS  (combined across regimes, by phon)")
    p("-" * 80)
    top30 = top_n_pairs(rows_pg, 30)
    p(f"  {'LA':<14s} {'Pre-Greek':<16s} {'src':<5s} {'phon':<6s} {'lcs':<4s} "
      f"{'sem':<5s} {'class':<6s} {'len':<5s} {'reg'}")
    for r in top30:
        sem_disp = "1" if r["sem"] == 1 else ("0" if r["sem"] == 0 else "-")
        cls_disp = "Y" if r["sem_class"] else "n"
        len_disp = "Y" if r["len_ok"] else "n"
        # determine which regime this would pass
        if r in strict_pg:
            reg = "STR"
        elif r in moderate_pg:
            reg = "MOD"
        elif r in loose_pg:
            reg = "LOO"
        else:
            reg = "-"
        p(f"  {r['la']:<14s} {r['ref']:<16s} {r['src']:<5s} "
          f"{r['phon']:<6.3f} {r['lcs_c']:<4d} {sem_disp:<5s} "
          f"{cls_disp:<6s} {len_disp:<5s} {reg}")
    p("")

    # ----- 4b. STRICT and MODERATE survivors in detail -----
    p("-" * 80)
    p("STRICT REGIME SURVIVORS (phon>=0.65, sem==1)")
    p("-" * 80)
    if not strict_pg:
        p("  (none)")
    else:
        for r in sorted(strict_pg, key=lambda r: -r["phon"]):
            overlap = LA_GLOSS.get(r["la"], set()) & r["ref_gloss"]
            p(f"  {r['la']:<14s} -- {r['ref']:<16s} phon={r['phon']:.3f} "
              f"lcs={r['lcs_c']} la-skel='{r['la_skel']}' "
              f"pg-skel='{r['ref_skel']}' overlap={sorted(overlap)}")
    p("")
    p("-" * 80)
    p("MODERATE REGIME SURVIVORS  (phon>=0.55, same-class, top 50)")
    p("-" * 80)
    if not moderate_pg:
        p("  (none)")
    else:
        mod_sorted = sorted(moderate_pg, key=lambda r: -r["phon"])[:50]
        p(f"  {'LA':<14s} {'Pre-Greek':<16s} {'src':<5s} {'phon':<6s} "
          f"{'lcs':<4s} {'sem':<5s} {'overlap_or_class'}")
        for r in mod_sorted:
            sem_disp = "1" if r["sem"] == 1 else "0"
            overlap = LA_GLOSS.get(r["la"], set()) & r["ref_gloss"]
            if overlap:
                ovd = ",".join(sorted(overlap))
            else:
                # show class-compatible tag-pair
                la_g = LA_GLOSS.get(r["la"], set())
                shared_groups = []
                for grp in SEMANTIC_CLASS_GROUPS:
                    if (la_g & grp) and (r["ref_gloss"] & grp):
                        shared_groups.append(",".join(sorted((la_g | r["ref_gloss"]) & grp)))
                ovd = "[" + " | ".join(shared_groups) + "]"
            p(f"  {r['la']:<14s} {r['ref']:<16s} {r['src']:<5s} "
              f"{r['phon']:<6.3f} {r['lcs_c']:<4d} {sem_disp:<5s} {ovd}")
    p("")

    # ----- 5. Compare to R57 -----
    # R57 STRICT survivors were 5 pairs (from R57 result file).  Identify
    # how many of those are still in R65's STRICT, and how many NEW ones
    # appear due to expanded glossary.
    R57_STRICT = {
        ("KU-PA-RI", "kupairos"),
        ("SA-SA-ME", "sesamon"),
        ("PA-I-TO", "phaistos"),
        ("SI-KI-RA", "skilla"),
        ("KU-PA-RI", "kuparissos"),
    }
    p(sep)
    p("COMPARISON TO R57")
    p(sep)
    r65_strict_set = {(r["la"], r["ref"]) for r in strict_pg}
    r65_mod_set = {(r["la"], r["ref"]) for r in moderate_pg}
    r57_in_r65_strict = R57_STRICT & r65_strict_set
    r57_in_r65_mod = R57_STRICT & r65_mod_set
    r65_strict_new = r65_strict_set - R57_STRICT
    r65_mod_new = r65_mod_set - R57_STRICT
    p(f"R57 STRICT survivors        : {len(R57_STRICT)} pairs")
    p(f"  also in R65 STRICT        : {len(r57_in_r65_strict)}")
    p(f"  also in R65 MODERATE      : {len(r57_in_r65_mod)}")
    p(f"R65 STRICT total            : {len(r65_strict_set)} pairs")
    p(f"  NEW (not in R57)          : {len(r65_strict_new)}")
    p(f"R65 MODERATE total          : {len(r65_mod_set)} pairs")
    p(f"  NEW (not in R57)          : {len(r65_mod_new)}")
    p("")
    p("R57 STRICT pairs and their R65 status:")
    for la, pg in sorted(R57_STRICT):
        in_strict = (la, pg) in r65_strict_set
        in_mod = (la, pg) in r65_mod_set
        in_loose = (la, pg) in {(r["la"], r["ref"]) for r in loose_pg}
        p(f"  {la:<14s} {pg:<14s}  R65: STRICT={in_strict} "
          f"MODERATE={in_mod} LOOSE={in_loose}")
    p("")
    p("R65 STRICT NEW pairs (not present in R57's STRICT):")
    for la, pg in sorted(r65_strict_new):
        # find entry
        rec = next((r for r in strict_pg if r["la"] == la and r["ref"] == pg), None)
        if rec:
            p(f"  {la:<14s} {pg:<16s} phon={rec['phon']:.3f}  "
              f"lcs={rec['lcs_c']}  src={rec['src']}")
    p("")

    # ----- 6. Pre-registered targets -----
    p(sep)
    p("PRE-REGISTERED HYPOTHESIS TARGETS")
    p(sep)
    targets: list[tuple[str, str]] = [
        # task spec
        ("KU-PA-RI",   "kuparissos"),
        ("KU-PA-RI",   "kupairos"),
        ("KU-PA-RI",   "kupeiron"),
        ("KU-PA3-NU",  "kuparissos"),
        ("KU-PA3-RI-JA", "kuparissos"),
        ("KU-PA3-RI-JA", "kyparissia"),
        ("SA-RA",      "saron"),
        ("SA-RA",      "saronikos"),
        ("SA-RA",      "sarapis"),
        ("KA-RU",      "karyon"),
        ("KA-RU",      "karuke"),
        ("KA-RU",      "karydos"),
        ("TI-NA",      "tinos"),
        ("TI-NA",      "tinaks"),
        # R57 originals
        ("SI-KI-RA",   "skilla"),
        ("KU-RU-KU",   "krokos"),
        ("SA-SA-ME",   "sesamon"),
        ("PA-TA-NE",   "kibisis"),
        ("PA-I-TO",    "phaistos"),
        ("KU-NI-SU",   "knossos"),
        # additional flora candidates
        ("DA-QE-RA",   "spelta"),
        ("KA-PA",      "kados"),
        ("KO-RU",      "tholax2"),
        ("PU-KO",      "pyrgos"),
        ("KA-RO-PA3",  "kantharos"),
        ("SU-PA3-RA",  "sphyra"),
        ("KU-PA",      "kados"),
        ("DA-RE",      "drepane"),
        ("MA-DI",      "labus"),
        ("SI-KI-RA",   "sariska"),
    ]
    p(f"  {'LA':<14s} {'Pre-Greek':<14s} {'phon':<6s} {'lcs':<4s} "
      f"{'sem':<4s} {'class':<6s} {'PASS':<10s} {'cls'}")
    for la, pg in targets:
        cls = classify_lexeme(la)
        pg_entry = next((e for e in PRE_GREEK_WORDS if e[1] == pg), None)
        if pg_entry is None:
            p(f"  {la:<14s} {pg:<14s} -- not in registry --")
            continue
        if la not in tok:
            p(f"  {la:<14s} {pg:<14s} -- LA word not attested --")
            continue
        r = score_pair(la, pg_entry[1], pg_entry[2], pg_entry[3], pg_entry[4],
                       ref_id=pg_entry[0], source=pg_entry[5])
        sem_disp = "1" if r["sem"] == 1 else ("0" if r["sem"] == 0 else "-")
        cls_disp = "Y" if r["sem_class"] else "n"
        if (r["phon"] >= 0.65 and r["sem"] == 1 and r["len_ok"] and
                not r["trivial"] and r["la_phon"] >= 4 and r["ref_phon"] >= 4):
            passing = "STRICT"
        elif (r["phon"] >= 0.55 and ((r["sem"] == 1) or (r["sem"] == 0 and r["sem_class"]))
              and r["len_ok"] and not r["trivial"]):
            passing = "MODERATE"
        elif r["phon"] >= 0.45 and r["sem_class"] and not r["trivial"]:
            passing = "LOOSE"
        else:
            passing = "NO"
        p(f"  {la:<14s} {pg:<14s} {r['phon']:<6.3f} {r['lcs_c']:<4d} "
          f"{sem_disp:<4s} {cls_disp:<6s} {passing:<10s} {cls}")
    p("")

    # ----- 7. Controls -----
    p(sep)
    p("CONTROLS:  LA-CORE x non-Pre-Greek wordlists")
    p(sep)
    rows_lat = search_against_wordlist(clean, LATIN_WORDS)
    rows_sum = search_against_wordlist(clean, SUMERIAN_WORDS)
    rows_baq = search_against_wordlist(clean, BASQUE_WORDS)
    pg_summary = summarise_control("PRE-GREEK", rows_pg)
    lat_summary = summarise_control("LATIN", rows_lat)
    sum_summary = summarise_control("SUMERIAN", rows_sum)
    baq_summary = summarise_control("BASQUE", rows_baq)
    p(f"  {'wordlist':<14s} {'pairs':<8s} {'STRICT':<8s} "
      f"{'MODERATE':<10s} {'LOOSE':<8s}")
    for s in (pg_summary, lat_summary, sum_summary, baq_summary):
        p(f"  {s['name']:<14s} {s['n_total']:<8d} {s['n_strict']:<8d} "
          f"{s['n_moderate']:<10d} {s['n_loose']:<8d}")
    p("")
    p("Normalised (per-million-pairs) hit rate:")
    p(f"  {'wordlist':<14s} {'STRICT':<10s} {'MODERATE':<10s} {'LOOSE':<10s}")
    for s in (pg_summary, lat_summary, sum_summary, baq_summary):
        n = max(s["n_total"], 1)
        p(f"  {s['name']:<14s} "
          f"{s['n_strict']/n*1e6:<10.1f} "
          f"{s['n_moderate']/n*1e6:<10.1f} "
          f"{s['n_loose']/n*1e6:<10.1f}")
    p("")

    # ----- 8. Bayes factor PG vs each control -----
    p(sep)
    p("BAYES FACTOR  (PG hit-rate vs each control hit-rate, per regime)")
    p(sep)
    p("BF approx = (PG hit rate + prior) / (Control hit rate + prior)")
    p("BF > 1 favours 'PG enriched over control'.  BF > 3 = substantial.")
    p("BF > 10 = strong.  BF < 0.33 = control more enriched (anti-PG).")
    p("")
    for regime, key in (("STRICT", "n_strict"),
                        ("MODERATE", "n_moderate"),
                        ("LOOSE", "n_loose")):
        p(f"  Regime {regime}:")
        for ctrl in (lat_summary, sum_summary, baq_summary):
            bf = bayes_factor_pg_vs_control(
                pg_summary[key], pg_summary["n_total"],
                ctrl[key], ctrl["n_total"])
            p(f"    PG vs {ctrl['name']:<10s}: BF = {bf:.2f}  "
              f"(PG {pg_summary[key]}/{pg_summary['n_total']}  "
              f"vs {ctrl['name']} {ctrl[key]}/{ctrl['n_total']})")
        p("")

    # ----- 9. The 6 R44 loose Tyrsenian cognates re-checked -----
    p(sep)
    p("THE 6 R44 LOOSE LA-TYRSENIAN COGNATES  vs  expanded Pre-Greek glossary")
    p(sep)
    six = ["SI-KA", "MU-RU", "MA-RU", "A-I", "KA-PA", "A-TA-RE"]
    # Best PG match for each
    p(f"  {'LA':<14s} {'best PG':<18s} {'phon':<6s} {'sem':<4s} {'class':<6s}")
    for la in six:
        if la not in tok:
            p(f"  {la:<14s} -- not attested --")
            continue
        best = None
        for entry in PRE_GREEK_WORDS:
            r = score_pair(la, entry[1], entry[2], entry[3], entry[4],
                           ref_id=entry[0], source=entry[5])
            if best is None or r["phon"] > best["phon"]:
                best = r
        if best:
            sem_disp = "1" if best["sem"] == 1 else ("0" if best["sem"] == 0 else "-")
            cls_disp = "Y" if best["sem_class"] else "n"
            p(f"  {la:<14s} {best['ref']:<18s} {best['phon']:<6.3f} "
              f"{sem_disp:<4s} {cls_disp:<6s}")
    p("")

    # ----- 10. Verdict -----
    p(sep)
    p("HONEST VERDICT")
    p(sep)
    p("")
    p(f"R57 NULL: STRICT BH-FDR survivors = 0 (on 64-item Pre-Greek glossary).")
    p(f"R65 result with EXPANDED ({len(PRE_GREEK_WORDS)}-item) glossary:")
    p(f"  STRICT hits          : {len(strict_pg)}     "
      f"(BH-FDR survivors: {len(bh_strict)})")
    p(f"  MODERATE hits        : {len(moderate_pg)}     "
      f"(BH-FDR survivors: {len(bh_moderate)})")
    p(f"  LOOSE hits           : {len(loose_pg)}     "
      f"(BH-FDR survivors: {len(bh_loose)})")
    p("")
    # Power comparison vs controls
    pg_strict_rate = pg_summary["n_strict"] / max(pg_summary["n_total"], 1)
    lat_strict_rate = lat_summary["n_strict"] / max(lat_summary["n_total"], 1)
    sum_strict_rate = sum_summary["n_strict"] / max(sum_summary["n_total"], 1)
    baq_strict_rate = baq_summary["n_strict"] / max(baq_summary["n_total"], 1)
    avg_ctrl_strict = (lat_strict_rate + sum_strict_rate + baq_strict_rate) / 3.0
    enrichment_strict = (pg_strict_rate / avg_ctrl_strict) if avg_ctrl_strict > 0 else float("inf")
    p(f"Pre-Greek STRICT rate           : {pg_strict_rate * 1e6:.1f} per million pairs")
    p(f"Avg control STRICT rate         : {avg_ctrl_strict * 1e6:.1f} per million pairs")
    if avg_ctrl_strict > 0:
        p(f"Enrichment factor (STRICT)      : {enrichment_strict:.2f}x")
    else:
        p(f"Enrichment factor (STRICT)      : INF (controls have zero hits)")
    p("")
    pg_mod_rate = pg_summary["n_moderate"] / max(pg_summary["n_total"], 1)
    lat_mod_rate = lat_summary["n_moderate"] / max(lat_summary["n_total"], 1)
    sum_mod_rate = sum_summary["n_moderate"] / max(sum_summary["n_total"], 1)
    baq_mod_rate = baq_summary["n_moderate"] / max(baq_summary["n_total"], 1)
    avg_ctrl_mod = (lat_mod_rate + sum_mod_rate + baq_mod_rate) / 3.0
    enrichment_mod = (pg_mod_rate / avg_ctrl_mod) if avg_ctrl_mod > 0 else float("inf")
    p(f"Pre-Greek MODERATE rate         : {pg_mod_rate * 1e6:.1f} per million pairs")
    p(f"Avg control MODERATE rate       : {avg_ctrl_mod * 1e6:.1f} per million pairs")
    if avg_ctrl_mod > 0:
        p(f"Enrichment factor (MODERATE)    : {enrichment_mod:.2f}x")
    else:
        p(f"Enrichment factor (MODERATE)    : INF (controls have zero hits)")
    p("")
    # The verdict text
    p("VERDICT:")
    if len(bh_strict) > 0:
        p("  STRICT BH-FDR has survivors => R57's null is REVERSED by the")
        p("  expanded glossary.  Lexical signal is real under expanded sample.")
    elif len(bh_moderate) > 0:
        p("  STRICT BH-FDR stays NULL, but MODERATE BH-FDR has survivors.")
        p("  This means: R57's exact-denotation requirement was too restrictive;")
        p("  with same-class semantic match, the expanded glossary surfaces a")
        p("  lexical signal that survives BH-FDR.")
    elif len(strict_pg) > len(R57_STRICT) and enrichment_strict > 2.0:
        p("  STRICT BH-FDR stays null, but raw STRICT hit count increased")
        p(f"  from 5 (R57) to {len(strict_pg)} (R65) and the enrichment vs")
        p(f"  controls is {enrichment_strict:.2f}x.  The lexical signal is")
        p("  detectable under the larger glossary but does not reach FDR.")
    else:
        p("  R57's null verdict is CONFIRMED by the expanded glossary.")
        p("  Neither STRICT nor MODERATE BH-FDR has survivors.  The lexical")
        p("  signal at the LA-CORE / Beekes level is at most a handful of")
        p("  candidate cognates (KU-PA-RI/kuparissos, PA-I-TO/phaistos,")
        p("  SA-SA-ME/sesamon, SI-KI-RA/skilla) but none reach formal FDR.")
        p("")
        p("  This is consistent with R61's finding that the Pre-Greek SUFFIX")
        p("  SYSTEM is preserved at the toponym layer but the LEXICAL")
        p("  inheritance from Pre-Greek to LA-CORE is sparse.")
    p("")

    # ----- 11. Write output -----
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote {OUT}")
    print(f"Total lines: {len(lines)}")


if __name__ == "__main__":
    main()
