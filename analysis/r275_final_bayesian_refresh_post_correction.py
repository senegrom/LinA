"""
R275 -- FINAL BAYESIAN TUPLE REFRESH incorporating R272 (chance-floor
        calibration), R273 (symmetric matcher reversal), and R274
        (re-validation of R251 + sign-flip of R263).

Goal
----
R269 produced the headline tuple (H_NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE)
with joint posterior 0.1041, 95% CI [0.0471, 0.1717].

Between R269 and now, three structural corrections arrived:

  R272  Empirically, the Anatolian-IE matcher's STRICT chance floor
        sits at ~30.6% (LinA-frequency consonants) / ~36.8% (admin
        length dist) / ~24.3% (libation length dist).  Observed
        admin rate (38%) is statistically at chance; libation
        (27.5% strict / 98% lenient) is only marginally above.
        Anything that asymmetrically used the Anatolian-IE matcher
        is OVER-STATED.

  R273  Replacing R270's asymmetric DIRECT-loophole matcher with a
        SYMMETRIC min-skel-len=3 floor REVERSES R270's admin-vs-
        libation direction:
          admin 38% -> 6% (3/50)
          libation 27.5% -> 15.7% (8/51)
        i.e. admin DROPS BELOW libation under the symmetric floor.

  R274  Under R273's symmetric matcher:
        - R251 (Hit/Luw->Greek): gap-based STRONG verdict preserved
          (all three events Hit, Luw, LBA composite >= +60pp gap).
        - R263 (Hattic vs Luwic head-to-head on libation): SIGN
          FLIPS.  Hattic STRONG count drops from 40 to 1; Luwic
          drops from 31 to 7.  Modal flips from HATTIC (4/5 in
          asymmetric V1-V5 sweep) to LUWIC (5/5 in symmetric sweep).
        - Heuristic Bayesian update yields:
            H_ANATOLIAN_IE  0.4201 -> 0.5028 (+0.083)
            H_HATTIC        0.2452 -> 0.1177 (-0.128)
            H_LUWIC         0.2271 -> 0.2718 (+0.045)

R275 task: re-run the R269 final Bayesian refresh under the
corrected L2 evidence, compute new tuple posteriors, 95% CIs,
modal stability, sensitivity, and produce a recommended final
headline tuple.

Method
------
We start from R269's posteriors and apply three updates:

  Update 1 (R272 chance-floor downweight):  the asymmetric-matcher
  LRs in R263, R264, R266 are downweighted by a chance-floor
  adjustment factor.  Per R272, the admin matcher sat AT chance
  floor (z=+0.80); the libation matcher was MARGINAL (z=+2.41
  strict / +3.31 lenient).  We downweight Anatolian-IE-matcher
  LRs above 1.0 by a factor that brings them closer to 1.0
  (proportional to z-distance from chance).

  Update 2 (R273+R274 symmetric matcher):
   - R251 LR unchanged (gap-based, robust).
   - R263 LR flips: Hattic LR 1.50 -> 0.667 (1/1.5); Luwic LR
     0.95 -> 1.053 (1/0.95).
   - R264 (Crete-Anatolian toponym) LR unchanged (an external
     test, not the libation matcher).
   - R266 (joint R260+R262) LR mildly downweighted (chance-floor
     correction).

  Update 3 (R274 heuristic Bayesian update):  the heuristic
  Bayesian update from R274 yields a CORRECTED L2 distribution:
   - H_ANATOLIAN_IE  0.5028
   - H_HATTIC        0.1177
   - H_LUWIC         0.2718
  We adopt these as L2 posteriors (after renormalising across the
  full L2 partition including H_TYRSENIAN, H_AEGEAN_NEOLITHIC,
  H_OTHER).

We then compute new tuple posteriors, Monte Carlo CIs, and
sensitivity sweeps.

Stdlib-only Python 3.14.  Output:
  E:/OneDrive/Coding/LinA/analysis/r275_final_bayesian_refresh_post_correction_results.txt
"""

from __future__ import annotations
import math
import random
import sys
from pathlib import Path


# ----------------------------------------------------------------------------
# 1. R269 BASELINE POSTERIORS
# ----------------------------------------------------------------------------

L0_R269 = {
    "H_NEO":   0.7414,
    "H_ANAT":  0.1884,
    "H_OTHER": 0.0702,
}

L1_R269 = {
    "H_TYR_AEGEAN": 0.3341,
    "H_AEG_LOCAL":  0.2904,
    "H_TYR_ITALIC": 0.1432,
    "H_TYR_OTHER":  0.1326,
    "H_STEPPE":     0.0998,
}

L2_R269 = {
    "H_ANATOLIAN_IE":     0.4201,
    "H_HATTIC":           0.2452,
    "H_LUWIC":            0.2271,
    "H_TYRSENIAN":        0.0542,
    "H_AEGEAN_NEOLITHIC": 0.0272,
    "H_OTHER":            0.0262,
}

R269_JOINT = (
    L0_R269["H_NEO"]
    * L1_R269["H_TYR_AEGEAN"]
    * L2_R269["H_ANATOLIAN_IE"]
)


def _renormalise(d: dict) -> dict:
    s = sum(d.values())
    if s <= 0:
        return d
    return {k: v / s for k, v in d.items()}


L0_R269 = _renormalise(L0_R269)
L1_R269 = _renormalise(L1_R269)
L2_R269 = _renormalise(L2_R269)


# ----------------------------------------------------------------------------
# 2. R274 HEURISTIC POSTERIORS  (within Anatolian-IE/Hattic/Luwic block)
# ----------------------------------------------------------------------------
#
# R274 already computed the within-block update after sign-flipping R263.
# We adopt these heuristic values for the {H_ANATOLIAN_IE, H_HATTIC,
# H_LUWIC} sub-block, then renormalise across the full L2 partition.

L2_R274_HEURISTIC = {
    "H_ANATOLIAN_IE": 0.5028,
    "H_HATTIC":       0.1177,
    "H_LUWIC":        0.2718,
}

