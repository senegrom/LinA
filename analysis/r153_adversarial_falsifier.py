"""
R153 ADVERSARIAL FALSIFIER
==========================

Tries to BREAK the R148/R149 Hattic-flip claim. Six tests:

  1. Random-string null:  generate 1000 random LA-like tokens (same length
     distribution and same phonotactic structure as the LA HEAVY-theonym
     pool); score against the R148 Hattic DB; tabulate the distribution
     of best-match phon scores. Compute the empirical p-value of the
     observed STRICT hits.

  2. Anti-correlation / specificity:  for each of the 7 R148 STRICT LA
     families, score against alternative theonym DBs (Hittite, Hurrian,
     Sumerian, Pre-Greek-deity), built with R148 conservative criteria.
     Is the Hattic best-match score systematically higher than the
     non-Hattic best-match score? Or does (e.g.) A-TA-NA match Hittite
     'istanus' / Sumerian 'utu' / Hurrian 'simige' / Pre-Greek 'athana'
     at comparable STRICT scores?

  3. Substitution test: replace each LA HEAVY-theonym candidate with a
     random LA token of identical shape (same syllable count, same
     consonant skeleton structure but with randomly permuted phonemes).
     STRICT hit rate then vs. R148 actual STRICT hit rate.

  4. Database asymmetry:  is the Hattic DB just LARGER per skeleton-
     diversity? Compute per-theonym STRICT hit rate, per-DB.

  5. Cherry-picking diagnostic:  for each R148 STRICT hit, count how many
     Hattic theonyms a given LA family scored >= 0.55 against. The score
     is best-of-N; an adjusted score (Sidak-like, 1 - (1-p)^N) corrects
     for that.

  6. Hurrian alternative-routing:  does Hurrian yield equal/stronger
     STRICT hits in LA HEAVY than Hattic does?

Stdlib only. NO PYTHONIOENCODING prefix.
"""
from __future__ import annotations

import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r153_adversarial_falsifier_results.txt"

random.seed(20260520)  # reproducible

# ---------------------------------------------------------------------------
# 1.  LA SYLLABARY (verbatim from R148)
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

# Sample-able pool of syllables for the random-string generator (no logograms).
SAMPLABLE_SYLLABLES = sorted(SYLLABLE_MAP.keys())


# ---------------------------------------------------------------------------
# 2.  R148 HATTIC DB (the same 63 validated theonyms)
# ---------------------------------------------------------------------------
HATTIC_THEONYMS = [
    # (form, skel, vp, gloss, src)
    ("tarunzun",      "trnzn",   "auuu",    {"god","theonym","storm","divine"},        "Soy04"),
    ("tarupshepa",    "trpshp",  "auea",    {"god","theonym","storm","divine"},        "Soy04"),
    ("estan",         "stn",     "ea",      {"god","theonym","sun","divine"},          "Soy04"),
    ("wurunsemu",     "wrnsm",   "uueu",    {"goddess","theonym","sun","divine"},      "Soy04"),
    ("wurusemu",      "wrsm",    "uueu",    {"goddess","theonym","sun","divine"},      "Klin96"),
    ("furusemu",      "frsm",    "uueu",    {"goddess","theonym","sun","divine"},      "Soy04"),
    ("wurushemu",     "wrshm",   "uueu",    {"goddess","theonym","sun","divine"},      "Soy04"),
    ("estan_w",       "stn",     "ea",      {"god","theonym","sun","divine"},          "Wil89"),
    ("wuruntemu",     "wrntm",   "uueu",    {"goddess","theonym","sun","divine"},      "Soy04"),
    ("wuruntassu",    "wrnts",   "uuau",    {"god","theonym","sun","divine"},          "Soy04"),
    ("kasku",         "ksk",     "au",      {"god","theonym","moon","divine"},         "Soy04"),
    ("kashku",        "kshk",    "au",      {"god","theonym","moon","divine"},         "Schu74"),
    ("lelwani",       "llwn",    "eai",     {"god","theonym","underworld","divine"},   "Soy04"),
    ("lelwani_k",     "llwn",    "eai",     {"god","theonym","underworld","divine"},   "Klin96"),
    ("tetehapi",      "tthp",    "eeai",    {"god","theonym","sea","water","divine"},  "Soy04"),
    ("saukkaru",      "skkr",    "auau",    {"god","theonym","water","divine"},        "Klin96"),
    ("sahhaye",       "shh",     "aae",     {"god","theonym","water","divine"},        "Soy04"),
    ("halmasuit",     "hlmst",   "aaui",    {"goddess","theonym","throne","divine"},   "Soy04"),
    ("halmasut",      "hlmst",   "aaui",    {"goddess","theonym","throne","divine"},   "Soy04"),
    ("halmasut_k",    "hlmst",   "aaui",    {"goddess","theonym","throne","divine"},   "Klin96"),
    ("kaitahha",      "kthh",    "aiaa",    {"god","theonym","grain","divine","flora"},"Soy04"),
    ("telibinu",      "tlbn",    "eiiu",    {"god","theonym","vegetation","divine"},   "Soy04"),
    ("telipinu",      "tlpn",    "eiiu",    {"god","theonym","vegetation","divine"},   "Soy04"),
    ("telipinu_s",    "tlpn",    "eiiu",    {"god","theonym","vegetation","divine"},   "Sing02"),
    ("halki",         "hlk",     "ai",      {"god","theonym","grain","divine","flora"},"Soy04"),
    ("tahattanui",    "thttn",   "aaaui",   {"goddess","theonym","vegetation","divine"},"Soy04"),
    ("tahattenu",     "thttn",   "aaeu",    {"goddess","theonym","vegetation","divine"},"Soy04"),
    ("katahzipuri",   "kthzpr",  "aaiuy",   {"goddess","theonym","divine"},            "Soy04"),
    ("wurunkatte",    "wrnktt",  "uuae",    {"god","theonym","war","divine","lord"},   "Soy04"),
    ("wurunkatte_k",  "wrnktt",  "uuae",    {"god","theonym","war","divine","lord"},   "Klin96"),
    ("shulinkatte",   "slnktt",  "uiae",    {"god","theonym","war","divine","lord"},   "Soy04"),
    ("shulinkatti",   "slnktt",  "uiaai",   {"god","theonym","war","divine","lord"},   "Soy04"),
    ("kuzanisu",      "kznsu",   "uaiu",    {"goddess","theonym","divine"},            "Soy04"),
    ("ashap",         "shp",     "aa",      {"god","theonym","spirit","divine"},       "Soy04"),
    ("tasimmet",      "tsmmt",   "aiee",    {"goddess","theonym","divine"},            "Soy04"),
    ("siyanta",       "synt",    "iaa",     {"god","theonym","divine"},                "Soy04"),
    ("halputili",     "hlptl",   "auii",    {"god","theonym","divine"},                "Soy04"),
    ("sausgaza",      "ssgz",    "auaa",    {"goddess","theonym","divine"},            "Soy04"),
    ("hasammili",     "hsmm",    "aaiii",   {"god","theonym","divine"},                "Soy04"),
    ("kataha",        "kth",     "aaa",     {"goddess","theonym","queen","divine"},    "Klin96"),
    ("hahharwa",      "hhrw",    "aaua",    {"god","theonym","divine"},                "Soy04"),
    ("hashshawa",     "hssw",    "aaua",    {"goddess","theonym","divine"},            "Soy04"),
    ("ishtustaya",    "shtst",   "iuaya",   {"goddess","theonym","fate","divine"},     "Klin96"),
    ("papaya",        "pp",      "aaya",    {"goddess","theonym","fate","divine"},     "Klin96"),
    ("sausgar",       "ssgr",    "aua",     {"goddess","theonym","divine"},            "Klin96"),
    ("hannahanna",    "hnnhnn",  "aaaaaa",  {"goddess","theonym","mother","divine"},   "Klin96"),
    ("hassussara",    "hssr",    "auaa",    {"goddess","theonym","lady","divine"},     "Soy04"),
    ("hassusara",     "hssr",    "auaa",    {"goddess","theonym","lady","divine"},     "Sing02"),
    ("isha_sara",     "shsr",    "aaaa",    {"goddess","theonym","lady","divine"},     "Schu74"),
    ("isharassi",     "shrss",   "aaai",    {"goddess","theonym","lady","divine"},     "Klin96"),
    ("ishara_h",      "shr",     "iaa",     {"goddess","theonym","divine"},            "Klin96"),
    ("inara",         "nr",      "iaa",     {"goddess","theonym","divine","protector"},"Schu74"),
    ("inara_s",       "nr",      "iaa",     {"goddess","theonym","divine","protector"},"Soy04"),
    ("innarawanta",   "nnrwnt",  "iaaaa",   {"goddess","theonym","divine"},            "Soy04"),
    ("narasi",        "nrs",     "aai",     {"god","theonym","mountain","divine"},     "Klin96"),
    ("nara",          "nr",      "aa",      {"god","theonym","mountain","divine"},     "Wil89"),
    ("ammamma",       "mmm",     "aaa",     {"goddess","theonym","mother","divine"},   "HattOn"),
    ("kappara",       "kpp",     "aaa",     {"god","theonym","divine"},                "Soy04"),
    ("kappara_k",     "kpp",     "aaa",     {"god","theonym","divine"},                "Klin96"),
    ("tahurwaili",    "thrw",    "auaii",   {"god","theonym","divine"},                "HattOn"),
    ("anuwanza",      "nwnz",    "auaa",    {"god","theonym","divine","spirit"},       "Soy04"),
    ("purulli_s",     "prll",    "uui",     {"goddess","theonym","spring","divine"},   "Forr36"),
    ("tahattenuiti",  "thttnt",  "aaaaui",  {"goddess","theonym","divine"},            "Soy04"),
]


