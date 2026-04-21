# Linear A Analysis Index

This directory contains 93 computational analyses of the Linear A corpus.
Each analysis is a standalone Python script with a matching `*_results.txt` output file.

## How to run

```bash
source /d/PyEnv/312/Scripts/activate
python E:/OneDrive/Coding/LinA/analysis/<script_name>.py
```

## Corpus

- Primary source: `data/lineara.xyz/inscriptions.json` (1,721 inscriptions)
- Compact export: `data/linear_a_corpus.tsv`
- Full transliterations: `data/corpus_transliterated.txt`

## Analyses (alphabetical)

| Script | Purpose | Key Finding |
|--------|---------|-------------|
| `admin_hurrian` [OK] | Hurrian reading of admin vocabulary | Tests Hurrian etymologies for admin terms; mostly refutes Hurrian hypothesis |
| `admin_tyrsenian` [OK] | Tyrsenian reading of admin vocabulary | Tests Etruscan etymologies; SI-KA='inscribed' = strongest match (6x on nodules) |
| `admin_vs_ritual_vocab` [OK] | Admin/ritual vocabulary contrast | 584 admin-only vs 184 ritual-only words. Register differentiation confirmed. |
| `af_structural_network` [no-results] | Structural parsing + network analysis | Parses tablets into header/entry/total, verifies arithmetic, builds word co-occurrence network |
| `b_statistical_profile` [no-results] | Phonological statistics | Vowel frequencies (a=40%, o=6%), consonant distribution, word length, hapax ratio |
| `bigram_transitions` [OK] | Syllable bigram analysis | 795 distinct bigrams, PMI and phonotactic constraint analysis |
| `bigram_transitions` [OK] | Syllable bigram analysis | 795 distinct bigrams, top: sa-ra, ku-ro, a-ta. PMI and phonotactic constraint analysis |
| `c_libation_formula` [no-results] | Libation formula paradigm extraction | 36 formula inscriptions segmented into 6 positions, Form A/B alternation discovered |
| `commodity_grades` [OK] | Compound logogram analysis | 80 compound logograms; oil hierarchy OLE+U > +DI > +MI > +KI > +E |
| `comprehensive_glossary` [OK] | Definitive 71-entry vocabulary list | 5-tier glossary spanning Confirmed → Functional. Covers ~65% of corpus. |
| `conclusions` [no-results] | 10-minute executive summary | Consolidated CONCLUSIONS.md covering methodology and findings |
| `cretan_hieroglyphic` [OK] | CH vs Linear A comparison | CH parent script (c.2100-1700 BCE) shares ~20% signs. Arkalochori axe bridge. |
| `cross_script_signs` [OK] | AB vs A-only sign comparison | AB signs give Linear B phonetic values; A-only signs fill Greek syllabary gaps |
| `cross_script_signs` [OK] | AB vs A-only sign comparison | AB signs give Linear B values; A-only signs fill Greek syllabary gaps |
| `cypro_minoan` [OK] | Cypro-Minoan comparative analysis | 5/6 Tyrsenian hypothesis tests PASS. -TI locative dominance 35% |
| `d_substrate_matching` [no-results] | Pre-Greek substrate vocabulary match | 259 Pre-Greek etyma tested; 21 strong matches with semantic context |
| `damage_uncertainty` [OK] | Tablet damage/preservation analysis | 102 pristine, 17 heavily damaged, 78 best study targets |
| `deep_word_paradigm` [OK] | Stem-paradigm reconstruction | 9 productive stems with 3+ affix combinations |
| `deep_word_paradigm` [OK] | Stem-paradigm reconstruction | 9 productive stems with 3+ affix combinations, full KA-NA/*301/SA-SA-RA paradigms |
| `eteocretan_backread` [OK] | Eteocretan-to-Linear-A back-reading | I-NA-I-DA found on IOZa11 — 'it pleased' on ritual stone vessel |
| `etruscan_comparison` [OK] | Etruscan vocabulary + morphology comparison | Tyrsenian hypothesis beats Hurrian on every morphological test |
| `etruscan_dedicatory` [OK] | Etruscan dedication formula parallels | 15 Etruscan dedications analysed; 7 structural isomorphisms with libation formula |
| `etruscan_full_sweep` [OK] | Full Etruscan 191-word sweep | Numbers absent, most vocab at chance level, but morphology matches strongly |
| `final_report` [no-results] | Comprehensive FINAL_REPORT.md generator | Definitive synthesis of all findings |
| `formula_full_translation` [OK] | Best-available formula translation | IOZa2 full parse: ~70% structural, ~25% lexical |
| `formula_full_translation` [OK] | Best-available formula translation | Structural ~70%, lexical ~25%. Full Pyrgi-tablet style parse |
| `formula_sequence_mining` [OK] | Repeated multi-word sequences | 15 repeated 2-grams, 3 repeated 3-grams |
| `formula_sequence_mining` [OK] | Repeated multi-word sequences | 15 repeated 2-grams, 3 repeated 3-grams across distinct inscriptions |
| `formula_significance` [OK] | Statistical significance of formula correlation | 100% coherence across triple-observed attestations, zero exceptions |
| `formula_translation` [OK] | First-pass formula translation attempt | 23 published proposals reviewed; A-TA-I='attai'?(father) tested |
| `fraction_contexts` [OK] | Fraction usage by commodity/site | 292 fraction tokens; 1/2 dominant universally |
| `fraction_contexts` [OK] | Fraction usage by commodity/site/support | 292 fraction tokens; 1/2 dominant, 1/16 and 1/60 for high-value commodities |
| `full_translation_HT31` [OK] | End-to-end HT31 translation | ~65% understanding: vessel inventory with KA-RO-PA3, SU-PU, SUPAL, QAPA |
| `hapax_contexts` [OK] | Hapax legomena analysis | 835 hapax (83.9% of vocabulary). Extreme agglutinative morphology. |
| `ht117_deep` [OK] | HT117 personnel list deep analysis | 17 entries, 5 cross-referenced with other tablets. MA-KA-RI-TE=Etruscan maru |
| `hurrian_comparison` [no-results] | Systematic Hurrian grammar tests | 8 tests: phonology/morphology compatible, but lexicon + numbers REFUTE |
| `hurrian_lexical_search` [no-results] | 87-word Hurrian lexical sweep | Top matches: DA-RI-DA=tari-ta(fire-allat), TI-SA=tisa(heart), KA-SI=kazi(cup) |
| `hypothesis_scorecard` [OK] | Final hypothesis scoring | Tyrsenian wins (24/35) as best falsifiable; Isolate (30/35) only trivially |
| `hypothesis_scorecard` [OK] | Language-family hypothesis scoring | Tyrsenian best falsifiable (24/35); Isolate trivially highest (30/35) |
| `improved_parser` [OK] | Multi-commodity tablet parsing | 25 simple KU-RO tablets, 47% arithmetic verified |
| `kana_investigation` [OK] | KA-NA divine name investigation | 13 inscriptions, 10 ritual. KA-NA = divine name or divine epithet (4/5 stars) |
| `ligature_analysis` [OK] | Compound logogram catalog | 142 ligature types, 439 tokens. OLE/GRA/VIN/VIR systems mapped |
| `linear_b_parallel` [OK] | Linear A / Linear B shared vocabulary | 37/175 LB words match LA. Athena confirmed. TITLE/ACTION absent = Greek innovation |
| `master_index` [no-results] | Index of all analyses | This document |
| `metal_inscriptions` [OK] | Metal-object dedicatory inscriptions | 7 inscriptions analysed. Female Mother-Goddess cult confirmed in metal votives |
| `morphology_strip` [OK] | Systematic affix-stripping | 20% of word tokens have recognisable suffix; ritual texts 2x more suffixed than admin |
| `number_words` [OK] | Number word search | 6/10 Hurrian numbers ABSENT. Strong evidence against Hurrian hypothesis |
| `numeric_systems` [OK] | Full numeric/metrology analysis | 1297 integers, 292 fractions, max=3000. Base-10 + base-60 mixed metrology |
| `numeric_systems` [OK] | Full numeric/metrology analysis | 1297 integers, max 3000. Base-60 fractions. Near-Eastern metrological influence |
| `personal_name_structure` [OK] | Minoan onomastics | 476 candidate names, Etruscan-style -NA gentilicium pattern |
| `personal_name_structure` [OK] | Minoan personal name onomastics | 476 candidate names, -NA gentilicium pattern confirmed (Etruscan parallel) |
| `pertinentive_network` [OK] | The -SI pertinentive suffix network | 36 -SI tokens, 28 stems. -SI/-TI alternation = Etruscan pertinentive/locative |
| `phaistos_disc` [OK] | Phaistos Disc under Tyrsenian framework | 7 exact repeats, Form A/B structure, closing KI-TI colophon |
| `phaistos_disc` [OK] | Phaistos Disc under Tyrsenian framework | 7 repeats, Form A/B structure, closing KI-TI colophon |
| `place_network` [OK] | Place-name administrative network | HT 86/95 share 6 place names = same district, different records |
| `place_suffixes` [OK] | Place-name ending patterns | 32 candidates. -TO, -SU, -TA, -NA match pre-Greek endings |
| `place_suffixes` [OK] | Place-name ending patterns | 32 candidates. PA-I-TO (-TO), KU-NI-SU (-SU), SU-KI-RI-TA (-TA) match pre-Greek endings |
| `prefix_paradigm` [OK] | Prefix paradigm analysis | 53 productive stems with 2+ prefixes |
| `prefix_paradigm` [OK] | Prefix paradigm analysis | 53 productive stems with 2+ prefixes. U-NA-/U-NA-RU- extension on KA-NA confirmed |
| `proto_tyrsenian` [OK] | Proto-Tyrsenian reconstruction | Full Kaminia stele analysed. MU-RU=mulu confirmed as Tyrsenian cognate |
| `quantity_histogram` [OK] | Magic-number / quantity analysis | 87.7% of quantities are round numbers. Decimal + base-5 dominance |
| `re_suffix_analysis` [OK] | The -RE suffix investigation | 44 -RE words. Likely dative/genitive II, matching Etruscan -e/-ra |
| `sasara_investigation` [OK] | JA-SA-SA-RA-ME divine name investigation | SA-SA-RA = Anatolian/Luwian ishasara 'Lady'. A TITLE not a name. Proto-PO-TI-NI-JA |
| `scribe_analysis` [OK] | Scribal hand analysis | 102 scribes, 51 substantive. 42 spelling variants, 3 commodity specialists |
| `scribe_dialect_patterns` [OK] | Scribal dialect / variant-sign preferences | PA/PA2/PA3 etc. preferences differ by scribe. Scribal schools evidence |
| `scribe_dialect_patterns` [OK] | Scribal variant-sign preferences | Different scribes show different PA/PA2/PA3, RA/RA2 preferences |
| `semantic_fields` [OK] | Words clustered by commodity co-occurrence | 39.5% semantic coverage. Grain:47, Oil:14, Wine:27, Personnel:28 exclusive words |
| `sign301_analysis` [no-results] | Sign *301 distributional analysis | *301 = 4th most frequent sign (290x). 82% standalone on nodules |
| `sign301_joreading` [OK] | Test *301 = JO | JO substitution phonotactically valid; fills J-series gap |
| `sign301_joreading` [OK] | Test *301 = JO hypothesis | JO substitution produces phonotactically valid forms; fills J-series gap |
| `silver_pin_KNZf31` [OK] | KNZf31 silver pin deep analysis | Longest non-tablet inscription. 3 -KE past-tense verbs. Hymn/catalogue genre. |
| `site_signature` [OK] | Per-site linguistic signatures | 12 sites profiled. Ritual (-ME/-JA) vs admin (-SI/-TI) suffix profiles differ |
| `site_signature` [OK] | Per-site linguistic signatures | 12 sites profiled. Ritual vs admin suffix profiles differ |
| `summary_statistics` [OK] | Definitive corpus numbers | 1721 inscriptions, 8600 tokens, 974 unique multi-syl words |
| `summary_statistics` [OK] | Definitive corpus numbers | 1721 inscriptions, 8600 tokens, 974 unique words, 66% coverage |
| `syllabary_gaps` [OK] | Linear B syllabary gaps | JO, QO, WU, ZI gaps; *301→JO strongest candidate |
| `syllabary_gaps` [OK] | Linear B syllabary gaps filled by A-only signs | JO, QO, WU, ZI gaps. *301→JO strongest candidate |
| `syntax_patterns` [OK] | Line-level syntax templates | 138 line patterns. WLN (Name+Logo+Number) is the canonical admin entry |
| `tablet_pairs` [OK] | Tablet-pair cross-referencing | 11 pairs share 3+ words. HT 86/95 grain district |
| `tablet_pairs` [OK] | Tablet-pair cross-referencing | 11 pairs share 3+ words. HT 86/95 grain district tablets align |
| `tablet_side_comparison` [OK] | Double-sided tablet analysis | 74 tablet pairs. Same-commodity format dominant. |
| `tablet_translations` [OK] | 10 HT tablets fully annotated | 6 arithmetic verifications, personal name networks, place name geography |
| `temporal_variation` [OK] | Chronological variation | 5 periods with 10+ inscriptions. LMIB dominates. Late POZc1 outlier |
| `testable_predictions` [OK] | 15 falsifiable predictions of the Tyrsenian hypothesis | Framework for future evidence testing |
| `thera_deep` [OK] | Thera/Akrotiri inscriptions | 18 inscriptions pre-1628 BCE. KA-A-SI-TE possibly = later Greek kassiteros 'tin' |
| `translatability_index` [OK] | Per-inscription translatability scoring | 1675 inscriptions ranked. 31 fully translatable (score=1.0) |
| `translatability_index` [OK] | Per-inscription translatability scoring | 1675 inscriptions ranked. 31 score=1.0 |
| `tyrsenian_evidence_aggregation` [OK] | Complete Tyrsenian case file | 34 evidence entries graded Very Strong → Weakness. The prosecutorial summary. |
| `tyrsenian_formula` [OK] | Formula reinterpreted under Tyrsenian | Pyrgi-tablet structural parallel confirmed |
| `tyrsenian_formula` [OK] | Formula reinterpreted under Tyrsenian | Pyrgi-tablet structural parallel. Form A=dedicatory, Form B=locative |
| `vocabulary_expansion` [OK] | Extended Etruscan vocabulary sweep | 5 exact + 5 substring matches. TU-RU-SA, A-RA, PA-RE added as candidates |
| `vocabulary_synthesis` [OK] | 5-tier vocabulary compilation | 66.4% corpus coverage. 434 personal names identified by position |
| `word_frequency_deep` [OK] | Comprehensive word frequency | 880 unique multi-syl word types, 78% hapax (extraordinarily high) |

## Thematic grouping

**Hypothesis testing:**
- `hurrian_comparison`, `hurrian_lexical_search`, `admin_hurrian`, `number_words` — Hurrian (REFUTED)
- `etruscan_comparison`, `etruscan_full_sweep`, `etruscan_dedicatory`, `proto_tyrsenian`, `admin_tyrsenian`, `tyrsenian_formula` — Tyrsenian (LEADING)
- `d_substrate_matching` — Pre-Greek substrate
- `linear_b_parallel` — Linear B bilingual vocabulary
- `cypro_minoan` — Cypro-Minoan comparison
- `eteocretan_backread` — Eteocretan descendant comparison
- `hypothesis_scorecard` — final aggregation

**Morphology:**
- `morphology_strip` — affix stripping
- `prefix_paradigm` — prefix systems
- `pertinentive_network` — -SI suffix network
- `deep_word_paradigm` — full stem paradigms
- `place_suffixes`, `personal_name_structure` — onomastic morphology

**Formula and ritual:**
- `c_libation_formula`, `formula_translation`, `formula_full_translation`, `tyrsenian_formula` — the libation formula
- `formula_significance`, `formula_sequence_mining` — quantitative validation
- `sasara_investigation`, `kana_investigation` — divine names
- `metal_inscriptions` — dedicatory metal objects

**Administrative:**
- `af_structural_network`, `improved_parser` — tablet structure
- `tablet_pairs`, `tablet_translations`, `ht117_deep` — specific tablets
- `semantic_fields`, `place_network`, `scribe_analysis`, `scribe_dialect_patterns` — admin network
- `commodity_grades` — compound logograms

**Signs and phonology:**
- `b_statistical_profile` — overall statistics
- `sign301_analysis`, `sign301_joreading` — the key unknown sign
- `syllabary_gaps`, `cross_script_signs` — sign inventory
- `bigram_transitions` — phonotactics
- `numeric_systems`, `fraction_contexts` — numerals and metrology

**Meta:**
- `word_frequency_deep`, `summary_statistics`, `vocabulary_synthesis`, `translatability_index` — corpus overview
- `thera_deep`, `site_signature` — regional variation
- `phaistos_disc` — disputed related artifact
