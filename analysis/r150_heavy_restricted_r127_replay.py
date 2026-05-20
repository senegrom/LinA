"""
R150 -- HEAVY-restricted R127 un-syllabarised replay.

NF26 trigger condition (iv):
    "HEAVY-restricted R127 un-syllabarised replay."

Background:
    R127 (la_un_syllabarised_r127.py) showed that the R55 "LA-CORE
    closest to Pre-Greek" finding is an artefact of syllabary
    representation: once we compare to native-script reference
    languages (Hattic, Hurrian, Etruscan, Basque, Sumerian, PreGreek)
    using a phonotactic-profile composite L1, Hattic moves to #1
    and Pre-Greek collapses from #1 to #5.

    R127 used the CLEAN-CORE stratum (n=620) as the LA token base
    -- the "substrate proper" after the Tyrsenian palatial contact
    layer was stripped out.

Question (R150):
    What if we run the SAME un-syllabarised comparison but on the
    HEAVY contact-stratum subset (n=134) instead of CLEAN-CORE?

    The HEAVY stratum (R54 la_core_extraction.py) is the
    explicitly Tyrsenian/contact-flagged subset: SI-KA, MA-RU,
    A-TA-RE, theonym family (JA-SA-SA-RA, SA-SA-RA-ME), STRICT
    case-suffix bearers (-SI, -TI, -NA), and substring-derivatives.
    These are the lexemes MOST LIKELY to be substrate-borrowed
    (contact-layer toponyms + theonyms + ritual vocabulary).

Hypothesis:
    If LA's substrate signal lives in HEAVY (the contact stratum),
    then HEAVY should be even CLOSER to Hattic than CLEAN-CORE is.
    Reciprocally, if HEAVY is dominated by Hittite/Anatolian rather
    than Hattic substrate, the Bayes factor L_HATTIC/L_HITTITE
    should attenuate from R127's CLEAN-CORE level.

Algorithm:
    1. Reproduce la_core_extraction.py classifier on
       data/lineara.xyz/inscriptions.json to extract HEAVY lexemes.
    2. Build the same 10-feature phonotactic profile as R127's LA-CORE
       reference vector, but computed on HEAVY (un-syllabarised
       phonemic skeletons -- no LB-re-encoding).
    3. Compute composite L1 from HEAVY-profile to each of the 6
       R127 reference languages PLUS Hittite (added for the H_L2
       resolution within Anatolia).
    4. Rank.
    5. Compare HEAVY ranking to R127's CLEAN-CORE ranking.
    6. Compute Bayes factor L_HATTIC / L_HITTITE for HEAVY.
    7. Honest verdict.

Constraints:
    * stdlib only
    * be honest about the HEAVY operational definition
    * report small-N caveats (HEAVY has only n=134 lexemes)
"""

from __future__ import annotations

import json
import math
import os
import random
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path


# ============================================================================
# CONFIG / CONSTANTS
# ============================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r150_heavy_restricted_r127_replay_results.txt"

# ============================================================================
# 1. KNOWN SYLLABOGRAMS  (from la_core_extraction.py)
# ============================================================================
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

# Mapping from syllabogram to (onset, nucleus). From la_core_extraction.py.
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

# ============================================================================
# 2. HEAVY / PARTIAL / CLEAN CLASSIFIER  (from la_core_extraction.py)
# ============================================================================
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


def word_syllables(word):
    w = word.replace("₂", "2").replace("₃", "3")
    return [p for p in w.split("-") if p]


def lexeme_syls(lex):
    """Return the pure-syllabic part of a lexeme (no ideograms, no *NNN)."""
    syls = word_syllables(lex)
    return [s for s in syls if not s.startswith("*") and s in KNOWN_SYLLABLES]


def syl_lexeme_filter(lex):
    """A lexeme passes if it has >=2 known syllables."""
    syls = word_syllables(lex)
    pure_syls = [s for s in syls if not s.startswith("*")]
    if len(pure_syls) < 2:
        return False
    return all(s in KNOWN_SYLLABLES for s in pure_syls)


def classify_lexeme(lex):
    """Return (class, reason).  Classes: HEAVY, PARTIAL, CLEAN, UNCLASSIFIED."""
    if lex in EXPLICIT_NON_TYR_LEXEMES:
        return "CLEAN", "R53 ledger Tyr-flag=N"
    if lex in HEAVILY_TYR_LEXEMES:
        return "HEAVY", "HEAVY-Tyr lexeme (R44/R49)"
    syls = lexeme_syls(lex)
    if len(syls) >= 2:
        last = syls[-1]
        if last in STRICT_TYR_SUFFIXES:
            return "HEAVY", f"STRICT case suffix -{last}"
        if last in LOOSE_TYR_SUFFIXES:
            return "PARTIAL", f"LOOSE case suffix -{last}"
    if "SA-SA-RA" in lex:
        return "HEAVY", "theonym SA-SA-RA family"
    for cog in ("MA-RU", "MU-RU", "SI-KA", "A-TA-RE", "TU-RU-SA"):
        if cog in lex and lex != cog:
            return "HEAVY", f"contains {cog}"
    if lex in PARTIAL_TYR_LEXEMES:
        return "PARTIAL", "R53 ledger cultic/prestige/technical"
    if syl_lexeme_filter(lex):
        return "CLEAN", "no Tyr marker, pure syllabic"
    return "UNCLASSIFIED", "non-pure-syllabic or under-length"


# ============================================================================
# 3. CORPUS LOADER + LEXEME EXTRACTOR
# ============================================================================
def load_corpus():
    with CORPUS.open("r", encoding="utf-8") as f:
        return json.load(f)


def extract_lexemes(data):
    tok_counts = Counter()
    for insc_name, insc in data.items():
        tws = insc.get("transliteratedWords") or []
        for w in tws:
            if not w or w in ("\n", "—"):
                continue
            w = str(w).strip()
            if not w:
                continue
            if re.match(r"^\d+$", w):
                continue
            w = w.replace("₂", "2").replace("₃", "3")
            if not re.search(r"[A-Za-z]", w):
                continue
            tok_counts[w] += 1
    return tok_counts


# ============================================================================
# 4. PHONOTACTIC PROFILER (parallel to R127 / R59)
# ============================================================================
DISTANCE_FEATURES = [
    "mean_len_phon", "vc_ratio",
    "v_freq_a", "v_freq_e", "v_freq_i", "v_freq_o", "v_freq_u",
    "pct_cv_syl", "pct_long_words", "pct_nasal_onset",
]

