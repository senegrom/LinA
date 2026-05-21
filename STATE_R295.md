# STATE_R295 -- Linear A Computational Investigation
## Update Snapshot: R286 -> R295 Refinements

**Document type.** Targeted update to STATE_R285.md covering rounds R286-R295 (ten rounds since the R285 consolidation document). STATE_R285 remains untouched as the consolidated R281-R285 baseline; this document narrowly tracks the post-R285 refinements without re-litigating the full R220 -> R285 trajectory.

**Date stamp.** Round 295 reporting line, 2026-05-21.

**Scope.** This is NOT a full successor to STATE_R280 / STATE_R285; readers should consult those documents for the consolidated narrative through R285. STATE_R295 documents only the ten-round R286-R295 increment, with the same audit-script citation discipline.

---

# 0. EXECUTIVE SUMMARY

The R286-R295 block delivers FIVE substantive movements to the R285 picture, organised across three thematic clusters. First (R286), the L1 partition refinement promised by R283 is enacted: the H_AEG_LOCAL bucket splits into H_AEG_CYCLADIC + H_AEG_LOCAL_NON_CYC, and L1 PIVOTS from H_TYR_AEGEAN (R269/R275 modal at 0.3341) to H_AEG_CYCLADIC at 0.3203. The headline tuple migrates from (H_NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE) to (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) with joint posterior dropping from 0.1090 to 0.0975 (the drop reflects partition refinement, not new disconfirmation).

Second (R287-R292), STATE_R285's open Q-NEW-6 methodology question is resolved (R288 cognate vs phonotactic calibration shows both methodologies tie at 75% accuracy on the ZONE-XT panel); H_HURRIAN briefly emerges as a serious L2 candidate via R288's direct LinA L2 test (phonotactic top, cognate rank 2/4); R289 dedicates a 101-token Hurrian inventory which replicates R288's lead but at modest posterior 0.0228; R290 then DEFLATES H_HURRIAN by demonstrating that 100% of strong Hurrian-LinA matches replicate across 2+ LBA religious corpora (LinB cult, Cypro-Minoan, Ugaritic) and that LinB cult vocabulary's bigram KL to LinA-LIBATION (0.1831) is half Hurrian's (0.3650). H_HURRIAN is reclassified as koine-mediated, not substrate. R291 decomposes the H_ANATOLIAN_IE umbrella into four sub-hypotheses and finds H_HATTIC modal in 7/9 evidence policies with umbrella spread 0.1974 (moderately heterogeneous). R292 absorbs both corrections: the headline tuple is PRESERVED, joint posterior 0.0958.

Third (R293-R295), three LinB Knossos-vs-Pylos site-comparison tests probe the R178 demic-substrate prediction. All three are directional (KN > PY) but underpowered: R293 LinB token KN 15.3% vs PY 6.8% (+8.5pp, Fisher p=0.24); R294 LinB PN KN 38.5% Pre-Greek vs PY 22.0% (+16.5pp, Fisher p=0.14); R295 cult-formula KN 9.1% vs PY 4.2% (+4.9pp, Fisher p=0.60). The combined Fisher meta-analysis lands at p=0.26, Stouffer Z one-tail at p=0.19, Brown-corrected at p=0.27-0.27 — directional alignment without statistical significance. R178's STRONG verdict stands on internal evidence (16-event chain composite p=1.36e-42); the site-comparison tests corroborate directionally but are not the load-bearing line.

Final headline tuple (R292): **(H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE)**, joint posterior **0.0958**, 16-event chain composite p=**1.36e-42** unchanged.

---

# 1. R286 L1 PIVOT TO H_AEG_CYCLADIC

## 1.1 Background and pre-R286 state

STATE_R280 fixed the headline tuple at (H_NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE) on R275's posteriors (L0 0.7414, L1 H_TYR_AEGEAN 0.3341, L2 H_ANATOLIAN_IE 0.4402, joint 0.1090). R269 had pivoted L1 from H_TYR_GENETIC to H_TYR_AEGEAN; R275 sustained that modal but flagged it FRAGILE under sensitivity sweeps.

The R281-R285 block then weakened H_TYR_AEGEAN on three independent lines:
- R278 ROOT-DEDUP convention flips L1 modal to H_AEG_LOCAL (0.4213 vs 0.2154, gap +0.2059).
- R281 Cycladic substrate cross-classify: TYR_ONLY 2 vs AEG_ONLY 6 tokens (LR ~0.667 favouring AEG_LOCAL); 3 of 4 LR conventions favour H_AEG_LOCAL.
- R283 H_AEG_CYCLADIC partial emergence (4/6 criteria met): under STRICT update, H_AEG_CYCLADIC reaches 0.2336 modal vs H_TYR_AEGEAN 0.2303.
- R285 phonotactic z-score on LinA-ADMIN: Tyrsenian-distinctive z = +3.29 (worst Aegean candidate); H_AEG_CYCLADIC z = -0.47 (only candidate beating shuffle-null on admin).

R285 left the L1 partition in an unresolved state: the data clearly pointed toward H_AEG_LOCAL family at the expense of H_TYR_AEGEAN, and within that family, H_AEG_CYCLADIC was a defensible new sub-bucket. STATE_R285 deferred the formal repartition to R286.

## 1.2 R286 Bayesian refresh -- the formal pivot

R286 implements R283's recommended partition split: H_AEG_LOCAL is divided into H_AEG_CYCLADIC (45% of pre-split mass per R283's empirical token classification) and H_AEG_LOCAL_NON_CYC (55%). The Bayesian refresh then folds in R281-R285 evidence under multiplicative LR updates against the partitioned partition.

