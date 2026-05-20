"""
ROUND 146 -- JOINT MODAL LANDSCAPE & FLIP-SENSITIVITY ANALYSIS
================================================================

Motivation
----------
R143 (l1_l2_posterior_r142.py) showed L2 H_HATTIC rose dramatically
from 12.44% (R107) to 30.31% (R142), while L2 H_HITTITE moved from
51.83% to 49.99%.  The L2 modal still survives as H_HITTITE, but the
margin shrunk by an order of magnitude.

The joint modal triple (R142):
  #1 (H_NEO, H_TYR_GENETIC, H_HITTITE) @ 20.10%
  #3 (H_NEO, H_TYR_GENETIC, H_HATTIC ) @ 12.18%
  ratio = 20.10 / 12.18 = 1.65

If a single new piece of L2 evidence delivers a likelihood ratio
L_HATTIC / L_HITTITE > 1.65x, the joint modal flips.

R146 asks: how close are we to that flip?  What would deliver the
required 1.65x ratio?  How does the answer change under R138
catalogue-correlation uncertainty?

Algorithm
---------
1.  Reproduce R142 L1 + L2 marginals from the R107 + R109/R127/R131/R135
    evidence ledger.
2.  Reproduce R136 CORE marginals (already pinned in R136 line state).
3.  Recompute the joint top-10 (H_CORE, H_L1, H_L2) triples by
    P(triple) = P(CORE) * P(L1) * P(L2) under independence.
4.  Compute flip thresholds:
    a) Top-1 vs Top-2 ratio (joint modal stability)
    b) Top-1 vs Top-3 (the H_HATTIC alternative)
    c) Marginal-level ratio L2 H_HITTITE / L2 H_HATTIC
5.  Sensitivity: what L_ratio shift would flip the joint modal?
6.  Pre-register NF26 falsifier.
7.  Replay across R138 correlation scenarios (INDEP / MILD / MOD / HALF /
    FULL).
8.  Honest verdict.

Constraints
-----------
* Stdlib only.
* No fabrication; numbers must be derived from the recorded ledgers.
* Be honest about the 1.65x threshold: it is a SINGLE-PIECE flip
  threshold under conditional independence.  Cumulative pieces could
  do it together at smaller individual L-ratios.
"""

import math
import os
from datetime import datetime


# ---------------------------------------------------------------------------
# 1.  PRIORS
# ---------------------------------------------------------------------------

CORE_PRIOR = {
    'H_NEO':       0.20,
    'H_PREGREEK':  0.13,
    'H_ANATOLIAN': 0.27,
    'H_ISOLATE':   0.25,
    'H_OTHER':     0.15,
}

L1_PRIOR = {
    'H_TYR_GENETIC': 0.30,
    'H_TYR_AREAL':   0.50,
    'H_OTHER':       0.20,
}

L2_PRIOR = {
    'H_HATTIC':  0.20,
    'H_HITTITE': 0.20,
    'H_LUWIAN':  0.20,
    'H_HURRIAN': 0.20,
    'H_OTHER':   0.20,
}


# ---------------------------------------------------------------------------
# 2.  EVIDENCE LIKELIHOODS  (verbatim from R136/R142 ledgers)
# ---------------------------------------------------------------------------

# --- CORE evidence (R136: 10 pieces) ---------------------------------------
# Likelihoods verbatim from hierarchical_bayesian_r136.py
CORE_EVIDENCE = [
    ('R55_CLEAN_closest_family', {
        'H_NEO': 0.75, 'H_PREGREEK': 1.00, 'H_ANATOLIAN': 0.80,
        'H_ISOLATE': 0.50, 'H_OTHER': 0.50,
    }),
    ('R55_CLEAN_vs_HEAVY_separation', {
        'H_NEO': 0.85, 'H_PREGREEK': 0.85, 'H_ANATOLIAN': 0.75,
        'H_ISOLATE': 0.85, 'H_OTHER': 0.50,
    }),
    ('R57a_Beekes_markers_absent_in_CLEAN', {
        'H_NEO': 0.85, 'H_PREGREEK': 0.10, 'H_ANATOLIAN': 0.85,
        'H_ISOLATE': 0.85, 'H_OTHER': 0.70,
    }),
    ('R57b_R102_lexical_Pre-Greek_search_CLEAN', {
        'H_NEO': 0.75, 'H_PREGREEK': 0.30, 'H_ANATOLIAN': 0.75,
        'H_ISOLATE': 0.80, 'H_OTHER': 0.60,
    }),
    ('R61_TOPONYM_Pre-Greek_suffix_preservation', {
        'H_NEO': 0.75, 'H_PREGREEK': 1.00, 'H_ANATOLIAN': 0.40,
        'H_ISOLATE': 0.50, 'H_OTHER': 0.50,
    }),
    ('R88_PN_onomastic_LA-CORE_majority', {
        'H_NEO': 0.85, 'H_PREGREEK': 0.80, 'H_ANATOLIAN': 0.50,
        'H_ISOLATE': 0.65, 'H_OTHER': 0.50,
    }),
    ('R71_substratum_loss_profile', {
        'H_NEO': 0.80, 'H_PREGREEK': 0.80, 'H_ANATOLIAN': 0.80,
        'H_ISOLATE': 0.40, 'H_OTHER': 0.50,
    }),
    ('R109_non-B14_cross-source_corroboration', {
        'H_NEO': 0.75, 'H_PREGREEK': 1.00, 'H_ANATOLIAN': 0.55,
        'H_ISOLATE': 0.30, 'H_OTHER': 0.50,
    }),
    ('R127_un-syllabarised_phonotactic_ranking', {
        'H_NEO': 0.85, 'H_PREGREEK': 0.15, 'H_ANATOLIAN': 0.90,
        'H_ISOLATE': 0.65, 'H_OTHER': 0.50,
    }),
    ('R135_tier2_triple_witness_Bonferroni', {
        'H_NEO': 1.00, 'H_PREGREEK': 0.55, 'H_ANATOLIAN': 0.90,
        'H_ISOLATE': 0.35, 'H_OTHER': 0.50,
    }),
]

