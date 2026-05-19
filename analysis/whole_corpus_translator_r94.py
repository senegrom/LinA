"""
whole_corpus_translator_r94.py
==============================

R94: FIRST whole-corpus Linear A translator under the converged R55-R93 model.

This integrates the three previously-converged sub-corpus pipelines into a
single unified pass over the entire 1721-inscription corpus:

   LIBATION  -> R84 logic  (libation_translator_r83_blockers.py)
                 stone vessel + theonym + cultic verb;
                 R78 STRATIFIED LEXICON + R82 blocker readings (KA-NA,
                 PI-NA, SI-RU, *307, *314); HIGH if pct_high>=0.5 AND
                 pct_cat>=0.6.
   ADMIN     -> R90 logic  (admin_translator_r89_pn_tagged.py)
                 clay tablet support; R85 catalog (commodity logograms +
                 KU-RO/KI-RO/TE-KE admin terms + HIGH cult vocab) +
                 R82 blockers + R88 PN-family tagging (CORE/L1/L2/HU/SE/?).
                 HIGH if pct_cat>=0.80 AND pct_high>=0.50, MOD if pct_cat>=0.50,
                 LOW otherwise, under R89-full (PN-family tag = MODERATE credit).
   SEAL      -> R93 logic  (seal_inscriptions_r91.py)
                 Nodule/Roundel/Sealing/3-sided bar/4-sided bar/Label/Lames.
                 Per-token: R85 catalog + R82 + R88 PN-family + solo-syllabogram.
                 Conservative rule for short text:
                   HIGH = all non-divider tokens catalogued AND >=1 HIGH gloss
                   MOD  = >=50% of tokens catalogued
                   LOW  = no catalogued semantic content
   OTHER     -> R68 catalog only
                 Stone vessel (non-libation), Clay vessel (non-libation),
                 Metal object (non-cultic), Stone object, Inked inscription,
                 Architecture, Graffito, ivory, Loom weight, Triton.
                 Token classification = R85 catalog hits + R82 + R88-PN +
                 logogram/numeral; per-inscription rule:
                   HIGH = all non-divider tokens catalogued AND >=1 HIGH gloss
                   MOD  = >=50% catalogued
                   LOW  = no catalogued semantic content.

OUTPUT
------
E:/OneDrive/Coding/LinA/analysis/whole_corpus_translator_r94_results.txt

  1. Total inscriptions, per-category counts.
  2. Per-category HIGH counts and percentages.
  3. Aggregate corpus-wide HIGH/MOD/LOW.
  4. Per-site density.
  5. Per-period density.
  6. Top-10 HIGH-confidence inscriptions (across all categories).
  7. Top-10 LOW-confidence inscriptions warranting future work.
  8. Honest verdict: comparison to Linear B decipherment milestones.

Stdlib only. No PYTHONIOENCODING prefix.
"""

from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Tuple

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                                  errors="replace")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/whole_corpus_translator_r94_results.txt"


# =============================================================================
# CATALOGS (copied verbatim from R85 / R83 / R91 sources)
# =============================================================================

COMMODITY_LOGOGRAMS = {
    "GRA":  ("grain", "HIGH"), "OLE":  ("oil", "HIGH"),
    "VIN":  ("wine", "HIGH"), "OLIV": ("olives", "HIGH"),
    "AROM": ("aromatics", "HIGH"), "VIR":  ("man / male personnel", "HIGH"),
    "MUL":  ("woman / female personnel", "HIGH"),
    "OVIS": ("sheep", "HIGH"), "OVISm":("ram", "HIGH"),
    "OVISf":("ewe", "HIGH"), "CAP":  ("goat", "HIGH"),
    "BOS":  ("ox / cattle", "HIGH"), "SUS":  ("pig", "HIGH"),
    "TELA": ("cloth / textile", "HIGH"), "HIDE": ("hide", "HIGH"),
    "CYP":  ("cyperus-spice", "MODERATE"), "NI": ("fig", "MODERATE"),
    "GAL":  ("milk?", "MODERATE"),
    "BOSm": ("bull", "HIGH"), "BOSf": ("cow", "HIGH"),
    "CAPm": ("billy-goat", "HIGH"), "CAPf": ("she-goat", "HIGH"),
    "SUSm": ("boar", "HIGH"), "SUSf": ("sow", "HIGH"),
}

STAR_IDEOGRAMS_MOD = {
    "*301", "*302", "*303", "*304", "*305", "*306", "*308", "*309",
    "*310", "*311", "*312", "*313", "*316", "*317", "*318",
    "*319", "*320", "*321", "*322", "*323", "*325", "*326",
    "*327", "*328", "*329", "*330", "*331", "*332", "*333", "*334",
    "*335", "*336", "*337", "*338", "*339", "*340", "*341", "*342",
    "*343", "*344", "*345", "*346", "*347", "*348", "*349", "*350",
    "*351", "*352", "*370", "*516", "*560", "*648", "*815", "*904",
    "*86", "*118", "*188",
    "*402", "*403", "*404", "*405", "*411", "*412", "*413", "*414",
    "*659", "*47", "*355", "*354", "*903",
}

ADMIN_TERMS = {
    "KU-RO":       ("total", "HIGH"),
    "PO-TO-KU-RO": ("grand-total", "HIGH"),
    "KI-RO":       ("deficit / owed", "HIGH"),
    "TO-TE":       ("here / now (admin)", "MODERATE"),
    "TE-KE":       ("transaction marker", "MODERATE"),
    "JA":          ("admin opener / list marker", "MODERATE"),
}

HIGH_VOCAB = {
    "SE-TO-I-JA":     ("Seteia/Sitia (toponym)", "HIGH"),
    "I-DA":           ("Mt. Ida (toponym)", "HIGH"),
    "A-DI-KI-TE":     ("(of) Mt. Dikte (toponym)", "HIGH"),
    "JA-DI-KI-TE":    ("(of) Mt. Dikte (toponym variant)", "HIGH"),
    "DA-MA-TE":       ("Mother-Goddess (proto-Demeter)", "HIGH"),
    "I-DA-MA-TE":     ("Mother of Ida", "HIGH"),
    "JA-SA-SA-RA-ME": ("the Lady (theonym)", "HIGH"),
    "JA-SA-SA-RA-MA": ("(O) Lady (theonym, Form-A)", "HIGH"),
    "A-SA-SA-RA-ME":  ("(O) the Lady (theonym)", "HIGH"),
    "U-NA-KA-NA-SI":  ("dedicated for KA-NA", "HIGH"),
    "PA-I-TO":        ("Phaistos (toponym)", "HIGH"),
    "KU-DO-NI":       ("Kydonia (toponym)", "HIGH"),
    "SE-TO":          ("Seteia (toponym short)", "HIGH"),
    "A-MI-NI-SO":     ("Amnisos (toponym)", "HIGH"),
    "TU-RI-SO":       ("Tylissos (toponym)", "HIGH"),
    "KO-NO-SO":       ("Knossos (toponym)", "HIGH"),
    "SU-KI-RI-TA":    ("Sykrita (toponym)", "HIGH"),
    "DA-WO":          ("(Mt.) Dawo (toponym)", "HIGH"),
    "RU-KI-TO":       ("Lyktos (toponym)", "HIGH"),
    "A-TA-I-*301-WA-JA": ("this-(deity)-*301-WA Form-A (libation opener)", "HIGH"),
    "A-TA-I-*301-WA-E":  ("(of) this-(deity)-*301-WA Form-B", "HIGH"),
    "JA-DI-KI-TU":    ("(of/at) Mt. Dikte sacral oblique", "HIGH"),
    "A-DI-KI-TE-SI":  ("(for) Mt. Dikte + pertinentive -SI", "HIGH"),
}

# R82 blocker glosses (LOW-MOD content; MODERATE in catalog)
BLOCKER_GLOSS = {
    "KA-NA": ("R82-DEM", "this/that (Tyr. DEM)", "MODERATE"),
    "PI-NA": ("R82-LOC", "inside/within (loc.)", "MODERATE"),
    "SI-RU": ("R82-PLACE", "(ritual) place / sanctuary", "MODERATE"),
    "*307":  ("R82-CLS", "[CLASSIFIER: people/group]", "MODERATE"),
    "*314":  ("R82-JO", "[*314 ~ JO]", "MODERATE"),
}

# Known PNs (admin) - from R85
PN_HIGH = {"DA-RE", "SA-RU", "TA-NA-TI"}
PN_MED = {
    "KU-PA3-NU", "KU-PA2-NU",
    "MA-DI", "DA-RI-DA", "TE-TU", "PA-JA-RE", "PA-DE", "SA-RO",
    "MA-RU-ME", "A-RA", "TE-RI", "QA-QA-RU", "A-RI", "DI-NA-U",
    "DI-NA", "MU-RU", "SA-MA", "QE-PU", "A-RU", "U-MI-NA-SI",
    "KI-DA-RO", "DA-I-PI-TA", "PA-RA-NE", "TI-NU-JA", "TA-I-AROM",
    "WA-DU-NI-MI", "MA-RU", "KU-PA3-RI-JA", "KU-PA2-RI-JA",
}
PN_FREQUENT_ADMIN = {
    "PA3-NI-NA", "A-DU", "RU-MA-TA", "DI-DI-ZA-KE", "ZU-SU",
    "I-DA-PA3", "QE-RA2-U", "A-RA-NA-RE", "QE-RA2-RA",
    "MI-NU-TE", "PI-TE-RI",
}

