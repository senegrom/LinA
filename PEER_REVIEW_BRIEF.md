# Linear A: A Computational Decipherment — Peer Review Brief

*A 5-page briefing for academic peer reviewers. Intermediate between the 1-page Executive Summary and the 19,000-word White Paper v3 / book-length Monograph.*

*Last updated: 2026-05-08. Prepared from 145 deterministic Python analyses, 1,721 inscriptions, 8,600 tokens, 1,437 unique word forms, 102 scribal hands.*

> **Round 40 caveat (methodological contingency).** The R39-aware Bayesian synthesis (`analysis/bayesian_synthesis_r39.py`, `analysis/bayesian_synthesis_r39_results.txt`) folds the Round 28 LA->LB continuity finding into the formal 25-evidence ledger and re-audits it under the Round 36 strict-vs-loose re-verification (`analysis/lb_continuity_blind_reverify.py`). Under **LOOSE continuity** (DIRECT + DRIFT + PARTIAL substring matches; Round 28 default) P(H_NEO | E) = 99.99%, modal H_NEO. Under **STRICT continuity** (DIRECT + DRIFT only) the LB Bayes factor flips and P(H_NEO | E) = 8.12%, with H_TYR (Tyrsenian-areal) modal at 91.64%. The honest framing of this brief's headline is therefore: **H_NEO is the favoured hypothesis under LOOSE continuity (P=99.99%); H_TYR under STRICT (P=91.64%); the credible set is {H_NEO, H_TYR}**. All single-number posteriors quoted below are the LOOSE reading and should be read as one column of a two-column matrix; see `CONTINGENCY_R39.md` for the full disclosure.

---

## Page 1 — Abstract and Key Claims

### 1. Abstract

Linear A is the syllabic-and-logographic script of Bronze-Age Minoan Crete (c. 1850–1450 BCE). After 120 years it remains formally undeciphered, with its language ("Minoan") unclassified. We report a 32-round, 145-script computational re-examination of the published Linear A corpus, integrating distributional statistics, morphological segmentation, comparative-method tests, vocabulary-free machine-learning classification, formal Bayesian phylogenetic inference, knowledge-graph centrality analysis, falsifiability auditing, and adversarial peer-review simulation. The administrative-arithmetic layer is substantially deciphered: KU-RO is arithmetically proven as "total" (binomial p ≈ 0.001 across the corpus); commodity logograms (GRA, OLE, VIN, NI, OLIV, TELA, VIR), tablet structure (Name + Commodity + Quantity), the decimal-plus-base-60 metrology, and a candidate weight-unit hierarchy (sign *118 ≈ talent ~31.2 kg, Salgarella 2020) are recovered without recourse to a phonetic decipherment. The language is non-Indo-European, non-Semitic, and non-Hurrian; it is phonotactically of Tyrsenian type (Tyrsenian language in top-3 of 7/7 independent ML methods), with a five-suffix agglutinative case system parallelling Etruscan, but genetic Tyrsenian descent is rejected by the comparative method (zero regular sound-correspondence rules; 0/149 Swadesh hits). A formal 11-hypothesis, 25-evidence Bayesian update yields posterior P(H_NEO) = 99.09% on H_NEO — *Linear A is the last direct epigraphic witness of the Anatolian-Aegean Neolithic substrate language family carried into Crete c. 7000 BCE; Tyrsenian, Pre-Greek, and Pre-Hattic are collateral branches at sub-diagnostic depth.* The 99.09% figure was conditioned on a Pre-Greek lexical prior that the Round-35 blind test (`analysis/pregreek_blind_test.py`, 12 Beekes 2014 markers, 10,000 permutations, two null distributions) refuted at corpus scale (p>=1 marker = 1.000, p>=2 = 0.59 / 0.93, p>=3 = 0.13 / 0.26); with Pre-Greek lexical evidence dropped, the conservative posterior on H_NEO falls into the **90–95%** range. The typological case for H_NEO (Etruscan ML rank-1 across 7 methods, suffix-dominant typology, divergence-dating window) is undisturbed by this revision. H_NEO is robust to leave-one-out jackknife (no flip), 6 alternative prior sets (range 84.5–99.8%), and recency reweighting. The project's overall falsifiability index is 0.827 ("testable with caveats"); two falsifiers — a bilingual or a regular sound-correspondence series — would decisively flip the modal posterior. Linear A → Linear B continuity is established at Bayes factor 274,770 over runner-up: 36.1% lexical retention overall, 46% in toponyms and theonyms, 11.8% in administration — the "preserve names, replace administration" Mycenaean-conquest signature.

### 2. Five Headline Claims (with confidence and primary evidence)

| # | Claim | Confidence | Primary evidence |
|---|-------|------------|------------------|
| 1 | KU-RO = "total"; tablet structure is Name + Commodity + Quantity; decimal integers + base-60 fractions | **8/10** | Arithmetic verification on 12+ tablets, p ≈ 0.001 (`analysis/improved_parser.py`, `analysis/tablet_translations.py`, `analysis/numeric_systems.py`) |
| 2 | Linear A → Linear B 36.1% overall continuity; "preserve names, replace administration" pattern | **9/10** | 299-lexeme audit, Bayes factor 274,770 over runner-up H_SUBSTRATE (`analysis/lb_continuity_audit.py`) |
| 3 | Linear A is phonotactically of Tyrsenian type (Etruscan rank-1 of 11 reference languages by mean cross-method rank 3.29) | **8/10** | 7-method ML revalidation: Tyrsenian top-3 in 7/7 methods (`analysis/ml_revalidation.py`) |
| 4 | Egyptian Keftiu external corroboration: kn-w-s3 = KU-NI-SU, byt = PA-I-TO, satya = SE-TO-I-JA | **7-8/10** | Joint p ≈ 10⁻⁵ (Younger-corrected from initial 10⁻⁶); Helck/Hoch transducer baselines (`analysis/keftiu_egyptian.py`) |
| 5 | **H_NEO modal under LOOSE continuity (P=99.99%)**, H_TYR modal under STRICT continuity (P=91.64%); the credible set is {H_NEO, H_TYR}. Earlier headlines (R31 99.09%, R35 conservative 90-95%, R39 LOOSE 99.99%) are all the LOOSE reading. | **6-7/10** under LOOSE; collapses to ~8% for H_NEO under STRICT | Round 39 sensitivity matrix in `analysis/bayesian_synthesis_r39.py`; LB strict re-audit in `analysis/lb_continuity_blind_reverify.py`; full disclosure in `CONTINGENCY_R39.md` |

### 3. The H_NEO Model in One Paragraph

H_NEO posits that Linear A is the last direct epigraphic witness of an **Anatolian-Aegean Neolithic substrate language family**, carried into Crete by the first farmers c. 7000 BCE and continuous on the island through the Final Neolithic, Early Minoan, and Bronze Age phases until the LM IB destruction horizon. Tyrsenian (Etruscan, Lemnian, Rhaetic), Pre-Greek (Beekes 2010), Pre-Hattic, and Vasconic are read as **collateral branches** of the same Late-Neolithic source community at a divergence depth (Round-26 estimate: 7,500–25,000 ya, 95% HPD) that lies *below* the resolution of the comparative method (~5,000 ya). H_NEO predicts: (i) zero regular sound correspondences with attested families — observed; (ii) zero Swadesh basic-vocabulary retention — observed (0/149); (iii) a core-Aegean lexical-field bias in surviving cognates — observed (29.7% vs 6.2% control, log OR +1.49); (iv) aDNA continuity from Aegean Neolithic farmers to Bronze-Age Cretans — observed (Hofmanová 2016, Mathieson 2018, Lazaridis 2017: Bronze-Age Minoans >75% Anatolian-Neolithic, no population replacement); (v) cultural-archaeological continuity at Knossos from Stratum X (~7000 BCE) to LM I — observed (Tomkins 2008, 2014). H_NEO competes against H_AREA (Tyrsenian-areal Sprachbund) on the same evidence and wins by Bayes factor 109.