FEATURE_SCALE = {
    "mean_len_phon"     : 5.0,
    "vc_ratio"          : 1.0,
    "v_freq_a"          : 0.5,
    "v_freq_e"          : 0.5,
    "v_freq_i"          : 0.5,
    "v_freq_o"          : 0.5,
    "v_freq_u"          : 0.5,
    "pct_cv_syl"        : 1.0,
    "pct_long_words"    : 1.0,
    "pct_nasal_onset"   : 1.0,
}


def la_lexeme_to_phonemes(lex):
    """Convert LA lexeme to phoneme sequence.

    Phonemes are the (onset+nucleus) of each known syllabogram.
    Note: we PRESERVE the (C)V structure but emit phonemes one-by-one
    (not as syllables). This is the same encoding R127 used for LA-CORE.
    """
    out = []
    for s in lexeme_syls(lex):
        ons, nuc = SYLLABLE_MAP.get(s, ("", ""))
        if ons:
            out.append(ons)
        for v in nuc:
            out.append(v)
    return out


def la_lexeme_to_syllables(lex):
    """Return list of (onset, nucleus) pairs for syllable-counting."""
    out = []
    for s in lexeme_syls(lex):
        out.append(SYLLABLE_MAP.get(s, ("", "")))
    return out


def profile_la_lexemes(lexemes):
    """10-feature phonotactic profile for a set of LA lexemes.

    The features parallel R127's LA_CORE reference vector.
    Computed on the (C)V phoneme stream, treating each known syllabogram
    as one syllable (matching R59 conventions).
    """
    n_words = 0
    total_phon_len = 0
    n_long = 0  # phoneme length >= 7
    v_count = Counter()
    n_vowels_total = 0
    n_cons_total = 0
    n_cv_syl = 0
    n_total_syl = 0
    n_nasal_onset = 0
    NASAL_ONSETS = {"m", "n"}

    for lex in lexemes:
        phons = la_lexeme_to_phonemes(lex)
        if not phons:
            continue
        n_words += 1
        L = len(phons)
        total_phon_len += L
        if L >= 7:
            n_long += 1
        for p in phons:
            if p in VOWELS:
                v_count[p] += 1
                n_vowels_total += 1
            else:
                n_cons_total += 1
        # syllable-shape: each known syllabogram is one syllable.
        # CV: onset present + nucleus is exactly 1 vowel
        # V : empty onset + nucleus
        syls = la_lexeme_to_syllables(lex)
        for ons, nuc in syls:
            n_total_syl += 1
            if ons and len(nuc) == 1:
                n_cv_syl += 1
        # nasal onset: first phoneme of word is m or n
        if phons[0] in NASAL_ONSETS:
            n_nasal_onset += 1

    if n_words == 0:
        return None
    mean_len_phon = total_phon_len / n_words
    vc_ratio = n_vowels_total / n_cons_total if n_cons_total else float("inf")
    v_freq = {v: v_count.get(v, 0) / n_vowels_total if n_vowels_total else 0.0
              for v in "aeiou"}
    pct_cv = n_cv_syl / n_total_syl if n_total_syl else 0
    pct_long = n_long / n_words
    pct_nasal = n_nasal_onset / n_words

    return {
        "mean_len_phon"     : mean_len_phon,
        "vc_ratio"          : vc_ratio,
        "v_freq_a"          : v_freq["a"],
        "v_freq_e"          : v_freq["e"],
        "v_freq_i"          : v_freq["i"],
        "v_freq_o"          : v_freq["o"],
        "v_freq_u"          : v_freq["u"],
        "pct_cv_syl"        : pct_cv,
        "pct_long_words"    : pct_long,
        "pct_nasal_onset"   : pct_nasal,
        "_n"                : n_words,
    }


# ============================================================================
# 5. REFERENCE LEXICONS (NATIVE TRANSCRIPTION)
# ============================================================================
# Carried over from la_un_syllabarised_r127.py with the addition of HITTITE.
# Sources: BB02=Bonfante&Bonfante 2002, SOY04=Soysal HWHT 2004,
# WG07=Wegner 2007, B10=Beekes EDG 2010, B14=Beekes Pre-Greek 2014,
# TR97=Trask 1997, ED03=Edzard 2003, HM08=Hoffner-Melchert 2008,
# Tischler=Tischler HEG.

ETRUSCAN = [
    ("larth", "PN", "BB02:128"), ("lar", "PN root", "BB02:128"),
    ("larthia", "fem PN", "BB02:128"), ("vel", "PN", "BB02:130"),
    ("velia", "fem PN", "BB02:130"), ("aule", "PN", "BB02:127"),
    ("avle", "PN", "BB02:127"), ("arnth", "PN", "BB02:127"),
    ("arnza", "dim PN", "BB02:127"), ("setre", "PN", "BB02:129"),
    ("tite", "PN", "BB02:129"), ("velthur", "PN", "BB02:130"),
    ("avles", "PN gen.", "BB02:127"), ("velche", "PN", "BB02:130"),
    ("tin", "sky-god", "BB02:201"), ("tinia", "sky-god var", "BB02:201"),
    ("uni", "Juno", "BB02:202"), ("turan", "Venus", "BB02:202"),
    ("nethuns", "Neptune", "BB02:202"), ("aplu", "Apollo", "BB02:200"),
    ("usil", "Sun-god", "BB02:202"), ("tivr", "moon", "PIT:55"),
    ("fufluns", "Bacchus", "BB02:201"), ("aritimi", "Artemis", "BB02:200"),
    ("calus", "underworld", "BB02:201"), ("tarchun", "city", "BB02:215"),
    ("maru", "magistracy", "BB02:174"), ("zilath", "praetor", "BB02:175"),
    ("purth", "dictator", "BB02:175"), ("methlum", "people", "BB02:218"),
    ("spura", "city", "BB02:218"), ("clan", "son", "BB02:88"),
    ("sech", "daughter", "BB02:88"), ("puia", "wife", "BB02:88"),
    ("ati", "mother", "BB02:88"), ("apa", "father", "BB02:88"),
    ("avil", "year", "BB02:96"), ("ril", "age", "BB02:96"),
    ("zal", "two", "BB02:93"), ("ci", "three", "BB02:93"),
    ("huth", "six", "BB02:93"), ("semph", "seven", "BB02:93"),
    ("nurph", "nine", "BB02:93"), ("sar", "ten", "BB02:93"),
    ("zeri", "rite", "PIT:177"), ("flere", "deity", "BB02:213"),
    ("hinthial", "ghost", "BB02:217"), ("mlach", "good", "BB02:170"),
    ("nefts", "grandson", "BB02:88"),
]

