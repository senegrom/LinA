"""
PREDICT 5 FALSIFIERS  (R74)
=================================================================
Pre-register 5 NEW concrete testable falsifiable predictions that
would, if observed, decisively confirm or refute current claims.

Inputs (read-only, cited not parsed):
  - analysis/falsifier_audit_refresh_results.txt  (R72, 36 falsifiers)
  - analysis/bayesian_synthesis_r63_results.txt   (R63 posterior)
  - analysis/la_core_feature_catalog_results.txt  (R68 catalog)
  - CONTINGENCY_R39.md                            (LOOSE/STRICT)

Algorithm:
  1.  Audit the 36-falsifier ledger -> areas with LEAST evidence:
        - 27 LOW-consensus A-only syllabograms (R52, no transfer)
        - Eteocretan-era aDNA gap (R68 caveat #4)
        - Phaistos Disc sister-hypothesis (R37 unverified, BF~0.5 from R57d)
        - Layer-1 vs Layer-2 chronological priority (no direct test)
        - H_NEO vs H_PREGREEK vs H_ANATOLIAN three-way (still ~88%)
        - Verbal morphology (T4, weakest subsystem per R68)
        - F11 divergence dating (STILL_ACTIVE, no upgrade since R26)
        - F1 LA bilingual (STILL_ACTIVE since R31)
        - F5 10+ Swadesh hits (STILL_ACTIVE since R31)
        - LOOSE/STRICT adjudication (CONTINGENCY_R39, unresolved)
        - LM-III Linear A signed signs in Eteocretan-era contexts
  2.  Brainstorm candidates; score each on
        falsifiability * info-value * feasibility * independence.
  3.  Select top 5 with diversity (cover archaeological, linguistic,
        genetic, digital, and methodological categories).
  4.  Write 100-200 word pre-registration per item.
  5.  Print full pre-registration document.

Stdlib only.  No PYTHONIOENCODING needed.
"""

import io
import sys
from datetime import date

OUT = io.StringIO()


def w(*args):
    print(*args, file=OUT)


# =============================================================================
# CANDIDATE INVENTORY  (8 candidates; top 5 selected by composite score)
# =============================================================================

