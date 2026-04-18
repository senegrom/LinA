"""
Master index generator.

Produces a browsable index of all analyses performed in this project.
Each entry has: script name, purpose, key findings, line count, coverage.
"""
import os
from pathlib import Path

ANALYSIS_DIR = Path("E:/OneDrive/Coding/LinA/analysis")
OUT = ANALYSIS_DIR / "MASTER_INDEX.md"

# Curated descriptions of each analysis
ANALYSES = [
    ("af_structural_network", "Structural parsing + network analysis",
     "Parses tablets into header/entry/total, verifies arithmetic, builds word co-occurrence network"),
    ("admin_hurrian", "Hurrian reading of admin vocabulary",
     "Tests Hurrian etymologies for admin terms; mostly refutes Hurrian hypothesis"),
    ("admin_tyrsenian", "Tyrsenian reading of admin vocabulary",
     "Tests Etruscan etymologies; SI-KA='inscribed' = strongest match (6x on nodules)"),
    ("b_statistical_profile", "Phonological statistics",
     "Vowel frequencies (a=40%, o=6%), consonant distribution, word length, hapax ratio"),
    ("bigram_transitions", "Syllable bigram analysis",
     "795 distinct bigrams, top: sa-ra, ku-ro, a-ta. PMI and phonotactic constraint analysis"),
    ("c_libation_formula", "Libation formula paradigm extraction",
     "36 formula inscriptions segmented into 6 positions, Form A/B alternation discovered"),
    ("commodity_grades", "Compound logogram analysis",
     "80 compound logograms; oil hierarchy OLE+U > +DI > +MI > +KI > +E"),
    ("cross_script_signs", "AB vs A-only sign comparison",
     "AB signs give Linear B phonetic values; A-only signs fill Greek syllabary gaps"),
    ("cypro_minoan", "Cypro-Minoan comparative analysis",
     "5/6 Tyrsenian hypothesis tests PASS. -TI locative dominance 35%"),
    ("d_substrate_matching", "Pre-Greek substrate vocabulary match",
     "259 Pre-Greek etyma tested; 21 strong matches with semantic context"),
    ("deep_word_paradigm", "Stem-paradigm reconstruction",
     "9 productive stems with 3+ affix combinations, full KA-NA/*301/SA-SA-RA paradigms"),
    ("eteocretan_backread", "Eteocretan-to-Linear-A back-reading",
     "I-NA-I-DA found on IOZa11 — 'it pleased' on ritual stone vessel"),
    ("etruscan_comparison", "Etruscan vocabulary + morphology comparison",
     "Tyrsenian hypothesis beats Hurrian on every morphological test"),
    ("etruscan_dedicatory", "Etruscan dedication formula parallels",
     "15 Etruscan dedications analysed; 7 structural isomorphisms with libation formula"),
    ("etruscan_full_sweep", "Full Etruscan 191-word sweep",
     "Numbers absent, most vocab at chance level, but morphology matches strongly"),
    ("formula_full_translation", "Best-available formula translation",
     "Structural ~70%, lexical ~25%. Full Pyrgi-tablet style parse"),
    ("formula_sequence_mining", "Repeated multi-word sequences",
     "15 repeated 2-grams, 3 repeated 3-grams across distinct inscriptions"),
    ("formula_significance", "Statistical significance of formula correlation",
     "100% coherence across triple-observed attestations, zero exceptions"),
    ("formula_translation", "First-pass formula translation attempt",
     "23 published proposals reviewed; A-TA-I='attai'?(father) tested"),
    ("fraction_contexts", "Fraction usage by commodity/site/support",
     "292 fraction tokens; 1/2 dominant, 1/16 and 1/60 for high-value commodities"),
    ("ht117_deep", "HT117 personnel list deep analysis",
     "17 entries, 5 cross-referenced with other tablets. MA-KA-RI-TE=Etruscan maru"),
    ("hurrian_comparison", "Systematic Hurrian grammar tests",
     "8 tests: phonology/morphology compatible, but lexicon + numbers REFUTE"),
    ("hurrian_lexical_search", "87-word Hurrian lexical sweep",
     "Top matches: DA-RI-DA=tari-ta(fire-allat), TI-SA=tisa(heart), KA-SI=kazi(cup)"),
    ("hypothesis_scorecard", "Final hypothesis scoring",
     "Tyrsenian wins (24/35) as best falsifiable; Isolate (30/35) only trivially"),
    ("improved_parser", "Multi-commodity tablet parsing",
     "25 simple KU-RO tablets, 47% arithmetic verified"),
    ("kana_investigation", "KA-NA divine name investigation",
     "13 inscriptions, 10 ritual. KA-NA = divine name or divine epithet (4/5 stars)"),
    ("linear_b_parallel", "Linear A / Linear B shared vocabulary",
     "37/175 LB words match LA. Athena confirmed. TITLE/ACTION absent = Greek innovation"),
    ("metal_inscriptions", "Metal-object dedicatory inscriptions",
     "7 inscriptions analysed. Female Mother-Goddess cult confirmed in metal votives"),
    ("morphology_strip", "Systematic affix-stripping",
     "20% of word tokens have recognisable suffix; ritual texts 2x more suffixed than admin"),
    ("number_words", "Number word search",
     "6/10 Hurrian numbers ABSENT. Strong evidence against Hurrian hypothesis"),
    ("numeric_systems", "Full numeric/metrology analysis",
     "1297 integers, max 3000. Base-60 fractions. Near-Eastern metrological influence"),
    ("pertinentive_network", "The -SI pertinentive suffix network",
     "36 -SI tokens, 28 stems. -SI/-TI alternation = Etruscan pertinentive/locative"),
    ("personal_name_structure", "Minoan personal name onomastics",
     "476 candidate names, -NA gentilicium pattern confirmed (Etruscan parallel)"),
    ("phaistos_disc", "Phaistos Disc under Tyrsenian framework",
     "7 exact repeats, Form A/B structure, closing KI-TI colophon"),
    ("place_network", "Place-name administrative network",
     "HT 86/95 share 6 place names = same district, different records"),
    ("place_suffixes", "Place-name ending patterns",
     "32 candidates. PA-I-TO (-TO), KU-NI-SU (-SU), SU-KI-RI-TA (-TA) match pre-Greek endings"),
    ("prefix_paradigm", "Prefix paradigm analysis",
     "53 productive stems with 2+ prefixes. U-NA-/U-NA-RU- extension on KA-NA confirmed"),
    ("proto_tyrsenian", "Proto-Tyrsenian reconstruction",
     "Full Kaminia stele analysed. MU-RU=mulu confirmed as Tyrsenian cognate"),
    ("sasara_investigation", "JA-SA-SA-RA-ME divine name investigation",
     "SA-SA-RA = Anatolian/Luwian ishasara 'Lady'. A TITLE not a name. Proto-PO-TI-NI-JA"),
    ("scribe_analysis", "Scribal hand analysis",
     "102 scribes, 51 substantive. 42 spelling variants, 3 commodity specialists"),
    ("scribe_dialect_patterns", "Scribal dialect / variant-sign preferences",
     "PA/PA2/PA3 etc. preferences differ by scribe. Scribal schools evidence"),
    ("semantic_fields", "Words clustered by commodity co-occurrence",
     "39.5% semantic coverage. Grain:47, Oil:14, Wine:27, Personnel:28 exclusive words"),
    ("sign301_analysis", "Sign *301 distributional analysis",
     "*301 = 4th most frequent sign (290x). 82% standalone on nodules"),
    ("sign301_joreading", "Test *301 = JO hypothesis",
     "JO substitution produces phonotactically valid forms; fills J-series gap"),
    ("site_signature", "Per-site linguistic signatures",
     "12 sites profiled. Ritual (-ME/-JA) vs admin (-SI/-TI) suffix profiles differ"),
    ("summary_statistics", "Definitive corpus numbers",
     "1721 inscriptions, 8600 tokens, 974 unique words, 66% coverage"),
    ("syllabary_gaps", "Linear B syllabary gaps filled by A-only signs",
     "JO, QO, WU, ZI gaps. *301→JO strongest candidate"),
    ("tablet_pairs", "Tablet-pair cross-referencing",
     "11 pairs share 3+ words. HT 86/95 grain district tablets align"),
    ("tablet_translations", "10 HT tablets fully annotated",
     "6 arithmetic verifications, personal name networks, place name geography"),
    ("thera_deep", "Thera/Akrotiri inscriptions",
     "18 inscriptions pre-1628 BCE. KA-A-SI-TE possibly = later Greek kassiteros 'tin'"),
    ("translatability_index", "Per-inscription translatability scoring",
     "1675 inscriptions ranked. 31 fully translatable (score=1.0)"),
    ("tyrsenian_formula", "Formula reinterpreted under Tyrsenian",
     "Pyrgi-tablet structural parallel. Form A=dedicatory, Form B=locative"),
    ("vocabulary_synthesis", "5-tier vocabulary compilation",
     "66.4% corpus coverage. 434 personal names identified by position"),
    ("word_frequency_deep", "Comprehensive word frequency",
     "880 unique multi-syl word types, 78% hapax (extraordinarily high)"),
]

