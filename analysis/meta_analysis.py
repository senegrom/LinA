"""
META-ANALYSIS OF THE LINEAR A PROJECT
=====================================

Ranks every result file by:
  - Its KEY FINDING (one-line takeaway)
  - Its STATISTICAL ROBUSTNESS (does it survive scrutiny?)
  - Its CONTRIBUTION to decipherment (does it help us read more?)
  - Its REPLICABILITY (can someone verify it?)

Outputs:
  - meta_analysis_results.txt   (full ranked report)
  - MASTER_INDEX.md             (updated alphabetical index with ranking)

Run with:
    source /d/PyEnv/312/Scripts/activate
    python E:/OneDrive/Coding/LinA/analysis/meta_analysis.py

The catalogue below is curated manually from each *_results.txt file:
the script does not auto-summarise text, since most analyses bury
their key finding in 200-600 lines of explanation. Tier and
robustness assignments are human judgements made after reading the
full corpus of results during the write-up.
"""

from __future__ import annotations

import datetime as _dt
import io
import os
import sys
from dataclasses import dataclass, field
from typing import List, Optional

# ---------------------------------------------------------------- paths
ROOT = r"E:\OneDrive\Coding\LinA"
ANA = os.path.join(ROOT, "analysis")
RESULTS_PATH = os.path.join(ANA, "meta_analysis_results.txt")
MASTER_INDEX_PATH = os.path.join(ANA, "MASTER_INDEX.md")

# ---------------------------------------------------------------- model
@dataclass(frozen=False)
class Analysis:
    name: str                   # script basename, no extension
    purpose: str                # 1-line scope
    key_finding: str            # 1-line takeaway
    tier: str                   # A / B / C / D / E
    robustness: int             # 0-10 (how well does it survive scrutiny)
    contribution: int           # 0-10 (how much it helps read the corpus)
    replicability: int          # 0-10 (deterministic? data available?)
    notes: str = ""             # caveats, contradictions
    redundant_with: List[str] = field(default_factory=list)
    contradicts: List[str] = field(default_factory=list)

    def has_results(self) -> bool:
        return os.path.exists(os.path.join(ANA, f"{self.name}_results.txt"))

    @property
    def impact(self) -> int:
        """Combined score for ranking; higher = more important to read."""
        return self.robustness * 2 + self.contribution * 2 + self.replicability

    @property
    def tier_label(self) -> str:
        return {
            "A": "TIER A (Definitive)",
            "B": "TIER B (Strong support)",
            "C": "TIER C (Methodology)",
            "D": "TIER D (Negative result)",
            "E": "TIER E (Speculative)",
        }[self.tier]


# ---------------------------------------------------------------- catalogue
# Robustness, contribution, replicability all on 0-10 scale.
# Scoring rubric used while rating:
#   robustness    : did the claim survive red-team / null-baseline / FDR?
#                   10 = arithmetic-proven, 8 = passes BH-FDR, 6 = strong
#                   single test, 4 = suggestive, 2 = anecdotal, 0 = refuted.
#   contribution  : does it let us read more of the corpus?
#                   10 = decipherment of frequent term, 7 = grammatical
#                   scaffolding, 5 = useful onomastics, 3 = niche, 0 = none.
#   replicability : deterministic + corpus-only + reproducible from script?
#                   10 = pure deterministic count, 8 = bootstrap with seed,
#                   6 = parameter-sensitive, 4 = manual hand-curation,
#                   2 = qualitative.

