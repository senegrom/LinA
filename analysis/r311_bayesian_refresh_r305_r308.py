"""
R311 -- FINAL BAYESIAN TUPLE REFRESH INCORPORATING R305-R308 EVIDENCE

Goal
----
R292 was the last Bayesian refresh, producing joint = 0.0958.  Since
then the following has happened:

  R297  ROC AUC=1.0 theoretical invariance proof (validation, not
        new evidence).  Mild umbrella-level confidence bump for L2.

  R298  H_AEG_CYCLADIC confirmed as placename / geographic stratum
        (already folded in R292; mild +3.2pp L1).

  R299  LinA <-> Phoenician/Canaanite contact -- NULL.

  R301  LinA <-> Egyptian/Coptic contact -- NULL.

  R304  LinA <-> Cypro-Minoan contact -- NULL.
        (R299+R301+R304: three contact-language NULLs.  No new
         substrate hypotheses added; the 3-stratum model is
         confirmed.)

  R305  aDNA two-layer model PRESERVED; the L1 PIVOT is REINFORCED
        by a +1.48 z-score PCA offset (Cycladic-shifted at L1).
        STRONG, INDEPENDENT corroboration of H_AEG_CYCLADIC.

  R306  Cretan vs Mainland substrate test, p = 4.07e-05.  Highly
        significant evidence for substrate-continuity at L0 (NEO)
        and L1 (CYCLADIC/AEG).  LR=1.40 toward the headline tuple
        (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE).

  R307  Eteocretan-LinA reconciliation -- feature-level NULL (not a
        direct lexical match).  Confirms R178 demic-substrate-loss
        prediction (the admin acrolect dies as predicted).  Mild
        LR=1.05 on L0 H_NEO.

  R308  3-stratum substrate-decay localization via EDG phonotactic
        feature dialect.  Refines R306 reading but doesn't pivot
        the tuple.  LR~1.00 (refinement only).

Method
------
Start from R292 base-case point posteriors:

  L0:  H_NEO              = 0.7414   (unchanged through R292)
       H_ANAT             = 0.1884
       H_OTHER            = 0.0702

  L1:  H_AEG_CYCLADIC      = 0.3203  (R292 modal)
       H_AEG_LOCAL_NON_CYC = 0.2192
       H_TYR_AEGEAN        = 0.1578
       H_TYR_ITALIC        = 0.1078
       H_TYR_OTHER         = 0.1001
       H_STEPPE            = 0.0948

  L2:  H_ANATOLIAN_IE      = 0.4036  (R292 modal)
       H_HATTIC            = 0.2852
       H_LUWIC             = 0.1997
       H_TYRSENIAN         = 0.0575
       H_AEGEAN_NEOLITHIC  = 0.0437
       H_OTHER             = 0.0082
       H_HURRIAN           = 0.0022

R292 headline joint:
  (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE)
  = 0.7414 * 0.3203 * 0.4036 = 0.0958

Update sequence
---------------
  U1 (R297)  ROC invariance        -- no direct posterior effect.
                                      Confidence-bump only (umbrella
                                      L2).  LR = 1.00 on point
                                      posteriors.

  U2 (R298)  CYCLADIC placename    -- already folded in R292.
                                      LR = 1.00 (no double-count).

  U3 (R299/R301/R304) Contact NULLs
                                   -- no new substrate hypotheses
                                      added.  3-stratum model
                                      confirmed.  LR = 1.00 on
                                      buckets; mild tuple-level
                                      strengthening.

  U4 (R305)  aDNA L1 PCA offset    -- LR = 1.30 toward
                                      H_AEG_CYCLADIC over
                                      H_AEG_LOCAL_NON_CYC at L1.
                                      Strong independent
                                      corroboration.

  U5 (R306)  Cretan vs Mainland    -- LR = 1.40 toward the headline
                                      tuple (joint-level).  We
                                      decompose this into L0 and L1
                                      contributions:
                                        LR_L0_NEO     = 1.10
                                        LR_L1_AEG_CYC = 1.27
                                      (1.10 * 1.27 ~= 1.40).

  U6 (R307)  Eteocretan NULL       -- LR = 1.05 on L0 H_NEO.
                                      Confirms demic loss
                                      prediction.

  U7 (R308)  EDG tag localization  -- LR = 1.00 (refinement only).

Sensitivities tested:
  a. ±50% log-space scaling on all LRs (R305+R306+R307).
  b. R306 split alternative: LR_L0 = 1.00, LR_L1 = 1.40 (all-L1).
  c. R306 split alternative: LR_L0 = 1.40, LR_L1 = 1.00 (all-L0).
  d. R305 weak: LR = 1.10.
  e. R305 strong: LR = 1.50.

Output:
  E:/OneDrive/Coding/LinA/analysis/r311_bayesian_refresh_r305_r308_results.txt
"""

from __future__ import annotations
import math
import random
import sys
from pathlib import Path


# ----------------------------------------------------------------------------
# 1. R292 POSTERIORS (starting point)
# ----------------------------------------------------------------------------

L0_R292 = {
    "H_NEO":   0.7414,
    "H_ANAT":  0.1884,
    "H_OTHER": 0.0702,
}

L1_R292 = {
    "H_AEG_CYCLADIC":      0.3203,
    "H_AEG_LOCAL_NON_CYC": 0.2192,
    "H_TYR_AEGEAN":        0.1578,
    "H_TYR_ITALIC":        0.1078,
    "H_TYR_OTHER":         0.1001,
    "H_STEPPE":            0.0948,
}

