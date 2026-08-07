# STATE — Linear A program, current state

*Authoritative current-state snapshot, maintained through Round 621 (2026). The core whole-corpus synthesis remains the r573 result; r617–r621 add controlled external-evidence and data-quality tests. Full thematic synthesis: `PAPER_admin_system.md`. Function-level rendering of every inscription: `CORPUS_TRANSLATION.md`.*

This document states only **what is correct now and survived** — the findings that held across the program's rounds and were not later refuted. The round-by-round history is not reproduced here; it lives in git and in `PAPER_admin_system.md`'s per-round citations.

---

## Headline

**Function recovered, language mostly not.** Linear A is the undeciphered administrative and cult script of Minoan Crete (c. 1800-1450 BCE; committed GORILA/lineara.xyz snapshot, 1,721 database records). The program is a descriptive reconstruction, not a phonetic decipherment: the administrative *system* is substantially recovered while most word *values* remain unread. The honest calibration anchor is Kober's tripod (1948) — a partial sign grid and an administrative skeleton — not Ventris–Chadwick decipherment (1952).

## The recovered administrative system

- **Two rigid slot grammars.** The libation pericope (order-consistency C = 1.0) and the ledger entry `PN < CLASSIFIER < COMMODITY < NUMERAL` (C = 0.992), which predicts held-out entries at 99.3%.
- **Two sealing systems.** HT-nodule = WHO (identity tags); Khania-roundel = WHAT (commodity label, quantity carried off-text as seal impressions). A distinct vessel/object-class sign module (the `*4NN-VS` / `*815` series) is pictorially anchored in the Unicode vessel-ideogram block.
- **The chancery and its arithmetic.** A closed ~5-operator class — KU-RO "total", PO-TO-KU-RO "grand total", KI-RO "owed/deficit", SA-RA2 (disbursement header), A-DU (document opener, tilts toponym). KU-RO = Σ(entries) closes on **[61.5%, 80%]** of testable sections (a one-sided bound — damage only ever deflated it; ~48% close exactly). The operators behave as coherent magnitude tiers, not a commodity-tiling flow system, and the archive tracks documents, not individuals.
- **Commodities and metrology.** A commodity ladder grain > oil > wine ≈ figs ≈ olives > aromatics > livestock (textile a null). Purely additive Aegean integer notation; only the fraction J = 1/2 is arithmetically pinnable.
- **Genre and register.** A whole-corpus genre map; admin and cult are lexically near-sealed registers — the register seal is a *vocabulary* wall, not a *people* wall (one pan-Cretan naming culture recorded across both). The script inherited its content from Cretan Hieroglyphic and bequeathed its tabular ledger to Linear B, making Linear A the pivot where Aegean tabular bureaucracy was invented (a script-tradition fact, firewalled from language).
- **Typology.** Isolating-leaning with weak affixation (information-theoretic typing; the isolating reading passed a falsifiable number-agreement test). `-TE` (allative) is the one securely grammatical suffix; the other positionally-biased candidates are phonotactic preferences, not morphemes.

## The pan-Cretan / site-local partition

Linear A splits into a **pan-Cretan layer that travels with the script** — the syllabary, the entry template, orthographic convention (spelling 75–90% standardized, no certifiable site-localism), and the metrology — and **site-local accounting regimes**. The operator chancery is a **Haghia Triada house practice**, damage-robust (outside HT the operators are essentially absent, and the finding survives damage-matching), not "Linear A administration." Khania runs a roundel-receipt regime (its tablets and roundels are *parallel* systems, not a receipt→ledger pipeline). Zakros — with Arkhanes — is the **island-default** configuration: the shared format with no chancery and no sealing bench. Conditional on Phaistos's MM II dating (its tablets already carry the full pan-Cretan layer while lacking the chancery), the shared platform predates the LM IB archives — the HT chancery is a **late, local development on an ancient platform**. The corpus is diachronically stable and structurally shared: a pan-Cretan syllabary, no calendar, no traceable cross-document transaction flow, no within-tablet entry-sort. The platform extends off-island at trace scale (pan-Aegean); the chancery never travels.

## Coverage, the capstone, and the reading ceiling

The current coverage line (v3): **word-types 6.5% READ / 74.8% FUNCTION-assigned / 18.7% OPAQUE; lexical tokens 15.9% / 68.1% / 16.0%.** At the sign level 41.2% are read, and read signs carry **85.8% of sign occurrences** — the script is overwhelmingly pronounceable while most word values are unknown. Formulaicity closes the account: **95.5% of everything written is formula, names, and numbers**, and the open-and-opaque residue — the only material in which genuinely new linguistic content could hide — is **210 tokens, 3.99% of the corpus**. A hard ceiling follows from the hapax + occurrence-of-2 wall: no method can exceed **84.5% of types / 94.0% of tokens** on this corpus, and READ stays at 6.5% under any function-level method — a bilingual would be required to move it.

## The propose-and-test result

Directed propose-and-test made the program's central dichotomy decisive: **class-level function / metrology / sub-typing hypotheses can pass a within-corpus null; every specific phonetic or lexical reading of an opaque item fails one** — across Linear B, Anatolian, Semitic, and Hurrian comparanda, theonyms, and operator etymologies (the two most-cited field readings, KU-RO ~ Semitic *"all"* and JA-SA-SA-RA-ME = Asherah, both fail at chance). A final one-target-at-a-time assault worked the residue to completion: it **validated the sealing category-tags KU / KA / RO / ZE / SI** (a non-person stratum; denotations undetermined), classed the **`*309` family** (a muster-paradigm category head) and the **`*815` family** (a quantified vessel-class head group), and formally exhausted the remainder at its attestation counts.

## External-evidence programme (R617–R621)

