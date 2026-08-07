# Start here: repository map and next research step

For the scientific result, [`STATE.md`](STATE.md) remains canonical. For the
publishable administrative argument, read
[`PAPER_admin_system.md`](PAPER_admin_system.md). This file is the operational
entry point for contributors and future analysis rounds.

## Current numbering

- **Scientific analysis ledger:** scripts and saved outputs through **r573**.
- **Project maintenance history:** subsequent git-log rounds through **616**
  audited prose, links, visualisations, and generated surfaces without adding
  new `analysis/rNNN_*.py` experiments.
- **Next scientific round:** **r617**. The gap is intentional. It prevents a new
  experiment from reusing numbers already present in project history.

Do not rename or reorganise the flat historical `analysis/` archive: filenames
are cited throughout the repository and function as stable research addresses.
New structure is additive.

## Operational reading order

1. [`docs/REPOSITORY_GUIDE.md`](docs/REPOSITORY_GUIDE.md) — sources of truth,
   directory responsibilities, and numbering rules.
2. [`analysis/README.md`](analysis/README.md) — how the historical experiment
   ledger is organised.
3. [`docs/CORPUS_PROVENANCE.md`](docs/CORPUS_PROVENANCE.md) — corpus scope,
   source granularity, and the authoritative-source crosswalk.
4. [`docs/DECIPHERMENT_ROADMAP.md`](docs/DECIPHERMENT_ROADMAP.md) — the proposed
   r617 data-intake and held-out prediction programme.
5. [`CONTRIBUTING.md`](CONTRIBUTING.md) — the evidence and reproducibility gates
   for any new claim.

## Maintenance commands

```bash
python tools/repo_audit.py
python -m unittest discover -s tests -v
```

When a new scholarly corpus snapshot is available:

```bash
python tools/corpus_delta.py \
  data/lineara.xyz/inscriptions.json \
  data/intake/candidate.json \
  --crosswalk data/provenance/rila_s1_crosswalk.tsv \
  --markdown reports/r617_corpus_delta.md \
  --json reports/r617_corpus_delta.json
```

The delta report identifies newly testable evidence. It does not itself promote
any token to READ or FUNCTION.