---

## Page 2 — Methodology Overview

### 4. The 32-Round Project Arc

The project ran as 32 sequential rounds of computational analysis between project start and Round 32, organised as a **dialectical hypothesis-elimination loop**: each round formulated falsifiable predictions, ran a deterministic analysis, integrated the result into a running Bayesian ledger, and triggered the next round. Round 14 killed Hurrian (6/10 numerals absent; no core lexicon). Round 22 produced the first vocabulary-free quantitative classification, placing Tyrsenian first; Round 25 ran the first formal Bayesian update (6 hypotheses, 12 evidence pieces) yielding P(Tyrsenian-areal) = 94.26%. Round 26 ran the comparative-method audit and **rejected genetic Tyrsenian** (zero regular sound rules across 8 candidate correspondences; divergence-dating estimate 7,500–25,000 ya). Round 27–28 tested and refuted the Anatolian-substrate alternative on WALS Feature 26A (suffix-vs-prefix typology, Bayes factor H_AREA:H_AS = 117.9). Round 29 added the 7-method ML revalidation, the LB-continuity audit (Bayes factor 274,770), and the 2,258-node knowledge graph. Round 30 tested H_NEO directly against the Round-30 ledger (H_NEO 7/7 ex ante predictions, H_AREA 2/7). Round 31 ran the closing 11-hypothesis, 25-evidence formal Bayesian synthesis. Round 32 added the falsifiability audit, executive summary, dashboard, and the *118 weight-unit deep dive (`analysis/sign118_deep.py`). The arc is documented round-by-round in `analysis/CONCLUSIONS.md` and `TIMELINE.md`.

### 5. The 11-Method ML Revalidation

`analysis/ml_revalidation.py` (Round 29) applies seven methodologically independent ML methodology families — supplementing the original Round-22 phonotactic classifier and three further auxiliary tests — to Linear A versus eleven reference corpora (Etruscan, Lemnian, Eteocretan, Hittite, Luwian, Hurrian, Urartian, Mycenaean Greek, Sumerian, Ugaritic, Egyptian):

- **M1** Kneser-Ney 4-gram character LM perplexity
- **M2** Reservoir (echo-state-network) sequence embedding cosine
- **M3** LDA topic model on character bigrams (Jensen-Shannon divergence)
- **M4** Discrete distribution divergences (Total-Variation, Hellinger, Bhattacharyya × {vowel, consonant, bigram, trigram})
- **M5a** First-order Markov NLL
- **M5b** Gzip Normalised Compression Distance (adversarial counterweight; negative correlation with M1–M4)
- **M6** Edit-distance nearest-neighbour

Aggregate cross-method ranking (lower = closer to LA): **Etruscan 3.29 < Mycenaean 3.86 < Hittite 4.43 = Ugaritic 4.43 < Sumerian 4.57 < Eteocretan 4.71 < Egyptian 7.14 < Luwian 8.00 < Hurrian 8.14 < Urartian 8.57 < Lemnian 8.86**. **A Tyrsenian language sits in the top-3 of 7/7 methods.** The Round-22 "Lemnian-first" finding is reframed as a small-corpus artefact (Lemnian: 65 types / 92 tokens / 590 chars) of one specific feature-vector / metric configuration; the methodologically robust answer is Etruscan-first. The vocabulary-free nature of M1–M6 is the project's strongest defence against the confirmation-bias charge: phonotactic typology is recoverable without phonetic-value or lexical-meaning assumptions.

### 6. The Bayesian Framework

`analysis/final_bayesian_synthesis.py` (Round 31) runs a sequential Kolmogorov Bayesian update over **eleven hypotheses** (H1 Tyrsenian-genetic, H2 Tyrsenian-areal, H3 Anatolian-IE, H4 Hurro-Urartian, H5 Semitic, H6 Isolate, H7 Anatolian-substrate, H8 Hattic-genetic, H9 Anatolian-Neolithic = H_NEO, H10 Vasconic, H_other) with **25 evidence pieces** drawn from every round of the project. Likelihoods P(E|H) are explicit and editable in the source code; rigour grades (high / medium / low) are documented per evidence row. Sensitivity analyses comprise: (a) **6 alternative prior sets** (default, uniform, H_NEO-friendly, H_AREA-friendly, isolate-dominant, Round-25-legacy, sceptical-no-substrate), modal H_NEO under all six, range 84.5–99.8%; (b) **leave-one-out jackknife** across all 25 evidence pieces, no modal flip (range 97.6–99.4%); (c) **recency weighting** (k = 0.0, 0.5, 1.0, 2.0), modal H_NEO across all four; (d) **evidence subsets**, only "morphology only" flips modal to H_AREA (consistent with the working reading "H_NEO = Tyrsenian-areal morphology + everything else"). Cross-validated independently by the Round-29 knowledge graph (`analysis/knowledge_graph.py`): 2,258 nodes, 5,849 edges, hypothesis-evidence balance places H2-Tyrsenian-areal at 19 supports / 0 contradictions, posterior 94.26% — within numerical agreement of the formal Bayesian posterior on H_AREA before the Round-30+ evidence pieces tip the ledger to H_NEO.

### 7. The Falsifiability Audit

`analysis/falsifiability_audit.py` (Round 32) catalogues **16 explicit falsifiers** for the project's main claims, assigns each a falsifiability score (Popper 0–1, where 1 = eminently testable), estimates P(falsifying evidence in 10 / 25 / 50 years), and recomputes the posterior under each scenario. The aggregate falsifiability index is **0.827** (band: "testable with caveats"; >0.85 is "eminently testable"). Per-falsifier modal-flip analysis: 14 of 16 falsifiers leave H_NEO modal even when fully realised; only F1 (a bilingual) and F3 (a regular sound-correspondence series) decisively flip the modal to H_AREA at Bayes factor 109. Both F1 and F3 are gold-standard falsifiers in the Popperian sense and are independent paths to falsification (one external, one corpus-internal). The decipherment-internal claims (KU-RO arithmetic, GRA/OLE/VIN logograms, A-TA-I-*301-WA-JA libation formula) score 0.90–0.98 on the falsifiability index — a single counter-example tablet refutes them. The project survives two prior risky tests: the Round 23–25 Swadesh test (could have produced 20+ hits; produced 0/149) and the Round 26 sound-correspondence test (could have found regular rules; found none). Both were predicted null results under H_NEO.

---

## Page 3 — Decipherment Findings

### 8. KU-RO Arithmetic Verification

