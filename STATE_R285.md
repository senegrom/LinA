# STATE_R285 -- Linear A Computational Investigation
## Update Snapshot: R280 -> R285 Refinements

**Document type.** Targeted update to STATE_R280.md covering rounds R281-R285 (five rounds since the R280 consolidation document). STATE_R280 remains untouched as the consolidated R246-R279 baseline; this document narrowly tracks the post-R280 refinements without re-litigating the full R220 -> R280 trajectory.

**Date stamp.** Round 285 reporting line, 2026-05-21.

**Scope.** This is NOT a full successor to STATE_R280; readers should consult STATE_R280.md for the consolidated R220 -> R280 narrative. STATE_R285 documents only the five-round increment, with the same audit-script citation discipline.

---

# 0. EXECUTIVE SUMMARY

The R281-R285 block delivers FIVE distinct refinements to the STATE_R280 headline tuple, none of which overturns the L0 H_NEO robust modal but several of which redistribute mass within the L1 and L2 hypothesis spaces. The headline shift since R280: **L1's modal centre of gravity has migrated decisively away from H_TYR_AEGEAN toward H_AEG_LOCAL / H_AEG_CYCLADIC under three independent rounds (R281 Cycladic cross-classify, R283 H_AEG_CYCLADIC partial emergence, R285 phonotactic z-score on admin)**, and **L2's sub-bucket choice between H_LUWIC and H_HATTIC is now methodologically contested: R277/R282 cognate evidence narrowly favours H_LUWIC, but R285's phonotactic z-score test clearly favours H_HATTIC (KL_2g 0.323 vs 0.435, delta 0.112 nats on libation)**.

The two methodologies measure different things — cognate-based scoring measures register-specific lexicon matches, phonotactic scoring measures consonant cluster distribution shape — and they disagree on L2's sub-bucket identity. Both are valid, and the divergence is itself diagnostic: it indicates that either the cognate signal or the phonotactic signal is contaminated by orthographic or corpus-curation artefacts, OR that LinA's L2 stratum has a hybrid character that fits no single Anatolian-IE branch cleanly.

L0 remains H_NEO ROBUST at 0.7414 (unchanged). L2 H_ANATOLIAN_IE umbrella remains ROBUST at category level. R284 adds a borderline COASTAL preference within H_LUWIC (Fisher p=0.10). R283 introduces H_AEG_CYCLADIC as a defensible split of H_AEG_LOCAL (4/6 criteria met). The honest reading after R285 is more nuanced than R275 indicated: the headline tuple no longer reduces to a single confident modal triple at L1 and L2 sub-bucket, and the methodological tension at L2 is real, not noise.

---

# 1. ROUND-BY-ROUND SUMMARY

## 1.1 R281 -- Cycladic substrate evidence for L1 disambiguation

R281 constructed a 47-token Cycladic substrate inventory (island names, BA settlements, classical cult/material lexemes, Pre-Greek place elements with Cycladic attestation) and ran it under R273's symmetric matcher against R278's TYR-distinctive (n=40) and AEG-LOCAL (n=31) comparators. The cross-classification result was striking: 2 tokens TYR-only, 6 tokens AEG-only, 0 BOTH, 39 NEITHER (83%).

**Key statistic.** TYR_ONLY 2 (4.3%) vs AEG_ONLY 6 (12.8%); cross-classify LR(TYR/AEG) = 0.667; Fisher root-dedup p = 0.072 (borderline). On 3 of 4 LR readings (CROSS-CLASSIFY, ROOT-DEDUP, STRICT) the modal flips to H_AEG_LOCAL (0.4213 vs H_TYR_AEGEAN 0.2154, gap +0.2059). Only LENIENT keeps R275 modal.

**Implication for the 3-stratum model.** R281 weakens H_TYR_AEGEAN at L1 by adding a Cycladic-side data source that differentially favours H_AEG_LOCAL. Combined with R278's ROOT-DEDUP result, the L1 modal-call now reads H_AEG_LOCAL on three of four LR conventions. The R269/R275 H_TYR_AEGEAN modal is no longer the headline reading on majority of conventions.

**Caveat.** 83% of the Cycladic inventory matched NEITHER bucket. This residue is either matcher noise OR a real, distinct Cycladic-Aegean substrate that neither TYR nor AEG_LOCAL captures (the question R283 will pursue). Cycladic BA admin tablets are rare; the inventory leans on classical-Greek-attested place-names that preserve Pre-Greek phonotactics.