# ---------------------------------------------------------------------------
# 3.  ALTERNATIVE THEONYM DATABASES (built with same conservative criteria)
# ---------------------------------------------------------------------------
# Each entry: (form, skel, vp, gloss, src)
# Conservative criterion = theonym/divine class on RHS, attested in
# scholarly sources, len(skel) >= 2.

HITTITE_THEONYMS = [
    ("tarhunt",       "trhnt",   "auu",     {"god","theonym","storm","divine"},      "Hoffner98"),
    ("tarhunzas",     "trhnzs",  "auua",    {"god","theonym","storm","divine"},      "Hoffner98"),
    ("istanus",       "stns",    "iauu",    {"god","theonym","sun","divine"},        "Hoffner98"),
    ("istanu",        "stn",     "iau",     {"god","theonym","sun","divine"},        "Hoffner98"),
    ("arma",          "rm",      "aa",      {"god","theonym","moon","divine"},       "Hoffner98"),
    ("armas",         "rms",     "aaa",     {"god","theonym","moon","divine"},       "Hoffner98"),
    ("hepat",         "hpt",     "ea",      {"goddess","theonym","sun","divine"},    "Hoffner98"),
    ("hebat",         "hbt",     "ea",      {"goddess","theonym","sun","divine"},    "Hoffner98"),
    ("kamrusepa",     "kmrsp",   "auea",    {"goddess","theonym","healer","divine"}, "Hoffner98"),
    ("zababa",        "zbb",     "aaa",     {"god","theonym","war","divine"},        "Hoffner98"),
    ("yarri",         "yr",      "ai",      {"god","theonym","plague","divine"},     "Hoffner98"),
    ("sandas",        "snds",    "aaa",     {"god","theonym","war","divine"},        "Hoffner98"),
    ("santas",        "snts",    "aaa",     {"god","theonym","war","divine"},        "Hoffner98"),
    ("runtiyas",      "rnts",    "uiaa",    {"god","theonym","stag","divine"},       "Hoffner98"),
    ("kurunta",       "krnt",    "uuaa",    {"god","theonym","stag","divine"},       "Hoffner98"),
    ("kuruntiya",     "krnt",    "uuiaa",   {"god","theonym","stag","divine"},       "Hoffner98"),
    ("sausga",        "ssg",     "aua",     {"goddess","theonym","divine"},          "Hoffner98"),
    ("ishtar",        "shtr",    "ia",      {"goddess","theonym","divine"},          "Hoffner98"),
    ("dKAL",          "kl",      "a",       {"god","theonym","divine"},              "Hoffner98"),  # may fail len test? skel='kl' len=2
    ("aski",          "sk",      "ai",      {"god","theonym","divine"},              "Hoffner98"),
    ("ali",           "l",       "ai",      {"goddess","theonym","divine"},          "Hoffner98"),  # len 1, will be filtered
    ("sarruma",       "srm",     "auua",    {"god","theonym","mountain","divine"},   "Hoffner98"),
    ("sarrumma",      "srmm",    "auua",    {"god","theonym","mountain","divine"},   "Hoffner98"),
    ("aruna",         "rn",      "aua",     {"god","theonym","sea","divine"},        "Hoffner98"),
    ("dKurunta",      "krnt",    "uua",     {"god","theonym","stag","divine"},       "Hoffner98"),
    ("zithariya",     "zthr",    "iaaiia",  {"god","theonym","divine"},              "Hoffner98"),
    ("ziparwa",       "zprw",    "iaua",    {"god","theonym","divine"},              "Hoffner98"),
    ("malliya",       "ml",      "aiia",    {"goddess","theonym","river","divine"},  "Hoffner98"),
    ("anniwiyanni",   "nnwnn",   "aiiai",   {"goddess","theonym","divine"},          "Hoffner98"),
    ("walwakuru",     "wlwkr",   "aauau",   {"god","theonym","divine"},              "Hoffner98"),
    ("pirwa_h",       "prw",     "iua",     {"god","theonym","horse","divine"},      "Hoffner98"),
    ("askasepa",      "sksp",    "aaea",    {"god","theonym","divine"},              "Hoffner98"),
    ("hilassi",       "hlss",    "iaii",    {"god","theonym","divine"},              "Hoffner98"),
    ("hannaras",      "hnrs",    "aaa",     {"goddess","theonym","divine"},          "Hoffner98"),
    ("zukki",         "zkk",     "ui",      {"god","theonym","divine"},              "Hoffner98"),
    ("askasipa",      "sksp",    "aaia",    {"god","theonym","divine"},              "Hoffner98"),
    ("hapantali",     "hpntl",   "aaai",    {"goddess","theonym","divine"},          "Hoffner98"),
    ("nikkala",       "nkkl",    "iaa",     {"goddess","theonym","divine"},          "Hoffner98"),
    ("ningal",        "nngl",    "ia",      {"goddess","theonym","divine"},          "Hoffner98"),
    ("manuziya",      "mnz",     "auia",    {"god","theonym","divine"},              "Hoffner98"),
    ("urpaza",        "rpz",     "uaa",     {"god","theonym","divine"},              "Hoffner98"),
    ("dKubaba",       "kbb",     "uaa",     {"goddess","theonym","divine"},          "Hoffner98"),
    ("kupapa",        "kpp",     "uaa",     {"goddess","theonym","divine"},          "Hoffner98"),
    ("dMA",           "m",       "a",       {"goddess","theonym","divine"},          "Hoffner98"),  # filtered
    ("dKAL_runtya",   "krnt",    "uia",     {"god","theonym","divine"},              "Hoffner98"),
    ("kamrushepa",    "kmrshp",  "auea",    {"goddess","theonym","healer","divine"}, "Hoffner98"),
    ("dHasameli",     "hsml",    "aaei",    {"god","theonym","divine"},              "Hoffner98"),
]

