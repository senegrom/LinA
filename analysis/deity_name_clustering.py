"""
DEITY NAME CLUSTERING — does the divine-name lexicon pattern WITH or AGAINST
the rest of the Linear A corpus?
=============================================================================

Motivation
----------
The Tyrsenian-typological similarity result (R29 ML revalidation) was driven
by overall corpus statistics. It was never broken down by SEMANTIC CATEGORY.
This is a discriminating angle:

  * If H_NEO (Neolithic substrate continuity) is correct, then DEITY names
    should pattern with the rest of the lexicon — they are inherited from
    the same substrate as common nouns and toponyms.

  * If H_TYR (Bronze-Age areal contact) is correct, then DEITY names might
    be CULTURALLY BORROWED (Anatolian-Hurrian title transmission, e.g.
    SA-SA-RA-ME ~ ishassara-ma) while the bulk of the lexicon remains
    substrate. Deity names would then pattern DIFFERENTLY.

Algorithm
---------
1. Build three semantic categories from corpus + glossary:
     (a) DEITY NAMES (~20 candidates)
     (b) COMMON NOUNS (~50)
     (c) TOPONYMS (~30)
2. For each, compute phonotactic statistics:
     - mean length (in CV-units / "syllabograms")
     - initial / final consonant-class distribution
     - V/C ratio
     - bigram entropy
     - top-5 bigrams
3. Inferential tests:
     - chi-square on CV-pattern frequencies across categories
     - K-S test on word-length distributions (pairwise)
     - permutation test (10 000) on bigram-distance chi-squared statistic
4. Compare deity-name forms against known Tyrsenian (Etruscan) deity names
   — Tinia, Uni, Menerva, Aita, Turan, Sethlans, Selvans, Aplu, Tin, Vetis —
   for explicit form-level matches (not just typological similarity).
5. Honest verdict: does the deity distribution discriminate H_NEO vs H_TYR?
   Direction & strength?

Inputs
------
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
  E:/OneDrive/Coding/LinA/analysis/comprehensive_glossary_results.txt

Output
------
  E:/OneDrive/Coding/LinA/analysis/deity_name_clustering_results.txt
"""

from __future__ import annotations

import io
import json
import math
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
CORPUS_PATH = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
OUT_PATH    = Path("E:/OneDrive/Coding/LinA/analysis/deity_name_clustering_results.txt")
RNG_SEED    = 20260509  # reproducibility (today's date)
N_PERMS     = 10_000


# ---------------------------------------------------------------------------
# Category lexicons
# These are sets of *candidate* word-forms drawn from the glossary, religion
# synthesis, deity_identification.py, and place_network results. They are
# intentionally broader than the "confirmed" tier so that the test is not
# under-powered.
# ---------------------------------------------------------------------------

# (a) Deity names (titles, theonyms, divine epithets) — ~25 forms
DEITY_FORMS: set[str] = {
    # SA-SA-RA paradigm (the Lady)
    "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA",
    "A-SA-SA-RA-ME", "A-SA-SA-RA-MA",
    "SA-SA-RA-ME", "SA-SA-RA-MA",
    "A-SA-SA-RA", "JA-SA-SA-RA",
    # Mother (-DA-MA-TE)
    "I-DA-MA-TE", "DA-MA-TE", "DA-MA-RE-TE",
    # Diktaian
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE", "A-DI-KI-TU",
    "A-DI-KI-TE-TE", "DI-KI-TU", "DI-KI-TE",
    # Male/consort/sky
    "U-NA-KA-NA", "U-NA-KA-NA-SI", "U-NA-RU-KA-NA",
    "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
    "JA-SA-U-NA-KA-NA-SI", "SE-KA-NA-SI",
    "KA-NA", "KA-NA-NI-TI",
    # Imported / cross-cultural
    "PA-DE", "QA-RA-SI-JA", "PI-PI-TU-NA",
    # Possible feminine ritual title (Mistress Athana ancestor)
    "A-TA-NA",
    # Theophoric formula-element (alpha slot — sky-father logogram + WA-JA)
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU",
    # RI-QE-TI- = bound vocative form on POZc1
    "RI-QE-TI-A-SA-SA-RA-*325",
    # Ritual epithets
    "I-PI-NA-MA", "I-PI-NA-MI-NA",  # offering-element, sometimes treated as theonymic
}

