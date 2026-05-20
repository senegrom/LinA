# STATE_R139 — Linear A Computational Investigation
## Consolidated Project State after Rounds 1–139

**Document type.** Definitive snapshot of the project after 139 rounds, superseding STATE_R113.md (the R115 baseline). Integrates the R114–R139 sequence: a Mycenaean substrate test (R118), the Pre-PA expansion (R115), the genetic-algorithm v1/v2 ceiling (R121/R122/R125), the four-method ceiling diagnosis (R126), the un-syllabarised reversal of R55 (R127), the cross-script benchmark (R128), the Hattic STRICT audit and Bayesian fold-in (R129/R130/R131), the SA-RA2 case study (R132), the tier-2 triple-witness hunt (R133/R135), the R136 hierarchical refit, and the R138 correlation-aware sensitivity analysis.

**Date stamp.** Round 139 reporting line.

**Intended audience.** Outside auditor, peer reviewer, or future maintainer. All numbers pinned to originating audit scripts in Section IX. The R113 baseline numbers are reproduced as "pinned" inside R129, R136, and R138 verification blocks.

---

# I. EXECUTIVE SUMMARY

The headline finding has been re-stated at higher confidence and with sharper uncertainty bounds than at R113. The three-stratum architectural model is unchanged. The R107→R111→R129→R136→R138 hierarchical-Bayesian chain has lifted CORE-stratum H_NEO (Anatolian-Neolithic substrate) from R113's 67.44% MIDLINE to a **95% credible interval [70.95%, 75.83%], correlation-aware mixture mean 73.93%** (R138). This is a real upward movement driven by three new pieces of evidence, each routed into the CORE compartment of the hierarchical model:

1. **R127** un-syllabarised native-script phonotactic ranking: **Hattic CLOSEST (L1 = 1.466)**, Pre-Greek **FARTHEST (3.185)**, Pre-Greek p = 0.468 against its own permutation null. This overturns the R55 syllabarised ranking (Spearman rho between R55 and R127 = −0.10) and collapses H_PREGREEK from 4.60% → 0.85% (R129).
2. **R135** triple-witness hunt at Bonferroni significance: **7 LA-CORE words match MODERATE+ in all three independent catalogues (B14, NB14, Hattic)** against an independence-null expected count of 0.0148. Observed/expected ratio 473.6×; binomial upper-tail p = 2.916×10⁻¹⁷. The semantic clustering is the canonical substratum-loss profile: **6 of 7 are toponyms** (KU-NI-SU, PA-I-TO, TE-RI, SA-RA, SA-RA2, SE-TO-I-JA) and 1 of 7 is a commodity/vessel (KU-PA).
3. **R109** non-B14 cross-source corroboration (already in R111) plus **R130's** Hattic STRICT confirmation (3 hits) plus **R132's** SA-RA2 triple-witness case study (B14 saronida + Br85 alasarna + Soy04 shartalla; joint independence probability 3.5×10⁻⁶).

**Joint modal triple** (CORE × L1 × L2) under coupled R71-substratum-loss mode is **(H_NEO, H_TYR_GENETIC, H_HITTITE) at 24.33%** (R136, was 22.10% at R113). The configuration is unchanged from R107 onward; only the modal probability shifts upward.

**Translation pipeline** (R94 / R112 unchanged at the band level): whole-corpus **12.0% HIGH / 80.9% MOD / 7.1% LOW**, per-category LIBATION 39.5%, ADMIN 32.8%, SEAL 2.4%, OTHER 17.1%. The R136 hierarchical update does not propagate to the translator outputs in 99%+ of cases; it lifts the substrate-confidence layer one band below the translator.

**Falsifier ledger** (R72) unchanged: **36 falsifiers, weighted index 0.855**, 5 prospective falsifiers (NF21–NF25). R114–R139 added no new falsifiers and fired none of the active ones, but R127's reversal of R55 retired the "Pre-Greek closest" claim and R135's Bonferroni-significant result is the first single-piece lexical-distributional finding in the project to cross alpha/620.

**Method ceiling** confirmed at four methods (R126 synthesis): distributional bigram (R79/R99), text-only palaeography (R101), genetic algorithm v1 (R121/R122) and v2 (R125), reverse search from STRICT cognates (R123), constraint propagation (R124). All six method families hit the same wall on the 22 A-only signs. **Zero of 19** GA-targetable A-only signs achieve four-method agreement on a phonetic value. **Zero** STRICT cognates contain A-only signs (R123, structural).

**Cross-script benchmark** (R128): Linear A sits at **the 14th percentile of the 0–85% script-decipherment continuum**. By composite features (corpus size, signs, parent-ID, bilingual, reading-rate), LA's nearest neighbour is INDUS (distance 0.174); interpretively closer analogue is the Kober-1948 LB state (distance 0.371). The Etruscan-style plateau probability is **30–50%** for the next two decades. **P(decipherment by 2036) = 15–25%**, consistent with R97's 15–30% estimate and unchanged by R138.

**The honest one-sentence verdict (R139 update).** Linear A's three-stratum architecture is confirmed at higher confidence than R113, with the CORE substrate-family identification now in a credible interval [70.95%, 75.83%] under correlation-aware sensitivity; the H_PREGREEK hypothesis has collapsed to near-floor under R127's direct phonotactic test; the joint modal triple (H_NEO, H_TYR_GENETIC, H_HITTITE) at 24.33% is the project's most likely simultaneous configuration; the A-only sign anchoring problem is now established as **structural** (four-method convergence on the same ceiling, R126); and the project remains at the Kober-tripod analogue state, with the Etruscan-plateau scenario at 30–50% the single largest threat to further progress on this decade's horizon.

---

# II. THE CONVERGED MODEL

## II.1 The 3-stratum picture (architecture unchanged from STATE_R113)

The R52/R54/R59 stratification is the most-tested structural claim in the project. Five independent methodologies converge on the same three-tier architecture — phonotactic (R54–R55, chi² = 6.8e-7), lexical (R59, three STRICT-survivable Etruscan cognates in HEAVY), onomastic (R88, PN 68/13/9/6%), toponymic (R61, BF = 1.88e+05 for Pre-Greek suffixes), areal (R71, substratum-loss profile). The architecture is **ROBUST (rung 1/5)**.

- **Stratum 1 (LA-CORE substrate)**: n ≈ 620 CLEAN-CORE lexemes; broadly Pre-Greek-area in typological vicinity.
- **Stratum 2 (Layer-1 Tyrsenian-specific palatial)**: n ≈ 134 HEAVY-Tyrsenian lexemes; SI-KA, MA-RU, A-TA-RE STRICT-survivable cognates; modal H_TYR_GENETIC.
- **Stratum 3 (Layer-2 Anatolian-areal cultic)**: SA-SA-RA / iSHaSSara / tabarna family + theonyms; modal H_HITTITE.