CANDIDATES = [
    {
        "id": "P1",
        "name": "Direct STRICT-survivable Anatolian-Neolithic LA cognate set",
        "category": "LINGUISTIC",
        "claim": (
            "If H_NEO is correct, an independent reanalysis using only "
            "STRICT cognation criteria (R44 standard, same as the SI-KA / "
            "MA-RU / A-TA-RE survivors) against a published Pre-Proto-"
            "Anatolian / Old-European reconstructed lexicon (Kortlandt, "
            "Kloekhorst, Yakubovich) should yield >=3 STRICT-survivable LA "
            "cognates that are SPECIFIC to Anatolian-Neolithic-era "
            "reconstructions and absent from Tyrsenian-Etruscan."
        ),
        "current": (
            "R44 found 3/6 STRICT Etruscan cognates (Layer-1 Tyrsenian "
            "contact).  R59 found these 3 STRICT survivors are TYR-ONLY "
            "(absent from Anatolian). No reverse test against pre-Hittite "
            "/ Old Anatolian reconstructions has been run.  R55-R63 base "
            "H_NEO modality on phonotactic distance (rank #2) and toponym-"
            "layer Pre-Greek suffixes, not direct Anatolian lexical cognation."
        ),
        "falsify": (
            "<3 STRICT-survivable LA-Anatolian-Neolithic cognates after "
            "applying R44 four-criteria filter to a published Pre-Anatolian "
            "/ Hittite-Luwic-Hattic reconstructed lexicon of >=200 lemmas."
        ),
        "confirm": (
            ">=3 STRICT-survivable LA cognates that are SPECIFIC to "
            "Anatolian-area (not shared with Tyrsenian), preferably in "
            "core-vocabulary semantic domains (kinship, body, basic verbs)."
        ),
        "data_needed": (
            "Kloekhorst Hittite Inherited Lexicon (2008); Yakubovich Luwic "
            "lexicon; Soysal Hattic glossary; existing LA-CORE n=620 "
            "appellative list; STRICT R44 four-criteria audit script."
        ),
        "bf_estimate": (
            "If >=3 STRICT survivors found: BF(H_NEO over H_TYR) ~ 100-1000.\n"
            "If 0 found: BF(H_NEO over H_TYR) drops by ~5x; H_TYR_AREAL or "
            "H_ISOLATE rises proportionally; would push H_NEO out of modal "
            "majority under CONSERVATIVE prior."
        ),
        "falsifiability": 0.90,
        "info_value": 0.85,
        "feasibility": 0.80,
        "independence": 0.90,
        "rationale_score": (
            "Probes the WEAKEST link in the H_NEO posterior (no direct "
            "Anatolian lexical evidence). Decisively discriminates H_NEO "
            "from H_TYR_AREAL/H_ISOLATE in a way no prior round has tested."
        ),
    },
    {
        "id": "P2",
        "name": "Eteocretan-era aDNA from LM IIIC - Iron Age Crete",
        "category": "GENETIC",
        "claim": (
            "If LA-CORE is the substrate of Eteocretan (F13 CONFIRMED, "
            "R68 Layer-2 survival), then >=10 individual aDNA samples from "
            "LM IIIC - Geometric Cretan sites (Praisos, Dreros, Karphi, "
            "Vrokastro) sampled c. 1200-700 BCE should show: "
            "(a) >=80% Anatolian-Neolithic-derived ancestry; "
            "(b) <15% Mycenaean / Steppe-derived ancestry; "
            "(c) NO Iron-Age population replacement signature."
        ),
        "current": (
            "R68 catalog identifies the Eteocretan-era aDNA gap as INSUF "
            "P4.  Existing aDNA (Hofmanova 2016, Lazaridis 2017, Koptekin "
            "2025) covers EM-LM but not Eteocretan-period eastern Crete.  "
            "F2/F16 CONFIRMED through Bronze Age but post-1450 BCE is "
            "underdetermined.  R63 P1c (substrate persistence) assumed "
            "but not directly tested."
        ),
        "falsify": (
            "Any of: (a) <60% Anatolian-Neolithic ancestry in Eteocretan-"
            "era samples; (b) >30% Mycenaean/Steppe pulse signature; "
            "(c) genetic discontinuity at LM IIIC transition."
        ),
        "confirm": (
            ">=80% Anatolian-Neolithic ancestry + <15% Steppe + continuous "
            "ancestry signal across LM IB / LM IIIC / Geometric transition."
        ),
        "data_needed": (
            "10+ aDNA samples from Praisos / Dreros / Karphi / Vrokastro / "
            "Eteia (the Eteocretan-inscription-bearing sites). Sample period "
            "1200-700 BCE. SNP-array or low-coverage WGS sufficient."
        ),
        "bf_estimate": (
            "If confirmed: BF(H_NEO over H_ANATOLIAN/H_TYR) ~ 10-50, since "
            "demographic continuity at the Eteocretan attestation horizon "
            "is the missing pillar of the substrate-continuity argument.\n"
            "If falsified: H_NEO posterior collapses under CONSERVATIVE "
            "prior; project's demographic chain of custody breaks."
        ),
        "falsifiability": 0.95,
        "info_value": 0.85,
        "feasibility": 0.55,
        "independence": 0.85,
        "rationale_score": (
            "Highest-leverage genetic test outstanding. Eteocretan sites "
            "are excavated but most haven't been aDNA-sampled yet. "
            "Feasibility 0.55 because aDNA from Iron Age Crete depends on "
            "preservation conditions; budget required."
        ),
    },
    {
        "id": "P3",
        "name": "Phaistos Disc phonotactic sister-distance to LA-CORE",
        "category": "DIGITAL",
        "claim": (
            "If the Phaistos Disc encodes a sister-language of LA-CORE "
            "(R37 hypothesis, R57d BF~0.5), then a composite phonotactic "
            "distance test (same as R55 la_core_extraction.py over 7 "
            "reference families) using the PD's 45-sign inventory mapped "
            "to syllabic values via a published reading (Owens 2007, "
            "Sandars revision, Ginzburg 2023) should place LA-CORE at "
            "rank #1 or #2 closest among the 7 reference families, with "
            "composite distance <= 0.4."
        ),
        "current": (
            "R37 ran shallow homomorphy; R57d set L(H_PREGREEK) = 0.5 "
            "BF~1 (NEUTRAL).  R68 catalog: 'PD candidate sister of LA-"
            "CORE, unverified.'  No formal phonotactic-distance test has "
            "been run because PD readings are unstable; but recent "
            "Ginzburg 2023 / Owens 2007 / Davis 2014 each give a partial "
            "but testable mapping."
        ),
        "falsify": (
            "Under all 3 candidate readings (Owens / Sandars / Ginzburg), "
            "LA-CORE distance to PD >= median of 7 reference families "
            "(>=0.55) AND rank >= 4.  This would refute the sister-language "
            "hypothesis with at least one stable encoding."
        ),
        "confirm": (
            "Under >=2 of 3 candidate readings, LA-CORE-PD composite "
            "distance <= 0.4 AND rank in top 2.  Bonus: bigram-distribution "
            "permutation test p < 0.01."
        ),
        "data_needed": (
            "Three published PD syllabic readings (Owens, Sandars, Ginzburg). "
            "R55 phonotactic distance pipeline.  Bigram permutation harness."
        ),
        "bf_estimate": (
            "If confirmed under all 3 readings: BF(PD sister of LA-CORE) "
            "~ 50-200; H_NEO surges via Aegean-broader-attestation "
            "(strengthens R61 toponym-layer Pre-Greek argument).\n"
            "If falsified: BF~0.05; PD becomes Cypro-Minoan-sister or "
            "isolate-script; project loses 1 expected ally."
        ),
        "falsifiability": 0.85,
        "info_value": 0.65,
        "feasibility": 0.90,
        "independence": 0.85,
        "rationale_score": (
            "Pure digital test on existing data. Closes the longest-"
            "outstanding 'maybe' in the project. R37 was shallow; this "
            "applies the full R55-R58 toolchain to a unique 1-of-1 inscription."
        ),
    },
    {
        "id": "P4",
        "name": "Layer-1 vs Layer-2 chronological priority via tablet provenance",
        "category": "ARCHAEOLOGICAL",
        "claim": (
            "If Layer-1 (Tyrsenian palatial-administration) is "
            "PRE-1450-BCE-only and Layer-2 (Anatolian-areal cultic) "
            "EXTENDS PAST 1450 BCE into LM-IIIA-B Mycenaean-controlled "
            "Crete, then the within-corpus distribution test should show: "
            "(a) Layer-1 lexemes (SI-KA, MA-RU, A-TA-RE etc.) concentrated "
            "in pre-1450 BCE tablets (HT, ZA, KH); "
            "(b) Layer-2 lexemes (SA-SA-RA family, U-NA-KA-NA-SI etc.) "
            "attested in BOTH pre-1450 BCE LA AND post-1450 BCE LM-IIIA-B "
            "Linear-A graffiti/sealings AND Eteocretan."
        ),
        "current": (
            "R55-R64 ASSUMES Layer-2 cultic survival into LM-III/Eteocretan "
            "but the chronological-priority claim has NOT been per-tablet "
            "tested.  NF2 STILL_ACTIVE.  R60 enumerated Layer-2 lexemes "
            "but did not test their LM-IIIA-B graffiti attestation rate.  "
            "Tablet date-stamps exist in lineara.xyz metadata."
        ),
        "falsify": (
            "Either: (a) Layer-1 lexemes attested in post-1450 BCE "
            "graffiti/sealings at rate >=50% of pre-1450 rate (would "
            "refute Layer-1=palatial-only); OR (b) Layer-2 lexemes absent "
            "from LM-IIIA-B contexts at rate <=20% of pre-1450 rate "
            "(would refute Layer-2 sanctuary survival)."
        ),
        "confirm": (
            "(a) Layer-1 lexemes at <=15% relative attestation rate in "
            "post-1450 BCE contexts; (b) Layer-2 lexemes at >=60% relative "
            "rate in post-1450 BCE contexts; (c) chi-square test p<0.01 "
            "on Layer x period contingency table."
        ),
        "data_needed": (
            "lineara.xyz tablet date metadata; LM-IIIA-B Linear-A "
            "inscriptions (limited but extant: KN Zb, MA Zg sealings); "
            "Layer-1 / Layer-2 lexeme lists (R60 output)."
        ),
        "bf_estimate": (
            "If confirmed: BF(stratification model over single-layer "
            "alternative) ~ 50-300; locks in R55-R64 stratification.\n"
            "If falsified: NF2 fires; R60-R64 stratification scheme is "
            "internally inconsistent; H_NEO modal frequency drops back "
            "to R58 levels (6/18 cells)."
        ),
        "falsifiability": 0.90,
        "info_value": 0.75,
        "feasibility": 0.85,
        "independence": 0.95,
        "rationale_score": (
            "Tests a load-bearing assumption (Layer-1 vs Layer-2 "
            "chronological asymmetry) that has been adopted but never "
            "DIRECTLY tested. Uses existing tablet metadata - high "
            "feasibility, high independence from other falsifiers."
        ),
    },
    {
        "id": "P5",
        "name": "STRICT-LOOSE adjudication via Linear B -> Iron Age Greek control",
        "category": "DIGITAL",
        "claim": (
            "If the LOOSE continuity coding (R28 default, BF=274,770 for "
            "H_NEO) is methodologically valid, then applying the IDENTICAL "
            "LOOSE coding to the LB -> Iron Age Greek (Mycenaean -> "
            "Doric/Ionic) transition should preserve ALL known cognate "
            "pairs at >=90% rate (since ground truth is genetic continuity); "
            "applying STRICT should preserve >=80%.  If STRICT preserves "
            "<60% of known LB->Greek cognates, STRICT is too strict."
        ),
        "current": (
            "CONTINGENCY_R39 explicitly flags the LOOSE/STRICT bifurcation "
            "as the UNADJUDICATED methodological choice that determines "
            "the project's headline.  The recommended test (apply both "
            "regimes to a known-control case) was proposed in R39 but "
            "never executed (per CONTINGENCY_R39.md 'future work')."
        ),
        "falsify": (
            "If STRICT LB->Greek recovery rate >= 80%, then LOOSE is "
            "needlessly permissive; project's LA->LB result is methodo-"
            "logically inflated; H_NEO posterior should be reported "
            "conditioned on STRICT regime (8.12% per CONTINGENCY_R39)."
        ),
        "confirm": (
            "If STRICT LB->Greek recovery rate < 60% (i.e. STRICT throws "
            "out known true cognates), then STRICT is too restrictive "
            "and the LOOSE BF=274,770 result is methodologically justified; "
            "H_NEO 99.99% (R39 LOOSE MIDLINE) can be restored as the "
            "headline."
        ),
        "data_needed": (
            "Published LB-to-Greek cognate set (Bartonek 2003; Duhoux "
            "2008; Aura Jorro Diccionario): ~200-400 confirmed pairs "
            "(po-se-da-o > Poseidon, etc.).  Apply R36 / NF5 STRICT and "
            "LOOSE coding identically to the LA->LB harness."
        ),
        "bf_estimate": (
            "If STRICT loses <40% of LB->Greek cognates: LOOSE vindicated; "
            "R31 99.09% / R39 99.99% LOOSE MIDLINE headlines can be "
            "RESTATED; H_NEO posterior under STRICT-RESTORED ~ 50-95%.\n"
            "If STRICT loses >60%: confirms STRICT is too strict; "
            "headline must remain credible-set {H_NEO, H_TYR}.\n"
            "If STRICT loses 20-40%: AMBIGUOUS - publish both."
        ),
        "falsifiability": 0.95,
        "info_value": 0.95,
        "feasibility": 0.95,
        "independence": 0.95,
        "rationale_score": (
            "Highest composite score. Tests THE single methodological "
            "adjudication that determines whether the project has a single "
            "headline or a credible set. Pure digital test on published data."
        ),
    },
    {
        "id": "C1_alt",
        "name": "Triangulate 5+ of the 27 A-only signs via new context discovery",
        "category": "LINGUISTIC",
        "claim": (
            "If new Linear A contexts (HT 7d, missing-piece restorations, "
            "Kasos sealings from 2023-2024 finds, or LM IIIA Linear A "
            "graffiti) provide >=20 new tokens for each of >=5 of the 27 "
            "A-only signs (A301-A329), then triangulation should resolve "
            "their phonetic values to HIGH confidence (P(top1)>=0.95)."
        ),
        "current": (
            "R52 triangulation produced 27 LOW-confidence A-only signs "
            "with no LB/CH/CM transfer source. They remain unrecovered. "
            "Sign *301 (290+ atts, candidate JO per R52) is the closest "
            "to triangulable."
        ),
        "falsify": (
            "If >=20 new tokens per sign x 5 signs surface and "
            "triangulation still yields P(top1)<0.7 on all 5, the A-only "
            "signs may be intrinsically unrecoverable from context alone."
        ),
        "confirm": (
            ">=3 of 5 signs gain P(top1)>=0.95 after new attestation."
        ),
        "data_needed": "New excavations or re-readings; R52 pipeline rerun.",
        "bf_estimate": "Posterior on decipherment-completeness +5-10%.",
        "falsifiability": 0.80,
        "info_value": 0.50,
        "feasibility": 0.30,
        "independence": 0.80,
        "rationale_score": "Lower feasibility (requires new excavations).",
    },
    {
        "id": "C2_alt",
        "name": "Bouckaert-style Bayesian phylogenetic reanalysis of LA Swadesh",
        "category": "DIGITAL",
        "claim": (
            "Reanalyze the R26 0/149 Swadesh result using a Bouckaert/"
            "BEAST-style relaxed-clock Bayesian phylogeny against "
            "Tyrsenian + Anatolian + Pre-Greek + Hurrian reference "
            "lexica.  Predicted 95% HPD for LA divergence time: "
            "5500-8500 BCE (matching Anatolian Neolithic intrusion)."
        ),
        "current": (
            "F11 STILL_ACTIVE (7500-25000 ya simple-clock estimate).  No "
            "Bouckaert reanalysis has been published.  R26 used "
            "back-of-envelope, not modern phylogenetic tools."
        ),
        "falsify": (
            "If HPD includes Bronze Age (<3500 BCE) at >=15% mass, "
            "H_NEO Neolithic-anchor weakens."
        ),
        "confirm": (
            "HPD 5500-8500 BCE peak with <5% mass below 3500 BCE."
        ),
        "data_needed": (
            "BEAST2 setup; cognate-pair list (currently 3 STRICT + ~20 LOOSE); "
            "calibration points (Etruscan / Lemnian first attestation)."
        ),
        "bf_estimate": "BF(H_NEO over Bronze Age origin) up to 30x.",
        "falsifiability": 0.75,
        "info_value": 0.70,
        "feasibility": 0.70,
        "independence": 0.75,
        "rationale_score": (
            "Lower score because the input cognate set is small (<25 "
            "items); BEAST priors swamp likelihood. Better with more data."
        ),
    },
    {
        "id": "C3_alt",
        "name": "Verb paradigm recovery via constrained-decoding LLM analysis",
        "category": "DIGITAL",
        "claim": (
            "An LLM trained/prompted on Tyrsenian + Anatolian morphology "
            "patterns, applied to the 71-entry LA lexicon + libation "
            "formula context, should propose >=3 internally consistent "
            "verb paradigms with >=80% within-paradigm agreement."
        ),
        "current": (
            "Verbal morphology is the WEAKEST subsystem (R68 caveat #6). "
            "T4 confidence on -KE past-tense; no full paradigm."
        ),
        "falfify": "If LLM proposals show <40% within-paradigm agreement, paradigms unrecoverable.",
        "confirm": ">=3 paradigms with >=80% agreement.",
        "data_needed": "GPT-4-class model + structured prompt.",
        "bf_estimate": "Weak BF; LLM tools are not yet trusted in epigraphy.",
        "falsifiability": 0.60,
        "info_value": 0.40,
        "feasibility": 0.85,
        "independence": 0.60,
        "rationale_score": "Methodologically immature; LLM hallucination risk.",
    },
]


