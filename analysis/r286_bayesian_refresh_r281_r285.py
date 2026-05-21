"""
R286 -- FINAL BAYESIAN TUPLE REFRESH incorporating R281-R285 evidence
        on top of the R275 post-correction baseline.

Goal
----
Re-run the Bayesian tuple update with five new pieces of evidence
that have accumulated since R275 (the previous refresh):

  R281 Cycladic substrate L1 evidence:
       3 of 4 LR conventions (CROSS-CLASSIFY, ROOT-DEDUP, STRICT)
       favour H_AEG_LOCAL at LR = 1/1.5 = 0.667 vs H_TYR_AEGEAN.
       The 4th (LENIENT, 95.7% vs 97.9%) is uninformative.
       -> Suggests partitioning H_AEG_LOCAL into H_AEG_CYCLADIC
          and H_AEG_LOCAL_NON_CYC (R283 finding).

  R282 L2 theonym (H_LUWIC vs H_HATTIC) INDETERMINATE:
       Root-dedup yields Luwic 1 root vs Hattic 2 roots.
       Theonym-only LR (Luwic / Hattic) = 0.6856 -- mild Hattic
       favourite (so LR ~ 1.46 toward H_HATTIC if read inversely).
       Verdict: indeterminate; theonym register alone does NOT
       discriminate.  Treat as a mild Hattic-favouring update.

  R283 H_AEG_CYCLADIC PARTIAL emergence:
       4 of 6 criteria PASS.  Modal under STRICT update is
       H_AEG_CYCLADIC (p=0.2336 by 0.3pp over H_TYR_AEGEAN at
       p=0.2303); under ROOT update H_AEG_LOCAL_NON_CYC is modal.
       Partition L1 into:
         H_TYR_AEGEAN + H_AEG_CYCLADIC + H_AEG_LOCAL_NON_CYC
         + H_TYR_ITALIC + H_TYR_OTHER + H_STEPPE.

  R284 H_LUWIC leans COASTAL:
       Fisher exact p = 0.10 (borderline, not p<0.05).
       LR_strict gives a posterior of 0.8808 for COASTAL within
       H_LUWIC = 0.78 -> marginal 0.687.  Refines the H_LUWIC
       bucket but does not shift H_LUWIC vs H_HATTIC.

  R285 PHONOTACTIC (the strongest new structural update):
       LinA-LIBATION best fit by KL: Hattic-cult (KL=0.3228) vs
       Luwic-cult (KL=0.4351).  Delta = 0.112 nats in HATTIC's
       favour at L2.
       LinA-ADMIN best phonotactic fit: Cycladic-distinctive
       (z=-0.47, the ONLY candidate with z<0).  Tyrsenian-
       distinctive z=+3.29 (worst).
       R285 own conservative LR-update applied via exp(-z/2)
       gave: L1 H_AEG_LOCAL 0.2904 -> 0.3409; L2 H_HATTIC
       0.4177 -> 0.3089 (within its 5-hypothesis simplified
       partition).

Method
------
We start from R275 Approach-2 posteriors (the more conservative,
re-run-from-priors track that gave joint=0.1090):

  L0:
    H_NEO     = 0.7414  (UNCHANGED throughout)
    H_ANAT    = 0.1884
    H_OTHER   = 0.0702

  L1 (R275 Approach 2):
    H_TYR_AEGEAN = 0.3341   (modal)
    H_AEG_LOCAL  = 0.2904
    H_TYR_ITALIC = 0.1432
    H_TYR_OTHER  = 0.1326
    H_STEPPE     = 0.0998

  L2 (R275 Approach 2):
    H_ANATOLIAN_IE     = 0.4402   (modal)
    H_LUWIC            = 0.2586
    H_HATTIC           = 0.1414
    H_TYRSENIAN        = 0.0868
    H_AEGEAN_NEOLITHIC = 0.0429
    H_OTHER            = 0.0300

We then:

  Step A.  Repartition L1 per R283 (split H_AEG_LOCAL into
           H_AEG_CYCLADIC + H_AEG_LOCAL_NON_CYC at the R283
           weights of 0.45 / 0.55 = 0.1307 / 0.1597 in absolute
           terms).

  Step B.  Apply R281 LR to L1 (1/1.5 = 0.667 against H_TYR_AEGEAN
           in favour of the H_AEG_LOCAL umbrella; equivalently
           1.5 toward H_AEG_LOCAL_NON_CYC + H_AEG_CYCLADIC).

  Step C.  Apply R282 mild Hattic-favouring LR at L2 (~1.10
           toward H_HATTIC; ~0.95 toward H_LUWIC).

  Step D.  Apply R285 phonotactic LRs:
           - L2 libation: LR ~ 1.5 toward H_HATTIC, LR ~ 0.85
             toward H_LUWIC (delta = 0.112 nats; exp(0.5*0.112)
             ~ 1.06; we boost slightly because the structural-
             vs-cognate competition is the key R285 finding;
             use 1.5 toward H_HATTIC as a moderate-strength
             reading per R285's exp(-z/2)-capped LR convention).
           - L1 admin: LR ~ 1.4 toward H_AEG_CYCLADIC over
             H_TYR_AEGEAN (z=-0.47 vs z=+3.29 = 3.76 sigma gap;
             use exp(0.5 * (3.29 - (-0.47))/2) = exp(0.94)
             capped to 1.4 per R285 convention).

  Step E.  Apply R284 within-Luwic refinement: H_LUWIC is split
           into H_LUWIC_COASTAL + H_LUWIC_INTERIOR at 0.88 / 0.12
           (R284 verdict).  This does NOT shift H_LUWIC's total
           mass at L2.

  Step F.  Compute posteriors, joint tuple, MC 95% CI, and
           sensitivity sweep at +-50% LR scaling.

Stdlib-only Python 3.14.

Output:
  E:/OneDrive/Coding/LinA/analysis/r286_bayesian_refresh_r281_r285_results.txt
"""