## II.2 Posterior distribution per stratum (R107 → R111 → R129 → R136)

| CORE hypothesis | R107 (M5) | R111 (M5+M6) | R129 (+R127) | R136 (+R135) | R138 mixture |
|---|---|---|---|---|---|
| **H_NEO** | 58.01% | 67.44% | 70.95% | **75.83%** | **73.93%** |
| H_ANATOLIAN | 23.12% | 19.71% | 21.96% | 21.12% | ~21.4% |
| H_ISOLATE | 13.14% | 6.11% | 4.92% | 1.84% | ~2.7% |
| H_PREGREEK | 2.97% | 4.60% | **0.85%** | 0.50% | ~0.6% |
| H_OTHER | 2.76% | 2.14% | 1.32% | 0.71% | ~0.9% |

R138 95% credible interval for H_NEO = [70.95%, 75.83%], SD 2.20%, with a moderately-correlated point estimate of 75.33%. The headline R136 number (75.83%) sits at the upper edge of the realistic spectrum because it treats the three R135 catalogues as independent; correlation-aware sensitivity gives the more defensible centre-of-mass at 73.93%.

Layer-1 (unchanged): H_TYR_GENETIC 60.6%, H_TYR_AREAL 39.4%.  
Layer-2 (unchanged): H_HITTITE 51.8%, H_LUWIAN ~17%, H_HURRIAN ~13%, H_HATTIC ~13%, H_OTHER ~6%.

Combined Pre-Greek-area support (H_NEO + H_ANATOLIAN + H_PREGREEK) at R136 = **97.45%** (was 91.75% at R111).

## II.3 Joint modal configuration (coupled R71-substratum-loss mode)

| Rank | (H_CORE, H_L1, H_L2) | R113 coupled | R136 coupled |
|---|---|---|---|
| 1 | **(H_NEO, H_TYR_GENETIC, H_HITTITE)** | 22.10% | **24.33%** |
| 2 | (H_NEO, H_TYR_AREAL, H_HITTITE) | 14.83% | 16.33% |
| 3 | (H_NEO, H_TYR_GENETIC, H_LUWIAN) | 7.18% | 7.91% |
| 4 | (H_ANATOLIAN, H_TYR_GENETIC, H_HITTITE) | 6.18% | 6.48% |
| 5 | (H_NEO, H_TYR_GENETIC, H_HURRIAN) | 5.30% | 5.84% |

The modal triple is unchanged across R107 → R111 → R129 → R136 in both independence (23.80%) and coupled (24.33%) modes. **The joint modal has STRENGTHENED by ~2.2 percentage points** since R113, with no reordering inside the top 20.

## II.4 SA-RA2 triple-witnessed substrate cognate (R132/R133)

The R132 case study established **SA-RA2** as the only LA-CORE lemma simultaneously passing the STRICT threshold in all three independent catalogues:

- B14: PG043 *saronida* (phon=0.667, src=Beekes 2014, marker -nd-)
- NB14: PG810 *alasarna* (phon=0.667, src=Brown 1985, marker -rn-)
- Hattic: HA318 *shartalla* (phon=0.651, src=Soysal 2004, markers -rt-, -ll-)

The independence-null joint probability per LA-CORE word is ~0.026 × 0.027 × 0.005 ≈ 3.5×10⁻⁶. Expected count over 620 LA-CORE = 0.0022; observed = 1. The catalogues differ in their phonotactic diagnostic markers (no cross-catalogue marker sharing), making the convergence robust to per-catalogue construction bias.

Corpus signature: 20 of 20 SA-RA2 tokens are LMIB administrative on Haghia Triada tablets, with commodity associations (GRA, CYP, OLE, figs, wine) and district-clustered headers (A-SI-JA-KA, KI-RI-TA2). The functional profile is a place name / estate name. The triple-witness reconstruction proposes **\*sarVnt** or **\*sarVnd** as a place / sacred-substance denomination from the Anatolian-Aegean Neolithic substrate.

## II.5 Seven tier-2 triple-witness candidates (R133/R135)

R133 extended the SA-RA2 single-lemma triangulation to tier-2 (MODERATE+ in all three catalogues). Seven LA-CORE words pass:

| Rank | LA word | B14 | NB14 | Hattic | Class |
|---|---|---|---|---|---|
| 1 | SA-RA2 | STR/saronida 0.667 | STR/alasarna 0.667 | STR/shartalla 0.651 | TOPONYM |
| 2 | KU-NI-SU | STR/iknossos 0.767 | STR/iknossos 0.767 | MOD/kummanni 0.605 | TOPONYM |
| 3 | PA-I-TO | STR/phaistos 0.721 | STR/patmos 0.800 | MOD/hupesta 0.550 | TOPONYM |
| 4 | TE-RI | STR/elatreia 0.720 | STR/thera 0.695 | MOD/zithara 0.573 | TOPONYM |
| 5 | SA-RA | STR/saronida 0.667 | STR/alasarna 0.667 | MOD/shartalla 0.651 | TOPONYM |
| 6 | KU-PA | MOD/kallipolis 0.550 | STR/kalpe 0.695 | STR/kappi 0.695 | COMMODITY |
| 7 | SE-TO-I-JA | MOD/sittakos 0.633 | MOD/sybrita 0.571 | MOD/hupesta 0.571 | TOPONYM |

Observed = 7, independence-null expected = 0.0148, **ratio 473.6×**, binomial p = **2.916×10⁻¹⁷**, **BONFERRONI-SIGNIFICANT** against the 620-word CLEAN-CORE (alpha/620 = 8.07×10⁻⁵). This is **the first single-piece lexical/distributional result in the project to cross Bonferroni significance**.

**6 of 7 are toponym-class** cross-catalogue, exactly the substratum-loss profile R71 predicts: places preserved across the post-LM I horizon while appellatives are lost. Tier-3 (LOOSE+ triple) returns 380 LA-CORE words with class breakdown 188 TOPONYM, 114 THEONYM, 38 FLORA — confirming the same substratum-loss signature at the broad lexical-shape compatibility threshold (ratio 1.8× over expected).

## II.6 Eteocretan as sister-language descendant (unchanged from R113)

R62 / R64 confirm F13 (Eteocretan = sister-language descendant of LA): phonotactic L1 distance 1.03, P(H_DESC | data) = 46.3%, Layer-2 overlap 25/40, Layer-1 overlap 4/5. The stratification model's preservation prediction (NF2 PASS) holds.

## II.7 LA–CM relationship (areal Aegean script tradition, unchanged)

R49: LA-CM share substantial sign-forms (LOOSE 56.8%, STRICT 52.7%, STRICTEST 31.1%) with BF ≥ 10,001 LOOSE / 362.95 STRICT / 255,517 STRICTEST under H_AREAL_AEGEAN. LA and CM share a Cretan script tradition; language identity between them is not implied.

