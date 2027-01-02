"""
R787, COUNTED A SECOND TIME -- DOES A PROGRAM WRITTEN FROM THE REGISTRATION ALONE GIVE THE SAME? (post hoc)
===============================================================================================================

The critic of R787, a run of Claude like all who worked here, wrote a count from the text of
docs/R787_ENTRY_AND_LINE_REGISTRATION.md before opening the registered program (r787_entry_and_line.py) and its outputs;
only the outcome was known. It gave q 0.41 (0.24 to 0.58) for Haghia Triada, OPEN. This is that count, made shorter
afterwards, with the same choices where the text leaves one. Nothing is taken from the registered program. The made-up
scribe writes by lot here, COPIES copies of each side; and

- at a ruled line this scribe begins a new line too, as the real one did;
- a made-up line end beside a break does not count, as a real one does not;
- what a line holds is not rounded; a number behind a break does not go on with the number before the break;
- a lost sign inside a word takes the room of a sign.

Usage: r787_second_count.py      some seconds; r787_after_the_run.py takes the count into its report
"""
from __future__ import annotations

import csv
import difflib
import functools
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
HANDS = ROOT / "reports" / "r772" / "hands.tsv"
OUT_RESULTS = ROOT / "analysis" / "r787_second_count_results.txt"
TABLETS = ("Tablet", "3-sided bar", "4-sided bar", "Lames (short thin tablet)")
PLACE, LOST, RULE, DIVIDER = "Haghia Triada", "\U0001076b", "—", "\U00010101"
SYLLABLE = re.compile("[DJKMNPQRSTWZ]?W?(?:[AEIOU]|AU)[₂₃]?")
SPREAD, CUT, COPIES, DRAWS, SEED = 0.15, 0.5, 4000, 400_000, 78701
QS = np.array([0, 0.25, 0.5, 0.75, 1])


def place(c: str) -> int | None:
    """3 thousands, 2 hundreds, 1 tens, 0 units, -1 a fraction; None: no number"""
    n = ord(c) - 0x10107
    return n // 9 if 0 <= n < 36 else -1 if 0x10740 <= ord(c) <= 0x10755 else None


def width(c: str, goods: bool, inner: bool, behind: bool) -> float:
    """The room that a sign takes, a sign of a word being 1; `behind`: a fraction behind a number"""
    strokes = (ord(c) - 0x10107) % 9 + 1
    if (p := place(c)) is None:
        return 1.1 if goods else 0.95 if inner else 1.0
    return (0.4 + strokes / 8, 0.45 + 0.175 * strokes, 0.8, 0.8, 0.65 if behind else 0.8)[p]


def read(name: str, rec: dict) -> SimpleNamespace | None:
    """A side as a row of parts, the signs of its words and the places of its numbers: where the piece and the entry of
    each part begin, whether it can be read, whether a break or a ruled line stands before it; and the real line ends,
    each by the part that begins the next line"""
    s = SimpleNamespace(name=name, tablet=re.sub("(?<=[0-9])[a-d]$", "", name), site=rec["site"], w=[], sign=[],
                        piece=[], amount=[], whole=[], gap=[], rule=[])
    rule = gap = False
    for token, label in zip(rec["words"], rec["transliteratedWords"]):
        inner = token if token == LOST and "?" in label else token.strip(LOST)
        signs = [c for c in inner if c == LOST or place(c) is not None or 0x10600 <= ord(c) <= 0x10767]
        if not signs:
            rule, gap = rule or token == RULE, gap or LOST in token
            continue
        amount, n = all(place(c) is not None for c in signs), len(s.w)
        goods = not amount and len(signs) == 1 and not SYLLABLE.fullmatch(label.strip("[]"))
        last = place(s.sign[-1]) if n and s.amount[-1] else None
        on = amount and last is not None and not rule and not gap and (
            place(signs[0]) < last or place(signs[0]) == last == -1)
        for i, c in enumerate(signs):
            s.w.append(width(c, goods, i > 0, on or i > 0))
            s.sign.append(c)
            s.piece.append(s.piece[-1] if on else n)
            s.amount.append(amount)
            s.gap.append(i == 0 and (rule or gap or token[0] == LOST != inner))
            s.rule.append(i == 0 and rule)
        rule, gap = False, token[-1] == LOST != inner
    n = len(s.w)
    numbers = [k for k in range(n) if s.amount[k]]
    if not numbers:
        return None
    s.entry = [0]                                                          # a new one behind every amount
    for k in range(1, n):
        s.entry.append(k if s.piece[k] == k and s.amount[k - 1] else s.entry[-1])
    s.first = np.array([s.piece[k] == s.entry[k] for k in range(n)])
    s.among = [numbers[0] < k <= numbers[-1] for k in range(n)]
    s.counts = np.array([s.among[k] and not s.gap[k] and LOST not in s.sign[k - 1:k + 1] for k in range(n)])
    return lines(s, rec["transcription"] or "")


