"""
libation_translator_r78_mixed301.py
====================================

R78 revision of R76's libation translator (libation_translator_r72.py).
Applies the *MIXED-301 rule* recommended in R78 (sign301_decipherment_r77.py,
SECTION 10):

    Treat *301 as a SEMANTICALLY-TAGGED but PHONETICALLY-UNRESOLVED
    morpheme: in the stratum-coloured translator, mark it as
        [MIXED-301]  theonymic-stem (R77: best=JO ~50%, but unresolved)
    rather than dragging the whole inscription to LOW.

Concretely:
  - Any stem / sub-part of a token whose syllabic transliteration contains
    '*301' is now classified:
        stratum = MIXED-301  (was UNKNOWN)
        confidence = MODERATE  (was LOW)
        gloss = "(deity) <syllables>" (semantically a theonymic stem)
  - This propagates to the token-level overall_stratum / overall_conf.
  - Per-inscription confidence is then re-computed by R76's same rule.
  - The full FULL_FORMS entries for the Form-A opener
    (A-TA-I-*301-WA-JA etc.) already read HIGH in R76; those are left as
    HIGH. The MIXED-301 rule changes the CLASSIFICATION of the *301-WA
    sub-part inside the parse and the standalone *301-WA / *301-U / *301-TI
    / *301-DE-KA stems.

The script reproduces R76's classification of every libation-formula
inscription, identifies all *301-bearing inscriptions, applies the MIXED-301
rule, then compares R78 vs R76 (per-inscription HIGH/MOD/LOW counts and
stratum-balance shifts).

Stdlib only. Does not modify R76's source.
"""

import json
import re
import sys
from collections import defaultdict, Counter

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/libation_translator_r78_mixed301_results.txt"

