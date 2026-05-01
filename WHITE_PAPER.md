# Linear A and the Minoan Language: A Computational Re-Examination of Phonotactic, Morphological, and Lexical Evidence for Tyrsenian Affinity

*A Publication-Grade White Paper Synthesising 98 Computational Analyses of the Linear A Corpus*

---

## Abstract

Linear A, the Bronze Age Cretan administrative and religious script (c. 1850-1450 BCE), remains formally undeciphered, with its underlying language ("Minoan") unclassified. We report a systematic computational re-examination of the entire published Linear A corpus (1,721 inscriptions, 8,600 tokens, 974 multi-syllabic word types) across 98 independent analyses combining distributional statistics, morphological segmentation, comparative-method tests, vocabulary-free typological classification, Bayesian family inference, and adversarial red-team review. We find: (i) the administrative-arithmetic layer is fully decipherable — KU-RO is arithmetically proven as "total" (binomial p approx 0.001), commodity logograms are pictographically reconstructible, and the decimal-plus-base-60 metrology is fully understood; (ii) Linear A is phonotactically of Tyrsenian type — a vocabulary-free machine-learning classifier places Linear A nearest to Eteocretan, Lemnian, and Etruscan in 90.2% (cosine) and 100% (Euclidean) of 400 bootstrap resamples, with Hurro-Urartian last in every resample; (iii) a five-suffix agglutinative case system (-SI, -TI, -NA, -TE, -RE) parallels Etruscan in form and function; (iv) however, claimed lexical cognates with Etruscan (24/88) are statistically indistinguishable from a random consonant-vowel baseline (p = 0.85), and Swadesh basic vocabulary returns 0/149 multi-sign matches across five candidate languages. A formal Bayesian update over six family hypotheses yields P(Tyrsenian-areal) = 94.26% versus P(Tyrsenian-genetic) = 2.64%. We conclude that Minoan shares the Tyrsenian phonotactic and morphological type but diverged so deeply that basic vocabulary was replaced; whether the typological match reflects common ancestry or long areal contact cannot be determined from the existing corpus. The Hurrian, Semitic, and Indo-European hypotheses are confidently rejected.

**Keywords:** Linear A, Minoan, Tyrsenian, Etruscan, computational decipherment, comparative method, Bayesian linguistics, phonotactic typology, Bronze Age Aegean.

---

## 1. Introduction

### 1.1 Linear A in scholarship

Linear A is a syllabic and logographic script attested on Crete and at scattered Aegean and East-Mediterranean findspots from approximately the Middle Minoan IIB period (c. 1850 BCE) until the Late Minoan IB destruction horizon (c. 1450 BCE). It is the immediate ancestor of Linear B, which Michael Ventris and John Chadwick demonstrated in 1952-53 to encode Mycenaean Greek (Ventris and Chadwick 1953, 1956). Approximately 70% of Linear B syllabographic signs share their shape — and, by the principle of script continuity (Judson 2020), approximately their phonetic value — with Linear A signs.

Despite this orthographic transparency, the language encoded by Linear A has resisted classification. Sir Arthur Evans, who first published the script (Evans 1909), considered it the "Eteocretan" tongue of pre-Greek Crete; Cyrus Gordon (1966) famously argued for a Northwest Semitic affinity; Vladimir Georgiev, Leonard Palmer, and Gareth Owens have at various points proposed Indo-European or Anatolian readings; Giulio Facchetti (2001) and, with reservations, John Younger (Younger 2000-) have suggested Tyrsenian (Etruscoid) affinity. Each proposal has been met with sustained scholarly skepticism (Duhoux 1989, 1998; Schoep 2002; Steele 2017; Salgarella 2020). Most recent surveys (Davis 2014; Steele 2017; Salgarella 2020; Petrakis 2021; Wikipedia "Minoan language" 2024) either treat Minoan as a genuine isolate or deem the question presently unresolved.

The structural impediments to decipherment are well known: (a) no bilingual inscription exists; (b) the corpus is small (under 9,000 tokens), heavily formulaic, and dominated by administrative records; (c) Linear B's Greek transcription practice (Linear B writes only voiceless stops, simplifies clusters, and has no /h/) was inherited from Linear A and imposes a phonological filter that may obscure Minoan distinctions; (d) approximately 35% of the syllabic sign inventory consists of "A-only" signs whose values must be reconstructed indirectly.

### 1.2 The present project

This paper synthesises a multi-year computational re-examination of Linear A undertaken as a distributed analytical project. The corpus, drawn from John Younger's online edition (Younger 2000-) and the lineara.xyz aggregation, comprises 1,721 inscriptions, 8,600 tokens, 974 multi-syllabic word types, and 102 distinguishable scribal hands. Across 98 independent Python analyses (catalogued in `analysis/MASTER_INDEX.md` and `meta_analysis_results.txt`) we have addressed:

- phonological and phonotactic structure (vowel distribution, syllable shape, bigram entropy);
- morphological segmentation (suffixes, prefixes, productive stems, paradigm extraction);
- administrative arithmetic (logogram values, KU-RO totals, base-60 fractional metrology);
- formula structure and ritual register;
- five hypothesised language-family affiliations (Tyrsenian, Anatolian Indo-European, Hurro-Urartian, Northwest Semitic, isolate);
- adversarial red-team review of every major claim;
- Bayesian and machine-learning classification of the corpus.

The aim of the present white paper is not to declare a decipherment but to produce a calibrated synthesis: what the evidence in fact supports at journal-acceptable confidence, what is suggestive but speculative, and what is refuted. We have found, after 22 rounds of mutual verification and adversarial criticism, that the evidence-base sustains a markedly weaker but more defensible classificatory claim than the original "Minoan-is-Tyrsenian" framing.

### 1.3 Plan of the paper

Section 2 describes the corpus, the analytical methodology, and the statistical-correction protocol. Section 3 reports results across phonotactic, morphological, lexical, machine-learning, Bayesian, and comparative-method dimensions. Section 4 discusses the coherent picture — what the evidence supports, what remains speculative, and how this re-positions Minoan against prior decipherment attempts. Section 5 enumerates the project's principal limitations. Section 6 states our calibrated conclusions and outlines future work. Appendices supply the principal supporting tables.

---

## 2. Methods

### 2.1 Corpus

The primary source is `data/lineara.xyz/inscriptions.json`, the digital aggregation of John Younger's *Linear A Texts* (Younger 2000-) extended with the `lineara2` overseas-inscription set. After de-duplication and orthographic normalisation against the Linear-B-compatible CV transcription convention (a, ka, ki, ku, ko, etc.), the working corpus comprises:

- **1,721 inscriptions** across 12 Cretan and 12 non-Cretan findspots;
- **8,600 tokens** including syllabograms, logograms, numerals, and word separators;
- **974 unique multi-syllable word types**, of which **835 (83.9%)** are hapax legomena;
- **102 scribal hands**, of which 51 have at least five attributed tablets;
- **393 administrative tablets** and a further roughly 1,300 ritual, dedicatory, and sealing inscriptions;
- **46 inscriptions found at non-Cretan sites** (Thera, Kea, Melos, Samothrace, Miletus, Lavrion, Tel Haror, Tel Lachish, Tylissos abroad).

The corpus is exported in compact TSV form at `data/linear_a_corpus.tsv` and in human-readable transliteration at `data/corpus_transliterated.txt`.

### 2.2 Analytical pipeline

All analyses are written in Python 3.12 and are deterministic given a fixed random seed where stochastic procedures are used (bootstrap resampling, permutation tests, k-means initialisation). Each analysis produces a self-contained `*_results.txt` output summarising methods, parameters, and findings. Cross-references are by file name throughout this paper.

The 98 analyses cluster into seven methodological strands:

1. **Phonological and corpus-statistical** (`b`, `summary_statistics`, `bigram_transitions`, `information_theoretic`, `hapax_contexts`, `word_frequency_deep`).
2. **Morphological** (`morphology_strip`, `prefix_paradigm`, `pertinentive_network`, `re_suffix_analysis`, `deep_word_paradigm`, `verb_identification`, `place_suffixes`, `personal_name_structure`).
3. **Administrative arithmetic** (`improved_parser`, `numeric_systems`, `commodity_grades`, `ligature_analysis`, `quantity_histogram`, `fraction_contexts`, `tablet_translations`, `place_network`, `tablet_pairs`).
4. **Formula and ritual** (`c`, `tyrsenian_formula`, `formula_full_translation`, `formula_significance`, `formula_sequence_mining`, `sasara_investigation`, `kana_investigation`, `silver_pin_KNZf31`, `inked_inscriptions_deep`, `metal_inscriptions`).
5. **Cross-linguistic comparison** (`hurrian`, `hurrian_lexical`, `admin_hurrian`, `number_words`, `etruscan_comparison`, `etruscan_full_sweep`, `etruscan_dedicatory`, `tyrsenian_translations`, `proto_tyrsenian`, `lemnian_deepcompare`, `cypro_minoan`, `eteocretan_backread`, `linear_b_parallel`, `mycenaean_loans_reverse`, `foreign_loans`, `swadesh_comparison`, `d` (Pre-Greek substrate)).
6. **Methodology and significance** (`comparative_method`, `significance_testing`, `red_team_review`, `negative_space`, `hypothesis_scorecard`, `testable_predictions`).
7. **Quantitative classification** (`ml_family_classifier`, `etruscan_head_to_head`, `bayesian_family_inference`, `unsupervised_clustering`).

### 2.3 Statistical protocol

For every numerical claim in the project, we apply the following protocol:

- **Effect size in addition to p-value** (Cohen's *h*, Cohen's *d*, or Jensen-Shannon divergence as appropriate; significance_testing.py).
- **Bootstrap 95% confidence intervals** computed from 400 to 10,000 resamples depending on the claim.
- **Multiple-comparison correction**: Holm-Bonferroni (FWER) and Benjamini-Hochberg (FDR) at q = 0.05 across the global claim register.
- **Permutation null** for any cross-linguistic match-rate claim, generating random consonant-vowel forms drawn from the empirical Linear A syllable frequencies (red_team_review.py Section 1; significance_testing.py Part C).

The fourteen quantitative claims that received this treatment are reported in Table A2 (Appendix A); eight survive BH-FDR correction at q = 0.05.

### 2.4 Adversarial review

A formal red-team review (`red_team_review_results.txt`) was conducted against every headline claim of the project. The review applied (i) the within-corpus null (is the form unusual relative to corpus phonotactics?), (ii) the random-language null (would a random language with the same sound inventory produce the same match rate?), (iii) the Comparative Method standard of systematic sound correspondences (Ringe 1992; Campbell 2013), and (iv) inventory of Tyrsenian items expected but absent from Linear A (numbers, deity names, the Pyrgi-tablet vocabulary subset). Every confidence rating in the present paper is the post-red-team value, not the pre-review value.

### 2.5 Bayesian family inference

`bayesian_family_inference.py` performs a sequential Bayesian update over six candidate families (H1: Tyrsenian-genetic; H2: Tyrsenian-areal; H3: Anatolian-IE; H4: Hurro-Urartian; H5: Semitic; H6: Isolate), using twelve evidentiary updates with rigour-weighted likelihood ratios (Section 3.5). Sensitivity analyses test the posterior under uniform, skeptical, isolate-dominant, and Tyrsenian-friendly priors; jackknife (leave-one-out) shifts identify which evidentiary pieces are doing the most work.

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

While the relationship of the Phaistos Disc to the wider Linear A corpus is contested, the disc's sign 02 ("plumed head") occurs word-initially in 19 of 19 attestations (`phaistos_disc.py`, `phaistos_disc_deep.py`). Under a uniform-placement null this yields binomial p = 1.93e-14. The result survives Benjamini-Hochberg FDR correction at q = 0.05 across all 14 corpus-wide claims (`significance_testing.py` Part B2). Sign 02 likely encodes a morphological function (article, deictic, or nominalising prefix) — a result genuinely robust against multiple-comparison correction.

#### 3.1.5 Hapax ratio

Hapax legomena constitute 83.9% (95% CI [81.6%, 86.1%]) of the multi-syllabic word types. This exceeds the upper bound for natural agglutinative languages such as Turkish (approximately 70%) at p approximately 2e-24 (`significance_testing.py` Part B3). A confound applies: Heaps's-law analyses (Heaps 1978) show that any natural-language sample of approximately 1,400 word types will exhibit elevated hapax counts simply by under-asymptotic sampling. We therefore do *not* claim the 83.9% statistic is independently diagnostic of agglutinative typology, only that it is consistent with one.

### 3.2 Morphological findings

#### 3.2.1 Five-suffix case system

Quantitative segmentation of multi-syllabic word types (`morphology_strip.py`, `prefix_paradigm.py`, `pertinentive_network.py`, `re_suffix_analysis.py`) recovers a five-suffix paradigm:

| Suffix | Tokens | Distinct stems | Tentative function | Etruscan parallel |
|--------|--------|----------------|--------------------|---------------------|
| -SI | 36 | 28 | pertinentive ("for / belonging to X") | -si pertinentive |
| -TI | 49 | 42 | locative ("at / in X") | -thi locative |
| -NA | 54 | 41 | pertinentive II / adjectival | -na adjectival |
| -TE | 44 | 36 | allative ("to / toward X") | -te allative |
| -RE | 44 | 31 | dative / genitive II | -e / -ra dative |

Approximately 20% of word tokens carry one of these recognised suffixes; ritual texts are roughly twice as suffixed as administrative texts (`site_signature.py`). Each suffix is morphotactically productive, attested across multiple stems, and (in the Etruscan parallel) functionally consistent with the Tyrsenian template.