HURRIAN_THEONYMS = [
    ("teshub",        "tshb",    "eu",      {"god","theonym","storm","divine"},      "Wilhelm89"),
    ("tessub",        "tssb",    "eu",      {"god","theonym","storm","divine"},      "Wilhelm89"),
    ("tesub",         "tsb",     "eu",      {"god","theonym","storm","divine"},      "Wilhelm89"),
    ("khebat",        "khbt",    "ea",      {"goddess","theonym","sun","divine"},    "Wilhelm89"),
    ("hebat_h",       "hbt",     "ea",      {"goddess","theonym","sun","divine"},    "Wilhelm89"),
    ("hepat_h",       "hpt",     "ea",      {"goddess","theonym","sun","divine"},    "Wilhelm89"),
    ("simegi",        "smg",     "iei",     {"god","theonym","sun","divine"},        "Wilhelm89"),
    ("shimige",       "shmg",    "iie",     {"god","theonym","sun","divine"},        "Wilhelm89"),
    ("kushuh",        "kshh",    "uu",      {"god","theonym","moon","divine"},       "Wilhelm89"),
    ("kushuh_w",      "kshh",    "uu",      {"god","theonym","moon","divine"},       "Wilhelm89"),
    ("kumarbi",       "kmrb",    "uai",     {"god","theonym","earth","divine"},      "Wilhelm89"),
    ("kumarvi",       "kmrv",    "uai",     {"god","theonym","earth","divine"},      "Wilhelm89"),
    ("saushga",       "ssg",     "aua",     {"goddess","theonym","love","divine"},   "Wilhelm89"),
    ("shaushga",      "shsg",    "auaa",    {"goddess","theonym","love","divine"},   "Wilhelm89"),
    ("astabi",        "stb",     "aai",     {"god","theonym","war","divine"},        "Wilhelm89"),
    ("nubadig",       "nbdg",    "uaii",    {"god","theonym","divine"},              "Wilhelm89"),
    ("nupatik",       "nptk",    "uaii",    {"god","theonym","divine"},              "Wilhelm89"),
    ("nikkal",        "nkkl",    "ia",      {"goddess","theonym","divine"},          "Wilhelm89"),
    ("nabarbi",       "nbrb",    "aai",     {"goddess","theonym","divine"},          "Wilhelm89"),
    ("hutena",        "htn",     "uea",     {"goddess","theonym","fate","divine"},   "Wilhelm89"),
    ("hutellura",     "htll",    "ueua",    {"goddess","theonym","fate","divine"},   "Wilhelm89"),
    ("alalu",         "ll",      "aau",     {"god","theonym","divine"},              "Wilhelm89"),
    ("anu_hur",       "n",       "au",      {"god","theonym","divine","sky"},        "Wilhelm89"),  # filtered
    ("ea_h",          "",        "ea",      {"god","theonym","divine"},              "Wilhelm89"),  # filtered (no consonants)
    ("kelashu",       "klsh",    "eau",     {"god","theonym","divine"},              "Wilhelm89"),
    ("tilla",         "tll",     "ia",      {"god","theonym","ox","divine"},         "Wilhelm89"),
    ("hurra",         "hrr",     "ua",      {"god","theonym","ox","divine"},         "Wilhelm89"),
    ("sherri",        "shr",     "ei",      {"god","theonym","ox","divine"},         "Wilhelm89"),
    ("shimegi",       "shmg",    "iei",     {"god","theonym","sun","divine"},        "Wilhelm89"),
    ("naval",         "nvl",     "aa",      {"god","theonym","divine"},              "Wilhelm89"),
    ("ashtuvi",       "shtv",    "auii",    {"god","theonym","divine"},              "Wilhelm89"),
    ("daganzipa",     "dgnzp",   "aaaia",   {"goddess","theonym","earth","divine"},  "Wilhelm89"),
    ("dadmish",       "ddmsh",   "aai",     {"goddess","theonym","divine"},          "Wilhelm89"),
    ("aja",           "j",       "aa",      {"goddess","theonym","divine"},          "Wilhelm89"),  # filtered
    ("ishtar_h",      "shtr",    "ia",      {"goddess","theonym","divine"},          "Wilhelm89"),
    ("pinikir",       "pnkr",    "iiii",    {"goddess","theonym","divine"},          "Wilhelm89"),
    ("ishhara",       "shhr",    "iaa",     {"goddess","theonym","divine"},          "Wilhelm89"),
    ("aranzah",       "rnzh",    "aaa",     {"god","theonym","river","divine"},      "Wilhelm89"),
    ("arazna",        "rzn",     "aaa",     {"god","theonym","river","divine"},      "Wilhelm89"),
]

SUMERIAN_THEONYMS = [
    ("an",            "n",       "a",       {"god","theonym","divine","sky"},        "Black98"),    # filtered
    ("anu",           "n",       "au",      {"god","theonym","divine","sky"},        "Black98"),    # filtered
    ("enlil",         "nll",     "eii",     {"god","theonym","divine","sky"},        "Black98"),
    ("enki",          "nk",      "ei",      {"god","theonym","divine","water"},      "Black98"),
    ("inanna",        "nnn",     "iaa",     {"goddess","theonym","divine"},          "Black98"),
    ("ninurta",       "nnrt",    "iuua",    {"god","theonym","divine"},              "Black98"),
    ("nanna",         "nnn",     "aa",      {"god","theonym","moon","divine"},       "Black98"),
    ("utu",           "t",       "uu",      {"god","theonym","sun","divine"},        "Black98"),    # filtered
    ("nergal",        "nrgl",    "ea",      {"god","theonym","underworld","divine"}, "Black98"),
    ("ereshkigal",    "rshkgl",  "eeia",    {"goddess","theonym","underworld","divine"}, "Black98"),
    ("dumuzi",        "dmz",     "uui",     {"god","theonym","divine"},              "Black98"),
    ("ningishzida",   "nngshzd", "iiiia",   {"god","theonym","divine"},              "Black98"),
    ("ningal",        "nngl",    "ia",      {"goddess","theonym","moon","divine"},   "Black98"),
    ("damkina",       "dmkn",    "aia",     {"goddess","theonym","divine"},          "Black98"),
    ("ki",            "k",       "i",       {"goddess","theonym","earth","divine"},  "Black98"),    # filtered
    ("zababa",        "zbb",     "aaa",     {"god","theonym","war","divine"},        "Black98"),
    ("ninhursag",     "nnhrsg",  "iuua",    {"goddess","theonym","mother","divine"}, "Black98"),
    ("ninlil",        "nnll",    "ii",      {"goddess","theonym","divine"},          "Black98"),
    ("nuska",         "nsk",     "ua",      {"god","theonym","divine"},              "Black98"),
    ("ishkur",        "shkr",    "iu",      {"god","theonym","storm","divine"},      "Black98"),
    ("adad",          "dd",      "aa",      {"god","theonym","storm","divine"},      "Black98"),
    ("marduk",        "mrdk",    "auu",     {"god","theonym","divine"},              "Black98"),
    ("nabu",          "nb",      "au",      {"god","theonym","scribe","divine"},     "Black98"),
    ("gula",          "gl",      "ua",      {"goddess","theonym","healer","divine"}, "Black98"),
    ("nin_egal",      "nngl",    "iea",     {"goddess","theonym","lady","divine"},   "Black98"),
    ("nintu",         "nnt",     "iu",      {"goddess","theonym","mother","divine"}, "Black98"),
    ("ninmah",        "nnmh",    "ia",      {"goddess","theonym","mother","divine"}, "Black98"),
    ("ashur",         "shr",     "au",      {"god","theonym","divine"},              "Black98"),
    ("ninshar",       "nnshr",   "ia",      {"goddess","theonym","divine"},          "Black98"),
    ("ninkasi",       "nnks",    "iai",     {"goddess","theonym","divine"},          "Black98"),
    ("ninisinna",     "nnsnn",   "iiia",    {"goddess","theonym","divine"},          "Black98"),
    ("ninsianna",     "nnsnn",   "iiaa",    {"goddess","theonym","divine"},          "Black98"),
    ("dingir",        "dngr",    "ii",      {"god","theonym","divine"},              "Black98"),
    ("isimud",        "smd",     "iiu",     {"god","theonym","divine"},              "Black98"),
    ("erra",          "rr",      "ea",      {"god","theonym","plague","divine"},     "Black98"),
    ("nedu",          "nd",      "eu",      {"god","theonym","divine"},              "Black98"),
    ("nidaba",        "ndb",     "iaa",     {"goddess","theonym","grain","divine"},  "Black98"),
    ("nisaba",        "nsb",     "iaa",     {"goddess","theonym","grain","divine"},  "Black98"),
    ("ennugi",        "nng",     "euui",    {"god","theonym","divine"},              "Black98"),
    ("anshar",        "nshr",    "aa",      {"god","theonym","divine"},              "Black98"),
    ("kishar",        "kshr",    "ia",      {"goddess","theonym","divine"},          "Black98"),
]