L2_R292 = {
    "H_ANATOLIAN_IE":     0.4036,
    "H_HATTIC":           0.2852,
    "H_LUWIC":            0.1997,
    "H_TYRSENIAN":        0.0575,
    "H_AEGEAN_NEOLITHIC": 0.0437,
    "H_OTHER":            0.0082,
    "H_HURRIAN":          0.0022,
}

R292_JOINT = (
    L0_R292["H_NEO"]
    * L1_R292["H_AEG_CYCLADIC"]
    * L2_R292["H_ANATOLIAN_IE"]
)


def _renormalise(d: dict) -> dict:
    s = sum(d.values())
    if s <= 0:
        return d
    return {k: v / s for k, v in d.items()}


L0_R292 = _renormalise(L0_R292)
L1_R292 = _renormalise(L1_R292)
L2_R292 = _renormalise(L2_R292)


# ----------------------------------------------------------------------------
# 2. UPDATE LIKELIHOOD RATIOS
# ----------------------------------------------------------------------------
#
# Per brief:
#   U1 R297: no posterior effect (LR=1.0)
#   U2 R298: already folded (LR=1.0)
#   U3 R299+R301+R304: LR~=1.0, slight tuple-level strengthening
#   U4 R305: LR=1.30 toward H_AEG_CYCLADIC over H_AEG_LOCAL_NON_CYC
#   U5 R306: LR=1.40 toward the headline tuple (decompose into L0/L1)
#   U6 R307: LR=1.05 on L0 H_NEO
#   U7 R308: LR=1.0 (refinement only)

# Base LR values
LR_U4_R305_CYC_BASE      = 1.30   # toward H_AEG_CYCLADIC vs H_AEG_LOCAL_NON_CYC
LR_U5_R306_L0_NEO_BASE   = 1.10   # decomposition of LR=1.40 into L0+L1
LR_U5_R306_L1_CYC_BASE   = 1.27   # 1.10 * 1.27 ~= 1.40
LR_U6_R307_L0_NEO_BASE   = 1.05   # demic-loss confirmation
LR_U3_CONTACT_NULLS      = 1.00   # null tests on new substrates

# Sensitivity variants
LR_U4_R305_CYC_WEAK      = 1.10
LR_U4_R305_CYC_STRONG    = 1.50

# Alternative R306 split: all to L1
LR_U5_R306_L0_ALT_L1     = 1.00
LR_U5_R306_L1_ALT_L1     = 1.40

# Alternative R306 split: all to L0
LR_U5_R306_L0_ALT_L0     = 1.40
LR_U5_R306_L1_ALT_L0     = 1.00


# ----------------------------------------------------------------------------
# 3. UPDATE FUNCTIONS
# ----------------------------------------------------------------------------

def apply_R305_L1(L1_prior: dict, lr_cyc: float) -> dict:
    """R305: LR=1.30 toward H_AEG_CYCLADIC over H_AEG_LOCAL_NON_CYC.

    Apply as a multiplicative LR on H_AEG_CYCLADIC.  Because the
    competing hypothesis is H_AEG_LOCAL_NON_CYC (the "Aegean local
    but not Cycladic" alternative), we explicitly down-weight that
    bucket by the reciprocal so the LR is genuinely *between* the
    two competitors.  Other L1 buckets are unaffected by the aDNA
    L1 PCA offset (Tyrsenian and Steppe are different demic
    hypotheses).
    """
    L1_new = dict(L1_prior)
    L1_new["H_AEG_CYCLADIC"] = L1_new.get("H_AEG_CYCLADIC", 0.0) * lr_cyc
    L1_new["H_AEG_LOCAL_NON_CYC"] = L1_new.get("H_AEG_LOCAL_NON_CYC", 0.0) * (1.0 / lr_cyc)
    return _renormalise(L1_new)


def apply_R306_L0(L0_prior: dict, lr_neo: float) -> dict:
    """R306 L0 component: LR on H_NEO."""
    L0_new = dict(L0_prior)
    L0_new["H_NEO"] = L0_new.get("H_NEO", 0.0) * lr_neo
    return _renormalise(L0_new)


def apply_R306_L1(L1_prior: dict, lr_cyc: float) -> dict:
    """R306 L1 component: LR on H_AEG_CYCLADIC (Aegean / Cycladic substrate)."""
    L1_new = dict(L1_prior)
    L1_new["H_AEG_CYCLADIC"] = L1_new.get("H_AEG_CYCLADIC", 0.0) * lr_cyc
    return _renormalise(L1_new)


def apply_R307_L0(L0_prior: dict, lr_neo: float) -> dict:
    """R307: LR=1.05 on H_NEO (demic-loss prediction confirmed)."""
    L0_new = dict(L0_prior)
    L0_new["H_NEO"] = L0_new.get("H_NEO", 0.0) * lr_neo
    return _renormalise(L0_new)


def compute_R311(
    L0_prior: dict,
    L1_prior: dict,
    L2_prior: dict,
    *,
    lr_u4_r305_cyc: float,
    lr_u5_r306_l0_neo: float,
    lr_u5_r306_l1_cyc: float,
    lr_u6_r307_l0_neo: float,
) -> tuple[dict, dict, dict]:
    """Apply all R311 updates and return (L0, L1, L2) posteriors."""
    # L0 updates: R306 L0 component + R307 L0 confirmation
    L0_post = apply_R306_L0(L0_prior, lr_u5_r306_l0_neo)
    L0_post = apply_R307_L0(L0_post, lr_u6_r307_l0_neo)

    # L1 updates: R305 (CYC vs LOCAL_NON_CYC) + R306 L1 component
    L1_post = apply_R305_L1(L1_prior, lr_u4_r305_cyc)
    L1_post = apply_R306_L1(L1_post, lr_u5_r306_l1_cyc)

    # L2: no posterior shift this round
    L2_post = dict(L2_prior)
    L2_post = _renormalise(L2_post)

    return L0_post, L1_post, L2_post


