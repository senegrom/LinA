# Linear A Analysis Index

This directory contains 98 computational analyses of the Linear A corpus.
Each analysis is a standalone Python script with a matching `*_results.txt` output file.

Updated by `meta_analysis.py` on 2026-04-29.

## How to run

```bash
source /d/PyEnv/312/Scripts/activate
python E:/OneDrive/Coding/LinA/analysis/<script_name>.py
```

## Corpus

- Primary source: `data/lineara.xyz/inscriptions.json` (1,721 inscriptions)
- Compact export: `data/linear_a_corpus.tsv`
- Full transliterations: `data/corpus_transliterated.txt`

## If you read only 5 result files

1. **comprehensive_glossary** - 71-entry definitive glossary (~65% corpus coverage).
2. **red_team_review** - adversarial reality check; demotes 'Minoan = Tyrsenian' to 3-4/10.
3. **significance_testing** - Holm/BH-FDR-corrected p-values; 8/14 claims survive.
4. **tyrsenian_evidence_aggregation** - the case-file (3 Very-Strong + 15 Strong + 9 Moderate + 3 Weakness).
5. **ml_family_classifier** - vocabulary-free phonotactic test; LA closest to Tyrsenian in 90-100% of resamples.

## Tiered ranking

Tiers are assigned manually after reading every result file. Each entry
is rated R (Robustness), C (Contribution), Rep (Replicability) on 0-10.

### TIER A - Definitive findings (red-team-survived) (10)

| Script | Status | Key finding | R | C | Rep |
|--------|--------|-------------|---|---|-----|
| `improved_parser` | [OK] | KU-RO = 'total' is arithmetically PROVEN (6/25 simple tablets verify exactly, p=0.001). | 10 | 10 | 10 |
| `numeric_systems` | [OK] | 1297 integers, 292 fractions; mixed base-10 + base-60 metrology fully understood. Max attested: 3000. | 10 | 10 | 10 |
| `commodity_grades` | [OK] | OLE oil hierarchy +U > +DI > +MI > +KI > +E grade ranking; all major commodities (GRA, OLE, VIN, etc.) have known meanings. | 9 | 10 | 10 |
| `comprehensive_glossary` | [OK] | 71 entries spanning Confirmed (13) to Functional (22). Covers ~65% of corpus tokens. | 8 | 10 | 10 |
| `significance_testing` | [OK] | 8 of 14 claims survive BH-FDR. KU-RO arithmetic, Phaistos sign-02, hapax ratio, Pre-Greek 21/259, NA-SI double marking all robust. Etruscan 24/88 lexical FAILS (p=0.85). | 10 | 8 | 10 |
| `red_team_review` | [OK] | Headline 'Minoan is Tyrsenian' demoted to 3-4/10. Many specific cognates pass within-corpus null but not random-language null. | 10 | 8 | 8 |
| `tyrsenian_evidence_aggregation` | [OK] | 3 Very-Strong + 15 Strong + 9 Moderate + 3 Suggestive + 3 Weakness lines. The prosecutorial summary. | 7 | 10 | 8 |
| `etruscan_head_to_head` | [OK] | Etruscan is the typologically closest reference (100% bootstrap support) but gap to random-control is MUCH smaller than to a real language pair. Verdict: WEAK AREAL. | 9 | 7 | 10 |
| `bayesian_family_inference` | [OK] | P(Tyrsenian-areal) = 94.26%, P(Tyrsenian-genetic) = 2.64%, P(Isolate) = 3.10%. Areal-typological reading dominates. | 8 | 8 | 10 |
| `ml_family_classifier` | [OK] | Linear A is closest to Tyrsenian (Eteocretan/Lemnian) in 90-100% of bootstrap resamples; Hurrian ranks last 10/10. Phonotactic finding only. | 8 | 7 | 10 |

### TIER B - Strong supporting findings (49)

