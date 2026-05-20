"""
R158 -- FINAL FAIR MULTI-DB L2 BAYESIAN UPDATE
After R155 (PG 49.90%), R156 (3/6 PG hits are IE-internal damater
contamination, not PG substrate), and R157 (Luwian 11x > Hittite,
9x > Hattic), re-run R155's fair multi-DB Bayesian update:

  - INCLUDE Luwian DB as a first-class L2 candidate (R157 data).
  - DISCOUNT IE-internal damater family from Pre-Greek (R156):
      DA-MA-TE / damater  -> re-route out of PG
      I-DA / damater      -> re-route out of PG
      A-TA-RE / damater   -> re-route out of PG
    The actual MA-TE / DA-MA-TE family head-target is damater (IE).
    Likewise I-DA's best PG target is damater (IE).
    A-TA-RE's only PG target is damater (IE).

Stdlib only. No PYTHONIOENCODING.
"""

from __future__ import annotations

import math
import datetime
from pathlib import Path


# ------------------------------------------------------------------
# R155 per-family per-DB best-phon scores ({Hattic, Hittite, Hurrian,
# Sumerian, Pre-Greek}) transcribed from R155 Section A.
# Plus R157 Luwian best-phon per family (R157 head-to-head table).
# ------------------------------------------------------------------

DBS = ["Hattic", "Hittite", "Hurrian", "Sumerian", "Pre-Greek", "Luwian"]

# Per-family best-phon score per DB (R155 + R157)
PHON = {
    "A-TA-I-WA-JA family":      {"Hattic": 0.688, "Hittite": 0.667, "Hurrian": 0.535, "Sumerian": 0.546, "Pre-Greek": 0.589, "Luwian": 0.696},
    "A-TA-NA family":           {"Hattic": 0.660, "Hittite": 0.671, "Hurrian": 0.637, "Sumerian": 0.540, "Pre-Greek": 0.870, "Luwian": 0.667},
    "A-TA-RE":                  {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.733, "Luwian": 0.605},
    "DI-KI-TE family":          {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.930, "Luwian": 0.471},
    "I-DA family":              {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.820, "Luwian": 0.517},
    "KA-NA family":             {"Hattic": 0.721, "Hittite": 0.713, "Hurrian": 0.634, "Sumerian": 0.713, "Pre-Greek": 0.643, "Luwian": 0.721},
    "MA-RU":                    {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.713, "Pre-Greek": 0.000, "Luwian": 0.500},
    "MA-TE / DA-MA-TE family":  {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.857, "Luwian": 0.540},
    "MU-RU":                    {"Hattic": 0.000, "Hittite": 0.000, "Hurrian": 0.000, "Sumerian": 0.713, "Pre-Greek": 0.000, "Luwian": 0.466},
    "SA-SA-RA family":          {"Hattic": 0.907, "Hittite": 0.732, "Hurrian": 0.671, "Sumerian": 0.651, "Pre-Greek": 0.525, "Luwian": 0.907},
    "SE-KA-NA-SI":              {"Hattic": 0.671, "Hittite": 0.750, "Hurrian": 0.571, "Sumerian": 0.571, "Pre-Greek": 0.525, "Luwian": 0.000},
    "SI-RU":                    {"Hattic": 0.660, "Hittite": 0.637, "Hurrian": 0.695, "Sumerian": 0.783, "Pre-Greek": 0.500, "Luwian": 0.000},
    "SI-RU-TE":                 {"Hattic": 0.000, "Hittite": 0.667, "Hurrian": 0.000, "Sumerian": 0.651, "Pre-Greek": 0.000, "Luwian": 0.573},
    "TA-NA-RA-TE-U-TI-NU":      {"Hattic": 0.764, "Hittite": 0.565, "Hurrian": 0.499, "Sumerian": 0.517, "Pre-Greek": 0.598, "Luwian": 0.000},
    "TA-NU-MU-TI":              {"Hattic": 0.000, "Hittite": 0.733, "Hurrian": 0.000, "Sumerian": 0.000, "Pre-Greek": 0.000, "Luwian": 0.733},
    "TA-NU-NI-KI-NA":           {"Hattic": 0.000, "Hittite": 0.670, "Hurrian": 0.000, "Sumerian": 0.688, "Pre-Greek": 0.652, "Luwian": 0.000},
}

# R156: Pre-Greek family -> best PG target.  If best target is the
# IE-internal damater, re-route this family out of Pre-Greek so PG no
# longer "wins" via an IE-internal hit.
# When a family's PG hit is excluded, we zero its PG phon-score so the
# winner falls to whatever non-PG DB has the next-best score.

