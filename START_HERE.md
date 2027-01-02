# Start here: repository map and current research programme

This page is for those who want to work with the repository: what to read in
which order, the maintained commands, and the record of the rounds
`r617`–`r686`. What holds today is told in [`PAPER.md`](PAPER.md).
[`STATE.md`](STATE.md) tells it at length and holds the record of the rounds;
[`FINDINGS.md`](FINDINGS.md) sorts the findings by their strength and lists what
was withdrawn. The long paper of June 2026,
[`PAPER_admin_system.md`](PAPER_admin_system.md), is a record.

**Which texts to use.** New work reads the corrected corpus of 25 December 2026,
`data/corpus_2026_12_25/linear_a_2026_12_25.json` (see its
[README](data/corpus_2026_12_25/README.md)). The version before it,
`data/corpus_current/linear_a_current.json`, is kept unchanged for the tests
that were made on it (see its [README](data/corpus_current/README.md)). `data/lineara.xyz/inscriptions.json`
and `data/linear_a_corpus.tsv` hold the same 1,721 records before our
corrections. The rounds before `r710` were made on them (`r711` and `r712` ran
many of these again on the corrected text), and so were the editions in English.

**Who speaks.** The analyses were run, the texts written and the reviews made
with Claude, an AI system made by Anthropic. "The user" is the owner of the
project, who decides; "the lead" is the run of the system that carries out a
round; "an independent reviewer" is a separate run of the same system. (The
commits of most rounds of August 2026, `r617` to `r686`, do not say who or what
made them.) No specialist has checked the work.

## Current numbering

- **Scientific analysis ledger:** historical scripts through `r573`, followed by
  external-evidence and controlled follow-up work `r617`–`r686` (with
  intentional gaps and some round numbers containing parallel registered tests).
- **Reevaluation and follow-up rounds:** `r687`–`r691` are the September 2026
  reevaluation, and `r692`–`r791` are its follow-up rounds (`r722` was never
  used; `r779` and `r784`–`r786` have no entry, `r788` is registered and not yet run). Each round is documented in
  [`docs/REEVALUATION_2026_09.md`](docs/REEVALUATION_2026_09.md).
- **Maintenance-only interval:** git-log rounds 574–616 changed documentation,
  generated surfaces, and audits without adding scientific scripts.
- **`r791` is the last number and not a count.** `analysis/` holds files of some
  280 rounds. 481 older scripts that no current statement rests on were removed on
  25 September 2026 (`r714`); git's history has them, before commit 364c7df.
- The numbering gap is intentional; old scientific filenames remain stable
  citation addresses.

## Operational reading order

1. [`PAPER.md`](PAPER.md) — what holds today, and where its numbers come from.
2. [`data/corpus_current/README.md`](data/corpus_current/README.md) — the
   corrected texts, and what was corrected in them.
3. [`docs/REPOSITORY_GUIDE.md`](docs/REPOSITORY_GUIDE.md) — sources of truth,
   generated files, and correction rules.
4. [`analysis/README.md`](analysis/README.md) — the experiment ledger and current
   endpoint.
5. [`docs/REEVALUATION_2026_09.md`](docs/REEVALUATION_2026_09.md) — the record of
   the rounds from `r687` on.
6. [`docs/CORPUS_PROVENANCE.md`](docs/CORPUS_PROVENANCE.md) — source granularity,
   RILA-S1 status, and identifier policy.
7. [`CONTRIBUTING.md`](CONTRIBUTING.md) — evidence and reproducibility gates.

For the rounds of August 2026 (`r617`–`r686`), all of them on the text before our
corrections:

- [`docs/DECIPHERMENT_ROADMAP.md`](docs/DECIPHERMENT_ROADMAP.md) — what
  `r617`–`r686` implement and which evidence remains blocked.
- [`docs/R679_SOURCE_FAMILY_ALIGNMENT.md`](docs/R679_SOURCE_FAMILY_ALIGNMENT.md)
  — detailed source ancestry, dependence diagnostic, review queue, and claim
  ceiling.
- [`docs/R684_TYPED_OPAQUE_FRONTIER.md`](docs/R684_TYPED_OPAQUE_FRONTIER.md)
  — the last semantic edition of the series and its typed frontier blockers.
- [`docs/R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md`](docs/R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md)
  — standalone orthographic companion and its no-overlay claim ceiling.
- [`docs/R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md`](docs/R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md)
  — standalone site-conditioned companion and the supersession of R657's inferential
  headline.
- [`docs/R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md`](docs/R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md)
  — standalone post-discovery deployment-transport audit and its
  site/support-sensitive abstention.

## Maintained commands

```bash
python analysis/r750_short_paper_numbers.py    # the numbers of PAPER.md, counted or taken from the rounds' reports
python tools/run_here.py <script>              # an older script, on the checkout that it stands in
python -m unittest discover -s tests -v
python tools/repo_audit.py
python tools/build_corpus_exports.py
```

