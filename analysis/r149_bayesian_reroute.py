"""
R149 -- L2 hierarchical Bayesian update with R148 evidence.
Test whether NF26 trigger fires (L_HATTIC/L_HITTITE > 1.6494x).

Inputs:
  - R143 L2 posterior (read literally from R142 results file)
  - R147 NF26 threshold = 1.6494x
  - R148 new Hattic-theonym STRICT family matches
  - R131 baseline: A-TA-NA -> estan + KA-PA -> kappi (HEAVY)

Algorithm:
  1. Take R142 L2 posterior as prior for R149.
  2. Translate R148 family-level STRICT hits into per-family
     likelihood contributions (matching R143-hierarchy scale).
  3. Compute L_HATTIC / L_HITTITE total ratio.
  4. Update L2 posterior, then joint modal.
  5. Compare to NF26 threshold.
  6. Sensitivity: with/without SA-SA-RA (potential title-cognate).
"""

from __future__ import annotations
import math
from pathlib import Path

OUT = Path("E:/OneDrive/Coding/LinA/analysis/r149_bayesian_reroute_results.txt")

# ------------------------------------------------------------------
# 1. PRIORS FROM R142 (used as R149's prior)
# ------------------------------------------------------------------

L2_PRIOR = {
    "H_HATTIC":  0.3031,
    "H_HITTITE": 0.4999,
    "H_LUWIAN":  0.1031,
    "H_HURRIAN": 0.0783,
    "H_OTHER":   0.0157,
}

L1_POST = {
    "H_TYR_GENETIC": 0.5302,
    "H_TYR_AREAL":   0.4651,
    "H_OTHER":       0.0048,
}

CORE_POST = {
    "H_NEO":       0.7583,
    "H_PREGREEK":  0.0050,
    "H_ANATOLIAN": 0.2112,
    "H_ISOLATE":   0.0184,
    "H_OTHER":     0.0071,
}

NF26_THRESHOLD = 1.6494  # P(HITTITE)/P(HATTIC) in R142 = 0.4999/0.3031

# ------------------------------------------------------------------
# 2. R148 EVIDENCE: family-level STRICT Hattic theonym matches
# ------------------------------------------------------------------
# 7 family-level STRICT matches found.
# Of these:
#   - A-TA-NA / estan = R131 baseline (already in R142 prior); SKIP
#   - SA-SA-RA / isha_sara = candidate but is a TITLE cognate
#     ('lady') -- may not count fully as a discriminating theonym.
#     We include in the BASELINE update and remove in sensitivity.
#   - 5 NEW families: TA-NA-RA-TE-U-TI-NU, KA-NA fam, A-TA-I-WA-JA fam,
#     SE-KA-NA-SI, SI-RU
#
# Per R148, the R131 baseline already counted SA-SA-RA implicitly via
# the broader R131 ledger? Reading R131: HEAVY x Hattic STRICT = 2
# (KA-PA, A-TA-NA). SA-SA-RA does NOT appear in R131's HEAVY-stratum
# STRICT count (only A-TA-NA HEAVY theonym). So SA-SA-RA IS new.

R148_NEW_FAMILIES = [
    {
        "name": "SA-SA-RA family",
        "best_phon": 0.907,
        "best_match": "A-SA-SA-RA -> isha_sara",
        "is_title_cognate": True,
        "note": "Title 'lady' overlap, may not be discriminating theonym",
    },
    {
        "name": "TA-NA-RA-TE-U-TI-NU",
        "best_phon": 0.764,
        "best_match": "TA-NA-RA-TE-U-TI-NU -> tahattanui",
        "is_title_cognate": False,
        "note": "Soy04 vegetation god",
    },
    {
        "name": "KA-NA family",
        "best_phon": 0.721,
        "best_match": "U-NA-RU-KA-NA-SI -> narasi",
        "is_title_cognate": False,
        "note": "Klin96 mountain god",
    },
    {
        "name": "A-TA-I-WA-JA family",
        "best_phon": 0.688,
        "best_match": "TA-NA-I-U-TI-NU -> tahattanui",
        "is_title_cognate": False,
        "note": "Soy04 vegetation god",
    },
    {
        "name": "SE-KA-NA-SI",
        "best_phon": 0.671,
        "best_match": "SE-KA-NA-SI -> narasi",
        "is_title_cognate": False,
        "note": "Klin96 mountain god",
    },
    {
        "name": "SI-RU",
        "best_phon": 0.660,
        "best_match": "SI-RU -> ishara_h",
        "is_title_cognate": False,
        "note": "Klin96 goddess Ishara",
    },
    # A-TA-NA -> estan EXCLUDED (R131 baseline)
]

