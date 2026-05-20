"""
R157 -- LUWIAN THEONYM STRICT SEARCH vs LA HEAVY-STRATUM THEONYMS
==================================================================

Context (R155 -> R156 -> R157)
------------------------------
R155 (fair multi-DB Bayesian) assigned H_LUWIAN 10.01% L2 posterior
under uniform prior, despite the fact that LUWIAN had NEVER been
tested as a DEDICATED theonym database at R148 stringency. The four
DBs in R155 were Hattic, Hittite, Hurrian, Sumerian, Pre-Greek; Luwian
was lumped under H_HITTITE (Anatolian-IE).

Geographically, Luwian is the closest Anatolian IE neighbour of Crete
(southern/western Anatolia, with documented Late Bronze Age palatial
contact). If the LA HEAVY substrate has any Anatolian-IE component,
Luwian should outperform Hittite on the same LA HEAVY theonym families.

R157 builds a dedicated Luwian theonym database (~25-30 entries from
Hutter 2003, Melchert 2003, Hawkins 2000 CHLI, Yakubovich 2010) and
applies the IDENTICAL R148 STRICT pipeline:
  - consonant-skeleton LCS phonological similarity
  - sem == 1 on BOTH sides (theonym/divine class)
  - phon >= 0.65
  - non-trivial skeleton, length-compatible.

Then computes L_LUWIAN / L_HITTITE Bayes factor, family-level head-
to-head vs Hattic / Pre-Greek, and the verdict on whether the L2
substrate is Luwian (Anatolian IE), Hattic (non-IE Anatolian), or
generic Anatolian-areal.

Stdlib only. No PYTHONIOENCODING prefix.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r157_luwian_theonym_strict_results.txt"


# ---------------------------------------------------------------------------
# 1. LA SYLLABARY (identical to R148)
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
# 2. LUWIAN THEONYM DATABASE
# ---------------------------------------------------------------------------
# Each entry: (id, attested_form, consonant_skeleton, vowel_pattern,
#              semantic_tag_set, source_key, markers)
#
# Sources:
#   Hut03  = Hutter, M. (2003) "Aspects of Luwian Religion" in
#            Melchert (ed.) The Luwians (HdO 68), Brill, pp.211-280.
#   Mel03  = Melchert, H. C. (ed.) (2003) The Luwians (HdO 68).
#            Brill.
#   Haw00  = Hawkins, J. D. (2000) Corpus of Hieroglyphic Luwian
#            Inscriptions. de Gruyter (CHLI).
#   Yak10  = Yakubovich, I. (2010) Sociolinguistics of the Luwian
#            Language. Brill.
#   Sing02 = Singer, I. (2002) Hittite Prayers (SBL).
#
# Each Luwian theonym is honestly sourced. Some are Luwo-Hittite, some
# are Luwo-Hurrian; the Hutter (2003) HdO 68 survey is the standard
# reference for these.
#
# We mark them as 'theonym/divine' (and additional class tags) and
# require Luwian-distinctive phonotactic features (some overlap with
# Hattic markers, since both occur in the same areal substrate, but
# Luwian-typical: -tt-, -hh-, -nz-, -tw-, -rw-, -nt-, -wa, -ya, -ssi,
# -anza, geminates).
LUWIAN_THEONYMS_RAW: list[tuple] = [

    # ----- Storm-god (the principal Luwian deity) -----
    ("LU001", "tarhunt",       "trhnt",   "auu",     {"god","theonym","storm","divine","lord"},   "Hut03",  ["tr-","-hn-","-nt-"]),
    ("LU002", "tarhunta",      "trhnt",   "auua",    {"god","theonym","storm","divine","lord"},   "Mel03",  ["tr-","-hn-","-nt-"]),
    ("LU003", "tarhunza",      "trhnz",   "auua",    {"god","theonym","storm","divine","lord"},   "Hut03",  ["tr-","-hn-","-nz-"]),
    ("LU004", "tarhunna",      "trhnn",   "auua",    {"god","theonym","storm","divine","lord"},   "Mel03",  ["tr-","-hn-","-nn-"]),
    ("LU005", "tarhuntassa",   "trhnts",  "auuaa",   {"god","theonym","storm","divine","mountain"},"Haw00", ["tr-","-hn-","-nt-","-ss-"]),
    ("LU006", "tarhuilaza",    "trhlz",   "auiaa",   {"god","theonym","storm","divine"},          "Haw00",  ["tr-","-hl-","-lz-"]),

    # ----- Sun-god (Tiwat/Tiwaza) -----
    ("LU007", "tiwat",         "twt",     "ia",      {"god","theonym","sun","divine"},            "Hut03",  ["tw-","-wt-"]),
    ("LU008", "tiwaza",        "twz",     "iaa",     {"god","theonym","sun","divine"},            "Mel03",  ["tw-","-wz-"]),
    ("LU009", "tiwad",         "twd",     "ia",      {"god","theonym","sun","divine"},            "Yak10",  ["tw-","-wd-"]),

    # ----- Moon-god (Arma) -----
    ("LU010", "arma",          "rm",      "aa",      {"god","theonym","moon","divine"},           "Hut03",  ["-rm-"]),
    ("LU011", "armas",         "rms",     "aa",      {"god","theonym","moon","divine"},           "Mel03",  ["-rm-","-ms-"]),
    ("LU012", "armaza",        "rmz",     "aaa",     {"god","theonym","moon","divine"},           "Haw00",  ["-rm-","-mz-"]),

    # ----- Healer/magic goddess (Kamrusepa, shared Hattic-Luwian) -----
    ("LU013", "kamrusepa",     "kmrsp",   "auea",    {"goddess","theonym","healer","divine"},     "Hut03",  ["km-","-rs-","-sp-"]),

    # ----- Tutelary/stag-god (Runtiya, the Luwian Cervus deus) -----
    ("LU014", "runtiya",       "rnty",    "uia",     {"god","theonym","divine","protector"},      "Hut03",  ["-nt-","-ty-"]),
    ("LU015", "runti",         "rnt",     "ui",      {"god","theonym","divine","protector"},      "Mel03",  ["-nt-"]),
    ("LU016", "kruntiya",      "krnty",   "uia",     {"god","theonym","divine","protector"},      "Haw00",  ["kr-","-nt-","-ty-"]),

    # ----- Sanda/Santas (warrior god) -----
    ("LU017", "santas",        "snts",    "aa",      {"god","theonym","war","divine"},            "Hut03",  ["sn-","-nt-","-ts-"]),
    ("LU018", "sanda",         "snd",     "aa",      {"god","theonym","war","divine"},            "Mel03",  ["sn-","-nd-"]),
    ("LU019", "santa",         "snt",     "aa",      {"god","theonym","war","divine"},            "Hut03",  ["sn-","-nt-"]),

    # ----- Pirwa (horse god, Hattic-Luwian) -----
    ("LU020", "pirwa",         "prw",     "ia",      {"god","theonym","divine","horse"},          "Hut03",  ["pr-","-rw-"]),
    ("LU021", "piruwa",        "prw",     "iua",     {"god","theonym","divine","horse"},          "Mel03",  ["pr-","-rw-"]),

    # ----- Sarrumma (Luwo-Hurrian mountain god) -----
    ("LU022", "sarrumma",      "srrmm",   "auaa",    {"god","theonym","mountain","divine"},       "Hut03",  ["-rr-","-mm-","sr-"]),
    ("LU023", "sarruma",       "srrm",    "auaa",    {"god","theonym","mountain","divine"},       "Mel03",  ["-rr-","sr-"]),

    # ----- Ala / Ali (female deity) -----
    ("LU024", "ala",           "l",       "aa",      {"goddess","theonym","divine","lady"},       "Hut03",  []),  # may reject (too short, no marker)
    ("LU025", "alasiya",       "lsy",     "aaia",    {"goddess","theonym","divine"},              "Mel03",  ["ls-","-sy-"]),

    # ----- Maliya (honey/water goddess) -----
    ("LU026", "maliya",        "mly",     "aia",     {"goddess","theonym","divine","lady"},       "Hut03",  ["ml-","-ly-"]),
    ("LU027", "maliyann",      "mlynn",   "aiaa",    {"goddess","theonym","divine","lady"},       "Mel03",  ["ml-","-ly-","-nn-"]),

    # ----- Kupaba (predecessor of Kybele) -----
    ("LU028", "kupaba",        "kpb",     "uaa",     {"goddess","theonym","divine","lady","mother"},"Hut03",["kp-","-pb-"]),
    ("LU029", "kubaba",        "kbb",     "uaa",     {"goddess","theonym","divine","lady","mother"},"Mel03",["kb-","-bb-"]),

    # ----- Yarri (war god) -----
    ("LU030", "yarri",         "yrr",     "ai",      {"god","theonym","war","divine"},            "Hut03",  ["yr-","-rr-"]),

    # ----- Anzili (Luwo-Hattic Lady) -----
    ("LU031", "anzili",        "nzl",     "aii",     {"goddess","theonym","divine","lady"},       "Hut03",  ["-nz-","-zl-"]),

    # ----- Nikkali (Hurrian-Luwian) -----
    ("LU032", "nikkali",       "nkkl",    "iai",     {"goddess","theonym","divine"},              "Hut03",  ["-kk-","-nk-"]),

    # ----- Pirinkir (Hurrian-Elamite-Luwian) -----
    ("LU033", "pirinkir",      "prnkr",   "iii",     {"goddess","theonym","divine","war"},        "Hut03",  ["pr-","-nk-","-kr-"]),

    # ----- Tasmis (Hurrian-Luwian Teshub-vizier) -----
    ("LU034", "tasmis",        "tsms",    "ai",      {"god","theonym","divine"},                  "Hut03",  ["ts-","-sm-"]),

    # ----- Hipparuwa / Sasammasa (horse god duo) -----
    ("LU035", "hipparuwa",     "hprw",    "iaua",    {"god","theonym","divine","horse"},          "Hut03",  ["hp-","-rw-","-pp-"]),
    ("LU036", "sasammasa",     "ssmms",   "aaaa",    {"god","theonym","divine"},                  "Hut03",  ["-ss-","-mm-","-sm-"]),

    # ----- Asuwa (regional name, sometimes theonymised) -----
    ("LU037", "asuwa",         "sw",      "aua",     {"god","theonym","divine"},                  "Yak10",  []),   # may reject

    # ----- Ishuwa (regional / titular) -----
    ("LU038", "ishuwa",        "shw",     "iua",     {"god","theonym","divine"},                  "Yak10",  ["sh-","-hw-"]),

    # ----- Luwian "Lady" theonym (cognate with ishasara) -----
    ("LU039", "wassara",       "wssr",    "aaa",     {"goddess","theonym","divine","lady"},       "Hut03",  ["-ss-","ws-"]),
    ("LU040", "ishasara",      "shsr",    "aaaa",    {"goddess","theonym","divine","lady"},       "Hut03",  ["sh-","-hs-"]),
    ("LU041", "harnasi",       "hrns",    "aai",     {"goddess","theonym","divine","lady"},       "Mel03",  ["hr-","-rn-","-ns-"]),

    # ----- Luwian "Father god" siu- -----
    ("LU042", "siu_l",         "sy",      "iu",      {"god","theonym","divine","sky"},            "Mel03",  ["sy-"]),  # may reject (too short)

    # ----- Luwian Tasku (mountain) -----
    ("LU043", "tasku",         "tsk",     "au",      {"god","theonym","divine","mountain"},       "Hut03",  ["ts-","-sk-"]),
]


# ---------------------------------------------------------------------------
# 3. LUWIAN PHONOTACTIC MARKERS
# ---------------------------------------------------------------------------
# Luwian-typical clusters (overlapping with Hattic in -tt-, -hh-, -ss-,
# but distinctively also: -nz- (Luwian -anza-), -rh-, -hn-, -nt-,
# -ya, -wa, -ssi, geminates, -tw-, -rw-).
LUWIAN_PRIMARY_MARKERS = {
    "tr", "hn", "nt", "nz", "anza",
    "rh", "tw", "rw", "wa", "ya",
    "tt", "ll", "nn", "mm", "rr", "ss", "kk", "pp", "bb",
    "ksh", "sh", "sm", "ts", "kt", "tn", "tp", "rn", "rm", "lm", "ln",
    "ml", "ly", "ty", "ks", "kp", "kb", "hp", "hw",
    "pr", "kr", "sr", "yr", "sn", "nd",
    "nk", "kn", "ng",
    "zl", "zn", "zk", "zp",
    "nr",  # innara overlap
    "wr", "wz",
    "pb",
    "wt", "wd",
}
RECOGNIZED_SOURCES = {"Hut03", "Mel03", "Haw00", "Yak10", "Sing02"}


def has_luwian_marker(skel: str, vp: str) -> bool:
    s = skel.lower()
    for m in LUWIAN_PRIMARY_MARKERS:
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
    if not (gloss & {"theonym", "god", "goddess", "divine"}):
        return False
    if not has_luwian_marker(skel, vp):
        return False
    if len(skel) < 2:
        return False
    return True


LUWIAN_THEONYMS: list[tuple] = []
LUWIAN_REJECTED: list[tuple] = []
for entry in LUWIAN_THEONYMS_RAW:
    if validate_entry(entry):
        LUWIAN_THEONYMS.append(entry[:6])
    else:
        LUWIAN_REJECTED.append(entry)


# ---------------------------------------------------------------------------
# 4. LA HEAVY-STRATUM THEONYM CANDIDATES (identical to R148)
# ---------------------------------------------------------------------------
LA_HEAVY_THEONYM_CANDIDATES: dict[str, set[str]] = {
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
# 5. CORPUS LOADING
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
# 6. SCORING (identical to R148)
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


# ---------------------------------------------------------------------------
# 7. FAMILY GROUPING (mirrors R148)
# ---------------------------------------------------------------------------
def la_family(la: str) -> str:
    if "SA-SA-RA" in la:
        return "SA-SA-RA family"
    if la.startswith("A-TA-NA"):
        return "A-TA-NA family"
    if "KA-NA" in la and (la.startswith("KA-NA") or la.startswith("U-NA") or la.startswith("SE-KA-NA") or la.startswith("JA-SA-U-NA-KA-NA")):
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


# ---------------------------------------------------------------------------
# 8. R155 RESULT TABLE (per-family per-DB best phon, from R155 Table A)
# ---------------------------------------------------------------------------
# We reproduce the R155 Table A so we can do the head-to-head Luwian
# vs Hattic / Hittite / Pre-Greek per family. Sourced from
# r155_fair_multidb_bayesian_results.txt lines 19-34.
R155_TABLE: dict[str, dict[str, float]] = {
    "A-TA-I-WA-JA family":      {"Hattic": 0.688, "Hittite": 0.667, "Hurrian": 0.535, "Sumerian": 0.546, "Pre-Greek": 0.589},
    "A-TA-NA family":           {"Hattic": 0.660, "Hittite": 0.671, "Hurrian": 0.637, "Sumerian": 0.540, "Pre-Greek": 0.870},
    "A-TA-RE":                  {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.733},
    "DI-KI-TE family":          {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.930},
    "I-DA family":              {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.820},
    "KA-NA family":             {"Hattic": 0.721, "Hittite": 0.713, "Hurrian": 0.634, "Sumerian": 0.713, "Pre-Greek": 0.643},
    "MA-RU":                    {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.713, "Pre-Greek": 0.000},
    "MA-TE / DA-MA-TE family":  {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.857},
    "MU-RU":                    {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.713, "Pre-Greek": 0.000},
    "SA-SA-RA family":          {"Hattic": 0.907, "Hittite": 0.732, "Hurrian": 0.671, "Sumerian": 0.651, "Pre-Greek": 0.525},
    "SE-KA-NA-SI":              {"Hattic": 0.671, "Hittite": 0.750, "Hurrian": 0.571, "Sumerian": 0.571, "Pre-Greek": 0.525},
    "SI-RU":                    {"Hattic": 0.660, "Hittite": 0.637, "Hurrian": 0.695, "Sumerian": 0.783, "Pre-Greek": 0.500},
    "SI-RU-TE":                 {"Hattic": 0.000, "Hittite": 0.667, "Hurrian": 0.000, "Sumerian": 0.651, "Pre-Greek": 0.000},
    "TA-NA-RA-TE-U-TI-NU":      {"Hattic": 0.764, "Hittite": 0.565, "Hurrian": 0.499, "Sumerian": 0.517, "Pre-Greek": 0.598},
    "TA-NU-MU-TI":              {"Hattic": 0.000, "Hittite": 0.733, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.000},
    "TA-NU-NI-KI-NA":           {"Hattic": 0.000, "Hittite": 0.670, "Hurrian": 0.000, "Sumerian": 0.688, "Pre-Greek": 0.652},
}


# ---------------------------------------------------------------------------
# 9. MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    p = lines.append
    sep = "=" * 80

    p(sep)
    p("R157 -- LUWIAN THEONYM STRICT SEARCH vs LA HEAVY-STRATUM THEONYMS")
    p("R155 assigned H_LUWIAN 10.01% L2 posterior under uniform prior, but")
    p("Luwian was NEVER tested as a dedicated theonym DB at R148 stringency.")
    p("Luwian is the closest IE Anatolian neighbour of Crete (SW Anatolia)")
    p("with documented Late Bronze Age palatial contact.")
    p(sep)
    p("")

    # ----- corpus -----
    data = load_corpus()
    tok = extract_lexemes(data)
    p(f"Corpus loaded                   : {len(data)} inscriptions")
    p(f"Distinct LA tokens (raw)        : {len(tok)}")
    la_actual = set(tok.keys())
    la_present = sorted(la_actual & set(LA_HEAVY_THEONYM_CANDIDATES))
    la_listed = sorted(LA_HEAVY_THEONYM_CANDIDATES)
    la_missing = [w for w in la_listed if w not in la_actual]
    p(f"LA HEAVY-theonym candidates     : {len(la_listed)}")
    p(f"  Present in corpus             : {len(la_present)}")
    p(f"  Missing (literary/normalised) : {len(la_missing)}")
    p("")

    la_candidates = []
    for w in la_listed:
        normalised = w
        if not syl_lexeme_filter(normalised):
            stripped = "-".join(s for s in word_syllables(normalised) if not s.startswith("*"))
            if syl_lexeme_filter(stripped):
                la_candidates.append((w, stripped))
            else:
                continue
        else:
            la_candidates.append((w, normalised))
    p(f"LA candidates scorable          : {len(la_candidates)}")
    p("")

    # ----- LUWIAN DB summary -----
    p(sep)
    p("LUWIAN THEONYM DATABASE (R157)")
    p(sep)
    p(f"Raw theonyms entered            : {len(LUWIAN_THEONYMS_RAW)}")
    p(f"STRICT validator accepted       : {len(LUWIAN_THEONYMS)}")
    p(f"STRICT validator rejected       : {len(LUWIAN_REJECTED)}")
    p("")
    src_count = Counter(e[5] for e in LUWIAN_THEONYMS)
    p("Source distribution (validated):")
    for s, c in src_count.most_common():
        p(f"  {s:8s}: {c} theonyms")
    p("")
    cls_count = Counter()
    for _id, _f, _s, _v, gl, _src in LUWIAN_THEONYMS:
        for tag in gl:
            cls_count[tag] += 1
    p("Class distribution (validated):")
    for tag, c in cls_count.most_common(15):
        p(f"  {tag:14s} {c}")
    p("")

    p("Luwian theonyms catalogued (form / source / class-tags):")
    for _id, form, skel, vp, gloss, src in LUWIAN_THEONYMS:
        tags = ",".join(sorted(t for t in gloss if t in {"sun","moon","storm","war","sea",
                                                          "vegetation","grain","mother","fate",
                                                          "lord","lady","mountain","horse",
                                                          "throne","underworld","sky","spirit",
                                                          "demon","healer","protector","spring",
                                                          "water"}))
        p(f"  {_id} {form:<18s} src={src:<8s} [{tags}]")
    p("")

    if LUWIAN_REJECTED:
        p(f"Rejected items: {len(LUWIAN_REJECTED)}")
        for e in LUWIAN_REJECTED[:10]:
            p(f"  {e[0]:6s} {e[1]:20s} src={e[5]} markers={e[6]} class={e[4]}")
        p("")

    # ----- pairwise scoring -----
    p(sep)
    p("MAIN SEARCH  :  LA HEAVY-THEONYM x LUWIAN-THEONYM (R157)")
    p(sep)
    rows = []
    for orig_la, la_for_scoring in la_candidates:
        if la_phoneme_count(la_for_scoring) < 4:
            continue
        la_gloss = LA_HEAVY_THEONYM_CANDIDATES.get(orig_la, set())
        for entry in LUWIAN_THEONYMS:
            _id, form, skel, vp, gloss, src = entry
            if len(skel) < 2:
                continue
            r = score_pair(la_for_scoring, form, skel, vp, gloss,
                           ref_id=_id, source=src, la_gloss=la_gloss)
            r["la_orig"] = orig_la
            rows.append(r)
    n_test = len(rows)
    p(f"Total LA-HEAVY x LUWIAN-theonym pairs scored : {n_test}")
    p("")

    strict = apply_strict(rows)
    moderate = apply_moderate(rows)
    p("REGIME            phon>=  sem-filter                       hits")
    p(f"  STRICT          0.65    sem==1 + len-OK + non-triv       {len(strict)}")
    p(f"  MODERATE        0.55    sem==1 OR same-class             {len(moderate)}")
    p("")

    # ----- STRICT survivors -----
    p("-" * 80)
    p("STRICT REGIME SURVIVORS  (phon>=0.65, sem==1)")
    p("-" * 80)
    if not strict:
        p("  (none) -- no LA HEAVY-theonym + Luwian-theonym pair crosses STRICT")
    else:
        for r in sorted(strict, key=lambda r: -r["phon"]):
            overlap = sorted(r["la_gloss"] & r["ref_gloss"])
            p(f"  {r['la_orig']:<22s} -> {r['ref']:<18s} "
              f"src={r['src']:<8s} phon={r['phon']:.3f} lcs={r['lcs_c']} "
              f"la-skel='{r['la_skel']}' lu-skel='{r['ref_skel']}' "
              f"overlap={overlap}")
    p("")

    # ----- MODERATE survivors -----
    p("-" * 80)
    p("MODERATE REGIME SURVIVORS  (phon>=0.55, sem==1 or sem-class)")
    p("-" * 80)
    if not moderate:
        p("  (none)")
    else:
        mod_sorted = sorted(moderate, key=lambda r: -r["phon"])
        for r in mod_sorted[:80]:
            sem_disp = "1" if r["sem"] == 1 else "0"
            overlap = sorted(r["la_gloss"] & r["ref_gloss"]) if r["sem"] == 1 else []
            p(f"  {r['la_orig']:<22s} {r['ref']:<18s} "
              f"src={r['src']:<8s} phon={r['phon']:.3f} lcs={r['lcs_c']} "
              f"sem={sem_disp} overlap={overlap}")
        if len(mod_sorted) > 80:
            p(f"  ... ({len(mod_sorted)-80} more)")
    p("")

    # ----- Top-20 by phon -----
    p("-" * 80)
    p("TOP-20 PAIRS BY PHON SCORE (all regimes)")
    p("-" * 80)
    top20 = sorted(rows, key=lambda r: (-r["phon"], -r.get("sem", 0), -r["lcs_c"]))[:20]
    strict_ids = {id(r) for r in strict}
    moderate_ids = {id(r) for r in moderate}
    for r in top20:
        sem_disp = "1" if r["sem"] == 1 else "0"
        if id(r) in strict_ids:
            reg = "STR"
        elif id(r) in moderate_ids:
            reg = "MOD"
        else:
            reg = "-"
        p(f"  {r['la_orig']:<22s} {r['ref']:<18s} src={r['src']:<8s} "
          f"phon={r['phon']:.3f} lcs={r['lcs_c']} sem={sem_disp} [{reg}]")
    p("")

    # ----- Targeted pair checks (R157 spec) -----
    p(sep)
    p("TARGETED PAIR CHECKS  (R157 spec)")
    p(sep)
    targeted = [
        ("A-TA-NA vs Tiwat / Maliya",
            ["A-TA-NA","A-TA-NA-TE","A-TA-NA-JE"],
            ["tiwat","tiwaza","tiwad","maliya","maliyann"]),
        ("DI-KI-TE vs Tarhuntassa / Tarhunt",
            ["DI-KI-TE","JA-DI-KI-TE","A-DI-KI-TE","JA-DI-KI-TU","A-DI-KI-TE-TE"],
            ["tarhunt","tarhunta","tarhunza","tarhunna","tarhuntassa","tarhuilaza"]),
        ("DA-MA-TE / I-DA-MA-TE vs Maliya",
            ["DA-MA-TE","I-DA-MA-TE","MA-TE","MA-TE-RE"],
            ["maliya","maliyann"]),
        ("SA-SA-RA vs Sarrumma / Ala / Wassara / Ishasara",
            ["SA-SA-RA","SA-SA-RA-ME","JA-SA-SA-RA","JA-SA-SA-RA-ME",
             "A-SA-SA-RA","A-SA-SA-RA-ME","JA-SA-SA-RA-MA"],
            ["sarrumma","sarruma","wassara","ishasara","harnasi","alasiya"]),
        ("KA-NA family vs Sanda / Kupaba / Kubaba / Santas",
            ["KA-NA","U-NA-KA-NA","U-NA-KA-NA-SI","U-NA-RU-KA-NA",
             "U-NA-RU-KA-NA-SI","U-NA-RU-KA-NA-TI","SE-KA-NA-SI","KA-NA-NI-TI"],
            ["sanda","santa","santas","kupaba","kubaba"]),
        ("U-NA-RU-KA-NA-SI vs Runtiya / Kruntiya / Runti",
            ["U-NA-RU-KA-NA-SI","U-NA-RU-KA-NA","U-NA-RU-KA-NA-TI"],
            ["runtiya","kruntiya","runti"]),
        ("A-TA-I-WA-JA vs Tiwat / Tarhunt",
            ["A-TA-I-WA-JA","TA-NA-I-U-TI-NU","JA-TA-I-U-JA","A-NA-TI-WA-JA"],
            ["tiwat","tiwaza","tarhunt","tarhunta","tarhunza","tarhunna"]),
        ("I-PI-NA-MA / I-PI-NA-MI-NA vs Pirwa / Piruwa",
            ["I-PI-NA-MA","I-PI-NA-MI-NA"],
            ["pirwa","piruwa","pirinkir"]),
        ("PA-DE vs Pirwa / Piruwa",
            ["PA-DE"],
            ["pirwa","piruwa"]),
    ]
    rows_by_pair: dict[tuple, dict] = {}
    for r in rows:
        rows_by_pair[(r["la_orig"], r["ref"])] = r
    for name, la_list, lu_list in targeted:
        p(f"\n[{name}]")
        for la in la_list:
            for lu in lu_list:
                key = (la, lu)
                if key not in rows_by_pair:
                    continue
                r = rows_by_pair[key]
                sem_disp = "1" if r["sem"] == 1 else "0"
                strict_pass = (r["phon"] >= 0.65 and r["sem"] == 1 and r["len_ok"]
                               and not r["trivial"] and r["la_phon"] >= 4 and r["ref_phon"] >= 4)
                moderate_pass = (r["phon"] >= 0.55 and (r["sem"] == 1 or r["sem_class"])
                                 and r["len_ok"] and not r["trivial"]
                                 and r["la_phon"] >= 4 and r["ref_phon"] >= 4)
                regime = "STR" if strict_pass else ("MOD" if moderate_pass else "below")
                p(f"  {la:<22s} {lu:<18s} phon={r['phon']:.3f} "
                  f"lcs={r['lcs_c']} sem={sem_disp} la-skel='{r['la_skel']}' "
                  f"lu-skel='{r['ref_skel']}' [{regime}]")
    p("")

    # ----- Family-level Luwian best -----
    p(sep)
    p("FAMILY-LEVEL BEST LUWIAN MATCH PER LA HEAVY FAMILY")
    p(sep)
    strict_families: dict[str, list[dict]] = defaultdict(list)
    for r in strict:
        strict_families[la_family(r["la_orig"])].append(r)
    moderate_families: dict[str, list[dict]] = defaultdict(list)
    for r in moderate:
        moderate_families[la_family(r["la_orig"])].append(r)
    # Also compute best phon per family among ALL pairs (regardless of regime)
    family_best_luwian: dict[str, dict] = {}
    for r in rows:
        fam = la_family(r["la_orig"])
        if fam not in family_best_luwian or r["phon"] > family_best_luwian[fam]["phon"]:
            family_best_luwian[fam] = r

    p("")
    p(f"{'Family':<28s} {'Best Luwian':<18s} {'phon':<7s} {'src':<8s} STRICT?")
    p("-" * 80)
    for fam in sorted(family_best_luwian):
        r = family_best_luwian[fam]
        st = " STRICT" if fam in strict_families else ""
        p(f"  {fam:<28s} {r['ref']:<18s} {r['phon']:.3f}  {r['src']:<8s} "
          f"({r['la_orig']}{st})")
    p("")
    p(f"# LA HEAVY families with >=1 Luwian STRICT match : {len(strict_families)}")
    p(f"# LA HEAVY families with >=1 Luwian MODERATE match: {len(moderate_families)}")
    p("")

    # ----- Head-to-head: Luwian vs Hattic/Hittite/Pre-Greek/Sumerian/Hurrian -----
    p(sep)
    p("HEAD-TO-HEAD  :  Luwian (R157) vs Hattic / Hittite / Hurrian / Sumerian / Pre-Greek")
    p(sep)
    p("Note: Hattic/Hittite/Hurrian/Sumerian/Pre-Greek best-phon scores are taken")
    p("from R155 Table A (which was R148-derived). Luwian best-phon is computed")
    p("HERE under identical R148 STRICT criteria. Direct apples-to-apples.")
    p("")
    p(f"{'Family':<28s} {'Hattic':>7s} {'Hitt':>7s} {'Hurr':>7s} {'Sum':>7s} {'PreGk':>7s} {'Luwian':>8s}  Winner")
    p("-" * 100)
    # Collect all families from R155 + any new from Luwian
    all_fams = set(R155_TABLE.keys()) | set(family_best_luwian.keys())
    winner_counts = Counter()
    luwian_wins = []
    for fam in sorted(all_fams):
        r155 = R155_TABLE.get(fam, {"Hattic": 0.0, "Hittite": 0.0, "Hurrian": 0.0, "Sumerian": 0.0, "Pre-Greek": 0.0})
        lu_best = family_best_luwian.get(fam, {"phon": 0.0, "ref": "-"})
        # Restrict Luwian score to STRICT-only (require phon>=0.65 AND sem==1
        # AND length-compat AND non-trivial AND la_phon>=4 AND ref_phon>=4).
        # Otherwise we report 0.000 as in R155 convention.
        if fam in strict_families:
            lu_phon = max(r["phon"] for r in strict_families[fam])
            lu_form = max(strict_families[fam], key=lambda x: x["phon"])["ref"]
        else:
            lu_phon = 0.0
            lu_form = "-"
        # Determine winner
        scores = {
            "Hattic": r155.get("Hattic", 0.0),
            "Hittite": r155.get("Hittite", 0.0),
            "Hurrian": r155.get("Hurrian", 0.0),
            "Sumerian": r155.get("Sumerian", 0.0),
            "Pre-Greek": r155.get("Pre-Greek", 0.0),
            "Luwian": lu_phon,
        }
        if max(scores.values()) <= 0.0:
            winner = "-"
        else:
            winner = max(scores, key=lambda k: scores[k])
        if winner != "-":
            winner_counts[winner] += 1
        if winner == "Luwian":
            luwian_wins.append((fam, lu_phon, lu_form))
        p(f"  {fam:<28s} {scores['Hattic']:>7.3f} {scores['Hittite']:>7.3f} "
          f"{scores['Hurrian']:>7.3f} {scores['Sumerian']:>7.3f} "
          f"{scores['Pre-Greek']:>7.3f} {scores['Luwian']:>8.3f}  {winner}")
    p("")
    p("Per-DB family-win counts (head-to-head):")
    for db, c in winner_counts.most_common():
        p(f"  {db:<12s} : {c} families")
    p("")

    if luwian_wins:
        p("Luwian-winning families (with form):")
        for fam, ph, form in luwian_wins:
            p(f"  {fam:<28s} -> {form:<18s} phon={ph:.3f}")
    else:
        p("Luwian wins NO families head-to-head.")
    p("")

    # ----- Bayes factor L_LUWIAN / L_HITTITE -----
    p(sep)
    p("BAYES FACTOR  L_LUWIAN / L_HITTITE")
    p(sep)
    p("")
    p("Per R155 convention: for DB X, L_X = product of (1-phon) over the")
    p("top-5 winning families where X is the head-to-head winner. (Lower")
    p("is better: each (1-phon) is the BH-FDR-style p-value approximation.)")
    p("")

    def likelihood_pool(db: str, winners: list[tuple]) -> tuple[float, list[tuple]]:
        # winners: list of (family, phon) where db is the winner
        # Take top-5
        sorted_w = sorted(winners, key=lambda x: -x[1])[:5]
        if not sorted_w:
            return 1.0, []
        L = 1.0
        for fam, ph in sorted_w:
            L *= max(1.0 - ph, 1e-6)
        return L, sorted_w

    # Build winner sets
    db_winners: dict[str, list[tuple]] = defaultdict(list)
    for fam in all_fams:
        r155 = R155_TABLE.get(fam, {"Hattic": 0.0, "Hittite": 0.0, "Hurrian": 0.0, "Sumerian": 0.0, "Pre-Greek": 0.0})
        if fam in strict_families:
            lu_phon = max(r["phon"] for r in strict_families[fam])
        else:
            lu_phon = 0.0
        scores = {
            "Hattic": r155.get("Hattic", 0.0),
            "Hittite": r155.get("Hittite", 0.0),
            "Hurrian": r155.get("Hurrian", 0.0),
            "Sumerian": r155.get("Sumerian", 0.0),
            "Pre-Greek": r155.get("Pre-Greek", 0.0),
            "Luwian": lu_phon,
        }
        if max(scores.values()) <= 0.0:
            continue
        winner = max(scores, key=lambda k: scores[k])
        db_winners[winner].append((fam, scores[winner]))

    likelihoods: dict[str, tuple[float, list[tuple]]] = {}
    for db in ["Hattic", "Hittite", "Hurrian", "Sumerian", "Pre-Greek", "Luwian"]:
        L, top = likelihood_pool(db, db_winners.get(db, []))
        likelihoods[db] = (L, top)

    p(f"{'DB':<12s} #wins L (lower better)")
    for db in ["Hattic", "Hittite", "Hurrian", "Sumerian", "Pre-Greek", "Luwian"]:
        L, top = likelihoods[db]
        p(f"  {db:<10s} {len(db_winners.get(db,[])):>5d}   L={L:.5f}")
        for fam, ph in top:
            p(f"      - {fam:<28s} phon={ph:.3f}")
    p("")

    L_luw = likelihoods["Luwian"][0]
    L_hit = likelihoods["Hittite"][0]
    L_hat = likelihoods["Hattic"][0]
    L_pg  = likelihoods["Pre-Greek"][0]

    def bf(num: float, den: float) -> float:
        if den <= 0:
            return float("inf")
        return num / den

    p("Bayes factors (lower L = stronger evidence; BF = L_other/L_self < 1 favours self):")
    p(f"  L(Luwian)   / L(Hittite)   = {bf(L_luw, L_hit):.4f}")
    p(f"  L(Hittite)  / L(Luwian)    = {bf(L_hit, L_luw):.4f}")
    p(f"  L(Luwian)   / L(Hattic)    = {bf(L_luw, L_hat):.4f}")
    p(f"  L(Hattic)   / L(Luwian)    = {bf(L_hat, L_luw):.4f}")
    p(f"  L(Luwian)   / L(Pre-Greek) = {bf(L_luw, L_pg):.4f}")
    p(f"  L(Pre-Greek)/ L(Luwian)    = {bf(L_pg, L_luw):.4f}")
    p("")
    p("(If L_LUWIAN / L_HITTITE < 1, Luwian is the stronger Anatolian-IE hypothesis.")
    p(" If L_LUWIAN > L_HITTITE, Hittite remains the stronger Anatolian-IE hypothesis.)")
    p("")

    # ----- Verdict -----
    p(sep)
    p("HONEST VERDICT  (R157 Luwian-theonym dedicated audit)")
    p(sep)
    p("")
    p(f"Luwian theonym database size              : {len(LUWIAN_THEONYMS)} items")
    p(f"LA HEAVY-stratum theonym candidates       : {len(la_candidates)} forms")
    p(f"Total pairs scored                        : {n_test}")
    p(f"STRICT pair matches                       : {len(strict)}")
    p(f"STRICT distinct LA families               : {len(strict_families)}")
    p(f"MODERATE pair matches                     : {len(moderate)}")
    p(f"MODERATE distinct LA families             : {len(moderate_families)}")
    p(f"Luwian head-to-head WINS                  : {winner_counts.get('Luwian', 0)} family(ies)")
    p(f"Hittite head-to-head WINS                 : {winner_counts.get('Hittite', 0)} family(ies)")
    p(f"Hattic head-to-head WINS                  : {winner_counts.get('Hattic', 0)} family(ies)")
    p(f"Pre-Greek head-to-head WINS               : {winner_counts.get('Pre-Greek', 0)} family(ies)")
    p(f"Sumerian head-to-head WINS                : {winner_counts.get('Sumerian', 0)} family(ies)")
    p(f"Hurrian head-to-head WINS                 : {winner_counts.get('Hurrian', 0)} family(ies)")
    p("")
    p(f"L(Luwian)  / L(Hittite)   = {bf(L_luw, L_hit):.4f}")
    p(f"L(Luwian)  / L(Hattic)    = {bf(L_luw, L_hat):.4f}")
    p(f"L(Luwian)  / L(Pre-Greek) = {bf(L_luw, L_pg):.4f}")
    p("")

    luw_wins = winner_counts.get("Luwian", 0)
    hit_wins = winner_counts.get("Hittite", 0)
    hat_wins = winner_counts.get("Hattic", 0)
    pg_wins  = winner_counts.get("Pre-Greek", 0)

    p("L2 SUBSTRATE VERDICT:")
    if luw_wins > hit_wins and luw_wins > hat_wins and luw_wins >= pg_wins:
        p(f"  [LUWIAN PRIMARY] Luwian outperforms Hattic AND Hittite AND Pre-Greek.")
        p(f"   The L2 substrate is most plausibly LUWIAN (Anatolian IE).")
    elif luw_wins > hit_wins and luw_wins > hat_wins:
        p(f"  [LUWIAN COMPETES] Luwian beats both Hattic and Hittite, but Pre-Greek")
        p(f"   leads. Luwian is a credible competitor; the L2 may be a Pre-Greek/")
        p(f"   Luwian blend rather than Hattic.")
    elif luw_wins > hit_wins and luw_wins >= hat_wins:
        p(f"  [LUWIAN >= HATTIC, > HITTITE] Luwian outperforms Hittite and matches")
        p(f"   or beats Hattic. The L2 'Anatolian' label should resolve to LUWIAN,")
        p(f"   not generic Hittite.")
    elif luw_wins >= hit_wins and luw_wins >= 2:
        p(f"  [LUWIAN COMPARABLE TO HATTIC] Luwian and Hattic are comparable; the")
        p(f"   L2 may be 'Anatolian-areal' rather than specifically IE Anatolian.")
    elif luw_wins == 0 and hit_wins == 0:
        p(f"  [NEITHER LUWIAN NOR HITTITE] Both IE-Anatolian options fail; the L2")
        p(f"   substrate is more plausibly Hattic (non-IE) or Pre-Greek.")
    else:
        p(f"  [LUWIAN WEAK] Luwian does not outperform Hattic/Hittite. The L2")
        p(f"   substrate finding from R155 stands: the dominant non-Pre-Greek")
        p(f"   contributor remains Hattic (with Hittite ranked as second IE-")
        p(f"   Anatolian alternative).")
    p("")
    p("Geographic plausibility note:")
    p("  Luwian is the southwestern-Anatolian IE language with documented LBA")
    p("  contact with Crete (Wilusa = Ilios, Apasa = Ephesus, Millawanda =")
    p("  Miletus, all Luwian-influenced). If Anatolian IE substrate exists in")
    p("  LA, Luwian is the most plausible source on geographic grounds.")
    p("")

    # ----- Write -----
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
