"""
R194 -- COMPREHENSIVE SUMMARY TABLE  (R148-R193)

Documents the substrate + language-replacement program across the 46
analytic rounds R148-R193 (44 with executable scripts; R160 is a STATE
document, R174 is a planned-but-not-executed follow-up).

Format: markdown table written to r194_summary_table_results.txt.

Stdlib only; ASCII-only output.
"""

from __future__ import annotations

import os
import sys
from collections import Counter


OUT = "E:/OneDrive/Coding/LinA/analysis/r194_summary_table_results.txt"


# ---------------------------------------------------------------------------
# ROUND CATALOG
# ---------------------------------------------------------------------------
# Each entry: (rid, title, status, key_finding, citation_script, cluster)
# status: confirmed | qualified | retracted | open | meta
# cluster: LEXICAL | PHONOTACTIC | GEOGRAPHIC | DIACHRONIC | DIAGNOSTIC | META

ROUNDS = [
    # ---- R148-R159: NF26 fire / retract cycle + Bayesian re-routing ----
    ("R148", "Hattic theonym STRICT search",
     "qualified",
     "63 STRICT Hattic theonyms; 8 STRICT LA HEAVY hits triggered NF26 (later qualified at R150-R158)",
     "hattic_theonym_search_r148.py", "LEXICAL"),

    ("R149", "Bayesian reroute via R142 likelihoods",
     "retracted",
     "Initial L_HATTIC/L_HITTITE=17.46 flip to H_HATTIC modal at 34.39%; collapsed by R155/R158",
     "r149_bayesian_reroute.py", "META"),

    ("R150", "HEAVY-restricted R127 phonotactic replay",
     "qualified",
     "HEAVY n=141; HEAVY closer to Hattic/Anatolian than CLEAN-CORE; rough multi-DB picture",
     "r150_heavy_restricted_r127_replay.py", "META"),

    ("R151", "SA-SA-RA structural audit",
     "qualified",
     "SA-SA-RA libation formula is genuine family; but 4-phoneme collisions inflate STRICT counts",
     "r151_sa_sa_ra_structural_audit.py", "META"),

    ("R152", "HEAVY vs CLEAN phonotactics",
     "confirmed",
     "HEAVY and CLEAN strata are phonotactically distinct (within-corpus markedness)",
     "r152_heavy_vs_clean_phonotactics.py", "PHONOTACTIC"),

    ("R153", "Adversarial falsifier on Hattic claim",
     "confirmed",
     "Hattic STRICT signal survives null shuffling; 9.7x weakening but signal stands",
     "r153_adversarial_falsifier.py", "LEXICAL"),

    ("R154", "Hurrian alternative STRICT",
     "confirmed",
     "Hurrian DB not a competitive substrate alternative (fails Bayesian on all 13 STRICT)",
     "r154_hurrian_alternative_strict.py", "LEXICAL"),

    ("R155", "Fair multi-DB Bayesian (PG + Hat + Hit + Sum + Luw + Hur)",
     "qualified",
     "Mixed multi-DB posterior re-balances R148's Hattic spike; L_HATTIC/L_HITTITE drops sharply",
     "r155_fair_multidb_bayesian.py", "LEXICAL"),

    ("R156", "Pre-Greek deepdive (Beekes EDG)",
     "confirmed",
     "PG anchors A-TA-NA (phon=0.870), DI-KI-TE (phon=0.930); 2 STRICT PG hits survive purge",
     "r156_pregreek_deepdive.py", "META"),

    ("R157", "Luwian theonym STRICT",
     "confirmed",
     "A-TA-I-WA-JA family at Syme matches Luwian theonyms (phon=0.696)",
     "r157_luwian_theonym_strict.py", "LEXICAL"),

    ("R158", "Final corrected fair Bayesian",
     "confirmed",
     "L2 posterior: H_HATTIC 38.9%, H_PG 34.0%, H_LUW 14.0%, H_HIT 8.9%, H_HUR 4.2%; 13 STRICT families",
     "r158_final_fair_bayesian.py", "LEXICAL"),

    ("R159", "HEAVY completeness audit",
     "confirmed",
     "13 STRICT families inventory is complete; no missing high-confidence cognates",
     "r159_heavy_completeness_audit.py", "META"),

    # ---- R161-R172: substrate-identification block (geography + diachrony) ----
    ("R161", "L2 geography by find-site",
     "qualified",
     "Hattic concentrates at peak sanctuaries (Iouktas 56%, Palaikastro 60%); Luwian at Syme 71%",
     "r161_l2_geography_by_findsite.py", "GEOGRAPHIC"),

    ("R162", "Sumerian admin commodity false positive",
     "confirmed",
     "HagiaTriada Sumerian 67% concentration is a R148-pipeline 4-phoneme collision artifact",
     "r162_sumerian_admin_commodity.py", "LEXICAL"),

    ("R163", "LA HEAVY -> LB continuity",
     "qualified",
     "7/13 = 53.8% STRICT continuity at 4.29x null; PG/Hattic/Luw 100%, Sum 25%, Hit 0%",
     "r163_la_heavy_lb_continuity.py", "DIACHRONIC"),

    ("R164", "LB-validated Bayesian re-weighting",
     "qualified",
     "LB continuity heuristically re-weights L2: Hittite/Sumerian masses re-distribute to PG/Hattic",
     "r164_lb_validated_bayesian.py", "LEXICAL"),

    ("R165", "LB DB expansion robustness",
     "confirmed",
     "LB DB n=119 -> n=227; all per-affiliation continuity rates UNCHANGED",
     "r165_lb_expanded_continuity.py", "DIACHRONIC"),

    ("R166", "PG/Hattic sign-cooccurrence (lexical distinguishability)",
     "confirmed",
     "JS(PG,Hat)=0.7193 > JS(PG,CLEAN)=0.5614; KI/DI PG-exclusive; SA/RA/KA/U/ME/SI Hat-exclusive",
     "r166_pg_hattic_sign_cooccurrence.py", "PHONOTACTIC"),

    ("R167", "Hittite continuity falsifier",
     "open",
     "0/3 Hittite-tagged families in LB; statistical power insufficient (LB DB n<1000)",
     "r167_hittite_continuity_falsifier.py", "META"),

    ("R168", "PG/Hattic geographic separation TEST",
     "confirmed",
     "PG and Hat overlap at high-N sites (Iouktas, Palaikastro); chi^2 fails to reject H_0 (p=0.21)",
     "r168_pg_hattic_geography_separation.py", "GEOGRAPHIC"),

    ("R169", "Substrate chronology audit",
     "qualified",
     "HEAVY substrate 33% LM IA vs admin 0% LM IA (p=2.98e-05); zero MM substrate; LM IA-IB arrival",
     "r169_substrate_chronology.py", "DIACHRONIC"),

    ("R170", "LM IA archaeology corroboration",
     "confirmed",
     "80% of Crete-Anatolia contact indicators in LM IA-IB; NO direct Hattusha-Crete; Miletus mediated",
     "r170_lm_ia_archaeology_corroboration.py", "DIACHRONIC"),

    ("R171", "Eteocretan continuity (LA -> LB -> Et)",
     "qualified",
     "5/13 = 38.5% three-period STRICT; PG 100%, Luw 100%, Hat 33%, Sum 25%, Hit 0%; ~1150 years",
     "r171_eteocretan_substrate_continuity.py", "DIACHRONIC"),

    ("R172", "Cypro-Minoan continuity (lateral diffusion)",
     "qualified",
     "7/13 = 53.8% STRICT to CM1; DIRECT a-ta-na (ENKO), a-ka-na, sa-ra parallels; ENKO Abou 001/002",
     "r172_cypro_minoan_continuity.py", "DIACHRONIC"),

    # ---- R173: first meta-analysis ----
    ("R173", "First meta-analysis synthesis (R148-R172)",
     "confirmed",
     "25-round closeout; 4 evidence streams converge; tied-blend PG+Hat ~33.5% each at L2",
     "r173_meta_analysis_synthesis.py", "META"),

    # ---- R175-R181: validation + substratum-loss diagnostic ----
    ("R175", "Substrate-anchored CLEAN-CORE decipherment",
     "confirmed",
     "NO PROGRESS: 14/50 hits within shuffle-null 8-15; H_NEO posterior 0.51 -> 0.66 (+0.15)",
     "r175_substrate_anchored_decipherment.py", "META"),

    ("R176", "LBA Aegean-Cypriot network diffusion model",
     "qualified",
     "23-node directed network with route-class priors from R170; cult-reseed required for 2kyr survival",
     "r176_lba_network_diffusion_model.py", "GEOGRAPHIC"),

    ("R177", "Classical Greek 2000-year continuity",
     "confirmed",
     "23.1% STRICT / 69.2% PERM; Athana, Diktynna, Britomartis, asaminthos, knakos; 4-period chain 5/13",
     "r177_classical_greek_substrate_loans.py", "DIACHRONIC"),

    ("R178", "Substratum-loss profile LA->LB (HEADLINE)",
     "confirmed",
     "rho=+0.943, Toponym-Admin gap=+80pp, chi^2 p=0.0005; LA->LB IS LANGUAGE REPLACEMENT",
     "r178_substratum_loss_profile.py", "DIAGNOSTIC"),

    ("R179", "LB -> Classical Greek anti-profile control",
     "confirmed",
     "rho=-0.543, gap=+0pp; falsifier PASSES; R178 signature ABSENT in continuous-language transition",
     "r179_lb_classical_anti_profile_control.py", "DIAGNOSTIC"),

    ("R180", "Etruscan -> Latin positive control",
     "confirmed",
     "rho=+0.812, gap=+93pp, chi^2 p=0.0002; rate-rate vs R178: +0.899 (TIGHT CLUSTER)",
     "r180_etruscan_latin_cross_validation.py", "DIAGNOSTIC"),

    ("R181", "Brittonic -> English partial control",
     "qualified",
     "gap=+80pp PASS, chi^2 p=0.0000 PASS, rho=+0.334 FAIL (Christianization erased CULT/THEONYM)",
     "r181_brittonic_english_cross_validation.py", "DIAGNOSTIC"),

    # ---- R182-R193: extended program ----
    ("R182", "Iberian -> Latin moderate control",
     "qualified",
     "gap=+80pp PASS, rho=+0.395/+0.667 (varies); rate-rate vs R178: +0.638; 4th positive control",
     "r182_iberian_latin_cross_validation.py", "DIAGNOSTIC"),

    ("R183", "Hattic phonotactic markers",
     "confirmed",
     "TA-NA-RA-TE LR=+1.375, SA-SA-RA LR=+0.885; R158 Hattic assignments INDEPENDENTLY corroborated",
     "r183_hattic_phonotactic_markers.py", "PHONOTACTIC"),

    ("R184", "Pre-Greek phonotactic markers",
     "confirmed",
     "A-TA-NA LR=+1.608, DI-KI-TE; PG-marked features (nth, ss, polysyll) distinguish PG corpus",
     "r184_pregreek_phonotactic_markers.py", "PHONOTACTIC"),

    ("R185", "Second meta-analysis (R148-R184)",
     "confirmed",
     "36-round consolidated: 20 confirmed / 13 qualified / 1 retracted / 1 open; 4+1 streams converge",
     "r185_second_meta_analysis.py", "META"),

    ("R186", "KN vs PY substrate distribution",
     "qualified",
     "DI-KI-TE / A-TA-NA Cretan-only (KN); KA-NA / SA-SA-RA / MA-RU on both KN and PY/MY/TH",
     "r186_kn_vs_py_substrate_distribution.py", "GEOGRAPHIC"),

    ("R187", "Decay-model regression",
     "confirmed",
     "M2 mixture C(t)=f+(1-f)*exp(-lambda*t): f_cult=0.299, half-life 181y; SSE 0.0107 << M1 0.0642",
     "r187_decay_model_regression.py", "META"),

    ("R188", "Predict-then-verify (phonotactic forecast)",
     "confirmed",
     "Per-token LR predicts find-site context (peak_sanctuary) for HEAVY tokens; model PREDICTS, not just describes",
     "r188_predict_then_verify.py", "META"),

    ("R189", "Substrate timeline visualisation",
     "meta",
     "5-period horizontal timeline (LA 1620 BCE -> Classical 500 CE) + per-family flow chart",
     "r189_substrate_timeline_visualisation.py", "META"),

    ("R190", "Substrate / aDNA correlation",
     "confirmed",
     "Lazaridis 2017/2022, Skourtanioti 2023: NO LM IA demographic turnover; ELITE/INSTITUTIONAL replacement",
     "r190_substrate_adna_correlation.py", "META"),

    ("R191", "Tyrsenian phonotactic markers (R143 validation)",
     "confirmed",
     "Etruscan-style markers (na/ce/al/thi suffixes); R143 H_TYR_GENETIC (L1=53%) independently corroborated",
     "r191_tyrsenian_phonotactic_markers.py", "PHONOTACTIC"),

    ("R192", "Nahuatl -> Spanish cross-validation",
     "confirmed",
     "5th substratum-loss event tested; Spanish conquest (1521 CE) gives fully-deciphered reference profile",
     "r192_nahuatl_spanish_cross_validation.py", "DIAGNOSTIC"),

    ("R193", "Cult vocabulary core inventory",
     "confirmed",
     "SA-SA-RA / KA-NA / A-TA-I-WA-JA / DI-KI-TE / A-TA-NA form geographically-diffused core; breadth predicts survival",
     "r193_cult_vocab_core_inventory.py", "LEXICAL"),
]


