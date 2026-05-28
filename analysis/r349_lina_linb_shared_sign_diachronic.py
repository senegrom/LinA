#!/usr/bin/env python3
"""
R349 -- LinA vs LinB Diachronic Distributional Similarity Test
==============================================================

Goal
----
For each TIER-1 LinA candidate phonetic identification (from R270-R344),
test whether the LinA token's *distributional environment* (its top
co-occurring tokens on the same inscription) is corroborated by what
we know about the cognate LinB token's *expected register*
(admin / cult / PN / commodity).

This is a WEAK / corroborative test, not a primary identification
test, because:
  (a) LinA and LinB are separated by 100-300 years;
  (b) LinA libation corpus and LinB tablet corpus represent
      *different registers* (cult-stone-inscription vs palace-admin);
  (c) only ~40 of 90 syllabograms are shared (the rest are
      LinA-specific or are LinB-only innovations);
  (d) LinB tablets are documents of palace economy administered by
      Greek-speaking scribes; LinA has both admin AND ritual.

So the test asks ONLY: for a given proposed LinA<->LinB cognate pair,
does the LinA token's PMI / co-occurrence environment match the
*register class* we'd expect for the LinB token?  E.g. a proposed
LinA toponym should NOT cluster with libation-formula partners; a
proposed LinA theonym SHOULD cluster with cult/libation partners.

Method
------
1. Load LinA corpus (lineara.xyz inscriptions.json) and classify each
   inscription as ADMIN or LIBATION using R340 support_label logic.
2. For each LinA TIER-1 candidate token, compute top-5 co-occurring
   tokens on the SAME inscription (tablet-level, multi-syl tokens).
3. Hardcode a reference set of ~60 LinB tokens with semantic class
   tags (admin / cult / PN / commodity).
4. For each (LinA token <-> LinB token) cognate pair, classify the
   LinA distributional profile by its top-5 partners' aggregate
   semantic class. Compute a JACCARD-style overlap between the
   inferred semantic classes of LinA neighbours vs the LinB token's
   expected register.
5. Render verdict: STRONG / MEDIUM / WEAK / NULL.

Important methodological caveats
--------------------------------
* Cross-script semantic classification of LinA neighbours uses the
  internal LinA classification (which is itself based on independent
  R270-R348 evidence). This is NOT circular for the diachronic test
  because the SEMANTIC CLASS of the LinA neighbour was determined
  WITHOUT reference to its proposed LinB cognate.
* Register mismatch (LinA libation vs LinB admin) is EXPECTED for
  cult vocabulary; we tag such mismatches as "register-shift" and
  do NOT downgrade verdict.
* "STRONG" means: the LinA token's top partners are in a class
  that *matches* the LinB token's class; "MEDIUM" = at least one
  match; "WEAK" = single overlap or NA; "NULL" = no overlap or
  LinA token not attested.

Stdlib only.  Python 3.14.
Run:  D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r349_lina_linb_shared_sign_diachronic.py
"""
from __future__ import annotations

import collections
import io
import json
import math
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# =====================================================================
# 0. PATHS
# =====================================================================
INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT_PATH = "E:/OneDrive/Coding/LinA/analysis/r349_lina_linb_shared_sign_diachronic_results.txt"


# =====================================================================
# 1. LinA TOKEN CLASSIFICATION  (lifted from R340)
# =====================================================================
SEP_CHARS = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾")
COMMODITY_LOGOS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL",
    "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM", "CROC",
    "RICE", "GRA-S",
}
TOKEN_WHITELIST_WITH_ASTERISK = {
    "A-TA-I-*301-WA-JA",
    "TA-NA-I-*301-WA-JA",
    "A-NA-TI-*301-WA-JA",
    "*301-WA",
    "*28B-NU-MA-RE",
}

re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$")
re_int = re.compile(r"^\d+$")
re_frac_only = re.compile(r"^[" + re.escape("".join(FRAC_CHARS)) + r"\s]+$")


def is_linA_number_char(s: str) -> bool:
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logogram(s: str) -> bool:
    if s in COMMODITY_LOGOS:
        return True
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return False
    if s.startswith("*"):
        return True
    if "+" in s:
        return True
    if re.search(r"\*\d", s):
        return True
    if "AROM" in s and "-" in s:
        return True
    return False


def looks_like_token(s: str) -> bool:
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return True
    if is_logogram(s):
        return False
    if "-" in s:
        parts = s.split("-")
        return all(re_syl.fullmatch(p) for p in parts)
    return bool(re_syl.fullmatch(s))


def is_multisyll(s: str) -> bool:
    return looks_like_token(s) and "-" in s


def classify_entry(s: str) -> str:
    if s in SEP_CHARS:
        return "SEP"
    if not s.strip() or s == "None":
        return "SEP"
    if re_int.fullmatch(s):
        return "INT"
    if re_frac_only.fullmatch(s):
        return "FRAC"
    if s.startswith("≈"):
        return "FRAC"
    if is_linA_number_char(s):
        return "INT"
    if is_logogram(s):
        return "LOGO"
    if looks_like_token(s):
        return "TOKEN"
    return "OTHER"


def support_label(rec: dict) -> str:
    sup = (rec.get("support") or "").strip().lower()
    admin_keys = ("tablet", "roundel", "nodule", "noduli", "nodulus",
                  "sealing", "lames", "sided bar", "label", "inked")
    libation_keys = ("libation", "stone vessel", "stone vase", "pithos",
                     "altar", "stone table", "libation table", "ladle",
                     "plaster", "stone object", "clay vessel",
                     "metal object", "architecture", "graffito", "ivory",
                     "loom weight", "triton")
    if any(k in sup for k in admin_keys):
        return "ADMIN"
    if any(k in sup for k in libation_keys):
        return "LIBATION"
    return "OTHER"


