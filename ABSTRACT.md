# Linear A: A Computational Reconstruction of a Bronze-Age Administrative System

## Function recovered, language mostly not — a descriptive program over the 1,721-inscription corpus

*Author: G. Heise (project lead, computational analysis)*
*Program period: Rounds 1-573 (2025-2026). Authoritative state: `STATE.md`; standalone paper: `PAPER_admin_system.md`; full corpus rendering: `CORPUS_TRANSLATION.md`.*

> **This abstract was rewritten (2026-07-06) to describe the current program.** The project's early phase (Rounds 1-417) pursued a probabilistic *substrate-affiliation localization*. The **R410-R417 critical self-audit** corrected that program's headline statistics (a 16-event Fisher composite, a "perfect classifier" AUC) and re-bounded its central posterior to a prior-dominated ~16% range; the project then ran as a purely **descriptive** reconstruction. The affiliation inference is retained below only as the modest, firewalled hypothesis it now is — it is not the program's result. The earlier affiliation abstract is preserved in the project's git history.

> **Rechecked 2026-09-25 (R712, R713).** The synopsis's source rounds were rerun on the current corpus (R710: every adopted correction applied), and the round inventory's corrections were applied. Numbers below are current-corpus values; retracted and withdrawn statements are listed in `STATE.md`, section "What R712–R713 corrected".

## Abstract

**Background.** Linear A is the undeciphered administrative and cult script of Minoan Crete (c. 1800-1450 BCE), recorded in the GORILA corpus and analysed here through the lineara.xyz digital edition — 1,721 inscriptions across Haghia Triada (HT), Khania (KH), Zakros (ZA), Phaistos (PH) and ~40 further Cretan findspots, plus a small off-island tail. The program is a long-running, ~573-round computational investigation using only standard-library Python, deterministic scripts, and mandatory within-corpus null tests, run under a strict **descriptive-versus-affiliation firewall**. It does not attempt phonetic decipherment. Its converged position is **"function recovered, language mostly not":** the administrative *system* is substantially reconstructed while the *language*, at the level of word values, remains largely unread.

**The recovered administrative system.** The corpus is a palace economy — a grain-centred redistributive apparatus with the Haghia Triada account spine at its centre — wrapped in two functionally opposed **sealing instruments** and a pan-Aegean cult register. HT nodules carry a single identity-slot sign, mostly category tags that are not persons. Khania roundels label commodities, with the quantity carried off-text as seal impressions. Two registers are governed by rigid positional slot grammars. The libation pericope has order-consistency C = 1.0, on 16 inscriptions. The administrative ledger entry `PN < CLASSIFIER < COMMODITY < NUMERAL` has C = 0.992 and generalises to held-out tablets at 99.6%. A closed class of roughly **five operators** (KU-RO "total", PO-TO-KU-RO "grand total", KI-RO "owed/deficit", SA-RA2 an account-category heading, A-DU a document opener) drives an additive-Aegean arithmetic. KU-RO = Σ(entries) closes on 64% of testable sections, within a one-sided bound of 80%: damage can only have deflated the rate. A commodity ladder runs grain > oil > wine ≈ figs ≈ olives > aromatics > livestock; textile's place is open. The metrology is purely additive, and only the fraction J = 1/2 is arithmetically pinned. The script inherited its content from Cretan Hieroglyphic and bequeathed its tabular ledger to Linear B, making Linear A the pivot where Aegean tabular bureaucracy was invented — a fact about a shared *script-administrative tradition*, firewalled from the language question.

**The pan-Cretan / site-local partition, and its antiquity.** The system decomposes into a **pan-Cretan layer that travels with the script** — the syllabary, the entry template, orthographic convention (about three quarters of recurring-word spellings identical), and the metrology — and **site-local accounting regimes**: the HT operator chancery, the Khania roundel-receipt regime, and Zakros (with Arkhanes) as an "island-default" configuration that writes the shared format with no chancery and no sealing bench. The chancery operators are an **HT house practice** rather than "Linear A administration". Outside HT, damage-matched expectation is 21 operator-bearing documents, and 2 are found. Phaistos's MM II tablets already carry the pan-Cretan layer while lacking the chancery, which is consistent with a **late, local chancery on an older shared platform**. With one early archive, though, time and place cannot be separated. No cross-document tracking of individuals was detected.

**Coverage and the reading ceiling.** An audited READ / FUNCTION-ASSIGNED / OPAQUE partition (coverage v3, on the corrected corpus) places **8.3% of word types securely read, 66.4% function-assigned and 25.3% opaque** (of 965 types). At the lexical-token level it is **18.2% read, 68.1% function-assigned and 13.8% opaque** (of 2,877 tokens). Before the glyph-field damage was made explicit, damaged tokens counted as clean words: 6.5 / 74.8 / 18.7 and 15.9 / 68.1 / 16.0. The *sign* level inverts. 41.2% of signs carry standard readings, and read signs account for **85.8% of all sign occurrences**: the script is overwhelmingly pronounceable in running text even though most word *values* are unknown. A formulaicity analysis quantifies the limit. **94.0% of everything written is formula, names and numbers**, and the open-and-opaque residue, the only material in which genuinely new linguistic content could hide, is **216 tokens (4.75% of the corpus)**. READ stays near its floor under any function-level method; a bilingual would be required to move it.

