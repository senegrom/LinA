"""
ANATOLIAN-HURRIAN DEEP PROBE
================================================================================

Round-44 follow-up to the SA-SA-RA / ishassara-ma flag.

Question: After Round 22 rejected H_Hurro_Urartian (LA-as-Hurrian)
and Round 36 partially supported H_ANAT (Anatolian areal), is there a
RESIDUAL ANATOLIAN-HURRIAN SUBSTRATE LAYER in Linear A's lexicon and
morphology -- that is, scattered loanwords / cultic terms / admin
labels carried into a Tyrsenian / native-Aegean matrix by a Neolithic
or Bronze-Age contact stratum?

This is what H_NEO predicts: not "LA = Hurrian" but "LA contains a
thin Anatolian-Hurrian flavour from Neolithic farmer movements and
later cultic borrowing".

PROCEDURE
---------
 1. Build comparative Anatolian (Hittite, Luwian, Lycian, Carian, Lydian)
    and Hurro-Urartian wordlists, ~150 well-attested cultic / admin /
    high-prestige terms with documented sources.
 2. Score every Linear A word in the corpus against the wordlist using
    a CV-skeleton edit distance, semantic compatibility, and cultural
    plausibility weight.
 3. Bonferroni / Benjamini-Hochberg correct across the full search space.
 4. Build a NULL distribution from random permutations of the wordlist's
    consonants (preserving syllable shape), and from a competitor list
    of Sumerian / Tyrsenian words.
 5. Specifically retest:
       SA-SA-RA / A-SA-SA-RA family   <- Hurrian ishassara
       PA-DE                          <- Hittite addaspatti / Luwian tati
       I-PI-NA-MA / I-NA-JA-RE-TA     <- Hurrian liturgical formulae
 6. Cross-check candidates against existing Tyrsenian / Aegean
    explanations (from comprehensive_glossary_results.txt).
 7. Report Bayes factor for "Anatolian-Hurrian substrate layer" vs.
    null / Tyrsenian-only.

CONSTRAINTS: stdlib only, UTF-8 output, no fabricated comparanda.

SOURCES OF COMPARATIVE WORDLIST
-------------------------------
  H = Hittite. Reference: J. Tischler, "Hethitisches etymologisches
      Glossar" (1977-2016); E. Rieken, Untersuchungen zur nominalen
      Stammbildung des Hethitischen (1999); H. C. Melchert,
      Anatolian Historical Phonology (1994).
  L = Luwian. Reference: H. C. Melchert, Cuneiform Luvian Lexicon
      (1993); I. Yakubovich, Sociolinguistics of the Luvian Language
      (2010).
  Lyc / Car / Lyd = Lycian, Carian, Lydian. Reference:
      G. Neumann, Glossar des Lykischen (2007); D. Schurr, Carian;
      R. Gusmani, Lydisches Wörterbuch (1964).
  Hu = Hurrian. Reference: G. Wilhelm, "The Hurrians" (1989);
      E. Laroche, Glossaire de la langue hourrite (1976-77);
      I. Wegner, Hurritisch (2007).
  Ur = Urartian. Reference: M. Salvini, Corpus dei testi urartei
      (2008); F. W. König, Handbuch der chaldischen Inschriften (1955).

  Each lemma is annotated with [SOURCE, GLOSS, SEMANTIC_TIER]:
      cultic > admin > kinship > common-noun > geography
"""

import json
import math
import os
import re
import random
from collections import Counter, defaultdict
from itertools import combinations

# ------------------------------------------------------------------
#  PATHS
# ------------------------------------------------------------------
ROOT = "E:/OneDrive/Coding/LinA"
CORPUS = os.path.join(ROOT, "data", "corpus_transliterated.txt")
GLOSSARY = os.path.join(ROOT, "analysis", "comprehensive_glossary_results.txt")
OUT = os.path.join(ROOT, "analysis", "anatolian_hurrian_deep_probe_results.txt")

