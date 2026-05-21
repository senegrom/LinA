"""
R269 -- FINAL BAYESIAN TUPLE REFRESH incorporating R267 (Occam pivot
        to H_ANATOLIAN_IE) and R268 (Lemnian STRICT Aegean-Tyrsenian
        signal).

Goal
----
R260 left the headline tuple at (H_NEO, H_TYR_GENETIC, H_HATTIC) with
joint posterior 0.1784.  Between R260 and now, two structural updates
have arrived:

  R267  Strict-Occam model selection prefers M_SINGLE-H_ANATOLIAN_IE
        over M_COMPOSITE (multi-stratum L2).  This is a MODEL-SELECTION
        statement; we convert it into an INFORMATIVE-PRIOR reassessment
        of the L2 partition and apply LR updates from R251-R266.

  R268  Lemnian (Aegean-Tyrsenian) vs Etruscan (Italian-Tyrsenian)
        substrate-fit against LinA libation register.  STRICT mode:
        Lemnian 5/51 STRONG (9.8%) vs Etruscan 1/51 (2.0%) -- a +7.8pp
        delta favouring AEGEAN.  We convert into an L1 split.

Key questions
-------------
  (a) Does L2 modal pivot from H_HATTIC -> H_ANATOLIAN_IE under
      Occam-aware updating?
  (b) Does L1 H_TYR_GENETIC tilt specifically toward H_TYR_AEGEAN
      (Lemnian) vs H_TYR_GENERIC (Etruscan)?
  (c) What is the final headline tuple after 271 rounds of evidence
      accumulation?

Method
------
Start from R260 posteriors:
  L0 H_NEO          0.7415
  L1 H_TYR_GENETIC  0.5761
  L2 H_HATTIC       0.4177

Update 1: R267 Occam-aware L2 re-partition + R251-R266 LR.
Update 2: R268 Aegean vs Italic Tyrsenian sub-split of L1.

Monte Carlo (10000 samples) with log-normal LR perturbation
(sd = 0.20) to produce 95% CIs.  Sensitivity sweep at +/-50% LR.

Caveats
-------
  - Bayesian update at this stage is sensitive to LR estimates that
    are themselves derived from prior analyses.
  - R267's Occam finding is a model-selection statement that doesn't
    cleanly translate to per-hypothesis LR.  Our conversion treats it
    as an INFORMATIVE-PRIOR reassessment.
  - L1 Tyrsenian split into Aegean/Italic/Other is a methodological
    refinement; R268 provides genuine new evidence to weight the
    sub-buckets.

Stdlib-only Python 3.14.  Output:
  E:/OneDrive/Coding/LinA/analysis/r269_final_bayesian_refresh_r267_r268_results.txt
"""

from __future__ import annotations
import math
import random
import sys
from pathlib import Path


# ----------------------------------------------------------------------------
# 1. R260 BASELINE POSTERIORS
# ----------------------------------------------------------------------------

L0_R260 = {
    "H_NEO":   0.7415,
    "H_ANAT":  0.1884,
    "H_OTHER": 0.0702,
}

L1_R260 = {
    "H_TYR_GENETIC": 0.5761,
    "H_AEG_LOCAL":   0.3155,
    "H_STEPPE":      0.1084,
}

L2_R260 = {
    "H_HATTIC":  0.4177,
    "H_LUWIAN":  0.1811,
    "H_PG":      0.1544,
    "H_HITTITE": 0.1420,
    "H_OTHER":   0.1048,
}


def _renormalise(d: dict) -> dict:
    s = sum(d.values())
    if s <= 0:
        return d
    return {k: v / s for k, v in d.items()}


L0_R260 = _renormalise(L0_R260)
L1_R260 = _renormalise(L1_R260)
L2_R260 = _renormalise(L2_R260)

R260_JOINT = L0_R260["H_NEO"] * L1_R260["H_TYR_GENETIC"] * L2_R260["H_HATTIC"]


# ----------------------------------------------------------------------------
# 2. R269 NEW PARTITIONS  (informed by R267 Occam reassessment + R268 split)
# ----------------------------------------------------------------------------
#
# Per brief, R267 implies the L2 partition should give H_ANATOLIAN_IE
# explicit place at the table (it was previously implicit in the
# H_LUWIAN/H_HITTITE/H_OTHER pool).  We construct a flat re-partitioning:
#
#   H_ANATOLIAN_IE     prior 0.30    R267 preferred single-stratum
#   H_HATTIC           prior 0.30    R260 modal, retained
#   H_LUWIC            prior 0.20    sub-bucket of Anatolian-IE
#   H_TYRSENIAN        prior 0.10    R268-flagged minority sub-stratum
#   H_AEGEAN_NEOLITHIC prior 0.05    PRE-Anatolian indigenous
#   H_OTHER            prior 0.05    remainder
#
# This is an INFORMATIVE prior: it encodes R267's Occam preference for
# H_ANATOLIAN_IE without preempting the LR updates.  The mass given to
# H_HATTIC is comparable to the R260 mass (0.30 vs 0.4177); H_LUWIC and
# H_ANATOLIAN_IE together (0.50) reflect the broad Anatolian-IE space.

