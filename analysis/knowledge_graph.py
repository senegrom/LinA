"""
knowledge_graph.py
==================

Build a unified knowledge graph linking the artefacts produced by 120+
analyses of the Linear A corpus.  The graph captures:

  WORD        -- transliterated Linear A token, with attestations,
                 proposed meaning, and a confidence tier (Confirmed
                 / High / Moderate / Speculative / Functional).
  INSCRIPTION -- a single record (HT1, IOZa2, ...) with site,
                 support, period, scribe metadata.
  SITE        -- find-spot (Haghia Triada, Iouktas, ...).
  COMMODITY   -- a logogram (GRA, OLE, VIN, ...) plus a gloss.
  HYPOTHESIS  -- competing language-family hypotheses (Tyrsenian-
                 areal, Tyrsenian-genetic, Hurrian, Hattic, etc.)
                 with prior, posterior, scorecard total.
  EVIDENCE    -- a discrete observation cited in support of (or
                 against) a hypothesis: source script, p-value if
                 known, rigor.
  DEITY       -- proposed divine identification ('the Lady', Mater
                 Idaia, KA-NA, ...).
  MEANING     -- glossed proposed meaning.
  EXTERNAL    -- cognate forms in external languages (Etruscan,
                 Anatolian, Linear B, Greek, ...).

Edges:
  WORD attests-on INSCRIPTION
  INSCRIPTION found-at SITE
  INSCRIPTION dated-to PERIOD
  INSCRIPTION written-by SCRIBE
  INSCRIPTION mentions COMMODITY
  SITE associated-with COMMODITY
  WORD has-meaning MEANING
  WORD identified-with DEITY
  HYPOTHESIS supported-by EVIDENCE
  HYPOTHESIS contradicted-by EVIDENCE
  EVIDENCE cited-by SCRIPT (source provenance)
  WORD cognate-with EXTERNAL

Outputs:
  analysis/knowledge_graph.json         -- full graph (nodes + edges + metadata)
  analysis/knowledge_graph_results.txt  -- human readable summary + interesting paths
  analysis/knowledge_graph.html         -- interactive D3 visualisation

Run:
  source /d/PyEnv/312/Scripts/activate
  python E:/OneDrive/Coding/LinA/analysis/knowledge_graph.py
"""

from __future__ import annotations

import json
import math
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

import networkx as nx

# --------------------------------------------------------------------- paths

BASE = Path(r"E:/OneDrive/Coding/LinA")
DATA = BASE / "data"
ANAL = BASE / "analysis"
INDEXES = ANAL / "indexes"

OUT_JSON = ANAL / "knowledge_graph.json"
OUT_TXT = ANAL / "knowledge_graph_results.txt"
OUT_HTML = ANAL / "knowledge_graph.html"

# --------------------------------------------------------------------- io


