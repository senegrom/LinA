"""
R774 (registered: docs/R774_PHAISTOS_DISK_REGISTRATION.md): TWO ARGUMENTS THAT THE PHAISTOS DISK IS IN LINEAR A'S
LANGUAGE, TRIED ON KNOWN LANGUAGES
======================================================================================================================

Why. The Phaistos Disk is the only text in its script. B. Davis argues in two ways, from pairs of neighbouring signs,
that it is in Linear A's language, and says openly that this is no proof. Both arguments are tried here on texts in
known languages, treated as the Disk is: how often does as much come out if text and list are in one language, and how
often if they are not?

WORDS USED
    pair         two neighbouring signs inside a word. Each different pair counts once. A pair OCCURS if a word of the
                 list has these two signs side by side in this order
    look-alike   a sign of the Disk that looks like a sign of Linear A: fourteen in Davis 2018, one more in 2026
    value        the sign of Linear A for which a sign of the Disk is taken. In a known text a look-alike has its RIGHT
                 value if it stands for the very sign that it is
    list         Linear A's words, with the unbroken pieces of broken ones; or as many names, or words of tablets
    by shape     a known text is like the Disk by shape if it has as many words, of the same lengths, 40 to 50 different
                 signs and 100 to 130 pairs, and its look-alikes are as frequent among its signs as those of the Disk
    made like    a text of as many different words, of the same lengths, chosen so that each of its look-alikes has as
    the Disk     many different partners before and after it as on the Disk

THE FIRST ARGUMENT, THE BAR OF 2018. How many pairs of the fourteen look-alikes with each other occur, against the same
if their values are dealt anew among them? The value of 2018 is the distance from the mean in standard deviations, here
over all ways to deal them and not by lot. Davis's bar is 2. The label:
    TELLS          texts reach the bar at least 1.5 times as often against names in their own language as against names
                   of other families, and the middle 95% of the difference, languages drawn again, lies above 0
    DOES_NOT_TELL  everything else
THE SECOND, THE FIT OF 2026. Two look-alikes exchange their values, one gets a new one, and one is set free; then the
other signs get those values with which the most pairs occur. Davis's solution has 108 of all 115 pairs, and 88 of the
93 that hold a sign other than the fourteen look-alikes whose values Davis keeps. The label:
    ADDS           at most 5 of 100 texts in other languages reach 88 of 93 against Linear A's list, both with the right
                   values of their look-alikes and with those of the Disk
    ADDS_LITTLE    everything else
Both labels come from texts by shape in the 28 languages of half B; every line was drawn before, on the 29 of half A.
They hold for the numbers as they are, not as they are printed.

THE DISK STANDS BESIDE THEM without a label. It is counted once, when the labels stand in the report: the value of 2018
on today's lists; all pairs after changes like Davis's, made by rule; the pairs outside the look-alikes; the steps of
2026 imitated; the Disk read from the centre outwards; its rewirings; the look-alikes of Y. Duhoux (1983); consonants
and vowels, and words like those of Linear A. Beside each number stands how often texts made like the Disk have as
much, and how many times as often a value like it comes in the same language as in another whose look-alikes are right
too, and as in one whose look-alikes mean nothing. Shares of pairs are counted from the average of the texts in other
languages on the same kind of list.

THE BAN. Before the registered run nobody counts the Disk against a list of Linear A or opens the languages of half B.
The program refuses both, the Disk in disguise too.

Usage: r774_phaistos_disk.py --registered [--minutes n]  checks the hashes of the registration, counts, writes the
                                                         report; only once. Stopped, or after n minutes, the same
                                                         command goes on from there
       r774_phaistos_disk.py --selftest                  cases with a known answer, a whole run on made-up languages
       r774_phaistos_disk.py --known-case [--minutes n]  half A, Linear B, Linear A's own words (about 40 minutes)
Local files that are not in the repository are named by LINA_R770_LISTS, LINA_R774_DECLARATION and LINA_R736_INPUTS
(reports/r774/README.md). Standard library only. If numba is there, the two searches take minutes instead of hours, with
the same numbers.
"""
from __future__ import annotations

import collections
import functools
import hashlib
import html
import importlib.util
import itertools
import json
import math
import os
import random
import re
import statistics
import sys
import time
import unicodedata
import zipfile
from pathlib import Path

try:
    if os.environ.get("LINA_R774_PLAIN"):                                             # for the tests: without numba
        raise ImportError
    import numba
    import numpy
except ImportError:
    numba = numpy = None

ROOT = Path(__file__).resolve().parents[1]
REGISTRATION = ROOT / "docs" / "R774_PHAISTOS_DISK_REGISTRATION.md"
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
HOMER_TSV = ROOT / "reports" / "r765" / "greek_words_cited_from_homer.tsv"
FOLDER = ROOT / "reports" / "r774"
DISK_TSV, LANGUAGES_TSV, KNOWN_JSON = FOLDER / "disk.tsv", FOLDER / "languages.tsv", FOLDER / "known_cases.json"
OUT_JSON, SO_FAR = FOLDER / "phaistos_disk.json", FOLDER / "counted_so_far.json"
OUT_RESULTS = ROOT / "analysis" / "r774_phaistos_disk_results.txt"
BAN = ("R774: nobody counts the Phaistos Disk against a list of Linear A, or opens the languages of half B, but in the "
       "one registered run; nothing was counted.")


# -------------------------------------------------------------------------------------- words, pairs, texts, the Disk
def pairs_of(words) -> set:
    """The different pairs of neighbouring signs inside the words"""
    return {pair for w in words for pair in zip(w, w[1:])}


def partners(pairs) -> tuple:
    """({sign: how many different signs follow it}, {sign: how many precede it})"""
    return collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)


class Words:
    """A list of words as the counts see it: its pairs, its signs and their partners"""

    def __init__(self, words, more=()):
        self.words = set(words)
        self.pairs = pairs_of(self.words) | set(more)
        self.after, self.before = partners(self.pairs)
        self.signs = sorted({*self.after, *self.before})

    @functools.cached_property
    def often(self) -> collections.Counter:
        """In how many places of the words a sign stands"""
        return collections.Counter(s for w in self.words for s in w)

    @functools.cached_property
    def holding(self) -> collections.Counter:
        """How many words hold a pair"""
        return collections.Counter(p for w in self.words for p in set(zip(w, w[1:])))


class Text:
    """A text whose signs have no known value: the Phaistos Disk, or a known text in its place. shape: {look-alike: the
    value of the sign that it looks like}, fifteen; first: the fourteen of 2018; kept: the values from which the fit of
    2026 begins, fourteen; nine: the look-alikes of 1983; solution: the values of all signs in the end, if there are"""

    def __init__(self, words, shape: dict, first, kept: dict, nine: dict, solution: dict | None = None, pairs=None):
        self.words = [tuple(w) for w in words]
        self.pairs = pairs_of(self.words) if pairs is None else pairs
        self.shape, self.first, self.kept, self.nine, self.solution = shape, set(first), kept, nine, solution or {}
        self.often = collections.Counter(s for w in self.words for s in w)
        self.after, self.before = partners(self.pairs)

    def among(self, some) -> list:
        """The pairs of these signs with each other"""
        return sorted(p for p in self.pairs if p[0] in some and p[1] in some)

    def with_pairs(self, pairs: set) -> Text:
        """The same signs and look-alikes with other pairs"""
        return Text(self.words, self.shape, self.first, self.kept, self.nine, pairs=pairs)

    def turned(self) -> Text:
        """Read from the other end: every pair the other way round"""
        return self.with_pairs({(b, a) for a, b in self.pairs})


def table(path: Path) -> list:
    """The rows of a TSV file without its lines of comment"""
    head, *rows = (x.split("\t") for x in path.read_text(encoding="utf-8").splitlines() if x and x[0] != "#")
    return [dict(zip(head, row)) for row in rows]


@functools.lru_cache(None)
def the_disk() -> Text:
    """The Phaistos Disk with the look-alikes of B. Davis and Y. Duhoux. Nothing is held against a list here."""
    rows = table(DISK_TSV)
    signs = [r for r in rows if r["kind"] == "sign"]
    of = lambda column: {r["name"]: r[column] for r in signs if r[column] != "-"}
    return Text([r["signs"].split("-") for r in rows if r["kind"] == "word"], of("shape"),
                [r["name"] for r in signs if r["year"] == "2018"], of("kept"), of("duhoux"), of("found"))


def pattern(words) -> list:
    """The words with a number for each sign, by its first place: a text in disguise has the same pattern"""
    number = {}
    return [[number.setdefault(s, len(number)) for s in w] for w in words]


# --------------------------------------------------------------------------- the value of 2018, over all ways to deal
def sums(pairs: set) -> dict:
    """What the closed form needs to know of a set of pairs: how many are of two different signs (`ones`), of a sign
    with itself (`twins`) and stand the other way round as well (`back`); and how many ordered couples of pairs have
    the first sign in common, the second, the second of one and the first of the other (`chain`), none (`apart`), or
    join a twin to a pair that begins with it, ends with it, does not hold it, or to another twin"""
    after, before = partners({p for p in pairs if p[0] != p[1]})
    twins = {a for a, b in pairs if a == b}
    ones, back = sum(after.values()), sum(a != b and (b, a) in pairs for a, b in pairs)
    first, second = sum(k * k for k in after.values()) - ones, sum(k * k for k in before.values()) - ones
    chain = sum(k * before[s] for s, k in after.items()) - back
    begins, ends = sum(after[s] for s in twins), sum(before[s] for s in twins)
    return {"ones": ones, "twins": len(twins), "back": back, "first": first, "second": second, "chain": chain,
            "apart": ones * ones - first - second - 2 * chain - ones - back, "begins": begins, "ends": ends,
            "other": len(twins) * ones - begins - ends, "two twins": len(twins) * (len(twins) - 1)}


def value(pairs, inside) -> float:
    """The value of 2018: by how many standard deviations the number of `pairs` that occur (are `inside`) lies above the
    mean, if the values are dealt anew among the signs that stand in a pair; exactly, over all ways to deal them. 0 if
    every way gives the same number"""
    pairs = set(pairs)
    signs = sorted({s for p in pairs for s in p})
    there = {(a, b) for a in signs for b in signs if (a, b) in inside}
    t, u, n = sums(pairs), sums(there), len(signs)
    both = lambda *names: sum(t[k] * u[k] for k in names)
    two = n * (n - 1) or 1                       # so many ways to choose the values of two signs, of three, of four
    three, four = two * (n - 2) or 1, two * (n - 2) * (n - 3) or 1
    mean = both("ones") / two + both("twins") / n
    square = (both("apart") / four + (both("first", "second") + 2 * both("chain", "other")) / three
              + (both("ones", "back", "two twins") + 2 * both("begins", "ends")) / two + both("twins") / n)
    spread = square - mean * mean
    return (len(pairs & there) - mean) / math.sqrt(spread) if spread > 1e-9 else 0.0


# ------------------------------------------------------------------------------------------ the two searches: engines
# Whole numbers alone, and random numbers of their own (x becomes 48271 x modulo 2^31 - 1): numba changes no result
PRIME = 2 ** 31 - 1
quick = numba.njit if numba else lambda function: function


def numbers(some, small: bool = False):
    """Whole numbers as the engines take them: an array for numba, else a list"""
    return numpy.array(some, dtype=numpy.int8 if small else numpy.int64) if numba else list(some)


@functools.lru_cache(None)
def cooling(hot: float, cold: float, stages: int, far: int):
    """For each stage and each loss below `far`: the loss is taken if the next random number lies below this one"""
    heat = [hot * (cold / hot) ** (i / (stages - 1)) for i in range(stages)]
    return numbers([int(PRIME * round(math.exp(-loss / t), 9)) for t in heat for loss in range(far)])


@quick
def climb(partner, start, middle, itself, inside, width, now, owner, movers, offers, home, free, cool, stages, far,
          stay, x, best):
    """The best fit by annealing. Sign s has the value now[s]; its followers are partner[start[s]:middle[s]], then
    come its forerunners up to start[s + 1]; itself[s] is 1 if it stands beside itself; inside[a * width + b] is 1 if
    the pair of values a, b occurs. A step gives one of the `movers` a value of the `offers`, in exchange if another
    sign has it. home[s]: the value that a look-alike has at first, else -1; at most `free` of them may have another.
    Returns the most pairs that occurred, with their values in `best`"""
    hits = changed = 0
    for s in range(len(now)):
        best[s] = now[s]
        hits += itself[s] * inside[now[s] * width + now[s]]
        for k in range(start[s], middle[s]):
            hits += inside[now[s] * width + now[partner[k]]]
    top = hits
    for stage in range(stages):
        for _ in range(stay):
            x = x * 48271 % 2147483647
            s = movers[x % len(movers)]
            x = x * 48271 % 2147483647
            u, v, more = offers[x % len(offers)], now[s], 0
            if free > 0 and home[s] >= 0 and v != home[s]:
                x = x * 48271 % 2147483647
                if x % 4 == 0:
                    u = home[s]
            if u == v:
                continue
            r = owner[u]                                                       # the sign that has this value, or -1
            if free > 0:
                if home[s] >= 0:
                    more += (u != home[s]) * 1 - (v != home[s]) * 1
                if r >= 0 and home[r] >= 0:
                    more += (v != home[r]) * 1 - (u != home[r]) * 1
                if changed + more > free:
                    continue
            new, old = u * width, v * width
            gain = itself[s] * (inside[new + u] - inside[old + v])
            for k in range(start[s], start[s + 1]):
                p = partner[k]
                q = now[p] * width
                if k < middle[s]:
                    gain += inside[new + v] - inside[old + u] if p == r else inside[new + now[p]] - inside[old + now[p]]
                else:
                    gain += inside[old + u] - inside[new + v] if p == r else inside[q + u] - inside[q + v]
            if r >= 0:
                gain += itself[r] * (inside[old + v] - inside[new + u])
                for k in range(start[r], start[r + 1]):
                    p = partner[k]
                    q = now[p] * width
                    if p != s and k < middle[r]:
                        gain += inside[old + now[p]] - inside[new + now[p]]
                    elif p != s:
                        gain += inside[q + v] - inside[q + u]
            if gain < 0:
                if -gain >= far:
                    continue
                x = x * 48271 % 2147483647
                if x >= cool[stage * far - gain]:
                    continue
            now[s], owner[u], owner[v] = u, s, r
            if r >= 0:
                now[r] = v
            hits += gain
            changed += more
            if hits > top:
                top = hits
                for k in range(len(now)):
                    best[k] = now[k]
    return top