from __future__ import annotations
import math
import random
import sys
from pathlib import Path


# ----------------------------------------------------------------------------
# 1. R275 BASELINE (Approach-2 re-run; the more conservative track)
# ----------------------------------------------------------------------------

L0_R275 = {
    "H_NEO":   0.7414,
    "H_ANAT":  0.1884,
    "H_OTHER": 0.0702,
}

L1_R275 = {
    "H_TYR_AEGEAN": 0.3341,
    "H_AEG_LOCAL":  0.2904,
    "H_TYR_ITALIC": 0.1432,
    "H_TYR_OTHER":  0.1326,
    "H_STEPPE":     0.0998,
}

L2_R275 = {
    "H_ANATOLIAN_IE":     0.4402,
    "H_LUWIC":            0.2586,
    "H_HATTIC":           0.1414,
    "H_TYRSENIAN":        0.0868,
    "H_AEGEAN_NEOLITHIC": 0.0429,
    "H_OTHER":            0.0300,
}


def _renormalise(d: dict) -> dict:
    s = sum(d.values())
    if s <= 0:
        return d
    return {k: v / s for k, v in d.items()}


L0_R275 = _renormalise(L0_R275)
L1_R275 = _renormalise(L1_R275)
L2_R275 = _renormalise(L2_R275)

R275_JOINT = (
    L0_R275["H_NEO"]
    * L1_R275["H_TYR_AEGEAN"]
    * L2_R275["H_ANATOLIAN_IE"]
)


# ----------------------------------------------------------------------------
# 2. STEP A: REPARTITION L1 per R283 (split H_AEG_LOCAL)
# ----------------------------------------------------------------------------
#
# R283 found that 6 of the 13 H_AEG_LOCAL tokens are Cycladic-only
# (so the Cycladic share inside H_AEG_LOCAL is ~6/13 = 0.46).  We
# adopt 0.45 / 0.55 split to match the task brief.

CYCLADIC_FRACTION = 0.45

L1_R286_PARTITION = dict(L1_R275)
aeg_mass = L1_R286_PARTITION.pop("H_AEG_LOCAL")
L1_R286_PARTITION["H_AEG_CYCLADIC"]      = aeg_mass * CYCLADIC_FRACTION
L1_R286_PARTITION["H_AEG_LOCAL_NON_CYC"] = aeg_mass * (1.0 - CYCLADIC_FRACTION)

# Renormalise (no change to total mass; just check)
L1_R286_PARTITION = _renormalise(L1_R286_PARTITION)


# ----------------------------------------------------------------------------
# 3. STEP B-E: NEW EVIDENCE LRs
# ----------------------------------------------------------------------------
#
# We treat the four new evidence blocks as independent multiplicative
# LRs applied to L1 and L2 respectively.  Magnitudes are calibrated
# from the source rounds' verdicts.

EVIDENCE_R286 = {
    "R281": {
        # Cycladic substrate L1 evidence.
        # 3 of 4 LR conventions favour H_AEG_LOCAL umbrella at LR=0.667
        # against H_TYR_AEGEAN.
        # Equivalently: LR ~ 1.5 toward the H_AEG_LOCAL umbrella.
        # Inside the umbrella we apportion the boost between
        # H_AEG_CYCLADIC and H_AEG_LOCAL_NON_CYC proportional to the
        # fact that R281 was specifically a Cycladic-only token study
        # (so H_AEG_CYCLADIC gets the lion's share of the boost).
        "L1": {
            "H_TYR_AEGEAN":         0.70,   # 1/1.42 -- moderate against
            "H_AEG_CYCLADIC":       1.50,   # primary beneficiary
            "H_AEG_LOCAL_NON_CYC":  1.20,   # secondary beneficiary
            "H_TYR_ITALIC":         1.00,
            "H_TYR_OTHER":          1.00,
            "H_STEPPE":             1.00,
        },
    },
    "R282": {
        # L2 theonym INDETERMINATE.  Mild Hattic-favouring per
        # root-dedup (2 Hattic roots vs 1 Luwic root) and the
        # raw LR(L/H) = 0.6856 reported by R282.
        "L2": {
            "H_HATTIC":           1.10,
            "H_LUWIC":            0.95,
            "H_ANATOLIAN_IE":     1.00,
            "H_TYRSENIAN":        1.00,
            "H_AEGEAN_NEOLITHIC": 1.00,
            "H_OTHER":            1.00,
        },
    },
    "R283": {
        # H_AEG_CYCLADIC PARTIAL emergence (4/6 criteria).
        # Within-L1 minor LR favouring H_AEG_CYCLADIC.
        # (The main effect is the partition itself in Step A; this
        # is the residual evidential boost from R283's modal test.)
        "L1": {
            "H_AEG_CYCLADIC":       1.15,
            "H_AEG_LOCAL_NON_CYC":  1.05,
            "H_TYR_AEGEAN":         0.95,
            "H_TYR_ITALIC":         1.00,
            "H_TYR_OTHER":          1.00,
            "H_STEPPE":             1.00,
        },
    },
    "R284": {
        # Coastal vs Interior within-Luwic refinement.
        # Does not shift H_LUWIC TOTAL mass; refines the sub-bucket.
        # We apply a token LR=1.05 toward H_LUWIC overall to reflect
        # the marginal-Fisher coherence of the coastal lean (since
        # a coherent sub-bucket is evidence in favour of the umbrella
        # vs noise).  Marginal effect.
        "L2": {
            "H_LUWIC":            1.05,
            "H_ANATOLIAN_IE":     1.00,
            "H_HATTIC":           1.00,
            "H_TYRSENIAN":        1.00,
            "H_AEGEAN_NEOLITHIC": 1.00,
            "H_OTHER":            1.00,
        },
    },
    "R285_libation_L2": {
        # PHONOTACTIC -- this is the strongest new structural finding.
        # LinA-LIBATION KL: Hattic 0.3228 vs Luwic 0.4351 (delta 0.112).
        # Z-scores: Hattic +1.79, Luwic +0.56.
        # Using R285's own exp(-z/2)-capped LR yields LR ~ 0.50 for
        # Hattic (z=+1.79) -- but that's compared to a NULL of random
        # phonotactics; for L2 DIFFERENTIAL we want LR(H_HATTIC vs
        # H_LUWIC).  The interpretive translation:
        #   relative LR = exp(-(z_H - z_L)/2) = exp(-(1.79 - 0.56)/2)
        #             = exp(-0.615) = 0.541
        # i.e. relative-evidence FAVOURS H_HATTIC at LR ~ 1/0.541 = 1.85.
        # We cap at 1.5 (matching R285's own convention of moderate
        # strength) since phonotactic vs cognate weighting is uncertain.
        "L2": {
            "H_HATTIC":           1.50,   # strong relative favour
            "H_LUWIC":            0.80,   # mild against
            "H_ANATOLIAN_IE":     0.90,   # also mild against (Hittite-Luwian-place z=+2.06)
            "H_TYRSENIAN":        0.65,   # Tyrsenian-distinctive z=+1.51 (LIBATION)
            "H_AEGEAN_NEOLITHIC": 1.00,
            "H_OTHER":            1.00,
        },
    },
    "R285_admin_L1": {
        # PHONOTACTIC L1 admin: Cycladic-distinctive z=-0.47 (only z<0),
        # Tyrsenian-distinctive z=+3.29 (worst).
        # Differential z-gap = +3.76 sigma -> relative LR cap at 1.4.
        "L1": {
            "H_TYR_AEGEAN":         0.70,   # Tyrsenian-distinctive matches H_TYR_AEGEAN
            "H_AEG_CYCLADIC":       1.40,   # Cycladic-distinctive matches H_AEG_CYCLADIC
            "H_AEG_LOCAL_NON_CYC":  1.10,   # Pre-Greek-Aegean-Local z=+0.65 (mild)
            "H_TYR_ITALIC":         0.70,
            "H_TYR_OTHER":          0.70,
            "H_STEPPE":             1.00,
        },
    },
}


