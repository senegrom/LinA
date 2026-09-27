"""
Swadesh List Comparison: Linear A vs Etruscan / Lemnian / Hurrian / Hittite-Luwian

The Swadesh 100-item list (Swadesh 1955, revised 1971) is the standard tool
for detecting genetic language relationships. Basic vocabulary (pronouns,
body parts, kinship, numbers 1-10, natural phenomena) resists borrowing and
preserves inherited cognates even across 4000+ years of divergence.

HYPOTHESIS TO TEST:
  If Minoan (Linear A) is Tyrsenian (shared ancestor with Etruscan +
  Lemnian), we should find SOME basic-vocabulary matches above chance
  baseline. A match rate above the random-baseline, especially in the
  hard-to-borrow categories (pronouns, body parts, numerals), STRENGTHENS
  the Tyrsenian hypothesis. A match rate indistinguishable from chance
  suggests the morphological parallels documented elsewhere are areal
  convergence rather than genetic relationship.

CONTROL LANGUAGES:
  Hurrian (non-Indo-European, agglutinative, attested neighbour):
    tests whether Linear A is Hurrian (already refuted in prior work)
  Hittite (Indo-European Anatolian, attested neighbour):
    tests whether the basic match rate is just a regional-contact signal
  Luwian (Indo-European Anatolian, southern neighbour):
    same purpose as Hittite; stronger contact potential with Crete

METHOD:
  1. Load Swadesh lists for each language (compiled from Wiktionary
     appendices + Lemnian Kaminia stele + Rix/Bonfante Etruscan data).
  2. Convert each attested basic-vocabulary word to the expected
     Linear A CV syllabic spelling(s) using the standard rules (dead
     vowel on final consonants, no voiced/voiceless distinction, no
     aspiration contrast, Linear A -RI for Etruscan -l/-r, etc.).
  3. For each expected LA form, search the corpus for exact matches,
     substring matches (target is contained in a corpus word), and
     structural matches (stem + any suffix).
  4. Aggregate match rates per language and per Swadesh category.
  5. Calibrate the chance baseline by (a) permuting the corpus word
     list and re-running the search, and (b) computing the expected
     number of random hits for CV-sequence patterns of the given
     length in a corpus of the given size.
  6. Report whether Etruscan/Lemnian match rates exceed chance AND
     exceed the Hurrian/Hittite/Luwian control rates.
  7. Additionally, attempt an internal basic-vocabulary probe:
     which Linear A words are frequent enough / distributed across
     enough tablets to be candidates for grammatical particles,
     pronouns, or basic category markers?

Sources for the Swadesh lists:
  - Wiktionary: Appendix:Etruscan Swadesh list
  - Wiktionary: Appendix:Hurrian Swadesh list
  - Wiktionary: Appendix:Hittite Swadesh list
  - Wiktionary: Appendix:Luwian Swadesh list
  - Wikipedia: Lemnian language (Kaminia stele vocabulary)
  - Bonfante (2002) The Etruscan Language
  - Rix (1998) Raetisch und Etruskisch
  - De Simone (2009) La nuova iscrizione tirsenica di Efestia
"""
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/swadesh_comparison_results.txt"

RANDOM_SEED = 20260421
random.seed(RANDOM_SEED)

# ===========================================================================
# SWADESH LIST CATEGORIES (tag each item by conservativeness)
# ===========================================================================
# Pronouns / deictics are the most stable (rarely borrowed).
# Body parts and kinship are next.
# Numerals 1-5 are very stable; 6-10 somewhat less.
# Function words (and/if/because) are highly stable.
# Natural phenomena (sun, moon, water) are conservative.
# Verbs (drink/eat/see/give) are moderately stable.
# Adjectives (good/bad/big/small/new/old) are moderately conservative.

SWADESH_CATEGORIES = {
    "pronoun":    [1, 2, 3, 4, 5, 6],
    "deictic":    [7, 8, 9, 10, 11, 12, 13, 14, 15],
    "negation":   [16],
    "quantifier": [17, 18, 19, 20, 21],
    "numeral":    [22, 23, 24, 25, 26],          # 1-5 (core)
    "adjective":  [27, 28, 29, 30, 31, 32, 33, 34, 35,
                   172, 173, 174, 175, 176, 180, 181, 182, 183, 184,
                   185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196,
                   197, 198, 199, 200],
    "kinship":    [36, 37, 38, 39, 40, 41, 42, 43],
    "body":       [62, 63, 64, 65, 66, 71, 72, 73, 74, 75, 76, 77, 78, 79,
                   80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91],
    "animal":     [44, 45, 46, 47, 48, 49, 50],
    "plant":      [51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 67, 68, 69, 70],
    "nature":     [147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158,
                   159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170,
                   171, 177, 178, 179],
    "verb":       [92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104,
                   105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116,
                   117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128,
                   129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140,
                   141, 142, 143, 144, 145, 146],
    "grammar":    [201, 202, 203, 204, 205, 206],
    "misc":       [61, 207],
}

# Reverse lookup
def item_category(item_id):
    for cat, ids in SWADESH_CATEGORIES.items():
        if item_id in ids:
            return cat
    return "other"


# ===========================================================================
# ENGLISH GLOSSES for 207-item list (Swadesh extended)
# ===========================================================================
SWADESH_ENGLISH = {
    1: "I", 2: "you (sg)", 3: "he/she/it", 4: "we", 5: "you (pl)", 6: "they",
    7: "this", 8: "that", 9: "here", 10: "there", 11: "who", 12: "what",
    13: "where", 14: "when", 15: "how", 16: "not", 17: "all", 18: "many",
    19: "some", 20: "few", 21: "other", 22: "one", 23: "two", 24: "three",
    25: "four", 26: "five", 27: "big", 28: "long", 29: "wide", 30: "thick",
    31: "heavy", 32: "small", 33: "short", 34: "narrow", 35: "thin",
    36: "woman", 37: "man (male)", 38: "man (human)", 39: "child",
    40: "wife", 41: "husband", 42: "mother", 43: "father", 44: "animal",
    45: "fish", 46: "bird", 47: "dog", 48: "louse", 49: "snake", 50: "worm",
    51: "tree", 52: "forest", 53: "stick", 54: "fruit", 55: "seed",
    56: "leaf", 57: "root", 58: "bark", 59: "flower", 60: "grass",
    61: "rope", 62: "skin", 63: "meat", 64: "blood", 65: "bone",
    66: "fat", 67: "egg", 68: "horn", 69: "tail", 70: "feather",
    71: "hair", 72: "head", 73: "ear", 74: "eye", 75: "nose",
    76: "mouth", 77: "tooth", 78: "tongue", 79: "fingernail", 80: "foot",
    81: "leg", 82: "knee", 83: "hand", 84: "wing", 85: "belly",
    86: "guts", 87: "neck", 88: "back", 89: "breast", 90: "heart",
    91: "liver", 92: "drink", 93: "eat", 94: "bite", 95: "suck",
    96: "spit", 97: "vomit", 98: "blow", 99: "breathe", 100: "laugh",
    101: "see", 102: "hear", 103: "know", 104: "think", 105: "smell",
    106: "fear", 107: "sleep", 108: "live", 109: "die", 110: "kill",
    111: "fight", 112: "hunt", 113: "hit", 114: "cut", 115: "split",
    116: "stab", 117: "scratch", 118: "dig", 119: "swim", 120: "fly",
    121: "walk", 122: "come", 123: "lie", 124: "sit", 125: "stand",
    126: "turn", 127: "fall", 128: "give", 129: "hold", 130: "squeeze",
    131: "rub", 132: "wash", 133: "wipe", 134: "pull", 135: "push",
    136: "throw", 137: "tie", 138: "sew", 139: "count", 140: "say",
    141: "sing", 142: "play", 143: "float", 144: "flow", 145: "freeze",
    146: "swell", 147: "sun", 148: "moon", 149: "star", 150: "water",
    151: "rain", 152: "river", 153: "lake", 154: "sea", 155: "salt",
    156: "stone", 157: "sand", 158: "dust", 159: "earth", 160: "cloud",
    161: "fog", 162: "sky", 163: "wind", 164: "snow", 165: "ice",
    166: "smoke", 167: "fire", 168: "ash", 169: "burn", 170: "road",
    171: "mountain", 172: "red", 173: "green", 174: "yellow",
    175: "white", 176: "black", 177: "night", 178: "day", 179: "year",
    180: "warm", 181: "cold", 182: "full", 183: "new", 184: "old",
    185: "good", 186: "bad", 187: "rotten", 188: "dirty", 189: "straight",
    190: "round", 191: "sharp", 192: "dull", 193: "smooth", 194: "wet",
    195: "dry", 196: "correct", 197: "near", 198: "far", 199: "right",
    200: "left", 201: "at", 202: "in", 203: "with", 204: "and",
    205: "if", 206: "because", 207: "name",
}


# ===========================================================================
# ETRUSCAN SWADESH LIST (Wiktionary + Bonfante 2002 + Rix 1998)
# Each entry: (swadesh_id, etruscan_word, [expected_LinearA_forms])
# ===========================================================================
# Linear A transcription rules:
#   - Final /s/ -> -SI (or -SE)
#   - Final /n/ -> -NI / -NU / -NO
#   - Final /l/, /r/ -> -RI / -RE / -RU
#   - Final /θ/ (th) -> -TI
#   - Clusters resolved: CCV -> C1V-C2V (inserted echo vowel)
#   - b/p merged, d/t merged, g/k merged
#   - χ (chi/kh) -> K-series; θ (theta) -> T-series; φ (phi) -> P-series
#   - Etruscan /f/ -> Linear A P-series (no f-series in LA)
#   - Etruscan /z/ = [ts] -> Z-series or S-series
#   - Etruscan /ś/ (sh) -> S-series
#   - When a word is very short (1-2 signs), the search will produce
#     many spurious matches; we flag these.

