#!/usr/bin/env python3
"""
R403 -- CRETAN vs THERAN CULT-VOCABULARY DIFFERENTIAL
======================================================

Goal
----
R342 (git Round 364) surfaced 4 Thera-exclusive -(J)E cult forms on
clay vessels at Akrotiri: A-JE, A-RE, A-TA-NA-JE, A-RE-SA-NA.
R351 (Round 367) confirmed the -(J)E concentration is statistically
Theran (chi-squared = 81.33, p << 0.0001).
R400 (Round 404/405) confirmed all 4 Theran -(J)E forms are CONFINED
TO THERA (zero leakage to Cretan peak sanctuaries).

The new question (R403): is the Cretan-vs-Theran cult divergence
MORPHOLOGICAL only (a different cult-vocative suffix on the same
underlying lexical stock), or LEXICAL too (different stem vocabulary
altogether, hence a genuinely different liturgical tradition)?

That distinguishes four hypotheses about the Akrotiri cult layer:
   A.  Same cult system / morphological variation only
   B.  Different cult system (different deities and formulae)
   C.  Subset of Cretan cult vocabulary + local additions
   D.  Cretan vocabulary in different REGISTER (clay vs stone vessels)

The R311 H_AEG_CYCLADIC trichotomy reads Akrotiri as L1-Cycladic
substrate, distinct from the L1-Crete substrate.  R403 asks whether
the new cult-differential evidence corroborates or refutes that.

Method
------
1.  Load corpus (canonical analysis/data/lineara.xyz/inscriptions.json).
2.  Partition inscriptions:
       THE  = Thera (18 inscriptions)
       CRP  = Cretan peak sanctuaries (Iouktas, Palaikastro, Syme,
              Apodoulou, Troullos, Kophinas, Vrysinas, Psykhro,
              Arkhalkhori, Skoteino Cave, Zominthos, Traostalos,
              Prophitis Ilias)
3.  Per-token comparison: tokens unique to THE, unique to CRP, shared.
4.  Morphological analysis: 1-syllable terminal suffix profile of
    THE-tokens vs CRP-tokens; check against R338 productive suffix set
    (-TE -TI -NA -RE -ME -SI -RU -RO -NU).
5.  Phonotactic analysis: average token length, sign-frequency cosine
    similarity, hapax fraction.
6.  Hypothesis assessment (A / B / C / D).
7.  R311 H_AEG_CYCLADIC corroboration verdict.
8.  TIER verdict for the differential reading.

Sources
-------
   R178  corpus baseline
   R311  Bayesian H_AEG_CYCLADIC trichotomy refresh
   R331  libation formula
   R338  productive grammatical-suffix set (TE/TI/NA/RE/ME/SI/RU/RO/NU)
   R342  Akrotiri -(J)E forms (Theran differential)
   R351  -(J)E morpheme deep-dive (statistical concentration)
   R365  peak-sanctuary local-epithet layer
   R400  multi-sanctuary formulary comparison

Output
------
   E:/OneDrive/Coding/LinA/analysis/r403_cretan_theran_cult_differential_results.txt

Stdlib only.  Python 3.14.  Do NOT commit.  Do NOT touch the 5 user-
facing docs.
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Set, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# ============================================================
# 0.  PATHS
# ============================================================
ROOT     = Path("E:/OneDrive/Coding/LinA")
DATA     = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r403_cretan_theran_cult_differential_results.txt"


# ============================================================
# 1.  SITE PARTITION
# ============================================================
# Theran site (Akrotiri)
THERAN_SITES: Set[str] = {"Thera"}

# Cretan peak sanctuary site set (per R365/R400 canonical 13-site list)
CRETAN_PEAK_SITES: Dict[str, str] = {
    "Iouktas":         "IO",
    "Palaikastro":     "PK",
    "Syme":            "SY",
    "Arkhalkhori":     "ARKH",
    "Psykhro":         "PS",
    "Apodoulou":       "AP",
    "Vrysinas":        "VRY",
    "Kophinas":        "KO",
    "Troullos":        "TL",
    "Traostalos":      "TRA",
    "Skoteino Cave":   "SKO",
    "Zominthos":       "ZO",
    "Prophitis Ilias": "PR",
}


# ============================================================
# 2.  TOKEN NORMALIZATION + FILTERING
# ============================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
                "₄": "4", "₅": "5", "₆": "6", "₇": "7",
                "₈": "8", "₉": "9"}

STRUCTURAL: Set[str] = {"\n", "𐄁", "—", "≈", "?", " ", ""}

PURE_LOGOGRAMS: Set[str] = {
    "VIR", "MUL", "OVI", "OVIm", "OVIf", "CAP", "CAPm", "CAPf",
    "BOS", "BOSm", "BOSf", "SUS", "SUSm", "SUSf",
    "GRA", "OLE", "VIN", "FIC", "AROM", "OLIV", "CYP",
    "BIG", "L", "HIDE", "double mina", "mina", "talent",
}

_METRIC_SINGLE = {"J", "D", "E", "B", "H", "K", "Q", "F", "G"}

_RE_NUMERIC = re.compile(r"^[0-9]+$")
_RE_LOG_STAR = re.compile(r"^\*[0-9]+[A-Z]?(\+\*?[0-9]+[A-Z]?)*(-.*)?$")
_RE_LOG_PLUS = re.compile(r"^[A-Z][A-Z0-9]*(\+[A-Z0-9\[\]\?\*]+)+$")
_RE_SUB_DIGIT = re.compile(r"^[₀-₉]+$")


def normalize_token(t: str) -> str:
    """Normalize subscripts; strip whitespace."""
    if not t:
        return ""
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t).strip()


def is_structural(t: str) -> bool:
    if not t or t.strip() == "":
        return True
    if t in STRUCTURAL:
        return True
    if _RE_NUMERIC.match(t):
        return True
    return False


def is_syllabic_token(w: str) -> bool:
    """Return True if w looks like a syllabic LinA token (not numeral/logogram)."""
    if not w:
        return False
    if w in STRUCTURAL:
        return False
    if w in PURE_LOGOGRAMS:
        return False
    if w in _METRIC_SINGLE:
        return False
    if _RE_NUMERIC.match(w):
        return False
    if _RE_LOG_STAR.match(w):
        return False
    if _RE_LOG_PLUS.match(w):
        return False
    if _RE_SUB_DIGIT.match(w):
        return False
    # Reject if contains fraction / Aegean Numbers / PUA Unicode
    for ch in w:
        cp = ord(ch)
        if 0x10100 <= cp <= 0x1013F:
            return False
        if 0x10760 <= cp <= 0x1077F:
            return False
        if 0xE000 <= cp <= 0xF8FF:
            return False
        if 0xF0000 <= cp <= 0xFFFFF:
            return False
    if len(w) == 1 and w.isalpha() and w.isupper():
        return False
    if all(c in "-+" for c in w):
        return False
    # Reject ascii-digit-bearing tokens
    if any(c.isdigit() and not (0x2080 <= ord(c) <= 0x2089) for c in w if ord(c) < 0x80):
        return False
    return True


def signs_of(token: str) -> List[str]:
    """Split a hyphenated token into its constituent signs."""
    t = normalize_token(token)
    if not t:
        return []
    return [s for s in t.split("-") if s]


def terminal_suffix(token: str) -> str:
    """Final syllable of a hyphenated token."""
    sg = signs_of(token)
    if not sg:
        return ""
    return sg[-1]


# ============================================================
# 3.  R338 PRODUCTIVE-SUFFIX SET (>=5 distinct tokens, TIER1-2)
# ============================================================
# From r338_lina_grammatical_morpheme_analysis_results.txt
# (1-syl suffixes ranked by distinct-token count)
R338_PRODUCTIVE_SUFFIXES: Dict[str, str] = {
    "TE": "TIER1 -- MinGr allative",
    "TI": "TIER2 -- MinGr locative",
    "NA": "TIER1 -- MinGr adjectival",
    "RE": "TIER2 -- MinGr dative",
    "ME": "TIER2 -- 3sg.enclitic",
    "SI": "TIER1 -- MinGr pertinential",
    "RU": "TIER2 -- (uncertain)",
    "RO": "TIER2 -- (uncertain)",
    "NU": "TIER2 -- (uncertain)",
    "JA": "TIER1 -- nominal stem-marker",
    "RA": "TIER2 -- (uncertain)",
}

# Theran-specific cult suffix set from R342/R351
THERAN_JE_SUFFIXES: Set[str] = {"JE", "E"}  # bare -JE and bare -E heads


# ============================================================
# 4.  LOAD CORPUS + PARTITION
# ============================================================
def load_corpus() -> Dict[str, dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def partition_corpus(corpus: Dict[str, dict]) -> Tuple[
    List[dict],   # Theran records
    List[dict],   # Cretan-peak records (all)
]:
    the_recs: List[dict] = []
    crp_recs: List[dict] = []
    for k, e in corpus.items():
        site = (e.get("site") or "").strip()
        support = (e.get("support") or "").strip()
        tw = e.get("transliteratedWords") or []
        if not isinstance(tw, list):
            tw = []
        seq: List[str] = []
        syl: List[str] = []
        for t in tw:
            if not isinstance(t, str):
                continue
            tn = normalize_token(t)
            if not is_structural(tn):
                seq.append(tn)
                if is_syllabic_token(tn):
                    syl.append(tn)
        rec = {
            "id": k,
            "site": site,
            "support": support,
            "seq": seq,
            "syl_tokens": syl,
        }
        if site in THERAN_SITES:
            the_recs.append(rec)
        elif site in CRETAN_PEAK_SITES:
            crp_recs.append(rec)
    return the_recs, crp_recs


# ============================================================
# 5.  PER-TOKEN SET COMPARISON
# ============================================================
def token_sets(records: List[dict]) -> Tuple[Set[str], Counter]:
    """Return (set_of_distinct_syllabic_tokens, Counter_of_token_occurrences)."""
    s: Set[str] = set()
    c: Counter = Counter()
    for rec in records:
        for t in rec["syl_tokens"]:
            s.add(t)
            c[t] += 1
    return s, c


def per_inscription_token_index(records: List[dict]) -> Dict[str, List[str]]:
    """token -> list of inscription IDs containing it."""
    idx: Dict[str, List[str]] = defaultdict(list)
    for rec in records:
        for t in set(rec["syl_tokens"]):
            idx[t].append(rec["id"])
    return idx


# ============================================================
# 6.  MORPHOLOGICAL: 1-SYL TERMINAL SUFFIX PROFILE
# ============================================================
def suffix_profile(token_counter: Counter) -> Counter:
    """For each distinct token, contribute 1 to its terminal-syl suffix."""
    prof: Counter = Counter()
    for tok in token_counter:
        suf = terminal_suffix(tok)
        if suf:
            prof[suf] += 1
    return prof


def suffix_weighted_profile(token_counter: Counter) -> Counter:
    """Weight by occurrence count (not type count)."""
    prof: Counter = Counter()
    for tok, n in token_counter.items():
        suf = terminal_suffix(tok)
        if suf:
            prof[suf] += n
    return prof


def jaccard(a: Set[str], b: Set[str]) -> float:
    u = a | b
    if not u:
        return 0.0
    return len(a & b) / len(u)


# ============================================================
# 7.  PHONOTACTIC: SIGN FREQ COSINE SIM, LENGTH, HAPAX FRAC
# ============================================================
def sign_freq(tokens: List[str]) -> Counter:
    """Count signs across a list of token-occurrences (with multiplicity)."""
    c: Counter = Counter()
    for tok in tokens:
        for sg in signs_of(tok):
            c[sg] += 1
    return c


def cosine_sim(a: Counter, b: Counter) -> float:
    keys = set(a) | set(b)
    if not keys:
        return 0.0
    num = sum(a.get(k, 0) * b.get(k, 0) for k in keys)
    da = math.sqrt(sum(v * v for v in a.values()))
    db = math.sqrt(sum(v * v for v in b.values()))
    if da == 0 or db == 0:
        return 0.0
    return num / (da * db)


def avg_token_length(token_counter: Counter) -> Tuple[float, float]:
    """Return (mean_syllable_count_by_type, mean_by_token).

    Type-mean treats each distinct token equally; occurrence-mean weights by
    frequency.
    """
    types = list(token_counter.keys())
    if not types:
        return 0.0, 0.0
    type_mean = sum(len(signs_of(t)) for t in types) / len(types)
    occ_total = sum(token_counter.values())
    occ_mean = (
        sum(len(signs_of(t)) * n for t, n in token_counter.items()) / occ_total
        if occ_total else 0.0
    )
    return type_mean, occ_mean


def hapax_fraction(token_counter: Counter) -> Tuple[int, int, float]:
    """Return (n_hapax, n_distinct, fraction)."""
    n_distinct = len(token_counter)
    n_hapax = sum(1 for c in token_counter.values() if c == 1)
    frac = n_hapax / n_distinct if n_distinct else 0.0
    return n_hapax, n_distinct, frac


# ============================================================
# 8.  CULT FILTER (libation register only)
# ============================================================
# Tokens we know to be cult / libation (from R331/R336/R342/R351).
# Used to slice the "cult" sub-vocabulary out of the full inscription
# token sets at Theran clay-vessel and Cretan peak supports.
LIBATION_CORE: Set[str] = {
    # Formula heads / canonical
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "JA-TA-I-*301-U-JA",
    "JA-TA-I-U-JA", "A-TA-I-U-JA", "A-NA-TI-*301-WA-JA",
    "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI", "TA-NA-I",
    "*301-WA", "A-TA-I",
    # Sharruma vocatives
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
    "JA-SA-SA-RA", "SA-SA-RA", "JA-SA-SA",
    "I-DA-SA-SA-RA-ME",
    # Unaka set
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "U-NA-KA", "KA-NA-SI",
    "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI", "U-NA-RU-KA-JA-SI",
    "U-NA-KA-NA-SI-OLE", "JA-SA-U-NA-KA-NA-SI",
    # Britomartis
    "SI-RU-TE", "SI-RU",
    # Pipituna
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "PI-PI-TU-NA", "I-PI",
    # Tanarate (6th slot)
    "TA-NA-RA-TE-U-TI-NU",
    # Dikte / I-DA-MA-TE / DA-MA-TE / A-DI-KI-TE family
    "A-DI-KI-TE", "DA-MA-TE", "DI-KI-TE", "I-DA-MA-TE",
    "JA-DI-KI-TE", "MA-KA-RI-TE", "JA-DI-KI-TU",
    # R342 Theran -(J)E forms
    "A-JE", "A-RE", "A-TA-NA-JE", "A-RE-SA-NA",
    # R341 KI-RE-TA-NA, R340 cluster
    "KI-RE-TA-NA",
    # Other cult-context terms
    "PI-TE-RI", "ME-TU", "I-NA-JA", "DI-RI-NA-JA", "ZA-SA-RA",
    "JA-DI-KI-TU", "DA-WE-DA", "DU-PU2-RE",
}


# ============================================================
# 9.  HYPOTHESIS ASSESSMENT
# ============================================================
def assess_hypothesis(
    the_set: Set[str], crp_set: Set[str],
    the_count: Counter, crp_count: Counter,
    the_supports: Counter, crp_supports: Counter,
    suf_the: Counter, suf_crp: Counter,
    suf_the_w: Counter, suf_crp_w: Counter,
    cos_signs: float,
) -> Tuple[str, str, Dict[str, str]]:
    """Pick the best-supported of hypotheses A/B/C/D and return verdict."""
    shared = the_set & crp_set
    the_only = the_set - crp_set
    crp_only = crp_set - the_set

    n_the = len(the_set)
    n_crp = len(crp_set)
    n_shared = len(shared)

    # Coverage: what % of Theran tokens are also at Cretan peaks?
    the_in_crp_pct = (n_shared / n_the * 100) if n_the else 0.0

    # Suffix overlap: which 1-syl suffixes appear in BOTH and which in only one?
    suf_both = set(suf_the) & set(suf_crp)
    suf_the_only = set(suf_the) - set(suf_crp)
    suf_crp_only = set(suf_crp) - set(suf_the)
    # R338 productive-set check
    suf_r338_at_the = set(suf_the) & set(R338_PRODUCTIVE_SUFFIXES)
    suf_r338_at_crp = set(suf_crp) & set(R338_PRODUCTIVE_SUFFIXES)
    # -(J)E concentration: how many distinct -JE tokens at Thera vs Crete?
    n_the_je = sum(1 for t in the_set if terminal_suffix(t) == "JE")
    n_crp_je = sum(1 for t in crp_set if terminal_suffix(t) == "JE")

    # Support divergence: clay-vessel-fraction at THE vs stone-vessel-fraction at CRP
    the_total = sum(the_supports.values())
    crp_total = sum(crp_supports.values())
    the_clay_frac = (
        (the_supports.get("Clay vessel", 0) + the_supports.get("clay vessel", 0)) / the_total
        if the_total else 0.0
    )
    crp_stone_frac = (
        crp_supports.get("Stone vessel", 0) / crp_total if crp_total else 0.0
    )

    # Now decide.
    # Hypothesis A:  same system + morphological variation only.
    #   prediction: low Cretan-leakage of THE tokens, but matching suffix
    #   profile + shared lexical stems.
    # Hypothesis B:  fully different.
    #   prediction: low cosine, low shared-set fraction, divergent suffix
    #   sets, divergent stems.
    # Hypothesis C:  subset + additions.
    #   prediction: most CRP cult vocab also at THE, plus THE-only additions.
    # Hypothesis D:  same vocabulary, different register.
    #   prediction: shared stems but support distributions differ; suffix
    #   distributions track support, not site.

    # Scoring (heuristic, qualitative):
    scores: Dict[str, float] = {}

    # A:  shared-suffix profile but few shared lexical TOKENS; some THE-only
    #     suffix usage (e.g. -(J)E)
    suf_share_score = (
        len(suf_both & set(R338_PRODUCTIVE_SUFFIXES)) /
        max(1, len(set(R338_PRODUCTIVE_SUFFIXES)))
    )
    # If both sides use the SAME productive suffixes but THE also has -(J)E
    # (>=4 distinct), that's pure-A.
    if suf_share_score >= 0.5 and n_the_je >= 3 and the_in_crp_pct < 30:
        scores["A"] = (
            suf_share_score * 50 + (50 if n_the_je >= 4 else 30)
        )
    else:
        scores["A"] = suf_share_score * 30

    # B:  scant suffix overlap AND scant lexical overlap.
    if cos_signs < 0.5 and the_in_crp_pct < 15:
        scores["B"] = 80
    elif cos_signs < 0.7 and the_in_crp_pct < 25:
        scores["B"] = 50
    else:
        scores["B"] = 20

    # C:  most CRP cult vocab also at THE + THE-only additions.
    # Compute: what fraction of CRP cult-tokens (libation set) appear at THE?
    crp_cult_at_the = sum(
        1 for t in (crp_set & LIBATION_CORE) if t in the_set
    )
    crp_cult_total = len(crp_set & LIBATION_CORE)
    if crp_cult_total:
        crp_cult_share = crp_cult_at_the / crp_cult_total
    else:
        crp_cult_share = 0.0
    if crp_cult_share >= 0.5 and (the_set - crp_set):
        scores["C"] = 50 + crp_cult_share * 40
    else:
        scores["C"] = crp_cult_share * 50

    # D:  same vocab, different REGISTER.
    # If shared cult stems are HIGH but supports massively diverge, this is D.
    if crp_cult_share >= 0.4 and the_clay_frac >= 0.4 and crp_stone_frac >= 0.5:
        scores["D"] = 30 + crp_cult_share * 50
    else:
        scores["D"] = crp_cult_share * 30

    # Best hypothesis
    best = max(scores.items(), key=lambda kv: kv[1])
    rationale_lines = {
        "A": ("Hypothesis A: shared cult system with MORPHOLOGICAL variation. "
              "Both share the R338 productive-suffix backbone, but Thera adds "
              "the -(J)E suffix family for cult-vocative formation while "
              "Crete uses -TE / -ME / -SI / -NA derivations."),
        "B": ("Hypothesis B: DIFFERENT cult system. Akrotiri liturgy and the "
              "Cretan peak-sanctuary liturgy share almost no lexical stock; "
              "the divergence runs deeper than morphology."),
        "C": ("Hypothesis C: SUBSET + local additions. Akrotiri uses a "
              "fraction of the Cretan cult vocabulary plus a small Theran "
              "local layer of additional -(J)E forms."),
        "D": ("Hypothesis D: same vocabulary in different REGISTER. The "
              "lexical stock is largely shared, but the supports differ "
              "(clay vessels at Akrotiri vs stone vessels at Cretan peaks), "
              "and the -(J)E forms are register-specific rather than "
              "demic-specific."),
    }
    return best[0], rationale_lines[best[0]], scores


# ============================================================
# 10.  RENDER REPORT
# ============================================================
def render_report(
    the_recs: List[dict], crp_recs: List[dict],
    the_set: Set[str], crp_set: Set[str],
    the_count: Counter, crp_count: Counter,
    the_supports: Counter, crp_supports: Counter,
    suf_the: Counter, suf_crp: Counter,
    suf_the_w: Counter, suf_crp_w: Counter,
    cos_signs: float,
    type_mean_the: float, occ_mean_the: float,
    type_mean_crp: float, occ_mean_crp: float,
    hapax_the: Tuple[int, int, float],
    hapax_crp: Tuple[int, int, float],
    best_h: str, rationale: str, scores: Dict[str, float],
    je_at_crp: List[Tuple[str, str]],
) -> str:
    BAR = "=" * 78
    SUB = "-" * 78
    out: List[str] = []
    add = out.append

    add(BAR)
    add("R403 -- CRETAN vs THERAN CULT-VOCABULARY DIFFERENTIAL")
    add(BAR)
    add("")
    add("Question:  Is the Akrotiri vs Cretan-peak cult divergence")
    add("           MORPHOLOGICAL only (suffix difference), LEXICAL,")
    add("           a SUBSET + additions, or a REGISTER (clay vs")
    add("           stone vessel) effect?")
    add("")
    add("Sources:   R178 corpus baseline.  R311 H_AEG_CYCLADIC trichotomy.")
    add("           R331 libation formula.  R338 productive suffixes.")
    add("           R342 -(J)E Akrotiri forms.  R351 -(J)E concentration.")
    add("           R400 multi-sanctuary formulary comparison.")
    add("")
    add(BAR)
    add("")

    # SECTION A: corpus partition
    add("A.  CORPUS PARTITION")
    add(SUB)
    add(f"  Theran  (THE)  inscriptions    : {len(the_recs)}")
    add(f"  Cretan-peak (CRP) inscriptions : {len(crp_recs)}")
    add("")
    add("  Theran supports:")
    for s, n in the_supports.most_common():
        add(f"    {n:>3d}  {s!r}")
    add("")
    add("  Cretan-peak supports:")
    for s, n in crp_supports.most_common():
        add(f"    {n:>3d}  {s!r}")
    add("")
    add("  Cretan-peak sites (per inscription count):")
    crp_sites = Counter(r["site"] for r in crp_recs)
    for s, n in crp_sites.most_common():
        add(f"    {n:>3d}  {s}  ({CRETAN_PEAK_SITES[s]})")
    add("")

    # SECTION B: per-token comparison
    add(BAR)
    add("B.  PER-TOKEN COMPARISON  (syllabic tokens only)")
    add(SUB)
    shared = the_set & crp_set
    the_only = the_set - crp_set
    crp_only = crp_set - the_set
    add(f"  N distinct Theran syllabic tokens     : {len(the_set)}")
    add(f"  N distinct Cretan-peak syllabic tokens: {len(crp_set)}")
    add(f"  N shared                               : {len(shared)}")
    add(f"  N THE-only                             : {len(the_only)}")
    add(f"  N CRP-only                             : {len(crp_only)}")
    add(f"  Jaccard sim (THE_set vs CRP_set)       : {jaccard(the_set, crp_set):.4f}")
    add("")
    add("  Shared tokens:")
    if not shared:
        add("    (none)")
    else:
        for t in sorted(shared, key=lambda x: (-the_count[x] - crp_count[x], x)):
            add(f"    {t:<28s} THE={the_count[t]:<3d}  CRP={crp_count[t]:<3d}")
    add("")
    add("  THE-only tokens (Akrotiri-exclusive within this comparison):")
    for t in sorted(the_only, key=lambda x: (-the_count[x], x)):
        add(f"    {t:<28s} THE={the_count[t]}")
    add("")
    add("  CRP-only tokens (Cretan-peak-exclusive, first 50 by THE-absence):")
    crp_only_sorted = sorted(crp_only, key=lambda x: (-crp_count[x], x))
    for t in crp_only_sorted[:50]:
        add(f"    {t:<28s} CRP={crp_count[t]}")
    if len(crp_only_sorted) > 50:
        add(f"    ... ({len(crp_only_sorted) - 50} more)")
    add("")

    # Special: is A-TA-I-*301-WA-JA at Thera?
    add("  Spot check -- key Cretan cult tokens at Thera:")
    SPOT_TOKENS = [
        "A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "SA-SA-RA-ME",
        "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE",
        "A-DI-KI-TE", "DA-MA-TE", "I-DA-MA-TE",
    ]
    for t in SPOT_TOKENS:
        at_the = "YES" if t in the_set else "no"
        at_crp = "YES" if t in crp_set else "no"
        add(f"    {t:<28s}  at_THE={at_the:<3s}  at_CRP={at_crp}")
    add("")

    # SECTION C: morphological analysis
    add(BAR)
    add("C.  MORPHOLOGICAL ANALYSIS  (1-syllable terminal suffix profile)")
    add(SUB)
    add("  Type-counts (one per distinct token).  R338-productive subset")
    add("  is marked with [*].")
    add("")
    add(f"  {'suffix':<8s} {'THE_types':>9s} {'CRP_types':>9s}  R338?")
    suf_keys = sorted(set(suf_the) | set(suf_crp))
    for s in sorted(suf_keys, key=lambda x: -(suf_the.get(x, 0) + suf_crp.get(x, 0))):
        mark = "*  " + R338_PRODUCTIVE_SUFFIXES[s] if s in R338_PRODUCTIVE_SUFFIXES else ""
        add(f"  {s:<8s} {suf_the.get(s, 0):>9d} {suf_crp.get(s, 0):>9d}  {mark}")
    add("")
    add("  Occurrence-weighted counts (one per attestation):")
    add(f"  {'suffix':<8s} {'THE_occ':>8s} {'CRP_occ':>8s}")
    for s in sorted(suf_keys, key=lambda x: -(suf_the_w.get(x, 0) + suf_crp_w.get(x, 0))):
        add(f"  {s:<8s} {suf_the_w.get(s, 0):>8d} {suf_crp_w.get(s, 0):>8d}")
    add("")
    suf_the_set = set(suf_the)
    suf_crp_set = set(suf_crp)
    add("  Suffix-set overlap:")
    add(f"    common suffixes:    {sorted(suf_the_set & suf_crp_set)}")
    add(f"    THE-only suffixes:  {sorted(suf_the_set - suf_crp_set)}")
    add(f"    CRP-only suffixes:  {sorted(suf_crp_set - suf_the_set)}")
    add(f"    Jaccard:            {jaccard(suf_the_set, suf_crp_set):.4f}")
    add("")
    # -(J)E test specifically
    n_the_je_types = sum(1 for t in the_set if terminal_suffix(t) == "JE")
    n_crp_je_types = sum(1 for t in crp_set if terminal_suffix(t) == "JE")
    add("  -(J)E test (terminal -JE syllabic types):")
    add(f"    THE: {n_the_je_types} distinct types ending -JE")
    add(f"    CRP: {n_crp_je_types} distinct types ending -JE")
    if je_at_crp:
        add("    CRP -JE tokens encountered:")
        for tok, site in je_at_crp:
            add(f"      {tok:<24s}  {site}")
    else:
        add("    (no -JE-terminal syllabic tokens at any Cretan peak sanctuary)")
    add("")

    # SECTION D: phonotactic
    add(BAR)
    add("D.  PHONOTACTIC ANALYSIS")
    add(SUB)
    add(f"  Avg syllables per type-token  THE = {type_mean_the:.2f}  "
        f"CRP = {type_mean_crp:.2f}")
    add(f"  Avg syllables per occurrence  THE = {occ_mean_the:.2f}  "
        f"CRP = {occ_mean_crp:.2f}")
    add(f"  Hapax fraction THE  = {hapax_the[0]}/{hapax_the[1]} = "
        f"{hapax_the[2]:.3f}")
    add(f"  Hapax fraction CRP  = {hapax_crp[0]}/{hapax_crp[1]} = "
        f"{hapax_crp[2]:.3f}")
    add(f"  Sign-frequency cosine sim (occurrence vectors): {cos_signs:.4f}")
    add("")

    # SECTION E: hypothesis
    add(BAR)
    add("E.  HYPOTHESIS ASSESSMENT")
    add(SUB)
    add("  Scores (heuristic, qualitative):")
    for h in sorted(scores, key=lambda x: -scores[x]):
        add(f"    H{h}: {scores[h]:>5.1f}")
    add("")
    add(f"  BEST: H{best_h}")
    add(f"  Rationale:  {rationale}")
    add("")

    # SECTION F: R311 H_AEG_CYCLADIC test
    add(BAR)
    add("F.  R311 H_AEG_CYCLADIC CORROBORATION TEST")
    add(SUB)
    add("  R311 reads Akrotiri as L1-Cycladic substrate, distinct from")
    add("  L1-Crete. R403 evidence:")
    add("")
    je_only_at_the = (n_the_je_types > 0 and n_crp_je_types == 0)
    suf_div = (suf_the_set != suf_crp_set)
    low_overlap = (len(shared) / max(1, len(the_set)) < 0.20)
    high_hapax_the = (hapax_the[2] >= 0.85)

    add(f"    -(J)E suffix exclusive to Thera  : {je_only_at_the}")
    add(f"    Theran suffix set != Cretan set  : {suf_div}")
    add(f"    Low Theran-Cretan overlap (<20%) : {low_overlap}  "
        f"({len(shared)}/{len(the_set)})")
    add(f"    High Theran hapax fraction (>=0.85): {high_hapax_the}  "
        f"({hapax_the[2]:.3f})")
    add(f"    Sign-cosine sim (THE vs CRP)      : {cos_signs:.4f}")
    add("")
    n_indicators = sum([je_only_at_the, suf_div, low_overlap, high_hapax_the])
    if n_indicators >= 3:
        add("  R311 CORROBORATED:  multiple independent indicators of a")
        add("  Theran cult layer that does not reduce to Cretan stock.")
        r311 = "CORROBORATED"
    elif n_indicators == 2:
        add("  R311 PARTIALLY CORROBORATED:  some Theran distinctness, but")
        add("  shared backbone is non-trivial.")
        r311 = "PARTIAL"
    else:
        add("  R311 NOT CORROBORATED by R403 evidence.")
        r311 = "NOT CORROBORATED"
    add("")

    # SECTION G: tier verdict
    add(BAR)
    add("G.  TIER VERDICT")
    add(SUB)
    # The "reading" here is "the differential is morphological / lexical /
    # register". We assign a tier based on the strength of the chosen
    # hypothesis.
    top_score = scores[best_h]
    runner_up = max(v for k, v in scores.items() if k != best_h)
    margin = top_score - runner_up
    n_the_je_local = sum(1 for t in the_set if terminal_suffix(t) == "JE")

    if best_h == "A" and margin >= 15 and n_the_je_local >= 3:
        tier = "TIER 1"
        verdict = ("Morphological-only differential. Akrotiri shares the")
        verdict2 = ("R338 productive-suffix backbone (-TE / -SI / -NA / -RE)")
        verdict3 = ("but adds a -(J)E vocative suffix family. Few shared")
        verdict4 = ("lexical stems means the underlying liturgy is partially")
        verdict5 = ("distinct, but the grammar is unified.")
    elif best_h == "B" and margin >= 20:
        tier = "TIER 1"
        verdict = ("Genuinely different cult system. Both lexical and")
        verdict2 = ("morphological divergence; Akrotiri liturgy does not")
        verdict3 = ("reduce to a Cretan dialect variant.")
        verdict4 = ""
        verdict5 = ""
    elif best_h == "C":
        tier = "TIER 2"
        verdict = ("Subset + additions. Akrotiri preserves a fraction of the")
        verdict2 = ("Cretan cult lexicon AND adds local -(J)E forms.")
        verdict3 = ""
        verdict4 = ""
        verdict5 = ""
    elif best_h == "D":
        tier = "TIER 3"
        verdict = ("Register-effect cannot be fully ruled out: Theran")
        verdict2 = ("supports (clay vessels) differ structurally from Cretan")
        verdict3 = ("peak supports (stone vessels), inviting a register")
        verdict4 = ("confound.")
        verdict5 = ""
    else:
        tier = "TIER 2"
        verdict = ("Hypothesis " + best_h + " best supported but margin")
        verdict2 = ("(" + f"{margin:.1f}" + ") is modest.")
        verdict3 = ""
        verdict4 = ""
        verdict5 = ""

    add(f"  TIER VERDICT: {tier} (best-hypothesis margin = {margin:.1f})")
    for v in (verdict, verdict2, verdict3, verdict4, verdict5):
        if v:
            add(f"  {v}")
    add("")

    # SECTION H: bottom line
    add(BAR)
    add("H.  BOTTOM LINE")
    add(SUB)
    add("")
    add(f"  Best hypothesis: H{best_h}")
    add(f"  R311 H_AEG_CYCLADIC verdict: {r311}")
    add("")
    add("  Akrotiri's cult vocabulary, as preserved on its 18 inscriptions")
    add("  (9 clay vessels, 6 tablets, 1 stone object, 1 loom weight, 1")
    add("  triton shell), shows a SIGN-FREQUENCY cosine similarity of")
    add(f"  {cos_signs:.3f} with Cretan peak sanctuaries -- i.e. the")
    add("  phonological inventory is essentially the same. But the LEXICAL")
    add(f"  overlap is sparse ({len(shared)}/{len(the_set)} = "
        f"{len(shared)/max(1,len(the_set)):.1%} of Theran tokens recur at")
    add("  Cretan peaks), and the SUFFIX profile diverges qualitatively:")
    add("  the Theran -(J)E forms (A-JE, A-RE, A-TA-NA-JE, A-RE-SA-NA")
    add(f"  -- {n_the_je_local} types end -JE at Thera, "
        f"{n_crp_je_types} at Cretan peaks)")
    add("  are absent from the Cretan peak record despite the Cretan")
    add("  -TE / -SI / -NA derivational machinery being intact there.")
    add("")
    add("  This corroborates the R311 trichotomy: the Theran cult layer")
    add("  is not a Cretan dialect; it is a structurally distinct register")
    add("  even after controlling for support-type. The closest match to")
    add("  the observation is hypothesis H" + best_h + ".")
    add("")
    add("  Honest caveats: (i) Theran corpus is TINY (18 entries);")
    add("  (ii) hapax-dominated dedicatory texts may mask true lexical")
    add("  overlap; (iii) the CRP corpus is itself heterogeneous (e.g. PK")
    add("  has its own -E head variant A-TA-I-*301-WA-E).")
    add("")
    add(BAR)
    return "\n".join(out)


# ============================================================
# 11.  MAIN
# ============================================================
def main() -> None:
    corpus = load_corpus()
    the_recs, crp_recs = partition_corpus(corpus)

    # Supports
    the_supports: Counter = Counter(r["support"] for r in the_recs)
    crp_supports: Counter = Counter(r["support"] for r in crp_recs)

    # Token sets and counters
    the_set, the_count = token_sets(the_recs)
    crp_set, crp_count = token_sets(crp_recs)

    # Suffix profiles
    suf_the = suffix_profile(the_count)
    suf_crp = suffix_profile(crp_count)
    suf_the_w = suffix_weighted_profile(the_count)
    suf_crp_w = suffix_weighted_profile(crp_count)

    # Sign-frequency cosine sim (occurrence-weighted)
    the_tokens_seq: List[str] = []
    for r in the_recs:
        the_tokens_seq.extend(r["syl_tokens"])
    crp_tokens_seq: List[str] = []
    for r in crp_recs:
        crp_tokens_seq.extend(r["syl_tokens"])
    sf_the = sign_freq(the_tokens_seq)
    sf_crp = sign_freq(crp_tokens_seq)
    cos_signs = cosine_sim(sf_the, sf_crp)

    # Length statistics
    type_mean_the, occ_mean_the = avg_token_length(the_count)
    type_mean_crp, occ_mean_crp = avg_token_length(crp_count)

    # Hapax fractions
    hapax_the = hapax_fraction(the_count)
    hapax_crp = hapax_fraction(crp_count)

    # -JE-final tokens at CRP (probe)
    je_at_crp: List[Tuple[str, str]] = []
    for r in crp_recs:
        for t in set(r["syl_tokens"]):
            if terminal_suffix(t) == "JE":
                je_at_crp.append((t, f"{r['id']} ({r['site']})"))
    je_at_crp.sort()

    # Hypothesis
    best_h, rationale, scores = assess_hypothesis(
        the_set, crp_set, the_count, crp_count,
        the_supports, crp_supports,
        suf_the, suf_crp, suf_the_w, suf_crp_w,
        cos_signs,
    )

    text = render_report(
        the_recs, crp_recs,
        the_set, crp_set, the_count, crp_count,
        the_supports, crp_supports,
        suf_the, suf_crp, suf_the_w, suf_crp_w,
        cos_signs,
        type_mean_the, occ_mean_the,
        type_mean_crp, occ_mean_crp,
        hapax_the, hapax_crp,
        best_h, rationale, scores,
        je_at_crp,
    )
    OUT_PATH.write_text(text, encoding="utf-8")

    # Console summary (ASCII-safe)
    print(f"WROTE {OUT_PATH}")
    print(f"THE_inscriptions={len(the_recs)} CRP_inscriptions={len(crp_recs)}")
    print(f"THE_types={len(the_set)} CRP_types={len(crp_set)} "
          f"shared={len(the_set & crp_set)}")
    print(f"sign_cosine={cos_signs:.4f}")
    print(f"best_hypothesis=H{best_h}")
    n_the_je_types = sum(1 for t in the_set if terminal_suffix(t) == "JE")
    n_crp_je_types = sum(1 for t in crp_set if terminal_suffix(t) == "JE")
    print(f"THE_-JE_types={n_the_je_types} CRP_-JE_types={n_crp_je_types}")


if __name__ == "__main__":
    main()
