# Linear A Master Index (v2 - Round 30)

> ⚠ **Snapshot index — frozen at Round 30 / 138 scripts (refreshed 2026-05-03).** The project continued to ~Round 573 and `analysis/` now holds many more scripts than are catalogued here; this index is not regenerated per round. Useful as a partial map of the early scripts, but **not** a complete or current catalogue, and its "converged-model" framing is pre-audit. Current state: `../STATE_R417.md`, `../PAPER_admin_system.md`, `../FINDINGS.md`.

This directory contains **138** computational analyses across 30 rounds of the Linear A decipherment project.  Each analysis is a standalone Python script, in most cases with a matching `*_results.txt` output file.

On disk: 138 `.py` files and 129 `*_results.txt` files in `analysis/` as of 2026-05-03.

Refreshed by `meta_analysis_v2.py` on 2026-05-03.

## How to run

```bash
source /d/PyEnv/312/Scripts/activate
python E:/OneDrive/Coding/LinA/analysis/<script_name>.py
```

## Corpus

- Primary source: `data/lineara.xyz/inscriptions.json` (1,721 inscriptions)
- Secondary source: `data/lineara2-inscriptions/`
- Built indexes: `analysis/indexes/*.json`
- Compact export: `data/linear_a_corpus.tsv`

## Top-10 must-read analyses (project state, Round 30)

1. **`comprehensive_glossary`** (Tier A) - 71 entries spanning Confirmed (13) to Functional (22). ~65% of corpus tokens covered.
2. **`improved_parser`** (Tier A) - KU-RO = 'total' is arithmetically PROVEN: 6/25 simple tablets verify exactly, p=0.001.
3. **`significance_testing`** (Tier A) - 8 of 14 claims survive BH-FDR. KU-RO arithmetic, Phaistos sign-02, hapax ratio, Pre-Greek, NA-SI all robust. Etruscan 24/88 lexical FAILS (p=0.85).
4. **`red_team_review`** (Tier A) - 'Minoan = Tyrsenian' headline demoted to 3-4/10. Many specific cognates pass within-corpus null but fail random-language null.
5. **`ml_revalidation`** (Tier A) - Etruscan first in 5/6 methods; Eteocretan in top-3 of 7/7. Tyrsenian areal robust across feature pipelines.
6. **`sound_correspondences_test`** (Tier A) - Genetic-Tyrsenian sound rules FAIL the comparative method's regularity test. Genetic claim must be downgraded; areal stands.
7. **`lb_continuity_audit`** (Tier A) - Quantifies LA->LB inheritance: high for toponyms (~30-50%) and divine names (~40%), low for admin titles (~5-10%); supports H_SUBSTRATE over H_REPLACE.
8. **`neolithic_substrate_test`** (Tier A) - Unifying H_NEO model: LA is the last administrative witness of a 7000 BCE Anatolian-Neolithic substrate that also seeded Pre-Greek and (~later) Tyrsenian. Compatible with all surviving evidence.
9. **`bayesian_family_inference`** (Tier A) - P(Tyrsenian-areal) = 94.26%, P(Tyrsenian-genetic) = 2.64%, P(Isolate) = 3.10%. Areal-typological reading dominates.
10. **`top20_readings`** (Tier B) - Canonical Tyrsenian-framework readings of the 20 most translatable inscriptions, with per-word confidence.

## TIER A (Definitive) (13)

| Script | Round | Status | Key finding | R | C | Rep |
| --- | --- | --- | --- | --- | --- | --- |
| `improved_parser` | 2 | [OK] | KU-RO = 'total' is arithmetically PROVEN: 6/25 simple tablets verify exactly, p=0.001. | 10 | 10 | 10 |
| `numeric_systems` | 4 | [OK] | 1297 integers, 292 fractions; mixed base-10 + base-60 metrology fully understood. Max attested: 3000. | 10 | 10 | 10 |
| `commodity_grades` | 14 | [OK] | OLE oil hierarchy +U > +DI > +MI > +KI > +E; all major commodities have known meanings. | 9 | 10 | 10 |
| `comprehensive_glossary` | 20 | [OK] | 71 entries spanning Confirmed (13) to Functional (22). ~65% of corpus tokens covered. | 8 | 10 | 10 |
| `lb_continuity_audit` | 29 | [OK] | Quantifies LA->LB inheritance: high for toponyms (~30-50%) and divine names (~40%), low for admin titles (~5-10%); supports H_SUBSTRATE over H_REPLACE. | 9 | 9 | 10 |
| `significance_testing` | 20 | [OK] | 8 of 14 claims survive BH-FDR. KU-RO arithmetic, Phaistos sign-02, hapax ratio, Pre-Greek, NA-SI all robust. Etruscan 24/88 lexical FAILS (p=0.85). | 10 | 8 | 10 |
| `final_bayesian_synthesis` | 30 | [OK] | 11-way categorical with H_NEO added; ~25 evidence pieces; Kolmogorov sequential update. Tests whether H_NEO outperforms H2_Tyrsenian-areal under formal Bayes; resolves competing-vs-hierarchical relationship between H2 and H9. | 9 | 8 | 10 |
| `ml_revalidation` | 29 | [OK] | Etruscan first in 5/6 methods; Eteocretan in top-3 of 7/7. Tyrsenian areal robust across feature pipelines. | 9 | 8 | 10 |
| `red_team_review` | 20 | [OK] | 'Minoan = Tyrsenian' headline demoted to 3-4/10. Many specific cognates pass within-corpus null but fail random-language null. | 10 | 8 | 8 |
| `sound_correspondences_test` | 26 | [OK] | Genetic-Tyrsenian sound rules FAIL the comparative method's regularity test. Genetic claim must be downgraded; areal stands. | 10 | 7 | 10 |
| `bayesian_family_inference` | 25 | [OK] | P(Tyrsenian-areal) = 94.26%, P(Tyrsenian-genetic) = 2.64%, P(Isolate) = 3.10%. Areal-typological reading dominates. | 8 | 8 | 10 |
| `ml_family_classifier` | 22 | [OK] | Linear A closest to Tyrsenian (Eteocretan/Lemnian) in 90-100% of bootstrap resamples; Hurrian last 10/10. Phonotactic only. | 8 | 7 | 10 |
| `neolithic_substrate_test` | 30 | [OK] | Unifying H_NEO model: LA is the last administrative witness of a 7000 BCE Anatolian-Neolithic substrate that also seeded Pre-Greek and (~later) Tyrsenian. Compatible with all surviving evidence. | 8 | 8 | 8 |

## TIER B (Strong support) (72)