---

# III. NEW METHODOLOGICAL CONTRIBUTIONS (R114–R139)

## III.1 The four-method ceiling (R126 meta-paper)

The R126 synthesis document (`four_method_ceiling_r126.md`) consolidates the diagnostic finding that **six independent method families converge on the same A-only-sign ceiling**, and that the convergence is itself the finding:

1. **Distributional bigram cosine** (R79/R99): low-attestation A-only signs have sampling-noise-dominated cosine profiles; high-attestation signs converge on a small set of frequency-weighted top-1 candidates (JO/KO/NA/DE/A) that R79 itself flagged as "internal inconsistency".
2. **Text-only palaeography Jaccard** (R101): descriptor vocabulary too coarse without sign images; 0 HIGH, 2 MODERATE (\*318→PO, \*322→ZU).
3. **Genetic algorithm v1** (R121/R122): of 4,814 distinct corpus tokens, **4,350 (90.4%) are constant-render under any A-only assignment**. The fitness landscape is almost entirely flat over 9.6% of the corpus.
4. **Genetic algorithm v2** (R125): four diagnosed fixes deliver per-method convergence (11/19 signs at ≥75% cross-seed agreement, F4 invariant across seeds) but the converged readings disagree with every other method's converged readings on at least 4 of 6 high-attestation signs. **High internal convergence + zero inter-method agreement = local-optimum convergence specific to each loss surface.**
5. **Reverse search** (R123): of the 26 unique R109+R103 STRICT cognate pairs, **zero contain any A-only sign**. The full pair list (DA-RE, KA-RU, KU-NI-SU, KU-PA, KU-PA-RI, KU-PA3-RI-JA, PA-I-TO, PA-TA, SA-RA, SA-RA2, SA-SA-ME, SI-KI-RA, SU-KI-RI-TA, TE-RI) is built exclusively from AB-class signs. The fallback over R109 MODERATE rows returns the same zero. This is **structural absence**, not a search-bound failure.
6. **Constraint propagation** (R124): only **20 words contain ≥2 A-only signs**, only **2 distinct sign-pair co-occurrences exist** in the entire 1,721-inscription corpus (\*306+\*318, \*317+\*323). Greedy max-clique is capped at size 2 by data, not algorithm.

The cross-method disagreement table (R126 Section 5) shows **0 of 19** GA-targetable A-only signs have four-method agreement on a phonetic value. The only signs where any three of four columns agree do so on `[LOGO]` — the absence of a syllabographic reading, not the presence of one. The constraint failure mode is the same in every case: **the information needed to anchor is not in the corpus**. Methods differ only in which channel they tried to extract it from. The problem is informational, not algorithmic.

R126 implications for the project: A-only signs are the **irreducible residue** of the LA corpus under current evidence. The project's 12% HIGH-translation rate works without anchoring them. Translations depending on A-only signs are appropriately tagged LOW on the R76 confidence ladder. AB-class reading improvement does not require resolving the A-only residue; the two sub-problems are informationally independent. R126 is the project's strongest single result on the limits of within-system methodology.

## III.2 Un-syllabarised phonotactic comparison: R55 overturned (R127)

R119 (`mycenaean_substrate_r118.py`) failed permutation null (p = 0.43) on the LA-vs-LB Mycenaean-substrate comparison because both LA and LB share the (C)V syllabary constraint, biasing any LA-vs-LB comparison toward apparent similarity. R127 (`la_un_syllabarised_r127.py`) compared LA-CORE against six reference lexicons **in their native non-syllabic transcription**. Composite L1 ranking (lower = closer):

| Rank | Language | Composite L1 | Perm-null p |
|---|---|---|---|
| 1 | **Hattic** | **1.466** | **0.035** |
| 2 | Hurrian | 1.525 | 0.030 |
| 3 | Basque | 1.545 | 0.042 |
| 4 | Sumerian | 1.721 | 0.064 |
| 5 | Etruscan | 1.840 | 0.105 |
| 6 | **Pre-Greek** | **3.185** | **0.468** |

Spearman rank-correlation between R55 (syllabarised) and R127 (un-syllabarised) rankings: **ρ = −0.10** (essentially uncorrelated). The R55 "Pre-Greek closest" ranking was an artefact of comparing LA-via-syllabary against typological-handbook estimates. **Un-syllabarised, Pre-Greek is the FARTHEST of six reference lexicons, with p = 0.468 against its own permutation null** (statistically indistinguishable from random draws of its own phonotactic bag).

R127's primary finding is the strongest single negative result against direct H_PREGREEK in the project, and the strongest single positive result for an Anatolian-area substrate (Hattic specifically). The asymmetry caveat is preserved: LA-CORE is itself extracted via a syllabic script and cannot be un-syllabarised; only the comparison side can. Beekes Pre-Greek reconstructions specifically restore the cluster markers (-nth-, -ssos, -mb-) that LA's syllabary destroys, so the un-syllabarised gap is partly a measurement effect.

**R129 fold-in**: R127 enters the hierarchical model as E_CORE_9 with likelihoods [H_NEO=0.85, H_ANATOLIAN=0.90, H_PREGREEK=0.15, H_ISOLATE=0.65, H_OTHER=0.50]. H_PREGREEK collapses from 4.60% → 0.85% (×0.186, the largest single penalty on PG in any round). H_NEO rises from 67.44% → 70.95% (+3.51 pp). H_ANATOLIAN rises from 19.71% → 21.96% (+2.25 pp). CORE modal unchanged.

## III.3 Cross-script benchmark: Linear A on the 0–85% reading continuum (R128)

R128 (`cross_script_benchmark_r128.py`) places LA on a 10-script reference continuum:

- LA midpoint reading rate: **12.0%**, percentile on the 0%→85% Maya-class continuum: **14%**.
- Closest analogue by Euclidean distance over (corpus size, signs, reading %, parent ID, bilingual): **Indus script** (distance 0.174).
- Runner-up: **Linear B Kober-1948 state** (0.371).
- Third: **Cypro-Minoan** (0.433).

Historical tipping-event pattern across LB, Maya, Etruscan:
- LB Pylos 1939 (new primary data) → Kober 1948 (within-system grid) → Ventris 1952 (parent-language ID, Greek-not-Etruscan-not-Hittite) → 1953 decipherment paper.
- Maya: Knorozov 1952 phonetic insight → rejected for 30 years (Thompson era) → 1973 Mesa Redonda → 1986 Palenque acceptance → ~85% reading by 2000s.
- Etruscan: Lemnos stele 1885 (Tyrsenian family) → Pyrgi 1964 (40-word bilingual, too short) → 150-year plateau persists.