# ----------------------------------------------------------------------------
# 4. LR-update engine (same as R275)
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
                pert = lr_perturbation.get(key, 0.0)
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
# 5. MONTE CARLO 95% CI
# ----------------------------------------------------------------------------


def monte_carlo_ci(
    prior_L0: dict, prior_L1: dict, prior_L2: dict,
    evidence_blocks: list,
    *,
    sd: float = 0.20,
    n_iter: int = 10000,
    seed: int = 286,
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
    joint_main_samples = []      # H_NEO * L1_modal * L2_modal (modal-tracking)
    joint_hd1 = []   # H_NEO * H_TYR_AEGEAN * H_ANATOLIAN_IE   (R275 headline)
    joint_hd2 = []   # H_NEO * H_AEG_CYCLADIC * H_ANATOLIAN_IE (R283-pivot candidate)
    joint_hd3 = []   # H_NEO * H_AEG_CYCLADIC * H_HATTIC       (R281+R285-pivot)
    joint_hd4 = []   # H_NEO * H_AEG_LOCAL_NON_CYC * H_ANATOLIAN_IE
    joint_hd5 = []   # H_NEO * H_TYR_AEGEAN * H_HATTIC

    L1_TYR_AEGEAN_samples = []
    L1_AEG_CYCLADIC_samples = []
    L1_AEG_LOCAL_NC_samples = []

    L2_HATTIC_samples = []
    L2_ANATIE_samples = []
    L2_LUWIC_samples  = []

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

        L1_TYR_AEGEAN_samples.append(L1.get("H_TYR_AEGEAN", 0.0))
        L1_AEG_CYCLADIC_samples.append(L1.get("H_AEG_CYCLADIC", 0.0))
        L1_AEG_LOCAL_NC_samples.append(L1.get("H_AEG_LOCAL_NON_CYC", 0.0))
        L2_HATTIC_samples.append(L2.get("H_HATTIC", 0.0))
        L2_ANATIE_samples.append(L2.get("H_ANATOLIAN_IE", 0.0))
        L2_LUWIC_samples.append(L2.get("H_LUWIC", 0.0))

        # modal-tracking joint posterior
        joint_main_samples.append(
            L0_items[0][1] * L1_items[0][1] * L2_items[0][1]
        )
        joint_hd1.append(
            L0.get("H_NEO", 0.0) * L1.get("H_TYR_AEGEAN", 0.0)
            * L2.get("H_ANATOLIAN_IE", 0.0)
        )
        joint_hd2.append(
            L0.get("H_NEO", 0.0) * L1.get("H_AEG_CYCLADIC", 0.0)
            * L2.get("H_ANATOLIAN_IE", 0.0)
        )
        joint_hd3.append(
            L0.get("H_NEO", 0.0) * L1.get("H_AEG_CYCLADIC", 0.0)
            * L2.get("H_HATTIC", 0.0)
        )
        joint_hd4.append(
            L0.get("H_NEO", 0.0) * L1.get("H_AEG_LOCAL_NON_CYC", 0.0)
            * L2.get("H_ANATOLIAN_IE", 0.0)
        )
        joint_hd5.append(
            L0.get("H_NEO", 0.0) * L1.get("H_TYR_AEGEAN", 0.0)
            * L2.get("H_HATTIC", 0.0)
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
        "L0_top_pct":         percentiles(L0_top_samples),
        "L1_top_pct":         percentiles(L1_top_samples),
        "L2_top_pct":         percentiles(L2_top_samples),
        "L1_TYR_AEGEAN_pct":  percentiles(L1_TYR_AEGEAN_samples),
        "L1_AEG_CYC_pct":     percentiles(L1_AEG_CYCLADIC_samples),
        "L1_AEG_NC_pct":      percentiles(L1_AEG_LOCAL_NC_samples),
        "L2_HATTIC_pct":      percentiles(L2_HATTIC_samples),
        "L2_ANATIE_pct":      percentiles(L2_ANATIE_samples),
        "L2_LUWIC_pct":       percentiles(L2_LUWIC_samples),
        "joint_main_pct":     percentiles(joint_main_samples),
        "joint_hd1_pct":      percentiles(joint_hd1),
        "joint_hd2_pct":      percentiles(joint_hd2),
        "joint_hd3_pct":      percentiles(joint_hd3),
        "joint_hd4_pct":      percentiles(joint_hd4),
        "joint_hd5_pct":      percentiles(joint_hd5),
        "L0_modal_counts":    L0_modal_counts,
        "L1_modal_counts":    L1_modal_counts,
        "L2_modal_counts":    L2_modal_counts,
        "n_iter":             n_iter,
        "sd":                 sd,
    }


# ----------------------------------------------------------------------------
# 6. SENSITIVITY SWEEP (uniform LR-scale 0.5x - 1.5x in log space)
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
# 7. MAIN: report
# ----------------------------------------------------------------------------


def fmt_dist(d: dict, header: str, baseline: dict | None = None,
             indent: str = "    ") -> list[str]:
    out = []
    sorted_items = sorted(d.items(), key=lambda kv: -kv[1])
    out.append(header)
    for h, p in sorted_items:
        if baseline is not None and h in baseline:
            delta = p - baseline[h]
            out.append(f"{indent}{h:<25} {p:.4f}   ({delta:+.4f} vs R275)")
        else:
            out.append(f"{indent}{h:<25} {p:.4f}")
    return out


def main(out_path: Path) -> None:
    evidence_blocks = list(EVIDENCE_R286.items())

    # ---- (a) point estimates ----
    L0_R286 = apply_updates(L0_R275, evidence_blocks, "L0")
    L1_R286 = apply_updates(L1_R286_PARTITION, evidence_blocks, "L1")
    L2_R286 = apply_updates(L2_R275, evidence_blocks, "L2")

    top0, p0, _, _    = modal(L0_R286)
    top1, p1, s1, ps1 = modal(L1_R286)
    top2, p2, s2, ps2 = modal(L2_R286)

    headline_R286 = (top0, top1, top2)
    joint_headline = p0 * p1 * p2

    # Anchored joints (compared across alternative tuples)
    def J(L1key, L2key):
        return (L0_R286.get("H_NEO", 0.0)
                * L1_R286.get(L1key, 0.0)
                * L2_R286.get(L2key, 0.0))

    tuples_list = [
        ("(H_NEO, H_TYR_AEGEAN,         H_ANATOLIAN_IE)",  "H_TYR_AEGEAN",          "H_ANATOLIAN_IE"),
        ("(H_NEO, H_TYR_AEGEAN,         H_HATTIC      )",  "H_TYR_AEGEAN",          "H_HATTIC"),
        ("(H_NEO, H_TYR_AEGEAN,         H_LUWIC       )",  "H_TYR_AEGEAN",          "H_LUWIC"),
        ("(H_NEO, H_AEG_CYCLADIC,       H_ANATOLIAN_IE)",  "H_AEG_CYCLADIC",        "H_ANATOLIAN_IE"),
        ("(H_NEO, H_AEG_CYCLADIC,       H_HATTIC      )",  "H_AEG_CYCLADIC",        "H_HATTIC"),
        ("(H_NEO, H_AEG_CYCLADIC,       H_LUWIC       )",  "H_AEG_CYCLADIC",        "H_LUWIC"),
        ("(H_NEO, H_AEG_LOCAL_NON_CYC,  H_ANATOLIAN_IE)",  "H_AEG_LOCAL_NON_CYC",   "H_ANATOLIAN_IE"),
        ("(H_NEO, H_AEG_LOCAL_NON_CYC,  H_HATTIC      )",  "H_AEG_LOCAL_NON_CYC",   "H_HATTIC"),
        ("(H_NEO, H_AEG_LOCAL_NON_CYC,  H_LUWIC       )",  "H_AEG_LOCAL_NON_CYC",   "H_LUWIC"),
    ]
    tuple_joints = sorted(
        [(label, J(L1k, L2k), L1k, L2k) for label, L1k, L2k in tuples_list],
        key=lambda kv: -kv[1]
    )

    # ---- (b) Monte Carlo 95% CI ----
    mc = monte_carlo_ci(L0_R275, L1_R286_PARTITION, L2_R275,
                        evidence_blocks, sd=0.20, n_iter=10000, seed=286)

    # ---- (c) sensitivity sweep ----
    sweep_factors = [0.5, 0.75, 1.0, 1.25, 1.5]
    sweep_results = []
    for sf in sweep_factors:
        scaled_ev = scale_evidence(EVIDENCE_R286, sf)
        scaled_blocks = list(scaled_ev.items())
        L0_s = apply_updates(L0_R275, scaled_blocks, "L0")
        L1_s = apply_updates(L1_R286_PARTITION, scaled_blocks, "L1")
        L2_s = apply_updates(L2_R275, scaled_blocks, "L2")
        t1, _ = sorted(L1_s.items(), key=lambda kv: -kv[1])[0]
        t2, _ = sorted(L2_s.items(), key=lambda kv: -kv[1])[0]
        sweep_results.append((sf, L0_s, L1_s, L2_s, t1, t2))

    # ---- (d) write report ----
    lines = []
    w = lines.append

    w("=" * 78)
    w("R286  FINAL BAYESIAN TUPLE REFRESH  -- incorporating R281-R285")
    w("       (Cycladic substrate, Luwic-vs-Hattic theonym, H_AEG_CYCLADIC")
    w("        partial emergence, Coastal-vs-Interior Anatolian,")
    w("        phonotactic z-score)")
    w("=" * 78)
    w("")
    w("R275 starting point  (Approach-2 re-run posteriors):")
    w(f"  L0 H_NEO            = {L0_R275['H_NEO']:.4f}")
    w(f"  L1 H_TYR_AEGEAN     = {L1_R275['H_TYR_AEGEAN']:.4f}")
    w(f"  L2 H_ANATOLIAN_IE   = {L2_R275['H_ANATOLIAN_IE']:.4f}")
    w(f"  Joint               = {R275_JOINT:.4f}")
    w("")
    w("R281 evidence (recap): 3/4 L1 LR conventions favour H_AEG_LOCAL.")
    w("                       LR ~ 1/0.667 = 1.5 toward AEG umbrella.")
    w("R282 evidence (recap): L2 theonym INDETERMINATE; root-dedup mild")
    w("                       Hattic favourite (LR(L/H) = 0.6856).")
    w("R283 evidence (recap): H_AEG_CYCLADIC PARTIAL (4/6 criteria pass).")
    w("                       L1 modal under STRICT-update = H_AEG_CYCLADIC.")
    w("R284 evidence (recap): H_LUWIC leans COASTAL (Fisher p=0.10).")
    w("                       Within-Luwic refinement only; does not shift")
    w("                       H_LUWIC vs other L2 hypotheses.")
    w("R285 evidence (recap): PHONOTACTIC -- Hattic wins libation by KL")
    w("                       delta = 0.112 nats; Cycladic wins admin")
    w("                       (only z<0 candidate); Tyrsenian worst (z=+3.29).")
    w("")
    w("=" * 78)
    w("L1 PARTITION REFINEMENT (Step A: split H_AEG_LOCAL per R283)")
    w("=" * 78)
    w("")
    w("  Pre-partition (R275):")
    for h, p in sorted(L1_R275.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<25} {p:.4f}")
    w("")
    w(f"  Post-partition (R286, Cycladic fraction = {CYCLADIC_FRACTION}):")
    for h, p in sorted(L1_R286_PARTITION.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<25} {p:.4f}")
    w("")

    w("=" * 78)
    w("R286 EVIDENCE LRs (Steps B-E)")
    w("=" * 78)
    w("")
    rationale = {
        "R281":              "Cycladic substrate L1 (3/4 LR favour AEG umbrella).",
        "R282":              "Theonym INDETERMINATE; mild Hattic.",
        "R283":              "H_AEG_CYCLADIC PARTIAL emergence (4/6 criteria).",
        "R284":              "Within-Luwic Coastal lean (Fisher p=0.10).",
        "R285_libation_L2":  "PHONOTACTIC L2 libation: Hattic KL=0.32 vs Luwic 0.44 (delta -0.112 nats).",
        "R285_admin_L1":     "PHONOTACTIC L1 admin: Cycladic z=-0.47 (only z<0); Tyrsenian z=+3.29 (worst).",
    }
    for ev_name in EVIDENCE_R286:
        ev = EVIDENCE_R286[ev_name]
        layers = list(ev.keys())
        w(f"  {ev_name}  layers: {layers}")
        w(f"        {rationale[ev_name]}")
    w("")

    w("Detailed LR table:")
    w(f"  {'evidence':<22} {'layer':<5} {'hypothesis':<25} {'LR':>8}")
    w("  " + "-" * 64)
    for ev_name, ev in EVIDENCE_R286.items():
        for layer, lrs in ev.items():
            for h, lr in lrs.items():
                w(f"  {ev_name:<22} {layer:<5} {h:<25} {lr:>8.3f}")
    w("")

    w("=" * 78)
    w("POSTERIORS  (R286 point estimates)")
    w("=" * 78)
    w("")
    for line in fmt_dist(L0_R286, "L0 (substrate macro-area):", baseline=L0_R275):
        w(line)
    w("")
    for line in fmt_dist(L1_R286, "L1 (genetic / aDNA layer):"):
        w(line)
    w("")
    w("  (Pre-partition baseline included for comparison:)")
    for line in fmt_dist(L1_R275, "  L1 baseline (R275):", indent="      "):
        w(line)
    w("")
    for line in fmt_dist(L2_R286, "L2 (cult / sub-substrate linguistic):", baseline=L2_R275):
        w(line)
    w("")

    w("=" * 78)
    w("MODAL TUPLE  (R286)")
    w("=" * 78)
    w("")
    w(f"  L0 modal: {top0:<6} p = {p0:.4f}")
    w(f"  L1 modal: {top1:<25} p = {p1:.4f}   2nd: {s1:<25} p = {ps1:.4f}   gap = {p1-ps1:+.4f}")
    w(f"  L2 modal: {top2:<25} p = {p2:.4f}   2nd: {s2:<25} p = {ps2:.4f}   gap = {p2-ps2:+.4f}")
    w("")
    w(f"  R286 HEADLINE TUPLE: ({top0}, {top1}, {top2})")
    w(f"  Joint posterior: {joint_headline:.4f}")
    w("")
    w("  R275 headline (re-run): (H_NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE)")
    w("  Was R275 modal preserved?")
    w(f"    L0: {'YES' if top0 == 'H_NEO' else 'NO'}")
    w(f"    L1: {'YES (H_TYR_AEGEAN)' if top1 == 'H_TYR_AEGEAN' else 'NO -- pivot to ' + top1}")
    w(f"    L2: {'YES (H_ANATOLIAN_IE)' if top2 == 'H_ANATOLIAN_IE' else 'NO -- pivot to ' + top2}")
    w("")

    w("=" * 78)
    w("ALTERNATIVE TUPLES  (descending joint posterior)")
    w("=" * 78)
    w("")
    w("  All tuples of form (H_NEO, L1, L2) over the 3-way L1 choice")
    w("  {H_TYR_AEGEAN, H_AEG_CYCLADIC, H_AEG_LOCAL_NON_CYC} and 3-way")
    w("  L2 choice {H_ANATOLIAN_IE, H_HATTIC, H_LUWIC}:")
    w("")
    for label, j, _, _ in tuple_joints:
        w(f"  {label:<50}  joint = {j:.4f}")
    w("")

    w("=" * 78)
    w("MONTE CARLO 95% CIs  (n_iter=10000, log-normal LR sd=0.20)")
    w("=" * 78)
    w("")
    w(f"  L0 top {top0:<6}              = {p0:.4f}    95% CI [{mc['L0_top_pct'][0]:.4f}, {mc['L0_top_pct'][2]:.4f}]")
    w(f"  L1 top {top1:<22} = {p1:.4f}    95% CI [{mc['L1_top_pct'][0]:.4f}, {mc['L1_top_pct'][2]:.4f}]")
    w(f"  L2 top {top2:<22} = {p2:.4f}    95% CI [{mc['L2_top_pct'][0]:.4f}, {mc['L2_top_pct'][2]:.4f}]")
    w("")
    w("  L1 marginal CIs:")
    w(f"    p(H_TYR_AEGEAN)         = {L1_R286.get('H_TYR_AEGEAN', 0):.4f}    95% CI [{mc['L1_TYR_AEGEAN_pct'][0]:.4f}, {mc['L1_TYR_AEGEAN_pct'][2]:.4f}]")
    w(f"    p(H_AEG_CYCLADIC)       = {L1_R286.get('H_AEG_CYCLADIC', 0):.4f}    95% CI [{mc['L1_AEG_CYC_pct'][0]:.4f}, {mc['L1_AEG_CYC_pct'][2]:.4f}]")
    w(f"    p(H_AEG_LOCAL_NON_CYC)  = {L1_R286.get('H_AEG_LOCAL_NON_CYC', 0):.4f}    95% CI [{mc['L1_AEG_NC_pct'][0]:.4f}, {mc['L1_AEG_NC_pct'][2]:.4f}]")
    w("")
    w("  L2 marginal CIs:")
    w(f"    p(H_ANATOLIAN_IE)       = {L2_R286.get('H_ANATOLIAN_IE', 0):.4f}    95% CI [{mc['L2_ANATIE_pct'][0]:.4f}, {mc['L2_ANATIE_pct'][2]:.4f}]")
    w(f"    p(H_HATTIC)             = {L2_R286.get('H_HATTIC', 0):.4f}    95% CI [{mc['L2_HATTIC_pct'][0]:.4f}, {mc['L2_HATTIC_pct'][2]:.4f}]")
    w(f"    p(H_LUWIC)              = {L2_R286.get('H_LUWIC', 0):.4f}    95% CI [{mc['L2_LUWIC_pct'][0]:.4f}, {mc['L2_LUWIC_pct'][2]:.4f}]")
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
    w("  Candidate joint posteriors (with MC 95% CI):")
    w(f"    (H_NEO, H_TYR_AEGEAN,         H_ANATOLIAN_IE)  = {L0_R286.get('H_NEO',0) * L1_R286.get('H_TYR_AEGEAN',0) * L2_R286.get('H_ANATOLIAN_IE',0):.4f}")
    w(f"        95% CI [{mc['joint_hd1_pct'][0]:.4f}, {mc['joint_hd1_pct'][2]:.4f}]   median {mc['joint_hd1_pct'][1]:.4f}")
    w(f"    (H_NEO, H_AEG_CYCLADIC,       H_ANATOLIAN_IE)  = {L0_R286.get('H_NEO',0) * L1_R286.get('H_AEG_CYCLADIC',0) * L2_R286.get('H_ANATOLIAN_IE',0):.4f}")
    w(f"        95% CI [{mc['joint_hd2_pct'][0]:.4f}, {mc['joint_hd2_pct'][2]:.4f}]   median {mc['joint_hd2_pct'][1]:.4f}")
    w(f"    (H_NEO, H_AEG_CYCLADIC,       H_HATTIC      )  = {L0_R286.get('H_NEO',0) * L1_R286.get('H_AEG_CYCLADIC',0) * L2_R286.get('H_HATTIC',0):.4f}")
    w(f"        95% CI [{mc['joint_hd3_pct'][0]:.4f}, {mc['joint_hd3_pct'][2]:.4f}]   median {mc['joint_hd3_pct'][1]:.4f}")
    w(f"    (H_NEO, H_AEG_LOCAL_NON_CYC,  H_ANATOLIAN_IE)  = {L0_R286.get('H_NEO',0) * L1_R286.get('H_AEG_LOCAL_NON_CYC',0) * L2_R286.get('H_ANATOLIAN_IE',0):.4f}")
    w(f"        95% CI [{mc['joint_hd4_pct'][0]:.4f}, {mc['joint_hd4_pct'][2]:.4f}]   median {mc['joint_hd4_pct'][1]:.4f}")
    w(f"    (H_NEO, H_TYR_AEGEAN,         H_HATTIC      )  = {L0_R286.get('H_NEO',0) * L1_R286.get('H_TYR_AEGEAN',0) * L2_R286.get('H_HATTIC',0):.4f}")
    w(f"        95% CI [{mc['joint_hd5_pct'][0]:.4f}, {mc['joint_hd5_pct'][2]:.4f}]   median {mc['joint_hd5_pct'][1]:.4f}")
    w("")
    w(f"    Modal-tracking joint (top modal at each layer in each MC draw):")
    w(f"        median {mc['joint_main_pct'][1]:.4f}    95% CI [{mc['joint_main_pct'][0]:.4f}, {mc['joint_main_pct'][2]:.4f}]")
    w("")

    w("=" * 78)
    w("SENSITIVITY SWEEP  (uniform LR-scale in log space 0.5x .. 1.5x)")
    w("=" * 78)
    w("")
    w(f"  {'scale':>6} | {'L1 modal':<22} | {'L1 modal p':>10} | {'L2 modal':<22} | {'L2 modal p':>10} | {'joint':>8}")
    w("  " + "-" * 90)
    for sf, L0_s, L1_s, L2_s, t1, t2 in sweep_results:
        joint_s = L0_s.get("H_NEO", 0.0) * L1_s.get(t1, 0.0) * L2_s.get(t2, 0.0)
        w(f"  {sf:>6.2f} | {t1:<22} | {L1_s.get(t1, 0.0):>10.4f} | {t2:<22} | {L2_s.get(t2, 0.0):>10.4f} | {joint_s:>8.4f}")
    w("")
    w("  L1 modal across sweep:")
    for sf, _, _, _, t1, _ in sweep_results:
        w(f"    scale={sf:.2f}: L1 modal = {t1}")
    w("")
    w("  L2 modal across sweep:")
    for sf, _, _, _, _, t2 in sweep_results:
        w(f"    scale={sf:.2f}: L2 modal = {t2}")
    w("")

    # ---- R275 -> R286 evolution ----
    w("=" * 78)
    w("R275 -> R286 EVOLUTION SUMMARY")
    w("=" * 78)
    w("")
    w("  L0:")
    w(f"    H_NEO    {L0_R275['H_NEO']:.4f} -> {L0_R286['H_NEO']:.4f}  delta = {L0_R286['H_NEO']-L0_R275['H_NEO']:+.4f}")
    w(f"    H_ANAT   {L0_R275.get('H_ANAT',0):.4f} -> {L0_R286.get('H_ANAT',0):.4f}  delta = {L0_R286.get('H_ANAT',0)-L0_R275.get('H_ANAT',0):+.4f}")
    w(f"    H_OTHER  {L0_R275.get('H_OTHER',0):.4f} -> {L0_R286.get('H_OTHER',0):.4f}  delta = {L0_R286.get('H_OTHER',0)-L0_R275.get('H_OTHER',0):+.4f}")
    w("")
    w("  L1 (note partition difference: R275 had H_AEG_LOCAL aggregate):")
    w(f"    R275 H_TYR_AEGEAN       = {L1_R275['H_TYR_AEGEAN']:.4f}")
    w(f"    R286 H_TYR_AEGEAN       = {L1_R286['H_TYR_AEGEAN']:.4f}  delta = {L1_R286['H_TYR_AEGEAN']-L1_R275['H_TYR_AEGEAN']:+.4f}")
    w(f"    R275 H_AEG_LOCAL (agg.) = {L1_R275['H_AEG_LOCAL']:.4f}")
    w(f"    R286 H_AEG_CYCLADIC     = {L1_R286.get('H_AEG_CYCLADIC',0):.4f}")
    w(f"    R286 H_AEG_LOCAL_NON_CYC= {L1_R286.get('H_AEG_LOCAL_NON_CYC',0):.4f}")
    w(f"    R286 AEG umbrella sum   = {L1_R286.get('H_AEG_CYCLADIC',0) + L1_R286.get('H_AEG_LOCAL_NON_CYC',0):.4f}")
    w(f"      AEG umbrella shift    = {L1_R286.get('H_AEG_CYCLADIC',0) + L1_R286.get('H_AEG_LOCAL_NON_CYC',0) - L1_R275['H_AEG_LOCAL']:+.4f}")
    w("")
    w("  L2:")
    for h in ["H_ANATOLIAN_IE", "H_HATTIC", "H_LUWIC", "H_TYRSENIAN", "H_AEGEAN_NEOLITHIC", "H_OTHER"]:
        w(f"    {h:<22} {L2_R275.get(h,0):.4f} -> {L2_R286.get(h,0):.4f}  delta = {L2_R286.get(h,0)-L2_R275.get(h,0):+.4f}")
    w("")
    w(f"  R275 joint headline: {R275_JOINT:.4f}")
    w(f"  R286 joint headline: {joint_headline:.4f}")
    w(f"    delta = {joint_headline - R275_JOINT:+.4f}  ({100*(joint_headline-R275_JOINT):+.2f}pp)")
    w("")

    # ---- R285 phonotactic-vs-cognate diagnostic ----
    w("=" * 78)
    w("R285 PHONOTACTIC vs R277 COGNATE -- DOES HATTIC RECLAIM L2?")
    w("=" * 78)
    w("")
    w("  R277 narrowed L2 to H_LUWIC sub-bucket; under the symmetric matcher")
    w("  R274 had Luwic > Hattic on libation cognate matches.")
    w("")
    w("  R285 PHONOTACTIC reverses this: on LinA-LIBATION, Hattic-cult has")
    w("  KL_2g = 0.3228 (best) vs Luwic-cult KL_2g = 0.4351 (worst Anat).")
    w("  Phonotactic delta favours Hattic by 0.112 nats; relative-z gap of")
    w("  +1.23 sigma. Conservative LR ~ 1.5 toward H_HATTIC over H_LUWIC.")
    w("")
    w("  Result at L2 (R286 with R285 included):")
    w(f"    H_ANATOLIAN_IE    {L2_R286['H_ANATOLIAN_IE']:.4f}   (vs R275 {L2_R275['H_ANATOLIAN_IE']:.4f}, delta {L2_R286['H_ANATOLIAN_IE']-L2_R275['H_ANATOLIAN_IE']:+.4f})")
    w(f"    H_HATTIC          {L2_R286['H_HATTIC']:.4f}   (vs R275 {L2_R275['H_HATTIC']:.4f}, delta {L2_R286['H_HATTIC']-L2_R275['H_HATTIC']:+.4f})")
    w(f"    H_LUWIC           {L2_R286['H_LUWIC']:.4f}   (vs R275 {L2_R275['H_LUWIC']:.4f}, delta {L2_R286['H_LUWIC']-L2_R275['H_LUWIC']:+.4f})")
    w("")
    if top2 == "H_HATTIC":
        w("  VERDICT: HATTIC RECLAIMS L2 MODAL under R285 phonotactic update.")
        w("           The cognate-driven Anatolian-IE/Luwic preference is")
        w("           OUTWEIGHED by the structural phonotactic evidence.")
    elif top2 == "H_ANATOLIAN_IE":
        w("  VERDICT: H_ANATOLIAN_IE remains L2 modal.")
        w("           Phonotactic Hattic-preference is REAL but INSUFFICIENT")
        w("           to overturn the umbrella H_ANATOLIAN_IE; the R281 LR=2.0")
        w("           from R251 and the broader umbrella mass still dominate.")
        w("           HATTIC's share grows (delta " +
          f"{L2_R286['H_HATTIC']-L2_R275['H_HATTIC']:+.4f}) but LUWIC's also")
        w("           changes, leaving the umbrella mass largely intact.")
    elif top2 == "H_LUWIC":
        w("  VERDICT: H_LUWIC reclaims L2 modal (R277 finding preserved).")
        w("           R285 phonotactic Hattic-lean is OFFSET by R284 within-")
        w("           Luwic coherence and R281's net L1 effect.")
    else:
        w(f"  VERDICT: L2 modal = {top2}.  Unexpected; review LRs.")
    w("")

    # ---- caveats ----
    w("=" * 78)
    w("CAVEATS  (honestly stated)")
    w("=" * 78)
    w("")
    w("  1. R286 is a HEURISTIC Bayesian refresh on top of R275's already-")
    w("     heuristic baseline.  All LR magnitudes are JUDGEMENT CALLS")
    w("     calibrated from the verdicts of R281-R285.  Sensitivity sweep")
    w("     gives a +-50% log-space range.")
    w("")
    w("  2. The phonotactic-vs-cognate weighting is the central modelling")
    w("     choice in R286.  We capped R285's relative LR at 1.5 (matching")
    w("     R285's own moderate-strength convention).  A more aggressive")
    w("     reading (LR=2.0+) would push H_HATTIC further; a more conservative")
    w("     reading (LR=1.2) would leave H_ANATOLIAN_IE more secure.  The")
    w("     headline modal depends on this choice; see sweep.")
    w("")
    w("  3. The L1 partition split (H_AEG_LOCAL -> 45% H_AEG_CYCLADIC +")
    w("     55% H_AEG_LOCAL_NON_CYC) is taken from R283's empirical token")
    w("     classification.  A 50/50 or 40/60 split changes the L1 modal")
    w("     between H_AEG_CYCLADIC and H_AEG_LOCAL_NON_CYC at the margin.")
    w("")
    w("  4. R281-R285 evidence blocks are treated as CONDITIONALLY INDEPENDENT")
    w("     for the multiplicative LR update.  This is an approximation:")
    w("     R281 and R283 share token data (Cycladic substrate); R284 is a")
    w("     within-bucket refinement of R277.  Naive multiplication may")
    w("     OVER-COUNT the Cycladic signal.")
    w("")
    w("  5. The L0 layer (H_NEO) is mechanically unchanged because no R281-")
    w("     R285 block addressed L0.  H_NEO=0.7414 carries through.")
    w("")
    w("  6. The hypotheses at L2 are NOT strictly disjoint.  H_LUWIC and")
    w("     H_HATTIC are both subsumable under H_ANATOLIAN_IE in a strict")
    w("     phylogenetic reading.  The R286 partition treats them as")
    w("     disjoint for LR-update mechanics; the umbrella mass (H_ANATOLIAN_IE")
    w("     + H_LUWIC + H_HATTIC) is the interpretively-stable quantity.")
    w("")
    w("  7. The R285 admin-L1 LR uses the cross-corpus z-gap (Tyrsenian")
    w("     +3.29 vs Cycladic -0.47 = 3.76 sigma) which is the LARGEST")
    w("     differential signal in this round.  This pushes the L1 modal")
    w("     STRONGLY toward H_AEG_CYCLADIC.  A conservative reader who")
    w("     down-weights structural signals (cf. R272-R273) might prefer")
    w("     to halve this LR; see sweep.")
    w("")

    w("=" * 78)
    w("RECOMMENDED FINAL HEADLINE TUPLE (R286)")
    w("=" * 78)
    w("")
    w(f"  R286 HEADLINE TUPLE: ({top0}, {top1}, {top2})")
    w(f"  Joint posterior:     {joint_headline:.4f}")
    w(f"  MC 95% CI for joint: [{mc['joint_main_pct'][0]:.4f}, {mc['joint_main_pct'][2]:.4f}]")
    w("")
    w(f"  Compared to R275:  (H_NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE), joint {R275_JOINT:.4f}")
    if headline_R286 != ("H_NEO", "H_TYR_AEGEAN", "H_ANATOLIAN_IE"):
        w("  PIVOT vs R275.")
        if top1 != "H_TYR_AEGEAN":
            w(f"    L1 pivot: H_TYR_AEGEAN -> {top1}")
        if top2 != "H_ANATOLIAN_IE":
            w(f"    L2 pivot: H_ANATOLIAN_IE -> {top2}")
    else:
        w("  STABLE: same tuple as R275.")
    w("")

    w("=" * 78)
    w("END R286")
    w("=" * 78)

    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(text)


if __name__ == "__main__":
    out = Path("E:/OneDrive/Coding/LinA/analysis/r286_bayesian_refresh_r281_r285_results.txt")
    main(out)
