"""
EVIDENCE FRAGILITY RANKING  --  Linear A 11-hypothesis Bayesian synthesis
=========================================================================

Round 31 produced P(H9_Anatolian_Neolithic | E_25) = 99.09%.
Round 35 refuted the Pre-Greek phonotactic piece
(`prgreek_anatolian_22pct_v_opaque_17pct`) and the conservative posterior
dropped to 94.54%.

This script asks: WHICH OTHER pieces in the 24-piece R35 baseline are
similarly fragile -- in the sense that their refutation would
significantly damage the H9 headline?

Algorithm
---------
1. Define the R35 baseline: drop Pre-Greek piece, keep all 24 others;
   default prior; sequential Bayesian update over 11 hypotheses.
2. For each of the 24 remaining pieces e_i compute:
     P_i = P(H_NEO | E - e_i)
     dP_i = P(H_NEO | E_full_R35) - P_i           (fragility)
     LR_i = log10[ P(e_i | H9) / P(e_i | H_runner_up) ]
                                          (Bayes-factor contribution)
     dBF_i = log10 BF(H9:H_runner_up | E_full)
            - log10 BF(H9:H_runner_up | E - e_i)  (BF erosion)
     pct_i = LR_i / sum_j LR_j                    (% of cumulative log-BF)
3. Rank by dP_i descending: top 5 are the LOAD-BEARING pieces; bottom 5
   are noise-level.
4. Sensitivity:
     - simulate refutation of top-1 piece (LR set to 1 for all H)
     - simulate refutation of top-2 pieces simultaneously
     - find the cumulative refutation depth at which H_NEO loses modality.
5. For each top-5 piece propose what would constitute a credible
   empirical refutation analogous to the Pre-Greek blind test.

Constraints
-----------
- stdlib + math + json only.  No new packages.
- All inputs read-only via `from final_bayesian_synthesis import ...`.

Output
------
E:/OneDrive/Coding/LinA/analysis/evidence_fragility_ranking_results.txt
"""

from __future__ import annotations

import json
import math
import sys
from typing import Dict, List, Tuple

# Pull in the canonical Round 31 hypothesis space and evidence likelihoods.
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
from final_bayesian_synthesis import (  # noqa: E402
    EVIDENCE,
    H_KEYS,
    SHORT,
    Evidence,
    bayesian_update,
    sequential_update,
    default_prior,
)

OUT = "E:/OneDrive/Coding/LinA/analysis/evidence_fragility_ranking_results.txt"

PREGREEK_PIECE = "prgreek_anatolian_22pct_v_opaque_17pct"

# R35 baseline = drop the Pre-Greek piece.
BASELINE_DROPPED = {PREGREEK_PIECE}
BASELINE_EVIDENCE: List[Evidence] = [e for e in EVIDENCE
                                     if e.name not in BASELINE_DROPPED]
assert len(BASELINE_EVIDENCE) == 24, len(BASELINE_EVIDENCE)


