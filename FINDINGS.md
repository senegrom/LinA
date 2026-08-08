# Linear A — Project Findings (calibrated)

*The findings at their proper confidence level, current through Round 630. The core whole-corpus synthesis is the r573 result; r617–r630 add controlled external-evidence, data-quality, and literature-audit tests. The round-by-round history lives in git and in `PAPER_admin_system.md`'s per-round citations. Current-state companion: `STATE.md`. Full synthesis: `PAPER_admin_system.md`. Function-level rendering of every inscription: `CORPUS_TRANSLATION.md`.*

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

- **KU-RO closure rate** — 61.5%, with a one-sided damage bound of **[61.5%, 80%]** (damage only ever deflated it): the *direction* is secure, the *rate* imprecise. First live FC-H test (r629): the six pinned upstream corrections lift the registered instrument to **65.4%** — inside the band (prediction P12 scored **SUPPORT**), and both corrections that touched testable sections moved them *toward* closure (HT127b's grand total corrected to the instrument's precomputed 292, now exact; HT119 −2 → −1). The flip-carrying correction is **edition-anchored** (r630): HT119's corrected 68 is GORILA's printed reading per the independent errata layer; HT127b's exact landing remains unadjudicated in-repo. The committed-baseline headline stays 61.5% until edition-page adjudication rebases the corpus.
- **Commodity-basket modularity** — Q = 0.21 [0.04–0.47], the least resampling-stable headline.
- **Libation order-consistency C = 1.0** — robust in value but small-N (16 inscriptions; one re-segmentation would move it).

## NULL / negative-space (surviving nulls — the empirical signature of a comprehensive description)

No calendar; no traceable cross-document transaction flow (the archive is independent snapshots); no within-tablet entry-sort; no grammatical-number agreement; no vowel harmony; no receipt→ledger pipeline at Khania (its tablets and roundels are parallel systems); the archive tracks documents, not individuals; the register seal is a *vocabulary* wall, not a *people* wall (one pan-Cretan naming culture across registers).

## The propose-and-test dichotomy

Class-level function / metrology / sub-typing hypotheses can pass a within-corpus null; **every specific phonetic or lexical reading of an opaque item fails one** — across Linear B, Anatolian, Semitic, and Hurrian comparanda, theonyms, and operator etymologies (the two most-cited field readings, KU-RO ~ Semitic "all" and JA-SA-SA-RA-ME = Asherah, both fail at chance). The final one-target-at-a-time assault validated the sealing category-tags **KU / KA / RO / ZE / SI** and classed the **`*309`** (muster-paradigm category head) and **`*815`** (quantified vessel-class head group) sign-families, then formally exhausted the remainder.

## EXTERNAL-EVIDENCE UPDATE (R617–R630; no headline movement)

