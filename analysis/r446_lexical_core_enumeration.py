"""
R446 -- ENUMERATING THE LINEAR A LEXICAL CORE:
        FROM R444's ABSTRACT ESTIMATE TO THE ACTUAL DECIPHERMENT TARGET LIST
=============================================================================

R444 estimated that ~81% of the LinA syllabic type inventory is ONOMASTIC
and that the genuinely-LEXICAL translatable core is on the order of ~185
types (CI ~26-365), CONCENTRATED in the RECURRING (count>=3) stratum.
That was an abstract count.  R446 makes it CONCRETE: it ENUMERATES the
recurring stratum type-by-type, strips the proper-name-scoring items,
classifies the remainder by SEMANTIC DOMAIN, cross-references the
consolidated glossary to measure how much is already READ, and emits the
explicit OPAQUE TARGET LIST -- the recurring, lexical, register-placed but
UNREAD types where future decipherment effort has the highest expected
value.

WHY THE RECURRING STRATUM.  R444/R432/R345 showed the onomastic load is
concentrated in the hapax tail (long, phonotactically rough = name-like),
while the repeated core is shorter and lexical-like.  A word that recurs on
>=3 documents is far more likely to be an APPELLATIVE (a commodity term, an
accounting rubric, a cult formula) than a one-off personal name -- though
major toponyms/theonyms/officials DO recur and must be removed by hand.

KEY DATA-HYGIENE CORRECTION (this round).  The R444 "syllabic type"
universe (963 types) counts as "syllabic" any all-uppercase ASCII token
with no '*'/'+', which silently INCLUDES bare commodity logograms (GRA,
VIN, CYP, OLIV, OLE, CAP), bare measure letters (L), and bare single
syllabograms (KU, KA, SI ...).  None of those are translatable LEXICAL
WORDS:
  - bare logograms already HAVE a depicted referent (R337) and are not
    "words" in the lexical sense;
  - single syllabograms are letters / abbreviations / unit marks, not
    lexemes.
So the genuine candidate LEXICAL CORE is the MULTI-SIGN (>=2 signs)
recurring stratum.  We report the single-sign exclusion explicitly and
quantify the count both ways.

METHOD
------
1. Reuse the R444/R432 loaders + the SUFFIX-FREE phonotactic PN-score
   (AUC ~0.75) and reproduce the R444 balanced-accuracy threshold (12.840,
   TPR 0.684 / TNR 0.759) for continuity.

2. Take the RECURRING types (count>=3).  Split SINGLE-sign (excluded:
   logograms / letters / unit marks) from MULTI-sign (the candidate lexical
   stratum).  For each multi-sign type: count, sites, register (admin/cult
   via the R331/R337/R340 reference sets reproduced from R444's CULT_TOKENS
   + the admin-context tagger), PN-score, top co-occurrences.

3. REMOVE the proper-name layer.  TWO complementary cuts, because the
   PN-SCORE alone is unreliable here (at AUC 0.75 it misclassifies known
   cult/commodity words like DI-DE-RU, KU-NI-SU, I-PI-NA-MA as "name-like"):
     (a) a CURATED proper-name set (glossary toponyms/theonyms/officials +
         the R332 PN list) -- the defensible removal;
     (b) the RAW PN-score threshold -- reported for sensitivity only.
   The LEXICAL CORE = multi-sign recurring types minus the curated PNs.

4. CLASSIFY each lexical-core type by SEMANTIC DOMAIN:
     CHANCERY      KU-RO/KI-RO/SA-RA2/A-DU/KU-PA ... admin-function words
     COMMODITY     syllabic commodity terms (KU-NI-SU, KI-RE-TA-NA, ...)
     CULT-FORMULA  JA-SA-SA-RA-ME, I-PI-NA-MA, SI-RU-TE, A-TA-I-*301-WA-JA ...
     GRAIN-CLUSTER R340 grain-accounting rubrics (DI-DE-RU, DA-ME, SA-RU, ...)
     UNCLASSIFIED-LEXICAL  recurring + lexical but NO domain -> the OPAQUE core.

5. COVERAGE: cross-reference the consolidated glossary
   (analysis/comprehensive_glossary.py).  TIER-1/2 = Confirmed + High
   confidence.  Decipherment-progress metric =
   identified-lexical-core / total-lexical-core.

6. THE OPAQUE TARGET LIST: the UNCLASSIFIED-LEXICAL recurring types, ranked
   by frequency -- the highest-value targets.

7. HONEST FRAMING (R416): "lexical core" depends on (i) the R432 classifier
   (AUC 0.75) and (ii) the count>=3 cutoff and (iii) the single-sign
   exclusion.  Report sensitivity to all three.  Give a RANGE.

Output: analysis/r446_lexical_core_enumeration_results.txt
Stdlib only (json, math, statistics, collections).  Python 3.14.

Sources: R444 (onomastic fraction + classifier + threshold), R432 (PN-score),
R340 (co-occurrence / grain-cluster rubrics), R331 (theonym set),
R337 (logogram referents), comprehensive_glossary (consolidated readings),
R345 (hapax onomasticon), R416 (within-data discipline).
"""
from __future__ import annotations

import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r446_lexical_core_enumeration_results.txt"

_LINES: List[str] = []


def w(s: str = "") -> None:
    _LINES.append(s)


# ===========================================================================
# 1. TOKEN CLASSIFICATION  (R444/R432 logic, verbatim semantics)
# ===========================================================================
STRUCTURAL_LITERAL = {"\n", "𐄁", "—", "≈", "?", " "}

SUFFIX_SIGNS_ALL = {"TE", "RE", "RO", "NE", "SE", "NA", "TI", "SI"}


def is_syllabic_only(token: str) -> bool:
    if not token:
        return False
    for c in token:
        if c == "-":
            continue
        if c.isdigit():
            continue
        if "₀" <= c <= "₉":
            continue
        if c.isalpha() and c.isupper() and ord(c) < 128:
            continue
        return False
    return True