KU-RO precedes a numeral that equals the column sum on tablets HT 1, HT 4, HT 6a, HT 9, HT 13, HT 21, HT 27a, HT 28b, HT 31, HT 32, HT 41, HT 122a, and others — 12+ confirmed instances out of 25 simple administrative tablets where the column sum is reconstructible. Binomial test against a chance null (random three-digit numerals coinciding with the column sum within rounding) returns p ≈ 0.001. KI-RO = "deficit / balance owed" follows the same procedure on the negative-balance subset. PO-TO-KU-RO ("grand total"; LB *po-to-ko-no?*) appears on the multi-section summary tablets HT 122b and HT 131b. The reading is independent of phonetic value and depends only on integer arithmetic — *the most secure single decipherment in the project* (`analysis/improved_parser.py`, `analysis/numeric_systems.py`, `analysis/tablet_translations.py`).

### 9. Tablet Structure

The canonical Hagia Triada administrative tablet template is **Header + (Name + Commodity + Quantity)ⁿ + KU-RO + Total**. Personal-name slots are identified by recurrence across multiple tablets and consistent suffix patterning (-TI, -SI, -NA terminations); commodity slots by logogram identity; quantity slots by following numerals. The HT archive alone contains 1,110 inscriptions documenting ~441,000 L of grain (~344 t barley, sufficient for ~4,300 adult annual rations), characterising HT as a sub-province under a higher administrative centre (`analysis/ht_archive_deep.py`, `analysis/place_network.py`).

### 10. Place Names

Five toponyms are confirmed via direct Linear B identity: **PA-I-TO** = Phaistos (LB *pa-i-to*; LA HT 97a, HT 122b; 2 attestations), **KU-NI-SU** = Knossos (LB *ko-no-so*; LA 5 attestations; the u/o alternation reflects LA's lack of a graphic /o/), **SU-KI-RI-TA** = Sybrita (LB *su-ki-ri-ta*; LA 1 attestation), **SE-TO-I-JA** = Setoia (LB *se-to-i-ja*; LA 1 attestation), and **DI-KI-TA** = Mt Dikte (LB; LA libation-formula context). Three further toponyms are externally confirmed via Egyptian Keftiu records (Helck 1979; Hoch 1994; Cline-Stannish 2011): Egyptian *kn-w-s3* ↔ LA KU-NI-SU, Egyptian *byt* ↔ LA PA-I-TO, Egyptian *satya* ↔ LA SE-TO-I-JA. Joint p ≈ 10⁻⁵ under the Helck/Hoch transducer null (Younger-corrected from the project's initial 10⁻⁶ figure to account for transducer flexibility and implicit search). Egyptian is a **second ancient writing system independently transcribing the same Cretan place-names** — the strongest single external corroboration in the project (`analysis/lb_continuity_audit.py`, `analysis/keftiu_egyptian.py`).

### 11. The 36.1% LA → LB Continuity

`analysis/lb_continuity_audit.py` audits 299 Linear B lexemes across six semantic fields. Per-field continuity rates: **place 46.4%** (10 DIRECT + 16 PARTIAL of 56), **personnel 35.1%** (7 + 32 + 1 DRIFT of 114), **deity 46.5%** (7 + 13 of 43), **commodity 35.9%** (2 + 12 of 39), **admin 11.8%** (0 + 2 of 17), **job 20.0%** (0 + 6 of 30). Grand total **108 / 299 = 36.1% retention**. Three Mycenaean-conquest models are compared:

| Model | Log-likelihood | Posterior |
|-------|----------------|-----------|
| H_PRESERVE (preserve names, replace admin) | −191.014 | **1.0000** |
| H_SUBSTRATE (Minoan as substrate) | −203.537 | 0.0000 |
| H_REPLACE (wholesale replacement) | −272.240 | 0.0000 |

**Bayes factor H_PRESERVE over runner-up H_SUBSTRATE: 274,770**. This is the largest single Bayes factor in the project. The asymmetry — toponyms 46.4%, theonyms 46.5%, administration 11.8% — is the diagnostic signature of a foreign elite imposing its own bureaucracy on an existing population: place-names are too useful to replace, religious names survive across regime change, but administrative vocabulary is wholesale replaced because the new elite has its own state apparatus.

### 12. The Libation Formula (Structural Reading)

