"""
R781 (registered: docs/R781_E_AND_I_O_AND_U_REGISTRATION.md): DOES LINEAR A TELL E FROM I, AND O FROM U?
=======================================================================================================================

A small addition to R775 (analysis/r775_sounds_inside.py), which counts the same pairs of signs. Some give the language
of Linear A three vowels: a, i, u. Then the signs that Linear B reads with e and i (TE, TI), or o and u (KO, KU), were
mere variants, or signs for different syllables. This tests the first: if they are mere variants, nothing changes when
they exchange their vowels; if not, Linear B's own vowels sort the signs better than nearly all such exchanges.

THE COUNT. Words, signs and weights are R775's. A table: a row for the vowel of a sign, a column for the vowel of the
sign after it; if that is a plain vowel (A, E, I, O, U), it has a column of its own: 5 rows, 10 columns. A pair of signs
with a consonant is divided by the numbers of both (1 + n / 100, n: the places of a sign that count), a sign before a
plain vowel by its own. G = 2 sum O ln(O / E), O a cell, E its row's sum times its column's sum over the sum of all. It
is counted twice, with all pairs and without those of an e- or i-sign with an a-sign or A (R528 had shown two numbers).

THE EXCHANGE. Inside each consonant the vowels e and i are dealt anew among the signs that have one of them, o and u
likewise, in every way; rows and columns change together, all other signs stay. In Linear A: e and i for D, K, M, N,
Q, R, S, T (256 ways), o and u for K, R, T and for PO, PU, PU2 (24 ways), together 6,144. The share of the ways,
Linear B's own among them, whose G is as large as Linear B's own or larger, is taken for both counts; p is the larger.

THE LABEL. HOLD if p < 0.01, NOT_SEEN if p >= 0.05, else OPEN: one for both pairs, as o and u alone have but 24 ways.
THE BAN. Before the registered run nobody makes this count, or a part of it, on Linear A. The program refuses it.

Usage: --registered            the one run on Linear A: checks the hashes of the registration, counts, writes the report
       --selftest              cases with a known answer, without a word of Linear A (some seconds)
       --known-case [seconds]  known languages one by one; the next call goes on (R775's local lists: LINA_R770_LISTS)
"""
from __future__ import annotations

import collections
import importlib.util
import itertools
import json
import os
import random
import re
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(os.environ.get("LINA_ROOT") or Path(__file__).resolve().parents[1])
spec = importlib.util.spec_from_file_location("r781_r775", ROOT / "analysis" / "r775_sounds_inside.py")
m = importlib.util.module_from_spec(spec)                                          # R775's program, for all it can lend
sys.modules["r781_r775"] = m
spec.loader.exec_module(m)
HOLD, OPEN, NOT_SEEN, VOWELS = m.HOLD, m.OPEN, m.NOT_SEEN, m.VOWELS
FOLDER = Path(os.environ.get("LINA_R781_FOLDER") or ROOT / "reports" / "r781")
REGISTRATION = ROOT / "docs" / "R781_E_AND_I_O_AND_U_REGISTRATION.md"
RAW, KNOWN_JSON, OUT_JSON = FOLDER / "raw_known", FOLDER / "known_cases.json", FOLDER / "e_and_i_o_and_u.json"
OUT_RESULTS, R775_JSON = ROOT / "analysis" / "r781_e_and_i_o_and_u_results.txt", m.OUT_JSON              # R775's report
NOT_BEFORE = "2026-12-30 08:00"                                                      # UTC, as the registration promises
BAN = ("R781: nothing was counted. The words of Linear A are read by the one registered run alone (--registered), "
       "after docs/R781_E_AND_I_O_AND_U_REGISTRATION.md has been published.")
PAIRS, DAMP = ("ei", "ou"), 100
WAYS, MOST = 6144, 10_000                        # the ways of Linear A's fifty signs; so many at most are all counted
SEED, DEALS, KNOWN_DEALS = 781, 9_999, 999                                             # where lots are drawn after all
ALL, APART, PLACE = "with all pairs", "without the pairs seen", "place"                                     # the tables