R128 trajectory forecast for LA over 10–20 years:
- **LB path** (decipherment within 10–15 years): P = 15–25%.
- **Maya path** (delayed breakthrough 20–40 years): P = 20–35%.
- **Etruscan plateau** (indefinite at 10–15% reading rate): **P = 30–50%**.

R128 supports R97's P(decipherment by 2036) = 15–30% as honestly calibrated, with the lower end (15%) being the more historically defensible value. R97's number is unchanged by R128 and unchanged by R138.

## III.4 Hattic-promoted Bayesian update (R129/R130/R131)

R130 (`hattic_strict_r130.py`) compiled a 183-item Hattic STRICT-validated database from Soysal 2004, Klinger 1996, KMTopo, HattOn. STRICT survivors against LA-CORE: 3 (KU-PA→kappi, KU-PA→katapa, SA-RA2→shartalla). MODERATE: 26. LOOSE: 3713. BH-FDR survivors: 0 (no individual source crosses). Bonferroni: 0.

Bayes factor enrichment over averaged controls (LATIN/SUMERIAN/BASQUE): 2.42× at STRICT. Modest improvement on R109's Kh09-only result (1 STRICT) and R117's Soy04-subset (1 STRICT). Lexical density trails R127's phonotactic-closeness ranking — there is genuine Hattic substrate detectable in LA-CORE, but the absolute hit count is small (3 STRICT over 183 items).

R129's fold-in of R127 (un-syllabarised) and R131's confirmation of SA-RA2's three-way triangulation (one of three STRICT hits is SA-RA2; one is KU-PA in both NB14 and Hattic) together establish **Hattic as the closest single external phonotactic-and-lexical comparator to LA-CORE** at the level of both surface profile (R127) and individual lemma triangulation (R131/R132). This does NOT make LA "Hattic" or even "closer to Hattic than to Aegean Pre-Greek"; H_HATTIC remains a sub-component of H_NEO (Anatolian-Neolithic) in the project's hypothesis space. R129 does NOT flip the CORE modal away from H_NEO; H_HATTIC's L = 0.90 is only 1.06× L_NEO = 0.85, far below the 3.42× mass disadvantage H_ANATOLIAN would need to overcome.

## III.5 SA-RA2 triple-witness case study (R132/R133)

The `sa_ra2_case_study_r132.md` synthesis document is the project's first dedicated lemma-level case study. SA-RA2 is the only LA-CORE lemma simultaneously passing the STRICT threshold in B14, NB14, and Hattic catalogues, with phonotactically catalogue-canonical markers (-nd- in B14 saronida, -rn- in Br85 alasarna, -rt-/-ll- in Soy04 shartalla). The convergence cannot be attributed to catalogue-construction bias because the three traditions select non-overlapping diagnostic markers. SA-RA2's corpus signature (20 LMIB Haghia Triada administrative tokens) and district-clustered co-occurrence (A-SI-JA-KA, KI-RI-TA2) align with the "place name / estate" reading consistent with all three reflexes' toponymic semantics. **This is the strongest single-lemma substrate cognate in the project**, and the closest analogue to Champollion-grade lexical anchoring under current evidence.

Caveats: SA-RA2's phonetic value is NOT pinned by the triangulation. The joint test does NOT cross BH-FDR. The triangulation says the Anatolian-Aegean substrate is present in LA at this lemma; it does NOT say LA is Hattic or that Hattic is a closer ancestor than the Aegean Pre-Greek substrate. The remaining 619 LA-CORE lexemes do not exhibit comparable triangulation in the strict sense, although seven (R135) do at tier-2.

## III.6 Seven tier-2 toponymic candidates (R133/R135)

R133's triple-witness hunt at tier-2 (MODERATE+ in all 3 catalogues) returns 7 LA-CORE words: SA-RA2, KU-NI-SU, PA-I-TO, TE-RI, SA-RA, KU-PA, SE-TO-I-JA (full table in II.5). **6 of 7 are toponym-class** cross-catalogue (one Cretan-area Pre-Greek + one non-Cretan Pre-Greek + one Hattic place-name each). The cohort directly instantiates R71's substratum-loss profile: toponyms preserved through the LM I → Iron Age horizon while appellatives are lost.

Joint binomial under independence: observed 7, expected 0.0148, **ratio 473.6×, p = 2.916×10⁻¹⁷, BONFERRONI-SIGNIFICANT**. This is the first single-piece lexical/distributional result in the project to cross alpha/620 = 8.07×10⁻⁵. R135 enters the hierarchical model as E_CORE_10 with likelihoods [H_NEO=1.00, H_ANATOLIAN=0.90, H_PREGREEK=0.55, H_ISOLATE=0.35, H_OTHER=0.50]. R136's fold-in lifts H_NEO from 70.95% → 75.83% (+4.88 pp).

## III.7 Correlation-aware Bayesian sensitivity (R138)

R136's p = 2.916×10⁻¹⁷ is computed under an independence null where each of B14/NB14/Hattic catalogues is treated as a uniform draw from the 620-word CLEAN-CORE. This is wrong because all three catalogues share a substrate target: a genuine substrate retention W is more likely to score MOD+ in all three than independent draws predict. R138 (`correlation_aware_bayesian_r138.py`) constructs a latent-substrate model and bounds H_NEO under five correlation scenarios:

| Scenario | k_eff | p-value | L_NEO | H_NEO posterior |
|---|---|---|---|---|
| INDEPENDENCE (q_hi = p_gm) | 3.00 | 2.92e-17 | 1.000 | **75.83%** |
| MILD-CORRELATED (q_hi = 0.10) | 2.30 | 9.47e-10 | 0.988 | 75.77% |
| MODERATE-CORRELATED (q_hi = 0.20) | 1.91 | 9.79e-06 | 0.912 | 75.33% |
| HALF-CORRELATED (q_hi = 0.50) | 1.39 | 0.1633 | 0.500 | 70.95% |
| FULLY-CORRELATED (q_hi = 1.00) | 1.00 | 0.999 | 0.500 | **70.95%** |

Mixture posterior over scenarios (weakly-informative prior favouring MODERATE-CORRELATED with weight 0.35): **Mean 73.93%, SD 2.20%, 95% range [70.95%, 75.83%]**.

R138's k_eff best guess is **~1.8** (moderately correlated; q_hi = 0.20), based on the observed/expected triple ratio of 473.6× and per-pairwise lower bounds of 9.95×–17.59×. The catalogues share substantial signal but are not fully redundant. The MODERATE-CORRELATED case at H_NEO = 75.33% sits closest to the project's point estimate; R136's headline 75.83% over-states H_NEO by ~0.5 pp relative to MODERATE-CORRELATED and 4.9 pp relative to HALF-CORRELATED. **This is a SIGNIFICANT but not catastrophic correction.** H_NEO remains the modal CORE hypothesis under every correlation scenario.