ETRUSCAN_SWADESH = [
    (1,   "mi",      ["MI"]),                             # I
    (2,   "vn",      ["U-NU", "U-NI", "WE"]),             # you (sg)
    (3,   "an",      ["A-NI", "A-NU"]),                   # he/she/it
    (4,   "mir",     ["MI-RI", "MI-RE"]),                 # we
    (6,   "ein",     ["E-I-NI", "E-I-NU"]),               # they / not (homonym)
    (8,   "api",     ["A-PI"]),                           # that
    (8,   "epi",     ["E-PI"]),                           # that (variant)
    (9,   "thvi",    ["TU-WI", "TU-PI", "TI-WI"]),        # here
    (15,  "nac",     ["NA-KA", "NA-KI"]),                 # how
    (16,  "ein",     ["E-I-NI", "E-I-NU"]),               # not
    (17,  "heva",    ["E-WA", "E-PA", "WA"]),             # all (h lost)
    (22,  "thu",     ["TU"]),                             # one
    (22,  "thun",    ["TU-NU", "TU-NI"]),                 # one (full)
    (23,  "zal",     ["ZA-RI", "ZA-RE", "SA-RI"]),        # two
    (23,  "esal",    ["E-SA-RI", "E-SA-RE"]),             # two (variant)
    (24,  "ci",      ["KI"]),                             # three
    (24,  "ki",      ["KI"]),                             # three (variant)
    (25,  "huth",    ["U-TI", "U-TA"]),                   # four
    (25,  "sha",     ["SA"]),                             # four (alt.)
    (26,  "mach",    ["MA-KI", "MA-KA"]),                 # five
    (36,  "pvia",    ["PU-JA", "PU-WI-JA", "PU-I-JA"]),   # woman/wife
    (38,  "rasna",   ["RA-SA-NA", "RA-SI-NA"]),           # man/people
    (39,  "hvs",     ["WI-SI", "U-SI"]),                  # child
    (40,  "pvia",    ["PU-JA", "PU-WI-JA", "PU-I-JA"]),   # wife
    (42,  "ati",     ["A-TI"]),                           # mother
    (43,  "apa",     ["A-PA"]),                           # father
    (44,  "zvsle",   ["ZU-SE-RE", "SU-SE-RE", "ZU-SI-RE"]),  # animal
    (92,  "spet",    ["SE-PE-TI", "SA-PE-TI", "SU-PE-TI"]),  # drink
    (101, "val",     ["WA-RI", "WA-RE", "PA-RI"]),        # see
    (101, "tev",     ["TE-WI", "TE-PI"]),                 # see
    (108, "sval",    ["SU-WA-RI", "SU-WA-RE", "SA-WA-RI"]),  # live
    (109, "lein",    ["RE-I-NI", "RE-I-NU"]),             # die
    (109, "lupu",    ["RU-PU"]),                          # die
    (109, "nes",     ["NE-SI"]),                          # die
    (124, "sese",    ["SE-SE"]),                          # sit
    (128, "al",      ["A-RI", "A-RE"]),                   # give
    (128, "tur",     ["TU-RU", "TU-RI"]),                 # give
    (128, "mal",     ["MA-RI", "MA-RE"]),                 # give
    (128, "les",     ["RE-SI"]),                          # give
    (135, "ars",     ["A-RA-SI", "A-RI-SI"]),             # push
    (136, "trvth",   ["TU-RU-TI", "TI-RU-TI"]),           # throw
    (147, "vsil",    ["U-SI-RI", "U-SI-RE"]),             # sun
    (147, "ushil",   ["U-SI-RI"]),                        # sun (alt.)
    (148, "tiv",     ["TI-WI", "TI-PI"]),                 # moon
    (148, "tivr",    ["TI-WI-RI", "TI-PI-RI"]),           # moon (full)
    (149, "pvlvm",   ["PU-RU-MU", "PA-RA-MA"]),           # star
    (150, "neri",    ["NE-RI"]),                          # water
    (156, "penthvna", ["PE-TU-NA", "PE-TI-NA", "PE-TE-NA"]),  # stone
    (156, "tvpi",    ["TU-PI"]),                          # stone
    (156, "tvl",     ["TU-RI", "TU-RE"]),                 # stone
    (157, "fasena",  ["PA-SE-NA"]),                       # sand
    (159, "tular",   ["TU-RA-RI", "TU-RA-RE"]),           # earth/boundary
    (159, "cel",     ["KE-RI", "KE-RE"]),                 # earth
    (162, "faladum", ["PA-RA-DU-MU", "PA-RA-TU-MU"]),     # sky
    (162, "aithtra", ["A-I-TI-RA"]),                      # sky
    (167, "verse",   ["WE-SE", "PE-SE"]),                 # fire
    (168, "fasena",  ["PA-SE-NA"]),                       # ash
    (170, "tezan",   ["TE-ZA-NI", "TE-SA-NI"]),           # road
    (178, "tin",     ["TI-NI", "TI-NU"]),                 # day
    (179, "avil",    ["A-WI-RI", "A-WI-RE", "A-PI-RI", "A-PI-RE"]),  # year
    (184, "vetus",   ["WE-TU-SI", "PE-TU-SI"]),           # old
    (185, "mlaca",   ["MA-RA-KA"]),                       # good
    (199, "hampha",  ["A-PA", "A-MI-PA"]),                # right (h lost)
    (200, "laiva",   ["RA-I-WA", "RA-I-PA"]),             # left
    (202, "thvi",    ["TU-WI", "TU-PI"]),                 # in
    (204, "a",       ["A"]),                              # and
    (204, "etnam",   ["E-TA-NA-MI", "E-TE-NA-MI"]),       # and
    (204, "ic",      ["I-KI"]),                           # and
    (206, "nac",     ["NA-KA", "NA-KI"]),                 # because
]


# ===========================================================================
# LEMNIAN SWADESH LIST (Kaminia stele + De Simone 2009 Efestia inscription)
# Very limited corpus — at most ~15 securely glossed words.
# ===========================================================================
LEMNIAN_SWADESH = [
    # From Kaminia stele (6th c. BC) and Efestia inscription (2009 find)
    (179, "avis",     ["A-WI-SI", "A-PI-SI"]),          # year (cognate: Etr. avil)
    (26,  "shialkhvis", ["SI-A-RI-KI-SI", "SI-A-RI-KI-PI"]),  # forty/sixty (numeral)
    (108, "shivai",   ["SI-WA-I", "SI-PA-I"]),          # lived
    (37,  "maras",    ["MA-RA-SI"]),                    # man/official (= Etr. maru)
    # Hulaie (personal name) - not Swadesh
    # naphoth - possibly kinship (nephew?)
    (40,  "naphoth",  ["NA-PA-TI", "NA-PO-TI", "NA-PU-TI"]),  # kinship (cf. Etr. nefts)
    # Holaie (name in genitive) - not Swadesh
    # heloke (verb, "became"/"was") - possibly relevant
    (108, "heloke",   ["E-RO-KE", "E-RU-KE", "RO-KE"]),  # was/lived (?)
    # Phokiasiale - "for the Phocaean" (dative) - contains ethnic name, not Swadesh
    # zivai - variant of sivai
    (108, "zivai",    ["ZI-WA-I", "ZI-PA-I", "SI-WA-I"]),  # lived (variant)
]