def lines(s: SimpleNamespace, text: str) -> SimpleNamespace | None:
    """The lines of the clay laid beside the parts"""
    clay = [(c, i) for i, c in enumerate(text) if place(c) is not None or 0x10600 <= ord(c) <= 0x10767]
    mine = [k for k, c in enumerate(s.sign) if c != LOST]
    same = difflib.SequenceMatcher(None, [c for c, _ in clay], [s.sign[k] for k in mine], autojunk=False)
    to = {a + i: mine[b + i] for a, b, size in same.get_matching_blocks() for i in range(size)}
    s.ends, widths = [], [0.0]
    for j, (_, at) in enumerate(clay):
        between = text[clay[j - 1][1] + 1:at] if j else ""
        if "\n" in between:
            widths.append(0.0)
            if j in to and to.get(j - 1) == to[j] - 1 and not between.strip("\n" + DIVIDER) and s.among[to[j]]:
                s.ends.append(to[j])
        widths[-1] += s.w[to[j]] if j in to else 1.0
    s.longest, s.x = max(widths), np.array([0.0, *np.cumsum(s.w)])
    s.wide = [s.x[max(j for j in range(len(s.w)) if s.entry[j] == s.entry[k]) + 1] - s.x[s.entry[k]]
              for k in range(len(s.w))]
    return s if s.ends else None


def falls(s: SimpleNamespace, q: float, rng) -> np.ndarray:
    """How often a line of the made-up scribe begins with each part, over all copies"""
    n, x = len(s.w), s.x
    holds = lambda m: s.longest * np.maximum(0.1, 1 + SPREAD * rng.standard_normal(m)) + 1e-9
    start, room, often = np.zeros(COPIES, int), holds(COPIES), np.zeros(n)
    for k in range(1, n):
        if s.rule[k]:
            start, room = np.full(COPIES, k), holds(COPIES)
            continue
        over = np.flatnonzero(x[k + 1] - x[start] > room)
        while len(over):
            p, e, i, lot = s.piece[k], s.entry[k], start[over], rng.random((2, len(over)))
            new = np.where((p > i) & (p < k) & (lot[0] >= CUT), p, k)
            new = np.where((e > i) & (s.wide[k] <= s.longest + 1e-9) & (lot[1] < q), e, new)
            often += np.bincount(new, minlength=n)
            start[over], room[over] = new, holds(len(over))
            over = over[(new < k) & (x[k + 1] - x[new] > room[over])]
    return often


def tail(first: int, each: list) -> float:
    """How likely `first` line ends or more fall at a first piece, each with its own chance"""
    p = np.array([1.0])
    for c in each:
        p = np.append(p, 0) * (1 - c) + np.append(0, p) * c
    return float(min(1.0, p[first:].sum()))


def q_of(rows: np.ndarray) -> np.ndarray:
    """For rows (first pieces, line ends, first pieces to be expected at each of QS): the q that gives so many"""
    first, of = rows[:, :1], np.maximum.accumulate(rows[:, 2:], axis=1)
    i = np.clip((of < first).sum(1), 1, len(QS) - 1)
    low, high = (np.take_along_axis(of, j[:, None], 1)[:, 0] for j in (i - 1, i))
    share = np.clip((first[:, 0] - low) / np.maximum(high - low, 1e-12), 0, 1)
    return QS[i - 1] + (QS[i] - QS[i - 1]) * share


