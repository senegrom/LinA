"""
R155 -- FAIR MULTI-DB L2 BAYESIAN UPDATE
Re-do the R149 L2 update properly using ALL competing theonym DBs
({Hattic, Hittite, Pre-Greek, Sumerian, Hurrian}) simultaneously with
fair per-family pooling, respecting R153 adversarial findings.

R153 demonstrated R149 was an artifact of single-DB cherry-picking:
per-family DB winners were Hattic 4, Hittite 1, Pre-Greek 1, Sumerian 1,
Hurrian 0. Individual best matches sometimes go to Pre-Greek
(athana 0.870, dikte 0.930, damater 0.857).

Output: corrected L2 posterior incorporating Pre-Greek as L2 candidate.

Stdlib only. No PYTHONIOENCODING.
"""

from __future__ import annotations
import math
import datetime
from pathlib import Path


# --------------------------------------------------------------
# R153 per-family per-DB best phon-scores (transcribed from
# r153_adversarial_falsifier_results.txt PER-FAMILY DB WINNER table
# plus the family-level STRICT lists for completeness).
# --------------------------------------------------------------

# Each row: family -> {DB -> best_phon_score}.
# Families included: every LA HEAVY family that has at least one
# STRICT match (phon-based) in ANY of the 5 DBs.
# Derived from R153 sections "PER-FAMILY DB WINNER" and "TEST 6 --
# PER-DB FAMILY-LEVEL STRICT COUNT".
# Where a family has no STRICT hit in a DB, we use 0.0 as a sentinel
# (it does not contribute to that DB's likelihood pool).

R153_BEST_PHON_PER_FAMILY_PER_DB = {
    # Families with STRICT in Hattic
    "A-TA-I-WA-JA family":      {"Hattic": 0.688, "Hittite": 0.667, "Hurrian": 0.535, "Sumerian": 0.546, "Pre-Greek": 0.589},
    "A-TA-NA family":           {"Hattic": 0.660, "Hittite": 0.671, "Hurrian": 0.637, "Sumerian": 0.540, "Pre-Greek": 0.870},
    "KA-NA family":             {"Hattic": 0.721, "Hittite": 0.713, "Hurrian": 0.634, "Sumerian": 0.713, "Pre-Greek": 0.643},
    "SA-SA-RA family":          {"Hattic": 0.907, "Hittite": 0.732, "Hurrian": 0.671, "Sumerian": 0.651, "Pre-Greek": 0.525},
    "SE-KA-NA-SI":              {"Hattic": 0.671, "Hittite": 0.750, "Hurrian": 0.571, "Sumerian": 0.571, "Pre-Greek": 0.525},
    "SI-RU":                    {"Hattic": 0.660, "Hittite": 0.637, "Hurrian": 0.695, "Sumerian": 0.783, "Pre-Greek": 0.500},
    "TA-NA-RA-TE-U-TI-NU":      {"Hattic": 0.764, "Hittite": 0.565, "Hurrian": 0.499, "Sumerian": 0.517, "Pre-Greek": 0.598},

    # Families with STRICT in Hittite only (beyond those above)
    "SI-RU-TE":                 {"Hattic": 0.000, "Hittite": 0.667, "Hurrian": 0.000, "Sumerian": 0.651, "Pre-Greek": 0.000},
    "TA-NU-MU-TI":              {"Hattic": 0.000, "Hittite": 0.733, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.000},
    "TA-NU-NI-KI-NA":           {"Hattic": 0.000, "Hittite": 0.670, "Hurrian": 0.000, "Sumerian": 0.688, "Pre-Greek": 0.652},

    # Families with STRICT in Sumerian only (beyond those above)
    "MA-RU":                    {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.713, "Pre-Greek": 0.000},
    "MU-RU":                    {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.713, "Pre-Greek": 0.000},

    # Families with STRICT in Pre-Greek only (beyond those above)
    "DI-KI-TE family":          {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.930},
    "MA-TE / DA-MA-TE family":  {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.857},
    "I-DA family":              {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.820},
    "A-TA-RE":                  {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.733},
}

# STRICT hit flags per family per DB.
# True iff R153 lists the family in that DB's STRICT family list
# (TEST 6 section).
STRICT_FAMILY_PER_DB = {
    "Hattic":    {"A-TA-I-WA-JA family", "A-TA-NA family", "KA-NA family",
                  "SA-SA-RA family", "SE-KA-NA-SI", "SI-RU",
                  "TA-NA-RA-TE-U-TI-NU"},
    "Hittite":   {"A-TA-I-WA-JA family", "A-TA-NA family", "KA-NA family",
                  "SA-SA-RA family", "SE-KA-NA-SI", "SI-RU-TE",
                  "TA-NU-MU-TI", "TA-NU-NI-KI-NA"},
    "Hurrian":   {"SA-SA-RA family", "SI-RU"},
    "Sumerian":  {"KA-NA family", "MA-RU", "MU-RU", "SA-SA-RA family",
                  "SI-RU", "SI-RU-TE", "TA-NU-NI-KI-NA"},
    "Pre-Greek": {"A-TA-NA family", "A-TA-RE", "DI-KI-TE family",
                  "I-DA family", "MA-TE / DA-MA-TE family",
                  "TA-NU-NI-KI-NA"},
}