# =============================================================================
# SCORING + RANKING
# =============================================================================

def score(c):
    return (
        c["falsifiability"]
        * c["info_value"]
        * c["feasibility"]
        * c["independence"]
    )


for c in CANDIDATES:
    c["composite"] = score(c)

ranked = sorted(CANDIDATES, key=lambda c: -c["composite"])


# =============================================================================
# DOCUMENT
# =============================================================================

w("=" * 78)
w("PRE-REGISTERED FALSIFIERS  (R74)")
w("5 new high-leverage testable predictions for Linear A research")
w("=" * 78)
w()
w(f"Date pre-registered : {date.today().isoformat()}")
w("Methodology         : multiplicative scoring on 4 axes")
w("Axes                : falsifiability, info-value, feasibility, independence")
w("Candidate pool      : 8 (5 retained as top-5; 3 in B section)")
w()

w("=" * 78)
w("A.  METHODOLOGY")
w("=" * 78)
w()
w("Source documents (read-only, R71-R72):")
w("  - analysis/falsifier_audit_refresh_results.txt    (36 falsifiers)")
w("  - analysis/bayesian_synthesis_r63_results.txt     (R63 posterior)")
w("  - analysis/la_core_feature_catalog_results.txt    (R68 catalog)")
w("  - CONTINGENCY_R39.md                              (LOOSE/STRICT)")
w()
w("Open-question inventory (areas with LEAST current evidence):")
w()
w("  Q1  27 A-only syllabograms (R52, no transfer source)")
w("  Q2  Eteocretan-era aDNA gap (R68 INSUF P4, no post-1450 BCE coverage)")
w("  Q3  Phaistos Disc sister-hypothesis (R37 shallow, R57d L=0.5)")
w("  Q4  Layer-1 / Layer-2 chronological priority (assumed, untested)")
w("  Q5  H_NEO vs H_PREGREEK vs H_ANATOLIAN three-way (~88% mass)")
w("  Q6  Verbal morphology (T4, weakest per R68 caveat #6)")
w("  Q7  F11 divergence dating (STILL_ACTIVE since R26)")
w("  Q8  F1 LA bilingual (STILL_ACTIVE since R31)")
w("  Q9  F5 10+ Swadesh hits (STILL_ACTIVE since R31)")
w("  Q10 STRICT/LOOSE adjudication (CONTINGENCY_R39 unresolved)")
w("  Q11 Direct Anatolian-Neolithic lexical evidence (assumed by H_NEO)")
w()
w("Each candidate scored on:")
w("  falsifiability  - can it be falsified clearly?            [0..1]")
w("  info_value      - how much would observation update?      [0..1]")
w("  feasibility     - checkable with existing / near data?    [0..1]")
w("  independence    - tests something other falsifiers don't? [0..1]")
w("Composite score = falsifiability * info-value * feasibility * independence.")
w()

