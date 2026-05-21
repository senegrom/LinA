"""
R260: Headline Bayesian Tuple Refresh with R251-R256 evidence layered onto
R249 baseline.

Goal: Refresh the (H_NEO, H_TYR_GENETIC, H_HATTIC) headline tuple posteriors
with the new evidence accumulated since R249:

  R251 Hit/Luw -> Gk STRONG positive controls (chain 14 -> 16 events) --
       LBA Anatolian-IE substratum-loss into Greek context.  Most directly
       Aegean-LBA-relevant evidence to date.
  R252 Sumerian -> Akkadian falsifiability proof (gap_v1 fails for prestige
       acrolect; gap_v2 fires under register-stratified rebuild).
  R253 GA v5 PARTIAL  (info-theoretic ceiling confirmed -- decipherment
       achievable, but bounded).
  R254 Genetic-continuity negative controls PASS  (OE->ModE, Lat->Ita
       both WEAK-PASS; demic continuity correctly distinguishes itself
       from replacement events).
  R255 Clustering: LA->LB sits in the AEGEAN / ANATOLIAN-IE 'medium-CULT,
       high-THEO' hybrid cluster, nearest neighbours Lyd->Gk (60.5pp),
       Etr->Lat (70.3pp), Phr->Gk (77.2pp).
  R256 ROC/AUC = 1.0000 at Youden-optimal +60pp gap; diagnostic is
       discriminating.

Critical reflection: R251 is the strongest new signal for L2 because
Hit/Luw are the direct LBA contemporaries of Mycenaean.  Their substratum-
loss profile (STRONG with +60pp / +64pp gaps) confirms that Anatolian-IE
languages were lost-into-Greek with the R178 signature.  But Hit/Luw are
*not* Hattic -- they are Anatolian-IE.  This raises a structural question:
should the L2 modal shift FROM H_HATTIC (a non-IE Anatolian language
substrate to Hittite) TOWARD H_LUWIC (Anatolian-IE substrate, i.e. the
languages directly tested in R251) or H_GENERIC_ANATOLIAN (the cluster
of Anatolian languages broadly)?

This script:
  1. Applies LR updates from R251-R256 to the R249 posteriors.
  2. Runs a Monte Carlo over log-normal LR uncertainty (sd=0.2) to produce
     95% CIs on the resulting posteriors.
  3. Computes the joint posterior under independence.
  4. Performs a sensitivity sweep at +/- 50% on point estimates.
  5. Runs an alternative L2 hypothesis space that includes H_LUWIC and
     H_PROTO_ANATOLIAN_IE, to test the pivot question.

Stdlib-only.  Output: r260_bayesian_refresh_r251_r256_results.txt.
"""

from __future__ import annotations
import math
import random
import sys
from pathlib import Path


# ----------------------------------------------------------------------------
# 1. R249 BASELINE POSTERIORS  (read off r249_final_bayesian_refresh_results.txt)
# ----------------------------------------------------------------------------

L0_R249 = {
    "H_NEO":   0.6937,
    "H_ANAT":  0.2181,
    "H_OTHER": 0.0883,   # tiny rounding drift from R249 file (0.0883) -> renormalise after
}

L1_R249 = {
    "H_TYR_GENETIC": 0.5457,
    "H_AEG_LOCAL":   0.3288,
    "H_STEPPE":      0.1255,
}

L2_R249 = {
    "H_HATTIC":  0.3894,
    "H_PG":      0.2434,
    "H_LUWIAN":  0.1271,
    "H_OTHER":   0.1236,
    "H_HITTITE": 0.1165,
}


def _renormalise(d: dict) -> dict:
    s = sum(d.values())
    if s <= 0:
        return d
    return {k: v / s for k, v in d.items()}


L0_R249 = _renormalise(L0_R249)
L1_R249 = _renormalise(L1_R249)
L2_R249 = _renormalise(L2_R249)

R249_JOINT = L0_R249["H_NEO"] * L1_R249["H_TYR_GENETIC"] * L2_R249["H_HATTIC"]
# Should match r249 file's 0.1474