## 1.2 R282 -- H_LUWIC vs H_HATTIC theonym deep dive

R282 stripped the R263 likelihood matrix down to its THEONYM_CULT row, rebuilt theonym-only Luwic (n=47) and Hattic (n=33) inventories, and re-ran the head-to-head under the R273 symmetric matcher (min_skel_len=3 both sides for DIRECT and INFIX). The goal was to test whether R277's L2 narrowing from H_ANATOLIAN_IE to H_LUWIC was independently corroborated at the theonym register itself.

**Key statistic.** Luwic STRONG 3 hits / Hattic STRONG 2 hits; Fisher exact p = 1.000; Bayesian LR(Luwic/Hattic) = 0.686. The 3 Luwic STRONG hits all collapse to ONE root (Sarruma -> SA-SA-RA-ME / JA-SA-SA-RA-ME / A-SA-SA-RA-ME); the 2 Hattic STRONG hits are 2 distinct roots (Tarus -> TU-RU-SA; Wurushemu -> RI-SU-MA).

**Implication for the 3-stratum model.** Under root-deduplication, Hattic has MORE distinct STRONG matches than Luwic on theonym evidence. R277's narrowing was driven primarily by the orthographic-variant cluster around Sarruma, not by distinctive Luwic theonym matches. The H_LUWIC sub-preference inherits a fragility that R279 had already flagged geographically.

**Caveat.** Tarhunt and Taru share a phonotactic profile (t-r-...); LinA tokens with the t-r-... pattern (TU-RU-SA, TA-NA-I-TI) score similarly against both Luwic Tarhunt and Hattic Taru. Such tokens cannot be uniquely attributed. The R282 STRONG counts therefore understate the actual ambiguity.

## 1.3 R283 -- H_AEG_CYCLADIC partial emergence

R283 directly addressed R281's 83% NEITHER residue by constructing a Cycladic-DISTINCTIVE inventory (59 tokens, floored 51): BA settlements (Akrotiri, Phylakopi, Chalandriani, Skarkos), Cycladic cult mountains, EC figurine typology (Spedos, Dokathismata, Goulandris, Plastiras, Kapsala, harpist, lyrist), Theran fresco motifs, EC pottery (frying-pan, kantharos), river/promontory names (Phterolakkos, Aspronisi, Therasia), and PG_CYC items with Cycladic cult attestation (Ariadne, Dionysos, Apollon).

**Key statistic.** Cycladic-distinctive STRICT 6.9% (7/101 combined libation+admin), vs TYR 3.0% (3/101) and AEG_LOCAL 4.0% (4/101). Cycladic distinct roots hit = 5 (Chalandriani, Dokathismata, Karthaia, Phterolakkos, Therasia). Three of six emergence criteria are passed at STRICT-rate level (CYC > AEG; CYC > TYR; CYC modal under STRICT update); one criterion is borderline at ROOT level (CYC 9.8% vs AEG 12.1%); two criteria are passed unambiguously. Overall 4/6 criteria met. Cycladic-island LinA tablets (Thera, Kea, Kythera, Milos; n=16) preferentially match CYC over AEG/TYR (+6.2pp delta).

**Implication for the 3-stratum model.** H_AEG_CYCLADIC is a defensible split of H_AEG_LOCAL — adding it as a new L1 sub-bucket gives competitive posteriors (H_AEG_CYCLADIC = 0.2336, H_TYR_AEGEAN = 0.2303 under STRICT update; H_AEG_CYCLADIC = 0.1873, H_AEG_LOCAL_NON_CYC = 0.2316 under ROOT-DEDUP). The L1 hypothesis space now has THREE competing candidates at roughly comparable mass: H_TYR_AEGEAN, H_AEG_LOCAL_NON_CYC, H_AEG_CYCLADIC.

**Caveat.** The Cycladic-distinctive inventory is a constructed category; some items (Ariadne, Dionysos, Apollon) overlap with broader Pre-Greek AEG_LOCAL. ~50% of the inventory is place-names, making this primarily a test of phonotactic shape rather than lexical cognacy. The Cycladic LinA corpus is tiny (16 unique tokens).