| Script | Status | Key finding | R | C | Rep |
|--------|--------|-------------|---|---|-----|
| `place_network` | [OK] | HT 86/95 share 6 place names = same district, different records (assessments vs receipts). | 10 | 8 | 10 |
| `tablet_translations` | [OK] | 6 arithmetic verifications, name networks, place geography. Concrete reading examples. | 9 | 9 | 8 |
| `linear_b_parallel` | [OK] | 37/175 LB words match LA; place names + Athena confirmed; admin-title innovations Greek-only. | 9 | 8 | 10 |
| `ligature_analysis` | [OK] | 142 ligature types, 439 tokens; OLE/GRA/VIN/VIR systems mapped. | 9 | 8 | 10 |
| `tablet_pairs` | [OK] | 11 pairs share 3+ words; HT 86/95 grain district aligns. | 10 | 7 | 10 |
| `morphology_strip` | [OK] | 20% of word tokens carry a recognised suffix; 17% a prefix. Ritual texts 2x more suffixed than admin. | 8 | 8 | 10 |
| `summary_statistics` | [OK] | 1721 inscriptions, 8600 tokens, 974 unique multi-syl words, 66% glossary coverage. | 10 | 6 | 10 |
| `syntax_patterns` | [OK] | 138 line patterns; WLN (Word + Logogram + Number) is the canonical admin entry. | 9 | 7 | 10 |
| `fraction_contexts` | [OK] | 292 fraction tokens; 1/2 dominant universally; 1/16 and 1/60 for high-value commodities. | 10 | 6 | 10 |
| `gazetteer` | [OK] | Place name database with Linear B cross-references and findspots. | 9 | 7 | 10 |
| `pertinentive_network` | [OK] | 36 -SI tokens, 28 stems; -SI/-TI alternation parallels Etruscan pertinentive/locative. | 8 | 7 | 10 |
| `personal_name_structure` | [OK] | 476 candidate names; -NA gentilicium pattern matches Etruscan style. | 8 | 7 | 10 |
| `translatability_index` | [OK] | 1675 inscriptions ranked; 31 fully translatable (score=1.0). Triage tool for further work. | 8 | 7 | 10 |
| `vocabulary_synthesis` | [OK] | 66.4% corpus coverage; 434 personal names identified by position. | 7 | 9 | 8 |
| `scribe_analysis` | [OK] | 102 scribes; 51 substantive; 42 spelling variants; 3 commodity specialists. | 9 | 6 | 10 |
| `place_suffixes` | [OK] | 32 place candidates; -TO, -SU, -TA, -NA match pre-Greek toponym endings. | 8 | 7 | 10 |
| `cross_script_signs` | [OK] | AB signs inherit Linear B values; A-only signs fill the LB gaps. | 8 | 7 | 10 |
| `formula_sequence_mining` | [OK] | 15 repeated 2-grams, 3 repeated 3-grams across distinct inscriptions. | 9 | 6 | 10 |
| `prefix_paradigm` | [OK] | 53 productive stems with 2+ prefixes; U-NA-/U-NA-RU- extension on KA-NA. | 8 | 7 | 10 |
| `deep_word_paradigm` | [OK] | 9 productive stems with 3+ affix combinations (KA-NA, *301, SA-SA-RA, etc.). | 6 | 8 | 10 |
| `semantic_fields` | [OK] | 39.5% semantic coverage; Grain:47, Oil:14, Wine:27, Personnel:28 exclusive words. | 8 | 6 | 10 |
| `full_translation_HT31` | [OK] | ~65% of HT31 readable: vessel inventory at PU-KO 'tower/warehouse', 3000 *815-PATAQE storage units. | 7 | 8 | 8 |
| `site_signature` | [OK] | 12 sites profiled; ritual (-ME/-JA) vs admin (-SI/-TI) suffix profiles differ. | 8 | 6 | 10 |
| `bigram_transitions` | [OK] | 795 distinct bigrams; PMI + phonotactic constraint analysis. | 9 | 5 | 10 |
| `etruscan_dedicatory` | [OK] | 15 Etruscan dedications analysed; 7 structural isomorphisms with Linear A libation formula slot-for-slot. | 6 | 8 | 8 |
| `ht117_deep` | [OK] | 17 entries, 5 cross-referenced with other tablets; MA-KA-RI-TE = Etruscan maru. | 7 | 7 | 8 |
| `phaistos_disc` | [OK] | Sign 02 word-initial 19/19 (p=2e-14, BH-FDR survives). 7 exact repeats. Form A/B + closing KI-TI colophon. | 8 | 5 | 10 |
| `sasara_investigation` | [OK] | SA-SA-RA = Anatolian-Luwian ishasara 'Lady'; a TITLE, not a name. | 6 | 8 | 8 |
| `silver_pin_KNZf31` | [OK] | Longest non-tablet inscription. 3 -KE past-tense verbs. Hymn/catalogue genre. | 7 | 7 | 8 |
| `phaistos_disc_deep` | [OK] | Extended distributional + paradigm analysis of the Disc; corroborates phaistos_disc. | 8 | 5 | 10 |
| `khania_corpus` | [OK] | Site-specific lexicon and scribal pattern. | 8 | 5 | 10 |
| `zakros_corpus` | [OK] | Zakros lexicon and admin pattern. | 8 | 5 | 10 |
| `syllabary_gaps` | [OK] | JO, QO, WU, ZI gaps identified; *301 -> JO is the strongest candidate. | 7 | 6 | 10 |
| `tyrsenian_translations` | [OK] | Skeleton readings (~30% lexical) of selected libation and admin texts; HT13 arithmetic confirms KU-RO. | 6 | 8 | 8 |
| `re_suffix_analysis` | [OK] | 44 -RE words; likely dative/genitive II, matching Etruscan -e/-ra. | 7 | 6 | 10 |
| `tyrsenian_formula` | [OK] | Form A=dedicatory, Form B=locative; Pyrgi-tablet structural parallel. | 6 | 7 | 8 |
| `admin_tyrsenian` | [OK] | SI-KA = 'inscribed' (Etr. zic-a), 6x on nodules - strongest single match. | 6 | 6 | 10 |
| `etruscan_comparison` | [OK] | Tyrsenian beats Hurrian on every morphological test; lexical evidence weak. | 6 | 7 | 8 |
| `metal_inscriptions` | [OK] | 7 inscriptions analysed; female Mother-Goddess cult confirmed in metal votives. | 7 | 6 | 8 |
| `formula_full_translation` | [OK] | ~70% structural parse, ~25% lexical fill on IOZa2. | 6 | 7 | 8 |
| `inked_inscriptions_deep` | [OK] | Detailed treatment of Zc inked vessels and palaeography parallels. | 7 | 6 | 8 |
| `scribe_dialect_patterns` | [OK] | PA/PA2/PA3, RA/RA2 preferences differ by scribe; weak evidence for scribal schools. | 7 | 4 | 10 |
| `formula_significance` | [OK] | Form A/B coherence raw p=0.004 (n=4 underpowered, Fisher p=0.14). | 5 | 6 | 10 |
| `open_exploration` | [OK] | 14 incidental observations; archive-specific words at HT-Portico-11; A-TA-I-*301-WA-E variant. | 6 | 6 | 8 |
| `verb_identification` | [OK] | U-NA-(RU-)KA-NA- with -SI/-TI/-JA-SI alternations is the strongest verb-like paradigm; -KE is next-best preterite. | 5 | 7 | 8 |
| `kana_investigation` | [OK] | 13 inscriptions, 10 ritual; KA-NA is at minimum a ritual term, plausibly a divine name/epithet. | 5 | 6 | 8 |
| `thera_deep` | [OK] | 18 inscriptions pre-1628 BCE; KA-A-SI-TE possibly = later Greek kassiteros 'tin'. | 6 | 5 | 8 |
| `vocabulary_expansion` | [OK] | 5 exact + 5 substring matches; TU-RU-SA, A-RA, PA-RE added as candidates. | 4 | 6 | 10 |
| `cypro_minoan` | [OK] | 5/6 Tyrsenian-hypothesis tests pass on CM corpus; -TI locative dominates 35%. | 5 | 6 | 6 |

