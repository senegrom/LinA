"""
R773 (registered: docs/R773_ROUND_WHOLES_REGISTRATION.md): WERE ROUND WHOLES DIVIDED, AND DO ROUND AMOUNTS STAND
TOGETHER?
======================================================================================================================

Why. The scribe of the flocks of Knossos wrote rams, ewes and missing sheep in irregular numbers that add up to round
ones, because every flock had a set size. And in Linear B round and irregular amounts keep apart by tablet: herds and
postings are round, counted people are not. Here the same two questions are put to the amounts of Linear A. There are
two answers, and neither hides the other. Neither tells whether an amount was planned or counted: in Linear B the tax
of Pylos is irregular and the herds are round.

WHAT IS READ. The rows with a number on tablets and bars and what they are about, by the project's own readers (R750,
R755, R490). A heading gives its goods to the rows below it.
- Totals (KU-RO, PO-TO-KU-RO and what goes on with one, KU-RA on ZA 20 and ARKH 2) and rows with KI-RO, wherever it
  stands in them, are no entries.
- An amount is damaged if a lost sign stands in it or directly before or behind it; a damaged word beside it is no
  matter.
- An amount has a fraction if a sign for one stands behind it. Such amounts count in neither question.
- A row has lost its number if it has none and breaks off where the number would stand, unless the next row is a
  number by itself. If no sign in it says what it is about, it may belong to any list of its side.
- Goods whose sign is not understood count as "no known sign"; vessels, hides and all other signs that are understood
  are one kind, "other signs". What is broken off is not guessed.
- HT 9a and HT 9b are sides of one tablet; the pieces called HT 154 are not.

FIRST QUESTION. A list is the amounts of one kind of goods on one side of a tablet: two or more, none damaged, none
with a fraction, one of them ten or more. Left out are all tablets with KU-RO on any side, the tablets known before,
and every list that may have an entry which has lost its number. What counts are the irregular amounts, those that are
no multiples of ten: there must be two or more of them, and not all may be multiples of five (15 + 25 = 40 says
nothing).
    s   in how many lists they add up to a multiple of ten
    c   the same if their last digits are dealt anew among these lists, those of amounts under ten by themselves and
        the others by themselves, the mean of 9,999 deals; a deal that makes a list of fives alone is made again
    p   the share of these deals, with the true lists as one more, that give s or more
        ROUND_WHOLES    p < 0.01
        NOT_THE_RULE    p >= 0.01, and s so low that at most 5 of 100 made-up archives in which half of the lists are
                        parts of round wholes give as few (`line` in reports/r773/known_cases.json)
        OPEN            the rest

SECOND QUESTION. The undamaged amounts of ten or more without a fraction, each different one of a tablet once, on the
tablets with two or more of them.
    W   how often two amounts of one tablet are alike, both multiples of ten or both not; every amount weighs the same
    C   the mean of W if the numbers are dealt anew inside the classes of size and the places, so that none stands
        twice on a tablet, 9,999 times
    E = (W - C) / (1 - C): 0 as dealt, 1 if all amounts of a tablet are alike
    p   the share of the deals, with the true tablets as one more, that give W or more
three times: as said; dealt inside one kind of goods as well; and as said, but without the tablets of which something
was known before (all with KU-RO, and the eight of KNOWN_BEFORE).
        TOGETHER                p < 0.01 in both dealings, and p < 0.05 without the tablets known before
        TOGETHER_OR_BY_GOODS    p < 0.01 in the first dealing alone, and p < 0.05 without the tablets known before
        NOT_SEEN                p >= 0.01 in the first dealing, and E < 0.15
        OPEN                    the rest
The lines hold for the numbers as they are, not as they are printed.

BESIDE IT, without weight and without a label: the sums by the other rules for a list and over a whole side, and the
written totals; the second count with other weights, with fractions, without KU-RO's tablets, at Haghia Triada alone,
for multiples of five, where no known sign stands, and without the tablets of any one hand. After all this the lists
and the tablets by name.

THE KNOWN CASES (--known-case) are made-up archives, that is the tablets of Linear A with all amounts drawn anew, and
samples of Linear B. For these two local copies are needed that are not in the repository: LINA_LINEARB_JS, the file
LinearBInscriptions.js of linearb.xyz, and LINA_R772_DAMOS, the folder with the search results of DAMOS (Oslo).

THE BAN. Before the registered run nobody counts, lists or looks at how round the amounts of single tablets of Linear
A are, or whether a list adds up to a multiple of ten. Without --registered the program reads the corpus only through
by_lot(), which draws another last digit for every number before anything is counted.

Usage: r773_round_wholes.py --registered              checks the hashes of the registration, counts, writes the
                                                      report; only once
       r773_round_wholes.py --selftest                the reader, both counts, the labels and the sentences on cases
                                                      with a known answer
       r773_round_wholes.py --known-case [part ..]    all parts (about an hour) or those named: shape, made_up,
                                                      first_b, second_b, or one row of a part, as made_up:3
Standard library only. Without one of the three it counts nothing and says so.
"""
from __future__ import annotations

import collections
import csv
import functools
import hashlib
import importlib.util
import itertools
import json
import math
import os
import random
import re
import statistics
import sys
import unicodedata
from fractions import Fraction
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
REGISTRATION = ROOT / "docs" / "R773_ROUND_WHOLES_REGISTRATION.md"
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
HANDS_TSV = ROOT / "reports" / "r772" / "hands.tsv"
FOLDER = ROOT / "reports" / "r773"
KNOWN_JSON, OUT_JSON = FOLDER / "known_cases.json", FOLDER / "round_wholes.json"
OUT_RESULTS = ROOT / "analysis" / "r773_round_wholes_results.txt"
SEED, DEALS = 773, 9999
SIDE_DEALS = 999                                                 # for the counts beside the second one
LINE, LOOSE, SMALL = 0.01, 0.05, 0.15                            # for p; for p without the known tablets; for E
OPEN = "OPEN"
FIRST = ROUND_WHOLES, NOT_THE_RULE, _ = "ROUND_WHOLES", "NOT_THE_RULE", OPEN
SECOND = TOGETHER, BY_GOODS, NOT_SEEN, _ = "TOGETHER", "TOGETHER_OR_BY_GOODS", "NOT_SEEN", OPEN
HT = "Haghia Triada"
# tablets of which something was known from print or from earlier rounds; those with KU-RO come to them
KNOWN_BEFORE = re.compile(r"HT(11|31|37|86|95|118|123|146)(\+.*)?")

# what the registration holds by its hash: the files of this round, the corpus, and what the program takes from others
OWN = ("analysis/r773_round_wholes.py", "tests/test_r773_round_wholes.py", "reports/r773/known_cases.json")
READERS = ("analysis/r750_short_paper_numbers.py", "analysis/r755_counted_or_measured.py",
           "analysis/r490_decipherment_scorecard.py", "analysis/r747_headline_claims_reread.py")
PINNED = (*OWN, "data/corpus_2026_12_25/linear_a_2026_12_25.json", "reports/r772/hands.tsv", *READERS)
BAN = ("R773: nobody counts how round the amounts of Linear A's tablets are, or whether a list adds up to a multiple "
       "of ten, but in the one registered run; nothing was counted.")


# ----------------------------------------------------------------------------------------- the amounts on the tablets
LOST, RULED = "\U0001076b", "\N{EM DASH}"
TOTALS = ("KU-RO", "PO-TO-KU-RO", "KU-RA")                     # KU-RA is KU-RO but for a vowel (R760)
NO_SIGN = "no known sign"
CLASSES = ((10, "under 10"), (20, "10-19"), (50, "20-49"), (100, "50-99"), (math.inf, "100+"))


class Amount(NamedTuple):
    n: int                                             # the whole number; 0 if a sign for a fraction stands by itself
    part: str                                          # the sign for a fraction behind it, or ""
    whole: bool                                        # no lost sign in it or directly beside it


class Row(NamedTuple):
    kind: str                                          # entry; rest: with KI-RO; total; torn: its number is lost;
    goods: str | None                                  # lost: nothing can be read; line: a ruled line
    amounts: tuple = ()                                # goods of a total: its word; of a torn row: None if not known


class Side(NamedTuple):
    tablet: str
    place: str
    total: bool                                        # KU-RO stands on this side
    rows: tuple


class ByLot(dict):
    """A corpus whose amounts have been drawn by lot; by_lot() makes it."""


def size_class(n: int) -> str:
    return next(name for end, name in CLASSES if n < end)


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@functools.cache
def readers() -> tuple:
    """The project's readers of rows and signs (R750), of the kinds of goods (R755) and of numbers (R490)"""
    r750 = _load("r750_for_r773", READERS[0])
    return r750, _load("r755_for_r773", READERS[1]), r750.r747._load("r490_for_r773", READERS[2])


def tablet_of(record: str) -> str:
    """HT9a and HT9b are sides of HT 9; the pieces called HT 154a to n are no sides of one tablet."""
    return record if record.startswith("HT154") else re.sub(r"(?<=\d)[a-d]$", "", record)


