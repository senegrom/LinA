"""
R183 -- HATTIC PHONOTACTIC MARKERS: INDEPENDENT VALIDATION OF R158
=================================================================

Question
--------
R158's fair Bayesian update assigned 3 LA HEAVY families to a Hattic
affiliation: SA-SA-RA (phon=0.907), TA-NA-RA-TE-U-TI-NU (phon=0.764),
and KA-NA (phon=0.721).  Those assignments were made on the basis of
LEXICAL (form-meaning) match to Soysal 2004 / Klinger 1996 entries.

This round asks a fresh, INDEPENDENT question: do those same LA
tokens also carry the *phonotactic* markers of Hattic, as opposed
to Pre-Greek or Anatolian-IE (Hittite / Luwian) phonotactic profiles?

If R158's Hattic assignments are real, we expect:
  - reduplication (Hattic likes redup: estan/estan-, tawananna, etc.)
  - ta-/te-/un-/wa- prefix preference
  - KW-/KU- onset over plain K-
  - greater closed-syllable / VC-VCV preference vs PG CV-CV
  - long disyllabic-stem morphotype

If the phonotactic signature is absent, the R158 lexical assignment
remains technically possible but loses independent corroboration.

This is the central test of R183: do R158's 3 Hattic-tagged families
*phonotactically* look Hattic, or do they merely lexically match by
coincidence?

Sources
-------
  Soysal, O. 2004.  Hattischer Wortschatz in hethitischer
    Textuberlieferung.  Leiden: Brill.  [HWHT]
  Klinger, J. 1996.  Untersuchungen zur Rekonstruktion der
    hattischen Kultschicht.  StBoT 37.  Wiesbaden.
  Goedegebuure, P. 2010 / 2020.  Hattic alignment & morphology.
  Kassian, A. 2010.  Hattic as Sino-Caucasian.
  Beekes, R. 2010.  Etymological Dictionary of Greek (Pre-Greek
    Appendix on phonotactics).
  Younger, J.G.  Linear A Texts in Phonetic Transcription.

Inputs (read-only)
------------------
  E:/OneDrive/Coding/LinA/analysis/hattic_deep.py  (re-used HATTIC list)
  E:/OneDrive/Coding/LinA/analysis/r158_final_fair_bayesian_results.txt
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output
------
  E:/OneDrive/Coding/LinA/analysis/r183_hattic_phonotactic_markers_results.txt

Stdlib only.
"""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

OUT = Path("E:/OneDrive/Coding/LinA/analysis/r183_hattic_phonotactic_markers_results.txt")
ROOT = Path("E:/OneDrive/Coding/LinA")


# ---------------------------------------------------------------------------
# 1. HATTIC CORPUS  (~60 attested + plausibly attested items)
# ---------------------------------------------------------------------------
# Mirrors the citation forms used in hattic_deep.py (Soysal 2004 +
# Klinger 1996 + Wiktionary Hattic + Goedegebuure 2010/2020).  Each
# entry is (Hattic citation, gloss, [LA-projection candidates], source).
# We use the citation form (not the LA-projection) for the phonotactic
# profile, because the profile must be of HATTIC ITSELF, not of its
# projection into the LA syllabary.
# ---------------------------------------------------------------------------
HATTIC_CORPUS = [
    # DIVINE / CULT (Soysal HWHT s.v.)
    ("estan",        "Sun-goddess; throne; day",        "Soysal HWHT"),
    ("hanwasuit",    "throne goddess",                  "Klinger 1996"),
    ("halmasuit",    "deified throne",                  "Klinger 1996"),
    ("siu",          "god, deity, light",               "Soysal HWHT"),
    ("siwannas",     "god (Hitt-Hattic)",               "Soysal HWHT"),
    ("kasku",        "moon-god",                        "Soysal HWHT"),
    ("furusemu",     "sun-goddess of earth",            "Klinger 1996"),
    ("kattahzipuri", "queen of chthonic",               "Soysal HWHT"),
    ("telipinu",     "vegetation god",                  "Soysal HWHT"),
    ("wur",          "earth, land",                     "Soysal HWHT"),
    ("wasezzili",    "tutelary god",                    "Soysal HWHT"),
    ("zinar",        "lyre",                            "Soysal HWHT"),
    ("hapalki",      "iron",                            "Soysal HWHT"),
    ("hattus",       "ethnonym/city Hattusa",           "Klinger 1996"),
    ("nerik",        "city / cult-site",                "Klinger 1996"),
    ("kammama",      "fate / cosmic order",             "Klinger 1996"),
    # ROYAL / SOCIAL TITLES
    ("tabarna",      "king (royal title, masc.)",       "Soysal HWHT"),
    ("tawananna",    "queen (royal title, fem.)",       "Soysal HWHT"),
    ("katte",        "king",                            "Soysal HWHT"),
    ("kattah",       "queen",                           "Soysal HWHT"),
    ("hassu",        "king (alt.)",                     "Soysal HWHT"),
    ("isha",         "lord/lady (root)",                "Soysal HWHT"),
    ("ishasara",     "lady",                            "Soysal HWHT"),
    ("antuhsu",      "human, person",                   "Soysal HWHT"),
    ("dakkihhi",     "elder, old man",                  "Soysal HWHT"),
    # KINSHIP
    ("huhha",        "grandfather, ancestor",           "Soysal HWHT"),
    ("hannah",       "grandmother",                     "Soysal HWHT"),
    ("attas",        "father",                          "Soysal HWHT"),
    ("annas",        "mother",                          "Soysal HWHT"),
    ("nimhut",       "woman",                           "Wiktionary"),
    ("pinu",         "child",                           "Soysal HWHT"),
    # BODY / SOMATIC
    ("pala",         "mouth, language, speech",         "Soysal HWHT"),
    ("kas",          "head",                            "Soysal HWHT"),
    ("kapap",        "foot",                            "Soysal HWHT"),
    ("kut",          "soul, spirit",                    "Soysal HWHT"),
    # NATURE / ELEMENTS
    ("lele",         "lake / pool (redup.)",            "Kassian 2010"),
    ("kal",          "stone",                           "Soysal HWHT"),
    ("luh",          "fire (light)",                    "Soysal HWHT"),
    ("han",          "sea",                             "Wiktionary"),
    ("yam",          "tree",                            "Wiktionary"),
    ("hap",          "river",                           "Soysal HWHT"),
    # AGRICULTURE / SUBSISTENCE
    ("seppit",       "wheat, grain",                    "Soysal HWHT"),
    ("uns",          "barley?",                         "Soysal HWHT"),
    ("happa",        "smoke / vapour",                  "Soysal HWHT"),
    ("seppi",        "drink offering",                  "Soysal HWHT"),
    # VERBS
    ("ahha",         "to take",                         "Goedegebuure 2010"),
    ("tahkun",       "to set fire",                     "Goedegebuure 2010"),
    ("teshhanu",     "to dream",                        "Soysal HWHT"),
    # ABSTRACT
    ("arnas",        "tax / tribute",                   "Soysal HWHT"),
    ("haz",          "scribe, writing",                 "Soysal HWHT"),
    ("hapalku",      "cup, drinking-vessel",            "Soysal HWHT"),
    # NUMBERS / QUANTIFIERS
    ("teq",          "great, big",                      "Soysal HWHT"),
    ("zilat",        "small",                           "Soysal HWHT"),
    ("zikam",        "many, much",                      "Soysal HWHT"),
    # LOCATION
    ("kup",          "above",                           "Soysal HWHT"),
    ("kat",          "down, below",                     "Soysal HWHT"),
    ("pin",          "in, into",                        "Soysal HWHT"),
    # GRAMMATICAL PARTICLES (well attested prefixes in cult tablets)
    ("tashap",       "deer (cult animal)",              "Klinger 1996"),
    ("watarwi",      "river-deity",                     "Klinger 1996"),
    ("tetekuzzi",    "name of a divine attendant",      "Klinger 1996"),
    ("unhuya",       "cult-ritual term",                "Klinger 1996"),
    ("wapuruhwiti",  "ritual vessel",                   "Klinger 1996"),
]


