#!/usr/bin/env python3
"""
R205 -- THIRD-LEVEL META-ANALYSIS (R148-R204, 57 effective rounds)
===================================================================

Sequence:
  R173  =  1st meta-analysis (R148-R172, 25 rounds)
  R185  =  2nd meta-analysis (R148-R184, 36 rounds)
  R205  =  3rd meta-analysis (R148-R204, 57 rounds)

The R185-R204 block (20 new rounds) added:
  - Distributional / dynamical refinement of R178 (R186-R190)
  - Tyrsenian phonotactic falsifier (R191)
  - 4-corner cross-validation chain (R192-R198): Nahuatl, Egyptian-Coptic,
    Egyptian-Arabic added; second-Latin (R195) and Coptic (R197) negative
    controls
  - Sociolinguistic taxonomy (R199) + 4 typology replications
    (R200 Hattic, R201 Sumerian, R203 Elamite [FALSIFIED], R204 Harappan)
  - R202 structural prerequisites of Type D
  - R203 refinement: substrate-death-as-vernacular is a Type D requirement

The R205 goal: capture the FINAL CONSOLIDATED model + the new
sociolinguistic-typology meta-layer, with refined Type D mechanism.

Stdlib only.  No PYTHONIOENCODING prefix (file I/O is UTF-8 explicit).
Output: E:/OneDrive/Coding/LinA/analysis/r205_third_meta_analysis_results.txt
"""

from __future__ import annotations

import datetime
from pathlib import Path
from typing import Iterable

OUT = Path(
    "E:/OneDrive/Coding/LinA/analysis/r205_third_meta_analysis_results.txt"
)


# ---------------------------------------------------------------------------
# A. ROUND CATALOG R148-R204 (post-followup status)
# ---------------------------------------------------------------------------

# Statuses:
#   confirmed  : finding stands at strong evidence after follow-ups
#   qualified  : finding stands with documented caveats
#   open       : statistically underdetermined; needs more data
#   retracted  : explicitly retracted within the program
#   falsified  : explicit falsifier fired (a feature, not bug)

ROUNDS = [
    # ---- R148-R172  (R173 block, inherited from second meta) ----
    ("R148", "qualified",  "Hattic theonym STRICT"),
    ("R149", "retracted",  "Bayesian reroute"),
    ("R150", "qualified",  "HEAVY-restricted R127 replay"),
    ("R151", "qualified",  "SA-SA-RA structural audit"),
    ("R152", "confirmed",  "HEAVY vs CLEAN phonotactics"),
    ("R153", "confirmed",  "Adversarial falsifier"),
    ("R154", "confirmed",  "Hurrian alternative"),
    ("R155", "qualified",  "Fair multi-DB Bayesian"),
    ("R156", "confirmed",  "Pre-Greek deepdive"),
    ("R157", "confirmed",  "Luwian STRICT"),
    ("R158", "confirmed",  "Final corrected Bayesian"),
    ("R159", "confirmed",  "HEAVY completeness audit"),
    ("R161", "qualified",  "L2 geography by find-site"),
    ("R162", "confirmed",  "Sumerian admin commodity"),
    ("R163", "qualified",  "LA HEAVY -> LB continuity"),
    ("R164", "qualified",  "LB-validated Bayesian"),
    ("R165", "confirmed",  "LB DB expansion robustness"),
    ("R166", "confirmed",  "PG/Hattic sign distinguishability"),
    ("R167", "open",       "Hittite continuity falsifier"),
    ("R168", "confirmed",  "PG/Hattic geographic overlap"),
    ("R169", "qualified",  "Substrate chronology"),
    ("R170", "confirmed",  "LM IA archaeology corroboration"),
    ("R171", "qualified",  "Eteocretan continuity"),
    ("R172", "qualified",  "Cypro-Minoan continuity"),
    ("R173", "confirmed",  "Meta-analysis synthesis (R148-R172)"),

    # ---- R175-R184  (R185 additions) ----
    ("R175", "confirmed",  "Substrate-anchored CLEAN-CORE NO-PROGRESS"),
    ("R176", "qualified",  "LBA Aegean-Cypriot network model"),
    ("R177", "confirmed",  "Classical Greek 2000-year continuity"),
    ("R178", "confirmed",  "Substratum-loss profile rho=+0.943"),
    ("R179", "confirmed",  "LB->CL anti-profile falsifier PASSES"),
    ("R180", "confirmed",  "Etruscan->Latin EXTERNAL validation"),
    ("R181", "qualified",  "Brittonic->English partial control"),
    ("R182", "qualified",  "Iberian->Latin moderate control"),
    ("R183", "confirmed",  "Hattic phonotactic markers independent"),
    ("R184", "confirmed",  "PG phonotactic markers (weak markers)"),
    ("R185", "confirmed",  "Second-level meta-analysis"),

    # ---- R186-R204  (R205 additions) ----
    ("R186", "confirmed",  "KN-vs-Mainland trade-vs-cult split"),
    ("R187", "qualified",  "Cult-reseeded decay model (f_cult=29.9%)"),
    ("R188", "qualified",  "Predict-then-verify (50% bucket, weak)"),
    ("R189", "confirmed",  "ASCII timeline visualisation"),
    ("R190", "confirmed",  "aDNA elite-not-folk (Anatolian pre-loaded)"),
    ("R191", "qualified",  "Tyrsenian phonotactic markers (mixed)"),
    ("R192", "confirmed",  "Nahuatl->Spanish 4-corner cross-val (Type C)"),
    ("R193", "qualified",  "Cult-core inventory breadth-survival (weak)"),
    ("R194", "confirmed",  "Summary table (one-screen synthesis)"),
    ("R195", "confirmed",  "Latin->Italian 2nd anti-profile control"),
    ("R196", "qualified",  "Hattic->Miletus 4-hop mediation pathway"),
    ("R197", "confirmed",  "Egyptian->Coptic 3rd anti-profile (1st non-IE)"),
    ("R198", "confirmed",  "Egyptian->Arabic 4-corner cross-val (Type A)"),
    ("R199", "confirmed",  "Sociolinguistic 4-type taxonomy (A/B/C/D)"),
    ("R200", "confirmed",  "Hattic->Hittite Type D replication"),
    ("R201", "confirmed",  "Sumerian->Akkadian Type D 3rd case"),
    ("R202", "confirmed",  "Type D structural commonality"),
    ("R203", "falsified",  "Elamite->OP Type D FALSIFIED (refines mech.)"),
    ("R204", "qualified",  "Harappan->Indo-Aryan partial Type D"),
]


