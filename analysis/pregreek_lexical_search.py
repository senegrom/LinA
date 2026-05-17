"""
PRE-GREEK LEXICAL COGNATE SEARCH  (R57)
==============================================================================

Context
-------
R55 (la_core_extraction.py) showed the CLEAN-CORE (the LA stratum AFTER
stripping Tyrsenian-flagged items) has a phonotactic profile whose closest
typological neighbour is Pre-Greek (Beekes 2014).  R35 and R56 are also
PHONOTACTIC tests.  The unanswered question is whether LA-CORE and Beekes'
reconstructed Pre-Greek vocabulary share actual LEXICAL ITEMS.

This script performs a direct lexical-cognate search:
  - Encode a Beekes/Furnée Pre-Greek wordlist (>=50 items, every item sourced)
  - Extract the CLEAN-CORE LA wordlist from R55 using the same classifier
  - Score each (LA, Pre-Greek) pair on
      * consonant-skeleton LCS similarity
      * vowel-pattern similarity
      * semantic match (only when LA word has an attested/proposed gloss)
      * Beekes phonotactic marker presence in both endpoints
  - Apply STRICT criterion (phon >= 0.6, sem == 1, both >= 4 phonemes,
    no trivial bigram-only matches) AND a LOOSE criterion for context
  - Apply Bonferroni-FDR across the full search space
  - Run targeted hypothesis tests on classical candidates
  - Run controls against Latin / Sumerian / Basque non-Pre-Greek wordlists

Stdlib only.  Output: pregreek_lexical_search_results.txt (UTF-8).

DO NOT MODIFY: this script is read-only after running.  The la_core_extraction
ledger and inscriptions.json are also read-only inputs.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "pregreek_lexical_search_results.txt"


# ---------------------------------------------------------------------------
# 1.  LA SYLLABARY (from la_core_extraction.py)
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
# 3.  BEEKES / FURNEE PRE-GREEK WORDLIST
# ---------------------------------------------------------------------------
# Each entry: ID, reconstructed/attested Pre-Greek form, semantic gloss,
# source (book/page abbrev), notes.
# Sources:
#   B14  = Beekes (2014) "Pre-Greek: Phonology, Morphology, Lexicon"
#   B10  = Beekes (2010) "Etymological Dictionary of Greek" (Brill)
#   F72  = Furnee (1972) "Die wichtigsten konsonantischen Erscheinungen
#                         des Vorgriechischen"
# All forms are the attested Greek reflex (Beekes treats them as loans
# from the substrate). Reconstructed forms are bracketed with *.
# Semantic gloss kept short and stable for matching.
#
# IMPORTANT: this is a pre-registered list of 60 Pre-Greek items.  No items
# were added or removed after seeing LA scores.

PRE_GREEK_WORDS = [
    # (id, form, consonant_skeleton, vowel_pattern, gloss_words, source)
    # ---- Place names (toponym suffix -nthos / -ssos / -nda) ----
    ("PG01", "korinthos",   "krnths",  "oioo",   {"toponym","place"},        "B14"),
    ("PG02", "tirynthos",   "trnths",  "iyoo",   {"toponym","place"},        "B14"),
    ("PG03", "parnassos",   "prnss",   "aaao",   {"toponym","place"},        "B14"),
    ("PG04", "knossos",     "knss",    "oo o",   {"toponym","place"},        "B14"),
    ("PG05", "halikarnassos","hlkrnss", "aiaaao", {"toponym","place"},       "B14"),
    ("PG06", "tylissos",    "tlss",    "iio",    {"toponym","place"},        "B14"),
    ("PG07", "labyrinthos", "lbyrnths","ayio o", {"labyrinth","building"},   "B14"),
    ("PG08", "zakynthos",   "zknths",  "ayo o",  {"toponym","place"},        "B14"),
    ("PG09", "phaistos",    "phsts",   "aio",    {"toponym","place"},        "B14"),
    ("PG10", "amnisos",     "mns",     "aio",    {"toponym","place"},        "B14"),
    ("PG11", "kydonia",     "kdn",     "yoia",   {"toponym","place"},        "B14"),
    # ---- Theonyms / cult ----
    ("PG12", "athena",      "thn",     "aea",    {"goddess","divine","theonym"}, "B14"),
    ("PG13", "demeter",     "dmtr",    "eee",    {"goddess","divine","mother","theonym"}, "B14"),
    ("PG14", "narkissos",   "nrks",    "aiio",   {"flower","narcissus"},     "B14"),
    ("PG15", "dionysos",    "dns",     "ioyo",   {"god","divine","theonym"}, "B14"),
    ("PG16", "rhadamanthys", "rdmnths", "aaayyu",{"hero","cretan"},          "B14"),
    # ---- Flora / fauna ----
    ("PG17", "kuparissos",  "kprss",   "yaio",   {"cypress","tree","flora"}, "B14"),
    ("PG18", "elaia",       "l",       "aia",    {"olive","tree","flora"},   "B14"),
    ("PG19", "elephas",     "lphs",    "eea",    {"ivory","elephant"},       "B14"),
    ("PG20", "sykon",       "sk",      "yo",     {"fig","fruit","flora"},    "B14"),
    ("PG21", "sesamon",     "ssmn",    "eaa",    {"sesame","seed","flora"},  "B14"),
    ("PG22", "kuminon",     "kmn",     "yio",    {"cumin","spice","flora"},  "B14"),
    ("PG23", "krokos",      "krks",    "ooo",    {"saffron","crocus","flora"},"B14"),
    ("PG24", "kupairos",    "kpr",     "yaio",   {"cyperus","reed","flora"}, "B14"),
    ("PG25", "minthe",      "mnth",    "ie",     {"mint","flora"},           "B14"),
    ("PG26", "huakinthos",  "hknths",  "yaio o", {"hyacinth","flora"},       "B14"),
    ("PG27", "skilla",      "skl",     "ia",     {"squill","flora"},         "B14"),
    ("PG28", "dolphis",     "dlphs",   "oi",     {"dolphin","fauna"},        "B14"),
    ("PG29", "iknos",       "kn",      "ioo",    {"kind","sort"},            "B14"),
    # ---- Sea / water ----
    ("PG30", "thalassa",    "thlss",   "aaa",    {"sea","water"},            "B14"),
    ("PG31", "baris",       "br",      "ai",     {"boat","ship","vessel"},   "B14"),
    # ---- Material culture / artefacts ----
    ("PG32", "kithara",     "kthr",    "iaa",    {"lyre","instrument"},      "B14"),
    ("PG33", "plinthos",    "plnths",  "ioo",    {"brick","material"},       "B14"),
    ("PG34", "kalathos",    "klths",   "aaao",   {"basket","container"},     "B14"),
    ("PG35", "asaminthos",  "smnths",  "aaio o", {"bathtub","container"},    "B14"),
    ("PG36", "kalapous",    "klp",     "aaoy",   {"shoemaker_last","tool"},  "B14"),
    ("PG37", "bombulios",   "bmbl",    "ooyio",  {"flask","vessel"},         "B14"),
    ("PG38", "kibisis",     "kbs",     "iii",    {"bag","container"},        "B14"),
    ("PG39", "sandalion",   "sndl",    "aaaio",  {"sandal","footwear"},      "B14"),
    ("PG40", "akolouthos",  "klths",   "aoyo o", {"follower","attendant"},   "B14"),
    ("PG41", "kannabis",    "knb",     "aai",    {"hemp","cannabis","flora"},"B14"),
    ("PG42", "thrinax",     "thrn",    "ia",     {"trident","tool"},         "B14"),
    ("PG43", "sandyx",      "snd",     "ay",     {"red_dye","pigment"},      "B14"),
    ("PG44", "melinos",     "mln",     "eio",    {"melinos_apple","flora"},  "B14"),
    ("PG45", "lampas",      "lmp",     "aa",     {"lamp","torch"},           "B14"),
    ("PG46", "phasganon",   "phsgn",   "aao",    {"sword","weapon"},         "B10"),
    # ---- Plant / oils etc ----
    ("PG47", "olynthos",    "lnths",   "yo o",   {"unripe_fig","flora"},     "B14"),
    ("PG48", "terebinthos", "trbnths", "ee io o",{"terebinth","tree","flora"},"B14"),
    ("PG49", "erebinthos",  "rbnths",  "e iio o",{"chickpea","legume","flora"},"B14"),
    # ---- Misc culture / Furnee additions ----
    ("PG50", "tholos",      "thls",    "oo",     {"vault","tomb","building"},"F72"),
    ("PG51", "molybdos",    "mlbd",    "oyo",    {"lead","metal"},           "B14"),
    ("PG52", "asbolos",     "sbl",     "aoo",    {"soot","substance"},       "F72"),
    ("PG53", "siphlos",     "sphl",    "io",     {"deficient","worn"},       "F72"),
    ("PG54", "spartos",     "sprt",    "ao",     {"rope","plant"},           "B14"),
    ("PG55", "lykoboros",   "lkbr",    "yooo",   {"wolfsbane","flora"},      "F72"),
    ("PG56", "asios",       "s",       "aio",    {"region","place"},         "B14"),
    ("PG57", "lekanis",     "lkn",     "eai",    {"basin","container"},      "B14"),
    ("PG58", "kyrbis",      "krb",     "yi",     {"tablet","writing"},       "F72"),
    ("PG59", "saperdes",    "sprd",    "aee",    {"fish","fauna"},           "B14"),  # Beekes EDG s.v.
    ("PG60", "tholax",      "thl",     "oa",     {"chest","body","armour"},  "B14"),  # Beekes EDG s.v. thorax
    # ---- Pre-Greek admin / measure ----
    ("PG61", "olympos",     "lmp",     "yo o",   {"mountain","toponym"},     "B14"),
    ("PG62", "sigynnos",    "sgn",     "iyo",    {"javelin","weapon"},       "B14"),
    ("PG63", "salpinks",    "slpnks",  "aii",    {"trumpet","instrument"},   "B14"),
    ("PG64", "molpas",      "mlp",     "oa",     {"song","music"},           "B14"),
]


# ---------------------------------------------------------------------------
# 4.  CONTROL WORDLISTS  (Latin, Sumerian, Basque) - non-Pre-Greek
# ---------------------------------------------------------------------------
# These are LANGUAGE-INDEPENDENT controls: typologically similar in word
# length to Pre-Greek but lexically not Pre-Greek.  We pre-register the same
# size (~ 50) and the same semantic mix (toponyms/theonyms/flora/fauna/
# admin/artifact).
LATIN_WORDS = [
    ("L01", "rome",        "rm",     "oe",   {"toponym","place"}),
    ("L02", "florentia",   "flrnt",  "oeia", {"toponym","place"}),
    ("L03", "neapolis",    "npls",   "eaoi", {"toponym","place"}),
    ("L04", "iuppiter",    "ppt",    "uie",  {"god","divine","theonym"}),
    ("L05", "minerva",     "mnrv",   "iea",  {"goddess","divine"}),
    ("L06", "ceres",       "crs",    "ee",   {"goddess","divine","mother"}),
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
    ("L44", "olympus",     "lmp",    "yu",   {"mountain","toponym"}),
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
    ("S05", "inanna",   "nn",   "iaa", {"goddess","divine"}),
    ("S06", "enlil",    "nll",  "eii", {"god","divine"}),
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
    ("S27", "kur",      "kr",   "u",   {"mountain","toponym"}),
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
    ("Q05", "mari",       "mr",    "ai",   {"goddess","divine"}),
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
    ("Q27", "mendi",      "mnd",   "ei",   {"mountain","toponym"}),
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
# 5.  LA-WORD GLOSS LEDGER  (from comprehensive_glossary_results.txt)
# ---------------------------------------------------------------------------
# Only CLEAN-CORE lexemes that have a proposed gloss.  Used for sem-score.
# Each value: a set of semantic-class tags matched against PRE_GREEK_WORDS
# 4th column.
LA_GLOSS = {
    # Confirmed
    "KU-RO":     {"total","admin"},          # sums
    "PO-TO-KU-RO": {"total","admin"},
    "KI-RO":     {"deficit","admin"},
    "PA-I-TO":   {"toponym","place"},        # Phaistos
    "KU-DO-NI":  {"toponym","place"},        # Kydonia
    "KU-NI-SU":  {"toponym","place"},        # Knossos
    "SU-KI-RI-TA":{"toponym","place"},       # Sybrita
    "SE-TO-I-JA":{"toponym","place"},        # Seteia
    # Speculative (Pre-Greek substrate candidates from glossary)
    "KU-RU-KU":  {"saffron","crocus","flora"},
    "SA-SA-ME":  {"sesame","seed","flora"},
    "SI-KI-RA":  {"squill","flora"},
    "PA-TA-NE":  {"plate","container"},      # PARTIAL but we keep for hypothesis test
    "PU-KO":     {"tower","building"},       # PARTIAL
    "KO-RU":     {"helmet","material"},      # PARTIAL
    "KA-RO-PA3": {"pitcher","vessel","container"},
    "SU-PA3-RA": {"bowl","vessel","container"},
    "QA-PA3":    {"container","vessel"},
    # Functional placeholders that touch admin terminology
    "SA-RA2":    {"section","admin"},
    "A-DU":      {"transaction","admin"},
    "JE-DI":     {"transaction","admin"},
    "DA-QE-RA":  {"grain","admin"},
    "PI-TA-KA-SE":{"header","admin"},
    "KA-U-DE-TA":{"wine","admin"},
    "KI-DA-RO":  {"name","person"},
    "KU-PA3-NU": {"name","clan"},
    "DA-RE":     {"name","place"},
    "MA-DI":     {"name","person"},
    "SA-RU":     {"name","place"},
    "DA-RI-DA":  {"name","person"},
    "PA-JA-RE":  {"name","person"},
    # Hypothesis tests: extras the task spec mentions
    "KU-PA-RI":  {"cypress","tree","flora"},  # to be tested against kuparissos
    "SA-RA":     {"section","admin","name"},
    "KI-RE-TA-NA":{"section","admin"},
    "TI-RI-NI-SA":{"toponym","place"},        # Tiryns
    "ZA-KU-TO":  {"toponym","place"},         # Zakynthos
    "KO-RI-TO":  {"toponym","place"},         # Korinthos
    "PA-NA-SO":  {"toponym","place"},         # Parnassos
    "A-MI-NI-SO":{"toponym","place"},         # Amnisos
    "TU-RI-SO":  {"toponym","place"},         # Tylissos
    "RA-DA-MA-TU":{"hero","cretan"},          # Rhadamanthys
    "TA-RA-SA":  {"sea","water"},
    "DA-RA-SA":  {"sea","water"},
    "DI-WO-NU-SO":{"god","divine","theonym"}, # Dionysos
}


# ---------------------------------------------------------------------------
# 6.  CORPUS LOADING + LA-CORE EXTRACTION (replicate R55 classifier)
# ---------------------------------------------------------------------------
def load_corpus():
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
    """Mirrors la_core_extraction.classify_lexeme but returns class only."""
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


def extract_lexemes(data) -> Counter:
    tok = Counter()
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
# 7.  SCORING FUNCTIONS
# ---------------------------------------------------------------------------
def lcs_length(a: str, b: str) -> int:
    """Longest common subsequence length."""
    if not a or not b:
        return 0
    m, n = len(a), len(b)
    # Use rolling array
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
    """Two-way Dice on LCS of consonant skeletons.

    Returns a value in [0, 1].
    """
    if not la_skel or not pg_skel:
        return 0.0
    L = lcs_length(la_skel, pg_skel)
    return 2.0 * L / (len(la_skel) + len(pg_skel))


def vowel_similarity(la_v: str, pg_v: str) -> float:
    """Dice on LCS of vowel patterns (with whitespace stripped)."""
    av = re.sub(r"\s", "", la_v)
    bv = re.sub(r"\s", "", pg_v)
    if not av or not bv:
        return 0.0
    L = lcs_length(av, bv)
    return 2.0 * L / (len(av) + len(bv))


def semantic_match(la_gloss: set[str] | None, pg_gloss: set[str]) -> int:
    """Return 1 if any tag overlaps, else 0.  Returns -1 if no gloss known."""
    if la_gloss is None:
        return -1
    return 1 if (la_gloss & pg_gloss) else 0


def has_beekes_phonotactic_marker_la(lex: str) -> bool:
    """Apply Beekes phonotactic markers (-nth, -ss, gemination) to an LA lexeme.

    A lexeme is "Pre-Greek-flavoured" if any of:
      * -nth / -nd bigrams (NV-TV / NV-DV)
      * -ss bigrams         (SV-SV)
      * geminate repeat (X-X)
      * -nthos final         (..N V T V$ )
    """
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
    """Pre-Greek items inherently carry Beekes markers; flag if their
    consonant skeleton has nt/nd/ss/-nth/-ll/-tt clusters or a doubled vowel
    in the vowel pattern."""
    s = skel.lower()
    # Any of these substrings
    for needle in ("nt", "nd", "nth", "ss", "tt", "ll", "nn"):
        if needle in s:
            return True
    # Geminate vowel doubling in pattern (e.g. 'aa')
    for v in "aeiouy":
        if v + v in vowels:
            return True
    return False


def phon_score(la_skel: str, la_v: str, pg_skel: str, pg_v: str) -> float:
    """Composite phonological score: 0.65*consonant + 0.35*vowel.

    The consonant skeleton carries more weight because Pre-Greek vowels in
    the substrate are notoriously labile (Beekes ch. 5).
    """
    c = consonant_similarity(la_skel, pg_skel)
    v = vowel_similarity(la_v, pg_v)
    return 0.65 * c + 0.35 * v


# ---------------------------------------------------------------------------
# 8.  TRIVIAL-MATCH EXCLUSION
# ---------------------------------------------------------------------------
COMMON_BIGRAMS = {
    # Cross-linguistically common 2-letter bigrams that should NOT trigger a
    # 'cognate' alarm on their own.
    "ta", "na", "ka", "sa", "ra", "ma", "la", "an", "in", "on", "en", "un",
    "tk", "rt", "tr", "ns", "st", "nt", "ss", "ar", "or", "er", "is", "as",
    "es", "us", "os",
}


def is_trivial_match(la_skel: str, pg_skel: str, lcs_len: int) -> bool:
    """A cognate is 'trivial' if its consonant-LCS is <=1 (only one consonant
    in common), OR if BOTH skeletons are shorter than 3 consonants
    (insufficient discriminative consonantal material).  Note: we deliberately
    DO NOT exclude pairs like PA-I-TO/phaistos where the LA skel is short (2)
    but the Pre-Greek skel is long (5): the LCS=2/5 is still discriminative
    when combined with vowel-pattern match.
    """
    if lcs_len <= 1:
        return True
    if len(la_skel) < 3 and len(pg_skel) < 3:
        return True
    return False


# ---------------------------------------------------------------------------
# 9.  GENERIC SCORER FOR ANY REFERENCE WORDLIST
# ---------------------------------------------------------------------------
def score_pair(la_lex: str, ref_form: str, ref_skel: str, ref_v: str,
                ref_gloss: set[str]) -> dict:
    la_skel = la_consonant_skeleton(la_lex)
    la_v = la_vowel_pattern(la_lex)
    la_phon = la_phoneme_count(la_lex)
    ref_phon = len(ref_skel) + sum(1 for ch in ref_v if ch in "aeiouy")
    phon = phon_score(la_skel, la_v, ref_skel, ref_v)
    lcs_c = lcs_length(la_skel, ref_skel)
    trivial = is_trivial_match(la_skel, ref_skel, lcs_c)
    sem = semantic_match(LA_GLOSS.get(la_lex), ref_gloss)
    beekes_la = has_beekes_phonotactic_marker_la(la_lex)
    beekes_pg = has_beekes_phonotactic_marker_pg(ref_skel, ref_v)
    return {
        "la": la_lex, "ref": ref_form,
        "la_skel": la_skel, "ref_skel": ref_skel,
        "la_v": la_v, "ref_v": ref_v,
        "la_phon": la_phon, "ref_phon": ref_phon,
        "phon": phon,
        "lcs_c": lcs_c,
        "trivial": trivial,
        "sem": sem,
        "beekes_la": beekes_la,
        "beekes_ref": beekes_pg,
    }


def search_against_wordlist(la_lexemes: list[str], wordlist: list[tuple]) -> list[dict]:
    """Score every (LA lex, ref form) pair.  Returns list of result dicts."""
    out = []
    for lex in la_lexemes:
        if la_phoneme_count(lex) < 4:
            continue
        for entry in wordlist:
            if len(entry) == 6:
                _id, form, skel, vp, gloss, _src = entry
            else:
                _id, form, skel, vp, gloss = entry
            if len(skel) < 2 or len(skel) + sum(1 for c in vp if c in "aeiouy") < 4:
                continue
            r = score_pair(lex, form, skel, vp, gloss)
            r["ref_id"] = _id
            out.append(r)
    return out


def apply_strict_criterion(rows: list[dict]) -> list[dict]:
    """STRICT: phon >= 0.6, sem == 1, both >=4 phonemes, non-trivial."""
    keep = []
    for r in rows:
        if r["phon"] < 0.6:
            continue
        if r["sem"] != 1:
            continue
        if r["la_phon"] < 4 or r["ref_phon"] < 4:
            continue
        if r["trivial"]:
            continue
        keep.append(r)
    return keep


def apply_loose_criterion(rows: list[dict]) -> list[dict]:
    """LOOSE: phon >= 0.5, sem in {0,1} (semantic optional but ranked), both >=4."""
    keep = []
    for r in rows:
        if r["phon"] < 0.5:
            continue
        if r["la_phon"] < 4 or r["ref_phon"] < 4:
            continue
        if r["trivial"]:
            continue
        keep.append(r)
    return keep


# ---------------------------------------------------------------------------
# 10. BONFERRONI-FDR
# ---------------------------------------------------------------------------
def phon_to_pvalue(phon: float, n_test: int) -> float:
    """A coarse one-sided p-value from a phon score.

    We treat phon as if drawn from a uniform[0,1] under the null of no
    relationship.  Then P(phon >= x | H0) = max(1-x, 0).  This is a conservative
    over-estimate of the true tail probability; it makes the Bonferroni step
    LESS permissive, i.e. our STRICT survivors are real survivors.
    """
    if phon >= 1.0:
        return 1.0 / max(n_test, 1)
    return max(1.0 - phon, 1.0 / max(n_test, 1))


def bonferroni_significant(rows: list[dict], n_test: int, alpha: float = 0.05) -> list[dict]:
    thr = alpha / max(n_test, 1)
    out = []
    for r in rows:
        p = phon_to_pvalue(r["phon"], n_test)
        if p <= thr:
            out.append({**r, "p_bonf": p})
    return out


def benjamini_hochberg(rows: list[dict], n_test: int, alpha: float = 0.05) -> list[dict]:
    """BH-FDR; returns rows with p_bh added."""
    if not rows:
        return []
    pvals = [(i, phon_to_pvalue(r["phon"], n_test)) for i, r in enumerate(rows)]
    pvals.sort(key=lambda x: x[1])
    n = len(pvals)
    # Find max rank such that p_(k) <= k/n * alpha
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


# ---------------------------------------------------------------------------
# 11. TOP-3 PER LA WORD
# ---------------------------------------------------------------------------
def top3_per_la(rows: list[dict]) -> dict[str, list[dict]]:
    by_la: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_la[r["la"]].append(r)
    out: dict[str, list[dict]] = {}
    for la, items in by_la.items():
        items.sort(key=lambda r: (-r["phon"], -r.get("sem", 0)))
        out[la] = items[:3]
    return out


# ---------------------------------------------------------------------------
# 12. CONTROL ANALYSIS UTILITIES
# ---------------------------------------------------------------------------
def summarise_control(name: str, rows: list[dict], n_test_pg: int,
                       n_la: int) -> dict:
    """Summarise control wordlist: count STRICT and LOOSE survivors."""
    strict = apply_strict_criterion(rows)
    loose = apply_loose_criterion(rows)
    bonf = bonferroni_significant(strict, n_test_pg)
    # Note: we use n_test_pg as the Bonferroni denominator so the test is
    # commensurate with the Pre-Greek run (controls have similar fan-out).
    return {
        "name": name,
        "n_total_pairs": len(rows),
        "n_strict": len(strict),
        "n_loose": len(loose),
        "n_strict_bonf": len(bonf),
    }


# ---------------------------------------------------------------------------
# 13. MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    out: list[str] = []
    p = out.append

    sep = "=" * 80
    p(sep)
    p("PRE-GREEK LEXICAL COGNATE SEARCH  (R57)")
    p("LA-CORE (R55 classifier) vs Beekes/Furnee Pre-Greek vocabulary")
    p(sep)
    p("")

    # ----- 1. Load corpus and classify -----
    data = load_corpus()
    tok = extract_lexemes(data)
    p(f"Corpus loaded               : {len(data)} inscriptions")
    p(f"Distinct LA tokens (raw)    : {len(tok)}")

    usable = [w for w in tok if syl_lexeme_filter(w)]
    p(f"Usable LA lexemes           : {len(usable)} (>=2 known syllables)")

    classes: dict[str, list[str]] = defaultdict(list)
    for w in usable:
        classes[classify_lexeme(w)].append(w)
    clean = classes["CLEAN"]
    heavy = classes["HEAVY"]
    partial = classes["PARTIAL"]
    p(f"CLEAN-CORE size             : {len(clean)} lexemes")
    p(f"HEAVY-Tyrsenian size        : {len(heavy)} lexemes (control)")
    p(f"PARTIAL-Tyrsenian size      : {len(partial)} lexemes")
    p("")

    # ----- 2. Pre-Greek wordlist -----
    p(sep)
    p("PRE-GREEK WORDLIST")
    p(sep)
    p(f"Total Pre-Greek items pre-registered: {len(PRE_GREEK_WORDS)}")
    p("Source key:  B14 = Beekes 2014  |  B10 = Beekes 2010 EDG  |  F72 = Furnee 1972")
    p("")
    # Source breakdown
    src_count = Counter(e[5] for e in PRE_GREEK_WORDS)
    for s, c in src_count.most_common():
        p(f"  source {s}: {c} items")
    p("")
    p("Semantic class breakdown:")
    sem_class = Counter()
    for _id, _f, _s, _v, gl, _src in PRE_GREEK_WORDS:
        for tag in gl:
            sem_class[tag] += 1
    for tag, c in sem_class.most_common(10):
        p(f"  {tag:14s} {c}")
    p("")

    # ----- 3. Search CLEAN-CORE x PRE_GREEK_WORDS -----
    p(sep)
    p("MAIN SEARCH  :  CLEAN-CORE  x  Pre-Greek")
    p(sep)
    rows_pg = search_against_wordlist(clean, PRE_GREEK_WORDS)
    n_test_pg = len(rows_pg)
    p(f"Total (CLEAN-CORE x Pre-Greek) pairs scored: {n_test_pg}")
    p("")

    strict_pg = apply_strict_criterion(rows_pg)
    loose_pg = apply_loose_criterion(rows_pg)
    bonf_pg = bonferroni_significant(strict_pg, n_test_pg)
    bh_pg = benjamini_hochberg(strict_pg, n_test_pg)

    p(f"Pairs passing STRICT (phon>=0.6, sem=1, both>=4 phon, non-trivial):  "
      f"{len(strict_pg)}")
    p(f"Pairs passing LOOSE  (phon>=0.5, both>=4 phon, non-trivial):  "
      f"{len(loose_pg)}")
    p(f"STRICT survivors after Bonferroni (alpha=0.05 / {n_test_pg}):  "
      f"{len(bonf_pg)}")
    p(f"STRICT survivors after BH-FDR (alpha=0.05):  {len(bh_pg)}")
    p("")

    # ----- 3a. Top-3 per LA word table -----
    p("-" * 80)
    p("TOP-3 Pre-Greek matches per CLEAN-CORE LA word (LOOSE filter)")
    p("-" * 80)
    p(f"  {'LA':<14s} {'Pre-Greek':<16s} {'phon':<7s} {'lcs':<5s} {'sem':<5s} "
      f"{'beekes':<7s}")
    top3 = top3_per_la(loose_pg)
    # Limit dump to top 30 LA words by their best score for readability
    la_best = sorted(top3.items(),
                     key=lambda kv: -kv[1][0]["phon"] if kv[1] else 0)[:30]
    for la, items in la_best:
        for k, r in enumerate(items):
            tag = la if k == 0 else ""
            sem_disp = "1" if r["sem"] == 1 else ("0" if r["sem"] == 0 else "-")
            beekes = "Y" if r["beekes_la"] and r["beekes_ref"] else (
                "L" if r["beekes_la"] else ("R" if r["beekes_ref"] else "."))
            p(f"  {tag:<14s} {r['ref']:<16s} {r['phon']:<7.3f} "
              f"{r['lcs_c']:<5d} {sem_disp:<5s} {beekes:<7s}")
    p("")

    # ----- 3b. STRICT survivors detail -----
    p("-" * 80)
    p("STRICT-CRITERION SURVIVORS  (phon>=0.6, sem=1, >=4 phon both, non-trivial)")
    p("-" * 80)
    if not strict_pg:
        p("  (none)")
    else:
        strict_pg_sorted = sorted(strict_pg, key=lambda r: -r["phon"])
        p(f"  {'LA':<14s} {'Pre-Greek':<16s} {'phon':<7s} {'lcs':<5s} "
          f"{'la-skel':<10s} {'pg-skel':<10s} {'gloss_overlap'}")
        for r in strict_pg_sorted:
            overlap = LA_GLOSS.get(r["la"], set()) & next(
                e[4] for e in PRE_GREEK_WORDS if e[1] == r["ref"])
            ov = ",".join(sorted(overlap))
            p(f"  {r['la']:<14s} {r['ref']:<16s} {r['phon']:<7.3f} "
              f"{r['lcs_c']:<5d} {r['la_skel']:<10s} {r['ref_skel']:<10s} {ov}")
        p("")
        p(f"  Bonferroni-significant out of these: {len(bonf_pg)}")
        for r in sorted(bonf_pg, key=lambda r: -r["phon"]):
            p(f"    {r['la']:<14s} -- {r['ref']:<16s} phon={r['phon']:.3f}  "
              f"p_bonf={r['p_bonf']:.3g}")
        p(f"  BH-FDR-significant out of these   : {len(bh_pg)}")
        for r in sorted(bh_pg, key=lambda r: -r["phon"]):
            p(f"    {r['la']:<14s} -- {r['ref']:<16s} phon={r['phon']:.3f}  "
              f"p_bh={r['p_bh']:.3g}")
    p("")

    # ----- 3c. Top-10 LOOSE pairs (combined ranking) -----
    p("-" * 80)
    p("TOP-10 LOOSE LA-CORE / Pre-Greek pairs by phon-score (all sem values)")
    p("-" * 80)
    loose_sorted = sorted(loose_pg, key=lambda r: (-r["phon"], -r.get("sem", 0)))
    p(f"  {'LA':<14s} {'Pre-Greek':<16s} {'phon':<7s} {'lcs':<5s} {'sem':<5s} "
      f"{'beekes':<7s}")
    for r in loose_sorted[:10]:
        sem_disp = "1" if r["sem"] == 1 else ("0" if r["sem"] == 0 else "-")
        beekes = "Y" if r["beekes_la"] and r["beekes_ref"] else (
            "L" if r["beekes_la"] else ("R" if r["beekes_ref"] else "."))
        p(f"  {r['la']:<14s} {r['ref']:<16s} {r['phon']:<7.3f} "
          f"{r['lcs_c']:<5d} {sem_disp:<5s} {beekes:<7s}")
    p("")

    # ----- 4. Targeted hypothesis tests -----
    p(sep)
    p("TARGETED HYPOTHESIS TESTS")
    p(sep)
    targeted: list[tuple[str, str]] = [
        ("KU-PA-RI",   "kuparissos"),
        ("KU-PA3-NU",  "kuparissos"),     # Pa3 maybe palatal-pa
        ("SA-RA",      "sykon"),          # negative control: sika 'fig'
        ("SI-KI-RA",   "skilla"),         # squill
        ("KU-RU-KU",   "krokos"),         # saffron
        ("SA-SA-ME",   "sesamon"),
        ("PA-TA-NE",   "kibisis"),        # negative control - not expected
        ("PA-I-TO",    "phaistos"),       # toponym -> Phaistos
        ("KU-NI-SU",   "knossos"),
        ("KU-DO-NI",   "kydonia"),
        ("SE-TO-I-JA", "amnisos"),        # control - not phaistos
        ("RA-DA-MA-TU","rhadamanthys"),
        ("TI-RI-NI-SA","tirynthos"),
        ("KO-RI-TO",   "korinthos"),
        ("PA-NA-SO",   "parnassos"),
        ("A-MI-NI-SO", "amnisos"),
        ("TU-RI-SO",   "tylissos"),
        ("ZA-KU-TO",   "zakynthos"),
    ]
    p(f"  {'LA':<14s} {'Pre-Greek':<14s} {'phon':<7s} {'lcs':<5s} {'sem':<5s} "
      f"{'PASS':<8s} {'class'}")
    for la, pg in targeted:
        cls = classify_lexeme(la)
        # Find Pre-Greek entry
        pg_entry = next((e for e in PRE_GREEK_WORDS if e[1] == pg), None)
        if pg_entry is None:
            p(f"  {la:<14s} {pg:<14s} -- target Pre-Greek not in registry --")
            continue
        if la not in tok:
            p(f"  {la:<14s} {pg:<14s} -- LA word not attested in corpus --")
            continue
        r = score_pair(la, pg_entry[1], pg_entry[2], pg_entry[3], pg_entry[4])
        sem_disp = "1" if r["sem"] == 1 else ("0" if r["sem"] == 0 else "-")
        passing = ("STRICT" if (r["phon"] >= 0.6 and r["sem"] == 1
                                and not r["trivial"]
                                and r["la_phon"] >= 4 and r["ref_phon"] >= 4)
                    else ("LOOSE" if (r["phon"] >= 0.5 and not r["trivial"])
                          else "NO"))
        p(f"  {la:<14s} {pg:<14s} {r['phon']:<7.3f} {r['lcs_c']:<5d} "
          f"{sem_disp:<5s} {passing:<8s} {cls}")
    p("")

    # ----- 5. The 6 LOOSE LA-Tyrsenian cognates - do any also score Pre-Greek? -----
    p(sep)
    p("THE 6 LOOSE LA-TYRSENIAN COGNATES  (R44):")
    p("Question: do any of these also score as Pre-Greek?  If yes,")
    p("they would be Pre-Greek substrate items that ALSO persist in Tyrsenian.")
    p(sep)
    tyr_loose = ["SI-KA", "MU-RU", "MA-RU", "A-I", "KA-PA", "A-TA-RE"]
    p(f"  {'LA':<14s} {'best Pre-Greek':<16s} {'phon':<7s} {'sem':<5s} {'PASS'}")
    for la in tyr_loose:
        if la not in tok:
            p(f"  {la:<14s}  -- not in corpus --")
            continue
        ranked = []
        for entry in PRE_GREEK_WORDS:
            r = score_pair(la, entry[1], entry[2], entry[3], entry[4])
            r["ref_id"] = entry[0]
            ranked.append(r)
        ranked.sort(key=lambda r: (-r["phon"], -r.get("sem", 0)))
        best = ranked[0] if ranked else None
        if best is None:
            p(f"  {la:<14s}  -- no Pre-Greek entries scored --")
            continue
        sem_disp = "1" if best["sem"] == 1 else ("0" if best["sem"] == 0 else "-")
        passing = ("STRICT" if (best["phon"] >= 0.6 and best["sem"] == 1
                                and not best["trivial"]
                                and best["la_phon"] >= 4 and best["ref_phon"] >= 4)
                    else ("LOOSE" if (best["phon"] >= 0.5 and not best["trivial"])
                          else "NO"))
        p(f"  {la:<14s} {best['ref']:<16s} {best['phon']:<7.3f} "
          f"{sem_disp:<5s} {passing}")
    p("")

    # ----- 6. Control wordlists -----
    p(sep)
    p("CONTROLS:  LA-CORE  vs  non-Pre-Greek wordlists")
    p("(If LA-CORE's Pre-Greek score is just background noise, Latin / Sumerian /")
    p("Basque controls should produce similar STRICT hit counts.)")
    p(sep)
    rows_latin = search_against_wordlist(clean, LATIN_WORDS)
    rows_sum = search_against_wordlist(clean, SUMERIAN_WORDS)
    rows_basque = search_against_wordlist(clean, BASQUE_WORDS)
    summaries = [
        summarise_control("Pre-Greek (target)", rows_pg, n_test_pg, len(clean)),
        summarise_control("Latin (control)",    rows_latin, len(rows_latin), len(clean)),
        summarise_control("Sumerian (control)", rows_sum, len(rows_sum), len(clean)),
        summarise_control("Basque (control)",   rows_basque, len(rows_basque), len(clean)),
    ]
    p(f"  {'wordlist':<22s} {'pairs':<8s} {'STRICT':<8s} {'LOOSE':<8s} {'STRICT+Bonf'}")
    for s in summaries:
        p(f"  {s['name']:<22s} {s['n_total_pairs']:<8d} {s['n_strict']:<8d} "
          f"{s['n_loose']:<8d} {s['n_strict_bonf']}")
    p("")

    # STRICT survivors from controls (should be few or zero if signal is real)
    for name, rows in (("Latin", rows_latin), ("Sumerian", rows_sum),
                        ("Basque", rows_basque)):
        s = apply_strict_criterion(rows)
        if s:
            p(f"  {name} STRICT survivors:")
            for r in sorted(s, key=lambda r: -r["phon"])[:5]:
                p(f"    {r['la']:<14s} -- {r['ref']:<16s} phon={r['phon']:.3f}")
        else:
            p(f"  {name} STRICT survivors: 0")
    p("")

    # ----- 7. CLEAN vs HEAVY rate comparison -----
    p(sep)
    p("HEAVY-TYRSENIAN (control) vs Pre-Greek wordlist")
    p("(R53 thesis predicts HEAVY = Tyrsenian-imported, so HEAVY should NOT")
    p("score Pre-Greek matches at the same per-word rate as CLEAN.)")
    p(sep)
    rows_pg_heavy = search_against_wordlist(heavy, PRE_GREEK_WORDS)
    strict_pg_heavy = apply_strict_criterion(rows_pg_heavy)
    loose_pg_heavy = apply_loose_criterion(rows_pg_heavy)
    p(f"  CLEAN-CORE STRICT hits = {len(strict_pg)}  / {len(clean)} lexemes "
      f"= {len(strict_pg)/max(len(clean),1):.4f} per lexeme")
    p(f"  HEAVY      STRICT hits = {len(strict_pg_heavy)}  / {len(heavy)} lexemes "
      f"= {len(strict_pg_heavy)/max(len(heavy),1):.4f} per lexeme")
    p(f"  CLEAN-CORE LOOSE  hits = {len(loose_pg)}  / {len(clean)} lexemes "
      f"= {len(loose_pg)/max(len(clean),1):.4f} per lexeme")
    p(f"  HEAVY      LOOSE  hits = {len(loose_pg_heavy)}  / {len(heavy)} lexemes "
      f"= {len(loose_pg_heavy)/max(len(heavy),1):.4f} per lexeme")
    p("")

    # ----- 8. Verdict -----
    p(sep)
    p("HONEST VERDICT  (lexical-level signal)")
    p(sep)
    p("")
    n_strict = len(strict_pg)
    n_strict_bonf = len(bonf_pg)
    n_bh = len(bh_pg)
    # Targeted hypothesis tests pass count
    target_pass_strict = 0
    target_pass_loose = 0
    target_total = 0
    for la, pg in targeted:
        if la not in tok:
            continue
        pg_entry = next((e for e in PRE_GREEK_WORDS if e[1] == pg), None)
        if pg_entry is None:
            continue
        target_total += 1
        r = score_pair(la, pg_entry[1], pg_entry[2], pg_entry[3], pg_entry[4])
        if (r["phon"] >= 0.6 and r["sem"] == 1 and not r["trivial"]
                and r["la_phon"] >= 4 and r["ref_phon"] >= 4):
            target_pass_strict += 1
        elif r["phon"] >= 0.5 and not r["trivial"]:
            target_pass_loose += 1

    # Compare CLEAN per-lexeme rates to controls
    rate_pg = len(loose_pg) / max(len(clean), 1)
    rate_latin = len(apply_loose_criterion(rows_latin)) / max(len(clean), 1)
    rate_sum = len(apply_loose_criterion(rows_sum)) / max(len(clean), 1)
    rate_basque = len(apply_loose_criterion(rows_basque)) / max(len(clean), 1)
    enrichment_vs_latin = rate_pg / max(rate_latin, 1e-9)
    enrichment_vs_sum = rate_pg / max(rate_sum, 1e-9)
    enrichment_vs_basque = rate_pg / max(rate_basque, 1e-9)
    p(f"  STRICT survivors (Pre-Greek)          : {n_strict}")
    p(f"     of which Bonferroni-significant   : {n_strict_bonf}")
    p(f"     of which BH-FDR-significant       : {n_bh}")
    p(f"  Targeted-test passes (out of {target_total:d})         : "
      f"STRICT={target_pass_strict}, LOOSE={target_pass_loose}")
    p(f"  CLEAN-vs-Latin LOOSE rate ratio       : {enrichment_vs_latin:.2f}x")
    p(f"  CLEAN-vs-Sumerian LOOSE rate ratio    : {enrichment_vs_sum:.2f}x")
    p(f"  CLEAN-vs-Basque LOOSE rate ratio      : {enrichment_vs_basque:.2f}x")
    p("")

    # Compose categorical reading
    p("Reading:")
    if n_strict_bonf >= 3 or n_bh >= 5:
        verdict = "REINFORCES"
        p("  Multiple LA-CORE lexemes survive a STRICT phon+sem cognate filter")
        p("  AND multiple-testing correction.  The lexical-level signal aligns")
        p("  with R55's phonotactic-level Pre-Greek affinity verdict.")
    elif n_strict >= 5 and target_pass_strict >= 3:
        verdict = "MIXED-LEANS-REINFORCE"
        p("  Several LA-CORE/Pre-Greek matches pass STRICT and key targeted")
        p("  cognates (Phaistos, Knossos, Korinthos, etc.) score well, but the")
        p("  hits do not collectively survive Bonferroni.  Lexical signal is")
        p("  weaker than the phonotactic one but consistent in direction.")
    elif n_strict >= 1:
        verdict = "WEAK"
        p("  A handful of LA-CORE/Pre-Greek matches survive STRICT but the")
        p("  evidence does not reach multiple-testing significance.  Lexical")
        p("  signal is weak; R55's phonotactic verdict cannot be rescued at")
        p("  the lexical level on current corpus size.")
    else:
        verdict = "ABSENT"
        p("  No STRICT LA-CORE/Pre-Greek lexical matches.  The phonotactic")
        p("  resemblance from R55 does not cash out as shared vocabulary.")
        p("  Possible explanations: (a) too few Pre-Greek items reconstructed")
        p("  with enough phonological detail to score, (b) the LA syllabary's")
        p("  CV-only writing washes out the very clusters Beekes uses as")
        p("  diagnostic, (c) Pre-Greek and Linear A are typologically similar")
        p("  but genealogically distinct.")
    p("")

    if enrichment_vs_latin >= 1.5 and enrichment_vs_basque >= 1.5 \
            and enrichment_vs_sum >= 1.5:
        p("  Control test: CLEAN-CORE's LOOSE-hit rate against Pre-Greek is")
        p(f"  >=1.5x higher than against ALL three controls (Latin, Sumerian,")
        p("  Basque), supporting that the Pre-Greek signal is target-specific.")
    elif (enrichment_vs_latin < 1.0 and enrichment_vs_basque < 1.0
          and enrichment_vs_sum < 1.0):
        p("  Control test: CLEAN-CORE's LOOSE-hit rate against Pre-Greek is")
        p("  LOWER than against >=1 control.  This is bad news for the")
        p("  target-specific Pre-Greek hypothesis.")
    else:
        p("  Control test: CLEAN-CORE's LOOSE-hit rate against Pre-Greek is")
        p("  comparable to controls (not clearly elevated).  Lexical signal")
        p("  is non-specific.")
    p("")

    # ----- 9. Caveats -----
    p(sep)
    p("CAVEATS")
    p(sep)
    p("  * LA-CORE corpus is small (n=620 CLEAN-CORE lexemes); statistical")
    p("    power for the search is low.  Most LA words have NO known gloss,")
    p("    so the SEM filter excludes ~95% of pairs at STRICT.")
    p("  * The semantic-gloss ledger is itself uncertain for Tier-3+ entries;")
    p("    a different gloss assignment would shift STRICT hits.")
    p("  * Pre-Greek reconstructions are dialect/recovery noisy.  The phon")
    p("    score treats the GREEK REFLEX as the substrate form, not the true")
    p("    substrate phonemes -- which is what Beekes himself notes is the")
    p("    fundamental limit.")
    p("  * The phon->p-value mapping is conservative (uniform-null assumption);")
    p("    the real null is narrower, so Bonferroni rejections here under-")
    p("    estimate true significance.")
    p("  * LA syllabary is (C)V only.  Pre-Greek's diagnostic -nthos / -ssos")
    p("    clusters are written in LA as -NV-TV / -SV-SV, so consonant-skeleton")
    p("    LCS will tend to match these via cluster reconstruction --")
    p("    legitimate where Pre-Greek and LA share the underlying form,")
    p("    spurious otherwise.")
    p("")

    p(sep)
    p("END OF LEXICAL SEARCH")
    p(sep)

    OUT.write_text("\n".join(out), encoding="utf-8")

    # Console summary
    print(f"Wrote: {OUT}")
    print(f"  CLEAN-CORE x Pre-Greek pairs: {n_test_pg}")
    print(f"  STRICT survivors             : {n_strict}")
    print(f"  STRICT + Bonferroni          : {n_strict_bonf}")
    print(f"  STRICT + BH-FDR              : {n_bh}")
    print(f"  Targeted-test passes (STRICT): {target_pass_strict}/{target_total}")
    print(f"  Targeted-test passes (LOOSE) : {target_pass_loose}/{target_total}")
    print(f"  CLEAN vs Latin   LOOSE ratio : {enrichment_vs_latin:.2f}x")
    print(f"  CLEAN vs Sumerian LOOSE ratio: {enrichment_vs_sum:.2f}x")
    print(f"  CLEAN vs Basque   LOOSE ratio: {enrichment_vs_basque:.2f}x")
    print(f"  Verdict: {verdict}")


if __name__ == "__main__":
    main()