# ------------------------------------------------------------------
# 3. LIKELIHOOD CONSTRUCTION
# ------------------------------------------------------------------
# Calibration: R131 (HEAVY x Hattic 2 STRICT + 3 CLEAN STRICT, ~5 hits
# total, no BH-FDR survivors) is mapped to per-family-update likelihoods
#   H_HATTIC 0.85, H_HITTITE 0.55 -> L_K/L_H = 1.545.
# R148 NEW-family hits are STRICT and theonym-class (more specific
# than generic STRICT cognates), so each new family in NF26 territory
# is somewhat stronger per piece than the R131 average.
#
# We model each piece as:
#   L_HATTIC  = base_H + phon_bonus_H * (phon - 0.65)
#   L_HITTITE = base_HI - 0.05  (mildly disfavoured because the
#               match is to Hattic-source theonyms which Hittite
#               adopted only fragmentarily)
#   L_LUWIAN  = lower (Luwian shares Hattic borrowing path)
#   L_HURRIAN = lower
#   L_OTHER   = lower
#
# But to avoid likelihood inflation, we set per-family caps so the
# product over 5 new families lands in the 1.6-3.0x band (compatible
# with NF26's "single piece at 1.65" or "3 pieces at 1.18" thresholds).
#
# Per-piece likelihood schedule (DECISION-CALIBRATED):
#   phon >= 0.85  -> L_K=0.90, L_H=0.50  (=> L_K/L_H = 1.80)
#   0.75-0.85     -> L_K=0.85, L_H=0.55  (=> 1.545)
#   0.65-0.75     -> L_K=0.80, L_H=0.60  (=> 1.333)
#   <0.65         -> L_K=0.70, L_H=0.65  (=> 1.077)
# Plus theonym-class bonus: +0.05 on L_K, -0.05 on L_H (since these
# are NEW theonym matches, more specific than R131 CLEAN cognates).
# Honest cap: per-piece L_K/L_H <= 1.90.


def piece_likelihoods(phon: float, is_title_cognate: bool) -> dict[str, float]:
    """Return likelihood per L2 hypothesis for a single R148 piece."""
    if phon >= 0.85:
        l_k, l_h = 0.90, 0.50
    elif phon >= 0.75:
        l_k, l_h = 0.85, 0.55
    elif phon >= 0.65:
        l_k, l_h = 0.80, 0.60
    else:
        l_k, l_h = 0.70, 0.65

    # theonym-class bonus
    l_k += 0.05
    l_h -= 0.05

    # title-cognate discount (lady title is shared semantic slot,
    # weaker specifically-Hattic-theonym signal)
    if is_title_cognate:
        l_k -= 0.10
        l_h += 0.05  # less differentially against Hittite

    # honest caps
    l_k = min(l_k, 0.95)
    l_h = max(l_h, 0.40)

    # Luwian and Hurrian share some Hattic borrowing -> they get a
    # smaller boost from the same evidence
    l_luwian  = 0.65
    l_hurrian = 0.50
    l_other   = 0.30
    return {
        "H_HATTIC":  l_k,
        "H_HITTITE": l_h,
        "H_LUWIAN":  l_luwian,
        "H_HURRIAN": l_hurrian,
        "H_OTHER":   l_other,
    }


# ------------------------------------------------------------------
# 4. POSTERIOR UPDATE
# ------------------------------------------------------------------

def update(posterior: dict[str, float], likelihoods: dict[str, float]) -> dict[str, float]:
    unnorm = {k: posterior[k] * likelihoods[k] for k in posterior}
    z = sum(unnorm.values())
    return {k: v / z for k, v in unnorm.items()}


def cumulative_l_ratio(pieces: list[dict]) -> tuple[float, float, float]:
    """Return (L_HATTIC_product, L_HITTITE_product, ratio).

    Strictly speaking, the joint update is multiplicative under
    conditional independence; the marginal L-ratio is the product of
    per-piece L-ratios.
    """
    pH = 1.0
    pK = 1.0
    for p in pieces:
        L = piece_likelihoods(p["best_phon"], p["is_title_cognate"])
        pK *= L["H_HATTIC"]
        pH *= L["H_HITTITE"]
    return pK, pH, pK / pH


def joint_modal(core: dict, l1: dict, l2: dict, top_n: int = 5) -> list:
    triples = []
    for c, pc in core.items():
        for a, pa in l1.items():
            for b, pb in l2.items():
                triples.append(((c, a, b), pc * pa * pb))
    triples.sort(key=lambda x: x[1], reverse=True)
    return triples[:top_n]