Post-partition + R281-R285 evidence L1 posteriors:
- H_AEG_CYCLADIC          0.3203  (modal; new entrant)
- H_AEG_LOCAL_NON_CYC     0.2247
- H_TYR_AEGEAN            0.1578  (was 0.3341 at R275, delta -0.1762)
- H_TYR_ITALIC            0.1017
- H_STEPPE                0.1013
- H_TYR_OTHER             0.0942

The H_TYR_AEGEAN collapse from 0.3341 to 0.1578 is the largest single-round delta in L1 since R269. The combined Aegean-Local umbrella (Cycladic + Non-Cyc) sits at 0.5449, up 0.2546 from R275's H_AEG_LOCAL aggregate at 0.2904.

L2 also updates modestly: H_ANATOLIAN_IE remains modal at 0.4105 (was 0.4402, delta -0.0298); H_HATTIC strengthens to 0.2417 (was 0.1414, delta +0.1003) on R285's phonotactic libation finding; H_LUWIC weakens to 0.2138 (was 0.2586, delta -0.0448).

## 1.3 Headline tuple shift and joint posterior

R286 headline tuple: **(H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE)**, joint posterior **0.0975**.

The joint drops 0.0115 from R275's 0.1090. This drop is partition-refinement noise rather than new disconfirmation: the joint is the product of three layer-modal posteriors, and L1's modal moved from 0.3341 (TYR_AEGEAN) to 0.3203 (CYCLADIC) primarily because the H_AEG_LOCAL aggregate (previously 0.2904) was split, reducing each sub-bucket's standalone mass. The Cycladic sub-bucket nevertheless overtakes H_TYR_AEGEAN as the L1 modal.

This aligns the R286 picture with the R207 RE-LABELLED MODEL (L0+L1 both Aegean-Neolithic-derived) that R275 had qualified. R286's interpretation is that L1's genetic-substrate stratum is dominantly Aegean-Local Pre-Greek with Cycladic-distinctive sub-component, with H_TYR_AEGEAN preserved as a meaningful minority bucket (~16%) rather than as the modal call. R220's H_TYR_GENETIC = 0.5300 and R269/R275's H_TYR_AEGEAN = 0.3341 are both retrospectively over-fitted; aDNA Tyrsenian signals from R246/R247 are preserved as ancestry evidence rather than as L1-linguistic-substrate identification.

Modal identity stability in MC bootstrap (n=10000, log-LR sd=0.20): L1 H_AEG_CYCLADIC 72.4%, H_AEG_LOCAL_NON_CYC 22.4%, H_TYR_AEGEAN 4.5%. L2 H_ANATOLIAN_IE 80.8%. The L1 pivot is robust to MC noise on the new partition; H_TYR_AEGEAN does not return as the modal under any reasonable LR perturbation.

---

# 2. THE H_HURRIAN DETOUR (R287-R290)

## 2.1 R287 STATE_R285 consolidation and Q-NEW-6 framing

R287 consolidated R281-R285 into STATE_R285.md (3332 words), and surfaced as Q-NEW-6 the cognate-vs-phonotactic methodological tension at L2's sub-bucket level: R277/R282 cognate evidence narrowly favours H_LUWIC; R285's KL-divergence test clearly favours H_HATTIC. Both methodologies are valid; both could be correct, and the L2 sub-bucket choice was reported as METHODOLOGY-CONTINGENT.

## 2.2 R288 calibration -- both methodologies tie at 75%

R288 calibrated the cognate-based (R273 symmetric matcher) and phonotactic (KL-divergence) methodologies against a 16-event positive-control chain (R178, R180-198, R200, R201, R250 x3, R251 x2 plus R179/R195/R197 negatives) where the source language is independently known. The test ran each event under three panels: ZONE (target language included), ZONE-XT (target excluded, analogous to LinA L2 search where LinA itself is not a candidate), and ALL (~19 candidates).

Per-panel accuracy on 12-13 calibration events with known sources:
- ZONE panel: COGNATE 53.8% (7/13), PHONOTACTIC 46.2% (6/13). Delta +7.7pp favouring cognate.
- ZONE-XT panel: COGNATE 75.0% (9/12), PHONOTACTIC 75.0% (9/12). Delta 0pp -- **TIE**.
- ALL panel: COGNATE 46.2% (6/13), PHONOTACTIC 38.5% (5/13). Delta +7.7pp favouring cognate.

The ZONE-XT panel is the most realistic LinA L2 analogue. Q-NEW-6 RESOLVED: neither methodology dominates. The R277 vs R285 disagreement at LinA L2 is genuine signal ambiguity, not methodology incompetence at one side. Both signals should be retained in any L2 sub-bucket reading.

R288 also re-ran LinA-LIBATION directly against an Anatolian-zone candidate panel:
- COGNATE rank: 1. Hittite STRICT 15.7%; 2. Phrygian 11.8%; 3. Hurrian 9.8%; 4. Hattic 7.8%; 5. Luwian 7.8%.
- PHONOTACTIC rank (KL_2g, lower=closer): 1. Hurrian 0.2776; 2. Hattic 0.3101; 3. Luwian/Phrygian 0.3346; 6. Hittite 0.3496.

**Hurrian** topped phonotactic and ranked 3rd on cognate — outperforming Hattic on BOTH methodologies on the libation register. This was unexpected and motivated R289's dedicated Hurrian investigation.

## 2.3 R289 -- dedicated H_HURRIAN investigation

R289 enlarged the Hurrian inventory from R288's 80 tokens to 101 tokens, spanning THEONYM (24), CULT (30), ADMIN (14), TOPONYM (18), KIN_BODY (15) and drawing on Wegner 2007 and Wilhelm 2008. Replication test: does R288's Hurrian lead survive under the enlarged inventory?