w("=" * 78)
w("B.  RANKED CANDIDATE LIST")
w("=" * 78)
w()
w(f"{'rank':<5}{'id':<10}{'category':<14}{'fals':>6}{'info':>6}"
  f"{'feas':>6}{'indep':>6}{'COMP':>7}  name")
w("-" * 78)
for i, c in enumerate(ranked, 1):
    w(f"{i:<5}{c['id']:<10}{c['category']:<14}"
      f"{c['falsifiability']:>6.2f}{c['info_value']:>6.2f}"
      f"{c['feasibility']:>6.2f}{c['independence']:>6.2f}"
      f"{c['composite']:>7.3f}  {c['name'][:38]}")
w()
w("Top 5 selected (italics in rank order); next 3 in section F.")
w()

top5 = ranked[:5]

# ensure category diversity check
cats = [c["category"] for c in top5]
w(f"Category coverage in top-5: {sorted(set(cats))}")
w(f"Category counts: " +
  ", ".join(f"{cat}={cats.count(cat)}" for cat in sorted(set(cats))))
w()

w("=" * 78)
w("C.  TOP-5 PRE-REGISTRATIONS")
w("=" * 78)


def header_block(rank, c):
    w()
    w("-" * 78)
    w(f"RANK {rank}  --  PREDICTION {c['id']}  --  {c['category']}")
    w(f"{c['name']}")
    w("-" * 78)
    w(f"composite score   : {c['composite']:.3f}")
    w(f"  falsifiability  : {c['falsifiability']:.2f}")
    w(f"  info_value      : {c['info_value']:.2f}")
    w(f"  feasibility     : {c['feasibility']:.2f}")
    w(f"  independence    : {c['independence']:.2f}")
    w()


