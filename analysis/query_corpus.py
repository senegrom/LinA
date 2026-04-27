"""
Command-line query tool for the Linear A corpus indexes built by
analysis/corpus_index.py.

Usage:
    python query_corpus.py <command> [args ...]

Commands:
    word     <word>           every (inscription, position) for a word
    contains <fragment>       every word containing a substring
    sign     <sign>           every context of a sign (e.g. KU, *301, 301, RA2)
    logogram <commodity>      inscriptions mentioning a commodity logogram
    site     <site>           inscriptions found at a site
    support  <type>           inscriptions on a support type
    scribe   <scribe>         inscriptions attributed to a scribe
    period   <period>         inscriptions from a chronological period
    inscription <id>          full structured record for one inscription
    cooc     <word>           words co-occurring with `word`
    bigram   <word>           bigrams beginning or ending with `word`
    stats                     corpus-wide aggregate stats

Examples:
    python query_corpus.py word KU-RO
    python query_corpus.py sign 301
    python query_corpus.py site Iouktas
    python query_corpus.py logogram OLE
    python query_corpus.py inscription HT31
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Force UTF-8 stdout/stderr so Linear A glyphs and Greek diacritics print
# cleanly on Windows (default cp1252 cannot encode U+10000+).
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

# Allow `import corpus_index` from the same directory.
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from corpus_index import (  # noqa: E402
    load_indexes, find_word, find_word_substring, find_sign,
    find_with_logogram, co_occurrences,
    inscriptions_at_site, inscriptions_by_scribe, inscriptions_in_period,
    INDEX_DIR,
)


# ---------------------------------------------------------------------------
# Pretty-printing helpers
# ---------------------------------------------------------------------------

def _iter_lines(tokens):
    """Yield tokens for printing, replacing line-break with `/` and skipping
    blanks, but keeping the Linear A divider/scribe glyphs visible."""
    for t in tokens:
        if t is None or t == "":
            continue
        if t == "\n":
            yield "/"
        else:
            yield t

def _print_records(records, max_rows: int = 50) -> None:
    if not records:
        print("(no matches)")
        return
    for r in records[:max_rows]:
        print(f"  {r}")
    if len(records) > max_rows:
        print(f"  ... ({len(records) - max_rows} more, truncated)")


def _print_inscriptions(idx: dict, ids, max_rows: int = 30, snippet: bool = True):
    if not ids:
        print("(no matches)")
        return
    seen = set()
    rows = []
    for ins_id in ids:
        if ins_id in seen:
            continue
        seen.add(ins_id)
        rec = idx["inscription_index"].get(ins_id, {})
        line = (f"  {ins_id:<10} "
                f"{(rec.get('site') or '?'):<20} "
                f"{(rec.get('support') or '?'):<14} "
                f"{(rec.get('context') or '?'):<8} "
                f"{(rec.get('scribe') or ''):<14}")
        rows.append(line)
        if snippet:
            tw = rec.get("transliteratedWords", [])
            preview = " ".join(t for t in tw if t and t != "\n")[:120]
            rows.append(f"    -> {preview}")
    for r in rows[:max_rows * (2 if snippet else 1)]:
        print(r)
    if len(seen) > max_rows:
        print(f"  ... ({len(seen) - max_rows} more, truncated)")
    print(f"\n  Total inscriptions matched: {len(seen)}")


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------

def cmd_word(idx, word: str) -> None:
    hits = find_word(idx, word)
    print(f"Word: {word}")
    print(f"  Total attestations: {len(hits)}")
    if not hits:
        print("  (no exact matches; try `contains {word}`)".format(word=word))
        return
    seen_ins = set()
    for ins_id, pos in hits[:80]:
        seen_ins.add(ins_id)
        rec = idx["inscription_index"].get(ins_id, {})
        site = rec.get("site", "?")
        sup = rec.get("support", "?")
        per = rec.get("context", "?")
        print(f"  {ins_id:<10} pos={pos:<3} {site:<20} {sup:<12} {per}")
    print(f"  Distinct inscriptions: {len(seen_ins)}")


def cmd_contains(idx, frag: str) -> None:
    hits = find_word_substring(idx, frag)
    print(f"Fragment: {frag}")
    print(f"  Matching distinct words: {len(hits)}")
    rows = sorted(hits.items(), key=lambda kv: -len(kv[1]))
    for w, attest in rows[:60]:
        print(f"  {w:<28} {len(attest):>5}")
    if len(rows) > 60:
        print(f"  ... ({len(rows) - 60} more)")


def _normalise_sign(sign: str) -> str:
    """Accept '301', '*301', or 'KU' all the same."""
    s = sign.strip()
    if s.isdigit():
        return f"*{s}"
    return s


def cmd_sign(idx, sign: str) -> None:
    sign = _normalise_sign(sign)
    contexts = find_sign(idx, sign)
    print(f"Sign: {sign}")
    print(f"  Sample contexts indexed: {len(contexts)}")
    print(f"  (corpus frequency see signs_by_freq.json)")
    if not contexts:
        return
    seen_words = {}
    for ctx in contexts:
        w = ctx.get("word", "?")
        seen_words[w] = seen_words.get(w, 0) + 1
    ranked = sorted(seen_words.items(), key=lambda kv: -kv[1])
    print(f"  Distinct words containing this sign: {len(ranked)}")
    for w, c in ranked[:40]:
        print(f"    {w:<28} x{c}")
    if len(ranked) > 40:
        print(f"    ... ({len(ranked) - 40} more)")


def cmd_logogram(idx, commodity: str) -> None:
    commodity = commodity.upper().strip()
    ids = find_with_logogram(idx, commodity)
    print(f"Logogram: {commodity}")
    print(f"  Inscriptions mentioning it: {len(ids)} (with multiplicity)")
    _print_inscriptions(idx, ids, max_rows=40, snippet=False)


def cmd_site(idx, site: str) -> None:
    # case-insensitive prefix match for convenience
    matches = [s for s in idx["site_index"]
               if s.lower() == site.lower()
               or s.lower().startswith(site.lower())]
    if not matches:
        print(f"Site '{site}' not found. Known sites:")
        for s in sorted(idx["site_index"]):
            print(f"  - {s}")
        return
    for s in matches:
        ids = inscriptions_at_site(idx, s)
        print(f"Site: {s}  ({len(ids)} inscriptions)")
        _print_inscriptions(idx, ids, max_rows=40, snippet=False)
        print()


def cmd_support(idx, support: str) -> None:
    matches = [s for s in idx["support_index"]
               if s.lower() == support.lower()
               or s.lower().startswith(support.lower())]
    if not matches:
        print(f"Support '{support}' not found. Known supports:")
        for s in sorted(idx["support_index"]):
            print(f"  - {s}")
        return
    for s in matches:
        ids = idx["support_index"][s]
        print(f"Support: {s}  ({len(ids)} inscriptions)")
        _print_inscriptions(idx, ids, max_rows=40, snippet=False)
        print()


def cmd_scribe(idx, scribe: str) -> None:
    matches = [s for s in idx["scribe_index"]
               if s.lower() == scribe.lower()
               or scribe.lower() in s.lower()]
    if not matches:
        print(f"Scribe '{scribe}' not found. Top 30 known scribes:")
        for s in sorted(idx["scribe_index"]):
            print(f"  - {s}")
        return
    for s in matches:
        ids = inscriptions_by_scribe(idx, s)
        print(f"Scribe: {s}  ({len(ids)} inscriptions)")
        _print_inscriptions(idx, ids, max_rows=40, snippet=False)
        print()


def cmd_period(idx, period: str) -> None:
    matches = [p for p in idx["period_index"]
               if p.lower() == period.lower()
               or p.lower().startswith(period.lower())]
    if not matches:
        print(f"Period '{period}' not found. Known periods:")
        for p in sorted(idx["period_index"]):
            print(f"  - {p}")
        return
    for p in matches:
        ids = inscriptions_in_period(idx, p)
        print(f"Period: {p}  ({len(ids)} inscriptions)")
        _print_inscriptions(idx, ids, max_rows=30, snippet=False)
        print()


def cmd_inscription(idx, ins_id: str) -> None:
    rec = idx["inscription_index"].get(ins_id)
    if not rec:
        # tolerant fallback
        candidates = [k for k in idx["inscription_index"]
                      if k.lower() == ins_id.lower()]
        if candidates:
            rec = idx["inscription_index"][candidates[0]]
            ins_id = candidates[0]
        else:
            print(f"Inscription '{ins_id}' not found.")
            return
    print(f"Inscription: {ins_id}")
    print(f"  Site:       {rec.get('site', '?')}")
    print(f"  Support:    {rec.get('support', '?')}")
    print(f"  Period:     {rec.get('context', '?')}")
    print(f"  Scribe:     {rec.get('scribe', '')}")
    print(f"  Findspot:   {rec.get('findspot', '')}")
    print(f"  Tokens:     {rec.get('n_tokens', 0)} ({rec.get('n_content_tokens', 0)} content)")
    print(f"\n  Transliteration:")
    print("    " + " ".join(_iter_lines(rec.get("transliteratedWords", []))))
    print(f"\n  Translation:")
    print("    " + " ".join(_iter_lines(rec.get("translatedWords", []))))


def cmd_cooc(idx, word: str) -> None:
    rows = co_occurrences(idx, word, top=40)
    print(f"Co-occurrences with: {word}")
    if not rows:
        print("  (no co-occurrences; word may not be attested)")
        return
    for w, c in rows:
        print(f"  {w:<28} x{c}")


def cmd_bigram(idx, word: str) -> None:
    befores, afters = [], []
    for (a, b), ids in idx["bigram_index"].items():
        if b == word:
            befores.append((a, len(ids)))
        if a == word:
            afters.append((b, len(ids)))
    befores.sort(key=lambda x: -x[1])
    afters.sort(key=lambda x: -x[1])
    print(f"Bigrams involving: {word}")
    print(f"  -> followed by ({len(afters)} distinct):")
    for w, c in afters[:25]:
        print(f"      {word} -> {w:<22} x{c}")
    print(f"  -> preceded by ({len(befores)} distinct):")
    for w, c in befores[:25]:
        print(f"      {w:<22} -> {word}  x{c}")


def cmd_stats(idx) -> None:
    s = idx["stats"]
    print("Corpus stats")
    for k in (
        "n_inscriptions", "n_unique_words", "n_unique_signs",
        "n_unique_bigrams", "n_sites", "n_supports",
        "n_scribes", "n_periods",
        "total_word_tokens", "total_sign_tokens",
    ):
        print(f"  {k:<22} {s.get(k)}")


# ---------------------------------------------------------------------------
# Dispatch
# ---------------------------------------------------------------------------

COMMANDS = {
    "word": (cmd_word, 1),
    "contains": (cmd_contains, 1),
    "sign": (cmd_sign, 1),
    "logogram": (cmd_logogram, 1),
    "site": (cmd_site, 1),
    "support": (cmd_support, 1),
    "scribe": (cmd_scribe, 1),
    "period": (cmd_period, 1),
    "inscription": (cmd_inscription, 1),
    "cooc": (cmd_cooc, 1),
    "bigram": (cmd_bigram, 1),
    "stats": (cmd_stats, 0),
}


def usage(code: int = 0) -> None:
    print(__doc__.strip())
    sys.exit(code)


def main(argv: list[str]) -> None:
    if len(argv) < 2:
        usage(0)

    cmd = argv[1].lower()
    if cmd in ("-h", "--help", "help"):
        usage(0)
    if cmd not in COMMANDS:
        print(f"Unknown command: {cmd}\n")
        usage(2)

    if not (INDEX_DIR / "stats.json").exists():
        print(f"No indexes found in {INDEX_DIR}.")
        print("Run `python analysis/corpus_index.py` first.")
        sys.exit(2)

    idx = load_indexes(INDEX_DIR)

    handler, n_args = COMMANDS[cmd]
    args = argv[2:]
    if len(args) < n_args:
        print(f"`{cmd}` needs {n_args} argument(s).")
        usage(2)

    handler(idx, *args[:n_args]) if n_args else handler(idx)


if __name__ == "__main__":
    main(sys.argv)