# ---------------------------------------------------------------------------------------------- the count, the exchange
def count(words, value=m.sound, rows: list | None = None) -> tuple:
    """(the signs as R775 counts them; sign by the plain vowel after it)"""
    rows = m.shared(words) if rows is None else rows
    signs = m.tally((), value, rows)
    at, plain = {s: i for i, s in enumerate(signs.names)}, np.zeros((len(signs.names), len(VOWELS)))
    for word, last_counts in rows:
        some = word if last_counts else word[:-1]
        for s, t in zip(some, some[1:]):
            if s in at and value(t) and not value(t)[0]:
                plain[at[s], VOWELS.index(value(t)[1])] += 1
    return signs, plain


def ways(signs, pairs=PAIRS) -> list:
    """[(the places of the signs of one consonant that have a vowel of one pair, every different way to deal these)]"""
    out = []
    for pair, consonant in itertools.product(pairs, np.unique(signs.consonant)):
        at = np.flatnonzero((signs.consonant == consonant) & np.isin(signs.vowel, [VOWELS.index(v) for v in pair]))
        deals = sorted(set(itertools.permutations(signs.vowel[at].tolist())))
        out += [(at, np.array(deals))] * (len(deals) > 1)
    return out


def exchanges(signs, rng=None, deals: int = KNOWN_DEALS, pairs=PAIRS) -> np.ndarray:
    """Rows of vowels, Linear B's own first: every way once, or, if there are more than MOST, `deals` of them by lot"""
    own, parts = signs.vowel[None, :], ways(signs, pairs)
    n = int(np.prod([len(some) for _, some in parts]))
    if n > MOST:
        there = np.isin(signs.vowel, [VOWELS.index(v) for pair in pairs for v in pair])
        within = np.where(there, 10 * signs.consonant + m.AS_THREE[signs.vowel], -1 - np.arange(len(there)))
        return np.concatenate([own, m.deal(signs.vowel, within, deals, rng)])
    out, left = np.repeat(own, n, 0), np.arange(n)
    for at, some in parts:
        out[:, at], left = some[left % len(some)], left // len(some)
    return np.concatenate([own, out[(out != own).any(1)]])


def among_similar(signs, rng, deals: int) -> np.ndarray:
    """The same by lot among ALL signs with e or i, and with o or u, the commoner half of these and the rarer apart"""
    three = m.AS_THREE[signs.vowel]
    within = np.where(three > 0, m.halves(signs, three), -1 - np.arange(len(three)))
    return np.concatenate([signs.vowel[None, :], m.deal(signs.vowel, within, deals, rng)])


def tables(signs, plain: np.ndarray, labels: np.ndarray, damp: float | None = DAMP) -> dict:
    """The table for each row of labels, with all pairs and without those seen; vowel by place: first, inner, last"""
    d = np.ones(len(signs.names)) if damp is None else 1 / (1 + signs.often / damp)
    member = np.swapaxes(labels[..., None] == np.arange(len(VOWELS)), 1, 2).astype(float)
    by_plain = lambda x: member @ (x * d[:, None])
    e_or_i, with_a, a = np.isin(signs.vowel, (1, 2)), signs.vowel == 0, np.arange(len(VOWELS)) == 0
    seen = np.outer(e_or_i, with_a) | np.outer(with_a, e_or_i)
    return {k: np.concatenate([by_plain(x * d) @ np.swapaxes(member, 1, 2), by_plain(y)], 2) for k, x, y in (
        (ALL, signs.next, plain), (APART, signs.next * ~seen, plain * ~np.outer(e_or_i, a)))} | {
            PLACE: by_plain(signs.place)}


# how many ways have a G as large as the first or larger, rounding aside
as_good = lambda g: {"p": (n := int((g >= g[0] - 1e-9).sum())) / len(g), "as_good": n, "ways": len(g)}


def counted(signs, plain: np.ndarray, labels: np.ndarray, damp: float | None = DAMP, last: bool = False) -> dict:
    """The two counts of these ways, and p, the larger of the two, which decides. `last`: with the place in the word"""
    x = tables(signs, plain, labels, damp)
    two = {k: as_good(m.g(x[k]) + (m.g(x[PLACE]) if last else 0)) for k in (ALL, APART)}
    return {"p": max(y["p"] for y in two.values()), **two}


# ------------------------------------------------------------------------------------------------- what will be written
QUESTION = ("If Linear A had three vowels, its signs for *e* and *i* (TE, TI), or *o* and *u*, could be mere variants. "
            "Of {ways} ways to deal out these vowels Linear B's own is number {n} in foretelling the next vowel (the "
            "worse of two counts).")