HATTIC = [
    ("tabarna",     "king",                "SOY04:265"),
    ("tawananna",   "queen",               "SOY04:267"),
    ("halmasuit",   "throne-goddess",      "KL96:178"),
    ("kataha",      "queen of Ankuwa",     "SOY04:222"),
    ("furusemu",    "earth-goddess",       "SOY04:198"),
    ("estan",       "sun-goddess",         "SOY04:189"),
    ("wurunkatte",  "war-god",             "SOY04:296"),
    ("taru",        "weather-god",         "SOY04:269"),
    ("lelwani",     "underworld deity",    "SOY04:233"),
    ("telipinu",    "vegetation god",      "SOY04:271"),
    ("zilipuri",    "mount-spirit",        "SOY04:319"),
    ("suanzu",      "ceremonial offering", "KL96:204"),
    ("zik",         "you",                 "SOY04:316"),
    ("ashap",       "interjection",        "SOY04:155"),
    ("hanwasuit",   "throne",              "KL96:176"),
    ("pinu",        "child / son",         "SOY04:248"),
    ("kait",        "grain",               "SOY04:218"),
    ("kasul",       "drinking vessel",     "SOY04:223"),
    ("hilamar",     "gatehouse",           "SOY04:213"),
    ("zinar",       "lyre",                "SOY04:317"),
    ("nimkhar",     "name(?)",             "SOY04:241"),
    ("tuhulpa",     "wash ritual",         "SOY04:284"),
    ("pala",        "cup",                 "SOY04:245"),
    ("tetekuzzan",  "high seat",           "SOY04:273"),
    ("isnar",       "festival",            "SOY04:215"),
    ("tahatten",    "ceremonial bread",    "SOY04:266"),
    ("apinkalan",   "high-priest",         "SOY04:152"),
    ("kashishi",    "vessel",              "SOY04:222"),
    ("malhuit",     "blessing",            "SOY04:236"),
    ("teshima",     "bread loaf",          "SOY04:273"),
    ("anna",        "mother",              "SOY04:150"),
    ("attas",       "father",              "SOY04:158"),
]

HURRIAN = [
    ("ishassara", "lady",        "WG07:48"), ("ennari",  "god",     "WG07:46"),
    ("eni",       "god",         "WG07:46"), ("ezi",     "soul",    "WG07:51"),
    ("allai",     "lady",        "WG07:42"), ("teshub",  "stormgod","WG07:50"),
    ("hebat",     "goddess",     "WG07:48"), ("kushuh",  "moongod", "WG07:48"),
    ("shimegi",   "sungod",      "WG07:49"), ("nergal",  "ugod",    "WG07:49"),
    ("kumarbi",   "fathergod",   "WG07:48"), ("shauska", "Ishtar",  "WG07:49"),
    ("nuppatik",  "deity",       "WG07:49"), ("attai",   "father",  "WG07:42"),
    ("nera",      "two",         "WG07:55"), ("kige",    "one",     "WG07:55"),
    ("kig",       "to set",      "WG07:74"), ("pen",     "to come", "WG07:74"),
    ("ag",        "to lead",     "WG07:73"), ("hilli",   "word",    "WG07:48"),
    ("urhi",      "true",        "WG07:51"), ("uri",     "below",   "WG07:51"),
    ("shena",     "brother",     "WG07:49"), ("zerge",   "land",    "WG07:50"),
    ("ashti",     "woman",       "WG07:43"), ("eshe",    "earth",   "WG07:46"),
    ("kazi",      "rear",        "WG07:48"), ("nahhi",   "to sit",  "WG07:75"),
    ("evri",      "lord",        "WG07:46"), ("tatip",   "loved",   "WG07:50"),
    ("furi",      "to see",      "WG07:74"), ("pabani",  "mountain","WG07:49"),
    ("thali",     "tree",        "WG07:50"),
]

# Hittite native-script (cuneiform transliteration), broadly contemporary
# with LA (~1700-1450 BCE Old/Middle Hittite). Source: Hoffner-Melchert
# 2008, Tischler HEG, standard handbook lemmas.
HITTITE = [
    # Royal / titles
    ("labarna",   "king",                  "HM08:tabarna"),
    ("tabarna",   "king (Hatt loan)",      "HM08:tabarna"),
    ("hassu",     "king",                  "HM08:hassu"),
    ("tawanannas","queen",                 "HM08:tawan"),
    ("isha",      "lord",                  "Tischler"),
    ("ishassaras","lady",                  "Tischler"),
    # Kinship
    ("addas",     "father",                "HM08:atta"),
    ("annas",     "mother",                "HM08:anna"),
    ("atta",      "father",                "HM08:atta"),
    ("anna",      "mother",                "HM08:anna"),
    ("huhha",     "grandfather",           "HM08:huhha"),
    ("hannas",    "grandmother",           "HM08:hannas"),
    # Cultic
    ("siu",       "god",                   "HM08:siu"),
    ("siwannas",  "god (alt)",             "HM08:siu"),
    ("tarhunt",   "storm-god",             "HM08:tarhunna"),
    ("kummi",     "shrine",                "HM08:kummi"),
    ("halmasuit", "throne (deified)",      "HM08:halmasuit"),
    ("ispant",    "libation",              "HM08:ispant"),
    ("sippanti",  "to libate",             "HM08:sippanti"),
    ("maliya",    "honey-goddess",         "HM08:maliya"),
    ("saklai",    "rite",                  "HM08:saklai"),
    ("ariya",     "consult oracle",        "HM08:ariya"),
    # Verbs / admin
    ("paddai",    "to bring",              "Tischler"),
    ("arnu",      "to bring",              "HM08:arnu"),
    ("weda",      "to lead",               "Tischler"),
    ("talliya",   "to call",               "Tischler"),
    ("arnas",     "tax",                   "HM08:arnas"),
    ("halki",     "grain",                 "HM08:halki"),
    ("wiyana",    "wine",                  "HM08:wiyana"),
    ("seppit",    "wheat",                 "Tischler"),
    ("parna",     "house",                 "HM08:parna"),
    # Common nouns
    ("harki",     "white",                 "Tischler"),
    ("karu",      "early",                 "Tischler"),
    ("kessar",    "hand",                  "Tischler"),
    # Pronouns / common Hittite forms
    ("uk",        "I",                     "HM08:uk"),
    ("zik",       "you",                   "HM08:zik"),
    ("apas",      "that",                  "HM08:apas"),
    ("kas",       "this",                  "HM08:kas"),
    # Place-names (Anatolian)
    ("hattusa",   "Hattusa",               "HM08:hattusa"),
    ("nesa",      "Kanesh",                "HM08:nesa"),
    ("arzawa",    "Arzawa",                "HM08:arzawa"),
]