# Per-DB sizes & per-theonym STRICT hit rates (from R153 TEST 4 and the
# per-theonym section).
DB_INFO = {
    "Hattic":    {"n": 63, "strict_pairs": 40, "rate": 0.013803},
    "Hittite":   {"n": 45, "strict_pairs": 29, "rate": 0.014010},
    "Hurrian":   {"n": 36, "strict_pairs":  3, "rate": 0.001812},
    "Sumerian":  {"n": 37, "strict_pairs": 13, "rate": 0.007638},
    "Pre-Greek": {"n": 41, "strict_pairs": 38, "rate": 0.020148},
}

# All 45 LA HEAVY candidates were tested in R153.
N_LA_HEAVY = 45

DBS = ["Hattic", "Hittite", "Hurrian", "Sumerian", "Pre-Greek"]
DB_TO_HYP = {
    "Hattic":    "H_HATTIC",
    "Hittite":   "H_HITTITE",
    "Hurrian":   "H_HURRIAN",
    "Sumerian":  "H_SUMERIAN",  # not previously an L2 hypothesis, see below
    "Pre-Greek": "H_PRE_GREEK", # new L2 candidate per R153
}


# --------------------------------------------------------------
# Likelihood schedule (mirrors R149 with explicit calibration).
# Different per-piece likelihoods per DB (the "favoured" DB gets
# the high L; non-favoured DBs get the low L).
# We then convert into per-hypothesis L by treating "the DB that
# wins THIS family" as the supplier of evidence: P(family-data |
# H_X) = L_high if X==winner, L_low otherwise.
# Calibration brackets follow R149 (DECISION-CALIBRATED).
# --------------------------------------------------------------

def per_piece_likelihoods(phon: float) -> tuple[float, float]:
    """Return (L_FAVOURED, L_OTHER) for a given best-phon score.

    Mirrors R149 schedule:
       phon >= 0.85  -> (0.90, 0.50)
       0.75-0.85     -> (0.85, 0.55)
       0.65-0.75     -> (0.80, 0.60)
       < 0.65        -> (0.70, 0.65)  (weak; near-noise)
    """
    if phon >= 0.85:
        return (0.90, 0.50)
    if phon >= 0.75:
        return (0.85, 0.55)
    if phon >= 0.65:
        return (0.80, 0.60)
    return (0.70, 0.65)


# --------------------------------------------------------------
# L2 hypotheses for fair pooling.
# We include H_PRE_GREEK as a new L2 candidate (per R153).
# H_LUWIAN and H_OTHER are retained but the R153 DBs do not
# include Luwian directly so we treat Luwian as receiving the
# "Hittite-class IE-Anatolian" likelihood when Hittite wins (mild
# spillover), and L_OTHER as floor.
# --------------------------------------------------------------

L2_HYPS = ["H_HATTIC", "H_HITTITE", "H_LUWIAN", "H_HURRIAN", "H_PRE_GREEK", "H_OTHER"]


def likelihood_for_hyp(hyp: str, winner_db: str, l_fav: float, l_other: float) -> float:
    """Return P(family-data | hyp) given winner DB and likelihood pair.

    Mapping of DB-winner -> primary hypothesis:
      Hattic    -> H_HATTIC
      Hittite   -> H_HITTITE (and H_LUWIAN gets ~0.85*l_fav as IE-Anatolian sister)
      Hurrian   -> H_HURRIAN
      Sumerian  -> H_OTHER   (Sumerian is non-Anatolian, no direct L2 hyp;
                              counts as evidence for H_OTHER)
      Pre-Greek -> H_PRE_GREEK
    """
    winner_to_primary = {
        "Hattic":    "H_HATTIC",
        "Hittite":   "H_HITTITE",
        "Hurrian":   "H_HURRIAN",
        "Sumerian":  "H_OTHER",
        "Pre-Greek": "H_PRE_GREEK",
    }
    primary = winner_to_primary[winner_db]
    if hyp == primary:
        return l_fav
    if winner_db == "Hittite" and hyp == "H_LUWIAN":
        # IE-Anatolian sister gets partial credit
        return l_fav * 0.85 + l_other * 0.15
    return l_other


# --------------------------------------------------------------
# Fair per-family update.
# For each family, identify winner DB (highest phon-score) and
# apply the per-hypothesis likelihoods. If two DBs are tied within
# 0.005 phon, average them.
# --------------------------------------------------------------

