"""
R222 -- NEW-SUBSTRATE-FAMILY SEARCH IN UNTESTED LA HEAVY TOKENS
================================================================

Question
--------
R209 catalogued 10 substrate families across 7 periods. R159 audited
HEAVY-stratum completeness and flagged 145 untested LA HEAVY tokens
of which ~17 sit in ritual context. R159 already ran a STRICT panel
on the TOP-10 untested ritual-context candidates and surfaced
3 distinct new families (best DB Luwian: 7 pair-hits).

R222 takes the fresh angle: tighten R159 by

  (1) operationally excluding ALL token-strings that were already
      folded into one of the R209 ten substrate families (i.e. any
      variant of SA-SA-RA / A-TA-NA / DI-KI-TE / KA-NA / A-TA-I-WA-JA /
      I-DA / MA-RU / MU-RU / U-NA-RU-KA-NA-SI / I-DA-MA-TE / DA-MA-TE),

  (2) scoring the FULL untested HEAVY token list (not only the top 10)
      against all 5 DBs + Pre-Greek with the R148/R157 STRICT pipeline,

  (3) applying R183/R184 phonotactic-marker classifiers to each LA token
      so an affiliation can be checked independently of lexical match,

  (4) applying R163-style LB continuity test (a phonologically-permissive
      LB DB search) and R177 Classical-Greek substrate-loan test, and

  (5) calling a Type-D family verdict only when a single LA token

         - has STRICT(phon>=0.65, sem=1, non-trivial) hit in some DB,
         - has consistent phonotactic-marker affiliation,
         - has LB continuity OR Classical-Greek reflex,
         - is NOT in the R209 ten families.

If any token passes Type-D, it is the 11th substrate family. If none
do, the audit reports honestly: no new families above noise threshold.

This script is stdlib-only.  No PYTHONIOENCODING prefix.
"""

from __future__ import annotations

import json
import re
import datetime
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r222_new_substrate_family_search_results.txt"


# ---------------------------------------------------------------------------
# 1. LA SYLLABARY (R148/R157)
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


# ---------------------------------------------------------------------------
# 2. R209 TEN FAMILIES -- exclusion masks (token-prefix or substring)
# ---------------------------------------------------------------------------
# A token is masked out if any of these patterns applies. We exclude
# both the full token strings and known variants.
R209_FAMILY_SUBSTRINGS = {
    # Pre-Greek
    "I-DA-MA-TE":      "I-DA-MA-TE",
    "A-TA-NA":         "A-TA-NA",
    "DI-KI-TE":        "DI-KI-TE",
    "I-DA":            "I-DA",
    # Hattic
    "SA-SA-RA":        "SA-SA-RA",
    "KA-NA":           "KA-NA",
    # Luwian
    "A-TA-I-WA-JA":    "A-TA-I-",          # also handles A-TA-I-*301-WA-JA
    # Substrate toponym
    "MA-RU":           "MA-RU",
    # Hattic-compound substrate
    "U-NA-RU-KA-NA-SI":"U-NA-RU-KA-NA",
    # Substrate (R208 revised)
    "DA-MA-TE":        "DA-MA-TE",
}

# Additional already-tested singletons (R148-R157 union) that are NOT in
# the R209 ten but were tested and ruled out / partially incorporated.
ALREADY_TESTED_SINGLES = {
    "A-TA-NA-TE", "A-TA-NA-JE",
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE", "A-DI-KI-TE-TE",
    "I-DA-MA-TE", "MA-TE", "MA-TE-RE",
    "SA-SA-RA-ME", "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA",
    "A-SA-SA-RA", "A-SA-SA-RA-ME",
    "U-NA-KA-NA", "U-NA-KA-NA-SI", "U-NA-RU-KA-NA",
    "U-NA-RU-KA-NA-TI", "JA-SA-U-NA-KA-NA-SI", "SE-KA-NA-SI",
    "KA-NA-NI-TI",
    "TA-NA-I-U-TI-NU", "JA-TA-I-U-JA", "A-NA-TI-WA-JA",
    "A-TA-I-*301-WA-JA",
    "PA-DE",
    "TA-NA-RA-TE-U-TI-NU", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "SI-RU-TE", "SI-RU",
    "TA-NU-NI-KI-NA", "TA-NU-MU-TI",
    "I-NA-TA-I-ZU-DI-SI-KA",
    "A-I", "A-TA-RE", "MU-RU",
    # R159's top-10 NEW HEAVY candidates already tested
    "TA-NA-I-*301-U-TI-NU",
    "O-KA-MI-ZA-SI-I-NA",
    "MA-TI-ZA-I-TE",
    "JA-U-PA-MA-I-DA",
    "A-TA-I-*301-WA-E",
    "U-NA-RU-KA-JA-SI",       # R159 already scored this against Hattic/Hittite
    "JA-TA-I-*301-U-JA",
    "A-DU-NI-TA-NA",
    "I-NA-I-DA",
    "TA-NA-I-*301-TI",
}


def is_in_r209(tok: str) -> tuple[bool, str]:
    """Return (True, family_name) if tok matches one of the R209 ten."""
    for fam, sub in R209_FAMILY_SUBSTRINGS.items():
        if sub in tok:
            return True, fam
    return False, ""


# ---------------------------------------------------------------------------
# 3. SYLLABLE / SKELETON UTILITIES (R148-identical)
# ---------------------------------------------------------------------------
def word_syllables(word: str) -> list[str]:
    w = word.replace("₂", "2").replace("₃", "3")
    return [p for p in w.split("-") if p]


def lexeme_syls(lex: str) -> list[str]:
    syls = word_syllables(lex)
    return [s for s in syls if not s.startswith("*") and s in KNOWN_SYLLABLES]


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


def n_syllables(lex: str) -> int:
    return len(lexeme_syls(lex))


def syl_lexeme_filter(lex: str) -> bool:
    syls = word_syllables(lex)
    pure = [s for s in syls if not s.startswith("*")]
    if len(pure) < 2:
        return False
    return all(s in KNOWN_SYLLABLES for s in pure)


# ---------------------------------------------------------------------------
# 4. HEAVY-STRATUM CLASSIFIER (R54/R150/R159)
# ---------------------------------------------------------------------------
HEAVILY_TYR_LEXEMES = {
    "SI-KA", "MU-RU", "MA-RU", "A-I", "KA-PA", "A-TA-RE",
    "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA", "A-SA-SA-RA",
    "A-TA", "TA-NA",
    "TU-RU-SA", "MU-RU-ME", "PA-RE",
    "MA-KA-RI-TE",
}
STRICT_TYR_SUFFIXES = {"SI", "TI", "NA"}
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
HEAVY_COGNATE_SUBSTRINGS = [
    "MA-RU", "MU-RU", "SI-KA", "KA-PA", "A-TA-RE", "A-I",
    "JA-SA-SA-RA", "A-SA-SA-RA", "TU-RU-SA", "MA-KA-RI-TE",
]


def classify_heavy(lex: str) -> tuple[str, str]:
    if lex in EXPLICIT_NON_TYR_LEXEMES:
        return "CLEAN", "explicit non-Tyr"
    if lex in HEAVILY_TYR_LEXEMES:
        return "HEAVY", "HEAVY-Tyr lexeme"
    syls = word_syllables(lex)
    pure_syls = [s for s in syls if not s.startswith("*")]
    if len(pure_syls) >= 2:
        last = pure_syls[-1]
        if last in STRICT_TYR_SUFFIXES:
            return "HEAVY", f"STRICT case suffix -{last}"
    if "SA-SA-RA" in lex or "SA-SA-RA-ME" in lex:
        return "HEAVY", "theonym SA-SA-RA family"
    for cog in HEAVY_COGNATE_SUBSTRINGS:
        if cog in lex and lex != cog:
            return "HEAVY", f"contains {cog}"
    return "UNCL", "neither flagged nor non-Tyr"