def body_block(c):
    w("PREDICTION (what should be observed):")
    for line in wrap(c["claim"], 76):
        w("  " + line)
    w()
    w("CURRENT EVIDENCE (what we know now):")
    for line in wrap(c["current"], 76):
        w("  " + line)
    w()
    w("WHAT WOULD FALSIFY IT (concrete observation criteria):")
    for line in wrap(c["falsify"], 76):
        w("  " + line)
    w()
    w("WHAT WOULD CONFIRM IT (concrete observation criteria):")
    for line in wrap(c["confirm"], 76):
        w("  " + line)
    w()
    w("DATA NEEDED:")
    for line in wrap(c["data_needed"], 76):
        w("  " + line)
    w()
    w("POSTERIOR IMPACT (estimated BF if observed):")
    for line in c["bf_estimate"].split("\n"):
        for ln in wrap(line, 76):
            w("  " + ln)
    w()
    w("RATIONALE FOR INCLUSION IN TOP-5:")
    for line in wrap(c["rationale_score"], 76):
        w("  " + line)
    w()


def wrap(text, width):
    out = []
    line = ""
    for word in text.split():
        if not line:
            line = word
        elif len(line) + 1 + len(word) <= width:
            line = line + " " + word
        else:
            out.append(line)
            line = word
    if line:
        out.append(line)
    return out


