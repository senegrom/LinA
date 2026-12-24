# Repository tools

Maintained tools use only Python's standard library and resolve paths relative
to the checkout.

## Structural and corpus tools

- `run_here.py` — runs a script or a test from a checkout at any place. The
  scripts up to r573 name their files by a folder on the author's disk; the
  runner reads them with the folder of this checkout in its place and changes
  no script. Started without it from a second checkout on the author's own
  computer, such a script reads the first checkout and writes into it. (The
  runner's own text names the later rounds that it does not help.)
- `repo_audit.py` — entry points, script/result pairing, duplicate round ids,
  Markdown links, and machine-specific paths.
- `corpus_delta.py` — exact JSON/TSV corpus comparison, changed records and
  metadata, new sites/supports, and recurrence-threshold crossings. It never
  fuzzy-matches identifiers or infers meanings.
- `lineara_js_to_json.py` — safely extracts a named `new Map([...])` from the
  public lineara.xyz JavaScript without executing JavaScript.
- `build_corpus_exports.py` — repo-relative replacement for the deleted
  workstation-specific export scripts; regenerates the compact TSV and merged
  JSON views from the text before our corrections. For a table of the corrected
  texts give it `--inscriptions data/corpus_current/linear_a_current.json`, and
  with `--tsv` and `--merged` two files of your own.

```bash
python tools/run_here.py analysis/r527_arithmetic_error_typology.py
python tools/run_here.py -m unittest tests.test_r724_theonym_positive_control
python tools/repo_audit.py
python tools/repo_audit.py --strict
python tools/build_corpus_exports.py
```

## Image tools (third-party dependencies; outputs stay local)

- `signreader/` is a Linear A sign reader for photographs and drawings.
  - Pipeline: detect, classify, order into lines, rescore with a sign-bigram model, split words with a word-break model.
  - Needs PyTorch and torchvision (a separate torch environment). The dataset builders need only PIL and numpy.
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
```

The pinned upstream file has two conflicting `KH101` entries, and the converter
rejects duplicate keys by default. `--duplicate-policy last` keeps the last
entry, as a JavaScript `Map` does, and the report records the hashes of both
entries and the fields that differ.

No workflow runs this sequence any more. The GitHub Actions research workflow
that ran `r617`–`r621` and committed their outputs to `master`
(`.github/workflows/research-rounds.yml`) was removed in a1661ca (2026-08-13).
Run the sequence locally, review the changes, and commit accepted outputs by
hand; the full command list is in `START_HERE.md` ("Maintained commands"). The
only workflow left, `repo-audit.yml`, makes the numbers of `PAPER.md` again and
compares them with the committed ones, runs the unit tests, and runs the
structural audit with its check of the links.