ANALYSES: List[Analysis] = [
    # --------------------------------------------------------------- TIER A
    Analysis(
        "comprehensive_glossary",
        "5-tier definitive Minoan glossary",
        "71 entries spanning Confirmed (13) to Functional (22). Covers ~65% of corpus tokens.",
        tier="A", robustness=8, contribution=10, replicability=10,
        notes="The single most useful reference document for reading any Linear A inscription.",
        redundant_with=["vocabulary_synthesis", "vocabulary_expansion"],
    ),
    Analysis(
        "improved_parser",
        "KU-RO arithmetic verification on tablets",
        "KU-RO = 'total' is arithmetically PROVEN (6/25 simple tablets verify exactly, p=0.001).",
        tier="A", robustness=10, contribution=10, replicability=10,
        notes="Decipherment by arithmetic is the gold standard. KU-RO is one of only TWO words proven this way (the other is the related KI-RO 'deficit').",
    ),
    Analysis(
        "ml_family_classifier",
        "Vocabulary-free phonotactic ML classifier",
        "Linear A is closest to Tyrsenian (Eteocretan/Lemnian) in 90-100% of bootstrap resamples; Hurrian ranks last 10/10. Phonotactic finding only.",
        tier="A", robustness=8, contribution=7, replicability=10,
        notes="Independent of any cognate hypothesis. The 'phonotactic' qualifier matters: this proves type-similarity, not genetic relation.",
    ),
    Analysis(
        "red_team_review",
        "Adversarial stress-test of every major claim",
        "Headline 'Minoan is Tyrsenian' demoted to 3-4/10. Many specific cognates pass within-corpus null but not random-language null.",
        tier="A", robustness=10, contribution=8, replicability=8,
        notes="The most important single document for calibrating confidence. ALL FUTURE WORK SHOULD CITE THIS.",
    ),
    Analysis(
        "significance_testing",
        "Holm/BH-FDR-corrected p-values for all quantitative claims",
        "8 of 14 claims survive BH-FDR. KU-RO arithmetic, Phaistos sign-02, hapax ratio, Pre-Greek 21/259, NA-SI double marking all robust. Etruscan 24/88 lexical FAILS (p=0.85).",
        tier="A", robustness=10, contribution=8, replicability=10,
        notes="The official statistical scorecard. Cite this whenever a claim is challenged.",
    ),
    Analysis(
        "tyrsenian_evidence_aggregation",
        "Complete Tyrsenian case-file (34 entries)",
        "3 Very-Strong + 15 Strong + 9 Moderate + 3 Suggestive + 3 Weakness lines. The prosecutorial summary.",
        tier="A", robustness=7, contribution=10, replicability=8,
        notes="The single best entry-point if you want to know WHAT is being claimed. Read alongside red_team_review for the rebuttal.",
    ),
    Analysis(
        "numeric_systems",
        "Full Minoan numeric/metrology decipherment",
        "1297 integers, 292 fractions; mixed base-10 + base-60 metrology fully understood. Max attested: 3000.",
        tier="A", robustness=10, contribution=10, replicability=10,
        notes="Numerals are the second-most-deciphered layer of Linear A after logograms.",
    ),
    Analysis(
        "commodity_grades",
        "80 compound logograms decoded by context",
        "OLE oil hierarchy +U > +DI > +MI > +KI > +E grade ranking; all major commodities (GRA, OLE, VIN, etc.) have known meanings.",
        tier="A", robustness=9, contribution=10, replicability=10,
        notes="With KU-RO and numerals, this is the third pillar of admin tablet readability.",
    ),

    # --------------------------------------------------------------- TIER B
    Analysis(
        "morphology_strip",
        "Systematic affix stripping",
        "20% of word tokens carry a recognised suffix; 17% a prefix. Ritual texts 2x more suffixed than admin.",
        tier="B", robustness=8, contribution=8, replicability=10,
        notes="The morphological scaffolding of Minoan. Foundation for almost every grammar claim.",
        redundant_with=["prefix_paradigm", "deep_word_paradigm"],
    ),
    Analysis(
        "pertinentive_network",
        "The -SI pertinentive suffix network",
        "36 -SI tokens, 28 stems; -SI/-TI alternation parallels Etruscan pertinentive/locative.",
        tier="B", robustness=8, contribution=7, replicability=10,
        notes="Strong individual claim. -SI:-TI alternation is the cleanest grammar-level Tyrsenian parallel.",
    ),
    Analysis(
        "place_network",
        "Place-name administrative network",
        "HT 86/95 share 6 place names = same district, different records (assessments vs receipts).",
        tier="B", robustness=10, contribution=8, replicability=10,
        notes="Pure distributional analysis with no language-family commitments. Clean evidence.",
        redundant_with=["tablet_pairs"],
    ),
    Analysis(
        "etruscan_dedicatory",
        "Etruscan dedication formula parallels",
        "15 Etruscan dedications analysed; 7 structural isomorphisms with Linear A libation formula slot-for-slot.",
        tier="B", robustness=6, contribution=8, replicability=8,
        notes="Strong isomorphism but a structural argument, not a lexical one. Best read alongside formula_significance.",
    ),
    Analysis(
        "personal_name_structure",
        "Minoan onomastics",
        "476 candidate names; -NA gentilicium pattern matches Etruscan style.",
        tier="B", robustness=8, contribution=7, replicability=10,
    ),
    Analysis(
        "deep_word_paradigm",
        "Stem-paradigm reconstruction",
        "9 productive stems with 3+ affix combinations (KA-NA, *301, SA-SA-RA, etc.).",
        tier="B", robustness=6, contribution=8, replicability=10,
        notes="Note: significance_testing finds 22 stems at p=0.054 (NOT quite significant after correction). Demote claim accordingly.",
        redundant_with=["prefix_paradigm", "morphology_strip"],
    ),
    Analysis(
        "tablet_translations",
        "10 HT tablets fully annotated",
        "6 arithmetic verifications, name networks, place geography. Concrete reading examples.",
        tier="B", robustness=9, contribution=9, replicability=8,
        notes="The most actionable file: shows what 'reading Linear A' actually looks like.",
    ),
    Analysis(
        "summary_statistics",
        "Definitive corpus numbers",
        "1721 inscriptions, 8600 tokens, 974 unique multi-syl words, 66% glossary coverage.",
        tier="B", robustness=10, contribution=6, replicability=10,
        notes="The corpus census. Cite for any 'how big is Linear A' question.",
    ),
    Analysis(
        "linear_b_parallel",
        "Linear A / Linear B shared vocabulary",
        "37/175 LB words match LA; place names + Athena confirmed; admin-title innovations Greek-only.",
        tier="B", robustness=9, contribution=8, replicability=10,
        notes="The ONLY route to direct 'bilingual' evidence (place names that survived into Greek).",
    ),
    Analysis(
        "ht117_deep",
        "HT117 personnel list deep analysis",
        "17 entries, 5 cross-referenced with other tablets; MA-KA-RI-TE = Etruscan maru.",
        tier="B", robustness=7, contribution=7, replicability=8,
    ),
    Analysis(
        "translatability_index",
        "Per-inscription translatability scoring",
        "1675 inscriptions ranked; 31 fully translatable (score=1.0). Triage tool for further work.",
        tier="B", robustness=8, contribution=7, replicability=10,
    ),
    Analysis(
        "syntax_patterns",
        "Line-level syntax templates",
        "138 line patterns; WLN (Word + Logogram + Number) is the canonical admin entry.",
        tier="B", robustness=9, contribution=7, replicability=10,
    ),
    Analysis(
        "vocabulary_synthesis",
        "5-tier vocabulary compilation",
        "66.4% corpus coverage; 434 personal names identified by position.",
        tier="B", robustness=7, contribution=9, replicability=8,
        notes="Predecessor of comprehensive_glossary; partly superseded.",
        redundant_with=["comprehensive_glossary"],
    ),
    Analysis(
        "phaistos_disc",
        "Phaistos Disc under Tyrsenian framework",
        "Sign 02 word-initial 19/19 (p=2e-14, BH-FDR survives). 7 exact repeats. Form A/B + closing KI-TI colophon.",
        tier="B", robustness=8, contribution=5, replicability=10,
        notes="The 19/19 result is MATHEMATICALLY ROBUST; the Form A/B parallel is suggestive only (n=4).",
        redundant_with=["phaistos_disc_deep"],
    ),
    Analysis(
        "tyrsenian_formula",
        "Formula reinterpreted under Tyrsenian",
        "Form A=dedicatory, Form B=locative; Pyrgi-tablet structural parallel.",
        tier="B", robustness=6, contribution=7, replicability=8,
        notes="See significance_testing D1: 4/4 coherence p=0.004 raw, but n=4 limits power. Supports the framework but not over-strong.",
    ),
    Analysis(
        "admin_tyrsenian",
        "Tyrsenian reading of admin vocabulary",
        "SI-KA = 'inscribed' (Etr. zic-a), 6x on nodules - strongest single match.",
        tier="B", robustness=6, contribution=6, replicability=10,
        notes="The SI-KA finding survives within-corpus null (p=0.013 by red-team) but not the random-family null. Demote per red-team.",
    ),
    Analysis(
        "etruscan_comparison",
        "Etruscan vocabulary + morphology comparison",
        "Tyrsenian beats Hurrian on every morphological test; lexical evidence weak.",
        tier="B", robustness=6, contribution=7, replicability=8,
    ),
    Analysis(
        "scribe_analysis",
        "Scribal hand analysis",
        "102 scribes; 51 substantive; 42 spelling variants; 3 commodity specialists.",
        tier="B", robustness=9, contribution=6, replicability=10,
    ),
    Analysis(
        "scribe_dialect_patterns",
        "Scribal variant-sign preferences",
        "PA/PA2/PA3, RA/RA2 preferences differ by scribe; weak evidence for scribal schools.",
        tier="B", robustness=7, contribution=4, replicability=10,
    ),
    Analysis(
        "fraction_contexts",
        "Fraction usage by commodity/site/support",
        "292 fraction tokens; 1/2 dominant universally; 1/16 and 1/60 for high-value commodities.",
        tier="B", robustness=10, contribution=6, replicability=10,
    ),
    Analysis(
        "ligature_analysis",
        "Compound logogram catalog",
        "142 ligature types, 439 tokens; OLE/GRA/VIN/VIR systems mapped.",
        tier="B", robustness=9, contribution=8, replicability=10,
    ),
    Analysis(
        "semantic_fields",
        "Words clustered by commodity co-occurrence",
        "39.5% semantic coverage; Grain:47, Oil:14, Wine:27, Personnel:28 exclusive words.",
        tier="B", robustness=8, contribution=6, replicability=10,
    ),
    Analysis(
        "metal_inscriptions",
        "Metal-object dedicatory inscriptions",
        "7 inscriptions analysed; female Mother-Goddess cult confirmed in metal votives.",
        tier="B", robustness=7, contribution=6, replicability=8,
    ),
    Analysis(
        "place_suffixes",
        "Place-name ending patterns",
        "32 place candidates; -TO, -SU, -TA, -NA match pre-Greek toponym endings.",
        tier="B", robustness=8, contribution=7, replicability=10,
    ),
    Analysis(
        "gazetteer",
        "Geographic gazetteer of attested toponyms",
        "Place name database with Linear B cross-references and findspots.",
        tier="B", robustness=9, contribution=7, replicability=10,
    ),
    Analysis(
        "formula_significance",
        "Statistical validation of formula coherence",
        "Form A/B coherence raw p=0.004 (n=4 underpowered, Fisher p=0.14).",
        tier="B", robustness=5, contribution=6, replicability=10,
        notes="The 100% coherence claim is real at this n but n=4 is fragile.",
    ),
    Analysis(
        "tablet_pairs",
        "Tablet-pair cross-referencing",
        "11 pairs share 3+ words; HT 86/95 grain district aligns.",
        tier="B", robustness=10, contribution=7, replicability=10,
        redundant_with=["place_network"],
    ),
    Analysis(
        "full_translation_HT31",
        "End-to-end HT31 translation",
        "~65% of HT31 readable: vessel inventory at PU-KO 'tower/warehouse', 3000 *815-PATAQE storage units.",
        tier="B", robustness=7, contribution=8, replicability=8,
        notes="Best worked example of how far a single tablet reading actually goes.",
    ),
    Analysis(
        "formula_full_translation",
        "Pyrgi-style full formula parse",
        "~70% structural parse, ~25% lexical fill on IOZa2.",
        tier="B", robustness=6, contribution=7, replicability=8,
    ),
    Analysis(
        "sasara_investigation",
        "JA-SA-SA-RA-ME divine-name investigation",
        "SA-SA-RA = Anatolian-Luwian ishasara 'Lady'; a TITLE, not a name.",
        tier="B", robustness=6, contribution=8, replicability=8,
        notes="Best religious-vocabulary candidate. The Anatolian source is in tension with the Tyrsenian framework.",
    ),
    Analysis(
        "kana_investigation",
        "KA-NA investigation",
        "13 inscriptions, 10 ritual; KA-NA is at minimum a ritual term, plausibly a divine name/epithet.",
        tier="B", robustness=5, contribution=6, replicability=8,
        notes="Confidence 4/5 in the original analysis is OPTIMISTIC. Best read as 'consistent with divine epithet'.",
    ),
    Analysis(
        "silver_pin_KNZf31",
        "Silver pin KNZf31 deep analysis",
        "Longest non-tablet inscription. 3 -KE past-tense verbs. Hymn/catalogue genre.",
        tier="B", robustness=7, contribution=7, replicability=8,
    ),
    Analysis(
        "phaistos_disc_deep",
        "Phaistos Disc deep follow-up",
        "Extended distributional + paradigm analysis of the Disc; corroborates phaistos_disc.",
        tier="B", robustness=8, contribution=5, replicability=10,
        redundant_with=["phaistos_disc"],
    ),
    Analysis(
        "khania_corpus",
        "Khania subcorpus deep dive",
        "Site-specific lexicon and scribal pattern.",
        tier="B", robustness=8, contribution=5, replicability=10,
    ),
    Analysis(
        "zakros_corpus",
        "Zakros subcorpus deep dive",
        "Zakros lexicon and admin pattern.",
        tier="B", robustness=8, contribution=5, replicability=10,
    ),
    Analysis(
        "thera_deep",
        "Thera/Akrotiri pre-eruption inscriptions",
        "18 inscriptions pre-1628 BCE; KA-A-SI-TE possibly = later Greek kassiteros 'tin'.",
        tier="B", robustness=6, contribution=5, replicability=8,
    ),
    Analysis(
        "cypro_minoan",
        "Cypro-Minoan comparative analysis",
        "5/6 Tyrsenian-hypothesis tests pass on CM corpus; -TI locative dominates 35%.",
        tier="B", robustness=5, contribution=6, replicability=6,
        notes="CM transliteration is itself uncertain, so 'pass' rate is parameter-sensitive.",
    ),
    Analysis(
        "site_signature",
        "Per-site linguistic signatures",
        "12 sites profiled; ritual (-ME/-JA) vs admin (-SI/-TI) suffix profiles differ.",
        tier="B", robustness=8, contribution=6, replicability=10,
    ),
    Analysis(
        "syllabary_gaps",
        "Linear B syllabary gaps filled by A-only signs",
        "JO, QO, WU, ZI gaps identified; *301 -> JO is the strongest candidate.",
        tier="B", robustness=7, contribution=6, replicability=10,
        notes="Inventory-level result; the *301=JO assignment itself is contested (see contradictions).",
    ),
    Analysis(
        "cross_script_signs",
        "AB vs A-only sign comparison",
        "AB signs inherit Linear B values; A-only signs fill the LB gaps.",
        tier="B", robustness=8, contribution=7, replicability=10,
    ),
    Analysis(
        "formula_sequence_mining",
        "Repeated multi-word sequences",
        "15 repeated 2-grams, 3 repeated 3-grams across distinct inscriptions.",
        tier="B", robustness=9, contribution=6, replicability=10,
    ),
    Analysis(
        "bigram_transitions",
        "Syllable bigram phonotactics",
        "795 distinct bigrams; PMI + phonotactic constraint analysis.",
        tier="B", robustness=9, contribution=5, replicability=10,
    ),
    Analysis(
        "open_exploration",
        "Open exploration of unusual patterns",
        "14 incidental observations; archive-specific words at HT-Portico-11; A-TA-I-*301-WA-E variant.",
        tier="B", robustness=6, contribution=6, replicability=8,
    ),
    Analysis(
        "tyrsenian_translations",
        "Best-effort Tyrsenian readings of full inscriptions",
        "Skeleton readings (~30% lexical) of selected libation and admin texts; HT13 arithmetic confirms KU-RO.",
        tier="B", robustness=6, contribution=8, replicability=8,
    ),
    Analysis(
        "inked_inscriptions_deep",
        "Inked Zc / pithos texts deep analysis",
        "Detailed treatment of Zc inked vessels and palaeography parallels.",
        tier="B", robustness=7, contribution=6, replicability=8,
    ),
    Analysis(
        "verb_identification",
        "Verb-paradigm identification",
        "U-NA-(RU-)KA-NA- with -SI/-TI/-JA-SI alternations is the strongest verb-like paradigm; -KE is next-best preterite.",
        tier="B", robustness=5, contribution=7, replicability=8,
        notes="Verb morphology is the largest gap; this provides the best current scaffold.",
    ),
    Analysis(
        "prefix_paradigm",
        "Prefix paradigm analysis",
        "53 productive stems with 2+ prefixes; U-NA-/U-NA-RU- extension on KA-NA.",
        tier="B", robustness=8, contribution=7, replicability=10,
        redundant_with=["morphology_strip"],
    ),
    Analysis(
        "re_suffix_analysis",
        "The -RE suffix investigation",
        "44 -RE words; likely dative/genitive II, matching Etruscan -e/-ra.",
        tier="B", robustness=7, contribution=6, replicability=10,
    ),
    Analysis(
        "vocabulary_expansion",
        "Extended Etruscan vocabulary sweep",
        "5 exact + 5 substring matches; TU-RU-SA, A-RA, PA-RE added as candidates.",
        tier="B", robustness=4, contribution=6, replicability=10,
        notes="Per red-team, TU-RU-SA / A-RA / PA-RE flagged CHANCE-COMPATIBLE. Demote.",
    ),

    # --------------------------------------------------------------- TIER C (Methodology)
    Analysis(
        "swadesh_comparison",
        "Swadesh-list cross-language comparison",
        "Multi-sign matches: 0/149 across 5 languages. NULL RESULT - admin corpus genuinely lacks basic vocab.",
        tier="C", robustness=10, contribution=4, replicability=10,
        notes="Crucial methodological finding: the admin-only corpus blocks Swadesh testing for ANY hypothesis.",
    ),
    Analysis(
        "comparative_method",
        "Formal comparative-method scorecard",
        "Ringe/Campbell/Nichols tests: 4/6 pass, 2/6 fail (basic vocab + cognate count). Verdict: 'probable Tyrsenian affinity'.",
        tier="C", robustness=10, contribution=5, replicability=10,
        notes="The most rigorous external check. Reframes everything as 'not formally demonstrated, areal-or-genetic indeterminate'.",
    ),
    Analysis(
        "etruscan_head_to_head",
        "Head-to-head 11-metric typological comparison",
        "Etruscan is the typologically closest reference (100% bootstrap support) but gap to random-control is MUCH smaller than to a real language pair. Verdict: WEAK AREAL.",
        tier="A", robustness=9, contribution=7, replicability=10,
        notes="Independent confirmation of the ml_family_classifier finding, but with a more skeptical headline: areal not genetic.",
    ),
    Analysis(
        "bayesian_family_inference",
        "Bayesian posterior over language-family hypotheses",
        "P(Tyrsenian-areal) = 94.26%, P(Tyrsenian-genetic) = 2.64%, P(Isolate) = 3.10%. Areal-typological reading dominates.",
        tier="A", robustness=8, contribution=8, replicability=10,
        notes="Formally penalises the unfalsifiable Isolate hypothesis. The posterior is robust across uniform/skeptical/Tyrsenian-friendly priors.",
    ),
    Analysis(
        "hypothesis_scorecard",
        "Final language-family scoring",
        "Tyrsenian best-falsifiable (24/35); Isolate trivially highest (30/35); Hurrian/Semitic/IE rejected.",
        tier="C", robustness=8, contribution=7, replicability=8,
    ),
    Analysis(
        "testable_predictions",
        "15 falsifiable predictions of the Tyrsenian hypothesis",
        "Catalogues what NEW evidence would confirm or refute the framework.",
        tier="C", robustness=8, contribution=4, replicability=10,
    ),
    Analysis(
        "information_theoretic",
        "Information-theoretic measures",
        "Bigram entropy, mutual information, and complexity metrics for Linear A.",
        tier="C", robustness=9, contribution=4, replicability=10,
    ),
    Analysis(
        "hapax_contexts",
        "Hapax legomena context analysis",
        "835 hapax (83.9% of vocabulary) - extreme agglutinative or extreme corpus-incompleteness.",
        tier="C", robustness=10, contribution=4, replicability=10,
        notes="A corpus property, not a decipherment. Heaps's-law confound flagged in significance_testing B3.",
    ),
    Analysis(
        "word_frequency_deep",
        "Comprehensive word frequency analysis",
        "880 unique multi-syl word types; 78% hapax (extraordinarily high).",
        tier="C", robustness=10, contribution=4, replicability=10,
    ),
    Analysis(
        "quantity_histogram",
        "Magic-number / quantity analysis",
        "87.7% of quantities are round numbers; decimal + base-5 dominance.",
        tier="C", robustness=10, contribution=4, replicability=10,
    ),
    Analysis(
        "damage_uncertainty",
        "Tablet damage / preservation analysis",
        "102 pristine, 17 heavily damaged, 78 best study targets.",
        tier="C", robustness=10, contribution=5, replicability=10,
    ),
    Analysis(
        "unsupervised_clustering",
        "Unsupervised clustering of word forms",
        "Clusters identify case-paradigm members and personal-name shapes.",
        tier="C", robustness=8, contribution=5, replicability=10,
    ),
    Analysis(
        "temporal_variation",
        "Chronological variation",
        "5 periods with 10+ inscriptions; LMIB dominates; late POZc1 outlier.",
        tier="C", robustness=8, contribution=4, replicability=10,
    ),
    Analysis(
        "tablet_side_comparison",
        "Double-sided tablet analysis",
        "74 tablet pairs; same-commodity format dominant.",
        tier="C", robustness=9, contribution=5, replicability=10,
    ),
    Analysis(
        "corpus_index",
        "Corpus index utility",
        "Index file builder and validator.",
        tier="C", robustness=10, contribution=3, replicability=10,
    ),
    Analysis(
        "admin_vs_ritual_vocab",
        "Admin vs ritual vocabulary contrast",
        "584 admin-only vs 184 ritual-only words; register differentiation confirmed.",
        tier="C", robustness=9, contribution=5, replicability=10,
    ),
    Analysis(
        "script_form_comparison",
        "Sign-form palaeography comparison",
        "Sign-shape variation across scribes and periods.",
        tier="C", robustness=8, contribution=4, replicability=8,
    ),
    Analysis(
        "negative_space",
        "Words/patterns absent from the corpus",
        "Inventory of expected-but-absent items (Etruscan numbers, deity names).",
        tier="C", robustness=9, contribution=4, replicability=10,
    ),
    Analysis(
        "reduplication_compounding",
        "Reduplication and compounding patterns",
        "Catalogue of reduplicated stems and compound forms.",
        tier="C", robustness=8, contribution=5, replicability=10,
    ),
    Analysis(
        "overseas_inscriptions",
        "Inscriptions found outside Crete",
        "Geographic survey of LA exports (Thera, Kea, mainland).",
        tier="C", robustness=9, contribution=5, replicability=10,
    ),
    Analysis(
        "textile_vocabulary",
        "Textile-domain vocabulary",
        "TELA-class compounds and likely textile terms.",
        tier="C", robustness=7, contribution=5, replicability=10,
    ),

    # --------------------------------------------------------------- TIER D (Refutations)
    Analysis(
        "hurrian",
        "Systematic Hurrian grammar tests",
        "8 tests: phonology/morphology compatible BUT lexicon + numbers REFUTE Hurrian hypothesis.",
        tier="D", robustness=9, contribution=6, replicability=10,
    ),
    Analysis(
        "hurrian_lexical",
        "87-word Hurrian lexical sweep",
        "Top matches all collapse to multi-spelling-expansion artifact (significance_testing C3 p=1.00).",
        tier="D", robustness=10, contribution=4, replicability=10,
        notes="Per significance_testing: the 75/87 'match rate' is null - >19 spellings per source word floods the search space.",
    ),
    Analysis(
        "admin_hurrian",
        "Hurrian reading of admin vocabulary",
        "Most Hurrian etymologies for admin terms refuted under controlled tests.",
        tier="D", robustness=9, contribution=4, replicability=10,
    ),
    Analysis(
        "number_words",
        "Cross-language number-word search",
        "6/10 Hurrian numbers and 7/10 Etruscan numbers ABSENT - strong against both family hypotheses on numerals.",
        tier="D", robustness=10, contribution=5, replicability=10,
    ),
    Analysis(
        "etruscan_full_sweep",
        "Full 191-word Etruscan vocabulary sweep",
        "Numbers absent, deity names absent; only morphology and a handful of cognates remain. The honest test that motivated red-team.",
        tier="D", robustness=8, contribution=6, replicability=10,
    ),
    Analysis(
        "foreign_loans",
        "Foreign-loanword candidates",
        "Hurrian, Anatolian, Semitic, Egyptian loan candidates surveyed; few survive.",
        tier="D", robustness=7, contribution=4, replicability=10,
    ),
    Analysis(
        "mycenaean_loans_reverse",
        "Mycenaean loans IN Linear A reverse-search",
        "Few/no convincing Mycenaean loans into Linear A (chronologically expected: Greek arrives later).",
        tier="D", robustness=8, contribution=4, replicability=10,
    ),

    # --------------------------------------------------------------- TIER E (Speculative)
    Analysis(
        "lemnian_deepcompare",
        "Lemnian deep comparison",
        "Direct LA cognates of Lemnian surface forms (sivai, avis, sialchvis) NOT found. Morphology compatible only.",
        tier="E", robustness=4, contribution=5, replicability=8,
    ),
    Analysis(
        "proto_tyrsenian",
        "Proto-Tyrsenian reconstruction",
        "MU-RU/mulu confirmed as best lexical cognate; Kaminia stele compared.",
        tier="E", robustness=4, contribution=6, replicability=8,
    ),
    Analysis(
        "eteocretan_backread",
        "Eteocretan-to-Linear-A back-reading",
        "I-NA-I-DA on IOZa11 plus tuprmerieia-DU-PU2-RE link. Both rest on single-attestation alignments.",
        tier="E", robustness=3, contribution=5, replicability=6,
        notes="Red-team flags Eteocretan as formally unclassified - any Eteocretan bridge is speculative.",
    ),
    Analysis(
        "cretan_hieroglyphic",
        "Cretan Hieroglyphic vs Linear A",
        "~20% sign sharing; CH likely parent script (c.2100-1700 BCE); Arkalochori axe is the bridge artifact.",
        tier="E", robustness=6, contribution=5, replicability=8,
    ),
    Analysis(
        "sign301_joreading",
        "Test *301 = JO hypothesis",
        "*301 = JO is 'PROBABLE 70-80%%' under syllabary-gap + phonotactic + Pre-Greek criteria.",
        tier="E", robustness=4, contribution=5, replicability=8,
        notes="CONTRADICTS sign301_brute_force which scores TI > JO.",
        contradicts=["sign301_brute_force"],
    ),
    Analysis(
        "sign301_brute_force",
        "Brute-force *301 phonetic-value test",
        "TI scores HIGHEST (composite 185) but TI is a NEGATIVE CONTROL (already filled). JO ranks 2nd, only modestly above null mean.",
        tier="E", robustness=7, contribution=4, replicability=10,
        notes="Honest verdict: *301 = JO is the best of the gap-filling candidates but evidence is modest. Disagrees with sign301_joreading's 70-80%% claim.",
        contradicts=["sign301_joreading"],
    ),
    Analysis(
        "sign301",
        "Sign *301 distributional analysis",
        "*301 is 4th most frequent sign (290x); 82% standalone on nodules.",
        tier="C", robustness=10, contribution=5, replicability=10,
        notes="Pure distribution; agrees with both readings about the sign's importance.",
    ),
    Analysis(
        "other_Aonly_signs",
        "Other A-only sign distributions",
        "*306, *307, *308, *315, *810 distributional profiles.",
        tier="C", robustness=9, contribution=4, replicability=10,
    ),
    Analysis(
        "formula_translation",
        "First-pass formula translation attempt",
        "23 published proposals reviewed; A-TA-I as 'attai/father' tested.",
        tier="E", robustness=4, contribution=5, replicability=6,
    ),
    Analysis(
        "b",
        "Phonological statistics",
        "a=40%, o=6% vowel distribution; consonant frequency; word length.",
        tier="C", robustness=10, contribution=5, replicability=10,
    ),
    Analysis(
        "af",
        "Structural parsing + co-occurrence network",
        "Tablet structure header/entry/total + word co-occurrence network.",
        tier="C", robustness=9, contribution=6, replicability=10,
    ),
    Analysis(
        "c",
        "Libation-formula paradigm extraction",
        "36 formula inscriptions segmented into 6 positions; Form A/B alternation discovered here.",
        tier="C", robustness=7, contribution=7, replicability=8,
        notes="The original paradigm-discovery analysis. n=4 limit is documented in formula_significance.",
    ),
    Analysis(
        "d",
        "Pre-Greek substrate matching",
        "259 Pre-Greek etyma tested; 21 strong matches with semantic context (significance_testing C2 p=8.9e-08, FDR-survives).",
        tier="C", robustness=8, contribution=6, replicability=8,
    ),
]

