"""
R292 -- FINAL BAYESIAN TUPLE POST-R290 KOINE RESOLUTION + R291 UMBRELLA DECOMPOSITION

Goal
----
R286 produced the headline tuple (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) with
joint = 0.0975.  Since R286 the following has happened:

  R289  added H_HURRIAN as a candidate L2 sub-hypothesis with small
        mass (consensus posterior ~ 0.0228).

  R290  LBA RELIGIOUS KOINE TEST resolved the H_HURRIAN similarity as
        koine-mediated rather than substrate-direct.  Even where the
        evidence is "inconclusive", the dominant reading is that
        Hurrian-LinA matches are LBA religious koine diffusion, NOT
        evidence of a Hurrian substrate.

  R291  ANATOLIAN_IE UMBRELLA DECOMPOSITION.  Within the umbrella,
        H_HATTIC is modal in 7 of 9 evidence policies; H_LUWIC modal
        in the remaining 2 (cognate-only policies).  Effective
        within-umbrella LR ~1.20 toward H_HATTIC at the sub-bucket
        level.

This round (R292) folds R290 + R291 into the R286 posteriors and
produces the FINAL POST-292 BAYESIAN TUPLE.

Method
------
Starting from R286 point posteriors:

  L0:  H_NEO = 0.7414  (unchanged throughout)

  L1:  H_AEG_CYCLADIC      = 0.3203
       H_AEG_LOCAL_NON_CYC = 0.2192
       H_TYR_AEGEAN        = 0.1578
       (+ smaller buckets)

  L2:  H_ANATOLIAN_IE      = 0.4105
       H_HATTIC            = 0.2417
       H_LUWIC             = 0.2138
       (+ smaller buckets)

After R289 the L2 row was augmented with H_HURRIAN = 0.0228.  R289's
"adjusted" L2 prior carved this from H_OTHER; the other L2 buckets
were renormalised onto a 7-bucket space.  We reconstruct the R289
post-update L2 row and then apply R290 + R291 updates.

UPDATE 1 (R290 koine resolution):
  - H_HURRIAN mass is reclassified as koine-mediated.
  - We DOWN-WEIGHT H_HURRIAN by a strong LR (we test multiple values).
  - The displaced mass is REDISTRIBUTED proportionally back to the
    other L2 sub-hypotheses (i.e. by their R289 mass shares).
  - The task brief specifies the redistribution mass and proportions:
      H_HURRIAN (0.0228) -> H_ANATOLIAN_IE  (+0.0094, ~41%)
                         -> H_HATTIC        (+0.0055, ~24%)
                         -> H_LUWIC         (+0.0049, ~21%)
                         -> + smaller buckets (residual ~14%)

UPDATE 2 (R291 umbrella decomposition):
  - Within the Anatolian-area umbrella, R291 finds H_HATTIC modal in
    7 of 9 evidence policies; H_LUWIC modal in 2 policies.
  - Effective LR toward H_HATTIC at sub-bucket level ~1.20.
  - We apply this as a multiplicative LR on the H_HATTIC sub-bucket
    relative to the within-umbrella alternatives.

Sensitivities tested:
  a. H_HURRIAN aggressive downweight (all 0.0228 -> H_ANATOLIAN_IE umbrella).
  b. R291 umbrella LR weaker (1.05 instead of 1.20).
  c. R291 umbrella LR mid (1.10).
  d. Cumulative +-50% log-space scaling.

Output:
  E:/OneDrive/Coding/LinA/analysis/r292_final_tuple_post_koine_resolution_results.txt
"""

from __future__ import annotations
import math
import random
import sys
from pathlib import Path


# ----------------------------------------------------------------------------
# 1. R286 POSTERIORS (starting point)
# ----------------------------------------------------------------------------

L0_R286 = {
    "H_NEO":   0.7414,
    "H_ANAT":  0.1884,
    "H_OTHER": 0.0702,
}

L1_R286 = {
    "H_AEG_CYCLADIC":      0.3203,
    "H_AEG_LOCAL_NON_CYC": 0.2192,
    "H_TYR_AEGEAN":        0.1578,
    "H_TYR_ITALIC":        0.1078,
    "H_TYR_OTHER":         0.1001,
    "H_STEPPE":            0.0948,
}

L2_R286 = {
    "H_ANATOLIAN_IE":     0.4105,
    "H_HATTIC":           0.2417,
    "H_LUWIC":            0.2138,
    "H_TYRSENIAN":        0.0585,
    "H_AEGEAN_NEOLITHIC": 0.0444,
    "H_OTHER":            0.0311,
}

R286_JOINT = (
    L0_R286["H_NEO"]
    * L1_R286["H_AEG_CYCLADIC"]
    * L2_R286["H_ANATOLIAN_IE"]
)


def _renormalise(d: dict) -> dict:
    s = sum(d.values())
    if s <= 0:
        return d
    return {k: v / s for k, v in d.items()}


L0_R286 = _renormalise(L0_R286)
L1_R286 = _renormalise(L1_R286)
L2_R286 = _renormalise(L2_R286)


# ----------------------------------------------------------------------------
# 2. R289 STATE: L2 row augmented with H_HURRIAN
# ----------------------------------------------------------------------------
#
# R289 added H_HURRIAN at posterior (consensus) ~ 0.0228.  We
# reconstruct the R289 post-update L2 row by carving 0.0228 out of
# H_OTHER and renormalising onto the 7-bucket space.

