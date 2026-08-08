# Linear A — Project Findings (calibrated)

*The findings at their proper confidence level, current through Round 634. The core whole-corpus synthesis is the r573 result; r617–r634 add controlled external-evidence, source-robustness, and named-hypothesis tests. The round-by-round history lives in git and in `PAPER_admin_system.md`'s per-round citations. Current-state companion: `STATE.md`. Full synthesis: `PAPER_admin_system.md`. Function-level rendering of every inscription: `CORPUS_TRANSLATION.md`.*

**One line:** *function recovered, language mostly not* — the administrative system is reconstructed; the *role* of ~84% of written tokens is understood, the *value* of ~16% is read.

---

## ROBUST (CI-bounded; survived the audit and all later probing)

- **Admin entry template** `PN < CLASSIFIER < COMMODITY < NUMERAL` — order-consistency **C = 0.992 [0.984–0.998]**; predicts held-out entries **99.3%** (vs ~46% random). Pan-Cretan (≥ 0.95 at every computable site).
- **KU-RO = "total"** — arithmetic, mainstream, language-independent; ~48% of sections close exactly. (The closure *rate* is the fragile part — see below.)
- **Two sealing systems** — HT-nodule = WHO / Khania-roundel = WHAT (roundel quantity carried off-text); plus a distinct vessel/object-class sign module.
- **The pan-Cretan / site-local partition** — the syllabary, entry template, orthographic convention (standardization 0.75–0.90, no certifiable site-localism), and metrology are **pan-Cretan**; the operator chancery is a **Haghia Triada house practice** (damage-robust); Zakros + Arkhanes are the island default; the partition is **ancient** conditional on MM II Phaistos.
- **Script-tradition triangle** CH → LA → LB — Linear A the pivot where the tabular ledger was invented (a script-tradition fact, firewalled from language).
- **Isolating-leaning typology** — passed a falsifiable number-agreement test; within-word mutual-information gap 0.60 [0.51–0.68]; `-TE` the one securely grammatical suffix. Terminal `-JE` is a robust *candidate* for a second, unnamed relational ending (numeral-depleted, document-final, non-administrative; survives source/site/genre screens) — but the paradigm-network, uncertainty, and held-out-productivity gates are all negative, so it stays candidate-tier: no named case, no sound value.
- **Coverage (v3):** word-types **6.5% read / 74.8% function-assigned / 18.7% opaque**; lexical tokens **15.9 / 68.1 / 16.0**; read signs carry **85.8%** of sign occurrences.
- **The capstone:** **95.5%** of everything written is formula, names, and numbers; the open-and-opaque residue is **3.99%** (210 tokens); the reachable ceiling is **≤ 84.5% of types / 94.0% of tokens** (a bilingual would be required to move READ past 6.5%).

## FRAGILE / WIDE (real, but must not be hardened)

- **KU-RO closure rate** — 61.5%, with a one-sided damage bound of **[61.5%, 80%]** (damage only ever deflated it): the *direction* is secure, the *rate* imprecise. The six pinned text corrections move the structural cell to **17/26 = 65.4%**; applying the complete public delta, including the ZA15b support reclassification, gives **17/27 = 63.0%**. Both are inside the band, but P12's registered trigger requires at least ten new undamaged computable sections and only one enters, so r632 reclassifies r629's provisional `SUPPORT` label as a **sensitivity result, not a prediction confirmation**. HT119's −2 → −1 change is edition-anchored (r630); HT127b's exact landing on 292 remains unadjudicated in-repo. The committed-baseline headline stays 61.5% until edition-page adjudication rebases the corpus.
- **Commodity-basket modularity** — Q = 0.21 [0.04–0.47], the least resampling-stable headline.
- **Libation order-consistency C = 1.0** — robust in value but small-N (16 inscriptions; one re-segmentation would move it).

## NULL / negative-space (surviving nulls — the empirical signature of a comprehensive description)

No calendar; no traceable cross-document transaction flow (the archive is independent snapshots); no within-tablet entry-sort; no grammatical-number agreement; no vowel harmony; no receipt→ledger pipeline at Khania (its tablets and roundels are parallel systems); the archive tracks documents, not individuals; the register seal is a *vocabulary* wall, not a *people* wall (one pan-Cretan naming culture across registers).