def rows_with_marks(record: dict) -> list:
    """The rows of a record as [(token, glyphs)] with their lost signs and dividers; None stands for a ruled line"""
    out = [[]]
    for token, glyphs in zip(record["transliteratedWords"], record["words"]):
        if token == "\n":
            out.append([])
        elif token == RULED:
            out += [None, []]
        else:
            out[-1].append((token, glyphs))
    return [row for row in out if row is None or row]


def gone(token: str, glyphs: str) -> bool:
    """Whether nothing stands here but a break"""
    return bool(token) and (set(token) <= {LOST} or token in ("[", "]") or bool(glyphs) and set(glyphs) <= {LOST})


def amounts_in(row: list, is_number) -> tuple:
    """The amounts of a row; a sign for a fraction belongs to the whole number before it"""
    out, none = [], ("", "")
    for k, (token, glyphs) in enumerate(row):
        if not is_number(token):
            continue
        before, after = row[k - 1] if k else none, row[k + 1] if k + 1 < len(row) else none
        if not token.isdecimal():
            if not is_number(before[0]):
                out.append(Amount(0, token, True))
            continue
        part = after[0] if is_number(after[0]) and not after[0].isdecimal() and not gone(*after) else ""
        torn = (LOST in glyphs or gone(*before) or gone(*after) or after[1][:1] == LOST
                or bool(re.search(r"[\[\]]", after[0])))
        out.append(Amount(int(token), part, not torn))
    return tuple(out)


def rows_of(record: dict, tools: tuple, signs) -> tuple:
    """The rows of one side; counted() of R750 says which of them are entries and what these are about."""
    r750, r755, r490 = tools
    is_number = lambda token: r490.is_numeral(token) and not r490.is_structural(token)
    said = {i: sign for i, _, sign, _ in r750.counted(record, r490, signs)}
    goods = lambda sign: r755.kind_of(sign)[1] if sign else None
    words = lambda row: [token for token, _ in row or [] if not r490.is_structural(token)]
    rows, out, i = rows_with_marks(record), [], -1
    for k, row in enumerate(rows):
        text = words(row)
        if row is None:
            out.append(Row("line", None))
        elif not text:
            out += [Row("lost", None)] if any(LOST in token + glyphs for token, glyphs in row) else []
        else:
            i += 1
            if any(map(is_number, text)):
                kind = "total" if i not in said or text[0] == "KU-RA" else "rest" if "KI-RO" in text else "entry"
                about = goods(said[i]) or NO_SIGN if kind == "entry" else text[0] if text[0] in TOTALS else None
                out.append(Row(kind, about, amounts_in(row, is_number)))
            elif row[-1][0].endswith((LOST, "[")) or row[-1][1].endswith(LOST):
                after = words(rows[k + 1]) if k + 1 < len(rows) else []
                if not after or not all(map(is_number, after)):               # else its number stands in the next row
                    out.append(Row("torn", goods(next(filter(signs.known, text), None))))
    return tuple(out)


def read(corpus: dict, registered: bool = False) -> dict:
    """{side: its rows} of the tablets and bars. The real corpus, which is told by its size, is refused but in the
    registered run or with its amounts drawn by lot."""
    if len(corpus) > 1000 and not (registered or isinstance(corpus, ByLot)):
        raise SystemExit(BAN)
    tools = readers()
    r750, _, r490 = tools
    layer = r750.prepared(corpus, r490)
    signs = r750.Signs(layer, r490)
    total = lambda rec: any("KU-RO" in t or t == "KU-RA" for t in rec["transliteratedWords"])
    return {name: Side(tablet_of(name), rec["site"], total(rec), rows_of(rec, tools, signs))
            for name, rec in layer.items() if rec["support"] in r750.TABLETS}


# --------------------------------------------------------------------------- the first question: lists and their sums
AS_DESIGNED, NO_TOTAL, MAIN, STRICT = range(4)
RULES = {AS_DESIGNED: "KU-RO on the same side alone keeps a list out, and fives count",
         NO_TOTAL: "no KU-RO on the tablet, no tablet known before, no list of fives alone",
         MAIN: "and no entry that has lost its number", STRICT: "and no line that is lost altogether"}


def with_totals(sides: dict) -> set:
    """The tablets with KU-RO on any side"""
    return {side.tablet for side in sides.values() if side.total}


def lists_of(sides: dict, rule: int = MAIN, whole_side: bool = False) -> dict:
    """{(side, goods): its amounts} of the lists that a rule lets pass: the amounts of one kind of goods on one side
    (or all amounts of a side), two or more, none damaged, none with a fraction, one of them ten or more"""
    out, aside = {}, seen_before(sides)
    missing = {MAIN: ("torn",), STRICT: ("torn", "lost")}.get(rule, ())
    for name, side in sides.items():
        if side.total or rule > AS_DESIGNED and side.tablet in aside:
            continue
        of = collections.defaultdict(list)
        for row in side.rows:
            if row.kind == "entry":
                of["all goods" if whole_side else row.goods] += row.amounts
        for goods, some in of.items():
            torn = any(row.kind in missing and (whole_side or row.goods in (None, goods)) for row in side.rows)
            if len(some) > 1 and all(a.whole and not a.part for a in some) and max(a.n for a in some) > 9 and not torn:
                out[name, goods] = [a.n for a in some]
    return out


def irregular(numbers: list, fives: bool = False) -> list | None:
    """The amounts of a list that count: those that are no multiples of ten, if there are two or more of them and not
    all are multiples of five (with `fives` that is no matter)"""
    some = [n for n in numbers if n % 10]
    return some if len(some) > 1 and (fives or any(n % 5 for n in some)) else None


def dealt_among(lists: list, rng: random.Random, deals: int, fives: bool = False, size=lambda n: n > 9):
    """Yields the last digits of the lists, dealt anew among them, `deals` times: those of amounts under ten by
    themselves and the others by themselves (or inside other classes of `size`). A deal that makes a list of fives
    alone is made again, since such a list does not count (but with `fives`)."""
    digits, at = [[n % 10 for n in v] for v in lists], collections.defaultdict(list)
    for i, v in enumerate(lists):
        for j, n in enumerate(v):
            at[size(n)].append((i, j))
    pools = [(places, [digits[i][j] for i, j in places]) for places in at.values()]
    while deals:
        for places, pool in pools:
            rng.shuffle(pool)
            for (i, j), digit in zip(places, pool):
                digits[i][j] = digit
        if fives or all(set(v) != {5} for v in digits):
            deals -= 1
            yield digits


def against(seen: int, dealt: list) -> dict:
    """The mean of the deals, and p with what was seen as one deal more"""
    return {"by_chance": round(sum(dealt) / len(dealt), 3) if dealt else 0.0,
            "p": (1 + sum(x >= seen for x in dealt)) / (len(dealt) + 1)}


def tens(lists: list) -> int:
    """How many of them add up to a multiple of ten"""
    return sum(sum(v) % 10 == 0 for v in lists)


def adding_up(lists: list, rng: random.Random, deals: int = DEALS, fives: bool = False) -> dict:
    """In how many lists the irregular amounts add up to a multiple of ten, in how many by chance, and p"""
    some = [v for numbers in lists if (v := irregular(numbers, fives))]
    seen = tens(some)
    return {"lists": len(some), "tens": seen,
            **against(seen, [tens(v) for v in dealt_among(some, rng, deals if some else 0, fives)])}


def first_label(found: dict, line: dict) -> str:
    """line: {number of lists: the most sums with which half of the lists can hardly be parts of round wholes}"""
    if found["p"] < LINE:
        return ROUND_WHOLES
    return NOT_THE_RULE if found["tens"] <= line.get(found["lists"], -1) else OPEN


def written_totals(sides: dict, rng: random.Random, deals: int = DEALS) -> dict:
    """KU-RO's numbers (ten or more, undamaged, without a fraction) with entries above them, back to a ruled line or
    another total: how many are multiples of ten, and how many sums of the entries are if these are dealt anew among
    the lists inside the classes of size"""
    totals, lists = [], []
    for side in sides.values():
        since = []
        for row in side.rows:
            if row.kind == "entry":
                since += [a.n for a in row.amounts if a.n]
            elif row.kind in ("total", "line"):
                a = row.amounts[0] if len(row.amounts) == 1 else Amount(0, "", False)
                if row.goods == TOTALS[0] and since and a.n > 9 and a.whole and not a.part:
                    totals.append(a.n)
                    lists.append(since)
                since = []
    seen = sum(n % 10 == 0 for n in totals)
    return {"totals": len(totals), "tens": seen,
            **against(seen, [tens(v) for v in dealt_among(lists, rng, deals if lists else 0, True, size_class)])}


# --------------------------------------------------------------------- the second question: round amounts on one tablet
BURN, PER = 20, 2                                      # of the long chain in dealt_by_exchange()


class Mark(NamedTuple):
    number: tuple                                      # the amount: its whole number and its fraction
    round: bool
    size: str
    place: str
    goods: str


