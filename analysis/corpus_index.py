"""
Comprehensive Linear A corpus indexer.

Builds a fast searchable index over the entire 1721-inscription corpus:

  * word_index.json          word  -> [(inscription_id, position), ...]
  * sign_index.json          sign  -> [contexts]
  * bigram_index.json        (w1, w2)  -> [inscription_ids]
  * inscription_index.json   id    -> full structured record
  * site_index.json          site  -> [inscription_ids]
  * support_index.json       support type -> [inscription_ids]
  * scribe_index.json        scribe -> [inscription_ids]
  * period_index.json        chronological context -> [inscription_ids]

Plus a handful of derived/reverse maps:

  * logogram_index.json      commodity logogram -> [inscription_ids]
  * stats.json               machine-readable corpus statistics
  * words_by_freq.json       sorted descending list (word, freq)
  * signs_by_freq.json       sorted descending list (sign, freq)
  * site_commodity.json      site x commodity occurrence matrix

Also writes corpus_index_results.txt with a comprehensive stats report,
and a README.md inside the indexes directory documenting usage.

Source: data/lineara.xyz/inscriptions.json  (1721 inscriptions).
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
ANALYSIS_DIR = ROOT / "analysis"
INDEX_DIR = ANALYSIS_DIR / "indexes"
RESULTS_FILE = ANALYSIS_DIR / "corpus_index_results.txt"
README_FILE = INDEX_DIR / "README.md"

# ---------------------------------------------------------------------------
# Token classification helpers
# ---------------------------------------------------------------------------

# Standard commodity / item logograms attested in Linear A.
LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP",
    "BOS", "SUS", "TELA", "HIDE", "AROM", "GAL", "LANA", "VAS",
    "FIC", "AES", "AUR", "ARG", "COR", "HORD", "LUNA", "SOL", "EQU",
    "FIG",
}

# Separator / structural marks that should be skipped as content tokens.
# Using explicit \U escapes here because some editors mangle astral-plane
# characters when round-tripping through surrogate pairs.
SEPARATORS = {
    "\n",
    "—",        # em-dash
    "–",        # en-dash
    "\U00010101",    # Linear A word-divider
    "\U0001076B",    # Linear A scribe-mark
}

# Damage / conventional markers used in transliterations.
DAMAGE_TOKENS = {"...", "[", "]"}

# Standard fraction characters that may show up alongside numbers.
FRACTION_CHARS = set(
    "¹²³⁰ⁱ⁴⁵⁶⁷⁸⁹"
    "₀₁₂₃₄₅₆₇₈₉"
    "⁄/"
)


def is_separator(tok: str) -> bool:
    return tok in SEPARATORS or not tok or tok.strip() == ""


def is_number(tok: str) -> bool:
    s = tok.strip()
    if not s:
        return False
    if re.match(r"^\d+$", s):
        return True
    # Mixed integer + fraction (e.g. "5 ³⁄₄")
    if any(c in FRACTION_CHARS for c in s) and any(c.isdigit() for c in s):
        return True
    if re.match(r"^[¹²³⁰-₟⁄/\s.,]+$", s):
        return True
    if s.startswith("≈"):  # approximate marker
        return True
    return False


def is_logogram_token(tok: str) -> bool:
    """A token whose primary role is a logogram (or contains one)."""
    s = tok.strip()
    if not s:
        return False
    if re.match(r"^\*\d+$", s):  # bare *301, *188 etc.
        return True
    if "+" in s:  # ligatures like OLE+U
        return True
    if s in LOGOGRAMS:
        return True
    # ligature spelt with hyphen
    parts = re.split(r"[+\-]", s)
    if any(p.strip() in LOGOGRAMS for p in parts):
        return True
    return False


def split_signs(tok: str) -> list[str]:
    """Split a transliterated word into its constituent signs.

    Signs are separated by `-`. Ligatures use `+`. We keep the bare sign
    label (KU, RO, *301, RA2, ...).
    """
    if not tok:
        return []
    # split on hyphen
    parts = re.split(r"[-]", tok)
    out: list[str] = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        # subscript digit -> ASCII digit
        p = (p
             .replace("₀", "0").replace("₁", "1")
             .replace("₂", "2").replace("₃", "3")
             .replace("₄", "4").replace("₅", "5")
             .replace("₆", "6").replace("₇", "7")
             .replace("₈", "8").replace("₉", "9"))
        out.append(p)
    return out


# ---------------------------------------------------------------------------
# Load / parse
# ---------------------------------------------------------------------------

def load_corpus() -> dict:
    with CORPUS.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def serialise_for_json(obj):
    """Coerce a tuple-keyed dict or set into JSON-friendly form."""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if isinstance(k, tuple):
                k = " ".join(k)
            out[k] = serialise_for_json(v)
        return out
    if isinstance(obj, (set, frozenset)):
        return sorted(obj)
    if isinstance(obj, list):
        return [serialise_for_json(x) for x in obj]
    return obj


# ---------------------------------------------------------------------------
# Index builders
# ---------------------------------------------------------------------------

def build_indexes(data: dict) -> dict:
    """Walk every inscription once and accumulate every index in lockstep."""
    word_index: dict[str, list[list]] = defaultdict(list)
    sign_index: dict[str, list[dict]] = defaultdict(list)
    bigram_index: dict[tuple[str, str], list[str]] = defaultdict(list)
    inscription_index: dict[str, dict] = {}
    site_index: dict[str, list[str]] = defaultdict(list)
    support_index: dict[str, list[str]] = defaultdict(list)
    scribe_index: dict[str, list[str]] = defaultdict(list)
    period_index: dict[str, list[str]] = defaultdict(list)
    logogram_index: dict[str, list[str]] = defaultdict(list)

    word_freq: Counter = Counter()
    sign_freq: Counter = Counter()
    bigram_freq: Counter = Counter()
    site_commodity: dict[str, Counter] = defaultdict(Counter)
    inscription_lengths: dict[str, int] = {}

    for ins_id, insc in data.items():
        translit = insc.get("transliteratedWords") or []
        words_only = [w for w in translit if not is_separator(w)]

        # ----- inscription record (richest single source of truth) -----
        record = {
            "id": ins_id,
            "name": insc.get("name", ins_id),
            "site": insc.get("site") or "Unknown",
            "support": insc.get("support") or "Unknown",
            "scribe": insc.get("scribe") or "",
            "context": insc.get("context") or "Unknown",
            "findspot": insc.get("findspot") or "",
            "transcription": insc.get("transcription", ""),
            "transliteratedWords": translit,
            "translatedWords": insc.get("translatedWords", []),
            "words_native": insc.get("words", []),
            "n_tokens": len(translit),
            "n_content_tokens": len(words_only),
        }
        inscription_index[ins_id] = record
        inscription_lengths[ins_id] = len(words_only)

        # ----- site / support / scribe / period -----
        site_index[record["site"]].append(ins_id)
        support_index[record["support"]].append(ins_id)
        if record["scribe"]:
            scribe_index[record["scribe"]].append(ins_id)
        period_index[record["context"]].append(ins_id)

        # ----- word / sign / bigram / logogram -----
        prev_word = None
        for pos, tok in enumerate(translit):
            if is_separator(tok):
                prev_word = None  # break bigram chains across line/word marks
                continue

            word_index[tok].append([ins_id, pos])
            word_freq[tok] += 1

            # signs inside this token
            for sign in split_signs(tok):
                sign_freq[sign] += 1
                # only keep up to ~12 sample contexts per sign to limit size
                if len(sign_index[sign]) < 200:
                    sign_index[sign].append({
                        "inscription": ins_id,
                        "word": tok,
                        "position": pos,
                    })

            # commodity / logogram bookkeeping
            if is_logogram_token(tok):
                # find which logogram it is
                base = tok
                # strip any leading numeric/operator
                m = re.search(r"([A-Z]{2,5})", tok)
                if m:
                    base = m.group(1)
                if base in LOGOGRAMS or base == tok:
                    logogram_index[base].append(ins_id)
                    site_commodity[record["site"]][base] += 1

            # adjacent-pair bigram (only when both content tokens)
            if prev_word is not None:
                key = (prev_word, tok)
                bigram_freq[key] += 1
                # only keep first 50 inscription occurrences per bigram
                if len(bigram_index[key]) < 50:
                    bigram_index[key].append(ins_id)
            prev_word = tok

    return {
        "word_index": word_index,
        "sign_index": sign_index,
        "bigram_index": bigram_index,
        "inscription_index": inscription_index,
        "site_index": site_index,
        "support_index": support_index,
        "scribe_index": scribe_index,
        "period_index": period_index,
        "logogram_index": logogram_index,
        "word_freq": word_freq,
        "sign_freq": sign_freq,
        "bigram_freq": bigram_freq,
        "site_commodity": site_commodity,
        "inscription_lengths": inscription_lengths,
    }


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

def write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)


def write_indexes(idx: dict) -> None:
    INDEX_DIR.mkdir(parents=True, exist_ok=True)

    # plain dict[str -> list]
    write_json(INDEX_DIR / "word_index.json", dict(idx["word_index"]))
    write_json(INDEX_DIR / "sign_index.json", dict(idx["sign_index"]))
    write_json(INDEX_DIR / "inscription_index.json",
               dict(idx["inscription_index"]))
    write_json(INDEX_DIR / "site_index.json", dict(idx["site_index"]))
    write_json(INDEX_DIR / "support_index.json", dict(idx["support_index"]))
    write_json(INDEX_DIR / "scribe_index.json", dict(idx["scribe_index"]))
    write_json(INDEX_DIR / "period_index.json", dict(idx["period_index"]))
    write_json(INDEX_DIR / "logogram_index.json", dict(idx["logogram_index"]))

    # tuple-keyed dicts -> "word1\tword2": [...]
    bigram_serial = {f"{a}\t{b}": v for (a, b), v in idx["bigram_index"].items()}
    write_json(INDEX_DIR / "bigram_index.json", bigram_serial)

    # ranked frequencies
    words_by_freq = idx["word_freq"].most_common()
    signs_by_freq = idx["sign_freq"].most_common()
    bigrams_by_freq = [(f"{a}\t{b}", c)
                       for (a, b), c in idx["bigram_freq"].most_common()]
    write_json(INDEX_DIR / "words_by_freq.json", words_by_freq)
    write_json(INDEX_DIR / "signs_by_freq.json", signs_by_freq)
    write_json(INDEX_DIR / "bigrams_by_freq.json", bigrams_by_freq)

    # site x commodity (Counter -> dict)
    site_commodity = {site: dict(c)
                      for site, c in idx["site_commodity"].items()}
    write_json(INDEX_DIR / "site_commodity.json", site_commodity)

    # cheap aggregate stats
    stats = {
        "n_inscriptions": len(idx["inscription_index"]),
        "n_unique_words": len(idx["word_freq"]),
        "n_unique_signs": len(idx["sign_freq"]),
        "n_unique_bigrams": len(idx["bigram_freq"]),
        "n_sites": len(idx["site_index"]),
        "n_supports": len(idx["support_index"]),
        "n_scribes": len(idx["scribe_index"]),
        "n_periods": len(idx["period_index"]),
        "total_word_tokens": sum(idx["word_freq"].values()),
        "total_sign_tokens": sum(idx["sign_freq"].values()),
    }
    write_json(INDEX_DIR / "stats.json", stats)


# ---------------------------------------------------------------------------
# Query helpers (also imported by query_corpus.py via load_indexes())
# ---------------------------------------------------------------------------

def load_indexes(index_dir: Path = INDEX_DIR) -> dict:
    """Load every index from disk. Returns a dict for easy passing around."""
    out = {}
    for fname in [
        "word_index", "sign_index", "inscription_index",
        "site_index", "support_index", "scribe_index", "period_index",
        "logogram_index", "site_commodity", "stats",
        "words_by_freq", "signs_by_freq", "bigrams_by_freq",
    ]:
        path = index_dir / f"{fname}.json"
        with path.open("r", encoding="utf-8") as fh:
            out[fname] = json.load(fh)
    # bigram_index has tuple-keyed json; restore as dict[(w1,w2)]
    with (index_dir / "bigram_index.json").open("r", encoding="utf-8") as fh:
        raw = json.load(fh)
    out["bigram_index"] = {tuple(k.split("\t", 1)): v for k, v in raw.items()}
    return out


def find_word(idx: dict, word: str) -> list:
    """Every (inscription_id, position) where a word appears.

    Matching is exact on the transliterated form. Use `find_word_substring`
    if you want partial matches.
    """
    return idx["word_index"].get(word, [])


def find_word_substring(idx: dict, fragment: str) -> dict[str, list]:
    """Words containing `fragment` -> their attestation lists."""
    out: dict[str, list] = {}
    for w, hits in idx["word_index"].items():
        if fragment in w:
            out[w] = hits
    return out


def find_sign(idx: dict, sign: str) -> list:
    """Every context (inscription, word, position) of a given sign.

    Accepts forms like 'KU', '*301', 'RA2', etc.
    """
    return idx["sign_index"].get(sign, [])


def find_with_logogram(idx: dict, commodity: str) -> list[str]:
    """Inscriptions that mention a given commodity logogram (GRA, OLE, ...)."""
    return idx["logogram_index"].get(commodity, [])


def co_occurrences(idx: dict, word: str, top: int = 30) -> list[tuple[str, int]]:
    """Other content words appearing in the same inscriptions as `word`."""
    inscriptions_with = {hit[0] for hit in idx["word_index"].get(word, [])}
    counter: Counter = Counter()
    for ins_id in inscriptions_with:
        record = idx["inscription_index"].get(ins_id) or {}
        for tok in record.get("transliteratedWords", []):
            if is_separator(tok) or tok == word:
                continue
            counter[tok] += 1
    return counter.most_common(top)


def inscriptions_at_site(idx: dict, site: str) -> list[str]:
    return idx["site_index"].get(site, [])


def inscriptions_by_scribe(idx: dict, scribe: str) -> list[str]:
    return idx["scribe_index"].get(scribe, [])


def inscriptions_in_period(idx: dict, period: str) -> list[str]:
    return idx["period_index"].get(period, [])


# ---------------------------------------------------------------------------
# Stats report
# ---------------------------------------------------------------------------

def write_stats_report(idx: dict) -> None:
    out: list[str] = []
    A = out.append

    A("=" * 80)
    A("LINEAR A CORPUS - COMPREHENSIVE INDEX STATISTICS")
    A("=" * 80)

    n_ins = len(idx["inscription_index"])
    A(f"\nInscriptions:          {n_ins}")
    A(f"Unique words:          {len(idx['word_freq'])}")
    A(f"Unique signs:          {len(idx['sign_freq'])}")
    A(f"Unique bigrams:        {len(idx['bigram_freq'])}")
    A(f"Sites:                 {len(idx['site_index'])}")
    A(f"Support types:         {len(idx['support_index'])}")
    A(f"Scribes:               {len(idx['scribe_index'])}")
    A(f"Chrono. periods:       {len(idx['period_index'])}")
    A(f"Total word tokens:     {sum(idx['word_freq'].values())}")
    A(f"Total sign tokens:     {sum(idx['sign_freq'].values())}")

    # ---- top words ----
    A("\n" + "-" * 80)
    A("TOP 60 WORDS BY FREQUENCY")
    A("-" * 80)
    A(f"{'rank':>4}  {'word':<30}  {'count':>6}")
    for i, (w, c) in enumerate(idx["word_freq"].most_common(60), 1):
        A(f"{i:>4}  {w:<30}  {c:>6}")

    # ---- full word frequency dump (truncated to top 500 to keep file readable) ----
    A("\n" + "-" * 80)
    A("ALL WORDS BY FREQUENCY (top 500 shown; full list in words_by_freq.json)")
    A("-" * 80)
    for i, (w, c) in enumerate(idx["word_freq"].most_common(500), 1):
        if i % 4 == 1:
            line = []
        line.append(f"{w:<22}{c:>4}")
        if i % 4 == 0:
            A("  ".join(line))
    if i % 4 != 0:
        A("  ".join(line))

    # ---- top signs ----
    A("\n" + "-" * 80)
    A("ALL SIGNS BY FREQUENCY")
    A("-" * 80)
    A(f"{'rank':>4}  {'sign':<10}  {'count':>6}")
    for i, (s, c) in enumerate(idx["sign_freq"].most_common(), 1):
        A(f"{i:>4}  {s:<10}  {c:>6}")

    # ---- top bigrams ----
    A("\n" + "-" * 80)
    A("TOP 60 BIGRAMS BY FREQUENCY")
    A("-" * 80)
    A(f"{'rank':>4}  {'bigram':<40}  {'count':>6}")
    for i, ((w1, w2), c) in enumerate(idx["bigram_freq"].most_common(60), 1):
        bg = f"{w1} | {w2}"
        A(f"{i:>4}  {bg:<40}  {c:>6}")

    # ---- inscription length distribution ----
    A("\n" + "-" * 80)
    A("INSCRIPTION LENGTH DISTRIBUTION (content tokens)")
    A("-" * 80)
    lens = list(idx["inscription_lengths"].values())
    if lens:
        lens_sorted = sorted(lens)
        n = len(lens_sorted)
        mean = sum(lens) / n
        median = lens_sorted[n // 2]
        p10 = lens_sorted[max(0, n // 10)]
        p90 = lens_sorted[min(n - 1, (9 * n) // 10)]
        p99 = lens_sorted[min(n - 1, (99 * n) // 100)]
        A(f"  count          {n}")
        A(f"  min            {min(lens)}")
        A(f"  p10            {p10}")
        A(f"  median         {median}")
        A(f"  mean           {mean:.2f}")
        A(f"  p90            {p90}")
        A(f"  p99            {p99}")
        A(f"  max            {max(lens)}")

        # histogram in fixed buckets
        buckets = [0, 1, 2, 3, 5, 10, 20, 50, 100, 10**9]
        labels = ["0", "1", "2", "3-4", "5-9", "10-19", "20-49", "50-99", "100+"]
        counts = [0] * (len(buckets) - 1)
        for x in lens:
            for i in range(len(buckets) - 1):
                if buckets[i] <= x < buckets[i + 1]:
                    counts[i] += 1
                    break
        A("\n  Histogram:")
        max_count = max(counts) if counts else 1
        for lab, c in zip(labels, counts):
            bar = "#" * int(40 * c / max_count) if max_count else ""
            A(f"    {lab:<8} {c:>6}  {bar}")

    # ---- site distribution ----
    A("\n" + "-" * 80)
    A("SITE DISTRIBUTION")
    A("-" * 80)
    site_counts = sorted(((s, len(v)) for s, v in idx["site_index"].items()),
                         key=lambda x: -x[1])
    for s, c in site_counts:
        A(f"  {s:<35} {c:>5}")

    # ---- support distribution ----
    A("\n" + "-" * 80)
    A("SUPPORT TYPE DISTRIBUTION")
    A("-" * 80)
    sup_counts = sorted(((s, len(v)) for s, v in idx["support_index"].items()),
                        key=lambda x: -x[1])
    for s, c in sup_counts:
        A(f"  {s:<35} {c:>5}")

    # ---- period distribution ----
    A("\n" + "-" * 80)
    A("CHRONOLOGICAL PERIOD DISTRIBUTION")
    A("-" * 80)
    p_counts = sorted(((p, len(v)) for p, v in idx["period_index"].items()),
                      key=lambda x: -x[1])
    for p, c in p_counts:
        A(f"  {p:<35} {c:>5}")

    # ---- top scribes ----
    A("\n" + "-" * 80)
    A("SCRIBES (top 30)")
    A("-" * 80)
    sc_counts = sorted(((s, len(v)) for s, v in idx["scribe_index"].items()),
                       key=lambda x: -x[1])[:30]
    for s, c in sc_counts:
        A(f"  {s:<35} {c:>5}")

    # ---- site x commodity ----
    A("\n" + "-" * 80)
    A("SITE x COMMODITY MATRIX (counts)")
    A("-" * 80)
    all_commodities = sorted({c
                              for cnts in idx["site_commodity"].values()
                              for c in cnts})
    sites = [s for s, _ in site_counts]
    if all_commodities and sites:
        header = "  site\\commodity   " + " ".join(f"{c:>6}" for c in all_commodities)
        A(header)
        for site in sites:
            cnts = idx["site_commodity"].get(site, {})
            row = " ".join(f"{cnts.get(c, 0):>6}" for c in all_commodities)
            A(f"  {site:<18} {row}")

    # ---- logograms ----
    A("\n" + "-" * 80)
    A("LOGOGRAM ATTESTATION COUNTS")
    A("-" * 80)
    log_counts = sorted(((l, len(set(ids))) for l, ids in idx["logogram_index"].items()),
                       key=lambda x: -x[1])
    for l, c in log_counts:
        A(f"  {l:<10} {c:>5}")

    A("\n" + "=" * 80)
    A("Indexes written to:  " + str(INDEX_DIR))
    A("=" * 80)

    RESULTS_FILE.write_text("\n".join(out), encoding="utf-8")


# ---------------------------------------------------------------------------
# README
# ---------------------------------------------------------------------------

README_TEMPLATE = """# Linear A Corpus Indexes