L2_R269_PRIOR = {
    "H_ANATOLIAN_IE":     0.30,
    "H_HATTIC":           0.30,
    "H_LUWIC":            0.20,
    "H_TYRSENIAN":        0.10,
    "H_AEGEAN_NEOLITHIC": 0.05,
    "H_OTHER":            0.05,
}
L2_R269_PRIOR = _renormalise(L2_R269_PRIOR)


# L1 split.  R268 STRICT 5/1 favours Aegean; conservative 1.30-1.50 LR.
# The L1 split is a refinement OF H_TYR_GENETIC's 0.5761 mass.  We
# distribute H_TYR_GENETIC into AEGEAN / ITALIC / OTHER with priors
# (0.45, 0.30, 0.25) and apply the R268 LR on top.  Other L1
# hypotheses (H_AEG_LOCAL, H_STEPPE) are unchanged.

# Construct L1 prior with Tyrsenian split:
L1_R269_PRIOR_RAW = {
    "H_TYR_AEGEAN":  L1_R260["H_TYR_GENETIC"] * 0.45,
    "H_TYR_ITALIC":  L1_R260["H_TYR_GENETIC"] * 0.30,
    "H_TYR_OTHER":   L1_R260["H_TYR_GENETIC"] * 0.25,
    "H_AEG_LOCAL":   L1_R260["H_AEG_LOCAL"],
    "H_STEPPE":      L1_R260["H_STEPPE"],
}
L1_R269_PRIOR = _renormalise(L1_R269_PRIOR_RAW)


# ----------------------------------------------------------------------------
# 3. EVIDENCE LRs  (R251-R266 remapped onto the R269 partitions + R267 + R268)
# ----------------------------------------------------------------------------
#
# Brief specifies these LRs for the L2 partition:
#   R251 Hit/Luw STRONG    -> favors H_ANATOLIAN_IE/H_LUWIC (LR ~2.0 each)
#   R262 phonotactic       -> favors H_TYRSENIAN/H_AEGEAN_NEOLITHIC (LR ~1.5)
#   R263 head-to-head       -> favors H_HATTIC (LR ~1.5)
#   R264 Crete-Anatolian   -> favors H_ANATOLIAN_IE (LR ~1.3)
#   R266 joint              -> favors H_ANATOLIAN_IE/H_TYRSENIAN (LR ~1.2/~1.0)
#
# R268 STRICT LR ~1.3-1.5 favouring H_TYR_AEGEAN.

EVIDENCE = {
    "R251": {
        # Hit/Luw STRONG positive controls -- Anatolian-IE substrate
        # signature.  Boosts H_ANATOLIAN_IE and H_LUWIC (Luwic branch
        # of Anatolian-IE).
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
        # Phonotactic mass-comparison -- LinA phonotactic profile
        # matches Tyrsenian / Aegean-Neolithic more than Anatolian-IE.
        # Boosts H_TYRSENIAN and H_AEGEAN_NEOLITHIC; mildly damages
        # H_ANATOLIAN_IE / H_LUWIC.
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
        # Luwic vs Hattic head-to-head at THEONYM/CULT level.  Hattic
        # wins libation register decisively (per R267 calibration).
        "L2": {
            "H_HATTIC":           1.50,
            "H_ANATOLIAN_IE":     0.95,
            "H_LUWIC":            0.95,
            "H_TYRSENIAN":        0.85,
            "H_AEGEAN_NEOLITHIC": 0.85,
            "H_OTHER":            1.00,
        },
    },
    "R264": {
        # Crete-Anatolian suffix toponym test.  Boosts H_ANATOLIAN_IE.
        "L2": {
            "H_ANATOLIAN_IE":     1.30,
            "H_LUWIC":            1.15,
            "H_HATTIC":           0.95,
            "H_TYRSENIAN":        0.90,
            "H_AEGEAN_NEOLITHIC": 0.95,
            "H_OTHER":            1.00,
        },
    },
    "R266": {
        # Joint posterior R260+R262.  Anatolian-IE confirmed leading.
        "L2": {
            "H_ANATOLIAN_IE":     1.20,
            "H_LUWIC":            1.10,
            "H_HATTIC":           1.00,
            "H_TYRSENIAN":        1.00,
            "H_AEGEAN_NEOLITHIC": 0.95,
            "H_OTHER":            1.00,
        },
    },
    "R268": {
        # Lemnian STRICT 5/51 vs Etruscan 1/51.  Weakly favours
        # AEGEAN-Tyrsenian.  Affects L1 only.  We pick midpoint
        # LR ~ 1.40 for AEGEAN, 0.90 for ITALIC, 1.00 for OTHER.
        "L1": {
            "H_TYR_AEGEAN":  1.40,
            "H_TYR_ITALIC":  0.90,
            "H_TYR_OTHER":   1.00,
            # H_AEG_LOCAL / H_STEPPE unaffected.
        },
    },
}