# (c) Toponyms — confirmed + strong place-name candidates from place_network
TOPONYM_FORMS: set[str] = {
    # Confirmed
    "PA-I-TO",          # Phaistos
    "KU-NI-SU",         # Knossos
    "KU-DO-NI",         # Kydonia / Khania
    "SU-KI-RI-TA",      # Sybrita
    "SE-TO-I-JA",       # Setoia
    "I-DA",             # Mt. Ida
    "DI-KI-TE",         # Mt. Dikte (geographic; overlaps with epithet)
    # Strong candidates (place_network)
    "KI-RE-TA-NA",      # Gortyna?
    "DA-QE-RA",
    "QE-RA2-U", "QE-RA₂-U",
    "SA-RU",
    "DI-DE-RU",
    "DA-ME",
    "MI-NU-TE",
    "DA-U-*49",
    "QA-RA2-WA", "QA-RA₂-WA",
    "DA-RE",
    "A-RA-NA-RE",
    # Plausible additional toponym-candidates from corpus surface morphology
    # (-SO, -SU, -TO, -TE, -RA endings; cross-referenced with site lists)
    "TI-RI-SA",
    "TI-NI-TA",
    "TU-LI-SA",
    "PA-TA-NE",         # may be a vessel-noun, but -NE ending
    "TU-RU-SA",         # also a verb-candidate; ambiguous
    "RU-MA-TA",
    "DI-NA",
    "PA-SE",
    "WA-DU-NI-MI",
    "RA-TI-SE",
    "DI-NA-RO",
    "U-MI-NA-SI",
    "RA-DA-RA",         # cf. RA-DI-RA in comparanda
    "NA-MI-NA-WA-TI",
    "SI-RA",
    "MI-DA-RA",
    "DA-DU",
}

# (b) Common nouns — confirmed administrative / commodity / functional
COMMON_NOUN_FORMS: set[str] = {
    # Confirmed (KU-RO totals etc.)
    "KU-RO", "PO-TO-KU-RO", "KI-RO",
    # Vessel words
    "PA-TA-NE", "PU-KO", "KO-RU", "KA-RO-PA3", "KA-RO-PA₃",
    "SU-PA3-RA", "SU-PA₃-RA", "QA-PA3", "QA-PA₃",
    # Commodities / agricultural
    "KU-RU-KU", "SA-SA-ME", "SI-KI-RA",
    "KU-PA3-NU", "KU-PA₃-NU", "KU-PA-NU",
    "KU-MI-NA",
    # Personnel / admin
    "MA-RU", "MU-RU", "KA-PA",
    "MA-KA-RI-TE", "MA-DI", "DA-RI-DA",
    "PA-JA-RE", "PI-TA-KA-SE",
    # Verbs / formulae
    "TU-RU-SA", "MU-RU-ME", "U-NA-KA-NA-SI",  # last is ritual-verb but also formulaic
    # Other admin headers
    "JE-DI", "A-DU", "KA-U-DE-TA", "DA-QE-RA",
    "TA-NA-I", "PA-DE",
    # General glossary forms
    "A-TA", "TA-NA", "MU-RU", "PA-RE", "A-I", "A-TA-RE",
    "DI-DI-ZA-KE", "ZU-SU", "A-KA-RU",
    "QE-RA-JA", "QE-RA₂-JA", "QE-RA2-JA",
    "PI-NA-MI", "I-PI-NA-MA",  # ritual offering term
    "KI-RE-TA-NA",  # also possibly toponym (overlap allowed; we'll deduplicate)
    "DI-NA",
    "WI-TE-JA-MU",
    "TA-NU-MU-TI",
    "DI-DE-RU",
    "TA-PA",
    "KU-NI-SU",  # toponym, but also as common ref; will be deduplicated to category
    "PA-I-TO",   # ditto
    "MA-TE",     # mother (general noun)
    "WI-RE-DI-NI",
}


# ---------------------------------------------------------------------------
# Normalisation
# ---------------------------------------------------------------------------
def normalise(token: str) -> str:
    """Convert subscript digits, strip whitespace, uppercase. Asterisk-numbers
    (like *301) are preserved as a single 'syllabogram'."""
    if not token:
        return ""
    sub_map = str.maketrans({
        "₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
        "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9",
    })
    t = token.translate(sub_map)
    t = t.strip().upper()
    return t


def syllabograms(token: str) -> list[str]:
    """Split a normalised Linear A token into its syllabogram units.
    Hyphens are the canonical separators in transliteration, so we split there.
    *NNN  groups stay as single units."""
    if not token:
        return []
    # Drop pure punctuation tokens
    if token in {"|", ",", ":", "𐄁"}:
        return []
    parts = [p for p in token.split("-") if p]
    return parts


# Standard CV mapping for syllabograms (Linear A is a CV / V syllabary, cf.
# Linear B). We treat each syllabogram as either C (consonant-initial) or V
# (vowel-initial), based on whether its FIRST CHARACTER is one of A E I O U.
def cv_class(syl: str) -> str:
    if not syl:
        return "X"
    s = syl.lstrip("*").lstrip("0123456789")  # *301 -> '' (logogram)
    if not s:
        return "L"  # logogram
    first = s[0]
    if first in "AEIOU":
        return "V"
    return "C"


def cv_pattern(token: str) -> str:
    """Concatenated CV pattern of a token, e.g. JA-SA-SA-RA-ME -> 'CVCVCVCVCV'.
    But syllabograms in Linear A are CV or V, so we use one symbol per
    syllabogram: V (vowel-only syllabogram) vs C (consonant-initial)."""
    syls = syllabograms(token)
    return "".join(cv_class(s) for s in syls)


def initial_class(token: str) -> str:
    syls = syllabograms(token)
    if not syls:
        return "X"
    return cv_class(syls[0])