| Script | Round | Status | Key finding | R | C | Rep |
| --- | --- | --- | --- | --- | --- | --- |
| `hagia_triada_archive` | 25 | [OK] | Comprehensive HT archive analysis: 147+ tablets, scribal topology, commodity flows, place-name network. | 9 | 9 | 10 |
| `place_network` | 15 | [OK] | HT 86/95 share 6 place names = same district, different records (assessments vs receipts). | 10 | 8 | 10 |
| `anatolian_bayesian_revalidation` | 28 | [OK] | Re-runs Round 25 framework with H_AS added; H_TYRS still wins (~97%) under formal Bayes; H_AS posterior negligible. Morphological-typology mismatch with Hattic is decisive. | 9 | 8 | 10 |
| `eteocretan_full_audit` | 30 | [OK] | Full Eteocretan corpus encoded; bidirectional bridge dictionary; Dreros 1 bilingual anchored. Eteocretan = late descendant of Minoan strongly supported. | 9 | 9 | 8 |
| `keftiu_deep_extraction` | 30 | [OK] | Exhaustive Egyptian-to-LA transliteration table from 4 Keftiu sources; multiple confirmed phonetic targets for LA words. | 8 | 9 | 10 |
| `knowledge_graph` | 29 | [OK] | Unified graph linking 130+ analyses: WORD/INSCRIPTION/SITE/COMMODITY/HYPOTHESIS/EVIDENCE/DEITY nodes and edges; HTML visualisation included. | 9 | 8 | 10 |
| `ligature_analysis` | 18 | [OK] | 142 ligature types, 439 tokens; OLE/GRA/VIN/VIR systems mapped. | 9 | 8 | 10 |
| `linear_b_parallel` | 18 | [OK] | 37/175 LB words match LA; place names + Athena confirmed; admin-title innovations Greek-only. | 9 | 8 | 10 |
| `new_lexical_hypotheses` | 29 | [OK] | 30 new lexical hypotheses tested; ~12 STRONG/MODERATE; consolidated vocabulary database becomes Tier-3 reference. | 8 | 9 | 10 |
| `tablet_pairs` | 18 | [OK] | 11 pairs share 3+ words; HT 86/95 grain district aligns. | 10 | 7 | 10 |
| `tablet_translations` | 15 | [OK] | 6 arithmetic verifications; name networks; place geography. Concrete reading examples. | 9 | 9 | 8 |
| `trade_network` | 30 | [OK] | Internal Cretan + overseas networks; commodity origins; supply chains; HT 86/95 grain district reconstructed. | 9 | 8 | 10 |
| `bilingual_search` | 27 | [OK] | Catalogues every quasi-bilingual: Linear B homomorphy, Egyptian Keftiu, overseas inscriptions, CM-Ugarit; scored for usefulness. | 8 | 8 | 10 |
| `build_visualizations` | 27 | [OK] | Self-contained dashboards: Zipf, site-network, morphology explorer, timeline, commodity-flow Sankey, formula alignment, search. | 10 | 6 | 10 |
| `data_validation` | 27 | [OK] | Cross-validates lineara.xyz against lineara2 + Younger; sensitivity test for top-5 must-read claims. | 10 | 6 | 10 |
| `etruscan_head_to_head` | 25 | [OK] | Etruscan typologically closest reference (100% bootstrap) but gap to random control much smaller than to a real language pair. WEAK AREAL. | 9 | 7 | 10 |
| `fraction_contexts` | 18 | [OK] | 292 fraction tokens; 1/2 dominant universally; 1/16 and 1/60 for high-value commodities. | 10 | 6 | 10 |
| `gazetteer` | 21 | [OK] | Place-name database with Linear B cross-references and findspots. | 9 | 7 | 10 |
| `hattic_deep` | 28 | [OK] | Morphological-typology mismatch is fatal: Hattic prefix-dominant, LA suffix-dominant. Hattic LEXICAL hits do not survive when typology is added. | 9 | 7 | 10 |
| `minoan_religion_synthesis` | 30 | [OK] | 7-section reconstruction of the Minoan religious system: divine names with confidence ratings, sites, libation formula, LB+Greek continuity, Anatolian/Hurrian parallels, scale. | 8 | 8 | 10 |
| `morphology_strip` | 14 | [OK] | 20% of word tokens carry a recognised suffix; 17% a prefix. Ritual texts 2x more suffixed than admin. | 8 | 8 | 10 |
| `summary_statistics` | 18 | [OK] | 1721 inscriptions, 8600 tokens, 974 unique multi-syl words, 66% glossary coverage. | 10 | 6 | 10 |
| `syntax_patterns` | 21 | [OK] | 138 line patterns; WLN (Word + Logogram + Number) is the canonical admin entry. | 9 | 7 | 10 |
| `top20_readings` | 27 | [OK] | Canonical Tyrsenian-framework readings of the 20 most translatable inscriptions, with per-word confidence. | 7 | 10 | 8 |
| `tyrsenian_evidence_aggregation` | 21 | [OK] | 3 Very-Strong + 15 Strong + 9 Moderate + 3 Suggestive + 3 Weakness lines. | 7 | 10 | 8 |
| `a_ta_i_301_wa_ja` | 28 | [OK] | 16 attestations catalogued; segmentation favours [PFX]+[CORE]+[SFX] divine-name reading over verb conjugation. Best fit: Tyrsenian theonym + case. | 7 | 8 | 10 |
| `cross_script_signs` | 18 | [OK] | AB signs inherit Linear B values; A-only signs fill the LB gaps. | 8 | 7 | 10 |
| `divergence_dating` | 26 | [OK] | If Tyrsenian-Minoan are related, common ancestor must be 7500-10000 ya. Time depth motivates Round 30 H_NEO. | 7 | 8 | 10 |
| `formula_sequence_mining` | 18 | [OK] | 15 repeated 2-grams, 3 repeated 3-grams across distinct inscriptions. | 9 | 6 | 10 |
| `fragment_reconstruction` | 25 | [OK] | Reconstruction of damaged signs by intra-word and bigram pattern matching; confidence-scored candidates. | 8 | 7 | 10 |
| `personal_name_structure` | 18 | [OK] | 476 candidate names; -NA gentilicium pattern matches Etruscan style. | 8 | 7 | 10 |
| `personal_names_etymology` | 30 | [OK] | Five-test etymological audit: ~12 names with multiple-test hits; -NA gentilicium pattern + Anatolian/Etruscan elements both present. | 7 | 8 | 10 |
| `pertinentive_network` | 15 | [OK] | 36 -SI tokens, 28 stems; -SI/-TI alternation parallels Etruscan pertinentive/locative. | 8 | 7 | 10 |
| `place_suffixes` | 18 | [OK] | 32 place candidates; -TO, -SU, -TA, -NA match pre-Greek toponym endings. | 8 | 7 | 10 |
| `prefix_paradigm` | 18 | [OK] | 53 productive stems with 2+ prefixes; U-NA-/U-NA-RU- extension on KA-NA. | 8 | 7 | 10 |
| `scribe_analysis` | 15 | [OK] | 102 scribes; 51 substantive; 42 spelling variants; 3 commodity specialists. | 9 | 6 | 10 |
| `translatability_index` | 18 | [OK] | 1675 inscriptions ranked; 31 fully translatable (score=1.0). | 8 | 7 | 10 |
| `vocabulary_synthesis` | 16 | [OK] | 66.4% corpus coverage; 434 personal names identified by position. | 7 | 9 | 8 |
| `bigram_transitions` | 18 | [OK] | 795 distinct bigrams; PMI + phonotactic constraint analysis. | 9 | 5 | 10 |
| `cretan_hieroglyphic_deep` | 28 | [OK] | CH and LA share ~20% of signs; CH likely the immediate parent script (~2100-1700 BCE); Arkalochori axe is the bridge artefact. | 7 | 7 | 10 |
| `deep_word_paradigm` | 18 | [OK] | 9 productive stems with 3+ affix combinations (KA-NA, *301, SA-SA-RA, etc.). | 6 | 8 | 10 |
| `full_translation_HT31` | 21 | [OK] | ~65% of HT31 readable: vessel inventory at PU-KO 'tower/warehouse', 3000 *815-PATAQE storage units. | 7 | 8 | 8 |
| `semantic_fields` | 15 | [OK] | 39.5% semantic coverage; Grain:47, Oil:14, Wine:27, Personnel:28 exclusive words. | 8 | 6 | 10 |
| `site_signature` | 18 | [OK] | 12 sites profiled; ritual (-ME/-JA) vs admin (-SI/-TI) suffix profiles differ. | 8 | 6 | 10 |
| `verb_paradigms_deep` | 27 | [OK] | VSO-clause first-position scan; A-TA-I-*301-WA-JA paradigm scored highest as a verb candidate (score 56). R28 reanalyses A-TA-I-*301-WA-JA as a compound vocative divine address, not a verb. R35 `verb_paradigm_full.py` reframes the U-NA-(RU-)KA-NA- 9-form paradigm as deverbal-nominal predicative/derivational variants. | 7 | 7 | 10 |
| `deity_identification` | 27 | [OK] | Specific identifications proposed: SA-SA-RA-ME = the Lady (Asasara/Ishassara), KA-NA = wine-god/dadekum, *301 male sky-god. | 6 | 8 | 8 |
| `etruscan_dedicatory` | 18 | [OK] | 15 Etruscan dedications; 7 structural isomorphisms with Linear A libation formula. | 6 | 8 | 8 |
| `exotic_families_test` | 28 | [OK] | All 5 exotic families fail basic vocab and morphology tests; H_TYRS posterior unchanged. | 8 | 5 | 10 |
| `ht117_deep` | 18 | [OK] | 17 entries, 5 cross-tablet; MA-KA-RI-TE = Etruscan maru. | 7 | 7 | 8 |
| `khania_corpus` | 21 | [OK] | Site-specific lexicon and scribal pattern. | 8 | 5 | 10 |
| `phaistos_disc` | 18 | [OK] | Sign 02 word-initial 19/19 (p=2e-14, BH-FDR survives). 7 exact repeats. Form A/B + closing KI-TI colophon. | 8 | 5 | 10 |
| `phaistos_disc_deep` | 21 | [OK] | Extended distributional + paradigm analysis of the Disc; corroborates phaistos_disc. | 8 | 5 | 10 |
| `re_suffix_analysis` | 18 | [OK] | 44 -RE words; likely dative/genitive II, matching Etruscan -e/-ra. | 7 | 6 | 10 |
| `sasara_investigation` | 18 | [OK] | SA-SA-RA = Anatolian-Luwian ishasara 'Lady'; a TITLE, not a name. | 6 | 8 | 8 |
| `silver_pin_KNZf31` | 21 | [OK] | Longest non-tablet inscription. 3 -KE past-tense verbs. Hymn/catalogue genre. | 7 | 7 | 8 |
| `syllabary_gaps` | 18 | [OK] | JO, QO, WU, ZI gaps identified; *301 -> JO is the strongest candidate. | 7 | 6 | 10 |
| `tyrsenian_translations` | 21 | [OK] | Skeleton readings (~30% lexical) of selected libation and admin texts; HT13 arithmetic confirms KU-RO. | 6 | 8 | 8 |
| `vasconic_european_test` | 30 | [OK] | Tests H_NEO's prediction that Linear A should show signal with Vasconic (Basque), Iberian, Tartessian and Krahe's Old-European hydronymy.  Lazaridis 2022 ancient-DNA evidence cited. | 7 | 6 | 10 |
| `zakros_corpus` | 21 | [OK] | Zakros lexicon and admin pattern. | 8 | 5 | 10 |
| `admin_tyrsenian` | 15 | [OK] | SI-KA = 'inscribed' (Etr. zic-a), 6x on nodules - strongest single match. | 6 | 6 | 10 |
| `etruscan_comparison` | 14 | [OK] | Tyrsenian beats Hurrian on every morphological test; lexical evidence weak. | 6 | 7 | 8 |
| `formula_full_translation` | 18 | [OK] | ~70% structural parse, ~25% lexical fill on IOZa2. | 6 | 7 | 8 |
| `inked_inscriptions_deep` | 21 | [OK] | Detailed treatment of Zc inked vessels and palaeography parallels. | 7 | 6 | 8 |
| `metal_inscriptions` | 18 | [OK] | 7 inscriptions; female Mother-Goddess cult confirmed in metal votives. | 7 | 6 | 8 |
| `tyrsenian_formula` | 15 | [OK] | Form A=dedicatory, Form B=locative; Pyrgi-tablet structural parallel. | 6 | 7 | 8 |
| `formula_significance` | 12 | [OK] | Form A/B coherence raw p=0.004 (n=4 underpowered, Fisher p=0.14). | 5 | 6 | 10 |
| `open_exploration` | 21 | [OK] | 14 incidental observations; archive-specific words at HT-Portico-11; A-TA-I-*301-WA-E variant. | 6 | 6 | 8 |
| `scribe_dialect_patterns` | 18 | [OK] | PA/PA2/PA3, RA/RA2 preferences differ by scribe; weak evidence for scribal schools. | 7 | 4 | 10 |
| `verb_identification` | 21 | [OK] | U-NA-(RU-)KA-NA- with -SI/-TI/-JA-SI is the strongest predicative paradigm; -KE next-best preterite. R35 `verb_paradigm_full.py` reframes the U-NA-(RU-)KA-NA- material as predicative/derivational variants of a deverbal-nominal stem KA-NA, not finite-verb cells. | 5 | 7 | 8 |
| `kana_investigation` | 15 | [OK] | 13 inscriptions, 10 ritual; KA-NA at minimum a ritual term, plausibly a divine name/epithet. R35 `verb_paradigm_full.py` finds bare KA-NA on HT 23a + HT 123+124b admin tablets next to CYP and KU-RO 20 totals, so KA-NA is best read as a deverbal-nominal stem ("offering / rite / sacred-portion") with predicative use in formulae rather than a finite-verb root with a 9-cell paradigm. | 5 | 6 | 8 |
| `thera_deep` | 18 | [OK] | 18 inscriptions pre-1628 BCE; KA-A-SI-TE possibly = later Greek kassiteros 'tin'. | 6 | 5 | 8 |
| `vocabulary_expansion` | 18 | [OK] | 5 exact + 5 substring matches; TU-RU-SA, A-RA, PA-RE added as candidates. | 4 | 6 | 10 |

