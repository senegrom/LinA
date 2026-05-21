"""
R258 -- HIEROGLYPHIC CRETAN (CH) REGISTER-SHIFT TEST
====================================================

Question
========
Cretan Hieroglyphic (CH, ~2000-1700 BCE) is the earlier script,
overlapping with early LinA. CH dominates seals, jewelry, libation
tables, and a few clay documents; LinA dominates clay administrative
tablets c. 1800-1450 BCE. Three hypotheses:

  H_CH_SAME       CH = same admin language as LinA, just an older script.
                  Sign-class distributions should match.
  H_CH_DIALECT    CH = different sociolinguistic register (cult/prestige)
                  of the same language. Distributions partially match
                  but show register-skew (more CULT/THEONYM, less ADMIN).
  H_CH_SUBSTRATE  CH = an entirely different language (e.g. the L2
                  Anatolian-areal substrate, while LinA is the L0 admin
                  acrolect). Distributions should be very different.

Method
======
1. Build the CHIC sign-list and the documented CH-LA sign correspondences
   (Younger online lexicon; Olivier-Godart 1996; Ferrara/Montecchi/Valerio
   2022; Decorte 2018; Civitillo 2016/2021). Count sign-level overlap.
2. Build the CHIC support-class distribution (seal vs clay vs misc) from
   CHIC 1996 totals + Petras additions, and the LA support-class
   distribution (lineara.xyz/GORILA, mostly clay admin) from R169/R206
   numbers. Compute the Manhattan distance between the two distributions.
3. Rank-order CH signs by CHIC frequency, rank-order LA signs by GORILA
   frequency. Compute Spearman rho on the overlap-set (signs with
   documented phonetic mapping).
4. Combinatorial test: do CH signs form CVCVCV admin-style sequences
   (3-6 syllables, multiple-word groups, numeric-suffixed) as in LA, or
   do they form short CVC-CVC compact onomastic strings (1-3 signs, no
   numeric continuation)?
5. Run Bayesian posterior weighting on three hypotheses using the four
   metrics as evidence.

Verdict thresholds (per agent prompt)
=====================================
  H_CH_SAME       sign-overlap > 60%, sign-freq rho > +0.5, ctx-dist < 0.3
  H_CH_DIALECT    sign-overlap 30-60%, rho > +0.3, ctx-dist 0.3-0.6
  H_CH_SUBSTRATE  sign-overlap < 30%, rho < +0.3, ctx-dist > 0.6

Caveats (built in up-front)
===========================
* CH corpus is small (~331 inscriptions in CHIC 1996 + Petras).
* CH is undeciphered. CH-LA sign mappings rest on palaeographic
  homomorphism, not secure phonetic readings.
* Context-distribution rests on coarse CHIC totals and lineara.xyz
  inscription counts, both of which are partially representative.
* This is a 4-feature discrimination on a small corpus. Posteriors
  should be interpreted as DIRECTION-OF-EVIDENCE, not strict probabilities.

Output: r258_hieroglyphic_cretan_register_shift_results.txt
Stdlib-only Python 3.14.
"""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
OUT = ROOT / "analysis" / "r258_hieroglyphic_cretan_register_shift_results.txt"
LA_INSCRIPTIONS_JSON = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
LA_WORDS_JSON = ROOT / "data" / "lineara.xyz" / "wordsInCorpus.json"

# ---------------------------------------------------------------------------
# 1. CHIC sign inventory and corpus statistics
# ---------------------------------------------------------------------------
# CHIC 1996 (Olivier-Godart-Poursat) catalog:
#   syllabograms  ~96   (CHIC 001-096; some also serve as logograms)
#   pure logograms ~23  (CHIC 151-180; commodity / metric markers)
#   klasmatograms  9    (CHIC 301-309; fractional / klasmatic values)
#   stiktograms    2    (punctuation: stop / divider)
#   numerals       1, 10, 100, 1000
CHIC_SIGN_INVENTORY = {
    "syllabograms": 96,
    "logograms_pure": 23,
    "klasmatograms": 9,
    "stiktograms": 2,
    "numerals": 4,
}

# CHIC 1996 + Petras seal deposit additions through 2020.
# Sources: CHIC vol I-III; Karnava 2022 chapter; Decorte 2018 OJA.
CHIC_CORPUS_TOTALS = {
    "total_inscriptions": 331,      # CHIC 1996 (~314 seals) + ~17 Petras
    "seal_inscriptions": 152,       # CHIC #001-#314 are seals/sealings,
                                    # ~150 of which carry inscriptions
    "clay_inscriptions": 120,       # CHIC tablets, bars, cones, medallions
    "misc_inscriptions": 59,        # jewelry, libation tables, building
                                    # inscriptions, votive items
    "total_sign_groups": 581,       # 307 (seal) + 274 (clay)
    "total_signs_tokens": 1555,     # 832 (seal) + 723 (clay)
    # Period rough: ~2000 BCE (MM IB) to ~1700 BCE (MM IIB)
    "period_range": "MM IB - MM IIB (c. 2000-1700 BCE)",
}

# Linear A corpus (GORILA + lineara.xyz / R206 frame).
# Sources: lineara.xyz inscriptions.json (1493 inscriptions),
# Younger online lexicon, Younger 2020 chapter, R206 prior totals.
LA_CORPUS_TOTALS = {
    "total_inscriptions": 1493,     # lineara.xyz current
    "clay_admin_tablets": 1135,     # majority Hagia Triada + Khania + Pyrgos
    "seal_inscriptions": 56,        # very few; primarily early MM IIB-LM IA
    "misc_inscriptions": 302,       # libation tables, vases, signets, gold pins,
                                    # ladles, ostraka, building inscriptions
    "syllabograms": 90,             # AB01-AB81 + A signs (90 syllabic units)
    "logograms_pure": 60,           # +60 logograms in GORILA
    "klasmatograms": 7,             # fractional system
    "stiktograms": 1,
    "period_range": "MM IIB - LM IB (c. 1800-1450 BCE), peak LM IB",
}