@quick
def gather(signs, at, first, many, group, chosen, taken, width, met, seen, after, before, role, goal_after, goal_before,
           limits, cool, stages, far, stay, x):
    """Words for a text in which some signs have a given number of partners, by annealing over exchanges of words.
    Word w is signs[at[w]:at[w + 1]]; place i takes one of the many[g] words from first[g] on, with g = group[i];
    chosen[i] is there now, and in the end. role[a]: which look-alike sign a stands for, or -1; it shall have
    goal_after different signs after it and goal_before before it. limits: least and most signs, least and most pairs,
    and how many pairs the look-alikes shall have with each other"""
    off = kinds = pairs = inner = i = old = new = 0
    cost = 1 << 30
    for a in range(width):
        if role[a] >= 0:
            off += goal_after[role[a]] + goal_before[role[a]]
    for step in range(-len(group), stages * stay):
        if step < 0:                                                           # at first the words that are there
            i = step + len(group)
        else:
            x = x * 48271 % 2147483647
            i = x % len(group)
            x = x * 48271 % 2147483647
            old, new = chosen[i], first[group[i]] + x % many[group[i]]
            if taken[new]:
                continue
        for turn in range(4):                # the old word out, the new one in; if it is not kept, the same undone
            if step < 0 and turn != 1:
                continue
            if turn == 2:
                now = (10 * off + 15 * (max(0, limits[0] - kinds) + max(0, kinds - limits[1]))
                       + 7 * (max(0, limits[2] - pairs) + max(0, pairs - limits[3]))
                       + 8 * max(0, abs(inner - limits[4]) - 1))
                x = x * 48271 % 2147483647
                worse = now - cost
                if worse <= 0 or worse < far and x < cool[step // stay * far + worse]:
                    cost, chosen[i], taken[old], taken[new] = now, new, 0, 1
                    break
            w, d = chosen[i] if step < 0 else old if turn in (0, 3) else new, 1 if turn % 2 else -1
            if step < 0:
                taken[w] = 1
            for k in range(at[w], at[w + 1]):
                a = signs[k]
                kinds += d * (seen[a] == (d < 0))
                seen[a] += d
                if k + 1 < at[w + 1]:
                    b = signs[k + 1]
                    if met[a * width + b] == (d < 0):                        # the pair comes, or goes, altogether
                        pairs += d
                        j, m = role[a], role[b]
                        if j >= 0:
                            off -= abs(after[a] - goal_after[j])
                            after[a] += d
                            off += abs(after[a] - goal_after[j])
                        if m >= 0:
                            off -= abs(before[b] - goal_before[m])
                            before[b] += d
                            off += abs(before[b] - goal_before[m])
                        if j >= 0 and m >= 0:
                            inner += d
                    met[a * width + b] += d
    return off


# --------------------------------------------------------------------------- the best fit, and what Davis did by rule
RUNS, STEPS, STAGES, FAR, HEAT = 20, 150_000, 60, 24, (0.8, 0.15)


def fit(pairs, given: dict, inside: Words, seed: str, free: int = 0, runs: int = RUNS, steps: int = STEPS) -> tuple:
    """(how many of the pairs occur at best, {sign: value}). The given signs keep their values, but for `free` of them;
    every other sign gets a value of the list, no value twice. The best of so many runs of so many steps"""
    signs = sorted({s for p in pairs for s in p} | set(given))
    values = inside.signs + sorted(set(given.values()) - set(inside.signs))
    values += [f"?{i}" for i in range(len(signs) - len(values))]              # values without a pair, if there are few
    no, at = ({s: i for i, s in enumerate(some)} for some in (signs, values))
    width, there = len(values), [0] * len(values) ** 2
    for a, b in inside.pairs:
        there[at[a] * width + at[b]] = 1
    partner, start, middle = [], [0], []
    for s in signs:
        partner += [no[b] for a, b in sorted(pairs) if a == s != b]
        middle.append(len(partner))
        partner += [no[a] for a, b in sorted(pairs) if b == s != a]
        start.append(len(partner))
    home = [at[given[s]] if s in given else -1 for s in signs]
    movers, left = [i for i in no.values() if free or home[i] < 0], [i for i in range(width) if i not in home]
    if not movers:
        return occur(pairs, given, inside), dict(given)
    itself = [int((s, s) in pairs) for s in signs]
    fixed = [*map(numbers, (partner, start, middle, itself)), numbers(there, True), width]
    moves = [numbers(movers), numbers(range(width) if free else left), numbers(home), free, cooling(*HEAT, STAGES, FAR)]
    rng, top = random.Random(f"fit {seed}"), (-1, {})
    for _ in range(runs):
        rest = iter(rng.sample(left, len(left)))
        now, owner, best = [h if h >= 0 else next(rest) for h in home], [-1] * width, numbers([0] * len(signs))
        for i, v in enumerate(now):
            owner[v] = i
        hits = climb(*fixed, numbers(now), numbers(owner), *moves, STAGES, FAR, max(1, steps // STAGES),
                     rng.randrange(1, PRIME), best)
        if hits > top[0]:
            top = int(hits), {s: values[best[i]] for s, i in no.items()}
    return top


def occur(pairs, values: dict, inside: Words) -> int:
    """How many of the pairs occur with these values"""
    return sum((values[a], values[b]) in inside.pairs for a, b in pairs)


def changes(text: Text, inside: Words) -> dict:
    """Section 3 of Davis 2026. Among the pairs of the look-alikes with each other: the exchange of two values and the
    one new value that together make the most of them occur (12 and 38; 25). Then the look-alike that fits worst is
    set free, if two of its pairs or more do not occur (45). {sign: value} of those that keep one"""
    given, pairs = text.shape, text.among(text.shape)
    of = {s: [p for p in pairs if s in p] for s in sorted(given)}
    unused = [v for v in inside.signs if v not in given.values()]
    top, best = occur(pairs, given, inside), given
    for two in [(), *itertools.combinations(of, 2)]:
        now = {**given, **{s: given[r] for s, r in zip(two, two[::-1])}}
        hits = occur(pairs, now, inside)
        if hits > top:
            top, best = hits, now
        for s in of:
            rest = hits - occur(of[s], now, inside)
            if s in two or rest + len(of[s]) <= top:
                continue
            for v in unused:
                more = {**now, s: v}
                if rest + occur(of[s], more, inside) > top:
                    top, best = rest + occur(of[s], more, inside), more
    missing = {s: len(some) - occur(some, best, inside) for s, some in of.items() if some}
    worst = max(missing, key=lambda s: (missing[s] / len(of[s]), missing[s]), default=None)
    return {s: v for s, v in best.items() if s != worst or missing[s] < 2}


def changed(text: Text, inside: Words, seed: str, **how) -> tuple:
    """(how many pairs of the text occur, {sign: value}) after such changes and the best fit of all other signs"""
    return fit(text.pairs, changes(text, inside), inside, seed, **how)


def by_steps(text: Text, inside: Words) -> int:
    """Section 4 of Davis 2026, imitated: how many pairs occur in the end. The signs without a value get one after the
    other, first the sign with the most pairs with signs that have one: the value with which the most of these pairs
    occur; of several those that leave the most to the pairs with signs that are still open; at last the one whose pairs
    stand in the most words. The look-alike that was set free comes last"""
    now, pairs = changes(text, inside), sorted(text.pairs)
    of, could = {s: [p for p in pairs if s in p] for s in sorted(text.often)}, {}     # could: the best values of a sign
    put = lambda s, v, p: tuple(v if x == s else now.get(x) for x in p)
    known = lambda s: sum(all(x == s or x in now for x in p) for p in of[s])
    waiting = sorted(of.keys() - now.keys(), key=lambda s: s in text.shape)
    while waiting:
        s = max(waiting, key=lambda s: (s not in text.shape, known(s), len(of[s]), s))
        waiting.remove(s)
        free = unused = [v for v in inside.signs if v not in now.values()]

        def leaves(v) -> int:
            """With how many open neighbours of s a pair can still occur, if s gets the value v"""
            others = [(a, b, b if a == s else a) for a, b in of[s] if a != b and not {a, b} - {s} <= now.keys()]
            return sum(any(((v, u) if a == s else (u, v)) in inside.pairs for u in could.get(o, unused) if u != v)
                       for a, b, o in others)

        for good in (lambda v: sum(put(s, v, p) in inside.pairs for p in of[s]), leaves):
            hits = {v: good(v) for v in free}
            free = [v for v in free if hits[v] == max(hits.values())]
        if 1 < len(free) <= 12:
            could[s] = free
        now[s] = max(free, key=lambda v: (sum(inside.holding[put(s, v, p)] for p in of[s]), inside.often[v]))
    return occur(pairs, now, inside)


def rewired(text: Text, rng: random.Random) -> Text:
    """The same signs, each with as many partners after and before it, but others: second signs exchanged by lot"""
    pairs, there = sorted(text.pairs), set(text.pairs)
    for _ in range(20 * len(pairs)):
        i, j = rng.randrange(len(pairs)), rng.randrange(len(pairs))
        (a, b), (c, d) = pairs[i], pairs[j]
        if a != c and b != d and (a, d) not in there and (c, b) not in there:
            there = there - {(a, b), (c, d)} | {(a, d), (c, b)}
            pairs[i], pairs[j] = (a, d), (c, b)
    return text.with_pairs(there)


def against_its_rewirings(text: Text, inside: Words, seed: str, times: int, runs: int = RUNS, **how) -> list:
    """[by how many standard deviations more pairs of the text occur, after changes like Davis's, than of its
    rewirings; of 100 rewirings, how many reach as many]; all of them searched with a quarter of the runs"""
    rng, runs = random.Random(f"rewired {seed}"), max(1, runs // 4)
    hits = [changed(rewired(text, rng), inside, f"{seed} {i}", runs=runs, **how)[0] for i in range(times)]
    mine, spread = changed(text, inside, f"{seed} itself", runs=runs, **how)[0], statistics.pstdev(hits)
    return [(mine - statistics.mean(hits)) / spread if spread else 0.0, 100 * sum(h >= mine for h in hits) / times]


# ------------------------------------------------------------------------------------------------ texts like the Disk
SIGNS, PAIRS, INNER = (40, 50), (100, 130), 4              # by shape; pairs of the look-alikes with each other +- INNER
CLOSE_SIGNS, CLOSE_PAIRS = 2, 4                       # made like the Disk: so many signs and pairs more or less at most
WORK, STAY, LOSS, WARM = 90_000, 1_500, 160, (25.0, 1.2)                       # the choice of words: steps and cooling


def short_of(want: collections.Counter, there: dict) -> collections.Counter:
    """How many words of each length are wanted, if those that are not there are made up by the next shorter ones, and
    what then lacks of the shortest by longer ones, as far as there are any"""
    want = collections.Counter(want)
    top = max(want)
    for n, other in [*((n, n - 1) for n in range(top, 2, -1)), *((n, n + 1) for n in range(2, top))]:
        lack = max(0, want[n] - there.get(n, 0))
        want[n], want[other] = want[n] - lack, want[other] + lack
    want[top] = min(want[top], there.get(top, 0))
    return +want


def text_like(running: list, disk: Text, rng: random.Random, tries: int = 40) -> list | None:
    """A known text like the Disk by shape: as many words of each length, in the order of a running text from a place by
    lot on, with 40 to 50 different signs and 100 to 130 pairs. None if no try brings that"""
    want = short_of(map(len, disk.words), collections.Counter(map(len, running)))
    for _ in range(tries if running else 0):
        left, words, begin = collections.Counter(want), [], rng.randrange(len(running))
        for i in range(begin, begin + len(running)):
            w = running[i % len(running)]
            if left[len(w)] > 0:
                left[len(w)] -= 1
                words.append(w)
                if len(words) == len(disk.words):
                    break
        if (len(words) == len(disk.words) and SIGNS[0] <= len({s for w in words for s in w}) <= SIGNS[1] and
                PAIRS[0] <= len(pairs_of(words)) <= PAIRS[1]):
            return words
    return None


def stand_ins(words, disk: Text, look, rng: random.Random, allowed=None, tries: int = 200) -> dict | None:
    """{look-alike of the Disk: the sign of a known text that stands for it}: as frequent among the signs of its text
    (ties by lot), with about as many pairs among them, each in one at least. allowed: the signs that can stand for one,
    if not all; then the nearest by rank does. None if no try brings that"""
    often, pairs = collections.Counter(s for w in words for s in w), pairs_of(words)
    goal, ranked = len(disk.among(look)), lambda some: sorted(some, key=lambda s: (-some[s], rng.random()))
    if len(often.keys() & (allowed or often)) < len(look):
        return None
    for _ in range(tries):
        rank, theirs = {s: i for i, s in enumerate(ranked(often))}, ranked(disk.often)
        free, out = [s for s in rank if allowed is None or s in allowed], {}
        for i, k in enumerate(theirs):
            if k in look:
                out[k] = min(free, key=lambda s: (abs(rank[s] - i), rank[s]))
                free.remove(out[k])
        some = set(out.values())
        inner = [p for p in pairs if some.issuperset(p)]
        if abs(len(inner) - goal) <= INNER and len({s for p in inner for s in p}) == len(some):
            return out
    return None


def words_like(pool, disk: Text, role: dict, rng: random.Random, close: bool = True, work: int = WORK) -> list:
    """The words of a text made like the Disk: as many different ones, of the same lengths (at most half of the pool's
    words of one length), chosen so that each sign role[k] has as many partners after and before it as the look-alike k
    on the Disk, with as many signs (45, 2 more or less), pairs (115, 4) and pairs among the look-alikes (25, 1). Not
    `close`: words by lot, by shape alone"""
    of, longest = collections.defaultdict(list), max(map(len, disk.words))
    for w in sorted({w for w in pool if 2 <= len(w) <= longest}):
        of[len(w)].append(w)
    want = short_of(map(len, set(disk.words)), {n: len(some) // 2 for n, some in of.items()})
    lengths, first, group, chosen = sorted(want), [0], [], []
    for g, n in enumerate(lengths):
        chosen += [first[g] + i for i in rng.sample(range(len(of[n])), want[n])]
        group += [g] * want[n]
        first.append(first[g] + len(of[n]))
    order = [w for n in lengths for w in of[n]]
    names = sorted({s for w in order for s in w} | set(role.values()))
    no, part = {s: i for i, s in enumerate(names)}, [-1] * len(names)
    for j, k in enumerate(role):
        part[no[role[k]]] = j
    goal = [[some[k] for k in role] or [0] for some in (disk.after, disk.before)]
    near = lambda n, more: (n - more, n + more)
    limits = [*(near(len(disk.often), CLOSE_SIGNS) if close else SIGNS),
              *(near(len(disk.pairs), CLOSE_PAIRS) if close else PAIRS), len(disk.among(role))]
    nought, stages, chosen = lambda n=len(names): numbers([0] * n), max(2, work // STAY), numbers(chosen)
    gather(numbers([no[s] for w in order for s in w]), numbers([0, *itertools.accumulate(map(len, order))]),
           numbers(first), numbers([len(of[n]) for n in lengths]), numbers(group), chosen, nought(len(order)),
           len(names), nought(len(names) ** 2), nought(), nought(), nought(), numbers(part), *map(numbers, goal),
           numbers(limits), cooling(*WARM, stages, LOSS), stages, LOSS, STAY, rng.randrange(1, PRIME))
    return [order[i] for i in chosen]


def roles(pool: Words, disk: Text, look, rng: random.Random, inside: Words | None = None, goal: dict = {}) -> dict:
    """{look-alike k: the sign of the pool that shall stand for it}, those with the most partners on the Disk first, a
    little by lot. With a list (`inside`): a sign of the list that has about as many partners there as goal[k] says
    (after it, before it). Without: one that has about the same rank by its partners in the pool as k on the Disk.
    Either way one with more partners in the pool than k has on the Disk"""
    rank = lambda x: sorted(sorted({*x.after, *x.before}), key=lambda s: (-x.after[s] - x.before[s], rng.random()))
    free, theirs, out = {s: i for i, s in enumerate(rank(pool)) if inside is None or s in inside.often}, rank(disk), {}
    for k in sorted(look, key=lambda k: (-disk.after[k] - disk.before[k], k)):
        lacks = lambda s: max(0, disk.after[k] + 1 - pool.after[s]) + max(0, disk.before[k] + 1 - pool.before[s])
        if inside is None:
            unlike = lambda s: abs(free[s] - theirs.index(k)) + 3 * rng.random()
        else:
            unlike = lambda s: (abs(inside.after[s] - goal[k][0]) + abs(inside.before[s] - goal[k][1])
                                + 6 * rng.random())
        out[k] = min(free, key=lambda s: unlike(s) + 4 * lacks(s))
        del free[out[k]]
    return out


# ---------------------------------------------------------------------------------------------- the words of Linear A
LOST, LONGEST = "\U0001076b", 10
SIGN = re.compile(r"[A-Z]{1,3}[\u2082\u2083]?|\*\d+[A-Z]?")
NO_SYLLABLES = ("VIN", "VS", "VAS", "AROM")                                             # wine, vessels, spices
YOUNGER_PAGES = ("HTtexts_wayback_2023_last.html", "misctexts_wayback_2023_last.html")
REMARKS = set("vest vestigia infra supra mutila mut inf sup vacat reliqua pars sine regulis fragment side line sides "
              "lines verso recto top lat dex sin tablet disk".split())    # words that a line of transcription may hold


def unbroken(token: str, glyphs: str) -> tuple:
    """(the unbroken pieces of a group of signs, those of two signs or more; whether it is whole). A group is broken
    where the transcription has a bracket or [?] or the line of glyphs a lost sign, and at a sign that is read with a
    '?' or is no syllable. A damaged group whose glyphs and signs do not go together gives nothing"""
    signs, cuts = [], set()                                                  # cuts: before which signs it is broken
    for part in token.split("-"):
        cuts |= {len(signs)} if part == "[?]" or part.startswith("]") else set()
        signs += [part.removeprefix("]").removesuffix("[")] if part != "[?]" else []
        cuts |= {len(signs)} if part.endswith("[") else set()
    drawn = [c for c in glyphs if not c.isspace()]
    if sum(c != LOST for c in drawn) == len(signs):
        cuts |= {sum(c != LOST for c in drawn[:i]) for i, c in enumerate(drawn) if c == LOST}
    elif LOST in drawn:
        return [], False
    plain, runs = {"*21F": "qi"}, [[]]                                      # *21F inside a word is QI; RA2 stays RA2
    for k, s in enumerate(signs):
        known = SIGN.fullmatch(s) is not None and s not in NO_SYLLABLES
        runs += [[]] if k in cuts or not known else []
        runs[-1] += [plain.get(s, s.lower().replace("\u2082", "2").replace("\u2083", "3"))] if known else []
        runs += [] if known else [[]]
    return [tuple(x) for x in runs if len(x) > 1], not cuts and len(runs) == 1 and len(signs) > 1


def linear_a(corpus: dict) -> tuple:
    """(all unbroken pieces of two to ten signs in the words of all texts, the whole words alone), each once: the list
    against which texts are held, as Davis takes it (904 words, broken ones too, 595 whole)"""
    pieces, whole = set(), set()
    for record in corpus.values():
        for token, glyphs in zip(record["transliteratedWords"], record["words"]):
            if "-" in token:
                some, complete = unbroken(token, glyphs)
                pieces.update(w for w in some if len(w) <= LONGEST)
                whole.update(w for w in some if complete and len(w) <= LONGEST)
    return pieces, whole


def younger(folder: Path) -> set:
    """The words and pieces of words on J. Younger's two pages of texts in their last state (2023), read roughly: signs
    joined by hyphens in lines without words of Younger's own; a bracket or a lost sign parts them"""
    out, sign = set(), re.compile(r"\*\d+[a-zA-Z]?|[A-Z]{1,3}\d?")
    for page in YOUNGER_PAGES:
        text = (folder / page).read_bytes().decode("utf-8", "replace")
        for line in re.split(r"<(?:/?P|/?DD|BR|/?DT|/?TD|/?TR|/?TABLE|HR|/?DL|/?menu|/?UL|/?H\d|IMG|image)\b[^>]*>",
                             text, flags=re.I):
            line = re.sub(r"<sub>\s*(\d)\s*</sub>", r"\1", line, flags=re.I)
            line = re.sub(r"\s+", " ", html.unescape(re.sub(r"</?[A-Za-z!][^>]*>", "", line)))
            if any(w.lower() not in REMARKS for w in re.findall(r"\b[A-Z]?[a-z]{3,}", line)):
                continue
            runs, last = [[]], None
            for m in sign.finditer(line):
                runs += [[]] if last is None or line[last:m.start()] != "-" else []
                runs[-1].append(m[0].lower())
                last = m.end()
            out |= {tuple(x) for x in runs if 1 < len(x) <= LONGEST}
    return out


# ---------------------------------------------------------------------- the known languages, from files not committed
LOCAL = {**dict.fromkeys(("persons.json", "places.json", "mixtures.json", "tablets.json"), "LINA_R770_LISTS"),
         "udhr_txt.zip": "LINA_R774_DECLARATION", **dict.fromkeys(YOUNGER_PAGES, "LINA_R736_INPUTS")}
# From letters to the sounds that Linear B can tell apart, as in R770, for the texts that are read from the Declaration
# itself. Capitals are consonants, "-" is not written; the rules of R748 write the sounds as Linear B would
LETTERS = {**dict(zip("aeiou\u00e6\u00f8\u0153\u0131", "aeiouaooi")),
           **dict(zip("bpfvwtdkgqxcmnlrszjyh\u00f0\u00fe\u00df\u0142", "PPPWWTDKKKKKMNRRSSZJ-DTSR"))}
GROUPS = {**dict.fromkeys("tch tsh ch ts tz dz dj".split(), "Z"), **dict.fromkeys("sch sh zh".split(), "S"),
          **dict.fromkeys("ph bh".split(), "P"), **dict.fromkeys("kh gh ck".split(), "K"),
          **dict.fromkeys("qu kw gw".split(), "Q"), "th": "T", "dh": "D", "ny": "N", "ng": "NK", "nj": "NZ", "ll": "R"}
Y_FOR_J = "deu dan isl nld swe ces".split()                                              # codes of the languages' files
SPECIAL = {"j": {**dict.fromkeys(Y_FOR_J, "J"), "fra": "S", "por": "S", "spa": "K"}, "x": {"mam": "S", "por": "S"},
           "z": {"deu": "Z", "ces": "Z"}, "ch": {"deu": "K", "nld": "K"}, "nj": dict.fromkeys(Y_FOR_J, "N"),
           "dj": dict.fromkeys(Y_FOR_J, "DJ")}


def local(name: str) -> Path:
    """Where a file lies that is not in the repository: in the folder that an environment variable names"""
    return Path(os.environ.get(LOCAL[name]) or "no folder") / ("younger_pages" if name in YOUNGER_PAGES else "") / name


def need(*names) -> None:
    """Says what is missing of the local files, and stops"""
    if missing := [f"{name} ({LOCAL[name]})" for name in names or LOCAL if not local(name).is_file()]:
        raise SystemExit("R774: local files are missing that are not in the repository (reports/r774/README.md says "
                         f"where they come from): {'; '.join(missing)}. Nothing was counted.")


@functools.lru_cache(None)
def r748():
    """The round that has the rules for writing sounds as Linear B does"""
    spec = importlib.util.spec_from_file_location("r774_r748", ROOT / "analysis" / "r748_other_languages_control.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r774_r748"] = mod
    spec.loader.exec_module(mod)
    return mod


@functools.lru_cache(1 << 16)
def spelled(word: str, code: str) -> tuple:
    """The signs of a word in the letters of its language; () if it has a figure or an unknown letter"""
    word = "".join(c for c in unicodedata.normalize("NFD", word.lower()) if unicodedata.category(c) != "Mn" and
                   c not in "'\u2019\u2018\u02bc\u02bb\ua78c`\u00b4\u02bf\u02be")
    sounds, i = [], 0
    while i < len(word):
        some = next(word[i:i + n] for n in (3, 2, 1) if n == 1 or word[i:i + n] in GROUPS)
        sound = SPECIAL.get(some, {}).get(code) or GROUPS.get(some) or LETTERS.get(some)
        if sound is None:
            return ()
        sounds += sound
        i += len(some)
    vowel = lambda k: 0 <= k < len(sounds) and sounds[k].islower()
    for k, x in enumerate(sounds):                                               # y and w beside no vowel are vowels
        if x in "JW" and not vowel(k + 1) and not vowel(k - 1):
            sounds[k] = {"J": "i", "W": "u"}[x]
    return tuple(s.lower() for s in r748().spell(sounds))


def running(name: str, mixtures: dict) -> list:
    """The words of the Declaration in their order, of two to eight signs: from R770's list for a country, or spelled
    here from the file of a language"""
    if not name.endswith(".txt"):
        words = [tuple(w.split("-")) for w in mixtures[name]["text"]]
    else:
        with zipfile.ZipFile(local("udhr_txt.zip")) as z:
            body = z.read(name).decode("utf-8", "replace").split("---", 1)[-1]
        marks = (".,;:!?()[]{}\"\u201c\u201d\u201e\u00ab\u00bb\u2039\u203a*\u2026\u00a1\u00bf\u2019\u2018'\u2032"
                 "\u00b7")
        words = [spelled(w.strip(marks), name[5:8]) for w in re.split(r"[\s\-\u2010-\u2015/]+", body)]
    return [w for w in words if 2 <= len(w) <= 8]


def known_languages(half: str, registered: bool = False) -> dict:
    """{language: its running text; its names of persons and of places, as often as they stand in the source; its
    family; whether it has a near twin in half A}. Half B is for the registered run alone"""
    if half != "A" and not registered:
        raise SystemExit(BAN)
    need("persons.json", "places.json", "mixtures.json", "udhr_txt.zip")
    lists = {x: json.loads(local(f"{x}.json").read_text(encoding="utf-8")) for x in ("persons", "places", "mixtures")}
    names = lambda r, kind: [w for x in lists[kind][r[kind]]["words"] if 2 <= len(w := tuple(x.split("-"))) <= 8] if (
        r[kind] != "-") else []
    return {r["language"]: {"text": running(r["text"], lists["mixtures"]), "persons": names(r, "persons"),
                            "places": names(r, "places"), "family": r["family"], "twin": r["twin"] != "-"}
            for r in table(LANGUAGES_TSV) if r["half"] == half}


def linear_b() -> dict:
    """{site: its tablets, each a list of words}, special signs as signs of their own"""
    need("tablets.json")
    return {site: [[w for x in tablet if 2 <= len(w := tuple(x.split("-"))) <= 8] for tablet in some["tablets"]]
            for site, some in json.loads(local("tablets.json").read_text(encoding="utf-8")).items()}


class Lists:
    """Linear A's list, its whole words, J. Younger's list; and the size of the first"""

    def __init__(self, pieces, whole, theirs=()):
        self.ours, self.whole, self.younger = Words(pieces), set(whole), Words(theirs)
        self.size = collections.Counter(map(len, self.ours.words))
        self.neighbours = sum(k * (n - 1) for n, k in self.size.items())


def lists_of_linear_a() -> Lists:
    need(*YOUNGER_PAGES)
    return Lists(*linear_a(json.loads(CORPUS.read_text(encoding="utf-8"))), younger(local(YOUNGER_PAGES[0]).parent))


# ---------------------------------------------------------------------------------------- lists as long as Linear A's
def by_lot(pool: list, rng: random.Random):
    """Words of a pool one by one, the oftener the more often they stand in it; in the end all that there are"""
    for _ in range(min(len(pool), 20_000)):
        yield pool[rng.randrange(len(pool))]
    yield from rng.sample(pool, len(pool))


def names_like(language: dict, lists: Lists, rng: random.Random) -> tuple:
    """(names by lot, as many of each length as Linear A's list has; the share of its neighbouring signs that could be
    had). Half are persons and half places, where both are there; what one length lacks is made up by names of others"""
    pools, got = [language[k] for k in ("persons", "places") if language[k]], {}
    for i, pool in enumerate(pools):
        want = {n: (k + i) // len(pools) for n, k in lists.size.items()}
        for w in by_lot(pool, rng):
            if want.get(len(w), 0) and w not in got:
                got[w] = None
                want[len(w)] -= 1
                if not any(want.values()):
                    break
    lack = lists.neighbours - sum(len(w) - 1 for w in got)
    for w in by_lot([w for p in pools for w in p], rng) if lack > 0 and pools else ():
        if w not in got:
            got[w], lack = None, lack - len(w) + 1
            if lack <= 0:
                break
    return list(got), 1 - max(lack, 0) / lists.neighbours


def tablets_like(tablets: list, lists: Lists, rng: random.Random) -> list:
    """The words of whole tablets by lot, until they have as many neighbouring signs as Linear A's list"""
    got, lack = {}, lists.neighbours
    for tablet in rng.sample(tablets, len(tablets)):
        for w in tablet:
            lack -= 0 if w in got else len(w) - 1
            got[w] = None
        if lack <= 0:
            break
    return list(got)


# -------------------------------------------------------------------------------------- what is counted of one text
BAR, BAR_TURNED, ALL, ALL_TURNED, REWIRED, SHAPES, KEPT, BY_STEPS, NINE, APART, ALIKE = MEASURES = (
    "value of 2018", "value of 2018, turned", "all pairs", "all pairs, turned", "above its rewirings",
    "outside, values of the shapes", "outside, values that Davis keeps", "all pairs, by steps",
    "all pairs, look-alikes of 1983", "letters apart", "words alike")
FOUND = "right values found"
RIGHT, NOTHING = "right values", "values that mean nothing"
LETTER = re.compile(r"([djkmnpqrstwz]?)([aeiou])")


def bar(text: Text, inside: Words) -> float:
    """The value of 2018: the pairs of the fourteen look-alikes with each other, with the values of their shapes"""
    return value({(text.shape[a], text.shape[b]) for a, b in text.among(text.first)}, inside.pairs)


def outside(text: Text, given: dict, inside: Words, seed: str, **how) -> float:
    """Of 100 pairs that hold a sign other than these look-alikes: how many occur at best, if they keep these values"""
    among = text.among(given)
    hits = fit(text.pairs, given, inside, seed, **how)[0]
    return 100 * (hits - occur(among, given, inside)) / (len(text.pairs) - len(among))


def apart(words, whole) -> float:
    """How far the consonants and vowels of some words are from those of a list (Davis 2026, 6.1): the sum of the
    differences between counted and expected numbers, as a part of all letters. Only signs for a vowel, or for a
    consonant and a vowel, count"""
    mine, theirs = (collections.Counter(c for w in some for s in w if (m := LETTER.fullmatch(s)) for c in m.groups()
                                        if c) for some in (words, whole))
    n, m = sum(mine.values()), sum(theirs.values())
    return sum(abs(mine[c] - n * theirs[c] / m) for c in sorted({*mine, *theirs})) / n


def alike(words, inside: Words) -> int:
    """How many of the words have three signs in a row in common with a word of the list (6.3)"""
    runs = lambda w: {w[i:i + 3] for i in range(len(w) - 2)}
    known = set().union(*map(runs, inside.words))
    return sum(not runs(w).isdisjoint(known) for w in set(words))


def measured(text: Text, inside: Words, whole, seed: str, which=MEASURES, rewirings: int = 12, **how) -> dict:
    """{measure: its value} for one text and one list; the measures of pairs as parts of 100. `whole`: the whole words
    of the list. FOUND, which means something for known texts alone: of 100 fitted values, how many are the right
    ones"""
    share, out = lambda hits: 100 * hits / len(text.pairs), {}
    if BAR in which:
        out[BAR] = bar(text, inside)
    if BAR_TURNED in which:
        out[BAR_TURNED] = bar(text.turned(), inside)
    if ALL in which:
        hits, values = changed(text, inside, seed, **how)
        read, fitted = {tuple(values[s] for s in w) for w in text.words}, [s for s in values if s not in text.shape]
        out |= {ALL: share(hits), APART: apart(read, whole), ALIKE: alike(read, inside),
                FOUND: 100 * sum(values[s] == s for s in fitted) / max(1, len(fitted))}
    if ALL_TURNED in which:
        out[ALL_TURNED] = share(changed(text.turned(), inside, f"{seed} turned", **how)[0])
    if REWIRED in which:
        out[REWIRED] = against_its_rewirings(text, inside, seed, rewirings, **how)[0]
    if SHAPES in which:
        out[SHAPES] = outside(text, text.shape, inside, f"{seed} shapes", **how)
    if KEPT in which:
        out[KEPT] = outside(text, text.kept, inside, f"{seed} kept", **how)
    if BY_STEPS in which:
        out[BY_STEPS] = share(by_steps(text, inside))
    if NINE in which:
        out[NINE] = share(fit(text.pairs, text.nine, inside, f"{seed} nine", **how)[0])
    return {k: round(v, 4) for k, v in out.items()}


def occurring(text: Text, inside: Words) -> float:
    """Of 100 pairs of a known text, how many occur in the list with their right values, without any fit"""
    return round(100 * len(text.pairs & inside.pairs) / len(text.pairs), 4)


# ------------------------------------------------------------------------------- known texts in the place of the Disk
def in_its_place(words, role: dict, disk: Text, inside: Words, kind: str) -> Text:
    """A known text in the place of the Disk. role[k] is the sign that stands for the look-alike k; with RIGHT values it
    has its own, else the value that k has on the Disk"""
    of = (lambda k, v: role[k]) if kind == RIGHT else (lambda k, v: v)
    after, before = partners(pairs_of(words))
    nine = {role[k]: of(k, v) for k, v in disk.nine.items() if k in role}
    for k in sorted(disk.nine.keys() - role.keys()):            # 39 is no look-alike of Davis: the sign most like it
        some = [s for s in sorted({*after, *before} - {*role.values()}) if kind != RIGHT or s in inside.often]
        s = min(some, key=lambda s: abs(after[s] - disk.after[k]) + abs(before[s] - disk.before[k]), default=None)
        nine |= {s: s if kind == RIGHT else disk.nine[k]} if s else {}
    return Text(words, {role[k]: of(k, v) for k, v in disk.shape.items()}, [role[k] for k in disk.first],
                {role[k]: of(k, v) for k, v in disk.kept.items()}, nine)


def made_like(pool: Words, disk: Text, ours: Words, inside: Words, kind: str, rng: random.Random, kept: bool = False,
              work: int = WORK) -> Text:
    """A text made like the Disk from the words of a pool. With RIGHT values its look-alikes are signs that have as many
    partners in the list as the Disk's values (or, if `kept`, those that Davis keeps) have in Linear A's"""
    values = disk.shape | disk.kept if kept else disk.shape
    goal = {k: (ours.after[v], ours.before[v]) for k, v in values.items()}
    role = roles(pool, disk, values, rng, inside if kind == RIGHT else None, goal)
    return in_its_place(words_like(pool.words, disk, role, rng, work=work), role, disk, inside, kind)


def off(text: Text, disk: Text) -> int:
    """By how many partners in all the look-alikes of a known text differ from the Disk's, which have a hundred"""
    return sum(abs(text.after[s] - disk.after[k]) + abs(text.before[s] - disk.before[k])
               for k, s in zip(disk.shape, text.shape))


# --------------------------------------------------------------------------------------------------- jobs, one by one
class Counted:
    """What has been counted so far, job by job, in a file, so that a run can stop and go on. A job takes its random
    numbers from its name; so order and interruptions change nothing"""

    def __init__(self, path: Path | None = None, minutes: float | None = None, say=print):
        self.path, self.say, self.until = path, say, time.time() + 60 * minutes if minutes else math.inf
        self.done = json.loads(path.read_text(encoding="utf-8")) if path and path.is_file() else {}

    def __call__(self, name: str, job, *rest):
        if name not in self.done:
            if time.time() > self.until:
                raise SystemExit("R774: the time is over; the same command goes on from here.")
            begin = time.time()
            self.done[name] = json.loads(json.dumps(job(*rest, random.Random(f"r774 {name}"))))
            if self.path:
                part = self.path.with_suffix(".part")
                part.write_text(json.dumps(self.done, ensure_ascii=False), encoding="utf-8")
                part.replace(self.path)
            self.say(f"   {name}: {time.time() - begin:.0f} s", flush=True)
        return self.done[name]


# How many are drawn. lists: of names, for each language; same, others: texts of one language against each list in the
# same language and in another; texts: of a language against Linear A's list, by shape; like: made like the Disk, for
# all measures; values: the same, for the value of 2018; rewired: rewirings of the Disk; repeats: of each search on it
DRAWS = {"lists": 8, "same": 8, "others": 1, "texts": 12, "like": 6, "values": 80, "rewired": 200, "repeats": 5}
LEAST, SELDOM = 0.8, 5     # a list counts if so much of it can be had, a language if so many of 100 pieces are by shape


def takes_part(x: str, langs: dict, disk: Text, rng: random.Random) -> float:
    """Of 100 pieces of the running text in language x, how many are like the Disk by shape"""
    return sum(text_like(langs[x]["text"], disk, rng, 1) is not None for _ in range(300)) / 3


def otherwise(words, role: dict, inside: Words, disk: Text, rng: random.Random) -> dict:
    """The value of 2018 for the same text and list, but read backwards; with the signs of the text dealt anew among its
    places; with the values dealt anew among the look-alikes; and with two, four or five wrong values, by lot from the
    thirty commonest others. {way: value}"""
    signs, among = sorted(role.values()), lambda words, some: {p for p in pairs_of(words) if some.issuperset(p)}
    pairs = among(words, {*signs})
    out = {"read backwards": value({p[::-1] for p in pairs}, inside.pairs)}
    pool = [s for w in words for s in w]
    rng.shuffle(pool)
    dealt = [tuple(pool.pop() for _ in w) for w in words]
    if again := stand_ins(dealt, disk, role, rng, inside.often):
        out["its signs dealt anew"] = value(among(dealt, {*again.values()}), inside.pairs)
    others = sorted({*inside.signs} - {*signs}, key=lambda s: (-inside.often[s], s))[:30]
    for wrong, way, some in ((len(signs), "the values dealt anew", signs), *((n, f"{n} of 14 values wrong", others)
                                                                             for n in (2, 4, 5))):
        bad = rng.sample(signs, wrong)
        v = dict(zip(signs, signs)) | dict(zip(bad, rng.sample(some, wrong)))
        out[way] = value({(v[a], v[b]) for a, b in pairs}, inside.pairs)
    return out


def bar_against(y: str, langs: dict, disk: Text, lists: Lists, n: dict, more: bool, rng: random.Random) -> dict:
    """THE FIRST COUNT. The value of 2018 for texts by shape against names in language y, all fourteen look-alikes with
    their right values. {way: {language of the text: the values}}; `occurring`: of 100 pairs of such a text in the same
    language, how many occur. {} if the names of language y are too few"""
    made = [names_like(langs[y], lists, rng) for _ in range(n["lists"])]
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    if min(had for _, had in made) < LEAST:
        return {}
    for inside in (Words(words) for words, _ in made):
        for x in (x for x in langs if langs[x]["text"]):
            for _ in range(n["same" if x == y else "others"]):
                words = text_like(langs[x]["text"], disk, rng)
                role = stand_ins(words, disk, disk.first, rng, inside.often) if words else None
                if not role:
                    continue
                pairs, signs = pairs_of(words), {*role.values()}
                found = {"as it is": value({p for p in pairs if signs.issuperset(p)}, inside.pairs)}
                found |= {"occurring": 100 * len(pairs & inside.pairs) / len(pairs)} if x == y else {}
                found |= otherwise(words, role, inside, disk, rng) if more else {}
                for way, z in found.items():
                    out[way][x].append(round(z, 4))
    return out


def against_linear_a(x: str, langs: dict, disk: Text, lists: Lists, n: dict, how: dict, rng: random.Random) -> dict:
    """THE SECOND COUNT. Texts in language x, by shape, against Linear A's list, with both kinds of values for their
    look-alikes: the pairs outside those that Davis keeps; beside it the value of 2018 and all pairs after changes like
    Davis's. {kind: [the measures of each text]}"""
    out = {RIGHT: [], NOTHING: []}
    for i in range(n["texts"]):
        words = text_like(langs[x]["text"], disk, rng)
        for kind, rows in out.items():
            role = words and stand_ins(words, disk, disk.shape, rng, lists.ours.often if kind == RIGHT else None)
            if role:
                text = in_its_place(words, role, disk, lists.ours, kind)
                rows.append(measured(text, lists.ours, lists.whole, f"{x} {kind} {i}", (BAR, ALL, KEPT), **how) |
                            {"off": off(text, disk)})
    return out


def like_the_disk(x: str, langs: dict, disk: Text, lists: Lists, n: dict, how: dict, work: int,
                  rng: random.Random) -> dict:
    """Texts in language x made like the Disk, against Linear A's list. {kind: [the measures of each text]}, all for the
    first ones, for the others the value of 2018 alone"""
    pool, out = Words(langs[x]["text"]), {RIGHT: [], NOTHING: []}
    for kind, i in itertools.product(out, range(n["values"])):
        text, name = made_like(pool, disk, lists.ours, lists.ours, kind, rng, work=work), f"{x} {kind} like {i}"
        which = [m for m in MEASURES if m != KEPT or kind == NOTHING] if i < n["like"] else (BAR, BAR_TURNED)
        row = measured(text, lists.ours, lists.whole, name, which, **how) | {"off": off(text, disk)}
        if i < n["like"] and kind == RIGHT:
            text = made_like(pool, disk, lists.ours, lists.ours, kind, rng, True, work)
            row |= measured(text, lists.ours, lists.whole, name, (KEPT,), **how)
        out[kind].append(row)
    return out


def against_names(y: str, langs: dict, disk: Text, lists: Lists, n: dict, work: int, rng: random.Random) -> list:
    """The value of 2018 for texts in language y made like the Disk, against names in the same language"""
    made = [names_like(langs[y], lists, rng) for _ in range(n["lists"])]
    if min(had for _, had in made) < LEAST:
        return []
    pool, made = Words(langs[y]["text"]), [Words(words) for words, _ in made]
    out = []
    for i in range(n["values"]):
        inside = made[i % len(made)]
        out.append(round(bar(made_like(pool, disk, lists.ours, inside, RIGHT, rng, work=work), inside), 4))
    return out


OWN, KNOSSOS, PYLOS = SAME = "Linear A's own words", "Knossos against Pylos", "Pylos against Knossos"
NAMES, WRONG_START = "text against names", "all pairs, from wrong shapes"


def in_the_same(world: str, archives: dict, langs: dict, disk: Text, lists: Lists, n: int, every: bool, how: dict,
                work: int, rng: random.Random) -> dict:
    """Texts made like the Disk in the language of the list, with right values. OWN: Linear A's own words against the
    rest of its list, the look-alikes with the very values of the Disk; the words of one archive of Linear B against a
    list from the other. Beside each a text in another language on the same list. {"same", "others": [the measures of
    each text]}; without `every` the value of 2018 alone, and no others. WRONG_START: the shapes had misled in four
    signs, and the values that Davis has now are the right ones: all pairs, after changes like Davis's"""
    out = {"same": [], "others": []}
    ours, theirs = (archives[site] for site in world.split(" against ")) if world != OWN else (None, None)
    pool = lists.ours if world == OWN else Words(w for tablet in ours for w in tablet)
    for i, kept in itertools.product(range(n), (False, True) if every else (False,)):
        which = (KEPT,) if kept else [m for m in MEASURES if m != KEPT] if every else (BAR, BAR_TURNED)
        if world == OWN:
            freed = {k: disk.solution.get(k, v) for k, v in disk.shape.items() if k not in disk.kept}
            role = {**disk.shape, **disk.kept, **freed} if kept else disk.shape
            words = words_like(pool.words, disk, role, rng, work=work)
            inside = Words(pool.words - set(words))
            text, whole = in_its_place(words, role, disk, inside, RIGHT), lists.whole - set(words)
        else:
            inside = Words(tablets_like(theirs, lists, rng))
            text, whole = made_like(pool, disk, lists.ours, inside, RIGHT, rng, kept, work), inside.words
        name = f"{world} {i} {kept}"
        row = measured(text, inside, whole, name, which, **how)
        row |= {} if kept else {"occurring": occurring(text, inside), "off": off(text, disk)}
        if kept and world == OWN:
            start = Text(words, {role[k]: v for k, v in disk.shape.items()}, (), {}, {})
            row[WRONG_START] = round(100 * changed(start, inside, f"{name} wrong", **how)[0] / len(start.pairs), 4)
        rows = {"same": row}
        if every:
            x = rng.choice([x for x in langs if x != "Greek" or world == OWN])
            text = made_like(Words(langs[x]["text"]), disk, lists.ours, inside, RIGHT, rng, kept, work)
            rows["others"] = measured(text, inside, whole, f"{name} other", which, **how)
        for key, row in rows.items():
            if kept:
                out[key][-1] |= row
            else:
                out[key].append(row)
    return out


BY_SHAPE = {OWN + " against the rest": ("own", "own"), "Linear A's whole words alone": ("whole", "whole"),
            KNOSSOS: ("Knossos", "Pylos"), PYLOS: ("Pylos", "Knossos"),
            "Homer's words against Pylos": ("Homer", "Pylos"), "Homer's words against Knossos": ("Homer", "Knossos"),
            "Knossos against Linear A": ("Knossos", "own"), "Pylos against Linear A": ("Pylos", "own")}
SAME_BY_SHAPE = [case for case in BY_SHAPE if not case.endswith("against Linear A")]   # text and list in one language


def with_repeats(words: list, disk: Text) -> list:
    """Different words, each as often as the Disk has one of its words of this length: 61 in all"""
    times = collections.defaultdict(list)
    for w, k in collections.Counter(disk.words).items():
        times[len(w)].append(k)
    return [w for w in words for _ in range(times[len(w)].pop() if times[len(w)] else 1)]


def same_by_shape(case: str, archives: dict, disk: Text, lists: Lists, n: int, how: dict, rng: random.Random) -> list:
    """Texts by shape alone with right values: running words of an archive of Linear B, or words by lot of Linear A or
    of the Greek ones for which the dictionary cites Homer, with the Disk's repeats. The measures of each"""
    source, target = BY_SHAPE[case]
    pool = {"own": lists.ours.words, "whole": lists.whole, "Homer": source == "Homer" and {
        tuple(r["written"].split("-")) for r in table(HOMER_TSV)}}.get(source)
    out = []
    for i in range(n):
        words = with_repeats(words_like(pool, disk, {}, rng, close=False), disk) if pool else text_like(
            [w for tablet in archives[source] for w in tablet], disk, rng, 400)
        if not words:
            continue
        if target in archives:
            inside = Words(tablets_like(archives[target], lists, rng))
        else:
            inside = Words((lists.whole if target == "whole" else lists.ours.words) - {*words})
        if role := stand_ins(words, disk, disk.shape, rng, inside.often):
            text = in_its_place(words, role, disk, inside, RIGHT)
            whole = inside.words if target in archives else lists.whole - {*words}
            out.append(measured(text, inside, whole, f"{case} {i}", (BAR, ALL, KEPT), **how) |
                       {"occurring": occurring(text, inside)})
    return out


def other_freedom(x: str, langs: dict, disk: Text, lists: Lists, n: int, how: dict, rng: random.Random) -> list:
    """Texts in language x, by shape, against Linear A's list: of 100 pairs, how many can occur if ANY four of the
    fifteen look-alikes may have another value; if no value is given at all; if the pairs are rewired and the changes
    are Davis's. And the value of 2018 if each look-alike is chosen from two candidates, its right value and one by
    lot from the 45 commonest signs, so that the most pairs occur"""
    out = []
    for i in range(n):
        words, inside = text_like(langs[x]["text"], disk, rng), lists.ours
        role = words and stand_ins(words, disk, disk.shape, rng, inside.often)
        if not role:
            continue
        text, name = in_its_place(words, role, disk, inside, RIGHT), f"{x} freedom {i}"
        row = {"any four changed": fit(text.pairs, text.shape, inside, f"{name} four", 4, **how)[0],
               "no value given": fit(text.pairs, {}, inside, f"{name} none", **how)[0],
               "pairs rewired": changed(rewired(text, rng), inside, f"{name} rewired", **how)[0]}
        common = [s for s in sorted(inside.signs, key=lambda s: (-inside.often[s], s))[:45] if s not in text.first]
        other = dict(zip(sorted(text.first), rng.sample(common, len(text.first))))
        now, pairs = {s: s for s in other}, text.among(text.first)
        for s in [s for _ in range(4) for s in rng.sample(sorted(other), len(other))]:
            now[s] = max((now[s], s, other[s]), key=lambda v: occur(pairs, {**now, s: v}, inside))
        out.append({k: round(100 * hits / len(text.pairs), 4) for k, hits in row.items()} |
                   {"chosen from two": round(value({(now[a], now[b]) for a, b in pairs}, inside.pairs), 4)})
    return out


def in_the_middle(x: str, langs: dict, disk: Text, lists: Lists, n: int, made: int, how: dict, work: int,
                  rng: random.Random) -> list:
    """Is it fair to hold a text against others that are made like it? Pieces of the running text in language x take the
    place of the Disk, with the Disk's values, which mean nothing there; texts in other languages are made like each. If
    the making adds nothing by itself, the piece lies in their middle. [[measures of the piece, [of those made]]]"""
    out, which = [], (BAR, ALL, KEPT)
    for i in range(n):
        words = text_like(langs[x]["text"], disk, rng)
        if role := words and stand_ins(words, disk, disk.shape, rng):
            piece, rows = in_its_place(words, role, disk, lists.ours, NOTHING), []
            for j, y in enumerate(rng.sample([y for y in langs if y != x], made)):
                text = made_like(Words(langs[y]["text"]), piece, lists.ours, lists.ours, NOTHING, rng, work=work)
                rows.append(measured(text, lists.ours, lists.whole, f"{x} {i} like it {j}", which, **how))
            out.append([measured(piece, lists.ours, lists.whole, f"{x} {i} itself", which, **how), rows])
    return out


def missed(lists: Lists, disk: Text, n: int, how: dict, rng: random.Random) -> list:
    """How good is the search? For texts put together from words of Linear A's own list, so that all their pairs can be
    had, with fifteen right values: how many pairs the best fit misses"""
    out = []
    for i in range(n):
        words = words_like(lists.ours.words, disk, {}, rng, close=False)
        role, pairs = stand_ins(words, disk, disk.shape, rng) or {}, pairs_of(words)
        out.append(len(pairs) - fit(pairs, {s: s for s in role.values()}, lists.ours, f"missed {i}", **how)[0])
    return out


# ------------------------------------------------------------------------------------------- all jobs, in their order
def that_decides(langs: dict, disk: Text, lists: Lists, counted: Counted, n: dict, how: dict,
                 more: bool = False) -> dict:
    """The two counts on the languages of one half. {"parts": how many of 100 pieces of each text are like the Disk by
    shape; "names": the first count, by the language of the list; "linear a": the second, by the language of the
    text}"""
    parts = {x: counted(f"{x}: how often like the Disk", takes_part, x, langs, disk) for x in langs}
    langs = {x: d | {"text": d["text"] if parts[x] >= SELDOM else []} for x, d in langs.items()}
    return {"parts": parts,
            "names": {y: counted(f"{y}: names", bar_against, y, langs, disk, lists, n, more) for y in langs},
            "linear a": {x: counted(f"{x}: against Linear A", against_linear_a, x, langs, disk, lists, n, how)
                         for x in langs if langs[x]["text"]}}


def beside_it(langs: dict, parts: dict, disk: Text, lists: Lists, counted: Counted, n: dict, how: dict,
              work: int) -> dict:
    """Texts made like the Disk in these languages. {"like": against Linear A's list, "same": against names in the same
    language}"""
    langs = {x: d for x, d in langs.items() if parts[x] >= SELDOM}
    return {"like": {x: counted(f"{x}: made like the Disk", like_the_disk, x, langs, disk, lists, n, how, work)
                     for x in langs},
            "same": {y: v for y in langs if (v := counted(f"{y}: made like it, names", against_names, y, langs, disk,
                                                          lists, n, work))}}


# the known cases: (jobs, texts in each) for each kind of texts in the same language, for the value of 2018 alone, and
# for texts by shape; texts a language with another freedom; pieces of each running text, and texts made like each;
# texts to try the search
KNOWN_DRAWS = {OWN: (24, 5), KNOSSOS: (16, 5), PYLOS: (16, 5), "values": (10, 60), "by shape": (6, 10), "freedom": 6,
               "middle": (4, 6), "missed": 40}


def count_known_cases(counted: Counted, n: dict = DRAWS, k: dict = KNOWN_DRAWS, how: dict = {},
                      work: int = WORK) -> tuple:
    """(all that is counted before the run, the lists): half A, Linear B, Linear A's own words"""
    langs, archives, disk, lists = known_languages("A"), linear_b(), the_disk(), lists_of_linear_a()
    found = that_decides(langs, disk, lists, counted, n, how, more=True)
    found |= beside_it(langs, found["parts"], disk, lists, counted, n, how, work)
    langs = {x: d for x, d in langs.items() if found["parts"][x] >= SELDOM}
    for world, (title, every) in itertools.product(SAME, (("all measures", True), ("the value alone", False))):
        jobs, size = k[world] if every else k["values"]
        rows = [counted(f"{world}, {title}, {i}", in_the_same, world, archives, langs, disk, lists, size, every, how,
                        work) for i in range(jobs)]
        found[world, every] = {key: [r for part in rows for r in part[key]] for key in ("same", "others")}
    for case in BY_SHAPE:
        found[case] = [r for i in range(k["by shape"][0]) for r in counted(
            f"{case}, by shape, {i}", same_by_shape, case, archives, disk, lists, k["by shape"][1], how)]
    found["freedom"] = {x: counted(f"{x}: another freedom", other_freedom, x, langs, disk, lists, k["freedom"], how)
                        for x in langs}
    found["middle"] = [r for x in langs for r in counted(f"{x}: in the middle", in_the_middle, x, langs, disk, lists,
                                                         *k["middle"], how, work)]
    found["missed"] = counted("how good is the search", missed, lists, disk, k["missed"], how)
    return found, lists


# ----------------------------------------------------------------------------------------------- rates and the labels
LABELS = TELLS, TELLS_NOT, ADDS, ADDS_LITTLE = "TELLS", "DOES_NOT_TELL", "ADDS", "ADDS_LITTLE"
HIGH, OFTEN, FEW = 2, 1.5, 5                       # the bar of 2018; so many times as often; so many of 100 at most
DAVIS_ALL, DAVIS_KEPT = round(10800 / 115, 4), round(8800 / 93, 4)          # the published solution (tables 5, 49, 50)
TINY, NEAR = 1e-9, 0.25                                               # "a value like this" is so near, on either side
mean = statistics.fmean


def of_100(values, hit) -> float:
    return 100 * mean(1.0 if hit(v) else 0.0 for v in values)


def rate(of: dict, hit) -> float:
    """Of 100 values, how many are a hit; {language: values}, every language with the same weight"""
    return mean(of_100(v, hit) for v in of.values() if v)


def drawn_again(names, count, draws: int = 2000) -> list:
    """The middle 95% of count(names) if the languages are drawn again, with repetition"""
    rng, names = random.Random("drawn again"), sorted(names)
    found = sorted(count(rng.choices(names, k=len(names))) for _ in range(draws))
    return [found[int(0.025 * draws)], found[math.ceil(0.975 * draws) - 1]]


def bar_decides(names: dict, langs: dict, way: str = "as it is") -> dict:
    """The label of the first count. `same`: of 100 texts, how many reach the bar against names in their own language,
    the mean over the languages; `others`: against names of other families, the mean over the languages of the texts;
    `low` and `high`: the middle 95% of the difference if the languages are drawn again, each with its text and its
    names; `surely`: in how many of 100 such draws `same` is 1.5 times `others` or more. way: another treatment of the
    texts in their own language (see `otherwise`)"""
    hits = {y: {x: of_100(v, lambda z: z >= HIGH) for x, v in ways["as it is"].items()} | {
        y: of_100(v, lambda z: z >= HIGH) for v in [ways[way].get(y)] if v} for y, ways in names.items() if ways}
    kin = {(x, y): langs[x]["family"] == langs[y]["family"] for x in langs for y in hits}

    def both(some, near: bool = False) -> tuple:
        same = [hits[y][y] for y in some if y in hits.get(y, ())]
        others = [mean(v) for x in some if (v := [hits[y][x] for y in some if x != y and x in hits.get(y, ()) and
                                                  kin[x, y] == near])]
        return mean(same or [0]), mean(others or [0])

    everybody = sorted({*hits, *(x for v in hits.values() for x in v)})
    (same, others), draws = both(everybody), []
    enough = lambda same, others: same > 0 and same >= OFTEN * others - TINY

    def difference(some) -> float:
        draws.append(both(some))
        return draws[-1][0] - draws[-1][1]

    low, high = drawn_again(everybody, difference)
    return {"same": same, "others": others, "family": both(everybody, True)[1], "low": low, "high": high,
            "surely": of_100(draws, lambda pair: enough(*pair)),
            "without twins": both([x for x in everybody if not langs[x].get("twin")]),
            "lists": sum(y in v for y, v in hits.items()), "texts": len({x for v in hits.values() for x in v}),
            "by language": {y: v[y] for y, v in hits.items() if y in v},
            "label": TELLS if enough(same, others) and low > 0 else TELLS_NOT}


def fit_decides(against: dict, langs: dict) -> dict:
    """The label of the second count: of 100 texts in other languages, how many reach what Davis's solution reaches
    outside the look-alikes that keep a value (88 of 93), with both kinds of values; the higher rate decides. Beside it
    the same for all pairs (108 of 115)"""
    out = {}
    for (key, measure, line), kind in itertools.product((("outside", KEPT, DAVIS_KEPT), ("all", ALL, DAVIS_ALL)),
                                                        (RIGHT, NOTHING)):
        of = {x: [r[measure] for r in d[kind]] for x, d in against.items() if d[kind]}
        out[f"{key}, {kind}"] = rates(of, line) | {"without twins": rate(
            {x: v for x, v in of.items() if not langs[x].get("twin")}, lambda v: v >= line)}
    most = max(out[f"outside, {kind}"]["reach"] for kind in (RIGHT, NOTHING))
    return out | {"label": ADDS if most <= FEW + TINY else ADDS_LITTLE}


def rates(of: dict, line: float | None = None, below: bool = False) -> dict:
    """{language: values} in numbers: languages, texts, mean, lowest value; of 100 texts, how many reach a line, with
    the middle 95% if the languages are drawn again"""
    of = {x: v for x, v in of.items() if v}
    out = {"languages": len(of), "texts": sum(map(len, of.values())), "mean": mean(map(mean, of.values())),
           "lowest": min(map(min, of.values()))}
    if line is None:
        return out
    each = {x: of_100(v, lambda v: v <= line if below else v >= line) for x, v in of.items()}
    again = drawn_again(each, lambda some: mean(each[x] for x in some)) if len(of) > 1 else None
    return out | {"reach": mean(each.values()), "95%": again}


# ------------------------------------------------------------ where a value of the Disk lies among texts made like it
def yardstick(rows: list, measure: str) -> tuple:
    """(mean, standard deviation) of texts in other languages, in which a measure is taken; the value of 2018 is in
    standard deviations already"""
    values = [r[measure] for r in rows if measure in r]
    return (0.0, 1.0) if measure in (BAR, BAR_TURNED) else (mean(values), statistics.pstdev(values) or 1.0)


def worlds(measure: str, like: dict, names: dict, known: dict) -> dict:
    """{kind of texts made like the Disk: {language: values}}, in standard deviations above the texts in other
    languages, with right values, on the same kind of list. `like`, `names`: this half's; `known`: the texts in the
    same language"""
    m, s = yardstick([r for d in like.values() for r in d[RIGHT]], measure)
    out = {kind: {x: v for x, d in like.items() if (v := [(r[measure] - m) / s for r in d[kind] if measure in r])}
           for kind in (RIGHT, NOTHING)}
    for world in SAME:
        there, spread = known["yardstick"][world][measure]
        out[world] = {"": [(v - there) / spread for v in known["same language"][world][measure]]}
    return out | ({NAMES: names} if measure == BAR and names else {})


def standing(measure: str, v: float, like: dict, names: dict, known: dict) -> dict:
    """Of 100 texts of each kind made like the Disk, how many have as much as v (`reach`; for the letters: are as near),
    and how many times as often texts of each kind in the same language have a value like v, a quarter of a standard
    deviation more or less, as texts in other languages with right values (`times`), and as those whose values mean
    nothing (`times, nothing`). For the times a v outside the middle 95% of the texts in other languages with right
    values is taken as lying at their edge"""
    of = worlds(measure, like, names, known)
    m, s = yardstick([r for d in like.values() for r in d[RIGHT]], measure)
    at, others = (v - m) / s, sorted(z for values in of[RIGHT].values() for z in values)
    edge = len(others) // 40
    near = min(max(at, others[edge]), others[-1 - edge])
    like_it = {world: rate(some, lambda z: abs(z - near) <= NEAR) for world, some in of.items()}
    there = {kind: max(like_it[kind], 50 / len(others)) for kind in (RIGHT, NOTHING)}     # as if half a text were there
    return {"reach": {world: rate(some, lambda z: z <= at + TINY if measure == APART else z >= at - TINY)
                      for world, some in of.items()},
            **{key: {world: like_it[world] / there[kind] for world in of if world not in there}
               for key, kind in (("times", RIGHT), ("times, nothing", NOTHING))}}


WORTH = (-0.5, 0, 0.5, 1, 1.5, 2, 2.2, 2.5, 3)


def summary(found: dict, lists: Lists, langs: dict) -> dict:
    """What the file of the known cases holds: rows of rates for the tables of the registration; and, for the run, the
    measures of the texts made like the Disk in the language of the list, with their yardsticks"""
    names = {y: v for y, v in found["names"].items() if v}
    against, like = found["linear a"], found["like"]
    size = lambda x: {"words": len(x.words), "pairs": len(x.pairs), "signs": len(x.signs)}

    def in_kinds(way: str) -> dict:
        """Of 100 texts against names, how many reach the bar: in the same language, in the same family, in others"""
        kin = lambda x, y: "same" if x == y else "family" if langs[x]["family"] == langs[y]["family"] else "others"
        of = {kind: {x: [z for y, d in names.items() if kin(x, y) == kind for z in d.get(way, {}).get(x, [])]
                     for x in langs} for kind in ("same", "family", "others")}
        return {kind: rates(some, HIGH) | {"2.2": rate(some, lambda z: z >= 2.2)} for kind, some in of.items()
                if any(some.values())}

    ways = [w for w in next(iter(names.values())) if w != "occurring"]
    out = {"lists": {"Linear A": size(lists.ours) | {"whole words": len(lists.whole)}, "Younger": size(lists.younger),
                     "pairs in both": len(lists.ours.pairs & lists.younger.pairs)},
           "languages": [{"language": x, "of 100 pieces": found["parts"][x], "names": x in names} for x in langs],
           "bar": [{"way": way, **in_kinds(way)} for way in ways],
           "labels": {"first": {way: {k: v for k, v in bar_decides(names, langs, way).items() if k != "by language"}
                                for way in ways}, "second": fit_decides(against, langs)}}
    shares = {y: d["occurring"][y] for y, d in names.items() if y in d.get("occurring", {})}
    out["occurring"] = {"names": rates(shares) | {"highest text": max(map(max, shares.values()))}}

    def row(case: str, of: dict, measure: str = ALL) -> dict:
        """The value of 2018; all pairs, and those outside the look-alikes that keep a value; letters, words; how many
        fitted values are right, and how many pairs occur with the right values, without a fit"""
        pick = lambda key: {x: [r[key] for r in rows if key in r] for x, rows in of.items()}
        lines = {BAR: HIGH, KEPT: DAVIS_KEPT, APART: 0.21, ALIKE: 5, FOUND: None, "occurring": None}
        out = {"case": case, ALL: rates(pick(measure), DAVIS_ALL)}
        return out | {key: rates(pick(key), line, key == APART) for key, line in lines.items()
                      if measure == ALL and any(pick(key).values())}

    of_kind = lambda d, kind: {x: v[kind] for x, v in d.items()}
    out["texts"] = [
        *(row(f"by shape, other languages, {kind}", of_kind(against, kind)) for kind in (RIGHT, NOTHING)),
        *(row(f"the same with right values, {way}", found["freedom"], way) for way in (
            "any four changed", "no value given", "pairs rewired")),
        {"case": "the same, each look-alike chosen from two", BAR: rates(
            {x: [r["chosen from two"] for r in v] for x, v in found["freedom"].items()}, HIGH)},
        *(row(f"by shape, {case}", {"": found[case]}) for case in BY_SHAPE),
        *(row(f"made like the Disk, other languages, {kind}", of_kind(like, kind)) for kind in (RIGHT, NOTHING)),
        *(row(f"made like the Disk, {world}", {"": found[world, True]["same"] + found[world, False]["same"]})
          for world in SAME),
        row(f"the same, {OWN}, four shapes misleading", {"": found[OWN, True]["same"]}, WRONG_START)]
    out["occurring"]["highest text"] = max(out["occurring"]["names"]["highest text"], *(
        r["occurring"] for case in SAME_BY_SHAPE for r in found[case]))
    same = {world: found[world, True]["same"] + found[world, False]["same"] for world in SAME}
    out["yardstick"] = {world: {m: yardstick(found[world, True]["others"], m) for m in MEASURES} for world in SAME}
    out["same language"] = {world: {m: [r[m] for r in rows if m in r] for m in MEASURES}
                            for world, rows in same.items()}
    pick = lambda m, kind: {x: [r[m] for r in d[kind] if m in r] for x, d in like.items()}
    out["means"] = [{"measure": m, **{kind: rates(pick(m, kind))["mean"] for kind in (RIGHT, NOTHING)},
                     **{world: mean(out["same language"][world][m]) for world in SAME}} for m in MEASURES]
    out["by steps"] = {**{kind: rates(pick(BY_STEPS, kind), DAVIS_ALL) | {"highest": max(map(max, pick(
        BY_STEPS, kind).values()))} for kind in (RIGHT, NOTHING)}, **{world: rates({"": out["same language"][world][
            BY_STEPS]}, DAVIS_ALL) | {"highest": max(out["same language"][world][BY_STEPS])} for world in SAME}}
    out["off"] = {**{f"by shape, {kind}": mean(r["off"] for d in against.values() for r in d[kind]) for kind in (
        RIGHT, NOTHING)}, **{kind: mean(r["off"] for d in like.values() for r in d[kind]) for kind in (RIGHT, NOTHING)},
                  **{world: mean(r["off"] for r in rows) for world, rows in same.items()}}
    rank = lambda m: [100 * mean((r[m] < piece[m]) + 0.5 * (r[m] == piece[m]) for r in rows)
                      for piece, rows in found["middle"]]
    out["in the middle"] = {"pieces": len(found["middle"]), **{m: {"rank": mean(rank(m)), "error": statistics.stdev(
        rank(m)) / math.sqrt(len(found["middle"]))} for m in (BAR, ALL, KEPT)}}
    out["missed"] = {"texts": len(found["missed"]), "all found": found["missed"].count(0), "most": max(found["missed"])}
    out["worth"] = [{"value": z, **standing(BAR, z, like, found["same"], out)} for z in WORTH]
    return out


# ---------------------------------------------------------------------------------------------- the Disk itself, once
OURS, THEIRS, WITH_LOST = "our list", "Younger's list", "our list with the two pairs that are no longer read"
LOST_PAIRS = (("ma", "ra2"), ("ti", "ra2"))                  # they occurred in 2018 and are gone (Davis 2026, note 11)


def count_the_disk(disk: Text, lists: Lists, counted: Counted, n: dict, how: dict, registered: bool = False) -> dict:
    """All that is counted of the Disk against Linear A. Every search is made `repeats` times and the middle result
    counts, so that its luck does not decide. The Disk, in disguise too, is refused but in the registered run"""
    if pattern(disk.words) == pattern(the_disk().words) and not registered:
        raise SystemExit(BAN)
    which = [m for m in MEASURES if m != REWIRED]
    rows = [counted(f"the text itself, {i}", lambda rng, i=i: measured(
        disk, lists.ours, lists.whole, f"the text {i}", which, **how)) for i in range(n["repeats"])]
    out = {m: statistics.median_low(r[m] for r in rows) for m in which}
    search = {k: v for k, v in how.items() if k != "rewirings"}
    out[REWIRED], out["rewirings"] = counted("the text itself, rewired", lambda rng: against_its_rewirings(
        disk, lists.ours, "the text", n["rewired"], **search))
    named = {OURS: lists.ours, THEIRS: lists.younger, WITH_LOST: Words(lists.ours.words, LOST_PAIRS)}
    pairs = {(disk.shape[a], disk.shape[b]) for a, b in disk.among(disk.first)}
    out["on each list"] = {name: {"value": round(value(pairs, some.pairs), 4), "occur": len(pairs & some.pairs),
                                  "of": len(pairs)} for name, some in named.items()}
    if disk.solution:
        out["its published values"] = {name: occur(disk.pairs, disk.solution, some) for name, some in named.items()
                                       if name != WITH_LOST}
    return out


def conclude(found: dict, own: dict | None, known: dict, langs: dict) -> dict:
    """From what was counted to the labels and, when the Disk is counted, to its place among the known texts and to the
    sentences"""
    shares = {y: d["occurring"][y] for y, d in found["names"].items() if y in d.get("occurring", {})}
    out = {"languages": len(langs), "first": bar_decides(found["names"], langs),
           "second": fit_decides(found["linear a"], langs),
           "occurring": {**rates(shares), "highest text": max(map(max, shares.values()))}}
    if own:
        out["beside"] = {m: standing(m, own[m], found["like"], found["same"], known) for m in MEASURES}
        for m, kind in itertools.product((BAR, ALL, KEPT), (RIGHT, NOTHING)):
            rows = {x: [r[m] for r in d[kind]] for x, d in found["linear a"].items()}
            out["beside"][m].setdefault("by shape", {})[kind] = rate(rows, lambda v: v >= own[m])
        out["second, made like"] = {kind: rates({x: [r[KEPT] for r in d[kind] if KEPT in r] for x, d in found[
            "like"].items()}, DAVIS_KEPT)["reach"] for kind in (RIGHT, NOTHING)}
        out["words on each list"] = {name: form(out["first"], standing(
            BAR, x["value"], found["like"], found["same"], known)["times"]) for name, x in own["on each list"].items()}
        by_rule = [r[BY_STEPS] for d in found["like"].values() for kind in (RIGHT, NOTHING) for r in d[kind]
                   if BY_STEPS in r]
        out["texts by steps"] = len(by_rule) + sum(x["texts"] for x in known["by steps"].values())
        out["sentence"], out["in_the_paper"] = (said(some, out, own, known) for some in (LONG, SHORT))
        out["on_the_steps"] = said_of_the_steps(out, own, known)
    return out


# ----------------------------------------------------------------------------------------------- what will be written
FOR, NEITHER, AGAINST = "for", "neither", "against"                    # the words for the Disk's own value, see `form`
IN_WORDS = {FOR: "speaks for one language", NEITHER: "decides nothing", AGAINST: "speaks rather against one language",
            TELLS_NOT: "decides nothing"}
# The long text, at most 150 words, for the report and docs/REEVALUATION_2026_09.md
LONG = {
    "start": "B. Davis (2018, 2026) argues from pairs of signs, without claiming proof, that the Phaistos Disk is in "
             "Linear A's language.",
    TELLS: " On {languages} known languages (R774) the test of 2018 can tell: {same} of 100 texts reach its bar, 2, "
           "against names in their language, {others} against others.",
    TELLS_NOT: " On {languages} known languages (R774) the test of 2018 hardly tells: {same} of 100 texts reach its "
               "bar, 2, against names in their language, {others} against others. So the Disk's value, {Z} on "
               "today's readings (2.2 in 2018), decides nothing.",
    "value": " Today the Disk has {Z} (2.2 in 2018); with signs rightly matched, such a value comes {times} times as "
             "often in the same language as in another.",
    FOR: " That speaks for one language.",
    NEITHER: " That decides nothing.",
    AGAINST: " That speaks rather against one language.",
    ADDS_LITTLE: " The 94% of 2026 come from fitting: where language and values are right, only {occurring}% of the "
                 "pairs occur in such lists. What fitting adds, a computer finds for {second} of 100 texts in other "
                 "languages; what it finds for the Disk, for {second_like} of 100 made like it.",
    ADDS: " What the fitting of 2026 adds, a computer finds for few texts in other languages, {second} of 100; what "
          "it finds for the Disk, for {second_like} of 100 made like it. But where language and values are right, "
          "only {occurring}% of the pairs occur, not the 94% of 2026.",
    "end": " It may still be one language.",
    "end, for": " Neither test gives a sign its value."}
# The short one, at most 45 words, for PAPER.md
SHORT = {
    "start": "B. Davis (2018, 2026) argues from pairs of signs that the Phaistos Disk is probably in Linear A's "
             "language.",
    TELLS_NOT: " On known languages (R774) the test of 2018 hardly tells one language from two;",
    FOR: " Tried on known languages (R774), the test of 2018 speaks for this, without proving it;",
    NEITHER: " On known languages (R774) the test of 2018 can tell, but today's value decides nothing;",
    AGAINST: " On known languages (R774) the test of 2018 can tell; today's value speaks rather against this;",
    ADDS_LITTLE: " the 94% of 2026 come from fitting.",
    ADDS: " few texts in other languages reach the fit of 2026.",
    "end": " It remains possible.", "end, for": "", "end, ADDS": ""}
# On Davis's steps of 2026, imitated by rule; for section 70 alone. AMONG the known texts made like the Disk, or ABOVE
# them all: none of any kind has as much, each counted on its own kind of list, and none of half A came as far
AMONG, ABOVE = "among", "above"
ON_STEPS = {
    "start": "With Davis's steps of 2026, imitated by rule, {steps}% of the Disk's pairs occur in Linear A;",
    AMONG: " of 100 texts made like it, {others} in other languages and {same} in the language of their list do as "
           "well.",
    ABOVE: " none of {texts} known texts made like it does as well on its list, in the same language or another, so no "
           "known case tells what this means."}


def shown(z: float, line: float = HIGH) -> str:
    """A value of 2018 with two decimals, or with as many as it needs to stand on its own side of the bar"""
    for n in range(2, 12):
        text = f"{z:.{n}f}"
        if (float(text) >= line) == (z >= line):
            break
    return (text if float(text) else text.lstrip("-")).replace("-", "\N{MINUS SIGN}")


def whole(x: float) -> str:
    """A rate of 100 in words or as a whole number"""
    return "none" if x == 0 else "under 1" if x <= 0.5 else f"{x:.0f}"


def tenth(x: float) -> str:
    return f"{x:.1f}" if x >= 0.05 else "under 0.1"


def between(low: float, high: float, say=whole) -> str:
    """Two numbers as a range, or one if they are printed alike"""
    return say(low) if say(low) == say(high) else f"{say(low)} to {say(high)}"


def span(times: dict) -> tuple:
    """The lowest and the highest of the times, over the kinds of texts in the same language"""
    return min(times.values()), max(times.values())


def form(first: dict, times: dict) -> str:
    """Which words the Disk's own value gets, if the first test can tell: FOR if texts of every kind have such a value
    at least 1.5 times as often in the same language as in another, AGAINST if all have it at most two thirds as
    often"""
    low, high = span(times)
    return (TELLS_NOT if first["label"] == TELLS_NOT else FOR if low >= OFTEN - TINY else
            AGAINST if high <= 1 / OFTEN + TINY else NEITHER)


def of_the_steps(out: dict, own: dict, known: dict) -> str:
    """Which of the two sentences on the steps holds"""
    farthest = max(known["by steps"][kind]["highest"] for kind in (RIGHT, NOTHING))
    return ABOVE if own[BY_STEPS] > farthest + TINY and not any(out["beside"][BY_STEPS]["reach"].values()) else AMONG


def said_of_the_steps(out: dict, own: dict, known: dict) -> str:
    """The sentence on Davis's steps that the registration has for this outcome, with its numbers"""
    reach = out["beside"][BY_STEPS]["reach"]
    others, same = ([x for w, x in reach.items() if (w in (RIGHT, NOTHING)) == other] for other in (True, False))
    return (ON_STEPS["start"] + ON_STEPS[of_the_steps(out, own, known)]).format(
        steps=f"{own[BY_STEPS]:.0f}", texts=out["texts by steps"], others=between(min(others), max(others)),
        same=between(min(same), max(same)))


def said(texts: dict, out: dict, own: dict, known: dict) -> str:
    """The text that the registration has for this outcome, with its numbers"""
    first, second, times = out["first"], out["second"], out["beside"][BAR]["times"]
    shares = [out["occurring"]["mean"], *(r["occurring"]["mean"] for r in known["texts"] if r["case"] in [
        f"by shape, {case}" for case in SAME_BY_SHAPE])]
    took_part = sorted((len(first["by language"]), first["texts"]))       # with a list of its own names; with a text
    gaps = {"languages": between(*took_part), "same": whole(first["same"]), "others": whole(first["others"]),
            "Z": shown(own[BAR]), "times": between(*span(times), tenth), "occurring": between(min(shares), max(shares)),
            "second": between(*sorted(second[f"outside, {kind}"]["reach"] for kind in (RIGHT, NOTHING))),
            "second_like": between(*sorted(out["beside"][KEPT]["reach"][kind] for kind in (RIGHT, NOTHING)))}
    which = form(first, times)
    end = next(k for k in (f"end, {which}", f"end, {second['label']}", "end") if k in texts)
    parts = ["start", *([TELLS, "value"] if texts is LONG and which != TELLS_NOT else []), which, second["label"], end]
    return "".join(texts[k] for k in parts).format(**gaps)


# ------------------------------------------------------------------------------------------ the report and the tables
def ranged(x: dict) -> str:
    """A rate with the middle 95% behind it, if there are several languages"""
    return whole(x["reach"]) + (f" ({between(*x['95%'])})" if x["95%"] and x["95%"][1] else "")


def results_lines(d: dict, known: dict) -> list:
    """The report of the run in words"""
    first, second, own = d["first"], d["second"], d["the_disk"]
    lines = [
        "R774 -- TWO ARGUMENTS THAT THE PHAISTOS DISK IS IN LINEAR A'S LANGUAGE, TRIED ON KNOWN LANGUAGES (registered)",
        "", f"{d['languages']} languages of half B; {first['texts']} give texts that are like the Disk by shape, "
        f"{first['lists']} of them long enough lists of names.", "",
        f"THE FIRST ARGUMENT, the bar of 2018: {first['label']}",
        f"   Of 100 texts, how many have a value of 2 or more: {whole(first['same'])} against names in their own "
        "language,", f"   {whole(first['others'])} against names of other families (the difference with 95% "
        f"{first['low']:.0f} to {first['high']:.0f}), {whole(first['family'])} in another language of the family.",
        "   Without the near twins of languages of half A: {} and {}.".format(*map(whole, first["without twins"])),
        "   In their own language: " + ", ".join(f"{x} {whole(v)}" for x, v in sorted(first["by language"].items())),
        "",
        f"THE SECOND ARGUMENT, what the values fitted in 2026 add: {second['label']}",
        "   Of 100 texts in other languages, how many reach against Linear A's list what Davis's solution reaches:"]
    for key, title in (("outside", "88 of the 93 pairs outside the look-alikes"), ("all", "108 of all 115 pairs")):
        lines.append(f"   {title}: " + "; ".join(
            f"{ranged(x)} with {kind}, {whole(x['without twins'])} without the twins"
            for kind in (RIGHT, NOTHING) if (x := second[f"{key}, {kind}"])))
    lines.append("   The lowest share of all pairs that the fit reaches for any of these texts: {:.0f}%.".format(
        min(second[f"all, {kind}"]["lowest"] for kind in (RIGHT, NOTHING))))
    if own:
        lines.append("   Of texts made like the Disk 88 of the 93: " + "; ".join(
            f"{whole(x)} with {kind}" for kind, x in d["second, made like"].items()))
    lines += ["", f"WITHOUT ANY FIT, where language and all values are right, {d['occurring']['mean']:.0f} of 100 "
              f"pairs of a text occur in a list of names (highest text {d['occurring']['highest text']:.0f}).", ""]
    if not own:
        return lines + ["The labels stand. The Disk itself has not been counted yet."]
    lines += ["THE DISK, beside the two labels and without one. Behind each number: of 100 texts made like it, how "
              "many have", "as much in other languages (with right values; with values that mean nothing) | in the "
              "language of the list |", "how many times as often a value like this comes there as in other languages "
              "with right values; and as in", "those whose values mean nothing. Shares are counted from the average of "
              "other languages on the same kind of list"]
    lines += [f"   value of 2018, {name}: {shown(x['value'])} ({x['occur']} of {x['of']} pairs occur; by the rule for "
              f"the words: {IN_WORDS[d['words on each list'][name]]})" for name, x in own["on each list"].items()]
    say = {APART: lambda v: f"{v:.2f}", ALIKE: lambda v: f"{v:.0f}", **dict.fromkeys((BAR, BAR_TURNED, REWIRED), shown)}
    for m, x in d["beside"].items():
        reach, same = x["reach"], [w for w in x["reach"] if w not in (RIGHT, NOTHING)]
        lines += [f"   {m}: {say.get(m, lambda v: f'{v:.1f}%')(own[m])}", f"      {whole(reach[RIGHT])}; "
                  f"{whole(reach[NOTHING])} | " + ", ".join(f"{w} {whole(reach[w])}" for w in same) +
                  " | {} times; {} times".format(*(between(*span(x[k]), tenth) for k in ("times", "times, nothing")))
                  + ("; by shape alone {}; {}".format(*(whole(x["by shape"][k]) for k in (RIGHT, NOTHING)))
                     if "by shape" in x else "")]
    lines.append(f"   of 100 rewirings of its pairs, how many reach as many: {whole(own['rewirings'])}")
    if "its published values" in own:
        lines.append("   pairs that occur with the 45 values that Davis has found: " + ", ".join(
            f"{k} on {name}" for name, k in own["its published values"].items()))
    return lines + ["", "THE SENTENCE", d["sentence"], "", "ON THE STEPS, beside it", d["on_the_steps"], "",
                    "IN THE PAPER", d["in_the_paper"]]


def in_a_table(head: list, rows) -> list:
    """A table in Markdown, its first column to the left"""
    line = lambda cells: f"| {' | '.join(cells)} |"
    return [line(head), "|---|" + "---:|" * (len(head) - 1), *map(line, rows)]


def tables(known: dict) -> dict:
    """The tables of the registration, made from the file of the known cases"""
    kinds, same = ("same", "family", "others"), [w for w in known["worth"][0]["reach"] if w not in (RIGHT, NOTHING)]
    reach = lambda r, key: ranged(r[key]) if key in r else ""
    average = lambda r, key: f"{r[key]['mean']:.{0 if key in ('occurring', FOUND) else 1}f}" if key in r else ""
    size = lambda r: next(r[key] for key in (ALL, BAR) if key in r)
    return {
        "bar": in_a_table(["of 100 texts by shape with 2 or more (95%); 2.2 or more", "in the language of the names",
                           "in another of the family", "in other families"], (
            [r["way"], *(f"{ranged(r[k])}; {whole(r[k]['2.2'])}" if k in r else "" for k in kinds)]
            for r in known["bar"])),
        "texts": in_a_table(["kind of texts", "languages", "texts", "value of 2018: 2 or more", "all pairs, %",
                             "108 of 115", "outside, %", "88 of 93", "letters", "words", "right values, %",
                             "without a fit, %"], (
            [r["case"], str(size(r)["languages"]), str(size(r)["texts"]), reach(r, BAR), average(r, ALL), reach(r, ALL),
             average(r, KEPT), reach(r, KEPT), reach(r, APART).split(" (")[0], reach(r, ALIKE).split(" (")[0],
             average(r, FOUND), average(r, "occurring")] for r in known["texts"])),
        "worth": in_a_table(["value", "other languages", "values that mean nothing", *same, "times as often",
                             "the same, against values that mean nothing"], (
            [shown(r["value"], 99), *(whole(r["reach"][w]) for w in (RIGHT, NOTHING, *same)),
             *(between(*span(r[k]), tenth) for k in ("times", "times, nothing"))]
            for r in known["worth"] if 0 <= r["value"] < 3))}


# -------------------------------------------------------------------------------- a made-up world with a known answer
def made_up_language(name: str) -> dict:
    """A language that does not exist: fifty syllables, some much commoner than others, each followed by fourteen
    alone. Its text repeats the words of a small stock, its names are new words"""
    rng, signs = random.Random(f"made up {name}"), [c + v for c in ("", *"dkmnprstz") for v in "aeiou"]
    often, after = {s: rng.paretovariate(1.5) for s in signs}, {s: rng.sample(signs, 14) for s in signs}

    def word() -> tuple:
        out = rng.choices(signs, [often[s] for s in signs])
        for _ in range(rng.choices((1, 2, 3, 4, 5, 6), (10, 26, 34, 20, 6, 4))[0]):
            out += rng.choices(after[out[-1]], [often[s] for s in after[out[-1]]])
        return tuple(out)

    stock = [word() for _ in range(600)]
    return {"text": rng.choices(stock, [1 / (i + 5) for i in range(600)], k=1500), "family": name, "places": [],
            "persons": [word() for _ in range(1500)]}


def made_up_world(same: bool = True) -> tuple:
    """(languages, disk, lists): five made-up languages; in the Disk's place a text in a sixth, its signs as numbers; in
    Linear A's place names in the language of this disk or, if not `same`, in one more"""
    real, rng = the_disk(), random.Random(7)
    langs = {x: made_up_language(x) for x in ("one", "two", "three", "four", "five")}
    own = made_up_language("six")
    listed = (own if same else made_up_language("seven"))["persons"][:900]
    words = role = None
    while not role:
        words = text_like(own["text"], real, rng)
        role = words and stand_ins(words, real, real.shape, rng, Words(listed).often)
    number = {s: f"{i:02}" for i, s in enumerate(sorted({s for w in words for s in w}), 1)}
    of = lambda some: {number[role[k]]: role[k] for k in some if k in role}
    disk = Text([[number[s] for s in w] for w in words], of(real.shape), of(real.first), of(real.kept), of(real.nine))
    return langs, disk, Lists(listed, listed, listed)


SMALL = {"lists": 2, "same": 6, "others": 2, "texts": 2, "like": 1, "values": 3, "rewired": 4, "repeats": 1}
SMALL_HOW, SMALL_WORK = {"runs": 2, "steps": 3000, "rewirings": 2}, 2000


def selftest(say=print) -> bool:
    """Cases with a known answer. No text of Linear A and no language of half B is opened, the Disk is held against no
    list"""
    passed, known = [], json.loads(KNOWN_JSON.read_text(encoding="utf-8"))

    def check(what: str, got, want) -> None:
        passed.append(got == want)
        say(f"as it should be: {what}: {got}" if got == want else f"WRONG: {what}: {got}, not {want}")

    pairs, inside = {("a", "b"), ("b", "c"), ("c", "c")}, {("a", "b"), ("b", "c"), ("c", "a"), ("b", "b")}
    ways = [dict(zip("abc", p)) for p in itertools.permutations("abc")]
    hits = [sum((v[x], v[y]) in inside for x, y in pairs) for v in ways]
    check("the value of 2018 over all six ways to deal three values", round(value(pairs, inside), 9),
          round((hits[0] - mean(hits)) / statistics.pstdev(hits), 9))
    disk = the_disk()
    check("the Disk: words, pairs, those among 14 and 15 look-alikes, those outside the 14 kept", (
        len(disk.words), len(disk.pairs), len(disk.among(disk.first)), len(disk.among(disk.shape)),
        len(disk.pairs) - len(disk.among(disk.kept))), (61, 115, 23, 25, 93))
    langs, made, lists = made_up_world()
    d = run(langs, made, lists, known, Counted(say=lambda *_, **__: None), SMALL, SMALL_HOW, SMALL_WORK)
    check("the first test on five made-up languages", d["first"]["label"], TELLS)
    check("a made-up disk in the language of the list: a value of 2 or more", d["the_disk"][BAR] >= HIGH, True)
    check("its sentences without a gap", re.findall(r"[{}]|\bnan\b", d["sentence"] + d["on_the_steps"] + d[
        "in_the_paper"]), [])
    return all(passed)


# ------------------------------------------------------------------------------------------------- the registered run
PINNED = ("analysis/r774_phaistos_disk.py", "analysis/r748_other_languages_control.py", "reports/r774/disk.tsv",
          "reports/r774/languages.tsv", "reports/r774/known_cases.json",
          "data/corpus_2026_12_25/linear_a_2026_12_25.json", "tests/test_r774_phaistos_disk.py")


def sha(path: Path) -> str:
    """With line ends LF, but for an archive"""
    return hashlib.sha256(path.read_bytes() if path.suffix == ".zip" else path.read_bytes().replace(
        b"\r\n", b"\n")).hexdigest()


def pins() -> dict:
    """{file: its hash} as the registration has them; a local file under its name alone"""
    if not REGISTRATION.is_file():
        raise SystemExit(f"R774: the registration is missing (docs/{REGISTRATION.name}); nothing was counted.")
    return dict(re.findall(r"^\| `([^`]+)`(?:, local)? \| `([0-9a-f]{64})` \|$",
                           REGISTRATION.read_text(encoding="utf-8"), re.M))


def as_json(d: dict) -> str:
    """One entry to a line, and one of its own to a line if it is a list or has names"""
    one = lambda x: json.dumps(x, ensure_ascii=False)

    def entry(k: str, v) -> str:
        if not v or not isinstance(v, (dict, list)):
            return f" {one(k)}: {one(v)}"
        rows = map(one, v) if isinstance(v, list) else (f"{one(q)}: {one(x)}" for q, x in v.items())
        begin, end = "[]" if isinstance(v, list) else "{}"
        return f" {one(k)}: {begin}\n  " + ",\n  ".join(rows) + f"\n {end}"

    return "{\n" + ",\n".join(entry(k, v) for k, v in d.items()) + "\n}\n"


def run(langs: dict, disk: Text, lists: Lists, known: dict, counted: Counted, n: dict = DRAWS, how: dict = {},
        work: int = WORK, registered: bool = False, write=lambda d: None) -> dict:
    """The whole count: the labels, which are written before the Disk is touched; texts made like it; the Disk itself"""
    found = that_decides(langs, disk, lists, counted, n, how)
    write({**conclude(found, None, known, langs), "the_disk": None})
    found |= beside_it(langs, found["parts"], disk, lists, counted, n, how, work)
    own = count_the_disk(disk, lists, counted, n, how, registered)
    return {**conclude(found, own, known, langs), "the_disk": own, **found}


def registered(minutes: float | None = None) -> None:
    """The one run. If it was interrupted, or its minutes were over, it goes on where it was"""
    if OUT_JSON.exists() and json.loads(OUT_JSON.read_text(encoding="utf-8"))["the_disk"]:
        raise SystemExit(f"R774: the one run has been made (reports/r774/{OUT_JSON.name}); nothing was counted.")
    want = pins()
    need()
    other = [f for f in PINNED if not (ROOT / f).is_file() or sha(ROOT / f) != want.get(f)]
    other += [f for f in LOCAL if sha(local(f)) != want.get(f)]
    if other:
        raise SystemExit(f"R774: not the registered files: {', '.join(other)}; nothing was counted.")
    if not selftest(say=lambda line: None):
        raise SystemExit("R774: the self-test failed; nothing was counted.")
    known = json.loads(KNOWN_JSON.read_text(encoding="utf-8"))

    def write(d: dict) -> None:
        d = json.loads(json.dumps({"round": "r774", "registered": True, "corpus_sha256": sha(CORPUS), **d}))
        OUT_JSON.write_bytes(as_json(d).encode("utf-8"))
        OUT_RESULTS.write_bytes(("\n".join(results_lines(d, known)) + "\n").encode("utf-8"))

    write(run(known_languages("B", registered=True), the_disk(), lists_of_linear_a(), known, Counted(SO_FAR, minutes),
              registered=True, write=write))
    SO_FAR.unlink()
    print(OUT_RESULTS.read_text(encoding="utf-8"))


def known_case(minutes: float | None = None) -> None:
    """Makes reports/r774/known_cases.json; it can be stopped too"""
    need()
    counted = Counted(FOLDER / "known_cases_so_far.json", minutes)
    found, lists = count_known_cases(counted)
    families = {r["language"]: {"family": r["family"]} for r in table(LANGUAGES_TSV) if r["half"] == "A"}
    known = json.loads(json.dumps(summary(found, lists, families)))
    KNOWN_JSON.write_bytes(as_json(known).encode("utf-8"))
    counted.path.unlink()
    print("made: reports/r774/known_cases.json")


def main(argv: list) -> None:
    minutes = float(argv[argv.index("--minutes") + 1]) if "--minutes" in argv[1:-1] else None
    what = argv[0] if len(argv) == (3 if minutes else 1) else None
    if what == "--selftest" and not minutes:
        raise SystemExit(0 if selftest() else "R774: the self-test failed")
    if what == "--known-case":
        known_case(minutes)
    elif what == "--registered":
        registered(minutes)
    else:
        raise SystemExit("R774: nothing was counted. This is a registered round: its one run on the languages of half "
                         "B and on the Phaistos Disk needs the argument --registered, after "
                         "docs/R774_PHAISTOS_DISK_REGISTRATION.md has been published. --selftest and --known-case "
                         "touch neither.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