## TIER C (Methodology) (38)

| Script | Round | Status | Key finding | R | C | Rep |
| --- | --- | --- | --- | --- | --- | --- |
| `build_dashboard_v2` | 25 | [OK] | Second-generation dashboard with knowledge_graph integration. | 10 | 6 | 10 |
| `build_grammar` | 21 | [OK] | Parses paradigm files and emits a formal grammar reference. | 10 | 6 | 10 |
| `build_report_pdf` | 29 | [OK] | Concatenates README, FINDINGS, WHITE_PAPER, GRAMMAR, glossary, CONCLUSIONS, MASTER_INDEX into REPORT.md/.html/.pdf. | 10 | 6 | 10 |
| `meta_analysis` | 26 | [SUP] | First-generation meta-analysis with manual catalogue and tier ranking. | 10 | 6 | 10 |
| `meta_analysis_v2` | 30 | [OK] | Round 30 refresh of the master index, timeline, and tier ranking; supersedes meta_analysis v1. | 10 | 6 | 10 |
| `af_structural_network` | 2 | [OK] | Tablet structure header/entry/total + word co-occurrence network. | 9 | 6 | 10 |
| `b_statistical_profile` | 2 | [OK] | a=40%, o=6% vowel distribution; consonant frequency; word length. | 10 | 5 | 10 |
| `build_dashboard` | 21 | [SUP] | First-pass HTML dashboard. | 10 | 5 | 10 |
| `comparative_method` | 21 | [OK] | 4/6 comparative-method tests pass, 2/6 fail (basic vocab + cognate count). Verdict: 'probable Tyrsenian affinity'. | 10 | 5 | 10 |
| `conclusions` | 21 | [OK] | Builds calibrated conclusions document. | 10 | 5 | 10 |
| `damage_uncertainty` | 21 | [OK] | 102 pristine, 17 heavily damaged, 78 best study targets. | 10 | 5 | 10 |
| `sign301_analysis` | 14 | [OK] | *301 is 4th most frequent sign (290x); 82% standalone on nodules. | 10 | 5 | 10 |
| `admin_vs_ritual_vocab` | 21 | [OK] | 584 admin-only vs 184 ritual-only words; register differentiation confirmed. | 9 | 5 | 10 |
| `final_report` | 21 | [SUP] | Builds FINAL_REPORT.md. | 10 | 4 | 10 |
| `hapax_contexts` | 21 | [OK] | 835 hapax (83.9% of vocabulary) - extreme agglutinative or extreme corpus-incompleteness. | 10 | 4 | 10 |
| `hypothesis_scorecard` | 18 | [OK] | Tyrsenian best-falsifiable (24/35); Isolate trivially highest (30/35); Hurrian/Semitic/IE rejected. | 8 | 7 | 8 |
| `master_index` | 21 | [SUP] | Original master-index builder for all results.txt files. | 10 | 4 | 10 |
| `overseas_inscriptions` | 21 | [OK] | Geographic survey of LA exports (Thera, Kea, mainland). | 9 | 5 | 10 |
| `quantity_histogram` | 18 | [OK] | 87.7% of quantities are round numbers; decimal + base-5 dominance. | 10 | 4 | 10 |
| `swadesh_comparison` | 21 | [OK] | Multi-sign matches: 0/149 across 5 languages. NULL RESULT - admin corpus genuinely lacks basic vocab. | 10 | 4 | 10 |
| `tablet_side_comparison` | 18 | [OK] | 74 tablet pairs; same-commodity format dominant. | 9 | 5 | 10 |
| `update_findings` | 21 | [OK] | Refreshes FINDINGS.md from result files. | 10 | 4 | 10 |
| `word_frequency_deep` | 18 | [OK] | 880 unique multi-syl word types; 78% hapax (extraordinarily high). | 10 | 4 | 10 |
| `c_libation_formula` | 2 | [OK] | 36 formula inscriptions segmented into 6 positions; Form A/B alternation discovered here. | 7 | 7 | 8 |
| `corpus_index` | 24 | [OK] | Builds inscription/word/scribe indexes consumed by everything downstream. | 10 | 3 | 10 |
| `d_substrate_matching` | 2 | [OK] | 259 Pre-Greek etyma tested; 21 strong matches with semantic context (FDR-survives, p=8.9e-08). | 8 | 6 | 8 |
| `information_theoretic` | 24 | [OK] | Bigram entropy, mutual information, and complexity metrics for Linear A. | 9 | 4 | 10 |
| `negative_space` | 21 | [OK] | Inventory of expected-but-absent items (Etruscan numbers, deity names). | 9 | 4 | 10 |
| `other_Aonly_signs` | 21 | [OK] | Distributional profiles of the rare A-only signs. | 9 | 4 | 10 |
| `overnight_log` | 21 | [OK] | Runs analyses overnight and timestamps results. | 10 | 3 | 10 |
| `query_corpus` | 24 | [OK] | Helper script for ad-hoc corpus queries. | 10 | 3 | 10 |
| `reduplication_compounding` | 21 | [OK] | Catalogue of reduplicated stems and compound forms. | 8 | 5 | 10 |
| `unsupervised_clustering` | 21 | [OK] | Clusters identify case-paradigm members and personal-name shapes. | 8 | 5 | 10 |
| `temporal_variation` | 18 | [OK] | 5 periods with 10+ inscriptions; LMIB dominates; late POZc1 outlier. | 8 | 4 | 10 |
| `testable_predictions` | 21 | [OK] | Catalogues what NEW evidence would confirm or refute the framework. | 8 | 4 | 10 |
| `textile_vocabulary` | 21 | [OK] | TELA-class compounds and likely textile terms. | 7 | 5 | 10 |
| `script_form_comparison` | 24 | [OK] | Sign-shape variation across scribes and periods. | 8 | 4 | 8 |
| `anatolian_substrate_test` | 27 | [SUP] | Heuristic log-evidence ledger reported H_AS > H_TYRS - REFUTED by formal Bayesian re-test in Round 28. | 4 | 5 | 8 |

