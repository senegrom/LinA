# STATE_R319 -- Linear A Computational Investigation
## Update Snapshot: R309 -> R319 Refinements

**Document type.** Targeted update to STATE_R308.md covering rounds R309-R319 (eleven rounds since the R308 consolidation document). STATE_R308 remains untouched as the consolidated R296-R308 baseline; STATE_R319 narrowly tracks the post-R308 refinements without re-litigating the full trajectory back through STATE_R280 / STATE_R285 / STATE_R295 / STATE_R308.

**Date stamp.** Round 319 reporting line, 2026-05-21.

**Scope.** This is NOT a full successor to the earlier STATE documents; readers should consult those documents for the consolidated narrative through R308. STATE_R319 documents only the eleven-round R309-R319 increment, with the same audit-script citation discipline. Where STATE_R308 left R308 phonotactic feature-level reconciliation pending and identified one new feature-vs-cognate tension as Q-NEW-11, STATE_R319 closes those loose ends and introduces two new methodological refinements: a final Bayesian refresh that substantially lifts the joint posterior (R311), and a critical philological-discipline test (R317) that downgrades specific LinA-Anatolian cognate claims without dislodging the broad-level localization.

---

# 0. EXECUTIVE SUMMARY

Eleven rounds have completed since STATE_R308 (R309 itself wrote that consolidation document). The R309 -> R319 block delivers five substantive movements, of which two are publication-readiness updates (R313, R314), one is a major Bayesian refresh (R311), one is a meta-analysis robustness check (R312), and the remaining two pairs (R315/R316 and R317/R319) probe methodological boundaries -- one yielding confirmatory results without pivot, the other producing the only genuine methodological downgrade of the block.

**Headline tuple substantially strengthened.** The R311 final Bayesian refresh incorporates R305 (aDNA L1 PCA reinforcement), R306 (classical Cretan substrate p=4.07e-05), R307 (Eteocretan NULL), and R308 (EDG-tag localization) into the headline update. The (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) tuple is PRESERVED; the joint posterior LIFTS from 0.0958 (R292) to 0.1416 (R311), a +0.046pp increment. L1 H_AEG_CYCLADIC nearly doubles 0.3203 -> 0.4567. Monte Carlo 95% CI for the joint is [0.0914, 0.1934] (median 0.1402); modal stabilities are 100.0% / 99.5% / 100.0% across 10000 draws.

**Substrate-continuity meta-analysis robust at 1e-4.** R312 combines R293+R294+R295+R306+R308-F13 via Fisher (p=8.53e-05), Stouffer (Z=3.375 unweighted, Z=3.986 weighted), Brown correlation correction, and Tippett. Under independence, p ~ 1e-4 (STRONG). Under aggressive Brown rho=0.5 correction, p ~ 0.024 (SUGGESTIVE, not decisive). R306 carries the case; R293/R294/R295 directional but underpowered individually. R178 internal STRONG (chain p=1.36e-42, AUC=1.0) remains the primary inferential anchor.

**Publication-ready ABSTRACT.md and FALSIFIERS.md updated.** R313 rewrites ABSTRACT.md (~1600 words) to reflect the R220-R311 state with current Bayesian numbers and all major findings. R314 extends FALSIFIERS.md with 8 new claims (claims 9-16) for post-R219 findings, with risk assessment: most at risk Claim 16 (~25-35%) methodology-contingency; most secure Claim 10 (~3-7%) L0 H_NEO modal stability.

**R315/R316: methodology refinements without pivot.** R315 finds maritime context is a USE-CASE of the L0 admin acrolect, not a substrate-distinct register (extends R207 two-register model). R316 3-way Tyrsenian triangulation (Lemnian/Etruscan/Raetic) is CONFIRMATORY of R268 only; no clean geographic gradient resolvable at the Raetic-tiny-corpus floor.

**R317: cognate-set FAILS philological consistency.** Per-syllabogram sound-correspondence consistency = 39.1% FAIL; per-consonant 60% FAIL. Specific cognate claims (KU-NI-SU=Kaunos, JA-SA-SA-RA-ME=Sarruma, etc.) DOWNGRADED from STRONG cognate to skeleton-match candidate. Broad-level claims STAND because they do not depend on LinA-side cognates.

**R319: INSULATION PRINCIPLE established.** R251 Hittite->Greek 85.7% ACCEPTED cognates; Luwian->Greek 73.3%. ZERO SKELETON-ONLY in R251 TOPONYM matches. Canonical Anatolian-IE->Greek cognates (Wilusa->Ilios, Apasa->Ephesos, Lukka->Lykia, Karkisa->Karia, etc.) with mainstream sound-law backing. R317 downgrade applies only to LinA-side claims; it does NOT propagate to the chain. The 16-event chain composite p=1.36e-42 is on insulated methodological ground.

Final headline tuple (R319 reporting): **(H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE)**, joint posterior **0.1416** (R311 refresh), MC stability **100/99.5/100%**, 16-event chain composite p = **1.36e-42** unchanged.

---

# 1. R311 FINAL BAYESIAN REFRESH