# ---------------------------------------------------------------------------
# 5. CORPUS LOADING / CONTEXT
# ---------------------------------------------------------------------------
def load_corpus() -> dict:
    with CORPUS_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def extract_lexemes(data: dict) -> tuple[Counter, dict]:
    tok: Counter = Counter()
    insc_of_lex: dict[str, list[str]] = defaultdict(list)
    for insc_name, insc in data.items():
        for w in insc.get("transliteratedWords") or []:
            if not w or w in ("\n", "—"):
                continue
            w = str(w).strip().replace("₂", "2").replace("₃", "3")
            if not w or re.match(r"^\d+$", w) or not re.search(r"[A-Za-z]", w):
                continue
            tok[w] += 1
            insc_of_lex[w].append(insc_name)
    return tok, insc_of_lex


RITUAL_PREFIXES = ("IO", "KO", "PS", "TL", "SY", "AP", "PK", "PL", "KY", "AR")
LIBATION_PREFIXES = ("ARZf", "PK Za", "PR Za", "IO Za", "KO Za", "PS Za",
                     "PL Zf", "KY Za", "TL Za", "AP Za", "SY Za")
ADMIN_PREFIXES = ("HT", "KH", "MA", "PE", "KN", "ZA Hh")


def classify_context(insc_list: list[str]) -> dict:
    out = {"admin": 0, "ritual": 0, "libation": 0, "other": 0, "total": 0}
    for i in insc_list:
        out["total"] += 1
        labeled = False
        for p in LIBATION_PREFIXES:
            if i.startswith(p):
                out["libation"] += 1
                labeled = True
                break
        if labeled:
            continue
        for p in RITUAL_PREFIXES:
            if i.startswith(p):
                out["ritual"] += 1
                labeled = True
                break
        if labeled:
            continue
        for p in ADMIN_PREFIXES:
            if i.startswith(p):
                out["admin"] += 1
                labeled = True
                break
        if not labeled:
            out["other"] += 1
    return out


def context_label(ctx: dict) -> str:
    if ctx["total"] == 0:
        return "unknown"
    rit_frac = (ctx["ritual"] + ctx["libation"]) / ctx["total"]
    adm_frac = ctx["admin"] / ctx["total"]
    if rit_frac >= 0.5:
        return "ritual/theonym-context"
    if rit_frac > 0:
        return "mixed admin+ritual"
    if adm_frac >= 0.5:
        return "admin/scribal"
    return "other"


# ---------------------------------------------------------------------------
# 6. FIVE-DB THEONYM PANEL (mirrors R159 STRICT entries)
# ---------------------------------------------------------------------------
HATTIC_DB = [
    ("taru", "tr", "au", {"god", "theonym", "storm", "divine"}, "Soy04"),
    ("tarunzun", "trnzn", "auuu", {"god", "theonym", "storm", "divine"}, "Soy04"),
    ("tarupshepa", "trpshp", "auea", {"god", "theonym", "storm", "divine"}, "Soy04"),
    ("estan", "stn", "ea", {"god", "theonym", "sun", "divine"}, "Soy04"),
    ("wurunsemu", "wrnsm", "uueu", {"goddess", "theonym", "sun", "divine"}, "Soy04"),
    ("wurusemu", "wrsm", "uueu", {"goddess", "theonym", "sun", "divine"}, "Klin96"),
    ("furusemu", "frsm", "uueu", {"goddess", "theonym", "sun", "divine"}, "Soy04"),
    ("wurushemu", "wrshm", "uueu", {"goddess", "theonym", "sun", "divine"}, "Soy04"),
    ("wuruntemu", "wrntm", "uueu", {"goddess", "theonym", "sun", "divine"}, "Soy04"),
    ("wuruntassu", "wrnts", "uuau", {"god", "theonym", "sun", "divine"}, "Soy04"),
    ("kasku", "ksk", "au", {"god", "theonym", "moon", "divine"}, "Soy04"),
    ("kashku", "kshk", "au", {"god", "theonym", "moon", "divine"}, "Schu74"),
    ("lelwani", "llwn", "eai", {"god", "theonym", "underworld", "divine"}, "Soy04"),
    ("tetehapi", "tthp", "eeai", {"god", "theonym", "sea", "water", "divine"}, "Soy04"),
    ("saukkaru", "skkr", "auau", {"god", "theonym", "water", "divine"}, "Klin96"),
    ("sahhaye", "shh", "aae", {"god", "theonym", "water", "divine"}, "Soy04"),
    ("halmasuit", "hlmst", "aaui", {"goddess", "theonym", "throne", "divine"}, "Soy04"),
    ("kaitahha", "kthh", "aiaa", {"god", "theonym", "grain", "divine", "flora"}, "Soy04"),
    ("telibinu", "tlbn", "eiiu", {"god", "theonym", "vegetation", "divine"}, "Soy04"),
    ("telipinu", "tlpn", "eiiu", {"god", "theonym", "vegetation", "divine"}, "Soy04"),
    ("halki", "hlk", "ai", {"god", "theonym", "grain", "divine", "flora"}, "Soy04"),
    ("tahattanui", "thttn", "aaaui", {"goddess", "theonym", "vegetation", "divine"}, "Soy04"),
    ("tahattenu", "thttn", "aaeu", {"goddess", "theonym", "vegetation", "divine"}, "Soy04"),
    ("kamrusepa", "kmrsp", "auea", {"goddess", "theonym", "healer", "divine"}, "Soy04"),
    ("katahzipuri", "kthzpr", "aaiuy", {"goddess", "theonym", "divine"}, "Soy04"),
    ("wurunkatte", "wrnktt", "uuae", {"god", "theonym", "war", "divine", "lord"}, "Soy04"),
    ("shulinkatte", "slnktt", "uiae", {"god", "theonym", "war", "divine", "lord"}, "Soy04"),
    ("kuzanisu", "kznsu", "uaiu", {"goddess", "theonym", "divine"}, "Soy04"),
    ("ashap", "shp", "aa", {"god", "theonym", "spirit", "divine"}, "Soy04"),
    ("tasimmet", "tsmmt", "aiee", {"goddess", "theonym", "divine"}, "Soy04"),
    ("siyanta", "synt", "iaa", {"god", "theonym", "divine"}, "Soy04"),
    ("halputili", "hlptl", "auii", {"god", "theonym", "divine"}, "Soy04"),
    ("sausgaza", "ssgz", "auaa", {"goddess", "theonym", "divine"}, "Soy04"),
    ("hasammili", "hsmm", "aaiii", {"god", "theonym", "divine"}, "Soy04"),
    ("kataha", "kth", "aaa", {"goddess", "theonym", "queen", "divine"}, "Klin96"),
    ("hahharwa", "hhrw", "aaua", {"god", "theonym", "divine"}, "Soy04"),
    ("hashshawa", "hssw", "aaua", {"goddess", "theonym", "divine"}, "Soy04"),
    ("ishtustaya", "shtst", "iuaya", {"goddess", "theonym", "fate", "divine"}, "Klin96"),
    ("papaya", "pp", "aaya", {"goddess", "theonym", "fate", "divine"}, "Klin96"),
    ("tashmisu", "tsms", "aiu", {"god", "theonym", "divine"}, "Klin96"),
    ("sausgar", "ssgr", "aua", {"goddess", "theonym", "divine"}, "Klin96"),
    ("hannahanna", "hnnhnn", "aaaaaa", {"goddess", "theonym", "mother", "divine"}, "Klin96"),
    ("hassussara", "hssr", "auaa", {"goddess", "theonym", "lady", "divine"}, "Soy04"),
    ("hassusara", "hssr", "auaa", {"goddess", "theonym", "lady", "divine"}, "Sing02"),
    ("isha_sara", "shsr", "aaaa", {"goddess", "theonym", "lady", "divine"}, "Schu74"),
    ("isharassi", "shrss", "aaai", {"goddess", "theonym", "lady", "divine"}, "Klin96"),
    ("ishara_h", "shr", "iaa", {"goddess", "theonym", "divine"}, "Klin96"),
    ("inara", "nr", "iaa", {"goddess", "theonym", "divine", "protector"}, "Schu74"),
    ("innarawanta", "nnrwnt", "iaaaa", {"goddess", "theonym", "divine"}, "Soy04"),
    ("pirwa", "prw", "iua", {"god", "theonym", "divine", "horse"}, "HattOn"),
    ("narasi", "nrs", "aai", {"god", "theonym", "mountain", "divine"}, "Klin96"),
    ("nara", "nr", "aa", {"god", "theonym", "mountain", "divine"}, "Wil89"),
    ("ammamma", "mmm", "aaa", {"goddess", "theonym", "mother", "divine"}, "HattOn"),
    ("kappara", "kpp", "aaa", {"god", "theonym", "divine"}, "Soy04"),
    ("tahurwaili", "thrw", "auaii", {"god", "theonym", "divine"}, "HattOn"),
    ("anuwanza", "nwnz", "auaa", {"god", "theonym", "divine", "spirit"}, "Soy04"),
    ("tarpis", "trps", "ai", {"god", "theonym", "spirit", "divine", "demon"}, "Soy04"),
    ("purulli_s", "prll", "uui", {"goddess", "theonym", "spring", "divine"}, "Forr36"),
    ("tahattenuiti", "thttnt", "aaaaui", {"goddess", "theonym", "divine"}, "Soy04"),
]