# ---------------------------------------------------------------- helpers
def by_tier(tier: str) -> List[Analysis]:
    return [a for a in ANALYSES if a.tier == tier]


def write(out: io.StringIO, line: str = "") -> None:
    out.write(line + "\n")


def hr(out: io.StringIO, ch: str = "=", n: int = 80) -> None:
    write(out, ch * n)


# ---------------------------------------------------------------- main report
def write_results_file() -> None:
    out = io.StringIO()
    hr(out)
    write(out, "META-ANALYSIS OF THE LINEAR A PROJECT")
    hr(out)
    write(out, f"Generated: {_dt.datetime.now():%Y-%m-%d %H:%M:%S}")
    write(out, f"Catalogued analyses: {len(ANALYSES)}")
    have_results = [a for a in ANALYSES if a.has_results()]
    write(out, f"Analyses with *_results.txt files: {len(have_results)}")
    write(out)
    write(out, "Each analysis is rated on three 0-10 scales:")
    write(out, "  ROBUSTNESS    - does the claim survive red-team / FDR / null-baseline?")
    write(out, "  CONTRIBUTION  - does it help us READ MORE of the corpus?")
    write(out, "  REPLICABILITY - is the script deterministic and reproducible?")
    write(out)
    write(out, "Tiers (manually assigned after reading the result files):")
    write(out, "  TIER A - DEFINITIVE: red-team-survived, contributing >5%% to corpus understanding")
    write(out, "  TIER B - STRONG SUPPORT: statistically valid but partial")
    write(out, "  TIER C - METHODOLOGY: rigorous but adds no new lexicon")
    write(out, "  TIER D - NEGATIVE RESULT / REFUTATION: rules things out")
    write(out, "  TIER E - SPECULATIVE: interesting but not yet confirmed")
    write(out)

    # ----- single-page decisional summary
    hr(out)
    write(out, "IF YOU READ ONLY 5 RESULT FILES, READ THESE:")
    hr(out)
    must_read = [
        ("comprehensive_glossary",
         "The single best reference. 71 entries spanning Confirmed -> "
         "Functional, covering ~65%% of corpus tokens. Use this whenever "
         "you encounter a Linear A word."),
        ("red_team_review",
         "The adversarial reality check. Demotes 'Minoan is Tyrsenian' to "
         "3-4/10 confidence and identifies which specific cognates are "
         "compatible with chance. Read this BEFORE believing any other "
         "claim in the project."),
        ("significance_testing",
         "The official p-value scorecard. 8 of 14 quantitative claims "
         "survive Holm-Bonferroni and BH-FDR. KU-RO arithmetic, "
         "Phaistos sign-02, Pre-Greek 21/259, hapax ratio survive; "
         "Etruscan 24/88 and Hurrian 75/87 do not."),
        ("tyrsenian_evidence_aggregation",
         "The case-file. 3 Very-Strong + 15 Strong + 9 Moderate + 3 "
         "Suggestive + 3 Weakness lines. The best entry-point if you want "
         "to know WHAT is being argued; pair it with red_team_review for "
         "the rebuttal."),
        ("ml_family_classifier",
         "The independent vocabulary-free typological test. Linear A is "
         "phonotactically closest to Tyrsenian (Eteocretan/Lemnian) in "
         "90-100%% of bootstrap resamples; Hurrian last. Note: this proves "
         "TYPE-similarity, not genetic descent."),
    ]
    for name, why in must_read:
        write(out, f"  - {name}_results.txt")
        write(out, f"      {why}")
        write(out)

    # ----- tier listings
    for tier in ["A", "B", "C", "D", "E"]:
        members = sorted(by_tier(tier), key=lambda a: -a.impact)
        hr(out)
        write(out, f"{members[0].tier_label}  ({len(members)} analyses)")
        hr(out)
        for a in members:
            tag = "[OK]" if a.has_results() else "[no-results]"
            write(out, f"  {a.name} {tag}")
            write(out, f"     PURPOSE   : {a.purpose}")
            write(out, f"     KEY       : {a.key_finding}")
            write(out, f"     SCORES    : robustness={a.robustness}/10  "
                       f"contribution={a.contribution}/10  "
                       f"replicability={a.replicability}/10  (impact={a.impact})")
            if a.notes:
                write(out, f"     NOTES     : {a.notes}")
            if a.redundant_with:
                write(out, f"     REDUNDANT WITH: {', '.join(a.redundant_with)}")
            if a.contradicts:
                write(out, f"     CONTRADICTS  : {', '.join(a.contradicts)}")
            write(out)

    # ----- contradictions
    hr(out)
    write(out, "CONTRADICTIONS BETWEEN ANALYSES")
    hr(out)
    write(out, "Resolved by reading both result files side-by-side. The")
    write(out, "later script (sign301_brute_force) was the more rigorous test,")
    write(out, "so its verdict supersedes earlier confidence claims.")
    write(out)
    write(out, "1. *301 = JO (sign301_joreading)  vs  *301 = (uncertain) (sign301_brute_force)")
    write(out, "   - sign301_joreading.py concludes 'CONFIDENCE: PROBABLE 70-80%%' for *301 = JO.")
    write(out, "   - sign301_brute_force.py runs 16 candidate values + 2 negative controls.")
    write(out, "     Result: TI (a NEGATIVE CONTROL, already filled) scores HIGHEST,")
    write(out, "     JO ranks 2nd, only modestly above the null mean. The brute-force ")
    write(out, "     test's own conclusion: 'treat *301 = JO as the WORKING HYPOTHESIS")
    write(out, "     but do not promote it to a decipherment.'")
    write(out, "   - RESOLUTION: *301 = JO is the best gap-filling candidate but the")
    write(out, "     evidence is modest. Confidence 4-5/10, NOT 70-80%%. The 'PROBABLE'")
    write(out, "     rating in sign301_joreading was over-confident.")
    write(out)
    write(out, "2. 'Productive morphology is real' (deep_word_paradigm)  vs  significance_testing D2 (p=0.054)")
    write(out, "   - deep_word_paradigm reports 9 stems with 3+ affixes as evidence of productivity.")
    write(out, "   - significance_testing D2 finds 22 productive stems against permutation null = 19.4")
    write(out, "     (p=0.054). This is BORDERLINE and FAILS Holm-Bonferroni.")
    write(out, "   - RESOLUTION: 'Linear A has productive morphology' is plausible, not proven.")
    write(out, "     The agglutinative typology argument is real (hapax ratio is robust); the")
    write(out, "     specific 'productive stem count' statistic is not.")
    write(out)
    write(out, "3. 'Etruscan lexical cognates are evidence of Tyrsenian' (etruscan_comparison, ")
    write(out, "    vocabulary_expansion, admin_tyrsenian)  vs  significance_testing C1 (p=0.85)")
    write(out, "   - Multiple analyses count Etruscan-Linear-A lexical hits as evidence.")
    write(out, "   - significance_testing C1: 24/88 Etruscan hits is INDISTINGUISHABLE from")
    write(out, "     a random-CV baseline (p=0.85, Cohen's h=-0.10).")
    write(out, "   - red_team_review section 1b: random 'fake-language' forms produce comparable")
    write(out, "     match counts to genuine Etruscan candidates.")
    write(out, "   - RESOLUTION: individual cognates may be genuine but the AGGREGATE match rate")
    write(out, "     is not better than chance. Cite specific cognates as 'plausible'; do NOT")
    write(out, "     cite the count of cognates as evidence.")
    write(out)
    write(out, "4. Form A/B paradigm '100%% coherent' (formula_significance, tyrsenian_formula)")
    write(out, "   vs significance_testing D1 (n=4, raw p=0.004, Fisher p=0.14)")
    write(out, "   - Earlier analyses celebrate '100%% coherence, zero exceptions'.")
    write(out, "   - significance_testing: yes, the binomial p=0.004 is technically significant,")
    write(out, "     BUT n=4 makes the confidence interval extremely wide; Fisher's exact")
    write(out, "     gives p=0.14.")
    write(out, "   - RESOLUTION: the pattern IS directionally supported but UNDERPOWERED.")
    write(out, "     Demote to SUGGESTIVE until at least 10 triple-observations are available.")
    write(out)

    # ----- redundancies
    hr(out)
    write(out, "REDUNDANT ANALYSES")
    hr(out)
    write(out, "The following analyses overlap substantially. If reading for a quick")
    write(out, "overview, pick one from each cluster.")
    write(out)
    clusters = [
        ("Vocabulary compendia (read comprehensive_glossary first)",
         ["comprehensive_glossary", "vocabulary_synthesis", "vocabulary_expansion"]),
        ("Morphology overviews (read morphology_strip first)",
         ["morphology_strip", "prefix_paradigm", "deep_word_paradigm"]),
        ("Tablet pair / district analyses",
         ["place_network", "tablet_pairs"]),
        ("Phaistos Disc treatment",
         ["phaistos_disc", "phaistos_disc_deep"]),
        ("*301 sign value (read sign301_brute_force first - more rigorous)",
         ["sign301", "sign301_joreading", "sign301_brute_force"]),
        ("Word frequency / hapax",
         ["word_frequency_deep", "hapax_contexts", "summary_statistics"]),
        ("Etruscan lexical comparison",
         ["etruscan_comparison", "vocabulary_expansion", "admin_tyrsenian"]),
        ("Hurrian refutations (all four converge)",
         ["hurrian", "hurrian_lexical", "admin_hurrian", "number_words"]),
        ("Formula treatments (all variants of one analysis)",
         ["c", "formula_translation", "formula_full_translation",
          "tyrsenian_formula", "formula_significance", "formula_sequence_mining"]),
    ]
    for label, names in clusters:
        write(out, f"  {label}:")
        for n in names:
            write(out, f"    - {n}")
        write(out)

    # ----- gaps
    hr(out)
    write(out, "OPEN QUESTIONS / GAPS")
    hr(out)
    write(out, "Important questions the project has NOT answered.")
    write(out)
    write(out, "1. VERB CONJUGATION PARADIGM")
    write(out, "   - U-NA-(RU-)KA-NA- + -SI/-TI/-JA-SI is the strongest verb-like paradigm")
    write(out, "     identified (verb_identification.py), but the conjugation grid is")
    write(out, "     missing person/number markers, and -KE may be lexicalised rather")
    write(out, "     than morphological.")
    write(out, "   - No tense/aspect/voice opposition is fully reconstructed.")
    write(out, "   - Required: longer ritual or narrative texts to attest paradigm cells.")
    write(out)
    write(out, "2. SPECIFIC DEITY IDENTIFICATION")
    write(out, "   - JA-SA-SA-RA-ME = 'the Lady' (a TITLE, not a name) per sasara_investigation.")
    write(out, "   - I-DA-MA-TE / DA-MA-TE = 'Mother Ida / Mother Goddess' (proto-Demeter?).")
    write(out, "   - A-TA-NA possibly = Athena (one attestation on ZA9 + LB a-ta-na-po-ti-ni-ja).")
    write(out, "   - KA-NA possibly a divine epithet (kana_investigation, 4/5 stars - probably overconfident).")
    write(out, "   - NO Etruscan deity name (Tinia, Uni, Turan, Fufluns, Maris) appears in Linear A.")
    write(out, "   - Required: a divine theonym dictionary built from epigraphic context, not")
    write(out, "     family-comparison.")
    write(out)
    write(out, "3. BILINGUAL EVIDENCE")
    write(out, "   - NONE exists. No Linear A inscription has a parallel text in any other script.")
    write(out, "   - The closest substitutes are:")
    write(out, "       - Linear B place names that descend from LA (PA-I-TO, KU-DO-NI, ...)")
    write(out, "       - Eteocretan inscriptions (formally unclassified per Duhoux)")
    write(out, "       - Egyptian transcriptions of Cretan names (Keftiu lists, EA 10059)")
    write(out, "   - Required: discovery of a true bilingual. Without one, no decipherment")
    write(out, "     can rise above 'plausible reading'.")
    write(out)
    write(out, "4. SIGN *301 PHONETIC VALUE")
    write(out, "   - 4th most frequent sign (290x). 238 standalone on nodules (logogram?).")
    write(out, "   - Best gap-filling candidate: *301 = JO. Confidence 4-5/10 (not 70-80 as")
    write(out, "     sign301_joreading claims).")
    write(out, "   - Required: a *301-bearing word that also appears in Linear B with a known")
    write(out, "     phonetic value.")
    write(out)
    write(out, "5. PROVENANCE OF MOST CONTENT WORDS")
    write(out, "   - ~65%% of tokens are covered by the comprehensive_glossary (mostly logograms,")
    write(out, "     numbers, place names, and grammar).")
    write(out, "   - The remaining ~35%% are content stems with NO known etymology.")
    write(out, "   - Required: a longer corpus (especially ritual or narrative).")
    write(out)
    write(out, "6. FORMA-A vs FORM-B GRAMMATICAL ALTERNATION")
    write(out, "   - Currently rests on n=4 triple-observations (IOZa2, KOZa1, TLZa1, PKZa11).")
    write(out, "   - Required: 6+ more triple-observed inscriptions to bring the test above")
    write(out, "     significance.")
    write(out)
    write(out, "7. SYSTEMATIC SOUND CORRESPONDENCES")
    write(out, "   - The comparative method demands rules like 'Minoan p : Etruscan f in")
    write(out, "     N independent words'. None are documented (only the post-hoc 'p~f")
    write(out, "     correspondence' invoked once for PA-RE / fler).")
    write(out, "   - Required: a corpus of attested Tyrsenian forms with reconstructed")
    write(out, "     ancestors against which to test sound shifts.")
    write(out)
    write(out, "8. GENETIC vs AREAL CAUSATION")
    write(out, "   - Even in the best case, the morphological overlap with Tyrsenian is")
    write(out, "     consistent with both genetic descent and Aegean Sprachbund diffusion.")
    write(out, "   - The two cannot be separated with the current data.")
    write(out, "   - Required: a 4th Tyrsenian language at intermediate divergence, OR")
    write(out, "     a confident reconstruction of Proto-Tyrsenian against which to test.")
    write(out)
    write(out, "9. ADMINISTRATIVE TERMINOLOGY (HEADERS)")
    write(out, "   - A-DU, JE-DI, DA-QE-RA, PI-TA-KA-SE, KA-U-DE-TA: all transaction headers.")
    write(out, "   - We know their FUNCTION (head of a tablet) but not their MEANING.")
    write(out, "   - Required: parallel comparison with Linear B header words.")
    write(out)

    # ----- scoreboard summary
    hr(out)
    write(out, "TIER COUNTS")
    hr(out)
    for tier in ["A", "B", "C", "D", "E"]:
        members = by_tier(tier)
        write(out, f"  {members[0].tier_label}: {len(members)}")
    write(out, f"  TOTAL CATALOGUED: {len(ANALYSES)}")

    # ----- top by impact
    hr(out)
    write(out, "TOP 15 BY IMPACT (robustness*2 + contribution*2 + replicability)")
    hr(out)
    by_impact = sorted(ANALYSES, key=lambda a: -a.impact)[:15]
    for i, a in enumerate(by_impact, 1):
        write(out, f"  {i:2d}. [{a.tier}] {a.name:<35} impact={a.impact}  "
                   f"(R{a.robustness}/C{a.contribution}/Rep{a.replicability})")
    write(out)

    # ----- bottom by impact (TIER E candidates that should perhaps be retired)
    hr(out)
    write(out, "BOTTOM 10 BY IMPACT (candidates for retirement / archival)")
    hr(out)
    by_impact_low = sorted(ANALYSES, key=lambda a: a.impact)[:10]
    for i, a in enumerate(by_impact_low, 1):
        write(out, f"  {i:2d}. [{a.tier}] {a.name:<35} impact={a.impact}  "
                   f"(R{a.robustness}/C{a.contribution}/Rep{a.replicability})")
    write(out)

    hr(out)
    write(out, "END OF META-ANALYSIS")
    hr(out)

    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        f.write(out.getvalue())
    print(f"Wrote {RESULTS_PATH}")


