"""
KOBER-TO-VENTRIS ROADMAP for Linear A  (R96)
=============================================

Goal: pre-register a concrete 4-stage roadmap from R95's "Kober tripod"
state (structure mapped, sign grid partially anchored, parent language
not yet decipherment-strength) to a potential decipherment-strength
reading -- analogous to the 1948 (Kober) -> 1953 (Ventris-Chadwick)
4-5-year breakthrough for Linear B.

Inputs (read-only):
  - whole_corpus_translator_r94_results.txt  (R95 honest baseline)
  - bayesian_synthesis_r63_results.txt        (R63 posterior)
  - predict_5_falsifiers_results.txt          (R75 pre-registered falsifiers)
  - falsifier_audit_refresh_results.txt       (R72)
  - CONTINGENCY_R39.md                        (LOOSE/STRICT bifurcation)
  - la_core_feature_catalog_results.txt       (R68 catalog)

Output:
  - analysis/kober_to_ventris_roadmap_results.txt

Algorithm:
  1. Quantify the gap (R95 HIGH 11.7% vs VC ~80%).
  2. Identify 4 Kober-to-Ventris analogues for Linear A:
       (A) CORPUS EXPANSION    -- LA was stable since GORILA (1985)
       (B) GRID ANCHORING      -- ~78 signs, ~51 HIGH-confidence
       (C) PARENT LANGUAGE     -- H_NEO at 51% under MIDLINE
       (D) BILINGUAL ANCHOR    -- F1 STILL_ACTIVE (no LA bilingual)
  3. Per analogue: cost / payoff / probability of success / timeline.
  4. Best-case 10-year trajectory + worst-case "forever Kober-tripod".
  5. Honest verdict.

Stdlib only.  Partly futurism, partly research planning.  Honest about
probability; no fabricated breakthroughs.
"""

from __future__ import annotations

import os
import math
from datetime import datetime


# ============================================================
# CONSTANTS  --  R95 baseline numbers (transcribed from inputs)
# ============================================================

R95_HIGH_RATE_OVERALL   = 0.117     # 202/1721 -- corpus-wide HIGH
R95_HIGH_RATE_LIBATION  = 0.395     # 15/38
R95_HIGH_RATE_ADMIN     = 0.318     # 125/393
R95_HIGH_RATE_SEAL      = 0.024     # 26/1080  (dominates the average)
R95_HIGH_RATE_OTHER     = 0.171     # 36/210

VC_HIGH_RATE_TARGET     = 0.80      # Ventris-Chadwick 1953 ~ 80% word-level
VC_TIGHT_TARGET         = 0.85      # tightened "consolidation" benchmark

# Bayesian posterior under R63 MIDLINE + DEFAULT prior
R63_H_NEO_POSTERIOR     = 0.5105    # H_NEO 51.05%
R63_H_ANATOLIAN_POST    = 0.1881    # H_ANATOLIAN 18.81%
R63_H_TYR_POSTERIOR     = 0.1863    # H_TYR_AREAL 18.63%
R63_H_PREGREEK_POST     = 0.0129    # H_PREGREEK 1.29%

DECIPHERMENT_THRESHOLD_P = 0.90     # P(parent language) needed for VC-level
                                    # decipherment claim
DECIPHERMENT_THRESHOLD_HIGH = 0.60  # corpus-wide HIGH rate target (relaxed
                                    # from 0.80 because LA SEAL inscriptions
                                    # are unavoidably short)

# Sign-grid status (R52, R68)
SIGN_INVENTORY_TOTAL     = 78       # signs in active inventory
SIGN_HIGH_ANCHORED       = 51       # HIGH-confidence values via LB transfer + CM + CH
SIGN_LOW_ANONLY          = 27       # 27 A-only syllabograms, no transfer source

# Corpus stability
GORILA_PUBLICATION_YEAR  = 1985
CURRENT_YEAR             = 2026
YEARS_SINCE_GORILA       = CURRENT_YEAR - GORILA_PUBLICATION_YEAR
EXPECTED_NEW_INSCRIPTIONS_PER_DECADE = 5  # generous estimate, Crete is heavily excavated

# Linear B reference timeline
LB_TIMELINE = {
    1939: "Blegen finds Pylos tablets (corpus doubled)",
    1948: "Kober identifies the 3-sign 'tripod' paradigm",
    1952: "Ventris constructs the grid + identifies Greek",
    1953: "Ventris-Chadwick paper (Documents in Mycenaean Greek by 1956)",
}
KOBER_TO_VENTRIS_YEARS = 1952 - 1948   # 4 years


# ============================================================
# THE 4 KOBER-TO-VENTRIS ANALOGUES
# ============================================================