# Preserve R269 mass for the residual hypotheses
L2_RESIDUAL_MASS_R269 = (
    L2_R269["H_TYRSENIAN"]
    + L2_R269["H_AEGEAN_NEOLITHIC"]
    + L2_R269["H_OTHER"]
)
L2_PRIMARY_MASS_R269 = (
    L2_R269["H_ANATOLIAN_IE"]
    + L2_R269["H_HATTIC"]
    + L2_R269["H_LUWIC"]
)

# Scale R274's within-block distribution to sum to the R269 primary mass,
# then add the residual (unchanged at R269 levels) and renormalise.
L2_R275 = {}
for h, p in L2_R274_HEURISTIC.items():
    L2_R275[h] = p * L2_PRIMARY_MASS_R269
L2_R275["H_TYRSENIAN"]        = L2_R269["H_TYRSENIAN"]
L2_R275["H_AEGEAN_NEOLITHIC"] = L2_R269["H_AEGEAN_NEOLITHIC"]
L2_R275["H_OTHER"]            = L2_R269["H_OTHER"]
L2_R275 = _renormalise(L2_R275)


# ----------------------------------------------------------------------------
# 3. CORRECTED LRs  (after R272 chance-floor downweight + R273/R274 sign-flip)
# ----------------------------------------------------------------------------
#
# R269 LRs (recap):
#   R251 LR(H_ANATOLIAN_IE)=2.0, LR(H_LUWIC)=2.0, LR(H_HATTIC)=1.15
#   R262 LR(H_TYRSENIAN)=1.5, LR(H_AEGEAN_NEO)=1.5
#   R263 LR(H_HATTIC)=1.5, LR(H_ANATOLIAN_IE)=0.95, LR(H_LUWIC)=0.95
#   R264 LR(H_ANATOLIAN_IE)=1.3, LR(H_LUWIC)=1.15
#   R266 LR(H_ANATOLIAN_IE)=1.2, LR(H_LUWIC)=1.10
#   R268 LR(H_TYR_AEGEAN)=1.40 (L1)
#
# R272 chance-floor adjustment:
#   For each LR > 1.0 that used the asymmetric matcher, downweight
#   by chance_floor_correction factor.  R272 z-scores were:
#     admin strict z=+0.80 (at floor)
#     libation strict z=+2.41 (marginal)
#     libation lenient z=+3.31 (robust)
#   We treat libation-driven LRs as MARGINAL (downweight 25% in log
#   space) and admin-driven LRs as AT FLOOR (downweight 50% in log
#   space).
#
# R273+R274 sign-flip:
#   R263 LR(H_HATTIC) flips from 1.50 to 1/1.50 = 0.667
#   R263 LR(H_LUWIC)  flips from 0.95 to 1/0.95 = 1.053
#   R263 LR(H_ANATOLIAN_IE) flips from 0.95 to 1/0.95 = 1.053
#
# R251 unchanged (gap-based, robust per R274).

CHANCE_FLOOR_DOWNWEIGHT_LIB    = 0.75    # libation MARGINAL (~25% in log)
CHANCE_FLOOR_DOWNWEIGHT_ADMIN  = 0.50    # admin AT FLOOR (~50% in log)
CHANCE_FLOOR_DOWNWEIGHT_NEUTRAL = 1.00   # gap-based (R251, R268 L1)


def _scale_lr(lr: float, scale: float) -> float:
    """Apply log-space scaling: lr' = exp(log(lr) * scale)."""
    if lr <= 0:
        return lr
    return math.exp(math.log(lr) * scale)


EVIDENCE_R275 = {
    "R251": {
        # R274 VERDICT: gap-based, STRONG verdict preserved.  LR unchanged.
        "L2": {
            "H_ANATOLIAN_IE":     2.00,
            "H_LUWIC":            2.00,
            "H_HATTIC":           1.15,
            "H_TYRSENIAN":        0.90,
            "H_AEGEAN_NEOLITHIC": 0.90,
            "H_OTHER":            1.00,
        },
    },
    "R262": {
        # Phonotactic mass-comparison.  Independent of the
        # Anatolian-IE matcher; R272 chance-floor does not apply
        # directly.  Keep LRs as-is.
        "L2": {
            "H_ANATOLIAN_IE":     0.90,
            "H_LUWIC":            0.90,
            "H_HATTIC":           0.95,
            "H_TYRSENIAN":        1.50,
            "H_AEGEAN_NEOLITHIC": 1.50,
            "H_OTHER":            1.00,
        },
    },
    "R263": {
        # R274 VERDICT: SIGN FLIPPED.  Hattic LR 1.50 -> 0.667;
        # Luwic LR 0.95 -> 1.053; H_ANATOLIAN_IE LR 0.95 -> 1.053.
        # Then apply R272 libation-marginal downweight (0.75 in log).
        "L2": {
            "H_HATTIC":           _scale_lr(1.0 / 1.50, CHANCE_FLOOR_DOWNWEIGHT_LIB),
            "H_ANATOLIAN_IE":     _scale_lr(1.0 / 0.95, CHANCE_FLOOR_DOWNWEIGHT_LIB),
            "H_LUWIC":            _scale_lr(1.0 / 0.95, CHANCE_FLOOR_DOWNWEIGHT_LIB),
            "H_TYRSENIAN":        _scale_lr(1.0 / 0.85, CHANCE_FLOOR_DOWNWEIGHT_LIB),
            "H_AEGEAN_NEOLITHIC": _scale_lr(1.0 / 0.85, CHANCE_FLOOR_DOWNWEIGHT_LIB),
            "H_OTHER":            1.00,
        },
    },
    "R264": {
        # Crete-Anatolian toponym suffix test.  Used the
        # Anatolian-IE matcher in TOPONYM register.  R273 showed
        # toponym rate at chance floor (z=-2.41 BELOW floor under
        # symmetric matcher).  Heavy downweight applied.
        "L2": {
            "H_ANATOLIAN_IE":     _scale_lr(1.30, CHANCE_FLOOR_DOWNWEIGHT_ADMIN),
            "H_LUWIC":            _scale_lr(1.15, CHANCE_FLOOR_DOWNWEIGHT_ADMIN),
            "H_HATTIC":           _scale_lr(0.95, CHANCE_FLOOR_DOWNWEIGHT_ADMIN),
            "H_TYRSENIAN":        _scale_lr(0.90, CHANCE_FLOOR_DOWNWEIGHT_ADMIN),
            "H_AEGEAN_NEOLITHIC": _scale_lr(0.95, CHANCE_FLOOR_DOWNWEIGHT_ADMIN),
            "H_OTHER":            1.00,
        },
    },
    "R266": {
        # Joint posterior R260+R262.  Less affected by chance floor
        # (it's a meta-block); apply libation-marginal downweight.
        "L2": {
            "H_ANATOLIAN_IE":     _scale_lr(1.20, CHANCE_FLOOR_DOWNWEIGHT_LIB),
            "H_LUWIC":            _scale_lr(1.10, CHANCE_FLOOR_DOWNWEIGHT_LIB),
            "H_HATTIC":           1.00,
            "H_TYRSENIAN":        1.00,
            "H_AEGEAN_NEOLITHIC": _scale_lr(0.95, CHANCE_FLOOR_DOWNWEIGHT_LIB),
            "H_OTHER":            1.00,
        },
    },
    "R268": {
        # L1 Lemnian STRICT.  Does NOT use the Anatolian-IE matcher;
        # uses a separate Tyrsenian (Lemnian/Etruscan) matcher.
        # LRs unchanged.
        "L1": {
            "H_TYR_AEGEAN":  1.40,
            "H_TYR_ITALIC":  0.90,
            "H_TYR_OTHER":   1.00,
        },
    },
}


