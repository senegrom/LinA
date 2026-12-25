"""
R764 -- A NEW, DATED VERSION OF THE CORPUS: 25 DECEMBER 2026
============================================================

Why. In R762 a book (B. Montecchi, Contare a Haghia Triada, Rome 2019) was held against the corpus. In 24 rows of its
register (class A) the printed edition and the book agree against our record or our count. They are corrected here, in a
version of its own beside data/corpus_current, which stays as it is, byte for byte, because registered tests were made
on it.

Each place was looked at on the printed page before it was changed. What was found stands in the change log,
data/corpus_2026_12_25/changelog.tsv; it is written by hand and is the only source of the changes. This program reads
nothing else but the old version and makes the new one from the two:

1. old_version(): the old file, held to its hash (sha256 of the text with line ends LF).
2. change_log(): the rows. `fields`, `before` and `after` hold as many parts, set apart by '; ', in the same order. A
   list of tokens is written with ' | ' between them and '/' for the end of a line, a string with '/' for the end of a
   line. `locus` names the tokens by their numbers in the old version, from 0, line ends included. A row without fields
   is a remark on an object and changes nothing.
3. corrected(): the changes of one record, from its last token to its first, so that the numbers hold. Each asserts what
   it replaces. The record gets the field corrected_2026_12_25, the numbers of its rows.
4. checked(): all other records and all other fields are untouched, the records stand in the same order, the three lists
   have one entry for each token, with dividers and line ends at the same places, and where the field parsedInscription
   was the glyph tokens put together it is so again.

Nothing here is a test, and no reading is ours: each stands in the edition and in the book.

Usage: r764_corpus_2026_12_25.py     (standard library, a few seconds)
"""
from __future__ import annotations

import copy
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = "data/corpus_current/linear_a_current.json"
OLD_SHA256 = "67fd117cac23382e04a9eeb3ae0105598a2d462c541c3cf32c729d037d388d17"
FOLDER = "data/corpus_2026_12_25"
LOG, NEW = f"{FOLDER}/changelog.tsv", f"{FOLDER}/linear_a_2026_12_25.json"
OUT_JSON = "reports/r764/corpus_2026_12_25.json"
OUT_RESULTS = "analysis/r764_corpus_2026_12_25_results.txt"
MARK = "corrected_2026_12_25"
COLUMNS = ["no", "record", "locus", "fields", "before", "after", "printed_source", "also", "note"]
LISTS = ("transliteratedWords", "words", "translatedWords")
STRINGS = ("parsedInscription", "transcription")
PLAIN = ("context",)                                                                 # fields that hold one value
EMPTY = "(empty)"
DIVIDER, LOST = "\U00010101", "\U0001076b"


def text_of(rel: str) -> str:
    return (ROOT / rel).read_bytes().replace(b"\r\n", b"\n").decode("utf-8")


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def stop(what: str) -> None:
    raise SystemExit(f"R764: {what}")


def as_json(corpus: dict) -> str:
    """The form of the old file: one value to a line, no indent, the signs themselves, a line end at the close."""
    return json.dumps(corpus, ensure_ascii=False, indent=0) + "\n"


def old_version() -> dict:
    text = text_of(OLD)
    if sha256(text) != OLD_SHA256:
        stop(f"{OLD} is not the version that the changes were made for")
    old = json.loads(text)
    if as_json(old) != text:
        stop("the old file cannot be written again byte for byte")
    return old


def change_log(text: str) -> list:
    rows = list(csv.DictReader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE))
    if not rows or list(rows[0]) != COLUMNS or any(None in r.values() or None in r for r in rows):
        stop("the change log has other columns")
    if [r["no"] for r in rows] != [str(n) for n in range(1, len(rows) + 1)]:
        stop("the rows of the change log are not numbered from 1")
    return rows


def value(cell: str, field: str):
    """A part of the cell `before` or `after` as the record holds it."""
    if field in LISTS:
        return ["\n" if t == "/" else t for t in cell.split(" | ")]
    return cell.replace("/", "\n") if field in STRINGS else "" if cell == EMPTY else cell


def changes(row: dict) -> list:
    """(field, before, after) for each field that the row changes; none for a remark."""
    if row["fields"] == "(none)":
        return []
    fields, before, after = (row[k].split("; ") for k in ("fields", "before", "after"))
    if not len(fields) == len(before) == len(after) or not set(fields) <= {*LISTS, *STRINGS, *PLAIN}:
        stop(f"row {row['no']} of the change log cannot be read")
    return [(f, value(a, f), value(b, f)) for f, a, b in zip(fields, before, after)]


def first_token(row: dict) -> int:
    found = re.search(r"\(tokens? (\d+)(?:-(\d+))?\)$", row["locus"])
    return int(found[1]) if found else -1


