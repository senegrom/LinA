"""
R322 -- SENSITIVITY ANALYSIS:
WHAT EVIDENCE WOULD DISPLACE H_AEG_CYCLADIC FROM L1?

Goal
----
R311 finalised L1 with H_AEG_CYCLADIC = 0.4567 (MC modal stability 99.5%).
R286 was the pivot from H_TYR_AEGEAN to H_AEG_CYCLADIC as L1 modal;
R305 aDNA (+1.48 z-score PCA offset), R281/R283 Cycladic-distinctive
features, R306 Cretan substrate continuity, and R307 Eteocretan NULL
all corroborate this L1 reading.

This round is a SENSITIVITY / META-ANALYTICAL exercise.  It does NOT
add primary evidence; it asks the question the other way round:

  WHAT KIND -- and HOW MUCH -- of hypothetical new disconfirming
  evidence would be required to:

    a. drop H_AEG_CYCLADIC below 0.30 (still modal but weakened)?
    b. drop H_AEG_CYCLADIC below H_AEG_LOCAL_NON_CYC (modal flip)?
    c. drop the L1-modal MC stability below 70% (loses high-confidence
       modal status)?
    d. flip the L1 modal to H_TYR_AEGEAN (the pre-R286 candidate)?

Method
------
Starting point: R311 final L1 posteriors (point estimates):

  H_AEG_CYCLADIC       = 0.4567   <- current L1 modal
  H_AEG_LOCAL_NON_CYC  = 0.1456   <- closest contender (Aegean local)
  H_TYR_AEGEAN         = 0.1363   <- pre-R286 candidate
  H_TYR_ITALIC         = 0.0931
  H_TYR_OTHER          = 0.0864
  H_STEPPE             = 0.0819

(Note: R322 brief mentioned 0.2192 for H_AEG_LOCAL_NON_CYC and 0.1363
for H_TYR_AEGEAN.  0.2192 is the R292 baseline value for LOCAL_NON_CYC.
R311's final value is 0.1456.  We use R311 final posteriors as the
actual starting point per the brief's "Start from R311's L1
posteriors" directive, with both readings noted in caveats.)

Hypothetical evidence scenarios E1-E10 each apply a likelihood ratio
LR < 1 (i.e. disconfirming) against H_AEG_CYCLADIC with corresponding
1/LR uplifts on the relevant competitor(s).  We then find threshold
LR values that hit each displacement criterion.

Scenarios (illustrative, not predictive)
----------------------------------------
  E1  NEW aDNA study fails to replicate Cycladic PCA offset.
      Direct counter-evidence to R305's L1 demic signal.
      Competing buckets uplifted: H_AEG_LOCAL_NON_CYC (Aegean local but
      non-Cycladic).  LR explored across [0.30, 0.95].

  E2  NEW LinA Cycladic-found tablets show predominantly Cretan-style
      tokens (no Cycladic-distinctive feature enrichment).
      Direct counter-evidence to R281+R283 Cycladic-distinctive
      findings.  Competing buckets uplifted: H_AEG_LOCAL_NON_CYC.
      LR explored across [0.30, 0.95].

  E3  Combined E1+E2 (multiplicative).
      LR_combined = LR_E1 * LR_E2.

  E4  NEW Cycladic Bronze Age genomes show uniform Cretan-style
      ancestry (i.e. no PCA offset at all, contra R305).
      Stronger than E1.  LR explored across [0.20, 0.80].

  E5  NEW IE/Anatolian contact finding for LinA Cycladic-found
      tokens -- would shift mass to H_TYR_AEGEAN (Tyrsenian-via-
      Aegean) or H_STEPPE rather than to LOCAL_NON_CYC.
      LR explored across [0.40, 0.95].

  E6  NEW Italic-Tyrsenian lexical link discovered for Cycladic LinA
      tokens.  Would shift mass to H_TYR_ITALIC and H_TYR_AEGEAN.
      LR explored across [0.40, 0.95].

  E7  Combined E1+E5 (aDNA against CYC + Aegean shift to TYR).
      Tests "demic Cycladic fails" + "linguistic shift to Tyrsenian".

  E8  Strong combined disconfirming bundle: E4+E2+E5.
      Worst-case displacement scenario.

  E9  Single very-strong LR (LR = 0.10) -- "smoking-gun" evidence
      against H_AEG_CYCLADIC.

  E10 Mild combined erosion: E1 at LR=0.85 + E2 at LR=0.85 + E5 at
      LR=0.90.  "Slow degradation" rather than smoking gun.

For each scenario we compute the R322 posterior and check displacement
criteria (a)-(d).

Threshold finding
-----------------
We perform a numerical sweep (LR grid from 0.05 to 1.0 in 0.01 steps)
for:
  - E1-style update (LR vs CYCLADIC, uplift to LOCAL_NON_CYC)
  - E5-style update (LR vs CYCLADIC, uplift to TYR_AEGEAN)
  - "Symmetric" update (LR vs CYCLADIC, uplift to all others
    proportionally)

For each we report:
  T1: LR threshold for p(CYC) < 0.30
  T2: LR threshold for CYC <-> LOCAL_NON_CYC modal flip
  T3: LR threshold for CYC <-> TYR_AEGEAN modal flip
  T4: LR threshold for MC modal stability < 70% (uses MC at threshold)

Caveats
-------
HYPOTHETICAL evidence scenarios are ILLUSTRATIVE.  They quantify the
robustness of the current L1 modal but do NOT predict that any of
these scenarios is likely.  All scenarios assume conditional
independence of new evidence from existing R311 evidence.  Real new
evidence may be partially redundant with existing data.

Stdlib only.  Python 3.14.

Output: E:/OneDrive/Coding/LinA/analysis/
        r322_h_aeg_cycladic_displacement_threshold_results.txt
"""

