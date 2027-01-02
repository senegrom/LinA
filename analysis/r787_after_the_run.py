"""
R787, AFTER THE RUN -- WHAT IS "KEPT WHOLE" WORTH? (post hoc)
===============================================================

The registered count (r787_entry_and_line.py) gave KEPT_WHOLE: where a line ends in the lists of Haghia Triada, the
piece that did not fit any more was the first of its entry more often (F 0.732) than with a careless scribe (F0 0.569),
as if q = 42 of 100 entries that overran had been moved whole on purpose. This script makes the numbers of section 80 of
docs/REEVALUATION_2026_09.md. All of it was asked for after the outcome was known; no label changes.

1. the_label(): with more draws of the hands; with the eleven other ways to reckon the careless scribe that had been
   tried before the run; without one hand; without the one of the sixty checked line ends that is no new entry in the
   edition; and by a second program, written from the registration alone (r787_second_count.py).
2. at_the_edge(): which pieces stood at the edge, really, by luck, and for a scribe with q = 0.42. If small amounts were
   squeezed in there, these would be missing.
3. on_the_lines(): does less stand on the lines that end with an entry than on the others (an entry was moved), or as
   much (an amount was squeezed in)? Lines without a break, held against made-up scribes.
4. whole_sides(): the sides without a break. The run had taken the [?] in the names of whole signs, as VIR+[?] (people),
   for a break, and had not looked at the breaks that stand in the lines of the clay alone.
5. by_rows(): the same count if an entry is what the editors print as one row.
6. for_a_reader(): how much a line end tells, how many entries stand on two lines, and whether the words that a line
   end cuts are known from other tablets, or may be two words that the editors joined.
7. by_eye(): twenty line ends by lot, read before the program's word was seen (reports/r787/twenty_by_eye.tsv).

Usage: r787_after_the_run.py      about a minute
"""
from __future__ import annotations

import collections
import importlib.util
import json
import random
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON, EYE = (ROOT / "reports" / "r787" / name for name in ("after_the_run.json", "twenty_by_eye.tsv"))
OUT_RESULTS = ROOT / "analysis" / "r787_after_the_run_results.txt"
WRONG = "HT113", 2                                            # in the edition a break and two strokes stand there
SEED, SETS, Q, CUTS = 78702, 200, 0.42, (0.8, 0.8)            # with q = 0.42 so many cuts give as many as the real ones
NAMES = re.compile(r"(?:VIR|HIDE|QA2)\+\[\?\]")               # names of whole signs


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"after_{name}", ROOT / "analysis" / f"{name}.py")
    spec.loader.exec_module(mod := importlib.util.module_from_spec(spec))
    return mod


R, S = _load("r787_entry_and_line"), _load("r787_second_count")


class Lots:
    """Stands in for the lot: takes down what the registered count would draw from"""
    def choices(self, lots: list, k: int) -> list:
        self.lots = np.array(lots, float)
        return lots


def told(some: list, **how) -> dict:
    """The registered count with S.DRAWS draws of the hands in the place of 9,999, and its label"""
    d = R.count(some, lots := Lots(), 1, **how)
    drawn = S.draws(lots.lots)
    d |= {"low": float(drawn[int(0.025 * len(drawn))]), "high": float(drawn[int(0.975 * len(drawn))])}
    return R.rounded({**{k: d[k] for k in ("line ends", "F", "F0", "W", "p", "q", "low", "high")},
                      "draws up to 1/4": float((drawn <= R.LINE).mean()), "label": R.label(d)})


def the_label(some: list, even: list) -> dict:
    first = told(some)
    again = np.random.default_rng(SEED).binomial(R.DEALS, first["draws up to 1/4"], 100_000) <= int(0.025 * R.DEALS)
    ways = dict([*R.ways(some).items()][2:])                                       # the second of them serves F0 alone
    ways |= {"only words are cut": {"cut": (0.9, 0.0)}, "only amounts are cut": {"cut": (0.0, 0.9)},
             "nothing is cut": {"cut": (0.0, 0.0)}, "all is cut that fits in part": {"cut": (1.0, 1.0)},
             "lines very even (5 of 100)": {"spread": 0.05}, "lines very uneven (30 of 100)": {"spread": 0.3},
             "lines a tenth narrower": {"wide": lambda s: [0.9 * s.longest]},
             "lines three tenths wider": {"wide": lambda s: [1.3 * s.longest]}}
    right = [R.copy(s, ends=[k for k in s.ends if (s.name, s.at_line[k]) != WRONG]) for s in some]
    return {"with more draws": first, "of 100 sets of 9,999 draws above 1/4": round(100 * again.mean()),
            "other ways": {**{k: told(some, **how) for k, how in ways.items()},
                           "every sign as wide as any other": told(even)},
            "without one hand or tablet": {x: told([s for s in some if s.lot != x])
                                           for x in sorted({s.lot for s in some})},
            "without the line end that is wrong": told([s for s in right if s.ends]),
            "second program": S.second_count()}


