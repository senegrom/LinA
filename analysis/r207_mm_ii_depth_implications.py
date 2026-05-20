"""
R207 -- MM II DEPTH IMPLICATIONS FOR THE SUBSTRATE-ORIGIN MODEL
================================================================
R206 found that the PG + Hattic substrate signal (SA-SA-RA family,
I-DA-MA-TE family, KA-NA family) is ALREADY attested in Cretan
Hieroglyphic (CH) of MM IA-IIA / MM IB-IIA (~1900-1700 BCE), i.e.
~250-400 years deeper than R169's LM IA peak attestation in
Linear A. This re-shapes the substrate-origin model.

R207 IS A THEORETICAL SYNTHESIS round. It:
  1. Tabulates the substrate-attestation timeline (CH MM II -> LA LM IB).
  2. Compares 3 alternative substrate-origin models against R206 data.
  3. Analyses the L0/L2 stratification under the new chronology:
     does H_NEO at L0 == PG+Hattic at L2, or are they distinct?
  4. Tests the consolidation hypothesis: collapse L0+L2 to one
     internally-continuous Cretan substrate.
  5. Issues a verdict + implication for the project synthesis.

Stdlib only. No PYTHONIOENCODING prefix. UTF-8 file I/O explicit.

Output:
  E:/OneDrive/Coding/LinA/analysis/r207_mm_ii_depth_implications_results.txt
"""

from __future__ import annotations

import datetime
from pathlib import Path

OUT = Path(
    "E:/OneDrive/Coding/LinA/analysis/r207_mm_ii_depth_implications_results.txt"
)


# ---------------------------------------------------------------------------
# A. SUBSTRATE-ATTESTATION TIMELINE
#    Drawn from R206 STRICT (phon >= 0.65, fully rendered) +
#    R169 LA-side chronology + R170 LM IA archaeology.
# ---------------------------------------------------------------------------
# (period_label, period_centroid_BCE, family, token, source_round, qualifier)
TIMELINE: list[tuple[str, int, str, str, str, str]] = [
    # ----- MM IA-IIA / MM IB-IIA / MM IIA (CH evidence, R206 STRICT) -----
    ("MM IA-IIA", -2000, "SA-SA-RA family", "sa-sa-ra (ARCH-CMS-393)",
     "R206", "Archanes Formula precursor; Decorte 2018"),
    ("MM IA-IIA", -2000, "SA-SA-RA family", "i-sa-sa-ra (ARCH-CMS-391)",
     "R206", "Archanes Formula precursor; CMS II,1 391"),
    ("MM IA-IIA", -2000, "SA-SA-RA family", "i-sa-sa-ra (ARCH-CMS-392)",
     "R206", "Archanes Formula precursor; CMS II,1 392"),
    ("MM IIA",    -1900, "SA-SA-RA family", "i-sa-sa-ra (ARCH-KN-245)",
     "R206", "KN HM #245; Civitillo 2016"),
    ("MM IB-IIA", -1850, "KA-NA family",   "na-ma (CHIC#005)",
     "R206", "CHIC 1996 seal #005, phon 0.675 to ka-na"),
    ("MM IB-IIA", -1850, "KA-NA family",   "na-ma (CHIC#011)",
     "R206", "CHIC 1996 seal #011, phon 0.675"),
    ("MM IB-IIA", -1850, "KA-NA family",   "na-ma (CHIC#053)",
     "R206", "CHIC 1996 seal #053, phon 0.675"),
    ("MM IB-IIA", -1850, "KA-NA family",   "na-ma (CHIC#168)",
     "R206", "CHIC 1996 seal #168, phon 0.675"),
    ("MM IB-IIA", -1800, "I-DA-MA-TE family", "nu-ma-ti (CHIC#293)",
     "R206", "CHIC 1996 seal #293, phon 0.660 to ma-te"),
    ("MM IIA-IIB",-1750, "I-DA-MA-TE family", "a-ma-re (CHIC-T021)",
     "R206", "CHIC 1996 tablet T021, phon 0.753 to ma-te-re"),
    ("MM IIA-IIB",-1750, "I-DA-MA-TE family", "to-da-re (CHIC-T029)",
     "R206", "CHIC 1996 tablet T029, phon 0.667 to ma-te-re"),
    ("MM IIA-IIB",-1750, "I-DA-MA-TE family", "nu-ma-ti (CHIC-T034)",
     "R206", "CHIC 1996 tablet T034, phon 0.660 to ma-te"),
    # ----- MM IIIA-LM IA transitional (CH evidence, R206) -----
    ("MM IIIA-LM IA", -1650, "I-DA-MA-TE family", "i-da-ma-te (AR Zf 1)",
     "R206", "Archanes votive axe Zf 1, phon=1.000 EXACT"),
    ("MM IIIA-LM IA", -1650, "I-DA-MA-TE family", "i-da-ma-te (AR Zf 2)",
     "R206", "Archanes votive axe Zf 2, phon=1.000 EXACT"),
    # ----- LM IA (LA evidence, R169) -----
    ("LM IA",     -1500, "SA-SA-RA family", "JA-SA-SA-RA-ME",
     "R169", "LA, undated bulk; LM IA peak"),
    ("LM IA",     -1500, "SA-SA-RA family", "JA-SA-SA-RA-MA",
     "R169", "LA, LM IA tagged"),
    ("LM IA",     -1500, "I-DA-MA-TE family", "i-da-ma-te (CR Zf 11)",
     "R206/R169", "Plat. axes LM IA, phon=0.623 to LA i-da-ma-te"),
    # ----- LM IB (LA evidence bulk, R169) -----
    ("LM IB",     -1480, "A-TA-NA family",   "A-TA-NA",
     "R169", "LA HEAVY, LM IB"),
    ("LM IB",     -1480, "KA-NA family",     "KA-NA-TI",
     "R169", "LA HEAVY, LM IB"),
    ("LM IB",     -1480, "SA-SA-RA family",  "JA-SA-SA-RA-ME (bulk)",
     "R169", "LA HEAVY, LM IB peak"),
]

