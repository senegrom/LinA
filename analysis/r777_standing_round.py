"""
R777 -- DO WORDS OF THE ACCOUNTS FOLLOW ONE CIRCLE? (post hoc; which word stands on which list, nothing of the order)
======================================================================================================================

B. Davis and M. Valério (2020; not at hand, their table after Z. Patel, December 2026) put nineteen words that come back
in the lists of Haghia Triada on one circle: every list begins somewhere on it, goes round once, forwards or backwards,
and leaves out what it does not need. How often does a circle fit if there is none? For that one has to know which words
stand on which list. In what order they stand there, this program does not say: lists() gives them by the alphabet.

TIES. A list that may run either way tests a circle only with four words or more: three fit every circle in one way or
the other. And two lists test it only if they share four, a tie. n common words have (n - 1)! / 2 rings that differ when
read either way: 3 for four words, 12 for five, 60 for six. If the lists are shuffled, one circle fits all of them
exactly if every tie agrees (tried for the sets used here; no general rule), so that the chance is a product: by_hand().
How often one fits if an entry may be set aside is counted on shuffled lists: set_aside().

ONE DIRECTION. If all lists go the same way round, three words test a circle too. A list needs as many rounds on it as
there are places where the next word (after the last the first again) lies behind; what is more than one is extra.
extra_rounds() finds the best circle exactly: cut open it is a line, an extra round is an arrow to the next word that
points backwards, and the fewest such arrows are found by going through all sets of words with which a line can begin.
told_from_chance(): would a true circle be seen, if some entries were out of place?

THE LISTS. Theirs: reports/r777/faces.tsv. By a rule: tablets and bars of Haghia Triada and PH(?) 31, all sides of a
tablet one list; whole words, exactly spelled, each the only word of a row with a number, no word of account (R760's
reader). HT 86 is left out, since it shares five words with HT 95 and one may be a copy.

Usage: r777_standing_round.py            under a minute; keeps the counts of Linear B that stand in the report
       r777_standing_round.py --local    makes these as well; needs LINA_LINEARB_JS (R761's two files)
"""
from __future__ import annotations

import collections
import csv
import importlib.util
import itertools
import json
import math
import os
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
FOLDER = ROOT / "reports" / "r777"
OUT_JSON, OUT_RESULTS = FOLDER / "standing_round.json", ROOT / "analysis" / "r777_standing_round_results.txt"
SEED, BATCH, SHUFFLES, ASIDE, HIDDEN = 77701, 5000, 50000, 100000, 20000
SLIPS, LINE, ONE_WAY, EITHER = (0, 5, 10, 20, 30), 0.01, 3, 4        # ONE_WAY, EITHER: so many words must a list have
# the spellings that Davis and Valério take for one word and the broken words that they take for whole, as far as the
# table of their sides tells (a fourth pair: KI-RE-TA₂ on HT 85b and a word of HT 6b)
JOINED = {"U-DE-ZA": "U-*325-ZA", "TE-KE": "TE-KI", "PA₃-NI": "PA₃-NI-NA",
          "]KU-PA₃-NU": "KU-PA₃-NU", "]MA-DI": "MA-DI", "TE-TU[": "TE-TU"}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R760 = _load("r760_for_r777", "analysis/r760_words_of_one_tablet.py")


# --------------------------------------------------------------------------------------------------------- the lists
def lists(corpus: dict, joined: bool = False, every_word: bool = False) -> dict:
    """{tablet: its words by the alphabet}. joined: with JOINED; every_word: whole words without a number as well"""
    found = collections.defaultdict(set)
    for name, rec in corpus.items():
        if rec["support"] not in R760.TABLETS or rec["site"] != "Haghia Triada" and not name.startswith("PH(?)31"):
            continue
        for row in R760.rows(rec):
            words = {x[1:] for x in row if R760.is_word(x[1]) and not R760.is_number(x[2])}
            one = len(words) == 1 and any(R760.is_number(x[2]) for x in row)
            for token, glyphs, torn in words if one or every_word else ():
                if joined and token in JOINED:
                    found[R760.tablet_of(name)].add(JOINED[token])
                elif R760.countable(token) and not torn and R760.LOST not in glyphs:
                    found[R760.tablet_of(name)].add(token)
    return {k: tuple(sorted(s)) for k, s in found.items()}