def width(s, k: int) -> float:
    """How wide the piece of sign k is"""
    return s.x[next((j for j in range(k, len(s.begin)) if s.begin[j] > k), len(s.begin))] - s.x[s.begin[k]]


def by_luck(some: list, what, q: float = 0.0, cut: tuple = (R.CUT, R.CUT)) -> collections.Counter:
    """How many of the real line ends should fall at each kind of place, what(s, k), for a made-up scribe"""
    out = collections.Counter()
    for s in some:
        kinds, wide = [s.counts[k] and what(s, k) for k in range(len(s.begin))], R.fullest(s)[0]
        ends = lambda counts: R.reckon(R.copy(s, counts=counts), wide, q, cut)[0]
        every = ends(s.counts)
        for x in {*kinds} - {False, None}:
            out[x] += len(s.ends) * ends([y == x for y in kinds]) / every
    return out


def at_the_edge(some: list) -> dict:
    kinds = lambda s, k: R.KINDS[R.kind(s, k)]
    amounts = lambda s, k: s.amount[k] and ("1, 2 or 10" if (w := width(s, k)) <= 0.7 else
                                            "another up to a sign wide" if w <= 1.05 else "wider than a sign")
    words = lambda s, k: s.begin[k] < k and not s.amount[k] and "a word is cut"
    out = {}
    for name, what in (("how the next line begins", kinds), ("the amount at the edge", amounts), ("words", words)):
        real = collections.Counter(x for s in some for k in s.ends if (x := what(s, k)))
        luck, moved = by_luck(some, what), by_luck(some, what, Q, CUTS)
        out[name] = {x: [n, round(luck[x], 1), round(moved[x], 1)] for x, n in real.most_common()}
    return out


def lighter(lines: list) -> float:
    """By how much less stands on the lines that end with an entry than on the others; lines: (ends with an entry?, how
    much less than on the longest line of the side)"""
    return float(np.mean([x for new, x in lines if new]) - np.mean([x for new, x in lines if not new]))


def on_the_clay(s, record: dict, both: bool = False) -> dict:
    """{line end that counts, by the sign after it: what stands on the line before it}, for lines without a break; both:
    the line after it has none either"""
    text, out = R.lines(record), {}
    for k in s.ends:
        n = s.at_line[k]
        if R.LOST not in text[n - 1] + (text[n] if both else ""):
            out[k] = s.widths[sum(any(map(R.written, x)) for x in text[:n]) - 1]
    return out


def pressing(s, wide: float, rng) -> list:
    """A careless scribe who presses an amount that does not fit together, to half its width at most"""
    out, at, n = [], 0, len(s.begin)
    while True:
        edge = s.x[at] + max(1.0, rng.gauss(wide, R.SPREAD * wide))
        k = next((k for k in range(at + 1, n) if s.x[k + 1] > edge), n)
        if k < n and s.amount[k] and not s.first[k] and s.x[s.until[k]] - edge <= width(s, k) / 2:
            k = s.until[k]
        elif k < n and s.begin[k] > at and rng.random() >= R.CUT:
            k = s.begin[k]
        if k >= n:
            return out
        out.append(at := k)


def on_the_lines(some: list, corpus: dict) -> dict:
    real = [(R.kind(s, k) == "N", s.longest - x) for s in some for k, x in on_the_clay(s, corpus[s.name]).items()]
    out = {"real": {"lines": len(real), "less by": round(lighter(real), 2)}}
    for name, scribe in {"careless": lambda *a: R.write(*a[:2], 0.0, a[2]),
                         "q = 0.42": lambda *a: R.write(*a[:2], Q, a[2], CUTS),
                         "amounts up to a sign wide squeezed in": lambda *a: R.write(*a[:2], 0.0, a[2], squeeze=1.05),
                         "amounts pressed to half their width": pressing}.items():
        rng, found = random.Random(f"{SEED}, {name}"), []
        for _ in range(SETS):
            lines = []
            for s in some:
                places = scribe(s, 1.15 * s.x[-1] / s.lines, rng)
                t = R.rewritten(s, places, rng)
                lines += [(R.kind(s, k) == "N", t.longest - t.widths[places.index(k)]) for k in t.ends]
            found.append(lighter(lines))
        out[name] = {"less by": round(float(np.mean(found)), 2),
                     "of 100 sets as much": round(100 * float(np.mean([x >= lighter(real) for x in found])))}
    return out