# ---------------------------------------------------------------------------
# Suggested credible refutation lines for the top-load-bearing pieces.
# (Hand-written from the file's `note` and `provenance` strings; the
# script only INDEXES them, no fabricated numbers go into the table.)
# ---------------------------------------------------------------------------
REFUTATION_TEMPLATES: Dict[str, str] = {
    "divergence_dating_7500_to_25000_ya":
        "Re-run the Bayesian glottochronology with (a) a wider, taxonomy-blind\n"
        "    cognate matrix that does NOT pre-select Aegean-shaped forms, and (b) a\n"
        "    proper bootstrap over the cognate-set assignments.  A credible\n"
        "    refutation would push the 95% lower bound on the LA-Etruscan TMRCA\n"
        "    below 4 kya (Bronze-Age contact horizon) -- which would collapse\n"
        "    H9's Aegean-Neolithic alignment.",
    "swadesh_zero_match":
        "Currently 0/149 multi-sign Swadesh forms match Etruscan/Hittite/Hurrian/\n"
        "    Akkadian.  A credible refutation would (a) widen the comparand set to\n"
        "    Etruscan dialect-internal variants and (b) relax the matching string\n"
        "    metric to a Levenshtein-with-confusion model.  Finding even ~5/149\n"
        "    matches at p<0.05 vs random-permutation null would un-falsify a\n"
        "    shallow-genetic affiliation and remove a 0.95 vs 0.10 likelihood\n"
        "    spread in favour of H9.",
    "sound_correspondences_fail":
        "Round 26's regular-correspondence test was negative across every sister\n"
        "    lineage.  A credible refutation would publish a CLOSED, replicable\n"
        "    correspondence rule-set (a la Grimm's Law) for one candidate sister\n"
        "    -- e.g. H1 Tyrsenian-genetic -- with a measurable success rate on\n"
        "    held-out lemmas.  Any such finding would erode the 0.95 vs 0.10\n"
        "    asymmetry the H9-vs-genetic-rivals comparison currently rests on.",
    "core_aegean_lexical_bias":
        "Round 30 reported 22/74 (29.7%) core-Aegean hits vs 1/16 (6.2%)\n"
        "    abstract-control hits.  A credible refutation would (a) re-do the\n"
        "    semantic-class assignment under a pre-registered, blind protocol;\n"
        "    (b) check label leakage via permutation; (c) test on a held-out\n"
        "    corpus stratum.  If the 1.49 log-OR collapses below 0.5 with the\n"
        "    blind protocol, the signature H9 prediction is gone.",
    "aDNA_continuity_7000BCE_to_LM":
        "Currently rests on Hofmanova 2016, Mathieson 2018, Lazaridis 2017.\n"
        "    A credible refutation would be a NEW aDNA paper showing (a) a\n"
        "    population replacement event in Crete EN-LM I, or (b) Bronze-Age\n"
        "    Minoans are mostly NOT Anatolian-Neolithic.  Either would falsify\n"
        "    the demographic chain-of-custody H9 needs.  This is the only\n"
        "    purely external piece in the top-5 tier.",
    "suffix_vs_prefix_dominance":
        "WALS 26A puts LA suffix-dominant, Hattic prefix-dominant.  A credible\n"
        "    refutation would re-examine LA prefix-candidates that are currently\n"
        "    treated as logograms (e.g. transaction headers, syllabograms with\n"
        "    bound-stem distribution) and show some are productive verbal\n"
        "    prefixes.  If LA's typology re-classifies as mixed, H7/H8 are no\n"
        "    longer near-falsified and H9's modal lead shrinks.",
    "cretan_archaeology_continuity":
        "Currently rests on Tomkins 2008/2014 and Broodbank 2000.  A credible\n"
        "    refutation would be a published archaeological paper documenting a\n"
        "    cultural rupture in Crete between FN/EBA -> EM I -- a population or\n"
        "    material-culture replacement that breaks H9's continuity narrative.",
    "etruscan_deities_absent":
        "No Tinia/Uni/Turan/etc. anywhere in LA.  A credible refutation would\n"
        "    accept lenient phonetic mapping (e.g. *Tin- -> JA-/TI-/I-) and\n"
        "    show one or more Etruscan deity-names matching above-chance.\n"
        "    Tighter epigraphic redating of LA toward 1200 BCE would also\n"
        "    weaken the prior on Etruscan-pantheon innovation post-dating LA.",
    "vowel_distribution":
        "Currently a~40%, i~25%, u~13%, e~12%, o~6%.  A credible refutation\n"
        "    would (a) re-tabulate from a stricter, sign-disambiguated\n"
        "    transcription (handling the *301-class vowels properly) and\n"
        "    show the skew is a transcription artefact, or (b) demonstrate\n"
        "    the same skew arises in Hittite/Akkadian under the same\n"
        "    abjad-style under-attestation -- both options dampen the 0.85\n"
        "    H9 likelihood.",
    "single_stop_series":
        "Currently no graphic distinction voiced/voiceless/aspirated.  A\n"
        "    credible refutation would (a) extend the script-design-artefact\n"
        "    objection (LA has no graphic mechanism for the contrast and we\n"
        "    cannot infer phonemic absence from graphemic absence), or (b) find\n"
        "    minimal-pair allography that DOES encode a stop contrast --\n"
        "    either neutralises a 0.7 vs 0.10 likelihood spread.",
    "etruscan_lexical_24_of_88":
        "Currently 24/88 candidates above-chance.  A credible refutation would\n"
        "    re-run with (a) a pre-registered Etruscan comparand set and (b) a\n"
        "    null distribution generated from random word pairs of matched\n"
        "    length and frequency.  If the 27% rate collapses to chance level,\n"
        "    H1/H2/H9 lose this piece together.",
    "ml_classifier_round22":
        "Decision-tree 18-feature classifier put LA 90.2% Tyrsenian.  A\n"
        "    credible refutation would (a) check the feature-engineering for\n"
        "    label leakage (typological features encoded post-hoc to fit the\n"
        "    Tyrsenian profile), (b) re-run with cross-validated features\n"
        "    only.  Trivial cross-validation may already collapse the 90%.",
    "agglutinative_5case":
        "Five-case agglutinative system inferred from -SI/-TI/-NA/-RU/-KE.\n"
        "    Refutation: re-analyse the suffix paradigm with an HMM that\n"
        "    allows for non-paradigmatic distribution, and check whether\n"
        "    'cases' decompose into transaction-headers + scribe-marks.",
    "si_ti_alternation":
        "-SI/-TI alternation tracks Etruscan pertinentive/locative.  A\n"
        "    credible refutation would (a) blind-test on held-out tablets\n"
        "    that alternation tracks the same morphological role, and (b)\n"
        "    perform a permutation test over the bigram corpus to verify\n"
        "    the Etruscan parallel is non-trivial.",
    "sasara_anatolian_cult":
        "SA-SA-RA(-ME) ~ Anatolian-Luwian ishasara 'Lady'.  Refutation:\n"
        "    show the Anatolian comparand has narrower geographic spread\n"
        "    than claimed, or that SA-SA-RA-ME is a non-cult administrative\n"
        "    formula.  Alternatively, find systematic evidence the form is\n"
        "    a Semitic borrowing.",
    "phaistos_sign_02_initial":
        "Phaistos disc sign #02 word-initial p=2e-14.  Refutation: confirm\n"
        "    the disc encodes the same language as LA (currently 'uncertain'\n"
        "    in the original notes), or re-do the test with a corrected\n"
        "    sign-frequency null.",
    "hurrian_numbers_6of10_absent":
        "6/10 Hurrian core numerals absent.  Refutation: extend the\n"
        "    Hurrian numeral comparand set under lenient sound-shift rules\n"
        "    and find above-chance hits -- this would re-introduce H4 as a\n"
        "    contender (which currently sits at near-zero posterior).",
    "ke_marker_only_7_to_12":
        "-KE marker only on stems 7-12 syllables.  Refutation: show the\n"
        "    distribution is an effect of stem-length-correlated transaction\n"
        "    type, not verbal morphology.  Or: find -KE on shorter stems\n"
        "    after re-tabulating with the corrected sign inventory.",
    "hattic_three_exact_hits":
        "3/19 Hattic hits (pala/le/ki).  Refutation: extend to a larger\n"
        "    Hattic vocabulary panel with a length/frequency-matched null;\n"
        "    if the 16% rate collapses to chance, the H7/H8/H9 boost is\n"
        "    gone.",
    "anatolian_suffix_share_8pct":
        "Anatolian-style suffixes account for ~8% of LA tokens.  Refutation:\n"
        "    re-do the suffix matching with a permutation null (random LA\n"
        "    tokens vs same-shape Anatolian decoy suffixes).  If the 8%\n"
        "    arises in any pseudo-target language, signal vanishes.",
    "geographical_position_crete":
        "Crete + Aegean outliers.  Refutation: very weak; geographic\n"
        "    distribution is observational and not in serious dispute.\n"
        "    A speculative refutation would discover a substantial corpus\n"
        "    in W Anatolia that displaces the Cretan centroid.",
    "open_syllable_phonotactics":
        "Open-syllable CV.  Refutation: argue script-design artefact (CV\n"
        "    syllabaries enforce the appearance of open syllables) more\n"
        "    aggressively than R31 already concedes.",
    "cretan_hieroglyphic_relationship":
        "CH and LA encode the same / related language.  Refutation:\n"
        "    publish CH-LA decipherments showing radically different\n"
        "    morphology -- which would weaken the in-Crete continuity\n"
        "    chain H9 invokes.",
    "a_ta_i_301_libation_formula_persistence":
        "A-TA-I-*301-WA-JA libation formula.  Refutation: low-rigor by\n"
        "    construction; the formula being deep-rooted is descriptive\n"
        "    rather than predictive.",
}