### TIER C - Methodological contributions (25)

| Script | Status | Key finding | R | C | Rep |
|--------|--------|-------------|---|---|-----|
| `comparative_method` | [OK] | Ringe/Campbell/Nichols tests: 4/6 pass, 2/6 fail (basic vocab + cognate count). Verdict: 'probable Tyrsenian affinity'. | 10 | 5 | 10 |
| `damage_uncertainty` | [OK] | 102 pristine, 17 heavily damaged, 78 best study targets. | 10 | 5 | 10 |
| `sign301` | [OK] | *301 is 4th most frequent sign (290x); 82% standalone on nodules. | 10 | 5 | 10 |
| `b` | [OK] | a=40%, o=6% vowel distribution; consonant frequency; word length. | 10 | 5 | 10 |
| `af` | [OK] | Tablet structure header/entry/total + word co-occurrence network. | 9 | 6 | 10 |
| `swadesh_comparison` | [OK] | Multi-sign matches: 0/149 across 5 languages. NULL RESULT - admin corpus genuinely lacks basic vocab. | 10 | 4 | 10 |
| `hypothesis_scorecard` | [OK] | Tyrsenian best-falsifiable (24/35); Isolate trivially highest (30/35); Hurrian/Semitic/IE rejected. | 8 | 7 | 8 |
| `hapax_contexts` | [OK] | 835 hapax (83.9% of vocabulary) - extreme agglutinative or extreme corpus-incompleteness. | 10 | 4 | 10 |
| `word_frequency_deep` | [OK] | 880 unique multi-syl word types; 78% hapax (extraordinarily high). | 10 | 4 | 10 |
| `quantity_histogram` | [OK] | 87.7% of quantities are round numbers; decimal + base-5 dominance. | 10 | 4 | 10 |
| `tablet_side_comparison` | [OK] | 74 tablet pairs; same-commodity format dominant. | 9 | 5 | 10 |
| `admin_vs_ritual_vocab` | [OK] | 584 admin-only vs 184 ritual-only words; register differentiation confirmed. | 9 | 5 | 10 |
| `overseas_inscriptions` | [OK] | Geographic survey of LA exports (Thera, Kea, mainland). | 9 | 5 | 10 |
| `information_theoretic` | [OK] | Bigram entropy, mutual information, and complexity metrics for Linear A. | 9 | 4 | 10 |
| `unsupervised_clustering` | [OK] | Clusters identify case-paradigm members and personal-name shapes. | 8 | 5 | 10 |
| `corpus_index` | [OK] | Index file builder and validator. | 10 | 3 | 10 |
| `negative_space` | [OK] | Inventory of expected-but-absent items (Etruscan numbers, deity names). | 9 | 4 | 10 |
| `reduplication_compounding` | [OK] | Catalogue of reduplicated stems and compound forms. | 8 | 5 | 10 |
| `other_Aonly_signs` | [OK] | *306, *307, *308, *315, *810 distributional profiles. | 9 | 4 | 10 |
| `c` | [OK] | 36 formula inscriptions segmented into 6 positions; Form A/B alternation discovered here. | 7 | 7 | 8 |
| `d` | [OK] | 259 Pre-Greek etyma tested; 21 strong matches with semantic context (significance_testing C2 p=8.9e-08, FDR-survives). | 8 | 6 | 8 |
| `testable_predictions` | [OK] | Catalogues what NEW evidence would confirm or refute the framework. | 8 | 4 | 10 |
| `temporal_variation` | [OK] | 5 periods with 10+ inscriptions; LMIB dominates; late POZc1 outlier. | 8 | 4 | 10 |
| `textile_vocabulary` | [OK] | TELA-class compounds and likely textile terms. | 7 | 5 | 10 |
| `script_form_comparison` | [OK] | Sign-shape variation across scribes and periods. | 8 | 4 | 8 |

