# Translation editions

None of these translates word for word: Linear A is not deciphered. They say in
English what the numbers, the signs for goods and the place of a word in its text
allow. What holds today is told in [`../PAPER.md`](../PAPER.md).

- `../CORPUS_TRANSLATION_2026_09.md`: the reading edition (edition 5, last revised in
  December 2026), **the one to read**. Its text is still the uncorrected digital one,
  with notes. Where it differs from the corrected corpus (`../data/corpus_current/`),
  the corpus holds: HT 34 has KI-RO 37 in the edition and 30 in the corpus.
- `../CORPUS_TRANSLATION.md` (edition 4), `../CORPUS_TRANSLATION_SOURCE_TRUST.md`
  (edition 3) and `../CORPUS_TRANSLATION_R573.md` (edition 2): older states, of July
  and August 2026, on the uncorrected text, kept as records and as inputs of later
  rounds. Their prefaces state what has been withdrawn since: the headline
  "function recovered", 68.1% of the words with a role, 95.5% of everything written as
  formula, names and numbers, a ceiling of 84.5% for what can be known without new
  texts, KI-RO as proved by the sums, the names of gods as tested and failed, about
  16% for a language family. Editions 4 and 2 have no note of this at their head,
  because later rounds hold them by the hash of their bytes.
- `../data/interpretive/r653_interpretive_records.json`: a free English version (R653),
  used by R654. Apart from the words for totals, the signs for goods and a few names of
  places nothing in it is a reading.
- `artifacts/r684/`: the last of the "semantic frame" editions (R664 to R684), a trial
  of August 2026 on the uncorrected text. It is built locally and is not for reading.

R654's comparison, consensus and interpretive derivatives are rebuild-only:

```bash
python analysis/r654_consensus_translation_edition.py
```

They are written below ignored `artifacts/r654/`. The safe wrapper may not change
`CORPUS_TRANSLATION.md`, and the test suite verifies that; it also checks that the
generated browser has all eight sidecar payloads.

The original readable generator source is retained as
`../analysis/r654_consensus_translation_edition_source.txt`; it is loaded only
through the safe wrapper so its historical top-level output configuration cannot
clobber committed files.
