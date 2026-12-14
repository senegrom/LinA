"""
R744 -- A DATING TABLE FOR THE DOCUMENTS OF ACCOUNT (an input of the registered design; features only)
======================================================================================================

Why. R712's C16 ("the corpus is diachronically flat") rests on R458, which takes its strata by SITE: early is Phaistos
and Petras, late Haghia Triada, Zakros and Khania. R458 says why: the corpus's field `context` is too sparse to date
the early material. The user's answer 3 of 2026-12-06 orders a design of its own for C16's question with strata by
DATE. This script builds the table of dates that such a design reads. It computes no statistic and reads no text of
an inscription: only which period a source names for which record, and where it says the record was found.

What the field lacks. The site filled `context` from the heads of the entries in John Younger's pages of texts, and
it filled it for a record only where the record's name is the entry's name. A tablet written on two sides is two
records (PH 8a, PH 8b) under one entry (PH 8), and those records have no context although the entry's head names
one. The table reads the heads again.

Method.
- The records: the current layer's records on the supports of ACCOUNT (page tablets, the short tablets called lames,
  and the three- and four-sided bars: the forms on which accounts are written). The support is the layer's field.
- The entries: Younger's two pages of texts in their LAST state (the captures of 2023 that R736 pins: the pages themselves
  are offline since 2024), cut into entries by R739's reader (r739.raw_entries(), R736's rule for headings).
- A record's entry (entry_of()): the entry with the longest name such that the record's name is the entry's name, or
  that name with a side of one or two small letters, case and spaces ignored; an entry's name is tried whole (a join
  as it is written, 'KH 79+89') and then by its first number ('KH 79'). So PH 8a stands under PH 8, HT 154ja under
  HT 154J and not under HT 154, and the two states of one joined tablet (KH79, KH79+89) under one entry. For an entry
  that no record takes so, R736's rule for joins (r736.records_of()); and the pairs of EXTRA_PAIRS, each read by the
  lead in the page. A record with no entry stands alone.
- The document: the records of one entry are one document (the sides, parts or states of one object); a record with
  no entry is a document of its own.
- The head of an entry: its text up to its first table or its first indented block. A period is a name of the
  Minoan scheme or of a neighbouring one (PERIOD: 'MM II', 'MM III B', 'LM IB', 'LB I'), with the doubt mark that
  follows it ('MM IIIB?').
- A statement over a section: three sections of the pages carry, between their heading and their first entry, a
  statement of the find context of their documents (STATEMENTS: Haghia Triada 'LM IB context', Zakros 'LM IB
  context.', Khania 'The documents here all come from presumed LM IB contexts.'; the word 'presumed' is read as a
  doubt). The script reads the lines that stand over every section and stops unless the sections that name a period
  there are these three and the two of NOT_STATEMENTS, whose lines speak of something else.
- A record's period, in this order: the one period that the head names (doubted if a mark follows one of its
  mentions); else the statement over its section; else the layer's field; else none. A head that names two
  different periods gives none, and the record is listed.
- A record's find spot: the words of the head that end in a comma directly before the period, from the round
  bracket or semicolon before them ('Vano 25' in '(GORILA I: 299; Vano 25, MM II context)'); none where no comma
  stands directly before the period.
- Checks: the two pages are the pinned files; every record on the supports of ACCOUNT is in the table once; the
  records of one document have one period and one find spot; where Younger's page (the head or the statement over
  the section) and the layer's field both name a period they are compared and every difference is listed; the state
  of 2019 is read the same way and every difference from the last state is listed.

Outputs: reports/r744/dating.tsv (one row per record: record, document, site, support, period, doubted, source,
find_spot, layer_context, entry, quote), analysis/r744_dating_table_results.txt. The quote is the period as the head
prints it with at most QUOTE_BEFORE characters before it, or the statement over the section. Younger's pages are not
committed (env LINA_R736_INPUTS, as R736); without them the script stops with a message and the committed table
stands.
Claim ceiling. A reading of one source's statements of find context for 460 records; no date is established here,
none is written into the layer, and no reading, value, name or affiliation follows.
Standard library only; deterministic.
"""
from __future__ import annotations

import collections
import csv
import hashlib
import html
import importlib.util
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYER = ROOT / "data" / "corpus_current" / "linear_a_current.json"
LAYER_SHA256 = "2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208"      # the layer as R743 left it
OUT_DIR = ROOT / "reports" / "r744"
OUT_TSV = OUT_DIR / "dating.tsv"
OUT_RESULTS = ROOT / "analysis" / "r744_dating_table_results.txt"

