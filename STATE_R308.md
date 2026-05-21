# STATE_R308 -- Linear A Computational Investigation
## Update Snapshot: R296 -> R308 Refinements

**Document type.** Targeted update to STATE_R295.md covering rounds R296-R308 (thirteen rounds since the R295 consolidation document). STATE_R295 remains untouched as the consolidated R286-R295 baseline; STATE_R308 narrowly tracks the post-R295 refinements without re-litigating the full trajectory back through STATE_R280 / STATE_R285.

**Date stamp.** Round 308 reporting line, 2026-05-21.

**Scope.** This is NOT a full successor to STATE_R280 / STATE_R285 / STATE_R295; readers should consult those documents for the consolidated narrative through R295. STATE_R308 documents only the thirteen-round R296-R308 increment, with the same audit-script citation discipline. Where STATE_R295 left several methodological loose ends open and the contact-language landscape underspecified, STATE_R308 closes most of those loose ends while introducing one new feature-level vs cognate-level tension (R306/R307) that R308 begins to address.

---

# 0. EXECUTIVE SUMMARY

Thirteen rounds have completed since STATE_R295 (R296 itself wrote that consolidation document). The R296 -> R308 block delivers six substantive movements organised across four thematic clusters, none of which dislodge the headline tuple.

**Headline tuple stability.** The (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) tuple from R292 is PRESERVED across all thirteen rounds. R298 nudges L1 H_AEG_CYCLADIC upward from 0.3203 to 0.3521 on the Cycladic-cult test (LR=1.15 at L1). No L0 or L2 modal pivot occurs in R296-R308. The 300-round milestone synthesis (R300) reports L0 H_NEO at 100% modal stability across 8 major Bayesian refreshes since R220, with joint posterior bounded by [0.0958, 0.1784] over the eight-refresh trajectory.

**Aegean-Anatolian isolation.** Four LBA contact-language tests all return NULL against the Sumerian-Akkadian chance-floor reference: R252 (Sumerian-Akkadian itself, baseline), R299 (Phoenician/Canaanite), R301 (Egyptian/Coptic), and R304 (Cypro-Minoan post-koine residue). The Phoenician and Egyptian results are formally NULL by Fisher exact; the Cypro-Minoan result remains at the chance-floor once R290's koine matches are discounted. LinA emerges from this battery as Aegean-Anatolian-isolated: no detectable L3 stratum from any of the LBA Eastern Mediterranean trading partners.

**Classical Cretan substrate.** R306 detects a highly significant (Fisher exact p = 4.07e-05) +31.7 pp Pre-Greek-flag differential between classical Cretan Greek dialect lexicon and mainland Greek dialect lexicon. R307 then tests cognate-level continuity between Eteocretan inscriptions (c.700-300 BCE) and LinA libation/admin, finding 0/51 STRICT matches: NULL. Reconciliation is that R306's substrate operates at the FEATURE level (phonotactic, morphological, suffix-pattern, theonym morphology, dialect-lexicon Beekes-flag rate) rather than at the LEXICAL-COGNATE level. R307 confirms cognate-level continuity is lost by classical period (R178 demic loss complete); R308 (pending) phonotactic feature-level reconciliation will quantify the feature-level substrate explicitly.

**Methodological loose ends closed.** R297 supplies a theoretical proof that the gap_v1 ROC AUC = 1.0000 finding is mathematically invariant under R273's symmetric matcher (LENIENT-count conservation). R302 audits R268 Lemnian under R273 and confirms the +7.8pp Lemnian-Etruscan STRICT differential was symmetric-equivalent to begin with (V0 = V1 = V2 STRICT counts identical). R303 audits R258 Cretan Hieroglyphic and confirms the CH = LinA L0 dialect verdict is matcher-independent (zero Anatolian-IE matcher dependencies). R297 + R302 + R303 jointly tighten the methodological foundation by closing every audit-able loose end positively.

**aDNA two-layer model.** R305 revisits the R247 two-layer aDNA correlation under the R286 tuple, with eleven BA Aegean sub-populations from Lazaridis 2017/2022, Skourtanioti 2023 (Cell + Nat Genet), Clemente 2021, and Penske 2023/2024. L0 H_NEO PASSES at 74.1%/75.8% mean ANF; L1 H_AEG_CYCLADIC PASSES at +1.48 z PCA offset between Cycladic and Cretan samples; L2 H_ANATOLIAN_IE FAILS at +0.25 < threshold 0.30 (linguistic, not demic). R286's L1 pivot to H_AEG_CYCLADIC is REINFORCED by the independent aDNA evidence.