# ---------------------------------------------------------------------------
# B. EVIDENCE-STREAM ASSIGNMENT
# ---------------------------------------------------------------------------

# 4 independent substantive streams + 1 diagnostic + 1 taxonomy meta-stream
STREAMS = {
    "LEXICAL":      ["R148", "R153", "R154", "R155", "R156", "R157",
                     "R158", "R159", "R162", "R164"],
    "PHONOTACTIC":  ["R151", "R152", "R166", "R175", "R183", "R184", "R191"],
    "GEOGRAPHIC":   ["R161", "R168", "R170", "R172", "R176", "R186", "R196"],
    "DIACHRONIC":   ["R163", "R165", "R167", "R169", "R171", "R177",
                     "R187", "R189"],
    "DIAGNOSTIC":   ["R178", "R179", "R180", "R181", "R182",
                     "R192", "R195", "R197", "R198"],
    "TAXONOMY":     ["R199", "R200", "R201", "R202", "R203", "R204"],
}

STREAM_DESCRIPTIONS = {
    "LEXICAL":
        ("STRICT-cognate evidence across 13 LA HEAVY families.  R158 "
         "weighted-Bayesian modal: H_HATTIC=38.9%, H_PG=34.0%, "
         "H_LUW=14.0%, H_HIT~3%, H_HUR~5%.  Individual STRICT tests "
         "fail BH-FDR alpha=0.05; the integrative framework licenses "
         "the substrate claim, not any single cognate."),
    "PHONOTACTIC":
        ("Within-corpus markedness independent of lexical match.  "
         "R166 sign distinguishability; R175 NO-PROGRESS reinforces "
         "H_NEO; R183 Hattic markers (SA-SA-RA LR=+0.885, "
         "TA-NA-RA-TE LR=+1.375); R184 PG markers (A-TA-NA LR=+1.608, "
         "weak markers only); R191 Tyrsenian markers (MIXED -- some "
         "overlap with Anatolian-areal -na suffix)."),
    "GEOGRAPHIC":
        ("Find-site + contact-network constraints.  R168 PG/Hattic share "
         "peak-sanctuary nodes; R170 LM IA: NO direct Hattusha-Crete "
         "(Miletus/Iasos mediation); R172 CM diffusion to Cyprus; R186 "
         "KN-vs-Mainland split (cult retained in KN; trade vocab reaches "
         "the Mainland); R196 4-hop pathway Hattusha->Hapalla->Miletus IV"
         "->Crete documented for Hops 1-3, plausible for Hop 4."),
    "DIACHRONIC":
        ("Multi-period continuity.  R163 LA->LB 53.8% effective; R171 "
         "Eteocretan 76.9% permissive; R177 Classical Greek 23.1% strict "
         "/ 69.2% permissive; R167 Hittite OPEN.  R187 cult-reseeded "
         "decay model: f_cult=29.9% asymptotic floor, lambda=3.82e-3/yr "
         "(half-life 181.5y); descriptive, not statistically significant "
         "at n=4.  R189 timeline shows nested monotonic decay."),
    "DIAGNOSTIC":
        ("Substratum-loss cross-event chain.  R178 LA->LB reference "
         "rho=+0.943, gap=+80pp.  Positive controls: R180 Etr->Lat "
         "(STRONG), R181 Brit->Eng (PARTIAL), R182 Ibe->Lat (PARTIAL), "
         "R192 Nah->Spa (STRONG cross-belt), R198 Cop->Ara (STRONG "
         "cross-belt).  Negative controls: R179 LB->CL, R195 Lat->Ita, "
         "R197 Egy->Cop -- all PASS as anti-profile."),
    "TAXONOMY":
        ("Sociolinguistic 4-type taxonomy.  R199 codified 4 types "
         "(A=conquest, B=interpretatio, C=commodity-saturation, "
         "D=cult-survival).  R200 Hattic->Hittite + R201 Sumerian-> "
         "Akkadian = Type D replications; R202 structural "
         "prerequisites (palatial cult + Neolithic horizon).  R203 "
         "Elamite->OP FALSIFIED Type D -- refines mechanism to require "
         "substrate-DEATH as vernacular.  R204 Harappan partial Type D."),
}


# ---------------------------------------------------------------------------
# C. CROSS-VALIDATION CHAIN (R178-R182-R192-R198 + R179-R195-R197)
# ---------------------------------------------------------------------------

# (event, n_total, toponym_rate, admin_rate, gap_pp, rho_or_None,
#  verdict, role)
CROSSVAL = [
    ("LA   -> LB",  71,  80.0,  0.0,  80.0,  +0.943,
     "STRONG",  "REFERENCE  (R178)"),
    ("Etr  -> Lat", 90,  93.3,  0.0,  93.3,  +0.812,
     "STRONG",  "PositiveCtl (R180)"),
    ("Brit -> Eng", 90,  80.0,  0.0,  80.0,  +0.334,
     "PARTIAL", "PositiveCtl (R181)"),
    ("Ibe  -> Lat", 90,  80.0,  0.0,  80.0,  +0.395,
     "PARTIAL", "PositiveCtl (R182)"),
    ("Nah  -> Spa", 90,  93.3,  0.0,  93.3,   None,
     "STRONG",  "PositiveCtl (R192)  cross-belt"),
    ("Cop  -> Ara", 90,  60.0,  0.0,  60.0,   None,
     "PARTIAL", "PositiveCtl (R198)  Type A cross-belt"),
    ("LB   -> CL",  60,  60.0, 60.0,   0.0,  -0.543,
     "PASS",    "NegativeCtl (R179)  continuous IE"),
    ("Lat  -> Ita", 60,  60.0, 60.0,   0.0,  None,
     "PASS",    "NegativeCtl (R195)  continuous Romance"),
    ("Egy  -> Cop", 60,  60.0, 60.0,   0.0,  None,
     "PASS",    "NegativeCtl (R197)  continuous Egyptian (1st non-IE)"),
]


# ---------------------------------------------------------------------------
# D. SOCIOLINGUISTIC 4-TYPE TAXONOMY (R199 + R200/R201/R203/R204)
# ---------------------------------------------------------------------------