## The propose-and-test dichotomy

Class-level function / metrology / sub-typing hypotheses can pass a within-corpus null; **every specific phonetic or lexical reading of an opaque item fails one** — across Linear B, Anatolian, Semitic, and Hurrian comparanda, theonyms, and operator etymologies (the two most-cited field readings, KU-RO ~ Semitic "all" and JA-SA-SA-RA-ME = Asherah, both fail at chance). The final one-target-at-a-time assault validated the sealing category-tags **KU / KA / RO / ZE / SI** and classed the **`*309`** (muster-paradigm category head) and **`*815`** (quantified vessel-class head group) sign-families, then formally exhausted the remainder.

## EXTERNAL-EVIDENCE UPDATE (R617–R634; no headline movement)

- **Public-source reconciliation (robust data result).** The pinned public source and the committed baseline both contain 1,721 records: **0 additions, 0 removals, 6 changed transcriptions, 53 metadata changes, 0 recurrence-threshold crossings**. These are FC-H re-editions/corrections, not new HT or non-HT finds. The public JavaScript contains one conflicting duplicate `KH101`; both values are fingerprinted and JavaScript last-value semantics are used only under an explicit audited policy. The full 107-document RILA-S1 artefact crosswalk remains uncompleted because an exact, authoritative, redistribution-permitted machine-readable edition was unavailable.
- **KN Zg 58 fractions (robust non-identifiability).** Six distinct fraction signs are reported, but their identities, values, and explicit inequalities are unpublished. All **720 relative rank orders** remain possible; no fraction value is inferred.
- **KN Zg 57 RU–vessel relation (strong lead, not a finding of meaning).** Token-level enrichment is extreme, but the target evidence is confined to **one distinct vessel base** and repeated observations are dependent. PA→vessel and KA→textile are underpowered. RU therefore remains a prioritized document/base-clustered test, not a semantic assignment.
- **Allograph/codepoint layer (robust descriptive inventory, provisional transfer).** The exact crosswalk contains **267 mapping rows / 260 labels / 262 codepoints**, with seven one-to-many labels and five many-to-one codepoints. Nine of ten KN Zg 57b glyphs receive strict provisional suggestions from a training corpus that excludes all KN Zg 57/58 records. No sign identity is normalized automatically and no reading is promoted.
- **Recurrence unlock (null).** No revised form crosses a standard recurrence threshold; there are **0 function-retest candidates, 0 READ candidates, and 0 promotions**. Frequency remains an unlock condition, not lexical evidence.
- **Literature audit, Davis 2026 (class-level replication, lexical failure).** The formula *architecture* claims replicate — libation-family ordering with **0/50 pairwise inversions** (p ≈ 2.4e-10) — while every specific lexical/syntactic reading in the paper fails a within-corpus null (the subject-slot claim is falsified by SY Za 3; A-JA = "much", S1 = "gives", and VSO are unsupported). The one surviving screen hit is terminal `-JE` (see the typology bullet above); r625–r628 promoted it to a robust unnamed relational-ending *candidate* and bounded it with negative paradigm/productivity gates.
- **FC-H named tests (r629, subsequently qualified).** The text-only run labelled P12 and P34 `SUPPORT`, P33 `UNDERPOWERED`, and forward-registered P36. It usefully showed 17/26 closure, six upward numeral edits, stable raw archive order, and two tighter touched residuals. However, it did not apply the 53 metadata changes and treated the coarse FC-H routing event as sufficient to score predictions whose exact r563 triggers were not met. R632 therefore preserves the measurements but reclassifies P12/P34 as sensitivities; P33 remains without a new join-derived test instance.
- **Independent-source adjudication (r630).** The committed GORILA-errata control layer anchors **HT119's corrected 68 to the printed edition** (1/6 corrections edition-anchored; the other five have no in-repo numeral surface — the SigLA sign table carries word signs only). Two pending GORILA-anchored errata are pre-declared with their impact computed today: no closure-verdict movement in any scenario, and **HT27a (335 → GORILA 355) would move its residual away from closure** (−13 → −33) — a recorded counter-instance to any "corrections always favour the model" narrative. P36's blind-scoring set now formally excludes the known errata records (append-only amendment, `reports/r630/p36_amendment.json`).