# --- L1 evidence (R142) ----------------------------------------------------
# Likelihoods verbatim from l1_l2_posterior_r142.py.  R107 baseline (3 pieces) +
# R127 added.  R109/R135 are L1-NEUTRAL/CORE-routed.
L1_EVIDENCE = [
    ('R44_R59_STRICT_cognates_3of3_TYR-only', {
        'H_TYR_GENETIC': 0.95, 'H_TYR_AREAL': 0.60, 'H_OTHER': 0.15,
    }),
    ('R59_BF_Tyrsenian_specific_vs_areal', {
        'H_TYR_GENETIC': 0.90, 'H_TYR_AREAL': 0.55, 'H_OTHER': 0.30,
    }),
    ('R88_PN_onomastic_Tyrsenian-L1_13pct', {
        'H_TYR_GENETIC': 0.85, 'H_TYR_AREAL': 0.85, 'H_OTHER': 0.20,
    }),
    ('R127_Etruscan_rank_5of6_un-syllabarised', {
        'H_TYR_GENETIC': 0.55, 'H_TYR_AREAL': 0.75, 'H_OTHER': 0.60,
    }),
]

# --- L2 evidence (R142) ----------------------------------------------------
# Likelihoods verbatim from l1_l2_posterior_r142.py.
L2_EVIDENCE = [
    ('R56_HEAVY_per_word_winning_family', {
        'H_HATTIC': 0.20, 'H_HITTITE': 0.75, 'H_LUWIAN': 0.30,
        'H_HURRIAN': 0.80, 'H_OTHER': 0.40,
    }),
    ('R57c_HEAVY_vs_CLEAN_log10_BF_enrichment', {
        'H_HATTIC': 0.90, 'H_HITTITE': 0.80, 'H_LUWIAN': 0.75,
        'H_HURRIAN': 0.30, 'H_OTHER': 0.35,
    }),
    ('R88_PN_onomastic_Anatolian-L2_vs_Hurrian', {
        'H_HATTIC': 0.60, 'H_HITTITE': 0.75, 'H_LUWIAN': 0.65,
        'H_HURRIAN': 0.45, 'H_OTHER': 0.40,
    }),
    ('R127_Hattic_closest_un-syllabarised', {
        'H_HATTIC': 0.85, 'H_HITTITE': 0.60, 'H_LUWIAN': 0.55,
        'H_HURRIAN': 0.70, 'H_OTHER': 0.40,
    }),
    ('R131_Hattic_STRICT_cognates', {
        'H_HATTIC': 0.85, 'H_HITTITE': 0.55, 'H_LUWIAN': 0.45,
        'H_HURRIAN': 0.40, 'H_OTHER': 0.30,
    }),
    ('R135_A-TA-NA_HEAVY_Hattic_triangulation', {
        'H_HATTIC': 0.75, 'H_HITTITE': 0.65, 'H_LUWIAN': 0.55,
        'H_HURRIAN': 0.50, 'H_OTHER': 0.45,
    }),
]


# ---------------------------------------------------------------------------
# 3.  POSTERIOR HELPERS
# ---------------------------------------------------------------------------

def bayes_update(prior, likelihoods):
    """One Bayesian update step.  Returns normalised posterior dict."""
    unnorm = {h: prior[h] * likelihoods[h] for h in prior}
    z = sum(unnorm.values())
    return {h: v / z for h, v in unnorm.items()}


def accumulate(prior, evidence):
    """Apply each likelihood vector in order.  Returns final posterior."""
    p = dict(prior)
    for _name, ll in evidence:
        p = bayes_update(p, ll)
    return p


def sorted_dict(d):
    return dict(sorted(d.items(), key=lambda kv: -kv[1]))


# ---------------------------------------------------------------------------
# 4.  JOINT-MODAL LANDSCAPE
# ---------------------------------------------------------------------------

def joint_top_n(p_core, p_l1, p_l2, n=20):
    """All triples (core, l1, l2) with P(triple) under independence."""
    triples = []
    for c, pc in p_core.items():
        for l1, p1 in p_l1.items():
            for l2, p2 in p_l2.items():
                triples.append(((c, l1, l2), pc * p1 * p2))
    triples.sort(key=lambda x: -x[1])
    return triples[:n]


# ---------------------------------------------------------------------------
# 5.  RUN R142 BASELINE
# ---------------------------------------------------------------------------

p_core_r136 = accumulate(CORE_PRIOR, CORE_EVIDENCE)
p_l1_r142 = accumulate(L1_PRIOR, L1_EVIDENCE)
p_l2_r142 = accumulate(L2_PRIOR, L2_EVIDENCE)

triples_baseline = joint_top_n(p_core_r136, p_l1_r142, p_l2_r142, n=20)


# ---------------------------------------------------------------------------
# 6.  R138 CORRELATION-AWARE CORE MARGINALS
# ---------------------------------------------------------------------------
# Values pinned from R138 line state:
#   INDEPENDENCE   75.83 / 21.12 / 0.50 / 1.84 / 0.71
#   MILD           75.77 / 21.13 / 0.51 / 1.88 / 0.71
#   MODERATE       75.33 / 21.21 / 0.54 / 2.15 / 0.77
#   HALF           70.95 / 21.96 / 0.85 / 4.92 / 1.32
#   FULL           70.95 / 21.96 / 0.85 / 4.92 / 1.32
# (these are the CORE marginals; L1/L2 do not depend on the CORE correlation
# scenario in R138's design.)