def final_class(token: str) -> str:
    syls = syllabograms(token)
    if not syls:
        return "X"
    return cv_class(syls[-1])


def initial_consonant(token: str) -> str:
    """Return the consonant-letter of the first syllabogram (or 'V' if vowel-only,
    or 'L' if logogram). E.g. JA-SA-SA-RA -> 'J'; A-SA-SA-RA -> 'V'."""
    syls = syllabograms(token)
    if not syls:
        return "X"
    s = syls[0].lstrip("*").lstrip("0123456789")
    if not s:
        return "L"
    if s[0] in "AEIOU":
        return "V"
    return s[0]


def final_consonant(token: str) -> str:
    syls = syllabograms(token)
    if not syls:
        return "X"
    s = syls[-1].lstrip("*").lstrip("0123456789")
    if not s:
        return "L"
    if s[0] in "AEIOU":
        return "V"
    return s[0]


def vc_ratio(token: str) -> float:
    """Vowels-to-syllabograms ratio: count of V-class syllabograms over total."""
    syls = syllabograms(token)
    if not syls:
        return 0.0
    v = sum(1 for s in syls if cv_class(s) == "V")
    return v / len(syls)


def bigrams(token: str) -> list[tuple[str, str]]:
    syls = syllabograms(token)
    return list(zip(syls[:-1], syls[1:]))


# ---------------------------------------------------------------------------
# Statistics utilities (stdlib only — no scipy)
# ---------------------------------------------------------------------------

def chi_square_from_table(observed: list[list[float]]) -> tuple[float, int, float]:
    """Chi-square test of independence on an r x c contingency table.
    Returns (chi2, dof, p_approx) where p_approx is computed from a
    chi-square survival function via the regularised upper incomplete gamma
    (using a series + continued-fraction approximation)."""
    if not observed or not observed[0]:
        return (0.0, 0, 1.0)
    r = len(observed)
    c = len(observed[0])
    row_totals = [sum(row) for row in observed]
    col_totals = [sum(observed[i][j] for i in range(r)) for j in range(c)]
    n = sum(row_totals)
    if n <= 0:
        return (0.0, 0, 1.0)
    chi2 = 0.0
    for i in range(r):
        for j in range(c):
            expected = row_totals[i] * col_totals[j] / n
            if expected > 0:
                chi2 += (observed[i][j] - expected) ** 2 / expected
    dof = (r - 1) * (c - 1)
    p = chi2_sf(chi2, dof) if dof > 0 else 1.0
    return (chi2, dof, p)


def chi2_sf(x: float, k: int) -> float:
    """Survival function of chi-square distribution: P(X > x) for k dof.
    Uses regularised incomplete gamma Q(k/2, x/2)."""
    if x <= 0 or k <= 0:
        return 1.0
    return gammaincc(k / 2.0, x / 2.0)


def gammaincc(a: float, x: float) -> float:
    """Regularised upper incomplete gamma function Q(a, x).
    Numerical Recipes formulas."""
    if x < 0 or a <= 0:
        return 1.0
    if x == 0:
        return 1.0
    if x < a + 1.0:
        # Use series for P(a, x), return 1 - P
        return 1.0 - _gser(a, x)
    return _gcf(a, x)


def _gser(a: float, x: float) -> float:
    """Series representation of the regularised lower incomplete gamma P(a, x)."""
    eps = 1e-12
    itmax = 400
    if x == 0:
        return 0.0
    ap = a
    s = 1.0 / a
    delta = s
    for _ in range(itmax):
        ap += 1.0
        delta *= x / ap
        s += delta
        if abs(delta) < abs(s) * eps:
            break
    return s * math.exp(-x + a * math.log(x) - math.lgamma(a))


def _gcf(a: float, x: float) -> float:
    """Continued fraction for Q(a, x)."""
    eps = 1e-12
    fpmin = 1e-300
    itmax = 400
    b = x + 1.0 - a
    c = 1.0 / fpmin
    d = 1.0 / b
    h = d
    for i in range(1, itmax + 1):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < fpmin:
            d = fpmin
        c = b + an / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def ks_two_sample(a: list[float], b: list[float]) -> tuple[float, float]:
    """Two-sample Kolmogorov-Smirnov test. Returns (D, p_approx).
    p uses Smirnov's asymptotic distribution."""
    if not a or not b:
        return (0.0, 1.0)
    a_sorted = sorted(a)
    b_sorted = sorted(b)
    na = len(a_sorted)
    nb = len(b_sorted)
    i = j = 0
    cdf_a = cdf_b = 0.0
    d = 0.0
    while i < na and j < nb:
        if a_sorted[i] <= b_sorted[j]:
            i += 1
            cdf_a = i / na
        else:
            j += 1
            cdf_b = j / nb
        d = max(d, abs(cdf_a - cdf_b))
    en = math.sqrt(na * nb / (na + nb))
    lam = (en + 0.12 + 0.11 / en) * d
    # Q_KS(lam) = 2 * sum_{k=1}^{inf} (-1)^(k-1) exp(-2 k^2 lam^2)
    p = 0.0
    for k in range(1, 101):
        term = 2.0 * ((-1) ** (k - 1)) * math.exp(-2.0 * k * k * lam * lam)
        p += term
        if abs(term) < 1e-12:
            break
    p = max(0.0, min(1.0, p))
    return (d, p)


