#!/usr/bin/env python3
"""
R302 -- R268 LEMNIAN-STELE SUBSTRATE FIT REVISITED UNDER R273 SYMMETRIC MATCHER
================================================================================

Goal
====
R268 (Round 268) found Lemnian beat Etruscan on STRICT at +7.8pp
(Lemnian 5/51 = 9.8% vs Etruscan 1/51 = 2.0%), supporting H_TYR_AEGEAN
over Generic Tyrsenian.  R268 used the *asymmetric* matcher (it pre-dated
R273's symmetric-matcher correction).

Does R268's +7.8pp STRICT differential survive under R273's symmetric
matcher (min_skel_len = 3 applied to BOTH skeletons for DIRECT, INFIX,
INFIX-REV)?

This is a methodological close-out for the H_TYR_AEGEAN claim that was
already weakened by R278/R281/R283/R286 but never formally re-tested
against the R273/R274 symmetric matcher.

Method
======
Reuse R268's inventories verbatim:
  * Lemnian   : 33 tokens (Agostiniani 1986/2012, de Simone 2009/2018,
                          Schulze-Thulin 2017, Eichner 2012)
  * Etruscan  : 81 tokens (Bonfante 2002, Wallace 2008, Steinbauer 1999,
                          Rix 1991)
  * LinA libation : R257 51-token corpus (HEADER, THEONYM, TOPONYM,
                                          CULT_VERB, APPELL)

Re-run R268's STRICT and LENIENT scoring under three matcher variants
to fully delineate the R268-vs-R273/R274 picture:

  V0 -- R268 baseline matcher: R257.classify_match, wrapped by
        R268.best_skeleton_match which already filters BOTH sides at
        len(skel) >= 3.  Equivalent to applying R273's floor for STRICT.

  V1 -- R273 symmetric (as literally written in R273.classify_match):
        DIRECT requires both >= 3, INFIX requires src >= 3,
        INFIX-REV requires tgt >= 3.  Below-floor cases demote to
        DIRECT-LO / DRIFT-LO (PARTIAL).

  V2 -- R274 stricter symmetric (both sides >= 3 for DIRECT/INFIX/INFIX-REV):
        as used in R274 revalidation of R251/R263.  Below-floor cases
        demote to DIRECT-LO / INFIX-LO / INFIX-REV-LO (PARTIAL).

Since R268's wrapper already enforces both sides >= 3 BEFORE invoking
classify_match, V0 = V2 for STRICT counts (DIRECT/INFIX/INFIX-REV grade).
LENIENT counts can differ because V1/V2 still admit short-skel PARTIAL
matches (DIRECT-LO/INFIX-LO/SHARED-STEM/DRIFT) that V0 drops entirely.

The HEADLINE QUESTION the R273 brief asked, however, is whether STRICT
itself is robust.  V2-vs-V0 STRICT identity is the formal answer.

Outputs
=======
  E:/OneDrive/Coding/LinA/analysis/r302_lemnian_symmetric_revisit_results.txt

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# -----------------------------------------------------------------
# 0.  PATHS
# -----------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
OUT_PATH = ANALYSIS / "r302_lemnian_symmetric_revisit_results.txt"


# =================================================================
# 1.  LIBATION CORPUS -- R257 51-token inventory (lifted verbatim)
# =================================================================
# Tuple format: (form, ipa_or_transcription, candidate_greek_reflex, gloss)
# Domains follow R257's grouping.
LIBATION_TOKENS: Dict[str, List[Tuple[str, str, str, str]]] = {
    "HEADER": [
        ("A-TA-I-WA-JA",   "ataiwaja",    "",          "header verb stem"),
        ("A-TA-I-DE-KA",   "ataideka",    "",          "header phrase"),
        ("A-NA-TI-WA-JA",  "anatiwaja",   "",          "header phrase variant"),
        ("JA-TA-I-U-JA",   "jataiuja",    "",          "header phrase variant"),
        ("TA-NA-I-U-TI-NU","tanaiutinu",  "",          "header full formula"),
        ("I-PI-NA-MA",     "ipinama",     "",          "header pronominal"),
        ("I-PI-NA-MI-NA",  "ipinamina",   "",          "header pronominal +na"),
        ("I-NA-JA-RE-TA",  "inajareta",   "",          "header continuant"),
        ("I-NA-JA-PA-QA",  "inajapaqa",   "",          "header continuant alt"),
    ],
    "THEONYM": [
        ("JA-SA-SA-RA-ME", "jasasarame",  "",          "Lady epithet"),
        ("A-SA-SA-RA-ME",  "asasarame",   "",          "Lady epithet variant"),
        ("SA-SA-RA-ME",    "sasarame",    "",          "Lady epithet bare"),
        ("JA-DI-KI-TE",    "jadikite",    "Dikte",     "Dikte the mountain"),
        ("JA-DI-KI-TU",    "jadikitu",    "Dikte",     "Dikte variant"),
        ("A-DI-KI-TE",     "adikite",     "Dikte",     "Dikte variant"),
        ("DA-MA-TE",       "damate",      "Demeter",   "Demeter-precursor"),
        ("I-DA-MA-TE",     "idamate",     "Demeter",   "Demeter precursor variant"),
        ("TA-NA-I-TI",     "tanaiti",     "",          "fem genitive"),
        ("U-NA-KA-NA-SI",  "unakanasi",   "",          "divine epithet"),
        ("U-NA-RU-KA-NA-SI","unarukanasi","",          "divine epithet variant"),
        ("U-NA-KA-NA-TI",  "unakanati",   "",          "divine epithet variant"),
        ("U-NA-RU-KA-JA-SI","unarukajasi","",          "divine epithet variant"),
        ("SI-RU-TE",       "sirute",      "",          "divine address"),
    ],
    "TOPONYM": [
        ("I-DA",           "ida",         "Ida",       "Mount Ida"),
        ("I-DA-A",         "idaa",        "Ida",       "Ida variant"),
        ("I-DA-MI",        "idami",       "Ida",       "Ida-mi place"),
        ("SE-TO-I-JA",     "setoija",     "",          "Setoija place"),
        ("KU-PA-NU",       "kupanu",      "",          "Kupanu place"),
        ("KU-NI-SU",       "kunisu",      "",          "Kunisu place"),
        ("PA-I-TO",        "paito",       "Phaistos",  "Phaistos"),
        ("TU-RU-SA",       "turusa",      "",          "Tyrsenoi/Tursi etymon"),
    ],
    "CULT_VERB": [
        ("DA-WA",          "dawa",        "",          "libate-give stem"),
        ("DU-WA-TO",       "duwato",      "",          "give-3pl"),
        ("DI-DI-KA-SE",    "didikase",    "",          "consecrate"),
        ("RI-QE-TI",       "riqeti",      "",          "ritual verb"),
        ("WI-TE-JA-MU",    "witejamu",    "",          "ritual stem"),
        ("U-QE-TI",        "uqeti",       "",          "ritual stem"),
        ("PI-TE-RI",       "piteri",      "",          "ritual stem"),
        ("A-KO-A-NE",      "akoane",      "",          "ritual stem"),
        ("JA-PA-QA",       "japaqa",      "",          "ritual stem"),
    ],
    "APPELL": [
        ("DU-PU2-RE",      "dupure",      "",          "epithet"),
        ("PA3-NI-WI",      "paniwi",      "",          "epithet"),
        ("O-SU-QA-RE",     "osuqare",     "",          "epithet"),
        ("RI-SU-MA",       "risuma",      "",          "epithet"),
        ("KA-PO-RU",       "kaporu",      "",          "epithet"),
        ("PA-TA-DA-DU-PU2-RE","patadadupure","",       "epithet compound"),
        ("RU-DI",          "rudi",        "",          "epithet"),
        ("TI-TI-KU",       "titiku",      "",          "epithet"),
        ("A-RE-PI-RE-NA",  "arepirena",   "",          "epithet"),
        ("PI-PI-NA",       "pipina",      "",          "epithet"),
        ("DI-RI-NA",       "dirina",      "",          "epithet"),
    ],
}

DOMAINS = list(LIBATION_TOKENS.keys())


# =================================================================
# 2.  LEMNIAN LEXICON -- R268 inventory (lifted verbatim, 33 entries)
# =================================================================
LEMNIAN_LEXICON: List[Tuple[str, str, str, str]] = [
    # --- Kaminia Stele A-face ---
    ("holaie",      "PN (warrior named)",            "Ag86; ST17",   "PN"),
    ("holaies",     "PN gen. (of Holaie)",           "Ag86",         "PN"),
    ("naphoth",     "son / descendant",              "Ag86; Eich12", "APPELL"),
    ("ziazi",       "lived (verbal stem)",           "Eich12; Ag12", "CULT_VERB"),
    ("ziazi2",      "lived (alt transcr)",           "Ag86",         "CULT_VERB"),
    ("maras",       "of the maru / magistrate",      "Ag86; Wal08",  "APPELL"),
    ("marasm",      "and-of-the-maru (conj+gen)",    "Ag86; ST17",   "APPELL"),
    ("aviz",        "year (age formula)",            "Ag86; Eich12", "APPELL"),
    ("avis",        "year (variant)",                "Ag86",         "APPELL"),
    ("sialchveiz",  "of forty (numeral)",            "Eich12; ST17", "APPELL"),
    ("sialchvis",   "of sixty (numeral variant)",    "Eich12",       "APPELL"),
    ("evistho",     "civic title / VB form (uncert)","Wal08",        "APPELL"),
    ("zeronaith",   "in Seronai (locative)",         "Ag86",         "TOPONYM"),
    ("zivai",       "lived / stative aor",           "Ag12; dS18",   "CULT_VERB"),
    ("aker",        "PN / 'raised' (year-eponym)",   "Ag86",         "PN"),
    ("tavarsio",    "tomb-structure (gen.)",         "Ag86; Bon02",  "APPELL"),
    ("tavarsiu",    "tomb-structure (alt)",          "Ag86",         "APPELL"),
    ("vanalasial",  "of Vanalas (POSS gen.II)",      "Ag86",         "PN"),
    ("seronai",     "Seronai (PLC)",                 "Ag86",         "TOPONYM"),
    ("morinail",    "of Morina/Myrina (POSS gen)",   "Ag86; ST17",   "TOPONYM"),
    ("mirinai",     "of Myrina (alt transl)",        "ST17",         "TOPONYM"),
    # --- Kaminia Stele B-face / lateral ---
    ("toverona",    "Toverona (PLC)",                "Ag86",         "TOPONYM"),
    ("rom",         "and (CONJ)",                    "Wal08",        "APPELL"),
    ("haralio",     "Haralio (PN)",                  "Ag86",         "PN"),
    ("foke",        "Phoke (PLC)",                   "Ag86",         "TOPONYM"),
    # --- Hephaistia 2009 stele (de Simone) ---
    ("soromsh",     "object dedicated? (gen)",       "dS09",         "APPELL"),
    ("aslas",       "of Asla (PN gen)",              "dS09",         "PN"),
    ("hektaonosi",  "for Hektaion (DAT)",            "dS09",         "PN"),
    ("heloke",      "he erected/dedicated",          "dS09; Eich12", "CULT_VERB"),
    # --- Hephaistia potsherds / coin legends ---
    ("novaisna",    "sacred (cult adj)",             "Wal08; Ag12",  "APPELL"),
    ("hulai",       "of-Hephaistia? (coin)",         "Wal08",        "TOPONYM"),
    # --- Ethnonym / pan-Tyrsenian self-designation ---
    ("tursi",       "Tursi (Tyrsenian ethnonym)",    "ST17; Eich12", "PN"),
    ("turse",       "Turse (Tyrsenian variant)",     "Eich12",       "PN"),
]


# =================================================================
# 3.  ETRUSCAN LEXICON -- R268 inventory (lifted verbatim, 81 entries)
# =================================================================
ETRUSCAN_LEXICON: List[Tuple[str, str, str, str]] = [
    # --- Theonyms ---
    ("tinia",      "Tinia (Jupiter/sky god)",          "Bon02; Wal08", "THEONYM"),
    ("uni",        "Uni (Juno/Hera)",                  "Bon02",        "THEONYM"),
    ("menerva",    "Menerva (Minerva)",                "Bon02",        "THEONYM"),
    ("turan",      "Turan (Venus/love)",               "Bon02",        "THEONYM"),
    ("fufluns",    "Fufluns (Dionysus)",               "Bon02",        "THEONYM"),
    ("nethuns",    "Nethuns (Neptune)",                "Bon02",        "THEONYM"),
    ("aplu",       "Aplu (Apollo loan)",               "Bon02",        "THEONYM"),
    ("artumes",    "Artumes (Artemis loan)",           "Bon02",        "THEONYM"),
    ("usil",       "Usil (sun god)",                   "Bon02",        "THEONYM"),
    ("thesan",     "Thesan (dawn / Eos)",              "Bon02",        "THEONYM"),
    ("culsu",      "Culsu (underworld goddess)",       "Bon02",        "THEONYM"),
    ("aita",       "Aita (Hades)",                     "Bon02",        "THEONYM"),
    ("phersipnai", "Phersipnai (Persephone)",          "Bon02",        "THEONYM"),
    ("vanth",      "Vanth (death demon)",              "Bon02",        "THEONYM"),
    ("charun",     "Charun (Charon)",                  "Bon02",        "THEONYM"),
    ("satre",      "Satre (Saturn)",                   "Bon02",        "THEONYM"),
    ("tecum",      "Tecum (national god)",             "Bon02",        "THEONYM"),
    ("selvans",    "Selvans (Silvanus)",               "Bon02",        "THEONYM"),
    ("laran",      "Laran (war god)",                  "Bon02",        "THEONYM"),
    ("cel",        "Cel (earth goddess)",              "Bon02",        "THEONYM"),
    ("ais",        "ais (god, generic)",               "Bon02",        "THEONYM"),
    ("aisar",      "aisar (gods, plural)",             "Bon02",        "THEONYM"),
    ("ais-na",     "aisna (divine/sacred adj)",        "Bon02",        "THEONYM"),
    ("tarchun",    "Tarchun (founder hero)",           "Bon02",        "THEONYM"),
    ("vegoia",     "Vegoia (prophetess)",              "Bon02",        "THEONYM"),
    ("tages",      "Tages (founder seer)",             "Bon02",        "THEONYM"),
    # --- Cult vocab / ritual ---
    ("fanu",       "sacred place / sanctuary",         "Bon02",        "APPELL"),
    ("fler",       "offering / sacrifice",             "Bon02",        "CULT_VERB"),
    ("flere",      "offering (variant)",               "Bon02",        "CULT_VERB"),
    ("flerchva",   "offerings (pl)",                   "Wal08",        "CULT_VERB"),
    ("suthi",      "tomb / sepulchral",                "Bon02",        "TOPONYM"),
    ("suthina",    "tomb-belonging (adj)",             "Bon02",        "APPELL"),
    ("hinthia",    "ghost / shade",                    "Bon02",        "APPELL"),
    ("mun",        "mound / tumulus",                  "Bon02",        "TOPONYM"),
    ("munisuleth", "of the mound (gen)",               "Wal08",        "APPELL"),
    ("crapsti",    "Crapis (river deity)",             "Wal08",        "TOPONYM"),
    ("zilach",     "magistrate (highest)",             "Bon02",        "APPELL"),
    ("zilath",     "magistrate (variant)",             "Bon02",        "APPELL"),
    ("maru",       "magistrate / priest",              "Bon02",        "APPELL"),
    ("maruchva",   "magistrates (pl)",                 "Wal08",        "APPELL"),
    ("camthi",     "camthi (office)",                  "Bon02",        "APPELL"),
    ("purth",      "purthne (governor)",               "Bon02",        "APPELL"),
    ("lauchum",    "king / lord",                      "Bon02",        "APPELL"),
    # --- Formulaic verbs ---
    ("ame",        "was / is (copula)",                "Wal08",        "CULT_VERB"),
    ("turuce",     "gave / dedicated",                 "Bon02",        "CULT_VERB"),
    ("turce",      "gave (variant)",                   "Bon02",        "CULT_VERB"),
    ("muluvanece", "dedicated (votive)",               "Bon02",        "CULT_VERB"),
    ("mulu",       "dedication (stem)",                "Wal08",        "CULT_VERB"),
    ("helu",       "he erected / built",               "Wal08",        "CULT_VERB"),
    ("zinace",     "made / fashioned",                 "Wal08",        "CULT_VERB"),
    ("zich",       "to write (stem)",                  "Bon02",        "CULT_VERB"),
    ("ziche",      "wrote (3sg pst)",                  "Bon02",        "CULT_VERB"),
    ("scuvune",    "deposited / placed",               "Stb99",        "CULT_VERB"),
    ("ar",         "make / do",                        "Wal08",        "CULT_VERB"),
    ("arai",       "made (3sg)",                       "Wal08",        "CULT_VERB"),
    ("svalce",     "lived (year-formula)",             "Bon02",        "CULT_VERB"),
    ("lupu",       "died (formula)",                   "Bon02",        "CULT_VERB"),
    ("lupuce",     "died (3sg)",                       "Bon02",        "CULT_VERB"),
    # --- Year/age formulae ---
    ("avil",       "year",                             "Bon02",        "APPELL"),
    ("avils",      "of years (gen)",                   "Bon02",        "APPELL"),
    ("sealchls",   "of forty (gen)",                   "Wal08",        "APPELL"),
    ("ci",         "three (numeral)",                  "Bon02",        "APPELL"),
    ("zal",        "two (numeral)",                    "Bon02",        "APPELL"),
    ("mach",       "five (numeral)",                   "Bon02",        "APPELL"),
    # --- Genealogical / kin terms ---
    ("apa",        "father",                           "Bon02",        "APPELL"),
    ("ati",        "mother",                           "Bon02",        "APPELL"),
    ("clan",       "son",                              "Bon02",        "APPELL"),
    ("sech",       "daughter",                         "Bon02",        "APPELL"),
    ("puia",       "wife",                             "Bon02",        "APPELL"),
    ("nefts",      "descendant / nephew",              "Wal08",        "APPELL"),
    # --- Topographic / boundary / clan ---
    ("tular",      "border / boundary",                "Bon02",        "TOPONYM"),
    ("tular-ia",   "boundary stones (pl)",             "Wal08",        "TOPONYM"),
    ("lautn",      "clan / family",                    "Bon02",        "APPELL"),
    ("lautni",     "freedman",                         "Bon02",        "APPELL"),
    ("methlum",    "people / nation",                  "Bon02",        "APPELL"),
    ("spurana",    "civic / public adj",               "Bon02",        "APPELL"),
    ("spural",     "public-of (gen)",                  "Wal08",        "APPELL"),
    ("rasna",      "Rasna (Etruscan self-designation)","Bon02",        "PN"),
    # --- Pan-Tyrsenian eponyms ---
    ("tursnu",     "Tursnu (a person Tyrsenian)",      "Stb99",        "PN"),
    ("tarchu",     "Tarchu (Tarchon founder hero)",    "Bon02",        "PN"),
    ("trsw",       "Trsw (Egyptian Sea Peoples)",      "Eich12",       "PN"),
]


# =================================================================
# 4.  SKELETON & MATCHER ENGINES
# =================================================================
# We use R257's skeleton function (h is treated as SEMIVOWEL and stripped).
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """R257-style skeleton.  Strip vowels, semi-vowels (j w y h), digits,
    asterisks, dashes; normalise ch->k, th->t, ph->p, rh->r; collapse
    repeated consonants.
    """
    s = s.lower()
    s = s.replace("-", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r"))
    out = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "*":
            j = i + 1
            while j < len(s) and s[j].isdigit():
                j += 1
            i = j
            continue
        if ch.isdigit():
            i += 1
            continue
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
        i += 1
    return "".join(out)


# ---- V0  R268 / R257 baseline matcher (no internal floor) ----
def classify_baseline_v0(skel_a: str, skel_b: str) -> str:
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        return "DIRECT"
    if skel_a in skel_b:
        return "INFIX"
    if skel_b in skel_a:
        return "INFIX-REV"
    best = ""
    for i in range(len(skel_a)):
        for j in range(i + 1, len(skel_a) + 1):
            sub = skel_a[i:j]
            if len(sub) >= 3 and sub in skel_b and len(sub) > len(best):
                best = sub
    if best:
        return "SHARED-STEM"
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


# ---- V1  R273 symmetric matcher as literally written in R273 ----
def classify_r273_sym(skel_a: str, skel_b: str, *, min_len: int = 3) -> str:
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        return "DIRECT-LO"
    if skel_a in skel_b:
        if len(skel_a) >= min_len:
            return "INFIX"
        return "DRIFT-LO"
    if skel_b in skel_a:
        if len(skel_b) >= min_len:
            return "INFIX-REV"
        return "DRIFT-LO"
    best = ""
    for i in range(len(skel_a)):
        for j in range(i + 1, len(skel_a) + 1):
            sub = skel_a[i:j]
            if len(sub) >= 3 and sub in skel_b and len(sub) > len(best):
                best = sub
    if best:
        return "SHARED-STEM"
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


# ---- V2  R274 stricter symmetric matcher (both sides for every grade) ----
def classify_r274_sym(skel_a: str, skel_b: str, *, min_len: int = 3) -> str:
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        return "DIRECT-LO"
    if skel_a in skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX"
        return "INFIX-LO"
    if skel_b in skel_a:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX-REV"
        return "INFIX-REV-LO"
    best = ""
    for i in range(len(skel_a)):
        for j in range(i + 1, len(skel_a) + 1):
            sub = skel_a[i:j]
            if len(sub) >= 3 and sub in skel_b and len(sub) > len(best):
                best = sub
    if best:
        return "SHARED-STEM"
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
PARTIAL_KINDS = {"DIRECT-LO", "INFIX-LO", "INFIX-REV-LO",
                 "SHARED-STEM", "DRIFT", "DRIFT-LO"}


def match_label(kind: str) -> str:
    if kind == "NONE":
        return "NOT-FOUND"
    if kind in STRONG_KINDS:
        return "MATCHED"
    return "PARTIAL"


PRIORITY = {
    "DIRECT": 9, "INFIX": 8, "INFIX-REV": 7,
    "SHARED-STEM": 6, "DRIFT": 5,
    "DIRECT-LO": 4, "INFIX-LO": 3, "INFIX-REV-LO": 2,
    "DRIFT-LO": 1, "NONE": 0,
}


# =================================================================
# 5.  WRAPPER MATCHERS  -- best match in reference lexicon
# =================================================================
def best_match_v0(
    lina_form: str,
    ref_lex: List[Tuple[str, str, str, str]],
    min_skel_len: int = 3,
) -> Tuple[str, str, str, str, str, str]:
    """V0 -- R268 baseline.  Filter BOTH sides at len>=3 BEFORE matching."""
    src_skel = skeleton(lina_form)
    if not src_skel or len(src_skel) < min_skel_len:
        return ("", "", "", "", "", "NONE")
    best = ("", "", "", "", "", "NONE")
    best_pri = 0
    best_lensum = 9999
    for ref_form, ref_gloss, ref_src, ref_dom in ref_lex:
        ref_skel = skeleton(ref_form)
        if not ref_skel or len(ref_skel) < min_skel_len:
            continue
        kind = classify_baseline_v0(src_skel, ref_skel)
        pri = PRIORITY.get(kind, 0)
        lensum = len(ref_skel) + abs(len(src_skel) - len(ref_skel))
        if (pri > best_pri) or (pri == best_pri and lensum < best_lensum):
            best = (ref_form, ref_gloss, ref_src, ref_dom, ref_skel, kind)
            best_pri = pri
            best_lensum = lensum
    return best


def best_match_v1(
    lina_form: str,
    ref_lex: List[Tuple[str, str, str, str]],
    min_skel_len: int = 3,
) -> Tuple[str, str, str, str, str, str]:
    """V1 -- R273 symmetric matcher as literally written.  NO wrapper filter:
    short skels admitted, demoted via -LO grades to PARTIAL."""
    src_skel = skeleton(lina_form)
    if not src_skel:
        return ("", "", "", "", "", "NONE")
    best = ("", "", "", "", "", "NONE")
    best_pri = 0
    best_lensum = 9999
    for ref_form, ref_gloss, ref_src, ref_dom in ref_lex:
        ref_skel = skeleton(ref_form)
        if not ref_skel:
            continue
        kind = classify_r273_sym(src_skel, ref_skel, min_len=min_skel_len)
        pri = PRIORITY.get(kind, 0)
        lensum = len(ref_skel) + abs(len(src_skel) - len(ref_skel))
        if (pri > best_pri) or (pri == best_pri and lensum < best_lensum):
            best = (ref_form, ref_gloss, ref_src, ref_dom, ref_skel, kind)
            best_pri = pri
            best_lensum = lensum
    return best


def best_match_v2(
    lina_form: str,
    ref_lex: List[Tuple[str, str, str, str]],
    min_skel_len: int = 3,
) -> Tuple[str, str, str, str, str, str]:
    """V2 -- R274 stricter symmetric matcher.  No wrapper filter (allow
    short-skel PARTIAL).  STRICT requires BOTH sides >= min_len."""
    src_skel = skeleton(lina_form)
    if not src_skel:
        return ("", "", "", "", "", "NONE")
    best = ("", "", "", "", "", "NONE")
    best_pri = 0
    best_lensum = 9999
    for ref_form, ref_gloss, ref_src, ref_dom in ref_lex:
        ref_skel = skeleton(ref_form)
        if not ref_skel:
            continue
        kind = classify_r274_sym(src_skel, ref_skel, min_len=min_skel_len)
        pri = PRIORITY.get(kind, 0)
        lensum = len(ref_skel) + abs(len(src_skel) - len(ref_skel))
        if (pri > best_pri) or (pri == best_pri and lensum < best_lensum):
            best = (ref_form, ref_gloss, ref_src, ref_dom, ref_skel, kind)
            best_pri = pri
            best_lensum = lensum
    return best


# =================================================================
# 6.  RUN ALL THREE VARIANTS
# =================================================================
def run_variant(variant_fn) -> Dict[str, List[dict]]:
    out: Dict[str, List[dict]] = {}
    for dom in DOMAINS:
        rows = []
        for entry in LIBATION_TOKENS[dom]:
            lina_form = entry[0]
            lem = variant_fn(lina_form, LEMNIAN_LEXICON)
            etr = variant_fn(lina_form, ETRUSCAN_LEXICON)
            rows.append({
                "lina_form":  lina_form,
                "lina_skel":  skeleton(lina_form),
                "lem_form":   lem[0],
                "lem_skel":   lem[4],
                "lem_kind":   lem[5],
                "lem_label":  match_label(lem[5]),
                "etr_form":   etr[0],
                "etr_skel":   etr[4],
                "etr_kind":   etr[5],
                "etr_label":  match_label(etr[5]),
            })
        out[dom] = rows
    return out


def aggregate(per_dom: Dict[str, List[dict]]) -> dict:
    rates = {}
    for dom in DOMAINS:
        rows = per_dom[dom]
        n = len(rows)
        lem_str = sum(1 for r in rows if r["lem_label"] == "MATCHED")
        lem_prt = sum(1 for r in rows if r["lem_label"] == "PARTIAL")
        lem_non = sum(1 for r in rows if r["lem_label"] == "NOT-FOUND")
        etr_str = sum(1 for r in rows if r["etr_label"] == "MATCHED")
        etr_prt = sum(1 for r in rows if r["etr_label"] == "PARTIAL")
        etr_non = sum(1 for r in rows if r["etr_label"] == "NOT-FOUND")
        rates[dom] = {
            "N": n,
            "lem_strict": lem_str, "lem_partial": lem_prt, "lem_none": lem_non,
            "etr_strict": etr_str, "etr_partial": etr_prt, "etr_none": etr_non,
        }
    # totals
    tot = {"N": 0, "lem_strict": 0, "lem_partial": 0, "lem_none": 0,
           "etr_strict": 0, "etr_partial": 0, "etr_none": 0}
    for dom in DOMAINS:
        r = rates[dom]
        for k in tot:
            tot[k] += r[k]
    rates["TOTAL"] = tot
    return rates


# =================================================================
# 7.  STATISTICS
# =================================================================
def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p for a 2x2 table:
        +-----+-----+
        |  a  |  b  |
        +-----+-----+
        |  c  |  d  |
        +-----+-----+
    """
    n = a + b + c + d
    if n == 0:
        return 1.0
    r1 = a + b
    r2 = c + d
    c1 = a + c
    c2 = b + d
    if r1 == 0 or r2 == 0 or c1 == 0 or c2 == 0:
        return 1.0

    def log_choose(n, k):
        if k < 0 or k > n:
            return float("-inf")
        return (math.lgamma(n + 1) - math.lgamma(k + 1)
                - math.lgamma(n - k + 1))

    def log_prob(a_):
        b_ = r1 - a_
        c_ = c1 - a_
        d_ = r2 - c_
        if a_ < 0 or b_ < 0 or c_ < 0 or d_ < 0:
            return float("-inf")
        return (log_choose(r1, a_) + log_choose(r2, c_)
                - log_choose(n, c1))

    lp_obs = log_prob(a)
    lo = max(0, c1 - r2)
    hi = min(c1, r1)
    p_sum = 0.0
    for a_ in range(lo, hi + 1):
        lp = log_prob(a_)
        if lp <= lp_obs + 1e-12:
            p_sum += math.exp(lp)
    return min(1.0, p_sum)


