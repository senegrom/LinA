"""
META-ANALYSIS v2 OF THE LINEAR A PROJECT  (Round 30 refresh)
============================================================

A complete refresh of the project's master index after 30 rounds and 130+
analyses.  This script supersedes meta_analysis.py (which froze at Round 26
and did not yet know about anatolian_substrate_test, hattic_deep,
ml_revalidation, eteocretan_full_audit, neolithic_substrate_test, etc).

Responsibilities
----------------

1.  SCAN  the analysis/ directory for every *.py and *_results.txt.
2.  EXTRACT the leading docstring (purpose / key finding / round) from each
    script.
3.  ROUND-TAG each script using a curated map (round_added) plus a fallback
    based on docstring headers.
4.  STATUS each entry as STILL_RELEVANT / SUPERSEDED / REFUTED based on the
    catalogue + a list of contradictions.
5.  RE-TIER all analyses against the current best understanding of the
    project (5-tier scheme: A definitive / B strong / C methodology /
    D refutation / E speculative-or-superseded).
6.  REGENERATE  MASTER_INDEX.md from this catalogue, replacing the prior
    version.
7.  GENERATE  TIMELINE.md narrating the evolution of the project's
    main thesis across all 30 rounds.
8.  WRITE  meta_analysis_v2_results.txt with the full ranked report,
    contradictions section, and the must-read top-10.

Run:

    source /d/PyEnv/312/Scripts/activate
    python E:/OneDrive/Coding/LinA/analysis/meta_analysis_v2.py
"""

from __future__ import annotations

import datetime as _dt
import io
import os
import re
import sys
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Tuple

# ---------------------------------------------------------------- paths
ROOT = r"E:\OneDrive\Coding\LinA"
ANA = os.path.join(ROOT, "analysis")
RESULTS_PATH = os.path.join(ANA, "meta_analysis_v2_results.txt")
MASTER_INDEX_PATH = os.path.join(ANA, "MASTER_INDEX.md")
TIMELINE_PATH = os.path.join(ROOT, "TIMELINE.md")

UTF8 = "utf-8"

# ---------------------------------------------------------------- model

# Tier names used everywhere in the report.
TIER_NAME = {
    "A": "TIER A (Definitive)",
    "B": "TIER B (Strong support)",
    "C": "TIER C (Methodology)",
    "D": "TIER D (Refutation)",
    "E": "TIER E (Speculative / Superseded)",
}

STATUS_RELEVANT = "STILL_RELEVANT"
STATUS_SUPERSEDED = "SUPERSEDED"
STATUS_REFUTED = "REFUTED"


@dataclass
class Analysis:
    name: str                       # script basename, no extension
    purpose: str                    # 1-line scope
    key_finding: str                # 1-line takeaway
    tier: str                       # A / B / C / D / E
    robustness: int                 # 0-10 (does it survive scrutiny?)
    contribution: int               # 0-10 (does it help us read more?)
    replicability: int              # 0-10 (deterministic? data available?)
    round_added: int                # round number when first written
    status: str = STATUS_RELEVANT   # STILL_RELEVANT / SUPERSEDED / REFUTED
    notes: str = ""
    redundant_with: List[str] = field(default_factory=list)
    contradicts: List[str] = field(default_factory=list)
    superseded_by: List[str] = field(default_factory=list)

    @property
    def has_results(self) -> bool:
        return os.path.exists(os.path.join(ANA, f"{self.name}_results.txt"))

    @property
    def has_script(self) -> bool:
        return os.path.exists(os.path.join(ANA, f"{self.name}.py"))

    @property
    def impact(self) -> int:
        """Combined ranking score; higher = more important to read first."""
        return self.robustness * 2 + self.contribution * 2 + self.replicability

    @property
    def tier_label(self) -> str:
        return TIER_NAME[self.tier]

    @property
    def short_status(self) -> str:
        if self.status == STATUS_RELEVANT:
            return "[OK]"
        if self.status == STATUS_SUPERSEDED:
            return "[SUP]"
        return "[REF]"


# ---------------------------------------------------------------- catalogue

# Master catalogue.  The following list is curated.  Each entry's tier,
# robustness, contribution, replicability is a human judgement after reading
# every result file; the round_added field is the round in which this
# analysis first appeared (used by TIMELINE.md and MASTER_INDEX.md).