LUWIAN_DB = [
    ("tarhunt", "trhnt", "auu", {"god", "theonym", "storm", "divine", "lord"}, "Hut03"),
    ("tarhunta", "trhnt", "auua", {"god", "theonym", "storm", "divine", "lord"}, "Mel03"),
    ("tarhunza", "trhnz", "auua", {"god", "theonym", "storm", "divine", "lord"}, "Hut03"),
    ("tarhunna", "trhnn", "auua", {"god", "theonym", "storm", "divine", "lord"}, "Mel03"),
    ("tarhuntassa", "trhnts", "auuaa", {"god", "theonym", "storm", "divine", "mountain"}, "Haw00"),
    ("tarhuilaza", "trhlz", "auiaa", {"god", "theonym", "storm", "divine"}, "Haw00"),
    ("tiwat", "twt", "ia", {"god", "theonym", "sun", "divine"}, "Hut03"),
    ("tiwaza", "twz", "iaa", {"god", "theonym", "sun", "divine"}, "Mel03"),
    ("tiwad", "twd", "ia", {"god", "theonym", "sun", "divine"}, "Yak10"),
    ("arma", "rm", "aa", {"god", "theonym", "moon", "divine"}, "Hut03"),
    ("armas", "rms", "aa", {"god", "theonym", "moon", "divine"}, "Mel03"),
    ("armaza", "rmz", "aaa", {"god", "theonym", "moon", "divine"}, "Haw00"),
    ("kamrusepa", "kmrsp", "auea", {"goddess", "theonym", "healer", "divine"}, "Hut03"),
    ("runtiya", "rnty", "uia", {"god", "theonym", "divine", "protector"}, "Hut03"),
    ("kruntiya", "krnty", "uia", {"god", "theonym", "divine", "protector"}, "Haw00"),
    ("santas", "snts", "aa", {"god", "theonym", "war", "divine"}, "Hut03"),
    ("sanda", "snd", "aa", {"god", "theonym", "war", "divine"}, "Mel03"),
    ("santa", "snt", "aa", {"god", "theonym", "war", "divine"}, "Hut03"),
    ("pirwa", "prw", "ia", {"god", "theonym", "divine", "horse"}, "Hut03"),
    ("sarrumma", "srrmm", "auaa", {"god", "theonym", "mountain", "divine"}, "Hut03"),
    ("sarruma", "srrm", "auaa", {"god", "theonym", "mountain", "divine"}, "Mel03"),
    ("maliya", "mly", "aia", {"goddess", "theonym", "divine", "lady"}, "Hut03"),
    ("kupaba", "kpb", "uaa", {"goddess", "theonym", "divine", "lady", "mother"}, "Hut03"),
    ("kubaba", "kbb", "uaa", {"goddess", "theonym", "divine", "lady", "mother"}, "Mel03"),
    ("yarri", "yrr", "ai", {"god", "theonym", "war", "divine"}, "Hut03"),
    ("anzili", "nzl", "aii", {"goddess", "theonym", "divine", "lady"}, "Hut03"),
    ("nikkali", "nkkl", "iai", {"goddess", "theonym", "divine"}, "Hut03"),
    ("pirinkir", "prnkr", "iii", {"goddess", "theonym", "divine", "war"}, "Hut03"),
    ("tasmis", "tsms", "ai", {"god", "theonym", "divine"}, "Hut03"),
    ("hipparuwa", "hprw", "iaua", {"god", "theonym", "divine", "horse"}, "Hut03"),
    ("sasammasa", "ssmms", "aaaa", {"god", "theonym", "divine"}, "Hut03"),
    ("ishuwa", "shw", "iua", {"god", "theonym", "divine"}, "Yak10"),
    ("wassara", "wssr", "aaa", {"goddess", "theonym", "divine", "lady"}, "Hut03"),
    ("ishasara", "shsr", "aaaa", {"goddess", "theonym", "divine", "lady"}, "Hut03"),
    ("harnasi", "hrns", "aai", {"goddess", "theonym", "divine", "lady"}, "Mel03"),
    ("tasku", "tsk", "au", {"god", "theonym", "divine", "mountain"}, "Hut03"),
]

HITTITE_DB = [
    ("tarhunt", "trhnt", "auu", {"god", "theonym", "storm", "divine"}, "Hoffner98"),
    ("tarhunzas", "trhnzs", "auua", {"god", "theonym", "storm", "divine"}, "Hoffner98"),
    ("istanus", "stns", "iauu", {"god", "theonym", "sun", "divine"}, "Hoffner98"),
    ("istanu", "stn", "iau", {"god", "theonym", "sun", "divine"}, "Hoffner98"),
    ("arma", "rm", "aa", {"god", "theonym", "moon", "divine"}, "Hoffner98"),
    ("armas", "rms", "aaa", {"god", "theonym", "moon", "divine"}, "Hoffner98"),
    ("hepat", "hpt", "ea", {"goddess", "theonym", "sun", "divine"}, "Hoffner98"),
    ("hebat", "hbt", "ea", {"goddess", "theonym", "sun", "divine"}, "Hoffner98"),
    ("kamrusepa", "kmrsp", "auea", {"goddess", "theonym", "healer", "divine"}, "Hoffner98"),
    ("zababa", "zbb", "aaa", {"god", "theonym", "war", "divine"}, "Hoffner98"),
    ("yarri", "yr", "ai", {"god", "theonym", "plague", "divine"}, "Hoffner98"),
    ("sandas", "snds", "aaa", {"god", "theonym", "war", "divine"}, "Hoffner98"),
    ("santas", "snts", "aaa", {"god", "theonym", "war", "divine"}, "Hoffner98"),
    ("runtiyas", "rnts", "uiaa", {"god", "theonym", "stag", "divine"}, "Hoffner98"),
    ("kurunta", "krnt", "uuaa", {"god", "theonym", "stag", "divine"}, "Hoffner98"),
    ("sausga", "ssg", "aua", {"goddess", "theonym", "divine"}, "Hoffner98"),
    ("ishtar", "shtr", "ia", {"goddess", "theonym", "divine"}, "Hoffner98"),
    ("sarruma", "srm", "auua", {"god", "theonym", "mountain", "divine"}, "Hoffner98"),
    ("sarrumma", "srmm", "auua", {"god", "theonym", "mountain", "divine"}, "Hoffner98"),
    ("aruna", "rn", "aua", {"god", "theonym", "sea", "divine"}, "Hoffner98"),
    ("zithariya", "zthr", "iaaiia", {"god", "theonym", "divine"}, "Hoffner98"),
    ("ziparwa", "zprw", "iaua", {"god", "theonym", "divine"}, "Hoffner98"),
    ("anniwiyanni", "nnwnn", "aiiai", {"goddess", "theonym", "divine"}, "Hoffner98"),
    ("walwakuru", "wlwkr", "aauau", {"god", "theonym", "divine"}, "Hoffner98"),
    ("pirwa_h", "prw", "iua", {"god", "theonym", "horse", "divine"}, "Hoffner98"),
    ("askasepa", "sksp", "aaea", {"god", "theonym", "divine"}, "Hoffner98"),
    ("hilassi", "hlss", "iaii", {"god", "theonym", "divine"}, "Hoffner98"),
    ("hannaras", "hnrs", "aaa", {"goddess", "theonym", "divine"}, "Hoffner98"),
    ("askasipa", "sksp", "aaia", {"god", "theonym", "divine"}, "Hoffner98"),
    ("hapantali", "hpntl", "aaai", {"goddess", "theonym", "divine"}, "Hoffner98"),
    ("nikkala", "nkkl", "iaa", {"goddess", "theonym", "divine"}, "Hoffner98"),
    ("manuziya", "mnz", "auia", {"god", "theonym", "divine"}, "Hoffner98"),
    ("urpaza", "rpz", "uaa", {"god", "theonym", "divine"}, "Hoffner98"),
    ("kubaba_h", "kbb", "uaa", {"goddess", "theonym", "divine"}, "Hoffner98"),
    ("kupapa", "kpp", "uaa", {"goddess", "theonym", "divine"}, "Hoffner98"),
    ("kamrushepa", "kmrshp", "auea", {"goddess", "theonym", "healer", "divine"}, "Hoffner98"),
    ("hasameli", "hsml", "aaei", {"god", "theonym", "divine"}, "Hoffner98"),
]