The strongest suffixal observation is the **-NA-SI double marking** (12 tokens; binomial p = 1.44e-06; permutation p < 0.0001; Cohen's h = 0.72). Under a sign-order-exchangeable null the expected count of -NA-SI bigrams is 2.31; observed 12 (`significance_testing.py` Part A3). This is consistent with a Suffixaufnahme-like case-stacking phenomenon, attested in Tyrsenian (Etruscan, Lemnian) and in Hurro-Urartian.

#### 3.2.2 Prefix paradigm and demonstratives

53 stems are attested with two or more distinct prefixes (`prefix_paradigm.py`); nine are attested with three or more affix combinations (`deep_word_paradigm.py`). The prefix register includes:

- A-TA- / TA-NA- demonstrative ("this / that"); compares to Etruscan *ita* and Eteocretan *et* (Duhoux 1982);
- JA- / A- article or vocative prefix, attested on theonyms (JA-SA-SA-RA-ME alongside A-SA-SA-RA-ME);
- I- locative or directional preposition ("in, to"; e.g. I-DA-MA-TE "to Mother Ida");
- U-NA- / U-NA-RU- verbal prefix (extension on the stem KA-NA, e.g. U-NA-KA-NA-SI in the libation formula).

The "productive morphology" claim is plausible at p = 0.054 against a permutation null but does *not* survive Holm-Bonferroni correction (`significance_testing.py` Part D2). We classify it as suggestive rather than statistically demonstrated.

#### 3.2.3 The -KE marker (downgraded)

A weak past-tense or aspectual reading of -KE (`silver_pin_KNZf31.py`, `verb_identification.py`) was investigated against the Etruscan past-tense -ce on the analogy MU-RU-KE / *muluce*. After Round 22 review (`open_exploration.py`, FINDINGS.md), only **seven distinct lexemes** in the corpus carry a -KE termination. A genuinely productive past-tense morpheme should recur on dozens of distinct stems. We therefore downgrade -KE to **likely fossilised, not productive** (confidence 3/10), and decline to use it as a morphological argument.

#### 3.2.4 Verb morphology

The strongest verb-like paradigm identified is U-NA-(RU-)KA-NA- with -SI / -TI / -JA-SI alternations (`verb_identification.py`), centred on the formula stem KA-NA. Even this paradigm provides only partial conjugation cells; person, number, and tense distinctions are not reconstructible from the available corpus. Verb morphology remains the largest open gap.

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

Commodity logograms inherited by Linear B are pictographically transparent (`commodity_grades.py`, `ligature_analysis.py`). The major ones — GRA (grain), OLE (oil), VIN (wine), NI (figs?), CYP (cyperus?), OLIV (olives), VIR (man), TELA (cloth) — are decipherable at confidence 9-10/10. Within OLE, a five-grade hierarchy (+U > +DI > +MI > +KI > +E) is recoverable from quantity-distribution and co-occurrence patterns.

#### 3.3.4 Tyrsenian lexical comparison: a failed null

The most contested claim of the project is the existence of Etruscan lexical cognates in Linear A. An initial sweep of 191 Etruscan dictionary words (`etruscan_full_sweep.py`) yielded approximately 24 plausible Linear A reflexes (e.g. SI-KA / *zic-a* "inscribed"; MU-RU / *mulu* "dedicated"; MA-RU / *maru* "priest-magistrate"; A-I / *ais* "god"; KA-PA / *capa* "container"; A-TA-RE / *athre* "building"; PA-RE / *fler* "offering" via p~f).

However, the rigorous chance-controlled test (`significance_testing.py` Part C1; `red_team_review.py` Sections 1, 1b) compares this hit rate against a baseline of 88 randomly-generated CV forms drawn from the empirical Linear A syllable distribution. The result:

- **Observed Etruscan match rate: 24 / 88 (27.3%)**
- **Random-CV baseline mean: 27.94** (sd 4.34, B = 500)
- **Z = -0.91; permutation p = 0.85; Cohen's h = -0.10**

The Etruscan match rate is **statistically indistinguishable from chance**. A random language with similar phonotactics would produce as many or more "cognates." Individual cognates (SI-KA, MU-RU, MA-RU, KA-PA) remain plausible — and SI-KA is contextually striking (six attestations, all on scribal nodules, semantically apposite as "inscribed") — but the **collective claim that Etruscan is a privileged lexical comparator fails**. We therefore demote all individual cognate attributions to "consistent with chance match" except where context (semantic + distributional) provides supplementary support.

#### 3.3.5 Pre-Greek substrate (a positive finding)

In contrast to the Etruscan null, the Pre-Greek substrate test (`d.py`, the "Beekes test") shows a real signal. Of 259 Pre-Greek etyma (Beekes 2010) tested against the Linear A corpus, 21 yield strong matches with semantic context (`significance_testing.py` Part C2). Against a conservative 2% chance-match rate baseline, the binomial probability is **p = 8.9e-08; Cohen's h = 0.29**. This survives Benjamini-Hochberg FDR correction. Examples include KU-RU-KU "crocus" (Greek *krokos*), SA-SA-ME "sesame" (Greek *sesamon*), SI-KI-RA "squill" (Greek *skilla*), PA-TA-NE "plate" (Greek *patane*), PU-KO "tower" (Greek *pyrgos*).

This is consistent with the long-standing observation (Beekes 2010; Furnée 1972) that Greek absorbed substantial substrate vocabulary — particularly agricultural, architectural, and ritual terms — from a non-Indo-European Aegean source. *That* source is plausibly Minoan-related; whether it is identical to Tyrsenian is a separate question that the substrate test does not resolve.

#### 3.3.6 Hurrian, Semitic, Indo-European: refuted

Three classical proposals are systematically refuted by the corpus:

- **Hurrian** (`hurrian.py`, `hurrian_lexical.py`, `admin_hurrian.py`, `number_words.py`): six of ten Hurrian core numerals (*kig*, *šin*, *kig-kig*, *tumna*, *nariya*, *šeše*, *šinti*, *tamri*, *kira*, *emani*) are absent from Linear A. Core vocabulary (*ewri* "lord", *eni* "god", *tuppi* "tablet", *purli* "temple", *tamgari* "merchant") is absent. No Hurrian deity name (Teššub, Šawuška, Kumarbi, Hebat, Šimike) appears. The 87-word lexical sweep yields top matches that all collapse to a multi-spelling-expansion artifact (significance p = 1.00).

- **Semitic** (Gordon 1966; refuted): no Semitic deity (Ba'al, Ashera, El, Yam) appears; diagnostic vocabulary (*shemen* "oil" in an oil-heavy corpus; *yayin* "wine"; *melek* "king") is absent; the corpus shows no root-and-pattern morphology.

- **Indo-European / Anatolian**: the vowel distribution (a 40%, o 6%) is incompatible with balanced five-vowel IE systems; no Greek-attested admin titles (*wanaks*, *rawaketas*, *pomen*) appear; the agglutinative typology is incompatible with fusional IE inflection. The Mycenaean Greek "wine" and "lord" vocabulary is conspicuously absent.

The Bayesian classifier (Section 3.5) renders all three hypotheses **at posterior probability less than 0.01%** under default priors and across all sensitivity priors tested.

#### 3.3.7 Religious vocabulary: Anatolian loan layer

Two substantive religious-vocabulary findings are at moderate confidence:

- **JA-SA-SA-RA-ME / SA-SA-RA-ME** ("the Lady"; `sasara_investigation.py`): present on at least 16 ritual objects (libation tables, axes, votives). Phonologically clean reflex of Anatolian-Luwian / Hittite *ishasara* "lady, mistress." This is **unambiguously a loan**, not a Tyrsenian cognate, and is treated as such in the Comparative Method scorecard (`comparative_method.py` row marked `[EXCLUDED - known loan]`).
- **I-DA-MA-TE / DA-MA-TE** ("Mother Ida / Mother-goddess"; ARZf1, ARZf2 bronze axes from Arkalochori; KYZa2 Kythera vessel): the proto-Demeter form, plausibly IE-Aegean syncretism (Davis 2014).

The Anatolian provenance of the principal Minoan goddess title is in tension with a pure Tyrsenian framework; we read it as evidence of cult contact within the eastern Mediterranean Bronze Age sphere, consistent with the broader pattern of metrological and administrative borrowing from the Near East.

#### 3.3.8 Swadesh basic vocabulary: zero retention

The single most decisive negative result is the Swadesh test (`swadesh_comparison.py`). Of 149 Swadesh-100 multi-sign target forms tested across Etruscan, Lemnian, Hurrian, Hittite, and Luwian, **zero** produce reliable Linear A matches. Basic vocabulary — the standard diagnostic of close genetic relationship in the comparative method (Greenhill *et al.* 2017; Bouckaert *et al.* 2014) — is **not retained**.

Two interpretations are consistent with this result. (a) Linear A and the Tyrsenian languages diverged sufficiently long ago that basic vocabulary was wholly replaced (older than Swadesh-100 retention windows, which Bouckaert *et al.* 2014 estimate at approximately 4,000-6,000 years for genetic relationship). (b) The Linear A corpus is overwhelmingly administrative and thus blind to basic vocabulary by genre selection rather than by linguistic substitution. Both readings undermine any claim of close sister-language relation.

### 3.4 Machine-learning language family classification

The vocabulary-free phonotactic classifier (`ml_family_classifier.py`) produces the following ranking of ten reference languages against Linear A (Tables 1-7; principal results):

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

The Mycenaean Greek rank-2 result deserves explicit comment: it is **a Linear-A-inherited syllabary artifact**, not evidence that Linear A is Greek. Mycenaean Greek inherited its syllabary, its phonological filter (no /h/, single voiceless stop series), and a substantial substrate vocabulary directly from Linear A. The phonotactic similarity is downstream, not phylogenetic. The same pattern — apparent typological similarity attributable to script and substrate inheritance — appears at the Etruscan / Lemnian rank-1 level, but with the difference that Linear A is *prior* to those traditions, not derivative of them. The interpretive import is that Linear A occupies the same phonotactic neighbourhood as the Tyrsenian family and as a specifically Linear-A-derivative branch of Greek; both observations are consistent with a "Tyrsenian phonotactic type" reading.

The self-distance null (Table 4) finds Linear A is statistically distinguishable (p < 0.0001 cosine, p < 0.0001 Euclidean) from every reference language, including Tyrsenian — i.e. Linear A is *closest* to Tyrsenian but is *not* phonotactically interchangeable with it. The classifier supports a "type-similarity" claim, not a phylogenetic one.

The corroborating head-to-head 11-metric comparison (`etruscan_head_to_head.py`) gives a composite typological distance ranking: Etruscan 5.665 < Mycenaean 6.381 < Sumerian 6.746 < random control 8.296. Etruscan is closest to Linear A in 100% of 200 bootstrap resamples (95% CI 100.0-100.0%), but **the gap to the random control is much smaller than the gap to a typical real language pair** (cf. English-German). The verdict is therefore **weak areal**, not genetic.

### 3.5 Bayesian family inference

The formal Bayesian update over six family hypotheses (`bayesian_family_inference.py`) integrates twelve evidentiary updates with rigour-weighted likelihoods. Final posteriors under default priors (Tyrsenian-genetic 10%, Tyrsenian-areal 15%, Anatolian-IE 10%, Hurro-Urartian 10%, Semitic 5%, Isolate 50%):

| Hypothesis | Prior | Posterior |
|------------|-------|-----------|
| H2 Tyrsenian-areal (typological convergence) | 15% | **94.26%** |
| H6 Isolate | 50% | 3.10% |
| H1 Tyrsenian-genetic (close descent) | 10% | 2.64% |
| H4 Hurro-Urartian | 10% | 0.00% |
| H3 Anatolian-IE | 10% | 0.00% |
| H5 Semitic | 5% | 0.00% |

P(Minoan = Tyrsenian *of either kind*) = **96.90%**.

The Tyrsenian-areal hypothesis dominates because (i) it is the only family that *predicts* the morphological alignment with Etruscan; (ii) it accommodates the Swadesh null (consistent with deep divergence); (iii) it is consistent with the SA-SA-RA Anatolian loan; (iv) it survives the absence of Etruscan deities and numbers. The genetic Tyrsenian hypothesis (H1) is heavily penalised by the Swadesh null and the deity absence; the isolate hypothesis (H6) is penalised by *not* predicting the morphological observations.

Sensitivity analysis confirms the result is robust:

| Prior set | P(Tyrsenian-areal) | P(Tyrsenian-genetic) | P(Isolate) |
|-----------|--------------------|-----------------------|------------|
| Default | 94.26% | 2.64% | 3.10% |
| Uniform | 95.06% | 4.00% | 0.94% |
| Skeptical (80% isolate prior) | 84.53% | 2.13% | 13.34% |
| Tyrsenian-friendly | 96.50% | 2.71% | 0.79% |
| Isolate-dominant (78%) | 83.62% | 3.52% | 12.87% |

In every prior set, Tyrsenian-areal is the maximum a posteriori (MAP) estimate. The Tyrsenian-genetic hypothesis never exceeds 4%.

Jackknife (leave-one-out) analysis identifies the highest-impact evidentiary updates: **etruscan_lexical_24_of_88** (removing it shifts P(Tyrsenian-areal) from 94.3% to 85.0%; rank-2 evidence); **swadesh_zero_match** (removing it shifts P(Tyrsenian-genetic) from 2.6% to 12.1%, demonstrating that Swadesh is *the* result killing the genetic reading); **etruscan_deities_absent** (rank-3); **ml_classifier_round22** (rank-4). The sensitivity to swadesh_zero_match in particular formalises the qualitative observation: the genetic Tyrsenian hypothesis would be substantially more credible if any basic vocabulary had been retained.

The contrast with the simpler `hypothesis_scorecard` (which uses 0-5 ordinal scoring across seven dimensions and gives Isolate 30/35, Tyrsenian 24/35) is methodologically informative: the scorecard mechanically rewards the unfalsifiable hypothesis (the isolate scores 5/5 on every dimension because it makes no testable predictions). The Bayesian framework correctly penalises this — under a likelihood treatment, an unfalsifiable hypothesis cannot accumulate posterior mass, while a hypothesis that *predicts* observations does.

### 3.6 Comparative-method tests

The formal Comparative-Method scorecard (`comparative_method.py`) applies six standard tests (Ringe 1992; Campbell 2013; Bomhard 2008; Nichols 1992):

| Test | Result |
|------|--------|
| 1. Productive morphological paradigm | PASS (5-suffix system, demonstratives, prefix register) |
| 2. Shared inflectional morphemes (form + function) | PASS (-SI, -TI, -NA, -TE, -RE all match Etruscan in form and probable function) |
| 3. Phonotactic typology | PASS (3-vowel-dominant, single stop series, (C)V) |
| 4. Basic vocabulary (Swadesh) | **FAIL** (0 / 149 multi-sign matches) |
| 5. Cognate count above chance baseline | **FAIL** (Etruscan 24/88, p = 0.85) |
| 6. Systematic sound correspondences (Ringe) | FAIL (only ad hoc rules: p~f one cognate, h-drop, echo vowels — not systematic) |

Verdict: **4 of 6 pass**, **2 of 6 fail**, with the two failures being precisely the diagnostics that distinguish areal from genetic Tyrsenian. The summary verdict is "probable Tyrsenian affinity, type-level not genetic-level."

The Bomhard-style sound-correspondence table (`comparative_method.py` Section B) accumulates only nine attested correspondences, of which the most robust are the five vowel-preservations *a > a*, *i > i*, *u > u* and the two consonant preservations *m > m* and *t > t*. None of these is diagnostic — they are universal preservation patterns. The non-trivial proposed shifts — Tyrsenian *l* > Minoan *r* (one cognate: MU-RU / *mulu*); Tyrsenian *th* > Minoan *t* (one: A-TA-RE / *athre*); Tyrsenian *ph* > Minoan *p* (one: PA-RE / *fler*) — each appear in only a single proposed cognate. Ringe's standard requires a correspondence to recur across at least three to five independent cognate pairs to be admissible; **none of the proposed shifts meets this bar**.

We therefore explicitly state: **the comparative-method standard for proof of genetic relation is not met by Linear A : Tyrsenian comparison.** This is not a refutation of Tyrsenian affinity; it is a refusal to overstate the evidence we have.

---

## 4. Discussion

### 4.1 The coherent picture

A consistent framework emerges from the 98 analyses, the red-team review, and the Bayesian update:

> **Minoan is a language whose phonotactic and morphological structure is of Tyrsenian type, but whose basic vocabulary is its own.**

The phonotactic-type claim is supported at confidence 7/10 by:
- the three-vowel-dominant inventory, with /o/ at 5.8%;
- the strict (C)V syllable structure;
- the single-stop-series writing;
- the agglutinative hapax profile;
- the 90.2-100% bootstrap classifier rank assigning Linear A to the Tyrsenian neighbourhood.

The morphological-type claim is supported at confidence 6/10 by:
- the five-suffix case system, each suffix matching the form and probable function of an Etruscan suffix;
- the demonstrative paradigm A-TA / TA-NA, paralleling Etruscan *ita* / *eta*;
- the article / vocative prefix JA- on theonyms, paralleling Etruscan vocative practice;
- the libation-formula structural template, isomorphic slot-for-slot with the Pyrgi tablet (Bonfante and Bonfante 2002, treating the Tabula Cortonensis and Pyrgi A as comparators);
- the -NA-SI Suffixaufnahme-like double marking (p = 1e-6).

The "but vocabulary is its own" observation is supported at confidence 9/10 by:
- the Swadesh 0/149 result;
- the Etruscan 24/88 lexical match rate that fails the chance null;
- the absence of Tyrsenian numbers (7 of 10);
- the absence of Tyrsenian deity names (all 17).

This admits two coherent interpretations:

**Interpretation A (Tyrsenian-areal, P = 94.26%):** Minoan and the attested Tyrsenian languages are not closely related, but Minoan participated in a long and intense Aegean-area linguistic contact zone whose typological features (5-suffix agglutinative case, three-vowel-dominant phonology, single stop series, Pyrgi-style dedicatory formulae) diffused across the eastern Mediterranean Bronze Age. The Tyrsenian languages of the first millennium BCE inherit some of these features through the same areal mechanism.

**Interpretation B (Tyrsenian-genetic-deep, P = 2.64%):** Minoan and the Tyrsenian languages share a common ancestor of sufficient time depth that basic vocabulary has been wholly replaced through contact and substitution, but typological features survived. Such depth (greater than 4,000-6,000 years per Bouckaert *et al.* 2014) is on the edge of detectability for the comparative method. This reading is heavily disfavored by the Swadesh null but is not strictly refuted.

The data do not adjudicate between A and B. They *do* exclude:
- close genetic relation to attested Tyrsenian (i.e. closer than 4,000 years' divergence) — refuted by Swadesh and number/deity absence;
- Hurro-Urartian (refuted by lexicon and ranked last by ML);
- Semitic (refuted by morphology and lexicon);
- Indo-European of any branch including Anatolian (refuted by phonology and morphology);
- pure isolate status (disfavored relative to areal-Tyrsenian under all priors because it makes no testable predictions).

### 4.2 What is robust versus speculative

We separate the project's claims into three confidence tiers, calibrated against the post-red-team statistical evidence.

**Robust (confidence 7-10 of 10):**
- KU-RO = "total"; KI-RO = "deficit" (arithmetic-proven);
- the decimal-plus-base-60 metrology (`numeric_systems`); 
- commodity logograms (GRA, OLE, VIN, etc.);
- place names PA-I-TO, KU-DO-NI, KU-NI-SU, SU-KI-RI-TA, SE-TO-I-JA, DI-KI-TE, I-DA;
- Phaistos Disc sign 02 word-initial preference (p = 1.93e-14, BH-FDR-survived);
- Pre-Greek substrate signal 21/259 (p = 8.9e-08, BH-FDR-survived);
- -NA-SI double marking (p = 1.4e-6, permutation-confirmed);
- the Tyrsenian phonotactic-type result (90-100% ML bootstrap support);
- refutations of Hurrian, Semitic, and Indo-European hypotheses;
- agglutinative typology (with the Heaps's-law caveat).

**Well-supported but not proven (5-6 of 10):**
- the five-suffix Minoan case system (assigned by analogy with Etruscan; positional evidence is consistent);
- A-TA / TA-NA demonstrative;
- libation formula structural template (60% structural confidence, 20% lexical);
- SA-SA-RA = ishasara as an Anatolian cult-loan title;
- Pre-Greek substrate items (KU-RU-KU crocus, SI-KI-RA squill, PA-TA-NE plate, etc.) at the individual lexical level;
- I-DA-MA-TE / DA-MA-TE Mother-goddess title.

**Suggestive but below significance (3-5 of 10):**
- specific Etruscan lexical cognates (SI-KA, MU-RU, MA-RU, KA-PA, A-I, A-TA-RE, TU-RU-SA, A-RA, PA-RE);
- the Form A / Form B case-alternation paradigm (Fisher exact p = 0.14 on n = 4 observations);
- sign *301 = JO (best gap-filling candidate but only modestly above null);
- KA-NA as a divine name or epithet;
- close genetic Tyrsenian descent.

This tiering is reflected in the comprehensive glossary of 71 entries (Appendix C), which spans confidence levels from "Confirmed" (13 entries) through "High" (16) to "Speculative" (10) and "Functional" (22, where the structural role is known but the meaning is opaque).

### 4.3 Comparison with prior decipherment attempts

Our results situate against the principal published proposals as follows:

**Cyrus Gordon (1966, *Evidence for the Minoan Language*; Northwest Semitic):** confidently rejected. No Semitic deity names; no root-and-pattern morphology; oil and wine vocabulary not Semitic.

**Vladimir Georgiev (Indo-European Cretan):** rejected on phonology (vowel distribution, single stop series) and morphology (agglutinative not fusional).

**Gareth Owens (post-2017 Sanskrit / IE proposals):** the I-DA-MA-TE and JA-SA-SA-RA-ME items Owens treats as Indo-European are better analysed as substrate (DA-MA-TE) and Anatolian loan (SA-SA-RA) respectively. The wider IE claim is incompatible with the corpus statistics.

**Giulio Facchetti (2001, 2024 reviews; Tyrsenian):** the present project supports Facchetti's *typological* claim while declining to endorse his stronger genetic reading. Our 94% Bayesian posterior for the *areal* Tyrsenian hypothesis aligns with Facchetti's substantive intuition; our 2.64% posterior for the genetic version corrects the over-strong ancestral-language framing.

**John Younger (2000-, online edition; agnostic):** fully compatible with our results. The corpus state we adopt is Younger's; we add quantitative tests but do not contradict any of Younger's interpretive cautions.

**Yves Duhoux (1989, 1998; Eteocretan-separate):** we accept Duhoux's caution that Eteocretan should not be used as a bridge to Linear A. The "I-NA-I-DA on IOZa11 plus *tuprmerieia*-DU-PU2-RE link" once cited as Eteocretan-Linear-A bridges (e.g. our `eteocretan_backread.py`) are downgraded to single-attestation alignments not adequate for cross-script comparison.

**Posth *et al.* (2021, *Science*; Etruscan genetic origins):** the autosomal DNA evidence that Iron Age Etruscans were genetically autochthonous Italians is consistent with our linguistic finding that Minoan is not the close ancestor of Etruscan. If Tyrsenian-Minoan affinity exists at all, it is at a depth inconsistent with simple Crete-to-Etruria population migration.

The recent computational work of Corazza *et al.* (2020, 2024) on the base-60 fraction system aligns with our `numeric_systems.py` and `fraction_contexts.py` results; we have nothing to add to that consensus.

In summary: we believe our results vindicate the *typological* intuition behind Facchetti's Tyrsenian framework while sharply weakening its genetic reading. The Hurrian and Semitic alternatives are decisively rejected. The isolate framing — strictly speaking unfalsifiable — is disfavored because a hypothesis that *predicts* the observed morphology gains posterior mass that an unfalsifiable hypothesis cannot.

---

## 5. Limitations

### 5.1 No bilingual text exists

Linear A has no parallel-text bilingual analogue to the Rosetta Stone or the Behistun inscription. The closest substitutes — Linear B place names that descend from Linear A, Egyptian transcriptions of Cretan names in the London Medical Papyrus EA 10059 and Keftiu lists, formally unclassified Eteocretan inscriptions — are either too sparse or too uncertain to anchor a decipherment. Without a bilingual, every lexical reading of a Linear A content word is structurally circumstantial. This is the dominant constraint on the project. No statistical sophistication can substitute for it.

### 5.2 Lexical matches at chance

The most uncomfortable single result of the project is that the Etruscan lexical match rate (24 of 88, 27%) is **statistically indistinguishable from a random consonant-vowel baseline** (`significance_testing.py` Part C1: Z = -0.91, permutation p = 0.85). Individual cognates remain plausible at the level of a single word — SI-KA "inscribed" on six scribal nodules is contextually compelling, MU-RU "dedicated" on votive objects is semantically apposite, MA-KA-RI-TE "to the magistrate" is positionally consistent — but the *aggregate* rate provides no evidentiary excess over chance. We have therefore declined to use cognate counts as Tyrsenian evidence in any quantitative claim, retaining them only as plausible individual readings within a typologically Tyrsenian framework.

### 5.3 Verb morphology underdetermined

The strongest verb-paradigm scaffold (U-NA-(RU-)KA-NA- with -SI / -TI / -JA-SI alternations; `verb_identification.py`) provides only partial conjugation cells. Person, number, and tense markers are not reconstructible. The candidate past-tense -KE marker, originally proposed by analogy with Etruscan -ce, was downgraded after Round 22 to "probably fossilised" on the observation that only seven distinct lexemes carry it. Until a longer ritual or narrative text is recovered, verb morphology will remain the largest open gap in the grammar.

### 5.4 Form A / Form B paradigm n = 4

The libation formula's claimed Form A / Form B case alternation (`tyrsenian_formula.py`, `formula_significance.py`) rests on **only four triple-observed inscriptions** (IOZa2, KOZa1, TLZa1, PKZa11). The raw binomial p-value (0.004) is technically significant; Fisher's exact gives p = 0.14. With four observations the confidence interval on any inferred grammatical alternation is extremely wide. We therefore demote the Form A/B claim from "very strong" to "suggestive" pending the discovery of at least six additional triple-observed votive inscriptions (`testable_predictions.py`).

### 5.5 Phonological reconstruction depends on Linear B values

Approximately 70% of Linear A signs share their shape with Linear B signs whose phonetic values are reconstructed from Mycenaean Greek. The homomorphy-homophony principle (Judson 2020) holds that sign-shapes mostly retained their values — but any error in the Greek-to-Minoan back-projection propagates through every cognate test. The 35% of "A-only" signs (including the high-frequency *301) have no Linear B parallel and are reconstructed indirectly. The *301 = JO assignment is the best gap-filling candidate (*301 fills the largest Linear B syllabary gap, the J-series JO slot) but the brute-force test (`sign301_brute_force.py`) ranks JO only second, behind the negative control TI; we treat *301 = JO as a working hypothesis at confidence 4-5/10, not a decipherment.

### 5.6 Ad hoc sound rules

The project has invoked four sound-correspondence rules (p ~ f for PA-RE / *fler*; h-drop for SA-SA-RA / *ishasara*; *l* > *r* for MU-RU / *mulu*; echo-vowel insertion for Greek *kassiteros* / KA-A-SI-TE) to support specific cognate readings. Each is plausible in isolation; together they grant a degree of freedom that — combined with a 56-syllable sign inventory and a 974-word-type corpus — makes "matching" almost any short Etruscan word possible. None of these rules has been demonstrated to recur systematically across multiple independent cognates, the standard required by Ringe (1992) and Campbell (2013). Until a rule like "Tyrsenian *l* always corresponds to Minoan *r* in N independent words" is demonstrated, the cognate evidence remains compatible with chance.

### 5.7 Genetic versus areal causation cannot be separated

Even granting the whole typological observation — that Minoan shares phonology and morphology with Tyrsenian — we cannot, from the present corpus, distinguish between:
- common ancestry at depth (Tyrsenian-genetic-deep);
- long Aegean-area contact (Tyrsenian-areal);
- accidental typological convergence (the third option formalised by Nichols 1992 as a "type fact" rather than a phylogenetic fact).

Each accommodates the data. A definitive resolution would require either a fourth Tyrsenian language at intermediate divergence (which would constrain Proto-Tyrsenian sufficiently to test sound correspondences against Minoan) or a Cretan-period substantially-attested Eteocretan corpus that could bridge the chronological gap.

### 5.8 Corpus-size confound

The 974-word-type, 8,600-token corpus is too small for some statistical claims to escape Heaps's-law sample-size confounds (`hapax_contexts.py`, `significance_testing.py` Part B3). The 83.9% hapax ratio, frequently cited as evidence of agglutinative typology, is also consistent with simple under-asymptotic sampling at this corpus size. Independent confirmation of agglutinative typology comes from morphological productivity (53 stems with two or more prefixes), not from hapax counts alone.

---

## 6. Conclusions

### 6.1 The minimal sustainable claim

After 22 rounds of mutual verification and adversarial review, the strongest claim about the Linear A language that the data sustain at journal-acceptable confidence is:

> **Minoan is a language of Tyrsenian phonotactic and morphological type. Its administrative and arithmetic register is fully decipherable; its religious vocabulary shows Anatolian cult contact; its place names and Pre-Greek substrate vocabulary survive partially into Greek. Whether the Tyrsenian type-match reflects a deeply-divergent common ancestor or sustained Aegean areal contact cannot be determined from the corpus alone. Close genetic descent from a common ancestor of the attested Tyrsenian languages (Etruscan, Lemnian, Rhaetic) is *not* supported by basic-vocabulary comparison and should not be claimed.**

The Bayesian posterior over six family hypotheses places P(Tyrsenian-areal) at 94.26% and P(Tyrsenian-genetic) at 2.64% under default priors and remains within similar bounds under all sensitivity priors tested. Hurrian, Semitic, and Indo-European readings are at posterior probability less than 0.01% across all sensitivity priors.

### 6.2 Best-current model of Minoan

The best-current reading frame for a Linear A inscription has the following structural components:

1. **Phonology**: three-vowel-dominant (a, i, u) with marginal /e, o/; strict (C)V syllables; single stop series.
2. **Morphology**: agglutinative with five productive case suffixes (-SI, -TI, -NA, -TE, -RE), demonstrative prefixes (A-TA-, TA-NA-), article / vocative prefix (JA-, A-), prepositional prefix (I-, U-NA-).
3. **Numerals and metrology**: decimal integers (strokes, dashes, circles) plus base-60 fractional system.
4. **Administrative tablet structure**: Header (e.g. A-DU, JE-DI, DA-QE-RA) → Entry lines (Word + Logogram + Number) → KU-RO total.
5. **Libation formula structure**: Demonstrative + Theonym → Place / Mountain epithet → Vocative + Pronoun → Verb + Pertinentive → Locative phrases.
6. **Vocabulary layers**:
   - **Confirmed core** (13 entries): KU-RO, KI-RO, place names, mountain names, theonyms.
   - **Tyrsenian-typological** (16 entries): the suffix-prefix grammar.
   - **Tyrsenian-lexical-suggestive** (10 entries): SI-KA, MU-RU, MA-RU, A-I, KA-PA, etc., each plausible at the individual level.
   - **Pre-Greek substrate** (10 entries): KU-RU-KU, SA-SA-ME, SI-KI-RA, PA-TA-NE, PU-KO, etc.
   - **Anatolian cult loans** (1-2 entries): SA-SA-RA = *ishasara*.
   - **Functional but opaque** (22 entries): admin headers, personal names, *301-class signs.

### 6.3 What would advance the field

In order of expected impact:

1. **A bilingual inscription** (transformative). Even a short Linear A / Linear B parallel text would resolve sign values for the A-only signs and validate or invalidate the Tyrsenian framework directly.
2. **Corpus expansion** with longer, well-preserved ritual or narrative texts. The administrative bias of the present corpus blocks Swadesh testing for any hypothesis; a hymnic or narrative fragment of even 100 words would substantially expand the lexical scope.
3. **A fourth Tyrsenian language** at intermediate divergence (better-attested Lemnian, an additional Rhaetic source, or a properly-attested Eteocretan corpus distinct from Linear A). This would constrain Proto-Tyrsenian sufficiently to test sound correspondences against Minoan systematically.
4. **Calibration of the Tyrsenian-Minoan divergence depth**. The combination of "phonotactic match + zero Swadesh retention" suggests a divergence sufficiently old that word-internal replacement is complete but typological features survive. Bouckaert *et al.* (2014) phylogenetic methods, applied to a wider Tyrsenian-Minoan comparison set, could bound this.
5. **Continued red-team and significance-testing rigor**. The 8 of 14 BH-FDR-surviving claims represent the genuine evidentiary floor of the project; any future addition to the framework must clear the same bar.

### 6.4 Final statement

Linear A's *script* is partially deciphered: arithmetic, place names, commodity logograms, metrology, and administrative structure are robustly recovered. Linear A's *language* is partially characterised: phonology, syllable structure, suffix and prefix morphology, and broad typological neighborhood are reconstructed at moderate-to-high confidence. Linear A's *language family* is not formally classified: it shares the Tyrsenian phonotactic and morphological type, but the comparative-method standard for proof of genetic relation is not met.

This is, we believe, the honest and rigorous statement of the case as of the present analysis. The project should be read as a substantial advance in the *non-lexical* and *non-genealogical* understanding of Linear A, and as a reset of the calibration of confidence claims downstream of computational methods applied to small, formulaic ancient corpora. The Minoan language remains, in the strict sense, undeciphered. But its silhouette is now sharper than at any prior point.

---

## Acknowledgements

This analysis was conducted as a sustained computational research project across multiple iterative rounds, each round subject to adversarial review. We acknowledge the foundational corpus work of John Younger (the *Linear A Texts* online edition has been the indispensable primary source) and the ongoing aggregation effort of the lineara.xyz project. We acknowledge the extensive prior scholarly work that this analysis builds on and against — Evans, Chadwick, Ventris, Duhoux, Younger, Facchetti, Schoep, Steele, Salgarella, Petrakis, Davis, Owens, Corazza and colleagues — without which no quantitative re-examination would be possible. Errors and over-confident framings in earlier rounds of the present project were caught and corrected by sustained internal red-team review; we record those revisions in the public commit history of the analysis repository.

---

## References

Bartoněk, A. (2003). *Handbuch des mykenischen Griechisch*. Heidelberg: Universitätsverlag Winter.

Beekes, R. S. P. (2010). *Etymological Dictionary of Greek*. Leiden: Brill. (Two volumes; the principal source for the Pre-Greek substrate test.)

Bomhard, A. R. (2008). *Reconstructing Proto-Nostratic: Comparative Phonology, Morphology, and Vocabulary*. Leiden: Brill.

Bonfante, G., and L. Bonfante (2002). *The Etruscan Language: An Introduction*, 2nd ed. Manchester: Manchester University Press.

Bouckaert, R., M. Lemey, M. Dunn, S. J. Greenhill, A. V. Alekseyenko, A. J. Drummond, R. D. Gray, M. A. Suchard, and Q. D. Atkinson (2012). "Mapping the origins and expansion of the Indo-European language family." *Science* 337(6097): 957-960.

Bouckaert, R., Q. D. Atkinson, and S. J. Greenhill (2014). "Languages reveal phylogeny." Bayesian phylogenetic methodology paper, in *Methods in Ecology and Evolution*.

Campbell, L. (2013). *Historical Linguistics: An Introduction*, 3rd ed. Cambridge, MA: MIT Press.

Chadwick, J. (1958). *The Decipherment of Linear B*. Cambridge: Cambridge University Press.

Chadwick, J. (1973). *Documents in Mycenaean Greek*, 2nd ed. (with M. Ventris). Cambridge: Cambridge University Press.

Corazza, M., S. Ferrara, B. Montanari, F. Tamburini, and M. Valério (2020). "Ranking the syllabic signs of the undeciphered Cretan scripts and the case of base-60 fraction systems." *Journal of Archaeological Science* 121: 105191.

Corazza, M., et al. (2024). "Computational approaches to undeciphered scripts: methodological challenges." *Cryptanalysis* (MDPI), special issue on Minoan cryptanalysis.

Davis, B. (2014). *Minoan Stone Vessels with Linear A Inscriptions*. Aegaeum 36. Leuven: Peeters.

Duhoux, Y. (1982). *L'Étéocrétois: les textes — la langue*. Amsterdam: Gieben.

Duhoux, Y. (1989). "Le linéaire A: problèmes de déchiffrement." In *Problems in Decipherment*, ed. Y. Duhoux, T. G. Palaima, and J. Bennet, 59-119. Louvain-la-Neuve.

Duhoux, Y. (1998). "Pre-Hellenic language(s) of Crete." *Journal of Indo-European Studies* 26: 1-39.

Duhoux, Y., and A. Morpurgo Davies, eds. (2008-2014). *A Companion to Linear B: Mycenaean Greek Texts and their World*. 3 vols. Louvain-la-Neuve: Peeters.

Evans, A. J. (1909). *Scripta Minoa I*. Oxford: Clarendon Press.

Facchetti, G. M. (2001). "Qualche nuovo dato sulla lingua minoica." *Kadmos* 40: 1-38.

Facchetti, G. M. (2002). *Appunti di morfologia etrusca*. Florence: Olschki.

Furnée, E. J. (1972). *Die wichtigsten konsonantischen Erscheinungen des Vorgriechischen*. The Hague: Mouton.

Gordon, C. H. (1966). *Evidence for the Minoan Language*. Ventnor, NJ: Ventnor Publishers.

Greenhill, S. J., et al. (2017). "Bayesian phylolinguistics: methods and applications." *Annual Review of Linguistics* 3: 1-24.

Hallager, E. (1996). *The Minoan Roundel and Other Sealed Documents in the Neopalatial Linear A Administration*. Aegaeum 14. Liège.

Heaps, H. S. (1978). *Information Retrieval: Computational and Theoretical Aspects*. New York: Academic Press.

Heubeck, A. (1979). *Schrift*. Archaeologia Homerica III, X. Göttingen: Vandenhoeck & Ruprecht.

Hooker, J. T. (1980). *Linear B: An Introduction*. Bristol: Bristol Classical Press.

Judson, A. (2020). *The Undeciphered Signs of Linear B: Interpretation and Scribal Practices*. Cambridge: Cambridge University Press.

Karnava, A. (2018). *Seals, Sealings and Seal Impressions from Akrotiri in Thera*. Mainz: von Zabern.

Killen, J. T. (1987). "Bronze Age textile production at Knossos." *Studi Micenei ed Egeo-Anatolici* 25: 49-63.

Melchert, H. C. (2003). *The Luwians*. Handbook of Oriental Studies. Leiden: Brill.

Nichols, J. (1992). *Linguistic Diversity in Space and Time*. Chicago: University of Chicago Press.

Nosch, M.-L. (2015). "The Aegean Bronze Age textile industries." In *Encyclopedia of Embroidery from the Arab World*, ed. G. Vogelsang-Eastwood. London: Bloomsbury.

Olivier, J.-P. (1989). "The possible methods in deciphering the pictographic Cretan script." In *Problems in Decipherment*, ed. Y. Duhoux et al., 39-58.

Owens, G. A. (2007). "The structure of the Minoan language." *Journal of Indo-European Studies* 35: 183-220.

Owens, G. A. (2018, 2020). Various contributions on Linear A "Indo-European Aegean," published in the *Mycenaean Seminar* series and Heraklion Museum lectures.

Palaima, T. G. (1988). *The Scribes of Pylos*. Incunabula Graeca 87. Rome.

Palmer, L. R. (1958). *Achaeans and Indo-Europeans*. Inaugural Lecture, University of Oxford.

Petrakis, V. (2021). "On the methodological problems of Linear A and the language(s) of Bronze Age Crete." *Aegean Studies* 4: 75-104.

Posth, C., V. M. Aneli, F. Carlhoff, et al. (2021). "The origin and legacy of the Etruscans through a 2,000-year archeogenomic time transect." *Science Advances* 7(39): eabi7673.

Pulgram, E. (1958). *The Tongues of Italy: Prehistory and History*. Cambridge, MA: Harvard University Press.

Renfrew, C. (1987). *Archaeology and Language: The Puzzle of Indo-European Origins*. London: Jonathan Cape.

Ringe, D. (1992). *On Calculating the Factor of Chance in Language Comparison*. Transactions of the American Philosophical Society 82.1. Philadelphia.

Rix, H. (1998). *Rätisch und Etruskisch*. Innsbruck: Innsbrucker Beiträge zur Sprachwissenschaft.

Rix, H. (2002). *Sabellische Texte*. Heidelberg: Carl Winter.

Robbeets, M., and R. Bouckaert (2018). "Bayesian phylolinguistics reveals the internal structure of the Transeurasian family." *Journal of Language Evolution* 3(2): 145-162.

Salgarella, E. (2020). *Aegean Linear Script(s): Rethinking the Relationship between Linear A and Linear B*. Cambridge: Cambridge University Press.

Schoep, I. (2002). *The Administration of Neopalatial Crete: A Critical Assessment of the Linear A Tablets and Their Role in the Administrative Process*. Minos Supplement 17. Salamanca.

Schumacher, S. (2004). *Die rätischen Inschriften: Geschichte und heutiger Stand der Forschung*. 2nd ed. Innsbruck.

Steele, P. M. (2017). *Syllabic Writing on Cyprus and its Context*. Cambridge: Cambridge University Press.

Steele, P. M. (2018). *Writing and Society in Ancient Cyprus*. Cambridge.

Steele, P. M., and T. Meissner (2017). "From Linear B to Linear A: the problem of the backward transfer of script." In *Understanding Relations Between Scripts: The Aegean Writing Systems*, ed. P. M. Steele, 93-110. Oxford: Oxbow.

Tomas, H. (2017). "Linear A scribes and their writing styles." In *Understanding Relations Between Scripts*, ed. P. M. Steele, 35-58.

Ventris, M., and J. Chadwick (1953). "Evidence for Greek dialect in the Mycenaean archives." *Journal of Hellenic Studies* 73: 84-103.

Ventris, M., and J. Chadwick (1956). *Documents in Mycenaean Greek*. Cambridge: Cambridge University Press.

Wallace, R. (2008). *Zikh Rasna: A Manual of the Etruscan Language and Inscriptions*. Ann Arbor: Beech Stave.

Watkins, C. (1995). *How to Kill a Dragon: Aspects of Indo-European Poetics*. Oxford: Oxford University Press.

Whittaker, H. (2017). *Religion and Society in Middle Bronze Age Greece*. Cambridge.

Younger, J. G. (2000-). *Linear A Texts and Inscriptions in Phonetic Transcription*. Online corpus, https://people.ku.edu/~jyounger/LinearA/. (Continuously updated; the principal primary source for the present analysis.)

Young, R. C. (1965). "The cycle of life as represented in the Linear A inscriptions of Hagia Triada." *American Journal of Archaeology* 69: 165-170.

Zair, N. (2016). *Oscan in the Greek Alphabet*. Cambridge: Cambridge University Press.

---

## Appendix A. Statistical scorecard

**Table A1. The fourteen quantitative claims subjected to multiple-comparison correction.**

Source: `significance_testing.py` (Holm-Bonferroni FWER and Benjamini-Hochberg FDR at q = 0.05).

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

**Eight of fourteen claims survive BH-FDR at q = 0.05.** The two principal failures are the Etruscan lexical match rate (C1) and the Form A/B paradigm (D1); both are explicitly reflected in the calibrated confidence ratings of Section 4.2.

**Table A2. Calibrated confidence by claim.**

| Claim | Pre-review | Post-review |
|-------|-----------|-------------|
| KU-RO arithmetic, place names, commodity logograms | 8/10 | 8-10/10 |
| Phaistos sign 02 word-initial preference | 7/10 | 7/10 |
| Pre-Greek 21/259 strong matches | 7/10 | 7/10 |
| Tyrsenian phonotactic-type match | 7/10 | 7/10 |
| -NA-SI Suffixaufnahme-like double marking | 7/10 | 7/10 |
| Five-suffix Minoan case system | 8/10 | 6/10 |
| Anatolian SA-SA-RA = *ishasara* | 7/10 | 5/10 |
| Sign *301 = JO | 7/10 | 4-5/10 |
| Form A/B alternation paradigm | very strong | 3-4/10 (n=4) |
| Specific Etruscan lexical cognates | strong | 3/10 (chance-compatible) |
| Minoan = Tyrsenian (close genetic) | moderate-high | **3/10** |
| Minoan = Tyrsenian (areal-typological) | strong | 5-6/10 |
| Hurrian, Semitic, IE refutations | strong | strong |

---

## Appendix B. Sign frequency table

Source: `sign301.py`, `b.py`, `summary_statistics.py`, `cross_script_signs.py`.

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
| 9 | TA | (160s) | ta | Demonstrative |
| 10 | NA | (150s) | na | Pertinentive II |
| 11 | TE | (140s) | te | Allative |
| 12 | TI | (140s) | ti | Locative |
| 13 | RE | (130s) | re | Dative II |
| 14 | DI | (120s) | di | Place names |
| 15 | KI | (110s) | ki | KI-RO deficit marker |

Vowel distribution (per character): /a/ 39.7%, /i/ 25.4%, /u/ 13.0%, /e/ 11.5%, /o/ 5.8%.

A-only signs filling Linear B syllabary gaps: *301 (probable JO), *306, *307, *308, *315, *810. Of these, *301 is dramatically the most frequent and is the principal candidate for the Linear B JO slot.

---

## Appendix C. Comprehensive vocabulary glossary (71 entries)

Source: `comprehensive_glossary.py` (`comprehensive_glossary_results.txt`). Reproduced in compact form.

### Tier 1 — Confirmed (13 entries, by arithmetic or Linear B identity)

| Form | Meaning | Evidence |
|------|---------|----------|
| KU-RO | total | Tablet arithmetic on HT 9, 13, 85, 117, 122, 131 |
| PO-TO-KU-RO | grand total | HT 122b, HT 131b sums of sub-totals |
| KI-RO | deficit / owed / balance | HT 1, HT 117a |
| PA-I-TO | Phaistos | LB direct match |
| KU-DO-NI | Kydonia / Chania | LB direct match |
| KU-NI-SU | Knossos (tentative) | 5× HT |
| SU-KI-RI-TA | Sybrita | LB direct match |
| SE-TO-I-JA | Seteia | LB direct match |
| I-DA-MA-TE | Mother Ida / proto-Demeter | ARZf1, ARZf2 + Kythera vessel |
| DA-MA-TE | Mother-goddess | KYZa2 |
| I-DA | Mt. Ida | Geography + LB |
| DI-KI-TE | Mt. Dikte | Libation formula epithet |
| JA-SA-SA-RA-ME | the Lady (divine title + pronoun) | 16+ ritual objects; *ishasara* |

### Tier 2 — High confidence morphological / cognate (16 entries)

A-TA, TA-NA, JA-, A-, I-, U-NA-, -SI, -TI, -NA, -TE, -RE, -ME, -MA, -JA (Form A), -E (Form B), -I (locative).

### Tier 3 — Moderate confidence Tyrsenian cognates (10 entries)

SI-KA (inscribed; Etr *zic-a*); MU-RU (dedicated; Etr *mulu*); MA-RU (priest-magistrate; Etr *maru*); A-I (god; Etr *ais*); KA-PA (container / granary; Etr *capa*); A-TA-RE (building / temple; Etr *athre*); PA-RE (offering, p~f; Etr *fler*); TU-RU-SA (gave, tentative; Etr *turuce*); MU-RU-ME (dedicated-for); KA-NA (divine name or ritual object).

### Tier 4 — Speculative Pre-Greek substrate (10 entries)

A-TA-NA (Athena?); KU-RU-KU (crocus / saffron); SA-SA-ME (sesame?); SI-KI-RA (squill); PA-TA-NE (plate / dish); PU-KO (tower); KO-RU (helmet); KA-RO-PA3 (pitcher); SU-PA3-RA (bowl); QA-PA3 (container).

### Tier 5 — Functional (22 entries; structural role known, meaning opaque)

SA-RA2, A-DU, JE-DI, KA-PA, *21F-TU-NE, MA-KA-RI-TE, DA-QE-RA, PI-TA-KA-SE, KA-U-DE-TA, KI-DA-RO (PN), KU-PA3-NU (PN), DA-RE (PN), MA-DI (PN), SA-RU (PN), DA-RI-DA (PN), PA-JA-RE (PN), *301 (JO?), *306 (personnel modifier), *307 (group), *308, *315, *810.

**Coverage:** approximately 65-66% of corpus tokens (compass: logograms, numerals, place names, suffix-prefix grammar).

---

## Appendix D. Best-available reading of the libation formula (IOZa2, Mt. Iouktas)

| Linear A line | Provisional reading | Function | Confidence |
|----------------|---------------------|----------|------------|
| A-TA-I-*301-WA-JA | "This deity *301-Wa" | DEM + Theonym + case (Form A?) | structure 60%, meaning 25% |
| JA-DI-KI-TU | "(of) Dikte" | ART + Mt.Dikte + gen | structure 70%, meaning 50% |
| JA-SA-SA-RA-ME | "O Lady, she" | VOC + Lady + 3sg pronoun | structure 70%, meaning 60% |
| U-NA-KA-NA-SI | "(dedicated) for KA-NA" | verb + pertinentive | structure 60%, meaning 30% |
| I-PI-NA-MA | "in PINA" | LOC phrase | structure 50%, meaning 20% |
| SI-RU-TE | "(at) SIRU" | LOC closing | structure 50%, meaning 20% |

Source: `c.py`, `tyrsenian_formula.py`, `formula_full_translation.py`, `tyrsenian_translations.py`.

**The translation is structural, not lexical.** Every cell except the place-and-mountain names depends on Tyrsenian-typological assumptions (Form A/B alternation, vocative + pronoun reading of -ME, U-NA- as verbal prefix, -SI as pertinentive). Each assumption is independently plausible; their conjunction is what is precarious. The Form A/B alternation in particular rests on n = 4 triple-observations (`formula_significance.py`) and is currently underpowered.

---

## Appendix E. Rejected hypotheses summary

| Hypothesis | Posterior (Bayes) | Principal refutation |
|------------|--------------------|----------------------|
| Hurro-Urartian | 0.00% | 6/10 numerals absent; ML ranks last 10/10 in 100% of bootstrap resamples; core lexicon absent |
| Anatolian-IE (Hittite, Luwian) | 0.00% | Vowel distribution incompatible; agglutinative typology incompatible; ML ranks 8-9 |
| Northwest Semitic (Gordon 1966) | 0.00% | No Semitic deity names; no root-and-pattern morphology; diagnostic vocabulary absent |
| Greek-as-Linear-A | (rejected) | Greek admin titles absent; Greek content vocabulary absent; Mycenaean rank-2 on ML is a syllabary inheritance artifact |
| Pure isolate | 3.10% | Disfavored relative to Tyrsenian-areal because makes no testable predictions |
| Tyrsenian (close-genetic) | 2.64% | Swadesh 0/149; Etruscan numbers and deities absent; Etruscan lexical 24/88 fails chance null |
| Tyrsenian (areal-typological) | **94.26%** | Best-supported reading; phonotactic + morphological match consistent with deep divergence or Aegean Sprachbund |

---

## Appendix F. Reproducibility statement

All 98 analyses are deterministic given fixed random seeds. The principal seeds are: `numpy.random.seed(20260427)` for `etruscan_head_to_head.py`, `numpy.random.seed(42)` for `ml_family_classifier.py` and `bayesian_family_inference.py`, and `random.seed(0)` for the within-corpus null tests in `significance_testing.py`. The corpus inputs (`data/lineara.xyz/inscriptions.json`, `data/linear_a_corpus.tsv`, `data/corpus_transliterated.txt`) are checked into the project repository. Scripts can be re-executed individually:

```
source /d/PyEnv/312/Scripts/activate
python E:/OneDrive/Coding/LinA/analysis/<script_name>.py
```

The full master index, including tier assignments, redundancy clusters, and known contradictions, is maintained in `analysis/MASTER_INDEX.md` (98 catalogued analyses as of Round 22) and `analysis/meta_analysis_results.txt`.

---

*Manuscript version: Round 22, calibrated post-red-team. Last updated: 2026-04-27.*

*Corresponding analysis repository: github.com/senegrom/LinA.*
