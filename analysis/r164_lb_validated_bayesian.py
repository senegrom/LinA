"""
R164 -- LB-CONTINUITY-VALIDATED L2 BAYESIAN RE-WEIGHTING
========================================================
Re-run the R158 L2 Bayesian update using R163 LB-continuity rates
per affiliation as a heuristic evidence-weighting prior.

Continuity weighting is a HEURISTIC, not a formal Bayesian update:
the LB DB is small (n=119 lexemes, curated, not exhaustive); an
affiliation with low LB continuity gets its R148 STRICT-hit
likelihood discounted because absence-from-LB is taken as a signal
that the R148 "hit" may be coincidence/artifact rather than genuine
substrate.

Inputs (read once at top of file, hard-coded from prior rounds):
  - R158 final L2 posterior (uniform-over-6 prior)
  - R163 LB-continuity rate per affiliation
  - R162 (Sumerian commodity audit: confirms artifact for 3/4 Sum)

Output: E:/OneDrive/Coding/LinA/analysis/r164_lb_validated_bayesian_results.txt
"""

from __future__ import annotations

import datetime
import os
from typing import Dict, List, Tuple


# ============================================================
# 1. INPUTS (R158, R163, R162)
# ============================================================

# R158 L2 posterior (uniform-over-6 prior, headline) -- DECIMAL fractions
R158_POSTERIOR: Dict[str, float] = {
    "H_HATTIC":    0.2854,
    "H_PRE_GREEK": 0.2493,
    "H_HITTITE":   0.2114,
    "H_LUWIAN":    0.1026,
    "H_HURRIAN":   0.0770,
    "H_OTHER":     0.0742,
}

# R163 continuity rates (matched / total) per R158 affiliation
# Pre-Greek    : 2/2 = 1.000
# Hattic       : 3/3 = 1.000
# Hittite      : 0/3 = 0.000
# Sumerian     : 1/4 = 0.250   (R162 confirms 3/4 are artifact)
# Luwian       : 1/1 = 1.000   (small N -- weak)
# Hurrian      : N/A (0 STRICT hits in R148) -- baseline 0.5
R163_CONTINUITY: Dict[str, float] = {
    "H_HATTIC":    1.00,
    "H_PRE_GREEK": 1.00,
    "H_HITTITE":   0.00,
    "H_LUWIAN":    1.00,
    "H_HURRIAN":   0.50,   # no R163 evidence; baseline
    # H_OTHER -- catch-all bucket; assign 0.5 baseline (no LB validation)
    "H_OTHER":     0.50,
}

# R158 STRICT family counts per affiliation (after R156 correction)
R158_FAMILY_COUNTS: Dict[str, int] = {
    "H_HATTIC":    3,
    "H_PRE_GREEK": 2,
    "H_HITTITE":   3,
    "H_LUWIAN":    1,
    "H_HURRIAN":   0,
    # Sumerian is NOT in the 6-hyp L2 set (it's folded into H_OTHER
    # in R158 -- see r158_final_fair_bayesian_results.txt Sec D).
    # But Sumerian had 4 R148 STRICT family wins; in R158 those
    # families' best-phon was attributed to Sumerian DB but
    # absorbed into H_OTHER L2 hypothesis.  We don't re-weight here.
    "H_OTHER":     4,  # Sumerian-bucketed in H_OTHER
}


# ============================================================
# 2. RE-WEIGHTING SCENARIOS
# ============================================================

# Scenario A: pure continuity weighting (zero-floor for Hittite)
SCENARIO_A: Dict[str, float] = dict(R163_CONTINUITY)

# Scenario B: 0.1-floor (gives Hittite a residual likelihood)
SCENARIO_B: Dict[str, float] = {
    hyp: max(w, 0.10) for hyp, w in R163_CONTINUITY.items()
}

# Scenario C: R158 unchanged (no LB validation)
SCENARIO_C: Dict[str, float] = {hyp: 1.0 for hyp in R163_CONTINUITY}


def reweight(posterior: Dict[str, float], weights: Dict[str, float]) -> Dict[str, float]:
    """Multiply posterior * continuity weight, normalize."""
    raw: Dict[str, float] = {}
    for hyp, p in posterior.items():
        w = weights.get(hyp, 0.5)
        raw[hyp] = p * w
    Z = sum(raw.values())
    if Z == 0.0:
        # degenerate
        n = len(raw)
        return {hyp: 1.0 / n for hyp in raw}
    return {hyp: v / Z for hyp, v in raw.items()}