ANALYSES: List[Analysis] = [
    # =================================================================
    # TIER A - definitive findings (12)
    # =================================================================
    Analysis(
        "comprehensive_glossary",
        "5-tier definitive Minoan glossary",
        "71 entries spanning Confirmed (13) to Functional (22). ~65% of corpus tokens covered.",
        tier="A", robustness=8, contribution=10, replicability=10, round_added=20,
        notes="The single most useful reference document for reading any Linear A inscription.",
        redundant_with=["vocabulary_synthesis", "vocabulary_expansion"],
    ),
    Analysis(
        "improved_parser",
        "KU-RO arithmetic verification on tablets",
        "KU-RO = 'total' is arithmetically PROVEN: 6/25 simple tablets verify exactly, p=0.001.",
        tier="A", robustness=10, contribution=10, replicability=10, round_added=2,
        notes="The strongest single piece of evidence in the project.",
    ),
    Analysis(
        "numeric_systems",
        "Integers, fractions, metrology",
        "1297 integers, 292 fractions; mixed base-10 + base-60 metrology fully understood. Max attested: 3000.",
        tier="A", robustness=10, contribution=10, replicability=10, round_added=4,
    ),
    Analysis(
        "commodity_grades",
        "OLE/GRA/VIN grade hierarchies",
        "OLE oil hierarchy +U > +DI > +MI > +KI > +E; all major commodities have known meanings.",
        tier="A", robustness=9, contribution=10, replicability=10, round_added=14,
    ),
    Analysis(
        "significance_testing",
        "Holm/BH-FDR-corrected p-values",
        "8 of 14 claims survive BH-FDR. KU-RO arithmetic, Phaistos sign-02, hapax ratio, Pre-Greek, NA-SI all robust. Etruscan 24/88 lexical FAILS (p=0.85).",
        tier="A", robustness=10, contribution=8, replicability=10, round_added=20,
    ),
    Analysis(
        "red_team_review",
        "Adversarial reality-check on every claim",
        "'Minoan = Tyrsenian' headline demoted to 3-4/10. Many specific cognates pass within-corpus null but fail random-language null.",
        tier="A", robustness=10, contribution=8, replicability=8, round_added=20,
    ),
    Analysis(
        "ml_family_classifier",
        "Vocabulary-free phonotactic classifier (Round 22)",
        "Linear A closest to Tyrsenian (Eteocretan/Lemnian) in 90-100% of bootstrap resamples; Hurrian last 10/10. Phonotactic only.",
        tier="A", robustness=8, contribution=7, replicability=10, round_added=22,
        notes="Round 22 said Lemnian rank-1 (90.2% cosine).  Re-validated and refined by Round 29 ml_revalidation.",
    ),
    Analysis(
        "ml_revalidation",
        "Six-method ML revalidation (Round 29)",
        "Etruscan first in 5/6 methods; Eteocretan in top-3 of 7/7. Tyrsenian areal robust across feature pipelines.",
        tier="A", robustness=9, contribution=8, replicability=10, round_added=29,
        notes="Updates Round 22: under more methods, ETRUSCAN edges Lemnian as nearest neighbour. Eteocretan robustly in top-3.",
        contradicts=["ml_family_classifier"],
    ),
    Analysis(
        "bayesian_family_inference",
        "Formal Bayesian aggregation over hypotheses",
        "P(Tyrsenian-areal) = 94.26%, P(Tyrsenian-genetic) = 2.64%, P(Isolate) = 3.10%. Areal-typological reading dominates.",
        tier="A", robustness=8, contribution=8, replicability=10, round_added=25,
    ),
    Analysis(
        "sound_correspondences_test",
        "Adversarial sound-rule rigor test (Round 26)",
        "Genetic-Tyrsenian sound rules FAIL the comparative method's regularity test. Genetic claim must be downgraded; areal stands.",
        tier="A", robustness=10, contribution=7, replicability=10, round_added=26,
        notes="The single most decisive negative result of the project: kills genetic Tyrsenian.",
    ),
    Analysis(
        "lb_continuity_audit",
        "Linear A -> Linear B vocabulary continuity (Round 29)",
        "Quantifies LA->LB inheritance: high for toponyms (~30-50%) and divine names (~40%), low for admin titles (~5-10%); supports H_SUBSTRATE over H_REPLACE.",
        tier="A", robustness=9, contribution=9, replicability=10, round_added=29,
    ),
    Analysis(
        "neolithic_substrate_test",
        "Neolithic Aegean substrate hypothesis (Round 30)",
        "Unifying H_NEO model: LA is the last administrative witness of a 7000 BCE Anatolian-Neolithic substrate that also seeded Pre-Greek and (~later) Tyrsenian. Compatible with all surviving evidence.",
        tier="A", robustness=8, contribution=8, replicability=8, round_added=30,
        notes="Supersedes the Round 22 Tyrsenian-as-areal label by reframing it: Tyrsenian-Aegean-Anatolian areal continuum is itself the observable surface of an older Neolithic substrate.",
    ),
    Analysis(
        "final_bayesian_synthesis",
        "Final formal Bayesian synthesis (Round 30)",
        "11-way categorical with H_NEO added; ~25 evidence pieces; Kolmogorov sequential update. Tests whether H_NEO outperforms H2_Tyrsenian-areal under formal Bayes; resolves competing-vs-hierarchical relationship between H2 and H9.",
        tier="A", robustness=9, contribution=8, replicability=10, round_added=30,
        notes="The formal-Bayes companion to neolithic_substrate_test (whose log-ledger was heuristic).",
    ),

    # =================================================================
    # TIER B - strong supporting findings (~55)
    # =================================================================
    Analysis(
        "place_network",
        "Inter-tablet place-name overlap",
        "HT 86/95 share 6 place names = same district, different records (assessments vs receipts).",
        tier="B", robustness=10, contribution=8, replicability=10, round_added=15,
    ),
    Analysis(
        "tablet_translations",
        "Concrete reading examples (admin tablets)",
        "6 arithmetic verifications; name networks; place geography. Concrete reading examples.",
        tier="B", robustness=9, contribution=9, replicability=8, round_added=15,
    ),
    Analysis(
        "linear_b_parallel",
        "Linear A <-> Linear B vocabulary overlap",
        "37/175 LB words match LA; place names + Athena confirmed; admin-title innovations Greek-only.",
        tier="B", robustness=9, contribution=8, replicability=10, round_added=18,
    ),
    Analysis(
        "ligature_analysis",
        "Logogram ligatures and grade systems",
        "142 ligature types, 439 tokens; OLE/GRA/VIN/VIR systems mapped.",
        tier="B", robustness=9, contribution=8, replicability=10, round_added=18,
    ),
    Analysis(
        "tablet_pairs",
        "Tablet-pair vocabulary overlap",
        "11 pairs share 3+ words; HT 86/95 grain district aligns.",
        tier="B", robustness=10, contribution=7, replicability=10, round_added=18,
    ),
    Analysis(
        "morphology_strip",
        "Affix-stripping and ritual/admin contrast",
        "20% of word tokens carry a recognised suffix; 17% a prefix. Ritual texts 2x more suffixed than admin.",
        tier="B", robustness=8, contribution=8, replicability=10, round_added=14,
    ),
    Analysis(
        "summary_statistics",
        "High-level corpus statistics",
        "1721 inscriptions, 8600 tokens, 974 unique multi-syl words, 66% glossary coverage.",
        tier="B", robustness=10, contribution=6, replicability=10, round_added=18,
    ),
    Analysis(
        "syntax_patterns",
        "Line-level admin syntax",
        "138 line patterns; WLN (Word + Logogram + Number) is the canonical admin entry.",
        tier="B", robustness=9, contribution=7, replicability=10, round_added=21,
    ),
    Analysis(
        "fraction_contexts",
        "Fraction logograms by commodity",
        "292 fraction tokens; 1/2 dominant universally; 1/16 and 1/60 for high-value commodities.",
        tier="B", robustness=10, contribution=6, replicability=10, round_added=18,
    ),
    Analysis(
        "gazetteer",
        "Place-name database",
        "Place-name database with Linear B cross-references and findspots.",
        tier="B", robustness=9, contribution=7, replicability=10, round_added=21,
    ),
    Analysis(
        "pertinentive_network",
        "-SI suffix network",
        "36 -SI tokens, 28 stems; -SI/-TI alternation parallels Etruscan pertinentive/locative.",
        tier="B", robustness=8, contribution=7, replicability=10, round_added=15,
    ),
    Analysis(
        "personal_name_structure",
        "Onomastic morphology",
        "476 candidate names; -NA gentilicium pattern matches Etruscan style.",
        tier="B", robustness=8, contribution=7, replicability=10, round_added=18,
    ),
    Analysis(
        "translatability_index",
        "Triage tool: most-translatable inscriptions",
        "1675 inscriptions ranked; 31 fully translatable (score=1.0).",
        tier="B", robustness=8, contribution=7, replicability=10, round_added=18,
    ),
    Analysis(
        "vocabulary_synthesis",
        "Mid-project vocabulary census",
        "66.4% corpus coverage; 434 personal names identified by position.",
        tier="B", robustness=7, contribution=9, replicability=8, round_added=16,
    ),
    Analysis(
        "scribe_analysis",
        "Scribal hands and specialisation",
        "102 scribes; 51 substantive; 42 spelling variants; 3 commodity specialists.",
        tier="B", robustness=9, contribution=6, replicability=10, round_added=15,
    ),
    Analysis(
        "place_suffixes",
        "Toponym suffix profiles",
        "32 place candidates; -TO, -SU, -TA, -NA match pre-Greek toponym endings.",
        tier="B", robustness=8, contribution=7, replicability=10, round_added=18,
    ),
    Analysis(
        "cross_script_signs",
        "AB shared signs vs A-only signs",
        "AB signs inherit Linear B values; A-only signs fill the LB gaps.",
        tier="B", robustness=8, contribution=7, replicability=10, round_added=18,
    ),
    Analysis(
        "formula_sequence_mining",
        "Repeated 2-/3-grams in libation formula",
        "15 repeated 2-grams, 3 repeated 3-grams across distinct inscriptions.",
        tier="B", robustness=9, contribution=6, replicability=10, round_added=18,
    ),
    Analysis(
        "prefix_paradigm",
        "Productive-prefix paradigm",
        "53 productive stems with 2+ prefixes; U-NA-/U-NA-RU- extension on KA-NA.",
        tier="B", robustness=8, contribution=7, replicability=10, round_added=18,
    ),
    Analysis(
        "deep_word_paradigm",
        "Triple-affix productive stems",
        "9 productive stems with 3+ affix combinations (KA-NA, *301, SA-SA-RA, etc.).",
        tier="B", robustness=6, contribution=8, replicability=10, round_added=18,
    ),
    Analysis(
        "semantic_fields",
        "Semantic-field exclusivity",
        "39.5% semantic coverage; Grain:47, Oil:14, Wine:27, Personnel:28 exclusive words.",
        tier="B", robustness=8, contribution=6, replicability=10, round_added=15,
    ),
    Analysis(
        "full_translation_HT31",
        "Detailed parse of HT31 vessel inventory",
        "~65% of HT31 readable: vessel inventory at PU-KO 'tower/warehouse', 3000 *815-PATAQE storage units.",
        tier="B", robustness=7, contribution=8, replicability=8, round_added=21,
    ),
    Analysis(
        "site_signature",
        "Site-level register profiles",
        "12 sites profiled; ritual (-ME/-JA) vs admin (-SI/-TI) suffix profiles differ.",
        tier="B", robustness=8, contribution=6, replicability=10, round_added=18,
    ),
    Analysis(
        "bigram_transitions",
        "Phonotactic bigram inventory",
        "795 distinct bigrams; PMI + phonotactic constraint analysis.",
        tier="B", robustness=9, contribution=5, replicability=10, round_added=18,
    ),
    Analysis(
        "etruscan_dedicatory",
        "Slot-for-slot Etruscan dedication parallel",
        "15 Etruscan dedications; 7 structural isomorphisms with Linear A libation formula.",
        tier="B", robustness=6, contribution=8, replicability=8, round_added=18,
    ),
    Analysis(
        "ht117_deep",
        "HT117 case study",
        "17 entries, 5 cross-tablet; MA-KA-RI-TE = Etruscan maru.",
        tier="B", robustness=7, contribution=7, replicability=8, round_added=18,
    ),
    Analysis(
        "phaistos_disc",
        "Phaistos Disc distributional analysis",
        "Sign 02 word-initial 19/19 (p=2e-14, BH-FDR survives). 7 exact repeats. Form A/B + closing KI-TI colophon.",
        tier="B", robustness=8, contribution=5, replicability=10, round_added=18,
    ),
    Analysis(
        "phaistos_disc_deep",
        "Extended Phaistos Disc analysis",
        "Extended distributional + paradigm analysis of the Disc; corroborates phaistos_disc.",
        tier="B", robustness=8, contribution=5, replicability=10, round_added=21,
        redundant_with=["phaistos_disc"],
    ),
    Analysis(
        "sasara_investigation",
        "SA-SA-RA = 'Lady'",
        "SA-SA-RA = Anatolian-Luwian ishasara 'Lady'; a TITLE, not a name.",
        tier="B", robustness=6, contribution=8, replicability=8, round_added=18,
    ),
    Analysis(
        "silver_pin_KNZf31",
        "KN Zf 31 silver pin (Hymn/catalogue)",
        "Longest non-tablet inscription. 3 -KE past-tense verbs. Hymn/catalogue genre.",
        tier="B", robustness=7, contribution=7, replicability=8, round_added=21,
    ),
    Analysis(
        "khania_corpus",
        "Khania regional lexicon",
        "Site-specific lexicon and scribal pattern.",
        tier="B", robustness=8, contribution=5, replicability=10, round_added=21,
    ),
    Analysis(
        "zakros_corpus",
        "Zakros regional lexicon",
        "Zakros lexicon and admin pattern.",
        tier="B", robustness=8, contribution=5, replicability=10, round_added=21,
    ),
    Analysis(
        "syllabary_gaps",
        "Syllabary-completion candidates",
        "JO, QO, WU, ZI gaps identified; *301 -> JO is the strongest candidate.",
        tier="B", robustness=7, contribution=6, replicability=10, round_added=18,
    ),
    Analysis(
        "tyrsenian_translations",
        "Skeleton readings of the libation formula",
        "Skeleton readings (~30% lexical) of selected libation and admin texts; HT13 arithmetic confirms KU-RO.",
        tier="B", robustness=6, contribution=8, replicability=8, round_added=21,
    ),
    Analysis(
        "re_suffix_analysis",
        "-RE suffix grammatical role",
        "44 -RE words; likely dative/genitive II, matching Etruscan -e/-ra.",
        tier="B", robustness=7, contribution=6, replicability=10, round_added=18,
    ),
    Analysis(
        "tyrsenian_formula",
        "Form A/B alternation typology",
        "Form A=dedicatory, Form B=locative; Pyrgi-tablet structural parallel.",
        tier="B", robustness=6, contribution=7, replicability=8, round_added=15,
    ),
    Analysis(
        "admin_tyrsenian",
        "Admin-vocabulary Tyrsenian comparison",
        "SI-KA = 'inscribed' (Etr. zic-a), 6x on nodules - strongest single match.",
        tier="B", robustness=6, contribution=6, replicability=10, round_added=15,
    ),
    Analysis(
        "etruscan_comparison",
        "Tyrsenian morphology stress-test",
        "Tyrsenian beats Hurrian on every morphological test; lexical evidence weak.",
        tier="B", robustness=6, contribution=7, replicability=8, round_added=14,
    ),
    Analysis(
        "metal_inscriptions",
        "Metal votives (Mother-Goddess cult)",
        "7 inscriptions; female Mother-Goddess cult confirmed in metal votives.",
        tier="B", robustness=7, contribution=6, replicability=8, round_added=18,
    ),
    Analysis(
        "formula_full_translation",
        "IOZa2 reading attempt",
        "~70% structural parse, ~25% lexical fill on IOZa2.",
        tier="B", robustness=6, contribution=7, replicability=8, round_added=18,
    ),
    Analysis(
        "inked_inscriptions_deep",
        "Zc inked vessels palaeography",
        "Detailed treatment of Zc inked vessels and palaeography parallels.",
        tier="B", robustness=7, contribution=6, replicability=8, round_added=21,
    ),
    Analysis(
        "scribe_dialect_patterns",
        "Scribe-level spelling preferences",
        "PA/PA2/PA3, RA/RA2 preferences differ by scribe; weak evidence for scribal schools.",
        tier="B", robustness=7, contribution=4, replicability=10, round_added=18,
    ),
    Analysis(
        "formula_significance",
        "Form A/B coherence test",
        "Form A/B coherence raw p=0.004 (n=4 underpowered, Fisher p=0.14).",
        tier="B", robustness=5, contribution=6, replicability=10, round_added=12,
    ),
    Analysis(
        "open_exploration",
        "Incidental observations sweep",
        "14 incidental observations; archive-specific words at HT-Portico-11; A-TA-I-*301-WA-E variant.",
        tier="B", robustness=6, contribution=6, replicability=8, round_added=21,
    ),
    Analysis(
        "verb_identification",
        "First-pass verb-paradigm hunt",
        "U-NA-(RU-)KA-NA- with -SI/-TI/-JA-SI is the strongest verb-like paradigm; -KE next-best preterite.",
        tier="B", robustness=5, contribution=7, replicability=8, round_added=21,
    ),
    Analysis(
        "kana_investigation",
        "KA-NA divine-name candidate",
        "13 inscriptions, 10 ritual; KA-NA at minimum a ritual term, plausibly a divine name/epithet.",
        tier="B", robustness=5, contribution=6, replicability=8, round_added=15,
    ),
    Analysis(
        "thera_deep",
        "Thera pre-eruption inscriptions",
        "18 inscriptions pre-1628 BCE; KA-A-SI-TE possibly = later Greek kassiteros 'tin'.",
        tier="B", robustness=6, contribution=5, replicability=8, round_added=18,
    ),
    Analysis(
        "vocabulary_expansion",
        "Vocabulary expansion candidates",
        "5 exact + 5 substring matches; TU-RU-SA, A-RA, PA-RE added as candidates.",
        tier="B", robustness=4, contribution=6, replicability=10, round_added=18,
    ),
    Analysis(
        "etruscan_head_to_head",
        "Etruscan head-to-head 100% bootstrap",
        "Etruscan typologically closest reference (100% bootstrap) but gap to random control much smaller than to a real language pair. WEAK AREAL.",
        tier="B", robustness=9, contribution=7, replicability=10, round_added=25,
    ),
    Analysis(
        "tyrsenian_evidence_aggregation",
        "Prosecutorial Tyrsenian case-file",
        "3 Very-Strong + 15 Strong + 9 Moderate + 3 Suggestive + 3 Weakness lines.",
        tier="B", robustness=7, contribution=10, replicability=8, round_added=21,
    ),
    Analysis(
        "hagia_triada_archive",
        "HT archive systemic study (Round 25)",
        "Comprehensive HT archive analysis: 147+ tablets, scribal topology, commodity flows, place-name network.",
        tier="B", robustness=9, contribution=9, replicability=10, round_added=25,
    ),
    Analysis(
        "fragment_reconstruction",
        "Damage-position fragment reconstruction (Round 25)",
        "Reconstruction of damaged signs by intra-word and bigram pattern matching; confidence-scored candidates.",
        tier="B", robustness=8, contribution=7, replicability=10, round_added=25,
    ),
    Analysis(
        "verb_paradigms_deep",
        "Structural verb-paradigm hunt (Round 27)",
        "VSO-clause first-position scan; A-TA-I-*301-WA-JA paradigm scored highest as a verb candidate (score 56).",
        tier="B", robustness=7, contribution=7, replicability=10, round_added=27,
    ),
    Analysis(
        "deity_identification",
        "Deep deity identification (Round 27)",
        "Specific identifications proposed: SA-SA-RA-ME = the Lady (Asasara/Ishassara), KA-NA = wine-god/dadekum, *301 male sky-god.",
        tier="B", robustness=6, contribution=8, replicability=8, round_added=27,
    ),
    Analysis(
        "divergence_dating",
        "Tyrsenian-Minoan divergence dating (Round 26)",
        "If Tyrsenian-Minoan are related, common ancestor must be 7500-10000 ya. Time depth motivates Round 30 H_NEO.",
        tier="B", robustness=7, contribution=8, replicability=10, round_added=26,
    ),
    Analysis(
        "top20_readings",
        "Top-20 inscriptions: definitive readings (Round 27)",
        "Canonical Tyrsenian-framework readings of the 20 most translatable inscriptions, with per-word confidence.",
        tier="B", robustness=7, contribution=10, replicability=8, round_added=27,
    ),
    Analysis(
        "bilingual_search",
        "Comprehensive bilingual evidence audit (Round 27)",
        "Catalogues every quasi-bilingual: Linear B homomorphy, Egyptian Keftiu, overseas inscriptions, CM-Ugarit; scored for usefulness.",
        tier="B", robustness=8, contribution=8, replicability=10, round_added=27,
    ),
    Analysis(
        "data_validation",
        "Corpus QA + sensitivity test (Round 27)",
        "Cross-validates lineara.xyz against lineara2 + Younger; sensitivity test for top-5 must-read claims.",
        tier="B", robustness=10, contribution=6, replicability=10, round_added=27,
    ),
    Analysis(
        "anatolian_bayesian_revalidation",
        "Formal Bayesian re-test of H_AS (Round 28)",
        "Re-runs Round 25 framework with H_AS added; H_TYRS still wins (~97%) under formal Bayes; H_AS posterior negligible. Morphological-typology mismatch with Hattic is decisive.",
        tier="B", robustness=9, contribution=8, replicability=10, round_added=28,
        notes="Refutes Round 27 anatolian_substrate_test heuristic ledger.",
        contradicts=["anatolian_substrate_test"],
    ),
    Analysis(
        "exotic_families_test",
        "Kassite/NEC/Elamite/Sumerian/Med exploratory sweep (Round 28)",
        "All 5 exotic families fail basic vocab and morphology tests; H_TYRS posterior unchanged.",
        tier="B", robustness=8, contribution=5, replicability=10, round_added=28,
    ),
    Analysis(
        "a_ta_i_301_wa_ja",
        "Dedicated A-TA-I-*301-WA-JA investigation (Round 28)",
        "16 attestations catalogued; segmentation favours [PFX]+[CORE]+[SFX] divine-name reading over verb conjugation. Best fit: Tyrsenian theonym + case.",
        tier="B", robustness=7, contribution=8, replicability=10, round_added=28,
    ),
    Analysis(
        "hattic_deep",
        "Hattic deep dedicated investigation (Round 28)",
        "Morphological-typology mismatch is fatal: Hattic prefix-dominant, LA suffix-dominant. Hattic LEXICAL hits do not survive when typology is added.",
        tier="B", robustness=9, contribution=7, replicability=10, round_added=28,
    ),
    Analysis(
        "cretan_hieroglyphic_deep",
        "Cretan Hieroglyphic deep cross-script (Round 28)",
        "CH and LA share ~20% of signs; CH likely the immediate parent script (~2100-1700 BCE); Arkalochori axe is the bridge artefact.",
        tier="B", robustness=7, contribution=7, replicability=10, round_added=28,
    ),
    Analysis(
        "knowledge_graph",
        "Project knowledge graph (Round 29)",
        "Unified graph linking 130+ analyses: WORD/INSCRIPTION/SITE/COMMODITY/HYPOTHESIS/EVIDENCE/DEITY nodes and edges; HTML visualisation included.",
        tier="B", robustness=9, contribution=8, replicability=10, round_added=29,
    ),
    Analysis(
        "new_lexical_hypotheses",
        "Tier-3 lexical expansion: 30 new hypotheses (Round 29)",
        "30 new lexical hypotheses tested; ~12 STRONG/MODERATE; consolidated vocabulary database becomes Tier-3 reference.",
        tier="B", robustness=8, contribution=9, replicability=10, round_added=29,
    ),
    Analysis(
        "eteocretan_full_audit",
        "Eteocretan full audit (Round 30)",
        "Full Eteocretan corpus encoded; bidirectional bridge dictionary; Dreros 1 bilingual anchored. Eteocretan = late descendant of Minoan strongly supported.",
        tier="B", robustness=9, contribution=9, replicability=8, round_added=30,
    ),
    Analysis(
        "keftiu_deep_extraction",
        "Keftiu Egyptian-Aegean extraction (Round 30)",
        "Exhaustive Egyptian-to-LA transliteration table from 4 Keftiu sources; multiple confirmed phonetic targets for LA words.",
        tier="B", robustness=8, contribution=9, replicability=10, round_added=30,
    ),
    Analysis(
        "trade_network",
        "Bronze Age Minoan trade reconstruction (Round 30)",
        "Internal Cretan + overseas networks; commodity origins; supply chains; HT 86/95 grain district reconstructed.",
        tier="B", robustness=9, contribution=8, replicability=10, round_added=30,
    ),
    Analysis(
        "personal_names_etymology",
        "Top-30 personal-name etymologies (Round 30)",
        "Five-test etymological audit: ~12 names with multiple-test hits; -NA gentilicium pattern + Anatolian/Etruscan elements both present.",
        tier="B", robustness=7, contribution=8, replicability=10, round_added=30,
    ),
    Analysis(
        "build_visualizations",
        "Seven HTML visualisations (Round 27)",
        "Self-contained dashboards: Zipf, site-network, morphology explorer, timeline, commodity-flow Sankey, formula alignment, search.",
        tier="B", robustness=10, contribution=6, replicability=10, round_added=27,
    ),
    Analysis(
        "minoan_religion_synthesis",
        "Corpus-driven Minoan religion synthesis (Round 30)",
        "7-section reconstruction of the Minoan religious system: divine names with confidence ratings, sites, libation formula, LB+Greek continuity, Anatolian/Hurrian parallels, scale.",
        tier="B", robustness=8, contribution=8, replicability=10, round_added=30,
    ),
    Analysis(
        "vasconic_european_test",
        "Vasconic / Old-European substrate test (Round 30)",
        "Tests H_NEO's prediction that Linear A should show signal with Vasconic (Basque), Iberian, Tartessian and Krahe's Old-European hydronymy.  Lazaridis 2022 ancient-DNA evidence cited.",
        tier="B", robustness=7, contribution=6, replicability=10, round_added=30,
    ),

    # =================================================================
    # TIER C - methodological contributions (~30)
    # =================================================================
    Analysis(
        "comparative_method",
        "Ringe / Campbell / Nichols rigor tests",
        "4/6 comparative-method tests pass, 2/6 fail (basic vocab + cognate count). Verdict: 'probable Tyrsenian affinity'.",
        tier="C", robustness=10, contribution=5, replicability=10, round_added=21,
    ),
    Analysis(
        "damage_uncertainty",
        "Damage-state corpus profile",
        "102 pristine, 17 heavily damaged, 78 best study targets.",
        tier="C", robustness=10, contribution=5, replicability=10, round_added=21,
    ),
    Analysis(
        "sign301_analysis",
        "*301 distributional profile",
        "*301 is 4th most frequent sign (290x); 82% standalone on nodules.",
        tier="C", robustness=10, contribution=5, replicability=10, round_added=14,
    ),
    Analysis(
        "b_statistical_profile",
        "Vowel/consonant/word-length stats",
        "a=40%, o=6% vowel distribution; consonant frequency; word length.",
        tier="C", robustness=10, contribution=5, replicability=10, round_added=2,
    ),
    Analysis(
        "af_structural_network",
        "Tablet structure + word co-occurrence",
        "Tablet structure header/entry/total + word co-occurrence network.",
        tier="C", robustness=9, contribution=6, replicability=10, round_added=2,
    ),
    Analysis(
        "swadesh_comparison",
        "Multi-language Swadesh test",
        "Multi-sign matches: 0/149 across 5 languages. NULL RESULT - admin corpus genuinely lacks basic vocab.",
        tier="C", robustness=10, contribution=4, replicability=10, round_added=21,
    ),
    Analysis(
        "hypothesis_scorecard",
        "Multi-hypothesis falsifiability scorecard",
        "Tyrsenian best-falsifiable (24/35); Isolate trivially highest (30/35); Hurrian/Semitic/IE rejected.",
        tier="C", robustness=8, contribution=7, replicability=8, round_added=18,
    ),
    Analysis(
        "hapax_contexts",
        "Hapax-token contexts",
        "835 hapax (83.9% of vocabulary) - extreme agglutinative or extreme corpus-incompleteness.",
        tier="C", robustness=10, contribution=4, replicability=10, round_added=21,
    ),
    Analysis(
        "word_frequency_deep",
        "Deep word-frequency analysis",
        "880 unique multi-syl word types; 78% hapax (extraordinarily high).",
        tier="C", robustness=10, contribution=4, replicability=10, round_added=18,
    ),
    Analysis(
        "quantity_histogram",
        "Numeric-value histograms",
        "87.7% of quantities are round numbers; decimal + base-5 dominance.",
        tier="C", robustness=10, contribution=4, replicability=10, round_added=18,
    ),
    Analysis(
        "tablet_side_comparison",
        "Recto/verso-style comparisons",
        "74 tablet pairs; same-commodity format dominant.",
        tier="C", robustness=9, contribution=5, replicability=10, round_added=18,
    ),
    Analysis(
        "admin_vs_ritual_vocab",
        "Register contrast (admin vs ritual)",
        "584 admin-only vs 184 ritual-only words; register differentiation confirmed.",
        tier="C", robustness=9, contribution=5, replicability=10, round_added=21,
    ),
    Analysis(
        "overseas_inscriptions",
        "Overseas LA inscription survey",
        "Geographic survey of LA exports (Thera, Kea, mainland).",
        tier="C", robustness=9, contribution=5, replicability=10, round_added=21,
    ),
    Analysis(
        "information_theoretic",
        "Information-theoretic complexity metrics",
        "Bigram entropy, mutual information, and complexity metrics for Linear A.",
        tier="C", robustness=9, contribution=4, replicability=10, round_added=24,
    ),
    Analysis(
        "unsupervised_clustering",
        "Unsupervised word clustering",
        "Clusters identify case-paradigm members and personal-name shapes.",
        tier="C", robustness=8, contribution=5, replicability=10, round_added=21,
    ),
    Analysis(
        "corpus_index",
        "Index file builder + validator",
        "Builds inscription/word/scribe indexes consumed by everything downstream.",
        tier="C", robustness=10, contribution=3, replicability=10, round_added=24,
    ),
    Analysis(
        "negative_space",
        "What is conspicuously ABSENT",
        "Inventory of expected-but-absent items (Etruscan numbers, deity names).",
        tier="C", robustness=9, contribution=4, replicability=10, round_added=21,
    ),
    Analysis(
        "reduplication_compounding",
        "Reduplicated stems + compounds",
        "Catalogue of reduplicated stems and compound forms.",
        tier="C", robustness=8, contribution=5, replicability=10, round_added=21,
    ),
    Analysis(
        "other_Aonly_signs",
        "*306-*308, *315, *810 distribution",
        "Distributional profiles of the rare A-only signs.",
        tier="C", robustness=9, contribution=4, replicability=10, round_added=21,
    ),
    Analysis(
        "c_libation_formula",
        "First-pass libation-formula segmentation",
        "36 formula inscriptions segmented into 6 positions; Form A/B alternation discovered here.",
        tier="C", robustness=7, contribution=7, replicability=8, round_added=2,
    ),
    Analysis(
        "d_substrate_matching",
        "Pre-Greek substrate matching",
        "259 Pre-Greek etyma tested; 21 strong matches with semantic context (FDR-survives, p=8.9e-08).",
        tier="C", robustness=8, contribution=6, replicability=8, round_added=2,
    ),
    Analysis(
        "testable_predictions",
        "Falsifiable predictions catalogue",
        "Catalogues what NEW evidence would confirm or refute the framework.",
        tier="C", robustness=8, contribution=4, replicability=10, round_added=21,
    ),
    Analysis(
        "temporal_variation",
        "Period-by-period variation",
        "5 periods with 10+ inscriptions; LMIB dominates; late POZc1 outlier.",
        tier="C", robustness=8, contribution=4, replicability=10, round_added=18,
    ),
    Analysis(
        "textile_vocabulary",
        "TELA/textile candidate vocab",
        "TELA-class compounds and likely textile terms.",
        tier="C", robustness=7, contribution=5, replicability=10, round_added=21,
    ),
    Analysis(
        "script_form_comparison",
        "Sign-shape variation across scribes",
        "Sign-shape variation across scribes and periods.",
        tier="C", robustness=8, contribution=4, replicability=8, round_added=24,
    ),
    Analysis(
        "anatolian_substrate_test",
        "Anatolian substrate heuristic ledger (Round 27)",
        "Heuristic log-evidence ledger reported H_AS > H_TYRS - REFUTED by formal Bayesian re-test in Round 28.",
        tier="C", robustness=4, contribution=5, replicability=8, round_added=27,
        status=STATUS_SUPERSEDED,
        superseded_by=["anatolian_bayesian_revalidation"],
        notes="Important methodological lesson: heuristic ad-hoc weighting can mislead.  Formal Bayesian update reverses the conclusion.",
    ),
    Analysis(
        "build_dashboard",
        "First-generation HTML dashboard",
        "First-pass HTML dashboard.",
        tier="C", robustness=10, contribution=5, replicability=10, round_added=21,
        status=STATUS_SUPERSEDED, superseded_by=["build_dashboard_v2"],
    ),
    Analysis(
        "build_dashboard_v2",
        "Second-generation dashboard",
        "Second-generation dashboard with knowledge_graph integration.",
        tier="C", robustness=10, contribution=6, replicability=10, round_added=25,
    ),
    Analysis(
        "build_grammar",
        "Build MINOAN_GRAMMAR.md",
        "Parses paradigm files and emits a formal grammar reference.",
        tier="C", robustness=10, contribution=6, replicability=10, round_added=21,
    ),
    Analysis(
        "build_report_pdf",
        "Build distribution-ready REPORT.* (Round 29)",
        "Concatenates README, FINDINGS, WHITE_PAPER, GRAMMAR, glossary, CONCLUSIONS, MASTER_INDEX into REPORT.md/.html/.pdf.",
        tier="C", robustness=10, contribution=6, replicability=10, round_added=29,
    ),
    Analysis(
        "master_index",
        "Master-index builder (Round 21)",
        "Original master-index builder for all results.txt files.",
        tier="C", robustness=10, contribution=4, replicability=10, round_added=21,
        status=STATUS_SUPERSEDED, superseded_by=["meta_analysis", "meta_analysis_v2"],
    ),
    Analysis(
        "meta_analysis",
        "Meta-analysis v1 (Round 26)",
        "First-generation meta-analysis with manual catalogue and tier ranking.",
        tier="C", robustness=10, contribution=6, replicability=10, round_added=26,
        status=STATUS_SUPERSEDED, superseded_by=["meta_analysis_v2"],
    ),
    Analysis(
        "meta_analysis_v2",
        "Meta-analysis v2 (Round 30 refresh)",
        "Round 30 refresh of the master index, timeline, and tier ranking; supersedes meta_analysis v1.",
        tier="C", robustness=10, contribution=6, replicability=10, round_added=30,
    ),
    Analysis(
        "query_corpus",
        "Corpus query CLI utility",
        "Helper script for ad-hoc corpus queries.",
        tier="C", robustness=10, contribution=3, replicability=10, round_added=24,
    ),
    Analysis(
        "update_findings",
        "Update FINDINGS.md from results",
        "Refreshes FINDINGS.md from result files.",
        tier="C", robustness=10, contribution=4, replicability=10, round_added=21,
    ),
    Analysis(
        "conclusions",
        "Build CONCLUSIONS.md",
        "Builds calibrated conclusions document.",
        tier="C", robustness=10, contribution=5, replicability=10, round_added=21,
    ),
    Analysis(
        "final_report",
        "Final-report builder (Round 21)",
        "Builds FINAL_REPORT.md.",
        tier="C", robustness=10, contribution=4, replicability=10, round_added=21,
        status=STATUS_SUPERSEDED, superseded_by=["build_report_pdf"],
    ),
    Analysis(
        "overnight_log",
        "Overnight-run logger",
        "Runs analyses overnight and timestamps results.",
        tier="C", robustness=10, contribution=3, replicability=10, round_added=21,
    ),

    # =================================================================
    # TIER D - negative results / refutations (~10)
    # =================================================================
    Analysis(
        "hurrian_comparison",
        "Hurrian phonology/morphology/lexicon test",
        "8 tests: phonology/morphology compatible BUT lexicon + numbers REFUTE Hurrian.",
        tier="D", robustness=9, contribution=6, replicability=10, round_added=2,
    ),
    Analysis(
        "number_words",
        "Hurrian + Etruscan number-word test",
        "6/10 Hurrian + 7/10 Etruscan numbers ABSENT - strong against both family hypotheses on numerals.",
        tier="D", robustness=10, contribution=5, replicability=10, round_added=14,
    ),
    Analysis(
        "hurrian_lexical_search",
        "Hurrian lexical match collapse",
        "Top matches all collapse to multi-spelling-expansion artifact (significance_testing C3 p=1.00).",
        tier="D", robustness=10, contribution=4, replicability=10, round_added=14,
    ),
    Analysis(
        "etruscan_full_sweep",
        "Honest Etruscan full sweep",
        "Numbers absent, deity names absent; only morphology and a handful of cognates remain. Motivated red-team.",
        tier="D", robustness=8, contribution=6, replicability=10, round_added=15,
    ),
    Analysis(
        "admin_hurrian",
        "Hurrian admin-vocabulary test",
        "Most Hurrian etymologies for admin terms refuted under controlled tests.",
        tier="D", robustness=9, contribution=4, replicability=10, round_added=14,
    ),
    Analysis(
        "mycenaean_loans_reverse",
        "Reverse-direction Mycenaean loan test",
        "Few/no convincing Mycenaean loans into Linear A (chronologically expected: Greek arrives later).",
        tier="D", robustness=8, contribution=4, replicability=10, round_added=21,
    ),
    Analysis(
        "foreign_loans",
        "Foreign-loanword survey",
        "Hurrian, Anatolian, Semitic, Egyptian loan candidates surveyed; few survive.",
        tier="D", robustness=7, contribution=4, replicability=10, round_added=24,
    ),
    Analysis(
        "cypro_minoan",
        "Cypro-Minoan Tyrsenian test",
        "5/6 Tyrsenian-hypothesis tests pass on CM corpus; -TI locative dominates 35%.",
        tier="D", robustness=5, contribution=6, replicability=6, round_added=18,
        notes="Repurposed under H_NEO: CM and LA both descend from common Aegean substrate; 'pass' is an areal continuity, not genetic Tyrsenian.",
    ),

    # =================================================================
    # TIER E - speculative / superseded (~10)
    # =================================================================
    Analysis(
        "sign301_brute_force",
        "Brute-force *301 phonetic-value search",
        "TI scores HIGHEST (composite 185) but TI is a NEGATIVE CONTROL (already filled). JO ranks 2nd, only modestly above null mean.",
        tier="E", robustness=7, contribution=4, replicability=10, round_added=24,
    ),
    Analysis(
        "cretan_hieroglyphic",
        "First-pass Cretan Hieroglyphic comparison",
        "~20% sign sharing; CH likely parent script (c.2100-1700 BCE); Arkalochori axe is the bridge artifact.",
        tier="E", robustness=6, contribution=5, replicability=8, round_added=21,
        status=STATUS_SUPERSEDED, superseded_by=["cretan_hieroglyphic_deep"],
    ),
    Analysis(
        "proto_tyrsenian",
        "Proto-Tyrsenian reconstruction attempt",
        "MU-RU/mulu confirmed as best lexical cognate; Kaminia stele compared.",
        tier="E", robustness=4, contribution=6, replicability=8, round_added=15,
    ),
    Analysis(
        "lemnian_deepcompare",
        "Lemnian surface-form comparison",
        "Direct LA cognates of Lemnian surface forms (sivai, avis, sialchvis) NOT found. Morphology compatible only.",
        tier="E", robustness=4, contribution=5, replicability=8, round_added=21,
    ),
    Analysis(
        "sign301_joreading",
        "*301 = JO under syllabary-gap criteria",
        "*301 = JO is 'PROBABLE 70-80%' under syllabary-gap + phonotactic + Pre-Greek criteria.",
        tier="E", robustness=4, contribution=5, replicability=8, round_added=15,
        status=STATUS_SUPERSEDED, superseded_by=["sign301_brute_force"],
    ),
    Analysis(
        "formula_translation",
        "Published-proposal review",
        "23 published proposals reviewed; A-TA-I as 'attai/father' tested.",
        tier="E", robustness=4, contribution=5, replicability=6, round_added=14,
    ),
    Analysis(
        "eteocretan_backread",
        "Eteocretan back-read into Linear A",
        "I-NA-I-DA on IOZa11 plus tuprmerieia-DU-PU2-RE link. Single-attestation alignments.",
        tier="E", robustness=3, contribution=5, replicability=6, round_added=14,
        status=STATUS_SUPERSEDED, superseded_by=["eteocretan_full_audit"],
    ),
]


