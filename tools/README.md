# Repository tools

All maintained tools are standard-library Python and resolve paths relative to
the checkout.

## `repo_audit.py`

Checks canonical entry points, analysis script/result pairing, duplicate round
ids, local Markdown links, and machine-specific paths.

```bash
python tools/repo_audit.py
python tools/repo_audit.py --json reports/repo_audit.json
python tools/repo_audit.py --strict
```

Absolute paths inside the frozen historical `analysis/` ledger are aggregated
as a non-failing legacy note. New maintained code is warned line by line.

## `corpus_delta.py`

Compares JSON or TSV corpus snapshots and reports:

- added, removed, and matched records;
- changed transliterations and metadata;
- new sites and support types; and
- lexical types crossing recurrence thresholds.

```bash
python tools/corpus_delta.py BASELINE.json CANDIDATE.tsv \
  --crosswalk data/provenance/rila_s1_crosswalk.tsv \
  --markdown reports/r617_corpus_delta.md \
  --json reports/r617_corpus_delta.json
```

The tool deliberately performs no fuzzy identifier matching and no semantic
inference. Ambiguous identifiers must be resolved in the crosswalk.