`tools/build_corpus_exports.py` makes `data/linear_a_corpus.tsv` from the text before
our corrections. For a table of the corrected texts give it `--inscriptions
data/corpus_current/linear_a_current.json`, and with `--tsv` and `--merged` two
files of your own.

**What they need.** `r750` needs Python alone. The test suite needs a full clone
(some tests read the git history), Python 3.14.5,
numpy 2.4.6 and Pillow 13.0.0, as `.github/workflows/repo-audit.yml` installs
them: the report of `r680` names the version of Python, and `r681` to `r684`
stop under any other. `r686` and `r727` need numpy, the sign reader in
`tools/signreader/` PyTorch. Tests that need files which the repository does not
hold are skipped where these are missing; so the numbers on the seals (`r749`), on
the words of other languages (`r748`, `r751`, `r757`) and on the names of vessels
(`r754`) are not counted again on GitHub.

**Older scripts.** Those numbered `r573` or lower look for the checkout in a folder
on the author's disk, and some later ones load them. Started directly they stop on
another computer; on the author's own they read and overwrite the first checkout,
also from a second one. `tools/run_here.py` leads them to its own checkout. (The
workflow makes a folder of links instead, for the tests of `r718`, `r724` and
`r726`.)

**Set `PYTHONHASHSEED`** when you compare outputs. In at least sixteen rounds
something depends on Python's string hash, and which one the committed files were
made with was not recorded: `r692`, `r693`, `r697`, `r701`, `r704`,
`r705` and `r706` (found by `r709`), `r458`, `r489`, `r520`, `r538` and `r572` (the
registration of `r745`), `r440`, `r442`, `r451` and `r541` (in a sample of ten older
scripts). Mostly it is the order of tied lines; simulated p-values can move a
little. No verdict moved where this was tried.

To refresh the public upstream comparison at the pinned source commit:

```bash
mkdir -p data/intake/upstream reports
curl -fL \
  https://raw.githubusercontent.com/mwenge/lineara.xyz/43fe7cf1abc8e6bb1ea3228c3a1bd5938709620a/LinearAInscriptions.js \
  -o data/intake/upstream/LinearAInscriptions.js
python tools/lineara_js_to_json.py \
  data/intake/upstream/LinearAInscriptions.js \
  --map inscriptions \
  --output data/intake/upstream/inscriptions.json \
  --duplicate-policy last \
  --duplicates-report reports/r617_upstream_duplicate_keys.json
python analysis/r617_external_corpus_reconciliation.py
python analysis/r618_knzg58_fraction_constraints.py
python analysis/r619_knzg57_iconographic_transfer.py
python analysis/r620_allograph_layer.py
python analysis/r621_recurrence_unlock.py
python analysis/r625_terminal_je_source_robustness.py
python analysis/r625_suffix_paradigm_network.py
python analysis/r626_formula_deletion_grammar.py
python analysis/r626_morphology_uncertainty_audit.py
python analysis/r627_suffix_slot_network.py
python analysis/r627_heldout_affix_productivity.py
python analysis/r628_cross_site_isolated_labels.py
python analysis/r628_formula_gap_induction.py
python analysis/r629_fch_correction_named_tests.py
python analysis/r630_independent_source_adjudication.py
python analysis/r631_sigla_thera_reconciliation.py
python analysis/r632_downstream_prediction_adjudication.py
python analysis/r633_wola_named_hypotheses.py
python analysis/r634_epigraphic_3d_audit.py
python analysis/r635_sigla_2026_remainder_reconciliation.py
python analysis/r636_recent_results_and_corpus_corrections.py
python analysis/r637_sigla_overlay_theory_sensitivity.py
python analysis/r638_ht9a_adjudication.py
python analysis/r639_fraction_audit_and_ingestion_sweep.py
python analysis/r640_external_hypothesis_register_audit.py
python analysis/r641_sigla_dating_crosscheck.py
python analysis/r644_lb_nameslot_homograph_screen.py
python analysis/r645_anchor_candidate_dossiers.py
python tools/run_here.py analysis/r646_residue_quality_typing.py
python analysis/r647_sigla_gap_closure.py
python analysis/r652_queue_and_prediction_consolidation.py
python analysis/r653_corpus_translation_edition3.py
python analysis/r655_clean_core_reader.py
python analysis/r674_semantic_claim_provenance.py
python analysis/r675_sigla_snapshot_mismatch_audit.py
python analysis/r676_transcription_confidence_audit.py
python analysis/r677_cross_witness_structural_invariance.py
python analysis/r678_semantic_frame_v2.py
python analysis/r679_source_family_alignment_calibration.py
python analysis/r680_display_span_provenance.py
python analysis/r681_semantic_frame_v3.py
python analysis/r682_typed_onomastic_evidence.py
python analysis/r683_onomastic_selectivity_calibration.py
python analysis/r684_typed_opaque_frontier.py --write-reports --write-artifacts
python analysis/r685_site_conditioned_support_recalibration.py --write-reports
python analysis/r686_artifact_site_deployment_transport.py --write-reports
```