# Bookkeeping: create a name -> Analysis lookup.
BY_NAME: Dict[str, Analysis] = {a.name: a for a in ANALYSES}


# ---------------------------------------------------------------- on-disk scan

DOCSTRING_RE = re.compile(r'^\s*(?:r|u|b)?(?P<q>"""|\'\'\')(?P<body>.*?)(?P=q)',
                           re.DOTALL)


def extract_docstring(path: str) -> str:
    """Return the first leading triple-quoted docstring of a Python file, or ''."""
    try:
        with io.open(path, "r", encoding=UTF8, errors="replace") as fh:
            text = fh.read()
    except OSError:
        return ""
    # Skip a shebang and any blank/comment lines before the docstring.
    lines = text.splitlines()
    i = 0
    while i < len(lines) and (
        lines[i].startswith("#") or lines[i].strip() == ""
    ):
        i += 1
    head = "\n".join(lines[i:i + 80])  # docstring is in the first 80 lines
    m = DOCSTRING_RE.match(head)
    if m:
        return m.group("body").strip()
    return ""


_LEGACY_RESULT_BASENAMES = {
    # Old short-name *_results.txt files were retained when scripts were
    # renamed.  Map old result-name -> current script-name so the integrity
    # checker doesn't double-count them.
    "af":              "af_structural_network",
    "b":               "b_statistical_profile",
    "c":               "c_libation_formula",
    "d":               "d_substrate_matching",
    "hurrian":         "hurrian_comparison",
    "hurrian_lexical": "hurrian_lexical_search",
    "sign301":         "sign301_analysis",
}