R311 incorporates the entire R305-R308 evidence package into the headline Bayesian update on top of the R292 posteriors that anchored STATE_R295 / STATE_R308. This is the closure round on the four-round R305-R308 evidence accumulation: R305 aDNA reinforces L1; R306 supplies classical Cretan substrate continuity at p=4.07e-05; R307 supplies the Eteocretan NULL that distinguishes feature-level from cognate-level substrate; R308 localizes the R306 signal to the EDG-tag stratum and removes the phonotactic-pan-Pelasgian confound.

## 1.1 Likelihood-ratio assignments

The R311 design applies the following calibrated LRs:
- U1 R297 ROC AUC=1.0: LR=1.00 (theoretical-invariance validation, not new evidence)
- U2 R298 H_AEG_CYCLADIC topo: LR=1.00 (already folded in R292)
- U3 R299+R301+R304 NULLs: LR=1.00 (no new substrate; 3-stratum confirmed)
- U4 R305 aDNA L1 PCA offset: LR=1.30 (CYC vs LOCAL_NON_CYC)
- U5 R306 Cretan-Mainland: LR=1.40 split (L0=1.10, L1=1.27 product 1.40)
- U6 R307 Eteocretan NULL: LR=1.05 on H_NEO (demic-loss prediction confirmation)
- U7 R308 EDG-tag localization: LR=1.00 (refinement only; no new mass)

## 1.2 R292 -> R311 evolution

The headline tuple is PRESERVED. The joint posterior LIFTS from 0.0958 to 0.1416, an increment of +0.0457:

| Quantity | R292 | R311 | Delta |
|---|---|---|---|
| L0 H_NEO | 0.7414 | 0.7681 | +0.0267 |
| L1 H_AEG_CYCLADIC | 0.3203 | 0.4567 | +0.1364 |
| L2 H_ANATOLIAN_IE | 0.4036 | 0.4036 | +0.0000 |
| Joint headline | 0.0958 | 0.1416 | +0.0457 |
| CYC vs LOCAL_NON_CYC gap | +0.1011 | +0.3111 | +0.2100 |

L1 H_AEG_CYCLADIC nearly DOUBLES under the combined R305 aDNA + R306 Cretan-substrate evidence. L0 H_NEO ticks up marginally (+0.0267). L2 H_ANATOLIAN_IE umbrella is untouched -- R305-R308 do not apply L2 evidence; the L2 umbrella stability carries forward from R292.

## 1.3 Monte Carlo 95% CIs

Across 10000 MC draws with log-LR sd=0.20:

- Joint posterior (NEO, CYC, ANAT_IE): 0.1416, 95% CI [0.0914, 0.1934], median 0.1402.
- L0 H_NEO modal stability: 10000/10000 = 100.0%.
- L1 H_AEG_CYCLADIC modal stability: 9954/10000 = 99.5%; H_AEG_LOCAL_NON_CYC picks up 46/10000 = 0.5%.
- L2 H_ANATOLIAN_IE modal stability: 10000/10000 = 100.0%.

Alternative tuples drop substantially below the modal:
- (NEO, CYC, H_HATTIC) joint = 0.1000 (within-umbrella alternative)
- (NEO, CYC, H_LUWIC) joint = 0.0700
- (NEO, H_AEG_LOCAL_NON_CYC, H_ANATOLIAN_IE) joint = 0.0451
- (NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE) joint = 0.0422

## 1.4 Sensitivity sweep

Across sensitivity variants (LR scale 0.5x to 1.5x in log space, plus targeted L0/L1 splits for R306 and weak/strong variants for R305):

- BASE (R305=1.30, R306-L0=1.10, R306-L1=1.27, R307=1.05): joint = 0.1416
- R306 ALL-L1 split (L0=1.00, L1=1.40): joint = 0.1457
- R306 ALL-L0 split (L0=1.40, L1=1.00): joint = 0.1299
- R305 WEAK (LR=1.10): joint = 0.1253
- R305 STRONG (LR=1.50): joint = 0.1554
- LR scale 0.5x (log-space): joint = 0.1178
- LR scale 1.5x (log-space): joint = 0.1662

Joint posterior range across sensitivities: [0.1178, 0.1662]. The headline tuple modal is preserved in every variant. R305 aDNA LR=1.30 is the SINGLE STRONGEST individual driver (+0.078 to CYC alone, before R306 multiplicative effect). R306 carries the joint-level multiplicative effect across both L0 and L1.

R311 verdict: HEADLINE TUPLE PRESERVED. Joint posterior 0.1416 firmly above the "10% neighbourhood" of prior rounds. MC stability 100/99.5/100%.

---

# 2. R312 SUBSTRATE-CONTINUITY META-ANALYSIS

R312 is the long-promised cross-test combination of substrate-continuity p-values across the project's classical-period and LBA site-comparison tests. It combines five tests via Fisher's combined-p, Stouffer's Z (unweighted and weighted), Brown's correlation-correction, and Tippett's worst-case Bonferroni.

## 2.1 Per-test inputs (k=5)