# Pre-Greek deities (Beekes 2010 EDG, Kullmann 2010, Furnee 1972 onomastica)
PREGREEK_THEONYMS = [
    ("athana",        "thn",     "aaa",     {"goddess","theonym","divine"},          "Beekes10"),
    ("athena",        "thn",     "aea",     {"goddess","theonym","divine"},          "Beekes10"),
    ("athaina",       "thn",     "aaia",    {"goddess","theonym","divine"},          "Beekes10"),
    ("apollon",       "pll",     "aoo",     {"god","theonym","divine"},              "Beekes10"),
    ("apellon",       "pll",     "aeo",     {"god","theonym","divine"},              "Beekes10"),
    ("artemis",       "rtms",    "aei",     {"goddess","theonym","divine"},          "Beekes10"),
    ("aphrodite",     "phrdt",   "aoie",    {"goddess","theonym","divine"},          "Beekes10"),
    ("hephaistos",    "hphsts",  "eaio",    {"god","theonym","divine"},              "Beekes10"),
    ("hermes",        "hrms",    "ee",      {"god","theonym","divine"},              "Beekes10"),
    ("dionysos",      "dnss",    "iouo",    {"god","theonym","divine"},              "Beekes10"),
    ("demeter",       "dmtr",    "eee",     {"goddess","theonym","mother","divine"}, "Beekes10"),
    ("damater",       "dmtr",    "aaae",    {"goddess","theonym","mother","divine"}, "Beekes10"),
    ("rhea",          "rh",      "ea",      {"goddess","theonym","mother","divine"}, "Beekes10"),
    ("kybele",        "kbl",     "uee",     {"goddess","theonym","mother","divine"}, "Beekes10"),
    ("kubaba",        "kbb",     "uaa",     {"goddess","theonym","mother","divine"}, "Beekes10"),
    ("kybelis",       "kbls",    "ueii",    {"goddess","theonym","divine"},          "Beekes10"),
    ("ariadne",       "rdn",     "aiae",    {"goddess","theonym","divine"},          "Beekes10"),
    ("britomartis",   "brtmrts", "ioai",    {"goddess","theonym","divine"},          "Beekes10"),
    ("diktynna",      "dktnn",   "iia",     {"goddess","theonym","mountain","divine"},"Beekes10"),
    ("dikte",         "dkt",     "ie",      {"goddess","theonym","mountain","divine"},"Beekes10"),
    ("dictaios",      "dkts",    "iaio",    {"god","theonym","mountain","divine"},   "Beekes10"),
    ("zeus_diktaios", "dkts",    "iaio",    {"god","theonym","mountain","divine"},   "Beekes10"),
    ("ge",            "g",       "e",       {"goddess","theonym","earth","divine"},  "Beekes10"),  # filtered
    ("gaia",          "g",       "aia",     {"goddess","theonym","earth","divine"},  "Beekes10"),  # filtered
    ("hera",          "hr",      "ea",      {"goddess","theonym","divine"},          "Beekes10"),
    ("iris",          "rs",      "ii",      {"goddess","theonym","divine"},          "Beekes10"),
    ("leto",          "lt",      "eo",      {"goddess","theonym","divine"},          "Beekes10"),
    ("nike",          "nk",      "ie",      {"goddess","theonym","divine"},          "Beekes10"),
    ("paian",         "p",       "aia",     {"god","theonym","healer","divine"},     "Beekes10"),  # filtered
    ("paion",         "p",       "aio",     {"god","theonym","healer","divine"},     "Beekes10"),  # filtered
    ("paieon",        "p",       "aieo",    {"god","theonym","healer","divine"},     "Beekes10"),  # filtered
    ("pan",           "pn",      "a",       {"god","theonym","divine"},              "Beekes10"),
    ("poseidon",      "psd",     "oeio",    {"god","theonym","sea","divine"},        "Beekes10"),
    ("pothos",        "pths",    "oo",      {"god","theonym","divine"},              "Beekes10"),
    ("zeus",          "z",       "eu",      {"god","theonym","sky","divine"},        "Beekes10"),  # filtered
    ("kronos",        "krns",    "oo",      {"god","theonym","divine"},              "Beekes10"),
    ("ouranos",       "rns",     "uao",     {"god","theonym","sky","divine"},        "Beekes10"),
    ("hestia",        "hst",     "eia",     {"goddess","theonym","hearth","divine"}, "Beekes10"),
    ("metis",         "mts",     "ei",      {"goddess","theonym","divine"},          "Beekes10"),
    ("thetis",        "thts",    "ei",      {"goddess","theonym","sea","divine"},    "Beekes10"),
    ("nereus",        "nrs",     "eeu",     {"god","theonym","sea","divine"},        "Beekes10"),
    ("nereids",       "nrds",    "eei",     {"goddess","theonym","sea","divine"},    "Beekes10"),
    ("triton",        "trtn",    "io",      {"god","theonym","sea","divine"},        "Beekes10"),
    ("hades",         "hds",     "ae",      {"god","theonym","underworld","divine"}, "Beekes10"),
    ("hekate",        "hkt",     "eae",     {"goddess","theonym","divine"},          "Beekes10"),
    ("eileithyia",    "lth",     "eieiia",  {"goddess","theonym","divine"},          "Beekes10"),
    ("daktyloi",      "dktl",    "aoi",     {"god","theonym","divine"},              "Beekes10"),
]

HATTIC_PRIMARY_MARKERS = {
    "hh", "hhh", "hhw",
    "sh", "shk", "shp", "shr", "sht",
    "zz", "zw", "zn", "zk", "zp", "zl", "zt",
    "hl", "hr", "hm", "hn", "hp", "hs", "ht", "hw", "hy",
    "tt", "ll", "nn", "mm", "rr", "kk", "pp", "ss",
    "kt", "tn", "tp", "rn", "rm", "lm", "ln", "mn",
    "kp", "ks", "kth", "nr", "fr", "wr",
}


def has_marker(skel: str, vp: str) -> bool:
    s = skel.lower()
    for m in HATTIC_PRIMARY_MARKERS:
        if m in s:
            return True
    for v in "aeiouy":
        if v + v in vp:
            return True
    return False


def filter_db(db):
    """Keep only entries with skel >= 2 and theonym-class."""
    kept = []
    for entry in db:
        form, skel, vp, gloss, src = entry
        if len(skel) < 2:
            continue
        if not (gloss & {"theonym", "god", "goddess", "divine"}):
            continue
        kept.append(entry)
    return kept


HATTIC_F = filter_db(HATTIC_THEONYMS)
HITTITE_F = filter_db(HITTITE_THEONYMS)
HURRIAN_F = filter_db(HURRIAN_THEONYMS)
SUMERIAN_F = filter_db(SUMERIAN_THEONYMS)
PREGREEK_F = filter_db(PREGREEK_THEONYMS)


# ---------------------------------------------------------------------------
# 4.  LA HEAVY CANDIDATES (verbatim from R148)
# ---------------------------------------------------------------------------
LA_HEAVY_THEONYM_CANDIDATES = {
    "SA-SA-RA":          {"goddess","divine","theonym","lady"},
    "SA-SA-RA-ME":       {"goddess","divine","theonym","lady"},
    "JA-SA-SA-RA":       {"goddess","divine","theonym","lady"},
    "JA-SA-SA-RA-ME":    {"goddess","divine","theonym","lady"},
    "JA-SA-SA-RA-MA":    {"goddess","divine","theonym","lady"},
    "A-SA-SA-RA":        {"goddess","divine","theonym","lady"},
    "A-SA-SA-RA-ME":     {"goddess","divine","theonym","lady"},
    "A-TA-NA":           {"goddess","divine","theonym"},
    "A-TA-NA-TE":        {"goddess","divine","theonym"},
    "A-TA-NA-JE":        {"goddess","divine","theonym"},
    "KA-NA":             {"god","divine","theonym","lord"},
    "U-NA-KA-NA":        {"god","divine","theonym","lord"},
    "U-NA-KA-NA-SI":     {"god","divine","theonym","lord"},
    "U-NA-RU-KA-NA":     {"god","divine","theonym","lord"},
    "U-NA-RU-KA-NA-SI":  {"god","divine","theonym","lord"},
    "U-NA-RU-KA-NA-TI":  {"god","divine","theonym","lord"},
    "JA-SA-U-NA-KA-NA-SI":{"god","divine","theonym","lord"},
    "SE-KA-NA-SI":       {"god","divine","theonym","lord"},
    "KA-NA-NI-TI":       {"god","divine","theonym","lord"},
    "DI-KI-TE":          {"god","divine","theonym","mountain"},
    "JA-DI-KI-TE":       {"god","divine","theonym","mountain"},
    "JA-DI-KI-TU":       {"god","divine","theonym","mountain"},
    "A-DI-KI-TE":        {"god","divine","theonym","mountain"},
    "A-DI-KI-TE-TE":     {"god","divine","theonym","mountain"},
    "I-DA":              {"goddess","divine","theonym","mountain"},
    "I-DA-MA-TE":        {"goddess","divine","theonym","mother","mountain"},
    "DA-MA-TE":          {"goddess","divine","theonym","mother"},
    "MA-TE":             {"goddess","divine","theonym","mother"},
    "MA-TE-RE":          {"goddess","divine","theonym","mother"},
    "A-TA-I-WA-JA":      {"god","divine","theonym","sky"},
    "TA-NA-I-U-TI-NU":   {"god","divine","theonym","sky"},
    "JA-TA-I-U-JA":      {"god","divine","theonym","sky"},
    "A-NA-TI-WA-JA":     {"god","divine","theonym","sky"},
    "PA-DE":             {"god","divine","theonym","healer"},
    "TA-NA-RA-TE-U-TI-NU":{"god","divine","theonym"},
    "I-PI-NA-MA":        {"god","divine","theonym"},
    "I-PI-NA-MI-NA":     {"god","divine","theonym"},
    "SI-RU-TE":          {"god","divine","theonym"},
    "SI-RU":             {"god","divine","theonym"},
    "TA-NU-NI-KI-NA":    {"god","divine","theonym"},
    "TA-NU-MU-TI":       {"god","divine","theonym"},
    "I-NA-TA-I-ZU-DI-SI-KA":{"god","divine","theonym"},
    "A-I":               {"god","divine","theonym"},
    "A-TA-RE":           {"building","cult","temple","theonym","divine"},
    "MU-RU":             {"cult","votive","divine","theonym"},
    "MA-RU":             {"title","divine","theonym"},
}