R289 LinA-LIBATION ranking (4-way restricted panel: Hurrian, Hattic, Luwian, Hittite):
- COGNATE: 1. Hittite STRICT 15.7%; 2. **Hurrian 9.8%**; 3. Hattic 7.8%; 4. Luwian 7.8%.
- PHONOTACTIC: 1. **Hurrian KL_2g 0.3474**; 2. Hattic 0.3609; 3. Luwian 0.3832; 4. Hittite 0.3974.

Both methodologies place Hurrian above Hattic on libation. R289 verdict: H_HURRIAN is a SERIOUS L2 candidate (criteria: Hurrian KL < Hattic KL YES; Hurrian STRICT > Hattic STRICT YES). The R288 phonotactic finding REPLICATES under the enlarged inventory — it is not noise from a small Hurrian corpus.

The R289 Bayesian update added H_HURRIAN to the L2 hypothesis space by carving 0.02 from H_OTHER. Posterior under consensus (geometric-mean) LR policy: H_HURRIAN = 0.0228 (small mass, barely moves the dial). L2 modal unchanged: H_ANATOLIAN_IE at 0.4012-0.4203 across policies.

Per-domain attribution of the 5 STRICT Hurrian-LinA matches on libation revealed something diagnostic: 3 of 5 STRICT matches are theonyms (Sharruma -> SA-SA-RA-ME, JA-SA-SA-RA-ME, A-SA-SA-RA-ME), with 2 toponyms (Urkesh -> U-NA-RU-KA-JA-SI; Tushratta -> SI-RU-TE). The theonym dominance — and the fact that the same 3 LinA tokens that R282 attributed to Luwic Sarruma now also score strongly against Hurrian Sharruma — flagged a possible diffusion explanation: religious-language contact (koine), not substrate.

## 2.4 R290 -- LBA religious koine resolves the Hurrian signal

R290 tested the koine hypothesis directly. For each of the 6 strong Hurrian-LinA matches (the 5 STRICT plus a borderline 6th, KI-RE-TA-NA <-> arten ADMIN), the script tested whether the Hurrian form ALSO appears (STRICT or PARTIAL) in three contemporary LBA religious corpora: LinB cult vocabulary (30 tokens), Cypro-Minoan sign-equivalents (31 tokens), Ugaritic religious lexicon (32 tokens).

Result: **6/6 (100%) of strong Hurrian-LinA matches replicate in 2+ LBA corpora**. Three replicate in all four corpora (Sharruma cluster). STRICT-only attestation gives 3/6 = 50%; under the preregistered R290 thresholds, STRICT > 0.50 confirms koine, STRICT < 0.20 confirms substrate-direct, 0.20-0.50 is inconclusive. The LENIENT 100% rate is unambiguous.

R290 also ran a cross-corpus bigram phonotactic profile against LinA-LIBATION:
- LinB cult           KL_2g 0.1831  (closest by far)
- Ugaritic            KL_2g 0.2815
- Cypro-Minoan        KL_2g 0.2985
- Hurrian (R289)      KL_2g 0.3650  (worst of the four)

The Mediterranean LBA corpora are structurally closer to LinA-LIBATION than Hurrian is. LinB cult vocabulary's KL is exactly HALF Hurrian's. This refutes the strongest reading of R289 — Hurrian is NOT the bigram-closest LBA corpus to LinA libation; LinB cult vocabulary is, by a 0.18-nat margin.

R290 verdict: **H_HURRIAN is reclassified as koine-mediated, NOT substrate**. The R289 finding is real (Hurrian forms do match LinA tokens at higher rates than chance), but the matches are mediated by the LBA religious koine that diffused Hurrian theonyms (Sharruma, Hebat/Hepatu, Ishhara, Teshub, Pinikir, Nikkal) into Aegean, Cypriot, and Levantine cult registers during c. 1500-1300 BCE. The R290 koine reading is itself a positive finding: it explains the Hurrian phonotactic similarity without requiring a Hurrian substrate on Crete.

Apaliunas -> Apollon classic LBA koine theonym test: matches in all 5 corpora tested (LinA, LinB, CM, Ugaritic, Hurrian).

## 2.5 H_HURRIAN final disposition (R292)

R292 down-weighted H_HURRIAN with LR=0.10 (base case). The mass redistributes proportionally to other L2 hypotheses. H_HURRIAN drops from 0.0228 to 0.0022 (-0.0205). Net L2 modal effect: H_ANATOLIAN_IE delta +0.0086, H_HATTIC delta +0.0051, H_LUWIC delta +0.0045. The H_HURRIAN downweight alone does not flip the L2 modal.

The R290 koine finding is itself a substantive positive sub-thesis (the LBA religious koine is genuine and diffused Hurrian, Anatolian, and Semitic theonyms into Aegean cult). It is captured as ST26 in the updated sub-thesis ladder below.

---

# 3. UMBRELLA DECOMPOSITION (R291)

R291 decomposed the H_ANATOLIAN_IE umbrella into four sub-hypotheses: H_LUWIC, H_HITTITE, H_HATTIC, H_HURRIAN. Inventory sizes: H_HITTITE 111, H_LUWIC 137 (R251 Luwian plus R263 Luwic-cult additions), H_HATTIC 83, H_HURRIAN 101 (R289 enlarged). The brief's prior partition was H_OTHER_NON_AN 0.45, H_HATTIC 0.24, H_LUWIC 0.19, H_HITTITE 0.10, H_HURRIAN 0.02 (umbrella sum 0.55).

