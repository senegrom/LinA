#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
R476 -- WHOLE-CORPUS DOCUMENT-GENRE TYPOLOGY  (integrative synthesis)
==============================================================================

The LinA program has identified many document FUNCTIONS piecemeal:
  * KU-RO commodity totals / ledgers          (R397/R459 -- arithmetic bedrock)
  * KI-RO arrears / deficit lists             (R459/R469)
  * NAMED-ALLOCATION / assessment rosters     (R447/R454)
  * VIR personnel musters                     (R442/R474)
  * SEALINGS: KH roundel (commodity / WHAT)   (R450/R467)
              vs HT Wa nodule (person / WHO)  (R460/R464)
  * LIBATION / cult formulae (Z-series)       (R342/R351/R462)

R476 SYNTHESISES these into ONE rule-based classifier that assigns EVERY
inscription a functional DOCUMENT-GENRE, and quantifies the corpus distribution
overall, by SITE, and by SUPPORT.  It reports honestly how much of the corpus is
cleanly classifiable vs opaque / fragmentary (a large UNCLASSIFIABLE share is
expected and acceptable -- we do NOT force-fit).

GENRES (the bucket vocabulary):
  LEDGER        commodity-logogram + numeral entries (multi-entry account),
                often KU-RO-totalled; the canonical HT economic tablet.
  NAMED_ALLOC   >=2 personal-name tokens each heading a quantified commodity
                allocation (assessment / contribution roster; R454).
  ARREARS       carries KI-RO (deficit / amount-owed list/line; R469).
  MUSTER        VIR personnel headcount(s) dominate, NOT a named-allocation
                roster (workforce census; R442/R474).
  SEAL_WHO      HT-type nodule sealing whose tag is a PERSONAL NAME -- the Wa
                "WHO" person-dossier head (R464).
  SEAL_TAG      HT-type nodule sealing whose tag is a single sign / *NNN
                identity-CATEGORY marker (the Wa-archive bulk; R464 showed the
                single-sign blocks are per-category sealing dossiers on the
                WHO/identity side -- name-vs-category semantics left open).
  SEAL_WHAT     roundel / sealing carrying a COMMODITY / object-class sign
                (the Khania "WHAT" sealing; R467).
  SEAL_OTHER    a sealing on a support not WHO/WHAT-typed whose tag stays
                uninterpreted.
  LIBATION      cult / libation inscription: Z-series support and/or a recurrent
                libation-formula token (R342/R351/R462).
  TOTAL_ONLY    a document whose only administrative content is a total
                (KU-RO / PO-TO-KU-RO / SA-RA2) with little else -- a summary/tag.
  LABEL_TAG     a tiny non-sealing label/tag (1-2 tokens) on a label/short
                support that is not a sealing and not cult.
  MIXED         satisfies >=2 strong genre signatures that are not a
                sub/superset (e.g. a ledger that is ALSO an arrears list).
                Recorded explicitly rather than force-picking one.
  UNCLASSIFIABLE  empty / fully damaged / a single opaque token with no genre
                cue -- the honest opaque bucket.

DISCIPLINE (post-R410-audit): this is the ROBUST DESCRIPTIVE layer.  Genre labels
are FUNCTIONAL/structural, derived from transparent token features + the editors'
established control-word readings (KU-RO=total, KI-RO=owed) that the program
USES.  NO phonetic decipherment, NO substrate-affiliation claim.  Every rule is
explicit and reproducible.  The R464 numeral pitfall (str.isdigit() True for
subscripts like the '2' in I-RA2, and ASCII digits inside *NNN sign-ids) is
guarded by an isdecimal()+star-exclusion safe parser.

SCOPE NOTE: this round owns the DOCUMENT-level genre.  The within-line entry
TEMPLATE (R478) and the function-word LEXICON (R477) are concurrent and NOT
touched here.