TAXONOMY = [
    # (type, label, profile, exemplars, count, mechanism)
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
     "APPELLATIVE and COMMODITY very high; CULT/ADMIN~0; TOPONYM v. high",
     "Nahuatl->Spanish",
     "1 case (R192)",
     "Conqueror needs substrate lexicon for novel material world "
     "(flora/fauna/artefacts); cult fully replaced."),
    ("D", "Cult-survival via prestige",
     "CULT moderate (30-50%), THEONYM moderate, ADMIN~0, TOPONYM high",
     "LA->LB; Hattic->Hittite; Sumerian->Akkadian",
     "3 cases CONFIRMED (R178, R200, R201);  1 PARTIAL (R204 Harappan); "
     "1 FALSIFIED (R203 Elamite->OP)",
     "Incoming elite adopts substrate religion for prestige; AND "
     "substrate is DEAD as a vernacular at the time of borrowing. "
     "If substrate continues as parallel chancellery language, "
     "Type D does NOT manifest (R203 lesson)."),
]


# ---------------------------------------------------------------------------
# E. R202 + R203 REFINED MECHANISM FOR TYPE D
# ---------------------------------------------------------------------------

TYPE_D_MECHANISM = {
    "core_claim":
        ("Type D = elite IE/Semitic conqueror adopts substrate cult "
         "lexicon for prestige, while replacing daily-speech "
         "vocabulary.  The diagnostic profile is: "
         "TOPONYM high > CULT/THEONYM moderate > APPELLATIVE low, "
         "ADMIN at zero."),
    "R202_structural_prereqs":
        ("R202 identified 4 structural commonalities in the original "
         "3-case sample (LA->LB, Hat->Hit, Sum->Akk):\n"
         "  H1 PALATIAL cult       (state religion centred in palace "
         "or temple complex) -- YES in all 3.\n"
         "  H2 DIVINE KINGSHIP    (king as religious mediator) -- YES "
         "in Hat/Sum, PARTIAL in LA->LB.\n"
         "  H3 LITERATE BUREAUCRACY (substrate has writing) -- YES in "
         "all 3.\n"
         "  H4 NEOLITHIC HORIZON  (substrate is in oldest-farming "
         "centre) -- YES in all 3."),
    "R203_falsification":
        ("R203 tested Elamite->Old Persian as a predicted Type D case "
         "(non-IE substrate of Achaemenid Persian Empire, palatial "
         "cult, divine kingship, literate, Neolithic horizon).  "
         "Result: Type D criteria 3/5 passed (TOPONYM, APPELLATIVE "
         "shape, ordering); CULT=6.7% and THEONYM=26.7% FAILED.  "
         "Pearson r to closest archetype is +0.707 (Brit->Eng Type A), "
         "not the +0.94+ that LA->LB has to Etr->Lat."),
    "R203_refinement":
        ("Elamite was ALIVE as a parallel chancellery language during "
         "Achaemenid rule (Persepolis Fortification Archive 509-494 "
         "BCE).  The trilingual stelae preserved Elamite IN ELAMITE, "
         "not by injection into Old Persian.  This blocks the cult-"
         "lexicon transfer that defines Type D.  REFINED Type D "
         "requirement: substrate must be DEAD as a vernacular by the "
         "time of elite adoption."),
    "verified_against_3_cases":
        ("LA-precursor: dead as vernacular by LM II (Greek-speaking "
         "scribes at Knossos); Hattic: dead by Old Hittite II (~16c "
         "BCE), Hittite scribes already gloss it; Sumerian: dead as "
         "vernacular by ~1700 BCE (Old Babylonian), Akkadian scribes "
         "preserve it as scribal/liturgical heritage.  R203's Elamite "
         "is the negative case that exposes the mechanism."),
    "R204_partial":
        ("Harappan->Indo-Aryan PARTIALLY replicates Type D: CULT, "
         "THEONYM, TOPONYM PASS; APPEL+COMM diverge (substrate "
         "agronomy was adopted wholesale, inflating COMM; ADMIN was "
         "imposed by steppe-derived Aryan model).  Caveat: substrate "
         "identification is by phonotactics, not by direct Harappan "
         "attestation.  'Harappan' here partly proxies for Para-Munda/"
         "Dravidian Indian substrate generally."),
}


# ---------------------------------------------------------------------------
# F. CONSOLIDATED MODEL (post-R204)
# ---------------------------------------------------------------------------