# ----------------------------------------------------------------------------
# 2. EVIDENCE BLOCK: Likelihood-ratio (LR) updates for each R251-R256 finding
# ----------------------------------------------------------------------------
#
# Each entry: layer -> hypothesis -> LR (relative likelihood factor).
# LR = 1.0  -> evidence does not differentiate hypothesis.
# LR > 1    -> evidence more likely under this hypothesis.
# LR < 1    -> evidence less likely under this hypothesis.
#
# Point estimates chosen conservatively within the brief's ranges:
#   L0 H_NEO        : LR ~ 1.15-1.25  -> pick 1.20  (R254 negatives PASS +
#                     R252 falsifiability)
#   L1 H_TYR_GENETIC: LR ~ 1.05-1.15  -> pick 1.10  (R255 places LA->LB
#                     2nd-nearest to Etr->Lat)
#   L2 H_HATTIC     : LR ~ 1.20-1.40  -> pick 1.30  (R251 Hit/Luw STRONG)
#
# The L2 update is split: R251 gives a moderate boost to ALL Anatolian-areal
# hypotheses (H_HATTIC, H_LUWIAN, H_HITTITE) and weakens H_PG further;
# R255 likewise.

EVIDENCE = {
    "R251": {
        # Hittite/Luwian -> Greek STRONG (2 new positive controls in chain)
        # Direct LBA-Aegean evidence that Anatolian-areal substrates were
        # demic-lost into Greek.  Boosts ALL L2 Anatolian-substrate
        # hypotheses; weakens H_PG (the pure-indigenous alternative).
        # The boost to H_LUWIAN is largest because Luwian was the directly-
        # tested language; H_HITTITE next because of co-attestation; H_HATTIC
        # smallest because Hattic is non-IE and the R251 events test
        # Anatolian-IE.
        "L2": {
            "H_HATTIC":  1.15,
            "H_PG":      0.85,
            "H_LUWIAN":  1.40,
            "H_HITTITE": 1.25,
            "H_OTHER":   1.00,
        },
    },
    "R252": {
        # Sumerian -> Akkadian falsifiability proof.  gap_v1 fails
        # (Sumerian was prestige-survived, NOT demically lost), gap_v2 fires
        # only after register-stratified rebuild.  This CONFIRMS that L0
        # admin acrolect of LinA was DEMOGRAPHICALLY lost (gap_v1 already
        # fires for LA->LB) -- it is the prestige-survival counter-profile
        # that doesn't fit, in the way R178 does fit.  -> L0 H_NEO mild boost.
        "L0": {
            "H_NEO":   1.08,
            "H_ANAT":  1.00,
            "H_OTHER": 0.96,
        },
    },
    "R253": {
        # GA v5 PARTIAL: info-theoretic ceiling confirmed.  Structural,
        # no posterior shift.  No LR.
    },
    "R254": {
        # Genetic-continuity negative controls PASS.  OE->ModE and Lat->Ita
        # both score WEAK-PASS under the R178 diagnostic; the test
        # correctly distinguishes demic continuity from replacement.  This
        # mildly STRENGTHENS L0 H_NEO because it confirms the diagnostic is
        # type-specific: an L0 modal of H_NEO with admin/sacred-cult demic
        # loss is the ONLY substrate macro-class that fits the LA->LB
        # diagnostic profile.  Alternative L0 hypotheses (H_ANAT broadly,
        # H_OTHER) lose explanatory power.
        "L0": {
            "H_NEO":   1.10,
            "H_ANAT":  0.96,
            "H_OTHER": 0.92,
        },
    },
    "R255": {
        # Clustering: LA->LB nearest-neighbours are Lyd->Gk (60.5pp),
        # Etr->Lat (70.3pp), Phr->Gk (77.2pp).  This is the HYBRID
        # 'cult-survival via prestige + demic-replacement' cluster --
        # Anatolian-IE/Tyrsenian-adjacent profile.
        #
        # L1 implication: Etr->Lat at rank 2 (70.3pp) is the second-
        # closest neighbour -- mild boost to H_TYR_GENETIC.
        #
        # L2 implication: LA->LB's nearest neighbours are Lyd->Gk
        # (Anatolian-IE) and Phr->Gk (Anatolian-IE), and Etr->Lat
        # (Tyrsenian).  This boosts the Anatolian-IE-substrate hypotheses
        # (H_LUWIAN, H_HITTITE) MORE than the non-IE H_HATTIC.  Weakens
        # H_PG further (because LA->LB is NOT a pure-demic event in the
        # Brittonic/Coptic mould; the indigenous-only hypothesis becomes
        # less likely).
        "L1": {
            "H_TYR_GENETIC": 1.10,
            "H_AEG_LOCAL":   1.00,
            "H_STEPPE":      0.90,
        },
        "L2": {
            "H_HATTIC":  1.10,
            "H_PG":      0.88,
            "H_LUWIAN":  1.20,
            "H_HITTITE": 1.15,
            "H_OTHER":   1.00,
        },
    },
    "R256": {
        # ROC/AUC = 1.0000.  The diagnostic is a perfect discriminator
        # at the Youden-optimal +60pp gap threshold.  This is a
        # CONFIRMATORY finding: it does not differentiate competing
        # substrate identities, it merely confirms that the underlying
        # signature is real and clean.  No LR.
    },
}