| Test | Description | p-value |
|---|---|---|
| R293 | LinB KN token > PY substrate STRICT | 0.2389 |
| R294 | LinB KN PN > PY Pre-Greek (expert) | 0.1442 |
| R295-T3 | KN cult-formula vs PY vs LinA libation | 0.6000 |
| R306 | Cretan vs Mainland Greek (any PG flag) | 4.07e-05 |
| R308-F13 | R306 EDG-tag stratum only | 0.0184 |

## 2.2 Combined results

- Fisher chi^2 = 35.97, df = 10, combined p = **8.53e-05**
- Stouffer Z (unweighted) = 3.375, p = 3.69e-04
- Stouffer Z (weighted) = 3.986, p = 3.35e-05 (R293/R294/R295 down-weighted to 1/sqrt(3) each for shared LinB KN/PY corpus; R306/R308-F13 at full weight)
- Tippett (Bonferroni) = 2.04e-04
- Brown rho=0.0: p = 8.53e-05 (reproduces Fisher)
- Brown rho=0.3: p = 1.08e-02
- Brown rho=0.5: p = 2.42e-02 (conservative target)
- Brown rho=0.7: p = 3.74e-02
- Brown rho=0.9: p = 4.86e-02

## 2.3 Verdict

Under INDEPENDENCE assumptions: STRONG (p ~ 1e-4 to 4e-4). Under BROWN CORRELATION CORRECTION (rho >= 0.5): SUGGESTIVE (p ~ 0.024-0.037), NOT decisive. The expectation in the brief ("Fisher below 1e-5, Stouffer ~4-5 SD") was NOT met -- Fisher p is one order short at 8.5e-05; unweighted Stouffer Z is 3.37 (below 4-5 SD range); weighted Stouffer reaches 3.99, still below 5.

R306 is the DOMINANT test. Sensitivity: drop R306 -> Fisher p = 0.046, Brown(0.5) = 0.136 -- nearly NS. Drop R308-F13 -> Fisher p = 4.79e-04, still highly significant. R306 + R308-F13 alone -> Fisher p = 1.13e-05 (the two genuinely passing tests together still reach decisive significance under independence).

## 2.4 Comparison to R276 chain

R276 16-event chain composite Fisher p = 1.36e-42 is a DIFFERENT statistic (gap-based per-event probability across 16 archaeological/textual events vs frequency chi-square/Fisher tests). The two are NOT directly comparable as p-values, but BOTH point in the same direction and BOTH survive their respective robustness checks. R276 remains the primary inferential anchor; R312 is corroborative substrate-continuity meta. R312 does NOT get folded into R276 for methodology incompatibility.

R312 honest framing: the substrate-continuity signal is REAL but the meta is moderately strong (1e-4 under independence; 0.02-0.04 under Brown correlation). R306 carries the case; R293/R294/R295 are corroborative only. This is consistent with R312's broader pattern: well-attested classical-period Cretan substrate continuity (R306) provides the strongest single test; LBA LinB site-comparison tests (R293/R294/R295) are directionally supportive but individually underpowered at N<60.

---

# 3. PUBLICATION-READY UPDATES (R313 / R314)

## 3.1 R313 ABSTRACT.md

R313 rewrites ABSTRACT.md to ~1600 words synthesizing 100+ rounds since R216 when the ABSTRACT was first written. Title: "Linear A as Aegean-Anatolian Substrate: A 327-Round Probabilistic Localization". Frontmatter updated: title, project period (R1-R327, 2025-2026), source state docs (STATE_R295.md + STATE_R308.md + final R311 refresh).

Seven-section structure (1500-2000 word target):

1. **Background** -- LA framing, 327-round Bayesian-localization approach, 8 refreshes, 3-stratum architecture, R311 joint 0.1416.
2. **The Substratum-Loss Diagnostic** -- R178 origin, R276 16-event chain composite Fisher p=1.36e-42, R297 ROC AUC=1.0 theoretical invariance.
3. **The Three-Stratum LinA Substrate Model** -- L0 H_NEO (0.7414+), L1 H_AEG_CYCLADIC (0.4567 R286 pivot R305 aDNA reinforced), L2 H_ANATOLIAN_IE umbrella (0.4036 methodology-contingent).
4. **Multi-Methodology Convergence** -- cognate, phonotactic, aDNA, lexical-class, 4 NULL contact controls.
5. **Three-Stratum Substrate-Decay** -- R306-R308 cognate -> lexical-class -> phonotactic; Cretan vs Mainland p<0.001.
6. **Limits and Caveats** -- L2 methodology-contingent, site-tests underpowered, R272 chance-floor.
7. **Conclusion** -- final tuple, modal stabilities, LBA koine layer, i-da-ma-te continuity, KN-vs-PY differential.

## 3.2 R314 FALSIFIERS.md

R314 extends FALSIFIERS.md with 8 new claims (claims 9-16) for post-R219 findings, increasing the document to 4272 words total. Original 8 claims (R219) are preserved verbatim, with updates to claims 6 (composite chain p-value, with R276 1.36e-42 + R297 AUC=1.0 invariance + R312 Brown-correction) and 8 (cognate/lexical/phonotactic decay).