def is_syllabic_mixed(token: str) -> bool:
    if "*" not in token:
        return False
    parts = token.split("-")
    if len(parts) < 3:
        return False
    has_syllabic_part = False
    has_star_part = False
    for p in parts:
        if not p:
            continue
        if p.startswith("*"):
            has_star_part = True
            continue
        if is_syllabic_only(p):
            has_syllabic_part = True
    return has_syllabic_part and has_star_part


def is_numeral(token: str) -> bool:
    if not token:
        return False
    if token in ("¹⁄₂", "¹⁄₄", "³⁄₄", "¹⁄₃", "¹⁄₅", "¹⁄₆", "¹⁄₈",
                 "¹⁄₁₆", "³⁄₈", "⅝", "≈ ¹⁄₆"):
        return True
    if "⁄" in token:
        return True
    if token.replace(".", "").replace(",", "").isdigit():
        return True
    if all(0x10700 <= ord(c) <= 0x1077F for c in token):
        return True
    return False


def is_logogram(token: str) -> bool:
    if not token:
        return False
    if token.startswith("*"):
        if "-" in token and is_syllabic_mixed(token):
            return False
        return True
    if "+" in token:
        head = token.split("+")[0]
        if head and head.isupper() and head.isalpha():
            return True
        if head.startswith("*"):
            return True
    return False


def classify_token(token: str) -> str:
    if not token or token in STRUCTURAL_LITERAL:
        return "structural"
    if is_numeral(token):
        return "numeral"
    if is_syllabic_mixed(token):
        return "syllabic_mixed"
    if is_logogram(token):
        return "logogram"
    if is_syllabic_only(token):
        return "syllabic"
    return "other"


def token_to_signs(tok: str) -> List[str]:
    return [p for p in tok.split("-") if p]


def count_signs(tok: str) -> int:
    return len(token_to_signs(tok))


# Bare commodity-logogram heads + measure letters that LEAK into the
# "syllabic" class (all-uppercase, no '*'/'+').  These are NOT lexical words:
# the logograms have depicted referents (R337); the letters are unit marks
# (R440: L,T,V,Z measures).  Excluded from the lexical core but counted.
BARE_LOGOGRAM_HEADS = {
    "GRA", "VIN", "OLE", "OLIV", "FIC", "CYP", "VIR", "MUL",
    "BOS", "OVIS", "CAP", "SUS", "EQU", "HIDE", "VAS", "TELA",
    "AROM", "CROC", "LANA", "FAR", "GRA-S", "RICE", "TEL",
    "BOSf", "BOSm", "OVISf", "OVISm", "CAPf", "CAPm", "SUSf", "SUSm",
    "L", "T", "V", "Z",
}


def is_bare_nonlexical_single(tok: str) -> bool:
    """A single-'sign' recurring type that is NOT a translatable lexeme:
    a bare commodity logogram, a measure letter, or a single syllabogram
    (= a letter / abbreviation, not a word)."""
    if count_signs(tok) != 1:
        return False
    return True  # every single-sign type is excluded from the lexical core


# ===========================================================================
# 2. CULT + ADMIN REFERENCE SETS  (R444 verbatim) -- for context tagging
# ===========================================================================
CULT_TOKENS = {
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "I-DA-SA-SA-RA-ME",
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "JA-TA-I-U-JA", "A-TA-I-U-JA",
    "JA-DI-KI-TU", "JA-DI-KI-TE-DU-PU2-RE", "DI-KI-TU", "DI-KI-TE",
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "PI-PI-TU-NA",
    "I-DA-MA-TE", "DA-MA-TE",
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "KA-NA-SI",
    "SI-RU-TE", "TA-NA-RA-TE-U-TI-NU",
    "DU-PU2-RE", "DU-PU2-RE-JA",
}

ADMIN_LOGOGRAM_HEADS = {
    "GRA", "OLE", "VIN", "FIC", "OLIV", "CYP", "MA+RU",
    "BOSf", "BOSm", "OVISf", "OVISm", "CAPf", "CAPm",
    "SUSf", "SUSm", "VIR", "MUL", "HIDE", "VAS",
    "*301", "*304", "*308", "*305", "*306", "*307",
    "*411", "*86", "*131", "*164", "*22F", "*23M", "*21M", "*21F",
    "*516", "*565", "*566", "*505",
}


# ===========================================================================
# 3. SEMANTIC-DOMAIN REFERENCE SETS
# ===========================================================================
# (a) CHANCERY / admin-function words (accounting machinery).
CHANCERY = {
    "KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "SA-RA₂",
    "A-DU", "JE-DI", "KU-PA", "DA-QE-RA", "PI-TA-KA-SE",
    "KA-U-DE-TA", "MA-KA-RI-TE", "*21F-TU-NE", "DA-KA",
}

# (b) COMMODITY syllabic terms (a syllabic word naming/qualifying a
#     commodity, distinct from the commodity LOGOGRAM).
COMMODITY = {
    "KU-NI-SU", "KI-RE-TA-NA", "MA-RU", "MA-RU-ME", "KA-PA",
    "PA-TA-NE", "KA-NA-KO", "SU-PU2-RE", "TA-I-AROM", "QA-RA2-WA",
    "QA-RA₂-WA", "KA-KU-PA",
}

# (c) CULT-FORMULA tokens (libation-register invocation vocabulary).
CULT_FORMULA = set(CULT_TOKENS) | {
    "A-NA-TI-*301-WA-JA", "*301-WA", "*28B-NU-MA-RE", "A-JA",
}

# (d) GRAIN-CLUSTER rubrics: the R340 high-PMI grain-accounting micro-cluster
#     (DI-DE-RU / DA-ME / SA-RU / MI-NU-TE / QE-RA2-U / A-KA-RU, with
#     KU-NI-SU as the wheat anchor -- KU-NI-SU is filed under COMMODITY).
GRAIN_CLUSTER = {
    "DI-DE-RU", "DA-ME", "SA-RU", "MI-NU-TE", "QE-RA2-U", "QE-RA₂-U",
    "A-KA-RU", "DA-SI-*118",
}

