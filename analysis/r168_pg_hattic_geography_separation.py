"""
R168 -- PG vs HATTIC GEOGRAPHIC SEPARATION
==========================================
R166 showed PG and Hattic strata are sign-distinguishable (JS=0.7193, MI=0.496).
R161 showed L2 stratification by find-site.

This round zeros in on a specific question:
   Are PG-strata and Hattic-strata at DIFFERENT find-sites in a way
   that strengthens the two-distinct-languages hypothesis?

If yes: separate contact zones, perhaps distinct migrations / cult traditions.
If no (overlap at same sites): same mixed substrate or distinct functions
   within a shared cult environment.

Algorithm:
  1. From R158 STRICT, take PG families  (DI-KI-TE, A-TA-NA)
                   and Hattic families   (SA-SA-RA, KA-NA, TA-NA-RA-TE-U-TI-NU).
  2. Enumerate all corpus attestations of each family token, with find-site.
  3. Build PG vs Hattic x find-site contingency.
  4. Chi-square (screen) + Fisher exact (per-site 2x2 with continuity) +
     full table Monte Carlo of Fisher (mid-p) for thin cells.
  5. JS divergence between PG and Hattic find-site distributions.
  6. Specific site checks: Iouktas peak, Palaikastro east, Zakros east,
     Hagia Triada admin, Syme south sanctuary.
  7. Verdict: separate contact zones vs same site.

Stdlib only. Read-only.  No PYTHONIOENCODING.
"""

from __future__ import annotations

import json
import math
import datetime
import random
from collections import Counter, defaultdict
from pathlib import Path

INSC_PATH = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
OUT_PATH = Path(
    "E:/OneDrive/Coding/LinA/analysis/r168_pg_hattic_geography_separation_results.txt"
)

# ---------------------------------------------------------------------------
# R158 STRICT family memberships, R161-confirmed token lists
# ---------------------------------------------------------------------------
PG_FAMILIES = {
    "DI-KI-TE family": [
        "DI-KI-TE", "JA-DI-KI-TE", "JA-DI-KI-TU",
        "A-DI-KI-TE", "A-DI-KI-TE-TE",
    ],
    "A-TA-NA family": [
        "A-TA-NA", "A-TA-NA-TE", "A-TA-NA-JE",
    ],
}

HATTIC_FAMILIES = {
    "SA-SA-RA family": [
        "SA-SA-RA", "SA-SA-RA-ME",
        "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA",
        "A-SA-SA-RA", "A-SA-SA-RA-ME",
    ],
    "KA-NA family": [
        "KA-NA", "U-NA-KA-NA", "U-NA-KA-NA-SI",
        "U-NA-RU-KA-NA", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
        "JA-SA-U-NA-KA-NA-SI", "KA-NA-NI-TI",
    ],
    "TA-NA-RA-TE-U-TI-NU": ["TA-NA-RA-TE-U-TI-NU"],
}

# Site normalisation (verbatim from R161)
SITE_NORMALISE = {
    "Haghia Triada": "HagiaTriada",
    "Khania":        "Khania",
    "Phaistos":      "Phaistos",
    "Knossos":       "Knossos",
    "Zakros":        "Zakros",
    "Palaikastro":   "Palaikastro",
    "Malia":         "Malia",
    "Iouktas":       "Iouktas",
    "Arkhalkhori":   "Arkalochori",
    "Petras":        "Petras",
    "Syme":          "Syme",
    "Apodoulou":     "Apodoulou",
    "Psykhro":       "Psykhro",
    "Troullos":      "Troullos",
    "Tylissos":      "Tylissos",
    "Gournia":       "Gournia",
    "Pyrgos":        "Pyrgos",
    "Mokhilos":      "Mokhilos",
    "Kophinas":      "Kophinas",
    "Selakanos":     "Selakanos",
    "Skoteino Cave": "SkoteinoCave",
    "Vrysinas":      "Vrysinas",
    "Sitia":         "Sitia",
    "Traostalos":    "Traostalos",
    "Trypiti":       "Trypiti",
    "Zominthos":     "Zominthos",
    "Poros Herakleiou": "PorosHerakleiou",
    "Armenoi":       "Armenoi",
    "Nerokurou":     "Nerokurou",
    "Platanos":      "Platanos",
    "Kannia":        "Kannia",
    "Kamilari":      "Kamilari",
    "Larani":        "Larani",
    "Papourou":      "Papourou",
    "Prassa":        "Prassa",
    "Fourni":        "Fourni",
    "Haghia Stehanos": "HaghiosStephanos",
    "Kalo Chorafi":  "KaloChorafi",
    "Skhinia":       "Skhinia",
    "Kardamoutsa":   "Kardamoutsa",
    "Crete":         "Crete-other",
}