def broken(record: dict) -> bool:
    return R.LOST in "".join((*record["words"], record["transcription"])) or any(
        re.search(r"[][]", NAMES.sub("", x)) for x in record["transliteratedWords"])


def whole_sides(some: list, corpus: dict) -> dict:
    whole, torn = ([s for s in some if broken(corpus[s.name]) == x] for x in (False, True))
    clear = {s.name: on_the_clay(s, corpus[s.name], both=True) for s in torn}
    part = lambda x: [t for s in torn if (t := R.copy(s, ends=[k for k in s.ends if (k in clear[s.name]) == x])).ends]
    R.count([R.copy(s, lot=s.tablet) for s in some], lots := Lots(), 1)
    names = [*dict.fromkeys(s.tablet for s in some)]
    full = np.array([not any(s.tablet == x for s in torn) for x in names])
    pick = np.random.default_rng(SEED).random((20_000, len(names))).argsort(1)[:, :full.sum()]
    q = float(S.q_of(lots.lots[full].sum(0)[None])[0])
    return {"sides": len(whole), "called broken by the run": sorted(s.name for s in whole if s.broken),
            "called whole by the run": sorted(s.name for s in torn if not s.broken), "whole": told(whole),
            "broken": told(torn), "broken, between two lines without a break": told(part(True)),
            "broken, beside a line with a break": told(part(False)),
            "whole, second count": told(whole, leave=R.at_an_amount),
            "whole tablets": {"tablets": int(full.sum()), "line ends": int(lots.lots[full][:, 1].sum()),
                              "q": round(q, 2), "of 100 sets of as many tablets by lot so low": round(100 * float(
                                  (S.q_of(lots.lots[pick].sum(1)) <= q).mean()))}}


def by_rows(s, record: dict):
    """The side with the editors' rows as its entries"""
    row = [group for signs, _, group in R.tokens(record) for _ in signs]
    heads = [k for k in range(len(row)) if k == 0 or row[k] != row[k - 1]]
    entry = [max(h for h in heads if h <= k) for k in range(len(row))]
    begin = [max(a, b) for a, b in zip(s.begin, entry)]
    return R.copy(s, memo={}, entry=entry, begin=begin, first=[a == b for a, b in zip(begin, entry)],
                  until=[min((h for h in heads if h > k), default=len(row)) for k in range(len(row))])


def for_a_reader(some: list, corpus: dict) -> dict:
    what = lambda s, k: s.begin[k] == k and ("an entry begins" if s.first[k] else "inside an entry")
    at = lambda places: collections.Counter(x for s in some for k in places(s) if s.counts[k] and (x := what(s, k)))
    ends, every = at(lambda s: s.ends), at(lambda s: range(len(s.begin)))
    times = lambda x: round(x["an entry begins"] / every["an entry begins"]
                            / (x["inside an entry"] / every["inside an entry"]), 1)
    split = {(s.name, s.entry[k]) for s in some for k in s.ends if k != s.entry[k]}
    entries = {(s.name, s.entry[k]) for s in some for k in range(len(s.begin)) if s.counts[k]}
    known, words = collections.defaultdict(set), []
    for name, r in corpus.items():
        for w in {x for x in r["transliteratedWords"] if "-" in x and not re.search(r"[][?]", x)}:
            known[w].add(re.sub("[a-d]$", "", name))
    for s in some:
        n = 0
        for signs, label, _ in R.tokens(corpus[s.name]):
            inside = range(n + 1, n := n + len(signs))
            if label in known and any(s.counts[k] for k in inside):
                words.append((len(signs), any(k in s.ends for k in inside), len(known[label] - {s.tablet}) > 0))
    rate = {n: np.mean([x for m, cut, x in words if m == n and not cut] or [0]) for n in {m for m, _, _ in words}}
    return {"places between two pieces": {k: [ends[k], every[k]] for k in every}, "times as often": times(ends),
            "times as often by luck": times(by_luck(some, what)), "entries on two lines": [len(split), len(entries)],
            "sides with one": [len({x for x, _ in split}), len(some)], "words that a line end cuts": [
                sum(c for _, c, _ in words), sum(x for _, c, x in words if c),
                round(float(sum(rate[n] for n, c, _ in words if c)), 1)]}


def by_eye(some: list) -> dict:
    """Twenty line ends, and how often the program says the same"""
    rows = [x.split("\t") for x in EYE.read_text(encoding="utf-8").splitlines()[1:]]
    says = {(s.name, str(s.at_line[k])): R.KINDS[R.kind(s, k)] for s in some for k in s.ends}
    return {"line ends": len(rows), "the same": sum(says[a, b] == x for a, b, x, _ in rows),
            "a new entry": sum(x == R.KINDS["N"] for *_, x, _ in rows),
            "the list of one name goes on": sum("goes on" in x for *_, x in rows)}


