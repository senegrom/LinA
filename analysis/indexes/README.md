# Linear A Corpus Indexes

Comprehensive search indexes over the 1721-inscription Linear A corpus
(`data/lineara.xyz/inscriptions.json`).

## Files

| File | Shape | Description |
|------|-------|-------------|
| `word_index.json` | word -> [[inscription_id, position], ...] | every transliterated word mapped to every place it appears |
| `sign_index.json` | sign -> [{inscription, word, position}, ...] | every sign (KU, RO, *301, RA2, ...). Sample contexts capped at 200 per sign |
| `bigram_index.json` | "w1\tw2" -> [inscription_ids] | every adjacent word-pair. Sample inscriptions capped at 50 per bigram |
| `inscription_index.json` | id -> full record | the structured record (site, support, scribe, context, words, transliteration, etc.) |
| `site_index.json` | site -> [inscription_ids] | inscriptions found at each site |
| `support_index.json` | support type -> [inscription_ids] | tablets, sealings, vases, etc. |
| `scribe_index.json` | scribe -> [inscription_ids] | inscriptions attributed to each scribal hand |
| `period_index.json` | period -> [inscription_ids] | LMIA, LMIB, MM, etc. |
| `logogram_index.json` | logogram -> [inscription_ids] | inscriptions with each commodity logogram (GRA, OLE, VIN, ...) |
| `site_commodity.json` | site -> {commodity: count} | site x commodity occurrence matrix |
| `words_by_freq.json` | [[word, freq], ...] | descending-frequency list |
| `signs_by_freq.json` | [[sign, freq], ...] | descending-frequency list |
| `bigrams_by_freq.json` | [["w1\tw2", freq], ...] | descending-frequency list |
| `stats.json` | dict | quick aggregate counts |

## How to use from Python

```python
from analysis.corpus_index import (
    load_indexes, find_word, find_sign, find_with_logogram, co_occurrences,
    inscriptions_at_site, inscriptions_by_scribe, inscriptions_in_period,
)

idx = load_indexes()

# all attestations of KU-RO ("total" tag)
print(find_word(idx, "KU-RO"))

# every context of sign *301
print(find_sign(idx, "*301")[:5])

# inscriptions mentioning olive oil
print(find_with_logogram(idx, "OLE")[:20])

# words that cluster around KU-RO
print(co_occurrences(idx, "KU-RO", top=20))
```

## Building / rebuilding

```bash
# inside the project venv (D:/PyEnv/312)
python analysis/corpus_index.py
```

This re-reads `data/lineara.xyz/inscriptions.json`, rewrites every JSON
file in this directory, refreshes `analysis/corpus_index_results.txt`,
and re-renders this README.

## CLI tool

A thin command-line wrapper is provided alongside:

```bash
python analysis/query_corpus.py word KU-RO
python analysis/query_corpus.py sign 301        # leading * implied
python analysis/query_corpus.py site Iouktas
python analysis/query_corpus.py logogram GRA
python analysis/query_corpus.py scribe "HT Scribe 1"
python analysis/query_corpus.py period LMIB
python analysis/query_corpus.py inscription HT1
python analysis/query_corpus.py contains DA-MA  # substring match
python analysis/query_corpus.py cooc KU-RO       # co-occurring words
python analysis/query_corpus.py bigram KU-RO     # words that follow / precede
python analysis/query_corpus.py stats            # corpus-wide counts
```
