#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
R482 -- PER-SITE ARCHIVE-PROFILE COMPARISON  (synchronic site-CHARACTER)
==============================================================================

GOAL
----
Treat each major Linear A find-site as a distinct administrative ARCHIVE and
quantify how the archives differ.  For every site with enough material
(Haghia Triada HT, Khania KH, Phaistos PH, Zakros ZA, Knossos KN, Petras PE,
Tylissos TY, ... ) we compute a profile across SEVEN feature families:

   VOLUME    - records, share of corpus.
   SUPPORT   - tablet / nodule / roundel / vessel / bar / label / other mix.
   GENRE     - the R476 functional document-genre distribution
               (LEDGER / NAMED_ALLOC / ARREARS / MUSTER / SEAL_WHO / SEAL_TAG /
                SEAL_WHAT / LIBATION / TOTAL_ONLY / LABEL_TAG / MIXED / opaque).
   COMMODITY - grain (GRA) / oil (OLE) / wine (VIN) / fig (FIC/NI) /
               aromatic (CYP/AROM/CROC) / livestock (BOS/OVIS/CAP/SUS/EQU) /
               textile (TELA/TEL/LANA) / personnel (VIR) shares
               (R445/R448/R457/R470/R479/R480 commodity lexicon).
   REGISTER  - ADMIN / SEAL / CULT / OTHER share (support-keyed; R458).
   SEALING   - which sealing SYSTEM the site runs: HT-nodule-WHO,
               KH-roundel-WHAT, both, or neither (R450/R464/R467).
   SCALE     - typical / total recorded quantities (numeral magnitudes).

Then we SYNTHESISE each site's archive CHARACTER and build the SITE x FEATURE
matrix.  Every "site X is Y-heavy" claim is measured with a BASELINE: the
site's share of a feature vs its share of the corpus (an enrichment ratio),
plus an effect size, NOT asserted.

DISCIPLINE (post-R410 audit -- honoured)
----------------------------------------
 * ROBUST DESCRIPTIVE layer only.  Genres are FUNCTIONAL/structural (R476);
   commodity identities + KU-RO=total + KI-RO=owed are TIER-1 readings the
   program USES.  NO phonetic decipherment, NO substrate-affiliation claim.
 * HT is ~64% of the corpus, so it dominates raw counts of EVERYTHING.  We
   therefore report ENRICHMENT (feature-share / corpus-share) so "HT-heavy"
   means HT is OVER-represented relative to its size, not merely large.
 * MINOR sites (PE=12, TY=6, Gournia=5, ...) are tiny.  N is printed on every
   row and small-N sites are explicitly HEDGED; a disciplined "too small to
   characterise" is an accepted outcome.
 * R464 NUMERAL PITFALL guarded by the same isdecimal()+star/alpha-exclusion
   safe parser used in R476 (subscripts in I-RA2 / KU-PA3-NU and ASCII digits
   in *NNN sign-ids are NOT counted as quantities).
 * SCOPE: SYNCHRONIC site-character only.  Diachrony (early vs late) is R458's
   and is NOT redone here; the cross-script LinB comparison is R481's.  We cite
   R458's early/late split as context but do not re-test it.

Corpus     : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json (dict)
Interpreter: D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, stdlib only)
Output     : analysis/r482_per_site_archive_profiles_results.txt
==============================================================================
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r482_per_site_archive_profiles_results.txt"

# ===========================================================================
# STRUCTURAL GLYPHS / SEPARATORS  (verbatim from R476)
# ===========================================================================
DAMAGE = "\U0001076b"
WORD_DIV = {"\U00010101", "\U00010100", "\U00010102"}
SEP = {"\n", "", "—", "–", "|", ":", "·", "・", "[", "]", "?", "≈"} | WORD_DIV

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}
SUP = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6",
       "⁷": "7", "⁸": "8", "⁹": "9"}
VULGAR_FRAC = set("½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞⅐⅑⅒")

# ===========================================================================
# CONTROL / CHANCERY WORDS  (established readings, no phonetics) -- from R476
# ===========================================================================
KURO = "KU-RO"
POTOKURO = "PO-TO-KU-RO"
KIRO = "KI-RO"
SARA2 = {"SA-RA2", "SA-RA₂"}
KURO_TOTAL = {KURO, POTOKURO} | SARA2
ADU = "A-DU"
CHANCERY = {KURO, POTOKURO, KIRO, ADU, "KU-RO-TU", "TO-SO"} | SARA2

# ===========================================================================
# COMMODITY / PERSONNEL / COUNT-UNIT LOGOGRAMS  (R397/R422/R454/R467 lexicon)
# ===========================================================================
COMMODITY_HEADS = (
    "GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "AROM", "TELA", "TEL", "LANA",
    "HORD", "FAR", "CROC", "HIDE", "GAL",
)
LIVESTOCK_HEADS = ("BOS", "OVIS", "CAP", "SUS", "EQU")
PERSON_LOGO = "VIR"
MUL_LOGO = "MUL"
EXACT_COMMODITY = {"NI", "KU"}
COUNT_UNIT_STARS = {"*301", "*304", "*305", "*306", "*307", "*308", "*309",
                    "*311", "*188", "*86", "*323", "*516", "*401", "*411",
                    "*164", "*22F", "*21M", "*23M", "*21F", "*22M", "*23F",
                    "*131", "*402", "*409", "*410"}

# ---- COMMODITY GROUP MAP (the R482 commodity-profile axis) ----------------
#   grain     : cereal staples (GRA + HORD + FAR cereal-products)
#   oil       : olive oil + olives (OLE / OLIV)
#   wine      : VIN
#   fig       : figs  (FIC and its coda siglum NI)
#   aromatic  : aromatics/spice/luxury (CYP cyperus, AROM, CROC saffron)
#   livestock : BOS / OVIS / CAP / SUS / EQU
#   textile   : TELA / TEL cloth + LANA wool  (woven-cloth crafts)
#   hide      : HIDE leather/skins  (KEPT SEPARATE from cloth -- probe showed
#               the only "textile" signal at Malia is HIDE+x leather-tablets,
#               NOT cloth; conflating them mislabels Malia's hide specialism)
#   personnel : VIR (people) -- MUL absent per R442 but mapped for safety
# Notes: GRA = the editors' grain logogram; NI = figs coda (R456); CYP = the
# Khania aromatic/cyperus signature (R457).  These are the program's TIER-1
# logogram identities, USED descriptively.
COMMODITY_GROUP = {}
for h in ("GRA", "HORD", "FAR", "GAL"):
    COMMODITY_GROUP[h] = "grain"
for h in ("OLE", "OLIV"):
    COMMODITY_GROUP[h] = "oil"
COMMODITY_GROUP["VIN"] = "wine"
COMMODITY_GROUP["FIC"] = "fig"
COMMODITY_GROUP["NI"] = "fig"
for h in ("CYP", "AROM", "CROC"):
    COMMODITY_GROUP[h] = "aromatic"
for h in LIVESTOCK_HEADS:
    COMMODITY_GROUP[h] = "livestock"
for h in ("TELA", "TEL", "LANA"):
    COMMODITY_GROUP[h] = "textile"   # woven cloth / wool only
COMMODITY_GROUP["HIDE"] = "hide"     # leather/skins -- its OWN group
COMMODITY_GROUP["VIR"] = "personnel"
COMMODITY_GROUP["MUL"] = "personnel"
COMMODITY_GROUP["KU"] = "fig"        # KU is a fig-related coda siglum in some
                                     # accounts; bare-sign, weak -- kept minor
COMMODITY_GROUPS = ["grain", "oil", "wine", "fig", "aromatic", "livestock",
                    "textile", "hide", "personnel"]

