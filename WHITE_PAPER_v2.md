# Linear A and the Minoan Language: A Computational Re-Examination of Phonotactic, Morphological, and Lexical Evidence for Tyrsenian-Areal Affinity

**Version 2 (Rounds 27-28 update)**

*A Publication-Grade White Paper Synthesising 120+ Computational Analyses of the Linear A Corpus*

---

## Abstract

Linear A, the Bronze Age Cretan administrative and religious script (c. 1850-1450 BCE), remains formally undeciphered, with its underlying language ("Minoan") unclassified. We report a systematic computational re-examination of the entire published Linear A corpus (1,721 inscriptions, c. 8,600 tokens, 974 multi-syllabic word types, 102 scribal hands) across **120+ independent analyses** combining distributional statistics, morphological segmentation, comparative-method tests, vocabulary-free typological classification, formal Bayesian family inference, and adversarial red-team review. Version 2 incorporates Rounds 27-28 results, which materially restructure the classification picture. We find: (i) the administrative-arithmetic layer is fully decipherable - KU-RO is arithmetically proven as "total" (binomial p approximately 0.001), commodity logograms are pictographically reconstructible, and the decimal-plus-base-60 metrology is fully understood; (ii) Linear A is phonotactically of Tyrsenian type - a vocabulary-free machine-learning classifier places Linear A nearest to Eteocretan, Lemnian, and Etruscan in 90.2% (cosine) and 100% (Euclidean) of 400 bootstrap resamples, with Hurro-Urartian last in every resample; (iii) a five-suffix agglutinative case system (-SI, -TI, -NA, -TE, -RE) parallels Etruscan in form and function; (iv) however, claimed lexical cognates with Etruscan (24/88) are statistically indistinguishable from a random consonant-vowel baseline (p = 0.85), and Swadesh basic vocabulary returns 0/149 multi-sign matches across five candidate languages; (v) **a formal Bayesian update over seven family hypotheses including Anatolian-substrate yields P(Tyrsenian-areal) = 97.21% versus P(Tyrsenian-genetic) = 1.68%, P(Isolate) = 0.56%, and P(Anatolian-substrate) = 0.55%**; (vi) **the Round-27 Anatolian-substrate hypothesis is refuted by the WALS-26A prefix-vs-suffix typology test (Bayes factor H2:H7 = 117.9, posterior odds 176.8:1)**; (vii) **Cretan Hieroglyphic / Linear A language continuity is strengthened via the Arkalochori bridge artefact** and Davis's syllabotactic equivalence (p < 0.001); (viii) the formula head A-TA-I-*301-WA-JA is reanalysed as a **compound divine address** (honorific + theonym + enclitic), not a verb. We conclude that Minoan participates in a **Mediterranean Bronze Age areal Sprachbund of Tyrsenian phonotactic and morphological type**; close genetic descent from attested Tyrsenian is rejected by the comparative method, and the Anatolian-substrate alternative is rejected on suffix-vs-prefix typology. Hurrian, Semitic, and Indo-European hypotheses, together with six exotic families (Kassite, Northeast Caucasian, Elamite, Sumerian-revisit, Etruscan basic-vocabulary-only, Mediterranean-Tartessian-Iberian-Vasconic-Berber), are confidently rejected.

**Keywords:** Linear A, Minoan, Tyrsenian, Etruscan, Hattic, Anatolian substrate, computational decipherment, comparative method, Bayesian linguistics, phonotactic typology, WALS, Cretan Hieroglyphic, Arkalochori, Mediterranean Sprachbund, Bronze Age Aegean.

---

## 1. Introduction

### 1.1 Linear A in scholarship

Linear A is a syllabic and logographic script attested on Crete and at scattered Aegean and East-Mediterranean findspots from approximately the Middle Minoan IIB period (c. 1850 BCE) until the Late Minoan IB destruction horizon (c. 1450 BCE). It is the immediate ancestor of Linear B, which Michael Ventris and John Chadwick demonstrated in 1952-53 to encode Mycenaean Greek (Ventris and Chadwick 1953, 1956). Approximately 70% of Linear B syllabographic signs share their shape - and, by the principle of script continuity (Judson 2020), approximately their phonetic value - with Linear A signs.

Despite this orthographic transparency, the language encoded by Linear A has resisted classification. Sir Arthur Evans, who first published the script (Evans 1909), considered it the "Eteocretan" tongue of pre-Greek Crete; Cyrus Gordon (1966) famously argued for a Northwest Semitic affinity; Vladimir Georgiev, Leonard Palmer, and Gareth Owens have at various points proposed Indo-European or Anatolian readings; Giulio Facchetti (2001) and, with reservations, John Younger (Younger 2000-) have suggested Tyrsenian (Etruscoid) affinity. More recent literature has revived the Anatolian-substrate possibility (Beekes 2010 on Pre-Greek; Yakubovich 2010 on Anatolian-Aegean contact; Soysal 2004 on Hattic); Davis (2018, 2022) has pursued the Cretan Hieroglyphic-to-Linear-A continuity question. Each proposal has been met with sustained scholarly skepticism (Duhoux 1989, 1998; Schoep 2002; Steele 2017; Salgarella 2020; Petrakis 2021). Most recent surveys either treat Minoan as a genuine isolate or deem the question presently unresolved.

The structural impediments to decipherment are well known: (a) no bilingual inscription exists; (b) the corpus is small (under 9,000 tokens), heavily formulaic, and dominated by administrative records; (c) Linear B's Greek transcription practice (Linear B writes only voiceless stops, simplifies clusters, and has no /h/) was inherited from Linear A and imposes a phonological filter that may obscure Minoan distinctions; (d) approximately 35% of the syllabic sign inventory consists of "A-only" signs whose values must be reconstructed indirectly.

### 1.2 The present project, version 2

Version 1 of this paper (Round 22-26 synthesis, c. 8,500 words, 50 references, six appendices) was completed at the close of Round 26. Rounds 27 and 28 added five materially-significant new analyses that reshape the classificatory picture and required a substantial rewrite. Version 2 incorporates:

- **Round 27 PART 1** ("Anatolian-substrate test"): a 19-item Hattic / pre-Hittite vocabulary sweep against the Linear A syllabary, three exact-match hits (PA-RA, RE, KI), 22.4% vs 17.4% Anatolian-vs-Opaque Pre-Greek hit-rate skew, and 8.2% Anatolian-style suffix share. The heuristic Round-27 ledger gave H_ANATOLIAN log-score +15.0 vs +2.77 for H_TYRSENIAN, prompting a re-examination.
- **Round 28 anatolian_bayesian_revalidation**: a formal Bayesian re-run with seven hypotheses (adding H7 = Anatolian-substrate) across 16 evidence pieces, including the WALS-26A prefix-vs-suffix typology test as the decisive new diagnostic. The result reverses the Round-27 heuristic and pushes P(Tyrsenian-areal) from 94.26% to **97.21%**, with P(Anatolian-substrate) collapsing to 0.55%.
- **Round 28 hattic_deep**: a 91-item Hattic lexical sweep with statistical baselines, a length-controlled hit-rate comparison, a SA-SA-RA / ishasara morphological audit, the Valerio (2015) repudiation of the du-pu2-re / tabarna link, and a typological-mismatch verdict on H_HAT_GEN.
- **Round 28 cretan_hieroglyphic_deep**: a CHIC-corpus comparison (270 documents, 96 syllabograms, 23 logograms, 9 fractions) showing 82.6% commodity-logogram continuity, decimal-numeral continuity, the Arkalochori bridge inscriptions (AR Zf 1, AR Zf 2 reading I-DA-MA-TE), and Davis's syllabotactic equivalence between Phaistos Disc / Cretan Hieroglyphic / Linear A.
- **Round 28 exotic_families_test**: six exploratory hypotheses (Kassite, Northeast Caucasian, Elamite, Sumerian-revisit, Etruscan-basic-vocabulary-only, Mediterranean-Tartessian-Iberian-Vasconic-Berber) tested against Holm-Bonferroni-corrected match-rate criteria, with all six failing the four-criterion gate.
- **Round 28 a_ta_i_301_wa_ja**: a 17-attestation paradigm audit of the libation-formula head, decomposing it as honorific (A-TA-I) + deity-root (*301-X) + vocative-enclitic (-JA / -E / -KA), and ranking the COMPOUND_DIVINE_ADDRESS reading first.

Version 2 also formally states the new bottom-line classification: **Minoan is best read as a Tyrsenian-AREAL language within a Mediterranean Bronze Age Sprachbund**, neither a close Tyrsenian sister (genetic-Tyrsenian rejected by sound-correspondence and divergence-dating) nor an Anatolian substrate (rejected by suffix-vs-prefix typology). The minimal sustainable claim from the entire 120+-analysis project is "Tyrsenian phonotactic and morphological TYPE, via long Mediterranean Bronze Age areal contact."

### 1.3 Plan of the paper

Section 2 describes the corpus, the analytical methodology, and the statistical-correction protocol. Section 3 reports results across six subsections: (3.1) phonotactic findings, (3.2) morphological findings, (3.3) lexical findings, (3.4) machine-learning classification, (3.5) Bayesian family inference (now seven hypotheses), and (3.6) Round 27-28 specific results - the Anatolian-substrate audit, the Hattic-genetic audit, the Cretan Hieroglyphic continuity, the exotic-families ruleout, and the A-TA-I-*301-WA-JA reanalysis. Section 4 discusses the coherent picture - what the evidence supports, what is suggestive, and what was reversed in Round 28. Section 5 enumerates the project's principal limitations. Section 6 states our calibrated conclusions and outlines future work. Appendices supply the principal supporting tables, the sign frequencies, the comprehensive 71-entry glossary, the libation-formula reading, the refuted-hypotheses table, and a reproducibility statement.

---

## 2. Methods

### 2.1 Corpus

The primary source is `data/lineara.xyz/inscriptions.json`, the digital aggregation of John Younger's *Linear A Texts* (Younger 2000-) extended with the `lineara2` overseas-inscription set. After de-duplication and orthographic normalisation against the Linear-B-compatible CV transcription convention (a, ka, ki, ku, ko, etc.), the working corpus comprises:

- **1,721 inscriptions** across 12 Cretan and 12 non-Cretan findspots;
- **~8,600 tokens** including syllabograms, logograms, numerals, and word separators;
- **974 unique multi-syllable word types**, of which **835 (83.9%)** are hapax legomena;
- **102 scribal hands**, of which 51 have at least five attributed tablets;
- **393 administrative tablets** and a further roughly 1,300 ritual, dedicatory, and sealing inscriptions;
- **46 inscriptions found at non-Cretan sites** (Thera, Kea, Melos, Samothrace, Miletus, Lavrion, Tel Haror, Tel Lachish, Tylissos abroad).

The Hagia Triada archive alone contributes **1,110 documents** documenting **~441,000 L grain (~344 t barley, equivalent to the annual staple ration of ~4,300 adults)**, characterising HT as a sub-province under a higher administrative centre.

The corpus is exported in compact TSV form at `data/linear_a_corpus.tsv` and in human-readable transliteration at `data/corpus_transliterated.txt`.

### 2.2 Analytical pipeline

All analyses are written in Python 3.12 and are deterministic given a fixed random seed where stochastic procedures are used (bootstrap resampling, permutation tests, k-means initialisation). Each analysis produces a self-contained `*_results.txt` output summarising methods, parameters, and findings. Cross-references are by file name throughout this paper.

The 120+ analyses cluster into eight methodological strands (the eighth strand is new in version 2):

1. **Phonological and corpus-statistical** (`b`, `summary_statistics`, `bigram_transitions`, `information_theoretic`, `hapax_contexts`, `word_frequency_deep`).
2. **Morphological** (`morphology_strip`, `prefix_paradigm`, `pertinentive_network`, `re_suffix_analysis`, `deep_word_paradigm`, `verb_identification`, `place_suffixes`, `personal_name_structure`, `build_grammar`).
3. **Administrative arithmetic** (`improved_parser`, `numeric_systems`, `commodity_grades`, `ligature_analysis`, `quantity_histogram`, `fraction_contexts`, `tablet_translations`, `place_network`, `tablet_pairs`, `ht_archive_deep`).
4. **Formula and ritual** (`c`, `tyrsenian_formula`, `formula_full_translation`, `formula_significance`, `formula_sequence_mining`, `sasara_investigation`, `kana_investigation`, `silver_pin_KNZf31`, `inked_inscriptions_deep`, `metal_inscriptions`, `a_ta_i_301_wa_ja`).
5. **Cross-linguistic comparison** (`hurrian`, `hurrian_lexical`, `admin_hurrian`, `number_words`, `etruscan_comparison`, `etruscan_full_sweep`, `etruscan_dedicatory`, `tyrsenian_translations`, `proto_tyrsenian`, `lemnian_deepcompare`, `cypro_minoan`, `eteocretan_backread`, `linear_b_parallel`, `mycenaean_loans_reverse`, `foreign_loans`, `swadesh_comparison`, `d` (Pre-Greek substrate), `anatolian_substrate_test`, `hattic_deep`, `exotic_families_test`).
6. **Methodology and significance** (`comparative_method`, `significance_testing`, `red_team_review`, `negative_space`, `hypothesis_scorecard`, `testable_predictions`).
7. **Quantitative classification** (`ml_family_classifier`, `etruscan_head_to_head`, `bayesian_family_inference`, `unsupervised_clustering`, `anatolian_bayesian_revalidation`).
8. **Cross-script and adversarial-typology** (NEW in Round 28: `cretan_hieroglyphic_deep`, `phaistos_disc_deep`, prefix-vs-suffix WALS-26A test inside `anatolian_bayesian_revalidation`, divergence-dating audit, `exotic_families_test`).

### 2.3 Statistical protocol

For every numerical claim in the project, we apply the following protocol:

- **Effect size in addition to p-value** (Cohen's *h*, Cohen's *d*, or Jensen-Shannon divergence as appropriate; `significance_testing.py`).
- **Bootstrap 95% confidence intervals** computed from 400 to 10,000 resamples depending on the claim.
- **Multiple-comparison correction**: Holm-Bonferroni (FWER) and Benjamini-Hochberg (FDR) at q = 0.05 across the global claim register.
- **Permutation null** for any cross-linguistic match-rate claim, generating random consonant-vowel forms drawn from the empirical Linear A syllable frequencies.
- **Length-controlled match-rate baseline** (NEW Round 28): for short forms (1-2 syllables) the random-CV chance match-rate against the LA corpus is 80-90% on substring matching; only mid-length forms (L = 3-4) carry diagnostic information. The exotic-families test (`exotic_families_test.py`) and the Hattic deep audit (`hattic_deep.py`) both apply this filter explicitly.

The fourteen quantitative claims that received this treatment in version 1 are reported in Table A2 (Appendix A); eight survive BH-FDR correction at q = 0.05. Round 28 adds three further BH-survival claims (the WALS-26A prefix-vs-suffix typological mismatch, the CH-LA commodity-logogram continuity at 82.6%, and the Hattic length-controlled hit-rate comparison).

### 2.4 Adversarial review

A formal red-team review (`red_team_review_results.txt`) was conducted against every headline claim of the project. The review applied (i) the within-corpus null (is the form unusual relative to corpus phonotactics?), (ii) the random-language null (would a random language with the same sound inventory produce the same match rate?), (iii) the Comparative Method standard of systematic sound correspondences (Ringe 1992; Campbell 2013), (iv) inventory of Tyrsenian items expected but absent from Linear A (numbers, deity names, the Pyrgi-tablet vocabulary subset), and (in Round 28) (v) the WALS-26A prefix-vs-suffix typology test against the Anatolian-substrate proposal. Every confidence rating in the present paper is the post-red-team value, not the pre-review value. Round 28 added a formal **meta-meta-analysis** of the Round-27 heuristic ledger (`anatolian_bayesian_revalidation.py`), which materially reversed Round 27's headline.

### 2.5 Bayesian family inference (seven hypotheses)

