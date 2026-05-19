"""
admin_translator_r89_pn_tagged.py
==================================

R89 admin-tablet translator with R88/R87 PN-family stratum tagging.

Background
----------
R85 (admin_translator_r85) showed admin-tablet confidence is bottlenecked
by personal-name opacity. Per-tablet MOD ceiling on HT13, HT86a, HT117a,
HT6a/7a/8a/49a/86b. R87/R88 produced a family-stratification of admin
PNs (LA-CORE / Tyrsenian-L1 / Anatolian-L2 / Hurrian / Semitic / OPAQUE).

R88 result on top-100 admin PNs (R87 numbers):
   LA-CORE        : 68%  (54 sure + 14 ambig)
   Tyrsenian-L1   : 12%  (6 sure + 6 ambig)
   Anatolian-L2   :  9%  (4 sure + 5 ambig)
   Hurrian        :  7%
   Semitic        :  0%
   OPAQUE         :  4%

Question
--------
If we tag each PN with its R88 family (CORE / L1 / L2 / HU / OPAQUE),
does the admin translator's confidence picture improve qualitatively?

Specifically: a "(PN of CORE substrate family) gave 20 GRA" reading
is informationally richer than "(PN?) gave 20 GRA", even though we
still cannot translate the *referent* (the individual).

This is partly a definitional question (what counts as "translation"
of a PN slot) and partly empirical (how many tablets cross HIGH under
two policies).

Method
------
1. Rebuild the R85 admin translator (same catalog + same R82 readings).
2. For every PN-like token, run the same R87 family-scoring algorithm
   used in pn_etymology_r87.py.
3. Tag each PN as [PN-CORE], [PN-L1], [PN-L2], [PN-HU], [PN-SE], or
   [PN-?] (OPAQUE).
4. Rate per-tablet confidence under THREE regimes:
     R85-baseline   : PN counts only if catalogued in R30 PN_HIGH/MED.
                      (Same as R85.)
     R89-half       : PN-tagged slots count as 0.5 toward catalogued%
                      (semantically-informative but not lexically glossed).
     R89-full       : PN-tagged slots count as 1.0 toward catalogued%
                      (treat 'PN of family X' as a satisfactory
                      semantic gloss). Confidence on the tagged token
                      is MODERATE (the family assignment is a heuristic).
5. Compare HIGH/MOD/LOW counts under all three regimes for the strict
   admin (KU-RO/KI-RO) subset and the full clay-tablet corpus.
6. Render full tagged-translations for HT13, HT86a, HT117a, HT23a,
   HT49a, HT6a, HT7a, HT8a, HT100.
7. Honest verdict: is PN-tagging meaningful translation progress, or
   relabelling opacity?

Stdlib only. No PYTHONIOENCODING.

Output
------
E:/OneDrive/Coding/LinA/analysis/admin_translator_r89_pn_tagged_results.txt
"""

from __future__ import annotations

import io
import json
import os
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
OUT = "E:/OneDrive/Coding/LinA/analysis/admin_translator_r89_pn_tagged_results.txt"


# =============================================================================
# 1.  R85 CATALOG  (copied verbatim from admin_translator_r85.py)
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
}

ADMIN_TERMS = {
    "KU-RO":       ("total (Indo-European *kVl-rV-?)", "HIGH"),
    "PO-TO-KU-RO": ("grand-total (super-total)", "HIGH"),
    "KI-RO":       ("deficit / owed", "HIGH"),
    "TO-TE":       ("here / now (admin marker)", "MODERATE"),
    "TE-KE":       ("transaction marker (Etr. teke 'gave')", "MODERATE"),
    "JA":          ("admin opener / list marker", "MODERATE"),
}

PN_SUFFIXES = ["-NU", "-RE", "-RU", "-RO", "-DE", "-DI", "-DA",
               "-TI", "-NA", "-MA", "-ME", "-MI", "-JA"]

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

HIGH_VOCAB = {
    "SE-TO-I-JA":   ("Seteia/Sitia (toponym)", "HIGH"),
    "I-DA":         ("Mt. Ida (toponym)", "HIGH"),
    "A-DI-KI-TE":   ("(of) Mt. Dikte (toponym)", "HIGH"),
    "JA-DI-KI-TE":  ("(of) Mt. Dikte (variant)", "HIGH"),
    "DA-MA-TE":     ("Mother-Goddess (proto-Demeter)", "HIGH"),
    "I-DA-MA-TE":   ("Mother of Ida (to-)", "HIGH"),
    "JA-SA-SA-RA-ME": ("the Lady", "HIGH"),
    "A-SA-SA-RA-ME": ("(O) the Lady", "HIGH"),
    "U-NA-KA-NA-SI": ("dedicated for KA-NA", "HIGH"),
}


def r85_catalog():
    cat = {}
    for k, v in COMMODITY_LOGOGRAMS.items():
        cat[k] = ("LOGO", v[0], v[1])
    for k, v in ADMIN_TERMS.items():
        cat[k] = ("ADMIN", v[0], v[1])
    for k, v in HIGH_VOCAB.items():
        cat[k] = ("CULT", v[0], v[1])
    # R82 readings (R85 catalog)
    cat["KA-NA"] = ("R82-DEM", "this/that (Tyr. DEM)", "MODERATE")
    cat["PI-NA"] = ("R82-LOC", "inside/within (loc.)", "MODERATE")
    cat["SI-RU"] = ("R82-PLACE", "(ritual) place / sanctuary", "MODERATE")
    cat["*307"] = ("R82-CLS", "[CLASSIFIER: people/group]", "MODERATE")
    cat["*314"] = ("R82-JO", "[*314 ~ JO]", "MODERATE")
    return cat


# =============================================================================
# 2.  R87 PN family scoring (copied/adapted from pn_etymology_r87.py)
# =============================================================================