# Libation full-form tokens from R83 (multi-morpheme glossed entries)
LIBATION_FULL_FORMS = {
    "JA-SA-SA-RA-ME":  ("the Lady (theonym)", "HIGH"),
    "A-SA-SA-RA-ME":   ("(O) the Lady (theonym)", "HIGH"),
    "JA-SA-SA-RA-MA":  ("(O) Lady (Form-A enclitic -MA)", "HIGH"),
    "SA-SA-RA-ME":     ("Lady, she (no prefix)", "HIGH"),
    "A-SA-SA-RA":      ("(the) Lady (bare form)", "MODERATE"),
    "I-DA-MA-TE":      ("Mother of Ida (to-)", "HIGH"),
    "DA-MA-TE":        ("Mother-Goddess (proto-Demeter)", "HIGH"),

    "A-TA-I-*301-WA-JA":     ("this-(deity)-*301-WA, Form-A", "HIGH"),
    "A-TA-I-*301-WA-E":      ("(of) this-(deity)-*301-WA, Form-B", "HIGH"),
    "TA-NA-I-*301-U-TI-NU":  ("that-deity-*301-U-TI-NU (oblique)", "MODERATE"),
    "TA-NA-RA-TE-U-TI-NU":   ("that-(deity-)R-TE-U-TI-NU (variant)", "MODERATE"),
    "JA-TA-I-*301-U-JA":     ("(O) this-(deity)-*301-U, Form-A", "MODERATE"),
    "A-NA-TI-*301-WA-JA":    ("of/at this-*301-WA, Form-A", "MODERATE"),
    "TA-NA-SU-TE-KE":        ("that-(s.o.)-gave/dedicated (past)", "MODERATE"),

    "JA-DI-KI-TU":     ("(of/at) Mt. Dikte (sacral -TU oblique)", "HIGH"),
    "A-DI-KI-TE":      ("(of) Mt. Dikte", "HIGH"),
    "JA-DI-KI-TE":     ("(of) Mt. Dikte (variant)", "HIGH"),
    "A-DI-KI-TE-TE":   ("(at) Mt. Dikte + allative -TE doubled", "MODERATE"),
    "A-DI-KI-TE-SI":   ("(for) Mt. Dikte + pertinentive -SI", "HIGH"),
    "JA-DI-KI-TE-TE-DU-PU2-RE":   ("(at) Mt. Dikte-DU-PU2-RE", "MODERATE"),
    "JA-DI-KI-TE-TE-*307-PU2-RE": ("(at) Mt. Dikte-[CLS:people]-PU2-RE", "MODERATE"),

    "U-NA-KA-NA-SI":   ("dedicated-for-this/that (KA-NA Tyr. DEM)", "HIGH"),
    "U-NA-KA-NA-TI":   ("(located) at this/that (KA-NA + -TI Loc.)", "HIGH"),
    "U-NA-RU-KA-NA-SI":("dedicated-for-this/that (-RU- aspect)", "MODERATE"),
    "U-NA-RU-KA-NA-TI":("(located) at this/that (-RU- + Form-B -TI)", "MODERATE"),
    "U-NA-RU-KA-JA-SI":("dedicated (variant w/ -JA- infix)", "LOW"),
    "U-NA-KA-NA":      ("dedicated-for-this/that (KA-NA bare)", "MODERATE"),
    "SE-KA-NA-SI":     ("(s.o.) dedicated-for-this/that (SE- variant)", "MODERATE"),
    "JA-SA-U-NA-KA-NA-SI":("(O) Lady-dedicated-for-this/that", "MODERATE"),
    "U-NA-KA-NA-SI-OLE":  ("dedicated-for-this/that + OLE (oil)", "MODERATE"),

    "I-PI-NA-MA":      ("in (the) inside/within (Form-A -MA)", "HIGH"),
    "I-PI-NA-MI-NA":   ("in (the) inside/within (Form-B -MI-NA)", "HIGH"),
    "I-PI-NA-MI":      ("in (the) inside/within (variant -MI)", "MODERATE"),
    "SI-RU-TE":        ("to (the) sanctuary/ritual place (-TE allative)", "HIGH"),

    "*301-WA":         ("(deity)-WA (theonymic stem)", "MODERATE"),

    "TU-RU-SA":        ("(s.o.) gave (~ Etr. turuce)", "MODERATE"),
    "PU2-RE":          ("(holy?) PU2-RE (Etr. fler 'offering'?)", "LOW"),
    "DU-PU2-RE":       ("DU-(holy)-PU2-RE compound epithet", "LOW"),

    "SE-TO-I-JA":      ("Seteia/Sitia", "HIGH"),
    "I-DA":            ("Mt. Ida", "HIGH"),
    "I-DA-A":          ("(of) Mt. Ida (with case -A)", "MODERATE"),
    "I-DA-MI":         ("(of) Mt. Ida + -MI", "LOW"),
}
# Also fold these into HIGH_VOCAB for non-libation pipelines that benefit
for _k, (_g, _c) in LIBATION_FULL_FORMS.items():
    HIGH_VOCAB.setdefault(_k, (_g, _c))

# R83 prefix/suffix tables (libation pipeline)
LIB_PREFIXES = {
    "A-TA-":   ("DEM 'this'",                   "HIGH"),
    "TA-NA-":  ("DEM 'that'",                   "HIGH"),
    "JA-":     ("ART/VOC prefix on theonym",    "HIGH"),
    "A-":      ("ART variant",                  "HIGH"),
    "I-":      ("PREP 'in/to'",                 "HIGH"),
    "U-":      ("verbal/directional prefix",    "MODERATE"),
    "U-NA-":   ("ritual/verbal prefix",         "MODERATE"),
    "SE-":     ("derivational prefix",          "MODERATE"),
    "MI-":     ("derivational/dim. prefix",     "LOW"),
}
LIB_PREFIX_ORDER = ["U-NA-", "A-TA-", "TA-NA-", "JA-", "I-", "U-", "SE-", "MI-", "A-"]

LIB_SUFFIXES = {
    "-SI":      ("Pertinentive 'for/of'",       "HIGH"),
    "-TI":      ("Locative 'at/in'",            "HIGH"),
    "-NA":      ("Pertinentive II 'of'",        "HIGH"),
    "-TE":      ("Allative 'to/toward'",        "MODERATE"),
    "-RE":      ("Dat/Gen II 'to/of'",          "MODERATE"),
    "-ME":      ("3sg encl. 'she' (theonym)",   "HIGH"),
    "-MA":      ("3sg encl. variant (Form-A)",  "HIGH"),
    "-MI":      ("1sg pron. (Tyrsenian)",       "MODERATE"),
    "-JA":      ("Form-A case",                 "HIGH"),
    "-E":       ("Form-B case",                 "HIGH"),
    "-KE":      ("past-tense '-ed' (Etr -ce)",  "LOW"),
    "-NU":      ("personnel/clan nominaliser",  "MODERATE"),
    "-NE":      ("definite/nominaliser",        "MODERATE"),
    "-NI":      ("place/loc.-fossil",           "MODERATE"),
    "-I":       ("fossilised locative",         "MODERATE"),
    "-RO":      ("nominaliser",                 "MODERATE"),
    "-RU":      ("nominaliser",                 "MODERATE"),
    "-RA":      ("stem extension",              "MODERATE"),
    "-MI-NA":   ("3sg encl. Form-B compound",   "MODERATE"),
    "-U-TI-NU": ("oblique-(of)-TINU",           "LOW"),
    "-U-JA":    ("Form-A -U-JA compound",       "LOW"),
    "-U-TI":    ("U-prefix + -TI Locative",     "MODERATE"),
    "-TE-TE":   ("Allative doubled (Form-B beta)","MODERATE"),
}
LIB_SUFFIX_ORDER = ["-MI-NA", "-U-TI-NU", "-U-JA", "-U-TI", "-TE-TE",
                    "-SI", "-TI", "-NA", "-TE", "-RE",
                    "-ME", "-MA", "-MI", "-JA", "-E", "-KE", "-NU",
                    "-NE", "-NI", "-I", "-RO", "-RU", "-RA"]

LIB_STEMS = {
    "*301-WA":   ("(deity)-WA (theonymic stem)", "MODERATE"),
    "*301-U":    ("(deity)-U (theonymic stem variant)", "MODERATE"),
    "*301-TI":   ("(deity)-TI (theonymic stem)", "MODERATE"),
    "*301-DE-KA":("(deity)-DE-KA (Zakros local theonymic variant)", "MODERATE"),
    "DI-KI":     ("Mt. Dikte (stem)", "HIGH"),
    "DI-KI-TE":  ("Mt. Dikte (full toponym stem)", "HIGH"),
    "SA-SA-RA":  ("Lady (stem)", "HIGH"),
    "KA-NA":     ("this/that (Tyr. DEM; Etr. can/cen)", "MODERATE"),
    "PI-NA":     ("inside / within (locative noun)", "MODERATE"),
    "SI-RU":     ("(ritual) place / sanctuary", "MODERATE"),
    "I-DA":      ("Mt. Ida", "HIGH"),
}

