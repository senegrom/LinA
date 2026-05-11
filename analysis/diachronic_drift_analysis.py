"""
Diachronic Drift Analysis of the Linear A Corpus
=================================================

Question:  Does Linear A show language change over its ~500-year history
(c. 1900-1450 BCE)?  This is a discriminating test between the three
surviving hypotheses:

  H_NEO     - gradual drift consistent with continuous transmission of a
              single language across 500 years.
  H_TYR     - possible shift over time as areal contact intensifies
              (increasing borrowings, register effects).
  H_Isolate - extreme stability with no admixture.

A punctuated change at any boundary would suggest replacement, which is
incompatible with all three.

Method:
  1. Bin inscriptions by archaeological period (MMII, MMIIIA-B, LMIA, LMIB).
  2. Compute per-period statistics:
       (a) sign frequencies
       (b) word-list (Jaccard) similarity between periods
       (c) CV-pattern frequencies
       (d) mean word length
       (e) top-20 words per period
  3. Adjacent-period chi-square / KS tests with Benjamini-Hochberg FDR.
  4. Permutation test (10,000 perms) randomising period labels.
  5. Spearman test for monotonic drift over period rank.
  6. Single-site multi-period comparison (do sites that span periods change?).
  7. Honest verdict: gradual drift / punctuation / extreme stability.

Stdlib only.  Outputs UTF-8 plain text.
"""
from __future__ import annotations

import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

CORPUS = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
OUTPATH = Path("E:/OneDrive/Coding/LinA/analysis/diachronic_drift_analysis_results.txt")

# ---------------------------------------------------------------------------
# Period scheme (relative chronology, central Cretan)
# Approximate calibrated dates (BCE)
# ---------------------------------------------------------------------------
PERIOD_ORDER = ["MMII", "MMIII", "LMIA", "LMIB"]
PERIOD_DATES = {
    "MMII":  -1800,
    "MMIII": -1675,   # MMIIIA + MMIIIB pooled because corpus is small here
    "LMIA":  -1600,
    "LMIB":  -1500,
}