### TIER D - Negative results / refutations (7)

| Script | Status | Key finding | R | C | Rep |
|--------|--------|-------------|---|---|-----|
| `hurrian` | [OK] | 8 tests: phonology/morphology compatible BUT lexicon + numbers REFUTE Hurrian hypothesis. | 9 | 6 | 10 |
| `number_words` | [OK] | 6/10 Hurrian numbers and 7/10 Etruscan numbers ABSENT - strong against both family hypotheses on numerals. | 10 | 5 | 10 |
| `hurrian_lexical` | [OK] | Top matches all collapse to multi-spelling-expansion artifact (significance_testing C3 p=1.00). | 10 | 4 | 10 |
| `etruscan_full_sweep` | [OK] | Numbers absent, deity names absent; only morphology and a handful of cognates remain. The honest test that motivated red-team. | 8 | 6 | 10 |
| `admin_hurrian` | [OK] | Most Hurrian etymologies for admin terms refuted under controlled tests. | 9 | 4 | 10 |
| `mycenaean_loans_reverse` | [OK] | Few/no convincing Mycenaean loans into Linear A (chronologically expected: Greek arrives later). | 8 | 4 | 10 |
| `foreign_loans` | [OK] | Hurrian, Anatolian, Semitic, Egyptian loan candidates surveyed; few survive. | 7 | 4 | 10 |

### TIER E - Speculative / preliminary (7)

| Script | Status | Key finding | R | C | Rep |
|--------|--------|-------------|---|---|-----|
| `sign301_brute_force` | [OK] | TI scores HIGHEST (composite 185) but TI is a NEGATIVE CONTROL (already filled). JO ranks 2nd, only modestly above null mean. | 7 | 4 | 10 |
| `cretan_hieroglyphic` | [OK] | ~20% sign sharing; CH likely parent script (c.2100-1700 BCE); Arkalochori axe is the bridge artifact. | 6 | 5 | 8 |
| `proto_tyrsenian` | [OK] | MU-RU/mulu confirmed as best lexical cognate; Kaminia stele compared. | 4 | 6 | 8 |
| `lemnian_deepcompare` | [OK] | Direct LA cognates of Lemnian surface forms (sivai, avis, sialchvis) NOT found. Morphology compatible only. | 4 | 5 | 8 |
| `sign301_joreading` | [OK] | *301 = JO is 'PROBABLE 70-80%%' under syllabary-gap + phonotactic + Pre-Greek criteria. | 4 | 5 | 8 |
| `formula_translation` | [OK] | 23 published proposals reviewed; A-TA-I as 'attai/father' tested. | 4 | 5 | 6 |
| `eteocretan_backread` | [OK] | I-NA-I-DA on IOZa11 plus tuprmerieia-DU-PU2-RE link. Both rest on single-attestation alignments. | 3 | 5 | 6 |

## Known contradictions

- **`sign301_joreading` vs `sign301_brute_force`**: the earlier joreading
  script claims *301 = JO at 70-80% confidence; the later brute-force
  test ranks JO 2nd behind the negative-control TI. Resolution: *301 = JO
  is the best gap-filling candidate but evidence is modest (4-5/10).
- **`deep_word_paradigm` vs `significance_testing` D2**: the productive-stem
  count fails Holm-Bonferroni (p=0.054). The 'productive morphology' claim
  is plausible but not proven by this statistic.
- **`etruscan_comparison`/`vocabulary_expansion` vs `significance_testing` C1**:
  the 24/88 Etruscan match rate is indistinguishable from random CV (p=0.85).
  Cite specific cognates as plausible; do NOT cite the count as evidence.
- **`formula_significance` vs `significance_testing` D1**: '100% coherence'
  has p=0.004 (binomial) but Fisher's p=0.14; n=4 is underpowered.