R138 does NOT change the cross-script trajectory placement: P(decipherment by 2036) remains 15–25% per R97/R128, unchanged.

---

# IV. TRANSLATION PROGRESS (unchanged from STATE_R113 at band level)

## IV.1 Per-category metrics (R112 = R94 + R110/R111 hierarchical overlay)

| Category | N | HIGH | %H | MOD | %M | LOW | %L |
|---|---|---|---|---|---|---|---|
| LIBATION | 38 | 15 | 39.5% | 11 | 28.9% | 12 | 31.6% |
| ADMIN | 393 | 129 | 32.8% | 210 | 53.4% | 54 | 13.7% |
| SEAL | 1080 | 26 | 2.4% | 1008 | 93.3% | 46 | 4.3% |
| OTHER | 210 | 36 | 17.1% | 163 | 77.6% | 11 | 5.2% |
| **TOTAL** | **1721** | **206** | **12.0%** | **1392** | **80.9%** | **123** | **7.1%** |

R114 corpus inventory verifying the SEAL count at 1080 inscriptions and confirming the R112 baseline. The R114–R139 work did not modify the translator outputs at the band level. The R127 + R135 fold-ins shift the substrate-confidence layer one band below the translator (CORE-stratum H_NEO from 67.44% to 75.83%/73.93% under correlation-aware sensitivity) but do not propagate to per-inscription HIGH/MOD/LOW reassignments.

## IV.2 Confidence-rule definitions (UNCHANGED across R94 → R139)

- **LIBATION (R84):** HIGH = pct_high ≥ 0.5 AND pct_cat ≥ 0.6; MOD = (pct_high + pct_mod) ≥ 0.5 AND pct_cat ≥ 0.5
- **ADMIN (R90):** HIGH = pct_cat ≥ 0.80 AND pct_high ≥ 0.50; MOD = pct_cat ≥ 0.50
- **SEAL/OTHER (R93):** HIGH = all tokens catalogued AND ≥ 1 HIGH gloss; MOD = ≥ 50% catalogued

## IV.3 Sample HIGH readings updated with R136 substrate-confidence backing

The top-8 HT117a/HT30/HT100/HT101/HT10a/HT12/HT88a/HT93 readings from R112 are unchanged in their token catalogue and per-token glosses. The substrate-level confidence backing is now:
- PN-CORE tags backed by H_NEO = 75.83% (R136), 73.93% mixture mean (R138), credible interval [70.95%, 75.83%].
- L1-Tyrsenian tags backed by H_TYR_GENETIC = 60.6% (unchanged).
- L2-Anatolian tags backed by H_HITTITE = 51.8% (unchanged).
- SA-RA2 readings (HT30, HT101) now backed by triple-witness triangulation (R132).
- KU-NI-SU readings (HT10a) now backed by tier-2 Bonferroni-significant triangulation (R135).

## IV.4 Per-site density (unchanged): Haghia Triada 8.5% HIGH (n=1110), Khania 10.2% (n=226), Phaistos 13.6% (n=66), Knossos 16.9% (n=59), Zakros 37.7% (n=53), Malia 59.1% (n=22), Iouktas 37.5% (n=16).

## IV.5 Limitations (updated with R126/R127/R135 context)

- **SEAL ceiling (2.4%, n=1080):** structurally bounded by 1–3 sign typical token count; no text-only method can lift this above ~25% (R97). The R114 seal-corpus verification confirms 1080 inscriptions exact.
- **A-only signs (22/22 LOW):** R99 distributional 0/22 HIGH; R101 text-only palaeography confidence-ceiling LOW; **R122 GA v1, R125 GA v2, R123 reverse search, R124 constraint propagation all confirm the ceiling**. R126 elevates this from "method-limited" to "informationally structural": zero STRICT cognates contain A-only signs (R123) and only 2 distinct multi-A-only pair edges exist in the entire corpus (R124).
- **Whole-corpus HIGH rate gap:** 12% actual vs ~60% VC-LA-adjusted target (R97). Gap is 5.1× multiplicative. R128 places this at the 14th percentile of the 0–85% script-decipherment continuum.
- **Pre-Greek lexical signal sub-FDR:** R102/R103 STRICT survivors at 5.97× enrichment but BH-FDR-significant = 0; R109 cross-source at 10.68× enrichment with BH-FDR-significant = 0. R135 tier-2 Bonferroni-significant under independence (p=2.92e-17) is the first single-piece result to cross alpha/620, but correlation-aware sensitivity (R138) rein-in the headline to 73.93% mixture mean.

---

# V. FALSIFIER LEDGER (unchanged from STATE_R113)

## V.1 R72 audit: 36 falsifiers, weighted index 0.855 (eminently-testable band)

R114–R139 added no new falsifiers and fired none of the active ones. R127's reversal of R55 retired the "Pre-Greek closest under syllabarised comparison" claim, but R55's stratification finding (CLEAN-CORE vs HEAVY separation at chi² = 6.8e-7) is unaffected. R135's Bonferroni-significant result is the first single-piece lexical-distributional finding in the project to cross alpha/620 — moving the toponym-layer signal from "real but sub-FDR" to "Bonferroni-significant under independence; correlation-aware credible interval 70.95–75.83%".

## V.2 Status distribution (unchanged): of 16 original R31 falsifiers: 3 STILL_ACTIVE, 6 CONFIRMED, 6 PARTIALLY_FALSIFIED, 0 FALSIFIED, 1 SUPERSEDED. Of 20 NF1–NF20: 1 STILL_ACTIVE, 9 CONFIRMED, 5 PARTIALLY_FALSIFIED, 5 FALSIFIED.

## V.3 NF21–NF25 pre-registered (R75)

Five prospective falsifiers committed before relevant data exists. R114–R139 did not test any of them; NF23 (CV-based palaeographic anchoring of ≥ 5 of 22 A-only signs at MODERATE+ by 2030) becomes harder to fulfil in light of R126's four-method-ceiling diagnosis — text-only methods are now established to be insufficient by construction.

## V.4 What would refute the model (most-decisive single observations, unchanged)

1. **F1** (LA bilingual showing LA = Greek/IE/Semitic): STILL_ACTIVE, ~5% 25-year probability.
2. **NF14** (population replacement on Crete 7000 BCE–Bronze Age): 5 independent 2024–2026 aDNA papers STRENGTHEN continuity; 0 papers WEAKEN.
3. **NF21** (no STRICT-survivable LA-Pre-PA cognates by 2031): would lock H_NEO posterior at the MIDLINE 51–75% level. R115's Pre-PA expansion (5 STRICT hits, 3.89× enrichment) is **substantial but sub-projection**; not full delivery of NF21.