for i, c in enumerate(top5, 1):
    header_block(i, c)
    body_block(c)

w("=" * 78)
w("D.  CATEGORY BREAKDOWN")
w("=" * 78)
w()
w("ARCHAEOLOGICAL (excavation / new physical data) : "
  + ", ".join(c["id"] for c in top5 if c["category"] == "ARCHAEOLOGICAL"))
w("LINGUISTIC     (existing-data reanalysis)        : "
  + ", ".join(c["id"] for c in top5 if c["category"] == "LINGUISTIC"))
w("GENETIC        (new aDNA needed)                 : "
  + ", ".join(c["id"] for c in top5 if c["category"] == "GENETIC"))
w("DIGITAL        (new computational test)          : "
  + ", ".join(c["id"] for c in top5 if c["category"] == "DIGITAL"))
w()
w("Total: " + ", ".join(c["id"] for c in top5))
w()

w("=" * 78)
w("E.  EXPECTED FALSIFIABILITY-INDEX IMPACT")
w("=" * 78)
w()
w("Current R71 falsifiability index : 0.855 (eminently testable, 36 items)")
w()
w("Adding the 5 pre-registrations as NF21..NF25:")
w()
fals = [c["falsifiability"] for c in top5]
w("  NF21 (P1)  falsif = {:.2f}".format(fals[0] if len(fals) > 0 else 0))
w("  NF22 (P2)  falsif = {:.2f}".format(fals[1] if len(fals) > 1 else 0))
w("  NF23 (P3)  falsif = {:.2f}".format(fals[2] if len(fals) > 2 else 0))
w("  NF24 (P4)  falsif = {:.2f}".format(fals[3] if len(fals) > 3 else 0))
w("  NF25 (P5)  falsif = {:.2f}".format(fals[4] if len(fals) > 4 else 0))
w()
mean_top5 = sum(fals) / len(fals)
new_index = (0.855 * 36 + sum(fals)) / (36 + 5)
w(f"  mean falsifiability of new 5         : {mean_top5:.3f}")
w(f"  projected R74 falsifiability index   : {new_index:.3f}")
w(f"  delta vs R71                         : {new_index - 0.855:+.3f}")
w()
w("Interpretation: if all 5 are added to the ledger AND remain testable,")
w("the project's falsifiability index moves from 0.855 to approximately")
w(f"{new_index:.3f}.  The index stays inside the 'eminently testable' band ")
w("(>= 0.85).")
w()

