# Start here: repository map and current research programme

For the scientific result, [`STATE.md`](STATE.md) remains canonical. For the
publishable administrative argument, read
[`PAPER_admin_system.md`](PAPER_admin_system.md). This file is the operational
entry point for maintained code and new analysis rounds.

## Current numbering

- **Scientific analysis ledger:** historical scripts through `r573`, followed by
  the new evidence-intake programme `r617`–`r621`.
- **Maintenance-only interval:** git-log rounds 574–616 changed documentation,
  generated surfaces, and audits without adding scientific scripts.
- The numbering gap is intentional; old scientific filenames remain stable
  citation addresses.

## Operational reading order

1. [`docs/REPOSITORY_GUIDE.md`](docs/REPOSITORY_GUIDE.md) — sources of truth,
   generated files, and correction rules.
2. [`analysis/README.md`](analysis/README.md) — the experiment ledger and current
   endpoint.
3. [`docs/CORPUS_PROVENANCE.md`](docs/CORPUS_PROVENANCE.md) — source granularity,
   RILA-S1 status, and identifier policy.
4. [`docs/DECIPHERMENT_ROADMAP.md`](docs/DECIPHERMENT_ROADMAP.md) — what
   `r617`–`r621` now implement and which evidence remains blocked.
5. [`CONTRIBUTING.md`](CONTRIBUTING.md) — evidence and reproducibility gates.

## Maintained commands

```bash
python -m unittest discover -s tests -v
python tools/repo_audit.py
python tools/build_corpus_exports.py
```

To refresh the public upstream comparison at the pinned source commit:

```bash
mkdir -p data/intake/upstream
curl -fL \
  https://raw.githubusercontent.com/mwenge/lineara.xyz/43fe7cf1abc8e6bb1ea3228c3a1bd5938709620a/LinearAInscriptions.js \
  -o data/intake/upstream/LinearAInscriptions.js
python tools/lineara_js_to_json.py \
  data/intake/upstream/LinearAInscriptions.js \
  --map inscriptions \
  --output data/intake/upstream/inscriptions.json
python analysis/r617_external_corpus_reconciliation.py
python analysis/r618_knzg58_fraction_constraints.py
python analysis/r619_knzg57_iconographic_transfer.py
python analysis/r620_allograph_layer.py
python analysis/r621_recurrence_unlock.py
```

The GitHub Actions workflow `.github/workflows/research-rounds.yml` performs the
same pinned run and commits deterministic outputs directly to `master` with a
loop-suppression marker.

A frequency increase or iconographic resemblance is an invitation to run a
registered test. It is not, by itself, a new READ or FUNCTION assignment.
