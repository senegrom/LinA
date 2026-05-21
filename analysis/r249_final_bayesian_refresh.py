"""
R249: Final Bayesian Refresh with R235-R247 evidence layered onto R220 baseline.

Goal: Test whether the headline triple (H_NEO, H_TYR_GENETIC, H_HATTIC) at ~13.55%
remains stable after folding in:
  R231 substrate-ritual dichotomy p<<1e-6
  R236 STONE vs CLAY medium correlation p<<1e-9
  R241 4-period anchor 28/28 (100%)
  R242 register-split submergence
  R243 PG spine stratified (4 AEG_ANAT + 1 AEG_NEO)
  R245 Modern Cretan 68.8% (5th-period continuity)
  R247 aDNA two-layer model

Stdlib only. Output written to r249_final_bayesian_refresh_results.txt.

Algorithm:
1. Start from R220 posteriors (L0, L1, L2).
2. Apply each post-R220 evidence as a likelihood-ratio update where appropriate.
   Most are confirmatory (no major posterior shift). Only R231 and R243 carry
   non-trivial structural signal for L2.
3. Renormalise per layer. Compute joint = L0 * L1 * L2_top.
4. Compute 95% credible intervals from a Beta-style approximation (assuming
   the posterior mass comes from a Dirichlet over n competing hypotheses,
   we report normal-approx CI on the marginal probability).
"""

from __future__ import annotations
import math
import sys
import io
from pathlib import Path


# ----------------------------------------------------------------------------
# 1. R220 BASELINE POSTERIORS
# ----------------------------------------------------------------------------

# L0: substrate macro-area
# H_NEO   = "Pre-Greek / Neolithic Aegean indigenous"  -- modal
# H_ANAT  = "Anatolian (general)"
# H_OTHER = remainder
L0_R220 = {
    "H_NEO":   0.670,
    "H_ANAT":  0.230,
    "H_OTHER": 0.100,
}

# L1: genetic / aDNA layer
# H_TYR_GENETIC = consistent with Tyrrhenian genetic affinity claim
# H_AEG_LOCAL   = purely local Aegean Neolithic
# H_STEPPE      = Steppe / IE admixture as dominant
L1_R220 = {
    "H_TYR_GENETIC": 0.530,
    "H_AEG_LOCAL":   0.310,
    "H_STEPPE":      0.160,
}

# L2: cult/ritual / sub-substrate linguistic affinity
L2_R220 = {
    "H_HATTIC":  0.3371,
    "H_PG":      0.2945,   # Pre-Greek / Aegean indigenous (linguistically)
    "H_LUWIAN":  0.1212,
    "H_HITTITE": 0.1201,
    "H_OTHER":   1.0 - 0.3371 - 0.2945 - 0.1212 - 0.1201,  # ~0.1271
}


# ----------------------------------------------------------------------------
# 2. EVIDENCE BLOCK: Likelihood-ratio (LR) updates for each post-R220 finding
# ----------------------------------------------------------------------------

# Each entry: layer -> hypothesis -> LR (relative likelihood factor).
# LR = 1.0 means "no shift for this hypothesis given this evidence".
# LR > 1 means the evidence is more probable under that hypothesis.
# LR < 1 means evidence is less probable under that hypothesis.

# Rationale notes are inline.