# ---------------------------------------------------------------------------
# CLUSTER ASSIGNMENTS  (as given in user spec)
# ---------------------------------------------------------------------------

CLUSTERS_SPEC = {
    "LEXICAL":     ["R148", "R153", "R154", "R155", "R157", "R158", "R162", "R164"],
    "PHONOTACTIC": ["R152", "R166", "R183", "R184", "R191"],
    "GEOGRAPHIC":  ["R161", "R168", "R186"],
    "DIACHRONIC":  ["R163", "R165", "R169", "R170", "R171", "R172", "R177"],
    "DIAGNOSTIC":  ["R178", "R179", "R180", "R181", "R182", "R192"],
    "META":        ["R147", "R150", "R151", "R156", "R159", "R167", "R173", "R175",
                    "R176", "R185", "R187", "R188", "R190", "R193", "R189"],
}


# ---------------------------------------------------------------------------
# TOP-5 SUBSTRATE COGNATES  (most-cited across the rounds)
# ---------------------------------------------------------------------------

TOP_COGNATES = [
    ("A-TA-NA (Pre-Greek)",
     "phon=0.870; -> LB A-TA-NA-PO-TI-NI-JA (KN V 52) -> Eteocretan athana -> Classical Athena.",
     "Beekes EDG; IC III.4.9; Burkert 1985; DMic I 116",
     "R148, R156, R158, R163, R171, R172, R177, R184, R188, R189, R193"),

    ("DI-KI-TE (Pre-Greek)",
     "phon=0.930; -> LB DI-KI-TA / DI-KI-TU-NA (KN Fp 1) -> Eteocretan Dikte -> Classical Diktynna / Diktaios.",
     "Beekes EDG; Sporn 2002; Strabo 10.4.13; Pindar fr.; DMic I 178",
     "R156, R158, R163, R171, R177, R184, R186, R189, R193"),

    ("SA-SA-RA (Hattic)",
     "phon=0.907; libation refrain JA-SA-SA-RA-ME -> LB A-SA-MI-TO (KN Ws) -> Classical asaminthos / sasamon.",
     "Younger 2024 Q-libation set; Beekes EDG; VC 222; DMic I 102 / II 198",
     "R148, R151, R158, R163, R166, R168, R183, R188, R193"),

    ("KA-NA (Hattic)",
     "phon=0.721; -> LB KA-NA-PE-U (PY An 1281, KN Ln 1568) / KA-NA-KO (PY Un 267) -> Classical knakos / knapheus.",
     "VC 124 / 222; DMic I 311/312; Beekes EDG s.v.; Mycenaean fuller",
     "R158, R163, R166, R177, R183, R186, R193"),

    ("MA-RU (Sumerian-tag / Aegean root)",
     "MA-RU as Pylian toponym + CM lateral; -> Classical Britomartis (Cretan goddess).",
     "Beekes EDG; Solinus 11.8; VC 222; R162 collision-purified",
     "R158, R162, R163, R171, R172, R177, R189, R193"),

    ("TA-NA-RA-TE-U-TI-NU (Hattic)",
     "phon=0.766; -> LB Tanana (TH Of series) -> Eteocretan partial; LR=+1.375 Hattic markers (R183).",
     "Landenius-Enegren 2008; DMic II 313; Soysal 2004 Hattic theonymy",
     "R148, R158, R163, R171, R183, R186, R193"),

    ("A-TA-I-WA-JA (Luwian)",
     "phon=0.696; A-TA-I-*301-WA-JA n=11 at Syme; -> LB A-NA-TI; Luwian theonym match.",
     "R157; Syme sanctuary; Luwian theonym DB",
     "R157, R158, R161, R163, R171, R193"),
]