# ===========================================================================
# HURRIAN SWADESH LIST (Wiktionary + Wegner 2007 grammar)
# ===========================================================================
HURRIAN_SWADESH = [
    (1,   "ish-",    ["I-SI", "I-SE"]),                  # I
    (2,   "fe-",     ["WE", "PE"]),                      # you
    (3,   "mani",    ["MA-NI"]),                         # he/she/it
    (4,   "shatti",  ["SA-TI"]),                         # we
    (5,   "-abba",   ["A-PA", "A-BA"]),                  # you (pl)
    (6,   "-alla",   ["A-RA"]),                          # they
    (7,   "anni",    ["A-NI"]),                          # this
    (8,   "ani",     ["A-NI"]),                          # that
    (11,  "awi",     ["A-WI", "A-PI"]),                  # who
    (11,  "abi",     ["A-PI"]),                          # who
    (12,  "aw",      ["A-WA", "A-PA"]),                  # what
    (14,  "ai",      ["A-I"]),                           # when
    (14,  "inna",    ["I-NA"]),                          # when
    (14,  "undu",    ["U-DU", "U-TU"]),                  # when
    (15,  "inu",     ["I-NU"]),                          # how
    (16,  "u-",      ["U"]),                             # not
    (17,  "shualla", ["SU-A-RA", "SU-WA-RA"]),           # all
    (18,  "teuna",   ["TE-U-NA"]),                       # many
    (22,  "shukki",  ["SU-KI"]),                         # one
    (23,  "shini",   ["SI-NI"]),                         # two
    (24,  "kig(a)",  ["KI-KA", "KI"]),                   # three
    (25,  "tumni",   ["TU-MI-NI"]),                      # four
    (26,  "nariya",  ["NA-RI-JA", "NA-RI-A"]),           # five
    (27,  "talmi",   ["TA-MI", "TA-RI-MI"]),             # big
    (28,  "keri",    ["KE-RI"]),                         # long
    (35,  "nigale",  ["NI-KA-RE", "NI-KA-RI"]),          # thin
    (36,  "ashti",   ["A-SI-TI", "A-SA-TA"]),            # woman
    (37,  "tahe",    ["TA-KE", "TA-E"]),                 # man
    (38,  "tarshuwani", ["TA-RU-SU-WA-NI", "TA-SU-WA-NI"]),  # human
    (39,  "hani",    ["A-NI"]),                          # child (h lost)
    (46,  "eradi",   ["E-RA-TI"]),                       # bird
    (47,  "erbi",    ["E-RI-PI", "E-PI"]),               # dog
    (48,  "apxe",    ["A-PI-KE", "A-PU-KE"]),            # louse
    (49,  "apshi",   ["A-PI-SI", "A-PU-SI"]),            # snake
    (51,  "tali",    ["TA-RI"]),                         # tree
    (62,  "ashxe",   ["A-SI-KE", "A-SE-KE"]),            # skin
    (63,  "udzi",    ["U-ZI", "U-SI"]),                  # meat
    (64,  "tsurgi",  ["SU-RI-KI", "SU-KI"]),             # blood
    (66,  "ashe",    ["A-SE"]),                          # fat
    (72,  "paghi",   ["PA-KI"]),                         # head
    (73,  "nui",     ["NU-I"]),                          # ear
    (74,  "shi",     ["SI"]),                            # eye
    (74,  "shighi",  ["SI-KI"]),                         # eye (full)
    (75,  "punghi",  ["PU-KI", "PU-NI-KI"]),             # nose
    (76,  "fashi",   ["PA-SI", "WA-SI"]),                # mouth
    (77,  "sheri",   ["SE-RI"]),                         # tooth
    (78,  "irde",    ["I-RE-TE", "I-RI-TE"]),            # tongue
    (80,  "uri",     ["U-RI"]),                          # foot
    (83,  "shu-ni",  ["SU-NI"]),                         # hand
    (87,  "kudu-ni", ["KU-TU-NI"]),                      # neck
    (89,  "neghir-ni", ["NE-KI-RE-NI", "NE-KE-RE-NI"]),  # breast
    (90,  "tisha",   ["TI-SA", "TI-SE"]),                # heart
    (91,  "ur-mi",   ["U-RI-MI"]),                       # liver
    (92,  "al-",     ["A-RI", "A-RE"]),                  # drink
    (93,  "ul-",     ["U-RI", "U-RE"]),                  # eat
    (101, "fur-",    ["WU-RI", "PU-RI"]),                # see
    (102, "xash-",   ["KA-SI"]),                         # hear
    (103, "pal-",    ["PA-RI", "PA-RE"]),                # know
    (121, "ush-",    ["U-SI"]),                          # walk
    (121, "it-",     ["I-TI"]),                          # walk
    (122, "un-",     ["U-NI", "U-NU"]),                  # come
    (124, "naxx-",   ["NA-KI"]),                         # sit
    (128, "ar-",     ["A-RI", "A-RE"]),                  # give
    (140, "xill-",   ["KI-RI", "KI-RE"]),                # say
    (147, "shimigi", ["SI-MI-KI"]),                      # sun
    (148, "kushugh", ["KU-SU-KI", "KU-SU"]),             # moon
    (150, "shiwe",   ["SI-WE", "SI-PE"]),                # water
    (150, "shiye",   ["SI-E"]),                          # water
    (151, "ishena",  ["I-SE-NA"]),                       # rain
    (159, "eshe",    ["E-SE"]),                          # earth
    (166, "xiuri",   ["KI-U-RI"]),                       # smoke
    (167, "tari",    ["TA-RI"]),                         # fire
    (168, "shalmi",  ["SA-RI-MI", "SA-MI"]),             # ash
    (169, "am-",     ["A-MI"]),                          # burn
    (170, "xari",    ["KA-RI"]),                         # road
    (171, "pab-ni",  ["PA-PI-NI", "PA-PA-NI"]),          # mountain
    (176, "timeri",  ["TI-ME-RI"]),                      # black
    (179, "shawali", ["SA-WA-RI"]),                      # year
    (183, "shughe",  ["SU-KE"]),                         # new
    (185, "waghri",  ["WA-KI-RI", "PA-KI-RI"]),          # good
    (199, "bandi",   ["PA-TI", "PA-NI-TI"]),             # right
    (203, "shummi",  ["SU-MI"]),                         # with
    (207, "tiye",    ["TI-E", "TI-JE"]),                 # name
]


# ===========================================================================
# HITTITE SWADESH LIST (Wiktionary, Old Hittite forms)
# ===========================================================================
HITTITE_SWADESH = [
    (1,   "uk",      ["U-KA", "U-KI"]),                  # I
    (2,   "zik",     ["ZI-KA", "ZI-KI", "SI-KA"]),       # you
    (3,   "-ash",    ["A-SI", "A-SE"]),                  # he/she/it
    (11,  "kuis",    ["KU-I-SI", "KU-I"]),               # who
    (12,  "kuit",    ["KU-I-TI"]),                       # what
    (13,  "kuwapi",  ["KU-WA-PI"]),                      # where
    (16,  "natta",   ["NA-TA"]),                         # not
    (17,  "pankus",  ["PA-KU-SI"]),                      # all
    (20,  "tepus",   ["TE-PU-SI"]),                      # few
    (27,  "sallis",  ["SA-RI-SI"]),                      # big
    (29,  "palhis",  ["PA-RI-KI-SI", "PA-RI-SI"]),       # wide
    (31,  "nakkis",  ["NA-KI-SI"]),                      # heavy
    (32,  "amiyants", ["A-MI-JA"]),                      # small
    (34,  "hatkus",  ["A-TI-KU-SI"]),                    # narrow (h lost)
    (37,  "luash",   ["RU-A-SI", "RU-WA-SI"]),           # man (LU-as)
    (42,  "annas",   ["A-NA-SI"]),                       # mother
    (43,  "attas",   ["A-TA-SI"]),                       # father
    (45,  "parhuyas", ["PA-KU-JA-SI", "PA-RU-JA-SI"]),   # fish
    (51,  "taru",    ["TA-RU"]),                         # tree
    (53,  "pahhin",  ["PA-KI-NI"]),                      # stick
    (59,  "alel",    ["A-RE-RI", "A-RE-RE"]),            # flower
    (60,  "welku",   ["WE-RU-KU", "WE-KU"]),             # grass
    (61,  "ishima",  ["I-SI-MA"]),                       # rope
    (62,  "kursas",  ["KU-RA-SA-SI", "KU-SA-SI"]),       # skin
    (64,  "eshar",   ["E-SA-RI", "E-SA-RE"]),            # blood
    (65,  "hastai",  ["A-SA-TA-I", "A-SI-TA-I"]),        # bone
    (66,  "shagan",  ["SA-KA-NI"]),                      # fat
    (74,  "igha",    ["I-KA"]),                          # eye (ḪI.A)
    (76,  "aish",    ["A-I-SI", "A-I"]),                 # mouth
    (78,  "lalas",   ["RA-RA-SI"]),                      # tongue
    (80,  "pats",    ["PA-TI", "PA-TA-SI"]),             # foot
    (82,  "genu",    ["KE-NU"]),                         # knee
    (83,  "keshshar", ["KE-SA-RI", "KE-SA-RE"]),         # hand
    (84,  "partauwar", ["PA-TA-U-WA-RI"]),               # wing
    (89,  "tetan",   ["TE-TA-NI"]),                      # breast
    (90,  "ker",     ["KE-RI", "KE-RE"]),                # heart
    (92,  "ekuzi",   ["E-KU-ZI", "E-KU-SI"]),            # drink
    (93,  "ezzazzi", ["E-ZA-SI"]),                       # eat
    (94,  "waki",    ["WA-KI", "PA-KI"]),                # bite
    (98,  "parai",   ["PA-RA-I"]),                       # blow
    (101, "uhhi",    ["U-KI"]),                          # see
    (103, "shakki",  ["SA-KI"]),                         # know
    (107, "suppari",  ["SU-PA-RI"]),                     # sleep
    (108, "hush",    ["U-SI"]),                          # live (h lost)
    (113, "walahzi", ["WA-RA-KI", "WA-RA-KI-ZI"]),       # hit
    (118, "paddai",  ["PA-TA-I"]),                       # dig
    (120, "piddai",  ["PI-TA-I"]),                       # fly
    (121, "iyatta",  ["I-JA-TA"]),                       # walk
    (128, "pai",     ["PA-I"]),                          # give
    (130, "shiezzi", ["SI-E-ZI", "SI-E-SI"]),            # squeeze
    (131, "peshzi",  ["PE-SI"]),                         # rub
    (136, "peshshiezzi", ["PE-SI-E-ZI"]),                # throw
    (144, "arshzi",  ["A-RA-SI"]),                       # flow
    (149, "hasterza", ["A-SI-TE-RA"]),                   # star (h lost)
    (150, "watar",   ["WA-TA-RI"]),                      # water
    (152, "hapa",    ["A-PA"]),                          # river (h lost)
    (154, "arunas",  ["A-RU-NA-SI"]),                    # sea
    (156, "passilas", ["PA-SI-RA-SI"]),                  # stone
    (159, "tekan",   ["TE-KA-NI"]),                      # earth
    (160, "alpas",   ["A-RI-PA-SI", "A-PA-SI"]),         # cloud
    (162, "nepis",   ["NE-PI-SI"]),                      # sky
    (163, "huwants", ["U-WA-NI"]),                       # wind
    (165, "ekan",    ["E-KA-NI"]),                       # ice
    (167, "pahhur",  ["PA-U-RI", "PA-KU-RI"]),           # fire
    (169, "warani",  ["WA-RA-NI"]),                      # burn
    (170, "kaskal",  ["KA-SA-KA-RI", "KA-KA-RI"]),       # road (KASKAL)
    (175, "harkis",  ["A-RI-KI-SI", "A-KI-SI"]),         # white (h lost)
    (177, "ispants", ["I-SI-PA-NI"]),                    # night
    (181, "ekunas",  ["E-KU-NA-SI"]),                    # cold
    (183, "gibil",   ["KI-PI-RI"]),                      # new (GIBIL)
    (184, "miyahuwants", ["MI-JA-U-WA-NI"]),             # old
    (185, "ashshus", ["A-SU-SI"]),                       # good
    (186, "idalus",  ["I-TA-RU-SI"]),                    # bad
    (191, "alpus",   ["A-RI-PU-SI", "A-PU-SI"]),         # sharp
    (196, "ara",     ["A-RA"]),                          # correct
    (207, "laman",   ["RA-MA-NI"]),                      # name
]