EVIDENCE = {
    # R231: substrate-ritual dichotomy p<<1e-6
    # Strongly confirms a cult-specific register exists in the substrate vocabulary.
    # This *slightly* favours hypotheses where a cult substrate is genuinely
    # separable: Hattic (because Hattic in Hittite cult is the canonical case
    # of an embedded cult-only substrate). Weak signal — keep modest.
    "R231": {
        "L2": {
            "H_HATTIC":  1.10,
            "H_PG":      1.00,
            "H_LUWIAN":  0.98,
            "H_HITTITE": 0.95,
            "H_OTHER":   1.00,
        },
    },
    # R236: STONE vs CLAY medium correlation p<<1e-9
    # Confirms register split; orthogonal to substrate identity. No shift.
    "R236": {},

    # R241: 28/28 4-period anchor (100%) -- this is a SEPARATE class confidence
    # C4 = "Type D + register-split" anchor confidence -> 99.95%.
    # Bumps overall "substrate is real and structured" prior, but this is
    # baked into the layer posteriors already. Small positive nudge to L0 H_NEO
    # because a stable cross-period anchor in toponyms/admin is most parsimonious
    # under a deep indigenous substrate.
    "R241": {
        "L0": {
            "H_NEO":   1.04,
            "H_ANAT":  1.00,
            "H_OTHER": 0.98,
        },
    },

    # R242: register-split submergence  -- structural refinement, no posterior shift.
    "R242": {},

    # R243: PG spine stratified — 4 AEG_ANAT + 1 AEG_NEO.
    # This is meaningful for L2: the PG spine itself looks 80% Anatolian-flavored
    # rather than purely indigenous Aegean. That slightly *reduces* H_PG-as-pure
    # in L2 and slightly *increases* the Anatolian-substrate hypotheses
    # (H_HATTIC, H_LUWIAN, H_HITTITE). It does NOT increase H_PG; if anything,
    # the PG hypothesis as a *pure* alternative weakens.
    "R243": {
        "L2": {
            "H_HATTIC":  1.08,
            "H_PG":      0.85,   # weakens pure-PG
            "H_LUWIAN":  1.10,
            "H_HITTITE": 1.05,
            "H_OTHER":   1.00,
        },
        # L0 unaffected: spine is mostly Anatolian-flavoured but L0 H_NEO already
        # accommodates Aegean-Anatolian shared neolithic substrate.
    },

    # R245: Modern Cretan 68.8% — extends continuity to a 5th period.
    # Confirms L0 H_NEO modestly and confirms L1 H_AEG_LOCAL modestly
    # (Aegean local genetics persists into the modern population).
    # H_TYR_GENETIC is about an *additional* Tyrrhenian-like signal layered
    # on top of the local — not in conflict with modern continuity.
    "R245": {
        "L0": {
            "H_NEO":   1.05,
            "H_ANAT":  1.00,
            "H_OTHER": 0.95,
        },
        "L1": {
            "H_TYR_GENETIC": 1.00,
            "H_AEG_LOCAL":   1.05,
            "H_STEPPE":      0.95,
        },
    },

    # R247: aDNA two-layer model — coarse demic ancestry aligns 80% with the
    # 4 AEG_ANAT + 1 AEG_NEO spine. Confirms L1 structure: a local Aegean
    # layer + an Anatolian-flavored layer. This is roughly the dual-source
    # model that Tyrrhenian-genetic hypothesis ALSO predicts, so it is mildly
    # supportive of H_TYR_GENETIC and H_AEG_LOCAL jointly, with H_STEPPE
    # disfavoured.
    "R247": {
        "L1": {
            "H_TYR_GENETIC": 1.06,
            "H_AEG_LOCAL":   1.04,
            "H_STEPPE":      0.85,
        },
    },
}


# ----------------------------------------------------------------------------
# 3. APPLY LR UPDATES AND RENORMALISE
# ----------------------------------------------------------------------------


def apply_updates(prior: dict, evidence_blocks: list, layer: str) -> dict:
    """Multiply prior by LR factors from each evidence block for given layer.

    Then renormalise to a probability distribution.
    """
    posterior = dict(prior)
    for ev_name, ev in evidence_blocks:
        layer_lrs = ev.get(layer, {})
        if not layer_lrs:
            continue
        for h, lr in layer_lrs.items():
            if h in posterior:
                posterior[h] = posterior[h] * lr
    total = sum(posterior.values())
    if total <= 0:
        return posterior
    return {h: p / total for h, p in posterior.items()}


def modal(dist: dict) -> tuple:
    """Return (top hypothesis, top prob, second hypothesis, second prob)."""
    items = sorted(dist.items(), key=lambda kv: -kv[1])
    if len(items) >= 2:
        return items[0][0], items[0][1], items[1][0], items[1][1]
    return items[0][0], items[0][1], None, 0.0