- **Public-source reconciliation (robust data result).** The pinned public source and the committed baseline both contain 1,721 records: **0 additions, 0 removals, 6 changed transcriptions, 53 metadata changes, 0 recurrence-threshold crossings**. These are FC-H re-editions/corrections, not new HT or non-HT finds. The public JavaScript contains one conflicting duplicate `KH101`; both values are fingerprinted and JavaScript last-value semantics are used only under an explicit audited policy. The full 107-document RILA-S1 artefact crosswalk remains uncompleted because an exact, authoritative, redistribution-permitted machine-readable edition was unavailable.
- **KN Zg 58 fractions (robust non-identifiability).** Six distinct fraction signs are reported, but their identities, values, and explicit inequalities are unpublished. All **720 relative rank orders** remain possible; no fraction value is inferred.
- **KN Zg 57 RU–vessel relation (strong lead, not a finding of meaning).** Token-level enrichment is extreme, but the target evidence is confined to **one distinct vessel base** and repeated observations are dependent. PA→vessel and KA→textile are underpowered. RU therefore remains a prioritized document/base-clustered test, not a semantic assignment.
- **Allograph/codepoint layer (robust descriptive inventory, provisional transfer).** The exact crosswalk contains **267 mapping rows / 260 labels / 262 codepoints**, with seven one-to-many labels and five many-to-one codepoints. Nine of ten KN Zg 57b glyphs receive strict provisional suggestions from a training corpus that excludes all KN Zg 57/58 records. No sign identity is normalized automatically and no reading is promoted.
- **Recurrence unlock (null).** No revised form crosses a standard recurrence threshold; there are **0 function-retest candidates, 0 READ candidates, and 0 promotions**. Frequency remains an unlock condition, not lexical evidence.
- **Literature audit, Davis 2026 (class-level replication, lexical failure).** The formula *architecture* claims replicate — libation-family ordering with **0/50 pairwise inversions** (p ≈ 2.4e-10) — while every specific lexical/syntactic reading in the paper fails a within-corpus null (the subject-slot claim is falsified by SY Za 3; A-JA = "much", S1 = "gives", and VSO are unsupported). The one surviving screen hit is terminal `-JE` (see the typology bullet above); r625–r628 promoted it to a robust unnamed relational-ending *candidate* and bounded it with negative paradigm/productivity gates.
- **FC-H named tests (r629).** The three r563 predictions triggered by the corrections were scored with their registered instruments: **P12 SUPPORT** (closure 61.5% → 65.4% on the corrected candidate, inside the registered band, fraction-policy-robust), **P34 SUPPORT** (all six corrections upward — lower-bound behaviour, one-sided sign p ≈ 0.016; archive rank order unchanged), **P33 UNDERPOWERED** (0 new joins — no test instances). All six corrections are single-token, upward numeral revisions; the two that touch testable arithmetic both close tighter. A forward prediction (**P36**, frozen at r629 in `reports/r629/registered_predictions.json`) registers the residual flag list as a standing forecast for the next FC-H event. Caveat: the upstream revision's motive is undocumented — an arithmetic-driven emendation would make the exact landing agreement, not independent epigraphy; the baseline stays frozen pending edition-page adjudication.
- **Independent-source adjudication (r630).** The committed GORILA-errata control layer anchors **HT119's corrected 68 to the printed edition** (1/6 corrections edition-anchored; the other five have no in-repo numeral surface — the SigLA sign table carries word signs only). Two pending GORILA-anchored errata are pre-declared with their impact computed today: no closure-verdict movement in any scenario, and **HT27a (335 → GORILA 355) would move its residual away from closure** (−13 → −33) — a recorded counter-instance to any "corrections always favour the model" narrative. P36's blind-scoring set now formally excludes the known errata records (append-only amendment, `reports/r630/p36_amendment.json`).

These rounds change no coverage percentage, no lexical READ, and no affiliation probability. Their positive result is methodological: the repository can now ingest revised evidence, score pre-registered predictions without proxy power claims, separate allographs from aliases, and stop cleanly when the published information is non-identifying — and the first live prediction triggers both scored SUPPORT.

## Corrected / retired by the R410–R417 audit (do not re-inflate)

The 16-event "Fisher p = 1.36e-42" (inflated → ~1e-14); the "ROC AUC = 1.0 perfect classifier" (retired — a small-N separation artifact); the R403 Theran Jaccard exclusivity (downgraded — a hapax artifact); KU-NI-SU = Knossos (it is a **cereal**); RU-KI-TO as the flagship anchor (corpus-internally absent, GORILA-only); and the pre-audit Tyrsenian / decisive-H_NEO framing.

## Affiliation (modest, firewalled, held lightly)

A prior-dominated **~16% structured-subjective posterior, bounded [0.05, 0.30]** — never stated decisively, and unmoved by any reading. Corpus-internal-secure toponym anchors: **PA-I-TO** (Phaistos), **U-MI-NA-SI** (Amnisos), **SU-KI-RI-TA** (Sybrita), with **SE-TO-I-JA** (Setoia) a cult ethnikon.