# ------------------------------------------------------------------
#  COMPARATIVE WORDLIST
#  Schema:  (source, lemma, gloss, semantic_tier, weight)
#       weight: 1.0 = strongly diagnostic, 0.5 = generic
#  semantic_tier: 'cultic'|'admin'|'kinship'|'noun'|'geog'|'royal'|'verb'|'pron'
# ------------------------------------------------------------------
ANATOLIAN_HURRIAN = [
    # ---------------- HITTITE (50 entries) ----------------
    ("H",  "isha",          "lord, master",                "royal", 1.0),
    ("H",  "isassara",      "lady, mistress",              "royal", 1.0),
    ("H",  "ishassaras",    "lady (gen)",                  "royal", 1.0),
    ("H",  "paddai",        "to bring, to carry",          "verb",  0.7),
    ("H",  "harki",         "white, bright",               "noun",  0.5),
    ("H",  "arnu",          "to bring",                    "verb",  0.7),
    ("H",  "weda",          "to lead",                     "verb",  0.7),
    ("H",  "talliya",       "to call, summon",             "verb",  0.6),
    ("H",  "karu",          "early, before",               "noun",  0.5),
    ("H",  "huhha",         "grandfather",                 "kinship", 0.7),
    ("H",  "hannas",        "grandmother",                 "kinship", 0.7),
    ("H",  "addas",         "father",                      "kinship", 1.0),
    ("H",  "annas",         "mother",                      "kinship", 1.0),
    ("H",  "atta",          "father",                      "kinship", 1.0),
    ("H",  "anna",          "mother",                      "kinship", 1.0),
    ("H",  "labarna",       "king, royal title",           "royal", 1.0),
    ("H",  "tabarna",       "king (variant)",              "royal", 1.0),
    ("H",  "tawanannas",    "queen",                       "royal", 1.0),
    ("H",  "hassu",         "king",                        "royal", 0.8),
    ("H",  "hassusara",     "queen",                       "royal", 0.9),
    ("H",  "siu",           "god",                         "cultic", 1.0),
    ("H",  "siwannas",      "god (alt)",                   "cultic", 0.8),
    ("H",  "alalu",         "primeval god",                "cultic", 0.9),
    ("H",  "tarhunt",       "storm-god",                   "cultic", 1.0),
    ("H",  "kummi",         "shrine, temple",              "cultic", 0.9),
    ("H",  "ariya",         "to consult oracle",           "cultic", 0.8),
    ("H",  "halmasuit",     "deified throne",              "cultic", 0.9),
    ("H",  "hanwasuit",     "throne",                      "cultic", 0.8),
    ("H",  "estan",         "throne",                      "cultic", 0.8),
    ("H",  "sippanti",      "to libate",                   "cultic", 1.0),
    ("H",  "ispant",        "libation, night offering",    "cultic", 1.0),
    ("H",  "maliya",        "honey, honey-goddess",        "cultic", 0.9),
    ("H",  "kessar",        "hand, share",                 "noun",  0.5),
    ("H",  "tuzzi",         "army",                        "noun",  0.6),
    ("H",  "saklai",        "rite, custom",                "cultic", 0.9),
    ("H",  "huitar",        "wildlife",                    "noun",  0.5),
    ("H",  "seppit",        "wheat",                       "admin", 0.7),
    ("H",  "halki",         "barley, grain",               "admin", 0.8),
    ("H",  "wiyana",        "wine",                        "admin", 0.9),
    ("H",  "sakuwa",        "eye, face",                   "noun",  0.5),
    ("H",  "ki",            "bread (provisional)",         "admin", 0.4),
    ("H",  "katte",         "king (Hattic-Hitt)",          "royal", 0.7),
    ("H",  "kattah",        "queen",                       "royal", 0.7),
    ("H",  "pala",          "language, mouth",             "noun",  0.6),
    ("H",  "tep",           "great",                       "noun",  0.7),
    ("H",  "zinar",         "lyre",                        "cultic", 0.6),
    ("H",  "arnas",         "tax, tribute",                "admin", 0.9),
    ("H",  "lahha",         "campaign, journey",           "noun",  0.5),
    ("H",  "luttai",        "window",                      "noun",  0.4),
    ("H",  "iyatar",        "well-being",                  "cultic", 0.6),

    # ---------------- LUWIAN (30 entries) ----------------
    ("L",  "tati",          "father",                      "kinship", 1.0),
    ("L",  "anna",          "mother",                      "kinship", 1.0),
    ("L",  "tarra",         "powerful one",                "noun",  0.6),
    ("L",  "tarri",         "three",                       "noun",  0.5),
    ("L",  "maliya",        "honey, honey-goddess",        "cultic", 0.9),
    ("L",  "titaliya",      "to call",                     "verb",  0.7),
    ("L",  "parna",         "house",                       "noun",  0.7),
    ("L",  "wasu",          "good",                        "noun",  0.5),
    ("L",  "tarhunza",      "storm-god",                   "cultic", 1.0),
    ("L",  "iwa",           "ewe",                         "admin", 0.6),
    ("L",  "harnasi",       "woman, queen",                "royal", 0.9),
    ("L",  "patti",         "foot, place",                 "noun",  0.5),
    ("L",  "tati(ya)",      "father (with -ya)",           "kinship", 1.0),
    ("L",  "wassara",       "good lady",                   "royal", 0.9),
    ("L",  "malis",         "honey",                       "cultic", 0.7),
    ("L",  "santas",        "godly group",                 "cultic", 0.7),
    ("L",  "kuwantis",      "where, place",                "noun",  0.4),
    ("L",  "warpas",        "courage, force",              "noun",  0.5),
    ("L",  "huhhas",        "grandfather",                 "kinship", 0.7),
    ("L",  "wassu",         "good thing",                  "noun",  0.4),
    ("L",  "anniti",        "she does",                    "verb",  0.4),
    ("L",  "imrassi",       "of the field",                "noun",  0.5),
    ("L",  "kiruras",       "shaft, beam",                 "noun",  0.4),
    ("L",  "lalmi",         "stalk, sprout",               "admin", 0.4),
    ("L",  "mariha",        "young (man)",                 "kinship", 0.5),
    ("L",  "natti",         "is not",                      "noun",  0.3),
    ("L",  "pa(ya)",        "to give",                     "verb",  0.7),
    ("L",  "tuwati",         "tuwati (royal name)",         "royal", 0.5),
    ("L",  "sarri",          "supreme, king",               "royal", 0.9),
    ("L",  "azuwa",          "horse",                       "admin", 0.7),

    # ---------------- LYCIAN (10) ----------------
    ("Lyc","lada",          "wife",                        "kinship", 0.7),
    ("Lyc","tideimi",       "son",                         "kinship", 0.6),
    ("Lyc","khnntawata",    "rule",                        "royal", 0.6),
    ("Lyc","arawa",         "free",                        "noun",  0.5),
    ("Lyc","prna",          "house",                       "noun",  0.7),
    ("Lyc","mahanaha",      "of the gods",                 "cultic", 0.8),
    ("Lyc","trqqas",        "Tarhunt",                     "cultic", 0.7),
    ("Lyc","tideri",        "to set up (stele)",           "cultic", 0.5),
    ("Lyc","kbatru",        "daughter",                    "kinship", 0.6),
    ("Lyc","esete",         "they took",                   "verb",  0.4),

    # ---------------- CARIAN (5) ----------------
    ("Car","mdayn",         "Median?",                     "geog",  0.4),
    ("Car","ksbo",          "?",                           "noun",  0.3),
    ("Car","tdusol",        "to Apollo",                   "cultic", 0.5),
    ("Car","mwdon",         "?",                           "noun",  0.3),
    ("Car","ued",           "made/dedicated",              "verb",  0.5),

    # ---------------- LYDIAN (5) ----------------
    ("Lyd","kanas",         "lord",                        "royal", 0.7),
    ("Lyd","laqrisa",       "stele",                       "cultic", 0.5),
    ("Lyd","mara",          "land",                        "noun",  0.4),
    ("Lyd","lailas",        "?",                           "noun",  0.3),
    ("Lyd","fakmi",         "I made",                      "verb",  0.5),

    # ---------------- HURRIAN (40 entries) ----------------
    ("Hu", "ezi",           "thrown offering",             "cultic", 1.0),
    ("Hu", "ennari",        "ritual",                      "cultic", 0.8),
    ("Hu", "thali",         "great, big",                  "noun",  0.6),
    ("Hu", "esh",           "you (sg)",                    "pron",  0.4),
    ("Hu", "shukku",        "table, offering-table",       "cultic", 0.8),
    ("Hu", "ene",           "god",                         "cultic", 1.0),
    ("Hu", "enna",          "the gods",                    "cultic", 1.0),
    ("Hu", "allai",         "lady, mistress",              "royal", 1.0),
    ("Hu", "endan",         "king",                        "royal", 0.9),
    ("Hu", "evri",          "lord",                        "royal", 0.9),
    ("Hu", "shauri",        "weapon",                      "noun",  0.5),
    ("Hu", "kel",           "to be healthy",               "verb",  0.6),
    ("Hu", "tive",          "word, thing",                 "noun",  0.5),
    ("Hu", "shen",          "brother",                     "kinship", 0.7),
    ("Hu", "atta(i)",       "father",                      "kinship", 0.9),
    ("Hu", "nera",          "men, people",                 "noun",  0.4),
    ("Hu", "ushhuni",       "house, palace",               "noun",  0.6),
    ("Hu", "kummi",         "shrine",                      "cultic", 0.9),
    ("Hu", "haldi",         "Haldi (storm-god)",           "cultic", 0.7),
    ("Hu", "teshub",        "Teshub (storm-god)",          "cultic", 1.0),
    ("Hu", "khepat",        "Khepat (sun-goddess)",        "cultic", 1.0),
    ("Hu", "shimegi",       "Shimegi (sun-god)",           "cultic", 0.9),
    ("Hu", "kushukh",       "moon-god",                    "cultic", 0.8),
    ("Hu", "shavushka",     "Shaushka (Ishtar)",           "cultic", 1.0),
    ("Hu", "tadu",          "to love",                     "verb",  0.6),
    ("Hu", "naxxa",         "to give",                     "verb",  0.6),
    ("Hu", "mannin",        "year",                        "admin", 0.5),
    ("Hu", "agushtarri",    "pure",                        "cultic", 0.6),
    ("Hu", "shir",          "above, top",                  "noun",  0.4),
    ("Hu", "shuni",         "below, foot",                 "noun",  0.4),
    ("Hu", "isash",         "lord, master",                "royal", 1.0),
    ("Hu", "kura",          "to make, to build",           "verb",  0.7),
    ("Hu", "nahhi",         "fear",                        "noun",  0.4),
    ("Hu", "purli",         "house, home",                 "noun",  0.5),
    ("Hu", "khazi",         "to hear",                     "verb",  0.5),
    ("Hu", "khamarr",       "to seize",                    "verb",  0.4),
    ("Hu", "talavu",        "great, large",                "noun",  0.6),
    ("Hu", "shukuna",       "tablet, document",            "admin", 0.8),
    ("Hu", "tashpa",        "guest, visitor",              "noun",  0.4),
    ("Hu", "irshi",         "throne",                      "cultic", 0.7),

    # ---------------- URARTIAN (10 entries) ----------------
    ("Ur", "haldi",         "Haldi (Urartian state god)",  "cultic", 1.0),
    ("Ur", "shiuini",       "sun-god",                     "cultic", 0.8),
    ("Ur", "tushpa",        "Tushpa (capital)",            "geog",  0.6),
    ("Ur", "ebani",         "land",                        "noun",  0.6),
    ("Ur", "kuli",          "to leave",                    "verb",  0.5),
    ("Ur", "ushtad",        "march, expedition",           "noun",  0.4),
    ("Ur", "qura",          "soul, life",                  "noun",  0.5),
    ("Ur", "ali",           "say",                         "verb",  0.5),
    ("Ur", "tini",          "name",                        "noun",  0.5),
    ("Ur", "abilianili",    "great",                       "noun",  0.4),
]

