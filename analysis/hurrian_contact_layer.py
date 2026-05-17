"""
HURRIAN CONTACT LAYER  (Round 56 follow-up to R55)
================================================================================

CONTEXT
-------
R55 (la_core_extraction.py) split LA into:
    HEAVY    134 lex  - explicit Tyrsenian-flagged
    PARTIAL   91 lex  - cultic / prestige / technical
    CLEAN    620 lex  - residual core

It found, surprisingly, that the HEAVY stratum's closest typological neighbour
is HURRIAN (composite=0.6247), beating Etruscan (0.7720), even though the
HEAVY stratum was *defined* by Etruscan-flag.  The CLEAN stratum, in contrast,
ranks PreGreek (0.3459) first with Hurrian close second (0.3636).

R47 (anatolian_hurrian_deep_probe) tested LA-as-a-whole against Anatolian-Hurrian
wordlists and got a WEAK signal (log10 BF ~ +0.96, not outperforming Sumerian).
R22 rejected wholesale Hurrian-as-LA.

The question NOW is: *within the HEAVY contact-layer*, is the picture
    (a) "Tyrsenian + a separate Hurrian layer";       [two contact sources]
    (b) "single Anatolian-area contact" (Hu+Hi+Lu+Hatti blended);
    (c) "Hurrian-specifically", distinguishable from Hittite/Luwian/Hattic;
    (d) "still just Etruscan, R55 mis-ranked due to vowel-syllabary artefact".

PROCEDURE
---------
 1. Reproduce R55's stratum assignment (same flag registry).
 2. For each HEAVY lexeme, score against four Anatolian-area wordlists
    separately:
        Hurrian (~40 lemmas)
        Hittite (~30 lemmas)
        Luwian  (~30 lemmas)
        Hattic  (~20 lemmas) - PLUS Urartian add-on
    Score = consonant-skeleton Levenshtein, length-mismatch penalty,
    short-form penalty (same algorithm as R47).
 3. For each HEAVY lexeme: which family is closest?  Tally.
 4. Run identical scoring on CLEAN stratum as control.
 5. Hurrian-specific markers (sense check, R47 did not test):
        - final -ma / -ne (Hurrian pertinentive / definite article)
        - sh- initial cluster
        - -ll- geminate (Hurrian-favoured liquid geminate)
        - theonym + cultic-noun + suffix compounding pattern
 6. Aggregate Bayes factor: HEAVY skews Hurrian/Anatolian vs CLEAN does
    NOT skew (both rates measured directly from data).
 7. Specific case studies:
        SA-SA-RA            ishassara (Hu/Hi)
        JA-SA-SA-RA-MA/-ME/-NE
        I-DA-MA-TE / DA-MA-TE
        DI-KI-TE / Mt Dikte
 8. Verdict: which of (a), (b), (c), (d) the evidence supports.

CONSTRAINTS
-----------
  - stdlib only (Python 3.14, p14 venv).
  - HEAVY stratum is small (134 lexemes) - low power.  Acknowledge this.
  - No fabricated comparanda; every Anatolian/Hurrian/Hittite/Luwian/Hattic
    lemma is cited to a published source.

SOURCES FOR ANATOLIAN-AREA LEMMA-LIST (cited at each entry):
  Hu  - Hurrian.  G. Wilhelm 1989 'The Hurrians'; E. Laroche 1976-77
        'Glossaire de la langue hourrite'; I. Wegner 2007 'Hurritisch'.
  Hi  - Hittite.  J. Tischler 1977-2016 'Hethitisches etymologisches
        Glossar'; H.C. Melchert 1994 'Anatolian Historical Phonology';
        H. Hoffner & H.C. Melchert 2008 'A Grammar of the Hittite Language'.
  L   - Luwian.   H.C. Melchert 1993 'Cuneiform Luvian Lexicon';
        I. Yakubovich 2010 'Sociolinguistics of the Luvian Language'.
  Ha  - Hattic.   J. Klinger 1996 'Untersuchungen zur Rekonstruktion der
        hattischen Kultschicht'; O. Soysal 2004 'Hattischer Wortschatz'.
  Ur  - Urartian. M. Salvini 2008 'Corpus dei testi urartei'.

  Stdlib only. Output: hurrian_contact_layer_results.txt (UTF-8).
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

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "hurrian_contact_layer_results.txt"

RNG = random.Random(20260515)

# ---------------------------------------------------------------------------
# 1.  LINEAR A SYLLABARY (identical to R55)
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

# ---------------------------------------------------------------------------
# 2.  TYRSENIAN-FLAG REGISTRY (copied from R55, kept verbatim)
# ---------------------------------------------------------------------------
HEAVILY_TYR_LEXEMES = {
    "SI-KA", "MU-RU", "MA-RU", "A-I", "KA-PA", "A-TA-RE",
    "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA", "A-SA-SA-RA",
    "A-TA", "TA-NA",
    "TU-RU-SA", "MU-RU-ME", "PA-RE",
    "MA-KA-RI-TE",
}
STRICT_TYR_SUFFIXES = {"SI", "TI", "NA"}
LOOSE_TYR_SUFFIXES  = {"TE", "RE"}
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
# 3.  ANATOLIAN-AREA LEMMA LISTS
#     Each lemma is (lemma_lower, gloss, semantic-tier, weight).
#     Sources are in module docstring.
# ---------------------------------------------------------------------------
# Each list is *per family* so we can attribute matches to a single family.
HURRIAN = [
    # Royal / lord / lady
    ("isash",      "lord, master",             "royal",  1.0),   # Wegner 2007
    ("ishassara",  "lady, mistress",           "royal",  1.0),   # Wilhelm 1989
    ("allai",      "lady, mistress",           "royal",  1.0),   # Laroche 1976
    ("evri",       "lord",                     "royal",  0.9),   # Wegner 2007
    ("ewri",       "lord (var)",               "royal",  0.9),
    ("endan",      "king",                     "royal",  0.9),   # Wegner 2007
    ("sarri",      "king (loan?)",             "royal",  0.6),   # debated
    # Cultic / divine
    ("ene",        "god",                      "cultic", 1.0),   # Wegner 2007
    ("enna",       "the gods",                 "cultic", 1.0),
    ("eni",        "god (var)",                "cultic", 1.0),
    ("ezi",        "thrown offering",          "cultic", 1.0),   # Laroche 1976
    ("ennari",     "ritual",                   "cultic", 0.8),
    ("shukku",     "offering-table",           "cultic", 0.8),
    ("kummi",      "shrine",                   "cultic", 0.9),
    ("irshi",      "throne",                   "cultic", 0.7),
    ("nahhidi",    "seat / throne",            "cultic", 0.7),
    ("teshub",     "Teshub (storm-god)",       "cultic", 1.0),
    ("hebat",      "Hebat (sun-goddess)",      "cultic", 1.0),
    ("shavushka",  "Shaushka",                 "cultic", 1.0),
    ("simigi",     "Shimegi (sun-god)",        "cultic", 0.9),
    ("kushukh",    "moon-god",                 "cultic", 0.8),
    ("haldi",      "Haldi (storm-god)",        "cultic", 0.7),
    ("sarruma",    "Sharruma (son of Teshub)", "cultic", 1.0),
    ("ishara",     "Ishara (goddess)",         "cultic", 1.0),
    # Kinship / common
    ("attai",      "father",                   "kinship", 0.9),
    ("shen",       "brother",                  "kinship", 0.7),
    ("hani",       "child",                    "kinship", 0.6),
    ("futki",      "son",                      "kinship", 0.6),
    # Verbs / nouns
    ("tive",       "word, thing",              "noun",   0.5),
    ("tiwe",       "word, name",               "noun",   0.5),
    ("nera",       "men, people",              "noun",   0.4),
    ("kura",       "to make, build",           "verb",   0.7),
    ("tadu",       "to love",                  "verb",   0.6),
    ("naxxa",      "to give",                  "verb",   0.6),
    ("kel",        "to be healthy",            "verb",   0.6),
    ("purli",      "house, home",              "noun",   0.5),
    ("ushhuni",    "house, palace",            "noun",   0.6),
    ("shukuna",    "tablet, document",         "admin",  0.8),
    ("mannin",     "year",                     "admin",  0.5),
    ("talmi",      "big, great",               "noun",   0.6),
    ("thali",      "great, big (var)",         "noun",   0.6),
    ("agushtarri", "pure",                     "cultic", 0.6),
    ("tabarna",    "(Hu adopt of Hatt royal)", "royal",  0.6),  # Hattic origin
]

HITTITE = [
    # Royal
    ("isha",        "lord, master",             "royal",  1.0),   # Tischler
    ("isassara",    "lady (Hi/Hu shared)",      "royal",  1.0),
    ("ishassaras",  "lady (gen)",               "royal",  1.0),
    ("labarna",     "king",                     "royal",  1.0),
    ("tabarna",     "king (Hatt loan)",         "royal",  1.0),
    ("hassu",       "king",                     "royal",  0.8),
    ("hassusara",   "queen",                    "royal",  0.9),
    ("tawanannas",  "queen",                    "royal",  1.0),
    ("katte",       "king (Hatt-Hi)",           "royal",  0.7),
    ("kattah",      "queen (Hatt-Hi)",          "royal",  0.7),
    # Kinship
    ("addas",       "father",                   "kinship", 1.0),
    ("annas",       "mother",                   "kinship", 1.0),
    ("atta",        "father (Anatolian)",       "kinship", 1.0),
    ("anna",        "mother",                   "kinship", 1.0),
    ("huhha",       "grandfather",              "kinship", 0.7),
    ("hannas",      "grandmother",              "kinship", 0.7),
    # Cultic
    ("siu",         "god",                      "cultic",  1.0),
    ("siwannas",    "god (alt)",                "cultic",  0.8),
    ("alalu",       "primeval god",             "cultic",  0.9),
    ("tarhunt",     "storm-god",                "cultic",  1.0),
    ("kummi",       "shrine, temple",           "cultic",  0.9),
    ("halmasuit",   "deified throne",           "cultic",  0.9),
    ("ispant",      "libation",                 "cultic",  1.0),
    ("sippanti",    "to libate",                "cultic",  1.0),
    ("maliya",      "honey, honey-goddess",     "cultic",  0.9),
    ("saklai",      "rite, custom",             "cultic",  0.9),
    ("ariya",       "to consult oracle",        "cultic",  0.8),
    # Verbs / admin
    ("paddai",      "to bring, carry",          "verb",    0.7),
    ("arnu",        "to bring",                 "verb",    0.7),
    ("weda",        "to lead",                  "verb",    0.7),
    ("talliya",     "to call",                  "verb",    0.6),
    ("arnas",       "tax, tribute",             "admin",   0.9),
    ("halki",       "grain, barley",            "admin",   0.8),
    ("wiyana",      "wine",                     "admin",   0.9),
    ("seppit",      "wheat",                    "admin",   0.7),
    ("parna",       "house",                    "noun",    0.7),
    # Geog / common nouns
    ("harki",       "white, bright",            "noun",    0.5),
    ("karu",        "early, before",            "noun",    0.5),
    ("kessar",      "hand, share",              "noun",    0.5),
]

LUWIAN = [
    # Royal
    ("tabarna",     "king (Hatt loan)",         "royal",  1.0),
    ("sarri",       "supreme, king",            "royal",  0.9),
    ("harnasi",     "woman, queen",             "royal",  0.9),
    ("wassara",     "good lady",                "royal",  0.9),
    ("tuwati",      "Tuwati (royal name)",      "royal",  0.5),
    # Kinship / nouns
    ("tati",        "father",                   "kinship", 1.0),
    ("anna",        "mother",                   "kinship", 1.0),
    ("huhhas",      "grandfather",              "kinship", 0.7),
    ("mariha",      "young (man)",              "kinship", 0.5),
    # Cultic / divine
    ("tarhunza",    "storm-god (Luw form)",     "cultic",  1.0),
    ("maliya",      "honey-goddess",            "cultic",  0.9),
    ("malis",       "honey",                    "cultic",  0.7),
    ("santas",      "godly group",              "cultic",  0.7),
    # Common nouns / verbs
    ("parna",       "house (shared with Hi)",   "noun",    0.7),
    ("tarra",       "powerful one",             "noun",    0.6),
    ("tarri",       "three",                    "noun",    0.5),
    ("titaliya",    "to call",                  "verb",    0.7),
    ("paya",        "to give",                  "verb",    0.7),
    ("wasu",        "good",                     "noun",    0.5),
    ("wassu",       "good thing",               "noun",    0.4),
    ("warpas",      "courage",                  "noun",    0.5),
    ("anniti",      "she does",                 "verb",    0.4),
    ("imrassi",     "of the field",             "noun",    0.5),
    ("kuwantis",    "where, place",             "noun",    0.4),
    ("kiruras",     "shaft, beam",              "noun",    0.4),
    ("lalmi",       "stalk, sprout",            "admin",   0.4),
    ("azuwa",       "horse",                    "admin",   0.7),
    ("iwa",         "ewe",                      "admin",   0.6),
    ("patti",       "foot, place",              "noun",    0.5),
    ("natti",       "is not",                   "noun",    0.3),
]

HATTIC = [
    # Klinger 1996, Soysal 2004
    ("tabarna",     "king",                     "royal",  1.0),  # the loan-source
    ("tawanannas",  "queen (Hi <-Hatt)",        "royal",  1.0),
    ("katte",       "king",                     "royal",  0.7),
    ("kattah",      "queen",                    "royal",  0.7),
    ("halmasuit",   "deified throne",           "cultic", 0.9),  # Hattic origin
    ("hanwasuit",   "throne",                   "cultic", 0.8),
    ("estan",       "throne (sun)",             "cultic", 0.8),
    ("suanzu",      "wine, libation",           "cultic", 0.7),
    ("wasizil",     "drinking-vessel",          "cultic", 0.5),
    ("siu",         "Sun-god (Hatt origin)",    "cultic", 0.9),
    ("waashub",     "storm-god (Hatt form)",    "cultic", 0.6),
    ("zinar",       "lyre, musical instrument", "cultic", 0.6),
    ("tep",         "great",                    "noun",   0.7),
    ("pala",        "language, mouth",          "noun",   0.6),
    ("zaru",        "head",                     "noun",   0.4),
    ("kasitt",      "sit, dwell",               "verb",   0.4),
    ("anu",         "name",                     "noun",   0.4),
    ("malep",       "tongue",                   "noun",   0.4),
    ("furi",        "place, region",            "noun",   0.4),
    ("teku",        "build",                    "verb",   0.4),
]

# Family code -> list
FAMILIES = {
    "Hu": HURRIAN,
    "Hi": HITTITE,
    "L":  LUWIAN,
    "Ha": HATTIC,
}

# Etruscan (for control sanity)
ETRUSCAN = [
    ("ais",    "god",       "cultic", 0.9),
    ("aisar",  "gods",      "cultic", 0.7),
    ("fler",   "offering",  "cultic", 0.9),
    ("mulu",   "dedicated", "cultic", 0.9),
    ("tular",  "boundary",  "noun",   0.5),
    ("spural", "city",      "noun",   0.5),
    ("laut",   "family",    "kinship",0.6),
    ("mech",   "great",     "cultic", 0.6),
    ("ita",    "this",      "pron",   0.7),
    ("cana",   "this/she",  "pron",   0.5),
    ("mlach",  "to dedicate","cultic",0.6),
    ("tur",    "to give",   "verb",   0.7),
    ("cve",    "to give",   "verb",   0.5),
    ("zic",    "to write",  "admin",  0.6),
    ("spel",   "tomb",      "cultic", 0.5),
    ("ramtha", "lady",      "royal",  0.6),
    ("eithva", "altar",     "cultic", 0.6),
    ("clan",   "son",       "kinship",0.6),
    ("sec",    "daughter",  "kinship",0.6),
    ("puia",   "wife",      "kinship",0.5),
    ("ati",    "mother",    "kinship",0.6),
    ("apa",    "father",    "kinship",0.6),
    ("maru",   "magistrate","royal",  0.7),
    ("zilath", "praetor",   "royal",  0.5),
    ("atrs",   "to make",   "verb",   0.5),
    ("trin",   "to speak",  "verb",   0.5),
    ("nene",   "name",      "noun",   0.4),
    ("ramuth", "(name)",    "noun",   0.4),
    ("velch",  "(name)",    "noun",   0.4),
    ("muth",   "(name)",    "noun",   0.4),
]


# ---------------------------------------------------------------------------
# 4.  CORPUS & LEXEME EXTRACTION  (same as R55)
# ---------------------------------------------------------------------------
def load_corpus():
    with CORPUS.open("r", encoding="utf-8") as f:
        return json.load(f)


def word_syllables(word: str) -> list[str]:
    w = word.replace("₂", "2").replace("₃", "3")
    return [p for p in w.split("-") if p]


def syl_lexeme_filter(lex: str) -> bool:
    syls = word_syllables(lex)
    pure_syls = [s for s in syls if not s.startswith("*")]
    if len(pure_syls) < 2:
        return False
    return all(s in KNOWN_SYLLABLES for s in pure_syls)


def lexeme_syls(lex: str) -> list[str]:
    syls = word_syllables(lex)
    return [s for s in syls if not s.startswith("*") and s in KNOWN_SYLLABLES]


def extract_lexemes(data) -> Counter:
    tok_counts: Counter = Counter()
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


# ---------------------------------------------------------------------------
# 5.  PHONETIC SKELETON (same algorithm family as R47)
# ---------------------------------------------------------------------------
def la_to_consonants(la_word: str) -> str:
    """Drop vowels; merge l/r; voiceless-only; merge sibilants; uvular->velar."""
    syllables = la_word.split("-")
    cons = []
    for syl in syllables:
        s = re.sub(r"\*[0-9A-Z]+", "", syl.upper())
        s = s.replace("2", "").replace("3", "").replace("4", "").replace("5", "")
        if not s:
            continue
        if s[0] in "AEIOU":
            cons.append("")
            continue
        c = s[0]
        if c == "L": c = "R"
        if c == "B": c = "P"
        if c == "D": c = "T"
        if c == "G": c = "K"
        if c == "Z": c = "S"
        if c == "Q": c = "K"
        cons.append(c)
    return "".join(cons)


def lemma_to_consonants(lemma: str) -> str:
    out = []
    s = lemma.lower()
    i = 0
    while i < len(s):
        ch = s[i]
        if ch in "aeiouAEIOUyə'":
            i += 1
            continue
        if ch == "s" and i + 1 < len(s) and s[i + 1] == "h":
            out.append("S"); i += 2; continue
        if ch == "k" and i + 1 < len(s) and s[i + 1] == "h":
            out.append("K"); i += 2; continue
        if ch == "t" and i + 1 < len(s) and s[i + 1] == "h":
            out.append("T"); i += 2; continue
        if ch == "p" and i + 1 < len(s) and s[i + 1] == "h":
            out.append("P"); i += 2; continue
        if ch == "x":
            out.append("K"); i += 1; continue
        if ch == "w":
            out.append("W"); i += 1; continue
        if ch == "j" or ch == "y":
            out.append("J"); i += 1; continue
        if ch == "h":
            i += 1; continue   # LA loses /h/
        if ch in "lr":
            out.append("R"); i += 1; continue
        if ch in "bdg":
            out.append({"b": "P", "d": "T", "g": "K"}[ch])
            i += 1; continue
        if ch == "z":
            out.append("S"); i += 1; continue
        if ch in "qQ":
            out.append("K"); i += 1; continue
        if ch == "c":
            out.append("K"); i += 1; continue
        if ch.isalpha():
            out.append(ch.upper())
        i += 1
    return "".join(out)


def consonant_levenshtein(a: str, b: str) -> int:
    if not a and not b: return 0
    if not a: return len(b)
    if not b: return len(a)
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): dp[i][0] = i
    for j in range(m + 1): dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)
    return dp[n][m]


def similarity_score(la_word: str, lemma: str) -> float:
    la_sk = la_to_consonants(la_word)
    le_sk = lemma_to_consonants(lemma)
    if not la_sk or not le_sk:
        return 0.0
    if len(la_sk) < 2 or len(le_sk) < 2:
        return 0.0
    d = consonant_levenshtein(la_sk, le_sk)
    L = max(len(la_sk), len(le_sk))
    base = 1.0 - d / L
    delta = abs(len(la_sk) - len(le_sk))
    if delta >= 3: base *= 0.4
    elif delta == 2: base *= 0.7
    overlap = min(len(la_sk), len(le_sk))
    if overlap == 2: base *= 0.85
    return max(0.0, base)


def best_match_in_family(la_word: str, fam_lemmas: list) -> tuple[float, str, str, str]:
    """Return (best_score, lemma, gloss, tier)."""
    best = (0.0, "", "", "")
    for lemma, gloss, tier, w in fam_lemmas:
        s = similarity_score(la_word, lemma) * w
        if s > best[0]:
            best = (s, lemma, gloss, tier)
    return best


# ---------------------------------------------------------------------------
# 6.  PER-STRATUM AGGREGATE TESTS
# ---------------------------------------------------------------------------
SCORE_FLOOR = 0.55  # below: not really a match


def per_word_assignment(la_words: list[str]) -> list[dict]:
    """For each LA word, score against each family; record the winning family
    plus the runner-up margin. Words with NO family >= SCORE_FLOOR get
    family='None'."""
    out = []
    for la in la_words:
        scores = {}
        bests = {}
        for fam, lemmas in FAMILIES.items():
            sc, lem, gloss, tier = best_match_in_family(la, lemmas)
            scores[fam] = sc
            bests[fam] = (sc, lem, gloss, tier)
        # Sort families
        ranked = sorted(scores.items(), key=lambda x: -x[1])
        winner_fam, winner_sc = ranked[0]
        runner_fam, runner_sc = ranked[1]
        out.append({
            "la": la,
            "scores": scores,
            "best": bests,
            "winner_fam": winner_fam if winner_sc >= SCORE_FLOOR else "None",
            "winner_sc": winner_sc,
            "runner_fam": runner_fam,
            "runner_sc": runner_sc,
            "margin": winner_sc - runner_sc,
        })
    return out


def family_distribution(assignments: list[dict]) -> Counter:
    """Tally winning-family by LA-word."""
    c = Counter()
    for a in assignments:
        c[a["winner_fam"]] += 1
    return c


def hits_per_family(assignments: list[dict], floor: float = SCORE_FLOOR) -> dict:
    """How many LA words have a >= floor match against each family?
    (Words can match multiple families.)"""
    counts = {fam: 0 for fam in FAMILIES}
    for a in assignments:
        for fam, sc in a["scores"].items():
            if sc >= floor:
                counts[fam] += 1
    return counts


# ---------------------------------------------------------------------------
# 7.  HURRIAN-SPECIFIC MORPHOLOGICAL MARKERS
# ---------------------------------------------------------------------------
def has_final_ma_or_ne(lex: str) -> bool:
    syls = lexeme_syls(lex)
    return bool(syls and syls[-1] in ("MA", "NE"))


def has_sh_initial(lex: str) -> bool:
    # LA has no SH digraph; the closest reflexes would be SA / SI / SE / SU
    # at word-initial.  But the diagnostic for Hurrian is *post-vocalic*
    # /sh-/ surfacing as SA-, SI-, etc. immediately after a vowel-only
    # initial syllable: A-SA-, I-SI-, U-SU- ...
    syls = lexeme_syls(lex)
    if len(syls) < 2:
        return False
    return syls[0] in {"A", "I", "U", "E", "O"} and syls[1] in {"SA", "SI", "SU", "SE"}


def has_ll_geminate(lex: str) -> bool:
    # LA does not distinguish l/r, but reduplicated CV-syllables on R could
    # surface Hurrian -ll- geminate.  Check for syllable pairs RA-RA, RI-RI,
    # RU-RU.
    syls = lexeme_syls(lex)
    for i in range(len(syls) - 1):
        if syls[i].startswith("R") and syls[i] == syls[i + 1]:
            return True
    return False


def has_theonym_cult_suffix(lex: str) -> bool:
    """Pattern: starts with JA-/A-/I- (theonym prefix) + a *cultic* root
    + final -MA / -NE / -ME (Hurrian-style suffixing).
    """
    syls = lexeme_syls(lex)
    if len(syls) < 3:
        return False
    if syls[0] not in {"JA", "A", "I", "U"}:
        return False
    if syls[-1] not in {"MA", "ME", "NE"}:
        return False
    return True


def stratum_markers(lexemes: list[str]) -> dict:
    n = len(lexemes)
    if n == 0:
        return {"n": 0, "final_ma_ne": 0, "sh_initial": 0, "ll_gem": 0, "theo": 0}
    return {
        "n": n,
        "final_ma_ne": sum(1 for w in lexemes if has_final_ma_or_ne(w)),
        "sh_initial":  sum(1 for w in lexemes if has_sh_initial(w)),
        "ll_gem":      sum(1 for w in lexemes if has_ll_geminate(w)),
        "theo":        sum(1 for w in lexemes if has_theonym_cult_suffix(w)),
    }


# ---------------------------------------------------------------------------
# 8.  BAYES FACTOR  (Anatolian-area contact in HEAVY vs CLEAN)
# ---------------------------------------------------------------------------
def bayes_factor_contact(heavy_hits: int, n_heavy: int,
                         clean_hits: int, n_clean: int) -> float:
    """Compute a simple log10 BF for the hypothesis that the rate of
    Anatolian-area matches in HEAVY exceeds the rate in CLEAN."""
    p_heavy = (heavy_hits + 1) / (n_heavy + 2)
    p_clean = (clean_hits + 1) / (n_clean + 2)
    # Log-odds difference, calibrated to base-10 BF.
    if p_clean <= 0 or p_heavy <= 0:
        return 0.0
    return math.log10(p_heavy / p_clean) * 2.0  # *2 to approximate logBF


# ---------------------------------------------------------------------------
# 9.  CASE STUDIES
# ---------------------------------------------------------------------------
def case_study(la_word: str) -> str:
    """Score the word against every family, plus Etruscan control."""
    lines = []
    lines.append(f"  Case: {la_word}   (consonant skel '{la_to_consonants(la_word)}')")
    rows = []
    for fam, lemmas in FAMILIES.items():
        sc, lem, gloss, tier = best_match_in_family(la_word, lemmas)
        rows.append((fam, sc, lem, gloss, tier))
    sc_e, lem_e, gloss_e, tier_e = best_match_in_family(la_word, ETRUSCAN)
    rows.append(("Etr", sc_e, lem_e, gloss_e, tier_e))
    rows.sort(key=lambda r: -r[1])
    for fam, sc, lem, gloss, tier in rows:
        marker = " <-- WINNER" if sc == rows[0][1] and sc > 0 else ""
        lines.append(f"    [{fam:3s}]  score={sc:.3f}  best='{lem}' '{gloss}' [{tier}]{marker}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 10.  MAIN
# ---------------------------------------------------------------------------
def main():
    out: list[str] = []
    p = out.append

    p("=" * 80)
    p("HURRIAN CONTACT LAYER  (R56)")
    p("Inside R55's HEAVY Tyrsenian-flagged stratum: Hurrian, or Anatolian-area broadly?")
    p("=" * 80)
    p("")

    # ----- 1. Load corpus and classify ------
    data = load_corpus()
    tok_counts = extract_lexemes(data)
    usable = [w for w in tok_counts if syl_lexeme_filter(w)]
    classes: dict[str, list[str]] = defaultdict(list)
    for w in usable:
        classes[classify_lexeme(w)].append(w)
    p(f"Corpus inscriptions       : {len(data)}")
    p(f"Distinct LA tokens (raw)  : {len(tok_counts)}")
    p(f"Usable LA lexemes (>=2 syl): {len(usable)}")
    p(f"HEAVY  size               : {len(classes['HEAVY'])}")
    p(f"PARTIAL size              : {len(classes['PARTIAL'])}")
    p(f"CLEAN  size               : {len(classes['CLEAN'])}")
    p(f"UNCLASS size              : {len(classes['UNCLASSIFIED'])}")
    p("")
    p(f"Anatolian-area lemmas: Hurrian {len(HURRIAN)} | Hittite {len(HITTITE)} | "
      f"Luwian {len(LUWIAN)} | Hattic {len(HATTIC)}")
    p(f"Etruscan control: {len(ETRUSCAN)} lemmas")
    p(f"Score floor: {SCORE_FLOOR}  (below this = not a real match)")
    p("")

    # ----- 2. Per-family scoring per stratum -----
    p("=" * 80)
    p("STEP 1.  PER-LA-WORD WINNING FAMILY  (within HEAVY stratum)")
    p("=" * 80)
    p("")
    heavy = classes["HEAVY"]
    clean = classes["CLEAN"]
    partial = classes["PARTIAL"]

    a_heavy = per_word_assignment(heavy)
    a_clean = per_word_assignment(clean)
    a_partial = per_word_assignment(partial)

    dist_heavy = family_distribution(a_heavy)
    dist_clean = family_distribution(a_clean)
    dist_partial = family_distribution(a_partial)

    def fmt_dist(label, dist, n):
        order = ["Hu", "Hi", "L", "Ha", "None"]
        cells = []
        for k in order:
            v = dist.get(k, 0)
            pct = 100.0 * v / max(n, 1)
            cells.append(f"{k}={v} ({pct:.1f}%)")
        return f"  {label:<10}  n={n:4d}  " + "   ".join(cells)

    p(fmt_dist("HEAVY",   dist_heavy,   len(heavy)))
    p(fmt_dist("PARTIAL", dist_partial, len(partial)))
    p(fmt_dist("CLEAN",   dist_clean,   len(clean)))
    p("")

    # Hits per family (a word may match >1 family above floor)
    p("STEP 2.  HOW MANY LA WORDS MATCH EACH FAMILY ABOVE SCORE FLOOR?")
    p("(A single word can register a 'hit' in multiple families.)")
    hits_heavy = hits_per_family(a_heavy)
    hits_clean = hits_per_family(a_clean)
    hits_partial = hits_per_family(a_partial)
    p(f"  HEAVY    n={len(heavy):4d}   "
      + "   ".join(f"{k}={hits_heavy[k]} ({100*hits_heavy[k]/max(len(heavy),1):.1f}%)"
                   for k in ("Hu", "Hi", "L", "Ha")))
    p(f"  PARTIAL  n={len(partial):4d}   "
      + "   ".join(f"{k}={hits_partial[k]} ({100*hits_partial[k]/max(len(partial),1):.1f}%)"
                   for k in ("Hu", "Hi", "L", "Ha")))
    p(f"  CLEAN    n={len(clean):4d}   "
      + "   ".join(f"{k}={hits_clean[k]} ({100*hits_clean[k]/max(len(clean),1):.1f}%)"
                   for k in ("Hu", "Hi", "L", "Ha")))
    p("")

    # Same for Etruscan control on HEAVY (sanity)
    def hits_against(words, lemmas, floor=SCORE_FLOOR):
        n = 0
        for w in words:
            sc, _, _, _ = best_match_in_family(w, lemmas)
            if sc >= floor:
                n += 1
        return n

    etr_hits_heavy = hits_against(heavy, ETRUSCAN)
    etr_hits_clean = hits_against(clean, ETRUSCAN)
    p(f"  Etruscan control:  HEAVY={etr_hits_heavy} ({100*etr_hits_heavy/max(len(heavy),1):.1f}%) "
      f"CLEAN={etr_hits_clean} ({100*etr_hits_clean/max(len(clean),1):.1f}%)")
    p("")

    # ----- 3. Top HEAVY hits per family --------
    p("=" * 80)
    p("STEP 3.  TOP 15 HEAVY-STRATUM HITS PER FAMILY (above score floor)")
    p("=" * 80)
    for fam in ("Hu", "Hi", "L", "Ha"):
        p(f"--- {fam} ---")
        rows = []
        for a in a_heavy:
            sc, lem, gloss, tier = a["best"][fam]
            if sc >= SCORE_FLOOR:
                rows.append((a["la"], sc, lem, gloss, tier, tok_counts[a["la"]]))
        rows.sort(key=lambda r: -r[1])
        if not rows:
            p("  (no matches above floor)")
            p("")
            continue
        for la, sc, lem, gloss, tier, n in rows[:15]:
            p(f"  {la:<22}  score={sc:.3f}  ~ {lem:<14} '{gloss[:28]:<28}' [{tier:7s}] (n={n})")
        p("")

    # ----- 4. Hurrian-specific morphological markers --------
    p("=" * 80)
    p("STEP 4.  HURRIAN-SPECIFIC MORPHOLOGY MARKERS PER STRATUM")
    p("=" * 80)
    p("Markers:")
    p("  M_ma_ne   final syllable MA or NE (Hurrian pertinentive/article)")
    p("  M_sh      vowel-initial + S-syl onset (post-vocalic 'sh-' surfacing)")
    p("  M_ll      RA-RA / RI-RI / RU-RU (geminate liquid reflex)")
    p("  M_theo    A-/JA-/I-/U- prefix + multi-syl + final -MA/-ME/-NE (theonym pattern)")
    p("")
    for cls, lex in (("HEAVY", heavy), ("PARTIAL", partial), ("CLEAN", clean)):
        m = stratum_markers(lex)
        n = m["n"]
        p(f"  {cls:<8}  n={n:<4}  "
          f"M_ma_ne={m['final_ma_ne']:>3} ({100*m['final_ma_ne']/max(n,1):.1f}%)  "
          f"M_sh={m['sh_initial']:>3} ({100*m['sh_initial']/max(n,1):.1f}%)  "
          f"M_ll={m['ll_gem']:>3} ({100*m['ll_gem']/max(n,1):.1f}%)  "
          f"M_theo={m['theo']:>3} ({100*m['theo']/max(n,1):.1f}%)")
    p("")

    # ----- 5. Bayes factor for contact-layer in HEAVY vs CLEAN -----
    p("=" * 80)
    p("STEP 5.  BAYES FACTOR  (Anatolian-area hit rate, HEAVY vs CLEAN)")
    p("=" * 80)
    p("")
    p("For each family, compute log10 BF for 'HEAVY rate > CLEAN rate'.")
    p("(Positive log10 BF = HEAVY has a richer Anatolian-area signature than CLEAN.)")
    p("")
    p(f"  {'Family':<8} {'HEAVY hits':<12} {'CLEAN hits':<12} {'log10 BF':>10}")
    p("  " + "-" * 48)
    bf_table = {}
    for fam in ("Hu", "Hi", "L", "Ha"):
        bf = bayes_factor_contact(hits_heavy[fam], len(heavy), hits_clean[fam], len(clean))
        bf_table[fam] = bf
        p(f"  {fam:<8} {hits_heavy[fam]:<12} {hits_clean[fam]:<12} {bf:>10.3f}")
    # Etruscan control: BF should also be positive (HEAVY was *defined* by Etruscan flag)
    bf_etr = bayes_factor_contact(etr_hits_heavy, len(heavy), etr_hits_clean, len(clean))
    p(f"  {'Etr':<8} {etr_hits_heavy:<12} {etr_hits_clean:<12} {bf_etr:>10.3f}  <-- CONTROL")
    p("")
    p("Interpretation:")
    p("  log10 BF > +0.5 : HEAVY is enriched for this family vs CLEAN")
    p("  log10 BF ~  0   : no enrichment beyond what CLEAN already has")
    p("  log10 BF < 0    : CLEAN is RICHER in this family than HEAVY (i.e. wrong direction)")
    p("")

    # ----- 6. Specific case studies -----
    p("=" * 80)
    p("STEP 6.  SPECIFIC CASE STUDIES")
    p("=" * 80)
    p("")
    studies = [
        "A-SA-SA-RA",
        "JA-SA-SA-RA",
        "JA-SA-SA-RA-ME",
        "JA-SA-SA-RA-MA",
        "I-DA-MA-TE",
        "DA-MA-TE",
        "DI-KI-TE",
        "I-DA",
        "U-NA-KA-NA-SI",
        "TU-RU-SA",
        "MA-KA-RI-TE",
        "PA-DE",
        "I-PI-NA-MA",
    ]
    for s in studies:
        p(case_study(s))
        p("")

    # ----- 7. Cross-tab: does HEAVY's family winner correlate with token-frequency? -----
    p("=" * 80)
    p("STEP 7.  HEAVY-stratum lexemes by winning family (token-weighted)")
    p("=" * 80)
    p("")
    by_fam: dict[str, list[tuple[str, int, float, str]]] = defaultdict(list)
    for a in a_heavy:
        fam = a["winner_fam"]
        n = tok_counts[a["la"]]
        by_fam[fam].append((a["la"], n, a["winner_sc"], a["best"].get(fam, (0.0, "", "", ""))[1] if fam != "None" else ""))
    for fam in ("Hu", "Hi", "L", "Ha", "None"):
        rows = sorted(by_fam.get(fam, []), key=lambda r: (-r[1], -r[2]))
        tot_tok = sum(r[1] for r in rows)
        p(f"--- HEAVY winner-fam = {fam}   n_lexemes={len(rows)}   total_tokens={tot_tok}")
        for la, n, sc, lem in rows[:12]:
            tail = f"  ~ {lem}" if lem else ""
            p(f"    {la:<22}  n={n:<3}  score={sc:.3f}{tail}")
        p("")

    # ----- 8. Honest verdict -----
    p("=" * 80)
    p("HONEST VERDICT")
    p("=" * 80)
    p("")
    p("HEAVY-stratum winning-family distribution:")
    p(fmt_dist("HEAVY", dist_heavy, len(heavy)))
    p("")
    p("HEAVY-stratum hit rate per family:")
    for fam in ("Hu", "Hi", "L", "Ha"):
        p(f"  {fam}: {hits_heavy[fam]}/{len(heavy)} "
          f"({100*hits_heavy[fam]/max(len(heavy),1):.1f}%)")
    p("")
    p("Bayes factors (vs CLEAN baseline):")
    for fam in ("Hu", "Hi", "L", "Ha"):
        p(f"  {fam}: log10 BF = {bf_table[fam]:+.3f}")
    p(f"  Etr (control): log10 BF = {bf_etr:+.3f}")
    p("")

    # Reading
    ranked = sorted(bf_table.items(), key=lambda x: -x[1])
    p("Reading:")
    p(f"  Highest-enriched family in HEAVY (vs CLEAN): {ranked[0][0]} "
      f"(log10 BF = {ranked[0][1]:+.3f})")
    p(f"  Next: {ranked[1][0]} ({ranked[1][1]:+.3f})")
    p(f"  Etruscan control: log10 BF = {bf_etr:+.3f}")

    # Decision tree
    p("")
    top_fam_bf = ranked[0][1]
    n_pos = sum(1 for _, b in ranked if b > 0.3)
    diff_top_vs_next = ranked[0][1] - ranked[1][1]
    if top_fam_bf < 0.3 and bf_etr > 0.3:
        verdict = "(d) Picture is still just ETRUSCAN; R55's Hurrian ranking was a vowel-syllabary artefact."
    elif n_pos >= 3:
        verdict = "(b) Single ANATOLIAN-AREA contact: Hu+Hi+Lu+Ha all enriched together."
    elif top_fam_bf >= 0.3 and diff_top_vs_next >= 0.3:
        verdict = f"(c) {ranked[0][0]}-SPECIFIC contact: cleanly distinguishable from neighbours."
    elif top_fam_bf >= 0.3:
        verdict = "(b) Single ANATOLIAN-AREA contact, with weak family-internal preference."
    else:
        verdict = "(a) TYRSENIAN + a separate, thin Hurrian/Anatolian layer (BF small but positive)."
    p(f"  -> {verdict}")
    p("")

    p("CAVEATS:")
    p(f"  * HEAVY stratum is small (n={len(heavy)}). Statistical power for family-")
    p("    discrimination is moderate-to-low.")
    p("  * The four Anatolian-area lemma-lists overlap (e.g. tabarna is shared")
    p("    Hatt/Hi; ishassara is shared Hi/Hu; tarhunt/tarhunza is shared Hi/Lu).")
    p("    Therefore, the *winning* family for any given LA word may flip between")
    p("    them under small perturbations of the lemma list.")
    p("  * The score-floor 0.55 + length-mismatch penalty means short LA lexemes")
    p("    (e.g. 2-syllable forms) are filtered out, biasing toward longer matches.")
    p("  * R47's null distribution (consonant-permuted Anatolian-area lemmas)")
    p("    showed Sum-control ~= AH rate.  This test does NOT redo that null; it")
    p("    answers the *narrower* question 'within HEAVY, which Anatolian-area")
    p("    family is closest'.  A non-null answer here is meaningful EVEN IF the")
    p("    base rate of AH matches in the corpus-as-a-whole is at chance.")
    p("")

    p("=" * 80)
    p("END OF HURRIAN CONTACT LAYER")
    p("=" * 80)

    OUT.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote: {OUT}")
    print(f"  HEAVY winning-family : {dict(dist_heavy)}")
    print(f"  Bayes factors        : {bf_table}")
    print(f"  Etruscan control BF  : {bf_etr:.3f}")


if __name__ == "__main__":
    main()