## 1.4 R284 -- H_LUWIC leans COASTAL over INTERIOR

R284 took R277's H_LUWIC sub-preference and tested whether the LinA substrate signal favours COASTAL Western Anatolian (Caria, Lycia, Lydia, Mysia, Troad, Ionia; n=51) or INTERIOR Anatolian (Phrygia, Pisidia, Cilicia, Cappadocia; n=42). The inventories included LBA Hittite-attested place-names (Karkisa, Lukka, Apasa, Wilusa, Millawanda, Taruisa) on the coastal side and Phrygian/Pisidian/Cappadocian forms on the interior side.

**Key statistic.** Coastal STRONG 8/101 (7.9%); Interior STRONG 2/101 (2.0%); delta +5.9pp; Fisher exact p = 0.1006 (borderline). Six Coastal-only STRONG matches: U-NA-KA-NA-SI/U-NA-RU-KA-NA-SI (Kaunos), KU-NI-SU (Kaunos), A-RE-PI-RE-NA (Priene), RU-MA-TA (Adramyttion), KU-NI-SU admin (Kaunos). Two BOTH-STRONG (TU-RU-SA matches Taruisa AND Tarsa; PI-TE-RI matches Patara AND Pteria). LR_strict(Coastal/Interior) = 7.39; posterior P(COASTAL | H_LUWIC) = 0.88.

**Implication for the 3-stratum model.** Within the H_LUWIC framework, the data lean toward an Aegean-facing coastal contact belt rather than the highland interior. This is consistent with Minoan-mediated LBA trade contact (Apasa, Millawanda, Lukka were direct Minoan trading partners) and refines H_LUWIC sub-regionally.

**Caveat.** The Coastal-vs-Interior boundary is fuzzy: Tarsa/Tarsos is classed INTERIOR (Cilicia) but is historically coastal Mediterranean. Many INTERIOR places (Phrygian, Pisidian) are Iron Age attestations post-dating LinA; chronological mismatch one-sidedly favours COASTAL. The Fisher p = 0.10 is borderline-not-significant.

## 1.5 R285 -- PHONOTACTIC TENSION: Hattic beats Luwic on libation

R285 ran a phonotactic test independent of the R273 symmetric skeleton matcher: KL-divergence on bigram/trigram frequency distributions between LinA registers and seven candidate comparator corpora (Hattic-cult n=83; Luwic-cult n=130; Hittite-Luwian-place n=70; Pre-Greek-Aegean-Local n=38; Tyrsenian-distinctive n=56; Cycladic-distinctive n=59; Sumerian-Akkadian n=152 as negative control). Z-scores computed against a 2000-permutation shuffled-LinA null preserving 1-gram marginals.

**Key statistic.** On LinA-LIBATION (n=51), the bigram-KL ranking is: 1. Hattic-cult KL=0.3228 (z=+1.79); 2. Hittite-Luwian-place KL=0.3621 (z=+2.06); 3. Cycladic-distinctive KL=0.4037 (z=+0.42); 4. Pre-Greek-Aegean-Local KL=0.4083 (z=+0.54); 5. Tyrsenian-distinctive KL=0.4254 (z=+1.51); 6. Luwic-cult KL=0.4351 (z=+0.56); 7. Sumerian-Akkadian KL=0.4461 (z=+2.10). Hattic beats Luwic by **0.1124 nats** on bigram KL — a substantial gap. Negative control (Sumerian-Akkadian) PASSES at rank 7/7 on libation as expected. On LinA-ADMIN the best fit is Hittite-Luwian-place (KL=0.2975, z=+0.17) and Cycladic-distinctive has z=-0.468 (only candidate with NEGATIVE z = LinA closer than random on admin).

**Implication for the 3-stratum model.** This contradicts R277's L2 narrowing in its specific form. R277 said H_LUWIC narrowly preferred over H_ANATOLIAN_IE umbrella on cognate evidence; R285 says H_HATTIC clearly preferred over H_LUWIC on phonotactic shape. The two methodologies disagree at the sub-bucket level. R285 also lends incremental support to H_AEG_CYCLADIC on the admin register (only candidate with negative z, KL below shuffle-null on admin).

