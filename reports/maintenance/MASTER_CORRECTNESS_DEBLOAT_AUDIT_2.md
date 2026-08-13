# Master correctness and debloat audit — pass 2

Audited and applied directly to `master` after tip
`12bbe53f2653dd98d86a3ede3c3f40eeeae7e1c6`.

## Applied corrections

### Automatic research removed

`.github/workflows/research-rounds.yml` was deleted. The repository no longer
contains a workflow that automatically reruns historical research rounds or
commits generated research output back to the default branch. The read-only
repository-audit workflow remains.

### R654 publication boundary repaired

The readable R654 generator source is preserved byte-for-byte as
`analysis/r654_consensus_translation_edition_source.txt`. The active Python path
is now a safety wrapper that redirects every output into ignored
`artifacts/r654/` and verifies that canonical `CORPUS_TRANSLATION.md` is
byte-identical before and after generation.

The earlier top-level comparison HTML was a shell whose eight ignored payload
files were absent. Stable top-level paths now contain accurate rebuild
instructions instead of claiming to be committed complete surfaces. A new test
runs the generator in a temporary directory and checks the canonical-file
invariant plus all eight browser sidecars.

### Dialogue experiment correctly demoted to pilot status

The original A–C preregistration and corrected grouped surfaces are preserved
under `experiments/linear_a_dialogue/runs/20260813/`.

They are not formally scored because:

- the corrected B surface was one contiguous 15-ledger/10-cult block, so it
  tested boundary finding rather than 25-piece classification;
- only three selected ledger pieces visibly contain `KU-RO`, below C1's
  registered threshold of eight;
- B's quoted `≈0.0009` null did not match the stated fixed 15/10 partition.
  The exact fixed-marginal tail is `4,876 / 3,268,760 = 0.001491697...`.

The prompt launcher now shuffles deterministically by default. `--grouped`
exists only to reproduce the archived pilot layout. Active generated prompt and
key files are ignored rather than committed.

### Invalid synthetic D draft removed before scoring

The condition-D source, stimulus and key were removed from HEAD but remain in
Git history. No scored D run existed. The design audit found that nuisance
variables could reach the D1 passing threshold without arithmetic: visible
CLOSED/BROKEN classes were strongly confounded with attested/novel entry-head
labels, and fractions occurred in three broken visible tablets and no closed
one. The hidden `KU-RO + lacuna` line was also already attested in the corpus,
contradicting the draft's total-line novelty claim.

### Small cruft and regression guards

The unreferenced zero-byte run file
`run_20260813_Adiag_short.txt` was removed. Repository hygiene tests now reject:

- any reintroduced automatic research workflow;
- tracked active dialogue-generation outputs;
- zero-byte run artifacts;
- compound maintenance archives such as `.tar.gz` and `.7z`;
- committed HTML with missing local `src` or `href` assets.

## Preserved deliberately

- `CORPUS_TRANSLATION.md`: current canonical readable edition;
- `CORPUS_TRANSLATION_R573.md`: immutable conservative control;
- `CORPUS_TRANSLATION_SOURCE_TRUST.md`: frozen source-trust edition;
- `data/interpretive/r653_interpretive_records.json`: unique structured input
  required to reproduce the best-effort English layer;
- numbered analysis scripts/results and prediction ledgers;
- non-empty raw model-run transcripts, explicitly labelled as pilot records.

## Scientific impact

This maintenance commit changes no READ/FUNCTION/OPAQUE grade, sound value,
gloss, morpheme, arithmetic result, coverage figure, corpus transcription,
prediction adjudication or language-affiliation estimate.