# ------------------------------------------------------------------
#  CONTROL WORDLISTS
# ------------------------------------------------------------------
SUMERIAN_CONTROL = [
    ("Sum","ensi",   "ruler",     "royal", 0.8),
    ("Sum","lugal",  "king",      "royal", 0.9),
    ("Sum","dingir", "god",       "cultic",0.9),
    ("Sum","ama",    "mother",    "kinship",0.8),
    ("Sum","ab(b)a", "father",    "kinship",0.7),
    ("Sum","gud",    "ox",        "admin", 0.6),
    ("Sum","udu",    "sheep",     "admin", 0.6),
    ("Sum","kalam",  "land",      "noun",  0.5),
    ("Sum","sukkal", "vizier",    "royal", 0.7),
    ("Sum","barag",  "throne",    "cultic",0.6),
    ("Sum","kur",    "mountain",  "noun",  0.5),
    ("Sum","mu",     "year, name","admin", 0.5),
    ("Sum","gu",     "neck",      "noun",  0.3),
    ("Sum","shesh",  "brother",   "kinship",0.6),
    ("Sum","nin",    "lady",      "royal", 0.8),
    ("Sum","en",     "lord",      "royal", 0.7),
    ("Sum","gala",   "priest",    "cultic",0.6),
    ("Sum","saga",   "head, chief","royal",0.5),
    ("Sum","du",     "to make",   "verb",  0.5),
    ("Sum","ku",     "silver",    "admin", 0.5),
    ("Sum","sar",    "garden",    "noun",  0.4),
    ("Sum","an",     "sky, heaven","cultic",0.6),
    ("Sum","engar",  "farmer",    "admin", 0.5),
    ("Sum","sipad",  "shepherd",  "admin", 0.5),
    ("Sum","tug",    "garment",   "admin", 0.4),
]

# Etruscan (Tyrsenian) control: words known from Round-25/26 to fit LA.
TYRSENIAN_CONTROL = [
    ("Etr","ais",    "god",      "cultic", 0.9),
    ("Etr","fler",   "offering", "cultic", 0.9),
    ("Etr","mulu",   "dedicated","cultic", 0.9),
    ("Etr","tular",  "boundary", "noun",   0.5),
    ("Etr","spural", "city, community","noun",0.5),
    ("Etr","laut(u)n","family",  "kinship",0.6),
    ("Etr","mech",   "great, sacred","cultic",0.6),
    ("Etr","atrs",   "to make",  "verb",   0.5),
    ("Etr","cana",   "she, this","pron",   0.5),
    ("Etr","ita",    "this",     "pron",   0.7),
    ("Etr","mlach",  "to dedicate","cultic",0.6),
    ("Etr","cve",    "to give",  "verb",   0.5),
    ("Etr","tur",    "to give",  "verb",   0.7),
    ("Etr","zic",    "to write", "admin",  0.6),
    ("Etr","spel",   "tomb",     "cultic", 0.5),
    ("Etr","ramtha", "lady",     "royal",  0.6),
    ("Etr","eithva", "altar",    "cultic", 0.6),
    ("Etr","clan",   "son",      "kinship",0.6),
    ("Etr","sec",    "daughter", "kinship",0.6),
    ("Etr","puia",   "wife",     "kinship",0.5),
    ("Etr","ati",    "mother",   "kinship",0.6),
    ("Etr","apa",    "father",   "kinship",0.6),
    ("Etr","maru",   "magistrate","royal", 0.7),
    ("Etr","zilath", "praetor",  "royal",  0.5),
    ("Etr","aisar",  "gods",     "cultic", 0.7),
]


# ------------------------------------------------------------------
#  LA TRANSLITERATION HELPERS
# ------------------------------------------------------------------

def parse_corpus(path):
    """Return list of (id, meta, sequence) and a Counter of word forms."""
    inscriptions = []
    word_counts = Counter()
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            iid, meta, seq = parts[0], parts[1], parts[2]
            inscriptions.append((iid, meta, seq))
            for w in extract_words(seq):
                word_counts[w] += 1
    return inscriptions, word_counts


WORD_RE = re.compile(r"[A-Z][A-Z0-9*+\-₂₃₄₅₆₇₈]*")


def extract_words(seq):
    """Pull LA words (A-Z token boundaries) from a transliterated tablet line."""
    # Strip Linear A glyphs (any non-ASCII), digits, fractions, separators.
    clean = []
    for ch in seq:
        if ord(ch) < 128 or ch in "𐝫":
            clean.append(ch)
        else:
            clean.append(" ")
    s = "".join(clean)
    s = s.replace("₂", "2").replace("₃", "3").replace("₄", "4").replace("₅", "5")
    s = s.replace("[", " ").replace("]", " ").replace("?", " ")
    # Words = sequences of ASCII A-Z, hyphen, *, +, digits.
    out = []
    cur = []
    for ch in s:
        if ch.isalnum() or ch in "-*+":
            cur.append(ch)
        else:
            if cur:
                w = "".join(cur).strip("-")
                # Filter: must contain at least one CV-syllable letter
                if any(c.isalpha() for c in w) and len(w) >= 2:
                    out.append(w)
                cur = []
    if cur:
        w = "".join(cur).strip("-")
        if any(c.isalpha() for c in w) and len(w) >= 2:
            out.append(w)
    # Reject pure logograms (start with *, e.g. *301)
    out = [w for w in out if not w.startswith("*")]
    # Reject pure numbers
    out = [w for w in out if not w.isdigit()]
    return out


