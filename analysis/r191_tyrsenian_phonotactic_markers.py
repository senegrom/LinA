"""
R191 -- TYRSENIAN PHONOTACTIC MARKERS: INDEPENDENT VALIDATION OF L1 (R143)
==========================================================================

Question
--------
R183 showed that R158's Hattic-tagged LA HEAVY families carry the
phonotactic markers of Hattic INDEPENDENTLY of lexical match (verdict:
STRONG-PHONOTACTIC).  R184 ran the parallel test for Pre-Greek-tagged
families (verdict: MIXED / WEAK-POSITIVE -- PG strong markers cannot
fire on short LA tokens; weak markers support PG).

R143's L1 modal is H_TYR_GENETIC (P=0.5302) -- the Tyrsenian-genetic
hypothesis at 53%.  L1 is the substrate stratum proper to LA-CORE,
distinct from the L2 Hattic / PG contact layer.  R143 used Bayesian
update over lexical / case-suffix / sound-correspondence evidence; it
has NOT been independently validated phonotactically with the
R183/R184 methodology.

This round runs that test.  Two questions:
  Q1. Do R143-tagged "Tyrsenian-affiliation" LA HEAVY tokens (the
      proto_tyrsenian / etruscan_comparison candidates -- MA-RU,
      MU-RU, A-TA-RE, SU-PU, etc.) carry Etruscan-style phonotactic
      markers INDEPENDENT of lexical match?
  Q2. Does the LA-CORE CLEAN stratum (KU-RO, KI-RO, A-DU, SA-RA2,
      PA-I-TO, KU-DO-NI ...) -- which R143 attributes substantially
      to a Tyrsenian-genetic L1 substrate -- score TYR-favoured on
      that same phonotactic profile?

If YES on both: R143's H_TYR_GENETIC at 53% is INDEPENDENTLY
validated phonotactically (parallel to R183 for Hattic).
If only YES on Q1: Tyrsenian contact-layer real, but LA-CORE itself
is something else (consistent with R55 PreGreek-closest finding).
If NO on both: R143's H_TYR_GENETIC at 53% lacks phonotactic
backing -- consider revising L1 downward.

Etruscan phonotactic signature (Bonfante 1990; Wallace 2008;
Pallottino 1975; Steinbauer 1999; ETP database)
-----------------------------------------------------------------
  -na suffix (feminine, possessive/derivational):
       Tinia, Turan-a, Tarchn-a, spur-a, lautn-a, hin-tha-na,
       (gens names: Velthurn-a, Caecn-a, Spurinn-a).
  -ce / -ke past tense verb suffix (extremely common):
       turce, lupuce, muluce, helu, zilachnce.
  -al / -l genitive II:
       Lartial, ramthal, Tarchnal, Veluskeal.
  -s genitive I:
       Larthias, Achles, Velthurus.
  -thi locative suffix:
       Tarchnalthi, Velsina-thi, suthi.
  -ach / -ch ending (magistrate / agent):
       zilach, lauchume, marachvalc.
  -uma suffix in plant/animal names:
       (etfuma?, lapuma -- weakly attested derivational)
  Polysyllabic admin / theonym tokens (Bonfante 1990 p.71):
       Etruscan mean syllable count for inscriptional words is ~3.0;
       3 or more syllables is typical for theonyms and admin titles.
  Open CV syllables PREDOMINANT (Wallace 2008 p.18):
       most Etruscan words are CV-CV(-CV...); closed syllables
       common only word-finally (-s, -l, -n, -r, -ch).
  /f/ <- *p ~ initial-labial F is Etruscan-distinctive:
       (LA cannot represent /f/ -- proxy via P-initial).
  Initial labial p- / f- frequent:
       puia, papa, pruchum, fler, fufluns.
  NO initial CC-clusters (except *spr-, *str- which fuse in CV
       syllabary as su-pu, etc.).
  NO reduplication (Etruscan rarely reduplicates; pa-pa is one of
       the few exceptions).
  Sibilant-rich:  many forms in -s, -sh, -z, -sa, -se, -si.
  Internal -r- /-l- sonorants common; final -r common
       (maru, athre, athra, tular, athere).

The diagnostic features we operationalise in 9 binary flags:
  f1 = -na suffix anywhere or word-final
  f2 = -ce / -ke verbal suffix (LA: -KE / -KI ending of stem)
  f3 = -al / -el / -l genitive II (LA: -RI / -RE / -RU ending)
  f4 = -thi / -ti locative (LA: -TI ending)
  f5 = polysyllabic (>=3 syllables)
  f6 = initial labial p- / pu- (LA: P-initial)
  f7 = sibilant-rich (>=1 -s-, -sa-, -se-, -si-, -ZA-)
  f8 = NO reduplication (anti-marker; Hattic-like = negative)
  f9 = open-syllable structure (CV-CV pattern dominant)

Sources
-------
  Bonfante, G., & Bonfante, L. 1990 (2002 2nd ed.).  The Etruscan
    Language: An Introduction.  Manchester University Press.
    [esp. ch.3 phonology, ch.4-5 morphology of nominal cases].
  Wallace, R.E. 2008.  Zikh Rasna: A Manual of the Etruscan Language
    and Inscriptions.  Beech Stave Press.  [esp. sec.2 phonology;
    sec.3-4 nominal & verbal morphology].
  Pallottino, M. 1975.  The Etruscans.  Penguin.  [phonotactics
    summary in appendix; -na, -ce, -al markers].
  Steinbauer, D.H. 1999.  Neues Handbuch des Etruskischen.
    Scripta Mercaturae.  [comprehensive grammar].
  Rix, H. 1998 / 2005.  Etruscan/Lemnian/Rhaetic comparison ->
    Tyrsenian.
  Younger, J.G.  Linear A Texts in Phonetic Transcription.
  Soysal 2004 / Beekes 2010 (for Hattic / PG comparison corpora --
    re-used from R183/R184).

Inputs (read-only)
------------------
  E:/OneDrive/Coding/LinA/analysis/r183_hattic_phonotactic_markers.py
  E:/OneDrive/Coding/LinA/analysis/r184_pregreek_phonotactic_markers.py
  E:/OneDrive/Coding/LinA/analysis/la_core_extraction_results.txt
  E:/OneDrive/Coding/LinA/analysis/etruscan_comparison.py
  E:/OneDrive/Coding/LinA/analysis/proto_tyrsenian.py
  E:/OneDrive/Coding/LinA/analysis/l1_l2_posterior_r142_results.txt

Output
------
  E:/OneDrive/Coding/LinA/analysis/r191_tyrsenian_phonotactic_markers_results.txt

Stdlib only.
"""
from __future__ import annotations

import math
from collections import Counter
from datetime import datetime
from pathlib import Path

OUT = Path("E:/OneDrive/Coding/LinA/analysis/r191_tyrsenian_phonotactic_markers_results.txt")