def tablets_of(sides: dict, fractions: bool = False, step: int = 10, keep=lambda side, row: True) -> dict:
    """{tablet: its different amounts of ten or more} of the tablets with two or more; none is damaged, none has a
    fraction (with `fractions` those count too and are not round)"""
    out = collections.defaultdict(dict)
    for side in sides.values():
        for row in side.rows:
            if row.kind == "entry" and keep(side, row):
                for a in row.amounts:
                    if a.n > 9 and a.whole and (fractions or not a.part):
                        out[side.tablet].setdefault((a.n, a.part), Mark(
                            (a.n, a.part), a.n % step == 0 and not a.part, size_class(a.n), side.place, row.goods))
    return {tablet: list(some.values()) for tablet, some in out.items() if len(some) > 1}


def dealt_by_exchange(numbers: list, at: list, groups: list, rng: random.Random, deals: int):
    """Yields the numbers dealt anew, `deals` times: one long chain in which two of one group change places if each is
    new to the tablet to which it comes, so that no number ever stands twice on a tablet. at: the tablet of each."""
    now, on, lot = list(numbers), collections.defaultdict(set), rng.random
    for t, x in zip(at, now):
        on[t].add(x)
    for deal in range(-BURN, deals):
        for g in groups:
            m = len(g)
            for _ in range(PER * m):
                a, b = g[int(lot() * m)], g[int(lot() * m)]
                x, y, s, t = now[a], now[b], at[a], at[b]
                if x != y and s != t and y not in on[s] and x not in on[t]:
                    now[a], now[b] = y, x
                    on[s].remove(x)
                    on[s].add(y)
                    on[t].remove(y)
                    on[t].add(x)
        if deal >= 0:
            yield now


# what one pair of like amounts weighs on a tablet with k amounts, if every amount, every pair or every tablet is to
# weigh the same; the first is the one that counts
WEIGHTS = {"every amount": lambda k: Fraction(1, k - 1), "every pair of amounts": lambda k: Fraction(1),
           "every tablet": lambda k: Fraction(1, k * (k - 1))}


def together(tablets: list, rng: random.Random, deals: int = DEALS, goods: bool = False, others: bool = False,
             enough: float | None = None) -> dict:
    """W, C, E and p, dealt inside size and place (and one kind of goods); with `others` for the other two weights as
    well. `enough`: it stops after 199 deals if p cannot fall below this line any more."""
    marks, sizes = [(t, m) for t, some in enumerate(tablets) for m in some], [len(some) for some in tablets]
    codes = {x: i for i, x in enumerate(sorted({(m.number, m.round) for _, m in marks}))}
    is_round, at = [x[1] for x in codes], [t for t, _ in marks]
    numbers, groups, scales = [codes[m.number, m.round] for _, m in marks], collections.defaultdict(list), []
    for i, (_, m) in enumerate(marks):
        groups[m.size, m.place, m.goods if goods else None].append(i)
    for weigh in list(WEIGHTS.values())[:None if others else 1]:
        unit = math.lcm(*(weigh(k).denominator for k in sizes))                    # so all is counted in whole numbers
        of = {k: [int(unit * weigh(k)) * (r * (r - 1) + (k - r) * (k - r - 1)) for r in range(k + 1)] for k in sizes}
        scales.append(([of[k] for k in sizes], sum(of[k][0] for k in sizes)))

    def alike(now: list) -> list:
        r = [0] * len(sizes)
        for t, x in zip(at, now):
            r[t] += is_round[x]
        return [sum(table[t][n] for t, n in enumerate(r)) for table, _ in scales]

    seen, dealt, as_high = alike(numbers), [], 0
    for now in dealt_by_exchange(numbers, at, list(groups.values()), rng, deals if marks else 0):
        dealt.append(alike(now))
        as_high += dealt[-1][0] >= seen[0]
        if enough and len(dealt) > 198 and 1 + as_high >= enough * (deals + 1):
            break

    def values(j: int) -> dict:
        w, some, whole = seen[j], [x[j] for x in dealt], scales[j][1]
        c = sum(some) / len(some) if some else w
        return {"W": round(w / whole, 9) if whole else 0.0, "C": round(c / whole, 9) if whole else 0.0,
                "E": round((w - c) / (whole - c), 9) if c < whole else 0.0, "p": against(w, some)["p"]}

    return {"tablets": len(tablets), "amounts": len(marks), "round": sum(m.round for _, m in marks), **values(0),
            **({"other_weights": {name: values(j) for j, name in enumerate(WEIGHTS) if j}} if others else {})}


def seen_before(sides: dict) -> set:
    """The tablets known before, and all with KU-RO, whose totals were counted in an earlier round"""
    return with_totals(sides) | {side.tablet for side in sides.values() if KNOWN_BEFORE.fullmatch(side.tablet)}


def second_label(first: dict, goods: dict, unseen: dict) -> str:
    """first: dealt inside size and place; goods: inside the goods too; unseen: as first, without the tablets known
    before"""
    if first["p"] < LINE:
        return OPEN if unseen["p"] >= LOOSE else BY_GOODS if goods["p"] >= LINE else TOGETHER
    return NOT_SEEN if first["E"] < SMALL else OPEN


# ----------------------------------------------------------------------------------------------- the registered count
def hands() -> dict:
    """{(list, place, hand): its tablets}: the hands of Haghia Triada after Militello and after GORILA V, those of the
    other places after GORILA V (reports/r772/hands.tsv)"""
    out = collections.defaultdict(set)
    with HANDS_TSV.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t"):
            for who, name in (("militello", "Militello"), ("gorila5", "GORILA V")):
                for hand in r[who].replace("?", "").split("+") if r[who] != "-" else ():
                    out[name, r["site"], hand].add(r["tablet"])
    return dict(out)


def count_all(corpus: dict, line: dict, registered: bool = False, deals: int = DEALS) -> dict:
    """All that the registered run finds"""
    sides, rng = read(corpus, registered), random.Random(SEED)
    lists, tablets, before, totals = lists_of(sides), tablets_of(sides), seen_before(sides), with_totals(sides)
    sums = lambda some, fives=False: adding_up(list(some.values()), rng, deals, fives)
    pairs = lambda some, n=deals, **more: together(list(some.values()), rng, n, **more)
    side_count = lambda some: pairs(some, min(deals, SIDE_DEALS))
    but = lambda some: {t: v for t, v in tablets.items() if t not in some}
    first, second = sums(lists), pairs(tablets, others=True)
    goods, unseen = pairs(tablets, goods=True), pairs(but(before))
    left = {f"hand {hand} ({place}; {who})": side_count(but(some))
            for (who, place, hand), some in hands().items() if some & tablets.keys()}
    order = sorted(left, key=lambda who: (left[who]["E"], who))
    return {
        "first": {"lists_that_pass": len(lists), **first, "label": first_label(first, line)},
        "second": {"all": second, "inside_goods": goods, "not_known_before": unseen,
                   "label": second_label(second, goods, unseen)},
        "beside_the_first": {**{RULES[rule]: sums(lists_of(sides, rule), rule == AS_DESIGNED)
                                for rule in (AS_DESIGNED, NO_TOTAL, STRICT)},
                             "a whole side, whatever the goods": sums(lists_of(sides, whole_side=True))},
        "written_totals": written_totals(sides, rng, deals),
        "beside_the_second": {
            "with fractions, which are not round": side_count(tablets_of(sides, fractions=True)),
            "without the tablets with KU-RO": side_count(but(totals)),
            "Haghia Triada alone": side_count(tablets_of(sides, keep=lambda side, row: side.place == HT)),
            "multiples of five instead of ten": side_count(tablets_of(sides, step=5)),
            "where no known sign stands": side_count(tablets_of(sides, keep=lambda side, row: row.goods == NO_SIGN))},
        "each_hand_left_out": {k: {"without": who, **left[who]} for k, who in (
            ("lowest", order[0]), ("highest", order[-1]))} if order else {},
        "lists": {f"{side} ({goods})": v for (side, goods), n in lists.items() if (v := irregular(n))},
        "tablets": {t: [sum(m.round for m in v), len(v)] for t, v in tablets.items() if len(v) > 2}}


# ----------------------------------------------------------------------------------------------- what will be written
# The numbers come from the run and from known_cases.json. For each question a long text (at most 160 words) for the
# report and docs/REEVALUATION_2026_09.md, whose beginning is the same for every outcome, and a short one (at most 40
# words) for PAPER.md. OPEN of the second question can come in two ways and has a text for each.
STILL_OPEN = "OPEN, because of the tablets known before"
LONG_FIRST = ("The flocks of Knossos had round sizes: their irregular numbers (no multiples of ten) add up to a "
              "multiple of ten on {fl_s} of {fl_n} tablets, by chance on {fl_c}; in all lists of Knossos and Pylos but "
              "those of sheep at Knossos it is {ot_s} of {ot_n}, by chance {ot_c}. In {s} of {n} lists of Linear A "
              "(one kind of goods on one side, undamaged, no fraction, no written total, two irregular amounts or "
              "more) these add up to a multiple of ten. Dealt anew they do so in {c}, and as many or more come in {p} "
              "of 10,000 trials. ")
FIRST_SENTENCES = {
    ROUND_WHOLES: "So some of these lists look like round wholes that were divided. Whether the whole was a set size, "
                  "a stock or a due, the count cannot tell, nor which of the lists come by chance.",
    NOT_THE_RULE: "If half of the lists were parts of round wholes, so few would come in at most 5 of 100 made-up "
                  "archives. So that was not the rule in lists without a written total (of 20 known totals 9 are "
                  "round). Single cases are not excluded, and some lists may have lost a line.",
    OPEN: "That excludes neither luck nor that half of the lists are parts of round wholes."}