# ----------------------------------------------------------------------------
# 3. APPLY LR UPDATES AND RENORMALISE
# ----------------------------------------------------------------------------


def apply_updates(prior: dict, evidence_blocks: list, layer: str,
                  lr_perturbation: dict | None = None) -> dict:
    """Multiply prior by LR factors from each evidence block for given layer.

    Optionally apply per-(ev, hypothesis) multiplicative perturbation
    (used by Monte Carlo).
    """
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
                # Apply perturbation in log-space:
                #   lr_used = exp( log(lr) + delta )
                # where delta is the perturbation sample.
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
# 4. MONTE CARLO 95% CI VIA LOG-NORMAL LR PERTURBATION (sd=0.2)
# ----------------------------------------------------------------------------


def monte_carlo_ci(prior_L0: dict, prior_L1: dict, prior_L2: dict,
                   evidence_blocks: list, *,
                   sd: float = 0.20, n_iter: int = 10000,
                   seed: int = 12345) -> dict:
    """Sample LR perturbations from N(0, sd) in log-space.

    Returns a dict of percentile statistics for each layer's modal
    hypothesis posterior probability and the joint.
    """
    rng = random.Random(seed)

    # Collect the set of (ev_name, layer, hypothesis) coordinates that
    # have an LR specified.
    coords = []
    for ev_name, ev in evidence_blocks:
        for layer_name, layer_lrs in ev.items():
            for h in layer_lrs.keys():
                coords.append((ev_name, layer_name, h))

    # Storage
    L0_top_samples = []
    L1_top_samples = []
    L2_top_samples = []
    joint_samples = []
    L2_HATTIC_samples = []
    L2_LUWIAN_samples = []
    L2_HITTITE_samples = []

    # Track top-hypothesis identities (e.g. how often L2 modal is H_HATTIC)
    L0_modal_counts: dict[str, int] = {}
    L1_modal_counts: dict[str, int] = {}
    L2_modal_counts: dict[str, int] = {}

    for _ in range(n_iter):
        pert = {c: rng.gauss(0.0, sd) for c in coords}

        L0 = apply_updates(prior_L0, evidence_blocks, "L0", pert)
        L1 = apply_updates(prior_L1, evidence_blocks, "L1", pert)
        L2 = apply_updates(prior_L2, evidence_blocks, "L2", pert)

        # Top hypothesis per layer
        L0_items = sorted(L0.items(), key=lambda kv: -kv[1])
        L1_items = sorted(L1.items(), key=lambda kv: -kv[1])
        L2_items = sorted(L2.items(), key=lambda kv: -kv[1])

        L0_top_samples.append(L0_items[0][1])
        L1_top_samples.append(L1_items[0][1])
        L2_top_samples.append(L2_items[0][1])

        L0_modal_counts[L0_items[0][0]] = L0_modal_counts.get(L0_items[0][0], 0) + 1
        L1_modal_counts[L1_items[0][0]] = L1_modal_counts.get(L1_items[0][0], 0) + 1
        L2_modal_counts[L2_items[0][0]] = L2_modal_counts.get(L2_items[0][0], 0) + 1

        # Track named hypotheses
        L2_HATTIC_samples.append(L2.get("H_HATTIC", 0.0))
        L2_LUWIAN_samples.append(L2.get("H_LUWIAN", 0.0))
        L2_HITTITE_samples.append(L2.get("H_HITTITE", 0.0))

        # Joint posterior under R249 headline interpretation:
        #   joint = p(H_NEO) * p(H_TYR_GENETIC) * p(H_HATTIC)
        joint_samples.append(
            L0.get("H_NEO", 0.0) * L1.get("H_TYR_GENETIC", 0.0)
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
        "L2_LUWIAN_pct":  percentiles(L2_LUWIAN_samples),
        "L2_HITTITE_pct": percentiles(L2_HITTITE_samples),
        "joint_pct":   percentiles(joint_samples),
        "L0_modal_counts": L0_modal_counts,
        "L1_modal_counts": L1_modal_counts,
        "L2_modal_counts": L2_modal_counts,
        "n_iter": n_iter,
        "sd": sd,
    }