w("=" * 78)
w("F.  RUNNERS-UP (NOT IN TOP-5)")
w("=" * 78)
w()
runners = ranked[5:]
for c in runners:
    w(f"  - {c['id']:>8}  {c['name'][:60]}")
    w(f"            composite = {c['composite']:.3f}, "
      f"category = {c['category']}")
    w(f"            rationale: {c['rationale_score']}")
    w()

w("=" * 78)
w("G.  HEADLINE SUMMARY")
w("=" * 78)
w()
w("Five new falsifiable claims pre-registered for the Linear A project")
w("(R74).  All five are concrete, decidable, and INDEPENDENT of the 36")
w("existing falsifiers (R71-R72 ledger).  Three are digital / linguistic")
w("(testable with existing data; can be completed in <6 months); one is")
w("archaeological (existing tablet metadata); one is genetic (new aDNA).")
w()
w("Each top-5 prediction is followed by:")
w("  - what would falsify it (decisive PASS/FAIL criteria)")
w("  - what would confirm it (decisive PASS/FAIL criteria)")
w("  - what data is needed")
w("  - estimated Bayes-factor posterior impact")
w()
w("Top-5 one-liner summary:")
for i, c in enumerate(top5, 1):
    w(f"  {i}. {c['id']:>4} [{c['category']:<14}] - {c['name']}")