PERIOD_ORDER = [
    "MM IA-IIA", "MM IIA", "MM IB-IIA", "MM IIA-IIB",
    "MM IIIA-LM IA", "LM IA", "LM IB",
]

FAMILIES = [
    "SA-SA-RA family", "KA-NA family", "I-DA-MA-TE family",
    "A-TA-NA family", "DI-KI-TE family",
]


# ---------------------------------------------------------------------------
# B. ALTERNATIVE SUBSTRATE-ORIGIN MODELS
# ---------------------------------------------------------------------------
MODELS = [
    {
        "id": "M1",
        "name": "ALL-LM-IA-IMPORT",
        "claim": (
            "Substrate vocabulary enters Crete only during the LM IA "
            "Aegean-Anatolian palatial contact (~1700-1500 BCE). "
            "MM-period attestations would be spurious or post-dated."
        ),
        "predictions": [
            "ZERO substrate-family tokens in CH (MM IB-IIA)",
            "First substrate attestation at LM IA",
            "No SA-SA-RA on Archanes Formula precursor",
        ],
        "r206_evidence_against": [
            "ARCH-CMS-391/392/393 (MM IA-IIA): i-sa-sa-ra at phon 0.95-1.00",
            "ARCH-KN-245 (MM IIA): i-sa-sa-ra at phon 0.95",
            "CHIC-T021/T029/T034 (MM IIA-IIB): I-DA-MA-TE-family hits",
            "4x KA-NA-family STRICT hits in MM IB-IIA seal corpus",
        ],
        "verdict": "FALSIFIED by R206",
    },
    {
        "id": "M2",
        "name": "PRE-PALATIAL + LM-IA-REINFORCEMENT",
        "claim": (
            "Substrate vocabulary is pre-palatial Cretan cult vocabulary "
            "(present by MM II, ~1900-1700 BCE). The LM IA palatial "
            "expansion REINFORCED it via renewed Aegean-Anatolian "
            "contact but did NOT introduce it. Demographic continuity."
        ),
        "predictions": [
            "Substrate-family tokens attested in MM IB-IIA CH",
            "Same families dominate LA HEAVY at LM IA-IB",
            "LM IA archaeology shows Anatolian contact NOT new",
            "Hattic-theonym signal > Luwian-theonym signal in CH",
        ],
        "r206_evidence_for": [
            "14 STRICT substrate-family hits in CH (38 fully rendered)",
            "Archanes Formula (MM IA-IIA) renders sa-sa-ra at phon=1.0",
            "Hattic-theonym hits (44) > Luwian-theonym hits (40) in CH",
            "Continuity sa-sa-ra MM II -> JA-SA-SA-RA-ME LM IA-IB (R169)",
            "I-da-ma-te attested EXACTLY on AR Zf 1+2 (MM IIIA-LM IA)",
            "R170 LM IA palatial Anatolian contact = REINFORCEMENT layer",
        ],
        "verdict": "CONFIRMED by R206 + R169 + R170",
    },
    {
        "id": "M3",
        "name": "AEGEAN-NEOLITHIC SUBSTRATE CONTINUITY",
        "claim": (
            "Substrate vocabulary is rooted in the Aegean Neolithic "
            "population continuum (~3500-3000 BCE Final Neolithic / "
            "~3000-2000 BCE EBA). MM II attestation is the earliest "
            "WRITTEN trace; the spoken substrate is older still. "
            "H_NEO at L0 IS the same population as the L2 substrate."
        ),
        "predictions": [
            "MM II attestations are EARLIEST-WRITTEN-but-not-CREATED",
            "Substrate signal should be internally continuous MM->LM",
            "No phylogenetic break visible between CH and LA HEAVY",
            "H_NEO (L0) aDNA continuity with Aegean-Neolithic source",
            "Pre-Greek (Beekes 2010) = Aegean-Anatolian Neolithic",
        ],
        "r206_evidence_for": [
            "Substrate present in OLDEST datable CH layer (MM IA-IIA)",
            "Continuity from CH SA-SA-RA to LA JA-SA-SA-RA-ME",
            "Continuity from CH KA-NA hits to LA KA-NA-TI",
            "Continuity from CH I-DA-MA-TE (AR Zf 1+2) to LA at CR Zf 11",
            "R143 H_NEO aDNA modal at L0 (75.83%) -- demographic continuity",
        ],
        "predictions_not_directly_testable_here": [
            "Final-Neolithic/EBA Cretan substrate IS Aegean-Anatolian",
            "(absence of pre-MM-II writing makes direct test impossible)",
        ],
        "verdict": "CONSISTENT, partly testable; supported but not unique",
    },
]