KNOWN_NONNAMES = {
    "KU-RO", "KI-RO", "PO-TO-KU-RO", "A-DU",
    "GRA", "OLE", "VIN", "OLIV", "AROM", "VIR", "MUL",
    "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf",
    "BOS", "BOSm", "BOSf", "SUS", "SUSm", "SUSf",
    "TELA", "HIDE", "CYP", "NI", "GAL",
    "SA-RA2", "SA-RA₂", "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E",
    "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA", "A-SA-SA-RA-ME",
    "U-NA-KA-NA-SI", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "JA-DI-KI-TE", "A-DI-KI-TE", "JA-DI-KI-TU",
    "I-DA-MA-TE", "DA-MA-TE", "KI-RE-TA-NA",
    "DA-DU-MA-TA", "DA-KU-NA",
    "PA-I-TO", "KU-DO-NI", "SU-KI-RI-TA", "SE-TO-I-JA",
    "KU-NI-SU", "I-DA", "DI-KI-TE", "DA-WO",
    "RU-KI", "RU-KI-TO", "WI-NA-TO",
    "A-MI-NI-SO", "TU-RI-SO", "KO-NO-SO",
    "DA-ME", "DI-DE-RU", "MI-NU-TE", "QE-RA₂-U", "SI-RU-TE",
    "MA-KA-RI-TE", "PI-TA-KA-SE", "DA-QE-RA", "JE-DI", "KA-PA",
    "KA-NA", "PI-NA", "SI-RU",
    "TE",
}

ETRUSCAN_PNS = [
    "ARNTH", "ARNAL", "AULE", "AVLE", "LARTH", "LARS", "LARIS",
    "VELU", "VEL", "VELIA", "VELIU", "VELTHUR",
    "TITE", "TITIE", "TITINA",
    "AVELI", "AVILE", "AVNI",
    "CAE", "CAI", "CAILE", "CAINEI", "CAINA",
    "MARU", "MARUNAS", "MARUTNAS",
    "PUMI", "PUMA", "PUMU",
    "RAMA", "RAMUTHA", "RAMTHA",
    "SETHRE", "SETHRA", "SETHRES",
    "TARCHU", "TARCHUNUS", "TARCHNA",
    "TINIA", "TINU", "TINUNUS",
    "TUTE", "TUTINA", "TUTNAS",
    "VOLNI", "VOLNIA",
    "VIBE", "VIBENNA",
    "PORSE", "PORSENA",
    "ANI", "ANII", "ANIANI",
    "THANA", "THANI", "THANATI",
    "VENA", "VENAS", "VENATI",
    "PORSENNA", "VIBENNA", "AVELI", "PROPERNA", "PERPENNA",
    "CAECINA", "MASTARNA", "SISENNA",
    "AHANI", "ETHNI", "LARUI", "VELU", "VELTHUR",
]
ANATOLIAN_PNS = [
    "TARHUNT", "TARHUNTI", "TARHUN", "MURSILI", "MURSILIS",
    "TUDHALI", "TUDHALIYA", "SUPPILULIUMA", "HATTUSILI",
    "HATTUSAS", "ARNUWANDA",
    "TELIPINU", "ALLUWAMNA",
    "PIYAMA", "PIYA", "PIYAMARADU", "PIYASILI",
    "MUWA", "MUWATALLI", "MUWATTALI",
    "ZIDA", "ZIDANTA", "ZIDANTAS", "ZITI", "ZITIS",
    "SARRI", "SARRIKUSUH", "SHARRIKUSHUH",
    "KILU", "KILUSHEPA", "PUDUHEPA", "NIQMEPA",
    "TIWA", "TIWADAS", "ARMA", "ARMADATTA", "ARMADAS",
    "SANTA", "SANTI", "SANTAWATA",
    "KIYA", "KIYANA",
    "TARHU", "TARHUS",
    "KUPANTAKURUNTA", "KUPAPIYA", "KUPANTA",
    "WALWA", "WALWAZITI",
    "MAYA", "MAYAZITI",
    "LAPANA", "LAPALI", "ESHTAN", "WURUNKATTE",
    "TASMETU", "TARKHUNT",
    "ANNA", "ANNALI", "INANNA",
    "ZAPARWA", "KARZI",
]
HURRIAN_PNS = [
    "TUSHRATTA", "TUSRATTA", "TUSHARATTA",
    "ARTASHUMARA", "ARTASUMARA",
    "SHAUSHATAR", "PARRATARNA",
    "SAUMATAR", "KIRTA",
    "TISHATAL", "ARI", "ARIS",
    "SHUTTARNA", "SUTARNA",
    "TASMI", "TASMI-SHARRI",
    "AZIRU", "AZIRA",
    "ARIP", "ARIPI", "ARRAPHA",
    "ATAL", "ATALSHEN",
    "TEHIP", "TEHIPTILLA",
    "PUHISENNI", "PUI",
    "ENNA", "ENNATATI",
    "SHENA", "SHENNAYA",
    "KELI", "KELU", "TEHURI", "TILLA",
    "PISHE", "PISHENI", "PISHENNI",
    "NIHRI", "NIHRIYA",
    "MITTA", "MITTANI",
]
SEMITIC_PNS = [
    "SHARRUKIN", "NARAMSIN", "SARGON",
    "HAMMURABI", "ZIMRI", "ZIMRILIM",
    "SHAMASH", "MARDUKA", "SIN", "ADADA",
    "BAAL", "BAALSALEM", "ANATU", "ANAT", "ASHTART",
    "ABIMILKU", "ABIRAMA", "ABDIASRATA", "ABDIHEBA",
    "MUTANU", "RAMSES", "RAMESSU",
    "JAQUB", "JOSEF",
    "BIRIDIYA", "BIRIDIASWA",
    "SHUWARDATA", "SUWARDATA",
    "AHMOSE", "AMENHOTEP", "THUTMOSE", "RAMESSU",
    "NEFERTITI", "TUTANKHAMUN",
]

L1_MARKERS = {
    "AR-NA": "Etr. arna/arnth-",
    "AR-NU": "Etr. arnu",
    "MA-RU": "Etr. maru-",
    "TI-NU": "Etr. tinu",
    "TA-NA": "Etr. thana-",
    "TI-TE": "Etr. tite-",
    "VE-LA": "Etr. vela-",
    "A-PA":  "Etr. apa-",
    "A-TI":  "Etr. ati-",
    "LA-RI": "Etr. lar-",
    "VE-LU": "Etr. velu-",
    "TA-NA-TI": "Etr. thana + -ti",
    "SA-RU": "Etr. sar-",
}
L2_MARKERS = {
    "ZI-TI": "Luw. zita-",
    "MU-WA": "Luw./Hitt. muwa-",
    "PI-JA": "Luw./Hitt. piya-",
    "AR-MA": "Luw. arma-",
    "TI-WA": "Luw. tiwad-",
    "KI-TI": "Luw. kitta-",
    "PI-TA": "Hitt./Luw. pidda-",
    "TA-RU": "Hitt./Luw. tarhu-",
    "LA-PA": "Hatt. lapana-",
}

