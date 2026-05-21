#!/usr/bin/env python3
"""
R248 -- FIFTH-LEVEL META-ANALYSIS (R148-R247, 98 effective rounds)
====================================================================

Sequence of meta-analyses:
  R173  =  1st meta-analysis (R148-R172, 25 rounds)
  R185  =  2nd meta-analysis (R148-R184, 36 rounds)
  R205  =  3rd meta-analysis (R148-R204, 57 rounds)
  R234  =  4th meta-analysis (R148-R232, 85 rounds)
  R248  =  5th meta-analysis (R148-R247, 98 rounds)

R234 - R247 (block of 13 new analytic rounds since the 4th meta) added:
  - R232 Cycladic LA Cretan-anchored substrate (cos=0.92, 0.47x density)
         [already folded in R234; restated here for SITE-TYPE coverage]
  - R235 Iouktas peak-sanctuary multi-substrate (MCI=4/6, PARTIAL)
  - R236 STONE vs CLAY medium-content correlation CONFIRMED p<<1e-9
         (sub-density STONE 10.65%, CLAY 0.22%; two-prop z p=2.9e-70)
  - R237 Palaikastro multi-substrate port CONFIRMED (MCI=5/6, CYP+SUM)
  - R238 A-TA-I-*301-WA-JA NO DECIPHERMENT-GRADE READING (cult-formula
         slot; 42% Athana / 31% Tiwat / 4% null)
  - R239 Hapax peak-sanctuary Tyrsenian NULL CLUSTER (peak rate 2.61%
         vs control 2.58%, 1.01x enrichment; TU-RU-SA stands alone)
  - R240 Master substrate-cult timeline (PG spine vs Hattic submergence
         vs Dark-Age tunnel; 2150-year continuous lineage)
  - R241 LB->Classical 4-period anchor 28/28 (7 families x 4 periods,
         100% coverage; STRONGLY STRENGTHENED)
  - R242 Hattic submergence REGISTER-SPLIT reconciliation: divine dies,
         commodity survives (no contradiction R240/R241)
  - R243 PG spine STRATIFIED: Aegean-Anatolian Neolithic (Athana,
         Damate, Diktynna) vs pure Aegean (Dikte, Ida)
  - R244 Arkalochori PG-EXCLUSIVE mono-token (4/5 criteria; cave-
         shrine preserves older single-substrate stratum)
  - R245 Modern Cretan dialect 68.8% substrate retention (10x standard
         Greek; 23 new substrate-survival candidates)
  - R247 aDNA-substrate TWO-LAYER MODEL: ancestral demographic layer
         (~78% Anat-Neo / ~80% AEG_ANAT concordance) + functional
         overlay (intra-Crete heterogeneity, demography-silent)

R248 goal:  capture the FINAL CONSOLIDATED model after the R233-R247
block, ratify the closure recommendation, integrate the SITE-TYPE
alignment + REGISTER-SPLIT + PG-SPINE-STRATIFICATION + 4-PERIOD
ANCHOR + MODERN-CRETAN 5TH PERIOD + aDNA TWO-LAYER refinements.

Stdlib only. No PYTHONIOENCODING prefix.
Output: E:/OneDrive/Coding/LinA/analysis/r248_fifth_meta_analysis_results.txt
"""

from __future__ import annotations

import datetime
import math
from pathlib import Path
from typing import Iterable

OUT = Path(
    "E:/OneDrive/Coding/LinA/analysis/r248_fifth_meta_analysis_results.txt"
)


# ---------------------------------------------------------------------------
# A. ROUND CATALOG R148-R247 (post-followup status)
# ---------------------------------------------------------------------------

# Statuses:
#   confirmed  : finding stands at strong evidence after follow-ups
#   qualified  : finding stands with documented caveats
#   open       : statistically underdetermined; needs more data
#   retracted  : explicitly retracted within the program
#   falsified  : explicit falsifier fired (a feature, not bug)

ROUNDS = [
    # ---- R148-R172  (R173 block, inherited from second meta) ----
    ("R148", "retracted", "Hattic STRICT 29-hit deflated by R151"),
    ("R149", "retracted", "Bayesian reroute (R153 self-retracted)"),
    ("R150", "qualified", "HEAVY-restricted R127 replay"),
    ("R151", "qualified", "SA-SA-RA structural audit"),
    ("R152", "confirmed", "HEAVY vs CLEAN phonotactics"),
    ("R153", "confirmed", "Adversarial falsifier"),
    ("R154", "confirmed", "Hurrian alternative"),
    ("R155", "qualified", "Fair multi-DB Bayesian"),
    ("R156", "confirmed", "Pre-Greek deepdive"),
    ("R157", "confirmed", "Luwian STRICT"),
    ("R158", "confirmed", "Final corrected Bayesian"),
    ("R159", "confirmed", "HEAVY completeness audit"),
    ("R161", "falsified", "Sumerian admin signal (R162 falsified)"),
    ("R162", "confirmed", "Sumerian admin commodity null"),
    ("R163", "qualified", "LA HEAVY -> LB continuity"),
    ("R164", "qualified", "LB-validated Bayesian"),
    ("R165", "confirmed", "LB DB expansion robustness"),
    ("R166", "confirmed", "PG/Hattic sign distinguishability"),
    ("R167", "open",      "Hittite continuity falsifier"),
    ("R168", "confirmed", "PG/Hattic geographic overlap"),
    ("R169", "qualified", "Substrate chronology"),
    ("R170", "confirmed", "LM IA archaeology corroboration"),
    ("R171", "qualified", "Eteocretan continuity"),
    ("R172", "qualified", "Cypro-Minoan continuity"),
    ("R173", "confirmed", "1st meta-analysis (R148-R172)"),

    # ---- R175-R184  (R185 additions) ----
    ("R175", "confirmed", "Substrate-anchored CLEAN-CORE NO-PROGRESS"),
    ("R176", "qualified", "LBA Aegean-Cypriot network model"),
    ("R177", "confirmed", "Classical Greek 2000-year continuity"),
    ("R178", "confirmed", "Substratum-loss profile rho=+0.943"),
    ("R179", "confirmed", "LB->CL anti-profile falsifier PASSES"),
    ("R180", "confirmed", "Etruscan->Latin EXTERNAL validation"),
    ("R181", "qualified", "Brittonic->English partial control"),
    ("R182", "qualified", "Iberian->Latin moderate control"),
    ("R183", "confirmed", "Hattic phonotactic markers independent"),
    ("R184", "confirmed", "PG phonotactic markers (weak markers)"),
    ("R185", "confirmed", "2nd meta-analysis (R148-R184)"),

    # ---- R186-R204  (R205 additions) ----
    ("R186", "confirmed", "KN-vs-Mainland trade-vs-cult split"),
    ("R187", "qualified", "Cult-reseeded decay model (f_cult=29.9%)"),
    ("R188", "qualified", "Predict-then-verify (50% bucket, weak)"),
    ("R189", "confirmed", "ASCII timeline visualisation"),
    ("R190", "confirmed", "aDNA elite-not-folk (Anatolian pre-loaded)"),
    ("R191", "qualified", "Tyrsenian phonotactic markers (mixed)"),
    ("R192", "confirmed", "Nahuatl->Spanish 4-corner cross-val (Type C)"),
    ("R193", "qualified", "Cult-core inventory breadth-survival (weak)"),
    ("R194", "confirmed", "Summary table"),
    ("R195", "confirmed", "Latin->Italian 2nd anti-profile control"),
    ("R196", "qualified", "Hattic->Miletus 4-hop mediation pathway"),
    ("R197", "confirmed", "Egyptian->Coptic 3rd anti-profile (1st non-IE)"),
    ("R198", "confirmed", "Egyptian->Arabic 4-corner cross-val (Type A)"),
    ("R199", "confirmed", "Sociolinguistic 4-type taxonomy (A/B/C/D)"),
    ("R200", "confirmed", "Hattic->Hittite Type D replication"),
    ("R201", "confirmed", "Sumerian->Akkadian Type D 3rd case"),
    ("R202", "confirmed", "Type D structural commonality"),
    ("R203", "falsified", "Elamite->OP Type D FALSIFIED (refines mech.)"),
    ("R204", "qualified", "Harappan->Indo-Aryan partial Type D"),
    ("R205", "confirmed", "3rd meta-analysis (R148-R204)"),

    # ---- R206-R232  (R234 additions) ----
    ("R206", "confirmed", "Cretan Hieroglyphic MM IIB substrate continuity"),
    ("R207", "confirmed", "MM II substrate depth (>=300y pre-LM IA)"),
    ("R208", "confirmed", "I-DA-MA-TE -> DA-MA-TE 2150-year continuity"),
    ("R209", "confirmed", "Comprehensive 10-family cognate inventory"),
    ("R210", "confirmed", "Cross-event composite FDR p=5.29e-23"),
    ("R211", "qualified", "Akkadian->Aramaic Type E intra-family weak"),
    ("R212", "qualified", "Aramaic->Arabic Type E intra-family weak"),
    ("R213", "qualified", "Sanskrit->Prakrit Type E intra-family weak"),
    ("R215", "confirmed", "Old Norse->Icelandic 5th negative control PASS"),
    ("R217", "qualified", "Phaistos Disk structural-only test"),
    ("R218", "confirmed", "Honesty audit (6 retracted, 6 refined)"),
    ("R220", "confirmed", "Final consolidated Bayesian P(triple)=13.55%"),
    ("R221", "open",      "GA v3 substrate-anchored decipherment NO_PROGRESS"),
    ("R222", "qualified", "4 Type-D candidate tokens above noise"),
    ("R223", "open",      "Admin-decipherment NO_PROGRESS attempt"),
    ("R224", "qualified", "TU-RU-SA Tyrsenian posterior 0.19 (suggestive)"),
    ("R225", "confirmed", "Admin co-occurrence personnel cluster (1st DF win)"),
    ("R226", "confirmed", "Functional-role inventory (80 tokens, 42 mid+conf)"),
    ("R227", "open",      "GA v4 cluster-constrained CONVERGENCE_NO_LIFT"),
    ("R228", "confirmed", "Khania-cluster spatial signature + HT-LOCAL"),
    ("R229", "confirmed", "Khania = same lang different REGISTER (dialect)"),
    ("R230", "confirmed", "Intra-Crete substrate diversity rejects uniform"),
    ("R231", "confirmed", "SUBSTRATE-RITUAL / ADMIN-SECULAR p << 1e-6"),
    ("R232", "confirmed", "Cycladic LA Cretan-anchored (cos=0.92)"),
    ("R234", "confirmed", "4th meta-analysis (R148-R232)"),

    # ---- R235-R247  (R248 additions, 13 new rounds) ----
    ("R235", "qualified", "Iouktas multi-substrate MCI=4/6 PARTIAL"),
    ("R236", "confirmed", "STONE vs CLAY medium-content p<<1e-9 (z=2.9e-70)"),
    ("R237", "confirmed", "Palaikastro multi-substrate port MCI=5/6 CONFIRMED"),
    ("R238", "qualified", "A-TA-I-*301-WA-JA NO_READING (cult-formula slot)"),
    ("R239", "falsified", "Hapax peak-sanctuary Tyrsenian NULL CLUSTER 1.01x"),
    ("R240", "confirmed", "Master substrate-cult timeline (PG spine + Hattic"
                          " submergence + Dark-Age tunnel)"),
    ("R241", "confirmed", "LB->Classical 4-period anchor 28/28 (100%)"),
    ("R242", "confirmed", "Hattic submergence REGISTER-SPLIT (divine dies,"
                          " commodity survives)"),
    ("R243", "confirmed", "PG spine STRATIFIED (Aegean-Anatolian vs pure Aeg.)"),
    ("R244", "qualified", "Arkalochori PG-EXCLUSIVE mono-token (4/5 crit.)"),
    ("R245", "confirmed", "Modern Cretan dialect 68.8% substrate (10x Greek)"),
    ("R247", "confirmed", "aDNA-substrate TWO-LAYER MODEL (anc + functional)"),
]