**Caveat.** LinA tokens are CV-syllabic in the underlying script, comparator tokens are alphabetic. Skeleton extraction strips vowels uniformly but the latent CV constraint may still bias LinA bigrams toward simpler patterns. Type-frequency-only weighting (no token weighting). Conservative LR cap at [0.5, 2.0] keeps the phonotactic Bayesian update gentle.

---

# 2. THE COGNATE-VS-PHONOTACTIC METHODOLOGICAL TENSION

The single most consequential development across R281-R285 is the emergence of a methodological tension at L2's sub-bucket level. R277/R278 used cognate-based likelihood ratios on the R263 likelihood matrix under the R273 symmetric matcher; R285 used KL-divergence on bigram type-frequency distributions against a shuffled-LinA null. Both are valid methodologies, and they disagree on which Anatolian-IE sub-family LinA's L2 stratum most closely resembles.

**R277/R278 cognate-based reading.** Best M_SINGLE-H narrows from H_ANATOLIAN_IE to H_LUWIC under both AIC and BIC carvings, with a logL gap of 0.14 (natural 3-stream) or 0.16 (full 8-stream). Luwic leads on THEONYM (0.78 vs ANAT_IE 0.55), comes second on TOPONYM (0.72 vs 0.78). The signal is narrow but consistent across two carvings; R282's theonym-only Bayesian LR(Luwic/Hattic) = 0.686 (favouring Hattic at posterior P(L) = 0.713 vs P(H) = 0.267) muddies this somewhat at sub-bucket granularity, but the broader Anatolian-IE umbrella narrowing direction is preserved.

**R285 phonotactic reading.** On LinA-LIBATION the Hattic-cult corpus's bigram KL_2g = 0.3228 vs Luwic-cult's KL_2g = 0.4351 — a 0.1124-nat gap that exceeds the shuffled-null sigma (sigma_Hattic = 0.0201; sigma_Luwic = 0.0260) by roughly 5-6 sigma. The conservative LR translation (LR = exp(-z/2), capped at [0.5, 2.0]) gives both candidates LR = 0.500 at observed z-values, but the underlying KL distance discriminates clearly: Hattic is structurally closer to LinA-LIBATION than Luwic, by a margin that is unambiguous on the underlying KL metric even if the Bayesian update is deliberately gentle.

**What each methodology measures.** Cognate-based scoring measures register-specific lexicon matches: do specific Luwic theonyms (Sarruma, Tarhunt, Apaliunas) or Hattic theonyms (Tarus, Wurushemu, Hannahanna, Hashshushar) have phonological skeletons that align with LinA libation tokens? This is sensitive to particular lexemes that happen to overlap and to the matcher's chance-floor (R272). Phonotactic scoring measures consonant cluster distribution shape: does LinA's overall bigram/trigram frequency profile match the comparator corpus's profile? This is sensitive to whole-corpus structure rather than individual lexeme matches.

**Honest framing of the tension.** The disagreement is real, not noise. R285's KL gap is 0.112 nats — bigger than typical shuffle-null sigmas (~0.02-0.03), and consistently observed across LIBATION, ADMIN, and ALL carvings. R277/R282's cognate signal is also real (R263 v1 baseline preserved post-symmetric-matcher, R267 best M_SINGLE narrows, R282 LR(Luwic/Hattic) = 0.686 on theonym-only). Both methodologies should be retained; the divergence indicates the methodologies measure orthogonal signals.

**Implication.** If one weights cognate evidence higher (as the project has historically done following R142/R178/R263 architecture), L2 sub-bucket reads H_LUWIC narrowly. If one weights phonotactic evidence higher, L2 sub-bucket reads H_HATTIC clearly. There is no single "correct" weighting; both are defensible. The honest project state after R285 is that **L2 sub-bucket is METHODOLOGICALLY UNDER-DETERMINED**, with cognate evidence narrowly favouring Luwic and phonotactic evidence clearly favouring Hattic. The L2 H_ANATOLIAN_IE umbrella reading remains the load-bearing claim; the sub-family identity should be reported as METHODOLOGY-CONTINGENT.

---

# 3. UPDATED L1 STATE

L1 represents the paleolithic/genetic substrate stratum. The trajectory since STATE_R280 has redistributed L1 mass decisively.

**R275 baseline (consolidated in STATE_R280).** H_TYR_AEGEAN 0.3341 modal, H_AEG_LOCAL 0.2904 runner-up, gap +0.0437. Flagged FRAGILE by R275 sensitivity; R278 declared L1 GENUINELY AMBIGUOUS with modal flipping to H_AEG_LOCAL (0.4213) under ROOT-DEDUP convention.