def scan_directory() -> Dict[str, Dict[str, str]]:
    """Walk analysis/ and return {basename: {has_py, has_results, docstring}}."""
    out: Dict[str, Dict[str, str]] = {}
    for fn in sorted(os.listdir(ANA)):
        full = os.path.join(ANA, fn)
        if not os.path.isfile(full):
            continue
        if fn.endswith(".py"):
            base = fn[:-3]
            entry = out.setdefault(base, {"has_py": False, "has_results": False, "doc": ""})
            entry["has_py"] = True
            entry["doc"] = extract_docstring(full)
        elif fn.endswith("_results.txt"):
            base = fn[:-len("_results.txt")]
            base = _LEGACY_RESULT_BASENAMES.get(base, base)
            entry = out.setdefault(base, {"has_py": False, "has_results": False, "doc": ""})
            entry["has_results"] = True
    return out


# ---------------------------------------------------------------- top-10

TOP_TEN_BASENAMES = [
    "comprehensive_glossary",
    "improved_parser",
    "significance_testing",
    "red_team_review",
    "ml_revalidation",
    "sound_correspondences_test",
    "lb_continuity_audit",
    "neolithic_substrate_test",
    "bayesian_family_inference",
    "top20_readings",
]


# ---------------------------------------------------------------- contradictions