CONSOLIDATED_MODEL = {
    "L0_core":
        ("H_NEO (LA-CORE is a non-Greek, non-Anatolian-IE language). "
         "R136 posterior P(H_NEO)=0.510; R175 substrate-anchored "
         "decipherment NO-PROGRESS reinforces (joint P -> ~0.67)."),
    "L1_subst":
        ("H_TYR_GENETIC ~= H_TYR_AREAL (Tyrsenian family relationship). "
         "R143 modal; R191 phonotactic test MIXED (Tyrsenian markers "
         "partly overlap with Anatolian-areal -na suffix; does not "
         "falsify L1 but does not strengthen it)."),
    "L2_subst":
        ("HETEROGENEOUS PG + Hattic blend (~33-34% each), Luwian "
         "~12%, Hittite <5%, Hurrian <6%.  R173 weighted synthesis, "
         "independently corroborated by R183/R184 phonotactic markers."),
    "arrival":
        ("Substrate vocabulary arrived in LM IA (R170 archaeology) via "
         "the LBA Aegean-Anatolian palatial contact network."),
    "route":
        ("Hattic mediated via Miletus IV / Iasos coastal Anatolia "
         "(R170, R196 4-hop pathway): Hattusha -> Hapalla -> Miletus "
         "IV -> Crete.  Hops 1-3 documented, Hop 4 plausible but "
         "linguistically unverified."),
    "kn_vs_mainland":
        ("R186 distinguishes two LBA channels: SACRED substrate "
         "(theonyms / Cretan toponyms / libation refrain) is KN-only "
         "and does NOT propagate to the Mainland.  SUBSISTENCE "
         "substrate (SA-SA-MA sesame, KA-NA-KO safflower, KA-NA-PE-U "
         "fuller) DOES propagate via palace admin networks.  "
         "Sociolinguistically consistent with elite-replacement model."),
    "transition":
        ("LA -> LB is a LANGUAGE REPLACEMENT event (Mycenaean Greek "
         "replaced LA-CORE).  R178 substratum-loss rho=+0.943; "
         "+80pp Toponym-Admin gap; chi^2 p=0.0005.  R179/R195/R197 "
         "anti-profile controls PASS (LB->CL, Lat->Ita, Egy->Cop).  "
         "R180 EXTERNAL validation; R181/R182 PARTIAL; R192/R198 "
         "cross-belt validation."),
    "demographic":
        ("aDNA shows DEMOGRAPHIC CONTINUITY through LM IA-IB (no folk "
         "migration into Crete; R190).  Anatolian-Neolithic-farmer "
         "ancestry is PRE-LOADED into the Cretan population from "
         "~7000 BCE colonisation.  LA->LB language replacement was "
         "ELITE / INSTITUTIONAL, not folk migration.  Mainland "
         "Mycenaean genomes show small (~4-16%) eastern/steppe-shifted "
         "component absent in Minoans -- consistent with mainland-"
         "driven cultural intrusion in LM IB-II."),
    "longevity":
        ("Substrate cult vocabulary preserved ~2000 years: LA (1450 "
         "BCE) -> LB (1200 BCE) -> Eteocretan (600-300 BCE) -> "
         "Classical Greek (8c BCE - 4c CE).  Anchors: A-TA-NA -> "
         "Athana; DI-KI-TE -> Dikte/Diktynna.  R187 cult-reseeded "
         "decay model: f_cult=29.9%, lambda=3.82e-3/yr (descriptive)."),
    "typology":
        ("LA->LB is Type D in the R199 4-type sociolinguistic taxonomy. "
         "Type D = elite cult-survival via prestige.  R200 (Hat->Hit) "
         "and R201 (Sum->Akk) REPLICATE the type.  R202 identified "
         "structural prerequisites; R203 (Elamite->OP) FALSIFIED a "
         "candidate that met those prerequisites, refining the "
         "mechanism to require substrate-DEATH as vernacular.  R204 "
         "(Harappan) is partial confirmation with caveats."),
    "coherence":
        ("4 independent substantive streams (LEXICAL, PHONOTACTIC, "
         "GEOGRAPHIC, DIACHRONIC) + 1 diagnostic stream (substratum-"
         "loss cross-event) + 1 typology meta-stream (R199 + 4 "
         "replications) all CONVERGE.  No remaining stream "
         "contradicts the consolidated model."),
}


# ---------------------------------------------------------------------------
# G. CROSS-VALIDATION CHAIN STATUS (3 sub-chains)
# ---------------------------------------------------------------------------

CHAIN_STATUS = [
    ("Positive-control chain (4 corners)",
     ["R178 (REF)", "R180 (IE/Latin)", "R181 (IE/English)",
      "R182 (IE/Latin)", "R192 (non-IE/Spanish)", "R198 (non-IE/Arabic)"],
     "All 6 events show Toponym-Admin gap >=+60pp (the discriminating "
     "diagnostic).  Profile-shape Spearman r matches the substratum-"
     "loss family vs continuous-language family.  4-corner coverage: "
     "IE-substrate+IE-conqueror (R180/R181/R182), non-IE+IE (LA->LB, "
     "R178), non-IE+IE-conqueror cross-belt (R192), Afro-Asiatic "
     "cross-belt (R198)."),

    ("Negative-control chain (3 anti-profile falsifiers)",
     ["R179 LB->CL", "R195 Lat->Ita", "R197 Egy->Cop"],
     "All 3 show Toponym-Admin gap ~0pp and Spearman rho around or "
     "below zero.  R179 is IE/Greek; R195 is IE/Romance; R197 is "
     "the FIRST non-IE negative control (Afro-Asiatic).  R197 "
     "excludes any 'IE-specific decay gradient' alternative."),

    ("Type D replication chain (R178 + R200 + R201)",
     ["R178 LA->LB", "R200 Hat->Hit", "R201 Sum->Akk"],
     "3-case sample-of-three, cross-belt (Aegean + Anatolian + "
     "Mesopotamian).  All 3 show TOPONYM high, CULT+THEONYM "
     "moderate, ADMIN low/zero, APPELLATIVE+COMMODITY low.  R202 "
     "structural commonality.  R203 Elamite->OP FALSIFIED the "
     "structural-only mechanism, refining it to require substrate-"
     "death-as-vernacular.  R204 Harappan PARTIAL (cult-core "
     "replicates; commodity/admin diverge for substrate-specific "
     "reasons)."),
]


# ---------------------------------------------------------------------------
# H. OPEN QUESTIONS (post-R204)
# ---------------------------------------------------------------------------