`r617`, `r620` and `r621` need the download and stop without it. `r629`–`r641`,
`r644`–`r647`, `r652`–`r655`, and `r674`–`r686` need only
committed inputs (the frozen baseline, derived source
manifests, `reports/r617_corpus_delta.json`, and `data/external/zolden/`), so
they run without the upstream download or any protected source asset.
`r646` loads scripts from before `r574`, and therefore goes through
`tools/run_here.py`. The script of `r628` on isolated labels does not give its
committed file any more ([`STATE.md`](STATE.md), at "Purged").

The explicit duplicate policy is intentional: the upstream JavaScript contains
two conflicting `KH101` entries. The parser's default remains fail-closed; the
manual import sequence above reproduces JavaScript `Map` last-value semantics
only while writing hashes and differing fields to the audit report.

GitHub Actions runs `.github/workflows/repo-audit.yml` on pushes to `master` and
pull requests. It makes the numbers of `PAPER.md` again and compares them with
the committed ones; then it runs the unit tests and the structural audit. It has
read-only repository contents permissions and cancels superseded runs for the
same workflow and ref.

The former `.github/workflows/research-rounds.yml` was removed. No workflow
automatically reruns historical research rounds or commits generated research
outputs to `master`. Run the commands above locally when a research refresh is
needed, review the generated differences, and commit accepted outputs
deliberately. Rights-sensitive source audits also remain local; their committed
outputs remain fully deterministic from the derived manifests.

A frequency increase or iconographic resemblance is an invitation to run a
registered test. It is not, by itself, a new READ or FUNCTION assignment.

## The predictions of June 2026

`analysis/r563_predictions_ledger_results.txt` holds 35 falsifiable predictions for
future finds. It was written in June 2026 on the uncorrected corpus and is not
changed. At least four of the 35 need a remark before a new find is held against them:
P09 (its 95% holds by definition: `r747`), P10 (6.5% read is 8.7% on the corrected
corpus, and the "reachable" share is withdrawn: `r747`), P12 (its band begins at
61.5%; the corrected corpus gives 59% now: `r757`) and P32 (`r744` found a
difference between early and late tablets that can be given neither to time nor to
place). The later predictions, P36 to P42, stand in the reports of `r629`, `r644`,
`r657`, `r659`, `r661` and `r663`; of P38's seven types two have fallen away (see
`r656`–`r663` below), and the present roundels speak against P37 (see `r633`).

## The record: `r617`–`r686` (August 2026)

These rounds held the project's model of `r573` against other digital sources and
against controls. They read the text as it stood before our corrections, and none
of them was run again on the corrected one; some of their counts were made again
in December 2026. What is left of them:

- Six numbers and 53 descriptions in the digital corpus were corrected (`r617`).
  These and later corrections are in `data/corpus_current/`.
- SigLA, another digital edition, has 1,260 of the words and signs too. In some 30 to 40
  of them it reads another sign; the rest agree, or are unread or divided
  otherwise there (`r664`, counted again).
- Read with Linear B's sounds, eleven undamaged words of three or more signs stand
  in both scripts. Two would if the consonants were dealt anew, about five by
  their own syllables (`r683`, `r750`, `r751`). Three are names of places.
- The signs that are plain vowels in Linear B begin words far more often than
  other signs do (`r640`, counted again by `r757`).
- No sign of unknown sound was given one (`r669`), and the tests with Cretan
  Hieroglyphic decide nothing (`r643`, `r651`, `r727`). Most of these tests could
  hardly have succeeded with so few texts.
- The "clean core" (`r646`, `r655`) and the "semantic frame" editions (`r664` to
  `r684`) are kept as a record only.

The bullets below tell round by round what was found at the time; where a later
round has corrected it, they say so. The rounds from `r687` on are in
[`docs/REEVALUATION_2026_09.md`](docs/REEVALUATION_2026_09.md).

- `r617`: the pinned public source contains no new records relative to the
  committed 1,721-record snapshot; it supplies six transcription corrections,
  53 metadata corrections, and one audited conflicting duplicate (`KH101`).
- `r618`: KN Zg 58 is non-identifying at the published resolution; all 720
  relative orders of its six anonymous fraction signs remain possible.
- `r619`: RU beside a vessel base is a strong single-base lead, not a semantic
  reading; PA and KA tests are underpowered.
- `r620`: an exact sign/codepoint/allograph crosswalk is now maintained, with
  target-excluded provisional suggestions for KN Zg 57b.
- `r621`: no recurrence threshold crossing and no lexical promotion.
- `r623`/`r624`: literature audit (B. Davis's chapter in *The Wor(l)ds of Linear
  A*, 2025, 43–60) — formula architecture replicates
  at class level; no specific lexical/syntactic reading is supported;
  terminal `-JE` emerges as a positional candidate (results committed without
  their scripts, a3616fa and 1984c52).