# ---------------------------------------------------------------------------
# 2. PRE-GREEK CORPUS  (~50 well-known Pre-Greek substrate items)
# ---------------------------------------------------------------------------
# Beekes' Pre-Greek substrate vocabulary (Beekes 2010 Appendix +
# Furnee 1972).  Used to build a comparative phonotactic profile.
# ---------------------------------------------------------------------------
PRE_GREEK_CORPUS = [
    # toponyms / place-elements
    ("knossos",       "city in Crete",                  "Beekes 2010"),
    ("athenai",       "city Athens",                    "Beekes 2010"),
    ("korinthos",     "city Corinth",                   "Beekes 2010"),
    ("parnassos",     "mountain",                       "Beekes 2010"),
    ("hymettos",      "mountain",                       "Beekes 2010"),
    ("zakynthos",     "island",                         "Beekes 2010"),
    ("amnisos",       "Cretan port",                    "Beekes 2010"),
    ("amorgos",       "Cycladic island",                "Beekes 2010"),
    ("tylissos",      "Cretan town",                    "Beekes 2010"),
    ("phaistos",      "Cretan city",                    "Beekes 2010"),
    ("ialysos",       "Rhodian city",                   "Beekes 2010"),
    ("lindos",        "Rhodian city",                   "Beekes 2010"),
    ("ilios",         "Troy",                           "Beekes 2010"),
    ("messene",       "Peloponnesian city",             "Beekes 2010"),
    ("mykenai",       "Mycenae",                        "Beekes 2010"),
    # divinities / theonyms
    ("athena",        "goddess",                        "Beekes 2010"),
    ("apollon",       "god",                            "Beekes 2010"),
    ("artemis",       "goddess",                        "Beekes 2010"),
    ("dionysos",      "god",                            "Beekes 2010"),
    ("hermes",        "god",                            "Beekes 2010"),
    ("hephaistos",    "god",                            "Beekes 2010"),
    ("aphrodite",     "goddess",                        "Beekes 2010"),
    ("danae",         "heroine",                        "Beekes 2010"),
    ("herakles",      "hero",                           "Beekes 2010"),
    ("minos",         "Cretan king",                    "Beekes 2010"),
    ("rhadamanthys",  "Cretan judge",                   "Beekes 2010"),
    # PG appellatives
    ("labyrinthos",   "labyrinth",                      "Beekes 2010"),
    ("kybernetes",    "helmsman",                       "Beekes 2010"),
    ("thalassa",      "sea",                            "Beekes 2010"),
    ("kithara",       "lyre",                           "Beekes 2010"),
    ("plinthos",      "brick",                          "Beekes 2010"),
    ("hyakinthos",    "flower",                         "Beekes 2010"),
    ("kissos",        "ivy",                            "Beekes 2010"),
    ("kyparissos",    "cypress",                        "Beekes 2010"),
    ("narkissos",     "narcissus",                      "Beekes 2010"),
    ("asaminthos",    "bath-tub",                       "Beekes 2010"),
    ("olynthos",      "fig",                            "Beekes 2010"),
    ("erebinthos",    "chickpea",                       "Beekes 2010"),
    ("terebinthos",   "terebinth-tree",                 "Beekes 2010"),
    ("akanthos",      "thorny plant",                   "Beekes 2010"),
    ("aspalathos",    "spiny shrub",                    "Beekes 2010"),
    ("balanos",       "acorn",                          "Beekes 2010"),
    ("kolophon",      "summit",                         "Beekes 2010"),
    ("damar",         "wife/spouse",                    "Furnee 1972"),
    ("damater",       "Demeter (PG element)",           "Beekes 2010"),
    ("tyrannos",      "ruler",                          "Beekes 2010"),
    ("basileus",      "king",                           "Beekes 2010"),
    ("thalamos",      "chamber",                        "Beekes 2010"),
    ("dapis",         "carpet",                         "Beekes 2010"),
    ("kithon",        "tunic",                          "Beekes 2010"),
    ("sandalon",      "sandal",                         "Beekes 2010"),
    ("nekys",         "corpse",                         "Beekes 2010"),
]