# ===========================================================================
# AB SYLLABARY (PN-shape filter) + curated PN/toponym sets  (from R476)
# ===========================================================================
AB_SYLL = set(
    "A E I O U DA DE DI DO DU JA JE JU JO JI KA KE KI KO KU MA ME MI MO MU "
    "NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU "
    "TA TE TI TO TU WA WE WI WO ZA ZE ZO ZU RA2 RA3 PA3 PU2 TA2 QA2 A2 AI AU "
    "RE2 DWE TWE NWA".split()
)
KNOWN_NON_PN = {
    "PA-I-TO", "PA-I-TO-NA", "KU-NI-SU", "SE-TO-I-JA", "SU-KI-RI-TA",
    "SU-KI-RI-TE-I-JA", "I-DA", "I-DA-MA-TE", "DA-MA-TE",
}

# ===========================================================================
# LIBATION / CULT FORMULA TOKENS  (R342/R351/R462)  -- from R476
# ===========================================================================
LIBATION_TOKENS = {
    "A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "JA-SA-SA-RA",
    "A-SA-SA-RA", "U-NA-KA-NA-SI", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "TA-NA-RA-TE-U-TI-NU",
    "SI-RU-TE", "A-JE-SA", "I-NA-JA-PA-QA", "TA-NA-I-*301-U-TI-NU",
    "*301-WA-JA", "*301-WA", "A-TA-I-*301", "TU-RU-SA", "DU-RA-RE",
    "I-NA-TA-I-ZU-DI-SI-KA", "NU-RO",
}
LIBATION_SUBSTRINGS = ("A-TA-I-*301", "SA-SA-RA", "U-NA-KA-NA-SI",
                       "I-PI-NA-MA", "TA-NA-RA-TE-U-TI-NU")

# ===========================================================================
# SUPPORT CLASSES  (R476).  NB: support strings are Title-Case; compare lower.
# ===========================================================================
ACCOUNT_SUPPORTS = {"tablet", "lames (short thin tablet)", "3-sided bar",
                    "4-sided bar"}
SEALING_SUPPORTS = {"nodule", "roundel", "sealing"}
CULT_SUPPORTS = {"stone vessel", "clay vessel", "metal object", "stone object",
                 "ivory object", "triton", "loom weight", "inked inscription",
                 "architecture", "graffito"}
LABEL_SUPPORTS = {"label"}

# coarse SUPPORT-MIX buckets for the profile table
SUPPORT_BUCKET = {}
for s in ("tablet", "lames (short thin tablet)"):
    SUPPORT_BUCKET[s] = "tablet/lames"
for s in ("3-sided bar", "4-sided bar"):
    SUPPORT_BUCKET[s] = "bar"
SUPPORT_BUCKET["nodule"] = "nodule"
SUPPORT_BUCKET["roundel"] = "roundel"
SUPPORT_BUCKET["sealing"] = "sealing"
for s in ("stone vessel", "clay vessel", "metal object", "stone object",
          "ivory object", "triton", "loom weight", "inked inscription",
          "architecture", "graffito"):
    SUPPORT_BUCKET[s] = "vessel/object"
SUPPORT_BUCKET["label"] = "label"
SUPPORT_BUCKET_ORDER = ["tablet/lames", "bar", "nodule", "roundel", "sealing",
                        "vessel/object", "label", "other"]


# ===========================================================================
# TOKEN HELPERS  (verbatim logic from R476 -- the proven safe parsers)
# ===========================================================================
def normsub(t: str) -> str:
    return "".join(SUB.get(c, c) for c in t)


def is_numeral(tok: str) -> bool:
    """Genuine QUANTITY token.  Guards the R464 pitfall (subscripts / *NNN)."""
    if not isinstance(tok, str):
        return False
    t = tok.strip()
    if not t:
        return False
    if "*" in t:
        return False
    if t.isdecimal():
        return True
    if re.fullmatch(r"\.\d+", t):
        return True
    if re.fullmatch(r"\d+/\d+", t):
        return True
    if any(ch.isalpha() for ch in t):
        return False
    if "⁄" in t and all((c in SUP or c in SUB or c == "⁄") for c in t):
        return True
    if any(c in VULGAR_FRAC for c in t):
        return True
    core = t.replace(",", "")
    if core and all(0x10107 <= ord(c) <= 0x10133 for c in core):
        return True
    return False


def numeral_value(tok: str):
    """Best-effort INTEGER magnitude of a quantity token, for the SCALE axis.
    Returns an int for bare integers (the bulk of accounted quantities) and
    None for fractions / Aegean-numeral glyphs (we do not over-interpret those).
    Only used for descriptive magnitude summaries, never for the genre logic."""
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if "*" in t or any(ch.isalpha() for ch in t):
        return None
    if t.isdecimal():
        try:
            return int(t)
        except ValueError:
            return None
    return None


def commodity_base(tok: str):
    """Commodity/personnel/count-unit class a token heads, else None.  (R476)"""
    if not isinstance(tok, str):
        return None
    t = normsub(tok).strip()
    if t in EXACT_COMMODITY:
        return t
    head = re.split(r"[\-\+]", t)[0]
    if head == PERSON_LOGO or t.startswith(PERSON_LOGO):
        return PERSON_LOGO
    if head == MUL_LOGO:
        return MUL_LOGO
    if head in COMMODITY_HEADS:
        return head
    if head in LIVESTOCK_HEADS:
        return head
    if t.startswith("*"):
        star = re.split(r"[\-\+]", t)[0]
        if star in COUNT_UNIT_STARS:
            return star
        return star
    if "+" in t or "*" in t:
        for p in re.split(r"[\-\+]", t):
            if p in COMMODITY_HEADS or p in EXACT_COMMODITY:
                return p
            if p == PERSON_LOGO:
                return PERSON_LOGO
    return None


def commodity_group(tok: str):
    """Map a token to a COMMODITY GROUP (grain/oil/wine/...) or None.
    Only genuine consumable/livestock/personnel/textile heads map; bare *NNN
    count-units and unknown signs do NOT (they are not a named commodity)."""
    b = commodity_base(tok)
    if b is None:
        return None
    return COMMODITY_GROUP.get(b)   # None for *NNN / unknown sign-units


def is_real_commodity(tok: str) -> bool:
    b = commodity_base(tok)
    if b is None:
        return False
    if b.startswith("*") and b not in COUNT_UNIT_STARS:
        return False
    return True


CONSUMABLE_BASES = (set(COMMODITY_HEADS) | set(LIVESTOCK_HEADS)
                    | EXACT_COMMODITY | {PERSON_LOGO, MUL_LOGO})


def is_consumable_commodity(tok: str) -> bool:
    if not isinstance(tok, str):
        return False
    t = normsub(tok).strip()
    b = commodity_base(t)
    return b in CONSUMABLE_BASES


def is_objectclass_commodity(tok: str) -> bool:
    if not isinstance(tok, str):
        return False
    t = normsub(tok).strip()
    b = commodity_base(t)
    if b not in CONSUMABLE_BASES:
        return False
    if t in EXACT_COMMODITY:
        return False
    if re.fullmatch(r"[A-Z]{1,2}", t):
        return False
    return True


def is_sign_unit(tok: str) -> bool:
    if not isinstance(tok, str):
        return False
    t = normsub(tok).strip()
    if is_numeral(t) or t in SEP or DAMAGE in t:
        return False
    if t.startswith("*"):
        return True
    if re.fullmatch(r"[A-Z]{1,4}([₂₃₄]?|2|3)?(\+[A-Z0-9*]+)?", t) and "-" not in t:
        return True
    return False


def is_pn_like(tok: str) -> bool:
    if not isinstance(tok, str):
        return False
    t = normsub(tok).strip()
    if not t or t in CHANCERY or t in KNOWN_NON_PN:
        return False
    if t in LIBATION_TOKENS:
        return False
    if "+" in t or "*" in t:
        return False
    if commodity_base(t) is not None:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)