## TIER D (Refutation) (8)

| Script | Round | Status | Key finding | R | C | Rep |
| --- | --- | --- | --- | --- | --- | --- |
| `hurrian_comparison` | 2 | [OK] | 8 tests: phonology/morphology compatible BUT lexicon + numbers REFUTE Hurrian. | 9 | 6 | 10 |
| `number_words` | 14 | [OK] | 6/10 Hurrian + 7/10 Etruscan numbers ABSENT - strong against both family hypotheses on numerals. | 10 | 5 | 10 |
| `etruscan_full_sweep` | 15 | [OK] | Numbers absent, deity names absent; only morphology and a handful of cognates remain. Motivated red-team. | 8 | 6 | 10 |
| `hurrian_lexical_search` | 14 | [OK] | Top matches all collapse to multi-spelling-expansion artifact (significance_testing C3 p=1.00). | 10 | 4 | 10 |
| `admin_hurrian` | 14 | [OK] | Most Hurrian etymologies for admin terms refuted under controlled tests. | 9 | 4 | 10 |
| `mycenaean_loans_reverse` | 21 | [OK] | Few/no convincing Mycenaean loans into Linear A (chronologically expected: Greek arrives later). | 8 | 4 | 10 |
| `foreign_loans` | 24 | [OK] | Hurrian, Anatolian, Semitic, Egyptian loan candidates surveyed; few survive. | 7 | 4 | 10 |
| `cypro_minoan` | 18 | [OK] | 5/6 Tyrsenian-hypothesis tests pass on CM corpus; -TI locative dominates 35%. | 5 | 6 | 6 |

## TIER E (Speculative / Superseded) (7)

| Script | Round | Status | Key finding | R | C | Rep |
| --- | --- | --- | --- | --- | --- | --- |
| `sign301_brute_force` | 24 | [OK] | TI scores HIGHEST (composite 185) but TI is a NEGATIVE CONTROL (already filled). JO ranks 2nd, only modestly above null mean. | 7 | 4 | 10 |
| `cretan_hieroglyphic` | 21 | [SUP] | ~20% sign sharing; CH likely parent script (c.2100-1700 BCE); Arkalochori axe is the bridge artifact. | 6 | 5 | 8 |
| `proto_tyrsenian` | 15 | [OK] | MU-RU/mulu confirmed as best lexical cognate; Kaminia stele compared. | 4 | 6 | 8 |
| `lemnian_deepcompare` | 21 | [OK] | Direct LA cognates of Lemnian surface forms (sivai, avis, sialchvis) NOT found. Morphology compatible only. | 4 | 5 | 8 |
| `sign301_joreading` | 15 | [SUP] | *301 = JO is 'PROBABLE 70-80%' under syllabary-gap + phonotactic + Pre-Greek criteria. | 4 | 5 | 8 |
| `formula_translation` | 14 | [OK] | 23 published proposals reviewed; A-TA-I as 'attai/father' tested. | 4 | 5 | 6 |
| `eteocretan_backread` | 14 | [SUP] | I-NA-I-DA on IOZa11 plus tuprmerieia-DU-PU2-RE link. Single-attestation alignments. | 3 | 5 | 6 |

## Contradictions between analyses

### Round 22 ML vs Round 29 ml_revalidation: who wins, Lemnian or Etruscan?

Round 22 ml_family_classifier reported Lemnian as Linear A's nearest neighbour in 90.2% of bootstrap resamples (cosine on the 28-d phonotactic feature vector).  Round 29 ml_revalidation re-ran the comparison under SIX different methodologies: Etruscan came first in 5/6 methods and Lemnian first in only 1/6, while Eteocretan was robustly in the top-3 of 7/7 methods.  The headline 'Tyrsenian-areal' answer is preserved either way; what changes is which Tyrsenian language is the closest match.  Resolution: report ml_revalidation's Etruscan-first ordering, and treat the Round 22 Lemnian rank-1 as a feature-pipeline artefact.

### Round 27 anatolian_substrate_test vs Round 28 anatolian_bayesian_revalidation

Round 27 anatolian_substrate_test ran a HEURISTIC log-evidence ledger over a custom-weighted set of pieces, and reported H_AS (Anatolian-substrate) > H_TYRS (Tyrsenian-areal) > H_ISO.  Round 28 anatolian_bayesian_revalidation re-ran the formal Round 25 sequential-Bayes framework with H_AS added as a new hypothesis and the morphological-typology test included as an explicit evidence piece (Hattic prefix-dominant; LA suffix-dominant), and found H_TYRS still dominant at ~97%, with H_AS a residual.  The Round 28 result is the formal computation; the Round 27 heuristic is now SUPERSEDED.

### Round 30 H_NEO vs Round 22 H_AREA