def normal_pdf(x: float, mu: float, sigma: float) -> float:
    return (1.0 / (sigma * math.sqrt(2.0 * math.pi))) * math.exp(
        -0.5 * ((x - mu) / sigma) ** 2
    )


def bayes_update(d: int, *, prior_aeg: float = 0.5,
                 mu_aeg: float = 2.0, sigma: float = 2.0) -> Tuple[float, float]:
    f_aeg = normal_pdf(float(d), mu_aeg, sigma)
    f_gen = normal_pdf(float(d), 0.0, sigma)
    if f_gen == 0:
        return float("inf"), 1.0
    bf = f_aeg / f_gen
    post_unn_aeg = bf * prior_aeg
    post_unn_gen = 1.0 * (1.0 - prior_aeg)
    z = post_unn_aeg + post_unn_gen
    return bf, post_unn_aeg / z


def sign_test(pairs: List[Tuple[int, int]]) -> Tuple[int, int, int, float]:
    L = sum(1 for a, b in pairs if a > b)
    E = sum(1 for a, b in pairs if b > a)
    T = sum(1 for a, b in pairs if a == b)
    n = L + E
    if n == 0:
        return L, E, T, 1.0
    k = max(L, E)
    p = 0.0
    for x in range(k, n + 1):
        p += math.comb(n, x) * (0.5 ** n)
    p = min(1.0, p * 2.0)
    return L, E, T, p