- `r625`–`r628`: `-JE` survives source/site/genre robustness screens as a
  robust unnamed relational-ending *candidate*; paradigm-network, uncertainty,
  held-out-productivity, and formula-gap gates cannot decide it (they fail
  `-TE` too; R627 could never pass `-JE`: R688, R713) — no promotion. On the
  corrected corpus only five whole words end in `-JE`, each once, which is too
  little to speak of an ending (corrected on 2026-12-24, R757).
- `r629`: the text-only named tests measure 17/26 closure, six upward corrections,
  stable raw archive order, and tighter residuals in both touched testable
  sections; they provisionally label P12/P34 `SUPPORT`, P33 `UNDERPOWERED`, and
  register P36. R632 preserves the measurements but corrects the score because
  the full metadata delta and exact r563 trigger thresholds were not applied.
- `r630`: the compiled GORILA-errata layer reports HT119's corrected 68 as
  GORILA-edition-anchored (the one P12 verdict flip); no printed edition witness
  was directly inspected in-repo. The other five corrections have no
  in-repo numeral surface. Pending errata are pre-declared with today's
  impact computation — including HT27a, whose GORILA value would move a
  residual *away* from closure — and P36's blind-scoring set excludes the
  known errata records (`reports/r630/p36_amendment.json`). Since then all six
  corrected numbers have been found in the printed edition (R715 to R731: HT 67,
  HT 107, HT 119, HT 127b, HT 131b, TY 2; places in
  `data/corpus_current/changelog.tsv`).
- `r631`: the June 2026 SigLA Theran overlay resolves seven faces to six
  physical objects, with one exact agreement and five substantive conflicts;
  the frozen baseline is not overwritten.
- `r632`: P12/P33/P34 receive their exact downstream checks. All three triggers
  remain unmet; KU-RO closure moves only from 16/26 to 17/27 under public
  corrections, while terminal `-JE` and the 16/50/0 formula inventory do not
  move under the Theran overlay. (On the corrected corpus KU-RO closes in 16 of 27
  sections: R757.)
- `r633`: 31 named 2026 hypotheses are audited directly. Formal recurrence and
  formula order reproduce, and VSO and acrophonic meanings do not identify. The
  four-site roundel `A-` pattern, called a strong lead then, is none: `A-` is no
  commoner on roundels than elsewhere (4 of 61 first words against 77 of 499), and
  its p of 1.9e-6 was circular (corrected on 2026-12-24, R757).
- `r634`: seven drawings, two static image pairs, and two 3D model pages are
  graded separately. There are zero direct 3D autopsies and no protected asset
  is redistributed.
- `r635`: the 18 non-Theran documents of the 2026 SigLA releases are
  reconciled from committed layers — 4 exact, 8 word-level conflicts, KH 101
  label-scheme-open, 5 extraction gaps — and the committed 218-row divergence
  catalogue is triaged into `reports/r635/correction_candidate_queue.tsv`
  (four operator-level rows, including SigLA SA-RO vs HT9a KU-RO). The SigLA
  layer carries no numerals, so numeral corrections stay on the
  GORILA/RILA/errata path; the baseline is unchanged.
- `r636`: a current-source sweep finds no newer SigLA release or lineara.xyz
  revision, but separately confirms **18 exact AB21/AB22 family-level
  corrections across 14 documents** and resolves `KH101` in favour of the
  populated last entry already present in the baseline. A 1,378-row
  damage-marker annex makes the r547 parallel-layer issue machine-readable.
  Recent thesis/preprint results add methodological controls only: no lexical,
  phonetic, grammatical, or affiliation promotion.
- `r637`: instrument-level sensitivity of the headlines to the contested SigLA
  readings. Numeral arithmetic is unaffected by construction; the formula
  inventory and terminal `-JE` show measured zero exposure; `-TE` is
  ending-invariant (DE-ME-TE ↔ RA-DE-ME-TE is now a flagged contested string);
  KH11's A-DU → A-DU-ZA would only sharpen the chancery's HT concentration.
  The one real sensitivity was HT9a's total line (SigLA SA-RO vs KU-RO,
  ≈1.5 closure points if demoted) — the programme's top adjudication target.
  The r636 pending numerals are pre-declared with directions (HT113 30 → 2 is
  DOWNWARD) and marked non-blind in `reports/r637/p36_amendment_2.json`.