# -----------------------------------------------------------------------------
# R72 STRATIFIED LEXICON / MORPHOLOGY CATALOG (verbatim from R76)
# -----------------------------------------------------------------------------
FULL_FORMS = {
    "JA-SA-SA-RA-ME":  ("LAYER-2", "the Lady, she (Anat. ishasara-ma)",
                        "HIGH", "Catalog C.3 + Glossary T1; R49"),
    "A-SA-SA-RA-ME":   ("LAYER-2", "(O) the Lady, she", "HIGH",
                        "Catalog B.4 (JA-/A- allomorph) + C.3"),
    "JA-SA-SA-RA-MA":  ("LAYER-2", "(O) Lady (Form-A enclitic -MA)",
                        "HIGH", "Catalog B.5 -MA Form-A variant"),
    "SA-SA-RA-ME":     ("LAYER-2", "Lady, she (no prefix)", "HIGH",
                        "Catalog C.3"),
    "A-SA-SA-RA":      ("LAYER-2", "(the) Lady (bare form)", "MODERATE",
                        "Catalog C.3"),
    "I-DA-MA-TE":      ("LAYER-2", "Mother of Ida (to-)",
                        "HIGH", "Glossary T1; I-PREP + DA-MA-TE"),
    "DA-MA-TE":        ("LAYER-2", "Mother-Goddess (proto-Demeter)",
                        "HIGH", "Glossary T1"),

    "A-TA-I-*301-WA-JA": ("MIXED",
                          "this-(deity)-*301-WA, Form-A (-JA)",
                          "HIGH",
                          "F.1 opener slot alpha; A-TA CORE-DEM + I- PREP + *301-WA stem + -JA Form-A"),
    "A-TA-I-*301-WA-E":  ("MIXED",
                          "(of) this-(deity)-*301-WA, Form-B (-E)",
                          "HIGH",
                          "F.1 opener slot alpha; Form-B -E"),
    "TA-NA-I-*301-U-TI-NU": ("MIXED",
                             "that-deity-*301-U-TINU (oblique)", "MODERATE",
                             "Opener alpha variant; TA-NA CORE-DEM + I-PREP + *301-U stem + -TI-NU oblique"),
    "TA-NA-RA-TE-U-TI-NU": ("MIXED",
                            "that-(deity-)R-TE-U-TINU (variant)", "MODERATE",
                            "Opener alpha 2nd-line variant; TA-NA-RA + -TE allative + U-TI-NU"),
    "JA-TA-I-*301-U-JA": ("MIXED",
                          "(O) this-(deity)-*301-U, Form-A -JA",
                          "MODERATE", "Opener alpha (APZa1); JA-DEM-prefix"),
    "A-NA-TI-*301-WA-JA": ("MIXED",
                           "of/at this-*301-WA, Form-A -JA",
                           "MODERATE", "Opener alpha (IOZa8); A-NA-TI- variant"),
    "TA-NA-SU-TE-KE":    ("MIXED",
                          "that-(s.o.)-gave/dedicated (past)",
                          "MODERATE",
                          "Opener alpha variant w/o *301; TA-NA + SU-TE + -KE past (B.7)"),

    "JA-DI-KI-TU":     ("TOPONYM",
                        "(of/at) Mt. Dikte (sacral -TU oblique)",
                        "HIGH",
                        "Glossary T1 DI-KI-TE Mt.Dikte (R61 -NTHE); JA- prefix; -TU rare oblique"),
    "A-DI-KI-TE":      ("TOPONYM", "(of) Mt. Dikte", "HIGH",
                        "Glossary T1; A- variant"),
    "A-DI-KI-TE-TE":   ("MIXED",
                        "(at) Mt. Dikte + allative -TE doubled (Form-B beta)",
                        "MODERATE",
                        "TOPONYM stem + CORE -TE allative (B.1 T2-LOOSE)"),
    "A-DI-KI-TE-SI":   ("MIXED",
                        "(for) Mt. Dikte + pertinentive -SI",
                        "HIGH",
                        "TOPONYM stem + CORE -SI Pertinentive STRICT-PASS"),
    "JA-DI-KI-TE-TE-DU-PU2-RE": ("MIXED",
                                  "(at) Mt. Dikte-DU-PU2-RE (full epithet)",
                                  "MODERATE",
                                  "TOPONYM + -TE allative + DU-PU2-RE Tyrsenian-areal (Layer-1)"),
    "JA-DI-KI-TE-TE-*307-PU2-RE": ("MIXED",
                                    "(at) Mt. Dikte-*307-PU2-RE (full epithet)",
                                    "LOW",
                                    "TOPONYM + -TE + *307 logogram + PU2-RE Layer-1"),

    "U-NA-KA-NA-SI":   ("MIXED",
                        "dedicated-for-KA-NA (Form-A predicate; deverbal nom.)",
                        "HIGH",
                        "F.1 + R35 verb_paradigm_full.py: U- CORE-PREFIX + KA-NA deverbal-nominal + -SI Pertinentive STRICT-PASS"),
    "U-NA-KA-NA-TI":   ("MIXED",
                        "(located) at KA-NA (Form-B predicate)",
                        "HIGH",
                        "U- CORE-PREFIX + KA-NA stem + -TI Locative STRICT-PASS"),
    "U-NA-RU-KA-NA-SI": ("MIXED",
                         "dedicated-for-KA-NA (with -RU- aspect/voice infix)",
                         "MODERATE",
                         "Predicate delta variant; U-NA-RU- prefix extension"),
    "U-NA-RU-KA-NA-TI": ("MIXED",
                         "(located) at KA-NA + -RU- + Form-B -TI",
                         "MODERATE", "Predicate delta Form-B variant (PKZa11)"),
    "U-NA-RU-KA-JA-SI": ("MIXED",
                         "dedicated (variant w/ -JA- infix)", "LOW",
                         "Predicate delta variant (PKZa12); morphology uncertain"),
    "U-NA-KA-NA":       ("MIXED",
                         "dedicated-for-KA-NA (bare predicate, no case)",
                         "MODERATE", "Predicate delta (TLZa1); see U-NA-KA-NA-SI"),
    "SE-KA-NA-SI":      ("MIXED",
                         "(s.o.) dedicated-for-KA-NA (SE- variant prefix)",
                         "MODERATE", "Predicate delta (SYZa3); SE- prefix"),
    "JA-SA-U-NA-KA-NA-SI": ("MIXED",
                            "(O) JA-SA (Lady?) + dedicated-for-KA-NA",
                            "LOW", "Predicate delta fusion (PKZa8)"),
    "U-NA-KA-NA-SI-OLE":  ("MIXED",
                            "dedicated-for-KA-NA + OLE (oil logogram)",
                            "MODERATE",
                            "Predicate + OLE commodity ideogram (SYZa2)"),

    "I-PI-NA-MA":      ("MIXED",
                        "in PI-NA (Form-A enclitic -MA)",
                        "MODERATE",
                        "I- PREP CORE + PI-NA stem opaque + -MA Form-A enclitic"),
    "I-PI-NA-MI-NA":   ("MIXED",
                        "in PI-NA (Form-B enclitic -MI-NA)",
                        "MODERATE",
                        "I- PREP CORE + PI-NA + -MI-NA Form-B enclitic"),
    "I-PI-NA-MI":      ("MIXED",
                        "in PI-NA (variant -MI; possible 1sg-poss)",
                        "LOW", "Hapax ending"),
    "SI-RU-TE":        ("CORE",
                        "(to) SIRU (generic ritual place + allative -TE)",
                        "MODERATE",
                        "SI-RU recurs across 5 sites; -TE allative T2-LOOSE"),
    "SI-RU":           ("CORE",
                        "(at/to) SIRU (bare; cf. SI-RU-TE)", "MODERATE",
                        "SI-RU stem"),

    # *** R78 MIXED-301 RULE ***
    # Bare-form *301-WA was UNKNOWN/LOW in R76; under R78 it is a
    # SEMANTICALLY-TAGGED theonymic stem (phonetic value uncertain).
    "*301-WA":         ("MIXED-301",
                        "(deity)-WA (theonymic stem; *301 phonetic value uncertain)",
                        "MODERATE",
                        "R78 MIXED-301 rule (sign301_decipherment_r77.py SEC.10); D.4 *301 A-only sign"),

    "TU-RU-SA":        ("LAYER-1",
                        "(s.o.) gave (~ Etr. turuce)", "MODERATE",
                        "Catalog B.7 + Glossary T3; KOZa1 closer"),

    "PU2-RE":          ("LAYER-1",
                        "(holy?) PU2-RE (Etr. fler 'offering'?)", "LOW",
                        "Glossary T4: PA-RE/PU-RE ~ Etr. fler"),
    "DU-PU2-RE":       ("LAYER-1",
                        "DU-(holy)-PU2-RE compound epithet", "LOW",
                        "Layer-1 ritual compound; cf. PA-RE/Etr. fler"),

    "SE-TO-I-JA":      ("TOPONYM", "Seteia/Sitia", "HIGH",
                        "Glossary T1; -JA semi-diagnostic Pre-Greek suffix (R61)"),
    "I-DA":            ("TOPONYM", "Mt. Ida", "HIGH",
                        "Glossary T1"),
    "I-DA-A":          ("TOPONYM", "(of) Mt. Ida (with case -A)", "MODERATE",
                        "Toponym + -A case suffix"),
    "I-DA-MI":         ("MIXED", "(of) Mt. Ida + -MI 1sg/poss?",
                        "LOW", "Toponym + -MI hapax suffix (SYZa1)"),

    "VIN":             ("CORE", "WINE (ideogram)", "HIGH",
                        "Linear A logogram VIN (Corazza et al. 2020)"),
    "OLE":             ("CORE", "OIL (ideogram)", "HIGH",
                        "Linear A logogram OLE"),
    "OLIV":            ("CORE", "OLIVES (ideogram)", "HIGH",
                        "Linear A logogram OLIV"),
    "AROM":            ("CORE", "AROMATICS (ideogram)", "HIGH",
                        "Linear A logogram AROM"),
    "GRA":             ("CORE", "GRAIN (ideogram)", "HIGH",
                        "Linear A logogram GRA"),
}