CONTRADICTIONS = [
    {
        "title": "Round 22 ML vs Round 29 ml_revalidation: who wins, Lemnian or Etruscan?",
        "detail": (
            "Round 22 ml_family_classifier reported Lemnian as Linear A's "
            "nearest neighbour in 90.2% of bootstrap resamples (cosine on the "
            "28-d phonotactic feature vector).  Round 29 ml_revalidation re-ran "
            "the comparison under SIX different methodologies: Etruscan came "
            "first in 5/6 methods and Lemnian first in only 1/6, while "
            "Eteocretan was robustly in the top-3 of 7/7 methods.  The "
            "headline 'Tyrsenian-areal' answer is preserved either way; "
            "what changes is which Tyrsenian language is the closest match.  "
            "Resolution: report ml_revalidation's Etruscan-first ordering, "
            "and treat the Round 22 Lemnian rank-1 as a feature-pipeline "
            "artefact."
        ),
    },
    {
        "title": "Round 27 anatolian_substrate_test vs Round 28 anatolian_bayesian_revalidation",
        "detail": (
            "Round 27 anatolian_substrate_test ran a HEURISTIC log-evidence "
            "ledger over a custom-weighted set of pieces, and reported "
            "H_AS (Anatolian-substrate) > H_TYRS (Tyrsenian-areal) > "
            "H_ISO.  Round 28 anatolian_bayesian_revalidation re-ran the "
            "formal Round 25 sequential-Bayes framework with H_AS added as a "
            "new hypothesis and the morphological-typology test included as "
            "an explicit evidence piece (Hattic prefix-dominant; LA "
            "suffix-dominant), and found H_TYRS still dominant at ~97%, "
            "with H_AS a residual.  The Round 28 result is the formal "
            "computation; the Round 27 heuristic is now SUPERSEDED."
        ),
    },
    {
        "title": "Round 30 H_NEO vs Round 22 H_AREA",
        "detail": (
            "Round 22 (ml_family_classifier + bayesian_family_inference) "
            "established 'Tyrsenian-areal' as the modal posterior at ~94%.  "
            "Round 26 sound_correspondences_test then killed GENETIC "
            "Tyrsenian (rules fail the comparative method).  Round 26 "
            "divergence_dating quantified what genetic Tyrsenian would "
            "imply if true: a common ancestor 7500-10000 ya.  Round 30 "
            "neolithic_substrate_test takes the natural next step: rather "
            "than describing LA as Tyrsenian-areal (a label inherited from "
            "Iron-Age Italy), it reframes both LA and Tyrsenian as "
            "descendants of a common NEOLITHIC AEGEAN substrate carried "
            "by the first Anatolian farmers.  H_NEO does not refute "
            "H_AREA - it explains WHY H_AREA is true.  Practically: cite "
            "neolithic_substrate_test for the deepest claim, "
            "bayesian_family_inference for the formal posterior, and "
            "ml_revalidation for the phonotactic clustering."
        ),
    },
    # Pre-existing contradictions inherited from meta_analysis v1, kept here for completeness.
    {
        "title": "sign301_joreading vs sign301_brute_force",
        "detail": (
            "sign301_joreading claims *301=JO at 70-80%; sign301_brute_force "
            "ranks JO 2nd behind the negative-control TI.  Resolution: "
            "*301 = JO is the best gap-filling candidate but evidence is "
            "modest (4-5/10)."
        ),
    },
    {
        "title": "deep_word_paradigm vs significance_testing D2",
        "detail": (
            "Productive-stem count fails Holm-Bonferroni (p=0.054).  "
            "'Productive morphology' claim is plausible but not proven by "
            "this statistic."
        ),
    },
    {
        "title": "etruscan_comparison / vocabulary_expansion vs significance_testing C1",
        "detail": (
            "The 24/88 Etruscan match rate is indistinguishable from "
            "random CV (p=0.85).  Cite specific cognates as plausible; do "
            "NOT cite the count as evidence."
        ),
    },
    {
        "title": "formula_significance vs significance_testing D1",
        "detail": (
            "'100% coherence' has p=0.004 (binomial) but Fisher's p=0.14; "
            "n=4 is underpowered."
        ),
    },
]