IRREGULAR = ("In {s} of {n} lists of Linear A the irregular amounts (no multiples of ten) add up to a multiple of "
             "ten, by chance in {c}")
FIRST_SHORT = {
    ROUND_WHOLES: IRREGULAR + ": as if round wholes had been divided, as in the flocks of Knossos.",
    NOT_THE_RULE: "In {s} of {n} lists without a total Linear A's irregular amounts (not round) add up to a multiple "
                  "of ten, by chance in {c}. So dividing round wholes, as in the flocks of Knossos, was not the rule "
                  "there.",
    OPEN: "Whether Linear A's irregular amounts are parts of round wholes, as with the flocks of Knossos, is open: in "
          "{s} of {n} lists they add up to a multiple of ten, by chance in {c}."}
LONG_SECOND = ("Of two different amounts on one tablet of Linear A (ten or more, undamaged, without a fraction) both "
               "are multiples of ten or both are not in {W} of 100 cases. Dealt anew among the tablets of each place, "
               "inside classes of size, it is {C}, and as much or more comes in {p} of 10,000 trials ({tablets} "
               "tablets, {amounts} amounts; every amount weighs the same). At Knossos, without the flocks, it is "
               "{kn_W} and {kn_C}, at Pylos {py_W} and {py_C}, without two of its scribes {two_W} and {two_C}. ")
SECOND_SENTENCES = {
    TOGETHER: "So round amounts tend to stand together, inside one kind of goods too, and without the tablets known "
              "before. Why, the count cannot tell: kinds of lists, habits of scribes, goods without a known sign and "
              "divided round wholes look alike.",
    BY_GOODS: "So round amounts tend to stand together, also without the tablets known before. Dealt inside one kind "
              "of goods too, as much or more comes in {p_goods} of 10,000 trials, and under 100 was needed: the goods "
              "may be the reason, or too few amounts are left.",
    NOT_SEEN: "So round and irregular amounts are not seen to keep apart. A weak difference would not show: if the "
              "amounts of half of the tablets were tens in 75 of 100 cases and those of the other half in 30, this "
              "outcome would still come in {weak} of 100 archives.",
    OPEN: "That is too little to exclude luck and too much to say that nothing is seen.",
    STILL_OPEN: "But without the tablets of which something was known before it is {W_unseen} and {C_unseen}, and as "
                "much or more comes in {p_unseen} of 10,000 trials, where under 500 was needed. So the question stays "
                "open."}
ALIKE = ("two amounts of one tablet (ten or more) are alike, both multiples of ten or both not, in {W} of 100 cases, "
         "by chance in {C}. ")
APART = "two of one tablet, ten or more, are alike in {W} of 100 cases, by chance in {C}"
SECOND_SHORT = {
    TOGETHER: "In Linear A round amounts tend to stand together: " + ALIKE + "The reason stays open.",
    BY_GOODS: "In Linear A " + ALIKE + "Inside one kind of goods this cannot be shown.",
    NOT_SEEN: "In Linear A round (multiples of ten) and irregular amounts are not seen to keep apart: " + APART
              + ". A weak difference would not show.",
    OPEN: "Whether round (multiples of ten) and irregular amounts of Linear A keep apart cannot be told: " + APART
          + ", too little to exclude luck.",
    STILL_OPEN: "Whether round (multiples of ten) and irregular amounts of Linear A keep apart stays open: " + APART
                + ", but not surely without tablets known before."}


def of_100(x: float) -> str:
    return f"{100 * x:.0f}"


def about(x: float) -> str:
    """A number of lists by chance: with one decimal, from ten on without"""
    return f"{x:.0f}" if x >= 9.95 else f"{x:.1f}"


def quoted(known: dict) -> dict:
    """What the sentences take from the known cases"""
    row = lambda part, case: next(r for r in known[part]["rows"] if r["case"] == case)
    flocks, other = known["linear_b"][FLOCKS_NAME], known["linear_b"][OTHERS_NAME]
    kn, py, two = row("second_b", KNOSSOS), row("second_b", PYLOS), row("second_b", "Pylos without both")
    return {"fl_s": flocks["tens"], "fl_n": flocks["lists"], "fl_c": about(flocks["by_chance"]),
            "ot_s": other["tens"], "ot_n": other["lists"], "ot_c": about(other["by_chance"]),
            "kn_W": of_100(kn["W"]), "kn_C": of_100(kn["C"]), "py_W": of_100(py["W"]), "py_C": of_100(py["C"]),
            "two_W": of_100(two["W"]), "two_C": of_100(two["C"]),
            "weak": f"{row('made_up', WEAK)['second'][NOT_SEEN]:.0f}"}


def for_the_sentences(d: dict) -> tuple:
    """The numbers of the run for the sentences, for each question by itself"""
    x, y, trials = d["first"], d["second"], lambda p: f"{round(p * (DEALS + 1)):,}"
    both, unseen = y["all"], y["not_known_before"]
    return ({"s": x["tens"], "n": x["lists"], "c": about(x["by_chance"]), "p": trials(x["p"])},
            {"W": of_100(both["W"]), "C": of_100(both["C"]), "p": trials(both["p"]), "tablets": both["tablets"],
             "amounts": both["amounts"], "p_goods": trials(y["inside_goods"]["p"]), "W_unseen": of_100(unseen["W"]),
             "C_unseen": of_100(unseen["C"]), "p_unseen": trials(unseen["p"])})


def texts(d: dict, known: dict) -> dict:
    """The sentences that the registration has for this outcome, with their numbers"""
    (first, second), said, one, two = for_the_sentences(d), quoted(known), d["first"]["label"], d["second"]["label"]
    if two == OPEN and d["second"]["all"]["p"] < LINE:
        two = STILL_OPEN
    return {"first": (LONG_FIRST + FIRST_SENTENCES[one]).format(**said, **first),
            "first_in_the_paper": FIRST_SHORT[one].format(**first),
            "second": (LONG_SECOND + SECOND_SENTENCES[two]).format(**said, **second),
            "second_in_the_paper": SECOND_SHORT[two].format(**second)}


# ------------------------------------------------------------------------------- the known cases: amounts of Linear B
SMALLER = set("TVZSLMNPQ")                                                                    # the smaller measures
TOTALS_OF_B = set("to-so to-sa to-so-de to-sa-de to-so-ne to-sa-ne to-so-pa to-sa-pa ku-su-to-ro-qa ku-su-to-qa "
                  "ku-su-pa to-sa-pa-ta".split())
GOODS_OF_B = {name: re.compile(pattern) for name, pattern in {
    "sheep": r"OVIS", "animals": r"CAP|BOS|SUS|EQU", "people": r"VIR|MUL", "wool": r"LANA", "flax": r"SA",
    "cloth": r"TELA|\*146|\*16\d|\*158|TUN", "grain": r"GRA|HORD|FAR", "figs": r"NI", "olives": r"OLIV",
    "oil": r"OLE", "wine": r"VIN", "spices": r"CYP|AROM|CROC|PYC|KO"}.items()}
FLOCKS = ("Db", "Dc", "Dd", "De", "Df", "Dg")          # Knossos: rams, ewes, old and missing sheep of one flock each
COAST = (519, 654, 656, 657, 661)                      # Pylos, An: men posted on the coast; one hand
ARMOUR = "Sh"                                          # Pylos: corslets, 20 + 10 or 22 + 12 plates; one hand


class Document(NamedTuple):
    site: str
    series: str
    number: int
    total: bool                                        # a word for a total stands on it
    torn: frozenset                                    # goods of rows that have lost their number; None: not known
    amounts: tuple                                     # (goods, Amount, whether it is one of a smaller measure)


def digital_text(path: Path) -> list:
    """[(label, lines)] of the documents of linearb.xyz; a line is a list of tokens"""
    text = re.search(r"new Map\(\s*(\[.*\])\s*\)", path.read_text(encoding="utf-8"), re.S)[1]
    out = []
    for _, record in json.loads(re.sub(r",(\s*[\]}])", r"\1", text)):
        lines = [[]]
        for token in record["transliteratedWords"]:
            if token == "\n":
                lines.append([])
            else:
                lines[-1].append(token.strip())
        out.append((record["label"], lines))
    return out


def without_hand(heading: str) -> str:
    return re.sub(r"\((\d+[a-z]?|-)\)", "", heading)


def doubts(folder: Path) -> dict:
    """{(place, number): [[(digits, doubtful, open to the left, open to the right)]]} from DAMOS's search results"""
    found = {}
    for path in sorted(folder.glob("[A-Z][A-Z]_*.json")):
        for hit in json.loads(path.read_text(encoding="utf-8"))["hits"]:
            some = found.setdefault(hit["itemid"], (hit["itemheading"].replace("\xa0", " "), []))[1]
            if hit["wordtype"] == "number":
                w = unicodedata.normalize("NFD", hit["wordcontent"])
                some.append((hit["pwid"], re.sub(r"\D", "", w), any(c in w for c in "\u0323?\u231e"),
                             w[:1] in "][", "[" in w))
    out = collections.defaultdict(list)
    for heading, some in found.values():
        if m := re.match(r"(\S+)\s+.*?\s*(\d+)\D*$", re.sub(r"\+.*", "", without_hand(heading))):
            out[m[1], int(m[2])].append([x[1:] for x in sorted(some)])
    return out