def their_sides(one_list: bool = False) -> dict:
    """{side: its words, as letters}, with the word that they set aside; one_list: HT 85a and 85b together"""
    with (FOLDER / "faces.tsv").open(encoding="utf-8", newline="") as fh:
        rows = csv.DictReader((x for x in fh if not x.startswith("#")), delimiter="\t")
        some = {r["side"]: set(r["words"] + r["set_aside"]) for r in rows}
    if one_list:
        some["HT85"] = some.pop("HT85a") | some.pop("HT85b")
    return {k: tuple(sorted(s)) for k, s in some.items()}


# ------------------------------------------------------------------------------------------- what can test a circle
def bearing(some: dict, least: int = 1) -> dict:
    """Lists of `least` words or more, and words on two such lists or more, over and over; the rest fits any circle.
    With least = 1: all words that come back"""
    some = {k: frozenset(s) for k, s in some.items()}
    while True:
        n = collections.Counter(w for s in some.values() if len(s) >= least for w in s)
        new = {k: frozenset(w for w in s if n[w] > 1) for k, s in some.items() if len(s) >= least}
        if new == some:
            return new
        some = new


def together(some: dict) -> list:
    """The groups of lists that hang together by common words"""
    groups = []                                                                          # [the lists, their words]
    for k, s in some.items():
        near = [g for g in groups if g[1] & s]
        groups = [g for g in groups if not g[1] & s] + [[set().union(*x) for x in zip(({k}, s), *near)]]
    return [sorted(g[0]) for g in groups]


def pieces(some: dict) -> list:
    """What can test a circle that may be run either way, cut apart wherever one list alone holds groups together: each
    group may turn its circle over, and all are joined along this list. So a perfect fit and the entries that must be
    set aside can be counted piece by piece."""
    some = bearing(some, EITHER)
    for cut in (None, *sorted(some)):
        groups = together({k: s for k, s in some.items() if k != cut})
        if len(groups) > 1:
            return [piece for group in groups for piece in pieces({k: some[k] for k in (*group, cut) if k})]
    return [some] if some else []


def ties(some: dict) -> list:
    """[(list, list, their common words)] of the lists that share four or more"""
    some = bearing(some, EITHER)
    return [(a, b, sorted(some[a] & some[b])) for a, b in itertools.combinations(sorted(some), 2)
            if len(some[a] & some[b]) >= EITHER]


def by_hand(some: dict) -> Fraction:
    """The chance that all ties agree if the lists are shuffled. They must not close (a / b, b / c, c / a)."""
    linked = ties(some)
    if len({k for t in linked for k in t[:2]}) != len(linked) + len(together({t[:2]: {*t[:2]} for t in linked})):
        raise ValueError("these ties hang on each other")
    return math.prod((Fraction(2, math.factorial(len(c) - 1)) for _, _, c in linked), start=Fraction(1))


# ------------------------------------------------------------ either way, for many cases at once: arrays (case, place)
def fits(row: np.ndarray, place: np.ndarray) -> np.ndarray:
    """Whether the words of each case go round a circle once, forwards or backwards; place[case, w]: where w stands"""
    way = np.take_along_axis(place, row, axis=1)
    back = (way > np.roll(way, -1, axis=1)).sum(axis=1)
    return (back == 1) | (back == row.shape[1] - 1)


def set_aside(orders: list) -> np.ndarray:
    """How many entries must be set aside until one circle fits all lists: 0, 1, or 2 for two or more. One of the lists
    has to hold all words, numbers from 0 on: it is the circle, but for the one word that may be set aside there."""
    longest, *others = sorted(orders, key=lambda row: -row.shape[1])
    words, place = longest.shape[1], np.argsort(longest, axis=1)
    if any(int(row.max()) >= words for row in others):
        raise ValueError("no list holds all words")
    good = np.array([fits(row, place) for row in others])
    perfect, one = good.all(axis=0), good.all(axis=0)
    for i, row in enumerate(others):                                                   # an entry of another list less
        rest = np.delete(good, i, axis=0).all(axis=0)
        for k in range(row.shape[1]):
            one |= rest & fits(np.delete(row, k, axis=1), place)
    for k, at in itertools.product(range(words), range(words - 1)):   # a word of the longest list put anywhere instead
        moved = np.argsort(np.insert(np.delete(longest, k, axis=1), at, longest[:, k], axis=1), axis=1)
        one |= np.all([fits(row, moved) for row in others], axis=0)
    return np.where(perfect, 0, np.where(one, 1, 2))