PREFIXES = {
    "A-TA-":   ("CORE",    "DEM 'this'",                  "HIGH",   "B.6 demonstrative; Etr. ita"),
    "TA-NA-":  ("CORE",    "DEM 'that'",                  "HIGH",   "B.6 demonstrative variant"),
    "JA-":     ("MIXED",   "ART/VOC prefix on theonym",   "HIGH",   "B.4 + B.8"),
    "A-":      ("MIXED",   "ART variant",                 "HIGH",   "B.4 allomorph of JA-"),
    "I-":      ("CORE",    "PREP 'in/to'",                "HIGH",   "B.8 + I-DA-MA-TE evidence"),
    "U-":      ("CORE",    "verbal/directional prefix",   "MODERATE","B.8"),
    "U-NA-":   ("CORE",    "ritual/verbal prefix",        "MODERATE","B.8"),
    "SE-":     ("CORE",    "derivational prefix",         "MODERATE","B.8"),
    "MI-":     ("CORE",    "derivational/dim. prefix",    "LOW",    "B.8 speculative"),
}

PREFIX_ORDER = ["U-NA-", "A-TA-", "TA-NA-", "JA-", "I-", "U-", "SE-", "MI-", "A-"]

SUFFIXES = {
    "-SI":    ("CORE",  "Pertinentive 'for/of'",   "HIGH",     "B.1 STRICT-PASS"),
    "-TI":    ("CORE",  "Locative 'at/in'",        "HIGH",     "B.1 STRICT-PASS"),
    "-NA":    ("CORE",  "Pertinentive II 'of'",    "HIGH",     "B.1 STRICT-PASS"),
    "-TE":    ("CORE",  "Allative 'to/toward'",    "MODERATE", "B.1 STRICT-FAIL (T2 LOOSE only)"),
    "-RE":    ("CORE",  "Dat/Gen II 'to/of'",      "MODERATE", "B.1 STRICT-FAIL"),
    "-ME":    ("LAYER-2","3sg encl. 'she' (theonym)", "HIGH",  "B.5 + JA-SA-SA-RA-ME"),
    "-MA":    ("LAYER-2","3sg encl. variant (Form-A)", "HIGH", "B.5 Form-A pair"),
    "-MI":    ("CORE",  "1sg pron. (Tyrsenian)",   "MODERATE", "Etr. mi (KNZf31 KA-NI-JA-MI)"),
    "-JA":    ("CORE",  "Form-A case",             "HIGH",     "B.2 Form-A opener"),
    "-E":     ("CORE",  "Form-B case",             "HIGH",     "B.2 Form-B opener"),
    "-KE":    ("LAYER-1","past-tense '-ed' (Etr -ce)","LOW",   "B.7 T4 single firm cognate"),
    "-NU":    ("CORE",  "personnel/clan nominaliser", "MODERATE", "B.8"),
    "-NE":    ("CORE",  "definite/nominaliser",    "MODERATE", "B.8 T3"),
    "-NI":    ("CORE",  "place/loc.-fossil",       "MODERATE", "B.8"),
    "-I":     ("CORE",  "fossilised locative",     "MODERATE", "B.8 cf. PA-I-TO"),
    "-RO":    ("CORE",  "nominaliser",             "MODERATE", "B.8"),
    "-RU":    ("CORE",  "nominaliser",             "MODERATE", "B.8"),
    "-RA":    ("CORE",  "stem extension",          "MODERATE", "B.8"),
}

SUFFIX_ORDER = ["-MI-NA", "-U-TI-NU", "-U-JA", "-U-TI", "-TE-TE",
                "-SI", "-TI", "-NA", "-TE", "-RE",
                "-ME", "-MA", "-MI", "-JA", "-E", "-KE", "-NU",
                "-NE", "-NI", "-I", "-RO", "-RU", "-RA"]