def goods_of_b(sign: str | None) -> str:
    head = re.split(r"[;:+(]", sign or "")[0]
    return next((name for name, pattern in GOODS_OF_B.items() if pattern.fullmatch(head)), head or NO_SIGN)


def entries_of_b(lines: list) -> tuple:
    """([entry], the goods of the rows that have lost their number, None if they are not known). An entry is {goods,
    words, n, small (its number is one of a smaller measure), parts (the smaller measures behind it), broken}."""
    out, torn, erased = [], set(), False
    for line in lines:
        tokens = [t for t in line if t and (t in "[]\u27e6\u27e7" or re.search(r"[A-Za-z0-9*]", t) and t != "X")]
        sign, words, small, now, waiting, gap = None, [], False, None, None, False
        for i, t in enumerate(tokens):
            if t in "\u27e6\u27e7":                                                 # written over something erased
                erased = t == "\u27e6"
            elif t.isdecimal():
                beside = i > 0 and tokens[i - 1] == "]", tokens[i + 1:i + 2] == ["["]
                if small and now:
                    now["parts"].append(int(t))
                    now["broken"] |= beside[1]
                else:
                    now = {"goods": goods_of_b(sign), "words": words, "n": int(t), "small": small, "parts": [],
                           "broken": any(beside) or erased}
                    out.append(now)
                    words = []
                small, waiting, gap = False, None, False
            elif t in SMALLER:
                small = True
            elif t in "[]":
                gap |= waiting is not None
                now = now if t == "]" else None
            else:
                now = None
                if re.fullmatch(r"[a-z][a-z0-9*]*", t):                      # a syllable beside a sign, or Latin
                    continue
                if gap and waiting == "sign":
                    torn.add(goods_of_b(sign))
                gap = False
                if "-" in t and re.search(r"[a-z]", t) and not re.search(r"[A-Z]{2}", t):
                    words, waiting = words + [t], "word"
                else:
                    sign, small, waiting = t, False, "sign"
        if gap:
            torn.add(goods_of_b(sign) if waiting == "sign" else None)
    return out, torn


def linear_b(text: Path, folder: Path) -> list:
    """The documents of Knossos and Pylos with their amounts, without totals: words, signs and breaks after
    linearb.xyz, doubtful digits after DAMOS, where both have the same numbers in the same order"""
    other, out = doubts(folder), []
    for label, lines in digital_text(text):
        m = re.match(r"(KN|PY)\s+([A-Z][a-z]?)?.*?\s*(\d+)\b", without_hand(label))
        entries, torn = entries_of_b(lines) if m else ((), ())
        if not entries:
            continue
        digits = [str(n) for e in entries for n in (e["n"], *e["parts"])]
        marks = next((d for d in other.get((m[1], int(m[3])), []) if [x[0] for x in d] == digits), None)
        amounts, k = [], 0
        for e in entries:
            some = marks[k:k + 1 + len(e["parts"])] if marks else []
            k += 1 + len(e["parts"])
            doubtful = any(x[1] or x[3] for x in some) or any(x[2] for x in some[:1])
            if not TOTALS_OF_B & set(e["words"]):
                amount = Amount(e["n"], "+" if e["parts"] else "", not e["broken"] and not doubtful)
                amounts.append((e["goods"], amount, e["small"]))
        out.append(Document(m[1], m[2] or "", int(m[3]), any(TOTALS_OF_B & set(e["words"]) for e in entries),
                            frozenset(torn), tuple(amounts)))
    return out


def lists_of_b(documents: list) -> list:
    """[(document, goods, amounts)] by the rule of lists_of(); a document has no sides here"""
    out = []
    for d in documents:
        of = collections.defaultdict(list)
        for goods, amount, small in () if d.total else d.amounts:
            of[goods].append((amount, small))
        out += [(d, goods, [a.n for a, _ in some]) for goods, some in of.items()
                if len(some) > 1 and all(a.whole and not a.part and not small for a, small in some)
                and max(a.n for a, _ in some) > 9 and not d.torn & {None, goods}]
    return out


def tablets_of_b(documents: list) -> list:
    """[(document, its different amounts of ten or more)] of the documents with two or more, as in tablets_of()"""
    out = []
    for d in documents:
        some = {}
        for goods, a, _ in d.amounts:
            if a.n > 9 and a.whole and not a.part:
                some.setdefault(a.n, Mark((a.n, ""), a.n % 10 == 0, size_class(a.n), "", goods))
        out += [(d, list(some.values()))] if len(some) > 1 else []
    return out


def is_flock(d: Document, goods: str = "sheep") -> bool:
    return d.site == "KN" and d.series in FLOCKS and goods == "sheep"


def other_sheep(d: Document, goods: str) -> bool:
    return d.site == "KN" and goods == "sheep" and d.series not in FLOCKS


def no_sheep(d: Document, goods: str) -> bool:
    return not is_flock(d, goods) and not other_sheep(d, goods)


is_coast, is_armour = (lambda d: d.series == "An" and d.number in COAST), (lambda d: d.series == ARMOUR)
FLOCKS_NAME, SHEEP_NAME, OTHERS_NAME = "the flocks of Knossos", "other sheep of Knossos", "all other lists"
KNOSSOS, PYLOS = "Knossos without the flocks", "Pylos"
FIRST_B = {                                                                # name: (which lists, which the other half)
    FLOCKS_NAME: (is_flock, None),
    "every other list a flock, the rest from all other lists": (is_flock, no_sheep),
    "the other lists of Knossos, with other sheep": (lambda d, goods: d.site == "KN" and not is_flock(d, goods), None),
    "the other lists of Knossos, without sheep": (lambda d, goods: d.site == "KN" and goods != "sheep", None),
    PYLOS: (lambda d, goods: d.site == "PY", None)}
SECOND_B = {
    KNOSSOS: lambda d: d.site == "KN" and d.series not in FLOCKS,
    "the flocks of Knossos alone": is_flock,
    PYLOS: lambda d: d.site == "PY",
    "Pylos without the armour tablets": lambda d: d.site == "PY" and not is_armour(d),
    "Pylos without the coast tablets": lambda d: d.site == "PY" and not is_coast(d),
    "Pylos without both": lambda d: d.site == "PY" and not is_armour(d) and not is_coast(d)}


# --------------------------------------------------------------------- the known cases: Linear A's tablets drawn by lot
def by_lot(corpus: dict, rng: random.Random) -> ByLot:
    """The corpus with another last digit, drawn by lot, in every number, so that nothing can be counted of the true
    ones. One amount of a tablet gets one new digit: it is still known which are the same. Breaks and fractions stay
    where they are, since they decide what is left out."""
    digits, out = {}, ByLot()
    for name, rec in corpus.items():
        tokens = list(rec["transliteratedWords"])
        for i, token in enumerate(tokens):
            if token.isdecimal():
                high, last = divmod(int(token), 10)
                key = tablet_of(name), high
                if key not in digits:                                            # 1 to 9 stay among themselves
                    digits[key] = rng.sample(range(10), 10) if high else [0, *rng.sample(range(1, 10), 9)]
                tokens[i] = str(10 * high + digits[key][last])
        glyphs = [re.sub("[\U00010107-\U00010133]+", "\U00010107", g) for g in rec["words"]]
        out[name] = {"site": rec["site"], "support": rec["support"], "transliteratedWords": tokens, "words": glyphs}
    return out


HIGH = {"under 10": (0, 0), "10-19": (1, 1), "20-49": (2, 4), "50-99": (5, 9), "100+": (10, 39)}   # without the units
HALF = .5                                              # so many of all amounts of ten or more are tens (R526)


def drawn(size: str, rng: random.Random, ten: float, five: bool = False) -> int:
    """A number of a class of size: a multiple of ten with the chance `ten`, else any other; `five`: one of five"""
    high, small = 10 * rng.randint(*HIGH[size]), size == "under 10"
    if five:
        return 5 if small else high + rng.choice((0, 5))
    return high if not small and rng.random() < ten else high + rng.randint(1, 9)


def a_list(sizes: list, rng: random.Random, ten: float, whole: bool = False, five: bool = False) -> list:
    """The amounts of one list. `whole`: if two or more of them are no multiples of ten, these add up to one"""
    while True:
        out = [drawn(size, rng, ten, five) for size in sizes]
        odd = [i for i, n in enumerate(out) if n % 10]
        if not whole or len(odd) < 2:
            return out
        *others, last = odd
        digit = -sum(out[i] for i in others) % 10
        if digit or out[last] > 9:
            out[last] = out[last] // 10 * 10 + digit
            return out


GOODS_DIFFER = {"grain": .65, "people": .15, "animals": .2, "oil": .4, "spices": .4}                 # all others 0.5