# -------------------------------------------------------------------------------- one direction, for many cases at once
def fewest_backwards(m: np.ndarray) -> np.ndarray:
    """m[a, b, case]: how many arrows go from word a to word b. The fewest that point backwards on a line that begins
    with the last word"""
    n, half = len(m) - 1, (len(m) - 1) // 2

    def into(some: range) -> np.ndarray:                                     # [set of these words, a word, case]
        out = np.zeros((1 << len(some), n, m.shape[2]), np.int8)
        for i, w in enumerate(some):
            out[1 << i:2 << i] = out[:1 << i] + m[:n, w]
        return out

    low, high = into(range(half)) + m[:n, n], into(range(half, n))
    best = np.full((1 << n, m.shape[2]), 99, np.int8)                         # [set of words with which a line begins]
    best[0] = 0
    for s in range((1 << n) - 1):
        cost = low[s & (1 << half) - 1] + high[s >> half]
        for w in range(n):
            if not s >> w & 1:
                np.minimum(best[s | 1 << w], best[s] + cost[w], out=best[s | 1 << w])
    return best[-1]


def extra_rounds(orders: list) -> np.ndarray:
    """What the lists need beyond one round each on the best circle, if all go the same way round"""
    size, every = 1 + max(int(row.max()) for row in orders), np.arange(len(orders[0]))
    arrows = np.zeros((size, size, len(every)), np.int8)
    for row in orders:
        for a, b in zip(row.T, np.roll(row, -1, axis=1).T):
            arrows[a, b, every] += 1
    return fewest_backwards(arrows) - len(orders)


# ------------------------------------------------------------------------------------ shuffled lists and hidden circles
def numbered(some: dict, orders: dict | None = None) -> list:
    """The words of each list as numbers, by the alphabet, or for Linear B in the order of its texts"""
    at = {w: i for i, w in enumerate(sorted({w for s in some.values() for w in s}))}
    return [np.array([at[w] for w in (orders or {}).get(k, sorted(some[k])) if w in some[k]]) for k in sorted(some)]


def shuffled(rows: list, size: int, rng) -> list:
    return [r[np.argsort(rng.random_sample((size, len(r))), axis=1)] for r in rows]


def hidden(rows: list, size: int, slips: float, rng, straight: bool = False) -> list:
    """Lists cut out of a hidden circle, a new one for each case: each begins anywhere (straight: all at the top), and
    a share `slips` of the entries is taken out and put back anywhere in its list."""
    n = 1 + max(int(r.max()) for r in rows)
    circle, out = np.argsort(rng.random_sample((size, n)), axis=1), []
    for r in rows:
        start = 0 if straight else (n * rng.random_sample((size, 1))).astype(np.int64)
        row = r[np.argsort((circle[:, r] - start) % n, axis=1)]
        moved, place = rng.random_sample(row.shape) < slips, rng.random_sample(row.shape)
        stay = np.sort(np.where(moved, 2, place), axis=1)                   # what stays keeps its order on these places
        stay = np.take_along_axis(stay, np.maximum(np.cumsum(~moved, axis=1) - 1, 0), axis=1)
        out.append(np.take_along_axis(row, np.argsort(np.where(moved, place, stay), axis=1), axis=1))
    return out


def same_first(orders: list, rows: list) -> np.ndarray:
    """How many pairs of words that two lists share stand in the same order in both; rows: their words, sorted"""
    place, total = [np.argsort(o, axis=1) for o in orders], 0               # [case, i]: where word i of a list stands
    for (r, x), (s, y) in itertools.combinations(zip(rows, place), 2):
        for a, b in itertools.combinations(np.intersect1d(r, s), 2):
            one, other = (p[:, np.searchsorted(w, a)] < p[:, np.searchsorted(w, b)] for w, p in ((r, x), (s, y)))
            total = total + (one == other)
    return total


def in_batches(count: int, make, measure) -> np.ndarray:
    return np.concatenate([measure(make(min(BATCH, count - i))) for i in range(0, count, BATCH)])


# ------------------------------------------------------------------------------------------------------- the counts
def of_100(some, digits: int = 1) -> float:
    return round(100 * float(np.mean(some)), digits)