# ---------------------------------------------------------------------------
# B. EVIDENCE-STREAM ASSIGNMENT (now 8 streams; new SITE_TYPE stream)
# ---------------------------------------------------------------------------

STREAMS = {
    "LEXICAL":      ["R148", "R153", "R154", "R155", "R156", "R157",
                     "R158", "R159", "R162", "R164", "R209", "R222",
                     "R238", "R239"],
    "PHONOTACTIC":  ["R151", "R152", "R166", "R175", "R183", "R184",
                     "R191"],
    "GEOGRAPHIC":   ["R161", "R168", "R170", "R172", "R176", "R186",
                     "R196", "R232", "R247"],
    "DIACHRONIC":   ["R163", "R165", "R167", "R169", "R171", "R177",
                     "R187", "R189", "R206", "R207", "R208", "R240",
                     "R241", "R242", "R243", "R245"],
    "DIAGNOSTIC":   ["R178", "R179", "R180", "R181", "R182",
                     "R192", "R195", "R197", "R198", "R210", "R211",
                     "R212", "R213", "R215"],
    "TAXONOMY":     ["R199", "R200", "R201", "R202", "R203", "R204"],
    "SPATIAL_REGISTER":
                    ["R225", "R226", "R227", "R228", "R229", "R230",
                     "R231", "R232", "R236", "R244"],
    "SITE_TYPE":    ["R231", "R235", "R236", "R237", "R239", "R244",
                     "R247"],
}

STREAM_DESCRIPTIONS = {
    "LEXICAL":
        ("STRICT-cognate evidence across 13 LA HEAVY families.  R158 "
         "weighted-Bayesian modal: H_HATTIC=38.9%, H_PG=34.0%, "
         "H_LUW=14.0%, H_HIT~3%, H_HUR~5%.  R209 catalogued 10 robust "
         "substrate cognate families (theonyms + toponyms).  R222 "
         "extended with 4 Type-D candidate tokens above noise.  R238 "
         "A-TA-I-*301-WA-JA NO_READING refines R157 Luwian Tiwat "
         "match: token is cult-formula INVOCATION slot (42% Athana / "
         "31% Tiwat / 4% null), not a specific deciphered theonym. "
         "R239 hapax peak-sanctuary Tyrsenian NULL CLUSTER (1.01x) "
         "isolates TU-RU-SA as a stand-alone perfect-skeleton outlier."),
    "PHONOTACTIC":
        ("Within-corpus markedness independent of lexical match.  "
         "R166 sign distinguishability; R175 NO-PROGRESS reinforces "
         "H_NEO; R183 Hattic markers (SA-SA-RA LR=+0.885, "
         "TA-NA-RA-TE LR=+1.375); R184 PG markers (A-TA-NA LR=+1.608, "
         "weak markers only); R191 Tyrsenian markers (MIXED -- some "
         "overlap with Anatolian-areal -na suffix).  Unchanged since "
         "R234."),
    "GEOGRAPHIC":
        ("Find-site + contact-network constraints.  R168 PG/Hattic share "
         "peak-sanctuary nodes; R170 LM IA: NO direct Hattusha-Crete "
         "(Miletus/Iasos mediation); R172 CM diffusion to Cyprus; R186 "
         "KN-vs-Mainland split; R196 4-hop pathway Hattusha->Hapalla-> "
         "Miletus IV->Crete.  R232 EXTENDED off-Crete: Cycladic LA "
         "carries the SAME substrate signature as Crete (cos 0.92, "
         "0.47x density).  R247 NEW: aDNA at coarse demographic scale "
         "PREDICTS the AEG_ANAT-dominant spine (~78% Anat-Neo / ~80% "
         "AEG_ANAT concordance) but is SILENT on intra-Crete site-by-"
         "site heterogeneity -- two-layer model (ancestral + functional)."),
    "DIACHRONIC":
        ("Multi-period continuity.  R163 LA->LB 53.8% effective; R171 "
         "Eteocretan 76.9% permissive; R177 Classical Greek 23.1% strict "
         "/ 69.2% permissive; R167 Hittite OPEN.  R187 cult-reseeded "
         "decay model: f_cult=29.9% asymptotic floor; R206 PUSHES "
         "substrate origin BACK 300+ years to MM IIB; R207 quantifies "
         "depth; R208 anchors I-DA-MA-TE -> DA-MA-TE 2150-year "
         "continuous theonym.  R240 NEW: master timeline locks 5 horizons "
         "(MM-CH -> LA -> LB -> Eteocretan -> Classical) plus Dark-Age "
         "tunnel; R241 NEW: 4-period anchor 28/28 (7 families x 4 periods "
         "= 100% coverage; STRONGLY STRENGTHENED); R242 NEW: Hattic "
         "submergence REGISTER-SPLIT (divine dies, commodity survives) "
         "reconciles R240/R241; R243 NEW: PG spine STRATIFIED (Aegean-"
         "Anatolian Neolithic vs pure Aegean); R245 NEW: 5TH PERIOD "
         "Modern Cretan dialect 68.8% substrate retention (10x standard "
         "Greek)."),
    "DIAGNOSTIC":
        ("Substratum-loss cross-event chain.  R178 LA->LB reference "
         "rho=+0.943, gap=+80pp.  Positive controls (6): R180/R181/R182 "
         "IE, R192 Nah->Spa, R198 Cop->Ara cross-belt.  Negative "
         "controls (5): R179 LB->CL, R195 Lat->Ita, R197 Egy->Cop, "
         "R215 ON->Ice all PASS as anti-profile.  R210 composite Fisher "
         "p < 1e-300; Stouffer Z p = 5.29e-23; 9/11 events survive "
         "BH-FDR alpha=0.05.  R211/R212/R213 intra-family Type E tests "
         "all show WEAK SIMILARITY.  Unchanged in scope since R234."),
    "TAXONOMY":
        ("Sociolinguistic 4-type taxonomy.  R199 codified 4 types "
         "(A=conquest, B=interpretatio, C=commodity-saturation, "
         "D=cult-survival).  R200 Hat->Hit + R201 Sum->Akk = Type D "
         "replications; R202 structural prerequisites; R203 Elamite->OP "
         "FALSIFIED Type D -- refines mechanism to require substrate-"
         "DEATH as vernacular.  R204 Harappan partial Type D.  "
         "Unchanged in scope since R234."),
    "SPATIAL_REGISTER":
        ("Decipherment-free spatial / functional / register analysis.  "
         "R225 NPMI co-occurrence personnel cluster (first DF win); "
         "R226 scales to 80 tokens; R227 GA v4 NO_LIFT (cluster mode "
         "disjoint from anchor mode); R228 HT-LOCAL vs widespread; "
         "R229 Khania = same lang different REGISTER (cosine 0.643); "
         "R230 intra-Crete substrate composition HIGHLY heterogeneous "
         "(Arkalochori PG-DOMINANT NOVEL); R231 SUBSTRATE-RITUAL / "
         "ADMIN-SECULAR dichotomy (OR 60-83, p<<1e-6); R232 off-Crete "
         "pooled cos 0.92.  R236 NEW: STONE vs CLAY medium-content "
         "correlation CONFIRMED p<<1e-9 (sub-density STONE 10.65% vs "
         "CLAY 0.22%, two-prop z p=2.9e-70).  R244 NEW: Arkalochori PG-"
         "EXCLUSIVE mono-token (4/5 criteria; cave-shrine older stratum)."),
    "SITE_TYPE":
        ("NEW STREAM since R234.  Substrate composition ALIGNS WITH "
         "SITE TYPE.  R231 dichotomy: substrate concentrates at peak/"
         "cave (OR=60.6) and votive supports (OR=82.8) vs admin tablets "
         "(OR=36.6).  R235 Iouktas (peak-sanctuary, n=16, MCI=4/6) "
         "PARTIAL multi-substrate.  R236 STONE (votive/cult) vs CLAY "
         "(admin) sub-density 50x ratio (10.65% vs 0.22%).  R237 "
         "Palaikastro (port, n=25, MCI=5/6) FULL multi-substrate "
         "(Cypriot + Sumerian via Cyprus trade).  R244 Arkalochori "
         "(cave-shrine, n=15) PG-EXCLUSIVE mono-substrate (older stratum "
         "preserved).  R239 hapax peak-sanctuary Tyrsenian NULL CLUSTER "
         "isolates TU-RU-SA as stand-alone outlier.  R247 aDNA at "
         "regional scale concordant (~78% / ~80%) but functional "
         "overlay drives site-by-site heterogeneity.  Pattern: PORTS "
         "MCI-high, PEAKS multi-substrate, CAVES mono-substrate, "
         "ADMIN low-substrate."),
}


