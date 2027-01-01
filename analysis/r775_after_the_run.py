"""
R775 AND R781, AFTER THE RUNS -- WHAT DO THE ANSWERS REST ON? (post hoc)
========================================================================

The registered counts (r775_sounds_inside.py, r781_e_and_i_o_and_u.py) gave HOLD three times: signs that share a
consonant in Linear B behave alike in the words of Linear A, signs that share a vowel do, and the signs for e and i, or
o and u, are hardly mere variants. What does this rest on? Four reviewers and a referee counted with programs of their
own (in brackets: who asked, 1 to 4 and R). This script makes the numbers of sections 75 and 76 and of the short paper
with the functions of the registered programs. All was asked after the outcomes were known; no label changes.

1. the_consonants(): do they hang on one sign or one word (3)? On N, which seldom begins a word, and Q, which often does
   (3)? Words found only outside Haghia Triada do not show them: are other parts of the words, as long, as weak (3)?
   come_back(): do the habits that the consonants have at Haghia Triada come back in these words (4, after the lead)?
2. habit(): a plain vowel (A, E, I, O, U) seldom follows a sign with i or u: in all words, at Haghia Triada, elsewhere,
   on clear readings, and in the pieces of broken words, which the run had left out (2). p: how often the difference is
   as great if the vowels are shuffled among the signs of each consonant.
3. cases(): both answers on other lists. Without the six places where a sign with o stands before a plain vowel, without
   their words (2), or one of these (1); without all places before a plain vowel (3); with the broken words (2); every
   word as often as it stands (3); on clear readings (2), and without four words with a doubtful sign that the run's
   table of doubt does not have (2, R). Words are named by their tablets and last signs: what follows a first A- is
   still to be counted, and nobody should see it here.
4. if_granted(): the vowels if it is known beforehand how seldom a plain vowel follows i and u, as KLaci had seen (1);
   and if a, e, o are granted to be one kind of vowels and i, u another (1).
5. tsirkas(): C. Tsirkas's count of August 2026 on our words (2). linear_b(): the habit there, and how often j follows a
   sign with i (1). in_youngers_text(): what J. Younger's pages have beyond our words (2, R).
6. Lists in known languages. clearer(): how many, with right sounds or with a third of the signs wrong, show the vowels
   more clearly than Linear A (3), the consonants as clearly (3), more than two kinds of vowels (1)? together(): how
   often do all answers of Linear A meet (2, 3)? by_neighbours(): does N. Correll's way see right vowels (3)?
   with_new_text(): what becomes of a HOLD of R781 if as many pieces of words are added as Linear A has (2)?
   cut_in_two(): how often do the places of the consonants come back from one part of a list in the other (4)?

Usage: r775_after_the_run.py                         three minutes on a quiet computer; keeps the known lists, and what
                                                     needs J. Younger's pages if they are missing (LINA_R736_INPUTS)
       r775_after_the_run.py --known-case [seconds]  the known lists, language by language (LINA_R770_LISTS), some ten
                                                     minutes in all; the next call goes on, or begins anew
"""
from __future__ import annotations

import collections
import importlib.util
import itertools
import json
import random
import re
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "reports" / "r775" / "after_the_run.json"
OUT_RESULTS = ROOT / "analysis" / "r775_after_the_run_results.txt"
spec = importlib.util.spec_from_file_location("r781_after", ROOT / "analysis" / "r781_e_and_i_o_and_u.py")
Q = importlib.util.module_from_spec(spec)                                                             # R781's program
sys.modules["r781_after"] = Q
spec.loader.exec_module(Q)
m = Q.m                                                                                      # and R775's, as it uses it
SEED = 77501
# how often is shuffled: for the vowels, the consonants, the habit, what is granted, C. Tsirkas's count; to find the
# sign or word that matters most; for a known list; the ways of R781 there, if over 10,000; how many parts and halves
TIMES = {"vowels": 199_999, "consonants": 199_999, "habit": 199_999, "granted": 4_000_000, "tsirkas": 99_999,
         "one left out": 199, "known": 999, "ways": 1_999, "parts": 3_000, "halves": 300}