Corpus     : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json (dict)
Interpreter: D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, stdlib only)
Output     : analysis/r476_document_genre_typology_results.txt
==============================================================================
"""
from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r476_document_genre_typology_results.txt"

# ---------------------------------------------------------------------------
# STRUCTURAL GLYPHS / SEPARATORS
# ---------------------------------------------------------------------------
DAMAGE = "\U0001076b"                                   # LinA damage / unread siglum
WORD_DIV = {"\U00010101", "\U00010100", "\U00010102"}   # Aegean word dividers 𐄁
SEP = {"\n", "", "—", "–", "|", ":", "·", "・", "[", "]", "?", "≈"} | WORD_DIV

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}
SUP = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6",
       "⁷": "7", "⁸": "8", "⁹": "9"}
VULGAR_FRAC = set("½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞⅐⅑⅒")

# ---------------------------------------------------------------------------
# CONTROL / CHANCERY WORDS  (established readings the program USES, no phonetics)
# ---------------------------------------------------------------------------
KURO = "KU-RO"
POTOKURO = "PO-TO-KU-RO"
KIRO = "KI-RO"
SARA2 = {"SA-RA2", "SA-RA₂"}
KURO_TOTAL = {KURO, POTOKURO} | SARA2          # all "total/summary" markers
ADU = "A-DU"                                    # editors' "assessment?"
CHANCERY = {KURO, POTOKURO, KIRO, ADU, "KU-RO-TU", "TO-SO"} | SARA2

# ---------------------------------------------------------------------------
# COMMODITY / PERSONNEL / COUNT-UNIT LOGOGRAMS (R397/R422/R454/R467 lexicon)
# ---------------------------------------------------------------------------
COMMODITY_HEADS = (
    "GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "AROM", "TELA", "TEL", "LANA",
    "HORD", "FAR", "CROC", "HIDE", "GAL",
)
LIVESTOCK_HEADS = ("BOS", "OVIS", "CAP", "SUS", "EQU")
PERSON_LOGO = "VIR"                              # personnel headcount unit
MUL_LOGO = "MUL"                                 # female personnel (absent per R442)
EXACT_COMMODITY = {"NI", "KU"}                   # bare-sign commodities
# count-unit signs that behave as measured-commodity units in ledgers
COUNT_UNIT_STARS = {"*301", "*304", "*305", "*306", "*307", "*308", "*309",
                    "*311", "*188", "*86", "*323", "*516", "*401", "*411",
                    "*164", "*22F", "*21M", "*23M", "*21F", "*22M", "*23F",
                    "*131", "*402", "*409", "*410"}

# ---------------------------------------------------------------------------
# AB SYLLABARY (PN-shape filter)  +  curated PN / toponym sets (R454)
# ---------------------------------------------------------------------------
AB_SYLL = set(
    "A E I O U DA DE DI DO DU JA JE JU JO JI KA KE KI KO KU MA ME MI MO MU "
    "NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU "
    "TA TE TI TO TU WA WE WI WO ZA ZE ZO ZU RA2 RA3 PA3 PU2 TA2 QA2 A2 AI AU "
    "RE2 DWE TWE NWA".split()
)

# Known TOPONYMS / place-names to exclude from the personal-name SHAPE filter.
# Trimmed to the corpus-internal-SECURE toponym anchors (R424) + the standard
# place-names, so the PN-shape test still rejects places.  NOTE: name-shaped
# admin tags that R464 treats as the Wa-archive's NAME-shaped head blocks
# (I-RA2, DA-KA, SI-KA, MA-DI, DA-RE, DA-ME, ...) are DELIBERATELY NOT excluded
# here: at the document level they are multi-syllable NAME-shaped tags (the
# SEAL_WHO heads); whether a given one is a personal name vs a place/category is
# the very name-vs-category ambiguity we flag, and is off-limits-phonetic.
KNOWN_NON_PN = {
    "PA-I-TO", "PA-I-TO-NA", "KU-NI-SU", "SE-TO-I-JA", "SU-KI-RI-TA",
    "SU-KI-RI-TE-I-JA", "I-DA", "I-DA-MA-TE", "DA-MA-TE",
}

# ---------------------------------------------------------------------------
# LIBATION / CULT FORMULA TOKENS (R342/R351/R462; the recurrent libation words).
# Matched as whole tokens OR as a substring for the *301 compound family.
# ---------------------------------------------------------------------------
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

# ---------------------------------------------------------------------------
# SUPPORT CLASSES
# ---------------------------------------------------------------------------
ACCOUNT_SUPPORTS = {"tablet", "lames (short thin tablet)", "3-sided bar",
                    "4-sided bar"}
SEALING_SUPPORTS = {"nodule", "roundel", "sealing"}
CULT_SUPPORTS = {"stone vessel", "clay vessel", "metal object", "stone object",
                 "ivory object", "triton", "loom weight", "inked inscription",
                 "architecture", "graffito"}
LABEL_SUPPORTS = {"label"}


# ===========================================================================
# TOKEN HELPERS
# ===========================================================================
def normsub(t: str) -> str:
    return "".join(SUB.get(c, c) for c in t)


def is_numeral(tok: str) -> bool:
    """Genuine QUANTITY token.  Guards the R464 pitfall:
       * str.isdigit() returns True for subscripts ('₂'.isdigit()==True) -- so we
         use isdecimal() on the SUBSCRIPT-NORMALISED string ONLY for bare numerals
         and explicitly REJECT any token carrying '*' (a *NNN sign-id) or letters.
       * a subscript digit inside a syllabogram (I-RA₂, KU-PA₃-NU) is NOT a
         quantity: such tokens contain LETTERS, so the alpha-check rejects them.
    """
    if not isinstance(tok, str):
        return False
    t = tok.strip()
    if not t:
        return False
    if "*" in t:                       # *NNN / *NNN+X / *NNN-VS = sign-ids
        return False
    # bare ASCII integer (no letters)
    if t.isdecimal():
        return True
    # decimal like .3
    if re.fullmatch(r"\.\d+", t):
        return True
    # slash fraction like 13/20 or 1/2  (whole token, digits + slash only)
    if re.fullmatch(r"\d+/\d+", t):
        return True
    # token contains a letter -> it is a syllabogram/logogram, not a numeral
    if any(ch.isalpha() for ch in t):
        return False
    # superscript-num / FRACTION SLASH / subscript-denominator (¹⁄₂, ¹⁄₁₆)
    if "⁄" in t and all((c in SUP or c in SUB or c == "⁄") for c in t):
        return True
    # vulgar fraction glyphs
    if any(c in VULGAR_FRAC for c in t):
        return True
    # Aegean numerals block (exclude the dividers >= 0x10100)
    core = t.replace(",", "")
    if core and all(0x10107 <= ord(c) <= 0x10133 for c in core):
        return True
    return False


def commodity_base(tok: str):
    """Commodity/personnel/count-unit class a token heads, else None."""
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
    # *NNN count-unit (e.g. *301, *308, *411-VS, *22F)
    if t.startswith("*"):
        star = re.split(r"[\-\+]", t)[0]
        if star in COUNT_UNIT_STARS:
            return star
        return star          # any *NNN treated as an (uninterpreted) sign-unit
    # commodity embedded after a *NNN- prefix or a +classifier compound ONLY.
    # CRITICAL: do NOT scan the parts of a purely HYPHENATED syllabic word --
    # that would mis-read a personal name beginning with KU-/NI- (e.g.
    # KU-PA3-NU, NI-...) as the commodity KU/NI.  We only look inside tokens
    # that carry a '+' classifier or a '*' sign-prefix (genuine logogram
    # compounds like *304+PA-CYP+D or VIR+KA).
    if "+" in t or "*" in t:
        for p in re.split(r"[\-\+]", t):
            if p in COMMODITY_HEADS or p in EXACT_COMMODITY:
                return p
            if p == PERSON_LOGO:
                return PERSON_LOGO
    return None


def is_real_commodity(tok: str) -> bool:
    """TRUE for a recognised consumable/livestock/personnel/count commodity
    logogram (i.e. an economic measured good), EXCLUDING bare *NNN that are not
    in the known count-unit set (those are 'sign-units', flagged separately)."""
    b = commodity_base(tok)
    if b is None:
        return False
    if b.startswith("*") and b not in COUNT_UNIT_STARS:
        return False
    return True


# Genuine ECONOMIC consumable / livestock / personnel goods (a measured good),
# as opposed to a bare *NNN count-unit or a single sign used as an identity tag.
# Used so a SEALING is only "WHAT" if it bears a real object-class commodity,
# not because its category-sign happens to be 'KU' or '*301' (R464: on a Wa
# nodule those are identity/category tags, NOT the commodity).
CONSUMABLE_BASES = (set(COMMODITY_HEADS) | set(LIVESTOCK_HEADS)
                    | EXACT_COMMODITY | {PERSON_LOGO, MUL_LOGO})


def is_consumable_commodity(tok: str) -> bool:
    if not isinstance(tok, str):
        return False
    t = normsub(tok).strip()
    b = commodity_base(t)
    return b in CONSUMABLE_BASES


# Bare single uppercase signs (incl. the syllabogram-shaped commodity sigla
# KU/NI and the category signs KA/SI/RO/ZE/TE) are, on a SEALING, abbreviation /
# identity-CATEGORY tags, NOT measured object-class goods (R464: "*301, KU 151,
# KA 149, SI 92, RO 88 ... behave as classifier/abbreviation count-unit tags").
# A sealing therefore counts as carrying a WHAT-COMMODITY only when its tag is an
# UNAMBIGUOUS object-class logogram: a compound form (CYP+D, VIR+KA, GRA+E) or a
# multi-letter object-class head -- never a single bare sign.
def is_objectclass_commodity(tok: str) -> bool:
    if not isinstance(tok, str):
        return False
    t = normsub(tok).strip()
    b = commodity_base(t)
    if b not in CONSUMABLE_BASES:
        return False
    # reject a SINGLE bare uppercase sign (KU, NI, VIN-as-bare-3? -> VIN is a
    # genuine multi-letter logogram, keep it; KU/NI are single-sign sigla).
    if t in EXACT_COMMODITY:           # bare KU / NI = category siglum on a seal
        return False
    if re.fullmatch(r"[A-Z]{1,2}", t):  # 1-2 letter bare sign = siglum, not good
        return False
    return True


def is_sign_unit(tok: str) -> bool:
    """A *NNN sign / single uppercase sign that is NOT a known commodity and NOT
    a PN -- the roundel/nodule 'category' tag filler."""
    if not isinstance(tok, str):
        return False
    t = normsub(tok).strip()
    if is_numeral(t) or t in SEP or DAMAGE in t:
        return False
    if t.startswith("*"):
        return True
    # a short all-caps sign (with optional +classifier), no lowercase
    if re.fullmatch(r"[A-Z]{1,4}([₂₃₄]?|2|3)?(\+[A-Z0-9*]+)?", t) and "-" not in t:
        return True
    return False


def is_pn_like(tok: str) -> bool:
    """Strict PN shape: hyphenated (>=2 unit) word of AB syllabograms, not a
    chancery marker / commodity / known toponym / libation-formula token."""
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
# ID-SERIES (Godart-Olivier sign-document code)
# ===========================================================================
_SERIES_RE = re.compile(r"^[A-Z]{2,4}?(W[a-z]|Z[a-z])(\d|<)")
_SERIES_EMBED = re.compile(r"(W[a-z]|Z[a-z])\d")


def series_of(rid: str) -> str:
    m = _SERIES_RE.match(rid)
    if m:
        return m.group(1)
    m2 = _SERIES_EMBED.search(rid)
    if m2:
        return m2.group(1)
    return "(plain)"


# ===========================================================================
# PER-INSCRIPTION FEATURE EXTRACTION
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

    commodities = [commodity_base(t) for t in toks]
    commodities = [c for c in commodities if c is not None]
    real_commods = [t for t in toks if is_real_commodity(t)]
    has_real_commodity = len(real_commods) > 0
    consumables = [t for t in toks if is_consumable_commodity(t)]
    has_consumable = len(consumables) > 0
    has_vir = any(commodity_base(t) == PERSON_LOGO for t in toks)
    vir_count = sum(1 for t in norm_toks if commodity_base(t) == PERSON_LOGO)

    numerals = [t for t in toks if is_numeral(t)]
    n_num = len(numerals)
    has_numeral = n_num > 0

    pn_toks = [t for t in toks if is_pn_like(t)]
    n_pn = len(pn_toks)
    distinct_pn = len(set(normsub(t) for t in pn_toks))

    lib_toks = [t for t in toks if is_libation_token(t)]
    has_libation = len(lib_toks) > 0

    sign_units = [t for t in toks if is_sign_unit(t) and not is_real_commodity(t)]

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

    ser = series_of(rid)

    return {
        "rid": rid, "site": (rec.get("site") or "").strip() or "(none)",
        "support": sup or "(none)", "sclass": sclass, "series": ser,
        "n_tok": n_tok, "n_lines": n_lines, "single": n_tok == 1,
        "empty": n_tok == 0, "has_damage": has_damage,
        "has_kuro": has_kuro, "has_potokuro": has_potokuro,
        "has_sara2": has_sara2, "has_total": has_total,
        "has_kiro": has_kiro, "has_adu": has_adu,
        "has_real_commodity": has_real_commodity,
        "has_consumable": has_consumable, "has_vir": has_vir,
        "vir_count": vir_count, "n_num": n_num, "has_numeral": has_numeral,
        "n_pn": n_pn, "distinct_pn": distinct_pn,
        "has_libation": has_libation, "n_sign_units": len(sign_units),
        "toks": toks, "norm_toks": norm_toks, "sign_units": sign_units,
        "commodities": commodities, "lib_toks": lib_toks, "pn_toks": pn_toks,
    }


# ===========================================================================
# NAMED-ALLOCATION detector (R454-style, document-level)
# ===========================================================================
def named_allocation(f) -> bool:
    """>=2 DISTINCT personal names each heading (or immediately preceding) a
    quantified commodity allocation, on an account document.  Simplified
    document-level test: account support, >=2 distinct PN tokens, a commodity
    present, and numerals present (the per-name quantified-roster shape)."""
    if f["sclass"] != "ACCOUNT":
        return False
    if f["distinct_pn"] < 2:
        return False
    if not (f["has_real_commodity"] or f["has_vir"]):
        return False
    if not f["has_numeral"]:
        return False
    # require the names to actually sit in quantified blocks: at least as many
    # numerals as names (each named party booked for >=1 amount)
    return f["n_num"] >= f["distinct_pn"]


# ===========================================================================
# THE CLASSIFIER  (ordered, transparent rules -> primary genre + MIXED flags)
# ===========================================================================
def classify(f):
    """Return (genre, mixed_components, reason).

    Strategy: collect every STRONG genre SIGNATURE the document matches, then
    resolve to a single primary genre by a documented precedence, recording a
    MIXED tag when two non-nested administrative signatures co-occur.
    """
    sig = []          # list of (genre, reason) strong signatures

    # ---- UNCLASSIFIABLE first: nothing to classify -------------------------
    if f["empty"]:
        return ("UNCLASSIFIABLE", [], "no legible content tokens")

    sc = f["sclass"]

    # ---- LIBATION / CULT ---------------------------------------------------
    # A cult support OR a libation-formula token => cult inscription.
    if f["has_libation"]:
        sig.append(("LIBATION", "libation-formula token present"))
    elif sc == "CULT":
        sig.append(("LIBATION", "cult support (Z-series vessel/object)"))

    # ---- SEALINGS (single-tag sealing supports) ----------------------------
    # SUPPORT-LED per the established R464 (HT Wa nodule = WHO/identity system)
    # and R467 (Khania roundel = WHAT/commodity-object system) findings: the
    # SUPPORT itself encodes the sealing's primary function.  Content refines:
    #   * a name-shaped tag  -> SEAL_WHO   (a person dossier; R464 head blocks)
    #   * a genuine CONSUMABLE/object-class commodity -> SEAL_WHAT (R467)
    #   * a bare single sign / *NNN category tag -> follows the SUPPORT:
    #       nodule  -> SEAL_WHO   (the Wa identity/category subsystem; R464
    #                  showed the single-sign bulk are per-CATEGORY sealing
    #                  dossiers on the WHO/identity side, NOT a measured good)
    #       roundel -> SEAL_WHAT  (the Khania object-class *NNN-VS / VIR+KA /
    #                  *164/*322 vocabulary IS the WHAT inventory; R467)
    #   * truly empty/odd            -> SEAL_OTHER
    # This deliberately makes the support the prior, because R464/R467 PROVED
    # the function is support-encoded; pure text features cannot distinguish a
    # category-sign 'KU' on a nodule from the commodity KU without the support.
    if sc == "SEALING":
        supl = f["support"].lower()
        if f["single"] or f["n_tok"] >= 1:
            # the salient tag content
            name_tag = any(is_pn_like(t) for t in f["toks"])
            consum_tag = any(is_objectclass_commodity(t) for t in f["toks"])
            if name_tag and not consum_tag:
                sig.append(("SEAL_WHO", "sealing tag is a personal name"))
            elif consum_tag and not name_tag:
                sig.append(("SEAL_WHAT",
                            "sealing bears an object-class commodity logogram"))
            else:
                # bare category sign / *NNN / mixed: resolve by support system.
                # NODULE single-sign/*NNN bulk = the Wa identity/category
                # subsystem (R464): NOT a measured good, but semantics
                # (personal name vs category) are ambiguous, so we use the
                # neutral SEAL_TAG rather than over-claiming SEAL_WHO=person.
                if supl == "nodule":
                    sig.append(("SEAL_TAG",
                                "HT-nodule single-sign/*NNN identity-category tag (WHO system, R464)"))
                elif supl == "roundel":
                    sig.append(("SEAL_WHAT",
                                "roundel object-class sign (WHAT system, R467)"))
                else:
                    sig.append(("SEAL_OTHER",
                                "sealing tag uninterpreted (support not WHO/WHAT-typed)"))

    # ---- ACCOUNT-document administrative genres ----------------------------
    if sc == "ACCOUNT" or (sc in ("OTHER", "LABEL") and f["has_total"]):
        if f["has_kiro"]:
            sig.append(("ARREARS", "carries KI-RO (deficit/owed)"))
        if named_allocation(f):
            sig.append(("NAMED_ALLOC", ">=2 named recipients w/ quantified entries"))
        # MUSTER: VIR personnel present and it is NOT a named-allocation roster
        if f["has_vir"] and not named_allocation(f):
            sig.append(("MUSTER", "VIR personnel headcount, anonymous/non-roster"))
        # LEDGER: the generic quantified account.  A doc qualifies if it is a
        # multi-entry account (>=3 tokens or >=2 lines) carrying numerals AND
        # either a recognised commodity/sign-unit OR >=1 named/heading token --
        # i.e. a structured "head + quantity" account.  (Relaxed from
        # 'has_real_commodity' so name+numeral ledgers whose commodity is the
        # section heading still classify; the R464 numeral guard keeps spurious
        # subscript/star 'numbers' out.)
        ledger_like = (
            f["has_numeral"]
            and (f["n_tok"] >= 3 or f["n_lines"] >= 2)
            and (f["has_real_commodity"] or f["n_pn"] >= 1 or f["n_sign_units"] >= 1)
        )
        if ledger_like:
            sig.append(("LEDGER", "quantified multi-entry account (head+numeral)"))
        # TOTAL_ONLY: a total marker but essentially no other admin content
        if f["has_total"] and not f["has_real_commodity"] and not f["has_numeral"]:
            sig.append(("TOTAL_ONLY", "total-marker with no entries"))
        elif (f["has_total"] and f["n_tok"] <= 3
              and not any(g in ("LEDGER", "NAMED_ALLOC", "ARREARS")
                          for g, _ in sig)):
            sig.append(("TOTAL_ONLY", "short total/summary document"))

    # ---- LABEL / TAG (tiny non-sealing, non-cult label) --------------------
    if sc == "LABEL" and not sig:
        sig.append(("LABEL_TAG", "label support, no admin/cult signature"))
    if sc in ("OTHER",) and not sig and f["n_tok"] <= 2 and not f["has_numeral"]:
        # short opaque non-account, non-cult, non-sealing token(s)
        sig.append(("LABEL_TAG", "short opaque tag on minor support"))

    # ---- nothing matched -> UNCLASSIFIABLE ---------------------------------
    if not sig:
        # account-ish doc with no clean signature, or opaque misc support
        reason = "no strong genre signature"
        if f["has_damage"]:
            reason = "fragmentary/damaged, no clean signature"
        return ("UNCLASSIFIABLE", [], reason)

    # ---- RESOLVE to a primary genre + MIXED tag ----------------------------
    genres_hit = []
    seen = set()
    for g, _ in sig:
        if g not in seen:
            seen.add(g)
            genres_hit.append(g)

    # precedence for the PRIMARY label (most specific / functionally dominant
    # first).  ARREARS and NAMED_ALLOC are the most specific admin functions;
    # LEDGER is the generic account; sealings/cult are support-defined.
    PRECEDENCE = ["ARREARS", "NAMED_ALLOC", "MUSTER", "LEDGER",
                  "SEAL_WHO", "SEAL_WHAT", "SEAL_TAG", "SEAL_OTHER",
                  "LIBATION", "TOTAL_ONLY", "LABEL_TAG"]

    # Define which admin signatures count as INDEPENDENT for MIXED purposes.
    # LEDGER is a superset of NAMED_ALLOC/MUSTER (a named/personnel ledger IS a
    # ledger), so LEDGER+NAMED_ALLOC is NOT 'mixed' -- NAMED_ALLOC just refines.
    # TOTAL_ONLY is subsumed by any richer admin genre.  Genuine MIXED =
    # co-presence of arrears AND (ledger|named_alloc) -- a balance sheet that is
    # both a contribution roster and a deficit list -- or admin + cult/sealing.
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
    # admin + cult co-occurrence (e.g. a libation inscription that ALSO totals)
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
# REPORT
# ===========================================================================
GENRE_ORDER = ["LEDGER", "NAMED_ALLOC", "ARREARS", "MUSTER", "SEAL_WHO",
               "SEAL_TAG", "SEAL_WHAT", "SEAL_OTHER", "LIBATION", "TOTAL_ONLY",
               "LABEL_TAG", "MIXED", "UNCLASSIFIABLE"]
GENRE_DESC = {
    "LEDGER": "quantified multi-entry account (head+numeral; often KU-RO-totalled)",
    "NAMED_ALLOC": ">=2 named recipients each w/ quantified entries (assessment)",
    "ARREARS": "KI-RO deficit / amount-owed list or line",
    "MUSTER": "VIR personnel headcount(s), anonymous workforce census",
    "SEAL_WHO": "nodule sealing: PERSONAL-NAME tag (WHO; R464)",
    "SEAL_TAG": "nodule sealing: single-sign/*NNN identity-category tag (WHO system; R464)",
    "SEAL_WHAT": "roundel/sealing: COMMODITY / object-class sign (WHAT; R467)",
    "SEAL_OTHER": "sealing on a non-WHO/WHAT support, uninterpreted tag",
    "LIBATION": "cult / libation inscription (Z-series / formula token)",
    "TOTAL_ONLY": "total/summary marker with little other content",
    "LABEL_TAG": "tiny non-sealing label/tag on a minor support",
    "MIXED": "satisfies >=2 independent genre signatures",
    "UNCLASSIFIABLE": "empty / fragmentary / single opaque token, no cue",
}


def main():
    with open(CORPUS, encoding="utf-8") as fh:
        raw = json.load(fh)

    feats = {}
    results = {}
    mixed_pairs = Counter()
    for rid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        f = features(rid, rec)
        g, mix, reason = classify(f)
        feats[rid] = f
        results[rid] = (g, mix, reason)
        if g == "MIXED":
            mixed_pairs["+".join(mix)] += 1

    N = len(results)
    L = []
    add = L.append
    BAR = "=" * 78
    SUB = "-" * 78

    add(BAR)
    add("R476 -- WHOLE-CORPUS DOCUMENT-GENRE TYPOLOGY  (integrative synthesis)")
    add(BAR)
    add("")
    add("Corpus: lineara.xyz inscriptions.json  (%d records, dict)." % N)
    add("A transparent, rule-based classifier assigns EVERY inscription one")
    add("functional DOCUMENT-GENRE, synthesising the program's piecemeal function")
    add("findings (KU-RO ledgers, KI-RO arrears, named-allocation rosters, VIR")
    add("musters, KH-roundel/HT-nodule sealings, Z-series libation).  Robust")
    add("DESCRIPTIVE layer only: labels are FUNCTIONAL/structural, built from")
    add("token features + the editors' established control-word readings the")
    add("program USES (KU-RO=total, KI-RO=owed).  NO phonetic decipherment, NO")
    add("substrate-affiliation claim.  A large honest UNCLASSIFIABLE share is")
    add("expected -- we do NOT force-fit fragments into genres.")
    add("")
    add("NUMERAL BUG GUARD (R464): a quantity must be a bare decimal / slash- or")
    add("Aegean-fraction with NO letters and NO '*'.  Subscript digits inside")
    add("syllabograms (the '2' in I-RA2, '3' in KU-PA3-NU) and ASCII digits in")
    add("*NNN sign-ids (*301, *188) are therefore NOT counted as numerals.")
    add("")
    add("SCOPE: this round owns the DOCUMENT-level genre.  The within-line entry")
    add("TEMPLATE (concurrent R478) and the function-word LEXICON (R477) are NOT")
    add("addressed here.")
    add("")

    # ---- GENRE VOCABULARY ---------------------------------------------------
    add(BAR)
    add("GENRE VOCABULARY (and the rule that defines each)")
    add(BAR)
    add("")
    for g in GENRE_ORDER:
        add("  %-15s %s" % (g, GENRE_DESC[g]))
    add("")
    add("CLASSIFIER PRECEDENCE (for the PRIMARY label when several admin")
    add("signatures co-occur): ARREARS > NAMED_ALLOC > MUSTER > LEDGER >")
    add("SEAL_WHO > SEAL_WHAT > SEAL_TAG > SEAL_OTHER > LIBATION > TOTAL_ONLY")
    add("> LABEL_TAG.")
    add("LEDGER is the GENERIC account; NAMED_ALLOC / MUSTER REFINE it (a named")
    add("or personnel ledger is still a ledger, so that is NOT 'mixed').  A doc")
    add("is tagged MIXED only when it carries TWO INDEPENDENT signatures: arrears")
    add("AND a contribution/ledger roster, or an admin signature AND a")
    add("cult/sealing one.")
    add("")

    # ---- OVERALL DISTRIBUTION ----------------------------------------------
    add(BAR)
    add("1.  OVERALL GENRE DISTRIBUTION  (N=%d)" % N)
    add(BAR)
    add("")
    gc = Counter(g for g, _, _ in results.values())
    add("  %-15s %6s %8s   %s" % ("genre", "N", "%", "description"))
    add("  " + "-" * 74)
    for g in GENRE_ORDER:
        n = gc.get(g, 0)
        add("  %-15s %6d %7.1f%%   %s" % (g, n, 100 * n / N, GENRE_DESC[g]))
    add("  " + "-" * 74)
    add("  %-15s %6d %7.1f%%" % ("TOTAL", N, 100.0))
    add("")
    # classifiable vs opaque
    opaque = gc.get("UNCLASSIFIABLE", 0)
    seal_other = gc.get("SEAL_OTHER", 0)
    seal_tag = gc.get("SEAL_TAG", 0)
    classifiable = N - opaque
    add("  FUNCTIONALLY ASSIGNED (a positive genre)   : %d / %d  (%.1f%%)"
        % (classifiable, N, 100 * classifiable / N))
    add("  UNCLASSIFIABLE (empty / fragment / opaque) : %d / %d  (%.1f%%)"
        % (opaque, N, 100 * opaque / N))
    add("")
    add("  HONESTY ON 'CLEAN' vs 'OPAQUE': a positive FUNCTIONAL genre is not the")
    add("  same as a semantically transparent reading.  Two large buckets are")
    add("  functionally assigned (by SUPPORT) but semantically OPEN at the token")
    add("  level:")
    add("    SEAL_TAG  = %d (%.1f%%)  single-sign/*NNN nodule identity-category"
        % (seal_tag, 100 * seal_tag / N))
    add("                tags (WHO system per R464, but name-vs-category unknown)")
    add("    SEAL_OTHER= %d (%.1f%%)  uninterpreted sealing tags on odd supports"
        % (seal_other, 100 * seal_other / N))
    add("  Pooling UNCLASSIFIABLE + SEAL_OTHER, the share with NO functional genre")
    add("  at all is %d (%.1f%%).  Adding the semantically-open SEAL_TAG, the share"
        % (opaque + seal_other, 100 * (opaque + seal_other) / N))
    add("  whose individual TOKEN is not semantically resolved is %d (%.1f%%)."
        % (opaque + seal_other + seal_tag,
           100 * (opaque + seal_other + seal_tag) / N))
    add("")
    add("  NOTE the corpus is DOMINATED by single-tag SEALINGS (886 HT Wa nodules")
    add("  + 150 KH/HT roundels + 12 Wb sealings = ~61% of all records), so the")
    add("  sealing genres are large by construction AND strongly support-keyed;")
    add("  the multi-line ACCOUNT genres (LEDGER/NAMED_ALLOC/ARREARS/MUSTER) live")
    add("  almost entirely on the ~420 tablet/lames/bar supports, where the")
    add("  classifier's real text-discriminating work happens (Section 6).")
    add("")

    # ---- MIXED breakdown ----------------------------------------------------
    add(BAR)
    add("2.  MIXED documents (two independent signatures) -- breakdown")
    add(BAR)
    add("")
    add("  N(MIXED) = %d.  Component pairs:" % gc.get("MIXED", 0))
    for pair, c in mixed_pairs.most_common():
        add("     %-28s %d" % (pair, c))
    add("")
    add("  MIXED examples (id : components):")
    shown = 0
    for rid, (g, mix, reason) in results.items():
        if g == "MIXED" and shown < 20:
            add("     %-14s %s   [%s]" % (rid, "+".join(mix), reason))
            shown += 1
    add("")

    # ---- DISTRIBUTION BY SUPPORT -------------------------------------------
    add(BAR)
    add("3.  GENRE x SUPPORT")
    add(BAR)
    add("")
    sup_genre = defaultdict(Counter)
    sup_tot = Counter()
    for rid, (g, _, _) in results.items():
        s = feats[rid]["support"]
        sup_genre[s][g] += 1
        sup_tot[s] += 1
    for s, _ in sup_tot.most_common():
        gg = sup_genre[s]
        top = ", ".join("%s=%d" % (k, v) for k, v in gg.most_common(5))
        add("  %-28s N=%-4d  %s" % (s, sup_tot[s], top))
    add("")

    # ---- DISTRIBUTION BY SITE ----------------------------------------------
    add(BAR)
    add("4.  GENRE x SITE  (sites with N>=5; smaller sites pooled)")
    add(BAR)
    add("")
    site_genre = defaultdict(Counter)
    site_tot = Counter()
    for rid, (g, _, _) in results.items():
        s = feats[rid]["site"]
        site_genre[s][g] += 1
        site_tot[s] += 1
    big_sites = [s for s, c in site_tot.most_common() if c >= 5]
    for s in big_sites:
        gg = site_genre[s]
        top = ", ".join("%s=%d" % (k, v) for k, v in gg.most_common(6))
        add("  %-20s N=%-4d  %s" % (s, site_tot[s], top))
    small = [s for s, c in site_tot.items() if c < 5]
    small_g = Counter()
    for s in small:
        small_g.update(site_genre[s])
    add("  %-20s N=%-4d  %s"
        % ("(%d small sites)" % len(small), sum(site_tot[s] for s in small),
           ", ".join("%s=%d" % (k, v) for k, v in small_g.most_common(6))))
    add("")
    add("  READING: HT carries the entire economic-account spine (LEDGER /")
    add("  NAMED_ALLOC / ARREARS / MUSTER) PLUS the 858-nodule WHO-sealing")
    add("  archive; Khania is roundel-WHAT-sealing dominant; the libation genre")
    add("  is the pan-Aegean one, spread across many small cult sites (Iouktas,")
    add("  Palaikastro, Knossos, Syme, Thera...).")
    add("")

    # ---- PER-GENRE WITNESS LISTS / EXEMPLARS -------------------------------
    add(BAR)
    add("5.  PER-GENRE EXEMPLARS  (up to 12 ids each; admin genres listed fully")
    add("    where small)")
    add(BAR)
    add("")
    by_genre = defaultdict(list)
    for rid, (g, _, _) in results.items():
        by_genre[g].append(rid)
    for g in GENRE_ORDER:
        ids = by_genre.get(g, [])
        if not ids:
            continue
        cap = 12 if len(ids) > 12 else len(ids)
        extra = "" if len(ids) <= 12 else "  (+%d more)" % (len(ids) - 12)
        add("  %-15s (N=%d): %s%s"
            % (g, len(ids), ", ".join(sorted(ids)[:cap]), extra))
    add("")

    # ---- ACCOUNT-ONLY genre breakdown (the economic spine) -----------------
    add(BAR)
    add("6.  THE ECONOMIC SPINE  (ACCOUNT supports: Tablet / Lames / bar only)")
    add(BAR)
    add("")
    acct_ids = [rid for rid in results if feats[rid]["sclass"] == "ACCOUNT"]
    acct_genre = Counter(results[rid][0] for rid in acct_ids)
    nA = len(acct_ids)
    add("  Account documents: %d.  Genre split AMONG accounts:" % nA)
    for g, c in acct_genre.most_common():
        add("     %-15s %4d  (%.1f%%)" % (g, c, 100 * c / nA))
    add("")
    add("  This is the administratively meaningful denominator: of the %d genuine"
        % nA)
    acct_clear = nA - acct_genre.get("UNCLASSIFIABLE", 0)
    add("  multi-entry ACCOUNT documents, %d (%.1f%%) receive a positive economic"
        % (acct_clear, 100 * acct_clear / nA))
    add("  genre and only %d (%.1f%%) are opaque/fragmentary."
        % (acct_genre.get("UNCLASSIFIABLE", 0),
           100 * acct_genre.get("UNCLASSIFIABLE", 0) / nA))
    add("")

    # ---- SEALING breakdown (WHO vs WHAT) -----------------------------------
    add(BAR)
    add("7.  SEALING SYSTEM  (WHO vs WHAT)  -- Nodule / Roundel / Sealing")
    add(BAR)
    add("")
    seal_ids = [rid for rid in results if feats[rid]["sclass"] == "SEALING"]
    nS = len(seal_ids)
    seal_genre = Counter(results[rid][0] for rid in seal_ids)
    add("  Sealing documents: %d.  Genre split:" % nS)
    for g, c in seal_genre.most_common():
        add("     %-15s %4d  (%.1f%%)" % (g, c, 100 * c / nS))
    add("")
    # WHO/WHAT by support & site, to corroborate R464/R467
    for supp in ("Nodule", "Roundel", "Sealing"):
        sids = [rid for rid in seal_ids if feats[rid]["support"] == supp]
        if not sids:
            continue
        gg = Counter(results[rid][0] for rid in sids)
        add("  %-10s (N=%d): %s" % (supp, len(sids),
            ", ".join("%s=%d" % (k, v) for k, v in gg.most_common())))
    add("")
    # site-level WHO/WHAT
    add("  WHO (SEAL_WHO) vs WHAT (SEAL_WHAT) by site (corroborates R464/R467):")
    who_site = Counter(feats[rid]["site"] for rid in seal_ids
                       if results[rid][0] == "SEAL_WHO")
    what_site = Counter(feats[rid]["site"] for rid in seal_ids
                        if results[rid][0] == "SEAL_WHAT")
    sites_seen = sorted(set(who_site) | set(what_site),
                        key=lambda s: -(who_site.get(s, 0) + what_site.get(s, 0)))
    add("  %-18s %8s %8s" % ("site", "WHO", "WHAT"))
    for s in sites_seen[:8]:
        add("  %-18s %8d %8d" % (s, who_site.get(s, 0), what_site.get(s, 0)))
    add("")

    # ---- SELF-AUDIT / CAVEATS ----------------------------------------------
    add(BAR)
    add("8.  SELF-AUDIT  (artifacts watched, limits stated)")
    add(BAR)
    add("")
    add("  (a) SUPPORT-DRIVEN PRIORS.  The sealing and libation genres are")
    add("      heavily support-determined (a Wa nodule is a WHO-sealing, a")
    add("      Z-series vessel is cult) -- so those buckets partly RE-STATE the")
    add("      support typology rather than discovering genre from text.  This is")
    add("      legitimate (support IS a primary functional cue) but means the")
    add("      classifier's genuine WORK is concentrated on the ACCOUNT supports,")
    add("      where text features do the discriminating (Section 6).")
    add("  (b) NUMERAL PITFALL re-audited (R464): integer detection via")
    add("      isdecimal() on bare tokens + explicit '*' and alpha rejection;")
    add("      no subscript-syllabogram or *NNN sign-id is mis-read as a count.")
    add("  (c) FRAGMENTARY docs are NOT forced: a damaged account with no clean")
    add("      signature is UNCLASSIFIABLE, not back-filled into LEDGER.")
    add("  (d) SEAL_TAG is the honest 'functionally placed, semantically open'")
    add("      bucket: a Wa-nodule single-sign/*NNN tag IS assigned to the WHO/")
    add("      identity sealing SYSTEM (R464) but its token meaning (a personal")
    add("      name vs an abbreviation/category) is left OPEN -- not claimed.")
    add("      SEAL_OTHER (5) is reserved for sealings on supports the R464/R467")
    add("      WHO/WHAT axis does not type.  Section 1 pools these to report the")
    add("      true opaque share both ways.")
    add("  (e) NAMED_ALLOC vs LEDGER is a REFINEMENT, not a partition: every")
    add("      NAMED_ALLOC doc is also a ledger; we surface the more specific")
    add("      label.  The MUSTER/NAMED_ALLOC boundary (VIR-roster vs VIR-census)")
    add("      follows R442/R454: a VIR account with >=2 named quantified")
    add("      recipients is NAMED_ALLOC, otherwise MUSTER.")
    add("  (f) The PN-shape filter is conservative (hyphenated AB-syllabic, >=2")
    add("      units; chancery KU-RO/KI-RO/SA-RA2/A-DU, secure toponyms PA-I-TO/")
    add("      SU-KI-RI-TA/SE-TO-I-JA/I-DA, and libation-formula tokens excluded).")
    add("      It MISSES single-sign names, so SEAL_WHO (name-shaped tag) is a")
    add("      LOWER bound and the single-sign bulk falls to SEAL_TAG -- which")
    add("      R464 showed are CATEGORY tags in the bulk and NAME-shaped only at")
    add("      the archive head (so SEAL_TAG honestly straddles name/category).")
    add("  (g) COMMODITY-vs-NAME guard: a token is read as a commodity only when")
    add("      it is a bare logogram or a '+'/'*' compound; a hyphenated syllabic")
    add("      word that merely STARTS with KU-/NI- (e.g. KU-PA3-NU) is NOT mis-")
    add("      read as the commodity KU/NI -- a bug found and fixed this round.")
    add("")

    # ---- BOTTOM LINE --------------------------------------------------------
    add(BAR)
    add("BOTTOM LINE")
    add(BAR)
    add("")
    led = gc.get("LEDGER", 0)
    na = gc.get("NAMED_ALLOC", 0)
    arr = gc.get("ARREARS", 0)
    mus = gc.get("MUSTER", 0)
    who = gc.get("SEAL_WHO", 0)
    stag = gc.get("SEAL_TAG", 0)
    what = gc.get("SEAL_WHAT", 0)
    soth = gc.get("SEAL_OTHER", 0)
    lib = gc.get("LIBATION", 0)
    tot = gc.get("TOTAL_ONLY", 0)
    lab = gc.get("LABEL_TAG", 0)
    mix = gc.get("MIXED", 0)
    seal_all = who + stag + what + soth
    acct_all = led + na + arr + mus + tot + mix
    add("A transparent rule-based classifier sorts all %d LinA inscriptions into" % N)
    add("12 functional document-genres + an honest UNCLASSIFIABLE bucket.  The")
    add("corpus is overwhelmingly a SEALING + ACCOUNT + CULT system: %d (%.0f%%)"
        % (seal_all, 100 * seal_all / N))
    add("single-tag SEALINGS (WHO-name=%d, identity-category-tag=%d, WHAT-commodity"
        % (who, stag))
    add("=%d, opaque=%d), %d (%.0f%%) economic ACCOUNT documents (LEDGER=%d,"
        % (what, soth, acct_all, 100 * acct_all / N, led))
    add("NAMED_ALLOC=%d, ARREARS=%d, MUSTER=%d, TOTAL_ONLY=%d, MIXED=%d), and"
        % (na, arr, mus, tot, mix))
    add("%d (%.0f%%) CULT/LIBATION inscriptions; %d (%.0f%%) LABEL/TAG and %d"
        % (lib, 100 * lib / N, lab, 100 * lab / N, opaque))
    add("(%.0f%%) UNCLASSIFIABLE (empty/fragmentary).  %.0f%% receive a positive"
        % (100 * opaque / N, 100 * classifiable / N))
    add("FUNCTIONAL genre, but the WHO/WHAT split is heavily SUPPORT-keyed (a Wa")
    add("nodule's function is read off the support, not the token -- R464/R467),")
    add("so the honest semantic-transparency figure is lower: the single-sign")
    add("nodule TAGS (%d) stay name-vs-category-ambiguous, and restricted to the"
        % stag)
    add("~%d genuine multi-entry ACCOUNT tablets -- where text features actually"
        % nA)
    add("discriminate -- the economic typology is %.0f%% clean (%d opaque)."
        % (100 * acct_clear / nA, acct_genre.get("UNCLASSIFIABLE", 0)))
    add("ENTIRELY descriptive -- NO phonetic or affiliation claim.  The synthesis")
    add("shows the program's piecemeal functions cohere into ONE administrative")
    add("system: a palace ECONOMY (HT account spine -- commodity ledgers, named")
    add("assessment rosters, KI-RO arrears, VIR musters) wrapped in two SEALING")
    add("subsystems (HT-nodule WHO/identity / Khania-roundel WHAT/commodity) and a")
    add("pan-Aegean CULT register (Z-series libation).")
    add("")
    add(BAR)
    add("END OF R476 RESULTS")
    add(BAR)

    text = "\n".join(L) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)

    # ---- stdout: full report + machine summary ----
    sys.stdout.write(text)
    sys.stdout.write("\n[WROTE] %s\n" % OUT)
    sys.stdout.write("[SUMMARY] genre counts: %s\n"
                     % dict(sorted(gc.items(), key=lambda kv: -kv[1])))
    sys.stdout.write("[SUMMARY] classifiable=%d/%d (%.1f%%)  unclassifiable=%d (%.1f%%)\n"
                     % (classifiable, N, 100 * classifiable / N, opaque,
                        100 * opaque / N))
    sys.stdout.write("[SUMMARY] account-spine clean=%d/%d (%.1f%%)\n"
                     % (acct_clear, nA, 100 * acct_clear / nA))


if __name__ == "__main__":
    main()