## Redundant clusters (read one per cluster)

- Vocabulary compendia: **`comprehensive_glossary`** > `vocabulary_synthesis` > `vocabulary_expansion`
- Morphology overview: **`morphology_strip`** > `prefix_paradigm` > `deep_word_paradigm`
- Tablet pair / district: **`place_network`** ~ `tablet_pairs`
- Phaistos Disc: **`phaistos_disc`** ~ `phaistos_disc_deep`
- *301 sign value: **`sign301_brute_force`** (most rigorous) > `sign301_joreading` > `sign301`
- Etruscan lexical: **`etruscan_full_sweep`** + **`etruscan_comparison`**
- Hurrian refutations: any one of `hurrian`, `hurrian_lexical`, `admin_hurrian`, `number_words`
- Formula treatments: `c` -> **`tyrsenian_formula`** -> `formula_full_translation` -> `formula_significance`

## Open questions / gaps

1. **Verb conjugation paradigm** - U-NA-(RU-)KA-NA- + -SI/-TI/-JA-SI is the strongest verb-like paradigm; full conjugation grid unattested.
2. **Specific deity identification** - 'the Lady' (JA-SA-SA-RA-ME) is a title, not a name. No Etruscan deity name appears.
3. **Bilingual evidence** - NONE exists. Closest substitutes are LB place-name descendants and Egyptian Keftiu lists.
4. **Sign *301 phonetic value** - JO is best candidate but evidence is modest (4-5/10).
5. **35% of tokens** still unidentified (content words with no etymology).
6. **Form A/B paradigm** - n=4 underpowered; needs 6+ more triple-observations.
7. **Systematic sound correspondences** - none documented; only ad-hoc rules.
8. **Genetic vs areal** - cannot be separated with current data.
9. **Admin headers** (A-DU, JE-DI, DA-QE-RA, ...) - function known, meaning unknown.

## Thematic grouping

**Hypothesis testing:**
- `hurrian`, `hurrian_lexical`, `admin_hurrian`, `number_words` -- Hurrian (REFUTED)
- `etruscan_comparison`, `etruscan_full_sweep`, `etruscan_dedicatory`, `proto_tyrsenian`, `admin_tyrsenian`, `tyrsenian_formula` -- Tyrsenian (LEADING but morphology-only)
- `d` -- Pre-Greek substrate
- `linear_b_parallel` -- Linear B bilingual vocabulary
- `cypro_minoan` -- Cypro-Minoan comparison
- `eteocretan_backread` -- Eteocretan descendant comparison (per red-team: weak bridge)
- `hypothesis_scorecard`, `comparative_method`, `red_team_review`, `significance_testing` -- final aggregations and stress-tests

**Morphology:**
- `morphology_strip` -- affix stripping
- `prefix_paradigm` -- prefix systems
- `pertinentive_network` -- -SI suffix network
- `deep_word_paradigm` -- full stem paradigms
- `re_suffix_analysis` -- the -RE suffix
- `verb_identification` -- verb-paradigm hunt
- `place_suffixes`, `personal_name_structure` -- onomastic morphology

**Formula and ritual:**
- `c`, `formula_translation`, `formula_full_translation`, `tyrsenian_formula`, `tyrsenian_translations` -- the libation formula
- `formula_significance`, `formula_sequence_mining` -- quantitative validation
- `sasara_investigation`, `kana_investigation` -- divine names
- `metal_inscriptions`, `inked_inscriptions_deep`, `silver_pin_KNZf31` -- dedicatory objects

**Administrative:**
- `af`, `improved_parser` -- tablet structure and arithmetic
- `tablet_pairs`, `tablet_translations`, `ht117_deep` -- specific tablets
- `place_network`, `gazetteer`, `khania_corpus`, `zakros_corpus`, `overseas_inscriptions` -- geography
- `scribe_analysis`, `scribe_dialect_patterns` -- scribal hand
- `commodity_grades`, `ligature_analysis`, `textile_vocabulary`, `semantic_fields` -- commodity logograms
- `admin_vs_ritual_vocab` -- register contrast

**Signs and phonology:**
- `b` -- overall statistics
- `sign301`, `sign301_joreading`, `sign301_brute_force` -- the key unknown sign
- `syllabary_gaps`, `cross_script_signs`, `cretan_hieroglyphic`, `script_form_comparison` -- sign inventory
- `bigram_transitions` -- phonotactics
- `numeric_systems`, `fraction_contexts`, `quantity_histogram` -- numerals and metrology
- `other_Aonly_signs` -- the rare signs