# ---------------------------------------------------------------------------
# 3. ANATOLIAN-IE CORPUS  (Hittite, ~50 items; Luwian peppered in)
# ---------------------------------------------------------------------------
# Hittite / Luwian inherited-IE vocabulary, used as a third comparison
# point.  Sources: Kloekhorst 2008 (HittEDic), Melchert 1994.
# ---------------------------------------------------------------------------
ANATOLIAN_IE_CORPUS = [
    ("siusummi",     "our god",                         "Kloekhorst 2008"),
    ("tijaz",        "to take",                         "Kloekhorst 2008"),
    ("anna",         "mother",                          "Kloekhorst 2008"),
    ("atta",         "father",                          "Kloekhorst 2008"),
    ("watar",        "water",                           "Kloekhorst 2008"),
    ("nepis",        "heaven",                          "Kloekhorst 2008"),
    ("hassus",       "king (IE-prob)",                  "Melchert 1994"),
    ("labarna",      "royal title",                     "Kloekhorst 2008"),
    ("istanus",      "sun-god",                         "Kloekhorst 2008"),
    ("pahhur",       "fire",                            "Kloekhorst 2008"),
    ("eshar",        "blood",                           "Kloekhorst 2008"),
    ("genu",         "knee",                            "Kloekhorst 2008"),
    ("memai",        "to speak",                        "Kloekhorst 2008"),
    ("ed",           "to eat",                          "Kloekhorst 2008"),
    ("eku",          "to drink",                        "Kloekhorst 2008"),
    ("ar",           "to go",                           "Kloekhorst 2008"),
    ("piya",         "to give",                         "Kloekhorst 2008"),
    ("para",         "forth",                           "Kloekhorst 2008"),
    ("anda",         "in, into",                        "Kloekhorst 2008"),
    ("apa",          "back, from",                      "Kloekhorst 2008"),
    ("pankus",       "all, total",                      "Kloekhorst 2008"),
    ("uddar",        "word",                            "Kloekhorst 2008"),
    ("kuis",         "who",                             "Kloekhorst 2008"),
    ("siwannas",     "god",                             "Melchert 1994"),
    ("tarpis",       "demon",                           "Kloekhorst 2008"),
    ("luq",          "to shine",                        "Kloekhorst 2008"),
    ("lukkat",       "morning",                         "Kloekhorst 2008"),
    ("hassik",       "to satisfy",                      "Kloekhorst 2008"),
    ("nahsariya",    "to fear",                         "Kloekhorst 2008"),
    ("haran",        "eagle",                           "Kloekhorst 2008"),
    ("arnu",         "to bring",                        "Kloekhorst 2008"),
    ("isparza",      "to escape",                       "Kloekhorst 2008"),
    ("tasku",        "tribute",                         "Kloekhorst 2008"),
    ("pedan",        "place",                           "Kloekhorst 2008"),
    ("nepisas",      "of heaven",                       "Kloekhorst 2008"),
    ("tarhuntas",    "storm-god (Luw)",                 "Melchert 1994"),
    ("piyamaradus",  "PN (Luw)",                        "Melchert 1994"),
    ("anuwannis",    "ancestor",                        "Kloekhorst 2008"),
    ("nasma",        "or",                              "Kloekhorst 2008"),
    ("kuwapi",       "where",                           "Kloekhorst 2008"),
    ("istamas",      "to hear",                         "Kloekhorst 2008"),
    ("eshanae",      "to sit",                          "Kloekhorst 2008"),
    ("tarna",        "to release",                      "Kloekhorst 2008"),
    ("hatrai",       "to write/send",                   "Kloekhorst 2008"),
    ("hassanza",     "born one",                        "Kloekhorst 2008"),
    ("wete",         "to build",                        "Kloekhorst 2008"),
    ("zik",          "you",                             "Kloekhorst 2008"),
    ("ammuk",        "I/me",                            "Kloekhorst 2008"),
    ("apel",         "his/hers",                        "Kloekhorst 2008"),
    ("walhi",        "wine-drink",                      "Kloekhorst 2008"),
]