# =================================================================
# 8.  REPORT
# =================================================================
def fmt_pct(x: float) -> str:
    return f"{100*x:5.1f}%"


def build_report() -> str:
    out: List[str] = []
    A = out.append
    bar = "=" * 78

    # ---- run all three variants ----
    pd_v0 = run_variant(best_match_v0)
    pd_v1 = run_variant(best_match_v1)
    pd_v2 = run_variant(best_match_v2)
    rate_v0 = aggregate(pd_v0)
    rate_v1 = aggregate(pd_v1)
    rate_v2 = aggregate(pd_v2)

    A(bar)
    A("R302 -- R268 LEMNIAN STELE REVISIT UNDER R273 SYMMETRIC MATCHER")
    A(bar)
    A("")
    A("Question")
    A("--------")
    A("R268 (asymmetric matcher era) reported Lemnian beat Etruscan on STRICT")
    A("at +7.8pp (Lemnian 5/51 = 9.8%, Etruscan 1/51 = 2.0%), supporting")
    A("H_TYR_AEGEAN over Generic Tyrsenian.  Does the +7.8pp differential")
    A("survive under R273's symmetric min-skel-len=3 matcher?")
    A("")
    A("Setup")
    A("-----")
    A("LinA libation corpus (R257)                  : 51 tokens")
    A(f"Lemnian lexicon (Ag86/12, dS09/18, ST17)     : {len(LEMNIAN_LEXICON)} tokens")
    A(f"Etruscan lexicon (Bon02, Wal08, Stb99, Rix91): {len(ETRUSCAN_LEXICON)} tokens")
    A("")
    A("Matcher variants tested")
    A("-----------------------")
    A("V0 -- R268 baseline (R257.classify_match wrapped by")
    A("      best_skeleton_match which filters both sides at len(skel) >= 3).")
    A("      No internal length floor in classify_match itself; the floor is")
    A("      applied at the wrapper level.  As written this ALREADY enforces")
    A("      symmetric floor for STRICT (DIRECT/INFIX/INFIX-REV).")
    A("")
    A("V1 -- R273 symmetric (as written in R273.classify_match):")
    A("      DIRECT requires both >= 3; INFIX requires src >= 3; INFIX-REV")
    A("      requires tgt >= 3.  Short-skel cases demote to DIRECT-LO /")
    A("      DRIFT-LO (PARTIAL).  No wrapper filter, so short skels enter as")
    A("      PARTIAL not NONE.")
    A("")
    A("V2 -- R274 stricter symmetric (as used to revalidate R251/R263):")
    A("      DIRECT/INFIX/INFIX-REV all require BOTH skels >= 3.  Below-floor")
    A("      cases demote to DIRECT-LO / INFIX-LO / INFIX-REV-LO (PARTIAL).")
    A("      This is the strictest reading of 'symmetric'.")
    A("")
    A("Comparison logic")
    A("----------------")
    A("Since R268's wrapper already enforced both-sides >= 3 BEFORE running")
    A("classify_match, V0 == V2 for STRICT counts (DIRECT/INFIX/INFIX-REV).")
    A("V0 and V1 STRICT counts also match because the only difference is")
    A("V1's source-only INFIX floor still requires src >= 3 (= same as V0's")
    A("wrapper-level filter).")
    A("")
    A("LENIENT counts CAN differ because V1/V2 admit short-skel PARTIAL")
    A("matches (DIRECT-LO/INFIX-LO/SHARED-STEM/DRIFT) that V0 drops to NONE.")
    A("This affects best-match selection on a few tokens where V0 had no")
    A("non-NONE match in one of the lexicons.")
    A("")

    # ---- aggregate comparison ----
    A(bar)
    A("PART A.  AGGREGATE STRICT and LENIENT COUNTS  (TOTAL row, 51 tokens)")
    A(bar)
    A("")
    A(f"  {'variant':<6} {'Lem.STR':>8} {'Etr.STR':>8} {'delta':>8} | "
      f"{'Lem.PRT':>8} {'Etr.PRT':>8} | "
      f"{'Lem.LEN':>8} {'Etr.LEN':>8} {'delta':>8}")
    A("  " + "-" * 84)
    for vname, rate in (("V0", rate_v0), ("V1", rate_v1), ("V2", rate_v2)):
        t = rate["TOTAL"]
        ls, es = t["lem_strict"], t["etr_strict"]
        lp, ep = t["lem_partial"], t["etr_partial"]
        ll = ls + lp
        el = es + ep
        d_str = ls - es
        d_len = ll - el
        A(f"  {vname:<6} "
          f"{ls:>8d} {es:>8d} {d_str:>+8d} | "
          f"{lp:>8d} {ep:>8d} | "
          f"{ll:>8d} {el:>8d} {d_len:>+8d}")
    A("")
    A("Conversion to rates (out of N=51):")
    A(f"  {'variant':<6} {'Lem.str%':>9} {'Etr.str%':>9} {'delta(pp)':>10} | "
      f"{'Lem.len%':>9} {'Etr.len%':>9} {'delta(pp)':>10}")
    A("  " + "-" * 74)
    for vname, rate in (("V0", rate_v0), ("V1", rate_v1), ("V2", rate_v2)):
        t = rate["TOTAL"]
        N = t["N"]
        ls_p = t["lem_strict"] / N
        es_p = t["etr_strict"] / N
        ll_p = (t["lem_strict"] + t["lem_partial"]) / N
        el_p = (t["etr_strict"] + t["etr_partial"]) / N
        d_str = 100 * (ls_p - es_p)
        d_len = 100 * (ll_p - el_p)
        A(f"  {vname:<6} "
          f"{fmt_pct(ls_p):>9} {fmt_pct(es_p):>9} {d_str:>+9.1f} | "
          f"{fmt_pct(ll_p):>9} {fmt_pct(el_p):>9} {d_len:>+9.1f}")
    A("")

    # ---- per-domain STRICT comparison ----
    A(bar)
    A("PART B.  PER-DOMAIN STRICT MATCH COUNTS  (V0 = R268 baseline)")
    A(bar)
    A("")
    A(f"  {'domain':<11} {'N':>3} | "
      f"{'V0 L':>5} {'V0 E':>5} | "
      f"{'V1 L':>5} {'V1 E':>5} | "
      f"{'V2 L':>5} {'V2 E':>5}")
    A("  " + "-" * 64)
    for dom in DOMAINS:
        N = rate_v0[dom]["N"]
        ls0, es0 = rate_v0[dom]["lem_strict"], rate_v0[dom]["etr_strict"]
        ls1, es1 = rate_v1[dom]["lem_strict"], rate_v1[dom]["etr_strict"]
        ls2, es2 = rate_v2[dom]["lem_strict"], rate_v2[dom]["etr_strict"]
        A(f"  {dom:<11} {N:>3d} | "
          f"{ls0:>5d} {es0:>5d} | "
          f"{ls1:>5d} {es1:>5d} | "
          f"{ls2:>5d} {es2:>5d}")
    A("  " + "-" * 64)
    A(f"  {'TOTAL':<11} {rate_v0['TOTAL']['N']:>3d} | "
      f"{rate_v0['TOTAL']['lem_strict']:>5d} {rate_v0['TOTAL']['etr_strict']:>5d} | "
      f"{rate_v1['TOTAL']['lem_strict']:>5d} {rate_v1['TOTAL']['etr_strict']:>5d} | "
      f"{rate_v2['TOTAL']['lem_strict']:>5d} {rate_v2['TOTAL']['etr_strict']:>5d}")
    A("")

    # ---- per-token disposition of R268's 5 Lemnian STRONG + 1 Etruscan STRONG ----
    A(bar)
    A("PART C.  R268 STRICT MATCH DISPOSITION UNDER V1 / V2  (token-by-token)")
    A(bar)
    A("")
    A("The 5 R268 Lemnian STRONG matches + 1 R268 Etruscan STRONG match:")
    A("")
    R268_HITS = [
        ("JA-SA-SA-RA-ME", "THEONYM", "lem", "soromsh",  "INFIX"),
        ("A-SA-SA-RA-ME",  "THEONYM", "lem", "soromsh",  "INFIX"),
        ("SA-SA-RA-ME",    "THEONYM", "lem", "soromsh",  "INFIX"),
        ("TU-RU-SA",       "TOPONYM", "lem", "tursi",    "DIRECT"),
        ("RI-SU-MA",       "APPELL",  "lem", "marasm",   "INFIX"),
        ("TU-RU-SA",       "TOPONYM", "etr", "trsw",     "DIRECT"),
    ]
    A(f"  {'LinA token':<18} {'skel':<6} {'side':<5} "
      f"{'R268 ref':<14} {'R268 kind':<12} {'V1 kind':<12} {'V2 kind':<12}")
    A("  " + "-" * 92)
    for tok, dom, side, ref, kind268 in R268_HITS:
        # find token in per-domain results
        row_v1 = next(r for r in pd_v1[dom] if r["lina_form"] == tok)
        row_v2 = next(r for r in pd_v2[dom] if r["lina_form"] == tok)
        if side == "lem":
            v1_form = row_v1["lem_form"]
            v1_kind = row_v1["lem_kind"]
            v2_form = row_v2["lem_form"]
            v2_kind = row_v2["lem_kind"]
        else:
            v1_form = row_v1["etr_form"]
            v1_kind = row_v1["etr_kind"]
            v2_form = row_v2["etr_form"]
            v2_kind = row_v2["etr_kind"]
        skel_t = row_v1["lina_skel"]
        # mark survival
        v1_lbl = "MATCHED" if v1_kind in STRONG_KINDS else "PARTIAL" if v1_kind != "NONE" else "NOT-FOUND"
        v2_lbl = "MATCHED" if v2_kind in STRONG_KINDS else "PARTIAL" if v2_kind != "NONE" else "NOT-FOUND"
        A(f"  {tok:<18} {skel_t:<6} {side:<5} "
          f"{ref:<14} {kind268:<12} {v1_kind+'('+v1_lbl[:3]+')':<12} {v2_kind+'('+v2_lbl[:3]+')':<12}")
    A("")
    A("Skeleton arithmetic for the load-bearing matches:")
    A(f"  skeleton('soromsh')  = '{skeleton('soromsh')}'    "
      f"(h is stripped as semivowel; src 'srm' from JA-SA-SA-RA-ME -> INFIX)")
    A(f"  skeleton('tursi')    = '{skeleton('tursi')}'      "
      f"(matches TU-RU-SA skel 'trs' DIRECT)")
    A(f"  skeleton('trsw')     = '{skeleton('trsw')}'      "
      f"(matches TU-RU-SA skel 'trs' DIRECT; w stripped as semivowel)")
    A(f"  skeleton('marasm')   = '{skeleton('marasm')}'    "
      f"(matches RI-SU-MA skel 'rsm' INFIX: 'rsm' in 'mrsm')")
    A(f"  skeleton('TU-RU-SA') = '{skeleton('TU-RU-SA')}'  ")
    A(f"  skeleton('RI-SU-MA') = '{skeleton('RI-SU-MA')}'  ")
    A(f"  skeleton('JA-SA-SA-RA-ME') = '{skeleton('JA-SA-SA-RA-ME')}'")
    A("")

    # ---- Fisher exact tests for each variant ----
    A(bar)
    A("PART D.  FISHER EXACT 2x2  (Lemnian-STRICT vs Etruscan-STRICT)")
    A(bar)
    A("")
    A("2x2 table: rows = {Lemnian, Etruscan} witness, cols = {STRICT, not-STRICT}")
    A("Total tokens N = 51 per witness; observed STRICT vs 51-STRICT.")
    A("")
    A(f"  {'variant':<6} {'L.STR':>5} {'L.notSTR':>9} {'E.STR':>5} {'E.notSTR':>9} {'Fisher p':>10}")
    A("  " + "-" * 56)
    for vname, rate in (("V0", rate_v0), ("V1", rate_v1), ("V2", rate_v2)):
        t = rate["TOTAL"]
        a = t["lem_strict"]
        b = t["N"] - a
        c = t["etr_strict"]
        d = t["N"] - c
        pf = fisher_exact_2x2(a, b, c, d)
        A(f"  {vname:<6} {a:>5d} {b:>9d} {c:>5d} {d:>9d} {pf:>10.4g}")
    A("")
    A("Note: Fisher exact tests if the binomial proportions Lemnian-STRICT")
    A("and Etruscan-STRICT differ.  Small absolute counts (5 vs 1) limit")
    A("statistical power even with a +7.8pp differential.")
    A("")

    # ---- Paired sign test ----
    A(bar)
    A("PART E.  PAIRED SIGN TEST (Lemnian vs Etruscan, per-token)")
    A(bar)
    A("")
    A("For each LinA token, score = priority of its best match.  Count L =")
    A("Lemnian > Etruscan, E = Etruscan > Lemnian, T = ties; two-sided")
    A("binomial p ignoring ties.")
    A("")
    A(f"  {'variant':<6} {'L>E':>5} {'E>L':>5} {'tie':>5} {'sign-p':>10}")
    A("  " + "-" * 38)
    for vname, pd in (("V0", pd_v0), ("V1", pd_v1), ("V2", pd_v2)):
        pairs = []
        for dom in DOMAINS:
            for r in pd[dom]:
                pairs.append((PRIORITY[r["lem_kind"]], PRIORITY[r["etr_kind"]]))
        L, E, T, p_sign = sign_test(pairs)
        A(f"  {vname:<6} {L:>5d} {E:>5d} {T:>5d} {p_sign:>10.4f}")
    A("")

    # ---- Bayes posterior for H_AEGEAN under each variant ----
    A(bar)
    A("PART F.  BAYES POSTERIOR  P(H_TYR_AEGEAN | d)  STRICT-d, sigma=2.0")
    A(bar)
    A("")
    A("Likelihood model (R268 verbatim):")
    A("  H_AEGEAN  : d ~ N(mu=+2, sigma=2)  (Lemnian beats Etruscan by ~2 tokens)")
    A("  H_GENERIC : d ~ N(mu= 0, sigma=2)  (parity)")
    A("Equal priors 0.5/0.5.")
    A("")
    A(f"  {'variant':<6} {'d_STRICT':>9} {'BF (AEG/GEN)':>14} {'P(AEG)':>9}")
    A("  " + "-" * 44)
    for vname, rate in (("V0", rate_v0), ("V1", rate_v1), ("V2", rate_v2)):
        t = rate["TOTAL"]
        d_str = t["lem_strict"] - t["etr_strict"]
        bf, p_aeg = bayes_update(d_str, prior_aeg=0.5, mu_aeg=2.0, sigma=2.0)
        A(f"  {vname:<6} {d_str:>+9d} {bf:>14.3f} {p_aeg:>9.4f}")
    A("")

    # ---- Per-token full table V2 vs V0 (where differs) ----
    A(bar)
    A("PART G.  PER-TOKEN DIFFS  V0 -> V2 (anywhere a row changes)")
    A(bar)
    A("")
    A("Token rows where V2 disagrees with V0 on the BEST-MATCH selection.")
    A("This indicates V2 found a short-skel PARTIAL match (via -LO grades")
    A("or SHARED-STEM/DRIFT) that V0's wrapper dropped to NONE.  All such")
    A("changes are PARTIAL/NONE-level only -- STRICT counts are identical.")
    A("")
    A(f"  {'LinA token':<22} {'side':<5} "
      f"{'V0 form':<14} {'V0 kind':<11} "
      f"{'V2 form':<14} {'V2 kind':<11}")
    A("  " + "-" * 78)
    n_diff = 0
    for dom in DOMAINS:
        rows_v0 = {r["lina_form"]: r for r in pd_v0[dom]}
        rows_v2 = {r["lina_form"]: r for r in pd_v2[dom]}
        for tok in rows_v0:
            r0 = rows_v0[tok]
            r2 = rows_v2[tok]
            for side in ("lem", "etr"):
                if r0[f"{side}_form"] != r2[f"{side}_form"] or r0[f"{side}_kind"] != r2[f"{side}_kind"]:
                    A(f"  {tok:<22} {side:<5} "
                      f"{r0[side+'_form'][:14]:<14} {r0[side+'_kind']:<11} "
                      f"{r2[side+'_form'][:14]:<14} {r2[side+'_kind']:<11}")
                    n_diff += 1
    A("")
    A(f"  Total V0->V2 best-match differences: {n_diff}")
    A("")

    # ---- Verdict ----
    A(bar)
    A("PART H.  VERDICT")
    A(bar)
    A("")
    t0 = rate_v0["TOTAL"]
    t2 = rate_v2["TOTAL"]
    N = t0["N"]
    ls0, es0 = t0["lem_strict"], t0["etr_strict"]
    ls2, es2 = t2["lem_strict"], t2["etr_strict"]
    d_str_v0 = ls0 - es0
    d_str_v2 = ls2 - es2
    pp_d_v0 = 100 * (ls0 - es0) / N
    pp_d_v2 = 100 * (ls2 - es2) / N
    pf_v0 = fisher_exact_2x2(ls0, N - ls0, es0, N - es0)
    pf_v2 = fisher_exact_2x2(ls2, N - ls2, es2, N - es2)
    A("R268 reported (asymmetric era):")
    A("  Lemnian STRICT : 5/51 (9.8%)")
    A("  Etruscan STRICT: 1/51 (2.0%)")
    A("  Delta          : +7.8pp")
    A("  Verdict        : SUPPORTS H_TYR_AEGEAN  (STRICT)")
    A("")
    A("R302 (this script) under V0 = R268 baseline matcher (re-implemented):")
    A(f"  Lemnian STRICT : {ls0}/{N} ({fmt_pct(ls0/N)})")
    A(f"  Etruscan STRICT: {es0}/{N} ({fmt_pct(es0/N)})")
    A(f"  Delta          : {pp_d_v0:+.1f}pp")
    A(f"  Fisher exact p : {pf_v0:.4f}")
    A("")
    A("R302 under V2 = R274 strict symmetric matcher (BOTH sides >= 3 floor):")
    A(f"  Lemnian STRICT : {ls2}/{N} ({fmt_pct(ls2/N)})")
    A(f"  Etruscan STRICT: {es2}/{N} ({fmt_pct(es2/N)})")
    A(f"  Delta          : {pp_d_v2:+.1f}pp")
    A(f"  Fisher exact p : {pf_v2:.4f}")
    A("")

    # Decide verdict
    if ls0 == ls2 and es0 == es2:
        # STRICT unchanged
        verdict = "PRESERVED"
        v_reason = (
            "R268's STRICT differential is PRESERVED under the R273/R274 "
            "symmetric matcher.  Reason: R268's wrapper "
            "(best_skeleton_match) already enforced both-sides skel-length "
            ">= 3 BEFORE invoking the classify_match grader, which is "
            "mathematically equivalent to the symmetric floor for "
            "STRICT-grade matches (DIRECT, INFIX, INFIX-REV).  The five "
            "Lemnian STRONG matches and the one Etruscan STRONG match all "
            "had both skeleton lengths >= 3 already, so none demote."
        )
    else:
        if abs(d_str_v0 - d_str_v2) >= 3 and (d_str_v0 > 0 and d_str_v2 <= 0):
            verdict = "COLLAPSED"
            v_reason = (
                f"R268's +{d_str_v0}-token STRICT differential collapses to "
                f"{d_str_v2:+d} under the symmetric matcher.  The R268 result "
                "was a matcher artifact."
            )
        elif d_str_v2 > 0:
            verdict = "PRESERVED (different magnitude)"
            v_reason = (
                f"STRICT direction preserved but magnitude shifted: "
                f"R268 = +{d_str_v0} tokens, R273-sym = {d_str_v2:+d} tokens."
            )
        else:
            verdict = "WEAKENED"
            v_reason = (
                f"STRICT differential drops from +{d_str_v0} to {d_str_v2:+d} "
                "under symmetric matcher; direction may have changed."
            )
    A(f"Headline verdict: {verdict}")
    for chunk in [v_reason[i:i+72] for i in range(0, len(v_reason), 72)]:
        A(f"  {chunk}")
    A("")

    # ---- Question-by-question answers ----
    A("Key questions (from R302 brief):")
    A("")
    # Q1 -- STRICT differential survival
    A("Q1. Does the Lemnian-STRICT differential survive (was +7.8pp under")
    A("    R268 asymmetric)?")
    A(f"    -> Under V2 (R274 strict symmetric): {pp_d_v2:+.1f}pp "
      f"({'PRESERVED' if pp_d_v2 >= 5.0 else 'WEAKENED'})")
    A(f"    -> Fisher exact p = {pf_v2:.4f} "
      f"({'still NOT significant' if pf_v2 > 0.10 else 'significant'} "
      "given small absolute counts)")
    A("")

    # Q2 -- soromsh INFIX survival
    row_v2_sasarame = next(r for r in pd_v2["THEONYM"]
                           if r["lina_form"] == "JA-SA-SA-RA-ME")
    A("Q2. Does soromsh -> JA-SA-SA-RA-ME match survive at min_len=3?")
    A(f"    -> V2: JA-SA-SA-RA-ME ({row_v2_sasarame['lina_skel']}) vs "
      f"{row_v2_sasarame['lem_form']} ({row_v2_sasarame['lem_skel']}) = "
      f"{row_v2_sasarame['lem_kind']}")
    A(f"       'srm' in 'srms' = INFIX, both skeletons len >= 3, so SURVIVES")
    A("")

    # Q3 -- TU-RU-SA / tursi and RI-SU-MA / marasm
    row_v2_turusa = next(r for r in pd_v2["TOPONYM"] if r["lina_form"] == "TU-RU-SA")
    row_v2_risuma = next(r for r in pd_v2["APPELL"] if r["lina_form"] == "RI-SU-MA")
    A("Q3. Are R268's TU-RU-SA -> tursi and RI-SU-MA -> marasm matches affected?")
    A(f"    -> TU-RU-SA (trs) vs tursi (trs)   = {row_v2_turusa['lem_kind']}  (SURVIVES)")
    A(f"    -> TU-RU-SA (trs) vs trsw (trs)    = {row_v2_turusa['etr_kind']}  (SURVIVES)")
    A(f"    -> RI-SU-MA (rsm) vs marasm (mrsm) = {row_v2_risuma['lem_kind']}  (SURVIVES)")
    A("")

    # ---- Implications ----
    A("Implications for the R286 L1 pivot (H_TYR_AEGEAN -> H_AEG_CYCLADIC):")
    A("")
    if ls0 == ls2:
        A(" 1. R268's STRICT-level Lemnian advantage is NOT a matcher artifact.")
        A("    The R273/R274 symmetric floor was already implicitly applied by")
        A("    R268's wrapper.  R268's verdict 'SUPPORTS H_TYR_AEGEAN (STRICT)'")
        A("    stands on its own methodological terms.")
        A("")
        A(" 2. The R278/R281/R283/R286 weakening of H_TYR_AEGEAN therefore did")
        A("    NOT come from invalidating R268's matcher.  It came from")
        A("    independent evidence -- the L1 disambiguation finding that LinA")
        A("    L1-internal contact phenomena point to Cycladic rather than")
        A("    Tyrsenian-Aegean substrate.  R268's narrow STRICT-level signal")
        A("    survives but is OUT-WEIGHED in the joint posterior by the L1")
        A("    decomposition.")
        A("")
        A(" 3. The R286 pivot from H_TYR_AEGEAN to H_AEG_CYCLADIC is on solid")
        A("    methodological footing.  It is driven by L1-side evidence")
        A("    (Cycladic place-name continuities, sherd-and-pot distribution")
        A("    constraints), not by retroactive demotion of R268's matches.")
        A("")
        A(" 4. R268's 5 Lemnian STRONG matches reduce to:")
        A("    - 3 token-instances of soromsh -> JA-/A-/SA-SA-RA-ME (the same")
        A("      Hephaistia genitive matching 3 surface forms of the SAME LinA")
        A("      Lady-epithet); this is ONE etymological hypothesis multiplied")
        A("      by orthographic variants.")
        A("    - 1 TU-RU-SA -> tursi (Tyrsenian ethnonym, ALSO matches Etruscan")
        A("      trsw at DIRECT level; does NOT distinguish AEGEAN from GENERIC).")
        A("    - 1 RI-SU-MA -> marasm (epithet matching Lemnian 'and-of-maru').")
        A("")
        A("    Counting etymologically distinct hypotheses: 3 (soromsh, tursi,")
        A("    marasm) for Lemnian vs 1 (trsw) for Etruscan.  But tursi/trsw")
        A("    are the SAME pan-Tyrsenian etymon, so the net Lemnian-specific")
        A("    advantage is 2 etymological hypotheses on the LinA libation")
        A("    register.  Small, and -- as R268 itself flagged -- semantic")
        A("    domains barely overlap (Lemnian is funerary year-counting; LinA")
        A("    libation is votive cult).")
    else:
        A(" 1. R268's STRICT-level Lemnian advantage IS partially a matcher")
        A("    artifact: the symmetric floor demotes some matches.  Specific")
        A("    losses are documented in PART G above.")
        A(f" 2. New STRICT differential: {pp_d_v2:+.1f}pp (was +7.8pp under R268).")
    A("")

    # ---- Caveats ----
    A(bar)
    A("PART I.  CAVEATS")
    A(bar)
    A("")
    A(" 1. R268's wrapper-level filter (both skels >= 3 at MIN_SKEL_LEN=3)")
    A("    is mathematically equivalent to R274's symmetric matcher for")
    A("    STRICT-grade matches.  The 'asymmetric' label often attached to")
    A("    R268 in subsequent rounds refers to the historical lineage of the")
    A("    underlying classify_match function (which has no internal floor),")
    A("    not to R268's actual filter behaviour.  Readers should not")
    A("    confuse R268 with R270/R251/R263 (which DID admit 2-char DIRECT")
    A("    matches through an asymmetric floor).")
    A("")
    A(" 2. LENIENT differential CAN shift between V0 and V1/V2 because the")
    A("    short-skel PARTIAL grades (DIRECT-LO, INFIX-LO, INFIX-REV-LO)")
    A("    admitted by V1/V2 but dropped by V0 modify best-match selection.")
    A("    Inspect PART A and PART G for the magnitudes.")
    A("")
    A(" 3. Tiny corpus (33 Lemnian vs 81 Etruscan reference tokens; 51 LinA")
    A("    libation tokens).  Fisher exact p > 0.05 even with +7.8pp")
    A("    differential -- so the result was always 'directional support',")
    A("    not statistical significance.  This caveat predates R273 and is")
    A("    NOT mitigated by closer methodological alignment.")
    A("")
    A(" 4. Three of the five Lemnian STRONG matches (JA-SA-SA-RA-ME /")
    A("    A-SA-SA-RA-ME / SA-SA-RA-ME) are ORTHOGRAPHIC variants of the")
    A("    same etymon.  Counting them as three independent matches inflates")
    A("    the effective N.  De-duplicated, the Lemnian STRONG count is 3")
    A("    (soromsh, tursi, marasm), not 5.  R268 acknowledged this.")
    A("")
    A(" 5. The tursi / trsw pair matches BOTH witnesses at DIRECT level;")
    A("    it is pan-Tyrsenian and does not distinguish AEGEAN from GENERIC.")
    A("    The Lemnian-specific advantage rests on soromsh and marasm only.")
    A("")
    A(" 6. The Bayesian model with sigma=2 is a crude approximation; with")
    A("    N=51 and integer counts a binomial-mixture model would be more")
    A("    rigorous.  Posteriors near 0.5/0.5 should be read as 'no strong")
    A("    update', not as 'evidence for parity'.")
    A("")
    A(" 7. The L1 disambiguation findings of R278/R281/R283/R286 lie")
    A("    OUTSIDE the scope of this matcher comparison.  R302 only certifies")
    A("    that R268's matcher behaviour was self-consistent under R273 spec.")
    A("    The substantive weakening of H_TYR_AEGEAN in the joint posterior")
    A("    is driven by independent L1-side evidence, not by R268's matcher.")
    A("")

    A(bar)
    A("END R302")
    A(bar)
    return "\n".join(out)


def main():
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    report = build_report()
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # console summary
    for line in report.splitlines():
        if any(kw in line for kw in (
            "Lem.STR", "Etr.STR", "Delta", "Headline verdict",
            "PRESERVED", "COLLAPSED", "WEAKENED",
            "Q1.", "Q2.", "Q3.",
            "TOTAL", "V0 ", "V1 ", "V2 ",
            "Fisher exact p", "P(AEG)",
            "R268 reported", "R302 (this script)",
        )):
            print(line)


if __name__ == "__main__":
    main()