class World(NamedTuple):
    """How a made-up archive is made. kinds(rng) gives a function that draws one tablet, and this a function goods ->
    how often an amount is a ten. It is asked with `again` where a tablet is drawn again if a number stands twice."""
    kinds: object = lambda rng: lambda again: lambda goods: HALF
    wholes: float = 0.0                                # the share of the lists that are parts of round wholes
    lost: bool = False                                 # but of these one beside a lost line is not complete
    fives: float = 0.0                                 # the share of the lists with multiples of five alone
    fractions: float = 0.0                             # the share of the tablets that get fractions throughout


def two_kinds(share: float, drawn_as: float, some: float, rest: float) -> World:
    """On `share` of the tablets `some` of the amounts are tens, on the others `rest`. Two different amounts of 10 to 19
    are never both round; so where tablets are drawn again round ones are given up more often, and `drawn_as` of them
    have to be drawn for `share` to be left."""
    def kinds(rng: random.Random):
        def tablet(again: bool):
            rate = some if rng.random() < (drawn_as if again else share) else rest
            return lambda goods: rate
        return tablet
    return World(kinds)


def of_goods(hidden: bool) -> World:
    """Each kind of goods has a rate of its own; `hidden`: so has what stands without a known sign, on each tablet"""
    def kinds(rng: random.Random):
        def tablet(again: bool):
            unknown = rng.choice((.2, .4, .6, .8)) if hidden else HALF
            return lambda goods: unknown if goods == NO_SIGN else GOODS_DIFFER.get(goods, HALF)
        return tablet
    return World(kinds)


def of_scribes(number: int) -> World:
    """So many scribes, each with a habit of their own, from no tens to nothing but tens"""
    def kinds(rng: random.Random):
        habits = [rng.random() for _ in range(number)]

        def tablet(again: bool):
            rate = rng.choice(habits)
            return lambda goods: rate
        return tablet
    return World(kinds)


NOTHING, WEAK = "nothing: every other amount is a ten", "half of the tablets 75 of 100 tens, half 30"
WORLDS = {
    NOTHING: World(),
    "three in ten lists are parts of round wholes": World(wholes=.3),
    "half of the lists are": World(wholes=.5),
    "half of them are, but one beside a lost line is not complete": World(wholes=.5, lost=True),
    "all lists are": World(wholes=1),
    "a third of the lists in fives": World(fives=1 / 3),
    "half of the lists in fives": World(fives=.5),
    "half of the tablets round (85 of 100 tens), half not (25)": two_kinds(1 / 2, .62, .85, .25),
    "a third round (85), the others not (25)": two_kinds(1 / 3, .43, .85, .25),
    WEAK: two_kinds(1 / 2, .58, .75, .30),
    "a fifth of the tablets 95 of 100 tens, the others 40": two_kinds(1 / 5, .29, .95, .40),
    "only the goods differ, those that we can read": of_goods(False),
    "and those that we cannot read": of_goods(True),
    "fractions throughout on a tenth of the tablets more": World(fractions=.1),
    "three scribes, each with a habit of their own": of_scribes(3),
    "ten scribes, each with a habit of their own": of_scribes(10)}


def made_up(sides: dict, world: World, tablet, rng: random.Random) -> dict:
    """For the first question: the tablets of Linear A with their goods, breaks and sizes, and every amount of every
    list drawn anew"""
    out, rate, part = {}, {}, {}
    for name, side in sides.items():
        of, lost = collections.defaultdict(list), any(row.kind == "lost" for row in side.rows)
        for row in side.rows:
            if row.kind == "entry":
                of[row.goods] += [size_class(a.n) for a in row.amounts]
        if side.tablet not in rate:
            rate[side.tablet], part[side.tablet] = tablet(False), "+" if rng.random() < world.fractions else ""
        new = {}
        for goods, sizes in of.items():
            whole = rng.random() < world.wholes and not (world.lost and lost)
            new[goods] = iter(a_list(sizes, rng, rate[side.tablet](goods), whole, rng.random() < world.fives))
        again = lambda row: row._replace(amounts=tuple(
            a._replace(n=next(new[row.goods]), part=a.part or part[side.tablet]) for a in row.amounts))
        out[name] = side._replace(rows=tuple(again(row) if row.kind == "entry" else row for row in side.rows))
    return out


def new_numbers(tablets: dict, world: World, tablet, rng: random.Random) -> dict:
    """For the second question: every tablet gets as many different amounts of each size as in Linear A. Its kind and
    its amounts are drawn together, and both again if a number comes twice."""
    out = {}
    for name, marks in tablets.items():
        numbers = []
        while len(set(numbers)) < len(marks):
            rate = tablet(True)
            numbers = [drawn(m.size, rng, rate(m.goods)) for m in marks]
        if rng.random() >= world.fractions:
            out[name] = [m._replace(number=(n, ""), round=n % 10 == 0) for m, n in zip(marks, numbers)]
    return out


def line_of(shapes: list, rng: random.Random, rounds: int) -> dict:
    """{number of lists that count: the most sums that are multiples of ten in at most 5 of 100 archives in which each
    of these lists is part of a round whole or not by the toss of a coin}. shapes: the sizes of the amounts of each
    list of Linear A"""
    tally = [collections.Counter() for _ in range(len(shapes) + 1)]
    for _ in range(rounds):
        n = hits = 0
        while n < len(shapes):
            for sizes in rng.sample(shapes, len(shapes)):
                if n < len(shapes) and (v := irregular(a_list(sizes, rng, HALF, rng.random() < .5))):
                    n, hits = n + 1, hits + tens([v])
                    tally[n][hits] += 1
    out = {}
    for n in range(1, len(shapes) + 1):
        as_few = list(itertools.accumulate(tally[n][k] for k in range(n + 1)))
        if some := [k for k in range(n + 1) if as_few[k] <= .05 * rounds]:
            out[n] = some[-1]
    return out


# --------------------------------------------------------------------------- the known cases: how often a label comes
SAMPLES, FEW, QUICK = 500, 999, 499                    # archives in a row; deals of the first and of the second count
ROUNDS = 100000                                        # archives for the line of NOT_THE_RULE


def quick_labels(lists: list, tablets: list, unseen: list, line: dict, rng: random.Random) -> dict:
    """Both counts and labels with fewer deals, and no more of them than the labels need"""
    out = {}
    if lists:
        out["one"] = adding_up(lists, rng, FEW)
        out["first"] = first_label(out["one"], line)
    if tablets:
        two = out["two"] = together(tablets, rng, QUICK, enough=LINE)
        rest = together(unseen, rng, QUICK, enough=LOOSE) if two["p"] < LINE else {"p": 1}
        goods = together(tablets, rng, QUICK, True, enough=LINE) if rest["p"] < LOOSE else {"p": 1}
        out["second"] = second_label(two, goods, rest)
    return out


def rates(name: str, draw, line: dict, samples: int = SAMPLES) -> dict:
    """What `samples` draws give: means, E (5, 50 and 95 of 100) and the labels of 100"""
    rng, out = random.Random(f"r773 {name}"), {"case": name, "samples": samples}
    found = [quick_labels(*draw(rng), line, rng) for _ in range(samples)]
    mean = lambda which, key, places=1: round(statistics.mean(x[which][key] for x in found), places)
    often = lambda which, labels: {k: round(100 * sum(x[which] == k for x in found) / samples, 1) for k in labels}
    if "one" in found[0]:
        out |= {key: mean("one", key) for key in ("lists", "tens", "by_chance")}
        out["first"] = often("first", FIRST)
    if "two" in found[0]:
        e = sorted(x["two"]["E"] for x in found)
        out |= {key: mean("two", key) for key in ("tablets", "amounts", "round")}
        out |= {"W": mean("two", "W", 4), "C": mean("two", "C", 4),
                "E": [round(e[int(q * (samples - 1))], 2) for q in (.05, .5, .95)], "second": often("second", SECOND)}
    return out


def like_linear_a(pool: list, shape: list, rng: random.Random) -> tuple:
    """For every tablet of Linear A one of Linear B with at least as many different amounts (if there is none, the
    longest that is left), cut to as many that stand in a row; and those of them that stand for tablets not known
    before. shape: (how many amounts, whether the tablet was known) of each"""
    free, out = rng.sample(pool, len(pool)), []
    for size, before in sorted(shape, key=lambda x: -x[0]):
        i = next((i for i, some in enumerate(free) if len(some) >= size and (size > 3 or len(some) <= size + 1)), None)
        if i is None:
            i = max(range(len(free)), key=lambda i: min(len(free[i]), size))
        some = free.pop(i)
        at = rng.randrange(max(len(some) - size, 0) + 1)
        out.append((some[at:at + size], before))
    return [some for some, _ in out], [some for some, before in out if not before]


def local(name: str) -> Path | None:
    path = Path(os.environ.get(name) or "nothing")
    return path if path.exists() else None


def as_json(known: dict) -> str:
    """The file of the known cases, one row to a line"""
    one, out = lambda x: json.dumps(x, ensure_ascii=False), []
    for part, some in known.items():
        rows = some.get("rows")
        out.append(f'"{part}": ' + ('{"rows": [\n   ' + ",\n   ".join(map(one, rows)) + "]}" if rows else one(some)))
    return "{\n " + ",\n ".join(out) + "\n}\n"