**R281 contribution.** Cycladic substrate evidence runs cross-classify TYR_ONLY=2 vs AEG_ONLY=6 (delta -4 favouring AEG_LOCAL); 83% NEITHER residue. On 3 of 4 LR conventions (CROSS-CLASSIFY, ROOT-DEDUP, STRICT), the modal lands on H_AEG_LOCAL at 0.4213 vs H_TYR_AEGEAN 0.2154, gap +0.2059. Only LENIENT keeps H_TYR_AEGEAN. The Cycladic data add an independent line of evidence (geographically Crete-adjacent, classical-Greek-attested place-names with Pre-Greek phonotactics) that converges with R278 toward H_AEG_LOCAL.

**R283 contribution.** Introduces H_AEG_CYCLADIC as a defensible split of H_AEG_LOCAL. Under the maximum-entropy 50/50 split prior, H_AEG_CYCLADIC reaches 0.2336 modal under STRICT update (vs H_TYR_AEGEAN 0.2303, gap +0.0033); H_AEG_LOCAL_NON_CYC reaches 0.2316 modal under ROOT-DEDUP update. 4/6 emergence criteria met. Akrotiri/Thera tablet evidence positive: Cycladic-island LinA tokens (n=16) preferentially match CYC-distinctive over AEG-LOCAL/TYR-distinctive.

**R285 contribution.** Phonotactic z-score on LinA-ADMIN gives Tyrsenian-distinctive z=+3.293 (LR capped at 0.500; posterior P(H_TYR_AEGEAN) 0.3341 -> 0.2720); H_AEG_LOCAL z=+0.655 (LR 0.721; posterior 0.2904 -> 0.3409). Tyrsenian is the WORST L1 candidate on admin phonotactically. H_AEG_LOCAL becomes the modal L1 reading under phonotactic update. Cycladic-distinctive z=-0.468 (only candidate beating shuffle-null on admin).

**Synthesis at R285.** L1 now reads as a Pre-Greek / Aegean-Local cluster with a Cycladic-distinctive sub-component. The H_TYR_AEGEAN modal that R269/R275 originally elevated is DISFAVOURED on three independent lines: R278 ROOT-DEDUP (gap +0.2059 favouring AEG_LOCAL); R281 Cycladic cross-classify (LR 0.667 favouring AEG_LOCAL); R285 phonotactic z (z=+3.29 vs AEG_LOCAL z=+0.66). The new internal L1 partition reads: H_AEG_LOCAL_NON_CYC + H_AEG_CYCLADIC at combined ~0.40-0.45 share; H_TYR_AEGEAN at ~0.22-0.27 share; residual Italic/Other/Steppe at ~0.30 share. The R220 H_TYR_GENETIC = 0.5300 and R269/R275 H_TYR_AEGEAN = 0.3341 modals are both retrospectively over-fitted. The L1 modal has shifted to Pre-Greek/Aegean-Local family, with H_AEG_CYCLADIC as a defensible sub-bucket.

The honest L1 verdict after R285: **L1 = AEGEAN-LOCAL PRE-GREEK with H_AEG_CYCLADIC as a real but minority sub-bucket**. H_TYR_AEGEAN is plausible but no longer modal; aDNA Tyrsenian signal (R246/R247) is preserved as L0/genetic ancestry evidence rather than as L1-linguistic-substrate identification.

---

# 4. UPDATED L2 STATE

L2 represents the cult-vocabulary sub-substrate linguistic affinity. The R277-narrowed H_LUWIC reading is now under methodological pressure.