def shape(some: dict) -> list:                                                                 # lists, words, entries
    return [len(some), len({w for s in some.values() for w in s}), sum(map(len, some.values()))]


def either_way(some: dict, seed: int) -> dict:
    """On which ties a circle hangs, and how often one fits shuffled lists"""
    rng, total = np.random.RandomState(seed), 0
    for rows in map(numbered, pieces(some)):
        total = total + in_batches(ASIDE, lambda n: shuffled(rows, n, rng), set_aside)
    return {"words that come back": shape(bearing(some)), "ties": [[a, b, len(c)] for a, b, c in ties(some)],
            "a circle fits": str(by_hand(some)), "of 100": round(100 * float(by_hand(some)), 1),
            "counted": of_100(total == 0, 2), "one entry set aside": of_100(total <= 1),
            "a flawless circle is seen": bool(by_hand(some) < LINE)}


def told_from_chance(rows: list, measure, seed: int, straight: bool = False) -> tuple:
    """(what shuffled lists give, small if regular; {entries out of place: of 100 true orders so many have p < LINE})"""
    rng = np.random.RandomState(seed)
    chance = np.sort(in_batches(SHUFFLES, lambda n: shuffled(rows, n, rng), measure))
    true = lambda q: in_batches(HIDDEN, lambda n: hidden(rows, n, q / 100, rng, straight), measure)
    p = lambda x: np.searchsorted(chance, x, side="right") / len(chance)
    return chance, {str(q): round(of_100(p(true(q)) < LINE)) for q in SLIPS}


# ------------------------------------------------------------------------------- Linear B, where the order may be read
def linear_b() -> dict:
    """{(place, kind of word): {tablet: its words in their order}}: towns (-de "to" and -qe "and" cut) and persons"""
    path = Path(os.environ.get("LINA_LINEARB_JS") or "nothing")
    if not path.is_file():
        raise SystemExit("R777 --local: LINA_LINEARB_JS must name LinearBInscriptions.js of linearb.xyz")
    r761 = _load("r761_for_r777", "analysis/r761_linear_b_lists.py")
    book, docs, out = r761.Lists(path.parent), r761.documents(path.parent), {}
    for site, place in (("PY", "Pylos"), ("KN", "Knossos")):
        towns = set(book.towns_by_rule(site)) | {w for w in book.places if book.whole(w, (site,))}
        known = {"towns": {w + end: w for w in towns for end in ("-qe", "-de", "")},
                 "persons": {form: name for name, forms in book.names(site).items() for form in forms}}
        for kind, name_of in known.items():
            found = out[place, kind] = collections.defaultdict(dict)
            for _, tablet, lines in (d for d in docs if d[0] == site):
                for line in lines:
                    for before, w, after in zip(["", *line], line, [*line[1:], ""]):
                        if w in name_of and not before.endswith("]") and not after.startswith("["):
                            found[tablet].setdefault(name_of[w])
    return {k: {tablet: tuple(words) for tablet, words in x.items()} for k, x in out.items()}


def alike(x: tuple, y: tuple) -> list:
    """[how many triples of words that two lists share go the same way round in both, how many there are]"""
    way = lambda s, t: sum(s.index(a) < s.index(b) for a, b in zip(t, t[1:] + t[:1])) == 2
    some = [way(x, t) == way(y, t) for t in itertools.combinations(sorted(set(x) & set(y)), 3)]
    return [sum(some), len(some)]


def known_cases(cases: dict) -> dict:
    towns, out, rng = cases["Pylos", "towns"], {}, np.random.RandomState(SEED)
    for name, least, measure in (("one direction", ONE_WAY, extra_rounds), ("either way", EITHER, set_aside)):
        core = bearing(towns, least)
        rows, own = numbered(core), measure([row[None] for row in numbered(core, towns)])
        out[name] = {"what can test it": shape(core), "one circle fits": bool(own[0] == 0), "by chance": of_100(
            in_batches(SHUFFLES, lambda n: shuffled(rows, n, rng), measure) == 0, 2)}
    pairs = [(x.index(a) < x.index(b)) == (y.index(a) < y.index(b)) for x, y in itertools.combinations(
        towns.values(), 2) for a, b in itertools.combinations(set(x) & set(y), 2)]
    by, series = collections.defaultdict(lambda: [0, 0]), lambda k: k.split()[1][:2]
    for (a, x), (b, y) in itertools.combinations(cases["Pylos", "persons"].items(), 2):
        for got in (by["all"], by["/".join(sorted({series(a), series(b)}))]):
            got[:] = [i + j for i, j in zip(got, alike(x, y))]
    return {"towns of Pylos": out, "pairs of towns in the same straight order": [sum(pairs), len(pairs)],
            "triples of persons of Pylos alike": {k: v for k, v in sorted(by.items()) if v[1]},
            "lists of Knossos that can test a circle": sum(
                len(bearing(cases["Knossos", k], ONE_WAY)) for k in ("towns", "persons"))}