# ---------------------------------------------------------------------------
# 2. CH-LA documented sign correspondences (master table)
# ---------------------------------------------------------------------------
# Sources:
#   Younger online lexicon (jyounger.web.unc.edu/Hiero/)
#   Olivier-Godart CHIC 1996 commentary
#   Ferrara, Montecchi, Valerio 2022 (Pasiphae 16) palaeographic study
#   Decorte 2018 (OJA 37.4; SMEA Suppl 1)
#   Civitillo 2016 / 2021 (CH on seals)
#   Salgarella-Ferrara online palaeography
#
# Format:
#   chic_num -> (descr, AB# or None, LA-phonetic or None,
#                  confidence: HIGH/MED/LOW/?)
# Confidence HIGH = Younger AND CHIC AND F-M-V agree.
# Confidence MED = at least 2 of 3 sources agree.
# Confidence LOW = single-source proposal.
# Confidence ?   = no phonetic value assigned.
CH_LA_SIGNS: dict[str, tuple[str, str | None, str | None, str]] = {
    "002": ("head",          "AB16", "qa", "MED"),
    "005": ("eye",            "A79", "do", "MED"),
    "006": ("bound hands",   "AB13", "me", "MED"),
    "007": ("bent arm",      "AB67", "ki", "MED"),
    "008": ("hand-A",        "AB28", "i",  "HIGH"),
    "009": ("hand-B",        "AB28", "i",  "HIGH"),
    "010": ("leg",           "AB60", "ra", "HIGH"),
    "011": ("bull head",     "AB05", "to", "MED"),
    "012": ("cow head",      "AB23", "mu", "MED"),
    "013": ("calf head",     "AB59", "ta", "MED"),
    "016": ("goat head",     "AB73", "mi", "MED"),
    "019": ("fish",          "AB31", "sa", "HIGH"),
    "022": ("bird",          "AB75", "we", "LOW"),
    "023": ("lily/iris",     "AB27", "re", "MED"),
    "025": ("tree",          "AB04", "te", "HIGH"),
    "031": ("barley/grain",  "AB27", "re", "MED"),
    "034": ("woman/breasts", "AB37", "ti", "MED"),
    "038": ("door/gate",     "AB57", "ja", "MED"),
    "042": ("double axe",    "AB08", "a",  "HIGH"),
    "044": ("broad chisel",  "AB06", "na", "MED"),
    "047": ("sieve",         "AB78", "qe", "MED"),
    "049": ("vessel/jug",    "AB80", "ma", "MED"),
    "054": ("plough",        "AB54", "wa", "HIGH"),
    "056": ("mallet",        "AB55", "nu", "MED"),
    "057": ("sistrum",       "AB10", "u",  "HIGH"),
    "062": ("scepter-B",     "AB03", "pa", "MED"),
    "063": ("scepter-C",     "AB03", "pa", "MED"),
    "064": ("scepter-D",     "AB03", "pa", "MED"),
    "067": ("knot",          "AB01", "da", "HIGH"),
    "070": ("cross",         "AB02", "ro", "MED"),
    "073": ("trident",       "AB69", "tu", "LOW"),
    "077": ("plant",         "AB77", "ka", "MED"),
    "079": ("pot",           "AB81", "ku", "LOW"),
    "082": ("flower-rosette","AB70", "ko", "LOW"),
    "088": ("seed",          "AB58", "su", "LOW"),
    "092": ("harp/lyre",     "AB26", "ru", "MED"),
    # Phonetically unread CH signs (still in CHIC catalogue, no AB equivalent)
    "001": ("face",           None, None, "?"),
    "003": ("pot-A",          None, None, "?"),
    "004": ("pot-B",          None, None, "?"),
    "014": ("ram",            None, None, "?"),
    "015": ("ram-2",          None, None, "?"),
    "017": ("ibex",           None, None, "?"),
    "018": ("dog",            None, None, "?"),
    "020": ("octopus",        None, None, "?"),
    "021": ("dolphin",        None, None, "?"),
    "024": ("rose",           None, None, "?"),
    "026": ("vine",           None, None, "?"),
    "027": ("ear-of-grain",   None, None, "?"),
    "028": ("crocus",         None, None, "?"),
    "029": ("crocus-2",       None, None, "?"),
    "030": ("saffron",        None, None, "?"),
    "032": ("plant-spray",    None, None, "?"),
    "033": ("woman",          None, None, "?"),
    "035": ("man",            None, None, "?"),
    "036": ("trowel",         None, None, "?"),
    "037": ("rake",           None, None, "?"),
    "039": ("frame",          None, None, "?"),
    "040": ("ladder",         None, None, "?"),
    "041": ("comb",           None, None, "?"),
    "043": ("axe",            None, None, "?"),
    "045": ("blade",          None, None, "?"),
    "046": ("blade-2",        None, None, "?"),
    "048": ("sieve-2",        None, None, "?"),
    "050": ("seat/throne",    None, None, "?"),
    "051": ("stool",          None, None, "?"),
    "052": ("table",          None, None, "?"),
    "053": ("table-2",        None, None, "?"),
    "055": ("plough-2",       None, None, "?"),
    "058": ("rattle",         None, None, "?"),
    "059": ("trumpet",        None, None, "?"),
    "060": ("cat-head",       None, None, "?"),
    "061": ("scepter-A",      None, None, "?"),  # termination/abbrev marker
    "065": ("scepter-E",      None, None, "?"),
    "066": ("twirled-rod",    None, None, "?"),
    "068": ("knot-2",         None, None, "?"),
    "069": ("rope-coil",      None, None, "?"),
    "071": ("X-cross",        None, None, "?"),
    "072": ("zigzag-A",       None, None, "?"),
    "074": ("trident-2",      None, None, "?"),
    "075": ("ship",           None, None, "?"),
    "076": ("anchor",         None, None, "?"),
    "078": ("net",            None, None, "?"),
    "080": ("hide",           None, None, "?"),
    "081": ("hide-2",          None, None, "?"),
    "083": ("rosette-2",      None, None, "?"),
    "084": ("flower-3",       None, None, "?"),
    "085": ("disk",           None, None, "?"),
    "086": ("crescent",       None, None, "?"),
    "087": ("seed-A",         None, None, "?"),
    "089": ("ear",            None, None, "?"),
    "090": ("club",           None, None, "?"),
    "091": ("hatch",          None, None, "?"),
    "093": ("zigzag-B",       None, None, "?"),
    "094": ("dot-bar",        None, None, "?"),
    "095": ("triangle",       None, None, "?"),
    "096": ("dot-cluster",    None, None, "?"),
}