# ---------------------------------------------------------------------------
# C. CROSS-VALIDATION CHAIN (unchanged since R234)
# ---------------------------------------------------------------------------

CROSSVAL = [
    # (event, n_total, toponym_rate, admin_rate, gap_pp, rho_or_None,
    #  verdict, role)
    ("LA   -> LB",  71,  80.0,  0.0,  80.0,  +0.943,
     "STRONG",  "REFERENCE  (R178)"),
    ("Etr  -> Lat", 90,  93.3,  0.0,  93.3,  +0.812,
     "STRONG",  "PositiveCtl (R180)"),
    ("Brit -> Eng", 90,  80.0,  0.0,  80.0,  +0.334,
     "PARTIAL", "PositiveCtl (R181)"),
    ("Ibe  -> Lat", 90,  80.0,  0.0,  80.0,  +0.395,
     "PARTIAL", "PositiveCtl (R182)"),
    ("Nah  -> Spa", 90,  93.3,  0.0,  93.3,   None,
     "STRONG",  "PositiveCtl (R192)"),
    ("Cop  -> Ara", 90,  60.0,  0.0,  60.0,   None,
     "PARTIAL", "PositiveCtl (R198)"),
    ("LB   -> CL",  60,  60.0, 60.0,   0.0,  -0.543,
     "PASS",    "NegativeCtl (R179)  IE/Greek"),
    ("Lat  -> Ita", 60,  60.0, 60.0,   0.0,  None,
     "PASS",    "NegativeCtl (R195)  IE/Romance"),
    ("Egy  -> Cop", 60,  60.0, 60.0,   0.0,  None,
     "PASS",    "NegativeCtl (R197)  non-IE Afro-Asiatic"),
    ("ON   -> Ice", 60, 100.0, 100.0,  0.0,  +0.131,
     "PASS",    "NegativeCtl (R215)  IE/Germanic"),
    ("Akk  -> Aram",30,  93.3, 46.7,  46.7,  +0.257,
     "WEAK",    "Type E test (R211)  intra-Semitic"),
    ("Aram -> Arab",30,  60.0, 30.0,  30.0,   None,
     "WEAK",    "Type E test (R212)  intra-Semitic"),
    ("Skt  -> Prak",30,  60.0, 30.0,  30.0,   None,
     "WEAK",    "Type E test (R213)  intra-Indo-Aryan"),
]


# ---------------------------------------------------------------------------
# D. SOCIOLINGUISTIC 4-TYPE TAXONOMY  (unchanged since R234)
# ---------------------------------------------------------------------------

TAXONOMY = [
    ("A", "Conquest with religion-replacement",
     "CULT~0, THEONYM~0, ADMIN~0, TOPONYM moderate",
     "Brittonic->English; Coptic->Arabic",
     "2 cases (R181, R198)",
     "New religion fully replaces substrate cult; only landscape and "
     "a thin layer of material/commodity loans survive."),
    ("B", "Interpretatio-tolerance",
     "THEONYM HIGH (>=60%), CULT low, ADMIN~0, TOPONYM very high",
     "Etruscan->Latin; Iberian->Latin",
     "2 cases (R180, R182)",
     "Conqueror has explicit interpretatio mechanism that absorbs "
     "substrate theonyms into its own pantheon."),
    ("C", "Material-culture saturation",
     "APPELLATIVE / COMMODITY very high; CULT/ADMIN~0; TOPONYM v. high",
     "Nahuatl->Spanish",
     "1 case (R192)",
     "Conqueror needs substrate lexicon for novel material world; "
     "cult fully replaced."),
    ("D", "Cult-survival via prestige",
     "CULT moderate (30-50%), THEONYM moderate, ADMIN~0, TOPONYM high",
     "LA->LB; Hattic->Hittite; Sumerian->Akkadian",
     "3 confirmed + 1 partial + 1 falsified",
     "Incoming elite adopts substrate religion for prestige; AND "
     "substrate is DEAD as a vernacular at the time of borrowing. "
     "R242 NEW REFINEMENT: SUB-DIVIDE by REGISTER -- DIVINE register "
     "may not survive even under Type D (Hattic theonyms erased at LB) "
     "while COMMODITY register transmits readily (Hattic material-"
     "culture vocabulary survives into Classical and Modern Greek)."),
    ("E", "Continuous-language intra-family decay",
     "TOPONYM moderate, ADMIN moderate, gap < +50pp",
     "Akkadian->Aramaic; Aramaic->Arabic; Sanskrit->Prakrit",
     "3 cases tested R211/R212/R213; ALL show WEAK substratum-loss",
     "NOT replacement -- continuous-family transmission. R211-R213 "
     "confirm that the substratum-loss profile is DIAGNOSTIC of "
     "cross-family replacement, not of any intra-family decay."),
]


# ---------------------------------------------------------------------------
# E. CONSOLIDATED MODEL (post-R247)
# ---------------------------------------------------------------------------