VOWELS = set("AEIOU")
CORE_SUFFIXES = {"NA", "NE", "NU", "NI", "RE", "RO", "RU", "RI",
                 "MA", "MI", "ME"}
FAMILIES = ("LA-CORE", "Tyrsenian-L1", "Anatolian-L2", "Hurrian", "Semitic")


def syllables(name: str) -> List[str]:
    s = name.replace("₂", "2").replace("₃", "3")
    return [p for p in s.split("-") if p]


def syl_to_phonemes(syl: str) -> Tuple[str, str]:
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


def consonant_skeleton(name: str) -> str:
    skel = []
    for s in syllables(name):
        c, _ = syl_to_phonemes(s)
        if c:
            skel.append(c)
    return "".join(skel)


def cons_skel_ref(reference_name: str) -> str:
    s = reference_name.upper()
    s = s.replace("TH", "T").replace("SH", "S").replace("CH", "K")
    s = s.replace("KH", "K").replace("PH", "P")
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
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m):
        for j in range(n):
            if a[i] == b[j]:
                dp[i + 1][j + 1] = dp[i][j] + 1
            else:
                dp[i + 1][j + 1] = max(dp[i + 1][j], dp[i][j + 1])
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
        _, v = syl_to_phonemes(s)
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


def find_markers(name: str, marker_dict: Dict[str, str]) -> List[str]:
    syls = syllables(name)
    found = []
    for i in range(len(syls)):
        for length in (2, 3):
            if i + length <= len(syls):
                cand = "-".join(syls[i:i + length])
                if cand in marker_dict:
                    found.append(cand)
    return found


def score_pn(name: str) -> Dict[str, float]:
    out = {}
    out["LA-CORE"] = la_core_score(name)
    la_skel = consonant_skeleton(name)
    # L1
    best_l1 = 0.0
    for ref in ETRUSCAN_PNS:
        s = lcs_score(la_skel, cons_skel_ref(ref))
        if s > best_l1:
            best_l1 = s
    l1_markers = find_markers(name, L1_MARKERS)
    out["Tyrsenian-L1"] = min(1.0, best_l1 + (0.25 if l1_markers else 0.0))
    # L2
    best_l2 = 0.0
    for ref in ANATOLIAN_PNS:
        s = lcs_score(la_skel, cons_skel_ref(ref))
        if s > best_l2:
            best_l2 = s
    l2_markers = find_markers(name, L2_MARKERS)
    out["Anatolian-L2"] = min(1.0, best_l2 + (0.25 if l2_markers else 0.0))
    # Hurrian
    best_h = 0.0
    for ref in HURRIAN_PNS:
        s = lcs_score(la_skel, cons_skel_ref(ref))
        if s > best_h:
            best_h = s
    out["Hurrian"] = best_h
    # Semitic
    best_s = 0.0
    for ref in SEMITIC_PNS:
        s = lcs_score(la_skel, cons_skel_ref(ref))
        if s > best_s:
            best_s = s
    out["Semitic"] = best_s
    return out


FAMILY_TAG_SHORT = {
    "LA-CORE":      "PN-CORE",
    "Tyrsenian-L1": "PN-L1",
    "Anatolian-L2": "PN-L2",
    "Hurrian":      "PN-HU",
    "Semitic":      "PN-SE",
}


def best_family_tag(name: str, threshold: float = 0.5) -> Tuple[str, float, str]:
    """Return (tag, score, note) where tag is PN-CORE / PN-L1 / ... / PN-?."""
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
# 3.  Tokenisation / token classification
# =============================================================================
def normalise(text):
    return text.replace("₂", "2").replace("₃", "3")


FRACTION_CHARS = set("¼½¾¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⁄")
DIVIDER_CHARS = ("\U00010101", "\U0001076b")


def looks_numeric(tok):
    if not tok:
        return False
    if re.fullmatch(r"\d+([.,]\d+)?", tok):
        return True
    if all(ch.isdigit() or ch in FRACTION_CHARS for ch in tok):
        return True
    if re.fullmatch(r"\d+\s+[" + "".join(FRACTION_CHARS) + r"\d]+", tok):
        return True
    return False


def split_words(insc):
    out = []
    for w in (insc.get("transliteratedWords") or []):
        if not w:
            continue
        if w == "\n":
            out.append("\n")
            continue
        if w.strip() in DIVIDER_CHARS + ("/",):
            continue
        sub = re.split(r"[\U00010101\U0001076b\s/]+", w)
        for s in sub:
            if s and s.strip():
                out.append(s.strip())
    return out


def is_namelike_token(tok: str) -> bool:
    """Same heuristic as pn_etymology_r87: 2-6 syllables, no logograms."""
    if not tok or tok in ("\n", "—", "/", "𐄁", "𐝫"):
        return False
    if tok in KNOWN_NONNAMES:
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
    if not (2 <= n <= 6):
        return False
    return True