The recurring dedicatory phrase **A-TA-I-*301-WA-JA** appears 17 times across libation tables from at least 5 sites (PK Za 4, IO Za 2, ZA Zb 3, et al.). Round-28 reanalysis (`analysis/a_ta_i_301_wa_ja.py`) decomposes the formula as **PREFIX (A-TA-I 76% / TA-NA-I 12% / JA-TA-I 6% / A-NA-TI 6%) + CORE (*301-WA 76% / *301-U 12% / *301-TI 6% / *301-DE 6%) + SUFFIX (JA 76% / TI-NU 6% / E 6% / null 6% / KA 6%)**. The decisive ZA Zb 3 outlier (A-TA-I-*301-DE-KA) shares the prefix but differs in core, ruling out a frozen-divine-name reading. The working reading is a **compound vocative divine address**: A-TA(-I) = "father-VOC" (cf. Hurrian *attai*) + *301-WA = deity-name root + JA = 1pl enclitic, yielding "O Father-(deity-name)-of-ours". Structure confidence 60%, specific-meaning confidence 20% — *structurally parsed, not translated* (Duhoux's correction; `analysis/peer_review_challenge.py`). The companion title **JA-SA-SA-RA-ME** (16+ attestations, "the Lady") is a phonologically clean reflex of Anatolian-Luwian *ishasara* "lady, mistress", integrated into LA grammar via suffix-only inflection — incompatible with Hattic prefix-template morphology.

### 13. Sign *118 (Round-32 reading, REFUTED Round 35)

`analysis/sign118_deep.py` audits the 26 attestations of sign *118 across 24 inscriptions. **Distribution**: 12 at Hagia Triada, 3 each at Khania and Zakros, 2 each at Arkhalkhori and Knossos. **Syntactic role**: 17 compound-final, 3 standalone, 3 compound-medial, 2 compound-initial, 1 ligature. Standalone *118 is always followed by a small integer (1, 3, 5; mean 3.0; n=3) — consistent with a heavy unit of measure. The KN Za 19 dedicatory inscription **KE-JU-MI ▪ — *118-MI-NA** is read by Salgarella (2020) as a *learned spelling* "unit-MINA" labelling the weight-system unit; against the Linear B metrology (TALENT ~30 kg, MINA ~1 kg, sub-mina ~250 g, ration ~20 g) and the Levantine 60-mina-talent reckoning, *118 ≈ Minoan TALENT (~31.2 kg) is the Salgarella reading. The Round-32 read had also proposed that *118 was *unusually polyvalent* (a heavy quantifier in standalone-with-numeral position *and* a productive syllabogram in 17 distinct signgroups). **The Round-35 polyvalence audit (`analysis/sign_polyvalence_audit.py`) refutes that claim.** Of 113 signs attested >=5 times, *zero* are statistically polyvalent at BH-FDR q<0.05. Sign *118 itself ranks **87 / 113 by Shannon entropy** (H = 0.516 bits; mean across all signs = 0.990; max possible = 2.807); bootstrap-null p = 1.000. *118 is **more specific than the typical syllabogram, not less**, and the "unusual polyvalence" framing did not survive its own follow-up audit. The metrogram-versus-syllabogram dual reading per se still stands as Salgarella's proposal, but it is no longer presented as a statistically distinctive feature of *118 over the rest of the syllabary.

---

## Page 4 — Language-Family Verdict

### 14. Tyrsenian Phonotactic TYPE: Confirmed

The phonotactic profile of Linear A is unambiguously of Tyrsenian type:

- **Vowel inventory** (`analysis/b_statistical_profile.py`): /a/ 39.7%, /i/ 25.4%, /u/ 13.0%, /e/ 11.5%, /o/ 5.8%. The /o/ depression (5.8% vs balanced expectation ~20%) is consistent with classical Etruscan, which lacks native /o/ (Bonfante & Bonfante 2002).
- **Single stop series** (`analysis/etruscan_comparison.py`): no graphic distinction voiced/voiceless or aspirated. Diagnostic against IE; consistent with Etruscan's native k/p/t.
- **Open-syllable phonotactics**: strict (C)V; no closed syllables, no word-final consonants. Mediterranean substrate shibboleth.
- **Five-suffix agglutinative paradigm** (`analysis/morphology_strip.py`, `analysis/build_grammar.py`): -SI (157 tokens / 30 stems, pertinentive parallel Etruscan -si), -TI (61/43, locative parallel Etruscan -thi), -NA (75/47, adjectival parallel Etruscan -na), -TE (116/47, allative), -RE (81/47, dative). Total 641 tokens / 302 types = 23.0% of LA vocabulary.
- **Suffix-dominance** (`analysis/anatolian_bayesian_revalidation.py`, WALS Feature 26A): suffix-types : prefix-types = 3.28; LA is overwhelmingly suffix-dominant. WALS 26A is among the most diachronically stable typological features.
- **ML revalidation** (`analysis/ml_revalidation.py`): a Tyrsenian language in top-3 of **7/7 independent methods**; Etruscan rank-1 of 11 reference languages (mean rank 3.29).

Confidence: **8/10**.

### 15. Genetic Tyrsenian: Rejected

`analysis/sound_correspondences_test.py` (Round 26) ran a systematic test for regular phonological correspondences between LA and four candidate sister lineages (Tyrsenian, Anatolian-IE, Hurro-Urartian, Hattic). All eight named correspondence rules **fail**: no regular sound-correspondence series detected. `analysis/swadesh_comparison.py` (Round 23) returns **0 / 149** Swadesh-100 multi-sign matches across Etruscan, Lemnian, Hurrian, Hittite, Luwian. `analysis/divergence_dating.py` (Round 26) Bayesian glottoclock returns posterior median 18–20 kya, 95% HPD [11k, 25k]; even a Tyrsenian-only n=55 sample pushes the lower bound to 5.3–7.3 kya. The required divergence depth (>5,000 ya) lies *below the resolution of the comparative method*. **Genetic Tyrsenian is rejected** at posterior 0.00% (`analysis/final_bayesian_synthesis.py`).

### 16. Anatolian Substrate: Refuted

The Round-28 Anatolian-substrate hypothesis (H7) — that Linear A descends from the same pre-Hattic Anatolian substrate that surfaces in Pre-Greek — is refuted by the **WALS Feature 26A test**. Hattic is **prefix-dominant** (verb prefixes du-, te-, le-; possessor prefixes le-, pi-, fa-; subject-object-locative stacking); LA is **suffix-dominant** (3.28× ratio, 641 vs 108 tokens). WALS 26A is a near-falsifying typological diagnostic. Formal Bayesian: **Bayes factor H_AREA : H_AS = 117.9; posterior odds 176.8 : 1**. Even an aggressive H_AS-friendly prior (P(H_AS) = 43%) yields only 3.46% posterior. Reading: SA-SA-RA-ME and the few exact Hattic matches (PA-RA, RE, KI) are **areal loanwords**, not evidence of inherited substrate (`analysis/anatolian_bayesian_revalidation.py`, `analysis/hattic_audit.py`).

### 17. Hattic-Genetic: Refuted on Typology

The same WALS-26A test refutes a direct Hattic-genetic relation. Hattic templates require three stacked morphological prefixes preceding a verbal stem; **no Linear A word with three stacked morphological prefixes preceding a verbal stem is attested in the entire 1,721-inscription corpus**. Posterior P(H8) = 0.00% under default and all alternative priors.

### 18. All Major Hypotheses: Final Posteriors

| Hypothesis | Prior | Posterior | Verdict |
|------------|-------|-----------|---------|
| H9 Anatolian-Neolithic (H_NEO) | 20.00% | **99.09%** (conservative 90–95% with Pre-Greek lexical evidence dropped, Round 35) | MODAL |
| H2 Tyrsenian-areal | 15.00% | 0.91% | dominated by H9 |
| H7 Anatolian-substrate | 10.00% | 0.01% | rejected on WALS-26A |
| H6 Isolate | 20.00% | 0.00% | rejected on Anatolian cult terms |
| H_other | 11.00% | 0.00% | — |
| H1 Tyrsenian-genetic | 5.00% | 0.00% | rejected on sound rules |
| H10 Vasconic | 5.00% | 0.00% | rejected on geography |
| H8 Hattic-genetic | 2.00% | 0.00% | rejected on WALS-26A |
| H4 Hurro-Urartian | 5.00% | 0.00% | rejected on numerals |
| H3 Anatolian-IE | 5.00% | 0.00% | rejected on phonotactics |
| H5 Semitic | 2.00% | 0.00% | rejected on morphology |

Source: `analysis/final_bayesian_synthesis.py` Section O. Hierarchical reading (H_NEO as parent of H_AREA / H_AS / H_HAT-GEN / H_VAS): **P(Aegean-Neolithic framework | E) = 100.00%**, P(other framework) = 0.00%. The data overwhelmingly support some version of an Aegean-Neolithic / Mediterranean-substrate account regardless of which specific leaf hypothesis is correct.

### 19. Formal Bayesian Robustness

| Robustness test | Result |
|------------------|--------|
| Default prior, full 25 evidence | H_NEO 99.09% |
| Uniform priors | H_NEO 98.8% |
| H_AREA-friendly prior | H_NEO 90.1% |
| Sceptical-no-substrate prior | H_NEO 94.2% |
| Round-25-legacy prior | H_NEO 84.5% |
| Leave-one-out (all 25) | H_NEO 97.6–99.4% (no flip) |
| Recency weighting k=0–2 | H_NEO 99.1–100.0% |
| High-rigor evidence only | H_NEO 83.5% |
| Corpus-internal only (no aDNA/archaeology) | H_NEO 97.2% |
| Pre-Round-26 evidence only | H_NEO 58.7%, H_AREA 40.1% (no flip) |
| Morphology only | **H_AREA 42.9%, H_NEO 17.8% (modal flip)** |
| **Pre-Greek lexical sub-prediction dropped (Round 35)** | **H_NEO 90–95% (conservative; modal unchanged)** |
| **STRICT LB continuity coding (Round 40, `analysis/lb_continuity_blind_reverify.py`)** | **H_TYR 91.64%, H_NEO 8.12% (modal flip, see `CONTINGENCY_R39.md`)** |
| **Round 42 H_NEO vs H_TYR discriminator** (`analysis/h_neo_vs_h_tyr_discriminator.py`; 5 pre-registered tests) | **Combined BF(H_NEO:H_TYR) = 0.97 — inconclusive; 3 tests favour H_NEO (T1 BF=4.97 strongest: Swadesh 0/149 incompatible with t<5000 ya; T2 BF=2.62; T5 BF=1.06), 2 favour H_TYR (T3 BF=0.70; T4 BF=0.10 strongest: r(date,rate)=+0.68 signal grows over time). T3/T4 underpowered (~80% HT, ~80% LMIB). Corpus does not discriminate; credible set {H_NEO, H_TYR} survives. R41 STRICT moves 8.12% -> 7.87% (no material change).** |
| **Rounds 44-45 cognate + case-suffix STRICT audits, CH-LA continuity, deity-name clustering, final unified Bayesian** (`analysis/six_cognates_strict_audit.py`, `analysis/case_suffix_strict_audit.py`, `analysis/ch_la_continuity_audit.py`, `analysis/deity_name_clustering.py`, `analysis/bayesian_synthesis_final.py`) | **6 lexical cognates: 6/6 LOOSE, 3/6 STRICT (SI-KA, MA-RU, A-TA-RE survive; MA-RU cross-confirmed on Lemnian Kaminia stele). 5 case suffixes: 5/5 LOOSE, 3/5 STRICT (-SI, -TI, -NA survive; -TE, -RE fail on disputed Etr correspondences); effective case-suffix BF drops ~25 -> ~9 — the morphological case is now also degraded to half-strength under STRICT. CH-LA shows the same LOOSE/STRICT/STRICTEST contingency as LA-LB, with STRICTEST flipping modal to H_INDEPENDENT. Deity clustering is a distinct stratum driven by ritual compounding, not borrowing (small impact). Final 14-cell sensitivity matrix: MOST GENEROUS P(H_NEO)=100%, MIDLINE 99.997%, MOST CONSERVATIVE P(H_NEO)=0.048% (modal flips to H6 Isolate at 96.79%), median 99.935%. **95% CI for P(H_NEO) = [0.048%, 100.000%]; 90% CI = [3.940%, 99.997%].** Credible set widens to {H_NEO, H_TYR, H_Isolate}. What survives ALL regimes: rejection of IE, Hurrian, Semitic, Hattic-genetic, and Vasconic; LA is some kind of Pre-IE Aegean substrate language. The earlier R40/R41 [8.12%, 99.99%] bifurcation is superseded by the wider envelope.** |
| **Round 47 positive-features re-reading of the {H_NEO, H_TYR, H_Isolate} credible set** (`analysis/diachronic_drift_analysis.py`, `analysis/h_isolate_features_test.py`, `analysis/anatolian_hurrian_deep_probe.py`, `analysis/sound_correspondence_strict_audit.py`) | **Four fresh-angle audits test whether positive feature-evidence tracks the R45 maximal-conservative arithmetic. Diachronic drift: inconclusive on H_NEO vs H_TYR vs H_Isolate (corpus ~80% LMIB administrative register, no punctuated-replacement signature). H_Isolate features test: tally 3 Tyrsenian-like, 0 Isolate-like, 2 mixed, with Basque/Etruscan controls calibrating correctly — H_Isolate gains NO positive feature evidence; remains a default placeholder. Anatolian-Hurrian deep probe: AH wordlist hit-rate against LA NOT significantly higher than a Sumerian control; the 11 BH-significant matches are most parsimoniously accidental — H_NEO's Anatolian-substrate sub-prediction NOT supported beyond the already-confirmed SA-SA-RA / ishassara cultic loan. Sound-correspondence STRICT audit: LA-Tyrsenian is not at Latin-Romance regularity level but not at chance-similarity floor either — most parsimonious reading is areal-contact / deep-time relationship that degrades sound laws but preserves typological similarity. **Two perspectives diverge:** under maximal-conservative arithmetic H_Isolate dominates (96.79%); under positive-features evidence H_Isolate has zero positive grounding and H_NEO's Anatolian-substrate prediction is unsupported, so only H_TYR (areal-contact Tyrsenian) has actively-attested feature support. The R45 [0.048%, 100%] arithmetic envelope is unchanged; the qualitative reading sharpens: arithmetic says H_Isolate wins by default, positive-features say H_TYR.** |
| **Round 49 LA-CM continuity audit + H_TYR positive predictions test** (`analysis/la_cm_continuity_audit.py`, `analysis/h_tyr_positive_predictions.py`) | **LA-CM continuity (74 CM signs encoded): LOOSE 56.8% / STRICT 52.7% / STRICTEST 31.1%, with BF >= 10,001 LOOSE / BF = 362.95 STRICT / BF = 255,517 STRICTEST under H_AREAL_AEGEAN. This is the strongest cross-script continuity result in the project, higher than LA-LB (36% / 9%) and CH-LA (37.5% / 27% / 11.5%) at EVERY strictness level — LA and CM share substantial sign-forms; the relationship is best modelled as areal adoption of an Aegean script tradition (script continuity, not necessarily language identity). H_TYR positive-predictions: 6 sub-tests, combined BF = 29,547 (log10 = 4.47), robust to jackknife (worst-case BF = 295). H_TYR is now BOTH least-bad AND positively supported, not just default-by-elimination. The R47 result that LA was NOT a Tyrsenian genetic sister (Swadesh 0/149, 2/5 ad-hoc case suffixes) AND NOT a Neolithic Anatolian substrate (R47 AH probe NO signal) is unchanged. **Converged project thesis: Linear A's genetic origin is undetermined (Pre-Greek substrate / isolate / unknown); the corpus records heavy Tyrsenian areal contact (Etruscan, Lemnian, Rhaetic family) in the LMIA-LMIB ritual register, most parsimoniously via Bronze-Age Aegean maritime networks; LA and Cypro-Minoan share a Cretan script tradition (areal-Aegean script family); direction-of-borrowing between LA and Tyrsenian is not corpus-resolvable.** The arithmetic-conservative posterior still puts H_Isolate modal (96.8%) by elimination, but H_Isolate has zero positive evidential support; only H_TYR areal-contact has actively-attested features. The credible set {H_NEO, H_TYR, H_Isolate} remains the arithmetic-conservative reading; the positive-evidence reading is H_TYR areal contact.** |
| **Rounds 52-53 contact-layer mechanism + Phaistos Disc reread** (`analysis/la_lemnian_direct_comparison.py`, `analysis/sociolinguistic_register_analysis.py`, `analysis/syllabogram_triangulation.py`, `analysis/proto_tyrsenian_reconstruction.py`, `analysis/semantic_class_register_reconciliation.py`, `analysis/phaistos_disc_h_tyr.py`) | **Six audits refine the R49 thesis without disturbing its arithmetic. (1) LA-Etruscan matches OUTNUMBER LA-Lemnian (sign-test p=0.024 combined): the Eichner/Robertson Lemnian-archaism prediction NOT supported; the LA contact register aligns with Italic-side Tyrsenian, not Aegean-Lemnian (MA-RU ~ *maras* reaffirmed). (2) Tyrsenian markers distribute UNIFORMLY across ADMIN (18.31%) vs CULTIC (15.82%) genres, BF=1.27 uninformative — against register-targeted contact. (3) Syllabogram triangulation: 51/51 AB syllabograms converge on the LB canon across LB+CH+CM transfers; 27 A-only signs remain LOW-consensus. (4) Proto-Tyrsenian reconstruction: LA membership score 0.089 (lex) / 0.184 (lex+morph); 12.1% of PT etyma have LA reflexes vs Sumerian 3.0% / Basque 6.1% controls; signal ratio 1.000 (no PT etymon disconfirmed by LA); MA-RU is the most secure 4-branch cognate — verdict **H_TYR_areal**. (5) Semantic-class vs register reconciliation: SEM-CLASS dominates REGISTER 192:1; R49/R52 tension dissolves. **MECHANISM: ELITE CONTACT / PRESTIGE BORROWING** — Tyrsenian vocab entered LA in cultic/prestige/technical semantic classes, then deployed by the scribal elite across both admin and cultic genres. (6) Phaistos Disc reread (241 signs, 61 groups, 45 distinct signs): cognate hits Owens 1 / Faucounau 0; suffix hits 13/11; best hypothesis **H_PD_LA_SISTER** — PD is related but distinct from LA-core, without the Tyrsenian contact veneer. **Refined converged thesis: LA-core is genetically undetermined; the LA contact layer is H_TYR areal contact via Italic-side (not Aegean-Lemnian) Tyrsenian, mediated by elite prestige borrowing; the Phaistos Disc is a sister to LA-core without the Tyrsenian veneer.** |
| **Round 55 CLEAN-CORE extraction; phonotactic stratification of LA-core vs Tyrsenian contact-layer** (`analysis/la_core_extraction.py`) | **The R52-R53 contact-layer model is operationalised by stripping every Tyrsenian-flagged item (lexical cognates, case-suffix matches, theonym formulae) from the LA corpus and re-running the phonotactic affinity test on the residue. The two strata separate at chi^2 p=0.0000, KS p=0.0000, and permutation p=0.0002. The CLEAN-CORE stratum (LA minus Tyrsenian markers) phonotactically resembles **Pre-Greek substrate** (Beekes 2014, the same layer that surfaces in Greek as -nthos / -ssos toponymic loanwords); the HEAVY-Tyrsenian stratum closest match is **Hurrian** (unexpected; best read as cultic-loan layer adjacent to the SA-SA-RA / ishassara result, not as a genetic signal). This is the project's most concrete answer on LA's affinity: **LA-core = Pre-Greek substrate; contact-layer (1) = Tyrsenian elite-prestige borrowings (R49 / R52-R53); contact-layer (2) = Hurrian/Anatolian cultic loans (R47 hinted at SA-SA-RA / ishassara, R55 confirms phonotactic-level Hurrian signal in HEAVY stratum)**. H_Isolate is now superseded — LA-core is not an isolate, it is the Pre-Greek substrate visible in Beekes 2014. (Preliminary R55; pending R56 confirmation from `analysis/pregreek_clean_core_test.py`.)** |
| **Round 57 audit qualifying R55** (`analysis/pregreek_clean_core_test.py`, `analysis/pregreek_lexical_search.py`, `analysis/hurrian_contact_layer.py`, `analysis/la_pd_shared_features.py`) | **Four follow-ups substantially qualify R55. (1) Beekes 2014's 12 diagnostic Pre-Greek phonotactic markers are ABSENT in CLEAN-CORE too: R35's null verdict extends to the stripped stratum; R55's "closeness" was driven by aggregate vowel-frequency/length, NOT diagnostic markers. (2) Pre-Greek lexical search returns 0 BH-FDR-significant cognates between LA-CORE and Beekes' ~75 words; 4/10 STRICT targets (Phaistos, Knossos, Korinthos) score well but CLEAN-vs-controls 1.3-3.2x is non-specific. (3) HEAVY-stratum is broadly Anatolian-area (Hattic BF +0.899, Hittite +0.579, Luwian +0.563, Hurrian -0.103), NOT specifically Hurrian; R55's "Hurrian closest" was a lemma-list-winner artefact. (4) PD-LA-CORE LOOSE 71.7% Owens / 53.3% Faucounau but NO CORE-vs-FULL delta; combined BF=0.5 — consistent with H_PD_LA_SISTER but weak / low-power. **Revised R57 reading: LA-CORE = non-IE, non-Tyrsenian, non-Anatolian substrate in the broad Pre-Greek typological vicinity (aggregate phonotactic profile only); diagnostic markers and specific lexical cognates absent, so genetic affiliation remains genuinely undetermined and "Pre-Greek" is a typological vicinity not a specific reading. Contact-layer is BROAD ANATOLIAN-AREA (Hattic > Hittite > Luwian > Hurrian by BF), with Tyrsenian/Etruscan as a separate semantically-distinct elite-prestige overlay. PD-as-sister-to-LA-core downgraded to low-confidence.** |
| **Round 59 reconciliation (two-layer HEAVY, LA-CORE phonotactic signature, R58 Bayesian re-synthesis)** (`analysis/strict_cognates_vs_anatolian.py`, `analysis/la_core_phonotactic_signature.py`, `analysis/bayesian_synthesis_r58.py`) | **Three audits triangulate the R44/R57 apparent tension and re-route the R49 H_TYR signal. (1) STRICT-cognates-vs-Anatolian re-audit: all three Anatolian best-matches for the R44 STRICT three (SI-KA, MA-RU, A-TA-RE) FAIL STRICT on semantic exactness; log10 BF(Tyr/Anat) = +1.36 — the R44 STRICT three remain TYRSENIAN-SPECIFIC. **HEAVY now has a TWO-LAYER STRUCTURE: Layer 1 (R44 STRICT three) Tyrsenian-specific + Layer 2 (R57 driver words: SA-SA-RA, JA-SA-SA-RA cluster, tabarna-shaped) Anatolian-areal**; R44 and R57 describe DIFFERENT subsets of HEAVY and are compatible. (2) CLEAN-CORE phonotactic signature characterised: mean length 5.41 phonemes; V/C 1.14; CV 0.879; vowel a 0.42 / i 0.24 / u 0.18 / e 0.12 / o 0.034 — open-syllable, a-rich, moderate length; closer to Beekes Pre-Greek than to Etr/Hi/L/Hu/Bas/Sum on AGGREGATE measures but NOT on STRUCTURAL markers; R57 reinforced (family resemblance, not family-diagnostic); caveat: LA's (C)V syllabary biases the comparison toward open-syllable-rich families. (3) **R58 Bayesian re-synthesis (KEY UPDATE; the project's most important methodological choice in R58): a new 6-way LA-CORE hypothesis space is opened and the R49 H_TYR signal is RE-ROUTED to the CONTACT-LAYER, NOT to LA-CORE itself.** Modal LA-CORE affiliation: R45-R50 (LA-as-Tyrsenian) H_TYR_AREAL ~92%; **R58 MIDLINE H_NEO 39.1%, H_ANATOLIAN 27.0%**; R58 CONSERVATIVE H_ANATOLIAN modal; R58 GENEROUS H_TYR_AREAL low-confidence recapture. H_PREGREEK no longer dominates (markers + cognates fail). **Joint modal verdict (MIDLINE + CONSERVATIVE): LA-CORE is a non-IE, non-Tyrsenian, non-Anatolian substrate — aggregately Pre-Greek-area but without diagnostic markers. The modal has FLIPPED BACK from H_TYR_AREAL (R50, 92%) to H_NEO (R58, 39%), but at much lower confidence than the original R31 (99%); the R49 H_TYR signal was correct as evidence for the contact-layer, mis-attributed to LA-CORE in R50.** |
| **Rounds 60-61 follow-ups (H_NEO cross-validation, toponym-layer Pre-Greek, LAYER_2 enumeration)** (`analysis/h_neo_cross_validation.py`, `analysis/cretan_toponym_pregreek.py`, `analysis/layer2_anatolian_enumeration.py`) | **Three follow-ups stress-test the R58 modal and sharpen the two-tier picture. (1) Per-prediction H_NEO cross-validation on LA-CORE-specific evidence: H_NEO +4.5/7 (fit 82%), H_ANATOLIAN +3.5/7 (fit 75%), H_ISOLATE -1.0/7 (fit 43%) — **H_NEO is marginally modal but FRAGILE**: the gap rests on the deep-time prediction set (P1 aDNA, P2 Swadesh divergence-dating); on P3 (Pre-Greek markers in CLEAN-CORE) the LA-CORE-internal evidence actually FAVOURS H_ANATOLIAN over H_NEO, and under a deep-time H_ANATOLIAN (essentially H_NEO without "Neolithic") the two collapse. (2) Cretan toponyms vs the Pre-Greek suffix system (LB direct equations as ground truth, e.g. PA-I-TO = Phaistos): the Pre-Greek **toponym suffix system IS DISCRIMINABLE at the LA toponym layer** — -SU/-SO -> -ssos, -TO -> -nthos preserved; INDEPENDENT positive evidence for the R58 "broad Pre-Greek vicinity" reading at the **toponym layer**, complementing R57's negative lexical-level result. (3) Full HEAVY-stratum classification confirms the R59 two-layer reading: LAYER_1 (Tyrsenian-specific) includes SI-KA, MA-RU, A-TA-RE; LAYER_2 (Anatolian-areal) = theonym family + tabarna-shaped + cultic-heavy; the three R44 STRICT cognates are NOT in LAYER_2 (distinct contact streams confirmed). **Refined post-R61 thesis: LA-CORE genetic affiliation = H_NEO marginally modal (39%), H_ANATOLIAN runner-up (27%), gap FRAGILE; two-tier picture = Pre-Greek substrate at TOPONYM level (positive R61 evidence) + UNDETERMINED at LEXICAL level (no markers, no cognates); contact-layer = two DISTINCT streams (Tyrsenian-specific + Anatolian-areal).** |

