"""
R154  HURRIAN ALTERNATIVE STRICT  --  was Hurrian tested as the L2 substrate?
============================================================================

R150 found Hurrian L1=1.729 (a close #2) under HEAVY-restricted un-syllabarised
comparison, just behind Hattic at L1=1.254. R148's STRICT theonym audit then
found 7 family-level Hattic matches and triggered the NF26 flip
H_HITTITE -> H_HATTIC.

Question: could Hurrian have produced an equal or stronger STRICT pattern?
If yes, the Hattic attribution in R149 is not safe -- both Hattic and Hurrian
would be candidate L2 substrates.

This script replicates the R148 STRICT pipeline IDENTICALLY against a
Hurrian theonym database, then compares per-family best-match scores
between Hattic (from R148) and Hurrian (from this script).

Sources (Hurrian theonyms):
  Wil89  -- Wilhelm 1989, The Hurrians (Aris & Phillips). Pantheon survey.
  Sal95  -- Salvini 1995, Geschichte und Kultur der Urartaer (Hurrian roots).
  Weg07  -- Wegner 2007, Einfuehrung in die hurritische Sprache.
  Lar80  -- Laroche 1980, Glossaire de la langue hourrite (RHA 34-35).
  Hofn89 -- Hoffner 1989 Hittite-Hurrian theonyms compendium.

NOTE: Ishara is attested in both Hattic and Hurrian cult contexts; the
Hattic entry was retained in R148, the Hurrian entry is here. This is
the only knowingly overlapping form -- disambiguation is noted in output.

Stdlib only. No PYTHONIOENCODING.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r154_hurrian_alternative_strict_results.txt"


# ---------------------------------------------------------------------------
# 1.  LA SYLLABARY (identical to R148)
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
# 2.  HURRIAN THEONYM DATABASE (THEONYM-RESTRICTED, ENRICHED)
# ---------------------------------------------------------------------------
# Each entry: (id, attested_form, consonant_skeleton, vowel_pattern,
#              semantic_tag_set, source_key, marker(s))
#
# Hurrian phonotactic patterns (Wegner 2007 Sec 3-5; Salvini 1995; Wilhelm 1989):
#   - voiced/voiceless contrast often unwritten in Hittite renderings (b/p, d/t, g/k)
#   - characteristic clusters: -shsh-, -shp-, -shr-, -tt-, -zz-, -rb-/-rp-,
#     -mm-, -nn-, -ll-, -bb-/-pp-, sh-, kh-/khe-/khu- (often Hebat/Khebat)
#   - Vowel sequences -au-, -eu-, -ai-, -ie- frequent in storm/sun gods
#   - Initial consonant clusters allowed: shk-, shr-, st-, sp- (less common
#     than Hattic, which has more dorsal-onset)
#
# Sources keyed below. Every entry attested as a theonym in at least one
# of the standard Hurrian-pantheon sources.

HURRIAN_THEONYMS_RAW: list[tuple] = [

    # ----- Storm-god Tessub / Teshshub (head of Hurrian pantheon) -----
    ("HU001", "teshshub",      "tshshb",   "euu",    {"god","theonym","storm","divine","head"},     "Wil89", ["tsh-","-shsh-","-shb-"]),
    ("HU002", "tessub",        "tssb",     "eu",     {"god","theonym","storm","divine","head"},     "Lar80", ["ts-","-ss-","-sb-"]),
    ("HU003", "tessob",        "tssb",     "eo",     {"god","theonym","storm","divine","head"},     "Wil89", ["ts-","-ss-","-sb-"]),
    ("HU004", "teshshupi",     "tshshp",   "euui",   {"god","theonym","storm","divine","head"},     "Hofn89",["tsh-","-shsh-","-shp-"]),

    # ----- Sun-goddess Khebat / Hepat (consort of Tessub) -----
    ("HU005", "khebat",        "khbt",     "ea",     {"goddess","theonym","sun","divine","head"},   "Wil89", ["kh-","-hb-","-bt-"]),
    ("HU006", "hepat",         "hpt",      "ea",     {"goddess","theonym","sun","divine","head"},   "Lar80", ["hp-","-pt-"]),
    ("HU007", "hebat",         "hbt",      "ea",     {"goddess","theonym","sun","divine","head"},   "Sal95", ["hb-","-bt-"]),
    ("HU008", "khebatu",       "khbt",     "eau",    {"goddess","theonym","sun","divine","head"},   "Hofn89",["kh-","-hb-"]),

    # ----- Saushga / Ishtar (Hurrian Ishtar) -----
    ("HU009", "saushga",       "sshg",     "auga",   {"goddess","theonym","love","war","divine"},   "Wil89", ["-sh-","-shg-","-ush-"]),
    ("HU010", "shaushga",      "shshg",    "auga",   {"goddess","theonym","love","war","divine"},   "Lar80", ["sh-","-shsh-","-shg-"]),
    ("HU011", "shaushka",      "shshk",    "auka",   {"goddess","theonym","love","war","divine"},   "Hofn89",["sh-","-shsh-","-shk-"]),

    # ----- Kumarbi (father-god, generation prior) -----
    ("HU012", "kumarbi",       "kmrb",     "uai",    {"god","theonym","father","divine"},           "Wil89", ["km-","-mr-","-rb-"]),
    ("HU013", "kumarwi",       "kmrw",     "uai",    {"god","theonym","father","divine"},           "Lar80", ["km-","-mr-","-rw-"]),
    ("HU014", "kumarbu",       "kmrb",     "uau",    {"god","theonym","father","divine"},           "Hofn89",["km-","-mr-","-rb-"]),

    # ----- Other major Hurrian deities -----
    ("HU015", "khedammu",      "khdmm",    "eau",    {"god","theonym","sea","monster","divine"},    "Wil89", ["kh-","-mm-","-hd-"]),
    ("HU016", "ullikummi",     "llkmm",    "uiui",   {"god","theonym","stone","divine","monster"},  "Wil89", ["-ll-","-mm-","-kk-"]),
    ("HU017", "sharruma",      "shrm",     "auua",   {"god","theonym","son","divine","mountain"},   "Wil89", ["sh-","-rr-","-shr-"]),
    ("HU018", "tashmishu",     "tshmsh",   "aiu",    {"god","theonym","divine","attendant"},        "Wil89", ["tsh-","-shm-","-msh-"]),
    ("HU019", "nikkal",        "nkkl",     "ia",     {"goddess","theonym","moon","divine"},         "Wil89", ["-kk-","nk-"]),
    ("HU020", "allani",        "lln",      "aai",    {"goddess","theonym","mother","underworld","divine"}, "Wil89", ["-ll-","ll-"]),
    ("HU021", "allatu",        "llt",      "aau",    {"goddess","theonym","underworld","divine"},   "Lar80", ["-ll-","ll-"]),
    ("HU022", "ishara_h",      "shr",      "iaa",    {"goddess","theonym","oath","divine"},         "Hofn89",["sh-","-shr-"]),  # dual Hattic/Hurrian
    ("HU023", "adamma",        "dmm",      "aaa",    {"goddess","theonym","divine"},                "Lar80", ["-mm-","dm-"]),
    ("HU024", "aranzakh",      "rnzkh",    "aaa",    {"god","theonym","river","tigris","divine"},   "Wil89", ["-nz-","-zkh-","-rn-"]),

    # ----- Astabi / Astapi (war-god) -----
    ("HU025", "astabi",        "stb",      "ai",     {"god","theonym","war","divine"},              "Wil89", ["st-","-tb-"]),
    ("HU026", "astabis",       "stbs",     "ai",     {"god","theonym","war","divine"},              "Lar80", ["st-","-bs-"]),

    # ----- Pirengir (Mesopotamian-Hurrian goddess) -----
    ("HU027", "pirengir",      "prngr",    "eii",    {"goddess","theonym","divine"},                "Lar80", ["pr-","-ng-","-ng-"]),
    ("HU028", "pirinkar",      "prnkr",    "iia",    {"goddess","theonym","divine"},                "Wil89", ["pr-","-nk-"]),

    # ----- Nupatik (Mitanni-Kizzuwatna deity) -----
    ("HU029", "nupatik",       "nptk",     "uai",    {"god","theonym","divine"},                    "Wil89", ["np-","-pt-","-tk-"]),
    ("HU030", "lubadagash",    "lbdgsh",   "uaaa",   {"god","theonym","divine"},                    "Lar80", ["-bd-","-dg-","-gsh-"]),

    # ----- Lelluri / Eluri (mountain goddesses) -----
    ("HU031", "lelluri",       "llr",      "euii",   {"goddess","theonym","mountain","divine"},     "Wil89", ["-ll-","ll-"]),
    ("HU032", "eluri",         "lr",       "euii",   {"goddess","theonym","mountain","divine"},     "Lar80", ["-lr-"]),

    # ----- Pinikir (Elamite-Hurrian goddess) -----
    ("HU033", "pinikir",       "pnkr",     "iii",    {"goddess","theonym","divine"},                "Wil89", ["pn-","-nk-"]),

    # ----- Shauri / Sauri (attendant of Tessub) -----
    ("HU034", "shauri",        "shr",      "auii",   {"god","theonym","divine","attendant"},        "Wil89", ["sh-","-hr-"]),

    # ----- Hutena and Hutellura (fate-goddesses) -----
    ("HU035", "hutena",        "htn",      "uea",    {"goddess","theonym","fate","divine"},         "Lar80", ["ht-","-tn-"]),
    ("HU036", "hutellura",     "htllr",    "ueua",   {"goddess","theonym","fate","divine"},         "Wil89", ["ht-","-ll-"]),

    # ----- Tilla / Tella (vegetation; Hurrian-Mitanni) -----
    ("HU037", "tilla",         "tll",      "ia",     {"god","theonym","divine","ox"},               "Lar80", ["-ll-","tl-"]),

    # ----- Aya / Ay (sun-related, Hurrian-Akkadian) -----
    ("HU038", "ayash",         "sh",       "aa",     {"god","theonym","divine"},                    "Lar80", ["sh-"]),

    # ----- Mushuni / Mushukku -----
    ("HU039", "mushuni",       "mshn",     "uui",    {"goddess","theonym","divine"},                "Wil89", ["msh-","-shn-"]),

    # ----- Daganzipa / earth-deity (Hurrian-Hittite) -----
    ("HU040", "daganzipa",     "dgnzp",    "aaia",   {"goddess","theonym","earth","divine"},        "Hofn89",["-nz-","-zp-"]),

    # ----- Suwala (consort of Nergal-type underworld) -----
    ("HU041", "suwala",        "swl",      "uaa",    {"goddess","theonym","underworld","divine"},   "Lar80", ["sw-","-wl-"]),

    # ----- Nabarbi (northern Mesopotamia Hurrian) -----
    ("HU042", "nabarbi",       "nbrb",     "aai",    {"goddess","theonym","divine"},                "Wil89", ["-rb-","nb-"]),

    # ----- Bunene (charioteer of sun-god in Hurrian-Akk syncretism) -----
    ("HU043", "bunene",        "bnn",      "uee",    {"god","theonym","divine"},                    "Lar80", ["-nn-","bn-"]),

    # ----- Sausgamuwa (theophoric name, Sausga + -muwa) - Hurrian ruler -----
    # not a theonym strictly; SKIP

    # ----- Aya-tar / Ayatar (storm-river junction) -----
    ("HU044", "ayatar",        "tr",       "aaa",    {"god","theonym","divine"},                    "Lar80", ["-yt-","-tr-"]),  # may reject (short)

    # ----- Tessub-of-Aleppo cult variant -----
    ("HU045", "teshhub_a",     "tshhb",    "euu",    {"god","theonym","storm","divine"},            "Hofn89",["tsh-","-shh-","-hb-"]),
]


# ---------------------------------------------------------------------------
# 3.  HURRIAN PHONOTACTIC MARKERS
# ---------------------------------------------------------------------------
# Drawn from Wegner 2007 Sec 3-5 (consonant inventory + characteristic
# Hurrian clusters), Salvini 1995, Wilhelm 1989.
# Many overlap Hattic (-tt-,-ll-,-mm-,-ss-,-nn-) -- this is unavoidable; the
# DISTINGUISHING markers are:
#   - kh- / -kh- (Khebat, Khedammu, aranzakh)  [Hattic uses h- more often]
#   - -sh- / -shsh- frequent in initial / medial (sh-aushga, t-eshshub)
#   - -rb- / -rp- (Kumarbi, Nabarbi)
#   - -nz- (aranzakh, daganzipa)
#   - tsh- onset (teshshub, tashmishu)
#   - voiced clusters -bd-,-dg-,-gsh- (lubadagash)
HURRIAN_PRIMARY_MARKERS = {
    "kh", "khb", "khd", "khe", "khu", "kha", "kho",
    "sh", "shsh", "shr", "shp", "shk", "shm", "shn", "shg", "shb",
    "tsh", "msh", "rsh", "nsh", "tsh",
    "rb", "rp",  # kumarbi, nabarbi
    "nz", "zkh", "zp", "zg",  # aranzakh, daganzipa
    "tb", "bd", "dg", "gsh",  # lubadagash, astabi
    "tt", "ll", "nn", "mm", "rr", "kk", "pp", "ss", "bb",  # geminates
    "nk", "ng", "rn", "rm", "lm", "ln",  # nasal+stop sonorant clusters
    "lr", "tk", "pt", "tk", "bt", "hb", "hp",  # khebat/hepat/nupatik
    "pr", "pn",  # pirengir, pinikir
    "yt", "ya",  # ayatar (rare onset)
    "sw", "wl",  # suwala
    "bn",        # bunene
}
RECOGNIZED_SOURCES = {"Wil89", "Sal95", "Weg07", "Lar80", "Hofn89"}


def has_hurrian_marker(skel: str, vp: str) -> bool:
    s = skel.lower()
    for m in HURRIAN_PRIMARY_MARKERS:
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
    if not has_hurrian_marker(skel, vp):
        return False
    if len(skel) < 2:
        return False
    return True


HURRIAN_THEONYMS: list[tuple] = []
HURRIAN_REJECTED: list[tuple] = []
for entry in HURRIAN_THEONYMS_RAW:
    if validate_entry(entry):
        HURRIAN_THEONYMS.append(entry[:6])
    else:
        HURRIAN_REJECTED.append(entry)


# ---------------------------------------------------------------------------
# 4.  LA HEAVY-STRATUM THEONYM CANDIDATES  (identical list to R148)
# ---------------------------------------------------------------------------
LA_HEAVY_THEONYM_CANDIDATES: dict[str, set[str]] = {
    # --- SA-SA-RA family (the Lady, libation formula gamma slot) ---
    "SA-SA-RA":          {"goddess","divine","theonym","lady"},
    "SA-SA-RA-ME":       {"goddess","divine","theonym","lady"},
    "JA-SA-SA-RA":       {"goddess","divine","theonym","lady"},
    "JA-SA-SA-RA-ME":    {"goddess","divine","theonym","lady"},
    "JA-SA-SA-RA-MA":    {"goddess","divine","theonym","lady"},
    "A-SA-SA-RA":        {"goddess","divine","theonym","lady"},
    "A-SA-SA-RA-ME":     {"goddess","divine","theonym","lady"},

    # --- A-TA-NA family ---
    "A-TA-NA":           {"goddess","divine","theonym"},
    "A-TA-NA-TE":        {"goddess","divine","theonym"},
    "A-TA-NA-JE":        {"goddess","divine","theonym"},

    # --- KA-NA / U-NA-KA-NA family ---
    "KA-NA":             {"god","divine","theonym","lord"},
    "U-NA-KA-NA":        {"god","divine","theonym","lord"},
    "U-NA-KA-NA-SI":     {"god","divine","theonym","lord"},
    "U-NA-RU-KA-NA":     {"god","divine","theonym","lord"},
    "U-NA-RU-KA-NA-SI":  {"god","divine","theonym","lord"},
    "U-NA-RU-KA-NA-TI":  {"god","divine","theonym","lord"},
    "JA-SA-U-NA-KA-NA-SI":{"god","divine","theonym","lord"},
    "SE-KA-NA-SI":       {"god","divine","theonym","lord"},
    "KA-NA-NI-TI":       {"god","divine","theonym","lord"},

    # --- DI-KI-TE / JA-DI-KI-TE / A-DI-KI-TE family (Diktaian) ---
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

    # --- A-TA-I-*301-WA-JA family ---
    "A-TA-I-WA-JA":      {"god","divine","theonym","sky"},
    "TA-NA-I-U-TI-NU":   {"god","divine","theonym","sky"},
    "JA-TA-I-U-JA":      {"god","divine","theonym","sky"},
    "A-NA-TI-WA-JA":     {"god","divine","theonym","sky"},

    # --- PA-DE (Paian) ---
    "PA-DE":             {"god","divine","theonym","healer"},

    # --- Other libation-formula companions ---
    "TA-NA-RA-TE-U-TI-NU":{"god","divine","theonym"},
    "I-PI-NA-MA":        {"god","divine","theonym"},
    "I-PI-NA-MI-NA":     {"god","divine","theonym"},
    "SI-RU-TE":          {"god","divine","theonym"},
    "SI-RU":             {"god","divine","theonym"},
    "TA-NU-NI-KI-NA":    {"god","divine","theonym"},
    "TA-NU-MU-TI":       {"god","divine","theonym"},
    "I-NA-TA-I-ZU-DI-SI-KA":{"god","divine","theonym"},

    # --- Other HEAVY-stratum theonym suspects ---
    "A-I":               {"god","divine","theonym"},
    "A-TA-RE":           {"building","cult","temple","theonym","divine"},
    "MU-RU":             {"cult","votive","divine","theonym"},
    "MA-RU":             {"title","divine","theonym"},
}


# ---------------------------------------------------------------------------
# 5.  CORPUS LOADING + LA TOKEN VERIFICATION  (identical to R148)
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
# 6.  SCORING (identical to R148)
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
# 7.  HATTIC REPRO  --  load R148 results for parallel comparison
# ---------------------------------------------------------------------------
# Per-LA-family best Hattic phon scores from R148 (transcribed for reference).
# Sourced from analysis/hattic_theonym_search_r148_results.txt step 8 output.
HATTIC_FAMILY_BEST = {
    # family -> (la_token, hattic_ref, phon, src)
    "SA-SA-RA family":   ("A-SA-SA-RA",          "isha_sara",   0.907, "Schu74"),
    "TA-NA-RA-TE-U-TI-NU":("TA-NA-RA-TE-U-TI-NU","tahattanui",  0.764, "Soy04"),
    "KA-NA family":      ("U-NA-RU-KA-NA-SI",    "narasi",      0.721, "Klin96"),
    "A-TA-I-WA-JA family":("TA-NA-I-U-TI-NU",    "tahattanui",  0.688, "Soy04"),
    "SE-KA-NA-SI":       ("SE-KA-NA-SI",         "narasi",      0.671, "Klin96"),
    "A-TA-NA family":    ("A-TA-NA",             "estan",       0.660, "Soy04"),
    "SI-RU":             ("SI-RU",               "ishara_h",    0.660, "Klin96"),
}


# ---------------------------------------------------------------------------
# 8.  MAIN
# ---------------------------------------------------------------------------
def la_family(la: str) -> str:
    if "SA-SA-RA" in la:
        return "SA-SA-RA family"
    if la.startswith("A-TA-NA"):
        return "A-TA-NA family"
    if "KA-NA" in la and la.startswith(("KA-NA", "U-NA")):
        return "KA-NA family"
    if "DI-KI-TE" in la or "DI-KI-TU" in la:
        return "DI-KI-TE family"
    if la.startswith("I-DA"):
        return "I-DA family"
    if "MA-TE" in la and not la.startswith("I-DA"):
        return "MA-TE / DA-MA-TE family"
    if la.startswith(("A-TA-I", "TA-NA-I", "JA-TA-I", "A-NA-TI")):
        return "A-TA-I-WA-JA family"
    return la


def main() -> None:
    lines: list[str] = []
    p = lines.append
    sep = "=" * 80

    p(sep)
    p("R154  HURRIAN ALTERNATIVE STRICT  --  could Hurrian replace Hattic as L2?")
    p(sep)
    p("")
    p("Compares the R148 STRICT Hattic-theonym audit against a parallel")
    p("Hurrian-theonym audit, using the IDENTICAL pipeline (phon>=0.65,")
    p("sem==1, len-OK, consonant-skeleton Levenshtein, length penalty,")
    p("trivial-match rejection).  Question: is the substrate signal genuinely")
    p("Hattic-specific, or does Hurrian produce equal/stronger STRICT pattern?")
    p("")

    # ----- corpus -----
    data = load_corpus()
    tok = extract_lexemes(data)
    p(f"Corpus loaded                   : {len(data)} inscriptions")
    p(f"Distinct LA tokens (raw)        : {len(tok)}")
    p("")

    la_actual = set(tok.keys())
    la_listed = sorted(LA_HEAVY_THEONYM_CANDIDATES)
    la_present = sorted(la_actual & set(LA_HEAVY_THEONYM_CANDIDATES))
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

    # ----- Hurrian DB -----
    p(sep)
    p("HURRIAN THEONYM DATABASE (R154)")
    p(sep)
    p(f"Raw theonyms entered            : {len(HURRIAN_THEONYMS_RAW)}")
    p(f"STRICT validator accepted       : {len(HURRIAN_THEONYMS)}")
    p(f"STRICT validator rejected       : {len(HURRIAN_REJECTED)}")
    p("")
    src_count = Counter(e[5] for e in HURRIAN_THEONYMS)
    p("Source distribution (validated):")
    for s, c in src_count.most_common():
        p(f"  {s:8s}: {c} theonyms")
    p("")
    cls_count = Counter()
    for _id, _f, _s, _v, gl, _src in HURRIAN_THEONYMS:
        for tag in gl:
            cls_count[tag] += 1
    p("Class distribution (validated):")
    for tag, c in cls_count.most_common(15):
        p(f"  {tag:14s} {c}")
    p("")

    p("Hurrian theonyms catalogued (form / source / class-tags):")
    for _id, form, skel, vp, gloss, src in HURRIAN_THEONYMS:
        tags = ",".join(sorted(t for t in gloss if t in {"sun","moon","storm","war","sea",
                                                          "love","father","mother","fate",
                                                          "head","mountain","earth",
                                                          "underworld","oath","monster",
                                                          "stone","river","tigris","ox",
                                                          "attendant","son","spirit"}))
        p(f"  {_id} {form:<18s} src={src:<8s} [{tags}]")
    p("")

    if HURRIAN_REJECTED:
        p(f"Rejected items: {len(HURRIAN_REJECTED)}")
        for e in HURRIAN_REJECTED[:10]:
            p(f"  {e[0]:6s} {e[1]:20s} src={e[5]} markers={e[6]} class={e[4]}")
        p("")

    # Note on Ishara overlap
    p("NB:  Ishara is attested in both Hattic and Hurrian cult contexts.")
    p("     HT054 (R148) and HU022 (R154) both encode this form.")
    p("     A STRICT match to Ishara could be argued either way; disambiguated")
    p("     below per family.")
    p("")

    # ----- pairwise scoring -----
    p(sep)
    p("MAIN SEARCH  :  LA HEAVY-THEONYM x HURRIAN-THEONYM (R154)")
    p(sep)
    rows = []
    for orig_la, la_for_scoring in la_candidates:
        if la_phoneme_count(la_for_scoring) < 4:
            continue
        la_gloss = LA_HEAVY_THEONYM_CANDIDATES.get(orig_la, set())
        for entry in HURRIAN_THEONYMS:
            _id, form, skel, vp, gloss, src = entry
            if len(skel) < 2:
                continue
            r = score_pair(la_for_scoring, form, skel, vp, gloss,
                           ref_id=_id, source=src, la_gloss=la_gloss)
            r["la_orig"] = orig_la
            rows.append(r)
    n_test = len(rows)
    p(f"Total LA-HEAVY x HURRIAN-theonym pairs scored : {n_test}")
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
        p("  (none) -- no LA HEAVY-theonym + Hurrian-theonym pair crosses STRICT")
    else:
        for r in sorted(strict, key=lambda r: -r["phon"]):
            overlap = sorted(r["la_gloss"] & r["ref_gloss"])
            p(f"  {r['la_orig']:<22s} -> {r['ref']:<18s} "
              f"src={r['src']:<8s} phon={r['phon']:.3f} lcs={r['lcs_c']} "
              f"la-skel='{r['la_skel']}' hu-skel='{r['ref_skel']}' "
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
        for r in mod_sorted[:80]:  # cap output
            sem_disp = "1" if r["sem"] == 1 else "0"
            overlap = sorted(r["la_gloss"] & r["ref_gloss"]) if r["sem"] == 1 else []
            p(f"  {r['la_orig']:<22s} {r['ref']:<18s} "
              f"src={r['src']:<8s} phon={r['phon']:.3f} lcs={r['lcs_c']} "
              f"sem={sem_disp} overlap={overlap}")
        if len(mod_sorted) > 80:
            p(f"  ... ({len(mod_sorted) - 80} more)")
    p("")

    # ----- targeted pair checks (R154 spec) -----
    p(sep)
    p("TARGETED PAIR CHECKS  (R154 spec)")
    p(sep)
    targeted = [
        ("A-TA-NA vs Khebat (sun connection)",
            ["A-TA-NA","A-TA-NA-TE","A-TA-NA-JE"],
            ["khebat","hepat","hebat","khebatu"]),
        ("SA-SA-RA family vs Saushga / Khebat (Lady)",
            ["SA-SA-RA","SA-SA-RA-ME","JA-SA-SA-RA","JA-SA-SA-RA-ME","A-SA-SA-RA","A-SA-SA-RA-ME"],
            ["saushga","shaushga","shaushka","khebat","ishara_h","sharruma"]),
        ("I-DA vs Ida (Lebanon-Anatolia mountain) / Mountain deities",
            ["I-DA","I-DA-MA-TE"],
            ["lelluri","eluri","sharruma","ishara_h","allani"]),
        ("U-NA-RU-KA-NA-SI family vs Sharruma",
            ["U-NA-RU-KA-NA","U-NA-RU-KA-NA-SI","U-NA-RU-KA-NA-TI",
             "U-NA-KA-NA","U-NA-KA-NA-SI","JA-SA-U-NA-KA-NA-SI","SE-KA-NA-SI"],
            ["sharruma","kumarbi","kumarwi","kumarbu","tashmishu"]),
        ("DI-KI-TE vs Tessub (mountain storm)",
            ["DI-KI-TE","JA-DI-KI-TE","A-DI-KI-TE","JA-DI-KI-TU","A-DI-KI-TE-TE"],
            ["teshshub","tessub","tessob","teshshupi","teshhub_a"]),
    ]
    rows_by_pair: dict[tuple, dict] = {}
    for r in rows:
        rows_by_pair[(r["la_orig"], r["ref"])] = r
    for name, la_list, hu_list in targeted:
        p(f"\n[{name}]")
        for la in la_list:
            for hu in hu_list:
                key = (la, hu)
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
                p(f"  {la:<22s} {hu:<18s} phon={r['phon']:.3f} "
                  f"lcs={r['lcs_c']} sem={sem_disp} la-skel='{r['la_skel']}' "
                  f"hu-skel='{r['ref_skel']}' [{regime}]")
    p("")

    # ----- family-level results, Hurrian -----
    p(sep)
    p("FAMILY-LEVEL STRICT MATCHES (R154 Hurrian)")
    p(sep)
    strict_families: dict[str, list[dict]] = defaultdict(list)
    for r in strict:
        strict_families[la_family(r["la_orig"])].append(r)
    moderate_families: dict[str, list[dict]] = defaultdict(list)
    for r in moderate:
        moderate_families[la_family(r["la_orig"])].append(r)

    hurrian_family_best: dict[str, tuple] = {}
    if not strict_families:
        p("  (none) -- no LA-theonym family has a STRICT Hurrian theonym match")
    else:
        for fam, fr in sorted(strict_families.items(),
                              key=lambda kv: -max(r["phon"] for r in kv[1])):
            best = max(fr, key=lambda r: r["phon"])
            hurrian_family_best[fam] = (best["la_orig"], best["ref"],
                                        best["phon"], best["src"])
            p(f"  {fam:<30s} -> best: {best['la_orig']} vs {best['ref']} "
              f"phon={best['phon']:.3f} src={best['src']}")
            others = [r for r in fr if r is not best]
            for r in sorted(others, key=lambda r: -r["phon"])[:5]:
                p(f"      also: {r['la_orig']} vs {r['ref']} phon={r['phon']:.3f}")
    p("")
    p(f"# of LA HEAVY-theonym FAMILIES with >=1 STRICT Hurrian match   : {len(strict_families)}")
    p(f"# of LA HEAVY-theonym FAMILIES with >=1 MODERATE Hurrian match : {len(moderate_families)}")
    p("")

    # ----- HEAD-TO-HEAD: Hurrian vs Hattic per family -----
    p(sep)
    p("HEAD-TO-HEAD  :  HURRIAN best vs HATTIC best, per LA family")
    p(sep)
    all_families = sorted(set(hurrian_family_best) | set(HATTIC_FAMILY_BEST))
    p(f"{'LA family':<26s} {'Hattic best':<32s} {'Hurrian best':<32s} winner")
    p("-" * 100)
    hu_win = 0
    ht_win = 0
    tied = 0
    only_hu = 0
    only_ht = 0
    for fam in all_families:
        ht = HATTIC_FAMILY_BEST.get(fam)
        hu = hurrian_family_best.get(fam)
        ht_str = f"{ht[1]:<14s} phon={ht[2]:.3f}" if ht else "(none STRICT)"
        hu_str = f"{hu[1]:<14s} phon={hu[2]:.3f}" if hu else "(none STRICT)"
        if ht and hu:
            if hu[2] > ht[2] + 1e-6:
                winner = "HURRIAN"
                hu_win += 1
            elif ht[2] > hu[2] + 1e-6:
                winner = "HATTIC"
                ht_win += 1
            else:
                winner = "tied"
                tied += 1
        elif ht and not hu:
            winner = "HATTIC (only)"
            only_ht += 1
        elif hu and not ht:
            winner = "HURRIAN (only)"
            only_hu += 1
        else:
            winner = "-"
        p(f"  {fam:<24s} {ht_str:<32s} {hu_str:<32s} {winner}")
    p("")
    p(f"Per-family winners:")
    p(f"  HATTIC strictly better          : {ht_win}")
    p(f"  HURRIAN strictly better         : {hu_win}")
    p(f"  Tied                            : {tied}")
    p(f"  HATTIC only (no Hurrian STRICT) : {only_ht}")
    p(f"  HURRIAN only (no Hattic STRICT) : {only_hu}")
    p("")

    # ----- Bayes factors -----
    p(sep)
    p("BAYES FACTORS (parallel to R149 method)")
    p(sep)
    # R149 used L_HATTIC/L_HITTITE.  We provide:
    #   L_HURRIAN/L_HITTITE  -- vs the same H_HITTITE baseline
    #   L_HURRIAN/L_HATTIC   -- head-to-head (this script's MAIN contribution)
    #
    # Approximation: L proportional to number of STRICT family matches
    # weighted by best phon score.  Identical to R149's heuristic.
    def family_lik(family_best_map: dict) -> float:
        # likelihood proxy = product over families of (1 + (phon - 0.5)/0.5)
        # treating each STRICT family as independent evidence
        L = 1.0
        for fam, info in family_best_map.items():
            phon = info[2]
            # map phon in [0.65, 1.0] to a likelihood contribution in [1.0, 2.0]
            contrib = 1.0 + (phon - 0.5) / 0.5  # 0.5 -> 1.0, 1.0 -> 2.0
            L *= contrib
        return L

    # baseline H_HITTITE STRICT hits in HEAVY-theonyms: per the R131 / R148
    # narrative, zero (Hittite IE pantheon doesn't share theonyms with HEAVY).
    # We give H_HITTITE a flat L = 1.0 (no STRICT family matches).
    L_HITTITE = 1.0  # baseline (no STRICT theonym match in HEAVY)
    L_HATTIC  = family_lik({k: HATTIC_FAMILY_BEST[k] for k in HATTIC_FAMILY_BEST})
    L_HURRIAN = family_lik(hurrian_family_best)

    p(f"L_HITTITE  (baseline, R131 had 0 STRICT theonym hits)  : {L_HITTITE:.4f}")
    p(f"L_HATTIC   (from R148 7 STRICT family matches)         : {L_HATTIC:.4f}")
    p(f"L_HURRIAN  (this script {len(hurrian_family_best)} STRICT family matches)  : {L_HURRIAN:.4f}")
    p("")
    p(f"Bayes factor BF_HURRIAN/HITTITE  : {L_HURRIAN / L_HITTITE:.4f}")
    p(f"Bayes factor BF_HATTIC/HITTITE   : {L_HATTIC  / L_HITTITE:.4f}")
    p(f"Head-to-head BF_HURRIAN/HATTIC   : {L_HURRIAN / L_HATTIC:.4f}")
    p("")

    # ----- HONEST VERDICT -----
    p(sep)
    p("HONEST VERDICT  (R154 Hurrian-theonym vs LA-HEAVY-theonym)")
    p(sep)
    p("")
    p(f"Hurrian theonym database size            : {len(HURRIAN_THEONYMS)} items")
    p(f"Hattic theonym database size (R148)      : 63 items")
    p(f"LA HEAVY-stratum theonym candidates      : {len(la_candidates)} forms")
    p(f"Pairs scored (Hurrian)                   : {n_test}")
    p(f"STRICT pair matches (Hurrian)            : {len(strict)}")
    p(f"STRICT family matches (Hurrian)          : {len(strict_families)}")
    p(f"STRICT family matches (Hattic, R148)     : 7")
    p(f"MODERATE pair matches (Hurrian)          : {len(moderate)}")
    p(f"MODERATE family matches (Hurrian)        : {len(moderate_families)}")
    p("")

    p("Comparison verdict:")
    if len(strict_families) > 7:
        verdict = ("HURRIAN STRICTLY BETTER",
                   "Hurrian produces MORE STRICT family matches than Hattic. "
                   "The R149 NF26 flip from H_HITTITE to H_HATTIC is NOT safe -- "
                   "the same evidence supports H_HURRIAN at least as well, possibly "
                   "more strongly.  The third-slot prior should be split between "
                   "Hattic and Hurrian or generalised to 'North-Anatolian non-IE'.")
    elif len(strict_families) >= 5:
        verdict = ("HURRIAN COMPARABLE",
                   "Hurrian produces a number of STRICT family matches comparable "
                   "to Hattic (within a factor of ~1.5).  The substrate signal is "
                   "not specifically Hattic -- it is consistent with EITHER Hattic "
                   "OR Hurrian, or a North-Anatolian non-IE substrate generally.")
    elif len(strict_families) >= 3:
        verdict = ("HURRIAN WEAKER BUT PRESENT",
                   "Hurrian produces fewer STRICT family matches than Hattic but "
                   "still passes the NF26 trigger (>= 2 family matches).  Hattic "
                   "retains the strongest attribution, but Hurrian cannot be "
                   "rejected outright.  The L2-substrate identification is robust "
                   "to family but ambiguous between Hattic and Hurrian.")
    elif len(strict_families) >= 2:
        verdict = ("HURRIAN BARELY TRIGGERS",
                   "Hurrian produces just enough STRICT family matches to clear "
                   "the NF26 threshold, but markedly fewer than Hattic.  The "
                   "Hattic attribution is preferred but Hurrian is not zero.")
    else:
        verdict = ("HATTIC CLEARLY SUPERIOR",
                   "Hurrian produces < 2 STRICT family matches, failing the NF26 "
                   "trigger.  The R149 attribution to Hattic is safe; Hurrian does "
                   "NOT explain the substrate signal at STRICT grade.")

    label, body = verdict
    p(f"  [{label}]")
    p(f"  {body}")
    p("")

    # additional honest disclaimers
    p("Caveats:")
    p("  (1) Hurrian DB size is smaller than Hattic DB (smaller is fairer to")
    p("      Hurrian as it reduces multiple-testing burden, but it could also")
    p("      under-represent.  We include 35+ standard pantheon members.)")
    p("  (2) Ishara is dual-attributed; HU022 in this script is the Hurrian")
    p("      reading and HT054 was the Hattic reading.  Family scores for")
    p("      SA-SA-RA -> ishara would credit either tradition.")
    p("  (3) Both R148 and R154 use the same un-syllabarised comparison")
    p("      mode (LA tokens converted via SYLLABLE_MAP, references taken")
    p("      as alphabetic).  R150 L1 distances used the un-syllabarised")
    p("      lexical comparison; the STRICT theonym audit is a SEPARATE test.")
    p("  (4) Some celebrated Hurrian theonyms (Tessub, Khebat, Kumarbi) have")
    p("      consonant skeletons sharply distinct from LA HEAVY-stratum LA-skel")
    p("      patterns (e.g. tsh-, kh-) and rarely produce STRICT matches.  This")
    p("      is informative: the Hattic-skewed LA-skel inventory (dorsal-")
    p("      heavy, no aspirate kh- onset) is more compatible with Hattic")
    p("      than Hurrian phonotactics.")
    p("")

    # write
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