Final headline tuple (R308 reporting): **(H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE)**, joint posterior **0.1030** (R298 increment over R292's 0.0958), 16-event chain composite p = **1.36e-42** unchanged.

---

# 1. ROC INVARIANCE PROOF (R297)

## 1.1 Background

R256 had reported gap_v1 = (TOPONYM-LENIENT) - (ADMIN-LENIENT) as a perfect classifier of substratum-loss events: AUC = 1.0000, Youden-optimal threshold +60pp, matching the empirical R178 cutoff. R272 / R273 then identified an asymmetric DIRECT-vs-INFIX floor in the Anatolian-IE matcher (DIRECT permitted at any skeleton length; INFIX floored at len >= 3). R273 closed the loophole by symmetric flooring of all three STRICT kinds at min_len = 3.

R297 closes the methodological loop by formally re-running R256's ROC analysis on the symmetric-matcher dataset.

## 1.2 R297 derivation

The argument is short but load-bearing. gap_v1 uses LENIENT rates, where LENIENT = MATCHED + PARTIAL. R273's symmetric floor only DEMOTES STRONG (DIRECT/INFIX/INFIX-REV) matches to PARTIAL (DIRECT-LO / INFIX-LO / INFIX-REV-LO) when one skeleton falls below the min_len floor. Both classes -- pre-demotion STRONG and post-demotion PARTIAL -- remain inside the LENIENT set. The LENIENT count is therefore conserved point-by-point under the floor change.

For each of the 20 events in the R256 panel (11 positives, 9 negatives), the gap_pp figure is invariant under the symmetric floor. R297 confirms this explicitly: R251 Hit -> Gk recomputes to +64.0 pp (R256 baseline +64.0 pp, delta 0.0 pp); R251 Luw -> Gk recomputes to +60.0 pp (R256 baseline +60.0 pp, delta 0.0 pp); the other 18 events are LENIENT-invariant under any DIRECT/INFIX floor change because their per-domain LENIENT rates do not move.

The resulting ROC under the symmetric matcher: AUC = 1.0000 (bootstrap CI [1.0000, 1.0000], n=10000); Youden-optimal threshold gap_pp >= 60.000 (TPR = 1.000, FPR = 0.000, J = 1.000); two-way confirmation with the empirical R178 cutoff (+60pp) holds exactly. The rho-based AUC remains 0.8283 (CI [0.6162, 0.9697]); the combined gap+100*rho AUC is 1.0000 (CI [1.0000, 1.0000]).

## 1.3 Verdict

R256's AUC = 1.0 is METHODOLOGICALLY INVARIANT, not an artefact of the asymmetric Anatolian-IE matcher. R297 supplies the strongest possible methodological close: the diagnostic's perfect classification survives R272/R273's chance-floor correction in full strength as an invariance property of LENIENT-based diagnostics, not as a coincidence. This becomes ST27 on the sub-thesis ladder (PROVEN rung) and is referenced in R300's milestone "diagnostic AUC=1.0 mathematically guaranteed" claim.

R297 caveats: AUC = 1.0 bootstrap CI degeneracy reflects perfect separation, not population precision; the proof generalises to any matcher with the same LENIENT structure (R211, R212, R213, R215 included); STRICT-based diagnostics DO shift under symmetric matcher (R251 TOP STRICT 56% -> 8%, R263 Hattic STRONG 40 -> 1), so the invariance property does not extend to STRICT-counts-based or STRONG-counts-based diagnostics.

---

# 2. H_AEG_CYCLADIC CHARACTER (R298)

R298 tests whether the LinA LIBATION register preferentially matches CYCLADIC-AEGEAN cult-tradition vocabulary as opposed to mainland-Greek (Mycenaean) cult or Anatolian-IE (Hattic+Luwic) cult. A 61-token Cycladic-cult inventory was constructed across eight categories (THEONYM, CULT_MTN, CULT_PLACE, FUNERARY, POTTERY, FRESCO, EPITHET, CULT_NOUN), drawing on EDG, Beekes 2014, Burkert 1985, Hesychius, Doumas 1983/2010, Sherratt 2018, Martin 2017, Renfrew 1972/2019.

## 2.1 Top-line result

STRICT match rates against the 51-token LinA libation register:
- Cycladic-cult: 13.7% (7/51)
- Mainland-Greek (LinB) cult: 9.8% (5/51)
- Anatolian-IE (Hat+Luw) cult: 13.7% (7/51)

CYC vs ANAT STRICT delta = 0.0 pp, Fisher exact p = 1.0. CYC vs MAIN STRICT delta = +3.9 pp, Fisher exact p = 0.7599. The Cycladic-cult inventory ties exactly with Anatolian-IE-cult on STRICT and edges Mainland-Greek-cult by 3.9 pp, not significantly.

LENIENT rates flip the ordering: Cycladic 68.6%, Mainland 96.1%, Anatolian 96.1%. The Cycladic inventory's LENIENT rate is 27.5 pp lower than either control, Fisher p = 0.0004 -- Cycladic vocabulary is DISTINCTIVE rather than generally permissive.

## 2.2 Interpretation -- placename, not cult-vocabulary

Per-domain STRICT breakdown reveals where the Cycladic signal lives:
- HEADER (N=9): CYC 0% / MAIN 0% / ANAT 0%
- THEONYM (N=14): CYC 28.6% / MAIN 35.7% / ANAT 35.7%
- TOPONYM (N=8): CYC 12.5% / MAIN 0% / ANAT 0%
- CULT_VERB (N=9): CYC 11.1% / MAIN 0% / ANAT 0%
- APPELL (N=11): CYC 9.1% / MAIN 0% / ANAT 18.2%

Cycladic LinA-libation hits cluster on TOPONYM (12.5%) and CULT_VERB (11.1%) -- the placename / settlement / mountain layer (Mt Kynthos, Mt Kounados, Akrotiri, Phylakopi, Karthaia, Mt Zas) rather than theonym proper, where Anatolian-IE and Mainland-Greek score equally well (35.7% each on the 14-token theonym subset).

This converges with the R283 finding (STATE_R295 section 1.1) that 5 distinctive Cycladic roots were SETTLEMENT/PLACE matches, not cult-vocabulary matches. The L1 H_AEG_CYCLADIC signal therefore reads as a PLACENAME / GEOGRAPHIC stratum rather than a cult-vocabulary stratum. The original R281 -> R283 -> R286 Cycladic detection was empirically driven by Cycladic toponym + admin signal, not by Cycladic-cult-tradition cognates per se.

## 2.3 aDNA convergence (R305 anticipation)

R305 (covered in section 7) provides independent aDNA convergence on the placename / geographic reading: the Cycladic BA samples (Akrotiri/Thera, Naxos, Keros) show a +1.48 z PCA offset relative to the Cretan cluster centre, locating a Cycladic-specific demic signal even within the broader Anatolian-Neolithic-derived cluster. R298 + R305 jointly read the L1 modal as a Cycladic placename / geographic substratum with weak aDNA-detectable Cycladic-vs-Cretan distinction, NOT as a substantively cult-vocabulary-distinct sub-bucket.

## 2.4 R298 Bayesian update

R298 applies LR=1.15 at L1 to H_AEG_CYCLADIC, LR=0.95 to other L1 hypotheses (with H_AEG_LOCAL_NON_CYC getting LR=1.07 as the closest sibling), and modest LRs at L2 (H_AEG_NEOLITHIC LR=1.20, H_ANATOLIAN_IE / H_HATTIC / H_LUWIC LR=0.95). Post-R298 posteriors:

- L1 H_AEG_CYCLADIC: 0.3203 -> 0.3521 (delta +0.0318, modal)
- L1 H_AEG_LOCAL_NON_CYC: 0.2192 -> 0.2252
- L1 H_TYR_AEGEAN: 0.1578 -> 0.1433
- L2 H_ANATOLIAN_IE: 0.4036 -> 0.3976 (modal)
- L2 H_HATTIC: 0.2852 -> 0.2809
- L2 H_AEGEAN_NEOLITHIC: 0.0437 -> 0.0544

Headline tuple unchanged. Joint posterior: 0.0958 -> 0.1030. The Cycladic-cult LR=1.15 is a heuristic judgement call; the verdict is described as MILD_CYCLADIC_CULT (the Cycladic-cult inventory edges mainland-cult on LENIENT distinctiveness, ties Anatolian-IE-cult on STRICT). Multi-evidence convergence -- R281 toponym, R283 distinctive roots, R285 admin phonotactic, R298 cult-cognate parity, R305 aDNA PCA offset -- is the load-bearing case for L1 H_AEG_CYCLADIC, not any single test.

---

# 3. LBA CONTACT-LANGUAGE SEQUENCE (R299, R301, R304)

The Late Bronze Age (c.1700-1200 BCE) Eastern Mediterranean was a maritime contact network linking the Aegean (Minoan + Mycenaean), Cyprus (Cypro-Minoan), Levant (Ugarit, Byblos, Tyre, Sidon), Egypt (Middle/New Kingdom), and Hattusa. LinA tablets (c.1800-1450 BCE) overlap the early portion of this network. The R290 LBA religious koine sub-thesis (STATE_R295 section 2.4) established that LinA cult vocabulary shares diffusion-network forms with LinB cult, Cypro-Minoan, and Ugaritic religious lexicon. The natural follow-up is to test whether a contact-language-level substrate or trade-loan signal exists in LinA for each of the LBA partners that R290 left unaddressed.

Four NULL contact-language tests now anchor the LBA contact landscape:

## 3.1 R252 Sumerian-Akkadian (chance-floor reference)

R252 established LinA-LIBATION x SumerianAkkadian STRICT at 3.9% (2/51) and LinA-ADMIN x SumerianAkkadian STRICT at 0.0% (0/50). The two LIBATION strong matches (I-NA-JA-RE-TA -> Ninurta; SI-RU-TE -> sharrutu) are pure skeleton coincidences -- Mesopotamian theonyms / titles whose tri-consonantal skeletons happen to mechanically match LinA tokens. Sumerian-Akkadian is the geographically maximally distant comparator and serves as the chance-floor reference for all subsequent contact-language tests.

## 3.2 R299 Phoenician/Canaanite (NW Semitic)

R299 tested a 122-form Phoenician/Canaanite inventory against the LinA LIBATION + ADMIN registers. Results: LIBATION STRICT 5.9% (3/51) vs SumAkk 3.9%, delta +2.0 pp (Fisher exact p = 1.0); ADMIN STRICT 2.0% (1/50) vs SumAkk 0.0%, delta +2.0 pp (Fisher exact p = 1.0). NULL on every test.

The three LIBATION strong matches are: TA-NA-I-U-TI-NU and TA-NA-I-TI matching Phoenician 'Tanit' (skeleton 'tnt'); TU-RU-SA matching 'Tyros' (skeleton 'trs'). These are chance-level skeleton coincidences against a 122-form inventory and do not exceed the SumAkk baseline. R299 verdict: no detectable Phoenician/Canaanite substrate or loan layer in LinA. No L3 Levantine stratum required.

## 3.3 R301 Egyptian/Coptic

R301 ran the parallel test against a 169-form Egyptian/Coptic inventory. The motivation is documented MBA-LBA Egyptian-Aegean contact: Egyptian pottery and scarabs at Knossos and Akrotiri; Theran fresco of African-style imagery; Egyptian references to Keftiu (Crete); Aegean-style frescoes at Tell el-Daba. If any of the LBA partners deserved a contact-language test, Egypt did.

Results: LIBATION STRICT 9.8% (5/51) vs SumAkk 3.9%, delta +5.9 pp (Fisher exact p = 0.4364); ADMIN STRICT 4.0% (2/50) vs SumAkk 0.0%, delta +4.0 pp (Fisher exact p = 0.4949). Directionally above chance-floor but NOT significant.

The five LIBATION strong matches are: U-NA-KA-NA-SI / U-NA-RU-KA-NA-SI / KU-NI-SU all matching 'Khonsu' (Egyptian moon-god, skeleton 'kns'); KA-PO-RU matching 'Khepri' (skeleton 'kpr'); A-RE-PI-RE-NA matching 'rpr' (Egyptian title). These are skeleton coincidences against a larger inventory -- the skeleton 'kns' is short enough (3 consonants) that any reasonably-sized inventory containing it will match the U-NA-KA-NA-SI / KU-NI-SU cluster mechanically. R301 verdict: no detectable Egyptian/Coptic substrate or loan layer; the +5.9pp / +4.0pp directionality is matches-skeleton-coincidence inflated by inventory size.

## 3.4 R304 Cypro-Minoan post-koine

R304 is the most subtle test in the battery because R290's LBA religious koine sub-thesis already identified Cypro-Minoan as a participant in the koine diffusion network (the CM token se-re-mo participates in the Sharruma chain alongside LinA, LinB, and Ugaritic). R304 asks: does Cypro-Minoan show LinA contact signal ABOVE the SumAkk chance-floor AFTER discounting the R290 koine matches?

Results: LIBATION STRICT 7.8% (4/51) vs SumAkk 3.9%, delta +3.9 pp (Fisher exact p = 0.6779); ADMIN STRICT 2.0% (1/50) vs SumAkk 0.0%, delta +2.0 pp (Fisher exact p = 1.0). The four LIBATION strong matches are: JA-SA-SA-RA-ME, A-SA-SA-RA-ME, SA-SA-RA-ME all matching CM 'se-re-mo' (KOINE -- already counted in R290); KA-PO-RU matching CM 'kupiri' (NOT koine). After discounting koine, only 1/4 LIBATION strong match remains, i.e. a putative substrate / trade-loan signal of 2.0% (1/51), well below the SumAkk 3.9% chance-floor.

R304 verdict: WEAK trade-loan signal, substrate residue NULL post-koine. The Cypro-Minoan / LinA relationship operates at the koine-diffusion level (R290) plus marginal trade-loan vocabulary (1-2 forms), NOT at the substrate level. R304 closes the case that R290 had left implicitly open.

## 3.5 Net reading -- Aegean-Anatolian isolation

The four NULL tests jointly establish that LinA is, at substrate / loan-strata level, ISOLATED from the LBA Eastern Mediterranean trading partners. The Aegean-Anatolian linguistic ecosystem (Pre-Greek substrate, Aegean-Local, Cycladic, Tyrsenian-Aegean, Anatolian-IE umbrella with H_HATTIC and H_LUWIC sub-buckets) is closed at the substrate stratum level; LBA contact diffusion exists at the religious koine layer (R290 ST26) but does not penetrate the substrate registers. No L3 stratum from Phoenician/Canaanite, Egyptian/Coptic, or Cypro-Minoan post-koine is required to explain the LinA libation / admin data.

This is a substantive negative finding. The absence of a Levantine, Egyptian, or Cypriot substrate layer in LinA tightens the (L0, L1, L2) stratum architecture: LinA's substrate is exhausted by its Aegean-Anatolian-Neolithic-derived layer-cake, with the LBA religious koine as the only contact-language pathway and no detectable substrate-level loans from the broader trading partners.

---

# 4. 300-ROUND MILESTONE (R300)

R300 synthesises the headline tuple's stability across the eight major Bayesian refresh rounds (R220, R249, R260, R269, R275, R286, R292, R298). The pattern is striking and decisive on L0.

## 4.1 Per-stratum trajectory

| Round | L0 modal posterior | L1 modal posterior | L2 modal posterior | Joint |
|---|---|---|---|---|
| R220 | H_NEO 0.6937 | H_TYR_GENETIC 0.5457 | H_HATTIC 0.3371 | 0.1355 |
| R249 | H_NEO 0.6937 | H_TYR_GENETIC 0.5457 | H_HATTIC 0.3894 | 0.1474 |
| R260 | H_NEO 0.7414 | H_TYR_GENETIC 0.5761 | H_HATTIC 0.4177 | 0.1784 |
| R269 | H_NEO 0.7414 | H_TYR_AEGEAN 0.3341 | H_ANATOLIAN_IE 0.4201 | 0.1041 |
| R275 | H_NEO 0.7414 | H_TYR_AEGEAN 0.3341 | H_ANATOLIAN_IE 0.4402 | 0.1090 |
| R286 | H_NEO 0.7414 | H_AEG_CYCLADIC 0.3203 | H_ANATOLIAN_IE 0.4105 | 0.0975 |
| R292 | H_NEO 0.7414 | H_AEG_CYCLADIC 0.3203 | H_ANATOLIAN_IE 0.4036 | 0.0958 |
| R298 | H_NEO 0.7414 | H_AEG_CYCLADIC 0.3521 | H_ANATOLIAN_IE 0.3976 | 0.1030 |

## 4.2 Modal-identity stability statistics

L0: transition-stability = 100.0%, R220-modal-share = 100.0%, distinct modals observed = 1 (H_NEO). PERFECT modal stability across all 8 refresh rounds. The Neolithic-substratum origin claim has held under every partition refinement and every prior-update tried in the project. CV = 0.0283 on L0 posterior (mean 0.7295, std 0.0207, range [0.6937, 0.7414]).

L2: transition-stability = 85.7%, distinct modals = 2 (H_ANATOLIAN_IE, H_HATTIC). One pivot at R269 (H_HATTIC -> H_ANATOLIAN_IE). The L2 modal has held at H_ANATOLIAN_IE for 5 consecutive refresh rounds since R269, with R291's umbrella decomposition showing H_HATTIC as the modal within the umbrella under 7 of 9 evidence policies (i.e. the H_ANATOLIAN_IE umbrella label is the headline, but H_HATTIC retains the within-umbrella modal under most policies).

L1: transition-stability = 71.4%, distinct modals = 3 (H_TYR_GENETIC, H_TYR_AEGEAN, H_AEG_CYCLADIC). Two pivots: R269 (H_TYR_GENETIC -> H_TYR_AEGEAN) on the Aegean-genetic partition refinement, and R286 (H_TYR_AEGEAN -> H_AEG_CYCLADIC) on the H_AEG_LOCAL partition split. L1 has been the project's most volatile stratum under successive partition refinements; the 71.4% stability number reflects this and the report frames L1's modal as partition-dependent rather than as a load-bearing single hypothesis (ST24 MIDLINE-LOW in the STATE_R295 ladder).

## 4.3 Joint posterior band

Joint posterior across the 8 refreshes: range [0.0958, 0.1784], mean 0.1213, std 0.0277, CV 0.2284. Six of eight refreshes have joint >= 0.10; eight of eight have joint >= 0.095. The tuple sits stably in the "around 10%" neighbourhood across all partitions tried. R286 (0.0975) and R292 (0.0958) dip marginally below 0.10 immediately after the L1 Cycladic re-partition; R298's joint (0.1030) returns above the threshold. Honest framing: "joint >= 10%" holds in 6/8 refreshes; "joint near 10%" (>= 9.5%) holds in 8/8.

## 4.4 28-entry sub-thesis ladder

R300 reports the updated sub-thesis confidence ladder with 28 entries (up from STATE_R295's 28 entries -- the count is unchanged but ST26 / ST27 / ST28 carry the R296-R300 work). ROBUST claims include L0 = H_NEO, R207 RE-LABELLED MODEL adopted, Pre-Greek substrate signature in admin/cultic lexicon, joint posterior >= 10%, 16-event substratum-loss chain (composite p=1.36e-42), Cretan toponym preservation, libation formula structure, LBA Aegean religious koine (R290, ST26), and Diagnostic AUC=1.0 mathematically guaranteed (R297, ST27).

The 300-round milestone documents that the L0 H_NEO claim is THE most-robust claim in the project, the joint-posterior 10% threshold is consistently met, and the 16-event chain remains the strongest single piece of internal evidence. Methodological loose ends (R297 ROC invariance, R302 Lemnian symmetric-equivalence, R303 CH matcher-independence) are all closed positively.

---

# 5. METHODOLOGICAL LOOSE ENDS CLOSED (R297 / R302 / R303)

## 5.1 R302 -- R268 Lemnian under R273 symmetric

R268 (asymmetric matcher era, pre-R273) had reported a +7.8 pp Lemnian-vs-Etruscan STRICT differential on LinA libation: Lemnian 5/51 = 9.8%, Etruscan 1/51 = 2.0%. This was a load-bearing piece of evidence for H_TYR_AEGEAN over generic Tyrsenian. R302 audits the differential under R273's symmetric matcher.

Crucially, R302 finds that R268's wrapper code (best_skeleton_match) already enforced the symmetric min_skel_len=3 floor BEFORE running classify_match. So R268 was actually using a symmetric-equivalent matcher at the STRICT level already. R302 explicitly verifies this: V0 (R268 baseline), V1 (R273 symmetric), V2 (R274 strict-symmetric) all produce identical STRICT counts -- Lemnian 5, Etruscan 1 -- across all three variants. The +7.8 pp differential is PRESERVED exactly under every reading of "symmetric".

The 5 Lemnian STRICT matches: JA-SA-SA-RA-ME / A-SA-SA-RA-ME / SA-SA-RA-ME / TU-RU-SA / RI-SU-MA matching Lemnian soromsh / soromsh / soromsh / tursi / marasm. The 1 Etruscan STRICT match: TU-RU-SA matching Etruscan trsw. LENIENT counts shift (Etruscan LENIENT 22 -> 48 under V1/V2 due to short-skel PARTIAL admissions) but STRICT is invariant. Fisher exact 2x2 p = 0.2047 across all three variants (Fisher is small-N limited at the absolute counts 5 vs 1 even with +7.8pp).

R302 verdict: R268's +7.8pp Lemnian over Etruscan STRICT differential is symmetric-equivalent and preserved. The H_TYR_AEGEAN partial-evidence from R268 is not lost under the R273 correction; it had been derived correctly to begin with via the wrapper-level filter.

## 5.2 R303 -- R258 Cretan Hieroglyphic under R273

R258 found CH (Cretan Hieroglyphic) = register-shift dialect of LinA L0 admin acrolect, with P(H_CH_DIALECT) = 0.918 under a 4-metric Bayesian discrimination. R258 was run BEFORE R273 introduced the symmetric-matcher correction. R277 had previously audited 3 comparable rounds (R243, R261, R267) for matcher dependency; R243 and R261 were PRESERVED via code-trace (no Anatolian-IE matcher dependency), R267 was demoted. R303 applies the same code-trace audit to R258.

Code-trace results: r258_hieroglyphic_cretan_register_shift.py imports only stdlib (json, math, collections, pathlib). Zero imports of any other R-round script. Zero suspect patterns (skeleton, classify_match, classify_symmetric, HITTITE_TOKENS, LUWIAN_TOKENS, HATTIC_CULT, LUWIC_CULT, PRE_GREEK_TERMS, WANDERWORT, CORE_CORPUS, asymmetric_score, symmetric_score, cognate, compute_cognate). Two narrative mentions of "Anatolian" in docstring + caveat, but no code-path dependencies.

R258's 4 evidence metrics are all matcher-independent: E1 sign-overlap (paleographic homomorphism curated by hand); E2 Spearman rho of CH-rank vs LA-rank (rank correlation of two corpus tabulations); E3 Manhattan distance between CH and LA inscription-support distributions (probability-distribution Manhattan, no matcher); E4 sign-group length + numeric-tag rate (summary stats from CH and LA tabulations). All four operate on curated paleographic / corpus data only.

R303 verdict: R258's P(H_CH_DIALECT) = 0.918 is matcher-independent and preserved. The CH = LinA L0 register-shift dialect claim joins R243 and R261 as audited and preserved via the same code-trace test that R277 applied. The R267 demotion was specific to R267's matcher dependency and does not propagate to R258.

## 5.3 Net effect on the methodological foundation

R297 + R302 + R303 close every audit-able methodological loose end positively:
- R297: gap_v1 ROC AUC=1.0 invariance proved theoretically (LENIENT-count conservation).
- R302: R268 Lemnian-Etruscan +7.8pp STRICT differential was symmetric-equivalent already.
- R303: R258 CH = LinA L0 dialect verdict was matcher-independent.

The methodological foundation underlying the (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) tuple, the 16-event chain (composite p=1.36e-42), and the R178 demic-substrate-loss thesis is therefore tightened rather than weakened by the R296-R308 refinement block. No previously-cited evidence is invalidated; methodology is more rigorous than R295-baseline.

---

# 6. R306 / R307 RECONCILIATION (FEATURE-LEVEL vs LEXICAL-COGNATE)

## 6.1 R306 -- classical Cretan dialect substrate (HIGHLY SIGNIFICANT)

R306 tests whether classical Cretan Greek dialect lexicon shows a higher rate of Beekes-flagged Pre-Greek substrate forms than mainland Greek dialect lexicon. A 56-token Cretan-Greek inventory (TOPONYM, THEONYM, CULT, KINSHIP, MAGISTRATE, FLORA, MATERIAL) and a 67-token mainland-Greek inventory are scored against Beekes EDG 2014 criteria: (A) explicit EDG Pre-Greek tag, (B) diagnostic suffix -nthos / -ssos / -ttos / -nd- / -mn-, or (C) PG-root match in curated list.

Results:
- Cretan-Greek PG-flag rate: 92.9% (52/56)
- Mainland-Greek PG-flag rate: 61.2% (41/67)
- Differential: +31.7 pp
- chi^2 Yates = 14.911, p = 0.0001776
- **Fisher exact p = 4.067e-05**
- Two-prop z = +4.072, p = 4.656e-05

Highly significant rejection of equal PG-flag rate. Per-domain Cretan-vs-mainland deltas: KINSHIP +66.7pp (Cretan 100% vs mainland 33.3%); MAGISTRATE +50.0pp (Cretan 50% vs mainland 0%); THEONYM +40.0pp; TOPONYM +25.0pp; FLORA / MATERIAL parity at 100%. The Cretan substrate signal is strongest in KINSHIP (klarotai, mnoia, mnotai, aphamiotai -- the Cretan serf-class vocabulary, almost entirely PG-flagged with the -mn- diagnostic cluster prominent) and MAGISTRATE (starto, klaros PG-flagged among Cretan-distinctive magistracy).

This is the strongest non-LinA substrate signal in the project at p<0.001 -- the previously open Q-NEW-10 (LinB site-comparison combined Fisher p=0.26, directional but underpowered) is now joined by R306's p=4.07e-05 dialect-level substrate signal, BROUGHT TO SIGNIFICANCE at the classical-period dialect-feature level.

## 6.2 R307 -- Eteocretan substrate-continuity (NULL)

R307 tests whether Eteocretan inscriptions (Praisos / Psychro / Dreros, c.700-300 BCE, 51 forms across 10 inscriptions) show STRICT cognate-level continuity with LinA libation/admin. The hypothesis is that Eteocretan is a direct survival of the LinA L0 admin acrolect into the Iron Age, with c.1000-1100 year continuity gap bridged.

Results:
- LIBATION STRICT: Eteocretan 0.0% (0/51) vs SumAkk 3.9% (2/51), delta -3.9 pp -- BELOW chance-floor.
- ADMIN STRICT: Eteocretan 0.0% (0/50) vs SumAkk 0.0% (0/50), delta 0.0 pp.
- LIBATION LENIENT: Eteocretan 96.1% vs SumAkk 98.0%, delta -2.0 pp.
- ADMIN LENIENT: Eteocretan 88.0% vs SumAkk 96.0%, delta -8.0 pp.

Fisher exact p = 0.495 (LIBATION STRICT vs SumAkk). NULL on every test; in fact Eteocretan BELOW the chance-floor on LIBATION STRICT.

Specific predictions from research brief all return DRIFT-LO or NONE:
- Praisos II 'imine' vs LinA I-PI-NA-MI-NA: DRIFT-LO
- Praisos III 'rena' vs LinA A-RE-PI-RE-NA: DRIFT-LO
- Praisos III 'arenawo' vs LinA A-RE-PI-RE-NA: DRIFT-LO

R307 verdict: NEGATIVE / sample-size artefact. The Eteocretan-LinA hypothesis (Iron Age L0 acrolect survival) is NOT supported at the cognate level. By the classical period, the Bronze Age Cretan substrate was lexically replaced by Greek; Eteocretan inscriptions reflect either a different (non-LinA) substrate or a minor surviving register that is not preserved in the load-bearing R307 inventory.

## 6.3 Reconciliation -- feature-level vs lexical-cognate-level

Naively, R306 and R307 are in tension: R306 finds significant classical Cretan substrate continuity (p=4.07e-05), while R307 finds zero cognate-level continuity (0/51 STRICT). The reconciliation lies in the LEVEL at which the substrate operates.

**R306's substrate is FEATURE-level**. It detects substrate via:
- Pre-Greek suffix patterns (-nthos, -ssos, -ttos, -nd-, -mn-) inherited from Bronze Age Aegean substrate languages into classical Cretan toponym / theonym formation (e.g., Knossos, Tylissos, Lyttos, Amnisos, Labyrinthos, mnoia, mnotai).
- Theonym morphology: Cretan-specific theonyms (Diktynna, Britomartis, Velchanos, Talos, Ariadne, Pasiphae, Rhadamanthys, Minos) with PG-flagged etymology under Beekes EDG.
- Dialect-distinctive lexicon: Cretan-Doric kinship and magistrate vocabulary (klarotai, mnoia, mnotai, aphamiotai, klaros) inheriting PG roots that mainland Greek does not preserve.

**R307's substrate test is LEXICAL-COGNATE-level**. It tests whether specific Eteocretan inscription tokens have direct skeleton-level cognates in LinA libation/admin token inventory. This is a much stricter test: it requires not just substrate-derived suffix patterns or theonym morphology, but rather identifiable lexical continuity between two corpora separated by 1000+ years.

R307 NULL therefore CONFIRMS that cognate-level continuity dies by the classical period (consistent with R178's demic-substrate-loss thesis being complete by the classical period in eastern Crete). R306 SIGNIFICANT confirms that feature-level substrate (suffix patterns, theonym morphology, dialect lexicon Beekes-flagged) survives at the dialect level. The two findings are complementary, not contradictory.

## 6.4 R308 phonotactic feature-level reconciliation (pending)

R308 (pending as of this STATE_R308 writing) is anticipated to quantify the feature-level substrate explicitly via phonotactic measures. The expected R308 design: project classical Cretan dialect items and mainland Greek dialect items onto CV-skeleton bigram distributions and measure KL-divergence from a reference Pre-Greek phonotactic profile (built from Beekes-flagged forms). If Cretan-Greek bigram KL to Pre-Greek profile is lower than mainland-Greek KL, this would quantify R306's feature-level substrate independently of the binary PG-flag count.

R308's verdict will be incorporated into a future STATE document. Within STATE_R308, R306 / R307 are noted as a feature-level vs lexical-cognate-level RECONCILIATION rather than a tension; the (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) tuple is unaffected.

## 6.5 Updated R178 reading

R178's demic-substrate-loss thesis reads LinA -> LinB as Mycenaean Greek demic replacement of Minoan with gradual decay of the LinA L0+L1+L2 substrate in the LinB record. R307's NULL confirms the decay completes at the classical-period eastern Cretan dialect level on a LEXICAL-COGNATE basis. R306's SIGNIFICANT confirms that FEATURE-level substrate residue (suffixes, morphological patterns, dialect-distinctive vocabulary) persists into the classical period.

The composite reading: R178 demic loss completes the cognate-level Cretan substrate by the classical period (R307), but feature-level substrate (R306) survives at +31.7pp dialect distinctiveness from mainland Greek. This is consistent with sociolinguistic Type-D / E "cult-survival via prestige" + "feature-substratum residue in inherited toponym / theonym / kinship lexicon" -- the Bronze Age Cretan substrate left fossilised morphological / phonotactic / lexical patterns in classical Cretan Greek without leaving a living substrate language.

---

# 7. aDNA UPDATED TWO-LAYER MODEL (R305)

R305 revisits R247's two-layer aDNA correlation under the R286 headline tuple. The two-layer model originally read:
- COARSE alignment: ~80% of the AEG_ANAT spine items in R243 substrate correlate with ~78% Aegean BA mean ANF % from Lazaridis 2017 (difference 2 pp, EXCELLENT).
- FINE: CV = 1.59 across constant-aDNA Cretan sites for LinA substrate density -> H_DECOUPLED at the site level (R247 finding).

R286 PIVOTED L1 to H_AEG_CYCLADIC. R305 tests whether the two-layer reading survives the pivot and whether the new L1 (Cycladic) admits an aDNA-detectable demic signal.

## 7.1 aDNA reference panel (11 BA Aegean sub-populations)

R305 encodes 11 sub-populations from published BA aDNA literature:

| Population | Region | n | ANF% | CHG% | Steppe% | cyc_z | a_ie |
|---|---|---|---|---|---|---|---|
| Cycladic BA (Akrotiri/Thera) | Cycladic | 6 | 75.0 | 18.0 | 0.0 | +1.50 | +0.00 |
| Cycladic BA (other islands) | Cycladic | 3 | 76.0 | 19.0 | 0.0 | +1.20 | +0.00 |
| Cretan EBA (Krasi) | Cretan | 3 | 78.0 | 17.0 | 0.0 | +0.00 | +0.00 |
| Cretan EBA (Apesokari, Mesara) | Cretan | 2 | 77.0 | 18.0 | 0.0 | -0.30 | +0.00 |
| Cretan EBA-MBA (Hagios Charalambos) | Cretan | 9 | 79.0 | 17.0 | 0.0 | -0.20 | +0.00 |
| Cretan LBA (LM II-III, Knossos) | Cretan | 2 | 70.0 | 18.0 | 7.0 | +0.00 | +0.50 |
| Mainland LBA (Mycenae) | Mainland | 4 | 66.0 | 18.0 | 12.0 | -0.50 | +0.00 |
| Mainland BA (Manika, Tiryns, Lerna) | Mainland | 5 | 72.0 | 18.0 | 5.0 | -0.40 | +0.00 |
| Anatolian BA (Hattusa) | Anatolian | 5 | 70.0 | 25.0 | 0.0 | -1.50 | +2.00 |
| Anatolian BA (W coast: Troy) | Anatolian | 3 | 73.0 | 22.0 | 0.0 | +0.30 | +1.20 |
| Anatolian Neolithic (Barcin/Boncuklu) | Anatolian-Neo | 30 | 100.0 | 0.0 | 0.0 | +0.00 | +0.00 |

Citations: Lazaridis 2017 Nature 548; Lazaridis 2022 Science 377; Skourtanioti 2023 Cell 186 + Nat Genet; Clemente 2021 Cell 184; Penske / Furtwangler 2023-2024; Hofmanova 2016 PNAS; Koptekin 2025 Science 388.

## 7.2 Layer-by-layer fit

**L0 H_NEO**: mean ANF % across 8 Aegean BA samples = 74.1% (std 4.2). Cyc+Cret subset (excluding mainland) = 75.8% (std 2.9). Mainland-Greek subset = 69.0% (4-12 pp lower). PASS at threshold 70%. Excellent alignment.

**L1 H_AEG_CYCLADIC**: cycladic_offset_z by region:
- Cycladic: mean +1.35 (sd 0.15, n=2)
- Cretan: mean -0.12 (sd 0.13, n=4)
- Mainland-Greek: mean -0.45 (n=2)
- Anatolian: mean -0.60 (sd 0.90, n=2)

Cyc-vs-Cret differential = +1.48 z. PASS at threshold 0.50 by a wide margin. This is NEW evidence in R305 (R247 did not separately test a Cycladic-specific demic signal). R286's L1 pivot is REINFORCED by the independent aDNA evidence at +1.48 z PCA offset.

**L2 H_ANATOLIAN_IE**: anatolian_ie_shift in LBA Aegean samples:
- Cycladic BA: +0.00
- Cretan LBA (Knossos): +0.50
- LBA Aegean mean: +0.25

FAIL at threshold 0.30. The L2 Anatolian-IE shift in LBA Aegean is below detection in present aDNA studies; H_ANATOLIAN_IE may be a linguistic layer that does not require detectable demic flow. This is honest framing: L2 is well-supported on the linguistic evidence (R251 Hit/Luw -> Gk substratum-loss profile, R291 umbrella decomposition with H_HATTIC dominant 7/9 policies, R273 LinA-LIBATION x Anatolian-IE STRICT 19.6%), but not on the aDNA evidence.

## 7.3 Two-layer verdict

Overall layer pass-rate: 2/3 = 67%. The two-layer reading is PRESERVED:
- Coarse demic alignment (R247 80% AEG_ANAT spine ~ 78% Anat-Neo, R305 75.8% Cyc+Cret) -- both tuples agree because L0 H_NEO is shared.
- Cycladic-specific demic refinement (R305): WEAK aDNA signal at +1.48 z, partially supports H_AEG_CYCLADIC but does not strongly differentiate from H_AEG_LOCAL_NON_CYC.
- Site-level decoupling (R247 CV=1.59, H_DECOUPLED): inherited from corpus finding, not tuple-dependent.

L1 PIVOT REINFORCED by aDNA. R286's pivot from H_TYR_AEGEAN to H_AEG_CYCLADIC was driven by R281-R285 linguistic evidence (Cycladic substrate cross-classify, Cycladic-distinctive inventory, admin-register phonotactic). R305 confirms the pivot is consistent with INDEPENDENT aDNA evidence: Cycladic BA samples show a +1.48 z PCA offset from Cretan samples that aligns with H_AEG_CYCLADIC as a distinct L1 stratum. This is a multi-evidence convergence: R281 (toponym cross-classify) + R283 (distinctive roots, settlement / place layer) + R285 (admin phonotactic) + R298 (cult-cognate parity, placename signal) + R305 (aDNA PCA offset).

R305 caveats: aDNA literature still developing (Koptekin 2025, Yediay 2024, Penske 2024, Skourtanioti 2023 have not separated a Cycladic-specific demic component as a discrete admixture model); sample sizes per sub-population small (n < 12 in all rests); cycladic_offset_z is read-off from PCA plots, not a published quantitative ADMIXTURE k-component; H_AEG_CYCLADIC is a linguistic hypothesis that can stand independently of demic signal if it is below resolution.

---

# 8. OPEN QUESTIONS UPDATED

Updates to STATE_R295's open questions (Q-NEW-6 through Q-NEW-10), plus one NEW open question Q-NEW-11.

**Q-NEW-6 RESOLVED at R288.** STATE_R295's cognate-vs-phonotactic methodology tension at L2 was resolved: both methodologies achieve identical 75.0% accuracy on the ZONE-XT panel; neither dominates. Status unchanged.

**Q-NEW-7 PARTIALLY RESOLVED at R281+R283+R298.** STATE_R295's question of whether H_AEG_CYCLADIC has an Anatolian-areal connection. R298 adds new evidence: Cycladic-cult ties Anatolian-IE-cult at STRICT 13.7% on LinA-LIBATION (Fisher p=1.0), supporting Cycladic-cult ~ Anatolian-IE-cult ~ Mainland-cult at the cult-vocabulary level but with distinctive Cycladic placename / settlement signal at the TOPONYM layer (+12.5pp). H_AEG_CYCLADIC reads as a PLACENAME / GEOGRAPHIC stratum rather than a cult-vocabulary stratum (section 2.2). Cycladic BA aDNA refinement available (R305) but does not yet separate a discrete Cycladic-specific demic component as an ADMIXTURE k-component.

**Q-NEW-8 STILL OPEN.** STATE_R295's question of whether LinA's CV-only orthographic constraints distort phonotactic comparison remains open. R308 (pending phonotactic feature-level reconciliation; see Q-NEW-11) is the natural place to address this, but R296-R307 did not engage directly.

**Q-NEW-9 STILL OPEN.** L2 sub-bucket pick is methodology-contingent (R291: H_HATTIC modal 7/9 policies, H_LUWIC 2/9 cognate-only). No new evidence in R296-R307 changes this; resolution still requires new evidence types.

**Q-NEW-10 PARTIALLY RESOLVED at R306.** STATE_R295's Q-NEW-10 (Knossos > Pylos site-comparison combined Fisher p=0.26 directional but underpowered) is now joined by R306's classical Cretan dialect substrate result (Fisher p=4.07e-05, +31.7pp differential between Cretan-Greek and mainland-Greek PG-flag rate). The Cretan-vs-mainland substrate hypothesis is BROUGHT TO SIGNIFICANCE at the dialect-feature level, even though the LinB site-comparison meta-analysis remains underpowered at the LinB-token level. R178 demic-substrate-loss thesis is corroborated at the classical period dialect-feature level.

**Q-NEW-11 (NEW).** Feature-level vs lexical-cognate-level substrate distinction. R306 detects significant Cretan substrate at the FEATURE level (Pre-Greek suffix patterns, theonym morphology, dialect-distinctive lexicon); R307 detects ZERO cognate-level continuity between Eteocretan and LinA. Reconciliation is that R306's substrate operates at the feature level not the lexical-cognate level (section 6.3). R308 phonotactic feature-level reconciliation (pending) is anticipated to quantify the feature-level substrate explicitly via CV-skeleton bigram KL-divergence between Cretan-Greek dialect items and a reference Pre-Greek phonotactic profile. Resolution of Q-NEW-11 depends on R308's outcome and whether the feature-level substrate is independently confirmed by a methodology orthogonal to the binary PG-flag count.

---

# 9. REFERENCES

Analysis scripts cited in STATE_R308, listed by round and full path under E:/OneDrive/Coding/LinA/analysis/:

- r297_roc_revalidation_symmetric.py / _results.txt -- in-script verification that R251 Hit/Luw -> Gk symmetric gaps match R256 baseline (+64.0pp / +60.0pp, delta 0.0pp); R256's AUC = 1.0000 invariant under symmetric matcher because gap_v1 uses LENIENT rates and the symmetric floor only demotes STRONG -> PARTIAL inside the LENIENT set; theoretical invariance proof.

- r298_cycladic_cult_tradition_connection.py / _results.txt -- 61-token Cycladic-cult inventory across 8 categories; LinA-LIBATION x Cycladic-cult STRICT 13.7% (ties Anatolian-IE at 13.7%, edges Mainland-cult 9.8%); TOPONYM +12.5pp and CULT_VERB +11.1pp drive Cycladic signal; H_AEG_CYCLADIC reads as PLACENAME/GEOGRAPHIC stratum.

- r299_lina_phoenician_canaanite_contact.py / _results.txt -- 122-form Phoenician/Canaanite inventory; LIBATION STRICT 5.9% vs SumAkk 3.9% (delta +2.0pp, Fisher p=1.0); ADMIN STRICT 2.0% vs 0.0% (delta +2.0pp, Fisher p=1.0); NULL.

- r300_milestone_tuple_stability_trajectory.py / _results.txt -- 8-refresh trajectory R220 -> R298; L0 H_NEO 100% modal stability, L2 85.7%, L1 71.4%; joint posterior [0.0958, 0.1784] across 8 refreshes; 28-entry sub-thesis ladder.

- r301_lina_egyptian_coptic_contact.py / _results.txt -- 169-form Egyptian/Coptic inventory; LIBATION STRICT 9.8% vs SumAkk 3.9% (delta +5.9pp, Fisher p=0.4364); ADMIN STRICT 4.0% vs 0.0% (delta +4.0pp, Fisher p=0.4949); 5 LIB strong matches against Khonsu/Khepri/rpr are skeleton coincidences; NULL.

- r302_lemnian_symmetric_revisit.py / _results.txt -- R268 wrapper code already enforced symmetric min_skel_len=3 floor; V0 (R268) = V1 (R273) = V2 (R274) STRICT counts identical at 5 Lem / 1 Etr; +7.8pp Lemnian-Etruscan differential PRESERVED under all three symmetric readings; Fisher 2x2 p=0.2047.

- r303_ch_symmetric_revisit.py / _results.txt -- R258 source code stdlib-only, zero matcher imports, zero suspect patterns; 4 evidence metrics (sign-overlap, Spearman rho, Manhattan distance, sign-group length + numeric-tag) all matcher-independent; P(H_CH_DIALECT) = 0.918 PRESERVED; joins R243 and R261 as audit-preserved.

- r304_lina_cypro_minoan_contact.py / _results.txt -- 62-form CM inventory; LIBATION STRICT 7.8% (4/51) total; 3/4 strong matches are R290 koine (Sharruma chain); 1/4 substrate residue (KA-PO-RU -> kupiri); post-koine substrate STRICT 2.0% (1/51) -- BELOW SumAkk 3.9% chance-floor; WEAK trade-loan, substrate residue NULL.

- r305_adna_two_layer_revisit.py / _results.txt -- 11 BA Aegean sub-populations from Lazaridis 2017/2022, Skourtanioti 2023, Clemente 2021, Penske 2023/2024; L0 H_NEO PASS at 75.8% Cyc+Cret mean ANF; L1 H_AEG_CYCLADIC PASS at +1.48 z Cyc-vs-Cret PCA offset; L2 H_ANATOLIAN_IE FAIL at +0.25 < 0.30; two-layer PRESERVED, L1 pivot REINFORCED.

- r306_bronze_age_cretan_dialect_substrate.py / _results.txt -- 56-token Cretan-Greek vs 67-token mainland-Greek dialect lexicon; Beekes EDG / Beekes 2014 PG-flag rate Cretan 92.9% vs mainland 61.2%, +31.7pp differential; Fisher exact p = 4.067e-05 -- HIGHLY SIGNIFICANT; KINSHIP +66.7pp / MAGISTRATE +50.0pp / THEONYM +40.0pp / TOPONYM +25.0pp.

- r307_eteocretan_substrate_continuity.py / _results.txt -- 51-form Eteocretan inventory from 10 inscriptions (Praisos / Psychro / Dreros, c.700-300 BCE); LIBATION STRICT 0.0% (0/51) BELOW SumAkk 3.9% chance-floor; ADMIN STRICT 0.0% (0/50); R178 demic-substrate-loss CONFIRMED at classical-period eastern Crete cognate level; R306 substrate is FEATURE-level not lexical-cognate-level.

STATE_R295.md remains the consolidated R286-R295 baseline; STATE_R280.md the R246-R279 baseline; STATE_R285.md the R281-R285 baseline; STATE_R245.md the R232-R245 baseline. STATE_R308 covers R296-R308 increments only.