# ----------------------------------------------------------------------------------------------------------- the report
def build(of_b: dict | None) -> dict:
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    no_86, every = lambda some: {k: s for k, s in some.items() if k != "HT86"}, lists(corpus)
    sets = {"their fourteen sides": their_sides(),
            "their sides, HT 85a and 85b as one list": their_sides(one_list=True),
            "tablets, by the rule": no_86(every), "the same with HT 86": every,
            "by the rule, with their spellings": no_86(lists(corpus, joined=True)),
            "the same, words without a number too": no_86(lists(corpus, joined=True, every_word=True))}
    core = bearing(no_86(every), ONE_WAY)
    chance, told = told_from_chance(numbered(core), extra_rounds, SEED + 11)
    rows = numbered({k: s for k, s in bearing(every).items() if len(s) > 1})
    straight = told_from_chance(rows, lambda orders: -same_first(orders, rows), SEED + 12, straight=True)[1]
    return json.loads(json.dumps({
        "round": "r777", "post_hoc": True,
        "either way": {name: either_way(some, SEED + i) for i, (name, some) in enumerate(sets.items())},
        "one direction": {"what can test it": shape(core), "no extra round": of_100(chance == 0),
                          "one at most": of_100(chance <= 1), "told from chance": told},
        "straight order": {"told from chance": straight}, "linear_b": of_b or known_cases(linear_b())}))


def results_lines(d: dict) -> list:
    size = "{} lists, {} words, {} entries".format
    told = lambda x: ", ".join(f"{q}: {v}" for q, v in x["told from chance"].items())
    one, b = d["one direction"], d["linear_b"]
    out = ["R777 -- DO WORDS OF THE ACCOUNTS FOLLOW ONE CIRCLE? (post hoc; nothing of the order in Linear A's lists)",
           "", "EACH LIST EITHER WAY: one circle fits all lists, of 100 shuffles in so many"]
    for name, x in d["either way"].items():
        out += [f"   {name} ({size(*x['words that come back'])})", "      hangs on " + ", ".join(
            f"{a} / {b} ({n} words)" for a, b, n in x["ties"]) + ": {a circle fits} = {of 100} (counted {counted}), "
            "with one entry set aside {one entry set aside}; a flawless circle is seen (p < 0.01): "
            "{a flawless circle is seen}".format(**x)]
    return out + [
        "", f"ALL LISTS IN ONE DIRECTION, tablets by the rule: {size(*one['what can test it'])} can test it",
        f"   shuffled, no extra round in {one['no extra round']}, one at most in {one['one at most']} of 100 cases",
        f"   a true circle has p < {LINE}, by entries out of place of 100: {told(one)}",
        "", f"A STRAIGHT ORDER, all tablets: a true one has p < {LINE}: {told(d['straight order'])}", "", "LINEAR B",
        *(f"   towns of Pylos, {k}: {size(*x['what can test it'])}; one circle fits: {x['one circle fits']}, by chance "
          f"in {x['by chance']} of 100" for k, x in b["towns of Pylos"].items()),
        "   {} of {} pairs of towns stand in the same straight order".format(
            *b["pairs of towns in the same straight order"]),
        "   triples of names of persons of Pylos that go the same way round in two lists: " + ", ".join(
            f"{k} {n} of {m}" for k, (n, m) in b["triples of persons of Pylos alike"].items()),
        f"   Knossos: {b['lists of Knossos that can test a circle']} lists can test a circle"]


def main(args: list) -> None:
    if args not in ([], ["--local"]):
        raise SystemExit(__doc__)
    d = build(None if args else json.loads(OUT_JSON.read_text(encoding="utf-8"))["linear_b"])
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