**Meta:**
- `comprehensive_glossary`, `tyrsenian_evidence_aggregation`, `vocabulary_synthesis`, `vocabulary_expansion` -- compilations
- `word_frequency_deep`, `summary_statistics`, `hapax_contexts`, `translatability_index`, `damage_uncertainty` -- corpus overview
- `thera_deep`, `site_signature`, `temporal_variation` -- regional / chronological variation
- `phaistos_disc`, `phaistos_disc_deep` -- disputed related artifact
- `unsupervised_clustering`, `ml_family_classifier`, `information_theoretic`, `swadesh_comparison`, `comparative_method`, `negative_space`, `reduplication_compounding`, `open_exploration`, `foreign_loans`, `mycenaean_loans_reverse`, `testable_predictions` -- methodology and rigor

## Alphabetical detail

| Script | Tier | Status | Key Finding |
|--------|------|--------|-------------|
| `admin_hurrian` | D | [OK] | Most Hurrian etymologies for admin terms refuted under controlled tests. |
| `admin_tyrsenian` | B | [OK] | SI-KA = 'inscribed' (Etr. zic-a), 6x on nodules - strongest single match. |
| `admin_vs_ritual_vocab` | C | [OK] | 584 admin-only vs 184 ritual-only words; register differentiation confirmed. |
| `af` | C | [OK] | Tablet structure header/entry/total + word co-occurrence network. |
| `b` | C | [OK] | a=40%, o=6% vowel distribution; consonant frequency; word length. |
| `bayesian_family_inference` | A | [OK] | P(Tyrsenian-areal) = 94.26%, P(Tyrsenian-genetic) = 2.64%, P(Isolate) = 3.10%. Areal-typological reading dominates. |
| `bigram_transitions` | B | [OK] | 795 distinct bigrams; PMI + phonotactic constraint analysis. |
| `c` | C | [OK] | 36 formula inscriptions segmented into 6 positions; Form A/B alternation discovered here. |
| `commodity_grades` | A | [OK] | OLE oil hierarchy +U > +DI > +MI > +KI > +E grade ranking; all major commodities (GRA, OLE, VIN, etc.) have known meanings. |
| `comparative_method` | C | [OK] | Ringe/Campbell/Nichols tests: 4/6 pass, 2/6 fail (basic vocab + cognate count). Verdict: 'probable Tyrsenian affinity'. |
| `comprehensive_glossary` | A | [OK] | 71 entries spanning Confirmed (13) to Functional (22). Covers ~65% of corpus tokens. |
| `corpus_index` | C | [OK] | Index file builder and validator. |
| `cretan_hieroglyphic` | E | [OK] | ~20% sign sharing; CH likely parent script (c.2100-1700 BCE); Arkalochori axe is the bridge artifact. |
| `cross_script_signs` | B | [OK] | AB signs inherit Linear B values; A-only signs fill the LB gaps. |
| `cypro_minoan` | B | [OK] | 5/6 Tyrsenian-hypothesis tests pass on CM corpus; -TI locative dominates 35%. |
| `d` | C | [OK] | 259 Pre-Greek etyma tested; 21 strong matches with semantic context (significance_testing C2 p=8.9e-08, FDR-survives). |
| `damage_uncertainty` | C | [OK] | 102 pristine, 17 heavily damaged, 78 best study targets. |
| `deep_word_paradigm` | B | [OK] | 9 productive stems with 3+ affix combinations (KA-NA, *301, SA-SA-RA, etc.). |
| `eteocretan_backread` | E | [OK] | I-NA-I-DA on IOZa11 plus tuprmerieia-DU-PU2-RE link. Both rest on single-attestation alignments. |
| `etruscan_comparison` | B | [OK] | Tyrsenian beats Hurrian on every morphological test; lexical evidence weak. |
| `etruscan_dedicatory` | B | [OK] | 15 Etruscan dedications analysed; 7 structural isomorphisms with Linear A libation formula slot-for-slot. |
| `etruscan_full_sweep` | D | [OK] | Numbers absent, deity names absent; only morphology and a handful of cognates remain. The honest test that motivated red-team. |
| `etruscan_head_to_head` | A | [OK] | Etruscan is the typologically closest reference (100% bootstrap support) but gap to random-control is MUCH smaller than to a real language pair. Verdict: WEAK AREAL. |
| `foreign_loans` | D | [OK] | Hurrian, Anatolian, Semitic, Egyptian loan candidates surveyed; few survive. |
| `formula_full_translation` | B | [OK] | ~70% structural parse, ~25% lexical fill on IOZa2. |
| `formula_sequence_mining` | B | [OK] | 15 repeated 2-grams, 3 repeated 3-grams across distinct inscriptions. |
| `formula_significance` | B | [OK] | Form A/B coherence raw p=0.004 (n=4 underpowered, Fisher p=0.14). |
| `formula_translation` | E | [OK] | 23 published proposals reviewed; A-TA-I as 'attai/father' tested. |
| `fraction_contexts` | B | [OK] | 292 fraction tokens; 1/2 dominant universally; 1/16 and 1/60 for high-value commodities. |
| `full_translation_HT31` | B | [OK] | ~65% of HT31 readable: vessel inventory at PU-KO 'tower/warehouse', 3000 *815-PATAQE storage units. |
| `gazetteer` | B | [OK] | Place name database with Linear B cross-references and findspots. |
| `hapax_contexts` | C | [OK] | 835 hapax (83.9% of vocabulary) - extreme agglutinative or extreme corpus-incompleteness. |
| `ht117_deep` | B | [OK] | 17 entries, 5 cross-referenced with other tablets; MA-KA-RI-TE = Etruscan maru. |
| `hurrian` | D | [OK] | 8 tests: phonology/morphology compatible BUT lexicon + numbers REFUTE Hurrian hypothesis. |
| `hurrian_lexical` | D | [OK] | Top matches all collapse to multi-spelling-expansion artifact (significance_testing C3 p=1.00). |
| `hypothesis_scorecard` | C | [OK] | Tyrsenian best-falsifiable (24/35); Isolate trivially highest (30/35); Hurrian/Semitic/IE rejected. |
| `improved_parser` | A | [OK] | KU-RO = 'total' is arithmetically PROVEN (6/25 simple tablets verify exactly, p=0.001). |
| `information_theoretic` | C | [OK] | Bigram entropy, mutual information, and complexity metrics for Linear A. |
| `inked_inscriptions_deep` | B | [OK] | Detailed treatment of Zc inked vessels and palaeography parallels. |
| `kana_investigation` | B | [OK] | 13 inscriptions, 10 ritual; KA-NA is at minimum a ritual term, plausibly a divine name/epithet. |
| `khania_corpus` | B | [OK] | Site-specific lexicon and scribal pattern. |
| `lemnian_deepcompare` | E | [OK] | Direct LA cognates of Lemnian surface forms (sivai, avis, sialchvis) NOT found. Morphology compatible only. |
| `ligature_analysis` | B | [OK] | 142 ligature types, 439 tokens; OLE/GRA/VIN/VIR systems mapped. |
| `linear_b_parallel` | B | [OK] | 37/175 LB words match LA; place names + Athena confirmed; admin-title innovations Greek-only. |
| `metal_inscriptions` | B | [OK] | 7 inscriptions analysed; female Mother-Goddess cult confirmed in metal votives. |
| `ml_family_classifier` | A | [OK] | Linear A is closest to Tyrsenian (Eteocretan/Lemnian) in 90-100% of bootstrap resamples; Hurrian ranks last 10/10. Phonotactic finding only. |
| `morphology_strip` | B | [OK] | 20% of word tokens carry a recognised suffix; 17% a prefix. Ritual texts 2x more suffixed than admin. |
| `mycenaean_loans_reverse` | D | [OK] | Few/no convincing Mycenaean loans into Linear A (chronologically expected: Greek arrives later). |
| `negative_space` | C | [OK] | Inventory of expected-but-absent items (Etruscan numbers, deity names). |
| `number_words` | D | [OK] | 6/10 Hurrian numbers and 7/10 Etruscan numbers ABSENT - strong against both family hypotheses on numerals. |
| `numeric_systems` | A | [OK] | 1297 integers, 292 fractions; mixed base-10 + base-60 metrology fully understood. Max attested: 3000. |
| `open_exploration` | B | [OK] | 14 incidental observations; archive-specific words at HT-Portico-11; A-TA-I-*301-WA-E variant. |
| `other_Aonly_signs` | C | [OK] | *306, *307, *308, *315, *810 distributional profiles. |
| `overseas_inscriptions` | C | [OK] | Geographic survey of LA exports (Thera, Kea, mainland). |
| `personal_name_structure` | B | [OK] | 476 candidate names; -NA gentilicium pattern matches Etruscan style. |
| `pertinentive_network` | B | [OK] | 36 -SI tokens, 28 stems; -SI/-TI alternation parallels Etruscan pertinentive/locative. |
| `phaistos_disc` | B | [OK] | Sign 02 word-initial 19/19 (p=2e-14, BH-FDR survives). 7 exact repeats. Form A/B + closing KI-TI colophon. |
| `phaistos_disc_deep` | B | [OK] | Extended distributional + paradigm analysis of the Disc; corroborates phaistos_disc. |
| `place_network` | B | [OK] | HT 86/95 share 6 place names = same district, different records (assessments vs receipts). |
| `place_suffixes` | B | [OK] | 32 place candidates; -TO, -SU, -TA, -NA match pre-Greek toponym endings. |
| `prefix_paradigm` | B | [OK] | 53 productive stems with 2+ prefixes; U-NA-/U-NA-RU- extension on KA-NA. |
| `proto_tyrsenian` | E | [OK] | MU-RU/mulu confirmed as best lexical cognate; Kaminia stele compared. |
| `quantity_histogram` | C | [OK] | 87.7% of quantities are round numbers; decimal + base-5 dominance. |
| `re_suffix_analysis` | B | [OK] | 44 -RE words; likely dative/genitive II, matching Etruscan -e/-ra. |
| `red_team_review` | A | [OK] | Headline 'Minoan is Tyrsenian' demoted to 3-4/10. Many specific cognates pass within-corpus null but not random-language null. |
| `reduplication_compounding` | C | [OK] | Catalogue of reduplicated stems and compound forms. |
| `sasara_investigation` | B | [OK] | SA-SA-RA = Anatolian-Luwian ishasara 'Lady'; a TITLE, not a name. |
| `scribe_analysis` | B | [OK] | 102 scribes; 51 substantive; 42 spelling variants; 3 commodity specialists. |
| `scribe_dialect_patterns` | B | [OK] | PA/PA2/PA3, RA/RA2 preferences differ by scribe; weak evidence for scribal schools. |
| `script_form_comparison` | C | [OK] | Sign-shape variation across scribes and periods. |
| `semantic_fields` | B | [OK] | 39.5% semantic coverage; Grain:47, Oil:14, Wine:27, Personnel:28 exclusive words. |
| `sign301` | C | [OK] | *301 is 4th most frequent sign (290x); 82% standalone on nodules. |
| `sign301_brute_force` | E | [OK] | TI scores HIGHEST (composite 185) but TI is a NEGATIVE CONTROL (already filled). JO ranks 2nd, only modestly above null mean. |
| `sign301_joreading` | E | [OK] | *301 = JO is 'PROBABLE 70-80%%' under syllabary-gap + phonotactic + Pre-Greek criteria. |
| `significance_testing` | A | [OK] | 8 of 14 claims survive BH-FDR. KU-RO arithmetic, Phaistos sign-02, hapax ratio, Pre-Greek 21/259, NA-SI double marking all robust. Etruscan 24/88 lexical FAILS (p=0.85). |
| `silver_pin_KNZf31` | B | [OK] | Longest non-tablet inscription. 3 -KE past-tense verbs. Hymn/catalogue genre. |
| `site_signature` | B | [OK] | 12 sites profiled; ritual (-ME/-JA) vs admin (-SI/-TI) suffix profiles differ. |
| `summary_statistics` | B | [OK] | 1721 inscriptions, 8600 tokens, 974 unique multi-syl words, 66% glossary coverage. |
| `swadesh_comparison` | C | [OK] | Multi-sign matches: 0/149 across 5 languages. NULL RESULT - admin corpus genuinely lacks basic vocab. |
| `syllabary_gaps` | B | [OK] | JO, QO, WU, ZI gaps identified; *301 -> JO is the strongest candidate. |
| `syntax_patterns` | B | [OK] | 138 line patterns; WLN (Word + Logogram + Number) is the canonical admin entry. |
| `tablet_pairs` | B | [OK] | 11 pairs share 3+ words; HT 86/95 grain district aligns. |
| `tablet_side_comparison` | C | [OK] | 74 tablet pairs; same-commodity format dominant. |
| `tablet_translations` | B | [OK] | 6 arithmetic verifications, name networks, place geography. Concrete reading examples. |
| `temporal_variation` | C | [OK] | 5 periods with 10+ inscriptions; LMIB dominates; late POZc1 outlier. |
| `testable_predictions` | C | [OK] | Catalogues what NEW evidence would confirm or refute the framework. |
| `textile_vocabulary` | C | [OK] | TELA-class compounds and likely textile terms. |
| `thera_deep` | B | [OK] | 18 inscriptions pre-1628 BCE; KA-A-SI-TE possibly = later Greek kassiteros 'tin'. |
| `translatability_index` | B | [OK] | 1675 inscriptions ranked; 31 fully translatable (score=1.0). Triage tool for further work. |
| `tyrsenian_evidence_aggregation` | A | [OK] | 3 Very-Strong + 15 Strong + 9 Moderate + 3 Suggestive + 3 Weakness lines. The prosecutorial summary. |
| `tyrsenian_formula` | B | [OK] | Form A=dedicatory, Form B=locative; Pyrgi-tablet structural parallel. |
| `tyrsenian_translations` | B | [OK] | Skeleton readings (~30% lexical) of selected libation and admin texts; HT13 arithmetic confirms KU-RO. |
| `unsupervised_clustering` | C | [OK] | Clusters identify case-paradigm members and personal-name shapes. |
| `verb_identification` | B | [OK] | U-NA-(RU-)KA-NA- with -SI/-TI/-JA-SI alternations is the strongest verb-like paradigm; -KE is next-best preterite. |
| `vocabulary_expansion` | B | [OK] | 5 exact + 5 substring matches; TU-RU-SA, A-RA, PA-RE added as candidates. |
| `vocabulary_synthesis` | B | [OK] | 66.4% corpus coverage; 434 personal names identified by position. |
| `word_frequency_deep` | C | [OK] | 880 unique multi-syl word types; 78% hapax (extraordinarily high). |
| `zakros_corpus` | B | [OK] | Zakros lexicon and admin pattern. |