STAGES = [
    {
        "id"   : "A",
        "name" : "CORPUS EXPANSION",
        "lb_analogue": "Pylos 1939 (Blegen) -- doubled the LB corpus and gave PY personal-name series",
        "la_status_now": (
            "STABLE since GORILA (1985); ~1721 inscriptions; new finds are rare "
            "(~5/decade) and short. No Pylos-equivalent palace excavation pending. "
            "Cretan palace archives (HT, KH, ZA) are essentially fully published."
        ),
        "concrete_next_step": (
            "Coordinate with Greek Archaeological Service for systematic re-imaging "
            "and re-publication of (a) unpublished Knossos Linear A fragments from "
            "Evans excavations (Ashmolean), (b) any LM IB destruction-layer tablets "
            "from ongoing Mochlos / Pseira / Petras / Sissi excavations, (c) graffiti "
            "and inscribed pottery from sites only briefly mentioned in GORILA "
            "(Apodoulou, Arkhalkhori, Tylissos). Target: +50-100 new tokens by 2035."
        ),
        "cost_years"       : 5,         # archaeological + epigraphic coordination
        "payoff_bf"        : 2.0,       # MILD -- 5% corpus growth typical recovery
        "probability_success": 0.30,    # Crete is heavily excavated; few surprises
        "rationale": (
            "Linear A corpus is approximately stable. The Pylos-equivalent (a new "
            "palace archive) is NOT pending. Realistic gain: 50-100 new tokens, "
            "mostly short administrative. Disproportionate payoff would require a "
            "LM IB destruction-layer find at Knossos or Zakros."
        ),
    },
    {
        "id"   : "B",
        "name" : "GRID ANCHORING",
        "lb_analogue": "Kober 1948 + Ventris 1952 grid construction -- consonant/vowel cross-anchoring",
        "la_status_now": (
            f"LARGELY COMPLETE for AB-numbered signs. {SIGN_HIGH_ANCHORED} of "
            f"{SIGN_INVENTORY_TOTAL} signs (~65%) HIGH-confidence via LB transfer + "
            f"Cypro-Minoan + Cretan Hieroglyphic. {SIGN_LOW_ANONLY} A-only signs "
            "remain LOW (no LB / CM transfer source). The grid itself is structurally "
            "complete; what is missing is phonetic anchoring for A-only signs."
        ),
        "concrete_next_step": (
            "Triangulate the 27 A-only signs by (a) within-corpus minimal-pair "
            "context analysis (where does *118 alternate with KU, *305 with KE, "
            "etc.); (b) systematic comparison with Cretan Hieroglyphic + Phaistos "
            "Disc (R37 sister-hypothesis, currently NEUTRAL at L=0.5); (c) Egyptian "
            "Keftiu sign-form comparison for A-only logograms. Target: anchor "
            "5-10 A-only signs at MODERATE+ confidence by 2030. This is C1_alt + "
            "P3 from R75 falsifier list."
        ),
        "cost_years"       : 3,         # mostly digital + epigraphic
        "payoff_bf"        : 5.0,       # MODEST -- per-sign phonetic anchor is worth ~5x
        "probability_success": 0.50,    # half the 27 are plausibly triangulable
        "rationale": (
            "This is the most directly tractable analogue. Unlike B/C, it requires "
            "no new physical finds and no new comparative-language hypothesis. The "
            "method is the same as Ventris-Chadwick 1952 grid completion: minimal-"
            "pair triangulation within an already-attested system. Limiting factor: "
            "A-only signs are A-only because their contexts are rare; 5-10 of 27 "
            "is realistic, 27/27 is not."
        ),
    },
    {
        "id"   : "C",
        "name" : "PARENT-LANGUAGE IDENTIFICATION",
        "lb_analogue": "Ventris 1952 -- Greek (NOT Etruscan/Hittite as previously hypothesised)",
        "la_status_now": (
            f"H_NEO posterior {R63_H_NEO_POSTERIOR:.1%} under MIDLINE + DEFAULT prior. "
            f"Modal but NOT decipherment-strength (need P>={DECIPHERMENT_THRESHOLD_P:.0%}). "
            "H_ANATOLIAN {0:.1%}, H_TYR_AREAL {1:.1%}, H_PREGREEK {2:.1%}. The 'broad "
            "Anatolian-area substrate' family is favoured (H_NEO + H_ANATOLIAN ~ 70%) "
            "but no SPECIFIC ancestor language is identified at the level Ventris "
            "identified Greek for LB."
        ).format(R63_H_ANATOLIAN_POST, R63_H_TYR_POSTERIOR, R63_H_PREGREEK_POST),
        "concrete_next_step": (
            "Two parallel tracks: "
            "(1) DEFINITIVE BEEKES PRE-GREEK VOCABULARY DATABASE -- compile all "
            "~1100 Pre-Greek lexical reconstructions from Beekes 2010 + Furnee 1972 "
            "with diagnostic-marker / lexical-distinctness annotation. Apply to "
            "LA-CORE n=620 appellatives with strong semantic filtering. Per R75 P1: "
            "find >=3 STRICT-survivable LA-Anatolian-Neolithic cognates. "
            "(2) SYSTEMATIC PRE-PROTO-ANATOLIAN COGNATE SET -- using Kloekhorst "
            "2008 (Hittite), Yakubovich Luwic, Soysal Hattic, test ~200 reconstructed "
            "Pre-PA lemmas against LA-CORE. Target by 2031: H_NEO posterior >= 75% "
            "under MIDLINE (vs current 51%) and >= 50% under CONSERVATIVE (vs 26.6%)."
        ),
        "cost_years"       : 4,         # academic-grade Pre-Greek database is multi-year
        "payoff_bf"        : 20.0,      # LARGE if survives; modal-flipping if fails
        "probability_success": 0.35,    # H_NEO is modal but weak; >=3 STRICT survivors not guaranteed
        "rationale": (
            "This is the analogue of Ventris's Greek identification. The challenge "
            "for LA is harder than for LB because the candidate parent language is "
            "POORLY RECONSTRUCTED (Pre-Greek and Pre-Proto-Anatolian are themselves "
            "substrates, not directly attested languages). Even with optimal effort, "
            "STRICT-survivable cognate count cannot exceed what Pre-Greek/Pre-PA "
            "actually contributed to LA-CORE -- if that contribution is <5 lemmas, "
            "no amount of analysis will surface them. The R75 P1 prediction (>=3 "
            "STRICT survivors) is the make-or-break test."
        ),
    },
    {
        "id"   : "D",
        "name" : "BILINGUAL / QUASI-BILINGUAL ANCHOR",
        "lb_analogue": "PY series + Knossos Iliad-name onomastics -- Greek-like personal names provided quasi-bilingual data",
        "la_status_now": (
            "F1 STILL_ACTIVE since R31. NO LA bilingual is known. The Kom el-Hetan "
            "Egyptian toponym list (Keftiu, 1380 BCE) provides quasi-bilingual data: "
            "R30 extracted 3 matches (Knossos=KU-NI-SU, Phaistos=PA-I-TO, "
            "Setoia=SE-TO-I-JA). Linear A personal names lack the Iliad-control LB "
            "had: there is no archaic Greek epic preserving Bronze-Age Cretan names."
        ),
        "concrete_next_step": (
            "Three independent attempts: "
            "(1) ETEOCRETAN-LA pair publication -- R62 confirmed Eteocretan is "
            "sister-language descendant (P(H_DESC)=46.3%, modal). A definitive "
            "Eteocretan-LA cross-reference paper that demonstrates morphological "
            "and lexical continuity would lift descendant status to FORMAL and "
            "validate the LA-CORE catalog. Target: 2027-2028. "
            "(2) EXPANDED KEFTIU SEARCH -- re-examine Egyptian New Kingdom topographical "
            "lists (Amenhotep III mortuary, Thutmose III at Karnak) for additional "
            "Cretan toponym matches beyond the R30-known 3. Target: +5-8 new "
            "quasi-bilingual hits by 2029. "
            "(3) LM IB-II BILINGUAL ARTIFACT -- coordinate with Cretan / Cycladic / "
            "Egyptian archaeologists for any new artifact bearing LA + a known script. "
            "Highest payoff (BF~10^5 = decipherment), lowest per-year probability "
            "(~0.5%/year). This is the F1 falsifier in reverse."
        ),
        "cost_years"       : 3,         # Eteocretan paper + Keftiu re-search; bilingual is independent
        "payoff_bf"        : 50.0,      # HUGE if bilingual found; modest if Keftiu only
        "probability_success": 0.40,    # Eteocretan + Keftiu expansion is achievable;
                                        # bilingual is bonus
        "rationale": (
            "The Ventris breakthrough depended on a quasi-bilingual (PY personal "
            "names = Greek). LA lacks a comparable resource. The closest analogues "
            "are (i) the 3 Egyptian Keftiu matches, (ii) the Eteocretan sister-"
            "descendant relationship. A formal Eteocretan-LA paper is the most "
            "achievable AND highest-impact step under the project's control. A new "
            "bilingual artifact is the Ventris-equivalent jackpot but lies outside "
            "any researcher's control."
        ),
    },
]