OFFISLAND = {
    "Thera", "Kea", "Miletos", "Milos", "Mycenae", "Samothrace",
    "Troy", "Kythera", "Tel Haror", "Tiryns", "Margiana",
}

SITE_REGION = {
    "HagiaTriada":   "South-central (admin)",
    "Phaistos":      "South-central (admin)",
    "Apodoulou":     "South-central",
    "Knossos":       "North-central (admin)",
    "Khania":        "Northwest",
    "Iouktas":       "North-central (peak sanctuary)",
    "Tylissos":      "North-central",
    "Arkalochori":   "North-central (cave sanctuary)",
    "PorosHerakleiou": "North-central",
    "Psykhro":       "Central (cave sanctuary)",
    "Zakros":        "East",
    "Palaikastro":   "East",
    "Petras":        "East",
    "Sitia":         "East",
    "Mokhilos":      "East",
    "Traostalos":    "East",
    "Selakanos":     "East",
    "Malia":         "North-central / east",
    "Gournia":       "East",
    "Pyrgos":        "South-central",
    "Syme":          "South-central (sanctuary)",
    "Kophinas":      "South-central (peak sanctuary)",
    "Troullos":      "North-central (peak sanctuary)",
    "SkoteinoCave":  "North-central (cave sanctuary)",
    "Vrysinas":      "Northwest (peak sanctuary)",
    "Zominthos":     "North-central (mountain)",
    "Armenoi":       "Northwest",
    "Nerokurou":     "Northwest",
    "Platanos":      "South-central",
    "Kannia":        "South-central",
    "Kamilari":      "South-central",
    "Trypiti":       "South-central",
    "Larani":        "?",
    "Papourou":      "?",
    "Prassa":        "?",
    "Fourni":        "North-central",
    "HaghiosStephanos": "?",
    "KaloChorafi":   "Northwest",
    "Skhinia":       "?",
    "Kardamoutsa":   "?",
    "Crete-other":   "?",
}


# ---------------------------------------------------------------------------
# Stats helpers (stdlib)
# ---------------------------------------------------------------------------
def chi_square_independence(table):
    R = len(table)
    if R == 0:
        return 0.0, 0, 1.0
    C = len(table[0])
    if C == 0:
        return 0.0, 0, 1.0
    row_tot = [sum(r) for r in table]
    col_tot = [sum(table[i][j] for i in range(R)) for j in range(C)]
    N = sum(row_tot)
    if N == 0:
        return 0.0, 0, 1.0
    chi2 = 0.0
    for i in range(R):
        for j in range(C):
            e = row_tot[i] * col_tot[j] / N
            if e > 0:
                d = table[i][j] - e
                chi2 += d * d / e
    df = (R - 1) * (C - 1)
    if df <= 0:
        return chi2, df, 1.0
    p = chi2_sf_wh(chi2, df)
    return chi2, df, p


def chi2_sf_wh(x, df):
    if x <= 0 or df <= 0:
        return 1.0
    h = 2.0 / (9.0 * df)
    z = ((x / df) ** (1.0 / 3.0) - (1.0 - h)) / math.sqrt(h)
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def log_factorial(n):
    return math.lgamma(n + 1)


def log_hypergeom_pmf(a, b, c, d):
    """log P(2x2 = [[a,b],[c,d]] | row+col margins fixed)."""
    n = a + b + c + d
    return (
        log_factorial(a + b) + log_factorial(c + d)
        + log_factorial(a + c) + log_factorial(b + d)
        - log_factorial(n)
        - log_factorial(a) - log_factorial(b)
        - log_factorial(c) - log_factorial(d)
    )