# ---------------------------------------------------------------------------
# Engine helpers (stdlib only)
# ---------------------------------------------------------------------------

def evidence_subset(drop: List[str]) -> List[Evidence]:
    drop_s = set(drop)
    return [e for e in BASELINE_EVIDENCE if e.name not in drop_s]


def fmt_pct(x: float) -> str:
    return f"{100.0 * x:6.2f}%"


def runner_up(post: Dict[str, float],
              modal: str = "H9_Anatolian_Neolithic") -> Tuple[str, float]:
    items = [(k, v) for k, v in post.items() if k != modal]
    items.sort(key=lambda kv: -kv[1])
    return items[0]


def piece_log_bf_h9_vs(piece: Evidence, runner_h: str) -> float:
    """log10 [ P(e | H9) / P(e | runner_h) ]."""
    p9 = piece.likelihoods["H9_Anatolian_Neolithic"]
    p2 = piece.likelihoods[runner_h]
    if p9 <= 0 or p2 <= 0:
        return float("nan")
    return math.log10(p9 / p2)


def piece_log_bf_h9_vs_max(piece: Evidence) -> Tuple[str, float]:
    """log10 [ P(e | H9) / max_{h != H9} P(e | h) ].

    This is the worst-case discriminative power of the piece against the
    most likely competing hypothesis FOR THIS PIECE (which can vary
    piece-by-piece).
    """
    p9 = piece.likelihoods["H9_Anatolian_Neolithic"]
    others = {h: v for h, v in piece.likelihoods.items()
              if h != "H9_Anatolian_Neolithic"}
    h_max = max(others, key=others.get)
    v_max = others[h_max]
    if p9 <= 0 or v_max <= 0:
        return h_max, float("nan")
    return h_max, math.log10(p9 / v_max)