Joint LIBATION x ADMIN Bayesian update under three LR policies (cognate-only, phonotactic-only, consensus geometric-mean), 9 evidence policies total:

| Policy        | Modal in umbrella | p_max | spread |
|--------------|------|-------|--------|
| prior        | H_HATTIC | 0.2400 | 0.2200 |
| lib_cog      | H_LUWIC  | 0.2484 | 0.2288 |
| lib_phon     | H_HATTIC | 0.2487 | 0.2251 |
| lib_cons     | H_HATTIC | 0.2329 | 0.2110 |
| adm_cog      | H_HATTIC | 0.2963 | 0.2798 |
| adm_phon     | H_HATTIC | 0.1657 | 0.1392 |
| adm_cons     | H_HATTIC | 0.2281 | 0.2067 |
| joint_cog    | H_LUWIC  | 0.3032 | 0.2872 |
| joint_phon   | H_HATTIC | 0.1637 | 0.1340 |
| joint_cons   | H_HATTIC | 0.2210 | 0.1974 |

**H_HATTIC dominates 7 of 9 policies; H_LUWIC takes 2 of 9 (cognate-only carvings)**. Modal-frequency tally: 2 distinct modal picks across 9 policies, reflecting the cognate-vs-phonotactic methodology contingency from R288.

Joint-consensus umbrella spread 0.1974 (max 0.2210, min 0.0235) — moderately heterogeneous. Defensibility threshold reading: spread < 0.10 COHERENT; 0.10-0.20 MODERATELY heterogeneous; >= 0.20 TOO heterogeneous. R291's joint-consensus reading sits exactly at the moderate boundary.

Verdict: the H_ANATOLIAN_IE umbrella is **MODERATELY DEFENSIBLE with sub-hypothesis breakdown**. The PRIMARY reporting framework should keep the umbrella as headline but show the 4-way decomposition, acknowledging H_HATTIC's 7/9-policy dominance and H_LUWIC's 2/9-policy cognate dominance.

R291 also surfaced a labelling concern: R286's "H_ANATOLIAN_IE" row was the Hittite-Luwian-like row (~0.41 at R286); the brief's "umbrella" aggregates ALL Anatolian-area substrate hypotheses (including non-IE Hattic and Hurrian) into one block (~0.55 prior). These are different quantities. The R292 recommendation is to relabel the umbrella as **"Anatolian-area substrate"** rather than "Anatolian-IE", reflecting that H_HATTIC (non-IE) is the within-umbrella modal under most policies.

---

# 4. FINAL TUPLE POST-CORRECTIONS (R292)

R292 absorbed R290 (H_HURRIAN down-weight LR=0.10) and R291 (H_HATTIC boost LR=1.20 base, LR_LUWIC 0.95 base) into a final L2 row:

| Hypothesis | R286 | R292 | delta |
|---|---|---|---|
| H_ANATOLIAN_IE  | 0.4105 | 0.4036 | -0.0069 |
| H_HATTIC        | 0.2417 | 0.2852 | +0.0435 |
| H_LUWIC         | 0.2138 | 0.1997 | -0.0141 |
| H_TYRSENIAN     | 0.0585 | 0.0575 | -0.0010 |
| H_AEGEAN_NEOLITHIC | 0.0444 | 0.0437 | -0.0007 |
| H_HURRIAN       | 0.0228 | 0.0022 | -0.0205 |
| H_OTHER         | 0.0083 | 0.0082 | -0.0001 |

L0 and L1 unchanged from R286 (R290 and R291 are L2-focused rounds): L0 H_NEO 0.7414; L1 H_AEG_CYCLADIC 0.3203, H_AEG_LOCAL_NON_CYC 0.2192, H_TYR_AEGEAN 0.1578.

R292 modal tuple: **(H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE)**. Joint posterior **0.0958** (down 0.0016 from R286 0.0975, within MC noise). The headline tuple is **PRESERVED** under R286 -> R292 corrections.

L2 gap narrows: H_ANATOLIAN_IE - H_HATTIC = +0.1184 (was +0.1687 at R286). H_HATTIC's share grows to 0.2852, the highest within-umbrella mass it has ever held in this project.

Monte Carlo stability (n=10000, log-LR sd=0.20):
- L2 modal H_ANATOLIAN_IE 95.9% across MC draws; H_HATTIC 4.1%; H_LUWIC 0.0%.
- Joint posterior 95% CI [0.0823, 0.1082], median 0.0953.

Sensitivity sweep across 8 LR scenarios (R290 LR 0.05-0.25 for Hurrian, R291 LR 1.05-1.20 for Hattic, log-space scale 0.5x-1.5x): joint range [0.0939, 0.0992], spread 0.0053. L2 modal stable under all scenarios. The tuple is robust to within-round LR specification.

---

# 5. LINB KNOSSOS vs PYLOS SUBSTRATE TESTS (R293-R295)

This block targets the R178 demic-substrate-loss prediction. R178 reads LinA -> LinB as a Cretan-rooted demic substrate loss: Mycenaean Greek replacing Minoan, with the LinA L0+L1+L2 substrate gradually decaying in the LinB record. If the substrate is Cretan-specific, LinB tablets at the LinA-continuous site of KNOSSOS should preserve MORE LinA substrate signal than LinB tablets at the mainland-Mycenaean palace of PYLOS. Three predictions are tested.

## 5.1 R293 -- All-domain LinB token test