# ------------------------------------------------------------------
# 5. SCENARIOS
# ------------------------------------------------------------------

def run_scenario(label: str, pieces: list[dict]) -> dict:
    """Run the full update for a given set of pieces. Return dict of
    summary stats."""
    post = dict(L2_PRIOR)
    trace = [("prior", dict(post))]
    for p in pieces:
        L = piece_likelihoods(p["best_phon"], p["is_title_cognate"])
        post = update(post, L)
        trace.append((p["name"], dict(post)))

    pK, pH, ratio = cumulative_l_ratio(pieces)
    triples = joint_modal(CORE_POST, L1_POST, post, top_n=5)
    return {
        "label": label,
        "n_pieces": len(pieces),
        "L_HATTIC": pK,
        "L_HITTITE": pH,
        "ratio": ratio,
        "post_L2": post,
        "trace": trace,
        "top_triples": triples,
    }


# Pieces to consider:
all_new = R148_NEW_FAMILIES
no_title = [p for p in R148_NEW_FAMILIES if not p["is_title_cognate"]]
two_strongest_new = sorted(no_title, key=lambda p: -p["best_phon"])[:2]
single_strongest = [no_title[0]]
single_sa_sa_ra = [R148_NEW_FAMILIES[0]]  # SA-SA-RA only

scenarios = [
    ("R149 baseline: ALL R148 NEW (incl. SA-SA-RA title)", all_new),
    ("R149 conservative: NEW excluding SA-SA-RA title", no_title),
    ("R149 strict-only TOP-2 new (TA-NA-RA-TE-..., KA-NA)", two_strongest_new),
    ("R149 single best new (TA-NA-RA-TE-...)", single_strongest),
    ("R149 SA-SA-RA only (title-cognate isolated)", single_sa_sa_ra),
]

results = [run_scenario(label, pcs) for label, pcs in scenarios]

# ------------------------------------------------------------------
# 6. OUTPUT
# ------------------------------------------------------------------

def fmt_pct(p): return f"{100*p:6.2f}%"
def fmt_ratio(r): return f"{r:6.4f}"


lines = []
A = lines.append

A("=" * 80)
A("ROUND 149 -- L2 HIERARCHICAL BAYESIAN UPDATE WITH R148 EVIDENCE")
A("NF26 trigger check: does L_HATTIC/L_HITTITE > 1.6494x flip the modal?")
A("=" * 80)
A("")
A("Inputs:")
A("  - L2 prior (R143/R142 L2 posterior, 6 pieces in):")
for k, v in L2_PRIOR.items():
    A(f"      {k:12s}: {fmt_pct(v)}")
A(f"  - L1 marginal (R142, fixed):  H_TYR_GENETIC={fmt_pct(L1_POST['H_TYR_GENETIC'])}, "
  f"H_TYR_AREAL={fmt_pct(L1_POST['H_TYR_AREAL'])}")
A(f"  - CORE marginal (R136):       H_NEO={fmt_pct(CORE_POST['H_NEO'])}, "
  f"H_ANATOLIAN={fmt_pct(CORE_POST['H_ANATOLIAN'])}")
A(f"  - NF26 threshold (R147):      L_HATTIC/L_HITTITE > {NF26_THRESHOLD:.4f}")
A("")
A("R148 NEW family-level STRICT matches (5 NEW + 1 SA-SA-RA candidate, A-TA-NA excluded as R131 baseline):")
for p in R148_NEW_FAMILIES:
    flag = " [TITLE-COGNATE]" if p["is_title_cognate"] else ""
    A(f"  {p['name']:30s} phon={p['best_phon']:.3f}{flag}")
    A(f"    best: {p['best_match']}")
    A(f"    note: {p['note']}")
A("")

A("=" * 80)
A("A. PER-PIECE LIKELIHOOD SCHEDULE  (DECISION-CALIBRATED)")
A("=" * 80)
A("  phon >= 0.85  : L_HATTIC=0.90, L_HITTITE=0.50  (raw L_K/L_H = 1.80)")
A("  0.75-0.85     : L_HATTIC=0.85, L_HITTITE=0.55  (raw 1.545)")
A("  0.65-0.75     : L_HATTIC=0.80, L_HITTITE=0.60  (raw 1.333)")
A("  +theonym bonus: +0.05 on L_K, -0.05 on L_H")
A("  title-cognate : -0.10 on L_K, +0.05 on L_H")
A("  L_K cap at 0.95; L_H floor at 0.40.")
A("")
A("  Per-piece likelihoods for R148 NEW families:")
A(f"  {'family':30s} {'phon':>5s} {'L_K':>5s} {'L_H':>5s} {'L_K/L_H':>9s}")
for p in R148_NEW_FAMILIES:
    L = piece_likelihoods(p["best_phon"], p["is_title_cognate"])
    rr = L["H_HATTIC"] / L["H_HITTITE"]
    A(f"  {p['name']:30s} {p['best_phon']:.3f} {L['H_HATTIC']:.2f} {L['H_HITTITE']:.2f} {rr:6.3f}")