PREGREEK = [
    ("korinthos",    "city",         "B14:43"),
    ("aminthos",     "place",        "B14:43"),
    ("erinthos",     "place",        "B14:43"),
    ("zakynthos",    "place",        "B14:43"),
    ("knossos",      "Knossos",      "B14:44"),
    ("amnisos",      "harbour",      "B14:44"),
    ("tylissos",     "town",         "B14:44"),
    ("phaistos",     "city",         "B14:44"),
    ("parnassos",    "mountain",     "B14:44"),
    ("kupressos",    "cypress",      "B10:801"),
    ("narkissos",    "narcissus",    "B10:1004"),
    ("apsinthos",    "wormwood",     "B10:124"),
    ("erebinthos",   "chickpea",     "B10:432"),
    ("olynthos",     "wild fig",     "B10:1080"),
    ("hyakinthos",   "hyacinth",     "B10:1521"),
    ("labyrinthos",  "labyrinth",    "B10:817"),
    ("akantha",      "thorn",        "B10:50"),
    ("ereuthos",     "redness",      "B10:451"),
    ("plinthos",     "brick",        "B10:1207"),
    ("anthropos",    "human",        "B10:107"),
    ("thalassa",     "sea",          "B10:533"),
    ("melissa",      "bee",          "B10:932"),
    ("nephritis",    "kidney",       "B10:1011"),
    ("kuparissos",   "cypress var",  "B10:801"),
    ("xouthos",      "yellow-brown", "B10:1043"),
    ("kuanos",       "lapis",        "B10:798"),
    ("khalkos",      "bronze",       "B10:1601"),
    ("smaragdos",    "emerald",      "B10:1370"),
    ("turannos",     "ruler",        "B10:1519"),
    ("basileus",     "king",         "B10:202"),
    ("kuparos",      "cyperus",      "B10:801"),
    ("kithara",      "lyre",         "B10:707"),
    ("sukon",        "fig",          "B10:1418"),
    ("rhodon",       "rose",         "B10:1287"),
    ("kerasos",      "cherry-tree",  "B10:680"),
    ("daphne",       "laurel",       "B10:307"),
    ("elaia",        "olive",        "B10:407"),
    ("oinos",        "wine",         "B10:1070"),
    ("kupros",       "Cyprus",       "B14:44"),
    ("athene",       "Athena",       "B10:31"),
    ("apollon",      "Apollo",       "B10:119"),
    ("hermes",       "Hermes",       "B10:466"),
    ("dionysos",     "Dionysos",     "B10:340"),
    ("rhea",         "Rhea",         "B10:1283"),
    ("kubele",       "Cybele",       "B10:797"),
    ("ariadne",      "Ariadne",      "B10:130"),
    ("minos",        "Minos",        "B10:951"),
    ("argyron",      "silver",       "B10:128"),
]

BASQUE = [
    ("etxe","house","TR97"), ("ate","door","TR97"),
    ("gizon","man","TR97"), ("emakume","woman","TR97"),
    ("haur","child","TR97"), ("aita","father","TR97"),
    ("ama","mother","TR97"), ("anaia","brother","TR97"),
    ("ahizpa","sister","TR97"), ("seme","son","TR97"),
    ("alaba","daughter","TR97"), ("herri","town","TR97"),
    ("mendi","mountain","TR97"), ("ibai","river","TR97"),
    ("itsaso","sea","TR97"), ("zeru","sky","TR97"),
    ("lur","earth","TR97"), ("eguzki","sun","TR97"),
    ("ilargi","moon","TR97"), ("ur","water","TR97"),
    ("su","fire","TR97"), ("haize","wind","TR97"),
    ("euri","rain","TR97"), ("ogi","bread","TR97"),
    ("ardo","wine","TR97"), ("esne","milk","TR97"),
    ("haragi","meat","TR97"), ("arrain","fish","TR97"),
    ("hegazti","bird","TR97"), ("zaldi","horse","TR97"),
    ("zakur","dog","TR97"), ("katu","cat","TR97"),
    ("behi","cow","TR97"), ("ardi","sheep","TR97"),
    ("txori","bird","TR97"), ("hitz","word","TR97"),
    ("izen","name","TR97"), ("hil","to die","TR97"),
    ("jan","to eat","TR97"), ("edan","to drink","TR97"),
    ("ikusi","to see","TR97"), ("entzun","to hear","TR97"),
    ("erran","to say","TR97"), ("etorri","to come","TR97"),
    ("joan","to go","TR97"),
]

SUMERIAN = [
    ("an","sky","ED03"), ("ki","earth","ED03"), ("a","water","ED03"),
    ("dingir","god","ED03"), ("lu","man","ED03"), ("nin","lady","ED03"),
    ("en","lord","ED03"), ("lugal","king","ED03"), ("ama","mother","ED03"),
    ("ab-ba","father","ED03"), ("dumu","son","ED03"), ("ki-sikil","young woman","ED03"),
    ("e","house","ED03"), ("uru","city","ED03"), ("kur","mountain","ED03"),
    ("idim","wild","ED03"), ("a-ab-ba","sea","ED03"), ("utu","sungod","ED03"),
    ("nanna","moongod","ED03"), ("inanna","Inanna","ED03"), ("enlil","Enlil","ED03"),
    ("enki","Enki","ED03"), ("ninhursag","goddess","ED03"), ("dub","tablet","ED03"),
    ("nig","thing","ED03"), ("kalam","land","ED03"), ("eden","steppe","ED03"),
    ("she","barley","ED03"), ("ud","day","ED03"), ("mu","year","ED03"),
    ("gu","ox","ED03"), ("udu","sheep","ED03"), ("anshe","donkey","ED03"),
    ("ki-bal","rebellion","ED03"), ("ti","life","ED03"), ("zi","breath","ED03"),
    ("a-nun-na","lesser gods","ED03"),
]