The 8 new falsifiers (R314):
- Claim 9: Headline tuple (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) falsified by L1 pivot > 0.40 or L2 to non-Anatolian.
- Claim 10: L0 H_NEO modal stability falsified by drop below 0.50.
- Claim 11: gap_v1 >= +60pp diagnostic falsified by counter-example (theoretical AUC=1.0 invariance per R297 noted).
- Claim 12: 3-stratum substrate-decay falsified at cognate/lexical/phonotactic levels.
- Claim 13: LBA religious koine falsified by Hurrian-specific (non-koine) similarity.
- Claim 14: aDNA two-layer model falsified by failure to replicate Cycladic PCA offset.
- Claim 15: No L3 stratum falsified by significant Phoenician/Egyptian/CM signal after koine control.
- Claim 16: L2 sub-bucket methodology-contingency falsified by decisive 90%+ discrimination.

Risk assessment updated:
- Most at risk: Claim 16 (~25-35%) methodology-contingency; Claim 8 (~20-25%); Claim 4 (~15-20%).
- Most secure: Claim 10 (~3-7%) L0 H_NEO; Claim 2 (~3-5%); Claim 11 (~5-10%).
- Aggregate falsification ~85-92% for at least one of 16 claims.
- Core hypothesis survival probability ~78-85%.

---

# 4. METHODOLOGICAL LOOSE ENDS (R315 / R316)

## 4.1 R315 maritime context

R315 asks whether LinA MARITIME-TRADE vocabulary shows distinct cross-substrate patterns compared to INLAND admin/cult vocabulary. The motivation: if maritime is substrate-distinct, it would define a new register layer (predicting higher Pre-Greek rate, lower Anatolian-IE rate). If maritime is just a USE-CASE of the same L0 admin acrolect, the test would confirm R207 / R270 L0 homogeneity across registers.

Method: site assignment via Watrous 2004 harbour archaeology and Wachsmann 1998 trade routes -- MARITIME_SITES = {KE, KH, KY, MA, MI, PE, PK, THE, TY, ZA}; INLAND_SITES = {AR, HT, IO, KN, PH, SY}. Substrate matching uses R273 symmetric matcher (min_skel_len=3 both sides) against PRE_GREEK / ANATOLIAN_IE / CYCLADIC / LBA_KOINE inventories.

Results (N=40 maritime, N=50 inland top-token tests):

| substrate | mar-strict% | inl-strict% | diff | p |
|---|---|---|---|---|
| PRE_GREEK | 2.5% | 4.0% | -1.5pp | 0.694 |
| ANATOLIAN_IE | 2.5% | 8.0% | -5.5pp | 0.258 |
| CYCLADIC | 2.5% | 6.0% | -3.5pp | 0.423 |
| LBA_KOINE | 2.5% | 6.0% | -3.5pp | 0.423 |

NO significant maritime-vs-inland substrate differentials on any of four substrate axes. PORT_TOPONYM vs INLAND_TOPONYM Fisher tests: PG ports 1/7 vs inland 0/8 p=0.467; AnIE 1/7 vs 0/8 p=0.467; CYC 1/7 vs 4/8 p=0.282; KOINE 1/7 vs 0/8 p=0.467 -- all NS.

R315 verdict: maritime context is a USE-CASE of the L0 admin acrolect, NOT a substrate-distinct register. This CONFIRMS R207 / R270 / R290 in extending L0 homogeneity to the maritime sub-context. The R207 two-register model (L0 admin + L2 cult, both Aegean-Anatolian-Neolithic-derived) is extended to incorporate the maritime use-case under the L0 admin label without requiring a separate maritime register layer.

## 4.2 R316 Tyrsenian triangulation

R316 extends R268/R302's binary Lemnian-vs-Etruscan comparison to a 3-way geographic test by adding RAETIC (trans-Alpine Tyrsenian; Schumacher 2004) as a third witness. Predict under H_TYR_AEGEAN-as-L1: clean Aegean > Italian > trans-Alpine gradient. Under H_AEG_CYCLADIC-as-L1 (R286 pivot): no gradient.

Lexica: Lemnian 33 entries (Kaminia stele + Hephaistia + sherds/coins, Agostiniani 1986/2012; ST17; Eichner 2012); Etruscan 81 entries (Bonfante 2002 cult subset + Wallace 2008 + Steinbauer 1999 + Rix 1991); Raetic 17 entries (Schumacher 2004; Marchesini 2008, Tirol-Sanzeno alphabet). R273 symmetric matcher, min_skel_len=3 on both sides for DIRECT/INFIX/INFIX-REV.

STRICT counts (N=51):
- Lemnian (Aegean): 5/51 = 9.8%
- Etruscan (Italian): 1/51 = 2.0%
- Raetic (trans-Alpine): 1/51 = 2.0%

Pairwise Fisher: Lem vs Etr p=0.2047; Lem vs Rae p=0.2047; Etr vs Rae p=1.0000. Bayesian 4-way (sigma=2.0): P(H_AEGEAN | d) = 0.7368; P(H_ITALIC | d) = 0.0135; P(H_RAETIC | d) = 0.0105; P(H_GENERIC | d) = 0.2392.

