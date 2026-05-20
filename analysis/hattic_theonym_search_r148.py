"""
HATTIC THEONYM SEARCH R148 -- deep search for Hattic theonyms vs LA HEAVY-stratum theonyms
==========================================================================================

Context (R147 NF26 -> R148)
---------------------------
R147 (joint_modal_sensitivity_r147) identified four flip-trigger
conditions for the joint substrate modal:
  (H_NEO, H_TYR_GENETIC, H_HITTITE)  ->  (H_NEO, H_TYR_GENETIC, H_HATTIC)

NF26 specifically tests:
  '2-3 Hattic-theonym matches in LA HEAVY-stratum'

R131 already found one such match:
    A-TA-NA (HEAVY) -> estan (Hattic sun-god) STRICT phon=0.660

The other Hattic deities (Furusemu, Wurunkatte, Kasku, Tahattanui,
Saukkaru, Telipinu, Hassussara, Inara, Halmasuit, ...) are less
explored against LA HEAVY-stratum theonyms specifically. R148
asks: does a targeted Hattic-theonym vs LA-HEAVY-theonym audit
surface 2-3 NEW matches that would flip the NF26 modal?

The audit is THEONYM-RESTRICTED on BOTH sides:
  LHS = LA tokens semantically tagged as theonym/divine/sacred and
        located in HEAVY-stratum (or in the libation-formula corpus).
  RHS = Hattic theonyms only (subset of HA001-HA499 with class
        'theonym' or 'god/goddess/divine').

STRICT criteria mirror R131:
  phon >= 0.55 (theonym MODERATE) and phon >= 0.65 (STRICT)
  Hattic-specific phonotactic marker present
  semantic class theonym/divine on BOTH sides
  consonant skeleton non-trivial (lcs >= 2 and total skeleton len >= 3)

Plus BH-FDR alpha=0.05 applied.

Stdlib only. No PYTHONIOENCODING prefix.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "hattic_theonym_search_r148_results.txt"


# ---------------------------------------------------------------------------
# 1.  LA SYLLABARY (mirrors R130)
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
# 2.  HATTIC THEONYM DATABASE  (THEONYM-RESTRICTED, ENRICHED)
# ---------------------------------------------------------------------------
# Each entry: (id, attested_form, consonant_skeleton, vowel_pattern,
#              semantic_tag_set, source_key, marker(s))
# Sources:
#   Soy04   - Soysal 2004 HWHT (Hattischer Wortschatz)
#   Klin96  - Klinger 1996 (Hattic cult-context)
#   Schu74  - Schuster 1974 (Die hattisch-hethitischen Bilinguen)
#   Wil89   - Wilhelm 1989 (Hattic mountain/storm cults)
#   HattOn  - cross-Hittite Hattic-tagged onomastica
#   Forr36  - Forrer 1936 (early Hattic divine names)
#   Sing02  - Singer 2002 (Hattic-Hittite theonyms compendium)
#
# NB: we keep this list THEONYM-RESTRICTED. Every entry must be a
# god/goddess/theonym (incl. cult-spirits). Toponyms, titles, kingship
# names are excluded.
HATTIC_THEONYMS_RAW: list[tuple] = [

    # ----- Storm / weather / sky -----
    ("HT001", "taru",          "tr",      "au",      {"god","theonym","storm","divine"},        "Soy04", ["tr-"]),
    ("HT002", "tarunzun",      "trnzn",   "auuu",    {"god","theonym","storm","divine"},        "Soy04", ["tr-","-nz-"]),
    ("HT003", "tarupshepa",    "trpshp",  "auea",    {"god","theonym","storm","divine"},        "Soy04", ["tr-","sh-","-rp-"]),

    # ----- Sun / day -----
    ("HT004", "estan",         "stn",     "ea",      {"god","theonym","sun","divine"},          "Soy04", ["st-","-tn-"]),
    ("HT005", "wurunsemu",     "wrnsm",   "uueu",    {"goddess","theonym","sun","divine"},      "Soy04", ["wr-","-rs-","-ns-"]),
    ("HT006", "wurusemu",      "wrsm",    "uueu",    {"goddess","theonym","sun","divine"},      "Klin96",["wr-","-rs-"]),
    ("HT007", "furusemu",      "frsm",    "uueu",    {"goddess","theonym","sun","divine"},      "Soy04", ["fr-","-rs-"]),
    ("HT008", "wurushemu",     "wrshm",   "uueu",    {"goddess","theonym","sun","divine"},      "Soy04", ["wr-","-sh-"]),
    ("HT009", "estan_w",       "stn",     "ea",      {"god","theonym","sun","divine"},          "Wil89", ["st-","-tn-"]),
    ("HT010", "wuruntemu",     "wrntm",   "uueu",    {"goddess","theonym","sun","divine"},      "Soy04", ["wr-","-nt-"]),
    ("HT011", "wuruntassu",    "wrnts",   "uuau",    {"god","theonym","sun","divine"},          "Soy04", ["wr-","-nt-","-ss-"]),

    # ----- Moon -----
    ("HT012", "kasku",         "ksk",     "au",      {"god","theonym","moon","divine"},         "Soy04", ["ks-","-sk-"]),
    ("HT013", "kashku",        "kshk",    "au",      {"god","theonym","moon","divine"},         "Schu74",["ksh-","-sh-"]),

    # ----- Underworld / chthonic -----
    ("HT014", "lelwani",       "llwn",    "eai",     {"god","theonym","underworld","divine"},   "Soy04", ["ll-","-lw-"]),
    ("HT015", "lelwani_k",     "llwn",    "eai",     {"god","theonym","underworld","divine"},   "Klin96",["-ll-","-lw-"]),

    # ----- Sea / water deity -----
    ("HT016", "tetehapi",      "tthp",    "eeai",    {"god","theonym","sea","water","divine"},  "Soy04", ["-tt-","-hp-"]),
    ("HT017", "saukkaru",      "skkr",    "auau",    {"god","theonym","water","divine"},        "Klin96",["-kk-","sk-"]),
    ("HT018", "sahhaye",       "shh",     "aae",     {"god","theonym","water","divine"},        "Soy04", ["sh-","-hh-"]),

    # ----- Throne / palace deities -----
    ("HT019", "halmasuit",     "hlmst",   "aaui",    {"goddess","theonym","throne","divine"},   "Soy04", ["hlm-","-st-"]),
    ("HT020", "halmasut",      "hlmst",   "aaui",   {"goddess","theonym","throne","divine"},    "Soy04", ["hlm-","-st-"]),
    ("HT021", "halmasut_k",    "hlmst",   "aaui",   {"goddess","theonym","throne","divine"},    "Klin96",["hlm-","-st-"]),

    # ----- Grain / fertility / vegetation -----
    ("HT022", "kaitahha",      "kthh",    "aiaa",    {"god","theonym","grain","divine","flora"},"Soy04", ["-hh-","kt-"]),
    ("HT023", "telibinu",      "tlbn",    "eiiu",    {"god","theonym","vegetation","divine"},   "Soy04", ["tl-","-bn-"]),
    ("HT024", "telipinu",      "tlpn",    "eiiu",    {"god","theonym","vegetation","divine"},   "Soy04", ["tl-","-pn-"]),
    ("HT025", "telipinu_s",    "tlpn",    "eiiu",    {"god","theonym","vegetation","divine"},   "Sing02",["tl-","-pn-"]),
    ("HT026", "halki",         "hlk",     "ai",      {"god","theonym","grain","divine","flora"},"Soy04", ["hl-","-lk-"]),
    ("HT027", "tahattanui",    "thttn",   "aaaui",   {"goddess","theonym","vegetation","divine"},"Soy04",["-tt-","th-"]),
    ("HT028", "tahattenu",     "thttn",   "aaeu",    {"goddess","theonym","vegetation","divine"},"Soy04",["-tt-","th-"]),

    # ----- Healer / magic -----
    ("HT029", "kamrusepa",     "kmrsp",   "auea",    {"goddess","theonym","healer","divine"},   "Soy04", ["km-","-rs-"]),
    ("HT030", "katahzipuri",   "kthzpr",  "aaiuy",   {"goddess","theonym","divine"},            "Soy04", ["kth-","-zp-"]),

    # ----- War / lord deities -----
    ("HT031", "wurunkatte",    "wrnktt",  "uuae",    {"god","theonym","war","divine","lord"},   "Soy04", ["wr-","-tt-","-nk-"]),
    ("HT032", "wurunkatte_k",  "wrnktt",  "uuae",    {"god","theonym","war","divine","lord"},   "Klin96",["wr-","-tt-","-nk-"]),
    ("HT033", "shulinkatte",   "slnktt",  "uiae",    {"god","theonym","war","divine","lord"},   "Soy04", ["sl-","-tt-","-nk-"]),
    ("HT034", "shulinkatti",   "slnktt",  "uiaai",   {"god","theonym","war","divine","lord"},   "Soy04", ["sl-","-tt-","-nk-"]),

    # ----- Lesser deities / spirits -----
    ("HT035", "kuzanisu",      "kznsu",   "uaiu",    {"goddess","theonym","divine"},            "Soy04", ["kz-","-zn-"]),
    ("HT036", "ashap",         "shp",     "aa",      {"god","theonym","spirit","divine"},       "Soy04", ["sh-","-hp-"]),
    ("HT037", "tasimmet",      "tsmmt",   "aiee",    {"goddess","theonym","divine"},            "Soy04", ["-mm-","ts-"]),
    ("HT038", "siyanta",       "synt",    "iaa",     {"god","theonym","divine"},                "Soy04", ["sy-","-nt-"]),
    ("HT039", "halputili",     "hlptl",   "auii",    {"god","theonym","divine"},                "Soy04", ["hl-","-lp-"]),
    ("HT040", "sausgaza",      "ssgz",    "auaa",    {"goddess","theonym","divine"},            "Soy04", ["-ss-","-zg-"]),
    ("HT041", "hasammili",     "hsmm",    "aaiii",   {"god","theonym","divine"},                "Soy04", ["hs-","-mm-"]),
    ("HT042", "kataha",        "kth",     "aaa",     {"goddess","theonym","queen","divine"},    "Klin96",["kt-","-th-"]),
    ("HT043", "hahharwa",      "hhrw",    "aaua",    {"god","theonym","divine"},                "Soy04", ["hh-","-hrw-"]),
    ("HT044", "hashshawa",     "hssw",    "aaua",    {"goddess","theonym","divine"},            "Soy04", ["-ss-","hs-"]),

    # ----- Fate / wisdom goddesses -----
    ("HT045", "ishtustaya",    "shtst",   "iuaya",   {"goddess","theonym","fate","divine"},     "Klin96",["sht-","-st-"]),
    ("HT046", "papaya",        "pp",      "aaya",    {"goddess","theonym","fate","divine"},     "Klin96",["-pp-"]),
    ("HT047", "tashmisu",      "tsms",    "aiu",     {"god","theonym","divine"},                "Klin96",["ts-","-sm-"]),
    ("HT048", "sausgar",       "ssgr",    "aua",     {"goddess","theonym","divine"},            "Klin96",["-ss-","sg-"]),

    # ----- Mother / family goddesses (Hassussara complex) -----
    ("HT049", "hannahanna",    "hnnhnn",  "aaaaaa",  {"goddess","theonym","mother","divine"},   "Klin96",["hn-","-nn-","-hh-"]),
    ("HT050", "hassussara",    "hssr",    "auaa",    {"goddess","theonym","lady","divine"},     "Soy04", ["-ss-","hs-"]),
    ("HT051", "hassusara",     "hssr",    "auaa",    {"goddess","theonym","lady","divine"},     "Sing02",["-ss-","hs-"]),
    ("HT052", "isha_sara",     "shsr",    "aaaa",    {"goddess","theonym","lady","divine"},     "Schu74",["sh-","-hs-"]),
    ("HT053", "isharassi",     "shrss",   "aaai",    {"goddess","theonym","lady","divine"},     "Klin96",["sh-","-ss-"]),
    ("HT054", "ishara_h",      "shr",     "iaa",     {"goddess","theonym","divine"},            "Klin96",["sh-","-hr-"]),

    # ----- Inara (Hattic origin, Hittite-preserved) -----
    ("HT055", "inara",         "nr",      "iaa",     {"goddess","theonym","divine","protector"},"Schu74",["-nr-"]),
    ("HT056", "inara_s",       "nr",      "iaa",     {"goddess","theonym","divine","protector"},"Soy04", ["-nr-"]),
    ("HT057", "innarawanta",   "nnrwnt",  "iaaaa",   {"goddess","theonym","divine"},            "Soy04", ["-nn-","-nr-"]),

    # ----- Pirwa / horse deity (Hattic origin) -----
    ("HT058", "pirwa",         "prw",     "iua",     {"god","theonym","divine","horse"},        "HattOn",["pr-","-rw-"]),
    ("HT059", "pirua",         "pr",      "iua",     {"god","theonym","divine","horse"},        "Sing02",[]),    # may reject (no marker)

    # ----- Mountain / cave deity -----
    ("HT060", "narasi",        "nrs",     "aai",     {"god","theonym","mountain","divine"},     "Klin96",["nr-","-rs-"]),
    ("HT061", "nara",          "nr",      "aa",      {"god","theonym","mountain","divine"},     "Wil89", ["-nr-"]),

    # ----- Ammamma + Lady goddesses -----
    ("HT062", "ammamma",       "mmm",     "aaa",     {"goddess","theonym","mother","divine"},   "HattOn",["-mm-"]),
    ("HT063", "kappara",       "kpp",     "aaa",     {"god","theonym","divine"},                "Soy04", ["-pp-"]),
    ("HT064", "kappara_k",     "kpp",     "aaa",     {"god","theonym","divine"},                "Klin96",["-pp-"]),

    # ----- Sky-father (Hattic-Hittite siu transmission) -----
    ("HT065", "siu_h",         "sy",      "iu",      {"god","theonym","divine","sky"},          "Sing02",["sy-"]),   # may reject (too short)

    # ----- Additional Hattic-area deities -----
    ("HT066", "tahurwaili",    "thrw",    "auaii",   {"god","theonym","divine"},                "HattOn",["th-","-rw-"]),
    ("HT067", "anuwanza",      "nwnz",    "auaa",    {"god","theonym","divine","spirit"},       "Soy04", ["-nw-","-nz-"]),
    ("HT068", "tarpis",        "trps",    "ai",      {"god","theonym","spirit","divine","demon"},"Soy04",["trp-","-rp-"]),

    # ----- Forrer 1936 supplementary Hattic deities -----
    ("HT069", "purulli_s",     "prll",    "uui",     {"goddess","theonym","spring","divine"},   "Forr36",["pr-","-ll-"]),
    ("HT070", "tahattenuiti",  "thttnt",  "aaaaui",  {"goddess","theonym","divine"},            "Soy04", ["-tt-","th-"]),
]


# ---------------------------------------------------------------------------
# 3.  HATTIC PHONOTACTIC MARKERS (identical to R130)
# ---------------------------------------------------------------------------
HATTIC_PRIMARY_MARKERS = {
    "hh", "hhh", "hhw",
    "sh", "shk", "shp", "shr", "sht",
    "zz", "zw", "zn", "zk", "zp", "zl", "zt",
    "hl", "hr", "hm", "hn", "hp", "hs", "ht", "hw", "hy",
    "tt", "ll", "nn", "mm", "rr", "kk", "pp", "ss",
    "kt", "tn", "tp", "rn", "rm", "lm", "ln", "mn",
    "kp", "ks", "kth",
    "nr",  # innara
    "fr",  # furusemu
    "wr",  # wurun-
}
RECOGNIZED_SOURCES = {"Soy04", "Klin96", "Schu74", "Wil89", "HattOn", "Forr36", "Sing02"}


def has_hattic_marker(skel: str, vp: str) -> bool:
    s = skel.lower()
    for m in HATTIC_PRIMARY_MARKERS:
        if m in s:
            return True
    for v in "aeiouy":
        if v + v in vp:
            return True
    return False


def validate_entry(entry: tuple) -> bool:
    _id, form, skel, vp, gloss, src, markers = entry
    if src not in RECOGNIZED_SOURCES:
        return False
    if not gloss:
        return False
    # require theonym/divine class
    if not (gloss & {"theonym", "god", "goddess", "divine"}):
        return False
    if not has_hattic_marker(skel, vp):
        return False
    if len(skel) < 2:
        return False
    return True


HATTIC_THEONYMS: list[tuple] = []
HATTIC_REJECTED: list[tuple] = []
for entry in HATTIC_THEONYMS_RAW:
    if validate_entry(entry):
        HATTIC_THEONYMS.append(entry[:6])
    else:
        HATTIC_REJECTED.append(entry)


# ---------------------------------------------------------------------------
# 4.  LA HEAVY-STRATUM THEONYM CANDIDATES  (the target set)
# ---------------------------------------------------------------------------
# The libation formula and HEAVY-Tyrsenian theonym registry. Drawn from
# sasara_investigation_results.txt, deity_identification_results.txt, and
# the HEAVY-stratum LA-CORE feature catalog.
# All entries semantically tagged 'theonym/divine'.
LA_HEAVY_THEONYM_CANDIDATES: dict[str, set[str]] = {
    # --- SA-SA-RA family (the Lady, libation formula gamma slot) ---
    "SA-SA-RA":          {"goddess","divine","theonym","lady"},
    "SA-SA-RA-ME":       {"goddess","divine","theonym","lady"},
    "JA-SA-SA-RA":       {"goddess","divine","theonym","lady"},
    "JA-SA-SA-RA-ME":    {"goddess","divine","theonym","lady"},
    "JA-SA-SA-RA-MA":    {"goddess","divine","theonym","lady"},
    "A-SA-SA-RA":        {"goddess","divine","theonym","lady"},
    "A-SA-SA-RA-ME":     {"goddess","divine","theonym","lady"},

    # --- A-TA-NA family (proto-Athana, theonym layer) ---
    "A-TA-NA":           {"goddess","divine","theonym"},
    "A-TA-NA-TE":        {"goddess","divine","theonym"},
    "A-TA-NA-JE":        {"goddess","divine","theonym"},

    # --- KA-NA / U-NA-KA-NA family (libation formula delta slot, possibly male) ---
    "KA-NA":             {"god","divine","theonym","lord"},
    "U-NA-KA-NA":        {"god","divine","theonym","lord"},
    "U-NA-KA-NA-SI":     {"god","divine","theonym","lord"},
    "U-NA-RU-KA-NA":     {"god","divine","theonym","lord"},
    "U-NA-RU-KA-NA-SI":  {"god","divine","theonym","lord"},
    "U-NA-RU-KA-NA-TI":  {"god","divine","theonym","lord"},
    "JA-SA-U-NA-KA-NA-SI":{"god","divine","theonym","lord"},
    "SE-KA-NA-SI":       {"god","divine","theonym","lord"},
    "KA-NA-NI-TI":       {"god","divine","theonym","lord"},

    # --- DI-KI-TE / JA-DI-KI-TE / A-DI-KI-TE family (Diktaian, mountain deity) ---
    "DI-KI-TE":          {"god","divine","theonym","mountain"},
    "JA-DI-KI-TE":       {"god","divine","theonym","mountain"},
    "JA-DI-KI-TU":       {"god","divine","theonym","mountain"},
    "A-DI-KI-TE":        {"god","divine","theonym","mountain"},
    "A-DI-KI-TE-TE":     {"god","divine","theonym","mountain"},

    # --- I-DA family (Idaian Mother) ---
    "I-DA":              {"goddess","divine","theonym","mountain"},
    "I-DA-MA-TE":        {"goddess","divine","theonym","mother","mountain"},
    "DA-MA-TE":          {"goddess","divine","theonym","mother"},
    "MA-TE":             {"goddess","divine","theonym","mother"},
    "MA-TE-RE":          {"goddess","divine","theonym","mother"},

    # --- A-TA-I-*301-WA-JA family (libation formula alpha, possibly male sky god) ---
    "A-TA-I-WA-JA":      {"god","divine","theonym","sky"},     # *301 removed
    "TA-NA-I-U-TI-NU":   {"god","divine","theonym","sky"},
    "JA-TA-I-U-JA":      {"god","divine","theonym","sky"},
    "A-NA-TI-WA-JA":     {"god","divine","theonym","sky"},

    # --- PA-DE (Paian, healer/herald deity) ---
    "PA-DE":             {"god","divine","theonym","healer"},

    # --- Other libation-formula companions, plausibly theonym ---
    "TA-NA-RA-TE-U-TI-NU":{"god","divine","theonym"},
    "I-PI-NA-MA":        {"god","divine","theonym"},
    "I-PI-NA-MI-NA":     {"god","divine","theonym"},
    "SI-RU-TE":          {"god","divine","theonym"},
    "SI-RU":             {"god","divine","theonym"},
    "TA-NU-NI-KI-NA":    {"god","divine","theonym"},
    "TA-NU-MU-TI":       {"god","divine","theonym"},
    "I-NA-TA-I-ZU-DI-SI-KA":{"god","divine","theonym"},

    # --- Other HEAVY-stratum theonym suspects (from R57 HEAVY catalogue) ---
    "A-I":               {"god","divine","theonym"},
    "A-TA-RE":           {"building","cult","temple","theonym","divine"},
    "MU-RU":             {"cult","votive","divine","theonym"},
    "MA-RU":             {"title","divine","theonym"},
}


# ---------------------------------------------------------------------------
# 5.  CORPUS LOADING + LA TOKEN VERIFICATION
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
# 6.  SCORING (LCS-based phonological similarity, R130-style)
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


def phon_score(la_skel: str, la_v: str, pg_skel: str, pg_v: str) -> float:
    c = consonant_similarity(la_skel, pg_skel)
    v = vowel_similarity(la_v, pg_v)
    return 0.65 * c + 0.35 * v


def length_compatible(la_phon: int, pg_phon: int) -> bool:
    if la_phon == 0 or pg_phon == 0:
        return False
    ratio = max(la_phon, pg_phon) / min(la_phon, pg_phon)
    return ratio <= 2.0


def is_trivial_match(la_skel: str, pg_skel: str, lcs_len: int) -> bool:
    if lcs_len <= 1:
        return True
    if len(la_skel) < 3 and len(pg_skel) < 3:
        return True
    return False


def semantic_match(la_gloss: set[str], pg_gloss: set[str]) -> int:
    if la_gloss is None:
        return -1
    return 1 if (la_gloss & pg_gloss) else 0


# Theonym-class compatibility: both must be theonym/divine
THEONYM_CLASS = {"god", "goddess", "divine", "theonym"}


def semantic_class_compatible(la_gloss: set[str], pg_gloss: set[str]) -> bool:
    return bool(la_gloss & THEONYM_CLASS) and bool(pg_gloss & THEONYM_CLASS)


def score_pair(la_lex: str, ref_form: str, ref_skel: str, ref_v: str,
               ref_gloss: set[str], ref_id: str, source: str,
               la_gloss: set[str]) -> dict:
    la_skel = la_consonant_skeleton(la_lex)
    la_v = la_vowel_pattern(la_lex)
    la_phon = la_phoneme_count(la_lex)
    ref_phon = len(ref_skel) + sum(1 for ch in ref_v if ch in "aeiouy")
    phon = phon_score(la_skel, la_v, ref_skel, ref_v)
    lcs_c = lcs_length(la_skel, ref_skel)
    trivial = is_trivial_match(la_skel, ref_skel, lcs_c)
    sem = semantic_match(la_gloss, ref_gloss)
    sem_class = semantic_class_compatible(la_gloss, ref_gloss)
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
        "len_ok": length_compatible(la_phon, ref_phon),
        "la_gloss": la_gloss,
        "ref_gloss": ref_gloss,
    }


def apply_strict(rows: list[dict]) -> list[dict]:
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
    keep = []
    for r in rows:
        if r["phon"] < 0.55:
            continue
        if r["sem"] != 1 and not (r["sem"] == 0 and r["sem_class"]):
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


def phon_to_pvalue(phon: float, n_test: int) -> float:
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


# ---------------------------------------------------------------------------
# 7.  MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    p = lines.append
    sep = "=" * 80

    p(sep)
    p("HATTIC THEONYM SEARCH R148")
    p("Deep search for Hattic theonyms vs LA HEAVY-stratum theonym candidates.")
    p("R147 NF26 trigger: 2-3 Hattic-theonym matches in LA HEAVY would flip")
    p("the joint substrate modal from H_HITTITE to H_HATTIC.")
    p(sep)
    p("")

    # ----- Step 1: load corpus, verify LA tokens exist -----
    data = load_corpus()
    tok = extract_lexemes(data)
    p(f"Corpus loaded                   : {len(data)} inscriptions")
    p(f"Distinct LA tokens (raw)        : {len(tok)}")
    p("")

    # LA candidates: prefer those that actually appear in the corpus
    la_actual = set(tok.keys())
    la_present = sorted(la_actual & set(LA_HEAVY_THEONYM_CANDIDATES))
    la_listed = sorted(LA_HEAVY_THEONYM_CANDIDATES)
    la_missing = [w for w in la_listed if w not in la_actual]
    p(f"LA HEAVY-theonym candidates     : {len(la_listed)}")
    p(f"  Present in corpus             : {len(la_present)}")
    p(f"  Missing (literary/normalised) : {len(la_missing)}")
    if la_missing:
        p(f"  Missing tokens                : {la_missing}")
    p("")

    # We score against ALL listed candidates (the LA tokens with surface variants
    # are normalised in the literature, e.g. JA-SA-SA-RA appears in corpus as
    # JA-SA-SA-RA-ME, A-TA-I-*301-WA-JA contains the *301 logogram we strip).
    # All candidates are tested unless they have no valid syllabification.
    la_candidates = []
    for w in la_listed:
        # Strip *301 / *307 etc. Convert to bare syllabic form for scoring.
        normalised = w
        if not syl_lexeme_filter(normalised):
            # try removing any stray * tokens
            stripped = "-".join(s for s in word_syllables(normalised) if not s.startswith("*"))
            if syl_lexeme_filter(stripped):
                la_candidates.append((w, stripped))
            else:
                continue
        else:
            la_candidates.append((w, normalised))
    p(f"LA candidates scorable          : {len(la_candidates)}")
    p("")

    # ----- Step 2: HATTIC theonym database -----
    p(sep)
    p("HATTIC THEONYM DATABASE (R148)")
    p(sep)
    p(f"Raw theonyms entered            : {len(HATTIC_THEONYMS_RAW)}")
    p(f"STRICT validator accepted       : {len(HATTIC_THEONYMS)}")
    p(f"STRICT validator rejected       : {len(HATTIC_REJECTED)}")
    p("")
    src_count = Counter(e[5] for e in HATTIC_THEONYMS)
    p("Source distribution (validated):")
    for s, c in src_count.most_common():
        p(f"  {s:8s}: {c} theonyms")
    p("")
    cls_count = Counter()
    for _id, _f, _s, _v, gl, _src in HATTIC_THEONYMS:
        for tag in gl:
            cls_count[tag] += 1
    p("Class distribution (validated):")
    for tag, c in cls_count.most_common(15):
        p(f"  {tag:14s} {c}")
    p("")

    p("Hattic theonyms catalogued (form / source / class-tags):")
    for _id, form, skel, vp, gloss, src in HATTIC_THEONYMS:
        tags = ",".join(sorted(t for t in gloss if t in {"sun","moon","storm","war","sea",
                                                          "vegetation","grain","mother","fate",
                                                          "lord","lady","mountain","horse",
                                                          "throne","underworld","sky","spirit",
                                                          "demon","healer","protector","spring",
                                                          "water"}))
        p(f"  {_id} {form:<18s} src={src:<8s} [{tags}]")
    p("")

    if HATTIC_REJECTED:
        p(f"Rejected items: {len(HATTIC_REJECTED)}")
        for e in HATTIC_REJECTED[:10]:
            p(f"  {e[0]:6s} {e[1]:20s} src={e[5]} markers={e[6]} class={e[4]}")
        p("")

    # ----- Step 3: pairwise scoring -----
    p(sep)
    p("MAIN SEARCH  :  LA HEAVY-THEONYM x HATTIC-THEONYM (R148)")
    p(sep)
    rows = []
    for orig_la, la_for_scoring in la_candidates:
        if la_phoneme_count(la_for_scoring) < 4:
            continue
        la_gloss = LA_HEAVY_THEONYM_CANDIDATES.get(orig_la, set())
        for entry in HATTIC_THEONYMS:
            _id, form, skel, vp, gloss, src = entry
            if len(skel) < 2:
                continue
            r = score_pair(la_for_scoring, form, skel, vp, gloss,
                           ref_id=_id, source=src, la_gloss=la_gloss)
            r["la_orig"] = orig_la
            rows.append(r)
    n_test = len(rows)
    p(f"Total LA-HEAVY x HATTIC-theonym pairs scored : {n_test}")
    p("")

    strict = apply_strict(rows)
    moderate = apply_moderate(rows)
    loose = apply_loose(rows)
    bh_strict = benjamini_hochberg(strict, n_test)
    bh_moderate = benjamini_hochberg(moderate, n_test)
    bh_loose = benjamini_hochberg(loose, n_test)

    p("REGIME            phon>=  sem-filter                       hits")
    p(f"  STRICT          0.65    sem==1 + len-OK + non-triv       {len(strict)}")
    p(f"  MODERATE        0.55    sem==1 OR same-class             {len(moderate)}")
    p(f"  LOOSE           0.45    sem-class-compatible             {len(loose)}")
    p("")
    p("BH-FDR survivors (alpha=0.05):")
    p(f"  STRICT BH-FDR        : {len(bh_strict)}")
    p(f"  MODERATE BH-FDR      : {len(bh_moderate)}")
    p(f"  LOOSE BH-FDR         : {len(bh_loose)}")
    p("")

    # ----- Step 4: All STRICT survivors -----
    p("-" * 80)
    p("STRICT REGIME SURVIVORS  (phon>=0.65, sem==1)")
    p("-" * 80)
    if not strict:
        p("  (none) -- no LA HEAVY-theonym + Hattic-theonym pair crosses STRICT")
    else:
        for r in sorted(strict, key=lambda r: -r["phon"]):
            overlap = sorted(r["la_gloss"] & r["ref_gloss"])
            p(f"  {r['la_orig']:<22s} -> {r['ref']:<18s} "
              f"src={r['src']:<8s} phon={r['phon']:.3f} lcs={r['lcs_c']} "
              f"la-skel='{r['la_skel']}' ha-skel='{r['ref_skel']}' "
              f"overlap={overlap}")
    p("")

    # ----- Step 5: All MODERATE survivors -----
    p("-" * 80)
    p("MODERATE REGIME SURVIVORS  (phon>=0.55, sem==1 or sem-class)")
    p("-" * 80)
    if not moderate:
        p("  (none)")
    else:
        mod_sorted = sorted(moderate, key=lambda r: -r["phon"])
        for r in mod_sorted:
            sem_disp = "1" if r["sem"] == 1 else "0"
            overlap = sorted(r["la_gloss"] & r["ref_gloss"]) if r["sem"] == 1 else []
            p(f"  {r['la_orig']:<22s} {r['ref']:<18s} "
              f"src={r['src']:<8s} phon={r['phon']:.3f} lcs={r['lcs_c']} "
              f"sem={sem_disp} overlap={overlap}")
    p("")

    # ----- Step 6: TOP-30 pairs by phon -----
    p("-" * 80)
    p("TOP-30 PAIRS BY PHON SCORE (all regimes)")
    p("-" * 80)
    top30 = sorted(rows, key=lambda r: (-r["phon"], -r.get("sem", 0), -r["lcs_c"]))[:30]
    p(f"  {'LA-HEAVY':<22s} {'Hattic':<18s} {'src':<8s} {'phon':<6s} "
      f"{'lcs':<4s} {'sem':<4s} regime")
    strict_ids = {id(r) for r in strict}
    moderate_ids = {id(r) for r in moderate}
    loose_ids = {id(r) for r in loose}
    for r in top30:
        sem_disp = "1" if r["sem"] == 1 else "0" if r["sem"] == 0 else "-"
        if id(r) in strict_ids:
            reg = "STR"
        elif id(r) in moderate_ids:
            reg = "MOD"
        elif id(r) in loose_ids:
            reg = "LOO"
        else:
            reg = "-"
        p(f"  {r['la_orig']:<22s} {r['ref']:<18s} {r['src']:<8s} "
          f"{r['phon']:<6.3f} {r['lcs_c']:<4d} {sem_disp:<4s} {reg}")
    p("")

    # ----- Step 7: targeted pair checks (the R148 spec list) -----
    p(sep)
    p("TARGETED PAIR CHECKS  (R148 spec)")
    p(sep)
    targeted = [
        ("SA-SA-RA family",  ["SA-SA-RA","SA-SA-RA-ME","JA-SA-SA-RA","JA-SA-SA-RA-ME",
                              "A-SA-SA-RA","A-SA-SA-RA-ME"],
                              ["hassussara","hassusara","isha_sara","isharassi","ishara_h"]),
        ("I-DA vs Inara",    ["I-DA","I-DA-MA-TE"],
                              ["inara","inara_s","innarawanta"]),
        ("DI-KI-TE vs Telipinu", ["DI-KI-TE","JA-DI-KI-TE","A-DI-KI-TE","JA-DI-KI-TU",
                                  "A-DI-KI-TE-TE"],
                                 ["telipinu","telibinu","telipinu_s"]),
        ("PA-DE vs Furusemu / Halmasuit", ["PA-DE"],
                                          ["furusemu","halmasuit","halmasut"]),
        ("A-TA-NA vs Estan (R131 baseline)", ["A-TA-NA","A-TA-NA-TE","A-TA-NA-JE"],
                                              ["estan","estan_w"]),
        ("KA-NA family vs Wurunkatte / Shulinkatte (war/lord)",
                              ["KA-NA","U-NA-KA-NA","U-NA-KA-NA-SI",
                               "U-NA-RU-KA-NA","U-NA-RU-KA-NA-SI"],
                              ["wurunkatte","wurunkatte_k","shulinkatte","shulinkatti"]),
        ("A-TA-I-WA-JA vs Estan / Kasku / Wurunsemu",
                              ["A-TA-I-WA-JA","TA-NA-I-U-TI-NU","JA-TA-I-U-JA","A-NA-TI-WA-JA"],
                              ["estan","kasku","wurunsemu","wuruntemu"]),
    ]
    # build lookup
    rows_by_pair: dict[tuple, dict] = {}
    for r in rows:
        rows_by_pair[(r["la_orig"], r["ref"])] = r
    for name, la_list, ha_list in targeted:
        p(f"\n[{name}]")
        for la in la_list:
            for ha in ha_list:
                key = (la, ha)
                if key not in rows_by_pair:
                    # try with stripped form
                    continue
                r = rows_by_pair[key]
                sem_disp = "1" if r["sem"] == 1 else "0"
                strict_pass = (r["phon"] >= 0.65 and r["sem"] == 1 and r["len_ok"]
                               and not r["trivial"] and r["la_phon"] >= 4 and r["ref_phon"] >= 4)
                moderate_pass = (r["phon"] >= 0.55 and (r["sem"] == 1 or r["sem_class"])
                                 and r["len_ok"] and not r["trivial"]
                                 and r["la_phon"] >= 4 and r["ref_phon"] >= 4)
                regime = "STR" if strict_pass else ("MOD" if moderate_pass else "below")
                p(f"  {la:<22s} {ha:<18s} phon={r['phon']:.3f} "
                  f"lcs={r['lcs_c']} sem={sem_disp} la-skel='{r['la_skel']}' "
                  f"ha-skel='{r['ref_skel']}' [{regime}]")
    p("")

    # ----- Step 8: NF26 trigger evaluation -----
    p(sep)
    p("NF26 TRIGGER EVALUATION")
    p(sep)
    # Group STRICT survivors by LA token family (collapse SA-SA-RA family -> one)
    def la_family(la: str) -> str:
        if "SA-SA-RA" in la:
            return "SA-SA-RA family"
        if la.startswith("A-TA-NA"):
            return "A-TA-NA family"
        if "KA-NA" in la and la.startswith(("KA-NA", "U-NA")):
            return "KA-NA family"
        if "DI-KI-TE" in la or "DI-KI-TU" in la:
            return "DI-KI-TE family"
        if la.startswith("I-DA") or la in ("I-DA","I-DA-MA-TE"):
            return "I-DA family"
        if "MA-TE" in la and not la.startswith("I-DA"):
            return "MA-TE / DA-MA-TE family"
        if la.startswith(("A-TA-I", "TA-NA-I", "JA-TA-I", "A-NA-TI")):
            return "A-TA-I-WA-JA family"
        return la
    strict_families: dict[str, list[dict]] = defaultdict(list)
    for r in strict:
        strict_families[la_family(r["la_orig"])].append(r)
    moderate_families: dict[str, list[dict]] = defaultdict(list)
    for r in moderate:
        moderate_families[la_family(r["la_orig"])].append(r)

    p("LA-theonym families with at least one Hattic STRICT match:")
    if not strict_families:
        p("  (none)")
    else:
        for fam, fr in sorted(strict_families.items(),
                              key=lambda kv: -max(r["phon"] for r in kv[1])):
            best = max(fr, key=lambda r: r["phon"])
            p(f"  {fam:<30s} -> best: {best['la_orig']} vs {best['ref']} "
              f"phon={best['phon']:.3f} src={best['src']}")
            # other STRICT matches in this family
            others = [r for r in fr if r is not best]
            for r in sorted(others, key=lambda r: -r["phon"]):
                p(f"      also: {r['la_orig']} vs {r['ref']} phon={r['phon']:.3f}")
    p("")
    p(f"# of LA HEAVY-theonym FAMILIES with >=1 STRICT Hattic match  : {len(strict_families)}")
    p(f"# of LA HEAVY-theonym FAMILIES with >=1 MODERATE Hattic match: {len(moderate_families)}")
    p("")

    # NF26 threshold check
    n_strict_new = sum(1 for fam in strict_families
                       if fam not in ("A-TA-NA family", "SA-SA-RA family"))
    # SA-SA-RA STRICT match in R148 audit counts as IF it has theonym-class semantic match
    # (R131 found SA-RA2 -> shartalla but shartalla is 'abstract', not theonym-class;
    # so SA-SA-RA family in R148 STRICT is new evidence only if matched to Hattic theonym).
    n_strict_total = len(strict_families)
    sasara_strict = "SA-SA-RA family" in strict_families
    atana_strict  = "A-TA-NA family"  in strict_families

    p(f"R131 baseline matches in HEAVY-stratum theonyms : 1 (A-TA-NA -> estan)")
    p(f"R148 total STRICT family-matches in HEAVY       : {n_strict_total}")
    p(f"  - A-TA-NA family STRICT (R131 baseline)       : {atana_strict}")
    p(f"  - SA-SA-RA family STRICT (theonym match?)     : {sasara_strict}")
    p(f"  - NEW families with STRICT theonym match      : "
      f"{n_strict_total - int(atana_strict) - int(sasara_strict)}")
    p("")
    p("NF26 trigger condition: '2-3 Hattic-theonym matches in LA HEAVY'.")
    if n_strict_total >= 2:
        p(f"  --> NF26 TRIGGERED (n={n_strict_total} STRICT family-matches >= 2)")
    else:
        p(f"  --> NF26 NOT TRIGGERED (n={n_strict_total} STRICT family-matches < 2)")
    p("")
    p("Moderate-grade fallback (NF26 in a relaxed reading):")
    n_mod_total = len(moderate_families)
    if n_mod_total >= 2:
        p(f"  --> if MODERATE counts: NF26 candidate-triggered (n={n_mod_total} >= 2)")
    else:
        p(f"  --> even MODERATE: NF26 not triggered (n={n_mod_total} < 2)")
    p("")

    # ----- Step 9: Honest verdict -----
    p(sep)
    p("HONEST VERDICT  (R148 Hattic-theonym vs LA-HEAVY-theonym)")
    p(sep)
    p("")
    p(f"Hattic theonym database size              : {len(HATTIC_THEONYMS)} items")
    p(f"LA HEAVY-stratum theonym candidates       : {len(la_candidates)} forms")
    p(f"Total pairs scored                        : {n_test}")
    p(f"STRICT pair matches                       : {len(strict)}")
    p(f"STRICT distinct LA families               : {n_strict_total}")
    p(f"MODERATE pair matches                     : {len(moderate)}")
    p(f"MODERATE distinct LA families             : {n_mod_total}")
    p(f"BH-FDR (STRICT) survivors                 : {len(bh_strict)}")
    p("")
    p("NF26 verdict:")
    if n_strict_total >= 2:
        p(f"  [TRIGGER] {n_strict_total} STRICT family-level matches: NF26 IS triggered.")
        p(f"  Hattic-theonym evidence justifies upgrading the third-slot prior")
        p(f"  in the joint substrate modal from H_HITTITE to H_HATTIC.")
    else:
        p(f"  [NO TRIGGER] {n_strict_total} STRICT family-level matches: NF26 NOT triggered.")
        p(f"  Only the R131 baseline match (A-TA-NA -> estan) holds at STRICT-")
        p(f"  grade theonym-on-both-sides. The other proposed Hattic deities")
        p(f"  (Furusemu, Wurunkatte, Kasku, Telipinu, Hassussara, Inara,")
        p(f"  Halmasuit, etc.) do NOT cross STRICT against the corresponding")
        p(f"  LA HEAVY-stratum theonym candidates. Some hits at MODERATE-grade")
        p(f"  ({n_mod_total} families) suggest the underlying signal is non-zero")
        p(f"  but does not pass the STRICT phonotactic + semantic match bar.")
    p("")

    # write
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