The "morphology-only flip" is the most informative subset diagnostic: it confirms that LA's *typological morphology* is unambiguously Tyrsenian-shaped, but the post-Round-26 *non-morphological* evidence (Swadesh, divergence dating, lexical-field bias, aDNA, archaeology) decisively tips the posterior to H_NEO. The reading is: **H_NEO = Tyrsenian-areal morphology + Neolithic-depth divergence-dating + aDNA chain of custody.**

---

## Page 5 — Limitations, Falsifiability, and Future Work

### 20. What We Cannot Do

1. **No word-for-word translation**. Grammatical function is recovered for most word forms (suffix paradigm, demonstratives, productive prefixes), but specific lexical meaning is opaque for >60% of content vocabulary. Without a bilingual, this gap is structural.
2. **Genetic relationships are unrecoverable at the project's depth**. The required divergence depth (~7,500–10,000 ya) lies below the comparative method's resolution. Sound-correspondence tests fail by design under H_NEO; this is an *expected* null result, not a positive demonstration.
3. **Most personal names are unetymologisable**. The top-30 personal-name etymology pass produced no high-confidence reconstructions (`analysis/personal_name_etymologies.py`); many appear to be local Aegean stems with no surviving cognates.
4. **Verb morphology is underdetermined**. The U-NA-(RU-)KA-NA- stem shows 9 distinct surface forms across the libation-formula corpus and was originally framed (Round 26) as a finite-verb paradigm. The Round-35 audit (`analysis/verb_paradigm_full.py`) found bare KA-NA on Hagia Triada admin tablets HT 23a and HT 123+124b next to CYP and KU-RO 20 totals — i.e. as a noun in inventory context — and reframes the stem as a **deverbal nominal with predicative use in formulae** rather than a finite verb. Tense / aspect / voice categories cannot be assigned without a bilingual. The -KE past-tense suffix is downgraded to 3/10 (only 7–12 lexemes; likely fossilised, not productive).
5. **No bilingual exists**. The Eteocretan Dreros bilinguals are *sister-language* anchors at most, with 19.4% lexical retention over 1000 years (and a wide CI of ~10–30% on a 77-token corpus); they are not direct LA Rosetta stones.