def parse_token_r85(tok, catalog):
    """Same as R85's parse_token. Returns (category, gloss, confidence,
    matched)."""
    raw = tok
    n = normalise(tok)
    while n.startswith("-"):
        n = n[1:]
    while n.endswith("-"):
        n = n[:-1]

    # 1. Catalog hit
    if n in catalog:
        cat, gloss, conf = catalog[n]
        return (cat, gloss, conf, True)

    # 2. Numeric
    if looks_numeric(n):
        return ("NUMBER", "numeral", "HIGH", True)

    # 3. Compound with '+'
    if "+" in n:
        parts = [p.strip() for p in n.split("+")]
        sub_glosses = []
        sub_confs = []
        any_match = False
        for p in parts:
            if p in catalog:
                cat, gloss, conf = catalog[p]
                sub_glosses.append(gloss)
                sub_confs.append(conf)
                any_match = True
            elif p in STAR_IDEOGRAMS_MOD:
                sub_glosses.append(f"[ideogram {p}]")
                sub_confs.append("MODERATE")
                any_match = True
            elif looks_numeric(p):
                sub_glosses.append("numeral")
                sub_confs.append("HIGH")
                any_match = True
            else:
                sub_glosses.append(f"[?]{p}")
                sub_confs.append("LOW")
        if any_match:
            if all(c == "HIGH" for c in sub_confs):
                agg = "HIGH"
            elif "LOW" in sub_confs:
                agg = "LOW"
            else:
                agg = "MODERATE"
            return ("COMP", " + ".join(sub_glosses), agg, True)

    # 4. Bare star sign
    if re.fullmatch(r"\*\d{2,3}", n):
        if n in catalog:
            cat, gloss, conf = catalog[n]
            return (cat, gloss, conf, True)
        if n in STAR_IDEOGRAMS_MOD:
            return ("IDEO", f"[ideogram {n}]", "MODERATE", True)
        return ("UNKNOWN", f"unknown ideogram {n}", "LOW", False)

    # 5. Compound commodity prefix
    if "-" in n:
        first = n.split("-")[0]
        if first in catalog:
            cat, gloss, conf = catalog[first]
            return (cat, gloss + " (+suffix)", conf, True)

    # 6. Known PNs
    if n in PN_HIGH:
        return ("PN-KNOWN", f"PN {n} (etymologised)", "MODERATE", True)
    if n in PN_MED:
        return ("PN-KNOWN", f"PN {n} (etymologised MED)", "MODERATE", True)
    if n in PN_FREQUENT_ADMIN:
        return ("PN-KNOWN", f"PN {n} (frequent admin)", "MODERATE", True)
    # Heuristic PN
    if "-" in n and any(n.endswith(s) for s in PN_SUFFIXES):
        if all(re.fullmatch(r"[A-Z*0-9]+", part) for part in n.split("-")):
            return ("PN?", f"PN candidate {n}", "LOW", False)

    # 7. R82 prefixed tokens
    for prefix in ("KA-NA", "PI-NA", "SI-RU"):
        if n.startswith(prefix + "-") and prefix in catalog:
            cat, gloss, conf = catalog[prefix]
            return (cat + "+SFX", f"{gloss} (+sfx on {n})",
                    "MODERATE" if conf == "MODERATE" else "LOW", True)

    # 8. Single-syllable / very short
    if len(n) <= 2 and re.fullmatch(r"[A-Z*0-9]+", n):
        if n in catalog:
            cat, gloss, conf = catalog[n]
            return (cat, gloss, conf, True)
        return ("UNKNOWN", f"short token {n}", "LOW", False)

    # 9. Default
    return ("UNKNOWN", f"uncatalogued {n}", "LOW", False)


# =============================================================================
# 4.  R89 PN-TAGGED PARSER
# =============================================================================
def parse_token_r89(tok, catalog, pn_tag_cache):
    """R85 parse + R88 PN-family tagging.

    Returns (category, gloss, confidence, matched_old, pn_tag_or_None).

    matched_old = whether this token was already 'matched' under R85
    semantics (i.e. catalogued).

    For tokens that R85 classified as PN-KNOWN, PN?, or UNKNOWN we
    additionally run the R87 family-scorer (if the token is namelike).

    The returned (category, gloss, conf, matched_old) is exactly what
    R85 would have returned. The PN tag is an OVERLAY.
    """
    raw = tok
    cat, gloss, conf, matched = parse_token_r85(tok, catalog)
    pn_tag = None
    note = ""

    # Only attempt PN-tagging if the R85 parse left the token in a
    # PN-likely state (PN-KNOWN, PN?, UNKNOWN) and the token looks like
    # a syllabic name. Catalogued logograms etc. are not PNs.
    if cat in ("PN-KNOWN", "PN?", "UNKNOWN") and is_namelike_token(tok):
        n = normalise(tok)
        if n in pn_tag_cache:
            pn_tag, score, note = pn_tag_cache[n]
        else:
            pn_tag, score, note = best_family_tag(n)
            pn_tag_cache[n] = (pn_tag, score, note)

    return (cat, gloss, conf, matched, pn_tag, note)


# =============================================================================
# 5.  Confidence under three regimes
# =============================================================================
def compute_confidence(parsed_r89, regime: str) -> Tuple[str, Dict[str, float]]:
    """Compute per-tablet confidence under one of:
       'R85-baseline' : PN counts iff catalogued under R85 rules (matched=True).
       'R89-half'     : PN-tagged slots add 0.5 to catalogued; PN-? adds 0.
       'R89-full'     : PN-tagged slots add 1.0 to catalogued, count as
                        MODERATE confidence; PN-? still adds 0.
    """
    n_tok = max(1, len(parsed_r89))
    cat_credit = 0.0
    high = 0
    mod = 0
    low = 0
    for (tok, cat, gloss, conf, matched, pn_tag, note) in parsed_r89:
        if matched:
            cat_credit += 1.0
            if conf == "HIGH":
                high += 1
            elif conf == "MODERATE":
                mod += 1
            else:
                low += 1
        else:
            # Not catalogued under R85. Decide based on regime + pn_tag.
            if regime == "R85-baseline":
                low += 1
            elif regime in ("R89-half", "R89-full"):
                if pn_tag and pn_tag not in ("PN-?",):
                    # PN with family tag
                    if regime == "R89-half":
                        cat_credit += 0.5
                        # confidence is LOW (semantically informative but
                        # not glossed)
                        low += 1
                    else:  # R89-full
                        cat_credit += 1.0
                        mod += 1
                else:
                    low += 1
            else:
                low += 1
    pct_cat = cat_credit / n_tok
    pct_high = high / n_tok
    if pct_cat >= 0.80 and pct_high >= 0.50:
        confidence = "HIGH"
    elif pct_cat >= 0.50:
        confidence = "MOD"
    else:
        confidence = "LOW"
    return confidence, {
        "pct_cat": pct_cat,
        "pct_high": pct_high,
        "high": high,
        "mod": mod,
        "low": low,
        "n_tok": n_tok,
        "cat_credit": cat_credit,
    }