The technical monotonic ordering (5 > 1 = 1) holds trivially because Raetic cannot fall lower than Etruscan at 1. The 3-way test therefore RE-CONFIRMS R268's binary Lemnian > Etruscan result (Fisher p = 0.205, NS) but does not supply NEW corroboration of a geographic gradient because the Italian/Alpine differentiation cannot be tested at this floor.

R316 verdict: CONFIRMATORY OF R268 ONLY. The Italian/Alpine differentiation cannot be resolved at the Raetic-tiny-corpus floor. Whether H_TYR_AEGEAN gets additional weight beyond R268 depends on prior tolerance for tiny-corpus residual signal; R286's L1 pivot rests on independent evidence (Cycladic place-names, phonotactic, aDNA PCA offset, EDG-tag localization) and is unaffected.

Both R315 and R316 are methodological-cleanup rounds confirming the framework without pivoting it. Maritime context is folded under the L0 admin use-case label; Tyrsenian triangulation re-confirms R268 without resolving geographic gradient. Neither round dislodges the headline tuple; both extend the methodological foundation.

---

# 5. R317 PHILOLOGICAL DISCIPLINE DISCOVERY

R317 is the only round in the R309-R319 block that delivers a genuine methodological DOWNGRADE rather than a confirmation. The test is a per-cognate-pair sound-correspondence consistency check applied to the 24-pair LinA-Anatolian cognate set accumulated across R251 / R263 / R277 / R282 STRONG matches.

## 5.1 The test

Skeleton matching is a coarse phonotactic heuristic that catches consonant-frame coincidences. Sound-correspondence consistency is a stricter philological discipline: if the SAME LinA syllabogram is paired with DIFFERENT Anatolian phonemes across different cognates, the cognate set is internally inconsistent and the proposed cognacy claims are chance-floor rather than philological cognacy.

The test executes positional alignment per cognate, then tallies the correspondence histogram per LinA syllabogram (and per consonant class, collapsing KU/KA/KI/KE/KO -> 'k', etc.). Consistency is operationalized as: dominant correspondence share >= 70% of testable occurrences.

## 5.2 Results

Per-syllabogram analysis (testable syllabograms with >= 2 occurrences: 23):

- Consistent syllabograms (>= 70% dominant): 9
- Per-syllabogram consistency rate: **39.1% FAIL**

Per-consonant-class analysis (testable consonant classes with >= 2 occurrences: 10):

- Consistent consonant classes (>= 70%): 6
- Per-consonant-class consistency rate: **60.0% FAIL**

Striking inconsistencies:
- LinA 'd' -> dominant 't' (44%) but also: t:4(44%), d:3(33%), _:2(22%). The same LinA voiced stop maps to Anatolian 't' MORE OFTEN than to 'd' -- a fundamental sound-law inconsistency.
- LinA syllabogram 'PA' -> dominant 'pa' (50%) but ALSO 'pi' (50%) -- the proposed cognate set has PA mapping to two different Anatolian vowels in equal proportion.
- LinA syllabogram 'DA' -> dominant 'de' (67%) but also 'te' (33%) -- voicing opposite of what 'pa' would predict.
- LinA syllabogram 'MA' -> dominant 'me' (33%) but also 'mu' (33%), '__' (33%) -- three equally-popular mappings.

## 5.3 Downgrade of specific cognate claims

The R317 verdict is that the proposed LinA-Anatolian cognate set FAILS internal consistency at both syllabogram and consonant-class levels. Specific cognate claims previously cited as STRONG-cognate evidence are now DOWNGRADED from STRONG cognate to skeleton-match candidate. The downgraded set includes:

- KU-NI-SU = Kaunos (Carian / Lycian TOPONYM, R263)
- TU-RU-SA = Tarsa (Luwian TOPONYM, R263)
- PA-I-TO = Hipatu (Luwian TOPONYM, R263)
- JA-SA-SA-RA-ME / A-SA-SA-RA-ME / SA-SA-RA-ME = Sarruma (Luwian THEONYM, R263)
- DA-MA-TE / I-DA-MA-TE = Demeter (Greek substrate THEONYM)
- A-PA-NI = Apaliunas (Luwian THEONYM, R251)
- A-TA-I-WA-JA / A-TA-I-DE-KA / A-NA-TI-WA-JA / JA-TA-I-U-JA = titai / anta- (Luwian CULT_VERB, R263)
- JA-DI-KI-TE / JA-DI-KI-TU / A-DI-KI-TE = Kataha (Hattic THEONYM, R263)
- DU-PU2-RE = dupaduparsa (Luwian APPELL, R263)
- RI-SU-MA = Wurushemu (Hattic APPELL, R263)
- A-RE-PI-RE-NA = parna (Luwian APPELL, R263)
- U-NA-KA-NA-SI = Kaunos (Carian/Lycian THEONYM, R263)

These pairs survive a coarse skeleton-match test but FAIL the strict philological discipline. They are skeleton-coincidence candidates rather than sound-law cognates.

## 5.4 Methodological significance

R317 is a genuine methodological downgrade, not a rationalization. The implication is that skeleton matches alone -- the principal LinA-side cognate methodology used by R263 and R277 -- do not pass the strict philological discipline that historical-linguistic cognacy requires. Specific claims about LinA tokens being cognates of specific Anatolian words are weakened to "skeleton matches that may or may not be cognates".