Round 22 (ml_family_classifier + bayesian_family_inference) established 'Tyrsenian-areal' as the modal posterior at ~94%.  Round 26 sound_correspondences_test then killed GENETIC Tyrsenian (rules fail the comparative method).  Round 26 divergence_dating quantified what genetic Tyrsenian would imply if true: a common ancestor 7500-10000 ya.  Round 30 neolithic_substrate_test takes the natural next step: rather than describing LA as Tyrsenian-areal (a label inherited from Iron-Age Italy), it reframes both LA and Tyrsenian as descendants of a common NEOLITHIC AEGEAN substrate carried by the first Anatolian farmers.  H_NEO does not refute H_AREA - it explains WHY H_AREA is true.  Practically: cite neolithic_substrate_test for the deepest claim, bayesian_family_inference for the formal posterior, and ml_revalidation for the phonotactic clustering.

### sign301_joreading vs sign301_brute_force

sign301_joreading claims *301=JO at 70-80%; sign301_brute_force ranks JO 2nd behind the negative-control TI.  Resolution: *301 = JO is the best gap-filling candidate but evidence is modest (4-5/10).

### deep_word_paradigm vs significance_testing D2

Productive-stem count fails Holm-Bonferroni (p=0.054).  'Productive morphology' claim is plausible but not proven by this statistic.

### etruscan_comparison / vocabulary_expansion vs significance_testing C1

The 24/88 Etruscan match rate is indistinguishable from random CV (p=0.85).  Cite specific cognates as plausible; do NOT cite the count as evidence.

### formula_significance vs significance_testing D1

'100% coherence' has p=0.004 (binomial) but Fisher's p=0.14; n=4 is underpowered.

## Supersession / redundancy map

Read one per cluster:

- **Vocabulary compendia**: prefer `new_lexical_hypotheses` over `comprehensive_glossary` > `vocabulary_synthesis` > `vocabulary_expansion`
- **Morphology overview**: prefer `morphology_strip` over `prefix_paradigm` > `deep_word_paradigm`
- **Verb paradigms**: prefer `verb_paradigms_deep` over `verb_identification`
- **Tablet pair / district**: prefer `place_network` over `tablet_pairs`
- **Phaistos Disc**: prefer `phaistos_disc` over `phaistos_disc_deep`
- ***301 sign value**: prefer `sign301_brute_force` over `sign301_joreading` > `sign301_analysis`
- **Etruscan lexical comparisons**: prefer `etruscan_full_sweep` over `etruscan_comparison` > `etruscan_dedicatory`
- **Hurrian refutations**: prefer `hurrian_comparison` over `hurrian_lexical_search` > `admin_hurrian` > `number_words`
- **Libation formula**: prefer `tyrsenian_formula` over `formula_full_translation` > `tyrsenian_translations` > `c_libation_formula` > `formula_significance`
- **Cretan Hieroglyphic**: prefer `cretan_hieroglyphic_deep` over `cretan_hieroglyphic`
- **Eteocretan**: prefer `eteocretan_full_audit` over `eteocretan_backread`
- **ML phonotactic clustering**: prefer `ml_revalidation` over `ml_family_classifier`
- **Anatolian substrate**: prefer `anatolian_bayesian_revalidation` over `anatolian_substrate_test` > `hattic_deep`
- **Project meta-index**: prefer `meta_analysis_v2` over `meta_analysis` > `master_index`
- **Dashboard / report**: prefer `build_report_pdf` over `build_dashboard_v2` > `build_dashboard` > `build_visualizations` > `knowledge_graph`

## Thematic grouping

**Family-affinity hypothesis testing**
- `bayesian_family_inference`, `ml_family_classifier`, `ml_revalidation`, `etruscan_head_to_head`, `hypothesis_scorecard`, `comparative_method`, `red_team_review`, `significance_testing`
- `hurrian_comparison`, `hurrian_lexical_search`, `admin_hurrian`, `number_words` (Hurrian REFUTED)
- `etruscan_comparison`, `etruscan_full_sweep`, `etruscan_dedicatory`, `proto_tyrsenian`, `admin_tyrsenian`, `tyrsenian_formula`, `tyrsenian_translations`, `tyrsenian_evidence_aggregation` (Tyrsenian areal/typological, NOT genetic)
- `sound_correspondences_test`, `divergence_dating` (Genetic Tyrsenian REJECTED, deep ancestor required)
- `anatolian_substrate_test` (SUPERSEDED) + `anatolian_bayesian_revalidation` + `hattic_deep` + `exotic_families_test` (Anatolian / exotics REJECTED)
- `neolithic_substrate_test` (current Round 30 unifying H_NEO model)
- `lb_continuity_audit`, `cypro_minoan`, `cretan_hieroglyphic_deep`, `eteocretan_full_audit` (script-and-language continuity)

**Decipherment / vocabulary**
- `comprehensive_glossary`, `new_lexical_hypotheses`, `vocabulary_synthesis`, `vocabulary_expansion`, `top20_readings`
- `improved_parser`, `numeric_systems`, `commodity_grades`, `fraction_contexts`, `quantity_histogram`
- `c_libation_formula`, `formula_full_translation`, `tyrsenian_formula`, `formula_significance`, `formula_sequence_mining`
- `silver_pin_KNZf31`, `phaistos_disc`, `phaistos_disc_deep`, `metal_inscriptions`, `inked_inscriptions_deep`
- `bilingual_search`, `keftiu_deep_extraction` (external evidence)

**Morphology and grammar**
- `morphology_strip`, `prefix_paradigm`, `pertinentive_network`, `deep_word_paradigm`, `re_suffix_analysis`
- `verb_identification`, `verb_paradigms_deep`, `a_ta_i_301_wa_ja`
- `place_suffixes`, `personal_name_structure`, `personal_names_etymology`

**Sites, scribes, archives**
- `place_network`, `gazetteer`, `khania_corpus`, `zakros_corpus`, `overseas_inscriptions`, `thera_deep`, `hagia_triada_archive`
- `scribe_analysis`, `scribe_dialect_patterns`, `site_signature`
- `tablet_pairs`, `tablet_translations`, `tablet_side_comparison`, `ht117_deep`, `full_translation_HT31`
- `trade_network` (Round 30 supply-chain reconstruction)

**Signs, phonology, script**
- `sign301_analysis`, `sign301_brute_force`, `sign301_joreading`, `syllabary_gaps`
- `b_statistical_profile`, `bigram_transitions`, `cross_script_signs`, `script_form_comparison`
- `cretan_hieroglyphic`, `cretan_hieroglyphic_deep`

**Statistics, methodology, infrastructure**
- `significance_testing`, `red_team_review`, `comparative_method`, `hypothesis_scorecard`, `swadesh_comparison`
- `summary_statistics`, `hapax_contexts`, `word_frequency_deep`, `unsupervised_clustering`, `negative_space`, `reduplication_compounding`
- `damage_uncertainty`, `data_validation`, `corpus_index`, `temporal_variation`, `testable_predictions`
- `information_theoretic`, `fragment_reconstruction`
- `build_report_pdf`, `build_dashboard_v2`, `build_visualizations`, `build_grammar`, `knowledge_graph`, `update_findings`, `conclusions`, `meta_analysis`, `meta_analysis_v2`, `master_index`, `query_corpus`, `final_report`, `overnight_log`

## Alphabetical detail