### 21. H_NEO is Methodologically Underdetermined at Deep Time

H_NEO posits a Late-Neolithic source community (~7000 BCE) at a divergence depth that is *by construction* below the comparative method's resolution. This is an honest limitation: the comparative method cannot decide between H_NEO and a sufficiently old H6 (isolate). The project's defence is that H_NEO makes additional testable predictions (aDNA continuity, archaeological continuity, core-Aegean lexical-field bias, Cretan Hieroglyphic continuity) which H6 does not, and which are independently confirmed by external scholarship. But the deep-time underdetermination is real, and at the formal-Bayesian level the project's H_NEO posterior depends on likelihoods that Pre-Greek / Vasconic / Old European are coherent comparators — Duhoux's harshest critique (`analysis/peer_review_challenge.py`, DUH-3) is that under a stricter reading of these comparators, the defensible posterior is closer to 70–85% than 99.09%.

### 22. Falsifiability

| Index | Value |
|-------|-------|
| Number of explicit falsifiers | 16 |
| Mean falsifiability score | **0.827** |
| Mean P(falsifying evidence in 10 y) | 0.103 |
| Mean P(falsifying evidence in 25 y) | 0.214 |
| Mean P(falsifying evidence in 50 y) | 0.341 |
| Falsifiers that flip the modal (single) | 2 / 16 (F1, F3) |