def corrected(record: dict, rows: list) -> dict:
    """The record with the changes of its rows."""
    new = copy.deepcopy(record)
    for row in sorted(rows, key=first_token, reverse=True):
        at = first_token(row)
        for field, before, after in changes(row):
            if field in LISTS:
                if at < 0 or new[field][at:at + len(before)] != before:
                    stop(f"row {row['no']}: {row['record']} does not have {before} at token {at} of {field}")
                new[field][at:at + len(before)] = after
            elif field in STRINGS:
                if new[field].count(before) != 1:
                    stop(f"row {row['no']}: {row['record']} does not have {before!r} once in {field}")
                new[field] = new[field].replace(before, after)
            else:
                if new[field] != before:
                    stop(f"row {row['no']}: the field {field} of {row['record']} is not {before!r}")
                new[field] = after
    new[MARK] = [int(r["no"]) for r in rows]
    return new


def of_records(rows: list) -> dict:
    """The rows that change something, by record."""
    out = {}
    for r in rows:
        if changes(r):
            out.setdefault(r["record"], []).append(r)
    return out


def new_version(old: dict, rows: list) -> dict:
    by_record = of_records(rows)
    if missing := {r["record"] for r in rows} - set(old):
        stop(f"the change log names records that are not there: {sorted(missing)}")
    return {k: corrected(rec, by_record[k]) if k in by_record else rec for k, rec in old.items()}


def checked(old: dict, new: dict, rows: list) -> None:
    by_record = of_records(rows)
    if list(old) != list(new):
        stop("the records are not the same or stand in another order")
    joined = lambda rec: rec["parsedInscription"] == "".join(rec["words"])
    for k, was in old.items():
        now, named = new[k], {f for r in by_record.get(k, []) for f, _, _ in changes(r)}
        differ = {f for f in {*was, *now} if was.get(f) != now.get(f)}
        if differ != (named | {MARK} if k in by_record else set()):
            stop(f"{k} differs in {sorted(differ)}")
        if k not in by_record:
            continue
        tokens = [now[f] for f in LISTS]
        if len({len(x) for x in tokens}) != 1:
            stop(f"the three lists of {k} differ in length")
        for mark in ("\n", DIVIDER):
            if len({tuple(i for i, t in enumerate(x) if t == mark) for x in tokens}) != 1:
                stop(f"the three lists of {k} have {mark!r} at different places")
        if joined(was) and not joined(now):
            stop(f"parsedInscription of {k} is not the glyph tokens put together")


def tokens_in(records) -> int:
    return sum(t != "\n" for rec in records for t in rec["transliteratedWords"])


def build() -> tuple:
    """The new version as text, and the report."""
    old, log = old_version(), text_of(LOG)
    rows = change_log(log)
    new = new_version(old, rows)
    checked(old, new, rows)
    text, by_record = as_json(new), of_records(rows)
    count = lambda k: [tokens_in([c[k]]) for c in (old, new)]
    return text, {
        "round": "r764", "version": "2026-12-25",
        "old_version": {"file": OLD, "sha256_with_lf": OLD_SHA256},
        "change_log": {"file": LOG, "sha256_with_lf": sha256(log), "rows": len(rows),
                       "changes": sum(bool(changes(r)) for r in rows),
                       "remarks": [r["record"] for r in rows if not changes(r)]},
        "new_version": {"file": NEW, "sha256_with_lf": sha256(text), "records": len(new),
                        "records_changed": len(by_record), "records_untouched": len(new) - len(by_record)},
        "tokens_without_line_ends [old, new]": [tokens_in(c.values()) for c in (old, new)],
        "changed_records": {k: {"rows": [int(r["no"]) for r in some], "tokens [old, new]": count(k),
                                "fields": [f for f in (*LISTS, *STRINGS, *PLAIN)
                                           if any(f == g for r in some for g, _, _ in changes(r))]}
                            for k, some in by_record.items()}}


def results(d: dict, rows: list) -> str:
    old, new = d["tokens_without_line_ends [old, new]"]
    log, version = d["change_log"], d["new_version"]
    out = ["R764 -- A NEW, DATED VERSION OF THE CORPUS: 25 DECEMBER 2026", "",
           f"old version  {OLD}", f"             sha256 {OLD_SHA256}",
           f"change log   {LOG}", f"             sha256 {log['sha256_with_lf']}",
           f"new version  {NEW}", f"             sha256 {version['sha256_with_lf']}", "",
           (f"{log['changes']} changes in {version['records_changed']} of {version['records']:,} records; the other "
            f"{version['records_untouched']:,} are untouched. Remarks without a change: {', '.join(log['remarks'])}."),
           f"Tokens, line ends not counted: {old:,} before, {new:,} now.", "",
           "THE CHANGES (no., record, place, label)"]
    for r in rows:
        was, now = (r[k].split("; ")[0] for k in ("before", "after"))                # the label or the field alone
        was, now = (was, now) if changes(r) else ("a remark", "no change")
        out.append(f"   {r['no']:>2}  {r['record']:<12} {r['locus']:<24} {was}  ->  {now}")
    return "\n".join(out) + "\n"


def main() -> None:
    text, d = build()
    summary = results(d, change_log(text_of(LOG)))
    for rel, content in ((NEW, text), (OUT_JSON, json.dumps(d, ensure_ascii=False, indent=1) + "\n"),
                         (OUT_RESULTS, summary)):
        (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / rel).write_text(content, encoding="utf-8", newline="\n")
    print(summary)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