def build() -> dict:
    corpus, of = json.loads(R.CORPUS.read_text(encoding="utf-8")), R.hands()
    some, even = ([s for s in R.sides(corpus, of, even=x) if s.site == R.HT] for x in (False, True))
    rows = [by_rows(s, corpus[s.name]) for s in some]
    return json.loads(json.dumps({
        "round": "r787", "post hoc": True, "the label": the_label(some, even), "at the edge": at_the_edge(some),
        "on the lines": on_the_lines(some, corpus), "whole sides": whole_sides(some, corpus),
        "the editors' rows": {"count": told(rows), "second count": told(rows, leave=R.at_an_amount)},
        "for a reader": for_a_reader(some, corpus), "by eye": by_eye(some)}, ensure_ascii=False))


def results_lines(d: dict) -> list:
    row = lambda name, x, more="": (
        f"   {name:47}{x['line ends']:4}  F {x['F']:.3f}  F0 {x['F0']:.3f}  W {x['W']:.3f}  p {x['p']:.4f}  "
        f"q {x['q']:.2f} ({x['low']:.3f} to {x['high']:.3f})  {more}").rstrip()
    a, t, w, r, e = (d[k] for k in ("the label", "on the lines", "whole sides", "for a reader", "by eye"))
    less = sorted(a["without one hand or tablet"].items(), key=lambda x: x[1]["q"])
    more, right = a["with more draws"], a["without the line end that is wrong"]
    return ["R787, AFTER THE RUN -- WHAT IS 'KEPT WHOLE' WORTH? (post hoc)", "",
            "1. THE LABEL. KEPT_WHOLE asks for p below 0.01, a range of q above 0.25, and W above F0",
            row("as registered, more draws", more, more["label"]),
            f"   of 100 sets of 9,999 draws {a['of 100 sets of 9,999 draws above 1/4']} begin above 1/4",
            "   other ways to reckon the careless scribe, tried before the run",
            *(row("  " + k, x, x["label"]) for k, x in a["other ways"].items()), "   without one hand or tablet: "
            + ", ".join(f"{k} {n}" for k, n in collections.Counter(x["label"] for _, x in less).items()),
            *(row("  without " + k, x, x["label"]) for k, x in (*less[:2], less[-1])),
            row("without the line end that is wrong, HT 113", right, right["label"]),
            *(row(f"second program, {k}", x, f"{x.get('label', '')}  second count p {x['p without the amounts']:.4f}")
              for k, x in a["second program"].items()),
            "", "2. WHAT STOOD AT THE EDGE: real, by luck, for q = 0.42",
            *(f"   {k:42}{x[0]:5}{x[1]:8.1f}{x[2]:8.1f}" for part in d["at the edge"].values()
              for k, x in part.items()),
            "", f"3. ON THE LINES THAT END WITH AN ENTRY stands less than on the others, by {t['real']['less by']:.2f} "
            f"signs ({t['real']['lines']} lines without a break)",
            *(f"   {k:42}{x['less by']:6.2f}   as much in {x['of 100 sets as much']} of 100 sets"
              for k, x in t.items() if k != "real"),
            "", f"4. SIDES WITHOUT A BREAK: {w['sides']}. The run called broken "
            + ", ".join(w["called broken by the run"]) + " and whole " + ", ".join(w["called whole by the run"]),
            *(row(k, x) for k, x in w.items() if isinstance(x, dict) and "F0" in x),
            "   whole on all sides: {} tablets, {} line ends, q {}; as many tablets by lot have so low a q in {} of "
            "100 sets".format(*w["whole tablets"].values()),
            "", "5. THE EDITORS' ROWS AS ENTRIES", *(row(k, x) for k, x in d["the editors' rows"].items()),
            "", "6. FOR A READER: line ends of all places between two pieces",
            *(f"   {k}: {x[0]} of {x[1]}" for k, x in r["places between two pieces"].items()),
            f"   {r['times as often']} times as often where an entry begins (by luck {r['times as often by luck']})",
            "   entries on two lines: {} of {}; sides with one: {} of {}".format(*r["entries on two lines"],
                                                                             *r["sides with one"]),
            "   words that a line end cuts: {}, known from another tablet {}, of other words as long there would be "
            "{}".format(*r["words that a line end cuts"]),
            "", "7. BY EYE: {} line ends, {} the same by the program; {} with a new entry, at {} of them the list of "
            "one name goes on".format(*e.values())]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    report = build()
    OUT_JSON.write_bytes(R.as_json(report).encode("utf-8"))
    OUT_RESULTS.write_bytes(("\n".join(results_lines(report)) + "\n").encode("utf-8"))
    print(OUT_RESULTS.read_text(encoding="utf-8"))
