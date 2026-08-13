# Translation editions

The active and frozen whole-corpus surfaces are:

- `../CORPUS_TRANSLATION.md` — current canonical readable consensus edition;
- `../CORPUS_TRANSLATION_R573.md` — immutable conservative R573 control;
- `../CORPUS_TRANSLATION_SOURCE_TRUST.md` — frozen R653 source-trust edition;
- `../data/interpretive/r653_interpretive_records.json` — frozen structured
  best-effort English source used by R654.

R654 comparison, consensus and interpretive derivatives are rebuild-only:

```bash
python analysis/r654_consensus_translation_edition.py
```

They are written below ignored `artifacts/r654/`. The safe wrapper is forbidden
from modifying the canonical `CORPUS_TRANSLATION.md`, and the test suite verifies
that invariant while also checking that the generated browser has all eight
sidecar payloads.

The original readable generator source is retained as
`../analysis/r654_consensus_translation_edition_source.txt`; it is loaded only
through the safe wrapper so its historical top-level output configuration cannot
clobber committed files.