# CURATED proper-name set (toponyms / theonyms / officials / R332 PNs).
# Used for the DEFENSIBLE PN removal (the PN-score alone is too noisy at
# AUC 0.75).  Theonyms in CULT_FORMULA are cult vocabulary, not removed
# here (the libation formulas are the cult LEXICON we want to keep).
CURATED_PROPER_NAMES = {
    # toponyms
    "PA-I-TO", "KU-DO-NI", "SU-KI-RI-TA", "SE-TO-I-JA", "I-DA",
    "A-MI-NI-SO", "RU-KI-TO", "KU-TA-I-TO", "SU-KI-RI-TE-I-JA",
    # personal / clan / officer names (glossary Tier-5 PN + R332)
    "KI-DA-RO", "KU-PA3-NU", "KU-PA₃-NU", "DA-RE", "MA-DI", "DA-RI-DA",
    "PA-JA-RE", "U-MI-NA-SI", "WI-DA-NU", "KU-PA-NU", "A-PA-RA",
    "PA-SE-JA", "QA-QA-RU", "DI-NA-U", "SA-MA", "SA-RO", "TA-NA-TI",
}


def norm(tok: str) -> str:
    """Normalise subscript-2 variants so set membership is robust."""
    return (tok.replace("₂", "2").replace("RA₂", "RA2")
            .replace("PA₃", "PA3").replace("₃", "3"))


def in_set(tok: str, S: set) -> bool:
    nt = norm(tok)
    return tok in S or nt in S or any(norm(x) == nt for x in S)


# ===========================================================================
# 4. CONSOLIDATED GLOSSARY  (reproduced from comprehensive_glossary.py)
#    Form -> (meaning, confidence-tier).  Confirmed+High = TIER-1/2.
# ===========================================================================
GLOSSARY = {
    # Confirmed (Tier 1)
    "KU-RO": ("total", "Confirmed"),
    "PO-TO-KU-RO": ("grand total", "Confirmed"),
    "KI-RO": ("deficit/owed", "Confirmed"),
    "PA-I-TO": ("Phaistos", "Confirmed"),
    "KU-DO-NI": ("Kydonia", "Confirmed"),
    "KU-NI-SU": ("Knossos / wheat", "Confirmed"),
    "SU-KI-RI-TA": ("Sybrita", "Confirmed"),
    "SE-TO-I-JA": ("Seteia", "Confirmed"),
    "I-DA-MA-TE": ("Mother Ida", "Confirmed"),
    "DA-MA-TE": ("Mother Goddess", "Confirmed"),
    "I-DA": ("Mt Ida", "Confirmed"),
    "DI-KI-TE": ("Mt Dikte", "Confirmed"),
    "JA-SA-SA-RA-ME": ("the Lady (divine title)", "Confirmed"),
    # High (Tier 2 -- grammatical / strong cognate)
    "A-TA": ("demonstrative this/that", "High"),
    "TA-NA": ("demonstrative variant", "High"),
    # Moderate (Tier 3 Tyrsenian cognates)
    "SI-KA": ("inscribed/written (scribal label)", "Moderate"),
    "MU-RU": ("dedicated/votive", "Moderate"),
    "MA-RU": ("priest-magistrate", "Moderate"),
    "A-I": ("god", "Moderate"),
    "KA-PA": ("container/granary", "Moderate"),
    "A-TA-RE": ("building/temple", "Moderate"),
    "PA-RE": ("offering", "Moderate"),
    "TU-RU-SA": ("gave", "Moderate"),
    "MU-RU-ME": ("dedicated-for", "Moderate"),
    "MA-RU-ME": ("dedicated-for (variant)", "Moderate"),
    "KA-NA": ("divine name / ritual object", "Moderate"),
    # Speculative (Tier 4 pre-Greek)
    "A-TA-NA": ("Athena?", "Speculative"),
    "KU-RU-KU": ("crocus/saffron?", "Speculative"),
    "SA-SA-ME": ("sesame?", "Speculative"),
    "SI-KI-RA": ("squill?", "Speculative"),
    "PA-TA-NE": ("plate/dish?", "Speculative"),
    "PU-KO": ("tower?", "Speculative"),
    "KO-RU": ("helmet?", "Speculative"),
    "KA-RO-PA3": ("pitcher?", "Speculative"),
    "SU-PA3-RA": ("bowl?", "Speculative"),
    "QA-PA3": ("container?", "Speculative"),
    # Functional (Tier 5 -- position known, meaning opaque)
    "SA-RA2": ("section marker / admin term", "Functional"),
    "A-DU": ("transaction header", "Functional"),
    "JE-DI": ("transaction header", "Functional"),
    "*21F-TU-NE": ("transaction header", "Functional"),
    "MA-KA-RI-TE": ("to-the-magistrate", "Functional"),
    "DA-QE-RA": ("grain accounting header", "Functional"),
    "PI-TA-KA-SE": ("grain header", "Functional"),
    "KA-U-DE-TA": ("wine tablet header", "Functional"),
    "KI-DA-RO": ("personal name (cross-B)", "Functional"),
    "KU-PA3-NU": ("clan/supplier name", "Functional"),
    "DA-RE": ("personal/place name", "Functional"),
    "MA-DI": ("personal name", "Functional"),
    "SA-RU": ("personal/place name", "Functional"),
    "DA-RI-DA": ("personal name", "Functional"),
    "PA-JA-RE": ("personal name", "Functional"),
}


def gloss_lookup(tok: str) -> Optional[Tuple[str, str]]:
    nt = norm(tok)
    for k, v in GLOSSARY.items():
        if norm(k) == nt:
            return v
    return None


TIER12_CONF = {"Confirmed", "High"}


# ===========================================================================
# 5. R432 PHONOTACTIC REFERENCE DISTRIBUTIONS + SUFFIX-FREE SCORE (verbatim)
# ===========================================================================
def sign_corpus_freq(types_with_freq: Dict[str, int]) -> Counter:
    sf: Counter = Counter()
    for tok, c in types_with_freq.items():
        for s in token_to_signs(tok):
            sf[s] += c
    return sf