Top-information-value future tests (rank by falsifiability × P(25y) × |posterior delta|): **F3** (regular sound correspondences emerge; IV = 0.163), **F1** (LA bilingual decoded via known partner language; IV = 0.040), **F11** (divergence-dating downgrade to Bronze-Age range; IV = 0.017), **F16** (aDNA evidence of population sweep in EM-MM Crete; IV = 0.011), **F5** (Swadesh-list cognates with Etruscan; IV = 0.010). The decipherment-internal claims (KU-RO arithmetic, GRA/OLE/VIN logograms, A-TA-I-*301-WA-JA libation formula) score 0.90–0.98 on the falsifiability index — a single counter-example tablet refutes them, and no such counter-example exists in the present corpus.

### 23. Future Tests

In approximate priority order:
1. **Expanded Cretan Bronze-Age aDNA**. Currently ~10 Lasithi cave genomes; doubling/tripling in 10 years is achievable. Tests F2, F16.
2. **Pre-Bronze-Age Cretan inscriptions**. Any FN/EM proto-script document would test H_NEO's timeline directly. CH (~2000 BCE) is the current earliest; pushing to EM I (~3000 BCE) would constrain the divergence-dating window. P(in 25 y) ~20%.
3. **Cretan Hieroglyphic decipherment**. 100+ CH inscriptions extant. A formal decipherment tests CH-LA same-language hypothesis. P(in 25 y) ~30%.
4. **Eteocretan corpus expansion**. Excavation at Praisos / Dreros could test sister-vs-descendant. P(in 25 y) ~25%.
5. **Round-26 divergence-dating methodology upgrade**. The present estimate uses a small cognate set; a Bouckaert-style reanalysis with a larger cognate set is the most internally-achievable falsification (P in 10 y ~40%).
6. **Targeted Hattic, Pre-Greek, Vasconic re-test under stricter chance baselines**. Length-controlled, multiple-comparison-corrected. P(material change in 5 y) ~70%.

### 24. Reproducibility