- `r638`: HT9a adjudicated. SigLA's committed sign table carries KU-RO on
  HT 9a inside the A-RU-KU-RO word-grouping join (split point = the
  baseline's line break); SA-RO is the header on both sides; word
  inventories match exactly under that split; HT 9b supplies a plain KU-RO
  control; both public drawings are visually consistent (link-only, hashed).
  The catalogue's SA-RO row is an alignment artifact and the r637
  sensitivity is retired — operator-word closure exposure is now zero.
  The GORILA fraction erratum on the same line stays open for plate
  collation (closure verdict-invariant either way).
- `r639`: the fraction pins are correction-robust — J = 1/2 (HT104) and the
  additivity-dependent 1/8 (HT51b's 5/8 ligature; no pin since `r747`: the
  5/8 is the site's own label) survive the GORILA HT9a erratum, the HT13
  lacuna, and the HT123a sign-identity dispute, singly and combined; HT9a's
  jackknife is a non-pin under either total reading.
  Sign-level: HT 6a's A717 agrees with the baseline's 𐝓; HT 115a's A718 is
  queued (arithmetic impact zero). Sweep: master is the only branch; the
  corrupt bootstrap payload is removed (unrecoverable); the external
  hypothesis register and dating layer are queued as named audit targets.
- `r640`: the Zolden hypothesis register (27 rows) maps onto ours with zero
  contradictions. Convergences: the vowel-onset bias reproduces under a
  fully enumerated exact null (p = 0.0074 on our declared universe; below 0.001 on
  the corrected corpus, R757), and
  their DĀMOS-holdout onomasticon lands on three of our four registered
  anchors (PA-I-TO, SE-TO-I-JA, SU-KI-RI-TA). R679 later shows this is a
  dependent-source computational convergence, not independent replication.
  Their kober_grid vs our negative paradigm gates is different-endpoints,
  not contradiction; both programmes refuse the paradigm promotion.
- `r641`: the SigLA dating layer agrees with the baseline period field at
  era level on 99.3% of the 534 doubly-dated records; the one era conflict
  (KN Zf 13, metal object) is outside the administrative evidence, the
  three phase conflicts are the late-Khania LM IIIA tail (queued), and 153
  records gain a first-ever date (overlay only). Phaistos splits 46 MM II
  vs 6 MM III: the partition-ancient conditionality holds under both
  floors.
- `r642`/`r643`: a raw-sign Cretan Hieroglyphic programme -- literal
  KU-RO-style lookup in homomorphic CH transcriptions is shown circular,
  legacy CH files are quarantined, and the pre-registered raw-codepoint
  positional screen, executed on the pinned 317-document linear0 layer,
  returns ZERO corrected function candidates; after the fail-closed scope
  reconciliation the held-out KU-RO-annotated group has two corpus
  attestations (Malia), one inside the numeral-rich screen scope --
  still unscoreable, role scores a three-way tie. No promotion.
- `r644`: the LB name-slot homograph screen systematizes the proper-name
  channel (the one reading-adjacent route needing no bilingual). Aggregate
  no inventory-wide personal-name-slot enrichment is detected (p = 0.47 vs
  the 41.3% base rate),
  while the toponym-like channel mechanically re-finds the three
  LB-visible anchors and adds A-KA-TA (Knossos); three personal-name
  candidates (TA-NA-TI, KI-DA-RO, DA-I-PI-TA; all three also in Zolden's list of
  July 2026, the last two in the list on J. Younger's pages, after Godart 1984)
  carry double keys. All stay
  at ANCHOR-CANDIDATE tier; nothing moves to READ; P37 (roundel A- blind
  endpoint) is registered in `reports/r644/registered_predictions.json`.
- `r645`: promotion gates run on the four candidates with PA-I-TO as
  control. TA-NA-TI (4/4 counted entries, four HT tablets, 98th-percentile
  recurrence) and KI-DA-RO (2/2 incl. the exact-closing HT117a KI-RO list)
  strengthen; DA-I-PI-TA holds (two Zakros tablets, ZA guard applied);
  A-KA-TA downgrades to NAME-OR-PLACE-AMBIGUOUS. Control lesson: LA slots
  cannot separate person from place — promotion runs through LB series
  profiles and cross-site attestations. All stay ANCHOR-CANDIDATE tier.
  On the corrected corpus TA-NA-TI stands three times unbroken and KI-DA-RO
  once, and the A-KA-TA of KN 32a is broken at its end; two of the names are in
  the lists of Linear B only by rules that were written after they had been
  missed. So no candidate is stronger than the others (R757).
- `r646`: the 210-token open-and-opaque residue is quality-typed under its
  registered gates (228 → 210 reproduced exactly): 76 tokens sit on
  source-contested documents, 3 on damage-adjacent lines, 38 on
  damage-bearing records — the CLEAN hard core is 93 tokens ≈ 1.77% of
  everything written. Overlay annotation only; the registered line was
  210 / 3.99% on the uncorrected baseline (220 / 4.72% on the current corpus by the same printed line, R712, which starts from the baseline's core; by R572's recipe on the current corpus's own core 239 / 5.1%, and 168 / 3.7% without the 71 words with a lost sign that the legacy reader counts as whole words: R712's D6 and R746's recount, post hoc; the second is the reading that stands, by the user's decision of 2026-12-19: R745, whose registered count, on R743's layer, is 171 of 4,585).
- `r647`: the five SigLA extraction gaps close without a new conflict —
  KE 6 / KH 93 empty on both sides (KE 6a drawing visibly blank), KH 103's
  six-logogram sequence consistent with its commodity list, KN 49
  fraction-consistent plus a SigLA MM IIA dating (early Knossos), KN 54
  sign-for-sign consistent. Every 2026 SigLA release document is now
  reconciled; overlay in `data/provenance/r647_sigla_gap_overlay.tsv`.
- `r648`-`r651`: the CH identification tightens -- r648 shows the
  positional score formulae cannot identify semantic operator labels;
  r649 pre-registers an atomic-position-profile replacement (never run); r650
  finds no support-matched bare/+031 paradigm; r651 shows that the pairs of
  signs in Davis 2024's CH→LA comparison (32/60) agree more than chance allows,
  which does not tell one language from a shared script. No promotion
  (reports/batches/R648_R651_SUMMARY.md).
- `r652`: the correction queue and live forward predictions consolidate
  into regenerable surfaces -- reports/queue/CURRENT_QUEUE.tsv (every
  item, latest status, unlock: a drawing, edition page, or GORILA plate;
  none compute-bound) and reports/queue/LIVE_PREDICTIONS.json (P36 with
  both blindness amendments, P37, r563 statuses). The five pending
  numerals carry a stroke-edit typology; all stay non-blind for future
  P34/P36 scoring. Both files are of August 2026 and are not kept up: HT 10a
  and HT 17 have been settled since (R732), and the open readings of today are
  the `open_variants` in `data/corpus_current/linear_a_current.json`.
- `r653`: CORPUS_TRANSLATION.md edition 4 — one adopted edition-anchored
  correction inline (HT119 VIR 67→68, closure recomputed to NEAR-MISS)
  plus the source-trust annotation layer (203 records: remaining
  correction statuses, 82 divergence flags, plate questions, the 87
  hosts of the 93 clean-core residue tokens named in place, four
  anchor-candidates). Folds the parallel r654 consensus branch's one
  decision into master's readable flagship (27 open variants + 4
  partial-consensus kept explicit); idempotent; regeneration r573 →
  r653. The branch's compressed-artifact packaging is not adopted. (An older
  state now: the edition to read is `CORPUS_TRANSLATION_2026_09.md`, see
  [`docs/TRANSLATION_EDITIONS.md`](docs/TRANSLATION_EDITIONS.md).)
- `r654`: the consensus-edition branch merged as apparatus beside the
  flagship (three-surface design; decisions identical to edition 4;
  frozen inputs hash-verified). Merge-time fixes: R573 control
  materialized from its pinned blob, payload framing repaired
  losslessly, test-suite surface guard added (69 tests pass);
  rebuild-only derivatives gitignored; follow-up commits remove the
  blob packaging entirely (plain sources + plain JSON, every content
  hash preserved) and neutralize the legacy value-semantic gloss
  family in the interpretive source (revision 1: 88 entries, 26
  records, ledgered). Caveat history in
  `reports/r654/MASTER_MERGE_REVIEW.md`.
- `r655`: `CLEAN_CORE.md` renders the 93 clean-core residue tokens (r646)
  on one page, each with its full administrative line context and shape.
  Key finding: they are barely lexical — 84/93 bear a numbered `*NNN` sign
  (a palaeography problem), 0 are multi-sign word candidates; the standing
  unlock is plate-level sign adjudication (RILA-S1 tables), not a
  bilingual. Every token stays OPAQUE. The page is not the whole of what is
  left to read, as it was called: the coverage count had taken the unread
  words in plain signs out beforehand, as names (`r747`). Nor are all 93
  clean: 20 are marked as broken in the corpus's own glyph field, and 61 stand
  unchanged and unbroken in the corrected corpus (R757).
- `r656`–`r663`: correct two r655/r646 descriptions and classify sign
  deployment. "Open" meant *below r559's recurrence threshold of 3*, not
  hapax — the 93 occurrences are 85 types. Of the 7 independent repeats two do
  not exist: `*306-TA-JE` was one object entered twice, and PU₂ at PK Za 16 is
  the beginning of a longer word (R757). R657's global-pairing arithmetic
  for the 7 independent repeats (45/135,135 = 1/3,003) is retained as
  historical, but R685 supersedes its inferential use with site-conditioned
  calibration; it is not a current support-system headline. The frontier is
  **unvalued, not uncatalogued**: r620 maps 48/55 sign IDs, leaving
  77/84 tokens fully mapped and 7 true gaps (P39/P40). A held-out
  classifier (balanced accuracy 0.918, permutation p = 0.0001) historically
  described only `*118` as syllabogram-control-like *deployment* — not a sound
  value. That global control comparison is not a current target-specific
  promotion: R686's artifact/site/support audit ends
  `SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN` because its strict support
  panel fails named-logogram recall. `*118` historically closed
  DUAL_DEPLOYMENT_CONFIRMED / PRODUCTIVE_SUFFIX_NOT_IDENTIFIED (P41/P42), but
  the former description is not robustly promoted. r530's logography index is
  0.449 to 0.525 on the baseline, by what one takes the 183 mixed words for.
  Surfaces:
  `CLEAN_CORE_RECURRENCE.md`, `SIGN_PRIORITY.md`, `STAR118_DOSSIER.md`.
- `r664`: decodes the committed SigLA OCaml-Marshal payload directly and
  aligns it sign/word/line-wise to the frozen baseline and older Zolden layer.
  The historical 802-document/5,144-sign provenance claim does not match the
  committed witness's observed 772/4,942; the discrepancy is explicitly
  unresolved in this frozen round. R675 later resolves the mismatch at the
  snapshot-class level. Witness disagreement, joins, splits, lineation, and
  boundaries remain separate apparatus events. No reading or text is promoted.
- `r665`: builds a source-linked semantic-frame edition beside, not over, the
  canonical translation. It separates actual diplomatic sign tokens, inherited
  functional rendering, structural paraphrase, five separate confidence
  axes, and disabled lexical/attachment hypotheses.
- `r666`: audits all 391 legacy *Further entry for* lines. No implied
  cross-line carry passes: entity carry is 0/76 held out; commodity carry is
  31/81 and no better than its null. All such attachments remain disabled.
  The test could not have found a carry-over: a scribe writes a name or a sign
  for goods when it changes (R757). `r750` counts goods from the heading over a
  row.
- `r667`: a target-masked, physical-object-grouped three-role classifier
  fails its predeclared effect-size/per-class gates (TOTAL_OPERATOR recall 0)
  and therefore abstains on all 93 clean-core occurrences.
- `r668`: the narrow masked-value procedure passes a known-script positive
  control on held-out Linear B (38/40 top-1; both errors rejected by its
  confidence gate; 38/38 selective accuracy). Exact-word overlap is excluded
  from the primary score and retained only as a diagnostic ceiling.
- `r669`: freezes the R668 candidate inventory and thresholds before
  exhaustive Linear A deployment (22 eligible numbered signs × 61 candidates,
  object/form-disjoint validation, 10,000 paired-label simulations per sign,
  global Holm control). Every sign—including `*118`, `*301`, `*306`,
  `*314`, and `*47`—abstains; there are zero provisional value candidates.
  Only `*301` could have passed: the rule asks for support from 16 words, and
  the other 21 signs stand in 2 to 14 usable ones (R757).
- `r670`: a sign-identity-blind topology model passes its leave-one-site-out
  clay positive control (balanced accuracy 0.641 vs null 0.581; gain 0.060),
  but the frozen model fails on sealings (gain -0.003, p = 1). On vessels (gain
  0.003, p = 0.434) it was not tested: 24 of the 37 with a number are the tablets
  of Zakros, which the digital text calls stone vessels, and the 13 others are
  fewer than the 20 that the round asks for (R757). The committed Davis CH→LA table has only the 32/60
  aggregate, not pair identities, degrees, objects, materials, sites, or order
  authority, so the registered degree-preserving cross-script test abstains.
  Structural transfer, sign value, and language identity are not identified.
- `r674`: audits semantic-claim provenance. It finds 849 legacy lines with a
  non-`NONE` lexical-semantic label and zero typed lexical references; no
  lexical claim is promoted.
- `r675`: resolves the SigLA count mismatch at the snapshot-class level. The
  tracked 772-document/4,942-attestation payload is fully traversed; the absent
  historical 802/5,144 generated snapshot is superseded, and its exact
  record-level delta cannot be reconstructed from committed evidence.
- `r676`: separates sign-content agreement from the historical placement construct.
  Content-only comparison finds zero overstatements; 80 combined line-local
  `HIGH` labels become `MEDIUM` because the signs agree but lineation differs.
- `r677`: tests structural invariance across the aligned layers. The strong
  gate fails: (611 exact + 13 boundary-preserving) / 781 = 0.799, while 157
  substitutions enter a review-only queue. No semantic assignment changes.
  Of the 157 only 48 are other signs or another number of signs: 54 are marks of
  doubt, 48 two signs missing from the table of codes, seven word divisions
  (`r679`).
- `r678`: publishes the historical six-axis, evidence-first semantic-frame v2.
  Its legacy physical-placement construct is `HIGH`/`MEDIUM`/`NONE` =
  343/829/2,741, all 849 unsupported
  lexical semantics are cleared, and there is no promotion or canonical
  rewrite.
- `r679`: establishes that the aligned source layers are dependent computational
  layers; Zolden is a derived compilation, not an independent epigraphic
  witness, and zero independent witnesses were directly inspected. It computes
  strict encoded ordinal lineation, not direct physical placement: 192 HIGH /
  980 MEDIUM / 2,741 NONE, recommending 151 legacy HIGH→strict MEDIUM
  construct/evidence-gate migrations. R681 subsequently activates the axis and
  labels. Detailed method: [`docs/R679_SOURCE_FAMILY_ALIGNMENT.md`](docs/R679_SOURCE_FAMILY_ALIGNMENT.md).
- `r680`: links 897 display labels on 849 lines to typed diplomatic spans;
  status is 91 exact / 3 boundary / 48 variant / 662 baseline-only / 93 without
  a token comparison. Lexical evidence remains zero.
- `r681`: makes encoded ordinal lineation active in semantic-frame v3,
  preserves R678 placement only as legacy provenance, and attaches exactly 157
  transcription/apparatus-review annotations. R680 and R678 reverse exactly.
- `r682`: adds 29 typed onomastic references on 19 exact token spans and 11
  surfaces under R644's screen, which detected no inventory-wide enrichment.
  It makes zero new person/place resolutions: R645 dossiers and optional bundles
  remain review-only/unresolved, while registered anchors retain their upstream
  status. Lexical semantics are NONE on 3,913 lines; 610 inherited line
  hypotheses plus four optional root bundles make 614 total, with zero enabled.
  This reversible predecessor interface is
  [`docs/R682_TYPED_ONOMASTIC_EVIDENCE.md`](docs/R682_TYPED_ONOMASTIC_EVIDENCE.md)
  validated by
  [`docs/schemas/r682_semantic_frame_v3_onomastic.schema.json`](docs/schemas/r682_semantic_frame_v3_onomastic.schema.json);
  it inherits the R681 base documented in
  [`docs/SEMANTIC_FRAME_EDITION_V3.md`](docs/SEMANTIC_FRAME_EDITION_V3.md).
- `r683`: independently calibrates that onomastic layer without extending the
  edition. In 100,000 orthography-preserving permutations, total homography is
  13 versus a null mean of 2.438690 (`p = 0.000019999800`), an orthographic-map
  result only. Union and both-digitization name selectivity are not detected
  (`p = 0.115698843012` and `0.141268587314`); the digitization-1/2 split
  (`0.009059909401` / `0.695043049570`) is non-robust. The 12 exact-name
  references occupy 11 artifacts and 0/6 types have cross-site validation.
  It asked about names of persons alone; three of the shared words are names of
  places, which stand on the other side of its test (R757).
  R683 is a report-only orthographic companion; no claim is promoted. See
  [`docs/R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md`](docs/R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md)
  and its closed
  [`report schema`](docs/schemas/r683_onomastic_selectivity_calibration.schema.json).
- `r684`: overlays directly on R682 to form the last semantic edition/interface
  of this series, made from the uncorrected text. It resolves all 93
  clean-frontier occurrences to exact corpus loci (85 types / 84 face-collapsed
  artifacts), attaches typed evidence
  channels and next-evidence blockers, and leaves every target
  `OPAQUE`/`ABSTAIN` with zero semantic mutation. R683 is not in the edition
  chain. See [`docs/R684_TYPED_OPAQUE_FRONTIER.md`](docs/R684_TYPED_OPAQUE_FRONTIER.md)
  and its closed
  [`schema`](docs/schemas/r684_semantic_frame_v3_frontier.schema.json).
- `r685`: recalibrates R657's 7 types / 14 distinct artifacts under explicit
  site-conditioned nulls without extending R684. The post-discovery primary
  exact-site-pair-stratum tail is **3/15 = 0.2** for exact, broad, and joint
  thresholds. Named sensitivities are **9/1575 = 1/175**,
  **15/1575 = 1/105**, and **15/105 = 1/7**; none is selected or combined.
  Status is
  `SITE_CONDITIONED_ASSOCIATION_NOT_DETECTED_POST_DISCOVERY_NO_PROMOTION`.
  The legacy R657 **45/135135 = 1/3003** is historical arithmetic only; P38
  remains live, unchanged, and unevaluated. R685 is a standalone
  site-conditioned companion, not an edition. See
  [`docs/R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md`](docs/R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md)
  and its closed
  [`schema`](docs/schemas/r685_site_conditioned_support_recalibration.schema.json).
- `r686`: the last standalone post-discovery deployment-transport audit
  challenges R662's historical global description of `*118`. Its primary
  method control passes (minimum balanced accuracy **0.887804878049**;
  **0/100000** joint label permutations; add-one
  **p = 0.000009999900**; Wilson upper **0.000038413113**), but the strict
  non-HT Tablet-versus-non-Tablet support panel with **42 controls = 39
  syllabograms + 3 named logograms** fails named-logogram recall at **1/3**.
  (R686 too took the tablets of Zakros for stone vessels: the panel says nothing
  of `*118`, R757.) The controlling interpretation is therefore
  `SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN`: no sign class, value,
  reading, function, or translation is promoted, and all five linked R684
  frontier references remain `OPAQUE`/`ABSTAIN`. See
  [`docs/R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md`](docs/R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md)
  and its closed
  [`schema`](docs/schemas/r686_artifact_site_deployment_transport.schema.json).

`r617`–`r686` leave the core r573 coverage and affiliation statements
unchanged. Later, R712 corrected the coverage line on the current corpus,
R718 withdrew the two affiliation negatives as untested, and R747 withdrew
fifteen sentences, the share of "function-assigned" words among them
(`STATE.md`). R757 counted the numbers of the short paper again. Full outputs are
the numbered `analysis/r617_*` through `analysis/r686_*` ledger (with the declared
gaps), machine-readable companions under `reports/`, and batch summaries under
`reports/batches/`.