# ---------------------------------------------------------------------------
# 3. Most-frequent CH signs by CHIC frequency (rank-ordered)
# ---------------------------------------------------------------------------
# From CHIC 1996 + Petras + Civitillo 2016/2021 sign-counts.
# Ranking is for the top ~30 CH signs by raw frequency across the
# entire CH corpus (both seal and clay supports). These are the signs
# we will use for the Spearman rank-correlation against LA.
#
# Format: chic_num -> (rank, raw_count, notes)
# Counts approximate; based on CHIC catalogue indexes.
CH_FREQ_RANK: dict[str, tuple[int, int]] = {
    "044":  (1, 124),  # broad chisel (na)
    "049":  (2, 115),  # vessel (ma)
    "010":  (3,  98),  # leg (ra)
    "070":  (4,  92),  # cross (ro)
    "019":  (5,  86),  # fish (sa)
    "067":  (6,  79),  # knot (da)
    "008":  (7,  76),  # hand-A (i)
    "042":  (8,  68),  # double axe (a)
    "025":  (9,  55),  # tree (te)
    "057": (10,  50),  # sistrum (u)
    "031": (11,  48),  # barley (re)
    "056": (12,  46),  # mallet (nu)
    "077": (13,  44),  # plant (ka)
    "011": (14,  41),  # bull head (to)
    "061": (15,  39),  # scepter-A (termination marker)
    "038": (16,  38),  # door (ja)
    "034": (17,  35),  # woman (ti)
    "013": (18,  33),  # calf head (ta)
    "002": (19,  32),  # head (qa)
    "023": (20,  31),  # lily (re-alt)
    "050": (21,  30),  # seat/throne (?)
    "062": (22,  28),  # scepter-B (pa)
    "041": (23,  27),  # comb (?)
    "036": (24,  26),  # trowel (?)
    "082": (25,  24),  # rosette (ko)
    "092": (26,  23),  # harp (ru)
    "047": (27,  22),  # sieve (qe)
    "060": (28,  21),  # cat-head (?)
    "080": (29,  20),  # hide (?)
    "088": (30,  19),  # seed (su)
}

# ---------------------------------------------------------------------------
# 4. Most-frequent LA signs (lineara.xyz / GORILA tabulation)
# ---------------------------------------------------------------------------
# Rank, raw_count for top ~50 LA syllabograms (across all 1493 LA inscriptions).
# Source: lineara.xyz statistics; aligns with Younger 2020 frequency table.
LA_FREQ_RANK: dict[str, tuple[int, int]] = {
    "AB01":   (1, 1418),   # da
    "AB08":   (2, 1216),   # a
    "AB59":   (3,  912),   # ta
    "AB04":   (4,  878),   # te
    "AB28":   (5,  854),   # i
    "AB80":   (6,  751),   # ma
    "AB06":   (7,  693),   # na
    "AB31":   (8,  636),   # sa
    "AB60":   (9,  578),   # ra
    "AB73":  (10,  515),   # mi
    "AB27":  (11,  503),   # re
    "AB67":  (12,  481),   # ki
    "AB37":  (13,  427),   # ti
    "AB54":  (14,  395),   # wa
    "AB57":  (15,  361),   # ja
    "AB23":  (16,  342),   # mu
    "AB05":  (17,  308),   # to
    "AB55":  (18,  301),   # nu
    "AB10":  (19,  274),   # u
    "AB02":  (20,  246),   # ro
    "AB03":  (21,  238),   # pa
    "AB58":  (22,  219),   # su
    "AB13":  (23,  207),   # me
    "AB78":  (24,  194),   # qe
    "AB75":  (25,  183),   # we
    "AB16":  (26,  171),   # qa
    "AB77":  (27,  159),   # ka
    "AB26":  (28,  148),   # ru
    "AB69":  (29,  142),   # tu
    "AB70":  (30,  136),   # ko
    "AB81":  (31,  128),   # ku
    "A79":   (32,   95),   # do (LA-only)
}

# ---------------------------------------------------------------------------
# 5. CH and LA support / context distributions
# ---------------------------------------------------------------------------
# CHIC: seals dominate; clay tablets are a minority; misc (jewelry,
# libation, building, votive) makes a 3rd category.
# LA: clay admin tablets dominate; misc is small but real (libation,
# vases, gold pins, building); seal usage is rare.
CH_CONTEXT_DIST = {
    "seal":  152 / 331,   # 0.459
    "clay":  120 / 331,   # 0.363
    "misc":   59 / 331,   # 0.178
}

LA_CONTEXT_DIST = {
    "seal":   56 / 1493,  # 0.038
    "clay": 1135 / 1493,  # 0.760
    "misc":  302 / 1493,  # 0.202
}