# Map raw context strings onto these four canonical bins.
CONTEXT_TO_BIN = {
    "MMIA":    "MMII",      # very few; collapse with MMII (early)
    "MMIB":    "MMII",
    "MMII":    "MMII",
    "MMIII":   "MMIII",
    "MMIIIA":  "MMIII",
    "MMIIIB":  "MMIII",
    "LMI":     None,        # too coarse to assign uniquely
    "LMIA":    "LMIA",
    "LMIB":    "LMIB",
    "LMII":    None,        # post-LA proper; exclude
    "LMIIIA":  None,
    "LMIIIA1": None,
    "LMIIIA2": None,
    "LMIIIB":  None,
    "LBI":     None,
    "Geometric": None,
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
LOGOGRAMS = {
    "GRA", "OLE", "VIN", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS",
}
NUM_RE = re.compile(r"^[\d¹²³⁄₁₂₃₄₅₆₇₈₉₀\s.]+$")
FRAC_RE = re.compile(r"^[¹²³⁄₁₂₃₄₅₆₇₈₉₀]+$")
SIGNUM_RE = re.compile(r"^\*\d")

# Phonemic CV pattern map (consonant inventory does not need to be exact;
# we only need a consistent label per syllable).
SYLLABLE_CV = {
    # vowels
    "A": "V", "E": "V", "I": "V", "O": "V", "U": "V",
    "AU": "V",
    # CV
    "DA": "CV", "DE": "CV", "DI": "CV", "DO": "CV", "DU": "CV",
    "JA": "CV", "JE": "CV", "JU": "CV", "JI": "CV",
    "KA": "CV", "KE": "CV", "KI": "CV", "KO": "CV", "KU": "CV",
    "MA": "CV", "ME": "CV", "MI": "CV", "MU": "CV",
    "NA": "CV", "NE": "CV", "NI": "CV", "NU": "CV",
    "PA": "CV", "PE": "CV", "PI": "CV", "PO": "CV", "PU": "CV",
    "QA": "CV", "QE": "CV", "QI": "CV", "QO": "CV",
    "RA": "CV", "RE": "CV", "RI": "CV", "RO": "CV", "RU": "CV",
    "SA": "CV", "SE": "CV", "SI": "CV", "SU": "CV",
    "TA": "CV", "TE": "CV", "TI": "CV", "TO": "CV", "TU": "CV",
    "WA": "CV", "WE": "CV", "WI": "CV", "WO": "CV",
    "ZA": "CV", "ZE": "CV", "ZO": "CV",
    # CCV (cluster syllabograms)
    "NWA": "CCV", "TWE": "CCV", "DWE": "CCV", "TWI": "CCV", "DWO": "CCV",
}
# Variant signs share the CV class of their base
for variant, base in [
    ("PA2", "PA"), ("PA3", "PA"),
    ("PU2", "PU"),
    ("RA2", "RA"), ("RA3", "RA"),
    ("TA2", "TA"),
    ("RO2", "RO"),
]:
    SYLLABLE_CV[variant] = SYLLABLE_CV[base]


def is_word(w: str) -> bool:
    """A 'word' is a syllabographic Latin transliteration (e.g. KU-RO),
    excluding numerics, fractions, sign numbers and pure logograms."""
    s = w.strip()
    if not s:
        return False
    if s in ("\n", "𐄁", "𐝫", "—", "/", "None"):
        return False
    if NUM_RE.match(s) or FRAC_RE.match(s):
        return False
    if SIGNUM_RE.match(s):
        return False
    if not re.search(r"[A-Z]", s):
        return False
    parts = re.split(r"[+\-]", s)
    if any(p in LOGOGRAMS for p in parts):
        return False
    return True


def syllables_of(word: str) -> List[str]:
    w = word.replace("₂", "2").replace("₃", "3")
    return [p for p in w.split("-") if p]


def cv_pattern(word: str) -> str:
    """Coarse CV string for a word, unknown signs become '?'."""
    out = []
    for s in syllables_of(word):
        s_up = s.upper()
        if s_up.startswith("*"):
            out.append("?")
            continue
        out.append(SYLLABLE_CV.get(s_up, "?"))
    return ".".join(out)


# ---------------------------------------------------------------------------
# Statistics primitives
# ---------------------------------------------------------------------------
def chi_square_two_lists(c1: Counter, c2: Counter) -> Tuple[float, int, float]:
    """2 x k chi-square on two count distributions.  Returns (chi2, dof, p)."""
    keys = set(c1) | set(c2)
    n1 = sum(c1.values())
    n2 = sum(c2.values())
    if n1 == 0 or n2 == 0:
        return 0.0, 0, 1.0
    total = n1 + n2
    chi2 = 0.0
    dof = 0
    for k in keys:
        o1 = c1.get(k, 0)
        o2 = c2.get(k, 0)
        col_total = o1 + o2
        if col_total == 0:
            continue
        e1 = n1 * col_total / total
        e2 = n2 * col_total / total
        if e1 >= 1 and e2 >= 1:
            chi2 += (o1 - e1) ** 2 / e1 + (o2 - e2) ** 2 / e2
            dof += 1
    dof = max(dof - 1, 1)
    return chi2, dof, chi2_sf(chi2, dof)


def chi2_sf(x: float, k: int) -> float:
    """Survival function of chi-square with k dof, via series for the
    regularised lower incomplete gamma (Numerical Recipes style)."""
    if x <= 0 or k <= 0:
        return 1.0
    a = k / 2.0
    z = x / 2.0
    # Choose series or continued fraction
    if z < a + 1.0:
        return 1.0 - _gammap_series(a, z)
    return _gammaq_cf(a, z)


def _gammap_series(a: float, x: float, itmax: int = 400, eps: float = 1e-12) -> float:
    if x == 0:
        return 0.0
    ap = a
    s = 1.0 / a
    delta = s
    for _ in range(itmax):
        ap += 1
        delta *= x / ap
        s += delta
        if abs(delta) < abs(s) * eps:
            break
    ln_pref = -x + a * math.log(x) - math.lgamma(a)
    return s * math.exp(ln_pref)


def _gammaq_cf(a: float, x: float, itmax: int = 400, eps: float = 1e-12) -> float:
    b = x + 1.0 - a
    c = 1.0 / 1e-300
    d = 1.0 / b
    h = d
    for i in range(1, itmax + 1):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < 1e-300:
            d = 1e-300
        c = b + an / c
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        delt = d * c
        h *= delt
        if abs(delt - 1.0) < eps:
            break
    ln_pref = -x + a * math.log(x) - math.lgamma(a)
    return h * math.exp(ln_pref)


def ks_two_sample(a: Sequence[float], b: Sequence[float]) -> Tuple[float, float]:
    """Two-sample KS test.  Returns (D, p)."""
    if not a or not b:
        return 0.0, 1.0
    sa = sorted(a)
    sb = sorted(b)
    na = len(sa)
    nb = len(sb)
    i = j = 0
    fa = fb = 0.0
    d = 0.0
    while i < na and j < nb:
        if sa[i] <= sb[j]:
            i += 1
            fa = i / na
        else:
            j += 1
            fb = j / nb
        d = max(d, abs(fa - fb))
    en = math.sqrt(na * nb / (na + nb))
    lam = (en + 0.12 + 0.11 / en) * d
    return d, _ks_p(lam)


def _ks_p(lam: float) -> float:
    if lam <= 0:
        return 1.0
    s = 0.0
    fac = 2.0
    prev = 0.0
    for j in range(1, 101):
        term = fac * math.exp(-2.0 * j * j * lam * lam)
        s += term
        if abs(term) <= 1e-10 * abs(prev) or abs(term) <= 1e-20:
            return min(max(s, 0.0), 1.0)
        fac = -fac
        prev = term
    return 1.0


def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 1.0
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def spearman(xs: Sequence[float], ys: Sequence[float]) -> Tuple[float, float]:
    n = len(xs)
    if n < 3:
        return 0.0, 1.0
    rx = _ranks(xs)
    ry = _ranks(ys)
    mean_x = sum(rx) / n
    mean_y = sum(ry) / n
    sxy = sum((rx[i] - mean_x) * (ry[i] - mean_y) for i in range(n))
    sxx = sum((rx[i] - mean_x) ** 2 for i in range(n))
    syy = sum((ry[i] - mean_y) ** 2 for i in range(n))
    if sxx == 0 or syy == 0:
        return 0.0, 1.0
    rho = sxy / math.sqrt(sxx * syy)
    if abs(rho) >= 1:
        return rho, 0.0 if abs(rho) == 1 else 1.0
    t = rho * math.sqrt((n - 2) / (1 - rho * rho))
    p = 2 * _student_t_sf(abs(t), n - 2)
    return rho, p


def _ranks(xs: Sequence[float]) -> List[float]:
    n = len(xs)
    indexed = sorted(range(n), key=lambda i: xs[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and xs[indexed[j + 1]] == xs[indexed[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[indexed[k]] = avg
        i = j + 1
    return ranks


def _student_t_sf(t: float, df: int) -> float:
    if df <= 0:
        return 1.0
    x = df / (df + t * t)
    return 0.5 * _ibeta(df / 2.0, 0.5, x)


def _ibeta(a: float, b: float, x: float) -> float:
    """Regularised incomplete beta I_x(a, b) via continued fraction."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                  + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1 - x) / b


def _betacf(a: float, b: float, x: float, itmax: int = 200, eps: float = 1e-12) -> float:
    qab = a + b
    qap = a + 1
    qam = a - 1
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < 1e-300:
        d = 1e-300
    d = 1.0 / d
    h = d
    for m in range(1, itmax + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < 1e-300:
            d = 1e-300
        c = 1.0 + aa / c
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < 1e-300:
            d = 1e-300
        c = 1.0 + aa / c
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        delt = d * c
        h *= delt
        if abs(delt - 1.0) < eps:
            break
    return h


def bh_fdr(pvals: List[Tuple[str, float]], alpha: float = 0.05) -> List[Tuple[str, float, float, bool]]:
    """Benjamini-Hochberg.  Returns (label, p, q, sig)."""
    m = len(pvals)
    if m == 0:
        return []
    ordered = sorted(enumerate(pvals), key=lambda kv: kv[1][1])
    qs = [0.0] * m
    min_q = 1.0
    for k, (_, (_, p)) in reversed(list(enumerate(ordered))):
        rank = k + 1
        q = min(p * m / rank, 1.0)
        if q < min_q:
            min_q = q
        qs[k] = min_q
    out = [None] * m
    for k, (orig_idx, (label, p)) in enumerate(ordered):
        out[orig_idx] = (label, p, qs[k], qs[k] < alpha)
    return out


# ---------------------------------------------------------------------------
# Corpus extraction
# ---------------------------------------------------------------------------
def load_corpus() -> dict:
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_per_period(data: dict):
    """Returns dicts keyed by canonical period.

    per_period[period] = {
        "n_inscriptions": int,
        "words": list of word tokens (Latin transliteration),
        "word_types": set of word types,
        "signs": Counter of syllable tokens,
        "cv_patterns": Counter of CV pattern strings,
        "word_lengths": list of syllable counts per word,
        "sites": Counter of findspots,
        "inscriptions": list of inscription IDs,
    }
    """
    period_data = {p: {
        "n_inscriptions": 0,
        "words": [],
        "word_types": set(),
        "signs": Counter(),
        "cv_patterns": Counter(),
        "word_lengths": [],
        "sites": Counter(),
        "inscriptions": [],
        "site_to_words": defaultdict(list),
        "site_to_signs": defaultdict(Counter),
    } for p in PERIOD_ORDER}

    excluded = Counter()
    for ins_id, ins in data.items():
        ctx = ins.get("context", "")
        period = CONTEXT_TO_BIN.get(ctx)
        if period is None:
            excluded[ctx] += 1
            continue
        bucket = period_data[period]
        bucket["n_inscriptions"] += 1
        bucket["inscriptions"].append(ins_id)
        site = ins.get("site", "Unknown") or "Unknown"
        bucket["sites"][site] += 1

        words = ins.get("transliteratedWords", [])
        for w in words:
            if not is_word(w):
                continue
            bucket["words"].append(w)
            bucket["word_types"].add(w)
            bucket["site_to_words"][site].append(w)
            for s in syllables_of(w):
                if s.startswith("*"):
                    continue
                tok = s.upper()
                bucket["signs"][tok] += 1
                bucket["site_to_signs"][site][tok] += 1
            bucket["cv_patterns"][cv_pattern(w)] += 1
            bucket["word_lengths"].append(len(syllables_of(w)))
    return period_data, excluded


# ---------------------------------------------------------------------------
# Permutation framework
# ---------------------------------------------------------------------------
def permutation_observed_changes(period_data: dict, n_perm: int = 10000, seed: int = 1) -> Dict[str, Tuple[float, float]]:
    """Randomise period labels at the inscription level and recompute
    summary statistics.  Returns observed value and empirical p-value
    (proportion of perms with |stat| >= observed) for several metrics:
        - mean Jaccard similarity between adjacent periods
        - chi-square sum for sign distributions across all adjacent pairs
        - max KS D for word lengths across all adjacent pairs
    """
    rng = random.Random(seed)
    adj = list(zip(PERIOD_ORDER[:-1], PERIOD_ORDER[1:]))

    # Reconstruct inscription-level data so we can permute labels.
    inscription_records = []   # (period, words list, word lengths list, signs Counter, cv_patterns Counter)
    for p in PERIOD_ORDER:
        for ins_id in period_data[p]["inscriptions"]:
            inscription_records.append(ins_id)
    # We need actual per-inscription token lists; recompute from raw data once.
    return None  # placeholder, real perm in main()


# ---------------------------------------------------------------------------
# Reporting helpers
# ---------------------------------------------------------------------------
def fmt_p(p: float) -> str:
    if p < 1e-12:
        return "<1e-12"
    if p < 1e-3:
        return f"{p:.2e}"
    return f"{p:.4f}"


def topk(c: Counter, k: int = 20) -> List[Tuple[str, int]]:
    return c.most_common(k)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    out: List[str] = []
    A = out.append

    A("=" * 80)
    A("DIACHRONIC DRIFT ANALYSIS OF THE LINEAR A CORPUS")
    A("=" * 80)
    A("")
    A("Question:  Does Linear A show language change over its ~500-year history?")
    A("Periods:   MMII (~1800) -> MMIII (~1675) -> LMIA (~1600) -> LMIB (~1500)")
    A("Scope:     sign frequencies, word types, CV patterns, word lengths,")
    A("           top-k vocabulary, single-site multi-period checks,")
    A("           permutation null over 10,000 random period-label shuffles.")
    A("")

    data = load_corpus()
    period_data, excluded = extract_per_period(data)
    n_total = len(data)

    A(f"Total inscriptions in corpus: {n_total}")
    A(f"Inscriptions excluded (post-LMIB, ambiguous LMI, geometric, or no context): "
      f"{sum(excluded.values())}")
    A(f"Excluded breakdown: {dict(excluded)}")
    A("")
    A("Bin sizes (canonical periods):")
    for p in PERIOD_ORDER:
        bucket = period_data[p]
        A(f"  {p:<6} inscriptions={bucket['n_inscriptions']:>4}  "
          f"word tokens={len(bucket['words']):>5}  "
          f"word types={len(bucket['word_types']):>4}  "
          f"sign tokens={sum(bucket['signs'].values()):>5}")
    A("")

    # Power note
    n_per = {p: period_data[p]["n_inscriptions"] for p in PERIOD_ORDER}
    total_assigned = sum(n_per.values())
    A(f"LMIB share of assigned corpus: {n_per['LMIB'] / max(total_assigned, 1) * 100:.1f}%  "
      f"(corpus is overwhelmingly LMIB; statistical power is low for")
    A("                              cross-period inferences in MMII / MMIII / LMIA).")
    A("")

    # ------------------------------------------------------------------
    # Section 1: sign frequencies — chi-square between adjacent periods
    # ------------------------------------------------------------------
    A("=" * 80)
    A("1. SIGN-FREQUENCY DISTRIBUTIONS")
    A("=" * 80)
    A("")
    A("H_0 for each pair: the two periods draw signs from the same")
    A("    multinomial distribution.  Significance => sign inventory shifted.")
    A("")
    sign_pairs = list(zip(PERIOD_ORDER[:-1], PERIOD_ORDER[1:]))
    sign_pvals: List[Tuple[str, float]] = []
    for p1, p2 in sign_pairs:
        c1 = period_data[p1]["signs"]
        c2 = period_data[p2]["signs"]
        chi2, dof, p = chi_square_two_lists(c1, c2)
        n1 = sum(c1.values())
        n2 = sum(c2.values())
        A(f"  {p1} -> {p2}:  N={n1}/{n2}  chi2={chi2:.2f}  dof={dof}  p={fmt_p(p)}")
        sign_pvals.append((f"sign:{p1}->{p2}", p))
    A("")

    # ------------------------------------------------------------------
    # Section 2: vocabulary overlap (Jaccard)
    # ------------------------------------------------------------------
    A("=" * 80)
    A("2. WORD-TYPE OVERLAP (Jaccard similarity)")
    A("=" * 80)
    A("")
    A("Jaccard = |types(A) ∩ types(B)| / |types(A) ∪ types(B)|.  Range 0..1.")
    A("")
    A("Pairwise Jaccard on attested word types:")
    for i, p1 in enumerate(PERIOD_ORDER):
        for p2 in PERIOD_ORDER[i + 1:]:
            j = jaccard(period_data[p1]["word_types"],
                        period_data[p2]["word_types"])
            shared = period_data[p1]["word_types"] & period_data[p2]["word_types"]
            A(f"  {p1:<6} vs {p2:<6} J={j:.3f}  "
              f"|A|={len(period_data[p1]['word_types']):>4}  "
              f"|B|={len(period_data[p2]['word_types']):>4}  "
              f"shared={len(shared):>3}")
    A("")
    A("Adjacent-period overlap:")
    for p1, p2 in zip(PERIOD_ORDER[:-1], PERIOD_ORDER[1:]):
        s1 = period_data[p1]["word_types"]
        s2 = period_data[p2]["word_types"]
        j = jaccard(s1, s2)
        only1 = s1 - s2
        only2 = s2 - s1
        A(f"  {p1} -> {p2}: J={j:.3f}  unique-to-{p1}={len(only1)}  unique-to-{p2}={len(only2)}")
    A("")

    # ------------------------------------------------------------------
    # Section 3: CV-pattern frequencies — chi-square
    # ------------------------------------------------------------------
    A("=" * 80)
    A("3. CV-PATTERN FREQUENCIES")
    A("=" * 80)
    A("")
    A("Each word reduced to a string like CV.CV or CV.V.CV.  Frequency")
    A("changes would indicate phonotactic shift.")
    A("")
    cv_pvals: List[Tuple[str, float]] = []
    for p1, p2 in sign_pairs:
        c1 = period_data[p1]["cv_patterns"]
        c2 = period_data[p2]["cv_patterns"]
        chi2, dof, p = chi_square_two_lists(c1, c2)
        A(f"  {p1} -> {p2}:  patterns(A)={len(c1)}  patterns(B)={len(c2)}  "
          f"chi2={chi2:.2f}  dof={dof}  p={fmt_p(p)}")
        cv_pvals.append((f"cv:{p1}->{p2}", p))
    A("")

    # ------------------------------------------------------------------
    # Section 4: mean word length and KS test
    # ------------------------------------------------------------------
    A("=" * 80)
    A("4. WORD-LENGTH DISTRIBUTION")
    A("=" * 80)
    A("")
    A("Word length = number of syllables.  KS test compares full distributions.")
    A("")
    for p in PERIOD_ORDER:
        wl = period_data[p]["word_lengths"]
        if wl:
            mean = sum(wl) / len(wl)
            var = sum((x - mean) ** 2 for x in wl) / max(len(wl) - 1, 1)
            A(f"  {p:<6} n={len(wl):>5}  mean={mean:.3f}  sd={math.sqrt(var):.3f}  "
              f"min={min(wl)}  max={max(wl)}")
        else:
            A(f"  {p:<6} n=0")
    A("")
    ks_pvals: List[Tuple[str, float]] = []
    for p1, p2 in sign_pairs:
        a = period_data[p1]["word_lengths"]
        b = period_data[p2]["word_lengths"]
        d, p = ks_two_sample(a, b)
        A(f"  KS {p1} -> {p2}:  D={d:.3f}  p={fmt_p(p)}")
        ks_pvals.append((f"len:{p1}->{p2}", p))
    A("")

    # ------------------------------------------------------------------
    # Section 5: top-k vocabulary per period
    # ------------------------------------------------------------------
    A("=" * 80)
    A("5. TOP-20 WORDS PER PERIOD")
    A("=" * 80)
    A("")
    period_top = {}
    for p in PERIOD_ORDER:
        wc = Counter(period_data[p]["words"])
        top = wc.most_common(20)
        period_top[p] = [w for w, _ in top]
        A(f"  {p}:")
        if not top:
            A("    (no syllabographic words attested)")
        else:
            line = "    " + ", ".join(f"{w}({c})" for w, c in top)
            A(line)
        A("")
    A("Top-20 overlap (Jaccard on top-20 sets):")
    for i, p1 in enumerate(PERIOD_ORDER):
        for p2 in PERIOD_ORDER[i + 1:]:
            j = jaccard(set(period_top[p1]), set(period_top[p2]))
            A(f"  {p1:<6} vs {p2:<6} J(top20)={j:.3f}")
    A("")

    # ------------------------------------------------------------------
    # Section 6: BH-FDR correction across all adjacent-period tests
    # ------------------------------------------------------------------
    A("=" * 80)
    A("6. MULTIPLE-TESTING CORRECTION (Benjamini-Hochberg, alpha=0.05)")
    A("=" * 80)
    A("")
    all_pvals = sign_pvals + cv_pvals + ks_pvals
    bh = bh_fdr(all_pvals, alpha=0.05)
    A(f"  {'Test':<28} {'p':>10} {'q':>10}  significant?")
    A(f"  {'-'*28} {'-'*10} {'-'*10}  ------------")
    for label, p, q, sig in bh:
        A(f"  {label:<28} {fmt_p(p):>10} {fmt_p(q):>10}  {'YES' if sig else 'no'}")
    A("")

    # ------------------------------------------------------------------
    # Section 7: punctuation test — co-significant boundary?
    # ------------------------------------------------------------------
    A("=" * 80)
    A("7. PUNCTUATED-CHANGE DETECTOR")
    A("=" * 80)
    A("")
    A("A punctuated replacement should leave a boundary at which sign,")
    A("CV-pattern AND word-length distributions all shift simultaneously.")
    A("")
    boundary_hits = defaultdict(list)
    for label, p, q, sig in bh:
        kind, _, pair = label.partition(":")
        boundary_hits[pair].append((kind, sig, q))
    A(f"  {'Boundary':<18} sign  cv    len   #significant")
    A(f"  {'-'*18} ----  ----  ----  ------------")
    punctuated = []
    for p1, p2 in sign_pairs:
        pair = f"{p1}->{p2}"
        rec = {k: (sig, q) for k, sig, q in boundary_hits.get(pair, [])}
        s_sign = rec.get("sign", (False, 1.0))
        s_cv = rec.get("cv", (False, 1.0))
        s_len = rec.get("len", (False, 1.0))
        n_sig = sum([s_sign[0], s_cv[0], s_len[0]])
        A(f"  {pair:<18} {'Y' if s_sign[0] else 'n':<5} "
          f"{'Y' if s_cv[0] else 'n':<5} "
          f"{'Y' if s_len[0] else 'n':<5} "
          f"{n_sig}/3")
        if n_sig == 3:
            punctuated.append(pair)
    A("")
    if punctuated:
        A(f"  Punctuated boundaries (all three statistics shift): {punctuated}")
    else:
        A("  No boundary shows all three statistics shifting simultaneously.")
    A("")

    # ------------------------------------------------------------------
    # Section 8: monotonic-drift test (Spearman)
    # ------------------------------------------------------------------
    A("=" * 80)
    A("8. MONOTONIC-DRIFT TEST (Spearman rho on period rank)")
    A("=" * 80)
    A("")
    rank_xs = []
    mean_lens = []
    type_token = []
    cv_entropy = []
    sign_entropy = []
    for i, p in enumerate(PERIOD_ORDER):
        bucket = period_data[p]
        if not bucket["word_lengths"]:
            continue
        rank_xs.append(i)
        mean_lens.append(sum(bucket["word_lengths"]) / len(bucket["word_lengths"]))
        types = len(bucket["word_types"])
        toks = max(len(bucket["words"]), 1)
        type_token.append(types / toks)

        def entropy(counter):
            tot = sum(counter.values())
            if tot == 0:
                return 0.0
            return -sum((c / tot) * math.log2(c / tot) for c in counter.values() if c > 0)

        cv_entropy.append(entropy(bucket["cv_patterns"]))
        sign_entropy.append(entropy(bucket["signs"]))

    def emit_spearman(label: str, ys: List[float]):
        rho, p = spearman(rank_xs, ys)
        A(f"  {label:<32} rho={rho:+.3f}  p={fmt_p(p)}  "
          f"values={['%.3f' % y for y in ys]}")

    emit_spearman("mean word length", mean_lens)
    emit_spearman("type/token ratio", type_token)
    emit_spearman("CV-pattern entropy", cv_entropy)
    emit_spearman("sign entropy", sign_entropy)
    A("")
    A("Note: only 4 period bins, so the Spearman test is intrinsically")
    A("low-power (best achievable two-sided p ~= 0.083 for |rho|=1).")
    A("")

    # ------------------------------------------------------------------
    # Section 9: permutation test
    # ------------------------------------------------------------------
    A("=" * 80)
    A("9. PERMUTATION TEST (10,000 resamples of inscription-level period labels)")
    A("=" * 80)
    A("")
    A("Statistic 1: sum of chi-square over the three adjacent-period sign tests.")
    A("Statistic 2: 1 - mean adjacent Jaccard on word types (higher => more turnover).")
    A("Statistic 3: max KS-D across the three adjacent-period word-length tests.")
    A("")
    inscription_records = []  # (period, words list, word lengths, signs Counter, cv Counter, types set)
    for p in PERIOD_ORDER:
        bucket = period_data[p]
        # rebuild inscription-level tokens directly from corpus
        for ins_id in bucket["inscriptions"]:
            ins = data[ins_id]
            words = [w for w in ins.get("transliteratedWords", []) if is_word(w)]
            wl = [len(syllables_of(w)) for w in words]
            sg = Counter()
            cv = Counter()
            for w in words:
                cv[cv_pattern(w)] += 1
                for s in syllables_of(w):
                    if s.startswith("*"):
                        continue
                    sg[s.upper()] += 1
            inscription_records.append({
                "period": p,
                "words": words,
                "types": set(words),
                "lens": wl,
                "signs": sg,
                "cv": cv,
            })

    def aggregate(records, label_assignments):
        agg = {p: {"signs": Counter(), "cv": Counter(),
                   "lens": [], "types": set(), "words": []}
               for p in PERIOD_ORDER}
        for rec, lbl in zip(records, label_assignments):
            d = agg[lbl]
            d["signs"].update(rec["signs"])
            d["cv"].update(rec["cv"])
            d["lens"].extend(rec["lens"])
            d["types"].update(rec["types"])
            d["words"].extend(rec["words"])
        return agg

    def stat_block(agg):
        chi2_sum = 0.0
        for p1, p2 in zip(PERIOD_ORDER[:-1], PERIOD_ORDER[1:]):
            chi2, _dof, _p = chi_square_two_lists(agg[p1]["signs"], agg[p2]["signs"])
            chi2_sum += chi2
        jaccs = []
        for p1, p2 in zip(PERIOD_ORDER[:-1], PERIOD_ORDER[1:]):
            jaccs.append(jaccard(agg[p1]["types"], agg[p2]["types"]))
        mean_j = sum(jaccs) / max(len(jaccs), 1)
        max_d = 0.0
        for p1, p2 in zip(PERIOD_ORDER[:-1], PERIOD_ORDER[1:]):
            d, _ = ks_two_sample(agg[p1]["lens"], agg[p2]["lens"])
            if d > max_d:
                max_d = d
        return chi2_sum, 1 - mean_j, max_d

    obs_labels = [r["period"] for r in inscription_records]
    obs_agg = aggregate(inscription_records, obs_labels)
    obs_stats = stat_block(obs_agg)

    rng = random.Random(42)
    n_perm = 10000
    cnt_chi = 0
    cnt_jacc = 0
    cnt_ks = 0
    perm_stats = [[], [], []]
    for _ in range(n_perm):
        labels = obs_labels.copy()
        rng.shuffle(labels)
        agg = aggregate(inscription_records, labels)
        chi2_perm, jacc_div_perm, max_d_perm = stat_block(agg)
        perm_stats[0].append(chi2_perm)
        perm_stats[1].append(jacc_div_perm)
        perm_stats[2].append(max_d_perm)
        if chi2_perm >= obs_stats[0]:
            cnt_chi += 1
        if jacc_div_perm >= obs_stats[1]:
            cnt_jacc += 1
        if max_d_perm >= obs_stats[2]:
            cnt_ks += 1

    def perm_summary(label, observed, count, perm_distribution):
        p = (count + 1) / (n_perm + 1)
        if perm_distribution:
            mean = sum(perm_distribution) / len(perm_distribution)
            var = sum((x - mean) ** 2 for x in perm_distribution) / max(len(perm_distribution) - 1, 1)
            sd = math.sqrt(var)
            z = (observed - mean) / sd if sd > 0 else float("nan")
        else:
            mean = sd = z = float("nan")
        A(f"  {label:<38} obs={observed:.4f}  perm-mean={mean:.4f}  "
          f"perm-sd={sd:.4f}  z={z:+.2f}  p_perm={p:.4f}")

    perm_summary("sum chi^2 over adjacent sign tests", obs_stats[0], cnt_chi, perm_stats[0])
    perm_summary("1 - mean adjacent word-type Jaccard", obs_stats[1], cnt_jacc, perm_stats[1])
    perm_summary("max adjacent word-length KS D", obs_stats[2], cnt_ks, perm_stats[2])
    A("")
    A("Interpretation: p_perm small (<0.05) means the observed cross-period")
    A("difference is larger than expected if period labels were random,")
    A("i.e. genuine drift.  p_perm large means the corpus is consistent with")
    A("a single stable distribution sliced by chronology.")
    A("")

    # ------------------------------------------------------------------
    # Section 10: single-site multi-period comparison
    # ------------------------------------------------------------------
    A("=" * 80)
    A("10. SINGLE-SITE MULTI-PERIOD COMPARISON")
    A("=" * 80)
    A("")
    A("If the same site has tablets in multiple periods, do its words/signs")
    A("change?  Same-site evidence controls for site-specific scribal habits.")
    A("")
    site_period_stats: Dict[str, Dict[str, Dict[str, object]]] = defaultdict(dict)
    for p in PERIOD_ORDER:
        for site, ws in period_data[p]["site_to_words"].items():
            site_period_stats[site][p] = {
                "words": ws,
                "types": set(ws),
                "signs": period_data[p]["site_to_signs"][site],
            }
    multi_period_sites = [(s, d) for s, d in site_period_stats.items() if len(d) >= 2 and sum(len(d[p]["words"]) for p in d) >= 20]
    multi_period_sites.sort(key=lambda kv: -sum(len(kv[1][p]["words"]) for p in kv[1]))
    if not multi_period_sites:
        A("  No site has >= 2 periods with >= 20 word tokens combined.")
    else:
        for site, periods_dict in multi_period_sites[:6]:
            ps = [p for p in PERIOD_ORDER if p in periods_dict]
            tokens = sum(len(periods_dict[p]["words"]) for p in ps)
            A(f"  Site: {site} (periods={ps}, total tokens={tokens})")
            for p in ps:
                ws = periods_dict[p]["words"]
                ts = periods_dict[p]["types"]
                A(f"    {p:<6} tokens={len(ws):>4} types={len(ts):>3}  "
                  f"top5={', '.join(w for w, _ in Counter(ws).most_common(5))}")
            for i, p1 in enumerate(ps):
                for p2 in ps[i + 1:]:
                    j = jaccard(periods_dict[p1]["types"], periods_dict[p2]["types"])
                    chi2, dof, p_chi = chi_square_two_lists(
                        periods_dict[p1]["signs"], periods_dict[p2]["signs"])
                    A(f"      {p1} vs {p2}: J(types)={j:.3f}  "
                      f"sign chi2={chi2:.2f} dof={dof} p={fmt_p(p_chi)}")
            A("")
    A("")

    # ------------------------------------------------------------------
    # Section 11: comparator drift rates (qualitative)
    # ------------------------------------------------------------------
    A("=" * 80)
    A("11. QUALITATIVE COMPARISON TO RELATED CORPORA")
    A("=" * 80)
    A("")
    A("Linear B (Mycenaean Greek, ~1450-1200 BCE, ~250 yrs):")
    A("  Different sites (Knossos, Pylos, Thebes) show stable phonography")
    A("  but considerable lexical/morphological turnover (e.g. dialectal")
    A("  variants in personal/place names).  Greek of c.1200 differs from")
    A("  c.1400 in regular sound changes (e.g. pre-Doric phenomena).  Drift")
    A("  is detectable but slow.")
    A("")
    A("Cretan Hieroglyphic (~2100-1600 BCE, ~500 yrs):")
    A("  Shows stable sign inventory across Phaistos / Malia phases; only")
    A("  ~96 signs and high formulaic register make drift hard to detect.")
    A("  No replacement signature is documented.")
    A("")
    A("These comparators show that 200-500 year corpora rarely exhibit a")
    A("punctuated replacement signature; gradual lexical drift is the norm")
    A("when the underlying language is continuous, and is consistent with")
    A("all of H_NEO, H_TYR, H_Isolate.")
    A("")

    # ------------------------------------------------------------------
    # Section 12: verdict
    # ------------------------------------------------------------------
    A("=" * 80)
    A("12. HONEST VERDICT")
    A("=" * 80)
    A("")
    n_sig = sum(1 for _, _, _, sig in bh if sig)
    perm_chi_p = (cnt_chi + 1) / (n_perm + 1)
    perm_jacc_p = (cnt_jacc + 1) / (n_perm + 1)
    perm_ks_p = (cnt_ks + 1) / (n_perm + 1)
    pattern = []
    if punctuated:
        pattern.append(f"PUNCTUATED change at boundaries {punctuated}")
    elif n_sig > 0 or perm_chi_p < 0.05 or perm_jacc_p < 0.05:
        pattern.append("DETECTABLE drift but not punctuated")
    else:
        pattern.append("EXTREME stability; no detectable drift")
    A("Pattern: " + "; ".join(pattern))
    A("")
    A(f"  Adjacent-period FDR-significant tests : {n_sig} of {len(bh)}")
    A(f"  Permutation p (sign-distribution chi^2) : {perm_chi_p:.4f}")
    A(f"  Permutation p (Jaccard divergence)      : {perm_jacc_p:.4f}")
    A(f"  Permutation p (max word-length KS D)    : {perm_ks_p:.4f}")
    A("")
    A("Hypothesis assessment (this test alone, in isolation):")
    A("")
    A("  H_NEO (Neolithic-substrate continuity):")
    A("    Predicts gradual drift over 500 years.  Compatible with")
    A("    detectable but unconcentrated change.  Compatible with extreme")
    A("    stability if the corpus is dominated by a fossilised administrative")
    A("    register (which is the case: ~80% LMIB, almost all accounting).")
    A("")
    A("  H_TYR (Tyrsenian / Etruscoid):")
    A("    Predicts possible drift driven by areal contact, especially in")
    A("    LMIA-LMIB when Cretan-Cycladic-mainland contact intensifies.")
    A("    Compatible with mild drift.")
    A("")
    A("  H_Isolate (true linguistic isolate):")
    A("    Predicts strong continuity, low admixture, low turnover.")
    A("    Compatible with extreme stability.")
    A("")
    A("Discriminating power of this test:")
    A(" - Confounded by register (administrative formulae are conserved by")
    A("   genre, not language).")
    A(" - Confounded by sample sizes (LMIB swamps the corpus).")
    A(" - Confounded by sign inventory: scribal training selects signs,")
    A("   so sign frequencies measure scribal habit, not language.")
    A("")
    A("Conclusion: see numerical results above.  This single test cannot")
    A("by itself separate H_NEO / H_TYR / H_Isolate, but a punctuated")
    A("replacement signature would falsify all three.")
    A("")

    OUTPATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPATH.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPATH}")


if __name__ == "__main__":
    main()