SUFFIXES["-MI-NA"] = ("MIXED", "3sg encl. Form-B compound", "MODERATE",
                      "B.5 Form-B variant")
SUFFIXES["-U-TI-NU"] = ("MIXED", "oblique-(of)-TINU (compound case)",
                        "LOW", "Opener alpha 2nd-line ending")
SUFFIXES["-U-JA"] = ("MIXED", "Form-A -U-JA compound", "LOW",
                     "Opener alpha APZa1 ending")
SUFFIXES["-U-TI"] = ("CORE", "U-prefix + -TI Locative", "MODERATE",
                     "Compound morpheme")
SUFFIXES["-TE-TE"] = ("CORE", "Allative doubled (Form-B beta)", "MODERATE",
                      "B.1 + PKZa11 evidence")

# *** R78 MIXED-301 RULE: STEMS now upgrade bare *301 stems ***
STEMS = {
    "*301-WA":   ("MIXED-301",
                  "(deity)-WA (theonymic stem; phonetic value uncertain)",
                  "MODERATE",
                  "R78 MIXED-301 rule; D.4 A-only sign 290+ tokens"),
    "*301-U":    ("MIXED-301",
                  "(deity)-U (theonymic stem variant)",
                  "MODERATE",
                  "R78 MIXED-301 rule; D.4"),
    "*301-TI":   ("MIXED-301", "(deity)-TI (theonymic stem)",
                  "MODERATE", "R78 MIXED-301 rule; D.4"),
    "*301-DE-KA": ("MIXED-301",
                  "(deity)-DE-KA (Zakros local theonymic variant)",
                  "MODERATE", "R78 MIXED-301 rule; D.4 + Zakros local form"),
    "DI-KI":     ("TOPONYM", "Mt. Dikte (stem)", "HIGH", "Glossary T1"),
    "SA-SA-RA":  ("LAYER-2", "Lady (stem)", "HIGH", "C.3"),
    "KA-NA":     ("CORE",    "the offering / rite (deverbal-nom)", "MODERATE",
                  "Glossary T3 KA-NA + R35 verb_paradigm_full.py"),
    "PI-NA":     ("UNKNOWN", "PI-NA (ritual place/term, opaque)", "LOW",
                  "Hapax-stem; 5 sites"),
    "SI-RU":     ("CORE",    "SIRU (generic ritual place)", "MODERATE",
                  "SI-RU recurs across 5 sites; opaque"),
    "DI-KI-TE":  ("TOPONYM", "Mt. Dikte (full toponym stem)", "HIGH",
                  "Glossary T1; -TE allative suffixed"),
    "I-DA":      ("TOPONYM", "Mt. Ida", "HIGH", "Glossary T1"),
}

# Force UTF-8 output
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

# -----------------------------------------------------------------------------
# Token analysis (R76 logic + MIXED-301 rule for *301 substrings)
# -----------------------------------------------------------------------------
def normalise(text):
    return (text.replace("₂", "2").replace("₃", "3"))

def strip_dividers(text):
    return text.replace("\U00010101", " ").replace("\U0001076b", " ").replace("/", " ").replace("\n", " ")

def tokenise(text):
    text = normalise(strip_dividers(text))
    toks = [t.strip() for t in re.split(r"\s+", text) if t.strip()]
    return toks

FRACTION_CHARS = set("¼½¾¹²³"
                     "⁴⁵⁶⁷⁸⁹"
                     "₀₁₂₃₄₅"
                     "₆₇₈₉⁄")
def looks_numeric(tok):
    if re.fullmatch(r"\d+([.,]\d+)?", tok):
        return True
    if tok and all(ch.isdigit() or ch in FRACTION_CHARS for ch in tok):
        return True
    return False