---

# VI. WHAT IS NOT SOLVED (updated R139)

## VI.1 The 4 LOW / NULL sub-theses (ST6–ST9, R105)

| ID | Sub-thesis | R113 | R139 | Rung |
|---|---|---|---|---|
| ST6 | Parent-language identity (specific genealogy) | LOW | **LOW (slightly stronger)** | 4/5 |
| ST7 | Decipherment-strength corpus reading rate | LOW | LOW (unchanged) | 4/5 |
| ST8 | A-only sign anchorings (22 remaining) | LOW | **LOW (structurally confirmed by R126)** | 4/5 |
| ST9 | Pre-Greek vocabulary BH-FDR significance | NULL | **NULL on PG; partial on substrate-broad via R135 Bonferroni** | 5/5 |

**ST6 (Parent-language identity).** H_NEO MIDLINE 75.83% / mixture 73.93% / credible interval [70.95%, 75.83%] is modal at higher confidence than R113's 67.44%, but still NOT decipherment-strength. The R136 H_NEO MIDLINE is decision-useful for research planning but it is not a Ventris-class identification of "Linear A is X". 'Anatolian-Aegean Neolithic substrate' remains a family identification, not a language identification. R127's un-syllabarised reversal of R55 sharpens the within-family distribution (Pre-Greek collapses to ~0.5%, H_NEO + H_ANATOLIAN now jointly 97% of CORE mass) but does not name a parent language at decipherment strength.

**ST7 (Decipherment-strength reading rate).** R95/R112 whole-corpus 12% HIGH unchanged. SEAL 2.4% unchanged (n=1080 confirmed at R114). R128 places LA at the 14th percentile of the 0–85% continuum; Etruscan-plateau probability 30–50%; LB-path 15–25%.

**ST8 (A-only sign anchorings).** R99 distributional 0/22 HIGH; R101 text-only 0 HIGH; R121/R125 GA 0/19 four-method agreement; R123 reverse search 0 STRICT cognates contain A-only signs (structural); R124 constraint propagation 2 distinct edges in 1721 inscriptions. R126 elevates ST8 from "method-limited" to **"informationally structural"**: the next move requires NEW DATA (CV image-data, bilingual, corpus expansion), not new methods on existing text.

**ST9 (Pre-Greek vocabulary BH-FDR).** R66 BL=10/0, R102 B14=16/0, R109 non-B14=17/0, R108 union=33/0, R130 Hattic=3/0, R115 Pre-PA=5/0. **R135 tier-2 triple-witness CROSSES BONFERRONI under independence (7/620 vs 0.0148 expected, p=2.92e-17)**. Correlation-aware sensitivity rein-in to p ~ 10⁻⁵ at MODERATE-CORRELATED, still below alpha/620 = 8.07e-5. **R135 is the first single-piece result to cross multiple-comparison correction in the project**, but it does so for the substrate-broad signal (B14 + NB14 + Hattic joint), not for direct H_PREGREEK; H_PREGREEK itself collapses to 0.5% under R136 / R138.

## VI.2 What would move the needle (Stage A/B/C/D, R96 roadmap, unchanged BFs)

| Stage | Name | Years | P(success) | BF | Project control |
|---|---|---|---|---|---|
| A | Corpus expansion (LM IB destruction-layer) | 5 | 30% | 2.0× | NO |
| B | Grid anchoring (22 A-only signs via CV) | 3 | 50% | 5.0× | YES |
| C | Parent-language ID (Pre-PA + Pre-Greek STRICT) | 4 | 35% | 20.0× | YES (partial via R115/R130/R132/R135) |
| D | Bilingual / quasi-bilingual artifact | 3 | 40% | 50.0× | NO |

R114–R139 partially delivered on Stage C: R115 Pre-PA expansion (5 STRICT, 3.89× enrichment), R130 Hattic STRICT (3 hits, 2.42× enrichment), R132 SA-RA2 triple-witness, R135 tier-2 Bonferroni. The cumulative log10-BF in the hierarchical chain from R107 → R136 is +0.3562, primarily driven by R109 + R127 + R135. This is **substantial but well below the R96 projection of +1.3 log10-BF/yr for full Stage C delivery**.

Stage A unchanged: no LM IB destruction-layer archive surfaced 2024–2026. Stage B unchanged: R126's four-method ceiling confirms text-only methods cannot deliver Stage B; CV image-data work remains the route. Stage D unchanged: no bilingual surfaced.

## VI.3 P(decipherment by 2036)

R97 estimate (unchanged): **P(decipherment-strength reading by 2036) ~ 15–30%.**
R128 cross-script benchmark refines to **15–25%** with the 15% end being more historically defensible.
R138 correlation-aware: unchanged.

P(plateau at R113 state, Etruscan-style) ≈ 30–50% (R128).

**Most-leveraged single action**: Stage C parent-language ID — partially delivered as R109 (M6) + R127 (un-syllabarised) + R130 (Hattic STRICT) + R132 (SA-RA2) + R135 (tier-2 Bonferroni). Cumulative R107 → R136 log10-BF = +0.3562 inside the CORE stratum.

**Highest BF/year ratio**: Stage B (grid anchoring of 22 A-only signs via CV). R126 confirms this route is unreachable via text-only methods.

**Most decisive single discovery**: Stage D LM IB-II bilingual artifact. Lowest probability per decade (1–2%), highest impact.

---

# VII. HONEST CONCLUSION

## VII.1 Project state still Kober-tripod era (R95 framing unchanged, R128 cross-script confirmed)

The R95 / R97 / R128 framing by structural analogy with the Linear B decipherment is unchanged:
- 1939 (Blegen, Pylos): corpus doubled — LA equivalent NOT pending.
- 1948 (Kober, tripod): 3-sign tripod paradigm + sign-grid scaffolding — **LA equivalent: ARRIVED**.
- 1952 (Ventris): identification of parent language — **LA equivalent: NOT ARRIVED**.
- 1953 (Ventris–Chadwick): formal decipherment — **LA equivalent: NOT IN PROSPECT under current methods.**

R128 confirms via the broader script-decipherment continuum: LA's nearest neighbour by composite features is Indus (distance 0.174); interpretively closer analogue is the Kober-1948 LB state (0.371). The LB-style 4-year Kober → Ventris breakthrough was an OUTLIER enabled by an attested parent language, a quasi-bilingual onomasticon, and a doubled corpus — none of which LA has. The Maya-path (30-year acceptance delay) and the Etruscan plateau (150 years without breakthrough despite a bilingual) are EQUALLY plausible LA futures.

## VII.2 The H_NEO posterior is more defensible than R113

Three concrete improvements since R113:

1. **SA-RA2 triple-witness (R132)** is the strongest single substrate cognate in the project, at independence-null joint probability ~3.5×10⁻⁶ per LA-CORE word. Catalogue-bias defused at the lemma level because the three traditions select non-overlapping phonotactic markers.
2. **6/7 toponymic tier-2 cohort (R135)** directly instantiates R71's substratum-loss profile and crosses Bonferroni under independence. Correlation-aware p ≈ 10⁻⁵ at MODERATE-CORRELATED.
3. **R138 correlation-aware sensitivity** shows H_NEO 75.83% is robust as a modal verdict under every correlation scenario (range [70.95%, 75.83%]), with mixture mean 73.93%. Headline 75.83% over-states by ~0.5 pp relative to the moderate-correlated point estimate.

The CORE marginal posterior at R136 is the **highest-confidence H_NEO position in the project's hierarchical-Bayesian chain so far**. Joint modal (H_NEO, H_TYR_GENETIC, H_HITTITE) at 24.33% is the **highest joint-modal probability** in any project round.

## VII.3 But the limits are also sharper

R126's four-method ceiling on the 22 A-only signs is now **established as structural, not algorithmic**. R123's zero STRICT cognates containing A-only signs is the cleanest single demonstration: the strongest cognate evidence the project possesses is precisely the evidence that, by construction, cannot anchor the residue. This raises the bar for ST8 (A-only anchoring) above what text-only methods can achieve, and shifts the project's residual decipherment potential further toward Stage D (bilingual) and CV image-work.

R127's reversal of the R55 "Pre-Greek closest" ranking removes one of the project's most-cited within-family identifications. The H_PREGREEK hypothesis at 0.5% (R136 / R138) is now at near-floor; the broad Pre-Greek-area family identification survives only because H_NEO and H_ANATOLIAN jointly own ~97% of CORE mass.

## VII.4 Etruscan-plateau scenario at 30–50%

R128's most consequential single finding for R139's honesty: **the Etruscan-plateau probability over the next two decades is 30–50%**. Etruscan has been at a structurally-similar plateau for 150 years: read script, identified Tyrsenian family, 13,000 inscriptions, one (40-word) bilingual, and still only 10–30% lexeme reading. LA has a WEAKER starting position than Etruscan (no read script for 22 A-only signs, no bilingual at all). The Etruscan plateau is therefore not a worst-case ceiling; it is a non-trivial-probability central scenario.

The project's stratification model, methodological infrastructure, falsifier ledger, translation pipeline, and substrate-family identification are all robust enough to survive a 30-year Etruscan-style plateau. The deliverable would be **not a decipherment, but a defensible state-of-the-art typological + stratigraphic model + functional translation pipeline + 36-falsifier pre-registered scientific programme**. This is the realistic deliverable horizon.

## VII.5 P(decipherment by 2036) ≈ 15–25% (R128's number, unchanged by R138)

R138's correlation-aware sensitivity correction does NOT undermine the H_NEO modal verdict (H_NEO is still the highest-probability CORE hypothesis under every correlation scenario). It DOES rein in the headline confidence from 75.83% (R136) to 73.93% (mixture mean) with credible interval [70.95%, 75.83%]. The trajectory placement under R97 / R128 / R138 is unchanged: P(decipherment by 2036) = 15–25%, P(substantial progress sub-Ventris) = 30–45%, P(Etruscan-plateau) = 30–50%.

## VII.6 The honest one-sentence verdict (R139)

The gap between project-current-state and Ventris-Chadwick-class decipherment is HONEST, QUANTIFIED, and KNOWN: H_NEO posterior credible interval [70.95%, 75.83%] under correlation-aware sensitivity (R138), whole-corpus HIGH rate gap 5.1× (R97), four-method ceiling on A-only signs established as structural (R126), Etruscan-plateau probability 30–50% (R128); the project has not produced a decipherment, but has produced a stratified linguistic model, a functional translation pipeline, a Bonferroni-significant single-piece result for the first time (R135), a triple-witnessed substrate cognate (R132), and a four-method-ceiling diagnosis that delimits where text-only methods can and cannot go.

---

# VIII. WHAT HAS CHANGED SINCE STATE_R113.md

| Aspect | STATE_R113 | STATE_R139 | Driving rounds |
|---|---|---|---|
| **CORE H_NEO MIDLINE** | 67.44% | **73.93% mixture (95% CI [70.95%, 75.83%])** | R127 (R129 fold), R135 (R136 fold), R138 (CI) |
| H_PREGREEK CORE | 4.60% | **0.85% (R129) / 0.50% (R136)** | R127 un-syllabarised |
| H_ANATOLIAN CORE | 19.71% | 21.12% | R127, R135 |
| H_ISOLATE CORE | 6.11% | 1.84% | R135 (redistribution) |
| Joint modal (coupled) | 22.10% | **24.33%** | R127 + R135 fold-ins |
| Pre-Greek-area combined | 91.75% | **97.45%** | R127 collapse of PG raises NEO + ANA + PG sum |
| **R55 syllabarised ranking** | Pre-Greek closest | **Pre-Greek farthest under R127 un-syllabarised** | R127 |
| Beekes 2014 reference status | "PG family vicinity" | Vicinity confirmed at toponym layer (R135 6/7); PG-itself FARTHEST in native script (R127) | R127, R135 |
| Hattic position | Layer-2 sub-component | **Closest single external phonotactic + lemma comparator (R127, R131)** | R127, R130, R131, R132 |
| **A-only signs (22)** | "method-limited LOW" | **"structurally LOW via 4-method ceiling" (R126)** | R121, R122, R123, R124, R125, R126 |
| Strongest single cognate | SI-KA / MA-RU / A-TA-RE (Tyrsenian, L1) | **SA-RA2 (triple-witnessed substrate, R132)** | R130, R131, R132 |
| Bonferroni-significant single piece | NONE | **R135 tier-2 (7/620 vs 0.0148, p=2.92e-17)** | R135 / R136 |
| Cross-script percentile | Not benchmarked | **14th percentile (LA midpoint 12% on 0-85% continuum)** | R128 |
| Closest script analogue | Not benchmarked | **Indus by features, LB-Kober-1948 interpretively** | R128 |
| **Etruscan-plateau scenario** | "comparable class (R71)" | **30–50% over next two decades** | R128 |
| P(decipherment by 2036) | 15–30% | **15–25%** | R128 (refinement; R97 unchanged) |
| Translation HIGH aggregate | 12.0% | 12.0% unchanged | R112 (unchanged through R114–R139) |
| SEAL count | "1080 / 62.8%" | 1080 confirmed at R114 | R114 seal inventory |
| Falsifier ledger | 36 falsifiers, 0.855 | Unchanged | R72 (no R114–R139 changes) |
| Falsifier fired | None pending R72 | None R114–R139; R55 ranking retired by R127 | R127 |
| GA decipherment | Not attempted | v1 (R121/R122) and v2 (R125) both ceiling-bound | R121, R122, R125 |
| Reverse search | Not attempted | Zero STRICT cognates contain A-only (R123, structural) | R123 |
| Constraint propagation | Not attempted | 2 distinct multi-A-only edges in entire corpus (R124) | R124 |
| Pre-PA expansion (M2) | R109 Kh09 subset (1 STRICT) | R115: 5 STRICT, 3.89× enrichment, 189 items | R115 |
| Mycenaean substrate | Not tested in R113 | R118: 76 SHAPE-match LB lemmata; null p=0.43 due to syllabary confound | R118 |
| Substrate cognate confidence | Per-lemma single-catalogue | Triple-witness available for SA-RA2 (R132) + 7 tier-2 (R135) | R130, R131, R132, R133, R135 |