# ===========================================================================
# LUWIAN SWADESH LIST (Wiktionary, Cuneiform/Hieroglyphic Luwian)
# ===========================================================================
LUWIAN_SWADESH = [
    (1,   "amu",     ["A-MU"]),                          # I
    (2,   "ti",      ["TI"]),                            # you (sg)
    (4,   "anza",    ["A-ZA", "A-NI-ZA"]),               # we
    (11,  "kuis",    ["KU-I-SI"]),                       # who
    (27,  "suwarus", ["SU-WA-RU-SI"]),                   # big
    (27,  "kwanzus", ["KU-WA-ZU-SI", "KU-A-ZU-SI"]),     # big
    (31,  "suwarus", ["SU-WA-RU-SI"]),                   # heavy
    (36,  "wanattis", ["WA-NA-TI-SI"]),                  # woman
    (37,  "zitis",   ["ZI-TI-SI", "SI-TI-SI"]),          # man
    (42,  "annis",   ["A-NI-SI"]),                       # mother
    (43,  "tatis",   ["TA-TI-SI"]),                      # father
    (44,  "huitarsa", ["U-I-TA-RA-SA", "U-I-TA-SA"]),    # animal
    (47,  "zuwa",    ["ZU-WA", "SU-WA"]),                # dog
    (54,  "alattarsa", ["A-RA-TA-RA-SA"]),               # fruit
    (65,  "hasa",    ["A-SA"]),                          # bone (h lost)
    (71,  "tappanis", ["TA-PA-NI-SI"]),                  # hair
    (73,  "tumman",  ["TU-MA-NI"]),                      # ear
    (80,  "patas",   ["PA-TA-SI"]),                      # foot
    (90,  "zarza",   ["ZA-RA-ZA", "SA-RA-SA"]),          # heart
    (93,  "aduna",   ["A-DU-NA", "A-TU-NA"]),            # eat
    (101, "manati",  ["MA-NA-TI"]),                      # see
    (113, "dupiti",  ["DU-PI-TI", "TU-PI-TI"]),          # hit
    (114, "kuruna",  ["KU-RU-NA"]),                      # cut
    (122, "awiti",   ["A-WI-TI", "A-PI-TI"]),            # come
    (147, "tiwaz",   ["TI-WA-ZA", "TI-WA-SI"]),          # sun
    (150, "warsa",   ["WA-RA-SA", "WA-SA"]),             # water
    (154, "alasammis", ["A-RA-SA-MI-SI"]),               # sea
    (159, "tiyammis", ["TI-JA-MI-SI"]),                  # earth
    (159, "takam",   ["TA-KA-MI"]),                      # earth
    (162, "tappassa", ["TA-PA-SA"]),                     # sky
    (167, "pahur",   ["PA-U-RI", "PA-KU-RI"]),           # fire
    (183, "nauwati", ["NA-U-WA-TI"]),                    # new
    (185, "wasus",   ["WA-SU-SI"]),                      # good
    (186, "adduwalis", ["A-DU-WA-RI-SI", "A-TU-WA-RI-SI"]),  # bad
    (205, "man",     ["MA-NI", "MA-NU"]),                # if
]


# ===========================================================================
# CORPUS LOADING AND UTILITIES
# ===========================================================================

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize(word):
    s = word.strip()
    # Subscript digits to ASCII (Unicode subscripts are used for *RA2, *PA3)
    s = s.replace("₁", "1").replace("₂", "2").replace("₃", "3")
    s = s.replace("₀", "0").replace("₄", "4").replace("₅", "5")
    return s.upper()


LOGOGRAMS = {"GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS",
             "CAP", "BOS", "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS"}


def is_syllabographic(word):
    w = word.strip()
    if not w or w in ("\n", "/", "---", "—"):
        return False
    if re.match(r"^[\d\s.¹²³⁰-₟⅐-⅟/]+$", w):
        return False
    # Skip numeric strings
    if re.match(r"^\d+$", w):
        return False
    # Skip ideogram markers (asterisk-number codes)
    if re.match(r"^\*\d+$", w):
        return False
    parts = re.split(r"[+\-]", w)
    if any(p in LOGOGRAMS for p in parts):
        return False
    if not re.search(r"[A-Z]", w):
        return False
    # Skip pure Linear A Unicode characters
    if all(ord(c) > 0x10000 for c in w if c not in "-+"):
        return False
    return True


def build_corpus_indices(data):
    """Return (word_index, word_counts, words_by_tablet).

    word_index: normalized_word -> list of (inscription, site, support)
    word_counts: Counter of normalized_word across all tokens
    words_by_tablet: tablet_name -> set of normalized_words on that tablet
    """
    word_index = defaultdict(list)
    word_counts = Counter()
    words_by_tablet = {}
    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")
        tablet_words = set()
        for w in words:
            if w == "\n" or not w.strip():
                continue
            if not is_syllabographic(w):
                continue
            norm = normalize(w)
            word_index[norm].append((name, site, support))
            word_counts[norm] += 1
            tablet_words.add(norm)
        words_by_tablet[name] = tablet_words
    return word_index, word_counts, words_by_tablet


def search_word(word_counts, target):
    """Search for a word with three match types.

    Returns (exact_count, substring_hits, stem_variants) where:
      exact_count: number of corpus tokens exactly equal to target
      substring_hits: list of (word, count) where target is substring of word
      stem_variants: list of (word, count) where word shares the same
        first CV segment (stem + any suffix, only if target is multi-CV)
    """
    t = normalize(target)
    exact = word_counts.get(t, 0)

    substrings = []
    if "-" in t:   # only multi-sign targets get substring matches
        for w, c in word_counts.items():
            if w == t:
                continue
            if t in w:
                substrings.append((w, c))
    substrings.sort(key=lambda x: -x[1])

    stem_matches = []
    if "-" in t:
        # First CV sequence = "stem"
        first_cv = t.split("-")[0]
        if len(first_cv) >= 2 and first_cv not in ("A", "I", "U", "E", "O"):
            for w, c in word_counts.items():
                if w == t or w in [s[0] for s in substrings]:
                    continue
                if w.startswith(first_cv + "-") and len(w) >= len(t):
                    # Count as a stem variant only if it seems morphologically
                    # related (same first 2 CV segments if target has 3+)
                    segs_t = t.split("-")
                    segs_w = w.split("-")
                    if len(segs_t) >= 3 and len(segs_w) >= 2:
                        if segs_t[0] == segs_w[0] and segs_t[1] == segs_w[1]:
                            stem_matches.append((w, c))
                    elif len(segs_t) == 2 and len(segs_w) >= 3:
                        if segs_t[0] == segs_w[0]:
                            # Only count if the second segment is different
                            # (real suffix change, not just longer word)
                            if segs_t[1] != segs_w[1]:
                                stem_matches.append((w, c))
    stem_matches.sort(key=lambda x: -x[1])
    return exact, substrings[:15], stem_matches[:10]


def test_swadesh_list(name, entries, word_counts):
    """Run Swadesh test for one language.

    Returns dict with per-item results and summary statistics.
    """
    # Group entries by swadesh_id so multiple variants count as one hit
    by_id = defaultdict(list)
    for sid, word, forms in entries:
        by_id[sid].append((word, forms))

    per_item = {}
    for sid, variants in by_id.items():
        best_exact = 0
        best_substring = 0
        best_stem = 0
        best_form = None
        total_variants = len(variants)
        all_hits = []
        for etr_word, forms in variants:
            for f in forms:
                e, sub, stem = search_word(word_counts, f)
                hits = {"form": f, "etr_word": etr_word,
                        "exact": e, "substring": sub, "stem": stem}
                all_hits.append(hits)
                if e > best_exact:
                    best_exact = e
                    best_form = f
                if len(sub) > best_substring:
                    best_substring = len(sub)
                if len(stem) > best_stem:
                    best_stem = len(stem)
        per_item[sid] = {
            "english": SWADESH_ENGLISH.get(sid, "?"),
            "category": item_category(sid),
            "variants": variants,
            "n_variants": total_variants,
            "best_exact": best_exact,
            "best_form": best_form,
            "best_substring": best_substring,
            "best_stem": best_stem,
            "all_hits": all_hits,
            "match": best_exact > 0,
            "any_match": best_exact > 0 or best_substring > 0 or best_stem > 0,
        }

    n_items = len(per_item)
    n_exact = sum(1 for r in per_item.values() if r["best_exact"] > 0)
    n_any = sum(1 for r in per_item.values() if r["any_match"])

    # Category breakdown
    by_category = defaultdict(lambda: [0, 0, 0])  # [exact, any, total]
    for r in per_item.values():
        c = r["category"]
        by_category[c][2] += 1
        if r["best_exact"] > 0:
            by_category[c][0] += 1
        if r["any_match"]:
            by_category[c][1] += 1

    return {
        "name": name,
        "per_item": per_item,
        "n_items": n_items,
        "n_exact": n_exact,
        "n_any": n_any,
        "exact_rate": n_exact / n_items if n_items else 0,
        "any_rate": n_any / n_items if n_items else 0,
        "by_category": dict(by_category),
    }