def main():
    content = [
        "# Linear A Analysis Index",
        "",
        f"This directory contains {len(ANALYSES)} computational analyses of the Linear A corpus.",
        "Each analysis is a standalone Python script with a matching `*_results.txt` output file.",
        "",
        "## How to run",
        "",
        "```bash",
        "source /d/PyEnv/312/Scripts/activate",
        "python E:/OneDrive/Coding/LinA/analysis/<script_name>.py",
        "```",
        "",
        "## Corpus",
        "",
        "- Primary source: `data/lineara.xyz/inscriptions.json` (1,721 inscriptions)",
        "- Compact export: `data/linear_a_corpus.tsv`",
        "- Full transliterations: `data/corpus_transliterated.txt`",
        "",
        "## Analyses (alphabetical)",
        "",
        "| Script | Purpose | Key Finding |",
        "|--------|---------|-------------|",
    ]

    for name, purpose, finding in sorted(ANALYSES):
        # Check files exist
        py = ANALYSIS_DIR / f"{name}.py"
        results = ANALYSIS_DIR / f"{name}_results.txt"
        marker = ""
        if py.exists() and results.exists():
            marker = "OK"
        elif py.exists():
            marker = "no-results"
        else:
            marker = "MISSING"
        content.append(f"| `{name}` [{marker}] | {purpose} | {finding} |")

    content.extend([
        "",
        "## Thematic grouping",
        "",
        "**Hypothesis testing:**",
        "- `hurrian_comparison`, `hurrian_lexical_search`, `admin_hurrian`, `number_words` — Hurrian (REFUTED)",
        "- `etruscan_comparison`, `etruscan_full_sweep`, `etruscan_dedicatory`, `proto_tyrsenian`, `admin_tyrsenian`, `tyrsenian_formula` — Tyrsenian (LEADING)",
        "- `d_substrate_matching` — Pre-Greek substrate",
        "- `linear_b_parallel` — Linear B bilingual vocabulary",
        "- `cypro_minoan` — Cypro-Minoan comparison",
        "- `eteocretan_backread` — Eteocretan descendant comparison",
        "- `hypothesis_scorecard` — final aggregation",
        "",
        "**Morphology:**",
        "- `morphology_strip` — affix stripping",
        "- `prefix_paradigm` — prefix systems",
        "- `pertinentive_network` — -SI suffix network",
        "- `deep_word_paradigm` — full stem paradigms",
        "- `place_suffixes`, `personal_name_structure` — onomastic morphology",
        "",
        "**Formula and ritual:**",
        "- `c_libation_formula`, `formula_translation`, `formula_full_translation`, `tyrsenian_formula` — the libation formula",
        "- `formula_significance`, `formula_sequence_mining` — quantitative validation",
        "- `sasara_investigation`, `kana_investigation` — divine names",
        "- `metal_inscriptions` — dedicatory metal objects",
        "",
        "**Administrative:**",
        "- `af_structural_network`, `improved_parser` — tablet structure",
        "- `tablet_pairs`, `tablet_translations`, `ht117_deep` — specific tablets",
        "- `semantic_fields`, `place_network`, `scribe_analysis`, `scribe_dialect_patterns` — admin network",
        "- `commodity_grades` — compound logograms",
        "",
        "**Signs and phonology:**",
        "- `b_statistical_profile` — overall statistics",
        "- `sign301_analysis`, `sign301_joreading` — the key unknown sign",
        "- `syllabary_gaps`, `cross_script_signs` — sign inventory",
        "- `bigram_transitions` — phonotactics",
        "- `numeric_systems`, `fraction_contexts` — numerals and metrology",
        "",
        "**Meta:**",
        "- `word_frequency_deep`, `summary_statistics`, `vocabulary_synthesis`, `translatability_index` — corpus overview",
        "- `thera_deep`, `site_signature` — regional variation",
        "- `phaistos_disc` — disputed related artifact",
        "",
    ])

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(content))
    print(f"Done. Index written to {OUT}")
    print(f"  {len(ANALYSES)} analyses indexed")

if __name__ == "__main__":
    main()