---

# IX. CITATIONS

All audit scripts cited below are in `E:/OneDrive/Coding/LinA/analysis/` and produce `*_results.txt` reports in the same directory. Documents in `E:/OneDrive/Coding/LinA/` root.

## IX.1 R114–R139 new audits

- `pre_pa_deeper_r115.py` — **R115 Pre-PA 189-item STRICT database, 5 STRICT survivors, 3.89× enrichment**.
- `mycenaean_substrate_r118.py` — **R118/R119 Mycenaean substrate test, 76 SHAPE-match LB lemmata; LA-LB null p=0.43 due to shared syllabary**.
- `genetic_algorithm_decipherment_r121.py` — R121 GA v1 baseline, 6 seeds × 100 generations.
- `genetic_algorithm_v2_r122.py` — **R122/R125 GA v2 with 4 fixes (F4 expanded, F2 hardened, F6 palaeo, F7 stroke), 11/19 signs at ≥75% cross-seed but disagrees with R124/R79 on 4+ of 6 high-attestation signs**.
- `reverse_search_r123.py` — **R123 backward inference from R109+R103 STRICT cognates: zero contain A-only signs (structural)**.
- `constraint_propagation_r124.py` — **R124 graph-clique search: only 2 distinct multi-A-only edges in 1721 inscriptions**.
- `four_method_ceiling_r126.md` — **R126 4-method-ceiling synthesis document**.
- `la_un_syllabarised_r127.py` — **R127 un-syllabarised native-script L1 comparison: Hattic 1.466 closest, Pre-Greek 3.185 farthest, ρ(R55, R127) = −0.10**.
- `cross_script_benchmark_r128.py` — **R128 11-script reference continuum: LA at 14th percentile, closest=Indus, interpretive=Kober-1948**.
- `hierarchical_bayesian_r129_hattic.py` — **R129 fold-in of R127, H_NEO 67.44% → 70.95%, H_PREGREEK 4.60% → 0.85%**.
- `hattic_strict_r130.py` — **R130 183-item Hattic STRICT database, 3 STRICT survivors (KU-PA×2, SA-RA2), 2.42× enrichment over controls**.
- `sa_ra2_corpus_audit_r132.py` — **R132 SA-RA2 corpus signature: 20 LMIB Haghia Triada administrative tokens, district-clustered with A-SI-JA-KA / KI-RI-TA2**.
- `sa_ra2_case_study_r132.md` — **R132/R133 SA-RA2 triple-witness case study document**.
- `triple_witness_hunt_r133.py` — **R135 tier-2 hunt: 7 LA-CORE MOD+ triple-witnesses, 6/7 toponymic, ratio 473.6×, p=2.92e-17, Bonferroni-significant under independence null**.
- `hierarchical_bayesian_r136.py` — **R136 fold-in of R135, H_NEO 70.95% → 75.83%, joint modal 22.96% → 24.33% coupled**.
- `correlation_aware_bayesian_r138.py` — **R138 5-scenario correlation sensitivity: H_NEO mixture mean 73.93%, 95% CI [70.95%, 75.83%], k_eff ~ 1.8 best guess**.

## IX.2 Pre-R114 reference scripts (cited in R114–R139 fold-ins)

- `la_core_extraction.py` — R55 CLEAN/HEAVY stratum split, chi² 6.8e-7.
- `la_core_phonotactic_signature.py` — R58/R59 CLEAN-CORE phonotactic signature.
- `strict_cognates_vs_anatolian.py` — R59 LAYER_1 vs LAYER_2 separation, log10 BF(Tyr/Anat) = +1.36.
- `cretan_toponym_pregreek.py` — R61 toponym layer BF(any-PG) = 1.88e+05.
- `bayesian_synthesis_r63.py` — R63 flat single-level 6-way, H_NEO 51.0% MIDLINE.
- `lexical_pregreek_bhfdr.py` — R66 6.5× enrichment, BH-FDR-significant = 0.
- `la_core_feature_catalog.py` — R67/R68 LA-CORE feature catalog, R88 PN onomastics 68/13/9/6%.
- `la_core_pregreek_glossary_overlap.py` — R102 B14 16 STRICT, 5.97× enrichment.
- `non_b14_pregreek_r108.py` — R109 M6 non-B14 cross-source, 17 STRICT, 10.68× enrichment.
- `hierarchical_bayesian_r107.py` — R107 M5 hierarchical Bayesian, H_NEO 58.01% CORE.
- `hierarchical_bayesian_r110.py` — R111 M5+M6 combined, H_NEO 67.44%, joint modal 22.10% coupled.
- `whole_corpus_translator_r112.py` — R112 hierarchical-overlay whole-corpus 12.0% HIGH.
- `falsifier_audit_refresh.py` — R72 36 falsifiers, weighted index 0.855.
- `predict_5_falsifiers.py` — R75 NF21–NF25 pre-registration.
- `kober_to_ventris_roadmap.py` — R97 4-stage roadmap.
- `meta_state_r104.py` — R105 9-sub-thesis confidence ladder.

## IX.3 Cited reference documents

- `STATE_R113.md` — R115 baseline consolidated state (superseded by this document).
- `FINDINGS.md` — granular per-round narrative through R139.
- `MONOGRAPH.md` — monograph-style writeup.
- `LA_CORE_REFERENCE.html` — LA-CORE academic reference (R121 refresh).
- `PEER_REVIEW_BRIEF.md` — peer-review-targeted brief.

---

**End of STATE_R139.**

This document supersedes STATE_R113.md as the project's definitive consolidated state. For granular per-round narrative see FINDINGS.md; for the formal monograph see MONOGRAPH.md; for the LA-CORE academic reference see LA_CORE_REFERENCE.html; for the peer-review brief see PEER_REVIEW_BRIEF.md; for the R126 four-method-ceiling synthesis see `analysis/four_method_ceiling_r126.md`; for the R132 SA-RA2 case study see `analysis/sa_ra2_case_study_r132.md`.