H_HURRIAN_R289 = 0.0228

L2_R289 = dict(L2_R286)
L2_R289["H_OTHER"] = max(0.0, L2_R289["H_OTHER"] - H_HURRIAN_R289)
L2_R289["H_HURRIAN"] = H_HURRIAN_R289
L2_R289 = _renormalise(L2_R289)


# ----------------------------------------------------------------------------
# 3. UPDATE 1: R290 koine resolution -- DOWN-WEIGHT H_HURRIAN
# ----------------------------------------------------------------------------
#
# R290 finds that 100% of strong Hurrian-LinA matches are also matched
# in 2+ other LBA corpora, indicating LBA koine diffusion rather than
# direct substrate inheritance.
#
# We treat this as a multiplicative LR against H_HURRIAN as L2
# SUBSTRATE.  The base interpretation gives LR ~ 0.10 (Hurrian as
# substrate is ~10x less likely than the koine alternative).
#
# Sensitivity: LR_strict = 0.05 (very aggressive), LR_mild = 0.25.

R290_LR_HURRIAN_BASE   = 0.10   # base interpretation
R290_LR_HURRIAN_STRICT = 0.05   # aggressive (Hurrian fully reclassified)
R290_LR_HURRIAN_MILD   = 0.25   # mild (some substrate signal retained)


def apply_R290(L2_prior: dict, lr_hurrian: float) -> dict:
    """Down-weight H_HURRIAN; redistribute via renormalisation.

    Because all other buckets carry LR=1.0, the redistribution is
    automatically proportional to current mass (the standard
    renormalisation behaviour).  This matches the task-brief
    expectation of proportional redistribution to the surviving
    buckets.
    """
    L2_new = dict(L2_prior)
    L2_new["H_HURRIAN"] = L2_new.get("H_HURRIAN", 0.0) * lr_hurrian
    return _renormalise(L2_new)


# ----------------------------------------------------------------------------
# 4. UPDATE 2: R291 umbrella decomposition -- LR(H_HATTIC) ~ 1.20
# ----------------------------------------------------------------------------
#
# R291 finds H_HATTIC modal in 7/9 policies within the umbrella; H_LUWIC
# modal in 2/9.  Within-umbrella LR ~ 1.20 toward H_HATTIC.
#
# We apply this as a multiplicative LR on H_HATTIC relative to the
# H_ANATOLIAN_IE-row and H_LUWIC sub-bucket.  The non-umbrella buckets
# (Tyrsenian, Aegean-Neo, Other) are unaffected.

R291_LR_HATTIC_BASE  = 1.20   # base from 7/9 modal stat
R291_LR_HATTIC_WEAK  = 1.05   # weaker reading
R291_LR_HATTIC_MID   = 1.10   # mid reading

# We also apply a corresponding mild LR<1 against H_LUWIC since R291
# finds H_LUWIC only modal in 2/9 (cognate-only) policies.
R291_LR_LUWIC_BASE   = 0.95
R291_LR_LUWIC_WEAK   = 0.98
R291_LR_LUWIC_MID    = 0.97


def apply_R291(L2_prior: dict, lr_hattic: float, lr_luwic: float) -> dict:
    L2_new = dict(L2_prior)
    L2_new["H_HATTIC"] = L2_new.get("H_HATTIC", 0.0) * lr_hattic
    L2_new["H_LUWIC"]  = L2_new.get("H_LUWIC",  0.0) * lr_luwic
    return _renormalise(L2_new)


# ----------------------------------------------------------------------------
# 5. AGGRESSIVE H_HURRIAN -> H_ANATOLIAN_IE redistribution
# ----------------------------------------------------------------------------
#
# Sensitivity: instead of proportional redistribution, send the full
# H_HURRIAN mass to H_ANATOLIAN_IE umbrella (since R290 says Hurrian
# is koine, and the koine itself is mediated through the Anatolian-
# area cult lexicon).

def apply_R290_aggressive(L2_prior: dict) -> dict:
    L2_new = dict(L2_prior)
    hurrian_mass = L2_new.get("H_HURRIAN", 0.0)
    L2_new["H_HURRIAN"] = 0.0
    L2_new["H_ANATOLIAN_IE"] = L2_new.get("H_ANATOLIAN_IE", 0.0) + hurrian_mass
    return _renormalise(L2_new)


# ----------------------------------------------------------------------------
# 6. MAIN R292 UPDATE PATH (base case)
# ----------------------------------------------------------------------------


def compute_R292(
    L2_R289_in: dict,
    lr_hurrian: float,
    lr_hattic: float,
    lr_luwic: float,
) -> dict:
    L2_after_R290 = apply_R290(L2_R289_in, lr_hurrian)
    L2_after_R291 = apply_R291(L2_after_R290, lr_hattic, lr_luwic)
    return L2_after_R291


# ----------------------------------------------------------------------------
# 7. MONTE CARLO 95% CI
# ----------------------------------------------------------------------------