A propose-and-test program set out the dichotomy. Class-level function, metrology and sub-typing hypotheses can pass a within-corpus null. No specific phonetic or lexical reading of an opaque item has passed one, but most such proposals could not have passed by construction, so they are unsupported rather than refuted. A final one-target-at-a-time assault then worked the residue to completion. It validated the sealing category-tags KU / KA / RO / ZE / SI as a stratum that is not persons (denotations still undetermined), classed the *309 and *815 sign-families as class-level function heads (the *309 family rests mostly on damaged entries of one tablet), and formally exhausted the remainder at their attestation counts.

**The affiliation inference (held lightly).** The distinct question of which substrate *language* Linear A encodes is a **structured-subjective hypothesis at a prior-dominated ~16% joint posterior, bounded [0.05, 0.30]** (R415/R491) — driven by analyst-set likelihood ratios rather than a measured frequency, and left essentially unmoved by the entire descriptive arc. It is firewalled from every descriptive result above and must be held lightly, never stated decisively. Sound correspondences fail the comparative-method regularity test against every candidate family, and Swadesh-list comparison returns no basic-vocabulary matches. The corpus-internal toponym anchors (exact standalone tokens with independent Linear B place-name attestation) reduce to an HT-centred handful: **PA-I-TO (Phaistos), secure; U-MI-NA-SI (Amnisos) and SU-KI-RI-TA (Sybrita), probable** (R466). SE-TO-I-JA (Setoia) is an ethnikon on a Prassa cult vessel. RU-KI-TO and KO-NO-SO are corpus-internally absent, and KU-NI-SU is not Knossos: it is read as a cereal, but R708 lists it among HT 86 / HT 95 roster recipients, and the two readings are unreconciled.

**Conclusion.** Linear A is best understood today as a **recovered administrative system on a pronounceable but largely un-understood script**: a planned, pan-Cretan-formatted, register-partitioned palace record, kept by site-local regimes on an ancient shared platform. The honest calibration anchor is Kober's tripod (1948) — a partial sign grid and a structural/administrative skeleton — not Ventris and Chadwick's decipherment (1952). The descriptive layer is robust and stands entirely without the Bayesian affiliation frame; the affiliation inference is the ~16% prior-dominated hypothesis described above. Repeated structural, hypothesis-driven, and target-by-target probing now returns confirmations, refinements, and honest exhaustions rather than new structure, indicating that the descriptive picture has converged — what remains unread is catalogued, tested, and waiting on new finds, not on new methods.

---

## Deliverables

- **`PAPER_admin_system.md`** — the standalone, review-ready synthesis of the administrative system, every figure traced to a committed round.
- **`CORPUS_TRANSLATION.md`** — a best-attempt *function-level* rendering of all 1,721 inscriptions under the evidence tiers (secure values translated, recovered roles braced, everything else shown untranslated; no phonetic readings, no theonyms).
- **`STATE.md`** — the authoritative current-state doc; **`FINDINGS.md`** — the calibrated findings ledger.
- The pre-registered **predictions ledger** (`analysis/r563_predictions_ledger_results.txt`) — 35 falsifiable predictions for future finds, the post-audit successor to a Popperian falsifier statement.

## Citations

### Primary corpora

- Godart, L. & Olivier, J.-P. **GORILA** *Recueil des inscriptions en linéaire A*. Études Crétoises XXI, 5 vols. (1976-1985, suppl. 2011-). [Working edition via lineara.xyz.]
- Olivier, J.-P. & Godart, L. **CHIC** *Corpus Hieroglyphicarum Inscriptionum Cretae*. Études Crétoises 31 (1996).
- **DMic** *Diccionario micénico* (Aura Jorro 1985-1993).

### Key Linear A / Linear B scholarship

- Davis, B. *Minoan Stone Vessels with Linear A Inscriptions*. Aegaeum 36, Peeters (2014).
- Salgarella, E. *Aegean Linear Script(s)*. CUP (2020); *Writing in Bronze Age Crete*. CUP Elements (2024).
- Ventris, M. & Chadwick, J. *Documents in Mycenaean Greek*. CUP (1956; 2nd ed. 1973).
- Kober, A.E. "The Minoan Scripts: Fact and Theory." *American Journal of Archaeology* 52 (1948). [The "tripod" calibration anchor.]

---

*Project archive: `E:/OneDrive/Coding/LinA/`. Definitive state document: `STATE.md`. Round-by-round analysis scripts and saved outputs: `analysis/`. The affiliation inference remains a ~16%-posterior (prior-dominated, [0.05-0.30]) hypothesis, firewalled from the descriptive reconstruction and held lightly.*