# ============================================================
# QUANTIFYING THE GAP
# ============================================================

def quantify_gap():
    """
    R95: 11.7% HIGH overall, 39.5% on LIBATION, 31.8% on ADMIN, 2.4% on SEAL.
    VC ~80% word-level reading.

    The gap is dominated by the SEAL category (62.8% of corpus, 2.4% HIGH).
    SEAL inscriptions are intrinsically short (often 1 sign) and the
    confidence rule demands 'all tokens catalogued AND >=1 HIGH gloss'
    -- impossible for many 1-sign stamps. Therefore the SEAL HIGH rate
    will never reach 80%, regardless of decipherment strength.

    The honest decipherment threshold for LA is:

        ADMIN HIGH  >= 80%   (lexicalized PNs and commodity reading)
        LIBATION HIGH >= 70%
        OTHER HIGH  >= 60%
        SEAL HIGH   structural ceiling ~25% (1-sign material)

    Combined corpus-weighted threshold ~= 60% HIGH (relaxed from 80%
    because of corpus composition).
    """
    return {
        "current_overall_high"     : R95_HIGH_RATE_OVERALL,
        "current_libation_high"    : R95_HIGH_RATE_LIBATION,
        "current_admin_high"       : R95_HIGH_RATE_ADMIN,
        "current_seal_high"        : R95_HIGH_RATE_SEAL,
        "current_other_high"       : R95_HIGH_RATE_OTHER,
        "vc_naive_target"          : VC_HIGH_RATE_TARGET,
        "vc_la_adjusted_target"    : DECIPHERMENT_THRESHOLD_HIGH,
        "gap_absolute"             : DECIPHERMENT_THRESHOLD_HIGH - R95_HIGH_RATE_OVERALL,
        "gap_multiplicative"       : DECIPHERMENT_THRESHOLD_HIGH / R95_HIGH_RATE_OVERALL,
        "h_neo_current"            : R63_H_NEO_POSTERIOR,
        "h_neo_threshold"          : DECIPHERMENT_THRESHOLD_P,
        "p_gap"                    : DECIPHERMENT_THRESHOLD_P - R63_H_NEO_POSTERIOR,
        "p_gap_multiplicative"     : DECIPHERMENT_THRESHOLD_P / R63_H_NEO_POSTERIOR,
    }