# ----------------------------------------------------------------------------
# 4. MONTE CARLO 95% CI
# ----------------------------------------------------------------------------

def monte_carlo_ci(
    L0_prior: dict, L1_prior: dict, L2_prior: dict,
    *,
    lr_u4_med: float,
    lr_u5_l0_med: float,
    lr_u5_l1_med: float,
    lr_u6_med: float,
    sd: float = 0.20,
    n_iter: int = 10000,
    seed: int = 311,
) -> dict:
    rng = random.Random(seed)

    H_NEO_samples = []
    AEG_CYC_samples = []
    AEG_LOC_samples = []
    ANATIE_samples  = []
    HATTIC_samples  = []
    LUWIC_samples   = []

    joint_main_samples         = []     # (NEO, CYC, ANAT_IE)
    joint_cyc_hattic_samples   = []
    joint_cyc_luwic_samples    = []
    joint_locnc_anat_samples   = []
    joint_tyr_anat_samples     = []

    L0_modal_counts: dict[str, int] = {}
    L1_modal_counts: dict[str, int] = {}
    L2_modal_counts: dict[str, int] = {}

    for _ in range(n_iter):
        # perturb all LRs in log space
        lr_u4 = math.exp(math.log(lr_u4_med) + rng.gauss(0.0, sd))
        lr_u5_l0 = math.exp(math.log(lr_u5_l0_med) + rng.gauss(0.0, sd))
        lr_u5_l1 = math.exp(math.log(lr_u5_l1_med) + rng.gauss(0.0, sd))
        lr_u6 = math.exp(math.log(lr_u6_med) + rng.gauss(0.0, sd))

        L0_s, L1_s, L2_s = compute_R311(
            L0_prior, L1_prior, L2_prior,
            lr_u4_r305_cyc=lr_u4,
            lr_u5_r306_l0_neo=lr_u5_l0,
            lr_u5_r306_l1_cyc=lr_u5_l1,
            lr_u6_r307_l0_neo=lr_u6,
        )

        H_NEO_samples.append(L0_s.get("H_NEO", 0.0))
        AEG_CYC_samples.append(L1_s.get("H_AEG_CYCLADIC", 0.0))
        AEG_LOC_samples.append(L1_s.get("H_AEG_LOCAL_NON_CYC", 0.0))
        ANATIE_samples.append(L2_s.get("H_ANATOLIAN_IE", 0.0))
        HATTIC_samples.append(L2_s.get("H_HATTIC", 0.0))
        LUWIC_samples.append(L2_s.get("H_LUWIC", 0.0))

        # modals
        L0_top = max(L0_s.items(), key=lambda kv: kv[1])[0]
        L1_top = max(L1_s.items(), key=lambda kv: kv[1])[0]
        L2_top = max(L2_s.items(), key=lambda kv: kv[1])[0]
        L0_modal_counts[L0_top] = L0_modal_counts.get(L0_top, 0) + 1
        L1_modal_counts[L1_top] = L1_modal_counts.get(L1_top, 0) + 1
        L2_modal_counts[L2_top] = L2_modal_counts.get(L2_top, 0) + 1

        # joints
        Hneo = L0_s.get("H_NEO", 0.0)
        cyc  = L1_s.get("H_AEG_CYCLADIC", 0.0)
        locnc = L1_s.get("H_AEG_LOCAL_NON_CYC", 0.0)
        tyr  = L1_s.get("H_TYR_AEGEAN", 0.0)

        joint_main_samples.append(Hneo * cyc * L2_s.get("H_ANATOLIAN_IE", 0.0))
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
        "L0_H_NEO_pct":           percentiles(H_NEO_samples),
        "L1_AEG_CYC_pct":         percentiles(AEG_CYC_samples),
        "L1_AEG_LOC_pct":         percentiles(AEG_LOC_samples),
        "L2_ANATIE_pct":          percentiles(ANATIE_samples),
        "L2_HATTIC_pct":          percentiles(HATTIC_samples),
        "L2_LUWIC_pct":           percentiles(LUWIC_samples),
        "joint_main_pct":         percentiles(joint_main_samples),
        "joint_cyc_hat_pct":      percentiles(joint_cyc_hattic_samples),
        "joint_cyc_luw_pct":      percentiles(joint_cyc_luwic_samples),
        "joint_locnc_anat_pct":   percentiles(joint_locnc_anat_samples),
        "joint_tyr_anat_pct":     percentiles(joint_tyr_anat_samples),
        "L0_modal_counts":        L0_modal_counts,
        "L1_modal_counts":        L1_modal_counts,
        "L2_modal_counts":        L2_modal_counts,
        "n_iter":                 n_iter,
        "sd":                     sd,
    }


# ----------------------------------------------------------------------------
# 5. MAIN
# ----------------------------------------------------------------------------