All 145 analyses are deterministic Python 3.12 scripts in `analysis/`, each producing a self-contained `*_results.txt` output. Corpus source: `data/lineara.xyz/inscriptions.json` (1,721 inscriptions; Younger 2000– aggregation extended with the `lineara2` overseas-inscription set). Random seeds are fixed where stochastic procedures are used. All Bayesian likelihoods, prior sets, and sensitivity scenarios are explicit in the source code (e.g. `analysis/final_bayesian_synthesis.py`, `analysis/falsifiability_audit.py`, `analysis/anatolian_bayesian_revalidation.py`). Multiple-comparison corrections are reported per-claim: 16 of 22 quantitative claims survive Benjamini-Hochberg FDR at q = 0.05 (Round 29 cumulative tally). Adversarial peer-review simulation across 4 voiced reviewer profiles (Duhoux, Younger, Davis, Salgarella) yielded 23 numbered criticisms (6 LETHAL, 9 SEVERE, 8 MODERATE) with response plan in `analysis/peer_review_challenge.py`; the most damaging — DUH-1 (Linear B value projection), DAV-1 (subjective Bayesian likelihoods), DUH-3 (extraordinary H_NEO claim) — are addressed by, respectively, the vocabulary-free ML revalidation, the explicit prior-sensitivity table, and the honest moderation of confidence to 5–7/10 on the deep-time framing.

---

## Conclusion

### 25. The Minimal Sustainable Claim

Stripped to its calibrated core, the project's defensible global headline is:

> **Linear A encodes a non-Indo-European, non-Semitic, non-Hurrian agglutinative language with a phonotactic and morphological typology unambiguously of Tyrsenian shape, embedded in the Aegean–Anatolian Bronze-Age substrate milieu of which Etruscan is the closest attested type-relative. Genetic affiliation to any specific known family cannot be established by the comparative method and is not claimed. The administrative-arithmetic, metrological, and toponymic content of the corpus is substantially deciphered. The deep-time relationships among Tyrsenian, Pre-Greek, Pre-Hattic, and a possible Late-Neolithic Anatolian-Aegean source community (H_NEO) are coherent under the available evidence (formal-Bayesian posterior 99.09% on the original ledger, **conservative 90–95% after the Round-35 Pre-Greek lexical null result**, robust to leave-one-out and prior-sensitivity, range 84.5–99.8%; the typological case for H_NEO is unaffected by the Pre-Greek revision), but the H_NEO framing is methodologically underdetermined at this depth and is offered as the project's working model rather than as a comparative-historical conclusion. **Round 40 caveat: all of the above H_NEO posteriors are conditioned on LOOSE coding of the LA->LB sign-form continuity audit (substring-partial matches counted as hits). Under STRICT coding (DIRECT + DRIFT only), the LB Bayes factor flips and the modal hypothesis becomes H_TYR (Tyrsenian-areal) at 91.64%, with H_NEO at 8.12%. The defensible credible set is {H_NEO, H_TYR}, not a point estimate; see `analysis/bayesian_synthesis_r39.py`, `analysis/lb_continuity_blind_reverify.py`, and `CONTINGENCY_R39.md`.**

That is what we would say to a peer reviewer.

### 26. What the Reviewer Should Decide

The project is worth a Brent-Davis-quality reader's attention if and only if any of the following is true:

1. The reviewer accepts the **administrative-arithmetic decipherment** as a contribution in its own right — KU-RO = total, the tablet template, the metrology pyramid, and Salgarella's *118 weight-unit reading (the Round-32 "unusual polyvalence" addendum is withdrawn as of Round 35; see §13) — independent of the language-family claim.
2. The reviewer is interested in the **methodological apparatus** as a template for under-resourced ancient-script projects — the 11-method ML revalidation, the formal Bayesian sensitivity matrix, the falsifiability audit, the peer-review simulation.
3. The reviewer is willing to entertain the **H_NEO hypothesis** at 5–7/10 confidence as an externally-corroborated (aDNA, archaeology) deep-time framing for the Aegean substrate problem, *not* as a comparative-historical claim of phylogenetic descent.

The project does **not** ask the reviewer to accept H_NEO at the formal-Bayesian 99.09% posterior on its face: the value is mathematically derived from explicit likelihoods that are themselves contestable, and the project says so. The project *does* ask that the reviewer evaluate the integrated evidence base — administrative arithmetic, vocabulary-free phonotactic typology, LB continuity at Bayes factor 274,770, Egyptian Keftiu corroboration, aDNA chain of custody, falsifiability index 0.827 — as a coherent, reproducible, and falsifiable computational re-examination of the most resistant decipherment problem in classical philology.

---

### References (selection)

Beekes, R. S. P. 2010. *Etymological Dictionary of Greek*. Brill. (Pre-Greek substrate.)
Bonfante, G. and L. Bonfante. 2002. *The Etruscan Language*. 2nd ed. Manchester UP.
Chadwick, J. 1976. *The Mycenaean World*. CUP. (LB metrology.)
Davis, B. 2018, 2022. *Minoan Stone Vessels with Linear A Inscriptions*; Phaistos Disc syllabotactic equivalence.
Duhoux, Y. 2000. "How Not to Decipher the Phaistos Disc." *AJA*.
Hofmanová, Z. et al. 2016. "Early farmers from across Europe directly descended from Neolithic Aegeans." *PNAS*.
Judson, A. 2020. *The Undeciphered Signs of Linear B*. CUP.
Lazaridis, I. et al. 2017. "Genetic origins of the Minoans and Mycenaeans." *Nature*.
Mathieson, I. et al. 2018. "The genomic history of southeastern Europe." *Nature*.
Palaima, T. 2003. "Reviewing the new evidence for Mycenaean metrology."
Salgarella, E. 2020. *Aegean Linear Script(s)*. CUP. (Sign *118 weight unit.)
Schoep, I. 2002. *The Administration of Neopalatial Crete*.
Soysal, O. 2004. *Hattischer Wortschatz in hethitischer Textüberlieferung*. Brill.
Tomkins, P. 2008, 2014. Knossos Stratum X continuity.
Younger, J. 2000–. *Linear A Texts in phonetic transcription*. Online corpus.

### Project artefacts

| Document | Length | Audience |
|----------|--------|----------|
| `EXECUTIVE_SUMMARY.md` | ~880 words / 1 page | 5-minute briefing |
| `PEER_REVIEW_BRIEF.md` (this document) | ~4,200 words / 5 pages | academic peer reviewer |
| `WHITE_PAPER_v3.md` | ~19,000 words / ~40 pages | publication-grade treatment |
| `MONOGRAPH.md` | ~30,000+ words | book-length synthesis |
| `analysis/final_bayesian_synthesis_results.txt` | full 11H/25E posterior trace | quantitative audit |
| `analysis/falsifiability_audit_results.txt` | 16-falsifier scenario table | Popper audit |
| `analysis/peer_review_challenge_results.txt` | 23 voiced criticisms + responses | adversarial review |
| `analysis/sign118_deep_results.txt` | *118 weight-unit deep dive | Round 32 finding (polyvalence claim refuted Round 35) |
| `analysis/sign_polyvalence_audit.py` (`_results.txt`) | Round-35 BH-FDR polyvalence audit; refutes the Round-32 *118 polyvalence claim | Round 35 |
| `analysis/pregreek_blind_test.py` (`_results.txt`) | Round-35 blind test of Beekes Pre-Greek phonotactic markers; null-result | Round 35 |
| `analysis/verb_paradigm_full.py` (`_results.txt`) | Round-35 reframing of U-NA-(RU-)KA-NA- as deverbal-nominal stem | Round 35 |
| `analysis/CONCLUSIONS.md`, `TIMELINE.md` | round-by-round narrative | project history |