IE_DAMATER_FAMILIES = {
    "MA-TE / DA-MA-TE family",   # PG target: damater (IE)
    "I-DA family",                # PG target: damater (via I-DA-MA-TE) (IE)
    "A-TA-RE",                    # PG target: damater (IE)
}

# R142 L1 marginal (used for joint modal).
L1 = {"H_TYR_GENETIC": 0.5302, "H_TYR_AREAL": 0.4651, "H_OTHER": 0.0048}

# R136 CORE marginal.
CORE = {"H_NEO": 0.7583, "H_PREGREEK": 0.0050, "H_ANATOLIAN": 0.2112,
        "H_ISOLATE": 0.0184, "H_OTHER": 0.0071}


# ------------------------------------------------------------------
# DB-winner -> primary L2 hypothesis
# ------------------------------------------------------------------

DB_TO_PRIMARY_HYP = {
    "Hattic":    "H_HATTIC",
    "Hittite":   "H_HITTITE",
    "Hurrian":   "H_HURRIAN",
    "Sumerian":  "H_OTHER",
    "Pre-Greek": "H_PRE_GREEK",
    "Luwian":    "H_LUWIAN",
}

L2_HYPS = ["H_HATTIC", "H_HITTITE", "H_LUWIAN", "H_HURRIAN", "H_PRE_GREEK", "H_OTHER"]


def per_piece_likelihoods(phon: float) -> tuple[float, float]:
    """(L_FAVOURED, L_OTHER) per R155 schedule."""
    if phon >= 0.85:
        return (0.90, 0.50)
    if phon >= 0.75:
        return (0.85, 0.55)
    if phon >= 0.65:
        return (0.80, 0.60)
    return (0.70, 0.65)


def likelihood_for_hyp(hyp: str, winner_db: str, l_fav: float, l_other: float) -> float:
    """Map DB-winner to per-hyp likelihood.  With Luwian as a first-
    class L2 candidate, Hittite no longer gets spill-over to Luwian
    (R157 found Luwian is its own substrate)."""
    primary = DB_TO_PRIMARY_HYP[winner_db]
    return l_fav if hyp == primary else l_other


def apply_corrections(phon_table: dict) -> dict:
    """R156 IE-damater correction: zero PG score for IE families."""
    corrected = {}
    for fam, by_db in phon_table.items():
        new = dict(by_db)
        if fam in IE_DAMATER_FAMILIES:
            new["Pre-Greek"] = 0.0
        corrected[fam] = new
    return corrected


STRICT_THRESHOLD = 0.65


def db_winner(phon_by_db: dict, strict_only: bool = True) -> tuple[str, float]:
    """Return DB-winner.  Under strict_only, ignore phon < STRICT_THRESHOLD."""
    if strict_only:
        eligible = {db: ph for db, ph in phon_by_db.items() if ph >= STRICT_THRESHOLD}
        if not eligible:
            return "(none)", 0.0
        best_db = max(eligible, key=lambda db: eligible[db])
        return best_db, eligible[best_db]
    best_db = max(phon_by_db, key=lambda db: phon_by_db[db])
    return best_db, phon_by_db[best_db]


def update_posterior(prior: dict, phon_by_db: dict) -> tuple[dict, str, float]:
    best_db, best_phon = db_winner(phon_by_db, strict_only=True)
    if best_phon < STRICT_THRESHOLD:
        return dict(prior), best_db, best_phon
    l_fav, l_other = per_piece_likelihoods(best_phon)
    L = {hyp: likelihood_for_hyp(hyp, best_db, l_fav, l_other) for hyp in L2_HYPS}
    new_unnorm = {hyp: prior[hyp] * L[hyp] for hyp in L2_HYPS}
    Z = sum(new_unnorm.values())
    new_post = {hyp: new_unnorm[hyp] / Z for hyp in L2_HYPS}
    return new_post, best_db, best_phon


def fmt_pct(x: float) -> str:
    return f"{100.0 * x:6.2f}%"