# ---------------------------------------------------------------------------
# 4. LA HEAVY families per R158 classification
# ---------------------------------------------------------------------------
# R158 winners (corrected pool, uniform-over-6 prior; see R158 results
# section I).  We use the Hattic/Hittite/PG/Sumerian/Luwian tags to
# stratify the LA tokens.
# ---------------------------------------------------------------------------
LA_HEAVY_R158 = {
    "Hattic": [
        ("SA-SA-RA",                "0.907", "R158: ishasara/wassara"),
        ("TA-NA-RA-TE-U-TI-NU",     "0.764", "R158: Hattic-unique"),
        ("KA-NA",                   "0.721", "R158: tied with Luwian+Sumerian"),
    ],
    "Hittite": [
        ("SE-KA-NA-SI",             "0.750", "R158: Hittite winner"),
        ("TA-NU-MU-TI",             "0.733", "R158: tied Luwian"),
        ("SI-RU-TE",                "0.667", "R158: Hittite winner"),
    ],
    "Pre-Greek": [
        ("DI-KI-TE",                "0.930", "R158: dikte"),
        ("A-TA-NA",                 "0.870", "R158: athana"),
    ],
    "Sumerian": [
        ("SI-RU",                   "0.783", "R158: Sumerian"),
        ("MA-RU",                   "0.713", "R158: Sumerian"),
        ("MU-RU",                   "0.713", "R158: Sumerian"),
        ("TA-NU-NI-KI-NA",          "0.688", "R158: Sumerian (Anatolian-areal)"),
    ],
    "Luwian": [
        ("A-TA-I-WA-JA",            "0.696", "R158: tiwaza"),
    ],
}


# ===========================================================================
# 5. PHONOTACTIC PROFILE EXTRACTION
# ---------------------------------------------------------------------------
# A phonotactic profile for a corpus of citation forms is the joint of:
#   (a) prefix frequency: count of words starting with ta-/te-/un-/wa-/...
#   (b) onset class:      first-consonant class (e.g. k-, kw-/ku-, s-/z-,
#                         t-/d-, p-/b-, vowel-initial, etc.)
#   (c) syllable count:   syllable-count distribution
#   (d) reduplication:    fraction of words with first-syllable redup
#   (e) closed-syllable preference: VC vs CV preference per syllable
#   (f) gemination:       fraction with -CC- gemination of resonants /
#                         stops (Hattic shows lots of -nn-, -tt-)
# ---------------------------------------------------------------------------
# Onset-classification rules: lower-cased citation form, vowel-initial
# detected by leading [aeiouy]; aspirated 'h' counts as h-onset (Hattic
# is famous for word-initial /h/, e.g. hapalki, hattus, halmasuit).
# Hittite, by contrast, has many word-initial vowels (anda, apa, ed, etc.)
# Pre-Greek has the famous LABIO-VELAR markers and L/R alternation.
# ---------------------------------------------------------------------------

VOWELS = set("aeiouy")
HATTIC_PREFIXES = ("ta", "te", "un", "wa", "ha", "wu")
PG_PREFIXES = ("a", "e", "i", "o", "u", "ky", "ka", "kn", "ko")  # PG often vowel/k-initial

def syllable_count(word: str) -> int:
    """Naive vowel-cluster count (count of vowel runs)."""
    word = word.lower()
    n = 0
    in_vowel = False
    for c in word:
        if c in VOWELS:
            if not in_vowel:
                n += 1
                in_vowel = True
        else:
            in_vowel = False
    return max(n, 1)


def onset_class(word: str) -> str:
    """Coarse onset class of a citation form."""
    w = word.lower()
    if not w:
        return "OTHER"
    c = w[0]
    if c in VOWELS:
        return "V_init"  # vowel-initial
    if c == "h":
        return "H_init"  # h- (Hattic-typical)
    if c == "k":
        # check for labiovelar via following u/w
        if len(w) > 1 and w[1] in ("u", "w"):
            return "KW_init"
        return "K_init"
    if c == "t":
        if len(w) > 1 and w[1] in ("a", "e"):
            return "TA_TE_init"  # ta-/te- prefix-like
        return "T_init"
    if c == "p":
        return "P_init"
    if c == "s" or c == "z":
        return "S_init"
    if c == "m":
        return "M_init"
    if c == "n":
        return "N_init"
    if c == "l":
        return "L_init"
    if c == "r":
        return "R_init"
    if c == "w":
        return "W_init"  # wa-/wu- prefix-like
    if c == "y" or c == "j":
        return "Y_init"
    return "OTHER"


def has_prefix(word: str, prefix: str) -> bool:
    return word.lower().startswith(prefix)


def has_first_syllable_redup(word: str) -> bool:
    """Detect first-syllable reduplication (e.g. lele, mama, sasara)."""
    w = word.lower()
    # Try 2-letter redup: lele, kaka
    if len(w) >= 4 and w[:2] == w[2:4]:
        return True
    # Try 3-letter redup: sasa(ra), tata(na)
    if len(w) >= 6 and w[:3] == w[3:6]:
        return True
    # Try CV-CV redup where CV is identical onset+vowel
    if len(w) >= 4:
        # find first vowel index
        vi = next((i for i, c in enumerate(w) if c in VOWELS), -1)
        if vi >= 0 and vi + 1 < len(w):
            first_cv = w[: vi + 1]
            rest = w[vi + 1 :]
            if rest.startswith(first_cv):
                return True
    return False


def has_gemination(word: str) -> bool:
    """Word has at least one geminated consonant."""
    w = word.lower()
    for i in range(len(w) - 1):
        if w[i] == w[i + 1] and w[i] not in VOWELS:
            return True
    return False