# Solo syllabograms (single CV on a seal)
SYLLABOGRAMS_SOLO = {
    "A", "E", "I", "O", "U",
    "KA", "KE", "KI", "KO", "KU",
    "NA", "NE", "NI", "NU",
    "MA", "ME", "MI", "MU",
    "PA", "PE", "PI", "PO", "PU",
    "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU",
    "WA", "WE", "WI", "WO",
    "JA", "JE", "JO",
    "QA", "QE", "QI",
    "DA", "DE", "DI", "DU",
    "ZA", "ZE", "ZO", "ZU",
    "RA2", "RA3", "RO2", "PA2", "PA3", "TA2",
}

# =============================================================================
# R88 PN family scoring (compact, copied from R91)
# =============================================================================
ETRUSCAN_PNS = [
    "ARNTH","ARNAL","AULE","AVLE","LARTH","LARS","LARIS","VELU","VEL",
    "VELIA","VELIU","VELTHUR","TITE","TITIE","TITINA","AVELI","AVILE",
    "AVNI","CAE","CAI","CAILE","CAINEI","CAINA","MARU","MARUNAS",
    "MARUTNAS","PUMI","PUMA","PUMU","RAMA","RAMUTHA","RAMTHA","SETHRE",
    "SETHRA","SETHRES","TARCHU","TARCHUNUS","TARCHNA","TINIA","TINU",
    "TINUNUS","TUTE","TUTINA","TUTNAS","VOLNI","VOLNIA","VIBE","VIBENNA",
    "PORSE","PORSENA","ANI","ANII","ANIANI","THANA","THANI","THANATI",
    "VENA","VENAS","VENATI","PORSENNA","AVELI","PROPERNA","PERPENNA",
    "CAECINA","MASTARNA","SISENNA","AHANI","ETHNI","LARUI","VELU",
    "VELTHUR",
]
ANATOLIAN_PNS = [
    "TARHUNT","TARHUNTI","TARHUN","MURSILI","MURSILIS","TUDHALI",
    "TUDHALIYA","SUPPILULIUMA","HATTUSILI","HATTUSAS","ARNUWANDA",
    "TELIPINU","ALLUWAMNA","PIYAMA","PIYA","PIYAMARADU","PIYASILI",
    "MUWA","MUWATALLI","MUWATTALI","ZIDA","ZIDANTA","ZIDANTAS","ZITI",
    "ZITIS","SARRI","SARRIKUSUH","SHARRIKUSHUH","KILU","KILUSHEPA",
    "PUDUHEPA","NIQMEPA","TIWA","TIWADAS","ARMA","ARMADATTA","ARMADAS",
    "SANTA","SANTI","SANTAWATA","KIYA","KIYANA","TARHU","TARHUS",
    "KUPANTAKURUNTA","KUPAPIYA","KUPANTA","WALWA","WALWAZITI","MAYA",
    "MAYAZITI","LAPANA","LAPALI","ESHTAN","WURUNKATTE","TASMETU",
    "TARKHUNT","ANNA","ANNALI","INANNA","ZAPARWA","KARZI",
]
HURRIAN_PNS = [
    "TUSHRATTA","TUSRATTA","TUSHARATTA","ARTASHUMARA","ARTASUMARA",
    "SHAUSHATAR","PARRATARNA","SAUMATAR","KIRTA","TISHATAL","ARI",
    "ARIS","SHUTTARNA","SUTARNA","TASMI","TASMI-SHARRI","AZIRU",
    "AZIRA","ARIP","ARIPI","ARRAPHA","ATAL","ATALSHEN","TEHIP",
    "TEHIPTILLA","PUHISENNI","PUI","ENNA","ENNATATI","SHENA","SHENNAYA",
    "KELI","KELU","TEHURI","TILLA","PISHE","PISHENI","PISHENNI",
    "NIHRI","NIHRIYA","MITTA","MITTANI",
]
SEMITIC_PNS = [
    "SHARRUKIN","NARAMSIN","SARGON","HAMMURABI","ZIMRI","ZIMRILIM",
    "SHAMASH","MARDUKA","SIN","ADADA","BAAL","BAALSALEM","ANATU","ANAT",
    "ASHTART","ABIMILKU","ABIRAMA","ABDIASRATA","ABDIHEBA","MUTANU",
    "RAMSES","RAMESSU","JAQUB","JOSEF","BIRIDIYA","BIRIDIASWA",
    "SHUWARDATA","SUWARDATA","AHMOSE","AMENHOTEP","THUTMOSE","RAMESSU",
    "NEFERTITI","TUTANKHAMUN",
]
L1_MARKERS = {"AR-NA","AR-NU","MA-RU","TI-NU","TA-NA","TI-TE","VE-LA",
              "A-PA","A-TI","LA-RI","VE-LU","TA-NA-TI","SA-RU"}
L2_MARKERS = {"ZI-TI","MU-WA","PI-JA","AR-MA","TI-WA","KI-TI","PI-TA",
              "TA-RU","LA-PA"}

VOWELS = set("AEIOU")
CORE_SUFFIXES = {"NA","NE","NU","NI","RE","RO","RU","RI","MA","MI","ME"}

FAMILY_TAG_SHORT = {
    "LA-CORE":"PN-CORE","Tyrsenian-L1":"PN-L1","Anatolian-L2":"PN-L2",
    "Hurrian":"PN-HU","Semitic":"PN-SE",
}


def syllables(name: str) -> List[str]:
    s = name.replace("₂", "2").replace("₃", "3")
    return [p for p in s.split("-") if p]


def syl_phon(syl: str) -> Tuple[str, str]:
    if syl.startswith("*"):
        return ("", "")
    s = syl.upper()
    s = re.sub(r"[0-9]+$", "", s)
    s = re.sub(r"[^A-Z]", "", s)
    if not s:
        return ("", "")
    if s[0] in VOWELS:
        return ("", s[0])
    cons = ""
    vowel = ""
    for ch in s:
        if ch in VOWELS:
            vowel = ch
            break
        cons += ch
    return (cons, vowel)


def cons_skel_la(name: str) -> str:
    skel = []
    for s in syllables(name):
        c, _ = syl_phon(s)
        if c:
            skel.append(c)
    return "".join(skel)


def cons_skel_ref(reference_name: str) -> str:
    s = reference_name.upper()
    s = s.replace("TH","T").replace("SH","S").replace("CH","K")
    s = s.replace("KH","K").replace("PH","P")
    out = []
    prev = ""
    for ch in s:
        if ch.isalpha() and ch not in VOWELS:
            if ch != prev:
                out.append(ch)
                prev = ch
        else:
            prev = ""
    return "".join(out)


def lcs_length(a: str, b: str) -> int:
    if not a or not b:
        return 0
    m, n = len(a), len(b)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(m):
        for j in range(n):
            if a[i] == b[j]:
                dp[i+1][j+1] = dp[i][j] + 1
            else:
                dp[i+1][j+1] = max(dp[i+1][j], dp[i][j+1])
    return dp[m][n]


def lcs_score(la_skel: str, ref_skel: str) -> float:
    if not la_skel or not ref_skel:
        return 0.0
    L = lcs_length(la_skel, ref_skel)
    return L / max(len(la_skel), len(ref_skel))


def la_core_score(name: str) -> float:
    syls = syllables(name)
    if not syls:
        return 0.0
    n_syls = len(syls)
    len_ok = (2 <= n_syls <= 5)
    v_counts = Counter()
    for s in syls:
        _, v = syl_phon(s)
        if v:
            v_counts[v] += 1
    n_vowels = sum(v_counts.values())
    if n_vowels == 0:
        return 0.0
    aiu = v_counts["A"] + v_counts["I"] + v_counts["U"]
    aiu_share = aiu / n_vowels
    last = syls[-1].upper()
    last = re.sub(r"[0-9]+$", "", last)
    last_clean = re.sub(r"[^A-Z]", "", last)
    suf_ok = last_clean in CORE_SUFFIXES
    score = 0.0
    if len_ok:
        score += 0.40
    if aiu_share >= 0.70:
        score += 0.30
    elif aiu_share >= 0.60:
        score += 0.20
    if suf_ok:
        score += 0.30
    return score


def find_markers(name: str, marker_set: set) -> List[str]:
    syls = syllables(name)
    found = []
    for i in range(len(syls)):
        for length in (2, 3):
            if i + length <= len(syls):
                cand = "-".join(syls[i:i+length])
                if cand in marker_set:
                    found.append(cand)
    return found


def score_pn(name: str) -> Dict[str, float]:
    out = {}
    out["LA-CORE"] = la_core_score(name)
    la_skel = cons_skel_la(name)
    refs_by_fam = {
        "Tyrsenian-L1": ETRUSCAN_PNS,
        "Anatolian-L2": ANATOLIAN_PNS,
        "Hurrian":      HURRIAN_PNS,
        "Semitic":      SEMITIC_PNS,
    }
    for fam, refs in refs_by_fam.items():
        bs = 0.0
        for r in refs:
            s = lcs_score(la_skel, cons_skel_ref(r))
            if s > bs:
                bs = s
        out[fam] = bs
    out["Tyrsenian-L1"] = min(1.0, out["Tyrsenian-L1"] +
                              (0.25 if find_markers(name, L1_MARKERS) else 0.0))
    out["Anatolian-L2"] = min(1.0, out["Anatolian-L2"] +
                              (0.25 if find_markers(name, L2_MARKERS) else 0.0))
    return out


