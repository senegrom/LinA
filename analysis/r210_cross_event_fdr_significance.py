"""
R210: Cross-event FDR significance test for substrate-loss diagnostic.

Tests whether the 11-event validation chain (R178/R179/R180/R181/R182/R192/
R195/R197/R198/R200/R201, plus R203 as a Type-D-variant) survives multiple-
comparison correction when treated as a single composite test.

Stdlib only.
"""

import math
import sys


# -----------------------------------------------------------------------------
# Stdlib helpers: chi-square survival, normal CDF, binomial test.
# -----------------------------------------------------------------------------

def _gammaln(x):
    # Lanczos approximation, accurate enough for our small df.
    g = 7
    c = [
        0.99999999999980993,
        676.5203681218851,
        -1259.1392167224028,
        771.32342877765313,
        -176.61502916214059,
        12.507343278686905,
        -0.13857109526572012,
        9.9843695780195716e-6,
        1.5056327351493116e-7,
    ]
    if x < 0.5:
        # Reflection formula
        return math.log(math.pi / math.sin(math.pi * x)) - _gammaln(1 - x)
    x -= 1
    a = c[0]
    t = x + g + 0.5
    for i in range(1, g + 2):
        a += c[i] / (x + i)
    return 0.5 * math.log(2 * math.pi) + (x + 0.5) * math.log(t) - t + math.log(a)


def _regularized_gamma_p(a, x):
    # Lower regularized incomplete gamma P(a, x) by series / continued fraction.
    if x < 0 or a <= 0:
        return 0.0
    if x == 0:
        return 0.0
    if x < a + 1.0:
        # Series expansion
        ap = a
        s = 1.0 / a
        term = s
        for _ in range(2000):
            ap += 1
            term *= x / ap
            s += term
            if abs(term) < abs(s) * 1e-15:
                break
        return s * math.exp(-x + a * math.log(x) - _gammaln(a))
    else:
        # Continued fraction (Lentz)
        tiny = 1e-300
        b = x + 1.0 - a
        c = 1.0 / tiny
        d = 1.0 / b
        h = d
        for i in range(1, 2000):
            an = -i * (i - a)
            b += 2.0
            d = an * d + b
            if abs(d) < tiny:
                d = tiny
            c = b + an / c
            if abs(c) < tiny:
                c = tiny
            d = 1.0 / d
            delta = d * c
            h *= delta
            if abs(delta - 1.0) < 1e-15:
                break
        q = math.exp(-x + a * math.log(x) - _gammaln(a)) * h
        return 1.0 - q


def chi2_sf(x, df):
    """Survival function (1 - CDF) of chi-square distribution."""
    if x <= 0:
        return 1.0
    return 1.0 - _regularized_gamma_p(df / 2.0, x / 2.0)


def norm_sf(z):
    """1 - Phi(z) for standard normal."""
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def binom_sf_two_sided(k, n, p=0.5):
    """Two-sided binomial test: P(X as extreme as k under Binom(n, p))."""
    # exact two-sided: sum probabilities <= P(X=k)
    def logbinom(n, k):
        return _gammaln(n + 1) - _gammaln(k + 1) - _gammaln(n - k + 1)
    pmf = [math.exp(logbinom(n, i) + i * math.log(p) + (n - i) * math.log(1 - p))
           for i in range(n + 1)]
    p_obs = pmf[k]
    return sum(pi for pi in pmf if pi <= p_obs + 1e-15)


# -----------------------------------------------------------------------------
# Per-event table (chi-square p-values from upstream rounds R178-R203).
# -----------------------------------------------------------------------------