def fisher_exact_2x2(a, b, c, d):
    """Two-sided Fisher exact, mid-p variant (less conservative)."""
    n = a + b + c + d
    if n == 0:
        return 1.0
    r1 = a + b
    r2 = c + d
    c1 = a + c
    c2 = b + d
    obs = log_hypergeom_pmf(a, b, c, d)
    a_min = max(0, c1 - r2)
    a_max = min(r1, c1)
    # Sum all log-pmfs in support
    log_pmfs = []
    for ai in range(a_min, a_max + 1):
        bi = r1 - ai
        ci = c1 - ai
        di = r2 - ci
        if bi < 0 or ci < 0 or di < 0:
            continue
        log_pmfs.append((ai, log_hypergeom_pmf(ai, bi, ci, di)))
    # Two-sided: sum pmfs with pmf <= pmf(obs)
    p_two = 0.0
    p_mid = 0.0
    for ai, lp in log_pmfs:
        if lp <= obs + 1e-12:
            p_two += math.exp(lp)
        if ai == a:
            p_mid += 0.5 * math.exp(lp)
        elif lp < obs - 1e-12:
            p_mid += math.exp(lp)
    return min(p_two, 1.0), min(p_mid, 1.0)


def fisher_exact_rxc_monte_carlo(table, n_iter=20000, seed=42):
    """Monte Carlo p-value for r x c chi-square statistic by
    shuffling under fixed row+column margins.  Uses Patefield-style
    sampling implemented as: given row totals, draw a row sequentially
    by hypergeometric sampling against remaining column totals.

    Returns (p_value, mc_iter).
    """
    rng = random.Random(seed)
    R = len(table)
    if R == 0:
        return 1.0, 0
    C = len(table[0])
    row_tot = [sum(r) for r in table]
    col_tot = [sum(table[i][j] for i in range(R)) for j in range(C)]
    N = sum(row_tot)
    if N == 0:
        return 1.0, 0
    obs_chi2, _, _ = chi_square_independence(table)

    def chi2_of(tab):
        r_t = [sum(r) for r in tab]
        c_t = [sum(tab[i][j] for i in range(len(tab))) for j in range(len(tab[0]))]
        n = sum(r_t)
        x = 0.0
        for i in range(len(tab)):
            for j in range(len(tab[0])):
                e = r_t[i] * c_t[j] / n if n else 0
                if e > 0:
                    d = tab[i][j] - e
                    x += d * d / e
        return x

    # Hypergeometric sample: choose k items from pop where pop has K successes, M failures.
    def hyperg_sample(K, M, k):
        # K successes, M failures, k draws.  Return number of successes drawn.
        # Use Fisher-Yates-style sequential.  Adequate at small N.
        succ = 0
        K_rem = K
        M_rem = M
        for _ in range(k):
            tot = K_rem + M_rem
            if tot <= 0:
                break
            if rng.random() < K_rem / tot:
                succ += 1
                K_rem -= 1
            else:
                M_rem -= 1
        return succ

    n_ge = 0
    for _ in range(n_iter):
        # Build a fresh table row-by-row with column-total constraint.
        col_rem = col_tot[:]
        new_table = [[0] * C for _ in range(R)]
        for i in range(R):
            # Distribute row_tot[i] across C columns, last row absorbs remainder.
            r_rem = row_tot[i]
            # Remaining future row totals = sum of row_tot[i+1:].
            future_rows = sum(row_tot[i+1:])
            for j in range(C - 1):
                # Successes = col_rem[j], failures = remaining other columns
                # for THIS row only.  Total population = r_rem + future_rows
                # restricted to col j.  Use sequential hypergeometric on the
                # joint (col j vs. rest).
                # Successes (col j) = col_rem[j]; failures (other cols) =
                # sum(col_rem) - col_rem[j].  Draws = r_rem (we sample
                # one row's worth out of total remaining).
                total_rem = sum(col_rem)
                if total_rem <= 0 or r_rem <= 0:
                    break
                # Probability a sampled cell from total_rem goes to col j is
                # col_rem[j]/total_rem.  Number of cells assigned to col j
                # FROM this row (size r_rem)  is hypergeometric.
                n_j = hyperg_sample(col_rem[j], total_rem - col_rem[j], r_rem)
                new_table[i][j] = n_j
                col_rem[j] -= n_j
                r_rem -= n_j
            # Last col absorbs remainder of this row
            new_table[i][C - 1] = r_rem
            col_rem[C - 1] -= r_rem
        x = chi2_of(new_table)
        if x >= obs_chi2 - 1e-9:
            n_ge += 1
    return (n_ge + 1) / (n_iter + 1), n_iter