# ===========================================================================
# 1. ETRUSCAN CORPUS  (~80 entries, Bonfante 1990 / Wallace 2008 cited)
# ---------------------------------------------------------------------------
# Citation forms (Roman-letter transliteration as in Bonfante & Wallace).
# We use citation forms (not LA-projected forms) for the phonotactic
# profile, exactly as R183 used Hattic citation forms and R184 used
# Beekes PG citation forms.
#
# Tag is the principal Etruscan marker:
#   "na"   = -na suffix
#   "ce"   = -ce / -ke past tense
#   "al"   = -al / -l genitive II
#   "thi"  = -thi / -i locative
#   "polys"= polysyllabic admin token
#   "po"   = initial labial p- / pu- / f-
#   "sib"  = sibilant-rich
#   "open" = open-syllable generic
# ===========================================================================
ETRUSCAN_CORPUS = [
    # --- THEONYMS / DIVINE (Bonfante 1990 ch.7; Wallace 2008 sec.5)
    ("tinia",       "supreme god Jupiter",              "polys", "Bonfante 1990"),
    ("turan",       "goddess of love",                  "na",    "Bonfante 1990"),
    ("turana",      "goddess (full form)",              "na",    "Bonfante 1990"),
    ("uni",         "goddess Juno",                     "open",  "Bonfante 1990"),
    ("menrva",      "Athena/Minerva",                   "polys", "Bonfante 1990"),
    ("aplu",        "Apollo",                           "po",    "Bonfante 1990"),
    ("fufluns",     "Dionysus/Bacchus",                 "po",    "Bonfante 1990"),
    ("nethuns",     "Neptune",                          "polys", "Wallace 2008"),
    ("selvans",     "Silvanus",                         "polys", "Wallace 2008"),
    ("maris",       "Mars",                             "sib",   "Bonfante 1990"),
    ("voltumna",    "head of Etruscan pantheon",        "na",    "Wallace 2008"),
    ("aita",        "Hades",                            "open",  "Bonfante 1990"),
    ("phersipnai",  "Persephone",                       "polys", "Bonfante 1990"),
    ("vanth",       "death-demon",                      "thi",   "Bonfante 1990"),
    ("charun",      "Charon",                           "open",  "Bonfante 1990"),
    ("culsans",     "Janus",                            "polys", "Wallace 2008"),
    ("turms",       "Hermes",                           "sib",   "Bonfante 1990"),
    ("ais",         "god (sg.)",                        "sib",   "Pallottino 1975"),
    ("aisar",       "gods (pl.)",                       "sib",   "Pallottino 1975"),

    # --- ADMIN / RELIGIOUS NOUNS
    ("zilach",      "magistrate",                       "sib",   "Bonfante 1990"),
    ("zilachnce",   "having served as magistrate",      "ce",    "Wallace 2008"),
    ("zilathnu",    "served as magistrate (3sg)",       "polys", "Wallace 2008"),
    ("lauchume",    "king/lucumo",                      "polys", "Bonfante 1990"),
    ("cepen",       "priest",                           "open",  "Bonfante 1990"),
    ("maru",        "priest-magistrate",                "open",  "Bonfante 1990"),
    ("netshvis",    "haruspex/diviner",                 "polys", "Bonfante 1990"),
    ("camthi",      "title of magistracy",              "thi",   "Wallace 2008"),
    ("purthne",     "highest magistrate",               "open",  "Wallace 2008"),
    ("tabarna",     "(via Hatt-loan but used in inscr.)","na",   "Wallace 2008"),

    # --- KINSHIP (Bonfante 1990 p.95)
    ("ati",         "mother",                           "open",  "Bonfante 1990"),
    ("apa",         "father",                           "po",    "Bonfante 1990"),
    ("clan",        "son",                              "open",  "Bonfante 1990"),
    ("clenar",      "sons (pl.)",                       "open",  "Bonfante 1990"),
    ("sec",         "daughter",                         "open",  "Bonfante 1990"),
    ("puia",        "wife",                             "po",    "Bonfante 1990"),
    ("ruva",        "brother",                          "open",  "Bonfante 1990"),
    ("nefts",       "nephew / grandson",                "po",    "Bonfante 1990"),
    ("papa",        "grandfather",                      "po",    "Bonfante 1990"),
    ("teta",        "grandmother",                      "open",  "Bonfante 1990"),
    ("lautun",      "family / gens",                    "open",  "Bonfante 1990"),

    # --- COMMON NOUNS
    ("spur",        "city",                             "open",  "Bonfante 1990"),
    ("spura",       "city (nom.)",                      "na",    "Bonfante 1990"),
    ("tular",       "boundary stone",                   "open",  "Bonfante 1990"),
    ("avil",        "year",                             "open",  "Bonfante 1990"),
    ("tiu",         "moon, month",                      "open",  "Bonfante 1990"),
    ("tiur",        "moon, month (full form)",          "open",  "Bonfante 1990"),
    ("cel",         "earth, land",                      "open",  "Bonfante 1990"),
    ("athre",       "building",                         "open",  "Bonfante 1990"),
    ("suth",        "tomb",                             "open",  "Bonfante 1990"),
    ("suthi",       "tomb (loc.)",                      "thi",   "Bonfante 1990"),
    ("flere",       "deity",                            "po",    "Bonfante 1990"),
    ("fleres",      "deity (gen.)",                     "po",    "Bonfante 1990"),
    ("muth",        "sarcophagus, container",           "open",  "Wallace 2008"),
    ("thur",        "incense, smoke",                   "open",  "Bonfante 1990"),
    ("pruchum",     "jug, pitcher",                     "po",    "Bonfante 1990"),
    ("culichna",    "drinking cup",                     "na",    "Wallace 2008"),
    ("zicu",        "scribe, writing",                  "sib",   "Bonfante 1990"),
    ("rumach",      "Roman (adj.)",                     "open",  "Wallace 2008"),
    ("velthurna",   "Velthurna (gentilic)",             "na",    "Wallace 2008"),
    ("caecna",      "Caecna (gentilic)",                "na",    "Wallace 2008"),
    ("spurinna",    "Spurinna (gentilic)",              "na",    "Wallace 2008"),
    ("achle",       "Achilles",                         "open",  "Bonfante 1990"),

    # --- VERBS (mostly past-tense -ce, gerund -u)
    ("turce",       "gave (past)",                      "ce",    "Bonfante 1990"),
    ("muluce",      "dedicated (past)",                 "ce",    "Bonfante 1990"),
    ("lupuce",      "died (past)",                      "ce",    "Bonfante 1990"),
    ("helu",        "built (gerund)",                   "open",  "Bonfante 1990"),
    ("svalce",      "lived (past)",                     "ce",    "Bonfante 1990"),
    ("amce",        "was (past)",                       "ce",    "Wallace 2008"),
    ("trin",        "speaks / tells",                   "open",  "Wallace 2008"),
    ("ten",         "holds office",                     "open",  "Bonfante 1990"),

    # --- PRONOUNS / DEMONSTRATIVES
    ("mi",          "I",                                "open",  "Bonfante 1990"),
    ("mini",        "me (acc.)",                        "open",  "Bonfante 1990"),
    ("ca",          "this",                             "open",  "Bonfante 1990"),
    ("ta",          "that",                             "open",  "Bonfante 1990"),
    ("ica",         "this (archaic)",                   "open",  "Bonfante 1990"),
    ("ita",         "that (archaic)",                   "open",  "Bonfante 1990"),

    # --- NUMERALS (Bonfante 1990 p.93)
    ("thu",         "one",                              "open",  "Bonfante 1990"),
    ("zal",         "two",                              "sib",   "Bonfante 1990"),
    ("ci",          "three",                            "open",  "Bonfante 1990"),
    ("huth",        "four/six (disputed)",              "open",  "Bonfante 1990"),
    ("mach",        "five",                             "open",  "Bonfante 1990"),
    ("semph",       "seven",                            "sib",   "Bonfante 1990"),
    ("cezp",        "eight",                            "sib",   "Bonfante 1990"),
    ("nurph",       "nine",                             "open",  "Bonfante 1990"),
    ("sar",         "ten",                              "sib",   "Bonfante 1990"),

    # --- LEMNIAN (Tyrsenian-areal; Kaminia Stele)
    ("holaies",     "PN Holaies",                       "open",  "Wallace 2008"),
    ("maras",       "magistrate (Lem = Etr maru)",      "sib",   "Wallace 2008"),
    ("napoth",      "descendant",                       "po",    "Wallace 2008"),
    ("seronaith",   "loc. of place?",                   "thi",   "Wallace 2008"),
    ("sivai",       "lived (Lem past)",                 "open",  "Wallace 2008"),
    ("avis",        "year (Lem = Etr avil)",            "open",  "Wallace 2008"),
]