# ----------------------------------------------------------------------------
# 4. APPLY LR UPDATES (same engine as R260)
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
# 5. MONTE CARLO 95% CI (10000 samples, log-normal LR, sd=0.20)
# ----------------------------------------------------------------------------


def monte_carlo_ci(
    prior_L0: dict, prior_L1: dict, prior_L2: dict,
    evidence_blocks: list,
    *,
    sd: float = 0.20,
    n_iter: int = 10000,
    seed: int = 269,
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
    joint_R260_samples = []   # H_NEO * H_TYR_GENETIC * H_HATTIC (R260 tuple)
    joint_R269_samples = []   # H_NEO * H_TYR_AEGEAN * H_ANATOLIAN_IE (R269 tuple)
    joint_R269_hattic = []    # H_NEO * H_TYR_AEGEAN * H_HATTIC  (alt R269 tuple)

    L2_HATTIC_samples = []
    L2_ANATIE_samples = []
    L2_LUWIC_samples = []
    L1_TYR_AEGEAN_samples = []
    L1_TYR_ITALIC_samples = []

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
        L1_TYR_ITALIC_samples.append(L1.get("H_TYR_ITALIC", 0.0))

        # R260 joint: H_NEO * H_TYR_GENETIC * H_HATTIC -- but H_TYR_GENETIC
        # is split now; use H_TYR_AEGEAN+H_TYR_ITALIC+H_TYR_OTHER as the
        # combined Tyrsenian-genetic mass.
        tyr_combined = (
            L1.get("H_TYR_AEGEAN", 0.0)
            + L1.get("H_TYR_ITALIC", 0.0)
            + L1.get("H_TYR_OTHER", 0.0)
        )
        joint_R260_samples.append(
            L0.get("H_NEO", 0.0) * tyr_combined * L2.get("H_HATTIC", 0.0)
        )

        # R269 tuple candidates:
        joint_R269_samples.append(
            L0.get("H_NEO", 0.0)
            * L1.get("H_TYR_AEGEAN", 0.0)
            * L2.get("H_ANATOLIAN_IE", 0.0)
        )
        joint_R269_hattic.append(
            L0.get("H_NEO", 0.0)
            * L1.get("H_TYR_AEGEAN", 0.0)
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
        "L0_top_pct":  percentiles(L0_top_samples),
        "L1_top_pct":  percentiles(L1_top_samples),
        "L2_top_pct":  percentiles(L2_top_samples),
        "L2_HATTIC_pct":  percentiles(L2_HATTIC_samples),
        "L2_ANATIE_pct":  percentiles(L2_ANATIE_samples),
        "L2_LUWIC_pct":   percentiles(L2_LUWIC_samples),
        "L1_TYR_AEGEAN_pct": percentiles(L1_TYR_AEGEAN_samples),
        "L1_TYR_ITALIC_pct": percentiles(L1_TYR_ITALIC_samples),
        "joint_R260_pct":  percentiles(joint_R260_samples),
        "joint_R269_pct":  percentiles(joint_R269_samples),
        "joint_R269_hattic_pct": percentiles(joint_R269_hattic),
        "L0_modal_counts": L0_modal_counts,
        "L1_modal_counts": L1_modal_counts,
        "L2_modal_counts": L2_modal_counts,
        "n_iter": n_iter,
        "sd": sd,
    }


# ----------------------------------------------------------------------------
# 6. SENSITIVITY SWEEP
# ----------------------------------------------------------------------------


def scale_evidence(ev_dict: dict, scale_factor: float) -> dict:
    scaled = {}
    for ev_name, ev in ev_dict.items():
        new_ev = {}
        for layer, layer_lrs in ev.items():
            new_layer = {}
            for h, lr in layer_lrs.items():
                new_layer[h] = math.exp(math.log(lr) * scale_factor)
            new_ev[layer] = new_layer
        scaled[ev_name] = new_ev
    return scaled


def downweight_evidence(ev_dict: dict, ev_name: str, scale: float) -> dict:
    """Scale ONLY one evidence block."""
    out = {}
    for k, v in ev_dict.items():
        if k == ev_name:
            new_ev = {}
            for layer, layer_lrs in v.items():
                new_layer = {}
                for h, lr in layer_lrs.items():
                    new_layer[h] = math.exp(math.log(lr) * scale)
                new_ev[layer] = new_layer
            out[k] = new_ev
        else:
            out[k] = v
    return out


# ----------------------------------------------------------------------------
# 7. MAIN: REPORT
# ----------------------------------------------------------------------------


def fmt_dist(d: dict, header: str, baseline: dict | None = None,
             indent: str = "    ") -> list[str]:
    out = []
    sorted_items = sorted(d.items(), key=lambda kv: -kv[1])
    out.append(header)
    for h, p in sorted_items:
        if baseline is not None and h in baseline:
            delta = p - baseline[h]
            sign = "+" if delta >= 0 else ""
            out.append(f"{indent}{h:<25} {p:.4f}   ({sign}{delta:+.4f} vs prior)")
        else:
            out.append(f"{indent}{h:<25} {p:.4f}")
    return out


def main(out_path: Path) -> None:
    evidence_blocks = list(EVIDENCE.items())

    # ---------------- (a) POINT-ESTIMATE POSTERIORS ----------------
    # L0 has no R269 LR (unchanged from R260)
    L0_new = dict(L0_R260)
    L1_new = apply_updates(L1_R269_PRIOR, evidence_blocks, "L1")
    L2_new = apply_updates(L2_R269_PRIOR, evidence_blocks, "L2")

    top0, p0, sec0, ps0 = modal(L0_new)
    top1, p1, sec1, ps1 = modal(L1_new)
    top2, p2, sec2, ps2 = modal(L2_new)

    # R260 headline joint under R269 partition (H_TYR_AEGEAN+ITALIC+OTHER * H_HATTIC)
    tyr_combined_new = (
        L1_new.get("H_TYR_AEGEAN", 0.0)
        + L1_new.get("H_TYR_ITALIC", 0.0)
        + L1_new.get("H_TYR_OTHER", 0.0)
    )
    joint_R260_under_R269 = (
        L0_new.get("H_NEO", 0.0)
        * tyr_combined_new
        * L2_new.get("H_HATTIC", 0.0)
    )

    # Candidate R269 headline joint: H_NEO * H_TYR_AEGEAN * H_ANATOLIAN_IE
    joint_R269_aegeanie = (
        L0_new.get("H_NEO", 0.0)
        * L1_new.get("H_TYR_AEGEAN", 0.0)
        * L2_new.get("H_ANATOLIAN_IE", 0.0)
    )

    # Alternate: H_NEO * H_TYR_AEGEAN * H_HATTIC (keep old L2 modal)
    joint_R269_aegeanhattic = (
        L0_new.get("H_NEO", 0.0)
        * L1_new.get("H_TYR_AEGEAN", 0.0)
        * L2_new.get("H_HATTIC", 0.0)
    )

    headline_R260 = ("H_NEO", "H_TYR_GENETIC", "H_HATTIC")
    headline_R269 = (top0, top1, top2)

    # ---------------- (b) MONTE CARLO ----------------
    mc = monte_carlo_ci(L0_R260, L1_R269_PRIOR, L2_R269_PRIOR,
                        evidence_blocks, sd=0.20, n_iter=10000, seed=269)

    # ---------------- (c) SENSITIVITY SWEEP (uniform across LRs) ----------------
    sweep_factors = [0.5, 0.75, 1.0, 1.25, 1.5]
    sweep_results = []
    for sf in sweep_factors:
        scaled_ev = scale_evidence(EVIDENCE, sf)
        scaled_blocks = list(scaled_ev.items())
        L1_s = apply_updates(L1_R269_PRIOR, scaled_blocks, "L1")
        L2_s = apply_updates(L2_R269_PRIOR, scaled_blocks, "L2")
        joint_s = (
            L0_R260.get("H_NEO", 0.0)
            * L1_s.get("H_TYR_AEGEAN", 0.0)
            * L2_s.get("H_ANATOLIAN_IE", 0.0)
        )
        sweep_results.append((sf, L0_R260, L1_s, L2_s, joint_s))

    # ---------------- (d) TARGETED SENSITIVITY: drop R267-derived LRs 50%
    # The brief asks: what if R267 LR (those favouring H_ANATOLIAN_IE) is
    # downweighted by 50%?  Does H_HATTIC stay dominant?
    # The R267 reading is most reflected in R251 (H_ANATOLIAN_IE LR=2.00,
    # H_LUWIC LR=2.00) and R264 (H_ANATOLIAN_IE LR=1.30).  So downweight
    # those two blocks.
    ev_downweight_R267 = downweight_evidence(EVIDENCE, "R251", 0.5)
    ev_downweight_R267 = downweight_evidence(ev_downweight_R267, "R264", 0.5)
    L2_down_R267 = apply_updates(L2_R269_PRIOR,
                                  list(ev_downweight_R267.items()), "L2")
    top2_down_R267, p2_down_R267, sec2_down_R267, ps2_down_R267 = modal(L2_down_R267)

    # What if R268 LR is downweighted by 50%?
    ev_downweight_R268 = downweight_evidence(EVIDENCE, "R268", 0.5)
    L1_down_R268 = apply_updates(L1_R269_PRIOR,
                                  list(ev_downweight_R268.items()), "L1")
    top1_down_R268, p1_down_R268, sec1_down_R268, ps1_down_R268 = modal(L1_down_R268)

    # ---------------- (e) JOINT POSTERIOR COMPARISON ----------------
    # R260 reference joint: 0.1784
    # R269 candidate joints:
    #   (H_NEO, H_TYR_GENETIC, H_HATTIC) in the R269 partition
    #   (H_NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE)
    #   (H_NEO, H_TYR_AEGEAN, H_HATTIC)

    # ---------------- (f) WRITE REPORT ----------------
    lines = []
    w = lines.append

    w("=" * 78)
    w("R269  FINAL BAYESIAN TUPLE REFRESH")
    w("       incorporating R267 (Occam: M_SINGLE-H_ANATOLIAN_IE preferred)")
    w("       and R268 (Lemnian STRICT Aegean-Tyrsenian signal)")
    w("=" * 78)
    w("")
    w("R260 starting point:")
    w(f"  L0 H_NEO          = 0.7415  (95% CI [0.58, 0.85])")
    w(f"  L1 H_TYR_GENETIC  = 0.5761  (95% CI [0.46, 0.69])")
    w(f"  L2 H_HATTIC       = 0.4177  (95% CI [0.27, 0.56])")
    w(f"  Joint             = 0.1784")
    w("")
    w("R267 Occam verdict (recap):")
    w("  AIC-adjusted log_LR (M_COMPOSITE vs M_SINGLE-H_ANATOLIAN_IE) = -2.28")
    w("  BIC-adjusted log_LR                                          = -0.48")
    w("  -> M_SINGLE-H_ANATOLIAN_IE preferred under strict Occam.")
    w("")
    w("R268 STRICT verdict (recap):")
    w("  Lemnian STRONG = 5/51 (9.8%)   vs  Etruscan STRONG = 1/51 (2.0%)")
    w("  Delta = +7.8pp favouring AEGEAN-Tyrsenian (Lemnian).")
    w("")
    w("=" * 78)
    w("REPARTITIONED PRIORS (R269)")
    w("=" * 78)
    w("")
    w("L0 (unchanged from R260):")
    for h, p in sorted(L0_R260.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<25} {p:.4f}")
    w("")
    w("L1 (Tyrsenian split into AEGEAN/ITALIC/OTHER, R260 mass redistributed):")
    for h, p in sorted(L1_R269_PRIOR.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<25} {p:.4f}")
    w("")
    w("L2 (R267-informed: H_ANATOLIAN_IE elevated to par with H_HATTIC):")
    for h, p in sorted(L2_R269_PRIOR.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<25} {p:.4f}")
    w("")
    w("=" * 78)
    w("EVIDENCE BLOCKS")
    w("=" * 78)
    w("")
    rationale = {
        "R251": "Hit/Luw STRONG -> Anatolian-IE substrate (LR ~2.0)",
        "R262": "Phonotactic mass-comp -> Tyrsenian/Aegean-Neo (LR ~1.5)",
        "R263": "Luwic vs Hattic head-to-head: Hattic wins THEONYM (LR ~1.5)",
        "R264": "Crete-Anatolian toponym suffix -> Anatolian-IE (LR ~1.3)",
        "R266": "Joint posterior R260+R262 -> Anatolian-IE/Tyrsenian (LR 1.2/1.0)",
        "R268": "Lemnian STRICT > Etruscan: AEGEAN-Tyrsenian (LR ~1.4)",
    }
    for ev_name in EVIDENCE:
        ev = EVIDENCE[ev_name]
        layers = list(ev.keys())
        w(f"  {ev_name}  layers affected: {layers}")
        w(f"        {rationale[ev_name]}")
    w("")
    w("LR POINT ESTIMATES:")
    for ev_name, ev in EVIDENCE.items():
        for layer, lrs in ev.items():
            for h, lr in lrs.items():
                w(f"    {ev_name}  {layer}  {h:<25} LR = {lr:.2f}")
    w("")
    w("=" * 78)
    w("UPDATED POSTERIORS (point estimate, R269)")
    w("=" * 78)
    w("")
    for line in fmt_dist(L0_new, "L0 (substrate macro-area):"):
        w(line)
    w("")
    for line in fmt_dist(L1_new, "L1 (genetic / aDNA layer):", baseline=L1_R269_PRIOR):
        w(line)
    w("")
    for line in fmt_dist(L2_new, "L2 (cult / sub-substrate linguistic):", baseline=L2_R269_PRIOR):
        w(line)
    w("")
    w("=" * 78)
    w("MONTE CARLO 95% CIs  (n_iter = {}, log-normal LR sd = {})".format(
        mc["n_iter"], mc["sd"]))
    w("=" * 78)
    w("")
    w(f"  L0 top   p({top0})           = {p0:.4f}    95% CI [{mc['L0_top_pct'][0]:.4f}, {mc['L0_top_pct'][2]:.4f}]")
    w(f"  L1 top   p({top1})       = {p1:.4f}    95% CI [{mc['L1_top_pct'][0]:.4f}, {mc['L1_top_pct'][2]:.4f}]")
    w(f"  L2 top   p({top2})    = {p2:.4f}    95% CI [{mc['L2_top_pct'][0]:.4f}, {mc['L2_top_pct'][2]:.4f}]")
    w("")
    w("  Per-hypothesis marginal CIs (L2):")
    w(f"    p(H_ANATOLIAN_IE) = {L2_new.get('H_ANATOLIAN_IE',0):.4f}    95% CI [{mc['L2_ANATIE_pct'][0]:.4f}, {mc['L2_ANATIE_pct'][2]:.4f}]")
    w(f"    p(H_HATTIC)       = {L2_new.get('H_HATTIC',0):.4f}    95% CI [{mc['L2_HATTIC_pct'][0]:.4f}, {mc['L2_HATTIC_pct'][2]:.4f}]")
    w(f"    p(H_LUWIC)        = {L2_new.get('H_LUWIC',0):.4f}    95% CI [{mc['L2_LUWIC_pct'][0]:.4f}, {mc['L2_LUWIC_pct'][2]:.4f}]")
    w("")
    w("  Per-hypothesis marginal CIs (L1 Tyrsenian split):")
    w(f"    p(H_TYR_AEGEAN)   = {L1_new.get('H_TYR_AEGEAN',0):.4f}    95% CI [{mc['L1_TYR_AEGEAN_pct'][0]:.4f}, {mc['L1_TYR_AEGEAN_pct'][2]:.4f}]")
    w(f"    p(H_TYR_ITALIC)   = {L1_new.get('H_TYR_ITALIC',0):.4f}    95% CI [{mc['L1_TYR_ITALIC_pct'][0]:.4f}, {mc['L1_TYR_ITALIC_pct'][2]:.4f}]")
    w("")
    w("  Candidate joint posteriors:")
    w(f"    Joint(H_NEO, H_TYR_GENETIC-aggregate, H_HATTIC)    = {joint_R260_under_R269:.4f}")
    w(f"      95% CI [{mc['joint_R260_pct'][0]:.4f}, {mc['joint_R260_pct'][2]:.4f}]   median {mc['joint_R260_pct'][1]:.4f}")
    w(f"    Joint(H_NEO, H_TYR_AEGEAN,    H_ANATOLIAN_IE)      = {joint_R269_aegeanie:.4f}")
    w(f"      95% CI [{mc['joint_R269_pct'][0]:.4f}, {mc['joint_R269_pct'][2]:.4f}]   median {mc['joint_R269_pct'][1]:.4f}")
    w(f"    Joint(H_NEO, H_TYR_AEGEAN,    H_HATTIC)            = {joint_R269_aegeanhattic:.4f}")
    w(f"      95% CI [{mc['joint_R269_hattic_pct'][0]:.4f}, {mc['joint_R269_hattic_pct'][2]:.4f}]   median {mc['joint_R269_hattic_pct'][1]:.4f}")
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
    w("=" * 78)
    w("HEADLINE TUPLE COMPARISON  (R260 -> R269)")
    w("=" * 78)
    w("")
    w(f"  R260 headline tuple : {headline_R260}")
    w(f"  R269 headline tuple : {headline_R269}")
    w("")
    if headline_R260 != headline_R269:
        w("  VERDICT: PIVOT.")
        for i, (old, new) in enumerate(zip(headline_R260, headline_R269)):
            if old != new:
                w(f"    Layer L{i}: {old} -> {new}")
            else:
                w(f"    Layer L{i}: {old} (unchanged)")
    else:
        w("  VERDICT: STABLE.")
    w("")
    w(f"  R260 joint posterior: {R260_JOINT:.4f}")
    w(f"  R269 joint (R260 tuple aggregate-Tyrsenian): {joint_R260_under_R269:.4f}")
    w(f"  R269 joint (R269 tuple H_TYR_AEGEAN + H_ANATOLIAN_IE): {joint_R269_aegeanie:.4f}")
    w(f"  Delta vs R260: {joint_R269_aegeanie - R260_JOINT:+.4f}  ({100*(joint_R269_aegeanie - R260_JOINT):+.2f}pp)")
    w("")
    w("=" * 78)
    w("SENSITIVITY SWEEP: uniform LR scale 0.5x..1.5x  (log-space)")
    w("=" * 78)
    w("")
    w("  Each row applies LR' = exp(log(LR) * scale_factor) to ALL evidence")
    w("  blocks.  scale=1.0 is the point estimate.")
    w("")
    w(f"  {'scale':>6} | {'p(H_NEO)':>10} | {'p(H_TYR_AEGEAN)':>17} | {'p(H_ANATOLIAN_IE)':>19} | {'joint':>8}")
    w("  " + "-" * 72)
    for sf, L0_s, L1_s, L2_s, joint_s in sweep_results:
        w(f"  {sf:>6.2f} | {L0_s.get('H_NEO',0):>10.4f} | "
          f"{L1_s.get('H_TYR_AEGEAN',0):>17.4f} | "
          f"{L2_s.get('H_ANATOLIAN_IE',0):>19.4f} | {joint_s:>8.4f}")
    w("")
    js = [j for _, _, _, _, j in sweep_results]
    w(f"  Joint posterior range across +-50% sweep: [{min(js):.4f}, {max(js):.4f}]")
    w("")
    w("=" * 78)
    w("TARGETED SENSITIVITY  (per-block downweight by 50%)")
    w("=" * 78)
    w("")
    w("  Q: If R267-derived LRs (R251 + R264) are 50% downweighted,")
    w("     does H_HATTIC stay dominant in L2?")
    w("")
    w("  L2 posterior with R251 & R264 LRs at 50% (in log-space):")
    for h, p in sorted(L2_down_R267.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<25} {p:.4f}")
    w(f"  L2 modal under this scenario: {top2_down_R267}  p = {p2_down_R267:.4f}")
    if top2_down_R267 == "H_HATTIC":
        w("  -> Under heavy downweighting of R267-derived LRs, H_HATTIC")
        w("     REGAINS L2 modal.  This confirms the L2 pivot to H_ANATOLIAN_IE")
        w("     in the main analysis depends on R251+R264 LR magnitudes.")
    elif top2_down_R267 == "H_ANATOLIAN_IE":
        w("  -> H_ANATOLIAN_IE remains modal even with R251+R264 downweighted")
        w("     50% in log-space.  Pivot is robust to R267 LR uncertainty.")
    else:
        w(f"  -> Unexpected modal {top2_down_R267}.  Investigate.")
    w("")
    w("  Q: If R268 LR is 50% downweighted, does H_TYR_AEGEAN stay top of the Tyrsenian split?")
    w("")
    w("  L1 posterior with R268 LR at 50% (in log-space):")
    for h, p in sorted(L1_down_R268.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<25} {p:.4f}")
    w(f"  L1 modal under this scenario: {top1_down_R268}  p = {p1_down_R268:.4f}")
    if top1_down_R268 == "H_TYR_AEGEAN":
        w("  -> H_TYR_AEGEAN remains L1 modal even with R268 downweighted 50%.")
        w("     Pivot to Aegean-Tyrsenian is robust to R268 LR uncertainty.")
    else:
        w(f"  -> H_TYR_AEGEAN does NOT remain modal under R268 downweighting; new modal {top1_down_R268}.")
    w("")
    w("=" * 78)
    w("HEADLINE TUPLE RECOMMENDATION")
    w("=" * 78)
    w("")
    headline_R269_tuple_text = f"({top0}, {top1}, {top2})"
    w(f"  RECOMMENDED R269 HEADLINE TUPLE: {headline_R269_tuple_text}")
    w("")
    if headline_R269 == ("H_NEO", "H_TYR_AEGEAN", "H_ANATOLIAN_IE"):
        w("  This is a DOUBLE PIVOT vs R260:")
        w("    L1: H_TYR_GENETIC -> H_TYR_AEGEAN  (R268-informed sub-split)")
        w("    L2: H_HATTIC      -> H_ANATOLIAN_IE (R267 Occam-informed)")
        w("    L0: H_NEO unchanged.")
    elif headline_R269 == ("H_NEO", "H_TYR_AEGEAN", "H_HATTIC"):
        w("  This is a SINGLE PIVOT vs R260:")
        w("    L1: H_TYR_GENETIC -> H_TYR_AEGEAN  (R268-informed)")
        w("    L2: H_HATTIC unchanged")
    elif headline_R269 == ("H_NEO", "H_TYR_GENETIC", "H_ANATOLIAN_IE"):
        w("  L2 pivots but L1 retains H_TYR_GENETIC modal.")
    w("")
    w(f"  Joint posterior of recommended tuple: {joint_R269_aegeanie:.4f}")
    w(f"  95% CI: [{mc['joint_R269_pct'][0]:.4f}, {mc['joint_R269_pct'][2]:.4f}]")
    w(f"  vs R260's 0.1784  ->  delta = {joint_R269_aegeanie - R260_JOINT:+.4f}")
    w("")
    w("=" * 78)
    w("CAVEATS")
    w("=" * 78)
    w("")
    w("  1. The R267 Occam finding is a MODEL-SELECTION statement, not a")
    w("     per-hypothesis LR.  We convert it via an informative prior")
    w("     reassessment of the L2 partition (giving H_ANATOLIAN_IE prior")
    w("     0.30 instead of being implicit in H_LUWIAN/H_HITTITE).  This is")
    w("     a JUDGEMENT CALL.  Alternative readings could keep R260's")
    w("     partition and let LR updates do all the work; under that")
    w("     reading the pivot to H_ANATOLIAN_IE is weaker.")
    w("")
    w("  2. The L1 split of H_TYR_GENETIC into AEGEAN/ITALIC/OTHER is a")
    w("     METHODOLOGICAL REFINEMENT, not new evidence in itself.  R268's")
    w("     STRICT 5-1 Lemnian advantage is genuine new evidence to weight")
    w("     the sub-buckets, but the sub-bucket DEFINITION (45/30/25 prior")
    w("     split) is a choice.")
    w("")
    w("  3. LR estimates throughout are derived from previous analyses")
    w("     (R251-R266) by manual calibration.  The +-50% sensitivity sweep")
    w("     above tests robustness to LR scaling, but does not test")
    w("     mis-specification of WHICH LR to apply.")
    w("")
    w("  4. Independence is assumed across L0/L1/L2.  In reality, L0 (areal),")
    w("     L1 (genetic), L2 (linguistic) are correlated through demic")
    w("     migration processes.  The joint posterior is a CONSERVATIVE")
    w("     upper bound on the actual marginal probability of the tuple.")
    w("")
    w("  5. R267's BIC reading (log_LR_BIC = -0.48) is NEAR PARITY between")
    w("     M_COMPOSITE and M_SINGLE-H_ANATOLIAN_IE.  Only AIC clearly")
    w("     prefers M_SINGLE.  If BIC is preferred, the composite L2")
    w("     reading (Hattic theonyms + Anatolian-IE toponyms + Tyrsenian")
    w("     phonotactic) remains viable as an alternative description.")
    w("")
    w("  6. R268's Lemnian STRICT 5-1 advantage has high sample variance")
    w("     (n=51 LinA tokens, ~30 Lemnian lexemes).  At sigma=2-3 in the")
    w("     R268 Bayes test, P(H_AEGEAN | data) sits in 0.59-0.66 range,")
    w("     i.e. SUGGESTIVE but not decisive.  The L1 modal pivot to")
    w("     H_TYR_AEGEAN is therefore CONDITIONAL on R268's LR being in the")
    w("     1.30-1.50 range (our midpoint 1.40).")
    w("")
    w("=" * 78)
    w("END R269")
    w("=" * 78)

    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(text)


if __name__ == "__main__":
    out = Path("E:/OneDrive/Coding/LinA/analysis/r269_final_bayesian_refresh_r267_r268_results.txt")
    main(out)