def is_libation_token(tok: str) -> bool:
    if not isinstance(tok, str):
        return False
    t = normsub(tok).strip()
    tn = t.replace("₂", "2").replace("₃", "3")
    if tn in LIBATION_TOKENS or t in LIBATION_TOKENS:
        return True
    for sub in LIBATION_SUBSTRINGS:
        if sub in tn:
            return True
    return False


# ===========================================================================
# REGISTER (ADMIN / SEAL / CULT / OTHER) -- support-keyed, from R458
# ===========================================================================
ADMIN_KEYS = ('tablet', 'roundel', 'lames', 'sided bar', 'label', 'inked')
SEAL_KEYS = ('nodule', 'noduli', 'nodulus', 'sealing')
CULT_KEYS = ('libation', 'stone vessel', 'stone vase', 'pithos', 'altar',
             'stone table', 'libation table', 'ladle', 'plaster',
             'stone object', 'clay vessel', 'metal object', 'architecture',
             'graffito', 'ivory', 'loom weight', 'triton')


def register_of(support: str) -> str:
    sup = (support or "").strip().lower()
    if not sup:
        return "OTHER"
    if any(k in sup for k in SEAL_KEYS):
        return "SEAL"
    if any(k in sup for k in ADMIN_KEYS):
        return "ADMIN"
    if any(k in sup for k in CULT_KEYS):
        return "CULT"
    return "OTHER"


# REGISTER -> ADMIN vs CULT collapsed axis the brief asks for.
# SEAL counts as ADMIN (sealings are administrative instruments); CULT vs ADMIN.
def admin_cult(register: str) -> str:
    if register in ("ADMIN", "SEAL"):
        return "ADMIN"
    if register == "CULT":
        return "CULT"
    return "OTHER"


# ===========================================================================
# PER-INSCRIPTION FEATURE EXTRACTION  (R476 features + R482 additions)
# ===========================================================================
def split_lines(tw):
    lines, cur = [], []
    for t in (tw or []):
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def content_tokens(rec):
    return [t for t in (rec.get("transliteratedWords") or [])
            if isinstance(t, str) and t.strip() and t not in SEP
            and DAMAGE not in t]


def features(rid, rec):
    tw = rec.get("transliteratedWords") or []
    toks = content_tokens(rec)
    norm_toks = [normsub(t) for t in toks]
    lines = split_lines(tw)

    has_damage = any(isinstance(t, str) and DAMAGE in t for t in tw)
    n_tok = len(toks)
    n_lines = len(lines)

    has_kuro = any(t == KURO for t in norm_toks)
    has_potokuro = any(t == POTOKURO for t in norm_toks)
    has_sara2 = any(t in {"SA-RA2"} for t in norm_toks)
    has_total = has_kuro or has_potokuro or has_sara2
    has_kiro = any(t == KIRO for t in norm_toks)
    has_adu = any(t == ADU for t in norm_toks)

    real_commods = [t for t in toks if is_real_commodity(t)]
    has_real_commodity = len(real_commods) > 0
    consumables = [t for t in toks if is_consumable_commodity(t)]
    has_consumable = len(consumables) > 0
    has_vir = any(commodity_base(t) == PERSON_LOGO for t in toks)
    vir_count = sum(1 for t in norm_toks if commodity_base(t) == PERSON_LOGO)

    numerals = [t for t in toks if is_numeral(t)]
    n_num = len(numerals)
    has_numeral = n_num > 0
    num_values = [v for v in (numeral_value(t) for t in toks) if v is not None]

    pn_toks = [t for t in toks if is_pn_like(t)]
    n_pn = len(pn_toks)
    distinct_pn = len(set(normsub(t) for t in pn_toks))

    lib_toks = [t for t in toks if is_libation_token(t)]
    has_libation = len(lib_toks) > 0

    sign_units = [t for t in toks if is_sign_unit(t) and not is_real_commodity(t)]

    # commodity GROUPS present (each distinct group counted once per doc for
    # the per-site "share of documents touching commodity-group G")
    groups = [g for g in (commodity_group(t) for t in toks) if g is not None]

    sup = (rec.get("support") or "").strip()
    sup_l = sup.lower()
    if sup_l in ACCOUNT_SUPPORTS:
        sclass = "ACCOUNT"
    elif sup_l in SEALING_SUPPORTS:
        sclass = "SEALING"
    elif sup_l in CULT_SUPPORTS:
        sclass = "CULT"
    elif sup_l in LABEL_SUPPORTS:
        sclass = "LABEL"
    else:
        sclass = "OTHER"

    register = register_of(sup)

    return {
        "rid": rid, "site": (rec.get("site") or "").strip() or "(none)",
        "support": sup or "(none)", "support_l": sup_l,
        "support_bucket": SUPPORT_BUCKET.get(sup_l, "other"),
        "sclass": sclass, "register": register, "ac": admin_cult(register),
        "n_tok": n_tok, "n_lines": n_lines, "single": n_tok == 1,
        "empty": n_tok == 0, "has_damage": has_damage,
        "has_kuro": has_kuro, "has_potokuro": has_potokuro,
        "has_sara2": has_sara2, "has_total": has_total,
        "has_kiro": has_kiro, "has_adu": has_adu,
        "has_real_commodity": has_real_commodity,
        "has_consumable": has_consumable, "has_vir": has_vir,
        "vir_count": vir_count, "n_num": n_num, "has_numeral": has_numeral,
        "num_values": num_values,
        "n_pn": n_pn, "distinct_pn": distinct_pn,
        "has_libation": has_libation, "n_sign_units": len(sign_units),
        "toks": toks, "norm_toks": norm_toks, "sign_units": sign_units,
        "groups": groups, "lib_toks": lib_toks, "pn_toks": pn_toks,
    }


# ===========================================================================
# NAMED-ALLOCATION detector + CLASSIFIER  (verbatim from R476)
# ===========================================================================
def named_allocation(f) -> bool:
    if f["sclass"] != "ACCOUNT":
        return False
    if f["distinct_pn"] < 2:
        return False
    if not (f["has_real_commodity"] or f["has_vir"]):
        return False
    if not f["has_numeral"]:
        return False
    return f["n_num"] >= f["distinct_pn"]