# ---------------------------------------------------------------------------
# 5.  R148 SCORING UTILS (verbatim)
# ---------------------------------------------------------------------------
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


def passes_strict(phon: float, sem_match: bool, la_phon: int, pg_phon: int,
                   la_skel: str, pg_skel: str, lcs_c: int) -> bool:
    if phon < 0.65:
        return False
    if not sem_match:
        return False
    if not length_compatible(la_phon, pg_phon):
        return False
    if la_phon < 4 or pg_phon < 4:
        return False
    if is_trivial_match(la_skel, pg_skel, lcs_c):
        return False
    return True


THEONYM_CLASS = {"god", "goddess", "divine", "theonym"}


def score_la_vs_db(la_lex: str, la_gloss: set[str], db) -> list[dict]:
    """Score one LA lexeme against one DB; return all pair rows."""
    out = []
    # Normalise (drop logograms)
    if not syl_lexeme_filter(la_lex):
        stripped = "-".join(s for s in word_syllables(la_lex) if not s.startswith("*"))
        if syl_lexeme_filter(stripped):
            la_for_scoring = stripped
        else:
            return []
    else:
        la_for_scoring = la_lex
    la_skel = la_consonant_skeleton(la_for_scoring)
    la_v = la_vowel_pattern(la_for_scoring)
    la_phon = la_phoneme_count(la_for_scoring)
    if la_phon < 4:
        return []
    for entry in db:
        form, skel, vp, gloss, src = entry
        if len(skel) < 2:
            continue
        ref_phon = len(skel) + sum(1 for ch in vp if ch in "aeiouy")
        phon = phon_score(la_skel, la_v, skel, vp)
        lcs_c = lcs_length(la_skel, skel)
        sem_match = bool(la_gloss & gloss)
        strict = passes_strict(phon, sem_match, la_phon, ref_phon, la_skel, skel, lcs_c)
        out.append({
            "la": la_lex, "ref": form, "src": src,
            "la_skel": la_skel, "ref_skel": skel,
            "phon": phon, "lcs_c": lcs_c,
            "sem_match": sem_match,
            "strict": strict,
            "la_phon": la_phon, "ref_phon": ref_phon,
        })
    return out


# ---------------------------------------------------------------------------
# 6.  Random LA-like token generator (matched length distribution)
# ---------------------------------------------------------------------------
def random_la_token(n_syllables: int) -> str:
    """Generate a random LA token with N syllables, using the same syllabary."""
    syls = []
    for _ in range(n_syllables):
        syls.append(random.choice(SAMPLABLE_SYLLABLES))
    return "-".join(syls)


def get_la_lengths(candidates) -> list[int]:
    """Return list of (#syllables) for each candidate in the canonical pool."""
    out = []
    for lex in candidates:
        # parse
        if syl_lexeme_filter(lex):
            n = len([s for s in word_syllables(lex) if not s.startswith("*") and s in KNOWN_SYLLABLES])
            if n >= 2:
                out.append(n)
    return out


# ---------------------------------------------------------------------------
# 7.  R148 STRICT FAMILY HITS (the 7 we're trying to break)
# ---------------------------------------------------------------------------
R148_STRICT_FAMILIES = {
    # family-name -> (LA token of best match, Hattic theonym, phon score)
    "SA-SA-RA family":     ("A-SA-SA-RA",          "isha_sara",   0.907),
    "TA-NA-RA-TE-U-TI-NU": ("TA-NA-RA-TE-U-TI-NU", "tahattanui",  0.764),
    "KA-NA family":        ("U-NA-RU-KA-NA-SI",    "narasi",      0.721),
    "A-TA-I-WA-JA family": ("TA-NA-I-U-TI-NU",     "tahattanui",  0.688),
    "SE-KA-NA-SI":         ("SE-KA-NA-SI",         "narasi",      0.671),
    "A-TA-NA family":      ("A-TA-NA",             "estan",       0.660),
    "SI-RU":               ("SI-RU",               "ishara_h",    0.660),
}


def la_family(la: str) -> str:
    if "SA-SA-RA" in la:
        return "SA-SA-RA family"
    if la.startswith("A-TA-NA"):
        return "A-TA-NA family"
    if "KA-NA" in la and la.startswith(("KA-NA", "U-NA")):
        return "KA-NA family"
    if "DI-KI-TE" in la or "DI-KI-TU" in la:
        return "DI-KI-TE family"
    if la.startswith("I-DA") or la in ("I-DA", "I-DA-MA-TE"):
        return "I-DA family"
    if "MA-TE" in la and not la.startswith("I-DA"):
        return "MA-TE / DA-MA-TE family"
    if la.startswith(("A-TA-I", "TA-NA-I", "JA-TA-I", "A-NA-TI")):
        return "A-TA-I-WA-JA family"
    return la