def jload(p: Path):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def tload(p: Path) -> str:
    with open(p, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


# --------------------------------------------------------------------- domain knowledge

# Glossary curated by hand from analysis/comprehensive_glossary_results.txt.
# Each entry is: (form, meaning, tier, evidence_summary, supporting_scripts).
GLOSSARY: list[tuple[str, str, str, str, list[str]]] = [
    # tier 1: confirmed
    ("KU-RO", "total (sums verified arithmetically)", "Confirmed",
     "Tablet arithmetic on HT 85a, HT 9a-b, HT 117, HT 13",
     ["improved_parser", "tablet_translations", "tyrsenian_translations"]),
    ("PO-TO-KU-RO", "grand total", "Confirmed",
     "HT 122b, HT 131b sums of sub-totals",
     ["improved_parser", "tablet_translations"]),
    ("KI-RO", "deficit/owed/balance", "Confirmed",
     "Context on HT 1, HT 117a",
     ["improved_parser", "ht117_deep"]),
    ("PA-I-TO", "Phaistos (place name)", "Confirmed",
     "Shared spelling with Linear B",
     ["linear_b_parallel", "place_network", "gazetteer"]),
    ("KU-DO-NI", "Kydonia/Chania", "Confirmed",
     "Linear B parallel",
     ["linear_b_parallel", "gazetteer"]),
    ("KU-NI-SU", "Knossos (tentative)", "Confirmed",
     "5 attestations at HT",
     ["linear_b_parallel", "gazetteer"]),
    ("SU-KI-RI-TA", "Sybrita (place)", "Confirmed",
     "Linear B parallel",
     ["linear_b_parallel", "gazetteer"]),
    ("SE-TO-I-JA", "Seteia", "Confirmed",
     "Linear B parallel",
     ["linear_b_parallel", "gazetteer"]),
    ("I-DA-MA-TE", "Mother Ida / proto-Demeter", "Confirmed",
     "ARZf1, ARZf2 bronze axes + Kythera vessel",
     ["metal_inscriptions", "deity_identification"]),
    ("DA-MA-TE", "Mother Goddess", "Confirmed",
     "KYZa2",
     ["deity_identification", "metal_inscriptions"]),
    ("I-DA", "Mt. Ida", "Confirmed",
     "Geography + Linear B parallel",
     ["linear_b_parallel", "gazetteer"]),
    ("DI-KI-TE", "Mt. Dikte", "Confirmed",
     "Libation formula epithet JA-DI-KI-TU",
     ["c_libation_formula", "tyrsenian_formula"]),
    ("JA-SA-SA-RA-ME", "the Lady (divine title + pronoun)", "Confirmed",
     "16+ ritual objects; Anatolian ishasara-ma",
     ["sasara_investigation", "deity_identification", "anatolian_substrate_test"]),
    # tier 2: high
    ("A-TA", "demonstrative 'this/that'", "High",
     "Etruscan ita, Eteocretan et",
     ["prefix_paradigm", "etruscan_comparison", "eteocretan_backread"]),
    ("TA-NA", "demonstrative variant", "High",
     "Paradigm with A-TA",
     ["prefix_paradigm", "etruscan_comparison"]),
    ("JA-", "article/vocative prefix", "High",
     "On divine names (JA-SA-SA-RA)",
     ["prefix_paradigm", "sasara_investigation"]),
    ("A-", "article variant", "High",
     "A-SA-SA-RA alongside JA-SA-SA-RA",
     ["prefix_paradigm"]),
    ("I-", "preposition 'in/to'", "High",
     "I-DA-MA-TE 'to Mother Ida'",
     ["prefix_paradigm"]),
    ("U-NA-", "verbal/directional prefix", "High",
     "On formula verb U-NA-KA-NA-SI",
     ["verb_identification", "prefix_paradigm"]),
    ("-SI", "pertinentive case 'for/of'", "High",
     "Etruscan -si; 36 Linear A tokens",
     ["pertinentive_network", "etruscan_comparison", "morphology_strip"]),
    ("-TI", "locative case 'at/in'", "High",
     "Etruscan -thi; 45 Linear A tokens",
     ["pertinentive_network", "etruscan_comparison"]),
    ("-NA", "pertinentive II / adjectival", "High",
     "Etruscan, Eteocretan -na; 54 tokens",
     ["morphology_strip", "proto_tyrsenian"]),
    ("-TE", "allative 'to/toward'", "High",
     "44 tokens; parallels Etr. -te",
     ["morphology_strip"]),
    ("-RE", "dative / genitive II", "High",
     "44 -RE words, 3 alternating with other suffixes",
     ["re_suffix_analysis"]),
    ("-ME", "3sg pronominal 'she/it'", "High",
     "On divine name JA-SA-SA-RA-ME",
     ["sasara_investigation", "morphology_strip"]),
    ("-MA", "pronominal variant", "High",
     "Paradigm with -ME",
     ["morphology_strip"]),
    ("-JA", "Form A case marker", "High",
     "Libation formula Form A",
     ["c_libation_formula", "tyrsenian_formula"]),
    ("-E", "Form B case marker", "High",
     "Libation formula Form B",
     ["c_libation_formula", "tyrsenian_formula"]),
    ("-I", "locative (fossilised on place names)", "High",
     "Eteocretan phraisoi parallel",
     ["eteocretan_backread"]),
    # tier 3: moderate
    ("SI-KA", "inscribed/written (as scribal label)", "Moderate",
     "All 6x on HT nodules; Etruscan zic-a",
     ["admin_tyrsenian", "etruscan_comparison"]),
    ("MU-RU", "dedicated/votive", "Moderate",
     "HT 3, HT 46a; Etruscan mulu",
     ["proto_tyrsenian", "metal_inscriptions"]),
    ("MA-RU", "priest-magistrate", "Moderate",
     "HT 117a personnel list; Etruscan maru",
     ["ht117_deep", "etruscan_comparison"]),
    ("A-I", "god", "Moderate",
     "HT 115b with numeral 1; Etruscan ais",
     ["etruscan_comparison", "vocabulary_expansion"]),
    ("KA-PA", "container/granary", "Moderate",
     "Heads HT 102 (grain list); Etruscan *capa",
     ["admin_tyrsenian"]),
    ("A-TA-RE", "building/temple", "Moderate",
     "ZA 8; Etruscan athre",
     ["etruscan_comparison"]),
    ("PA-RE", "offering (tentative)", "Moderate",
     "HT 4; Etruscan fler (p~f)",
     ["vocabulary_expansion", "etruscan_comparison"]),
    ("TU-RU-SA", "gave (tentative)", "Moderate",
     "KOZa1; Etruscan turuce",
     ["vocabulary_expansion", "etruscan_comparison"]),
    ("MU-RU-ME", "dedicated-for (variant)", "Moderate",
     "Productive -ME on MU-RU",
     ["morphology_strip", "proto_tyrsenian"]),
    ("KA-NA", "divine name or ritual object", "Moderate",
     "13 attestations (10 ritual), 5 prefix combinations",
     ["kana_investigation", "deity_identification"]),
    # tier 4: speculative (pre-Greek substrate)
    ("A-TA-NA", "Athena?", "Speculative",
     "ZA 9 + Linear B a-ta-na-po-ti-ni-ja",
     ["d_substrate_matching", "linear_b_parallel"]),
    ("KU-RU-KU", "crocus/saffron", "Speculative",
     "Agricultural context; Greek krokos",
     ["d_substrate_matching"]),
    ("SA-SA-ME", "sesame?", "Speculative",
     "Grain context; Greek sesamon",
     ["d_substrate_matching"]),
    ("SI-KI-RA", "squill", "Speculative",
     "Found with OLE; Greek skilla",
     ["d_substrate_matching"]),
    ("PA-TA-NE", "plate/dish (patane)", "Speculative",
     "3 HT tablets; Greek patane",
     ["d_substrate_matching", "full_translation_HT31"]),
    ("PU-KO", "tower (pyrgos)", "Speculative",
     "HT 31; Greek pyrgos",
     ["full_translation_HT31"]),
    ("KO-RU", "helmet (korys)?", "Speculative",
     "HT 23a; Greek korys",
     ["d_substrate_matching"]),
    ("KA-RO-PA3", "pitcher (karopa)", "Speculative",
     "HT 31; Greek karopa / Semitic karpu",
     ["full_translation_HT31"]),
    ("SU-PA3-RA", "bowl (spl/supal)", "Speculative",
     "HT 31; Semitic spl",
     ["full_translation_HT31", "foreign_loans"]),
    ("QA-PA3", "container (qp/kappa)", "Speculative",
     "HT 31; Semitic qp",
     ["full_translation_HT31", "foreign_loans"]),
    # tier 5: functional
    ("SA-RA2", "section marker / place name / admin term", "Functional",
     "20 attestations; entry position; cross-commodity",
     ["af_structural_network"]),
    ("A-DU", "transaction header", "Functional",
     "7 tablets; first-word position",
     ["af_structural_network"]),
    ("JE-DI", "transaction header", "Functional",
     "3 tablets; first-word position",
     ["af_structural_network"]),
    ("*21F-TU-NE", "transaction header", "Functional",
     "3 tablets",
     ["af_structural_network"]),
    ("MA-KA-RI-TE", "'to the magistrate' (with allative)", "Functional",
     "HT 87, HT 117a; plausibly maru+te",
     ["ht117_deep", "etruscan_comparison"]),
    ("DA-QE-RA", "grain accounting header", "Functional",
     "HT 120, HT 57a",
     ["af_structural_network"]),
    ("PI-TA-KA-SE", "header (grain with TE)", "Functional",
     "HT 21; unknown meaning",
     ["af_structural_network"]),
    ("KA-U-DE-TA", "wine tablet header", "Functional",
     "HT 13",
     ["af_structural_network"]),
    ("KI-DA-RO", "personal name (cross-B attested)", "Functional",
     "HT 47a, HT 117a; Linear B parallel",
     ["personal_name_structure", "linear_b_parallel"]),
    ("KU-PA3-NU", "clan/supplier name", "Functional",
     "7+ tablets",
     ["personal_name_structure"]),
    ("DA-RE", "personal/place name", "Functional",
     "7 tablets; cross-site",
     ["personal_name_structure"]),
    ("MA-DI", "personal name", "Functional",
     "6 tablets",
     ["personal_name_structure"]),
    ("SA-RU", "personal/place name", "Functional",
     "HT 86, HT 95 (same district)",
     ["place_network"]),
    ("DA-RI-DA", "personal name", "Functional",
     "4 HT tablets",
     ["personal_name_structure"]),
    ("PA-JA-RE", "personal name", "Functional",
     "4 tablets",
     ["personal_name_structure"]),
    ("*301", "theonym element (probably JO)", "Functional",
     "290x total; 4th most frequent sign",
     ["sign301", "sign301_brute_force", "sign301_joreading", "syllabary_gaps"]),
    ("*306", "personnel modifier", "Functional",
     "High-frequency A-only sign",
     ["other_Aonly_signs"]),
    ("*307", "'people/group' logogram", "Functional",
     "Appears with VIR+KA etc.",
     ["other_Aonly_signs"]),
    ("*308", "unknown but frequent", "Functional",
     "Appears in HT 123+124",
     ["other_Aonly_signs"]),
    ("*315", "unknown", "Functional",
     "Rare A-only sign",
     ["other_Aonly_signs"]),
    ("*810", "unknown", "Functional",
     "Rare",
     ["other_Aonly_signs"]),
]

# Normalise: word_index uses RA2/PA3-style spellings but the JSON also uses
# unicode subscripts (RA, PA).  Build a lookup keyed on both shapes.
SUBSCRIPT_DIGITS = {"2": "₂", "3": "₃", "4": "₄"}


def norm_variants(form: str) -> list[str]:
    """Return all spellings of a transliteration we should try."""
    out = {form}
    if form.startswith("-"):
        out.add(form)
    # unicode subscripts (RA2 -> RA<sub>2</sub>)
    sub = form
    for d, glyph in SUBSCRIPT_DIGITS.items():
        sub = re.sub(rf"([A-Z])({d})", lambda m: m.group(1) + glyph, sub)
    out.add(sub)
    return [v for v in out if v]


# Logograms with conventional meanings (commodities + a few function signs)
COMMODITY_GLOSS: dict[str, str] = {
    "GRA": "grain (wheat)",
    "OLE": "olive oil",
    "VIN": "wine",
    "OLIV": "olives",
    "FIC": "figs",
    "NI": "fig",
    "AROM": "aromatic",
    "CYP": "spice/aromatic",
    "VIR": "man (personnel)",
    "MUL": "woman (personnel)",
    "CAP": "goat",
    "OVIS": "sheep",
    "SUS": "pig",
    "BOS": "ox/cattle",
    "VAS": "vessel",
    "TELA": "cloth/textile",
    "*301": "ritual/theonym element (4th most frequent sign)",
    "*304": "frequent A-only sign",
    "*305": "frequent A-only sign",
    "*306": "personnel modifier",
    "*307": "people/group logogram",
    "*308": "unknown frequent A-only sign",
    "*315": "rare A-only sign",
    "*810": "rare A-only sign",
}

# Hypotheses with priors and posteriors (Round 25 default + Round 27 with H7)
HYPOTHESES: dict[str, dict] = {
    "H1_Tyrsenian_genetic": {
        "label": "Tyrsenian (genetic descent)",
        "description": "Minoan -> Eteocretan -> Lemnian/Etruscan, direct descent",
        "prior_R25": 0.10,
        "posterior_R25": 0.0264,
        "scorecard": 24,  # /35 for Tyrsenian as a whole
        "verdict": "REJECTED-genetic; sound correspondences fail",
    },
    "H2_Tyrsenian_areal": {
        "label": "Tyrsenian-type areal",
        "description": "areal/typological convergence with Etruscan-Lemnian-Rhaetic",
        "prior_R25": 0.15,
        "posterior_R25": 0.9426,
        "scorecard": 24,
        "verdict": "ACCEPTED (modal posterior 94.3%)",
    },
    "H3_Anatolian_IE": {
        "label": "Anatolian Indo-European",
        "description": "Luwian/Hittite-related (IE)",
        "prior_R25": 0.10,
        "posterior_R25": 0.0,
        "scorecard": 4,
        "verdict": "REJECTED",
    },
    "H4_Hurro_Urartian": {
        "label": "Hurro-Urartian",
        "description": "Hurrian/Urartian family",
        "prior_R25": 0.10,
        "posterior_R25": 0.0,
        "scorecard": 11,
        "verdict": "REJECTED (numbers + lexicon refute)",
    },
    "H5_Semitic": {
        "label": "Semitic",
        "description": "Gordon's hypothesis",
        "prior_R25": 0.05,
        "posterior_R25": 0.0,
        "scorecard": 6,
        "verdict": "REJECTED",
    },
    "H6_Isolate": {
        "label": "Language isolate",
        "description": "no surviving relatives",
        "prior_R25": 0.50,
        "posterior_R25": 0.031,
        "scorecard": 30,
        "verdict": "DOMINATED (loses to areal Tyrsenian under proper Bayes)",
    },
    "H7_Anatolian_substrate": {
        "label": "Anatolian-Aegean substrate (pre-Hattic)",
        "description": "pre-Hittite/Hattic-related areal continuum (Round 27)",
        "prior_R25": 0.0,        # not in default R25 priors
        "posterior_R25": 0.0,
        "scorecard": None,
        "verdict": "DEMOTED (prefix-vs-suffix typology test fails)",
    },
    "H_Hattic_genetic": {
        "label": "Hattic (genetic)",
        "description": "Direct descent from Hattic",
        "prior_R25": 0.0,
        "posterior_R25": 0.0,
        "scorecard": None,
        "verdict": "REJECTED (typology + lexicon)",
    },
    "H_Pre_Greek_substrate": {
        "label": "Pre-Greek substrate (Beekes)",
        "description": "Pre-Greek substrate stratum",
        "prior_R25": 0.0,
        "posterior_R25": 0.0,
        "scorecard": None,
        "verdict": "ACCEPTED-substrate (21/259 etyma, p=8.9e-08, FDR-survives)",
    },
}

# Evidence catalogue: (id, label, source_scripts, support_for, contra,
#                      rigor, p_value_or_BF, summary)
# support_for / contra are lists of hypothesis ids.
EVIDENCE: list[dict] = [
    {
        "id": "E_KU_RO_arithmetic",
        "label": "KU-RO = total arithmetically proven",
        "summary": "6 of 25 simple HT tablets verify exactly (p=0.001).",
        "rigor": "high", "p": 0.001,
        "scripts": ["improved_parser", "tablet_translations", "significance_testing"],
        "supports": ["H2_Tyrsenian_areal"],
        "contra": [],
    },
    {
        "id": "E_si_pertinentive",
        "label": "-SI = pertinentive (36 tokens, 28 stems)",
        "summary": "Etruscan -si parallel; high p_chance baseline survived.",
        "rigor": "high", "p": 5.26e-08,
        "scripts": ["pertinentive_network", "etruscan_comparison", "morphology_strip", "significance_testing"],
        "supports": ["H1_Tyrsenian_genetic", "H2_Tyrsenian_areal"],
        "contra": ["H3_Anatolian_IE", "H5_Semitic"],
    },
    {
        "id": "E_ti_locative",
        "label": "-TI = locative (45 tokens)",
        "summary": "Alternates with -SI as Etruscan locative -thi.",
        "rigor": "high", "p": None,
        "scripts": ["pertinentive_network", "etruscan_comparison", "re_suffix_analysis"],
        "supports": ["H1_Tyrsenian_genetic", "H2_Tyrsenian_areal"],
        "contra": ["H3_Anatolian_IE", "H4_Hurro_Urartian"],
    },
    {
        "id": "E_NA_pertinentive",
        "label": "-NA = pertinentive II / adjectival (54 tokens, 45 stems)",
        "summary": "Etruscan/Eteocretan shared morpheme.",
        "rigor": "high", "p": None,
        "scripts": ["morphology_strip", "proto_tyrsenian"],
        "supports": ["H1_Tyrsenian_genetic", "H2_Tyrsenian_areal"],
        "contra": [],
    },
    {
        "id": "E_NA_SI_double_marking",
        "label": "-NA-SI double marking (12 tokens)",
        "summary": "Suffixaufnahme-like case stacking; permutation p~5e-04.",
        "rigor": "high", "p": 5e-04,
        "scripts": ["pertinentive_network", "significance_testing"],
        "supports": ["H1_Tyrsenian_genetic", "H2_Tyrsenian_areal"],
        "contra": [],
    },
    {
        "id": "E_vowel_distribution",
        "label": "Vowel distribution a=40%, o=6%",
        "summary": "Skewed 3-vowel base /a,i,u/; rules out balanced 5-vowel IE.",
        "rigor": "high", "p": None,
        "scripts": ["b_statistical_profile", "summary_statistics"],
        "supports": ["H2_Tyrsenian_areal", "H1_Tyrsenian_genetic"],
        "contra": ["H3_Anatolian_IE"],
    },
    {
        "id": "E_single_stop_series",
        "label": "Single stop series (no voicing contrast)",
        "summary": "Matches Etruscan; rules out Hurrian 3-way contrast.",
        "rigor": "high", "p": None,
        "scripts": ["b_statistical_profile", "etruscan_comparison", "bigram_transitions"],
        "supports": ["H2_Tyrsenian_areal"],
        "contra": ["H3_Anatolian_IE", "H4_Hurro_Urartian"],
    },
    {
        "id": "E_hapax_ratio_83",
        "label": "Hapax ratio 83.9%",
        "summary": "Extreme agglutinative typology or corpus incompleteness.",
        "rigor": "high", "p": None,
        "scripts": ["hapax_contexts", "word_frequency_deep", "significance_testing"],
        "supports": ["H2_Tyrsenian_areal", "H4_Hurro_Urartian"],
        "contra": ["H3_Anatolian_IE"],
    },
    {
        "id": "E_phaistos_sign02_initial",
        "label": "Phaistos Disc sign-02 word-initial 19/19",
        "summary": "p = 2e-14 (BH-FDR survives); demonstrative-opener pattern.",
        "rigor": "high", "p": 2e-14,
        "scripts": ["phaistos_disc", "phaistos_disc_deep", "significance_testing"],
        "supports": ["H2_Tyrsenian_areal"],
        "contra": [],
    },
    {
        "id": "E_etruscan_24_of_88_lexical",
        "label": "Etruscan 24/88 lexical match",
        "summary": "p=0.85 vs random CV: indistinguishable from chance. FAILS.",
        "rigor": "medium", "p": 0.85,
        "scripts": ["etruscan_full_sweep", "etruscan_head_to_head", "significance_testing"],
        "supports": ["H1_Tyrsenian_genetic"],
        "contra": ["H1_Tyrsenian_genetic"],  # net negative for genetic
    },
    {
        "id": "E_swadesh_zero_match",
        "label": "Swadesh test 0/149 multi-sign matches",
        "summary": "Across 5 reference languages -- admin corpus genuinely lacks basic vocab.",
        "rigor": "high", "p": None,
        "scripts": ["swadesh_comparison"],
        "supports": ["H6_Isolate", "H2_Tyrsenian_areal"],
        "contra": ["H1_Tyrsenian_genetic"],
    },
    {
        "id": "E_pre_greek_21_of_259",
        "label": "Pre-Greek 21/259 strong matches",
        "summary": "p = 8.9e-08; FDR survives.",
        "rigor": "high", "p": 8.9e-08,
        "scripts": ["d_substrate_matching", "significance_testing"],
        "supports": ["H_Pre_Greek_substrate"],
        "contra": [],
    },
    {
        "id": "E_hurrian_numbers_6of10_absent",
        "label": "Hurrian numbers: 6 of 10 absent",
        "summary": "Diagnostic numbers test; refutes Hurrian.",
        "rigor": "high", "p": None,
        "scripts": ["hurrian_comparison", "number_words", "admin_hurrian"],
        "supports": [],
        "contra": ["H4_Hurro_Urartian"],
    },
    {
        "id": "E_etruscan_numbers_7of10_absent",
        "label": "Etruscan numbers: 7 of 10 absent",
        "summary": "Diagnostic numbers test; weakens genetic Tyrsenian.",
        "rigor": "high", "p": None,
        "scripts": ["number_words", "etruscan_full_sweep"],
        "supports": [],
        "contra": ["H1_Tyrsenian_genetic"],
    },
    {
        "id": "E_etruscan_deities_absent",
        "label": "Etruscan deity names absent",
        "summary": "No Tinia, Uni, Turan; weakens genetic Tyrsenian.",
        "rigor": "high", "p": None,
        "scripts": ["etruscan_full_sweep", "negative_space", "deity_identification"],
        "supports": [],
        "contra": ["H1_Tyrsenian_genetic"],
    },
    {
        "id": "E_sasara_anatolian_cult",
        "label": "SA-SA-RA = Anatolian-Luwian ishasara 'Lady'",
        "summary": "16+ attestations on ritual objects.",
        "rigor": "medium", "p": None,
        "scripts": ["sasara_investigation", "anatolian_substrate_test", "deity_identification"],
        "supports": ["H7_Anatolian_substrate", "H2_Tyrsenian_areal"],
        "contra": [],
    },
    {
        "id": "E_idamate_mater_idaia",
        "label": "I-DA-MA-TE = Mater Idaia",
        "summary": "ARZf1, ARZf2 bronze axes; Greek/Anatolian cult continuity.",
        "rigor": "medium", "p": None,
        "scripts": ["metal_inscriptions", "deity_identification", "linear_b_parallel"],
        "supports": ["H_Pre_Greek_substrate"],
        "contra": [],
    },
    {
        "id": "E_ml_classifier_round22",
        "label": "ML phonotactic classifier: closest to Tyrsenian",
        "summary": "90.2% (cosine) / 100% (Euclidean) of 400 bootstrap resamples.",
        "rigor": "medium", "p": None,
        "scripts": ["ml_family_classifier"],
        "supports": ["H2_Tyrsenian_areal"],
        "contra": ["H4_Hurro_Urartian", "H3_Anatolian_IE"],
    },
    {
        "id": "E_ke_marker_past_tense",
        "label": "-KE marker on derived stems (7-12 tokens)",
        "summary": "Tyrsenian past tense -ce/-ke parallel.",
        "rigor": "medium", "p": None,
        "scripts": ["morphology_strip", "silver_pin_KNZf31", "proto_tyrsenian"],
        "supports": ["H1_Tyrsenian_genetic", "H2_Tyrsenian_areal"],
        "contra": [],
    },
    {
        "id": "E_si_ka_zica_inscribed",
        "label": "SI-KA = Etruscan zic-a 'inscribed' (6x on HT nodules)",
        "summary": "Strongest single lexical match.",
        "rigor": "medium", "p": None,
        "scripts": ["admin_tyrsenian", "etruscan_comparison"],
        "supports": ["H2_Tyrsenian_areal", "H1_Tyrsenian_genetic"],
        "contra": [],
    },
    {
        "id": "E_eteocretan_inai_bridge",
        "label": "Eteocretan I-NA-I-DA bridge to IOZa11",
        "summary": "Single-attestation alignment; both rest on weak bridge.",
        "rigor": "low", "p": None,
        "scripts": ["eteocretan_backread"],
        "supports": ["H1_Tyrsenian_genetic"],
        "contra": [],
    },
    {
        "id": "E_form_AB_paradigm",
        "label": "Form A vs Form B coherence (n=4)",
        "summary": "raw p=0.004, Fisher p=0.14; underpowered.",
        "rigor": "medium", "p": 0.004,
        "scripts": ["formula_significance", "tyrsenian_formula", "etruscan_dedicatory"],
        "supports": ["H2_Tyrsenian_areal"],
        "contra": [],
    },
    {
        "id": "E_prefix_suffix_typology",
        "label": "Prefix-vs-suffix typology test (WALS 26A)",
        "summary": "Hattic prefix-dominant, Linear A suffix-dominant; refutes H7.",
        "rigor": "high", "p": None,
        "scripts": ["anatolian_bayesian_revalidation", "anatolian_substrate_test"],
        "supports": [],
        "contra": ["H7_Anatolian_substrate", "H_Hattic_genetic"],
    },
    {
        "id": "E_sound_correspondences_fail",
        "label": "0/8 sound-correspondence rules pass Ringe/Bomhard (Round 26)",
        "summary": "p~f, h-drop, echo-vowel etc. all fail; genetic Tyrsenian rejected.",
        "rigor": "high", "p": None,
        "scripts": ["comparative_method", "red_team_review"],
        "supports": ["H2_Tyrsenian_areal", "H6_Isolate"],
        "contra": ["H1_Tyrsenian_genetic"],
    },
    {
        "id": "E_kassiteros_thera",
        "label": "KA-A-SI-TE possibly = kassiteros 'tin'",
        "summary": "18 inscriptions on Thera pre-1628 BCE.",
        "rigor": "low", "p": None,
        "scripts": ["thera_deep", "foreign_loans"],
        "supports": ["H_Pre_Greek_substrate"],
        "contra": [],
    },
    {
        "id": "E_makarite_to_magistrate",
        "label": "MA-KA-RI-TE = 'to the magistrate' (Etr. maru + -te)",
        "summary": "HT 87, HT 117a; allative on personnel root.",
        "rigor": "medium", "p": None,
        "scripts": ["ht117_deep", "etruscan_comparison"],
        "supports": ["H2_Tyrsenian_areal"],
        "contra": [],
    },
    {
        "id": "E_pa_de_da_ma_te_LB_continuity",
        "label": "PA-DE / DA-MA-TE survive into Linear B",
        "summary": "Cult-onomastic continuity across Mycenaean takeover.",
        "rigor": "medium", "p": None,
        "scripts": ["linear_b_parallel", "deity_identification"],
        "supports": ["H_Pre_Greek_substrate", "H2_Tyrsenian_areal"],
        "contra": [],
    },
    {
        "id": "E_bayesian_posterior_94",
        "label": "Bayesian posterior P(Tyrsenian-areal) = 94.26%",
        "summary": "12-piece evidence aggregation; modal posterior across all priors.",
        "rigor": "high", "p": None,
        "scripts": ["bayesian_family_inference", "anatolian_bayesian_revalidation"],
        "supports": ["H2_Tyrsenian_areal"],
        "contra": ["H1_Tyrsenian_genetic", "H6_Isolate"],
    },
]

# External cognates (word -> [(language, foreign_form, gloss)])
COGNATES: list[tuple[str, str, str, str]] = [
    ("KU-RO", "Etruscan",   "ki-ro? / kuru",      "context-dependent total"),
    ("PA-I-TO", "Linear B",   "pa-i-to",          "Phaistos"),
    ("KU-DO-NI", "Linear B",  "ku-do-ni-jo",      "Kydonia"),
    ("KU-NI-SU", "Linear B",  "ku-ni-su",         "Knossos"),
    ("SU-KI-RI-TA", "Linear B", "su-ki-ri-ta",    "Sybrita"),
    ("SE-TO-I-JA", "Linear B", "se-to-i-ja",      "Seteia"),
    ("I-DA", "Linear B",       "i-da",            "Mt. Ida"),
    ("I-DA-MA-TE", "Greek",    "Idaia Mater",     "Idaian Mother"),
    ("DA-MA-TE", "Greek",      "Damater/Demeter", "Mother Goddess"),
    ("A-TA", "Etruscan",       "ita",             "this/that"),
    ("A-TA", "Eteocretan",     "et",              "demonstrative"),
    ("-SI", "Etruscan",        "-si",             "pertinentive 'for/of'"),
    ("-TI", "Etruscan",        "-thi",            "locative 'at/in'"),
    ("-NA", "Etruscan",        "-na",             "pertinentive II"),
    ("-NA", "Eteocretan",      "-na",             "pertinentive II"),
    ("-TE", "Etruscan",        "-te",             "allative"),
    ("-RE", "Etruscan",        "-e/-ra",          "dative"),
    ("-KE", "Etruscan",        "-ce",             "past tense"),
    ("SI-KA", "Etruscan",      "zic-a",           "inscribed/written"),
    ("MU-RU", "Etruscan",      "mulu",            "dedicated/votive"),
    ("MA-RU", "Etruscan",      "maru",            "priest-magistrate"),
    ("A-I", "Etruscan",        "ais",             "god"),
    ("KA-PA", "Etruscan",      "*capa",           "container/granary"),
    ("A-TA-RE", "Etruscan",    "athre",           "building"),
    ("PA-RE", "Etruscan",      "fler",            "offering"),
    ("TU-RU-SA", "Etruscan",   "turuce",          "gave"),
    ("JA-SA-SA-RA-ME", "Anatolian-Luwian", "ishasara-ma", "the Lady (vocative)"),
    ("A-TA-NA", "Linear B",    "a-ta-na-po-ti-ni-ja", "Lady of Athana"),
    ("KU-RU-KU", "Greek",      "krokos",          "crocus/saffron"),
    ("SA-SA-ME", "Greek",      "sesamon",         "sesame"),
    ("SI-KI-RA", "Greek",      "skilla",          "squill"),
    ("PA-TA-NE", "Greek",      "patane",          "plate/dish"),
    ("PU-KO", "Greek",         "pyrgos",          "tower"),
    ("KO-RU", "Greek",         "korys",           "helmet"),
    ("KA-RO-PA3", "Greek",     "karopa",          "pitcher"),
    ("KA-RO-PA3", "Semitic",   "karpu",           "pitcher"),
    ("SU-PA3-RA", "Semitic",   "spl",             "bowl"),
    ("QA-PA3", "Semitic",      "qp",              "container"),
    ("KI-DA-RO", "Linear B",   "ki-da-ro",        "personal name"),
    ("DI-KI-TE", "Linear B",   "di-ka-ta",        "Mt. Dikte"),
    ("KA-A-SI-TE", "Greek",    "kassiteros",      "tin (later)"),
]

# Deities and their proposed identifications
DEITIES: list[tuple[str, str, list[str]]] = [
    ("Lady (ishasara)",       "JA-SA-SA-RA-ME / A-SA-SA-RA / SA-SA-RA-ME",
     ["JA-SA-SA-RA-ME", "KA-NA"]),
    ("Mother Idaia",          "I-DA-MA-TE / DA-MA-TE",
     ["I-DA-MA-TE", "DA-MA-TE", "I-DA"]),
    ("Athena (proto)",        "A-TA-NA",
     ["A-TA-NA"]),
    ("god (general)",         "A-I",
     ["A-I"]),
    ("KA-NA (?)",             "KA-NA -- divine name candidate",
     ["KA-NA"]),
    ("Mt. Dikte (epithet)",   "JA-DI-KI-TU",
     ["DI-KI-TE"]),
]

# Curated periods info (chronology)
PERIOD_INFO: dict[str, str] = {
    "MMIA":   "Middle Minoan IA (~2050-1900 BCE)",
    "MMII":   "Middle Minoan II (~1900-1750 BCE)",
    "MMIIIA": "Middle Minoan IIIA (~1750-1700 BCE)",
    "MMIII":  "Middle Minoan III (~1750-1675 BCE)",
    "MMIIIB": "Middle Minoan IIIB (~1700-1675 BCE)",
    "LMIA":   "Late Minoan IA (~1675-1600 BCE)",
    "LMI":    "Late Minoan I (~1675-1450 BCE)",
    "LMIB":   "Late Minoan IB (~1600-1450 BCE)",
    "LBI":    "Late Bronze I (~1675-1600 BCE)",
    "LMIIIA": "Late Minoan IIIA (~1450-1300 BCE)",
    "Geometric": "Geometric (Eteocretan, ~900-600 BCE)",
    "Unknown":   "Period unknown",
}

# --------------------------------------------------------------------- helpers

def lookup_word_in_index(form: str, word_index: dict) -> list[tuple[str, int]]:
    """Try every plausible spelling of `form` against the word_index."""
    for v in norm_variants(form):
        if v in word_index:
            return word_index[v]
    return []


# --------------------------------------------------------------------- graph construction

def build_graph() -> tuple[nx.MultiDiGraph, dict]:
    print("[1/8] Loading indexes ...")
    word_index   = jload(INDEXES / "word_index.json")
    inscr_index  = jload(INDEXES / "inscription_index.json")
    site_index   = jload(INDEXES / "site_index.json")
    period_index = jload(INDEXES / "period_index.json")
    scribe_index = jload(INDEXES / "scribe_index.json")
    logo_index   = jload(INDEXES / "logogram_index.json")
    site_comm    = jload(INDEXES / "site_commodity.json")
    stats        = jload(INDEXES / "stats.json")

    G = nx.MultiDiGraph()
    meta = {
        "stats_corpus": stats,
        "n_glossary":  len(GLOSSARY),
        "n_hypotheses": len(HYPOTHESES),
        "n_evidence":  len(EVIDENCE),
        "n_cognates":  len(COGNATES),
    }

    # ------------------------------------------------------------ inscriptions
    print(f"[2/8] Adding {len(inscr_index)} INSCRIPTION nodes ...")
    for iid, rec in inscr_index.items():
        G.add_node(
            f"INS:{iid}",
            kind="INSCRIPTION",
            id=iid,
            site=rec.get("site", "") or "",
            support=rec.get("support", "") or "",
            scribe=rec.get("scribe", "") or "",
            period=rec.get("context", "") or "",
            findspot=rec.get("findspot", "") or "",
            n_tokens=rec.get("n_tokens", 0),
        )

    # ------------------------------------------------------------ sites
    print(f"[3/8] Adding {len(site_index)} SITE nodes ...")
    for site, ids in site_index.items():
        G.add_node(
            f"SITE:{site}",
            kind="SITE",
            id=site,
            inscription_count=len(ids),
        )
        for iid in ids:
            if f"INS:{iid}" in G:
                G.add_edge(f"INS:{iid}", f"SITE:{site}", relation="found-at")

    # ------------------------------------------------------------ periods
    print(f"[4/8] Adding {len(period_index)} PERIOD nodes ...")
    for period, ids in period_index.items():
        G.add_node(
            f"PERIOD:{period}",
            kind="PERIOD",
            id=period,
            description=PERIOD_INFO.get(period, ""),
            inscription_count=len(ids),
        )
        for iid in ids:
            if f"INS:{iid}" in G:
                G.add_edge(f"INS:{iid}", f"PERIOD:{period}", relation="dated-to")

    # ------------------------------------------------------------ scribes (only those with > 0 inscriptions)
    print(f"[5/8] Adding scribe nodes ...")
    n_scribes_added = 0
    for scribe, ids in scribe_index.items():
        if not scribe:
            continue
        sid = f"SCRIBE:{scribe}"
        G.add_node(sid, kind="SCRIBE", id=scribe, inscription_count=len(ids))
        n_scribes_added += 1
        for iid in ids:
            if f"INS:{iid}" in G:
                G.add_edge(f"INS:{iid}", sid, relation="written-by")
    meta["n_scribe_nodes"] = n_scribes_added

    # ------------------------------------------------------------ commodities + site-commodity
    print(f"[6/8] Adding {len(logo_index)} COMMODITY nodes ...")
    for logo, ids in logo_index.items():
        cid = f"COM:{logo}"
        G.add_node(
            cid,
            kind="COMMODITY",
            id=logo,
            gloss=COMMODITY_GLOSS.get(logo, ""),
            attestations=len(set(ids)),
        )
        for iid in set(ids):
            if f"INS:{iid}" in G:
                G.add_edge(f"INS:{iid}", cid, relation="mentions")

    for site, comm in site_comm.items():
        for c, count in comm.items():
            if f"SITE:{site}" in G and f"COM:{c}" in G:
                G.add_edge(f"SITE:{site}", f"COM:{c}",
                           relation="associated-with", count=int(count))

    # ------------------------------------------------------------ words from the curated glossary
    print(f"[7/8] Adding {len(GLOSSARY)} curated WORD nodes + meanings ...")
    word_node_count = 0
    for form, meaning, tier, evidence_summary, scripts in GLOSSARY:
        atts = lookup_word_in_index(form, word_index)
        wid = f"WORD:{form}"
        G.add_node(
            wid,
            kind="WORD",
            id=form,
            tier=tier,
            attestation_count=len(atts),
            evidence_summary=evidence_summary,
            sources=scripts,
        )
        word_node_count += 1
        # WORD --attests-on--> INSCRIPTION
        seen_ins = set()
        for iid, _pos in atts:
            if iid in seen_ins:
                continue
            seen_ins.add(iid)
            if f"INS:{iid}" in G:
                G.add_edge(wid, f"INS:{iid}", relation="attests-on")
        # WORD --has-meaning--> MEANING
        meaning_id = f"MEAN:{meaning}"
        G.add_node(meaning_id, kind="MEANING", id=meaning, tier=tier)
        G.add_edge(wid, meaning_id, relation="has-meaning",
                   tier=tier, summary=evidence_summary)
        # WORD --evidenced-by--> SCRIPT
        for s in scripts:
            sid = f"SCRIPT:{s}"
            if sid not in G:
                G.add_node(sid, kind="SCRIPT", id=s)
            G.add_edge(wid, sid, relation="evidenced-by")
    meta["n_word_nodes"] = word_node_count

    # ------------------------------------------------------------ deities
    for label, surface, words in DEITIES:
        did = f"DEITY:{label}"
        G.add_node(did, kind="DEITY", id=label, surface=surface)
        for w in words:
            wid = f"WORD:{w}"
            if wid in G:
                G.add_edge(wid, did, relation="identified-with")

    # ------------------------------------------------------------ external cognates
    for w, lang, foreign, gloss in COGNATES:
        wid = f"WORD:{w}"
        if wid not in G:
            continue
        eid = f"EXT:{lang}:{foreign}"
        G.add_node(eid, kind="EXTERNAL", id=foreign, language=lang, gloss=gloss)
        G.add_edge(wid, eid, relation="cognate-with", language=lang, gloss=gloss)

    # ------------------------------------------------------------ hypotheses
    for hid, h in HYPOTHESES.items():
        G.add_node(
            f"HYP:{hid}",
            kind="HYPOTHESIS",
            id=hid,
            label=h["label"],
            description=h["description"],
            prior_R25=h["prior_R25"],
            posterior_R25=h["posterior_R25"],
            scorecard=h["scorecard"],
            verdict=h["verdict"],
        )

    # ------------------------------------------------------------ evidence
    print(f"[8/8] Adding {len(EVIDENCE)} EVIDENCE nodes + edges ...")
    for ev in EVIDENCE:
        eid = f"EV:{ev['id']}"
        G.add_node(
            eid,
            kind="EVIDENCE",
            id=ev["id"],
            label=ev["label"],
            summary=ev["summary"],
            rigor=ev["rigor"],
            p=ev["p"],
            scripts=ev["scripts"],
        )
        for h in ev["supports"]:
            if f"HYP:{h}" in G:
                G.add_edge(f"HYP:{h}", eid, relation="supported-by",
                           rigor=ev["rigor"], p=ev["p"])
        for h in ev["contra"]:
            if f"HYP:{h}" in G:
                G.add_edge(f"HYP:{h}", eid, relation="contradicted-by",
                           rigor=ev["rigor"], p=ev["p"])
        for s in ev["scripts"]:
            sid = f"SCRIPT:{s}"
            if sid not in G:
                G.add_node(sid, kind="SCRIPT", id=s)
            G.add_edge(eid, sid, relation="cited-by")

    return G, meta


# --------------------------------------------------------------------- analysis

def analyse_graph(G: nx.MultiDiGraph) -> dict:
    """Compute structural statistics and interesting paths."""
    print("[+] Computing centralities ...")
    # collapse to simple undirected for centrality (easier to interpret)
    U = nx.Graph()
    for u, v, _ in G.edges(keys=True):
        if U.has_edge(u, v):
            U[u][v]["weight"] += 1
        else:
            U.add_edge(u, v, weight=1)
    for n, attrs in G.nodes(data=True):
        if n in U:
            U.nodes[n].update(attrs)
        else:
            U.add_node(n, **attrs)

    deg_cent = nx.degree_centrality(U)

    # Sample-based betweenness (full betweenness on 7000+ nodes is slow);
    # k=200 sample is enough for ranking.
    n_nodes = U.number_of_nodes()
    print(f"    -> {n_nodes} nodes, {U.number_of_edges()} edges")
    if n_nodes > 0:
        k_sample = min(200, n_nodes)
        bet_cent = nx.betweenness_centrality(U, k=k_sample, seed=42)
    else:
        bet_cent = {}

    # eigenvector centrality on the largest component
    try:
        eig_cent = nx.eigenvector_centrality_numpy(U, max_iter=1000)
    except Exception:
        eig_cent = {n: 0.0 for n in U.nodes()}

    # PageRank
    try:
        pr_cent = nx.pagerank(U, max_iter=300, alpha=0.85)
    except Exception:
        pr_cent = {n: 0.0 for n in U.nodes()}

    # Communities (greedy modularity)
    print("[+] Detecting communities (greedy modularity) ...")
    try:
        from networkx.algorithms.community import greedy_modularity_communities
        comms = list(greedy_modularity_communities(U))
    except Exception as exc:
        print(f"    community detection failed: {exc}")
        comms = []
    comm_membership: dict[str, int] = {}
    for i, c in enumerate(comms):
        for n in c:
            comm_membership[n] = i

    # Path lengths: shortest path from each WORD to closest HYPOTHESIS
    print("[+] Computing word -> hypothesis path lengths ...")
    words = [n for n, a in G.nodes(data=True) if a.get("kind") == "WORD"]
    hyps  = [n for n, a in G.nodes(data=True) if a.get("kind") == "HYPOTHESIS"]
    word_to_hyp_distance: dict[str, dict[str, int]] = {}
    for w in words:
        try:
            lengths = nx.single_source_shortest_path_length(U, w, cutoff=8)
            word_to_hyp_distance[w] = {h: lengths[h] for h in hyps if h in lengths}
        except Exception:
            word_to_hyp_distance[w] = {}

    # Most-cited evidence (which scripts get referenced most?)
    script_citations: Counter = Counter()
    for n, a in G.nodes(data=True):
        if a.get("kind") in ("EVIDENCE", "WORD"):
            for s in a.get("scripts", a.get("sources", []) or []):
                script_citations[s] += 1

    # Degree per kind
    kind_degree: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for n, deg in U.degree():
        kind = G.nodes[n].get("kind", "?")
        kind_degree[kind].append((n, deg))
    for k in kind_degree:
        kind_degree[k].sort(key=lambda t: -t[1])

    # Hub-and-spoke: mean and max degree per kind
    hub_stats: dict[str, dict[str, float]] = {}
    for kind, lst in kind_degree.items():
        degs = [d for _, d in lst]
        if not degs:
            continue
        hub_stats[kind] = {
            "n": len(degs),
            "mean": sum(degs) / len(degs),
            "max": max(degs),
            "top5": [(n, d) for n, d in lst[:5]],
            "gini": gini(degs),
        }

    # Connected components on the simple undirected graph
    components = list(nx.connected_components(U))
    components.sort(key=len, reverse=True)

    # Hypothesis evidence balance
    hyp_balance = {}
    for h in hyps:
        sup, con = 0, 0
        for u, v, k, d in G.edges(h, keys=True, data=True):
            r = d.get("relation")
            if r == "supported-by":
                sup += 1
            elif r == "contradicted-by":
                con += 1
        hyp_balance[h] = {"supports": sup, "contradicts": con}

    return {
        "deg_cent": deg_cent,
        "bet_cent": bet_cent,
        "eig_cent": eig_cent,
        "pr_cent": pr_cent,
        "communities": comms,
        "comm_membership": comm_membership,
        "word_to_hyp_distance": word_to_hyp_distance,
        "script_citations": script_citations,
        "kind_degree": kind_degree,
        "hub_stats": hub_stats,
        "components": components,
        "hyp_balance": hyp_balance,
        "U": U,
    }


def gini(xs: list[int]) -> float:
    """Compute Gini coefficient for inequality of node degrees."""
    if not xs:
        return 0.0
    xs = sorted(xs)
    n = len(xs)
    s = sum(xs)
    if s == 0:
        return 0.0
    g = sum((2 * (i + 1) - n - 1) * x for i, x in enumerate(xs))
    return g / (n * s)


# --------------------------------------------------------------------- writers

def write_json(G: nx.MultiDiGraph, meta: dict, anal: dict):
    print(f"[w] Writing {OUT_JSON.name}")
    nodes = []
    for n, a in G.nodes(data=True):
        nd = dict(a)
        nd["id"] = n
        nd["degree_centrality"] = round(anal["deg_cent"].get(n, 0.0), 6)
        nd["betweenness"] = round(anal["bet_cent"].get(n, 0.0), 6)
        nd["pagerank"] = round(anal["pr_cent"].get(n, 0.0), 6)
        nd["community"] = anal["comm_membership"].get(n, -1)
        nodes.append(nd)
    edges = []
    for u, v, k, d in G.edges(keys=True, data=True):
        e = dict(d)
        e["source"] = u
        e["target"] = v
        e["key"] = k
        edges.append(e)
    out = {
        "metadata": {
            **meta,
            "n_total_nodes": G.number_of_nodes(),
            "n_total_edges": G.number_of_edges(),
            "n_components": len(anal["components"]),
            "n_communities": len(anal["communities"]),
        },
        "nodes": nodes,
        "edges": edges,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"     -> {len(nodes)} nodes, {len(edges)} edges")


def write_results_txt(G: nx.MultiDiGraph, meta: dict, anal: dict):
    print(f"[w] Writing {OUT_TXT.name}")

    lines: list[str] = []
    p = lines.append

    p("=" * 80)
    p("LINEAR A KNOWLEDGE GRAPH - SUMMARY")
    p("=" * 80)
    p("")
    p(f"  Total nodes  : {G.number_of_nodes()}")
    p(f"  Total edges  : {G.number_of_edges()}")
    p(f"  Components   : {len(anal['components'])}  (largest: {len(anal['components'][0]) if anal['components'] else 0})")
    p(f"  Communities  : {len(anal['communities'])}")
    p("")
    p("CORPUS STATS")
    p("-" * 80)
    cs = meta["stats_corpus"]
    for k, v in cs.items():
        p(f"  {k:25s} : {v}")
    p(f"  Glossary entries (curated)  : {meta['n_glossary']}")
    p(f"  Hypotheses                  : {meta['n_hypotheses']}")
    p(f"  Evidence pieces             : {meta['n_evidence']}")
    p(f"  Cross-language cognates     : {meta['n_cognates']}")
    p("")

    # ----- nodes per kind
    kind_count: Counter = Counter(a["kind"] for _, a in G.nodes(data=True))
    p("NODES BY KIND")
    p("-" * 80)
    for kind, c in kind_count.most_common():
        p(f"  {kind:15s} : {c}")
    p("")

    # ----- edges per relation
    rel_count: Counter = Counter()
    for _, _, _, d in G.edges(keys=True, data=True):
        rel_count[d.get("relation", "?")] += 1
    p("EDGES BY RELATION")
    p("-" * 80)
    for r, c in rel_count.most_common():
        p(f"  {r:25s} : {c}")
    p("")

    # ----- hub-and-spoke statistics
    p("HUB-AND-SPOKE STATISTICS PER KIND")
    p("-" * 80)
    p(f"  {'kind':15s} {'n':>5s} {'mean':>8s} {'max':>5s} {'gini':>6s}   top-3 hubs")
    for kind, st in sorted(anal["hub_stats"].items(), key=lambda kv: -kv[1]["max"]):
        top = ", ".join(f"{n.split(':',1)[1][:30]}({d})" for n, d in st["top5"][:3])
        p(f"  {kind:15s} {st['n']:>5d} {st['mean']:>8.2f} {st['max']:>5d} "
          f"{st['gini']:>6.3f}   {top}")
    p("")
    p("  Interpretation: high Gini -> heavy concentration on a few hubs;")
    p("  low Gini -> evenly distributed.  The picture mixes:")
    p("   - SITE:Haghia Triada is the dominant hub (most inscriptions).")
    p("   - HYPOTHESIS:H2_Tyrsenian_areal collects the most evidence edges.")
    p("   - EVIDENCE nodes are mid-degree (each typically supports/contradicts ~2-3 hypotheses).")
    p("   - WORD nodes are heavy-tailed: a few (KU-RO, *301, JA-SA-SA-RA-ME) carry most")
    p("     attestations; most are hapax-style with degree ~2-3.")
    p("")

    # ----- hypothesis evidence balance
    p("HYPOTHESIS EVIDENCE BALANCE")
    p("-" * 80)
    p(f"  {'hypothesis':35s} {'support':>8s} {'contra':>7s}  posterior  verdict")
    for hid, b in sorted(anal["hyp_balance"].items(),
                          key=lambda kv: -kv[1]["supports"]):
        h = G.nodes[hid]
        post = h.get("posterior_R25", 0.0)
        if post is None:
            post = 0.0
        verdict = h.get("verdict", "")
        p(f"  {h.get('label','')[:35]:35s} {b['supports']:>8d} {b['contradicts']:>7d}   "
          f"{post*100:>6.2f}%   {verdict[:30]}")
    p("")

    # ----- top central nodes
    p("MOST CENTRAL NODES (degree centrality, top 25 overall)")
    p("-" * 80)
    top = sorted(anal["deg_cent"].items(), key=lambda kv: -kv[1])[:25]
    for n, c in top:
        kind = G.nodes[n].get("kind", "?")
        p(f"  {n[:50]:50s} kind={kind:11s} deg_c={c:.4f}")
    p("")

    p("MOST CENTRAL NODES BY PAGE-RANK (top 25)")
    p("-" * 80)
    top_pr = sorted(anal["pr_cent"].items(), key=lambda kv: -kv[1])[:25]
    for n, c in top_pr:
        kind = G.nodes[n].get("kind", "?")
        p(f"  {n[:50]:50s} kind={kind:11s} pr={c:.5f}")
    p("")

    p("MOST CENTRAL NODES BY BETWEENNESS (top 25)")
    p("-" * 80)
    top_bet = sorted(anal["bet_cent"].items(), key=lambda kv: -kv[1])[:25]
    for n, c in top_bet:
        kind = G.nodes[n].get("kind", "?")
        p(f"  {n[:50]:50s} kind={kind:11s} betw={c:.5f}")
    p("")
    p("  Note: betweenness measures bridging.  WORDs and SITEs that bridge")
    p("  evidence nets to hypothesis nets show up here -- these are the")
    p("  'pivot' tokens whose interpretation has the highest leverage")
    p("  over the whole knowledge graph.")
    p("")

    # ----- top WORD nodes
    p("MOST CENTRAL WORD NODES (top 20)")
    p("-" * 80)
    word_dc = sorted(
        ((n, c) for n, c in anal["deg_cent"].items()
         if G.nodes[n].get("kind") == "WORD"),
        key=lambda kv: -kv[1])[:20]
    for n, c in word_dc:
        a = G.nodes[n]
        p(f"  {n[5:].ljust(20)} tier={a.get('tier','?'):11s} "
          f"att={a.get('attestation_count',0):>4d} deg_c={c:.4f}")
    p("")

    # ----- top SITE nodes
    p("MOST CENTRAL SITE NODES (top 15)")
    p("-" * 80)
    site_dc = sorted(
        ((n, c) for n, c in anal["deg_cent"].items()
         if G.nodes[n].get("kind") == "SITE"),
        key=lambda kv: -kv[1])[:15]
    for n, c in site_dc:
        a = G.nodes[n]
        p(f"  {n[5:].ljust(30)} inscr={a.get('inscription_count',0):>4d} deg_c={c:.4f}")
    p("")

    # ----- top COMMODITY nodes
    p("MOST CENTRAL COMMODITY NODES (top 15)")
    p("-" * 80)
    com_dc = sorted(
        ((n, c) for n, c in anal["deg_cent"].items()
         if G.nodes[n].get("kind") == "COMMODITY"),
        key=lambda kv: -kv[1])[:15]
    for n, c in com_dc:
        a = G.nodes[n]
        p(f"  {n[4:].ljust(15)} {a.get('gloss',''):35s} att={a.get('attestations',0):>4d} deg_c={c:.4f}")
    p("")

    # ----- communities
    p(f"COMMUNITIES (greedy modularity, top 15 by size)")
    p("-" * 80)
    for i, c in enumerate(anal["communities"][:15]):
        kind_dist = Counter(G.nodes[n].get("kind", "?") for n in c)
        sample = sorted(
            ((n, anal["deg_cent"].get(n, 0)) for n in c),
            key=lambda kv: -kv[1])[:5]
        p(f"  Community {i:2d}  size={len(c):>5d}  kinds={dict(kind_dist)}")
        p("    representative nodes:")
        for n, _ in sample:
            p(f"      - {n}")
    p("")

    # ----- script citations
    p("MOST-CITED SOURCE SCRIPTS (top 25 by total references in graph)")
    p("-" * 80)
    for s, c in anal["script_citations"].most_common(25):
        p(f"  {s.ljust(40)} : {c}")
    p("")

    # ----- WORD -> HYPOTHESIS shortest paths
    p("SHORTEST PATH FROM EACH WORD TO ITS CLOSEST HYPOTHESIS")
    p("-" * 80)
    pairs = []
    for w, ds in anal["word_to_hyp_distance"].items():
        if not ds:
            continue
        h, d = min(ds.items(), key=lambda kv: kv[1])
        pairs.append((w, h, d))
    pairs.sort(key=lambda t: (t[2], t[0]))
    n_show = 30
    p(f"  Showing closest {n_show} (then bottom 10):")
    for w, h, d in pairs[:n_show]:
        wd = G.nodes[w]
        hh = G.nodes[h]
        p(f"  {w[5:]:25s} -> {hh.get('label','?')[:35]:35s} (length={d}, tier={wd.get('tier','?')})")
    p("")
    p("  Furthest words from any hypothesis:")
    for w, h, d in pairs[-10:][::-1]:
        wd = G.nodes[w]
        p(f"  {w[5:]:25s} -> closest H @ length {d} (tier={wd.get('tier','?')})")
    p("")

    # ----- example multi-hop paths (storytelling)
    p("INTERESTING MULTI-HOP PATHS")
    p("-" * 80)
    examples = [
        ("WORD:KU-RO", "HYP:H2_Tyrsenian_areal"),
        ("WORD:JA-SA-SA-RA-ME", "HYP:H2_Tyrsenian_areal"),
        ("WORD:I-DA-MA-TE", "HYP:H_Pre_Greek_substrate"),
        ("WORD:SI-KA", "HYP:H1_Tyrsenian_genetic"),
        ("WORD:KA-NA", "HYP:H4_Hurro_Urartian"),
        ("SITE:Haghia Triada", "HYP:H2_Tyrsenian_areal"),
        ("WORD:*301", "HYP:H2_Tyrsenian_areal"),
        ("COM:OLE", "HYP:H2_Tyrsenian_areal"),
    ]
    for src, tgt in examples:
        if src not in G or tgt not in G:
            continue
        try:
            path = nx.shortest_path(anal["U"], src, tgt)
            label = " -> ".join(_pretty(G, n) for n in path)
            p(f"  {src} ===> {tgt}")
            p(f"     {label}")
        except nx.NetworkXNoPath:
            p(f"  {src} ===> {tgt}    [NO PATH]")
        except Exception as exc:
            p(f"  {src} ===> {tgt}    [error: {exc}]")
    p("")

    # ----- hubs and concentration
    p("CONCENTRATION ANALYSIS")
    p("-" * 80)
    p("  Are findings concentrated on a few hub nodes or distributed?")
    for kind in ("INSCRIPTION", "SITE", "COMMODITY", "WORD", "HYPOTHESIS",
                 "EVIDENCE", "SCRIPT", "DEITY", "EXTERNAL"):
        if kind in anal["hub_stats"]:
            st = anal["hub_stats"][kind]
            label = "concentrated" if st["gini"] > 0.6 else "distributed"
            p(f"  {kind:13s}: gini={st['gini']:.3f}  n={st['n']:>4d}  mean_deg={st['mean']:.2f}  -> {label}")
    p("")
    p("  Reading: SITE/SCRIPT show very high gini (one or two giant nodes).")
    p("  HYPOTHESIS / EVIDENCE / WORD are more evenly populated.")
    p("")

    # ----- top word triangles (word -> meaning -> evidence chain)
    p("KNOWLEDGE GRAPH FACTS - SAMPLE READINGS")
    p("-" * 80)
    p("  These are graph-derived facts in subject-relation-object form.")
    p("")
    sample_words_for_facts = [
        "KU-RO", "PA-I-TO", "JA-SA-SA-RA-ME", "I-DA-MA-TE", "MU-RU",
        "SI-KA", "A-TA", "*301",
    ]
    for w in sample_words_for_facts:
        wid = f"WORD:{w}"
        if wid not in G:
            continue
        a = G.nodes[wid]
        p(f"  {w}  [tier={a['tier']}]")
        for u, v, _k, d in G.edges(wid, keys=True, data=True):
            r = d.get("relation", "")
            if r == "has-meaning":
                p(f"     -- has meaning -> {v[5:]}")
            elif r == "evidenced-by":
                p(f"     -- evidenced by -> {v[7:]}")
            elif r == "cognate-with":
                p(f"     -- cognate with -> [{d.get('language','?')}] {v.split(':',2)[-1]} ({d.get('gloss','')})")
            elif r == "identified-with":
                p(f"     -- identified with -> {v[6:]}")
            elif r == "attests-on":
                pass  # too many; summarised in attestation_count
        p(f"     -- attests on {a['attestation_count']} inscription(s)")
        p("")

    # ----- save
    with open(OUT_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def _pretty(G: nx.MultiDiGraph, n: str) -> str:
    a = G.nodes.get(n, {})
    kind = a.get("kind", "?")
    if kind == "WORD":
        return f"WORD:{a.get('id', '?')}"
    if kind == "MEANING":
        return f"MEANING:'{a.get('id','?')}'"
    if kind == "EVIDENCE":
        return f"EV:{a.get('id','?')}"
    if kind == "HYPOTHESIS":
        return f"HYP:{a.get('label','?')}"
    if kind == "SITE":
        return f"SITE:{a.get('id','?')}"
    if kind == "COMMODITY":
        return f"COM:{a.get('id','?')}"
    if kind == "EXTERNAL":
        return f"EXT[{a.get('language','?')}]:{a.get('id','?')}"
    if kind == "INSCRIPTION":
        return f"INS:{a.get('id','?')}"
    if kind == "DEITY":
        return f"DEITY:{a.get('id','?')}"
    return n


# --------------------------------------------------------------------- HTML viz

HTML_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Linear A Knowledge Graph</title>
<script src="https://d3js.org/d3.v7.min.js"></script>
<style>
  body { margin:0; font-family: -apple-system, system-ui, sans-serif;
         background:#0c0d10; color:#e8e8e8; }
  #toolbar { position:fixed; top:8px; left:8px; right:8px; z-index:10;
             padding:8px 10px; background:rgba(0,0,0,0.55);
             border-radius:8px; box-shadow:0 2px 6px rgba(0,0,0,0.4);
             display:flex; gap:10px; align-items:center; flex-wrap:wrap; }
  #toolbar label { font-size:12px; color:#bbb; }
  #toolbar input[type="search"] { width:220px; padding:5px 8px;
             border-radius:4px; border:1px solid #444; background:#1a1c20;
             color:#eee; }
  #info { position:fixed; right:10px; top:60px; bottom:10px;
          width:340px; padding:10px 12px; background:rgba(20,22,28,0.92);
          border:1px solid #333; border-radius:8px; overflow:auto;
          font-size:12.5px; }
  #info h2 { margin:0 0 6px; font-size:14px; color:#fff; }
  #info p  { margin:4px 0; line-height:1.4; }
  #info .kind { display:inline-block; padding:1px 6px; border-radius:8px;
                font-size:11px; font-weight:600; color:#222; }
  .legend { font-size:11px; color:#aaa; }
  .legend span { display:inline-block; padding:1px 6px; border-radius:8px;
                 margin-right:4px; color:#222; font-weight:600; }
  svg { width:100vw; height:100vh; cursor:grab; }
  svg:active { cursor:grabbing; }
  .link { stroke-opacity:0.30; }
  .link.support     { stroke:#3aa56e; }
  .link.contradicts { stroke:#d05050; }
  .link.has-meaning { stroke:#7ad0ff; }
  .link.attests-on  { stroke:#ffb060; }
  .link.found-at    { stroke:#a070ff; }
  .link.mentions    { stroke:#888; }
  .link.cognate-with { stroke:#ffd84a; stroke-dasharray:4 3; }
  .node circle { stroke:#000; stroke-width:1px; }
  .node text { fill:#ddd; font-size:9px; pointer-events:none;
               text-shadow:0 0 4px #000; }
  .node.dim circle { opacity:0.18; }
  .node.dim text   { opacity:0.18; }
  .link.dim        { opacity:0.05; }
</style>
</head>
<body>
<div id="toolbar">
  <strong style="color:#fff;">Linear A Knowledge Graph</strong>
  <label>filter:
  <select id="kindFilter">
    <option value="all">all kinds</option>
    <option>WORD</option><option>HYPOTHESIS</option><option>EVIDENCE</option>
    <option>INSCRIPTION</option><option>SITE</option><option>COMMODITY</option>
    <option>SCRIPT</option><option>DEITY</option><option>EXTERNAL</option>
    <option>MEANING</option>
  </select>
  </label>
  <label>tier:
  <select id="tierFilter">
    <option value="all">all tiers</option>
    <option>Confirmed</option><option>High</option><option>Moderate</option>
    <option>Speculative</option><option>Functional</option>
  </select>
  </label>
  <input id="search" type="search" placeholder="search id / label">
  <span class="legend">
    <span style="background:#7fd06f">WORD</span>
    <span style="background:#ff8888">HYPOTHESIS</span>
    <span style="background:#ffd84a">EVIDENCE</span>
    <span style="background:#a070ff">INSCRIPTION</span>
    <span style="background:#cca070">SITE</span>
    <span style="background:#9be3ff">COMMODITY</span>
    <span style="background:#ddaaff">DEITY</span>
    <span style="background:#aaaaaa">SCRIPT</span>
    <span style="background:#dddddd">EXTERNAL</span>
    <span style="background:#999">MEANING</span>
  </span>
</div>
<div id="info">
  <h2>Hover or click a node</h2>
  <p>__N_NODES__ nodes &middot; __N_EDGES__ edges &middot; __N_COMMUNITIES__ communities.</p>
  <p>Drag to pan, scroll to zoom. Click a node to pin focus on its 1-hop
  neighbourhood (click again to release).</p>
</div>
<svg></svg>
<script>
const data = __DATA__;

const KIND_COLORS = {
  WORD:        "#7fd06f",
  HYPOTHESIS:  "#ff8888",
  EVIDENCE:    "#ffd84a",
  INSCRIPTION: "#a070ff",
  SITE:        "#cca070",
  COMMODITY:   "#9be3ff",
  DEITY:       "#ddaaff",
  SCRIPT:      "#aaaaaa",
  EXTERNAL:    "#dddddd",
  MEANING:     "#999999",
  PERIOD:      "#445566",
  SCRIBE:      "#7799bb",
};

// We focus the visualisation on the smaller "interpretation" subgraph:
// drop INSCRIPTION nodes (1721 of them) and their direct attachments,
// keep WORD/HYPOTHESIS/EVIDENCE/SITE/COMMODITY/DEITY/SCRIPT/EXTERNAL/MEANING.
const KEEP = new Set(["WORD","HYPOTHESIS","EVIDENCE","SITE","COMMODITY",
                      "DEITY","SCRIPT","EXTERNAL","MEANING"]);
const nodes = data.nodes.filter(n => KEEP.has(n.kind));
const idset = new Set(nodes.map(n => n.id));
const links = data.edges
  .filter(e => idset.has(e.source) && idset.has(e.target))
  .map(e => ({source:e.source, target:e.target,
              relation:e.relation, weight:1}));

const svg = d3.select("svg");
const W = window.innerWidth, H = window.innerHeight;

const g = svg.append("g");
svg.call(d3.zoom().scaleExtent([0.15, 5])
   .on("zoom", e => g.attr("transform", e.transform)));

const link = g.append("g")
  .selectAll("line")
  .data(links).enter().append("line")
  .attr("class", d => "link " + d.relation)
  .attr("stroke-width", 0.7);

const node = g.append("g")
  .selectAll("g.node")
  .data(nodes).enter().append("g")
  .attr("class", "node");

const NODE_R = d => {
  if (d.kind === "HYPOTHESIS") return 14;
  if (d.kind === "EVIDENCE")   return 7;
  if (d.kind === "WORD") {
    const t = d.tier;
    if (t === "Confirmed")   return 9;
    if (t === "High")        return 7;
    if (t === "Moderate")    return 6;
    if (t === "Speculative") return 5;
    return 4;
  }
  if (d.kind === "SITE")       return 8 + Math.min(8, Math.log2((d.inscription_count||1)+1));
  if (d.kind === "COMMODITY")  return 5 + Math.min(6, Math.log2((d.attestations||1)+1));
  if (d.kind === "DEITY")      return 8;
  if (d.kind === "SCRIPT")     return 3;
  if (d.kind === "EXTERNAL")   return 4;
  if (d.kind === "MEANING")    return 3;
  return 4;
};

node.append("circle")
   .attr("r", NODE_R)
   .attr("fill", d => KIND_COLORS[d.kind] || "#ccc");

node.append("title")
   .text(d => `${d.kind}: ${d.id}` +
              (d.label ? " (" + d.label + ")" : "") +
              (d.tier  ? " [" + d.tier + "]"  : ""));

node.append("text")
   .attr("dy", "0.35em")
   .attr("dx", d => NODE_R(d) + 2)
   .text(d => labelFor(d));

function labelFor(d){
  if (d.kind === "HYPOTHESIS") return d.label;
  if (d.kind === "EVIDENCE")   return d.label;
  if (d.kind === "WORD") return d.id;
  if (d.kind === "SITE") return d.id;
  if (d.kind === "COMMODITY") return d.id;
  if (d.kind === "DEITY") return d.id;
  if (d.kind === "EXTERNAL") return "[" + (d.language||"") + "] " + d.id;
  if (d.kind === "MEANING") return "'" + (d.id||"").slice(0,30) + "'";
  return "";
}

const sim = d3.forceSimulation(nodes)
  .force("charge", d3.forceManyBody().strength(d => d.kind==="HYPOTHESIS" ? -260 : -55))
  .force("link",   d3.forceLink(links).id(d => d.id)
                     .distance(d => d.relation==="has-meaning" ? 30 :
                                    d.relation==="evidenced-by" ? 60 :
                                    d.relation==="cognate-with" ? 80 :
                                    d.relation==="supported-by" ? 60 :
                                    d.relation==="contradicted-by" ? 60 :
                                    50)
                     .strength(0.45))
  .force("center", d3.forceCenter(W/2, H/2))
  .force("collide", d3.forceCollide().radius(d => NODE_R(d) + 2))
  .alphaDecay(0.018)
  .on("tick", ticked);

function ticked(){
  link
    .attr("x1", d => d.source.x).attr("y1", d => d.source.y)
    .attr("x2", d => d.target.x).attr("y2", d => d.target.y);
  node.attr("transform", d => `translate(${d.x},${d.y})`);
}

node.call(d3.drag()
  .on("start", (e,d) => { if(!e.active) sim.alphaTarget(0.3).restart(); d.fx=d.x; d.fy=d.y; })
  .on("drag",  (e,d) => { d.fx=e.x; d.fy=e.y; })
  .on("end",   (e,d) => { if(!e.active) sim.alphaTarget(0); d.fx=null; d.fy=null; }));

const info = document.getElementById("info");
let pinned = null;
function show(d){
  let html = `<h2><span class="kind" style="background:${KIND_COLORS[d.kind]||'#ccc'}">${d.kind}</span> ${d.id}</h2>`;
  if (d.label) html += `<p><b>${d.label}</b></p>`;
  if (d.summary) html += `<p>${d.summary}</p>`;
  if (d.description) html += `<p>${d.description}</p>`;
  if (d.tier) html += `<p>Tier: <b>${d.tier}</b></p>`;
  if (d.attestation_count !== undefined) html += `<p>Attestations: ${d.attestation_count}</p>`;
  if (d.attestations !== undefined) html += `<p>Attestations: ${d.attestations}</p>`;
  if (d.inscription_count !== undefined) html += `<p>Inscriptions: ${d.inscription_count}</p>`;
  if (d.gloss) html += `<p>Gloss: ${d.gloss}</p>`;
  if (d.language) html += `<p>Language: ${d.language}</p>`;
  if (d.posterior_R25 !== undefined && d.posterior_R25 !== null && d.posterior_R25 > 0)
    html += `<p>Posterior P(H | E) = ${(d.posterior_R25*100).toFixed(2)}%</p>`;
  if (d.scorecard) html += `<p>Scorecard: ${d.scorecard}/35</p>`;
  if (d.verdict) html += `<p>Verdict: <i>${d.verdict}</i></p>`;
  if (d.rigor) html += `<p>Rigor: ${d.rigor}</p>`;
  if (d.p !== undefined && d.p !== null) html += `<p>p / BF: ${d.p}</p>`;
  if (d.scripts) html += `<p>Source scripts: ${d.scripts.join(', ')}</p>`;
  if (d.sources) html += `<p>Source scripts: ${d.sources.join(', ')}</p>`;
  if (d.evidence_summary) html += `<p>${d.evidence_summary}</p>`;
  html += `<p>degree centrality: ${(d.degree_centrality||0).toFixed(4)}<br>`;
  html += `betweenness: ${(d.betweenness||0).toFixed(4)}<br>`;
  html += `pagerank: ${(d.pagerank||0).toFixed(4)}<br>`;
  html += `community: ${d.community>=0 ? d.community : '-'}</p>`;
  info.innerHTML = html;
}

node.on("mouseover", (e,d) => { if(!pinned) show(d); })
    .on("click", (e,d) => {
      if (pinned && pinned.id === d.id) { pinned = null; clearFocus(); return; }
      pinned = d; show(d); focus(d);
    });

function focus(d){
  const neighbours = new Set([d.id]);
  links.forEach(l => {
    if (l.source.id === d.id) neighbours.add(l.target.id);
    if (l.target.id === d.id) neighbours.add(l.source.id);
  });
  node.classed("dim", n => !neighbours.has(n.id));
  link.classed("dim", l => !(neighbours.has(l.source.id) && neighbours.has(l.target.id)));
}
function clearFocus(){
  node.classed("dim", false);
  link.classed("dim", false);
}

// filters
function applyFilters(){
  const k = document.getElementById("kindFilter").value;
  const t = document.getElementById("tierFilter").value;
  const q = document.getElementById("search").value.trim().toLowerCase();
  node.classed("dim", n => {
    if (k !== "all" && n.kind !== k) return true;
    if (t !== "all" && (n.tier || "") !== t) return true;
    if (q && !((n.id||"").toLowerCase().includes(q) ||
               (n.label||"").toLowerCase().includes(q))) return true;
    return false;
  });
  link.classed("dim", l => {
    return d3.select(`g.node`).filter(n => n.id===l.source.id).classed("dim") ||
           d3.select(`g.node`).filter(n => n.id===l.target.id).classed("dim");
  });
}
["kindFilter","tierFilter","search"].forEach(id =>
  document.getElementById(id).addEventListener("input", applyFilters)
);
</script>
</body>
</html>
"""


def write_html(G: nx.MultiDiGraph, meta: dict, anal: dict):
    print(f"[w] Writing {OUT_HTML.name}")
    nodes = []
    keep = {"WORD", "HYPOTHESIS", "EVIDENCE", "SITE", "COMMODITY",
            "DEITY", "SCRIPT", "EXTERNAL", "MEANING"}
    for n, a in G.nodes(data=True):
        if a.get("kind") not in keep:
            continue
        nd = {**a, "id": n}
        # convert sets/anything non-json-able
        for k, v in list(nd.items()):
            if isinstance(v, (set, tuple)):
                nd[k] = list(v)
        nd["degree_centrality"] = round(anal["deg_cent"].get(n, 0.0), 6)
        nd["betweenness"] = round(anal["bet_cent"].get(n, 0.0), 6)
        nd["pagerank"] = round(anal["pr_cent"].get(n, 0.0), 6)
        nd["community"] = anal["comm_membership"].get(n, -1)
        nodes.append(nd)
    edges = []
    keep_ids = {n["id"] for n in nodes}
    for u, v, _k, d in G.edges(keys=True, data=True):
        if u in keep_ids and v in keep_ids:
            edges.append({"source": u, "target": v, **{kk: vv for kk, vv in d.items()}})

    payload = {"nodes": nodes, "edges": edges}
    html = (HTML_TEMPLATE
            .replace("__N_NODES__", str(G.number_of_nodes()))
            .replace("__N_EDGES__", str(G.number_of_edges()))
            .replace("__N_COMMUNITIES__", str(len(anal["communities"])))
            .replace("__DATA__", json.dumps(payload, ensure_ascii=False)))
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"     -> {len(nodes)} viz nodes, {len(edges)} viz edges")


# --------------------------------------------------------------------- main

def main():
    G, meta = build_graph()
    anal = analyse_graph(G)
    write_json(G, meta, anal)
    write_results_txt(G, meta, anal)
    write_html(G, meta, anal)
    print("[done]")


if __name__ == "__main__":
    main()