# ---------------------------------------------------------------- TIMELINE narrative

TIMELINE_PHASES = [
    ("Phase 1: Foundation (Rounds 1-10)",
     [
         ("1-2",  "Initial corpus build: 1,721 lineara.xyz inscriptions parsed; b_statistical_profile, c_libation_formula, af_structural_network, improved_parser, d_substrate_matching produced. KU-RO arithmetic verification gave the project its first decisive result."),
         ("3-5",  "Sign / numeral systems mapped (numeric_systems, sign301_analysis). Vowel/consonant frequencies, hapax distributions, fraction inventories all settled."),
         ("6-10", "Ritual vs admin contrast emerging; Phaistos Disc analysed; commodity logograms classified. First Hurrian comparison (hurrian_comparison) tentatively positive on phonology but lexical/numeral tests already flagging trouble."),
     ]),
    ("Phase 2: Hurrian rejection (Rounds 11-14)",
     [
         ("11-13", "Hurrian numbers absent (number_words 6/10 absent); Hurrian admin etymologies controlled (admin_hurrian); hurrian_lexical_search shows top matches collapse to multi-spelling artefacts."),
         ("14",    "HURRIAN HYPOTHESIS REJECTED. Phonology/morphology compatibility with Hurrian is real but lexicon and numerals refute genetic affiliation. Pivot to Tyrsenian comparison."),
     ]),
    ("Phase 3: Tyrsenian hypothesis emerges (Rounds 15-20)",
     [
         ("15-17", "Etruscan/Lemnian morphology stress-tested (etruscan_comparison, etruscan_full_sweep); SI-KA = 'inscribed', MU-RU/mulu, MA-KA-RI-TE/maru identified. SA-SA-RA = 'Lady' settled."),
         ("18-20", "Comprehensive_glossary (71 entries) + significance_testing (BH-FDR) + red_team_review published. The headline 'Minoan = Tyrsenian' is demoted to 3-4/10 by red-team; areal/typological survives."),
     ]),
    ("Phase 4: Libation formula decoded (Rounds 21)",
     [
         ("21", "tyrsenian_formula + tyrsenian_translations + formula_full_translation: ~70% structural parse of the libation formula, Form A=dedicatory, Form B=locative; Pyrgi-tablet structural parallel."),
     ]),
    ("Phase 5: ML phonotactic breakthrough (Round 22)",
     [
         ("22", "ml_family_classifier: vocabulary-free 28-d phonotactic feature vector; LA closest to Tyrsenian (Lemnian rank-1) in 90-100% of bootstrap resamples; Hurrian last 10/10. The first reproducible quantitative answer to the family-affinity question."),
     ]),
    ("Phase 6: Bayesian formalisation (Rounds 23-25)",
     [
         ("23-24", "Information-theoretic foundations (information_theoretic, bigram_transitions); foreign-loan survey; sign301_brute_force shows TI (negative control) wins, JO 2nd, demoting the *301=JO claim to modest."),
         ("25",    "bayesian_family_inference: P(Tyrsenian-areal)=94.26%, P(genetic)=2.64%. etruscan_head_to_head: 100% bootstrap typological closeness but small gap to noise. hagia_triada_archive: full HT systemic study."),
     ]),
    ("Phase 7: Genetic Tyrsenian rejected (Round 26)",
     [
         ("26", "sound_correspondences_test: the genetic-Tyrsenian sound rules FAIL the comparative-method regularity test. divergence_dating quantifies the alternative: if related at all, the common ancestor must be 7500-10000 ya. Genetic Tyrsenian is rejected; areal Tyrsenian and a deeper Aegean substrate become the live options."),
     ]),
    ("Phase 8: Anatolian substrate proposed and refuted (Rounds 27-28)",
     [
         ("27", "anatolian_substrate_test heuristic ledger reports H_AS > H_TYRS - tantalising. Round 27 also adds: top20_readings (canonical readings), bilingual_search (quasi-bilingual audit), data_validation (corpus QA), verb_paradigms_deep, deity_identification, divergence_dating, build_visualizations."),
         ("28", "Round 28 stress-tests H_AS: hattic_deep finds a fatal typology mismatch (Hattic prefix-dominant; LA suffix-dominant); anatolian_bayesian_revalidation runs the formal Bayesian framework with H_AS added and finds H_TYRS still dominant at ~97%, H_AS posterior negligible. exotic_families_test rules out Kassite/NEC/Elamite/Sumerian/Med. cretan_hieroglyphic_deep confirms CH as the immediate parent script. a_ta_i_301_wa_ja settles divine-name reading."),
     ]),
    ("Phase 9: ML revalidation (Round 29)",
     [
         ("29", "ml_revalidation re-runs the Round 22 phonotactic test under SIX entirely different methodologies. Etruscan first in 5/6 methods (replacing Lemnian rank-1), Eteocretan top-3 in 7/7. lb_continuity_audit quantifies LA->LB inheritance and supports H_SUBSTRATE over H_REPLACE. knowledge_graph + new_lexical_hypotheses + build_report_pdf consolidate the project."),
     ]),
    ("Phase 10: H_NEO unifying model (Round 30)",
     [
         ("30", "neolithic_substrate_test proposes H_NEO: LA is the last administrative witness of a Neolithic Aegean substrate carried by the first Anatolian farmers c. 7000 BCE.  This unifies all surviving evidence: LA's Tyrsenian-areal phonotactics (the substrate is shared); the failed sound correspondences (substrate is too deep for genetic rules); the divergence-dating window; LA->LB continuity (substrate persists into Greek); and the Pre-Greek + Anatolian + Eteocretan parallels (all are surface manifestations of the same Neolithic stratum). eteocretan_full_audit confirms Eteocretan as a late Minoan descendant. keftiu_deep_extraction harvests Egyptian-Aegean evidence. trade_network reconstructs the supply chain. personal_names_etymology applies five-test etymology to the top-30 names."),
     ]),
]

# ---------------------------------------------------------------- writing

def write_results_txt(path: str, scanned: Dict[str, Dict[str, str]]) -> None:
    with io.open(path, "w", encoding=UTF8) as fh:
        fh.write("LINEAR A META-ANALYSIS v2 - Round 30 refresh\n")
        fh.write("=" * 70 + "\n\n")
        fh.write(f"Generated: {_dt.datetime.now(_dt.timezone.utc).isoformat(timespec='seconds')}\n")
        fh.write(f"Total catalogued entries:   {len(ANALYSES)}\n")
        fh.write(f"Total .py files on disk:    {sum(1 for v in scanned.values() if v['has_py'])}\n")
        fh.write(f"Total *_results.txt on disk:{sum(1 for v in scanned.values() if v['has_results'])}\n")
        fh.write("\n")

        # ---- catalogue health -------------------------------------------------
        fh.write("DISK SCAN INTEGRITY\n")
        fh.write("-" * 70 + "\n")
        catalogued = set(BY_NAME.keys())
        on_disk = set(scanned.keys())
        # Files on disk not in catalogue:
        missing_in_catalogue = sorted(on_disk - catalogued)
        if missing_in_catalogue:
            fh.write(f"\n{len(missing_in_catalogue)} on-disk file(s) NOT yet in catalogue:\n")
            for n in missing_in_catalogue:
                fh.write(f"  - {n} (py={scanned[n]['has_py']}, res={scanned[n]['has_results']})\n")
        # Catalogue entries with no on-disk script (probably renamed/lost):
        orphans = sorted(catalogued - on_disk)
        if orphans:
            fh.write(f"\n{len(orphans)} catalogued entry(ies) with no on-disk file:\n")
            for n in orphans:
                fh.write(f"  - {n}\n")
        # Catalogue entries with no _results.txt:
        no_results = sorted(a.name for a in ANALYSES if not a.has_results)
        if no_results:
            fh.write(f"\n{len(no_results)} catalogued entry(ies) without a _results.txt:\n")
            for n in no_results:
                fh.write(f"  - {n}\n")

        # ---- tier counts ------------------------------------------------------
        fh.write("\nTIER DISTRIBUTION\n")
        fh.write("-" * 70 + "\n")
        for t in "ABCDE":
            n = sum(1 for a in ANALYSES if a.tier == t)
            fh.write(f"  TIER {t}  {TIER_NAME[t]:32s}  {n:>3} analyses\n")

        # ---- status counts ----------------------------------------------------
        fh.write("\nSTATUS DISTRIBUTION\n")
        fh.write("-" * 70 + "\n")
        for s in (STATUS_RELEVANT, STATUS_SUPERSEDED, STATUS_REFUTED):
            n = sum(1 for a in ANALYSES if a.status == s)
            fh.write(f"  {s:18s}  {n:>3}\n")

        # ---- round histogram --------------------------------------------------
        fh.write("\nROUND-OF-ADDITION HISTOGRAM\n")
        fh.write("-" * 70 + "\n")
        from collections import Counter
        round_hist = Counter(a.round_added for a in ANALYSES)
        for r in sorted(round_hist):
            fh.write(f"  Round {r:>2}  {'#' * round_hist[r]:30s}  ({round_hist[r]})\n")

        # ---- top-10 -----------------------------------------------------------
        fh.write("\nTOP-10 MUST-READ ANALYSES (project state, May 2026)\n")
        fh.write("-" * 70 + "\n")
        for i, name in enumerate(TOP_TEN_BASENAMES, 1):
            a = BY_NAME.get(name)
            if a is None:
                fh.write(f"  {i:>2}. (missing from catalogue: {name})\n")
                continue
            fh.write(f"  {i:>2}. {a.name}  [TIER {a.tier}]\n")
            fh.write(f"      {a.key_finding}\n")

        # ---- contradictions ---------------------------------------------------
        fh.write("\nCONTRADICTIONS BETWEEN ANALYSES\n")
        fh.write("-" * 70 + "\n")
        for c in CONTRADICTIONS:
            fh.write(f"\n* {c['title']}\n")
            for line in _wrap(c['detail'], 70):
                fh.write(f"    {line}\n")

        # ---- per-tier ranked listing -----------------------------------------
        for tier in "ABCDE":
            entries = sorted(
                (a for a in ANALYSES if a.tier == tier),
                key=lambda x: (-x.impact, x.name),
            )
            fh.write(f"\n\n{TIER_NAME[tier]} - {len(entries)} analyses\n")
            fh.write("=" * 70 + "\n")
            for a in entries:
                fh.write(f"\n{a.name}  [R={a.robustness} C={a.contribution} Rep={a.replicability} impact={a.impact}]\n")
                fh.write(f"  Round added: {a.round_added}    Status: {a.status}\n")
                fh.write(f"  Purpose:     {a.purpose}\n")
                fh.write(f"  Key finding: {a.key_finding}\n")
                if a.notes:
                    fh.write(f"  Notes:       {a.notes}\n")
                if a.redundant_with:
                    fh.write(f"  Redundant:   {', '.join(a.redundant_with)}\n")
                if a.contradicts:
                    fh.write(f"  Contradicts: {', '.join(a.contradicts)}\n")
                if a.superseded_by:
                    fh.write(f"  Superseded:  {', '.join(a.superseded_by)}\n")
                if not a.has_results:
                    fh.write("  (no _results.txt on disk)\n")