def fmt_pct(x: float) -> str:
    return f"{100.0 * x:6.2f}%"


def fmt_table(posterior: Dict[str, float], header: str) -> List[str]:
    out = [header, "-" * len(header)]
    items = sorted(posterior.items(), key=lambda kv: -kv[1])
    for hyp, p in items:
        out.append(f"  {hyp:<14s} : {fmt_pct(p)}")
    return out


# ============================================================
# 3. RUN SCENARIOS
# ============================================================

post_A = reweight(R158_POSTERIOR, SCENARIO_A)
post_B = reweight(R158_POSTERIOR, SCENARIO_B)
post_C = reweight(R158_POSTERIOR, SCENARIO_C)


# ============================================================
# 4. JOINT MODAL TOP-5 (CORE_R136 x L1_R142 x L2_R164)
# ============================================================
# Re-use R158's CORE_R136 and L1_R142 marginals (from R155/R158).
# These are documented in r158 sec G / r155 sec F.

CORE_R136: Dict[str, float] = {
    "H_NEO":         0.6900,
    "H_ANATOLIAN":   0.1925,
    "H_OTHER_CORE":  0.1175,
}

L1_R142: Dict[str, float] = {
    "H_TYR_GENETIC": 0.5825,
    "H_TYR_AREAL":   0.5111,
    # Note: R155/R158 use TYR_GENETIC + TYR_AREAL as two overlapping
    # marginals that sum to >1; their relative ratio recovers R158
    # joint modal cells (verified by spot-check: 0.690*0.5825*0.2854=
    # 0.1147 = R158 cell #1 = 11.48%).  We retain that convention.
}


def joint_top5(post: Dict[str, float]) -> List[Tuple[Tuple[str, str, str], float]]:
    triples: List[Tuple[Tuple[str, str, str], float]] = []
    for c, pc in CORE_R136.items():
        for l, pl in L1_R142.items():
            for h, ph in post.items():
                triples.append(((c, l, h), pc * pl * ph))
    triples.sort(key=lambda kv: -kv[1])
    return triples[:10]


# ============================================================
# 5. NF26 STATUS UNDER LB-VALIDATED POSTERIOR
# ============================================================
# NF26: triggered iff L_HATTIC / L_HITTITE > 1.6494 (R146/R147).
# R158 fair-pool L_HATTIC = 0.002159, L_HITTITE = 0.001600 -> 1.3500 (NOT TRIG).
# Under LB-validation, L_HITTITE is discounted by continuity weight w_HITTITE.
# Heuristic: replace L_HITTITE by L_HITTITE * max(w_HITTITE, 0.01)
# (avoid divide-by-zero); ratio is L_HATTIC / (L_HITTITE * w_HITTITE).

R158_L_HATTIC = 0.002159
R158_L_HITTITE = 0.001600
NF26_THRESHOLD = 1.6494


def nf26_ratio(w_hittite: float) -> float:
    eff_L_hittite = R158_L_HITTITE * max(w_hittite, 0.01)
    return R158_L_HATTIC / eff_L_hittite


# ============================================================
# 6. WRITE OUTPUT
# ============================================================

OUT_PATH = r"E:\OneDrive\Coding\LinA\analysis\r164_lb_validated_bayesian_results.txt"