def parse_token(tok, use_mixed301=True):
    """Decompose a token into stratified sub-parts.

    use_mixed301: if True (R78), tag any sub-part containing *301 as
    MIXED-301 / MODERATE; if False (R76 baseline), leave as UNKNOWN / LOW.
    """
    raw = tok
    n = normalise(tok)
    if n.startswith("-"):
        n = n[1:]
    if n.endswith("-"):
        n = n[:-1]

    # 1. Full-form match
    if n in FULL_FORMS:
        stratum, gloss, conf, rule = FULL_FORMS[n]
        # Special handling: if use_mixed301=False (R76 baseline) we have to
        # demote the R78-only entry *301-WA back to its R76 form.
        if not use_mixed301 and n == "*301-WA":
            stratum, gloss, conf, rule = ("UNKNOWN",
                "*301-WA (theonymic head; *301 phonetic value unrecovered)",
                "LOW", "D.4 A-only sign *301 (290+ tokens, prob. /jo/ T4)")
        return {
            "token": raw, "norm": n,
            "parts": [(n, stratum, gloss, conf, rule)],
            "overall_stratum": stratum,
            "overall_conf": conf,
            "matched": True,
        }

    if looks_numeric(n):
        return {
            "token": raw, "norm": n,
            "parts": [(n, "CORE", "numeral", "HIGH",
                       "C.6 decimal/sexagesimal verified")],
            "overall_stratum": "CORE",
            "overall_conf": "HIGH",
            "matched": True,
        }

    if "-" not in n and n.isupper() and len(n) >= 3 and not n.startswith("*"):
        if n in FULL_FORMS:
            stratum, gloss, conf, rule = FULL_FORMS[n]
            return {"token": raw, "norm": n,
                    "parts": [(n, stratum, gloss, conf, rule)],
                    "overall_stratum": stratum,
                    "overall_conf": conf, "matched": True}
        return {"token": raw, "norm": n,
                "parts": [(n, "UNKNOWN", f"logogram {n}", "LOW",
                           "Unrecognised ideogram")],
                "overall_stratum": "UNKNOWN",
                "overall_conf": "LOW", "matched": False}

    # 2. Decompose: prefix(es) + middle + suffix(es)
    middle = n
    matched_prefix = None
    for pfx in PREFIX_ORDER:
        if middle.startswith(pfx) and len(middle) > len(pfx):
            matched_prefix = pfx
            middle = middle[len(pfx):]
            break

    matched_suffix = None
    for sfx in SUFFIX_ORDER:
        s = sfx
        if middle.endswith(s) and len(middle) > len(s):
            matched_suffix = sfx
            middle = middle[:-len(s)]
            break

    parts = []
    saw_match = False

    if matched_prefix:
        stratum, gloss, conf, rule = PREFIXES[matched_prefix]
        parts.append((matched_prefix, stratum, gloss, conf, rule))
        saw_match = True

    if middle in STEMS:
        stratum, gloss, conf, rule = STEMS[middle]
        if not use_mixed301 and "*301" in middle:
            stratum, gloss, conf, rule = ("UNKNOWN",
                f"opaque stem (contains A-only sign)",
                "LOW", "D.4 A-only sign")
        parts.append((middle, stratum, gloss, conf, rule))
        saw_match = True
    elif middle:
        if re.search(r"\*\d{3}", middle):
            # *** R78 MIXED-301 RULE ***
            if use_mixed301 and "*301" in middle:
                parts.append((middle, "MIXED-301",
                              f"(deity-stem) {middle}",
                              "MODERATE",
                              "R78 MIXED-301 rule: theonymic stem; D.4 A-only sign"))
                saw_match = True
            else:
                parts.append((middle, "UNKNOWN",
                              f"opaque stem (contains A-only sign)",
                              "LOW", "D.4 A-only sign"))
        elif len(middle) >= 2:
            parts.append((middle, "UNKNOWN", f"opaque stem", "LOW",
                          "stem not catalogued"))

    if matched_suffix:
        stratum, gloss, conf, rule = SUFFIXES[matched_suffix]
        parts.append((matched_suffix, stratum, gloss, conf, rule))
        saw_match = True

    if not parts:
        parts.append((n, "UNKNOWN", "uncatalogued", "LOW", "-"))

    # Aggregate stratum
    priority = {"LAYER-2": 5, "LAYER-1": 4, "TOPONYM": 3, "CORE": 2,
                "MIXED-301": 1.5, "MIXED": 1, "UNKNOWN": 0}
    stratum_counts = Counter(p[1] for p in parts)
    distinct_strata = {s for s in stratum_counts if s not in ("UNKNOWN", "MIXED")}
    # If multiple distinct non-UNKNOWN strata, label as MIXED (but preserve MIXED-301 if it's the only)
    if len(distinct_strata) > 1:
        # Special: if MIXED-301 is one of them, still compose as MIXED
        # because the *301-WA element is mixed with CORE prefixes/suffixes.
        overall_stratum = "MIXED"
    elif distinct_strata:
        overall_stratum = sorted(distinct_strata, key=priority.get, reverse=True)[0]
    else:
        overall_stratum = "UNKNOWN"

    # Aggregate confidence
    conf_counts = Counter(p[3] for p in parts)
    if not saw_match:
        overall_conf = "LOW"
    elif "LOW" in conf_counts:
        overall_conf = "LOW"
    elif "MODERATE" in conf_counts:
        overall_conf = "MODERATE"
    elif "HIGH" in conf_counts and all(c == "HIGH" for c in conf_counts):
        if "UNKNOWN" in stratum_counts:
            overall_conf = "MODERATE"
        else:
            overall_conf = "HIGH"
    else:
        overall_conf = "MODERATE"

    return {"token": raw, "norm": n,
            "parts": parts,
            "overall_stratum": overall_stratum,
            "overall_conf": overall_conf,
            "matched": saw_match}

# -----------------------------------------------------------------------------
# Filter inscriptions.json to libation-formula set (verbatim from R76)
# -----------------------------------------------------------------------------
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

def is_libation_formula(insc):
    words = insc.get("transliteratedWords", [])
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

def split_words(insc):
    words = insc.get("transliteratedWords") or []
    out = []
    for w in words:
        if not w:
            continue
        if w == "\n":
            out.append("\n")
            continue
        if w.strip() in ("\U00010101", "\U0001076b", "/"):
            continue
        sub = re.split(r"[\U00010101\U0001076b\s/]+", w)
        for s in sub:
            if s and s.strip():
                out.append(s.strip())
    return out