def corpus_bigram_freq(types_with_freq: Dict[str, int]) -> Counter:
    bg: Counter = Counter()
    for tok, c in types_with_freq.items():
        signs = token_to_signs(tok)
        for a, b in zip(signs[:-1], signs[1:]):
            bg[(a, b)] += c
    return bg


def token_bigram_rarity(tok: str, bg_freq: Counter, total_bg: int,
                        own_count: int = 0) -> Optional[float]:
    signs = token_to_signs(tok)
    if len(signs) < 2:
        return None
    own_bg = Counter(zip(signs[:-1], signs[1:])) if own_count else None
    V = len(bg_freq) if bg_freq else 1
    surp = []
    for a, b in zip(signs[:-1], signs[1:]):
        c = bg_freq.get((a, b), 0)
        d = total_bg
        if own_count:
            sub = own_bg[(a, b)] * own_count
            c -= sub
            d -= own_count * (len(signs) - 1)
        denom = d + V
        p = (c + 1) / denom if denom > 0 else 1.0 / V
        surp.append(-math.log(p))
    return statistics.fmean(surp)


def token_mean_sign_surprisal(tok: str, sign_freq: Counter,
                              total_signs: int) -> float:
    signs = token_to_signs(tok)
    V = len(sign_freq) if sign_freq else 1
    denom = total_signs + V
    surp = [-math.log((sign_freq.get(s, 0) + 1) / denom) for s in signs]
    return statistics.fmean(surp) if surp else 0.0


def pn_score_suffixfree(tok: str, sign_freq: Counter, total_signs: int,
                        bg_freq: Counter, total_bg: int,
                        own_count: int = 0) -> float:
    L = count_signs(tok)
    rar = token_bigram_rarity(tok, bg_freq, total_bg, own_count)
    if rar is None:
        rar = 0.0
    ssurp = token_mean_sign_surprisal(tok, sign_freq, total_signs)
    return 0.6 * L + 1.0 * rar + 1.0 * ssurp