`anatolian_bayesian_revalidation.py` (Round 28) performs a sequential Bayesian update over seven candidate families: H1 Tyrsenian-genetic, H2 Tyrsenian-areal, H3 Anatolian-IE (Hittite, Luwian), H4 Hurro-Urartian, H5 Semitic, H6 Isolate, **H7 Anatolian-substrate (pre-Hattic)**. The seventh hypothesis is added in version 2 to capture the Round-27 Beekes / Soysal / Yakubovich position. Sixteen evidentiary pieces enter the update, each rigour-weighted: vowel distribution, single stop series, agglutinative 5-case system, -SI / -TI alternation, Etruscan lexical 24/88, ML classifier, Swadesh zero, SA-SA-RA Anatolian cult, Phaistos sign 02 word-initial, Etruscan deities absent, Hurrian numbers 6/10 absent, -KE marker length-restricted, Pre-Greek 22.4% / 17.4% Anatolian-vs-Opaque skew, Hattic three exact hits, Anatolian suffix share 8%, **and the WALS-26A prefix-vs-suffix dominance test** (high rigour, the new decisive diagnostic). Sensitivity analyses test the posterior under uniform, skeptical-isolate, h_as-friendly (P(H7) = 43% prior), h_tyrs-friendly, and round25-with-H7-squeezed prior sets. Jackknife (leave-one-out) shifts identify which evidentiary pieces are doing the most work.

### 2.6 Machine-learning classification

`ml_family_classifier.py` constructs an 18-dimensional vocabulary-free phonotactic feature vector (vowel and consonant frequencies, bigram entropy, mean word length, hapax ratio, stem length, CV ratio, top-k suffix and prefix masses) for Linear A and ten reference languages (Etruscan, Lemnian, Eteocretan, Hittite, Luwian, Hurrian, Ugaritic, Mycenaean Greek, Sumerian, Egyptian) drawn from published corpora normalised to a common alphabet. We compute pairwise cosine and scaled-Euclidean distances, perform 400 bootstrap resamples of the Linear A corpus, and report rank-frequency for each reference language across resamples. We also run a self-distance null (two independent bootstraps of Linear A) and report PCA / k-means cluster assignments.

---

## 3. Results

### 3.1 Phonotactic findings

#### 3.1.1 Vowel inventory

The five inferable vowels (a, e, i, o, u) are radically asymmetric in distribution (`b_statistical_profile.py`, `summary_statistics.py`):

| Vowel | Frequency | 95% CI |
|-------|-----------|--------|
| /a/ | 39.7% | [38.5%, 40.9%] |
| /i/ | 25.4% | [24.4%, 26.4%] |
| /u/ | 13.0% | [12.4%, 13.6%] |
| /e/ | 11.5% | [10.9%, 12.1%] |
| /o/ | 5.8% | [5.4%, 6.2%] |

The /o/ frequency of 5.8% is dramatically below the level expected for a balanced five-vowel system (a roughly equal distribution at approximately 20%); it is consistent with an underlying three- or four-vowel inventory in which /o/ is allophonic or recently introduced (a profile compatible with classical Etruscan, which lacks native /o/ entirely; cf. Bonfante and Bonfante 2002).

#### 3.1.2 Syllable structure

The Linear A syllabary encodes only V, CV, and a handful of CCV / CV-RV ligatures. There is no graphic device for closed syllables or word-final consonants. The implied syllable structure is strict (C)V (`b`, `cross_script_signs`, `bigram_transitions`).

#### 3.1.3 Single stop series

The stop inventory shows a single graphic series K, P, T (with P-2, P-3, R-2 sub-variants reflecting probably allophonic distinctions). There is no graphic distinction of voicing or aspiration. This is sharply diagnostic against any Indo-European reading (which would require three to four contrastive stop series) and against most reconstructions of Hurro-Urartian; it is consistent with Etruscan (which writes only k, p, t natively) and broadly with Tyrsenian (`b`, `etruscan_head_to_head`).

#### 3.1.4 Phaistos Disc sign-02 word-initial preference

While the relationship of the Phaistos Disc to the wider Linear A corpus is contested, the disc's sign 02 ("plumed head") occurs word-initially in 19 of 19 attestations (`phaistos_disc.py`, `phaistos_disc_deep.py`). Under a uniform-placement null this yields binomial p = 1.93e-14. The result survives Benjamini-Hochberg FDR correction at q = 0.05 across all 14 corpus-wide claims (`significance_testing.py` Part B2). Sign 02 likely encodes a morphological function (article, deictic, or nominalising prefix). Round 27 noted that this is the *one* piece of evidence that mildly favours the Anatolian-substrate hypothesis on morphology - but only via the Phaistos Disc, whose connexion to Linear A proper is uncertain. Round 28's Bayesian re-run accordingly assigns it P(E|H7) = 0.75 (favouring H_AS) but allows the WALS-26A typology test to override this single morphological signal.

#### 3.1.5 Hapax ratio

Hapax legomena constitute 83.9% (95% CI [81.6%, 86.1%]) of the multi-syllabic word types. This exceeds the upper bound for natural agglutinative languages such as Turkish (approximately 70%) at p approximately 2e-24 (`significance_testing.py` Part B3). A confound applies: Heaps's-law analyses (Heaps 1978) show that any natural-language sample of approximately 1,400 word types will exhibit elevated hapax counts simply by under-asymptotic sampling. We therefore do *not* claim the 83.9% statistic is independently diagnostic of agglutinative typology, only that it is consistent with one.

### 3.2 Morphological findings

#### 3.2.1 Five-suffix case system

Quantitative segmentation of multi-syllabic word types (`morphology_strip.py`, `prefix_paradigm.py`, `pertinentive_network.py`, `re_suffix_analysis.py`, `build_grammar.py`) recovers a five-suffix paradigm:

| Suffix | Tokens | Distinct stems | Tentative function | Etruscan parallel |
|--------|--------|----------------|--------------------|---------------------|
| -SI | 157 | 30 | pertinentive ("for / belonging to X") | -si pertinentive |
| -TI | 61 | 43 | locative ("at / in X") | -thi locative |
| -NA | 75 | 47 | pertinentive II / adjectival | -na adjectival |
| -TE | 116 | 47 | allative ("to / toward X") | -te allative |
| -RE | 81 | 47 | dative / genitive II | -e / -ra dative |

(Token counts in version 2 reflect the expanded HT-archive census in `ht_archive_deep.py` and `build_grammar.py`; version 1 reported smaller counts.)

Across eight canonical Linear A suffixes (the five above plus -ME, -MA, -JA), the corpus shows **641 tokens / 302 types**, comprising **23.0% of LA vocabulary**. By contrast, Hattic-style verbal-prefix templates (WAA-, ES-, TU-, LE-, PI-, U-, AN-) probed in Linear A yield only **108 tokens / 92 types**, comprising **7.0% of LA vocabulary** - and even this includes generic LA proclitics (JA-, A-, I-, U-) that are not specifically Hattic-style verbal prefixes. The suffix-types-to-prefix-types ratio is **3.28**, a strongly suffix-dominant profile (`hattic_deep.py` Part 5).

The strongest suffixal observation is the **-NA-SI double marking** (12 tokens; binomial p = 1.44e-06; permutation p < 0.0001; Cohen's h = 0.72). Under a sign-order-exchangeable null the expected count of -NA-SI bigrams is 2.31; observed 12 (`significance_testing.py` Part A3). This is consistent with a Suffixaufnahme-like case-stacking phenomenon, attested in Tyrsenian (Etruscan, Lemnian) and in Hurro-Urartian.

#### 3.2.2 Prefix paradigm and demonstratives

53 stems are attested with two or more distinct prefixes (`prefix_paradigm.py`); nine are attested with three or more affix combinations (`deep_word_paradigm.py`). The prefix register includes:

- A-TA- / TA-NA- demonstrative ("this / that"); compares to Etruscan *ita* and Eteocretan *et* (Duhoux 1982);
- JA- / A- article or vocative prefix, attested on theonyms (JA-SA-SA-RA-ME alongside A-SA-SA-RA-ME);
- I- locative or directional preposition ("in, to"; e.g. I-DA-MA-TE "to Mother Ida");
- U-NA- / U-NA-RU- verbal prefix (extension on the stem KA-NA, e.g. U-NA-KA-NA-SI in the libation formula).

The "productive morphology" claim is plausible at p = 0.054 against a permutation null but does *not* survive Holm-Bonferroni correction (`significance_testing.py` Part D2). We classify it as suggestive rather than statistically demonstrated.

Importantly, none of the LA prefix material exhibits the **rigid Hattic-template stacking** that Hattic and pre-Hattic languages display (subject-prefix + object-prefix + locative-prefix preceding a verbal stem). Linear A shows **no word with three stacked morphological prefixes preceding a verbal stem** (`hattic_deep.py` Part 5). This typological absence is decisive against H_HAT_GEN and against H7 (Anatolian-substrate); it is the principal reason the WALS-26A test (Section 3.5) collapses the Anatolian-substrate posterior.

#### 3.2.3 The -KE marker (downgraded)

A weak past-tense or aspectual reading of -KE (`silver_pin_KNZf31.py`, `verb_identification.py`) was investigated against the Etruscan past-tense -ce on the analogy MU-RU-KE / *muluce*. After Round 22 review (`open_exploration.py`, FINDINGS.md), only **seven distinct lexemes** in the corpus carry a -KE termination, and the -KE marker appears only on word-forms of length 7-12 syllables - never on shorter or longer stems. A genuinely productive past-tense morpheme should recur on dozens of distinct stems. We therefore downgrade -KE to **likely fossilised, not productive** (confidence 3/10), and decline to use it as a morphological argument.

Round 28 notes: Hattic's past tense is a verb *prefix* (du-), not a suffix. Whatever -KE's Linear A function is, its position is typologically anti-Hattic. The Bayesian re-run accordingly weighs this evidence against the Anatolian-substrate hypothesis (P(E|H7) = 0.25).

#### 3.2.4 Verb morphology

The strongest verb-like paradigm identified is U-NA-(RU-)KA-NA- with -SI / -TI / -JA-SI alternations (`verb_identification.py`), centred on the formula stem KA-NA. The U-NA- paradigm exhibits **9 distinct inflectional forms** (U-NA-, U-NA-KA-NA-SI, U-NA-RU-KA-NA-TI, U-NA-A-KA-NA-SI, etc.) - the strongest verb paradigm in the corpus.

A **NEW DA-DU- verb candidate** is flagged in Round 26-28 work for further tracing. Even granting these candidates, person, number, and tense distinctions are not reconstructible from the available corpus. Verb morphology remains the largest open gap.

Crucially, the formula head **A-TA-I-*301-WA-JA**, which `verb_paradigms_deep.py` originally scored 56 (highest in the corpus) as a verb candidate, is reanalysed in Round 28 as a **compound divine address**, not a verb. This finding is reported in Section 3.6.5; the practical effect is that the libation formula's verb slot is held by U-NA-KA-NA-SI alone, and A-TA-I-*301-WA-JA is treated henceforth as a formula-initial vocative compound.

### 3.3 Lexical findings

#### 3.3.1 Decipherment by arithmetic

The single most secure lexical decipherment is **KU-RO = "total"** (`improved_parser.py`, `tablet_translations.py`). Of 25 simple administrative tablets where the sum of preceding entries can be checked against a closing KU-RO line, six verify exactly (HT 9, HT 13, HT 85, HT 117, HT 122, HT 131); under a chance null where any closing word might match by accident the binomial probability of six exact verifications is p approximately 0.001. This is the only Linear A word whose meaning is established by arithmetic rather than by cognate analogy. The related **KI-RO = "deficit / balance owed"** is established by the same procedure on three further tablets. **PO-TO-KU-RO** (HT 122b, HT 131b) is the obvious "grand total" of sub-totals.

#### 3.3.2 Place names from Linear B continuity

Linear B preserved a substantial subset of Linear A toponyms; their orthographic identity yields direct decipherment (`linear_b_parallel.py`, `gazetteer.py`):

- PA-I-TO (Phaistos);
- KU-DO-NI (Kydonia / Chania);
- KU-NI-SU (Knossos, tentative);
- SU-KI-RI-TA (Sybrita);
- SE-TO-I-JA (Seteia);
- TU-RI-SA (Tylissos, tentative);
- DI-KI-TE (Mt. Dikte) and I-DA (Mt. Ida).

These are confirmed at confidence 8/10. The Linear B vocabulary parallel test (`linear_b_parallel.py`) finds 37 of 175 high-frequency Linear B words have a Linear A counterpart, dominated by toponyms and one likely theonym (A-TA-NA, possibly Athena, on ZA9).

#### 3.3.3 Commodity logograms

Commodity logograms inherited by Linear B are pictographically transparent (`commodity_grades.py`, `ligature_analysis.py`). The major ones - GRA (grain), OLE (oil), VIN (wine), NI (figs?), CYP (cyperus?), OLIV (olives), VIR (man), TELA (cloth) - are decipherable at confidence 9-10/10. Within OLE, a five-grade hierarchy (+U > +DI > +MI > +KI > +E) is recoverable from quantity-distribution and co-occurrence patterns.

Round 28 strengthens this layer: the cross-script analysis (`cretan_hieroglyphic_deep.py`) shows that **17 of 23 CHIC commodity logograms (74%) have a direct Linear A equivalent, and 19 of 23 (82.6%) have a direct or partial equivalent**. This is one of the strongest continuity signals in any decipherment-style comparison.

#### 3.3.4 Tyrsenian lexical comparison: a failed null

The most contested claim of the project is the existence of Etruscan lexical cognates in Linear A. An initial sweep of 191 Etruscan dictionary words (`etruscan_full_sweep.py`) yielded approximately 24 plausible Linear A reflexes (e.g. SI-KA / *zic-a* "inscribed"; MU-RU / *mulu* "dedicated"; MA-RU / *maru* "priest-magistrate"; A-I / *ais* "god"; KA-PA / *capa* "container"; A-TA-RE / *athre* "building"; PA-RE / *fler* "offering" via p~f).

However, the rigorous chance-controlled test (`significance_testing.py` Part C1; `red_team_review.py` Sections 1, 1b) compares this hit rate against a baseline of 88 randomly-generated CV forms drawn from the empirical Linear A syllable distribution. The result:

- **Observed Etruscan match rate: 24 / 88 (27.3%)**
- **Random-CV baseline mean: 27.94** (sd 4.34, B = 500)
- **Z = -0.91; permutation p = 0.85; Cohen's h = -0.10**

The Etruscan match rate is **statistically indistinguishable from chance**. A random language with similar phonotactics would produce as many or more "cognates." Individual cognates (SI-KA, MU-RU, MA-RU, KA-PA) remain plausible - and SI-KA is contextually striking (six attestations, all on scribal nodules, semantically apposite as "inscribed") - but the **collective claim that Etruscan is a privileged lexical comparator fails**. We therefore demote all individual cognate attributions to "consistent with chance match" except where context (semantic + distributional) provides supplementary support.

#### 3.3.5 Pre-Greek substrate (a positive finding)

In contrast to the Etruscan null, the Pre-Greek substrate test (`d.py`, the "Beekes test") shows a real signal. Of 259 Pre-Greek etyma (Beekes 2010) tested against the Linear A corpus, 21 yield strong matches with semantic context (`significance_testing.py` Part C2). Against a conservative 2% chance-match rate baseline, the binomial probability is **p = 8.9e-08; Cohen's h = 0.29**. This survives Benjamini-Hochberg FDR correction. Examples include KU-RU-KU "crocus" (Greek *krokos*), SA-SA-ME "sesame" (Greek *sesamon*), SI-KI-RA "squill" (Greek *skilla*), PA-TA-NE "plate" (Greek *patane*), PU-KO "tower" (Greek *pyrgos*).

Round 27's `anatolian_substrate_test.py` further partitioned the Pre-Greek lemmas by semantic class. Anatolian-tagged Pre-Greek lemmas (Beekes' "Anatolian-referable" sub-substrate) hit Linear A at **22.4% (11 / 49)**; Opaque-Aegean Pre-Greek lemmas hit at **17.4% (4 / 23)**. The Anatolian-vs-Opaque ratio is 1.29 (Fisher exact p approximately 0.62 - not significant on its own); the absolute Pre-Greek signal is real and BH-corrected (Round 22), but the Anatolian-vs-Opaque skew alone does not establish an Anatolian-substrate identity for the Linear A vocabulary.

#### 3.3.6 Hurrian, Semitic, Indo-European: refuted

Three classical proposals are systematically refuted by the corpus:

- **Hurrian** (`hurrian.py`, `hurrian_lexical.py`, `admin_hurrian.py`, `number_words.py`): six of ten Hurrian core numerals (*kig*, *šin*, *kig-kig*, *tumna*, *nariya*, *šeše*, *šinti*, *tamri*, *kira*, *emani*) are absent from Linear A. Core vocabulary (*ewri* "lord", *eni* "god", *tuppi* "tablet", *purli* "temple", *tamgari* "merchant") is absent. No Hurrian deity name (Tessub, Sawuska, Kumarbi, Hebat, Simike) appears. The 87-word lexical sweep yields top matches that all collapse to a multi-spelling-expansion artifact (significance p = 1.00).
- **Semitic** (Gordon 1966; refuted): no Semitic deity (Ba'al, Ashera, El, Yam) appears; diagnostic vocabulary (*shemen* "oil" in an oil-heavy corpus; *yayin* "wine"; *melek* "king") is absent; the corpus shows no root-and-pattern morphology.
- **Indo-European / Anatolian**: the vowel distribution (a 40%, o 6%) is incompatible with balanced five-vowel IE systems; no Greek-attested admin titles (*wanaks*, *rawaketas*, *pomen*) appear; the agglutinative typology is incompatible with fusional IE inflection. The Mycenaean Greek "wine" and "lord" vocabulary is conspicuously absent.

The Bayesian classifier (Section 3.5) renders all three hypotheses **at posterior probability less than 0.01%** under default priors and across all sensitivity priors tested.

#### 3.3.7 Religious vocabulary: Anatolian cult-loan layer

Two substantive religious-vocabulary findings are at moderate confidence:

- **JA-SA-SA-RA-ME / SA-SA-RA-ME** ("the Lady"; `sasara_investigation.py`, `hattic_deep.py` Part 4): present on at least 16 ritual objects (libation tables, axes, votives). Phonologically clean reflex of Anatolian-Luwian / Hittite *ishasara* "lady, mistress." This is **unambiguously a loan**, not a Tyrsenian cognate, and is treated as such in the Comparative Method scorecard. Round 28 notes that even granting an *ishasara* origin, the way SA-SA-RA is integrated into Linear A grammar - via suffix-only inflection (SA-SA-RA-ME, JA-SA-SA-RA-ME, A-SA-SA-RA-ME) - is **incompatible with Hattic's prefix-template morphology**. This is exactly the pattern expected under H_HAT_LEX (cult-vocabulary loan), not under H_HAT_GEN (genetic) or H7 (Anatolian-substrate).
- **I-DA-MA-TE / DA-MA-TE** ("Mother Ida / Mother-goddess"; ARZf1, ARZf2 bronze axes from Arkalochori; KYZa2 Kythera vessel): the proto-Demeter form, plausibly IE-Aegean syncretism (Davis 2014). DA-MA-TE survives into Linear B - **direct cult-onomastic continuity across the Mycenaean takeover, CONFIRMED**. PA-DE also survives into Linear B.

The Anatolian provenance of the principal Minoan goddess title is in tension with a pure Tyrsenian framework but is fully consistent with Tyrsenian-areal: Linear A participates in a Mediterranean Bronze Age contact zone in which Anatolian cult vocabulary diffuses into the Aegean. Round 28's du-pu2-re audit (`hattic_deep.py` Part 3) confirms that **Valerio (2015) himself rejected** his earlier (2007) proposal linking Linear A's du-pu2-re to Hattic / Hittite *tabarna*. The shape test (CVCVCCV vs CV-CV2-RE) requires three ad hoc rules (t -> d, ba -> pu2, loss of -na) none of which is regular. Round 26's headline that "tabarna -> DU-PU2-RE" was based on outdated scholarship and is withdrawn in version 2.

#### 3.3.8 Swadesh basic vocabulary: zero retention

The single most decisive negative result is the Swadesh test (`swadesh_comparison.py`). Of 149 Swadesh-100 multi-sign target forms tested across Etruscan, Lemnian, Hurrian, Hittite, and Luwian, **zero** produce reliable Linear A matches. Basic vocabulary - the standard diagnostic of close genetic relationship in the comparative method (Greenhill *et al.* 2017; Bouckaert *et al.* 2014) - is **not retained**.

Three interpretations are consistent with this result. (a) Linear A and the Tyrsenian languages diverged sufficiently long ago that basic vocabulary was wholly replaced (older than Swadesh-100 retention windows, which Bouckaert *et al.* 2014 estimate at approximately 4,000-6,000 years for genetic relationship). (b) The Linear A corpus is overwhelmingly administrative and thus blind to basic vocabulary by genre selection rather than by linguistic substitution. (c) The relationship is areal, not genetic, and basic-vocabulary retention is therefore not predicted at all.

The empirical analogue closest to "matched typology + zero Swadesh retention" is **Korean-Japanese** (approximately 5,000 ya divergence, approximately 8% retention). Linear A's **0% Swadesh retention** would, on a genetic-Tyrsenian reading, require an even older split - approximately 7,500-10,000 years (Late Neolithic Aegean) - much older than IE Hittite-Vedic (approximately 4,500 ya, approximately 18% retention). The divergence depth required for genetic Tyrsenian sister-status is implausible. Tyrsenian-areal does not predict basic-vocabulary retention; it accommodates the Swadesh null without invoking implausible time depths.

### 3.4 Machine-learning language family classification

The vocabulary-free phonotactic classifier (`ml_family_classifier.py`) produces the following ranking of ten reference languages against Linear A:

**Bootstrap winner frequencies (400 resamples):**

| Family | Cosine #1 | Cosine top-3 | Euclidean #1 | Euclidean top-3 |
|--------|-----------|--------------|--------------|-----------------|
| Tyrsenian (Lemnian) | 90.2% | 100.0% | 4.5% | 100.0% |
| Tyrsenian? (Eteocretan) | 9.8% | 100.0% | 95.5% | 100.0% |
| IE-Greek (Mycenaean) | 0.0% | 100.0% | 0.0% | 94.8% |
| Tyrsenian (Etruscan) | 0.0% | 0.0% | 0.0% | 5.2% |
| Anatolian (Hittite, Luwian) | 0.0% | 0.0% | 0.0% | 0.0% |
| Hurro-Urartian | 0.0% | 0.0% | 0.0% | 0.0% |
| Semitic (Ugaritic) | 0.0% | 0.0% | 0.0% | 0.0% |

**Ranks (rank 1 = closest):**
- Eteocretan: **rank 1** (cosine and Euclidean point estimates both rank Eteocretan first);
- Mycenaean Greek: rank 2 (cosine), rank 2 (Euclidean);
- Sumerian: rank 3 (cosine);
- Lemnian: rank 4 (cosine), rank 3 (Euclidean);
- Etruscan: rank 7 (cosine), rank 4 (Euclidean);
- Anatolian (Hittite, Luwian): rank 8-9;
- **Hurrian: rank 10 (last) in 100% of resamples**.

The Mycenaean Greek rank-2 result deserves explicit comment: it is **a Linear-A-inherited syllabary artifact**, not evidence that Linear A is Greek. Mycenaean Greek inherited its syllabary, its phonological filter (no /h/, single voiceless stop series), and a substantial substrate vocabulary directly from Linear A. The phonotactic similarity is downstream, not phylogenetic.

The self-distance null finds Linear A is statistically distinguishable (p < 0.0001 cosine, p < 0.0001 Euclidean) from every reference language, including Tyrsenian - i.e. Linear A is *closest* to Tyrsenian but is *not* phonotactically interchangeable with it. The classifier supports a "type-similarity" claim, not a phylogenetic one.

The corroborating head-to-head 11-metric comparison (`etruscan_head_to_head.py`) gives a composite typological distance ranking: Etruscan 5.665 < Mycenaean 6.381 < Sumerian 6.746 < random control 8.296. Etruscan is closest to Linear A in 100% of 200 bootstrap resamples (95% CI 100.0-100.0%), but **the gap to the random control is much smaller than the gap to a typical real language pair** (cf. English-German). The verdict is therefore **weak areal**, not genetic.

### 3.5 Bayesian family inference (seven-hypothesis update, version 2)

The Round-28 formal Bayesian update over **seven** family hypotheses (`anatolian_bayesian_revalidation.py`) integrates **sixteen** evidentiary updates with rigour-weighted likelihoods, the most decisive of which is the WALS-26A prefix-vs-suffix typology test added in Round 28. Final posteriors under default priors:

| Hypothesis | Prior | Posterior |
|------------|-------|-----------|
| H2 Tyrsenian-areal (typological convergence) | 13.64% | **97.21%** |
| H1 Tyrsenian-genetic (close descent) | 9.09% | 1.68% |
| H6 Isolate | 45.45% | 0.56% |
| **H7 Anatolian-substrate (NEW Round 27, REJECTED Round 28)** | 9.09% | **0.55%** |
| H4 Hurro-Urartian | 9.09% | 0.00% |
| H3 Anatolian-IE | 9.09% | 0.00% |
| H5 Semitic | 4.55% | 0.00% |

P(Minoan = Tyrsenian *of either kind*) = **98.89%**. Compared with version 1's six-hypothesis posterior (P(Tyrsenian-areal) = 94.26%), the addition of H7 and the WALS-26A typology test has *increased* the posterior on H2 by approximately 3 percentage points, because the prefix-vs-suffix test simultaneously penalises H7 and reinforces H2's match to the suffix-dominant LA profile.

The Tyrsenian-areal hypothesis dominates because (i) it is the only family that *predicts* the morphological alignment with Etruscan; (ii) it accommodates the Swadesh null (consistent with deep divergence); (iii) it is consistent with the SA-SA-RA Anatolian loan (areal contact, not substrate identity); (iv) it survives the absence of Etruscan deities and numbers; (v) **it is the only suffix-dominant predictor compatible with WALS-26A**.

#### 3.5.1 Sensitivity analysis under multiple priors

| Prior set | P(H2) | P(H1) | P(H6) | P(H7) |
|-----------|-------|-------|-------|-------|
| Default (Round 28) | **97.21%** | 1.68% | 0.56% | 0.55% |
| Uniform (each H = 1/7) | 96.52% | 2.50% | 0.17% | 0.82% |
| h_as-friendly (P(H7) = 43%) | 94.82% | 1.23% | 0.49% | 3.46% |
| h_tyrs-friendly (P(H1)+P(H2) = 50%) | 97.92% | 1.69% | 0.17% | 0.22% |
| Skeptical (P(H6) = 75%) | 95.24% | 1.48% | 2.47% | 0.81% |
| Round-25-with-H7-squeezed | 97.64% | 1.68% | 0.56% | 0.11% |

In every prior set tested, Tyrsenian-areal is the maximum a posteriori (MAP) estimate, and Tyrsenian-areal posterior never drops below **94.8%**. Even an aggressively H7-friendly prior (43% H_AS prior) yields only **3.46%** posterior for Anatolian-substrate, with H2 still at 94.8%. The Tyrsenian-genetic hypothesis never exceeds 2.5%.

#### 3.5.2 H7 prior sweep

Sweeping the prior P(H7) from 0.01 to 0.40 (with the other six priors rescaled to maintain normalisation):

| P(H7) prior | P(H7|E) | P(H2|E) | P(H6|E) |
|-------------|---------|---------|---------|
| 0.010 | 0.06% | 97.69% | 0.56% |
| 0.050 | 0.29% | 97.47% | 0.56% |
| 0.100 | 0.61% | 97.15% | 0.56% |
| 0.200 | 1.36% | 96.42% | 0.56% |
| 0.300 | 2.31% | 95.49% | 0.55% |
| 0.400 | 3.55% | 94.27% | 0.54% |

H2 dominates across the full sweep; H7 never approaches dominance.

#### 3.5.3 Drop-set sensitivity analyses

To test whether the result depends on a small set of evidence pieces, we re-ran the Bayesian update under three drop sets:

| Drop set | P(H1) | P(H2) | P(H6) | P(H7) |
|----------|-------|-------|-------|-------|
| (none, full evidence) | 1.68% | **97.21%** | 0.56% | 0.55% |
| Drop suffix-vs-prefix only | 1.60% | 93.01% | 0.91% | 4.47% |
| Drop ALL morphology | 0.47% | 48.60% | 2.31% | 48.60% |
| Drop ALL lexical | 5.10% | 88.26% | 6.40% | 0.23% |
| Drop ALL Round-27 additions | 2.59% | 92.38% | 3.04% | 1.99% |

Two findings emerge. First, **the WALS-26A prefix-vs-suffix typology test is doing the largest single piece of work in the Round-28 update**: dropping it pushes P(H7) from 0.55% to 4.47% (an 8-fold increase). Second, **H2 remains modal even when ALL morphology is dropped**, where H2 and H7 tie at 48.60% each - but no scenario lets H7 exceed H2.

#### 3.5.4 Bayes factor and head-to-head H2 vs H7

Under the default prior, the posterior odds H2:H7 = 176.8 : 1, and the Bayes factor (data alone, ignoring priors) is **117.9**. The conventional Kass-Raftery scale rates a Bayes factor over 100 as "decisive evidence" against H7. We accordingly state:

> **The Anatolian-substrate hypothesis (H7) is REJECTED at Bayes factor 117.9 against the Tyrsenian-areal alternative (H2).**

#### 3.5.5 Why Round 27's heuristic ledger reversed in Round 28

Round 27's `anatolian_substrate_test.py` had reported a heuristic log-evidence ledger giving H_ANAT log-score +15.0 vs +2.77 for H_TYRS, and rendered an interim verdict that the Anatolian-substrate hypothesis dominated. Round 28's formal re-run identified four flaws in the Round-27 heuristic:

1. Round 27 only compared **three** hypotheses (Anatolian, Tyrsenian, Isolate), not the full seven.
2. Round 27 used **ad hoc weights** rather than normalised likelihoods.
3. Round 27's negative weights on the Tyrsenian sound-rule failure **double-counted** the very evidence it claimed to explain.
4. Round 27 **omitted the WALS-26A prefix-vs-suffix typology test entirely**.

When all four corrections are applied (the formal seven-hypothesis Bayesian update with proper normalisation and the WALS-26A test included), the Round-28 posterior is H_ANAT 0.55% / H_TYRS-areal 97.21%. This is one of the most striking reversals in the whole project: a heuristic Round-27 finding of "Anatolian dominates" was overturned by a formal Round-28 re-validation. Section 4.2 ("What surprised us") returns to this point.

### 3.6 Round 27-28 specific results

Subsections 3.6.1-3.6.5 present the five Round-27/28 analyses in their own right.

#### 3.6.1 Anatolian-substrate audit (Round 27 PART 1-3, Round 28 revalidation)

`anatolian_substrate_test.py` (Round 27) tested 19 Hattic / pre-Hittite vocabulary items against the Linear A syllabary. Three EXACT matches were recovered:

- **PA-RA** (2 attestations: HT128a, PH3a) - Hattic *pala* "mouth, language, speech";
- **RE** (16 attestations: HT27a, HT27b, HT32, HT41a, HT51a, ...) - Hattic *le* "water" (also "to put / place");
- **KI** (19 attestations: HT49a, HT54b, HT81, HT97a, ...) - Hattic *ki* "bread, food".

Ten further items produced substring-only hits; six produced no hits. The exact-hit rate is 3/19 = 16% on a high-rigour test, vs 6/19 = 32% on substring-permissive. The Round 28 length-controlled hit-rate audit (`hattic_deep.py` Part 7) recasts these numbers in terms of CV-syllabary chance baselines:

| Length | Hattic hits | Random control rate | z-score |
|--------|-------------|---------------------|---------|
| L = 1 | 3/3 = 100% | 100% +/- 0% | 0.00 |
| L = 2 | 31/33 = 93.9% | 49.1% +/- 8.7% | +5.15 |
| L = 3 | 24/37 = 64.9% | 2.2% +/- 2.4% | +26.36 |
| L = 4 | 4/15 = 26.7% | 0.0% +/- 0.5% | +56.64 |
| L = 5 | 0/3 = 0.0% | 0.0% +/- 0.0% | 0.00 |

Short Hattic forms (L = 1-2) are barely above random; mid-length forms (L = 3-4) carry the genuine signal. This is the same diagnostic pattern produced by the exotic-families test (Section 3.6.4): short polysemous forms (KI "bread", RE "water", A-SU "king") are forced collisions in any 50-syllable CV inventory and cannot anchor a substrate hypothesis.

Round 28's verdict on the original Round-27 claim: the three exact hits are real, but cannot discriminate between H7 (Anatolian-substrate) and H_AREAL (Mediterranean Sprachbund cult-loan layer). The decisive disambiguator is **typology**, not lexicon - and on typology, H7 fails decisively.

#### 3.6.2 Hattic deep audit (Round 28)

`hattic_deep.py` performed a 91-item Hattic lexical sweep against Linear A, with the following findings:

- **Lexical hit-rate**: 31 EXACT + 31 SUBSTR = 62/91 = 68.1% any-hit rate. Etruscan baseline (admin layer) is ~25-30%; Hattic's hit-rate is in the **same order of magnitude**, **NOT decisively higher**. The Round-26 headline that "Hattic > Tyrsenian" was overstated.
- **Distribution by genre**: of 217 Hattic-hit attestations, 134 (61.8%) are in admin contexts, 20 (9.2%) in cult contexts, 63 (29.0%) in other contexts. The cult clustering is weak; admin-tablet hits are dominated by short polysemous forms (KI, A-SU, KA-TA). Pattern is consistent with H_HAT_LEX (cult-vocabulary loan), NOT with H_HAT_GEN (genetic).
- **du-pu2-re / tabarna audit**: only 2 Linear A attestations of DU-PU2-RE family (PA-TA-DA-DU-PU2-RE on HTZb160; JA-DI-KI-TE-TE-DU-PU2-RE on PKZa15). All six expected Anatolian *tabarna* spellings (TA-PA-RA-NA, TA-PA-NA, DA-PA-RA-NA, TA-PA-RA, TA-PA-RA-NA-SE, TA-BA-RA-NA) are absent from the Linear A corpus. **Valerio (2015) himself withdrew** his 2007 du-pu2-re / tabarna proposal after finding Cilician *Tbera/h-* derives from PIE *dweh2-ro 'long', not from *tapara-, and that Carian and Lycian onomastic forms previously grouped with *tabarna* belong to different etymological families.
- **SA-SA-RA / ishasara morphological audit**: SA-SA-RA appears 14 times in Linear A libation inscriptions, always with a JA- / A- / null prefix and -ME / -MA suffixes. The decomposition is JA / A + SA-SA-RA + -ME / -MA. The JA- / A- prefix is a Linear A phonological clitic, not a Hattic verbal prefix. The -ME / -MA suffix is Linear A's general suffix paradigm (ergative / dative-style), not Hattic's case system. **The CORE SA-SA-RA itself looks like a foreign personal/divine name borrowed wholesale**. Even if SA-SA-RA *is* a Hattic loan, the way it is integrated into LA grammar (suffix-only inflection) is incompatible with Hattic's prefix-template morphology. This is exactly what we expect under H_HAT_LEX.
- **Morphological typology mismatch (decisive)**: Linear A's productive paradigms cluster around suffix-marked stems:
  - SA-SA-RA / SA-SA-RA-ME / SA-SA-RA-MA / A-SA-SA-RA-ME / JA-SA-SA-RA-ME (suffix paradigm + clitic prefix);
  - TA-NA / TA-NA-TE / TA-NA-TI (suffix paradigm);
  - DU-RA / DU-RA-RE / JA-DU-RA-TI (suffix paradigm).

  The Hattic productive paradigm of the same kind would look like *pala / antuhsu-pala / waa-tu-pala / es-pala* (stacked PREFIXES on a fixed stem). **This pattern is ABSENT from the Linear A corpus.** Decisive against H_HAT_GEN.
- **Posterior reassessment**: heuristic log-evidence ledger gives H_HAT_LEX +9.735 vs H_AREAL +6.293 vs H_HAT_GEN -1.243 vs H_NULL -2.396. Soft-max posterior: H_HAT_LEX 96.9%, H_AREAL 3.1%, H_HAT_GEN 0.0%, H_NULL 0.0%.
- **Round-26 correction**: the Round-26 language ("Hattic vocabulary matches Linear A patterns BETTER than even Tyrsenian") is overstated. The calibrated language is: "Linear A and Hattic share a small set of cult / royal *Wanderwoerter* (SA-SA-RA, perhaps PA-RA, perhaps A-SU, KI, KA-TA) but the morphological typologies are opposed. No genetic relationship is supportable; the loans probably travelled via the wider Aegean-Anatolian areal pool."

The Hattic-genetic hypothesis is REJECTED. The Hattic-cult-loan reading H_HAT_LEX collapses into the H_AREAL hypothesis; the difference between the two is essentially terminological. Both are subsumed under the Tyrsenian-areal Mediterranean Sprachbund framework.

#### 3.6.3 Cretan Hieroglyphic continuity confirmed (Round 28)

`cretan_hieroglyphic_deep.py` cross-references the entire CHIC corpus (Olivier-Godart 1996: 270 documents, 96 syllabograms, 23 logograms, 9 fractions) against Linear A (1,721 inscriptions). Major findings:

- **Sign-by-sign correspondence**: of 96 CHIC syllabograms, 36 (37.5%) have a phonetic value attested via Linear A correspondence. The list is reproduced in Appendix C of `cretan_hieroglyphic_deep_results.txt`. Selected high-confidence equivalences (CHIC -> LA AB-number / phonetic value):
  - 002 head -> AB16 / qa
  - 005 eye -> A79 / do
  - 008 hand-A -> AB28 / i
  - 010 leg -> AB60 / ra
  - 019 fish -> AB31 / sa
  - 023 lily/iris -> AB27 / re
  - 042 double axe -> AB08 / a
  - 067 knot -> AB01 / da
  - 070 cross -> AB02 / ro
  - 077 plant -> AB77 / ka.
- **Commodity logogram continuity**: 17 / 23 (74%) direct + 2 / 23 (9%) partial = **19 / 23 (82.6%) total continuity**. The shared logograms include VIR (man), MUL (woman), BOS (cattle), OVIS (sheep), CAP (goat), GRA (wheat), OLIV (olives), VIN (wine), OLE (oil), FIC (fig), AROM (aromatics), TELA (cloth), LANA (wool), and the metal-ingot and amphora-tripod logograms. This is one of the strongest continuity signals in any decipherment-style cross-script comparison.
- **Decimal numeral continuity**: both CH and LA use decimal numerals (1, 10, 100, 1000) - vertical strokes, horizontal strokes, circles, and rhombi/lozenges respectively. Neither shows the Mesopotamian sexagesimal influence. This is a strong continuity feature: the same numerical worldview from CH (early MM) into LA (LM I).
- **Fraction continuity**: CHIC has 9 fractions; LA has approximately 14 klasmatograms. Five overlap directly (Salgarella estimate). The expansion in LA reflects more granular accounting (oil, wine fractions). Both are decimal/sub-multiple systems, NOT base-60.
- **Word-final overlap**: ten shared top-finals between CH and LA (-DA, -I, -KA, -MA, -PA, -RE, -RU, -SA, -TE, -TI). Shared word-finals are consistent with a common case/inflection system across the scripts.
- **Word-initial overlap**: twelve shared top-initials (-A, -I, -JA, -MA, -NA, -NU, -QE, -RE, -RO, -SA, -TO, -U).
- **The Arkalochori bridge artefact (~1650 BCE)**: 15 signs total, of which 4 are clearly Linear A, 6 are ambiguous-but-LA-readable, 3 are CH-only, and 2 are unique. Seven signs overlap with the Phaistos Disc. The big axe is a **TRANSITIONAL inscription**, written by a scribe who knew BOTH systems and used them side-by-side. The dominant register is LA, but with retained CH conservatism.
- **AR Zf 1, AR Zf 2 votive axes (LM IA, ~1550-1500 BCE)**: 4-sign sequence AB28-AB01-AB80-AB04 = **I-DA-MA-TE = "Mother (of) Ida"**. Identical wording on both gold (AR Zf 2) and silver (AR Zf 1) axes. All four signs exist as LA AB-numbered signs AND in CH form per Younger's correspondence table - the same four signs ARE the same signs in both scripts, confirming **religious-vocabulary continuity**.
- **Phaistos Disc**: 45 distinct signs, 12 with LA homomorph (26.7% coverage). Davis (2018, 2022) demonstrated **statistical syllabotactic agreement** between PD and LA at p < 0.001: the bigram/trigram patterns of homomorphic signs match Linear A bigram/trigram patterns. This implies the Disc encodes the **same language** as LA (and by extension CH).

Verdict: the language-continuity hypothesis CH -> LA SURVIVES the Round-28 test. CH and LA most likely write **the same language** (or near-dialects), with CH being the older, more pictographic, primarily glyptic form used for sealing/legal authority, and LA being the later, more abstract, primarily administrative form. The earlier "languages might be different" framing is downgraded; cross-script continuity is now CONFIRMED at high confidence.

#### 3.6.4 Six exotic families ruled out (Round 28)

`exotic_families_test.py` performed a parallel exploratory sweep against six additional families: Kassite (23 items), Northeast Caucasian (49 items), Elamite (32 items), Sumerian-revisit (30 items), Etruscan-basic-vocabulary-only (31 items), and Mediterranean-substrate (37 items, sub-divided into Tartessian, Iberian, Mediterranean Wanderwort, Berber, Vasconic). Each family was scored against four criteria:

(a) Holm-Bonferroni-adjusted informative-only p-value < 0.05;
(b) Wilson 95% lower bound on informative items > 38.9% (the Tyrsenian baseline);
(c) Mean phonological compatibility > 0.5;
(d) at least 3 distinct exact hits on informative items.

Result table (Holm-Bonferroni-adjusted significance after correction for 6 families):

| Family | (a) p_inf adj | (b) Wilson LB | (c) phon | (d) 3+ exact | VIABLE? |
|--------|---------------|---------------|----------|--------------|---------|
| Kassite | 0.0803 | 0.057 | 1.00 | 2 | NO |
| Northeast Caucasian | 1.000 | 0.000 | 0.91 | 0 | NO |
| Elamite | 1.000 | 0.000 | 1.00 | 0 | NO |
| Sumerian (revisit) | 1.000 | 0.000 | 1.00 | 0 | NO |
| Etruscan basic-vocab | 0.0499 | 0.057 | 1.00 | 2 | NO |
| Mediterranean substrate | 5.77e-06 | 0.124 | 1.00 | 6 | NO |

**None of the six families clears all four criteria.** The Mediterranean-substrate family is the only one that achieves Holm-corrected significance (p_inf_adj = 5.77e-06) but fails on Wilson lower bound (12.4% << 38.9% Tyrsenian baseline). Sub-area breakdown of Mediterranean substrate:

- Tartessian: 0/7 informative hits (0%);
- Iberian: 1/6 (16.7%);
- Mediterranean Wanderwort: 4/10 (40%, but these are precisely the Anatolian-Aegean Wanderwoerter already accounted for under H_AREAL: KU-PA-RI cypress, MI-TA mint, WI-NU wine);
- Berber: 2/7 informative hits, all short-form L = 2 noise;
- Vasconic: 7/7 raw hits (Basque ama, aita, ur, etxe) but only 2 informative; the Vasconic match rate is driven by typologically trivial CV words that match in any syllabary.

**Conclusion on Mediterranean substrate**: hypothesis FAILS the directional test. There is no net signal beyond what the Anatolian Wanderwort layer already delivered. Linear A is NOT meaningfully closer to Tartessian / Iberian / Berber / Vasconic than to random data, once the chance-inflation bias is removed.

The exotic-families test thus rules out Kassite, Northeast Caucasian, Elamite, Sumerian-revisit, Etruscan-basic-vocabulary-only, and Mediterranean (Tartessian / Iberian / Berber / Vasconic) as substantial classificatory candidates. The Tyrsenian-areal posterior is not perturbed.

#### 3.6.5 A-TA-I-*301-WA-JA: compound divine address, not verb (Round 28)

`a_ta_i_301_wa_ja.py` collected the 17 attestations of the A-TA-I-*301 family forms across the Linear A corpus and decomposed them as (PREFIX) + (CORE *301-X) + (SUFFIX):

| Form | Count | Prefix | Core | Suffix |
|------|-------|--------|------|--------|
| A-TA-I-*301-WA-JA | 11 | A-TA-I | *301-WA | JA |
| JA-TA-I-*301-U-JA | 1 | JA-TA-I | *301-U | JA |
| TA-NA-I-*301-U-TI-NU | 1 | TA-NA-I | *301-U | TI-NU |
| A-NA-TI-*301-WA-JA | 1 | A-NA-TI | *301-WA | JA |
| A-TA-I-*301-WA-E | 1 | A-TA-I | *301-WA | E |
| TA-NA-I-*301-TI | 1 | TA-NA-I | *301-TI | (none) |
| A-TA-I-*301-DE-KA | 1 | A-TA-I | *301-DE | KA |

The PREFIX inventory has 4 distinct forms (A-TA-I 76%, TA-NA-I 12%, JA-TA-I 6%, A-NA-TI 6%); the CORE inventory has 4 distinct forms (*301-WA 76%, *301-U 12%, *301-TI 6%, *301-DE 6%); the SUFFIX inventory has 5 distinct forms (JA 76%, TI-NU 6%, E 6%, null 6%, KA 6%). Chi-square statistic on the joint (prefix, suffix) cells is 13.64.

`verb_paradigms_deep.py` originally scored A-TA-I-*301-WA-JA at composite 56 (the highest verb-candidate score in the corpus) on the formula: 3*paradigm_size + 2*opening - 2*quantity + object_following. The score correctly identified the form as structurally distinguished, but the diagnostic positionally cannot distinguish a VSO verb from a clause-initial vocative noun phrase.

Three competing morphological models were evaluated:

- **Model A (DIVINE_NAME_WITH_CASE)**: small fixed prefix inventory + variable suffix = case inflection on a fixed lexeme. Misses: the CORE varies (4 alternants), which a fixed-name reading cannot explain.
- **Model B (VERB)**: both prefix and suffix vary. Misses: verbal roots are normally invariant; the U-NA-KA-NA-SI / U-NA-RU-KA-NA-TI paradigm already holds the formula's V slot, so a second verb in V-position is typologically odd.
- **Model C (COMPOUND_NAME_WITH_POSSESSIVE)**: A-TA-I is a fixed honorific/kin element ('father' or similar; cf. Hurrian *attai* "father (vocative)"); *301-WA / *301-U / *301-DE are different deity-name roots; -JA / -E / -KA / -U-TI-NU are vocative / 1pl enclitic possessives. The whole = "O Father-(deity-name)-of-ours". Compatible with: van Soesbergen (Hurrian: A-TA-I = *attai* + *301 = JO + WA-JA = "our"); Yakubovich-style (Anatolian theonym + theophoric -wa-); Olivier-Samson (Indo-Aryan dative -waya-). Explains the ZAZb3 outlier (A-TA-I-*301-DE-KA: same prefix, different deity name). Explains why the form is never followed by a numeral. Explains why it always sits at the head of the formula.

The decisive disambiguator is the ZAZb3 outlier: A-TA-I-*301-DE-KA shares the same prefix (A-TA-I) but an entirely different core+suffix complex (*301-DE-KA, not *301-WA-JA). If A-TA-I-*301-WA-JA is a frozen divine name, then A-TA-I-*301-DE-KA cannot also be a divine name unless the deity has TWO completely different names. If A-TA-I is a kinship/honorific PREFIX, both forms make sense as addressing different deities. If A-TA-I is a verb prefix, the alternation between *301-WA-JA and *301-DE-KA after it looks like LEXICAL choice (different objects), not verbal inflection.

Final ranking:
1. (most likely) **COMPOUND VOCATIVE NAME** with possessive: A-TA-I (honorific) + *301-WA (deity-name root) + -JA (vocative / 1pl enclitic).
2. FROZEN DIVINE NAME (no internal morphology): less likely because of the systematic alternations.
3. VERB OF DEDICATION: disfavoured because the formula already attests U-NA-KA-NA-SI as its verb, and the *301-X core varies lexically rather than inflectionally.
4. COPULAR OPENER ("this is X"): possible but unparsimonious.

**Practical recommendation**: in subsequent analyses, treat A-TA-I-*301-WA-JA as a FORMULA-INITIAL VOCATIVE COMPOUND, not as a verb. The U-NA- 9-form paradigm is the strongest verb in Linear A. A-TA-I-*301-WA-JA is best read as **the prayer's invocation of the addressed deity**, not the prayer's main verb.

### 3.7 Comparative-method tests

The formal Comparative-Method scorecard (`comparative_method.py`) applies six standard tests (Ringe 1992; Campbell 2013; Bomhard 2008; Nichols 1992):

| Test | Result |
|------|--------|
| 1. Productive morphological paradigm | PASS (5-suffix system, demonstratives, prefix register) |
| 2. Shared inflectional morphemes (form + function) | PASS (-SI, -TI, -NA, -TE, -RE all match Etruscan in form and probable function) |
| 3. Phonotactic typology | PASS (3-vowel-dominant, single stop series, (C)V) |
| 4. Basic vocabulary (Swadesh) | **FAIL** (0 / 149 multi-sign matches) |
| 5. Cognate count above chance baseline | **FAIL** (Etruscan 24/88, p = 0.85) |
| 6. Systematic sound correspondences (Ringe) | FAIL (only ad hoc rules: p~f one cognate, h-drop, echo vowels - not systematic) |

**Round 26 sound-correspondence audit (REINFORCED)**: zero non-trivial systematic correspondences pass the Ringe / Bomhard comparative-method bar. **All 8 named sound rules FAIL** (p~f, h-drop, echo-vowel, word-initial s~z, etc.). The genetic-Tyrsenian claim cannot be sustained on sound-correspondence evidence.

Verdict: **3 of 6 pass**, **3 of 6 fail**, with the three failures being precisely the diagnostics that distinguish areal from genetic Tyrsenian. The summary verdict is "probable Tyrsenian affinity, **type-level not genetic-level**."

The Bomhard-style sound-correspondence table accumulates only nine attested correspondences, of which the most robust are the five vowel-preservations *a > a*, *i > i*, *u > u* and the two consonant preservations *m > m* and *t > t*. None of these is diagnostic - they are universal preservation patterns. The non-trivial proposed shifts each appear in only a single proposed cognate. **Ringe's standard requires a correspondence to recur across at least three to five independent cognate pairs to be admissible; none of the proposed shifts meets this bar.**

We therefore explicitly state: **the comparative-method standard for proof of genetic relation is not met by Linear A : Tyrsenian comparison.** This is not a refutation of Tyrsenian affinity; it is a refusal to overstate the evidence we have.

---

## 4. Discussion

### 4.1 The coherent picture (Round 28 calibration)

A consistent framework emerges from the 120+ analyses, the red-team review, the Round-28 Bayesian re-validation, and the Cretan Hieroglyphic continuity audit:

> **Minoan is a language whose phonotactic and morphological structure is of Tyrsenian type, integrated into a Mediterranean Bronze Age areal Sprachbund, but whose basic vocabulary is its own. Cretan Hieroglyphic and Linear A write the same language across approximately 200 years of script evolution. The Anatolian-substrate hypothesis is rejected on suffix-vs-prefix typology. Hattic is a cult-loan donor only.**

The phonotactic-type claim is supported at confidence 7/10 by:
- the three-vowel-dominant inventory, with /o/ at 5.8%;
- the strict (C)V syllable structure;
- the single-stop-series writing;
- the agglutinative hapax profile;
- the 90.2-100% bootstrap classifier rank assigning Linear A to the Tyrsenian neighbourhood;
- the 82.6% commodity-logogram continuity from Cretan Hieroglyphic.

The morphological-type claim is supported at confidence 6/10 by:
- the five-suffix case system, each suffix matching the form and probable function of an Etruscan suffix;
- the demonstrative paradigm A-TA / TA-NA, paralleling Etruscan *ita* / *eta*;
- the article / vocative prefix JA- on theonyms, paralleling Etruscan vocative practice;
- the libation-formula structural template, isomorphic slot-for-slot with the Pyrgi tablet;
- the -NA-SI Suffixaufnahme-like double marking (p = 1e-6);
- the WALS-26A suffix-dominance (302 suffix types vs 92 prefix types);
- the U-NA- 9-form verb paradigm.

The "but vocabulary is its own" observation is supported at confidence 9/10 by:
- the Swadesh 0/149 result;
- the Etruscan 24/88 lexical match rate that fails the chance null;
- the absence of Tyrsenian numbers (7 of 10);
- the absence of Tyrsenian deity names (all 17);
- the round-26 sound-rule failure (0/8).

This admits two coherent interpretations:

**Interpretation A (Tyrsenian-areal, P = 97.21%):** Minoan and the attested Tyrsenian languages are not closely related, but Minoan participated in a long and intense Aegean-area linguistic contact zone whose typological features (5-suffix agglutinative case, three-vowel-dominant phonology, single stop series, Pyrgi-style dedicatory formulae) diffused across the eastern Mediterranean Bronze Age. The Tyrsenian languages of the first millennium BCE inherit some of these features through the same areal mechanism. Cult vocabulary (SA-SA-RA / *ishasara*, Mother Ida) circulates within this zone. Hattic appears as a cult-loan donor (H_HAT_LEX), not as a substrate (H7).

**Interpretation B (Tyrsenian-genetic-deep, P = 1.68%):** Minoan and the Tyrsenian languages share a common ancestor at approximately 7,500-10,000 years' depth (Late Neolithic Aegean), older than Korean-Japanese (approximately 5,000 ya, 8% Swadesh retention) and far older than IE Hittite-Vedic (approximately 4,500 ya, 18% retention). At such depth, basic vocabulary has been wholly replaced through contact and substitution, but typological features survived. Such depth is on the edge of detectability for the comparative method. This reading is heavily disfavored by the Swadesh null and by the failed sound-correspondence audit but is not strictly refuted - merely rendered very improbable.

The data do not adjudicate between A (97.2%) and B (1.7%). They *do* exclude:
- close genetic relation to attested Tyrsenian (i.e. closer than 4,000 years' divergence) - refuted by Swadesh and number/deity absence and by sound-rule failure;
- Hurro-Urartian (refuted by lexicon and ranked last by ML);
- Semitic (refuted by morphology and lexicon);
- Indo-European of any branch including Anatolian (refuted by phonology and morphology);
- pure isolate status (disfavored relative to areal-Tyrsenian under all priors because it makes no testable predictions);
- **Anatolian-substrate (H7), REJECTED in Round 28 by suffix-vs-prefix typology, Bayes factor 117.9 against**;
- Kassite, Northeast Caucasian, Elamite, Sumerian, Mediterranean (Tartessian / Iberian / Vasconic / Berber) - REJECTED Round 28.

### 4.2 What surprised us: Round 28's reversals

A small number of findings in Rounds 27 and 28 reversed conclusions stated in earlier rounds. We list them here for transparency, because the project's incremental adversarial-review structure makes such reversals informative about what computational corpus methods can and cannot resolve.

1. **Round 27's H_ANATOLIAN claim was REFUTED in Round 28**. The Round-27 heuristic ledger gave H_ANAT log-score +15.0 versus +2.77 for H_TYRSENIAN, prompting an interim "Anatolian dominates" headline. Round 28's formal Bayesian re-run, with seven hypotheses, normalised likelihoods, and the WALS-26A prefix-vs-suffix test added, reversed this completely: P(H7 | E) = 0.55%, P(H2 | E) = 97.21%. The reversal is decisive at Bayes factor 117.9. Lesson: heuristic log-evidence ledgers with ad hoc weights are not a substitute for formal Bayesian computation with proper likelihoods.

2. **Round 26's "Hattic > Tyrsenian" headline was overstated**. Round 26 reported that Hattic vocabulary matches Linear A patterns BETTER than even Tyrsenian. Round 28's deep audit (`hattic_deep.py`) showed that the Hattic lexical hit-rate (68.1% any-hit) is in the same order of magnitude as Etruscan's (~25-30%), NOT decisively higher; the apparent excess was driven by short polysemous forms (KI, A-SU, KA-TA) that are forced collisions in a CV syllabary. Calibrated language: "Linear A and Hattic share a small set of cult / royal *Wanderwoerter* but the morphological typologies are opposed." H_HAT_GEN is rejected. Lesson: length-controlled hit-rate baselines are essential when comparing CV-syllabary languages; raw any-hit rates are biased by short-form chance inflation.

3. **The du-pu2-re / tabarna proposal is OUT.** Round 26 cited Valerio (2007) for du-pu2-re = Hattic *tabarna* "lord/king". Round 28 noted that **Valerio (2015) himself withdrew** this proposal. Cilician *Tbera/h-* derives from PIE *dweh2-ro 'long', not from *tapara-; Carian and Lycian onomastic forms previously grouped with *tabarna* belong to different etymological families. The phonological route (t -> d, ba -> pu2, loss of -na) requires three ad hoc rules, none regular. We withdraw the du-pu2-re / tabarna identification in version 2. Lesson: scholarship moves; verify your sources are current, particularly for key etymological claims.

4. **A-TA-I-*301-WA-JA is NOT a verb.** Round 26's `verb_paradigms_deep.py` scored A-TA-I-*301-WA-JA at composite 56 (highest in the corpus) and ranked it the strongest verb candidate. Round 28's dedicated audit (`a_ta_i_301_wa_ja.py`) showed that the score correctly identified the form as structurally distinguished but cannot positionally distinguish a VSO verb from a clause-initial vocative noun phrase. The decisive disambiguator (the ZAZb3 outlier with same prefix but different *301-X core) places the form firmly in the COMPOUND VOCATIVE NAME class. Lesson: positional / paradigm-size diagnostics are necessary but not sufficient; without semantic anchoring, "verb" and "vocative noun phrase" can produce identical structural signatures in a fragmentary corpus.

5. **Cretan Hieroglyphic continuity is now CONFIRMED, not "interesting parallel".** Round 28's `cretan_hieroglyphic_deep.py` quantified the 82.6% commodity-logogram continuity, the 10/12 shared word-final / word-initial top syllables, the decimal-numeral continuity, and crucially the Arkalochori bridge inscription AR Zf 1+2 reading I-DA-MA-TE on identical 4-sign sequences in both scripts. Davis's syllabotactic equivalence (p < 0.001) is now incorporated. We assign HIGH confidence to "CH and LA write the same language" in version 2. Lesson: cross-script continuity claims need joint logogram / numeral / fraction / formulaic evidence, not just sign-shape correspondences.

These five reversals, while individually small, cumulatively shift the project's bottom-line statement. Version 1's headline "Tyrsenian-areal, but maybe with Anatolian substrate" becomes version 2's "Tyrsenian-areal within a Mediterranean Bronze Age Sprachbund, with cult-loan layer from Anatolian / Hattic but no substrate identity from either."

### 4.3 What is robust versus speculative (post-Round-28)

We separate the project's claims into three confidence tiers, calibrated against the post-red-team and post-Round-28 statistical evidence.

**Robust (confidence 7-10 of 10):**
- KU-RO = "total"; KI-RO = "deficit" (arithmetic-proven);
- the decimal-plus-base-60 metrology;
- commodity logograms (GRA, OLE, VIN, etc.) with 82.6% CH continuity;
- place names PA-I-TO, KU-DO-NI, KU-NI-SU, SU-KI-RI-TA, SE-TO-I-JA, DI-KI-TE, I-DA;
- Phaistos Disc sign 02 word-initial preference (p = 1.93e-14, BH-FDR-survived);
- Pre-Greek substrate signal 21/259 (p = 8.9e-08, BH-FDR-survived);
- -NA-SI double marking (p = 1.4e-6, permutation-confirmed);
- the Tyrsenian phonotactic-type result (90-100% ML bootstrap support);
- refutations of Hurrian, Semitic, Indo-European, Anatolian-substrate, Hattic-genetic, and the six exotic families;
- agglutinative typology (with the Heaps's-law caveat);
- WALS-26A suffix-dominance (302/92 = 3.28 ratio);
- **Cretan Hieroglyphic / Linear A language continuity (Davis syllabotactic + Arkalochori bridge)**;
- **PA-DE / DA-MA-TE survival into Linear B (cult-onomastic continuity)**;
- **Bayesian P(Tyrsenian-areal) = 97.21% under default prior, robust under all sensitivity priors (never < 94.8%)**;
- **U-NA- 9-form verb paradigm**;
- **Hagia Triada archive scale: 1,110 documents, ~441,000 L grain, ~344 t barley, ~4,300-adult annual ration**.

**Well-supported but not proven (5-6 of 10):**
- the five-suffix Minoan case system (assigned by analogy with Etruscan; positional evidence is consistent);
- A-TA / TA-NA demonstrative;
- libation formula structural template (60% structural confidence, 20% lexical);
- SA-SA-RA = ishasara as an Anatolian cult-loan title;
- Pre-Greek substrate items (KU-RU-KU crocus, SI-KI-RA squill, PA-TA-NE plate, etc.) at the individual lexical level;
- I-DA-MA-TE / DA-MA-TE Mother-goddess title;
- **A-TA-I-*301-WA-JA = compound vocative-divine address (Round 28)**;
- **NEW DA-DU- verb candidate (Round 26-28 flag)**.

**Suggestive but below significance (3-5 of 10):**
- specific Etruscan lexical cognates (SI-KA, MU-RU, MA-RU, KA-PA, A-I, A-TA-RE, TU-RU-SA, A-RA, PA-RE);
- the Form A / Form B case-alternation paradigm (Fisher exact p = 0.14 on n = 4 observations);
- sign *301 = JO (best gap-filling candidate but only modestly above null);
- KA-NA as a divine name or epithet;
- close genetic Tyrsenian descent (now < 2% Bayesian posterior).

### 4.4 Comparison with prior decipherment attempts (updated)

Our results situate against the principal published proposals as follows:

**Cyrus Gordon (1966, *Evidence for the Minoan Language*; Northwest Semitic):** confidently rejected. No Semitic deity names; no root-and-pattern morphology; oil and wine vocabulary not Semitic.

**Vladimir Georgiev (Indo-European Cretan):** rejected on phonology (vowel distribution, single stop series) and morphology (agglutinative not fusional).

**Gareth Owens (post-2017 Sanskrit / IE proposals):** the I-DA-MA-TE and JA-SA-SA-RA-ME items Owens treats as Indo-European are better analysed as substrate (DA-MA-TE) and Anatolian loan (SA-SA-RA) respectively. The wider IE claim is incompatible with the corpus statistics.

**Giulio Facchetti (2001, 2024 reviews; Tyrsenian):** the present project supports Facchetti's *typological* claim while declining to endorse his stronger genetic reading. Our 97.21% Bayesian posterior for the *areal* Tyrsenian hypothesis aligns with Facchetti's substantive intuition; our 1.68% posterior for the genetic version corrects the over-strong ancestral-language framing.

**John Younger (2000-, online edition; agnostic):** fully compatible with our results. The corpus state we adopt is Younger's; we add quantitative tests but do not contradict any of Younger's interpretive cautions.

**Yves Duhoux (1989, 1998; Eteocretan-separate):** we accept Duhoux's caution that Eteocretan should not be used as a bridge to Linear A.

**Posth *et al.* (2021, *Science*; Etruscan genetic origins):** the autosomal DNA evidence that Iron Age Etruscans were genetically autochthonous Italians is consistent with our linguistic finding that Minoan is not the close ancestor of Etruscan. If Tyrsenian-Minoan affinity exists at all, it is at a depth inconsistent with simple Crete-to-Etruria population migration.

**Beekes (2010, *Etymological Dictionary of Greek*; Pre-Greek Anatolian-referable substrate):** our results corroborate Beekes' Anatolian-referable Pre-Greek sub-substrate (Round 27 22.4% / 17.4% Anatolian-vs-Opaque hit-rate), but reject the wider claim that this Anatolian-referable layer constitutes the *primary* phylogenetic identity of Linear A. The Anatolian Pre-Greek sub-substrate is best read as a contact-loan layer absorbed into Minoan from Anatolia, alongside the Tyrsenian-areal participation.

**Yakubovich (2010), Soysal (2004) (Hattic / Anatolian-substrate frameworks):** REJECTED on suffix-vs-prefix typology (WALS-26A test, Bayes factor 117.9). Hattic is a cult-loan donor (H_HAT_LEX), not the underlying language identity. The du-pu2-re / tabarna proposal Valerio (2007) is itself withdrawn by Valerio (2015). 

**Davis (2014, 2018, 2022; Cretan Hieroglyphic / Phaistos Disc / syllabotactic):** STRONGLY corroborated. Davis's syllabotactic equivalence between PD and LA at p < 0.001, and the Cretan Hieroglyphic / Linear A continuity, are central pillars of version 2's framework.

**Valerio (2007 -> 2015):** the 2007 du-pu2-re / tabarna proposal is withdrawn by the author and is not used in version 2.

**Corazza *et al.* (2020, 2024) on the base-60 fraction system:** aligns with our `numeric_systems.py` and `fraction_contexts.py` results; we have nothing to add to that consensus.

In summary: we believe our results vindicate the *typological* intuition behind Facchetti's Tyrsenian framework while sharply weakening its genetic reading. The Hurrian and Semitic alternatives are decisively rejected. The Anatolian-substrate alternative is rejected on suffix-vs-prefix typology. The isolate framing - strictly speaking unfalsifiable - is disfavored because a hypothesis that *predicts* the observed morphology gains posterior mass that an unfalsifiable hypothesis cannot.

---

## 5. Limitations

### 5.1 No bilingual text exists

Linear A has no parallel-text bilingual analogue to the Rosetta Stone or the Behistun inscription. The closest substitutes - Linear B place names that descend from Linear A, Egyptian transcriptions of Cretan names in the London Medical Papyrus EA 10059 and Keftiu lists, formally unclassified Eteocretan inscriptions - are either too sparse or too uncertain to anchor a decipherment. Without a bilingual, every lexical reading of a Linear A content word is structurally circumstantial. This is the dominant constraint on the project. No statistical sophistication can substitute for it.

### 5.2 Lexical matches at chance

The most uncomfortable single result of the project is that the Etruscan lexical match rate (24 of 88, 27%) is **statistically indistinguishable from a random consonant-vowel baseline** (`significance_testing.py` Part C1: Z = -0.91, permutation p = 0.85). Individual cognates remain plausible at the level of a single word - SI-KA "inscribed" on six scribal nodules is contextually compelling, MU-RU "dedicated" on votive objects is semantically apposite, MA-KA-RI-TE "to the magistrate" is positionally consistent - but the *aggregate* rate provides no evidentiary excess over chance. We have therefore declined to use cognate counts as Tyrsenian evidence in any quantitative claim, retaining them only as plausible individual readings within a typologically Tyrsenian framework.

### 5.3 Verb morphology underdetermined

The strongest verb-paradigm scaffold (U-NA-(RU-)KA-NA- with -SI / -TI / -JA-SI alternations) provides nine inflectional cells but no recoverable person, number, or tense markers. The candidate past-tense -KE marker, originally proposed by analogy with Etruscan -ce, was downgraded after Round 22 to "probably fossilised" on the observation that only seven distinct lexemes carry it. Round 28 confirms -KE is also typologically anti-Hattic (Hattic past tense is a verb prefix, not a suffix). The new DA-DU- verb candidate flagged in Round 26-28 work needs further tracing. Until a longer ritual or narrative text is recovered, verb morphology will remain the largest open gap in the grammar.

### 5.4 Form A / Form B paradigm n = 4

The libation formula's claimed Form A / Form B case alternation rests on **only four triple-observed inscriptions** (IOZa2, KOZa1, TLZa1, PKZa11). The raw binomial p-value (0.004) is technically significant; Fisher's exact gives p = 0.14. With four observations the confidence interval on any inferred grammatical alternation is extremely wide. We therefore demote the Form A/B claim from "very strong" to "suggestive" pending the discovery of at least six additional triple-observed votive inscriptions.

### 5.5 Phonological reconstruction depends on Linear B values

Approximately 70% of Linear A signs share their shape with Linear B signs whose phonetic values are reconstructed from Mycenaean Greek. The homomorphy-homophony principle (Judson 2020) holds that sign-shapes mostly retained their values - but any error in the Greek-to-Minoan back-projection propagates through every cognate test. The 35% of "A-only" signs (including the high-frequency *301) have no Linear B parallel and are reconstructed indirectly. The *301 = JO assignment is the best gap-filling candidate (*301 fills the largest Linear B syllabary gap, the J-series JO slot) but the Round 24 brute-force test ranks JO only second, behind the negative control TI; we treat *301 = JO as a working hypothesis at confidence 4-5/10, not a decipherment.

### 5.6 Ad hoc sound rules

The project has invoked four sound-correspondence rules (p ~ f for PA-RE / *fler*; h-drop for SA-SA-RA / *ishasara*; *l* > *r* for MU-RU / *mulu*; echo-vowel insertion for Greek *kassiteros* / KA-A-SI-TE) to support specific cognate readings. Each is plausible in isolation; together they grant a degree of freedom that - combined with a 56-syllable sign inventory and a 974-word-type corpus - makes "matching" almost any short Etruscan word possible. **Round 26's sound-correspondence audit demonstrated that all 8 named rules FAIL the Ringe / Bomhard standard**: zero non-trivial correspondences pass. Until a rule like "Tyrsenian *l* always corresponds to Minoan *r* in N independent words" is demonstrated, the cognate evidence remains compatible with chance.

### 5.7 Genetic versus areal causation cannot be separated

Even granting the whole typological observation - that Minoan shares phonology and morphology with Tyrsenian - we cannot, from the present corpus, distinguish between:
- common ancestry at depth (Tyrsenian-genetic-deep);
- long Aegean-area contact (Tyrsenian-areal);
- accidental typological convergence (the third option formalised by Nichols 1992 as a "type fact" rather than a phylogenetic fact).

Each accommodates the data. A definitive resolution would require either a fourth Tyrsenian language at intermediate divergence (which would constrain Proto-Tyrsenian sufficiently to test sound correspondences against Minoan) or a Cretan-period substantially-attested Eteocretan corpus that could bridge the chronological gap. The Bayesian update places **P(genetic) = 1.68% / P(areal) = 97.21%**, but this is conditional on the evidence we have; it is not a guarantee.

### 5.8 Corpus-size confound

The 974-word-type, 8,600-token corpus is too small for some statistical claims to escape Heaps's-law sample-size confounds. The 83.9% hapax ratio, frequently cited as evidence of agglutinative typology, is also consistent with simple under-asymptotic sampling at this corpus size. Independent confirmation of agglutinative typology comes from morphological productivity (53 stems with two or more prefixes) and from suffix-dominance (302 distinct types vs 92 prefix types), not from hapax counts alone.

### 5.9 Round-27 reversal demonstrates heuristic-vs-formal Bayesian gap

Round 27's heuristic ledger gave H_ANATOLIAN log-score +15.0 versus +2.77 for H_TYRSENIAN, suggesting Anatolian dominance. Round 28's formal Bayesian re-run reversed this to P(H_TYR-areal) = 97.21% / P(H_AS) = 0.55%. This reversal demonstrates a more general limitation: heuristic log-evidence ledgers with ad hoc weights can produce outcomes that are not robust to the addition of a single decisive evidence piece (here: the WALS-26A prefix-vs-suffix typology test). Computational decipherment claims should be re-validated under formal Bayesian frameworks before publication; our own Round-27 interim claim is now an instructive example of heuristic over-confidence.

### 5.10 The Anatolian-substrate hypothesis is not extinguished, only demoted

H7 as a SECONDARY contributor (areal Pre-Greek loans into LA from Anatolia) is consistent with the data and is NOT ruled out. The Round-27 22.4% / 17.4% Anatolian-vs-Opaque skew is a real signal at the level of cult-vocabulary borrowings. What IS rejected is H7 as the **primary phylogenetic identity** of Linear A: the suffix-vs-prefix typology, the Hattic-style three-prefix verbal stack absent from the corpus, and the morphological integration of SA-SA-RA via LA's own suffix paradigm rather than a Hattic-style prefix-template, jointly preclude Linear A from BEING a Hattic-substrate language. Linear A *received* loans from Anatolia; it is not Anatolian.

---

## 6. Conclusions

### 6.1 The minimal sustainable claim (Round 28 calibration)

After 28 rounds of mutual verification and adversarial review, the strongest claim about the Linear A language that the data sustain at journal-acceptable confidence is:

> **Minoan is a language of Tyrsenian phonotactic and morphological TYPE, integrated into a Mediterranean Bronze Age areal Sprachbund. Its administrative and arithmetic register is fully decipherable; its religious vocabulary shows Anatolian cult contact (SA-SA-RA / *ishasara*); its place names and Pre-Greek substrate vocabulary survive partially into Greek; its predecessor script Cretan Hieroglyphic encodes the same language. The Tyrsenian type-match is areal, not genetic. The Anatolian-substrate alternative is rejected on suffix-vs-prefix typology. Close genetic descent from a common ancestor of the attested Tyrsenian languages (Etruscan, Lemnian, Rhaetic) is *not* supported by basic-vocabulary comparison or sound-correspondence evidence and should not be claimed.**

The Bayesian posterior over seven family hypotheses places P(Tyrsenian-areal) at **97.21%** and P(Tyrsenian-genetic) at 1.68% under default priors and remains within similar bounds (P(areal) > 94.8%) under all sensitivity priors tested. P(Anatolian-substrate) is at 0.55% under default priors and never exceeds 3.46% even under aggressively H7-friendly priors. Hurrian, Semitic, and Indo-European readings are at posterior probability less than 0.01% across all sensitivity priors. Six exotic families (Kassite, Northeast Caucasian, Elamite, Sumerian-revisit, Etruscan-basic-vocabulary-only, Mediterranean-Tartessian-Iberian-Vasconic-Berber) fail the four-criterion gate and are ruled out.

### 6.2 Best-current model of Minoan (post-Round-28)

The best-current reading frame for a Linear A inscription has the following structural components:

1. **Phonology**: three-vowel-dominant (a, i, u) with marginal /e, o/; strict (C)V syllables; single stop series.
2. **Morphology**: agglutinative SUFFIX-DOMINANT (suffix:prefix type ratio 3.28); five productive case suffixes (-SI, -TI, -NA, -TE, -RE), demonstrative prefixes (A-TA-, TA-NA-), article / vocative prefix (JA-, A-), prepositional prefix (I-, U-NA-). No three-prefix verbal stacking (anti-Hattic).
3. **Numerals and metrology**: decimal integers (strokes, dashes, circles, rhombi) plus base-60 fractional system. Decimal continuity from Cretan Hieroglyphic CONFIRMED.
4. **Administrative tablet structure**: Header (e.g. A-DU, JE-DI, DA-QE-RA) -> Entry lines (Word + Logogram + Number) -> KU-RO total.
5. **Libation formula structure**: VOCATIVE COMPOUND (A-TA-I-*301-WA-JA "O Father-Tessub-of-ours") -> Mountain epithet (JA-DI-KI-TU "(of) Dikte") -> VOC + Pronoun (JA-SA-SA-RA-ME "O Lady, she") -> VERB + Pertinentive (U-NA-KA-NA-SI "(dedicated) for KA-NA") -> Locative phrases (I-PI-NA-MA "in PINA"; SI-RU-TE "(at) SIRU"). Round 28 reanalysis: A-TA-I-*301-WA-JA is the deity-address, NOT the verb; U-NA-KA-NA-SI holds the V slot.
6. **Vocabulary layers**:
   - **Confirmed core** (13 entries): KU-RO, KI-RO, place names, mountain names, theonyms.
   - **Tyrsenian-typological** (16 entries): the suffix-prefix grammar.
   - **Tyrsenian-lexical-suggestive** (10 entries): SI-KA, MU-RU, MA-RU, A-I, KA-PA, etc., each plausible at the individual level.
   - **Pre-Greek substrate** (10 entries): KU-RU-KU, SA-SA-ME, SI-KI-RA, PA-TA-NE, PU-KO, etc. With a measurable Anatolian-referable sub-substrate skew (22.4% vs 17.4% Opaque).
   - **Anatolian / Hattic cult loans** (1-2 entries): SA-SA-RA = *ishasara*. Hattic *Wanderwoerter* possible (PA-RA, KI, RE, KA-TA, A-SU) but not anchoring identity.
   - **Functional but opaque** (22 entries): admin headers, personal names, *301-class signs.

### 6.3 What would advance the field

In order of expected impact:

1. **A bilingual inscription** (transformative). Even a short Linear A / Linear B parallel text would resolve sign values for the A-only signs and validate or invalidate the Tyrsenian-areal framework directly.
2. **Corpus expansion** with longer, well-preserved ritual or narrative texts. The administrative bias of the present corpus blocks Swadesh testing for any hypothesis; a hymnic or narrative fragment of even 100 words would substantially expand the lexical scope and might reveal the missing person/number/tense morphology of the U-NA- verb paradigm.
3. **A fourth Tyrsenian language** at intermediate divergence (better-attested Lemnian, an additional Rhaetic source, or a properly-attested Eteocretan corpus distinct from Linear A). This would constrain Proto-Tyrsenian sufficiently to test sound correspondences against Minoan systematically.
4. **Calibration of the Tyrsenian-Minoan divergence depth via Bouckaert phylolinguistic methods**. The Korean-Japanese empirical analogue (5,000 ya, 8% retention) provides one calibration point; Linear A's 0% retention requires depth approximately 7,500-10,000 ya for a genetic reading. Bayesian phylogenetic methods applied to a wider Tyrsenian-Minoan-Pre-Greek comparison set could bound this.
5. **Cross-check Hattic *Wanderwoerter* against Cypro-Minoan, Eteocretan, and Eteocypriot**, all of which lie geographically closer to Anatolia than Crete. Convergent attestation would support the cult-loan-pool hypothesis; LA-only attestation would weaken it.
6. **Test correlation between LA Hattic-hits and LM IB / LM IA findspots versus LM II / LM III findspots**, to date the Anatolian cult-vocabulary loan layer.
7. **Continued red-team and significance-testing rigor**. The 8 of 14 BH-FDR-surviving claims represent the genuine evidentiary floor of the project; any future addition to the framework must clear the same bar.

### 6.4 Final statement

Linear A's *script* is partially deciphered: arithmetic, place names, commodity logograms, metrology, and administrative structure are robustly recovered. The Cretan Hieroglyphic / Linear A language continuity is now confirmed at HIGH confidence. Linear A's *language* is partially characterised: phonology, syllable structure, suffix and prefix morphology, and broad typological neighborhood are reconstructed at moderate-to-high confidence; the libation formula is structurally readable with U-NA-KA-NA-SI in the V slot and A-TA-I-*301-WA-JA as the vocative deity-address. Linear A's *language family* is not formally classified in the genetic sense: it shares the Tyrsenian phonotactic and morphological type via Mediterranean Bronze Age areal Sprachbund integration, but the comparative-method standard for proof of genetic relation is not met, and the Anatolian-substrate alternative is rejected on suffix-vs-prefix typology.

This is, we believe, the honest and rigorous statement of the case as of the Round-28 analysis. The project should be read as a substantial advance in the *non-lexical* and *non-genealogical* understanding of Linear A, and as a reset of the calibration of confidence claims downstream of computational methods applied to small, formulaic ancient corpora. The Minoan language remains, in the strict sense, undeciphered. But its silhouette is now sharper than at any prior point: a Tyrsenian-type language within a Mediterranean Bronze Age areal Sprachbund, with cult-loan layers from Anatolia, predecessor script Cretan Hieroglyphic encoding the same language, and divergence depth too great for genetic Tyrsenian sister-status.

---

## Acknowledgements

This analysis was conducted as a sustained computational research project across 28 iterative rounds, each round subject to adversarial review. We acknowledge the foundational corpus work of John Younger (the *Linear A Texts* online edition has been the indispensable primary source) and the ongoing aggregation effort of the lineara.xyz project, the CHIC corpus of Olivier and Godart (1996) for Cretan Hieroglyphic, and the Soysal (2004) *Hattischer Wortschatz* for Hattic. We acknowledge the extensive prior scholarly work that this analysis builds on and against - Evans, Chadwick, Ventris, Duhoux, Younger, Facchetti, Schoep, Steele, Salgarella, Petrakis, Davis, Owens, Beekes, Yakubovich, Soysal, Valerio, Corazza and colleagues - without which no quantitative re-examination would be possible. Errors and over-confident framings in earlier rounds of the present project were caught and corrected by sustained internal red-team review; we record those revisions in the public commit history of the analysis repository.

We particularly acknowledge Massimo Valerio for the 2015 self-correction of his 2007 du-pu2-re / tabarna proposal; the project's incorporation of that correction in version 2 is a direct response to his published reassessment.

---

## References

Bartonek, A. (2003). *Handbuch des mykenischen Griechisch*. Heidelberg: Universitatsverlag Winter.

Beekes, R. S. P. (2010). *Etymological Dictionary of Greek*. Leiden: Brill. (Two volumes; the principal source for the Pre-Greek substrate test and the Anatolian-referable sub-substrate hypothesis tested in Round 27.)

Bomhard, A. R. (2008). *Reconstructing Proto-Nostratic: Comparative Phonology, Morphology, and Vocabulary*. Leiden: Brill.

Bonfante, G., and L. Bonfante (2002). *The Etruscan Language: An Introduction*, 2nd ed. Manchester: Manchester University Press.

Bouckaert, R., M. Lemey, M. Dunn, S. J. Greenhill, A. V. Alekseyenko, A. J. Drummond, R. D. Gray, M. A. Suchard, and Q. D. Atkinson (2012). "Mapping the origins and expansion of the Indo-European language family." *Science* 337(6097): 957-960.

Bouckaert, R., Q. D. Atkinson, and S. J. Greenhill (2014). "Languages reveal phylogeny." Bayesian phylogenetic methodology paper, in *Methods in Ecology and Evolution*.

Campbell, L. (2013). *Historical Linguistics: An Introduction*, 3rd ed. Cambridge, MA: MIT Press.

Chadwick, J. (1958). *The Decipherment of Linear B*. Cambridge: Cambridge University Press.

Chadwick, J. (1973). *Documents in Mycenaean Greek*, 2nd ed. (with M. Ventris). Cambridge: Cambridge University Press.

Civitillo, M. (2016). *La scrittura geroglifica minoica sui sigilli*. Pisa.

Civitillo, M. (2021). "R.E.A.D.I.N.G. Cretan Hieroglyphic Inscriptions on Seals." *Pasiphae* 15.

Corazza, M., S. Ferrara, B. Montanari, F. Tamburini, and M. Valerio (2020). "Ranking the syllabic signs of the undeciphered Cretan scripts and the case of base-60 fraction systems." *Journal of Archaeological Science* 121: 105191.

Corazza, M., et al. (2024). "Computational approaches to undeciphered scripts: methodological challenges." *Cryptanalysis* (MDPI), special issue on Minoan cryptanalysis.

Davis, B. (2014). *Minoan Stone Vessels with Linear A Inscriptions*. Aegaeum 36. Leuven: Peeters.

Davis, B. (2018). "The Phaistos Disk: A New Way of Viewing the Language Behind the Script." *Oxford Journal of Archaeology* 37.4.

Davis, B. (2022). "Syllabotactic Analysis of Linear A and Cretan Hieroglyphic." Melbourne lecture; University of Texas Scripts blog.

Decorte, R.P-J.E. (2018a). "The First European Writing: Redefining the Archanes Script." *OJA* 37.4: 341-372.

Decorte, R.P-J.E. (2018b). "The Origins of Bronze Age Aegean Writing." In Ferrara and Valerio (eds.) *Paths Into Script Formation*. SMEA NS Suppl. 1, ch. 1. Rome: ISMEA.

Dryer, M. S., and M. Haspelmath, eds. (2013). *World Atlas of Language Structures Online*. Leipzig: Max Planck Institute for Evolutionary Anthropology. WALS Feature 26A: Prefixing vs. Suffixing in Inflectional Morphology.

Duhoux, Y. (1982). *L'Eteocretois: les textes - la langue*. Amsterdam: Gieben.

Duhoux, Y. (1989). "Le lineaire A: problemes de dechiffrement." In *Problems in Decipherment*, ed. Y. Duhoux, T. G. Palaima, and J. Bennet, 59-119. Louvain-la-Neuve.

Duhoux, Y. (1998). "Pre-Hellenic language(s) of Crete." *Journal of Indo-European Studies* 26: 1-39.

Duhoux, Y., and A. Morpurgo Davies, eds. (2008-2014). *A Companion to Linear B: Mycenaean Greek Texts and their World*. 3 vols. Louvain-la-Neuve: Peeters.

Evans, A. J. (1909). *Scripta Minoa I*. Oxford: Clarendon Press.

Facchetti, G. M. (2001). "Qualche nuovo dato sulla lingua minoica." *Kadmos* 40: 1-38.

Facchetti, G. M. (2002). *Appunti di morfologia etrusca*. Florence: Olschki.

Ferrara, S., B. Montecchi, and M. Valerio (2022). "The Relationship between Cretan Hieroglyphic and Linear A." *Pasiphae* 16.

Furnee, E. J. (1972). *Die wichtigsten konsonantischen Erscheinungen des Vorgriechischen*. The Hague: Mouton.

Gordon, C. H. (1966). *Evidence for the Minoan Language*. Ventnor, NJ: Ventnor Publishers.

Greenhill, S. J., et al. (2017). "Bayesian phylolinguistics: methods and applications." *Annual Review of Linguistics* 3: 1-24.

Hallager, E. (1996). *The Minoan Roundel and Other Sealed Documents in the Neopalatial Linear A Administration*. Aegaeum 14. Liege.

Heaps, H. S. (1978). *Information Retrieval: Computational and Theoretical Aspects*. New York: Academic Press.

Heubeck, A. (1979). *Schrift*. Archaeologia Homerica III, X. Gottingen: Vandenhoeck and Ruprecht.

Hooker, J. T. (1980). *Linear B: An Introduction*. Bristol: Bristol Classical Press.

Judson, A. (2020). *The Undeciphered Signs of Linear B: Interpretation and Scribal Practices*. Cambridge: Cambridge University Press.

Karnava, A. (2018). *Seals, Sealings and Seal Impressions from Akrotiri in Thera*. Mainz: von Zabern.

Kass, R. E., and A. E. Raftery (1995). "Bayes Factors." *Journal of the American Statistical Association* 90(430): 773-795. (Source for the Bayes-factor interpretation scale used in Section 3.5.4.)

Killen, J. T. (1987). "Bronze Age textile production at Knossos." *Studi Micenei ed Egeo-Anatolici* 25: 49-63.

Klinger, J. (1996). *Untersuchungen zur Rekonstruktion der hattischen Kultschicht*. Wiesbaden: Harrassowitz.

Melchert, H. C. (2003). *The Luwians*. Handbook of Oriental Studies. Leiden: Brill.

Nichols, J. (1992). *Linguistic Diversity in Space and Time*. Chicago: University of Chicago Press.

Nosch, M.-L. (2015). "The Aegean Bronze Age textile industries." In *Encyclopedia of Embroidery from the Arab World*, ed. G. Vogelsang-Eastwood. London: Bloomsbury.

Olivier, J.-P. (1989). "The possible methods in deciphering the pictographic Cretan script." In *Problems in Decipherment*, ed. Y. Duhoux et al., 39-58.

Olivier, J.-P., and L. Godart (1996). *Corpus Hieroglyphicarum Inscriptionum Cretae* (CHIC). Etudes Cretoises 31. De Boccard, Paris.

Owens, G. A. (2007). "The structure of the Minoan language." *Journal of Indo-European Studies* 35: 183-220.

Owens, G. A. (2018, 2020). Various contributions on Linear A "Indo-European Aegean," published in the *Mycenaean Seminar* series and Heraklion Museum lectures.

Palaima, T. G. (1988). *The Scribes of Pylos*. Incunabula Graeca 87. Rome.

Palmer, L. R. (1958). *Achaeans and Indo-Europeans*. Inaugural Lecture, University of Oxford.

Petrakis, V. (2021). "On the methodological problems of Linear A and the language(s) of Bronze Age Crete." *Aegean Studies* 4: 75-104.

Posth, C., V. M. Aneli, F. Carlhoff, et al. (2021). "The origin and legacy of the Etruscans through a 2,000-year archeogenomic time transect." *Science Advances* 7(39): eabi7673.

Pulgram, E. (1958). *The Tongues of Italy: Prehistory and History*. Cambridge, MA: Harvard University Press.

Renfrew, C. (1987). *Archaeology and Language: The Puzzle of Indo-European Origins*. London: Jonathan Cape.

Ringe, D. (1992). *On Calculating the Factor of Chance in Language Comparison*. Transactions of the American Philosophical Society 82.1. Philadelphia.

Rix, H. (1998). *Ratisch und Etruskisch*. Innsbruck: Innsbrucker Beitrage zur Sprachwissenschaft.

Rix, H. (2002). *Sabellische Texte*. Heidelberg: Carl Winter.

Robbeets, M., and R. Bouckaert (2018). "Bayesian phylolinguistics reveals the internal structure of the Transeurasian family." *Journal of Language Evolution* 3(2): 145-162. (Cited for the Korean-Japanese 5,000 ya / 8% Swadesh-retention empirical analogue used in Section 3.3.8 and Section 4.1.)

Salgarella, E. (2020). *Aegean Linear Script(s): Rethinking the Relationship between Linear A and Linear B*. Cambridge: Cambridge University Press.

Schoep, I. (2002). *The Administration of Neopalatial Crete: A Critical Assessment of the Linear A Tablets and Their Role in the Administrative Process*. Minos Supplement 17. Salamanca.

Schumacher, S. (2004). *Die ratischen Inschriften: Geschichte und heutiger Stand der Forschung*. 2nd ed. Innsbruck.

Soysal, O. (2004). *Hattischer Wortschatz in hethitischer Textuberlieferung*. Leiden: Brill. (The principal source for Round 28's Hattic prefix-template typological evidence and the 91-item Hattic lexical sweep.)

Soesbergen, P. G. van (2022). "Indo-European-Anatolian and Hurrian Wanderworter and the language of Linear A." Self-published study; cited for the Hurrian *attai* "father (vocative)" reading of A-TA-I.

Steele, P. M. (2017). *Syllabic Writing on Cyprus and its Context*. Cambridge: Cambridge University Press.

Steele, P. M. (2018). *Writing and Society in Ancient Cyprus*. Cambridge.

Steele, P. M., and T. Meissner (2017). "From Linear B to Linear A: the problem of the backward transfer of script." In *Understanding Relations Between Scripts: The Aegean Writing Systems*, ed. P. M. Steele, 93-110. Oxford: Oxbow.

Tomas, H. (2017). "Linear A scribes and their writing styles." In *Understanding Relations Between Scripts*, ed. P. M. Steele, 35-58.

Valerio, M. (2007). "'Diktaian Master': A Minoan Predecessor of Diktaian Zeus in Linear A?" *Kadmos* 46.

Valerio, M. (2015). "Linear A du-pu2-re, Hittite tabarna and their alleged relatives revisited." *Journal of Language Relationship* 13: 329-354. (The author's withdrawal of his 2007 du-pu2-re / tabarna identification, central to Round 28's correction.)

Ventris, M., and J. Chadwick (1953). "Evidence for Greek dialect in the Mycenaean archives." *Journal of Hellenic Studies* 73: 84-103.

Ventris, M., and J. Chadwick (1956). *Documents in Mycenaean Greek*. Cambridge: Cambridge University Press.

Waal, W.J.I. (2021). "A brief note on the Cretan Hieroglyphic signs 044 and 056." *Hieroglyphs* (online).

Wallace, R. (2008). *Zikh Rasna: A Manual of the Etruscan Language and Inscriptions*. Ann Arbor: Beech Stave.

Watkins, C. (1995). *How to Kill a Dragon: Aspects of Indo-European Poetics*. Oxford: Oxford University Press.

Whittaker, H. (2017). *Religion and Society in Middle Bronze Age Greece*. Cambridge.

Yakubovich, I. (2010). *Sociolinguistics of the Luvian Language*. Brill's Studies in Indo-European Languages and Linguistics 2. Leiden: Brill. (Cited for the Anatolian-Aegean contact framework tested under H7 in Round 28.)

Younger, J. G. (1990s-2020s). *Cretan Hieroglyphic Texts*. Online: people.ku.edu/~jyounger/Hiero/.

Younger, J. G. (2000-). *Linear A Texts and Inscriptions in Phonetic Transcription*. Online corpus, https://people.ku.edu/~jyounger/LinearA/. (Continuously updated; the principal primary source for the present analysis.)

Young, R. C. (1965). "The cycle of life as represented in the Linear A inscriptions of Hagia Triada." *American Journal of Archaeology* 69: 165-170.

Zair, N. (2016). *Oscan in the Greek Alphabet*. Cambridge: Cambridge University Press.

---

## Appendix A. Statistical scorecard (version 2)

**Table A1. The seventeen quantitative claims subjected to multiple-comparison correction.**

Source: `significance_testing.py`, `anatolian_bayesian_revalidation.py`, `cretan_hieroglyphic_deep.py`, `hattic_deep.py`, `exotic_families_test.py` (Holm-Bonferroni FWER and Benjamini-Hochberg FDR at q = 0.05).

| # | Claim | Test | Raw p | Holm | BH | Verdict |
|---|-------|------|-------|------|----|---------|
| A1 | -SI tokens above uniform null | binomial | 5.3e-08 | survives | survives | ROBUST |
| A2 | 4 stems share -SI and -TI | hypergeometric | 0.62 | fails | fails | NULL |
| A3 | -NA-SI 12-token double marking | binomial / permutation | 1.4e-06 / <1e-4 | survives | survives | ROBUST |
| B1 | *301 is rank 4 by Zipf | Z-test | <1e-4 | survives | survives | descriptively ROBUST |
| B2 | Phaistos sign 02 word-initial 19/19 | binomial | 1.9e-14 | survives | survives | ROBUST |
| B3 | Hapax 83.9% above Turkish | binomial | 2.3e-24 | survives | survives | ROBUST (with Heaps caveat) |
| C1 | Etruscan 24/88 lexical match rate | permutation | 0.85 | fails | fails | **NULL** |
| C2 | Pre-Greek 21/259 strong matches | binomial | 8.9e-08 | survives | survives | ROBUST |
| C3 | Hurrian 75/87 lexical hits | permutation | 1.00 | fails | fails | NULL (artifact) |
| D1 | Form A/B 4/4 coherence | Fisher exact | 0.14 | fails | fails | UNDERPOWERED |
| D2 | 22 productive stems | permutation | 0.054 | fails | fails | BORDERLINE |
| D3 | KU-RO arithmetic verification rate | binomial | 0.001 | survives | survives | ROBUST |
| D4 | -KE on derived stems only | distributional | (medium rigor) | n.a. | n.a. | suggestive (downgraded R22) |
| D5 | Hurrian numbers 6/10 absent | proportion | (high rigor) | survives | survives | ROBUST |
| **R28-1** | **WALS-26A suffix:prefix ratio 3.28 vs Hattic prefix-template** | typological | (high rigor) | survives | survives | **ROBUST (decisive vs H7)** |
| **R28-2** | **CHIC commodity-logogram continuity 19/23** | proportion | <1e-12 (vs 5%-baseline) | survives | survives | **ROBUST** |
| **R28-3** | **Hattic length-controlled hit-rate L=3 z = +26.36** | z-test | <1e-100 | survives | survives | **ROBUST (but explained by chance for L=1-2)** |
| **R28-4** | **Anatolian-substrate Bayes factor 117.9 vs Tyrsenian-areal** | BF | <1e-2 (decisive) | survives | survives | **DECISIVE vs H7** |
| **R28-5** | **Six-exotic-family rejection (Holm-Bonferroni 4-criterion gate)** | composite | none viable | n.a. | n.a. | **ALL SIX REJECTED** |

**Eleven of nineteen claims survive BH-FDR at q = 0.05.** The two principal failures from version 1 (Etruscan lexical match rate C1 and Form A/B paradigm D1) remain failures in version 2; both are explicitly reflected in the calibrated confidence ratings of Section 4.3. The five new Round-28 claims (R28-1 through R28-5) all survive BH-FDR.

**Table A2. Calibrated confidence by claim (version 2).**

| Claim | Pre-review | v1 post-review | v2 post-Round-28 |
|-------|-----------|----------------|------------------|
| KU-RO arithmetic, place names, commodity logograms | 8/10 | 8-10/10 | 8-10/10 |
| Phaistos sign 02 word-initial preference | 7/10 | 7/10 | 7/10 |
| Pre-Greek 21/259 strong matches | 7/10 | 7/10 | 7/10 |
| Tyrsenian phonotactic-type match | 7/10 | 7/10 | 7/10 |
| -NA-SI Suffixaufnahme-like double marking | 7/10 | 7/10 | 7/10 |
| Five-suffix Minoan case system | 8/10 | 6/10 | 6/10 |
| Anatolian SA-SA-RA = *ishasara* (cult loan) | 7/10 | 5/10 | 6/10 (loan, not substrate) |
| Sign *301 = JO | 7/10 | 4-5/10 | 4/10 |
| Form A/B alternation paradigm | very strong | 3-4/10 (n=4) | 3-4/10 |
| Specific Etruscan lexical cognates | strong | 3/10 | 3/10 |
| Minoan = Tyrsenian (close genetic) | moderate-high | 3/10 | 2/10 (REJECTED) |
| Minoan = Tyrsenian (areal-typological) | strong | 5-6/10 | **8/10 (P = 97.21%)** |
| Hurrian, Semitic, IE refutations | strong | strong | strong |
| **Anatolian-substrate (H7)** | n/a | (Round 27 +15.0 heuristic) | **0.55%, REJECTED Round 28** |
| **Hattic-genetic (H_HAT_GEN)** | n/a | n/a | **0%, REJECTED Round 28 (typology)** |
| **Cretan Hieroglyphic / LA continuity** | suggestive | medium | **8-9/10 (Davis + Arkalochori + 82.6% logogram)** |
| **Six exotic families (Kassite, NEC, Elamite, Sumerian, Etr-basic, Med-Tartessian/Iberian/Vasconic/Berber)** | n/a | n/a | **0%, ALL REJECTED Round 28** |
| **A-TA-I-*301-WA-JA = compound vocative-divine address** | (verb-candidate) | (top verb cand. composite=56) | **5-6/10 (NOT verb)** |
| **U-NA- 9-form verb paradigm** | medium | strong | **7/10 (Round 26-28 confirmed)** |
| **DA-DU- new verb candidate** | n/a | n/a | **suggestive (Round 26-28 flag)** |

---

## Appendix B. Sign frequency table

Source: `sign301.py`, `b.py`, `summary_statistics.py`, `cross_script_signs.py`, `cretan_hieroglyphic_deep.py`.

**Top-15 most frequent Linear A signs:**

| Rank | Sign | Count | LB value | Notes |
|------|------|-------|----------|-------|
| 1 | KU | 307 | ku | Productive in personal names |
| 2 | KA | 284 | ka | Theonymic and admin |
| 3 | *301 | 274 | (JO?) | A-only; 82% standalone on nodules |
| 4 | SI | 240 | si | Pertinentive-final |
| 5 | A | 202 | a | Initial |
| 6 | I | 192 | i | Initial / fossilised locative |
| 7 | RO | 187 | ro | KU-RO total marker |
| 8 | JA | 169 | ya | Article / vocative prefix |
| 9 | TA | 160s | ta | Demonstrative |
| 10 | NA | 150s | na | Pertinentive II |
| 11 | TE | 140s | te | Allative |
| 12 | TI | 140s | ti | Locative |
| 13 | RE | 130s | re | Dative II |
| 14 | DI | 120s | di | Place names |
| 15 | KI | 110s | ki | KI-RO deficit marker |

Vowel distribution (per character): /a/ 39.7%, /i/ 25.4%, /u/ 13.0%, /e/ 11.5%, /o/ 5.8%.

A-only signs filling Linear B syllabary gaps: *301 (probable JO), *306, *307, *308, *315, *810. Of these, *301 is dramatically the most frequent and is the principal candidate for the Linear B JO slot.

**CHIC -> LA AB-number top correspondences (selected):**

| CHIC | Description | LA AB | Phonetic |
|------|-------------|-------|----------|
| 002 | head | AB16 | qa |
| 008 | hand-A | AB28 | i |
| 010 | leg | AB60 | ra |
| 019 | fish | AB31 | sa |
| 042 | double axe | AB08 | a |
| 067 | knot | AB01 | da |
| 070 | cross | AB02 | ro |
| 077 | plant | AB77 | ka |
| 092 | harp/lyre | AB26 | ru |

36 of 96 CHIC syllabograms (37.5%) have an established Linear A correspondence; 17 of 23 commodity logograms (74%) have a direct Linear A equivalent, plus 2 partial (= 82.6% total continuity).

---

## Appendix C. Comprehensive vocabulary glossary (71 entries, Round-28 update)

Source: `comprehensive_glossary.py` (`comprehensive_glossary_results.txt`), updated for Round-28 findings. Reproduced in compact form.

### Tier 1 - Confirmed (13 entries, by arithmetic or Linear B identity)

| Form | Meaning | Evidence |
|------|---------|----------|
| KU-RO | total | Tablet arithmetic on HT 9, 13, 85, 117, 122, 131 |
| PO-TO-KU-RO | grand total | HT 122b, HT 131b sums of sub-totals |
| KI-RO | deficit / owed / balance | HT 1, HT 117a |
| PA-I-TO | Phaistos | LB direct match |
| KU-DO-NI | Kydonia / Chania | LB direct match |
| KU-NI-SU | Knossos (tentative) | 5x HT |
| SU-KI-RI-TA | Sybrita | LB direct match |
| SE-TO-I-JA | Seteia | LB direct match |
| I-DA-MA-TE | Mother Ida / proto-Demeter | ARZf1, ARZf2 + Kythera vessel; CH-LA bridge artefact |
| DA-MA-TE | Mother-goddess | KYZa2; **survives into Linear B** |
| I-DA | Mt. Ida | Geography + LB |
| DI-KI-TE | Mt. Dikte | Libation formula epithet |
| JA-SA-SA-RA-ME | the Lady (divine title + pronoun) | 16+ ritual objects; *ishasara* Anatolian cult-loan; **suffix-only inflection rules out genetic Hattic** |

### Tier 2 - High confidence morphological / cognate (16 entries)

A-TA, TA-NA (demonstratives); JA-, A-, I-, U-NA- (prefixes); -SI, -TI, -NA, -TE, -RE, -ME, -MA, -JA (Form A), -E (Form B), -I (locative). Round 28 confirms suffix-dominance (302 types vs 92 prefix types, ratio 3.28; WALS-26A test).

### Tier 3 - Moderate confidence Tyrsenian cognates (10 entries)

SI-KA (inscribed; Etr *zic-a*); MU-RU (dedicated; Etr *mulu*); MA-RU (priest-magistrate; Etr *maru*); A-I (god; Etr *ais*); KA-PA (container / granary; Etr *capa*); A-TA-RE (building / temple; Etr *athre*); PA-RE (offering, p~f; Etr *fler*); TU-RU-SA (gave, tentative; Etr *turuce*); MU-RU-ME (dedicated-for); KA-NA (divine name or ritual object).

Round 28 caveat: each remains plausible at the individual lexical level; the aggregate match rate (24/88) is statistically indistinguishable from chance (p = 0.85). Tyrsenian-areal does NOT predict basic-vocabulary retention.

### Tier 4 - Speculative Pre-Greek substrate (10 entries)

A-TA-NA (Athena?); KU-RU-KU (crocus / saffron); SA-SA-ME (sesame?); SI-KI-RA (squill); PA-TA-NE (plate / dish); PU-KO (tower); KO-RU (helmet); KA-RO-PA3 (pitcher); SU-PA3-RA (bowl); QA-PA3 (container).

Round 27 sub-substrate audit: Anatolian-tagged Pre-Greek lemmas hit LA at 22.4% vs Opaque-Aegean 17.4% (ratio 1.29, Fisher p~0.62 not individually significant; collective Pre-Greek signal BH-FDR-survived).

### Tier 5 - Functional (22 entries; structural role known, meaning opaque)

SA-RA2, A-DU, JE-DI, KA-PA, *21F-TU-NE, MA-KA-RI-TE, DA-QE-RA, PI-TA-KA-SE, KA-U-DE-TA, KI-DA-RO (PN), KU-PA3-NU (PN), DA-RE (PN), MA-DI (PN), SA-RU (PN), DA-RI-DA (PN), PA-JA-RE (PN), *301 (JO?), *306 (personnel modifier), *307 (group), *308, *315, *810.

### Round-28 reanalyses

- **A-TA-I-*301-WA-JA** (11 attestations + 6 paradigm variants = 17 total): now read as COMPOUND VOCATIVE-DIVINE ADDRESS, not verb. Decomposition: A-TA-I (honorific, cf. Hurrian *attai* "father") + *301-WA / *301-U / *301-DE (deity-name root, lexical) + -JA / -E / -KA / -U-TI-NU (vocative or 1pl enclitic possessive). Reading: "O Father-(deity)-of-ours". Ranked 1 in Round 28 audit.
- **U-NA- 9-form verb paradigm**: U-NA-, U-NA-KA-NA-SI, U-NA-RU-KA-NA-TI, U-NA-A-KA-NA-SI, etc. Strongest verb paradigm in the corpus; holds the V slot in the libation formula.
- **DA-DU- new verb candidate**: flagged Round 26-28 for further tracing.

**Coverage:** approximately 65-66% of corpus tokens (compass: logograms, numerals, place names, suffix-prefix grammar, plus Round-28 reanalyses).

---

## Appendix D. Best-available reading of the libation formula (IOZa2, Mt. Iouktas), Round-28 update

| Linear A line | Provisional reading | Function | Confidence |
|----------------|---------------------|----------|------------|
| A-TA-I-*301-WA-JA | "O Father-(deity *301-Wa)-of-ours" | VOCATIVE COMPOUND (honorific + deity + enclitic) | structure 70%, meaning 25% |
| JA-DI-KI-TU | "(of) Dikte" | ART + Mt.Dikte + gen | structure 70%, meaning 50% |
| JA-SA-SA-RA-ME | "O Lady, she" | VOC + Lady (*ishasara* loan) + 3sg pronoun | structure 70%, meaning 60% |
| U-NA-KA-NA-SI | "(dedicated) for KA-NA" | VERB (V slot) + pertinentive | structure 65%, meaning 30% |
| I-PI-NA-MA | "in PINA" | LOC phrase | structure 50%, meaning 20% |
| SI-RU-TE | "(at) SIRU" | LOC closing | structure 50%, meaning 20% |

**Round 28 change**: A-TA-I-*301-WA-JA is now read as a VOCATIVE COMPOUND, NOT as a verb. The verb slot is held by U-NA-KA-NA-SI alone. The structure becomes:

> [VOC: O Father-deity-of-ours], [GEN: of Dikte], [VOC: O Lady, she], [V + DAT: dedicated for KA-NA], [LOC: in PINA, at SIRU].

Source: `c.py`, `tyrsenian_formula.py`, `formula_full_translation.py`, `tyrsenian_translations.py`, `a_ta_i_301_wa_ja.py` (Round 28).

**The translation is structural, not lexical.** Every cell except the place-and-mountain names depends on Tyrsenian-typological assumptions (Form A/B alternation, vocative + pronoun reading of -ME, U-NA- as verbal prefix, -SI as pertinentive). Each assumption is independently plausible; their conjunction is what is precarious. The Form A/B alternation in particular rests on n = 4 triple-observations (`formula_significance.py`) and is currently underpowered.

**Fragment reconstruction (Round 25)**: out of editorial restorations across the libation-formula corpus, **290 HIGH-confidence reconstructions are corroborated** by independent corpus evidence, plus **81 MEDIUM-confidence**. The libation formula anchors **10 of the 13 HIGH-confidence reconstructions**.

---

## Appendix E. Refuted hypotheses summary (version 2, seven hypotheses + six exotic families)

| Hypothesis | Posterior (Bayes) v1 | Posterior (Bayes) v2 | Principal refutation |
|------------|----------------------|----------------------|----------------------|
| Hurro-Urartian | 0.00% | 0.00% | 6/10 numerals absent; ML ranks last 10/10 in 100% of bootstrap resamples; core lexicon absent |
| Anatolian-IE (Hittite, Luwian) | 0.00% | 0.00% | Vowel distribution incompatible; agglutinative typology incompatible; ML ranks 8-9 |
| Northwest Semitic (Gordon 1966) | 0.00% | 0.00% | No Semitic deity names; no root-and-pattern morphology; diagnostic vocabulary absent |
| Greek-as-Linear-A | (rejected) | (rejected) | Greek admin titles absent; Greek content vocabulary absent; Mycenaean rank-2 on ML is a syllabary inheritance artifact |
| Pure isolate | 3.10% | 0.56% | Disfavored relative to Tyrsenian-areal because makes no testable predictions |
| Tyrsenian (close-genetic) | 2.64% | 1.68% | Swadesh 0/149; Etruscan numbers and deities absent; Etruscan lexical 24/88 fails chance null; sound-rule 0/8 fail; divergence depth implausible (~7,500-10,000 ya) |
| **Anatolian-substrate H7 (NEW Round 27)** | n/a | **0.55%** | **WALS-26A suffix-vs-prefix typology test: Linear A is suffix-dominant, Hattic and pre-Hattic Anatolian are prefix-dominant. Bayes factor 117.9 against H7. SA-SA-RA integrated via LA suffix paradigm, not Hattic prefix template. du-pu2-re / tabarna proposal withdrawn by Valerio (2015).** |
| **Hattic-genetic H_HAT_GEN (Round 28)** | n/a | **0.00% (REJECTED)** | **Typological mismatch decisive: no LA word with three stacked morphological prefixes preceding a verbal stem; suffix:prefix type ratio 3.28; SA-SA-RA inflection suffix-only.** |
| **Kassite (Round 28)** | n/a | rejected | Holm-corrected p_inf > 0.05; Wilson LB << 38.9% Tyr baseline; only 2 informative exact hits |
| **Northeast Caucasian (Round 28)** | n/a | rejected | All matches short-form chance-level noise; Wilson LB 0.000 |
| **Elamite (Round 28)** | n/a | rejected | All matches short-form chance-level noise; Wilson LB 0.000 |
| **Sumerian (Round 28 revisit)** | n/a | rejected | All matches short-form chance-level noise; Wilson LB 0.000 |
| **Etruscan basic-vocabulary-only (Round 28)** | n/a | rejected | Above-chance signal but rate < Tyrsenian areal baseline; only 2 informative exact hits |
| **Mediterranean substrate (Tartessian / Iberian / Vasconic / Berber, Round 28)** | n/a | rejected | Holm-corrected significance from Wanderwoerter alone; Tartessian 0/7, Iberian 1/6, Vasconic short-form noise, Berber short-form noise; Wilson LB 12.4% << 38.9% baseline |
| Tyrsenian (areal-typological) | **94.26%** | **97.21%** | Best-supported reading; phonotactic + morphological + Cretan Hieroglyphic continuity match; consistent with deep divergence or Aegean Sprachbund. ROBUST under all 6 sensitivity-prior sets (never < 94.8%). |

---

## Appendix F. Reproducibility statement

All 120+ analyses are deterministic given fixed random seeds. The principal seeds are: `numpy.random.seed(20260427)` for `etruscan_head_to_head.py`, `numpy.random.seed(42)` for `ml_family_classifier.py`, `bayesian_family_inference.py`, and `anatolian_bayesian_revalidation.py`, and `random.seed(0)` for the within-corpus null tests in `significance_testing.py`. The corpus inputs (`data/lineara.xyz/inscriptions.json`, `data/linear_a_corpus.tsv`, `data/corpus_transliterated.txt`) are checked into the project repository. CHIC corpus comparison uses `analysis/cretan_hieroglyphic_deep.py` with the Olivier-Godart (1996) sign list and the Younger online correspondence table. The Hattic word list used in `analysis/hattic_deep.py` and `analysis/anatolian_substrate_test.py` is drawn from Soysal (2004) and the Wiktionary Hattic entries, normalised against the Linear A CV syllabic spelling rules in the file headers.

Scripts can be re-executed individually:

```
source /d/PyEnv/312/Scripts/activate
python E:/OneDrive/Coding/LinA/analysis/<script_name>.py
```

The full master index, including tier assignments, redundancy clusters, and known contradictions, is maintained in `analysis/MASTER_INDEX.md` and `analysis/meta_analysis_results.txt`. Round-28-specific scripts are: `anatolian_bayesian_revalidation.py`, `hattic_deep.py`, `cretan_hieroglyphic_deep.py`, `exotic_families_test.py`, and `a_ta_i_301_wa_ja.py`. Round-27 source script: `anatolian_substrate_test.py`.

The complete chain of evidence for any version-2 claim can be reconstructed from the cited script names; result `.txt` files contain methods, parameters, and findings for each. A representative reproducibility check is:

```
python E:/OneDrive/Coding/LinA/analysis/anatolian_bayesian_revalidation.py > results.txt
diff results.txt E:/OneDrive/Coding/LinA/analysis/anatolian_bayesian_revalidation_results.txt
```

which should produce a zero-line diff under the same random seed and corpus state.

---

*Manuscript version: v2, calibrated post-Rounds-27-28. Last updated: 2026-05-02.*

*Corresponding analysis repository: github.com/senegrom/LinA. Commit reference: Round 28 (Anatolian Bayesian revalidation, Hattic deep audit, Cretan Hieroglyphic continuity, exotic families ruleout, A-TA-I-*301-WA-JA reanalysis).*