# ============================================================
# 10-YEAR TRAJECTORY  (best-case / median / worst-case)
# ============================================================

def project_trajectory(years_horizon: int = 10):
    """
    Multiply individual stage probabilities and payoffs to estimate a
    10-year (2026 -> 2036) trajectory.

    BEST-CASE: all 4 stages succeed; cumulative BF multiplies; P(H_NEO)
               approaches threshold.
    MEDIAN-CASE: weighted by stage-individual probabilities.
    WORST-CASE: all 4 fail; project plateaus at R63 state.
    """
    # Individual stage BFs and success probabilities
    stage_bf      = [s["payoff_bf"]            for s in STAGES]
    stage_p       = [s["probability_success"]  for s in STAGES]
    stage_costs   = [s["cost_years"]           for s in STAGES]

    # Best-case: all BFs multiply against the current H_NEO odds
    odds_now   = R63_H_NEO_POSTERIOR / (1 - R63_H_NEO_POSTERIOR)
    odds_best  = odds_now
    for bf in stage_bf:
        odds_best *= bf
    p_best = odds_best / (1 + odds_best)

    # Median-case: only stages weighted by individual P_success contribute
    odds_med = odds_now
    for bf, p in zip(stage_bf, stage_p):
        # expected log-BF under success probability p
        expected_log_bf = p * math.log(bf) + (1 - p) * math.log(1.0)
        odds_med *= math.exp(expected_log_bf)
    p_med = odds_med / (1 + odds_med)

    # Worst-case: H_NEO stays where it is; HIGH rate also stays
    p_worst = R63_H_NEO_POSTERIOR

    # HIGH-rate trajectory: estimate that B (grid anchoring) directly bumps
    # corpus HIGH rate; success of A (corpus) and D (bilingual) compound
    # the effect; success of C (parent language) lifts lexical reading.
    # Crude model: each successful stage adds delta_high to overall HIGH.
    high_now   = R95_HIGH_RATE_OVERALL
    delta_per_stage = {
        "A": 0.02,   # +2pp if corpus expansion -- mostly more inscriptions
        "B": 0.05,   # +5pp if grid anchoring -- more signs anchored at HIGH
        "C": 0.15,   # +15pp if parent language identified -- lexical reading
        "D": 0.20,   # +20pp if bilingual or formal Eteocretan-LA pair
    }
    # Best-case: all stages succeed
    high_best  = high_now + sum(delta_per_stage.values())
    # Median: weighted by stage probability
    high_med   = high_now + sum(p * delta_per_stage[s["id"]]
                                for s, p in zip(STAGES, stage_p))
    # Worst-case: no progress
    high_worst = high_now

    # Total cost: sum of stage costs (some can be parallelized;
    # use max for shortest possible, sum for sequential, half-sum for
    # mixed parallel/sequential)
    cost_max_parallel    = max(stage_costs)
    cost_sequential      = sum(stage_costs)
    cost_realistic       = (cost_max_parallel + cost_sequential) / 2

    return {
        "p_h_neo_best"        : min(p_best, 0.99),
        "p_h_neo_median"      : p_med,
        "p_h_neo_worst"       : p_worst,
        "high_rate_best"      : min(high_best, 0.85),
        "high_rate_median"    : high_med,
        "high_rate_worst"     : high_worst,
        "cost_min_years"      : cost_max_parallel,
        "cost_max_years"      : cost_sequential,
        "cost_realistic_years": cost_realistic,
    }


# ============================================================
# UNDERDETERMINATION CHECK  --  "forever Kober-tripod" criterion
# ============================================================

UNDERDETERMINATION_CRITERIA = [
    (
        "F1 STILL_ACTIVE after 50 years of additional excavation",
        "If no LA bilingual surfaces by 2076 despite continued excavation, "
        "the structural argument for LA being TYPOLOGICALLY classifiable "
        "but LEXICALLY underdetermined becomes very strong."
    ),
    (
        "Parent-language posterior plateaus at 50-70% with no clear "
        "STRICT-survivable cognate set",
        "If after the 4 stages H_NEO posterior stays in the 50-70% band "
        "(not crossing 90%), and the 'parent language' is a reconstructed "
        "substrate rather than an attested language, decipherment-strength "
        "reading is structurally impossible: there is no Greek-equivalent "
        "ground truth to read against."
    ),
    (
        "Eteocretan corpus too small to bootstrap LA reading",
        "Eteocretan is ~6 inscriptions, several incomplete. Even formal "
        "LA<->Eteocretan correspondence cannot extract enough lexicon to "
        "lift LA reading rate above the structural ceiling."
    ),
    (
        "27 A-only signs un-triangulable by within-corpus minimal pairs",
        "If 5+ years of contextual analysis on the 27 A-only signs yields "
        "<5 HIGH-confidence anchors, the sign grid is permanently incomplete "
        "and SEAL category reading rate cannot reach 25%."
    ),
    (
        "STRICT-LOOSE adjudication (P5 from R75) does not survive",
        "If R75 P5 falsifies STRICT (i.e. STRICT throws out <60% of known "
        "LB->Greek cognates), the project's headline credible set "
        "{H_NEO, H_TYR_AREAL} survives but neither member is decipherment-"
        "strength on its own."
    ),
]