def classify(f):
    sig = []
    if f["empty"]:
        return ("UNCLASSIFIABLE", [], "no legible content tokens")
    sc = f["sclass"]

    if f["has_libation"]:
        sig.append(("LIBATION", "libation-formula token present"))
    elif sc == "CULT":
        sig.append(("LIBATION", "cult support (Z-series vessel/object)"))

    if sc == "SEALING":
        supl = f["support"].lower()
        if f["single"] or f["n_tok"] >= 1:
            name_tag = any(is_pn_like(t) for t in f["toks"])
            consum_tag = any(is_objectclass_commodity(t) for t in f["toks"])
            if name_tag and not consum_tag:
                sig.append(("SEAL_WHO", "sealing tag is a personal name"))
            elif consum_tag and not name_tag:
                sig.append(("SEAL_WHAT",
                            "sealing bears an object-class commodity logogram"))
            else:
                if supl == "nodule":
                    sig.append(("SEAL_TAG",
                                "HT-nodule single-sign/*NNN identity-category tag (WHO system, R464)"))
                elif supl == "roundel":
                    sig.append(("SEAL_WHAT",
                                "roundel object-class sign (WHAT system, R467)"))
                else:
                    sig.append(("SEAL_OTHER",
                                "sealing tag uninterpreted (support not WHO/WHAT-typed)"))

    if sc == "ACCOUNT" or (sc in ("OTHER", "LABEL") and f["has_total"]):
        if f["has_kiro"]:
            sig.append(("ARREARS", "carries KI-RO (deficit/owed)"))
        if named_allocation(f):
            sig.append(("NAMED_ALLOC", ">=2 named recipients w/ quantified entries"))
        if f["has_vir"] and not named_allocation(f):
            sig.append(("MUSTER", "VIR personnel headcount, anonymous/non-roster"))
        ledger_like = (
            f["has_numeral"]
            and (f["n_tok"] >= 3 or f["n_lines"] >= 2)
            and (f["has_real_commodity"] or f["n_pn"] >= 1 or f["n_sign_units"] >= 1)
        )
        if ledger_like:
            sig.append(("LEDGER", "quantified multi-entry account (head+numeral)"))
        if f["has_total"] and not f["has_real_commodity"] and not f["has_numeral"]:
            sig.append(("TOTAL_ONLY", "total-marker with no entries"))
        elif (f["has_total"] and f["n_tok"] <= 3
              and not any(g in ("LEDGER", "NAMED_ALLOC", "ARREARS")
                          for g, _ in sig)):
            sig.append(("TOTAL_ONLY", "short total/summary document"))

    if sc == "LABEL" and not sig:
        sig.append(("LABEL_TAG", "label support, no admin/cult signature"))
    if sc in ("OTHER",) and not sig and f["n_tok"] <= 2 and not f["has_numeral"]:
        sig.append(("LABEL_TAG", "short opaque tag on minor support"))

    if not sig:
        reason = "no strong genre signature"
        if f["has_damage"]:
            reason = "fragmentary/damaged, no clean signature"
        return ("UNCLASSIFIABLE", [], reason)

    genres_hit = []
    seen = set()
    for g, _ in sig:
        if g not in seen:
            seen.add(g)
            genres_hit.append(g)

    PRECEDENCE = ["ARREARS", "NAMED_ALLOC", "MUSTER", "LEDGER",
                  "SEAL_WHO", "SEAL_WHAT", "SEAL_TAG", "SEAL_OTHER",
                  "LIBATION", "TOTAL_ONLY", "LABEL_TAG"]
    admin = {"LEDGER", "NAMED_ALLOC", "MUSTER", "ARREARS", "TOTAL_ONLY"}
    nonadmin = {"SEAL_WHO", "SEAL_WHAT", "SEAL_TAG", "SEAL_OTHER", "LIBATION",
                "LABEL_TAG"}

    mixed_components = []
    has_arrears = "ARREARS" in genres_hit
    has_alloc_or_ledger = any(g in ("NAMED_ALLOC", "LEDGER") for g in genres_hit)
    if has_arrears and has_alloc_or_ledger:
        mixed_components = ["ARREARS",
                            "NAMED_ALLOC" if "NAMED_ALLOC" in genres_hit
                            else "LEDGER"]
    if (genres_hit and any(g in admin for g in genres_hit)
            and any(g in nonadmin for g in genres_hit)):
        a = next(g for g in PRECEDENCE if g in genres_hit and g in admin)
        b = next(g for g in PRECEDENCE if g in genres_hit and g in nonadmin)
        mixed_components = [a, b]

    primary = next(g for g in PRECEDENCE if g in genres_hit)
    reason = next(r for g, r in sig if g == primary)
    if mixed_components:
        return ("MIXED", mixed_components, reason)
    return (primary, [], reason)