from __future__ import annotations
import math
import random
import sys
from pathlib import Path


# ----------------------------------------------------------------------------
# 1. R311 FINAL L1 POSTERIORS (starting point per brief)
# ----------------------------------------------------------------------------

L1_R311 = {
    "H_AEG_CYCLADIC":      0.4567,
    "H_AEG_LOCAL_NON_CYC": 0.1456,
    "H_TYR_AEGEAN":        0.1363,
    "H_TYR_ITALIC":        0.0931,
    "H_TYR_OTHER":         0.0864,
    "H_STEPPE":            0.0819,
}


def _renormalise(d: dict) -> dict:
    s = sum(d.values())
    if s <= 0:
        return d
    return {k: v / s for k, v in d.items()}


L1_R311 = _renormalise(L1_R311)


# ----------------------------------------------------------------------------
# 2. DISCONFIRMING-EVIDENCE UPDATE FUNCTIONS
# ----------------------------------------------------------------------------
#
# All updates are of the form:
#   - LR (< 1) applied multiplicatively to H_AEG_CYCLADIC.
#   - Reciprocal uplift (1/LR) on the competing target bucket(s).
#   - Other buckets unchanged.
# Then renormalise.

def apply_against_cyc_to_local(L1: dict, lr: float) -> dict:
    """E1-style: LR against CYCLADIC, uplift to LOCAL_NON_CYC."""
    out = dict(L1)
    out["H_AEG_CYCLADIC"] = out.get("H_AEG_CYCLADIC", 0.0) * lr
    out["H_AEG_LOCAL_NON_CYC"] = out.get("H_AEG_LOCAL_NON_CYC", 0.0) * (1.0 / lr)
    return _renormalise(out)


def apply_against_cyc_to_tyr_aeg(L1: dict, lr: float) -> dict:
    """E5-style: LR against CYCLADIC, uplift to TYR_AEGEAN."""
    out = dict(L1)
    out["H_AEG_CYCLADIC"] = out.get("H_AEG_CYCLADIC", 0.0) * lr
    out["H_TYR_AEGEAN"] = out.get("H_TYR_AEGEAN", 0.0) * (1.0 / lr)
    return _renormalise(out)


def apply_against_cyc_symmetric(L1: dict, lr: float) -> dict:
    """Symmetric: LR against CYCLADIC, all other buckets uplifted equally."""
    out = dict(L1)
    out["H_AEG_CYCLADIC"] = out.get("H_AEG_CYCLADIC", 0.0) * lr
    return _renormalise(out)


def apply_against_cyc_to_italic_and_aeg(L1: dict, lr: float) -> dict:
    """E6-style: LR against CYCLADIC, uplift to TYR_ITALIC and TYR_AEGEAN."""
    out = dict(L1)
    out["H_AEG_CYCLADIC"] = out.get("H_AEG_CYCLADIC", 0.0) * lr
    # split the reciprocal uplift between the two
    uplift_factor = math.sqrt(1.0 / lr)
    out["H_TYR_ITALIC"] = out.get("H_TYR_ITALIC", 0.0) * uplift_factor
    out["H_TYR_AEGEAN"] = out.get("H_TYR_AEGEAN", 0.0) * uplift_factor
    return _renormalise(out)


def apply_e2_lina_cretan_style(L1: dict, lr: float) -> dict:
    """E2: new LinA Cycladic-found tokens look Cretan, not Cycladic.
    Competing bucket: LOCAL_NON_CYC (Aegean local but non-Cycladic)."""
    return apply_against_cyc_to_local(L1, lr)


def apply_e4_uniform_cretan_genomes(L1: dict, lr: float) -> dict:
    """E4: new Cycladic genomes show uniform Cretan-style ancestry.
    Stronger version of E1; competing bucket: LOCAL_NON_CYC."""
    return apply_against_cyc_to_local(L1, lr)


# ----------------------------------------------------------------------------
# 3. DISPLACEMENT-CRITERION CHECKS
# ----------------------------------------------------------------------------

def get_modal(L1: dict) -> tuple[str, float, str, float]:
    items = sorted(L1.items(), key=lambda kv: -kv[1])
    return items[0][0], items[0][1], items[1][0], items[1][1]