ACCOUNT = ("Tablet", "Lames (short thin tablet)", "3-sided bar", "4-sided bar")
PAGES_READ = ("HTtexts", "misctexts")
TAG = r"</?[A-Za-z!][^>]*>"
# a period: the era, the numeral, a sub-phase letter, a digit, a doubt mark ('MM II', 'MM III B?', 'LM IB', 'LH IIIA1')
PERIOD = re.compile(r"\b(EM|MM|LM|EH|MH|LH|EC|MC|LC|EB|MB|LB)\s?(III|II|IV|I)\s?([ABC](?![A-Za-z]))?\s?(\d(?!\d))?"
                    r"(\s?\?)?")
QUOTE_BEFORE = 24
# (page, section) -> (the statement that stands over the section in the last state, in 2019, period, doubted)
STATEMENTS = {
    ("HTtexts", "HAGHIA TRIADA"): ("LM IB context", "LM IB context", "LMIB", False),
    ("misctexts", "ZAKROS"): ("LM IB context.", "LM IB context.", "LMIB", False),
    ("misctexts", "KHANIA"): ("The documents here all come from presumed LM IB contexts.",
                              "All come from presumed LM IB contexts", "LMIB", True),
}
# sections whose own lines name a period and state no find context of their documents (what the lines speak of)
NOT_STATEMENTS = {
    ("misctexts", "MOKHLOS"): "the houses of two sherds that a newsletter mentions",
    ("misctexts", "SAMOTHRACE"): "the sequence of the site of Mikro Vouni, and a seal of Keos (last state only)",
}
# entries that head no inscription (R739's list for the page of 2019, and one line of the last state)
NOT_INSCRIPTIONS = {"Types of Supports", "tablets", "nodules", "roundels", "2", "Notes to HT Zd 155-157:",
                    "Problem: SUS+SI[ (b.4) and SUS+SI+RE (a.3)"}