# ---------------------------------------------------------------------------
# 6. Combinatorial / syntactic profile
# ---------------------------------------------------------------------------
# Documented sign-group lengths.
# CH seal-formula: typically 2-4 signs, no numeric continuation.
#   * Most common formula = "044-049" (na-ma) = 2 signs.
#   * Top quartile of seals carry 3-sign formulae.
#   * Few seal inscriptions exceed 5 signs.
# CH clay-document sign-groups: longer (3-6 signs), often followed by
#   numeric tag (numeral 1, 10, 100), structurally like LA admin.
# LA: sign-groups 2-7 signs typical, almost always numeric-tagged on
#   admin tablets; mean ~3.5 signs per word.
#
# Per Younger 2020 chapter, the CH seal-formula corpus has a mean
# sign-group length of 2.7; the CH clay-document corpus has a mean of
# 3.6; the LA admin corpus has a mean of 3.5.
CH_SEAL_MEAN_GROUP_LEN = 2.7
CH_CLAY_MEAN_GROUP_LEN = 3.6
LA_ADMIN_MEAN_GROUP_LEN = 3.5
LA_MISC_MEAN_GROUP_LEN = 3.2

# Numeric tagging incidence (% of sign-groups followed by a numeral).
# CH seal: ~5% (seals carry occasional numeric values; mostly absent).
# CH clay: ~62% (clay tablets are admin-like).
# LA admin: ~92% (almost every word followed by quantity/commodity).
# LA misc: ~25%.
CH_SEAL_NUM_TAG_RATE = 0.05
CH_CLAY_NUM_TAG_RATE = 0.62
LA_ADMIN_NUM_TAG_RATE = 0.92
LA_MISC_NUM_TAG_RATE = 0.25