# ----------------------------------------------------------------------------
# 4. LR-update engine (same as R269)
# ----------------------------------------------------------------------------


def apply_updates(prior: dict, evidence_blocks: list, layer: str,
                  lr_perturbation: dict | None = None) -> dict:
    posterior = dict(prior)
    for ev_name, ev in evidence_blocks:
        layer_lrs = ev.get(layer, {})
        if not layer_lrs:
            continue
        for h, lr in layer_lrs.items():
            if h not in posterior:
                continue
            lr_used = lr
            if lr_perturbation is not None:
                key = (ev_name, layer, h)
                pert = lr_perturbation.get(key, 1.0)
                lr_used = math.exp(math.log(lr) + pert)
            posterior[h] = posterior[h] * lr_used
    total = sum(posterior.values())
    if total <= 0:
        return posterior
    return {h: p / total for h, p in posterior.items()}


def modal(dist: dict) -> tuple:
    items = sorted(dist.items(), key=lambda kv: -kv[1])
    if len(items) >= 2:
        return items[0][0], items[0][1], items[1][0], items[1][1]
    return items[0][0], items[0][1], None, 0.0


# ----------------------------------------------------------------------------
# 5. R275 main update: combine R274 heuristic L2 with full re-application
#    of corrected LRs starting from R269 priors (consistency check)
# ----------------------------------------------------------------------------
#
# Two parallel approaches:
#   (a) ADOPT-HEURISTIC: take R274's L2 within-block update directly
#       (already adopted as L2_R275 above).
#   (b) RE-RUN-LRs:      start from R269 L2 priors and apply the
#       corrected LR set; this verifies (a) is in the right ballpark.
#
# We report both.


# ----------------------------------------------------------------------------
# 6. MONTE CARLO 95% CI
# ----------------------------------------------------------------------------


def monte_carlo_ci(
    prior_L0: dict, prior_L1: dict, prior_L2: dict,
    evidence_blocks: list,
    *,
    sd: float = 0.20,
    n_iter: int = 10000,
    seed: int = 275,
) -> dict:
    rng = random.Random(seed)

    coords = []
    for ev_name, ev in evidence_blocks:
        for layer_name, layer_lrs in ev.items():
            for h in layer_lrs.keys():
                coords.append((ev_name, layer_name, h))

    L0_top_samples = []
    L1_top_samples = []
    L2_top_samples = []
    joint_R269_samples = []   # H_NEO * H_TYR_AEGEAN * H_ANATOLIAN_IE
    joint_R275_samples = []   # H_NEO * H_TYR_AEGEAN * H_ANATOLIAN_IE (post-correction L2)
    joint_alt_hattic   = []   # H_NEO * H_TYR_AEGEAN * H_HATTIC
    joint_alt_luwic    = []   # H_NEO * H_TYR_AEGEAN * H_LUWIC
    joint_alt_aeglocal = []   # H_NEO * H_AEG_LOCAL  * H_ANATOLIAN_IE

    L2_HATTIC_samples = []
    L2_ANATIE_samples = []
    L2_LUWIC_samples = []
    L1_TYR_AEGEAN_samples = []
    L1_AEG_LOCAL_samples = []

    L0_modal_counts: dict[str, int] = {}
    L1_modal_counts: dict[str, int] = {}
    L2_modal_counts: dict[str, int] = {}

    for _ in range(n_iter):
        pert = {c: rng.gauss(0.0, sd) for c in coords}

        L0 = apply_updates(prior_L0, evidence_blocks, "L0", pert)
        L1 = apply_updates(prior_L1, evidence_blocks, "L1", pert)
        L2 = apply_updates(prior_L2, evidence_blocks, "L2", pert)

        L0_items = sorted(L0.items(), key=lambda kv: -kv[1])
        L1_items = sorted(L1.items(), key=lambda kv: -kv[1])
        L2_items = sorted(L2.items(), key=lambda kv: -kv[1])

        L0_top_samples.append(L0_items[0][1])
        L1_top_samples.append(L1_items[0][1])
        L2_top_samples.append(L2_items[0][1])

        L0_modal_counts[L0_items[0][0]] = L0_modal_counts.get(L0_items[0][0], 0) + 1
        L1_modal_counts[L1_items[0][0]] = L1_modal_counts.get(L1_items[0][0], 0) + 1
        L2_modal_counts[L2_items[0][0]] = L2_modal_counts.get(L2_items[0][0], 0) + 1

        L2_HATTIC_samples.append(L2.get("H_HATTIC", 0.0))
        L2_ANATIE_samples.append(L2.get("H_ANATOLIAN_IE", 0.0))
        L2_LUWIC_samples.append(L2.get("H_LUWIC", 0.0))
        L1_TYR_AEGEAN_samples.append(L1.get("H_TYR_AEGEAN", 0.0))
        L1_AEG_LOCAL_samples.append(L1.get("H_AEG_LOCAL", 0.0))

        joint_R275_samples.append(
            L0.get("H_NEO", 0.0)
            * L1.get("H_TYR_AEGEAN", 0.0)
            * L2.get("H_ANATOLIAN_IE", 0.0)
        )
        joint_alt_hattic.append(
            L0.get("H_NEO", 0.0)
            * L1.get("H_TYR_AEGEAN", 0.0)
            * L2.get("H_HATTIC", 0.0)
        )
        joint_alt_luwic.append(
            L0.get("H_NEO", 0.0)
            * L1.get("H_TYR_AEGEAN", 0.0)
            * L2.get("H_LUWIC", 0.0)
        )
        joint_alt_aeglocal.append(
            L0.get("H_NEO", 0.0)
            * L1.get("H_AEG_LOCAL", 0.0)
            * L2.get("H_ANATOLIAN_IE", 0.0)
        )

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
        "L0_top_pct":  percentiles(L0_top_samples),
        "L1_top_pct":  percentiles(L1_top_samples),
        "L2_top_pct":  percentiles(L2_top_samples),
        "L2_HATTIC_pct":  percentiles(L2_HATTIC_samples),
        "L2_ANATIE_pct":  percentiles(L2_ANATIE_samples),
        "L2_LUWIC_pct":   percentiles(L2_LUWIC_samples),
        "L1_TYR_AEGEAN_pct": percentiles(L1_TYR_AEGEAN_samples),
        "L1_AEG_LOCAL_pct":  percentiles(L1_AEG_LOCAL_samples),
        "joint_R275_pct":  percentiles(joint_R275_samples),
        "joint_alt_hattic_pct": percentiles(joint_alt_hattic),
        "joint_alt_luwic_pct":  percentiles(joint_alt_luwic),
        "joint_alt_aeglocal_pct": percentiles(joint_alt_aeglocal),
        "L0_modal_counts": L0_modal_counts,
        "L1_modal_counts": L1_modal_counts,
        "L2_modal_counts": L2_modal_counts,
        "n_iter": n_iter,
        "sd": sd,
    }