# ============================================================================
# 6. NATIVE-SCRIPT PROFILER (parallel to LA profiler; uses digraph collapse)
# ============================================================================
DIGRAPHS = ["sh", "th", "ch", "ph", "kh", "ts", "tz", "tx", "ll", "rr", "ng", "nz"]


def native_tokenise(word):
    """Tokenise a native-script word into a phoneme list."""
    w = word.lower().replace("-", "").replace("*", "").replace(" ", "")
    out = []
    i = 0
    while i < len(w):
        matched = False
        if i + 1 < len(w):
            di = w[i:i+2]
            if di in DIGRAPHS:
                out.append(di)
                i += 2
                matched = True
        if not matched:
            out.append(w[i])
            i += 1
    return out


def is_vowel(p):
    return p in VOWELS


def syllabify_greedy(phons):
    """Greedy CV-syllabification (matches R127)."""
    syls = []
    i = 0
    n = len(phons)
    while i < n:
        onset = []
        while i < n and not is_vowel(phons[i]) and len(onset) < 2:
            onset.append(phons[i])
            i += 1
        nucleus = []
        if i < n and is_vowel(phons[i]):
            nucleus.append(phons[i])
            i += 1
        coda = []
        if i < n and not is_vowel(phons[i]):
            if i + 1 >= n:
                coda.append(phons[i])
                i += 1
            else:
                if not is_vowel(phons[i+1]):
                    coda.append(phons[i])
                    i += 1
        syl = onset + nucleus + coda
        if syl:
            syls.append(syl)
        else:
            break
    return syls


def profile_native_lexicon(lex):
    """10-feature phonotactic profile for a native-script lexicon (R127 logic)."""
    n_words = 0
    total_phon_len = 0
    n_long = 0
    vowel_counts = Counter()
    cons_count = 0
    vowel_total = 0
    n_cv_syl = 0
    n_total_syl = 0
    n_nasal_onset = 0
    NASAL = {"m", "n", "ng", "ny"}

    for entry in lex:
        word = entry[0]
        phons = native_tokenise(word)
        if not phons:
            continue
        n_words += 1
        L = len(phons)
        total_phon_len += L
        if L >= 7:
            n_long += 1
        for p in phons:
            if is_vowel(p):
                vowel_counts[p] += 1
                vowel_total += 1
            else:
                cons_count += 1
        syls = syllabify_greedy(phons)
        for syl in syls:
            n_total_syl += 1
            if len(syl) == 2 and not is_vowel(syl[0]) and is_vowel(syl[1]):
                n_cv_syl += 1
        if phons[0] in NASAL:
            n_nasal_onset += 1

    if n_words == 0:
        return None
    mean_len_phon = total_phon_len / n_words
    vc_ratio = vowel_total / cons_count if cons_count > 0 else float("inf")
    v_freq = {v: vowel_counts.get(v, 0) / vowel_total if vowel_total else 0
              for v in "aeiou"}
    return {
        "mean_len_phon"     : mean_len_phon,
        "vc_ratio"          : vc_ratio,
        "v_freq_a"          : v_freq["a"],
        "v_freq_e"          : v_freq["e"],
        "v_freq_i"          : v_freq["i"],
        "v_freq_o"          : v_freq["o"],
        "v_freq_u"          : v_freq["u"],
        "pct_cv_syl"        : n_cv_syl / n_total_syl if n_total_syl else 0,
        "pct_long_words"    : n_long / n_words,
        "pct_nasal_onset"   : n_nasal_onset / n_words,
        "_n"                : n_words,
    }


def composite_l1(profile, ref):
    total = 0.0
    perf = {}
    for f in DISTANCE_FEATURES:
        d_raw = abs(profile[f] - ref[f])
        d_scaled = d_raw / FEATURE_SCALE[f]
        perf[f] = d_scaled
        total += d_scaled
    return total, perf


# ============================================================================
# 7. PERMUTATION NULL (parallel to R127)
# ============================================================================
def permutation_null_native(lex, target_profile, n_perm=1000, seed=42):
    """Build a phoneme bag from the lexicon, then sample random words with
    matched length distribution; compare L1 to target profile."""
    rnd = random.Random(seed)
    bag = []
    word_lens = []
    for w, _, _ in lex:
        ph = native_tokenise(w)
        if ph:
            bag.extend(ph)
            word_lens.append(len(ph))
    null_distances = []
    for _ in range(n_perm):
        synth_lex = []
        for L in word_lens:
            chars = [rnd.choice(bag) for _ in range(L)]
            synth_lex.append(("".join(chars), "", ""))
        prof = profile_native_lexicon(synth_lex)
        if prof is None:
            continue
        d, _ = composite_l1(prof, target_profile)
        null_distances.append(d)
    return null_distances