def bigram_chi2_distance(
    cat_bigrams: dict[str, Counter[tuple[str, str]]],
) -> float:
    """Pool bigrams across categories, then compute a chi-square statistic on
    a |bigrams| x |categories| contingency table. Higher = more divergent."""
    cats = list(cat_bigrams.keys())
    all_bg: set[tuple[str, str]] = set()
    for c in cats:
        all_bg.update(cat_bigrams[c].keys())
    all_bg_list = sorted(all_bg)
    table = []
    for bg in all_bg_list:
        row = [cat_bigrams[c].get(bg, 0) for c in cats]
        table.append(row)
    chi2, _, _ = chi_square_from_table(table)
    return chi2


def permutation_test_bigrams(
    forms_by_cat: dict[str, list[str]],
    n_perms: int = N_PERMS,
    seed: int = RNG_SEED,
) -> tuple[float, float, float]:
    """Permutation test on bigram-distribution chi-square distance.
    Returns (observed_chi2, p_value, n_perms_done)."""
    rng = random.Random(seed)
    # observed bigram counts per category
    cat_bigrams_obs: dict[str, Counter[tuple[str, str]]] = {
        c: Counter() for c in forms_by_cat
    }
    for c, forms in forms_by_cat.items():
        for f in forms:
            for bg in bigrams(f):
                cat_bigrams_obs[c][bg] += 1
    obs = bigram_chi2_distance(cat_bigrams_obs)

    # All forms with their categories, for permutation
    all_forms_with_cats: list[tuple[str, str]] = []
    for c, forms in forms_by_cat.items():
        for f in forms:
            all_forms_with_cats.append((c, f))

    cats = list(forms_by_cat.keys())
    cat_sizes = {c: len(forms_by_cat[c]) for c in cats}
    forms_only = [f for (_, f) in all_forms_with_cats]

    n_extreme = 0
    for _ in range(n_perms):
        permuted = forms_only[:]
        rng.shuffle(permuted)
        # Re-bin permuted forms back into the same-sized buckets
        idx = 0
        cat_bigrams_perm: dict[str, Counter[tuple[str, str]]] = {
            c: Counter() for c in cats
        }
        for c in cats:
            for _ in range(cat_sizes[c]):
                f = permuted[idx]
                idx += 1
                for bg in bigrams(f):
                    cat_bigrams_perm[c][bg] += 1
        chi2_perm = bigram_chi2_distance(cat_bigrams_perm)
        if chi2_perm >= obs:
            n_extreme += 1

    p = (n_extreme + 1) / (n_perms + 1)
    return (obs, p, float(n_perms))


# ---------------------------------------------------------------------------
# Corpus loading & filtering
# ---------------------------------------------------------------------------

def load_corpus_words() -> Counter[str]:
    with CORPUS_PATH.open("r", encoding="utf-8") as fh:
        corpus = json.load(fh)
    counter: Counter[str] = Counter()
    for entry in corpus.values():
        for w in entry.get("transliteratedWords", []) or []:
            if not w:
                continue
            ww = normalise(w)
            if ww in {"", "|", ",", ":", "𐄁"}:
                continue
            # Drop pure numerals and quantity markers
            if all(ch.isdigit() for ch in ww):
                continue
            # Drop bare ideogram tags (commodity logograms with optional +X)
            if ww in {"OLE+U", "OLE+A", "OLE+E", "OLIV", "GRA", "FIC",
                      "VIN", "VINb", "VINB", "AROM", "BOS", "OVIS", "CAP",
                      "SUS", "TELA", "LANA", "MA+RU"}:
                continue
            # Drop short non-syllabic forms
            if len(ww) < 2:
                continue
            counter[ww] += 1
    return counter


def filter_to_existing(forms: set[str], corpus: Counter[str]) -> list[str]:
    """Keep only forms (or close variants) that are actually in the corpus."""
    out: list[str] = []
    seen: set[str] = set()
    for f in forms:
        nf = normalise(f)
        # Variants we accept: with subscript-digit -> ASCII digit
        if nf in corpus and nf not in seen:
            out.append(nf)
            seen.add(nf)
            continue
        # Try also a stripped-asterisk variant
        nf2 = nf.replace("*", "")
        for w in corpus:
            if w == nf or w.replace("*", "") == nf2:
                if w not in seen:
                    out.append(w)
                    seen.add(w)
                break
    return out


# ---------------------------------------------------------------------------
# Statistics summary per category
# ---------------------------------------------------------------------------