def has_closed_first_syllable(word: str) -> bool:
    """First syllable ends in a consonant (Hattic-marked)."""
    w = word.lower()
    if len(w) < 2:
        return False
    if w[0] not in VOWELS:
        # consonant-initial: closed first syll = CVC- = w[0]C w[1]V w[2]C
        if len(w) >= 3 and w[1] in VOWELS and w[2] not in VOWELS:
            return True
        return False
    # vowel-initial: closed = V w[1]C
    if len(w) >= 2 and w[1] not in VOWELS:
        return True
    return False


def profile(corpus: list[tuple[str, str, str]]) -> dict:
    n = len(corpus)
    prefs = Counter()
    onsets = Counter()
    syll_counts = Counter()
    redup = 0
    gem = 0
    closed = 0
    for citation, _, _ in corpus:
        w = citation.lower()
        for p in HATTIC_PREFIXES:
            if has_prefix(w, p):
                prefs[p] += 1
                break
        onsets[onset_class(w)] += 1
        syll_counts[syllable_count(w)] += 1
        if has_first_syllable_redup(w):
            redup += 1
        if has_gemination(w):
            gem += 1
        if has_closed_first_syllable(w):
            closed += 1
    return {
        "n": n,
        "prefixes": {k: v / n for k, v in prefs.items()},
        "prefix_total": sum(prefs.values()) / n,
        "onsets": {k: v / n for k, v in onsets.items()},
        "syll_counts": {k: v / n for k, v in syll_counts.items()},
        "redup_rate": redup / n,
        "gem_rate": gem / n,
        "closed_first_rate": closed / n,
    }


# ---------------------------------------------------------------------------
# 6. LA-FORM PROJECTION:  reverse-project a LA dash-token to a stem string
# ---------------------------------------------------------------------------
# An LA token like "TA-NA-RA-TE-U-TI-NU" is a CV-syllabary spelling.  We
# project it to a "Hattic-style" Latin-letter rendering: concatenated
# lowercase letters, vowels preserved (e.g. tanaratiu/tinu).  This is
# the most direct way to apply the same phonotactic detectors to an LA
# token as to the reference corpora.
# ---------------------------------------------------------------------------
def project_la_token(tok: str) -> str:
    """Convert 'TA-NA-RA-TE-U-TI-NU' -> 'tanaratutinu' (concatenated lc)."""
    syls = tok.lower().split("-")
    return "".join(syls)


# ---------------------------------------------------------------------------
# 7. MARKEDNESS / LIKELIHOOD-RATIO ANALYSIS
# ---------------------------------------------------------------------------
# For each LA HEAVY token, compute a "Hattic markedness score" =
# log P(features | Hattic-profile) - log P(features | PG-profile)
# Use 5 binary features for parsimony (small corpora):
#   f1 = ta-/te- prefix
#   f2 = un- or wa- prefix
#   f3 = reduplication (first-syllable)
#   f4 = closed first syllable
#   f5 = h-onset (Hattic-typical) -- but LA has no h- so this maps to V-init
# ---------------------------------------------------------------------------
FEATURES = ["ta_te_pref", "un_wa_pref", "redup", "closed_first", "h_or_v_init"]


def extract_features(word: str) -> dict[str, int]:
    w = word.lower()
    return {
        "ta_te_pref": int(has_prefix(w, "ta") or has_prefix(w, "te")),
        "un_wa_pref": int(has_prefix(w, "un") or has_prefix(w, "wa")),
        "redup":      int(has_first_syllable_redup(w)),
        "closed_first": int(has_closed_first_syllable(w)),
        "h_or_v_init": int(onset_class(w) in ("H_init", "V_init")),
    }


def feature_rates(corpus: list[tuple[str, str, str]]) -> dict[str, float]:
    n = len(corpus)
    counts = Counter()
    for citation, _, _ in corpus:
        f = extract_features(citation)
        for k, v in f.items():
            counts[k] += v
    # Laplace-smoothed: (c+1)/(n+2)
    return {k: (counts[k] + 1) / (n + 2) for k in FEATURES}


def markedness(token_features: dict[str, int],
               hattic_rates: dict[str, float],
               other_rates: dict[str, float]) -> float:
    """Log-likelihood-ratio (sum over 5 features) of Hattic vs Other."""
    s = 0.0
    for k in FEATURES:
        v = token_features[k]
        p_h = hattic_rates[k] if v == 1 else (1 - hattic_rates[k])
        p_o = other_rates[k]  if v == 1 else (1 - other_rates[k])
        s += math.log(p_h) - math.log(p_o)
    return s


