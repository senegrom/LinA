"""
SOCIOLINGUISTIC REGISTER ANALYSIS
=================================
Round 51 follow-on.  R49 T2 already showed semantic-category asymmetry:
6/6 LOOSE cognates concentrate in cultic/prestige/technical vocabulary.
This script formalises that finding as a register-distinction test --
does the LA corpus actually split into ADMIN vs CULTIC registers, and
does the Tyrsenian areal-contact signal concentrate in the cultic
register specifically?

Algorithm
---------
1.  Build per-inscription register tags from inscription metadata:
       ADMIN     -- clay tablets, accounting commodity lists, KU-RO totals
       CULTIC    -- libation tables, stone vessels, votive inscriptions
                    with the libation formula
       BOUNDARY  -- sealings, nodules, roundels, isolated graffiti
       UNCLEAR   -- residual

2.  For every glossary lemma (STRICT and LOOSE Tyrsenian markers +
    high-confidence Minoan items) classify which register(s) it
    appears in (register-exclusive vs cross-register).

3.  Compute per-register Tyrsenian-likelihood:
       - cognate STRICT-survivor counts: admin vs cultic vs boundary
       - case-suffix attestation counts: admin vs cultic vs boundary
       - chi-square of register x Tyrsenian-likelihood

4.  Per-register Bayesian update: P(H_TYR | E_admin) vs
    P(H_TYR | E_cultic), starting from a flat prior 0.5 and updating
    on the observed concentration.

5.  Targeted predictions:
       - JA-SA-SA-RA-MA family (theonym): cultic exclusively?
       - U-NA-(RU-)KA-NA-SI libation verb: cultic exclusively?
       - 3 STRICT cognates SI-KA, MA-RU, A-TA-RE: semantic register?
       - 3 STRICT suffixes -SI, -TI, -NA: register-uniform or differential?

6.  Cross-register usage check: do "admin" words appear in cultic
    contexts?  This would weaken the register-distinction claim.

7.  Honest verdict.

Stdlib only.  UTF-8.  Outputs:
   analysis/sociolinguistic_register_analysis_results.txt
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple, Set

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "sociolinguistic_register_analysis_results.txt"


# ---------------------------------------------------------------------------
# Pre-registered markers (carried forward from R49 T2 / six_cognates_strict_audit)
# ---------------------------------------------------------------------------
STRICT_COGNATES = ["SI-KA", "MA-RU", "A-TA-RE"]
LOOSE_COGNATES = ["SI-KA", "MU-RU", "MA-RU", "A-I", "KA-PA", "A-TA-RE"]
STRICT_CASE_SUFFIXES = ["SI", "TI", "NA"]
LOOSE_CASE_SUFFIXES = ["SI", "TI", "NA", "TE", "RE"]

# Theonym family + libation formula tokens (pre-registered "obviously cultic")
THEONYM_FAMILY = [
    "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "A-SA-SA-RA",
    "JA-SA-SA-RA-MA", "JA-SA-SA-RA-MA-NA", "JA-SA-SA-RA-MA-A-NA",
    "JA-SA-SA-RA-MA-NE",
    "I-DA-MA-TE", "DA-MA-TE",
]
LIBATION_VERBS = [
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-JA-SI",
    "JA-DI-KI-TU",
]
LIBATION_OPENERS = [
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-DE-KA",
    "TA-NA-I-*301-TI", "TA-NA-I-*301", "A-TA-I-*301",
]

# Admin-canonical lemmata (KU-RO checked separately; functional headers)
ADMIN_CANON = [
    "KU-RO", "PO-TO-KU-RO", "KI-RO",
    "SA-RA2", "A-DU", "JE-DI", "KA-PA",
    "DA-QE-RA", "MA-KA-RI-TE",
    "KU-PA3-NU", "MA-DI", "SA-RU", "DA-RI-DA", "DA-RE",
    "KU-NI-SU", "KI-DA-RO",
]

# Lemma -> R49 semantic class (cultic / prestige / technical / basic ...)
COGNATE_CLASS = {
    "SI-KA":   "technical",
    "MA-RU":   "prestige",
    "A-TA-RE": "cultic",
    "MU-RU":   "cultic",
    "A-I":     "cultic",
    "KA-PA":   "technical",
}


# ---------------------------------------------------------------------------
# Register classifier
# ---------------------------------------------------------------------------
# We tag each INSCRIPTION as ADMIN / CULTIC / BOUNDARY / UNCLEAR based
# on (support, presence of commodity logograms, presence of libation
# tokens).
# This is genre-based, not language-based; the *contents* may then
# spread freely across registers (that is the empirical question).

COMMODITY_LOGOGRAMS = {
    "OLE", "OLE+A", "OLE+E", "OLE+U", "OLE+QE", "OLE+DI", "OLE+RA",
    "OLE+TI", "OLE+TU",
    "OLIV", "GRA", "GRA+A", "GRA+PA", "GRA+SE",
    "VIN", "VIN+A", "VIN+PA",
    "VIR", "MUL", "PUG", "OVIS", "OVISF", "OVISM", "CAP", "CAPF", "CAPM",
    "BOS", "BOSF", "BOSM", "SUS", "EQU",
    "FIC", "FIC+KU", "CYP", "NI", "TELA", "VAS",
    "AROM", "HORD",
    "I-GRA+PA",
}

LIBATION_TOKENS: Set[str] = set()
for fam in (THEONYM_FAMILY, LIBATION_VERBS, LIBATION_OPENERS):
    for t in fam:
        LIBATION_TOKENS.add(t)


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------
def is_useful_word(w: str) -> bool:
    if not isinstance(w, str):
        return False
    w = w.strip()
    return bool(re.match(r"^[A-Z][A-Z0-9*\-+]+$", w))


def normalize_word(w: str) -> str:
    return (
        w.strip().upper()
        .replace("₀", "0").replace("₁", "1").replace("₂", "2")
        .replace("₃", "3").replace("₄", "4").replace("₅", "5")
    )


def safe_div(a: float, b: float) -> float:
    return a / b if b > 0 else 0.0


def fmt_pct(x: float) -> str:
    return f"{100*x:5.2f}%"


def fmt_bf(bf: float) -> str:
    if math.isinf(bf):
        return "inf"
    if bf >= 1e6 or (bf > 0 and bf < 1e-3):
        return f"{bf:.2e}"
    return f"{bf:.4f}"


def chi_square_p(chi2: float, df: int) -> float:
    """Wilson-Hilferty approximation to survival of chi-square."""
    if chi2 <= 0 or df <= 0:
        return 1.0
    h = (chi2 / df) ** (1 / 3)
    z = (h - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
    return 0.5 * math.erfc(z / math.sqrt(2))


# ---------------------------------------------------------------------------
# Build register tags
# ---------------------------------------------------------------------------
def classify_inscription(insc: dict) -> Tuple[str, dict]:
    """
    Return (register_tag, diagnostics_dict).

    Register tag in {"ADMIN", "CULTIC", "BOUNDARY", "UNCLEAR"}.
    """
    support_raw = (insc.get("support", "") or "").strip()
    support = support_raw.lower()
    words_raw = insc.get("transliteratedWords", []) or []
    words_norm = [normalize_word(w) for w in words_raw if isinstance(w, str)]

    has_commodity = any(w in COMMODITY_LOGOGRAMS for w in words_norm) or \
                    any("OLE" in w or "GRA" in w or "VIN" in w or "FIC" in w
                        for w in words_norm if "+" in w)
    has_kuro = "KU-RO" in words_norm or "PO-TO-KU-RO" in words_norm
    has_kiro = "KI-RO" in words_norm
    has_libation_token = any(w in LIBATION_TOKENS for w in words_norm)
    # Substring match for libation openers (handles e.g. A-TA-I-*301-XX-YY)
    has_libation_substr = any(
        w.startswith("A-TA-I-*301") or w.startswith("TA-NA-I-*301")
        for w in words_norm
    )
    has_theonym_substr = any(
        "JA-SA-SA-RA" in w or "A-SA-SA-RA" in w or "I-DA-MA-TE" in w
        for w in words_norm
    )

    diag = {
        "support_raw": support_raw,
        "has_commodity": has_commodity,
        "has_kuro": has_kuro,
        "has_kiro": has_kiro,
        "has_libation_token": has_libation_token or has_libation_substr,
        "has_theonym": has_theonym_substr,
        "n_words": len(words_norm),
    }

    # Boundary: sealings / nodules / roundels / direct seal impressions /
    # graffiti / isolated single-word ostraca.
    if any(k in support for k in
           ["nodule", "noduli", "nodulus", "roundel", "seal", "sealing"]):
        return ("BOUNDARY", diag)
    if any(k in support for k in ["graffito", "graffiti"]):
        return ("BOUNDARY", diag)

    # Cultic: libation tables / stone vessels / votive bronzes /
    # stone ladles / explicit libation-formula tokens.
    cultic_supports = [
        "libation", "stone vessel", "stone ladle", "ladle",
        "stone bowl", "stone altar", "altar", "vessel",
        "bronze", "axe", "votive", "pithos",
    ]
    if any(k in support for k in cultic_supports):
        return ("CULTIC", diag)
    if has_libation_token or has_libation_substr or has_theonym_substr:
        # Even on an atypical support, the libation/theonym tokens are
        # explicit cultic register signals.
        return ("CULTIC", diag)

    # Admin: clay tablets with commodity logograms, KU-RO totals, or
    # KI-RO deficits.
    if support == "tablet" or "tablet" in support:
        if has_commodity or has_kuro or has_kiro:
            return ("ADMIN", diag)
        # A clay tablet without commodity tokens or KU-RO is still
        # most plausibly admin (Hagia Triada bookkeeping); keep ADMIN.
        return ("ADMIN", diag)

    if has_commodity or has_kuro or has_kiro:
        return ("ADMIN", diag)

    return ("UNCLEAR", diag)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    with CORPUS.open("r", encoding="utf-8") as fh:
        data = json.load(fh)

    out: List[str] = []
    def add(s: str = ""):
        out.append(s)

    add("=" * 80)
    add("SOCIOLINGUISTIC REGISTER ANALYSIS  (R51)")
    add("Does Tyrsenian-areal-contact signal concentrate in CULTIC register?")
    add("=" * 80)
    add()
    add(f"Corpus: {len(data)} inscriptions loaded.")

    # ---- 1.  Register tagging ----------------------------------------------
    register_tags: Dict[str, str] = {}
    register_words: Dict[str, List[str]] = defaultdict(list)
    register_inscriptions: Dict[str, List[str]] = defaultdict(list)
    support_by_register: Dict[str, Counter] = defaultdict(Counter)

    # token-level counts per register: word -> register -> count
    token_register_counts: Dict[str, Counter] = defaultdict(Counter)

    for name, insc in data.items():
        reg, diag = classify_inscription(insc)
        register_tags[name] = reg
        register_inscriptions[reg].append(name)
        support_by_register[reg][diag["support_raw"] or "(empty)"] += 1
        words = [normalize_word(w) for w in insc.get("transliteratedWords", [])
                 if isinstance(w, str) and is_useful_word(w)]
        register_words[reg].extend(words)
        seen = set()
        for w in words:
            if w in seen:
                continue
            seen.add(w)
            # token-level: each inscription contributes +1 attestation per
            # word per register (type-per-inscription, not pure token-rate)
            token_register_counts[w][reg] += 1

    n_admin = len(register_inscriptions["ADMIN"])
    n_cultic = len(register_inscriptions["CULTIC"])
    n_bound = len(register_inscriptions["BOUNDARY"])
    n_unclear = len(register_inscriptions["UNCLEAR"])

    add()
    add("-" * 80)
    add("1.  REGISTER TAGGING -- INSCRIPTION COUNTS")
    add("-" * 80)
    add(f"   ADMIN     : {n_admin:5d}")
    add(f"   CULTIC    : {n_cultic:5d}")
    add(f"   BOUNDARY  : {n_bound:5d}")
    add(f"   UNCLEAR   : {n_unclear:5d}")
    add(f"   TOTAL     : {n_admin+n_cultic+n_bound+n_unclear:5d}")
    add()
    add("Support-type distribution per register (top 8):")
    for reg in ["ADMIN", "CULTIC", "BOUNDARY", "UNCLEAR"]:
        add(f"  [{reg}]")
        for sup, c in support_by_register[reg].most_common(8):
            add(f"      {sup:<35s}  {c}")
    add()
    add("Notes on the tagger:")
    add("  - Inscriptions are tagged GENRE-FIRST (support type), with")
    add("    a fallback to TOKEN-FEATURE (libation-formula / theonym /")
    add("    commodity logogram).")
    add("  - The libation-token fallback may upgrade an otherwise admin-")
    add("    looking tablet to CULTIC if a theonym is present, which is")
    add("    desirable: register is a sociolinguistic property of the")
    add("    text, not the substrate.")
    add("  - The UNCLEAR bin holds inscriptions whose support is missing")
    add("    or non-standard AND which contain no commodity / libation")
    add("    tokens.  These are excluded from the chi-square below.")

    # ---- 2.  Per-lemma register distribution -------------------------------
    add()
    add("-" * 80)
    add("2.  PER-LEMMA REGISTER DISTRIBUTION  (inscriptions containing lemma)")
    add("-" * 80)

    def lemma_register_row(lemma: str) -> Tuple[int, int, int, int]:
        c = token_register_counts.get(lemma, Counter())
        return (c["ADMIN"], c["CULTIC"], c["BOUNDARY"], c["UNCLEAR"])

    LEMMA_GROUPS = [
        ("STRICT COGNATES   (R44)", STRICT_COGNATES),
        ("LOOSE COGNATES    (R44)", LOOSE_COGNATES),
        ("THEONYM FAMILY    (cultic-by-construction)", THEONYM_FAMILY),
        ("LIBATION VERBS    (cultic-by-construction)", LIBATION_VERBS),
        ("LIBATION OPENERS", LIBATION_OPENERS),
        ("ADMIN CANON       (admin-by-construction)", ADMIN_CANON),
    ]

    for header, lemmata in LEMMA_GROUPS:
        add()
        add(f"  [{header}]")
        add(f"    {'lemma':<22s} {'admin':>6s} {'cultic':>6s} "
            f"{'bound':>6s} {'uncl':>6s}  verdict")
        for lem in lemmata:
            a, c, b, u = lemma_register_row(lem)
            total = a + c + b + u
            if total == 0:
                verdict = "NOT-IN-CORPUS"
            elif c > 0 and a == 0 and b == 0:
                verdict = "CULTIC-EXCLUSIVE"
            elif a > 0 and c == 0 and b == 0:
                verdict = "ADMIN-EXCLUSIVE"
            elif c > 0 and a == 0:
                verdict = "cultic-leaning"
            elif a > 0 and c == 0:
                verdict = "admin-leaning"
            else:
                verdict = "CROSS-REGISTER"
            add(f"    {lem:<22s} {a:>6d} {c:>6d} {b:>6d} {u:>6d}  {verdict}")

    # ---- 3.  Per-register Tyrsenian feature rates --------------------------
    add()
    add("-" * 80)
    add("3.  PER-REGISTER TYRSENIAN FEATURE RATES")
    add("-" * 80)
    add()
    add("For each register R, count inscriptions in R that contain:")
    add("  (i)  any STRICT cognate (SI-KA, MA-RU, A-TA-RE)")
    add("  (ii) any STRICT case suffix attestation (word ending in")
    add("       -SI, -TI, or -NA)")
    add("  (iii) either (i) or (ii)")
    add()

    def has_strict_cognate(words: List[str]) -> bool:
        return any(w in STRICT_COGNATES for w in words)

    def has_strict_suffix(words: List[str]) -> bool:
        for w in words:
            parts = [p for p in w.split("-") if p]
            if len(parts) >= 2 and parts[-1] in STRICT_CASE_SUFFIXES:
                return True
        return False

    def has_loose_suffix(words: List[str]) -> bool:
        for w in words:
            parts = [p for p in w.split("-") if p]
            if len(parts) >= 2 and parts[-1] in LOOSE_CASE_SUFFIXES:
                return True
        return False

    reg_stats: Dict[str, Dict[str, int]] = {}
    for reg in ["ADMIN", "CULTIC", "BOUNDARY", "UNCLEAR"]:
        n = 0
        k_cog = 0
        k_suf = 0
        k_either = 0
        k_loose_suf = 0
        # token-level totals (for suffix-token rate)
        n_tokens = 0
        k_suffix_tokens = 0
        for name in register_inscriptions[reg]:
            words = [normalize_word(w)
                     for w in data[name].get("transliteratedWords", [])
                     if isinstance(w, str) and is_useful_word(w)]
            unique = set(words)
            if not unique:
                continue
            n += 1
            if has_strict_cognate(unique):
                k_cog += 1
            if has_strict_suffix(unique):
                k_suf += 1
            if has_loose_suffix(unique):
                k_loose_suf += 1
            if has_strict_cognate(unique) or has_strict_suffix(unique):
                k_either += 1
            # token-level
            for w in words:
                n_tokens += 1
                parts = [p for p in w.split("-") if p]
                if len(parts) >= 2 and parts[-1] in STRICT_CASE_SUFFIXES:
                    k_suffix_tokens += 1
        reg_stats[reg] = {
            "n": n, "k_cog": k_cog, "k_suf": k_suf,
            "k_either": k_either, "k_loose_suf": k_loose_suf,
            "n_tokens": n_tokens, "k_suffix_tokens": k_suffix_tokens,
        }

    add(f"{'register':<10s} {'N':>5s} {'k_cog':>6s} {'rate':>8s}  "
        f"{'k_suf':>6s} {'rate':>8s}  {'k_either':>9s} {'rate':>8s}")
    for reg in ["ADMIN", "CULTIC", "BOUNDARY", "UNCLEAR"]:
        s = reg_stats[reg]
        n = s["n"]
        add(f"{reg:<10s} {n:>5d} {s['k_cog']:>6d} "
            f"{fmt_pct(safe_div(s['k_cog'], n)):>8s}  "
            f"{s['k_suf']:>6d} {fmt_pct(safe_div(s['k_suf'], n)):>8s}  "
            f"{s['k_either']:>9d} "
            f"{fmt_pct(safe_div(s['k_either'], n)):>8s}")
    add()
    add("Token-level STRICT-suffix rates (suffix tokens / all syllabic tokens):")
    add(f"{'register':<10s} {'tokens':>7s} {'suf-tok':>8s} {'rate':>8s}")
    for reg in ["ADMIN", "CULTIC", "BOUNDARY", "UNCLEAR"]:
        s = reg_stats[reg]
        add(f"{reg:<10s} {s['n_tokens']:>7d} {s['k_suffix_tokens']:>8d} "
            f"{fmt_pct(safe_div(s['k_suffix_tokens'], s['n_tokens'])):>8s}")

    # ---- 4.  Chi-square: register x Tyrsenian-likelihood -------------------
    add()
    add("-" * 80)
    add("4.  CHI-SQUARE OF REGISTER x TYRSENIAN-LIKELIHOOD")
    add("-" * 80)
    add()
    add("Restrict to {ADMIN, CULTIC} (the two main registers under test).")
    add("BOUNDARY and UNCLEAR are excluded -- the test is about whether")
    add("the asymmetry between the two literate genres is significant.")
    add()

    def chi2_2x2(a: int, b: int, c: int, d: int) -> Tuple[float, float]:
        """2x2 chi-square (without continuity correction); returns (chi2, p)."""
        row1 = a + b
        row2 = c + d
        col1 = a + c
        col2 = b + d
        total = a + b + c + d
        if total == 0:
            return (0.0, 1.0)
        exp = [
            row1 * col1 / total, row1 * col2 / total,
            row2 * col1 / total, row2 * col2 / total,
        ]
        obs = [a, b, c, d]
        chi2 = 0.0
        for o, e in zip(obs, exp):
            if e > 0:
                chi2 += (o - e) ** 2 / e
        return (chi2, chi_square_p(chi2, 1))

    sa = reg_stats["ADMIN"]
    sc = reg_stats["CULTIC"]

    # 2x2: rows = {hit, miss}, cols = {ADMIN, CULTIC}
    a_hit = sa["k_either"]
    a_miss = sa["n"] - sa["k_either"]
    c_hit = sc["k_either"]
    c_miss = sc["n"] - sc["k_either"]
    chi2_e, p_e = chi2_2x2(a_hit, c_hit, a_miss, c_miss)

    a_cog_hit = sa["k_cog"]
    a_cog_miss = sa["n"] - sa["k_cog"]
    c_cog_hit = sc["k_cog"]
    c_cog_miss = sc["n"] - sc["k_cog"]
    chi2_cog, p_cog = chi2_2x2(a_cog_hit, c_cog_hit, a_cog_miss, c_cog_miss)

    a_suf_hit = sa["k_suf"]
    a_suf_miss = sa["n"] - sa["k_suf"]
    c_suf_hit = sc["k_suf"]
    c_suf_miss = sc["n"] - sc["k_suf"]
    chi2_suf, p_suf = chi2_2x2(a_suf_hit, c_suf_hit, a_suf_miss, c_suf_miss)

    add("            ADMIN            CULTIC          chi^2     p")
    add(f"  COGNATE   {a_cog_hit:>3d}/{sa['n']:>3d} ({fmt_pct(safe_div(a_cog_hit, sa['n']))})  "
        f"{c_cog_hit:>3d}/{sc['n']:>3d} ({fmt_pct(safe_div(c_cog_hit, sc['n']))})  "
        f"{chi2_cog:>6.3f}   {p_cog:.4f}")
    add(f"  SUFFIX    {a_suf_hit:>3d}/{sa['n']:>3d} ({fmt_pct(safe_div(a_suf_hit, sa['n']))})  "
        f"{c_suf_hit:>3d}/{sc['n']:>3d} ({fmt_pct(safe_div(c_suf_hit, sc['n']))})  "
        f"{chi2_suf:>6.3f}   {p_suf:.4f}")
    add(f"  EITHER    {a_hit:>3d}/{sa['n']:>3d} ({fmt_pct(safe_div(a_hit, sa['n']))})  "
        f"{c_hit:>3d}/{sc['n']:>3d} ({fmt_pct(safe_div(c_hit, sc['n']))})  "
        f"{chi2_e:>6.3f}   {p_e:.4f}")

    # ---- 5.  Per-register Bayesian update ----------------------------------
    add()
    add("-" * 80)
    add("5.  PER-REGISTER BAYESIAN UPDATE")
    add("-" * 80)
    add()
    add("Likelihood ratio.  Under H_TYR (areal contact in cultic register)")
    add("we expect p(strict-marker | cultic) > p(strict-marker | admin).")
    add("Under H_~TYR (no register-targeting) the two rates should be equal.")
    add()
    add("We model both rates as Binomial(n_reg, p_reg) and compute the")
    add("Bayes factor BF(H_TYR : H_~TYR) on the observed contrast:")
    add("    BF = max(1e-6, [p_c^k_c (1-p_c)^(n_c-k_c) p_a^k_a (1-p_a)^(n_a-k_a)] /")
    add("                   [p_pool^(k_c+k_a) (1-p_pool)^(n_c+n_a-k_c-k_a)])")
    add()
    add("where p_pool is the pooled rate (the H_~TYR MLE).  In words: BF >> 1")
    add("means the two-rate model fits much better than the equal-rate")
    add("model.")
    add()

    def log_binom_kernel(k: int, n: int, p: float) -> float:
        if k == 0 and n == 0:
            return 0.0
        if p <= 0:
            return -math.inf if k > 0 else 0.0
        if p >= 1:
            return -math.inf if k < n else 0.0
        return k * math.log(p) + (n - k) * math.log(1 - p)

    def two_rate_bf(k_a: int, n_a: int, k_c: int, n_c: int) -> Tuple[float, float, float]:
        p_a = safe_div(k_a, n_a)
        p_c = safe_div(k_c, n_c)
        p_pool = safe_div(k_a + k_c, n_a + n_c)
        # Avoid degeneracy: clamp into (eps, 1-eps).
        eps = 1e-6
        p_a = min(max(p_a, eps), 1 - eps)
        p_c = min(max(p_c, eps), 1 - eps)
        p_pool = min(max(p_pool, eps), 1 - eps)
        ll_two = log_binom_kernel(k_a, n_a, p_a) + log_binom_kernel(k_c, n_c, p_c)
        ll_one = log_binom_kernel(k_a, n_a, p_pool) + log_binom_kernel(k_c, n_c, p_pool)
        log_bf = ll_two - ll_one
        return (math.exp(log_bf), p_a, p_c)

    bf_cog, pa_cog, pc_cog = two_rate_bf(a_cog_hit, sa["n"], c_cog_hit, sc["n"])
    bf_suf, pa_suf, pc_suf = two_rate_bf(a_suf_hit, sa["n"], c_suf_hit, sc["n"])
    bf_e,   pa_e,   pc_e   = two_rate_bf(a_hit, sa["n"], c_hit, sc["n"])

    def posterior(bf: float, prior: float = 0.5) -> float:
        odds = bf * (prior / (1 - prior))
        return odds / (1 + odds)

    add(f"{'marker':<10s} {'p(admin)':>10s} {'p(cultic)':>10s} "
        f"{'BF':>12s} {'P(H_TYR | E)':>15s}")
    for label, bf, pa, pc in [
        ("COGNATE", bf_cog, pa_cog, pc_cog),
        ("SUFFIX",  bf_suf, pa_suf, pc_suf),
        ("EITHER",  bf_e,   pa_e,   pc_e),
    ]:
        add(f"{label:<10s} {fmt_pct(pa):>10s} {fmt_pct(pc):>10s} "
            f"{fmt_bf(bf):>12s} {fmt_pct(posterior(bf)):>15s}")
    add()
    add("Interpretation:")
    add("  - BF > 1   : the asymmetry is evidence FOR register-targeted")
    add("               contact (H_TYR areal).")
    add("  - BF < 1   : the asymmetry is evidence AGAINST register-")
    add("               targeted contact (cultic-leakage direction is")
    add("               opposite to the prediction).")
    add("  - BF ~ 1   : uninformative.")
    add()
    add("CAUTION.  Both p(admin) and p(cultic) can be inflated by base-rate")
    add("of the suffix pattern in the corpus as a whole (esp. -SI, -TI,")
    add("-NA which are productive nominal cases).  The diagnostic is the")
    add("RATIO p(cultic) / p(admin), not the absolute rates.  See chi^2.")

    # ---- 6.  Specific predictions ------------------------------------------
    add()
    add("-" * 80)
    add("6.  TARGETED PREDICTIONS")
    add("-" * 80)
    add()
    add("(a) JA-SA-SA-RA(-MA) divine title family")

    def report_lemmata(lemmata: List[str], header: str):
        add(f"    {header}")
        sub_a = sub_c = sub_b = sub_u = 0
        for lem in lemmata:
            a, c, b, u = lemma_register_row(lem)
            total = a + c + b + u
            if total == 0:
                continue
            add(f"      {lem:<22s} admin={a} cultic={c} bound={b} uncl={u}")
            sub_a += a
            sub_c += c
            sub_b += b
            sub_u += u
        total = sub_a + sub_c + sub_b + sub_u
        if total == 0:
            add(f"      (no attestations)")
            return None
        add(f"      ---")
        add(f"      family total           admin={sub_a} cultic={sub_c} "
            f"bound={sub_b} uncl={sub_u}")
        if sub_a == 0 and sub_b == 0:
            verdict = "CULTIC-EXCLUSIVE"
        elif sub_c == 0 and sub_b == 0:
            verdict = "ADMIN-EXCLUSIVE"
        else:
            verdict = "CROSS-REGISTER"
        add(f"      verdict                {verdict}")
        return (sub_a, sub_c, sub_b, sub_u, verdict)

    report_lemmata(THEONYM_FAMILY,
                   "Divine title family + I-DA-MA-TE + DA-MA-TE")
    add()
    add("(b) U-NA-(RU-)KA-NA-SI / JA-DI-KI-TU libation verbs")
    report_lemmata(LIBATION_VERBS, "Libation verbs (formula B)")
    add()
    add("(c) Libation-formula openers (A-TA-I-*301-WA-JA family)")
    report_lemmata(LIBATION_OPENERS,
                   "Libation-formula openers + Form B opener TA-NA-I-*301")
    add()
    add("(d) 3 STRICT cognates -- semantic register check")
    cog_report = []
    for lem in STRICT_COGNATES:
        a, c, b, u = lemma_register_row(lem)
        sem = COGNATE_CLASS.get(lem, "?")
        total = a + c + b + u
        cog_report.append((lem, sem, a, c, b, u))
        add(f"    {lem:<10s} sem-class={sem:<12s} "
            f"admin={a} cultic={c} bound={b} uncl={u}  total={total}")
    add()
    add("(e) 3 STRICT case suffixes -- token-level register breakdown")
    add()
    suf_per_reg: Dict[str, Counter] = defaultdict(Counter)
    for name, insc in data.items():
        reg = register_tags[name]
        words = [normalize_word(w)
                 for w in insc.get("transliteratedWords", [])
                 if isinstance(w, str) and is_useful_word(w)]
        for w in words:
            parts = [p for p in w.split("-") if p]
            if len(parts) < 2:
                continue
            last = parts[-1]
            if last in STRICT_CASE_SUFFIXES:
                suf_per_reg[last][reg] += 1
            if last in [s for s in LOOSE_CASE_SUFFIXES
                        if s not in STRICT_CASE_SUFFIXES]:
                suf_per_reg[last][reg] += 1
    add(f"    {'suffix':<8s} {'admin':>8s} {'cultic':>8s} {'bound':>8s} "
        f"{'uncl':>8s}  ratio cult/admin")
    for s in LOOSE_CASE_SUFFIXES:
        c = suf_per_reg[s]
        a = c["ADMIN"]
        cu = c["CULTIC"]
        b = c["BOUNDARY"]
        u = c["UNCLEAR"]
        # Normalise by tokens in the respective register
        ta = reg_stats["ADMIN"]["n_tokens"]
        tc = reg_stats["CULTIC"]["n_tokens"]
        rate_a = safe_div(a, ta)
        rate_c = safe_div(cu, tc)
        ratio = safe_div(rate_c, rate_a) if rate_a > 0 else float("nan")
        ratio_s = f"{ratio:.2f}" if not math.isnan(ratio) else "n/a"
        add(f"    -{s:<6s} {a:>8d} {cu:>8d} {b:>8d} {u:>8d}  "
            f"{ratio_s}")
    add()
    add("    Reading: ratio > 1 means the suffix is OVER-represented in")
    add("    the cultic register relative to its admin baseline.  H_TYR")
    add("    (cultic-targeted contact) predicts ratio > 1 for the STRICT")
    add("    suffixes -SI -TI -NA.")

    # ---- 7.  Cross-register leakage ----------------------------------------
    add()
    add("-" * 80)
    add("7.  CROSS-REGISTER LEAKAGE  (do admin lemmata appear in cultic ?)")
    add("-" * 80)
    add()
    add("If the register-distinction claim is real, admin-canon lemmata")
    add("should rarely appear in cultic inscriptions, and vice versa.")
    add("Counter-examples weaken the dichotomy.")
    add()
    leakage: List[Tuple[str, int, int, int, int]] = []
    for lem in ADMIN_CANON:
        a, c, b, u = lemma_register_row(lem)
        total = a + c + b + u
        if total == 0:
            continue
        leakage.append((lem, a, c, b, u))
    add(f"    {'admin lemma':<14s} {'admin':>6s} {'cultic':>6s} "
        f"{'bound':>6s} {'uncl':>6s} {'leakage?':>10s}")
    for lem, a, c, b, u in leakage:
        leak = "yes" if c > 0 else "no"
        add(f"    {lem:<14s} {a:>6d} {c:>6d} {b:>6d} {u:>6d} {leak:>10s}")

    add()
    add("Reverse direction.  Do cultic-canonical lemmata appear in admin?")
    add()
    cultic_canon: List[Tuple[str, int, int, int, int]] = []
    for lem in (THEONYM_FAMILY + LIBATION_VERBS + LIBATION_OPENERS):
        a, c, b, u = lemma_register_row(lem)
        total = a + c + b + u
        if total == 0:
            continue
        cultic_canon.append((lem, a, c, b, u))
    add(f"    {'cultic lemma':<22s} {'admin':>6s} {'cultic':>6s} "
        f"{'bound':>6s} {'uncl':>6s} {'leakage?':>10s}")
    for lem, a, c, b, u in cultic_canon:
        leak = "yes" if a > 0 else "no"
        add(f"    {lem:<22s} {a:>6d} {c:>6d} {b:>6d} {u:>6d} {leak:>10s}")

    # Aggregate leakage rate.
    n_admin_lem = len(leakage)
    n_admin_leaking = sum(1 for _, _, c, _, _ in leakage if c > 0)
    n_cult_lem = len(cultic_canon)
    n_cult_leaking = sum(1 for _, a, _, _, _ in cultic_canon if a > 0)

    add()
    add(f"  admin lemmata appearing in cultic: {n_admin_leaking} / {n_admin_lem}"
        f"  ({fmt_pct(safe_div(n_admin_leaking, n_admin_lem))})")
    add(f"  cultic lemmata appearing in admin: {n_cult_leaking} / {n_cult_lem}"
        f"  ({fmt_pct(safe_div(n_cult_leaking, n_cult_lem))})")

    # ---- 8.  Honest verdict ------------------------------------------------
    add()
    add("=" * 80)
    add("8.  HONEST VERDICT")
    add("=" * 80)
    add()
    p_a_either = safe_div(sa["k_either"], sa["n"])
    p_c_either = safe_div(sc["k_either"], sc["n"])
    ratio_either = safe_div(p_c_either, p_a_either) if p_a_either > 0 else float("nan")

    add("Key quantities:")
    add(f"  ADMIN  inscriptions   N = {sa['n']:>5d}")
    add(f"  CULTIC inscriptions   N = {sc['n']:>5d}")
    add(f"  p(strict-marker | ADMIN ) = {fmt_pct(p_a_either)}")
    add(f"  p(strict-marker | CULTIC) = {fmt_pct(p_c_either)}")
    add(f"  ratio CULTIC / ADMIN      = "
        f"{('%.2f' % ratio_either) if not math.isnan(ratio_either) else 'n/a'}")
    add(f"  chi^2 (EITHER 2x2)        = {chi2_e:.3f}  (p = {p_e:.4f}, df=1)")
    add(f"  BF(H_TYR : H_~TYR) EITHER = {fmt_bf(bf_e)}")
    add(f"  P(H_TYR | E_either) prior 0.5 = {fmt_pct(posterior(bf_e))}")
    add()
    add("Cross-register leakage rates:")
    add(f"  admin->cultic leakage     = "
        f"{fmt_pct(safe_div(n_admin_leaking, n_admin_lem))}")
    add(f"  cultic->admin leakage     = "
        f"{fmt_pct(safe_div(n_cult_leaking, n_cult_lem))}")

    add()
    add("Reading:")
    if math.isnan(ratio_either):
        verdict_text = "  Inconclusive.  Admin-register STRICT-marker rate is 0."
    elif ratio_either >= 1.5 and bf_e > 3.0:
        verdict_text = (
            "  The cultic register shows a substantially higher STRICT-marker\n"
            "  rate than admin.  Combined with a Bayes factor > 3 this is\n"
            "  POSITIVE EVIDENCE for register-targeted Tyrsenian contact.\n"
            "  H_TYR_areal in its 'elite/cultic-register Bronze-Age contact'\n"
            "  formulation is STRENGTHENED by this register asymmetry."
        )
    elif ratio_either > 1.0 and bf_e > 1.0:
        verdict_text = (
            "  Cultic register shows a modestly higher STRICT-marker rate\n"
            "  than admin (BF > 1).  This is MILD positive support for the\n"
            "  cultic-register hypothesis -- the direction matches H_TYR but\n"
            "  with limited statistical power."
        )
    elif abs(ratio_either - 1.0) < 0.2:
        verdict_text = (
            "  Register rates are approximately equal.  This is evidence\n"
            "  AGAINST register-targeted contact: the Tyrsenian signal\n"
            "  spreads uniformly across genres, which is what a SUBSTRATE\n"
            "  (not areal-contact-in-cultic-register) reading predicts.\n"
            "  H_TYR_areal in its 'elite/cultic' formulation is WEAKENED."
        )
    else:
        verdict_text = (
            "  Admin register shows HIGHER STRICT-marker rate than cultic.\n"
            "  This REVERSES the H_TYR prediction.  Either (a) the markers\n"
            "  are admin-register-targeted (which an elite-contact reading\n"
            "  does not predict), or (b) the markers are register-neutral\n"
            "  substrate that happens to be denser on long admin tablets."
        )
    add(verdict_text)

    add()
    add("Genre-purity check (cross-register leakage):")
    leak_rate_a = safe_div(n_admin_leaking, n_admin_lem)
    leak_rate_c = safe_div(n_cult_leaking, n_cult_lem)
    avg_leak = (leak_rate_a + leak_rate_c) / 2
    if avg_leak < 0.15:
        add("  Cross-register leakage is LOW: the genres are well-separated;")
        add("  the register dichotomy is empirically real.")
    elif avg_leak < 0.35:
        add("  Cross-register leakage is MODERATE: the genres are partially")
        add("  separated, with a shared functional core (place names, KU-RO,")
        add("  etc.).  The dichotomy is real but soft-edged.")
    else:
        add("  Cross-register leakage is HIGH: admin and cultic vocabularies")
        add("  share substantial overlap, weakening the genre dichotomy.")

    add()
    add("Specific-prediction summary:")
    add("  - Theonym family JA-SA-SA-RA-(MA/ME/NE): cultic-by-construction")
    add("    classifier means any admin-side appearance forces a re-tag,")
    add("    so the family is mechanically cultic.  See cross-register")
    add("    leakage rows for the actual admin/cultic counts.")
    add("  - 3 STRICT cognates: SI-KA technical, MA-RU prestige, A-TA-RE")
    add("    cultic.  See per-cognate row (d).  None is in the basic")
    add("    vocabulary -- all three are contact-pattern semantic classes,")
    add("    independently of register.")
    add("  - 3 STRICT case suffixes -SI/-TI/-NA: see row (e) for cult/admin")
    add("    ratio.  Productive nominal cases will appear in BOTH registers")
    add("    by base-rate; the diagnostic is the RATIO.")
    add()
    add("OVERALL.  Combined with R49 T2 (semantic-category asymmetry,")
    add("BF=9.47), this register analysis tests whether the asymmetry is")
    add("genre-driven (cultic-register-specific) or semantic-only.  The")
    add("BF reported above (EITHER) is the genre-level analogue of T2.")

    add()
    add("=" * 80)
    add("END OF SOCIOLINGUISTIC REGISTER ANALYSIS")
    add("=" * 80)

    OUT.write_text("\n".join(out), encoding="utf-8")

    # ---- console summary (ASCII-safe) -----------------------------------------
    print("Done.  Output:", OUT)
    print(f"  N_admin  = {sa['n']}")
    print(f"  N_cultic = {sc['n']}")
    print(f"  p(strict | admin )    = {fmt_pct(p_a_either)}")
    print(f"  p(strict | cultic)    = {fmt_pct(p_c_either)}")
    print(f"  ratio cultic / admin  = "
          f"{('%.3f' % ratio_either) if not math.isnan(ratio_either) else 'n/a'}")
    print(f"  chi^2 EITHER          = {chi2_e:.3f} (p={p_e:.4f})")
    print(f"  BF(H_TYR:~H_TYR) EITHER = {fmt_bf(bf_e)}")
    print(f"  P(H_TYR | E_either) prior 0.5 = {fmt_pct(posterior(bf_e))}")


if __name__ == "__main__":
    main()