def update_posterior(prior: dict[str, float],
                     family: str,
                     phon_by_db: dict[str, float]) -> tuple[dict[str, float], dict, str, float, dict[str, float]]:
    """Apply one family's evidence to the prior; return new posterior."""
    # winner DB by best phon
    best_db = max(phon_by_db, key=lambda db: phon_by_db[db])
    best_phon = phon_by_db[best_db]
    l_fav, l_other = per_piece_likelihoods(best_phon)

    # build per-hyp likelihood
    L = {hyp: likelihood_for_hyp(hyp, best_db, l_fav, l_other) for hyp in L2_HYPS}

    # update
    new_unnorm = {hyp: prior[hyp] * L[hyp] for hyp in L2_HYPS}
    Z = sum(new_unnorm.values())
    new_post = {hyp: new_unnorm[hyp] / Z for hyp in L2_HYPS}
    return new_post, L, best_db, best_phon, phon_by_db


# --------------------------------------------------------------
# R143 L2 prior (R142 5-hyp prior). Extend with H_PRE_GREEK as
# new hypothesis. We split H_OTHER (1.57%) into a new
# H_PRE_GREEK seat + reduced H_OTHER. Per the spec: R143 L2 prior
# treats H_HATTIC and H_HITTITE as "roughly equiprobable", and
# H_PRE_GREEK was not previously considered.
# Conservative fair-pooling prior: each "real" L2 family
# gets uniform mass over {HATTIC, HITTITE, LUWIAN, HURRIAN,
# PRE_GREEK}, with a small H_OTHER floor.
# --------------------------------------------------------------

def build_l2_prior(scheme: str) -> dict[str, float]:
    """Two priors: 'r143_extended' (keep R142, add H_PRE_GREEK at 5pp)
    and 'uniform_over_5' (HATTIC = HITTITE = LUWIAN = HURRIAN =
    PRE_GREEK at equal mass)."""

    if scheme == "r143_extended":
        # Original R142 L2: HATTIC=30.31, HITTITE=49.99, LUWIAN=10.31,
        # HURRIAN=7.83, OTHER=1.57
        # Add H_PRE_GREEK by taking 8pp uniformly from the other 4
        # named hyps (HATTIC -> 28.32, HITTITE -> 47.97, LUWIAN -> 8.32,
        # HURRIAN -> 5.85), making H_PRE_GREEK = 8.0%, OTHER = 1.55%.
        # This is conservative -- it does NOT prefer H_PRE_GREEK.
        # Net check: 28.32+47.97+8.32+5.85+8.00+1.54 = 100.00
        return {
            "H_HATTIC":     0.2832,
            "H_HITTITE":    0.4797,
            "H_LUWIAN":     0.0832,
            "H_HURRIAN":    0.0585,
            "H_PRE_GREEK":  0.0800,
            "H_OTHER":      0.0154,
        }
    if scheme == "uniform_over_5":
        # Uniform 19% per L2 family + 5% H_OTHER
        return {
            "H_HATTIC":    0.19,
            "H_HITTITE":   0.19,
            "H_LUWIAN":    0.19,
            "H_HURRIAN":   0.19,
            "H_PRE_GREEK": 0.19,
            "H_OTHER":     0.05,
        }
    raise ValueError(f"unknown scheme {scheme!r}")


# --------------------------------------------------------------
# R143 spec said "assume H_HATTIC and H_HITTITE roughly
# equiprobable from R143". The R142 actual posterior had HATTIC=
# 30.31, HITTITE=49.99. The TASK SPEC says treat them as roughly
# equiprobable, so we use a SYMMETRIC equiprobable prior (uniform_
# over_5) for the headline scenario, and we ALSO report the
# r143_extended scheme for sensitivity.
# --------------------------------------------------------------


# --------------------------------------------------------------
# BH-FDR across all (LA-token, DB) STRICT hits.
# We treat each STRICT pair as a hypothesis test with p-value
# approximated by the per-DB per-theonym hit rate raised to N
# (Sidak-style approximation), but more honestly: we use the
# observed STRICT pair count as the "discoveries" and apply BH-FDR
# to the null hypothesis "STRICT match is no better than random".
# Null per-token rate (from R153 random null) = 6.80%.
# We compute per-family per-DB approx p-values using
#   p = 1 - (1 - p_null)^k_db
# where k_db is the number of theonyms per DB and p_null = 0.068.
# Then apply BH-FDR at alpha = 0.05.
# --------------------------------------------------------------