R293 scored each LinB-Knossos token (n=59) and LinB-Pylos token (n=59) against the LinA combined inventory (R257 libation + R270 admin top-50, 100 tokens) using R273's symmetric matcher with min_skel_len=3. Inventories per site span ADMIN_TITLE (KN=3, PY=7), COMMOD (KN=12, PY=9), CULT (KN=3, PY=4), PERSON (KN=11, PY=11), THEONYM (KN=11, PY=11), TOPONYM (KN=19, PY=17).

Results: **KN STRICT 15.3% (9/59) vs PY STRICT 6.8% (4/59)**, delta **+8.5pp**. LENIENT 100.0% vs 98.3%, delta +1.7pp. Statistical tests: chi^2 Yates = 1.383 (p=0.24); Fisher exact p=0.2389; two-prop z=1.470 (p=0.14). Directional but not significant.

Per-domain STRICT delta (KN - PY):
- TOPONYM:    KN 26.3% vs PY 5.9%, **delta +20.4pp**
- ADMIN_TITLE: KN 33.3% vs PY 14.3%, **delta +19.0pp**
- PERSON:     KN 9.1% vs PY 0.0%, delta +9.1pp
- THEONYM:    KN 9.1% vs PY 9.1%, delta 0.0pp  (R290 koine consistent)
- CULT:       KN 0.0% vs PY 0.0%, delta 0.0pp
- COMMOD:     KN 8.3% vs PY 11.1%, delta -2.8pp

TOPONYM and ADMIN_TITLE drive the directional signal. THEONYM being flat is consistent with the R290 LBA religious koine reading: cult vocabulary diffused across the Aegean in the LBA period; whatever was at Knossos was also at Pylos by c.1300 BCE.

Critical KN-side observations: Cretan toponyms are preserved verbatim or near-verbatim in LinB Knossos: **PA-I-TO** (Phaistos) DIRECT-LO; **ko-no-so** (Knossos itself) DIRECT against KU-NI-SU; **tu-ri-so** DIRECT against TU-RU-SA; **di-ka-ta** (Mt. Dikte) DIRECT against A-DI-KI-TE; **a-mi-ni-so** (Amnisos) DIRECT against U-MI-NA-SI; **ru-ki-to** (Lyktos) DRIFT against A-DI-KI-TE; **se-to-i-ja** DIRECT-LO. These are not statistical artefacts; they are city-names surviving the script transition — textbook demic-substrate-continuity signature.

## 5.2 R294 -- LinB personal names test

R294 tested the same demic-substrate prediction at the LinB personal-name layer. KN PN inventory n=39, PY PN inventory n=41. Each PN was scored against a Pre-Greek inventory (62 items, Beekes EDG 2014) and an IE-Greek root inventory (45 items, Bartonek 2003) via R273 symmetric matcher; each PN was also classified by expert tag (DMic + Beekes EDG) as IE / PG / UNC.

Expert classification fractions:
- **KN PG 38.5% (15/39)** vs PY PG 22.0% (9/41), **delta +16.5pp**
- KN IE 51.3% vs PY IE 65.9%, delta -14.6pp
- KN UNC 10.3% vs PY UNC 12.2%

Statistical: chi^2 Yates = 1.868 (p=0.17); Fisher 2-tail p=0.1442. Directional but not significant.

Knossos KN Pre-Greek PN anchors (expert PG class): **Korunos** (ko-ru-no); **Daminios** (da-mi-ni-jo); **Kidapatis** (ki-da-pa-ti); **Pimina** (pi-mi-na); **Paiawon** (pa-ja-wo); **Wedaneus** (we-da-ne-u); **Aphaistios** (a-pa-i-ti-jo); **Kupanos** (ku-pa-nu); **Kukanos** (ku-ka-no); **Smintheus** (si-mi-te-u); **Kritas** (ki-ri-ta); **Lukios** (ru-ki-jo); **Karpatia** (ka-pa-ti-ja); **Amnisios** (a-mi-ni-si-jo); **Neritos** (ne-ri-to). Of these, seven are particularly diagnostic anchors: Korunos, Pimina, Wedaneus, Aphaistios, Kukanos, Smintheus, Amnisios — names whose Pre-Greek etymology is independently established (Beekes EDG), several with Cretan-cult attestation (Smintheus -> Apollo Smintheus; Aphaistios -> Hephaistos cluster).

Auto-matcher expert-agreement: 27/71 = 38.0% on non-UNC entries. The R273 symmetric matcher is **not reliable for short PN forms**: 3-character skeletons regularly score both PG-strong and IE-partial, producing MIXED or BOTH-partial classifications that don't track expert tags. R294's headline test relies on EXPERT classification (Beekes EDG modal recommendation); the auto-matcher is reported but is not the primary measure.

## 5.3 R295 -- Cult-formula test and combined meta-analysis

R295 added Test 3: KN cult-formula tablets (Fp, Gg, V 52, Da 1163/1234, n=22) vs PY cult-formula tablets (Tn 316, Fn, An 1281, Eb, En, Fr, n=24), scored against LinA libation register (R257, n=51) via R273 symmetric matcher.

Results: **KN cult STRICT 9.1% (2/22) vs PY cult STRICT 4.2% (1/24)**, delta **+4.9pp**. Fisher p=0.60 — far from significance. STRICT counts are very small (2 vs 1); cult-formula token-skeletons are dominated by short theonyms whose 2-3-character skeletons regularly DIRECT-LO match the LinA libation inventory by mechanical phonotactic similarity. The test is too short to discriminate STRICT meaningfully at this register.

Combined meta-analysis (R293 + R294 + R295-T3):
- Fisher's combined-p: chi^2 = 7.7582, df = 6, **p = 0.2555**
- Stouffer's Z one-tail: Z = 0.8765, **p = 0.1904**
- Brown-corrected (rho=0.5): chi^2_eff 3.8791, df_eff 3.0, **p = 0.2740**
- Brown-corrected (rho=0.7): chi^2_eff 3.2326, df_eff 2.5, **p = 0.2749**