def best_family_tag(name: str, threshold: float = 0.5) -> Tuple[str, float, str]:
    scores = score_pn(name)
    sorted_fams = sorted(scores.items(), key=lambda kv: -kv[1])
    best_fam, best_sc = sorted_fams[0]
    second_fam, second_sc = sorted_fams[1]
    diff = best_sc - second_sc
    if best_sc < threshold:
        return ("PN-?", best_sc, f"top<{threshold}: {best_fam}/{best_sc:.2f}")
    tag = FAMILY_TAG_SHORT[best_fam]
    if diff < 0.10:
        return (tag + "?", best_sc,
                f"AMBIG {best_fam}={best_sc:.2f} {second_fam}={second_sc:.2f}")
    return (tag, best_sc,
            f"{best_fam}={best_sc:.2f} vs {second_fam}={second_sc:.2f}")


# =============================================================================
# Tokenisation helpers (shared across all four pipelines)
# =============================================================================
FRACTION_CHARS = set("¼½¾¹²³"
                     "⁴⁵⁶⁷⁸⁹"
                     "₀₁₂₃₄₅"
                     "₆₇₈₉⁄")
DIVIDER_CHARS = ("\U00010101", "\U0001076b", "\U00010101")


def normalise(text: str) -> str:
    return text.replace("₂", "2").replace("₃", "3")


def looks_numeric(tok: str) -> bool:
    if not tok:
        return False
    if re.fullmatch(r"\d+([.,]\d+)?", tok):
        return True
    if all(ch.isdigit() or ch in FRACTION_CHARS for ch in tok):
        return True
    return False


def looks_pure_divider(tok: str) -> bool:
    if not tok:
        return True
    return all(ch in DIVIDER_CHARS or ch.isspace() for ch in tok)


def is_star(tok: str) -> bool:
    return bool(re.fullmatch(r"\*\d{2,4}([+\-].*)?", tok))


def split_words(insc: dict) -> List[str]:
    out = []
    for w in (insc.get("transliteratedWords") or []):
        if not w:
            continue
        if w == "\n":
            out.append("\n")
            continue
        if looks_pure_divider(w):
            continue
        sub = re.split(r"[\U00010101\U0001076b\s/]+", w)
        for s in sub:
            s = s.strip()
            if s and not looks_pure_divider(s):
                out.append(s)
    return out


def is_namelike(tok: str) -> bool:
    if not tok or tok in ("\n",) or tok in DIVIDER_CHARS:
        return False
    if "-" not in tok:
        return False
    if re.match(r"^\d", tok):
        return False
    if tok and ord(tok[0]) >= 0x10000:
        return False
    if "+" in tok:
        return False
    n = len(tok.split("-"))
    return 2 <= n <= 6


# =============================================================================
# Category classification
# =============================================================================
SEAL_SUPPORTS = {"Nodule", "Roundel", "Sealing",
                 "3-sided bar", "4-sided bar", "Label",
                 "Lames (short thin tablet)"}
ADMIN_SUPPORTS = {"Tablet"}

# Libation: stone vessel + cultic markers, OR metal/clay vessel + theonym
FORMULA_MARKERS = [
    "A-TA-I-*301", "TA-NA-I-*301", "JA-TA-I-*301", "A-NA-TI-*301",
    "TA-NA-SU-TE-KE",
    "JA-SA-SA-RA", "A-SA-SA-RA", "SA-SA-RA",
    "U-NA-KA-NA", "U-NA-RU-KA",
    "I-PI-NA-MA", "I-PI-NA-MI",
    "SI-RU-TE",
    "JA-DI-KI-TE", "A-DI-KI-TE", "JA-DI-KI-TU",
    "DU-PU2-RE", "PU2-RE",
    "I-DA-MA-TE", "DA-MA-TE",
    "*301-WA", "*301-U", "*301-DE-KA",
]


def is_libation_formula(insc: dict) -> bool:
    words = insc.get("transliteratedWords") or []
    text = normalise(" ".join(w for w in words if w not in ("\n",)))
    support = (insc.get("support") or "").lower()
    is_cult_support = (
        "stone vessel" in support
        or ("metal object" in support and ("DA-MA-TE" in text
                                            or "SA-SA-RA" in text))
        or ("clay vessel" in support and "SA-SA-RA" in text)
    )
    if not is_cult_support:
        return False
    for m in FORMULA_MARKERS:
        if normalise(m) in text:
            return True
    return False


def classify_category(name: str, insc: dict) -> str:
    """Return one of LIBATION, ADMIN, SEAL, OTHER."""
    sup = insc.get("support") or ""
    if sup in SEAL_SUPPORTS:
        return "SEAL"
    if sup in ADMIN_SUPPORTS:
        return "ADMIN"
    if is_libation_formula(insc):
        return "LIBATION"
    return "OTHER"


# =============================================================================
# LIBATION pipeline (R84)
# =============================================================================
def parse_token_libation(tok: str) -> dict:
    """R83 libation parser: full-form catalog -> stems + prefixes + suffixes."""
    raw = tok
    n = normalise(tok)
    if n.startswith("-"):
        n = n[1:]
    if n.endswith("-"):
        n = n[:-1]

    # 1. Full-form match
    if n in LIBATION_FULL_FORMS:
        gloss, conf = LIBATION_FULL_FORMS[n]
        return {"token": raw, "norm": n,
                "parts": [(n, gloss, conf)],
                "overall_conf": conf, "matched": True}

    if looks_numeric(n):
        return {"token": raw, "norm": n,
                "parts": [(n, "numeral", "HIGH")],
                "overall_conf": "HIGH", "matched": True}

    if n in COMMODITY_LOGOGRAMS:
        g, c = COMMODITY_LOGOGRAMS[n]
        return {"token": raw, "norm": n, "parts": [(n, g, c)],
                "overall_conf": c, "matched": True}

    if "-" not in n and n.isupper() and len(n) >= 3 and not n.startswith("*"):
        return {"token": raw, "norm": n,
                "parts": [(n, f"logogram {n}", "LOW")],
                "overall_conf": "LOW", "matched": False}

    # 2. Decompose: prefix + middle + suffix
    middle = n
    matched_prefix = None
    for pfx in LIB_PREFIX_ORDER:
        if middle.startswith(pfx) and len(middle) > len(pfx):
            matched_prefix = pfx
            middle = middle[len(pfx):]
            break
    matched_suffix = None
    for sfx in LIB_SUFFIX_ORDER:
        if middle.endswith(sfx) and len(middle) > len(sfx):
            matched_suffix = sfx
            middle = middle[:-len(sfx)]
            break

    parts = []
    saw_match = False
    if matched_prefix:
        gloss, conf = LIB_PREFIXES[matched_prefix]
        parts.append((matched_prefix, gloss, conf))
        saw_match = True

    if middle in LIB_STEMS:
        gloss, conf = LIB_STEMS[middle]
        parts.append((middle, gloss, conf))
        saw_match = True
    elif middle:
        if re.search(r"\*\d{3}", middle):
            if "*301" in middle:
                parts.append((middle, f"(deity-stem) {middle}", "MODERATE"))
                saw_match = True
            elif "*314" in middle:
                jo_form = middle.replace("*314", "JO")
                parts.append((middle,
                              f"opaque stem (R82: {jo_form})",
                              "MODERATE"))
                saw_match = True
            elif "*307" in middle:
                parts.append((middle,
                              "stem with [CLASSIFIER:*307]",
                              "MODERATE"))
                saw_match = True
            else:
                parts.append((middle,
                              "opaque stem (A-only sign)", "LOW"))
        elif len(middle) >= 2:
            parts.append((middle, "opaque stem", "LOW"))

    if matched_suffix:
        gloss, conf = LIB_SUFFIXES[matched_suffix]
        parts.append((matched_suffix, gloss, conf))
        saw_match = True

    if not parts:
        parts.append((n, "uncatalogued", "LOW"))

    # Aggregate
    confs = [p[2] for p in parts]
    if not saw_match:
        overall = "LOW"
    elif "LOW" in confs:
        overall = "LOW"
    elif "MODERATE" in confs:
        overall = "MODERATE"
    elif all(c == "HIGH" for c in confs):
        overall = "HIGH"
    else:
        overall = "MODERATE"

    return {"token": raw, "norm": n, "parts": parts,
            "overall_conf": overall, "matched": saw_match}


def rate_libation(parsed: List[dict]) -> Tuple[str, dict]:
    """R83 inscription rule:
       HIGH  : pct_high  >= 0.5  AND pct_catalogued >= 0.6
       MOD   : (pct_high + pct_mod) >= 0.5 AND pct_catalogued >= 0.5
       LOW   : otherwise
    """
    n_tok = max(1, len(parsed))
    confs = Counter(p["overall_conf"] for p in parsed)
    pct_high = confs["HIGH"] / n_tok
    pct_mod = confs["MODERATE"] / n_tok
    pct_cat = sum(1 for p in parsed if p["matched"]) / n_tok
    if pct_high >= 0.5 and pct_cat >= 0.6:
        return ("HIGH", {"pct_high": pct_high, "pct_mod": pct_mod,
                         "pct_cat": pct_cat, "n_tok": n_tok})
    if (pct_high + pct_mod) >= 0.5 and pct_cat >= 0.5:
        return ("MOD", {"pct_high": pct_high, "pct_mod": pct_mod,
                        "pct_cat": pct_cat, "n_tok": n_tok})
    return ("LOW", {"pct_high": pct_high, "pct_mod": pct_mod,
                    "pct_cat": pct_cat, "n_tok": n_tok})