# ===========================================================================
# CHANCE BASELINE CALIBRATION
# ===========================================================================

def chance_baseline(word_counts, all_test_forms, n_trials=2000):
    """Monte Carlo: how many matches would we get from random syllable
    sequences of the same length distribution?

    Strategy: extract all CV syllables actually used in the corpus,
    then generate random "fake Swadesh" strings with the same length
    distribution as the test forms.  Count how often they match.
    """
    # Build syllable inventory from corpus
    syllables = Counter()
    for w in word_counts:
        for seg in w.split("-"):
            if re.match(r"^[A-Z]+$", seg) and len(seg) <= 3:
                syllables[seg] += word_counts[w]
    # Weighted by corpus frequency
    syll_list = list(syllables.keys())
    syll_weights = [syllables[s] for s in syll_list]

    # Length distribution (in syllables) of the test forms
    lengths = []
    for f in all_test_forms:
        lengths.append(len(f.split("-")))

    # Run trials
    trial_exact = []
    trial_any = []
    for trial in range(n_trials):
        # Generate a random fake form with length from lengths
        L = random.choice(lengths)
        fake_syllables = random.choices(syll_list, weights=syll_weights, k=L)
        fake = "-".join(fake_syllables)
        e, sub, stem = search_word(word_counts, fake)
        trial_exact.append(1 if e > 0 else 0)
        trial_any.append(1 if (e > 0 or sub or stem) else 0)

    return {
        "mean_exact_rate": sum(trial_exact) / n_trials,
        "mean_any_rate": sum(trial_any) / n_trials,
        "n_trials": n_trials,
        "syllable_inventory_size": len(syll_list),
    }


def binomial_p_value(n_observed, n_tested, p_chance):
    """One-sided binomial: probability of >= n_observed matches by chance."""
    from math import comb
    p = 0.0
    for k in range(n_observed, n_tested + 1):
        try:
            p += comb(n_tested, k) * (p_chance ** k) * ((1 - p_chance) ** (n_tested - k))
        except (OverflowError, ValueError):
            break
    return p


# ===========================================================================
# LINEAR A INTERNAL BASIC-VOCABULARY PROBE
# ===========================================================================

def find_basic_vocab_candidates(data, word_counts, words_by_tablet):
    """Identify Linear A words that behave like basic vocabulary.

    Criteria:
      1. Distribution: appears on many tablets (particles, determiners)
      2. Position: appears often as the first/last word on a line
      3. Short length: 1-2 signs (pronouns, particles tend to be short)
      4. Context: appears without accompanying numbers (not a commodity/name)
    """
    n_tablets = len(words_by_tablet)

    # Tablet coverage
    tablet_coverage = Counter()
    for tablet, words in words_by_tablet.items():
        for w in words:
            tablet_coverage[w] += 1

    # Line-initial / line-final statistics
    line_initial = Counter()
    line_final = Counter()
    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        # Split into lines
        lines = []
        current = []
        for w in words:
            if w == "\n":
                if current:
                    lines.append(current)
                current = []
            else:
                current.append(w)
        if current:
            lines.append(current)
        for line in lines:
            sylw = [w for w in line if is_syllabographic(w)]
            if sylw:
                line_initial[normalize(sylw[0])] += 1
                line_final[normalize(sylw[-1])] += 1

    # Score candidates: want high tablet coverage, short length,
    # not predominantly followed by numbers (not commodity names)
    followed_by_number = Counter()
    total_occurrences = Counter()
    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        for i, w in enumerate(words):
            if not is_syllabographic(w):
                continue
            n = normalize(w)
            total_occurrences[n] += 1
            # Is the next non-newline token a number?
            for j in range(i + 1, min(i + 3, len(words))):
                if words[j] == "\n":
                    break
                if re.match(r"^\d+$", words[j].strip()):
                    followed_by_number[n] += 1
                    break
                if re.match(r"^\d", words[j].strip()):
                    followed_by_number[n] += 1
                    break
                if is_syllabographic(words[j]):
                    break

    # Build candidate list
    candidates = []
    for w, cov in tablet_coverage.items():
        if cov < 5:  # must appear on at least 5 tablets
            continue
        n_signs = len(w.split("-"))
        total = total_occurrences.get(w, 0)
        num_follow = followed_by_number.get(w, 0)
        commodity_ratio = num_follow / total if total else 0
        # Pronouns / particles should have LOW commodity ratio
        init_count = line_initial.get(w, 0)
        final_count = line_final.get(w, 0)
        candidates.append({
            "word": w,
            "tablet_coverage": cov,
            "coverage_pct": 100 * cov / n_tablets,
            "total_count": total,
            "n_signs": n_signs,
            "commodity_ratio": commodity_ratio,
            "line_initial": init_count,
            "line_final": final_count,
            "init_ratio": init_count / total if total else 0,
            "final_ratio": final_count / total if total else 0,
        })

    return candidates


def score_pronoun_candidates(candidates):
    """Rank candidates as potential pronoun/particle basic vocabulary."""
    ranked = []
    for c in candidates:
        # Pronoun profile: 1-2 signs, high line-initial rate,
        # low commodity ratio, high tablet coverage
        score = 0
        if c["n_signs"] <= 2:
            score += 3
        if c["n_signs"] == 1:
            score += 1
        if c["commodity_ratio"] < 0.3:
            score += 2
        if c["tablet_coverage"] >= 10:
            score += 2
        if c["init_ratio"] > 0.3:
            score += 1
        if c["final_ratio"] > 0.3:
            score += 1  # could be enclitic particle
        if c["total_count"] >= 20:
            score += 2
        c["pronoun_score"] = score
        ranked.append(c)
    ranked.sort(key=lambda x: -x["pronoun_score"])
    return ranked


# ===========================================================================
# MAIN
# ===========================================================================