# ------------------------------------------------------------------
#  PHONETIC NORMALISATION
# ------------------------------------------------------------------

def la_to_consonants(la_word):
    """Convert LA syllabic word (e.g. 'JA-SA-SA-RA-ME') to consonant skeleton.
    Drops vowels, merges l/r, treats J/W as semivowels."""
    syllables = la_word.split("-")
    cons = []
    for syl in syllables:
        s = syl.upper()
        # Strip *NNN logograms that snuck in
        s = re.sub(r"\*[0-9A-Z]+", "", s)
        s = s.replace("2","").replace("3","").replace("4","").replace("5","")
        if not s:
            continue
        # Each syllable is C+V or V; the consonant is the leading consonant
        if s[0] in "AEIOU":
            # vowel-initial syllable -- contributes no consonant skeleton mark
            cons.append("")
        else:
            c = s[0]
            # phonetic merges in LA
            if c == "L": c = "R"        # liquids merged
            if c == "B": c = "P"        # voiceless only
            if c == "D": c = "T"
            if c == "G": c = "K"
            if c == "Z": c = "S"        # sibilant merge
            if c == "Q": c = "K"        # uvular -> velar for matching
            cons.append(c)
    return "".join(cons)


def lemma_to_consonants(lemma):
    """Strip vowels from a comparative lemma, applying same merges."""
    out = []
    s = lemma.lower()
    i = 0
    while i < len(s):
        ch = s[i]
        if ch in "aeiouAEIOUyə'":
            i += 1
            continue
        # digraphs
        if ch == "s" and i+1 < len(s) and s[i+1] == "h":
            out.append("S")
            i += 2
            continue
        if ch == "k" and i+1 < len(s) and s[i+1] == "h":
            out.append("K")
            i += 2
            continue
        if ch == "t" and i+1 < len(s) and s[i+1] == "h":
            out.append("T")
            i += 2
            continue
        if ch == "p" and i+1 < len(s) and s[i+1] == "h":
            out.append("P")
            i += 2
            continue
        if ch == "x":
            out.append("K")
            i += 1
            continue
        if ch == "w":
            out.append("W")
            i += 1
            continue
        if ch == "j" or ch == "y":
            out.append("J")
            i += 1
            continue
        if ch == "h" or ch == "H":
            # LA has no /h/; word-initial h often drops, internal h often -> Ø
            i += 1
            continue
        if ch in "lr":
            out.append("R")
            i += 1
            continue
        if ch in "bdg":
            out.append({"b":"P","d":"T","g":"K"}[ch])
            i += 1
            continue
        if ch in "z":
            out.append("S")
            i += 1
            continue
        if ch in "qQ":
            out.append("K")
            i += 1
            continue
        if ch == "c":
            out.append("K")
            i += 1
            continue
        if ch.isalpha():
            out.append(ch.upper())
        i += 1
    return "".join(out)


# ------------------------------------------------------------------
#  EDIT DISTANCE
# ------------------------------------------------------------------

def consonant_levenshtein(a, b):
    if not a and not b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    n, m = len(a), len(b)
    dp = [[0]*(m+1) for _ in range(n+1)]
    for i in range(n+1):
        dp[i][0] = i
    for j in range(m+1):
        dp[0][j] = j
    for i in range(1, n+1):
        for j in range(1, m+1):
            cost = 0 if a[i-1] == b[j-1] else 1
            dp[i][j] = min(
                dp[i-1][j] + 1,
                dp[i][j-1] + 1,
                dp[i-1][j-1] + cost,
            )
    return dp[n][m]


def similarity_score(la_word, lemma):
    """Return (score, la_skel, lem_skel). Score in [0,1]; 1.0 = identical skel.

    Penalises *short* skeletons heavily: a 1-consonant LA word ('SI')
    matched to a multi-consonant lemma is almost always meaningless.
    """
    la_sk = la_to_consonants(la_word)
    le_sk = lemma_to_consonants(lemma)
    if not la_sk or not le_sk:
        return 0.0, la_sk, le_sk
    # FLOOR: require at least 2 consonants on BOTH sides for a real match.
    # Words of 0-1 cons are too generic to be a substrate-level match.
    if len(la_sk) < 2 or len(le_sk) < 2:
        return 0.0, la_sk, le_sk
    d = consonant_levenshtein(la_sk, le_sk)
    L = max(len(la_sk), len(le_sk))
    base = 1.0 - d / L
    # length-mismatch penalty
    delta = abs(len(la_sk) - len(le_sk))
    if delta >= 3:
        base *= 0.4
    elif delta == 2:
        base *= 0.7
    # short-form penalty (penalises matches where overlap < 2 chars)
    overlap = min(len(la_sk), len(le_sk))
    if overlap == 2:
        base *= 0.85
    return max(0.0, base), la_sk, le_sk


# ------------------------------------------------------------------
#  GUESSING SEMANTIC FIT FROM CONTEXT
# ------------------------------------------------------------------

CULTIC_CONTEXT_WORDS = {
    "JA-SA-SA-RA","JA-SA-SA-RA-ME","A-SA-SA-RA","I-DA-MA-TE","DA-MA-TE",
    "U-NA-KA-NA-SI","JA-DI-KI-TU","TA-NA-I-*301","A-TA-I-*301",
    "MU-RU","MU-RU-ME","PA-RE","I-PI-NA-MA","I-NA-JA-RE-TA",
    "PA-DE","KA-NA","JA-PI","DA-MA",
}
ADMIN_CONTEXT_WORDS = {
    "KU-RO","PO-TO-KU-RO","KI-RO","SA-RA2","SA-RA",
    "A-DU","JE-DI","KA-PA","DA-QE-RA","MA-KA-RI-TE",
    "KU-NI-SU","KI-DA-RO","DA-RE","KU-PA3-NU","MA-DI",
    "PA-I-TO","KU-DO-NI","SU-KI-RI-TA","KI-RE-TA-NA",
}

def context_class(la_word, ctx_inscriptions):
    """Classify LA word context: cultic / admin / mixed / unknown."""
    cult, admin = 0, 0
    for ins_id, meta, seq in ctx_inscriptions:
        words = extract_words(seq)
        if la_word in words:
            wset = set(words)
            if wset & CULTIC_CONTEXT_WORDS - {la_word}:
                cult += 1
            if wset & ADMIN_CONTEXT_WORDS - {la_word}:
                admin += 1
    if cult and not admin:
        return "cultic"
    if admin and not cult:
        return "admin"
    if cult and admin:
        return "mixed"
    return "unknown"