# ---------------------------------------------------------------------------
# 8. MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    def emit(s: str = "") -> None:
        lines.append(s)
    sep_eq = "=" * 80
    sep_dash = "-" * 80

    emit(sep_eq)
    emit("R183 -- HATTIC PHONOTACTIC MARKERS  (Independent validation of R158)")
    emit(sep_eq)
    emit("")
    emit(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    emit("")
    emit("Goal: test whether R158's Hattic-tagged LA HEAVY families")
    emit("(SA-SA-RA, TA-NA-RA-TE-U-TI-NU, KA-NA) carry HATTIC phonotactic")
    emit("markers independent of lexical match.  If so, R158 has indep.")
    emit("phonotactic corroboration.  If not, R158 lexical assignments")
    emit("remain plausible but lose independent support.")
    emit("")

    # ---- 8.1 reference profiles
    emit(sep_eq)
    emit("A. REFERENCE PHONOTACTIC PROFILES  (3 corpora)")
    emit(sep_eq)
    emit("")
    h_prof  = profile(HATTIC_CORPUS)
    pg_prof = profile(PRE_GREEK_CORPUS)
    a_prof  = profile(ANATOLIAN_IE_CORPUS)
    emit(f"Corpus sizes: Hattic={h_prof['n']}, Pre-Greek={pg_prof['n']}, "
         f"Anatolian-IE={a_prof['n']}")
    emit("")

    emit("Prefix frequency by corpus (ta-/te-/un-/wa-/ha-/wu-, any):")
    emit(f"  Hattic       : {h_prof['prefix_total']:.3f}")
    emit(f"  Pre-Greek    : {pg_prof['prefix_total']:.3f}")
    emit(f"  Anatolian-IE : {a_prof['prefix_total']:.3f}")
    emit("")

    emit("Per-prefix breakdown (Hattic):")
    for p in HATTIC_PREFIXES:
        r_h = h_prof['prefixes'].get(p, 0)
        r_pg = pg_prof['prefixes'].get(p, 0)
        r_a = a_prof['prefixes'].get(p, 0)
        emit(f"  {p:6s}  Hattic={r_h:.3f}   PG={r_pg:.3f}   AnatIE={r_a:.3f}")
    emit("")

    emit("Onset-class breakdown (top 8 classes, all corpora):")
    all_onsets = set(h_prof['onsets']) | set(pg_prof['onsets']) | set(a_prof['onsets'])
    rows = []
    for o in sorted(all_onsets):
        rh = h_prof['onsets'].get(o, 0)
        rp = pg_prof['onsets'].get(o, 0)
        ra = a_prof['onsets'].get(o, 0)
        rows.append((o, rh, rp, ra))
    # sort by Hattic rate desc
    rows.sort(key=lambda r: -r[1])
    emit(f"  {'onset':12s} {'Hattic':>8s} {'PG':>8s} {'AnatIE':>8s}")
    for o, rh, rp, ra in rows:
        emit(f"  {o:12s} {rh:>8.3f} {rp:>8.3f} {ra:>8.3f}")
    emit("")

    emit("Syllable-count distribution (1-5+):")
    emit(f"  {'syll':>4s} {'Hattic':>8s} {'PG':>8s} {'AnatIE':>8s}")
    for s in range(1, 6):
        rh = h_prof['syll_counts'].get(s, 0)
        rp = pg_prof['syll_counts'].get(s, 0)
        ra = a_prof['syll_counts'].get(s, 0)
        emit(f"  {s:>4d} {rh:>8.3f} {rp:>8.3f} {ra:>8.3f}")
    emit("")

    emit("Other phonotactic features:")
    emit(f"  Reduplication rate  Hattic={h_prof['redup_rate']:.3f}   "
         f"PG={pg_prof['redup_rate']:.3f}   AnatIE={a_prof['redup_rate']:.3f}")
    emit(f"  Gemination rate     Hattic={h_prof['gem_rate']:.3f}   "
         f"PG={pg_prof['gem_rate']:.3f}   AnatIE={a_prof['gem_rate']:.3f}")
    emit(f"  Closed first syll   Hattic={h_prof['closed_first_rate']:.3f}   "
         f"PG={pg_prof['closed_first_rate']:.3f}   AnatIE={a_prof['closed_first_rate']:.3f}")
    emit("")

    # ---- 8.2 PER-TOKEN MARKEDNESS for ALL R158 LA HEAVY tokens
    emit(sep_eq)
    emit("B. PER-TOKEN MARKEDNESS  (Hattic vs Pre-Greek; Hattic vs Anatolian-IE)")
    emit(sep_eq)
    emit("")
    emit("Markedness score = log-LR over 5 binary features:")
    emit("  ta_te_pref, un_wa_pref, redup, closed_first, h_or_v_init")
    emit("Score > 0  -->  feature pattern favours Hattic over the other.")
    emit("Score < 0  -->  feature pattern favours the other.")
    emit("")
    h_rates  = feature_rates(HATTIC_CORPUS)
    pg_rates = feature_rates(PRE_GREEK_CORPUS)
    a_rates  = feature_rates(ANATOLIAN_IE_CORPUS)

    emit("Feature rates (Laplace-smoothed):")
    emit(f"  {'feature':14s} {'Hattic':>8s} {'PG':>8s} {'AnatIE':>8s}")
    for k in FEATURES:
        emit(f"  {k:14s} {h_rates[k]:>8.3f} {pg_rates[k]:>8.3f} {a_rates[k]:>8.3f}")
    emit("")

    emit(f"  {'family':25s} {'projection':22s} "
         f"{'features':22s} {'LR(H/PG)':>9s} {'LR(H/AnatIE)':>13s} {'R158 tag':>10s}")
    emit("  " + "-" * 105)
    per_token = []
    for tag, items in LA_HEAVY_R158.items():
        for tok, phon, note in items:
            proj = project_la_token(tok)
            feats = extract_features(proj)
            lr_pg = markedness(feats, h_rates, pg_rates)
            lr_a  = markedness(feats, h_rates, a_rates)
            fs = "".join(str(feats[k]) for k in FEATURES)
            per_token.append((tok, proj, feats, lr_pg, lr_a, tag, phon, note))
            emit(f"  {tok:25s} {proj:22s} {fs:22s} {lr_pg:>9.3f} {lr_a:>13.3f} {tag:>10s}")
    emit("")
    emit("Feature flags (in order): ta_te_pref / un_wa_pref / redup / closed_first / h_or_v_init")
    emit("")

    # ---- 8.3 SPECIFIC ANALYSIS of R158 Hattic-tagged tokens
    emit(sep_eq)
    emit("C. SPECIFIC: R158 HATTIC-TAGGED FAMILIES PHONOTACTIC AUDIT")
    emit(sep_eq)
    emit("")
    hattic_tagged = [r for r in per_token if r[5] == "Hattic"]
    for tok, proj, feats, lr_pg, lr_a, tag, phon, note in hattic_tagged:
        emit(f"-- {tok}  (R158 phon={phon}; {note})")
        emit(f"   projection         : '{proj}'")
        emit(f"   ta_te_pref         : {feats['ta_te_pref']}   "
             f"(starts with ta- or te-?)")
        emit(f"   un_wa_pref         : {feats['un_wa_pref']}   "
             f"(starts with un- or wa-?)")
        emit(f"   reduplication      : {feats['redup']}        "
             f"(first-syllable redup?)")
        emit(f"   closed_first      : {feats['closed_first']}    "
             f"(first syllable CVC-?)")
        emit(f"   h_or_v_init        : {feats['h_or_v_init']}    "
             f"(LA has no h-, so this proxies via V-init.)")
        emit(f"   markedness vs PG   : {lr_pg:+.3f}   "
             f"({'Hattic-favoured' if lr_pg > 0 else 'PG-favoured'})")
        emit(f"   markedness vs AnIE : {lr_a:+.3f}   "
             f"({'Hattic-favoured' if lr_a > 0 else 'AnatIE-favoured'})")
        emit("")

    # ---- 8.4 RE-DUPLICATION AUDIT (separately)
    emit(sep_eq)
    emit("D. REDUPLICATION AUDIT  (separately; Hattic key marker)")
    emit(sep_eq)
    emit("")
    candidate_redup = [
        ("SA-SA-RA",     "sasara"),
        ("MU-MA",        "muma"),
        ("RE-RE",        "rere"),
        ("DA-DU-MA-TA",  "dadumata"),
        ("KU-KU",        "kuku"),   # toponym ku-ku- pattern
        ("PI-PI",        "pipi"),   # PA-PA-RU etc.
        ("TI-TI-KU",     "titiku"),
    ]
    emit("Tokens with overt first-syllable / partial reduplication patterns:")
    for tok, proj in candidate_redup:
        redup = has_first_syllable_redup(proj)
        emit(f"  {tok:20s}  proj='{proj}'   redup={redup}")
    emit("")
    redup_hattic_rate = h_prof['redup_rate']
    redup_pg_rate     = pg_prof['redup_rate']
    redup_a_rate      = a_prof['redup_rate']
    emit(f"Background redup rates:")
    emit(f"  Hattic     : {redup_hattic_rate:.3f}")
    emit(f"  Pre-Greek  : {redup_pg_rate:.3f}")
    emit(f"  Anatolian  : {redup_a_rate:.3f}")
    emit("")
    if redup_hattic_rate > redup_pg_rate and redup_hattic_rate > redup_a_rate:
        emit("=> Reduplication is genuinely Hattic-marked: SA-SA-RA's redup")
        emit("   pattern is INDEPENDENTLY consistent with a Hattic profile.")
    else:
        emit("=> Hattic does not have an exceptionally high redup rate in")
        emit("   our corpus; SA-SA-RA's redup gives only weak support.")
    emit("")

    # ---- 8.5 PER-DOMAIN CROSS-COMPARISON
    emit(sep_eq)
    emit("E. CROSS-COMPARISON: HATTIC-TAGGED vs PG-TAGGED LA HEAVY TOKENS")
    emit(sep_eq)
    emit("")
    h_tokens  = [r for r in per_token if r[5] == "Hattic"]
    pg_tokens = [r for r in per_token if r[5] == "Pre-Greek"]
    other_tokens = [r for r in per_token if r[5] in ("Hittite", "Sumerian", "Luwian")]

    def mean(xs: list[float]) -> float:
        return sum(xs) / len(xs) if xs else float("nan")

    h_lr_pg_mean = mean([r[3] for r in h_tokens])
    pg_lr_pg_mean = mean([r[3] for r in pg_tokens])
    other_lr_pg_mean = mean([r[3] for r in other_tokens])

    h_lr_a_mean = mean([r[4] for r in h_tokens])
    pg_lr_a_mean = mean([r[4] for r in pg_tokens])
    other_lr_a_mean = mean([r[4] for r in other_tokens])

    emit("Mean markedness (Hattic vs PG) by R158-assigned bucket:")
    emit(f"  R158 Hattic-tagged  (n={len(h_tokens)}) : {h_lr_pg_mean:+.3f}")
    emit(f"  R158 PG-tagged      (n={len(pg_tokens)}) : {pg_lr_pg_mean:+.3f}")
    emit(f"  R158 Other-tagged   (n={len(other_tokens)}) : {other_lr_pg_mean:+.3f}")
    emit("")
    emit("Mean markedness (Hattic vs Anatolian-IE):")
    emit(f"  R158 Hattic-tagged  (n={len(h_tokens)}) : {h_lr_a_mean:+.3f}")
    emit(f"  R158 PG-tagged      (n={len(pg_tokens)}) : {pg_lr_a_mean:+.3f}")
    emit(f"  R158 Other-tagged   (n={len(other_tokens)}) : {other_lr_a_mean:+.3f}")
    emit("")

    # ---- 8.6 PREFIX HYPOTHESIS: TA-/TE-initial LA tokens cluster Hattic?
    emit(sep_eq)
    emit("F. TA-/TE-INITIAL CLUSTERING TEST")
    emit(sep_eq)
    emit("")
    ta_te_initial = []
    for tag, items in LA_HEAVY_R158.items():
        for tok, phon, note in items:
            if tok.startswith("TA-") or tok.startswith("TE-"):
                ta_te_initial.append((tok, tag, phon))
    emit(f"All TA-/TE-initial R158 LA HEAVY families: n={len(ta_te_initial)}")
    for tok, tag, phon in ta_te_initial:
        emit(f"  {tok:25s}  R158-tag={tag:10s}  phon={phon}")
    emit("")
    by_tag = Counter(r[1] for r in ta_te_initial)
    emit("Bucket distribution of TA-/TE-initial tokens:")
    for tag, n in by_tag.most_common():
        emit(f"  {tag:12s} : {n}")
    emit("")
    # Hattic concentration ratio
    hattic_n_tot = sum(len(v) for v in LA_HEAVY_R158.values())
    hattic_n_h   = len(LA_HEAVY_R158["Hattic"])
    if ta_te_initial:
        ta_te_in_h = sum(1 for r in ta_te_initial if r[1] == "Hattic")
        baseline = hattic_n_h / hattic_n_tot
        observed = ta_te_in_h / len(ta_te_initial)
        emit(f"Baseline fraction of Hattic-tagged families: {baseline:.3f}")
        emit(f"Observed Hattic-fraction among TA-/TE-initial: {observed:.3f}")
        if observed > baseline:
            emit("=> TA-/TE-initial tokens are *enriched* in the Hattic bucket")
            emit("   relative to baseline.  Consistent with Hattic ta-/te- prefix.")
        else:
            emit("=> TA-/TE-initial tokens are NOT enriched in the Hattic bucket.")
            emit("   The Hattic ta-/te- prefix hypothesis is unsupported by R158")
            emit("   token distribution.")
    emit("")

    # ---- 8.7 VERDICT
    emit(sep_eq)
    emit("G. VERDICT")
    emit(sep_eq)
    emit("")
    emit("Question: do R158's 3 Hattic-tagged LA HEAVY families carry")
    emit("the phonotactic markers of Hattic, INDEPENDENTLY of their lexical")
    emit("match to Soysal/Klinger Hattic vocabulary?")
    emit("")
    h_pos_pg = sum(1 for r in h_tokens if r[3] > 0)
    h_pos_a  = sum(1 for r in h_tokens if r[4] > 0)
    emit(f"Of R158's {len(h_tokens)} Hattic-tagged families:")
    emit(f"  {h_pos_pg}/{len(h_tokens)} score Hattic-favoured vs Pre-Greek profile")
    emit(f"  {h_pos_a}/{len(h_tokens)} score Hattic-favoured vs Anatolian-IE profile")
    emit("")
    if h_pos_pg >= 2 and h_lr_pg_mean > pg_lr_pg_mean:
        emit("STRONG-PHONOTACTIC: R158 Hattic-tagged tokens *do* show Hattic")
        emit("                    phonotactic markedness independent of lexical")
        emit("                    match -- the assignment has independent support.")
    elif h_pos_pg >= 2 or h_lr_pg_mean > pg_lr_pg_mean:
        emit("MIXED:  R158 Hattic-tagged tokens show *partial* phonotactic")
        emit("        Hattic-likeness but the signal is weak.  The assignment")
        emit("        is not contradicted, but it gains only modest independent")
        emit("        corroboration from phonotactics.")
    else:
        emit("WEAK:  R158 Hattic-tagged tokens do not show distinctive Hattic")
        emit("       phonotactic markers.  The lexical assignment remains")
        emit("       technically possible but lacks independent phonotactic")
        emit("       support; it could equally be a chance lexical-form match.")
    emit("")
    emit("Strongest single piece of evidence:")
    if h_tokens:
        # find max lr_pg
        best = max(h_tokens, key=lambda r: r[3])
        emit(f"  {best[0]} : markedness vs PG = {best[3]:+.3f}")
        if best[3] > 0:
            emit("  -> phonotactic features favour Hattic.")
        else:
            emit("  -> phonotactic features favour PG; weakens R158 assignment.")
    emit("")
    emit("Caveats / honest limits:")
    emit("  - Hattic citation forms are reconstructed from Hittite cult")
    emit("    tablets (cuneiform); these are not phonetic transcriptions.")
    emit("  - The Hattic corpus is small (~60 items); markedness scores")
    emit("    have substantial CI.")
    emit("  - LA syllabary lacks h-: we proxy h-onset via V-initial spelling,")
    emit("    which conflates two different prosodic patterns.")
    emit("  - Reduplication detection only catches first-syllable redup;")
    emit("    partial- and consonant-redup go undetected.")
    emit("  - We do not control for the fact that R158 itself uses lexical")
    emit("    matching that *implicitly* uses some phonotactic features;")
    emit("    so the phonotactic test is not fully independent of the")
    emit("    lexical one.  But the *specific markers* (ta-/te-/un-/wa-")
    emit("    prefix, redup, closed first syll) are not used in R158")
    emit("    lexical scoring, so the test retains substantial independent")
    emit("    information.")
    emit("")
    emit(sep_eq)
    emit("END OF R183")
    emit(sep_eq)

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