# ===========================================================================
# 6. CORPUS LOAD + harvest
# ===========================================================================
def load_corpus() -> Dict[str, dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def site_of_record(e: dict) -> str:
    for key in ("site", "findspot", "provenance", "location"):
        v = e.get(key)
        if isinstance(v, str) and v.strip():
            return v.strip()
    # derive a site prefix from the id (e.g. "HT 1" -> "HT")
    return ""


def harvest(corpus: Dict[str, dict]):
    global_freq: Counter = Counter()
    inscription_recs: List[dict] = []
    type_sites: Dict[str, set] = defaultdict(set)
    type_cooc: Dict[str, Counter] = defaultdict(Counter)
    for k, e in corpus.items():
        twords = e.get("transliteratedWords") or []
        # site prefix from explicit field or id token
        site = site_of_record(e)
        if not site:
            site = k.split()[0].split("Z")[0].split("W")[0][:4] if k else ""
        token_recs: List[Tuple[str, str]] = []
        syl_here: set = set()
        for ww in twords:
            if not isinstance(ww, str):
                continue
            ws = ww.strip()
            if not ws:
                continue
            cls = classify_token(ws)
            if cls == "structural":
                continue
            token_recs.append((ws, cls))
            if cls in ("syllabic", "syllabic_mixed"):
                global_freq[ws] += 1
                type_sites[ws].add(site)
                syl_here.add(ws)
        for t in syl_here:
            for u in syl_here:
                if u != t:
                    type_cooc[t][u] += 1
        inscription_recs.append({"id": k, "tokens": token_recs})
    return global_freq, inscription_recs, type_sites, type_cooc


def build_admin_ctx(inscription_recs: List[dict]) -> Dict[str, dict]:
    tags: Dict[str, dict] = defaultdict(lambda: {"cult": False, "admin": False})
    for rec in inscription_recs:
        toks = rec["tokens"]
        syl_set = {t for t, c in toks if c in ("syllabic", "syllabic_mixed")}
        has_cult = bool(syl_set & CULT_TOKENS)
        has_numeral = any(c == "numeral" for _, c in toks)
        logos = {t for t, c in toks if c == "logogram"}
        has_admin_log = any(
            (lg in ADMIN_LOGOGRAM_HEADS or
             lg.split("+")[0].split("-")[0] in ADMIN_LOGOGRAM_HEADS)
            for lg in logos
        )
        is_admin_ctx = has_numeral and has_admin_log
        for t in syl_set:
            if has_cult:
                tags[t]["cult"] = True
            if is_admin_ctx:
                tags[t]["admin"] = True
    return tags


# ===========================================================================
# 7. DOMAIN CLASSIFIER
# ===========================================================================
def assign_domain(tok: str, reg_admin: bool, reg_cult: bool) -> str:
    """Assign a semantic domain by curated set membership.  Order matters:
    chancery -> cult-formula -> grain-cluster -> commodity, then fall through
    to UNCLASSIFIED-LEXICAL.  (PNs are removed BEFORE this is called.)"""
    if in_set(tok, CHANCERY):
        return "CHANCERY"
    if in_set(tok, CULT_FORMULA):
        return "CULT-FORMULA"
    if in_set(tok, GRAIN_CLUSTER):
        return "GRAIN-CLUSTER"
    if in_set(tok, COMMODITY):
        return "COMMODITY"
    return "UNCLASSIFIED-LEXICAL"


# ===========================================================================
# 8. MAIN
# ===========================================================================
def main() -> None:
    corpus = load_corpus()
    freq, inscription_recs, type_sites, type_cooc = harvest(corpus)
    ctx_tags = build_admin_ctx(inscription_recs)

    sign_freq = sign_corpus_freq(freq)
    total_signs = sum(sign_freq.values())
    bg_freq = corpus_bigram_freq(freq)
    total_bg = sum(bg_freq.values())

    def score(tok: str) -> float:
        return pn_score_suffixfree(tok, sign_freq, total_signs, bg_freq,
                                   total_bg, freq.get(tok, 0))

    all_types = sorted(freq)
    n_all = len(all_types)
    recurring = sorted([t for t, c in freq.items() if c >= 3],
                       key=lambda t: -freq[t])
    count2 = sorted([t for t, c in freq.items() if c == 2], key=lambda t: -freq[t])
    hapax = [t for t, c in freq.items() if c == 1]

    # --- reproduce the R444 balanced-accuracy threshold (continuity) ---
    # NB: keep this label set BYTE-IDENTICAL to R444's CHANC (ASCII "SA-RA2",
    # "KU-PA3-NU"); the subscript corpus variants deliberately do NOT match,
    # exactly as in R444, so the labelled NEG set (29) and threshold (12.840)
    # reproduce.  This is the calibration anchor only -- NOT the domain logic.
    CHANC_LABEL = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO",
                   "KU-PA3-NU"}
    hapax_admin = [t for t in hapax if ctx_tags[t]["admin"]]
    pos_tokens = []
    for t in hapax_admin:
        sg = token_to_signs(t)
        last = sg[-1] if sg else ""
        if last not in SUFFIX_SIGNS_ALL and t not in CULT_TOKENS:
            pos_tokens.append(t)
    neg_tokens = []
    for t in recurring:
        sg = token_to_signs(t)
        last = sg[-1] if sg else ""
        if (last in SUFFIX_SIGNS_ALL) or (t in CULT_TOKENS) or (t in CHANC_LABEL):
            neg_tokens.append(t)
    pos_scores = sorted(score(t) for t in pos_tokens)
    neg_scores = sorted(score(t) for t in neg_tokens)
    all_scored = [(s, 1) for s in pos_scores] + [(s, 0) for s in neg_scores]
    thresholds = sorted({s for s, _ in all_scored})
    best = (-1.0, None, 0.0, 0.0)
    for th in thresholds:
        tp = sum(1 for s, y in all_scored if s >= th and y == 1)
        fn = sum(1 for s, y in all_scored if s < th and y == 1)
        tn = sum(1 for s, y in all_scored if s < th and y == 0)
        fp = sum(1 for s, y in all_scored if s >= th and y == 0)
        tpr_ = tp / (tp + fn) if (tp + fn) else 0.0
        tnr_ = tn / (tn + fp) if (tn + fp) else 0.0
        bal = 0.5 * (tpr_ + tnr_)
        if bal > best[0]:
            best = (bal, th, tpr_, tnr_)
    bal_acc, threshold, tpr_at, tnr_at = best

    # ----------------------------------------------------------------------
    # SPLIT recurring into SINGLE-sign (excluded) vs MULTI-sign (candidate)
    # ----------------------------------------------------------------------
    single_sign = [t for t in recurring if count_signs(t) == 1]
    multi_sign = [t for t in recurring if count_signs(t) >= 2]

    bare_logo = [t for t in single_sign if (norm(t) in BARE_LOGOGRAM_HEADS)]
    single_syl = [t for t in single_sign if t not in bare_logo]

    # CURATED PN removal -> lexical core
    multi_pn = [t for t in multi_sign if in_set(t, CURATED_PROPER_NAMES)]
    lexical_core = [t for t in multi_sign if t not in multi_pn]

    # RAW PN-score view (sensitivity only)
    pnlike_score = [t for t in multi_sign if score(t) >= threshold]

    # ----------------------------------------------------------------------
    # DOMAIN classification of the lexical core
    # ----------------------------------------------------------------------
    domain_of: Dict[str, str] = {}
    by_domain: Dict[str, List[str]] = defaultdict(list)
    for t in lexical_core:
        d = assign_domain(t, ctx_tags[t]["admin"], ctx_tags[t]["cult"])
        domain_of[t] = d
        by_domain[d].append(t)

    # COVERAGE: glossary cross-ref
    def tier_of(tok: str) -> Optional[str]:
        g = gloss_lookup(tok)
        return g[1] if g else None

    read_tier12 = [t for t in lexical_core if tier_of(t) in TIER12_CONF]
    read_any = [t for t in lexical_core if tier_of(t) is not None]
    opaque = [t for t in lexical_core if domain_of[t] == "UNCLASSIFIED-LEXICAL"
              and tier_of(t) is None]
    # domain-placed but UNREAD (function known, gloss not) -- the bridgeable set
    placed_unread = [t for t in lexical_core
                     if domain_of[t] != "UNCLASSIFIED-LEXICAL"
                     and tier_of(t) is None]

    opaque_ranked = sorted(opaque, key=lambda t: (-freq[t], t))

    # ----------------------------------------------------------------------
    # SENSITIVITY: count>=2 cutoff
    # ----------------------------------------------------------------------
    multi_c2 = [t for t in count2 if count_signs(t) >= 2]
    lex_c2 = [t for t in multi_c2 if not in_set(t, CURATED_PROPER_NAMES)]

    def cooc_top(tok: str, k: int = 3) -> str:
        c = type_cooc.get(tok, Counter())
        items = [(u, n) for u, n in c.most_common() if count_signs(u) >= 1]
        items = items[:k]
        return ", ".join(f"{u}({n})" for u, n in items) or "--"

    def sites_str(tok: str) -> str:
        ss = sorted(s for s in type_sites.get(tok, set()) if s)
        return ",".join(ss[:5]) + ("…" if len(ss) > 5 else "") if ss else "?"

    SITE_ABBR = {"Haghia Triada": "HT", "Haghios Stehanos": "HSt",
                 "Haghios Stephanos": "HSt", "Khania": "KH", "Zakros": "ZA",
                 "Phaistos": "PH", "Malia": "MA", "Petras": "PE", "Syme": "SY",
                 "Iouktas": "IO", "Arkhalkhori": "AK", "Samothrace": "SAM",
                 "Knossos": "KN", "Tylissos": "TY", "Kythera": "KY"}

    def sites_fixed(tok: str, width: int = 14, maxn: int = 3) -> str:
        """Abbreviated, length-bounded site string for aligned tables."""
        ss = sorted(s for s in type_sites.get(tok, set()) if s)
        if not ss:
            return "?".ljust(width)
        ab = [SITE_ABBR.get(s, s[:3]) for s in ss]
        txt = ",".join(ab[:maxn]) + ("+" if len(ab) > maxn else "")
        return (txt[:width]).ljust(width)

    # ===================================================================
    # OUTPUT
    # ===================================================================
    bar = "=" * 80
    sub = "-" * 80
    w(bar)
    w("R446 -- THE LINEAR A LEXICAL CORE, ENUMERATED")
    w("        (making R444's abstract estimate concrete: the decipherment target list)")
    w(bar)
    w("")
    w("R444 estimated ~81% of the LinA syllabic type inventory is ONOMASTIC and")
    w("the translatable LEXICAL core is ~185 types (CI ~26-365), concentrated in")
    w("the RECURRING (count>=3) stratum.  R446 ENUMERATES that stratum, strips the")
    w("proper-name layer, classifies the remainder by SEMANTIC DOMAIN, measures")
    w("coverage against the consolidated glossary, and emits the OPAQUE TARGET")
    w("LIST -- the recurring, lexical, register-placed but UNREAD types.")
    w("")
    w("DATA-HYGIENE CORRECTION (this round): the R444 'syllabic type' universe")
    w("counts bare commodity LOGOGRAMS (GRA, VIN, CYP, OLIV, OLE, CAP), bare")
    w("MEASURE LETTERS (L, T, V, Z) and bare SINGLE SYLLABOGRAMS (KU, KA, SI ...)")
    w("as 'syllabic'.  None are translatable LEXICAL WORDS (logograms have")
    w("depicted referents per R337; single signs are letters / unit marks per")
    w("R440).  The genuine candidate LEXICAL CORE is the MULTI-SIGN (>=2 signs)")
    w("recurring stratum.  Single-sign types are reported and excluded.")
    w("")
    w("DISCIPLINE (R416): 'lexical core' depends on (i) the R432 PN-classifier")
    w("(AUC 0.75), (ii) the count>=3 cutoff, (iii) the single-sign exclusion.")
    w("All three sensitivities are reported.  This is a calibrated RANGE, not a")
    w("census.  PN-score alone is NOT used to remove names (at AUC 0.75 it")
    w("misclassifies known cult/commodity words); a CURATED proper-name set is")
    w("used for the defensible cut, with the PN-score shown for sensitivity.")
    w("")
    w("Sources: R444, R432, R340, R331, R337, comprehensive_glossary, R345, R416.")
    w("")

    # ---- 0. reproduction + stratum sizes ----
    w(sub)
    w("0. STRATUM SIZES + CLASSIFIER REPRODUCTION")
    w(sub)
    w(f"  corpus inscriptions                       : {len(corpus)}")
    w(f"  syllabic+mixed TYPES (R444 universe)      : {n_all}")
    w(f"  RECURRING (count>=3)                      : {len(recurring)}")
    w(f"    of which SINGLE-sign (excluded)         : {len(single_sign)}"
      f"   (bare logograms/letters {len(bare_logo)}, single syllabograms {len(single_syl)})")
    w(f"    of which MULTI-sign (candidate core)    : {len(multi_sign)}")
    w(f"  count==2 stratum (sensitivity)            : {len(count2)}"
      f"  (multi-sign {len(multi_c2)})")
    w(f"  R444 balanced-acc threshold (name >=)     : {threshold:.3f}  (R444=12.840)")
    w(f"    TPR / TNR at threshold                  : {tpr_at:.3f} / {tnr_at:.3f}"
      f"   (R444 = 0.684 / 0.759)")
    w(f"    labelled POS / NEG                       : {len(pos_scores)} / {len(neg_scores)}"
      f"   (R444 = 171 / 29)")
    repro = ("OK -- matches R444" if abs(threshold - 12.840) < 0.01
             else "NOTE: differs from R444")
    w(f"    reproduction                             : {repro}")
    w("")

    # ---- 1. the candidate multi-sign recurring stratum (FULL TABLE) ----
    w(sub)
    w("1. THE MULTI-SIGN RECURRING STRATUM  (the candidate lexical/onomastic core)")
    w(sub)
    w("  Every recurring (count>=3) MULTI-sign type, with count, register")
    w("  (a=admin-context, c=cult-context), PN-score (higher = more name-like;")
    w("  >=12.84 = classifier 'name-like'), curated-PN flag, and domain.")
    w("")
    w(f"  {'type':<20}{'cnt':>4}{'reg':>5}{'pn':>8}  {'PN?':<4}{'domain':<22}{'sites'}")
    w("  " + "-" * 96)
    for t in multi_sign:
        reg = ("a" if ctx_tags[t]["admin"] else "") + ("c" if ctx_tags[t]["cult"] else "")
        pnflag = "PN" if t in multi_pn else ""
        dom = domain_of.get(t, "(removed-PN)" if t in multi_pn else "?")
        sc = score(t)
        star = "*" if sc >= threshold else " "
        w(f"  {t:<20}{freq[t]:>4}{reg:>5}{sc:>7.2f}{star} {pnflag:<4}{dom:<22}{sites_fixed(t)}")
    w("")
    w("  ('*' after pn-score = classifier flags it name-like at the R444 threshold.)")
    w("")

    # ---- 2. PN removal ----
    w(sub)
    w("2. REMOVING THE PROPER-NAME LAYER")
    w(sub)
    w("  DEFENSIBLE cut = curated proper-name set (glossary toponyms/theonyms/")
    w("  officials + R332 personal names).  Theonyms that live INSIDE the libation")
    w("  formulas are kept as CULT vocabulary (that formulaic lexicon is a")
    w("  decipherment target), so only PERSONAL/PLACE/officer names are removed.")
    w("")
    w(f"  multi-sign recurring types                : {len(multi_sign)}")
    w(f"  curated proper names removed              : {len(multi_pn)}")
    w("    " + (", ".join(multi_pn) if multi_pn else "(none)"))
    w(f"  => LEXICAL CORE (recurring, multi-sign)   : {len(lexical_core)}")
    w("")
    w("  SENSITIVITY -- raw PN-score cut (NOT used for the headline; AUC 0.75):")
    w(f"    multi-sign types scoring name-like (>=12.84) : {len(pnlike_score)}")
    w("    NOTE: the PN-score flags known CULT/COMMODITY words (DI-DE-RU,")
    w("    KU-NI-SU, I-PI-NA-MA, DA-ME ...) as 'name-like' -- it is a phonotactic")
    w("    LENGTH/RARITY proxy, not a semantic test.  Using it to define the")
    w("    lexical core would WRONGLY discard real vocabulary.  This is exactly")
    w("    the AUC-0.75 imprecision R444 warned about.")
    w("")

    # ---- 3. domain breakdown ----
    w(sub)
    w("3. SEMANTIC-DOMAIN BREAKDOWN OF THE LEXICAL CORE")
    w(sub)
    order = ["CHANCERY", "COMMODITY", "CULT-FORMULA", "GRAIN-CLUSTER",
             "UNCLASSIFIED-LEXICAL"]
    for d in order:
        members = sorted(by_domain.get(d, []), key=lambda t: -freq[t])
        w(f"  {d:<22} {len(members):>3}")
        if members:
            # wrap member list
            line = "      "
            for m in members:
                piece = f"{m}({freq[m]})  "
                if len(line) + len(piece) > 92:
                    w(line.rstrip())
                    line = "      "
                line += piece
            if line.strip():
                w(line.rstrip())
    w("")
    w(f"  TOTAL lexical core                         : {len(lexical_core)}")
    w("")
    w("  Domain notes:")
    w("   - CHANCERY: the accounting machinery (KU-RO total, KI-RO deficit,")
    w("     SA-RA2 share, A-DU header, ...).  Functionally placed; partly read.")
    w("   - COMMODITY: syllabic words naming/qualifying commodities (distinct")
    w("     from the commodity LOGOGRAMS, which are excluded as non-lexical).")
    w("   - CULT-FORMULA: the libation-register invocation lexicon.")
    w("   - GRAIN-CLUSTER: the R340 high-PMI grain-accounting micro-cluster.")
    w("   - UNCLASSIFIED-LEXICAL: recurring + lexical but NO domain -> the genuine")
    w("     OPAQUE core; the real decipherment frontier (Sec.5).")
    w("")

    # ---- 4. coverage ----
    w(sub)
    w("4. COVERAGE ASSESSMENT  (decipherment-progress metric)")
    w(sub)
    w("  Cross-reference of the lexical core against the consolidated glossary")
    w("  (comprehensive_glossary.py).  TIER-1/2 = Confirmed + High confidence;")
    w("  'any reading' additionally counts Moderate/Speculative/Functional glosses.")
    w("")
    n_core = len(lexical_core)
    w(f"  lexical core size                         : {n_core}")
    w(f"  with a TIER-1/2 reading (Confirmed/High)  : {len(read_tier12)}"
      f"   ({100*len(read_tier12)/n_core:.0f}%)")
    for t in sorted(read_tier12, key=lambda t: -freq[t]):
        g = gloss_lookup(t)
        w(f"      {t:<18} {freq[t]:>3}x  [{g[1]}]  {g[0]}")
    w(f"  with ANY glossed reading (incl. Tier 3-5) : {len(read_any)}"
      f"   ({100*len(read_any)/n_core:.0f}%)")
    w(f"  domain-PLACED but UNREAD (function known) : {len(placed_unread)}"
      f"   ({100*len(placed_unread)/n_core:.0f}%)")
    w(f"  UNCLASSIFIED-OPAQUE (no domain, no gloss) : {len(opaque)}"
      f"   ({100*len(opaque)/n_core:.0f}%)")
    w("")
    w("  DECIPHERMENT-PROGRESS READOUT:")
    w(f"    TIER-1/2 coverage of the lexical core   = {len(read_tier12)}/{n_core}"
      f" = {100*len(read_tier12)/n_core:.0f}%")
    w(f"    ANY-reading coverage                    = {len(read_any)}/{n_core}"
      f" = {100*len(read_any)/n_core:.0f}%")
    w(f"    fully OPAQUE remainder                  = {len(opaque)}/{n_core}"
      f" = {100*len(opaque)/n_core:.0f}%")
    w("    (vs the raw 963-type inventory, against which 13 confirmed readings")
    w(f"     are only {100*13/n_all:.1f}% -- the lexical-core denominator is the honest one.)")
    w("")

    # ---- 5. the opaque target list ----
    w(sub)
    w("5. THE OPAQUE TARGET LIST  (highest-value decipherment targets)")
    w(sub)
    w("  Recurring (count>=3), multi-sign, NOT a curated proper name, NO domain")
    w("  assigned, NO glossed reading.  Ranked by frequency.  These are where")
    w("  future effort has the highest expected value: they recur (so they are")
    w("  likely appellatives, not one-off names), they are register-placed, and")
    w("  they are genuinely UNREAD.")
    w("")
    w(f"  {'rank':>4}  {'type':<18}{'cnt':>4}{'reg':>5}{'pn':>8}  {'sites':<14}  top co-occurrences")
    w("  " + "-" * 96)
    for i, t in enumerate(opaque_ranked, 1):
        reg = ("a" if ctx_tags[t]["admin"] else "") + ("c" if ctx_tags[t]["cult"] else "")
        w(f"  {i:>4}  {t:<18}{freq[t]:>4}{reg:>5}{score(t):>8.2f}  "
          f"{sites_fixed(t)}  {cooc_top(t)}")
    w("")
    w(f"  => {len(opaque_ranked)} fully-opaque recurring lexical targets.")
    w("")

    # ---- 6. honest framing / sensitivity ----
    w(sub)
    w("6. HONEST FRAMING -- SENSITIVITY OF 'LEXICAL CORE'")
    w(sub)
    w("  The lexical-core size moves with three analyst choices:")
    w("")
    w("  (a) SINGLE-SIGN exclusion.  Including single signs (R444's literal")
    w(f"      universe) would add {len(single_sign)} types ({len(bare_logo)} bare logograms/")
    w(f"      letters + {len(single_syl)} single syllabograms), inflating the recurring")
    w(f"      'core' from {len(lexical_core)} to ~{len(lexical_core)+len(single_sign)} -- but those are not")
    w("      translatable WORDS.  Excluding them is the defensible choice.")
    w("")
    w("  (b) count>=3 CUTOFF.  Dropping to count>=2 adds the count==2 multi-sign")
    w(f"      stratum (+{len(lex_c2)} non-PN multi-sign types), widening the candidate")
    w(f"      core to ~{len(lexical_core)+len(lex_c2)}.  Some count==2 types are surely lexical; some")
    w("      recurring 'lexical' types are surely still names.  The cutoff is a")
    w("      convenience, not a natural boundary.")
    w("")
    w("  (c) PN REMOVAL.  The curated cut removes "
      f"{len(multi_pn)} names; the raw PN-score")
    w(f"      would remove {len(pnlike_score)} (but wrongly, including cult/commodity words).")
    w("      True PN content of the lexical core is uncertain at AUC 0.75; some")
    w("      of the UNCLASSIFIED-OPAQUE list are probably recurring personal/place")
    w("      names we cannot yet distinguish from appellatives.")
    w("")
    lo = len(read_tier12)
    w("  RANGE STATEMENT (the defensible claim):")
    w(f"    Recurring lexical core      ~ {len(lexical_core)} types")
    w(f"                                  (plausible band ~{len(lexical_core)-10}-{len(lexical_core)+len(lex_c2)}")
    w("                                   under cutoff/PN sensitivity).")
    w(f"    Already TIER-1/2 read       ~ {len(read_tier12)} types ({100*len(read_tier12)/n_core:.0f}% of core).")
    w(f"    Domain-placed (function)    ~ {len(read_any)+len(placed_unread)} types total are")
    w("                                  function-or-gloss-anchored.")
    w(f"    Fully opaque frontier       ~ {len(opaque)} types"
      f" ({100*len(opaque)/n_core:.0f}% of core).")
    w("")

    # ---- 7. bottom line ----
    w(bar)
    w("7. BOTTOM LINE -- THE TRUE STATE + REMAINING TARGET OF LinA LEXICAL DECIPHERMENT")
    w(bar)
    w("")
    w(f"  Of the {len(recurring)} recurring (count>=3) syllabic types, {len(single_sign)} are single")
    w("  signs (bare logograms / measure letters / single syllabograms -- not")
    w(f"  lexical words), leaving {len(multi_sign)} MULTI-sign recurring types.  Removing")
    w(f"  {len(multi_pn)} curated proper names yields a RECURRING LEXICAL CORE of ~{len(lexical_core)}")
    w("  types -- the concrete, enumerable realisation of R444's abstract estimate.")
    w("  (R444's ~185 point was a prevalence-corrected projection over the WHOLE")
    w("  963-type inventory with a wide CI; the directly-enumerable recurring core")
    w(f"  is the tighter, harder number: ~{len(lexical_core)} types.)")
    w("")
    w("  Domain split of that core:")
    for d in order:
        w(f"    {d:<22} {len(by_domain.get(d, [])):>3}")
    w("")
    w(f"  COVERAGE: {len(read_tier12)} of ~{len(lexical_core)} ({100*len(read_tier12)/n_core:.0f}%) carry a TIER-1/2"
      f" reading; {len(read_any)} ({100*len(read_any)/n_core:.0f}%)")
    w(f"  carry ANY gloss; ~{len(opaque)} ({100*len(opaque)/n_core:.0f}%) are FULLY OPAQUE (no domain, no")
    w("  reading).  The honest decipherment-progress figure is therefore ~"
      f"{100*len(read_tier12)/n_core:.0f}%")
    w("  of the genuinely-lexical recurring core securely read -- far higher than")
    w(f"  the {100*13/n_all:.0f}% the raw 963-type inventory would suggest, because most of the")
    w("  inventory is unglossable names; but a clear MAJORITY of the lexical core")
    w("  remains either function-only or fully opaque.")
    w("")
    w("  THE REMAINING TARGET is concrete and SHORT: the ~"
      f"{len(opaque)}-type opaque list in")
    w("  Sec.5 (headed by the recurring admin/grain words and the unattached")
    w("  recurring forms), plus the function-placed-but-unglossed rubrics in")
    w("  CHANCERY/GRAIN-CLUSTER.  This is a few DOZEN forms, not a thousand -- a")
    w("  tractable, enumerable frontier.  HONEST CAVEAT (R416): the boundary is")
    w("  soft (AUC 0.75 + cutoff), some opaque targets are surely still names, and")
    w("  'reading' a CHANCERY/GRAIN rubric may mean recovering its FUNCTION, not a")
    w("  phonetic gloss -- LinA's lexical decipherment is mostly SEMANTIC-slot")
    w("  recovery, not sound-value translation (R350/R441).")
    w("")
    w(bar)
    w("END R446")
    w(bar)

    OUT_PATH.write_text("\n".join(_LINES) + "\n", encoding="utf-8")

    # ---- console headline ----
    print(f"WROTE {OUT_PATH}")
    print(f"threshold={threshold:.3f} (R444=12.840) TPR={tpr_at:.3f} TNR={tnr_at:.3f} "
          f"POS/NEG={len(pos_scores)}/{len(neg_scores)}")
    print(f"recurring={len(recurring)} single={len(single_sign)} "
          f"multi={len(multi_sign)} curatedPN={len(multi_pn)} "
          f"LEXICAL_CORE={len(lexical_core)}")
    print("domains: " + "  ".join(f"{d}={len(by_domain.get(d,[]))}" for d in order))
    print(f"coverage: TIER12={len(read_tier12)} ({100*len(read_tier12)/n_core:.0f}%)  "
          f"ANY={len(read_any)} ({100*len(read_any)/n_core:.0f}%)  "
          f"placed_unread={len(placed_unread)}  OPAQUE={len(opaque)} "
          f"({100*len(opaque)/n_core:.0f}%)")
    print(f"PN-score-flagged (sensitivity, not used)={len(pnlike_score)}")
    print("TOP-15 OPAQUE: " + ", ".join(f"{t}({freq[t]})"
          for t in opaque_ranked[:15]))


if __name__ == "__main__":
    main()
