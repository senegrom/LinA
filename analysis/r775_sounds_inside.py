"""
R775 (registered: docs/R775_SOUNDS_INSIDE_REGISTRATION.md): DO THE SOUNDS THAT LINEAR B GIVES THE SIGNS HOLD INSIDE
LINEAR A?
=======================================================================================================================

Why. Most signs of Linear A look like signs of Linear B and are given the sounds that they have there. If signs that
share a VOWEL in Linear B share something in Linear A too, they should behave alike in its words: stand before like
vowels, at like places of the word, before like kinds of signs. If the vowels say nothing, the groups are arbitrary, and
dealing the vowels anew among the signs of one consonant changes nothing. The same for the CONSONANTS, dealt anew among
the signs of one vowel. This is a repetition: at least five projects of 2026 have asked the same (the registration names
them and says what their results lead one to expect).

THE WORDS. A list of words, each a row of signs ("ka-ra-te" or ("ka", "ra", "te")). Every different word counts once.
Of words of three signs or more that differ in the last sign alone, what they share counts once, and their last signs do
not count. (No rule for the words may use the values that are tested; "the first in the alphabet" would.)

THE SIGNS. A sign counts and is dealt if Linear B gives it a consonant and a vowel. A special sign is a sign of its own
with the consonant and the vowel of the plain one (RA2: r, a). The plain vowels are a kind of their own: they are never
dealt, but a sign may stand before them. A sign without a known sound counts for nothing.

THE COUNT. n(s): how many places of the sign s count; its weight d(s) = 1 / (1 + n(s) / 100) for the vowels and
1 / (1 + n(s) / 50) for the consonants, so that a common sign does not drown the others. x(s): its vowel for the one
question, its consonant for the other.
  next    two neighbouring signs s, t, both with a consonant, add d(s) d(t) to the cell (x(s), x(t)); for the
          consonants only if the two are different (that neighbours avoid one consonant was known before)
  place   every place of s adds d(s) to the cell (x(s), place): first, inner or last; for the vowels the last place does
          not count (that signs read with e like it was known before)
  kind    (vowels alone) s before a sign with a known sound adds d(s) to the cell (x(s), kind of that sign); kinds: the
          signs with j, those with w, a plain vowel, any other
For each table G = 2 sum O ln(O / E), O a cell, E its row's sum times its column's sum over the sum of all. Where the
pairs of one consonant are left out, E = a(row) b(column) for two different consonants and 0 for one, with a and b
fitted until rows and columns have their sums (12 rounds).

THE DEAL. The vowels are dealt anew among the signs of each consonant (the consonants among the signs of each vowel),
9,999 times, and G is counted for every deal. Each table's 10,000 values (the true one among them) are brought to mean 0
and spread 1 and added up over the tables. p: the share of the 10,000 sums that are as large as the true one or larger.

THE LABEL of each question: HOLD if p < 0.01, NOT_SEEN if p >= 0.05, else OPEN. With a HOLD the texts also say whether
it stands if a sound is dealt among similarly common signs alone (p < 0.01 there too).

BESIDE IT, without a label: the vowels counted as three (e as i, o as u), parts of the list, other ways to count, each
sound left out once, and a list of single signs for later work.

THE KNOWN CASES. Lists as long as Linear A's, of Linear B and of known languages in the spelling of Linear B, with
right values, with a part of the values exchanged, with values that say nothing, and spoiled in other ways: how often
does each label come? Of Linear A they use its sizes alone: how many words of each length, how often each sign occurs in
all.

THE BAN. Before the registered run nobody makes this count, or a part of it, on Linear A. The program refuses it.

Usage: r775_sounds_inside.py --registered             the one run on Linear A: checks the hashes of the registration,
                                                      counts, writes the report; only once, under a minute
       r775_sounds_inside.py --selftest               cases with a known answer, and a whole run on Linear B in the form
                                                      of Linear A's records (some seconds)
       r775_sounds_inside.py --known-case [part ..]   all parts of the known cases, or those named (two hours in all)
Needs numpy. The known cases also need local files that are not in the repository (LINA_R770_LISTS, LINA_R775_SOUNDS,
LINA_R774_DECLARATION, LINA_LINEARB_JS), the run J. Younger's two pages (LINA_R736_INPUTS); reports/r775/README.md says
what they are. Without them the program says what is missing and counts nothing.
"""
from __future__ import annotations

import collections
import datetime
import functools
import hashlib
import importlib.util
import itertools
import json
import os
import random
import re
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r775"
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
REGISTRATION = ROOT / "docs" / "R775_SOUNDS_INSIDE_REGISTRATION.md"
LANGUAGES_TSV, KNOWN_JSON = FOLDER / "languages.tsv", FOLDER / "known_cases.json"
OUT_JSON, OUT_RESULTS = FOLDER / "sounds_inside.json", ROOT / "analysis" / "r775_sounds_inside_results.txt"
BAN = ("R775: nothing was counted. The words of Linear A are read by the one registered run alone (--registered), "
       "after docs/R775_SOUNDS_INSIDE_REGISTRATION.md has been published. Trials (--selftest, --known-case) take known "
       "languages or made-up words.")
NOT_BEFORE = "2026-12-30 08:00"                                                      # UTC, as the registration promises

CONSONANTS, VOWELS = "djkmnpqrstwz", "aeiou"
SOUND = re.compile(r"([djkmnpqrstwz]?)([aeiou])[234]?")
OTHER_SIGNS = {"ai": "a", "au": "a", "nwa": "na", "nwo": "no", "two": "to", "twe": "te", "dwe": "de", "dwo": "do",
               "pte": "pe"}                                                                       # as in R761 and R767
PLACES = ("first", "inner", "last")
KINDS = ("j", "w", "a plain vowel", "another consonant")
QUESTIONS = {"vowels": ("next", "place", "kind"), "consonants": ("next", "place")}
DAMP = {"vowels": 100, "consonants": 50}
DEALS, SEED, AT_ONCE = 9_999, 775, 500
LABELS = HOLD, OPEN, NOT_SEEN = "HOLD", "OPEN", "NOT_SEEN"
YES, NO = 0.01, 0.05                                                                         # the lines of the label


# ------------------------------------------------------------------------------------------------ words, signs, tables
@functools.lru_cache(None)
def sound(sign: str):
    """(consonant, vowel) that Linear B gives a sign, '' for a plain vowel's consonant; None without a known sound"""
    m = SOUND.fullmatch(OTHER_SIGNS.get(sign, sign))
    return (m[1], m[2]) if m else None


def signs_of(word) -> tuple:
    return tuple(word.split("-")) if isinstance(word, str) else tuple(word)


def front(word: tuple) -> tuple:
    """What words that differ in the last sign alone share; a word of two signs stands for itself, and is not the front
    of a longer one"""
    return len(word) > 2, word[:-1] if len(word) > 2 else word


def shared(words) -> list:
    """[(signs of a word, whether its last sign counts)]: every different word of two signs or more once, of those that
    differ in the last sign alone what they share"""
    fronts = {}
    for w in dict.fromkeys(map(signs_of, words)):
        if len(w) > 1:
            fronts.setdefault(front(w), []).append(w)
    return [(some[0], len(some) == 1) for some in fronts.values()]


@dataclass
class Signs:
    """The signs with a consonant in a list of words, and in what company they stand"""
    names: list
    consonant: np.ndarray                                                                       # place in CONSONANTS
    vowel: np.ndarray                                                                               # place in VOWELS
    next: np.ndarray                                                         # sign by next sign, both with a consonant
    place: np.ndarray                                                                                # sign by PLACES
    plain: np.ndarray                                                          # how often before a plain vowel

    @property
    def often(self) -> np.ndarray:
        return self.place.sum(1)

    @property
    def kind(self) -> np.ndarray:
        """Sign by KINDS, by the consonants that the next signs have here"""
        j, w = (self.next[:, self.consonant == CONSONANTS.index(c)].sum(1) for c in "jw")
        return np.stack([j, w, self.plain, self.next.sum(1) - j - w], 1)


def tally(words, value=sound, rows: list | None = None) -> Signs:
    """Counts a list of words. `value` gives (consonant, vowel) of a sign, or None; `rows`: as shared() gives them"""
    has, places, pairs, plain = {}, collections.Counter(), collections.Counter(), collections.Counter()
    for word, last_counts in shared(words) if rows is None else rows:
        some = word if last_counts else word[:-1]
        x = [value(s) for s in some] + [None]
        for i, s in enumerate(some):
            if not x[i] or not x[i][0]:
                continue
            has[s] = x[i]
            places[s, 0 if i == 0 else 2 if i == len(word) - 1 else 1] += 1
            if x[i + 1] and x[i + 1][0]:
                pairs[s, some[i + 1]] += 1
            elif x[i + 1]:
                plain[s] += 1
    names = sorted(has)
    table = lambda counts, columns: np.array([[counts[s, k] for k in columns] for s in names], float)
    return Signs(names, np.array([CONSONANTS.index(has[s][0]) for s in names]),
                 np.array([VOWELS.index(has[s][1]) for s in names]), table(pairs, names), table(places, range(3)),
                 np.array([plain[s] for s in names], float))


# ----------------------------------------------------------------------------------------------- the count and the deal
def xlogx(x: np.ndarray) -> np.ndarray:
    return x * np.log(np.where(x > 0, x, 1.0))


def g(tables: np.ndarray) -> np.ndarray:
    """2 sum O ln(O / E) of a stack of tables"""
    return 2 * (xlogx(tables).sum((-1, -2)) - xlogx(tables.sum(-1)).sum(-1) - xlogx(tables.sum(-2)).sum(-1)
                + xlogx(tables.sum((-1, -2))))


def g_apart(tables: np.ndarray, rounds: int = 12) -> np.ndarray:
    """The same without the diagonal: neither the pairs of one group nor their expected values count"""
    apart = 1.0 - np.eye(tables.shape[-1])
    o = tables * apart
    rows, columns, over = o.sum(-1), o.sum(-2), lambda x, y: x / np.maximum(y, 1e-12)
    b = columns
    for _ in range(rounds):
        a = over(rows, (apart * b[..., None, :]).sum(-1))
        b = over(columns, (apart * a[..., :, None]).sum(-2))
    expected = a[..., :, None] * b[..., None, :]
    return 2 * (xlogx(o) - o * np.log(np.where(o > 0, np.maximum(expected, 1e-300), 1.0))).sum((-1, -2))


def in_groups(table: np.ndarray, labels: np.ndarray, groups: int, both: bool) -> np.ndarray:
    """A table sign by something as tables group by something, one for each row of `labels`; both: the columns are signs
    too and are put together in the same way"""
    member = (labels[..., None] == np.arange(groups)).astype(float)
    out = np.swapaxes(member, -1, -2) @ table
    return out @ member if both else out


def damped(signs: Signs, damp: float | None) -> dict:
    """The three tables with every sign's counts divided by 1 + n / damp (as they are if damp is None)"""
    d = np.ones(len(signs.names)) if damp is None else 1 / (1 + signs.often / damp)
    return {"next": signs.next * d[:, None] * d[None, :], "place": signs.place * d[:, None],
            "kind": signs.kind * d[:, None]}