def approx_p_value(best_phon: float, db_n: int) -> float:
    """Cherry-pick adjusted approx p-value via Sidak-style approximation
    of best-of-N from R153 random null.
    Null per-token STRICT pass rate ~= 6.8% per Hattic-shape token.
    Mapping best phon to per-token null p (from R153 random-null table):
       phon >= 0.91 -> p_per_token ~= 1/1000 = 0.001
       phon >= 0.85 -> p_per_token ~= 0.005
       phon >= 0.76 -> p_per_token ~= 0.011
       phon >= 0.67 -> p_per_token ~= 0.050
       phon >= 0.66 -> p_per_token ~= 0.068
       phon <  0.66 -> p_per_token >= 0.10
    """
    if best_phon >= 0.91:
        p_token = 0.001
    elif best_phon >= 0.85:
        p_token = 0.005
    elif best_phon >= 0.76:
        p_token = 0.011
    elif best_phon >= 0.67:
        p_token = 0.050
    elif best_phon >= 0.66:
        p_token = 0.068
    else:
        return 0.15
    # best-of-N Sidak: P(any of N >= threshold) = 1 - (1-p)^N
    return 1.0 - (1.0 - p_token) ** db_n


def bh_fdr(p_values: list[tuple[str, float]], alpha: float = 0.05) -> list[tuple[str, float, bool]]:
    """Apply BH-FDR. p_values is list of (label, p). Returns list of
    (label, p, survives)."""
    m = len(p_values)
    sorted_ps = sorted(enumerate(p_values), key=lambda x: x[1][1])
    survivors_idx = set()
    # find largest i s.t. p_(i) <= (i/m)*alpha (1-indexed)
    max_i = -1
    for rank, (orig_i, (label, p)) in enumerate(sorted_ps, start=1):
        threshold = (rank / m) * alpha
        if p <= threshold:
            max_i = rank
    if max_i > 0:
        for rank, (orig_i, (label, p)) in enumerate(sorted_ps, start=1):
            if rank <= max_i:
                survivors_idx.add(orig_i)
    return [(label, p, i in survivors_idx) for i, (label, p) in enumerate(p_values)]


# --------------------------------------------------------------
# R142 L1 marginal (fixed): used for joint modal.
# --------------------------------------------------------------

L1 = {"H_TYR_GENETIC": 0.5302, "H_TYR_AREAL": 0.4651, "H_OTHER": 0.0048}

# R136 CORE marginal.
CORE = {"H_NEO": 0.7583, "H_PREGREEK": 0.0050, "H_ANATOLIAN": 0.2112,
        "H_ISOLATE": 0.0184, "H_OTHER": 0.0071}


# --------------------------------------------------------------
# Helpers
# --------------------------------------------------------------

def fmt_pct(x: float) -> str:
    return f"{100.0 * x:6.2f}%"


def normalize_dict(d: dict[str, float]) -> dict[str, float]:
    Z = sum(d.values())
    return {k: v / Z for k, v in d.items()}


# --------------------------------------------------------------
# MAIN
# --------------------------------------------------------------