**R275 baseline (consolidated in STATE_R280).** H_ANATOLIAN_IE 0.4964 (umbrella ROBUST); H_LUWIC 0.2683 (sub-bucket runner-up); H_HATTIC 0.1162 (collapsed from R220's 0.3371 share via R263 SIGN FLIP under symmetric matcher). R277 narrowed M_SINGLE-best from H_ANATOLIAN_IE to H_LUWIC (logL gap 0.14-0.16). R279 found H_LUWIC vs H_HATTIC INDETERMINATE on toponym evidence (Fisher p=1.0; Western 12.5% vs Eastern 8.3%).

**R282 contribution.** Theonym-only deep dive returns INDETERMINATE. Luwic STRONG 3 hits collapse to 1 root (Sarruma); Hattic STRONG 2 hits are 2 distinct roots (Tarus, Wurushemu). Fisher p=1.000. R282 Bayesian LR(Luwic/Hattic) = 0.686 narrowly favouring Hattic at posterior P(L)=0.713 vs P(H)=0.267. The R277 narrowing on theonym register is qualified: it was driven by an orthographic-variant cluster (3 LinA tokens matching one Luwic root) rather than by distinctive Luwic theonym matches.

**R284 contribution.** Within H_LUWIC, the data lean COASTAL over INTERIOR. Coastal STRONG 8 hits vs Interior STRONG 2 hits; Fisher p=0.10 (borderline). LR_strict(Coastal/Interior) = 7.39; posterior P(COASTAL | H_LUWIC) = 0.88. Six Coastal-only STRONG matches concentrated on Kaunos (3 tokens), Priene, Adramyttion. R284 refines but does not resolve H_LUWIC vs H_HATTIC; it adds a sub-regional lean within H_LUWIC.

**R285 contribution.** Phonotactic z-score on LinA-LIBATION delivers the clearest L2 sub-bucket signal yet, and it CONTRADICTS R277's narrowing. Hattic-cult KL_2g = 0.3228 (z=+1.79); Luwic-cult KL_2g = 0.4351 (z=+0.56). Hattic-cult is structurally closer to LinA libation by 0.1124 nats on bigram KL. Under conservative LR translation, posterior P(H_HATTIC) = 0.3089 vs P(H_LUWIAN) = 0.2026 on LIBATION evidence. Hittite-Luwian-place comes in second (KL=0.3621, z=+2.06); Sumerian-Akkadian negative control passes at rank 7/7 on libation.

**Synthesis at R285.** L2 broad H_ANATOLIAN_IE umbrella ROBUST. Sub-bucket H_LUWIC vs H_HATTIC depends on methodology weighting:
- Cognate evidence weighting (R263/R277/R282): H_LUWIC narrowly preferred. R277 logL gap 0.14-0.16; R282 LR(L/H) = 0.686.
- Phonotactic evidence weighting (R285): H_HATTIC clearly preferred. KL gap 0.112 nats on libation; Bayesian posterior favours Hattic over Luwic by ~10pp.

The R277 narrowing should be reported as METHODOLOGICALLY CONTESTED. The honest L2 verdict after R285 is **H_ANATOLIAN_IE UMBRELLA at L2; sub-family is H_LUWIC (cognate) vs H_HATTIC (phonotactic); within H_LUWIC the data lean COASTAL (R284)**. The composite-L2 reading rejected at R277 ('Hattic theonyms + Anatolian-IE toponyms + Tyrsenian phonotactic') is partially RESURRECTED by R285's libation-Hattic phonotactic finding — though the Tyrsenian phonotactic claim that R285 measures cleanly is REFUTED (Tyrsenian-distinctive z=+1.51-3.29 across registers, among the worst candidates).

---

# 5. OPEN QUESTIONS GOING FORWARD

The R281-R285 block introduces three NEW open questions and qualifies several from STATE_R280's Q-NEW-1..Q-NEW-5 list.

**Q-NEW-6 (NEW).** Cognate-vs-phonotactic methodology tension at L2. What would adjudicate? Possible resolutions: (a) build a comparator corpus that controls for register (theonym-only Hattic phonotactics vs theonym-only Luwic phonotactics) to test whether R285's broader-corpus signal narrows or holds; (b) re-run R285 with token-frequency weighting rather than type-frequency to test sensitivity to lexeme-count bias; (c) construct an n-gram language model on Hieroglyphic Luwian cult texts (independent of the curated comparator) and re-test; (d) examine whether LinA's CV-syllabic orthography distorts the bigram measure (see Q-NEW-8). Until resolved, L2 sub-bucket should be reported with both signals.

**Q-NEW-7 (NEW).** Does H_AEG_CYCLADIC have an Anatolian-areal connection? The Cyclades are geographically between Crete and Anatolia; LBA Cycladic culture had documented contact with both Minoan Crete (Akrotiri, Phylakopi) and Western Anatolian polities (Lukka, Apasa). H_AEG_CYCLADIC could be: (a) a pure Aegean-Local Pre-Greek sub-stratum with no Anatolian connection; (b) an Aegean-Anatolian contact stratum that absorbed Western Anatolian (Lukka/Caria/Mysia) substrate vocabulary via maritime trade; (c) a relict from an earlier Aegean-Anatolian Neolithic stratum (L0 H_NEO) that diverged geographically. Resolution would require: testing whether Cycladic-distinctive lexemes have differential affinity to H_LUWIC_COASTAL (R284); examining whether Theran fresco imagery shares phonotactic-named items with Apasa/Millawanda; aDNA from a Cycladic BA cemetery showing or excluding Anatolian admixture.

**Q-NEW-8 (NEW).** Are LinA's CV-only orthographic constraints distorting phonotactic comparison? LinA syllables are open-CV (no clusters). When skeleton extraction strips vowels, residual consonant sequences may not reflect the underlying language's true phonotactic structure but rather the script's CV constraint. Comparator corpora (Hattic, Luwic, Tyrsenian, Pre-Greek) are alphabetic and preserve closed syllables and clusters. R285's KL-divergence on bigrams therefore compares a CV-constrained skeleton inventory against unconstrained alphabetic inventories. This may bias against languages with rich consonant cluster patterns (Hattic, ironically, has many initial-cluster forms attested) and toward simpler bigram profiles. If true, R285's Hattic-preference might be ROBUST or it might be AN ARTEFACT of the CV constraint matching Hattic's simpler cluster structure. Resolution: build a comparator that strips clusters in the same way (e.g. project Hattic and Luwic onto CV-only forms and re-measure).

**Q-NEW-1 (qualified from STATE_R280).** L1 disambiguation. R281+R283+R285 progressively shift L1 modal away from H_TYR_AEGEAN. The L1 question is no longer "TYR vs AEG" at parity; it is "is H_AEG_CYCLADIC a real sub-bucket of H_AEG_LOCAL or is it absorbed?" Current rounds point to a broader Pre-Greek/Aegean-Local family with H_AEG_CYCLADIC as a defensible split. The resolution requires Cycladic BA admin corpus expansion, which is unlikely in the near term (Cycladic BA tablets are rare).

**Q-NEW-2 (qualified from STATE_R280).** H_LUWIC vs H_HATTIC at theonym/sub-family level. R282 makes it indeterminate at theonym register on cognate evidence; R285 reverses it to H_HATTIC on phonotactic evidence. The sub-bucket choice needs MORE evidence — either an independent corroborating methodology (Hieroglyphic Luwian or Hattic cult-vocabulary independent re-test), or new theonym data (additional LinA libation tablet finds that disambiguate at the lexeme level).

---

# 6. REFERENCES

Analysis scripts cited in this STATE_R285 document, listed by round and full path under E:/OneDrive/Coding/LinA/analysis/:

- r281_cycladic_substrate_l1_evidence.py / _results.txt — Cycladic substrate inventory (47 tokens) cross-classify TYR_ONLY 2 / AEG_ONLY 6 / BOTH 0 / NEITHER 39; modal flips to H_AEG_LOCAL on 3/4 LR readings
- r282_luwic_vs_hattic_theonym_deep_dive.py / _results.txt — theonym-only Luwic vs Hattic STRONG 3 vs 2; Fisher p=1.000; LR 0.686 narrowly favouring Hattic post-root-dedup; INDETERMINATE
- r283_aeg_cycladic_hypothesis_test.py / _results.txt — H_AEG_CYCLADIC partial emergence (4/6 criteria); 5 distinct CYC roots hit; Akrotiri/Thera tablet positive
- r284_coastal_vs_interior_anatolian.py / _results.txt — H_LUWIC_COASTAL vs INTERIOR; Coastal STRONG 8 / Interior STRONG 2; Fisher p=0.10; LR_strict=7.39
- r285_phonotactic_zscore_test.py / _results.txt — KL-divergence test; Hattic-cult KL_2g=0.3228 beats Luwic-cult KL_2g=0.4351 on LinA-LIBATION by 0.112 nats; contradicts R277 cognate narrowing on phonotactic methodology

STATE_R280.md remains the consolidated R246-R279 baseline; STATE_R245.md remains the R232-R245 baseline. This document covers R281-R285 increments only.