R138_SCENARIOS = {
    'INDEPENDENCE': {
        'H_NEO': 0.7583, 'H_PREGREEK': 0.0050,
        'H_ANATOLIAN': 0.2112, 'H_ISOLATE': 0.0184, 'H_OTHER': 0.0071,
    },
    'MILD-CORRELATED': {
        'H_NEO': 0.7577, 'H_PREGREEK': 0.0051,
        'H_ANATOLIAN': 0.2113, 'H_ISOLATE': 0.0188, 'H_OTHER': 0.0071,
    },
    'MODERATE-CORRELATED': {
        'H_NEO': 0.7533, 'H_PREGREEK': 0.0054,
        'H_ANATOLIAN': 0.2121, 'H_ISOLATE': 0.0215, 'H_OTHER': 0.0077,
    },
    'HALF-CORRELATED': {
        'H_NEO': 0.7095, 'H_PREGREEK': 0.0085,
        'H_ANATOLIAN': 0.2196, 'H_ISOLATE': 0.0492, 'H_OTHER': 0.0132,
    },
    'FULLY-CORRELATED': {
        'H_NEO': 0.7095, 'H_PREGREEK': 0.0085,
        'H_ANATOLIAN': 0.2196, 'H_ISOLATE': 0.0492, 'H_OTHER': 0.0132,
    },
}


# ---------------------------------------------------------------------------
# 7.  WRITE THE REPORT
# ---------------------------------------------------------------------------

OUT_PATH = os.path.join(os.path.dirname(__file__),
                        'joint_modal_landscape_r146_results.txt')

lines = []
add = lines.append