@functools.lru_cache(maxsize=2)
def drawn_lots(k: int) -> list:
    """DRAWS sets of k lots, drawn with replacement from k: how often each is in a set"""
    rng = np.random.default_rng(SEED)
    return [rng.multinomial(k, [1 / k] * k, size=10_000).astype(np.int16) for _ in range(DRAWS // 10_000)]


def draws(lots: np.ndarray) -> np.ndarray:
    """q of each of these sets, in order of size"""
    return np.sort(np.concatenate([q_of(some @ lots) for some in drawn_lots(len(lots))]))


def count(some: list, rng) -> dict:
    """F, F0, p, q and its range; p of the second count, without the line ends at an amount; the label, for PLACE"""
    hands = {r["tablet"]: r["militello"].strip("?") for r in csv.DictReader(
        (x for x in HANDS.read_text(encoding="utf-8").splitlines() if x[0] != "#"), delimiter="\t")}
    lots, each, each2, first2, kept, cut = {}, [], [], 0, 0, 0
    for s in some:
        often = [falls(s, q, rng) * s.counts for q in QS]
        ends, first = np.array(s.ends), s.first[s.ends]
        by_luck = [(x * s.first).sum() / x.sum() for x in often]
        row = np.array([first.sum(), len(ends), *(len(ends) * np.array(by_luck))])
        hand = hands.get(s.tablet, "-")
        lots[lot] = lots.get(lot := s.tablet if hand == "-" else f"hand {hand}", 0) + row
        each += [by_luck[0]] * len(ends)
        words = ~np.array(s.amount)
        if (rest := words[ends]).any():
            each2 += [(often[0] * s.first * words).sum() / (often[0] * words).sum()] * int(rest.sum())
            first2 += int((first & rest).sum())
        whole = np.array(s.piece)[ends] == ends
        kept, cut = kept + int((whole & first).sum()), cut + int((~whole & first).sum())
    rows = np.array([*lots.values()])
    total, drawn = rows.sum(0), draws(rows)
    f, f0, w = total[0] / total[1], total[2] / total[1], kept / total[1]
    low, high, p = float(drawn[int(0.025 * DRAWS)]), float(drawn[int(0.975 * DRAWS)]), tail(int(total[0]), each)
    good = p < 0.01 and low > 0.25 and w > f0 and cut / total[1] <= 0.2
    label = {"label": "KEPT_WHOLE" if good else "CARELESS" if high < 0.25 else "OPEN"}
    return {"line ends": int(total[1]), "sides": len(some), "tablets": len({s.tablet for s in some}),
            "F": round(float(f), 4), "F0": round(float(f0), 4), "W": round(float(w), 4), "p": round(p, 6),
            "q": round(float(q_of(total[None])[0]), 4), "low": round(low, 4), "high": round(high, 4),
            "p without the amounts": round(tail(first2, each2), 4), **(label if some[0].site == PLACE else {})}


def second_count() -> dict:
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    some = [s for k, r in corpus.items() if r["support"] in TABLETS and (s := read(k, r))]
    parts = {PLACE: lambda x: x == PLACE, "Zakros": lambda x: x == "Zakros",
             "all other places": lambda x: x not in (PLACE, "Zakros")}
    return {name: count([s for s in some if there(s.site)], np.random.default_rng(SEED))
            for name, there in parts.items()}


def results_lines(found: dict) -> list:
    out = ["R787, COUNTED A SECOND TIME, by a program written from the registration alone (post hoc)", ""]
    for where, x in found.items():
        out += ["{}: {line ends} line ends on {sides} sides of {tablets} tablets".format(where, **x),
                "   F {F:.3f}, F0 {F0:.3f}, W {W:.3f}; p for q = 0 {p:.6f}".format(**x),
                "   q {q:.2f}, 95% {low:.3f} to {high:.3f}".format(**x),
                f"   without the line ends at an amount p {x['p without the amounts']:.4f}"]
        out += [f"   by the rule of the registration: {x['label']}"] if "label" in x else []
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    OUT_RESULTS.write_bytes(("\n".join(results_lines(second_count())) + "\n").encode("utf-8"))
    print(OUT_RESULTS.read_text(encoding="utf-8"))