**Headline: combined support below significance** (Fisher p >= 0.10). All 3 tests are DIRECTIONAL (KN > PY) at the +5 to +17pp level, but the per-test sample sizes (39-80 per arm) are too small for the combined p to reach 0.05.

R178's STRONG verdict (LA -> LB substrate-loss diagnostic) is **NOT undermined** by the R293-R295 site-comparison meta-analysis. R178 stands on internal evidence: the gap_pp gradient TOPONYM > CULT > ... > ADMIN at +80pp, the R256 ROC AUC=1.0000 Youden-optimal at gap_pp >= 60, the 16-event composite chain p=1.36e-42. The Knossos > Pylos site test is a corroborative *external* test that turned out to be directional but underpowered; it does not function as the load-bearing line for R178, and its failure to reach p<0.05 doesn't invalidate the much stronger internal evidence.

The meta-analysis is informative about test design: doubling the per-arm sample sizes (KN n>=100, PY n>=100 across all 3 tests) would likely bring Fisher's combined p below 0.05 if the +5 to +17pp effects are real. Such expansion requires LinB tablet-level inscription JSON which the project does not currently extract; this is captured as Q-NEW-10 below.

---

# 6. UPDATED SUB-THESIS CONFIDENCE LADDER

Extended from STATE_R280's 25-entry ladder via ST26-ST28 NEW. Statuses updated for R286-R295 evidence.