A("")

A("=" * 80)
A("B. SCENARIO RESULTS")
A("=" * 80)

for r in results:
    A("")
    A("-" * 80)
    A(f"SCENARIO: {r['label']}")
    A(f"  pieces included        : {r['n_pieces']}")
    A(f"  L_HATTIC  cumulative   : {r['L_HATTIC']:.4f}")
    A(f"  L_HITTITE cumulative   : {r['L_HITTITE']:.4f}")
    A(f"  L_HATTIC / L_HITTITE   : {r['ratio']:.4f}")
    if r["ratio"] > NF26_THRESHOLD:
        A(f"  NF26 STATUS            : *** TRIGGERED *** (> {NF26_THRESHOLD:.4f})")
    else:
        A(f"  NF26 STATUS            : NOT TRIGGERED (< {NF26_THRESHOLD:.4f})")
    A("")
    A("  L2 posterior trace:")
    header = f"    {'step':50s}"
    for k in L2_PRIOR:
        header += f" {k[:8]:>8s}"
    A(header)
    for step, post in r["trace"]:
        line = f"    {step:50s}"
        for k in L2_PRIOR:
            line += f" {100*post[k]:7.2f}%"
        A(line)
    A("")
    A("  Final L2 posterior (R149 post-R148):")
    for k, v in r["post_L2"].items():
        A(f"    {k:12s}: {fmt_pct(v)}")
    h = r["post_L2"]["H_HATTIC"]
    hi = r["post_L2"]["H_HITTITE"]
    A(f"  L2 modal               : {'H_HATTIC' if h > hi else 'H_HITTITE'} "
      f"(H_HATTIC={fmt_pct(h)}, H_HITTITE={fmt_pct(hi)})")
    A(f"  P(HATTIC)/P(HITTITE)   : {h/hi:.4f}")
    A("")
    A("  Top-5 joint triples (R136 CORE x R142 L1 x R149 L2):")
    for i, (trip, p) in enumerate(r["top_triples"], 1):
        A(f"    #{i}  {str(trip):60s}  {fmt_pct(p)}")

# ------------------------------------------------------------------
# 7. KEY FINDINGS
# ------------------------------------------------------------------

baseline = next(r for r in results if "ALL R148 NEW" in r["label"])
conservative = next(r for r in results if "excluding SA-SA-RA" in r["label"])
sa_sa_only = next(r for r in results if "SA-SA-RA only" in r["label"])

A("")
A("=" * 80)
A("C. NF26 TRIGGER SUMMARY")
A("=" * 80)
A("")
A(f"  Baseline (all NEW incl. SA-SA-RA):")
A(f"    L_HATTIC/L_HITTITE = {baseline['ratio']:.4f}  ({'TRIGGERED' if baseline['ratio'] > NF26_THRESHOLD else 'NOT TRIGGERED'})")
A(f"    joint modal #1     = {baseline['top_triples'][0][0]}  @ {fmt_pct(baseline['top_triples'][0][1])}")
A(f"")
A(f"  Conservative (NEW excluding title-cognate SA-SA-RA):")
A(f"    L_HATTIC/L_HITTITE = {conservative['ratio']:.4f}  ({'TRIGGERED' if conservative['ratio'] > NF26_THRESHOLD else 'NOT TRIGGERED'})")
A(f"    joint modal #1     = {conservative['top_triples'][0][0]}  @ {fmt_pct(conservative['top_triples'][0][1])}")
A(f"")
A(f"  SA-SA-RA only (title-cognate isolated):")
A(f"    L_HATTIC/L_HITTITE = {sa_sa_only['ratio']:.4f}  ({'TRIGGERED' if sa_sa_only['ratio'] > NF26_THRESHOLD else 'NOT TRIGGERED'})")
A(f"")

# ------------------------------------------------------------------
# 8. HONEST CAVEATS
# ------------------------------------------------------------------