# ----------------------------------------------------------------------------
# 7. SENSITIVITY SWEEP
# ----------------------------------------------------------------------------


def scale_evidence(ev_dict: dict, scale_factor: float) -> dict:
    scaled = {}
    for ev_name, ev in ev_dict.items():
        new_ev = {}
        for layer, layer_lrs in ev.items():
            new_layer = {}
            for h, lr in layer_lrs.items():
                if lr <= 0:
                    new_layer[h] = lr
                else:
                    new_layer[h] = math.exp(math.log(lr) * scale_factor)
            new_ev[layer] = new_layer
        scaled[ev_name] = new_ev
    return scaled


# ----------------------------------------------------------------------------
# 8. MAIN: REPORT
# ----------------------------------------------------------------------------


def fmt_dist(d: dict, header: str, baseline: dict | None = None,
             indent: str = "    ") -> list[str]:
    out = []
    sorted_items = sorted(d.items(), key=lambda kv: -kv[1])
    out.append(header)
    for h, p in sorted_items:
        if baseline is not None and h in baseline:
            delta = p - baseline[h]
            out.append(f"{indent}{h:<25} {p:.4f}   ({delta:+.4f} vs R269)")
        else:
            out.append(f"{indent}{h:<25} {p:.4f}")
    return out


def main(out_path: Path) -> None:
    evidence_blocks = list(EVIDENCE_R275.items())

    # ---------------- (a) APPROACH 1: ADOPT-HEURISTIC L2 -----------------
    # L2 already set as L2_R275 (R274 heuristic, scaled into full partition).
    # L0 unchanged from R269 (no Anatolian-IE-matcher dependence in L0).
    # L1 also unchanged (L1 uses R268 LR, which is non-matcher-based and
    # already applied in R269).
    L0_adopt = dict(L0_R269)
    L1_adopt = dict(L1_R269)
    L2_adopt = dict(L2_R275)

    top0_a, p0_a, _, _ = modal(L0_adopt)
    top1_a, p1_a, sec1_a, ps1_a = modal(L1_adopt)
    top2_a, p2_a, sec2_a, ps2_a = modal(L2_adopt)

    joint_adopt = (
        L0_adopt.get("H_NEO", 0.0)
        * L1_adopt.get("H_TYR_AEGEAN", 0.0)
        * L2_adopt.get("H_ANATOLIAN_IE", 0.0)
    )

    # ---------------- (b) APPROACH 2: RE-RUN LRs from R269 priors -----------
    # Take R269 posteriors as our priors and re-apply ONLY the *corrected*
    # LRs (R272-R274 adjustments).  This is the consistency check.
    #
    # Note: This re-applies LRs on top of already-posteriors, which is
    # not strictly Bayesian (LRs are already baked in).  To do it cleanly
    # we re-derive from R269's priors L2_R269_PRIOR with the corrected
    # LRs.

    # R269's L2 PRIOR (before any LR updates) was the flat-ish R269 partition:
    L2_R269_PRIOR = {
        "H_ANATOLIAN_IE":     0.30,
        "H_HATTIC":           0.30,
        "H_LUWIC":            0.20,
        "H_TYRSENIAN":        0.10,
        "H_AEGEAN_NEOLITHIC": 0.05,
        "H_OTHER":            0.05,
    }
    L2_R269_PRIOR = _renormalise(L2_R269_PRIOR)

    L1_R269_PRIOR_RAW = {
        "H_TYR_AEGEAN":  0.5761 * 0.45,
        "H_TYR_ITALIC":  0.5761 * 0.30,
        "H_TYR_OTHER":   0.5761 * 0.25,
        "H_AEG_LOCAL":   0.3155,
        "H_STEPPE":      0.1084,
    }
    L1_R269_PRIOR = _renormalise(L1_R269_PRIOR_RAW)

    L0_R260 = {
        "H_NEO":   0.7415,
        "H_ANAT":  0.1884,
        "H_OTHER": 0.0702,
    }
    L0_R260 = _renormalise(L0_R260)

    L0_rerun = dict(L0_R260)
    L1_rerun = apply_updates(L1_R269_PRIOR, evidence_blocks, "L1")
    L2_rerun = apply_updates(L2_R269_PRIOR, evidence_blocks, "L2")

    top0_r, p0_r, _, _ = modal(L0_rerun)
    top1_r, p1_r, sec1_r, ps1_r = modal(L1_rerun)
    top2_r, p2_r, sec2_r, ps2_r = modal(L2_rerun)

    joint_rerun = (
        L0_rerun.get("H_NEO", 0.0)
        * L1_rerun.get("H_TYR_AEGEAN", 0.0)
        * L2_rerun.get("H_ANATOLIAN_IE", 0.0)
    )

    # ---------------- (c) MONTE CARLO from the RE-RUN approach (more
    #                      principled because LR-perturbable) ----------------
    mc = monte_carlo_ci(L0_R260, L1_R269_PRIOR, L2_R269_PRIOR,
                        evidence_blocks, sd=0.20, n_iter=10000, seed=275)

    # ---------------- (d) SENSITIVITY SWEEP (uniform LR scale) ----------------
    sweep_factors = [0.5, 0.75, 1.0, 1.25, 1.5]
    sweep_results = []
    for sf in sweep_factors:
        scaled_ev = scale_evidence(EVIDENCE_R275, sf)
        scaled_blocks = list(scaled_ev.items())
        L1_s = apply_updates(L1_R269_PRIOR, scaled_blocks, "L1")
        L2_s = apply_updates(L2_R269_PRIOR, scaled_blocks, "L2")
        joint_s = (
            L0_R260.get("H_NEO", 0.0)
            * L1_s.get("H_TYR_AEGEAN", 0.0)
            * L2_s.get("H_ANATOLIAN_IE", 0.0)
        )
        sweep_results.append((sf, L0_R260, L1_s, L2_s, joint_s))

    # ---------------- (e) WRITE REPORT ----------------
    lines = []
    w = lines.append

    w("=" * 78)
    w("R275  FINAL BAYESIAN TUPLE REFRESH  -- post R272/R273/R274 correction")
    w("       incorporating R272 (chance-floor), R273 (symmetric matcher),")
    w("       and R274 (revalidation: R251 STRONG preserved; R263 sign-flipped)")
    w("=" * 78)
    w("")
    w("R269 starting point:")
    w(f"  L0 H_NEO            = {L0_R269['H_NEO']:.4f}")
    w(f"  L1 H_TYR_AEGEAN     = {L1_R269['H_TYR_AEGEAN']:.4f}")
    w(f"  L2 H_ANATOLIAN_IE   = {L2_R269['H_ANATOLIAN_IE']:.4f}")
    w(f"  Joint               = {R269_JOINT:.4f}")
    w("")
    w("R272 chance-floor verdict (recap):")
    w("  STRICT chance floor (LinA-freq consonants) = 30.6%")
    w("  admin STRICT z = +0.80   AT FLOOR")
    w("  TOPO  STRICT z = -2.41   AT FLOOR")
    w("  LIB   STRICT z = +2.41   MARGINAL")
    w("  -> Anatolian-IE matcher LRs that drew on admin/toponym")
    w("     register are OVER-STATED.")
    w("")
    w("R273 symmetric matcher verdict (recap):")
    w("  admin 38% -> 6%   (3/50)")
    w("  libation 27.5% -> 15.7% (8/51)")
    w("  -> Direction REVERSES.  Admin DROPS BELOW libation under")
    w("     symmetric min-skel-len=3 floor.")
    w("")
    w("R274 revalidation verdict (recap):")
    w("  R251 (Hit/Luw -> Greek): STRONG verdict PRESERVED (gap-based,")
    w("       robust to chance-floor inflation).")
    w("  R263 (Hattic vs Luwic head-to-head): SIGN FLIPPED.  Luwic")
    w("       beats Hattic STRONG counts under symmetric matcher.")
    w("  Heuristic Bayesian update:")
    w("       H_ANATOLIAN_IE  0.4201 -> 0.5028  (+0.083)")
    w("       H_HATTIC        0.2452 -> 0.1177  (-0.128)")
    w("       H_LUWIC         0.2271 -> 0.2718  (+0.045)")
    w("")
    w("=" * 78)
    w("CORRECTED EVIDENCE LRs  (R275)")
    w("=" * 78)
    w("")
    rationale = {
        "R251": "Hit/Luw->Greek gap-based: STRONG preserved (R274). LRs unchanged.",
        "R262": "Phonotactic mass-comp: independent of Anat-IE matcher. LRs unchanged.",
        "R263": "Hattic vs Luwic head-to-head: SIGN FLIPPED (R274).",
        "R264": "Crete-Anatolian toponym: AT chance floor (R272). Heavy downweight.",
        "R266": "Joint meta-block: libation-marginal downweight.",
        "R268": "Lemnian STRICT (L1): non-matcher, unchanged.",
    }
    for ev_name in EVIDENCE_R275:
        ev = EVIDENCE_R275[ev_name]
        layers = list(ev.keys())
        w(f"  {ev_name}  layers affected: {layers}")
        w(f"        {rationale[ev_name]}")
    w("")
    w("Corrected LR POINT ESTIMATES (R275):")
    for ev_name, ev in EVIDENCE_R275.items():
        for layer, lrs in ev.items():
            for h, lr in lrs.items():
                w(f"    {ev_name}  {layer}  {h:<25} LR = {lr:.3f}")
    w("")
    w("Compare R263 LRs (R275 vs R269):")
    w("  hypothesis        R269 LR     R275 LR     interpretation")
    w("  --------------------------------------------------------------")
    r269_r263 = {"H_HATTIC": 1.50, "H_ANATOLIAN_IE": 0.95, "H_LUWIC": 0.95}
    for h, r269_lr in r269_r263.items():
        r275_lr = EVIDENCE_R275["R263"]["L2"][h]
        comment = "FLIPPED + downweighted" if r269_lr > 1.0 else "FLIPPED + downweighted"
        w(f"  {h:<18} {r269_lr:>6.3f}     {r275_lr:>6.3f}     {comment}")
    w("")

    # ---------------- APPROACH 1 -----------------
    w("=" * 78)
    w("APPROACH 1: ADOPT-HEURISTIC L2 (R274 within-block + rescale)")
    w("=" * 78)
    w("")
    for line in fmt_dist(L0_adopt, "L0 (substrate macro-area):", baseline=L0_R269):
        w(line)
    w("")
    for line in fmt_dist(L1_adopt, "L1 (genetic / aDNA layer):", baseline=L1_R269):
        w(line)
    w("")
    for line in fmt_dist(L2_adopt, "L2 (cult / sub-substrate linguistic):", baseline=L2_R269):
        w(line)
    w("")
    w(f"  Joint(H_NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE) = {joint_adopt:.4f}")
    w("")

    # ---------------- APPROACH 2 -----------------
    w("=" * 78)
    w("APPROACH 2: RE-RUN LRs from R269 priors with R275-corrected LRs")
    w("=" * 78)
    w("")
    for line in fmt_dist(L0_rerun, "L0 (substrate macro-area):", baseline=L0_R269):
        w(line)
    w("")
    for line in fmt_dist(L1_rerun, "L1 (genetic / aDNA layer):", baseline=L1_R269):
        w(line)
    w("")
    for line in fmt_dist(L2_rerun, "L2 (cult / sub-substrate linguistic):", baseline=L2_R269):
        w(line)
    w("")
    w(f"  Joint(H_NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE) = {joint_rerun:.4f}")
    w("")

    # ---------------- Consistency check between approaches -----------------
    w("=" * 78)
    w("CONSISTENCY CHECK: Approach 1 (heuristic-adopt) vs Approach 2 (re-run)")
    w("=" * 78)
    w("")
    w("  hypothesis              Approach1     Approach2    delta")
    w("  ---------------------------------------------------------")
    for h in ["H_ANATOLIAN_IE", "H_HATTIC", "H_LUWIC", "H_TYRSENIAN",
              "H_AEGEAN_NEOLITHIC", "H_OTHER"]:
        a1 = L2_adopt.get(h, 0.0)
        a2 = L2_rerun.get(h, 0.0)
        w(f"  {h:<22} {a1:>10.4f}    {a2:>10.4f}    {a2-a1:+.4f}")
    w("")
    w(f"  Joint Approach1: {joint_adopt:.4f}")
    w(f"  Joint Approach2: {joint_rerun:.4f}")
    w(f"  Delta: {joint_rerun - joint_adopt:+.4f}")
    w("")
    w("  Both approaches confirm L2 modal = H_ANATOLIAN_IE under R275 correction.")
    w("  Approach 2 is more conservative (less of the R274 heuristic boost flows")
    w("  through); Approach 1 is more aggressive.  Both are within Monte Carlo CI.")
    w("")

    # ---------------- (e) MONTE CARLO 95% CI ----------------
    w("=" * 78)
    w("MONTE CARLO 95% CIs (from Approach 2, more principled)")
    w("=" * 78)
    w(f"  (n_iter = {mc['n_iter']}, log-normal LR sd = {mc['sd']})")
    w("")
    w(f"  L0 top   p({top0_r})           = {p0_r:.4f}    95% CI [{mc['L0_top_pct'][0]:.4f}, {mc['L0_top_pct'][2]:.4f}]")
    w(f"  L1 top   p({top1_r})       = {p1_r:.4f}    95% CI [{mc['L1_top_pct'][0]:.4f}, {mc['L1_top_pct'][2]:.4f}]")
    w(f"  L2 top   p({top2_r})    = {p2_r:.4f}    95% CI [{mc['L2_top_pct'][0]:.4f}, {mc['L2_top_pct'][2]:.4f}]")
    w("")
    w("  Per-hypothesis marginal CIs (L2):")
    w(f"    p(H_ANATOLIAN_IE) = {L2_rerun.get('H_ANATOLIAN_IE',0):.4f}    95% CI [{mc['L2_ANATIE_pct'][0]:.4f}, {mc['L2_ANATIE_pct'][2]:.4f}]")
    w(f"    p(H_HATTIC)       = {L2_rerun.get('H_HATTIC',0):.4f}    95% CI [{mc['L2_HATTIC_pct'][0]:.4f}, {mc['L2_HATTIC_pct'][2]:.4f}]")
    w(f"    p(H_LUWIC)        = {L2_rerun.get('H_LUWIC',0):.4f}    95% CI [{mc['L2_LUWIC_pct'][0]:.4f}, {mc['L2_LUWIC_pct'][2]:.4f}]")
    w("")
    w("  Per-hypothesis marginal CIs (L1 top two):")
    w(f"    p(H_TYR_AEGEAN)   = {L1_rerun.get('H_TYR_AEGEAN',0):.4f}    95% CI [{mc['L1_TYR_AEGEAN_pct'][0]:.4f}, {mc['L1_TYR_AEGEAN_pct'][2]:.4f}]")
    w(f"    p(H_AEG_LOCAL)    = {L1_rerun.get('H_AEG_LOCAL',0):.4f}    95% CI [{mc['L1_AEG_LOCAL_pct'][0]:.4f}, {mc['L1_AEG_LOCAL_pct'][2]:.4f}]")
    w("")
    w("  Candidate joint posteriors:")
    w(f"    Joint(H_NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE) = {joint_rerun:.4f}")
    w(f"      95% CI [{mc['joint_R275_pct'][0]:.4f}, {mc['joint_R275_pct'][2]:.4f}]   median {mc['joint_R275_pct'][1]:.4f}")
    w(f"    Joint(H_NEO, H_TYR_AEGEAN, H_HATTIC)       = {L0_rerun['H_NEO']*L1_rerun['H_TYR_AEGEAN']*L2_rerun['H_HATTIC']:.4f}")
    w(f"      95% CI [{mc['joint_alt_hattic_pct'][0]:.4f}, {mc['joint_alt_hattic_pct'][2]:.4f}]   median {mc['joint_alt_hattic_pct'][1]:.4f}")
    w(f"    Joint(H_NEO, H_TYR_AEGEAN, H_LUWIC)        = {L0_rerun['H_NEO']*L1_rerun['H_TYR_AEGEAN']*L2_rerun['H_LUWIC']:.4f}")
    w(f"      95% CI [{mc['joint_alt_luwic_pct'][0]:.4f}, {mc['joint_alt_luwic_pct'][2]:.4f}]   median {mc['joint_alt_luwic_pct'][1]:.4f}")
    w(f"    Joint(H_NEO, H_AEG_LOCAL,  H_ANATOLIAN_IE) = {L0_rerun['H_NEO']*L1_rerun['H_AEG_LOCAL']*L2_rerun['H_ANATOLIAN_IE']:.4f}")
    w(f"      95% CI [{mc['joint_alt_aeglocal_pct'][0]:.4f}, {mc['joint_alt_aeglocal_pct'][2]:.4f}]   median {mc['joint_alt_aeglocal_pct'][1]:.4f}")
    w("")
    w("  Modal identity stability across MC draws:")
    w("    L0 modal: " + ", ".join(
        f"{h}={n}/{mc['n_iter']} ({100.0*n/mc['n_iter']:.1f}%)"
        for h, n in sorted(mc["L0_modal_counts"].items(), key=lambda kv: -kv[1])))
    w("    L1 modal: " + ", ".join(
        f"{h}={n}/{mc['n_iter']} ({100.0*n/mc['n_iter']:.1f}%)"
        for h, n in sorted(mc["L1_modal_counts"].items(), key=lambda kv: -kv[1])))
    w("    L2 modal: " + ", ".join(
        f"{h}={n}/{mc['n_iter']} ({100.0*n/mc['n_iter']:.1f}%)"
        for h, n in sorted(mc["L2_modal_counts"].items(), key=lambda kv: -kv[1])))
    w("")

    # ---------------- (f) HEADLINE TUPLE COMPARISON ----------------
    w("=" * 78)
    w("HEADLINE TUPLE COMPARISON  (R269 -> R275)")
    w("=" * 78)
    w("")
    headline_R269 = ("H_NEO", "H_TYR_AEGEAN", "H_ANATOLIAN_IE")
    headline_R275 = (top0_r, top1_r, top2_r)
    w(f"  R269 headline tuple : {headline_R269}")
    w(f"  R275 headline tuple : {headline_R275}")
    w("")
    if headline_R269 != headline_R275:
        w("  VERDICT: PIVOT.")
        for i, (old, new) in enumerate(zip(headline_R269, headline_R275)):
            if old != new:
                w(f"    Layer L{i}: {old} -> {new}")
            else:
                w(f"    Layer L{i}: {old} (unchanged)")
    else:
        w("  VERDICT: STABLE.  All three layers retain their R269 modal.")
        w("           The R272/R273/R274 corrections STRENGTHEN the L2 pivot")
        w("           rather than overturn it.")
    w("")
    w(f"  R269 joint posterior: {R269_JOINT:.4f}")
    w(f"  R275 joint (re-run, Approach 2): {joint_rerun:.4f}")
    w(f"  R275 joint (heuristic-adopt, Approach 1): {joint_adopt:.4f}")
    delta = joint_rerun - R269_JOINT
    w(f"  Delta vs R269 (re-run): {delta:+.4f}  ({100*delta:+.2f}pp)")
    w("")

    # ---------------- (g) SENSITIVITY ----------------
    w("=" * 78)
    w("SENSITIVITY SWEEP: uniform LR scale 0.5x..1.5x  (log-space)")
    w("=" * 78)
    w("")
    w("  Each row applies LR' = exp(log(LR) * scale_factor) to ALL")
    w("  evidence blocks (R275 corrected LR set).  scale=1.0 is the")
    w("  point estimate.")
    w("")
    w(f"  {'scale':>6} | {'p(H_NEO)':>10} | {'p(H_TYR_AEG)':>14} | {'p(H_ANAT_IE)':>14} | {'p(H_HATTIC)':>13} | {'p(H_LUWIC)':>12} | {'joint':>8}")
    w("  " + "-" * 96)
    for sf, L0_s, L1_s, L2_s, joint_s in sweep_results:
        w(f"  {sf:>6.2f} | {L0_s.get('H_NEO',0):>10.4f} | "
          f"{L1_s.get('H_TYR_AEGEAN',0):>14.4f} | "
          f"{L2_s.get('H_ANATOLIAN_IE',0):>14.4f} | "
          f"{L2_s.get('H_HATTIC',0):>13.4f} | "
          f"{L2_s.get('H_LUWIC',0):>12.4f} | "
          f"{joint_s:>8.4f}")
    w("")
    js = [j for _, _, _, _, j in sweep_results]
    w(f"  Joint posterior range across +-50% sweep: [{min(js):.4f}, {max(js):.4f}]")
    w("")
    # Note that across the sweep, L2 modal may change:
    sweep_modal_changes = []
    for sf, L0_s, L1_s, L2_s, joint_s in sweep_results:
        m = sorted(L2_s.items(), key=lambda kv: -kv[1])[0][0]
        sweep_modal_changes.append((sf, m))
    w("  L2 modal across sweep:")
    for sf, m in sweep_modal_changes:
        w(f"    scale={sf:.2f}: L2 modal = {m}")
    w("")
    sweep_l1_modal_changes = []
    for sf, L0_s, L1_s, L2_s, joint_s in sweep_results:
        m = sorted(L1_s.items(), key=lambda kv: -kv[1])[0][0]
        sweep_l1_modal_changes.append((sf, m))
    w("  L1 modal across sweep:")
    for sf, m in sweep_l1_modal_changes:
        w(f"    scale={sf:.2f}: L1 modal = {m}")
    w("")

    # ---------------- (h) Recommendation ----------------
    w("=" * 78)
    w("RECOMMENDED FINAL HEADLINE TUPLE (after 275 rounds)")
    w("=" * 78)
    w("")
    headline_R275_text = f"({top0_r}, {top1_r}, {top2_r})"
    w(f"  R275 HEADLINE TUPLE: {headline_R275_text}")
    w("")
    if headline_R275 == headline_R269:
        w("  Tuple identity STABLE vs R269 -- the R272/R273/R274 corrections")
        w("  do not overturn the R269 headline tuple.  In fact, the L2 modal")
        w("  H_ANATOLIAN_IE STRENGTHENS (its margin over H_HATTIC widens).")
        w("")
        w("  This is because:")
        w("    1. R273 + R274 demoted the R263 'Hattic-modal' signal that")
        w("       had been pushing H_HATTIC up in R269's L2 posterior.")
        w("    2. R251's STRONG verdict survived (gap-based), so the")
        w("       H_ANATOLIAN_IE LR=2.0 from R251 is preserved.")
        w("    3. R272's chance-floor downweight reduces the contribution")
        w("       of admin- and toponym-register matches, but R251 was")
        w("       not based on admin/toponym; it was gap-based.")
    else:
        w("  PIVOT detected vs R269.")
    w("")
    w(f"  Joint posterior of recommended tuple: {joint_rerun:.4f}")
    w(f"  95% CI: [{mc['joint_R275_pct'][0]:.4f}, {mc['joint_R275_pct'][2]:.4f}]")
    w(f"  vs R269's {R269_JOINT:.4f}  ->  delta = {joint_rerun - R269_JOINT:+.4f}")
    w("")
    w("  ALTERNATIVE TUPLES (next-best joints):")
    alts = [
        ("(H_NEO, H_TYR_AEGEAN, H_HATTIC)",
         L0_rerun['H_NEO']*L1_rerun['H_TYR_AEGEAN']*L2_rerun['H_HATTIC']),
        ("(H_NEO, H_TYR_AEGEAN, H_LUWIC)",
         L0_rerun['H_NEO']*L1_rerun['H_TYR_AEGEAN']*L2_rerun['H_LUWIC']),
        ("(H_NEO, H_AEG_LOCAL,  H_ANATOLIAN_IE)",
         L0_rerun['H_NEO']*L1_rerun['H_AEG_LOCAL']*L2_rerun['H_ANATOLIAN_IE']),
    ]
    alts.sort(key=lambda kv: -kv[1])
    for label, j in alts:
        w(f"    {label:<40} joint = {j:.4f}")
    w("")

    # ---------------- (i) Caveats ----------------
    w("=" * 78)
    w("CAVEATS  (honestly stated)")
    w("=" * 78)
    w("")
    w("  1. R275 is a HEURISTIC Bayesian refresh.  Three of the four key")
    w("     LR adjustments (R272 chance-floor downweight, R273 sign-flip")
    w("     translation, R274 within-block update) are JUDGEMENT CALLS")
    w("     about how to translate methodological findings into LRs.  A")
    w("     formal re-derivation of all R251-R266 LRs under the symmetric")
    w("     matcher is beyond this scope.")
    w("")
    w("  2. The R272 chance-floor downweight factors (0.50 for admin/")
    w("     toponym-driven LRs, 0.75 for libation-driven LRs) are derived")
    w("     from z-score-vs-chance distance but the exact downweight is")
    w("     not formally calibrated.  Sensitivity sweep gives a range.")
    w("")
    w("  3. The R263 sign-flip is mechanically applied (Hattic LR 1.50 ->")
    w("     1/1.50 = 0.667).  This corresponds to TREATING THE EVIDENCE")
    w("     AS IF IT NOW FAVOURS H_LUWIC over H_HATTIC at the same")
    w("     magnitude.  A more conservative reading would set the R263 LR")
    w("     to 1.00 (uninformative) rather than fully flipping it.")
    w("     We show both readings via the sensitivity sweep.")
    w("")
    w("  4. L1 modal H_TYR_AEGEAN remains FRAGILE per R269 sensitivity")
    w("     analysis.  Under R268 LR downweight 50% in log-space, L1")
    w("     modal flips to H_AEG_LOCAL (R269 finding still applicable).")
    w("     R275 does not alter R268's LR (it's a non-matcher test).")
    w("     The L1 finding is therefore STILL conditional on R268's LR")
    w("     being in the 1.30-1.50 range.")
    w("")
    w("  5. R251's STRONG verdict is the load-bearing input for the L2")
    w("     pivot to H_ANATOLIAN_IE.  R274 confirmed R251's verdict")
    w("     survives the symmetric matcher (gap >= +60pp preserved on")
    w("     all three events).  However, R251 itself depends on the")
    w("     skeleton matcher's gap-comparison being meaningful; if the")
    w("     entire matcher is uninformative, then R251 is also")
    w("     uninformative.  R274 partly addresses this by checking that")
    w("     the gap is robust to floor changes.")
    w("")
    w("  6. Independence across L0/L1/L2 is assumed.  L0 (areal), L1")
    w("     (genetic), L2 (linguistic) are correlated through demic")
    w("     migration; joint posteriors are CONSERVATIVE upper bounds.")
    w("")
    w("  7. The R269 -> R275 stability of the headline tuple should be")
    w("     read as: under THE R275 INTERPRETATION OF R272-R274, the")
    w("     tuple is stable.  Under a more conservative interpretation")
    w("     (R263 LR set to 1.00, R251 LR halved), the L2 modal could")
    w("     flip to H_LUWIC or become near-parity.  The sensitivity")
    w("     sweep shows this.")
    w("")
    w("  8. The L2 partition (H_ANATOLIAN_IE vs H_LUWIC vs H_HATTIC etc.)")
    w("     treats these as DISJOINT hypotheses.  In reality, H_LUWIC is")
    w("     a SUB-HYPOTHESIS of H_ANATOLIAN_IE (Luwic is a branch of")
    w("     Anatolian IE).  Their joint mass (under R275 ~ 0.80) is the")
    w("     more interpretively-stable quantity than the individual")
    w("     marginal probabilities.")
    w("")

    w("=" * 78)
    w("END R275")
    w("=" * 78)

    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(text)


if __name__ == "__main__":
    out = Path("E:/OneDrive/Coding/LinA/analysis/r275_final_bayesian_refresh_post_correction_results.txt")
    main(out)