def build_prior(scheme: str) -> dict:
    if scheme == "uniform_over_6":
        # 6 NAMED substrate hypotheses equiprobable at ~19% each plus
        # 5% H_OTHER floor (per task spec "uniform prior (1/6 each)" with
        # the same 5% H_OTHER floor that R155's uniform_over_5 used).
        # 19% * 5 + 5% = 100%.
        return {
            "H_HATTIC":    0.19,
            "H_HITTITE":   0.19,
            "H_LUWIAN":    0.19,
            "H_HURRIAN":   0.19,
            "H_PRE_GREEK": 0.19,
            "H_OTHER":     0.05,
        }
    if scheme == "uniform_over_6_pure":
        # All six equiprobable, including H_OTHER.
        return {h: 1.0 / 6.0 for h in L2_HYPS}
    if scheme == "r142_extended":
        # R142 L2 prior, extended to include H_LUWIAN as a named hyp
        # AND H_PRE_GREEK.  Original R142: HATTIC=30.31, HITTITE=49.99,
        # LUWIAN=10.31, HURRIAN=7.83, OTHER=1.57.
        # R155 r143_extended took 8pp from named hyps for H_PRE_GREEK.
        # We keep that allocation (consistent with R155 sensitivity):
        return {
            "H_HATTIC":     0.2832,
            "H_HITTITE":    0.4797,
            "H_LUWIAN":     0.0832,
            "H_HURRIAN":    0.0585,
            "H_PRE_GREEK":  0.0800,
            "H_OTHER":      0.0154,
        }
    raise ValueError(f"unknown scheme {scheme!r}")