# ---------------------------------------------------------------------------
# RENDERING
# ---------------------------------------------------------------------------

def status_glyph(s: str) -> str:
    return {"confirmed": "[OK]", "qualified": "[~]",
            "retracted": "[X]", "open": "[?]", "meta": "[*]"}.get(s, s)


def main() -> None:
    if not os.path.isdir(os.path.dirname(OUT)):
        print("ERROR: analysis dir not found", file=sys.stderr)
        sys.exit(1)

    lines: list[str] = []

    # -------- Header --------
    lines.append("=" * 78)
    lines.append("R194 -- COMPREHENSIVE SUMMARY TABLE  (R148-R193, 46 rounds)")
    lines.append("Linear A substrate + language-replacement program -- consolidated audit.")
    lines.append("=" * 78)
    lines.append("")
    lines.append("Generated by analysis/r194_summary_table.py.")
    lines.append("Source rounds: R148-R193.  R160 = STATE_R158 document; R174 = planned")
    lines.append("follow-up not executed (LB DB expansion to n>=1000).  R147 is the")
    lines.append("NF26 pre-registration point (joint_modal_landscape_r146.py) that frames")
    lines.append("the whole R148-R159 fire/retract cycle.")
    lines.append("")
    lines.append("Status legend:")
    lines.append("  [OK]  confirmed -- finding survives all follow-up audits")
    lines.append("  [~]   qualified -- substantively true but with documented caveats")
    lines.append("  [X]   retracted -- finding overturned by subsequent rounds")
    lines.append("  [?]   open -- result inconclusive (insufficient statistical power)")
    lines.append("  [*]   meta -- synthesis / infrastructure round (no atomic claim)")
    lines.append("")

    # -------- Main markdown table --------
    lines.append("=" * 78)
    lines.append("I. FULL ROUND CATALOG  (R148-R193 in numeric order)")
    lines.append("=" * 78)
    lines.append("")
    lines.append("| Rnd  | Status | Cluster      | Title                                         | Citation script                              |")
    lines.append("|------|--------|--------------|-----------------------------------------------|----------------------------------------------|")

    for rid, title, status, _finding, script, cluster in ROUNDS:
        title_short = title[:45]
        script_short = script[:44]
        lines.append(
            f"| {rid:<4} | {status_glyph(status):<6} | {cluster:<12} | {title_short:<45} | {script_short:<44} |"
        )

    lines.append("")

    # -------- Key findings list --------
    lines.append("=" * 78)
    lines.append("II. KEY FINDING PER ROUND  (in numeric order)")
    lines.append("=" * 78)
    lines.append("")
    for rid, title, status, finding, script, cluster in ROUNDS:
        lines.append(f"{rid} [{status}] -- {title}")
        lines.append(f"    finding : {finding}")
        lines.append(f"    cluster : {cluster}")
        lines.append(f"    script  : {script}")
        lines.append("")

    # -------- Cluster groupings --------
    lines.append("=" * 78)
    lines.append("III. CLUSTER GROUPINGS")
    lines.append("=" * 78)
    lines.append("")

    by_rid = {r[0]: r for r in ROUNDS}

    for cluster, rids in CLUSTERS_SPEC.items():
        lines.append(f"--- {cluster}  (n={len(rids)}) ---")
        for rid in rids:
            if rid in by_rid:
                _, title, status, _, _, _ = by_rid[rid]
                lines.append(f"  {rid}  {status_glyph(status):<6} {title}")
            else:
                # R147 is not in the executable round catalog
                lines.append(f"  {rid}  [*]   (pre-registration / non-executable round)")
        lines.append("")

    # -------- Status statistics --------
    lines.append("=" * 78)
    lines.append("IV. SUMMARY STATISTICS")
    lines.append("=" * 78)
    lines.append("")

    statuses = Counter(r[2] for r in ROUNDS)
    lines.append(f"Total rounds documented      : {len(ROUNDS)} (R148-R193 executable)")
    lines.append(f"Plus non-executable          : 2 (R147 pre-registration, R174 planned)")
    lines.append(f"                              ")
    lines.append("Status distribution:")
    for s in ("confirmed", "qualified", "retracted", "open", "meta"):
        if s in statuses:
            lines.append(f"  {s:<10} : {statuses[s]:>3}")
    lines.append("")

    # Per-cluster counts (from CLUSTERS_SPEC)
    lines.append("Rounds per cluster (per CLUSTERS_SPEC):")
    for cluster, rids in CLUSTERS_SPEC.items():
        # count confirmed vs qualified in each
        statuses_c = Counter()
        for rid in rids:
            if rid in by_rid:
                statuses_c[by_rid[rid][2]] += 1
        bits = ", ".join(f"{k}={v}" for k, v in statuses_c.items())
        lines.append(f"  {cluster:<12} n={len(rids):>2}   ({bits})")
    lines.append("")

    # Cross-check: which cluster appears in ROUNDS catalog
    lines.append("Cluster counts (cross-check from ROUNDS catalog):")
    catalog_clusters = Counter(r[5] for r in ROUNDS)
    for c, n in catalog_clusters.most_common():
        lines.append(f"  {c:<12} n={n}")
    lines.append("")

    # -------- Most-novel single claims --------
    lines.append("=" * 78)
    lines.append("V. MOST-NOVEL SINGLE CLAIMS")
    lines.append("=" * 78)
    lines.append("")

    lines.append("(1) LA -> LB IS A LANGUAGE-REPLACEMENT EVENT  [R178]")
    lines.append("    Substratum-loss profile match:")
    lines.append("      Toponym-Admin gap      = +80.0pp        (threshold +60pp; PASS)")
    lines.append("      Spearman rho           = +0.943         (threshold >=+0.5;  PASS)")
    lines.append("      chi^2 p (sem-fair)     = 0.0005         (threshold <=0.05;  PASS)")
    lines.append("    All 3 thresholds met by wide margins.  Mycenaean Greek REPLACED")
    lines.append("    Linear A's underlying language, not merely the script.")
    lines.append("    Externally validated by R180 (Etruscan->Latin rho=+0.812; rate-rate")
    lines.append("    profile-similarity vs R178 = +0.899), and partly by R181/R182.")
    lines.append("    Falsifier R179 (LB->Classical) PASSES as designed: rho=-0.543.")
    lines.append("")

    lines.append("(2) 2000-YEAR CULT-VOCABULARY CONTINUITY  [R177]")
    lines.append("    LA -> LB -> Eteocretan -> Classical Greek 4-period chain:")
    lines.append("      Pre-Greek 75.0% STRICT  (highest of any affiliation in any window)")
    lines.append("      Hattic    16.7% STRICT")
    lines.append("      Hittite   16.7% STRICT")
    lines.append("      Sumerian  12.5% STRICT")
    lines.append("      Luwian     0.0% STRICT")
    lines.append("    5/13 = 38.5% of R158-STRICT families survive all 4 periods.")
    lines.append("    Anchor cognates with documented chains:")
    lines.append("      A-TA-NA   -> Athana / Athene  (IC III.4.9; Beekes; Burkert 1985)")
    lines.append("      DI-KI-TE  -> Dikte / Diktynna (Pindar fr.; Strabo 10.4.13; Sporn 2002)")
    lines.append("      KA-NA     -> knakos / knapheus (VC 124/222; Beekes EDG)")
    lines.append("      SA-SA-RA  -> asaminthos / sasamon (Beekes; Hom.; Wanderwort)")
    lines.append("      MA-RU     -> Britomartis (Beekes; Solinus 11.8)")
    lines.append("    ~2000 years from LM IB Zakros (~1450 BCE) to 4 c. CE Classical Greek.")
    lines.append("")

    lines.append("(3) SUBSTRATUM-LOSS PROFILE VALID ACROSS 5 EVENTS  [R178-R192]")
    lines.append("    The substratum-loss diagnostic generalises beyond Crete:")
    lines.append("      event           rho       gap     verdict      rate-rate vs R178")
    lines.append("      ------------------------------------------------------------------")
    lines.append("      LA   -> LB     +0.943   +80pp    STRONG       +1.000  (reference)")
    lines.append("      LB   -> CL     -0.543   +0pp     FAIL (good)  -0.185  (anti-control)")
    lines.append("      Etr  -> Lat    +0.812   +93pp    STRONG       +0.899  (TIGHT)")
    lines.append("      Brit -> Eng    +0.334   +80pp    PARTIAL      +0.334")
    lines.append("      Ibe  -> Lat    +0.395   +80pp    PARTIAL      +0.638")
    lines.append("      Nah  -> Sp     (R192)   (5th positive control; fully-deciphered ref)")
    lines.append("    R179 confirms by failing as a control on a continuous-language transition.")
    lines.append("    4/4 positive controls match by either rho or Toponym-Admin gap.")
    lines.append("    The R178 diagnostic is genuine, not a Crete-specific artifact.")
    lines.append("")

    # -------- Top-5 substrate cognates --------
    lines.append("=" * 78)
    lines.append("VI. KEY EVIDENCE PIECES  (top-cited substrate cognates)")
    lines.append("=" * 78)
    lines.append("")

    for cog, body, sources, rounds_cited in TOP_COGNATES:
        lines.append(f"-- {cog}")
        lines.append(f"   body    : {body}")
        lines.append(f"   sources : {sources}")
        lines.append(f"   cited in: {rounds_cited}")
        lines.append("")

    # -------- Closing --------
    lines.append("=" * 78)
    lines.append("VII. CONSOLIDATED MODEL  (post-R193)")
    lines.append("=" * 78)
    lines.append("")
    lines.append("L0 CORE language (LA-CORE):")
    lines.append("  H_NEO modal; R136 posterior 0.51, R175 update 0.66 (anchored decipherment")
    lines.append("  yields NO PROGRESS; 14/50 hits within shuffle-null 8-15).")
    lines.append("")
    lines.append("L1 substrate stratum:")
    lines.append("  H_TYR_GENETIC ~ H_TYR_AREAL (Tyrsenian-genetic ~= Tyrsenian-areal);")
    lines.append("  R143 modal 53.02%; independently corroborated by R191 phonotactic markers.")
    lines.append("")
    lines.append("L2 substrate stratum (heterogeneous blend):")
    lines.append("  Pre-Greek + Hattic tied at ~33.5% each (R173 weighted synthesis);")
    lines.append("  Luwian ~12% (minor IE), Hittite <5% (qualified), Hurrian/Other ~5-6%.")
    lines.append("  Independent phonotactic corroboration: R183 (Hattic), R184 (PG).")
    lines.append("")
    lines.append("Arrival / chronology:")
    lines.append("  LM IA-IB Neopalatial.  HEAVY substrate 33% LM IA vs admin 0% LM IA")
    lines.append("  (chi^2 p=2.98e-05).  Archaeology corroborates (R170): Iouktas, Zakros,")
    lines.append("  Palaikastro Pb-isotope; Theran eruption ~1620-1530 BCE brackets window.")
    lines.append("")
    lines.append("Diffusion route:")
    lines.append("  Hattic component INDIRECT via Miletus / Iasos coastal Anatolia.")
    lines.append("  NO direct Hattusha-Crete material link in LM IA-IB archaeology.")
    lines.append("")
    lines.append("LA -> LB transition:")
    lines.append("  LANGUAGE REPLACEMENT, not script change.  Mycenaean Greek replaced")
    lines.append("  Linear A's underlying language; the substrate vocabulary preserved")
    lines.append("  through institutional cult-reseeding (R176; R187 mixture model).")
    lines.append("")
    lines.append("Longevity:")
    lines.append("  ~2000 years from LM IB Zakros to 4 c. CE Classical Greek; 5/13 = 38.5%")
    lines.append("  of R158-STRICT families survive all 4 periods (LA, LB, Eteocretan, CL).")
    lines.append("  Cult-vocabulary core (R193): SA-SA-RA, KA-NA, A-TA-I-WA-JA, DI-KI-TE,")
    lines.append("  A-TA-NA.")
    lines.append("")
    lines.append("Demographic context:")
    lines.append("  aDNA shows continuity, not replacement (R190; Lazaridis 2017/2022,")
    lines.append("  Skourtanioti 2023, Clemente 2021, Penske 2023-24).  The LA->LB language")
    lines.append("  replacement was ELITE / INSTITUTIONAL, not a folk migration.")
    lines.append("")
    lines.append("Decay model:")
    lines.append("  R187 cult-reseeded mixture C(t) = 0.299 + 0.701 * exp(-3.82e-3 * t);")
    lines.append("  half-life 181.5y of decaying fraction; SSE 0.0107 << pure-exponential 0.0642.")
    lines.append("")
    lines.append("Falsifier ledger:")
    lines.append("  NF26: PRE-REGISTERED at R147 -> FIRED at R148/R149 -> RETRACTED at R150-R153")
    lines.append("        -> CONFIRMED NOT TRIGGERED at R158.  First within-project")
    lines.append("        pre-registered fire-and-retract cycle.")
    lines.append("")
    lines.append("=" * 78)
    lines.append("END R194")
    lines.append("=" * 78)

    text = "\n".join(lines) + "\n"

    with open(OUT, "w", encoding="ascii", errors="replace") as fh:
        fh.write(text)

    print(f"wrote {OUT}  ({len(text)} bytes, {len(lines)} lines)")


if __name__ == "__main__":
    main()