def values(tables: dict, labels: np.ndarray, question: str, everything: bool = False) -> np.ndarray:
    """G of each table of the question, for each row of `labels`. everything: with what was known before, too"""
    vowels, out = question == "vowels", []
    for t in QUESTIONS[question]:
        table = tables[t][:, :2] if t == "place" and vowels and not everything else tables[t]
        x = in_groups(table, labels, len(VOWELS if vowels else CONSONANTS), t == "next")
        out.append(g_apart(x) if t == "next" and not vowels and not everything else g(x))
    return np.stack(out, -1)


def deal(labels: np.ndarray, within: np.ndarray, times: int, rng: np.random.Generator) -> np.ndarray:
    """`times` rows of labels, dealt anew among the signs that have the same value in `within`"""
    out = np.repeat(labels[None, :], times, 0)
    for one in np.unique(within):
        some = np.flatnonzero(within == one)
        if len(some) > 1:
            out[:, some] = labels[some][np.argsort(rng.random((times, len(some))), 1)]
    return out


def halves(signs: Signs, within: np.ndarray) -> np.ndarray:
    """Groups for a stricter deal: of every group of `within` the commoner half of the signs, and the rarer half"""
    out = 2 * within
    for one in np.unique(within):
        some = np.flatnonzero(within == one)
        out[some[np.argsort(-signs.often[some], kind="stable")][(len(some) + 1) // 2:]] += 1
    return out


AS_THREE = np.array([0, 2, 2, 4, 4])                                                       # e counted as i, and o as u


def as_three(signs: Signs) -> Signs:
    """The same signs, their vowels counted as three"""
    return replace(signs, vowel=AS_THREE[signs.vowel])


def label(p: float) -> str:
    return HOLD if p < YES else NOT_SEEN if p >= NO else OPEN


def test(signs: Signs, question: str, deals: int = DEALS, seed=SEED, damp: dict | None = DAMP,
         everything: bool = False, strict: bool = False) -> dict:
    """The count for one question. `everything`: with what was known before, too; `strict`: dealt among signs of like
    frequency alone; `seed`: a number, or a generator, used as it is"""
    rng = seed if isinstance(seed, np.random.Generator) else np.random.default_rng([seed, [*QUESTIONS].index(question)])
    own, within = (signs.vowel, signs.consonant) if question == "vowels" else (signs.consonant, signs.vowel)
    within = halves(signs, within) if strict else within
    tables, left = damped(signs, damp[question] if damp else None), deals
    found = [values(tables, own[None, :], question, everything)]
    while left:
        found.append(values(tables, deal(own, within, min(left, AT_ONCE), rng), question, everything))
        left -= min(left, AT_ONCE)
    x = np.concatenate(found)
    z = (x - x.mean(0)) / np.where(x.std(0) > 1e-12, x.std(0), 1.0)
    share = lambda column: float((column >= column[0] - 1e-9).mean())
    sums = z.sum(1)
    return {"p": share(sums), "label": label(share(sums)), "sum": float(sums[0]), "signs": len(signs.names),
            "tables": {t: {"G": float(x[0, i]), "by_chance": float(x[:, i].mean()), "z": float(z[0, i]),
                           "p": share(z[:, i])} for i, t in enumerate(QUESTIONS[question])}}


def counted(signs: Signs, question: str) -> dict:
    """The tables as they are counted, without weights, group by something, for a reader: {table: [[times]]}"""
    labels = signs.vowel if question == "vowels" else signs.consonant
    return {t: in_groups(getattr(signs, t), labels[None, :], len(VOWELS if question == "vowels" else CONSONANTS),
                         t == "next")[0].astype(int).tolist() for t in QUESTIONS[question]}


def fits(signs: Signs, question: str, prior: float = 5.0) -> list:
    """A list for later work, no claim. For each sign the groups in the order in which their OTHER signs foretell what
    the sign does (the next sign, the one before, place, kind), the best first: [(sign, its own group, its place in that
    order, the order)]"""
    labels, letters = (signs.vowel, VOWELS) if question == "vowels" else (signs.consonant, CONSONANTS)
    d, member = 1 / (1 + signs.often / DAMP[question]), (labels[:, None] == np.arange(len(letters))).astype(float)
    parts = [signs.next @ (member * d[:, None]), signs.next.T @ (member * d[:, None])]
    parts += [signs.place[:, :2], signs.kind] if question == "vowels" else [signs.place]
    points, there = np.zeros((len(labels), len(letters))), member.sum(0)
    for part in parts:
        part = part * d[:, None]
        by_all, group = part.sum(0) / part.sum(), member.T @ part
        for i in range(len(labels)):
            others = group - member[i][:, None] * part[i]
            foretold = (others + prior * by_all) / (others.sum(1, keepdims=True) + prior)
            points[i] += (part[i] * np.log(np.where(by_all > 0, foretold / np.where(by_all > 0, by_all, 1), 1))).sum(1)
    out = []
    for i, s in enumerate(signs.names):
        order = sorted((k for k in range(len(letters)) if there[k] > member[i, k]), key=lambda k: -points[i, k])
        out.append((s, letters[labels[i]], order.index(labels[i]) + 1 if labels[i] in order else None,
                    "".join(letters[k] for k in order)))
    return out


# ------------------------------------------------------------------------------------------------ the words of Linear A
HT = "Haghia Triada"
OFFICE = ("Tablet", "3-sided bar", "4-sided bar", "Lames (short thin tablet)", "Nodule", "Roundel", "Sealing", "Label")
NOT_AGREED = ("ju", "zu", "pa3")                             # signs whose sound in Linear B itself is a proposal


def words_of(corpus: dict, aside: dict | None = None, kinds=None, registered: bool = False) -> dict:
    """{word: the sites where it stands whole}, texts of every kind, by the rules of R761 and R767. `aside`: {record:
    places of tokens left out}; `kinds`: of objects. The registered run alone reads a corpus as large as Linear A's"""
    if len(corpus) > 1000 and not registered:
        raise SystemExit(BAN)
    r761 = r767().R761
    texts = {k: {**rec, "support": r761.TABLETS[0]} for k, rec in corpus.items()
             if not kinds or rec["support"] in kinds}
    return {w: at for w, at in r761.account_words(texts, aside).items() if w.count("-") < r767().LONGEST}


def without(rule):
    """sound(), but None for the signs with a consonant of a rule"""
    return lambda s: None if (x := sound(s)) is None or x[0] and rule(s, x) else x


def without_exchanges(words) -> list:
    """As shared(), but for a sign in any place: where words of three signs or more differ in one sign alone, the signs
    in which they differ do not count, and what is left counts once if it is alike"""
    words = [w for w in dict.fromkeys(map(signs_of, words)) if len(w) > 1]
    n = collections.Counter((i, w[:i], w[i + 1:]) for w in words if len(w) > 2 for i in range(len(w)))
    left = (tuple("?" if len(w) > 2 and n[i, w[:i], w[i + 1:]] > 1 else s for i, s in enumerate(w)) for w in words)
    return [(w, True) for w in dict.fromkeys(left)]


SIMILAR = "shuffled among similarly common signs"
COUNTED_AS_THREE = "the vowels counted as three (e as i, o as u)"


def count(corpus: dict, doubtful: dict, missing=(), younger=(), deals: int = DEALS, registered: bool = False) -> dict:
    """All that the run finds. `doubtful`: the marked tokens of R758; `missing`: words that Younger marks too (R767);
    `younger`: Younger's list"""
    read = functools.partial(words_of, corpus, registered=registered)
    at = read()
    words, size = [*at], collections.Counter(min(6, len(w)) for w, _ in shared(at))
    if registered and size != LENGTHS:
        raise SystemExit(f"R775: not the words of the registration (by length {dict(size)}); nothing was counted.")
    signs = tally(words)

    def p(some, value=sound, rows=None, **how) -> dict:
        x = tally(some, value, rows)
        return {"words": len(rows or shared(some)), "signs": len(x.names),
                **{q: test(x, q, deals, **how)["p"] for q in QUESTIONS}}

    clear = [w for w in read(doubtful) if w not in missing]
    plain = ["-".join("".join(sound(s)) if sound(s) else s for s in w.split("-")) for w in words]
    beside = {SIMILAR: p(words, strict=True),
              COUNTED_AS_THREE: {"words": len(shared(words)), "signs": len(signs.names),
                                 "vowels": test(as_three(signs), "vowels", deals)["p"]},
              HT: p([w for w in words if HT in at[w]]),
              "found only elsewhere": p([w for w in words if HT not in at[w]]),
              "tablets and sealings": p(read(kinds=OFFICE)), "without doubtful readings": p(clear),
              "with the last place and pairs of one consonant": p(words, everything=True),
              "without weights": p(words, damp=None), "special signs written as the plain ones": p(plain),
              "without special signs": p(words, without(lambda s, x: s != "".join(x))),
              "without JU, ZU and PA3": p(words, without(lambda s, x: s in NOT_AGREED)),
              "without the signs in which two words differ": p((), rows=without_exchanges(words))}
    if younger:
        beside["J. Younger's list, pieces of words too"] = p(younger)
    for letters, k in ((VOWELS, 1), (CONSONANTS, 0)):
        for one in letters:
            beside[f"without the signs with {one}"] = p(words, without(lambda s, x, one=one, k=k: x[k] == one))
    return {"words": len(shared(words)), "different_words": len(words), "signs": len(signs.names),
            "places": int(signs.often.sum()), "decides": {q: test(signs, q, deals) for q in QUESTIONS},
            "beside_it": beside, "tables": {q: counted(signs, q) for q in QUESTIONS},
            "single_signs": {q: fits(signs, q) for q in QUESTIONS}}


# ------------------------------------------------------------------------------------------------- what will be written
# The program fills the curly brackets: p from the run, how often an answer comes from the known cases. The labels
# choose the parts; a HOLD that does not stand among similarly common signs has parts of its own
ONLY = "HOLD, though not among similarly common signs"
QUESTION = ("Do signs that share a consonant, or a vowel, in Linear B behave alike in Linear A's words (what follows, "
            "where they stand)? Shuffled consonants do as well as Linear B's in {c} of 10,000 trials, shuffled vowels "
            "in {v}.")
SAID = {
    ("consonants", HOLD): "Signs that share a consonant do, as others found, also among similarly common signs;",
    ("consonants", ONLY): "Signs that share a consonant do, though not among similarly common signs;",
    ("consonants", OPEN): "For a shared consonant it stays open, though others found it;",
    ("consonants", NOT_SEEN): "For a shared consonant it is not seen, though others found it;",
    ("vowels", HOLD): "signs that share a vowel do, also among similarly common signs; most others did not find this.",
    ("vowels", ONLY): "signs that share a vowel do, though not among similarly common signs; most others did not find "
                      "this.",
    ("vowels", OPEN): "for a shared vowel it stays open.",
    ("vowels", NOT_SEEN): "for a shared vowel it is not seen, as most others found."}
LINES = "(Open: 100 to 499.)"                                                             # if one of the labels is OPEN
WORTH = "Of 100 lists in known languages, {right} {give} this answer if all sounds are right, {second}, {last}."
WITH_THREE, A_THIRD = "{x} with three vowels and a tenth wrong", "{x} if a third are wrong"
ALONE_RIGHT, NONE_RIGHT = "{x} if only the {what} are right", "{x} if no sound is right"
MAY_BE = {                                                                                  # for what is NOT_SEEN
    "vowels": "Some vowels may be wrong, or the language has fewer, or no such habits, or its spelling hides them.",
    "consonants": "Some consonants may be wrong, or the language lacks such habits, or its spelling hides them.",
    "both": "Some sounds may be wrong, or the language has fewer vowels, or no such habits, or its spelling hides "
            "them."}
SIMPLEST = "A shared sound is the simplest reason."                                                       # both HOLD
NO_PROOF = "No single sign is proven."                                                                    # with a HOLD
BEHAVE = "in Linear B behave alike in Linear A"
OTHERS = f"Others found that signs sharing a consonant {BEHAVE};"
SHOW = "of 100 lists in known languages show it"
SHORT = {
    ("consonants", HOLD): f"Signs that share a consonant {BEHAVE} (p = {{c}}), as others found.",
    ("consonants", ONLY): f"Signs that share a consonant {BEHAVE} (p = {{c}}), though not among similarly common "
                          "signs.",
    ("consonants", OPEN): f"{OTHERS} here it stays open (p = {{c}}).",
    ("consonants", NOT_SEEN): f"{OTHERS} we did not (p = {{c}}), though {{rc}} {SHOW}.",
    ("vowels", HOLD): "Signs that share a vowel do (p = {v}; R775).",
    ("vowels", ONLY): "Signs that share a vowel do (p = {v}; R775), though not among similarly common signs.",
    ("vowels", OPEN): "For a shared vowel it stays open (p = {v}; R775).",
    ("vowels", NOT_SEEN): f"A shared vowel does not show (p = {{v}}); {{rv}} {SHOW}, {{few}} with three vowels, one "
                          "sound in ten wrong (R775)."}
# the vowels NOT_SEEN, where the consonants have a longer text; and both NOT_SEEN
SHORTER = f"A shared vowel does not show (p = {{v}}); {{rv}} {SHOW}, fewer with three vowels (R775)."
NEITHER = f"{OTHERS} we did not (p = {{c}}), nor for a shared vowel (p = {{v}}); {{rc}} and {{rv}} {SHOW} (R775)."
BOTH = "That proves no single sign."                                                                      # both HOLD
RIGHT, FREQUENCY = "all values right", "values by frequency alone"
ALONE = {q: f"{q} right, {other} dealt anew" for q, other in (("consonants", "vowels"), ("vowels", "consonants"))}
SECOND, THREE, THREE_TENTH = "second set", "three vowels", "three vowels, a tenth wrong"


def chance(p: float) -> str:
    """p with so many decimals that it stands on its own side of the lines"""
    k = 4 if p < 0.01 else 3 if p < 0.1 else 2
    while label(round(p, k)) != label(p):
        k += 1
    return f"{p:.{k}f}"


def of_100(x: float) -> str:
    return "none" if not x else "fewer than 1" if x < 1 else str(int(x + 0.5))


def of_all(known: dict, state: str, like: bool = False) -> np.ndarray:
    """Of 100 known lists with values in this state, how many give each outcome (vowels, consonants), every language of
    both sets counted alike; `like`: of the lists like Linear A"""
    one = known["three" if state in (THREE, THREE_TENTH) else "values"]
    if like:
        return np.array(one[f"{LIKE_A}: {state}"]["both"])
    two = known["three"][f"{SECOND}: {state}"] if state in (THREE, THREE_TENTH) else known["second"][state]
    some = [one[f"{AS_THEY_ARE}: {state}"], two]
    return sum(x["languages"] * np.array(x["both"]) for x in some) / sum(x["languages"] for x in some)


def outcome(d: dict, known: dict) -> tuple:
    """(the two labels, consonants first; the parts of the texts that go with them; a function that says how many of 100
    known lists with values in a state give these two labels)"""
    labels = tuple(label(d["decides"][q]["p"]) for q in ("consonants", "vowels"))
    parts = tuple((q, ONLY if x == HOLD and d["beside_it"][SIMILAR][q] >= YES else x)
                  for q, x in zip(("consonants", "vowels"), labels))
    c, v = (LABELS.index(x) for x in labels)
    return labels, parts, lambda state: of_100(float(of_all(known, state)[v, c]))


def for_the_record(d: dict, known: dict) -> str:
    (c, v), parts, share = outcome(d, known)
    better = "consonants" if LABELS.index(c) < LABELS.index(v) else "vowels" if c != v else ""
    second = WITH_THREE.format(x=share(THREE_TENTH)) if c == HOLD != v else A_THIRD.format(x=share("a third wrong"))
    last = ALONE_RIGHT.format(x=share(ALONE[better]), what=better) if better else NONE_RIGHT.format(
        x=share("all wrong"))
    out = [QUESTION.format(**{q[0]: f"{round(d['decides'][q]['p'] * 10_000):,}" for q in QUESTIONS}),
           *(SAID[part] for part in parts), *[LINES] * (OPEN in (c, v)),
           WORTH.format(right=share(RIGHT), give="gives" if share(RIGHT) == "1" else "give", second=second, last=last)]
    if NOT_SEEN in (c, v):
        out.append(MAY_BE["both" if c == v else "vowels" if v == NOT_SEEN else "consonants"])
    return " ".join(out + [SIMPLEST] * (c == v == HOLD) + [NO_PROOF] * (HOLD in (c, v)))


def in_the_paper(d: dict, known: dict) -> str:
    (c, v), parts, _ = outcome(d, known)
    right, few = of_all(known, RIGHT), of_all(known, THREE_TENTH)
    text = " ".join(SHORT[part] for part in parts)
    if v == NOT_SEEN and parts[0][1] != HOLD:
        text = NEITHER if c == NOT_SEEN else f"{SHORT[parts[0]]} {SHORTER}"
    return (text + f" {BOTH}" * (c == v == HOLD)).format(
        **{q[0]: chance(d["decides"][q]["p"]) for q in QUESTIONS}, rc=of_100(right.sum(0)[0]),
        rv=of_100(right.sum(1)[0]), few=of_100(few.sum(1)[0]))


def in_words(state: str) -> str:
    """A state of the values as the texts and tables call it"""
    return state.replace(" of the signs", "").replace("values", "sounds").replace("dealt anew", "shuffled")


def length(text: str) -> int:
    """Words, a sign like '=' not counted"""
    return sum(any(x.isalnum() for x in word) for word in text.split())


# known lists counted as in a side count, or as long: its row in the part `sizes`
KNOWN_ROW = {**{part: f"as long as '{part}'" for part in (
    HT, "found only elsewhere", "tablets and sealings", "without doubtful readings")},
             SIMILAR: "dealt among signs of like frequency"}


def results_lines(d: dict, known: dict) -> list:
    """The report in words"""
    (c, v), parts, _ = outcome(d, known)
    out = [TITLE, "", f"Counted from {d['begin']} to {d['end']} UTC.",
           f"{d['words']} words that count (of {d['different_words']} different ones those that differ in the last "
           "sign alone are one),",
           f"{d['signs']} signs with a consonant and a vowel, {d['places']:,} places of theirs", "",
           "THE COUNT THAT DECIDES"]
    for q in ("consonants", "vowels"):
        x, strict = d["decides"][q], d["beside_it"][SIMILAR][q]
        stands = "" if x["label"] != HOLD else ": it stands there too" if strict < YES else ": it does not stand there"
        out += [f"   {q}: {x['label']}, p {chance(x['p'])}; {SIMILAR} p {chance(strict)}{stands}"]
        out += [f"      {t:6} G {y['G']:6.1f}, by chance {y['by_chance']:6.1f}, z {y['z']:5.2f}, p alone {y['p']:.4f}"
                for t, y in x["tables"].items()]
    out += ["", "BESIDE IT, without weight and without a label: words, signs; p of the consonants, p of the vowels; of",
            "100 known lists as long, or counted so, with right sounds, how many HOLD for the one and for the other"]
    for k, x in d["beside_it"].items():
        if not k.startswith("without the signs with "):
            of = known["sizes"].get(f"{KNOWN_ROW.get(k, k)}: {RIGHT}")
            rates = "".join(f" {of[q][HOLD][0]:4.0f}" for q in ("consonants", "vowels")) if of else ""
            p = "  ".join(f"{x[q]:.4f}" if q in x else "      " for q in ("consonants", "vowels"))
            out.append(f"   {k:50} {x['words']:4} {x['signs']:3}  {p} {rates}".rstrip())
    out += ["   The vowels counted as three in known lists: how many of 100 HOLD, and how many do so that are NOT_SEEN",
            "   with five"]
    for state in (RIGHT, THREE, THREE_TENTH, "a third wrong", ALONE["consonants"]):
        x = in_both_sets(known, f"{state}; vowels {' | '.join(FIVE_OR_THREE)}")
        out.append(f"      {in_words(state):45} {x[:, 0].sum():5.1f} {x[2, 0]:5.1f}")
    out += ["", "WITHOUT THE SIGNS WITH ONE SOUND: words, signs; p of the consonants, p of the vowels; of 100 known",
            "lists with right sounds and a HOLD of this kind, how many lose it so, and how many are NOT_SEEN then"]
    for q, letters in (("vowels", VOWELS), ("consonants", CONSONANTS)):
        for one in letters:
            x, of = d["beside_it"][f"without the signs with {one}"], lost(known, q, one)
            out.append(f"   {q[:-1]:9} {one} {x['words']:4} {x['signs']:3}  {x['consonants']:.4f}  {x['vowels']:.4f}  "
                       f"{of[0]:4.0f} {of[1]:4.0f}")
    out += ["", f"HOW OFTEN THIS ANSWER ({c}, {v}) COMES IN KNOWN LISTS, of 100: every language of both sets counted",
            "alike; lists like Linear A"]
    i, j = LABELS.index(v), LABELS.index(c)
    out += [f"   {in_words(state):48} {of_all(known, state)[i, j]:5.1f} {of_all(known, state, True)[i, j]:5.1f}"
            for state in (*STATES, THREE, THREE_TENTH)]
    out += ["", "THE TABLES AS COUNTED, without weights (rows: the sign; all that is counted, the last place too)"]
    for q, letters in (("vowels", VOWELS), ("consonants", CONSONANTS)):
        for t, table in d["tables"][q].items():
            head = letters if t == "next" else PLACES if t == "place" else KINDS
            out += [f"   {q}, {t}: " + ", ".join(head)]
            out += [f"      {x} " + "".join(f"{k:5}" for k in row) for x, row in zip(letters, table)]
    own, own_c = (known["signs"][f"{RIGHT}, {q}"] for q in QUESTIONS)
    out += ["", "SINGLE SIGNS, a list for later work, no claim: the groups in the order in which their other signs",
            "foretell what the sign does, the best first. In known languages with right sounds the vowel of a sign",
            f"itself comes first for {own['best']:.0f} of 100 signs, by luck for {own['best by luck']:.0f}; its "
            f"consonant for {own_c['best']:.0f}, by luck for {own_c['best by luck']:.0f}"]
    by = {q: {x[0]: x for x in d["single_signs"][q]} for q in QUESTIONS}
    out += [f"   {s.upper():4} vowels {by['vowels'][s][3]:5} (own {by['vowels'][s][2] or '-'})   consonants "
            f"{by['consonants'][s][3]:12} (own {by['consonants'][s][2] or '-'})" for s in by["vowels"]]
    return out + ["", "FOR THE RECORD", d["for_the_record"], "", "IN THE PAPER", d["in_the_paper"]]


def in_both_sets(known: dict, row: str) -> np.ndarray:
    """The nine cells of a row of the part `three`, every language of both sets counted alike"""
    some = [known["three"][f"{kind}: {row}"] for kind in (AS_THEY_ARE, SECOND)]
    return sum(x["languages"] * np.array(x["both"]) for x in some) / sum(x["languages"] for x in some)


def lost(known: dict, question: str, without: str) -> tuple:
    """Of 100 known lists with right values and a HOLD, how many lose it without the signs with this sound, and how
    many are NOT_SEEN then; every language of both sets counted alike"""
    some = [known["without"][f"{kind}, {question}: without {without}"] for kind in (AS_THEY_ARE, SECOND)]
    of = lambda key: sum(x["languages"] * x[key] for x in some) / sum(x["languages"] for x in some)
    return of("HOLD lost"), of(NOT_SEEN)


# ------------------------------------------------------------------------------------- the known cases: lists of words
# Linear A by sizes alone: its words by their length, of those that differ in the last sign alone one (six signs or more
# as six); and how often each sound occurs in them, special signs with the plain ones
LENGTHS = {2: 153, 3: 208, 4: 113, 5: 46, 6: 21}
OFTEN = dict(zip(
    "a na ta ja i da ti ka ma ra sa si te ku ki re ri di ru mi se pa ni tu du u nu su qe pi ne qa ro za ju de wa zu e "
    "me qi wi ke to je ko o pu mu po".split(),
    (81, 69, 74, 65, 64, 61, 61, 54, 54, 63, 50, 49, 49, 48, 46, 46, 40, 39, 39, 37, 36, 48, 33, 33, 32, 29, 26, 24, 23,
     22, 21, 21, 19, 18, 17, 16, 16, 16, 13, 13, 10, 10, 9, 9, 8, 8, 8, 11, 6, 4)))
# the special signs among them, and how often each sign without a known sound occurs, the commonest first
SPECIAL = {"pa3": 13, "ra2": 12, "ta2": 7, "pu2": 4, "au": 2, "nwa": 1}
UNKNOWN = (10, 8, 5, 5, *[4] * 4, *[3] * 7, *[2] * 5, *[1] * 25)
SIGNS = {s: n - sum(k for x, k in SPECIAL.items() if "".join(sound(x)) == s) for s, n in OFTEN.items()} | SPECIAL | {
    f"*{i}": n for i, n in enumerate(UNKNOWN, 1)}
LINEAR_B = "Linear B"
# lists from which words can be drawn with Linear A's frequencies
LIKE = ("Albanian", "Azerbaijani", "Chichewa", "Finnish", "Georgian", "Hungarian", "Irish", "Kinyarwanda", "Lithuanian",
        "Luganda", "Swahili", "Turkish")
KNOWN_DEALS = 999


def _load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r767 = functools.lru_cache(None)(lambda: _load("r775_r767", "analysis/r767_two_consonants.py"))
r774 = functools.lru_cache(None)(lambda: _load("r775_r774", "analysis/r774_phaistos_disk.py"))


def local(variable: str, name: str = "") -> Path:
    """A file that is not in the repository, by the environment variable that names it or its folder"""
    path = Path(os.environ.get(variable) or "no folder") / name
    if not path.exists():
        raise SystemExit(f"R775: a local file is missing ({variable}{': ' + name if name else ''}); nothing was made.")
    return path


@functools.lru_cache(None)
def lists(which: int) -> dict:
    """{language: its lists of words, as often as they stand in the source} of the first set, on which everything was
    tried, or of the second (languages.tsv). Linear B, in the first, is one language with three lists"""
    split = lambda words: [w for x in words if 2 <= len(w := signs_of(x)) <= 8]
    file = functools.lru_cache(None)(lambda k: json.loads(local("LINA_R770_LISTS", f"{k}.json").read_text("utf-8")))
    out = {}
    if which == 1:
        m = r767()
        rows = m.R761.table(m.ARCHIVES_TSV)
        out[LINEAR_B] = [split(r["word"] for r in rows if site in r["sites"].split(",")) for site in ("KN", "PY")]
        out[LINEAR_B].append(split(m.R761.linear_b()["names of Knossos, the others"]))
    for r in r767().R761.table(LANGUAGES_TSV):
        if r["set"] == str(which):
            out[r["language"]] = [[w for x in r["lists"].split("; ") for k, name in [x.split(":")]
                                   for w in split(file(k)[name]["words"])]]
    return out


def draw(pool: list, lot: random.Random, size: dict = LENGTHS) -> list:
    """Words by lot, the oftener the more often they stand in the pool, until there are as many of each length as Linear
    A has, words that differ in the last sign alone being one"""
    got, want = {k: collections.defaultdict(dict) for k in size}, sum(size.values())
    for _ in range(40_000):
        w = pool[lot.randrange(len(pool))]
        some = got[min(6, len(w))]
        if len(some) < size[min(6, len(w))] or front(w) in some:
            some[front(w)][w] = None
            if sum(map(len, got.values())) == want:
                break
    return [w for some in got.values() for forms in some.values() for w in forms]


class LikeLinearA:
    """Draws words so that every sign is about as frequent as in Linear A: only words of signs that Linear A has too,
    each with the chance exp(sum of a number for each of its signs), the numbers fitted until the draws have Linear A's
    frequencies on average"""

    def __init__(self, pool, rng: np.random.Generator, rounds: int = 60):
        at, n = {s: i for i, s in enumerate(OFTEN)}, collections.Counter(w for w in pool if all(s in OFTEN for s in w))
        self.words, self.rng, goal = sorted(n), rng, np.array([*OFTEN.values()], float)
        self.of = {k: np.array([i for i, w in enumerate(self.words) if min(6, len(w)) == k], int) for k in LENGTHS}
        self.x = np.zeros((len(self.words), len(OFTEN)))
        for i, w in enumerate(self.words):
            for s in w:
                self.x[i, at[s]] += 1
        self.log, self.numbers = 0.5 * np.log([n[w] for w in self.words]), np.zeros(len(OFTEN))
        for t in range(rounds):
            mean = np.mean([self.x[self.pick()].sum(0) for _ in range(6)], 0)
            self.numbers += np.log((goal + 1) / (mean + 1)) * (0.7 if t < rounds // 2 else 0.35)

    def pick(self) -> list:
        key, out = self.log + self.x @ self.numbers + self.rng.gumbel(size=len(self.words)), []
        for k, some in self.of.items():
            fronts = set()
            for i in some[np.argsort(-key[some])]:
                if len(fronts) == LENGTHS[k] and front(self.words[i]) not in fronts:
                    break
                fronts.add(front(self.words[i]))
                out.append(i)
        return out

    def __call__(self) -> list:
        return [self.words[i] for i in self.pick()]


@functools.lru_cache(None)
def like(language: str) -> LikeLinearA:
    return LikeLinearA(lists(1)[language][0], np.random.default_rng([7, sum(map(ord, language))]))


AS_THEY_ARE, LIKE_A = "as they are", "like Linear A"


def cases(which: int = 1, lot: random.Random | None = None):
    """(kind of list, language, a function that draws a list)"""
    lot = lot or random.Random(SEED)
    for language, pools in lists(which).items():
        turn = itertools.cycle(pools)
        yield AS_THEY_ARE, language, lambda turn=turn: draw(next(turn), lot)
    for language in LIKE if which == 1 else ():
        yield LIKE_A, language, like(language)


# ---------------------------------------------------------------------------------------- the known cases: other values
def exchanged(signs: Signs, share: float, rng: np.random.Generator) -> Signs:
    """A share of the signs, by lot, have exchanged consonant and vowel two by two, each with a sign of like frequency
    that has another consonant and another vowel"""
    n = len(signs.names)
    k = min(2 * round(share * n / 2), n - n % 2)
    some = rng.choice(n, k, replace=False)
    some = some[np.argsort(-np.log(signs.often[some] + 1) + 0.25 * rng.normal(size=k))]
    a, b = some[::2], some[1::2].copy()
    alike = lambda i, j: sum(int(x[a[i]] == x[b[j]]) for x in (signs.vowel, signs.consonant))
    for _ in range(5):                                      # pairs near each other in frequency exchange their partners
        for i in range(len(a)):
            for j in sorted(range(len(a)), key=lambda j: abs(i - j))[1:] if alike(i, i) else ():
                if alike(i, j) + alike(j, i) < alike(i, i) + alike(j, j):
                    b[i], b[j] = b[j], b[i]
                    break
    vowel, consonant = signs.vowel.copy(), signs.consonant.copy()
    vowel[a], vowel[b], consonant[a], consonant[b] = (
        signs.vowel[b], signs.vowel[a], signs.consonant[b], signs.consonant[a])
    return replace(signs, vowel=vowel, consonant=consonant)


def other_vowels(signs: Signs, share: float, rng: np.random.Generator) -> Signs:
    """A share of the signs have exchanged their vowels two by two inside their series; the consonants are right"""
    vowel, left, want = signs.vowel.copy(), list(rng.permutation(len(signs.names))), round(share * len(signs.names))
    while left and want > 1:
        a = left.pop()
        b = next((x for x in left if signs.consonant[x] == signs.consonant[a] and signs.vowel[x] != signs.vowel[a]),
                 None)
        if b is not None:
            left.remove(b)
            vowel[a], vowel[b], want = signs.vowel[b], signs.vowel[a], want - 2
    return replace(signs, vowel=vowel)


def dealt(signs: Signs, question: str, rng: np.random.Generator) -> Signs:
    """The values of one question dealt anew, as in the count, so that they say nothing; the others are right"""
    if question == "vowels":
        return replace(signs, vowel=deal(signs.vowel, signs.consonant, 1, rng)[0])
    return replace(signs, consonant=deal(signs.consonant, signs.vowel, 1, rng)[0])


by_frequency = lambda often: sorted((s for s in often if sound(s) and sound(s)[0]), key=lambda s: (-often[s], s))
ORDER = by_frequency(OFTEN)                                          # 45 values: RA2 and the like with the plain ones
FIFTY = by_frequency(SIGNS)                                                # 50, as the count has them


def by_rank(words, rng: np.random.Generator, order: list = ORDER):
    """Values by frequency ALONE: the k-th commonest sign of the list gets the value that the k-th commonest sign of
    Linear A has in Linear B; rarer signs have no value; plain vowels stay plain"""
    n = collections.Counter(s for w in words for s in w if sound(s) and sound(s)[0])
    new = {s: sound(o) for s, o in zip(sorted(n, key=lambda s: (-n[s], rng.random())), order)}
    return lambda s: new.get(s) if s in n else sound(s)


# --------------------------------------------------------------------------------------- the known cases: spoiled lists
def merged(words, rng, pairs=("ei", "ou")) -> list:
    """The two signs of a consonant with the vowels of a pair used without a difference, as if the language had one
    vowel for both: their places are dealt anew among the places of both"""
    words, places = [list(w) for w in words], collections.defaultdict(list)
    for i, w in enumerate(words):
        for j, s in enumerate(w):
            x = sound(s)
            for pair in pairs:
                if x and x[0] and x[1] in pair:
                    places[x[0], pair].append((i, j))
    for some in places.values():
        old = [words[i][j] for i, j in some]
        for (i, j), k in zip(some, rng.permutation(len(some))):
            words[i][j] = old[k]
    return [tuple(w) for w in words]


def turned(words, rng, pair: str = "ei", share: float = 1 / 3):
    """Values: in a share of the series the signs with the two vowels have changed places"""
    rows = sorted({sound(s)[0] for w in words for s in w if sound(s) and sound(s)[0]})
    some = {rows[i] for i in rng.choice(len(rows), round(share * len(rows)), replace=False)}
    other = {pair[0]: pair[1], pair[1]: pair[0]}

    def value(s):
        x = sound(s)
        return (x[0], other.get(x[1], x[1])) if x and x[0] in some else x
    return value


def cut_wrongly(words, rng, share: float = 0.1) -> list:
    """A share of the words cut in two at a place by lot, and as many pairs of words run together"""
    words, k, out = [words[i] for i in rng.permutation(len(words))], round(share * len(words)), []
    for w in words[:k]:
        at = int(rng.integers(1, len(w)))
        out += [w[:at], w[at:]]
    out += [a + b for a, b in zip(words[k:2 * k], words[2 * k:3 * k])] + words[3 * k:]
    return [w for w in out if 1 < len(w) < 11]


def with_a_formula(words, rng, phrases: int = 8, forms: int = 8) -> list:
    """Eight long words of the list, each in eight forms (one sign exchanged for another of the list, left out, or put
    in), in the place of as many other words"""
    signs, long, new = [s for w in words for s in w], [w for w in words if len(w) > 3], []
    for i in rng.choice(len(long), min(phrases, len(long)), replace=False):
        for _ in range(forms):
            w, at, what = list(long[i]), int(rng.integers(len(long[i]))), rng.integers(3)
            w[at:at + (what < 2)] = [signs[int(rng.integers(len(signs)))]] if what != 1 else []
            new.append(tuple(w))
    return list(dict.fromkeys(new + [words[i] for i in rng.permutation(len(words))[len(new):]]))


def misread(words, rng, share: float = 0.1) -> list:
    """A share of all places holds another sign of the list, by lot"""
    signs = [s for w in words for s in w]
    return [tuple(signs[int(rng.integers(len(signs)))] if rng.random() < share else s for s in w) for w in words]


def with_families(words, rng, share: float = 0.25) -> list:
    """A share of the words are not of the list but forms of others that are: with another last sign, with a sign more
    at the end, or with one more at the beginning, each a third"""
    words = [words[i] for i in rng.permutation(len(words))]
    signs, kept, new = [s for w in words for s in w], words[round(share * len(words)):], []
    for i in rng.integers(len(kept), size=len(words) - len(kept)):
        w, s, what = kept[i], (signs[int(rng.integers(len(signs)))],), rng.integers(3)
        new.append(w[:-1] + s if what == 0 else w + s if what == 1 else s + w)
    return kept + new


def half_and_half(words, other, rng) -> list:
    return [x[i] for x in (words, other) for i in rng.permutation(len(x))[:len(x) // 2]]


def fewer_e_and_o(words, rng) -> list:
    """Half of the e written as i and half of the o as a (R767's trial for Linear A's few e and o)"""
    def sign(s):
        x = sound(s)
        return x[0] + {"e": "i", "o": "a"}[x[1]] if x and x[0] and x[1] in "eo" and rng.random() < 0.5 else s
    return [tuple(map(sign, w)) for w in words]


# ------------------------------------------------------------------------------------------- the known cases: the rates
class Rates:
    """{row: {language: [(p of the vowels, p of the consonants) of a list]}}"""

    def __init__(self):
        self.of = collections.defaultdict(lambda: collections.defaultdict(list))

    def add(self, row: str, language: str, signs: Signs, rng, **how) -> tuple:
        p = tuple(test(signs, q, KNOWN_DEALS, rng, **how)["p"] for q in QUESTIONS)
        self.of[row][language].append(p)
        return p

    def table(self) -> dict:
        return {row: summed_up(of) for row, of in self.of.items()}


BINS = (0.001, 0.01, 0.05, 0.2, 0.5)


def summed_up(of: dict, draws: int = 2000, two=tuple(QUESTIONS)) -> dict:
    """Of 100 lists, every language counted alike: each label with the middle 95% if the languages are drawn again; how
    many have a p below 0.001, below 0.01, ... (BINS); the nine outcomes (vowels, then consonants); HOLD in each
    language. `two`: what the two p of a list are, if not those of the vowels and of the consonants"""
    names, rng = sorted(of), np.random.default_rng(SEED)
    joint = np.array([[[np.mean([label(v) == a and label(c) == b for v, c in of[x]]) for b in LABELS] for a in LABELS]
                      for x in names]) * 100
    again = joint[rng.integers(len(names), size=(draws, len(names)))].mean(1)
    out = {"languages": len(names), "lists": sum(map(len, of.values()))}
    for k, q in enumerate(two):
        ends = np.quantile(again.sum(2 - k), (0.025, 0.975), axis=0)
        out[q] = {x: [round(float(y), 1) for y in (joint.sum(2 - k).mean(0)[i], *ends[:, i])]
                  for i, x in enumerate(LABELS)}
        out[q]["p"] = [round(100 * float(np.mean([np.mean([p[k] < line for p in of[x]]) for x in names])), 1)
                       for line in BINS]
    out["both"] = joint.mean(0).round(2).tolist()
    out["each"] = {x: [round(float(joint[i, 0].sum())), round(float(joint[i, :, 0].sum()))]
                   for i, x in enumerate(names)}
    return out


WRONG = {RIGHT: 0, "a tenth of the signs wrong": 0.1, "a fifth wrong": 0.2, "a third wrong": 1 / 3, "half wrong": 0.5,
         "all wrong": 1.0}
OTHER_VOWELS = {"consonants right, a third of the vowels wrong": 1 / 3,
                "consonants right, half of the vowels wrong": 0.5}
STATES = (*WRONG, *OTHER_VOWELS, *ALONE.values())


def in_every_state(signs: Signs, rng) -> dict:
    """{state of the values: the signs with such values}"""
    out = {state: exchanged(signs, share, rng) if share else signs for state, share in WRONG.items()}
    out |= {state: other_vowels(signs, share, rng) for state, share in OTHER_VOWELS.items()}
    return out | {ALONE["consonants"]: dealt(signs, "vowels", rng)} | {ALONE["vowels"]: dealt(signs, "consonants", rng)}


def part_values(samples: int = 40) -> dict:
    """How much must be right? And what if the consonants alone are right, or the vowels alone?"""
    r, rng = Rates(), np.random.default_rng([SEED, 1])
    for kind, language, make in cases():
        for _ in range(samples):
            for state, some in in_every_state(tally(make()), rng).items():
                r.add(f"{kind}: {state}", language, some, rng)
    return r.table()


def part_nothing(samples: int = 200) -> dict:
    """Values that say nothing, by frequency alone: how often is there an answer by luck?"""
    r, rng = Rates(), np.random.default_rng([SEED, 2])
    for kind, language, make in cases():
        for _ in range(samples if kind == AS_THEY_ARE else 0):
            words = make()
            signs = tally(words, by_rank(words, rng))
            r.add(FREQUENCY, language, signs, rng)
            r.add(f"{FREQUENCY}, dealt among signs of like frequency", language, signs, rng, strict=True)
    return r.table()


def part_spoiled(samples: int = 20) -> dict:
    """Fewer vowels in the language, vowels exchanged, words cut wrongly, a formula, two languages, signs misread"""
    r, rng, lot = Rates(), np.random.default_rng([SEED, 3]), random.Random(SEED + 3)
    pools = [pool for some in lists(1).values() for pool in some]
    for kind, language, make in cases():
        for _ in range(samples):
            words = make()
            some = {"three vowels in the language (e = i, o = u)": merged(words, rng),
                    "four vowels (e = i)": merged(words, rng, ("ei",)),
                    "a tenth of the words cut wrongly, a tenth run together": cut_wrongly(words, rng),
                    "eight long words in eight forms each": with_a_formula(words, rng),
                    "a tenth of all places misread": misread(words, rng)}
            if kind == AS_THEY_ARE:
                some["two languages, half and half"] = half_and_half(words, draw(lot.choice(pools), lot), rng)
            for row, x in some.items():
                r.add(f"{kind}: {row}", language, tally(x), rng)
                if kind == AS_THEY_ARE:
                    r.add(f"{FREQUENCY}: {row}", language, tally(x, by_rank(x, rng)), rng)
            r.add(f"{kind}: e and i exchanged in every third series", language, tally(words, turned(words, rng)), rng)
    return r.table()


def part_families(samples: int = 20) -> dict:
    """A quarter of the words are forms of other words of the list"""
    r, rng, row = Rates(), np.random.default_rng([SEED, 10]), "a quarter of the words are forms of others"
    for kind, language, make in cases():
        for _ in range(samples):
            words = with_families(make(), rng)
            r.add(f"{kind}: {row}", language, tally(words), rng)
            if kind == AS_THEY_ARE:
                r.add(f"{FREQUENCY}: {row}", language, tally(words, by_rank(words, rng)), rng)
    return r.table()


def part_texts(samples: int = 20) -> dict:
    """Accounts with names as in Linear B's tablets; the words of a text, with many forms of one word"""
    r, rng, lot = Rates(), np.random.default_rng([SEED, 4]), random.Random(SEED + 4)

    def whole_tablets(some: list) -> list:
        got, want = {k: collections.defaultdict(dict) for k in LENGTHS}, sum(LENGTHS.values())
        for words in lot.sample(some, len(some)):
            for w in map(signs_of, words):
                here = got[min(6, len(w))]
                if len(here) < LENGTHS[min(6, len(w))] or front(w) in here:
                    here[front(w)][w] = None
            if sum(map(len, got.values())) == want:
                break
        return [w for here in got.values() for forms in here.values() for w in forms]

    makes = {("whole tablets of Linear B", site): (samples * 6, lambda some=some: whole_tablets(some))
             for site, some in r767().tablets().items()}
    for language, x in r774().known_languages("A").items():
        words = list(dict.fromkeys(x["text"]))
        if len(words) > 350:
            makes["all words of a text", language] = (samples, lambda words=words: [
                words[i] for i in rng.permutation(len(words))[:sum(LENGTHS.values()) + 35]])
    for (row, name), (times, make) in makes.items():
        for _ in range(times):
            words = make()
            signs = tally(words)
            for state in (RIGHT, "a third wrong", "all wrong"):
                r.add(f"{row}: {state}", name, exchanged(signs, WRONG[state], rng) if WRONG[state] else signs, rng)
            r.add(f"{row}: {FREQUENCY}", name, tally(words, by_rank(words, rng)), rng)
            if "tablets" in row:
                r.add(f"{row}: half of the e written as i, half of the o as a", name, tally(fewer_e_and_o(words, rng)),
                      rng)
    return r.table()


@functools.lru_cache(None)
def written(way: str) -> dict:
    """{language: its names in one of R767's ways to write two consonants in a row}, the first set without Linear B"""
    out = {}
    for language, some in json.loads(local("LINA_R775_SOUNDS").read_text("utf-8")).items():
        out[language] = []
        for sounds, times in collections.Counter(some).items():
            signs = r767().written(tuple(sounds), "linear_b" if way == "no_clusters" else way)
            if 2 <= len(signs) <= 8 and not (way == "no_clusters" and any(borrowed for _, _, borrowed in signs)):
                out[language] += [tuple(c + v for c, v, _ in signs)] * times
    return {x: words for x, words in out.items() if len({front(w) for w in words}) >= 600}


def facts(words, signs: Signs) -> dict:
    """What is known of Linear A from print and older rounds, as numbers of a list, read with the values that its signs
    have here: like vowels of neighbours (as in R725, plain vowels too); signs with i before j, signs with u before w,
    signs with i or u before a plain vowel; all as times chance"""
    read = {s: CONSONANTS[c] + VOWELS[v] for s, c, v in zip(signs.names, signs.consonant, signs.vowel)}
    kind = in_groups(signs.kind, signs.vowel[None, :], 5, False)[0]
    before = kind.sum(1) / kind.sum()
    times = lambda rows, column: float(kind[rows, column].sum() / max(1e-9, before[rows].sum() * kind[:, column].sum()))
    return {"like vowels": r767().rate_of_all(["-".join(read.get(s, s) for s in w) for w in words]),
            "i before j": times([2], 0), "u before w": times([4], 1), "i or u before a plain vowel": times([2, 4], 2)}


KNOWN_FACTS = {"like vowels": (0.93, 1.03), "i before j": (0.6, 1.4)}         # Linear A: 0.98; 14 of 56 for 26 of 100


def as_known(words, signs: Signs) -> bool:
    """Whether a list has both of the facts that speak against a simple transfer of the vowels"""
    found = facts(words, signs)
    return all(low <= found[k] <= high for k, (low, high) in KNOWN_FACTS.items())


def part_ways(samples: int = 12) -> dict:
    """Names of 22 languages, two consonants in a row written otherwise; and those of all these lists in which, as in
    Linear A, neighbours have like vowels, and signs with i stand before j, no more often than by chance"""
    r, rng, lot = Rates(), np.random.default_rng([SEED, 5]), random.Random(SEED + 5)
    for way in r767().WAYS:
        for language, pool in written(way).items():
            makes = {AS_THEY_ARE: lambda: draw(pool, lot)}
            if language in LIKE:
                makes[LIKE_A] = LikeLinearA(pool, rng, 40)
            for kind, make in makes.items():
                for _ in range(samples):
                    words = make()
                    signs = tally(words)
                    for state in (RIGHT, "a third wrong", "all wrong"):
                        some = exchanged(signs, WRONG[state], rng) if WRONG[state] else signs
                        p = r.add(f"{way}, {kind}: {state}", language, some, rng)
                        if as_known(words, some):
                            r.of[f"every way, with both known facts: {state}"][language].append(p)
    return r.table()


# the lengths of the words that count in the side counts (sizes alone)
PARTS_OF_A = {"Haghia Triada": {2: 101, 3: 137, 4: 52, 5: 10, 6: 2},
              "found only elsewhere": {2: 52, 3: 86, 4: 61, 5: 36, 6: 19},
              "tablets and sealings": {2: 131, 3: 180, 4: 88, 5: 27, 6: 4},
              "without doubtful readings": {2: 126, 3: 178, 4: 93, 5: 31, 6: 12}}


def part_sizes(samples: int = 20) -> dict:
    """The side counts on parts of the list: lists as long as these, with right values and with a third wrong; and the
    other ways to count, on whole lists"""
    r, rng, lot = Rates(), np.random.default_rng([SEED, 6]), random.Random(SEED + 6)
    for language, pools in lists(1).items():
        turn = itertools.cycle(pools)
        for _ in range(samples):
            pool = next(turn)
            for part, size in PARTS_OF_A.items():
                signs = tally(draw(pool, lot, size))
                for state in (RIGHT, "a third wrong"):
                    r.add(f"as long as '{part}': {state}", language, exchanged(signs, WRONG[state], rng), rng)
            signs = tally(draw(pool, lot))
            for state in (RIGHT, "a third wrong"):
                some = exchanged(signs, WRONG[state], rng)
                r.add(f"dealt among signs of like frequency: {state}", language, some, rng, strict=True)
                r.add(f"with the last place and pairs of one consonant: {state}", language, some, rng, everything=True)
                r.add(f"without weights: {state}", language, some, rng, damp=None)
    return r.table()


# how often RA2, TA2, PA3 and PU2 stand in Linear A for such a sign
TWO_FORMS = {("r", "a"): 12 / 63, ("t", "a"): 7 / 74, ("p", "a"): 13 / 48, ("p", "u"): 4 / 11}


def part_causes(samples: int = 40) -> dict:
    """What else than a common sound could make groups behave alike? Values by frequency alone, and besides: four signs
    written in two forms each; signs with one vowel or one consonant taken for one another; e and o given to the signs
    of a second language's words"""
    r, rng, lot = Rates(), np.random.default_rng([SEED, 8]), random.Random(SEED + 8)
    pools = [pool for some in lists(1).values() for pool in some]
    has = lambda s: bool(sound(s) and sound(s)[0])

    def taken_for_another(words, group: list, share: float) -> list:
        return [tuple(str(rng.choice([x for x in group if x != s])) if s in group and rng.random() < share else s
                      for s in w) for w in words]

    for kind, language, make in cases():
        for _ in range(samples if kind == AS_THEY_ARE else 0):
            words = make()
            value, signs = by_rank(words, rng), sorted({s for w in words for s in w if has(s)})
            split = [tuple(s + "'" if value(s) in TWO_FORMS and rng.random() < TWO_FORMS[value(s)] else s for s in w)
                     for w in words]
            r.add("four signs in two forms each", language, tally(split, lambda s: value(s.rstrip("'"))), rng)
            alike = [s for s in signs if value(s) in (("d", "a"), ("t", "a"), ("p", "a"))]
            series = [s for s in signs if value(s) and value(s)[0] == "r"]
            for share in (0.1, 0.2):
                r.add(f"DA, TA and PA taken for one another in {round(100 * share)} of 100 places", language,
                      tally(taken_for_another(words, alike, share), value), rng)
                r.add(f"the signs with r taken for one another in {round(100 * share)} of 100 places", language,
                      tally(taken_for_another(words, series, share), value), rng)
            other = draw(lot.choice(pools), lot)
            n = [collections.Counter(s for w in x for s in w if has(s)) for x in (words, other)]
            some = sorted(n[0] + n[1], key=lambda s: (-(n[0] + n[1])[s], rng.random()))[:len(ORDER)]
            theirs = sorted(some, key=lambda s: -(n[1][s] + 0.5) / (n[0][s] + 0.5))[:sum(o[1] in "eo" for o in ORDER)]
            new = {}
            for part, letters in ((theirs, "eo"), ([s for s in some if s not in theirs], "aiu")):
                part = sorted(part, key=lambda s: -(n[0] + n[1])[s])
                new.update(zip(part, [sound(o) for o in ORDER if o[1] in letters]))
            r.add("e and o given to the signs of a second language's words", language, tally(
                half_and_half(words, other, rng), lambda s: new.get(s) if has(s) else sound(s)), rng)
    return r.table()


def part_signs(samples: int = 10) -> dict:
    """The list of single signs: of 100 signs, for how many does the own group foretell best what the sign does, for how
    many worst, and for how many would it be the best by mere luck?"""
    rng, found = np.random.default_rng([SEED, 9]), collections.defaultdict(lambda: collections.defaultdict(list))
    for kind, language, make in cases():
        for _ in range(samples if kind == AS_THEY_ARE else 0):
            words = make()
            for state, signs in ((RIGHT, tally(words)), (FREQUENCY, tally(words, by_rank(words, rng)))):
                for q in QUESTIONS:
                    some = [(place, len(order)) for _, _, place, order in fits(signs, q) if place]
                    found[f"{state}, {q}"][language].append([100 * np.mean([hit(k, n) for k, n in some]) for hit in (
                        lambda k, n: k == 1, lambda k, n: k == n, lambda k, n: 1 / n)])
    mean = lambda of: np.mean([np.mean(x, 0) for x in of.values()], 0).round(1).tolist()
    return {row: dict(zip(("best", "worst", "best by luck"), mean(of))) for row, of in found.items()}


def part_second(samples: int = 20) -> dict:
    """The second set of languages, counted once, when everything was fixed"""
    r, rng = Rates(), np.random.default_rng([SEED, 7])
    for _, language, make in cases(2, random.Random(SEED + 7)):
        for _ in range(samples):
            words = make()
            for state, some in in_every_state(tally(words), rng).items():
                r.add(state, language, some, rng)
            r.add(FREQUENCY, language, tally(words, by_rank(words, rng)), rng)
    return r.table()


# ------------------------------------ the known cases that were added when the second set of languages had been counted
FIVE_OR_THREE = "with five vowels", "counted as three"
ALL_OR_SIMILAR = "shuffled among all", "among similarly common signs"
BY_LUCK = ALONE["consonants"]                                                  # the vowels say nothing: dealt anew


def alone(part: str, samples: dict, only=None):
    """(kind of list, language, a function that draws a list, random numbers, how many lists) for every language of both
    sets, each with random numbers of its own: it comes out the same if it is made by itself (`only`)"""
    for which, kind in ((1, AS_THEY_ARE), (2, SECOND), (1, LIKE_A)):
        for language, pools in lists(which).items() if samples.get(kind) else ():
            if kind == LIKE_A and language not in LIKE or only is not None and (kind, language) not in only:
                continue
            lot, turn = random.Random(f"r775, {part}, {kind}, {language}"), itertools.cycle(pools)
            rng = np.random.default_rng(lot.getrandbits(128))
            make = LikeLinearA(pools[0], rng) if kind == LIKE_A else lambda turn=turn, lot=lot: draw(next(turn), lot)
            yield kind, language, make, rng, samples[kind]


def other_ways(found: dict, row: str, language: str, signs: Signs, p: tuple, rng, of=QUESTIONS) -> None:
    """Adds to the rows what two other ways to count give for a list whose p are known: the vowels counted as three;
    shuffled among similarly common signs alone"""
    three = test(as_three(signs), "vowels", KNOWN_DEALS, rng)["p"]
    found[f"{row}; vowels {' | '.join(FIVE_OR_THREE)}"][language].append((p[0], three))
    for q in of:
        strict = test(signs, q, KNOWN_DEALS, rng, strict=True)["p"]
        found[f"{row}; {q} {' | '.join(ALL_OR_SIMILAR)}"][language].append((p[[*QUESTIONS].index(q)], strict))


def found_three(only=None, samples: dict = {AS_THEY_ARE: 40, SECOND: 20, LIKE_A: 40}) -> dict:
    """A language with three vowels (e = i, o = u), with right values and with a tenth of them wrong; the vowels counted
    as three; and how often a HOLD stands among similarly common signs as well"""
    r = Rates()
    for kind, language, make, rng, times in alone("three", samples, only):
        for _ in range(times):
            words = make()
            right, fewer = tally(words), tally(merged(words, rng))
            for state, signs in ((RIGHT, right), (THREE, fewer), (THREE_TENTH, exchanged(fewer, 0.1, rng)),
                                 ("a third wrong", exchanged(right, 1 / 3, rng)),
                                 (BY_LUCK, dealt(right, "vowels", rng))):
                p = r.add(f"{kind}: {state}", language, signs, rng) if state in (RIGHT, THREE, THREE_TENTH) else (
                    test(signs, "vowels", KNOWN_DEALS, rng)["p"],)
                other_ways(r.of, f"{kind}: {state}", language, signs, p, rng,
                           QUESTIONS if state in (RIGHT, THREE_TENTH) else ())
    return r.of


def found_fifty(only=None, samples: dict = {AS_THEY_ARE: 80, SECOND: 20}) -> dict:
    """Values by frequency alone once more, fifty of them, as many as the count deals (before, 45: a special sign had
    the rank of its plain one); and how often a HOLD stands among similarly common signs as well"""
    r = Rates()
    for kind, language, make, rng, times in alone("fifty", samples, only):
        for _ in range(times):
            words = make()
            signs, row = tally(words, by_rank(words, rng, FIFTY)), f"{kind}: {FREQUENCY}"
            other_ways(r.of, row, language, signs, r.add(row, language, signs, rng), rng)
    return r.of


def nonsense(rng: np.random.Generator) -> list:
    """Words made by lot from the frequencies of Linear A's signs alone, as many of each length as count"""
    names, often, out = [*SIGNS], np.array([*SIGNS.values()], float), []
    for k, n in LENGTHS.items():
        some = {}
        while len(some) < n:
            w = tuple(names[i] for i in rng.choice(len(names), k, p=often / often.sum()))
            some.setdefault(front(w), w)
        out += some.values()
    return out


NONSENSE = "nonsense words"


def found_nonsense(only=None, samples: int = 200) -> dict:
    """Words made by lot from the frequencies of Linear A's signs, read with Linear B's values: how often is there an
    answer where no sign has a habit? Twenty times two hundred lists, which take the place of the languages"""
    r = Rates()
    for k in range(1, 21):
        rng = np.random.default_rng([SEED, 13, k])
        for _ in range(samples if only is None or (NONSENSE, str(k)) in only else 0):
            signs = tally(nonsense(rng))
            other_ways(r.of, NONSENSE, str(k), signs, r.add(NONSENSE, str(k), signs, rng), rng)
    return r.of


def found_without(only=None, samples: dict = {AS_THEY_ARE: 20, SECOND: 8, LIKE_A: 20}) -> dict:
    """Lists with right values and a HOLD: how many lose it without the signs with one sound, and how many are NOT_SEEN
    then? Last: without the one sound that matters most in each list"""
    found = collections.defaultdict(lambda: collections.defaultdict(list))
    for kind, language, make, rng, times in alone("without", samples, only):
        for _ in range(times):
            words = make()
            for q, letters, k in (("vowels", VOWELS, 1), ("consonants", CONSONANTS, 0)):
                if test(tally(words), q, KNOWN_DEALS, rng)["label"] == HOLD:
                    p = [test(tally(words, without(lambda s, x, one=one, k=k: x[k] == one)), q, KNOWN_DEALS, rng)["p"]
                         for one in letters]
                    for one, y in (*zip(letters, p), ("the one that matters most", max(p))):
                        found[f"{kind}, {q}: without {one}"][language].append(y)
    return found


def found_facts(only=None, samples: dict = {AS_THEY_ARE: 60, SECOND: 60, LIKE_A: 120}) -> dict:
    """Both facts known of Linear A that speak against the vowels (KNOWN_FACTS): how many lists have them, and what does
    the count say of these lists?"""
    r = Rates()
    for kind, language, make, rng, times in alone("facts", samples, only):
        for _ in range(times):
            words = make()
            for state, some, share in ((RIGHT, words, 0), (THREE_TENTH, merged(words, rng), 0.1),
                                       ("a third wrong", words, 1 / 3), ("all wrong", words, 1.0)):
                signs = exchanged(tally(some), share, rng) if share else tally(some)
                r.of[f"{kind}: {state}"][language].append(as_known(some, signs))
                if r.of[f"{kind}: {state}"][language][-1]:
                    r.add(f"{kind}: {state}; with both", language, signs, rng)
    return r.of


def rates_of(found: dict) -> dict:
    """The rows of an added part as rates of 100 lists, every language counted alike. Two p of a list: as summed_up()
    has them; one p without a sound: how many lists lose their HOLD, how many are NOT_SEEN; yes or no: how many have
    both known facts"""
    out, mean = {}, lambda of, hit: round(100 * float(np.mean([np.mean([hit(y) for y in x]) for x in of.values()])), 1)
    for row, of in found.items():
        first = next(iter(of.values()))[0]
        if isinstance(first, (tuple, list)):
            out[row] = summed_up(of, two=next((names for names in (FIVE_OR_THREE, ALL_OR_SIMILAR)
                                               if row.endswith(" | ".join(names))), tuple(QUESTIONS)))
            continue
        hits = {"both facts": bool} if isinstance(first, bool) else {
            "HOLD lost": lambda p: p >= YES, NOT_SEEN: lambda p: p >= NO}
        out[row] = {"languages": len(of), "lists": sum(map(len, of.values())),
                    **{k: mean(of, f) for k, f in hits.items()}}
    return out


ADDED = {"three": found_three, "fifty": found_fifty, "nonsense": found_nonsense, "without": found_without,
         "facts": found_facts}
PARTS = {"values": part_values, "nothing": part_nothing, "spoiled": part_spoiled, "families": part_families,
         "texts": part_texts, "ways": part_ways, "sizes": part_sizes, "causes": part_causes, "signs": part_signs,
         "second": part_second, **{name: functools.partial(lambda f: rates_of(f()), f) for name, f in ADDED.items()}}


def known_lines(d: dict) -> list:
    """The known cases in lines"""
    out = []
    for part, rows in d.items():
        out += ["", f"{part}: {(ADDED.get(part) or PARTS[part]).__doc__}"]
        for row, x in rows.items():
            two = [q for q in x if isinstance(x[q], dict) and q != "each"]
            f = lambda q: " ".join(f"{x[q][k][0]:5.1f}" for k in LABELS) + " ({1:.0f} to {2:.0f})".format(*x[q][HOLD])
            out.append(f"   {row[:100]:100} " + (f"{x['languages']:3} {x['lists']:5} | " + " | ".join(
                f"{q}: {f(q)}" for q in two) if two else str(x)))
    return out


def as_json(d: dict) -> str:
    """One entry to a line, and one of its own to a line if it holds others"""
    one = lambda x: json.dumps(x, ensure_ascii=False)

    def entry(k: str, v) -> str:
        if not v or not isinstance(v, (dict, list)) or part_of_a_row(v):
            return f" {one(k)}: {one(v)}"
        rows = map(one, v) if isinstance(v, list) else (f"{one(q)}: {one(x)}" for q, x in v.items())
        begin, end = "[]" if isinstance(v, list) else "{}"
        return f" {one(k)}: {begin}\n  " + ",\n  ".join(rows) + f"\n {end}"

    part_of_a_row = lambda v: not any(isinstance(x, (dict, list)) for x in (v.values() if isinstance(v, dict) else v))
    return "{\n" + ",\n".join(entry(k, v) for k, v in d.items()) + "\n}\n"


def need() -> None:
    """Says which of the local files are missing, and stops"""
    files = [("LINA_R770_LISTS", f"{k}.json") for k in ("persons", "places", "dictionary", "ancient", "mixtures")]
    files += [("LINA_R775_SOUNDS", ""), ("LINA_R774_DECLARATION", "udhr_txt.zip"), ("LINA_LINEARB_JS", "")]
    if missing := [f"{variable} {name}".strip() for variable, name in files
                   if not (Path(os.environ.get(variable) or "no folder") / name).exists()]:
        raise SystemExit("R775: local files are missing that are not in the repository (reports/r775/README.md says "
                         f"what they are): {'; '.join(missing)}. Nothing was made.")


def known_case(asked: list) -> None:
    if asked != ["nonsense"]:
        need()
    found = json.loads(KNOWN_JSON.read_text("utf-8")) if KNOWN_JSON.is_file() else {}
    for part in asked or PARTS:
        like.cache_clear()                                               # every part begins with its own random numbers
        found[part] = PARTS[part]()
        found = {k: found[k] for k in PARTS if k in found}
        KNOWN_JSON.write_bytes(as_json(found).encode("utf-8"))
        print("\n".join(known_lines({part: found[part]})), flush=True)


# --------------------------------------------------------------------------------------- the tables of the registration
def shown(x: float) -> str:
    return "<1" if 0 < x < 1 else str(int(x + 0.5))


def cell(row: dict, q: str) -> str:
    """HOLD with its 95%, OPEN, NOT_SEEN"""
    (hold, low, high), others = row[q][HOLD], (row[q][x][0] for x in (OPEN, NOT_SEEN))
    return f"{shown(hold)} ({low:.0f}-{high:.0f}) {' '.join(map(shown, others))}"


def false_hold(row: dict, q: str) -> str:
    return "{:.1f} ({:.0f}-{:.0f})".format(*row[q][HOLD])


def in_a_table(head: list, rows) -> list:
    """A table in Markdown, its first column to the left"""
    line = lambda cells: f"| {' | '.join(cells)} |"
    return [line(head), "|---|" + "---:|" * (len(head) - 1), *map(line, rows)]


def tables(known: dict) -> dict:
    """The tables of the registration, made from the file of the known cases"""
    two = f"{AS_THEY_ARE}: {{}}".format
    rates = [(in_words(x), known["values"][two(x)], known["second"][x]) for x in WRONG]
    rates += [(what, known["three"][two(x)], known["three"][f"{SECOND}: {x}"]) for what, x in (
        ("three vowels in the language (*e* = *i*, *o* = *u*), all sounds right", THREE),
        ("three vowels in the language, a tenth wrong", THREE_TENTH))]
    rates += [(what, known["values"][two(x)], known["second"][x]) for what, x in (
        ("a third of the vowels alone wrong", "consonants right, a third of the vowels wrong"),
        ("the vowels alone shuffled", ALONE["consonants"]), ("the consonants alone shuffled", ALONE["vowels"]))]
    both = lambda row, q: "{:.1f}".format(row["both"][0][0]) if row else ""
    strict = lambda part, row, q: known[part].get(f"{row}; {q} {' | '.join(ALL_OR_SIMILAR)}")
    nothing = [("nonsense words from Linear A's own sign frequencies", "nonsense", NONSENSE),
               ("frequency alone, first set", "fifty", two(FREQUENCY)),
               ("frequency alone, second set", "fifty", f"{SECOND}: {FREQUENCY}")]
    spoiled = [("*e* and *i* exchanged in the signs of every third consonant", "spoiled",
                "e and i exchanged in every third series"),
               ("a quarter of the words are forms of others", "families", "a quarter of the words are forms of others"),
               ("a formula: eight long words in eight forms each", "spoiled", "eight long words in eight forms each"),
               ("a tenth of the words cut wrongly, a tenth joined", "spoiled",
                "a tenth of the words cut wrongly, a tenth run together"),
               ("a tenth of all places misread", "spoiled", "a tenth of all places misread"),
               ("two languages, half and half", "spoiled", "two languages, half and half")]
    spoiled = [(what, known[part][two(row)], known[part].get(f"{FREQUENCY}: {row}")) for what, part, row in spoiled]
    spoiled += [(what, known["texts"][f"{row}: {RIGHT}"], known["texts"][f"{row}: {FREQUENCY}"]) for what, row in (
        ("whole tablets of Linear B, 240", "whole tablets of Linear B"),
        ("all words of a text, 28 languages", "all words of a text"))]
    counted = lambda kind, state: known["three"][f"{kind}: {state}; vowels {' | '.join(FIVE_OR_THREE)}"]
    return {
        "rates": in_a_table(["HOLD (its 95%) OPEN NOT_SEEN, of 100", "vowels, first set", "consonants",
                             "vowels, second set", "consonants"], (
            [what, *(cell(row, q) for row in rows for q in QUESTIONS)] for what, *rows in rates)),
        "nothing": in_a_table(["no sound right: HOLD (its 95%), of 100", "vowels", "consonants",
                               "vowels, among similarly common signs too", "consonants, there too"], (
            [what, *(false_hold(known[part][row], q) for q in QUESTIONS),
             *(both(strict(part, row, q), q) for q in QUESTIONS)]
            for what, part, row in nothing)),
        "spoiled": in_a_table(["spoiled lists, first set, 20 of each", "vowels", "consonants",
                               "frequency alone: vowels", "consonants"], (
            [what, *(cell(row, q) for q in QUESTIONS), *(false_hold(luck, q) if luck else "" for q in QUESTIONS)]
            for what, row, luck in spoiled)),
        "three": in_a_table(["the vowels counted as three: HOLD (its 95%) OPEN NOT_SEEN, of 100", "first set",
                             "second set", "like Linear A"], (
            [what, *(cell(counted(kind, state), FIVE_OR_THREE[1]) for kind in (AS_THEY_ARE, SECOND, LIKE_A))]
            for what, state in ((in_words(RIGHT), RIGHT), ("three vowels in the language, all sounds right", THREE),
                                ("three vowels in the language, a tenth wrong", THREE_TENTH),
                                ("a third wrong", "a third wrong"), ("the vowels shuffled", BY_LUCK)))),
        "outcomes": in_a_table(["consonants, vowels", "all right", "tenth wrong", "three vowels, tenth wrong",
                                "third wrong", "consonants alone right", "vowels alone", "none", "A", "B"], (
            [f"{c}, {v}", *(f"{shown(one[j, i])} / {shown(other[j, i])}" for one, other in map(
                lambda x: (of_all(known, x), of_all(known, x, True)), WORTH_STATES)),
             *map(times, worth(known)[j, i])] for i, c in enumerate(LABELS) for j, v in enumerate(LABELS)))}


WORTH_STATES = (RIGHT, "a tenth of the signs wrong", THREE_TENTH, "a third wrong", ALONE["consonants"], ALONE["vowels"],
                "all wrong")


def worth(known: dict) -> np.ndarray:
    """How many times as often each outcome (vowels, consonants) comes if nearly all values are right (all, or all but a
    tenth, half and half) as if none is, and as if a third is wrong. If none is, the two labels have nothing to do with
    each other: their chances are multiplied"""
    near = (of_all(known, RIGHT) + of_all(known, "a tenth of the signs wrong")) / 2
    none = of_all(known, "all wrong") / 100
    return np.stack([near / (100 * np.outer(none.sum(1), none.sum(0))), near / of_all(known, "a third wrong")], -1)


def times(x: float) -> str:
    return "over 1,000" if x >= 1000 else f"{round(x, -1):.0f}" if x >= 100 else f"{x:.0f}" if x >= 9.5 else (
        f"{x:.1f}" if x >= 0.95 else f"{x:.2f}")


# ------------------------------------------------------------------------------------------------------ the self-test
def every_outcome(known: dict, p: dict = {HOLD: 0.0037, OPEN: 0.0124, NOT_SEEN: 0.2814}):
    """((what is said of the consonants, of the vowels), the two texts) with made-up p: the nine pairs of labels, a HOLD
    with and without a likeness among similarly common signs"""
    for some in itertools.product((HOLD, ONLY, OPEN, NOT_SEEN), repeat=2):
        d = {"decides": {}, "beside_it": {SIMILAR: {}}}
        for q, x in zip(("consonants", "vowels"), some):
            d["decides"][q] = {"p": p[HOLD if x == ONLY else x]}
            d["beside_it"][SIMILAR][q] = p[HOLD] if x == HOLD else p[OPEN]
        yield some, for_the_record(d, known), in_the_paper(d, known)


def selftest(say=print) -> bool:
    """Cases with a known answer. No file of Linear A is opened, no list of the known languages is needed"""
    passed, known = [], json.loads(KNOWN_JSON.read_text("utf-8"))

    def check(what: str, got, want) -> None:
        passed.append(got == want)
        say(f"as it should be: {what}: {got}" if got == want else f"WRONG: {what}: {got}, not {want}")

    words = ["ka-ra-te", "ka-ra-ti", "a-ja", "ta-*301-ra2-wi", "pa-u-ro", "ku-ro", "ku-ro-ja"]
    x = tally(words)
    check("the signs", x.names, ["ja", "ka", "ku", "pa", "ra", "ra2", "ro", "ta", "wi"])
    check("first, inner, last", x.place.astype(int).tolist(),
          [[0, 0, 2], [1, 0, 0], [2, 0, 0], [1, 0, 0], [0, 1, 0], [0, 1, 0], [0, 1, 2], [1, 0, 0], [0, 0, 1]])
    check("before j, w, a plain vowel, another", x.kind.astype(int).tolist(),
          [[0] * 4, [0, 0, 0, 1], [0, 0, 0, 2], [0, 0, 1, 0], [0] * 4, [0, 1, 0, 0], [1, 0, 0, 0], [0] * 4, [0] * 4])
    check("words that differ in one sign, in any place", without_exchanges(words[:2] + ["pa-ra-ta", "pa-ta"]),
          [(("ka", "ra", "?"), True), (("pa", "ra", "ta"), True), (("pa", "ta"), True)])
    check("the labels on their lines", [label(p) for p in (0.0099, 0.01, 0.0499, 0.05)], [HOLD, OPEN, OPEN, NOT_SEEN])
    check("p as it is written", [chance(p) for p in (0.0001, 0.0099, 0.0124, 0.0499, 0.0503, 0.2814)],
          ["0.0001", "0.0099", "0.012", "0.0499", "0.050", "0.28"])
    r761 = r767().R761
    names = [w for k in ("the others", "Greek beyond doubt") for w in r761.linear_b()[f"names of Knossos, {k}"]]
    d = count(r761.in_the_form_of_linear_a(names), {}, deals=499)
    check(f"names of Knossos in the form of Linear A's records, {d['words']} words", [
        d["decides"][q]["label"] for q in QUESTIONS], [HOLD, HOLD])
    d |= {"begin": "-", "end": "-", "for_the_record": for_the_record(d, known), "in_the_paper": in_the_paper(d, known)}
    check("its report without a gap", re.findall(r"[{}]|\bnan\b", "\n".join(results_lines(d, known))), [])
    rng, luck = np.random.default_rng(SEED), {q: 0 for q in QUESTIONS}
    signs = tally(names)
    for _ in range(40):
        for q in QUESTIONS:
            luck[q] += test(dealt(signs, q, rng), q, 199, rng)["label"] == HOLD
    check(f"the same with values dealt anew, 40 times: HOLD for vowels and consonants {[*luck.values()]}, at most 3",
          max(luck.values()) <= 3, True)
    for some, long, short in every_outcome(known):
        check(f"{'; '.join(some)}: {length(long)} and {length(short)} words, at most 120 and 45, no gap",
              (length(long) <= 120, length(short) <= 45, re.findall(r"[{}]|\bnan\b", long + short)), (True, True, []))
    return all(passed)


# ------------------------------------------------------------------------------------------------- the registered run
TITLE = "R775 -- DO THE SOUNDS THAT LINEAR B GIVES THE SIGNS HOLD INSIDE LINEAR A? (registered)"
PINNED = ("analysis/r775_sounds_inside.py", "analysis/r767_two_consonants.py", "analysis/r761_words_and_towns.py",
          "analysis/r767_after_the_run.py", "analysis/r758_clear_readings_alone.py", "analysis/r774_phaistos_disk.py",
          "reports/r775/languages.tsv", "reports/r775/known_cases.json", "data/external/zolden/underdots.tsv",
          "data/corpus_2026_12_25/linear_a_2026_12_25.json", "tests/test_r775_sounds_inside.py")
UNTIL_THE_RUN = ("analysis/r775_sounds_inside_results.txt", "reports/r775/README.md")        # the run changes them


def sha(path: Path) -> str:
    """With line ends LF"""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def pins() -> dict:
    """{file: its hash} as the registration has them; a local file under its name alone"""
    if not REGISTRATION.is_file():
        raise SystemExit(f"R775: the registration is missing (docs/{REGISTRATION.name}); nothing was counted.")
    return dict(re.findall(r"^\| `([^`]+)`(?:, local)? \| `([0-9a-f]{64})` \|$",
                           REGISTRATION.read_text(encoding="utf-8"), re.M))


def utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def registered() -> None:
    """The one run on Linear A"""
    if OUT_JSON.exists():
        raise SystemExit(f"R775: the one run has been made (reports/r775/{OUT_JSON.name}); nothing was counted.")
    begin = utc()
    if begin < NOT_BEFORE:
        raise SystemExit(f"R775: the registration promises that the run is not made before {NOT_BEFORE} UTC; nothing "
                         "was counted.")
    want, pages = pins(), {name: r774().local(name) for name in r774().YOUNGER_PAGES}
    other = [f for f in (*PINNED, *UNTIL_THE_RUN) if not (ROOT / f).is_file() or sha(ROOT / f) != want.get(f)]
    other += [name if path.is_file() else f"{name} (missing: LINA_R736_INPUTS)" for name, path in pages.items()
              if not path.is_file() or sha(path) != want.get(name)]
    if other:
        raise SystemExit(f"R775: not the registered files: {', '.join(other)}; nothing was counted.")
    if not selftest(say=lambda line: None):
        raise SystemExit("R775: the self-test failed; nothing was counted.")
    print(f"R775, the registered run: begin {begin} UTC", flush=True)
    corpus, known = json.loads(CORPUS.read_text("utf-8")), json.loads(KNOWN_JSON.read_text("utf-8"))
    r761 = r767().R761
    doubtful, _ = _load("r775_r758", "analysis/r758_clear_readings_alone.py").align(corpus, r761.table(r761.MARKS))
    missing = _load("r775_after_r767", "analysis/r767_after_the_run.py").MARKS_MISSING
    younger = [tuple("qi" if s == "*21f" else s for s in w) for w in r774().younger(next(iter(pages.values())).parent)]
    d = {"round": "r775", "registered": True, "corpus_sha256": sha(CORPUS), "begin": begin,
         **count(corpus, doubtful, missing, sorted(younger), registered=True), "end": utc()}
    d |= {"for_the_record": for_the_record(d, known), "in_the_paper": in_the_paper(d, known)}
    OUT_JSON.write_bytes(as_json(d).encode("utf-8"))
    OUT_RESULTS.write_bytes(("\n".join(results_lines(d, known)) + "\n").encode("utf-8"))
    print(OUT_RESULTS.read_text("utf-8"))
    print(f"R775, the registered run: end {d['end']} UTC", flush=True)


def main(argv: list) -> None:
    if argv == ["--selftest"]:
        raise SystemExit(0 if selftest() else "R775: the self-test failed")
    if argv[:1] == ["--known-case"] and set(argv[1:]) <= set(PARTS):
        known_case(argv[1:])
    elif argv == ["--registered"]:
        registered()
    else:
        raise SystemExit(BAN)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