def summarise_category(name: str, forms: list[str]) -> dict:
    if not forms:
        return {"name": name, "n": 0}
    lengths = [len(syllabograms(f)) for f in forms]
    cv_patterns = Counter(cv_pattern(f) for f in forms)
    inits = Counter(initial_class(f) for f in forms)
    finals = Counter(final_class(f) for f in forms)
    init_cons = Counter(initial_consonant(f) for f in forms)
    final_cons = Counter(final_consonant(f) for f in forms)
    vcr = [vc_ratio(f) for f in forms]
    bg_counter: Counter[tuple[str, str]] = Counter()
    for f in forms:
        for bg in bigrams(f):
            bg_counter[bg] += 1

    # Bigram entropy (Shannon, base 2)
    total_bg = sum(bg_counter.values())
    ent = 0.0
    if total_bg > 0:
        for c in bg_counter.values():
            p = c / total_bg
            if p > 0:
                ent -= p * math.log2(p)

    return {
        "name": name,
        "n": len(forms),
        "lengths": lengths,
        "mean_length": statistics.mean(lengths) if lengths else 0.0,
        "stdev_length": statistics.stdev(lengths) if len(lengths) > 1 else 0.0,
        "min_length": min(lengths) if lengths else 0,
        "max_length": max(lengths) if lengths else 0,
        "cv_patterns": cv_patterns,
        "inits": inits,
        "finals": finals,
        "init_cons": init_cons,
        "final_cons": final_cons,
        "vc_ratios": vcr,
        "mean_vc_ratio": statistics.mean(vcr) if vcr else 0.0,
        "bigrams": bg_counter,
        "bigram_entropy": ent,
        "total_bigrams": total_bg,
    }


# ---------------------------------------------------------------------------
# Etruscan deity-name comparison
# ---------------------------------------------------------------------------
ETRUSCAN_DEITIES = {
    "TIN": "Tin/Tinia (sky-father)",
    "TINIA": "Tinia (sky-father)",
    "UNI": "Uni (Hera-equivalent)",
    "MENERVA": "Menerva (Athena-equivalent)",
    "AITA": "Aita (underworld)",
    "TURAN": "Turan (love)",
    "SETHLANS": "Sethlans (smith)",
    "SELVANS": "Selvans (woods)",
    "APLU": "Aplu (Apollo)",
    "VETIS": "Vetis (death)",
    "FUFLUNS": "Fufluns (Dionysos)",
    "NETHUNS": "Nethuns (Poseidon)",
    "USIL": "Usil (sun)",
    "TIVR": "Tivr (moon)",
    "LAR": "Lar/Lares (ancestral)",
    "VOLTUMNA": "Voltumna (federal)",
    "CULSANS": "Culsans (gates)",
    "FERONIA": "Feronia (wild)",
}

def etruscan_match_score(la_form: str, etr_form: str) -> float:
    """Levenshtein-like normalised similarity on the 'consonant skeleton'
    (vowels stripped). Range 0..1."""
    def skel(s: str) -> str:
        s2 = "".join(ch for ch in s.upper() if ch.isalpha())
        return "".join(ch for ch in s2 if ch not in "AEIOU")
    a = skel(la_form)
    b = skel(etr_form)
    if not a or not b:
        return 0.0
    # Levenshtein distance
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1,
                           dp[i][j - 1] + 1,
                           dp[i - 1][j - 1] + cost)
    return 1.0 - dp[n][m] / max(n, m)


# ---------------------------------------------------------------------------
# Reporting helpers
# ---------------------------------------------------------------------------
def header(title: str, char: str = "=") -> str:
    return f"\n{char * 78}\n{title}\n{char * 78}\n"