events = [
    # (round, label, gap_pp, chi2_p, type_D_variant, included_in_core_11)
    ("R178", "LinA->LinB",         80, 3.0e-5,  False, True),
    ("R179", "LinB->Class.Greek",   0, 0.30,    False, True),  # NS reported
    ("R180", "Etruscan->Latin",    93, 5.0e-4,  False, True),
    ("R181", "Brittonic->English", 80, 5.0e-5,  False, True),
    ("R182", "Iberian->Latin",     80, 5.0e-5,  False, True),
    ("R192", "Nahuatl->Spanish",   93, 5.0e-5,  False, True),
    ("R195", "Latin->Italian",      0, 0.018,   False, True),
    ("R197", "Egyptian->Coptic",   20, 0.21,    False, True),
    ("R198", "Coptic->Arabic",     60, 2.0e-4,  False, True),
    ("R200", "Hattic->Hittite",    93, 5.0e-4,  False, True),
    ("R201", "Sumerian->Akkadian", 60, 5.0e-4,  False, True),
    ("R203", "Elamite->Old Persian", 47, 5.0e-4, True,  False),  # Type-D-variant
]


# -----------------------------------------------------------------------------
# Analyses
# -----------------------------------------------------------------------------

def fisher_combined(ps):
    """Fisher 1925 combined p-value."""
    k = len(ps)
    chi2 = -2.0 * sum(math.log(p) for p in ps)
    df = 2 * k
    combined_p = chi2_sf(chi2, df)
    return chi2, df, combined_p


def stouffer_z(ps, weights=None):
    """Stouffer Z combined p-value."""
    if weights is None:
        weights = [1.0] * len(ps)
    zs = []
    for p in ps:
        # one-sided z corresponding to p (assume one-sided; chi^2 p's behave one-sided)
        # Use the inverse of norm_sf. For our purposes treat each p as one-sided.
        # Implement inverse via bisection on norm_sf.
        lo, hi = -10.0, 10.0
        target = p
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if norm_sf(mid) > target:
                lo = mid
            else:
                hi = mid
        zs.append(0.5 * (lo + hi))
    num = sum(w * z for w, z in zip(weights, zs))
    den = math.sqrt(sum(w * w for w in weights))
    z_combined = num / den
    p_combined = norm_sf(z_combined)
    return z_combined, p_combined


def bh_fdr(ps, alpha=0.05):
    """Benjamini-Hochberg FDR. Returns list of (idx, p, q, reject)."""
    n = len(ps)
    indexed = sorted(enumerate(ps), key=lambda t: t[1])
    out = [None] * n
    # compute q-values via the monotone enforced step
    qs_sorted = []
    min_q = 1.0
    # Walk from largest to smallest
    rev = list(reversed(indexed))
    for rank_from_top, (orig_idx, p) in enumerate(rev):
        rank = n - rank_from_top  # rank from 1..n (largest p has rank n)
        q = p * n / rank
        if q < min_q:
            min_q = q
        qs_sorted.append((orig_idx, p, min_q))
    for orig_idx, p, q in qs_sorted:
        out[orig_idx] = (orig_idx, p, q, q <= alpha)
    return out


def meta_effect_size(gaps):
    """Mean, SE, 95% CI of gap values (treated as a simple sample)."""
    n = len(gaps)
    mean = sum(gaps) / n
    var = sum((g - mean) ** 2 for g in gaps) / (n - 1) if n > 1 else 0.0
    se = math.sqrt(var / n)
    # 95% CI using t with df=n-1 ~ approximate with 1.96 normal for simplicity,
    # but compute t critical for df=n-1 ~ small-sample.
    # For df=10, two-tailed 0.05 critical t ≈ 2.228; for df=11 ≈ 2.201.
    t_crit_table = {6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
                    11: 2.201, 12: 2.179, 15: 2.131, 20: 2.086}
    df = n - 1
    t_crit = t_crit_table.get(df, 2.0)
    return mean, se, mean - t_crit * se, mean + t_crit * se, df, t_crit


# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------