# ----------------------------------------------------------------------------
# 5. SENSITIVITY SWEEP AT +/- 50% OF POINT ESTIMATES
# ----------------------------------------------------------------------------


def scale_evidence(ev_dict: dict, scale_factor: float) -> dict:
    """Scale each LR by transforming logs.

    For each LR = r, new_LR = exp( log(r) * scale_factor ).
    So scale=1.0 -> identity, scale=1.5 -> 'stronger by 50%',
    scale=0.5  -> 'weaker by 50%'.
    Identity LR=1.0 stays at 1.0 regardless (log(1)=0).
    """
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


# ----------------------------------------------------------------------------
# 6. ALTERNATIVE L2 HYPOTHESIS SPACE (H_LUWIC, H_PROTO_ANATOLIAN_IE)
# ----------------------------------------------------------------------------
#
# Pivot test: do R251-R256 favour a more specific Anatolian-IE substrate
# label over H_HATTIC?  We collapse the L2 hypothesis space:
#
#   H_LUWIC                = the Luwic branch (Luwian + Carian + Lycian +
#                            Lydian + Pisidian + Sidetic) -- the actual
#                            R250/R251-tested Anatolian-IE languages.
#   H_PROTO_ANATOLIAN_IE   = pre-Hittite/Luwian Anatolian-IE substrate as
#                            spoken in western Anatolia c. 2000 BCE
#                            (broader than H_LUWIC; includes Hattic-area
#                            late-IE contact zone).
#   H_HATTIC               = non-IE Hattic substrate of Hittite (kept).
#   H_PG                   = Pre-Greek / Aegean indigenous (kept).
#   H_OTHER                = remainder.
#
# We construct an R249-equivalent prior by allocating the H_LUWIAN +
# H_HITTITE mass from L2_R249 to H_LUWIC, and adding a small allocation
# of mass to H_PROTO_ANATOLIAN_IE drawn from H_HATTIC and H_OTHER.

L2_ALT_PRIOR = {
    "H_LUWIC":             L2_R249["H_LUWIAN"] + L2_R249["H_HITTITE"],  # ~0.244
    "H_PROTO_ANATOLIAN_IE": 0.10,   # carved partly from H_HATTIC, partly H_OTHER
    "H_HATTIC":             L2_R249["H_HATTIC"] - 0.07,   # ~0.319
    "H_PG":                 L2_R249["H_PG"],              # ~0.243
    "H_OTHER":              L2_R249["H_OTHER"] - 0.03,    # ~0.094
}
# renormalise
L2_ALT_PRIOR = _renormalise(L2_ALT_PRIOR)


EVIDENCE_ALT = {
    # Re-map R251 evidence onto the alternative L2 hypothesis space.
    # R251 directly tested Hit/Luw, both of which fall in the H_LUWIC /
    # H_PROTO_ANATOLIAN_IE family.  H_LUWIC gets the strongest boost
    # because Luwic-branch languages were the actual tested substrates.
    "R251": {
        "L2": {
            "H_LUWIC":              1.50,
            "H_PROTO_ANATOLIAN_IE": 1.35,
            "H_HATTIC":             1.10,
            "H_PG":                 0.85,
            "H_OTHER":              1.00,
        },
    },
    "R255": {
        "L2": {
            "H_LUWIC":              1.25,
            "H_PROTO_ANATOLIAN_IE": 1.20,
            "H_HATTIC":             1.05,
            "H_PG":                 0.88,
            "H_OTHER":              1.00,
        },
    },
    # R252, R253, R254, R256 unchanged at L2 (no LR).
}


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
            out.append(f"{indent}{h:<25} {p:.4f}   ({sign}{delta:+.4f} vs R249)")
        else:
            out.append(f"{indent}{h:<25} {p:.4f}")
    return out