def js_divergence(p, q):
    """Jensen-Shannon divergence in BITS between distributions p,q (lists)."""
    if not p or not q:
        return 0.0
    s_p = sum(p) or 1.0
    s_q = sum(q) or 1.0
    pp = [x / s_p for x in p]
    qq = [x / s_q for x in q]
    m = [(pp[i] + qq[i]) / 2 for i in range(len(pp))]

    def kl(a, b):
        s = 0.0
        for ai, bi in zip(a, b):
            if ai > 0 and bi > 0:
                s += ai * math.log2(ai / bi)
        return s
    return 0.5 * kl(pp, m) + 0.5 * kl(qq, m)


def wilson_ci(k, n, z=1.96):
    """95% Wilson CI for binomial proportion (k of n)."""
    if n == 0:
        return 0.0, 0.0
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


# ---------------------------------------------------------------------------
# Corpus indexing
# ---------------------------------------------------------------------------
def load_corpus():
    return json.loads(INSC_PATH.read_text(encoding="utf-8"))


def find_attestations(corpus, token):
    """Return list of (insc_id, raw_site) for each inscription containing token."""
    out = []
    for insc_id, rec in corpus.items():
        tw = rec.get("transliteratedWords") or []
        for w in tw:
            if (w or "").strip() == token:
                site = rec.get("site") or "(unknown)"
                out.append((insc_id, site))
                break
    return out