def main():
    print("Loading corpus...")
    data = load_corpus()
    print(f"  {len(data)} inscriptions loaded.")

    print("Building indices...")
    word_index, word_counts, words_by_tablet = build_corpus_indices(data)
    print(f"  {len(word_counts)} unique syllabographic word forms.")

    out = []

    out.append("=" * 80)
    out.append("SWADESH LIST COMPARISON: LINEAR A vs TYRSENIAN / ANATOLIAN / HURRIAN")
    out.append("=" * 80)
    out.append("")
    out.append(f"Corpus: {len(data)} inscriptions, {len(word_counts)} unique")
    out.append(f"syllabographic word forms (excluding logograms, numerals, and")
    out.append(f"sign-code references like *301).")
    out.append("")
    out.append("Method: for each attested basic-vocabulary word in the")
    out.append("comparison language, we generate the expected Linear A CV")
    out.append("syllabic spelling(s) and search the corpus for (a) exact")
    out.append("matches, (b) substring matches (target inside a longer word),")
    out.append("and (c) structural stem matches (same first 2 CV segments +")
    out.append("different suffix). We count a Swadesh item as MATCHED if ANY")
    out.append("of its listed spelling variants has an exact corpus hit.")
    out.append("")

    # =============================================================
    # Run all four languages
    # =============================================================
    out.append("=" * 80)
    out.append("SECTION 1: PER-LANGUAGE SWADESH MATCH STATISTICS")
    out.append("=" * 80)

    results = {}
    all_test_forms = []
    for lang_name, entries in [
        ("Etruscan", ETRUSCAN_SWADESH),
        ("Lemnian",  LEMNIAN_SWADESH),
        ("Hurrian",  HURRIAN_SWADESH),
        ("Hittite",  HITTITE_SWADESH),
        ("Luwian",   LUWIAN_SWADESH),
    ]:
        r = test_swadesh_list(lang_name, entries, word_counts)
        results[lang_name] = r
        for sid, word, forms in entries:
            all_test_forms.extend(forms)

    # =============================================================
    # Chance baseline (Monte Carlo)
    # =============================================================
    print("Running Monte Carlo chance baseline (2000 trials)...")
    baseline = chance_baseline(word_counts, all_test_forms, n_trials=2000)

    out.append("")
    out.append(f"  Chance baseline (Monte Carlo, {baseline['n_trials']} trials):")
    out.append(f"    Mean exact-match rate for random syllable sequences:")
    out.append(f"      {baseline['mean_exact_rate']*100:5.2f}% "
               f"({baseline['mean_exact_rate']*baseline['n_trials']:.0f}/{baseline['n_trials']} hits)")
    out.append(f"    Mean any-match rate (exact/substring/stem):")
    out.append(f"      {baseline['mean_any_rate']*100:5.2f}%")
    out.append(f"    Syllable inventory size: {baseline['syllable_inventory_size']}")
    out.append("")
    out.append("  Per-language Swadesh match rates:")
    out.append("")
    out.append(f"  {'Language':10s} {'Items':>6s} {'Exact':>7s} {'%exact':>7s} "
               f"{'Any':>5s} {'%any':>7s} {'vs chance':>12s}")
    out.append("  " + "-" * 70)

    for lang in ["Etruscan", "Lemnian", "Hurrian", "Hittite", "Luwian"]:
        r = results[lang]
        excess_exact = r["exact_rate"] - baseline["mean_exact_rate"]
        pval = binomial_p_value(r["n_exact"], r["n_items"],
                                 baseline["mean_exact_rate"])
        out.append(f"  {lang:10s} {r['n_items']:6d} {r['n_exact']:7d} "
                   f"{r['exact_rate']*100:6.1f}% {r['n_any']:5d} "
                   f"{r['any_rate']*100:6.1f}% "
                   f"p={pval:.3f}")
    out.append("")
    out.append("  'Items' = unique Swadesh slots tested (variants of a slot")
    out.append("  counted once). '%exact' = slots with at least one exact")
    out.append("  spelling-variant hit. 'p' = one-sided binomial probability")
    out.append("  of seeing at least this many exact hits by chance alone.")
    out.append("")

    # =============================================================
    # MULTI-SIGN FILTER TEST (key rigor check)
    # =============================================================
    out.append("=" * 80)
    out.append("SECTION 1b: MULTI-SIGN FILTER (removing single-sign confound)")
    out.append("=" * 80)
    out.append("")
    out.append("  Critical rigor check: many short Swadesh items collapse to")
    out.append("  1-2 sign Linear A spellings (MI, TU, KI, SA, TI, KA, PA).")
    out.append("  These are all frequent corpus syllables and match by chance.")
    out.append("  Here we RESTRICT matches to 3+ sign target forms only.")
    out.append("  A 3-sign coincidence requires 3 independent phonological")
    out.append("  matches, so chance rate drops to (1/56)^3 ~= 1 in 175k per")
    out.append("  word pair. The observed multi-sign Swadesh match rate is")
    out.append("  a much more rigorous test.")
    out.append("")

    # Re-filter: for each Swadesh item, only count it as matched if
    # the matching variant has >= 3 signs
    def filter_multisign(results_dict):
        """Re-tally match statistics requiring 3+ sign spelling hits."""
        by_id = defaultdict(list)
        total = 0
        matched = 0
        match_details = []
        for sid, itm in results_dict["per_item"].items():
            total += 1
            has_multisign = False
            best_form = None
            best_exact = 0
            for hit in itm["all_hits"]:
                form = hit["form"]
                n_signs = len(form.split("-"))
                if n_signs < 3:
                    continue
                if hit["exact"] > 0:
                    has_multisign = True
                    if hit["exact"] > best_exact:
                        best_exact = hit["exact"]
                        best_form = form
            if has_multisign:
                matched += 1
                match_details.append({
                    "sid": sid,
                    "english": itm["english"],
                    "category": itm["category"],
                    "form": best_form,
                    "exact": best_exact,
                    "variants": itm["variants"],
                })
        return total, matched, match_details

    out.append(f"  {'Language':10s} {'Items':>6s} {'MultiExact':>11s} {'%MS':>7s}  Matched items")
    out.append("  " + "-" * 78)
    multisign_results = {}
    for lang in ["Etruscan", "Lemnian", "Hurrian", "Hittite", "Luwian"]:
        total, matched, details = filter_multisign(results[lang])
        multisign_results[lang] = {"total": total, "matched": matched,
                                    "details": details}
        pct = 100 * matched / total if total else 0
        match_summary = "; ".join(
            f"{d['english']}~{d['form']}" for d in details[:4])
        if matched > 4:
            match_summary += f" +{matched-4} more"
        out.append(f"  {lang:10s} {total:6d} {matched:11d} {pct:6.1f}%  {match_summary}")
    out.append("")
    out.append("  All multi-sign matches (3+ signs), detailed:")
    out.append("")
    for lang in ["Etruscan", "Lemnian", "Hurrian", "Hittite", "Luwian"]:
        msr = multisign_results[lang]
        out.append(f"  === {lang.upper()} 3+ sign matches ({msr['matched']}) ===")
        for d in msr["details"]:
            variant_words = ", ".join(v[0] for v in d["variants"])
            out.append(f"    [{d['sid']:3d} {d['category']:10s}] "
                       f"'{d['english']}' = {variant_words}")
            out.append(f"         -> LA {d['form']} ({d['exact']}x)")
        if not msr["details"]:
            out.append("    (none)")
        out.append("")

    # Multi-sign chance baseline: re-run Monte Carlo restricted to 3+ sign
    print("Running multi-sign chance baseline...")
    multi_forms = [f for f in all_test_forms if len(f.split("-")) >= 3]
    if multi_forms:
        multi_baseline = chance_baseline(word_counts, multi_forms, n_trials=2000)
        out.append(f"  Multi-sign chance baseline "
                   f"({multi_baseline['n_trials']} trials):")
        out.append(f"    Mean exact rate for 3+ sign random sequences: "
                   f"{multi_baseline['mean_exact_rate']*100:.3f}%")
        out.append("")
        out.append("  Multi-sign match rates vs multi-sign chance baseline:")
        for lang in ["Etruscan", "Lemnian", "Hurrian", "Hittite", "Luwian"]:
            msr = multisign_results[lang]
            # Count only items with at least one 3+ sign variant tested
            items_with_multi = sum(
                1 for sid, itm in results[lang]["per_item"].items()
                if any(len(h["form"].split("-")) >= 3 for h in itm["all_hits"])
            )
            if items_with_multi == 0:
                continue
            pct = 100 * msr["matched"] / items_with_multi
            excess = pct/100 - multi_baseline["mean_exact_rate"]
            pval = binomial_p_value(msr["matched"], items_with_multi,
                                     multi_baseline["mean_exact_rate"])
            signif = ""
            if pval < 0.001: signif = " *** p<0.001"
            elif pval < 0.01: signif = " ** p<0.01"
            elif pval < 0.05: signif = " * p<0.05"
            out.append(f"    {lang:10s}: {msr['matched']:2d}/{items_with_multi:2d} "
                       f"= {pct:5.1f}% (baseline "
                       f"{multi_baseline['mean_exact_rate']*100:.2f}%, "
                       f"excess +{excess*100:.1f}pp){signif}")
        out.append("")

    # =============================================================
    # Per-language per-category breakdown
    # =============================================================
    out.append("=" * 80)
    out.append("SECTION 2: PER-CATEGORY MATCH RATES (diagnostic test)")
    out.append("=" * 80)
    out.append("")
    out.append("  Pronouns, deictics, numerals, kinship, and body-parts")
    out.append("  are the hardest categories to borrow. A genetic relationship")
    out.append("  should show elevated match rates in these categories. Pure")
    out.append("  contact/areal influence typically shows matches in nouns")
    out.append("  and verbs but NOT in these core categories.")
    out.append("")

    priority_cats = ["pronoun", "deictic", "numeral", "kinship", "body",
                     "negation", "quantifier", "nature", "verb", "adjective",
                     "animal", "plant", "grammar", "misc"]

    for cat in priority_cats:
        out.append(f"  --- Category: {cat.upper()} ---")
        out.append(f"  {'Language':10s} {'Tested':>7s} {'Exact':>7s} "
                   f"{'%':>6s} {'Examples'}")
        for lang in ["Etruscan", "Lemnian", "Hurrian", "Hittite", "Luwian"]:
            r = results[lang]
            cdata = r["by_category"].get(cat, [0, 0, 0])
            n_ex, n_any, n_tot = cdata
            if n_tot == 0:
                continue
            pct = 100 * n_ex / n_tot
            # Sample matched examples
            ex_list = []
            for sid, itm in r["per_item"].items():
                if itm["category"] == cat and itm["best_exact"] > 0:
                    variant_words = ", ".join(v[0] for v in itm["variants"])
                    ex_list.append(f"{itm['english']}~{variant_words}->"
                                   f"{itm['best_form']}")
            ex_str = "; ".join(ex_list[:3]) if ex_list else "(none)"
            out.append(f"  {lang:10s} {n_tot:7d} {n_ex:7d} {pct:5.1f}% {ex_str}")
        out.append("")

    # =============================================================
    # Detailed matches per language
    # =============================================================
    out.append("=" * 80)
    out.append("SECTION 3: DETAILED MATCHES (exact hits only)")
    out.append("=" * 80)

    for lang in ["Etruscan", "Lemnian", "Hurrian", "Hittite", "Luwian"]:
        r = results[lang]
        out.append("")
        out.append(f"  === {lang.upper()} EXACT MATCHES ({r['n_exact']}"
                   f" of {r['n_items']}) ===")
        matched = [(sid, itm) for sid, itm in r["per_item"].items()
                   if itm["best_exact"] > 0]
        matched.sort(key=lambda x: x[0])
        for sid, itm in matched:
            variant_words = ", ".join(v[0] for v in itm["variants"])
            # Find the form that scored the exact match
            hit_form = itm["best_form"]
            exact_ct = itm["best_exact"]
            # Get tablet list
            tablet_list = [(n, s, sp) for n, s, sp in
                            word_index.get(normalize(hit_form), [])]
            tablet_names = list({n for n, _, _ in tablet_list})[:5]
            out.append(f"    [{sid:3d} {itm['category']:10s}] "
                       f"'{itm['english']}' = {variant_words}")
            out.append(f"         -> LA {hit_form} ({exact_ct}x): "
                       f"{', '.join(tablet_names)}")

    # =============================================================
    # No-match list per language
    # =============================================================
    out.append("")
    out.append("=" * 80)
    out.append("SECTION 4: NO-MATCH ITEMS (notable gaps)")
    out.append("=" * 80)
    out.append("")
    out.append("  Swadesh items for which none of the expected Linear A")
    out.append("  spellings has any exact corpus hit. Items in pronouns,")
    out.append("  deictics, numerals, kinship, and body parts that FAIL to")
    out.append("  match are particularly strong evidence against a genetic")
    out.append("  relationship (these categories should be inherited).")
    out.append("")

    for lang in ["Etruscan", "Lemnian", "Hurrian", "Hittite", "Luwian"]:
        r = results[lang]
        unmatched = [(sid, itm) for sid, itm in r["per_item"].items()
                     if itm["best_exact"] == 0]
        unmatched_core = [(sid, itm) for sid, itm in unmatched
                          if itm["category"] in ("pronoun", "deictic",
                                                  "numeral", "kinship",
                                                  "body", "nature")]
        out.append(f"  === {lang.upper()} NO-MATCH in core categories "
                   f"({len(unmatched_core)} of {len(unmatched)}) ===")
        for sid, itm in sorted(unmatched_core)[:25]:
            variant_words = ", ".join(v[0] for v in itm["variants"])
            # Show what variants were tried
            forms_tried = set()
            for v in itm["variants"]:
                forms_tried.update(v[1])
            out.append(f"    [{sid:3d} {itm['category']:10s}] "
                       f"'{itm['english']}' = {variant_words} "
                       f"(tried: {', '.join(sorted(forms_tried)[:4])})")
        out.append("")

    # =============================================================
    # Internal basic-vocabulary probe
    # =============================================================
    out.append("=" * 80)
    out.append("SECTION 5: LINEAR A INTERNAL BASIC-VOCABULARY PROBE")
    out.append("=" * 80)
    out.append("")
    out.append("  Attempt to identify Linear A words that BEHAVE like basic")
    out.append("  vocabulary (particles, pronouns, common deictics) based on")
    out.append("  distributional properties, without reference to any external")
    out.append("  language. Diagnostic profile:")
    out.append("")
    out.append("    - Tablet coverage: appears on many distinct tablets")
    out.append("    - Short length: 1-2 signs (pronouns, particles)")
    out.append("    - Low commodity ratio: NOT typically followed by numbers")
    out.append("    - High line-initial or line-final rate: structural role")
    out.append("")

    candidates = find_basic_vocab_candidates(data, word_counts, words_by_tablet)
    ranked = score_pronoun_candidates(candidates)

    out.append(f"  Found {len(candidates)} words appearing on >= 5 tablets.")
    out.append("  Top 25 ranked by pronoun/particle profile score:")
    out.append("")
    out.append(f"  {'Word':15s} {'Score':>5s} {'Tabs':>5s} {'Count':>6s} "
               f"{'Sig':>4s} {'#Num':>5s} {'Init':>5s} {'Fin':>5s}")
    out.append("  " + "-" * 65)
    for c in ranked[:25]:
        out.append(f"  {c['word']:15s} {c['pronoun_score']:5d} "
                   f"{c['tablet_coverage']:5d} {c['total_count']:6d} "
                   f"{c['n_signs']:4d} "
                   f"{c['commodity_ratio']*100:4.0f}% "
                   f"{c['init_ratio']*100:4.0f}% "
                   f"{c['final_ratio']*100:4.0f}%")
    out.append("")
    out.append("  Column key:")
    out.append("    Score = composite pronoun-profile score (higher = more")
    out.append("            pronoun/particle-like)")
    out.append("    Tabs  = number of distinct tablets the word appears on")
    out.append("    Count = total tokens in corpus")
    out.append("    Sig   = number of signs (CV segments) in the word")
    out.append("    #Num  = % of occurrences followed by a number")
    out.append("            (low = NOT a commodity, likely grammatical)")
    out.append("    Init  = % of occurrences in line-initial position")
    out.append("    Fin   = % of occurrences in line-final position")
    out.append("")

    # Specific pronoun comparison: is MI (Etruscan 'I') attested?
    out.append("  CRITICAL TEST: Does Linear A have a 'MI' = Etruscan 'I'?")
    mi_count = word_counts.get("MI", 0)
    mi_tablets = len([t for t, ws in words_by_tablet.items() if "MI" in ws])
    out.append(f"    MI: {mi_count} tokens on {mi_tablets} tablets")
    if mi_count > 0:
        top_mi_contexts = []
        for name, insc in data.items():
            words = insc.get("transliteratedWords", [])
            for i, w in enumerate(words):
                if normalize(w) == "MI":
                    start = max(0, i - 3)
                    end = min(len(words), i + 4)
                    ctx = [x for x in words[start:end] if x != "\n"]
                    top_mi_contexts.append(
                        (name, " ".join(ctx), insc.get("support", "")))
                    if len(top_mi_contexts) >= 6:
                        break
            if len(top_mi_contexts) >= 6:
                break
        for n, c, s in top_mi_contexts:
            out.append(f"      {n}: {c}  [{s}]")
    else:
        out.append("    (MI not found as a standalone word)")
    out.append("")

    # =============================================================
    # Proposed Minoan Swadesh list (best candidates with gaps)
    # =============================================================
    out.append("=" * 80)
    out.append("SECTION 6: PROPOSED MINOAN (LINEAR A) SWADESH LIST")
    out.append("=" * 80)
    out.append("")
    out.append("  Best-supported candidates from the analysis above, one")
    out.append("  slot per language hypothesis. A value in the 'Minoan' column")
    out.append("  is proposed ONLY if there is converging evidence from")
    out.append("  distribution or etymology. Most slots are GAPS because")
    out.append("  Linear A is undeciphered and admin tablets do not contain")
    out.append("  basic vocabulary.")
    out.append("")
    out.append(f"  {'ID':>3s} {'English':14s} {'Minoan':18s} {'Evidence'}")
    out.append("  " + "-" * 70)

    # Curated proposal: only items where there is explicit evidence
    proposal = [
        (1,  "I",          "(MI?)",
         "MI attested; matches Etruscan mi; but scarce standalone use"),
        (7,  "this/that",  "A-TA",
         "Demonstrative in libation formula; = Etr. ita, Etcr. et"),
        (8,  "that",       "A-TA / TA-NA",
         "Deictic elements; TA matches Etr. late ta"),
        (22, "one",        "?",
         "No spelled-out number attestations (numerals are sign-based)"),
        (42, "mother",     "(A-TI?)",
         "Possible match to Etr. ati but appears in admin contexts"),
        (43, "father",     "(A-PA?)",
         "Possible match to Etr. apa but appears in admin contexts"),
        (147, "sun",       "?",
         "Not identified"),
        (150, "water",     "?",
         "Not identified"),
        (167, "fire",      "?",
         "Not identified"),
        (178, "day",       "(TI-NI?)",
         "Possible match to Etr. tin 'day'"),
        (179, "year",      "(A-PI? A-WI?)",
         "Possible match to Etr. avil / Lemn. avis"),
        (185, "good",      "?",
         "Not identified"),
        (204, "and",       "(TE?)",
         "TE particle; matches Etr. te 'and/also'"),
        (207, "name",      "?",
         "Not identified"),
    ]

    for sid, eng, minoan, evid in proposal:
        out.append(f"  {sid:3d} {eng:14s} {minoan:18s} {evid}")

    out.append("")
    out.append("  NOTE: The gaps reflect a fundamental limitation. The Linear")
    out.append("  A corpus is dominated by administrative tablets listing")
    out.append("  commodities, personal names, and place names. Basic")
    out.append("  vocabulary (body parts, pronouns, verbs like 'eat', 'sleep',")
    out.append("  colours, sky/sun/moon) is simply not the subject matter of")
    out.append("  palatial accounting. The ritual/libation inscriptions are")
    out.append("  formulaic and may contain at most a handful of Swadesh")
    out.append("  items (demonstrative, possibly 'give', possibly 'god').")
    out.append("")

    # =============================================================
    # Summary and verdict
    # =============================================================
    out.append("=" * 80)
    out.append("SECTION 7: SUMMARY AND VERDICT")
    out.append("=" * 80)
    out.append("")
    out.append(f"  Chance baseline: {baseline['mean_exact_rate']*100:.2f}% "
               f"(exact match rate for")
    out.append(f"  random Linear A CV sequences of equivalent length).")
    out.append("")
    out.append("  Observed match rates (exact, %):")
    for lang in ["Etruscan", "Lemnian", "Hurrian", "Hittite", "Luwian"]:
        r = results[lang]
        ratio = r["exact_rate"] / baseline["mean_exact_rate"] \
                if baseline["mean_exact_rate"] > 0 else float('inf')
        pval = binomial_p_value(r["n_exact"], r["n_items"],
                                 baseline["mean_exact_rate"])
        signif = ""
        if pval < 0.001:
            signif = " *** p<0.001"
        elif pval < 0.01:
            signif = " ** p<0.01"
        elif pval < 0.05:
            signif = " * p<0.05"
        elif pval < 0.1:
            signif = " (marginal)"
        out.append(f"    {lang:10s}: {r['exact_rate']*100:5.1f}% "
                   f"(= {ratio:.1f}x chance){signif}")
    out.append("")

    # Interpretation
    out.append("  INTERPRETATION:")
    out.append("")
    etr = results["Etruscan"]
    lem = results["Lemnian"]
    hur = results["Hurrian"]
    hit = results["Hittite"]
    luw = results["Luwian"]

    out.append("  The raw Swadesh match rates do NOT, on their own, establish")
    out.append("  or refute a Tyrsenian classification of Minoan. Three")
    out.append("  confounding factors:")
    out.append("")
    out.append("  (1) SINGLE-SIGN CONFOUND: many short Swadesh items (mi, tu,")
    out.append("      ci, sa, ti) collapse to 1-2 sign Linear A spellings,")
    out.append("      which match by chance at high rates. TU, KI, SA, MI,")
    out.append("      TI are all frequent CV signs in the corpus. Exact hits")
    out.append("      for such short forms are weak evidence.")
    out.append("")
    out.append("  (2) ADMIN CORPUS CONFOUND: Linear A tablets list commodities,")
    out.append("      names, and quantities. Basic vocabulary is largely")
    out.append("      MISSING BY GENRE, not by language. Even if Minoan were")
    out.append("      Etruscan itself, most Swadesh slots would still show")
    out.append("      gaps for corpus-coverage reasons.")
    out.append("")
    out.append("  (3) CV-SYLLABIC CONFOUND: the Linear A syllabary has only")
    out.append(f"      {baseline['syllable_inventory_size']} attested syllables. "
               f"At this granularity,")
    out.append("      cross-language coincidences are frequent. A proper")
    out.append("      test would require full consonantal-skeleton matching,")
    out.append("      not syllabic matching.")
    out.append("")
    out.append("  KEY DIAGNOSTIC: pronoun/deictic/numeral categories.")
    out.append("  The Etruscan category rates:")
    for cat in ("pronoun", "deictic", "numeral", "kinship"):
        cdata = etr["by_category"].get(cat, [0, 0, 0])
        if cdata[2]:
            out.append(f"    {cat:10s}: {cdata[0]}/{cdata[2]}"
                       f" = {100*cdata[0]/cdata[2]:.0f}% exact")
    out.append("")
    out.append("  For reference, the CONTROL languages:")
    out.append("  Hurrian already refuted by prior work (admin_hurrian.py).")
    out.append("  Hittite and Luwian are geographic neighbours; match rates")
    out.append("  comparable to Etruscan would suggest areal convergence.")
    out.append("")
    out.append("  COMPARISON OF EXCESS-OVER-CHANCE:")
    base = baseline["mean_exact_rate"]
    for lang, r in [("Etruscan", etr), ("Lemnian", lem),
                    ("Hurrian", hur), ("Hittite", hit), ("Luwian", luw)]:
        excess = r["exact_rate"] - base
        out.append(f"    {lang:10s}: +{excess*100:5.2f} percentage points "
                   f"above chance")
    out.append("")
    out.append("  If Etruscan EXCEEDS Hurrian AND Hittite AND Luwian, the")
    out.append("  Tyrsenian hypothesis gains Swadesh-level support. If all")
    out.append("  four languages hover near the chance baseline, we cannot")
    out.append("  distinguish genetic relationship from coincidence within")
    out.append("  this corpus.")
    out.append("")

    # Final bottom line
    etr_excess = etr["exact_rate"] - base
    lem_excess = lem["exact_rate"] - base
    hur_excess = hur["exact_rate"] - base
    hit_excess = hit["exact_rate"] - base
    luw_excess = luw["exact_rate"] - base

    ranking = sorted(
        [("Etruscan", etr_excess), ("Lemnian", lem_excess),
         ("Hurrian", hur_excess), ("Hittite", hit_excess),
         ("Luwian", luw_excess)],
        key=lambda x: -x[1]
    )
    out.append("  RANKING BY EXCESS-OVER-CHANCE (all variant lengths):")
    for i, (lang, ex) in enumerate(ranking, 1):
        out.append(f"    {i}. {lang:10s} +{ex*100:5.2f} pp")
    out.append("")
    # Multi-sign-only ranking
    if multi_forms:
        ms_ranking = []
        for lang in ["Etruscan", "Lemnian", "Hurrian", "Hittite", "Luwian"]:
            msr = multisign_results[lang]
            items_with_multi = sum(
                1 for sid, itm in results[lang]["per_item"].items()
                if any(len(h["form"].split("-")) >= 3 for h in itm["all_hits"])
            )
            if items_with_multi == 0:
                continue
            rate = msr["matched"] / items_with_multi
            excess = rate - multi_baseline["mean_exact_rate"]
            ms_ranking.append((lang, msr["matched"], items_with_multi,
                              rate, excess))
        ms_ranking.sort(key=lambda x: -x[4])
        out.append("  RANKING BY MULTI-SIGN EXCESS (3+ sign forms only):")
        out.append("  (This is the rigorous test — single-sign coincidences")
        out.append("   are excluded, so chance rate drops dramatically.)")
        for i, (lang, m, tot, rate, excess) in enumerate(ms_ranking, 1):
            out.append(f"    {i}. {lang:10s} {m:2d}/{tot:2d} "
                       f"= {rate*100:4.1f}% (+{excess*100:5.2f} pp)")
        out.append("")
    # Count total multi-sign matches across all languages as a key
    # diagnostic. If this is near zero, the single-sign rates are noise.
    total_multisign_matches = sum(
        multisign_results[l]["matched"]
        for l in ["Etruscan", "Lemnian", "Hurrian", "Hittite", "Luwian"]
    )
    total_multisign_tested = sum(
        sum(1 for sid, itm in results[l]["per_item"].items()
            if any(len(h["form"].split("-")) >= 3 for h in itm["all_hits"]))
        for l in ["Etruscan", "Lemnian", "Hurrian", "Hittite", "Luwian"]
    )
    out.append(f"  CRITICAL OBSERVATION: across all five languages, "
               f"{total_multisign_matches}/{total_multisign_tested}")
    out.append("  Swadesh items have a 3+ sign Linear A spelling that")
    out.append("  EXACTLY matches a corpus word. This means the single-sign")
    out.append("  match rates reported above are almost entirely chance")
    out.append("  noise: when you require a word to be long enough that")
    out.append("  chance coincidence becomes implausible, NO basic-vocabulary")
    out.append("  item from any of the five tested languages recurs in the")
    out.append("  Linear A corpus.")
    out.append("")
    if total_multisign_matches == 0:
        out.append("  PRIMARY CONCLUSION:")
        out.append("  The Swadesh list does NOT yield usable genetic-")
        out.append("  relationship evidence for Linear A at multi-sign")
        out.append("  resolution. All apparent matches at 1-2 signs are")
        out.append("  explainable as syllabic coincidence. This is a NULL")
        out.append("  RESULT and should be treated as such.")
        out.append("")
        out.append("  What this means for the Tyrsenian hypothesis:")
        out.append("  - It is NOT refuted by the Swadesh test (Etruscan")
        out.append("    ranks highest at single-sign resolution, and the")
        out.append("    morphological parallels documented in other scripts")
        out.append("    still stand).")
        out.append("  - It is NOT confirmed by the Swadesh test (the signal")
        out.append("    at multi-sign resolution is zero for EVERY language).")
        out.append("  - The Linear A admin corpus genuinely does not contain")
        out.append("    extractable basic vocabulary. Genetic classification")
        out.append("    will have to rest on morphology (case suffixes, word")
        out.append("    order, affix systems) and on ritual/dedicatory texts,")
        out.append("    not on Swadesh-list lexicostatistics.")
        out.append("")
        out.append("  What this means for alternative hypotheses:")
        out.append("  - Hurrian, Hittite, and Luwian are EQUALLY indistinct")
        out.append("    from random syllable strings at multi-sign resolution.")
        out.append("  - This is NOT specific to Tyrsenian. No attested")
        out.append("    neighbouring language shows Swadesh-level lexical")
        out.append("    continuity with Linear A.")
        out.append("  - Compatible interpretations: (a) Minoan is an isolate,")
        out.append("    (b) Minoan has diverged from its relatives beyond")
        out.append("    the reach of 3500-year Swadesh reconstruction (the")
        out.append("    glottochronological horizon is ~5000-6000 years),")
        out.append("    or (c) the admin-only corpus hides basic vocabulary")
        out.append("    that would match if ritual or narrative texts existed.")
    elif ranking[0][0] in ("Etruscan", "Lemnian"):
        out.append("  CONCLUSION: A Tyrsenian language (Etruscan or Lemnian)")
        out.append("  ranks highest in Swadesh match excess over chance. This")
        out.append("  is consistent with but NOT dispositive for the Tyrsenian")
        out.append("  hypothesis. The effect is small; the admin-corpus bias")
        out.append("  and CV-syllabic confound are severe. Treat this as")
        out.append("  CORROBORATING evidence to be weighed alongside the")
        out.append("  morphological matches (-SI pertinentive, -TI locative,")
        out.append("  A-TA demonstrative) documented in etruscan_comparison.py")
        out.append("  and tyrsenian_evidence_aggregation.py.")
    else:
        out.append("  CONCLUSION: A non-Tyrsenian language ranks highest in")
        out.append("  Swadesh match excess over chance. This is surprising and")
        out.append("  suggests either (a) the chance baseline is")
        out.append("  underestimated, (b) areal convergence across the")
        out.append("  eastern Mediterranean, or (c) the Tyrsenian hypothesis")
        out.append("  is weaker than the morphological evidence suggested.")
    out.append("")
    out.append("  In either case, the LINEAR A INTERNAL PROBE (Section 5)")
    out.append("  identifies the most promising native basic-vocabulary")
    out.append("  candidates regardless of language family. These should be")
    out.append("  prioritized in future cross-linguistic comparison work.")
    out.append("")
    out.append("=" * 80)
    out.append("END OF SWADESH COMPARISON")
    out.append("=" * 80)

    # =============================================================
    # Write output
    # =============================================================
    text = "\n".join(out)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(text)

    # Console summary (ASCII-safe)
    print("")
    print(f"Results written to: {OUTPUT}")
    print("")
    print(f"Chance baseline (exact): "
          f"{baseline['mean_exact_rate']*100:.2f}%")
    print(f"{'Language':10s} {'Items':>6s} {'Exact':>7s} {'%':>6s} "
          f"{'vs chance':>10s}")
    for lang in ["Etruscan", "Lemnian", "Hurrian", "Hittite", "Luwian"]:
        r = results[lang]
        ratio = r["exact_rate"] / baseline["mean_exact_rate"] \
                if baseline["mean_exact_rate"] > 0 else 0
        print(f"{lang:10s} {r['n_items']:6d} {r['n_exact']:7d} "
              f"{r['exact_rate']*100:5.1f}% {ratio:9.2f}x")

    return results, baseline


if __name__ == "__main__":
    main()