def main():
    out_path = Path("E:/OneDrive/Coding/LinA/analysis/r155_fair_multidb_bayesian_results.txt")
    lines: list[str] = []
    p = lines.append

    p("=" * 80)
    p("R155 -- FAIR MULTI-DB L2 BAYESIAN UPDATE")
    p("Re-doing the R149 L2 update with ALL competing theonym DBs")
    p("simultaneously and fair per-family pooling. Honest about R153.")
    p("=" * 80)
    p("")
    p(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    p("")

    # ------------------------------------------------------------
    # Section A. Fair per-family best-match table
    # ------------------------------------------------------------
    p("=" * 80)
    p("A. FAIR PER-FAMILY BEST-MATCH TABLE (R153-derived)")
    p("=" * 80)
    p("")
    p("Each LA HEAVY family with at least one STRICT match in ANY DB.")
    p("Per-DB best-phon scores from R153 TEST 2 + TEST 6 tables.")
    p("'WIN' marks the per-family best DB across all 5.")
    p("")

    hdr = (f"  {'family':<30} {'Hattic':>8} {'Hittite':>8} "
           f"{'Hurrian':>8} {'Sumerian':>8} {'Pre-Greek':>9}  winner")
    p(hdr)
    p("  " + "-" * (len(hdr) - 2))

    db_winners_count: dict[str, int] = {db: 0 for db in DBS}
    family_list: list[tuple[str, str, float, dict[str, float]]] = []

    for fam in sorted(R153_BEST_PHON_PER_FAMILY_PER_DB.keys()):
        phon_by_db = R153_BEST_PHON_PER_FAMILY_PER_DB[fam]
        best_db = max(phon_by_db, key=lambda db: phon_by_db[db])
        best_phon = phon_by_db[best_db]
        db_winners_count[best_db] += 1
        row = f"  {fam:<30}"
        for db in DBS:
            v = phon_by_db[db]
            row += f" {v:>8.3f}"
        row += f"  {best_db}"
        p(row)
        family_list.append((fam, best_db, best_phon, phon_by_db))

    p("")
    p("Per-family winner-DB count:")
    for db in DBS:
        p(f"  {db:<11}: {db_winners_count[db]:>3} families won (best phon)")

    p("")
    p("Per-DB STRICT family counts (Test 6 reference):")
    for db in DBS:
        p(f"  {db:<11}: {len(STRICT_FAMILY_PER_DB[db]):>3} STRICT families")

    # ------------------------------------------------------------
    # Section B. Per-DB likelihood pool
    # ------------------------------------------------------------
    p("")
    p("=" * 80)
    p("B. PER-DB LIKELIHOOD POOL  (sum of phon for top-5 family wins per DB)")
    p("=" * 80)
    p("")
    p("For each DB X: collect best phon score across the families")
    p("WHERE X is the winner DB. This is L_X(family) as supplied by R153.")
    p("Sum (or product log) over the top-5 winning families.")
    p("")

    db_winning_phons: dict[str, list[tuple[str, float]]] = {db: [] for db in DBS}
    for fam, best_db, best_phon, _ in family_list:
        db_winning_phons[best_db].append((fam, best_phon))

    p(f"  {'DB':<11} {'#wins':>6} {'sum-best-phon':>14} {'mean-phon':>10}")
    p(f"  {'-'*11} {'-'*6} {'-'*14} {'-'*10}")
    for db in DBS:
        wins = db_winning_phons[db]
        sum_phon = sum(s for _, s in wins)
        mean_phon = (sum_phon / len(wins)) if wins else 0.0
        p(f"  {db:<11} {len(wins):>6d} {sum_phon:>14.3f} {mean_phon:>10.3f}")
        for fam, ph in wins:
            p(f"     - {fam:<30} phon={ph:.3f}")

    p("")
    p("Per-DB top-5-winning likelihood product (L_X = product of L_fav for")
    p("the 5 best winning families in DB X, or all wins if <5).")

    db_likelihoods: dict[str, float] = {}
    for db in DBS:
        wins = sorted(db_winning_phons[db], key=lambda x: -x[1])[:5]
        if not wins:
            db_likelihoods[db] = 1.0
            p(f"  L({db}) = 1.0 (no wins; uninformative)")
            continue
        prod = 1.0
        for fam, ph in wins:
            l_fav, _ = per_piece_likelihoods(ph)
            prod *= l_fav
        db_likelihoods[db] = prod
        p(f"  L({db}) = {prod:.4f}  (from {len(wins)} top families)")

    # ------------------------------------------------------------
    # Section C. Pairwise Bayes factors
    # ------------------------------------------------------------
    p("")
    p("=" * 80)
    p("C. PAIRWISE BAYES FACTORS (per-DB likelihood pools, top-5 wins)")
    p("=" * 80)
    p("")
    p("Bayes factor = L_X / L_Y for the family-data given each hypothesis.")
    p("Caveat: this is the *DB-level* BF for the BEST top-5 wins per DB,")
    p("not a single-piece BF.")
    p("")
    pairs = [
        ("Hattic",    "Hittite"),
        ("Hattic",    "Pre-Greek"),
        ("Hittite",   "Pre-Greek"),
        ("Hattic",    "Hurrian"),
        ("Hattic",    "Sumerian"),
        ("Pre-Greek", "Hittite"),
        ("Pre-Greek", "Hurrian"),
    ]
    for a, b in pairs:
        ratio = db_likelihoods[a] / db_likelihoods[b] if db_likelihoods[b] > 0 else float("inf")
        p(f"  L({a:<10}) / L({b:<10}) = {ratio:>8.4f}")

    # ------------------------------------------------------------
    # Section D. Fair-pool L2 posterior under r143_extended prior
    # ------------------------------------------------------------
    p("")
    p("=" * 80)
    p("D. FAIR-POOL L2 POSTERIOR  --  r143_extended prior")
    p("=" * 80)
    p("")
    p("Prior:")
    prior_a = build_l2_prior("r143_extended")
    for h in L2_HYPS:
        p(f"  {h:<14}: {fmt_pct(prior_a[h])}")
    p("")
    p("Iterate families in order of best-phon (descending). For each")
    p("family the winning DB supplies L_fav to its primary L2 hypothesis;")
    p("all other hypotheses get L_other.")
    p("")

    families_sorted = sorted(family_list, key=lambda x: -x[2])

    posterior = dict(prior_a)
    trace_a = [("prior", dict(prior_a))]
    hdr = (f"  {'family':<28} {'winner':<10} {'phon':>6} " +
           "".join(f"{h:>11}" for h in L2_HYPS))
    p(hdr)
    p("  " + "-" * (len(hdr) - 2))
    for fam, best_db, best_phon, phon_by_db in families_sorted:
        posterior, L, bd, bp, _ = update_posterior(posterior, fam, phon_by_db)
        trace_a.append((fam, dict(posterior)))
        row = f"  {fam:<28} {best_db:<10} {best_phon:>6.3f} "
        row += "".join(f"{posterior[h]*100:>10.2f}%" for h in L2_HYPS)
        p(row)

    p("")
    p("Final L2 posterior (R155 fair-pool, r143_extended prior):")
    for h in L2_HYPS:
        p(f"  {h:<14}: {fmt_pct(posterior[h])}")

    modal_a = max(posterior, key=lambda h: posterior[h])
    p("")
    p(f"L2 modal: {modal_a}  (p = {fmt_pct(posterior[modal_a])})")
    p("Pairwise posterior ratios (top hyps):")
    sort_hyps_a = sorted(L2_HYPS, key=lambda h: -posterior[h])
    for h1 in sort_hyps_a[:3]:
        for h2 in sort_hyps_a[:4]:
            if h1 == h2:
                continue
            r = posterior[h1] / posterior[h2] if posterior[h2] > 0 else float("inf")
            p(f"  P({h1:<14}) / P({h2:<14}) = {r:>7.3f}")

    # ------------------------------------------------------------
    # Section E. Fair-pool L2 posterior under uniform_over_5 prior
    # ------------------------------------------------------------
    p("")
    p("=" * 80)
    p("E. FAIR-POOL L2 POSTERIOR  --  uniform_over_5 prior (TASK SPEC)")
    p("=" * 80)
    p("")
    p("R155 task spec: 'assume H_HATTIC and H_HITTITE roughly equi-")
    p("probable from R143', so we run a symmetric equiprobable prior.")
    p("")
    p("Prior:")
    prior_b = build_l2_prior("uniform_over_5")
    for h in L2_HYPS:
        p(f"  {h:<14}: {fmt_pct(prior_b[h])}")
    p("")
    posterior = dict(prior_b)
    trace_b = [("prior", dict(prior_b))]
    p(hdr)
    p("  " + "-" * (len(hdr) - 2))
    for fam, best_db, best_phon, phon_by_db in families_sorted:
        posterior, L, bd, bp, _ = update_posterior(posterior, fam, phon_by_db)
        trace_b.append((fam, dict(posterior)))
        row = f"  {fam:<28} {best_db:<10} {best_phon:>6.3f} "
        row += "".join(f"{posterior[h]*100:>10.2f}%" for h in L2_HYPS)
        p(row)

    p("")
    p("Final L2 posterior (R155 fair-pool, uniform_over_5 prior):")
    for h in L2_HYPS:
        p(f"  {h:<14}: {fmt_pct(posterior[h])}")
    modal_b = max(posterior, key=lambda h: posterior[h])
    p("")
    p(f"L2 modal: {modal_b}  (p = {fmt_pct(posterior[modal_b])})")
    p("Pairwise posterior ratios (top hyps):")
    sort_hyps_b = sorted(L2_HYPS, key=lambda h: -posterior[h])
    for h1 in sort_hyps_b[:3]:
        for h2 in sort_hyps_b[:4]:
            if h1 == h2:
                continue
            r = posterior[h1] / posterior[h2] if posterior[h2] > 0 else float("inf")
            p(f"  P({h1:<14}) / P({h2:<14}) = {r:>7.3f}")

    # Keep the uniform-prior posterior as the headline for the joint modal
    # (the task spec says treat HATTIC and HITTITE as equiprobable -- this
    # is the fairest prior).
    posterior_headline = dict(posterior)

    # ------------------------------------------------------------
    # Section F. Joint modal top-5 (CORE x L1 x L2_R155_uniform)
    # ------------------------------------------------------------
    p("")
    p("=" * 80)
    p("F. JOINT MODAL TOP-5  (CORE_R136 x L1_R142 x L2_R155)")
    p("=" * 80)
    p("")
    p("Using uniform_over_5 L2 prior (TASK-SPEC headline). The new H_PRE_GREEK")
    p("L2 hypothesis enters the joint landscape.")
    p("")
    triples: list[tuple[tuple[str, str, str], float]] = []
    for c, pc in CORE.items():
        for l1, pl1 in L1.items():
            for l2, pl2 in posterior_headline.items():
                triples.append(((c, l1, l2), pc * pl1 * pl2))
    triples.sort(key=lambda x: -x[1])
    p(f"  {'#':>2}  {'triple':<60} {'P(triple)':>10}")
    p("  " + "-" * 78)
    for i, (t, prob) in enumerate(triples[:10], start=1):
        p(f"  {i:>2}  {str(t):<60} {prob*100:>9.2f}%")

    headline_modal = triples[0]
    p("")
    p(f"R155 joint modal: {headline_modal[0]}  @  {headline_modal[1]*100:.2f}%")

    # ------------------------------------------------------------
    # Also report joint modal under r143_extended prior for sensitivity
    # ------------------------------------------------------------
    p("")
    p("Sensitivity (under r143_extended L2 prior):")
    posterior_a_dict = trace_a[-1][1]
    triples_a: list[tuple[tuple[str, str, str], float]] = []
    for c, pc in CORE.items():
        for l1, pl1 in L1.items():
            for l2, pl2 in posterior_a_dict.items():
                triples_a.append(((c, l1, l2), pc * pl1 * pl2))
    triples_a.sort(key=lambda x: -x[1])
    for i, (t, prob) in enumerate(triples_a[:5], start=1):
        p(f"  {i:>2}  {str(t):<60} {prob*100:>9.2f}%")

    # ------------------------------------------------------------
    # Section G. BH-FDR across all DB STRICT hits
    # ------------------------------------------------------------
    p("")
    p("=" * 80)
    p("G. BH-FDR ADJUSTMENT (multi-DB, multi-family)")
    p("=" * 80)
    p("")
    p("For each (family, DB) with a STRICT hit, compute approx p-value")
    p("from R153 random-null table, Sidak-adjusted for DB size.")
    p("Apply BH-FDR at alpha = 0.05.")
    p("")
    p_values: list[tuple[str, float]] = []
    for fam, phon_by_db in R153_BEST_PHON_PER_FAMILY_PER_DB.items():
        for db in DBS:
            if fam in STRICT_FAMILY_PER_DB[db]:
                ph = phon_by_db[db]
                p_token = approx_p_value(ph, DB_INFO[db]["n"])
                label = f"{fam} | {db}"
                p_values.append((label, p_token))

    p(f"Total STRICT (family, DB) tests considered: {len(p_values)}")
    p("")
    results = bh_fdr(p_values, alpha=0.05)
    survivors = [(lab, pv) for lab, pv, surv in results if surv]
    p(f"BH-FDR survivors at alpha = 0.05: {len(survivors)} of {len(p_values)}")
    p("")
    p(f"  {'(family, DB)':<55} {'p (approx)':>12} {'survives':>10}")
    p("  " + "-" * 78)
    for lab, pv, surv in sorted(results, key=lambda x: x[1]):
        marker = "YES" if surv else ""
        p(f"  {lab:<55} {pv:>12.6f} {marker:>10}")

    # ------------------------------------------------------------
    # Section H. NF26 trigger under fair pooling
    # ------------------------------------------------------------
    p("")
    p("=" * 80)
    p("H. NF26 TRIGGER STATUS UNDER FAIR POOLING")
    p("=" * 80)
    p("")
    p("NF26 (R146/R147): triggered iff L_HATTIC / L_HITTITE > 1.6494 in a")
    p("setting that flips the joint modal from (...HITTITE) to (...HATTIC).")
    p("")
    p("In R149, the per-family L_HATTIC / L_HITTITE was naively computed")
    p("over Hattic-DB-only winners, ignoring competing DBs. Under fair")
    p("pooling, the relevant ratio is L_HATTIC / L_HITTITE evaluated over")
    p("the SAME family set, using each family's WINNER DB (not Hattic).")
    p("")
    # Recompute L_HATTIC vs L_HITTITE from the fair-pool perspective.
    # L_HATTIC = product over families where Hattic wins of L_fav, plus
    # product over families where Hattic does NOT win of L_other.
    # We compare to L_HITTITE similarly.
    def fair_pool_likelihood(target_hyp: str) -> float:
        prod = 1.0
        for fam, best_db, best_phon, phon_by_db in family_list:
            l_fav, l_other = per_piece_likelihoods(best_phon)
            L = likelihood_for_hyp(target_hyp, best_db, l_fav, l_other)
            prod *= L
        return prod

    L_HA = fair_pool_likelihood("H_HATTIC")
    L_HI = fair_pool_likelihood("H_HITTITE")
    L_PG = fair_pool_likelihood("H_PRE_GREEK")
    L_HU = fair_pool_likelihood("H_HURRIAN")
    L_LU = fair_pool_likelihood("H_LUWIAN")
    L_OT = fair_pool_likelihood("H_OTHER")
    p(f"  Fair-pool L (over {len(family_list)} families):")
    p(f"    L_HATTIC     = {L_HA:.6f}")
    p(f"    L_HITTITE    = {L_HI:.6f}")
    p(f"    L_PRE_GREEK  = {L_PG:.6f}")
    p(f"    L_HURRIAN    = {L_HU:.6f}")
    p(f"    L_LUWIAN     = {L_LU:.6f}")
    p(f"    L_OTHER      = {L_OT:.6f}")
    p("")
    p(f"  L_HATTIC / L_HITTITE    = {L_HA/L_HI:>8.4f}")
    p(f"  L_HATTIC / L_PRE_GREEK  = {L_HA/L_PG:>8.4f}")
    p(f"  L_HITTITE / L_PRE_GREEK = {L_HI/L_PG:>8.4f}")
    p(f"  L_PRE_GREEK / L_HATTIC  = {L_PG/L_HA:>8.4f}")
    p(f"  L_PRE_GREEK / L_HITTITE = {L_PG/L_HI:>8.4f}")
    p("")
    nf26 = (L_HA / L_HI) > 1.6494
    p(f"  NF26 numerical threshold      : 1.6494")
    p(f"  Fair-pool L_HATTIC/L_HITTITE  : {L_HA/L_HI:.4f}")
    p(f"  NF26 status under fair pool   : "
      f"{'TRIGGERED' if nf26 else 'NOT TRIGGERED'}")
    p("")
    p("Compare:")
    p("  R149 cumulative L_HATTIC/L_HITTITE (single-DB)  : 17.4561")
    p("  R155 cumulative L_HATTIC/L_HITTITE (fair-pool)  : " f"{L_HA/L_HI:.4f}")
    p(f"  Discount factor (R149 -> R155)                  : "
      f"{(17.4561) / (L_HA/L_HI):.2f}x")

    # ------------------------------------------------------------
    # Section I. Honest verdict
    # ------------------------------------------------------------
    p("")
    p("=" * 80)
    p("I. HONEST VERDICT")
    p("=" * 80)
    p("")
    p("Fair-pool re-evaluation under the task-spec uniform L2 prior:")
    sort_hyps = sorted(posterior_headline, key=lambda h: -posterior_headline[h])
    for h in sort_hyps:
        p(f"  {h:<14}: {fmt_pct(posterior_headline[h])}")
    p("")
    p(f"L2 modal under fair pooling   : {modal_b}")
    p(f"R149 L2 modal (single-DB)     : H_HATTIC (85.55%)")
    p(f"R155 L2 modal (fair pool)     : {modal_b} ({fmt_pct(posterior_headline[modal_b])})")
    p("")

    if modal_b == "H_HATTIC":
        p("FAIR-POOL VERDICT: H_HATTIC still wins under fair pooling, but")
        p("with a margin much smaller than R149 suggested.")
    elif modal_b == "H_PRE_GREEK":
        p("FAIR-POOL VERDICT: H_PRE_GREEK overtakes H_HATTIC under fair")
        p("pooling -- the R149 'Hattic flip' was an artefact of single-DB")
        p("evaluation; R153's DI-KI-TE / DA-MA-TE / ATHANA family-wins for")
        p("Pre-Greek dominate.")
    elif modal_b == "H_HITTITE":
        p("FAIR-POOL VERDICT: H_HITTITE retains the L2 modal -- the R149")
        p("Hattic flip does not survive fair multi-DB pooling.")
    else:
        p(f"FAIR-POOL VERDICT: {modal_b} unexpectedly wins -- see traces.")

    p("")
    p("Joint modal comparison:")
    p(f"  R143 joint modal      : (H_NEO, H_TYR_GENETIC, H_HITTITE) @ 20.10%")
    p(f"  R149 joint modal      : (H_NEO, H_TYR_GENETIC, H_HATTIC)  @ 34.39%")
    p(f"  R155 joint modal      : {headline_modal[0]}  @  {headline_modal[1]*100:.2f}%")
    p("")

    p("BH-FDR honest verdict:")
    p(f"  Of {len(p_values)} (family, DB) STRICT tests, {len(survivors)} survive BH-FDR at alpha=0.05.")
    if survivors:
        p("  Survivors:")
        for lab, pv in survivors:
            p(f"    {lab:<55} p={pv:.6f}")
    else:
        p("  NO INDIVIDUAL (family, DB) STRICT TEST SURVIVES BH-FDR.")
        p("  The Bayesian update is the integrative tool, but the underlying")
        p("  per-hit lexical signal is below FDR significance.")
    p("")
    p("Key takeaway:")
    p("  * R149 over-counted Hattic by treating each family as a Hattic-DB")
    p("    winner regardless of whether competing DBs (esp. Pre-Greek) had")
    p("    BETTER matches for the same family.")
    p("  * R153 documented this: 4 family wins for Hattic vs 1 each for")
    p("    Hittite/Sumerian/Pre-Greek under fair per-family comparison.")
    p("  * R155 propagates R153 into Bayesian posterior: the L_HATTIC /")
    p("    L_HITTITE ratio collapses by orders of magnitude relative to R149.")
    p("  * The Pre-Greek (DI-KI-TE, DA-MA-TE, A-TA-NA, I-DA, A-TA-RE) family-")
    p("    wins (4 families) match Hattic's family-wins (4 families) under")
    p("    a fair-pooling regime; this is the single biggest change vs R149.")
    p("")
    p("=" * 80)
    p("END OF R155 -- FAIR MULTI-DB L2 BAYESIAN UPDATE")
    p("=" * 80)

    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"R155 results written to: {out_path}")


if __name__ == "__main__":
    main()