CASES = {"made_up": list(WORLDS), "first_b": list(FIRST_B), "second_b": list(SECOND_B)}
PARTS = ("shape", *CASES)


def the_shape(sides: dict, documents: list) -> dict:
    """What is left of Linear A for the two counts, the line of NOT_THE_RULE for every number of lists, and the sums in
    the whole archives of Linear B"""
    lists, tablets, before = lists_of(sides), tablets_of(sides), seen_before(sides)
    size = lambda some: {"tablets": len(some), "amounts": sum(map(len, some.values()))}
    lost = lambda side: any(row.kind == "lost" for row in sides[side].rows)
    pools = {name: [v for d, goods, v in lists_of_b(documents) if keep(d, goods)]
             for name, keep in ((FLOCKS_NAME, is_flock), (SHEEP_NAME, other_sheep), (OTHERS_NAME, no_sheep))}
    return {"linear_a": {"lists_that_pass": {RULES[rule]: len(lists_of(sides, rule)) for rule in RULES},
                         "of_the_main_rule_beside_a_lost_line": sum(lost(side) for side, _ in lists),
                         "amounts_in_its_lists": sorted(map(len, lists.values()), reverse=True),
                         "second_count": size(tablets),
                         "not_known_before": size({t: v for t, v in tablets.items() if t not in before}),
                         "with_fractions": size(tablets_of(sides, fractions=True))},
            "line": line_of([list(map(size_class, v)) for v in lists.values()], random.Random(SEED), ROUNDS),
            "linear_b": {name: {"lists_that_pass": len(some), **adding_up(some, random.Random(SEED), DEALS)}
                         for name, some in pools.items()}}


def known_case(asked: list) -> None:
    """Makes the parts asked for, row by row; each row has a seed of its own, so that the order is no matter."""
    wanted = {(part, i) for part in asked or PARTS if ":" not in part
              for i in range(1, len(CASES.get(part, "1")) + 1)}
    wanted |= {(part, int(i)) for part, _, i in (x.partition(":") for x in asked if ":" in x)}
    known = json.loads(KNOWN_JSON.read_text(encoding="utf-8")) if KNOWN_JSON.is_file() else {}
    need = {"LINA_LINEARB_JS (LinearBInscriptions.js of linearb.xyz)": local("LINA_LINEARB_JS"),
            "LINA_R772_DAMOS (the folder with the search results of DAMOS)": local("LINA_R772_DAMOS")}
    of_b = {part for part, _ in wanted} != {"made_up"}
    if of_b and None in need.values():
        raise SystemExit(f"R773: missing: {'; '.join(k for k, v in need.items() if v is None)}. Nothing was made. "
                         "Only the part made_up needs neither.")
    sides = read(by_lot(json.loads(CORPUS.read_text(encoding="utf-8")), random.Random(SEED)))
    documents = linear_b(*need.values()) if of_b else []
    lists, tablets, before = lists_of(sides), tablets_of(sides), seen_before(sides)
    shape = [(len(v), t in before) for t, v in tablets.items()]

    def draw_made_up(name: str):
        world = WORLDS[name]

        def draw(rng: random.Random) -> tuple:
            tablet = world.kinds(rng)
            new = list(lists_of(made_up(sides, world, tablet, rng)).values())
            some = {} if world.wholes or world.fives else new_numbers(tablets, world, tablet, rng)
            return new, list(some.values()), [v for t, v in some.items() if t not in before]
        return draw

    def draw_first_b(name: str):
        one, other = ([v for d, goods, v in lists_of_b(documents) if keep and keep(d, goods)] for keep in FIRST_B[name])
        half = len(lists) // 2 if other else 0
        return lambda rng: (rng.sample(one, len(lists) - half) + rng.sample(other, half), [], [])

    def draw_second_b(name: str):
        pool = [v for d, v in tablets_of_b(documents) if SECOND_B[name](d)]
        return lambda rng: ([], *like_linear_a(pool, shape, rng))

    draws = {"made_up": draw_made_up, "first_b": draw_first_b, "second_b": draw_second_b}
    for part, i in sorted(wanted, key=lambda x: (PARTS.index(x[0]), x[1])):
        if part == "shape":
            known |= the_shape(sides, documents)
        else:
            name = CASES[part][i - 1]
            rows = {r["case"]: r for r in known.get(part, {}).get("rows", [])}
            rows[name] = rates(name, draws[part](name), {int(n): most for n, most in known["line"].items()})
            known[part] = {"rows": [rows[k] for k in CASES[part] if k in rows]}
        FOLDER.mkdir(parents=True, exist_ok=True)
        order = [k for k in ("linear_a", "line", "linear_b", *CASES) if k in known]
        KNOWN_JSON.write_bytes(as_json({k: known[k] for k in order}).encode("utf-8"))
        print(f"made: {part}" + (f":{i}" if part != "shape" else ""), flush=True)


# ---------------------------------------------------------------------------------------- the report and the tables
def shown(e: float) -> str:
    """E with two decimals, or with as many as it needs to stand on its own side of its line"""
    for n in range(2, 10):
        text = f"{e:.{n}f}"
        if (float(text) >= SMALL) == (e >= SMALL):
            break
    return (text if float(text) else text.lstrip("-")).replace("-", "\N{MINUS SIGN}")


def results_lines(d: dict, known: dict) -> list:
    """The report: the labels first, the lists and tablets by name last"""
    x, y, z = d["first"], d["second"], d["written_totals"]
    sums = lambda name, m: (f"   {name}: {m['tens']} of {m['lists']} lists, by chance {m['by_chance']:.1f}, "
                            f"p {m['p']:.4f}")
    size = lambda m: f" ({m['tablets']} tablets, {m['amounts']} amounts, {m['round']} of them round)"
    pairs = lambda name, m: (f"   {name}: W {of_100(m['W'])}, C {of_100(m['C'])}, E {shown(m['E'])}, p {m['p']:.4f}"
                             + (size(m) if "tablets" in m else ""))
    often = lambda which, label: [f"   {r['case']}: {r[which][label]:.0f}" for part in ("made_up", f"{which}_b")
                                  for r in known[part]["rows"] if which in r]
    added = lambda up: [f"   {name}: {' + '.join(map(str, v))} = {sum(v)}" for name, v in d["lists"].items()
                        if (sum(v) % 10 == 0) == up] or ["   none"]
    between = lambda low, high: ", ".join(f"{t} ({r} of {n})" for t, (r, n) in d["tablets"].items()
                                          if low <= Fraction(r, n) < high) or "none"
    third = Fraction(1, 3) + Fraction(1, 1000)
    return ["R773 -- WERE ROUND WHOLES DIVIDED, AND DO ROUND AMOUNTS STAND TOGETHER? (registered)", "",
            "Two questions, two answers. Round: a multiple of ten; irregular: any other amount.", "",
            f"FIRST QUESTION, the sums of the irregular amounts of a list: {x['label']}",
            sums("a multiple of ten", x),
            f"   ({x['lists_that_pass']} lists pass the rule; the others of them have fewer than two irregular "
            "amounts, or fives alone)", "",
            f"SECOND QUESTION, two amounts of ten or more on one tablet: {y['label']}",
            "   W: alike, both round or both not, in so many of 100 cases; C: by chance; E = (W - C) / (1 - C)",
            pairs("dealt inside size and place", y["all"]),
            pairs("dealt inside one kind of goods too", y["inside_goods"]),
            pairs("without the tablets known before", y["not_known_before"]), "",
            "HOW OFTEN THESE LABELS COME, of 100: made-up archives of Linear A's shape, then samples of Linear B",
            f"  {x['label']} (first question)", *often("first", x["label"]),
            f"  {y['label']} (second question)", *often("second", y["label"]), "",
            "THE SENTENCES", d["texts"]["first"], "", d["texts"]["second"], "",
            "IN THE PAPER", d["texts"]["first_in_the_paper"], "", d["texts"]["second_in_the_paper"], "",
            "BESIDE THE FIRST, without weight and without a label",
            *(sums(name, m) for name, m in d["beside_the_first"].items()),
            f"   KU-RO's own numbers: {z['tens']} of {z['totals']} are multiples of ten; of the sums of their entries, "
            f"dealt anew, {z['by_chance']:.1f}, p {z['p']:.4f}", "",
            "BESIDE THE SECOND, without weight and without a label",
            *(pairs(f"{name} weighs the same", m) for name, m in y["all"]["other_weights"].items()),
            *(pairs(name, m) for name, m in d["beside_the_second"].items()),
            *(pairs(f"without the tablets of one hand, the {which} E: {m['without']}", m)
              for which, m in d["each_hand_left_out"].items()), "",
            "THE LISTS whose irregular amounts add up to a multiple of ten (round ones are not shown)", *added(True),
            "THE LISTS whose irregular amounts do not", *added(False), "",
            "THE TABLETS with three different amounts or more (in brackets: how many are round)",
            f"   at least three quarters round: {between(Fraction(3, 4), 2)}",
            f"   at most a third round: {between(0, third)}", f"   between: {between(third, Fraction(3, 4))}"]