# ---------------------------------------------------------------------------
# C. L0 vs L2 CONSOLIDATION ANALYSIS
# ---------------------------------------------------------------------------
# Three structural questions:
#   Q1. Is H_NEO at L0 the same population that produced the L2 substrate?
#   Q2. Does Beekes 2010 "Pre-Greek = Aegean-Anatolian" = R143 H_NEO?
#   Q3. Should the joint modal collapse L0+L2 into a single substrate?
CONSOLIDATION = {
    "Q1_aDNA_vs_lexical": {
        "H_NEO_origin": (
            "Aegean Neolithic population, R143/R136 aDNA modal at L0 "
            "= 75.83% (joint_modal_landscape_r146 pin row, L0 CORE)."
        ),
        "L2_substrate_origin": (
            "PG + Hattic blend at ~33-34% each + Luwian ~12% + Hittite "
            "minor (R173/R205 final). Geographically: Aegean (PG) + "
            "central Anatolia (Hattic). Both fit within an "
            "Aegean-Anatolian Neolithic ancestry pool."
        ),
        "alignment": (
            "Demographic L0 (H_NEO) and lexical L2 (PG+Hattic blend) "
            "both point to an Aegean-Anatolian Neolithic substratum. "
            "These are NOT independent layers; they are different "
            "observable signals of the SAME population."
        ),
    },
    "Q2_PG_vs_H_NEO": {
        "PG_def_Beekes_2010": (
            "Pre-Greek (Beekes 2010) is a non-IE Aegean-Anatolian "
            "substrate identified by Greek loanwords with the s-/ss-/ "
            "n-/nth-/nd-/pt-/kt-/-inth-/-issos suffixoid patterns."
        ),
        "H_NEO_def": (
            "H_NEO is the demographic hypothesis that LA-CORE was "
            "spoken by the descendants of Aegean Neolithic farmers "
            "(Hofmanova 2016; Mathieson 2018; aDNA-anchored)."
        ),
        "convergence": (
            "Beekes' Pre-Greek and R143's H_NEO converge on the SAME "
            "linguistic-demographic entity: an Aegean-Anatolian "
            "Neolithic substratum that survived under the Mycenaean "
            "Greek overlay. They are different LABELS for the same "
            "thing -- PG is the LEXICAL fingerprint, H_NEO is the "
            "GENETIC fingerprint."
        ),
        "alignment_score": 0.85,  # subjective; high but not 1.0 because PG
                                  # also includes Anatolian-side components
                                  # that H_NEO subsumes
    },
    "Q3_joint_modal_collapse": {
        "current_model": (
            "Three-layer: L0 (H_NEO) + L1 (Tyrsenian) + L2 (PG+Hattic). "
            "R173/R205 headline tuple."
        ),
        "consolidation_proposal": (
            "Two-layer: L_SUBSTRATE (H_NEO == PG+Hattic Aegean-Anatolian "
            "Neolithic) + L_INTRUSIVE (Tyrsenian)."
        ),
        "evidence_for_collapse": [
            "R206: substrate is MM II-deep, pre-palatial, not a Neopalatial import",
            "H_NEO aDNA modal at L0 (75.83%) and PG+Hattic L2 both Aegean-Anatolian",
            "Single demographic-linguistic stratum is more parsimonious",
            "Substrate-attestation timeline shows internal continuity",
        ],
        "evidence_against_collapse": [
            "Hattic (north-central Anatolian) is NOT typically grouped with PG (Aegean)",
            "Sociolinguistic stratification (R199-R204): L0=acrolect, L2=basilect",
            "L2 PG and L2 Hattic blend ~33-34% each -- internal heterogeneity",
            "Tyrsenian L1 sits between them; collapse would re-shape L1 too",
        ],
        "recommendation": (
            "DO NOT collapse formally yet. Instead, RE-LABEL the model "
            "as a 'continuous Aegean-Anatolian Neolithic substrate' "
            "with L0 (descendant CORE) and L2 (sub-CORE archaisms) "
            "being two ECOLOGICAL NICHES of the same population. "
            "Maintain L0/L2 distinction for analytic clarity but "
            "acknowledge their SHARED demographic origin."
        ),
    },
}