RECORD = {
    HOLD: "So they are hardly all mere variants. That proves neither five vowels nor any sign: other syllables, or "
          "many foreign words, would do it.",
    OPEN: "That decides nothing.",
    NOT_SEEN: "So what follows them shows no difference. That does not prove three vowels; signs with *e* do end words "
              "more often, as was known."}
WORTH = "{x} of 100 known lists like Linear A show a difference with five vowels, {y} with mere variants."
PAPER = {                                                                  # to be used only if R775's vowels are HOLD
    HOLD: "Some give Linear A only three vowels. Its signs for *e* and *i*, or *o* and *u*, are hardly mere variants "
          "(p = {p}; R781): that may mean five vowels, or signs for other syllables.",
    OPEN: "Some give Linear A only three vowels. Whether its signs for *e* and *i*, and for *o* and *u*, are mere "
          "variants stays open (p = {p}; R781).",
    NOT_SEEN: "Some give Linear A only three vowels. What follows its signs for *e* and *i*, *o* and *u* shows no "
              "difference (p = {p}; R781), but with five vowels about half the known lists show none."}


def to_be_used() -> str:
    """The short paper gets its sentence only beside a HOLD of R775's vowels: both count the same pairs of signs"""
    if not R775_JSON.is_file():
        return "depends on R775: to be used only if its vowels HOLD; its report is not there yet"
    label = json.loads(R775_JSON.read_text("utf-8"))["decides"]["vowels"]["label"]
    return f"{'to be used' if label == HOLD else 'NOT to be used'}: R775's vowels are {label}"


def like_linear_a(known: dict, state: str, form: str = "p") -> list:
    """HOLD, OPEN, NOT_SEEN of 100 lists like Linear A, every language of both sets counted alike"""
    rows = [x for kind in (LIKE_A, SECOND_LIKE) if (x := known[f"{kind}: {state}"])[form]]
    return [sum(x["languages"] * x[form][k] for x in rows) / sum(x["languages"] for x in rows) for k in (0, 3, 4)]


def texts(d: dict, known: dict) -> dict:
    """The two sentences, by the label of the larger p"""
    x, label = max((d[k] for k in (ALL, APART)), key=lambda x: x["p"]), m.label(d["p"])
    fill = {"n": f"{x['as_good']:,}", "ways": f"{x['ways']:,}", "p": m.chance(d["p"]),
            "x": m.of_100(like_linear_a(known, RIGHT)[0]), "y": m.of_100(like_linear_a(known, THREE)[0])}
    return {"for_the_record": f"{QUESTION} {RECORD[label]} {WORTH}".format(**fill),
            "in_the_paper": PAPER[label].format(**fill), "in_the_paper_is": to_be_used()}


# --------------------------------------------------------------------------------------- the known cases: spoiled lists
LIKE_SECOND = ("Akan", "Estonian", "Italian", "Kirundi", "Latvian", "Luba", "Makhuwa", "Nepali", "Polish", "Romanian",
               "Shona", "Tonga of Zambia", "Tswana", "Uzbek", "Xhosa")       # chosen by sizes, before any count of them
INSIDE = 39      # plain vowels inside words, from print: one "follows -i or -u 6 times, by chance 16" (R775); 16 / 0.41