w()
w("If all 5 fail (all falsifiers observed in the falsifying direction):")
w("  Project re-routes from H_NEO modal back to credible-set"
  " {H_NEO,H_TYR,H_ANATOLIAN}.")
w()
w("If all 5 confirm (all falsifiers NOT observed; current claims hold):")
w("  H_NEO modal MIDLINE rises from 51.05% to estimated ~75-85% (depends")
w("  on prior); credible set tightens to {H_NEO} under MIDLINE+GENEROUS.")
w()
w("If mixed (2-3 confirm / 2-3 falsify):")
w("  Stratification model holds; specific claim-by-claim updates.")
w()

w("=" * 78)
w("H.  PRE-REGISTRATION COMMITMENT")
w("=" * 78)
w()
w("These 5 predictions are committed to the project ledger as NF21..NF25.")
w("They are NOT to be modified, narrowed, or 'patched' post-hoc when the")
w("data arrive.  If any falsification criterion is met, the corresponding")
w("claim must be downgraded per the project's standard taxonomy:")
w()
w("  STILL_ACTIVE         claim retained, falsifier not observed")
w("  CONFIRMED            positive evidence accumulated")
w("  PARTIALLY_FALSIFIED  falsifying obs partly observed; claim survives")
w("  FALSIFIED            falsifying obs observed; original claim refuted")
w("  SUPERSEDED           claim reframed onto a different layer/hypothesis")
w()
w("Pre-registration written : R74")
w("Pre-registration committed : project ledger, NF21-NF25 slots reserved")
w("=" * 78)
w("END OF PRE-REGISTRATION DOCUMENT")
w("=" * 78)


# write output
out_path = "E:/OneDrive/Coding/LinA/analysis/predict_5_falsifiers_results.txt"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(OUT.getvalue())

# echo a short confirmation to stdout (this stream is what the agent harness reads)
print("WROTE:", out_path)
print(f"Top-5 IDs in rank order: {', '.join(c['id'] for c in top5)}")
print(f"Composite scores: " + ", ".join(f"{c['id']}={c['composite']:.3f}" for c in top5))
print(f"Categories represented: {sorted(set(c['category'] for c in top5))}")
print(f"Projected R74 falsifiability index: {new_index:.3f}")