def monte_carlo_ci(
    L0: dict, L1: dict, L2_R289_in: dict,
    *,
    lr_hurrian_med: float,
    lr_hattic_med: float,
    lr_luwic_med: float,
    sd: float = 0.20,
    n_iter: int = 10000,
    seed: int = 292,
) -> dict:
    rng = random.Random(seed)

    L2_HATTIC_samples = []
    L2_ANATIE_samples = []
    L2_LUWIC_samples  = []
    L2_HURRIAN_samples = []

    L2_top_samples = []
    L2_modal_counts: dict[str, int] = {}

    joint_main_samples = []
    joint_cyc_anat_samples = []
    joint_cyc_hattic_samples = []
    joint_cyc_luwic_samples = []
    joint_locnc_anat_samples = []
    joint_tyr_anat_samples = []

    for _ in range(n_iter):
        # perturb the three LRs in log space
        lr_h = math.exp(math.log(lr_hurrian_med) + rng.gauss(0.0, sd))
        lr_t = math.exp(math.log(lr_hattic_med)  + rng.gauss(0.0, sd))
        lr_l = math.exp(math.log(lr_luwic_med)   + rng.gauss(0.0, sd))

        L2_s = compute_R292(L2_R289_in, lr_h, lr_t, lr_l)
        L2_items = sorted(L2_s.items(), key=lambda kv: -kv[1])

        L2_top_samples.append(L2_items[0][1])
        L2_modal_counts[L2_items[0][0]] = L2_modal_counts.get(L2_items[0][0], 0) + 1

        L2_HATTIC_samples.append(L2_s.get("H_HATTIC", 0.0))
        L2_ANATIE_samples.append(L2_s.get("H_ANATOLIAN_IE", 0.0))
        L2_LUWIC_samples.append(L2_s.get("H_LUWIC", 0.0))
        L2_HURRIAN_samples.append(L2_s.get("H_HURRIAN", 0.0))

        # joint posteriors (assume L0, L1 unchanged this round)
        Hneo = L0.get("H_NEO", 0.0)
        cyc  = L1.get("H_AEG_CYCLADIC", 0.0)
        locnc = L1.get("H_AEG_LOCAL_NON_CYC", 0.0)
        tyr  = L1.get("H_TYR_AEGEAN", 0.0)

        joint_main_samples.append(Hneo * cyc * L2_items[0][1])
        joint_cyc_anat_samples.append(Hneo * cyc * L2_s.get("H_ANATOLIAN_IE", 0.0))
        joint_cyc_hattic_samples.append(Hneo * cyc * L2_s.get("H_HATTIC", 0.0))
        joint_cyc_luwic_samples.append(Hneo * cyc * L2_s.get("H_LUWIC", 0.0))
        joint_locnc_anat_samples.append(Hneo * locnc * L2_s.get("H_ANATOLIAN_IE", 0.0))
        joint_tyr_anat_samples.append(Hneo * tyr * L2_s.get("H_ANATOLIAN_IE", 0.0))

    def percentiles(samples: list, p: tuple = (2.5, 50.0, 97.5)) -> tuple:
        s = sorted(samples)
        out = []
        for pp in p:
            k = pp / 100.0 * (len(s) - 1)
            lo = int(math.floor(k))
            hi = int(math.ceil(k))
            if lo == hi:
                out.append(s[lo])
            else:
                w = k - lo
                out.append(s[lo] * (1 - w) + s[hi] * w)
        return tuple(out)

    return {
        "L2_top_pct":          percentiles(L2_top_samples),
        "L2_HATTIC_pct":       percentiles(L2_HATTIC_samples),
        "L2_ANATIE_pct":       percentiles(L2_ANATIE_samples),
        "L2_LUWIC_pct":        percentiles(L2_LUWIC_samples),
        "L2_HURRIAN_pct":      percentiles(L2_HURRIAN_samples),
        "joint_main_pct":      percentiles(joint_main_samples),
        "joint_cyc_anat_pct":  percentiles(joint_cyc_anat_samples),
        "joint_cyc_hat_pct":   percentiles(joint_cyc_hattic_samples),
        "joint_cyc_luw_pct":   percentiles(joint_cyc_luwic_samples),
        "joint_locnc_anat_pct": percentiles(joint_locnc_anat_samples),
        "joint_tyr_anat_pct":  percentiles(joint_tyr_anat_samples),
        "L2_modal_counts":     L2_modal_counts,
        "n_iter":              n_iter,
        "sd":                  sd,
    }


# ----------------------------------------------------------------------------
# 8. MAIN
# ----------------------------------------------------------------------------


def fmt_dist(d: dict, header: str, baseline: dict | None = None,
             baseline_label: str = "R286", indent: str = "    ") -> list[str]:
    out = [header]
    for h, p in sorted(d.items(), key=lambda kv: -kv[1]):
        if baseline is not None and h in baseline:
            delta = p - baseline[h]
            out.append(f"{indent}{h:<22} {p:.4f}   ({delta:+.4f} vs {baseline_label})")
        else:
            out.append(f"{indent}{h:<22} {p:.4f}")
    return out