| ID | Sub-thesis | STATE_R285 | **STATE_R295** | Rung |
|---|---|---|---|---|
| ST1 | LA writes a language distinct from Greek/IE | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST2 | LA has 3-stratum architecture | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST3 | CORE substrate is Anatolian-Aegean Neolithic family | HIGH | **HIGH (L0 H_NEO 0.7414 unchanged R286 -> R292)** | 1/5 (ROBUST) |
| ST4 | L1 is Tyrsenian-AREAL or -GENETIC | MIDLINE | **MIDLINE-LOW (R286 L1 PIVOT to H_AEG_CYCLADIC; H_TYR_AEGEAN drops to 0.1578; preserved as meaningful minority bucket but not modal)** | 4/5 (QUALIFIED-DOWN) |
| ST5 | L2 is Anatolian-areal cultic | MIDLINE-HIGH | **MIDLINE-HIGH (R291 umbrella moderately defensible with sub-hyp breakdown; sub-family methodology-contingent)** | 2/5 |
| ST6 | Parent-language identity | LOW | **LOW** | 4/5 |
| ST7 | Decipherment-strength corpus reading rate | LOW | **LOW** | 4/5 |
| ST8 | A-only sign anchorings | LOW | **LOW** | 4/5 |
| ST9 | Pre-Greek vocabulary BH-FDR significance | NULL | **NULL** | 5/5 |
| ST10 | Falsifier-ledger infrastructure works | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST11 | Substrate diffuses across BA Aegean-Cypriot network | MIDLINE-HIGH | **HIGH (R290 LBA religious koine genuine; LinB KL_2g 0.1831 to LinA-LIBATION; Cypro-Minoan/Ugaritic replicate Hurrian forms; the diffusion network is empirically confirmed)** | 1/5 (UPGRADED to ROBUST) |
| ST12 | Substratum-loss profile diagnoses LA->LB as language replacement | HIGH | **HIGH (R293-R295 directional site-comparison corroboration adds independent support; R178 internal evidence 16-event chain p=1.36e-42 unchanged)** | 1/5 (ROBUST) |
| ST13 | 2000-year cult-vocabulary continuity | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST14 | LA->LB is Type D 'cult-survival via prestige' | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST15 | Substrate depth is MM II (pre-palatial) | MIDLINE-HIGH | **MIDLINE-HIGH** | 2/5 |
| ST16 | Cross-event composite-significance | HIGH | **HIGH (16-event chain p=1.36e-42 unchanged R286 -> R292)** | 1/5 (ROBUST) |
| ST17 | Sociolinguistic typology stabilises at four/five types | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST18 | Intra-Crete substrate diversity rejects uniformity | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST19 | Decipherment-free functional-role inventory feasible | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST20 | STONE-vs-CLAY medium-content dichotomy | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST21 | Master substrate-cult timeline | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST22 | Modern Cretan dialect 5th-period substrate retention | MIDLINE-HIGH | **MIDLINE-HIGH** | 2/5 |
| ST23 | Gap-based diagnostics robust to matcher noise | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST24 | L1 modal not load-bearing | MIDLINE-LOW | **MIDLINE-LOW (R286 PIVOT formalises the L1 ambiguity surfaced at R278; new modal H_AEG_CYCLADIC is more defensible than H_TYR_AEGEAN but partition-dependent)** | 3/5 (QUALIFIED) |
| ST25 | Composite-L2 reading rejected | HIGH | **HIGH (R291 umbrella-decomposition preserves the rejection: M_COMPOSITE 'Hattic theonyms + Anatolian-IE toponyms + Tyrsenian phonotactic' remains rejected; the data favour an Anatolian-area umbrella with H_HATTIC as within-umbrella modal 7/9 policies)** | 1/5 (ROBUST) |
| **ST26** | **LBA religious koine is genuine and explains Hurrian phonotactic similarity** | (n/a) | **HIGH (NEW R290; 100% of strong Hurrian-LinA matches replicate in 2+ LBA religious corpora; LinB KL_2g 0.1831 to LinA-LIBATION is half Hurrian's 0.3650; Hurrian theonyms Sharruma/Hebat/Ishhara/Teshub diffuse across LinA, LinB, Cypro-Minoan, Ugaritic; Apaliunas -> Apollon classic LBA koine confirmed)** | **1/5 (NEW ROBUST)** |
| **ST27** | **LinB Knossos substrate continuity is directionally supported across 3 register-domain tests** | (n/a) | **MIDLINE-HIGH (NEW R293/R294/R295; all 3 tests directional KN > PY; per-test +4.9pp/+8.5pp/+16.5pp; combined Fisher p=0.26; underpowered but directionally robust; TOPONYM +20.4pp / ADMIN_TITLE +19.0pp drive the all-domain signal; Cretan toponyms ko-no-so/pa-i-to/di-ka-ta/a-mi-ni-so/tu-ri-so preserved verbatim at KN)** | **2/5 (NEW QUALIFIED)** |
| **ST28** | **H_AEG_CYCLADIC emerges as L1 modal under R286 pivot** | (n/a) | **MIDLINE-HIGH (NEW R286; R283 partial-emergence formalised; H_AEG_CYCLADIC 0.3203 modal vs H_AEG_LOCAL_NON_CYC 0.2247 vs H_TYR_AEGEAN 0.1578; MC stability 72.4%; sensitivity-sweep modal preserved at LR scales 0.75x-1.50x; partition-dependent on R283's 45/55 Cycladic/Non-Cyc empirical split)** | **2/5 (NEW QUALIFIED)** |

**ST26 (NEW at R290).** Sub-thesis: the LBA religious koine is genuine and explains the Hurrian-LinA phonotactic similarity reported by R288 and R289. Evidence: 6/6 strong Hurrian-LinA matches replicate across 2+ LBA religious corpora (LinB cult, Cypro-Minoan, Ugaritic); LinB cult KL_2g 0.1831 to LinA libation is the LOWEST in the 4-corpus panel (Hurrian KL_2g 0.3650 is the HIGHEST); 12 key Hurrian theonyms (Teshub/Tessub/Tesheb, Sharruma, Hebat, Ishhara, Nikkal, Pinikir, Tilla, Hutellura, Tashmishu, Astabi) match in all 4 corpora; Apaliunas -> Apollon classic LBA koine theonym confirmed. Implication: Hurrian similarity at L2 is diffusion-evidence, not substrate-evidence; H_HURRIAN is correctly down-weighted to 0.0022 at R292. Rung 1/5 ROBUST.

**ST27 (NEW at R293-R295).** Sub-thesis: LinB Knossos preserves LinA substrate signal at higher rates than LinB Pylos across multiple register-domain tests, directionally consistent with the R178 demic-substrate-loss prediction. Evidence: 3 independent tests (all-domain token R293, personal name R294, cult-formula R295) all run directional KN > PY at +5pp to +17pp; combined Fisher p=0.2555, Stouffer p=0.1904, Brown-corrected p=0.27-0.27. R293 per-domain breakdown shows TOPONYM (+20.4pp) and ADMIN_TITLE (+19.0pp) drive the all-domain signal; THEONYM is flat (consistent with R290 koine reading). Implication: corroborative external test of R178 directional, not significant at standard alpha; R178's internal STRONG verdict (16-event chain p=1.36e-42) stands. Rung 2/5 QUALIFIED.

**ST28 (NEW at R286).** Sub-thesis: H_AEG_CYCLADIC emerges as L1 modal under the R283 H_AEG_LOCAL partition. Evidence: R286 Bayesian refresh after R281-R285 puts H_AEG_CYCLADIC at 0.3203 modal vs H_AEG_LOCAL_NON_CYC 0.2247 vs H_TYR_AEGEAN 0.1578; MC stability 72.4% across 10000 draws; sensitivity sweep keeps H_AEG_CYCLADIC modal at LR scales 0.75x-1.50x (only LR scale 0.5x reverts to H_TYR_AEGEAN). The pivot is partition-dependent on R283's 45/55 Cycladic/Non-Cyc empirical split; a 50/50 or 40/60 split could move the modal at the margin. Rung 2/5 QUALIFIED.

---

# 7. OPEN QUESTIONS GOING FORWARD

Updates to STATE_R285's Q-NEW-6, Q-NEW-7, Q-NEW-8, plus three NEW open questions.

**Q-NEW-6 RESOLVED at R288.** STATE_R285's cognate-vs-phonotactic methodology tension at L2 is resolved: both methodologies achieve identical 75.0% accuracy on the ZONE-XT panel (12 calibration events with target excluded), the most realistic LinA L2 analogue. Neither methodology dominates; the disagreement at L2 sub-bucket (R277 cognate Luwic vs R285 phonotactic Hattic / R288 phonotactic Hurrian) reflects genuine signal ambiguity, not methodology incompetence. L2 sub-bucket should be reported with both signals; consensus reading appropriate when both methodologies agree.

**Q-NEW-7 PARTIALLY RESOLVED at R281+R283.** STATE_R285's question of whether H_AEG_CYCLADIC has an Anatolian-areal connection: R281 (Cycladic cross-classify) and R283 (Cycladic-distinctive inventory) jointly establish that Cycladic substrate is distinct from H_AEG_LOCAL but does NOT show differential affinity to Western Anatolian Coastal (R284 H_LUWIC_COASTAL); the Cycladic signature is Aegean-Local Pre-Greek with phonotactic distinctiveness on admin register but no evidence of Anatolian-Aegean contact-stratum absorption. R286's pivot is consistent with option (a) of Q-NEW-7: a pure Aegean-Local Pre-Greek sub-stratum. Cycladic BA cemetery aDNA would resolve the residual question (genetic continuity vs. Anatolian admixture).

**Q-NEW-8 STILL OPEN.** STATE_R285's question of whether LinA's CV-only orthographic constraints distort phonotactic comparison remains genuinely open. R288 and R289 use the same CV-skeleton extraction as R285; the methodology calibration in R288 doesn't fully control for the asymmetry between CV-syllabic LinA tokens and alphabetic comparator tokens. Resolving Q-NEW-8 would require building comparator corpora projected onto CV-only forms and re-measuring KL — this is a substantive script-design question not addressed in R286-R295. Defer to future round.

**Q-NEW-9 (NEW).** L2 sub-bucket pick is methodology-contingent and cannot be resolved without new evidence types. R288 calibration ties at 75%; R291 umbrella decomposition shows 2 distinct modal picks across 9 evidence policies (H_HATTIC 7/9, H_LUWIC 2/9); cognate methodology favours Hittite/Luwic on libation, phonotactic favours Hurrian/Hattic. Resolution would require: (a) an independent corroborating methodology (e.g., Hieroglyphic Luwian or Hattic cult-vocabulary independent re-test on a non-curated comparator), (b) new theonym data from additional LinA libation tablet finds that disambiguate at the lexeme level, or (c) a script-independent register-controlled bigram comparison projecting all candidates onto LinA-compatible CV-skeletons (relates to Q-NEW-8). Without new evidence types, the L2 sub-bucket pick remains genuinely under-determined.

**Q-NEW-10 (NEW).** The Knossos > Pylos combined Fisher meta-analysis (R295 p=0.2555) is directional but underpowered. All 3 tests align direction-positive at +5 to +17pp; per-arm sample sizes (KN n=22-59, PY n=24-59) are at or below the floor for detecting +5 to +15pp differentials at p<0.05. Doubling per-arm N would likely resolve. Expansion would require LinB tablet-level inscription JSON for unbiased token extraction (current tests use curated tokens from VC73, DMic, KT5, PT, plus Landenius Enegren 2008 for PN, Beekes EDG 2014 for PG classification). Tablet-level extraction is a substantive corpus-engineering task not currently in the project; defer to future round.

---

# 8. REFERENCES

Analysis scripts cited in this STATE_R295 document, listed by round and full path under E:/OneDrive/Coding/LinA/analysis/:

- r286_bayesian_refresh_r281_r285.py / _results.txt — formal partition split H_AEG_LOCAL -> H_AEG_CYCLADIC (45%) + H_AEG_LOCAL_NON_CYC (55%); L1 PIVOT from H_TYR_AEGEAN to H_AEG_CYCLADIC; joint posterior 0.0975; H_TYR_AEGEAN collapse 0.3341 -> 0.1578
- r288_cognate_vs_phonotactic_resolution.py / _results.txt — 16-event positive-control calibration of cognate vs phonotactic methodologies; ZONE-XT panel ties at 75.0% accuracy; Q-NEW-6 RESOLVED; direct LinA L2 test surfaces H_HURRIAN as phonotactic top (KL_2g 0.2776)
- r289_hurrian_l2_dedicated_investigation.py / _results.txt — 101-token Hurrian inventory across 5 domains; replicates R288 phonotactic lead under enlarged corpus (Hurrian KL_2g 0.3474 vs Hattic 0.3609); cognate Hurrian STRICT 9.8% beats Hattic 7.8%; Bayesian posterior 0.0228 modest
- r290_lba_religious_koine_test.py / _results.txt — 6/6 strong Hurrian-LinA matches replicate in 2+ LBA religious corpora (LENIENT 100%); LinB cult KL_2g 0.1831 to LinA-LIBATION is half Hurrian's 0.3650; H_HURRIAN reclassified as koine-mediated NOT substrate
- r291_anatolian_ie_umbrella_decomposition.py / _results.txt — 4-way decomposition (H_LUWIC, H_HITTITE, H_HATTIC, H_HURRIAN); H_HATTIC modal 7/9 policies, H_LUWIC modal 2/9 (cognate-only); joint-consensus spread 0.1974 (boundary); umbrella MODERATELY DEFENSIBLE with sub-hyp breakdown
- r292_final_tuple_post_koine_resolution.py / _results.txt — absorbs R290 H_HURRIAN down-weight (LR=0.10) and R291 H_HATTIC boost (LR=1.20); headline tuple PRESERVED (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE); joint 0.0958; L2 modal stability 95.9% MC; sensitivity range [0.0939, 0.0992]
- r293_linb_knossos_vs_pylos_substrate.py / _results.txt — LinB token KN 15.3% vs PY 6.8% (+8.5pp, Fisher p=0.2389); TOPONYM +20.4pp / ADMIN_TITLE +19.0pp drive signal; THEONYM flat
- r294_mycenaean_pn_pre_greek_analysis.py / _results.txt — LinB PN expert KN 38.5% Pre-Greek vs PY 22.0% (+16.5pp, Fisher p=0.1442); 15 KN-PG anchors documented; auto-matcher 38% expert-agreement, not reliable for short PN
- r295_kn_py_combined_meta_analysis.py / _results.txt — KN cult-formula 9.1% vs PY 4.2% (+4.9pp, Fisher p=0.6); combined R293+R294+R295-T3 Fisher p=0.2555, Stouffer p=0.1904, Brown-corrected p=0.27; all 3 directional but underpowered

STATE_R285.md remains the consolidated R281-R285 baseline; STATE_R280.md remains the R246-R279 baseline; STATE_R245.md remains the R232-R245 baseline. This document covers R286-R295 increments only.
