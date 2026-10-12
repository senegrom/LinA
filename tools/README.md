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

## Image tools (third-party dependencies; outputs stay local)

- `signreader/` is a Linear A sign reader for photographs and drawings.
  - Pipeline: detect, classify, order into lines, rescore with a sign-bigram model, split words with a word-break model.
  - Needs PyTorch and torchvision (the `D:/PyEnv/torch` environment). The dataset builders need only PIL and numpy.
  - Held-out scores, the benchmark against BOTHROS and data licences are in `signreader/README.md`. Torch-free unit
    tests: `tests/test_signreader_layout.py`, `tests/test_signreader_pr14.py` and
    `tests/test_signreader_pr14_default.py`.
- `image_catalogue/` holds the polite, robots-aware collectors for the photographs and drawings the reader uses.
  - Sources: Wikimedia Commons, SigLA, linearb.xyz, among others.
  - Uses `requests` and writes one manifest row per file.

Both write only under the gitignored `data/intake/local/`, or under the directories named by `LINA_SIGNREADER_WORK` /
`LINA_IMAGE_CATALOGUE`. Images, drawings and model weights are never committed.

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