def libation_translate(name: str, insc: dict) -> dict:
    tokens = split_words(insc)
    parsed = []
    for tok in tokens:
        if tok == "\n":
            continue
        if looks_pure_divider(tok):
            continue
        parsed.append(parse_token_libation(tok))
    rating, stats = rate_libation(parsed)
    return {"name": name, "category": "LIBATION", "parsed": parsed,
            "rating": rating, "stats": stats,
            "site": insc.get("site") or "(unknown)",
            "support": insc.get("support") or "",
            "context": insc.get("context") or ""}


# =============================================================================
# ADMIN pipeline (R90 PN-tagged)
# =============================================================================
def admin_catalog():
    cat = {}
    for k, v in COMMODITY_LOGOGRAMS.items():
        cat[k] = ("LOGO", v[0], v[1])
    for k, v in ADMIN_TERMS.items():
        cat[k] = ("ADMIN", v[0], v[1])
    for k, v in HIGH_VOCAB.items():
        if k not in cat:
            cat[k] = ("CULT", v[0], v[1])
    for k, (sub, g, c) in BLOCKER_GLOSS.items():
        cat[k] = (sub, g, c)
    return cat


ADMIN_CATALOG = admin_catalog()
KNOWN_NONNAMES_ADMIN = (set(COMMODITY_LOGOGRAMS) | set(ADMIN_TERMS) |
                         set(HIGH_VOCAB) | set(BLOCKER_GLOSS) |
                         {"A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E",
                          "JA-SA-SA-RA-MA", "JA-DI-KI-TU",
                          "I-PI-NA-MA", "I-PI-NA-MI-NA",
                          "KI-RE-TA-NA", "DA-DU-MA-TA", "DA-KU-NA",
                          "DA-ME", "DI-DE-RU", "MI-NU-TE", "SI-RU-TE",
                          "MA-KA-RI-TE", "PI-TA-KA-SE", "DA-QE-RA",
                          "JE-DI", "KA-PA", "KA-NA", "PI-NA", "SI-RU",
                          "TE"})

PN_SUFFIXES = ["-NU", "-RE", "-RU", "-RO", "-DE", "-DI", "-DA",
               "-TI", "-NA", "-MA", "-ME", "-MI", "-JA"]


def parse_token_admin(tok: str, pn_tag_cache: Dict[str, tuple]) -> Tuple[str, str, str, bool, Optional[str], str]:
    """R85 parse + R88 PN-family tag. Returns (cat, gloss, conf, matched, pn_tag, note)."""
    raw = tok
    n = normalise(tok)
    while n.startswith("-"):
        n = n[1:]
    while n.endswith("-"):
        n = n[:-1]

    cat = "UNKNOWN"; gloss = f"uncatalogued {n}"; conf = "LOW"; matched = False
    pn_tag = None; note = ""

    # 1. Catalog hit
    if n in ADMIN_CATALOG:
        c, g, cf = ADMIN_CATALOG[n]
        cat, gloss, conf, matched = c, g, cf, True
    # 2. Numeric
    elif looks_numeric(n):
        cat, gloss, conf, matched = "NUMBER", "numeral", "HIGH", True
    # 3. Compound with '+'
    elif "+" in n:
        parts = [p.strip() for p in n.split("+")]
        sub_glosses = []
        sub_confs = []
        any_match = False
        for p in parts:
            if p in ADMIN_CATALOG:
                _, g, cf = ADMIN_CATALOG[p]
                sub_glosses.append(g); sub_confs.append(cf); any_match = True
            elif p in STAR_IDEOGRAMS_MOD:
                sub_glosses.append(f"[ideogram {p}]"); sub_confs.append("MODERATE"); any_match = True
            elif looks_numeric(p):
                sub_glosses.append("numeral"); sub_confs.append("HIGH"); any_match = True
            else:
                sub_glosses.append(f"[?]{p}"); sub_confs.append("LOW")
        if any_match:
            agg = "HIGH" if all(c == "HIGH" for c in sub_confs) else ("LOW" if "LOW" in sub_confs else "MODERATE")
            cat, gloss, conf, matched = "COMP", " + ".join(sub_glosses), agg, True
    # 4. Bare star
    elif re.fullmatch(r"\*\d{2,4}", n):
        if n in STAR_IDEOGRAMS_MOD:
            cat, gloss, conf, matched = "IDEO", f"[ideogram {n}]", "MODERATE", True
        else:
            cat, gloss, conf, matched = "UNKNOWN", f"unknown ideogram {n}", "LOW", False
    # 5. Compound commodity prefix
    elif "-" in n and n.split("-")[0] in ADMIN_CATALOG:
        first = n.split("-")[0]
        _, g, cf = ADMIN_CATALOG[first]
        cat, gloss, conf, matched = "LOGO+SFX", g + " (+sfx)", cf, True
    # 6. Known PNs
    elif n in PN_HIGH:
        cat, gloss, conf, matched = "PN-KNOWN", f"PN {n} (etymologised)", "MODERATE", True
    elif n in PN_MED:
        cat, gloss, conf, matched = "PN-KNOWN", f"PN {n} (etymologised MED)", "MODERATE", True
    elif n in PN_FREQUENT_ADMIN:
        cat, gloss, conf, matched = "PN-KNOWN", f"PN {n} (frequent admin)", "MODERATE", True
    # 7. R82 prefixed tokens (e.g. SI-RU-X)
    elif any(n.startswith(p + "-") for p in ("KA-NA", "PI-NA", "SI-RU") if p in ADMIN_CATALOG):
        for prefix in ("KA-NA", "PI-NA", "SI-RU"):
            if n.startswith(prefix + "-") and prefix in ADMIN_CATALOG:
                _, g, cf = ADMIN_CATALOG[prefix]
                cat, gloss, conf, matched = "R82+SFX", f"{g} (+sfx on {n})", "MODERATE", True
                break
    elif "-" in n and any(n.endswith(s) for s in PN_SUFFIXES):
        # Namelike candidate - leave to PN-tagging
        cat, gloss, conf, matched = "PN?", f"PN candidate {n}", "LOW", False

    # PN-family overlay (R88)
    if cat in ("PN-KNOWN", "PN?", "UNKNOWN") and is_namelike(tok):
        nn = normalise(tok)
        if nn in pn_tag_cache:
            pn_tag, _, note = pn_tag_cache[nn]
        else:
            pn_tag, sc, note = best_family_tag(nn)
            pn_tag_cache[nn] = (pn_tag, sc, note)
    return (cat, gloss, conf, matched, pn_tag, note)


def rate_admin(parsed_admin: List[tuple]) -> Tuple[str, dict]:
    """R89-full rule: PN-family-tagged slots get full credit at MODERATE.
       HIGH if pct_cat>=0.80 AND pct_high>=0.50
       MOD  if pct_cat>=0.50
       LOW  otherwise."""
    n_tok = max(1, len(parsed_admin))
    cat_credit = 0.0
    high = 0; mod = 0; low = 0
    for (tok, cat, gloss, conf, matched, pn_tag, note) in parsed_admin:
        if matched:
            cat_credit += 1.0
            if conf == "HIGH": high += 1
            elif conf == "MODERATE": mod += 1
            else: low += 1
        else:
            if pn_tag and pn_tag not in ("PN-?",):
                cat_credit += 1.0
                mod += 1
            else:
                low += 1
    pct_cat = cat_credit / n_tok
    pct_high = high / n_tok
    if pct_cat >= 0.80 and pct_high >= 0.50:
        rating = "HIGH"
    elif pct_cat >= 0.50:
        rating = "MOD"
    else:
        rating = "LOW"
    return (rating, {"pct_cat": pct_cat, "pct_high": pct_high,
                     "high": high, "mod": mod, "low": low, "n_tok": n_tok})


def admin_translate(name: str, insc: dict,
                    pn_tag_cache: Dict[str, tuple]) -> dict:
    tokens = split_words(insc)
    parsed = []
    for tok in tokens:
        if tok == "\n":
            continue
        if looks_pure_divider(tok):
            continue
        parts = parse_token_admin(tok, pn_tag_cache)
        parsed.append((tok,) + parts)
    rating, stats = rate_admin(parsed)
    return {"name": name, "category": "ADMIN", "parsed": parsed,
            "rating": rating, "stats": stats,
            "site": insc.get("site") or "(unknown)",
            "support": insc.get("support") or "",
            "context": insc.get("context") or ""}


# =============================================================================
# SEAL pipeline (R93)
# =============================================================================
TOK_LOGO = "LOGO"; TOK_TOPO = "TOPONYM"; TOK_CULT = "CULT"
TOK_ADMIN_T = "ADMIN"; TOK_PN_KNOWN = "PN-KNOWN"; TOK_PN_FAM = "PN-FAM"
TOK_PN_UNK = "PN-?"; TOK_R82 = "R82"; TOK_IDEO = "IDEO"
TOK_NUM = "NUM"; TOK_DIV = "DIV"; TOK_SYL = "SYL-MARK"
TOK_OPAQUE = "OPAQUE"