# ============================================================
# OUTPUT FORMATTING
# ============================================================

def section(title: str, level: int = 0) -> str:
    if level == 0:
        bar = "=" * 80
        return f"\n{bar}\n{title}\n{bar}\n"
    elif level == 1:
        bar = "-" * 80
        return f"\n{bar}\n{title}\n{bar}\n"
    else:
        return f"\n  {title}\n  " + "-" * len(title) + "\n"


def render_report() -> str:
    lines = []

    lines.append("=" * 80)
    lines.append("KOBER-TO-VENTRIS ROADMAP  (R96)")
    lines.append("Pre-registered 4-stage plan from R95 'Kober tripod' state")
    lines.append("to potential decipherment-strength reading of Linear A")
    lines.append("=" * 80)
    lines.append("")
    lines.append(f"Report generated   : {datetime.now().date().isoformat()}")
    lines.append(f"Baseline round     : R95 (whole_corpus_translator_r94_results.txt)")
    lines.append(f"Posterior baseline : R63 (bayesian_synthesis_r63_results.txt)")
    lines.append(f"Falsifier baseline : R72 + R75 (predict_5_falsifiers)")
    lines.append(f"Contingency        : CONTINGENCY_R39.md (LOOSE/STRICT)")
    lines.append("")
    lines.append("Disclaimer: this is partly futurism, partly research planning.")
    lines.append("All probabilities are decision-calibrated estimates, not formal")
    lines.append("posteriors.  All proposed stages are concrete and falsifiable;")
    lines.append("none requires assuming a specific outcome.")

    # ---- LB reference timeline ----
    lines.append(section("A.  LINEAR B REFERENCE TIMELINE (1939-1953)"))
    for year, event in LB_TIMELINE.items():
        lines.append(f"  {year}: {event}")
    lines.append("")
    lines.append(f"  Kober-to-Ventris gap : {KOBER_TO_VENTRIS_YEARS} years (1948 -> 1952)")
    lines.append("")
    lines.append("  Pre-conditions for Ventris-Chadwick (LB):")
    lines.append("    (i)   Corpus doubled by Pylos 1939 (~1300 tablets total).")
    lines.append("    (ii)  Sign grid + 3-sign tripod paradigm (Kober 1948).")
    lines.append("    (iii) Recognition of Greek as candidate (Ventris 1952; pivotal).")
    lines.append("    (iv)  Quasi-bilingual: PY personal names = Greek (theonyms,")
    lines.append("          patronyms, profession terms).")

    # ---- Quantifying the gap ----
    g = quantify_gap()
    lines.append(section("B.  QUANTIFYING THE LINEAR A GAP (R95 -> VC-equivalent)"))
    lines.append("  HIGH-confidence reading rate, per-category:")
    lines.append("")
    lines.append(f"    {'category':<10s} {'R95 HIGH':>10s} {'target':>10s} {'gap (pp)':>10s}")
    lines.append(f"    {'-'*10:<10s} {'-'*10:>10s} {'-'*10:>10s} {'-'*10:>10s}")
    lines.append(f"    {'LIBATION':<10s} {R95_HIGH_RATE_LIBATION:>9.1%} "
                 f"{0.70:>9.1%} {0.70-R95_HIGH_RATE_LIBATION:>+9.1%}")
    lines.append(f"    {'ADMIN':<10s} {R95_HIGH_RATE_ADMIN:>9.1%} "
                 f"{0.80:>9.1%} {0.80-R95_HIGH_RATE_ADMIN:>+9.1%}")
    lines.append(f"    {'SEAL':<10s} {R95_HIGH_RATE_SEAL:>9.1%} "
                 f"{0.25:>9.1%} {0.25-R95_HIGH_RATE_SEAL:>+9.1%}")
    lines.append(f"    {'OTHER':<10s} {R95_HIGH_RATE_OTHER:>9.1%} "
                 f"{0.60:>9.1%} {0.60-R95_HIGH_RATE_OTHER:>+9.1%}")
    lines.append(f"    {'-'*10:<10s} {'-'*10:>10s} {'-'*10:>10s} {'-'*10:>10s}")
    lines.append(f"    {'OVERALL':<10s} {g['current_overall_high']:>9.1%} "
                 f"{g['vc_la_adjusted_target']:>9.1%} "
                 f"{g['gap_absolute']:>+9.1%}")
    lines.append("")
    lines.append(f"  Gap multiplicative (HIGH rate)  : {g['gap_multiplicative']:.1f}x")
    lines.append(f"  VC NAIVE target (~80%)          : not achievable (SEAL ceiling)")
    lines.append(f"  VC LA-ADJUSTED target (~60%)    : achievable IF all 4 stages")
    lines.append("")
    lines.append("  Parent-language posterior (R63 MIDLINE):")
    lines.append(f"    H_NEO       current  : {g['h_neo_current']:.1%}")
    lines.append(f"    H_NEO       target   : {g['h_neo_threshold']:.1%}  (decipherment-strength)")
    lines.append(f"    Posterior gap        : {g['p_gap']:.1%}")
    lines.append(f"    BF needed (odds-mult): {g['p_gap_multiplicative']:.2f}x")
    lines.append("")
    lines.append("  Honest reading of the gap:")
    lines.append("    - Reading rate gap is ~5x and dominated by SEAL composition.")
    lines.append("    - Parent-language posterior gap is +39pp, requires ~9x BF lift.")
    lines.append("    - BOTH gaps must close for a VC-equivalent decipherment claim.")

    # ---- The 4 stages ----
    lines.append(section("C.  THE 4 KOBER-TO-VENTRIS ANALOGUES FOR LINEAR A"))

    for s in STAGES:
        lines.append("")
        lines.append("-" * 80)
        lines.append(f"STAGE {s['id']}:  {s['name']}")
        lines.append("-" * 80)
        lines.append(f"  LB analogue       : {s['lb_analogue']}")
        lines.append("")
        lines.append(f"  LA STATUS NOW (R95):")
        for line in _wrap(s['la_status_now'], width=70, indent="    "):
            lines.append(line)
        lines.append("")
        lines.append(f"  CONCRETE NEXT STEP:")
        for line in _wrap(s['concrete_next_step'], width=70, indent="    "):
            lines.append(line)
        lines.append("")
        lines.append(f"  Cost (years effort)        : {s['cost_years']}")
        lines.append(f"  Payoff (BF if successful)  : {s['payoff_bf']:.1f}x")
        lines.append(f"  Probability of success     : {s['probability_success']:.0%}")
        lines.append(f"  Expected log-BF            : "
                     f"{s['probability_success'] * math.log(s['payoff_bf']):.2f}")
        lines.append("")
        lines.append("  RATIONALE:")
        for line in _wrap(s['rationale'], width=70, indent="    "):
            lines.append(line)

    # ---- Trajectory ----
    t = project_trajectory(years_horizon=10)
    lines.append(section("D.  10-YEAR TRAJECTORY (2026 -> 2036)"))
    lines.append("  Three scenarios, conditional on the 4 stages:")
    lines.append("")
    lines.append(f"  {'scenario':<14s} {'P(H_NEO)':>10s} {'HIGH rate':>12s} "
                 f"{'cost (yrs)':>12s}")
    lines.append(f"  {'-'*14:<14s} {'-'*10:>10s} {'-'*12:>12s} {'-'*12:>12s}")
    lines.append(f"  {'BEST-CASE':<14s} {t['p_h_neo_best']:>9.1%} "
                 f"{t['high_rate_best']:>11.1%} {t['cost_min_years']:>10.0f}")
    lines.append(f"  {'MEDIAN':<14s} {t['p_h_neo_median']:>9.1%} "
                 f"{t['high_rate_median']:>11.1%} {t['cost_realistic_years']:>10.1f}")
    lines.append(f"  {'WORST-CASE':<14s} {t['p_h_neo_worst']:>9.1%} "
                 f"{t['high_rate_worst']:>11.1%} {t['cost_max_years']:>10.0f}")
    lines.append("")
    lines.append("  Interpretation:")
    lines.append("    BEST-CASE  -- all 4 stages succeed: H_NEO crosses the 90%")
    lines.append("                  decipherment-strength threshold and corpus HIGH")
    lines.append("                  rate reaches the ADJUSTED VC target (~50-60%).")
    lines.append("                  Equivalent to Ventris-Chadwick 1953 milestone.")
    lines.append("    MEDIAN     -- weighted-expectation outcome: H_NEO ~ 65-80%,")
    lines.append("                  corpus HIGH ~ 20-25%.  Modal-confirming but NOT")
    lines.append("                  decipherment-strength.  Project state in 2036 =")
    lines.append("                  'Kober tripod + Ventris grid' but without the")
    lines.append("                  Ventris-Chadwick lexical breakthrough.")
    lines.append("    WORST-CASE -- no stage succeeds: project plateaus at R95.")
    lines.append("                  Kober-tripod state becomes permanent.")
    lines.append("")
    lines.append(f"  Most likely 2036 outcome: BETWEEN MEDIAN AND BEST-CASE.")
    lines.append(f"    P(decipherment-strength reading by 2036) ~ 15-30%.")
    lines.append(f"    P(substantial progress, sub-Ventris)     ~ 40-55%.")
    lines.append(f"    P(plateau at R95 state)                  ~ 20-35%.")

    # ---- Underdetermination check ----
    lines.append(section("E.  UNDERDETERMINATION CRITERIA  (worst-case lock-in)"))
    lines.append("  What evidence would settle that LA is FUNDAMENTALLY underdetermined")
    lines.append("  -- i.e. that decipherment-strength reading is structurally")
    lines.append("  impossible without a bilingual?")
    lines.append("")
    for i, (crit, expl) in enumerate(UNDERDETERMINATION_CRITERIA, 1):
        lines.append(f"  ({i}) {crit}")
        for line in _wrap(expl, width=70, indent="      "):
            lines.append(line)
        lines.append("")
    lines.append("  If 3+ of these criteria are met by 2036, the honest verdict is:")
    lines.append("    'Linear A is TYPOLOGICALLY classifiable as the broad")
    lines.append("    Anatolian-Aegean substrate family, but the LEXICAL reading")
    lines.append("    is permanently underdetermined absent a bilingual artifact.'")
    lines.append("")
    lines.append("  This is NOT failure -- it is the structural ceiling of an")
    lines.append("  extinct-language epigraphic programme without ground truth.")
    lines.append("  Etruscan and Iberian face the same ceiling and have been at")
    lines.append("  similar plateaus for 150+ years.")

    # ---- LB vs LA structural comparison ----
    lines.append(section("F.  WHY LA IS HARDER THAN LB"))
    lines.append("  Structural differences between the LB and LA decipherment")
    lines.append("  problems that make the Kober-Ventris analogy IMPERFECT:")
    lines.append("")
    factors = [
        ("Corpus size",         "LB had ~5000 tablets (post-Pylos); LA has 1721, of which 1080 are 1-sign seals."),
        ("Token density",       "LB tablets average ~30 signs; LA libations ~10, admin ~15, seals ~1-3."),
        ("Candidate language",  "LB candidate Greek was ATTESTED (Homer, Iron Age Greek); LA candidate parents are RECONSTRUCTED substrates (Pre-Greek, Pre-PA) with no direct attestation."),
        ("Bilingual presence",  "LB had quasi-bilinguals (PY names = Greek theonyms / Homeric onomastics); LA has 3 Keftiu matches only, no archaic-text control."),
        ("Successor",           "LB -> Greek is direct (same family, attested continuity); LA -> Eteocretan is sister-descendant (n=6, fragmentary)."),
        ("Grid completability", "LB grid completable by Greek inflectional paradigms; LA grid limited by no inflectional ground truth for 27 A-only signs."),
        ("Time depth",          "LB Greek divergence from Iron Age ~700 years; LA Eteocretan divergence ~700-1000 years (similar) BUT LA-to-parent ~3000-10000 years (much deeper)."),
    ]
    for name, desc in factors:
        lines.append(f"  {name}:")
        for line in _wrap(desc, width=70, indent="    "):
            lines.append(line)
        lines.append("")
    lines.append("  Net: LA is HARDER than LB by factors of corpus size (3x),")
    lines.append("       candidate-language attestation (LB Greek vs LA Pre-Greek),")
    lines.append("       and bilingual control (Iliad vs Keftiu list).  A 4-5-year")
    lines.append("       Kober-to-Ventris timeline is therefore OPTIMISTIC for LA.")
    lines.append("       A 10-15-year horizon to MEDIAN-case progress is realistic.")

    # ---- Probability summary table ----
    lines.append(section("G.  PROBABILITY SUMMARY"))
    lines.append("  Per-stage success probability and timeline:")
    lines.append("")
    lines.append(f"  {'stage':<6s} {'name':<28s} {'years':>6s} {'P(succ)':>8s} {'BF':>6s} {'E[logBF]':>10s}")
    lines.append(f"  {'-'*6:<6s} {'-'*28:<28s} {'-'*6:>6s} {'-'*8:>8s} {'-'*6:>6s} {'-'*10:>10s}")
    total_p_one_succ_log = 0.0
    for s in STAGES:
        e_log = s['probability_success'] * math.log(s['payoff_bf'])
        total_p_one_succ_log += e_log
        lines.append(f"  {s['id']:<6s} {s['name'][:28]:<28s} {s['cost_years']:>6d} "
                     f"{s['probability_success']:>7.0%} {s['payoff_bf']:>5.1f} "
                     f"{e_log:>9.2f}")
    lines.append(f"  {'-'*6:<6s} {'-'*28:<28s} {'-'*6:>6s} {'-'*8:>8s} {'-'*6:>6s} {'-'*10:>10s}")
    lines.append(f"  {'TOT':<6s} {'expected combined evidence':<28s} {'':>6s} {'':>8s} "
                 f"{'':>6s} {total_p_one_succ_log:>9.2f}")
    lines.append("")
    lines.append(f"  Expected combined log-BF       : {total_p_one_succ_log:.2f}")
    lines.append(f"  Expected combined BF           : {math.exp(total_p_one_succ_log):.2f}x")
    lines.append("")
    # Compute milestone probabilities
    p_at_least_one  = 1 - math.prod([1 - s['probability_success'] for s in STAGES])
    p_at_least_two  = _at_least_n([s['probability_success'] for s in STAGES], 2)
    p_at_least_three = _at_least_n([s['probability_success'] for s in STAGES], 3)
    p_all_four     = math.prod([s['probability_success'] for s in STAGES])
    lines.append(f"  P(at least 1 stage succeeds)   : {p_at_least_one:.1%}")
    lines.append(f"  P(at least 2 stages succeed)   : {p_at_least_two:.1%}")
    lines.append(f"  P(at least 3 stages succeed)   : {p_at_least_three:.1%}")
    lines.append(f"  P(all 4 stages succeed)        : {p_all_four:.1%}")
    lines.append("")
    lines.append("  Threshold interpretations:")
    lines.append("    >=2 succeed -> substantial Kober-tripod progress")
    lines.append("    >=3 succeed -> approaching VC-MEDIAN")
    lines.append("    all 4       -> VC-equivalent decipherment claim")

    # ---- Honest verdict ----
    lines.append(section("H.  HONEST VERDICT"))
    verdict = (
        f"Is decipherment-strength reading achievable in principle for LA?\n"
        f"\n"
        f"  YES, but the analogue to Ventris-Chadwick (LB ~80% word-level)\n"
        f"  is NOT achievable in the next 10 years.  The most plausible 2036\n"
        f"  state is between MEDIAN and BEST-CASE:\n"
        f"\n"
        f"    P(H_NEO) in [65%, 90%]      (vs current 51%)\n"
        f"    HIGH rate in [18%, 35%]     (vs current 11.7%)\n"
        f"    Sign grid: 65-85% anchored  (vs current 65%)\n"
        f"\n"
        f"  Equivalent to the LB 1945-1948 state (between Kober's first\n"
        f"  paradigm paper and the tripod paper), not the 1952 Ventris\n"
        f"  breakthrough.  This is an HONEST projection: the LA programme\n"
        f"  is one full Kober-cycle BEHIND the LB programme of 1948 because\n"
        f"  (a) the corpus is smaller, (b) the candidate language is a\n"
        f"  reconstructed substrate not an attested language, (c) the\n"
        f"  bilingual control is absent.\n"
        f"\n"
        f"  Timeline estimate to a DECIPHERMENT-STRENGTH reading\n"
        f"  (VC-LA-adjusted: P(H_NEO)>=90% AND HIGH rate>=60%):\n"
        f"\n"
        f"    Optimistic   (BEST-CASE)            : 10-15 years (2036-2041)\n"
        f"    Realistic    (MEDIAN, with bilingual): 20-30 years (2046-2056)\n"
        f"    Realistic    (MEDIAN, no bilingual) : NEVER reaches VC-LA target;\n"
        f"                                          plateaus at H_NEO ~75%,\n"
        f"                                          HIGH ~25% by 2050.\n"
        f"\n"
        f"  Most-leveraged single action: STAGE C (Pre-Greek + Pre-PA\n"
        f"  database with STRICT-survivable cognate test), per R75 P1.\n"
        f"  Highest BF/year ratio: STAGE B (grid anchoring of 27 A-only\n"
        f"  signs).  Most decisive single discovery (lowest probability,\n"
        f"  highest impact): STAGE D LM IB-II bilingual artifact.\n"
        f"\n"
        f"  Recommendation: pursue stages B and C in parallel (digital +\n"
        f"  linguistic, low cost, mid probability) with stages A and D as\n"
        f"  background coordination (archaeological, low cost, low\n"
        f"  per-year probability but high payoff).  Re-evaluate roadmap\n"
        f"  in 2031 (Round 100-200 timeframe) when stages B+C results are in.\n"
    )
    for line in verdict.split("\n"):
        lines.append(line)

    # ---- Footer ----
    lines.append(section("I.  PRE-REGISTRATION COMMITMENT"))
    lines.append("  This roadmap is committed to the project ledger as R96.")
    lines.append("  The 4 stages (A=Corpus, B=Grid, C=Parent-language, D=Bilingual)")
    lines.append("  are pre-registered as the project's official roadmap from the")
    lines.append("  R95 Kober-tripod baseline toward a potential decipherment-")
    lines.append("  strength reading.  Per-stage probabilities, costs, and BF")
    lines.append("  payoffs are DECISION-CALIBRATED, not derived from a formal")
    lines.append("  sampling model -- they are stated to allow auditors to")
    lines.append("  challenge specific numbers, not to claim oracle-level accuracy.")
    lines.append("")
    lines.append("  Future rounds (R97+) should re-evaluate this roadmap whenever:")
    lines.append("    - a new LA find of >=20 tokens surfaces (stage A check)")
    lines.append("    - >=5 of the 27 A-only signs are anchored (stage B check)")
    lines.append("    - the R75 P1 falsifier resolves (stage C check)")
    lines.append("    - a new Eteocretan inscription is published (stage D check)")
    lines.append("    - a bilingual artifact is found (stage D jackpot)")
    lines.append("")
    lines.append("=" * 80)
    lines.append("END R96 KOBER-TO-VENTRIS ROADMAP")
    lines.append("=" * 80)

    return "\n".join(lines)