def table_lines(known: dict, which: str) -> list:
    """The table of the registration for one of the questions: the known cases with their labels, of 100. In the first
    the archives that are made for the second question alone are left out; they stand in known_cases.json."""
    sign = lambda x: f"{x + 0.0:.2f}".replace("-", "\N{MINUS SIGN}")                                 # -0.0 is 0.00
    if which == "first":
        labels, heads = FIRST, ("lists", "add up", "by chance")
        cells = lambda r: [f"{r['lists']:.0f}", f"{r['tens']:.1f}", f"{r['by_chance']:.1f}"]
    else:
        labels, heads = SECOND, ("tablets", "amounts", "W", "C", "E (5 to 95 of 100)")
        cells = lambda r: [f"{r['tablets']:.0f}", f"{r['amounts']:.0f}", of_100(r["W"]), of_100(r["C"]),
                           "{1} ({0} to {2})".format(*map(sign, r["E"]))]
    shown = lambda part, r: which in r and (which == "second" or part != "made_up" or "second" not in r
                                            or r["case"] == NOTHING)
    out = [f"| {which} question, of 100 | {' | '.join(heads)} | {' | '.join(labels)} |",
           "|---|" + "---:|" * (len(heads) + len(labels))]
    for title, part in (("made-up archives", "made_up"), ("samples of Linear B", f"{which}_b")):
        out.append(f"| **{title}** |" + " |" * (len(heads) + len(labels)))
        out += [f"| {' | '.join([r['case'], *cells(r), *(f'{v:.0f}' for v in r[which].values())])} |"
                for r in known[part]["rows"] if shown(part, r)]
    return out


def line_table(known: dict) -> list:
    """The line of NOT_THE_RULE for every number of lists that can come"""
    most = known["linear_a"]["lists_that_pass"][RULES[MAIN]]
    some = [str(known["line"].get(str(n), "none")) for n in range(1, most + 1)]
    return [f"| lists | {' | '.join(map(str, range(1, most + 1)))} |", "|---|" + "---:|" * most,
            f"| at most | {' | '.join(some)} |"]


# ----------------------------------------------------------------------------------------------------- the self-test
SIGNS = {"grain": "GRA", "figs": "NI", "olives": "OLIV", "oil": "OLE", "wine": "VIN", "people": "VIR+KA", NO_SIGN: ""}


def record(text: str, support: str = "Tablet", site: str = HT) -> dict:
    """A record in the form of the corpus from rows parted by ' / '; '~' is a lost sign, '=' a ruled line, 1/2 a
    fraction. A number gets the glyph of a number and keeps a lost sign that is written beside it, as in 12~."""
    tokens, glyphs = [], []
    for n, row in enumerate(text.split(" / ")):
        for t in (["\n"] if n else []) + row.split():
            bare = t.strip("~")
            tokens.append({"~": LOST, "=": RULED, "1/2": "\u00b9\u2044\u2082"}.get(t, bare if bare.isdigit() else t))
            glyphs.append(t.replace(bare, "\U00010107").replace("~", LOST) if bare.isdigit() else
                          "\U00010746" if t == "1/2" else tokens[-1])
    return {"support": support, "site": site, "transliteratedWords": tokens, "words": glyphs}


def made_up_corpus(rng: random.Random, world: World, tablets: int = 60, lists: int = 15) -> dict:
    """A small corpus with a known answer: `lists` tablets with one list of three to six amounts each, for the first
    question, and others that name each good but once, for the second"""
    out, sizes = {}, ("10-19", "10-19", "20-49", "20-49", "50-99", "100+")
    tablet, goods = world.kinds(rng), list(SIGNS)
    for i in range(tablets):
        name, some = f"HT{200 + i}", [rng.choice(sizes) for _ in range(rng.randint(2, 5))]
        if i < lists:
            new = a_list([*some, "under 10"], rng, tablet(False)(""), rng.random() < world.wholes)
            rows = [(goods[i % len(goods)], n) for n in new]
        else:
            rows = list(zip(goods, a_list(some, rng, tablet(False)(""))))
        out[name] = record(" / ".join(f"KA-PA {SIGNS[good]} {n}" for good, n in rows))
    return out


def selftest(say=print) -> bool:
    """Made-up tablets alone; Linear A's corpus is not opened."""
    passed, known = [], json.loads(KNOWN_JSON.read_text(encoding="utf-8"))
    line, rng = {int(n): most for n, most in known["line"].items()}, random.Random(SEED)

    def check(what: str, got, want) -> None:
        passed.append(got == want)
        say(f"as it should be: {what}: {got}" if got == want else f"WRONG: {what}: {got}, not {want}")

    some = read({"HT1a": record("A-DU GRA / KA-PA 15 / DA-RE 8 / RE-ZA OLE 12 / OLE 30 1/2 / VIN ~20 / VIN 7"),
                 "HT1b": record("KA-PA GRA / DA-RE 5 / TA-NA 40"), "HT2a": record("NI 14 / NI 6"),
                 "HT2b": record("KU-RO 20"),
                 "HT3": record("GRA 13 / GRA 6 / KA-PA ~"), "HT4": record("GRA 13 / GRA 17 / ~")})
    check("the lists of six made-up sides", lists_of(some), {
        ("HT1a", "grain"): [15, 8], ("HT1b", "grain"): [5, 40], ("HT4", "grain"): [13, 17]})
    check("how many the rule of the design lets pass", len(lists_of(some, AS_DESIGNED)), 5)
    check("the amounts for the second question", {
        t: [m.number[0] for m in v] for t, v in tablets_of(some).items()}, {"HT1": [15, 12, 40], "HT4": [13, 17]})
    small = adding_up([[13, 17], [12, 14]], rng, 999)                          # 13 + 17 comes in one of three pairings
    check("two lists, one adds up, by chance in a third", (
        small["lists"], small["tens"], abs(small["by_chance"] - 1 / 3) < .06), (2, 1, True))
    pair = lambda *numbers: [Mark((n, ""), n % 10 == 0, size_class(n), HT, "grain") for n in numbers]
    small = together([pair(20, 30), pair(21, 23), pair(40, 25)], rng, 999)     # three tens among six amounts: 2 of 5
    check("three tablets of two, two of them alike, by chance in two fifths", (
        round(small["W"], 4), abs(small["C"] - .4) < .06), (.6667, True))
    for world, one, two in ((World(wholes=1), ROUND_WHOLES, NOT_SEEN), (World(), NOT_THE_RULE, NOT_SEEN),
                            (two_kinds(1 / 2, 1 / 2, .95, .05), NOT_THE_RULE, TOGETHER)):
        d = count_all(made_up_corpus(rng, world), line, deals=499)
        check("the labels of a made-up corpus", (d["first"]["label"], d["second"]["label"]), (one, two))
        check("   its sentences without a gap", re.findall(r"[{}]", " ".join(texts(d, known).values())), [])
    return all(passed)


# ------------------------------------------------------------------------------------------------ the registered run
def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def pins() -> dict:
    """{file: its hash} as the registration has them"""
    if not REGISTRATION.is_file():
        raise SystemExit(f"R773: the registration is missing (docs/{REGISTRATION.name}); nothing was counted.")
    return dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", REGISTRATION.read_text(encoding="utf-8"), re.M))


def build() -> dict:
    """The whole report"""
    known = json.loads(KNOWN_JSON.read_text(encoding="utf-8"))
    line = {int(n): most for n, most in known["line"].items()}
    found = {"round": "r773", "registered": True, "corpus_sha256": sha(CORPUS),
             **count_all(json.loads(CORPUS.read_text(encoding="utf-8")), line, registered=True)}
    return json.loads(json.dumps({**found, "texts": texts(found, known)}, ensure_ascii=False))


def registered() -> None:
    if OUT_JSON.exists():
        raise SystemExit(f"R773: the one run has been made (reports/r773/{OUT_JSON.name}); nothing was counted.")
    want = pins()
    changed = [f for f in PINNED if not (ROOT / f).is_file() or sha(ROOT / f) != want.get(f)]
    if changed:
        raise SystemExit(f"R773: not the registered files: {', '.join(changed)}; nothing was counted.")
    if not selftest(say=lambda line: None):
        raise SystemExit("R773: the self-test failed; nothing was counted.")
    found, known = build(), json.loads(KNOWN_JSON.read_text(encoding="utf-8"))
    text = "\n".join(results_lines(found, known)) + "\n"
    OUT_JSON.write_bytes((json.dumps(found, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


def main(argv: list) -> None:
    parts = {*PARTS, *(f"{part}:{i}" for part, cases in CASES.items() for i in range(1, len(cases) + 1))}
    if argv == ["--selftest"]:
        raise SystemExit(0 if selftest() else "R773: the self-test failed")
    if argv[:1] == ["--known-case"] and set(argv[1:]) <= parts:
        known_case(argv[1:])
    elif argv == ["--registered"]:
        registered()
    else:
        raise SystemExit("R773: nothing was counted. This is a registered round: its one run on Linear A needs the "
                         "argument --registered, after docs/R773_ROUND_WHOLES_REGISTRATION.md has been published. "
                         f"--selftest and --known-case [{' '.join(PARTS)}] count nothing of its true amounts.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
