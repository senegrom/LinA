# Start here: repository map and current research programme

For the scientific result, [`STATE.md`](STATE.md) remains canonical. For the
publishable administrative argument, read
[`PAPER_admin_system.md`](PAPER_admin_system.md). This file is the operational
entry point for maintained code and new analysis rounds.

## Current numbering

- **Scientific analysis ledger:** historical scripts through `r573`, followed by
  the external-evidence programme `r617`–`r630`.
- **Maintenance-only interval:** git-log rounds 574–616 changed documentation,
  generated surfaces, and audits without adding scientific scripts.
- The numbering gap is intentional; old scientific filenames remain stable
  citation addresses.

## Current r617–r630 outcome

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
- `r623`/`r624`: literature audit (Davis 2026) — formula architecture replicates
  at class level; every specific lexical/syntactic reading fails its null;
  terminal `-JE` emerges as a positional candidate (results committed; the
  original scripts were not recovered from the stalled CI batch).
- `r625`–`r628`: `-JE` survives source/site/genre robustness screens as a
  robust unnamed relational-ending *candidate*; paradigm-network, uncertainty,
  held-out-productivity, and formula-gap gates are all negative — no promotion.
- `r629`: the three r563 predictions triggered by the r617 corrections are
  scored with their registered instruments — P12 SUPPORT (closure 61.5% →
  65.4% on the corrected candidate, inside the registered band), P34 SUPPORT
  (all six corrections upward; archive order stable), P33 UNDERPOWERED (no
  joins); forward prediction P36 registered in
  `reports/r629/registered_predictions.json`. The committed baseline stays
  frozen pending edition-page adjudication.
- `r630`: the independent GORILA-errata layer edition-anchors HT119's
  corrected 68 (the one P12 verdict flip); the other five corrections have no
  in-repo numeral surface. Pending errata are pre-declared with today's
  impact computation — including HT27a, whose GORILA value would move a
  residual *away* from closure — and P36's blind-scoring set excludes the
  known errata records (`reports/r630/p36_amendment.json`).

The core r573 coverage and affiliation statements are unchanged. Full outputs
are `analysis/r617_*_results.txt` through `analysis/r630_*_results.txt`, with
machine-readable companion files under `reports/` and `data/allographs/`.

## Operational reading order

1. [`docs/REPOSITORY_GUIDE.md`](docs/REPOSITORY_GUIDE.md) — sources of truth,
   generated files, and correction rules.
2. [`analysis/README.md`](analysis/README.md) — the experiment ledger and current
   endpoint.
3. [`docs/CORPUS_PROVENANCE.md`](docs/CORPUS_PROVENANCE.md) — source granularity,
   RILA-S1 status, and identifier policy.
4. [`docs/DECIPHERMENT_ROADMAP.md`](docs/DECIPHERMENT_ROADMAP.md) — what
   `r617`–`r630` implement and which evidence remains blocked.
5. [`CONTRIBUTING.md`](CONTRIBUTING.md) — evidence and reproducibility gates.

## Maintained commands

```bash
python -m unittest discover -s tests -v
python tools/repo_audit.py
python tools/build_corpus_exports.py
```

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
python analysis/r629_fch_correction_named_tests.py
python analysis/r630_independent_source_adjudication.py
```

`r629` and `r630` need only committed inputs (the frozen baseline,
`reports/r617_corpus_delta.json`, and `data/external/zolden/`), so they run
without the upstream download.

The explicit duplicate policy is intentional: the upstream JavaScript contains
two conflicting `KH101` entries. The parser's default remains fail-closed; the
pinned workflow reproduces JavaScript `Map` last-value semantics only while
writing hashes and differing fields to the audit report.

The GitHub Actions workflow `.github/workflows/research-rounds.yml` performs the
same pinned run and commits deterministic outputs directly to `master` with a
loop-suppression marker.

A frequency increase or iconographic resemblance is an invitation to run a
registered test. It is not, by itself, a new READ or FUNCTION assignment.