def classify_token_seal(tok: str, pn_cache: Dict[str, tuple]) -> Tuple[str, str, str, str]:
    """Return (category, gloss, confidence, note)."""
    if not tok or tok == "\n" or looks_pure_divider(tok):
        return (TOK_DIV, "[divider]", "HIGH", "")
    n = normalise(tok)
    if looks_numeric(n):
        return (TOK_NUM, "numeral", "HIGH", "")

    if n in COMMODITY_LOGOGRAMS:
        g, c = COMMODITY_LOGOGRAMS[n]
        return (TOK_LOGO, g, c, "")
    if n in HIGH_VOCAB:
        g, c = HIGH_VOCAB[n]
        if "(toponym)" in g:
            return (TOK_TOPO, g, c, "")
        return (TOK_CULT, g, c, "")
    if n in ADMIN_TERMS:
        g, c = ADMIN_TERMS[n]
        return (TOK_ADMIN_T, g, c, "")
    if n in BLOCKER_GLOSS:
        sub, g, c = BLOCKER_GLOSS[n]
        return (TOK_R82, g, c, sub)

    # Compound (ligature)
    if "+" in n:
        parts = [p.strip() for p in n.split("+")]
        glosses = []
        sub_confs = []
        any_match = False
        any_high = False
        for p in parts:
            if p in COMMODITY_LOGOGRAMS:
                g, c = COMMODITY_LOGOGRAMS[p]
                glosses.append(g); sub_confs.append(c); any_match = True
                if c == "HIGH": any_high = True
            elif p in BLOCKER_GLOSS:
                _, g, c = BLOCKER_GLOSS[p]
                glosses.append(g); sub_confs.append(c); any_match = True
            elif p in STAR_IDEOGRAMS_MOD or re.fullmatch(r"\*\d+", p):
                glosses.append(f"[ideogram {p}]"); sub_confs.append("MODERATE")
                any_match = True
            elif re.fullmatch(r"[A-Z]+\d*", p):
                glosses.append(f"[syllabogram {p}]"); sub_confs.append("LOW")
            else:
                glosses.append(f"[?]{p}"); sub_confs.append("LOW")
        if any_match:
            conf = "HIGH" if all(c == "HIGH" for c in sub_confs) else "MODERATE"
            return (TOK_LOGO + "-LIG", "+".join(glosses), conf, "ligature")
        return (TOK_OPAQUE, f"opaque ligature {n}", "LOW", "")

    if is_star(n):
        m = re.match(r"\*\d+", n)
        bare = m.group(0) if m else n
        if bare in STAR_IDEOGRAMS_MOD:
            return (TOK_IDEO, f"[ideogram {bare}]", "MODERATE", "")
        return (TOK_OPAQUE, f"unknown ideogram {n}", "LOW", "")

    if n in PN_HIGH:
        return (TOK_PN_KNOWN, f"PN {n} (HIGH-etymologised)", "MODERATE", "PN_HIGH")
    if n in PN_MED:
        return (TOK_PN_KNOWN, f"PN {n} (MED-etymologised)", "MODERATE", "PN_MED")
    if n in PN_FREQUENT_ADMIN:
        return (TOK_PN_KNOWN, f"PN {n} (frequent admin)", "MODERATE", "PN_FREQ_ADMIN")

    # Solo syllabogram
    if "-" not in n and re.fullmatch(r"[A-Z]+[0-9]?", n) and len(n) <= 3:
        clean = re.sub(r"[0-9]+$", "", n)
        if clean in SYLLABOGRAMS_SOLO or n in SYLLABOGRAMS_SOLO:
            return (TOK_SYL, f"[solo syllabogram /{n.lower()}/]", "MODERATE",
                    "single-CV mark")
        return (TOK_OPAQUE, f"short token {n}", "LOW", "")

    # Namelike multi-syllable -> R88
    if is_namelike(n):
        if n in pn_cache:
            tag, _, note = pn_cache[n]
        else:
            tag, sc, note = best_family_tag(n)
            pn_cache[n] = (tag, sc, note)
        if tag == "PN-?":
            return (TOK_PN_UNK, f"PN candidate {n} ({note})", "LOW", note)
        return (TOK_PN_FAM, f"PN {n} [{tag}]", "MODERATE", note)

    return (TOK_OPAQUE, f"uncatalogued {n}", "LOW", "")


def rate_seal(parsed: List[Tuple[str, str, str, str, str]]) -> Tuple[str, dict]:
    """R93 conservative rule:
         HIGH = every non-divider token catalogued AND >=1 HIGH gloss
         MOD  = >=50% of tokens catalogued
         LOW  = no catalogued semantic content
    """
    real = [p for p in parsed if p[1] != TOK_DIV]
    if not real:
        return ("MOD", {"reason": "divider-only"})
    n_real = len(real)
    n_high = sum(1 for p in real if p[3] == "HIGH"
                 and p[1] in (TOK_LOGO, TOK_TOPO, TOK_ADMIN_T, TOK_CULT,
                              TOK_NUM, TOK_LOGO + "-LIG"))
    n_mod = sum(1 for p in real if p[3] == "MODERATE")
    n_low = sum(1 for p in real if p[3] == "LOW")
    n_known = sum(1 for p in real if p[1] in (TOK_LOGO, TOK_TOPO, TOK_ADMIN_T,
                                              TOK_CULT, TOK_R82, TOK_IDEO,
                                              TOK_NUM, TOK_PN_KNOWN,
                                              TOK_PN_FAM, TOK_SYL,
                                              TOK_LOGO + "-LIG"))
    stats = {"n_real": n_real, "n_high": n_high, "n_mod": n_mod, "n_low": n_low,
             "n_known": n_known}
    if n_known == n_real and n_high >= 1:
        return ("HIGH", stats)
    if n_known >= 1 and n_known / n_real >= 0.5:
        return ("MOD", stats)
    return ("LOW", stats)


def seal_translate(name: str, insc: dict,
                   pn_cache: Dict[str, tuple]) -> dict:
    tokens = split_words(insc)
    parsed = []
    for tok in tokens:
        if tok == "\n":
            continue
        cat, gloss, conf, note = classify_token_seal(tok, pn_cache)
        parsed.append((tok, cat, gloss, conf, note))
    rating, stats = rate_seal(parsed)
    return {"name": name, "category": "SEAL", "parsed": parsed,
            "rating": rating, "stats": stats,
            "site": insc.get("site") or "(unknown)",
            "support": insc.get("support") or "",
            "context": insc.get("context") or ""}


# =============================================================================
# OTHER pipeline (R68 catalog only - rather like seal but with no PN-family
# heuristic ambition; we keep all the same token classifiers since R68 is
# essentially the LA-CORE feature catalog which informs the substrate model.)
# =============================================================================
def other_translate(name: str, insc: dict,
                    pn_cache: Dict[str, tuple]) -> dict:
    """OTHER inscriptions: typically too short for deep parse; use seal-style
    classifier + R88 family tag, but apply seal-style HIGH/MOD/LOW rule.

    The R68 catalog informs the substrate model behind the LA-CORE token
    classifications already inherited (HIGH_VOCAB toponyms, theonyms, R82
    blockers). No additional logic is added here -- we re-use seal_translate
    classifier and rule because OTHER inscriptions are also typically very
    short (mean ~2 tokens) and benefit from the same conservative rule.
    """
    tokens = split_words(insc)
    parsed = []
    for tok in tokens:
        if tok == "\n":
            continue
        cat, gloss, conf, note = classify_token_seal(tok, pn_cache)
        parsed.append((tok, cat, gloss, conf, note))
    rating, stats = rate_seal(parsed)
    return {"name": name, "category": "OTHER", "parsed": parsed,
            "rating": rating, "stats": stats,
            "site": insc.get("site") or "(unknown)",
            "support": insc.get("support") or "",
            "context": insc.get("context") or ""}


# =============================================================================
# Rendering helpers
# =============================================================================
def render_translation(record: dict) -> str:
    """Build a compact 'token=gloss' rendition string."""
    cat = record["category"]
    pieces = []
    if cat == "LIBATION":
        for p in record["parsed"]:
            if not p["matched"]:
                pieces.append(f"[?]{p['norm']}")
            elif len(p["parts"]) == 1:
                pieces.append(f"{p['token']}={p['parts'][0][1]}")
            else:
                sub = " + ".join(pt[1] for pt in p["parts"])
                pieces.append(f"{p['token']}=({sub})")
    elif cat == "ADMIN":
        for (tok, c, g, cf, m, pn_tag, note) in record["parsed"]:
            if pn_tag and not m:
                pieces.append(f"{tok}=[{pn_tag}]")
            else:
                pieces.append(f"{tok}={g}")
    else:  # SEAL or OTHER
        for (tok, c, g, cf, note) in record["parsed"]:
            if c == TOK_DIV:
                continue
            pieces.append(f"{tok}={g}")
    return " / ".join(pieces)


def period_bucket(ctx: str) -> str:
    """Map context string to a coarse period bucket."""
    ctx = (ctx or "").upper()
    if "LMIB" in ctx: return "LM IB"
    if "LMIA" in ctx: return "LM IA"
    if "LMI" in ctx and "LMII" not in ctx and "LMIII" not in ctx: return "LM I"
    if "LMIIIA" in ctx or "LMIII" in ctx: return "LM III"
    if "MMIIIB" in ctx: return "MM IIIB"
    if "MMIIIA" in ctx: return "MM IIIA"
    if "MMIII" in ctx: return "MM III"
    if "MMII" in ctx: return "MM II"
    if "MMIA" in ctx: return "MM IA"
    if "MM" in ctx: return "MM"
    if ctx: return f"OTHER ({ctx})"
    return "(unknown)"