| Script | Tier | Round | Status | Key finding |
| --- | --- | --- | --- | --- |
| `a_ta_i_301_wa_ja` | B | 28 | [OK] | 16 attestations catalogued; segmentation favours [PFX]+[CORE]+[SFX] divine-name reading over verb conjugation. Best fit: Tyrsenian theonym + case. |
| `admin_hurrian` | D | 14 | [OK] | Most Hurrian etymologies for admin terms refuted under controlled tests. |
| `admin_tyrsenian` | B | 15 | [OK] | SI-KA = 'inscribed' (Etr. zic-a), 6x on nodules - strongest single match. |
| `admin_vs_ritual_vocab` | C | 21 | [OK] | 584 admin-only vs 184 ritual-only words; register differentiation confirmed. |
| `af_structural_network` | C | 2 | [OK] | Tablet structure header/entry/total + word co-occurrence network. |
| `anatolian_bayesian_revalidation` | B | 28 | [OK] | Re-runs Round 25 framework with H_AS added; H_TYRS still wins (~97%) under formal Bayes; H_AS posterior negligible. Morphological-typology mismatch with Hattic is decisive. |
| `anatolian_substrate_test` | C | 27 | [SUP] | Heuristic log-evidence ledger reported H_AS > H_TYRS - REFUTED by formal Bayesian re-test in Round 28. |
| `b_statistical_profile` | C | 2 | [OK] | a=40%, o=6% vowel distribution; consonant frequency; word length. |
| `bayesian_family_inference` | A | 25 | [OK] | P(Tyrsenian-areal) = 94.26%, P(Tyrsenian-genetic) = 2.64%, P(Isolate) = 3.10%. Areal-typological reading dominates. |
| `bigram_transitions` | B | 18 | [OK] | 795 distinct bigrams; PMI + phonotactic constraint analysis. |
| `bilingual_search` | B | 27 | [OK] | Catalogues every quasi-bilingual: Linear B homomorphy, Egyptian Keftiu, overseas inscriptions, CM-Ugarit; scored for usefulness. |
| `build_dashboard` | C | 21 | [SUP] | First-pass HTML dashboard. |
| `build_dashboard_v2` | C | 25 | [OK] | Second-generation dashboard with knowledge_graph integration. |
| `build_grammar` | C | 21 | [OK] | Parses paradigm files and emits a formal grammar reference. |
| `build_report_pdf` | C | 29 | [OK] | Concatenates README, FINDINGS, WHITE_PAPER, GRAMMAR, glossary, CONCLUSIONS, MASTER_INDEX into REPORT.md/.html/.pdf. |
| `build_visualizations` | B | 27 | [OK] | Self-contained dashboards: Zipf, site-network, morphology explorer, timeline, commodity-flow Sankey, formula alignment, search. |
| `c_libation_formula` | C | 2 | [OK] | 36 formula inscriptions segmented into 6 positions; Form A/B alternation discovered here. |
| `commodity_grades` | A | 14 | [OK] | OLE oil hierarchy +U > +DI > +MI > +KI > +E; all major commodities have known meanings. |
| `comparative_method` | C | 21 | [OK] | 4/6 comparative-method tests pass, 2/6 fail (basic vocab + cognate count). Verdict: 'probable Tyrsenian affinity'. |
| `comprehensive_glossary` | A | 20 | [OK] | 71 entries spanning Confirmed (13) to Functional (22). ~65% of corpus tokens covered. |
| `conclusions` | C | 21 | [OK] | Builds calibrated conclusions document. |
| `corpus_index` | C | 24 | [OK] | Builds inscription/word/scribe indexes consumed by everything downstream. |
| `cretan_hieroglyphic` | E | 21 | [SUP] | ~20% sign sharing; CH likely parent script (c.2100-1700 BCE); Arkalochori axe is the bridge artifact. |
| `cretan_hieroglyphic_deep` | B | 28 | [OK] | CH and LA share ~20% of signs; CH likely the immediate parent script (~2100-1700 BCE); Arkalochori axe is the bridge artefact. |
| `cross_script_signs` | B | 18 | [OK] | AB signs inherit Linear B values; A-only signs fill the LB gaps. |
| `cypro_minoan` | D | 18 | [OK] | 5/6 Tyrsenian-hypothesis tests pass on CM corpus; -TI locative dominates 35%. |
| `d_substrate_matching` | C | 2 | [OK] | 259 Pre-Greek etyma tested; 21 strong matches with semantic context (FDR-survives, p=8.9e-08). |
| `damage_uncertainty` | C | 21 | [OK] | 102 pristine, 17 heavily damaged, 78 best study targets. |
| `data_validation` | B | 27 | [OK] | Cross-validates lineara.xyz against lineara2 + Younger; sensitivity test for top-5 must-read claims. |
| `deep_word_paradigm` | B | 18 | [OK] | 9 productive stems with 3+ affix combinations (KA-NA, *301, SA-SA-RA, etc.). |
| `deity_identification` | B | 27 | [OK] | Specific identifications proposed: SA-SA-RA-ME = the Lady (Asasara/Ishassara), KA-NA = wine-god/dadekum, *301 male sky-god. |
| `divergence_dating` | B | 26 | [OK] | If Tyrsenian-Minoan are related, common ancestor must be 7500-10000 ya. Time depth motivates Round 30 H_NEO. |
| `eteocretan_backread` | E | 14 | [SUP] | I-NA-I-DA on IOZa11 plus tuprmerieia-DU-PU2-RE link. Single-attestation alignments. |
| `eteocretan_full_audit` | B | 30 | [OK] | Full Eteocretan corpus encoded; bidirectional bridge dictionary; Dreros 1 bilingual anchored. Eteocretan = late descendant of Minoan strongly supported. |
| `etruscan_comparison` | B | 14 | [OK] | Tyrsenian beats Hurrian on every morphological test; lexical evidence weak. |
| `etruscan_dedicatory` | B | 18 | [OK] | 15 Etruscan dedications; 7 structural isomorphisms with Linear A libation formula. |
| `etruscan_full_sweep` | D | 15 | [OK] | Numbers absent, deity names absent; only morphology and a handful of cognates remain. Motivated red-team. |
| `etruscan_head_to_head` | B | 25 | [OK] | Etruscan typologically closest reference (100% bootstrap) but gap to random control much smaller than to a real language pair. WEAK AREAL. |
| `exotic_families_test` | B | 28 | [OK] | All 5 exotic families fail basic vocab and morphology tests; H_TYRS posterior unchanged. |
| `final_bayesian_synthesis` | A | 30 | [OK] | 11-way categorical with H_NEO added; ~25 evidence pieces; Kolmogorov sequential update. Tests whether H_NEO outperforms H2_Tyrsenian-areal under formal Bayes; resolves competing-vs-hierarchical relationship between H2 and H9. |
| `final_report` | C | 21 | [SUP] | Builds FINAL_REPORT.md. |
| `foreign_loans` | D | 24 | [OK] | Hurrian, Anatolian, Semitic, Egyptian loan candidates surveyed; few survive. |
| `formula_full_translation` | B | 18 | [OK] | ~70% structural parse, ~25% lexical fill on IOZa2. |
| `formula_sequence_mining` | B | 18 | [OK] | 15 repeated 2-grams, 3 repeated 3-grams across distinct inscriptions. |
| `formula_significance` | B | 12 | [OK] | Form A/B coherence raw p=0.004 (n=4 underpowered, Fisher p=0.14). |
| `formula_translation` | E | 14 | [OK] | 23 published proposals reviewed; A-TA-I as 'attai/father' tested. |
| `fraction_contexts` | B | 18 | [OK] | 292 fraction tokens; 1/2 dominant universally; 1/16 and 1/60 for high-value commodities. |
| `fragment_reconstruction` | B | 25 | [OK] | Reconstruction of damaged signs by intra-word and bigram pattern matching; confidence-scored candidates. |
| `full_translation_HT31` | B | 21 | [OK] | ~65% of HT31 readable: vessel inventory at PU-KO 'tower/warehouse', 3000 *815-PATAQE storage units. |
| `gazetteer` | B | 21 | [OK] | Place-name database with Linear B cross-references and findspots. |
| `hagia_triada_archive` | B | 25 | [OK] | Comprehensive HT archive analysis: 147+ tablets, scribal topology, commodity flows, place-name network. |
| `hapax_contexts` | C | 21 | [OK] | 835 hapax (83.9% of vocabulary) - extreme agglutinative or extreme corpus-incompleteness. |
| `hattic_deep` | B | 28 | [OK] | Morphological-typology mismatch is fatal: Hattic prefix-dominant, LA suffix-dominant. Hattic LEXICAL hits do not survive when typology is added. |
| `ht117_deep` | B | 18 | [OK] | 17 entries, 5 cross-tablet; MA-KA-RI-TE = Etruscan maru. |
| `hurrian_comparison` | D | 2 | [OK] | 8 tests: phonology/morphology compatible BUT lexicon + numbers REFUTE Hurrian. |
| `hurrian_lexical_search` | D | 14 | [OK] | Top matches all collapse to multi-spelling-expansion artifact (significance_testing C3 p=1.00). |
| `hypothesis_scorecard` | C | 18 | [OK] | Tyrsenian best-falsifiable (24/35); Isolate trivially highest (30/35); Hurrian/Semitic/IE rejected. |
| `improved_parser` | A | 2 | [OK] | KU-RO = 'total' is arithmetically PROVEN: 6/25 simple tablets verify exactly, p=0.001. |
| `information_theoretic` | C | 24 | [OK] | Bigram entropy, mutual information, and complexity metrics for Linear A. |
| `inked_inscriptions_deep` | B | 21 | [OK] | Detailed treatment of Zc inked vessels and palaeography parallels. |
| `kana_investigation` | B | 15 | [OK] | 13 inscriptions, 10 ritual; KA-NA at minimum a ritual term, plausibly a divine name/epithet. |
| `keftiu_deep_extraction` | B | 30 | [OK] | Exhaustive Egyptian-to-LA transliteration table from 4 Keftiu sources; multiple confirmed phonetic targets for LA words. |
| `khania_corpus` | B | 21 | [OK] | Site-specific lexicon and scribal pattern. |
| `knowledge_graph` | B | 29 | [OK] | Unified graph linking 130+ analyses: WORD/INSCRIPTION/SITE/COMMODITY/HYPOTHESIS/EVIDENCE/DEITY nodes and edges; HTML visualisation included. |
| `lb_continuity_audit` | A | 29 | [OK] | Quantifies LA->LB inheritance: high for toponyms (~30-50%) and divine names (~40%), low for admin titles (~5-10%); supports H_SUBSTRATE over H_REPLACE. |
| `lemnian_deepcompare` | E | 21 | [OK] | Direct LA cognates of Lemnian surface forms (sivai, avis, sialchvis) NOT found. Morphology compatible only. |
| `ligature_analysis` | B | 18 | [OK] | 142 ligature types, 439 tokens; OLE/GRA/VIN/VIR systems mapped. |
| `linear_b_parallel` | B | 18 | [OK] | 37/175 LB words match LA; place names + Athena confirmed; admin-title innovations Greek-only. |
| `master_index` | C | 21 | [SUP] | Original master-index builder for all results.txt files. |
| `meta_analysis` | C | 26 | [SUP] | First-generation meta-analysis with manual catalogue and tier ranking. |
| `meta_analysis_v2` | C | 30 | [OK] | Round 30 refresh of the master index, timeline, and tier ranking; supersedes meta_analysis v1. |
| `metal_inscriptions` | B | 18 | [OK] | 7 inscriptions; female Mother-Goddess cult confirmed in metal votives. |
| `minoan_religion_synthesis` | B | 30 | [OK] | 7-section reconstruction of the Minoan religious system: divine names with confidence ratings, sites, libation formula, LB+Greek continuity, Anatolian/Hurrian parallels, scale. |
| `ml_family_classifier` | A | 22 | [OK] | Linear A closest to Tyrsenian (Eteocretan/Lemnian) in 90-100% of bootstrap resamples; Hurrian last 10/10. Phonotactic only. |
| `ml_revalidation` | A | 29 | [OK] | Etruscan first in 5/6 methods; Eteocretan in top-3 of 7/7. Tyrsenian areal robust across feature pipelines. |
| `morphology_strip` | B | 14 | [OK] | 20% of word tokens carry a recognised suffix; 17% a prefix. Ritual texts 2x more suffixed than admin. |
| `mycenaean_loans_reverse` | D | 21 | [OK] | Few/no convincing Mycenaean loans into Linear A (chronologically expected: Greek arrives later). |
| `negative_space` | C | 21 | [OK] | Inventory of expected-but-absent items (Etruscan numbers, deity names). |
| `neolithic_substrate_test` | A | 30 | [OK] | Unifying H_NEO model: LA is the last administrative witness of a 7000 BCE Anatolian-Neolithic substrate that also seeded Pre-Greek and (~later) Tyrsenian. Compatible with all surviving evidence. |
| `new_lexical_hypotheses` | B | 29 | [OK] | 30 new lexical hypotheses tested; ~12 STRONG/MODERATE; consolidated vocabulary database becomes Tier-3 reference. |
| `number_words` | D | 14 | [OK] | 6/10 Hurrian + 7/10 Etruscan numbers ABSENT - strong against both family hypotheses on numerals. |
| `numeric_systems` | A | 4 | [OK] | 1297 integers, 292 fractions; mixed base-10 + base-60 metrology fully understood. Max attested: 3000. |
| `open_exploration` | B | 21 | [OK] | 14 incidental observations; archive-specific words at HT-Portico-11; A-TA-I-*301-WA-E variant. |
| `other_Aonly_signs` | C | 21 | [OK] | Distributional profiles of the rare A-only signs. |
| `overnight_log` | C | 21 | [OK] | Runs analyses overnight and timestamps results. |
| `overseas_inscriptions` | C | 21 | [OK] | Geographic survey of LA exports (Thera, Kea, mainland). |
| `personal_name_structure` | B | 18 | [OK] | 476 candidate names; -NA gentilicium pattern matches Etruscan style. |
| `personal_names_etymology` | B | 30 | [OK] | Five-test etymological audit: ~12 names with multiple-test hits; -NA gentilicium pattern + Anatolian/Etruscan elements both present. |
| `pertinentive_network` | B | 15 | [OK] | 36 -SI tokens, 28 stems; -SI/-TI alternation parallels Etruscan pertinentive/locative. |
| `phaistos_disc` | B | 18 | [OK] | Sign 02 word-initial 19/19 (p=2e-14, BH-FDR survives). 7 exact repeats. Form A/B + closing KI-TI colophon. |
| `phaistos_disc_deep` | B | 21 | [OK] | Extended distributional + paradigm analysis of the Disc; corroborates phaistos_disc. |
| `place_network` | B | 15 | [OK] | HT 86/95 share 6 place names = same district, different records (assessments vs receipts). |
| `place_suffixes` | B | 18 | [OK] | 32 place candidates; -TO, -SU, -TA, -NA match pre-Greek toponym endings. |
| `prefix_paradigm` | B | 18 | [OK] | 53 productive stems with 2+ prefixes; U-NA-/U-NA-RU- extension on KA-NA. |
| `proto_tyrsenian` | E | 15 | [OK] | MU-RU/mulu confirmed as best lexical cognate; Kaminia stele compared. |
| `quantity_histogram` | C | 18 | [OK] | 87.7% of quantities are round numbers; decimal + base-5 dominance. |
| `query_corpus` | C | 24 | [OK] | Helper script for ad-hoc corpus queries. |
| `re_suffix_analysis` | B | 18 | [OK] | 44 -RE words; likely dative/genitive II, matching Etruscan -e/-ra. |
| `red_team_review` | A | 20 | [OK] | 'Minoan = Tyrsenian' headline demoted to 3-4/10. Many specific cognates pass within-corpus null but fail random-language null. |
| `reduplication_compounding` | C | 21 | [OK] | Catalogue of reduplicated stems and compound forms. |
| `sasara_investigation` | B | 18 | [OK] | SA-SA-RA = Anatolian-Luwian ishasara 'Lady'; a TITLE, not a name. |
| `scribe_analysis` | B | 15 | [OK] | 102 scribes; 51 substantive; 42 spelling variants; 3 commodity specialists. |
| `scribe_dialect_patterns` | B | 18 | [OK] | PA/PA2/PA3, RA/RA2 preferences differ by scribe; weak evidence for scribal schools. |
| `script_form_comparison` | C | 24 | [OK] | Sign-shape variation across scribes and periods. |
| `semantic_fields` | B | 15 | [OK] | 39.5% semantic coverage; Grain:47, Oil:14, Wine:27, Personnel:28 exclusive words. |
| `sign301_analysis` | C | 14 | [OK] | *301 is 4th most frequent sign (290x); 82% standalone on nodules. |
| `sign301_brute_force` | E | 24 | [OK] | TI scores HIGHEST (composite 185) but TI is a NEGATIVE CONTROL (already filled). JO ranks 2nd, only modestly above null mean. |
| `sign301_joreading` | E | 15 | [SUP] | *301 = JO is 'PROBABLE 70-80%' under syllabary-gap + phonotactic + Pre-Greek criteria. |
| `significance_testing` | A | 20 | [OK] | 8 of 14 claims survive BH-FDR. KU-RO arithmetic, Phaistos sign-02, hapax ratio, Pre-Greek, NA-SI all robust. Etruscan 24/88 lexical FAILS (p=0.85). |
| `silver_pin_KNZf31` | B | 21 | [OK] | Longest non-tablet inscription. 3 -KE past-tense verbs. Hymn/catalogue genre. |
| `site_signature` | B | 18 | [OK] | 12 sites profiled; ritual (-ME/-JA) vs admin (-SI/-TI) suffix profiles differ. |
| `sound_correspondences_test` | A | 26 | [OK] | Genetic-Tyrsenian sound rules FAIL the comparative method's regularity test. Genetic claim must be downgraded; areal stands. |
| `summary_statistics` | B | 18 | [OK] | 1721 inscriptions, 8600 tokens, 974 unique multi-syl words, 66% glossary coverage. |
| `swadesh_comparison` | C | 21 | [OK] | Multi-sign matches: 0/149 across 5 languages. NULL RESULT - admin corpus genuinely lacks basic vocab. |
| `syllabary_gaps` | B | 18 | [OK] | JO, QO, WU, ZI gaps identified; *301 -> JO is the strongest candidate. |
| `syntax_patterns` | B | 21 | [OK] | 138 line patterns; WLN (Word + Logogram + Number) is the canonical admin entry. |
| `tablet_pairs` | B | 18 | [OK] | 11 pairs share 3+ words; HT 86/95 grain district aligns. |
| `tablet_side_comparison` | C | 18 | [OK] | 74 tablet pairs; same-commodity format dominant. |
| `tablet_translations` | B | 15 | [OK] | 6 arithmetic verifications; name networks; place geography. Concrete reading examples. |
| `temporal_variation` | C | 18 | [OK] | 5 periods with 10+ inscriptions; LMIB dominates; late POZc1 outlier. |
| `testable_predictions` | C | 21 | [OK] | Catalogues what NEW evidence would confirm or refute the framework. |
| `textile_vocabulary` | C | 21 | [OK] | TELA-class compounds and likely textile terms. |
| `thera_deep` | B | 18 | [OK] | 18 inscriptions pre-1628 BCE; KA-A-SI-TE possibly = later Greek kassiteros 'tin'. |
| `top20_readings` | B | 27 | [OK] | Canonical Tyrsenian-framework readings of the 20 most translatable inscriptions, with per-word confidence. |
| `trade_network` | B | 30 | [OK] | Internal Cretan + overseas networks; commodity origins; supply chains; HT 86/95 grain district reconstructed. |
| `translatability_index` | B | 18 | [OK] | 1675 inscriptions ranked; 31 fully translatable (score=1.0). |
| `tyrsenian_evidence_aggregation` | B | 21 | [OK] | 3 Very-Strong + 15 Strong + 9 Moderate + 3 Suggestive + 3 Weakness lines. |
| `tyrsenian_formula` | B | 15 | [OK] | Form A=dedicatory, Form B=locative; Pyrgi-tablet structural parallel. |
| `tyrsenian_translations` | B | 21 | [OK] | Skeleton readings (~30% lexical) of selected libation and admin texts; HT13 arithmetic confirms KU-RO. |
| `unsupervised_clustering` | C | 21 | [OK] | Clusters identify case-paradigm members and personal-name shapes. |
| `update_findings` | C | 21 | [OK] | Refreshes FINDINGS.md from result files. |
| `vasconic_european_test` | B | 30 | [OK] | Tests H_NEO's prediction that Linear A should show signal with Vasconic (Basque), Iberian, Tartessian and Krahe's Old-European hydronymy.  Lazaridis 2022 ancient-DNA evidence cited. |
| `verb_identification` | B | 21 | [OK] | U-NA-(RU-)KA-NA- with -SI/-TI/-JA-SI is the strongest verb-like paradigm; -KE next-best preterite. |
| `verb_paradigms_deep` | B | 27 | [OK] | VSO-clause first-position scan; A-TA-I-*301-WA-JA paradigm scored highest as a verb candidate (score 56). |
| `vocabulary_expansion` | B | 18 | [OK] | 5 exact + 5 substring matches; TU-RU-SA, A-RA, PA-RE added as candidates. |
| `vocabulary_synthesis` | B | 16 | [OK] | 66.4% corpus coverage; 434 personal names identified by position. |
| `word_frequency_deep` | C | 18 | [OK] | 880 unique multi-syl word types; 78% hapax (extraordinarily high). |
| `zakros_corpus` | B | 21 | [OK] | Zakros lexicon and admin pattern. |