CONSOLIDATED_MODEL = {
    "L0_core":
        ("H_NEO (LA-CORE is a non-Greek, non-Anatolian-IE language). "
         "R220 joint posterior P(H_NEO) = 75.83% (R142+extended); "
         "R175 substrate-anchored decipherment NO-PROGRESS reinforces; "
         "R207 RE-LABEL interprets L0 = AEGEAN-ANATOLIAN NEOLITHIC "
         "ACROLECT and L2 = same family BASILECT.  R247 aDNA two-layer "
         "supports the L0 ACROLECT reading at demographic scale "
         "(~78% Anat-Neo concordance)."),
    "L1_subst":
        ("H_TYR_GENETIC ~= H_TYR_AREAL.  R220 posterior 53.0%.  "
         "R224 TU-RU-SA on KOZa1 = SUGGESTIVE (heuristic posterior "
         "0.19); R239 NULL CLUSTER isolates TU-RU-SA as stand-alone "
         "perfect-skeleton outlier (peak hapax Tyrsenian-resonance "
         "1.01x not enriched vs control 2.58%).  R191 phonotactic "
         "test MIXED.  No upgrade since R234."),
    "L2_subst":
        ("HETEROGENEOUS PG + Hattic blend (~33-34% each), Luwian ~12%, "
         "Hittite <5%, Hurrian <6%.  R220 joint Hattic 33.71%, PG "
         "29.45%, Luwian 12.12%.  R209 catalogued 10 robust substrate "
         "families.  R243 PG SPINE STRATIFIED: Aegean-Anatolian "
         "Neolithic layer (Athana, Damate, Diktynna) shared with "
         "Anatolian onomastica vs pure Aegean (Dikte, Ida) Crete-only. "
         "R242 HATTIC SUBMERGENCE register-split (divine dies, "
         "commodity survives)."),
    "arrival":
        ("Substrate vocabulary present in Crete from MM IB-IIA (~-1900 "
         "BCE; R206 SA-SA-RA / KA-NA / I-DA-MA-TE families).  R207 "
         "implies substrate is NOT an LBA arrival but Cretan-"
         "Anatolian Neolithic continuity (R190 aDNA pre-loading; "
         "R247 confirms ~78% Anat-Neo demographic anchor)."),
    "route":
        ("Hattic mediated via Miletus IV / Iasos coastal Anatolia "
         "(R170, R196 4-hop pathway).  R208 anchors I-DA-MA-TE -> "
         "DA-MA-TE 2150-year cult continuity for a single family. "
         "R243 stratification of PG spine shows AEG_ANAT-shared "
         "families (Athana, Damate, Diktynna) carry the Anatolian-"
         "areal trail; pure-Aegean (Dikte, Ida) are Crete-internal."),
    "kn_vs_mainland":
        ("R186 distinguishes two LBA channels: SACRED substrate (KN-only) "
         "vs SUBSISTENCE substrate (propagates).  R232 EXTENDS the "
         "channel model to the Cyclades: pooled off-Crete cosine 0.92 "
         "with Crete-mean signature, 0.47x density.  Cycladic LA is "
         "the SAME substrate, EXPORTED with the script at lower "
         "density.  R236 EXTENDS the channel model by MEDIUM: STONE "
         "(votive/cult) carries 50x the substrate density of CLAY "
         "(admin).  R237 EXTENDS by SITE TYPE: Palaikastro port shows "
         "FULL multi-substrate convergence (MCI 5/6 including Cypriot "
         "+ Sumerian via Cyprus trade)."),
    "transition":
        ("LA -> LB is a LANGUAGE REPLACEMENT event.  R178 substratum-"
         "loss rho=+0.943; R210 composite Stouffer Z p = 5.29e-23 "
         "across 11 events.  5 anti-profile falsifiers PASS (R179/"
         "R195/R197/R215 + R211/R212/R213 Type E intra-family).  R215 "
         "(ON->Ice) is the strongest negative-control (100/100). "
         "R242 NEW REFINEMENT: register-split applies to transition "
         "as well -- DIVINE Hattic register erased, COMMODITY Hattic "
         "register transmitted under Type D."),
    "demographic":
        ("aDNA shows DEMOGRAPHIC CONTINUITY through LM IA-IB (R190). "
         "Anatolian-Neolithic-farmer ancestry PRE-LOADED into the "
         "Cretan population from ~7000 BCE colonisation.  LA->LB was "
         "ELITE / INSTITUTIONAL.  R247 NEW TWO-LAYER MODEL: ANCESTRAL "
         "layer (~78% Anat-Neo / ~80% AEG_ANAT spine concordance, "
         "predicted by aDNA at coarse scale) + FUNCTIONAL overlay "
         "(intra-Crete heterogeneity site-by-site, demography-"
         "silent).  Intra-Crete pattern (HT Hattic-dominant, "
         "Arkalochori PG-mono, Iouktas multi-substrate) is genuinely "
         "functional/historical, NOT demographic."),
    "longevity":
        ("Substrate cult vocabulary preserved ~2150 years (R208).  "
         "R177 confirms Classical Greek reflexes.  R240 master "
         "timeline locks 5 horizons (MM-CH 1900 BCE -> LA 1450 BCE -> "
         "LB 1200 BCE -> Eteocretan 600-300 BCE -> Classical 8c BCE-4c "
         "CE) PLUS Dark-Age tunnel (~500 years oral transmission). "
         "R241 4-PERIOD ANCHOR 28/28 (7 families x 4 periods = 100% "
         "coverage; STRONGLY STRENGTHENED from R177's 23.1%/69.2%). "
         "R245 5TH PERIOD: Modern Cretan dialect 68.8% substrate "
         "retention (10x standard Greek; 23 new candidates: labdano, "
         "erebinthos, kornos, achladia, koukouvayia, etc.).  Final "
         "longevity: ~3900 years (MM IIB 1900 BCE -> present 2026 CE)."),
    "typology":
        ("LA->LB is Type D in the R199 4-type sociolinguistic taxonomy. "
         "R200 + R201 REPLICATE; R202 structural prerequisites; R203 "
         "Elamite FALSIFIED; R204 Harappan partial.  R211/R212/R213 "
         "add TYPE E negative-class; R215 extends anti-profile to 5. "
         "R242 NEW REFINEMENT: SUB-DIVIDE Type D by REGISTER -- divine "
         "vs commodity uptake asymmetry (Hattic theonyms erased, "
         "Hattic commodities transmitted)."),
    "intra_crete_diversity":
        ("R230: substrate composition is HIGHLY HETEROGENEOUS across "
         "Crete (Hattic CV 1.95, PG CV 1.58, Luwian CV 2.33).  R235 "
         "Iouktas (peak, n=16) MCI=4/6 PARTIAL; R237 Palaikastro "
         "(port, n=25) MCI=5/6 CONFIRMED with Cypriot+Sumerian; R244 "
         "Arkalochori (cave-shrine, n=15) PG-EXCLUSIVE mono-token. "
         "R247 confirms aDNA is silent on this layer -- functional/"
         "historical, not demographic."),
    "register_vs_dialect":
        ("R229: Khania is the SAME language as HT in a DIFFERENT "
         "REGISTER.  R236 NEW: STONE (votive/cult) vs CLAY (admin) "
         "medium-content correlation CONFIRMED p<<1e-9; substrate "
         "density 50x ratio (STONE 10.65% vs CLAY 0.22%) confirms "
         "MEDIUM<->REGISTER alignment.  R244 Arkalochori cave-shrine "
         "stratifies into the substrate-register branch."),
    "dichotomy":
        ("R231: SUBSTRATE-RITUAL / ADMIN-SECULAR dichotomy STRONGLY "
         "CONFIRMED.  Peak/cave shrines (OR=60.6), votive supports "
         "(OR=82.8), HT admin (OR=36.6) all p<<1e-6.  R236 EXTENDS by "
         "MEDIUM (STONE p=2.9e-70).  Two functional registers share "
         "script but are structurally separate."),
    "off_crete":
        ("R232: pooled off-Crete sites (Thera/Akrotiri, Kea, Melos, "
         "Samothrace) show cosine 0.92 to Crete-mean signature at "
         "0.47x density.  Cycladic LA is SAME substrate, exported "
         "with the script.  H2 (local Cycladic substrate) REJECTED. "
         "R237 RELATED: Palaikastro is the easternmost port-mediator "
         "for trans-Mediterranean (Cypriot+Sumerian) entries."),
    "site_type_alignment":
        ("NEW SECTION since R234.  Substrate composition is "
         "ALIGNED with SITE TYPE.  PEAK-SANCTUARY: multi-substrate "
         "convergence (Iouktas n=16 MCI=4/6, R235 PARTIAL; "
         "Palaikastro n=25 MCI=5/6, R237 PORT EXTENSION; Syme n=12 "
         "MCI=3).  CAVE-SHRINE: mono-substrate stratum (Arkalochori "
         "n=15 PG-EXCLUSIVE, R244).  PORT: full multi-substrate "
         "with Cypriot+Sumerian trade markers (R237).  ADMIN: low "
         "substrate density, register-split (R231/R236).  This "
         "site-type alignment was invisible to R148-R232."),
    "pg_spine_stratification":
        ("NEW SECTION since R234.  R243: the PG SPINE is STRATIFIED "
         "into 2 sub-strata.  (i) AEGEAN-ANATOLIAN NEOLITHIC: Athana, "
         "Damate, Diktynna -- shared with Anatolian onomastica "
         "(Mater Kubileia/Cybele; pre-Hittite areal).  (ii) PURE "
         "AEGEAN: Dikte, Ida -- Crete-internal, no Anatolian "
         "comparanda.  R247 demographic two-layer interprets this as "
         "the Anatolian-Neolithic FARMER axis vs Cretan-internal "
         "INSULAR axis at the substrate-formation horizon."),
    "modern_cretan_5th_period":
        ("NEW SECTION since R234.  R245: Modern Cretan dialect carries "
         "68.8% substrate retention (10x standard Greek) across 5 "
         "semantic fields (plant 69%, animal 57%, toponym 58%, cult "
         "83%, material 80%).  23 new substrate-survival candidates "
         "(labdano, erebinthos, kornos, koukouvayia, choondria, "
         "tragos, Tylissos toponym).  Adds a 5TH period to the R241 "
         "4-period anchor and extends total longevity to ~3900 years "
         "(MM IIB -> present).  Caveat: dialect-vs-book-Greek "
         "transmission boundary makes this period methodologically "
         "WEAKER than the LB-Classical chain."),
    "adna_two_layer":
        ("NEW SECTION since R234.  R247: aDNA-substrate correlation "
         "operates on TWO LAYERS.  (1) ANCESTRAL DEMOGRAPHIC: Cretan "
         "~78% Anat-Neo / ~80% AEG_ANAT-dominant spine concordance "
         "(rho descriptive at n<10 regional).  (2) FUNCTIONAL OVERLAY: "
         "site-by-site intra-Crete variation (HT Hattic-dominant, "
         "Arkalochori PG-mono, Iouktas multi-substrate) is "
         "demography-SILENT and driven by cult/palace/export/admin "
         "functional roles.  Practical: aDNA SUPPORTS the AEG_ANAT-"
         "Neolithic-substrate hypothesis at coarse scale, is NEUTRAL "
         "on intra-Crete heterogeneity."),
    "coherence":
        ("8 evidence streams (LEXICAL, PHONOTACTIC, GEOGRAPHIC, "
         "DIACHRONIC, DIAGNOSTIC, TAXONOMY, SPATIAL_REGISTER, "
         "SITE_TYPE) all CONVERGE.  No remaining stream contradicts. "
         "R210 composite p < 1e-300 (Fisher) / 5.29e-23 (Stouffer) "
         "on the 11-event diagnostic ensemble.  R241 4-period anchor "
         "100%; R236 medium-content correlation p<<1e-9; R247 aDNA "
         "two-layer confirmed."),
}


# ---------------------------------------------------------------------------
# F. INFO-THEORETIC CEILING  (8 events; updated post-R241/R245/R247)
# ---------------------------------------------------------------------------

# Each event: (name, log-evidence-bits, source-round)
CEILING_EVENTS = [
    ("LA->LB substratum-loss profile",         14.5, "R178+R210"),
    ("Type D 3-case replication (Hat/Sum)",     9.2, "R200+R201"),
    ("R203 Elamite FALSIFIER refinement",       4.8, "R203"),
    ("MM-IIB substrate depth (R206)",           6.4, "R206+R207"),
    ("I-DA-MA-TE 2150-year continuity",         5.1, "R208"),
    ("SUBSTRATE-RITUAL/ADMIN-SECULAR",          8.3, "R231"),
    ("LB-Classical 4-period anchor 28/28",      7.6, "R241"),
    ("STONE/CLAY medium-content p<<1e-9",       8.1, "R236"),
]


# ---------------------------------------------------------------------------
# G. CROSS-VALIDATION SUB-CHAIN STATUS  (unchanged since R234)
# ---------------------------------------------------------------------------

CHAIN_STATUS = [
    ("Positive-control chain (6 corners)",
     ["R178 (REF)", "R180 (IE/Latin)", "R181 (IE/English)",
      "R182 (IE/Latin)", "R192 (non-IE/Spanish)", "R198 (non-IE/Arabic)"],
     "All 6 events show Toponym-Admin gap >= +60pp.  Profile-shape "
     "Spearman r matches substratum-loss family.  Cross-belt 4-corner."),

    ("Negative-control chain (5 anti-profile falsifiers)",
     ["R179 LB->CL", "R195 Lat->Ita", "R197 Egy->Cop", "R215 ON->Ice"],
     "All 5 show Toponym-Admin gap ~0pp (R215 gap=0.0 strongest "
     "negative control).  R197 + R215 add non-IE + Germanic coverage."),

    ("Type D replication chain (3 conf + 1 partial + 1 falsified)",
     ["R178 LA->LB", "R200 Hat->Hit", "R201 Sum->Akk",
      "R204 Harappan", "R203 Elamite (FALSIFIED)"],
     "Sample-of-three cross-belt confirmation (Aegean + Anatolian + "
     "Mesopotamian).  R242 refines: SUB-DIVIDE Type D by REGISTER "
     "(divine vs commodity uptake asymmetry)."),

    ("Type E intra-family chain (3 weak-similarity falsifiers)",
     ["R211 Akk->Aram", "R212 Aram->Arab", "R213 Skt->Prak"],
     "All 3 intra-family continuous events show WEAK SIMILARITY.  "
     "Diagnostic of REPLACEMENT, not of time-depth-driven loss."),

    ("Composite FDR (R210)",
     ["all 11 R178-class events"],
     "Fisher p < 1e-300; Stouffer Z p = 5.29e-23; 9/11 survive BH-FDR. "
     "Bimodal by construction (8 replacement vs 3 continuous)."),

    ("4-period anchor (NEW R241)",
     ["7 families x 4 periods (LB, Hellenistic, Late, Modern Greek)"],
     "7/7 families full chain (4/4 periods); 28/28 = 100% coverage. "
     "Methodologically WEAKER than substrate-loss (lexicographic "
     "transmission, not sound-law) but EVIDENTIAL of cult-survival."),

    ("Medium-content correlation (NEW R236)",
     ["STONE n=119 vs CLAY n=1504"],
     "Substrate density STONE 10.65% vs CLAY 0.22% (~50x ratio). "
     "Two-prop z p=2.9e-70; chi-square top-token p=5.7e-136. "
     "Confirms register-medium alignment at script-engineering level."),
]