def translate_inscription(name, insc, use_mixed301=True):
    site = insc.get("site", "")
    support = insc.get("support", "")
    context = insc.get("context", "")
    findspot = insc.get("findspot", "")
    tokens = split_words(insc)
    parsed = []
    for tok in tokens:
        if tok == "\n":
            continue
        if tok in ("\U00010101", "\U0001076b", "/"):
            continue
        parsed.append(parse_token(tok, use_mixed301=use_mixed301))

    strat_counter = Counter()
    conf_counter = Counter()
    for p in parsed:
        strat_counter[p["overall_stratum"]] += 1
        conf_counter[p["overall_conf"]] += 1

    n_tok = max(1, len(parsed))
    pct_high = conf_counter["HIGH"] / n_tok
    pct_mod = conf_counter["MODERATE"] / n_tok
    pct_low = conf_counter["LOW"] / n_tok
    pct_catalogued = sum(1 for p in parsed if p["matched"]) / n_tok

    if pct_high >= 0.5 and pct_catalogued >= 0.6:
        inscription_conf = "HIGH"
    elif (pct_high + pct_mod) >= 0.5 and pct_catalogued >= 0.5:
        inscription_conf = "MODERATE"
    else:
        inscription_conf = "LOW"

    has_301 = any("*301" in p["norm"] for p in parsed)

    return {
        "name": name,
        "site": site, "support": support, "context": context, "findspot": findspot,
        "tokens": tokens, "parsed": parsed,
        "strat_counter": strat_counter,
        "conf_counter": conf_counter,
        "pct_high": pct_high, "pct_catalogued": pct_catalogued,
        "inscription_conf": inscription_conf,
        "n_tok": len(parsed),
        "has_301": has_301,
    }

# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
def fmt_stratum_label(s):
    table = {
        "CORE": "[CORE]",
        "LAYER-1": "[LAYER-1]",
        "LAYER-2": "[LAYER-2]",
        "TOPONYM": "[TOPONYM]",
        "MIXED": "[MIXED]",
        "MIXED-301": "[MIXED-301]",
        "UNKNOWN": "[?]",
    }
    return table.get(s, f"[{s}]")

def build_translation_line(rep):
    fragments = []
    for p in rep["parsed"]:
        s = p["overall_stratum"]
        if s == "UNKNOWN":
            fragments.append(f"[?]{p['norm']}")
            continue
        if len(p["parts"]) == 1:
            g = p["parts"][0][2]
        else:
            sub_gl = [pt[2] for pt in p["parts"]]
            g = " + ".join(sub_gl)
        fragments.append(f"{fmt_stratum_label(s)} {g}")
    return "  |  ".join(fragments)

def render_inscription(rep, out, label="R78"):
    out.append("")
    out.append("=" * 78)
    out.append(f"  [{label}] {rep['name']}   ({rep['site']} | {rep['support']}"
               + (f" | {rep['context']}" if rep["context"] else "") + ")")
    out.append("=" * 78)
    text_line = []
    for tok in rep["tokens"]:
        if tok == "\n":
            text_line.append("/")
        else:
            text_line.append(tok)
    out.append("  Translit: " + " ".join(text_line))
    out.append("")
    out.append("  Token-by-token parse:")
    for p in rep["parsed"]:
        strat = fmt_stratum_label(p["overall_stratum"])
        out.append(f"    {p['token']:<25} {strat:<13} -> conf={p['overall_conf']}")
        for (sub, sub_strat, gloss, conf, rule) in p["parts"]:
            out.append(f"        {sub:<22} {fmt_stratum_label(sub_strat):<13}"
                       f" {conf:<8}  {gloss}")
    out.append("")
    out.append("  Stratum-coloured translation:")
    out.append("    " + build_translation_line(rep))
    out.append("")
    out.append(f"  Stratum balance ({rep['n_tok']} tokens):")
    for s in ("CORE", "LAYER-1", "LAYER-2", "TOPONYM", "MIXED", "MIXED-301", "UNKNOWN"):
        c = rep["strat_counter"].get(s, 0)
        if c:
            pct = 100 * c / max(1, rep["n_tok"])
            out.append(f"    {fmt_stratum_label(s):<12}  {c:>3}  ({pct:5.1f}%)")
    out.append(f"  Confidence: HIGH={rep['conf_counter']['HIGH']}, "
               f"MODERATE={rep['conf_counter']['MODERATE']}, "
               f"LOW={rep['conf_counter']['LOW']}")
    out.append(f"  Catalogued: {100*rep['pct_catalogued']:.0f}% of tokens")
    out.append(f"  Overall inscription confidence: {rep['inscription_conf']}")