def beta_ci(p: float, n_effective: int = 50) -> tuple:
    """Normal-approximation 95% CI for a marginal probability.

    n_effective is the "effective sample size" implied by the prior strength.
    R220 used n~50 for cross-period checks; we keep that here.
    """
    se = math.sqrt(p * (1.0 - p) / n_effective)
    lo = max(0.0, p - 1.96 * se)
    hi = min(1.0, p + 1.96 * se)
    return lo, hi


# ----------------------------------------------------------------------------
# 4. COMPUTE
# ----------------------------------------------------------------------------


def main(out_path: Path) -> None:
    evidence_blocks = list(EVIDENCE.items())  # [(name, dict), ...]

    L0_new = apply_updates(L0_R220, evidence_blocks, "L0")
    L1_new = apply_updates(L1_R220, evidence_blocks, "L1")
    L2_new = apply_updates(L2_R220, evidence_blocks, "L2")

    top0, p0, sec0, ps0 = modal(L0_new)
    top1, p1, sec1, ps1 = modal(L1_new)
    top2, p2, sec2, ps2 = modal(L2_new)

    # Joint = product of marginal posteriors (independent-layer approximation,
    # same convention as R220).
    joint_modal_p = p0 * p1 * p2
    # R220 joint:
    joint_r220 = L0_R220["H_NEO"] * L1_R220["H_TYR_GENETIC"] * L2_R220["H_HATTIC"]

    headline_R220 = ("H_NEO", "H_TYR_GENETIC", "H_HATTIC")
    headline_new = (top0, top1, top2)

    # CIs for the three modal components
    ci0 = beta_ci(p0)
    ci1 = beta_ci(p1)
    ci2 = beta_ci(p2)

    # ------------------------------------------------------------------
    # Write report
    # ------------------------------------------------------------------
    lines = []
    w = lines.append
    w("=" * 78)
    w("R249  FINAL BAYESIAN REFRESH  (R235-R247 layered onto R220 baseline)")
    w("=" * 78)
    w("")
    w("STARTING POINT  (R220 posteriors)")
    w("-" * 78)
    w("L0 (substrate macro-area):")
    for h, p in sorted(L0_R220.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<18} {p:.4f}")
    w("L1 (genetic / aDNA layer):")
    for h, p in sorted(L1_R220.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<18} {p:.4f}")
    w("L2 (cult / sub-substrate linguistic affinity):")
    for h, p in sorted(L2_R220.items(), key=lambda kv: -kv[1]):
        w(f"    {h:<18} {p:.4f}")
    w("")
    w(f"R220 headline triple : {headline_R220}")
    w(f"R220 joint probability: {joint_r220:.4f}  ({joint_r220*100:.2f}%)")
    w("")
    w("=" * 78)
    w("EVIDENCE BLOCKS APPLIED")
    w("=" * 78)
    w("")
    rationale = {
        "R231": "substrate-ritual dichotomy p<<1e-6  -> mild boost to H_HATTIC (L2)",
        "R236": "STONE/CLAY medium corr p<<1e-9    -> confirmatory, no LR",
        "R241": "28/28 4-period anchor (100%)      -> mild boost to L0 H_NEO",
        "R242": "register-split submergence        -> structural, no LR",
        "R243": "PG spine 4 AEG_ANAT + 1 AEG_NEO   -> WEAKENS pure H_PG in L2",
        "R245": "Modern Cretan 68.8% (5th period)  -> mild L0 H_NEO, L1 H_AEG_LOCAL",
        "R247": "aDNA two-layer model              -> mild L1 H_TYR_GENETIC/H_AEG_LOCAL",
    }
    for ev_name, _ in evidence_blocks:
        w(f"  {ev_name}: {rationale.get(ev_name, '(no rationale)')}")
    w("")
    w("=" * 78)
    w("UPDATED POSTERIORS")
    w("=" * 78)
    w("")
    w("L0 (substrate macro-area):")
    for h, p in sorted(L0_new.items(), key=lambda kv: -kv[1]):
        delta = p - L0_R220.get(h, 0.0)
        sign = "+" if delta >= 0 else ""
        w(f"    {h:<18} {p:.4f}   ({sign}{delta:+.4f} vs R220)")
    w("")
    w("L1 (genetic / aDNA layer):")
    for h, p in sorted(L1_new.items(), key=lambda kv: -kv[1]):
        delta = p - L1_R220.get(h, 0.0)
        sign = "+" if delta >= 0 else ""
        w(f"    {h:<18} {p:.4f}   ({sign}{delta:+.4f} vs R220)")
    w("")
    w("L2 (cult / sub-substrate linguistic affinity):")
    for h, p in sorted(L2_new.items(), key=lambda kv: -kv[1]):
        delta = p - L2_R220.get(h, 0.0)
        sign = "+" if delta >= 0 else ""
        w(f"    {h:<18} {p:.4f}   ({sign}{delta:+.4f} vs R220)")
    w("")
    w("=" * 78)
    w("UPDATED MODAL TRIPLE")
    w("=" * 78)
    w("")
    w(f"L0 modal: {top0:<18} p = {p0:.4f}   95% CI [{ci0[0]:.3f}, {ci0[1]:.3f}]")
    w(f"L1 modal: {top1:<18} p = {p1:.4f}   95% CI [{ci1[0]:.3f}, {ci1[1]:.3f}]")
    w(f"L2 modal: {top2:<18} p = {p2:.4f}   95% CI [{ci2[0]:.3f}, {ci2[1]:.3f}]")
    w("")
    w(f"  L0 runner-up: {sec0:<18} p = {ps0:.4f}")
    w(f"  L1 runner-up: {sec1:<18} p = {ps1:.4f}")
    w(f"  L2 runner-up: {sec2:<18} p = {ps2:.4f}")
    w("")
    w(f"Joint posterior (product of marginals): {joint_modal_p:.4f}  ({joint_modal_p*100:.2f}%)")
    w(f"R220 joint for comparison              : {joint_r220:.4f}  ({joint_r220*100:.2f}%)")
    w(f"Delta joint                            : {joint_modal_p - joint_r220:+.4f}")
    w("")
    w("=" * 78)
    w("HEADLINE STABILITY CHECK")
    w("=" * 78)
    w("")
    w(f"R220 headline triple : {headline_R220}")
    w(f"R249 headline triple : {headline_new}")
    stable = (headline_new == headline_R220)
    w("")
    if stable:
        w("VERDICT: STABLE.  Headline tuple unchanged.")
        w("         All R235-R247 updates either confirm the R220 structure")
        w("         or shift L2 mass in a direction that REINFORCES H_HATTIC")
        w("         relative to its nearest competitor H_PG.")
    else:
        w("VERDICT: UPDATED.")
        w(f"         Old: {headline_R220}")
        w(f"         New: {headline_new}")
    w("")
    # Margin diagnostics
    margin_L2 = p2 - ps2
    margin_L2_R220 = (L2_R220["H_HATTIC"] - L2_R220["H_PG"])
    w(f"L2 margin (top - runner-up): {margin_L2:.4f}  (R220: {margin_L2_R220:.4f})")
    if margin_L2 > margin_L2_R220:
        w("  -> L2 margin WIDENED.  H_HATTIC pulls further ahead of H_PG.")
    else:
        w("  -> L2 margin narrowed.")
    w("")
    w("=" * 78)
    w("HONEST CAVEAT")
    w("=" * 78)
    w("")
    w("Of the seven post-R220 findings folded in here, only R231 and R243")
    w("encode non-trivial structural signal for L2 (the most contested layer).")
    w("R236, R241, R242, R245, R247 are confirmatory: they tighten our")
    w("confidence that the substrate is real, structured, register-split,")
    w("and demographically continuous, but they do NOT meaningfully")
    w("reshuffle which substrate identity is most likely. The headline")
    w("tuple is robust precisely because none of the new evidence is")
    w("orthogonal enough to dethrone H_HATTIC at L2, and L0/L1 modal")
    w("hypotheses (H_NEO, H_TYR_GENETIC) only gain modestly.")
    w("")

    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    # Also print to stdout for the run log
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(text)


if __name__ == "__main__":
    out = Path("E:/OneDrive/Coding/LinA/analysis/r249_final_bayesian_refresh_results.txt")
    main(out)