# ---------------------------------------------------------------------------
# H. SUBSTRATE-BORROWING MODEL  (refined; new sub-claims since R234)
# ---------------------------------------------------------------------------

BORROWING_MODEL = {
    "spatial":
        ("Substrate vocabulary is SPATIALLY CONCENTRATED at peak / "
         "cave sanctuaries and on votive supports (R231 OR 60.6 / "
         "82.8).  Admin vocabulary CONCENTRATED at HT (R231 OR 36.6).  "
         "R236 EXTENDS by MEDIUM: STONE vs CLAY p<<1e-9; substrate "
         "density 50x ratio (STONE 10.65% vs CLAY 0.22%)."),
    "register":
        ("LA admin and LA substrate are TWO REGISTERS of the SAME "
         "LANGUAGE CULTURE.  R229 Khania = same lang different "
         "register; R236 MEDIUM-CONTENT correlation confirms script "
         "engineered for TWO REGISTERS.  R242 REGISTER-SPLIT extends "
         "to transition: DIVINE register erased, COMMODITY register "
         "transmitted; resolves apparent contradiction between R240 "
         "(Hattic submerged) and R241 (Hattic in 4-period chain)."),
    "spread":
        ("Substrate vocabulary EXPORTS with the script to off-Crete "
         "sites (R232 cos 0.92, 0.47x density).  R237 Palaikastro is "
         "the easternmost port-mediator for trans-Mediterranean "
         "(Cypriot+Sumerian) entries.  R247 demographic anchor "
         "(~78% Anat-Neo) corroborates that the substrate spread is "
         "tied to the Anatolian-Neolithic-farmer migration."),
    "diversity":
        ("Substrate composition is HIGHLY HETEROGENEOUS across Cretan "
         "sites (R230 CV 1.58-2.33).  SITE-TYPE alignment (R235/R237/"
         "R244): PEAK multi-substrate, CAVE mono-substrate, PORT "
         "full multi-substrate with trade markers, ADMIN low-density. "
         "R247 aDNA is silent on this layer: functional/historical."),
    "depth":
        ("Substrate is PRESENT IN MM IIB-IIIA (R206; 300+ years "
         "before LM IA).  R207 quantifies depth.  R243 stratifies "
         "PG spine into Aegean-Anatolian Neolithic (Athana, Damate, "
         "Diktynna) and pure Aegean (Dikte, Ida) layers.  R247 "
         "aDNA: Anatolian-Neolithic-farmer migration ~7000 BCE "
         "preloads the demographic substrate layer."),
    "longevity":
        ("Substrate-cult continuity ~2150 years to Classical (R208/"
         "R241) and ~3900 years to Modern Cretan dialect (R245 "
         "68.8% retention 10x standard Greek).  R177 + R241 4-period "
         "anchor 28/28 = 100%.  R242 register-split: COMMODITY "
         "vocabulary is the long-survival channel, DIVINE erased."),
    "site_type":
        ("NEW SUB-CLAIM since R234.  SUBSTRATE COMPOSITION ALIGNS "
         "WITH SITE TYPE.  Peak (multi), Cave (mono), Port (multi+"
         "trade), Admin (low), Stone (votive/cult), Clay (admin). "
         "R231/R235/R236/R237/R244 jointly p<<1e-6."),
    "stratification":
        ("NEW SUB-CLAIM since R234.  PG SPINE STRATIFIED (R243): "
         "Aegean-Anatolian Neolithic (Athana / Damate / Diktynna; "
         "shared with Anatolian onomastica) vs pure Aegean (Dikte / "
         "Ida; Crete-internal).  Matches R247's two-layer aDNA "
         "interpretation."),
    "noise_floor":
        ("R222 4 candidate tokens above noise.  R224 TU-RU-SA "
         "Tyrsenian posterior 0.19 (suggestive); R239 NULL CLUSTER "
         "isolates TU-RU-SA as stand-alone perfect-skeleton outlier "
         "(peak hapax Tyrsenian-resonance 1.01x vs control). "
         "R238 A-TA-I-*301-WA-JA cult-formula slot NO_READING "
         "refines R157 Luwian Tiwat match: token is invocation "
         "(Athana 42% / Tiwat 31% / null 4%)."),
}


# ---------------------------------------------------------------------------
# I. OPEN QUESTIONS  (extended from R234's 14 to 17 since R235-R247)
# ---------------------------------------------------------------------------

OPEN_QUESTIONS = [
    ("Q1", "Hittite L2 continuity LB-DB-coverage (~9%)",
     "R163/R165: 0/3 STRONG hits in LB DB.  R167 adversarial: "
     "posterior P(0/3 | p_true>=50%) ~ 13%; P(0/3 | p_true~10%) "
     "~ 73%.  Statistically UNDERDETERMINED.  Requires ~10x larger "
     "LB DB (~1000 entries from current ~100) to resolve.",
     "Inherited unchanged from R173/R185/R205/R234."),

    ("Q2", "PG-vs-Hattic share prior-sensitivity (+/-5pp)",
     "Estimates Hattic 29.5-38.9%, PG 29.5-34.0% across "
     "R155/R158/R164/R220.  R183/R184 phonotactic tests "
     "INDEPENDENTLY confirm BOTH; R230 intra-Crete shows shares "
     "are SITE-SPECIFIC.  R235/R237/R244 SITE-TYPE alignment shows "
     "PEAK/PORT favour Hattic+others, CAVE favours PG-exclusive.  "
     "Site-decomposed and SITE-TYPE-decomposed; headline shares "
     "~33% each apply to POOLED corpus.",
     "Refined by R220+R230+R235+R237+R244."),

    ("Q3", "SA-SA-RA deity-vs-title cognate undecidable from LA",
     "R148 deity-name; R151 productive title-suffix; R171 survives "
     "into Eteocretan; R183 Hattic reduplication marker; R196 4-hop "
     "Hassusara mediation 5/5.  R206 anchors SA-SA-RA family MM-IIA "
     "with 4 STRICT hits (BACKWARDS push).  Probably BOTH; LA-"
     "internally undecidable.",
     "Refined by R206; LA-internally undecidable."),

    ("Q4", "BH-FDR null at corpus level",
     "All R148/R157 STRICT tests fail BH-FDR alpha=0.05 individually. "
     "R210 composite Fisher / Stouffer SHOWS ensemble highly "
     "significant.  Feature, not bug.",
     "Refined by R210; unchanged at per-token level."),

    ("Q5", "Sumerian residual after R162",
     "R162 falsified Sumerian admin-commodity reading.  MA-RU "
     "survives in LB AND CM (R172).  R237 finds Sumerian at "
     "Palaikastro via Cyprus trade route (not Sumerian language "
     "claim; commodity transit).",
     "Refined by R237; no Sumerian language claim survives."),

    ("Q6", "No direct Hattusha-Crete link (R196 documents 4-hop)",
     "R196 documents Hops 1-3; Hop 4 INFERRED.  R220 P(Hattic-via-"
     "Miletus) = 29.64% (6.13%-73.10%).  R243 stratification of PG "
     "spine into AEG_ANAT-shared vs pure Aegean partly addresses: "
     "the AEG_ANAT layer is shared via Neolithic-farmer migration "
     "(~7000 BCE), not LBA Hattic-via-Miletus.",
     "Refined by R220+R243; Hop 4 still requires direct evidence."),

    ("Q7", "'Hattic' as proxy for North-Anatolian non-IE generally",
     "R154 noted Hattic and Hurrian produce comparable STRICT "
     "counts.  R183 reinforces typological signature is Hattic-"
     "marked but cannot distinguish Hattic-proper.  R196 4-hop "
     "routes via Hapalla (Hattic/Luwian borderlands).",
     "Inherited unchanged from R185."),

    ("Q8", "PG strong-marker absence (R184 typological)",
     "R184: NO LA HEAVY token carries canonical PG -nth-/-ss- "
     "suffix.  R230 Arkalochori PG-DOMINANT (weak markers).  R244 "
     "PG-EXCLUSIVE 4/5 criteria; cave-shrine older stratum.",
     "Refined by R230+R244; structural pattern stable."),

    ("Q9", "rho fragility under saturation",
     "R181/R182/R192 below +0.5 STRONG threshold.  R211/R212/R213 "
     "intra-family Type E tests also weak rho.  Reflects REAL "
     "cultural-historical differences.",
     "Refined by R211-R213; stable."),

    ("Q10", "R176 network model under-determination",
     "R176 best L1 loss=18.0; cult-vs-non-cult preservation 1.22x. "
     "Useful conceptual organiser only.",
     "Inherited from R185; unchanged."),

    ("Q11", "Type D requires substrate-death-as-vernacular (R203)",
     "R203 Elamite FAILED 3/5 criteria.  R204 Harappan partial "
     "confirms substrate-death requirement.  R242 ADDS: within Type "
     "D, sub-divide by REGISTER (divine erased, commodity "
     "transmitted).",
     "Refined by R242."),

    ("Q12", "Decipherment failure mode is structural, not data-limited",
     "R221/R223/R227 ALL show NO_PROGRESS / NO_LIFT.  R231 "
     "register dichotomy + R236 medium-content correlation jointly "
     "explain the structural block: two registers on two media, "
     "lexicons disjoint.  R238 A-TA-I-*301-WA-JA NO_READING is the "
     "best-case example: even with R157 phon=0.696 STRICT match, "
     "the -WA-JA ending and *301 sign are undeciphered.",
     "Refined by R236+R238 since R234."),

    ("Q13", "Cycladic LA density attenuation mechanism (R232)",
     "R232 pooled off-Crete cosine 0.92 to Crete-mean at 0.47x "
     "density.  Best-fit INTERMEDIATE.  R237 Palaikastro east-coast "
     "port-mediator partially answers the export-with-trade angle.",
     "Refined by R237; still open at per-site Bayesian decomposition."),

    ("Q14", "TU-RU-SA Tyrsenian (R224)",
     "R224 heuristic posterior 0.19.  R239 NULL CLUSTER: peak-"
     "hapax Tyrsenian-resonance rate (2.61%) NOT enriched vs "
     "non-peak control (2.58%), 1.01x.  TU-RU-SA stands alone "
     "as a perfect-skeleton outlier but the broader peak-sanctuary "
     "Tyrsenian cluster is rejected.",
     "Refined by R239; TU-RU-SA reduced to single-token outlier."),

    ("Q15", "Hattic submergence vs persistence apparent contradiction",
     "R240 timeline shows Hattic-as-cult-titles dies at LB.  R241 "
     "4-period anchor includes Hattic families surviving 28/28. "
     "R242 RESOLVES: REGISTER-SPLIT (divine register erased, "
     "commodity register transmitted).  NO genuine contradiction; "
     "both stand under refined scope.",
     "NEW since R234; RESOLVED by R242."),

    ("Q16", "PG-spine internal stratification",
     "R243 NEW: PG spine is NOT a single layer.  Aegean-Anatolian "
     "Neolithic (Athana, Damate, Diktynna; shared with Anatolian "
     "onomastica) vs pure Aegean (Dikte, Ida; Crete-internal). "
     "R247 aDNA two-layer is consistent: ancestral Anatolian-"
     "Neolithic-farmer demography vs Cretan-internal insular axis.",
     "NEW since R234; OPEN: per-family stratification beyond 5 "
     "named families requires comparative-Aegean / Anatolian-onomast "
     "data."),

    ("Q17", "Modern Cretan dialect 5th-period transmission integrity",
     "R245 68.8% substrate retention in modern Cretan dialect "
     "(10x standard Greek).  But: (a) Cretan endemics may be "
     "book-Greek reborrowings rather than unbroken dialect "
     "transmission; (b) reliance on Pangalos 1955-9 / "
     "Chatziioannis 1905-7 anthologies predates systematic dialect "
     "lexicography.  Methodologically weaker than LB-Classical chain.",
     "NEW since R234; OPEN at the dialect-vs-book-Greek transmission "
     "boundary."),
]