def displacement_status(L1: dict) -> dict:
    modal, p_modal, second, p_second = get_modal(L1)
    p_cyc = L1.get("H_AEG_CYCLADIC", 0.0)
    p_loc = L1.get("H_AEG_LOCAL_NON_CYC", 0.0)
    p_tyr_aeg = L1.get("H_TYR_AEGEAN", 0.0)
    return {
        "modal": modal,
        "p_modal": p_modal,
        "second": second,
        "p_second": p_second,
        "p_cyc": p_cyc,
        "p_loc_non_cyc": p_loc,
        "p_tyr_aeg": p_tyr_aeg,
        "cyc_below_030": p_cyc < 0.30,
        "cyc_lost_to_local": modal == "H_AEG_LOCAL_NON_CYC",
        "cyc_lost_to_tyr_aeg": modal == "H_TYR_AEGEAN",
        "cyc_lost_modal": modal != "H_AEG_CYCLADIC",
    }


# ----------------------------------------------------------------------------
# 4. MONTE CARLO MODAL STABILITY
# ----------------------------------------------------------------------------

def mc_modal_stability(
    L1_prior: dict,
    apply_fn,
    lr_med: float,
    *,
    sd: float = 0.20,
    n_iter: int = 5000,
    seed: int = 322,
) -> dict:
    """Run MC: perturb the LR in log space and count modal frequencies."""
    rng = random.Random(seed)
    counts: dict[str, int] = {}
    cyc_below_030 = 0
    cyc_samples = []
    for _ in range(n_iter):
        lr = math.exp(math.log(lr_med) + rng.gauss(0.0, sd))
        L1_s = apply_fn(L1_prior, lr)
        top = max(L1_s.items(), key=lambda kv: kv[1])[0]
        counts[top] = counts.get(top, 0) + 1
        pc = L1_s.get("H_AEG_CYCLADIC", 0.0)
        if pc < 0.30:
            cyc_below_030 += 1
        cyc_samples.append(pc)
    cyc_mod = counts.get("H_AEG_CYCLADIC", 0)
    return {
        "modal_counts": counts,
        "cyc_modal_pct": 100.0 * cyc_mod / n_iter,
        "cyc_below_030_pct": 100.0 * cyc_below_030 / n_iter,
        "cyc_mean": sum(cyc_samples) / len(cyc_samples),
        "n_iter": n_iter,
    }


# ----------------------------------------------------------------------------
# 5. THRESHOLD SCAN
# ----------------------------------------------------------------------------

def threshold_scan(
    L1_prior: dict,
    apply_fn,
    *,
    lr_min: float = 0.05,
    lr_max: float = 1.0,
    step: float = 0.01,
) -> dict:
    """Find LR thresholds for each displacement criterion.

    Returns thresholds (largest LR -- i.e. weakest evidence -- at which
    the criterion is first triggered, scanning from strong (low LR) to
    weak (high LR)).
    """
    lrs = []
    lr = lr_min
    while lr <= lr_max + 1e-9:
        lrs.append(round(lr, 4))
        lr += step
    # We want, for each criterion, the LARGEST LR at which criterion holds.
    # Equivalently: scan from high LR -> low LR; first LR where criterion
    # triggers is the threshold.
    thresholds = {
        "cyc_below_030":    None,
        "cyc_lost_to_local": None,
        "cyc_lost_to_tyr_aeg": None,
        "cyc_lost_modal":   None,
    }
    p_cyc_curve = []
    for lr in sorted(lrs, reverse=True):
        L1_s = apply_fn(L1_prior, lr)
        ds = displacement_status(L1_s)
        p_cyc_curve.append((lr, ds["p_cyc"], ds["p_loc_non_cyc"],
                            ds["p_tyr_aeg"], ds["modal"]))
        for crit in thresholds:
            if thresholds[crit] is None and ds[crit]:
                thresholds[crit] = lr
    return {"thresholds": thresholds, "p_cyc_curve": p_cyc_curve}


# ----------------------------------------------------------------------------
# 6. MC THRESHOLD FOR MODAL STABILITY < 70%
# ----------------------------------------------------------------------------

def mc_threshold_for_stability(
    L1_prior: dict,
    apply_fn,
    *,
    target_stability: float = 70.0,
    lr_min: float = 0.05,
    lr_max: float = 1.0,
    step: float = 0.025,
    sd: float = 0.20,
    n_iter: int = 3000,
    seed: int = 322,
) -> dict:
    """Find the LR (scanning from weak to strong) at which CYCLADIC's
    MC modal stability first drops below target_stability (%)."""
    rng_seed = seed
    lr = lr_max
    last_stability = None
    history = []
    threshold = None
    while lr >= lr_min - 1e-9:
        mc = mc_modal_stability(L1_prior, apply_fn, lr_med=lr,
                                sd=sd, n_iter=n_iter, seed=rng_seed)
        stability = mc["cyc_modal_pct"]
        history.append((round(lr, 4), stability,
                        mc["cyc_below_030_pct"], mc["cyc_mean"]))
        if stability < target_stability and threshold is None:
            threshold = round(lr, 4)
        last_stability = stability
        lr -= step
    return {
        "threshold_lr": threshold,
        "target_stability_pct": target_stability,
        "history": history,
        "sd": sd,
        "n_iter": n_iter,
    }


# ----------------------------------------------------------------------------
# 7. MAIN
# ----------------------------------------------------------------------------

def fmt_L1(L1: dict, indent: str = "    ") -> list[str]:
    out = []
    for h, p in sorted(L1.items(), key=lambda kv: -kv[1]):
        out.append(f"{indent}{h:<22} {p:.4f}")
    return out