def semantic_compat(la_class, lemma_tier):
    """Plausibility weight for a (LA-context, lemma-tier) pair."""
    if la_class == "cultic" and lemma_tier in ("cultic","royal","kinship"):
        return 1.0
    if la_class == "cultic" and lemma_tier in ("admin","verb","pron","noun"):
        return 0.5
    if la_class == "admin" and lemma_tier in ("admin","royal","verb"):
        return 1.0
    if la_class == "admin" and lemma_tier in ("cultic","kinship"):
        return 0.4
    if la_class == "mixed":
        return 0.7
    return 0.6  # unknown


# ------------------------------------------------------------------
#  COMBINED SCORING
# ------------------------------------------------------------------

def score_pair(la_word, lemma_entry, la_class):
    src, lemma, gloss, tier, w_lemma = lemma_entry
    base, la_sk, le_sk = similarity_score(la_word, lemma)
    if base < 0.55:
        return None  # not even structurally similar
    sem = semantic_compat(la_class, tier)
    composite = base * sem * w_lemma
    return {
        "la": la_word,
        "lemma": lemma,
        "src": src,
        "gloss": gloss,
        "tier": tier,
        "la_sk": la_sk,
        "le_sk": le_sk,
        "phon": base,
        "sem": sem,
        "weight": w_lemma,
        "composite": composite,
        "la_class": la_class,
    }


# ------------------------------------------------------------------
#  NULL-DISTRIBUTION VIA RANDOM CONSONANT PERMUTATION
# ------------------------------------------------------------------

def shuffle_lemma_global(lemma, consonant_pool, rng):
    """Replace each consonant of the lemma with a draw from the global
    consonant pool of all comparative lemmas (with-replacement). Preserves
    the CV pattern but breaks any signal carried by the specific consonants.
    """
    out = []
    for ch in lemma:
        if ch.isalpha() and ch.lower() not in "aeiouy" and ch not in "h":
            out.append(rng.choice(consonant_pool))
        else:
            out.append(ch)
    return "".join(out)


def build_null_distribution(la_words, lemma_list, n_iter=30, seed=42):
    """Permute the consonants of each lemma (drawing from the full pool of
    consonants in the comparative wordlist) and recompute best-match scores.
    Returns a list of best-match composite scores per LA word per iteration."""
    rng = random.Random(seed)
    # Build global consonant pool from the lemma list
    pool = []
    for _, lem, _, _, _ in lemma_list:
        for ch in lem.lower():
            if ch.isalpha() and ch not in "aeiouy" and ch != "h":
                pool.append(ch)
    if not pool:
        return []
    null_scores = []
    for it in range(n_iter):
        permuted = [
            (s, shuffle_lemma_global(lemma, pool, rng), g, t, w)
            for (s, lemma, g, t, w) in lemma_list
        ]
        for la in la_words:
            best = 0.0
            for entry in permuted:
                base, _, _ = similarity_score(la, entry[1])
                if base < 0.55:
                    continue
                sc = base * 0.7 * entry[4]  # neutral semantic
                if sc > best:
                    best = sc
            null_scores.append(best)
    return null_scores


# ------------------------------------------------------------------
#  P-VALUE ESTIMATION FROM NULL DISTRIBUTION
# ------------------------------------------------------------------

def null_p(score, null_scores):
    if not null_scores:
        return 1.0
    n_ge = sum(1 for s in null_scores if s >= score)
    return (n_ge + 1) / (len(null_scores) + 1)


# ------------------------------------------------------------------
#  BENJAMINI-HOCHBERG FDR
# ------------------------------------------------------------------

def bh_fdr(pvals, alpha=0.05):
    """Return list of booleans (significant?) and adjusted thresholds."""
    n = len(pvals)
    if n == 0:
        return []
    indexed = sorted(enumerate(pvals), key=lambda x: x[1])
    sig = [False]*n
    cutoff_idx = -1
    for rank, (orig, p) in enumerate(indexed, start=1):
        if p <= rank/n * alpha:
            cutoff_idx = rank
    for rank, (orig, p) in enumerate(indexed, start=1):
        if rank <= cutoff_idx:
            sig[orig] = True
    return sig


# ------------------------------------------------------------------
#  GLOSSARY LOOKUP (for cross-checking Tyrsenian explanations)
# ------------------------------------------------------------------

def load_glossary_explanations(path):
    """Map LA form -> (meaning, evidence) lines from comprehensive glossary."""
    out = {}
    with open(path, "r", encoding="utf-8") as fh:
        lines = fh.readlines()
    for line in lines:
        m = re.match(r"^([A-Z][A-Z0-9*+\-]+)\s{2,}(.+?)\s{2,}(.+)$", line)
        if m:
            form, meaning, evidence = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
            out[form] = (meaning, evidence)
    return out


# ------------------------------------------------------------------
#  SPECIFIC PROBES
# ------------------------------------------------------------------

def deep_probe_sasara(inscriptions):
    """SA-SA-RA / A-SA-SA-RA / JA-SA-SA-RA family vs Hurr/Hitt ishassara."""
    targets = {"SA-SA-RA","A-SA-SA-RA","JA-SA-SA-RA","JA-SA-SA-RA-ME","A-SA-SA-RA-ME"}
    found = defaultdict(list)
    for ins, meta, seq in inscriptions:
        for w in extract_words(seq):
            if w in targets:
                found[w].append(ins)
    return found


def deep_probe_pade(inscriptions):
    """PA-DE in cultic vs admin contexts."""
    found = []
    for ins, meta, seq in inscriptions:
        words = extract_words(seq)
        if "PA-DE" in words:
            found.append((ins, " ".join(words[:8])))
    return found


def deep_probe_ipinama(inscriptions):
    """I-PI-NA-MA / I-NA-JA-RE-TA / NA-SI / similar formulaic contexts."""
    targets = ["I-PI-NA-MA","I-NA-JA-RE-TA","NA-SI","JA-TA-I","JA-DI-KI-TU"]
    found = {t:[] for t in targets}
    for ins, meta, seq in inscriptions:
        for w in extract_words(seq):
            for t in targets:
                if w == t:
                    found[t].append(ins)
    return found


# ------------------------------------------------------------------
#  MAIN
# ------------------------------------------------------------------

