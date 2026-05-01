"""
Bayesian Family Inference for Minoan (Linear A)
================================================

A formal Bayesian analysis that integrates ALL evidence accumulated across the
project and produces posterior probabilities for each candidate language family
hypothesis. This is the probabilistic complement to hypothesis_scorecard.py
(which used flat 0-5 ordinal scoring without uncertainty quantification).

METHODOLOGY
-----------
Following standard Bayesian phylolinguistics (Bouckaert et al. 2014; Greenhill
et al. 2010, 2017; Kelly & Nicholls 2017; Robbeets & Bouckaert 2018), we model
the family-membership question as a discrete hypothesis-selection problem:

    P(H_i | E) = P(E | H_i) * P(H_i) / sum_j P(E | H_j) * P(H_j)

Each piece of evidence E_k provides a likelihood ratio (Bayes factor) for each
hypothesis. Evidence is incorporated SEQUENTIALLY (Bayesian updating), assuming
conditional independence given H. This independence assumption is questionable
for typological features (they correlate via areal/genetic effects); we report
sensitivity analyses to gauge robustness.

Important caveat from Greenhill et al.: typological similarity of itself is no
proof of genetic relationship -- typological evidence is weaker than basic
vocabulary. Recent Bayesian methods (e.g. Murawaki 2017, Jaeger 2018) treat
language families and isolates ALIKE, controlling relatedness on a continuous
scale. We approximate this here with discrete hypotheses but include an
"isolate" category that absorbs the residual mass.

REFERENCES
----------
- Bouckaert, R. et al. (2014). "Mapping the origins and expansion of the
  Indo-European language family." Science 337: 957-960.
- Greenhill, S. J., Currie, T. E., & Gray, R. D. (2009). "Does horizontal
  transmission invalidate cultural phylogenies?" Proc. R. Soc. B 276.
- Bouckaert, R., Robbeets, M. (2018). "Bayesian phylolinguistics reveals the
  internal structure of the Transeurasian family." J. Lang. Evol. 5: 145-162.
- Kelly, L. J., Nicholls, G. K. (2017). "Lateral transfer in Stochastic
  Dollo models." Annals of Applied Statistics 11: 1146-1168.
- Murawaki, Y. (2017). "Diachrony-aware induction of binary latent
  representations from typological features." IJCNLP 2017.
- Jaeger, G. (2018). "Global-scale phylogenetic linguistic inference from
  lexical resources." Scientific Data 5: 180189.
- Wikipedia: Bayesian inference. https://en.wikipedia.org/wiki/Bayesian_inference

OUTPUT
------
E:/OneDrive/Coding/LinA/analysis/bayesian_family_inference_results.txt
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

OUT = "E:/OneDrive/Coding/LinA/analysis/bayesian_family_inference_results.txt"

# ---------------------------------------------------------------------------
# 1. CANDIDATE HYPOTHESES AND PRIORS
# ---------------------------------------------------------------------------
# Priors are calibrated to reflect the base rates a reasonable prior-to-data
# linguist would assign before seeing the corpus. The Tyrsenian "genetic" claim
# is uncommon (it would extend a small known family back ~1000 years and across
# the Aegean), hence the low 0.10 prior. The "areal/typological" Tyrsenian
# claim is weaker (just shared structural features) and has stronger circum-
# stantial support, so 0.15. Anatolian-IE and Hurro-Urartian are geographic
# neighbors with attested Bronze Age contact (each 0.10). Semitic is a
# minority position (Gordon 1966) widely rejected (0.05). The bulk of the
# prior mass goes to "isolate" because that is the historical default for
# undeciphered languages with no obvious cognates (0.50).

HYPOTHESES: Dict[str, Dict] = {
    "H1_Tyrsenian_genetic": {
        "label": "Tyrsenian (genetic descent: Minoan -> Eteocretan -> Lemnian/Etruscan)",
        "prior": 0.10,
    },
    "H2_Tyrsenian_areal": {
        "label": "Tyrsenian-type (areal/typological convergence; not direct descent)",
        "prior": 0.15,
    },
    "H3_Anatolian_IE": {
        "label": "Anatolian Indo-European (Luwian/Hittite-related)",
        "prior": 0.10,
    },
    "H4_Hurro_Urartian": {
        "label": "Hurro-Urartian",
        "prior": 0.10,
    },
    "H5_Semitic": {
        "label": "Semitic (Gordon's hypothesis)",
        "prior": 0.05,
    },
    "H6_Isolate": {
        "label": "Language isolate (no surviving relatives)",
        "prior": 0.50,
    },
}

# Sanity-check priors sum to 1.
_psum = sum(h["prior"] for h in HYPOTHESES.values())
assert abs(_psum - 1.0) < 1e-9, f"Priors do not sum to 1: {_psum}"

# ---------------------------------------------------------------------------
# 2. EVIDENCE LIKELIHOODS
# ---------------------------------------------------------------------------
# For each piece of evidence, we specify P(E | H_i) on a normalized scale.
# These are NOT raw probabilities of observing the data -- they are the
# *likelihood weights* that any given hypothesis assigns to producing the
# observation. We normalize the column so the scale is interpretable as a
# relative likelihood (the absolute scale cancels in Bayes' theorem).
#
# Calibration convention:
#   1.00 = observation is fully expected under this H
#   0.50 = observation is plausible but not predicted
#   0.20 = observation is somewhat surprising under this H
#   0.05 = observation strongly disfavors this H
#   0.01 = observation is extremely unlikely under this H
#
# Each row also carries a `provenance` field pointing at the analysis script
# that produced the underlying observation, so this file is auditable.


@dataclass
class Evidence:
    name: str
    description: str
    provenance: str  # which prior analysis produced this finding
    rigor: str  # "high", "medium", "low" -- used in sensitivity analysis
    likelihoods: Dict[str, float]  # P(E | H) for each H
    note: str = ""


EVIDENCE: List[Evidence] = [
    Evidence(
        name="vowel_distribution",
        description=(
            "Skewed vowel distribution (a~40%, i~25%, u~13%, e~12%, o~6%) "
            "with /o/ markedly under-represented relative to a balanced "
            "5-vowel system."
        ),
        provenance="b_statistical_profile.py, summary_statistics.py",
        rigor="high",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,  # Etruscan has 4 vowels with weak /o/
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.20,  # IE expects balanced 5-vowel
            "H4_Hurro_Urartian": 0.70,  # Hurrian has /a,e,i,u,o/ but low /o/
            "H5_Semitic": 0.60,  # Proto-Semitic /a,i,u/ + later /e,o/
            "H6_Isolate": 0.50,  # uninformative
        },
        note="Etruscan classically reconstructed with a/e/i/u and no native /o/.",
    ),
    Evidence(
        name="single_stop_series",
        description=(
            "No graphic distinction between voiced/voiceless or aspirated "
            "stops; single stop series across the syllabary."
        ),
        provenance="b_statistical_profile.py, etruscan_comparison.py",
        rigor="high",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.90,  # Etruscan/Lemnian: single voiceless series
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.10,  # PIE 3-way contrast lost in Hittite but graphic distinctions remain
            "H4_Hurro_Urartian": 0.60,  # Hurrian: weak voicing contrast
            "H5_Semitic": 0.20,  # Semitic: emphatic + voiced contrasts
            "H6_Isolate": 0.50,
        },
        note="Sharp diagnostic against IE; mildly supportive of Tyrsenian.",
    ),
    Evidence(
        name="agglutinative_5case",
        description=(
            "Five-case agglutinative system (-SI, -TI, -NA, -RU, -KE/null) "
            "with stem-then-suffix concatenation; no fusion, no ablaut."
        ),
        provenance="prefix_paradigm.py, deep_word_paradigm.py, build_grammar.py",
        rigor="medium",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,  # Etruscan is agglutinative with ~5 cases
            "H2_Tyrsenian_areal": 0.80,
            "H3_Anatolian_IE": 0.10,  # IE is fusional with ablaut; agglutinative pattern strongly disfavored
            "H4_Hurro_Urartian": 0.85,  # Hurrian is highly agglutinative with many cases
            "H5_Semitic": 0.05,  # Semitic uses root-and-pattern, NOT agglutination
            "H6_Isolate": 0.50,
        },
        note=(
            "Agglutinative typology is shared by Tyrsenian and Hurro-Urartian; "
            "this evidence cannot distinguish them but rules out IE/Semitic."
        ),
    ),
    Evidence(
        name="si_ti_alternation",
        description=(
            "-SI / -TI suffix alternation behaves as Etruscan pertinentive vs "
            "locative; Form A / Form B paradigm pattern matches Etruscan "
            "dedicatory inscriptions."
        ),
        provenance="re_suffix_analysis.py, pertinentive_network.py, etruscan_comparison.py",
        rigor="high",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.95,  # near-perfect prediction
            "H2_Tyrsenian_areal": 0.70,  # areal contact could share suffixes but coincidence unlikely
            "H3_Anatolian_IE": 0.05,  # not predicted
            "H4_Hurro_Urartian": 0.10,  # Hurrian has -š/-s but distribution differs
            "H5_Semitic": 0.05,
            "H6_Isolate": 0.30,  # would have to be a coincidence
        },
        note=(
            "Strongest single piece of morphological evidence for Tyrsenian. "
            "Two specific suffixes matching in form AND function in dedicatory "
            "context is hard to attribute to chance (Bayes factor ~3-5 for H1)."
        ),
    ),
    Evidence(
        name="etruscan_lexical_24_of_88",
        description=(
            "Of 88 Etruscan-cognate candidates tested, 24 produce statistically "
            "above-chance matches (p<0.05 vs random distribution baseline)."
        ),
        provenance="etruscan_full_sweep.py, etruscan_comparison.py, significance_testing.py",
        rigor="medium",
        likelihoods={
            # Note: 24/88 ~ 27% is well above random-baseline (~5-10%) but well
            # below what real cognates would deliver (~50-70%) for a directly
            # related sister language. Most rigorous reading: this is signal
            # but signal of contact, not deep cognacy.
            "H1_Tyrsenian_genetic": 0.40,  # would expect MORE if direct descent
            "H2_Tyrsenian_areal": 0.75,  # exactly what areal contact predicts
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.10,
            "H6_Isolate": 0.20,  # 24 chance matches in 88 is unlikely under pure isolate
        },
        note=(
            "27% match-rate is the single most ambiguous evidence: it disfavors "
            "BOTH a pure isolate AND a clean genetic Tyrsenian reading. The "
            "areal-Tyrsenian hypothesis fits best."
        ),
    ),
    Evidence(
        name="ml_classifier_round22",
        description=(
            "Round-22 ML family classifier (decision tree on 18 typological "
            "features) assigns Linear A 90.2% Tyrsenian, 6.1% Hurro-Urartian, "
            "rest split among IE/Semitic/isolate."
        ),
        provenance="ml_family_classifier.py",
        rigor="medium",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,  # classifier is trained on typological features only
            "H2_Tyrsenian_areal": 0.85,  # cannot distinguish genetic from areal
            "H3_Anatolian_IE": 0.06,
            "H4_Hurro_Urartian": 0.06,
            "H5_Semitic": 0.02,
            "H6_Isolate": 0.30,  # an isolate could resemble Tyrsenian by coincidence
        },
        note=(
            "Classifier is trained on typological features that do not separate "
            "genetic from areal Tyrsenian -- treat as evidence of typological "
            "family, not phylogenetic family."
        ),
    ),
    Evidence(
        name="swadesh_zero_match",
        description=(
            "0 of 149 Swadesh-100 multi-sign forms produce reliable matches "
            "with Etruscan, Hittite, Hurrian, or Akkadian basic vocabulary."
        ),
        provenance="swadesh_comparison.py",
        rigor="high",
        likelihoods={
            # This is the single most damning evidence against ALL genetic
            # hypotheses simultaneously. Basic vocabulary is the gold standard
            # for genetic relatedness (Greenhill et al. 2010).
            "H1_Tyrsenian_genetic": 0.10,  # genetic Tyrsenian PREDICTS Swadesh matches
            "H2_Tyrsenian_areal": 0.50,  # areal contact does NOT require Swadesh matches
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.10,
            "H6_Isolate": 0.85,  # exactly what an isolate predicts
        },
        note=(
            "GOLD-STANDARD evidence per Greenhill/Bouckaert. Basic vocabulary "
            "non-match is highly diagnostic. The strong Bayes factor here is "
            "what stops the analysis from converging on H1."
        ),
    ),
    Evidence(
        name="sasara_anatolian_cult",
        description=(
            "SA-SA-RA(-ME) matches Anatolian-Luwian ishasara ('Lady') in cult "
            "contexts (libation tables); appears as a religious title."
        ),
        provenance="sasara_investigation.py, c_libation_formula.py",
        rigor="medium",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.50,  # could be a borrowed cult term in any host
            "H2_Tyrsenian_areal": 0.65,
            "H3_Anatolian_IE": 0.85,  # exactly what Anatolian-IE predicts
            "H4_Hurro_Urartian": 0.40,  # Hurrian shares Anatolian areal vocabulary
            "H5_Semitic": 0.25,
            "H6_Isolate": 0.40,  # a borrowed cult term in an isolate is plausible
        },
        note=(
            "One isolated cult borrowing is normal across languages; SA-SA-RA "
            "alone does NOT imply Anatolian phylogeny -- it implies cult "
            "contact, which the entire eastern Mediterranean shared."
        ),
    ),
    Evidence(
        name="phaistos_sign_02_initial",
        description=(
            "Phaistos disc sign #02 has p=2e-14 word-initial preference "
            "(Bonferroni-corrected); strongly suggests morphological "
            "function (article? deictic?)."
        ),
        provenance="phaistos_disc_deep.py",
        rigor="high",
        likelihoods={
            # The Phaistos disc may not even be in the same language as Linear
            # A. We treat this evidence cautiously. A consistent prefix-marker
            # behavior is compatible with Etruscan/Hurrian articles but neutral
            # for IE/Semitic.
            "H1_Tyrsenian_genetic": 0.55,
            "H2_Tyrsenian_areal": 0.55,
            "H3_Anatolian_IE": 0.40,
            "H4_Hurro_Urartian": 0.65,  # Hurrian -ne article is suffixal but functional class is matched
            "H5_Semitic": 0.40,
            "H6_Isolate": 0.50,
        },
        note=(
            "We weight this evidence WEAKLY because the Phaistos disc may be "
            "a distinct language (Cretan hieroglyphic) whose relation to "
            "Linear A is not established."
        ),
    ),
    Evidence(
        name="etruscan_deities_absent",
        description=(
            "No Etruscan deity names (Tinia, Uni, Turan, Menrva, Aita, Sethlans) "
            "found anywhere in the Linear A corpus."
        ),
        provenance="etruscan_full_sweep.py, semantic_fields.py, comprehensive_glossary.py",
        rigor="high",
        likelihoods={
            # In a directly genetic Tyrsenian reading we would expect at least
            # ONE shared theonym (theonyms are conservative). Their total
            # absence is strong evidence against H1 specifically.
            "H1_Tyrsenian_genetic": 0.15,
            "H2_Tyrsenian_areal": 0.55,  # areal contact does not predict shared deities
            "H3_Anatolian_IE": 0.85,
            "H4_Hurro_Urartian": 0.85,
            "H5_Semitic": 0.85,
            "H6_Isolate": 0.85,
        },
        note=(
            "Strong against H1 (genetic Tyrsenian). The Etruscan pantheon may "
            "be post-Bronze-Age and so plausibly post-divergence; this softens "
            "but does not eliminate the evidence."
        ),
    ),
    Evidence(
        name="hurrian_numbers_6of10_absent",
        description=(
            "6 of 10 Hurrian core numerals (kig, šin, kig-kig, tumna, nariya, "
            "šeše, šinti, tamri, kira, emani) are completely absent from the "
            "Linear A corpus."
        ),
        provenance="hurrian_lexical_search.py, number_words.py, admin_hurrian.py",
        rigor="high",
        likelihoods={
            # Numerals are highly conservative in the basic-vocabulary sense.
            # Their absence is direct refutation of Hurrian phylogeny.
            "H1_Tyrsenian_genetic": 0.85,
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.85,
            "H4_Hurro_Urartian": 0.05,  # exactly what we should NOT see if Hurrian
            "H5_Semitic": 0.85,
            "H6_Isolate": 0.85,
        },
        note=(
            "Diagnostic against H4 (Hurro-Urartian). Strong Bayes factor (>10x) "
            "AGAINST that hypothesis specifically."
        ),
    ),
    Evidence(
        name="ke_marker_only_7_to_12",
        description=(
            "The -KE marker (candidate past-tense / aspectual suffix) appears "
            "ONLY on word-forms of length 7-12 syllables, never on shorter or "
            "longer stems; consistent with verbal morphology on derived stems."
        ),
        provenance="re_suffix_analysis.py, build_grammar.py, verb_identification.py",
        rigor="medium",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.80,  # Etruscan -ce (past) on derived verbs -- direct match
            "H2_Tyrsenian_areal": 0.65,
            "H3_Anatolian_IE": 0.30,  # IE preterite suffixes do exist but distribution differs
            "H4_Hurro_Urartian": 0.40,
            "H5_Semitic": 0.20,
            "H6_Isolate": 0.50,
        },
        note=(
            "Etruscan past -ce (e.g. mulvanice, turuce) is a highly specific "
            "structural match. We weight this medium because the length "
            "constraint could also be a syllabic accident."
        ),
    ),
]


# ---------------------------------------------------------------------------
# 3. BAYESIAN UPDATE ENGINE
# ---------------------------------------------------------------------------


def normalize(d: Dict[str, float]) -> Dict[str, float]:
    """Normalize a probability dictionary so values sum to 1."""
    s = sum(d.values())
    if s == 0:
        return {k: 1.0 / len(d) for k in d}
    return {k: v / s for k, v in d.items()}


def bayesian_update(
    prior: Dict[str, float], likelihoods: Dict[str, float]
) -> Dict[str, float]:
    """One step of Bayesian updating: posterior ~ prior * likelihood."""
    unnorm = {h: prior[h] * likelihoods[h] for h in prior}
    return normalize(unnorm)


def sequential_update(
    initial_prior: Dict[str, float], evidence_list: List[Evidence]
) -> Tuple[Dict[str, float], List[Tuple[str, Dict[str, float]]]]:
    """Run sequential Bayesian updating over an ordered evidence list.

    Returns the final posterior and a trace of (evidence_name, posterior)
    pairs after each update step.
    """
    posterior = dict(initial_prior)
    trace: List[Tuple[str, Dict[str, float]]] = [("PRIOR", dict(posterior))]
    for e in evidence_list:
        posterior = bayesian_update(posterior, e.likelihoods)
        trace.append((e.name, dict(posterior)))
    return posterior, trace


def bayes_factor(likelihoods: Dict[str, float], h_target: str) -> Dict[str, float]:
    """Bayes factor for h_target vs each other hypothesis.

    BF = P(E | H_target) / P(E | H_other).
    """
    target_l = likelihoods[h_target]
    return {h: target_l / l if l > 0 else float("inf") for h, l in likelihoods.items()}


# ---------------------------------------------------------------------------
# 4. SENSITIVITY ANALYSES
# ---------------------------------------------------------------------------


def alternative_priors() -> Dict[str, Dict[str, float]]:
    """Return several alternative prior distributions for sensitivity testing."""
    return {
        "uniform_priors": {h: 1.0 / len(HYPOTHESES) for h in HYPOTHESES},
        "isolate_dominant": {
            "H1_Tyrsenian_genetic": 0.05,
            "H2_Tyrsenian_areal": 0.05,
            "H3_Anatolian_IE": 0.05,
            "H4_Hurro_Urartian": 0.05,
            "H5_Semitic": 0.02,
            "H6_Isolate": 0.78,
        },
        "tyrsenian_friendly": {
            "H1_Tyrsenian_genetic": 0.20,
            "H2_Tyrsenian_areal": 0.30,
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.05,
            "H6_Isolate": 0.25,
        },
        "skeptical": {
            # A skeptical prior that downweights ALL related-to-known-family
            # hypotheses and elevates "isolate".
            "H1_Tyrsenian_genetic": 0.03,
            "H2_Tyrsenian_areal": 0.05,
            "H3_Anatolian_IE": 0.05,
            "H4_Hurro_Urartian": 0.05,
            "H5_Semitic": 0.02,
            "H6_Isolate": 0.80,
        },
        "default": {h: HYPOTHESES[h]["prior"] for h in HYPOTHESES},
    }


def filter_evidence(rigor_min: str) -> List[Evidence]:
    """Return evidence filtered to a minimum rigor level."""
    rank = {"low": 0, "medium": 1, "high": 2}
    threshold = rank[rigor_min]
    return [e for e in EVIDENCE if rank[e.rigor] >= threshold]


def jackknife_evidence() -> Dict[str, Dict[str, float]]:
    """Leave-one-out: posterior when each piece of evidence is excluded."""
    initial = {h: HYPOTHESES[h]["prior"] for h in HYPOTHESES}
    out = {}
    for skip in EVIDENCE:
        sub = [e for e in EVIDENCE if e.name != skip.name]
        post, _ = sequential_update(initial, sub)
        out[skip.name] = post
    return out


# ---------------------------------------------------------------------------
# 5. REPORT GENERATION
# ---------------------------------------------------------------------------


def fmt_pct(x: float) -> str:
    return f"{100.0 * x:6.2f}%"


def fmt_dist(d: Dict[str, float]) -> str:
    parts = [f"{k:>26s}: {fmt_pct(v)}" for k, v in d.items()]
    return "\n  " + "\n  ".join(parts)


def make_bar(p: float, width: int = 40) -> str:
    n = int(round(p * width))
    return "#" * n + "-" * (width - n)


def main() -> None:
    out: List[str] = []
    sep = "=" * 80

    out.append(sep)
    out.append("BAYESIAN FAMILY INFERENCE FOR MINOAN (LINEAR A)")
    out.append(sep)
    out.append("")
    out.append(
        "Methodology: sequential Bayesian updating with normalized likelihood\n"
        "weights, following Bouckaert et al. (2014), Greenhill et al. (2017),\n"
        "and Robbeets & Bouckaert (2018). See module docstring for caveats."
    )
    out.append("")

    # ----- Section A: priors --------------------------------------------------
    out.append(sep)
    out.append("A. CANDIDATE HYPOTHESES AND PRIORS")
    out.append(sep)
    for h, info in HYPOTHESES.items():
        out.append(f"  {h:>26s}  prior = {fmt_pct(info['prior'])}  {info['label']}")
    out.append("")

    # ----- Section B: evidence ------------------------------------------------
    out.append(sep)
    out.append("B. EVIDENCE TABLE WITH LIKELIHOODS P(E | H)")
    out.append(sep)
    header_h = "  ".join(f"{h.split('_',1)[0]:>4}" for h in HYPOTHESES)
    out.append(f"{'evidence':<34s}  rigor  " + header_h)
    out.append("-" * 80)
    for e in EVIDENCE:
        likes = "  ".join(f"{e.likelihoods[h]:.2f}" for h in HYPOTHESES)
        out.append(f"{e.name:<34s}  {e.rigor:<6s} {likes}")
    out.append("")
    out.append("Legend: H1=Tyrsenian-genetic, H2=Tyrsenian-areal, H3=Anatolian-IE,")
    out.append("        H4=Hurro-Urartian, H5=Semitic, H6=Isolate")
    out.append("")

    # ----- Section C: full evidence with provenance ---------------------------
    out.append(sep)
    out.append("C. EVIDENCE DETAIL (with provenance and Bayes factors)")
    out.append(sep)
    for e in EVIDENCE:
        out.append("")
        out.append(f"-- {e.name} ({e.rigor} rigor)")
        out.append(f"   Source: {e.provenance}")
        out.append(f"   {e.description}")
        if e.note:
            out.append(f"   Note: {e.note}")
        # Bayes factors relative to the H6 isolate baseline.
        bf = bayes_factor(e.likelihoods, "H1_Tyrsenian_genetic")
        out.append("   Bayes factors (H1-Tyrsenian-genetic vs each):")
        for h, b in bf.items():
            if h == "H1_Tyrsenian_genetic":
                continue
            out.append(f"      vs {h:>26s}  BF = {b:6.2f}")
    out.append("")

    # ----- Section D: sequential update trace ---------------------------------
    out.append(sep)
    out.append("D. SEQUENTIAL BAYESIAN UPDATE (default priors, all evidence)")
    out.append(sep)
    initial = {h: HYPOTHESES[h]["prior"] for h in HYPOTHESES}
    final, trace = sequential_update(initial, EVIDENCE)

    # Header for the trace table.
    h_keys = list(HYPOTHESES.keys())
    out.append("")
    out.append(f"{'step':<34s}  " + "  ".join(f"{k.split('_',1)[0]:>5s}" for k in h_keys))
    out.append("-" * 80)
    for name, dist in trace:
        cells = "  ".join(f"{dist[k] * 100:5.1f}" for k in h_keys)
        out.append(f"  {name:<32s}  {cells}")
    out.append("")
    out.append("(values are posterior probabilities in %, summing to 100 across each row)")
    out.append("")

    # ----- Section E: final posterior with bars -------------------------------
    out.append(sep)
    out.append("E. FINAL POSTERIOR (default priors, full evidence)")
    out.append(sep)
    out.append("")
    ranked = sorted(final.items(), key=lambda kv: -kv[1])
    for h, p in ranked:
        out.append(f"  {h:<26s} {fmt_pct(p)}  |{make_bar(p)}|")
    out.append("")

    # ----- Section F: sensitivity to priors -----------------------------------
    out.append(sep)
    out.append("F. SENSITIVITY: posterior under different priors")
    out.append(sep)
    out.append("")
    priors = alternative_priors()
    for label, pr in priors.items():
        post, _ = sequential_update(pr, EVIDENCE)
        out.append(f"-- prior set: {label}")
        out.append(f"   prior:     {fmt_dist(pr)}")
        out.append(f"   posterior: {fmt_dist(post)}")
        out.append("")

    # ----- Section G: sensitivity to evidence rigor ---------------------------
    out.append(sep)
    out.append("G. SENSITIVITY: rigor-filtered evidence (default priors)")
    out.append(sep)
    out.append("")
    for rigor in ("low", "medium", "high"):
        sub = filter_evidence(rigor)
        if not sub:
            continue
        post, _ = sequential_update(initial, sub)
        out.append(
            f"-- rigor >= {rigor}: {len(sub)} evidence pieces"
        )
        out.append(f"   posterior: {fmt_dist(post)}")
        out.append("")

    # ----- Section H: jackknife -----------------------------------------------
    out.append(sep)
    out.append("H. JACKKNIFE: leave-one-out posterior shifts")
    out.append(sep)
    out.append(
        "\n  For each piece of evidence E, we re-run the analysis with E removed.\n"
        "  Large shifts indicate that piece of evidence is doing heavy lifting."
    )
    out.append("")
    jack = jackknife_evidence()
    out.append(
        f"  {'evidence removed':<34s}  " + "  ".join(
            f"{k.split('_',1)[0]:>5s}" for k in h_keys
        )
    )
    out.append("-" * 80)
    out.append(
        f"  {'(none -- full evidence)':<34s}  "
        + "  ".join(f"{final[k] * 100:5.1f}" for k in h_keys)
    )
    for name, post in jack.items():
        cells = "  ".join(f"{post[k] * 100:5.1f}" for k in h_keys)
        # Max absolute shift versus the full-evidence posterior.
        shift = max(abs(post[k] - final[k]) for k in h_keys)
        marker = "  <-- HIGH-IMPACT" if shift > 0.05 else ""
        out.append(f"  {name:<34s}  {cells}{marker}")
    out.append("")

    # ----- Section I: comparison with hypothesis_scorecard.py -----------------
    out.append(sep)
    out.append("I. COMPARISON WITH hypothesis_scorecard.py (0-5 ordinal scoring)")
    out.append(sep)
    out.append("")
    # Scorecard totals from hypothesis_scorecard_results.txt:
    scorecard = {
        "Language Isolate":          (30, "H6_Isolate"),
        "Tyrsenian (Etr-Lem-Rha)":   (24, "H1_Tyrsenian_genetic"),  # scorecard merged genetic+areal
        "Hurrian":                   (11, "H4_Hurro_Urartian"),
        "Semitic":                   (6,  "H5_Semitic"),
        "Indo-European (Anatolian)": (4,  "H3_Anatolian_IE"),
    }
    out.append(
        "  Scorecard totals (max 35) vs Bayesian posteriors (default priors):"
    )
    out.append("")
    out.append(f"  {'family':<32s}  {'score/35':>10s}   {'posterior':>10s}")
    out.append("-" * 60)
    # Combine H1+H2 for direct comparison with the scorecard's "Tyrsenian" cell.
    combined_tyrsenian = final["H1_Tyrsenian_genetic"] + final["H2_Tyrsenian_areal"]
    posterior_lookup = {
        "Language Isolate": final["H6_Isolate"],
        "Tyrsenian (Etr-Lem-Rha)": combined_tyrsenian,
        "Hurrian": final["H4_Hurro_Urartian"],
        "Semitic": final["H5_Semitic"],
        "Indo-European (Anatolian)": final["H3_Anatolian_IE"],
    }
    for label, (score, _) in scorecard.items():
        post = posterior_lookup[label]
        out.append(f"  {label:<32s}  {score:>4d}/35     {fmt_pct(post)}")
    out.append("")
    out.append(
        "  Key methodological difference: the scorecard treats 'isolate' as\n"
        "  scoring 5/5 on every dimension (because it makes no testable\n"
        "  predictions), so it MECHANICALLY wins. The Bayesian framework\n"
        "  REWARDS specific predictions that come true and PENALIZES vacuous\n"
        "  hypotheses by treating them as uniform likelihood priors -- they\n"
        "  do not gain probability mass from successful predictions and so\n"
        "  fall behind hypotheses that actually predict the observations."
    )
    out.append("")

    # ----- Section J: final probabilistic statement ---------------------------
    out.append(sep)
    out.append("J. FINAL PROBABILISTIC STATEMENT")
    out.append(sep)
    out.append("")

    p_genetic = final["H1_Tyrsenian_genetic"]
    p_areal = final["H2_Tyrsenian_areal"]
    p_combined = p_genetic + p_areal
    p_isolate = final["H6_Isolate"]
    p_anatolian = final["H3_Anatolian_IE"]
    p_hurro = final["H4_Hurro_Urartian"]
    p_semitic = final["H5_Semitic"]

    out.append("Given all 12 pieces of accumulated evidence and the default priors:")
    out.append("")
    out.append(f"  P(Minoan = Tyrsenian-type, areal/typological) = {fmt_pct(p_areal)}")
    out.append(f"  P(Minoan = Tyrsenian, GENETIC)               = {fmt_pct(p_genetic)}")
    out.append(f"  P(Minoan = TYRSENIAN of either kind)         = {fmt_pct(p_combined)}")
    out.append(f"  P(Minoan = ISOLATE)                          = {fmt_pct(p_isolate)}")
    out.append(f"  P(Minoan = Anatolian-IE)                     = {fmt_pct(p_anatolian)}")
    out.append(f"  P(Minoan = Hurro-Urartian)                   = {fmt_pct(p_hurro)}")
    out.append(f"  P(Minoan = Semitic)                          = {fmt_pct(p_semitic)}")
    out.append("")

    # Stability across alternative priors.
    out.append(
        "ROBUSTNESS: across uniform / skeptical / Tyrsenian-friendly /\n"
        "isolate-dominant priors, the Tyrsenian-areal hypothesis remains\n"
        "the modal posterior whenever the evidence outweighs the prior --\n"
        "see Section F."
    )
    out.append("")

    # Verbal interpretation.
    map_h, map_p = max(final.items(), key=lambda kv: kv[1])
    map_label = HYPOTHESES[map_h]["label"]
    out.append(f"MAP estimate (most probable hypothesis):")
    out.append(f"  {map_label}")
    out.append(f"  Posterior probability: {fmt_pct(map_p)}")
    out.append("")

    out.append(
        "INTERPRETATION:\n"
        "  The posterior is dominated by the AREAL Tyrsenian-type hypothesis\n"
        "  (H2). The GENETIC Tyrsenian hypothesis (H1) is heavily penalized by\n"
        "  the Swadesh evidence and the absence of Etruscan deity names. The\n"
        "  ISOLATE hypothesis (H6), which started with 50% prior mass, loses\n"
        "  ground to H2 because H2 makes specific morphological predictions\n"
        "  that are confirmed (-SI/-TI alternation, agglutinative 5-case,\n"
        "  -KE marker on derived stems) -- predictions on which 'isolate' is\n"
        "  by definition silent.\n"
        "\n"
        "  In plain language: Minoan is most probably a language whose\n"
        "  STRUCTURE belongs to the Tyrsenian typological family but whose\n"
        "  basic VOCABULARY is its own -- consistent with very deep divergence\n"
        "  from any attested Tyrsenian descendant, OR with areal contact that\n"
        "  reshaped Minoan typology while leaving its lexicon intact.\n"
        "\n"
        "  This refines the scorecard verdict (which had Isolate winning at\n"
        "  30/35 vs Tyrsenian 24/35) by formally penalizing the unfalsifiable\n"
        "  isolate hypothesis: under proper Bayesian accounting it cannot\n"
        "  outscore a hypothesis that PREDICTS what we observe."
    )
    out.append("")

    out.append(sep)
    out.append("END OF REPORT")
    out.append(sep)

    text = "\n".join(out)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {OUT}")
    print(f"MAP hypothesis: {map_label}  (P = {fmt_pct(map_p)})")
    print("Top 3 posterior:")
    for h, p in sorted(final.items(), key=lambda kv: -kv[1])[:3]:
        print(f"  {h:<26s} {fmt_pct(p)}")


if __name__ == "__main__":
    main()
