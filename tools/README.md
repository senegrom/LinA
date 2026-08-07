# Repository tools

Maintained tools use only Python's standard library and resolve paths relative
to the checkout.

## Structural and corpus tools

- `repo_audit.py` — entry points, script/result pairing, duplicate round ids,
  Markdown links, and machine-specific paths.
- `corpus_delta.py` — exact JSON/TSV corpus comparison, changed records and
  metadata, new sites/supports, and recurrence-threshold crossings. It never
  fuzzy-matches identifiers or infers meanings.
- `lineara_js_to_json.py` — safely extracts a named `new Map([...])` from the
  public lineara.xyz JavaScript without executing JavaScript.
- `build_corpus_exports.py` — repo-relative replacement for the deleted
  workstation-specific export scripts; regenerates the compact TSV and merged
  JSON views.

```bash
python tools/repo_audit.py
python tools/repo_audit.py --strict
python tools/build_corpus_exports.py
```

## Public-upstream research refresh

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
```

The GitHub Actions research workflow runs the full `r617`–`r621` sequence and
commits deterministic outputs to `master`.