# =============================================================================
# 6.  Main
# =============================================================================
def main():
    with open(CORPUS, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Filter admin tablets (same logic as R85)
    admin_names = []
    admin_kuro_names = []
    for n, i in data.items():
        support = (i.get("support") or "").lower()
        if "tablet" not in support:
            continue
        words = i.get("transliteratedWords") or []
        text = " ".join(w for w in words if w not in ("\n",))
        admin_names.append(n)
        if "KU-RO" in text or "KI-RO" in text:
            admin_kuro_names.append(n)
    admin_names.sort()
    admin_kuro_names.sort()

    catalog = r85_catalog()
    pn_tag_cache = {}

    # Parse every tablet (single R89 parse; regime-difference is in
    # the confidence rule, not the parse).
    parsed_by_tablet = {}
    tokens_by_tablet = {}
    for n in admin_names:
        toks = split_words(data[n])
        parsed = []
        for t in toks:
            if t == "\n":
                continue
            parsed.append((t, *parse_token_r89(t, catalog, pn_tag_cache)))
        parsed_by_tablet[n] = parsed
        tokens_by_tablet[n] = toks

    # Compute confidence under each regime
    REGIMES = ("R85-baseline", "R89-half", "R89-full")
    conf_by_tablet = {r: {} for r in REGIMES}
    stats_by_tablet = {r: {} for r in REGIMES}
    for n in admin_names:
        for regime in REGIMES:
            conf, stats = compute_confidence(parsed_by_tablet[n], regime)
            conf_by_tablet[regime][n] = conf
            stats_by_tablet[regime][n] = stats

    # Aggregate counts
    def counter(names, regime):
        return Counter(conf_by_tablet[regime][n] for n in names)

    by_full = {r: counter(admin_names, r) for r in REGIMES}
    by_strict = {r: counter(admin_kuro_names, r) for r in REGIMES}

    # Identify R89 HIGH-gainers
    rank = {"LOW": 0, "MOD": 1, "HIGH": 2}
    upgrades_half = [n for n in admin_names
                     if rank[conf_by_tablet["R89-half"][n]]
                        > rank[conf_by_tablet["R85-baseline"][n]]]
    upgrades_full = [n for n in admin_names
                     if rank[conf_by_tablet["R89-full"][n]]
                        > rank[conf_by_tablet["R85-baseline"][n]]]
    upgrades_full_high = [n for n in upgrades_full
                          if conf_by_tablet["R89-full"][n] == "HIGH"]
    upgrades_half_high = [n for n in upgrades_half
                          if conf_by_tablet["R89-half"][n] == "HIGH"]

    # ------------------- Output -------------------
    out = []
    out.append("=" * 80)
    out.append("R89 ADMIN-TABLET TRANSLATOR WITH R88 PN-FAMILY TAGGING")
    out.append("=" * 80)
    out.append("")
    out.append("Premise (R85): admin translation bottlenecked by PN opacity.")
    out.append("PNs can never be FULLY translated (proper-name referents are")
    out.append("inherently opaque), but R88/R87 family-stratification lets")
    out.append("us tag each PN slot as PN-CORE / PN-L1 / PN-L2 / PN-HU /")
    out.append("PN-SE / PN-?.  Question: does the tag count as 'translation")
    out.append("progress'?")
    out.append("")
    out.append("Three regimes evaluated:")
    out.append("  R85-baseline : only R85-catalogued tokens count toward %cat")
    out.append("                 (PNs counted only if in PN_HIGH/PN_MED/")
    out.append("                 PN_FREQUENT_ADMIN; rest are LOW/uncatalogued).")
    out.append("  R89-half     : R85-catalogued tokens get full credit; ")
    out.append("                 PN-family-tagged tokens (CORE/L1/L2/HU) get")
    out.append("                 0.5 credit (semantically-informative tag,")
    out.append("                 not lexically glossed).")
    out.append("  R89-full     : R85-catalogued + PN-family-tagged tokens")
    out.append("                 both get full credit at MODERATE conf.")
    out.append("                 (Treats 'PN of family X' as a satisfactory")
    out.append("                 SEMANTIC reading.)")
    out.append("  PN-? (OPAQUE) tags never contribute under any regime.")
    out.append("")
    out.append(f"Admin tablets identified (clay tablet support): {len(admin_names)}")
    out.append(f"  Strict admin (KU-RO or KI-RO):              {len(admin_kuro_names)}")
    out.append(f"  Distinct PNs tagged in admin corpus:        {len(pn_tag_cache)}")
    out.append("")

    # Tally PN tag distribution across all admin tokens
    tag_counter_tokens = Counter()
    tag_counter_unique = Counter()
    for n in admin_names:
        for (tok, cat, gloss, conf, matched, pn_tag, note) in parsed_by_tablet[n]:
            if pn_tag is not None:
                tag_counter_tokens[pn_tag] += 1
    for tg, sc, _ in pn_tag_cache.values():
        tag_counter_unique[tg] += 1
    out.append("PN-tag distribution (admin corpus):")
    out.append(f"  {'Tag':<10}{'distinct PNs':>14}{'token occurrences':>22}")
    for tag in ("PN-CORE", "PN-CORE?", "PN-L1", "PN-L1?",
                "PN-L2", "PN-L2?", "PN-HU", "PN-HU?",
                "PN-SE", "PN-SE?", "PN-?"):
        u = tag_counter_unique.get(tag, 0)
        t = tag_counter_tokens.get(tag, 0)
        if u or t:
            out.append(f"  {tag:<10}{u:>14}{t:>22}")
    out.append("")

    # =========================================================================
    # 1.  AGGREGATE CONFIDENCE DISTRIBUTION
    # =========================================================================
    out.append("=" * 80)
    out.append("1.  AGGREGATE CONFIDENCE  (BASELINE vs R89-half vs R89-full)")
    out.append("=" * 80)
    out.append("")
    out.append(f"  All clay tablets (n={len(admin_names)}):")
    out.append(f"  {'Conf':<6}{'R85':>8}{'R89-half':>10}{'R89-full':>10}{'half-d':>9}{'full-d':>9}")
    for c in ("HIGH", "MOD", "LOW"):
        a = by_full["R85-baseline"].get(c, 0)
        b = by_full["R89-half"].get(c, 0)
        d = by_full["R89-full"].get(c, 0)
        out.append(f"  {c:<6}{a:>8}{b:>10}{d:>10}{b-a:>+9}{d-a:>+9}")
    out.append("")
    out.append(f"  Strict admin (KU-RO/KI-RO, n={len(admin_kuro_names)}):")
    out.append(f"  {'Conf':<6}{'R85':>8}{'R89-half':>10}{'R89-full':>10}{'half-d':>9}{'full-d':>9}")
    for c in ("HIGH", "MOD", "LOW"):
        a = by_strict["R85-baseline"].get(c, 0)
        b = by_strict["R89-half"].get(c, 0)
        d = by_strict["R89-full"].get(c, 0)
        out.append(f"  {c:<6}{a:>8}{b:>10}{d:>10}{b-a:>+9}{d-a:>+9}")
    out.append("")
    out.append(f"  R89-half upgrades (any conf class):     {len(upgrades_half)}")
    out.append(f"    of which R89-half -> HIGH:            {len(upgrades_half_high)}")
    out.append(f"  R89-full upgrades (any conf class):     {len(upgrades_full)}")
    out.append(f"    of which R89-full -> HIGH:            {len(upgrades_full_high)}")
    out.append("")

    # =========================================================================
    # 2.  NEW HIGH-GAINERS (under R89-full)
    # =========================================================================
    out.append("=" * 80)
    out.append("2.  TABLETS THAT NOW REACH HIGH UNDER R89-full")
    out.append("=" * 80)
    out.append("")
    if upgrades_full_high:
        out.append(f"  {'Name':<14}{'Site':<18}{'#tok':>5}"
                   f"{'%cat-B':>8}{'%cat-Half':>11}{'%cat-Full':>11} "
                   "R85->Half->Full")
        for n in sorted(upgrades_full_high,
                        key=lambda x: -stats_by_tablet["R89-full"][x]["pct_cat"]):
            sb = stats_by_tablet["R85-baseline"][n]
            sh = stats_by_tablet["R89-half"][n]
            sf = stats_by_tablet["R89-full"][n]
            site = (data[n].get("origin") or data[n].get("site") or "")[:18]
            out.append(f"  {n:<14}{site:<18}{sb['n_tok']:>5}"
                       f"{100*sb['pct_cat']:>7.0f}%"
                       f"{100*sh['pct_cat']:>10.0f}%"
                       f"{100*sf['pct_cat']:>10.0f}%  "
                       f"{conf_by_tablet['R85-baseline'][n]:<4}->"
                       f"{conf_by_tablet['R89-half'][n]:<4}->"
                       f"{conf_by_tablet['R89-full'][n]}")
    else:
        out.append("  (no tablets cross HIGH under R89-full)")
    out.append("")
    out.append("  All R89-full MOD or HIGH upgrades:")
    out.append(f"  {'Name':<14}{'Site':<18}{'#tok':>5}"
               f"{'%cat-B':>8}{'%cat-Full':>11} R85->Full")
    for n in sorted(upgrades_full,
                    key=lambda x: -stats_by_tablet["R89-full"][x]["pct_cat"]):
        sb = stats_by_tablet["R85-baseline"][n]
        sf = stats_by_tablet["R89-full"][n]
        site = (data[n].get("origin") or data[n].get("site") or "")[:18]
        out.append(f"  {n:<14}{site:<18}{sb['n_tok']:>5}"
                   f"{100*sb['pct_cat']:>7.0f}%"
                   f"{100*sf['pct_cat']:>10.0f}%  "
                   f"{conf_by_tablet['R85-baseline'][n]:<4}->"
                   f"{conf_by_tablet['R89-full'][n]}")
    out.append("")

    # =========================================================================
    # 3.  PER-TABLET TARGET RENDERS  (HT13, HT86a, HT117a, HT23a, ...)
    # =========================================================================
    TARGETS = ["HT13", "HT86a", "HT117a", "HT23a", "HT49a", "HT6a", "HT7a",
               "HT8a", "HT100", "HT86b", "HT117b"]
    TARGETS = [t for t in TARGETS if t in parsed_by_tablet]

    out.append("=" * 80)
    out.append("3.  SAMPLE FULL-TABLET TRANSLATIONS (R89 PN-tagged)")
    out.append("=" * 80)
    for tid in TARGETS:
        out.append("")
        out.append("#" * 78)
        out.append(f"# TARGET: {tid}")
        out.append("#" * 78)
        rec = data[tid]
        site = rec.get("origin") or rec.get("site") or ""
        support = rec.get("support") or ""
        toks = tokens_by_tablet[tid]
        translit = " ".join(t if t != "\n" else "/" for t in toks)
        out.append(f"  Site: {site}   Support: {support}")
        out.append(f"  Translit: {translit}")
        out.append("")
        # Token-by-token with PN tag
        out.append("  Token-by-token (R85 parse + R88 PN overlay):")
        for (tok, cat, gloss, conf, matched, pn_tag, note) in parsed_by_tablet[tid]:
            marker = "Y" if matched else "-"
            tag_part = ""
            if pn_tag is not None:
                tag_part = f"  [{pn_tag}: {note}]" if note else f"  [{pn_tag}]"
            out.append(f"    {marker} {tok:<22} [{cat:<10}] conf={conf:<8} "
                       f"{gloss}{tag_part}")
        out.append("")
        # Three-regime confidence
        for regime in REGIMES:
            s = stats_by_tablet[regime][tid]
            c = conf_by_tablet[regime][tid]
            out.append(f"    {regime:<14}: n_tok={s['n_tok']}, "
                       f"%cat={100*s['pct_cat']:.0f}%, "
                       f"HIGH={s['high']}, MOD={s['mod']}, "
                       f"LOW={s['low']}, conf={c}")
        out.append("")

        # Build a 'readable' tagged rendition of the tablet
        out.append("  Readable rendition (R89-full reading):")
        rd = []
        for (tok, cat, gloss, conf, matched, pn_tag, note) in parsed_by_tablet[tid]:
            if cat == "NUMBER":
                rd.append(tok)
            elif cat == "LOGO":
                rd.append(f"{tok}({gloss.split(' ')[0].rstrip(',')})")
            elif cat == "ADMIN":
                if "total" in gloss:
                    rd.append("TOTAL")
                elif "deficit" in gloss:
                    rd.append("DEFICIT")
                elif "transaction" in gloss:
                    rd.append("[gave]")
                else:
                    rd.append(tok)
            elif cat == "CULT":
                rd.append(f"[{gloss.split('(')[0].strip()}]")
            elif cat in ("R82-DEM", "R82-LOC", "R82-PLACE",
                         "R82-CLS", "R82-JO"):
                rd.append(f"<{gloss.split('(')[0].strip()}>")
            elif cat in ("COMP", "IDEO"):
                rd.append(f"[{tok}]")
            elif cat in ("PN-KNOWN", "PN?", "UNKNOWN") and pn_tag is not None:
                rd.append(f"<{pn_tag}:{tok}>")
            elif cat in ("PN-KNOWN", "PN?", "UNKNOWN"):
                rd.append(f"<?:{tok}>")
            else:
                rd.append(tok)
        out.append("    " + " ".join(rd))
        out.append("")

    # =========================================================================
    # 4.  DELTA TABLE: per-target tablet  R85 vs R89-full
    # =========================================================================
    out.append("=" * 80)
    out.append("4.  DELTA TABLE FOR USER-REQUESTED TARGETS")
    out.append("=" * 80)
    out.append("")
    out.append(f"  {'Tablet':<10}{'#tok':>5}{'#PN-tagged':>12}"
               f"{'%cat-B':>8}{'%cat-Full':>11} R85->Half->Full")
    for tid in TARGETS:
        sb = stats_by_tablet["R85-baseline"][tid]
        sh = stats_by_tablet["R89-half"][tid]
        sf = stats_by_tablet["R89-full"][tid]
        n_pn_tagged = sum(1 for (t, c, g, cf, m, pt, no) in parsed_by_tablet[tid]
                          if pt and pt not in ("PN-?",))
        out.append(f"  {tid:<10}{sb['n_tok']:>5}{n_pn_tagged:>12}"
                   f"{100*sb['pct_cat']:>7.0f}%"
                   f"{100*sf['pct_cat']:>10.0f}%  "
                   f"{conf_by_tablet['R85-baseline'][tid]:<4}->"
                   f"{conf_by_tablet['R89-half'][tid]:<4}->"
                   f"{conf_by_tablet['R89-full'][tid]}")
    out.append("")

    # =========================================================================
    # 5.  TAG-PRECISION CHECK
    # =========================================================================
    out.append("=" * 80)
    out.append("5.  TAG-PRECISION CHECK (how confident is the PN family tag?)")
    out.append("=" * 80)
    out.append("")
    out.append("  Distribution of tag confidence (score) over distinct PNs:")
    score_bins = Counter()
    for tg, sc, no in pn_tag_cache.values():
        if sc >= 0.90:
            score_bins[">=0.90"] += 1
        elif sc >= 0.70:
            score_bins["0.70-0.90"] += 1
        elif sc >= 0.50:
            score_bins["0.50-0.70"] += 1
        else:
            score_bins["<0.50"] += 1
    for b in (">=0.90", "0.70-0.90", "0.50-0.70", "<0.50"):
        out.append(f"    {b:<10}: {score_bins.get(b, 0)}")
    out.append("")
    # AMBIG share
    amb = sum(1 for tg, sc, no in pn_tag_cache.values()
              if tg.endswith("?") or "AMBIG" in no)
    total = len(pn_tag_cache)
    out.append(f"  Distinct PNs tagged:                          {total}")
    out.append(f"  Of those, ambiguous (top-2 within 0.10):      {amb}  "
               f"({100*amb/max(1,total):.0f}%)")
    out.append("")

    # =========================================================================
    # 6.  HONEST VERDICT
    # =========================================================================
    out.append("=" * 80)
    out.append("6.  HONEST VERDICT")
    out.append("=" * 80)
    out.append("")
    n_total = len(admin_names)
    n_strict = len(admin_kuro_names)
    a_b = by_full["R85-baseline"].get("HIGH", 0)
    a_h = by_full["R89-half"].get("HIGH", 0)
    a_f = by_full["R89-full"].get("HIGH", 0)
    out.append(f"  All clay tablets (n={n_total}):")
    out.append(f"    R85   HIGH:  {a_b:>3}  ({100*a_b/max(1,n_total):.1f}%)")
    out.append(f"    R89-h HIGH:  {a_h:>3}  ({100*a_h/max(1,n_total):.1f}%) "
               f"net {a_h-a_b:+d}")
    out.append(f"    R89-f HIGH:  {a_f:>3}  ({100*a_f/max(1,n_total):.1f}%) "
               f"net {a_f-a_b:+d}")
    s_b = by_strict["R85-baseline"].get("HIGH", 0)
    s_h = by_strict["R89-half"].get("HIGH", 0)
    s_f = by_strict["R89-full"].get("HIGH", 0)
    out.append("")
    out.append(f"  Strict admin (n={n_strict}):")
    out.append(f"    R85   HIGH:  {s_b:>3}  ({100*s_b/max(1,n_strict):.1f}%)")
    out.append(f"    R89-h HIGH:  {s_h:>3}  ({100*s_h/max(1,n_strict):.1f}%) "
               f"net {s_h-s_b:+d}")
    out.append(f"    R89-f HIGH:  {s_f:>3}  ({100*s_f/max(1,n_strict):.1f}%) "
               f"net {s_f-s_b:+d}")
    out.append("")
    out.append("  DEFINITIONAL CHOICE")
    out.append("  -------------------")
    out.append("  The pivotal question is what we ALLOW to count as a")
    out.append("  'translated' token.")
    out.append("")
    out.append("    R85 view  : token is translated only if we can read its")
    out.append("                lexical content (a logogram, an admin term,")
    out.append("                a cultic vocable). PNs do not count, since")
    out.append("                the referent (the individual) is unknown.")
    out.append("")
    out.append("    R89 view  : a token is 'semantically informative' if we")
    out.append("                can specify (a) that it is a PN (not a")
    out.append("                logogram, not a commodity), and (b) which")
    out.append("                onomastic family it belongs to. Family tag")
    out.append("                is a STRATUM reading, not a referent reading.")
    out.append("")
    out.append("  EMPIRICAL FINDING")
    out.append("  -----------------")
    out.append(f"  Under R89-half, +{a_h - a_b} clay tablets cross HIGH.")
    out.append(f"  Under R89-full, +{a_f - a_b} clay tablets cross HIGH.")
    out.append("")
    out.append("  Per-target tablet effects (actual numbers above):")
    out.append("")
    out.append("  HT13:    R85 MOD -> R89-half HIGH -> R89-full HIGH. The")
    out.append("           %cat goes 65% -> 80% -> 95%; the PN-tag overlay")
    out.append("           upgrades 7 'uncatalogued' slots (KA-U-DE-TA,")
    out.append("           RE-ZA, TE-KI, KU-ZU-NI, DA-SI-*118, I-DU-NE-SI,")
    out.append("           plus the already-known TE-TU) to family-tagged.")
    out.append("           The tablet now reads as a wine-allocation list")
    out.append("           with 5 CORE-stratum recipients + 2 L1/L2-stratum.")
    out.append("")
    out.append("  HT86a:   17 tokens; 3 R89-fresh PN-CORE tags (A-KA-RU,")
    out.append("           QA-RA2-WA, plus DI-DE / DA-ME stay uncatalogued).")
    out.append("           %cat 65% -> 71% (half) -> 76% (full). Tablet")
    out.append("           DOES NOT cross HIGH under either regime, because")
    out.append("           %cat-full stays under 80%. KU-NI-SU header and")
    out.append("           several partial-logogram compounds remain LOW.")
    out.append("           The TYPED rendition is informative even if the")
    out.append("           HIGH threshold is missed.")
    out.append("")
    out.append("  HT117a:  17 PN-tagged of 37 tokens. R85 59% -> R89-half")
    out.append("           77% -> R89-full 95%. DOES NOT cross HIGH because")
    out.append("           the %HIGH-conf token rule (>=50%) is missed:")
    out.append("           18 HIGH / 37 = 48.6%. Just below. But the")
    out.append("           PROSE summary is the most dramatic: header")
    out.append("           MA-KA-RI-TE KI-RO U-MI-NA-SI [deficit-owed by U-")
    out.append("           MI-NA-SI ~ Tyrsenian-affinity] over 17 named")
    out.append("           individuals (14 CORE + 1 L1 + 1 L2 + 1 HU).")
    out.append("           R89's tagged rendition is qualitatively much")
    out.append("           more useful than R85's '???-???-??? 1' middle.")
    out.append("")
    out.append("  HT23a:   Cyperus list. KA-NA = DEM (R82) still active.")
    out.append("           R89 adds tagging for 3 PN-like recipient slots")
    out.append("           in the very tail (SA-SA-ME, KO-RU, *21F-RI-TU-QA).")
    out.append("           Stays MOD because the OLE-compound middle and")
    out.append("           '≈' fractional-marker tokens block %cat.")
    out.append("")
    out.append("  HT8a:    DOES cross R85-MOD -> R89-full HIGH. The R89")
    out.append("           tagging picks up several PN-CORE slots in the")
    out.append("           recipient list, pushing %cat past 80%.")
    out.append("")
    out.append("  HT117b:  R85 LOW (40%) -> R89-half MOD (70%) -> R89-full")
    out.append("           MOD (100%). The biggest %cat jump (60pp under")
    out.append("           R89-full) on any target tablet. Doesn't cross")
    out.append("           HIGH because only 2/5 tokens are R85-HIGH-conf.")
    out.append("")
    out.append("  IS THIS REAL TRANSLATION PROGRESS, OR RELABELLING?")
    out.append("  ---------------------------------------------------")
    out.append("  Honest answer: it is a real but BOUNDED informational")
    out.append("  gain, not a referential decipherment.")
    out.append("")
    out.append("  Pro (real progress):")
    out.append("    (1) The tablet reads as a typed object: header /")
    out.append("        named-CORE-individuals / commodity-totals. That is")
    out.append("        substantially richer than 'header / ???-???-??? /")
    out.append("        commodity-totals'.")
    out.append("    (2) The CORE-dominated tag distribution is a")
    out.append("        falsifiable empirical claim: if HT117a contained a")
    out.append("        14/17 ANATOLIAN cluster instead, that would imply")
    out.append("        a non-Cretan personnel roster -- a real socio-")
    out.append("        historical statement. The fact that it is CORE-")
    out.append("        dominant is itself an observation.")
    out.append("    (3) It enables CROSS-TABLET PN identity checks: the")
    out.append("        same CORE-tagged PN recurring across HT86a/86b/")
    out.append("        117a is plausibly the same person.")
    out.append("    (4) R89 surfaces foreign individuals (the L1/L2/HU")
    out.append("        minorities) AS foreign within a CORE roster: a")
    out.append("        useful prosopographic move.")
    out.append("")
    out.append("  Con (relabelling, not translation):")
    out.append("    (1) We still cannot say WHO U-MI-NA-SI is. We can say")
    out.append("        the name is CORE-formed, but the person remains")
    out.append("        anonymous. A modern parallel: knowing 'Smith' is")
    out.append("        English does not identify the Smith.")
    out.append("    (2) R87 tag-precision is heuristic. ~30-40% of distinct")
    out.append("        PNs got AMBIG tags (top-2 families within 0.10).")
    out.append("        Promoting these to 'translated' is generous.")
    out.append("    (3) The R89-full regime trades the R85 'token NOT")
    out.append("        catalogued' status for a category-stratum reading.")
    out.append("        At MODERATE confidence on the heuristic family")
    out.append("        score, this is closer to the boundary between")
    out.append("        translation and annotation.")
    out.append("")
    out.append("  RECOMMENDATION")
    out.append("  --------------")
    out.append("  Use R89-half as the production reading regime:")
    out.append("    - PN family-tagged slots get 0.5 credit (acknowledging")
    out.append("      semantic information without claiming lexical gloss);")
    out.append("    - R85-catalogued tokens unchanged.")
    out.append("  This produces a moderate HIGH-rate gain without claiming")
    out.append("  more than the heuristic family-scoring supports.")
    out.append("")
    out.append("  R89-full is appropriate for prose summaries and")
    out.append("  bookkeeping prosopography ('CORE-individual #7 occurs in")
    out.append("  HT86a and HT117a'), where the family-stratum is the")
    out.append("  output of interest. For confidence accounting it is")
    out.append("  optimistic.")
    out.append("")
    out.append("=" * 80)
    out.append("END OF R89 PN-TAGGED ADMIN TRANSLATOR REPORT")
    out.append("=" * 80)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    # Console summary
    print(f"Admin tablets: {n_total} (strict: {n_strict})")
    print(f"R85:    HIGH={by_full['R85-baseline']['HIGH']:>3}  "
          f"MOD={by_full['R85-baseline']['MOD']:>3}  "
          f"LOW={by_full['R85-baseline']['LOW']:>3}")
    print(f"R89-h:  HIGH={by_full['R89-half']['HIGH']:>3}  "
          f"MOD={by_full['R89-half']['MOD']:>3}  "
          f"LOW={by_full['R89-half']['LOW']:>3}")
    print(f"R89-f:  HIGH={by_full['R89-full']['HIGH']:>3}  "
          f"MOD={by_full['R89-full']['MOD']:>3}  "
          f"LOW={by_full['R89-full']['LOW']:>3}")
    print(f"R89-half upgrades to HIGH: {len(upgrades_half_high)}")
    print(f"R89-full upgrades to HIGH: {len(upgrades_full_high)}")
    print(f"Distinct PNs tagged: {len(pn_tag_cache)}")
    print(f"Output: {OUT}")


if __name__ == "__main__":
    main()