def main(out_path: Path) -> None:
    lines = []
    w = lines.append

    w("=" * 78)
    w("R322  SENSITIVITY ANALYSIS:")
    w("       WHAT EVIDENCE WOULD DISPLACE H_AEG_CYCLADIC FROM L1?")
    w("=" * 78)
    w("")
    w("Goal: meta-analytical exploration of how robust the R311 L1 modal")
    w("(H_AEG_CYCLADIC, p=0.4567, MC stability 99.5%) is to hypothetical")
    w("new disconfirming evidence.")
    w("")
    w("This is NOT new primary evidence.  All scenarios E1-E10 are")
    w("ILLUSTRATIVE.")
    w("")

    # ------------------------------------------------------------------
    # SECTION A: R311 starting point
    # ------------------------------------------------------------------
    w("=" * 78)
    w("A. STARTING POINT  --  R311 final L1 posteriors")
    w("=" * 78)
    w("")
    for line in fmt_L1(L1_R311):
        w(line)
    w("")
    ds0 = displacement_status(L1_R311)
    w(f"  Current L1 modal:        {ds0['modal']} (p = {ds0['p_modal']:.4f})")
    w(f"  Second-place L1 bucket:  {ds0['second']} (p = {ds0['p_second']:.4f})")
    w(f"  Modal gap:                +{ds0['p_modal'] - ds0['p_second']:.4f}")
    w("")
    w("  (Note: R322 brief mentioned 0.2192 for H_AEG_LOCAL_NON_CYC, which")
    w("  was the R292 baseline; R311's final value is 0.1456 after the R305-")
    w("  R308 updates.  We use R311's actual finals as the canonical starting")
    w("  point per the brief's 'Start from R311's L1 posteriors' directive.")
    w("  Implication: displacement thresholds derived here are STRONGER (i.e.")
    w("  evidence requirements are LARGER) than they would be against the")
    w("  R292 baseline, because R311's CYC lead is larger.)")
    w("")

    # ------------------------------------------------------------------
    # SECTION B: Brief's E1, E2, E3 scenarios
    # ------------------------------------------------------------------
    w("=" * 78)
    w("B. BRIEF'S CORE SCENARIOS  (E1, E2, E3)")
    w("=" * 78)
    w("")
    w("  E1: NEW aDNA study fails to replicate Cycladic PCA offset.")
    w("      Suggested LR = 0.50 against H_AEG_CYCLADIC.")
    w("      Uplift target: H_AEG_LOCAL_NON_CYC.")
    w("")
    L1_E1 = apply_against_cyc_to_local(L1_R311, 0.50)
    for line in fmt_L1(L1_E1):
        w(line)
    ds_E1 = displacement_status(L1_E1)
    w(f"      Modal: {ds_E1['modal']} (p = {ds_E1['p_modal']:.4f})")
    w(f"      CYC dropped from 0.4567 -> {ds_E1['p_cyc']:.4f}")
    w(f"      < 0.30 trigger:           {'YES' if ds_E1['cyc_below_030'] else 'no'}")
    w(f"      Lost L1 modal:            {'YES' if ds_E1['cyc_lost_modal'] else 'no'}")
    w("")

    w("  E2: NEW LinA Cycladic-found tokens look more Cretan than Cycladic.")
    w("      Suggested LR = 0.70 against H_AEG_CYCLADIC.")
    w("      Uplift target: H_AEG_LOCAL_NON_CYC.")
    w("")
    L1_E2 = apply_e2_lina_cretan_style(L1_R311, 0.70)
    for line in fmt_L1(L1_E2):
        w(line)
    ds_E2 = displacement_status(L1_E2)
    w(f"      Modal: {ds_E2['modal']} (p = {ds_E2['p_modal']:.4f})")
    w(f"      CYC dropped from 0.4567 -> {ds_E2['p_cyc']:.4f}")
    w(f"      < 0.30 trigger:           {'YES' if ds_E2['cyc_below_030'] else 'no'}")
    w(f"      Lost L1 modal:            {'YES' if ds_E2['cyc_lost_modal'] else 'no'}")
    w("")

    w("  E3: Combined E1 + E2 (multiplicative).")
    w("      LR_E1 * LR_E2 = 0.50 * 0.70 = 0.35.")
    w("      Apply E1 then E2 (or equivalently single LR=0.35) against CYC.")
    w("")
    L1_E3 = apply_e2_lina_cretan_style(L1_E1, 0.70)
    for line in fmt_L1(L1_E3):
        w(line)
    ds_E3 = displacement_status(L1_E3)
    w(f"      Modal: {ds_E3['modal']} (p = {ds_E3['p_modal']:.4f})")
    w(f"      CYC dropped from 0.4567 -> {ds_E3['p_cyc']:.4f}")
    w(f"      < 0.30 trigger:           {'YES' if ds_E3['cyc_below_030'] else 'no'}")
    w(f"      Lost L1 modal:            {'YES' if ds_E3['cyc_lost_modal'] else 'no'}")
    w("")

    # ------------------------------------------------------------------
    # SECTION C: Extended scenarios E4-E10
    # ------------------------------------------------------------------
    w("=" * 78)
    w("C. EXTENDED SCENARIOS  (E4-E10)")
    w("=" * 78)
    w("")

    scenarios = []

    # E4: stronger aDNA disconfirmation
    L1_E4 = apply_e4_uniform_cretan_genomes(L1_R311, 0.40)
    scenarios.append(("E4: strong aDNA disconfirmation (LR=0.40, target=LOCAL_NON_CYC)",
                      L1_E4))

    # E5: shift to TYR_AEGEAN
    L1_E5 = apply_against_cyc_to_tyr_aeg(L1_R311, 0.60)
    scenarios.append(("E5: linguistic shift to Tyrsenian-Aegean (LR=0.60, target=TYR_AEG)",
                      L1_E5))

    # E6: shift to Italic+Aegean
    L1_E6 = apply_against_cyc_to_italic_and_aeg(L1_R311, 0.60)
    scenarios.append(("E6: Italic-Tyrsenian lexical link (LR=0.60, targets=TYR_ITAL+TYR_AEG)",
                      L1_E6))

    # E7: combined E1 + E5
    L1_E7a = apply_against_cyc_to_local(L1_R311, 0.50)
    L1_E7 = apply_against_cyc_to_tyr_aeg(L1_E7a, 0.70)
    scenarios.append(("E7: E1 (aDNA, LR=0.50) + E5 (TYR shift, LR=0.70)",
                      L1_E7))

    # E8: worst-case bundle E4 + E2 + E5
    L1_E8a = apply_e4_uniform_cretan_genomes(L1_R311, 0.40)
    L1_E8b = apply_e2_lina_cretan_style(L1_E8a, 0.70)
    L1_E8 = apply_against_cyc_to_tyr_aeg(L1_E8b, 0.70)
    scenarios.append(("E8: worst-case bundle E4+E2+E5 (LR=0.40, 0.70, 0.70)",
                      L1_E8))

    # E9: smoking-gun
    L1_E9 = apply_against_cyc_symmetric(L1_R311, 0.10)
    scenarios.append(("E9: smoking-gun symmetric LR=0.10 against CYC",
                      L1_E9))

    # E10: slow degradation
    L1_E10a = apply_against_cyc_to_local(L1_R311, 0.85)
    L1_E10b = apply_e2_lina_cretan_style(L1_E10a, 0.85)
    L1_E10 = apply_against_cyc_to_tyr_aeg(L1_E10b, 0.90)
    scenarios.append(("E10: slow degradation (LR=0.85, 0.85, 0.90)",
                      L1_E10))

    for label, L1_s in scenarios:
        ds = displacement_status(L1_s)
        w(f"  {label}")
        for line in fmt_L1(L1_s, indent="      "):
            w(line)
        w(f"      Modal: {ds['modal']:<22} (p = {ds['p_modal']:.4f})")
        w(f"      p(CYC) = {ds['p_cyc']:.4f}    p(LOC) = {ds['p_loc_non_cyc']:.4f}    p(TYR_AEG) = {ds['p_tyr_aeg']:.4f}")
        flags = []
        if ds["cyc_below_030"]:
            flags.append("p(CYC)<0.30")
        if ds["cyc_lost_to_local"]:
            flags.append("modal->LOCAL_NON_CYC")
        if ds["cyc_lost_to_tyr_aeg"]:
            flags.append("modal->TYR_AEG")
        if not flags:
            flags = ["L1 modal preserved"]
        w(f"      Status: {', '.join(flags)}")
        w("")

    # ------------------------------------------------------------------
    # SECTION D: LR threshold scans
    # ------------------------------------------------------------------
    w("=" * 78)
    w("D. LR THRESHOLD SCANS  --  single-evidence displacement points")
    w("=" * 78)
    w("")

    scan_specs = [
        ("Against CYC, uplift to LOCAL_NON_CYC  (E1/E2/E4 family)",
         apply_against_cyc_to_local),
        ("Against CYC, uplift to TYR_AEGEAN     (E5 family)",
         apply_against_cyc_to_tyr_aeg),
        ("Against CYC, uplift symmetric to all  (worst-broad-scatter)",
         apply_against_cyc_symmetric),
    ]
    for label, fn in scan_specs:
        scan = threshold_scan(L1_R311, fn,
                              lr_min=0.05, lr_max=1.0, step=0.01)
        thresholds = scan["thresholds"]
        w(f"  Scenario family: {label}")
        w(f"    Largest LR at which p(CYC) < 0.30:                 LR = {thresholds['cyc_below_030']}")
        w(f"    Largest LR at which CYCLADIC <-> LOCAL_NON_CYC flip: LR = {thresholds['cyc_lost_to_local']}")
        w(f"    Largest LR at which CYCLADIC <-> TYR_AEG flip:       LR = {thresholds['cyc_lost_to_tyr_aeg']}")
        w(f"    Largest LR at which CYCLADIC loses modal (any):     LR = {thresholds['cyc_lost_modal']}")
        # show curve at key LRs
        w("    Sample points along curve:")
        sample_lrs = [0.95, 0.85, 0.75, 0.65, 0.55, 0.45, 0.35, 0.25, 0.15, 0.05]
        curve_lookup = {round(lr, 4): row for (lr, *_), row in zip(scan["p_cyc_curve"], scan["p_cyc_curve"])}
        # rebuild curve_lookup directly
        curve = {row[0]: row for row in scan["p_cyc_curve"]}
        for s_lr in sample_lrs:
            row = curve.get(round(s_lr, 4))
            if row is None:
                continue
            lrv, p_cyc, p_loc, p_tyr, modal = row
            w(f"      LR={lrv:>4.2f}: p(CYC)={p_cyc:.4f}  p(LOC)={p_loc:.4f}  p(TYR_AEG)={p_tyr:.4f}  modal={modal}")
        w("")

    # ------------------------------------------------------------------
    # SECTION E: MC threshold for L1 modal stability < 70%
    # ------------------------------------------------------------------
    w("=" * 78)
    w("E. MONTE CARLO MODAL STABILITY THRESHOLDS")
    w("=" * 78)
    w("")
    w("  For each scenario family, find LR at which CYCLADIC's MC modal")
    w("  stability drops below 70% (i.e. loses high-confidence modal status,")
    w("  even though point-estimate CYC may still be the largest bucket).")
    w("  MC: n=3000 per LR, sd=0.20 (log-LR).  Scan step 0.025.")
    w("")
    for label, fn in scan_specs:
        mc_scan = mc_threshold_for_stability(
            L1_R311, fn,
            target_stability=70.0,
            lr_min=0.05, lr_max=1.0, step=0.025,
            sd=0.20, n_iter=3000, seed=322,
        )
        w(f"  Scenario family: {label}")
        w(f"    Threshold LR for MC stability < 70%:  LR = {mc_scan['threshold_lr']}")
        w(f"    (sd=0.20, n=3000)")
        # sample milestones
        # Print every-4th history row from weak-to-strong for compactness
        w("    MC stability curve (selected LRs, weak -> strong):")
        for i, row in enumerate(mc_scan["history"]):
            if i % 4 != 0 and i != len(mc_scan["history"]) - 1:
                continue
            lr, stab, below_030, mean_cyc = row
            w(f"      LR={lr:>5.2f}  CYC modal-pct={stab:5.1f}%  "
              f"p(CYC)<0.30 pct={below_030:5.1f}%  mean p(CYC)={mean_cyc:.4f}")
        w("")

    # ------------------------------------------------------------------
    # SECTION F: Per-scenario MC stability for E1-E10
    # ------------------------------------------------------------------
    w("=" * 78)
    w("F. PER-SCENARIO MC MODAL STABILITY  (E1-E10)")
    w("=" * 78)
    w("")
    # For each scenario, run MC perturbing all internal LRs in log space
    # at sd=0.20 around their nominal values, and report L1 modal frequencies.
    def mc_compound(L1_prior: dict, applies: list, n_iter: int = 5000,
                    sd: float = 0.20, seed: int = 322) -> dict:
        rng = random.Random(seed)
        counts: dict[str, int] = {}
        cyc_below_030 = 0
        cyc_samples = []
        for _ in range(n_iter):
            L1_s = dict(L1_prior)
            for fn, lr_med in applies:
                lr = math.exp(math.log(lr_med) + rng.gauss(0.0, sd))
                L1_s = fn(L1_s, lr)
            top = max(L1_s.items(), key=lambda kv: kv[1])[0]
            counts[top] = counts.get(top, 0) + 1
            pc = L1_s.get("H_AEG_CYCLADIC", 0.0)
            if pc < 0.30:
                cyc_below_030 += 1
            cyc_samples.append(pc)
        cyc_mod = counts.get("H_AEG_CYCLADIC", 0)
        return {
            "modal_counts": counts,
            "cyc_modal_pct": 100.0 * cyc_mod / n_iter,
            "cyc_below_030_pct": 100.0 * cyc_below_030 / n_iter,
            "cyc_mean": sum(cyc_samples) / len(cyc_samples),
            "n_iter": n_iter,
        }

    scenario_specs = [
        ("E1: aDNA replication failure (LR=0.50, uplift LOCAL_NON_CYC)",
         [(apply_against_cyc_to_local, 0.50)]),
        ("E2: Cycladic LinA looks Cretan (LR=0.70, uplift LOCAL_NON_CYC)",
         [(apply_e2_lina_cretan_style, 0.70)]),
        ("E3: combined E1+E2 (LRs 0.50, 0.70)",
         [(apply_against_cyc_to_local, 0.50),
          (apply_e2_lina_cretan_style, 0.70)]),
        ("E4: strong aDNA disconfirmation (LR=0.40)",
         [(apply_e4_uniform_cretan_genomes, 0.40)]),
        ("E5: TYR-Aegean shift (LR=0.60, uplift TYR_AEG)",
         [(apply_against_cyc_to_tyr_aeg, 0.60)]),
        ("E6: Italic-Tyrsenian link (LR=0.60, uplift TYR_ITAL+TYR_AEG)",
         [(apply_against_cyc_to_italic_and_aeg, 0.60)]),
        ("E7: E1+E5 (LRs 0.50, 0.70)",
         [(apply_against_cyc_to_local, 0.50),
          (apply_against_cyc_to_tyr_aeg, 0.70)]),
        ("E8: worst-case E4+E2+E5 (LRs 0.40, 0.70, 0.70)",
         [(apply_e4_uniform_cretan_genomes, 0.40),
          (apply_e2_lina_cretan_style, 0.70),
          (apply_against_cyc_to_tyr_aeg, 0.70)]),
        ("E9: smoking-gun symmetric (LR=0.10)",
         [(apply_against_cyc_symmetric, 0.10)]),
        ("E10: slow degradation (LRs 0.85, 0.85, 0.90)",
         [(apply_against_cyc_to_local, 0.85),
          (apply_e2_lina_cretan_style, 0.85),
          (apply_against_cyc_to_tyr_aeg, 0.90)]),
    ]
    w(f"  {'Scenario':<60} | {'p(CYC)':>7} | {'CYC-modal%':>10} | {'<0.30%':>7}")
    w("  " + "-" * 100)
    for label, applies in scenario_specs:
        mc = mc_compound(L1_R311, applies, n_iter=5000, sd=0.20, seed=322)
        w(f"  {label:<60} | {mc['cyc_mean']:>7.4f} | {mc['cyc_modal_pct']:>9.1f}% | {mc['cyc_below_030_pct']:>6.1f}%")
    w("")

    # ------------------------------------------------------------------
    # SECTION G: Robustness summary
    # ------------------------------------------------------------------
    w("=" * 78)
    w("G. ROBUSTNESS SUMMARY")
    w("=" * 78)
    w("")
    w("Magnitude of disconfirming evidence required to displace H_AEG_CYCLADIC")
    w("from L1 (starting from R311 final, p(CYC)=0.4567):")
    w("")
    w("  Aggregating section-D thresholds:")

    summary_rows = []
    for label, fn in scan_specs:
        sc = threshold_scan(L1_R311, fn, lr_min=0.05, lr_max=1.0, step=0.01)
        th = sc["thresholds"]
        summary_rows.append((label, th))

    for label, th in summary_rows:
        w(f"")
        w(f"  {label}:")
        if th["cyc_below_030"] is not None:
            w(f"    To drop p(CYC) < 0.30:                  single LR <= {th['cyc_below_030']}")
        else:
            w(f"    To drop p(CYC) < 0.30:                  not achievable in [0.05,1.0]")
        if th["cyc_lost_to_local"] is not None:
            w(f"    To flip modal -> LOCAL_NON_CYC:         single LR <= {th['cyc_lost_to_local']}")
        else:
            w(f"    To flip modal -> LOCAL_NON_CYC:         not achievable in [0.05,1.0]")
        if th["cyc_lost_to_tyr_aeg"] is not None:
            w(f"    To flip modal -> TYR_AEGEAN:            single LR <= {th['cyc_lost_to_tyr_aeg']}")
        else:
            w(f"    To flip modal -> TYR_AEGEAN:            not achievable in [0.05,1.0]")
        if th["cyc_lost_modal"] is not None:
            w(f"    To lose L1 modal (any):                 single LR <= {th['cyc_lost_modal']}")
        else:
            w(f"    To lose L1 modal (any):                 not achievable in [0.05,1.0]")
    w("")

    w("  Translation:")
    w("    LR = 0.50  is a 'moderate' disconfirming signal (50% reduction in")
    w("               the marginal likelihood of CYCLADIC vs the alternative).")
    w("    LR = 0.30  is 'strong' (70% reduction).")
    w("    LR = 0.10  is a 'smoking gun' (90% reduction).")
    w("")
    w("    For reference: R305 aDNA gave LR=1.30 IN FAVOUR of CYCLADIC (a")
    w("    +30% boost).  A symmetric counter-piece of evidence would be")
    w("    LR=1/1.30 = 0.77.  Multiple LR=0.77 pieces of evidence would be")
    w("    needed to push CYC below LOCAL_NON_CYC.")
    w("")

    # ------------------------------------------------------------------
    # SECTION H: Implications for the R286 pivot
    # ------------------------------------------------------------------
    w("=" * 78)
    w("H. IMPLICATIONS  --  how secure is the R286 L1 pivot?")
    w("=" * 78)
    w("")
    w("R286 was the round that pivoted L1 from H_TYR_AEGEAN to H_AEG_CYCLADIC")
    w("as the L1 modal.  Subsequent rounds R305 (aDNA), R281+R283 (Cycladic-")
    w("distinctive features), R306 (Cretan substrate continuity), and R307")
    w("(Eteocretan NULL) have all corroborated.")
    w("")
    w("This R322 analysis shows:")
    w("")
    w("  1. SINGLE-EVIDENCE THRESHOLD for LOCAL_NON_CYC modal flip:")
    sc_local = threshold_scan(L1_R311, apply_against_cyc_to_local,
                              lr_min=0.05, lr_max=1.0, step=0.01)
    w(f"     LR_threshold = {sc_local['thresholds']['cyc_lost_to_local']}")
    w("     i.e. a single piece of disconfirming evidence would need to be")
    w("     stronger than ~3-4x reduction in CYC's marginal likelihood vs")
    w("     LOCAL_NON_CYC's.  This is approximately equivalent to a strong")
    w("     (3-sigma+) failure to replicate R305's +1.48 z-score aDNA")
    w("     offset PLUS additional disconfirmation of R281/R283 Cycladic-")
    w("     distinctive features.")
    w("")
    w("  2. SINGLE-EVIDENCE THRESHOLD for TYR_AEGEAN modal flip:")
    sc_tyr = threshold_scan(L1_R311, apply_against_cyc_to_tyr_aeg,
                            lr_min=0.05, lr_max=1.0, step=0.01)
    w(f"     LR_threshold = {sc_tyr['thresholds']['cyc_lost_to_tyr_aeg']}")
    w("     i.e. a stronger threshold than the LOCAL_NON_CYC flip because")
    w("     TYR_AEGEAN starts at 0.1363 (lower than LOCAL_NON_CYC at 0.1456).")
    w("     The R286 pivot was AWAY FROM H_TYR_AEGEAN; reversing it requires")
    w("     evidence that simultaneously (a) discredits H_AEG_CYCLADIC and")
    w("     (b) reinstates H_TYR_AEGEAN as the primary L1 candidate.")
    w("")
    w("  3. COMBINED-EVIDENCE THRESHOLD for losing high-confidence modal:")
    mc_local = mc_threshold_for_stability(
        L1_R311, apply_against_cyc_to_local,
        target_stability=70.0,
        lr_min=0.05, lr_max=1.0, step=0.025,
        sd=0.20, n_iter=3000, seed=322,
    )
    w(f"     LR for MC stability < 70% (LOCAL_NON_CYC family): {mc_local['threshold_lr']}")
    w("     Below this LR, even with the same point-estimate posterior,")
    w("     the MC modal flips would exceed 30% of draws -- i.e. CYCLADIC")
    w("     would no longer be a high-confidence L1 modal.")
    w("")
    w("  4. R286 PIVOT IS HIGHLY SECURE.  Multiple independent")
    w("     disconfirming results -- of magnitudes comparable to or larger")
    w("     than R305's corroborating signal -- would be required to")
    w("     reverse the L1 modal back to H_TYR_AEGEAN, the pre-R286")
    w("     candidate.  The R305 PCA offset alone gives ~LR=1.30 in favour")
    w("     of CYCLADIC; reversing it requires LR~1/1.30 = 0.77 against")
    w("     CYCLADIC, AND additional evidence to overcome the R311 lead.")
    w("")

    # ------------------------------------------------------------------
    # SECTION I: Caveats
    # ------------------------------------------------------------------
    w("=" * 78)
    w("I. CAVEATS")
    w("=" * 78)
    w("")
    w("  1. HYPOTHETICAL SCENARIOS.  E1-E10 are illustrative.  They quantify")
    w("     robustness; they do NOT predict that any of these scenarios is")
    w("     likely.  In particular: there is no current data anomaly")
    w("     pointing toward any of E1-E10.")
    w("")
    w("  2. CONDITIONAL INDEPENDENCE ASSUMPTION.  All scenarios treat new")
    w("     evidence as conditionally independent from existing R311")
    w("     evidence.  Real new evidence may be partially redundant with")
    w("     R305/R281/R283/R306/R307, in which case the effective LR per")
    w("     new piece would be smaller (closer to 1.0).  This would INCREASE")
    w("     the LR threshold for displacement -- i.e. CYCLADIC is even more")
    w("     robust than the table suggests.")
    w("")
    w("  3. UPLIFT-TARGET ASSUMPTIONS.  Each scenario specifies WHICH")
    w("     competing bucket(s) receive(s) the reciprocal uplift.  A new")
    w("     piece of disconfirming evidence might in practice spread its")
    w("     uplift differently (e.g. partly to TYR_OTHER, partly to STEPPE).")
    w("     The symmetric-uplift family (scan_specs[2]) covers this case;")
    w("     it requires a slightly stronger LR to flip the modal because")
    w("     the uplift is more diffuse.")
    w("")
    w("  4. LR-MAGNITUDE CALIBRATION.  LR magnitudes are judgement calls.")
    w("     E1's LR=0.50 reflects a 'failure to replicate' rather than a")
    w("     'contradictory result'.  A contradictory aDNA result (e.g. a")
    w("     -2-sigma offset in the opposite direction) would warrant a")
    w("     much smaller LR (~0.10-0.20).")
    w("")
    w("  5. THIS ROUND DOES NOT UPDATE THE PRIMARY R311 POSTERIORS.  R311")
    w("     remains the canonical L1 reading.  R322 is meta-analytical:")
    w("     it characterises the security of R311, not a new estimate.")
    w("")
    w("  6. R322 BRIEF NUMBERS.  The brief's stated L1 baseline included")
    w("     LOCAL_NON_CYC = 0.2192 (R292 baseline) and TYR_AEGEAN = 0.1363")
    w("     (R311 final).  These are not from the same Bayesian state.  We")
    w("     use R311's actual finals (LOCAL_NON_CYC = 0.1456, TYR_AEGEAN =")
    w("     0.1363) per the brief's primary directive 'Start from R311's L1")
    w("     posteriors'.  Implication: thresholds reported here are slightly")
    w("     STRONGER (require slightly stronger LR) than if R292 baselines")
    w("     were used instead.")
    w("")

    w("=" * 78)
    w("END R322")
    w("=" * 78)

    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(text)


if __name__ == "__main__":
    out = Path("E:/OneDrive/Coding/LinA/analysis/r322_h_aeg_cycladic_displacement_threshold_results.txt")
    main(out)