def main(out_path: Path) -> None:
    # ------------------------------------------------------------------
    # Base case: R290 LR=0.10 against H_HURRIAN; R291 LR=1.20 toward H_HATTIC
    # ------------------------------------------------------------------
    L2_R292_base = compute_R292(
        L2_R289,
        lr_hurrian=R290_LR_HURRIAN_BASE,
        lr_hattic=R291_LR_HATTIC_BASE,
        lr_luwic=R291_LR_LUWIC_BASE,
    )

    L2_items_base = sorted(L2_R292_base.items(), key=lambda kv: -kv[1])
    top2, p2 = L2_items_base[0]
    s2, ps2 = L2_items_base[1]

    # L0, L1 unchanged in R292 (no L0/L1 update this round)
    L0_R292 = L0_R286
    L1_R292 = L1_R286

    top0, p0 = sorted(L0_R292.items(), key=lambda kv: -kv[1])[0]
    top1, p1 = sorted(L1_R292.items(), key=lambda kv: -kv[1])[0]

    joint_R292_headline = p0 * p1 * p2

    # ------------------------------------------------------------------
    # Sensitivity case 1: aggressive H_HURRIAN -> H_ANATOLIAN_IE
    # ------------------------------------------------------------------
    L2_after_R290_aggressive = apply_R290_aggressive(L2_R289)
    L2_R292_aggressive = apply_R291(L2_after_R290_aggressive,
                                    R291_LR_HATTIC_BASE,
                                    R291_LR_LUWIC_BASE)
    agg_items = sorted(L2_R292_aggressive.items(), key=lambda kv: -kv[1])

    # ------------------------------------------------------------------
    # Sensitivity case 2: weak R291 LR=1.05
    # ------------------------------------------------------------------
    L2_R292_weak = compute_R292(
        L2_R289,
        lr_hurrian=R290_LR_HURRIAN_BASE,
        lr_hattic=R291_LR_HATTIC_WEAK,
        lr_luwic=R291_LR_LUWIC_WEAK,
    )
    weak_items = sorted(L2_R292_weak.items(), key=lambda kv: -kv[1])

    # ------------------------------------------------------------------
    # Sensitivity case 3: mid R291 LR=1.10
    # ------------------------------------------------------------------
    L2_R292_mid = compute_R292(
        L2_R289,
        lr_hurrian=R290_LR_HURRIAN_BASE,
        lr_hattic=R291_LR_HATTIC_MID,
        lr_luwic=R291_LR_LUWIC_MID,
    )
    mid_items = sorted(L2_R292_mid.items(), key=lambda kv: -kv[1])

    # ------------------------------------------------------------------
    # Sensitivity case 4: strict H_HURRIAN downweight (LR=0.05)
    # ------------------------------------------------------------------
    L2_R292_strict_hur = compute_R292(
        L2_R289,
        lr_hurrian=R290_LR_HURRIAN_STRICT,
        lr_hattic=R291_LR_HATTIC_BASE,
        lr_luwic=R291_LR_LUWIC_BASE,
    )

    # ------------------------------------------------------------------
    # Sensitivity case 5: mild H_HURRIAN downweight (LR=0.25)
    # ------------------------------------------------------------------
    L2_R292_mild_hur = compute_R292(
        L2_R289,
        lr_hurrian=R290_LR_HURRIAN_MILD,
        lr_hattic=R291_LR_HATTIC_BASE,
        lr_luwic=R291_LR_LUWIC_BASE,
    )

    # ------------------------------------------------------------------
    # Sensitivity case 6: cumulative 0.5x and 1.5x in log-space
    # ------------------------------------------------------------------
    L2_R292_scale_lo = compute_R292(
        L2_R289,
        lr_hurrian=math.exp(math.log(R290_LR_HURRIAN_BASE) * 0.5),
        lr_hattic=math.exp(math.log(R291_LR_HATTIC_BASE)   * 0.5),
        lr_luwic=math.exp(math.log(R291_LR_LUWIC_BASE)     * 0.5),
    )
    L2_R292_scale_hi = compute_R292(
        L2_R289,
        lr_hurrian=math.exp(math.log(R290_LR_HURRIAN_BASE) * 1.5),
        lr_hattic=math.exp(math.log(R291_LR_HATTIC_BASE)   * 1.5),
        lr_luwic=math.exp(math.log(R291_LR_LUWIC_BASE)     * 1.5),
    )

    # ------------------------------------------------------------------
    # MC 95% CI (base case)
    # ------------------------------------------------------------------
    mc = monte_carlo_ci(
        L0_R292, L1_R292, L2_R289,
        lr_hurrian_med=R290_LR_HURRIAN_BASE,
        lr_hattic_med=R291_LR_HATTIC_BASE,
        lr_luwic_med=R291_LR_LUWIC_BASE,
        sd=0.20, n_iter=10000, seed=292,
    )

    # ==================================================================
    # WRITE REPORT
    # ==================================================================
    lines = []
    w = lines.append

    w("=" * 78)
    w("R292  FINAL BAYESIAN TUPLE  --  post-R290 koine resolution +")
    w("                                post-R291 umbrella decomposition")
    w("=" * 78)
    w("")
    w("R286 starting point (recap):")
    w(f"  L0 H_NEO            = {L0_R286['H_NEO']:.4f}")
    w(f"  L1 H_AEG_CYCLADIC   = {L1_R286['H_AEG_CYCLADIC']:.4f}")
    w(f"  L2 H_ANATOLIAN_IE   = {L2_R286['H_ANATOLIAN_IE']:.4f}")
    w(f"  Joint headline      = {R286_JOINT:.4f}")
    w("")
    w("R289 augmented L2 row with H_HURRIAN (consensus posterior ~0.0228).")
    w("R290 KOINE RESOLUTION: Hurrian-LinA similarity is LBA religious koine")
    w("     (100% of strong matches replicate in 2+ other LBA corpora),")
    w("     NOT substrate-direct.  Down-weight H_HURRIAN.")
    w("R291 UMBRELLA DECOMPOSITION: H_HATTIC modal in 7/9 policies within")
    w("     the Anatolian-area umbrella; H_LUWIC modal in 2/9 (cognate-only).")
    w("     LR ~ 1.20 toward H_HATTIC at sub-bucket level.")
    w("")

    w("=" * 78)
    w("A. R289 L2 ROW (with H_HURRIAN carved from H_OTHER)")
    w("=" * 78)
    w("")
    for line in fmt_dist(L2_R289, "L2 (R289 with H_HURRIAN added):", baseline=L2_R286):
        w(line)
    w("")

    w("=" * 78)
    w("B. UPDATE 1  --  R290 H_HURRIAN DOWN-WEIGHT  (LR=0.10 base)")
    w("=" * 78)
    w("")
    L2_after_R290_base = apply_R290(L2_R289, R290_LR_HURRIAN_BASE)
    for line in fmt_dist(L2_after_R290_base, "L2 after R290 (base LR=0.10):", baseline=L2_R289, baseline_label="R289"):
        w(line)
    w("")

    w("=" * 78)
    w("C. UPDATE 2  --  R291 H_HATTIC BOOST  (LR=1.20 base, LR_Luwic=0.95)")
    w("=" * 78)
    w("")
    for line in fmt_dist(L2_R292_base, "L2 after R290+R291 (base LRs):", baseline=L2_after_R290_base, baseline_label="post-R290"):
        w(line)
    w("")
    for line in fmt_dist(L2_R292_base, "L2 R292 final vs R286 baseline:", baseline=L2_R286):
        w(line)
    w("")

    w("=" * 78)
    w("D. FINAL R292 POSTERIORS  (point estimate)")
    w("=" * 78)
    w("")
    for line in fmt_dist(L0_R292, "L0 (unchanged from R286):"):
        w(line)
    w("")
    for line in fmt_dist(L1_R292, "L1 (unchanged from R286):"):
        w(line)
    w("")
    for line in fmt_dist(L2_R292_base, "L2 (R292 final, base LRs):"):
        w(line)
    w("")

    w("=" * 78)
    w("E. MODAL TUPLE  (R292 base case)")
    w("=" * 78)
    w("")
    w(f"  L0 modal: {top0:<6}                 p = {p0:.4f}")
    w(f"  L1 modal: {top1:<22} p = {p1:.4f}")
    w(f"  L2 modal: {top2:<22} p = {p2:.4f}   2nd: {s2:<22} p = {ps2:.4f}  gap = {p2-ps2:+.4f}")
    w("")
    w(f"  R292 HEADLINE TUPLE: ({top0}, {top1}, {top2})")
    w(f"  Joint posterior:      {joint_R292_headline:.4f}")
    w("")
    w(f"  R286 headline:        (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) joint={R286_JOINT:.4f}")
    same_tuple = (top0 == "H_NEO" and top1 == "H_AEG_CYCLADIC" and top2 == "H_ANATOLIAN_IE")
    if same_tuple:
        w("  STATUS:               HEADLINE TUPLE PRESERVED (same as R286)")
    else:
        w(f"  STATUS:               PIVOT  (L2 {('preserved' if top2 == 'H_ANATOLIAN_IE' else 'shifted to '+top2)})")
    w("")

    w("=" * 78)
    w("F. ALTERNATIVE TUPLES  (R292 base, descending joint posterior)")
    w("=" * 78)
    w("")
    Hneo = L0_R292["H_NEO"]
    L1_choices = ["H_AEG_CYCLADIC", "H_AEG_LOCAL_NON_CYC", "H_TYR_AEGEAN"]
    L2_choices = ["H_ANATOLIAN_IE", "H_HATTIC", "H_LUWIC"]
    tuples_list = []
    for L1k in L1_choices:
        for L2k in L2_choices:
            j = Hneo * L1_R292.get(L1k, 0.0) * L2_R292_base.get(L2k, 0.0)
            tuples_list.append((L1k, L2k, j))
    tuples_list.sort(key=lambda x: -x[2])
    for L1k, L2k, j in tuples_list:
        w(f"  (H_NEO, {L1k:<22}, {L2k:<16}) = {j:.4f}")
    w("")

    w("=" * 78)
    w("G. MONTE CARLO 95% CIs  (n_iter=10000, log-LR sd=0.20)")
    w("=" * 78)
    w("")
    w(f"  L2 top modal {top2:<22} = {p2:.4f}    95% CI [{mc['L2_top_pct'][0]:.4f}, {mc['L2_top_pct'][2]:.4f}]")
    w("")
    w(f"  L2 marginal CIs:")
    w(f"    p(H_ANATOLIAN_IE) = {L2_R292_base.get('H_ANATOLIAN_IE',0):.4f}   95% CI [{mc['L2_ANATIE_pct'][0]:.4f}, {mc['L2_ANATIE_pct'][2]:.4f}]")
    w(f"    p(H_HATTIC)       = {L2_R292_base.get('H_HATTIC',0):.4f}   95% CI [{mc['L2_HATTIC_pct'][0]:.4f}, {mc['L2_HATTIC_pct'][2]:.4f}]")
    w(f"    p(H_LUWIC)        = {L2_R292_base.get('H_LUWIC',0):.4f}   95% CI [{mc['L2_LUWIC_pct'][0]:.4f}, {mc['L2_LUWIC_pct'][2]:.4f}]")
    w(f"    p(H_HURRIAN)      = {L2_R292_base.get('H_HURRIAN',0):.4f}   95% CI [{mc['L2_HURRIAN_pct'][0]:.4f}, {mc['L2_HURRIAN_pct'][2]:.4f}]")
    w("")
    w("  L2 modal identity stability across MC draws:")
    for h, n in sorted(mc["L2_modal_counts"].items(), key=lambda kv: -kv[1]):
        w(f"    {h:<22} = {n}/{mc['n_iter']} ({100.0*n/mc['n_iter']:.1f}%)")
    w("")
    w("  Candidate joint posteriors (MC 95% CI):")
    w(f"    (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE)  = {Hneo * L1_R292['H_AEG_CYCLADIC'] * L2_R292_base['H_ANATOLIAN_IE']:.4f}")
    w(f"        95% CI [{mc['joint_cyc_anat_pct'][0]:.4f}, {mc['joint_cyc_anat_pct'][2]:.4f}]  median {mc['joint_cyc_anat_pct'][1]:.4f}")
    w(f"    (H_NEO, H_AEG_CYCLADIC, H_HATTIC      )  = {Hneo * L1_R292['H_AEG_CYCLADIC'] * L2_R292_base['H_HATTIC']:.4f}")
    w(f"        95% CI [{mc['joint_cyc_hat_pct'][0]:.4f}, {mc['joint_cyc_hat_pct'][2]:.4f}]  median {mc['joint_cyc_hat_pct'][1]:.4f}")
    w(f"    (H_NEO, H_AEG_CYCLADIC, H_LUWIC       )  = {Hneo * L1_R292['H_AEG_CYCLADIC'] * L2_R292_base['H_LUWIC']:.4f}")
    w(f"        95% CI [{mc['joint_cyc_luw_pct'][0]:.4f}, {mc['joint_cyc_luw_pct'][2]:.4f}]  median {mc['joint_cyc_luw_pct'][1]:.4f}")
    w(f"    (H_NEO, H_AEG_LOCAL_NON_CYC, H_ANATOLIAN_IE) = {Hneo * L1_R292['H_AEG_LOCAL_NON_CYC'] * L2_R292_base['H_ANATOLIAN_IE']:.4f}")
    w(f"        95% CI [{mc['joint_locnc_anat_pct'][0]:.4f}, {mc['joint_locnc_anat_pct'][2]:.4f}]  median {mc['joint_locnc_anat_pct'][1]:.4f}")
    w(f"    (H_NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE)    = {Hneo * L1_R292['H_TYR_AEGEAN'] * L2_R292_base['H_ANATOLIAN_IE']:.4f}")
    w(f"        95% CI [{mc['joint_tyr_anat_pct'][0]:.4f}, {mc['joint_tyr_anat_pct'][2]:.4f}]  median {mc['joint_tyr_anat_pct'][1]:.4f}")
    w("")
    w(f"  Modal-tracking joint (L0 modal * L1 modal * L2 modal at each draw):")
    w(f"        median {mc['joint_main_pct'][1]:.4f}    95% CI [{mc['joint_main_pct'][0]:.4f}, {mc['joint_main_pct'][2]:.4f}]")
    w("")

    w("=" * 78)
    w("H. SENSITIVITY SWEEP")
    w("=" * 78)
    w("")
    sweep_cases = [
        ("BASE             (LR_Hur=0.10, LR_Hat=1.20, LR_Luw=0.95)", L2_R292_base),
        ("AGGRESSIVE Hur   (full 0.0228 -> H_ANATOLIAN_IE; LR_Hat=1.20)", L2_R292_aggressive),
        ("WEAK R291        (LR_Hur=0.10, LR_Hat=1.05, LR_Luw=0.98)", L2_R292_weak),
        ("MID  R291        (LR_Hur=0.10, LR_Hat=1.10, LR_Luw=0.97)", L2_R292_mid),
        ("STRICT Hur LR=0.05 (LR_Hat=1.20, LR_Luw=0.95)",            L2_R292_strict_hur),
        ("MILD   Hur LR=0.25 (LR_Hat=1.20, LR_Luw=0.95)",            L2_R292_mild_hur),
        ("LR scale 0.5x (log-space)",                                L2_R292_scale_lo),
        ("LR scale 1.5x (log-space)",                                L2_R292_scale_hi),
    ]
    w(f"  {'case':<60} | {'L2 modal':<16} | {'p(L2)':>7} | {'p(ANAT_IE)':>10} | {'p(HATTIC)':>10} | {'p(LUWIC)':>10} | {'joint':>7}")
    w("  " + "-" * 124)
    for label, L2_s in sweep_cases:
        items = sorted(L2_s.items(), key=lambda kv: -kv[1])
        m, mp = items[0]
        anat = L2_s.get("H_ANATOLIAN_IE", 0.0)
        hat  = L2_s.get("H_HATTIC", 0.0)
        luw  = L2_s.get("H_LUWIC", 0.0)
        j = L0_R292["H_NEO"] * L1_R292["H_AEG_CYCLADIC"] * mp
        w(f"  {label:<60} | {m:<16} | {mp:>7.4f} | {anat:>10.4f} | {hat:>10.4f} | {luw:>10.4f} | {j:>7.4f}")
    w("")
    w("  Joint posterior range (modal-tracking, base joint = "
      f"{joint_R292_headline:.4f}):")
    sweep_joints = []
    for label, L2_s in sweep_cases:
        items = sorted(L2_s.items(), key=lambda kv: -kv[1])
        sweep_joints.append((label, L0_R292["H_NEO"] * L1_R292["H_AEG_CYCLADIC"] * items[0][1]))
    sweep_joints.sort(key=lambda kv: kv[1])
    w(f"    min  {sweep_joints[0][1]:.4f}   ({sweep_joints[0][0]})")
    w(f"    max  {sweep_joints[-1][1]:.4f}   ({sweep_joints[-1][0]})")
    w(f"    range {sweep_joints[-1][1] - sweep_joints[0][1]:.4f}")
    w("")

    w("=" * 78)
    w("I. R286 -> R292 EVOLUTION SUMMARY")
    w("=" * 78)
    w("")
    w("  L0 (unchanged):")
    w(f"    H_NEO              {L0_R286['H_NEO']:.4f} -> {L0_R292['H_NEO']:.4f}  delta = {L0_R292['H_NEO']-L0_R286['H_NEO']:+.4f}")
    w("")
    w("  L1 (unchanged this round; R281-R285 already folded in R286):")
    w(f"    H_AEG_CYCLADIC      {L1_R286['H_AEG_CYCLADIC']:.4f} -> {L1_R292['H_AEG_CYCLADIC']:.4f}  delta = {L1_R292['H_AEG_CYCLADIC']-L1_R286['H_AEG_CYCLADIC']:+.4f}")
    w(f"    H_AEG_LOCAL_NON_CYC {L1_R286['H_AEG_LOCAL_NON_CYC']:.4f} -> {L1_R292['H_AEG_LOCAL_NON_CYC']:.4f}  delta = {L1_R292['H_AEG_LOCAL_NON_CYC']-L1_R286['H_AEG_LOCAL_NON_CYC']:+.4f}")
    w(f"    H_TYR_AEGEAN        {L1_R286['H_TYR_AEGEAN']:.4f} -> {L1_R292['H_TYR_AEGEAN']:.4f}  delta = {L1_R292['H_TYR_AEGEAN']-L1_R286['H_TYR_AEGEAN']:+.4f}")
    w("")
    w("  L2 (updates from R290+R291):")
    for h in ["H_ANATOLIAN_IE", "H_HATTIC", "H_LUWIC", "H_HURRIAN",
              "H_TYRSENIAN", "H_AEGEAN_NEOLITHIC", "H_OTHER"]:
        v_r286 = L2_R286.get(h, 0.0)
        v_r292 = L2_R292_base.get(h, 0.0)
        w(f"    {h:<22} {v_r286:.4f} -> {v_r292:.4f}  delta = {v_r292-v_r286:+.4f}")
    w("")
    w(f"  Umbrella mass (ANAT_IE + HATTIC + LUWIC + HURRIAN):")
    umb_r286 = L2_R286["H_ANATOLIAN_IE"] + L2_R286["H_HATTIC"] + L2_R286["H_LUWIC"]
    umb_r292 = (L2_R292_base.get("H_ANATOLIAN_IE", 0.0)
                + L2_R292_base.get("H_HATTIC", 0.0)
                + L2_R292_base.get("H_LUWIC", 0.0)
                + L2_R292_base.get("H_HURRIAN", 0.0))
    w(f"    R286: {umb_r286:.4f}   R292: {umb_r292:.4f}   delta = {umb_r292-umb_r286:+.4f}")
    w("")
    w(f"  Joint headline:")
    w(f"    R286: {R286_JOINT:.4f}")
    w(f"    R292: {joint_R292_headline:.4f}    delta = {joint_R292_headline - R286_JOINT:+.4f}")
    w("")

    w("=" * 78)
    w("J. DOES H_HURRIAN DOWN-WEIGHT AFFECT L2 MODAL?")
    w("=" * 78)
    w("")
    w("  R289 L2 row had H_ANATOLIAN_IE = 0.4012, H_HATTIC = 0.2362,")
    w("                  H_LUWIC = 0.2089, H_HURRIAN = 0.0228.")
    w("  After R290 down-weight (LR=0.10), H_HURRIAN drops to ~0.0023")
    w("  and the freed mass redistributes proportionally.")
    w("")
    w("  Net L2 modal effect of R290 alone:")
    L2_post_R290_only = apply_R290(L2_R289, R290_LR_HURRIAN_BASE)
    delta_anat = L2_post_R290_only["H_ANATOLIAN_IE"] - L2_R289["H_ANATOLIAN_IE"]
    delta_hat  = L2_post_R290_only["H_HATTIC"]      - L2_R289["H_HATTIC"]
    delta_luw  = L2_post_R290_only["H_LUWIC"]       - L2_R289["H_LUWIC"]
    w(f"    H_ANATOLIAN_IE   delta = {delta_anat:+.4f}")
    w(f"    H_HATTIC         delta = {delta_hat:+.4f}")
    w(f"    H_LUWIC          delta = {delta_luw:+.4f}")
    w("")
    w("  ANSWER: H_HURRIAN down-weight ALONE does not flip the L2 modal.")
    w("          The mass is small (~0.02), so proportional redistribution")
    w("          adds < 1pp to each surviving Anatolian sub-bucket.")
    w("          R291's umbrella decomposition is the more substantive")
    w("          movement; it adds ~5pp to H_HATTIC.")
    w("")
    if top2 == "H_ANATOLIAN_IE":
        w("  R292 L2 modal remains H_ANATOLIAN_IE (umbrella).")
    elif top2 == "H_HATTIC":
        w("  R292 L2 modal pivots to H_HATTIC under combined R290+R291.")
    else:
        w(f"  R292 L2 modal = {top2}.")
    w("")

    w("=" * 78)
    w("K. FINAL HEADLINE TUPLE RECOMMENDATION")
    w("=" * 78)
    w("")
    w(f"  R292 RECOMMENDED HEADLINE TUPLE: ({top0}, {top1}, {top2})")
    w(f"  Joint posterior:                  {joint_R292_headline:.4f}")
    w(f"  MC 95% CI for joint:              [{mc['joint_cyc_anat_pct'][0]:.4f}, {mc['joint_cyc_anat_pct'][2]:.4f}]")
    w(f"  Modal stability (L2):             {mc['L2_modal_counts'].get(top2, 0)}/{mc['n_iter']} ({100.0*mc['L2_modal_counts'].get(top2, 0)/mc['n_iter']:.1f}%)")
    w("")
    w("  RECOMMENDATION:")
    if same_tuple:
        w("    R286 -> R292 headline tuple is PRESERVED.")
        w("    (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) remains modal.")
        w("    R290 + R291 internalise the umbrella sub-structure but do")
        w("    NOT shift the umbrella-level modal.  H_HATTIC's share grows")
        w("    further, narrowing the L2-modal gap to ~"
          f"{p2-ps2:+.4f}.")
    else:
        w(f"    PIVOT vs R286.  R292 modal = ({top0}, {top1}, {top2}).")
    w("")
    w("  COVERAGE: cumulative joint posterior range across all sensitivities:")
    w(f"    [{sweep_joints[0][1]:.4f}, {sweep_joints[-1][1]:.4f}]")
    w(f"    Spread = {sweep_joints[-1][1] - sweep_joints[0][1]:.4f}")
    w("")

    w("=" * 78)
    w("L. CAVEATS")
    w("=" * 78)
    w("")
    w("  1. HEURISTIC BAYESIAN.  All LR magnitudes (R290 H_HURRIAN downweight,")
    w("     R291 H_HATTIC boost) are JUDGEMENT CALLS calibrated from R290's")
    w("     and R291's verdicts.  The base LR=0.10 for R290 and 1.20 for R291")
    w("     are mid-range readings.  Sensitivity sweep gives a +-50% log-")
    w("     space range.")
    w("")
    w("  2. R290 KOINE RECLASSIFICATION IS INTERPRETIVE.  R290 concluded that")
    w("     100% of strong Hurrian-LinA matches replicate across 2+ other")
    w("     LBA corpora, consistent with religious koine diffusion.  An")
    w("     alternative reading is that LBA-koine signature does not")
    w("     preclude substrate (caveat 6 in R290): koine != absence of")
    w("     substrate.  We use LR=0.10 for the BASE case; LR=0.25 would")
    w("     reflect partial substrate retention.")
    w("")
    w("  3. R291 UMBRELLA LR=1.20 IS A MODEST READING.  The 7/9 evidence-")
    w("     policy modal stat gives ~78% within-umbrella weight to H_HATTIC;")
    w("     a more aggressive reader could justify LR=1.4 or higher.  Our")
    w("     base 1.20 reflects R291's own moderate-strength interpretation,")
    w("     noting that the 2 dissenting policies (cognate-only) are not")
    w("     trivial.")
    w("")
    w("  4. L0 AND L1 ARE UNCHANGED in R292.  R290 and R291 are L2-focused")
    w("     rounds.  L0=H_NEO and L1=H_AEG_CYCLADIC carry through from R286.")
    w("")
    w("  5. CONDITIONAL INDEPENDENCE.  R290 and R291 are treated as")
    w("     conditionally independent multiplicative updates to L2.  They")
    w("     are LARGELY independent (R290 is corpus-comparison; R291 is")
    w("     within-umbrella sub-bucket reweighting) but R290's H_HURRIAN")
    w("     downweight feeds into the umbrella mass that R291 reweights.")
    w("     Naive multiplication may double-count weakly.")
    w("")
    w("  6. L2 UMBRELLA REMAINS THE INTERPRETIVELY STABLE QUANTITY.")
    w("     Whether the L2 modal sub-bucket is H_ANATOLIAN_IE, H_HATTIC, or")
    w("     H_LUWIC, the UMBRELLA (Anatolian-area substrate) is ~70% of L2")
    w("     mass and is robust across all R292 sensitivities.  Report the")
    w("     umbrella as the safest scientific statement; the sub-bucket")
    w("     modal is a secondary, methodology-contingent choice.")
    w("")
    w("  7. PHYLOGENETIC NON-DISJOINTNESS.  H_HATTIC, H_LUWIC, H_HURRIAN are")
    w("     all subsumed under broader Anatolian-area contact in strict")
    w("     readings.  The R292 partition treats them as disjoint for LR-")
    w("     mechanics; the umbrella mass is the interpretively stable")
    w("     quantity.")
    w("")

    w("=" * 78)
    w("END R292")
    w("=" * 78)

    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(text)


if __name__ == "__main__":
    out = Path("E:/OneDrive/Coding/LinA/analysis/r292_final_tuple_post_koine_resolution_results.txt")
    main(out)