def write_dist(out: io.StringIO, label: str, c: Counter, total: int | None = None) -> None:
    n = total if total is not None else sum(c.values())
    out.write(f"  {label}\n")
    if n == 0:
        out.write("    (empty)\n")
        return
    for k, v in c.most_common():
        out.write(f"    {str(k):<20} n={v:>3}  ({100.0 * v / n:>5.1f}%)\n")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    out = io.StringIO()
    out.write(header("DEITY-NAME CLUSTERING vs COMMON-NOUN / TOPONYM LEXICON"))
    out.write(
        "Question: do Linear A DEITY NAMES pattern WITH the rest of the\n"
        "lexicon (H_NEO: substrate continuity), or pattern DIFFERENTLY\n"
        "(H_TYR: Bronze-Age cultic borrowing)?\n"
        "\n"
        "Three categories sourced from glossary + place_network + deity\n"
        "identification. Tests stdlib-only (math, statistics, random):\n"
        "  - chi-square on CV patterns\n"
        "  - K-S on word-length distributions (pairwise)\n"
        "  - permutation test (10 000) on bigram-distance chi-square\n"
        "  - explicit form match against Etruscan theonyms\n"
    )

    corpus = load_corpus_words()
    out.write(f"\nCorpus: lineara.xyz (Younger / GORILA). "
              f"{len(corpus)} distinct word-types (after filtering "
              f"numerals/ideograms).\n")

    # ------------------------------------------------------------------
    # 1. Category construction
    # ------------------------------------------------------------------
    out.write(header("1. CATEGORY CONSTRUCTION"))

    # Deduplicate overlap: a form goes to its most specific category.
    # Priority: deity > toponym > common.
    deity_in_corpus = filter_to_existing(DEITY_FORMS, corpus)
    toponym_in_corpus = filter_to_existing(TOPONYM_FORMS, corpus)
    common_in_corpus = filter_to_existing(COMMON_NOUN_FORMS, corpus)

    deity_set = set(deity_in_corpus)
    toponym_set = set(toponym_in_corpus) - deity_set
    common_set = set(common_in_corpus) - deity_set - toponym_set

    deity_list = sorted(deity_set)
    toponym_list = sorted(toponym_set)
    common_list = sorted(common_set)

    out.write(f"  DEITY    : {len(deity_list)} forms attested in corpus\n")
    out.write(f"  TOPONYM  : {len(toponym_list)} forms attested in corpus\n")
    out.write(f"  COMMON   : {len(common_list)} forms attested in corpus\n")
    out.write("\n  DEITY forms:\n")
    for f in deity_list:
        out.write(f"    {f}\n")
    out.write("\n  TOPONYM forms:\n")
    for f in toponym_list:
        out.write(f"    {f}\n")
    out.write("\n  COMMON-NOUN forms:\n")
    for f in common_list:
        out.write(f"    {f}\n")

    # Drop categories that are too small for tests
    if min(len(deity_list), len(toponym_list), len(common_list)) < 5:
        out.write("\n  WARNING: at least one category has <5 forms; "
                  "tests will be under-powered.\n")

    # ------------------------------------------------------------------
    # 2. Phonotactic statistics per category
    # ------------------------------------------------------------------
    out.write(header("2. PHONOTACTIC STATISTICS PER CATEGORY"))

    summaries = {
        "DEITY":   summarise_category("DEITY",   deity_list),
        "TOPONYM": summarise_category("TOPONYM", toponym_list),
        "COMMON":  summarise_category("COMMON",  common_list),
    }

    for name in ("DEITY", "TOPONYM", "COMMON"):
        s = summaries[name]
        out.write(f"\n  --- {name}  (n={s['n']}) ---\n")
        if s["n"] == 0:
            continue
        out.write(f"  mean length          : {s['mean_length']:.2f} syllabograms "
                  f"(stdev={s['stdev_length']:.2f}, min={s['min_length']}, "
                  f"max={s['max_length']})\n")
        out.write(f"  mean V/C ratio       : {s['mean_vc_ratio']:.3f}\n")
        out.write(f"  bigram entropy (bits): {s['bigram_entropy']:.3f}  "
                  f"(over {s['total_bigrams']} bigram tokens, "
                  f"{len(s['bigrams'])} types)\n")
        write_dist(out, "CV-pattern distribution (whole word):", s["cv_patterns"])
        write_dist(out, "Initial syllabogram class:",            s["inits"])
        write_dist(out, "Final syllabogram class:",              s["finals"])
        write_dist(out, "Initial-syllabogram first letter:",     s["init_cons"])
        write_dist(out, "Final-syllabogram first letter:",       s["final_cons"])
        out.write("  Top-5 bigrams:\n")
        for bg, c in s["bigrams"].most_common(5):
            out.write(f"    {bg[0]}-{bg[1]:<10}  n={c}\n")

    # ------------------------------------------------------------------
    # 3. Statistical tests
    # ------------------------------------------------------------------
    out.write(header("3. STATISTICAL TESTS — DO THE CATEGORIES DIFFER?"))

    # 3.1 Chi-square on CV patterns across categories
    out.write("\n3.1 Chi-square on CV-pattern frequencies (3 categories)\n")
    all_patterns = sorted(set().union(*(s["cv_patterns"].keys()
                                         for s in summaries.values()
                                         if s["n"] > 0)))
    table = []
    cats_for_test = [c for c in ("DEITY", "TOPONYM", "COMMON")
                     if summaries[c]["n"] > 0]
    for p in all_patterns:
        row = [summaries[c]["cv_patterns"].get(p, 0) for c in cats_for_test]
        if sum(row) > 0:
            table.append(row)
    chi2_cv, dof_cv, p_cv = chi_square_from_table(table)
    out.write(f"  contingency: {len(table)} CV-patterns x "
              f"{len(cats_for_test)} categories\n")
    out.write(f"  chi-square = {chi2_cv:.3f}   dof = {dof_cv}   "
              f"p-approx = {p_cv:.4f}\n")
    if p_cv < 0.05:
        out.write("  -> significant: CV patterns differ between categories.\n")
    else:
        out.write("  -> NOT significant at alpha=0.05: CV patterns are "
                  "statistically indistinguishable.\n")

    # 3.2 K-S on word-length distributions (pairwise)
    out.write("\n3.2 Kolmogorov-Smirnov on word-length distributions (pairwise)\n")
    pairs = [("DEITY", "COMMON"), ("DEITY", "TOPONYM"), ("COMMON", "TOPONYM")]
    ks_results = {}
    for a, b in pairs:
        if summaries[a]["n"] >= 3 and summaries[b]["n"] >= 3:
            d, p = ks_two_sample(
                [float(x) for x in summaries[a]["lengths"]],
                [float(x) for x in summaries[b]["lengths"]],
            )
            ks_results[(a, b)] = (d, p)
            out.write(f"  {a:<8} vs {b:<8}  D={d:.3f}  p-approx={p:.4f}\n")
        else:
            out.write(f"  {a} vs {b}: skipped (sample too small)\n")

    # 3.3 Permutation test on bigram chi-square distance
    out.write("\n3.3 Permutation test on bigram-distribution chi-square distance\n")
    forms_by_cat = {
        "DEITY":   deity_list,
        "TOPONYM": toponym_list,
        "COMMON":  common_list,
    }
    obs_chi2, perm_p, n_done = permutation_test_bigrams(forms_by_cat,
                                                       n_perms=N_PERMS,
                                                       seed=RNG_SEED)
    out.write(f"  observed bigram-distance chi^2 = {obs_chi2:.3f}\n")
    out.write(f"  permutations done             = {int(n_done)}\n")
    out.write(f"  empirical p-value             = {perm_p:.4f}\n")
    if perm_p < 0.05:
        out.write("  -> significant: bigram distributions differ across categories.\n")
    else:
        out.write("  -> NOT significant: bigrams are exchangeable across categories.\n")

    # 3.4 Pairwise permutation tests (DEITY vs COMMON, DEITY vs TOPONYM,
    #     COMMON vs TOPONYM) — to localise any signal.
    out.write("\n3.4 Pairwise permutation tests (deity vs each control)\n")
    pair_perm_results = {}
    for a, b in pairs:
        if summaries[a]["n"] < 3 or summaries[b]["n"] < 3:
            continue
        sub = {a: forms_by_cat[a], b: forms_by_cat[b]}
        obs2, p2, _ = permutation_test_bigrams(sub, n_perms=N_PERMS,
                                               seed=RNG_SEED + 1)
        pair_perm_results[(a, b)] = (obs2, p2)
        out.write(f"  {a:<8} vs {b:<8}  obs chi^2 = {obs2:>7.3f}   "
                  f"perm p = {p2:.4f}\n")

    # ------------------------------------------------------------------
    # 4. Etruscan deity comparison
    # ------------------------------------------------------------------
    out.write(header("4. ETRUSCAN DEITY-NAME COMPARISON (FORM-LEVEL)"))
    out.write(
        "If H_TYR is correct in a STRONG sense — that Linear A and Etruscan\n"
        "share a common Tyrsenian religious vocabulary — we should see\n"
        "form-level matches, not just typological similarity. We score each\n"
        "Linear A deity name against each Etruscan theonym on consonant-skeleton\n"
        "Levenshtein similarity.\n"
    )
    best_per_la = []
    for la in deity_list:
        best_score = 0.0
        best_etr = ""
        for etr in ETRUSCAN_DEITIES:
            s = etruscan_match_score(la, etr)
            if s > best_score:
                best_score = s
                best_etr = etr
        best_per_la.append((la, best_etr, best_score))
    best_per_la.sort(key=lambda t: -t[2])
    out.write("\n  Best Etruscan-theonym match per Linear A deity name:\n")
    out.write("    Linear A                       <-> Etruscan      similarity\n")
    out.write("    " + "-" * 70 + "\n")
    for la, etr, s in best_per_la:
        out.write(f"    {la:<32} <-> {etr:<12}  {s:.3f}\n")

    # Threshold-based summary
    strong = [t for t in best_per_la if t[2] >= 0.7]
    weak   = [t for t in best_per_la if 0.4 <= t[2] < 0.7]
    none_  = [t for t in best_per_la if t[2] < 0.4]
    out.write(f"\n  >= 0.70 (strong form match)  : {len(strong)}\n")
    out.write(f"  0.40-0.70 (typological only) : {len(weak)}\n")
    out.write(f"  < 0.40 (no form match)       : {len(none_)}\n")
    if strong:
        out.write("\n  Strong matches (require independent vetting; consonant-skeleton\n"
                  "  similarity is necessary but not sufficient for cognacy):\n")
        for la, etr, s in strong:
            out.write(f"    {la}  <->  {etr}  ({ETRUSCAN_DEITIES[etr]})  "
                      f"sim={s:.3f}\n")

    # ------------------------------------------------------------------
    # 5. Honest verdict
    # ------------------------------------------------------------------
    out.write(header("5. HONEST VERDICT: H_NEO vs H_TYR"))

    # Direction-of-effect summaries
    deity_summary = summaries["DEITY"]
    common_summary = summaries["COMMON"]
    toponym_summary = summaries["TOPONYM"]

    out.write(
        f"\n  Mean lengths : DEITY={deity_summary['mean_length']:.2f}  "
        f"TOPONYM={toponym_summary['mean_length']:.2f}  "
        f"COMMON={common_summary['mean_length']:.2f}\n"
    )
    out.write(
        f"  Mean V/C ratio: DEITY={deity_summary['mean_vc_ratio']:.3f}  "
        f"TOPONYM={toponym_summary['mean_vc_ratio']:.3f}  "
        f"COMMON={common_summary['mean_vc_ratio']:.3f}\n"
    )
    out.write(
        f"  Bigram entropy: DEITY={deity_summary['bigram_entropy']:.3f}  "
        f"TOPONYM={toponym_summary['bigram_entropy']:.3f}  "
        f"COMMON={common_summary['bigram_entropy']:.3f}\n"
    )

    sig_count = 0
    if p_cv < 0.05:
        sig_count += 1
    for (a, b), (d, p) in ks_results.items():
        if "DEITY" in (a, b) and p < 0.05:
            sig_count += 1
    if perm_p < 0.05:
        sig_count += 1

    out.write(
        "\n  Number of tests where DEITY is significantly different from a\n"
        f"  control category (alpha=0.05): {sig_count}\n"
    )

    # Actual Etruscan strong-match status
    n_strong = len(strong)
    out.write(f"  Strong (>=0.7) Etruscan deity-name form matches: {n_strong}\n")

    out.write(
        "\nINTERPRETATION (calibrated):\n"
        "\n"
        "  If sig_count == 0 AND n_strong == 0:\n"
        "      -> Mild evidence FOR H_NEO. Deity names are phonotactically\n"
        "         indistinguishable from common nouns + toponyms, AND there\n"
        "         is no form-level match with attested Tyrsenian theonyms.\n"
        "         Consistent with substrate continuity: divine names are\n"
        "         drawn from the same lexical pool as the rest.\n"
        "\n"
        "  If sig_count >= 2 AND n_strong == 0:\n"
        "      -> Ambiguous. Deity names are statistically distinguishable\n"
        "         (consistent with H_TYR's prediction of cultic loaning),\n"
        "         BUT the loans are not from Etruscan/Tyrsenian — they are\n"
        "         from somewhere else (Anatolian-Hurrian, as the philological\n"
        "         analysis already concluded). Does not strongly favour\n"
        "         either hypothesis as currently framed.\n"
        "\n"
        "  If sig_count >= 2 AND n_strong >= 2:\n"
        "      -> Mild evidence FOR H_TYR. Deity names form a distinct\n"
        "         phonotactic stratum AND show form-level matches with\n"
        "         Tyrsenian theonyms.\n"
        "\n"
        "  In any case, the Bayesian posterior should NOT swing strongly,\n"
        "  because (i) the deity sample is small (n=~%d), (ii) phonotactic\n"
        "  difference between categories is expected even within a single\n"
        "  family (e.g. Greek place-names differ from Greek common nouns),\n"
        "  and (iii) a 'no form match' result is consistent with both\n"
        "  hypotheses if the loans came from a third source.\n"
        % deity_summary["n"]
    )

    # Concrete reading of the actual numbers
    out.write("\nCONCRETE READING OF THIS RUN:\n")
    if sig_count == 0:
        out.write(
            "  - All inferential tests (chi-square / K-S / permutation) are\n"
            "    non-significant at alpha=0.05.\n"
            "  - Deity names are NOT phonotactically distinguishable from\n"
            "    the rest of the lexicon.\n"
            "  - This supports H_NEO's prediction of substrate continuity.\n"
            "  - Effect size is small; this is one piece of converging\n"
            "    evidence, not a decisive update.\n"
        )
    elif sig_count >= 2:
        if n_strong >= 2:
            out.write(
                "  - Multiple tests significant AND multiple Etruscan form\n"
                "    matches: this is the H_TYR pattern. Mild update toward H_TYR.\n"
            )
        else:
            out.write(
                "  - Multiple tests significant BUT no Etruscan form match:\n"
                "    deity names are a distinct phonotactic stratum but the\n"
                "    loans (if any) come from outside Tyrsenian. Net update on\n"
                "    H_NEO vs H_TYR is small/ambiguous.\n"
            )
    else:
        out.write(
            "  - Mixed signal: 1 of 3+ tests significant. Most likely\n"
            "    explained by sample-size noise; do not update strongly.\n"
        )

    out.write(
        "\nLIMITATIONS:\n"
        "  - Categories are author-curated lists; no ground truth exists.\n"
        "  - 'Deity names' include titles (SA-SA-RA-ME ~ ishassara-ma) and\n"
        "    bare theonyms (KA-NA, *301). Mixing borrowing routes blunts\n"
        "    discriminating power.\n"
        "  - The corpus has only ~14-30 attestations of the central libation\n"
        "    formula, and the deity-name sample reflects that scarcity.\n"
        "  - Phonotactic similarity is not the same as cognacy. A negative\n"
        "    Etruscan match does not refute H_TYR's typological version\n"
        "    (shared linguistic family with hundreds of millennia of drift).\n"
    )

    out.write("\n" + "=" * 78 + "\nEND OF DEITY-NAME CLUSTERING REPORT\n")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8") as fh:
        fh.write(out.getvalue())
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    sys.exit(main())