### Formula, morphology, and source robustness (R623–R632)

- **Formula order (robust structure, semantics unidentified).** Five recurrent families occur in a common order across **16 documents, 50 pairwise comparisons, and zero inversions**. Deletion and gap models add no lexical function. The structure does not by itself identify “gives,” subject, object, or VSO.
- **Terminal `-JE` (strengthened candidate, no named case).** Seven types / eight occurrences show source-robust positional and non-counted behavior, but the effect is materially Thera-sensitive. The best `A-TA-NA` / `-TE` / `-JE` triplet fails corrected/general and source-clean controls, and the registered held-out affix screen passes **0/100 gates**. The defensible label remains an unnamed edge/relational or object-label candidate.
- **SigLA/Thera reconciliation (robust source result).** Seven face records represent six physical objects: one exact source/legacy agreement, five substantive conflicts, and one physical-object/two-face split. THE9's source reading is `TE-MU-SA-SE`; THE7b and THE11 retain uncertainty. The overlay does not overwrite the historical baseline and supplies no lexical or phonetic reading.
- **Registered downstream predictions (triggers not met).** Public corrections move P12's KU-RO closure sensitivity from **16/26 to 17/27**, inside the existing one-sided bound but far short of its ten-new-section trigger. P33 remains **4/4** positive residuals without a new computable join. P34 has no fragment/damage-topology change; fixed-correction archive order remains `HT > MA > REST > KH > ZA > PH`. None is a prediction confirmation.

### Named 2026 hypotheses and artifact surfaces (R633–R634)

- **Published form comparisons (descriptive only).** Sixty of 70 cited forms reproduce exactly; nine of 31 claim sets are incomplete. All seven proposed central-root forms occur, but only six literally contain discrete `I-*301` because `A-NA-TI-*301-WA-JA` has `TI-*301`. This supports recurrence, not verbhood or a Hattic-like affiliation.
- **VSO (not identified).** The 16/50/0 formula order is real, but all six S/V/O role assignments receive the same structural score under free role relabelling. There is no independent verb or subject anchor and no held-out sentence-level semantic validation.
- **Roundel `A-` (strong exploratory lead).** Of 151 roundel records, 61 have a parsable first multi-sign word; exactly four of those begin `A-`, and they are the four source targets at four sites. The raw post-selection conditional probability is **1.916e-6**, but no held-out roundel set exists. It does not yet establish a prefix, name class, or meaning.
- **Acrophony (uncontrolled).** Eight commodity-sign proposals have no independently deciphered Minoan commodity word against which to test the proposed initial syllable. Later glosses are compatibility evidence, not Bronze Age validation.
- **Images and 3D (evidence grades preserved).** Seven SigLA drawings match the source overlay; two static photograph/facsimile pairs and two INSCRIBE model pages were checked. There were **0 direct 3D visual checks / 0 artifact autopsies**. Rights-restricted assets are not redistributed, and model availability is not treated as epigraphic inspection.

These rounds change no coverage percentage, no lexical READ, and no affiliation probability. Their positive result is methodological: the repository can ingest revised evidence, preserve faces versus physical artifacts, score pre-registered predictions without proxy power claims, test named proposals directly, separate source drawings/static images/model metadata, and stop cleanly when the published information is non-identifying.

## Corrected / retired by the R410–R417 audit (do not re-inflate)

The 16-event "Fisher p = 1.36e-42" (inflated → ~1e-14); the "ROC AUC = 1.0 perfect classifier" (retired — a small-N separation artifact); the R403 Theran Jaccard exclusivity (downgraded — a hapax artifact); KU-NI-SU = Knossos (it is a **cereal**); RU-KI-TO as the flagship anchor (corpus-internally absent, GORILA-only); and the pre-audit Tyrsenian / decisive-H_NEO framing.

## Affiliation (modest, firewalled, held lightly)

A prior-dominated **~16% structured-subjective posterior, bounded [0.05, 0.30]** — never stated decisively, and unmoved by any reading. Corpus-internal-secure toponym anchors: **PA-I-TO** (Phaistos), **U-MI-NA-SI** (Amnisos), **SU-KI-RI-TA** (Sybrita), with **SE-TO-I-JA** (Setoia) a cult ethnikon.