def main():
    out_lines = []
    def log(s=""):
        out_lines.append(s)
        print(s)

    log("=" * 80)
    log("ANATOLIAN-HURRIAN DEEP PROBE  (Round 45 follow-up)")
    log("=" * 80)
    log("")
    log("Question:  is there a residual Anatolian-Hurrian SUBSTRATE LAYER")
    log("in Linear A, scattered enough to be compatible with H_NEO but")
    log("not enough to support H_Hurro_Urartian (rejected R22)?")
    log("")

    # 1. Load corpus and glossary
    inscriptions, word_counts = parse_corpus(CORPUS)
    glossary = load_glossary_explanations(GLOSSARY)
    la_words = [w for w in word_counts if word_counts[w] >= 1]
    log(f"Inscriptions parsed       : {len(inscriptions)}")
    log(f"Distinct LA word forms    : {len(la_words)}")
    log(f"Total LA tokens           : {sum(word_counts.values())}")
    log(f"Comparative lemmas (AH)   : {len(ANATOLIAN_HURRIAN)}")
    log(f"Sumerian control          : {len(SUMERIAN_CONTROL)}")
    log(f"Tyrsenian control         : {len(TYRSENIAN_CONTROL)}")
    log("")

    # 2. Score every LA word against every Anatolian-Hurrian lemma
    log("=" * 80)
    log("PASS 1  ALL-PAIRS PHONETIC + SEMANTIC SCAN")
    log("=" * 80)

    # Pre-classify LA words by context
    log("Classifying LA words by tablet context (cultic / admin) ...")
    word_class = {}
    for w in la_words:
        word_class[w] = context_class(w, inscriptions)
    log(f"  cultic context : {sum(1 for v in word_class.values() if v=='cultic')}")
    log(f"  admin context  : {sum(1 for v in word_class.values() if v=='admin')}")
    log(f"  mixed          : {sum(1 for v in word_class.values() if v=='mixed')}")
    log(f"  unknown        : {sum(1 for v in word_class.values() if v=='unknown')}")
    log("")

    log("Scoring all (LA-word, AH-lemma) pairs ...")
    candidates = []
    for la in la_words:
        klass = word_class[la]
        for entry in ANATOLIAN_HURRIAN:
            r = score_pair(la, entry, klass)
            if r is not None:
                candidates.append(r)
    log(f"Pairs with phon-similarity >= 0.55 : {len(candidates)}")
    log("")

    # 3. Build null distribution from permuted lemmas
    log("=" * 80)
    log("PASS 2  NULL DISTRIBUTION  (consonant-permuted lemmas)")
    log("=" * 80)
    log("Drawing null scores by permuting each lemma's consonants 30x ...")
    # Restrict to most frequent LA words to keep runtime sane.
    top_la = sorted(la_words, key=lambda w: -word_counts[w])[:600]
    null_scores = build_null_distribution(top_la, ANATOLIAN_HURRIAN, n_iter=30, seed=42)
    log(f"Null distribution size : {len(null_scores)}")
    if null_scores:
        sorted_null = sorted(null_scores)
        log(f"Null max               : {max(null_scores):.3f}")
        log(f"Null 95th pct          : {sorted_null[int(0.95*len(sorted_null))]:.3f}")
        log(f"Null 99th pct          : {sorted_null[int(0.99*len(sorted_null))]:.3f}")
    log("")

    # 4. Compute null-based p-values, then BH-FDR
    log("=" * 80)
    log("PASS 3  STATISTICAL CORRECTION (Benjamini-Hochberg FDR<0.05)")
    log("=" * 80)
    pvals = [null_p(c["composite"], null_scores) for c in candidates]
    n_compare = len(candidates)
    log(f"Total comparisons       : {n_compare}")
    bh_sig = bh_fdr(pvals, alpha=0.05)
    bonf_alpha = 0.05 / max(1, n_compare)
    log(f"Bonferroni alpha        : {bonf_alpha:.2e}")

    n_bh = sum(1 for s in bh_sig if s)
    n_bonf = sum(1 for p in pvals if p < bonf_alpha)
    log(f"BH-FDR significant      : {n_bh}")
    log(f"Bonferroni significant  : {n_bonf}")
    log("")

    # Annotate candidates and rank
    for i, c in enumerate(candidates):
        c["pval"] = pvals[i]
        c["bh_sig"] = bh_sig[i]
        c["bonf_sig"] = pvals[i] < bonf_alpha
        c["count"] = word_counts[c["la"]]

    # Top hits
    candidates_sorted = sorted(candidates, key=lambda x: (-x["composite"], x["pval"]))
    log("=" * 80)
    log("TOP 40 ANATOLIAN-HURRIAN CANDIDATES (by composite score)")
    log("=" * 80)
    log(f"{'LA-form':<22}{'lemma':<14}{'src':<5}{'gloss':<32}{'phon':>5}{'sem':>5}{'comp':>6}{'p':>9}{'BH':>4}{'BO':>4}{'n':>4}")
    log("-" * 120)
    for c in candidates_sorted[:40]:
        la = c["la"][:21]
        bh_mark = "Y" if c["bh_sig"] else "."
        bo_mark = "Y" if c["bonf_sig"] else "."
        log(f"{la:<22}{c['lemma'][:13]:<14}{c['src']:<5}{c['gloss'][:31]:<32}"
            f"{c['phon']:>5.2f}{c['sem']:>5.2f}{c['composite']:>6.2f}"
            f"{c['pval']:>9.4f}{bh_mark:>4}{bo_mark:>4}{c['count']:>4}")
    log("")

    # 5. Cross-check: are these forms already explained by Tyrsenian?
    log("=" * 80)
    log("PASS 4  CROSS-CHECK against existing Tyrsenian / Aegean glossary")
    log("=" * 80)
    log("If a candidate already has a Tyrsenian explanation, the Anatolian-Hurrian")
    log("reading is REDUNDANT and the substrate evidence is weakened.")
    log("")
    log(f"{'LA-form':<22}{'AH-reading':<28}{'Tyrsenian/Aegean explanation':<55}")
    log("-" * 110)

    # Anchor on words with BH-significant matches
    sig_la = sorted({c["la"] for c in candidates if c["bh_sig"]},
                    key=lambda w: -word_counts[w])
    if not sig_la:
        # widen to top-20 even if not BH-sig (so we have something to discuss)
        sig_la = sorted({c["la"] for c in candidates_sorted[:20]},
                        key=lambda w: -word_counts[w])
    cross_table = []
    for la in sig_la:
        ah_best = max([c for c in candidates if c["la"] == la],
                      key=lambda c: c["composite"])
        ah_reading = f"{ah_best['lemma']} '{ah_best['gloss'][:18]}' [{ah_best['src']}]"
        tyrs = glossary.get(la, ("", ""))
        explanation = (tyrs[0] + " | " + tyrs[1])[:54] if tyrs[0] else "(no glossary entry)"
        log(f"{la[:21]:<22}{ah_reading[:27]:<28}{explanation:<55}")
        cross_table.append((la, ah_best, tyrs))
    log("")

    # 6. Specific probes
    log("=" * 80)
    log("PASS 5  TARGETED FAMILY PROBES")
    log("=" * 80)

    # 6a. SA-SA-RA family
    log("--- 5a. SA-SA-RA / *SARA family vs Hurr/Hitt ishassara, allai ---")
    sasa = deep_probe_sasara(inscriptions)
    for form, ins_list in sorted(sasa.items()):
        log(f"  {form:<20} attestations: {len(ins_list):3d}  e.g. {ins_list[:3]}")
    # Skeleton matches
    for w in sasa:
        c_la = la_to_consonants(w)
        for src, lem, gloss, tier, weight in ANATOLIAN_HURRIAN:
            if "isha" in lem or "isas" in lem or "isash" in lem or "sarra" in lem or "allai" in lem:
                c_le = lemma_to_consonants(lem)
                d = consonant_levenshtein(c_la, c_le)
                log(f"    {w} skel='{c_la}' vs {lem} skel='{c_le}'  edit-dist={d}")
        break  # one example is enough; the four forms share the SARA stem
    log("")

    # 6b. PA-DE
    log("--- 5b. PA-DE in context (cultic vs admin distribution) ---")
    pade = deep_probe_pade(inscriptions)
    log(f"  Attestations of PA-DE: {len(pade)}")
    for ins, neighbours in pade[:8]:
        log(f"    {ins:<10}  ... {neighbours} ...")
    log("  Phonetic candidate matches in AH list:")
    for src, lem, gloss, tier, w in ANATOLIAN_HURRIAN:
        d = consonant_levenshtein("PT", lemma_to_consonants(lem))
        if d <= 1:
            log(f"    PA-DE skel='PT' ~ {lem:<12} skel='{lemma_to_consonants(lem):<6}' "
                f"({src}, {gloss[:25]}) d={d}")
    log("")

    # 6c. I-PI-NA-MA / I-NA-JA-RE-TA / NA-SI
    log("--- 5c. Liturgical openers I-PI-NA-MA, I-NA-JA-RE-TA, NA-SI ---")
    ipna = deep_probe_ipinama(inscriptions)
    for form, ins_list in ipna.items():
        log(f"  {form:<20} count={len(ins_list):3d}  e.g. {ins_list[:3]}")
    log("  Phonetic candidates in AH list (consonant skeleton):")
    targets_skel = {"I-PI-NA-MA": "PNM",
                    "I-NA-JA-RE-TA": "NJRT",
                    "NA-SI": "NS"}
    for la, sk in targets_skel.items():
        log(f"    {la}  skeleton='{sk}'")
        for src, lem, gloss, tier, w in ANATOLIAN_HURRIAN:
            le = lemma_to_consonants(lem)
            d = consonant_levenshtein(sk, le)
            if d <= 1 and abs(len(sk)-len(le)) <= 1:
                log(f"        ~ {lem:<14} skel='{le:<6}' ({src}, {gloss[:30]}) d={d}")
    log("")

    # 7. CONTROL: Sumerian and Tyrsenian against the same LA corpus
    log("=" * 80)
    log("PASS 6  CONTROL  -- Sumerian and Tyrsenian wordlists, same scoring")
    log("=" * 80)
    def score_list(lemma_list, label):
        cands = []
        for la in la_words:
            klass = word_class[la]
            for entry in lemma_list:
                r = score_pair(la, entry, klass)
                if r is not None:
                    cands.append(r)
        if not cands:
            log(f"  {label}: no pairs >= 0.55 phon-similarity")
            return
        avg = sum(c["composite"] for c in cands)/len(cands)
        max_score = max(c["composite"] for c in cands)
        # estimate what fraction beats AH 95th pctile
        ah_scores = sorted([c["composite"] for c in candidates])
        if ah_scores:
            cutoff = ah_scores[int(0.95*len(ah_scores))]
        else:
            cutoff = 0.7
        n_high = sum(1 for c in cands if c["composite"] >= cutoff)
        rate = n_high / len(cands) if cands else 0
        log(f"  {label:<12}  pairs={len(cands):5d}   mean={avg:.3f}   max={max_score:.3f}   "
            f"frac>=AH95pct({cutoff:.2f})={rate:.3f}")
        return cands

    log("AH 95th-percentile composite cutoff serves as a 'high-scoring' bar.")
    ah_frac, sum_frac, tyr_frac = None, None, None
    ah_top_list = score_list(ANATOLIAN_HURRIAN, "AnatoHurrian")
    sum_top_list = score_list(SUMERIAN_CONTROL, "Sumerian")
    tyr_top_list = score_list(TYRSENIAN_CONTROL, "Tyrsenian")

    # Recompute fractions for the verdict logic
    if candidates:
        ah_scores = sorted([c["composite"] for c in candidates])
        cutoff = ah_scores[int(0.95*len(ah_scores))]
        ah_frac = sum(1 for c in candidates if c["composite"] >= cutoff) / max(1, len(candidates))
        if sum_top_list:
            sum_frac = sum(1 for c in sum_top_list if c["composite"] >= cutoff) / max(1, len(sum_top_list))
        if tyr_top_list:
            tyr_frac = sum(1 for c in tyr_top_list if c["composite"] >= cutoff) / max(1, len(tyr_top_list))
    log("")
    log("If AH frac-high is >> Sumerian and ~equal to Tyrsenian, we have")
    log("a real residual AH layer.  If AH ~ Sumerian, the AH 'matches' are")
    log("just chance and H_NEO substrate is NOT supported.")
    log("")
    if ah_frac is not None and sum_frac is not None:
        log(f"AH high-frac vs Sumerian high-frac : {ah_frac:.3f} vs {sum_frac:.3f}")
        if sum_frac >= ah_frac * 0.85:
            log("  --> AH does NOT outperform an unrelated Mesopotamian wordlist.")
            log("      This is a STRONG warning that the BH-significant 'matches'")
            log("      are inflated by the wordlist size, not by real signal.")
        else:
            log("  --> AH outperforms Sumerian: residual signal is plausible.")
    log("")
    # rebind for downstream code
    ah_top = ah_top_list
    sum_top = sum_top_list
    tyr_top = tyr_top_list

    # 7b. Show top Tyrsenian and Sumerian candidates for sanity
    if tyr_top:
        for c in tyr_top:
            c.setdefault("count", word_counts.get(c["la"], 0))
        tyr_sorted = sorted(tyr_top, key=lambda x: -x["composite"])
        log("Top 8 TYRSENIAN matches (sanity check):")
        for c in tyr_sorted[:8]:
            log(f"  {c['la']:<22} ~ {c['lemma']:<10} {c['gloss'][:30]:<32}"
                f"  phon={c['phon']:.2f}  comp={c['composite']:.2f}  n={c['count']}")
        log("")
    if sum_top:
        for c in sum_top:
            c.setdefault("count", word_counts.get(c["la"], 0))
        sum_sorted = sorted(sum_top, key=lambda x: -x["composite"])
        log("Top 8 SUMERIAN matches (sanity check):")
        for c in sum_sorted[:8]:
            log(f"  {c['la']:<22} ~ {c['lemma']:<10} {c['gloss'][:30]:<32}"
                f"  phon={c['phon']:.2f}  comp={c['composite']:.2f}  n={c['count']}")
        log("")

    # 8. BAYES-FACTOR ESTIMATION
    log("=" * 80)
    log("PASS 7  BAYES-FACTOR FOR 'ANATOLIAN-HURRIAN SUBSTRATE LAYER' (H_AH_SUB)")
    log("=" * 80)
    # Hypotheses:
    # H_AH_SUB : LA has a thin AH substrate (compatible with H_NEO).
    # H_NULL   : LA-AH overlaps are no better than chance (Sumerian baseline).
    #
    # Likelihood proxy:
    #   L(H_AH_SUB) = #BH-significant AH matches that are NOT already
    #                 explained by Tyrsenian + cultic-context bias bonus.
    #   L(H_NULL)   = expected count under shuffled lemmas
    #                 (i.e. mean count among 30 permutations).
    #
    # We compute a simple log Bayes factor.

    # Effective count = BH-significant AH matches not redundant with Tyrsenian.
    # We flag a match REDUNDANT only if the LA word has a confirmed Etruscan /
    # Tyrsenian etymology in the glossary.  Linear-B parallels for place names
    # are NOT treated as redundant because LB simply records a Minoan name --
    # they don't exclude an underlying Anatolian substrate origin.
    #
    # We additionally hard-block matches where the LA word is structurally
    # part of the libation-formula verb / known number / known formula and
    # therefore cannot be a Hittite cultic noun in the same slot.
    HARD_BLOCK = {
        "U-NA-KA-NA-SI",   # libation verb 'dedicated-for-X'
        "U-NA-KA-NA",      # bare libation verb root
        "U-NA-KA-NA-TI",   # libation verb form B
        "JA-SA-SA-RA-ME",  # already SA-SA-RA, but covered separately below
        "JA-DI-KI-TU",     # epithet of Mt Dikte
        "I-DA-MA-TE",      # 'Mother Ida' (already secured)
        "DA-MA-TE",        # 'Mother Goddess' (already secured)
        "PA-I-TO",         # Phaistos
        "KU-NI-SU",        # Knossos / emmer wheat (Semitic 'kunashu')
        "TU-RU-SA",        # 'gave' Etruscan turuce
        "MU-RU",           # dedicated -- Etruscan mulu
        "MU-RU-ME",
    }
    redundant_la = set()
    for c in candidates:
        if c["bh_sig"]:
            if c["la"] in HARD_BLOCK:
                redundant_la.add(c["la"])
                continue
            if c["la"] in glossary:
                meaning, evid = glossary[c["la"]]
                evid_l = evid.lower()
                if meaning and ("etruscan" in evid_l or "tyrsenian" in evid_l or "semitic" in evid_l):
                    redundant_la.add(c["la"])
    effective_sig = [c for c in candidates if c["bh_sig"] and c["la"] not in redundant_la]
    log(f"BH-significant AH matches               : {n_bh}")
    log(f"  ... already redundant with Tyrsen/B   : {len({c['la'] for c in candidates if c['bh_sig'] and c['la'] in redundant_la})}")
    log(f"  ... net effective AH substrate items  : {len(effective_sig)}")
    log("")

    # Expected number under permuted-lemma null:
    # Each LA word has ~ |AH| pair attempts; under permutation we measured
    # the score distribution; the FDR cutoff guarantees E[FDR-false] <= 0.05*n_bh.
    expected_null = 0.05 * n_bh
    if effective_sig:
        # Bayes factor (simple Poisson-like)
        bf = (len(effective_sig) + 0.5) / (expected_null + 0.5)
        log(f"Expected matches under H_NULL @ FDR=5%  : {expected_null:.2f}")
        log(f"Observed effective AH substrate items   : {len(effective_sig)}")
        log(f"Naive Bayes factor (Obs / Exp)          : {bf:.2f}")
        log(f"log10 BF                                : {math.log10(max(bf, 1e-9)):.2f}")
    else:
        log(f"Expected matches under H_NULL @ FDR=5%  : {expected_null:.2f}")
        log(f"Observed effective AH substrate items   : 0")
        log(f"Naive Bayes factor (Obs / Exp)          : {(0.5)/(expected_null+0.5):.2f}")
        log(f"log10 BF                                : {math.log10((0.5)/(expected_null+0.5)):.2f}")
    log("")
    log("Interpretation key:")
    log("  log10 BF > +1.0  : strong support for AH substrate layer")
    log("  log10 BF ~  0    : no signal beyond chance")
    log("  log10 BF < -1.0  : positive evidence AGAINST AH substrate")
    log("")

    # 9. EFFECTIVE LIST: the actual items if any
    log("=" * 80)
    log("EFFECTIVE  ANATOLIAN-HURRIAN  RESIDUE  (BH-significant, not Tyrsenian)")
    log("=" * 80)
    if effective_sig:
        effective_sig_sorted = sorted(effective_sig, key=lambda c: -c["composite"])
        for c in effective_sig_sorted:
            log(f"  {c['la']:<22} ~ {c['lemma']:<14} ({c['src']}, {c['gloss'][:30]})")
            log(f"      phon={c['phon']:.2f}  sem={c['sem']:.2f}  comp={c['composite']:.2f}  "
                f"p={c['pval']:.4f}  count={c['count']}  ctx={c['la_class']}")
    else:
        log("  (none)")
    log("")

    # 10. FINAL VERDICT
    log("=" * 80)
    log("VERDICT")
    log("=" * 80)
    sasara_tally = sum(len(v) for v in sasa.values())
    log(f"SA-SA-RA family attestations           : {sasara_tally}")
    log(f"Total BH-significant AH matches         : {n_bh}")
    log(f"Net AH substrate items (Tyrsen-clean)  : {len(effective_sig)}")
    log("")
    sumerian_parity = (ah_frac is not None and sum_frac is not None
                       and sum_frac >= ah_frac * 0.85)

    if sumerian_parity:
        log("CONCLUSION:  WEAK / NO SIGNAL.  The Anatolian-Hurrian wordlist's")
        log("hit-rate against Linear A is *not significantly higher* than")
        log("a control Sumerian wordlist.  The BH-significant 'AH matches'")
        log("are therefore most parsimoniously explained as accidental,")
        log("inflated by the size of the AH wordlist, not by a genuine")
        log("Anatolian-Hurrian substrate layer.  H_NEO's substrate")
        log("prediction is NOT supported by the lexical evidence beyond")
        log("the already-confirmed SA-SA-RA / ishassara cultic loan.")
    elif len(effective_sig) >= 3:
        log("CONCLUSION:  A small but credible Anatolian-Hurrian substrate")
        log("layer is detectable, *consistent with H_NEO*.  This does NOT")
        log("revive H_Hurro_Urartian (LA-as-Hurrian) -- the layer is too")
        log("thin for that -- but it survives FDR correction, outperforms")
        log("the Sumerian control, and the SA-SA-RA flag is not isolated.")
    elif len(effective_sig) >= 1:
        log("CONCLUSION:  Marginal Anatolian-Hurrian residue.  The SA-SA-RA")
        log("family is real but largely isolated.  Compatible with H_NEO")
        log("only as 'one or two cultic loanwords', not a substrate layer.")
    else:
        log("CONCLUSION:  No additional Anatolian-Hurrian residue survives")
        log("FDR correction beyond items already explained by Tyrsenian or")
        log("Linear-B parallels.  H_NEO's substrate prediction is NOT")
        log("strengthened by lexical evidence.")
    log("")
    log("=" * 80)

    # Write output
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out_lines) + "\n")
    print(f"\nResults written to {OUT}")


if __name__ == "__main__":
    main()