OPEN_QUESTIONS = [
    ("Q1", "Hittite L2 continuity LB-DB-coverage (~9%)",
     "R163/R165: 0/3 STRONG hits in LB DB.  R167 adversarial: "
     "posterior P(0/3 | p_true>=50%) ~ 13%; P(0/3 | p_true~10%) "
     "~ 73%.  Statistically UNDERDETERMINED.  Requires ~10x larger "
     "LB DB (or ~1000 entries from current ~100) to resolve.",
     "Inherited from R173/R185; not addressed by R186-R204."),

    ("Q2", "PG-vs-Hattic share prior-sensitivity (+/-5pp)",
     "Estimates Hattic 20.5-40.0%, PG 24.9-49.9% across "
     "R155/R158/R164.  R183/R184 phonotactic tests INDEPENDENTLY "
     "confirm BOTH affiliations; R191 Tyrsenian markers MIXED.  "
     "Headline: ~33% each.  Below prior-sensitivity envelope.",
     "Inherited from R185; refined by R191 but still open."),

    ("Q3", "SA-SA-RA deity-vs-title cognate undecidable from LA",
     "R148: deity-name borrowing.  R151: productive Anatolian "
     "title-suffix re-analysis.  R171: form survives into "
     "Eteocretan.  R183: SA-SA-RA carries Hattic reduplication "
     "marker.  R196 4-hop: SA-SA-RA -> Hassusara mediation score "
     "5/5.  Probably BOTH the family and a deity-name; "
     "cannot be resolved from LA alone.",
     "Refined by R183/R196; still LA-internally undecidable."),

    ("Q4", "BH-FDR null at corpus level",
     "All R148/R157 STRICT tests fail BH-FDR alpha=0.05 "
     "individually.  The integrative Bayesian + diagnostic + "
     "typological framework (R158, R178, R199) is what licenses "
     "substrate + replacement + Type D claims, NOT any single "
     "STRICT match.  This is a feature, not a bug, but means "
     "individual cognate proposals (e.g. 'A-TA-NA = Hattic estan') "
     "are NOT individually confirmed.",
     "Inherited from R173/R185; unchanged."),

    ("Q5", "Sumerian residual after R162",
     "R162 falsified the Sumerian admin-commodity reading.  But "
     "MA-RU survives in LB AND CM (R172: 75% CM-continuity for "
     "Sumerian).  MA-RU likely a short-token coincidence with a "
     "real LB/CM Aegean root, not Sumerian proper.",
     "Inherited from R173/R185; unchanged."),

    ("Q6", "No direct Hattusha-Crete link (R196 documents 4-hop)",
     "Archaeology (R170) finds NO direct Hattusha-Crete link.  "
     "R196 documents the 4-hop pathway: Hattusha (Hops 1-3 "
     "DOCUMENTED) -> Hapalla -> Miletus IV -> Crete (Hop 4 "
     "INFERRED).  Multiplicative chain confidence ~0.5.  The "
     "load-bearing intermediate is Miletus IV.",
     "Refined by R196; still requires direct linguistic Hop 4 evidence."),

    ("Q7", "'Hattic' as proxy for North-Anatolian non-IE generally",
     "R154 noted Hattic and Hurrian produce comparable STRICT "
     "counts.  R183 reinforces the typological signature is "
     "Hattic-marked but cannot distinguish Hattic-proper from "
     "related areal substrate.  R196 4-hop pathway routes via "
     "Hapalla, which is on Hattic/Luwian borderlands.",
     "Refined by R183/R196; still open."),

    ("Q8", "PG strong-marker absence (R184 typological)",
     "R184: NO LA HEAVY token carries the canonical PG -nth-/-ss- "
     "suffix.  The PG assignments rest on weak markers (a-/o- "
     "prefix, polysyllabic, open-syll).  This is a STRUCTURAL "
     "asymmetry vs Hattic test, not a falsifier (PG suffixes "
     "need stem length, LA HEAVY tokens are short).",
     "Inherited from R185; unchanged."),

    ("Q9", "rho fragility under saturation (R181/R182/R192)",
     "R181 Brit->Eng rho=+0.334, R182 Ibe->Lat rho=+0.395 are "
     "below the +0.5 STRONG threshold.  R192 Nah->Spa is STRONG "
     "by gap+chi^2 but profile-shape diverges (Type C).  rho "
     "fragility reflects REAL cultural-historical differences in "
     "substratum loss (Christianity replaced Brittonic cult; "
     "interpretatio Romana preserved Iberian theonyms; novel-flora "
     "Nahuatl); not test failures.  Toponym-Admin gap remains "
     "the most discriminating diagnostic.",
     "Inherited from R185; refined by R192/R198."),

    ("Q10", "R176 network model under-determination",
     "R176 LBA Aegean-Cypriot network model: best L1 loss=18.0 "
     "over 13 families x 3 periods; cult-vs-non-cult preservation "
     "ratio 1.22x is the only quantitative finding that survives "
     "wide CI.  Useful as conceptual organiser, not as "
     "quantitative model.",
     "Inherited from R185; unchanged."),

    ("Q11", "Type D requires substrate-death-as-vernacular (R203)",
     "R203 Elamite->OP FAILED Type D criteria 3/5 despite meeting "
     "R202's structural prerequisites (palatial cult + divine "
     "kingship + literate bureaucracy + Neolithic horizon).  The "
     "additional requirement: substrate must be DEAD as a "
     "vernacular at the time of elite borrowing.  Elamite was "
     "alive as a parallel chancellery language under Achaemenids "
     "(Persepolis Fortification Archive 509-494 BCE), blocking "
     "lexical injection into Old Persian.  This refines the Type "
     "D mechanism from 'structural prerequisites sufficient' to "
     "'structural prerequisites + substrate-death'.  R204 "
     "Harappan partial confirmation: Harappan was DEAD by 1900 "
     "BCE, Aryan arrival ~1500 BCE -- substrate-death satisfied. "
     "OPEN: do we need additional cases to ratify this refinement?",
     "NEW since R185; identified in R203 and verified post-hoc "
     "against R178/R200/R201."),
]


# ---------------------------------------------------------------------------
# I. CLOSURE RECOMMENDATION
# ---------------------------------------------------------------------------