# record -> entry of the last state, where no rule finds it; each pair was read in the page by the lead. The layer
# names the tablets of Akrotiri 'THEtab.' and 'THEfr.', Younger 'THE tablet' and 'THE small page? tablet fragment';
# HT154. is the tablet HT 154 itself (the records HT154a to HT154n are the fragments HT 154A to HT 154N, each with an
# entry of its own); HT W 231 D to F share one entry; PH 29 is written 'PH <29>'; KN 49 is headed 'KN 49 tablet?'.
EXTRA_PAIRS = {
    "THEtab.4": "THE tablet 4", "THEtab.5": "THE page? tablet 5", "THEtab.6": "THE page? tablet 6",
    "THEfr.1": "THE small page? tablet fragment 1", "THEfr.2": "THE small page? tablet fragment 2",
    "THEfr.3": "THE small page? tablet fragment 3",
    "HT154.": "HT 154", "HTW231d": "HT W 231D-F", "HTW231e": "HT W 231D-F", "HTW231f": "HT W 231D-F",
    "PH29a": "PH <29>", "PH29b": "PH <29>", "KN49": "KN 49 tablet?",
}
# the same pairs in the state of 2019, where the entry has another name there (None: no such entry there)
EXTRA_PAIRS_2019 = {"THEtab.5": "THE tablet 5", "THEtab.6": "THE tablet 6",
                    "THEfr.1": "THE small tablet fragment 1", "THEfr.2": "THE small tablet fragment 2",
                    "THEfr.3": "THE small tablet fragment 3", "KN49": None, "HTW231d": None, "HTW231e": None,
                    "HTW231f": None}

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _load(name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def norm_period(m: re.Match) -> tuple:
    """A match of PERIOD as (name without spaces, doubted)."""
    era, num, letter, digit, doubt = m.groups()
    return f"{era}{num}{letter or ''}{digit or ''}", bool(doubt)


def plain(markup: str) -> str:
    return " ".join(html.unescape(re.sub(TAG, " ", markup)).split())


def head_of(body: str) -> str:
    """The head of an entry: its text up to its first table or first indented block, tags out, white space one."""
    cut = re.search(r"(?i)<dd\b|<table\b", body)
    return plain(body[:cut.start()] if cut else body)


def periods_in(head: str) -> list:
    """[(period, doubted, quote, find spot)] for every period that a head names, in its order."""
    out = []
    for m in PERIOD.finditer(head):
        name, doubted = norm_period(m)
        before = head[:m.start()].rstrip()
        words = before[max(before.rfind("("), before.rfind(";")) + 1:]
        spot = words[:-1].strip() if words.endswith(",") else ""       # 'Vano 25, MM II': the comma, then the period
        out.append((name, doubted, head[max(0, m.start() - QUOTE_BEFORE):m.end()].strip(), spot))
    return out


def keys_of(name: str) -> list:
    """An entry's name as keys, the longer first: the name whole (a join as written), then its first number (R736's
    key); no white space, small letters, no closing punctuation."""
    whole = re.sub(r"\s+", "", name.replace("[+]", "+")).rstrip(",;:").lower()
    first = _load("r736_younger_bullets_census").entry_key(name).lower()
    return [whole] if whole == first else [whole, first]


def read_state(pages: Path, state: str) -> dict:
    """The two pages in a state ('2019' or 'last'): 'entries' [(page, section, entry name, head)] in the pages'
    order, and 'over' {(page, section): the lines that stand over the section, tables left out}."""
    r736, r739 = _load("r736_younger_bullets_census"), _load("r739_younger_later_pages_census")
    entries, over = [], {}
    for page in PAGES_READ:
        f = f"{page}_wayback_{'2019' if state == '2019' else '2023_last'}.html"
        if sha256(pages / f) != r736.YOUNGER_PAGES[f][1]:
            raise SystemExit(f"{f} is not the pinned file")
        section = ""
        for name, body in r739.raw_entries(pages / f):
            if name.startswith(r739.SECTION_MARK):
                section = name[len(r739.SECTION_MARK):]
                over[(page, section)] = plain(re.sub(r"(?is)<table\b.*?</table>", " ", body))
            elif name not in NOT_INSCRIPTIONS:
                entries.append((page, section, name, head_of(body)))
    return {"entries": entries, "over": over}


def check_statements(over: dict, state: str) -> list:
    """The sections whose own lines name a period must be those of STATEMENTS and NOT_STATEMENTS, and each statement
    must stand at the head of its section's lines. Returns the sections that name a period."""
    naming = sorted(k for k, text in over.items() if periods_in(text))
    known = set(STATEMENTS) | set(NOT_STATEMENTS)
    if not set(naming) <= known or not set(STATEMENTS) <= set(naming):
        raise SystemExit(f"the sections that name a period over their entries are not the known ones: {naming}")
    for (page, section), (last, older, _, _) in STATEMENTS.items():
        want = f"{section} {older if state == '2019' else last}"
        if not over[(page, section)].startswith(want):
            raise SystemExit(f"{page}, {section}: the section is not headed {want!r}")
    return naming


def entry_of(entries: list, names: list, extra: dict) -> dict:
    """{record: index of its entry}. The longest name first (an entry's name whole, then its first number; the
    record's name, then the name less one or two small letters), then R736's rule for the entries that no record
    took, then the given pairs (a pair whose entry is None says that the state has no such entry)."""
    r736 = _load("r736_younger_bullets_census")
    by_key = {}
    for i, (_, _, name, _) in enumerate(entries):
        for rank, k in enumerate(keys_of(name)):
            by_key.setdefault((rank, k), i)
    out = {}
    for n in names:
        low = n.lower()
        found = None
        for cut in (0, 1, 2):                               # the name itself, then the name less one or two letters
            stem, side = (low, "") if cut == 0 else (low[:-cut], low[-cut:])
            if cut and not re.fullmatch(r"[a-z]{1,2}", side):
                continue
            for rank in (0, 1):                             # an entry's whole name before its first number
                if (rank, stem) in by_key:
                    found = by_key[(rank, stem)]
                    break
            if found is not None:
                break
        if found is not None:
            out[n] = found
    taken = set(out.values())
    for i, (_, _, name, _) in enumerate(entries):
        if i in taken:
            continue
        for n in r736.records_of(r736.entry_key(name), "", names):
            if n not in out:
                out[n] = i
    by_name = {}
    for i, (_, _, name, _) in enumerate(entries):
        by_name.setdefault(name, i)
    for rec, name in extra.items():
        if rec not in names:
            continue
        if name is None:
            out.pop(rec, None)
        elif name in by_name:
            out[rec] = by_name[name]
        else:
            raise SystemExit(f"the pair {rec!r} -> {name!r} names an entry that the page does not have")
    return out


def period_of(head: str, page: str, section: str, layer_context: str) -> dict:
    """A record's period by the rule of the docstring: {'period', 'doubted', 'source', 'quote', 'find_spot'}."""
    found = periods_in(head)
    names = sorted({p for p, _, _, _ in found})
    if len(names) == 1:
        return {"period": names[0], "doubted": any(d for _, d, _, _ in found), "source": "head",
                "quote": found[0][2], "find_spot": found[0][3]}
    if len(names) > 1:
        return {"period": "", "doubted": False, "source": "head names several",
                "quote": " | ".join(q for _, _, q, _ in found), "find_spot": ""}
    if (page, section) in STATEMENTS:
        last, _, period, doubted = STATEMENTS[(page, section)]
        return {"period": period, "doubted": doubted, "source": "section statement", "quote": last, "find_spot": ""}
    if layer_context:
        return {"period": layer_context, "doubted": False, "source": "layer", "quote": "", "find_spot": ""}
    return {"period": "", "doubted": False, "source": "none", "quote": "", "find_spot": ""}


def build(pages: Path, layer: dict) -> dict:
    names = [k for k, v in layer.items() if isinstance(v, dict)]
    population = sorted(n for n in names if (layer[n].get("support") or "").strip() in ACCOUNT)
    states, naming = {}, {}
    for state, extra in (("last", EXTRA_PAIRS), ("2019", {**EXTRA_PAIRS, **EXTRA_PAIRS_2019})):
        read = read_state(pages, state)
        naming[state] = check_statements(read["over"], state)
        states[state] = (read["entries"], entry_of(read["entries"], names, extra))
    rows, older = [], {}
    for n in population:
        rec = layer[n]
        ctx = (rec.get("context") or "").strip()
        row = {"record": n, "site": (rec.get("site") or "").strip(), "support": (rec.get("support") or "").strip(),
               "layer_context": ctx}
        for state in ("last", "2019"):
            entries, of = states[state]
            if n in of:
                page, section, name, head = entries[of[n]]
                got = {**period_of(head, page, section, ctx), "entry": name, "document": name}
            else:
                got = {**period_of("", "", "", ctx), "entry": "", "document": n}
            if state == "last":
                row.update(got)
            else:
                older[n] = got
        rows.append(row)
    return {"rows": rows, "older": older, "population": population, "sections_naming_a_period": naming,
            "entries": {s: len(e) for s, (e, _) in states.items()}}


TSV_FIELDS = ("record", "document", "site", "support", "period", "doubted", "source", "find_spot", "layer_context",
              "entry", "quote")


def tsv_text(rows: list) -> str:
    buf = io.StringIO()
    wr = csv.writer(buf, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    wr.writerow(TSV_FIELDS)
    for r in rows:
        wr.writerow([("1" if r[f] else "0") if f == "doubted" else r[f] for f in TSV_FIELDS])
    return buf.getvalue()


def read_table(path: Path = OUT_TSV) -> list:
    """The committed table as rows (the registered design reads it with this)."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for r in rows:
        r["doubted"] = r["doubted"] == "1"
    return rows


def checks(built: dict) -> dict:
    rows = built["rows"]
    if [r["record"] for r in rows] != built["population"] or len(set(built["population"])) != len(rows):
        raise SystemExit("the table does not hold every record of the population once")
    per_doc = collections.defaultdict(set)
    for r in rows:
        per_doc[r["document"]].add((r["period"], r["doubted"], r["find_spot"]))
    split = sorted(d for d, v in per_doc.items() if len(v) > 1)
    if split:
        raise SystemExit(f"documents whose records take different periods or find spots: {split}")
    both = [r for r in rows if r["source"] in ("head", "section statement") and r["layer_context"]]
    differ = [r for r in both if r["layer_context"] != r["period"]]
    older = [(r["record"], built["older"][r["record"]]["period"], built["older"][r["record"]]["source"],
              r["period"], r["source"]) for r in rows
             if (built["older"][r["record"]]["period"], built["older"][r["record"]]["doubted"])
             != (r["period"], r["doubted"])]
    return {"documents": len(per_doc), "named_by_both": len(both),
            "head_against_layer": [r["record"] for r in differ], "last_against_2019": older}


def main() -> dict:
    r736 = _load("r736_younger_bullets_census")
    pages = r736.PAGES
    if not (pages / "misctexts_wayback_2023_last.html").is_file():
        raise SystemExit("Younger's pages are not at hand (env LINA_R736_INPUTS): the committed table stands")
    if sha256(LAYER) != LAYER_SHA256:
        raise SystemExit("the current corpus is not the layer that this table was built on")
    layer = json.loads(LAYER.read_text(encoding="utf-8"))
    built = build(pages, layer)
    rows = built["rows"]
    chk = checks(built)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_TSV.write_text(tsv_text(rows), encoding="utf-8", newline="\n")

    w("R744 -- A DATING TABLE FOR THE DOCUMENTS OF ACCOUNT")
    w("=" * 100)
    w(f"layer sha256 {LAYER_SHA256[:16]}; Younger's pages in their last state: "
      + ", ".join(f"{p} {r736.YOUNGER_PAGES[p + '_wayback_2023_last.html'][0]}" for p in PAGES_READ))
    w(f"records on the supports of ACCOUNT: {len(rows)}, in {chk['documents']} documents; entries read: "
      f"{built['entries']['last']} (last state), {built['entries']['2019']} (2019)")
    w()
    w("WHERE THE PERIOD COMES FROM (records)")
    src = collections.Counter(r["source"] for r in rows)
    for k in ("head", "section statement", "layer", "head names several", "none"):
        w(f"  {k:<20} {src.get(k, 0):>4}")
    w("  the statements over a section, by site: " + ", ".join(
        f"{s} {k}" for s, k in sorted(collections.Counter(
            r["site"] for r in rows if r["source"] == "section statement").items())))
    w("  sections whose own lines name a period (last state): " + ", ".join(
        f"{p} {s}" for p, s in built["sections_naming_a_period"]["last"]))
    w("  the same in 2019: " + ", ".join(f"{p} {s}" for p, s in built["sections_naming_a_period"]["2019"]))
    w()
    w("THE PERIODS (records; a doubted period apart), beside the layer's field")
    tab = collections.Counter((r["period"] + ("?" if r["doubted"] else "") or "(none)", r["layer_context"] or "(none)")
                              for r in rows)
    for (p, c), k in sorted(tab.items(), key=lambda x: (-x[1], x[0])):
        w(f"  table {p:<9} layer {c:<8} {k:>4}")
    filled = [r for r in rows if r["period"] and not r["layer_context"]]
    w(f"  records that the table dates and the layer's field does not: {len(filled)} ("
      + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(
          r["period"] + ("?" if r["doubted"] else "") for r in filled).items())) + ")")
    w(f"  records with a period from Younger's page and one in the layer's field: {chk['named_by_both']}; the two "
      f"differ in {len(chk['head_against_layer'])}"
      + (f": {', '.join(chk['head_against_layer'])}" if chk["head_against_layer"] else ""))
    w()
    w("THE STATE OF 2019 AGAINST THE LAST STATE (record: 2019 -> last)")
    if not chk["last_against_2019"]:
        w("  no record takes another period")
    for rec, p0, s0, p1, s1 in chk["last_against_2019"]:
        w(f"  {rec:<12} {p0 or '(none)'} [{s0}] -> {p1 or '(none)'} [{s1}]")
    w()
    w("RECORDS WITH NO ENTRY IN THE LAST STATE (the layer's field decides)")
    none = [r for r in rows if not r["entry"]]
    w("  " + (", ".join(f"{r['record']} ({r['period'] or 'none'})" for r in none) or "none"))
    w()
    w("RECORDS THAT STAY WITHOUT A PERIOD, BY SITE")
    und = collections.Counter(r["site"] for r in rows if not r["period"])
    w("  " + ", ".join(f"{s} {k}" for s, k in sorted(und.items(), key=lambda x: (-x[1], x[0]))))
    w()
    w("THE FIND SPOTS THAT THE HEADS NAME (documents)")
    spots = collections.Counter((r["site"], r["find_spot"]) for r in
                                {r["document"]: r for r in rows}.values() if r["find_spot"])
    for (site, spot), k in sorted(spots.items(), key=lambda x: (-x[1], x[0])):
        w(f"  {site:<14} {spot:<34} {k:>3}")
    w()
    w("THE PAIRS GIVEN BY HAND (record -> entry, the period it takes)")
    by = {r["record"]: r for r in rows}
    for rec, name in sorted(EXTRA_PAIRS.items()):
        if rec in by:
            w(f"  {rec:<10} -> {name:<36} {by[rec]['period'] or '(none)'} [{by[rec]['source']}]")
    w()
    w(f"dating.tsv sha256 {text_sha(OUT_TSV)}")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(_out))
    return {"rows": rows, "checks": chk}


if __name__ == "__main__":
    main()