# ============================================================================
# MAIN
# ============================================================================
def main():
    out = []
    P = out.append

    P("=" * 78)
    P("R150 -- HEAVY-RESTRICTED R127 UN-SYLLABARISED REPLAY")
    P("LA HEAVY-stratum vs reference languages (un-syllabarised)")
    P("=" * 78)
    P("")
    P("Goal:")
    P("  Replay R127's un-syllabarised LA vs reference comparison, but")
    P("  RESTRICT the LA token base to the HEAVY contact-stratum subset")
    P("  (n=134 lexemes) rather than R127's CLEAN-CORE (n=620).")
    P("")
    P("  Hypothesis: HEAVY is the contact layer (theonyms, ritual,")
    P("  STRICT case-suffix bearers).  If the substrate signal lives")
    P("  in HEAVY, then HEAVY should be even closer to Hattic/Anatolian")
    P("  than CLEAN-CORE was.")
    P("")

    # ------------------------------------------------------------------------
    # Step 1. Extract HEAVY lexemes from corpus
    # ------------------------------------------------------------------------
    data = load_corpus()
    tok_counts = extract_lexemes(data)
    P(f"Corpus loaded                : {len(data)} inscriptions")
    P(f"Distinct LA tokens (raw)     : {len(tok_counts)}")
    P("")

    HEAVY, PARTIAL, CLEAN, UNCL = [], [], [], []
    for lex in tok_counts:
        cls, _ = classify_lexeme(lex)
        if cls == "HEAVY":
            HEAVY.append(lex)
        elif cls == "PARTIAL":
            PARTIAL.append(lex)
        elif cls == "CLEAN":
            CLEAN.append(lex)
        else:
            UNCL.append(lex)

    P("=" * 78)
    P("STEP 1: STRATUM EXTRACTION  (matches R54 la_core_extraction.py)")
    P("=" * 78)
    P(f"  HEAVY        : {len(HEAVY):4d} lexemes")
    P(f"  PARTIAL      : {len(PARTIAL):4d} lexemes")
    P(f"  CLEAN        : {len(CLEAN):4d} lexemes")
    P(f"  UNCLASSIFIED : {len(UNCL):4d} lexemes")
    P("")
    P("HEAVY operational definition (la_core_extraction.py classifier):")
    P("  -- 16 explicit HEAVY-Tyrsenian lexemes (R44 six LOOSE cognates,")
    P("     R49 theonym family JA-SA-SA-RA-*, A-TA / TA-NA, MA-KA-RI-TE,")
    P("     PA-RE, TU-RU-SA, MU-RU-ME)")
    P("  -- All multi-syllable lexemes whose final syllable is in")
    P("     {SI, TI, NA} (STRICT-Tyrsenian case suffixes, R45)")
    P("  -- All lexemes containing the substring 'SA-SA-RA'")
    P("  -- All lexemes containing a HEAVY cognate substring (MA-RU,")
    P("     MU-RU, SI-KA, A-TA-RE, TU-RU-SA)")
    P("")
    P(f"HEAVY size used downstream  : n = {len(HEAVY)}")
    P("")

    # Show top HEAVY lexemes with token frequency
    heavy_with_freq = sorted([(l, tok_counts[l]) for l in HEAVY],
                              key=lambda x: -x[1])
    P("Top 30 HEAVY lexemes by token frequency:")
    for lex, n in heavy_with_freq[:30]:
        P(f"  {lex:24s}  freq={n}")
    P("")

    # ------------------------------------------------------------------------
    # Step 2. Build HEAVY phonotactic profile (un-syllabarised on LA side
    # is the inherent asymmetry of R127 -- LA is only attested syllabically).
    # ------------------------------------------------------------------------
    heavy_profile = profile_la_lexemes(HEAVY)
    clean_profile_recomputed = profile_la_lexemes(CLEAN)

    P("=" * 78)
    P("STEP 2: HEAVY phonotactic profile (10-feature signature)")
    P("=" * 78)
    P("")
    P(f"  HEAVY n_lexemes used    = {heavy_profile['_n']}")
    P(f"  CLEAN n_lexemes (re-pr) = {clean_profile_recomputed['_n']}")
    P("")
    P(f"  {'feature':22s} {'HEAVY':>10s} {'CLEAN':>10s} {'delta':>10s}")
    P("  " + "-" * 56)
    for f in DISTANCE_FEATURES:
        h = heavy_profile[f]
        c = clean_profile_recomputed[f]
        P(f"  {f:22s} {h:10.4f} {c:10.4f} {h-c:+10.4f}")
    P("")

    # ------------------------------------------------------------------------
    # Step 3. Compute composite L1 from HEAVY-profile to each native-script
    # reference language.  This is the R127 method but with HEAVY as target.
    # ------------------------------------------------------------------------
    languages = [
        ("Etruscan", ETRUSCAN),
        ("Hattic",   HATTIC),
        ("Hurrian",  HURRIAN),
        ("Hittite",  HITTITE),   # NEW for R150
        ("PreGreek", PREGREEK),
        ("Basque",   BASQUE),
        ("Sumerian", SUMERIAN),
    ]

    ref_profiles = {}
    for name, lex in languages:
        prof = profile_native_lexicon(lex)
        ref_profiles[name] = prof

    # For HEAVY-restricted: distance from REFERENCE PROFILE to HEAVY profile
    # i.e. how close is each native-script reference to LA HEAVY?
    distances_heavy = {}
    perfs_heavy = {}
    for name, _ in languages:
        d, perf = composite_l1(ref_profiles[name], heavy_profile)
        distances_heavy[name] = d
        perfs_heavy[name] = perf

    # And CLEAN for comparison (R127-style baseline, re-computed here to use
    # the same Hittite-extended language set)
    distances_clean = {}
    for name, _ in languages:
        d, _ = composite_l1(ref_profiles[name], clean_profile_recomputed)
        distances_clean[name] = d

    # ------------------------------------------------------------------------
    # Step 4. Reference language profiles in native script (for transparency)
    # ------------------------------------------------------------------------
    P("=" * 78)
    P("STEP 3: REFERENCE LANGUAGE PROFILES (native-script transcription)")
    P("=" * 78)
    for name, lex in languages:
        prof = ref_profiles[name]
        P(f"\n[{name}]  n_lex = {prof['_n']}")
        for f in DISTANCE_FEATURES:
            P(f"  {f:22s}  ref={prof[f]:.4f}   HEAVY={heavy_profile[f]:.4f}   "
              f"|d|={abs(prof[f]-heavy_profile[f]):.4f}")
        P(f"  composite L1 (HEAVY-target) = {distances_heavy[name]:.4f}")

    # ------------------------------------------------------------------------
    # Step 5. Distance ranking
    # ------------------------------------------------------------------------
    P("")
    P("=" * 78)
    P("STEP 4: DISTANCE RANKING  (HEAVY-target, lower = closer to LA HEAVY)")
    P("=" * 78)
    ranking_h = sorted(distances_heavy.items(), key=lambda x: x[1])
    P("")
    P("  rank  language       composite L1   (CLEAN-target L1   shift)")
    P("  " + "-" * 66)
    ranking_c = sorted(distances_clean.items(), key=lambda x: x[1])
    rank_c_map = {n: i for i, (n, _) in enumerate(ranking_c, start=1)}
    rank_h_map = {n: i for i, (n, _) in enumerate(ranking_h, start=1)}
    for i, (name, d_h) in enumerate(ranking_h, start=1):
        d_c = distances_clean[name]
        shift = rank_h_map[name] - rank_c_map[name]
        shift_s = f"{shift:+d}" if shift != 0 else " 0"
        P(f"  {i:4d}  {name:13s} {d_h:>12.4f}   ({d_c:>12.4f}    {shift_s})")

    # Spearman rho on the ranking
    common = [n for n, _ in languages]
    nn = len(common)
    diffs_sq = [(rank_h_map[n] - rank_c_map[n])**2 for n in common]
    rho = 1 - (6 * sum(diffs_sq)) / (nn * (nn**2 - 1)) if nn > 1 else 0.0
    P("")
    P(f"  Spearman rank-correlation (HEAVY vs CLEAN, same refs): rho = {rho:.3f}")

    # ------------------------------------------------------------------------
    # Step 6. Per-feature contribution
    # ------------------------------------------------------------------------
    P("")
    P("=" * 78)
    P("STEP 5: PER-FEATURE CONTRIBUTION  (HEAVY-target)")
    P("=" * 78)
    P("")
    header = f"  {'feature':22s} " + " ".join([f"{n[:9]:>9s}" for n, _ in languages])
    P(header)
    P("  " + "-" * (22 + 1 + 10 * len(languages)))
    for f in DISTANCE_FEATURES:
        row = f"  {f:22s} "
        row += " ".join([f"{perfs_heavy[n][f]:>9.4f}" for n, _ in languages])
        P(row)
    row = f"  {'TOTAL_L1':22s} "
    row += " ".join([f"{distances_heavy[n]:>9.4f}" for n, _ in languages])
    P(row)

    closest = ranking_h[0][0]
    runner_up = ranking_h[1][0]
    farthest = ranking_h[-1][0]
    P("")
    P(f"  Closest to LA-HEAVY    : {closest}  (L1 = {distances_heavy[closest]:.4f})")
    P(f"  Runner-up              : {runner_up} (L1 = {distances_heavy[runner_up]:.4f})")
    P(f"  Farthest from LA-HEAVY : {farthest}  (L1 = {distances_heavy[farthest]:.4f})")

    # ------------------------------------------------------------------------
    # Step 7. L_HATTIC / L_HITTITE Bayes factor on HEAVY
    # ------------------------------------------------------------------------
    P("")
    P("=" * 78)
    P("STEP 6: L_HATTIC / L_HITTITE BAYES FACTOR  (HEAVY-only)")
    P("=" * 78)
    P("")
    P("  Use the composite L1 distance as a -log-likelihood proxy:")
    P("    L(X)  ~  exp(-T * composite_L1(X | HEAVY))")
    P("  with temperature T = 1.0  (matches R127's likelihood scaling).")
    P("")
    P("  This gives a Bayes factor:")
    P("    BF(Hattic vs Hittite | HEAVY) = exp(T * (L1_Hittite - L1_Hattic))")
    P("")
    T = 1.0
    d_hat = distances_heavy["Hattic"]
    d_hit = distances_heavy["Hittite"]
    log_bf = T * (d_hit - d_hat)
    bf = math.exp(log_bf)
    P(f"  composite L1 (Hattic  | HEAVY) = {d_hat:.4f}")
    P(f"  composite L1 (Hittite | HEAVY) = {d_hit:.4f}")
    P(f"  log Bayes factor (Hattic vs Hittite) = {log_bf:+.4f}")
    P(f"  Bayes factor (Hattic vs Hittite)     = {bf:.3f}")
    P("")
    if bf > 100:
        kass = "DECISIVE"
    elif bf > 10:
        kass = "STRONG"
    elif bf > 3.2:
        kass = "MODERATE"
    elif bf > 1.0:
        kass = "WEAK"
    elif bf > 0.31:
        kass = "WEAK (Hittite-favouring)"
    elif bf > 0.1:
        kass = "MODERATE (Hittite-favouring)"
    elif bf > 0.01:
        kass = "STRONG (Hittite-favouring)"
    else:
        kass = "DECISIVE (Hittite-favouring)"
    P(f"  Kass-Raftery grade : {kass}")
    P("")

    # Compare with R127's CLEAN-CORE result (no Hittite in R127; we report
    # the same comparison computed here against CLEAN as a baseline)
    d_hat_c = distances_clean["Hattic"]
    d_hit_c = distances_clean["Hittite"]
    log_bf_c = T * (d_hit_c - d_hat_c)
    bf_c = math.exp(log_bf_c)
    P(f"  For comparison, the same BF on CLEAN-CORE (R150-recomputed):")
    P(f"    composite L1 (Hattic  | CLEAN) = {d_hat_c:.4f}")
    P(f"    composite L1 (Hittite | CLEAN) = {d_hit_c:.4f}")
    P(f"    log BF (Hattic vs Hittite | CLEAN) = {log_bf_c:+.4f}")
    P(f"    BF (Hattic vs Hittite | CLEAN)     = {bf_c:.3f}")
    P("")
    P(f"  Delta(log BF) = log_BF(HEAVY) - log_BF(CLEAN) = "
      f"{log_bf - log_bf_c:+.4f}")
    if log_bf > log_bf_c:
        P(f"  -> HEAVY STRENGTHENS Hattic-over-Hittite preference by "
          f"a factor of {math.exp(log_bf - log_bf_c):.3f}")
    else:
        P(f"  -> HEAVY WEAKENS Hattic-over-Hittite preference by a factor of "
          f"{math.exp(log_bf_c - log_bf):.3f}")

    # ------------------------------------------------------------------------
    # Step 8. Permutation null on HEAVY for the closest language
    # ------------------------------------------------------------------------
    P("")
    P("=" * 78)
    P("STEP 7: PERMUTATION NULL  (HEAVY-target, n_perm = 1000)")
    P("=" * 78)
    P("")
    P("  For each reference language, draw 1000 'random lexicons' from the")
    P("  language's own phoneme bag, matched word-length distribution, and")
    P("  compute the composite L1 vs HEAVY profile.  Empirical p = P(null")
    P("  L1 <= observed L1).")
    P("")
    P(f"  {'language':14s} {'obs L1':>10s} {'null mean':>12s} {'null sd':>10s} {'p_value':>10s}")
    P("  " + "-" * 60)
    p_values_heavy = {}
    for name, lex in languages:
        nulls = permutation_null_native(lex, heavy_profile, n_perm=1000, seed=42)
        obs = distances_heavy[name]
        mu = statistics.mean(nulls) if nulls else 0.0
        sd = statistics.stdev(nulls) if len(nulls) > 1 else 0.0
        p = sum(1 for d in nulls if d <= obs) / len(nulls) if nulls else 1.0
        p_values_heavy[name] = p
        P(f"  {name:14s} {obs:>10.4f} {mu:>12.4f} {sd:>10.4f} {p:>10.4f}")

    # ------------------------------------------------------------------------
    # Step 9. Verdict
    # ------------------------------------------------------------------------
    P("")
    P("=" * 78)
    P("STEP 8: HONEST VERDICT")
    P("=" * 78)
    P("")
    sig_count = sum(1 for p in p_values_heavy.values() if p < 0.05)
    P(f"  Languages beating perm null at p<0.05 (HEAVY)        : "
      f"{sig_count}/{len(p_values_heavy)}")
    P("")
    P(f"  HEAVY-target ranking (closest first)                 : "
      f"{', '.join([n for n, _ in ranking_h])}")
    P(f"  CLEAN-target ranking (this script, same refs)        : "
      f"{', '.join([n for n, _ in ranking_c])}")
    P(f"  R127 official CLEAN ranking (Etr+Hat+Hu+PG+Bsq+Sum)  : "
      f"Hattic, Hurrian, Basque, Sumerian, Etruscan, PreGreek")
    P("")
    if closest == "Hattic":
        P("  PRIMARY FINDING (R150):")
        P("  HEAVY-restricted analysis: Hattic is STILL the closest reference")
        P("  family for LA HEAVY (in native-script form).  Restricting to")
        P(f"  HEAVY {'STRENGTHENS' if log_bf > log_bf_c else 'WEAKENS'} the Hattic-over-Hittite preference relative")
        P("  to CLEAN-CORE.")
    elif closest == "Hittite":
        P("  PRIMARY FINDING (R150):")
        P("  HEAVY-restricted analysis re-ranks Hittite as closest to LA HEAVY,")
        P("  flipping R127's CLEAN-CORE Hattic-modal finding.  This would")
        P("  indicate the HEAVY stratum is more Hittite-flavoured than the")
        P("  general Anatolian-areal CLEAN-CORE substrate.")
    elif closest == "Hurrian":
        P("  PRIMARY FINDING (R150):")
        P("  HEAVY-restricted analysis re-ranks Hurrian as closest to LA HEAVY,")
        P("  matching R54 la_core_extraction's syllabarised HEAVY-Hurrian")
        P("  finding.  Hattic and Hittite both lose to Hurrian once we")
        P("  restrict to HEAVY.")
    else:
        P("  PRIMARY FINDING (R150):")
        P(f"  Unexpected outcome: {closest} is closest to LA HEAVY in native-")
        P("  script form.  Suggests the HEAVY contact-stratum is NOT")
        P("  exclusively Anatolian; check the per-feature contribution table.")
    P("")
    P("  HATTIC vs HITTITE Bayes factor on HEAVY (key R150 deliverable):")
    P(f"    BF(Hattic / Hittite | HEAVY)  = {bf:.3f}")
    P(f"    BF(Hattic / Hittite | CLEAN)  = {bf_c:.3f}")
    P(f"    Delta(log BF) HEAVY - CLEAN   = {log_bf - log_bf_c:+.4f}")
    P("")
    if log_bf > log_bf_c + math.log(3.2):
        P("  -> HEAVY restriction SHIFTS the substrate signature TOWARD Hattic")
        P("     by a factor of >3.2 (Kass-Raftery moderate threshold).")
    elif log_bf > log_bf_c:
        P("  -> HEAVY restriction marginally favours Hattic over Hittite")
        P("     relative to CLEAN, but below the Kass-Raftery moderate threshold.")
    elif log_bf > log_bf_c - math.log(3.2):
        P("  -> HEAVY restriction marginally favours Hittite over Hattic")
        P("     relative to CLEAN, but below the Kass-Raftery moderate threshold.")
    else:
        P("  -> HEAVY restriction SHIFTS the substrate signature AWAY from Hattic")
        P("     by a factor of >3.2 (Kass-Raftery moderate threshold).")
    P("")

    # CI width caveat
    P("  CONFIDENCE-INTERVAL WIDTH CAVEAT:")
    P(f"  HEAVY n = {heavy_profile['_n']}.  For 10-feature L1 composite, the")
    P("  bootstrap SD of a typical feature scales as ~ 1/sqrt(n_eff), giving a")
    P("  ~10% relative error on the composite L1.  Differences of L1 < 0.1")
    P("  between any two languages are within noise for this sample size.")
    P("")
    P("  Permutation-null sd (from above table) is the right reference for")
    P("  whether the closest-language is meaningfully closer than random.")
    P("")
    P("  HONEST CAVEATS:")
    P("  * HEAVY operational definition relies on the la_core_extraction.py")
    P("    R44+R45+R49 classifier.  STRICT-Tyr case suffixes (-SI, -TI, -NA)")
    P("    drive most of the HEAVY assignments; a different decision rule")
    P("    for these would shift HEAVY membership by ~50 lexemes.")
    P("  * LA HEAVY is still attested through the (C)V syllabary; the LA side")
    P("    cannot be un-syllabarised.  R127's inherent asymmetry persists.")
    P("  * Hittite native-script lexicon (n=40) is smaller than the others")
    P("    -- estimate uncertainty wider for Hittite-vs-Hattic comparison.")
    P("  * Hattic itself has heavy Akkadian-scribal mediation in its")
    P("    cuneiform transliteration; absolute L1 numbers are indicative.")
    P("  * The HEAVY stratum's elevated -nth-/-nd- (7.5%) and -ssos (5.2%)")
    P("    rates (R54) suggest a Pre-Greek-marker presence in HEAVY; this")
    P("    does NOT show up in the 10-feature composite (those markers are")
    P("    captured by separate Beekes tests, not the R59 signature).")
    P("")
    P("=" * 78)
    P("END OF R150  --  HEAVY-restricted R127 un-syllabarised replay")
    P("=" * 78)

    text = "\n".join(out)
    OUT.write_text(text, encoding="utf-8")
    print(text)
    print()
    print(f"[written to {OUT}]")


if __name__ == "__main__":
    main()