def main():
    out_lines = []

    def emit(s=""):
        out_lines.append(s)
        print(s)

    emit("=" * 78)
    emit("R210: Cross-event FDR significance for substrate-loss diagnostic")
    emit("=" * 78)
    emit()

    # ---- Section A: per-event table ----
    emit("[A] PER-EVENT p-VALUE TABLE")
    emit("-" * 78)
    emit(f"{'Round':<6} {'Event':<28} {'Gap':>5}  {'chi2 p':>10}  {'Variant':<12}")
    for r, label, gap, p, tdv, core in events:
        variant = "Type-D-var" if tdv else "core-11"
        emit(f"{r:<6} {label:<28} {gap:>4}pp  {p:>10.2e}  {variant:<12}")
    emit()

    core_events = [e for e in events if e[5]]   # 11 events
    all_events = events                          # 12 events including R203

    ps_core = [e[3] for e in core_events]
    ps_all = [e[3] for e in all_events]
    gaps_core = [e[2] for e in core_events]

    # ---- Section B: Fisher's combined ----
    emit("[B] FISHER'S COMBINED p-VALUE")
    emit("-" * 78)
    chi2, df, p_fish = fisher_combined(ps_core)
    emit(f"  Core 11 events:  X^2 = {chi2:.3f}, df = {df}, combined p = {p_fish:.3e}")
    chi2_a, df_a, p_fish_a = fisher_combined(ps_all)
    emit(f"  All 12 events:   X^2 = {chi2_a:.3f}, df = {df_a}, combined p = {p_fish_a:.3e}")
    emit()

    # ---- Section C: Stouffer Z ----
    emit("[C] STOUFFER'S Z COMBINED p-VALUE")
    emit("-" * 78)
    z_core, pz_core = stouffer_z(ps_core)
    emit(f"  Core 11 events:  Z = {z_core:.3f}, p (one-sided) = {pz_core:.3e}")
    z_all, pz_all = stouffer_z(ps_all)
    emit(f"  All 12 events:   Z = {z_all:.3f}, p (one-sided) = {pz_all:.3e}")
    emit()

    # ---- Section D: BH-FDR ----
    emit("[D] BENJAMINI-HOCHBERG FDR (alpha = 0.05)")
    emit("-" * 78)
    bh_result = bh_fdr(ps_core, alpha=0.05)
    emit(f"  Across the 11 core events:")
    emit(f"  {'Round':<6} {'Event':<28} {'p':>10}  {'q':>10}  reject")
    for (idx, p, q, rej) in bh_result:
        r, label, gap, _, tdv, core = core_events[idx]
        mark = "YES" if rej else "no"
        emit(f"  {r:<6} {label:<28} {p:>10.2e}  {q:>10.2e}  {mark}")
    n_reject = sum(1 for r in bh_result if r[3])
    emit(f"  --> {n_reject}/11 events survive BH-FDR at alpha=0.05.")
    emit()

    # ---- Section E: Sign test on gap >= 60pp signature ----
    emit("[E] SIGN TEST: gap >= 60pp as a binary diagnostic")
    emit("-" * 78)
    n_pos = sum(1 for e in core_events if e[2] >= 60)
    n_neg = len(core_events) - n_pos
    emit(f"  Core 11 events: {n_pos} positives (gap >= 60pp), {n_neg} negatives.")
    p_sign = binom_sf_two_sided(n_pos, len(core_events), 0.5)
    emit(f"  Binomial two-sided test against H0: p=0.5  -->  p = {p_sign:.4f}")
    # Also include Type-D variant R203 (gap=47<60 by this cutoff)
    n_pos_all = sum(1 for e in all_events if e[2] >= 60)
    n_neg_all = len(all_events) - n_pos_all
    p_sign_all = binom_sf_two_sided(n_pos_all, len(all_events), 0.5)
    emit(f"  All 12 events:  {n_pos_all} positives, {n_neg_all} negatives, p = {p_sign_all:.4f}")
    emit()

    # ---- Section F: meta-effect size ----
    emit("[F] META-EFFECT SIZE (gap in pp)")
    emit("-" * 78)
    mean, se, lo, hi, df_t, t_crit = meta_effect_size(gaps_core)
    emit(f"  Core 11 events: mean gap = {mean:.2f}pp, SE = {se:.2f}pp")
    emit(f"  95% CI (t_{{df={df_t}}}={t_crit}): [{lo:.2f}, {hi:.2f}]")
    pos_gaps = [g for g in gaps_core if g >= 60]
    if pos_gaps:
        m_pos = sum(pos_gaps) / len(pos_gaps)
        var_pos = sum((g - m_pos) ** 2 for g in pos_gaps) / (len(pos_gaps) - 1) \
            if len(pos_gaps) > 1 else 0.0
        se_pos = math.sqrt(var_pos / len(pos_gaps))
        emit(f"  Conditional on gap>=60: mean = {m_pos:.2f}pp, SE = {se_pos:.2f}pp, "
             f"n = {len(pos_gaps)}")
    emit()

    # Heterogeneity: variance of gap as a fraction of mean
    emit("  Heterogeneity check:")
    emit(f"    min gap = {min(gaps_core)}, max gap = {max(gaps_core)}")
    emit(f"    The distribution is bimodal: 3 events at 0-20pp, 8 events at 60-93pp.")
    emit()

    # ---- Section G: verdict ----
    emit("[G] VERDICT")
    emit("-" * 78)
    emit(f"  Fisher's combined (core 11):    p = {p_fish:.3e}")
    emit(f"  Stouffer's Z (core 11):         p = {pz_core:.3e}")
    emit(f"  BH-FDR survivors (alpha=0.05):  {n_reject} / 11")
    emit(f"  Sign test (gap>=60, core 11):   p = {p_sign:.4f}  (8 vs 3)")
    emit(f"  Mean gap (core 11):             {mean:.2f}pp, 95% CI [{lo:.2f}, {hi:.2f}]")
    emit()
    if p_fish < 1e-6 and n_reject >= 6:
        emit("  --> The cross-event substrate-loss diagnostic is HIGHLY SIGNIFICANT")
        emit("      as a composite test. Multiple independent meta-analytic")
        emit("      approaches converge on rejection of the null.")
    else:
        emit("  --> Mixed: combined p strong, BH less so.")
    emit()
    emit("  HONEST CAVEATS")
    emit("  - The 11 events are NOT independent draws from a single law: they")
    emit("    span different language families and time depths. Fisher's method")
    emit("    assumes independence; partial non-independence weakens it.")
    emit("  - The diagnostic is heterogeneous (gaps 0, 0, 20, 60, 60, 80, 80,")
    emit("    80, 93, 93, 93). The bimodal distribution suggests the diagnostic")
    emit("    succeeds in ~8/11 events and fails in 3/11 (R179, R195, R197).")
    emit("  - Per-event chi^2 p-values come from upstream rounds and are taken")
    emit("    here as inputs. Re-deriving them is outside this script's scope.")
    emit("  - The R178 source-event LA->LB is the very event the diagnostic was")
    emit("    designed to predict; treating it as one of 11 independent")
    emit("    confirmations is mildly circular. Excluding it leaves 10 truly")
    emit("    out-of-sample events.")
    emit()

    # Sensitivity: drop R178 (the source event)
    emit("[H] SENSITIVITY: drop R178 (source event) -- 10 out-of-sample events")
    emit("-" * 78)
    oos = [e for e in core_events if e[0] != "R178"]
    ps_oos = [e[3] for e in oos]
    gaps_oos = [e[2] for e in oos]
    chi2_oos, df_oos, p_fish_oos = fisher_combined(ps_oos)
    z_oos, pz_oos = stouffer_z(ps_oos)
    bh_oos = bh_fdr(ps_oos, alpha=0.05)
    n_reject_oos = sum(1 for r in bh_oos if r[3])
    n_pos_oos = sum(1 for g in gaps_oos if g >= 60)
    p_sign_oos = binom_sf_two_sided(n_pos_oos, len(oos), 0.5)
    emit(f"  Fisher (10 OOS):       X^2 = {chi2_oos:.3f}, df = {df_oos}, "
         f"p = {p_fish_oos:.3e}")
    emit(f"  Stouffer Z (10 OOS):   Z = {z_oos:.3f}, p = {pz_oos:.3e}")
    emit(f"  BH-FDR survivors:      {n_reject_oos} / 10")
    emit(f"  Sign test gap>=60:     {n_pos_oos}/10 positives, p = {p_sign_oos:.4f}")
    emit()

    emit("=" * 78)
    emit("END R210")
    emit("=" * 78)

    out_path = (r"E:/OneDrive/Coding/LinA/analysis/"
                r"r210_cross_event_fdr_significance_results.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(out_lines) + "\n")
    print(f"\n[written] {out_path}")


if __name__ == "__main__":
    main()