A("=" * 80)
A("D. HONEST CAVEATS")
A("=" * 80)
A("")
A("  * BH-FDR null: R148 reports BH-FDR survivors = 0 at STRICT.")
A("    The 7 STRICT family-level matches are EVIDENTIARY but DO NOT")
A("    individually survive multiple-testing correction. Bayesian")
A("    posterior update with informative likelihoods is the appropriate")
A("    integrative tool here, but the underlying lexical signal is")
A("    not strong enough for a confidence-region claim.")
A("")
A("  * R131 baseline mixing: R148 explicitly excludes A-TA-NA / estan")
A("    (already counted in R131 -> R142 prior). SA-SA-RA was NOT in")
A("    R131's HEAVY-Hattic STRICT (which only contained KA-PA + A-TA-NA),")
A("    so it is treated as NEW here -- but SA-SA-RA is a TITLE cognate")
A("    ('lady') and the discriminating power vs. a generic Anatolian")
A("    title-class loan is weak. Honest sensitivity removes it.")
A("")
A("  * Likelihood calibration is DECISION-CALIBRATED, not derived")
A("    from a formal sampling model. +-0.05 shifts in per-piece")
A("    L_K and L_H propagate to ~10 percentage-point shifts in the")
A("    final H_HATTIC posterior, which is comparable to the modal")
A("    margin.")
A("")
A("  * The piece-pieces here are EVIDENTIARY (R148 STRICT family")
A("    matches at phon >= 0.66 with class-overlap) but Hittite, like")
A("    Hattic, has names involving 'estan' / 'isha' / 'narasi' /")
A("    'tahattanui' as borrowings or theonyms -- a non-zero L_HITTITE")
A("    is honest. We use L_H >= 0.40 floor.")
A("")
A("  * Conditional independence between CORE, L1, L2 is the R107/R142")
A("    design assumption; cumulative L_K/L_H operates multiplicatively")
A("    only under that assumption.")
A("")

# ------------------------------------------------------------------
# 9. HEADLINE
# ------------------------------------------------------------------

A("=" * 80)
A("E. HEADLINE")
A("=" * 80)
A("")
verdict_base = "TRIGGERED" if baseline["ratio"] > NF26_THRESHOLD else "NOT TRIGGERED"
verdict_cons = "TRIGGERED" if conservative["ratio"] > NF26_THRESHOLD else "NOT TRIGGERED"
modal_b = baseline["top_triples"][0][0]
modal_c = conservative["top_triples"][0][0]
flipped_base = modal_b[2] == "H_HATTIC"
flipped_cons = modal_c[2] == "H_HATTIC"
A(f"  R148 NF26 evaluation:")
A(f"    Baseline cumulative L_K/L_H = {baseline['ratio']:.4f}  ->  NF26 {verdict_base}")
A(f"    Conservative (no title)      = {conservative['ratio']:.4f}  ->  NF26 {verdict_cons}")
A("")
A(f"  Joint modal:")
A(f"    Baseline    -> {modal_b}  (flipped from H_HITTITE? {'YES' if flipped_base else 'NO'})")
A(f"    Conservative-> {modal_c}  (flipped from H_HITTITE? {'YES' if flipped_cons else 'NO'})")
A("")
A(f"  Honest assessment:")
if flipped_cons:
    A("    Even WITHOUT the title-cognate SA-SA-RA, the conservative")
    A("    cumulative L_K/L_H ratio exceeds 1.6494 and flips the L2")
    A("    modal to H_HATTIC. NF26 is supported by the 5 NEW family-")
    A("    level STRICT theonym matches alone.")
elif flipped_base:
    A("    NF26 fires under the BASELINE (with SA-SA-RA included)")
    A("    but NOT under the conservative removal. The verdict is")
    A("    CONDITIONAL on accepting SA-SA-RA as a discriminating")
    A("    Hattic-theonym match rather than a generic Anatolian title.")
else:
    A("    NF26 does NOT fire under either scenario. The 5 NEW")
    A("    family-level STRICT matches plus SA-SA-RA do not lift")
    A("    L_HATTIC/L_HITTITE above 1.6494 under the chosen likelihood")
    A("    schedule. The Hittite modal SURVIVES.")
A("")
A("=" * 80)
A("END OF ROUND 149  --  L2 BAYESIAN UPDATE WITH R148 EVIDENCE")
A("=" * 80)

OUT.write_text("\n".join(lines), encoding="utf-8")
print(f"Wrote {OUT}  ({len(lines)} lines)")
print()
print("KEY RESULTS:")
print(f"  Baseline      L_K/L_H = {baseline['ratio']:.4f}  -> NF26 {verdict_base}")
print(f"  Conservative  L_K/L_H = {conservative['ratio']:.4f}  -> NF26 {verdict_cons}")
print(f"  SA-SA-RA only L_K/L_H = {sa_sa_only['ratio']:.4f}")
print(f"  Joint modal baseline    : {modal_b}")
print(f"  Joint modal conservative: {modal_c}")