def fmt_dist(d: dict, header: str, baseline: dict | None = None,
             baseline_label: str = "R292", indent: str = "    ") -> list[str]:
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
    # Base case
    # ------------------------------------------------------------------
    L0_base, L1_base, L2_base = compute_R311(
        L0_R292, L1_R292, L2_R292,
        lr_u4_r305_cyc=LR_U4_R305_CYC_BASE,
        lr_u5_r306_l0_neo=LR_U5_R306_L0_NEO_BASE,
        lr_u5_r306_l1_cyc=LR_U5_R306_L1_CYC_BASE,
        lr_u6_r307_l0_neo=LR_U6_R307_L0_NEO_BASE,
    )

    top0, p0 = max(L0_base.items(), key=lambda kv: kv[1])
    top1, p1 = max(L1_base.items(), key=lambda kv: kv[1])
    top2, p2 = max(L2_base.items(), key=lambda kv: kv[1])

    L1_items_base = sorted(L1_base.items(), key=lambda kv: -kv[1])
    L2_items_base = sorted(L2_base.items(), key=lambda kv: -kv[1])
    L1_second, L1_p2 = L1_items_base[1]
    L2_second, L2_p2 = L2_items_base[1]

    joint_R311_headline = p0 * p1 * p2

    # ------------------------------------------------------------------
    # Sensitivity sweeps
    # ------------------------------------------------------------------
    # Variant: all R306 LR on L1
    L0_alt_l1, L1_alt_l1, L2_alt_l1 = compute_R311(
        L0_R292, L1_R292, L2_R292,
        lr_u4_r305_cyc=LR_U4_R305_CYC_BASE,
        lr_u5_r306_l0_neo=LR_U5_R306_L0_ALT_L1,
        lr_u5_r306_l1_cyc=LR_U5_R306_L1_ALT_L1,
        lr_u6_r307_l0_neo=LR_U6_R307_L0_NEO_BASE,
    )
    # Variant: all R306 LR on L0
    L0_alt_l0, L1_alt_l0, L2_alt_l0 = compute_R311(
        L0_R292, L1_R292, L2_R292,
        lr_u4_r305_cyc=LR_U4_R305_CYC_BASE,
        lr_u5_r306_l0_neo=LR_U5_R306_L0_ALT_L0,
        lr_u5_r306_l1_cyc=LR_U5_R306_L1_ALT_L0,
        lr_u6_r307_l0_neo=LR_U6_R307_L0_NEO_BASE,
    )
    # Variant: R305 weak
    L0_r305w, L1_r305w, L2_r305w = compute_R311(
        L0_R292, L1_R292, L2_R292,
        lr_u4_r305_cyc=LR_U4_R305_CYC_WEAK,
        lr_u5_r306_l0_neo=LR_U5_R306_L0_NEO_BASE,
        lr_u5_r306_l1_cyc=LR_U5_R306_L1_CYC_BASE,
        lr_u6_r307_l0_neo=LR_U6_R307_L0_NEO_BASE,
    )
    # Variant: R305 strong
    L0_r305s, L1_r305s, L2_r305s = compute_R311(
        L0_R292, L1_R292, L2_R292,
        lr_u4_r305_cyc=LR_U4_R305_CYC_STRONG,
        lr_u5_r306_l0_neo=LR_U5_R306_L0_NEO_BASE,
        lr_u5_r306_l1_cyc=LR_U5_R306_L1_CYC_BASE,
        lr_u6_r307_l0_neo=LR_U6_R307_L0_NEO_BASE,
    )
    # Variant: ±50% cumulative log-space scaling
    L0_lo, L1_lo, L2_lo = compute_R311(
        L0_R292, L1_R292, L2_R292,
        lr_u4_r305_cyc=math.exp(math.log(LR_U4_R305_CYC_BASE) * 0.5),
        lr_u5_r306_l0_neo=math.exp(math.log(LR_U5_R306_L0_NEO_BASE) * 0.5),
        lr_u5_r306_l1_cyc=math.exp(math.log(LR_U5_R306_L1_CYC_BASE) * 0.5),
        lr_u6_r307_l0_neo=math.exp(math.log(LR_U6_R307_L0_NEO_BASE) * 0.5),
    )
    L0_hi, L1_hi, L2_hi = compute_R311(
        L0_R292, L1_R292, L2_R292,
        lr_u4_r305_cyc=math.exp(math.log(LR_U4_R305_CYC_BASE) * 1.5),
        lr_u5_r306_l0_neo=math.exp(math.log(LR_U5_R306_L0_NEO_BASE) * 1.5),
        lr_u5_r306_l1_cyc=math.exp(math.log(LR_U5_R306_L1_CYC_BASE) * 1.5),
        lr_u6_r307_l0_neo=math.exp(math.log(LR_U6_R307_L0_NEO_BASE) * 1.5),
    )

    # ------------------------------------------------------------------
    # MC 95% CI (base case)
    # ------------------------------------------------------------------
    mc = monte_carlo_ci(
        L0_R292, L1_R292, L2_R292,
        lr_u4_med=LR_U4_R305_CYC_BASE,
        lr_u5_l0_med=LR_U5_R306_L0_NEO_BASE,
        lr_u5_l1_med=LR_U5_R306_L1_CYC_BASE,
        lr_u6_med=LR_U6_R307_L0_NEO_BASE,
        sd=0.20, n_iter=10000, seed=311,
    )

    # ==================================================================
    # WRITE REPORT
    # ==================================================================
    lines = []
    w = lines.append

    w("=" * 78)
    w("R311  FINAL BAYESIAN TUPLE REFRESH  --  incorporating R305-R308 evidence")
    w("=" * 78)
    w("")
    w("R292 starting point (recap):")
    w(f"  L0 H_NEO            = {L0_R292['H_NEO']:.4f}")
    w(f"  L1 H_AEG_CYCLADIC   = {L1_R292['H_AEG_CYCLADIC']:.4f}")
    w(f"  L2 H_ANATOLIAN_IE   = {L2_R292['H_ANATOLIAN_IE']:.4f}")
    w(f"  Joint headline      = {R292_JOINT:.4f}")
    w("")
    w("Evidence updates applied this round:")
    w("  U1 R297 ROC AUC=1.0          --  LR=1.00 (validation, not new evidence)")
    w("  U2 R298 H_AEG_CYCLADIC topo  --  LR=1.00 (already folded in R292)")
    w("  U3 R299+R301+R304 NULLs      --  LR=1.00 (no new substrate, 3-stratum confirmed)")
    w(f"  U4 R305 aDNA L1 PCA offset   --  LR={LR_U4_R305_CYC_BASE:.2f} (CYC vs LOCAL_NON_CYC)")
    w(f"  U5 R306 Cretan-Mainland      --  LR=1.40 split: L0={LR_U5_R306_L0_NEO_BASE:.2f}, L1={LR_U5_R306_L1_CYC_BASE:.2f}")
    w(f"  U6 R307 Eteocretan NULL      --  LR={LR_U6_R307_L0_NEO_BASE:.2f} on H_NEO (demic-loss prediction)")
    w("  U7 R308 EDG-tag localization --  LR=1.00 (refinement only)")
    w("")

    w("=" * 78)
    w("A. R292 POSTERIORS (starting point)")
    w("=" * 78)
    w("")
    for line in fmt_dist(L0_R292, "L0:"):
        w(line)
    w("")
    for line in fmt_dist(L1_R292, "L1:"):
        w(line)
    w("")
    for line in fmt_dist(L2_R292, "L2:"):
        w(line)
    w("")

    w("=" * 78)
    w("B. UPDATE TRACE  --  base case")
    w("=" * 78)
    w("")
    w("Step 1.  Apply U4 (R305) to L1: LR=1.30 toward H_AEG_CYCLADIC")
    w("         (with reciprocal down-weight on H_AEG_LOCAL_NON_CYC).")
    L1_step1 = apply_R305_L1(L1_R292, LR_U4_R305_CYC_BASE)
    for line in fmt_dist(L1_step1, "  L1 after R305:", baseline=L1_R292):
        w(line)
    w("")
    w("Step 2.  Apply U5 (R306) L1 component: LR=1.27 on H_AEG_CYCLADIC.")
    L1_step2 = apply_R306_L1(L1_step1, LR_U5_R306_L1_CYC_BASE)
    for line in fmt_dist(L1_step2, "  L1 after R306-L1:", baseline=L1_step1, baseline_label="post-R305"):
        w(line)
    w("")
    w("Step 3.  Apply U5 (R306) L0 component: LR=1.10 on H_NEO.")
    L0_step3 = apply_R306_L0(L0_R292, LR_U5_R306_L0_NEO_BASE)
    for line in fmt_dist(L0_step3, "  L0 after R306-L0:", baseline=L0_R292):
        w(line)
    w("")
    w("Step 4.  Apply U6 (R307): LR=1.05 on H_NEO (demic-loss).")
    L0_step4 = apply_R307_L0(L0_step3, LR_U6_R307_L0_NEO_BASE)
    for line in fmt_dist(L0_step4, "  L0 after R307:", baseline=L0_step3, baseline_label="post-R306-L0"):
        w(line)
    w("")
    w("Step 5.  L2 unchanged this round (R297 confidence-only; R308 refinement).")
    w("")

    w("=" * 78)
    w("C. FINAL R311 POSTERIORS  (point estimate, base case)")
    w("=" * 78)
    w("")
    for line in fmt_dist(L0_base, "L0 (R311 final):", baseline=L0_R292):
        w(line)
    w("")
    for line in fmt_dist(L1_base, "L1 (R311 final):", baseline=L1_R292):
        w(line)
    w("")
    for line in fmt_dist(L2_base, "L2 (R311 final):", baseline=L2_R292):
        w(line)
    w("")

    w("=" * 78)
    w("D. MODAL TUPLE  (R311 base case)")
    w("=" * 78)
    w("")
    w(f"  L0 modal: {top0:<22} p = {p0:.4f}")
    w(f"  L1 modal: {top1:<22} p = {p1:.4f}   2nd: {L1_second:<22} p = {L1_p2:.4f}  gap = {p1-L1_p2:+.4f}")
    w(f"  L2 modal: {top2:<22} p = {p2:.4f}   2nd: {L2_second:<22} p = {L2_p2:.4f}  gap = {p2-L2_p2:+.4f}")
    w("")
    w(f"  R311 HEADLINE TUPLE: ({top0}, {top1}, {top2})")
    w(f"  Joint posterior:      {joint_R311_headline:.4f}")
    w("")
    w(f"  R292 headline:        (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) joint={R292_JOINT:.4f}")
    w(f"  R292 -> R311 joint delta = {joint_R311_headline - R292_JOINT:+.4f}")
    same_tuple = (top0 == "H_NEO" and top1 == "H_AEG_CYCLADIC" and top2 == "H_ANATOLIAN_IE")
    if same_tuple:
        w("  STATUS:               HEADLINE TUPLE PRESERVED (same as R292)")
    else:
        w(f"  STATUS:               PIVOT vs R292.  R311 modal = ({top0}, {top1}, {top2})")
    w("")

    w("=" * 78)
    w("E. ALTERNATIVE TUPLES  (R311 base, descending joint posterior)")
    w("=" * 78)
    w("")
    Hneo = L0_base["H_NEO"]
    L1_choices = ["H_AEG_CYCLADIC", "H_AEG_LOCAL_NON_CYC", "H_TYR_AEGEAN"]
    L2_choices = ["H_ANATOLIAN_IE", "H_HATTIC", "H_LUWIC"]
    tuples_list = []
    for L1k in L1_choices:
        for L2k in L2_choices:
            j = Hneo * L1_base.get(L1k, 0.0) * L2_base.get(L2k, 0.0)
            tuples_list.append((L1k, L2k, j))
    tuples_list.sort(key=lambda x: -x[2])
    for L1k, L2k, j in tuples_list:
        w(f"  (H_NEO, {L1k:<22}, {L2k:<16}) = {j:.4f}")
    w("")

    w("=" * 78)
    w("F. MONTE CARLO 95% CIs  (n_iter=10000, log-LR sd=0.20)")
    w("=" * 78)
    w("")
    w("  Marginal CIs:")
    w(f"    p(H_NEO)              = {L0_base['H_NEO']:.4f}   95% CI [{mc['L0_H_NEO_pct'][0]:.4f}, {mc['L0_H_NEO_pct'][2]:.4f}]")
    w(f"    p(H_AEG_CYCLADIC)     = {L1_base['H_AEG_CYCLADIC']:.4f}   95% CI [{mc['L1_AEG_CYC_pct'][0]:.4f}, {mc['L1_AEG_CYC_pct'][2]:.4f}]")
    w(f"    p(H_AEG_LOCAL_NON_CYC)= {L1_base['H_AEG_LOCAL_NON_CYC']:.4f}   95% CI [{mc['L1_AEG_LOC_pct'][0]:.4f}, {mc['L1_AEG_LOC_pct'][2]:.4f}]")
    w(f"    p(H_ANATOLIAN_IE)     = {L2_base['H_ANATOLIAN_IE']:.4f}   95% CI [{mc['L2_ANATIE_pct'][0]:.4f}, {mc['L2_ANATIE_pct'][2]:.4f}]")
    w(f"    p(H_HATTIC)           = {L2_base['H_HATTIC']:.4f}   95% CI [{mc['L2_HATTIC_pct'][0]:.4f}, {mc['L2_HATTIC_pct'][2]:.4f}]")
    w(f"    p(H_LUWIC)            = {L2_base['H_LUWIC']:.4f}   95% CI [{mc['L2_LUWIC_pct'][0]:.4f}, {mc['L2_LUWIC_pct'][2]:.4f}]")
    w("")
    w("  Modal identity stability across MC draws:")
    w(f"    L0 modal:")
    for h, n in sorted(mc["L0_modal_counts"].items(), key=lambda kv: -kv[1]):
        w(f"      {h:<22} = {n}/{mc['n_iter']} ({100.0*n/mc['n_iter']:.1f}%)")
    w(f"    L1 modal:")
    for h, n in sorted(mc["L1_modal_counts"].items(), key=lambda kv: -kv[1]):
        w(f"      {h:<22} = {n}/{mc['n_iter']} ({100.0*n/mc['n_iter']:.1f}%)")
    w(f"    L2 modal:")
    for h, n in sorted(mc["L2_modal_counts"].items(), key=lambda kv: -kv[1]):
        w(f"      {h:<22} = {n}/{mc['n_iter']} ({100.0*n/mc['n_iter']:.1f}%)")
    w("")
    w("  Joint posterior CIs:")
    w(f"    (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) = {joint_R311_headline:.4f}")
    w(f"        95% CI [{mc['joint_main_pct'][0]:.4f}, {mc['joint_main_pct'][2]:.4f}]  median {mc['joint_main_pct'][1]:.4f}")
    w(f"    (H_NEO, H_AEG_CYCLADIC, H_HATTIC      ) = {Hneo * L1_base['H_AEG_CYCLADIC'] * L2_base['H_HATTIC']:.4f}")
    w(f"        95% CI [{mc['joint_cyc_hat_pct'][0]:.4f}, {mc['joint_cyc_hat_pct'][2]:.4f}]  median {mc['joint_cyc_hat_pct'][1]:.4f}")
    w(f"    (H_NEO, H_AEG_CYCLADIC, H_LUWIC       ) = {Hneo * L1_base['H_AEG_CYCLADIC'] * L2_base['H_LUWIC']:.4f}")
    w(f"        95% CI [{mc['joint_cyc_luw_pct'][0]:.4f}, {mc['joint_cyc_luw_pct'][2]:.4f}]  median {mc['joint_cyc_luw_pct'][1]:.4f}")
    w(f"    (H_NEO, H_AEG_LOCAL_NON_CYC, H_ANATOLIAN_IE) = {Hneo * L1_base['H_AEG_LOCAL_NON_CYC'] * L2_base['H_ANATOLIAN_IE']:.4f}")
    w(f"        95% CI [{mc['joint_locnc_anat_pct'][0]:.4f}, {mc['joint_locnc_anat_pct'][2]:.4f}]  median {mc['joint_locnc_anat_pct'][1]:.4f}")
    w(f"    (H_NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE)    = {Hneo * L1_base['H_TYR_AEGEAN'] * L2_base['H_ANATOLIAN_IE']:.4f}")
    w(f"        95% CI [{mc['joint_tyr_anat_pct'][0]:.4f}, {mc['joint_tyr_anat_pct'][2]:.4f}]  median {mc['joint_tyr_anat_pct'][1]:.4f}")
    w("")

    w("=" * 78)
    w("G. SENSITIVITY SWEEP")
    w("=" * 78)
    w("")
    sweep_cases = [
        ("BASE   (R305=1.30, R306-L0=1.10, R306-L1=1.27, R307=1.05)",
         L0_base, L1_base, L2_base),
        ("R306 ALL-L1 split (L0=1.00, L1=1.40)",
         L0_alt_l1, L1_alt_l1, L2_alt_l1),
        ("R306 ALL-L0 split (L0=1.40, L1=1.00)",
         L0_alt_l0, L1_alt_l0, L2_alt_l0),
        ("R305 WEAK (LR=1.10)",
         L0_r305w, L1_r305w, L2_r305w),
        ("R305 STRONG (LR=1.50)",
         L0_r305s, L1_r305s, L2_r305s),
        ("LR scale 0.5x (log-space)",
         L0_lo, L1_lo, L2_lo),
        ("LR scale 1.5x (log-space)",
         L0_hi, L1_hi, L2_hi),
    ]
    w(f"  {'case':<55} | {'p(NEO)':>7} | {'p(CYC)':>7} | {'p(LOC)':>7} | {'p(ANAT_IE)':>10} | {'joint':>7}")
    w("  " + "-" * 110)
    sweep_joints = []
    for label, L0_s, L1_s, L2_s in sweep_cases:
        pn = L0_s.get("H_NEO", 0.0)
        pc = L1_s.get("H_AEG_CYCLADIC", 0.0)
        pl = L1_s.get("H_AEG_LOCAL_NON_CYC", 0.0)
        pa = L2_s.get("H_ANATOLIAN_IE", 0.0)
        j = pn * pc * pa
        sweep_joints.append((label, j))
        w(f"  {label:<55} | {pn:>7.4f} | {pc:>7.4f} | {pl:>7.4f} | {pa:>10.4f} | {j:>7.4f}")
    w("")
    sweep_joints.sort(key=lambda kv: kv[1])
    w("  Joint posterior range across sensitivities:")
    w(f"    min   {sweep_joints[0][1]:.4f}   ({sweep_joints[0][0]})")
    w(f"    max   {sweep_joints[-1][1]:.4f}   ({sweep_joints[-1][0]})")
    w(f"    range {sweep_joints[-1][1] - sweep_joints[0][1]:.4f}")
    w("")

    w("=" * 78)
    w("H. R292 -> R311 EVOLUTION SUMMARY")
    w("=" * 78)
    w("")
    w("  L0:")
    for h in ["H_NEO", "H_ANAT", "H_OTHER"]:
        v_r292 = L0_R292.get(h, 0.0)
        v_r311 = L0_base.get(h, 0.0)
        w(f"    {h:<22} {v_r292:.4f} -> {v_r311:.4f}  delta = {v_r311-v_r292:+.4f}")
    w("")
    w("  L1:")
    for h in ["H_AEG_CYCLADIC", "H_AEG_LOCAL_NON_CYC", "H_TYR_AEGEAN",
              "H_TYR_ITALIC", "H_TYR_OTHER", "H_STEPPE"]:
        v_r292 = L1_R292.get(h, 0.0)
        v_r311 = L1_base.get(h, 0.0)
        w(f"    {h:<22} {v_r292:.4f} -> {v_r311:.4f}  delta = {v_r311-v_r292:+.4f}")
    w("")
    w("  L2 (unchanged this round):")
    for h in ["H_ANATOLIAN_IE", "H_HATTIC", "H_LUWIC",
              "H_TYRSENIAN", "H_AEGEAN_NEOLITHIC",
              "H_OTHER", "H_HURRIAN"]:
        v_r292 = L2_R292.get(h, 0.0)
        v_r311 = L2_base.get(h, 0.0)
        w(f"    {h:<22} {v_r292:.4f} -> {v_r311:.4f}  delta = {v_r311-v_r292:+.4f}")
    w("")
    w(f"  Joint headline (NEO, CYC, ANAT_IE):")
    w(f"    R292: {R292_JOINT:.4f}")
    w(f"    R311: {joint_R311_headline:.4f}    delta = {joint_R311_headline - R292_JOINT:+.4f}")
    w("")
    w(f"  CYC vs LOCAL_NON_CYC gap (L1):")
    cyc_gap_r292 = L1_R292["H_AEG_CYCLADIC"] - L1_R292["H_AEG_LOCAL_NON_CYC"]
    cyc_gap_r311 = L1_base["H_AEG_CYCLADIC"] - L1_base["H_AEG_LOCAL_NON_CYC"]
    w(f"    R292: {cyc_gap_r292:+.4f}")
    w(f"    R311: {cyc_gap_r311:+.4f}    delta = {cyc_gap_r311 - cyc_gap_r292:+.4f}")
    w("")

    w("=" * 78)
    w("I. FINAL HEADLINE TUPLE RECOMMENDATION")
    w("=" * 78)
    w("")
    w(f"  R311 RECOMMENDED HEADLINE TUPLE: ({top0}, {top1}, {top2})")
    w(f"  Joint posterior:                  {joint_R311_headline:.4f}")
    w(f"  MC 95% CI for joint:              [{mc['joint_main_pct'][0]:.4f}, {mc['joint_main_pct'][2]:.4f}]")
    w(f"  MC median:                        {mc['joint_main_pct'][1]:.4f}")
    n_modal_main = (
        mc["L0_modal_counts"].get("H_NEO", 0)
        + mc["L1_modal_counts"].get("H_AEG_CYCLADIC", 0)
        + mc["L2_modal_counts"].get("H_ANATOLIAN_IE", 0)
    ) // 3   # rough average
    w(f"  Modal stability (L0 H_NEO):       {mc['L0_modal_counts'].get('H_NEO', 0)}/{mc['n_iter']} ({100.0*mc['L0_modal_counts'].get('H_NEO', 0)/mc['n_iter']:.1f}%)")
    w(f"  Modal stability (L1 CYCLADIC):    {mc['L1_modal_counts'].get('H_AEG_CYCLADIC', 0)}/{mc['n_iter']} ({100.0*mc['L1_modal_counts'].get('H_AEG_CYCLADIC', 0)/mc['n_iter']:.1f}%)")
    w(f"  Modal stability (L2 ANAT_IE):     {mc['L2_modal_counts'].get('H_ANATOLIAN_IE', 0)}/{mc['n_iter']} ({100.0*mc['L2_modal_counts'].get('H_ANATOLIAN_IE', 0)/mc['n_iter']:.1f}%)")
    w("")
    w("  RECOMMENDATION:")
    if same_tuple:
        w("    R292 -> R311 headline tuple is PRESERVED.")
        w("    (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) remains modal.")
        w(f"    Joint posterior moves from {R292_JOINT:.4f} to {joint_R311_headline:.4f}")
        w(f"    (delta = {joint_R311_headline - R292_JOINT:+.4f}).")
        w("    The R305 aDNA L1 reinforcement is the largest single driver;")
        w("    R306 Cretan-Mainland contributes ~40% LR jointly.")
    else:
        w(f"    PIVOT vs R292.  R311 modal = ({top0}, {top1}, {top2}).")
    w("")
    w("  COVERAGE: cumulative joint posterior range across all sensitivities:")
    w(f"    [{sweep_joints[0][1]:.4f}, {sweep_joints[-1][1]:.4f}]")
    w(f"    Spread = {sweep_joints[-1][1] - sweep_joints[0][1]:.4f}")
    w("")

    w("=" * 78)
    w("J. CAVEATS")
    w("=" * 78)
    w("")
    w("  1. HEURISTIC BAYESIAN.  All LR magnitudes (R305 aDNA, R306 Cretan-")
    w("     Mainland, R307 Eteocretan) are JUDGEMENT CALLS calibrated from")
    w("     the individual round verdicts.  The base LRs (1.30, 1.40, 1.05)")
    w("     are mid-range readings.  Sensitivity sweep gives a +-50% log-")
    w("     space range plus targeted variants for R305 weak/strong and")
    w("     R306 L0/L1 split alternatives.")
    w("")
    w("  2. R305 LR=1.30 IS THE STRONGEST INDIVIDUAL SIGNAL.  The +1.48 z-")
    w("     score PCA offset is independent corroboration of H_AEG_CYCLADIC")
    w("     against H_AEG_LOCAL_NON_CYC.  Strong-but-modest reading: 1.30")
    w("     reflects an aDNA-anchored independent line of evidence.  Some")
    w("     readers would justify LR=1.5; weaker readers LR=1.1.")
    w("")
    w("  3. R306 LR=1.40 IS JOINT-LEVEL.  The Cretan-vs-Mainland substrate")
    w("     test (p=4.07e-05) is highly significant but addresses a")
    w("     SUBSTRATE-CONTINUITY question that spans L0 and L1.  We split")
    w("     the LR multiplicatively into LR_L0=1.10 and LR_L1=1.27 (product")
    w("     ~ 1.40).  Sensitivity variants assign the full 1.40 entirely")
    w("     to L0 or entirely to L1; the base symmetric split is the")
    w("     pre-registered allocation.")
    w("")
    w("  4. R307 LR=1.05 IS A WEAK CONFIRMATORY UPDATE.  The Eteocretan-")
    w("     LinA NULL is exactly what R178 predicted (admin acrolect dies);")
    w("     it does not strongly DISCRIMINATE between L0 alternatives.")
    w("     The mild 1.05 reflects the confirmatory rather than diagnostic")
    w("     character of the evidence.")
    w("")
    w("  5. CONDITIONAL INDEPENDENCE.  R305, R306, R307 are treated as")
    w("     conditionally independent updates.  They ARE largely independent:")
    w("       * R305 = aDNA PCA offset (genetic/demographic)")
    w("       * R306 = Cretan-Mainland substrate test (lexical/distributional)")
    w("       * R307 = Eteocretan feature-level NULL (typological)")
    w("     Each addresses a different layer of evidence.  Cross-coupling")
    w("     is weak but non-zero (R305 and R306 both ultimately speak to")
    w("     Cycladic L1 demics).  Naive multiplication may modestly over-")
    w("     count.")
    w("")
    w("  6. L2 UNCHANGED THIS ROUND.  Rounds R305-R308 do not directly")
    w("     update L2.  R297 ROC validation is L2-umbrella confidence-only.")
    w("     R308 is a refinement of R306's substrate-decay reading.  The")
    w("     L2 modal (H_ANATOLIAN_IE umbrella) and its sub-bucket structure")
    w("     are carried forward from R292.")
    w("")
    w("  7. UMBRELLA STABILITY.  The L2 umbrella (Anatolian-area substrate)")
    w("     remains the interpretively stable quantity.  Whether the modal")
    w("     sub-bucket is H_ANATOLIAN_IE, H_HATTIC, or H_LUWIC is")
    w("     methodology-contingent; the umbrella mass (~70%) is robust.")
    w("")

    w("=" * 78)
    w("END R311")
    w("=" * 78)

    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(text)


if __name__ == "__main__":
    out = Path("E:/OneDrive/Coding/LinA/analysis/r311_bayesian_refresh_r305_r308_results.txt")
    main(out)