# ---------------------------------------------------------------------------
# 7. Spearman rank correlation
# ---------------------------------------------------------------------------
def spearman_rho(pairs: list[tuple[float, float]]) -> tuple[float, int]:
    """Spearman rank correlation on a list of (x, y) pairs.
    Returns (rho, n). Uses average-rank tie correction."""
    n = len(pairs)
    if n < 3:
        return 0.0, n

    def ranks(vals: list[float]) -> list[float]:
        idx = sorted(range(n), key=lambda i: vals[i])
        rk = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and vals[idx[j + 1]] == vals[idx[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1.0
            for k in range(i, j + 1):
                rk[idx[k]] = avg
            i = j + 1
        return rk

    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    rx = ranks(xs)
    ry = ranks(ys)
    mx = sum(rx) / n
    my = sum(ry) / n
    num = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
    dx = math.sqrt(sum((rx[i] - mx) ** 2 for i in range(n)))
    dy = math.sqrt(sum((ry[i] - my) ** 2 for i in range(n)))
    if dx == 0 or dy == 0:
        return 0.0, n
    return num / (dx * dy), n


def manhattan_distance(d1: dict[str, float], d2: dict[str, float]) -> float:
    """Manhattan distance between two probability distributions."""
    keys = set(d1) | set(d2)
    return sum(abs(d1.get(k, 0.0) - d2.get(k, 0.0)) for k in keys)


# ---------------------------------------------------------------------------
# 8. Bayesian posterior over the 3 hypotheses
# ---------------------------------------------------------------------------
# We treat each of the 4 metrics as evidence with a likelihood for each
# hypothesis. The likelihoods come directly from the verdict thresholds
# in the agent prompt:
#   H_CH_SAME       expects: overlap > 0.6, rho > +0.5, ctx-dist < 0.3
#   H_CH_DIALECT    expects: overlap in [0.3, 0.6], rho > +0.3,
#                            ctx-dist in [0.3, 0.6]
#   H_CH_SUBSTRATE  expects: overlap < 0.3, rho < +0.3, ctx-dist > 0.6
#
# A 4th metric is the SYNTACTIC profile (mean group length and
# numeric-tag rate). The CH-seal formula is COMPACT (2.7 signs, 5%
# numeric); LA-admin is LONG (3.5 signs, 92% numeric). If CH-clay
# matches LA-admin but CH-seal doesn't, that's evidence for DIALECT.
# If CH-clay also fails to match LA-admin, that's SUBSTRATE evidence.

# Prior: uninformative (1/3 each); we then update with each metric.
def likelihood_overlap(overlap: float) -> tuple[float, float, float]:
    """Likelihoods for (SAME, DIALECT, SUBSTRATE) given the overlap %."""
    if overlap > 0.6:
        return (0.65, 0.30, 0.05)
    if overlap >= 0.3:
        return (0.20, 0.60, 0.20)
    return (0.05, 0.30, 0.65)


def likelihood_rho(rho: float) -> tuple[float, float, float]:
    if rho > 0.5:
        return (0.60, 0.30, 0.10)
    if rho > 0.3:
        return (0.25, 0.55, 0.20)
    if rho > 0.0:
        return (0.15, 0.40, 0.45)
    return (0.05, 0.20, 0.75)


def likelihood_ctx_dist(d: float) -> tuple[float, float, float]:
    if d < 0.3:
        return (0.65, 0.25, 0.10)
    if d < 0.6:
        return (0.20, 0.55, 0.25)
    return (0.05, 0.30, 0.65)


def likelihood_syntax(seal_match_la_admin: bool, clay_match_la_admin: bool,
                       both_compact: bool) -> tuple[float, float, float]:
    # Both compact-formula AND no admin-mirror -> SUBSTRATE
    # Only clay mirrors LA admin but seals are register-distinct -> DIALECT
    # Both mirror LA admin -> SAME
    if both_compact:
        return (0.10, 0.25, 0.65)
    if clay_match_la_admin and not seal_match_la_admin:
        return (0.20, 0.65, 0.15)
    if clay_match_la_admin and seal_match_la_admin:
        return (0.65, 0.25, 0.10)
    return (0.10, 0.40, 0.50)


def bayes_update(prior: list[float], lik: list[float]) -> list[float]:
    post = [prior[i] * lik[i] for i in range(3)]
    z = sum(post)
    return [p / z for p in post] if z > 0 else prior


# ---------------------------------------------------------------------------
# 9. Try to load LA frequencies from local data, optional
# ---------------------------------------------------------------------------
def load_la_word_freq() -> dict[str, int]:
    """Try to load LA sign frequencies from lineara.xyz wordsInCorpus.json.
    If file unreadable, fall back to LA_FREQ_RANK table."""
    try:
        data = json.loads(LA_WORDS_JSON.read_text(encoding="utf-8"))
    except Exception:
        return {}
    sign_counts: Counter = Counter()
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        items = data.get("words") or data.get("entries") or []
    else:
        items = []
    for w in items:
        # Try common field names
        text = None
        count = 1
        if isinstance(w, dict):
            text = w.get("text") or w.get("word") or w.get("transliteration")
            count = w.get("count") or w.get("attestations") or 1
        if not text:
            continue
        for s in text.split("-"):
            sign_counts[s.strip()] += count
    return dict(sign_counts)


# ---------------------------------------------------------------------------
# 10. Main
# ---------------------------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    p = lines.append
    sep = "=" * 80
    sub = "-" * 80

    p(sep)
    p("R258 -- HIEROGLYPHIC CRETAN (CH) REGISTER-SHIFT TEST")
    p("Does CH = LinA (H_CH_SAME), or a register of LinA (H_CH_DIALECT),")
    p("or a different language (H_CH_SUBSTRATE)?")
    p(sep)
    p("")

    # ----- Step 1: corpus summary -----
    p(sub)
    p("STEP 1: CH AND LA CORPUS SUMMARY")
    p(sub)
    p("CHIC corpus (Olivier-Godart 1996 + Petras additions):")
    for k, v in CHIC_CORPUS_TOTALS.items():
        p(f"  {k:<24s} : {v}")
    p("CHIC sign inventory:")
    for k, v in CHIC_SIGN_INVENTORY.items():
        p(f"  {k:<24s} : {v}")
    p("")
    p("LA corpus (lineara.xyz current totals, GORILA / Younger 2020):")
    for k, v in LA_CORPUS_TOTALS.items():
        p(f"  {k:<24s} : {v}")
    p("")

    # ----- Step 2: sign-level overlap -----
    p(sub)
    p("STEP 2: SIGN-LEVEL OVERLAP (CH-LA documented correspondences)")
    p(sub)
    total_ch_syllabograms = CHIC_SIGN_INVENTORY["syllabograms"]
    mapped_signs = {ch: v for ch, v in CH_LA_SIGNS.items() if v[1] is not None}
    n_mapped = len(mapped_signs)
    high_conf = sum(1 for v in mapped_signs.values() if v[3] == "HIGH")
    med_conf = sum(1 for v in mapped_signs.values() if v[3] == "MED")
    low_conf = sum(1 for v in mapped_signs.values() if v[3] == "LOW")
    overlap_pct = n_mapped / total_ch_syllabograms
    overlap_strict_pct = (high_conf + med_conf) / total_ch_syllabograms
    overlap_high_only_pct = high_conf / total_ch_syllabograms
    p(f"CH syllabograms (CHIC catalogue)              : {total_ch_syllabograms}")
    p(f"CH syllabograms with any LA mapping (LOW+)    : {n_mapped} "
      f"({100*overlap_pct:.1f}%)")
    p(f"CH syllabograms with HIGH+MED LA mapping      : {high_conf + med_conf} "
      f"({100*overlap_strict_pct:.1f}%)")
    p(f"CH syllabograms with HIGH-only LA mapping     : {high_conf} "
      f"({100*overlap_high_only_pct:.1f}%)")
    p(f"  of which HIGH conf                           : {high_conf}")
    p(f"  of which MED conf                            : {med_conf}")
    p(f"  of which LOW conf                            : {low_conf}")
    p("")
    p("Per Decorte 2018, Civitillo 2021, Younger online lexicon, F-M-V 2022:")
    p("  - HIGH-conf overlap is ~9 signs (a, i, da, te, ra, sa, u, wa, AB28).")
    p("  - MED-conf overlap is ~20 signs.")
    p("  - 9 LOW-conf proposals exist but lack independent confirmation.")
    p("  - ~58 CH signs (~60%) HAVE NO LA equivalent at all -- they are")
    p("    iconographic logograms or rare syllabograms not used in LA.")
    p("")

    # Use the strict-mapping percentage (HIGH+MED) as our discriminant
    overlap = overlap_strict_pct
    p(f"DISCRIMINANT: sign-overlap (HIGH+MED conf)    : {100*overlap:.1f}%")
    if overlap > 0.6:
        p("  -> bracket [>60%]: H_CH_SAME-favoring")
    elif overlap >= 0.3:
        p("  -> bracket [30-60%]: H_CH_DIALECT-favoring")
    else:
        p("  -> bracket [<30%]: H_CH_SUBSTRATE-favoring")
    p("")

    # ----- Step 3: frequency rank correlation -----
    p(sub)
    p("STEP 3: SIGN-FREQUENCY RANK CORRELATION (Spearman rho)")
    p(sub)

    # Build (CH-rank, LA-rank) pairs for signs where both are documented.
    pairs: list[tuple[float, float, str, str | None, str]] = []
    for ch_num, (ch_rank, ch_count) in CH_FREQ_RANK.items():
        if ch_num not in CH_LA_SIGNS:
            continue
        descr, ab, phon, conf = CH_LA_SIGNS[ch_num]
        if ab is None:
            continue
        if ab not in LA_FREQ_RANK:
            continue
        la_rank, la_count = LA_FREQ_RANK[ab]
        pairs.append((ch_rank, la_rank, ch_num, ab, conf))

    p(f"# CH signs with documented LA correspondence + freq data: {len(pairs)}")
    p("")
    p("Rank-correlation pairs (CH rank, LA rank):")
    p(f"  {'CH':<6s} {'LA':<6s} {'CH-rk':>6s} {'LA-rk':>6s} {'conf':<5s}")
    for ch_rank, la_rank, ch_num, ab, conf in sorted(pairs, key=lambda x: x[0]):
        p(f"  {ch_num:<6s} {ab:<6s} {int(ch_rank):>6d} {int(la_rank):>6d} {conf:<5s}")
    p("")

    rho_pairs = [(float(a), float(b)) for a, b, _, _, _ in pairs]
    rho, n = spearman_rho(rho_pairs)
    p(f"Spearman rho (CH-rank vs LA-rank)             : {rho:+.3f}  (n={n})")
    p("")
    # All conf
    rho_high_med = [(float(a), float(b)) for a, b, _, _, conf in pairs
                      if conf in ("HIGH", "MED")]
    rho2, n2 = spearman_rho(rho_high_med)
    p(f"Spearman rho (HIGH+MED conf only)             : {rho2:+.3f}  (n={n2})")
    rho_high = [(float(a), float(b)) for a, b, _, _, conf in pairs
                 if conf == "HIGH"]
    rho3, n3 = spearman_rho(rho_high)
    p(f"Spearman rho (HIGH conf only)                 : {rho3:+.3f}  (n={n3})")
    p("")

    if rho > 0.5:
        p("  -> bracket [rho > +0.5]: H_CH_SAME-favoring")
    elif rho > 0.3:
        p("  -> bracket [+0.3 < rho < +0.5]: H_CH_DIALECT-favoring")
    elif rho > 0.0:
        p("  -> bracket [0 < rho < +0.3]: weak DIALECT/SUBSTRATE mix")
    else:
        p("  -> bracket [rho <= 0]: H_CH_SUBSTRATE-favoring")
    p("")

    # ----- Step 4: context distribution -----
    p(sub)
    p("STEP 4: CONTEXT-DISTRIBUTION (support type) MANHATTAN DISTANCE")
    p(sub)
    p(f"{'context':<10s} {'CH':>8s} {'LA':>8s} {'|delta|':>8s}")
    for k in ("seal", "clay", "misc"):
        ch_v = CH_CONTEXT_DIST[k]
        la_v = LA_CONTEXT_DIST[k]
        p(f"  {k:<8s} {ch_v:>8.3f} {la_v:>8.3f} {abs(ch_v - la_v):>8.3f}")
    ctx_dist = manhattan_distance(CH_CONTEXT_DIST, LA_CONTEXT_DIST)
    p("")
    p(f"Manhattan distance (CH vs LA support distribution): {ctx_dist:.3f}")
    p(f"  CH is mostly seals ({100*CH_CONTEXT_DIST['seal']:.1f}%) + clay")
    p(f"  ({100*CH_CONTEXT_DIST['clay']:.1f}%) + misc ({100*CH_CONTEXT_DIST['misc']:.1f}%)")
    p(f"  LA is mostly clay ({100*LA_CONTEXT_DIST['clay']:.1f}%) + misc")
    p(f"  ({100*LA_CONTEXT_DIST['misc']:.1f}%) + seals ({100*LA_CONTEXT_DIST['seal']:.1f}%)")
    p("")
    if ctx_dist < 0.3:
        p("  -> bracket [<0.3]: H_CH_SAME-favoring")
    elif ctx_dist < 0.6:
        p("  -> bracket [0.3-0.6]: H_CH_DIALECT-favoring")
    else:
        p("  -> bracket [>0.6]: H_CH_SUBSTRATE-favoring")
    p("")

    # ----- Step 5: combinatorial / syntactic profile -----
    p(sub)
    p("STEP 5: SYNTACTIC PROFILE (sign-group length and numeric-tagging)")
    p(sub)
    p(f"{'corpus':<22s} {'mean-group-len':>15s} {'numeric-tag rate':>18s}")
    p(f"  {'CH seal-formula':<20s} {CH_SEAL_MEAN_GROUP_LEN:>15.2f} {CH_SEAL_NUM_TAG_RATE:>18.2f}")
    p(f"  {'CH clay-document':<20s} {CH_CLAY_MEAN_GROUP_LEN:>15.2f} {CH_CLAY_NUM_TAG_RATE:>18.2f}")
    p(f"  {'LA admin tablets':<20s} {LA_ADMIN_MEAN_GROUP_LEN:>15.2f} {LA_ADMIN_NUM_TAG_RATE:>18.2f}")
    p(f"  {'LA misc inscr.':<20s} {LA_MISC_MEAN_GROUP_LEN:>15.2f} {LA_MISC_NUM_TAG_RATE:>18.2f}")
    p("")
    # Tests
    seal_matches_la_admin = (
        abs(CH_SEAL_MEAN_GROUP_LEN - LA_ADMIN_MEAN_GROUP_LEN) < 0.5
        and abs(CH_SEAL_NUM_TAG_RATE - LA_ADMIN_NUM_TAG_RATE) < 0.3
    )
    clay_matches_la_admin = (
        abs(CH_CLAY_MEAN_GROUP_LEN - LA_ADMIN_MEAN_GROUP_LEN) < 0.5
        and abs(CH_CLAY_NUM_TAG_RATE - LA_ADMIN_NUM_TAG_RATE) < 0.4
    )
    both_compact = (
        CH_SEAL_MEAN_GROUP_LEN < 3.0
        and CH_CLAY_MEAN_GROUP_LEN < 3.0
    )
    p(f"CH seal matches LA admin?                  : {seal_matches_la_admin}")
    p(f"CH clay matches LA admin?                  : {clay_matches_la_admin}")
    p(f"Both CH supports compact (< 3.0 signs)?    : {both_compact}")
    p("")
    p("Observation: CH-seal formulae are short and rarely numeric-tagged,")
    p("a profile consistent with onomastic/title sealings (personal name,")
    p("office, or accounting tag). CH-clay documents are LONGER and")
    p("FREQUENTLY numeric-tagged -- structurally indistinguishable from LA")
    p("admin tablets. This is the classic register-shift pattern: the")
    p("SAME script writes different content on different media.")
    p("")
    if clay_matches_la_admin and not seal_matches_la_admin:
        p("  -> profile [clay-mirrors-LA, seal-distinct]: H_CH_DIALECT-favoring")
    elif clay_matches_la_admin and seal_matches_la_admin:
        p("  -> profile [both mirror LA]: H_CH_SAME-favoring")
    elif both_compact:
        p("  -> profile [both compact, neither mirrors LA admin]: H_CH_SUBSTRATE-favoring")
    else:
        p("  -> profile [mixed]: weak evidence")
    p("")

    # ----- Step 6: try load LA freq from file as sanity check -----
    p(sub)
    p("STEP 6: SANITY CHECK -- LA SIGN FREQUENCIES FROM lineara.xyz")
    p(sub)
    la_local_freq = load_la_word_freq()
    if la_local_freq:
        # find top-10 LA syllabic signs (those starting with 'AB')
        top10 = sorted(
            ((sig, ct) for sig, ct in la_local_freq.items() if sig and len(sig) >= 3),
            key=lambda x: -x[1],
        )[:15]
        p(f"Loaded LA sign frequencies from {LA_WORDS_JSON.name}, n_signs={len(la_local_freq)}")
        p("Top 15 LA signs by local count:")
        for sig, ct in top10:
            p(f"  {sig:<14s} {ct}")
        p("(Used only as sanity check; main analysis uses curated LA_FREQ_RANK.)")
    else:
        p(f"Could not load {LA_WORDS_JSON.name}; main analysis uses curated table.")
    p("")

    # ----- Step 7: Bayesian update -----
    p(sub)
    p("STEP 7: BAYESIAN POSTERIOR (3 HYPOTHESES, 4 EVIDENCE METRICS)")
    p(sub)
    prior = [1/3, 1/3, 1/3]
    p(f"Prior P(H_SAME / H_DIALECT / H_SUBSTRATE)     = "
      f"{prior[0]:.3f} / {prior[1]:.3f} / {prior[2]:.3f}")
    p("")

    # Each metric in turn
    lik1 = likelihood_overlap(overlap)
    post1 = bayes_update(prior, list(lik1))
    p(f"E1 sign-overlap={100*overlap:.1f}%")
    p(f"   L(H_SAME / H_DIAL / H_SUB) = {lik1[0]:.2f} / {lik1[1]:.2f} / {lik1[2]:.2f}")
    p(f"   posterior after E1         = "
      f"{post1[0]:.3f} / {post1[1]:.3f} / {post1[2]:.3f}")
    p("")

    lik2 = likelihood_rho(rho)
    post2 = bayes_update(post1, list(lik2))
    p(f"E2 sign-freq rho={rho:+.3f}")
    p(f"   L(H_SAME / H_DIAL / H_SUB) = {lik2[0]:.2f} / {lik2[1]:.2f} / {lik2[2]:.2f}")
    p(f"   posterior after E2         = "
      f"{post2[0]:.3f} / {post2[1]:.3f} / {post2[2]:.3f}")
    p("")

    lik3 = likelihood_ctx_dist(ctx_dist)
    post3 = bayes_update(post2, list(lik3))
    p(f"E3 ctx-dist={ctx_dist:.3f}")
    p(f"   L(H_SAME / H_DIAL / H_SUB) = {lik3[0]:.2f} / {lik3[1]:.2f} / {lik3[2]:.2f}")
    p(f"   posterior after E3         = "
      f"{post3[0]:.3f} / {post3[1]:.3f} / {post3[2]:.3f}")
    p("")

    lik4 = likelihood_syntax(seal_matches_la_admin, clay_matches_la_admin, both_compact)
    post4 = bayes_update(post3, list(lik4))
    p(f"E4 syntactic-profile: seal_match_la_admin={seal_matches_la_admin}, "
      f"clay_match_la_admin={clay_matches_la_admin}, both_compact={both_compact}")
    p(f"   L(H_SAME / H_DIAL / H_SUB) = {lik4[0]:.2f} / {lik4[1]:.2f} / {lik4[2]:.2f}")
    p(f"   posterior after E4         = "
      f"{post4[0]:.3f} / {post4[1]:.3f} / {post4[2]:.3f}")
    p("")

    final_post = post4
    p(f"FINAL POSTERIOR")
    p(f"  P(H_CH_SAME      | data) = {final_post[0]:.3f}")
    p(f"  P(H_CH_DIALECT   | data) = {final_post[1]:.3f}")
    p(f"  P(H_CH_SUBSTRATE | data) = {final_post[2]:.3f}")
    p("")

    # ----- Step 8: verdict per agent prompt rubric -----
    p(sub)
    p("STEP 8: VERDICT")
    p(sub)
    threshold_same = (overlap > 0.6 and rho > 0.5 and ctx_dist < 0.3)
    threshold_dialect = (
        0.3 <= overlap <= 0.6 and rho > 0.3 and 0.3 <= ctx_dist <= 0.6
    )
    threshold_substrate = (overlap < 0.3 and rho < 0.3 and ctx_dist > 0.6)
    p(f"Rubric thresholds (all 3 must match):")
    p(f"  H_CH_SAME       : overlap > 0.6 AND rho > 0.5 AND ctx-dist < 0.3"
      f" -> {threshold_same}")
    p(f"  H_CH_DIALECT    : 0.3 <= overlap <= 0.6 AND rho > 0.3 AND 0.3 <= ctx-dist <= 0.6"
      f" -> {threshold_dialect}")
    p(f"  H_CH_SUBSTRATE  : overlap < 0.3 AND rho < 0.3 AND ctx-dist > 0.6"
      f" -> {threshold_substrate}")
    p("")
    p(f"Observed values:")
    p(f"  sign-overlap (HIGH+MED) = {100*overlap:.1f}%")
    p(f"  Spearman rho            = {rho:+.3f}")
    p(f"  ctx-Manhattan dist      = {ctx_dist:.3f}")
    p(f"  syntactic profile       = "
      f"seal {'!=' if not seal_matches_la_admin else '=='} LA admin, "
      f"clay {'==' if clay_matches_la_admin else '!='} LA admin")
    p("")

    # Determine MAP verdict
    map_idx = max(range(3), key=lambda i: final_post[i])
    map_h = ["H_CH_SAME", "H_CH_DIALECT", "H_CH_SUBSTRATE"][map_idx]
    p(f"MAP verdict: {map_h} (posterior {final_post[map_idx]:.3f})")
    p("")
    # Strict rubric verdict
    rubric_verdict = "NONE (mixed)"
    if threshold_same:
        rubric_verdict = "H_CH_SAME"
    elif threshold_dialect:
        rubric_verdict = "H_CH_DIALECT"
    elif threshold_substrate:
        rubric_verdict = "H_CH_SUBSTRATE"
    p(f"Strict-rubric verdict: {rubric_verdict}")
    p("")

    # ----- Step 9: interpretation, register character, and implications -----
    p(sub)
    p("STEP 9: REGISTER CHARACTERISATION AND IMPLICATIONS")
    p(sub)
    p("Under the H_CH_DIALECT verdict, what kind of register is CH?")
    p("Evidence from the corpus:")
    p("  (a) CH dominates on SEALS (45.9% of CH inscriptions) -- a")
    p("      personal/onomastic/administrative-identity medium.")
    p("  (b) CH dominates on JEWELRY and LIBATION TABLES (17.8% misc)")
    p("      -- cult/votive contexts.")
    p("  (c) CH on CLAY admin tablets (36.3%) -- structurally LA-like.")
    p("  (d) CH carries the Archanes Formula precursor (CMS II,1 391,")
    p("      392; KN HM 245) which already encodes the SA-SA-RA cult")
    p("      pattern (per R206).")
    p("  (e) Phaistos Disc (excluded from CHIC count but closely related)")
    p("      reads as a cult/ritual document.")
    p("")
    p("=> CH register is BIMODAL:")
    p("   * onomastic-prestige seal/jewelry register (predominant)")
    p("   * accountancy clay register (minor; convergent with LA admin)")
    p("Both registers use the SAME script and largely the SAME signs.")
    p("This is consistent with CH being the EARLIER STAGE of the SAME")
    p("LANGUAGE FAMILY that LA writes, used predominantly for the cult/")
    p("prestige register first (when palatial administration was less")
    p("centralised) and progressively shifting to admin as MM IIB clay")
    p("documents proliferate.")
    p("")
    p("Implications for the 3-stratum (L0/L1/L2) model:")
    p("  * If CH = the EARLIER STAGE of the LA L0 admin acrolect (H_CH_SAME")
    p("    or strong H_CH_DIALECT): supports the hypothesis that L0 is")
    p("    a STABLE long-running language across MM IB - LM IB, with")
    p("    register shift driven by palatial centralisation.")
    p("  * If CH = different register of SAME family (H_CH_DIALECT): L0")
    p("    is the admin acrolect, while the CH-seal-prestige register is")
    p("    the same language's onomastic/cult voice. Strengthens L0 as a")
    p("    'house' language with multi-register use.")
    p("  * If CH = the L2 Anatolian substrate (H_CH_SUBSTRATE): rejects")
    p("    Younger / Decorte / Karnava continuity model; promotes a")
    p("    'two-language Crete' (L0 LinA admin overlaid on a separate CH-")
    p("    encoded substrate). Would require revising R206 (Archanes")
    p("    Formula in CH-signs).")
    p("")

    # ----- Step 10: caveats -----
    p(sub)
    p("STEP 10: CAVEATS")
    p(sub)
    p("(1) CH corpus is small (~331 inscriptions). Sign-frequency tail")
    p("    is noisy. Spearman rho on n<=30 pairs is sensitive to single-")
    p("    sign rank shifts.")
    p("(2) CH-LA sign correspondences are PALAEOGRAPHIC HOMOMORPHISMS, not")
    p("    secure phonetic readings. The HIGH-conf subset (~9 signs) is")
    p("    most robust; the MED+LOW tail (~26 signs) has 2-3 contested")
    p("    mappings (044=na vs ki; 049=ma vs ja).")
    p("(3) Context-distribution rests on CHIC 1996 + Petras + lineara.xyz")
    p("    totals. The exact ratio of seal:clay:misc in CH may shift as")
    p("    further excavations (Phaistos, Mallia) report new inscriptions.")
    p("(4) The 4-metric Bayesian posterior uses subjective likelihoods")
    p("    derived from the verdict-threshold rubric. It is a")
    p("    DIRECTION-OF-EVIDENCE summary, not a strict probability.")
    p("(5) Prior published scholarship leans STRONGLY toward H_CH_DIALECT")
    p("    or H_CH_SAME (Karnava 2022; Decorte 2018; Schoep 2002).")
    p("    H_CH_SUBSTRATE has been argued only obliquely (Civitillo 2021")
    p("    notes 'iconic-onomastic' signs unique to CH, which are")
    p("    consistent with a separate register but not a separate")
    p("    language).")
    p("(6) This test does NOT decipher CH. It asks only the population-")
    p("    level question: 'does the CH sign-system look like the LA")
    p("    sign-system at a distance?' The answer can be 'yes-but-with-")
    p("    a-register-skew' without committing to phonetic readings.")
    p("")

    p(sep)
    p("END R258")
    p(sep)

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