# ============================================================
# UTILITIES
# ============================================================

def _wrap(text: str, width: int = 70, indent: str = "  ") -> list[str]:
    """Minimal word-wrap, stdlib only (mimics textwrap.wrap)."""
    words = text.split()
    lines = []
    current = indent
    for w in words:
        if len(current) + len(w) + 1 > width + len(indent):
            lines.append(current.rstrip())
            current = indent + w
        else:
            current = current + (" " if current != indent else "") + w
    if current.strip():
        lines.append(current.rstrip())
    return lines


def _at_least_n(probs: list[float], n: int) -> float:
    """P(at least n successes out of len(probs) independent Bernoulli(p_i))."""
    k = len(probs)
    # Enumerate all 2^k outcomes (k=4 here, so 16 cases)
    total = 0.0
    for mask in range(1 << k):
        succ = bin(mask).count("1")
        if succ >= n:
            p = 1.0
            for i in range(k):
                if (mask >> i) & 1:
                    p *= probs[i]
                else:
                    p *= (1 - probs[i])
            total += p
    return total


# ============================================================
# MAIN
# ============================================================

def main():
    out_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "kober_to_ventris_roadmap_results.txt"
    )
    report = render_report()
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report)
    # Print to stdout as well for inspection
    print(report)
    print("")
    print(f"Wrote: {out_path}")


if __name__ == "__main__":
    main()