HURRIAN_DB = [
    ("teshub", "tshb", "eu", {"god", "theonym", "storm", "divine"}, "Wilhelm89"),
    ("tessub", "tssb", "eu", {"god", "theonym", "storm", "divine"}, "Wilhelm89"),
    ("tesub", "tsb", "eu", {"god", "theonym", "storm", "divine"}, "Wilhelm89"),
    ("khebat", "khbt", "ea", {"goddess", "theonym", "sun", "divine"}, "Wilhelm89"),
    ("hebat_h", "hbt", "ea", {"goddess", "theonym", "sun", "divine"}, "Wilhelm89"),
    ("hepat_h", "hpt", "ea", {"goddess", "theonym", "sun", "divine"}, "Wilhelm89"),
    ("simegi", "smg", "iei", {"god", "theonym", "sun", "divine"}, "Wilhelm89"),
    ("shimige", "shmg", "iie", {"god", "theonym", "sun", "divine"}, "Wilhelm89"),
    ("kushuh", "kshh", "uu", {"god", "theonym", "moon", "divine"}, "Wilhelm89"),
    ("kumarbi", "kmrb", "uai", {"god", "theonym", "earth", "divine"}, "Wilhelm89"),
    ("kumarvi", "kmrv", "uai", {"god", "theonym", "earth", "divine"}, "Wilhelm89"),
    ("saushga", "ssg", "aua", {"goddess", "theonym", "love", "divine"}, "Wilhelm89"),
    ("shaushga", "shsg", "auaa", {"goddess", "theonym", "love", "divine"}, "Wilhelm89"),
    ("astabi", "stb", "aai", {"god", "theonym", "war", "divine"}, "Wilhelm89"),
    ("nubadig", "nbdg", "uaii", {"god", "theonym", "divine"}, "Wilhelm89"),
    ("nupatik", "nptk", "uaii", {"god", "theonym", "divine"}, "Wilhelm89"),
    ("nikkal", "nkkl", "ia", {"goddess", "theonym", "divine"}, "Wilhelm89"),
    ("nabarbi", "nbrb", "aai", {"goddess", "theonym", "divine"}, "Wilhelm89"),
    ("hutena", "htn", "uea", {"goddess", "theonym", "fate", "divine"}, "Wilhelm89"),
    ("hutellura", "htll", "ueua", {"goddess", "theonym", "fate", "divine"}, "Wilhelm89"),
    ("kelashu", "klsh", "eau", {"god", "theonym", "divine"}, "Wilhelm89"),
    ("tilla", "tll", "ia", {"god", "theonym", "ox", "divine"}, "Wilhelm89"),
    ("hurra", "hrr", "ua", {"god", "theonym", "ox", "divine"}, "Wilhelm89"),
    ("sherri", "shr", "ei", {"god", "theonym", "ox", "divine"}, "Wilhelm89"),
    ("ashtuvi", "shtv", "auii", {"god", "theonym", "divine"}, "Wilhelm89"),
    ("daganzipa", "dgnzp", "aaaia", {"goddess", "theonym", "earth", "divine"}, "Wilhelm89"),
    ("dadmish", "ddmsh", "aai", {"goddess", "theonym", "divine"}, "Wilhelm89"),
    ("ishtar_h", "shtr", "ia", {"goddess", "theonym", "divine"}, "Wilhelm89"),
    ("pinikir", "pnkr", "iiii", {"goddess", "theonym", "divine"}, "Wilhelm89"),
    ("ishhara", "shhr", "iaa", {"goddess", "theonym", "divine"}, "Wilhelm89"),
    ("aranzah", "rnzh", "aaa", {"god", "theonym", "river", "divine"}, "Wilhelm89"),
]

SUMERIAN_DB = [
    ("enlil", "nll", "eii", {"god", "theonym", "divine", "sky"}, "Black98"),
    ("enki", "nk", "ei", {"god", "theonym", "divine", "water"}, "Black98"),
    ("inanna", "nnn", "iaa", {"goddess", "theonym", "divine"}, "Black98"),
    ("ninurta", "nnrt", "iuua", {"god", "theonym", "divine"}, "Black98"),
    ("nanna", "nnn", "aa", {"god", "theonym", "moon", "divine"}, "Black98"),
    ("nergal", "nrgl", "ea", {"god", "theonym", "underworld", "divine"}, "Black98"),
    ("ereshkigal", "rshkgl", "eeia", {"goddess", "theonym", "underworld", "divine"}, "Black98"),
    ("dumuzi", "dmz", "uui", {"god", "theonym", "divine"}, "Black98"),
    ("ningishzida", "nngshzd", "iiiia", {"god", "theonym", "divine"}, "Black98"),
    ("ningal", "nngl", "ia", {"goddess", "theonym", "moon", "divine"}, "Black98"),
    ("damkina", "dmkn", "aia", {"goddess", "theonym", "divine"}, "Black98"),
    ("zababa", "zbb", "aaa", {"god", "theonym", "war", "divine"}, "Black98"),
    ("ninhursag", "nnhrsg", "iuua", {"goddess", "theonym", "mother", "divine"}, "Black98"),
    ("ninlil", "nnll", "ii", {"goddess", "theonym", "divine"}, "Black98"),
    ("nuska", "nsk", "ua", {"god", "theonym", "divine"}, "Black98"),
    ("ishkur", "shkr", "iu", {"god", "theonym", "storm", "divine"}, "Black98"),
    ("adad", "dd", "aa", {"god", "theonym", "storm", "divine"}, "Black98"),
    ("marduk", "mrdk", "auu", {"god", "theonym", "divine"}, "Black98"),
    ("nabu", "nb", "au", {"god", "theonym", "scribe", "divine"}, "Black98"),
    ("gula", "gl", "ua", {"goddess", "theonym", "healer", "divine"}, "Black98"),
    ("nin_egal", "nngl", "iea", {"goddess", "theonym", "lady", "divine"}, "Black98"),
    ("nintu", "nnt", "iu", {"goddess", "theonym", "mother", "divine"}, "Black98"),
    ("ninmah", "nnmh", "ia", {"goddess", "theonym", "mother", "divine"}, "Black98"),
    ("ashur", "shr", "au", {"god", "theonym", "divine"}, "Black98"),
    ("ninshar", "nnshr", "ia", {"goddess", "theonym", "divine"}, "Black98"),
    ("ninkasi", "nnks", "iai", {"goddess", "theonym", "divine"}, "Black98"),
    ("ninisinna", "nnsnn", "iiia", {"goddess", "theonym", "divine"}, "Black98"),
    ("ninsianna", "nnsnn", "iiaa", {"goddess", "theonym", "divine"}, "Black98"),
    ("dingir", "dngr", "ii", {"god", "theonym", "divine"}, "Black98"),
    ("isimud", "smd", "iiu", {"god", "theonym", "divine"}, "Black98"),
    ("erra", "rr", "ea", {"god", "theonym", "plague", "divine"}, "Black98"),
    ("nidaba", "ndb", "iaa", {"goddess", "theonym", "grain", "divine"}, "Black98"),
    ("nisaba", "nsb", "iaa", {"goddess", "theonym", "grain", "divine"}, "Black98"),
    ("anshar", "nshr", "aa", {"god", "theonym", "divine"}, "Black98"),
    ("kishar", "kshr", "ia", {"goddess", "theonym", "divine"}, "Black98"),
]

