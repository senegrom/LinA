# Corpus translation comparison

> **An older tool (August 2026), made from the uncorrected text. The English of its third column is free: apart from the words for totals, the signs for goods and, with doubt, a few names of places nothing in it is a reading. The newest reading edition is [`CORPUS_TRANSLATION_2026_09.md`](CORPUS_TRANSLATION_2026_09.md); what holds today is told in [`PAPER.md`](PAPER.md).**

The three-column R573 / consensus / interpretive browser is a deterministic
rebuild product rather than a committed shell with missing sidecars.

```bash
python analysis/r654_consensus_translation_edition.py
```

Open `artifacts/r654/CORPUS_TRANSLATION_COMPARISON.html` after generation. The
safe wrapper writes the HTML and all eight payload files into the same ignored
artifact tree and leaves `CORPUS_TRANSLATION.md` untouched.

See [`docs/TRANSLATION_EDITIONS.md`](docs/TRANSLATION_EDITIONS.md).