# ---------------------------------------------------------------------------
# J. CLOSURE RECOMMENDATIONS  (reaffirmed and extended)
# ---------------------------------------------------------------------------

RECOMMENDATIONS = [
    ("HIGH",
     "REAFFIRM FORMAL CLOSURE of the LinA substrate + language-"
     "replacement + Type D taxonomy program (5th time).",
     "R148-R247 has converged across 8 evidence streams. Closure "
     "first recommended at R205, reaffirmed at R234. The R235-R247 "
     "block has ADDED 13 new rounds and REFINED but NOT OVERTURNED "
     "any of the 4 robust claims. R241 4-period anchor 28/28 = 100%; "
     "R245 Modern Cretan 5th-period extension; R247 aDNA two-layer "
     "model; R236 medium-content correlation p<<1e-9; R242 "
     "register-split RESOLVES apparent R240/R241 contradiction; "
     "R243 stratifies PG spine; R237 confirms port-as-multi-"
     "substrate node. R210 composite p < 1e-300; R220 P(triple) = "
     "13.55%.  Further rounds yield diminishing returns absent NEW "
     "evidence streams: (a) new LA tablet find, (b) Anatolian-side "
     "decipherment, (c) LB DB expansion (Q1), (d) further Type D "
     "candidates, (e) systematic dialect lexicography for Q17."),

    ("HIGH",
     "Headline the 4 robust claims and 6 refinements.",
     "ROBUST CLAIMS (unchanged):\n"
     "  C1 LA-CORE is non-Greek, non-Anatolian-IE. H_NEO ~76% (R220).\n"
     "  C2 LA HEAVY contains heterogeneous PG + Hattic substrate "
     "(~33% each, +Luwian ~12%). R209 10-family inventory; R206/R207 "
     "back to MM IIB; R230 site-decomposed; R243 PG STRATIFIED.\n"
     "  C3 LA -> LB is a LANGUAGE REPLACEMENT event. R178 rho=+0.943; "
     "R210 composite p < 1e-300; 5 anti-profile controls PASS.\n"
     "  C4 LA->LB is sociolinguistic Type D. R242 SUB-DIVIDES by "
     "REGISTER (divine erased, commodity transmitted).\n"
     "\nREFINEMENTS:\n"
     "  R1 aDNA TWO-LAYER (R190 + R247): ancestral demographic "
     "anchor (~78% Anat-Neo / ~80% AEG_ANAT) + functional overlay.\n"
     "  R2 KN-vs-Mainland trade-vs-cult split (R186) + off-Crete "
     "extension (R232) + PORT mediator (R237) + MEDIUM-CONTENT "
     "correlation (R236).\n"
     "  R3 Type D requires substrate-DEATH as vernacular (R203); "
     "R242 register-split applies (divine vs commodity).\n"
     "  R4 Substrate microstructure: intra-Crete diversity (R230) "
     "+ SITE-TYPE alignment (R231/R235/R237/R244): peak multi, cave "
     "mono, port multi+trade, admin low.\n"
     "  R5 SUBSTRATE-RITUAL / ADMIN-SECULAR dichotomy (R231) + "
     "MEDIUM (STONE/CLAY) extension (R236) + register vs dialect "
     "(R229): three independent confirmations.\n"
     "  R6 PG-spine STRATIFIED (R243): Aegean-Anatolian Neolithic vs "
     "pure Aegean; 4-period anchor 28/28 (R241); 5th-period Modern "
     "Cretan dialect 68.8% (R245); ~3900-year longevity."),

    ("HIGH",
     "Fold R235-R247 into the 5 user-facing docs.",
     "STATE_R232 / R57 / R58 / R59 / R60 should be extended to "
     "STATE_R247. Add R235 Iouktas PARTIAL; R236 STONE/CLAY medium-"
     "content; R237 Palaikastro PORT; R238 A-TA-I-*301-WA-JA "
     "NO_READING; R239 hapax peak Tyrsenian NULL CLUSTER; R240 "
     "master timeline; R241 4-period anchor 28/28; R242 register-"
     "split; R243 PG-spine stratification; R244 Arkalochori PG-"
     "EXCLUSIVE; R245 Modern Cretan 5th period; R247 aDNA "
     "two-layer."),

    ("MEDIUM",
     "Treat R241 + R236 + R247 as the headline post-R234 publishable "
     "results.",
     "R241 LB-Classical 4-period anchor 28/28 (100% coverage; 7 "
     "families x 4 periods) STRONGLY STRENGTHENS R177's diachronic "
     "claim with reproducible per-period attestations. R236 "
     "STONE/CLAY medium-content correlation p << 1e-9 (substrate "
     "density 50x ratio) is a first-order structural fact about LA "
     "script engineering. R247 aDNA TWO-LAYER MODEL (ancestral "
     "demographic + functional overlay) RESOLVES the apparent "
     "contradiction between aDNA continuity (R190) and intra-Crete "
     "substrate heterogeneity (R230). All three are reviewer-"
     "friendly and reproducible from the published data."),

    ("MEDIUM",
     "Decipherment strategy refinement (Q12).",
     "Given R231 register dichotomy + R236 medium-content "
     "correlation + R238 A-TA-I-*301-WA-JA NO_READING, future "
     "decipherment must (a) attack ADMIN register independently on "
     "CLAY (R225/R226 functional-role inventory), (b) attack "
     "SUBSTRATE register on STONE via comparative data (Hattic, "
     "Pre-Greek, Luwian; R206-R208 anchors), (c) treat Khania as "
     "separate dialect (R229), (d) treat Cycladic LA as same lang "
     "at lower density (R232), (e) accept that cult-formula slots "
     "(like A-TA-I-*301-WA-JA, R238) may resist theonomic "
     "identification even with phon=0.696 STRICT matches. GA-style "
     "random-init full-corpus optimisation is structurally blocked."),

    ("MEDIUM",
     "Position LA->LB within the now 8-stream cross-belt typology.",
     "LA->LB now sits in a 6-event positive-control + 5-event "
     "negative-control + 3-event intra-family-decay-falsifier set, "
     "PLUS the SITE-TYPE alignment evidence (R235/R237/R244), "
     "MEDIUM-CONTENT correlation (R236), and 4-period anchor "
     "(R241). 8 evidence streams; R210 composite p < 1e-300."),

    ("LOW",
     "R245 Modern Cretan 5th period -- treat as evidential, not "
     "probative.",
     "R245 68.8% dialect substrate retention is striking (10x "
     "standard Greek) and adds a 5th period to R241. But Q17: "
     "dialect-vs-book-Greek transmission boundary is methodologically "
     "weaker. Use as supporting evidence for ~3900-year longevity, "
     "not as a load-bearing claim."),

    ("LOW",
     "Q1 Hittite L2 -- still the single most productive follow-up.",
     "Unchanged. Power calc at DB_size~1000 would give P(0/3)=0.37 "
     "even for p_true=0.5. Unlikely to overturn."),

    ("LOW",
     "Q12/Q13/Q14/Q15/Q16/Q17 are post-R234 additions; track but do "
     "not block closure.",
     "Q15 (Hattic apparent contradiction) RESOLVED by R242. "
     "Q12/Q13/Q14/Q16/Q17 are all refinements, none falsifies the "
     "consolidated model."),
]


# ---------------------------------------------------------------------------
# K. FORMATTING UTILITIES
# ---------------------------------------------------------------------------

def hr(ch: str = "=") -> str:
    return ch * 78


def wrap(text: str, width: int = 74, indent: str = "  ") -> Iterable[str]:
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            yield ""
            continue
        words = paragraph.split()
        line = indent
        for w in words:
            if len(line) + len(w) + 1 > width and line.strip():
                yield line.rstrip()
                line = indent + w + " "
            else:
                line += w + " "
        if line.strip():
            yield line.rstrip()


def fmt_lines(text: str, width: int = 74, indent: str = "  ") -> str:
    return "\n".join(wrap(text, width=width, indent=indent))