def _wrap(text: str, width: int) -> List[str]:
    """Tiny word-wrap that respects existing line breaks."""
    out: List[str] = []
    for para in text.split("\n"):
        words = para.split()
        line = ""
        for w in words:
            if line and len(line) + 1 + len(w) > width:
                out.append(line)
                line = w
            else:
                line = (line + " " + w) if line else w
        if line:
            out.append(line)
    return out


# ---------------------------------------------------------------- master index

def _md_table_row(*cells: str) -> str:
    return "| " + " | ".join(cells) + " |"


def write_master_index(path: str, scanned: Dict[str, Dict[str, str]]) -> None:
    n_total = len(ANALYSES)
    py_count = sum(1 for v in scanned.values() if v['has_py'])
    res_count = sum(1 for v in scanned.values() if v['has_results'])
    today = _dt.date.today().isoformat()

    with io.open(path, "w", encoding=UTF8) as fh:
        fh.write("# Linear A Master Index (v2 - Round 30)\n\n")
        fh.write(
            f"This directory contains **{n_total}** computational analyses across "
            f"30 rounds of the Linear A decipherment project.  Each analysis is "
            f"a standalone Python script, in most cases with a matching "
            f"`*_results.txt` output file.\n\n"
        )
        fh.write(f"On disk: {py_count} `.py` files and {res_count} `*_results.txt` "
                 f"files in `analysis/` as of {today}.\n\n")
        fh.write("Refreshed by `meta_analysis_v2.py` on " + today + ".\n\n")

        fh.write("## How to run\n\n")
        fh.write("```bash\n")
        fh.write("source /d/PyEnv/312/Scripts/activate\n")
        fh.write("python E:/OneDrive/Coding/LinA/analysis/<script_name>.py\n")
        fh.write("```\n\n")

        fh.write("## Corpus\n\n")
        fh.write("- Primary source: `data/lineara.xyz/inscriptions.json` (1,721 inscriptions)\n")
        fh.write("- Secondary source: `data/lineara2-inscriptions/`\n")
        fh.write("- Built indexes: `analysis/indexes/*.json`\n")
        fh.write("- Compact export: `data/linear_a_corpus.tsv`\n\n")

        # ---- top-10 -----------------------------------------------------------
        fh.write("## Top-10 must-read analyses (project state, Round 30)\n\n")
        for i, name in enumerate(TOP_TEN_BASENAMES, 1):
            a = BY_NAME[name]
            fh.write(f"{i}. **`{a.name}`** (Tier {a.tier}) - {a.key_finding}\n")
        fh.write("\n")

        # ---- tier sections ----------------------------------------------------
        for tier in "ABCDE":
            entries = sorted(
                (a for a in ANALYSES if a.tier == tier),
                key=lambda x: (-x.impact, x.name),
            )
            fh.write(f"## {TIER_NAME[tier]} ({len(entries)})\n\n")
            fh.write(_md_table_row("Script", "Round", "Status", "Key finding", "R", "C", "Rep") + "\n")
            fh.write(_md_table_row("---", "---", "---", "---", "---", "---", "---") + "\n")
            for a in entries:
                fh.write(_md_table_row(
                    f"`{a.name}`",
                    str(a.round_added),
                    a.short_status,
                    _md_safe(a.key_finding),
                    str(a.robustness),
                    str(a.contribution),
                    str(a.replicability),
                ) + "\n")
            fh.write("\n")

        # ---- contradictions ---------------------------------------------------
        fh.write("## Contradictions between analyses\n\n")
        for c in CONTRADICTIONS:
            fh.write(f"### {c['title']}\n\n")
            fh.write(c["detail"] + "\n\n")

        # ---- supersession map -------------------------------------------------
        fh.write("## Supersession / redundancy map\n\n")
        fh.write("Read one per cluster:\n\n")
        clusters = [
            ("Vocabulary compendia",
             ["new_lexical_hypotheses", "comprehensive_glossary", "vocabulary_synthesis", "vocabulary_expansion"]),
            ("Morphology overview",
             ["morphology_strip", "prefix_paradigm", "deep_word_paradigm"]),
            ("Verb paradigms",
             ["verb_paradigms_deep", "verb_identification"]),
            ("Tablet pair / district",
             ["place_network", "tablet_pairs"]),
            ("Phaistos Disc",
             ["phaistos_disc", "phaistos_disc_deep"]),
            ("*301 sign value",
             ["sign301_brute_force", "sign301_joreading", "sign301_analysis"]),
            ("Etruscan lexical comparisons",
             ["etruscan_full_sweep", "etruscan_comparison", "etruscan_dedicatory"]),
            ("Hurrian refutations",
             ["hurrian_comparison", "hurrian_lexical_search", "admin_hurrian", "number_words"]),
            ("Libation formula",
             ["tyrsenian_formula", "formula_full_translation", "tyrsenian_translations", "c_libation_formula", "formula_significance"]),
            ("Cretan Hieroglyphic",
             ["cretan_hieroglyphic_deep", "cretan_hieroglyphic"]),
            ("Eteocretan",
             ["eteocretan_full_audit", "eteocretan_backread"]),
            ("ML phonotactic clustering",
             ["ml_revalidation", "ml_family_classifier"]),
            ("Anatolian substrate",
             ["anatolian_bayesian_revalidation", "anatolian_substrate_test", "hattic_deep"]),
            ("Project meta-index",
             ["meta_analysis_v2", "meta_analysis", "master_index"]),
            ("Dashboard / report",
             ["build_report_pdf", "build_dashboard_v2", "build_dashboard", "build_visualizations", "knowledge_graph"]),
        ]
        for title, items in clusters:
            primary = items[0]
            tail = " > ".join(f"`{n}`" for n in items[1:])
            line = f"- **{title}**: prefer `{primary}`"
            if tail:
                line += f" over {tail}"
            fh.write(line + "\n")
        fh.write("\n")

        # ---- thematic grouping -----------------------------------------------
        fh.write("## Thematic grouping\n\n")
        fh.write("**Family-affinity hypothesis testing**\n")
        fh.write("- `bayesian_family_inference`, `ml_family_classifier`, `ml_revalidation`, `etruscan_head_to_head`, `hypothesis_scorecard`, `comparative_method`, `red_team_review`, `significance_testing`\n")
        fh.write("- `hurrian_comparison`, `hurrian_lexical_search`, `admin_hurrian`, `number_words` (Hurrian REFUTED)\n")
        fh.write("- `etruscan_comparison`, `etruscan_full_sweep`, `etruscan_dedicatory`, `proto_tyrsenian`, `admin_tyrsenian`, `tyrsenian_formula`, `tyrsenian_translations`, `tyrsenian_evidence_aggregation` (Tyrsenian areal/typological, NOT genetic)\n")
        fh.write("- `sound_correspondences_test`, `divergence_dating` (Genetic Tyrsenian REJECTED, deep ancestor required)\n")
        fh.write("- `anatolian_substrate_test` (SUPERSEDED) + `anatolian_bayesian_revalidation` + `hattic_deep` + `exotic_families_test` (Anatolian / exotics REJECTED)\n")
        fh.write("- `neolithic_substrate_test` (current Round 30 unifying H_NEO model)\n")
        fh.write("- `lb_continuity_audit`, `cypro_minoan`, `cretan_hieroglyphic_deep`, `eteocretan_full_audit` (script-and-language continuity)\n")
        fh.write("\n")

        fh.write("**Decipherment / vocabulary**\n")
        fh.write("- `comprehensive_glossary`, `new_lexical_hypotheses`, `vocabulary_synthesis`, `vocabulary_expansion`, `top20_readings`\n")
        fh.write("- `improved_parser`, `numeric_systems`, `commodity_grades`, `fraction_contexts`, `quantity_histogram`\n")
        fh.write("- `c_libation_formula`, `formula_full_translation`, `tyrsenian_formula`, `formula_significance`, `formula_sequence_mining`\n")
        fh.write("- `silver_pin_KNZf31`, `phaistos_disc`, `phaistos_disc_deep`, `metal_inscriptions`, `inked_inscriptions_deep`\n")
        fh.write("- `bilingual_search`, `keftiu_deep_extraction` (external evidence)\n")
        fh.write("\n")

        fh.write("**Morphology and grammar**\n")
        fh.write("- `morphology_strip`, `prefix_paradigm`, `pertinentive_network`, `deep_word_paradigm`, `re_suffix_analysis`\n")
        fh.write("- `verb_identification`, `verb_paradigms_deep`, `a_ta_i_301_wa_ja`\n")
        fh.write("- `place_suffixes`, `personal_name_structure`, `personal_names_etymology`\n")
        fh.write("\n")

        fh.write("**Sites, scribes, archives**\n")
        fh.write("- `place_network`, `gazetteer`, `khania_corpus`, `zakros_corpus`, `overseas_inscriptions`, `thera_deep`, `hagia_triada_archive`\n")
        fh.write("- `scribe_analysis`, `scribe_dialect_patterns`, `site_signature`\n")
        fh.write("- `tablet_pairs`, `tablet_translations`, `tablet_side_comparison`, `ht117_deep`, `full_translation_HT31`\n")
        fh.write("- `trade_network` (Round 30 supply-chain reconstruction)\n")
        fh.write("\n")

        fh.write("**Signs, phonology, script**\n")
        fh.write("- `sign301_analysis`, `sign301_brute_force`, `sign301_joreading`, `syllabary_gaps`\n")
        fh.write("- `b_statistical_profile`, `bigram_transitions`, `cross_script_signs`, `script_form_comparison`\n")
        fh.write("- `cretan_hieroglyphic`, `cretan_hieroglyphic_deep`\n")
        fh.write("\n")

        fh.write("**Statistics, methodology, infrastructure**\n")
        fh.write("- `significance_testing`, `red_team_review`, `comparative_method`, `hypothesis_scorecard`, `swadesh_comparison`\n")
        fh.write("- `summary_statistics`, `hapax_contexts`, `word_frequency_deep`, `unsupervised_clustering`, `negative_space`, `reduplication_compounding`\n")
        fh.write("- `damage_uncertainty`, `data_validation`, `corpus_index`, `temporal_variation`, `testable_predictions`\n")
        fh.write("- `information_theoretic`, `fragment_reconstruction`\n")
        fh.write("- `build_report_pdf`, `build_dashboard_v2`, `build_visualizations`, `build_grammar`, `knowledge_graph`, `update_findings`, `conclusions`, `meta_analysis`, `meta_analysis_v2`, `master_index`, `query_corpus`, `final_report`, `overnight_log`\n")
        fh.write("\n")

        # ---- alphabetical detail ---------------------------------------------
        fh.write("## Alphabetical detail\n\n")
        fh.write(_md_table_row("Script", "Tier", "Round", "Status", "Key finding") + "\n")
        fh.write(_md_table_row("---", "---", "---", "---", "---") + "\n")
        for a in sorted(ANALYSES, key=lambda x: x.name.lower()):
            fh.write(_md_table_row(
                f"`{a.name}`",
                a.tier,
                str(a.round_added),
                a.short_status,
                _md_safe(a.key_finding),
            ) + "\n")
        fh.write("\n")

        # ---- open questions --------------------------------------------------
        fh.write("## Open questions / gaps (Round 30)\n\n")
        fh.write("1. **Verb conjugation paradigm** - U-NA-(RU-)KA-NA- + -SI/-TI/-JA-SI is the strongest verb-like paradigm; full conjugation grid still unattested.\n")
        fh.write("2. **Specific deity identification** - 'the Lady' (JA-SA-SA-RA-ME) is a title, not a name; *301-bearing male sky-god proposed but not named.\n")
        fh.write("3. **No Rosetta Stone** - the closest substitutes are LB place-name descendants, the Egyptian Keftiu corpus (`keftiu_deep_extraction`) and the Dreros 1 Eteocretan bilingual (`eteocretan_full_audit`).\n")
        fh.write("4. **Sign *301 phonetic value** - JO is best candidate; brute-force test gives modest support.\n")
        fh.write("5. **~30% of tokens** still unidentified content words.\n")
        fh.write("6. **Form A/B paradigm** - n=4 underpowered; needs 6+ more triple-observations.\n")
        fh.write("7. **Systematic sound correspondences** - none documented; only ad-hoc rules. Sound_correspondences_test confirms genetic Tyrsenian fails.\n")
        fh.write("8. **Genetic vs areal vs Neolithic substrate** - H_NEO is the most parsimonious unifying model under the present evidence; new evidence (peak-sanctuary excavations, additional bilinguals) could discriminate further.\n")
        fh.write("9. **Admin headers** (A-DU, JE-DI, DA-QE-RA, ...) - function known, exact meaning unknown.\n")
        fh.write("\n")