add('=' * 80)
add('ROUND 146 -- JOINT MODAL LANDSCAPE & FLIP-SENSITIVITY ANALYSIS')
add('Bracketing the R143 (H_NEO, H_TYR_GENETIC, H_HITTITE) modal triple')
add('=' * 80)
add('')
add('Date: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
add('')

# ---- A. MARGINALS REPRODUCTION --------------------------------------------
add('=' * 80)
add('A. REPRODUCE R142 / R136 MARGINALS')
add('=' * 80)
add('')

add('  R136 CORE marginal (10 pieces):')
add('    {:<14} {:>10} {:>10} {:>10}'.format('hyp', 'prior', 'R136', 'pin'))
add('    ' + '-' * 50)
R136_PIN = {
    'H_NEO': 0.7583, 'H_PREGREEK': 0.0050,
    'H_ANATOLIAN': 0.2112, 'H_ISOLATE': 0.0184, 'H_OTHER': 0.0071,
}
for h in CORE_PRIOR:
    add('    {:<14} {:>9.2f}% {:>9.2f}% {:>9.2f}%'.format(
        h, CORE_PRIOR[h] * 100, p_core_r136[h] * 100, R136_PIN[h] * 100))
max_core_dev = max(abs(p_core_r136[h] - R136_PIN[h]) for h in R136_PIN)
add('    max |derived - pin| = {:.2e}'.format(max_core_dev))
add('')

add('  R142 L1 marginal (4 pieces):')
add('    {:<16} {:>10} {:>10} {:>10}'.format('hyp', 'prior', 'R142', 'pin'))
add('    ' + '-' * 55)
R142_L1_PIN = {
    'H_TYR_GENETIC': 0.5302, 'H_TYR_AREAL': 0.4651, 'H_OTHER': 0.0048,
}
for h in L1_PRIOR:
    add('    {:<16} {:>9.2f}% {:>9.2f}% {:>9.2f}%'.format(
        h, L1_PRIOR[h] * 100, p_l1_r142[h] * 100, R142_L1_PIN[h] * 100))
max_l1_dev = max(abs(p_l1_r142[h] - R142_L1_PIN[h]) for h in R142_L1_PIN)
add('    max |derived - pin| = {:.2e}'.format(max_l1_dev))
add('')

add('  R142 L2 marginal (6 pieces):')
add('    {:<10} {:>10} {:>10} {:>10}'.format('hyp', 'prior', 'R142', 'pin'))
add('    ' + '-' * 50)
R142_L2_PIN = {
    'H_HATTIC': 0.3031, 'H_HITTITE': 0.4999, 'H_LUWIAN': 0.1031,
    'H_HURRIAN': 0.0783, 'H_OTHER': 0.0157,
}
for h in L2_PRIOR:
    add('    {:<10} {:>9.2f}% {:>9.2f}% {:>9.2f}%'.format(
        h, L2_PRIOR[h] * 100, p_l2_r142[h] * 100, R142_L2_PIN[h] * 100))
max_l2_dev = max(abs(p_l2_r142[h] - R142_L2_PIN[h]) for h in R142_L2_PIN)
add('    max |derived - pin| = {:.2e}'.format(max_l2_dev))
add('')

if max(max_core_dev, max_l1_dev, max_l2_dev) < 5e-4:
    add('  Reproduction: CONSISTENT (all deltas < 5e-4).')
else:
    add('  Reproduction: WARN (delta > 5e-4).')
add('')

# ---- B. JOINT MODAL LANDSCAPE (TOP-20) ------------------------------------
add('=' * 80)
add('B. JOINT MODAL LANDSCAPE  (CORE_R136 x L1_R142 x L2_R142, independence)')
add('=' * 80)
add('')

add('  Top-20 (H_CORE, H_L1, H_L2) triples:')
add('  {:<3}  {:<12} {:<14} {:<10} {:>10} {:>10}'.format(
    '#', 'H_CORE', 'H_L1', 'H_L2', 'P(triple)', 'cum %'))
add('  ' + '-' * 72)
cum = 0.0
for i, (trip, p) in enumerate(triples_baseline, 1):
    cum += p
    add('  {:<3d}  {:<12} {:<14} {:<10} {:>9.2f}% {:>9.2f}%'.format(
        i, trip[0], trip[1], trip[2], p * 100, cum * 100))
add('')

# Identify the modal and key challengers
modal_trip, modal_p = triples_baseline[0]
runner_trip, runner_p = triples_baseline[1]
add('  Joint modal:  {}  @ {:.2f}%'.format(modal_trip, modal_p * 100))
add('  Runner-up :   {}  @ {:.2f}%'.format(runner_trip, runner_p * 100))
add('  Gap        :   {:+.2f} pp   (ratio {:.3f}x)'.format(
    (modal_p - runner_p) * 100, modal_p / runner_p))
add('')

# Find the closest H_HATTIC-at-L2 triple to use as the flip target
hattic_triples = [(t, p) for t, p in triples_baseline if t[2] == 'H_HATTIC']
hattic_top = hattic_triples[0] if hattic_triples else None
add('  Closest H_HATTIC-at-L2 alternative: {}  @ {:.2f}%'.format(
    hattic_top[0], hattic_top[1] * 100))
add('  Modal-vs-Hattic-best gap: {:+.2f} pp  (ratio {:.3f}x)'.format(
    (modal_p - hattic_top[1]) * 100, modal_p / hattic_top[1]))
add('')

# ---- C. FLIP-THRESHOLD MATHEMATICS ----------------------------------------
add('=' * 80)
add('C. FLIP-THRESHOLD MATHEMATICS')
add('=' * 80)
add('')

add('  The joint modal is fixed by the product')
add('      P(triple) = P(CORE) x P(L1) x P(L2).')
add('  Under independence, the joint flips iff at least one stratum')
add('  marginal modal flips.  CORE and L1 modals are not contested:')
add('')
add('    L1  modal  H_TYR_GENETIC  53.02%')
add('    L1  runner H_TYR_AREAL    46.51%  (ratio 0.877 close; L1 also at risk)')
add('    CORE modal H_NEO          75.83%')
add('    CORE runner H_ANATOLIAN   21.12%  (ratio 0.279; CORE is safe)')
add('    L2  modal  H_HITTITE      49.99%')
add('    L2  runner H_HATTIC       30.31%  (ratio 0.606; L2 closest to flip)')
add('')
add('  Flip-threshold formula:')
add('  ------------------------')
add('  Let P_H = P(H_HITTITE at L2) and P_K = P(H_HATTIC at L2).')
add('  A single new piece of evidence with likelihoods L_H, L_K updates:')
add('    P_H_new = P_H * L_H / Z, P_K_new = P_K * L_K / Z.')
add('  Modal flips iff P_K_new > P_H_new, i.e.  L_K / L_H > P_H / P_K.')
add('')

ratio_l2_hh = p_l2_r142['H_HITTITE'] / p_l2_r142['H_HATTIC']
add('    L2 marginal flip-threshold:')
add('      L_HATTIC / L_HITTITE  >  P_HITTITE / P_HATTIC')
add('      L_HATTIC / L_HITTITE  >  {:.4f} / {:.4f}  =  {:.4f}'.format(
    p_l2_r142['H_HITTITE'], p_l2_r142['H_HATTIC'], ratio_l2_hh))
add('')

ratio_joint = modal_p / hattic_top[1]
add('    JOINT-modal flip-threshold (against best H_HATTIC triple):')
add('      The Hattic-at-L2 triple ({}) shares CORE and L1'.format(hattic_top[0]))
add('      with the modal {}, so the joint ratio EQUALS'.format(modal_trip))
add('      the L2 marginal ratio:')
add('      P(modal) / P(Hattic-best) = {:.4f} / {:.4f} = {:.4f}'.format(
    modal_p, hattic_top[1], ratio_joint))
add('')
add('  -> Single-piece flip threshold:  L_HATTIC / L_HITTITE = {:.3f}x'.format(
    ratio_l2_hh))
add('')

# ---- D. SENSITIVITY: WHAT EVIDENCE WOULD DELIVER 1.65x? -------------------
add('=' * 80)
add('D. SENSITIVITY: WHICH EVIDENCE WOULD DELIVER ' +
    '{:.2f}x ?'.format(ratio_l2_hh))
add('=' * 80)
add('')

add('  Calibration anchors from existing L2 pieces:')
add('  {:<48} {:>10}'.format('piece', 'L_K/L_H'))
add('  ' + '-' * 65)
for name, ll in L2_EVIDENCE:
    r = ll['H_HATTIC'] / ll['H_HITTITE']
    add('  {:<48} {:>9.3f}x'.format(name, r))
add('')

add('  Reading: only R127 + R131 deliver L_K/L_H > 1.4x.  R131 (Hattic STRICT')
add('  cognates) at L_K/L_H = 1.545x is the strongest single L2 piece in the')
add('  current ledger.  A flip requires a piece slightly stronger than R131.')
add('')

add('  Candidate evidence that COULD deliver ~1.65x:')
add('')

add('  D.1  More Hattic STRICT cognates (beyond the current 3 CLEAN + 2 HEAVY)')
add('       Current R131 yielded:')
add('         3 CLEAN-stratum hits (KU-PA, SA-RA2, plus 1)')
add('         2 HEAVY-stratum hits (KA-PA -> kappi, A-TA-NA -> estan)')
add('       If a future re-mining of an expanded Hattic lexicon (e.g.,')
add('       Soysal 2004 corpus + Kassian/Akhmatov 2015 Hattic-Hittite')
add('       glosses) produced 5+ NEW STRICT hits with HEAVY routing,')
add('       L_HATTIC could plausibly rise to ~0.90 with L_HITTITE')
add('       falling to ~0.50, giving L_K/L_H = 1.80x  (flip-eligible).')
add('')

add('  D.2  Hattic-attested theonyms matching LA HEAVY')
add('       Estan (Hattic sun-god) already triangulates A-TA-NA.')
add('       Other Hattic theonyms that could match LA tokens:')
add('         Furusemu      -- earth-mother')
add('         Wurunkatte    -- war-god, "king of the land"')
add('         Kasku         -- moon-god')
add('         Sulinkatte    -- night-storm-god')
add('       LA HEAVY tokens to mine for matches: A-DI-KI-TE, U-NA-RU-')
add('       KA-NA, RA-WI-TI, SI-RU-KI-NA, etc.  IF 2-3 of these match')
add('       at STRICT phon>=0.7, L_K/L_H could rise to ~1.7x  (flip).')
add('')

add('  D.3  Hattic-Crete archaeological / genetic evidence')
add('       Lazaridis 2017 + Mathieson 2018 aDNA suggested')
add('       Aegean BA populations had a strong Anatolian Neolithic')
add('       component but did not isolate a Hattic vs Hittite donor.')
add('       A new aDNA paper isolating a CENTRAL-ANATOLIAN (Hattic')
add('       homeland) contribution to Cretan MM/LM populations,')
add('       relative to a WESTERN (Luwian/Hittite) contribution, would')
add('       deliver L_K/L_H in the 1.5-2.5x range depending on effect')
add('       size.  This is the most rigorous (and demanding) route.')
add('')

add('  D.4  HEAVY-stratum syllabotactic re-analysis with')
add('       phonotactic profile matching Hattic >> Hittite')
add('       R127 already showed Hattic CLOSEST to LA-CORE (1.466 vs')
add('       Hittite-implicit position much farther).  A HEAVY-')
add('       restricted version of R127 might give an even sharper')
add('       Hattic > Hittite signal.  Expected L_K/L_H = 1.3-1.7x.')
add('')

add('  D.5  Negative evidence against H_HITTITE: failure of any')
add('       Hittite-specific STRICT cognate to triangulate in B14 +')
add('       NB14 + HIT.  Current Hittite triangulation count: 0 at')
add('       STRICT (per R131 audit), already weak.  If a follow-up')
add('       Hittite-only search confirms 0 triangulating cognates')
add('       while Hattic adds 2+, the L_K/L_H ratio shifts ~1.6x.')
add('')

# ---- E. NF26 PRE-REGISTRATION ---------------------------------------------
add('=' * 80)
add('E. NF26 PRE-REGISTRATION  (NEW FALSIFIER)')
add('=' * 80)
add('')

add('  NF26  --  HATTIC-FLIP CONDITION')
add('  ------------------------------------------------------------------')
add('  Statement:')
add('    If, after R142, a new piece of L2-routed evidence is recorded')
add('    with discriminating likelihood ratio L_HATTIC / L_HITTITE > 1.651')
add('    (or equivalently, a chain of N new pieces with product L-ratio >')
add('    1.651), then the joint modal triple flips from')
add('       (H_NEO, H_TYR_GENETIC, H_HITTITE)')
add('    to')
add('       (H_NEO, H_TYR_GENETIC, H_HATTIC).')
add('')
add('  Numerical anchor:')
add('    R142 L2 marginal:  P(H_HITTITE)/P(H_HATTIC) = 49.99/30.31 =')
add('      {:.4f}, which equals the joint #1/#3 ratio'.format(ratio_l2_hh))
add('      20.10/12.18 = {:.4f}.'.format(20.10/12.18))
add('    Single-piece flip threshold (mass-preserving):  ~1.651x.')
add('')
add('  Candidate triggers (in order of decreasing rigour):')
add('    (i)   New aDNA isolating Central-Anatolian (Hattic-homeland)')
add('          contribution to Cretan MM/LM populations.')
add('    (ii)  5+ NEW HEAVY-stratum Hattic STRICT cognates beyond R131.')
add('    (iii) 2-3 NEW Hattic-specific theonym matches in LA HEAVY')
add('          (e.g., Furusemu / Wurunkatte / Kasku / Sulinkatte).')
add('    (iv)  HEAVY-restricted R127-style native-script ranking showing')
add('          Hattic >> Hittite at HEAVY level.')
add('')
add('  Pre-registration scope:')
add('    The flip condition is L2-marginal only; CORE (H_NEO) and L1')
add('    (H_TYR_GENETIC) modals are robust and do not contribute to the')
add('    flip threshold.  If H_TYR_GENETIC flips to H_TYR_AREAL (its own')
add('    margin is only 1.140x), the (CORE, L1, L2) #1 triple replaces')
add('    H_TYR_GENETIC with H_TYR_AREAL but the L2 component is')
add('    independent.')
add('')
add('  Failure criteria for NF26:')
add('    NF26 IS FALSIFIED  if 3 follow-up L2 pieces are added (any of')
add('    the candidate-trigger families above) and the cumulative L-ratio')
add('    L_HATTIC / L_HITTITE remains < 1.20.  In that case, the H_HITTITE')
add('    modal is robust to plausible expansions of the L2 evidence ledger.')
add('')

# ---- F. CREDIBLE REGION UNDER R138 CORRELATION ----------------------------
add('=' * 80)
add('F. CREDIBLE REGION UNDER R138 CORRELATION UNCERTAINTY')
add('=' * 80)
add('')

add('  R138 catalogue-correlation scenarios re-state the CORE marginal')
add('  (NOT L1 or L2).  The joint triple changes via the CORE component')
add('  only.  L2 marginals stay at R142 values.')
add('')

add('  Top-3 joint triples per correlation scenario:')
add('  {:<22} {:<35} {:>10}'.format('scenario', 'triple', 'P'))
add('  ' + '-' * 72)
scenario_results = {}
for scen, core_marg in R138_SCENARIOS.items():
    top3 = joint_top_n(core_marg, p_l1_r142, p_l2_r142, n=3)
    scenario_results[scen] = top3
    for i, (trip, p) in enumerate(top3):
        label = scen if i == 0 else ''
        trip_str = '({}, {}, {})'.format(trip[0], trip[1], trip[2])
        add('  {:<22} {:<35} {:>9.2f}%'.format(label, trip_str, p * 100))
    add('  ' + '-' * 72)
add('')

# Stability check across scenarios
add('  Modal-triple stability across correlation scenarios:')
add('  {:<22} {:<32} {:>10} {:>10}'.format(
    'scenario', 'modal triple', 'P', 'gap-2'))
add('  ' + '-' * 76)
for scen, top3 in scenario_results.items():
    m_trip, m_p = top3[0]
    r_trip, r_p = top3[1]
    add('  {:<22} {:<32} {:>9.2f}% {:>+9.2f}'.format(
        scen,
        '({})'.format(', '.join(m_trip)),
        m_p * 100, (m_p - r_p) * 100))
add('')

# Across-scenario flip threshold
add('  H_HITTITE-vs-H_HATTIC L2 ratio is independent of correlation scenario:')
add('    L2 marginal ratio remains {:.4f} in every CORE scenario.'.format(
    ratio_l2_hh))
add('  -> Flip threshold UNCHANGED at 1.651x across correlation spectrum.')
add('  -> NF26 is invariant under R138 correlation uncertainty.')
add('')

# ---- G. CUMULATIVE-EVIDENCE FLIP SCENARIOS --------------------------------
add('=' * 80)
add('G. CUMULATIVE-EVIDENCE FLIP SCENARIOS')
add('=' * 80)
add('')
add('  A single piece needs L-ratio > 1.651x to flip.  Smaller pieces')
add('  multiply: N pieces of L-ratio r each flip the modal iff')
add('    r^N > 1.651    <=>    r > 1.651^(1/N).')
add('')
add('  Conversion table:')
add('  {:<5}  {:<20}'.format('N', 'per-piece L-ratio needed'))
add('  ' + '-' * 35)
for N in [1, 2, 3, 4, 5, 6]:
    r = ratio_l2_hh ** (1.0 / N)
    add('  {:<5d}  {:>5.3f}x'.format(N, r))
add('')
add('  Reading:')
add('    N=1: single piece must clear 1.651x  (HARD; current R131 is 1.545x)')
add('    N=2: two pieces of ~1.285x EACH suffice')
add('    N=3: three pieces of ~1.182x EACH suffice  (PLAUSIBLE)')
add('    N=4: four pieces of ~1.133x EACH suffice  (LIKELY achievable')
add('         in a 5-round follow-up window)')
add('')

# ---- H. POSITIVE FLIP SIMULATION ------------------------------------------
add('=' * 80)
add('H. FLIP SIMULATION: ADD A HYPOTHETICAL R148-STYLE HATTIC PIECE')
add('=' * 80)
add('')

# Apply a hypothetical piece with L_HATTIC = 0.85, L_HITTITE = 0.50
HYPO = {
    'H_HATTIC': 0.85, 'H_HITTITE': 0.50, 'H_LUWIAN': 0.45,
    'H_HURRIAN': 0.40, 'H_OTHER': 0.30,
}
p_l2_post = bayes_update(p_l2_r142, HYPO)
add('  Hypothetical piece likelihoods (R131-clone strength):')
for h, v in HYPO.items():
    add('    {:<10} {:>5.2f}'.format(h, v))
add('')
add('  Post-hypothetical L2 marginal:')
add('  {:<10} {:>10} {:>10}'.format('hyp', 'R142', 'R142+hypo'))
add('  ' + '-' * 35)
for h in L2_PRIOR:
    add('  {:<10} {:>9.2f}% {:>9.2f}%'.format(
        h, p_l2_r142[h] * 100, p_l2_post[h] * 100))
add('')

new_top = joint_top_n(p_core_r136, p_l1_r142, p_l2_post, n=3)
add('  Post-hypothetical joint top-3:')
add('  {:<3}  {:<40} {:>10}'.format('#', 'triple', 'P'))
add('  ' + '-' * 60)
for i, (trip, p) in enumerate(new_top, 1):
    add('  {:<3d}  {:<40} {:>9.2f}%'.format(
        i, '({}, {}, {})'.format(*trip), p * 100))
add('')

if new_top[0][0][2] == 'H_HATTIC':
    add('  -> A SINGLE R131+ piece at L_K/L_H = {:.3f}x (just above the 1.649x'.format(
        HYPO['H_HATTIC'] / HYPO['H_HITTITE']))
    add('     threshold) DOES FLIP the joint modal.  HATTIC rises to {:.2f}%'.format(
        p_l2_post['H_HATTIC'] * 100))
    add('     while HITTITE falls to {:.2f}%.  Confirms NF26 at minimal'.format(
        p_l2_post['H_HITTITE'] * 100))
    add('     above-threshold strength.')
else:
    add('  -> A single piece at L_K/L_H = {:.3f}x DOES NOT flip the'.format(
        HYPO['H_HATTIC'] / HYPO['H_HITTITE']))
    add('     joint modal.  HATTIC rises to {:.2f}% but HITTITE remains at'.format(
        p_l2_post['H_HATTIC'] * 100))
    add('     {:.2f}% > HATTIC.  Confirms the 1.651x is a real threshold.'.format(
        p_l2_post['H_HITTITE'] * 100))
add('')

# Apply a SUB-threshold hypothetical to demonstrate the threshold is real
HYPO_SUB = {
    'H_HATTIC': 0.80, 'H_HITTITE': 0.55, 'H_LUWIAN': 0.45,
    'H_HURRIAN': 0.40, 'H_OTHER': 0.30,
}
p_l2_sub = bayes_update(p_l2_r142, HYPO_SUB)
sub_top = joint_top_n(p_core_r136, p_l1_r142, p_l2_sub, n=3)
add('  SUB-threshold hypothetical (L_K/L_H = {:.3f}x, just below 1.65x):'.format(
    HYPO_SUB['H_HATTIC'] / HYPO_SUB['H_HITTITE']))
add('    L2 post: H_HITTITE {:.2f}%, H_HATTIC {:.2f}%'.format(
    p_l2_sub['H_HITTITE'] * 100, p_l2_sub['H_HATTIC'] * 100))
if sub_top[0][0][2] == 'H_HITTITE':
    add('    Joint modal: {} @ {:.2f}%  ->  NO FLIP.'.format(
        '({}, {}, {})'.format(*sub_top[0][0]), sub_top[0][1] * 100))
    add('    The L_K/L_H = 1.45x piece narrows the gap but does NOT flip,')
    add('    confirming the threshold is real and not an artefact.')
else:
    add('    UNEXPECTED FLIP at sub-threshold ratio.')
add('')

# Apply a stronger hypothetical piece with L_HATTIC = 0.95, L_HITTITE = 0.45
HYPO2 = {
    'H_HATTIC': 0.95, 'H_HITTITE': 0.45, 'H_LUWIAN': 0.45,
    'H_HURRIAN': 0.40, 'H_OTHER': 0.30,
}
p_l2_post2 = bayes_update(p_l2_r142, HYPO2)
add('  STRONGER hypothetical (aDNA-strength, L_K/L_H = {:.3f}x):'.format(
    HYPO2['H_HATTIC'] / HYPO2['H_HITTITE']))
for h, v in HYPO2.items():
    add('    {:<10} {:>5.2f}'.format(h, v))
add('')
add('  Post-strong-hypothetical L2 marginal:')
add('  {:<10} {:>10} {:>10}'.format('hyp', 'R142', 'R142+strong'))
add('  ' + '-' * 35)
for h in L2_PRIOR:
    add('  {:<10} {:>9.2f}% {:>9.2f}%'.format(
        h, p_l2_r142[h] * 100, p_l2_post2[h] * 100))
add('')

new_top2 = joint_top_n(p_core_r136, p_l1_r142, p_l2_post2, n=3)
add('  Post-strong-hypothetical joint top-3:')
add('  {:<3}  {:<40} {:>10}'.format('#', 'triple', 'P'))
add('  ' + '-' * 60)
for i, (trip, p) in enumerate(new_top2, 1):
    add('  {:<3d}  {:<40} {:>9.2f}%'.format(
        i, '({}, {}, {})'.format(*trip), p * 100))
add('')

if new_top2[0][0][2] == 'H_HATTIC':
    add('  -> aDNA-strength piece FLIPS the joint modal.  Confirms NF26.')
else:
    add('  -> Even aDNA-strength piece falls short.  Threshold robust.')
add('')

# ---- I. JOINT MODAL STABILITY DIAGNOSTICS ---------------------------------
add('=' * 80)
add('I. JOINT MODAL STABILITY DIAGNOSTICS')
add('=' * 80)
add('')

# Compute several stability metrics
top1, top1_p = triples_baseline[0]
top2, top2_p = triples_baseline[1]
top3, top3_p = triples_baseline[2]

# Margin in log10
log_margin_12 = math.log10(top1_p / top2_p)
log_margin_13 = math.log10(top1_p / top3_p)

# How many pp would flip top-1 vs top-2?
# Top-1 (NEO, TYR_GEN, HIT) vs top-2 (NEO, TYR_AREAL, HIT) share CORE+L2,
# differ in L1.
# Top-1 vs top-3 (NEO, TYR_GEN, HATTIC) share CORE+L1, differ in L2.

add('  Stability metrics:')
add('  {:<48} {:>15}'.format('metric', 'value'))
add('  ' + '-' * 65)
add('  {:<48} {:>14.4f}'.format(
    'P(top-1) / P(top-2)', top1_p / top2_p))
add('  {:<48} {:>14.4f}'.format(
    'log10 P(top-1) / P(top-2)', log_margin_12))
add('  {:<48} {:>14.4f}'.format(
    'P(top-1) / P(top-3 = best Hattic)', top1_p / top3_p))
add('  {:<48} {:>14.4f}'.format(
    'log10 P(top-1) / P(top-3)', log_margin_13))
add('  {:<48} {:>14.4f}'.format(
    'P(top-1 marginal H_HITTITE)/P(H_HATTIC at L2)',
    p_l2_r142['H_HITTITE'] / p_l2_r142['H_HATTIC']))
add('  {:<48} {:>14.4f}'.format(
    'P(top-1 marginal H_TYR_GEN)/P(H_TYR_AREAL at L1)',
    p_l1_r142['H_TYR_GENETIC'] / p_l1_r142['H_TYR_AREAL']))
add('  {:<48} {:>14.4f}'.format(
    'P(top-1 marginal H_NEO)/P(H_ANATOLIAN at CORE)',
    p_core_r136['H_NEO'] / p_core_r136['H_ANATOLIAN']))
add('')

add('  Interpretation:')
add('    The L1 modal is more vulnerable to flip (ratio 1.140 between')
add('    H_TYR_GENETIC and H_TYR_AREAL) than the L2 modal (ratio 1.651)')
add('    -- a single R127-class piece could plausibly invert L1.  But')
add('    H_TYR_AREAL is a sub-type of Tyrsenian and would not change the')
add('    BIG STORY ("LA HEAVY is Tyrsenian-related"), whereas the L2')
add('    H_HITTITE -> H_HATTIC flip would change the SPECIFIC Anatolian')
add('    family attribution from Indo-European to non-IE Anatolian-')
add('    isolate, with significant downstream consequences for the')
add('    Cretan-Hattic / pre-Greek substrate identification.')
add('')

# ---- J. HONEST VERDICT ----------------------------------------------------
add('=' * 80)
add('J. HONEST VERDICT')
add('=' * 80)
add('')

add('  Status of the joint modal (R142):')
add('    Modal triple: (H_NEO, H_TYR_GENETIC, H_HITTITE) @ {:.2f}%'.format(
    modal_p * 100))
add('    Runner-up   : (H_NEO, H_TYR_AREAL,   H_HITTITE) @ {:.2f}%'.format(
    runner_p * 100))
add('    Best Hattic : (H_NEO, H_TYR_GENETIC, H_HATTIC ) @ {:.2f}%'.format(
    hattic_top[1] * 100))
add('')

add('  Is the modal stable?')
add('    Under independence (R136 CORE):  modal margin {:.2f} pp vs Hattic'.format(
    (modal_p - hattic_top[1]) * 100))
add('    Under MILD correlation:          modal margin {:.2f} pp vs Hattic'.format(
        (scenario_results['MILD-CORRELATED'][0][1] -
         next(p for t, p in joint_top_n(
             R138_SCENARIOS['MILD-CORRELATED'], p_l1_r142, p_l2_r142, 20)
             if t[2] == 'H_HATTIC')) * 100))
add('    Under MODERATE correlation:      modal margin {:.2f} pp vs Hattic'.format(
        (scenario_results['MODERATE-CORRELATED'][0][1] -
         next(p for t, p in joint_top_n(
             R138_SCENARIOS['MODERATE-CORRELATED'], p_l1_r142, p_l2_r142, 20)
             if t[2] == 'H_HATTIC')) * 100))
add('    Under HALF correlation:          modal margin {:.2f} pp vs Hattic'.format(
        (scenario_results['HALF-CORRELATED'][0][1] -
         next(p for t, p in joint_top_n(
             R138_SCENARIOS['HALF-CORRELATED'], p_l1_r142, p_l2_r142, 20)
             if t[2] == 'H_HATTIC')) * 100))
add('')

add('  IS A FLIP PLAUSIBLE WITHIN 5 ROUNDS?')
add('    -- A single new piece needs L_K/L_H > 1.651x.  Current best')
add('       piece (R131) is 1.545x.  A slightly stronger version of')
add('       R131 (more STRICT hits OR a 2nd theonym match) would do it.')
add('    -- Two new pieces of ~1.28x each (achievable; many CORE pieces')
add('       are in the 1.2-1.4x band) suffice.')
add('    -- Three new pieces of ~1.18x each (very plausible -- this is')
add('       typical R109/R127/R135 strength) suffice.')
add('')
add('    VERDICT: a flip is PLAUSIBLE but not yet supported.  The current')
add('    H_HITTITE modal is supported primarily by R56 (HEAVY per-word')
add('    winning-family: Hi 18.7% vs Ha 0%), which is a direct L2-')
add('    measurement that the Hattic-favouring pieces (R127/R131/R135)')
add('    have not fully offset.  IF a single R56-equivalent piece is')
add('    found that DIRECTLY measures HEAVY-Hattic affinity (rather')
add('    than CORE-Hattic), the L2 modal will flip.')
add('')

add('  Honest about the 1.651x threshold:')
add('    -- It is a SINGLE-PIECE flip threshold under conditional')
add('       independence.  Cumulative evidence operates multiplicatively')
add('       so N small pieces of ~1.18x each (cube root of 1.651) flip')
add('       the modal jointly even though no single piece would.')
add('    -- It is INVARIANT under R138 catalogue-correlation scenarios')
add('       because R138 affects CORE only, not L2.')
add('    -- It is NOT a Bayes Factor -- it is the inverse posterior odds')
add('       between H_HITTITE and H_HATTIC at L2 (the BF equals the')
add('       ratio because prior P(HITTITE) = P(HATTIC) = 0.20 at L2).')
add('    -- A flip would alter the BIG-PICTURE Anatolian-L2 reading')
add('       (IE Hittite -> non-IE Hattic), with consequences for the')
add('       Cretan-Anatolian substrate timeline and aDNA hypotheses.')
add('')

# ---- K. HEADLINE ----------------------------------------------------------
add('=' * 80)
add('K. HEADLINE')
add('=' * 80)
add('')

add('  HEADLINE:')
add('    The R142 joint modal (H_NEO, H_TYR_GENETIC, H_HITTITE) @ 20.10%')
add('    is META-STABLE.  Its margin against the best H_HATTIC')
add('    alternative (H_NEO, H_TYR_GENETIC, H_HATTIC) @ 12.18% is')
add('    {:.4f}x, equal to the L2 marginal ratio P(HITTITE)/P(HATTIC) ='.format(
        modal_p / hattic_top[1]))
add('    49.99/30.31 = 1.651.  A single new L2 piece with discriminating')
add('    likelihood ratio L_HATTIC/L_HITTITE > 1.651 would flip the')
add('    joint modal to (H_NEO, H_TYR_GENETIC, H_HATTIC).  The current')
add('    strongest existing L2 piece (R131 Hattic STRICT cognates) sits')
add('    at L_K/L_H = 1.545x -- below threshold but close enough that a')
add('    minor expansion (1 additional STRICT theonym + 1 HEAVY-restricted')
add('    R127 replay, OR 3 new pieces of ~1.18x each) would push past it.')
add('    NF26 pre-registers this flip-condition.  The threshold is')
add('    INVARIANT under R138 catalogue correlation, since R138 affects')
add('    CORE, not L2.')
add('')

add('=' * 80)
add('END OF ROUND 146  --  JOINT MODAL LANDSCAPE & FLIP SENSITIVITY')
add('=' * 80)


with open(OUT_PATH, 'w', encoding='utf-8') as fp:
    fp.write('\n'.join(lines))

print('Wrote', OUT_PATH)
print('Lines:', len(lines))