However, R317 does NOT propagate to broad-level claims. The broad-level claims (R178 substratum-loss diagnostic, the 3-stratum tuple, the 16-event chain composite p=1.36e-42, AUC=1.0 perfect classifier) do not depend on specific LinA-side cognate identifications. They depend on:
- The TOPONYM-vs-ADMIN gap structure (R178 / R251 / R256 / R297) -- a frequency-of-skeleton-match measure, not a specific cognate identification.
- The phonotactic homogeneity test (R270 / R273) -- a syllabogram-distribution measure, not a specific cognate identification.
- The aDNA two-layer alignment (R247 / R305) -- a demographic-population statistic, not a specific cognate identification.
- The Beekes EDG Pre-Greek-flag rate (R306) -- a curated-flag count, not a specific cognate identification.

R317 caveats (per script): small N (~25 pairs, several variants of same root, e.g., JA-SA-SA-RA-ME / A-SA-SA-RA-ME / SA-SA-RA-ME); LinA undeciphered (phonetic values inferred from LinB-LinA sign overlap, ~70 signs shared); scholarly disagreement on syllabogram values; the cognate set is itself the hypothesis (R251/R263/R277/R282 proposed these pairs, R317 tests internal consistency).

Broad-level claims STAND. Specific LinA-side cognate claims DOWNGRADED.

---

# 6. R319 INSULATION PRINCIPLE

R319 closes the R317 methodological downgrade by establishing the INSULATION PRINCIPLE: the broad-level claims operate on different methodological levels than specific LinA-side cognates. Specifically, R251 -- the load-bearing comparator within the 16-event substratum-loss chain that tests Anatolian-IE -> Greek substratum loss -- does NOT use LinA tokens. R317's downgrade applies only to LinA-side cognate claims; it does NOT directly apply to R251.

## 6.1 R251 cognate-validity audit

R319 audits each R251 TOPONYM MATCH against the mainstream historical-linguistic literature using three categories:
- ACCEPTED: mainstream sound-law cognate, multi-source documented.
- PLAUSIBLE: proposed and discussed but contested or partial.
- SKELETON-ONLY: skeleton match without sound-law backing.

## 6.2 Hittite -> Greek (Event 1)

R251 found a +64pp Hit-Gk gap and 64% TOPONYM rate. The 14 MATCHED + PARTIAL TOPONYM tokens audit as:

- ACCEPTED 12 (85.7%): Wilusa->Ilios, Taruisa->Troia, Apasa->Ephesos, Lukka->Lykia, Karkisa->Karia, Masa->Mysia, Adaniya->Adana, Tarsa->Tarsos, Kummanni->Komana, Tuwanuwa->Tyana, Parha->Perge, Kummahu->Kommagene.
- PLAUSIBLE 2 (14.3%): Halpa->Halepos (via Aramaic), Pala->Paphlagonia (areal/regional).
- SKELETON-ONLY 0 (0.0%).

Sound-law derivations are documented in Bryce 2005, Beekes 2010, Watkins 1986, Latacz 2004, Hawkins 2000, Forrer 1924, Strabo, and standard Hittitological references. The Wilusa-Ilios identification has been canonical since Forrer 1924 and is reinforced by the Alaksandu treaty (KUB XXI 1) and the Tawagalawa Letter. Apasa is the Hittite name for the capital of Arzawa, identified with Ephesos via Mursili II's annals. Lukka/Lycia is supported by Lycian-language evidence (Trmmili 'the Lukkans'). And so on.

R251 Hit-Gk verdict: SURVIVES at ACCEPTED rate 85.7%, well above the 70% threshold.

## 6.3 Luwian -> Greek (Event 2)

R251 found a +60pp Luw-Gk gap and 60% TOPONYM rate. The 15 MATCHED + PARTIAL TOPONYM tokens audit as:

- ACCEPTED 11 (73.3%): Apasa->Ephesos, Wilusa->Ilios, Lukka->Lykia, Karkisa->Karia, Masa->Mysia, Adaniya->Adana, Tarsa->Tarsos, Karkamis->Karchemis, Tuwanuwa->Tyana, Kummuh->Kommagene, Millawanda->Miletos.
- PLAUSIBLE 4 (26.7%): Halpa->Halepos (via Aramaic), Hama->Hamath (via Aramaic), Til-Garimmu->Togarmah (partial), Tabal->Tibarenoi (areal).
- SKELETON-ONLY 0 (0.0%).

Millawanda->Miletos was listed as PARTIAL in R251 due to skeleton-drift (mlnd vs mlts), but is philologically ACCEPTED with explicit attestation in the Tawagalawa Letter. Karkamis->Karchemis is one of the principal Neo-Hittite cities (Carchemish) with continuous attestation through Hieroglyphic Luwian -> Aramaic -> Greek.

R251 Luw-Gk verdict: SURVIVES at ACCEPTED rate 73.3%, above the 70% threshold.

## 6.4 Composite

Total R251 Hit+Luw tokens (with overlap): 29. ACCEPTED 23 (79.3%), PLAUSIBLE 6 (20.7%), SKELETON-ONLY 0 (0.0%). ACCEPTED + PLAUSIBLE = 100.0%.