## Open questions / gaps (Round 30, Round-35-revised)

1. **Verb conjugation paradigm** - the U-NA-(RU-)KA-NA- material previously read as a 9-cell verb paradigm is reframed by R35 `verb_paradigm_full.py` as predicative/derivational variants of a deverbal-nominal stem KA-NA ("offering / rite / sacred-portion"). Bare KA-NA appears on HT 23a + HT 123+124b admin tablets next to CYP and KU-RO 20 totals as a noun. A genuine finite-verb conjugation grid is still unattested.
2. **Specific deity identification** - 'the Lady' (JA-SA-SA-RA-ME) is a title, not a name; *301-bearing male sky-god proposed but not named.
3. **No Rosetta Stone** - the closest substitutes are LB place-name descendants, the Egyptian Keftiu corpus (`keftiu_deep_extraction`) and the Dreros 1 Eteocretan bilingual (`eteocretan_full_audit`).
4. **Sign *301 phonetic value** - JO is best candidate; brute-force test gives modest support.
5. **~30% of tokens** still unidentified content words.
6. **Form A/B paradigm** - n=4 underpowered; needs 6+ more triple-observations.
7. **Systematic sound correspondences** - none documented; only ad-hoc rules. Sound_correspondences_test confirms genetic Tyrsenian fails.
8. **Genetic vs areal vs Neolithic substrate** - H_NEO is the most parsimonious unifying model under the present evidence. R35 `bayesian_synthesis_r35.py` revises the Round-31 P(H_NEO)=99.09% headline to a three-scenario posterior — CONSERVATIVE 94.54% (BF=62.79), MIDLINE 98.60% (BF=53.13), GENEROUS 99.71% (BF=53.13) — after the Pre-Greek phonotactic sub-prediction was refuted by `pregreek_blind_test.py` (p>=1=1.000, p>=2=0.59/0.93, p>=3=0.13/0.26 over two nulls, 10,000 perms). The Bayes factor on data lies in the Kass-Raftery "very strong" band (BF>30); the original "decisive" framing (BF>100) is downgraded. H_NEO remains modal under every prior tested. New evidence (peak-sanctuary excavations, additional bilinguals) could discriminate further.
9. **Sign *118 polyvalence** (R33 claim) - REFUTED by R35 `sign_polyvalence_audit.py`: of 113 signs attested >=5 times, zero are statistically polyvalent at BH-FDR q<0.05; *118 ranks 87/113 by Shannon entropy (H=0.516, mean=0.990, bootstrap p=1.000). Salgarella's separate *118 = standard dry-measure unit reading per se still stands.
10. **Admin headers** (A-DU, JE-DI, DA-QE-RA, ...) - function known, exact meaning unknown.