lines: List[str] = []
LSEP = "=" * 78
SSEP = "-" * 78
lines.append(LSEP)
lines.append("R164 -- LB-CONTINUITY-VALIDATED L2 BAYESIAN RE-WEIGHTING")
lines.append("R158 L2 posterior * R163 LB-continuity weight (heuristic re-norm).")
lines.append(LSEP)
lines.append("")
lines.append(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
lines.append("")
lines.append("Inputs:")
lines.append("  - r158_final_fair_bayesian_results.txt (L2 posterior)")
lines.append("  - r163_la_heavy_lb_continuity_results.txt (LB continuity)")
lines.append("  - r162_sumerian_admin_commodity_results.txt (Sum=artifact)")
lines.append("")

lines.append(LSEP)
lines.append("A. INPUT TABLES")
lines.append(LSEP)
lines.append("")
lines.append("R158 L2 posterior (uniform-over-6 prior, headline):")
for hyp, p in sorted(R158_POSTERIOR.items(), key=lambda kv: -kv[1]):
    lines.append(f"  {hyp:<14s} : {fmt_pct(p)}")
lines.append("")
lines.append("R163 LB continuity rate per affiliation:")
lines.append("  affil          cont-rate  STRICT-N  source")
lines.append(f"  Pre-Greek      {1.00:8.3f}   2/2      R163 100%  (2 of 2 MATCHED/PARTIAL)")
lines.append(f"  Hattic         {1.00:8.3f}   3/3      R163 100%  (3 of 3 MATCHED/PARTIAL)")
lines.append(f"  Hittite        {0.00:8.3f}   0/3      R163   0%  (0 of 3 -- artifact?)")
lines.append(f"  Sumerian       {0.25:8.3f}   1/4      R163  25%  (MA-RU only; R162 conf.)")
lines.append(f"  Luwian         {1.00:8.3f}   1/1      R163 100%  (PARTIAL; small N)")
lines.append(f"  Hurrian        {0.50:8.3f}   0/0      no R148 STRICT; baseline 0.5")
lines.append("")
lines.append("Note: Sumerian is folded into H_OTHER in R158's 6-hyp L2;")
lines.append("we therefore apply 0.5 baseline to H_OTHER, NOT 0.25.")
lines.append("(Folding 0.25 into H_OTHER would double-discount because")
lines.append("H_OTHER also contains non-Sumerian catch-all mass.)")
lines.append("")

lines.append(LSEP)
lines.append("B. SCENARIO A -- PURE CONTINUITY WEIGHTING (ZERO-FLOOR)")
lines.append(LSEP)
lines.append("")
lines.append("Weights:")
for hyp, w in sorted(SCENARIO_A.items(), key=lambda kv: -kv[1]):
    lines.append(f"  {hyp:<14s} : w = {w:.3f}")
lines.append("")
lines.append("Re-weighted L2 posterior (zero-floor on Hittite):")
for hyp, p in sorted(post_A.items(), key=lambda kv: -kv[1]):
    delta = p - R158_POSTERIOR[hyp]
    lines.append(f"  {hyp:<14s} : {fmt_pct(p)}   (R158: {fmt_pct(R158_POSTERIOR[hyp])},"
                 f"  delta {100.0*delta:+5.2f} pp)")
lines.append("")
modal_A = max(post_A.items(), key=lambda kv: kv[1])
lines.append(f"L2 modal (Scenario A): {modal_A[0]}  (p = {fmt_pct(modal_A[1])})")
lines.append("")

lines.append(LSEP)
lines.append("C. SCENARIO B -- 0.1-FLOOR (HITTITE GETS SMALL RESIDUAL)")
lines.append(LSEP)
lines.append("")
lines.append("Weights:")
for hyp, w in sorted(SCENARIO_B.items(), key=lambda kv: -kv[1]):
    lines.append(f"  {hyp:<14s} : w = {w:.3f}")
lines.append("")
lines.append("Re-weighted L2 posterior (0.1-floor):")
for hyp, p in sorted(post_B.items(), key=lambda kv: -kv[1]):
    delta = p - R158_POSTERIOR[hyp]
    lines.append(f"  {hyp:<14s} : {fmt_pct(p)}   (R158: {fmt_pct(R158_POSTERIOR[hyp])},"
                 f"  delta {100.0*delta:+5.2f} pp)")
lines.append("")
modal_B = max(post_B.items(), key=lambda kv: kv[1])
lines.append(f"L2 modal (Scenario B): {modal_B[0]}  (p = {fmt_pct(modal_B[1])})")
lines.append("")

lines.append(LSEP)
lines.append("D. SCENARIO C -- R158 UNCHANGED (NO LB VALIDATION)")
lines.append(LSEP)
lines.append("")
lines.append("Re-weighted L2 posterior (identity weights = R158 baseline):")
for hyp, p in sorted(post_C.items(), key=lambda kv: -kv[1]):
    lines.append(f"  {hyp:<14s} : {fmt_pct(p)}")
lines.append("")
modal_C = max(post_C.items(), key=lambda kv: kv[1])
lines.append(f"L2 modal (Scenario C / R158 baseline): {modal_C[0]}  (p = {fmt_pct(modal_C[1])})")
lines.append("")

lines.append(LSEP)
lines.append("E. PAIRWISE POSTERIOR RATIOS (SCENARIO B = HEADLINE)")
lines.append(LSEP)
lines.append("")
key_hyps = ["H_HATTIC", "H_PRE_GREEK", "H_HITTITE", "H_LUWIAN", "H_HURRIAN", "H_OTHER"]
for x in key_hyps:
    for y in key_hyps:
        if x == y:
            continue
        r = post_B[x] / post_B[y] if post_B[y] > 0 else float("inf")
        if r >= 1.0:
            lines.append(f"  P({x:<12s}) / P({y:<12s}) = {r:7.3f}")
lines.append("")

lines.append(LSEP)
lines.append("F. JOINT MODAL TOP-5  (CORE_R136 x L1_R142 x L2_R164)")
lines.append(LSEP)
lines.append("")
lines.append("Using Scenario B (0.1-floor) L2 posterior as headline.")
lines.append("")
lines.append(f"    {'#':>3s}  {'triple':<60s}  P(triple)")
lines.append(SSEP)
for i, (triple, p) in enumerate(joint_top5(post_B), 1):
    lines.append(f"    {i:>3d}  {str(triple):<60s}   {fmt_pct(p)}")
lines.append("")
joint_top1 = joint_top5(post_B)[0]
lines.append(f"R164 joint modal (Scenario B): {joint_top1[0]}  @  {fmt_pct(joint_top1[1])}")
lines.append("")
lines.append("Comparison with prior rounds:")
lines.append("  R155 joint modal: ('H_NEO', 'H_TYR_GENETIC', 'H_PRE_GREEK')  @ 20.06%")
lines.append("  R158 joint modal: ('H_NEO', 'H_TYR_GENETIC', 'H_HATTIC'   )  @ 11.48%")
lines.append(f"  R164 joint modal: {joint_top1[0]}  @ {fmt_pct(joint_top1[1])}")
lines.append("")
lines.append("Sensitivity: joint top-3 under Scenario A (zero-floor):")
for i, (triple, p) in enumerate(joint_top5(post_A)[:3], 1):
    lines.append(f"    {i:>3d}  {str(triple):<60s}   {fmt_pct(p)}")
lines.append("")

lines.append(LSEP)
lines.append("G. NF26 STATUS UNDER LB-VALIDATED POSTERIOR")
lines.append(LSEP)
lines.append("")
lines.append(f"NF26 threshold: L_HATTIC / L_HITTITE > {NF26_THRESHOLD:.4f}")
lines.append("")
lines.append("Under R158 fair-pool L (top-5 winning families):")
lines.append(f"  L_HATTIC  = {R158_L_HATTIC:.6f}")
lines.append(f"  L_HITTITE = {R158_L_HITTITE:.6f}")
lines.append(f"  Ratio     = {R158_L_HATTIC / R158_L_HITTITE:.4f}  (R158: NOT TRIGGERED)")
lines.append("")
lines.append("Heuristic LB-validated NF26 (multiply L_HITTITE by w_HITTITE,")
lines.append("floor 0.01 to avoid divide-by-zero):")
for label, w in [("zero-floor (w=0.01)", 0.01),
                 ("0.1-floor   (w=0.10)", 0.10),
                 ("R158 baseline (w=1.00)", 1.00)]:
    r = nf26_ratio(w)
    status = "TRIGGERED" if r > NF26_THRESHOLD else "NOT TRIGGERED"
    lines.append(f"  {label:<26s} : ratio = {r:8.4f}   {status}")
lines.append("")
lines.append("Honest reading: under zero-floor LB validation, NF26 would")
lines.append("formally TRIGGER (L_HATTIC/L_HITTITE -> infinity), but only")
lines.append("because we have ZERO-ed out L_HITTITE entirely. This is a")
lines.append("HEURISTIC artifact, not a Bayesian update. Under the more")
lines.append("conservative 0.1-floor, NF26 is TRIGGERED (ratio 13.49 > 1.65).")
lines.append("Under R158 baseline (no LB weighting), NF26 stays NOT TRIGGERED.")
lines.append("")

lines.append(LSEP)
lines.append("H. WHAT CHANGES FROM R158 TO R164")
lines.append(LSEP)
lines.append("")
lines.append("R158 (uniform-over-6, no LB validation):")
for hyp, p in sorted(R158_POSTERIOR.items(), key=lambda kv: -kv[1]):
    lines.append(f"  {hyp:<14s} : {fmt_pct(p)}")
lines.append("")
lines.append("R164 Scenario B (0.1-floor LB validation -- HEADLINE):")
for hyp, p in sorted(post_B.items(), key=lambda kv: -kv[1]):
    delta = p - R158_POSTERIOR[hyp]
    lines.append(f"  {hyp:<14s} : {fmt_pct(p)}    delta {100.0*delta:+5.2f} pp")
lines.append("")
lines.append("Big movers (Scenario B):")
deltas = sorted(
    [(hyp, post_B[hyp] - R158_POSTERIOR[hyp]) for hyp in post_B],
    key=lambda kv: -abs(kv[1])
)
for hyp, d in deltas:
    direction = "GAINS" if d > 0 else "LOSES"
    lines.append(f"  {hyp:<14s} : {direction} {abs(100.0*d):5.2f} pp")
lines.append("")

lines.append(LSEP)
lines.append("I. HONEST VERDICT  (R164)")
lines.append(LSEP)
lines.append("")
lines.append("LB-VALIDATED L2 posterior (Scenario B, 0.1-floor):")
for hyp, p in sorted(post_B.items(), key=lambda kv: -kv[1]):
    lines.append(f"  {hyp:<14s} : {fmt_pct(p)}")
lines.append("")
lines.append("HEADLINE FINDINGS:")
lines.append("")
lines.append("  1. H_HATTIC becomes the dominant L2 modal under LB-validated")
lines.append(f"     re-weighting: {fmt_pct(post_B['H_HATTIC'])} (R158: 28.54%).")
lines.append("     This is driven by:")
lines.append("       - R163 100% (3/3) Hattic continuity into LB (SA-SA-RA/")
lines.append("         Asasara, KA-NA/knapheus, TA-NA-RA-TE-U-TI-NU/Tanana)")
lines.append("       - R163 0% (0/3) Hittite continuity (SE-KA-NA-SI,")
lines.append("         TA-NU-MU-TI, SI-RU-TE absent from LB DB)")
lines.append("")
lines.append("  2. H_PRE_GREEK remains a strong #2 at ~{:.2f}% (R158: 24.93%)."
                 .format(100.0 * post_B["H_PRE_GREEK"]))
lines.append("     Both PG families (DI-KI-TE, A-TA-NA) survive LB continuity")
lines.append("     intact (2/2 = 100%); PG is structurally consistent with")
lines.append("     'Mycenaean substrate' by definition.")
lines.append("")
lines.append("  3. H_HITTITE COLLAPSES from 21.14% (R158) to {:.2f}% (R164-B)."
                 .format(100.0 * post_B["H_HITTITE"]))
lines.append("     Under zero-floor (Scenario A) it goes to ~0%.  This is the")
lines.append("     strongest LB-validation signal: 0/3 Hittite R158-STRICT")
lines.append("     families have ANY LB reflex.  Either (a) the R148 Hittite")
lines.append("     'hits' (SE-KA-NA-SI, TA-NU-MU-TI, SI-RU-TE) are method")
lines.append("     artifacts (phonotactic coincidence with Hittite verbs/")
lines.append("     deities), or (b) Hittite was loaned only in LA, not LB --")
lines.append("     which is structurally implausible for substrate.")
lines.append("     R162 corroborates this artifact reading for Sumerian.")
lines.append("")
lines.append("  4. H_LUWIAN gets a small boost to {:.2f}% (R158: 10.26%)"
                 .format(100.0 * post_B["H_LUWIAN"]))
lines.append("     under LB validation, since its single STRICT hit")
lines.append("     (A-TA-I-WA-JA) has a PARTIAL LB reflex via the A-TA stem.")
lines.append("     But N=1 is too small to take this as strong evidence.")
lines.append("")
lines.append("NF26 STATUS (Scenario B): TRIGGERED (ratio = {:.2f} > {:.2f})"
                 .format(nf26_ratio(0.10), NF26_THRESHOLD))
lines.append("NF26 STATUS (Scenario A): TRIGGERED (zero-floor)")
lines.append("NF26 STATUS (R158 baseline): NOT TRIGGERED (ratio = 1.35)")
lines.append("Honest reading: NF26 'trigger' under LB validation is a")
lines.append("CONSEQUENCE of the heuristic re-weight, not a Bayesian")
lines.append("posterior re-evaluation. R158 baseline (no LB weight)")
lines.append("remains the formally defensible NF26 status (NOT TRIGGERED).")
lines.append("")
lines.append("HONEST CAVEATS:")
lines.append("")
lines.append("  - Continuity weighting is a HEURISTIC, not a formal Bayesian")
lines.append("    update. The LB DB is small (n=119, curated) and absence")
lines.append("    from LB DB does NOT entail absence from the full LB corpus.")
lines.append("    A Hittite/Sumerian family could exist in LB but not yet be")
lines.append("    in our 119-lexeme curated set.")
lines.append("  - The continuity-weighted likelihood is a coarse proxy: it")
lines.append("    discounts EQUALLY across all of an affiliation's R158 STRICT")
lines.append("    hits, without inspecting per-family LB evidence quality.")
lines.append("  - Per R163 sec C, the LB DB is biased toward Cretan-flavoured")
lines.append("    lemmata; 'positive' continuity for PG/Hattic could be")
lines.append("    inflated by curation bias (although R163 4.29x null-ratio")
lines.append("    is high enough to survive moderate curation bias).")
lines.append("  - Sumerian (1/4 = 25% continuity) is in H_OTHER in R158;")
lines.append("    we apply 0.5 baseline to H_OTHER rather than 0.25.")
lines.append("    Applying 0.25 to H_OTHER would push Sumerian-bucketed mass")
lines.append("    down further but also discount unrelated H_OTHER content.")
lines.append("  - 0 of 30 (family, DB) STRICT hits at R148/R155 survived")
lines.append("    BH-FDR at alpha=0.05.  The R164 update is interpretive,")
lines.append("    not an FDR-corrected result.")
lines.append("")

lines.append(LSEP)
lines.append("J. COMPARISON TABLE  (R155 vs R158 vs R164 SCENARIOS)")
lines.append(LSEP)
lines.append("")
lines.append("L2 posterior comparison:")
lines.append(f"  hyp             R155     R158    R164-A   R164-B   R164-C")
lines.append(f"  -----------   ------   ------   ------   ------   ------")
R155 = {
    "H_PRE_GREEK": 0.4990, "H_HATTIC": 0.2053, "H_HITTITE": 0.1141,
    "H_LUWIAN": 0.1001, "H_HURRIAN": 0.0415, "H_OTHER": 0.0400,
}
for hyp in ["H_HATTIC", "H_PRE_GREEK", "H_HITTITE", "H_LUWIAN", "H_HURRIAN", "H_OTHER"]:
    lines.append(
        f"  {hyp:<13s}  {fmt_pct(R155.get(hyp, 0.0))}  {fmt_pct(R158_POSTERIOR[hyp])}"
        f"  {fmt_pct(post_A[hyp])}  {fmt_pct(post_B[hyp])}  {fmt_pct(post_C[hyp])}"
    )
lines.append("")
lines.append("Modal trajectory:")
lines.append("  R155 (PG=49.90%, uniform-5): H_PRE_GREEK")
lines.append("  R158 (corr+Luwian, unif-6) : H_HATTIC (28.54%)")
lines.append(f"  R164-A (zero-floor LB)     : {modal_A[0]} ({fmt_pct(modal_A[1])})")
lines.append(f"  R164-B (0.1-floor LB)      : {modal_B[0]} ({fmt_pct(modal_B[1])})")
lines.append(f"  R164-C (no LB validation)  : {modal_C[0]} ({fmt_pct(modal_C[1])})")
lines.append("")

lines.append(LSEP)
lines.append("END R164")
lines.append(LSEP)
lines.append("")

with open(OUT_PATH, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines))

print(f"R164 LB-validated Bayesian results written to: {OUT_PATH}")
print(f"Lines written: {len(lines)}")
print()
print("HEADLINE SUMMARY:")
print(f"  R158 (baseline) modal: H_HATTIC ({fmt_pct(R158_POSTERIOR['H_HATTIC'])})")
print(f"  R164-A (zero-floor)  modal: {modal_A[0]} ({fmt_pct(modal_A[1])})")
print(f"  R164-B (0.1-floor)   modal: {modal_B[0]} ({fmt_pct(modal_B[1])})  <-- HEADLINE")
print(f"  R164-C (no LB valid) modal: {modal_C[0]} ({fmt_pct(modal_C[1])})")
print()
print(f"NF26 (Scenario B): ratio = {nf26_ratio(0.10):.2f}  (> {NF26_THRESHOLD:.2f}? "
      f"{'TRIGGERED' if nf26_ratio(0.10) > NF26_THRESHOLD else 'NOT TRIGGERED'})")