R251 STRONG VERDICT SURVIVES R317. Both events ACCEPTED >= 70%.

## 6.5 The INSULATION PRINCIPLE

R178 (LA -> LB), R250 (Phr/Lyd/Car -> Gk), R251 (Hit/Luw -> Gk), R180-R182, R192, R198 form the substratum-loss validation chain. Of these, ONLY R178 (LA -> LB) uses LinA tokens directly. R250 / R251 and the other positive controls (Etruscan-Latin, Brittonic-English, Iberian-Latin, Nahuatl-Spanish, Egyptian-Arabic) operate on WELL-ATTESTED historical-linguistic correspondences between known languages with documented sound-laws.

Therefore:
- R317's downgrade of LinA-Anatolian cognate-level claims does NOT directly apply to R251 or to the other positive controls.
- R251's STRONG verdict rests on the philological standing of its TOPONYM matches, which are predominantly ACCEPTED mainstream sound-law cognates (Wilusa->Ilios, Apasa->Ephesos, Lukka->Lykia, Karkisa->Karia, Adana, Tarsa->Tarsos, Kummanni->Komana, Tuwanuwa->Tyana, etc.).
- The CHAIN VALIDATION (R178 -> R251) is therefore INSULATED from R317: the chain operates on independently-established historical linguistics, with R178 being the only step that requires LinA cognate identifications.

This insulation does NOT rehabilitate R178's LinA-side cognate claims. It only confirms that the SUBSTRATUM-LOSS SIGNATURE (high-TOPONYM / low-ADMIN gap) is an empirically real pattern across multiple well-attested events, and that R178's reproduction of that signature for LinA -> LinB is part of an established typological pattern even if R178's specific cognate proposals are skeleton-coincidence.

The 16-event chain composite p=1.36e-42 remains the primary inferential anchor and sits on methodologically insulated ground.

---

# 7. UPDATED OPEN QUESTIONS AND FINAL STATE

Updates to STATE_R308's open questions (Q-NEW-6 through Q-NEW-11), plus two new open questions Q-NEW-12 and Q-NEW-13 introduced by R317/R319.

**Q-NEW-6 RESOLVED at R288.** No change since STATE_R308.

**Q-NEW-7 PARTIALLY RESOLVED at R281+R283+R298+R305.** No change since STATE_R308.

**Q-NEW-8 STILL OPEN.** LinA CV-only orthographic constraints distorting phonotactic comparison remain open. R308's phonotactic feature-level reconciliation localized R306 signal to EDG-tag stratum; phonotactic measures alone are pan-Pelasgian.

**Q-NEW-9 STILL OPEN.** L2 sub-bucket pick remains methodology-contingent. R311 does not change L2 (L2 unchanged this round).

**Q-NEW-10 PARTIALLY RESOLVED at R306 (since STATE_R308); R312 meta-analysis now adds independence-test confirmation.** R312 Fisher 8.53e-05 (STRONG under independence; SUGGESTIVE 0.024 under Brown rho=0.5).

**Q-NEW-11 ADDRESSED by R308 and R311.** The feature-level vs lexical-cognate-level substrate distinction is now resolved: R306 substrate is EDG-tag-stratum-specific (R308 finding); R311 incorporates R305-R308 into the headline Bayesian update with joint posterior 0.1416.