Comprehensive search indexes over the 1721-inscription Linear A corpus
(`data/lineara.xyz/inscriptions.json`).

## Files

| File | Shape | Description |
|------|-------|-------------|
| `word_index.json` | word -> [[inscription_id, position], ...] | every transliterated word mapped to every place it appears |
| `sign_index.json` | sign -> [{inscription, word, position}, ...] | every sign (KU, RO, *301, RA2, ...). Sample contexts capped at 200 per sign |
| `bigram_index.json` | "w1\\tw2" -> [inscription_ids] | every adjacent word-pair. Sample inscriptions capped at 50 per bigram |
| `inscription_index.json` | id -> full record | the structured record (site, support, scribe, context, words, transliteration, etc.) |
| `site_index.json` | site -> [inscription_ids] | inscriptions found at each site |
| `support_index.json` | support type -> [inscription_ids] | tablets, sealings, vases, etc. |
| `scribe_index.json` | scribe -> [inscription_ids] | inscriptions attributed to each scribal hand |
| `period_index.json` | period -> [inscription_ids] | LMIA, LMIB, MM, etc. |
| `logogram_index.json` | logogram -> [inscription_ids] | inscriptions with each commodity logogram (GRA, OLE, VIN, ...) |
| `site_commodity.json` | site -> {commodity: count} | site x commodity occurrence matrix |
| `words_by_freq.json` | [[word, freq], ...] | descending-frequency list |
| `signs_by_freq.json` | [[sign, freq], ...] | descending-frequency list |
| `bigrams_by_freq.json` | [["w1\\tw2", freq], ...] | descending-frequency list |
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
"""


def write_readme() -> None:
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    README_FILE.write_text(README_TEMPLATE, encoding="utf-8")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    print(f"Loading corpus from {CORPUS} ...")
    data = load_corpus()
    print(f"  {len(data)} inscriptions")

    print("Building indexes ...")
    idx = build_indexes(data)

    print(f"Writing indexes to {INDEX_DIR} ...")
    write_indexes(idx)

    print(f"Writing stats report to {RESULTS_FILE} ...")
    write_stats_report(idx)

    print(f"Writing README to {README_FILE} ...")
    write_readme()

    print("\nSummary:")
    print(f"  inscriptions       {len(idx['inscription_index'])}")
    print(f"  unique words       {len(idx['word_freq'])}")
    print(f"  unique signs       {len(idx['sign_freq'])}")
    print(f"  unique bigrams     {len(idx['bigram_freq'])}")
    print(f"  sites              {len(idx['site_index'])}")
    print(f"  scribes            {len(idx['scribe_index'])}")
    print(f"  support types      {len(idx['support_index'])}")
    print(f"  periods            {len(idx['period_index'])}")
    print("\nDone.")


if __name__ == "__main__":
    main()