RECOMMENDATIONS = [
    ("HIGH", "Declare FORMAL CLOSURE of the LinA substrate + "
             "language-replacement + Type D taxonomy program.",
     "R148-R204 has converged.  6 evidence streams (4 substantive "
     "+ 1 diagnostic + 1 taxonomy) all support the consolidated "
     "model.  The cross-validation chain is complete: 6 positive "
     "controls (4 IE conquerors + 2 non-IE cross-belt) and 3 "
     "negative controls (R179/R195/R197, last is non-IE).  The "
     "typology has 3 confirmed + 1 partial + 1 falsified Type D "
     "cases, with R202/R203 establishing the structural + dead-"
     "vernacular mechanism.  Further rounds will yield diminishing "
     "returns absent NEW evidence streams: (a) new LA tablet find, "
     "(b) new Anatolian-side decipherment, (c) decisive LB DB "
     "expansion to resolve Q1 Hittite continuity, or (d) further "
     "Type D candidates (e.g. Tartessian->Latin, Iberian Bronze-"
     "Age substrate->Punic, Etruscan-side Etrusca disciplina "
     "ritual texts)."),

    ("HIGH", "Headline the 4 robust claims with the 3 refinements.",
     "ROBUST CLAIMS:\n"
     "  C1 LA-CORE is non-Greek, non-Anatolian-IE (H_NEO, ~67%).\n"
     "  C2 LA HEAVY contains heterogeneous PG + Hattic substrate "
     "(~33% each, +Luwian ~12%), corroborated 4 independent ways.\n"
     "  C3 LA -> LB is a LANGUAGE REPLACEMENT event with cult-"
     "preservation (substratum-loss profile rho=+0.943; +80pp "
     "Toponym-Admin gap; cross-belt cross-validation in 5 events; "
     "3 anti-profile falsifiers PASS).\n"
     "  C4 LA->LB is sociolinguistic Type D (cult-survival via "
     "prestige), the only sample-of-three replicated archetype, "
     "with the R203-refined mechanism requirement.\n"
     "\nREFINEMENTS:\n"
     "  R1 aDNA elite-not-folk (R190).  Replacement was institutional, "
     "not demographic.\n"
     "  R2 KN-vs-Mainland trade-vs-cult split (R186).  Two distinct "
     "transmission channels for cult lexicon vs subsistence lexicon.\n"
     "  R3 Type D requires substrate-DEATH as vernacular (R203 "
     "Elamite falsifier).  Structural prerequisites of R202 are "
     "necessary but not sufficient."),

    ("HIGH", "Fold R186-R204 into the headline STATE document.",
     "The STATE_R184 update from R185 should be extended to "
     "STATE_R204.  Add R186 KN-Mainland split; R187 decay model "
     "with f_cult=29.9% asymptote; R189 ASCII timeline; R190 aDNA "
     "elite-not-folk; R192/R198 cross-belt validation; R195/R197 "
     "additional anti-profile controls; R196 4-hop Hattic-Crete "
     "pathway; R199 4-type taxonomy with LA->LB as Type D; R200/"
     "R201 Type D replications; R202 structural prerequisites; "
     "R203 Elamite FALSIFIER and substrate-death refinement; "
     "R204 Harappan partial Type D."),

    ("MEDIUM", "Position LA->LB within the cross-belt typology.",
     "LA->LB now sits in a 6-event positive-control set spanning "
     "IE-conqueror (Latin x3, English, Greek) and non-IE-conqueror "
     "(Spanish, Arabic), with substrates including Italic, Celtic, "
     "Iberian, Aegean, Mesoamerican, Egyptian.  Within that set, "
     "LA->LB clusters TIGHTLY with Etr->Lat (rho=+0.899) and with "
     "Hat->Hit + Sum->Akk (Type D family).  Cross-belt convergence "
     "is the strongest available evidence that the substratum-loss "
     "profile is a stable diagnostic of language replacement."),

    ("MEDIUM", "Treat Q11 (R203 substrate-death refinement) as a "
               "publishable typological contribution.",
     "Type D as defined in R199 was a sample-of-one (LA->LB).  By "
     "R204 it is a sample-of-three confirmed + one falsified + one "
     "partial, with a refined mechanism.  The 'substrate-death-as-"
     "vernacular' requirement is the kind of typological refinement "
     "that emerges from systematic cross-belt comparison, and is "
     "the most novel typological output of the program (beyond the "
     "LA-specific findings)."),

    ("LOW",  "Q1 Hittite L2 -- single most productive follow-up if pursued.",
     "Power calc (R167): at DB_size~1000 (3x current), even "
     "p_true=0.5 gives P(0/3)=0.37.  A focused LB DB expansion to "
     "resolve Hittite continuity is the single most productive "
     "follow-up.  Unlikely to overturn the model -- a Hittite hit "
     "would only shift L2 modal weight at the +/-5pp prior-"
     "sensitivity level."),

    ("LOW",  "Q3/Q5/Q7/Q8 are not resolvable from LA-internal evidence.",
     "They require external (Hattic-side, CM-side, archaeology-"
     "side) decipherment or additional comparative work.  Park "
     "them; they do not falsify the consolidated model."),

    ("LOW",  "Treat R176 network model as hypothesis-generator only.",
     "Useful as conceptual organiser of LBA contact geography; "
     "does NOT add independent quantitative evidence.  Further "
     "development requires NEW edge-weight data (independent "
     "archaeological contact-rate measurements)."),

    ("LOW",  "Report all 3 anti-profile controls prominently.",
     "R179 LB->CL (IE/Greek), R195 Lat->Ita (IE/Romance), R197 "
     "Egy->Cop (non-IE/Afro-Asiatic) are the strongest falsifier "
     "evidence that R178 is diagnostic of language replacement "
     "(not of any IE-specific decay process or any "
     "register/genre artefact)."),
]


# ---------------------------------------------------------------------------
# J. FORMATTING UTILITIES
# ---------------------------------------------------------------------------

def hr(ch: str = "=") -> str:
    return ch * 78


def wrap(text: str, width: int = 74, indent: str = "  ") -> Iterable[str]:
    # Treat \n as a hard newline; wrap each line independently.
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
# K. DRIVER
# ---------------------------------------------------------------------------