# ---------------------------------------------------------------- master index
def write_master_index() -> None:
    """Rewrite MASTER_INDEX.md with tiered, scored ranking."""
    out = io.StringIO()
    write(out, "# Linear A Analysis Index")
    write(out)
    write(out, f"This directory contains {len(ANALYSES)} computational analyses of the Linear A corpus.")
    write(out, "Each analysis is a standalone Python script with a matching `*_results.txt` output file.")
    write(out)
    write(out, "Updated by `meta_analysis.py` on "
               f"{_dt.datetime.now():%Y-%m-%d}.")
    write(out)
    write(out, "## How to run")
    write(out)
    write(out, "```bash")
    write(out, "source /d/PyEnv/312/Scripts/activate")
    write(out, "python E:/OneDrive/Coding/LinA/analysis/<script_name>.py")
    write(out, "```")
    write(out)
    write(out, "## Corpus")
    write(out)
    write(out, "- Primary source: `data/lineara.xyz/inscriptions.json` (1,721 inscriptions)")
    write(out, "- Compact export: `data/linear_a_corpus.tsv`")
    write(out, "- Full transliterations: `data/corpus_transliterated.txt`")
    write(out)

    # ----- single-page must-read summary
    write(out, "## If you read only 5 result files")
    write(out)
    write(out, "1. **comprehensive_glossary** - 71-entry definitive glossary (~65% corpus coverage).")
    write(out, "2. **red_team_review** - adversarial reality check; demotes 'Minoan = Tyrsenian' to 3-4/10.")
    write(out, "3. **significance_testing** - Holm/BH-FDR-corrected p-values; 8/14 claims survive.")
    write(out, "4. **tyrsenian_evidence_aggregation** - the case-file (3 Very-Strong + 15 Strong + 9 Moderate + 3 Weakness).")
    write(out, "5. **ml_family_classifier** - vocabulary-free phonotactic test; LA closest to Tyrsenian in 90-100% of resamples.")
    write(out)

    # ----- tiered ranking
    tier_titles = {
        "A": "TIER A - Definitive findings (red-team-survived)",
        "B": "TIER B - Strong supporting findings",
        "C": "TIER C - Methodological contributions",
        "D": "TIER D - Negative results / refutations",
        "E": "TIER E - Speculative / preliminary",
    }
    write(out, "## Tiered ranking")
    write(out)
    write(out, "Tiers are assigned manually after reading every result file. Each entry")
    write(out, "is rated R (Robustness), C (Contribution), Rep (Replicability) on 0-10.")
    write(out)
    for tier in ["A", "B", "C", "D", "E"]:
        members = sorted(by_tier(tier), key=lambda a: -a.impact)
        write(out, f"### {tier_titles[tier]} ({len(members)})")
        write(out)
        write(out, "| Script | Status | Key finding | R | C | Rep |")
        write(out, "|--------|--------|-------------|---|---|-----|")
        for a in members:
            tag = "[OK]" if a.has_results() else "[no-results]"
            kf = a.key_finding.replace("|", "\\|")
            write(out, f"| `{a.name}` | {tag} | {kf} | "
                       f"{a.robustness} | {a.contribution} | {a.replicability} |")
        write(out)

    # ----- contradictions / redundancies
    write(out, "## Known contradictions")
    write(out)
    write(out, "- **`sign301_joreading` vs `sign301_brute_force`**: the earlier joreading")
    write(out, "  script claims *301 = JO at 70-80% confidence; the later brute-force")
    write(out, "  test ranks JO 2nd behind the negative-control TI. Resolution: *301 = JO")
    write(out, "  is the best gap-filling candidate but evidence is modest (4-5/10).")
    write(out, "- **`deep_word_paradigm` vs `significance_testing` D2**: the productive-stem")
    write(out, "  count fails Holm-Bonferroni (p=0.054). The 'productive morphology' claim")
    write(out, "  is plausible but not proven by this statistic.")
    write(out, "- **`etruscan_comparison`/`vocabulary_expansion` vs `significance_testing` C1**:")
    write(out, "  the 24/88 Etruscan match rate is indistinguishable from random CV (p=0.85).")
    write(out, "  Cite specific cognates as plausible; do NOT cite the count as evidence.")
    write(out, "- **`formula_significance` vs `significance_testing` D1**: '100% coherence'")
    write(out, "  has p=0.004 (binomial) but Fisher's p=0.14; n=4 is underpowered.")
    write(out)

    write(out, "## Redundant clusters (read one per cluster)")
    write(out)
    write(out, "- Vocabulary compendia: **`comprehensive_glossary`** > `vocabulary_synthesis` > `vocabulary_expansion`")
    write(out, "- Morphology overview: **`morphology_strip`** > `prefix_paradigm` > `deep_word_paradigm`")
    write(out, "- Tablet pair / district: **`place_network`** ~ `tablet_pairs`")
    write(out, "- Phaistos Disc: **`phaistos_disc`** ~ `phaistos_disc_deep`")
    write(out, "- *301 sign value: **`sign301_brute_force`** (most rigorous) > `sign301_joreading` > `sign301`")
    write(out, "- Etruscan lexical: **`etruscan_full_sweep`** + **`etruscan_comparison`**")
    write(out, "- Hurrian refutations: any one of `hurrian`, `hurrian_lexical`, `admin_hurrian`, `number_words`")
    write(out, "- Formula treatments: `c` -> **`tyrsenian_formula`** -> `formula_full_translation` -> `formula_significance`")
    write(out)

    # ----- gaps
    write(out, "## Open questions / gaps")
    write(out)
    write(out, "1. **Verb conjugation paradigm** - U-NA-(RU-)KA-NA- + -SI/-TI/-JA-SI is the strongest verb-like paradigm; full conjugation grid unattested.")
    write(out, "2. **Specific deity identification** - 'the Lady' (JA-SA-SA-RA-ME) is a title, not a name. No Etruscan deity name appears.")
    write(out, "3. **Bilingual evidence** - NONE exists. Closest substitutes are LB place-name descendants and Egyptian Keftiu lists.")
    write(out, "4. **Sign *301 phonetic value** - JO is best candidate but evidence is modest (4-5/10).")
    write(out, "5. **35% of tokens** still unidentified (content words with no etymology).")
    write(out, "6. **Form A/B paradigm** - n=4 underpowered; needs 6+ more triple-observations.")
    write(out, "7. **Systematic sound correspondences** - none documented; only ad-hoc rules.")
    write(out, "8. **Genetic vs areal** - cannot be separated with current data.")
    write(out, "9. **Admin headers** (A-DU, JE-DI, DA-QE-RA, ...) - function known, meaning unknown.")
    write(out)

    # ----- thematic grouping (kept from old index)
    write(out, "## Thematic grouping")
    write(out)
    write(out, "**Hypothesis testing:**")
    write(out, "- `hurrian`, `hurrian_lexical`, `admin_hurrian`, `number_words` -- Hurrian (REFUTED)")
    write(out, "- `etruscan_comparison`, `etruscan_full_sweep`, `etruscan_dedicatory`, `proto_tyrsenian`, `admin_tyrsenian`, `tyrsenian_formula` -- Tyrsenian (LEADING but morphology-only)")
    write(out, "- `d` -- Pre-Greek substrate")
    write(out, "- `linear_b_parallel` -- Linear B bilingual vocabulary")
    write(out, "- `cypro_minoan` -- Cypro-Minoan comparison")
    write(out, "- `eteocretan_backread` -- Eteocretan descendant comparison (per red-team: weak bridge)")
    write(out, "- `hypothesis_scorecard`, `comparative_method`, `red_team_review`, `significance_testing` -- final aggregations and stress-tests")
    write(out)
    write(out, "**Morphology:**")
    write(out, "- `morphology_strip` -- affix stripping")
    write(out, "- `prefix_paradigm` -- prefix systems")
    write(out, "- `pertinentive_network` -- -SI suffix network")
    write(out, "- `deep_word_paradigm` -- full stem paradigms")
    write(out, "- `re_suffix_analysis` -- the -RE suffix")
    write(out, "- `verb_identification` -- verb-paradigm hunt")
    write(out, "- `place_suffixes`, `personal_name_structure` -- onomastic morphology")
    write(out)
    write(out, "**Formula and ritual:**")
    write(out, "- `c`, `formula_translation`, `formula_full_translation`, `tyrsenian_formula`, `tyrsenian_translations` -- the libation formula")
    write(out, "- `formula_significance`, `formula_sequence_mining` -- quantitative validation")
    write(out, "- `sasara_investigation`, `kana_investigation` -- divine names")
    write(out, "- `metal_inscriptions`, `inked_inscriptions_deep`, `silver_pin_KNZf31` -- dedicatory objects")
    write(out)
    write(out, "**Administrative:**")
    write(out, "- `af`, `improved_parser` -- tablet structure and arithmetic")
    write(out, "- `tablet_pairs`, `tablet_translations`, `ht117_deep` -- specific tablets")
    write(out, "- `place_network`, `gazetteer`, `khania_corpus`, `zakros_corpus`, `overseas_inscriptions` -- geography")
    write(out, "- `scribe_analysis`, `scribe_dialect_patterns` -- scribal hand")
    write(out, "- `commodity_grades`, `ligature_analysis`, `textile_vocabulary`, `semantic_fields` -- commodity logograms")
    write(out, "- `admin_vs_ritual_vocab` -- register contrast")
    write(out)
    write(out, "**Signs and phonology:**")
    write(out, "- `b` -- overall statistics")
    write(out, "- `sign301`, `sign301_joreading`, `sign301_brute_force` -- the key unknown sign")
    write(out, "- `syllabary_gaps`, `cross_script_signs`, `cretan_hieroglyphic`, `script_form_comparison` -- sign inventory")
    write(out, "- `bigram_transitions` -- phonotactics")
    write(out, "- `numeric_systems`, `fraction_contexts`, `quantity_histogram` -- numerals and metrology")
    write(out, "- `other_Aonly_signs` -- the rare signs")
    write(out)
    write(out, "**Meta:**")
    write(out, "- `comprehensive_glossary`, `tyrsenian_evidence_aggregation`, `vocabulary_synthesis`, `vocabulary_expansion` -- compilations")
    write(out, "- `word_frequency_deep`, `summary_statistics`, `hapax_contexts`, `translatability_index`, `damage_uncertainty` -- corpus overview")
    write(out, "- `thera_deep`, `site_signature`, `temporal_variation` -- regional / chronological variation")
    write(out, "- `phaistos_disc`, `phaistos_disc_deep` -- disputed related artifact")
    write(out, "- `unsupervised_clustering`, `ml_family_classifier`, `information_theoretic`, `swadesh_comparison`, `comparative_method`, `negative_space`, `reduplication_compounding`, `open_exploration`, `foreign_loans`, `mycenaean_loans_reverse`, `testable_predictions` -- methodology and rigor")
    write(out)

    write(out, "## Alphabetical detail")
    write(out)
    write(out, "| Script | Tier | Status | Key Finding |")
    write(out, "|--------|------|--------|-------------|")
    for a in sorted(ANALYSES, key=lambda a: a.name):
        tag = "[OK]" if a.has_results() else "[no-results]"
        kf = a.key_finding.replace("|", "\\|")
        write(out, f"| `{a.name}` | {a.tier} | {tag} | {kf} |")
    write(out)

    with open(MASTER_INDEX_PATH, "w", encoding="utf-8") as f:
        f.write(out.getvalue())
    print(f"Wrote {MASTER_INDEX_PATH}")


# ---------------------------------------------------------------- entry
def main() -> int:
    if not os.path.isdir(ANA):
        print(f"ERROR: analysis directory not found: {ANA}", file=sys.stderr)
        return 1

    # quick sanity: how many of our catalogued names have results files?
    missing = [a for a in ANALYSES if not a.has_results()]
    catalogued_names = {a.name for a in ANALYSES}

    # also report any *_results.txt in the directory NOT covered by our catalog
    on_disk = set()
    for fname in os.listdir(ANA):
        if fname.endswith("_results.txt"):
            on_disk.add(fname[: -len("_results.txt")])
    uncatalogued = sorted(on_disk - catalogued_names)

    print(f"Catalogued analyses: {len(ANALYSES)}")
    print(f"  with *_results.txt: {len(ANALYSES) - len(missing)}")
    print(f"  without (no-results): {len(missing)}")
    if missing:
        print("    -> " + ", ".join(a.name for a in missing))
    if uncatalogued:
        print(f"WARNING: {len(uncatalogued)} *_results.txt file(s) on disk not in catalogue:")
        for n in uncatalogued:
            print(f"    -> {n}")

    write_results_file()
    write_master_index()
    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