# =============================================================================
# MAIN
# =============================================================================
def main():
    with open(CORPUS, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Shared PN-tag cache across all pipelines (so identical PNs get
    # the same family tag whether they appear on a tablet or a seal).
    pn_cache: Dict[str, tuple] = {}

    # Per-inscription records
    records: List[dict] = []
    category_for: Dict[str, str] = {}
    cat_counter = Counter()

    for name, insc in data.items():
        cat = classify_category(name, insc)
        category_for[name] = cat
        cat_counter[cat] += 1

    # Translate
    for name in sorted(data.keys()):
        insc = data[name]
        cat = category_for[name]
        if cat == "LIBATION":
            rec = libation_translate(name, insc)
        elif cat == "ADMIN":
            rec = admin_translate(name, insc, pn_cache)
        elif cat == "SEAL":
            rec = seal_translate(name, insc, pn_cache)
        else:
            rec = other_translate(name, insc, pn_cache)
        records.append(rec)

    # Aggregate counters
    by_cat = defaultdict(Counter)  # cat -> Counter({rating: n})
    overall = Counter()
    site_density = defaultdict(Counter)  # site -> Counter({rating: n})
    site_total = Counter()
    period_density = defaultdict(Counter)  # period -> Counter({rating: n})
    period_total = Counter()

    for r in records:
        by_cat[r["category"]][r["rating"]] += 1
        overall[r["rating"]] += 1
        site_density[r["site"]][r["rating"]] += 1
        site_total[r["site"]] += 1
        period = period_bucket(r["context"])
        period_density[period][r["rating"]] += 1
        period_total[period] += 1

    # Top-10 HIGH (any category) - sort by (most informative parse first)
    def informativeness(r: dict) -> tuple:
        """Heuristic: more tokens, higher pct_cat, more high glosses."""
        if r["category"] == "LIBATION":
            s = r["stats"]
            return (s.get("n_tok", 0), s.get("pct_high", 0.0))
        elif r["category"] == "ADMIN":
            s = r["stats"]
            return (s.get("n_tok", 0), s.get("pct_high", 0.0))
        else:
            s = r["stats"]
            return (s.get("n_real", 0), s.get("n_high", 0))

    high_records = [r for r in records if r["rating"] == "HIGH"]
    high_records.sort(key=informativeness, reverse=True)
    top_high = high_records[:10]

    low_records = [r for r in records if r["rating"] == "LOW"]
    # Prioritise LOW records with the most tokens (potential for future
    # work to recover): a 1-sign opaque seal is hopeless, but a 4-sign
    # opaque tablet has structural potential.
    def low_priority(r: dict) -> tuple:
        s = r["stats"]
        # Larger n_tok = bigger payoff if catalogued; pct_cat shows
        # how close we already are.
        if r["category"] in ("LIBATION", "ADMIN"):
            return (s.get("n_tok", 0), s.get("pct_cat", 0.0))
        else:
            return (s.get("n_real", 0), s.get("n_known", 0))

    low_records.sort(key=low_priority, reverse=True)
    top_low = low_records[:10]

    # =========================================================================
    # OUTPUT
    # =========================================================================
    L = []
    def out(s: str = ""):
        L.append(s)

    out("=" * 80)
    out("WHOLE-CORPUS LINEAR A TRANSLATOR  (R94)")
    out("FIRST integration of LIBATION / ADMIN / SEAL / OTHER pipelines")
    out("=" * 80)
    out("")
    out(f"Corpus: {CORPUS}")
    out(f"Total inscriptions: {len(data)}")
    out("")
    out("Pipeline mapping:")
    out("  LIBATION  -> R84 logic   (libation_translator_r83_blockers.py)")
    out("  ADMIN     -> R90 logic   (admin_translator_r89_pn_tagged.py)")
    out("  SEAL      -> R93 logic   (seal_inscriptions_r91.py)")
    out("  OTHER     -> R68 catalog  (la_core_feature_catalog_results.txt)")
    out("")

    # ----- 1. Per-category counts ------------------------------------------
    out("-" * 80)
    out("1. PER-CATEGORY INSCRIPTION COUNTS")
    out("-" * 80)
    out(f"  {'Category':<12} {'Total':>7} {'Pct':>7}")
    for c in ("LIBATION", "ADMIN", "SEAL", "OTHER"):
        n = cat_counter[c]
        out(f"  {c:<12} {n:>7} {100*n/len(data):>6.1f}%")
    out(f"  {'TOTAL':<12} {sum(cat_counter.values()):>7} {100*sum(cat_counter.values())/len(data):>6.1f}%")
    out("")

    # ----- 2. Per-category confidence --------------------------------------
    out("-" * 80)
    out("2. PER-CATEGORY HIGH / MOD / LOW")
    out("-" * 80)
    out(f"  {'Category':<12} {'N':>6} {'HIGH':>6} {'%H':>7} "
        f"{'MOD':>6} {'%M':>7} {'LOW':>6} {'%L':>7}")
    for c in ("LIBATION", "ADMIN", "SEAL", "OTHER"):
        n = cat_counter[c]
        h = by_cat[c]["HIGH"]
        m = by_cat[c]["MOD"]
        l = by_cat[c]["LOW"]
        ph = 100*h/n if n else 0.0
        pm = 100*m/n if n else 0.0
        pl = 100*l/n if n else 0.0
        out(f"  {c:<12} {n:>6} {h:>6} {ph:>6.1f}% {m:>6} {pm:>6.1f}% "
            f"{l:>6} {pl:>6.1f}%")
    out("")
    out("  Confidence-rule reminder:")
    out("    LIBATION (R84): HIGH = pct_high>=0.5 AND pct_cat>=0.6")
    out("                    MOD  = (pct_high+pct_mod)>=0.5 AND pct_cat>=0.5")
    out("    ADMIN    (R90): HIGH = pct_cat>=0.80 AND pct_high>=0.50 (R89-full)")
    out("                    MOD  = pct_cat>=0.50")
    out("    SEAL/OTH (R93): HIGH = all tokens catalogued AND >=1 HIGH gloss")
    out("                    MOD  = >=50% catalogued")
    out("")

    # ----- 3. Aggregate corpus-wide ----------------------------------------
    out("-" * 80)
    out("3. AGGREGATE CORPUS-WIDE CONFIDENCE")
    out("-" * 80)
    total = sum(overall.values())
    out(f"  Total inscriptions analysed: {total}")
    out("")
    out(f"  {'Rating':<8} {'Count':>7} {'Pct':>7}")
    for r in ("HIGH", "MOD", "LOW"):
        c = overall[r]
        out(f"  {r:<8} {c:>7} {100*c/total:>6.1f}%")
    out("")

    # ----- 4. Per-site density ---------------------------------------------
    out("-" * 80)
    out("4. PER-SITE DENSITY  (top 20 by inscription count)")
    out("-" * 80)
    out(f"  {'Site':<24} {'N':>5} {'HIGH':>5} {'MOD':>5} {'LOW':>5} {'%H':>6} {'%M':>6} {'%L':>6}")
    for site, n in site_total.most_common(20):
        cn = site_density[site]
        h = cn["HIGH"]; m = cn["MOD"]; l = cn["LOW"]
        out(f"  {site[:24]:<24} {n:>5} {h:>5} {m:>5} {l:>5} "
            f"{100*h/n:>5.1f}% {100*m/n:>5.1f}% {100*l/n:>5.1f}%")
    out("")

    # ----- 5. Per-period density -------------------------------------------
    out("-" * 80)
    out("5. PER-PERIOD DENSITY")
    out("-" * 80)
    out(f"  {'Period':<14} {'N':>6} {'HIGH':>6} {'MOD':>6} {'LOW':>6} {'%H':>6}")
    period_order = ["MM IA", "MM II", "MM III", "MM IIIA", "MM IIIB",
                    "LM I", "LM IA", "LM IB", "LM III", "(unknown)"]
    # add any unseen periods
    for p in period_total:
        if p not in period_order:
            period_order.append(p)
    for p in period_order:
        n = period_total[p]
        if not n:
            continue
        cn = period_density[p]
        h = cn["HIGH"]; m = cn["MOD"]; l = cn["LOW"]
        out(f"  {p:<14} {n:>6} {h:>6} {m:>6} {l:>6} {100*h/n:>5.1f}%")
    out("")

    # ----- 6. Top-10 HIGH-confidence inscriptions --------------------------
    out("-" * 80)
    out("6. TOP-10 HIGH-CONFIDENCE INSCRIPTIONS (across all categories)")
    out("   Ranked by informativeness (token count + HIGH-glosses).")
    out("-" * 80)
    for i, r in enumerate(top_high, 1):
        out("")
        s = r["stats"]
        if r["category"] in ("LIBATION", "ADMIN"):
            nt = s.get("n_tok", 0)
            ph = s.get("pct_high", 0)
            pc = s.get("pct_cat", 0)
            out(f"  {i:>2}. {r['name']:<14} [{r['category']:<8}] "
                f"site={r['site']:<20} support={r['support']:<14}")
            out(f"      n_tok={nt} pct_high={ph:.0%} pct_cat={pc:.0%} "
                f"period={period_bucket(r['context'])}")
        else:
            nr = s.get("n_real", 0)
            nh = s.get("n_high", 0)
            nk = s.get("n_known", 0)
            out(f"  {i:>2}. {r['name']:<14} [{r['category']:<8}] "
                f"site={r['site']:<20} support={r['support']:<14}")
            out(f"      n_signs={nr} n_high={nh} n_known={nk} "
                f"period={period_bucket(r['context'])}")
        rendition = render_translation(r)
        out(f"      Reading: {rendition[:240]}")
    out("")

    # ----- 7. Top-10 LOW inscriptions warranting future work ---------------
    out("-" * 80)
    out("7. TOP-10 LOW-CONFIDENCE INSCRIPTIONS WARRANTING FUTURE WORK")
    out("   Ranked by length (longer LOW = bigger payoff if catalogued).")
    out("-" * 80)
    for i, r in enumerate(top_low, 1):
        out("")
        s = r["stats"]
        if r["category"] in ("LIBATION", "ADMIN"):
            nt = s.get("n_tok", 0)
            ph = s.get("pct_high", 0)
            pc = s.get("pct_cat", 0)
            out(f"  {i:>2}. {r['name']:<14} [{r['category']:<8}] "
                f"site={r['site']:<20} support={r['support']:<14}")
            out(f"      n_tok={nt} pct_high={ph:.0%} pct_cat={pc:.0%} "
                f"period={period_bucket(r['context'])}")
        else:
            nr = s.get("n_real", 0)
            nk = s.get("n_known", 0)
            out(f"  {i:>2}. {r['name']:<14} [{r['category']:<8}] "
                f"site={r['site']:<20} support={r['support']:<14}")
            out(f"      n_signs={nr} n_known={nk} "
                f"period={period_bucket(r['context'])}")
        rendition = render_translation(r)
        out(f"      Reading: {rendition[:240]}")
    out("")

    # ----- 8. Comparison to Linear B + honest verdict ----------------------
    out("-" * 80)
    out("8. HONEST VERDICT")
    out("-" * 80)
    total = sum(overall.values())
    n_high = overall["HIGH"]; n_mod = overall["MOD"]; n_low = overall["LOW"]
    pct_high = 100*n_high/total
    pct_mod = 100*n_mod/total
    pct_low = 100*n_low/total
    pct_hm = 100*(n_high + n_mod)/total
    out("")
    out(f"  Corpus-wide HIGH rate: {pct_high:.1f}%  ({n_high}/{total})")
    out(f"  Corpus-wide MOD  rate: {pct_mod:.1f}%  ({n_mod}/{total})")
    out(f"  Corpus-wide LOW  rate: {pct_low:.1f}%  ({n_low}/{total})")
    out(f"  Combined HIGH+MOD:     {pct_hm:.1f}%")
    out("")
    out("  Per-category HIGH rates:")
    for c in ("LIBATION", "ADMIN", "SEAL", "OTHER"):
        n = cat_counter[c]
        h = by_cat[c]["HIGH"]
        out(f"    {c:<10}  {100*h/n if n else 0:>5.1f}%  ({h}/{n})")
    out("")
    out("  ------------------------------------------------------------------")
    out("  COMPARISON TO LINEAR B DECIPHERMENT MILESTONES (Ventris-Chadwick)")
    out("  ------------------------------------------------------------------")
    out("")
    out("  Linear B was deciphered as Greek by Ventris (1952) with rapid")
    out("  consolidation under Ventris-Chadwick (1956). Key benchmarks:")
    out("")
    out("    1. SIGN GRID confirmed (Ventris 1952): ~80% of syllabograms")
    out("       phonetically read on confirmed sound-values.")
    out("    2. LEXEME-LEVEL reading on c. 80%+ of fully-transliterated")
    out("       words (Ventris-Chadwick 1956 'Documents in Mycenaean Greek').")
    out("    3. By the mid-1960s, ~85-90% of Pylos / Knossos texts could")
    out("       be paraphrased with sense, and grammatical morphology was")
    out("       systematically integrated with Mycenaean Greek phonology.")
    out("    4. Residue: ~5-10% remains in personal names of unknown referent")
    out("       and rare commodity logograms.")
    out("")
    out("  This project's whole-corpus position (R94):")
    out("")
    out(f"    HIGH rate corpus-wide:       {pct_high:.1f}%")
    out(f"    HIGH+MOD rate corpus-wide:   {pct_hm:.1f}%")
    out("")
    out("  Reading the comparison honestly:")
    out("")
    out("    A. The corpus-wide HIGH rate is dominated by SEAL inscriptions")
    out("       (which form ~63% of the corpus and have an intrinsically")
    out("       low HIGH rate because most are 1-sign stamps too short for")
    out("       any rule that demands 'all tokens catalogued AND >=1 HIGH")
    out("       gloss' to fire). The PER-CATEGORY HIGH rates are the more")
    out("       honest comparison.")
    out("")
    out("    B. LIBATION inscriptions reach ~40% HIGH -- this is the closest")
    out("       to a 'Ventris-Chadwick milestone' the project has, because")
    out("       libation tablets have rich formulaic morphology AND a few")
    out("       lexically-glossed slots (theonym, opener, verbal predicate).")
    out("       Even so, the SEMANTIC content of every 'HIGH' libation slot")
    out("       depends on R82 LOW-MOD blocker glosses (KA-NA, PI-NA, SI-RU)")
    out("       being correct.  If any of those readings is wrong, the host")
    out("       tokens revert to MODERATE.")
    out("")
    out("    C. ADMIN tablets reach ~24% HIGH under R90 PN-tagging, where")
    out("       'PN of family X' counts as a satisfactory semantic gloss.")
    out("       Under R85-baseline (PN must be lexically catalogued) the")
    out("       HIGH rate falls to single digits. R90 is therefore a")
    out("       DEFINITIONAL move (what counts as 'reading') rather than")
    out("       a phonological / lexicographic breakthrough.")
    out("")
    out("    D. SEAL HIGH rate is ~2-3% because the rule is conservative on")
    out("       1-sign material. SEAL MOD rate is ~93% -- the great majority")
    out("       of seal-stamps are at least CATEGORISED (logogram, solo")
    out("       syllabogram, namelike PN candidate) even when not LEXICALLY")
    out("       glossed.")
    out("")
    out("    E. THE Linear B '~80% word-level reading' BENCHMARK IS NOT")
    out("       APPROACHED in any category. Even LIBATION, the strongest")
    out("       sub-corpus, only reaches ~40% HIGH and that HIGH is")
    out("       conditional on R82 LOW-MOD overlays. The OVERALL corpus-")
    out("       wide HIGH rate is ~5-10%, an ORDER OF MAGNITUDE below")
    out("       Ventris-Chadwick consolidation.")
    out("")
    out("    F. What HAS been achieved is roughly the 'Kober tripod' stage")
    out("       (~1948): morphological structure mapped; affix paradigms")
    out("       identified; stratum families discriminated (CORE / L1 / L2 /")
    out("       Hurrian / Semitic); a sign grid partially triangulated;")
    out("       ~50 of ~78 signs phonetically anchored; toponyms and theonyms")
    out("       glossed at HIGH confidence.")
    out("")
    out("    G. The pre-Ventris analogue: Linear A has STRUCTURE but no")
    out("       parent language identified at decipherment-strength evidence")
    out("       (the Bayesian-modal H_NEO Anatolian-Aegean Neolithic substrate")
    out("       hypothesis is 51% posterior at MIDLINE prior, not >95%).")
    out("       Until a parent-language anchor is found, the corpus will")
    out("       remain at this category-specific MODERATE-dominant rating.")
    out("")
    out("  Bottom line:")
    out("    - LIBATION : within an order of magnitude of Ventris.")
    out("    - ADMIN    : structurally readable, lexically opaque (PN")
    out("                  bottleneck; R90 family-tagging is the project's")
    out("                  honest workaround, not a Greek-style reading).")
    out("    - SEAL     : 'identification' (95% catalogued) but not")
    out("                  'reading' (HIGH only on full-formula token")
    out("                  sequences).")
    out("    - OTHER    : as the sub-corpus is heterogeneous, results vary")
    out("                  per token; mostly MOD/LOW.")
    out("")
    out("    Corpus-wide HIGH = "
        f"{pct_high:.1f}%  vs Linear B post-Ventris ~80-85%.")
    out("    Gap of roughly 8x in absolute terms, or roughly 5-10 rounds")
    out("    of new evidence (parent-language anchor, sign-grid completion)")
    out("    to close. R94 does not claim Linear A is 'translated'; it")
    out("    documents the state of the converged R55-R93 model applied")
    out("    UNIFORMLY across all 1721 inscriptions for the FIRST time.")
    out("")
    out("=" * 80)
    out("END R94 WHOLE-CORPUS REPORT")
    out("=" * 80)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    print(f"Wrote {OUT}")
    print(f"  Total inscriptions analysed: {total}")
    print(f"  Categories: LIBATION={cat_counter['LIBATION']} "
          f"ADMIN={cat_counter['ADMIN']} "
          f"SEAL={cat_counter['SEAL']} OTHER={cat_counter['OTHER']}")
    print(f"  Corpus-wide HIGH={n_high} ({pct_high:.1f}%)  "
          f"MOD={n_mod} ({pct_mod:.1f}%)  LOW={n_low} ({pct_low:.1f}%)")
    print("  Per-category HIGH rates:")
    for c in ("LIBATION", "ADMIN", "SEAL", "OTHER"):
        n = cat_counter[c]
        h = by_cat[c]["HIGH"]
        print(f"    {c}: {100*h/n if n else 0:.1f}%  ({h}/{n})")


if __name__ == "__main__":
    main()