class LikeLinearA(m.LikeLinearA):
    """R775's lists with Linear A's frequencies of signs, with one demand more: so many plain vowels inside words"""
    def __init__(self, pool, rng: np.random.Generator, rounds: int = 60):
        n = collections.Counter(w for w in pool if all(s in m.OFTEN for s in w))
        self.words, self.rng, goal = sorted(n), rng, np.array([*m.OFTEN.values(), INSIDE], float)
        self.of = {k: np.array([i for i, w in enumerate(self.words) if min(6, len(w)) == k], int) for k in m.LENGTHS}
        self.x = np.array([[*map(w.count, m.OFTEN), sum(len(s) == 1 for s in w[1:])] for w in self.words], float)
        self.log, self.numbers = 0.5 * np.log([n[w] for w in self.words]), np.zeros(len(goal))
        for t in range(rounds):
            mean = np.mean([self.x[self.pick()].sum(0) for _ in range(6)], 0)
            self.numbers += np.log((goal + 1) / (mean + 1)) * (0.7 if t < rounds // 2 else 0.35)


def two_of(words) -> dict:
    """{sign with e, i, o or u: (the sign of its consonant with e or o, that with i or u)}, if both are in the list"""
    there = {s for w in words for s in w}
    both = [(c + a, c + b) for c in m.CONSONANTS for a, b in PAIRS if c + a in there and c + b in there]
    return {s: two for two in both for s in two}


def slips(words, rng, share: float = 0.1) -> list:
    """The other sign of the pair in a share of all places of e and i, o and u"""
    two = two_of(words)
    return [tuple(two[s][s == two[s][0]] if s in two and rng.random() < share else s for s in w) for w in words]


def two_schools(words, rng) -> list:
    """Three vowels; each word is written in one of two schools, the odds for e (o) twice or half those of the list"""
    two, n, out = two_of(words), collections.Counter(s for w in words for s in w), []
    for w in words:
        k = (2.0, 0.5)[int(rng.integers(2))]
        odds = {s: k * n[two[s][0]] / n[two[s][1]] for s in w if s in two}
        out.append(tuple(two[s][int(rng.random() * (1 + odds[s]) >= odds[s])] if s in two else s for s in w))
    return out


def as_i_and_u(words) -> list:
    """A language with three vowels: i for every e, u for every o"""
    three = lambda s: x[0] + {"e": "i", "o": "u"}[x[1]] if (x := m.sound(s)) and x[0] and x[1] in "eo" else s
    return [tuple(map(three, w)) for w in words]


def other_syllables(words, rng) -> list:
    """Three vowels; e- and o-signs stand for kya, kwa: as often as before, in a third of the a-sign's places at most"""
    had, out, places = collections.Counter(s for w in words for s in w), [*map(list, as_i_and_u(words))], {}
    for i, w in enumerate(out):
        for j, s in enumerate(w):
            places.setdefault(s, []).append((i, j))
    for c in m.CONSONANTS:
        some = [places.get(c + "a", [])[k] for k in rng.permutation(len(places.get(c + "a", [])))]
        e, o = (min(had[c + v], len(some) // 3) for v in "eo")
        for k, (i, j) in enumerate(some[:e + o]):
            out[i][j] = c + ("e" if k < e else "o")
    return [*map(tuple, out)]


def have_the_cells(words, signs, labels: np.ndarray) -> np.ndarray:
    """Which ways give e before a at most 0.7 times, a before e at least 1.05 times as often as by chance, plain vowels
    with the others, as in R528's old table (there 0.54 and 1.27)"""
    k, both = len(signs.names), np.concatenate([labels, np.tile(np.arange(5), (len(labels), 1))], 1)
    at, pairs = {s: i for i, s in enumerate((*signs.names, *VOWELS))}, np.zeros((k + 5, k + 5))
    for word, last_counts in m.shared(words):
        some = word if last_counts else word[:-1]
        for s, t in zip(some, some[1:]):
            if s in at and t in at:
                pairs[at[s], at[t]] += 1
    member = np.swapaxes(both[..., None] == np.arange(5), 1, 2).astype(float)
    x = member @ pairs @ np.swapaxes(member, 1, 2)
    times = x * x.sum((1, 2), keepdims=True) / np.maximum(x.sum(2, keepdims=True) * x.sum(1, keepdims=True), 1e-9)
    return (times[:, 1, 0] <= 0.7) & (times[:, 0, 1] >= 1.05)


RIGHT, TENTH, THIRD, THREE, THREE_TENTH = m.RIGHT, "a tenth of the signs wrong", "a third wrong", m.THREE, m.THREE_TENTH
FIRST, LIKE_A, SECOND, SECOND_LIKE = m.AS_THEY_ARE, m.LIKE_A, m.SECOND, "second set, like Linear A"
NONSENSE, FREQUENCY, THREE_SEEN = m.NONSENSE, m.FREQUENCY, "three vowels, with the two cells seen"
REVIEW, READER = "the reviewer's count", "the last reader's count"                            # not made by this program
LAST, E_I, O_U, SIMILAR = "with the last place", "e and i alone", "o and u alone", "among similarly common signs"
WITH_R775 = (RIGHT, TENTH, THIRD, THREE, THREE_TENTH)                          # R775's label is counted of these too
LISTS = {FIRST: 20, LIKE_A: 30, SECOND: 10, SECOND_LIKE: 30, NONSENSE: 50}                            # of each language


def states(words, rng, other):
    """(state, the list or its signs with other values, the plain vowels after them)"""
    right, three = count(words), m.merged(words, rng)
    yield RIGHT, *right
    for state, share in ((TENTH, 0.1), ("a fifth wrong", 0.2), (THIRD, 1 / 3), ("all wrong", 1.0)):
        yield state, m.exchanged(right[0], share, rng), right[1]
    yield THREE, *(few := count(three))
    yield THREE_TENTH, m.exchanged(few[0], 0.1, rng), few[1]
    yield "vowels dealt anew", m.dealt(right[0], "vowels", rng), right[1]
    yield FREQUENCY, *count(words, m.by_rank(words, rng, m.FIFTY))
    yield "e and i exchanged in every third consonant", *count(words, m.turned(words, rng))
    yield from ((state, *count(some)) for state, some in {
        "four vowels, e = i": m.merged(words, rng, ("ei",)), "four vowels, o = u": m.merged(words, rng, ("ou",)),
        "slips in a tenth of the places": slips(words, rng),
        "three vowels, e and o for other syllables": other_syllables(words, rng),
        "three vowels, two schools of spelling": two_schools(words, rng),
        "three vowels, related words spelled alike": m.with_families(three, rng),
        "e and o only in a second language's words": m.half_and_half(as_i_and_u(words), other, rng)}.items())
    yield THREE_SEEN, *few, three


def lists_of(kind: str, language: str, lot: random.Random, rng: np.random.Generator):
    """Lists of a kind, each in all its states"""
    if kind == NONSENSE:
        yield from ([(NONSENSE, *count(m.nonsense(rng)))] for _ in range(LISTS[kind]))
        return
    pools, others = m.lists(which := 1 if kind in (FIRST, LIKE_A) else 2)[language], m.lists(which)
    turn = itertools.cycle(pools)
    make = LikeLinearA(pools[0], rng) if "like" in kind else lambda: m.draw(next(turn), lot)
    for _ in range(LISTS[kind]):
        words, other = make(), lot.choice([p for k, some in others.items() if k != language for p in some])
        yield states(words, rng, m.draw(other, lot))


def with_the_cells(signs, plain: np.ndarray, words, labels: np.ndarray) -> dict:
    """Every way is taken for Linear B's own once: what share of them has the two cells and is HOLD, OPEN, NOT_SEEN?"""
    x, there = tables(signs, plain, labels), have_the_cells(words, signs, labels)
    p = {k: 1 - np.searchsorted(np.sort(g := m.g(x[k])), g - 1e-9) / len(g) for k in (ALL, APART)}
    some = {k: [*map(m.label, y[there])] for k, y in ({"p": np.maximum(*p.values())} | p).items()}
    return {k: [round(y.count(a) / len(labels), 6) for a in m.LABELS] for k, y in some.items()}


def one_language(kind: str, language: str) -> dict:
    """{state: [{form of the count: p} of a list]}; every language has random numbers of its own"""
    lot, out = random.Random(f"r781, {kind}, {language}"), collections.defaultdict(list)
    rng = np.random.default_rng(lot.getrandbits(128))
    for some in lists_of(kind, language, lot, rng):
        for state, *x in some:
            labels = exchanges(x[0], rng)
            if state == THREE_SEEN:
                out[state].append(with_the_cells(*x, labels))
                continue
            both = counted(*x, labels)
            p = {"p": both["p"], ALL: both[ALL]["p"], APART: both[APART]["p"]}
            if state in (RIGHT, THREE, FREQUENCY, NONSENSE):
                p |= {LAST: counted(*x, labels, last=True)["p"],
                      SIMILAR: counted(*x, among_similar(x[0], rng, KNOWN_DEALS))["p"]}
                if "like" in kind:
                    p |= {k: counted(*x, exchanges(x[0], pairs=(two,)))["p"] for k, two in ((E_I, "ei"), (O_U, "ou"))}
            if state in WITH_R775:
                p["r775"] = m.test(x[0], "vowels", KNOWN_DEALS, rng)["p"]
            out[state].append({k: round(y, 5) for k, y in p.items()})
    return out


def rates(of: dict) -> dict:
    """Of 100 lists, every language alike: [HOLD, its middle 95% if languages are drawn again, OPEN, NOT_SEEN]"""
    names, out = sorted(of), {"languages": len(of), "lists": sum(map(len, of.values()))}
    lots = np.random.default_rng(SEED).integers(len(names), size=(2000, len(names)))
    shares = lambda y: y if isinstance(y, list) else [m.label(y) == a for a in m.LABELS]
    for form in next(iter(of.values()))[0]:
        x = np.array([np.mean([shares(p[form]) for p in of[k]], 0) for k in names], float)
        of_100 = lambda y: 100 * y / np.maximum(y.sum(-1, keepdims=True), 1e-12)
        ends = np.quantile(of_100(x[lots].sum(1))[:, 0], (0.025, 0.975))
        hold, *rest = of_100(x.sum(0))
        out[form] = [round(float(y), 1) for y in (hold, *ends, *rest)] if x.any() else None                # none has it
        if form == "p":
            out["each"] = dict(zip(names, of_100(x)[:, 0].round().astype(int).tolist()))
        if form == "r775":                               # a row for each label here, a column for each of R775's vowels
            two = [[np.mean([(m.label(p["p"]), m.label(p["r775"])) == (a, b) for p in of[k]]) for k in names]
                   for a in m.LABELS for b in m.LABELS]
            out["with R775"] = (100 * np.mean(two, 1)).reshape(3, 3).round(1).tolist()
    return out


def known_case(seconds: float = 1e9) -> None:
    """Goes on with the known cases (LINA_R781_KINDS: with these kinds of lists alone); writes the rates of all"""
    begin, left, rows = time.time(), 0, collections.defaultdict(dict)
    kept = json.loads(KNOWN_JSON.read_text("utf-8")) if KNOWN_JSON.is_file() else {}
    chosen = {NONSENSE: [*map(str, range(1, 21))], LIKE_A: m.LIKE, SECOND_LIKE: LIKE_SECOND}
    RAW.mkdir(parents=True, exist_ok=True)
    for kind in [x for x in os.environ.get("LINA_R781_KINDS", "; ".join(LISTS)).split("; ") if x in LISTS]:
        for language in chosen.get(kind) or m.lists(1 if kind == FIRST else 2):
            path = RAW / f"{kind}, {language}.json"
            if not path.is_file() and time.time() - begin < seconds:
                path.write_text(json.dumps(one_language(kind, language)), encoding="utf-8")
                print(f"{time.time() - begin:4.0f} s  {kind}, {language}", flush=True)
            left += not path.is_file()
    for path in sorted(RAW.glob("*.json"), key=lambda x: ([*LISTS].index(x.stem.rsplit(", ", 1)[0]), x.stem)):
        kind, language = path.stem.rsplit(", ", 1)
        for state, some in json.loads(path.read_text("utf-8")).items():
            rows[state if kind == NONSENSE else f"{kind}: {state}"][language] = some
    if not left:
        KNOWN_JSON.write_bytes(m.as_json({row: rates(of) for row, of in rows.items()} | {
            k: x for k, x in kept.items() if k in (REVIEW, READER)}).encode("utf-8"))
    print(f"R781, the known cases: {left} languages are left", flush=True)


# ------------------------------------------------------------------------------------------------ the run, the report
def all_counts(corpus: dict, registered: bool = False) -> dict:
    """All that the run finds"""
    at = m.words_of(corpus, registered=registered)
    words, rng = [*at], np.random.default_rng(SEED)
    signs, plain = count(words)
    labels, size = exchanges(signs, rng, DEALS), collections.Counter(min(6, len(w)) for w, _ in m.shared(words))
    if registered and (size != m.LENGTHS or len(labels) != WAYS):
        raise SystemExit("R781: not the words or the signs of the registration; nothing was counted.")

    def one(some, value=m.sound, damp=DAMP, pairs=PAIRS) -> dict:
        x = count(some, value)
        return counted(*x, exchanges(x[0], rng, DEALS, pairs), damp)

    beside = {LAST: counted(signs, plain, labels, last=True), E_I: one(words, pairs=("ei",)),
              O_U: one(words, pairs=("ou",)), SIMILAR: counted(signs, plain, among_similar(signs, rng, DEALS)),
              "without weights": one(words, damp=None), "Haghia Triada": one([w for w in words if m.HT in at[w]]),
              "found only elsewhere": one([w for w in words if m.HT not in at[w]]),
              "tablets and sealings": one(m.words_of(corpus, kinds=m.OFFICE, registered=registered)),
              "special signs written as the plain ones": one([
                  "-".join("".join(m.sound(s)) if m.sound(s) else s for s in w.split("-")) for w in words])}
    for c in "dkmnpqrst":
        beside[f"without the signs with {c.upper()}"] = one(words, m.without(lambda s, x, c=c: x[0] == c))
    both = counted(signs, plain, labels)
    return {"label": m.label(both["p"]), "words": len(m.shared(words)), "signs": len(signs.names), **both,
            "beside it": beside, "table": tables(signs, plain, signs.vowel[None, :], None)[ALL][0].astype(int).tolist()}


def results_lines(d: dict, known: dict) -> list:
    """The report in words"""
    row = lambda x: "".join(f"{x[k]['as_good']:7,}" for k in (ALL, APART)) + f"{x[ALL]['ways']:7,}   {x['p']:.4f}"
    out = ["R781 -- DOES LINEAR A TELL E FROM I, AND O FROM U? (registered)", "",
           f"Counted from {d['begin']} to {d['end']} UTC: {d['words']} words that count, {d['signs']} signs", "",
           f"THE COUNT THAT DECIDES: {d['label']}, p {m.chance(d['p'])}, the larger of two: of {d[ALL]['ways']:,} ways "
           f"Linear B's own is number {d[ALL]['as_good']:,} {ALL}, number {d[APART]['as_good']:,} {APART}", "",
           f"BESIDE IT, without a label: the number of Linear B's own way {ALL}, {APART}, of how many; the larger p;",
           "and of 100 known lists like Linear A how many have p < 0.01 with five vowels, and with mere variants"]
    for k, x in d["beside it"].items():
        of = [like_linear_a(known, state, k)[0] for state in (RIGHT, THREE)] if k in (LAST, E_I, O_U, SIMILAR) else []
        out.append(f"   {k:42}{row(x)}" + "".join(f"{y:7.1f}" for y in of))
    lost = known[REVIEW]["without one consonant, five vowels"]["of 100 of these lose it without at least one consonant"]
    out += [f"   ({LAST}: that signs with e stand last about twice as often was known before)", f"   (without one "
            f"consonant: of 100 known lists with five vowels and a HOLD {lost} lose it without at least one)", "",
            "THE TABLE AS COUNTED, without weights: the sign's vowel by the next sign's, then by plain vowels",
            "     " + "".join(f"{v:>5}" for v in VOWELS + VOWELS.upper())]
    out += [f"   {v} " + "".join(f"{n:5}" for n in x) for v, x in zip(VOWELS, d["table"])]
    out += ["", f"HOW OFTEN {d['label']} COMES IN KNOWN LISTS, of 100: {'; '.join([*LISTS][:4])}",
            f"(like Linear A in C. Tsirkas's two numbers too: {known[READER]['in words'][d['label']]})"]
    k = {HOLD: 0, OPEN: 3, NOT_SEEN: 4}[d["label"]]
    for state in [x.removeprefix(f"{FIRST}: ") for x in known if x.startswith(FIRST)]:
        out.append(f"   {m.in_words(state):46}" + "".join(
            f"{x['p'][k]:7.1f}" if (x := known[f"{kind}: {state}"])["p"] else "   none" for kind in [*LISTS][:4]))
    out += ["", "FOR THE RECORD", d["for_the_record"], "", f"IN THE PAPER ({d['in_the_paper_is']})"]
    return out + [d["in_the_paper"]]


def selftest(say=print) -> bool:
    """Cases with a known answer. No file of Linear A is opened, no local list is needed"""
    passed, known, r761 = [], json.loads(KNOWN_JSON.read_text("utf-8")), m.r767().R761

    def check(what: str, got, want) -> None:
        passed.append(got == want)
        say(f"as it should be: {what}: {got}" if got == want else f"WRONG: {what}: {got}, not {want}")

    signs, plain = count(["te-ki-a", "ti-ke-u", "pu2-po-ti", "pu-te", "te-ki-ta", "te-ki-ra", "pa-ki-a"])
    check("KE and KI before plain vowels", (signs.names[:2], plain[:2].astype(int).tolist()), (
        ["ke", "ki"], [[0, 0, 0, 0, 1], [1, 0, 0, 0, 0]]))
    labels = exchanges(signs)
    check("ways for K, T and P; each once; Linear B's own first", ([len(x) for _, x in ways(signs)], len(labels), len(
        {*map(tuple, labels)}), labels[0].tolist()), ([2, 2, 3], 12, 12, signs.vowel.tolist()))
    names = [w for k in ("the others", "Greek beyond doubt") for w in r761.linear_b()[f"names of Knossos, {k}"]]
    d = all_counts(r761.in_the_form_of_linear_a(names))
    check(f"names of Knossos in the form of Linear A's records, {d['words']} words", d["label"], HOLD)
    d |= {"begin": "-", "end": "-", **texts(d, known)}
    check("its report without a gap", re.findall(r"[{}]|\bnan\b", "\n".join(results_lines(d, known))), [])
    rng, luck = np.random.default_rng(SEED), 0
    for _ in range(40):
        x = count(m.merged([*map(m.signs_of, names)], rng))
        luck += m.label(counted(*x, exchanges(x[0], rng))["p"]) == HOLD
    check(f"the same with e and i, o and u as mere variants, 40 times: HOLD {luck} times, at most 2", luck <= 2, True)
    for n in (20, 200, 2000):
        two = texts({"p": n / WAYS, **dict.fromkeys((ALL, APART), {"as_good": n, "ways": WAYS, "p": n / WAYS})}, known)
        size = [m.length(two[k]) for k in ("for_the_record", "in_the_paper")]
        check(f"{m.label(n / WAYS)}: {size[0]} and {size[1]} words, at most 90 and 35, no gap", (
            size[0] <= 90, size[1] <= 35, re.findall(r"[{}]|\bnan\b", " ".join(two.values()))), (True, True, []))
    return all(passed)


PINNED = ("analysis/r781_e_and_i_o_and_u.py", "analysis/r775_sounds_inside.py", "analysis/r767_two_consonants.py",
          "analysis/r761_words_and_towns.py", "tests/test_r781_e_and_i_o_and_u.py", "reports/r781/known_cases.json",
          "data/corpus_2026_12_25/linear_a_2026_12_25.json")


def registered() -> None:
    """The one run on Linear A"""
    if any(os.environ.get(x) for x in ("LINA_ROOT", "LINA_R781_FOLDER")):
        raise SystemExit("R781: LINA_ROOT and LINA_R781_FOLDER are for trials elsewhere; nothing was counted.")
    if OUT_JSON.exists():
        raise SystemExit(f"R781: the one run has been made (reports/r781/{OUT_JSON.name}); nothing was counted.")
    begin = m.utc()
    if begin < NOT_BEFORE:
        raise SystemExit(f"R781: the registration promises that the run is not made before {NOT_BEFORE} UTC; nothing "
                         "was counted.")
    text = REGISTRATION.read_text("utf-8") if REGISTRATION.is_file() else ""
    want = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", text, re.M))
    if other := [f for f in PINNED if not (ROOT / f).is_file() or m.sha(ROOT / f) != want.get(f)]:
        raise SystemExit(f"R781: not the registered files: {', '.join(other)}; nothing was counted.")
    if not selftest(say=lambda line: None):
        raise SystemExit("R781: the self-test failed; nothing was counted.")
    print(f"R781, the registered run: begin {begin} UTC", flush=True)
    corpus, known = json.loads(m.CORPUS.read_text("utf-8")), json.loads(KNOWN_JSON.read_text("utf-8"))
    d = {"round": "r781", "registered": True, "corpus_sha256": m.sha(m.CORPUS), "begin": begin,
         **all_counts(corpus, registered=True), "end": m.utc()}
    d |= texts(d, known)
    OUT_JSON.write_bytes(m.as_json(d).encode("utf-8"))
    OUT_RESULTS.write_bytes(("\n".join(results_lines(d, known)) + "\n").encode("utf-8"))
    print(OUT_RESULTS.read_text("utf-8"))
    print(f"R781, the registered run: end {d['end']} UTC", flush=True)


def main(argv: list) -> None:
    if argv == ["--selftest"]:
        raise SystemExit(0 if selftest() else "R781: the self-test failed")
    if argv[:1] == ["--known-case"] and len(argv) < 3 and all(x.isdigit() for x in argv[1:]):
        return known_case(*map(float, argv[1:]))
    if argv != ["--registered"]:
        raise SystemExit(BAN)
    registered()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