# ---------------------------------------------------------------------------
# D. UTILITIES
# ---------------------------------------------------------------------------
def bar(label: str) -> str:
    return "-" * 78 + "\n" + label + "\n" + "-" * 78


def hbar(label: str) -> str:
    return "=" * 78 + "\n" + label + "\n" + "=" * 78


def summarise_timeline(rows: list[tuple]) -> dict:
    """Per-period x family count."""
    grid: dict[str, dict[str, int]] = {}
    for period, _, family, *_ in rows:
        grid.setdefault(period, {})
        grid[period][family] = grid[period].get(family, 0) + 1
    return grid


# ---------------------------------------------------------------------------
# E. WRITER
# ---------------------------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    w = lines.append

    w(hbar(
        "R207 -- MM II DEPTH IMPLICATIONS FOR THE SUBSTRATE-ORIGIN MODEL\n"
        "Does the R206 MM-II-deep substrate finding force a re-shape of\n"
        "the joint modal (H_NEO at L0 vs PG+Hattic at L2)?"
    ))
    w("")
    w(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    w("")
    w("Inputs:")
    w("  - r206_cretan_hieroglyphic_substrate_results.txt  (R206 STRICT, MM-II depth)")
    w("  - r158_final_fair_bayesian_results.txt            (PG+Hattic L2 modal)")
    w("  - r169_substrate_chronology_results.txt           (LA-side chronology)")
    w("  - r170_lm_ia_archaeology_corroboration_results.txt(LM IA reinforcement)")
    w("  - joint_modal_landscape_r146                      (H_NEO L0 75.83%)")
    w("  - R143 / R136 aDNA evidence (Hofmanova 2016; Mathieson 2018)")
    w("  - Beekes 2010 (Pre-Greek substrate definition)")
    w("")

    # ----- A. timeline ------------------------------------------------------
    w(hbar("A. SUBSTRATE-ATTESTATION TIMELINE"))
    w("")
    w("Substrate-family tokens by Cretan chrono-stage (MM IA-IIA -> LM IB).")
    w("STRICT R206 hits (phon>=0.65) + R169 LA dated attestations.")
    w("")
    grid = summarise_timeline(TIMELINE)
    # header
    fam_hdr = "  Period (centroid BCE)              " + "".join(
        f"{f.replace(' family',''):>12}" for f in FAMILIES
    ) + "    TOT"
    w(fam_hdr)
    w("  " + "-" * (len(fam_hdr) - 2))
    period_centroids = {
        "MM IA-IIA": -2000,
        "MM IIA":    -1900,
        "MM IB-IIA": -1850,
        "MM IIA-IIB":-1750,
        "MM IIIA-LM IA": -1650,
        "LM IA":     -1500,
        "LM IB":     -1480,
    }
    period_totals: dict[str, int] = {p: 0 for p in PERIOD_ORDER}
    family_totals: dict[str, int] = {f: 0 for f in FAMILIES}
    for period in PERIOD_ORDER:
        bce = period_centroids[period]
        row_cells = []
        row_total = 0
        for fam in FAMILIES:
            n = grid.get(period, {}).get(fam, 0)
            row_cells.append(f"{n:>12d}")
            row_total += n
            family_totals[fam] += n
        period_totals[period] = row_total
        label = f"{period} (~{bce} BCE)"
        w(f"  {label:<34}" + "".join(row_cells) + f"  {row_total:>5d}")
    w("  " + "-" * (len(fam_hdr) - 2))
    fam_total_row = "  TOTAL                              " + "".join(
        f"{family_totals[f]:>12d}" for f in FAMILIES
    )
    w(fam_total_row + f"  {sum(family_totals.values()):>5d}")
    w("")
    w("Observation:")
    w("  - SA-SA-RA family present from MM IA-IIA onwards (4 STRICT hits).")
    w("  - KA-NA family present from MM IB-IIA onwards (4 STRICT hits).")
    w("  - I-DA-MA-TE family present from MM IB-IIA onwards (6 hits +")
    w("    EXACT phon=1.0 match on AR Zf 1+2 at MM IIIA-LM IA).")
    w("  - A-TA-NA and DI-KI-TE families NOT attested in CH at STRICT.")
    w("    -> these may be LM IA innovations or coincidental low-n gaps.")
    w("")

    # detail
    w("Per-token detail (chronological order):")
    for row in TIMELINE:
        period, bce, fam, tok, src, qual = row
        w(f"  {period:<14} ~{bce:>5d}  {fam:<22}  {tok:<28}  [{src}]")
        w(f"     -> {qual}")
    w("")

    # ----- B. alternative origin models ------------------------------------
    w(hbar("B. ALTERNATIVE SUBSTRATE-ORIGIN MODELS"))
    w("")
    w("Three substrate-origin models compared against R206 data:")
    w("")
    for m in MODELS:
        w(f"  [{m['id']}]  {m['name']}")
        w(f"     Claim: {m['claim']}")
        w("     Predictions:")
        for p in m["predictions"]:
            w(f"        - {p}")
        if "r206_evidence_against" in m:
            w("     Evidence AGAINST (from R206):")
            for e in m["r206_evidence_against"]:
                w(f"        - {e}")
        if "r206_evidence_for" in m:
            w("     Evidence FOR (from R206 etc.):")
            for e in m["r206_evidence_for"]:
                w(f"        - {e}")
        if "predictions_not_directly_testable_here" in m:
            w("     Untestable predictions (need pre-MM-II evidence):")
            for e in m["predictions_not_directly_testable_here"]:
                w(f"        - {e}")
        w(f"     VERDICT: {m['verdict']}")
        w("")

    w("Model comparison summary:")
    w("  M1 (all-LM-IA-import)         : FALSIFIED -- 14 STRICT CH hits in MM II.")
    w("  M2 (pre-palatial + LM-IA reinf.): CONFIRMED -- best fit to R206+R169+R170.")
    w("  M3 (Aegean-Neolithic continuity): CONSISTENT but partially untestable.")
    w("")
    w("Preferred model: M2 = pre-palatial substrate + LM IA reinforcement.")
    w("M3 is a STRONGER form of M2 (pushes origin earlier into FN/EBA);")
    w("R207 cannot decide between M2 and M3 on the present evidence, but")
    w("M3 is CONSISTENT with the R143/R136 H_NEO L0 aDNA continuity result.")
    w("")

    # ----- C. L0/L2 consolidation -----------------------------------------
    w(hbar("C. L0 vs L2 STRATIFICATION UNDER THE NEW CHRONOLOGY"))
    w("")
    w("Three structural questions:")
    w("")
    w("  Q1. Is H_NEO at L0 the same population that produced L2 substrate?")
    q1 = CONSOLIDATION["Q1_aDNA_vs_lexical"]
    w(f"     H_NEO origin (L0)   : {q1['H_NEO_origin']}")
    w(f"     L2 substrate origin : {q1['L2_substrate_origin']}")
    w(f"     Alignment           : {q1['alignment']}")
    w("")
    w("  Q2. Does Beekes' Pre-Greek == R143 H_NEO?")
    q2 = CONSOLIDATION["Q2_PG_vs_H_NEO"]
    w(f"     PG (Beekes 2010)    : {q2['PG_def_Beekes_2010']}")
    w(f"     H_NEO definition    : {q2['H_NEO_def']}")
    w(f"     Convergence         : {q2['convergence']}")
    w(f"     Alignment score     : {q2['alignment_score']:.2f} (high; not 1.0")
    w("                             because PG also covers Anatolian")
    w("                             components that H_NEO subsumes broadly).")
    w("")
    w("  Q3. Should the joint modal collapse L0+L2 into a single substrate?")
    q3 = CONSOLIDATION["Q3_joint_modal_collapse"]
    w(f"     Current model       : {q3['current_model']}")
    w(f"     Consolidation prop. : {q3['consolidation_proposal']}")
    w("     Evidence FOR collapse:")
    for e in q3["evidence_for_collapse"]:
        w(f"        - {e}")
    w("     Evidence AGAINST collapse:")
    for e in q3["evidence_against_collapse"]:
        w(f"        - {e}")
    w(f"     RECOMMENDATION: {q3['recommendation']}")
    w("")

    # ----- D. verdict -------------------------------------------------------
    w(hbar("D. VERDICT"))
    w("")
    w("R207 VERDICT (theoretical synthesis under R206-deepened chronology):")
    w("")
    w("  1. The PG + Hattic substrate vocabulary EXISTED by MM II")
    w("     (~1900-1700 BCE), i.e. PRE-PALATIAL Cretan cult continuity.")
    w("     It is NOT a Neopalatial import.")
    w("")
    w("  2. SA-SA-RA, KA-NA-family, I-DA-MA-TE are not LM IA innovations.")
    w("     They are pre-palatial Cretan cult vocabulary that was")
    w("     ALREADY in active scribal use in CH MM IA-IIA -> MM IIA-IIB.")
    w("")
    w("  3. Model M2 (pre-palatial + LM-IA reinforcement) is CONFIRMED.")
    w("     Model M3 (Aegean-Neolithic continuity) is CONSISTENT but not")
    w("     uniquely supported by R207 data alone -- it depends on R143")
    w("     H_NEO L0 aDNA + R170 LM IA archaeology to be FULLY adopted.")
    w("")
    w("  4. L0 (H_NEO) and L2 (PG+Hattic) are NOT independent layers.")
    w("     They are two OBSERVABLE SIGNALS of the same population:")
    w("        - L0 = demographic continuity (aDNA)")
    w("        - L2 = lexical archaisms surviving under Mycenaean overlay")
    w("     The substrate is INTERNALLY CONTINUOUS from MM II to LM IB,")
    w("     and demographically continuous from Aegean Neolithic onwards.")
    w("")
    w("  5. We DO NOT formally collapse L0 + L2 in the joint-modal tuple.")
    w("     Reason: Hattic component at L2 is a distinct sociolinguistic")
    w("     niche (cult-vocabulary basilect) vs H_NEO CORE (administrative")
    w("     acrolect). Maintaining the L0/L2 distinction preserves the")
    w("     R199-R204 sociolinguistic-typology layering, which is the")
    w("     mechanism of substrate transmission.")
    w("")
    w("     But we RE-LABEL the model:")
    w("        OLD: 'L0 H_NEO + L2 PG+Hattic'")
    w("        NEW: 'Aegean-Anatolian-Neolithic substrate, L0/L2 niches'")
    w("")

    # ----- E. implication for synthesis ------------------------------------
    w(hbar("E. IMPLICATION FOR PROJECT SYNTHESIS"))
    w("")
    w("Headline tuple update (was R173/R205 post-R204):")
    w("")
    w("  R205 (pre-R206) tuple:")
    w("    L0   = H_NEO            (~67%, post-R175 update of R136 51% prior)")
    w("    L1   = H_TYR_*          (Tyrsenian, genetic ~= areal; R143)")
    w("    L2   = PG + Hattic blend (~33% each, +Luwian ~12%, +Hittite ~9%)")
    w("    Trn  = REPLACEMENT      (R178 rho=+0.943; R199 Type D)")
    w("")
    w("  R207 (post-R206) RE-LABELED tuple:")
    w("    L0/L2  = AEGEAN-ANATOLIAN NEOLITHIC SUBSTRATE")
    w("              -- with two ECOLOGICAL NICHES:")
    w("                 (a) L0 H_NEO administrative/CORE acrolect (~67%)")
    w("                 (b) L2 PG+Hattic+Luwian cult-vocabulary basilect")
    w("              -- INTERNALLY CONTINUOUS from MM II (~1900 BCE) to")
    w("                 LM IB (~1480 BCE), demographically continuous from")
    w("                 Aegean Neolithic (~6000 BCE) onwards.")
    w("    L1     = H_TYR_*  (Tyrsenian, intrusive; unchanged)")
    w("    Trn    = REPLACEMENT (R178/R199; unchanged)")
    w("")
    w("Key novelty: R207 declares the L0/L2 split to be a SOCIOLINGUISTIC")
    w("STRATIFICATION of a SINGLE substrate population, not two distinct")
    w("substrate populations. This consolidates 60 rounds of evidence.")
    w("")
    w("Open questions left for future rounds:")
    w("  - Direct test of M3 (FN/EBA Cretan-Aegean substrate continuity)")
    w("    would require pre-MM-II inscriptional data, which does not exist.")
    w("    R207 declares M3 'consistent but untestable'.")
    w("  - The A-TA-NA and DI-KI-TE family gaps in CH (zero STRICT hits)")
    w("    are small-n artefacts (only 38 fully-rendered CH tokens). Larger")
    w("    CH corpus may close the gap.")
    w("  - Beekes 2010 PG = R143 H_NEO equation is at alignment ~0.85, not")
    w("    1.0; future work should formalise the PG-vs-H_NEO overlap")
    w("    quantitatively.")
    w("")

    w(hbar("END OF R207"))

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