def _md_safe(s: str) -> str:
    """Escape pipe characters so markdown tables render correctly."""
    return s.replace("|", "\\|")


# ---------------------------------------------------------------- TIMELINE.md

def write_timeline(path: str) -> None:
    today = _dt.date.today().isoformat()
    with io.open(path, "w", encoding=UTF8) as fh:
        fh.write("# Linear A Decipherment Project: 30-Round Timeline\n\n")
        fh.write(
            "Evolution of the project's main thesis across 30 rounds.\n\n"
            f"Generated by `analysis/meta_analysis_v2.py` on {today}.\n\n"
        )

        fh.write("## TL;DR\n\n")
        fh.write(
            "1. Linear A is **administratively decipherable** "
            "(KU-RO arithmetic, commodity hierarchies, place names, ~70 confirmed lexical entries).\n"
            "2. Genetic affiliation to **Hurrian** is REJECTED (Round 14).\n"
            "3. Genetic affiliation to **Tyrsenian (Etruscan/Lemnian)** is REJECTED "
            "(Round 26 sound correspondences fail); areal/typological similarity confirmed.\n"
            "4. **Anatolian substrate (Hattic-related)** is REJECTED "
            "(Round 28 Bayesian re-test; morphological-typology mismatch).\n"
            "5. **Exotic families** (Kassite, NEC, Elamite, Sumerian, Mediterranean) are REJECTED (Round 28).\n"
            "6. Round 30 **H_NEO** model: Linear A is the last administrative witness of a Neolithic "
            "Anatolian-Aegean substrate (~7000 BCE) that also seeded Pre-Greek and (later) Tyrsenian. "
            "H_NEO is compatible with all surviving evidence and explains why H_AREA is true.\n\n"
        )

        for phase_title, rounds in TIMELINE_PHASES:
            fh.write(f"## {phase_title}\n\n")
            for label, body in rounds:
                fh.write(f"**Round{'s' if '-' in label else ''} {label}**\n\n")
                fh.write(body + "\n\n")

        fh.write("## Hypothesis lifecycle\n\n")
        fh.write(
            "| Hypothesis | Proposed | Status | Killed in round |\n"
            "|---|---|---|---|\n"
            "| Hurrian (genetic)            | R1  | REJECTED            | R14 |\n"
            "| Indo-European / Anatolian    | R5  | REJECTED            | R20 (significance_testing + comparative_method) |\n"
            "| Semitic                      | R5  | REJECTED            | R20 |\n"
            "| Tyrsenian (genetic)          | R15 | REJECTED            | R26 (sound_correspondences_test) |\n"
            "| Tyrsenian (areal / typological) | R20 | ALIVE - reframed | reinterpreted under H_NEO at R30 |\n"
            "| Pure language isolate        | R5  | RESIDUAL            | reduced to ~3% by R25 Bayesian |\n"
            "| Anatolian substrate (Hattic) | R27 | REJECTED            | R28 (anatolian_bayesian_revalidation, hattic_deep) |\n"
            "| Kassite / NEC / Elamite / Sumerian / Med | R28 | REJECTED | R28 (exotic_families_test) |\n"
            "| H_NEO Neolithic Aegean substrate | R30 | ACTIVE          | - |\n"
            "\n"
        )

        fh.write("## Key methodological inflection points\n\n")
        fh.write(
            "- **Round 2**: improved_parser proves KU-RO = 'total' arithmetically (p=0.001). The first decisive result.\n"
            "- **Round 14**: hurrian_lexical_search shows top matches collapse to multi-spelling artefacts. Hurrian killed.\n"
            "- **Round 20**: significance_testing + red_team_review introduce BH-FDR correction and adversarial baseline-testing.  8 of 14 claims survive.\n"
            "- **Round 22**: ml_family_classifier - first reproducible vocabulary-free quantitative answer to family-affinity. Tyrsenian-areal posterior.\n"
            "- **Round 25**: bayesian_family_inference quantifies the posterior at 94.26%.\n"
            "- **Round 26**: sound_correspondences_test demonstrates genetic Tyrsenian fails the comparative method's regularity test.\n"
            "- **Round 28**: anatolian_bayesian_revalidation reverses Round 27's heuristic ledger by formal Bayesian update.\n"
            "- **Round 29**: ml_revalidation under SIX methodologies updates Round 22's Lemnian rank-1 to Etruscan rank-1.\n"
            "- **Round 30**: neolithic_substrate_test proposes H_NEO unifying model.\n"
            "\n"
        )

        fh.write("## Pointers\n\n")
        fh.write("- Full ranked tier table: see [`analysis/MASTER_INDEX.md`](analysis/MASTER_INDEX.md).\n")
        fh.write("- Full results breakdown: see [`analysis/meta_analysis_v2_results.txt`](analysis/meta_analysis_v2_results.txt).\n")
        fh.write("- Top-10 must-read: see the top of `MASTER_INDEX.md`.\n")
        fh.write("- White paper (most recent): [`WHITE_PAPER_v3.md`](WHITE_PAPER_v3.md).\n")


# ---------------------------------------------------------------- main

def main() -> int:
    if not os.path.isdir(ANA):
        print(f"ERROR: analysis directory not found at {ANA}", file=sys.stderr)
        return 1

    scanned = scan_directory()
    write_results_txt(RESULTS_PATH, scanned)
    write_master_index(MASTER_INDEX_PATH, scanned)
    write_timeline(TIMELINE_PATH)

    print(f"Wrote {RESULTS_PATH}")
    print(f"Wrote {MASTER_INDEX_PATH}")
    print(f"Wrote {TIMELINE_PATH}")
    print(f"Catalogued analyses: {len(ANALYSES)}")
    print(f"On-disk .py files:   {sum(1 for v in scanned.values() if v['has_py'])}")
    print(f"On-disk results:     {sum(1 for v in scanned.values() if v['has_results'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