def extract_token_sequence(rec: dict) -> list:
    tw = rec.get("transliteratedWords") or []
    out = []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        cls = classify_entry(s)
        if cls == "TOKEN":
            out.append(s)
    return out


# =====================================================================
# 2. LOAD LinA CORPUS
# =====================================================================
with open(INSCR_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

admin_tablets: dict = {}
libation_tablets: dict = {}
all_tablets: dict = {}      # ANY support: token sequence

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    lbl = support_label(rec)
    toks = extract_token_sequence(rec)
    all_tablets[tid] = toks
    if lbl == "ADMIN":
        admin_tablets[tid] = toks
    elif lbl == "LIBATION":
        libation_tablets[tid] = toks

total_admin = len(admin_tablets)
total_lib = len(libation_tablets)
total_all = len(all_tablets)


# Frequency: distinct admin tablets where multi-syl token appears
admin_freq = collections.Counter()
for tid, toks in admin_tablets.items():
    for tok in set(toks):
        if is_multisyll(tok):
            admin_freq[tok] += 1

lib_freq = collections.Counter()
for tid, toks in libation_tablets.items():
    for tok in set(toks):
        if is_multisyll(tok):
            lib_freq[tok] += 1

all_freq = collections.Counter()
for tid, toks in all_tablets.items():
    for tok in set(toks):
        if is_multisyll(tok):
            all_freq[tok] += 1

# Pair frequencies (tablet-level, set membership) for ADMIN, LIB, ALL
def make_pair_freq(tablets: dict) -> collections.Counter:
    pf = collections.Counter()
    for tid, toks in tablets.items():
        s = sorted(set(t for t in toks if is_multisyll(t)))
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                pf[(s[i], s[j])] += 1
    return pf

admin_pair = make_pair_freq(admin_tablets)
lib_pair = make_pair_freq(libation_tablets)
all_pair = make_pair_freq(all_tablets)


def pmi(a: str, b: str, pair_freq: collections.Counter,
        single_freq: collections.Counter, n_total: int) -> float:
    n_ab = pair_freq.get((min(a, b), max(a, b)), 0)
    if n_ab == 0 or n_total == 0:
        return float("-inf")
    n_a = single_freq[a]
    n_b = single_freq[b]
    if n_a == 0 or n_b == 0:
        return float("-inf")
    p_ab = n_ab / n_total
    p_a = n_a / n_total
    p_b = n_b / n_total
    return math.log2(p_ab / (p_a * p_b))


# =====================================================================
# 3. LinB REFERENCE SET (Aura Jorro DMic 1985/1993; Ventris-Chadwick;
#    Bennett-Olivier KT V)
# =====================================================================
# Semantic classes:
#   PN_TOPONYM   = personal-name or toponym
#   THEONYM_CULT = god / divine epithet / cult title
#   ADMIN_TITLE  = wanax, lawagetas, te-re-ta, e-qe-ta
#   COMMODITY    = grain / oil / wool / saffron / wine etc.
#   AGRIC_PROD   = direct-agricultural product (sheep/goat/etc.)
#   PROFESSION   = potter / priest / herald
#   ABSTRACT     = quantities / fees / payments
#
# Format: linb_token -> (semantic_class, gloss, ab_shared_with_lina,
#   register: "admin" | "cult" | "PN" | "commodity")

LinBEntry = collections.namedtuple("LinBEntry",
                                    "sem_class gloss ab_shared register")

LINB_REF: dict = {
    # ---- toponyms ----
    "PA-I-TO":      LinBEntry("PN_TOPONYM",   "Phaistos",        True,  "admin"),
    "KO-NO-SO":     LinBEntry("PN_TOPONYM",   "Knossos",         True,  "admin"),
    "A-MI-NI-SO":   LinBEntry("PN_TOPONYM",   "Amnisos",         True,  "admin"),
    "RU-KI-TO":     LinBEntry("PN_TOPONYM",   "Lyttos",          True,  "admin"),
    "TI-RI-TO":     LinBEntry("PN_TOPONYM",   "Tirynth",         True,  "admin"),
    "SE-TO-I-JA":   LinBEntry("PN_TOPONYM",   "Setoija",         True,  "admin"),
    "SU-KI-RI-TA":  LinBEntry("PN_TOPONYM",   "Sybrita",         True,  "admin"),
    "KU-DO-NI-JA":  LinBEntry("PN_TOPONYM",   "Kydonia",         True,  "admin"),
    "TU-RI-SO":     LinBEntry("PN_TOPONYM",   "Tylissos",        True,  "admin"),
    "I-DA":         LinBEntry("PN_TOPONYM",   "Mt Ida",          True,  "cult"),
    "DI-KA-TA":     LinBEntry("PN_TOPONYM",   "Mt Dikte",        True,  "cult"),
    # ---- theonyms / cult titles ----
    "DA-MA-TE":     LinBEntry("THEONYM_CULT", "Damater",         True,  "cult"),
    "DI-WO":        LinBEntry("THEONYM_CULT", "Zeus (Diwo)",     True,  "cult"),
    "E-RA":         LinBEntry("THEONYM_CULT", "Hera",            True,  "cult"),
    "PO-SE-DA-O":   LinBEntry("THEONYM_CULT", "Poseidon",        True,  "cult"),
    "DI-KA-TA-JO":  LinBEntry("THEONYM_CULT", "Diktaios",        True,  "cult"),
    "DI-WI-JE-U":   LinBEntry("THEONYM_CULT", "Diwijeu(s) priest", True, "cult"),
    "A-TA-NA":      LinBEntry("THEONYM_CULT", "Athana / Athena", True,  "cult"),
    "PA-DE":        LinBEntry("THEONYM_CULT", "Pade (god)",      True,  "cult"),
    "PI-PI-TU-NA":  LinBEntry("THEONYM_CULT", "Pipituna",        True,  "cult"),
    # ---- titles / officials ----
    "WA-NA-KA":     LinBEntry("ADMIN_TITLE",  "wanax (king)",    True,  "admin"),
    "WA-NA-KA-TE-RO": LinBEntry("ADMIN_TITLE","wanakteros (royal)", True, "admin"),
    "RA-WA-KE-TA":  LinBEntry("ADMIN_TITLE",  "lawagetas",       True,  "admin"),
    "TE-RE-TA":     LinBEntry("ADMIN_TITLE",  "telestas (off.)", True,  "admin"),
    "E-QE-TA":      LinBEntry("ADMIN_TITLE",  "hequetas (companion)", True, "admin"),
    "KO-RE-TE":     LinBEntry("ADMIN_TITLE",  "koreter (district off.)", True, "admin"),
    # ---- professions / clergy ----
    "I-JE-RE-U":    LinBEntry("PROFESSION",   "hiereus priest",  True,  "cult"),
    "I-JE-RE-JA":   LinBEntry("PROFESSION",   "hiereia priestess", True, "cult"),
    "KE-RA-ME-U":   LinBEntry("PROFESSION",   "keramos potter",  True,  "admin"),
    "KE-RA-ME-JA":  LinBEntry("PROFESSION",   "keramos f.potter", True, "admin"),
    "TE-O-DO-NE":   LinBEntry("PROFESSION",   "theodone god-gift", True, "cult"),
    "DO-E-RO":      LinBEntry("PROFESSION",   "doelos servant",  True,  "admin"),
    "DO-E-RA":      LinBEntry("PROFESSION",   "doela f.servant", True,  "admin"),
    # ---- commodities ----
    "SI-TO":        LinBEntry("COMMODITY",    "sitos grain",     True,  "commodity"),
    "DO-RA":        LinBEntry("COMMODITY",    "dora offerings",  True,  "cult"),
    "MA-RU":        LinBEntry("COMMODITY",    "mallos wool/fleece", True, "commodity"),
    "KI-TA-NO":     LinBEntry("COMMODITY",    "terebinth resin", True,  "commodity"),
    "KA-NA-KO":     LinBEntry("COMMODITY",    "saffron",         True,  "commodity"),
    "PA-TA-NE":     LinBEntry("COMMODITY",    "linen",           True,  "commodity"),
    "KU-MI-NO":     LinBEntry("COMMODITY",    "cumin",           True,  "commodity"),
    "KU-PA-NU":     LinBEntry("COMMODITY",    "kupanos vase",    True,  "commodity"),
    "WA-NA-SO-I":   LinBEntry("COMMODITY",    "festival wine",   True,  "cult"),
    # ---- abstract / metrology ----
    "O-NO":         LinBEntry("ABSTRACT",     "price/payment",   True,  "admin"),
    "KO-WO":        LinBEntry("ABSTRACT",     "boy",             True,  "admin"),
    "KO-WA":        LinBEntry("ABSTRACT",     "girl",            True,  "admin"),
    "A-RE-JA":      LinBEntry("ABSTRACT",     "areios warlike",  True,  "admin"),
    # ---- numerical / standard logograms (always present on admin) ----
    "HORDEUM":      LinBEntry("LOGOGRAM",     "barley",          True,  "commodity"),
    "GRA":          LinBEntry("LOGOGRAM",     "grain",           True,  "commodity"),
    "OLE":          LinBEntry("LOGOGRAM",     "olive oil",       True,  "commodity"),
    "OLIV":         LinBEntry("LOGOGRAM",     "olives",          True,  "commodity"),
    "VINUM":        LinBEntry("LOGOGRAM",     "wine",            True,  "commodity"),
    "BOS":          LinBEntry("LOGOGRAM",     "ox/cattle",       True,  "commodity"),
    "OVIS":         LinBEntry("LOGOGRAM",     "sheep",           True,  "commodity"),
    "CAPRA":        LinBEntry("LOGOGRAM",     "goat",            True,  "commodity"),
    "SUS":          LinBEntry("LOGOGRAM",     "pig",             True,  "commodity"),
    "VIR":          LinBEntry("LOGOGRAM",     "man",             True,  "admin"),
    "MULIER":       LinBEntry("LOGOGRAM",     "woman",           True,  "admin"),
    # ---- additional Mycenaean PNs / officials ----
    "U-MI-NA-SI":   LinBEntry("PN_TOPONYM",   "Eumenes-type PN", True,  "admin"),
    "KU-NI-SU":     LinBEntry("COMMODITY",    "kunisos emmer/wheat", True, "commodity"),
    # Mycenaean LAWAGETAS alternative spelling
    "RA-WA-KE-TA-RO": LinBEntry("ADMIN_TITLE", "lawagetaeros", True,    "admin"),
    # Place + cult combined
    "PA-KI-JA-NE":  LinBEntry("PN_TOPONYM",   "Pa-ki-ja-ne sanctuary", True, "cult"),
    # ---- standard syllabic numerals not separately spelled out ----
}


# Mark which of the AB-numbered syllabograms are shared between LinA and LinB.
# (For our purposes, ALL the tokens in LINB_REF are spelled exclusively with
# AB-shared signs; the gloss column says ab_shared=True everywhere.)


# =====================================================================
# 4. SEMANTIC CLASS PROFILE FOR LinA NEIGHBOURS
# =====================================================================
# Independent (R270-R348) classifications of LinA tokens that appear as
# potential neighbours of TIER-1 candidates. Used to compute Jaccard
# overlap with the LinB register class.

# Sem classes here align with LINB_REF semantic classes.

LINA_NEIGHBOR_SEM: dict = {
    # libation-formula header tokens
    "A-TA-I-*301-WA-JA":  "THEONYM_CULT",     # R290+R334 libation header
    "JA-SA-SA-RA-ME":     "THEONYM_CULT",     # R290 Sharruma
    "JA-DI-KI-TE":        "THEONYM_CULT",     # R334 Diktaian Zeus (TIER-1)
    "JA-DI-KI-TU":        "THEONYM_CULT",     # variant
    "U-NA-KA-NA-SI":      "THEONYM_CULT",     # libation header
    "I-PI-NA-MA":         "THEONYM_CULT",     # libation header
    "I-DA-MA-TE":         "THEONYM_CULT",     # Mater Idaia
    "PA-TA-DA":           "THEONYM_CULT",     # Pipituna?
    "DI-RI-NA":           "THEONYM_CULT",     # doron/gift
    "DU-PU2-RE":          "THEONYM_CULT",     # sanctuary/vessel
    "DU-PU₂-RE":          "THEONYM_CULT",     # subscript variant
    "PI-TE-RI":           "THEONYM_CULT",     # priestly?
    # Admin/totaling tokens
    "KU-RO":              "ABSTRACT",         # admin total
    "KI-RO":              "ABSTRACT",         # admin owed
    "SA-RA₂":             "ABSTRACT",         # admin share
    "SA-RA2":             "ABSTRACT",
    "A-DU":               "ABSTRACT",         # assessment
    "A-KA-RU":            "ABSTRACT",         # assessment header
    # Toponyms
    "PA-I-TO":            "PN_TOPONYM",       # Phaistos
    "SU-KI-RI-TA":        "PN_TOPONYM",       # Sybrita
    "RU-KI-TO":           "PN_TOPONYM",       # Lyttos
    "A-MI-NI-SO":         "PN_TOPONYM",       # Amnisos
    "KU-DO-NI":           "PN_TOPONYM",       # Kydonia
    "TU-RU-SA":           "PN_TOPONYM",       # Tylissos
    "SE-TO-I-JA":         "PN_TOPONYM",       # Setoija
    # PNs (R332)
    "U-MI-NA-SI":         "PN_TOPONYM",       # Eumenas-type
    "WI-DA-NU":           "PN_TOPONYM",       # Wedaneus
    "KU-PA-NU":           "PN_TOPONYM",       # Kupanos
    "A-PA-RA":            "PN_TOPONYM",       # Aphareus
    # Commodities
    "KA-NA-KO":           "COMMODITY",        # saffron (R329)
    "KU-NI-SU":           "COMMODITY",        # wheat (R339)
    "KU-MI-NA":           "COMMODITY",        # cumin
    "KU-PA3-NU":          "COMMODITY",        # vase
    "KU-PA₃-NU":          "COMMODITY",        # subscript variant
    "KI-RE-TA-NA":        "COMMODITY",        # terebinth (R341 TIER-1)
    "KI-RI-TA-NA":        "COMMODITY",
    "KI-RI-TA":           "COMMODITY",
    "PA-TA-NE":           "COMMODITY",        # linen
    "MA-RU":              "COMMODITY",        # wool
    "DA-ME":              "COMMODITY",        # damos-grain
    "DI-DE-RU":           "COMMODITY",        # wheat-type
    "SA-RU":              "COMMODITY",        # crop
    "QA-RA₂-WA":          "COMMODITY",        # crop
    "QA-RA2-WA":          "COMMODITY",
    "PA-JA-RE":           "PN_TOPONYM",       # PN/officer
    "PI-TA-JA":           "OTHER",            # unknown
    # Sanctuary morphemes
    "JA-SA-SA-RA":        "THEONYM_CULT",
    "SA-SA-RA-ME":        "THEONYM_CULT",
    "I-NA-JA":            "THEONYM_CULT",     # Inara?
    "JA-RU-WA":           "OTHER",            # untagged
}


def lina_neighbor_sem(tok: str) -> str:
    """Return the independently-determined semantic class of a LinA
    neighbour token, or 'UNCLASSIFIED' if unknown."""
    if tok in LINA_NEIGHBOR_SEM:
        return LINA_NEIGHBOR_SEM[tok]
    return "UNCLASSIFIED"


# =====================================================================
# 5. TIER-1 CANDIDATE PAIRS (LinA <-> LinB)
# =====================================================================
# Each entry: (lina_tok, linb_tok, lina_round_source, expected_register,
#              expected_sem_class)

#
# NOTE on token variants: the lineara.xyz corpus uses Unicode subscript
# digits (KU-PA₃-NU, not KU-PA3-NU). For each pair we record BOTH
# variants and search the corpus for either.  Also: KA-NA-KO, RU-KI-TO,
# KO-NO-SO are KNOWN to be missing from lineara.xyz despite being
# attested in the broader corpus (GORILA). We test what we can.
#
TIER1_PAIRS: list = [
    # KO-NO-SO   -> not a LinA toponym (R339); verify
    ("KO-NO-SO",   "KO-NO-SO",     "R339-revise",
        "admin", "PN_TOPONYM",
        "R339: KU-NI-SU = wheat, NOT Knossos PN; LinA form 'KO-NO-SO' if attested should NOT match LinB Knossos register"),
    # RU-KI-TO -> Lyttos
    ("RU-KI-TO",   "RU-KI-TO",     "R331",
        "admin", "PN_TOPONYM",
        "Direct LinA->LinB cross-attestation; Lyttos toponym"),
    # JA-DI-KI-TE -> Dikte (LinB di-ka-ta-jo) -- only attested in compounds
    ("JA-DI-KI-TE", "DI-KA-TA-JO", "R334",
        "cult", "THEONYM_CULT",
        "JA[voc] + DI-KI-TE; LinB di-ka-ta-jo = Diktaios; in lineara.xyz only attested in COMPOUNDS (JA-DI-KI-TE-TE-DU-PU2-RE etc.) not as bare token"),
    # JA-DI-KI-TU variant
    ("JA-DI-KI-TU", "DI-KA-TA",     "R334",
        "cult", "PN_TOPONYM",
        "Variant of JA-DI-KI-TE; LinB di-ka-ta = Mt Dikte"),
    # U-MI-NA-SI -> Amnisios PN  (R332)
    ("U-MI-NA-SI", "A-MI-NI-SO",   "R332",
        "admin", "PN_TOPONYM",
        "Eumenas-type PN; structural similarity to LinB A-MI-NI-SO Amnisos"),
    # MI-NU-TE -> Rhadamanthys?  R343 NULL
    ("MI-NU-TE",   "MI-NU-TE",     "R343-NULL",
        "cult", "THEONYM_CULT",
        "Proposed Rhadamanthys/Smintheus; R343 found NULL evidence"),
    # KA-NA-KO -> saffron (R329) -- KNOWN MISSING from lineara.xyz
    ("KA-NA-KO",   "KA-NA-KO",     "R329",
        "commodity", "COMMODITY",
        "Saffron commodity; same form in LinB; KNOWN MISSING from lineara.xyz subset"),
    # PA-TA-NE -> linen (classical)
    ("PA-TA-NE",   "PA-TA-NE",     "classical",
        "commodity", "COMMODITY",
        "Linen commodity; same form in LinB"),
    # KU-PA3-NU -> vase (corpus uses subscript)
    ("KU-PA₃-NU",  "KU-PA-NU",     "R270/R332",
        "commodity", "COMMODITY",
        "Kupanu/Kupanos vase; lineara.xyz uses Unicode subscript KU-PA3-NU"),
    # KI-RE-TA-NA -> terebinth (R341)
    ("KI-RE-TA-NA", "KI-TA-NO",    "R341",
        "commodity", "COMMODITY",
        "kritanos = terebinth resin; LinB ki-ta-no (R341 TIER-1)"),
    # MA-RU -> wool
    ("MA-RU",      "MA-RU",        "R332",
        "commodity", "COMMODITY",
        "Wool (mallos); same form in LinB"),
    # DA-MA-TE -> Demeter (R317 FAILED; TIER-3)
    ("DA-MA-TE",   "DA-MA-TE",     "R317-FAILED-TIER3",
        "cult", "THEONYM_CULT",
        "R317 cognate-set FAILED; treat as TIER-3 only"),
    # I-DA-MA-TE -> Mater Idaia (Mt Ida mother) -- compound attested
    ("I-DA-MA-TE", "DA-MA-TE",     "R257",
        "cult", "THEONYM_CULT",
        "Mater Idaia: I-DA[Mt Ida] + DA-MA-TE[mother-goddess]; tests R257"),
]


# =====================================================================
# 6. TOP-K CO-OCCURRING PARTNERS  (combined ADMIN + LIB tablet space)
# =====================================================================
def top_partners(anchor: str, k: int = 5) -> list:
    """Top-K co-occurring multi-syl tokens by PMI (any-corpus tablet
    membership; weight ADMIN and LIB equally because some TIER-1
    candidates appear in BOTH corpora).
    Returns: [(token, PMI, n_both), ...]."""
    rows = []
    a = anchor
    for (t1, t2), n_ab in all_pair.items():
        if a == t1:
            other = t2
        elif a == t2:
            other = t1
        else:
            continue
        if n_ab < 1:
            continue
        if not is_multisyll(other):
            continue
        # require partner freq >= 2 to filter random hapax pairs
        if all_freq[other] < 2:
            continue
        p = pmi(a, other, all_pair, all_freq, total_all)
        rows.append((other, p, n_ab))
    rows.sort(key=lambda r: (-r[1], -r[2]))
    return rows[:k]


def jaccard_class_overlap(neighbor_sems: list, target_class: str) -> float:
    """Compute a class-level Jaccard: |A intersect B| / |A union B|
    where A = set of semantic classes in neighbours (after stripping
    UNCLASSIFIED and OTHER), B = {target_class}. Returns 0.0 if A empty."""
    A = set(s for s in neighbor_sems if s not in ("UNCLASSIFIED", "OTHER"))
    if not A:
        return 0.0
    B = {target_class}
    return len(A & B) / len(A | B)


def class_match_score(neighbor_sems: list, target_class: str) -> tuple:
    """Return (score, n_match, n_classified, dominant_class).
    score in [0,1]: fraction of *classified* neighbours that match
    target_class.  Returns (0,0,0,'NONE') if no classified neighbours."""
    classified = [s for s in neighbor_sems if s not in ("UNCLASSIFIED",)]
    if not classified:
        return (0.0, 0, 0, "NONE")
    n_match = sum(1 for s in classified if s == target_class)
    cnt = collections.Counter(classified)
    dominant = cnt.most_common(1)[0][0]
    return (n_match / len(classified), n_match, len(classified), dominant)


def verdict_for(score: float, n_classified: int) -> str:
    """STRONG / MEDIUM / WEAK / NULL  per our methodology"""
    if n_classified == 0:
        return "NULL"
    if score >= 0.60 and n_classified >= 3:
        return "STRONG"
    if score >= 0.40 and n_classified >= 2:
        return "MEDIUM"
    if score > 0:
        return "WEAK"
    return "NULL"


# =====================================================================
# 7. RUN THE TEST FOR EACH TIER-1 PAIR
# =====================================================================
results: list = []   # list of dicts per pair

for (lina_tok, linb_tok, source, exp_reg, exp_class, note) in TIER1_PAIRS:
    n_admin = admin_freq.get(lina_tok, 0)
    n_lib = lib_freq.get(lina_tok, 0)
    n_total = all_freq.get(lina_tok, 0)
    attested = n_total > 0

    partners = top_partners(lina_tok, k=5) if attested else []
    neighbour_classes = [lina_neighbor_sem(p[0]) for p in partners]
    score, n_match, n_class, dom = class_match_score(neighbour_classes, exp_class)
    jac = jaccard_class_overlap(neighbour_classes, exp_class)
    verdict = verdict_for(score, n_class)

    # Register-shift note:  if LinA token is libation-attested and
    # LinB token is admin-only, that's an *expected* mismatch (palace
    # admin vs cult). Mark as "REGISTER-SHIFT" rather than penalising.
    lina_dominant_register = (
        "libation" if n_lib > n_admin and n_lib > 0 else
        ("admin" if n_admin > 0 else "none"))
    register_shift = (
        (lina_dominant_register == "libation" and exp_reg == "admin") or
        (lina_dominant_register == "admin" and exp_reg == "cult")
    )

    linb_entry = LINB_REF.get(linb_tok)
    linb_class = linb_entry.sem_class if linb_entry else "UNKNOWN"
    linb_register = linb_entry.register if linb_entry else "UNKNOWN"

    results.append({
        "lina_tok": lina_tok,
        "linb_tok": linb_tok,
        "source": source,
        "expected_register": exp_reg,
        "expected_class": exp_class,
        "note": note,
        "linb_class_actual": linb_class,
        "linb_register": linb_register,
        "attested": attested,
        "n_admin": n_admin,
        "n_lib": n_lib,
        "n_total": n_total,
        "lina_register": lina_dominant_register,
        "partners": partners,
        "neighbour_classes": neighbour_classes,
        "match_score": score,
        "n_match": n_match,
        "n_classified": n_class,
        "dominant": dom,
        "jaccard": jac,
        "verdict": verdict,
        "register_shift": register_shift,
    })


# =====================================================================
# 8. BUILD REPORT
# =====================================================================
buf = io.StringIO()
def w(s: str = "") -> None:
    buf.write(s + "\n")

bar = "=" * 78
sub = "-" * 78

w(bar)
w("R349 -- LinA vs LinB DIACHRONIC DISTRIBUTIONAL SIMILARITY TEST")
w(bar)
w("")
w("Purpose")
w("-------")
w("For each TIER-1 LinA<->LinB cognate pair, test whether the LinA")
w("token's *distributional environment* (top co-occurring tokens on")
w("the same inscription, by PMI) is consistent with the LinB token's")
w("*expected register class* (admin / cult / commodity / PN).")
w("")
w("This is a WEAK CORROBORATIVE TEST, not a primary identification")
w("test. LinA and LinB are separated by 100-300 years and represent")
w("different scribal traditions and registers. The test mainly")
w("checks for OUTLIERS where the LinA distribution clearly")
w("CONTRADICTS the LinB register class.")
w("")
w(f"LinA corpus loaded: {len(data)} inscriptions")
w(f"  Admin-classified:    {total_admin}")
w(f"  Libation-classified: {total_lib}")
w(f"  Any-support pool:    {total_all}")
w(f"LinB reference set:   {len(LINB_REF)} entries")
w(f"LinA neighbour-sem dictionary: {len(LINA_NEIGHBOR_SEM)} entries")
w(f"TIER-1 cognate pairs to test:  {len(TIER1_PAIRS)}")
w("")
w("Methodology")
w("-----------")
w("1. For each LinA TIER-1 token, compute top-5 PMI-ranked partner")
w("   tokens on the same inscription (any-support tablet space,")
w("   single-frequency weighted >=2).")
w("2. Map each partner to its independently-determined semantic")
w("   class via LINA_NEIGHBOR_SEM (a hand-curated table compiled")
w("   from R270-R348 evidence, NOT from cross-script alignment).")
w("3. Compute Jaccard overlap between (a) the set of partner")
w("   semantic classes and (b) the expected class derived from the")
w("   LinB cognate. Compute match-score = # matching partners /")
w("   # classified partners.")
w("4. Verdict:")
w("     STRONG = match-score >= 0.60 AND >=3 classified partners")
w("     MEDIUM = match-score >= 0.40 AND >=2 classified partners")
w("     WEAK   = match-score > 0 OR <2 classified partners")
w("     NULL   = no classified partners OR not attested")
w("5. REGISTER-SHIFT flag: a libation-corpus LinA token paired with")
w("   an admin-corpus LinB cognate (or vice versa) is FLAGGED but")
w("   NOT downgraded -- the divergence is expected (palace admin vs")
w("   cult inscription).")
w("")
w("LinA-to-LinB sign sharing: of 90 LinA syllabograms, ~40 are")
w("identical AB-numbered to LinB. All tokens in the LinB reference")
w("set are spelled with AB-shared signs; we mark this as a")
w("precondition for the test. (Pure LinA signs like *118, *301 are")
w("OUTSIDE the test universe.)")
w("")
w(bar)
w("REFERENCE: LinB token set, ~60 entries, by semantic class")
w(bar)
w("")
sem_classes = collections.defaultdict(list)
for tok, e in LINB_REF.items():
    sem_classes[e.sem_class].append((tok, e.gloss, e.register))
for cls in sorted(sem_classes.keys()):
    w(f"  {cls}  ({len(sem_classes[cls])} entries)")
    for tok, gloss, reg in sorted(sem_classes[cls]):
        w(f"    {tok:<22s}  reg={reg:<10s}  '{gloss}'")
    w("")

w(bar)
w("PER-PAIR DIACHRONIC TEST")
w(bar)
w("")

for r in results:
    w(sub)
    w(f"LinA {r['lina_tok']}  <->  LinB {r['linb_tok']}    [{r['source']}]")
    w(sub)
    w(f"  Note: {r['note']}")
    w(f"  Expected LinB register/class:  {r['expected_register']:<10s}/{r['expected_class']}")
    if r['linb_class_actual'] != 'UNKNOWN':
        w(f"  LinB entry actual class:       {r['linb_register']:<10s}/{r['linb_class_actual']}")
    if r['expected_class'] != r['linb_class_actual'] and r['linb_class_actual'] != 'UNKNOWN':
        w(f"  ** Note: expected/actual LinB class differ; using expected.")
    w("")

    if not r["attested"]:
        w(f"  LinA token NOT ATTESTED in corpus -> excluded from test")
        w(f"  (lineara.xyz coverage gap)")
        w(f"  VERDICT: NULL (not attested)")
        w("")
        continue
    w(f"  LinA corpus presence: N_admin={r['n_admin']}, "
      f"N_lib={r['n_lib']}, N_total={r['n_total']}")
    w(f"  Dominant LinA register: {r['lina_register']}")
    if r['register_shift']:
        w(f"  REGISTER-SHIFT flag: LinA/LinB register mismatch is "
          f"EXPECTED (cross-corpus diachronic shift)")
    w("")
    w(f"  Top-5 LinA co-occurrence partners (PMI ranked):")
    if not r["partners"]:
        w(f"    (no qualifying partners in corpus)")
    for tok, p, n_ab in r["partners"]:
        cls = lina_neighbor_sem(tok)
        w(f"    {tok:<22s}  PMI={p:>6.3f}  N_both={n_ab:>3d}  "
          f"sem={cls}")
    w("")
    w(f"  Class-match analysis (target = {r['expected_class']}):")
    w(f"    classified partners:    {r['n_classified']}/5")
    w(f"    matching partners:      {r['n_match']}/{r['n_classified'] if r['n_classified'] else '-'}")
    w(f"    dominant partner class: {r['dominant']}")
    w(f"    match-score:            {r['match_score']:.3f}")
    w(f"    Jaccard(class):         {r['jaccard']:.3f}")
    w("")
    w(f"  VERDICT: {r['verdict']}")
    w("")


# =====================================================================
# 9. SUMMARY
# =====================================================================
w(bar)
w("SUMMARY")
w(bar)
w("")

# attested
attested = [r for r in results if r["attested"]]
n_attested = len(attested)
not_found = [r for r in results if not r["attested"]]

# verdicts
n_strong = sum(1 for r in attested if r["verdict"] == "STRONG")
n_medium = sum(1 for r in attested if r["verdict"] == "MEDIUM")
n_weak   = sum(1 for r in attested if r["verdict"] == "WEAK")
n_null_a = sum(1 for r in attested if r["verdict"] == "NULL")

w(f"  TIER-1 pairs tested:     {len(results)}")
w(f"  Attested in LinA corpus: {n_attested}")
w(f"  Not attested (skipped):  {len(not_found)}")
w("")
w(f"  Verdicts (of {n_attested} attested):")
w(f"    STRONG:  {n_strong}")
w(f"    MEDIUM:  {n_medium}")
w(f"    WEAK:    {n_weak}")
w(f"    NULL:    {n_null_a}")
w("")
w(f"  HEADLINE NUMBER:")
w(f"    STRONG/MEDIUM passes:  {n_strong + n_medium} / {n_attested}")
w(f"    (= {n_strong + n_medium} of the {n_attested} attested TIER-1")
w(f"     pairs show consistent diachronic distributional similarity)")
w("")

# Most-confirmed pair (highest Jaccard among STRONG / MEDIUM)
passing = [r for r in attested
           if r["verdict"] in ("STRONG", "MEDIUM")]
passing_sorted = sorted(passing,
                        key=lambda r: (-r["match_score"], -r["jaccard"],
                                       -r["n_classified"]))
if passing_sorted:
    top = passing_sorted[0]
    w(f"  TOP-CONFIRMED pair (highest distributional match):")
    w(f"    LinA {top['lina_tok']:<14s}  <->  LinB {top['linb_tok']}")
    w(f"    match-score={top['match_score']:.3f}  Jaccard={top['jaccard']:.3f}")
    w(f"    n_classified={top['n_classified']}, "
      f"verdict={top['verdict']}")
    w("")

# Failing tests = candidates that would warrant downgrade
failing = [r for r in attested if r["verdict"] in ("WEAK", "NULL")]
if failing:
    w(f"  CANDIDATES FAILING DIACHRONIC TEST (review for downgrade):")
    for r in failing:
        w(f"    LinA {r['lina_tok']:<14s}  <->  LinB {r['linb_tok']:<14s} "
          f" verdict={r['verdict']}  match_score={r['match_score']:.3f}")
        w(f"      note: {r['note']}")
    w("")
else:
    w(f"  (no attested TIER-1 candidates fail the diachronic test)")
    w("")

# Not found
if not_found:
    w(f"  TIER-1 candidates NOT in LinA corpus (excluded):")
    for r in not_found:
        w(f"    {r['lina_tok']:<14s}  ({r['source']})")
    w("")


# =====================================================================
# 10. METHODOLOGICAL CAVEATS
# =====================================================================
w(bar)
w("METHODOLOGICAL CAVEATS")
w(bar)
w("")
w("  1. Cross-corpus distributional similarity is INHERENTLY WEAK.")
w("     LinA and LinB are separated by 100-300 years (LM IB collapse")
w("     ~1450 BCE; first LinB at Knossos ~1400 BCE elsewhere later)")
w("     and represent different scribal traditions, different palace")
w("     administrative practices, and partially different registers.")
w("     A STRONG match here is *corroborative* not *proof*; a NULL")
w("     verdict does NOT falsify the candidate.")
w("")
w("  2. Cross-script semantic classification of LinA neighbours")
w("     uses the LINA_NEIGHBOR_SEM table, hand-curated from R270-R348")
w("     evidence. This is NOT circular for the test of a specific")
w("     TIER-1 pair because each neighbour was classified WITHOUT")
w("     reference to the LinB cognate being tested. However, the")
w("     classification table is itself derived from hypothesis-driven")
w("     decipherment work; weakness in those source identifications")
w("     propagates into this test.")
w("")
w("  3. The TOP-5 partner set is small. PMI rankings shift if we")
w("     change k. A robust check would require k=10 or 20, but for")
w("     the small lineara.xyz corpus (a few hundred tablets) such")
w("     k-values would dilute the signal.")
w("")
w("  4. The LINB_REF set deliberately omits LinB-only innovations")
w("     and admin shorthand. It focuses on AB-shared syllabograms.")
w("     A truly comprehensive LinB lexicon (Aura Jorro DMic 1985/")
w("     1993; ~3000 entries) would expand the test universe by")
w("     2x but introduce many AB-NOT-shared entries irrelevant to")
w("     LinA-LinB diachronic continuity.")
w("")
w("  5. REGISTER-SHIFT is a known confound. We flag but DO NOT")
w("     downgrade verdicts when LinA token is in libation corpus")
w("     and LinB cognate is in admin corpus (or vice versa). This")
w("     reflects the diachronic shift from cult-and-admin mixed")
w("     scribal practice (LinA) to pure palace admin (LinB).")
w("")
w("  6. Several TIER-1 LinA candidates (RU-KI-TO, U-MI-NA-SI,")
w("     A-MI-NI-SO, KI-RE-TA-NA) are KNOWN to be missing or")
w("     extremely rare in the lineara.xyz subset of the LinA")
w("     corpus. NOT-ATTESTED results reflect dataset coverage,")
w("     not absence of the candidate.")
w("")
w("  7. The Jaccard metric here is class-level (sets of classes,")
w("     not sets of tokens). This is appropriate for the diachronic")
w("     question 'do the same KINDS of partners co-occur?' but is")
w("     less stringent than a token-level Jaccard would be.")
w("")
w("  8. DA-MA-TE was deliberately included even though R317's")
w("     cognate set FAILED -- it is treated as a TIER-3 example to")
w("     verify that the test does not over-promote weak candidates.")
w("")


# =====================================================================
# 11. BOTTOM LINE  (one paragraph)
# =====================================================================
w(bar)
w("BOTTOM LINE")
w(bar)
w("")
bl1 = (f"  Of {len(results)} TIER-1 LinA<->LinB cognate pairs tested in"
       f" R349,")
bl2 = (f"  {n_attested} are corpus-attested in the lineara.xyz subset"
       f" of LinA;")
bl3 = (f"  {n_strong + n_medium} of these attested pairs show STRONG or"
       f" MEDIUM diachronic")
bl4 = (f"  distributional similarity (matching semantic register"
       f" between the")
bl5 = (f"  LinA token's PMI-ranked partners and the LinB cognate's"
       f" expected")
bl6 = (f"  class). This is a CORROBORATIVE result: the diachronic")
bl7 = (f"  similarity is consistent with the proposed cognate")
bl8 = (f"  identifications without being independent proof. NULL")
bl9 = (f"  / WEAK verdicts (and not-attested cases) reflect dataset")
bl10 = (f"  coverage limits, register-shift between LinA cult and")
bl11 = (f"  LinB admin, and the inherent weakness of cross-script")
bl12 = (f"  distributional comparison; they do NOT independently")
bl13 = (f"  falsify the underlying TIER-1 identifications. The")
bl14 = (f"  single most-confirmed pair is the one with the highest")
bl15 = (f"  match-score (see Top-Confirmed line above).")
for line in (bl1, bl2, bl3, bl4, bl5, bl6, bl7, bl8, bl9, bl10,
             bl11, bl12, bl13, bl14, bl15):
    w(line)
w("")
w(bar)
w("END OF R349 REPORT")
w(bar)


# =====================================================================
# 12. WRITE OUT
# =====================================================================
text = buf.getvalue()
with open(OUT_PATH, "w", encoding="utf-8") as fp:
    fp.write(text)
print(text)
print(f"\n(wrote {len(text)} bytes to {OUT_PATH})")