def main():
    with open(CORPUS, "r", encoding="utf-8") as f:
        data = json.load(f)

    libation = {n: i for n, i in data.items() if is_libation_formula(i)}

    # R76 baseline (reproduced)
    reports_r76 = []
    for name in sorted(libation):
        rep = translate_inscription(name, libation[name], use_mixed301=False)
        reports_r76.append(rep)
    # R78 with MIXED-301
    reports_r78 = []
    for name in sorted(libation):
        rep = translate_inscription(name, libation[name], use_mixed301=True)
        reports_r78.append(rep)

    out = []
    out.append("=" * 78)
    out.append("LIBATION-FORMULA TRANSLATOR  R78  (MIXED-301 rule applied)")
    out.append("=" * 78)
    out.append("")
    out.append("Rule applied: R77 (sign301_decipherment_r77.py SEC.10) recommends")
    out.append("treating *301 as a SEMANTICALLY-TAGGED THEONYMIC STEM (phonetic")
    out.append("value uncertain), tagged [MIXED-301] / MODERATE rather than")
    out.append("[?] / LOW. Inscriptions whose only un-catalogued / LOW element")
    out.append("is a *301-bearing token may now upgrade in overall confidence.")
    out.append("")
    out.append("R76 baseline (libation_translator_r72.py) per-inscription:")
    by_r76 = Counter(r["inscription_conf"] for r in reports_r76)
    out.append(f"   HIGH      {by_r76['HIGH']:>3} / {len(reports_r76)}")
    out.append(f"   MODERATE  {by_r76['MODERATE']:>3} / {len(reports_r76)}")
    out.append(f"   LOW       {by_r76['LOW']:>3} / {len(reports_r76)}")
    out.append("")
    out.append("R78 (MIXED-301 rule) per-inscription:")
    by_r78 = Counter(r["inscription_conf"] for r in reports_r78)
    out.append(f"   HIGH      {by_r78['HIGH']:>3} / {len(reports_r78)}")
    out.append(f"   MODERATE  {by_r78['MODERATE']:>3} / {len(reports_r78)}")
    out.append(f"   LOW       {by_r78['LOW']:>3} / {len(reports_r78)}")
    out.append("")

    # Identify A301-bearing inscriptions and per-inscription transitions
    name_to_r76 = {r["name"]: r for r in reports_r76}
    name_to_r78 = {r["name"]: r for r in reports_r78}

    a301_inscs = [n for n in sorted(libation) if name_to_r76[n]["has_301"]]
    out.append("=" * 78)
    out.append("PART 1.  PER-INSCRIPTION TRANSITION TABLE (R76 -> R78)")
    out.append("=" * 78)
    out.append(f"  Inscriptions containing *301: {len(a301_inscs)}")
    out.append("")
    out.append(f"  {'Name':<10}  {'Site':<14}  has*301  R76->R78  change")
    out.append("  " + "-" * 70)
    upgrades = []
    downgrades = []
    same = []
    rank = {"LOW": 0, "MODERATE": 1, "HIGH": 2}
    for name in sorted(libation):
        r76 = name_to_r76[name]
        r78 = name_to_r78[name]
        has_301 = "yes" if r76["has_301"] else "no"
        change = ""
        delta = rank[r78["inscription_conf"]] - rank[r76["inscription_conf"]]
        if delta > 0:
            change = "UPGRADE"
            upgrades.append(name)
        elif delta < 0:
            change = "DOWNGRADE"
            downgrades.append(name)
        else:
            same.append(name)
        out.append(f"  {name:<10}  {r76['site'][:14]:<14}  {has_301:<7}  "
                   f"{r76['inscription_conf']:<5} -> {r78['inscription_conf']:<5}  {change}")
    out.append("")
    out.append(f"  Total inscriptions:  {len(reports_r76)}")
    out.append(f"  Upgrades (R76->R78): {len(upgrades)}  {upgrades}")
    out.append(f"  Downgrades:          {len(downgrades)}")
    out.append(f"  Unchanged:           {len(same)}")
    out.append("")

    # Targeted re-renderings
    TARGETS = ["IOZa2", "KOZa1", "SYZa1"]
    # Plus any additional A301 upgrades
    for up in upgrades:
        if up not in TARGETS:
            TARGETS.append(up)

    out.append("=" * 78)
    out.append("PART 2.  TARGETED RE-RENDERINGS (R78 vs R76)")
    out.append("=" * 78)
    for tgt in TARGETS:
        out.append("")
        out.append("#" * 78)
        out.append(f"# TARGET: {tgt}")
        out.append("#" * 78)
        if tgt not in name_to_r76:
            out.append(f"  (Not in libation corpus.)")
            continue
        # R76
        render_inscription(name_to_r76[tgt], out, label="R76")
        # R78
        render_inscription(name_to_r78[tgt], out, label="R78")
        out.append("")
        out.append(f"  *** TRANSITION: R76={name_to_r76[tgt]['inscription_conf']} "
                   f"-> R78={name_to_r78[tgt]['inscription_conf']} ***")
        out.append("")

    # Aggregate stratum-balance shift
    out.append("=" * 78)
    out.append("PART 3.  AGGREGATE STRATUM-BALANCE SHIFT (R76 -> R78)")
    out.append("=" * 78)
    out.append("")

    def aggregate(reports):
        ts, tc, ttok = Counter(), Counter(), 0
        cat = 0
        for r in reports:
            ts.update(r["strat_counter"])
            tc.update(r["conf_counter"])
            ttok += r["n_tok"]
            cat += sum(1 for p in r["parsed"] if p["matched"])
        return ts, tc, ttok, cat

    s76, c76, t76, k76 = aggregate(reports_r76)
    s78, c78, t78, k78 = aggregate(reports_r78)

    out.append(f"Total tokens (both): {t78}  (catalogued R76={k76}, R78={k78})")
    out.append("")
    out.append("Stratum distribution shift (token counts; pct of total):")
    out.append(f"  {'Stratum':<14} {'R76':>6} {'%R76':>7} {'R78':>6} {'%R78':>7} {'delta':>7}")
    for s in ("CORE", "LAYER-1", "LAYER-2", "TOPONYM", "MIXED", "MIXED-301", "UNKNOWN"):
        a = s76.get(s, 0)
        b = s78.get(s, 0)
        pa = 100 * a / max(1, t76)
        pb = 100 * b / max(1, t78)
        out.append(f"  {fmt_stratum_label(s):<14} {a:>6} {pa:>6.1f}% {b:>6} {pb:>6.1f}%  {b-a:+d}")
    out.append("")
    out.append("Per-token confidence shift:")
    out.append(f"  {'Conf':<8} {'R76':>6} {'%R76':>7} {'R78':>6} {'%R78':>7} {'delta':>7}")
    for c in ("HIGH", "MODERATE", "LOW"):
        a = c76.get(c, 0)
        b = c78.get(c, 0)
        pa = 100 * a / max(1, t76)
        pb = 100 * b / max(1, t78)
        out.append(f"  {c:<8} {a:>6} {pa:>6.1f}% {b:>6} {pb:>6.1f}%  {b-a:+d}")
    out.append("")
    out.append("Per-INSCRIPTION confidence shift:")
    out.append(f"  {'Conf':<8} {'R76':>6} {'R78':>6} {'delta':>7}")
    for c in ("HIGH", "MODERATE", "LOW"):
        a = by_r76.get(c, 0)
        b = by_r78.get(c, 0)
        out.append(f"  {c:<8} {a:>6} {b:>6}  {b-a:+d}")
    out.append("")

    # Honest verdict
    pct_high_r76 = 100 * by_r76["HIGH"] / max(1, len(reports_r76))
    pct_high_r78 = 100 * by_r78["HIGH"] / max(1, len(reports_r78))
    out.append("=" * 78)
    out.append("PART 4.  HONEST VERDICT")
    out.append("=" * 78)
    out.append("")
    out.append(f"  R76 baseline HIGH-confidence fraction:  {pct_high_r76:.1f}% "
               f"({by_r76['HIGH']}/{len(reports_r76)})")
    out.append(f"  R78 (MIXED-301) HIGH-confidence fraction: {pct_high_r78:.1f}% "
               f"({by_r78['HIGH']}/{len(reports_r78)})")
    out.append(f"  Net gain: {by_r78['HIGH']-by_r76['HIGH']:+d} HIGH inscriptions")
    out.append("")
    out.append("  Inscriptions UPGRADED under MIXED-301 rule:")
    for up in upgrades:
        out.append(f"    - {up}: {name_to_r76[up]['inscription_conf']} -> "
                   f"{name_to_r78[up]['inscription_conf']}  "
                   f"(*301 present: {name_to_r76[up]['has_301']})")
    out.append("")
    out.append("  Interpretation:")
    out.append("  The MIXED-301 rule recognises that *301 sits in a known")
    out.append("  theonymic slot (after I- PREP, before -WA / -U / -TI), so it")
    out.append("  carries semantic information even when its phonetic value")
    out.append("  remains unresolved. But its impact is SMALLER than R78's")
    out.append("  recommendation suggested:")
    out.append("")
    out.append("  R78 (SEC.10) flagged IOZa2 / KOZa1 / SYZa1 for HIGH-upgrade,")
    out.append("  but only IOZa2 was ALREADY HIGH (the full-form A-TA-I-*301-WA-JA")
    out.append("  was already pre-catalogued MIXED/HIGH in R76). KOZa1's MODERATE")
    out.append("  rating comes from non-*301 blockers (DU-*314-RE, TU-RU-SA, SI-RU-TE)")
    out.append("  and SYZa1's LOW rating comes from non-*301 blockers (I-DA-MI hapax,")
    out.append("  isolated JA). The MIXED-301 rule therefore does NOT lift them.")
    out.append("")
    out.append("  The REAL net effect is on inscriptions where a BARE *301 token")
    out.append("  (or a token with *301 inside a free-decomposed middle) is the")
    out.append("  dominant LOW driver. Those are: IOZa4 (single token *301-WA)")
    out.append("  and PSZa2 (TA-NA-I-*301-TI free-decomposed). Both move LOW->MOD.")
    out.append("")
    out.append("  Caveat: this is a CLASSIFIER-FRAMING change, not new lexical")
    out.append("  evidence. The phonetic value of *301 remains unresolved (R77")
    out.append("  best candidate JO ~50%, ZI ~20%, others ~30%). Translations")
    out.append("  reflect this by glossing *301-WA as '(deity)' rather than")
    out.append("  with a specific name.")
    out.append("")
    out.append("  END-TO-END HIGH FRACTION: still 23.7% (9/38). The MIXED-301")
    out.append("  rule's contribution at the inscription level is +2 LOW->MOD,")
    out.append("  not the HIGH-upgrade R78 forecast. Per-token, MODERATE gains")
    out.append("  +3 and LOW loses 3 (out of 135 tokens, 2.2pp shift).")
    out.append("")

    out.append("=" * 78)
    out.append("END OF R78 MIXED-301 LIBATION TRANSLATOR")
    out.append("=" * 78)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    # Console summary
    print(f"R76: HIGH={by_r76['HIGH']}, MOD={by_r76['MODERATE']}, LOW={by_r76['LOW']}")
    print(f"R78: HIGH={by_r78['HIGH']}, MOD={by_r78['MODERATE']}, LOW={by_r78['LOW']}")
    print(f"Upgrades: {len(upgrades)}  {upgrades}")
    print(f"Output: {OUT}")


if __name__ == "__main__":
    main()