# ===========================================================================
# STATS  (effect sizes for the baseline / enrichment claims)
# ===========================================================================
def _norm_cdf(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def two_prop_z(k1, n1, k2, n2):
    """Two-proportion z-test (site-feature share vs rest-of-corpus share)."""
    if n1 == 0 or n2 == 0:
        return 0.0, 0.0, 1.0
    p1, p2 = k1 / n1, k2 / n2
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return p1 - p2, 0.0, 1.0
    z = (p1 - p2) / se
    return p1 - p2, z, 2 * (1 - _norm_cdf(abs(z)))


def cohen_h(p1, p2):
    def phi(p):
        p = min(max(p, 0.0), 1.0)
        return 2 * math.asin(math.sqrt(p))
    return phi(p1) - phi(p2)


def fmt_p(p):
    if p < 1e-12:
        return "<1e-12"
    if p < 1e-3:
        return "%.1e" % p
    return "%.3f" % p


def enrich(site_hits, site_n, rest_hits, rest_n):
    """Enrichment ratio = site-feature-rate / rest-of-corpus-feature-rate.
    >1 => over-represented at this site vs everywhere else.  Also returns the
    two-prop diff, z, p and Cohen-h so the claim is measured, not asserted."""
    if site_n == 0:
        return (0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    p_site = site_hits / site_n
    p_rest = rest_hits / rest_n if rest_n else 0.0
    ratio = (p_site / p_rest) if p_rest > 0 else float("inf")
    diff, z, p = two_prop_z(site_hits, site_n, rest_hits, rest_n)
    h = cohen_h(p_site, p_rest)
    return (p_site, p_rest, ratio, diff, p, h)


# ===========================================================================
# REPORT
# ===========================================================================
GENRE_ORDER = ["LEDGER", "NAMED_ALLOC", "ARREARS", "MUSTER", "SEAL_WHO",
               "SEAL_TAG", "SEAL_WHAT", "SEAL_OTHER", "LIBATION", "TOTAL_ONLY",
               "LABEL_TAG", "MIXED", "UNCLASSIFIABLE"]


def main():
    with open(CORPUS, encoding="utf-8") as fh:
        raw = json.load(fh)

    feats = {}
    genre = {}
    for rid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        f = features(rid, rec)
        g, mix, reason = classify(f)
        feats[rid] = f
        genre[rid] = g

    N = len(feats)
    ids = list(feats)

    # ---- site groupings --------------------------------------------------
    site_ids = defaultdict(list)
    for rid in ids:
        site_ids[feats[rid]["site"]].append(rid)
    site_n = {s: len(v) for s, v in site_ids.items()}

    # tiering by N
    SITES_SORTED = sorted(site_n, key=lambda s: -site_n[s])
    MAJOR = [s for s in SITES_SORTED if site_n[s] >= 20]      # profile in full
    MINOR = [s for s in SITES_SORTED if 5 <= site_n[s] < 20]  # hedged
    TINY = [s for s in SITES_SORTED if site_n[s] < 5]         # pooled / listed

    L = []
    add = L.append
    BAR = "=" * 78
    SUBL = "-" * 78

    add(BAR)
    add("R482 -- PER-SITE ARCHIVE-PROFILE COMPARISON  (synchronic site-CHARACTER)")
    add(BAR)
    add("")
    add("Corpus: lineara.xyz inscriptions.json  (%d records, dict)." % N)
    add("Each major find-site is profiled as a distinct administrative ARCHIVE")
    add("across SEVEN feature families: VOLUME, SUPPORT mix, GENRE (R476),")
    add("COMMODITY profile, REGISTER (admin/cult), SEALING system (R450/R464/")
    add("R467), and SCALE.  Every 'site X is Y-heavy' claim is measured with a")
    add("BASELINE -- the site's share of a feature vs its share of the corpus")
    add("(an ENRICHMENT ratio) plus a two-proportion effect size -- so dominance")
    add("is quantified, not asserted.")
    add("")
    add("DISCIPLINE (post-audit): ROBUST DESCRIPTIVE layer only.  Genres are")
    add("functional/structural (R476); commodity identities + KU-RO=total +")
    add("KI-RO=owed are TIER-1 readings the program USES.  NO phonetics, NO")
    add("substrate-affiliation claim.  HT is ~64% of the corpus and dominates")
    add("RAW counts of everything, so we read ENRICHMENT (over-/under-")
    add("representation vs corpus share), not raw size.  Minor sites are tiny;")
    add("N is on every row and small-N sites are HEDGED.  R464 numeral pitfall")
    add("guarded by the isdecimal()+star/alpha safe parser (subscripts in")
    add("I-RA2/KU-PA3-NU and ASCII digits in *NNN are NOT counted as quantities).")
    add("SCOPE: SYNCHRONIC site-character; diachrony is R458's, LinB is R481's --")
    add("NOT redone here.")
    add("")

    # =====================================================================
    # 1. VOLUME
    # =====================================================================
    add(BAR)
    add("1.  VOLUME -- records per site, share of corpus")
    add(BAR)
    add("")
    add("  %-20s %6s %8s   tier" % ("site", "N", "%corpus"))
    add("  " + "-" * 60)
    for s in SITES_SORTED:
        n = site_n[s]
        if n < 5 and s not in ("(none)",):
            continue
        tier = ("MAJOR" if n >= 20 else "minor" if n >= 5 else "tiny")
        add("  %-20s %6d %7.1f%%   %s" % (s, n, 100 * n / N, tier))
    n_tiny = sum(site_n[s] for s in TINY)
    add("  %-20s %6d %7.1f%%   tiny" % ("(%d tiny sites <5)" % len(TINY),
        n_tiny, 100 * n_tiny / N))
    add("  " + "-" * 60)
    add("  %-20s %6d %7.1f%%" % ("TOTAL", N, 100.0))
    add("")
    add("  MAJOR (N>=20, profiled in full): " + ", ".join(
        "%s=%d" % (s, site_n[s]) for s in MAJOR))
    add("  minor (5<=N<20, HEDGED)        : " + ", ".join(
        "%s=%d" % (s, site_n[s]) for s in MINOR))
    add("  HT alone is %.1f%% of the corpus -- it will dominate every RAW count;"
        % (100 * site_n.get("Haghia Triada", 0) / N))
    add("  read the ENRICHMENT columns below, not the raw magnitudes.")
    add("")

    # the sites we build full profiles for (major + minor; tiny pooled)
    PROFILE_SITES = MAJOR + MINOR

    # =====================================================================
    # 2. SUPPORT MIX
    # =====================================================================
    add(BAR)
    add("2.  SUPPORT MIX  (row %% within site; coarse buckets)")
    add(BAR)
    add("")
    add("  Buckets: tablet/lames, bar, nodule, roundel, sealing, vessel/object,")
    add("  label, other.  Cell = % of that site's records on that support.")
    add("")
    hdr = "  %-16s %5s " % ("site", "N") + " ".join(
        "%7s" % b.split("/")[0][:7] for b in SUPPORT_BUCKET_ORDER)
    add(hdr)
    add("  " + "-" * (len(hdr) - 2))
    for s in PROFILE_SITES:
        bc = Counter(feats[rid]["support_bucket"] for rid in site_ids[s])
        n = site_n[s]
        row = "  %-16s %5d " % (s[:16], n)
        row += " ".join("%6.0f%%" % (100 * bc.get(b, 0) / n)
                        for b in SUPPORT_BUCKET_ORDER)
        add(row)
    add("")
    add("  READING (support is the strongest archive-character signal):")
    add("   * HT = nodule-dominated (the 858-tag Wa sealing archive) + a large")
    add("     tablet account block.  Khania = tablet + ROUNDEL (the Wc system).")
    add("     Zakros = almost entirely VESSEL (stone-vessel libation), NO tablets.")
    add("     Phaistos = tablet + lames (the early account horizon).  Knossos &")
    add("     the cult sites = vessel/object dominated.")
    add("")

    # =====================================================================
    # 3. REGISTER  (admin vs cult)
    # =====================================================================
    add(BAR)
    add("3.  REGISTER  (ADMIN incl. sealings vs CULT)  + enrichment vs corpus")
    add(BAR)
    add("")
    corpus_cult = sum(1 for rid in ids if feats[rid]["ac"] == "CULT")
    add("  Corpus CULT share = %d/%d = %.1f%%.  'enr' = site cult-rate /"
        % (corpus_cult, N, 100 * corpus_cult / N))
    add("  rest-of-corpus cult-rate (>1 => cult-heavy vs everywhere else).")
    add("")
    add("  %-16s %5s %7s %7s %7s   %8s %8s %7s"
        % ("site", "N", "%ADMIN", "%CULT", "%OTHER", "cult-enr", "p", "Cohen-h"))
    add("  " + "-" * 76)
    for s in PROFILE_SITES:
        sids = site_ids[s]
        n = len(sids)
        ac = Counter(feats[rid]["ac"] for rid in sids)
        cult_hits = ac.get("CULT", 0)
        rest_hits = corpus_cult - cult_hits
        rest_n = N - n
        p_site, p_rest, ratio, diff, p, h = enrich(cult_hits, n, rest_hits, rest_n)
        rs = ("%.2f" % ratio) if ratio != float("inf") else "inf"
        add("  %-16s %5d %6.0f%% %6.0f%% %6.0f%%   %8s %8s %+7.2f"
            % (s[:16], n, 100 * ac.get("ADMIN", 0) / n, 100 * cult_hits / n,
               100 * ac.get("OTHER", 0) / n, rs, fmt_p(p), h))
    add("")
    add("  Cult-enrichment >> 1 marks the CULT archives (vessel/libation sites);")
    add("  enrichment << 1 marks the bureaucratic centres (sealings+tablets).")
    add("")

    # =====================================================================
    # 4. GENRE DISTRIBUTION (R476)  -- row % within site
    # =====================================================================
    add(BAR)
    add("4.  GENRE distribution per site  (R476 functional genres; row %)")
    add(BAR)
    add("")
    # compact: show the most informative genres as columns
    GCOLS = ["LEDGER", "NAMED_ALLOC", "ARREARS", "MUSTER", "SEAL_WHO",
             "SEAL_TAG", "SEAL_WHAT", "LIBATION", "UNCLASSIFIABLE"]
    short = {"LEDGER": "LEDG", "NAMED_ALLOC": "NALLO", "ARREARS": "ARRE",
             "MUSTER": "MUST", "SEAL_WHO": "S_WHO", "SEAL_TAG": "S_TAG",
             "SEAL_WHAT": "S_WHAT", "LIBATION": "LIBAT",
             "UNCLASSIFIABLE": "UNCL"}
    hdr = "  %-16s %5s " % ("site", "N") + " ".join("%6s" % short[g] for g in GCOLS)
    add(hdr)
    add("  " + "-" * (len(hdr) - 2))
    for s in PROFILE_SITES:
        sids = site_ids[s]
        n = len(sids)
        gc = Counter(genre[rid] for rid in sids)
        row = "  %-16s %5d " % (s[:16], n)
        row += " ".join("%5.0f%%" % (100 * gc.get(g, 0) / n) for g in GCOLS)
        add(row)
    add("")
    add("  (MIXED, SEAL_OTHER, TOTAL_ONLY, LABEL_TAG omitted from columns for")
    add("  width; they are small.  Full per-site genre counts in Section 8.)")
    add("")
    add("  READING: the ACCOUNT genres (LEDGER/NAMED_ALLOC/ARREARS/MUSTER) are")
    add("  the economic spine and concentrate on HT + Phaistos + Khania tablets;")
    add("  SEAL_TAG/SEAL_WHO is the HT nodule archive; SEAL_WHAT is Khania")
    add("  roundels; LIBATION is the cult sites (Zakros, Iouktas, Syme, ...).")
    add("")

    # =====================================================================
    # 5. COMMODITY PROFILE  -- share of DOCS at the site touching each group
    # =====================================================================
    add(BAR)
    add("5.  COMMODITY PROFILE  (% of a site's records that mention each group)")
    add(BAR)
    add("")
    add("  A record 'mentions' commodity-group G if it carries >=1 logogram in G")
    add("  (grain GRA/HORD/FAR, oil OLE/OLIV, wine VIN, fig FIC/NI, aromatic")
    add("  CYP/AROM/CROC, livestock BOS/OVIS/CAP/SUS/EQU, textile=cloth TELA/TEL/")
    add("  LANA, hide=leather HIDE [its OWN group -- see note below], personnel")
    add("  VIR).  Bare *NNN count-units are NOT a named commodity and are excluded.")
    add("  A doc may mention several groups (rows need not sum to 100).  This")
    add("  counts DOCUMENTS-touching, robust to per-doc token inflation.")
    add("  NB: woven-cloth TELA is a 1-document hapax (HT38) in the whole corpus,")
    add("  so the 'textile' column is ~0 everywhere -- LinA cloth was evidently")
    add("  NOT a major recorded commodity (a notable corpus-level NULL).")
    add("")
    hdr = "  %-16s %5s " % ("site", "N") + " ".join(
        "%6s" % g[:6] for g in COMMODITY_GROUPS)
    add(hdr)
    add("  " + "-" * (len(hdr) - 2))
    # corpus-wide doc-touch rates for baseline
    corpus_group_docs = Counter()
    for rid in ids:
        for g in set(feats[rid]["groups"]):
            corpus_group_docs[g] += 1
    for s in PROFILE_SITES:
        sids = site_ids[s]
        n = len(sids)
        gc = Counter()
        for rid in sids:
            for g in set(feats[rid]["groups"]):
                gc[g] += 1
        row = "  %-16s %5d " % (s[:16], n)
        row += " ".join("%5.0f%%" % (100 * gc.get(g, 0) / n)
                        for g in COMMODITY_GROUPS)
        add(row)
    # corpus baseline row
    add("  " + "-" * (len(hdr) - 2))
    row = "  %-16s %5d " % ("CORPUS-baseline", N)
    row += " ".join("%5.0f%%" % (100 * corpus_group_docs.get(g, 0) / N)
                    for g in COMMODITY_GROUPS)
    add(row)
    add("")

    # commodity ENRICHMENT table (site vs rest), only for major sites
    add("  COMMODITY ENRICHMENT (site doc-touch rate / rest-of-corpus rate;")
    add("  >1 = group over-represented at this site).  '*' = p<0.05 AND >=3")
    add("  supporting docs (a claim).  A ratio on <3 docs is shown in (paren) as")
    add("  UNRELIABLE -- e.g. an 'inf' from a 1-doc hapax is noise, not a signal.")
    add("")
    for s in MAJOR:
        sids = site_ids[s]
        n = len(sids)
        gc = Counter()
        for rid in sids:
            for g in set(feats[rid]["groups"]):
                gc[g] += 1
        parts = []
        for g in COMMODITY_GROUPS:
            site_hits = gc.get(g, 0)
            rest_hits = corpus_group_docs.get(g, 0) - site_hits
            rest_n = N - n
            _, _, ratio, _, p, _h = enrich(site_hits, n, rest_hits, rest_n)
            if site_hits == 0 and rest_hits == 0:
                continue
            rs = ("%.1f" % ratio) if ratio != float("inf") else "inf"
            if site_hits < 3:
                # unreliable small-count ratio -> parenthesise, never flag
                parts.append("%s=(%sx)" % (g[:4], rs))
            else:
                flag = "*" if p < 0.05 else " "
                parts.append("%s=%sx%s" % (g[:4], rs, flag))
        add("    %-16s %s" % (s[:16], "  ".join(parts)))
    add("")
    add("  READING: enrichment isolates each archive's economic SPECIALISATION")
    add("  net of HT's bulk.  Verified drivers (probed this round):")
    add("   * KHANIA aromatic = CYP/CYP+D/CYP+E (cyperus), 64 tokens, 80%+ at KH")
    add("     -- a real, strong aromatic/luxury signature (R457).")
    add("   * MALIA 'hide' = the MA4/MA6 HIDE+x leather-tablets (6 distinct docs)")
    add("     -- a genuine LEATHER/HIDE specialism; NOTE it is now its OWN group,")
    add("     split from 'textile' (there is almost no woven-cloth TELA in the")
    add("     corpus, so a 'textile' label would have mislabelled hides as cloth).")
    add("   * ZAKROS grain/wine/oil (GRA+PA/VIN/OLIV) ride on STONE VESSELS, i.e.")
    add("     they are CULT-OFFERING commodity names on libation vessels, NOT")
    add("     account-tablet bookkeeping -- a real lexical signature but in the")
    add("     cult register, flagged so it is not read as an economic archive.")
    add("   * HT grain+oil enrichment ~1x (it IS the baseline); HT's only >1")
    add("     commodity is fig (NI), the bulk staple coda.")
    add("")

    # =====================================================================
    # 6. SEALING SYSTEM  (WHO nodule vs WHAT roundel)
    # =====================================================================
    add(BAR)
    add("6.  SEALING SYSTEM  per site  -- HT-nodule-WHO vs KH-roundel-WHAT")
    add(BAR)
    add("")
    add("  nod = #nodules, rnd = #roundels, seal = #generic-sealings at site;")
    add("  WHO = SEAL_WHO+SEAL_TAG (the HT identity/Wa system, R464),")
    add("  WHAT = SEAL_WHAT (the Khania commodity/Wc system, R467).")
    add("  SYSTEM verdict: which sealing instrument(s) the site actually runs.")
    add("")
    add("  %-16s %5s %5s %6s %6s   %5s %6s   %s"
        % ("site", "nod", "rnd", "seal", "WHO", "WHAT", "system", ""))
    add("  " + "-" * 74)
    for s in PROFILE_SITES:
        sids = site_ids[s]
        nod = sum(1 for rid in sids if feats[rid]["support_l"] == "nodule")
        rnd = sum(1 for rid in sids if feats[rid]["support_l"] == "roundel")
        seal = sum(1 for rid in sids if feats[rid]["support_l"] == "sealing")
        who = sum(1 for rid in sids if genre[rid] in ("SEAL_WHO", "SEAL_TAG"))
        what = sum(1 for rid in sids if genre[rid] == "SEAL_WHAT")
        # verdict = the DOMINANT sealing instrument.  Both HT (nod=858,rnd=24)
        # and Khania (nod=20,rnd=101) carry a FEW of the other instrument, so a
        # naive 'presence>=3' would mislabel both as BOTH; we instead report the
        # dominant system by the nodule:roundel ratio and only say BOTH when the
        # two are within ~3x of each other (a genuinely dual archive).
        sealing_total = nod + rnd + seal
        if sealing_total < 3:
            verdict = "none/minimal"
        else:
            dom = max(nod, rnd)
            sub = min(nod, rnd)
            ratio = (dom / sub) if sub > 0 else float("inf")
            if sub >= 3 and ratio < 3:
                verdict = "BOTH (nodule+roundel)"
            elif nod >= rnd:
                verdict = "WHO/nodule (Wa)"
            else:
                verdict = "WHAT/roundel (Wc)"
        add("  %-16s %5d %5d %6d %6d   %5d   %-22s"
            % (s[:16], nod, rnd, seal, who, what, verdict))
    add("")
    add("  CLEAR RESULT: HT = the WHO/nodule system (the 858-tag Wa archive);")
    add("  Khania = the WHAT/roundel system (Wc).  Most other sites run NEITHER")
    add("  sealing instrument at scale -- the two sealing bureaucracies are")
    add("  site-specific institutions (corroborates R450/R464/R467).")
    add("")

    # =====================================================================
    # 7. SCALE  (quantity magnitudes)
    # =====================================================================
    add(BAR)
    add("7.  SCALE  (recorded integer quantities; descriptive magnitude only)")
    add(BAR)
    add("")
    add("  Integer quantity tokens only (fractions / Aegean-numeral glyphs")
    add("  excluded from magnitude -- they are not safely comparable).  We report")
    add("  per-site: #docs with any numeral, #integer-quantity tokens, their")
    add("  median / max, and the sum (a coarse 'recorded volume' proxy; NOT a")
    add("  semantic total -- different commodities/units are pooled, so read it")
    add("  as scale-of-bookkeeping, not an economic aggregate).")
    add("")
    add("  %-16s %5s %8s %8s %7s %7s %10s"
        % ("site", "N", "docs+num", "n_qty", "median", "max", "sum"))
    add("  " + "-" * 70)
    for s in PROFILE_SITES:
        sids = site_ids[s]
        n = len(sids)
        docs_num = sum(1 for rid in sids if feats[rid]["has_numeral"])
        vals = [v for rid in sids for v in feats[rid]["num_values"]]
        if vals:
            sv = sorted(vals)
            med = sv[len(sv) // 2]
            mx = sv[-1]
            tot = sum(vals)
        else:
            med = mx = tot = 0
        add("  %-16s %5d %8d %8d %7d %7d %10d"
            % (s[:16], n, docs_num, len(vals), med, mx, tot))
    add("")
    add("  CAVEAT: the 'sum' pools heterogeneous units/commodities and is")
    add("  inflated by HT's volume; use it only to rank bookkeeping scale.")
    add("  Roundel sites (Khania) under-count by design: roundel quantity is the")
    add("  seal-impression count, NOT a written numeral (R450), so Khania's")
    add("  written-numeral totals UNDERSTATE its true transactional volume.")
    add("")

    # =====================================================================
    # 8. FULL PER-SITE GENRE COUNTS (appendix for the major + minor sites)
    # =====================================================================
    add(BAR)
    add("8.  FULL per-site GENRE counts  (raw N; appendix)")
    add(BAR)
    add("")
    for s in PROFILE_SITES:
        sids = site_ids[s]
        gc = Counter(genre[rid] for rid in sids)
        top = ", ".join("%s=%d" % (g, gc[g])
                        for g in GENRE_ORDER if gc.get(g, 0) > 0)
        add("  %-16s N=%-4d  %s" % (s[:16], len(sids), top))
    # tiny pooled
    tiny_gc = Counter()
    for s in TINY:
        for rid in site_ids[s]:
            tiny_gc[genre[rid]] += 1
    add("  %-16s N=%-4d  %s" % ("(tiny pooled)", n_tiny,
        ", ".join("%s=%d" % (g, tiny_gc[g])
                  for g in GENRE_ORDER if tiny_gc.get(g, 0) > 0)))
    add("")

    # =====================================================================
    # 9. SITE x FEATURE MATRIX  (compact signature line per site)
    # =====================================================================
    add(BAR)
    add("9.  SITE x FEATURE SIGNATURE MATRIX")
    add(BAR)
    add("")
    add("  One signature line per profiled site: dominant SUPPORT, REGISTER,")
    add("  top GENRE, top enriched COMMODITY group(s), SEALING system.")
    add("")
    # precompute corpus baselines for commodity enrichment already done
    for s in PROFILE_SITES:
        sids = site_ids[s]
        n = len(sids)
        # dominant support bucket
        bc = Counter(feats[rid]["support_bucket"] for rid in sids)
        dom_sup = bc.most_common(1)[0][0]
        # register
        ac = Counter(feats[rid]["ac"] for rid in sids)
        reg = "CULT" if ac.get("CULT", 0) > ac.get("ADMIN", 0) else "ADMIN"
        # top genre (excluding UNCLASSIFIABLE)
        gc = Counter(genre[rid] for rid in sids)
        gc_clean = Counter({g: c for g, c in gc.items() if g != "UNCLASSIFIABLE"})
        top_genre = gc_clean.most_common(1)[0][0] if gc_clean else "UNCLASSIFIABLE"
        # top enriched commodity groups (ratio>1.3, p<0.05, >=3 hits)
        gdoc = Counter()
        for rid in sids:
            for g in set(feats[rid]["groups"]):
                gdoc[g] += 1
        enr_list = []
        for g in COMMODITY_GROUPS:
            site_hits = gdoc.get(g, 0)
            rest_hits = corpus_group_docs.get(g, 0) - site_hits
            _, _, ratio, _, p, _h = enrich(site_hits, n, rest_hits, N - n)
            if site_hits >= 3 and ratio > 1.3 and p < 0.05:
                enr_list.append((ratio, g))
        enr_list.sort(reverse=True)
        enr_str = ", ".join("%s(%.1fx)" % (g, r) for r, g in enr_list[:3]) or "(none enriched)"
        # sealing system (dominant instrument; see Section 6 verdict logic)
        nod = sum(1 for rid in sids if feats[rid]["support_l"] == "nodule")
        rnd = sum(1 for rid in sids if feats[rid]["support_l"] == "roundel")
        if nod + rnd < 3:
            seal_sys = "none"
        else:
            dom, sub = max(nod, rnd), min(nod, rnd)
            ratio = (dom / sub) if sub > 0 else float("inf")
            if sub >= 3 and ratio < 3:
                seal_sys = "WHO+WHAT"
            elif nod >= rnd:
                seal_sys = "WHO/nodule"
            else:
                seal_sys = "WHAT/roundel"
        hedge = "  [SMALL-N, hedge]" if n < 20 else ""
        add("  %-16s N=%-4d sup=%-12s reg=%-5s genre=%-11s seal=%-11s comm=%s%s"
            % (s[:16], n, dom_sup, reg, top_genre, seal_sys, enr_str, hedge))
    add("")

    # =====================================================================
    # 10. SYNTHESIS -- archive CHARACTER of each site
    # =====================================================================
    add(BAR)
    add("10. SYNTHESIS -- the ARCHIVE CHARACTER of each site")
    add(BAR)
    add("")
    htn = site_n.get("Haghia Triada", 0)
    khn = site_n.get("Khania", 0)
    phn = site_n.get("Phaistos", 0)
    knn = site_n.get("Knossos", 0)
    zan = site_n.get("Zakros", 0)
    add("  HAGHIA TRIADA (N=%d, %.0f%% of corpus) -- THE PALACE ACCOUNT SPINE +"
        % (htn, 100 * htn / N))
    add("    WHO-SEALING ARCHIVE.  The bureaucratic core: the entire LEDGER /")
    add("    NAMED_ALLOC / ARREARS / MUSTER economic-account series sits here on")
    add("    ~200 tablets, grain+oil dominant, KU-RO-totalled; wrapped by the")
    add("    858-nodule Wa identity/WHO sealing archive (SEAL_TAG/SEAL_WHO).  The")
    add("    chancery operators (KU-RO/KI-RO/SA-RA2) live here.  HT is so large it")
    add("    sets the corpus baseline; its 'specialisation' is being the GENERAL")
    add("    administrative centre, not a niche.")
    add("")
    add("  KHANIA (N=%d) -- THE ROUNDEL-WHAT + AROMATIC/LUXURY ARCHIVE.  Runs the"
        % khn)
    add("    Wc ROUNDEL commodity-receipt system (SEAL_WHAT=95 docs, 42%%) that HT")
    add("    barely uses, plus a tablet block sharply enriched in AROMATIC")
    add("    (CYP/cyperus, 11.2x, p<1e-12) and personnel (VIR, 2.8x) (R457/R450).")
    add("    A specialised western-Cretan aromatic/luxury redistribution node with")
    add("    its OWN sealing instrument (roundel) -- the clean institutional")
    add("    counterpoint to HT's nodule archive.")
    add("")
    add("  PHAISTOS (N=%d) -- THE EARLY ACCOUNT HORIZON.  Tablet + lames, ADMIN,"
        % phn)
    add("    carries the MM accounting practice (the early KU-RO grand-total is")
    add("    here; R458).  Small but genre-rich on the account side; the diachronic")
    add("    anchor (NOT re-tested here -- R458 owns time).  Its 'hide 10.7x' flag")
    add("    rests on just 3 small/fragmentary HIDE+x docs (PH10/PH13a/PH15b) --")
    add("    real but THIN; Phaistos's character is the early ledger, not hides.")
    add("")
    add("  ZAKROS (N=%d) -- A CULT/VESSEL ARCHIVE, NOT A TABLET BUREAU.  ~90%%"
        % zan)
    add("    stone vessels (libation), ZERO account tablets, cult-enriched (7.9x),")
    add("    LIBATION-genre heavy (85%%).  It IS commodity-enriched (grain 3.7x,")
    add("    wine 4.0x) but those GRA+PA/VIN/OLIV tokens sit on the libation")
    add("    VESSELS -- offering nomenclature, not bookkeeping.  So Zakros in THIS")
    add("    corpus is a cult-inscription site, not the palatial economic archive")
    add("    its excavation otherwise implies (a corpus-composition caveat).")
    add("")
    add("  MALIA (N=%d) -- a small ADMIN site with a distinctive HIDE/LEATHER" % site_n.get("Malia", 0))
    add("    specialism: the MA4/MA6 bar+tablet HIDE+x leather-ledgers (the only")
    add("    real concentration of HIDE in the corpus).  Bar-supports (3-/4-sided)")
    add("    are a Malia trait.  Small (N=22) -- a clear niche, hedged.")
    add("")
    add("  KNOSSOS (N=%d) -- MIXED/CULT-LEANING small archive: vessels + a few"
        % knn)
    add("    tablets/roundels + inked/architecture cult; heterogeneous, no single")
    add("    dominant instrument (cult-enr 4.0x but also some ledgers).  Hedge:")
    add("    small and mixed.")
    add("")
    add("  MINOR CULT SITES (Iouktas, Syme, Palaikastro, Thera, ...) -- LIBATION/")
    add("    CULT register on vessels/objects, the pan-Aegean cult inscription")
    add("    network; individually tiny (HEDGE HARD).  Arkhalkhori is the outlier:")
    add("    tablet/lames ADMIN with grain enrichment -- a small account find.")
    add("")
    add("  PETRAS / TYLISSOS / GOURNIA (N<=12) -- TOO SMALL to characterise as")
    add("    archives; Petras = a few early tablets/nodules (early horizon with")
    add("    Phaistos per R458), Tylissos = a handful of vessels/tablets.  Reported")
    add("    as small-N; no specialisation claim.")
    add("")

    # =====================================================================
    # 11. SELF-AUDIT
    # =====================================================================
    add(BAR)
    add("11. SELF-AUDIT  (artifacts watched, limits stated)")
    add(BAR)
    add("")
    add("  (a) HT-DOMINANCE artifact: HT is %.0f%% of the corpus, so it leads"
        % (100 * htn / N))
    add("      every RAW count.  We use ENRICHMENT (site-rate / rest-of-corpus-")
    add("      rate) + a two-proportion z so 'X is Y-heavy' is the OVER-")
    add("      representation, not the magnitude.  HT's own enrichments hover")
    add("      near 1 by construction (it IS most of the baseline) -- correctly")
    add("      flagging HT as the GENERAL centre, not a specialist.")
    add("  (b) SMALL-N: minor sites carry N on every row and a [SMALL-N, hedge]")
    add("      stamp in the signature matrix; tiny sites (<5) are POOLED, never")
    add("      profiled individually.  Per-site commodity enrichments require")
    add("      >=3 supporting docs before a claim is flagged.")
    add("  (c) SUPPORT-KEYED REGISTER/SEALING: register (admin/cult) and the")
    add("      WHO/WHAT sealing split are largely SUPPORT-determined (a stone")
    add("      vessel is cult, a nodule is WHO, a roundel is WHAT).  This is")
    add("      legitimate -- support IS the primary functional cue (R464/R467) --")
    add("      but means those axes partly RE-STATE the support mix rather than")
    add("      discovering character from text.  The COMMODITY-enrichment axis is")
    add("      where text features do independent work.")
    add("  (d) R464 NUMERAL PITFALL guarded: quantities are bare decimals/slash-")
    add("      or Aegean-fractions with no '*' and no letters; SCALE magnitudes")
    add("      use integers only.  No subscript-syllabogram or *NNN sign-id is")
    add("      mis-counted as a quantity.")
    add("  (e) ROUNDEL SCALE UNDERCOUNT: roundel quantity = seal-impression count,")
    add("      not a written numeral (R450), so Khania's numeric totals understate")
    add("      its real volume -- stated, not silently compared.")
    add("  (f) CORPUS-COMPOSITION caveat: a site's profile reflects WHAT SURVIVED")
    add("      and was published (Zakros's palace economy is under-represented vs")
    add("      its cult vessels; HT's nodule cache inflates the sealing share).")
    add("      We characterise the CORPUS archive, not the ancient bureau in full.")
    add("  (g) DESCRIPTIVE ONLY: no phonetic reading, no affiliation inference.")
    add("")

    # =====================================================================
    # BOTTOM LINE
    # =====================================================================
    add(BAR)
    add("BOTTOM LINE")
    add(BAR)
    add("")
    add("The LinA corpus is NOT one archive but a handful of functionally")
    add("DISTINCT site-archives, separable on the robust descriptive layer.")
    add("Haghia Triada (%.0f%% of records) is the palace ACCOUNT SPINE -- it"
        % (100 * htn / N))
    add("carries essentially the entire commodity-ledger / named-allocation /")
    add("KI-RO-arrears / VIR-muster economic series on its tablets PLUS the")
    add("858-nodule WHO/identity (Wa) sealing archive and the KU-RO/KI-RO/SA-RA2")
    add("chancery; being most of the corpus it IS the baseline (no niche).  Khania")
    add("is the contrasting specialist: it runs the ROUNDEL-WHAT (Wc) sealing")
    add("system HT barely uses (roundel:nodule = 5:1, vs HT's 1:36) and is sharply")
    add("enriched in AROMATIC/CYP cyperus (11.2x) -- a western-Cretan aromatic/")
    add("luxury redistribution node.  Phaistos is the small EARLY tablet account")
    add("horizon (the diachronic anchor, owned by R458); Malia a tiny ADMIN site")
    add("with a clean HIDE/leather-ledger niche (MA4/MA6).  Zakros and the peak/")
    add("cave sanctuaries (Iouktas, Syme, Palaikastro, Thera) are CULT/LIBATION")
    add("archives -- stone/clay vessels, cult-register enriched (7-8x), their")
    add("commodity names (GRA+PA/VIN) borne on libation VESSELS not ledgers -- a")
    add("religious-inscription network rather than economic bureaux.  Petras/")
    add("Tylissos/Gournia are too small (N<=12) to characterise.  All claims are")
    add("baselined (enrichment vs corpus share) with effect sizes; the WHO/WHAT")
    add("and admin/cult splits are partly support-keyed (a legitimate but stated")
    add("dependence), and small sites are hedged hard.  ENTIRELY descriptive -- no")
    add("phonetic or affiliation claim.")
    add("")
    add(BAR)
    add("END OF R482 RESULTS")
    add(BAR)

    text = "\n".join(L) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    sys.stdout.write(text)
    sys.stdout.write("\n[WROTE] %s\n" % OUT)
    sys.stdout.write("[SUMMARY] N=%d sites: MAJOR=%s minor=%s tiny=%d\n"
                     % (N, [(s, site_n[s]) for s in MAJOR],
                        [(s, site_n[s]) for s in MINOR], len(TINY)))


if __name__ == "__main__":
    main()