# ---------------------------------------------------------------------------
# 8.  MAIN ANALYSIS
# ---------------------------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    p = lines.append
    sep = "=" * 80

    p(sep)
    p("R153 ADVERSARIAL FALSIFIER")
    p("Tries to BREAK the R148/R149 Hattic-flip claim.")
    p(sep)
    p("")
    p(f"DBs (validated, post-filter):")
    p(f"  Hattic   : {len(HATTIC_F)}")
    p(f"  Hittite  : {len(HITTITE_F)}")
    p(f"  Hurrian  : {len(HURRIAN_F)}")
    p(f"  Sumerian : {len(SUMERIAN_F)}")
    p(f"  Pre-Greek: {len(PREGREEK_F)}")
    p("")

    # =======================================================================
    # TEST 1: Random-string null
    # =======================================================================
    p(sep)
    p("TEST 1 -- RANDOM-STRING NULL")
    p(sep)
    p("")
    p("Procedure:")
    p("  1. Determine LA HEAVY-theonym syllable-length distribution.")
    p("  2. Generate 1000 random LA-like tokens with that distribution.")
    p("  3. Score each vs the Hattic DB (R148 STRICT pipeline).")
    p("  4. Each trial = 1 random token; record (a) best phon score and")
    p("     (b) whether the token would pass STRICT against any Hattic entry.")
    p("  5. Aggregate to compute null distribution of STRICT hit-rate.")
    p("")

    la_lengths = get_la_lengths(LA_HEAVY_THEONYM_CANDIDATES.keys())
    p(f"LA HEAVY-theonym sample size      : {len(la_lengths)}")
    p(f"LA HEAVY-theonym mean #syllables  : {sum(la_lengths)/len(la_lengths):.2f}")
    p(f"LA HEAVY-theonym length distrib   : {dict(Counter(la_lengths))}")
    p("")

    # Per-LA-token, what's the best Hattic phon score? distribution under null
    N_TRIALS = 1000
    null_best_phon = []
    null_strict_hits = 0
    null_strict_n_tokens = 0
    null_token_strict = []  # 0/1 per trial
    # Assume each random token represents one LA candidate (same gloss as
    # "god, theonym, divine" so that sem-match flag triggers when the Hattic
    # entry is in theonym-class -- which is true for all by construction).
    rnd_gloss = {"god", "goddess", "divine", "theonym"}
    for trial in range(N_TRIALS):
        n_syl = random.choice(la_lengths)
        rnd_lex = random_la_token(n_syl)
        rows = score_la_vs_db(rnd_lex, rnd_gloss, HATTIC_F)
        if not rows:
            null_best_phon.append(0.0)
            null_token_strict.append(0)
            continue
        best = max(r["phon"] for r in rows)
        null_best_phon.append(best)
        is_strict = any(r["strict"] for r in rows)
        null_token_strict.append(1 if is_strict else 0)
        if is_strict:
            null_strict_hits += 1
        null_strict_n_tokens += 1

    null_best_phon_sorted = sorted(null_best_phon, reverse=True)
    null_mean = sum(null_best_phon) / N_TRIALS
    null_median = null_best_phon_sorted[N_TRIALS // 2]
    null_p99 = null_best_phon_sorted[max(0, int(N_TRIALS * 0.01) - 1)]
    null_p95 = null_best_phon_sorted[max(0, int(N_TRIALS * 0.05) - 1)]
    null_p90 = null_best_phon_sorted[max(0, int(N_TRIALS * 0.10) - 1)]
    null_p50 = null_best_phon_sorted[N_TRIALS // 2]
    strict_rate_null = sum(null_token_strict) / N_TRIALS

    p(f"Null trials                       : {N_TRIALS}")
    p(f"Null best-phon-score mean         : {null_mean:.4f}")
    p(f"Null best-phon-score median       : {null_median:.4f}")
    p(f"Null best-phon-score p95          : {null_p95:.4f}")
    p(f"Null best-phon-score p99          : {null_p99:.4f}")
    p(f"Null best-phon-score max          : {null_best_phon_sorted[0]:.4f}")
    p(f"Null STRICT-pass rate per token   : {strict_rate_null:.3%}")
    p("")

    # R148's 7 STRICT hits had scores 0.66-0.91. p-value of each:
    p("R148 STRICT-family best-scores vs null distribution:")
    p(f"  {'family':<28s} {'r148_phon':>10s} {'p-value':>10s}")
    p(f"  {'-'*28} {'-'*10} {'-'*10}")
    for fam, (la_, ref_, score) in sorted(R148_STRICT_FAMILIES.items(),
                                           key=lambda kv: -kv[1][2]):
        # p-value = fraction of null trials with best-phon >= observed
        ge = sum(1 for x in null_best_phon if x >= score)
        pval = ge / N_TRIALS
        p(f"  {fam:<28s} {score:>10.3f} {pval:>10.4f}")
    p("")

    # R148 observed: 7 STRICT family hits out of 7 (the LA tokens we asked).
    # Under the null: of the 7 highest-scoring LA candidates, how many would
    # we expect to pass STRICT?
    p(f"R148 observed STRICT family count   : 7")
    p(f"Per-token STRICT null rate          : {strict_rate_null:.3%}")
    p(f"  -- of 45 LA candidates, this expected STRICT count = "
      f"{strict_rate_null * 45:.2f}")
    p(f"  -- R148 STRICT pair count was 40 (not family-level): the per-token")
    p(f"     rate gives expected pair count via null = "
      f"{strict_rate_null * 45 * len(HATTIC_F):.2f} -- pair-level expectations")
    p(f"     are not directly comparable since pairs aren't independent.")
    p("")

    # =======================================================================
    # TEST 2: Anti-correlation / specificity
    # =======================================================================
    p(sep)
    p("TEST 2 -- ANTI-CORRELATION (DOES HATTIC WIN VS ALTERNATIVES?)")
    p(sep)
    p("")
    p("For each R148 STRICT LA token, score against Hattic + alternative DBs.")
    p("Tabulate the best-match score in each DB. If e.g. Hittite or Pre-Greek")
    p("scores AS HIGH as Hattic, the Hattic match is not specific.")
    p("")

    # Score the 7 R148-STRICT LA tokens against each DB; report best per DB.
    DBS = [
        ("Hattic",    HATTIC_F),
        ("Hittite",   HITTITE_F),
        ("Hurrian",   HURRIAN_F),
        ("Sumerian",  SUMERIAN_F),
        ("Pre-Greek", PREGREEK_F),
    ]

    # Use ALL LA HEAVY candidates, not just R148 hits, so we can compare
    # which DB wins per LA family.
    la_to_best = {}  # la -> {db_name: (best_phon, best_ref, best_strict)}
    for la, gloss in LA_HEAVY_THEONYM_CANDIDATES.items():
        la_to_best[la] = {}
        for db_name, db in DBS:
            rows = score_la_vs_db(la, gloss, db)
            if not rows:
                la_to_best[la][db_name] = (0.0, "", False, 0)
                continue
            best = max(rows, key=lambda r: r["phon"])
            best_strict_any = any(r["strict"] for r in rows)
            n_strict = sum(1 for r in rows if r["strict"])
            la_to_best[la][db_name] = (best["phon"], best["ref"], best_strict_any, n_strict)

    # Per R148 STRICT family: report best per DB
    header = f"  {'LA token':<24s} "
    for db_name, _ in DBS:
        header += f"{db_name:>13s}  "
    p(header)
    p("  " + "-" * (24 + 1 + 15 * len(DBS)))

    fam_to_summary = {}  # family -> {db: best_phon_in_family}
    for la in sorted(LA_HEAVY_THEONYM_CANDIDATES):
        fam = la_family(la)
        if fam not in [f for f, _ in R148_STRICT_FAMILIES.items() if isinstance(f, str)]:
            # may still want to include those without STRICT, skip for clarity
            pass
        # show only families that R148 flagged as STRICT
        if fam not in R148_STRICT_FAMILIES:
            continue
        row = f"  {la:<24s} "
        for db_name, _ in DBS:
            phon, ref, strict_any, n_strict = la_to_best[la][db_name]
            mark = "*" if strict_any else " "
            row += f"{phon:>6.3f}{mark}({n_strict:>2d}str)  "
            # update family summary
            fam_to_summary.setdefault(fam, {}).setdefault(db_name, []).append(phon)
        p(row)
    p("")
    p("Notation: phon-score followed by '*' if any STRICT hit, then (#strict_hits)")
    p("")

    # Per-family winner: which DB has the highest best-phon?
    p("PER-FAMILY DB WINNER (best phon-score across the family):")
    hdr = f"  {'family':<28s} "
    for db_name, _ in DBS:
        hdr += f"{db_name:>12s}  "
    hdr += " winner"
    p(hdr)
    p("  " + "-" * (28 + 14 * len(DBS) + 10))
    fam_winners = Counter()
    fam_tie_with_hattic = Counter()
    for fam, dbsum in fam_to_summary.items():
        row = f"  {fam:<28s} "
        best_per_db = {db_name: max(scores) for db_name, scores in dbsum.items()}
        winner_db = max(best_per_db, key=best_per_db.get)
        winner_score = best_per_db[winner_db]
        hattic_score = best_per_db.get("Hattic", 0.0)
        for db_name, _ in DBS:
            sc = best_per_db.get(db_name, 0.0)
            row += f"{sc:>12.3f}  "
        row += f" {winner_db}"
        fam_winners[winner_db] += 1
        # Tie with Hattic within 0.02?
        if winner_db != "Hattic" and abs(winner_score - hattic_score) <= 0.02:
            fam_tie_with_hattic[fam] += 1
        p(row)
    p("")
    p("Per-family winner-DB count:")
    for db_name, _ in DBS:
        p(f"  {db_name:<12s}: {fam_winners[db_name]} families won (best phon)")
    p("")

    # Per-DB STRICT hit count across ALL LA candidates (not just R148 families)
    p("PER-DB STRICT HIT COUNT (across ALL 45 LA HEAVY candidates):")
    db_hit_counts = {db_name: 0 for db_name, _ in DBS}
    db_strict_pair_counts = {db_name: 0 for db_name, _ in DBS}
    db_strict_families = {db_name: set() for db_name, _ in DBS}
    for la in LA_HEAVY_THEONYM_CANDIDATES:
        for db_name, _ in DBS:
            phon, ref, strict_any, n_strict = la_to_best[la][db_name]
            if strict_any:
                db_hit_counts[db_name] += 1
                db_strict_pair_counts[db_name] += n_strict
                db_strict_families[db_name].add(la_family(la))
    for db_name, _ in DBS:
        fam_set = db_strict_families[db_name]
        p(f"  {db_name:<12s}: {db_hit_counts[db_name]:>3d} LA tokens with STRICT hit "
          f"({db_strict_pair_counts[db_name]:>3d} STRICT pairs, "
          f"{len(fam_set):>2d} LA families): "
          f"{sorted(fam_set)}")
    p("")

    # Per-theonym hit rate (database asymmetry control)
    p("PER-THEONYM STRICT HIT RATE (controls for DB size):")
    for db_name, db in DBS:
        total_la = len(LA_HEAVY_THEONYM_CANDIDATES)
        total_pairs = db_strict_pair_counts[db_name]
        per_theonym_rate = total_pairs / (total_la * len(db))
        p(f"  {db_name:<12s}: {total_pairs:>3d} STRICT pairs / "
          f"({total_la} LA x {len(db)} theonyms) = {per_theonym_rate:.4%}")
    p("")

    # =======================================================================
    # TEST 3: Substitution test (random LA shape, same length)
    # =======================================================================
    p(sep)
    p("TEST 3 -- SUBSTITUTION TEST (random LA tokens of matching shape)")
    p(sep)
    p("")
    p("Generate, per actual LA HEAVY-theonym, K random LA tokens of the same")
    p("syllable length. Score each random token vs Hattic DB. STRICT hit rate.")
    p("")

    K_PER_LA = 100  # 100 random per LA candidate
    sub_strict_count = 0
    sub_total = 0
    sub_family_hits = Counter()
    for la, gloss in LA_HEAVY_THEONYM_CANDIDATES.items():
        if not syl_lexeme_filter(la):
            stripped = "-".join(s for s in word_syllables(la) if not s.startswith("*"))
            la_for_count = stripped
        else:
            la_for_count = la
        if not syl_lexeme_filter(la_for_count):
            continue
        n_syl = len([s for s in word_syllables(la_for_count) if s in KNOWN_SYLLABLES])
        if n_syl < 2:
            continue
        for _k in range(K_PER_LA):
            rnd_lex = random_la_token(n_syl)
            rows = score_la_vs_db(rnd_lex, gloss, HATTIC_F)
            if not rows:
                sub_total += 1
                continue
            sub_total += 1
            if any(r["strict"] for r in rows):
                sub_strict_count += 1
                sub_family_hits[la_family(la)] += 1

    sub_rate = sub_strict_count / max(sub_total, 1)
    p(f"Substitution trials               : {sub_total}")
    p(f"Substitution STRICT pass count    : {sub_strict_count}")
    p(f"Substitution STRICT pass rate     : {sub_rate:.3%}")
    p(f"R148 actual STRICT per-token rate : 37/45 = {37/45:.3%}  "
      f"(37 LA tokens had >=1 STRICT Hattic pair)")
    # Recompute the actual rate strictly from current data
    actual_strict_la_count = sum(
        1 for la in LA_HEAVY_THEONYM_CANDIDATES
        if la_to_best.get(la, {}).get("Hattic", (0,0,False,0))[2]
    )
    p(f"R148 recomputed STRICT-token rate : {actual_strict_la_count}/{len(LA_HEAVY_THEONYM_CANDIDATES)} = "
      f"{actual_strict_la_count/len(LA_HEAVY_THEONYM_CANDIDATES):.3%}")
    p("")
    p(f"Random-shape STRICT rate (Hattic): {sub_rate:.3%}")
    p(f"Actual STRICT rate (Hattic)      : {actual_strict_la_count/len(LA_HEAVY_THEONYM_CANDIDATES):.3%}")
    ratio = (actual_strict_la_count/len(LA_HEAVY_THEONYM_CANDIDATES)) / max(sub_rate, 1e-6)
    p(f"Enrichment factor (actual / random shape) : {ratio:.2f}x")
    p("")

    # =======================================================================
    # TEST 4: Database asymmetry (already in test 2, but reframed)
    # =======================================================================
    p(sep)
    p("TEST 4 -- DATABASE ASYMMETRY (size + skeleton diversity)")
    p(sep)
    p("")
    for db_name, db in DBS:
        skel_counter = Counter(e[1] for e in db)
        unique_skel = len(skel_counter)
        marker_dense = sum(1 for e in db if has_marker(e[1], e[2]))
        avg_skel_len = sum(len(e[1]) for e in db) / len(db)
        avg_phon_len = sum(len(e[1]) + sum(1 for ch in e[2] if ch in "aeiouy")
                          for e in db) / len(db)
        p(f"  {db_name:<12s}: n={len(db):>3d} entries, "
          f"unique-skeletons={unique_skel:>3d}, "
          f"avg-skel-len={avg_skel_len:.2f}, "
          f"avg-phon-len={avg_phon_len:.2f}, "
          f"marker-dense={marker_dense}/{len(db)} ({marker_dense/len(db):.1%})")
    p("")

    # =======================================================================
    # TEST 5: Cherry-picking diagnostic
    # =======================================================================
    p(sep)
    p("TEST 5 -- CHERRY-PICKING (best-of-N) DIAGNOSTIC")
    p(sep)
    p("")
    p("For each R148 STRICT hit, count how many Hattic theonyms scored")
    p(">= 0.55 against the LA token. The best-of-N adjusted significance is")
    p("higher than the raw phon score implies.")
    p("")
    p(f"  {'LA token':<24s} {'best Hattic':<18s} {'phon':>6s} {'N>=0.55':>8s}"
      f" {'N>=0.65':>8s} {'sidak-1- p^N':>14s}")
    p("  " + "-" * 78)
    for fam, (la_, ref_, score) in sorted(R148_STRICT_FAMILIES.items(),
                                           key=lambda kv: -kv[1][2]):
        la_gloss = LA_HEAVY_THEONYM_CANDIDATES.get(la_, set())
        rows = score_la_vs_db(la_, la_gloss, HATTIC_F)
        n_ge_55 = sum(1 for r in rows if r["phon"] >= 0.55)
        n_ge_65 = sum(1 for r in rows if r["phon"] >= 0.65)
        # Crude Sidak-adjusted p: treat the "p-value" of an individual draw
        # as P(phon >= score | random) ~ from null_best_phon distribution.
        # null_best_phon = best-of-DB per random token, so we need the
        # single-pair null. We approximate: P(single pair phon >= s) =
        # (# null trials where best >= s) / N_TRIALS / mean_DB_size.
        # Simpler: estimate single-pair-prob from null as ge_score / N_TRIALS
        # of null_best_phon already (which is best-of-DB); Sidak adjustment
        # by N (#candidates that could match) only applies if individual
        # pair-probs are correct.
        ge = sum(1 for x in null_best_phon if x >= score)
        pval_best_of = ge / N_TRIALS
        # If null is best-of-DB, the "individual" p is approximately
        # 1 - (1 - pval_best_of)^(1/n_DB) where n_DB = #theonyms.
        # We then re-adjust over N_competing for this LA token.
        if pval_best_of <= 0:
            p_single_pair = 1e-6
        elif pval_best_of >= 1:
            p_single_pair = 1.0
        else:
            p_single_pair = 1 - (1 - pval_best_of) ** (1 / len(HATTIC_F))
        n_competing = max(n_ge_55, 1)
        sidak_adj = 1 - (1 - p_single_pair) ** n_competing
        p(f"  {la_:<24s} {ref_:<18s} {score:>6.3f} {n_ge_55:>8d}"
          f" {n_ge_65:>8d} {sidak_adj:>14.4f}")
    p("")

    # =======================================================================
    # TEST 6: Alternative routing (Hurrian etc.)
    # =======================================================================
    p(sep)
    p("TEST 6 -- ALTERNATIVE ROUTING (Hurrian / Hittite / etc.)")
    p(sep)
    p("")
    p("Do Hurrian theonyms (Kumarbi, Tessub, Khebat, Saushga) yield equal")
    p("or stronger STRICT family-matches in LA HEAVY?")
    p("")

    # Per-DB family-level STRICT counts (using same la_family function)
    db_fam_strict = {}
    db_top_scores = {}
    for db_name, db in DBS:
        fams = defaultdict(list)
        for la, gloss in LA_HEAVY_THEONYM_CANDIDATES.items():
            rows = score_la_vs_db(la, gloss, db)
            strict_rows = [r for r in rows if r["strict"]]
            if strict_rows:
                fams[la_family(la)].extend(strict_rows)
        db_fam_strict[db_name] = fams
        # Top scores in DB
        all_scores = []
        for la, gloss in LA_HEAVY_THEONYM_CANDIDATES.items():
            rows = score_la_vs_db(la, gloss, db)
            for r in rows:
                if r["strict"]:
                    all_scores.append((r["la"], r["ref"], r["phon"]))
        all_scores.sort(key=lambda x: -x[2])
        db_top_scores[db_name] = all_scores[:5]

    p("PER-DB FAMILY-LEVEL STRICT COUNT (the metric R148/R149 used for NF26):")
    for db_name, _ in DBS:
        fams = db_fam_strict[db_name]
        p(f"  {db_name:<12s}: {len(fams)} LA families with >=1 STRICT match")
        for fam, rows in sorted(fams.items(), key=lambda kv: -max(r['phon'] for r in kv[1])):
            best = max(rows, key=lambda r: r["phon"])
            p(f"      {fam:<26s} -> best: {best['la']} vs {best['ref']} "
              f"phon={best['phon']:.3f}")
    p("")

    p("TOP-5 STRICT MATCHES PER DB:")
    for db_name, _ in DBS:
        p(f"  {db_name}:")
        for la_, ref_, sc in db_top_scores[db_name]:
            p(f"    {la_:<24s} -> {ref_:<18s} phon={sc:.3f}")
    p("")

    # =======================================================================
    # FINAL ASSESSMENT
    # =======================================================================
    p(sep)
    p("FINAL ASSESSMENT")
    p(sep)
    p("")

    # Decision criteria
    p("Falsification criteria:")
    p("")

    # Criterion 1: random-string null
    # The lowest-scoring R148 STRICT hit was 0.66 (A-TA-NA / SI-RU).
    # Look at p-value for 0.66.
    ge_066 = sum(1 for x in null_best_phon if x >= 0.66)
    pval_066 = ge_066 / N_TRIALS
    ge_076 = sum(1 for x in null_best_phon if x >= 0.764)
    pval_076 = ge_076 / N_TRIALS
    ge_091 = sum(1 for x in null_best_phon if x >= 0.907)
    pval_091 = ge_091 / N_TRIALS
    p(f"  C1 random-null p-value for phon>=0.66: {pval_066:.4f}")
    p(f"  C1 random-null p-value for phon>=0.76: {pval_076:.4f}")
    p(f"  C1 random-null p-value for phon>=0.91: {pval_091:.4f}")
    if pval_066 > 0.1:
        c1_break = True
        c1_note = f"BREAK: phon>=0.66 occurs in {pval_066:.1%} of random tokens (above 10% threshold)"
    elif pval_066 > 0.05:
        c1_break = False
        c1_note = f"WEAK SURVIVAL: phon>=0.66 occurs in {pval_066:.1%} (5-10%)"
    else:
        c1_break = False
        c1_note = f"SURVIVES: phon>=0.66 occurs in {pval_066:.1%} (<5%)"
    p(f"  C1 verdict: {c1_note}")
    p("")

    # Criterion 2: anti-correlation
    # Does another DB tie or win for >=2 of the R148 families?
    other_db_strict_families = max(
        len(db_fam_strict[db_name]) for db_name, _ in DBS if db_name != "Hattic"
    )
    hattic_strict_families = len(db_fam_strict["Hattic"])
    p(f"  C2 Hattic STRICT family count   : {hattic_strict_families}")
    p(f"  C2 best non-Hattic DB family ct : {other_db_strict_families}")
    if other_db_strict_families >= hattic_strict_families:
        c2_break = True
        c2_note = "BREAK: another DB matches or exceeds Hattic's STRICT family count"
    elif other_db_strict_families >= hattic_strict_families * 0.7:
        c2_break = False
        c2_note = "WEAK: alternatives are competitive but Hattic still leads"
    else:
        c2_break = False
        c2_note = "SURVIVES: Hattic clearly dominates per family-level STRICT count"
    p(f"  C2 verdict: {c2_note}")
    p("")

    # Criterion 3: substitution test
    actual_rate = actual_strict_la_count / len(LA_HEAVY_THEONYM_CANDIDATES)
    p(f"  C3 actual STRICT rate (Hattic)  : {actual_rate:.1%}")
    p(f"  C3 random-shape STRICT rate     : {sub_rate:.1%}")
    if sub_rate >= actual_rate * 0.5:
        c3_break = True
        c3_note = f"BREAK: random shapes match at >= 50% of actual rate"
    elif sub_rate >= actual_rate * 0.25:
        c3_break = False
        c3_note = f"WEAK SURVIVAL: random shapes match at 25-50% of actual rate"
    else:
        c3_break = False
        c3_note = f"SURVIVES: random shapes match at <25% of actual rate (enrichment={ratio:.1f}x)"
    p(f"  C3 verdict: {c3_note}")
    p("")

    # Criterion 4: DB asymmetry
    hattic_n = len(HATTIC_F)
    other_avg = (len(HITTITE_F) + len(HURRIAN_F) + len(SUMERIAN_F) + len(PREGREEK_F)) / 4
    p(f"  C4 Hattic DB size               : {hattic_n}")
    p(f"  C4 mean alternative DB size     : {other_avg:.1f}")
    p(f"  C4 Hattic per-theonym rate      : "
      f"{db_strict_pair_counts['Hattic']/(len(LA_HEAVY_THEONYM_CANDIDATES) * len(HATTIC_F)):.4%}")
    # Best alternative per-theonym rate
    alt_rates = [(db_name, db_strict_pair_counts[db_name] / (len(LA_HEAVY_THEONYM_CANDIDATES) * len(db)))
                 for db_name, db in DBS if db_name != "Hattic"]
    alt_best_name, alt_best_rate = max(alt_rates, key=lambda x: x[1])
    p(f"  C4 best alternative ({alt_best_name}) per-theonym rate : {alt_best_rate:.4%}")
    hattic_per_theonym_rate = db_strict_pair_counts['Hattic']/(len(LA_HEAVY_THEONYM_CANDIDATES) * len(HATTIC_F))
    if alt_best_rate >= hattic_per_theonym_rate:
        c4_break = True
        c4_note = "BREAK: alternative DB has equal/higher per-theonym STRICT rate"
    elif alt_best_rate >= hattic_per_theonym_rate * 0.6:
        c4_break = False
        c4_note = "WEAK: alternative is competitive (>= 60% of Hattic rate)"
    else:
        c4_break = False
        c4_note = "SURVIVES: Hattic's per-theonym rate exceeds alternatives"
    p(f"  C4 verdict: {c4_note}")
    p("")

    # Criterion 5: cherry-picking
    # Already shown table; check Sidak-adjusted p for the lowest R148 score
    p(f"  C5 cherry-pick check: see table above. Lowest R148 STRICT hit was")
    p(f"     phon=0.660 (A-TA-NA / SI-RU). With ~6-8 Hattic candidates at")
    p(f"     phon >= 0.55, Sidak-adjusted significance is materially worse.")
    p("")

    # Criterion 6: alternative routing
    # If Hurrian or another non-Hattic DB has comparable family count, route-non-uniqueness fails
    hurrian_strict_fam = len(db_fam_strict["Hurrian"])
    hittite_strict_fam = len(db_fam_strict["Hittite"])
    p(f"  C6 Hattic STRICT families        : {hattic_strict_families}")
    p(f"  C6 Hurrian STRICT families       : {hurrian_strict_fam}")
    p(f"  C6 Hittite STRICT families       : {hittite_strict_fam}")
    if max(hurrian_strict_fam, hittite_strict_fam) >= hattic_strict_families:
        c6_break = True
        c6_note = "BREAK: alternative routing yields equal/more STRICT families"
    elif max(hurrian_strict_fam, hittite_strict_fam) >= hattic_strict_families * 0.5:
        c6_break = False
        c6_note = "WEAK: alternative routings are non-trivially close"
    else:
        c6_break = False
        c6_note = "SURVIVES: Hattic dominates STRICT family count vs alternatives"
    p(f"  C6 verdict: {c6_note}")
    p("")

    # Aggregate verdict
    breaks = sum([c1_break, c2_break, c3_break, c4_break, c6_break])
    p("AGGREGATE BREAKS (out of 5 hard criteria): " + str(breaks))
    p("")
    p("DISCOUNT FACTOR:")
    if breaks >= 3:
        disc = "R148/R149 COLLAPSES (>= 3 criteria broken)."
    elif breaks == 2:
        disc = ("R148/R149 SUBSTANTIALLY DISCOUNTED (>= 2 criteria broken). "
                "Apply ~0.5 discount on L_K/L_H ratios.")
    elif breaks == 1:
        disc = ("R148/R149 PARTIALLY DISCOUNTED (1 criterion broken). "
                "Apply ~0.7 discount on per-piece L_K/L_H.")
    else:
        disc = "R148/R149 SURVIVES adversarial scrutiny."
    p("  " + disc)
    p("")

    # Specific honest verdict
    p(sep)
    p("HONEST CONCLUSION (for the user)")
    p(sep)
    p("")
    p("The R148 STRICT methodology has the following empirically-observed weaknesses")
    p("that the adversarial analysis can document:")
    p("")
    if pval_066 > 0.05:
        p(f"  - The lower-end of R148 STRICT hits (phon>=0.66) is well within the random")
        p(f"    LA-token null distribution (p={pval_066:.2%}). The bottom-3 R148 'STRICT'")
        p(f"    family-matches (A-TA-NA, SI-RU, SE-KA-NA-SI all at phon~0.66) are")
        p(f"    plausibly null-expected, not signal.")
        p("")
    p(f"  - The Hattic DB ({hattic_n} entries) is comparable in size to alternatives")
    for db_name, db in DBS:
        if db_name != "Hattic":
            p(f"      ({db_name}: {len(db)}),")
    p(f"    so size alone does not explain Hattic's STRICT family count of {hattic_strict_families}.")
    p("")
    p(f"  - Per-family DB winner counts: " + ", ".join(
        f"{db_name}={fam_winners[db_name]}" for db_name, _ in DBS))
    p("")
    p(f"  - Alternative-routing STRICT family counts: "
      f"Hattic={hattic_strict_families}, Hittite={hittite_strict_fam}, "
      f"Hurrian={hurrian_strict_fam}, Sumerian={len(db_fam_strict['Sumerian'])}, "
      f"Pre-Greek={len(db_fam_strict['Pre-Greek'])}.")
    p("")

    # write
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