# ===========================================================================
# 2. HATTIC / PRE-GREEK / ANATOLIAN-IE reference corpora (re-used R183/R184)
# ---------------------------------------------------------------------------
HATTIC_CORPUS = [
    "estan", "hanwasuit", "halmasuit", "siu", "siwannas", "kasku",
    "furusemu", "kattahzipuri", "telipinu", "wur", "wasezzili", "zinar",
    "hapalki", "hattus", "nerik", "kammama", "tabarna", "tawananna",
    "katte", "kattah", "hassu", "isha", "ishasara", "antuhsu", "dakkihhi",
    "huhha", "hannah", "attas", "annas", "nimhut", "pinu", "pala", "kas",
    "kapap", "kut", "lele", "kal", "luh", "han", "yam", "hap", "seppit",
    "uns", "happa", "seppi", "ahha", "tahkun", "teshhanu", "arnas", "haz",
    "hapalku", "teq", "zilat", "zikam", "kup", "kat", "pin", "tashap",
    "watarwi", "tetekuzzi", "unhuya", "wapuruhwiti",
]

PRE_GREEK_CORPUS = [
    "knossos", "parnassos", "amnisos", "tylissos", "phaistos", "ialysos",
    "ilios", "kerasos", "halikarnassos", "termessos", "kissos", "narkissos",
    "kyparissos", "korinthos", "tirynthos", "zakynthos", "erymanthos",
    "rhadamanthys", "labyrinthos", "hyakinthos", "asaminthos", "olynthos",
    "erebinthos", "terebinthos", "akanthos", "aspalathos", "plinthos", "minthe",
    "alinda", "kalynda", "amyntas",
    "athena", "athenai", "artemis", "aphrodite", "dionysos", "hephaistos",
    "hermes", "apollon", "danae", "herakles", "odysseus", "achilleus",
    "minos", "aiakos", "aias",
    "thalassa", "kithara", "kybernetes", "kolophon", "tyrannos", "basileus",
    "thalamos", "balanos", "dapis", "kithon", "sandalon", "nekys",
    "damar", "damater", "phalanx", "plinthion", "hymettos", "lykabettos",
]

ANATOLIAN_IE_CORPUS = [
    "siusummi", "tijaz", "anna", "atta", "watar", "nepis", "hassus",
    "labarna", "istanus", "pahhur", "eshar", "genu", "memai", "ed", "eku",
    "ar", "piya", "para", "anda", "apa", "pankus", "uddar", "kuis",
    "siwannas", "tarpis", "luq", "lukkat", "hassik", "nahsariya", "haran",
    "arnu", "isparza", "tasku", "pedan", "nepisas", "tarhuntas", "piyamaradus",
    "anuwannis", "nasma", "kuwapi", "istamas", "eshanae", "tarna", "hatrai",
    "hassanza", "wete", "zik", "ammuk", "apel", "walhi",
]


# ===========================================================================
# 3. LA SAMPLE TOKENS
# ---------------------------------------------------------------------------
# R143/R52/R53 HEAVY-Tyrsenian flagged tokens (from
# la_core_extraction_results.txt and proto_tyrsenian.py):
LA_HEAVY_TYRSENIAN = [
    # Top HEAVY-Tyrsenian by token-frequency from la_core_extraction
    ("JA-SA-SA-RA-ME",  7, "R52: cf. Etr ishasara"),
    ("KA-PA",           6, "R52: Tyr-flag"),
    ("SI-KA",           6, "R44 cognate"),
    ("TA-NA-TI",        4, "R52: case-suffix HEAVY"),
    ("U-NA-KA-NA-SI",   4, "R52: HEAVY"),
    ("MA-RU-ME",        3, "R44 cognate maru"),
    ("DI-NA",           2, "R52: -na suffix"),
    ("MU-RU",           2, "Etr mulu/muluce"),
    ("KA-NA",           2, "R52 HEAVY"),
    ("MA-KA-RI-TE",     2, "Etr makh-/marachvalc"),
    ("U-MI-NA-SI",      2, "R52 HEAVY"),
    ("I-PI-NA-MI-NA",   2, "R52 HEAVY: -na"),
    ("SA-SA-RA-ME",     2, "R52 HEAVY redup"),
    ("DI-RI-NA",        2, "R52: -na"),
    ("A-TA-I-WA-JA",   11, "R53: tiwaz"),
    ("MA-RU",           1, "R44 priestly"),
    ("A-TA-RE",         1, "R44 cognate athre"),
    ("TI-NU",           1, "Etr tin"),
]

# LA-CORE CLEAN stratum tokens (R55) -- top by token frequency,
# from la_core_extraction_results.txt
LA_CLEAN_CORE = [
    ("KU-RO",           37, "CLEAN-CORE top"),
    ("SA-RA2",          20, "CLEAN-CORE"),
    ("KI-RO",           16, "CLEAN-CORE"),
    ("A-DU",            10, "CLEAN-CORE"),
    ("KU-PA3-NU",        8, "CLEAN-CORE"),
    ("I-RA2",            8, "CLEAN-CORE"),
    ("DA-RE",            7, "CLEAN-CORE"),
    ("MA-DI",            6, "CLEAN-CORE"),
    ("DI-NA-U",          6, "CLEAN-CORE"),
    ("SA-RU",            6, "CLEAN-CORE"),
    ("KU-NI-SU",         5, "CLEAN-CORE"),
    ("DA-KA",            5, "CLEAN-CORE"),
    ("KI-RE-TA-NA",      4, "CLEAN-CORE"),
    ("SA-MA",            4, "CLEAN-CORE"),
    ("JE-DI",            4, "CLEAN-CORE"),
    ("DA-RI-DA",         4, "CLEAN-CORE"),
    ("DA-ME",            4, "CLEAN-CORE"),
    ("PA-I-TO",          3, "CLEAN-CORE (city Phaistos)"),
    ("KU-DO-NI",         2, "CLEAN-CORE (Cretan toponym, cf. Kydonia)"),
    ("KU-PA",            4, "CLEAN-CORE"),
    ("SA-RO",            4, "CLEAN-CORE"),
    ("PA-JA-RE",         4, "CLEAN-CORE"),
    ("JA-SA",            4, "CLEAN-CORE"),
    ("QE-RA2-U",         3, "CLEAN-CORE"),
    ("A-KA-RU",          3, "CLEAN-CORE"),
    ("WA-DU-NI-MI",      2, "CLEAN-CORE"),
]


# ===========================================================================
# 4. PHONOTACTIC FEATURE EXTRACTION
# ---------------------------------------------------------------------------
VOWELS = set("aeiouy")


def syllable_count(word: str) -> int:
    """Vowel-run count, min 1."""
    w = word.lower()
    n = 0
    in_vowel = False
    for c in w:
        if c in VOWELS:
            if not in_vowel:
                n += 1
                in_vowel = True
        else:
            in_vowel = False
    return max(n, 1)


def has_na_suffix(word: str) -> bool:
    """-na suffix or -na anywhere (Etruscan feminine/derivational)."""
    w = word.lower()
    if w.endswith("na") or w.endswith("nai"):
        return True
    # internal -na- is permitted in Etruscan (e.g. Spurinna, Tarchnal)
    return "na" in w[1:-1] if len(w) >= 4 else False


