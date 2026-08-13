# R654 consensus edition

The current complete readable consensus edition is:

[`CORPUS_TRANSLATION.md`](CORPUS_TRANSLATION.md)

The R654 generator no longer writes committed top-level files. Rebuild its
comparison and structured derivatives with:

```bash
python analysis/r654_consensus_translation_edition.py
```

Outputs are placed under ignored `artifacts/r654/`. See
[`docs/TRANSLATION_EDITIONS.md`](docs/TRANSLATION_EDITIONS.md) for the edition
map and frozen controls.