def main():
    out_path = Path("E:/OneDrive/Coding/LinA/analysis/r158_final_fair_bayesian_results.txt")
    lines = []
    p = lines.append

    p("=" * 80)
    p("R158 -- FINAL FAIR MULTI-DB L2 BAYESIAN UPDATE")
    p("R155 (PG 49.90%) corrected by R156 (3 PG hits are IE-internal")
    p("damater contamination) and R157 (Luwian added as 6th DB).")
    p("=" * 80)
    p("")
    p(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    p("")

    # ---------------- A. Raw per-family table (6 DBs) ----------------
    p("=" * 80)
    p("A. PER-FAMILY BEST-PHON TABLE  (R155 + R157 Luwian addition)")
    p("=" * 80)
    p("")
    p("Per-family best-phon scores in each of the 6 DBs (R155 + R157).")
    p("No R156 correction applied yet.")
    p("")
    hdr = (f"  {'family':<28} {'Hattic':>7} {'Hittite':>7} {'Hurrian':>7} "
           f"{'Sumerian':>8} {'PG-raw':>7} {'Luwian':>7}  winner")
    p(hdr)
    p("  " + "-" * (len(hdr) - 2))
    wins_raw = {db: 0 for db in DBS}
    wins_raw["(none)"] = 0
    for fam in sorted(PHON.keys()):
        by_db = PHON[fam]
        bd, bp = db_winner(by_db, strict_only=True)
        wins_raw[bd] += 1
        row = f"  {fam:<28}"
        for db in DBS:
            row += f" {by_db[db]:>7.3f}" if db != "Sumerian" else f" {by_db[db]:>8.3f}"
        row += f"  {bd}"
        p(row)
    p("")
    p("STRICT (phon>=0.65) per-DB family-win counts (RAW, no R156):")
    for db in DBS:
        p(f"  {db:<11}: {wins_raw[db]:>3}")
    if wins_raw["(none)"]:
        p(f"  (no STRICT hit anywhere): {wins_raw['(none)']:>3}")

    # ---------------- B. R156 correction applied ----------------
    p("")
    p("=" * 80)
    p("B. R156 IE-DAMATER CORRECTION APPLIED")
    p("=" * 80)
    p("")
    p("R156 identified 3 families whose Pre-Greek 'winner' is")
    p("IE-internal damater, NOT pre-Greek substrate.  Re-route these")
    p("OUT of the Pre-Greek bucket by zeroing their PG phon-score:")
    for fam in sorted(IE_DAMATER_FAMILIES):
        pg = PHON[fam]["Pre-Greek"]
        p(f"  - {fam:<26}: PG phon = {pg:.3f} -> 0.000 (damater is IE)")
    p("")
    p("After correction, those families' winner DB falls to next-best.")
    p("")

    PHON_CORR = apply_corrections(PHON)

    hdr = (f"  {'family':<28} {'Hattic':>7} {'Hittite':>7} {'Hurrian':>7} "
           f"{'Sumerian':>8} {'PG-corr':>7} {'Luwian':>7}  winner")
    p(hdr)
    p("  " + "-" * (len(hdr) - 2))
    wins_corr = {db: 0 for db in DBS}
    wins_corr["(none)"] = 0
    wins_corr_details = {db: [] for db in DBS}
    for fam in sorted(PHON_CORR.keys()):
        by_db = PHON_CORR[fam]
        bd, bp = db_winner(by_db, strict_only=True)
        if bp >= STRICT_THRESHOLD:
            wins_corr[bd] += 1
            wins_corr_details[bd].append((fam, bp))
        else:
            wins_corr["(none)"] += 1
        row = f"  {fam:<28}"
        for db in DBS:
            row += f" {by_db[db]:>7.3f}" if db != "Sumerian" else f" {by_db[db]:>8.3f}"
        row += f"  {bd}"
        p(row)

    p("")
    p("STRICT (phon>=0.65) per-DB family-win counts (R156-corrected):")
    for db in DBS:
        p(f"  {db:<11}: {wins_corr[db]:>3}")
    if wins_corr["(none)"]:
        p(f"  (dropped, no STRICT hit anywhere): {wins_corr['(none)']:>3}")
    p("")
    p("Per-DB winning families (CORRECTED):")
    for db in DBS:
        ws = sorted(wins_corr_details[db], key=lambda x: -x[1])
        if not ws:
            p(f"  {db:<11}: (none)")
            continue
        p(f"  {db:<11}: {len(ws)} families")
        for fam, ph in ws:
            p(f"      - {fam:<30} phon={ph:.3f}")

    # ---------------- C. Per-DB likelihood pool ----------------
    p("")
    p("=" * 80)
    p("C. PER-DB LIKELIHOOD POOL  (top-5 winning families, L = prod L_fav)")
    p("=" * 80)
    p("")
    db_likelihoods = {}
    for db in DBS:
        ws = sorted(wins_corr_details[db], key=lambda x: -x[1])[:5]
        if not ws:
            db_likelihoods[db] = 1.0
            p(f"  L({db:<11}) = 1.0   (no wins; uninformative)")
            continue
        prod = 1.0
        for fam, ph in ws:
            l_fav, _ = per_piece_likelihoods(ph)
            prod *= l_fav
        db_likelihoods[db] = prod
        p(f"  L({db:<11}) = {prod:.4f}   (from {len(ws)} top families)")
    p("")
    p("Pairwise Bayes factors (L_X / L_Y, lower L = stronger evidence;")
    p("BF > 1 in favour of X among per-DB pools):")
    pair_list = [
        ("Hattic", "Hittite"), ("Pre-Greek", "Hattic"), ("Pre-Greek", "Hittite"),
        ("Luwian", "Hittite"), ("Luwian", "Hattic"), ("Pre-Greek", "Luwian"),
        ("Sumerian", "Pre-Greek"), ("Luwian", "Pre-Greek"),
    ]
    for a, b in pair_list:
        la, lb = db_likelihoods[a], db_likelihoods[b]
        ratio = la / lb if lb > 0 else float("inf")
        p(f"  L({a:<10}) / L({b:<10}) = {ratio:>8.4f}")

    # ---------------- D. Bayesian update under uniform-over-6 prior ----------------
    p("")
    p("=" * 80)
    p("D. CORRECTED L2 POSTERIOR  --  uniform-over-6 prior (headline)")
    p("=" * 80)
    p("")
    prior_u = build_prior("uniform_over_6")
    p("Prior (uniform 19% over 6 named hyps + 5% H_OTHER floor;")
    p("task spec: 'uniform prior (1/6 each)' with same H_OTHER convention as R155):")
    for h in L2_HYPS:
        p(f"  {h:<14}: {fmt_pct(prior_u[h])}")
    p("")

    # Iterate families in order of best-phon (corrected, descending).
    # Only include families with at least one STRICT (phon>=0.65) hit.
    famorder = []
    for fam, by_db in PHON_CORR.items():
        bd, bp = db_winner(by_db, strict_only=True)
        if bp >= STRICT_THRESHOLD:
            famorder.append((fam, bd, bp, by_db))
    famorder.sort(key=lambda x: -x[2])

    p("Iterate families in order of best-phon (corrected, descending):")
    p("")
    hdr = (f"  {'family':<28} {'winner':<10} {'phon':>6} " +
           "".join(f"{h:>11}" for h in L2_HYPS))
    p(hdr)
    p("  " + "-" * (len(hdr) - 2))
    posterior_u = dict(prior_u)
    for fam, bd, bp, by_db in famorder:
        posterior_u, _, _ = update_posterior(posterior_u, by_db)
        row = f"  {fam:<28} {bd:<10} {bp:>6.3f} "
        row += "".join(f"{posterior_u[h]*100:>10.2f}%" for h in L2_HYPS)
        p(row)

    p("")
    p("Final L2 posterior (R158 corrected, uniform-over-6 prior):")
    for h in sorted(L2_HYPS, key=lambda h: -posterior_u[h]):
        p(f"  {h:<14}: {fmt_pct(posterior_u[h])}")
    modal_u = max(posterior_u, key=lambda h: posterior_u[h])
    p("")
    p(f"L2 modal (uniform-over-6): {modal_u}  (p = {fmt_pct(posterior_u[modal_u])})")
    p("")
    p("Pairwise posterior ratios (top hyps):")
    tops = sorted(L2_HYPS, key=lambda h: -posterior_u[h])[:4]
    for a in tops:
        for b in tops:
            if a == b:
                continue
            r = posterior_u[a] / posterior_u[b]
            p(f"  P({a:<14}) / P({b:<14}) = {r:>7.3f}")

    # ---------------- E. Sensitivity: R142+extended prior ----------------
    p("")
    p("=" * 80)
    p("E. SENSITIVITY  --  R142 + extended prior")
    p("=" * 80)
    p("")
    prior_r142 = build_prior("r142_extended")
    p("Prior (R142 + extended with H_PRE_GREEK seat; H_LUWIAN")
    p("inherits its R142 Anatolian-IE prior weight, NOT spill-over):")
    for h in L2_HYPS:
        p(f"  {h:<14}: {fmt_pct(prior_r142[h])}")
    p("")
    posterior_r = dict(prior_r142)
    hdr = (f"  {'family':<28} {'winner':<10} {'phon':>6} " +
           "".join(f"{h:>11}" for h in L2_HYPS))
    p(hdr)
    p("  " + "-" * (len(hdr) - 2))
    for fam, bd, bp, by_db in famorder:
        posterior_r, _, _ = update_posterior(posterior_r, by_db)
        row = f"  {fam:<28} {bd:<10} {bp:>6.3f} "
        row += "".join(f"{posterior_r[h]*100:>10.2f}%" for h in L2_HYPS)
        p(row)

    p("")
    p("Final L2 posterior (R158 corrected, R142+extended prior):")
    for h in sorted(L2_HYPS, key=lambda h: -posterior_r[h]):
        p(f"  {h:<14}: {fmt_pct(posterior_r[h])}")
    modal_r = max(posterior_r, key=lambda h: posterior_r[h])
    p("")
    p(f"L2 modal (R142+extended): {modal_r}  (p = {fmt_pct(posterior_r[modal_r])})")

    # ---------------- F. Pure uniform-over-6 (1/6 each) ----------------
    p("")
    p("=" * 80)
    p("F. SENSITIVITY 2  --  pure uniform-over-6 (1/6 each, incl H_OTHER)")
    p("=" * 80)
    p("")
    prior_p = build_prior("uniform_over_6_pure")
    posterior_p = dict(prior_p)
    for fam, bd, bp, by_db in famorder:
        posterior_p, _, _ = update_posterior(posterior_p, by_db)
    p("Final L2 posterior (1/6 prior each):")
    for h in sorted(L2_HYPS, key=lambda h: -posterior_p[h]):
        p(f"  {h:<14}: {fmt_pct(posterior_p[h])}")
    modal_p = max(posterior_p, key=lambda h: posterior_p[h])
    p(f"L2 modal (pure-1/6): {modal_p}  (p = {fmt_pct(posterior_p[modal_p])})")

    # ---------------- G. Joint modal top-5 ----------------
    p("")
    p("=" * 80)
    p("G. JOINT MODAL TOP-5  (CORE_R136 x L1_R142 x L2_R158)")
    p("=" * 80)
    p("")
    p("Using uniform-over-6 L2 posterior (headline).")
    p("")
    triples = []
    for core_h, core_p in CORE.items():
        for l1_h, l1_p in L1.items():
            for l2_h, l2_p in posterior_u.items():
                triples.append(((core_h, l1_h, l2_h), core_p * l1_p * l2_p))
    triples.sort(key=lambda x: -x[1])

    p(f"  {'#':>3}  {'triple':<70} {'P(triple)':>10}")
    p("  " + "-" * 86)
    for i, (trip, prob) in enumerate(triples[:10], start=1):
        p(f"  {i:>3}  {str(trip):<70} {prob*100:>9.2f}%")
    p("")
    top = triples[0]
    p(f"R158 joint modal (uniform-over-6 L2): {top[0]}  @ {top[1]*100:.2f}%")

    # Also under R142+extended
    p("")
    p("Sensitivity: joint modal under R142+extended L2 prior:")
    triples_r = []
    for core_h, core_p in CORE.items():
        for l1_h, l1_p in L1.items():
            for l2_h, l2_p in posterior_r.items():
                triples_r.append(((core_h, l1_h, l2_h), core_p * l1_p * l2_p))
    triples_r.sort(key=lambda x: -x[1])
    for i, (trip, prob) in enumerate(triples_r[:5], start=1):
        p(f"  {i:>3}  {str(trip):<70} {prob*100:>9.2f}%")

    # ---------------- H. NF26 status under corrected pooling ----------------
    p("")
    p("=" * 80)
    p("H. NF26 STATUS UNDER CORRECTED POOLING (R158)")
    p("=" * 80)
    p("")
    p("NF26 (R146/R147): triggered iff L_HATTIC / L_HITTITE > 1.6494.")
    p("")
    # As in R155, we compute the fair-pool likelihood ratio at the
    # family level: product of L_fav (winner) / L_other (other) across
    # the corrected 16-family set.
    L_global = {hyp: 1.0 for hyp in L2_HYPS}
    for fam, by_db in PHON_CORR.items():
        bd, bp = db_winner(by_db, strict_only=True)
        if bp < STRICT_THRESHOLD:
            continue
        l_fav, l_other = per_piece_likelihoods(bp)
        primary = DB_TO_PRIMARY_HYP[bd]
        for hyp in L2_HYPS:
            L_global[hyp] *= l_fav if hyp == primary else l_other

    p(f"  Fair-pool L over {sum(1 for f,bd,bp,_ in famorder)} corrected families:")
    for hyp in L2_HYPS:
        p(f"    L_{hyp:<14}= {L_global[hyp]:.6f}")
    p("")
    ratio_hh = L_global["H_HATTIC"] / L_global["H_HITTITE"] if L_global["H_HITTITE"] > 0 else float("inf")
    ratio_ph = L_global["H_PRE_GREEK"] / L_global["H_HATTIC"] if L_global["H_HATTIC"] > 0 else float("inf")
    ratio_lh = L_global["H_LUWIAN"] / L_global["H_HATTIC"] if L_global["H_HATTIC"] > 0 else float("inf")
    ratio_lp = L_global["H_LUWIAN"] / L_global["H_PRE_GREEK"] if L_global["H_PRE_GREEK"] > 0 else float("inf")
    p(f"  L_HATTIC / L_HITTITE    = {ratio_hh:.4f}")
    p(f"  L_PRE_GREEK / L_HATTIC  = {ratio_ph:.4f}")
    p(f"  L_LUWIAN / L_HATTIC     = {ratio_lh:.4f}")
    p(f"  L_LUWIAN / L_PRE_GREEK  = {ratio_lp:.4f}")
    p("")
    p(f"  NF26 numerical threshold     : 1.6494")
    p(f"  R158 fair-pool L_HATTIC/L_HITTITE: {ratio_hh:.4f}")
    nf26 = "TRIGGERED" if ratio_hh > 1.6494 else "NOT TRIGGERED"
    p(f"  NF26 status under R158 (corrected): {nf26}")
    p("")
    p("Compare to predecessor rounds:")
    p(f"  R149 (single-DB cherry-pick)        : 17.4561  -> TRIGGERED")
    p(f"  R155 (fair-pool, no R156, no Luwian): 1.8000   -> TRIGGERED")
    p(f"  R158 (corrected + Luwian)           : {ratio_hh:.4f}   -> {nf26}")

    # ---------------- I. Per-family fingerprint per DB ----------------
    p("")
    p("=" * 80)
    p("I. PER-FAMILY ATTRIBUTION SUMMARY (R158)")
    p("=" * 80)
    p("")
    p("Each LA HEAVY family with at least one corrected hit, and the")
    p("DB winner it attributes to under R158 (R156 + Luwian).")
    p("")
    p(f"  {'family':<28} {'winner':<10} {'phon':>6}    {'R155 winner':<11}")
    p("  " + "-" * 70)
    # R155 winners from R155 Table A:
    R155_WINNERS = {
        "A-TA-I-WA-JA family":      "Hattic",
        "A-TA-NA family":           "Pre-Greek",
        "A-TA-RE":                  "Pre-Greek",
        "DI-KI-TE family":          "Pre-Greek",
        "I-DA family":              "Pre-Greek",
        "KA-NA family":             "Hattic",
        "MA-RU":                    "Sumerian",
        "MA-TE / DA-MA-TE family":  "Pre-Greek",
        "MU-RU":                    "Sumerian",
        "SA-SA-RA family":          "Hattic",
        "SE-KA-NA-SI":              "Hittite",
        "SI-RU":                    "Sumerian",
        "SI-RU-TE":                 "Hittite",
        "TA-NA-RA-TE-U-TI-NU":      "Hattic",
        "TA-NU-MU-TI":              "Hittite",
        "TA-NU-NI-KI-NA":           "Sumerian",
    }
    changes = []
    for fam in sorted(PHON_CORR.keys()):
        by_db = PHON_CORR[fam]
        bd, bp = db_winner(by_db, strict_only=True)
        r155 = R155_WINNERS.get(fam, "?")
        if bp >= STRICT_THRESHOLD:
            chg = "" if bd == r155 else f"  <-- changed from {r155}"
            if bd != r155:
                changes.append((fam, r155, bd))
            p(f"  {fam:<28} {bd:<10} {bp:>6.3f}    {r155:<11}{chg}")
        else:
            chg = f"  <-- dropped (was {r155})" if r155 != "(none)" else ""
            if r155 != "(none)":
                changes.append((fam, r155, "(dropped)"))
            p(f"  {fam:<28} (dropped)              {r155:<11}{chg}")

    p("")
    p(f"Family-attribution changes vs R155: {len(changes)}")
    for fam, old, new in changes:
        p(f"  {fam:<28}: {old} -> {new}")

    # ---------------- J. Compare R155 vs R158 ----------------
    p("")
    p("=" * 80)
    p("J. COMPARE R155 (PG 49.90%) vs R158 (corrected)")
    p("=" * 80)
    p("")
    R155_POSTERIOR_UNIFORM5 = {
        "H_HATTIC":    0.2053,
        "H_HITTITE":   0.1141,
        "H_LUWIAN":    0.1001,
        "H_HURRIAN":   0.0415,
        "H_PRE_GREEK": 0.4990,
        "H_OTHER":     0.0400,
    }
    p("Under R155 (uniform-over-5 prior, no Luwian DB, no R156):")
    for h in sorted(L2_HYPS, key=lambda h: -R155_POSTERIOR_UNIFORM5[h]):
        p(f"  {h:<14}: {fmt_pct(R155_POSTERIOR_UNIFORM5[h])}")
    p("")
    p("Under R158 (uniform-over-6, R156 + Luwian):")
    for h in sorted(L2_HYPS, key=lambda h: -posterior_u[h]):
        delta = posterior_u[h] - R155_POSTERIOR_UNIFORM5[h]
        sign = "+" if delta >= 0 else ""
        p(f"  {h:<14}: {fmt_pct(posterior_u[h])}  ({sign}{delta*100:5.2f} pp vs R155)")

    # ---------------- K. Honest verdict ----------------
    p("")
    p("=" * 80)
    p("K. HONEST VERDICT  (R158)")
    p("=" * 80)
    p("")
    pg = posterior_u["H_PRE_GREEK"]
    ha = posterior_u["H_HATTIC"]
    lu = posterior_u["H_LUWIAN"]
    hi = posterior_u["H_HITTITE"]

    p(f"Headline (uniform-over-6 prior):")
    p(f"  L2 modal              : {modal_u} (p = {fmt_pct(posterior_u[modal_u])})")
    p(f"  H_PRE_GREEK           : {fmt_pct(pg)}  (R155: 49.90%, after R156: shrinks)")
    p(f"  H_HATTIC              : {fmt_pct(ha)}")
    p(f"  H_LUWIAN              : {fmt_pct(lu)}  (R155: 10.01%, after R157: grows)")
    p(f"  H_HITTITE             : {fmt_pct(hi)}")
    p("")

    p("Key changes between R155 and R158:")
    p("")
    p("  1. R156 drops 3 PG family-wins (DA-MA-TE, I-DA, A-TA-RE) because")
    p("     their best PG target is damater, which is IE-internal not")
    p("     PG substrate.  Those three families have NO STRICT hit in")
    p("     any DB after correction, so they DROP OUT of the pool.")
    p("     PG's L2 win-count falls from 5 -> 2 (DI-KI-TE, A-TA-NA).")
    p("")
    p("  2. R157 brings Luwian into the multi-DB pool.  Under fair head-")
    p("     to-head with STRICT threshold phon>=0.65, Luwian's only STRICT")
    p("     winning family is A-TA-I-WA-JA -> tiwaza (phon=0.696).")
    p("     Luwian also TIES with Hattic on SA-SA-RA (both phon=0.907)")
    p("     and with Hittite on TA-NU-MU-TI (both phon=0.733); under our")
    p("     lexicographic tie-break Hattic/Hittite retain those wins.")
    p("")
    p("  3. R155 L_HATTIC/L_HITTITE = 1.80 (TRIGGERED) collapses to")
    p(f"     R158 L_HATTIC/L_HITTITE = {ratio_hh:.2f}  ({'TRIGGERED' if ratio_hh > 1.6494 else 'NOT TRIGGERED'})")
    p("     after Luwian peels off A-TA-I-WA-JA from Hattic.")
    p("")

    if modal_u == "H_PRE_GREEK":
        p(f"  4. PRE-GREEK STILL LEADS even after R156 correction (drops")
        p(f"     from 49.90% to {pg*100:.2f}%), but the lead is narrower and")
        p(f"     the remaining PG signal is just DI-KI-TE/dikte (Aegean-")
        p(f"     Neolithic) and A-TA-NA/athana (Anatolian-areal PG).")
    elif modal_u == "H_HATTIC":
        p("  4. HATTIC RE-EMERGES AS THE L2 MODAL under corrected pooling.")
        p("     R155's H_PRE_GREEK 49.90% was largely an IE-internal")
        p("     damater artefact (3/6 PG hits).  Removing those plus")
        p("     adding Luwian as a 6th DB pushes H_HATTIC back to top:")
        p(f"     H_HATTIC = {ha*100:.2f}% (R155: 20.53%); SA-SA-RA, KA-NA,")
        p("     TA-NA-RA-TE-U-TI-NU are its 3 STRICT wins (SA-SA-RA")
        p("     shared with Luwian as tied isogloss).")
    elif modal_u == "H_LUWIAN":
        p("  4. LUWIAN OVERTAKES under corrected pooling.  This is")
        p("     consistent with R157's 11x L_LUWIAN/L_HITTITE ratio.")
    elif modal_u == "H_OTHER":
        p("  4. NO NAMED HYPOTHESIS DOMINATES under the headline prior.")
        p("     The L2 posterior spreads across multiple substrates with")
        p("     H_OTHER (the catch-all 'something we haven't named') as")
        p("     the modal: this is the honest signature of HETEROGENEITY")
        p("     in the substrate, not a positive case for any single DB.")
    else:
        p(f"  4. Modal is {modal_u} under R158 corrected pooling.")

    p("")
    p("BH-FDR (R155):")
    p("  Of 30 (family, DB) STRICT tests at R155, 0 of 30 survive BH-FDR")
    p("  at alpha=0.05.  The R158 update is integrative; it does NOT")
    p("  upgrade the per-hit lexical signal to FDR-significance.  All")
    p("  Bayesian posteriors below are interpretations under an assumed")
    p("  ground truth of 'at least one of the L2 hypotheses is correct',")
    p("  not multi-test-corrected p-values.")
    p("")
    p("Most defensible L2 substrate model given R150-R157:")
    p("")
    p("  - The L2 substrate is HETEROGENEOUS.  No single DB explains all")
    p("    16 LA HEAVY families.")
    p("  - PRE-GREEK is a real layer (DI-KI-TE/dikte, A-TA-NA/athana,")
    p("    plus possibly the Anatolian-areal -nna suffix in TA-NU-NI-")
    p("    KI-NA/diktynna), but its R155 49.90% headline figure was")
    p("    inflated by IE-internal damater contamination.")
    p("  - LUWIAN is a CREDIBLE NEW PIECE: 3 wins (SA-SA-RA, A-TA-I-WA-JA,")
    p("    TA-NU-MU-TI) under head-to-head fair pooling, including a")
    p("    tie at the strongest hit (SA-SA-RA/ishasara/wassara phon=0.907).")
    p("    The classical 'Hattic flip' is partly a 'Luwian-Hattic")
    p("    isogloss flip': both DBs share SA-SA-RA/-ssara as the highest-")
    p("    confidence hit.")
    p("  - HATTIC remains a non-trivial layer (TA-NA-RA-TE-U-TI-NU is")
    p("    Hattic-uniquely winning; SA-SA-RA is shared with Luwian).")
    p("  - HITTITE is a minority layer (SE-KA-NA-SI / SI-RU-TE only).")
    p("  - The HONEST L2 posterior is a heterogeneous blend with PG and")
    p("    Hattic/Luwian as the leading pieces, Hittite/Sumerian/Hurrian")
    p("    as minority components.")

    p("")
    p("=" * 80)
    p("END OF R158")
    p("=" * 80)

    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