def normalise_site(raw):
    if raw in OFFISLAND:
        return f"OFFISLAND:{raw}"
    return SITE_NORMALISE.get(raw, raw if raw else "(unknown)")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    corpus = load_corpus()
    lines = []

    def p(s=""):
        lines.append(s)

    p("=" * 80)
    p("R168 -- PG vs HATTIC GEOGRAPHIC SEPARATION")
    p("Are R158 PG-strata and Hattic-strata at DIFFERENT find-sites?")
    p("Builds on R166 (sign-distinguishable) and R161 (geographic stratification).")
    p("=" * 80)
    p("")
    p(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    p(f"Corpus: {INSC_PATH.name}  ({len(corpus)} records)")
    p("")

    # ----- A. Per-family attestations -----
    p("=" * 80)
    p("A. ATTESTATIONS BY STRATUM x FIND-SITE")
    p("=" * 80)
    p("")

    stratum_to_families = {"PG": PG_FAMILIES, "Hattic": HATTIC_FAMILIES}
    # site_counts[stratum][site] = n
    site_counts = {"PG": Counter(), "Hattic": Counter()}
    family_site_counts = {}

    for stratum, fams in stratum_to_families.items():
        p(f"--- {stratum} stratum ---")
        for fam, toks in fams.items():
            fam_ctr = Counter()
            tok_totals = {}
            for tok in toks:
                atts = find_attestations(corpus, tok)
                tok_totals[tok] = len(atts)
                for insc_id, raw in atts:
                    fam_ctr[normalise_site(raw)] += 1
            family_site_counts[fam] = fam_ctr
            p(f"  family {fam}  (total {sum(fam_ctr.values())})")
            for tok in toks:
                p(f"    token {tok:<26} attestations = {tok_totals[tok]}")
            for site, n in fam_ctr.most_common():
                reg = SITE_REGION.get(site.split(":", 1)[-1], "?")
                p(f"      {site:<22} {n:>3}    [{reg}]")
                if not site.startswith("OFFISLAND:") and site not in ("(unknown)", ""):
                    site_counts[stratum][site] += n
            p("")
        p("")

    # ----- B. Contingency table PG vs Hattic by site -----
    p("=" * 80)
    p("B. CONTINGENCY TABLE  --  PG vs Hattic by Cretan find-site")
    p("=" * 80)
    p("")
    p("Cretan find-sites only (off-island and unknown excluded).")
    p("Cell = number of family attestations of that stratum at that site.")
    p("")

    all_sites = sorted(
        set(site_counts["PG"].keys()) | set(site_counts["Hattic"].keys()),
        key=lambda s: -(site_counts["PG"][s] + site_counts["Hattic"][s]),
    )

    table_rows = []
    site_labels = []
    p(f"  {'site':<22} {'region':<35} {'PG':>5} {'Hattic':>7} {'total':>7}")
    p("  " + "-" * 78)
    for s in all_sites:
        pg_n = site_counts["PG"][s]
        h_n = site_counts["Hattic"][s]
        if pg_n + h_n == 0:
            continue
        reg = SITE_REGION.get(s, "?")
        p(f"  {s:<22} {reg:<35} {pg_n:>5} {h_n:>7} {pg_n+h_n:>7}")
        site_labels.append(s)
        table_rows.append([pg_n, h_n])
    p("  " + "-" * 78)
    pg_tot = sum(r[0] for r in table_rows)
    h_tot = sum(r[1] for r in table_rows)
    p(f"  {'COL TOTAL':<22} {'':<35} {pg_tot:>5} {h_tot:>7} {pg_tot+h_tot:>7}")
    p("")

    # ----- C. Statistical tests -----
    p("=" * 80)
    p("C. STATISTICAL TESTS  --  PG vs Hattic INDEPENDENT of find-site?")
    p("=" * 80)
    p("")
    p("H_0 : the PG and Hattic strata draw from the SAME find-site distribution")
    p("      (one shared substrate-contact landscape).")
    p("H_1 : PG and Hattic show DIFFERENT find-site distributions")
    p("      (separate contact zones / cult traditions).")
    p("")

    # C1. Chi-square (screen)
    chi2, df, pval = chi_square_independence(table_rows)
    p(f"  Chi-square (Wilson-Hilferty cube-root approx):")
    p(f"    chi^2 = {chi2:.3f}   df = {df}   p ~ {pval:.4g}")

    R = len(table_rows)
    C = 2
    row_t = [sum(r) for r in table_rows]
    col_t = [sum(r[j] for r in table_rows) for j in range(C)]
    N = sum(row_t)
    small_cells = 0
    for i in range(R):
        for j in range(C):
            e = row_t[i] * col_t[j] / N if N else 0
            if e < 5:
                small_cells += 1
    pct_small = 100 * small_cells / (R * C) if R * C else 0
    p(f"    cells with E<5 : {small_cells} / {R*C}  ({pct_small:.0f}%)")
    if pct_small > 20:
        p("    WARNING -- chi-square asymptotic approximation degrades with thin cells.")
    p("")

    # C2. Monte Carlo Fisher (full R x 2 table)
    p("  Monte Carlo exact test  (Patefield-style shuffle, 20000 iter, seed=42):")
    mc_p, mc_iter = fisher_exact_rxc_monte_carlo(table_rows, n_iter=20000, seed=42)
    # 95% CI on MC p-value (binomial Wilson)
    k_mc = int(round(mc_p * mc_iter))
    mc_lo, mc_hi = wilson_ci(k_mc, mc_iter)
    p(f"    MC p-value = {mc_p:.4f}   (95% Wilson CI on MC estimate: [{mc_lo:.4f}, {mc_hi:.4f}])")
    p(f"    iter = {mc_iter}   chi^2_obs = {chi2:.3f}")
    p("")

    # C3. JS divergence between PG and Hattic find-site distributions
    pg_vec = [r[0] for r in table_rows]
    h_vec = [r[1] for r in table_rows]
    js = js_divergence(pg_vec, h_vec)
    p(f"  Jensen-Shannon divergence (BITS): JS(PG find-site, Hattic find-site) = {js:.4f}")
    p("    (JS = 0 -> identical distributions; JS = 1 -> maximal divergence)")
    p("")

    # ----- D. Per-site Fisher exact 2x2 -----
    p("=" * 80)
    p("D. PER-SITE 2x2 FISHER EXACT  (this site vs ALL OTHER sites)")
    p("=" * 80)
    p("")
    p("For each site, test whether the PG/Hattic ratio there differs")
    p("from the off-site ratio.  Mid-p variant (less conservative).")
    p("")
    p(f"  {'site':<22} {'PG':>4} {'Hat':>4} {'oth-PG':>7} {'oth-Hat':>8} {'p_two':>9} {'p_mid':>9}")
    p("  " + "-" * 78)
    per_site_results = []
    for s, row in zip(site_labels, table_rows):
        a = row[0]
        b = row[1]
        c = pg_tot - a
        d = h_tot - b
        p_two, p_mid = fisher_exact_2x2(a, b, c, d)
        per_site_results.append((s, a, b, c, d, p_two, p_mid))
        p(f"  {s:<22} {a:>4} {b:>4} {c:>7} {d:>8} {p_two:>9.4f} {p_mid:>9.4f}")
    p("")

    # BH-FDR on per-site mid-p
    p("  BH-FDR (mid-p, alpha=0.05):")
    pvals = sorted([(r[6], r[0]) for r in per_site_results])
    m = len(pvals)
    threshold = None
    for i, (pp, sname) in enumerate(pvals):
        crit = (i + 1) / m * 0.05
        ok = "PASS" if pp <= crit else "    "
        if pp <= crit:
            threshold = pp
        p(f"    rank {i+1:>2}  p_mid={pp:.4f}  crit={crit:.4f}  {ok}  {sname}")
    if threshold is None:
        p("    --> NO site survives BH-FDR alpha=0.05.")
    else:
        survivors = [s for pp, s in pvals if pp <= threshold]
        p(f"    --> {len(survivors)} site(s) survive BH-FDR at p_mid <= {threshold:.4f}: "
          + ", ".join(survivors))
    p("")

    # ----- E. Specific site checks (R161 follow-ups) -----
    p("=" * 80)
    p("E. SPECIFIC SITE CHECKS  (R161 follow-up sites)")
    p("=" * 80)
    p("")

    check_sites = [
        ("Iouktas",       "peak sanctuary, R161 dominant=Hattic"),
        ("Palaikastro",   "East coast, R161 mixed PG+Hattic"),
        ("HagiaTriada",   "South-central admin centre"),
        ("Zakros",        "East, R161 had A-TA-NA (PG)"),
        ("Syme",          "South sanctuary, R161 Luwian-dominant"),
        ("Kophinas",      "South peak sanctuary"),
        ("Knossos",       "North-central admin centre"),
        ("Troullos",      "North peak sanctuary"),
        ("Khania",        "Northwest"),
        ("Psykhro",       "central cave sanctuary"),
        ("Platanos",      "South-central"),
    ]
    p(f"  {'site':<22} {'role':<40} {'PG':>4} {'Hat':>4} {'dominance':<20}")
    p("  " + "-" * 90)
    for s, role in check_sites:
        pg_n = site_counts["PG"][s]
        h_n = site_counts["Hattic"][s]
        if pg_n + h_n == 0:
            dom = "(no attestations)"
        elif pg_n == 0:
            dom = "Hattic-only"
        elif h_n == 0:
            dom = "PG-only"
        elif pg_n > h_n:
            dom = f"PG > Hattic ({pg_n}:{h_n})"
        elif h_n > pg_n:
            dom = f"Hattic > PG ({h_n}:{pg_n})"
        else:
            dom = f"tied ({pg_n}:{h_n})"
        p(f"  {s:<22} {role:<40} {pg_n:>4} {h_n:>4} {dom:<20}")
    p("")

    # ----- F. Regional aggregation -----
    p("=" * 80)
    p("F. REGIONAL AGGREGATION")
    p("=" * 80)
    p("")
    region_counts = {"PG": Counter(), "Hattic": Counter()}
    for stratum in ("PG", "Hattic"):
        for s, n in site_counts[stratum].items():
            reg = SITE_REGION.get(s, "?")
            if "East" in reg:
                bin_ = "East"
            elif "South-central" in reg:
                bin_ = "South-central"
            elif "North-central" in reg or "Central" in reg:
                bin_ = "North/Central"
            elif "Northwest" in reg:
                bin_ = "Northwest"
            else:
                bin_ = "Other/?"
            region_counts[stratum][bin_] += n

    regions = sorted(
        set(region_counts["PG"].keys()) | set(region_counts["Hattic"].keys()),
        key=lambda r: -(region_counts["PG"][r] + region_counts["Hattic"][r]),
    )
    p(f"  {'region':<22} {'PG':>5} {'Hattic':>7} {'total':>7}")
    p("  " + "-" * 50)
    region_rows = []
    for r in regions:
        pg_n = region_counts["PG"][r]
        h_n = region_counts["Hattic"][r]
        p(f"  {r:<22} {pg_n:>5} {h_n:>7} {pg_n+h_n:>7}")
        region_rows.append([pg_n, h_n])
    p("")
    rchi2, rdf, rpval = chi_square_independence(region_rows)
    p(f"  Region-level chi^2 = {rchi2:.3f}   df = {rdf}   p ~ {rpval:.4g}")
    rmc_p, rmc_iter = fisher_exact_rxc_monte_carlo(region_rows, n_iter=20000, seed=43)
    rk = int(round(rmc_p * rmc_iter))
    rlo, rhi = wilson_ci(rk, rmc_iter)
    p(f"  Region-level MC p-value = {rmc_p:.4f}   (95% Wilson CI [{rlo:.4f}, {rhi:.4f}])")
    pg_reg_vec = [region_counts["PG"][r] for r in regions]
    h_reg_vec = [region_counts["Hattic"][r] for r in regions]
    rjs = js_divergence(pg_reg_vec, h_reg_vec)
    p(f"  Region-level JS divergence = {rjs:.4f}")
    p("")

    # ----- G. Sanctuary vs admin breakdown -----
    p("=" * 80)
    p("G. SANCTUARY vs ADMIN  (function-of-site, not region)")
    p("=" * 80)
    p("")
    sanc_keywords = ("sanctuary", "peak", "cave", "mountain")
    admin_keywords = ("admin",)
    func_counts = {"PG": Counter(), "Hattic": Counter()}
    for stratum in ("PG", "Hattic"):
        for s, n in site_counts[stratum].items():
            reg = SITE_REGION.get(s, "?").lower()
            if any(k in reg for k in sanc_keywords):
                func_counts[stratum]["sanctuary"] += n
            elif any(k in reg for k in admin_keywords):
                func_counts[stratum]["admin"] += n
            else:
                func_counts[stratum]["other"] += n
    p(f"  {'function':<14} {'PG':>5} {'Hattic':>7} {'total':>7}")
    p("  " + "-" * 40)
    func_rows = []
    func_labels = ["sanctuary", "admin", "other"]
    for f in func_labels:
        pg_n = func_counts["PG"][f]
        h_n = func_counts["Hattic"][f]
        p(f"  {f:<14} {pg_n:>5} {h_n:>7} {pg_n+h_n:>7}")
        func_rows.append([pg_n, h_n])
    fchi2, fdf, fpval = chi_square_independence(func_rows)
    p("")
    p(f"  Function chi^2 = {fchi2:.3f}   df = {fdf}   p ~ {fpval:.4g}")
    fmc_p, _ = fisher_exact_rxc_monte_carlo(func_rows, n_iter=20000, seed=44)
    p(f"  Function MC p-value = {fmc_p:.4f}")
    pg_f = [func_counts["PG"][f] for f in func_labels]
    h_f = [func_counts["Hattic"][f] for f in func_labels]
    fjs = js_divergence(pg_f, h_f)
    p(f"  Function JS divergence = {fjs:.4f}")
    p("")

    # ----- H. Off-island summary -----
    p("=" * 80)
    p("H. OFF-ISLAND DIASPORA")
    p("=" * 80)
    p("")
    off = {"PG": Counter(), "Hattic": Counter()}
    for stratum, fams in stratum_to_families.items():
        for fam, toks in fams.items():
            for tok in toks:
                for insc_id, raw in find_attestations(corpus, tok):
                    if raw in OFFISLAND:
                        off[stratum][raw] += 1
    if not any(off["PG"]) and not any(off["Hattic"]):
        p("  (no off-island attestations)")
    else:
        p(f"  {'site':<14} {'PG':>5} {'Hattic':>7}")
        p("  " + "-" * 30)
        sites = sorted(set(list(off["PG"].keys()) + list(off["Hattic"].keys())))
        for s in sites:
            p(f"  {s:<14} {off['PG'][s]:>5} {off['Hattic'][s]:>7}")
    p("")

    # ----- I. Verdict -----
    p("=" * 80)
    p("I. VERDICT  --  separate contact zones or shared substrate?")
    p("=" * 80)
    p("")

    # Sample-size honesty
    p(f"  PG total Cretan attestations    : {pg_tot}")
    p(f"  Hattic total Cretan attestations: {h_tot}")
    p(f"  Combined N                       : {pg_tot + h_tot}")
    p(f"  Sites with at least one stratum  : {len(table_rows)}")
    p("")

    # Quantitative summary
    p(f"  Site-level chi^2     = {chi2:.3f},  df={df},  p ~ {pval:.4g}")
    p(f"  Site-level MC p      = {mc_p:.4f}  (95% CI [{mc_lo:.4f}, {mc_hi:.4f}])")
    p(f"  Site-level JS        = {js:.4f}")
    p(f"  Region-level chi^2   = {rchi2:.3f}, df={rdf}, p ~ {rpval:.4g}")
    p(f"  Region-level MC p    = {rmc_p:.4f}")
    p(f"  Region-level JS      = {rjs:.4f}")
    p(f"  Function-level chi^2 = {fchi2:.3f}, df={fdf}, p ~ {fpval:.4g}")
    p(f"  Function-level MC p  = {fmc_p:.4f}")
    p(f"  Function-level JS    = {fjs:.4f}")
    p("")

    # Verdict logic
    site_sig = mc_p < 0.05
    region_sig = rmc_p < 0.05
    func_sig = fmc_p < 0.05

    if site_sig and region_sig:
        verdict = "SEPARATE CONTACT ZONES (rejected H_0 at site AND region)."
    elif site_sig:
        verdict = "DIFFERENT SITE-LEVEL FOOTPRINTS, region-level borderline."
    elif region_sig:
        verdict = "REGION-LEVEL SEPARATION, site-level underpowered."
    elif func_sig:
        verdict = "FUNCTION-LEVEL SEPARATION ONLY (sanctuary vs admin); site/region pattern within noise."
    else:
        verdict = ("FAIL TO REJECT H_0.  PG and Hattic attestations are "
                   "consistent with the same find-site distribution under "
                   "this small sample.")
    p(f"  {verdict}")
    p("")

    # Qualitative summary (always print)
    p("  Qualitative pattern (descriptive):")
    pg_only = [s for s in site_labels
               if site_counts["PG"][s] > 0 and site_counts["Hattic"][s] == 0]
    h_only = [s for s in site_labels
              if site_counts["Hattic"][s] > 0 and site_counts["PG"][s] == 0]
    shared = [s for s in site_labels
              if site_counts["PG"][s] > 0 and site_counts["Hattic"][s] > 0]
    p(f"    PG-only sites     ({len(pg_only)}): {', '.join(pg_only) or '(none)'}")
    p(f"    Hattic-only sites ({len(h_only)}): {', '.join(h_only) or '(none)'}")
    p(f"    Shared sites      ({len(shared)}): {', '.join(shared) or '(none)'}")
    p("")

    p("  Honest CI / sparsity notes:")
    p(f"    - PG N={pg_tot} is small; even a JS ~ 0.5+ is compatible with")
    p(f"      a wide range of true distributions.")
    p(f"    - >50% of cells in B have expected count < 5, so chi-square p")
    p(f"      is a screen; the Monte Carlo p-value is the authoritative one.")
    p(f"    - Per-site Fisher tests have only N=2-13 per site, so any single")
    p(f"      site's significance is fragile -- BH-FDR alpha=0.05 is the")
    p(f"      appropriate aggregate guard.")
    p("")

    p("=" * 80)
    p("END R168")
    p("=" * 80)

    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"WROTE  {OUT_PATH}  ({len(lines)} lines)")


if __name__ == "__main__":
    main()