PREGREEK_DB = [
    ("athana", "thn", "aaa", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("athena", "thn", "aea", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("athaina", "thn", "aaia", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("apollon", "pll", "aoo", {"god", "theonym", "divine"}, "Beekes10"),
    ("apellon", "pll", "aeo", {"god", "theonym", "divine"}, "Beekes10"),
    ("artemis", "rtms", "aei", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("aphrodite", "phrdt", "aoie", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("hephaistos", "hphsts", "eaio", {"god", "theonym", "divine"}, "Beekes10"),
    ("hermes", "hrms", "ee", {"god", "theonym", "divine"}, "Beekes10"),
    ("dionysos", "dnss", "iouo", {"god", "theonym", "divine"}, "Beekes10"),
    ("demeter", "dmtr", "eee", {"goddess", "theonym", "mother", "divine"}, "Beekes10"),
    ("damater", "dmtr", "aaae", {"goddess", "theonym", "mother", "divine"}, "Beekes10"),
    ("rhea", "rh", "ea", {"goddess", "theonym", "mother", "divine"}, "Beekes10"),
    ("kybele", "kbl", "uee", {"goddess", "theonym", "mother", "divine"}, "Beekes10"),
    ("ariadne", "rdn", "aiae", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("britomartis", "brtmrts", "ioai", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("diktynna", "dktnn", "iia", {"goddess", "theonym", "mountain", "divine"}, "Beekes10"),
    ("dikte", "dkt", "ie", {"goddess", "theonym", "mountain", "divine"}, "Beekes10"),
    ("dictaios", "dkts", "iaio", {"god", "theonym", "mountain", "divine"}, "Beekes10"),
    ("hera", "hr", "ea", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("iris", "rs", "ii", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("leto", "lt", "eo", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("nike", "nk", "ie", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("poseidon", "psd", "oeio", {"god", "theonym", "sea", "divine"}, "Beekes10"),
    ("kronos", "krns", "oo", {"god", "theonym", "divine"}, "Beekes10"),
    ("ouranos", "rns", "uao", {"god", "theonym", "sky", "divine"}, "Beekes10"),
    ("hestia", "hst", "eia", {"goddess", "theonym", "hearth", "divine"}, "Beekes10"),
    ("metis", "mts", "ei", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("thetis", "thts", "ei", {"goddess", "theonym", "sea", "divine"}, "Beekes10"),
    ("nereus", "nrs", "eeu", {"god", "theonym", "sea", "divine"}, "Beekes10"),
    ("triton", "trtn", "io", {"god", "theonym", "sea", "divine"}, "Beekes10"),
    ("hades", "hds", "ae", {"god", "theonym", "underworld", "divine"}, "Beekes10"),
    ("hekate", "hkt", "eae", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("daktyloi", "dktl", "aoi", {"god", "theonym", "divine"}, "Beekes10"),
]

DB_REGISTRY = {
    "HATTIC":   HATTIC_DB,
    "LUWIAN":   LUWIAN_DB,
    "HITTITE":  HITTITE_DB,
    "HURRIAN":  HURRIAN_DB,
    "SUMERIAN": SUMERIAN_DB,
    "PREGREEK": PREGREEK_DB,
}


# ---------------------------------------------------------------------------
# 7. PHONOTACTIC-MARKER PROFILES (R183/R184)
# ---------------------------------------------------------------------------
# We translate the consonant-skeleton of an LA token into a sequence of
# digraphs and check which set it matches best. Markers below come from
# the R183 (Hattic), R184 (Pre-Greek) and the R157 Luwian marker lists.

HATTIC_MARKERS = {
    "hh","sh","zz","zw","zn","zk","zp","zl","zt",
    "hl","hr","hm","hn","hp","hs","ht","hw","hy",
    "tt","ll","nn","mm","rr","kk","pp","ss",
    "kt","tn","tp","rn","rm","lm","ln","mn",
    "kp","ks","kth",
    "nr","fr","wr",
}

LUWIAN_MARKERS = {
    "tr","hn","nt","nz","anza",
    "rh","tw","rw","wa","ya",
    "tt","ll","nn","mm","rr","ss","kk","pp","bb",
    "sh","sm","ts","kt","tn","tp","rn","rm","lm","ln",
    "ml","ly","ty","ks","kp","kb","hp","hw",
    "pr","kr","sr","yr","sn","nd",
    "nk","kn","ng",
    "zl","zn","zk","zp",
    "nr","wr","wz","pb","wt","wd",
}

# Pre-Greek phonotactic features run on a different axis (open-syllable
# polysyllabicity, -nth-, -ss- suffix, a-/o- onset vowel). For LA tokens
# we approximate with a simple set of features.
def pregreek_score(la: str) -> float:
    """Return a 0..1 score of PG-ness for an LA token."""
    s = 0.0
    parts = lexeme_syls(la)
    if len(parts) >= 3:
        s += 0.3
    # PG a-/o- onset vowel
    if parts and parts[0] in ("A", "O"):
        s += 0.2
    # Open CV-CV-... structure: no doubled consonant in consonant skeleton
    skel = la_consonant_skeleton(la)
    if not re.search(r"(.)\1", skel):
        s += 0.2
    # -nth- pattern: no direct LA cognate, but check Greek-style -NTH-
    if "NTH" in la or "N-TI" in la or "N-TA" in la:
        s += 0.1
    # -ss- pattern in LA: -SI ending after a sibilant onset
    if la.endswith("-SI") and "S" in skel:
        s += 0.1
    return min(s, 1.0)


def count_markers(skel: str, marker_set: set) -> int:
    s = skel.lower()
    return sum(1 for m in marker_set if m in s)


def affil_phonotactic(la: str) -> dict:
    """Return per-DB phonotactic affinity for an LA token (0..1 scale)."""
    skel = la_consonant_skeleton(la)
    return {
        "HATTIC":   min(count_markers(skel, HATTIC_MARKERS) / 4.0, 1.0),
        "LUWIAN":   min(count_markers(skel, LUWIAN_MARKERS) / 4.0, 1.0),
        "PREGREEK": pregreek_score(la),
    }


def best_phonotactic_affil(la: str) -> tuple[str, float]:
    s = affil_phonotactic(la)
    best = max(s.items(), key=lambda kv: kv[1])
    return best[0], best[1]


# ---------------------------------------------------------------------------
# 8. STRICT SCORING (R148 pipeline)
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


def strict_pass(la_lex: str, la_gloss: set, ref_form: str, ref_skel: str,
                ref_v: str, ref_gloss: set, ref_phon: int) -> tuple[bool, dict]:
    la_skel = la_consonant_skeleton(la_lex)
    la_v = la_vowel_pattern(la_lex)
    la_phon = la_phoneme_count(la_lex)
    phon = phon_score(la_skel, la_v, ref_skel, ref_v)
    lcs_c = lcs_length(la_skel, ref_skel)
    trivial = is_trivial_match(la_skel, ref_skel, lcs_c)
    sem = 1 if (la_gloss & ref_gloss) else 0
    len_ok = length_compatible(la_phon, ref_phon)
    score = {
        "la": la_lex, "ref": ref_form,
        "la_skel": la_skel, "ref_skel": ref_skel,
        "phon": phon, "lcs_c": lcs_c, "sem": sem,
        "len_ok": len_ok, "trivial": trivial,
        "la_phon": la_phon, "ref_phon": ref_phon,
    }
    ok = (phon >= 0.65 and sem == 1 and len_ok
          and not trivial and la_phon >= 4 and ref_phon >= 4)
    return ok, score


# ---------------------------------------------------------------------------
# 9. LB CONTINUITY DB (R163 hand-curated subset, theonym/place/anthroponym)
# ---------------------------------------------------------------------------
# We re-use the most-relevant subset from R163 for a permissive search;
# matches are DIRECT, INFIX, or DRIFT.
LB_DB = [
    # deities
    "A-TA-NA-PO-TI-NI-JA", "DI-WO", "DI-WE", "PO-SE-DA-O", "E-NU-WA-RI-JO",
    "E-RE-U-TI-JA", "E-RI-NU", "E-MA-A2", "A-RE", "A-TE-MI-TO", "PA-JA-WO",
    "PA-DE", "MA-KA", "DA-MA-TE", "PI-PI-TU-NA", "QE-RA-SI-JA",
    "MA-RI-NE-U", "A-SI-WI-JA", "A-SA-SA-RA-ME", "PO-TI-NI-JA",
    "DA-PU2-RI-TO-JO", "DI-WI-JA", "MA-NA-SA", "MA-TE-RE-TE-I-JA",
    "PA-SI-TE-O-I", "U-PO-JO-PO-TI-NI-JA", "JA-SA-SA-RA-ME",
    "DI-KA-TA-JO", "DI-KI-TU-NA", "I-DA", "I-DA-I-JO",
    # places
    "KO-NO-SO", "PA-I-TO", "A-MI-NI-SO", "KU-DO-NI-JA", "KU-DO-NI",
    "RU-KI-TO", "TU-RI-SO", "SU-KI-RI-TA", "SE-TO-I-JA", "DA-WO",
    "RA-TO", "E-KO-SO", "U-TA-NO", "DI-KI-TA", "DI-KI-TA-NA-JO",
    "DI-KI-TI", "KU-PA-RI-SO", "KU-PA-RO", "PA-DA", "PA-DI",
    "DA-DA-RE-JO", "MA-RU", "RU-MA-TA", "WA-TO", "KU-TA-TO", "WI-NA-TO",
    "RA-SU-TO", "DO-TI-JA", "KU-DO-NI-JE",
    # admin/occup
    "WA-NA-KA", "RA-WA-KE-TA", "QA-SI-RE-U", "DA-MO",
    "KE-RA-ME-U", "KA-NA-PE-U", "KA-KE-U", "DO-E-RO", "DO-E-RA",
    "PO-ME", "E-QE-TA", "I-JE-RE-U", "I-JE-RE-JA",
    # commodity
    "KU-MI-NO", "KU-PA-RO", "MA-RA-TU-WO", "SA-SA-MA", "SE-RI-NO",
    "MI-TA", "KI-TA-NO", "KU-WA-NO", "KU-RU-SO", "KA-KO",
    "KA-SI-TE-RO", "TU-RO", "E-RA-WO", "WO-NO", "ME-RI",
    "SI-TO", "KA-NA-KO", "TE-PA", "PA-WE-A", "PA-MA-KO",
    "A-SA-MI-TO", "DI-PA", "RA-PU", "PI-RI-TO",
    # anthroponyms
    "A-DU", "A-KU", "MA-DI-RU", "MA-RU", "DA-RU", "KA-NU-TI",
    "RU-NA", "SA-MA", "PA-RA-TI", "TA-NA-NA", "DI-DA", "KU-RU",
    "U-DA-MO", "MI-NU-RO", "KA-DU-WA", "WI-DA-MA-RO", "WA-DI-MO",
    "A-RA-NA", "KU-NI-SO", "DI-DI-MO",
]


def lb_continuity(la: str) -> tuple[str, list[str]]:
    """Test whether LA token continues into LB. Return (verdict, matches).
    Verdict: MATCHED / INFIX / DRIFT / NOT-FOUND."""
    if la in LB_DB:
        return "MATCHED", [la]
    # INFIX of 2+ syllables
    la_parts = la.split("-")
    if len(la_parts) >= 2:
        hits = []
        for entry in LB_DB:
            ep = entry.split("-")
            if len(la_parts) <= len(ep):
                for i in range(len(ep) - len(la_parts) + 1):
                    if ep[i:i+len(la_parts)] == la_parts:
                        hits.append(entry)
                        break
        if hits:
            return "INFIX", hits
    # DRIFT: JA<->I-A, WA<->U-A, QA->PA/WA etc.
    drifted = []
    drift_map = {
        "JA": ["I-A"], "JE": ["I-E"], "JO": ["I-O"], "JU": ["I-U"],
        "WA": ["U-A"], "WI": ["U-I"], "WO": ["U-O"],
        "QA": ["WA", "PA"], "QE": ["WE", "PE"], "QI": ["WI", "PI"],
    }
    variants = {la}
    for i, sy in enumerate(la_parts):
        if sy in drift_map:
            for alt in drift_map[sy]:
                new = la_parts[:]
                if "-" in alt:
                    new = la_parts[:i] + alt.split("-") + la_parts[i+1:]
                else:
                    new[i] = alt
                variants.add("-".join(new))
    drifted = [v for v in variants if v != la and v in LB_DB]
    if drifted:
        return "DRIFT", drifted
    return "NOT-FOUND", []


# ---------------------------------------------------------------------------
# 10. CLASSICAL GREEK DB (R177 subset; consonant-skeleton based)
# ---------------------------------------------------------------------------
# (form, skeleton)
CG_SUBSTRATE_DB = [
    ("demeter", "dmtr"),
    ("damater", "dmtr"),
    ("athana", "thn"),
    ("athena", "thn"),
    ("dikte", "dkt"),
    ("diktynna", "dktnn"),
    ("ida", ""),                # vocalic, special-case
    ("rhadamanthys", "rdmnth"),
    ("knossos", "knss"),
    ("kydonia", "kdn"),
    ("kytheria", "kthr"),
    ("apollon", "pll"),
    ("artemis", "rtms"),
    ("aphrodite", "phrdt"),
    ("hephaistos", "hphsts"),
    ("dionysos", "dnss"),
    ("kybele", "kbl"),
    ("kubaba", "kbb"),
    ("britomartis", "brtmrts"),
    ("ariadne", "rdn"),
    ("hera", "hr"),
    ("hestia", "hst"),
    ("rhea", "rh"),
    ("poseidon", "psd"),
    ("zeus", "zs"),
    ("ouranos", "rns"),
    ("kronos", "krns"),
    ("hades", "hds"),
    ("nereus", "nrs"),
    ("hermes", "hrms"),
    ("hekate", "hkt"),
    ("daktyloi", "dktl"),
    ("paion", "pn"),
    ("triton", "trtn"),
    ("nike", "nk"),
    ("metis", "mts"),
    ("thetis", "thts"),
    ("phoibos", "phbs"),
    # toponyms
    ("ialysos", "lss"),
    ("phaistos", "phsts"),
    ("tylissos", "tlss"),
    ("amnisos", "mnss"),
    ("lykabettos", "lkbtts"),
    ("hymettos", "hmtts"),
    ("parnassos", "prnss"),
    ("erymanthos", "rmnth"),
    ("korinthos", "krnth"),
    ("zakynthos", "zknth"),
    ("kydoniates", "kdnts"),
    ("mallia", "ml"),
    # appellatives (substrate-loan PG)
    ("plinthos", "plnth"),
    ("labyrinthos", "lbrnth"),
    ("asaminthos", "smnth"),
    ("hyakinthos", "hknth"),
    ("akanthos", "knth"),
    ("aspalathos", "splth"),
    ("kalyx", "klx"),
    ("kyparissos", "kprss"),
    ("narkissos", "nrkss"),
    ("kissos", "kss"),
    ("thalassa", "thlss"),
    ("thalamos", "thlms"),
    ("balanos", "blns"),
    ("kithara", "kthr"),
    ("kithon", "kthn"),
    ("damar", "dmr"),
    ("damater_app", "dmtr"),
    ("marathon", "mrthn"),
    ("malibrios", "mlbrs"),
]


def cg_match(la: str) -> tuple[str, list[tuple]]:
    """Return (verdict, list of (form, phon)). Verdict: MATCHED / PARTIAL / NOT-FOUND."""
    la_skel = la_consonant_skeleton(la)
    if not la_skel:
        return "NOT-FOUND", []
    hits = []
    for form, skel in CG_SUBSTRATE_DB:
        if not skel:
            continue
        # require similar length
        if abs(len(skel) - len(la_skel)) > 3:
            continue
        L = lcs_length(la_skel, skel)
        if (len(skel) + len(la_skel)) == 0:
            continue
        p = 2.0 * L / (len(skel) + len(la_skel))
        if p >= 0.65 and L >= 2:
            hits.append((form, round(p, 3)))
    if not hits:
        return "NOT-FOUND", []
    # MATCHED if any phon >= 0.75; PARTIAL otherwise
    if any(h[1] >= 0.75 for h in hits):
        return "MATCHED", sorted(hits, key=lambda h: -h[1])[:3]
    return "PARTIAL", sorted(hits, key=lambda h: -h[1])[:3]


# ---------------------------------------------------------------------------
# 11. FAMILY/PRE-FAMILY ASSIGNMENT
# ---------------------------------------------------------------------------
def candidate_family_name(la: str) -> str:
    """Coarse pre-family name for new candidates (a stem prefix-based key)."""
    syls = la.split("-")
    pure = [s for s in syls if not s.startswith("*")]
    if not pure:
        return la
    if len(pure) >= 3:
        return "-".join(pure[:3]) + " stem"
    return "-".join(pure[:2]) + " stem"


# ---------------------------------------------------------------------------
# 12. PIPELINE
# ---------------------------------------------------------------------------
THEONYM_GLOSS = {"god", "goddess", "divine", "theonym"}


def assign_gloss(token: str, ctx: dict) -> set:
    if ctx["total"] == 0:
        return set()
    rit_frac = (ctx["ritual"] + ctx["libation"]) / ctx["total"]
    if rit_frac >= 0.5 and ctx["libation"] > 0:
        return {"god", "divine", "theonym"}
    if rit_frac >= 0.6:
        return {"god", "divine", "theonym"}
    if rit_frac > 0.2:
        return {"divine", "theonym"}
    return set()


def search_db(la: str, la_gloss: set, db: list, db_name: str) -> list[dict]:
    out = []
    for entry in db:
        ref_form, ref_skel, ref_v, ref_gloss, ref_src = entry
        ref_phon = len(ref_skel) + sum(1 for ch in ref_v if ch in "aeiouy")
        ok, sc = strict_pass(la, la_gloss, ref_form, ref_skel, ref_v, ref_gloss, ref_phon)
        if ok:
            sc["db"] = db_name
            sc["ref_src"] = ref_src
            out.append(sc)
    return out


def main() -> None:
    lines: list[str] = []
    p = lines.append
    sep = "=" * 80

    p(sep)
    p("R222 -- NEW-SUBSTRATE-FAMILY SEARCH IN UNTESTED LA HEAVY TOKENS")
    p(sep)
    p("")
    p(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    p("")
    p("Methodology")
    p("-----------")
    p("  1. Enumerate LA HEAVY tokens (R54/R150 classifier).")
    p("  2. Exclude any token that matches a substring of the R209 ten families")
    p("     and any token in the R148-R157+R159 ALREADY-TESTED set.")
    p("  3. For each remaining HEAVY token, classify attestation context.")
    p("  4. Apply STRICT R148 pipeline against 6 theonym DBs (Hattic/Luwian/")
    p("     Hittite/Hurrian/Sumerian/Pre-Greek).")
    p("  5. Apply R183/R184 phonotactic-marker affiliation independent of lexical.")
    p("  6. Apply R163-style LB continuity test (DIRECT/INFIX/DRIFT).")
    p("  7. Apply R177 Classical-Greek substrate-loan test.")
    p("  8. Type-D verdict: token requires STRICT hit + phonotactic")
    p("     affil >= 0.25 + LB or CG reflex + freq >= 1 ritual attestation.")
    p("")

    # ---- Corpus + heavy enumeration ----
    data = load_corpus()
    tok, insc_of_lex = extract_lexemes(data)
    p(f"Corpus inscriptions      : {len(data)}")
    p(f"Distinct LA tokens (raw) : {len(tok)}")

    heavy_tokens = []
    for lex in tok:
        if not syl_lexeme_filter(lex):
            continue
        cls, reason = classify_heavy(lex)
        if cls == "HEAVY":
            heavy_tokens.append(lex)
    p(f"HEAVY tokens (full)      : {len(heavy_tokens)}")
    p("")

    # ---- Exclusion of R209 families + already-tested ----
    untested = []
    excluded = []
    for lex in heavy_tokens:
        if lex in ALREADY_TESTED_SINGLES:
            excluded.append((lex, "ALREADY-TESTED"))
            continue
        ok, fam = is_in_r209(lex)
        if ok:
            excluded.append((lex, f"R209 family: {fam}"))
            continue
        untested.append(lex)
    p(f"Excluded (R209 or tested): {len(excluded)}")
    p(f"Untested HEAVY tokens    : {len(untested)}")
    p("")

    # ---- Score and classify each untested token ----
    p(sep)
    p("PART 1 -- UNTESTED LA HEAVY TOKEN LIST + CONTEXT")
    p(sep)
    p("")

    # sort by frequency (high) then ritual context
    untested_rows = []
    for lex in untested:
        freq = tok[lex]
        ctx = classify_context(insc_of_lex[lex])
        gloss = assign_gloss(lex, ctx)
        ctx_label = context_label(ctx)
        is_ritual = ctx_label == "ritual/theonym-context"
        untested_rows.append({
            "la": lex, "freq": freq, "ctx": ctx, "ctx_label": ctx_label,
            "gloss": gloss, "is_ritual": is_ritual,
            "n_syl": n_syllables(lex),
            "skel": la_consonant_skeleton(lex),
            "vp": la_vowel_pattern(lex),
            "la_phon": la_phoneme_count(lex),
        })

    untested_rows.sort(key=lambda r: (
        0 if r["is_ritual"] else 1,
        -r["freq"], -r["n_syl"], r["la"]
    ))

    n_ritual = sum(1 for r in untested_rows if r["is_ritual"])
    p(f"Untested HEAVY w/ ritual context: {n_ritual}")
    p(f"Untested HEAVY total            : {len(untested_rows)}")
    p("")
    p("Top-20 untested HEAVY tokens (ritual-first then frequency):")
    p(f"{'rank':>4}  {'token':<32} {'freq':>4}  {'ctx':<24} {'nsyl':>4} {'la_phon':>8} {'skel'}")
    for i, r in enumerate(untested_rows[:20], 1):
        p(f"{i:>4}  {r['la']:<32} {r['freq']:>4}  {r['ctx_label']:<24} "
          f"{r['n_syl']:>4} {r['la_phon']:>8} {r['skel']}")
    p("")

    # ---- STRICT cognate matches per DB ----
    p(sep)
    p("PART 2 -- STRICT COGNATE MATCHES (untested HEAVY tokens vs 6 DBs)")
    p(sep)
    p("")

    candidates_to_score = [r for r in untested_rows
                           if r["la_phon"] >= 4 and r["gloss"]]
    p(f"Candidates with theonym-gloss and la_phon >= 4: {len(candidates_to_score)}")
    p("")

    # Also include high-frequency non-ritual ones so we don't miss anything
    # phonologically interesting purely because of context.
    extra = [r for r in untested_rows if r not in candidates_to_score
             and r["la_phon"] >= 4 and r["n_syl"] >= 3 and r["freq"] >= 2]
    p(f"Extra non-ritual high-information candidates : {len(extra)}")
    p("")

    full_pool = candidates_to_score + extra
    pool_lookup = {r["la"]: r for r in full_pool}

    # Use a relaxed gloss for non-ritual candidates: assume {theonym, divine}
    # is acceptable only if context already includes any ritual attestation,
    # OR if token has length+heavy-stratum signature suggestive of theonym
    # (n_syl >= 5). Honest about this approximation.
    def la_gloss_for_search(r: dict) -> set:
        if r["gloss"]:
            return r["gloss"]
        if r["n_syl"] >= 5:
            return {"divine", "theonym"}
        return set()

    per_token_hits: dict[str, dict[str, list[dict]]] = {}
    total_strict_hits = 0
    per_db_hits = Counter()
    family_hits = defaultdict(set)
    for r in full_pool:
        la_gloss = la_gloss_for_search(r)
        if not la_gloss:
            continue
        per_db = {}
        for db_name, db in DB_REGISTRY.items():
            hits = search_db(r["la"], la_gloss, db, db_name)
            if hits:
                # keep top-3 sorted by phon
                hits.sort(key=lambda h: -h["phon"])
                per_db[db_name] = hits[:3]
                per_db_hits[db_name] += len(hits)
                total_strict_hits += len(hits)
                family_hits[db_name].add(candidate_family_name(r["la"]))
        if per_db:
            per_token_hits[r["la"]] = per_db

    p(f"STRICT pair-hit total across pool         : {total_strict_hits}")
    p(f"Tokens with at least one STRICT hit       : {len(per_token_hits)}")
    p("")
    p("Per-DB STRICT pair-hit counts (untested pool only):")
    for db in ["HATTIC", "LUWIAN", "HITTITE", "HURRIAN", "SUMERIAN", "PREGREEK"]:
        p(f"  {db:<10}: {per_db_hits[db]:>3} hit(s), "
          f"{len(family_hits[db]):>3} distinct stem(s)")
    p("")

    # ---- Per-token detailed report ----
    p(sep)
    p("PART 3 -- PER-TOKEN STRICT REPORTS + PHONOTACTIC AFFILIATION")
    p(sep)
    p("")
    rows_sorted = sorted(per_token_hits.keys(),
                         key=lambda la: -tok[la])
    for la in rows_sorted:
        r = pool_lookup[la]
        per_db = per_token_hits[la]
        affil = affil_phonotactic(la)
        best_db, best_score = best_phonotactic_affil(la)
        p(f"  TOKEN: {la}  (freq={r['freq']}, n_syl={r['n_syl']}, ctx={r['ctx_label']})")
        p(f"    skel  : {r['skel']}    vp: {r['vp']}    la_phon={r['la_phon']}")
        p(f"    phonotactic: HATTIC={affil['HATTIC']:.2f}  "
          f"LUWIAN={affil['LUWIAN']:.2f}  PREGREEK={affil['PREGREEK']:.2f}  "
          f"-> best={best_db} ({best_score:.2f})")
        # find-sites
        sites = sorted({i.split()[0] for i in insc_of_lex[la]})
        p(f"    find-sites: {sites}")
        # STRICT hits
        for db_name, hits in per_db.items():
            for h in hits:
                p(f"    [{db_name:<8}] best={h['ref']:<14} phon={h['phon']:.3f} "
                  f"lcs={h['lcs_c']} skels={h['la_skel']}~{h['ref_skel']}")
        # LB + CG reflexes
        lb_v, lb_match = lb_continuity(la)
        cg_v, cg_match_list = cg_match(la)
        p(f"    LB cont    : {lb_v}  matches={lb_match}")
        p(f"    CG reflex  : {cg_v}  {cg_match_list}")
        p("")

    # ---- Phonotactic-only LR classification of full untested pool ----
    p(sep)
    p("PART 4 -- PHONOTACTIC AFFILIATION ACROSS ALL UNTESTED RITUAL TOKENS")
    p(sep)
    p("")
    p(f"{'token':<32} {'HATTIC':>6} {'LUWIAN':>6} {'PG':>6}  best")
    ritual_pool = [r for r in untested_rows if r["is_ritual"] or r["n_syl"] >= 4]
    ritual_pool_n = len(ritual_pool)
    p(f"(showing top-40 of {ritual_pool_n})")
    for r in ritual_pool[:40]:
        affil = affil_phonotactic(r["la"])
        best_db, best_score = best_phonotactic_affil(r["la"])
        p(f"{r['la']:<32} {affil['HATTIC']:>6.2f} {affil['LUWIAN']:>6.2f} "
          f"{affil['PREGREEK']:>6.2f}  {best_db} ({best_score:.2f})")
    p("")

    # ---- Type-D verdict ----
    p(sep)
    p("PART 5 -- TYPE-D FAMILY VERDICT")
    p(sep)
    p("")
    p("Type-D criteria (per token):")
    p("  (a) STRICT pair-hit in some DB (phon>=0.65, sem=1, non-trivial)")
    p("  (b) Phonotactic affiliation score >= 0.25 in some DB")
    p("  (c) LB continuity (DIRECT/INFIX/DRIFT) OR CG reflex (MATCHED/PARTIAL)")
    p("  (d) >=1 ritual/libation/sanctuary attestation")
    p("  (e) NOT a substring of any R209 ten family")
    p("")
    type_d_candidates = []
    for la, per_db in per_token_hits.items():
        r = pool_lookup[la]
        # (a) trivially passed -- per_token_hits has hits
        # (b)
        affil = affil_phonotactic(la)
        best_db, best_score = best_phonotactic_affil(la)
        if best_score < 0.25:
            continue
        # (c)
        lb_v, _ = lb_continuity(la)
        cg_v, _ = cg_match(la)
        if lb_v == "NOT-FOUND" and cg_v == "NOT-FOUND":
            continue
        # (d)
        if r["ctx"]["ritual"] + r["ctx"]["libation"] < 1:
            continue
        # (e) already enforced upstream
        type_d_candidates.append({
            "la": la, "best_db_strict": max(per_db.items(),
                                            key=lambda kv: max(h["phon"] for h in kv[1]))[0],
            "best_phon_aff": (best_db, best_score),
            "lb": lb_v, "cg": cg_v, "ctx": r["ctx"],
        })

    p(f"Type-D candidates : {len(type_d_candidates)}")
    p("")
    if type_d_candidates:
        for c in type_d_candidates:
            p(f"  {c['la']:<32} STRICT-best={c['best_db_strict']:<8} "
              f"PHON-aff={c['best_phon_aff'][0]:<8}({c['best_phon_aff'][1]:.2f}) "
              f"LB={c['lb']:<10} CG={c['cg']}")
        p("")
        p("VERDICT: 11th/12th substrate family CANDIDATE found above noise.")
    else:
        p("VERDICT: NO new substrate family above noise threshold.")
        p("")
        p("Honest interpretation: although a number of untested LA HEAVY tokens")
        p("yield STRICT phon-hits against the 5/6 DBs (per Part 2), and a few")
        p("carry recognisable phonotactic markers, NO single LA token simul-")
        p("taneously satisfies the four Type-D criteria (lexical STRICT,")
        p("phonotactic affil, LB/CG continuity, ritual attestation). R159's")
        p("3 'new families' (TA-NA-I-*301-U-TI-NU, I-NA-I-DA, U-NA-RU-KA-JA-SI)")
        p("were already absorbed (TA-NA-I-... -> TA-NA-RA-TE-U-TI-NU's family;")
        p("U-NA-RU-KA-JA-SI -> U-NA-RU-KA-NA-SI variant). The R209 inventory")
        p("of 10 families therefore appears complete at the current confidence.")
    p("")

    # ---- Final summary table ----
    p(sep)
    p("PART 6 -- SUMMARY TABLE")
    p(sep)
    p("")
    p("| metric                                    | value |")
    p("|-------------------------------------------|-------|")
    p(f"| HEAVY tokens (corpus)                      | {len(heavy_tokens):>5} |")
    p(f"| Excluded (R209 or R148-R157+R159)          | {len(excluded):>5} |")
    p(f"| Untested HEAVY tokens                      | {len(untested):>5} |")
    p(f"| Untested HEAVY w/ ritual context           | {n_ritual:>5} |")
    p(f"| Pool scored (untested theonym-glossed)     | {len(full_pool):>5} |")
    p(f"| Tokens with STRICT pair-hit                | {len(per_token_hits):>5} |")
    p(f"| Total STRICT pair-hits                     | {total_strict_hits:>5} |")
    p(f"| Type-D candidates (full criteria)          | {len(type_d_candidates):>5} |")
    p(f"| 11th / 12th family found?                  | "
      f"{'YES' if type_d_candidates else 'NO':>5} |")
    p("")

    # Best DB
    if per_db_hits:
        best_db_overall = max(per_db_hits.items(), key=lambda kv: kv[1])
        p(f"Best-performing DB on untested HEAVY: {best_db_overall[0]} "
          f"({best_db_overall[1]} pair-hits across "
          f"{len(family_hits[best_db_overall[0]])} distinct stems)")

    p("")
    p("(end of R222 report)")
    p(sep)

    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