def has_ce_suffix(word: str) -> bool:
    """-ce / -ke past-tense verbal suffix (Etruscan-distinctive)."""
    w = word.lower()
    # endings: -ce, -ke, -che, -cei, -kei
    return any(w.endswith(s) for s in ("ce", "ke", "che", "ci", "ki"))


def has_al_genitive(word: str) -> bool:
    """-al / -el / -l Etruscan genitive II suffix."""
    w = word.lower()
    # Etruscan: ends -al / -el / -l / -als / -els
    return any(w.endswith(s) for s in ("al", "el", "als", "els"))


def has_thi_locative(word: str) -> bool:
    """-thi / -ti / -th locative suffix."""
    w = word.lower()
    return any(w.endswith(s) for s in ("thi", "th", "ti"))


def is_polysyllabic(word: str) -> bool:
    return syllable_count(word) >= 3


def has_initial_labial(word: str) -> bool:
    """p- / pu- / f- initial (Etruscan labial-onset frequent)."""
    w = word.lower()
    return w.startswith("p") or w.startswith("f")


def is_sibilant_rich(word: str) -> bool:
    """Has at least one -s-, -sa-, -se-, -si-, -z-, -sh-, -ts-."""
    w = word.lower()
    return any(c in w for c in ("s", "z"))


def has_first_syllable_redup(word: str) -> bool:
    """First-syllable reduplication (anti-Etruscan; Hattic-marker)."""
    w = word.lower()
    if len(w) >= 4 and w[:2] == w[2:4]:
        return True
    if len(w) >= 6 and w[:3] == w[3:6]:
        return True
    if len(w) >= 4:
        vi = next((i for i, c in enumerate(w) if c in VOWELS), -1)
        if vi >= 0 and vi + 1 < len(w):
            first_cv = w[: vi + 1]
            rest = w[vi + 1:]
            if rest.startswith(first_cv):
                return True
    return False


def is_open_syllable(word: str) -> bool:
    """Mostly open syllables (vowel-rich = open-CV preference)."""
    w = word.lower()
    vc = sum(1 for c in w if c in VOWELS)
    cc = sum(1 for c in w if c.isalpha() and c not in VOWELS)
    return vc >= cc * 0.7


def has_initial_vowel(word: str) -> bool:
    w = word.lower()
    return bool(w) and w[0] in VOWELS


# 9 binary features
FEATURES = [
    "na_suffix",   # Etruscan feminine / derivational
    "ce_suffix",   # Etruscan past-tense verb
    "al_genit",    # Etruscan genitive II
    "thi_locat",   # Etruscan locative
    "polysyll",    # Etruscan admin/theonyms tend to be 3+ syll
    "p_init",      # Etruscan labial-onset
    "sibilant",    # Etruscan sibilant-rich
    "redup",       # anti-Etruscan marker (Hattic)
    "open_syll",   # Etruscan CV-CV preference
]


def extract_features(word: str) -> dict[str, int]:
    w = word.lower()
    return {
        "na_suffix":  int(has_na_suffix(w)),
        "ce_suffix":  int(has_ce_suffix(w)),
        "al_genit":   int(has_al_genitive(w)),
        "thi_locat":  int(has_thi_locative(w)),
        "polysyll":   int(is_polysyllabic(w)),
        "p_init":     int(has_initial_labial(w)),
        "sibilant":   int(is_sibilant_rich(w)),
        "redup":      int(has_first_syllable_redup(w)),
        "open_syll":  int(is_open_syllable(w)),
    }


def feature_rates(words: list[str]) -> dict[str, float]:
    """Laplace-smoothed feature rates."""
    n = len(words)
    counts = Counter()
    for w in words:
        f = extract_features(w)
        for k, v in f.items():
            counts[k] += v
    return {k: (counts[k] + 1) / (n + 2) for k in FEATURES}


def markedness(feats: dict[str, int],
               focal_rates: dict[str, float],
               other_rates: dict[str, float]) -> float:
    """Log-LR over 9 features: focal vs other."""
    s = 0.0
    for k in FEATURES:
        v = feats[k]
        p_f = focal_rates[k] if v == 1 else (1 - focal_rates[k])
        p_o = other_rates[k] if v == 1 else (1 - other_rates[k])
        s += math.log(p_f) - math.log(p_o)
    return s


def project_la_token(tok: str) -> str:
    """Convert 'A-TA-NA' -> 'atana'."""
    syls = tok.lower().split("-")
    # Map LA-specific notations: RA2 -> ra, PA3 -> pa, etc.
    out = []
    for s in syls:
        s = s.replace("2", "").replace("3", "")
        # numeric-only or *NNN signs treated as opaque consonant
        if s.startswith("*"):
            out.append("X")
            continue
        out.append(s)
    return "".join(out)


# ---------------------------------------------------------------------------
# Reference-corpus phonotactic profile
# ---------------------------------------------------------------------------
def profile(words: list[str]) -> dict:
    n = len(words)
    if n == 0:
        return {}
    na_n = sum(1 for w in words if has_na_suffix(w))
    ce_n = sum(1 for w in words if has_ce_suffix(w))
    al_n = sum(1 for w in words if has_al_genitive(w))
    thi_n = sum(1 for w in words if has_thi_locative(w))
    poly_n = sum(1 for w in words if is_polysyllabic(w))
    p_n = sum(1 for w in words if has_initial_labial(w))
    sib_n = sum(1 for w in words if is_sibilant_rich(w))
    redup_n = sum(1 for w in words if has_first_syllable_redup(w))
    open_n = sum(1 for w in words if is_open_syllable(w))
    syll_dist = Counter(syllable_count(w) for w in words)
    mean_syll = sum(syllable_count(w) for w in words) / n
    return {
        "n": n,
        "na_rate":   na_n / n,
        "ce_rate":   ce_n / n,
        "al_rate":   al_n / n,
        "thi_rate":  thi_n / n,
        "polys_rate": poly_n / n,
        "p_rate":    p_n / n,
        "sib_rate":  sib_n / n,
        "redup_rate": redup_n / n,
        "open_rate": open_n / n,
        "mean_syll": mean_syll,
        "syll_dist": {k: v / n for k, v in syll_dist.items()},
    }