def cumulative_log_bf(prior: Dict[str, float],
                      evidence_list: List[Evidence],
                      modal: str,
                      rival: str) -> float:
    """log10 BF(modal vs rival) given evidence_list, vs prior odds."""
    post, _ = sequential_update(prior, evidence_list)
    if post[rival] <= 0:
        return float("inf")
    bf = (post[modal] / post[rival]) / (prior[modal] / prior[rival])
    if bf <= 0:
        return float("nan")
    return math.log10(bf)


# ---------------------------------------------------------------------------
# Main fragility routine
# ---------------------------------------------------------------------------

def main() -> None:
    out_lines: List[str] = []
    sep = "=" * 80
    h_keys = H_KEYS
    prior = default_prior()

    # ----- Baseline R35 posterior --------------------------------------
    full_post, _ = sequential_update(prior, BASELINE_EVIDENCE)
    p_h9_full = full_post["H9_Anatolian_Neolithic"]
    rival_h, p_rival_full = runner_up(full_post)
    full_log_bf = cumulative_log_bf(prior, BASELINE_EVIDENCE,
                                    "H9_Anatolian_Neolithic", rival_h)

    out_lines.append(sep)
    out_lines.append(
        "EVIDENCE FRAGILITY RANKING  --  R35 baseline (Pre-Greek dropped)"
    )
    out_lines.append(sep)
    out_lines.append("")
    out_lines.append(
        f"R35 baseline posterior  P(H9_Anatolian_Neolithic | E_24) = "
        f"{fmt_pct(p_h9_full)}\n"
        f"R35 baseline runner-up  : {rival_h:<28s}  P = "
        f"{fmt_pct(p_rival_full)}\n"
        f"R35 baseline log10 BF (H9 vs runner-up, data alone) = "
        f"{full_log_bf:.4f}"
    )
    out_lines.append("")

    # ----- Per-piece original LR (vs full-baseline runner-up) ----------
    # Use full-posterior runner-up (= H2_Tyrsenian_areal in the R35 case)
    # for cross-piece comparability.
    piece_records: List[Dict[str, object]] = []
    for piece in BASELINE_EVIDENCE:
        # leave-one-out posterior
        loo_evidence = [e for e in BASELINE_EVIDENCE if e.name != piece.name]
        loo_post, _ = sequential_update(prior, loo_evidence)
        loo_h9 = loo_post["H9_Anatolian_Neolithic"]
        # leave-one-out runner-up (same hypothesis category as full-baseline,
        # so dBF is well-defined)
        loo_log_bf = cumulative_log_bf(prior, loo_evidence,
                                       "H9_Anatolian_Neolithic", rival_h)
        # signed log-BF contribution of this piece against full-baseline
        # runner-up
        lr_vs_rival = piece_log_bf_h9_vs(piece, rival_h)
        # log-BF contribution of this piece vs its OWN max-likelihood
        # competitor (a tighter measure of piece-specific discriminative
        # power)
        max_h, lr_vs_max = piece_log_bf_h9_vs_max(piece)
        # fragility = how much P(H9) drops when we remove this piece
        dP = p_h9_full - loo_h9
        # BF erosion = how much log10 BF drops when we remove this piece
        dBF = full_log_bf - loo_log_bf
        piece_records.append({
            "name": piece.name,
            "round": piece.round,
            "rigor": piece.rigor,
            "loo_h9": loo_h9,
            "dP": dP,
            "lr_vs_rival": lr_vs_rival,   # log10 P(e|H9)/P(e|H2)
            "max_h": max_h,
            "lr_vs_max": lr_vs_max,       # log10 P(e|H9)/max_other
            "dBF": dBF,
        })

    # ----- Cumulative log-BF percentage --------------------------------
    # Use absolute LR vs rival to compute "share of cumulative log-BF",
    # tagged signed for honesty.
    abs_lr_sum = sum(abs(r["lr_vs_rival"]) for r in piece_records
                     if not math.isnan(r["lr_vs_rival"]))
    for r in piece_records:
        if math.isnan(r["lr_vs_rival"]) or abs_lr_sum == 0:
            r["pct_abs_lr"] = float("nan")
        else:
            r["pct_abs_lr"] = abs(r["lr_vs_rival"]) / abs_lr_sum * 100.0

    # ----- Sort by fragility (dP descending) ---------------------------
    piece_records.sort(key=lambda r: -r["dP"])

    # ----- Section A: full ranking table --------------------------------
    out_lines.append(sep)
    out_lines.append(
        "A. FULL FRAGILITY TABLE  (sorted by dP(H9) on leave-one-out)"
    )
    out_lines.append(sep)
    out_lines.append(
        f"  Baseline = R35 (Pre-Greek piece dropped, default prior)\n"
        f"  P(H9 | E_24)           = {fmt_pct(p_h9_full)}\n"
        f"  Runner-up              = {rival_h}\n"
        f"  log10 BF (H9 : runner) = {full_log_bf:+.4f}\n"
        f"  sum |LR_i (vs runner)| = {abs_lr_sum:.4f}\n"
    )
    out_lines.append(
        f"  {'rank':>4s}  {'piece':<40s}  {'rnd':>4s}  {'rigor':<6s}  "
        f"{'P(H9|E-e)':>10s}  {'dP(H9)':>10s}  "
        f"{'LR(vs run)':>10s}  {'LR(vs max)':>10s}  "
        f"{'max_h':<24s}  {'dBF':>8s}  {'%abs LR':>8s}"
    )
    out_lines.append("-" * 175)
    for i, r in enumerate(piece_records, start=1):
        out_lines.append(
            f"  {i:>4d}  {r['name']:<40s}  {r['round']:>4d}  "
            f"{r['rigor']:<6s}  "
            f"{fmt_pct(r['loo_h9']):>10s}  "
            f"{r['dP']*100:+9.3f}pp  "
            f"{r['lr_vs_rival']:+10.4f}  "
            f"{r['lr_vs_max']:+10.4f}  "
            f"{r['max_h']:<24s}  "
            f"{r['dBF']:+8.4f}  "
            f"{r['pct_abs_lr']:>7.2f}%"
        )
    out_lines.append("")

    # ----- Section B: top-5 most fragile -------------------------------
    out_lines.append(sep)
    out_lines.append("B. TOP 5 MOST LOAD-BEARING PIECES")
    out_lines.append(sep)
    out_lines.append(
        "  These are the pieces whose individual removal reduces P(H9 | E)\n"
        "  the most.  Each is the natural next target for an empirical\n"
        "  refutation effort analogous to the R35 Pre-Greek phonotactic\n"
        "  blind test.\n"
    )
    top5 = piece_records[:5]
    for i, r in enumerate(top5, start=1):
        out_lines.append(
            f"  {i}. {r['name']}  (round {r['round']}, rigor "
            f"{r['rigor']})"
        )
        out_lines.append(
            f"     LOO posterior P(H9|E - e_i) = "
            f"{fmt_pct(r['loo_h9'])}    "
            f"dP(H9) = {r['dP']*100:+5.2f}pp"
        )
        out_lines.append(
            f"     log10 BF(H9 : {SHORT[rival_h]}) contribution = "
            f"{r['lr_vs_rival']:+.4f}      "
            f"vs piece-max ({SHORT[r['max_h']]}) = {r['lr_vs_max']:+.4f}"
        )
        tmpl = REFUTATION_TEMPLATES.get(r['name'], "    (no template)")
        out_lines.append(f"     credible refutation:")
        out_lines.append(f"        {tmpl}")
        out_lines.append("")

    # ----- Section C: bottom-5 noise -----------------------------------
    out_lines.append(sep)
    out_lines.append("C. BOTTOM 5 LEAST LOAD-BEARING PIECES")
    out_lines.append(sep)
    out_lines.append(
        "  These pieces contribute essentially nothing to the H9 verdict.\n"
        "  They could be dropped from the synthesis without changing the\n"
        "  modal hypothesis or the order of magnitude of the Bayes factor.\n"
    )
    bottom5 = piece_records[-5:]
    for i, r in enumerate(bottom5, start=1):
        out_lines.append(
            f"  {i}. {r['name']}  (round {r['round']}, rigor "
            f"{r['rigor']})"
        )
        out_lines.append(
            f"     LOO posterior P(H9|E - e_i) = "
            f"{fmt_pct(r['loo_h9'])}    "
            f"dP(H9) = {r['dP']*100:+5.2f}pp    "
            f"|%abs LR| = {r['pct_abs_lr']:.2f}%"
        )
        out_lines.append("")

    # ----- Section D: cumulative-refutation sensitivity -----------------
    out_lines.append(sep)
    out_lines.append(
        "D. CUMULATIVE-REFUTATION SENSITIVITY  --  drop top-K most fragile"
    )
    out_lines.append(sep)
    out_lines.append(
        "  Simulate that the top-K most load-bearing pieces are\n"
        "  empirically refuted (drop their likelihoods to 1 across all H,\n"
        "  i.e. remove them from the evidence set).  Sequential Bayes\n"
        "  posterior is recomputed.  We report P(H9), P(runner-up), the\n"
        "  resulting modal hypothesis, and the BF(H9 : runner-up).\n"
    )
    out_lines.append(
        f"  {'K dropped':>8s}  {'pieces dropped':<55s}  "
        f"{'P(H9|E)':>10s}  {'P(rival)':>10s}  "
        f"{'log10 BF':>10s}  modal"
    )
    out_lines.append("-" * 120)
    sequential_drops = []
    for K in range(0, len(piece_records) + 1):
        sequential_drops = [r["name"] for r in piece_records[:K]]
        sub = evidence_subset(sequential_drops)
        post, _ = sequential_update(prior, sub)
        modal_h = max(post.items(), key=lambda kv: kv[1])[0]
        rival_now, _ = runner_up(post, modal_h)
        log_bf = (math.log10(post[modal_h] / post[rival_now])
                  if post[rival_now] > 0 else float("inf"))
        # Render piece list as comma-joined short names
        short_list = ", ".join(SHORT.get(n, n[:8])
                               + ":" + n.split("_")[0][:6]
                               for n in sequential_drops[:5])
        if K > 5:
            short_list = f"(top {K} pieces)"
        out_lines.append(
            f"  {K:>8d}  {short_list:<55s}  "
            f"{fmt_pct(post['H9_Anatolian_Neolithic']):>10s}  "
            f"{fmt_pct(post[rival_now]):>10s}  "
            f"{log_bf:+10.4f}  {SHORT[modal_h]}"
        )
        # Stop once H9 is no longer modal -- but record one more line
        # to show the cross-over.
        if modal_h != "H9_Anatolian_Neolithic" and K >= 5:
            break
    out_lines.append("")

    # ----- Section E: top-1 / top-2 explicit scenarios -----------------
    out_lines.append(sep)
    out_lines.append(
        "E. TOP-1 AND TOP-2 EXPLICIT REFUTATION SCENARIOS"
    )
    out_lines.append(sep)
    # top-1
    drop1 = [piece_records[0]["name"]]
    sub1 = evidence_subset(drop1)
    post1, _ = sequential_update(prior, sub1)
    log_bf1 = (math.log10(post1["H9_Anatolian_Neolithic"]
                          / post1[rival_h])
               if post1[rival_h] > 0 else float("inf"))
    # top-2
    drop2 = [r["name"] for r in piece_records[:2]]
    sub2 = evidence_subset(drop2)
    post2, _ = sequential_update(prior, sub2)
    log_bf2 = (math.log10(post2["H9_Anatolian_Neolithic"]
                          / post2[rival_h])
               if post2[rival_h] > 0 else float("inf"))
    out_lines.append(
        f"  scenario 1 (drop top-1): drop {drop1}\n"
        f"     P(H9|E) = {fmt_pct(post1['H9_Anatolian_Neolithic'])}    "
        f"P({SHORT[rival_h]}|E) = {fmt_pct(post1[rival_h])}    "
        f"log10 BF(H9 : {SHORT[rival_h]}) = {log_bf1:+.4f}"
    )
    out_lines.append(
        f"  scenario 2 (drop top-2): drop {drop2}\n"
        f"     P(H9|E) = {fmt_pct(post2['H9_Anatolian_Neolithic'])}    "
        f"P({SHORT[rival_h]}|E) = {fmt_pct(post2[rival_h])}    "
        f"log10 BF(H9 : {SHORT[rival_h]}) = {log_bf2:+.4f}"
    )
    out_lines.append("")

    # ----- Section F: when does H9 lose modality? ----------------------
    out_lines.append(sep)
    out_lines.append(
        "F. CROSS-OVER POINT  --  smallest K at which H9 ceases to be modal"
    )
    out_lines.append(sep)
    crossover_K = None
    crossover_modal = None
    for K in range(1, len(piece_records) + 1):
        sub = evidence_subset([r["name"] for r in piece_records[:K]])
        post, _ = sequential_update(prior, sub)
        modal_h = max(post.items(), key=lambda kv: kv[1])[0]
        if modal_h != "H9_Anatolian_Neolithic":
            crossover_K = K
            crossover_modal = modal_h
            break
    if crossover_K is None:
        out_lines.append(
            f"  H9 remains modal even after dropping ALL "
            f"{len(piece_records)} non-Pre-Greek pieces.\n"
            f"  (At that point only the prior + Pre-Greek piece would be\n"
            f"  left; the Pre-Greek piece is already dropped, so the prior\n"
            f"  alone is the bound.  Default prior P(H9) = 0.20.)"
        )
    else:
        post, _ = sequential_update(prior,
                                    evidence_subset(
                                        [r["name"] for r
                                         in piece_records[:crossover_K]]))
        out_lines.append(
            f"  H9 ceases to be modal after dropping the top {crossover_K}\n"
            f"  most load-bearing pieces.  At that point the modal\n"
            f"  hypothesis becomes {crossover_modal} with\n"
            f"  P({crossover_modal} | E) = {fmt_pct(post[crossover_modal])}\n"
            f"  P(H9 | E) = {fmt_pct(post['H9_Anatolian_Neolithic'])}."
        )
    out_lines.append("")

    # ----- Section G: honest verdict -----------------------------------
    out_lines.append(sep)
    out_lines.append("G. HONEST VERDICT")
    out_lines.append(sep)
    out_lines.append(
        "  Robustness of the H_NEO conclusion to FURTHER single-piece\n"
        "  refutation:\n"
        f"  - Worst single-piece refutation (drop top-1):\n"
        f"      P(H9|E) = {fmt_pct(post1['H9_Anatolian_Neolithic'])}\n"
        f"      log10 BF(H9 : {SHORT[rival_h]}) = {log_bf1:+.4f}\n"
        f"      => H9 still modal; BF still strong (>1) if log_bf > 0.\n"
        f"  - Worst double-piece refutation (drop top-2):\n"
        f"      P(H9|E) = {fmt_pct(post2['H9_Anatolian_Neolithic'])}\n"
        f"      log10 BF(H9 : {SHORT[rival_h]}) = {log_bf2:+.4f}\n"
    )
    if crossover_K is not None:
        out_lines.append(
            f"  H9 loses modality after the top {crossover_K} pieces are\n"
            f"  refuted (cross-over to {crossover_modal}).  Anything fewer\n"
            f"  than that and H9 remains the modal hypothesis."
        )
    else:
        out_lines.append(
            "  H9 remains modal under the entire load-bearing-piece\n"
            "  refutation budget; the conclusion is robust to all\n"
            "  cumulative single-piece refutations within the 24-piece\n"
            "  baseline."
        )
    out_lines.append("")
    out_lines.append(sep)
    out_lines.append("END OF EVIDENCE FRAGILITY RANKING")
    out_lines.append(sep)

    text = "\n".join(out_lines) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {OUT} ({len(text):,} bytes)")
    print()
    print("Top-5 most load-bearing pieces (by dP(H9) on LOO):")
    for i, r in enumerate(piece_records[:5], start=1):
        print(f"  {i}. {r['name']:<40s}  dP={r['dP']*100:+5.2f}pp"
              f"  LR={r['lr_vs_rival']:+5.3f}")
    print()
    print("Worst-case posteriors:")
    print(f"  drop top-1 ({piece_records[0]['name']}):"
          f" P(H9|E) = {fmt_pct(post1['H9_Anatolian_Neolithic'])}")
    print(f"  drop top-2 ({piece_records[0]['name']} + "
          f"{piece_records[1]['name']}):"
          f" P(H9|E) = {fmt_pct(post2['H9_Anatolian_Neolithic'])}")
    if crossover_K is not None:
        print(f"  H9 ceases to be modal after top {crossover_K} pieces"
              f" dropped (-> {crossover_modal})")
    else:
        print("  H9 remains modal under all cumulative single-piece"
              " refutations.")


if __name__ == "__main__":
    main()