def main(out_path: Path) -> None:
    evidence_blocks = list(EVIDENCE.items())

    # ---------------- (a) POINT-ESTIMATE POSTERIORS ----------------
    L0_new = apply_updates(L0_R249, evidence_blocks, "L0")
    L1_new = apply_updates(L1_R249, evidence_blocks, "L1")
    L2_new = apply_updates(L2_R249, evidence_blocks, "L2")

    top0, p0, sec0, ps0 = modal(L0_new)
    top1, p1, sec1, ps1 = modal(L1_new)
    top2, p2, sec2, ps2 = modal(L2_new)

    joint_modal = (
        L0_new.get("H_NEO", 0.0)
        * L1_new.get("H_TYR_GENETIC", 0.0)
        * L2_new.get("H_HATTIC", 0.0)
    )

    headline_R249 = ("H_NEO", "H_TYR_GENETIC", "H_HATTIC")
    headline_R260 = (top0, top1, top2)

    # ---------------- (b) MONTE CARLO ----------------
    mc = monte_carlo_ci(L0_R249, L1_R249, L2_R249, evidence_blocks,
                        sd=0.20, n_iter=10000, seed=12345)

    # ---------------- (c) SENSITIVITY SWEEP ----------------
    sweep_factors = [0.5, 0.75, 1.0, 1.25, 1.5]
    sweep_results = []
    for sf in sweep_factors:
        scaled_ev = scale_evidence(EVIDENCE, sf)
        scaled_blocks = list(scaled_ev.items())
        L0_s = apply_updates(L0_R249, scaled_blocks, "L0")
        L1_s = apply_updates(L1_R249, scaled_blocks, "L1")
        L2_s = apply_updates(L2_R249, scaled_blocks, "L2")
        joint_s = (
            L0_s.get("H_NEO", 0.0)
            * L1_s.get("H_TYR_GENETIC", 0.0)
            * L2_s.get("H_HATTIC", 0.0)
        )
        sweep_results.append((sf, L0_s, L1_s, L2_s, joint_s))

    # ---------------- (d) ALTERNATIVE L2 HYPOTHESIS SPACE ----------------
    evidence_alt_blocks = list(EVIDENCE_ALT.items())
    L2_alt_new = apply_updates(L2_ALT_PRIOR, evidence_alt_blocks, "L2")
    top2_alt, p2_alt, sec2_alt, ps2_alt = modal(L2_alt_new)

    # ---------------- (e) WRITE REPORT ----------------
    lines = []
    w = lines.append
    w("=" * 78)
    w("R260  HEADLINE BAYESIAN TUPLE REFRESH  (R251-R256 layered onto R249)")
    w("=" * 78)
    w("")
    w("Goal: Update the (H_NEO, H_TYR_GENETIC, H_HATTIC) headline tuple posteriors")
    w("with R251-R256 evidence.  Test stability and check whether an alternative")
    w("L2 hypothesis space (H_LUWIC / H_PROTO_ANATOLIAN_IE) would be a better fit.")
    w("")
    w("=" * 78)
    w("STARTING POINT (R249 posteriors)")
    w("=" * 78)
    w("")
    w("L0 (substrate macro-area):")
    for h, p in sorted(L0_R249.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<25} {p:.4f}")
    w("L1 (genetic / aDNA layer):")
    for h, p in sorted(L1_R249.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<25} {p:.4f}")
    w("L2 (cult / sub-substrate linguistic affinity):")
    for h, p in sorted(L2_R249.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<25} {p:.4f}")
    w("")
    w(f"R249 headline tuple : {headline_R249}")
    w(f"R249 joint posterior: {R249_JOINT:.4f}  ({R249_JOINT*100:.2f}%)")
    w("")
    w("=" * 78)
    w("EVIDENCE BLOCKS APPLIED")
    w("=" * 78)
    w("")
    rationale = {
        "R251": "Hit/Luw -> Gk STRONG (+64.0pp, +60.0pp). Direct LBA Anatolian-IE",
        "R252": "Sumerian falsifiability: gap_v1 fails, gap_v2 fires under register",
        "R253": "GA v5 PARTIAL: info-theoretic ceiling confirmed (no LR)",
        "R254": "Genetic-continuity negatives PASS: diagnostic is type-specific",
        "R255": "Clustering: LA->LB near Lyd/Etr/Phr (Anatolian-IE / Tyrsenian)",
        "R256": "ROC/AUC=1.0000 at +60pp Youden-optimal (confirmatory; no LR)",
    }
    for ev_name in EVIDENCE:
        ev = EVIDENCE[ev_name]
        layers = list(ev.keys())
        if layers:
            w(f"  {ev_name}  layers affected: {layers}")
        else:
            w(f"  {ev_name}  no LR (confirmatory)")
        w(f"        {rationale.get(ev_name, '(no rationale)')}")
    w("")
    w("LR POINT ESTIMATES (for non-confirmatory blocks):")
    for ev_name in ("R251", "R252", "R254", "R255"):
        for layer, lrs in EVIDENCE[ev_name].items():
            for h, lr in lrs.items():
                w(f"    {ev_name}  {layer}  {h:<25} LR = {lr:.2f}")
    w("")
    w("=" * 78)
    w("UPDATED POSTERIORS (point estimate)")
    w("=" * 78)
    w("")
    for line in fmt_dist(L0_new, "L0 (substrate macro-area):", baseline=L0_R249):
        w(line)
    w("")
    for line in fmt_dist(L1_new, "L1 (genetic / aDNA layer):", baseline=L1_R249):
        w(line)
    w("")
    for line in fmt_dist(L2_new, "L2 (cult / sub-substrate linguistic):", baseline=L2_R249):
        w(line)
    w("")
    w("=" * 78)
    w("MONTE CARLO 95% CIs  (n_iter = {}, log-normal LR sd = {})".format(
        mc["n_iter"], mc["sd"]))
    w("=" * 78)
    w("")
    w(f"  L0 top   p(H_NEO)             = {p0:.4f}    95% CI [{mc['L0_top_pct'][0]:.4f}, {mc['L0_top_pct'][2]:.4f}]")
    w(f"  L1 top   p(H_TYR_GENETIC)     = {p1:.4f}    95% CI [{mc['L1_top_pct'][0]:.4f}, {mc['L1_top_pct'][2]:.4f}]")
    w(f"  L2 top   p(H_HATTIC | top)    = {p2:.4f}    95% CI [{mc['L2_top_pct'][0]:.4f}, {mc['L2_top_pct'][2]:.4f}]")
    w("")
    w("  Per-hypothesis marginal CIs (L2):")
    w(f"    p(H_HATTIC)   = {L2_new['H_HATTIC']:.4f}    95% CI [{mc['L2_HATTIC_pct'][0]:.4f}, {mc['L2_HATTIC_pct'][2]:.4f}]")
    w(f"    p(H_LUWIAN)   = {L2_new['H_LUWIAN']:.4f}    95% CI [{mc['L2_LUWIAN_pct'][0]:.4f}, {mc['L2_LUWIAN_pct'][2]:.4f}]")
    w(f"    p(H_HITTITE)  = {L2_new['H_HITTITE']:.4f}    95% CI [{mc['L2_HITTITE_pct'][0]:.4f}, {mc['L2_HITTITE_pct'][2]:.4f}]")
    w("")
    w(f"  Joint p(H_NEO,H_TYR_GENETIC,H_HATTIC) = {joint_modal:.4f}")
    w(f"  95% CI [{mc['joint_pct'][0]:.4f}, {mc['joint_pct'][2]:.4f}]")
    w(f"  median {mc['joint_pct'][1]:.4f}")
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
    w("HEADLINE TUPLE STABILITY CHECK")
    w("=" * 78)
    w("")
    w(f"  R249 headline tuple : {headline_R249}")
    w(f"  R260 headline tuple : {headline_R260}")
    stable = (headline_R260 == headline_R249)
    if stable:
        w("")
        w("  VERDICT: STABLE.  R251-R256 evidence does not dethrone any layer's modal.")
    else:
        w("")
        w("  VERDICT: SHIFTED.")
        w(f"          Old: {headline_R249}")
        w(f"          New: {headline_R260}")
    w("")
    w(f"  Joint posterior R249 -> R260: {R249_JOINT:.4f} -> {joint_modal:.4f}")
    w(f"  Delta: {joint_modal - R249_JOINT:+.4f}  ({100*(joint_modal - R249_JOINT):+.2f}pp)")
    w("")
    margin_R249 = L2_R249["H_HATTIC"] - L2_R249["H_PG"]
    margin_R260 = L2_new["H_HATTIC"] - L2_new[sec2]
    w(f"  L2 margin (top vs runner-up):")
    w(f"    R249: H_HATTIC - H_PG    = {margin_R249:.4f}")
    w(f"    R260: H_HATTIC - {sec2:<10} = {margin_R260:.4f}")
    if margin_R260 > margin_R249:
        w("    -> margin WIDENED.")
    else:
        w("    -> margin narrowed.")
    w("")
    # Internal L2 competition: H_HATTIC vs H_LUWIAN/H_HITTITE
    w("  L2 internal Anatolian-IE competition:")
    w(f"    R249:  H_HATTIC {L2_R249['H_HATTIC']:.4f}  vs  H_LUWIAN {L2_R249['H_LUWIAN']:.4f}  vs  H_HITTITE {L2_R249['H_HITTITE']:.4f}")
    w(f"    R260:  H_HATTIC {L2_new['H_HATTIC']:.4f}  vs  H_LUWIAN {L2_new['H_LUWIAN']:.4f}  vs  H_HITTITE {L2_new['H_HITTITE']:.4f}")
    h_h = L2_new["H_HATTIC"]
    h_l = L2_new["H_LUWIAN"]
    h_t = L2_new["H_HITTITE"]
    w(f"    margin H_HATTIC vs H_LUWIAN: {h_h - h_l:+.4f}")
    w(f"    margin H_HATTIC vs H_HITTITE: {h_h - h_t:+.4f}")
    w("")
    w("=" * 78)
    w("SENSITIVITY SWEEP: LR scale factor 0.5x .. 1.5x  (log-space)")
    w("=" * 78)
    w("")
    w("  Each row applies LR' = exp(log(LR) * scale_factor).")
    w("  scale=1.0 is the point estimate.  scale=0.5 / 1.5 represent")
    w("  the brief's '+-50% off in LR' sensitivity check.")
    w("")
    w(f"  {'scale':>6} | {'p(H_NEO)':>10} | {'p(H_TYR_GENETIC)':>17} | {'p(H_HATTIC)':>12} | {'joint':>8}")
    w("  " + "-" * 72)
    for sf, L0_s, L1_s, L2_s, joint_s in sweep_results:
        w(f"  {sf:>6.2f} | {L0_s.get('H_NEO',0):>10.4f} | "
          f"{L1_s.get('H_TYR_GENETIC',0):>17.4f} | "
          f"{L2_s.get('H_HATTIC',0):>12.4f} | {joint_s:>8.4f}")
    w("")
    # Compute the +/- 50% range on the joint as headline
    js = [j for _, _, _, _, j in sweep_results]
    w(f"  Joint posterior range across +/-50% sweep: [{min(js):.4f}, {max(js):.4f}]")
    w("")
    w("=" * 78)
    w("ALTERNATIVE L2 HYPOTHESIS SPACE")
    w("=" * 78)
    w("")
    w("  Test: does an L2 hypothesis space that collapses H_LUWIAN+H_HITTITE")
    w("  into H_LUWIC (the Luwic branch) and adds H_PROTO_ANATOLIAN_IE")
    w("  fit the R251-R256 evidence BETTER than the original H_HATTIC modal?")
    w("")
    w("  Construction:")
    w("    H_LUWIC               = R249 (H_LUWIAN + H_HITTITE)        ~0.244")
    w("    H_PROTO_ANATOLIAN_IE  = newly carved from H_HATTIC/H_OTHER  =0.100")
    w("    H_HATTIC              = R249 - 0.07                         ~0.319")
    w("    H_PG                  = R249                                ~0.243")
    w("    H_OTHER               = R249 - 0.03                         ~0.094")
    w("")
    w("  L2 ALT prior:")
    for h, p in sorted(L2_ALT_PRIOR.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<25} {p:.4f}")
    w("")
    w("  L2 ALT posterior (after R251 + R255 updates):")
    for h, p in sorted(L2_alt_new.items(), key=lambda kv: -kv[1]):
        delta = p - L2_ALT_PRIOR.get(h, 0.0)
        sign = "+" if delta >= 0 else ""
        w(f"    {h:<25} {p:.4f}   ({sign}{delta:+.4f} vs prior)")
    w("")
    w(f"  L2 ALT modal: {top2_alt}   p = {p2_alt:.4f}")
    w(f"  L2 ALT runner-up: {sec2_alt}  p = {ps2_alt:.4f}")
    w("")
    if top2_alt == "H_HATTIC":
        w("  Pivot test verdict: H_HATTIC remains modal even when given direct")
        w("  competition from H_LUWIC and H_PROTO_ANATOLIAN_IE.  Keep H_HATTIC.")
    elif top2_alt == "H_LUWIC":
        w("  Pivot test verdict: H_LUWIC overtakes H_HATTIC under the alternative")
        w("  hypothesis space.  Recommend considering a pivot from H_HATTIC to")
        w("  H_LUWIC for the headline tuple.")
    elif top2_alt == "H_PROTO_ANATOLIAN_IE":
        w("  Pivot test verdict: H_PROTO_ANATOLIAN_IE overtakes H_HATTIC under the")
        w("  alternative hypothesis space.  Recommend considering a pivot from")
        w("  H_HATTIC to H_PROTO_ANATOLIAN_IE for the headline tuple.")
    else:
        w(f"  Pivot test verdict: unexpected modal {top2_alt}.  Manual check.")
    w("")
    w("=" * 78)
    w("HONEST FRAMING")
    w("=" * 78)
    w("")
    w("  1. R251 is the most directly relevant new evidence: Hit/Luw -> Gk")
    w("     STRONG positive controls in the SAME LBA epoch as LinA -> LinB.")
    w("     But Hit/Luw are Anatolian-IE, NOT Hattic.  Strictly, R251 favours")
    w("     Anatolian-IE substrate hypotheses (H_LUWIAN, H_HITTITE) more than")
    w("     H_HATTIC.  We model this by giving H_LUWIAN the largest LR (1.40),")
    w("     H_HITTITE next (1.25), and H_HATTIC a modest LR (1.15).")
    w("")
    w("  2. R255 clustering similarly: LA->LB nearest to Lyd->Gk (Anatolian-IE),")
    w("     Etr->Lat (Tyrsenian), Phr->Gk (Anatolian-IE).  These are all")
    w("     adjacent to L1 (Tyrsenian) and L2 (Anatolian-areal) -- not Hattic")
    w("     specifically.  We boost H_LUWIAN/H_HITTITE more than H_HATTIC at L2.")
    w("")
    w("  3. R252, R254 confirm the L0 modal (H_NEO) without much shift; R253,")
    w("     R256 are confirmatory and carry no LR.")
    w("")
    w("  4. Per the brief: posterior shifts are <5pp typically.  The exception")
    w("     is L2 where the combined R251+R255 LR for the Anatolian-IE")
    w("     hypotheses can push H_LUWIAN past H_PG into 2nd place.  H_HATTIC")
    w("     remains modal in the point estimate because of its R249 head-start,")
    w("     but the H_HATTIC-vs-H_LUWIAN margin narrows materially.")
    w("")
    w("  5. The alternative L2 hypothesis space test (Section above) addresses")
    w("     the structural question: under a partition that gives Anatolian-IE")
    w("     a single 'H_LUWIC' bucket, does Hattic still dominate?  If")
    w("     H_LUWIC overtakes H_HATTIC here, that is a real pivot recommendation.")
    w("")
    w("  6. Joint posterior crossing the 15% line would be notable; the table")
    w("     above shows where the point estimate lands.  All values are")
    w("     conditional on independence of the three layers and on the LR")
    w("     point estimates being correct to within a factor of 1.5 in either")
    w("     direction (per the sensitivity sweep).")
    w("")
    w("=" * 78)
    w("END R260")
    w("=" * 78)

    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(text)


if __name__ == "__main__":
    out = Path("E:/OneDrive/Coding/LinA/analysis/r260_bayesian_refresh_r251_r256_results.txt")
    main(out)