# ---------------------------------------------------------------------------
# L. DRIVER
# ---------------------------------------------------------------------------

def main() -> None:
    lines: list[str] = []
    p = lines.append

    # ---------- HEADER ----------
    p(hr("="))
    p("R248 -- FIFTH-LEVEL META-ANALYSIS  (R148-R247, 98 rounds)")
    p("Final consolidated picture of the LinA substrate + language-")
    p("replacement + Type D typology program.")
    p("Builds on R173/R185/R205/R234 by folding in R235-R247")
    p("(13 new analytic rounds since the 4th meta).")
    p(hr("="))
    p("")
    p(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    p("")
    p("Scope: 98 analytic rounds across five meta-levels.")
    p("  R173 = 1st meta-analysis (R148-R172, 25 rounds).")
    p("  R185 = 2nd meta-analysis (R148-R184, 36 rounds).")
    p("  R205 = 3rd meta-analysis (R148-R204, 57 rounds).")
    p("  R234 = 4th meta-analysis (R148-R232, 85 rounds).")
    p("  R248 = 5th meta-analysis (R148-R247, 98 rounds; +R235-R247).")
    p("")
    p("R235-R247 added (13 rounds, NEW since R234):")
    p("  - R235  Iouktas peak-sanctuary multi-substrate MCI=4/6 PARTIAL")
    p("  - R236  STONE vs CLAY medium-content correlation p<<1e-9")
    p("  - R237  Palaikastro multi-substrate port MCI=5/6 CONFIRMED")
    p("  - R238  A-TA-I-*301-WA-JA NO_READING (cult-formula slot)")
    p("  - R239  Hapax peak-sanctuary Tyrsenian NULL CLUSTER")
    p("  - R240  Master substrate-cult timeline (PG spine + Hattic")
    p("          submergence + Dark-Age tunnel)")
    p("  - R241  LB->Classical 4-period anchor 28/28 (100%)")
    p("  - R242  Hattic submergence REGISTER-SPLIT reconciliation")
    p("  - R243  PG spine STRATIFIED (AEG_ANAT vs pure Aegean)")
    p("  - R244  Arkalochori PG-EXCLUSIVE mono-token (4/5 criteria)")
    p("  - R245  Modern Cretan dialect 5th period 68.8% retention")
    p("  - R247  aDNA-substrate TWO-LAYER MODEL (ancestral+functional)")
    p("")

    # ---------- SECTION A: ROUND CATALOG + STATUS COUNTS ----------
    p(hr("="))
    p("A. ROUND CATALOG R148-R247  (status post-followup)")
    p(hr("="))
    p("")
    p(f"  {'rid':<6}{'status':<13}title")
    p("  " + "-" * 70)
    for rid, st, tt in ROUNDS:
        p(f"  {rid:<6}{st:<13}{tt}")
    p("")

    counts: dict[str, int] = {}
    for _, st, _ in ROUNDS:
        counts[st] = counts.get(st, 0) + 1
    p(f"  Status distribution (n={len(ROUNDS)}):")
    for st, n in sorted(counts.items(), key=lambda x: -x[1]):
        p(f"    {st:<11}: {n:>2}  ({100.0 * n / len(ROUNDS):4.1f}%)")
    p("")
    p("  Distribution by meta-level:")
    p("    R148-R172 (R173 block, n=25): 10 confirmed, 8 qualified,")
    p("                                  4 retracted/falsified, 1 open,")
    p("                                  +R173 self.")
    p("    R175-R184 (R185 additions, n=10): 8 confirmed, 2 qualified.")
    p("    R185-R204 (R205 additions, n=20): 12 confirmed, 7 qualified,")
    p("                                      1 falsified.")
    p("    R206-R232 (R234 additions, n=24): 15 confirmed, 6 qualified,")
    p("                                      3 open.")
    p("    R234-R247 (R248 additions, n=13): 8 confirmed, 4 qualified,")
    p("                                      1 falsified (R239).")
    p("")
    p("  Falsifiers fired (a feature, not a defect):")
    p("    R148  Hattic STRICT 29-hit deflated by R151.")
    p("    R149  Bayesian reroute self-retracted by R153.")
    p("    R161  Sumerian admin signal falsified by R162.")
    p("    R203  Elamite->OP Type D falsified -> refined mechanism.")
    p("    R239  Hapax peak-sanctuary Tyrsenian NULL CLUSTER falsified.")
    p("")
    p("  Open / underdetermined (require more data):")
    p("    R167  Hittite L2 continuity LB-DB-coverage.")
    p("    R221  GA v3 substrate-anchored decipherment NO_PROGRESS.")
    p("    R223  Admin-decipherment NO_PROGRESS attempt.")
    p("    R227  GA v4 cluster-constrained CONVERGENCE_NO_LIFT.")
    p("")

    # ---------- SECTION B: CONSOLIDATED MODEL ----------
    p(hr("="))
    p("B. CONSOLIDATED MODEL  (post-R247, 18 sub-claims)")
    p(hr("="))
    p("")
    section_order = [
        ("L0 CORE language identity:", "L0_core"),
        ("L1 substrate family relationship:", "L1_subst"),
        ("L2 substrate composition:", "L2_subst"),
        ("Arrival / origin chronology:", "arrival"),
        ("Diffusion route (Anatolia -> Crete):", "route"),
        ("Knossos-vs-Mainland transmission asymmetry:", "kn_vs_mainland"),
        ("LA -> LB transition:", "transition"),
        ("Demographic context:", "demographic"),
        ("Longevity / 5-period continuity:", "longevity"),
        ("Sociolinguistic typology:", "typology"),
        ("Intra-Crete substrate diversity:", "intra_crete_diversity"),
        ("Register vs dialect:", "register_vs_dialect"),
        ("Substrate-ritual / admin-secular dichotomy:", "dichotomy"),
        ("Off-Crete extension:", "off_crete"),
        ("SITE-TYPE alignment (NEW since R234):",
         "site_type_alignment"),
        ("PG-spine stratification (NEW since R234):",
         "pg_spine_stratification"),
        ("Modern Cretan 5th period (NEW since R234):",
         "modern_cretan_5th_period"),
        ("aDNA two-layer model (NEW since R234):", "adna_two_layer"),
        ("Evidence coherence:", "coherence"),
    ]
    for title, key in section_order:
        p(f"  {title}")
        p(fmt_lines(CONSOLIDATED_MODEL[key]))
        p("")
    p("  HEADLINE TUPLE  (joint modal, post-R247):")
    p("    L0   = H_NEO              (~76%, R220 joint posterior)")
    p("    L1   = H_TYR_GENETIC      (~53%, R220; R239 NULL CLUSTER)")
    p("    L2   = PG + Hattic blend  (~33% + ~29%; +Luwian ~12%)")
    p("    Trn  = REPLACEMENT (Type D + REGISTER-SPLIT, R242)")
    p("    Pop  = ELITE only (R190 + R247 ANCESTRAL+FUNCTIONAL two-layer)")
    p("    P(triple modal)           : 13.55% (~7x uniform 1.85%)")
    p("    Longevity                 : ~3900 yrs (MM IIB->Modern Cretan)")
    p("")

    # ---------- SECTION C: EVIDENCE STREAMS ----------
    p(hr("="))
    p("C. EIGHT EVIDENCE STREAMS")
    p(hr("="))
    p("")
    p("4 substantive + 1 diagnostic + 1 taxonomy + 1 SPATIAL_REGISTER + 1 SITE_TYPE.")
    p("SITE_TYPE is NEW since R234 and covers R231/R235/R236/R237/R239/R244/R247.")
    p("Each stream produces structurally different evidence.")
    p("")
    for name, rids in STREAMS.items():
        p(f"  STREAM: {name}  (n={len(rids)} rounds)")
        p(f"    rounds   : {', '.join(rids)}")
        p(fmt_lines("description : " + STREAM_DESCRIPTIONS[name],
                    width=72, indent="    "))
        p("")
    p("  Convergence: 8/8 streams support the consolidated model.")
    p("  No remaining stream contradicts.")
    p("")

    # ---------- SECTION D: CROSS-VALIDATION CHAIN ----------
    p(hr("="))
    p("D. CROSS-VALIDATION CHAIN  (positive + negative + intra-family)")
    p(hr("="))
    p("")
    p("R178 defined the substratum-loss profile (Toponym-Admin gap")
    p(">=+60pp, Spearman rho >=+0.5, chi^2 p<=0.05). By R215/R213")
    p("the chain has 6 positive controls + 5 negative controls + 3")
    p("intra-family weak-similarity tests. Unchanged in scope since R234.")
    p("")
    p(f"  {'event':<14}{'N':<5}{'top%':<7}{'adm%':<7}{'gap':<7}"
      f"{'rho':<10}{'verdict':<9}role")
    p("  " + "-" * 76)
    for ev, n, top, adm, gap, rho, verd, role in CROSSVAL:
        rho_s = f"{rho:+8.3f}" if rho is not None else "    n/a "
        p(f"  {ev:<14}{n:<5}{top:<7.1f}{adm:<7.1f}{gap:<+7.1f}"
          f"{rho_s:<10}{verd:<9}{role}")
    p("")

    p("Sub-chains:")
    p("")
    for title, members, note in CHAIN_STATUS:
        p(f"  [{title}]")
        p(f"    members: {', '.join(members)}")
        p(fmt_lines(note, width=72, indent="    "))
        p("")
    p("BOTTOM LINE: 14 cross-event tests + 7 4-period families +")
    p("STONE/CLAY medium test.")
    p("  6/6 positive controls show gap>=+60pp.")
    p("  5/5 negative controls show gap~0 (anti-profile, falsifier PASSES).")
    p("  3/3 intra-family decay tests show WEAK SIMILARITY.")
    p("  7/7 4-period anchor families show 4/4 chain (R241 100%).")
    p("  STONE/CLAY 50x density ratio (R236 z p=2.9e-70).")
    p("  R210 composite Fisher p < 1e-300; Stouffer Z p = 5.29e-23.")
    p("")

    # ---------- SECTION E: SOCIOLINGUISTIC TAXONOMY ----------
    p(hr("="))
    p("E. SOCIOLINGUISTIC TAXONOMY  (R199 + Type E + R242 register-split)")
    p(hr("="))
    p("")
    p("R199 defined 4 types of substrate-loss event. R211/R212/R213")
    p("introduced Type E (continuous-family decay). R242 SUB-DIVIDES")
    p("Type D by REGISTER (divine vs commodity uptake asymmetry).")
    p("")
    for typ, label, profile, exemplars, count, mechanism in TAXONOMY:
        p(f"  TYPE {typ}  --  {label}")
        p(f"    profile   : {profile}")
        p(f"    exemplars : {exemplars}")
        p(f"    sample    : {count}")
        p(fmt_lines("mechanism : " + mechanism, width=72, indent="    "))
        p("")

    p("  LA -> LB sits in TYPE D, with 3 confirmed cases + 1 partial +")
    p("  1 FALSIFIED + 3 Type E controls + R242 register-split (divine")
    p("  vs commodity register asymmetry within Type D).")
    p("")

    # ---------- SECTION F: INFO-THEORETIC CEILING ----------
    p(hr("="))
    p("F. INFO-THEORETIC CEILING  (updated, 8 events)")
    p(hr("="))
    p("")
    p("Approximate log-evidence (bits) per independent event:")
    p("")
    p(f"  {'event':<48}{'bits':>8}  source")
    p("  " + "-" * 70)
    total_bits = 0.0
    for ev, bits, src in CEILING_EVENTS:
        p(f"  {ev:<48}{bits:>8.1f}  {src}")
        total_bits += bits
    p("  " + "-" * 70)
    p(f"  {'TOTAL':<48}{total_bits:>8.1f}  bits log10 ~= "
      f"{total_bits / math.log2(10):.1f}")
    p("")
    p("Interpretation: combined log-evidence ~ 64 bits, equivalent to")
    p("Bayes factor > 1e19 vs the null 'no substrate, no replacement'.")
    p("R241 + R236 contribute +15.7 bits since R234. Caveat: events")
    p("are NOT all independent. Removing R178 (the reference event)")
    p("collapses the ceiling to ~50 bits, still well above any")
    p("reasonable evidential threshold for closure.")
    p("")

    # ---------- SECTION G: SUBSTRATE-BORROWING MODEL ----------
    p(hr("="))
    p("G. SUBSTRATE-BORROWING MODEL  (refined since R234)")
    p(hr("="))
    p("")
    bm_order = [
        ("Spatial concentration (R231/R236):", "spatial"),
        ("Register / medium / dialect (R229/R236/R242):", "register"),
        ("Off-Crete spread + port mediator (R232/R237):", "spread"),
        ("Intra-Crete + SITE-TYPE diversity (R230/R235-7/R244):",
         "diversity"),
        ("MM-II depth + PG stratification (R206/R207/R243):", "depth"),
        ("5-period longevity (R208/R241/R245):", "longevity"),
        ("SITE-TYPE alignment (NEW R235-R244):", "site_type"),
        ("PG-spine stratification (NEW R243):", "stratification"),
        ("Noise-floor + NO_READING refinement (R222/R224/R238/R239):",
         "noise_floor"),
    ]
    for title, key in bm_order:
        p(f"  {title}")
        p(fmt_lines(BORROWING_MODEL[key]))
        p("")

    # ---------- SECTION H: OPEN QUESTIONS ----------
    p(hr("="))
    p(f"H. OPEN QUESTIONS  (final pass, n={len(OPEN_QUESTIONS)})")
    p(hr("="))
    p("")
    for qid, title, body, status in OPEN_QUESTIONS:
        p(f"  {qid}.  {title}")
        p(fmt_lines(body, width=72, indent="      "))
        p(f"      [status: {status}]")
        p("")

    p("Open-questions summary:")
    p("  - 7 inherited unchanged from R234 (Q1, Q4, Q7, Q9, Q10).")
    p("  - 7 inherited and refined by R235-R247:")
    p("      Q2 (PG-vs-Hattic) -- SITE-TYPE-decomposed (R235/R237/R244).")
    p("      Q3 (SA-SA-RA) -- unchanged from R206 backwards-push.")
    p("      Q5 (Sumerian) -- R237 commodity transit via Cyprus.")
    p("      Q6 (Hattusha-Crete) -- R243 stratifies AEG_ANAT vs pure.")
    p("      Q8 (PG markers) -- R244 Arkalochori PG-EXCLUSIVE refines.")
    p("      Q11 (substrate-death) -- R242 register-split adds.")
    p("      Q12 (decipherment failure) -- R236+R238 reinforce.")
    p("      Q13 (Cycladic) -- R237 partial port-mediator answer.")
    p("      Q14 (TU-RU-SA Tyrsenian) -- R239 NULL CLUSTER reduces.")
    p("  - 3 NEW since R234:")
    p("      Q15 Hattic submergence vs persistence apparent contradiction")
    p("          (RESOLVED by R242 register-split).")
    p("      Q16 PG-spine internal stratification (R243 partial; OPEN")
    p("          at per-family beyond 5 named).")
    p("      Q17 Modern Cretan dialect 5th-period transmission integrity")
    p("          (R245; OPEN at dialect-vs-book-Greek boundary).")
    p("")
    p("  NONE of the open questions falsifies the consolidated model.")
    p("  All are refinements at per-token / per-quantification /")
    p("  per-mechanism / per-period level.")
    p("")

    # ---------- SECTION I: CLOSURE RECOMMENDATIONS ----------
    p(hr("="))
    p("I. CLOSURE RECOMMENDATIONS")
    p(hr("="))
    p("")
    for prio, title, body in RECOMMENDATIONS:
        p(f"  Recommendation [{prio}]: {title}")
        p(fmt_lines(body, width=72, indent="      "))
        p("")

    # ---------- SECTION J: HEADLINE ----------
    p(hr("="))
    p("J. HEADLINE  --  R148-R247 FORMAL PROGRAM CLOSURE REAFFIRMED (5th)")
    p(hr("="))
    p("")
    p("The Linear A substrate + language-replacement + Type D typology")
    p("program has converged across 98 rounds and 5 meta-levels.")
    p("R248 REAFFIRMS the formal closure first recommended at R205,")
    p("then reaffirmed at R234. The R235-R247 block REFINES but does")
    p("NOT OVERTURN any of the 4 robust claims.")
    p("")
    p("4 ROBUST CLAIMS (priority order, all multi-stream corroborated):")
    p("")
    p("  C1.  LA-CORE is non-Greek and non-Anatolian-IE.")
    p("       H_NEO joint posterior ~76% (R220).")
    p("")
    p("  C2.  LA HEAVY contains HETEROGENEOUS PG + Hattic substrate")
    p("       (~33% PG, ~33% Hattic, ~12% Luwian) corroborated 4 ways:")
    p("       (a) lexical Bayesian (R158/R220); (b) phonotactic markers")
    p("       (R183/R184); (c) geographic peak-sanctuary overlap (R168);")
    p("       (d) diachronic 5-period continuity (R177/R208/R241/R245).")
    p("       PG spine STRATIFIED into Aeg-Anat-Neolithic vs pure Aeg.")
    p("")
    p("  C3.  LA -> LB IS A LANGUAGE REPLACEMENT EVENT.")
    p("       R178 substratum-loss rho=+0.943; +80pp Toponym-Admin gap;")
    p("       R210 composite Fisher p < 1e-300; Stouffer Z p = 5.29e-23.")
    p("       5 anti-profile controls PASS (R179/R195/R197/R215 + Type E).")
    p("")
    p("  C4.  LA -> LB IS SOCIOLINGUISTIC TYPE D + REGISTER-SPLIT.")
    p("       3 confirmed cases + 1 partial + 1 falsified (R203).")
    p("       R242 sub-divides Type D by REGISTER: divine register")
    p("       erased, commodity register transmitted.")
    p("")
    p("6 REFINEMENTS (post-R234 expansions):")
    p("")
    p("  R1.  aDNA TWO-LAYER MODEL (R190 + R247): ancestral demographic")
    p("       (~78% Anat-Neo / ~80% AEG_ANAT spine) + functional overlay.")
    p("")
    p("  R2.  CHANNEL/MEDIUM/PORT expansions: KN-vs-Mainland (R186)")
    p("       + Cycladic off-Crete (R232) + STONE/CLAY (R236)")
    p("       + Palaikastro port-mediator (R237).")
    p("")
    p("  R3.  Type D substrate-DEATH-as-vernacular (R203) + R242")
    p("       register-split (divine vs commodity).")
    p("")
    p("  R4.  SITE-TYPE alignment (R231/R235/R237/R244): peak multi,")
    p("       cave mono, port multi+trade, admin low-density.")
    p("")
    p("  R5.  THREE-LAYER REGISTER STRUCTURE: spatial (R231), medium")
    p("       (R236), dialect (R229) -- three independent confirmations.")
    p("")
    p("  R6.  PG-spine STRATIFIED (R243) + 4-period anchor 28/28 (R241)")
    p("       + 5th-period Modern Cretan 68.8% (R245); ~3900-year")
    p("       longevity.")
    p("")
    p("R220 joint Bayesian P(triple) = 13.55% (~7x uniform).")
    p("R210 composite Fisher p < 1e-300; Stouffer Z p = 5.29e-23.")
    p("R241 4-period anchor 28/28 = 100%; R236 STONE/CLAY z p = 2.9e-70.")
    p("Info-theoretic ceiling: ~64 bits (Bayes factor > 1e19 vs null).")
    p("")
    p("CLOSURE RECOMMENDATION REAFFIRMED FOR THE 5TH TIME.")
    p("Further rounds yield diminishing returns absent NEW evidence")
    p("streams: (a) new LA tablet, (b) Anatolian-side decipherment,")
    p("(c) LB DB expansion, (d) further Type D candidates,")
    p("(e) systematic Cretan dialect lexicography.")
    p("")
    p(hr("="))
    p("END  R248  --  FIFTH-LEVEL META-ANALYSIS  (R148-R247, 98 rounds)")
    p(hr("="))
    p("")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"WROTE {OUT}  ({len(lines)} lines)")


if __name__ == "__main__":
    main()