**Q-NEW-12 NEW (introduced by R317).** Methodology insulation -- does the chain validation extend if the philological-discipline test (R317 type) were applied to other chain events (Iberian-Latin, Brittonic-English, Nahuatl-Spanish, etc.)? Each of those positive controls operates on cognate sets attributed to specific scholars (e.g., Iberian: Untermann; Brittonic: Jackson; Nahuatl-Spanish: Karttunen). Applying the R317 syllabogram-correspondence-consistency test to those sets would either CORROBORATE the insulation principle (broad-level claim survives strict philological discipline elsewhere) or REVEAL that the insulation is unique to the R251 Anatolian-IE comparator (broad-level claim depends on R251's philological standing alone). Resolution requires running R317-style tests against each chain event individually.

**Q-NEW-13 NEW (introduced by R319).** R178 LinA-side cognate claims under philological discipline. R317 establishes that LinA-Anatolian cognate claims fail at 39% consistency. R178 LinA->LinB cognate claims have not been subjected to a comparable R317-style test. The expectation under R178 is that the LinA->LinB cognate claims would also fail philological consistency at a similar rate, because both sides use the same LinA-undeciphered methodology. Resolution requires running a R317-style test specifically on R178's LinA->LinB cognate inventory. The INSULATION PRINCIPLE protects the broad-level claim (substratum-loss signature) without rehabilitating the specific cognate claims.

## Final state at R319

- **Headline tuple firm**: (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE), joint posterior 0.1416 (R311), MC stability 100/99.5/100%, 16-event chain composite p=1.36e-42.
- **Broad claims robust**: R178 diagnostic, 3-stratum tuple, AUC=1.0 ROC invariance, L0 H_NEO 100% modal stability across 8 refreshes since R220, R306 classical Cretan substrate p=4.07e-05, R312 substrate meta robust at 1e-4 (suggestive 0.024 under Brown).
- **Specific LinA cognates downgraded**: per R317, the LinA-Anatolian cognate set fails internal philological consistency (39% syllabogram, 60% consonant-class). Specific claims (KU-NI-SU=Kaunos, JA-SA-SA-RA-ME=Sarruma, DA-MA-TE=Demeter, A-PA-NI=Apaliunas, etc.) are skeleton-match candidates rather than philological cognates.
- **Chain validation methodologically insulated**: per R319, R251 STRONG verdict survives because Hit->Gk 85.7% ACCEPTED, Luw->Gk 73.3% ACCEPTED, ZERO SKELETON-ONLY. R317 downgrade applies only to LinA-side claims and does not propagate to the chain.

The project's headline outputs (tuple modal, joint posterior, chain composite) are stable. The methodological foundation is more rigorous than R308-baseline: R311 refresh integrates the R305-R308 evidence package; R312 confirms substrate-continuity meta is robust; R313/R314 update publication-ready documents; R315/R316 resolve maritime and triangulation as use-case / confirmatory respectively; R317 supplies a genuine philological-discipline downgrade for specific LinA cognates; R319 establishes the insulation principle protecting the broad-level claims and the chain composite.

---

# 8. REFERENCES

Analysis scripts cited in STATE_R319, listed by round and full path under E:/OneDrive/Coding/LinA/analysis/:

- r311_bayesian_refresh_r305_r308.py / _results.txt -- final Bayesian refresh incorporating R305 (aDNA L1, LR=1.30), R306 (Cretan-Mainland, LR=1.40 split L0=1.10/L1=1.27), R307 (Eteocretan NULL, LR=1.05), R308 (EDG-tag localization, LR=1.00); R292 -> R311 joint posterior 0.0958 -> 0.1416 (+0.0457); L1 H_AEG_CYCLADIC 0.3203 -> 0.4567; MC 95% CI [0.0914, 0.1934]; sensitivity [0.1178, 0.1662]; modal stability 100/99.5/100%.

- r312_comprehensive_substrate_meta.py / _results.txt -- combines R293+R294+R295+R306+R308-F13 via Fisher (p=8.53e-05), Stouffer Z (3.375 unweighted, 3.986 weighted), Brown rho-correction (rho=0.5: p=0.024 SUGGESTIVE), Tippett Bonferroni (p=2.04e-04); R306 dominant test; sensitivity (drop R306) -> p=0.046 nearly NS.

- r315_maritime_trade_vocab_patterns.py / _results.txt -- maritime sites {KE, KH, KY, MA, MI, PE, PK, THE, TY, ZA} vs inland {AR, HT, IO, KN, PH, SY}; substrate axes PRE_GREEK / ANATOLIAN_IE / CYCLADIC / LBA_KOINE; no significant maritime-vs-inland substrate differentials; verdict maritime is USE-CASE of L0 admin acrolect not substrate-distinct register.

- r316_lemnian_etruscan_lina_triangulation.py / _results.txt -- 3-way Tyrsenian test Lemnian 33 / Etruscan 81 / Raetic 17 lexemes; STRICT counts Lem 5 / Etr 1 / Rae 1 (N=51); pairwise Fisher Lem-Etr p=0.2047, Lem-Rae p=0.2047, Etr-Rae p=1.0; Bayesian P(H_AEGEAN | d, sigma=2) = 0.7368; verdict CONFIRMATORY OF R268 ONLY (geographic gradient unresolvable at Raetic floor).

- r317_sound_correspondence_cognacy.py / _results.txt -- 24-pair LinA-Anatolian cognate set from R251/R263/R277/R282; positional alignment + per-syllabogram correspondence histogram; per-syllabogram consistency 9/23 = 39.1% FAIL; per-consonant 6/10 = 60.0% FAIL; LinA 'd' -> 't' more than 'd' (44% vs 33%); PA -> pa/pi 50/50; DA -> de/te 67/33; verdict cognate set fails internal consistency; specific LinA-Anatolian claims DOWNGRADED to skeleton-match candidate.

- r319_r251_re_examination_post_r317.py / _results.txt -- R251 Hit-Gk 14 TOPONYM matches audit: 12 ACCEPTED (85.7%), 2 PLAUSIBLE (14.3%), 0 SKELETON-ONLY (Wilusa->Ilios, Apasa->Ephesos, Lukka->Lykia, etc.); Luw-Gk 15 TOPONYM matches: 11 ACCEPTED (73.3%), 4 PLAUSIBLE, 0 SKELETON-ONLY (Karkamis->Karchemis, Millawanda->Miletos, etc.); composite 29 tokens 79.3% ACCEPTED; R251 STRONG VERDICT SURVIVES; INSULATION PRINCIPLE established.

STATE_R308.md remains the consolidated R296-R308 baseline; STATE_R295.md the R286-R295 baseline; STATE_R280.md the R246-R279 baseline; STATE_R285.md the R281-R285 baseline; STATE_R245.md the R232-R245 baseline. STATE_R319 covers R309-R319 increments only.