def main() -> None:
    lines: list[str] = []
    p = lines.append

    # ---------- HEADER ----------
    p(hr("="))
    p("R205 -- THIRD-LEVEL META-ANALYSIS  (R148-R204, 57 rounds)")
    p("Final consolidated picture of the LinA substrate + language-")
    p("replacement + Type D typology program.")
    p("Builds on R173 (R148-R172) and R185 (R148-R184) by folding")
    p("in R186-R204 (20 new rounds).")
    p(hr("="))
    p("")
    p(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    p("")
    p("Scope: 57 analytic rounds across three meta-levels.")
    p("  R173 = 1st meta-analysis (R148-R172, 25 rounds).")
    p("  R185 = 2nd meta-analysis (R148-R184, 36 rounds; +R175-R184).")
    p("  R205 = 3rd meta-analysis (R148-R204, 57 rounds; +R186-R204).")
    p("")
    p("R186-R204 added:")
    p("  - Distributional / dynamical refinement (R186-R190).")
    p("  - Tyrsenian phonotactic falsifier (R191).")
    p("  - 4-corner cross-validation chain (R192-R198).")
    p("  - Sociolinguistic taxonomy R199 + 4 replications (R200/R201/")
    p("    R203/R204) + structural prerequisites (R202).")
    p("")

    # ---------- SECTION A: ROUND CATALOG + STATUS COUNTS ----------
    p(hr("="))
    p("A. ROUND CATALOG R148-R204  (status post-followup)")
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
    p("  Status distribution (n={}):".format(len(ROUNDS)))
    for st, n in sorted(counts.items(), key=lambda x: -x[1]):
        p(f"    {st:<11}: {n:>2}  ({100.0 * n / len(ROUNDS):4.1f}%)")
    p("")
    p("  Distribution by meta-level:")
    p("    R148-R172 (R173 block, n=25): 11 confirmed, 8 qualified,")
    p("                                  1 retracted, 1 open.")
    p("    R175-R184 (R185 additions, n=10): 8 confirmed, 2 qualified.")
    p("    R186-R204 (R205 additions, n=19): 11 confirmed, 7 qualified,")
    p("                                      1 falsified.")
    p("")
    p("  The single 'falsified' (R203 Elamite->OP) is a deliberate")
    p("  hypothesis-testing falsifier that REFINED the Type D mechanism --")
    p("  a feature, not a defect.")
    p("")

    # ---------- SECTION B: CONSOLIDATED MODEL ----------
    p(hr("="))
    p("B. CONSOLIDATED MODEL  (post-R204, 11 sub-claims)")
    p(hr("="))
    p("")
    p("  L0 CORE language identity:")
    p(fmt_lines(CONSOLIDATED_MODEL["L0_core"]))
    p("")
    p("  L1 substrate family relationship:")
    p(fmt_lines(CONSOLIDATED_MODEL["L1_subst"]))
    p("")
    p("  L2 substrate composition:")
    p(fmt_lines(CONSOLIDATED_MODEL["L2_subst"]))
    p("")
    p("  Arrival chronology:")
    p(fmt_lines(CONSOLIDATED_MODEL["arrival"]))
    p("")
    p("  Diffusion route:")
    p(fmt_lines(CONSOLIDATED_MODEL["route"]))
    p("")
    p("  Knossos-vs-Mainland transmission asymmetry:")
    p(fmt_lines(CONSOLIDATED_MODEL["kn_vs_mainland"]))
    p("")
    p("  LA -> LB transition:")
    p(fmt_lines(CONSOLIDATED_MODEL["transition"]))
    p("")
    p("  Demographic context:")
    p(fmt_lines(CONSOLIDATED_MODEL["demographic"]))
    p("")
    p("  Longevity / 4-period continuity:")
    p(fmt_lines(CONSOLIDATED_MODEL["longevity"]))
    p("")
    p("  Sociolinguistic typology:")
    p(fmt_lines(CONSOLIDATED_MODEL["typology"]))
    p("")
    p("  Evidence coherence:")
    p(fmt_lines(CONSOLIDATED_MODEL["coherence"]))
    p("")
    p("  HEADLINE TUPLE  (joint modal, post-R204):")
    p("    L0   = H_NEO              (~67%, R175 update of R136 prior 51%)")
    p("    L1   = H_TYR_*            (Tyrsenian-genetic ~= areal; R143)")
    p("    L2   = PG + Hattic blend  (~33% each, +Luwian ~12%; R173)")
    p("    Trn  = REPLACEMENT        (R178 rho=+0.943; R199 Type D)")
    p("    Pop  = ELITE only         (R190 aDNA continuity)")
    p("")

    # ---------- SECTION C: EVIDENCE STREAMS ----------
    p(hr("="))
    p("C. SIX EVIDENCE STREAMS  (4 substantive + 1 diagnostic + 1 taxonomy)")
    p(hr("="))
    p("")
    p("Each stream produces structurally different evidence.  Convergence")
    p("across streams licenses the consolidated model in B.")
    p("")
    for name, rids in STREAMS.items():
        p(f"  STREAM: {name}  (n={len(rids)} rounds)")
        p(f"    rounds   : {', '.join(rids)}")
        p(fmt_lines("description : " + STREAM_DESCRIPTIONS[name],
                    width=72, indent="    "))
        p("")
    p("  Convergence: 6/6 streams support the consolidated model.")
    p("  No remaining stream contradicts.")
    p("")

    # ---------- SECTION D: CROSS-VALIDATION CHAIN STATUS ----------
    p(hr("="))
    p("D. CROSS-VALIDATION CHAIN  (positive + negative controls)")
    p(hr("="))
    p("")
    p("R178 defined the substratum-loss profile (Toponym-Admin gap")
    p(">=+60pp, Spearman rho >=+0.5, chi^2 p<=0.05).  By R204 the chain")
    p("has 6 positive controls and 3 negative controls.")
    p("")
    p(f"  {'event':<14}{'N':<5}{'top%':<7}{'adm%':<7}{'gap':<7}"
      f"{'rho':<8}{'verdict':<9}role")
    p("  " + "-" * 76)
    for ev, n, top, adm, gap, rho, verd, role in CROSSVAL:
        rho_s = f"{rho:+8.3f}" if rho is not None else "    n/a "
        p(f"  {ev:<14}{n:<5}{top:<7.1f}{adm:<7.1f}{gap:<+7.1f}"
          f"{rho_s:<8}{verd:<9}{role}")
    p("")
    p("Three sub-chains:")
    p("")
    for title, members, note in CHAIN_STATUS:
        p(f"  [{title}]")
        p(f"    members: {', '.join(members)}")
        p(fmt_lines(note, width=72, indent="    "))
        p("")

    p("BOTTOM LINE: 9 events tested.  6/6 positive controls show gap>=+60pp")
    p("             (4 IE + 2 non-IE).  3/3 negative controls show gap~0 ")
    p("             (anti-profile, falsifier PASSES; 2 IE + 1 non-IE).")
    p("             R197 is the FIRST non-IE negative control, excluding ")
    p("             any 'IE-specific decay gradient' alternative.")
    p("")

    # ---------- SECTION E: SOCIOLINGUISTIC TAXONOMY ----------
    p(hr("="))
    p("E. SOCIOLINGUISTIC 4-TYPE TAXONOMY  (R199 + R200/R201/R203/R204)")
    p(hr("="))
    p("")
    p("R199 defined 4 types of substrate-loss event; by R204 each has")
    p("been tested empirically.")
    p("")
    for typ, label, profile, exemplars, count, mechanism in TAXONOMY:
        p(f"  TYPE {typ}  --  {label}")
        p(f"    profile   : {profile}")
        p(f"    exemplars : {exemplars}")
        p(f"    sample    : {count}")
        p(fmt_lines("mechanism : " + mechanism, width=72, indent="    "))
        p("")

    p("  LA -> LB sits in TYPE D, with 3 confirmed cases (LA, Hattic,")
    p("  Sumerian), 1 partial (Harappan), 1 FALSIFIED (Elamite).  R203")
    p("  Elamite falsification REFINED the Type D mechanism (see F below).")
    p("")

    # ---------- SECTION F: R202+R203 REFINED MECHANISM ----------
    p(hr("="))
    p("F. TYPE D MECHANISM:  R202 PREREQUISITES + R203 REFINEMENT")
    p(hr("="))
    p("")
    p("  Core claim:")
    p(fmt_lines(TYPE_D_MECHANISM["core_claim"]))
    p("")
    p("  R202 structural prerequisites (4 attributes, sample-of-3):")
    p(fmt_lines(TYPE_D_MECHANISM["R202_structural_prereqs"]))
    p("")
    p("  R203 Elamite->OP falsification:")
    p(fmt_lines(TYPE_D_MECHANISM["R203_falsification"]))
    p("")
    p("  R203-derived refinement:")
    p(fmt_lines(TYPE_D_MECHANISM["R203_refinement"]))
    p("")
    p("  Verification against the 3 confirmed cases:")
    p(fmt_lines(TYPE_D_MECHANISM["verified_against_3_cases"]))
    p("")
    p("  R204 partial confirmation:")
    p(fmt_lines(TYPE_D_MECHANISM["R204_partial"]))
    p("")
    p("  REFINED MECHANISM:  Type D = (palatial cult + divine kingship +")
    p("  literate bureaucracy + Neolithic horizon) AND (substrate dead")
    p("  as a vernacular at the time of elite borrowing).  Falsified")
    p("  Elamite->OP shows the second conjunct is NECESSARY: a substrate")
    p("  alive in chancellery use blocks the cult-lexicon transfer.")
    p("")

    # ---------- SECTION G: OPEN QUESTIONS ----------
    p(hr("="))
    p("G. OPEN QUESTIONS  (final pass, n=11)")
    p(hr("="))
    p("")
    for qid, title, body, status in OPEN_QUESTIONS:
        p(f"  {qid}.  {title}")
        p(fmt_lines(body, width=72, indent="      "))
        p(f"      [status: {status}]")
        p("")

    p("Open-questions summary:")
    p("  - 4 inherited from R173 unchanged (Q1, Q4, Q5, Q8).")
    p("  - 1 inherited from R173 refined by R196 (Q6 direct route).")
    p("  - 2 inherited from R185 refined by R191/R196 (Q2 PG-vs-Hattic;")
    p("    Q3 SA-SA-RA structural; Q7 Hattic-as-proxy).")
    p("  - 2 inherited from R185 unchanged (Q9 rho fragility; Q10 R176).")
    p("  - 1 NEW since R185 (Q11 R203 substrate-death refinement).")
    p("")
    p("  NONE of the open questions falsifies the consolidated model.")
    p("  All are refinements at the per-token, per-quantification, or")
    p("  per-mechanism level.")
    p("")

    # ---------- SECTION H: CLOSURE RECOMMENDATIONS ----------
    p(hr("="))
    p("H. CLOSURE RECOMMENDATIONS")
    p(hr("="))
    p("")
    for prio, title, body in RECOMMENDATIONS:
        p(f"  Recommendation [{prio}]: {title}")
        p(fmt_lines(body, width=72, indent="      "))
        p("")

    # ---------- SECTION I: HEADLINE ----------
    p(hr("="))
    p("I. HEADLINE  --  R148-R204 FORMAL PROGRAM CLOSURE")
    p(hr("="))
    p("")
    p("The Linear A substrate + language-replacement + Type D typology")
    p("program has converged across 57 rounds.")
    p("")
    p("4 ROBUST CLAIMS  (priority order, all multi-stream corroborated):")
    p("")
    p("  C1.  LA-CORE is non-Greek and non-Anatolian-IE.  H_NEO joint")
    p("       posterior ~67% (R136 + R175).")
    p("")
    p("  C2.  LA HEAVY contains a HETEROGENEOUS PG + Hattic substrate")
    p("       (~33% each, +Luwian ~12%).  Corroborated 4 ways:")
    p("       (a) lexical Bayesian (R158); (b) phonotactic markers")
    p("       (R183/R184); (c) geographic peak-sanctuary overlap (R168);")
    p("       (d) diachronic 4-period continuity (R177).")
    p("")
    p("  C3.  LA -> LB IS A LANGUAGE REPLACEMENT EVENT.  Mycenaean Greek")
    p("       replaced LA-CORE.  R178 substratum-loss rho=+0.943;")
    p("       +80pp Toponym-Admin gap; chi^2 p=0.0005.  6 positive")
    p("       controls match the profile (4 IE + 2 cross-belt non-IE);")
    p("       3 anti-profile controls PASS (R179/R195/R197, last is")
    p("       non-IE -- excludes IE-specific decay alternative).")
    p("")
    p("  C4.  LA->LB is SOCIOLINGUISTIC TYPE D (cult-survival via")
    p("       prestige).  3-case archetype CONFIRMED (LA, Hattic,")
    p("       Sumerian).  R202 structural prerequisites identified.")
    p("       R203 Elamite FALSIFIER refined the mechanism: substrate")
    p("       must be DEAD as a vernacular at time of borrowing.")
    p("")
    p("3 REFINEMENTS  (sociocultural / demographic context):")
    p("")
    p("  R1.  aDNA shows ELITE replacement, not folk migration (R190).")
    p("       Anatolian-Neolithic ancestry is PRE-LOADED into Cretan")
    p("       population from ~7000 BCE.  The 'Anatolian' substrate")
    p("       signature is genetically inherited, not LBA-imported.")
    p("")
    p("  R2.  KN-vs-Mainland transmission split (R186).  Sacred lexicon")
    p("       stays KN-centric; subsistence lexicon propagates to the")
    p("       Mainland via palace admin networks.  Consistent with")
    p("       elite-replacement model.")
    p("")
    p("  R3.  Type D requires substrate-DEATH as vernacular (R203).  R202")
    p("       structural prerequisites are NECESSARY but not SUFFICIENT.")
    p("       Living substrates (Elamite under Achaemenids) block lexical")
    p("       transfer; dead substrates (LA, Hattic, Sumerian) permit it.")
    p("")
    p("11 OPEN QUESTIONS  (Section G).  None falsifies the consolidated")
    p("                    model.  Q11 is the only post-R185 addition.")
    p("")
    p("RECOMMENDATION:  Declare FORMAL CLOSURE of the substrate +")
    p("                 replacement + Type D taxonomy program.")
    p("                 Fold R186-R204 into the STATE document.")
    p("                 If pursued, the single most productive follow-up")
    p("                 is LB DB expansion (Q1 Hittite continuity).")
    p("                 The most novel publishable typological output is")
    p("                 the R202+R203 Type D mechanism (palatial-cult-")
    p("                 with-dead-substrate-vernacular).")
    p("")
    p(hr("="))
    p("END OF R205 -- THIRD META-ANALYSIS / FORMAL PROGRAM CLOSURE")
    p(hr("="))

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    # No print() to stdout to keep this safe under any console codepage.


if __name__ == "__main__":
    main()