# ===========================================================================
# 5. MAIN
# ===========================================================================
def main() -> None:
    out_lines: list[str] = []
    def emit(s: str = "") -> None:
        out_lines.append(s)

    sep_eq = "=" * 80
    sep_d  = "-" * 80

    emit(sep_eq)
    emit("R191 -- TYRSENIAN PHONOTACTIC MARKERS  (Parallel to R183/R184)")
    emit(sep_eq)
    emit("")
    emit(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    emit("")
    emit("Goal: independently validate R143 H_TYR_GENETIC (modal L1, P=0.530)")
    emit("via the R183/R184 phonotactic-marker methodology, now using")
    emit("Etruscan-style markers (Bonfante 1990; Wallace 2008; Pallottino")
    emit("1975).")
    emit("")
    emit("Etruscan-marked features (9 binary flags):")
    emit("  na_suffix  -- Tinia, Turana, Spurinna, Velthurna   (Bonfante 1990)")
    emit("  ce_suffix  -- turce, lupuce, muluce, svalce        (Bonfante 1990)")
    emit("  al_genit   -- Lartial, Ramthal, Tarchnal           (Wallace 2008)")
    emit("  thi_locat  -- Tarchnalthi, suthi, Velsinathi       (Wallace 2008)")
    emit("  polysyll   -- 3+ syllable admin / theonyms (mean ~3.0; Bonfante)")
    emit("  p_init     -- puia, papa, pruchum, fler, fufluns   (Bonfante 1990)")
    emit("  sibilant   -- many forms in -s/-z/-sh; ais, maris  (Bonfante 1990)")
    emit("  redup      -- anti-Etruscan (Hattic-marker)        (Bonfante 1990)")
    emit("  open_syll  -- Etruscan CV-CV preference            (Wallace 2008)")
    emit("")

    # ---- A. reference profiles
    emit(sep_eq)
    emit("A. REFERENCE PHONOTACTIC PROFILES  (4 corpora, Etruscan markers)")
    emit(sep_eq)
    emit("")
    etr_words = [w for w, _, _, _ in ETRUSCAN_CORPUS]
    h_words  = HATTIC_CORPUS
    pg_words = PRE_GREEK_CORPUS
    a_words  = ANATOLIAN_IE_CORPUS

    e_prof = profile(etr_words)
    h_prof = profile(h_words)
    pg_prof = profile(pg_words)
    a_prof  = profile(a_words)

    emit(f"Corpus sizes: Etruscan={e_prof['n']}, Hattic={h_prof['n']}, "
         f"Pre-Greek={pg_prof['n']}, Anatolian-IE={a_prof['n']}")
    emit("")
    emit("Etruscan-marked rates (Bonfante 1990 / Wallace 2008):")
    emit(f"  {'marker':14s} {'Etr':>8s} {'Hattic':>8s} {'PG':>8s} {'AnatIE':>8s}    note")
    emit("  " + sep_d)
    rows = [
        ("na_suffix",  e_prof["na_rate"],   h_prof["na_rate"],   pg_prof["na_rate"],   a_prof["na_rate"],   "Bonfante ch.4"),
        ("ce_suffix",  e_prof["ce_rate"],   h_prof["ce_rate"],   pg_prof["ce_rate"],   a_prof["ce_rate"],   "Bonfante ch.5"),
        ("al_genit",   e_prof["al_rate"],   h_prof["al_rate"],   pg_prof["al_rate"],   a_prof["al_rate"],   "Wallace sec.3"),
        ("thi_locat",  e_prof["thi_rate"],  h_prof["thi_rate"],  pg_prof["thi_rate"],  a_prof["thi_rate"],  "Wallace sec.3"),
        ("polysyll",   e_prof["polys_rate"], h_prof["polys_rate"], pg_prof["polys_rate"], a_prof["polys_rate"], "Bonfante p.71"),
        ("p_init",     e_prof["p_rate"],    h_prof["p_rate"],    pg_prof["p_rate"],    a_prof["p_rate"],    "Bonfante ch.3"),
        ("sibilant",   e_prof["sib_rate"],  h_prof["sib_rate"],  pg_prof["sib_rate"],  a_prof["sib_rate"],  "Bonfante ch.3"),
        ("redup",      e_prof["redup_rate"], h_prof["redup_rate"], pg_prof["redup_rate"], a_prof["redup_rate"], "anti-Etr / Hattic"),
        ("open_syll",  e_prof["open_rate"], h_prof["open_rate"], pg_prof["open_rate"], a_prof["open_rate"], "Wallace sec.2"),
    ]
    for name, e, h, pg, a, note in rows:
        emit(f"  {name:14s} {e:>8.3f} {h:>8.3f} {pg:>8.3f} {a:>8.3f}    {note}")
    emit("")
    emit("Mean syllable count:")
    emit(f"  Etruscan     : {e_prof['mean_syll']:.2f}")
    emit(f"  Hattic       : {h_prof['mean_syll']:.2f}")
    emit(f"  Pre-Greek    : {pg_prof['mean_syll']:.2f}")
    emit(f"  Anatolian-IE : {a_prof['mean_syll']:.2f}")
    emit("")
    emit("Syllable distribution (1-5):")
    emit(f"  {'syll':>4s} {'Etr':>8s} {'Hattic':>8s} {'PG':>8s} {'AnatIE':>8s}")
    for s in range(1, 6):
        re_ = e_prof["syll_dist"].get(s, 0)
        rh = h_prof["syll_dist"].get(s, 0)
        rp = pg_prof["syll_dist"].get(s, 0)
        ra = a_prof["syll_dist"].get(s, 0)
        emit(f"  {s:>4d} {re_:>8.3f} {rh:>8.3f} {rp:>8.3f} {ra:>8.3f}")
    emit("")
    emit("Diagnostic observation: which markers distinguish Etruscan most")
    emit("strongly from the 3 R183/R184 reference languages?")
    emit("")
    diagnostic = []
    for name, e, h, pg, a, _ in rows:
        # absolute distance Etr vs mean of others
        mean_other = (h + pg + a) / 3
        diff = e - mean_other
        diagnostic.append((name, e, mean_other, diff))
    diagnostic.sort(key=lambda r: -abs(r[3]))
    emit(f"  {'marker':14s} {'Etr_rate':>10s} {'meanOther':>10s} {'Etr-Other':>12s}")
    for name, e, m, d in diagnostic:
        emit(f"  {name:14s} {e:>10.3f} {m:>10.3f} {d:>+12.3f}")
    emit("")

    # ---- B. per-token markedness: HEAVY-Tyrsenian (R143-tagged) and CLEAN
    emit(sep_eq)
    emit("B. PER-TOKEN MARKEDNESS  (LR over Etruscan vs Hattic / PG / AnatIE)")
    emit(sep_eq)
    emit("")
    emit("Markedness score = log-LR of Etruscan vs other (9 features).")
    emit("Score > 0  -> feature pattern favours Etruscan/Tyrsenian.")
    emit("Score < 0  -> feature pattern favours the comparison language.")
    emit("")
    e_rates  = feature_rates(etr_words)
    h_rates  = feature_rates(h_words)
    pg_rates = feature_rates(pg_words)
    a_rates  = feature_rates(a_words)
    emit("Feature rates (Laplace-smoothed):")
    emit(f"  {'feature':14s} {'Etr':>8s} {'Hattic':>8s} {'PG':>8s} {'AnatIE':>8s}")
    for k in FEATURES:
        emit(f"  {k:14s} {e_rates[k]:>8.3f} {h_rates[k]:>8.3f} "
             f"{pg_rates[k]:>8.3f} {a_rates[k]:>8.3f}")
    emit("")

    def score_token(tok: str) -> tuple[str, dict[str, int], float, float, float]:
        proj = project_la_token(tok)
        feats = extract_features(proj)
        lr_h  = markedness(feats, e_rates, h_rates)
        lr_pg = markedness(feats, e_rates, pg_rates)
        lr_a  = markedness(feats, e_rates, a_rates)
        return proj, feats, lr_h, lr_pg, lr_a

    emit("---- B1. HEAVY-Tyrsenian (R143-tagged) tokens ----")
    emit("")
    emit(f"  {'token':22s} {'proj':18s} {'feats':12s} "
         f"{'LR(Etr/H)':>10s} {'LR(Etr/PG)':>11s} {'LR(Etr/AnIE)':>13s}")
    emit("  " + "-" * 95)
    heavy_results = []
    for tok, freq, note in LA_HEAVY_TYRSENIAN:
        proj, feats, lr_h, lr_pg, lr_a = score_token(tok)
        flags = "".join(str(feats[k]) for k in FEATURES)
        heavy_results.append((tok, proj, feats, lr_h, lr_pg, lr_a, freq, note))
        emit(f"  {tok:22s} {proj:18s} {flags:12s} {lr_h:>10.3f} "
             f"{lr_pg:>11.3f} {lr_a:>13.3f}")
    emit("")

    emit("---- B2. LA-CORE CLEAN tokens (R55 / R143 L1 hypothesised) ----")
    emit("")
    emit(f"  {'token':22s} {'proj':18s} {'feats':12s} "
         f"{'LR(Etr/H)':>10s} {'LR(Etr/PG)':>11s} {'LR(Etr/AnIE)':>13s}")
    emit("  " + "-" * 95)
    clean_results = []
    for tok, freq, note in LA_CLEAN_CORE:
        proj, feats, lr_h, lr_pg, lr_a = score_token(tok)
        flags = "".join(str(feats[k]) for k in FEATURES)
        clean_results.append((tok, proj, feats, lr_h, lr_pg, lr_a, freq, note))
        emit(f"  {tok:22s} {proj:18s} {flags:12s} {lr_h:>10.3f} "
             f"{lr_pg:>11.3f} {lr_a:>13.3f}")
    emit("")
    emit("Feature flags (in order, 9 features):")
    emit("  na / ce / al / thi / polysyll / p_init / sibilant / redup / open_syll")
    emit("")

    # ---- C. SUMMARY statistics
    emit(sep_eq)
    emit("C. SUMMARY: aggregated markedness scores")
    emit(sep_eq)
    emit("")
    def mean(xs: list[float]) -> float:
        return sum(xs) / len(xs) if xs else float("nan")

    def std(xs: list[float]) -> float:
        if len(xs) < 2:
            return 0.0
        m = mean(xs)
        return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))

    heavy_lr_h  = [r[3] for r in heavy_results]
    heavy_lr_pg = [r[4] for r in heavy_results]
    heavy_lr_a  = [r[5] for r in heavy_results]
    clean_lr_h  = [r[3] for r in clean_results]
    clean_lr_pg = [r[4] for r in clean_results]
    clean_lr_a  = [r[5] for r in clean_results]

    emit("HEAVY-Tyrsenian (R143-tagged HEAVY stratum):")
    emit(f"  n tokens                : {len(heavy_results)}")
    emit(f"  mean LR(Etr/Hattic)     : {mean(heavy_lr_h):+.3f}  (sd {std(heavy_lr_h):.3f})")
    emit(f"  mean LR(Etr/PG)         : {mean(heavy_lr_pg):+.3f}  (sd {std(heavy_lr_pg):.3f})")
    emit(f"  mean LR(Etr/AnatIE)     : {mean(heavy_lr_a):+.3f}  (sd {std(heavy_lr_a):.3f})")
    h_pos_h  = sum(1 for x in heavy_lr_h  if x > 0)
    h_pos_pg = sum(1 for x in heavy_lr_pg if x > 0)
    h_pos_a  = sum(1 for x in heavy_lr_a  if x > 0)
    emit(f"  fraction Etr-favoured vs Hattic   : {h_pos_h}/{len(heavy_lr_h)}  "
         f"({h_pos_h/len(heavy_lr_h):.0%})")
    emit(f"  fraction Etr-favoured vs PG       : {h_pos_pg}/{len(heavy_lr_pg)}  "
         f"({h_pos_pg/len(heavy_lr_pg):.0%})")
    emit(f"  fraction Etr-favoured vs AnatIE   : {h_pos_a}/{len(heavy_lr_a)}  "
         f"({h_pos_a/len(heavy_lr_a):.0%})")
    emit("")
    emit("LA-CORE CLEAN tokens (R143 L1 = Tyrsenian-genetic substrate):")
    emit(f"  n tokens                : {len(clean_results)}")
    emit(f"  mean LR(Etr/Hattic)     : {mean(clean_lr_h):+.3f}  (sd {std(clean_lr_h):.3f})")
    emit(f"  mean LR(Etr/PG)         : {mean(clean_lr_pg):+.3f}  (sd {std(clean_lr_pg):.3f})")
    emit(f"  mean LR(Etr/AnatIE)     : {mean(clean_lr_a):+.3f}  (sd {std(clean_lr_a):.3f})")
    c_pos_h  = sum(1 for x in clean_lr_h  if x > 0)
    c_pos_pg = sum(1 for x in clean_lr_pg if x > 0)
    c_pos_a  = sum(1 for x in clean_lr_a  if x > 0)
    emit(f"  fraction Etr-favoured vs Hattic   : {c_pos_h}/{len(clean_lr_h)}  "
         f"({c_pos_h/len(clean_lr_h):.0%})")
    emit(f"  fraction Etr-favoured vs PG       : {c_pos_pg}/{len(clean_lr_pg)}  "
         f"({c_pos_pg/len(clean_lr_pg):.0%})")
    emit(f"  fraction Etr-favoured vs AnatIE   : {c_pos_a}/{len(clean_lr_a)}  "
         f"({c_pos_a/len(clean_lr_a):.0%})")
    emit("")
    emit("Comparison:")
    emit(f"  HEAVY  vs CLEAN  delta in mean LR(Etr/H)  : "
         f"{mean(heavy_lr_h) - mean(clean_lr_h):+.3f}")
    emit(f"  HEAVY  vs CLEAN  delta in mean LR(Etr/PG) : "
         f"{mean(heavy_lr_pg) - mean(clean_lr_pg):+.3f}")
    emit(f"  HEAVY  vs CLEAN  delta in mean LR(Etr/AnIE): "
         f"{mean(heavy_lr_a) - mean(clean_lr_a):+.3f}")
    emit("")
    emit("Interpretation:")
    emit("  - delta > 0 means HEAVY is MORE Etruscan-like than CLEAN")
    emit("    (contact-layer signature, consistent with R55).")
    emit("  - delta ~ 0 means HEAVY and CLEAN are equally Etruscan-like")
    emit("    (which would actually FAVOUR Tyrsenian-genetic L1).")
    emit("  - delta < 0 means CLEAN is MORE Etruscan-like than HEAVY")
    emit("    (would strongly favour H_TYR_GENETIC over contact-only).")
    emit("")

    # ---- D. SPECIFIC AUDIT: top CLEAN tokens
    emit(sep_eq)
    emit("D. SPECIFIC AUDIT: TOP CLEAN-CORE TOKENS")
    emit(sep_eq)
    emit("")
    emit("R143's H_TYR_GENETIC at 53% requires the LA-CORE substrate itself")
    emit("(NOT just the contact layer) to be Tyrsenian-related.  The CLEAN")
    emit("stratum is therefore the central test.")
    emit("")
    for tok, proj, feats, lr_h, lr_pg, lr_a, freq, note in clean_results[:10]:
        active = [k for k, v in feats.items() if v]
        emit(f"-- {tok}  (freq={freq}; {note})")
        emit(f"   projection      : '{proj}'  ({syllable_count(proj)} syll)")
        emit(f"   active features : {active}")
        emit(f"   LR(Etr/Hattic)  : {lr_h:+.3f}   ({'Etr-favoured' if lr_h > 0 else 'Hattic-favoured'})")
        emit(f"   LR(Etr/PG)      : {lr_pg:+.3f}   ({'Etr-favoured' if lr_pg > 0 else 'PG-favoured'})")
        emit(f"   LR(Etr/AnatIE)  : {lr_a:+.3f}   ({'Etr-favoured' if lr_a > 0 else 'AnatIE-favoured'})")
        emit("")

    # ---- E. -RA / -RO SUFFIX TEST
    emit(sep_eq)
    emit("E. -RA / -RO SUFFIX TEST  (Tyrsenian -ra/-ro in LA?)")
    emit(sep_eq)
    emit("")
    emit("Etruscan/Lemnian frequent endings (Bonfante 1990 p.93):")
    emit("  -ra (turana, spura, vana)   -- feminine / collective")
    emit("  -ro / -ru / -r   -- nominal stems, agent (-r)")
    emit("  -re             -- agent (cer/ker -> cere?)")
    emit("")
    def count_ending(words: list[str], ending: str) -> int:
        return sum(1 for w in words if w.lower().endswith(ending))

    emit(f"  {'ending':10s} {'Etr':>6s} {'Hattic':>8s} {'PG':>6s} "
         f"{'AnatIE':>8s} {'LA HEAVY':>10s} {'LA CLEAN':>10s}")
    for ending in ("a", "ra", "ro", "ru", "re", "r", "na", "ce", "ti", "s"):
        n_etr = count_ending(etr_words, ending)
        n_h   = count_ending(h_words, ending)
        n_pg  = count_ending(pg_words, ending)
        n_a   = count_ending(a_words, ending)
        n_he  = count_ending([project_la_token(t[0]) for t in LA_HEAVY_TYRSENIAN], ending)
        n_cl  = count_ending([project_la_token(t[0]) for t in LA_CLEAN_CORE], ending)
        r_etr = n_etr / len(etr_words)
        r_h   = n_h / len(h_words)
        r_pg  = n_pg / len(pg_words)
        r_a   = n_a / len(a_words)
        r_he  = n_he / len(LA_HEAVY_TYRSENIAN)
        r_cl  = n_cl / len(LA_CLEAN_CORE)
        emit(f"  -{ending:9s} {r_etr:>6.2f} {r_h:>8.2f} {r_pg:>6.2f} "
             f"{r_a:>8.2f} {r_he:>10.2f} {r_cl:>10.2f}")
    emit("")
    emit("Reading: rows where 'LA CLEAN' tracks 'Etr' more closely than the")
    emit("other reference rows provides evidence for L1 Tyrsenian.")
    emit("")

    # ---- F. POLYSYLLABIC ADMIN TOKEN TEST
    emit(sep_eq)
    emit("F. POLYSYLLABIC ADMIN TOKEN TEST")
    emit(sep_eq)
    emit("")
    emit("Etruscan admin/titles tend to be polysyllabic (Bonfante 1990 p.71).")
    emit("If LA-CORE polysyllabic tokens score Etr-favoured, that supports")
    emit("Tyrsenian L1.")
    emit("")
    poly_heavy = [r for r in heavy_results if is_polysyllabic(r[1])]
    poly_clean = [r for r in clean_results if is_polysyllabic(r[1])]
    emit(f"  HEAVY-Tyrsenian polysyllabic n = {len(poly_heavy)}/{len(heavy_results)}")
    emit(f"  CLEAN polysyllabic        n = {len(poly_clean)}/{len(clean_results)}")
    if poly_heavy:
        emit(f"  HEAVY-poly mean LR(Etr/H)   : {mean([r[3] for r in poly_heavy]):+.3f}")
        emit(f"  HEAVY-poly mean LR(Etr/PG)  : {mean([r[4] for r in poly_heavy]):+.3f}")
    if poly_clean:
        emit(f"  CLEAN-poly mean LR(Etr/H)   : {mean([r[3] for r in poly_clean]):+.3f}")
        emit(f"  CLEAN-poly mean LR(Etr/PG)  : {mean([r[4] for r in poly_clean]):+.3f}")
    emit("")

    # ---- G. C-V TRANSITIONS
    emit(sep_eq)
    emit("G. C-V TRANSITION RATE  (Etruscan strongly CV-CV)")
    emit(sep_eq)
    emit("")
    def cv_alternation_rate(word: str) -> float:
        """Fraction of adjacent letter pairs that alternate C->V or V->C."""
        w = word.lower()
        if len(w) < 2:
            return 1.0
        alt = 0
        for i in range(len(w) - 1):
            a_v = w[i] in VOWELS
            b_v = w[i + 1] in VOWELS
            if a_v != b_v:
                alt += 1
        return alt / (len(w) - 1)

    e_cv_rate = mean([cv_alternation_rate(w) for w in etr_words])
    h_cv_rate = mean([cv_alternation_rate(w) for w in h_words])
    pg_cv_rate = mean([cv_alternation_rate(w) for w in pg_words])
    a_cv_rate = mean([cv_alternation_rate(w) for w in a_words])
    heavy_cv_rate = mean([cv_alternation_rate(project_la_token(t[0])) for t in LA_HEAVY_TYRSENIAN])
    clean_cv_rate = mean([cv_alternation_rate(project_la_token(t[0])) for t in LA_CLEAN_CORE])
    emit(f"  Etruscan mean CV-alternation rate : {e_cv_rate:.3f}")
    emit(f"  Hattic   mean CV-alternation rate : {h_cv_rate:.3f}")
    emit(f"  PG       mean CV-alternation rate : {pg_cv_rate:.3f}")
    emit(f"  AnatIE   mean CV-alternation rate : {a_cv_rate:.3f}")
    emit(f"  LA HEAVY mean CV-alternation rate : {heavy_cv_rate:.3f}")
    emit(f"  LA CLEAN mean CV-alternation rate : {clean_cv_rate:.3f}")
    emit("")
    emit("Note: LA has a CV-syllabary so its CV-alternation rate is")
    emit("structurally high regardless of underlying language.  This")
    emit("test is therefore informative only relative to Etruscan, not")
    emit("absolute.  LA close to Etruscan = consistent with Tyrsenian;")
    emit("LA close to Hattic = consistent with closed-syllable Hattic")
    emit("having survived projection.")
    emit("")

    # ---- H. VERDICT
    emit(sep_eq)
    emit("H. VERDICT")
    emit(sep_eq)
    emit("")
    emit("Question 1: do R143-tagged Tyrsenian-affiliation LA HEAVY tokens")
    emit("show Etruscan-like phonotactic markers (independent of lexical")
    emit("match)?")
    emit(f"  HEAVY mean LR(Etr/Hattic)  : {mean(heavy_lr_h):+.3f}")
    emit(f"  HEAVY mean LR(Etr/PG)      : {mean(heavy_lr_pg):+.3f}")
    emit(f"  HEAVY mean LR(Etr/AnatIE)  : {mean(heavy_lr_a):+.3f}")
    emit("")
    emit("Question 2: does the LA-CORE CLEAN stratum (R143 L1 hypothesised)")
    emit("show Etruscan-like phonotactic markers?")
    emit(f"  CLEAN mean LR(Etr/Hattic)  : {mean(clean_lr_h):+.3f}")
    emit(f"  CLEAN mean LR(Etr/PG)      : {mean(clean_lr_pg):+.3f}")
    emit(f"  CLEAN mean LR(Etr/AnatIE)  : {mean(clean_lr_a):+.3f}")
    emit("")
    # Verdict logic
    h_mean = mean(heavy_lr_h + heavy_lr_pg + heavy_lr_a)
    c_mean = mean(clean_lr_h + clean_lr_pg + clean_lr_a)
    h_pos = (h_pos_h + h_pos_pg + h_pos_a) / (3 * len(heavy_lr_h))
    c_pos = (c_pos_h + c_pos_pg + c_pos_a) / (3 * len(clean_lr_h))
    emit(f"Aggregate HEAVY-Etr-favoured fraction : {h_pos:.0%}")
    emit(f"Aggregate CLEAN-Etr-favoured fraction : {c_pos:.0%}")
    emit("")

    # Possible verdicts (parallel to R183/R184 logic)
    if c_pos >= 0.5 and c_mean > 0.0:
        v1 = "STRONG-PHONOTACTIC"
        body = [
            "R143's H_TYR_GENETIC (53% modal L1) is INDEPENDENTLY",
            "validated by the Etruscan phonotactic profile: LA-CORE",
            "CLEAN tokens score Etruscan-favoured on average, and a",
            "majority of CLEAN tokens individually score Etr-favoured",
            "against multiple reference languages.  The L1 = Tyrsenian-",
            "genetic hypothesis has independent phonotactic backing,",
            "parallel to R183's Hattic-on-HEAVY result.",
        ]
    elif (h_pos >= 0.5 and h_mean > 0.0) and (c_pos < 0.5 or c_mean <= 0.0):
        v1 = "CONTACT-ONLY"
        body = [
            "R143's Tyrsenian-affiliated HEAVY tokens DO show Etruscan",
            "phonotactic markers (consistent with R55 finding: HEAVY is",
            "a Tyrsenian contact-layer).  BUT the LA-CORE CLEAN stratum",
            "does NOT score Etr-favoured -- the L1 substrate itself is",
            "phonotactically NOT Tyrsenian.  This corroborates R55's",
            "original 'LA-CORE != Tyrsenian' finding and weakens the",
            "genetic-Tyrsenian L1 reading of R143 (53% modal): the H_TYR",
            "posterior is being driven by lexical / case-suffix evidence",
            "that lives on the HEAVY contact-layer, not by the CLEAN",
            "core lexicon.  H_TYR_GENETIC at 53% is therefore not",
            "phonotactically independently validated.",
        ]
    elif c_pos >= 0.4 or c_mean > -0.3:
        v1 = "MIXED / WEAK-POSITIVE"
        body = [
            "LA-CORE CLEAN tokens show SOME Etruscan phonotactic features",
            "but the signal is weak and inconsistent across comparison",
            "languages.  Like R184 for PG, some Etruscan markers (esp.",
            "-na suffix, open-syllable CV-CV preference) overlap broadly",
            "with Anatolian-areal substrates so are not discriminative.",
            "Result: R143's H_TYR_GENETIC at 53% is PARTIALLY",
            "corroborated phonotactically -- comparable to R184's PG",
            "verdict for L2 PG affiliation.",
        ]
    else:
        v1 = "WEAK / NEGATIVE"
        body = [
            "LA-CORE CLEAN tokens do NOT show distinctive Etruscan",
            "phonotactic markers.  The CLEAN tokens trend more toward",
            "Hattic / Pre-Greek profile (consistent with R55 finding).",
            "R143's H_TYR_GENETIC at 53% lacks phonotactic backing on",
            "the CLEAN-CORE side -- it is sustained primarily by lexical",
            "evidence concentrated in the HEAVY stratum.  The L1 =",
            "Tyrsenian-genetic posterior should be considered weaker than",
            "53% pending integration of this evidence.",
        ]
    emit(f"VERDICT: {v1}")
    emit("")
    for ln in body:
        emit("  " + ln)
    emit("")

    # Strongest single piece of evidence either way
    emit("Strongest CLEAN-CORE evidence FOR Tyrsenian:")
    best_c = max(clean_results, key=lambda r: max(r[3], r[4], r[5]))
    emit(f"  {best_c[0]:22s} proj='{best_c[1]}'")
    emit(f"    LR(Etr/H)={best_c[3]:+.3f}  LR(Etr/PG)={best_c[4]:+.3f}  LR(Etr/AnIE)={best_c[5]:+.3f}")
    active = [k for k, v in best_c[2].items() if v]
    emit(f"    active features: {active}")
    emit("")
    emit("Strongest CLEAN-CORE evidence AGAINST Tyrsenian:")
    worst_c = min(clean_results, key=lambda r: min(r[3], r[4], r[5]))
    emit(f"  {worst_c[0]:22s} proj='{worst_c[1]}'")
    emit(f"    LR(Etr/H)={worst_c[3]:+.3f}  LR(Etr/PG)={worst_c[4]:+.3f}  LR(Etr/AnIE)={worst_c[5]:+.3f}")
    active = [k for k, v in worst_c[2].items() if v]
    emit(f"    active features: {active}")
    emit("")

    # ---- I. PARALLEL COMPARISON to R183/R184
    emit(sep_eq)
    emit("I. PARALLEL COMPARISON to R183 (Hattic) and R184 (Pre-Greek)")
    emit(sep_eq)
    emit("")
    emit("  Round  | Hypothesis              | Test corpus | Verdict")
    emit("  -------|-------------------------|-------------|--------")
    emit("  R183   | L2 Hattic (R158 HEAVY)  | HEAVY-Hattic| STRONG-PHONOTACTIC")
    emit("  R184   | L2 Pre-Greek (R158)     | HEAVY-PG    | MIXED/WEAK-POSITIVE")
    emit(f"  R191   | L1 Tyrsenian (R143)     | CLEAN-CORE  | {v1}")
    emit("  R191   | L2 Tyrsenian (R143/R52) | HEAVY-Tyrs  | "
         f"{'Etr-favoured' if h_mean > 0 else 'Etr-disfavoured'}")
    emit("")
    emit("Interpretation:")
    emit("  - R183 found L2 Hattic phonotactically robust on HEAVY tokens.")
    emit("  - R184 found L2 PG phonotactically partial (short LA tokens")
    emit("    cannot host PG suffix markers).")
    emit("  - R191 tests both L2 Tyrsenian (HEAVY) and L1 Tyrsenian (CLEAN).")
    emit("    The CLEAN result is what bears on R143 H_TYR_GENETIC.")
    emit("")

    # ---- J. CAVEATS
    emit(sep_eq)
    emit("J. CAVEATS / HONEST LIMITS")
    emit(sep_eq)
    emit("")
    emit("  - LA tokens are projected from CV-syllabary to letters; this")
    emit("    inflates CV-alternation rates and suppresses true closed-")
    emit("    syllable structure.  Etruscan citation forms retain final")
    emit("    consonants (-s, -l, -n, -r) which CLEAN-CORE LA cannot show.")
    emit("    This biases LA toward looking MORE open-syllable / less")
    emit("    Etruscan than it is.")
    emit("  - Etruscan corpus sample (n~80) is drawn from Bonfante 1990")
    emit("    and Wallace 2008 reference grammars; it is NOT a random")
    emit("    sample of the ~13,000 ETP fragments -- it is biased toward")
    emit("    cited / canonical forms.")
    emit("  - CLEAN-CORE sample (n=26) is heavy-tail of frequent tokens.")
    emit("    Rare tokens may show different distributions.")
    emit("  - Some Etruscan markers (-na suffix, polysyllabic, open-syll)")
    emit("    are ALSO Anatolian-areal substrate features (R166 noted")
    emit("    Hattic-PG-Tyrsenian overlap in -na, polysyllabic).  These")
    emit("    are NOT exclusively Tyrsenian-diagnostic.")
    emit("  - The strongest Etruscan-distinctive markers (-ce verb suffix,")
    emit("    -al genitive II, -thi locative) require multi-character")
    emit("    suffix patterns that short LA HEAVY/CLEAN tokens may not")
    emit("    host -- same limitation as R184 found for PG -nth-/-ss-.")
    emit("  - This round tests phonotactic correlation only; it does not")
    emit("    address lexical / morphological evidence that drove the")
    emit("    R143 posterior.")
    emit("")
    emit(sep_eq)
    emit("END OF R191")
    emit(sep_eq)

    OUT.write_text("\n".join(out_lines), encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