The next programme did not reopen unconstrained cognate hunting. It froze the r573 model, ingested only auditable external or revised evidence, and made non-identifiability and data leakage first-class outcomes.

- **R617 — public-corpus reconciliation.** Against the pinned public `lineara.xyz` source, the committed 1,721-record snapshot has **0 additions, 0 removals, 6 changed transcriptions, 53 metadata changes, and 0 recurrence-threshold crossings**. These are re-editions/corrections (**FC-H**), not newly excavated HT or non-HT tablets. Three r563 prediction rows are therefore marked `TRIGGERED_REQUIRES_NAMED_TEST`; none is automatically scored support, contradiction, or underpowered from a generic record-count proxy. The upstream JavaScript also contains one conflicting duplicate key, **KH101**; JavaScript's last-value rule is reproduced only under an explicit policy and both versions are fingerprinted in `reports/r617_upstream_duplicate_keys.json`. The full **107-document RILA-S1** crosswalk remains open because no exact, authoritative, redistribution-permitted machine-readable edition was available; database records are not treated as physical-document counts.
- **R618 — KN Zg 58 fraction constraints.** The preliminary publication identifies six distinct fraction signs but supplies neither their exact identities nor explicit inequalities or values. Consequently all **6! = 720** relative orders remain possible; the secure J = 1/2 anchor cannot constrain an anonymous sequence. Verdict: **non-identifiable**, with no inferred fraction value.
- **R619 — KN Zg 57 iconographic transfer.** PA→vessel and KA→textile are underpowered in the frozen corpus. RU is sharply enriched beside vessel-class bases at token level, but all target evidence comes from **one distinct vessel base** and repeated tokens are dependent. It remains a priority, document/base-clustered follow-up—not a semantic reading, sound value, or language-family result.
- **R620 — sign/allograph layer.** Exact transliteration↔glyph alignment yields **267 mapping rows, 260 canonical labels, and 262 Linear A codepoints**; seven labels map to multiple codepoints and five codepoints map to multiple catalogue labels. These are separated as allograph candidates versus catalogue aliases rather than normalized away. Nine of ten visible KN Zg 57b glyphs receive strict provisional corpus suggestions, trained with **all KN Zg 57/58 records excluded**; they remain provisional until a full epigraphic edition.
- **R621 — recurrence unlock.** The revised public snapshot creates **zero** standard recurrence-threshold crossings, zero function-retest candidates, zero READ candidates, and zero automatic promotions. Frequency remains an unlock condition, not evidence of meaning.

**Net result:** the new evidence programme improves provenance, catches real corrections and encoding hazards, and creates executable tests for the Knossos objects, but it changes **none** of the r573 coverage, affiliation, or lexical-reading headlines.

## What the R410–R417 audit corrected (do not re-inflate)

- The 16-event chain "Fisher p = 1.36e-42" was **inflated** (non-independent events) → the defensible figure is the program's own Brown-corrected ~1e-14.
- "ROC AUC = 1.0 / perfect classifier" is **retired** — directionally valid, but a guaranteed small-N separation artifact.
- The Theran lexical-exclusivity claim (R403 Jaccard) was **downgraded** — a hapax / sample-size artifact.
- KU-RO = total is bedrock, but the old "15.8× null" overstates; the scale-aware null is ~4–6×.

## The affiliation inference (modest, firewalled, held lightly)

The distinct question of which substrate *language* Linear A encodes is a **structured-subjective hypothesis at a prior-dominated ~16% joint posterior, bounded [0.05, 0.30]** — driven by analyst-set likelihood ratios, not a measured frequency, and left essentially unmoved by the entire descriptive arc. It is firewalled from every descriptive result above, is never stated decisively, and no proposed reading moves it. Sound correspondences fail the comparative-method regularity test against every candidate family, and Swadesh comparison returns no basic-vocabulary matches. The corpus-internal-secure toponym anchors reduce to **PA-I-TO** (Phaistos), **U-MI-NA-SI** (Amnisos), **SU-KI-RI-TA** (Sybrita), with **SE-TO-I-JA** (Setoia) a cult ethnikon; RU-KI-TO and KO-NO-SO are corpus-internally absent and KU-NI-SU is a cereal, not Knossos.

## Standing disciplines and data guards

1. Descriptive-versus-affiliation **firewall** in all reporting.
2. Mandatory **within-corpus nulls** (with the split-half baseline for any distinctiveness claim) plus held-out validation; report small-N caveats.
3. **Resist narrative hardening** — error bars must not shrink as rhetoric grows; analyst priors are not measured posteriors.
4. **Positional bias ≠ morpheme** — a final-biased sign needs an independent semantic test before grammatical-suffix status.
5. **Snapshot-aware data gates:** the committed baseline mis-tags all 44 Zakros tablet-series records as `Stone vessel`; gate them by ID series. The pinned public revision corrects this metadata, but historical analyses must retain their declared snapshot.
6. **Encoding/identity guards:** `*NNN` sign IDs and subscript digits are not numerals; duplicate JavaScript `Map` keys, many-to-one codepoints, and one-to-many sign labels must be surfaced rather than silently collapsed.

## Deliverables

`PAPER_admin_system.md` (standalone synthesis) · `CORPUS_TRANSLATION.md` (function-level rendering of all 1,721 inscriptions) · `FINDINGS.md` (calibrated findings) · `analysis/r563_predictions_ledger_results.txt` (35 pre-registered predictions) · `analysis/r617_external_corpus_reconciliation_results.txt` through `analysis/r621_recurrence_unlock_results.txt` (external-evidence programme) · `reports/r617_*` through `reports/r621_*` (machine-readable audits) · `analysis/` (the scientific script/result ledger).