LISTS = {"clearer": 8, "together": 30, "by neighbours": 8, "with new text": 25, "cut in two": 8}      # of each language
OF_ALL, AT_HT = ("clearer", "cut in two"), 302             # the parts with all languages; the words of Haghia Triada
HIGH, O = (2, 4), 3                                                                     # i and u, and o, in m.VOWELS
MARKS = {"PR Za 1": "se-to-i-ja", "KN Zc 6": "*34-ti-ri", "PH 2": "-tu-qi", "KH 11": "*349-to-i"}       # as words end
RIGHT, THIRD, TENTH = m.in_words(m.RIGHT), "a third wrong", "a tenth of the signs wrong"
CLEARER = ("vowels clearer than in Linear A", "consonants as clear", "more than two kinds of vowels")


# ------------------------------------------------------------------------------------------------- the count, the words
def measured(signs, question: str, labels: np.ndarray) -> np.ndarray:
    """G of each table of R775, for each row of labels"""
    tables = m.damped(signs, m.DAMP[question])
    return np.concatenate([m.values(tables, x, question) for x in np.array_split(labels, len(labels) // 2000 + 1)])


def shuffled(signs, question: str, times: int, rng, within=None) -> tuple:
    """(R775's p, the sum behind it), with more or fewer shuffles than the run, or inside other groups of signs"""
    rng = rng if isinstance(rng, np.random.Generator) else np.random.default_rng([SEED, rng])
    own, groups = (signs.vowel, signs.consonant) if question == "vowels" else (signs.consonant, signs.vowel)
    x = measured(signs, question, with_own(own, m.deal(own, groups if within is None else within, times, rng)))
    return share(sums := total(x, x)), float(sums[0])


with_own = lambda own, deals: np.concatenate([own[None, :], deals])
share = lambda x: float((x >= x[0] - 1e-9).mean())                                 # how many are as large as the first
total = lambda x, among: ((x - among.mean(0)) / np.where(among.std(0) > 1e-12, among.std(0), 1)).sum(1)
z = lambda x: (x - (e := x.sum(-1, keepdims=True) * x.sum(-2, keepdims=True) / x.sum((-1, -2), keepdims=True))) / (
    np.sqrt(np.where(e > 0, e, 1)))                              # (O - E) / root of E in each cell of a stack of tables
vowels = lambda signs, within=None: round(shuffled(signs, "vowels", TIMES["vowels"], 1, within)[0], 4)
two_kinds = lambda signs: 2 * signs.consonant + np.isin(signs.vowel, HIGH)   # to shuffle inside a, e, o and inside i, u
runs = lambda w, most: {w[i:i + n] for n in range(2, most + 1) for i in range(len(w) - n + 1)}
named = lambda name: re.sub(r"(?<=[A-Z])(?=([WZ][a-z])?\d)|(?<=[WZ][a-z])(?=\d)", " ", name)       # KN Zc 6 for KNZc6
whole = lambda some: Q.count((), rows=[(m.signs_of(w), True) for w in some])                # every sign of them counts


def places(corpus: dict) -> list:
    """[(inscription, word)], every place where the run reads a whole word: by its own reader, one token at a time"""
    return [(name, w) for name, rec in corpus.items() for i, token in enumerate(rec["transliteratedWords"])
            if "-" in token for w in m.words_of({name: rec}, {name: {*range(len(rec["words"]))} - {i}})]


def six_places(found: list) -> list:
    """[(inscription, pair of signs, word)] where a sign with o stands before a plain vowel"""
    o, plain = (lambda s: (x := m.sound(s)) and x[0] and x[1] == "o"), lambda s: (x := m.sound(s)) and not x[0]
    return [(named(name), f"{s}-{t}", w) for name, w in found for s, t in itertools.pairwise(w.split("-"))
            if o(s) and plain(t)]


def beyond(pieces, words) -> list:
    """Each different piece once, but none that stands inside a whole word or inside a longer piece"""
    pieces = [*dict.fromkeys(pieces)]
    there = set().union(*(runs(w, len(w)) for w in map(m.signs_of, words)), *(runs(w, len(w) - 1) for w in pieces))
    return [w for w in pieces if w not in there]


def broken_words(corpus: dict, words: list) -> list:
    """The pieces of two to ten signs of the words that the run leaves out because a sign is lost in them or directly
    beside them; they are cut at every sign that is lost, unreadable or no syllable"""
    r774, r761, out = m.r774(), m.r767().R761, []
    syllable = lambda s: bool(r774.SIGN.fullmatch(s)) and s not in r774.NO_SYLLABLES
    for rec in corpus.values():
        line, at = rec["parsedInscription"], 0
        for token, glyphs in zip(rec["transliteratedWords"], rec["words"]):
            core = glyphs.replace(r774.LOST, "")
            start = line.find(core, at) if core.strip() else -1
            at = start + len(core) if start >= 0 else at
            around = token + glyphs + (line[max(0, start - 1):start] + line[at:at + 1] if start >= 0 else "")
            if "-" in token and re.search(rf"[{r774.LOST}\[\]]", around) and token.strip("[]") not in r761.ACCOUNT:
                signs = re.sub(rf"([{r774.LOST}\[\]])", r"-\1-", token).split("-")
                out += [tuple(map(r761.spelled, some)) for good, some in itertools.groupby(signs, syllable) if good]
    return beyond([w for w in out if 2 <= len(w) <= m.r767().LONGEST], words)


# -------------------------------------------------------------------------------------- 1. the consonants, 2. the habit
def come_back(one: list, two: list, signs, times: int, rng, within=None) -> dict:
    """Do the habits that the consonants have in one part of the words (rows of R775) come back in the other? For R775's
    two tables the sum over the cells of z in the one part times z in the other; p for each and for both. The same
    shuffle goes for both parts, so that a sign's likeness to itself is in every sum. `signs`: those of all words"""
    labels = with_own(signs.consonant, m.deal(signs.consonant, signs.vowel if within is None else within, times, rng))
    parts, apart, sums = [m.tally((), rows=rows) for rows in (one, two)], 1 - np.eye(len(m.CONSONANTS)), []
    parts = [(np.searchsorted(signs.names, x.names), m.damped(x, m.DAMP["consonants"])) for x in parts]
    for some in np.array_split(labels, times // 2000 + 1):
        after = [z(m.in_groups(x["next"], some[:, at], len(apart), True) * apart) * apart for at, x in parts]
        place = [z(m.in_groups(x["place"], some[:, at], len(apart), False)) for at, x in parts]
        sums.append(np.stack([(a * b).sum((1, 2)) for a, b in (after, place)], 1))
    x = np.concatenate(sums)
    p = {name: round(share(y), 5) for name, y in zip(("what follows", "place", "both"), (*x.T, total(x, x)))}
    return {**p, "spreads above chance, place": round(float((x[0, 1] - x[:, 1].mean()) / x[:, 1].std()), 2)}


def the_consonants(words: list, elsewhere: list, run: dict) -> dict:
    """p of the consonants without one sign or word, and with N and Q held; how many parts are as weak as `elsewhere`"""
    signs, rng, by = m.tally(words), np.random.default_rng([SEED, 2]), collections.defaultdict(list)
    p = lambda x, times, rng=3, within=None: round(shuffled(x, "consonants", times, rng, within)[0], 5)
    weakest = lambda lists: p(min(lists, key=lambda x: shuffled(x, "consonants", TIMES["one left out"], 4)[1]),
                              TIMES["consonants"] // 4)
    held = np.isin(signs.consonant, [m.CONSONANTS.index(c) for c in "nq"])
    size, own = (lambda w: min(6, len(m.signs_of(w)))), run["beside_it"]["found only elsewhere"]["consonants"]
    for w in words:
        by[size(w)].append(w)
    as_weak, sizes = 0, collections.Counter(map(size, elsewhere))
    for _ in range(TIMES["parts"]):
        part = m.tally([w for k, n in sizes.items() for w in rng.choice(by[k], n, False)])
        as_weak += p(part, 99, rng) > .08 and p(part, 999, rng) >= own             # most are clear after a few shuffles
    alone = np.where(held, 100 + np.arange(len(held)), signs.vowel)                    # N and Q are not shuffled at all
    cut = lambda part: [m.shared([w for w in words if (w in part) == there]) for there in (False, True)]
    back = lambda part, within=None, times=TIMES["consonants"] // 2: come_back(
        *cut({*part}), signs, times, np.random.default_rng([SEED, 9]), within)
    spread = lambda part: back(part, None, TIMES["ways"])["spreads above chance, place"]
    halves = np.array([spread([w for k, n in sizes.items() for w in rng.choice(by[k], n, False)])
                       for _ in range(TIMES["halves"])])
    return {"without any one sign, at most": weakest([m.tally(words, m.without(lambda s, x, one=one: s == one))
                                                      for one in signs.names]),
            "without any one word, at most": weakest([m.tally([w for w in words if w != one]) for one in words]),
            "N and Q left as they are": p(signs, TIMES["consonants"], within=alone),
            "outside Haghia Triada": {"p": own, "different words": len(elsewhere), "parts by lot": TIMES["parts"],
                                      "as weak, of 1,000 parts by lot": round(1000 * as_weak / TIMES["parts"], 1)},
            "the habits of Haghia Triada come back there": {**back(elsewhere), "halves by lot": len(halves), (
                "as far above chance, of 100 halves"): round(100 * float((halves >= spread(elsewhere)).mean()), 1)},
            "the same, among similarly common signs": back(elsewhere, m.halves(signs, signs.vowel)),
            "the same, N and Q left as they are": back(elsewhere, alone)}


def habit(x: tuple) -> dict:
    """{kind of signs: [how often a plain vowel follows, of how many places before a sign of known sound]}"""
    (signs, plain), n, k = x, x[0].kind.sum(1), x[0].plain
    deals = m.deal(signs.vowel, signs.consonant, TIMES["habit"], np.random.default_rng([SEED, 5]))
    high, i_or_u = np.isin(with_own(signs.vowel, deals), HIGH), plain[:, HIGH].sum(1)
    less, kinds = (~high @ k) / (~high @ n) - (high @ k) / (high @ n), (~high[0], high[0])
    return {**{name: [int(k[some].sum()), int(n[some].sum())] for name, some in zip(("a, e, o", "i, u"), kinds)},
            "before I or U": [int(i_or_u[some].sum()) for some in kinds], "p": round(share(less), 4)}


# ---------------------------------------------------------------------------------------------------- 3. on other lists
def cases(corpus: dict, found: list, pieces: list) -> dict:
    """{what: (the signs, the plain vowels after them)}"""
    r761, words, six = m.r767().R761, [*dict.fromkeys(w for _, w in found)], six_places(found)
    doubtful, _ = m._load("r775_r758", "analysis/r758_clear_readings_alone.py").align(corpus, r761.table(r761.MARKS))
    missing = m._load("r775_after_r767", "analysis/r767_after_the_run.py").MARKS_MISSING
    clear = [w for w in m.words_of(corpus, doubtful, registered=True) if w not in missing]       # as in the run's count
    every, but = Q.count(words), lambda *out: Q.count([w for w in words if w not in out])
    no = lambda some: (replace(every[0], plain=every[0].plain * ~some), every[1] * ~some[:, None])
    return {"all words": every, **{f"without the word of {name}": but(w) for name, _, w in six},
            "without the six words": but(*(w for *_, w in six)), "without the six places": no(every[0].vowel == O),
            "without the places before a plain vowel": no(every[0].vowel >= 0),
            "with the broken words": Q.count([*map(m.signs_of, words), *pieces]),
            "every word as often as it stands": whole([w for _, w in found]), "clear readings": Q.count(clear),
            "clear readings, the word of PR Za 1 left out": Q.count([w for w in clear if w != MARKS["PR Za 1"]]),
            "clear readings, all four left out": Q.count([w for w in clear if not w.endswith((*MARKS.values(),))])}


def number(x: tuple, rng=None) -> dict:
    """R781: the number of Linear B's own way with all pairs and without those seen before, and p, by the larger"""
    d = Q.counted(*x, ways := Q.exchanges(x[0], rng, TIMES["ways"]))
    return {"number": [d[k]["as_good"] for k in (Q.ALL, Q.APART)], "of": len(ways), "p": round(d["p"], 4)}


# -------------------------------------------------------------------------------------------------- 4. what is granted
def if_granted(signs) -> dict:
    """Of the shuffles in which a plain vowel follows i and u as seldom as with Linear B's vowels, how many do as well
    as these, and how many are in the highest hundredth of all shuffles, which gives a HOLD?"""
    rng, own = np.random.default_rng([SEED, 7]), signs.vowel
    deals, often = lambda n: m.deal(own, signs.consonant, n, rng), lambda some: np.isin(some, HIGH) @ signs.plain
    every = measured(signs, "vowels", with_own(own, deals(99_999)))
    kept = [some[often(some) <= often(own)] for some in map(deals, [20_000] * (TIMES["granted"] // 20_000))]
    sums, among = total(measured(signs, "vowels", np.concatenate(kept)), every), total(every, every)
    of_100 = lambda line: round(100 * float((sums >= line).mean()), 1)
    return {"KLaci's number": {"shuffles that give it": len(sums), "as good as Linear B's, of 100": of_100(among[0]),
                               "HOLD, of 100": of_100(np.quantile(among, 1 - m.YES))},
            "two kinds of vowels": vowels(signs, two_kinds(signs))}


# --------------------------------------------------------------------------------------- 5. others' counts, other texts
def tsirkas(words: list) -> dict:
    """The vowel of a sign by the vowel of the next, the plain vowels with the others, without weights, every different
    word once, the sounds shuffled among all signs: p with five vowels, and with three (e as i, o as u)"""
    as_others = lambda s: (x[0] or "z", x[1]) if (x := m.sound(s)) else None
    signs = m.tally((), as_others, [(m.signs_of(w), True) for w in words])
    deals = m.deal(signs.vowel, 0 * signs.vowel, TIMES["tsirkas"], np.random.default_rng([SEED, 8]))
    p = lambda labels: round(share(np.concatenate([m.g(m.in_groups(signs.next, some, 5, True))
                                                   for some in np.array_split(labels, 50)])), 2)
    return {"five vowels": p(with_own(signs.vowel, deals)), "three vowels": p(m.AS_THREE[with_own(signs.vowel, deals)])}


def linear_b() -> dict:
    """Every different word once, as in habit(); and the same for a sign with j after a sign with i"""
    r761, out = m.r767().R761, {}
    at = lambda site: [r["word"] for r in r761.table(m.r767().ARCHIVES_TSV) if site in r["sites"].split(",")]
    for name, pool in {"Knossos": at("KN"), "Pylos": at("PY"), "names of Knossos, not surely Greek": r761.linear_b()[
            "names of Knossos, the others"]}.items():
        signs, _ = whole({w for w in pool if 2 <= len(w.split("-")) <= 8})
        kind = m.in_groups(signs.kind, signs.vowel[None, :], 5, False)[0].astype(int)           # the vowels by m.KINDS
        of = lambda column, *some: [int(kind[some, column].sum()), int(kind[some, :].sum())]
        out[name] = {"a, e, o": of(2, 0, 1, 3), "i, u": of(2, *HIGH), "j after i": of(0, 2)}
    return out


def in_youngers_text(words: list, pieces: list) -> dict:
    """The habit in what J. Younger's pages have beyond our words, by itself and together with our broken words; both
    answers with it, on the fifty signs that the run counted"""
    r774, r761, fifty = m.r774(), m.r767().R761, {*m.tally(words).names}
    there, account = r774.younger(r774.local(r774.YOUNGER_PAGES[0]).parent), {*map(r761.spelled, r761.ACCOUNT)}
    there = {tuple("qi" if s == "*21f" else s for s in w) for w in there if "-".join(w) not in account}
    new = beyond(sorted(there), words)
    either, name = beyond(pieces + new, words), "with the broken words, J. Younger's text"
    x = Q.count([*map(m.signs_of, words), *new], m.without(lambda s, _: s not in fifty))
    return {"habit": {"broken words, J. Younger's text": {**habit(whole(new)), "pieces": len(new)},
                      "broken words, either text": {**habit(whole(either)), "pieces": len(either)}},
            "vowels": {name: vowels(x[0])}, "e_and_i_o_and_u": {name: number(x)}}


# ------------------------------------------------------------------------------------------ 6. lists in known languages
def clearer(make, rng, sums: dict, lengths: dict) -> dict:
    """{state of the sounds: how many lists are as CLEARER says}"""
    out = {state: np.zeros(3, int) for state in (RIGHT, THIRD)}
    for _ in range(LISTS["clearer"]):
        right = m.tally(make())
        for state, signs in ((RIGHT, right), (THIRD, m.exchanged(right, 1 / 3, rng))):
            (_, v), (_, c), (two, _) = (shuffled(signs, q, TIMES["known"], rng, some) for q, some in (
                ("vowels", None), ("consonants", None), ("vowels", two_kinds(signs))))
            out[state] += [v > sums["vowels"], c >= sums["consonants"], two < m.NO]
    return {state: x.tolist() for state, x in out.items()}


def together(make, rng, sums: dict, lengths: dict) -> dict:
    """{state: in how many lists HOLD comes three times as in Linear A, and NOT_SEEN for the vowels counted as three}"""
    out, p = collections.Counter(), lambda x, q="vowels": shuffled(x, q, TIMES["known"], rng)[0]
    for _ in range(LISTS["together"]):
        words = make()
        other = Q.other_syllables(words, rng)
        for state, some, wrong in (("five vowels", words, 0), (f"five vowels, {TENTH}", words, .1),
                                   ("mere variants", m.merged(words, rng), 0), ("other syllables", other, 0),
                                   (f"other syllables, {TENTH}", other, .1)):
            signs, plain = Q.count(some)
            signs = m.exchanged(signs, wrong, rng) if wrong else signs
            out[state] += bool(p(signs) < m.YES and p(m.as_three(signs)) >= m.NO and p(signs, "consonants") < m.YES
                               and number((signs, plain), rng)["p"] < m.YES)
    return dict(out)


def by_neighbours(make, rng, sums: dict, lengths: dict) -> list:
    """N. Correll's way, made again from the published program: two signs of 12 places or more are alike if like signs
    stand before and after them and if they have like places in the word. How often has the sign most like another its
    vowel? p for each list, against vowels shuffled among eight similarly common signs"""
    out = []
    for _ in range(LISTS["by neighbours"]):
        every = m.tally((), lambda s: ("z", "a"), [(w, True) for w in make()])                            # every sign
        often = np.flatnonzero(every.often >= 12)
        sounds, near = [m.sound(every.names[i]) for i in often], every.next[np.ix_(often, often)]
        x = np.concatenate([near.T, near, every.place[often]], 1)
        x = np.sqrt(x / x.sum(1, keepdims=True))[with_consonant := [i for i, (c, _) in enumerate(sounds) if c]]
        most_like = (x @ x.T - 2 * np.eye(len(x))).argmax(1)
        vowel = np.array([m.VOWELS.index(sounds[i][1]) for i in with_consonant])
        eights = np.argsort(np.argsort(every.often[often[with_consonant]], kind="stable")) // 8
        deals = with_own(vowel, m.deal(vowel, eights, TIMES["known"], rng))
        out.append(share((deals == deals[:, most_like]).sum(1)))
    return out


def with_new_text(make, rng, sums: dict, lengths: dict) -> dict:
    """A HOLD of R781 from 0.001 to 0.01, and its p when pieces of other words are added, as long as Linear A's broken
    ones. "true": right vowels; "lucky": mere variants, any way that HOLDs taken for Linear B's own"""
    def after(words: list, others: list, lucky: bool) -> list:
        signs, plain = Q.count(words)
        ways = Q.exchanges(signs, rng, TIMES["ways"])
        x = Q.tables(signs, plain, ways)
        p = np.maximum(*(1 - np.searchsorted(np.sort(g := m.g(x[k])), g - 1e-9) / len(g) for k in (Q.ALL, Q.APART)))
        held = np.flatnonzero((p >= .001) & (p < m.YES))
        held = rng.permutation(held)[:3] if lucky else held[held == 0]
        if not len(held):
            return []
        want, out, there = {**lengths}, {}, set().union(*(runs(w, len(w)) for w in words))
        for w in (others[i] for i in rng.permutation(len(others))):                               # a piece of each word
            n = max([n for n in want if want[n] and n <= len(w)], default=len(w))
            i = int(rng.integers(len(w) - n + 1))
            if want.get(n) and w[i:i + n] not in there | {*out}:
                out[w[i:i + n]], want[n] = True, want[n] - 1
        more, plain = Q.count((), rows=m.shared(words) + [(w, True) for w in out])
        of = lambda way: np.array([dict(zip(signs.names, way)).get(s, v) for s, v in zip(more.names, more.vowel)])
        return [number((replace(more, vowel=of(ways[i])), plain), rng)["p"] for i in held]

    out = {"true": [], "lucky": []}
    for k in range(LISTS["with new text"]):
        words, more = make(), make() + make() + make()
        others = [w for w in dict.fromkeys(more) if w not in set(words)]
        out["true"] += after(words, others, False)
        if k % 5 == 0:
            both = m.merged(words + others, rng)
            out["lucky"] += after(both[:len(words)], both[len(words):], True)
    return out


def cut_in_two(make, rng, sums: dict, lengths: dict) -> list:
    """Lists cut in two by lot, as many words in the one part as at Haghia Triada: in how many do the places of the
    consonants come back (p below 0.01), with right sounds, with a third of the signs wrong, with all wrong?"""
    out = np.zeros(3, int)
    for _ in range(LISTS["cut in two"]):
        rng.shuffle(rows := m.shared(make()))
        for k, wrong in enumerate((0, 1 / 3, 1)):
            signs = m.exchanged(m.tally((), rows=rows), wrong, rng)
            out[k] += come_back(rows[:AT_HT], rows[AT_HT:], signs, TIMES["known"], rng)["place"] < m.YES
    return out.tolist()


def known_case(of: dict, seconds: float, *given) -> dict:
    """{part: {language: what it gives}}; goes on with the languages that are not there; each has random numbers of its
    own, so that it comes out the same whenever it is made"""
    begin, parts = time.time(), dict(zip(LISTS, (clearer, together, by_neighbours, with_new_text, cut_in_two)))
    jobs = [(part, language, pools) for part in parts for which, like in ((1, m.LIKE), (2, Q.LIKE_SECOND))
            for language, pools in m.lists(which).items() if part in OF_ALL or language in like]
    of = {} if all(language in of.get(part, {}) for part, language, _ in jobs) else of
    for part, language, pools in jobs:
        if language in of.setdefault(part, {}) or time.time() - begin > seconds:
            continue
        lot, turn = random.Random(f"{SEED} {part} {language}"), itertools.cycle(pools)
        rng = np.random.default_rng(lot.getrandbits(128))
        make = (lambda: m.draw(next(turn), lot)) if part in OF_ALL else Q.LikeLinearA(pools[0], rng)
        of[part][language] = parts[part](make, rng, *given)
        print(f"{time.time() - begin:4.0f} s  {part}, {language}", flush=True)
    print("languages left:", sum(language not in of[part] for part, language, _ in jobs))
    return of


def rates(of: dict, high: float) -> dict:
    """Of 100 lists, every language counted alike; HOLDs of R781 all together. `high`: Linear A's p with the pieces"""
    if not of or not all(of.values()):
        return {}
    of_100 = lambda part, state: 100 * np.mean([x[state] for x in of[part].values()], 0) / LISTS[part]
    new = {kind: [p >= high for x in of["with new text"].values() for p in x[kind]] for kind in ("true", "lucky")}
    return {**{state: dict(zip(CLEARER, of_100("clearer", state).round(1).tolist())) for state in (RIGHT, THIRD)},
            "the places of the consonants come back": dict(zip((RIGHT, THIRD, "all wrong"), np.round(
                100 * np.mean([*of["cut in two"].values()], 0) / LISTS["cut in two"], 1).tolist())),
            "all answers together": {state: round(float(of_100("together", state)), 1)
                                     for state in next(iter(of["together"].values()))},
            "right vowels seen by the neighbours": round(100 * float(np.mean(
                [p < m.NO for x in of["by neighbours"].values() for p in x])), 1),
            "HOLDs of R781 after new text": {f"{kind}{what}": y for kind, x in new.items() for what, y in (
                ("", len(x)), (", as high as Linear A's, of 100", round(100 * float(np.mean(x)), 1)))},
            "lists": {part: LISTS[part] * len(x) for part, x in of.items() if part != "with new text"}}


# ----------------------------------------------------------------------------------------------------------- the report
def build(kept: dict) -> dict:
    """Linear A's part made anew; the known lists, and what needs J. Younger's pages if they are missing, from `kept`"""
    corpus, run = (json.loads(path.read_text("utf-8")) for path in (m.CORPUS, m.OUT_JSON))
    found, pages = places(corpus), [*map(m.r774().local, m.r774().YOUNGER_PAGES)]
    words, at_ht = [*dict.fromkeys(w for _, w in found)], {w for name, w in found if corpus[name]["site"] == m.HT}
    pieces, elsewhere = broken_words(corpus, words), [w for w in words if w not in at_ht]
    some, there = cases(corpus, found, pieces), all(path.is_file() for path in pages)
    if not there and "younger" not in kept:
        raise SystemExit("R775: the first time it needs J. Younger's pages (LINA_R736_INPUTS); nothing was made.")
    return json.loads(json.dumps({
        "round": "r775 and r781", "post_hoc": True, "registered": {q: x["p"] for q, x in run["decides"].items()},
        "consonants": the_consonants(words, elsewhere, run),
        "habit": {"all words": habit(some["all words"]), m.HT: habit(Q.count([*at_ht])),
                  "outside Haghia Triada": habit(Q.count(elsewhere)),
                  "clear readings": habit(some["clear readings, all four left out"]),
                  "broken words": {**habit(whole(pieces)), "pieces": len(pieces)}},
        "six_places": [x[:2] for x in six_places(found)], "vowels": {what: vowels(x[0]) for what, x in some.items()},
        "e_and_i_o_and_u": {what: number(x) for what, x in some.items()}, "granted": if_granted(some["all words"][0]),
        "tsirkas": tsirkas(words), "linear_b": linear_b(),
        "younger": in_youngers_text(words, pieces) if there else kept["younger"],
        "lengths": collections.Counter(map(len, pieces)), "by_language": kept.get("by_language", {})}))


def results_lines(d: dict) -> list:
    """The report in words"""
    of, short = lambda x: "{} of {}".format(*x), lambda y: f"{y:.5f}".rstrip("0").rstrip(".")
    said = lambda x: "; ".join(f"{name}: {short(y)}" for name, y in x.items())
    line = lambda name, x: f"   {name}: {said(x) if isinstance(x, dict) else short(x)}"
    both, run = {key: d[key] | d["younger"][key] for key in ("habit", "vowels", "e_and_i_o_and_u")}, d["registered"]
    out = ["R775 AND R781, AFTER THE RUNS -- WHAT DO THE ANSWERS REST ON? (post hoc)", "",
           f"THE CONSONANTS, p (the run: {run['consonants']})", *itertools.starmap(line, d["consonants"].items()), "",
           "THE HABIT: how often a plain vowel follows the signs with a, e, o, and those with i, u, of all places",
           "before a sign of known sound; I or U alone after both; p; for Linear B how often j follows a sign with i"]
    for name, x in (both["habit"] | {f"Linear B, {site}": x for site, x in d["linear_b"].items()}).items():
        last = "{} and {}   p {:.4f}".format(*x["before I or U"], x["p"]) if "p" in x else of(x["j after i"])
        out.append(f"   {name:46} {of(x['a, e, o']):>12} {of(x['i, u']):>12}   {last}")
    out += ["", f"BOTH ANSWERS ON OTHER LISTS: p of R775's vowels (the run: {run['vowels']}); for R781 the number of",
            "Linear B's own way with all pairs, and without those seen before, of how many; its p"]
    for name, p in both["vowels"].items():
        x = both["e_and_i_o_and_u"][name]
        out.append("   {:46} {:.4f}   {:5,} {:5,} of {:,}   {:.4f}".format(name, p, *x["number"], x["of"], x["p"]))
    return out + ["   the six places: " + ", ".join(f"{name} {pair.upper()}" for name, pair in d["six_places"]), "",
                  "IF IT IS GRANTED", *itertools.starmap(line, d["granted"].items()), "",
                  f"C. TSIRKAS'S COUNT on our words, p: {said(d['tsirkas'])}", "",
                  "LISTS IN KNOWN LANGUAGES, of 100, every language counted alike",
                  *itertools.starmap(line, d["known_lists"].items())]


def main(argv: list) -> None:
    if argv[:1] not in ([], ["--known-case"]) or len(argv) > 2 or not all(x.isdigit() for x in argv[1:]):
        raise SystemExit(__doc__)
    d = json.loads(OUT_JSON.read_text("utf-8")) if OUT_JSON.is_file() else {}
    if argv and not d:
        raise SystemExit("R775: Linear A's part comes first (without an argument); nothing was made.")
    if argv:
        sums = {q: x["sum"] for q, x in json.loads(m.OUT_JSON.read_text("utf-8"))["decides"].items()}
        d["by_language"] = known_case(d["by_language"], *map(float, argv[1:] or ["inf"]), sums, {
            int(n): k for n, k in d["lengths"].items()})
    else:
        d = build(d)
    d["known_lists"] = rates(d["by_language"], d["e_and_i_o_and_u"]["with the broken words"]["p"])
    OUT_JSON.write_bytes(m.as_json(d).encode("utf-8"))
    OUT_RESULTS.write_bytes(("\n".join(results_lines(d)) + "\n").encode("utf-8"))
    print(OUT_RESULTS.read_text("utf-8"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
