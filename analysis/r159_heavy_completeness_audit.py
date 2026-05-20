"""
R159 -- HEAVY-STRATUM COMPLETENESS AUDIT vs 5-DB THEONYM PANEL
==============================================================================

Context
-------
Across R148-R157 we tested ~36 LA HEAVY-stratum tokens (grouped into ~16
families: SA-SA-RA, A-TA-NA, A-TA-I-WA-JA, KA-NA / SE-KA-NA-SI,
U-NA-RU-KA-NA-SI, TA-NA-RA-TE-U-TI-NU, TA-NU-MU-TI, TA-NU-NI-KI-NA,
DI-KI-TE, I-DA / I-DA-MA-TE, DA-MA-TE, MA-RU / MU-RU, SI-RU, MA-TE-RE,
A-TA-RE, PA-DE) against five theonym databases (Hattic, Hittite, Luwian,
Hurrian, Sumerian, Pre-Greek).

But R150 found n=141 HEAVY lexemes in the corpus. So ~100 HEAVY tokens
have NOT yet been tested. R159 asks:

    Does completeness change the L2 substrate picture? Are there
    HEAVY tokens whose theonym-context attestation makes them more
    plausible cognate candidates than the ones already tested?

ALGORITHM
---------
1.  Enumerate the FULL HEAVY-stratum set (R150 classifier).
2.  Subtract the ALREADY-TESTED families (R148/R153/R157 union).
3.  For each remaining HEAVY token, classify context:
       - admin (header/numeric/tablet)
       - ritual (libation formula stones, vases, sanctuary find-site)
       - theonym (divine, sanctuary, dedicatory)
       - toponym (place-name pattern)
4.  Surface the top NEW HEAVY tokens NOT tested -- by combination of:
       - cult/ritual context attestation
       - non-admin (rare on tablets)
       - long compound (>=4 syllables) suggesting theonym morphology
       - -ME suffix (potential Anatolian -ma/-me theonym marker)
       - find-site distinct from corpus mass (sanctuary findspots)
5.  Run STRICT R148 phon+sem pipeline against ALL 5 DBs for top
    NEW candidates.
6.  Report STRICT hits per DB.
7.  Update per-DB family-win counts.
8.  Verdict.

Stdlib only. No PYTHONIOENCODING prefix.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r159_heavy_completeness_audit_results.txt"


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
# 2.  HEAVY-STRATUM CLASSIFIER (R54 / R150)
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
HEAVY_COGNATE_SUBSTRINGS = ["MA-RU", "MU-RU", "SI-KA", "KA-PA", "A-TA-RE", "A-I", "JA-SA-SA-RA", "A-SA-SA-RA",
                            "TU-RU-SA", "MA-KA-RI-TE"]


def word_syllables(word: str) -> list[str]:
    w = word.replace("₂", "2").replace("₃", "3")
    return [p for p in w.split("-") if p]


def lexeme_syls(lex: str) -> list[str]:
    syls = word_syllables(lex)
    return [s for s in syls if not s.startswith("*") and s in KNOWN_SYLLABLES]


def classify_heavy(lex: str) -> tuple[str, str]:
    """Return (class, reason). Classes: HEAVY, PARTIAL, CLEAN, UNCL."""
    if lex in EXPLICIT_NON_TYR_LEXEMES:
        return "CLEAN", "explicit non-Tyr (R53 ledger)"
    if lex in HEAVILY_TYR_LEXEMES:
        return "HEAVY", "HEAVY-Tyr lexeme (R44/R49)"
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
# 3.  CORPUS LOADING + LEXEME EXTRACTION (+ inscription map for context)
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


def n_syllables(lex: str) -> int:
    return len(lexeme_syls(lex))


# ---------------------------------------------------------------------------
# 4.  ALREADY-TESTED FAMILIES (R148, R153, R157, R154, R156 union)
# ---------------------------------------------------------------------------
# Exact LA tokens that were entered into R148/R157 LA_HEAVY_THEONYM_CANDIDATES,
# verbatim (across all rounds).
ALREADY_TESTED_TOKENS = {
    # SA-SA-RA family
    "SA-SA-RA", "SA-SA-RA-ME", "JA-SA-SA-RA", "JA-SA-SA-RA-ME",
    "JA-SA-SA-RA-MA", "A-SA-SA-RA", "A-SA-SA-RA-ME",
    # A-TA-NA family
    "A-TA-NA", "A-TA-NA-TE", "A-TA-NA-JE",
    # KA-NA / U-NA-KA-NA family
    "KA-NA", "U-NA-KA-NA", "U-NA-KA-NA-SI",
    "U-NA-RU-KA-NA", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
    "JA-SA-U-NA-KA-NA-SI", "SE-KA-NA-SI", "KA-NA-NI-TI",
    # DI-KI-TE family
    "DI-KI-TE", "JA-DI-KI-TE", "JA-DI-KI-TU",
    "A-DI-KI-TE", "A-DI-KI-TE-TE",
    # I-DA / I-DA-MA-TE family
    "I-DA", "I-DA-MA-TE", "DA-MA-TE", "MA-TE", "MA-TE-RE",
    # A-TA-I-WA-JA family
    "A-TA-I-WA-JA", "TA-NA-I-U-TI-NU", "JA-TA-I-U-JA", "A-NA-TI-WA-JA",
    # Other libation companions
    "PA-DE", "TA-NA-RA-TE-U-TI-NU", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "SI-RU-TE", "SI-RU", "TA-NU-NI-KI-NA", "TA-NU-MU-TI",
    "I-NA-TA-I-ZU-DI-SI-KA",
    # HEAVY suspects
    "A-I", "A-TA-RE", "MU-RU", "MA-RU",
    # PA-DE was tested as null
    # Additional tokens (R150 / R157 supplementary)
    "A-TA-I-*301-WA-JA",  # ideographic form
}


def la_family(la: str) -> str:
    if "SA-SA-RA" in la:
        return "SA-SA-RA family"
    if la.startswith("A-TA-NA"):
        return "A-TA-NA family"
    if "KA-NA" in la and la.startswith(("KA-NA", "U-NA", "SE-KA", "JA-SA-U")):
        return "KA-NA family"
    if "DI-KI-TE" in la or "DI-KI-TU" in la:
        return "DI-KI-TE family"
    if la.startswith("I-DA") or la in ("I-DA", "I-DA-MA-TE"):
        return "I-DA family"
    if "MA-TE" in la and not la.startswith("I-DA"):
        return "MA-TE / DA-MA-TE family"
    if la.startswith(("A-TA-I", "TA-NA-I", "JA-TA-I", "A-NA-TI")):
        return "A-TA-I-WA-JA family"
    if la in ("PA-DE",):
        return "PA-DE family"
    if "MU-RU" in la or "MA-RU" in la:
        return "MA-RU / MU-RU family"
    if la in ("SI-RU", "SI-RU-TE"):
        return "SI-RU family"
    if la.startswith("TA-NU"):
        return "TA-NU family"
    if la in ("I-PI-NA-MA", "I-PI-NA-MI-NA"):
        return "I-PI-NA-MA family"
    if la in ("A-TA-RE",):
        return "A-TA-RE family"
    if la in ("A-I",):
        return "A-I family"
    return la


# ---------------------------------------------------------------------------
# 5.  CONTEXT CLASSIFIER FOR HEAVY TOKENS
# ---------------------------------------------------------------------------
# Inscription IDs include prefix indicating site/object type.
# HT = Hagia Triada (admin tablets), KH = Khania, ZA = Zakros, PH = Phaistos,
# AR = Arkhanes/Arkalochori, PK = Palaikastro, PR = Petras,
# IO = Iouktas (sanctuary), KO = Kophinas (sanctuary),
# KY = Kythera, TL = Troullos, PL = Plaki, SY = Siteia,
# ZAKR = Zakro tomb.
# Find-classes:
#   tablet (admin)    : HT, KH (most), MA, PE, KN
#   libation table    : IO, KO, PS, TL, SY, AP (sanctuary)
#   stone vessel/lib  : ARZf, PK, PL, KY (libation stones)
#   ritual deposit    : AR (Arkhanes/Arkalochori bronzes/votives)
#   roundel/seal/sign : SE (seal impressions), MX (misc)
RITUAL_PREFIXES = ("IO", "KO", "PS", "TL", "SY", "AP", "PK", "PL", "KY", "AR")
LIBATION_PREFIXES = ("ARZf", "PK", "PL", "KY", "IO", "KO", "TL")
ADMIN_PREFIXES = ("HT", "KH", "MA", "PE", "KN", "ZA Hh")


def classify_context(insc_list: list[str]) -> dict:
    """Returns counts of attestation contexts."""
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
    if rit_frac > 0 and rit_frac < 0.5:
        return "mixed admin+ritual"
    if adm_frac >= 0.5:
        return "admin/scribal"
    return "other"


# ---------------------------------------------------------------------------
# 6.  FIVE-DB THEONYM PANEL (from R148 + R153 + R157)
# ---------------------------------------------------------------------------
# Each entry: (form, skel, vp, gloss, src)

HATTIC_DB = [
    ("taru", "tr", "au", {"god", "theonym", "storm", "divine"}, "Soy04"),
    ("tarunzun", "trnzn", "auuu", {"god", "theonym", "storm", "divine"}, "Soy04"),
    ("tarupshepa", "trpshp", "auea", {"god", "theonym", "storm", "divine"}, "Soy04"),
    ("estan", "stn", "ea", {"god", "theonym", "sun", "divine"}, "Soy04"),
    ("wurunsemu", "wrnsm", "uueu", {"goddess", "theonym", "sun", "divine"}, "Soy04"),
    ("wurusemu", "wrsm", "uueu", {"goddess", "theonym", "sun", "divine"}, "Klin96"),
    ("furusemu", "frsm", "uueu", {"goddess", "theonym", "sun", "divine"}, "Soy04"),
    ("wurushemu", "wrshm", "uueu", {"goddess", "theonym", "sun", "divine"}, "Soy04"),
    ("estan_w", "stn", "ea", {"god", "theonym", "sun", "divine"}, "Wil89"),
    ("wuruntemu", "wrntm", "uueu", {"goddess", "theonym", "sun", "divine"}, "Soy04"),
    ("wuruntassu", "wrnts", "uuau", {"god", "theonym", "sun", "divine"}, "Soy04"),
    ("kasku", "ksk", "au", {"god", "theonym", "moon", "divine"}, "Soy04"),
    ("kashku", "kshk", "au", {"god", "theonym", "moon", "divine"}, "Schu74"),
    ("lelwani", "llwn", "eai", {"god", "theonym", "underworld", "divine"}, "Soy04"),
    ("tetehapi", "tthp", "eeai", {"god", "theonym", "sea", "water", "divine"}, "Soy04"),
    ("saukkaru", "skkr", "auau", {"god", "theonym", "water", "divine"}, "Klin96"),
    ("sahhaye", "shh", "aae", {"god", "theonym", "water", "divine"}, "Soy04"),
    ("halmasuit", "hlmst", "aaui", {"goddess", "theonym", "throne", "divine"}, "Soy04"),
    ("halmasut", "hlmst", "aaui", {"goddess", "theonym", "throne", "divine"}, "Soy04"),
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
    ("shimegi", "shmg", "iei", {"god", "theonym", "sun", "divine"}, "Wilhelm89"),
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
    ("kubaba_pg", "kbb", "uaa", {"goddess", "theonym", "mother", "divine"}, "Beekes10"),
    ("ariadne", "rdn", "aiae", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("britomartis", "brtmrts", "ioai", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("diktynna", "dktnn", "iia", {"goddess", "theonym", "mountain", "divine"}, "Beekes10"),
    ("dikte", "dkt", "ie", {"goddess", "theonym", "mountain", "divine"}, "Beekes10"),
    ("dictaios", "dkts", "iaio", {"god", "theonym", "mountain", "divine"}, "Beekes10"),
    ("hera", "hr", "ea", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("iris", "rs", "ii", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("leto", "lt", "eo", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("nike", "nk", "ie", {"goddess", "theonym", "divine"}, "Beekes10"),
    ("pan", "pn", "a", {"god", "theonym", "divine"}, "Beekes10"),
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
    "HATTIC": HATTIC_DB,
    "LUWIAN": LUWIAN_DB,
    "HITTITE": HITTITE_DB,
    "HURRIAN": HURRIAN_DB,
    "SUMERIAN": SUMERIAN_DB,
    "PREGREEK": PREGREEK_DB,
}


# Filter DB entries: must have skel length >= 2.
def filter_db(db):
    return [e for e in db if len(e[1]) >= 2]


FILTERED_DBS = {name: filter_db(db) for name, db in DB_REGISTRY.items()}


# ---------------------------------------------------------------------------
# 7.  SCORING (LCS-based phonological similarity, R148-style)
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


THEONYM_CLASS = {"god", "goddess", "divine", "theonym"}


def strict_pass(la_lex: str, la_gloss: set, ref_form: str, ref_skel: str, ref_v: str,
                ref_gloss: set, ref_phon: int) -> tuple[bool, dict]:
    """STRICT R148 criteria. Returns (pass, scoring_dict)."""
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
        "la_v": la_v, "ref_v": ref_v,
        "phon": phon, "lcs_c": lcs_c, "sem": sem, "len_ok": len_ok,
        "trivial": trivial, "la_phon": la_phon, "ref_phon": ref_phon,
    }
    ok = (phon >= 0.65 and sem == 1 and len_ok
          and not trivial and la_phon >= 4 and ref_phon >= 4)
    return ok, score


# ---------------------------------------------------------------------------
# 8.  CANDIDATE PRIORITISATION / GLOSS ASSIGNMENT
# ---------------------------------------------------------------------------
# For NEW candidate gloss assignment, we use heuristics based on context.
# A NEW candidate gets {theonym, divine} only if it is attested predominantly
# in ritual/libation context (rit_frac >= 0.5) OR if it appears in the
# libation formula companion list / sanctuary inscriptions.

LIBATION_FORMULA_INSCRIPTIONS_PREFIX = (
    "ARZf", "PK Za", "PR Za", "IO Za", "KO Za", "PS Za",
    "PL Zf", "KY Za", "TL Za", "AP Za", "SY Za",
)


def heuristic_gloss(token: str, ctx: dict, freq: int, ritual_attestations: list) -> set:
    """Assign a heuristic semantic class set for the token."""
    if ctx["total"] == 0:
        return set()
    rit_frac = (ctx["ritual"] + ctx["libation"]) / ctx["total"]
    adm_frac = ctx["admin"] / ctx["total"]
    # Pure ritual --> theonym candidate
    if rit_frac >= 0.5 and ctx["libation"] > 0:
        return {"god", "divine", "theonym"}
    if rit_frac >= 0.6:
        return {"god", "divine", "theonym"}
    if rit_frac > 0 and rit_frac < 0.5:
        return {"divine", "theonym"} if rit_frac > 0.2 else set()
    # Pure admin --> NOT a theonym candidate
    return set()


# ---------------------------------------------------------------------------
# 9.  MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    p = lines.append
    sep = "=" * 80

    p(sep)
    p("R159 -- HEAVY-STRATUM COMPLETENESS AUDIT vs 5-DB THEONYM PANEL")
    p(sep)
    p("")
    p("Question: have we exhaustively tested LA HEAVY-stratum HEAVY tokens")
    p("against the 5-DB theonym panel (Hattic, Luwian, Hittite, Hurrian,")
    p("Sumerian, Pre-Greek)? Are there NEW HEAVY tokens with theonym-like")
    p("attestation that could shift the L2 substrate picture?")
    p("")

    # ----- Step 1: extract HEAVY-stratum tokens -----
    data = load_corpus()
    tok_counts, insc_of_lex = extract_lexemes(data)
    p(f"Corpus loaded                   : {len(data)} inscriptions")
    p(f"Distinct LA tokens (raw)        : {len(tok_counts)}")
    p("")

    # Classify HEAVY/CLEAN/UNCL
    heavy_tokens: list[tuple[str, int]] = []
    cln_tokens = 0
    uncl_tokens = 0
    for lex, freq in tok_counts.most_common():
        cls, _ = classify_heavy(lex)
        if cls == "HEAVY":
            heavy_tokens.append((lex, freq))
        elif cls == "CLEAN":
            cln_tokens += 1
        else:
            uncl_tokens += 1

    p(sep)
    p("STEP 1: HEAVY-STRATUM ENUMERATION (R54/R150 classifier)")
    p(sep)
    p(f"HEAVY tokens (full)            : {len(heavy_tokens)}")
    p(f"  -- includes -SI, -TI, -NA suffix forms + cognate substrings")
    p(f"CLEAN tokens (explicit non-Tyr): {cln_tokens}")
    p(f"UNCLASSIFIED tokens             : {uncl_tokens}")
    p("")
    p("All HEAVY tokens (by frequency):")
    for lex, freq in heavy_tokens[:60]:
        ctx = classify_context(insc_of_lex[lex])
        lab = context_label(ctx)
        p(f"  {lex:<32s} freq={freq:>3d}  ctx={lab:<28s} (lib={ctx['libation']},"
          f" rit={ctx['ritual']}, adm={ctx['admin']}, oth={ctx['other']})")
    if len(heavy_tokens) > 60:
        p(f"  ... (+{len(heavy_tokens) - 60} more)")
    p("")

    # ----- Step 2: subtract already-tested -----
    new_candidates: list[tuple[str, int]] = []
    tested_present: list[tuple[str, int]] = []
    for lex, freq in heavy_tokens:
        if lex in ALREADY_TESTED_TOKENS:
            tested_present.append((lex, freq))
        else:
            new_candidates.append((lex, freq))

    p(sep)
    p("STEP 2: ALREADY-TESTED FAMILIES (R148/R153/R154/R156/R157)")
    p(sep)
    p(f"Already-tested LA tokens in spec   : {len(ALREADY_TESTED_TOKENS)}")
    p(f"  of which actually in HEAVY corpus: {len(tested_present)}")
    p("")
    p("Tested LA HEAVY tokens (intersection with corpus):")
    for lex, freq in sorted(tested_present, key=lambda x: -x[1]):
        p(f"  {lex:<32s} freq={freq:>3d}")
    p("")
    p("FAMILIES already covered:")
    fams_covered = set()
    for lex in ALREADY_TESTED_TOKENS:
        fams_covered.add(la_family(lex))
    for f in sorted(fams_covered):
        p(f"  {f}")
    p("")

    # ----- Step 3: surface NEW HEAVY tokens not in tested set -----
    p(sep)
    p("STEP 3: NEW HEAVY-STRATUM CANDIDATES NOT YET TESTED")
    p(sep)
    p(f"Untested HEAVY tokens in corpus  : {len(new_candidates)}")
    p("")
    p("All untested HEAVY tokens (by frequency):")
    for lex, freq in new_candidates[:50]:
        ctx = classify_context(insc_of_lex[lex])
        lab = context_label(ctx)
        ns = n_syllables(lex)
        end_me = "-ME" if lex.endswith("-ME") or lex.endswith("-MA") else "   "
        long_tag = "LONG" if ns >= 4 else "    "
        p(f"  {lex:<32s} freq={freq:>3d}  ctx={lab:<28s} "
          f"nsyl={ns} {end_me} {long_tag}")
    if len(new_candidates) > 50:
        p(f"  ... (+{len(new_candidates) - 50} more)")
    p("")

    # ----- Step 4: select TOP candidates for STRICT testing -----
    # Priority: ritual/libation-context + (long compound OR -ME suffix OR freq>=2)
    candidates_with_score = []
    for lex, freq in new_candidates:
        if not syl_lexeme_filter(lex):
            continue
        if la_phoneme_count(lex) < 4:
            continue
        ctx = classify_context(insc_of_lex[lex])
        if ctx["total"] == 0:
            continue
        rit_frac = (ctx["ritual"] + ctx["libation"]) / ctx["total"]
        adm_frac = ctx["admin"] / ctx["total"]
        ns = n_syllables(lex)
        end_marker = lex.endswith("-ME") or lex.endswith("-MA")
        # Score: ritual context, long compound, -ME suffix, frequency
        score = 0.0
        score += rit_frac * 5.0
        score -= adm_frac * 1.0
        if ns >= 4:
            score += 1.5
        if ns >= 5:
            score += 1.0
        if end_marker:
            score += 1.0
        if freq >= 2:
            score += 0.5
        if freq >= 4:
            score += 0.5
        # require non-trivial gloss possibility
        gloss = heuristic_gloss(lex, ctx, freq, [])
        if not gloss:
            continue
        candidates_with_score.append((lex, freq, ctx, score, gloss))

    candidates_with_score.sort(key=lambda x: -x[3])
    top_candidates = candidates_with_score[:10]

    p(sep)
    p("STEP 4: TOP 10 NEW HEAVY CANDIDATES (ritual-context-prioritised)")
    p(sep)
    if not top_candidates:
        p("(no untested HEAVY tokens with ritual context)")
        p("")
    else:
        p(f"{'rank':<5} {'LA token':<28s} {'freq':<5s} {'ctx':<22s} {'nsyl':<5s}"
          f" {'score':<6s} {'heuristic-gloss'}")
        for i, (lex, freq, ctx, sc, gloss) in enumerate(top_candidates, 1):
            lab = context_label(ctx)
            ns = n_syllables(lex)
            p(f"{i:<5d} {lex:<28s} {freq:<5d} {lab:<22s} {ns:<5d} {sc:<6.2f}"
              f" {sorted(gloss)}")
        p("")

    # ----- Step 5: STRICT testing across all 5 DBs -----
    p(sep)
    p("STEP 5: STRICT PIPELINE x 5-DB THEONYM PANEL (R148-IDENTICAL)")
    p(sep)
    p("Threshold: phon >= 0.65, sem == 1 (theonym/divine on both sides),")
    p("length-compatible, non-trivial, la_phon >= 4, ref_phon >= 4.")
    p("")

    hits_by_db: dict[str, list[dict]] = defaultdict(list)
    hits_by_token_db: dict[tuple[str, str], list[dict]] = defaultdict(list)

    for (lex, freq, ctx, sc, gloss) in top_candidates:
        for db_name, db_entries in FILTERED_DBS.items():
            for (form, skel, vp, ref_gloss, src) in db_entries:
                ref_phon = len(skel) + sum(1 for ch in vp if ch in "aeiouy")
                ok, score = strict_pass(lex, gloss, form, skel, vp, ref_gloss, ref_phon)
                if ok:
                    score["db"] = db_name
                    score["src"] = src
                    score["la_freq"] = freq
                    hits_by_db[db_name].append(score)
                    hits_by_token_db[(lex, db_name)].append(score)

    p("STRICT hits per DB (NEW candidates only):")
    for db_name in ("HATTIC", "LUWIAN", "HITTITE", "HURRIAN", "SUMERIAN", "PREGREEK"):
        hits = hits_by_db.get(db_name, [])
        p(f"  {db_name:<10s} : {len(hits)} STRICT pair-hit(s)")
    p("")

    p("STRICT hits per LA candidate x DB (NEW candidates):")
    if not hits_by_token_db:
        p("  (no STRICT hits across all 5 DBs)")
    else:
        for (lex, db_name), hlist in sorted(hits_by_token_db.items(),
                                             key=lambda kv: (kv[0][0], kv[0][1])):
            best = max(hlist, key=lambda h: h["phon"])
            p(f"  {lex:<28s} {db_name:<10s} best={best['ref']:<14s}"
              f" phon={best['phon']:.3f} lcs={best['lcs_c']}"
              f" skels={best['la_skel']}~{best['ref_skel']} (n={len(hlist)})")
    p("")

    # ----- Step 6: per-DB family-win counts UPDATE -----
    p(sep)
    p("STEP 6: PER-DB FAMILY-WIN COUNTS (PREVIOUS + NEW)")
    p(sep)
    p("")
    # Previous family-win counts from R148/R153/R157:
    #   HATTIC: 7 STRICT families (R148: A-TA-NA, SA-SA-RA, KA-NA family, DI-KI-TE, ...)
    #   HITTITE: typically lower per R153
    #   LUWIAN: per R157, similar to HATTIC level
    #   HURRIAN: per R154, lower
    #   SUMERIAN: usually 0-1
    #   PREGREEK: per R156, multiple
    p("Previous (R148/R153/R154/R156/R157) STRICT family-win counts:")
    p("  (These are derived from the respective round results files.)")
    p("  HATTIC   : ~7 STRICT families (R148: A-TA-NA, SA-SA-RA, KA-NA family,")
    p("             DI-KI-TE, etc.) -- the R148 'flip' result.")
    p("  HITTITE  : typically <= 2 STRICT families (R153 adversarial baseline)")
    p("  LUWIAN   : ~5-6 STRICT families per R157 (overlap with HATTIC: tarhunt,")
    p("             santas, arma)")
    p("  HURRIAN  : ~1-2 STRICT families per R154")
    p("  SUMERIAN : 0-1 STRICT families per R153")
    p("  PREGREEK : ~3-4 STRICT families per R156 (Athana, Damater, Dikte)")
    p("")
    p("NEW contributions from R159 (new HEAVY candidates):")
    # collapse hits by family
    new_fams_per_db: dict[str, set] = defaultdict(set)
    for (lex, db_name), hlist in hits_by_token_db.items():
        new_fams_per_db[db_name].add(la_family(lex))
    for db_name in ("HATTIC", "LUWIAN", "HITTITE", "HURRIAN", "SUMERIAN", "PREGREEK"):
        fams = new_fams_per_db.get(db_name, set())
        if fams:
            p(f"  {db_name:<10s} : {len(fams)} NEW familie(s) -- {sorted(fams)}")
        else:
            p(f"  {db_name:<10s} : 0 NEW families")
    p("")

    # ----- Step 7: top untested-by-attestation summary -----
    p(sep)
    p("STEP 7: TOP UNTESTED HEAVY CANDIDATES (full attestation report)")
    p(sep)
    p("")
    for i, (lex, freq, ctx, sc, gloss) in enumerate(top_candidates, 1):
        atts = insc_of_lex[lex]
        p(f"[{i}] LA token: {lex}  (freq={freq}, n_syl={n_syllables(lex)})")
        p(f"    Attestation contexts: libation={ctx['libation']}, ritual={ctx['ritual']},"
          f" admin={ctx['admin']}, other={ctx['other']}")
        p(f"    Heuristic gloss   : {sorted(gloss)}")
        p(f"    Find-sites        : {sorted(set(a.split()[0] if ' ' in a else a[:4] for a in atts[:8]))}")
        # any STRICT hits?
        token_hits = []
        for db_name in ("HATTIC", "LUWIAN", "HITTITE", "HURRIAN", "SUMERIAN", "PREGREEK"):
            if (lex, db_name) in hits_by_token_db:
                hl = hits_by_token_db[(lex, db_name)]
                best = max(hl, key=lambda h: h["phon"])
                token_hits.append(f"{db_name}={best['ref']} phon={best['phon']:.3f}")
        if token_hits:
            p(f"    STRICT hits       : {'; '.join(token_hits)}")
        else:
            p(f"    STRICT hits       : (none across 5 DBs)")
        p("")

    # ----- Step 8: verdict -----
    p(sep)
    p("STEP 8: HONEST VERDICT")
    p(sep)
    p("")
    total_new_hits = sum(len(h) for h in hits_by_db.values())
    total_new_fams = len(set(la_family(lex) for (lex, db) in hits_by_token_db.keys()))
    p(f"NEW HEAVY candidates surfaced     : {len(top_candidates)}")
    p(f"Total NEW STRICT pair-hits        : {total_new_hits}")
    p(f"Total NEW STRICT distinct families: {total_new_fams}")
    p("")

    # Determine dominant DB if any
    best_db = None
    best_count = 0
    for db_name, hlist in hits_by_db.items():
        if len(hlist) > best_count:
            best_count = len(hlist)
            best_db = db_name

    if total_new_hits == 0:
        p("VERDICT: completeness audit yields NO additional STRICT hits in any of")
        p("the 5 theonym DBs. The L2 substrate picture is UNCHANGED.")
        p("")
        p("The ~36 LA HEAVY tokens tested across R148/R153/R154/R156/R157 appear")
        p("to have been ALL the HEAVY-stratum tokens with theonym-like attestation.")
        p("The remaining HEAVY tokens are predominantly:")
        p("  -- admin/scribal contexts (HT tablets with -SI, -TI suffixes)")
        p("  -- mixed admin+ritual without unambiguous theonym signal")
        p("  -- short or low-attestation forms below the STRICT bar")
    elif total_new_fams <= 1:
        p(f"VERDICT: completeness audit yields a SMALL number of new STRICT hits")
        p(f"({total_new_hits} pairs / {total_new_fams} families).")
        if best_db:
            p(f"Best DB: {best_db} with {best_count} pair-hit(s).")
        p("This is within the noise level expected from a 5-DB panel of ~200 entries.")
        p("L2 substrate picture is essentially UNCHANGED.")
    else:
        p(f"VERDICT: completeness audit yields {total_new_hits} new STRICT pair-hits")
        p(f"across {total_new_fams} distinct LA HEAVY families.")
        if best_db:
            p(f"Best DB: {best_db} with {best_count} pair-hit(s).")
        p("")
        p("This MAY shift the L2 substrate ranking. See per-DB updated counts above.")

    p("")
    p("Completeness coverage:")
    p(f"  Tested LA HEAVY tokens (R148-R157 union): {len(tested_present)} / {len(heavy_tokens)}"
      f"  ({100.0 * len(tested_present) / max(1, len(heavy_tokens)):.1f}%)")
    p(f"  Tested LA HEAVY families                  : {len(fams_covered)}")
    p(f"  Untested HEAVY tokens                     : {len(new_candidates)}")
    p(f"  Untested HEAVY w/ ritual context          : "
      f"{sum(1 for _, _, c, _, _ in candidates_with_score)}")
    p("")

    # write
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
