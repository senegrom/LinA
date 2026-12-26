"""
R765 -- WHAT CAN A COUNT OF SOUNDS TELL OF THE LANGUAGE OF ACCOUNTS? (post hoc; nothing is counted on Linear A)
===============================================================================================================

Why. The words of Linear A's accounts are built like the names of 77 Cretan places and not like Greek (R761). Is their
make that of a language that has been proposed for Linear A: Luwian or Hittite, Akkadian or Ugaritic? Two designs were
made for such a count and tried where the answer is known, and the count was given up: it finds a language in lists of
its words that somebody has sorted, but not in accounts as they stand, not even Greek at Knossos. This program makes the
trials. Of Linear A it reads numbers that R761 and r761_after_the_run.py have, and no word. It refuses to hold the 77
places, the names at Knossos that are not surely Greek and the later names of Cretan places (R763) against the four
languages. By this count nobody has held them, or the words of Linear A, against these; they wait for a better test.
Section 61 of docs/REEVALUATION_2026_09.md tells the rest.

WHAT IS READ. From reports/r765/ (its README says where each list comes from): words of Luwian, Hittite, Akkadian,
Ugaritic and alphabetic Greek, spelled as a scribe of Linear B would; the words of 107 languages, all living but Latin,
spelled so too; the words of the accounts of Knossos, Pylos, Mycenae and Thebes; the outcome of the trials that need
lists which are not in the repository. From reports/r761/: Greek words of the accounts, names of persons, the 77 places.
From reports/r763/: later Cretan names, only to refuse them (and names of western Asia Minor for --local). A word of the
accounts counts if it stands somewhere neither beside a break nor erased. It counts once, on one tablet or many; of
words of three signs or more that differ only in the last sign one counts. A sign without a known sound is passed over,
and a word that has no other before its last sign is left out. Editors' doubts are not looked at.

WHAT IS COUNTED. R761's distance: consonants and vowels of the first sign and of the inner signs, without the last sign;
0 for two halves of one list. Before it both lists are LEVELLED, so that no doubt about sounds or spelling decides: w
and j count as plain vowels, q as k, d as t, z as s, e as i (and o as u, as in R761). The RANK of a language is
(1 + n) / (1 + N) in per cent: N living languages that are not related to it, n of them at least as near to the words;
the nearest list of a language counts. It is RECOGNISED if its rank is within 3% and its distance 600 or less; of the
two pairs asked together (Luwian or Hittite, Akkadian or Ugaritic) only the nearer one. These lines are the second
design's. A sample has as many words as Linear A's accounts had in R761, and as long ones (382); of a shorter list all
words are taken. Misread: signs that make up a tenth (a fifth) of the text exchange their sounds (R761).

THE PARTS
1 greek_in_sorted_lists    common words of the tablets, names that are Greek beyond doubt: is it Greek?
2 accounts_as_they_stand   all words of an archive; beside it the two word tables of the repository, which have broken
                           words too and do not mark them
3 by_kind_of_word          the common words and the names of persons, each alone; an archive without its names
4 the_four_languages       one part of a list of words against the rest
5 by_chance                lists of living languages that are not related; how much hangs on the share of the vowel a
6 by_the_rule_of_r761      samples of accounts in Greek by the rule of the registered round, beside Linear A's numbers;
                           also as scribes with other habits of spelling would have written them, always or now and then
7 greek_words_among_names  how many words of a list like Linear A's could be Greek?
8 by_the_consonants_alone  the same distances without the vowels, which no such habit with vowels can touch
9 local_trials             read from local_trials.tsv: other sources, made-up archives, whole tablets, ancient lists

Usage: r765_what_sounds_can_tell.py              some minutes; writes reports/r765/what_sounds_can_tell.json and
                                                 analysis/r765_what_sounds_can_tell_results.txt
       r765_what_sounds_can_tell.py --local      makes local_trials.tsv (some minutes). LINA_R765_LISTS: the folder with
                                                 the lists that are not in the repository; LINA_LINEARB_JS as for R761
       r765_what_sounds_can_tell.py --archives   makes archives.tsv from linearb.xyz (LINA_LINEARB_JS)
       r765_what_sounds_can_tell.py --living     makes living_languages.tsv from NorthEuraLex 0.9 (LINA_NORTHEURALEX)
Standard library only.
"""
from __future__ import annotations

import collections
import csv
import functools
import hashlib
import importlib.util
import json
import math
import os
import random
import statistics
import struct
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r765"
OUT_JSON, LOCAL_TSV = FOLDER / "what_sounds_can_tell.json", FOLDER / "local_trials.tsv"
ARCHIVES_TSV, LIVING_TSV = FOLDER / "archives.tsv", FOLDER / "living_languages.tsv"
OUT_RESULTS = ROOT / "analysis" / "r765_what_sounds_can_tell_results.txt"
ZOLDEN = ROOT / "data" / "external" / "zolden"
TRIALS, LOCAL_TRIALS = 300, 300                                                                      # for each case
WITHIN, NEAR = 0.03, 600                                                          # the lines of the second design


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R761 = _load("r765_r761", "analysis/r761_words_and_towns.py")      # the sounds, the lists of the tablets, the damage
BLOCKS, SIZE = R761.BLOCKS, sum(R761.LENGTHS.values())
GREEK, ANATOLIAN, SEMITIC = "Greek", "Luwian or Hittite", "Akkadian or Ugaritic"
LISTS = {GREEK: ("greek_words_cited_from_homer",), ANATOLIAN: ("luwian_words", "hittite_words"),
         SEMITIC: ("akkadian_words", "ugaritic_words")}
RELATED = {GREEK: "Indo-European", ANATOLIAN: "Indo-European", SEMITIC: "Afro-Asiatic"}      # living, and so no rivals
WAYS = ("way_k", "way_0")                                                   # the hooked h as k, or not written
STATES = {"as it is": 0.0, "a tenth misread": 0.1}
ARCHIVES = {"Knossos": ("KN",), "Pylos": ("PY",), "Mycenae and Thebes": ("MY", "TH")}
FULL_NAME = {"KN": "Knossos", "PY": "Pylos", "MY": "Mycenae", "TH": "Thebes"}

# ---------------------------------------------------------------------------------------------------------- the count
LEVEL = {"w": "", "j": "", "q": "k", "d": "t", "z": "s", "e": "i"}
TO_ROW = [R761.ROWS.index(LEVEL.get(c, c)) for c in R761.ROWS]
TO_VOWEL = [R761.VOWELS[LEVEL.get(v, v)] for v in "aeiu"]


def cells(word: str, levelled: bool = True) -> tuple:
    """The places of a word in R761's four tables: a consonant and a vowel for each sign but the last."""
    if not levelled:
        return R761.cells.__wrapped__(word)
    sounds = [(i, R761.sound(sign)) for i, sign in enumerate(word.split("-")[:-1])]
    return tuple(x for i, s in sounds if s for x in (TO_ROW[s[0]] + 13 * (i > 0), 26 + TO_VOWEL[s[1]] + 4 * (i > 0)))


@functools.lru_cache(1 << 17)
def packed(word: str, levelled: bool = True) -> int:
    """A word as one large number, with 32 bits for each thing that is added up over a list: its counts at the 34 places
    of the tables, the squares of these, and the squares of its numbers of signs in the four tables. 0: no sound."""
    own = cells(word, levelled)
    x = [own.count(c) for c in range(34)]
    x += [*(k * k for k in x), *(sum(x[i:j]) ** 2 for i, j in BLOCKS)]
    return sum(k << 32 * i for i, k in enumerate(x))


def once(words) -> list:
    """Each word once, of words of three signs or more that differ only in the last sign one, none without a sound."""
    return [w for w in R761.once({w: set() for w in words if w}) if packed(w)]


def f(x: float) -> float:
    return 2 * (x + 0.25) * math.log(x + 0.25)


def h(x: float) -> float:
    return 2 * x * math.log(x)


LOW, STEPS = math.log(1e-3), 1500
STEP = (math.log(3000) - LOW) / STEPS


def _more_than_at_the_mean() -> list:
    """For a count that scatters like a Poisson number with the mean m: how much the mean of f(count) lies above f(m),
    divided by m; for means from 0.001 to 3000 in equal steps of their logarithm."""
    out = []
    for m in (math.exp(LOW + STEP * i) for i in range(STEPS + 2)):
        if m > 400:
            out.append((1 + 1 / (6 * m)) / m)
            continue
        p, mean = math.exp(-m), 0.0
        for k in range(int(m + 12 * math.sqrt(m) + 25)):
            mean += p * f(k)
            p *= m / (k + 1)
        out.append((mean - f(m)) / m)
    return out


MORE, NONE = _more_than_at_the_mean(), 2 * f(0)


def more(log_of_m: float) -> float:
    x = (log_of_m - LOW) / STEP
    i = int(x)
    return MORE[0] if x <= 0 else math.exp(-log_of_m) if i > STEPS else MORE[i] + (MORE[i + 1] - MORE[i]) * (x - i)


class Counted:
    """What the distance needs of a list: the number of its words and the sums of what packed() has of them."""

    def __init__(self, words, levelled: bool = True):
        some = [x for x in (packed(w, levelled) for w in words) if x]
        sums = struct.unpack("<72I", sum(some).to_bytes(288, "little"))
        self.n, self.sum, self.square, self.signs = len(some), sums[:34], sums[34:68], sums[68:]
        self.size = [sum(self.sum[i:j]) for i, j in BLOCKS]
        self.own = [sum(map(f, self.sum[i:j])) - h(s + (j - i) / 4) for s, (i, j) in zip(self.size, BLOCKS)]


ALL, CONSONANTS = range(4), range(2)                                                         # of R761's four tables


def distance(a: Counted, b: Counted, tables: range = ALL) -> float:
    """R761's distance, 1000 (G - G0) (1/n + 1/m). G0, the mean of the misfit G when the words are dealt anew between
    the lists, comes from a formula here and not from dealing: a count that has the sum t and the sum of squares q in
    both lists together has the mean n t / (n + m) in the list of n words and the variance n m (q - t t / (n + m)) /
    ((n + m) (n + m - 1)); its f lies above that of the mean as a Poisson number's does, times the ratio of the two."""
    size = a.n + b.n
    p, q, k = a.n / size, b.n / size, a.n * b.n / (size * (size - 1))
    g, log_p, log_q = 0.0, math.log(p), math.log(q)
    for n in tables:
        i, j = BLOCKS[n]
        g += a.own[n] + b.own[n]
        for s, t, u, v in zip(a.sum[i:j], b.sum[i:j], a.square[i:j], b.square[i:j]):
            both = s + t
            if both:
                x, y, log_t = both * p + 0.25, both * q + 0.25, math.log(both)
                g -= (2 * (x * math.log(x) + y * math.log(y))                                      # f of the two means
                      + k * (u + v - both * both / size) * (more(log_t + log_p) + more(log_t + log_q)))
            else:
                g -= NONE
        both = a.size[n] + b.size[n]
        x, y = both * p + (j - i) / 4, both * q + (j - i) / 4
        spread = k * (a.signs[n] + b.signs[n] - both * both / size)
        g += h(x) + h(y) + spread / x + spread / y
    return 1000 * g * (1 / a.n + 1 / b.n)


# ---------------------------------------------------------------------------------------------------------- the lists
def table(path: Path) -> list:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader((x for x in file if not x.startswith("#")), delimiter="\t", quoting=csv.QUOTE_NONE))


def ways(rows: list) -> dict:
    """{way of spelling: the words that count}; alphabetic Greek has one way."""
    return {way: once({r.get(way) or "" for r in rows}) for way in (WAYS if WAYS[0] in rows[0] else ("written",))}


@functools.lru_cache(None)
def rows_of(name: str) -> list:
    return table(FOLDER / f"{name}.tsv")


@functools.lru_cache(None)
def in_all_ways(*names: str) -> tuple:
    return tuple(words for name in names for words in ways(rows_of(name)).values())


@functools.lru_cache(None)
def asked(*questions: str) -> dict:
    """{question: its lists in all their ways, counted}"""
    return {q: [Counted(words) for words in in_all_ways(*LISTS[q])] for q in questions}


@functools.lru_cache(None)
def linear_b() -> dict:
    return R761.linear_b()


def words_at(archive: str) -> set:
    """All words that stand whole on a tablet of the archive."""
    return {r["word"] for r in rows_of("archives") if set(r["sites"].split(",")) & set(ARCHIVES[archive])}


@functools.lru_cache(None)
def living() -> dict:
    """{language: (family, its nouns and its other words, each in both ways)}, without Modern Greek"""
    found, out = collections.defaultdict(dict), {}
    for r in table(LIVING_TSV):
        pairs = [(w.split("/") * 2)[:2] for w in r["words"].split(" ")]
        found[r["language"], r["family"]][r["kind"]] = [{pair[i] for pair in pairs} for i in (0, 1)]
    for (name, family), x in found.items():
        if name != "Modern Greek":
            others = [a - b for a, b in zip(x["other words"], x["nouns"])]
            out[name] = family, {"nouns": [once(w) for w in x["nouns"]], "other words": [once(w) for w in others]}
    return out


@functools.lru_cache(None)
def rivals() -> list:
    """[(family, the lists of one living language, counted)]"""
    return [(family, [Counted(w) for w in {tuple(w) for some in x.values() for w in some}])
            for family, x in living().values()]


@functools.lru_cache(None)
def unseen() -> frozenset:
    """What nobody has held against the four languages by this count. (Linear A's words belong to it too; they are not
    read here, and the guard would not know them.)"""
    later = R761.table(ROOT / "reports" / "r763" / "lists_by_region.tsv")
    return frozenset([*linear_b()["towns"], *linear_b()["names of Knossos, the others"],
                      *(r["written"] for r in later if r["region"] == "Crete")])


# ------------------------------------------------------------------------------------------ the rank and what it gives
def ranked(words, lists: dict, own: str = "") -> dict:
    """{question: (its rank as a share, its distance)} for some words. `lists`: {question: its lists, counted}; `own`:
    the living family of the words themselves, which is no rival."""
    if set(lists) - {GREEK} and 4 * sum(w in unseen() for w in words) > len(words):
        raise SystemExit("R765: these words stay unseen against Luwian, Hittite, Akkadian and Ugaritic.")
    mine = Counted(words)
    far = {q: min(distance(mine, x) for x in some) for q, some in lists.items()}
    near, every = collections.Counter(), collections.Counter()
    for family, some in rivals():
        of = [q for q in far if family not in (RELATED.get(q), own)]
        d = min(distance(mine, x) for x in some) if of else 0
        for q in of:
            every[q] += 1
            near[q] += d <= far[q]
    return {q: ((1 + near[q]) / (1 + every[q]), d) for q, d in far.items()}


def recognised(found: dict) -> str | None:
    """The question that is recognised: within the lines, and of several only the nearest."""
    ok = [q for q, (rank, far) in found.items() if rank <= WITHIN and far <= NEAR]
    return min(ok, key=lambda q: found[q][1]) if ok else None


def rates(found: list, q: str) -> dict:
    """What became of the trials, in per cent: the question q recognised; the other pair recognised in its stead; the
    rank within 10% and beyond 50%. The middle rank; the lowest, the middle and the highest distance."""
    n, which = len(found), [recognised(x) for x in found]
    rank, far = (sorted(x[q][i] for x in found) for i in (0, 1))
    share = lambda hits: round(100 * sum(hits) / n)
    other = {"the other pair": share(x not in (q, None) for x in which)} if len(found[0]) > 1 else {}
    return {"trials": n, "recognised": share(x == q for x in which), **other,
            "within 10%": share(x <= 0.1 for x in rank), "beyond 50%": share(x > 0.5 for x in rank),
            "rank": round(100 * rank[n // 2], 1), "distance": [round(far[i]) for i in (0, n // 2, -1)]}


def sample(words: list, rng: random.Random, misread: float = 0.0) -> list:
    some = R761.drawn(words, R761.LENGTHS, rng) if len(words) > SIZE else list(words)
    return R761.misread(some, misread, rng) if misread else some


def against_greek(words: list, rng: random.Random, times: int, lists: dict | None = None) -> dict:
    """The whole list, and samples of it. (A list that is not longer than a sample gives one case as it is.)"""
    lists = lists or asked(GREEK)
    rank, far = ranked(words, lists)[GREEK]
    out = {"words": len(words), "whole list": {"rank": round(100 * rank, 1), "distance": round(far)}}
    for state, share in STATES.items():
        n = times if share or len(words) > SIZE else 1
        out[state] = rates([ranked(sample(words, rng, share), lists) for _ in range(n)], GREEK)
    return out


# --------------------------------------------------------------------------------------------------------- parts 1 to 3
SORTED = {"common words of the accounts": "words", "names at Pylos, Greek beyond doubt": "names",
          "names at Knossos, Greek beyond doubt": "names of Knossos, Greek beyond doubt"}


def greek_in_sorted_lists(rng: random.Random, times: int, lists: dict | None = None) -> dict:
    return {name: against_greek(once(linear_b()[key]), rng, times, lists) for name, key in SORTED.items()}


def accounts_as_they_stand(rng: random.Random, times: int) -> dict:
    """The three archives get three times as many trials as other cases: what the round says hangs on them."""
    out = {name: against_greek(once(words_at(name)), rng, 3 * times) for name in ARCHIVES}
    for file in ("lb_lexicon.tsv", "lb2_lexicon.tsv"):                   # one has the letters of a site, one its name
        rows = R761.table(ZOLDEN / file)
        for name, sites in ARCHIVES.items():
            here = {*sites, *(FULL_NAME[s] for s in sites)}
            words = {r["word"] for r in rows if here & set(r["sites"].split(","))}
            out[f"{name}, by {file}"] = {"words that are not whole in archives.tsv": len(words - words_at(name)),
                                         "words that archives.tsv alone has": len(words_at(name) - words),
                                         **against_greek(once(words), rng, times // 2)}
    return out


HUNDRED = {2: 28, 3: 44, 4: 21, 5: 7}                                                   # words in Linear A's lengths


def by_kind_of_word(rng: random.Random, times: int) -> dict:
    """The kinds are those of R761's lists. The names of persons are all of the place, Greek or not; as R761 has them,
    without an ending."""
    lists, out = linear_b(), {}
    for name, greek, places in (("Knossos", "names of Knossos, Greek beyond doubt", "towns"),
                                ("Pylos", "names", "places on the tablets of Pylos")):
        common = once(words_at(name) & set(lists["words"]))
        persons = {*lists[greek], *lists[f"names of {name}, the others"]}
        for kind, words in (("common words", common), ("names of persons", once(persons))):
            rank, far = ranked(words, asked(GREEK))[GREEK]
            out[f"{name}, {kind}"] = {"words": len(words), "of all words": len(once(words_at(name))),
                                      "rank": round(100 * rank, 1), "distance": round(far)}
        out[f"{name}, a hundred common words by lot"] = rates(
            [ranked(R761.drawn(common, HUNDRED, rng), asked(GREEK)) for _ in range(times)], GREEK)
        out[f"{name}, all words but the names of persons and places"] = against_greek(
            once(words_at(name) - persons - set(lists[places])), rng, times)
    return out


# -------------------------------------------------------------------------------------------------------------- part 4
def tried(q: str, make, times: int, rng: random.Random, misread: float = 0.0) -> dict:
    """`make` gives words of a language of the pair q and the lists they are held against, from which these words are
    taken out. The other pair is asked beside it, with its whole lists."""
    found = []
    for _ in range(times):
        words, lists = make(rng)
        here = set(words)
        found.append(ranked(sample(words, rng, misread), {
            **asked(ANATOLIAN, SEMITIC), q: [Counted([w for w in some if w not in here]) for some in lists]}))
    return rates(found, q)


def halves(name: str, sister: str):
    """One half of a list, spelled in one of the two ways, against the other half in both and the sister's list."""
    def make(rng: random.Random) -> tuple:
        rows = rng.sample(rows_of(name), len(rows_of(name)))
        k = len(rows) // 2
        return ways(rows[:k])[rng.choice(WAYS)], [*ways(rows[k:]).values(), *in_all_ways(sister)]
    return make


def luwian_in_hittite_texts(rng: random.Random) -> tuple:
    marked = lambda x: ways([r for r in rows_of("luwian_words") if r["in_hittite_texts"] == x])
    return marked("yes")[rng.choice(WAYS)], [*marked("").values(), *in_all_ways("hittite_words")]


def cases() -> list:
    """[(pair, name of the case, how it is made)], from the lists of the repository alone"""
    return [(ANATOLIAN, "Luwian words found in Hittite texts, against the others", luwian_in_hittite_texts),
            *((q, f"{one.split('_')[0].capitalize()} words, one half against the other", halves(one, other))
              for q in (ANATOLIAN, SEMITIC) for one, other in (LISTS[q], LISTS[q][::-1]))]


def the_four_languages(rng: random.Random, times: int) -> dict:
    return {f"{q}: {name}": {state: tried(q, make, times, rng, share) for state, share in STATES.items()}
            for q, name, make in cases()}


# -------------------------------------------------------------------------------------------------------------- part 5
def share_of_a(words) -> float:
    """The share of a among the vowels that count (e with i, o with u)."""
    x = Counted(words).sum
    return (x[26] + x[30]) / sum(x[26:])


def by_chance(rng: random.Random, times: int) -> dict:
    """Every list of 150 words or more of a living language in the place of the accounts: is it taken for a language to
    which it is not related? Its own family is no rival. (Greek is asked alone, the two pairs together, as above.)"""
    found = collections.defaultdict(list)
    for name, (family, x) in living().items():
        for questions in ((ANATOLIAN, SEMITIC), (GREEK,)):
            lists = {q: some for q, some in asked(*questions).items() if RELATED[q] != family}
            for kind, (words, _) in x.items():
                if lists and len(words) >= 150:
                    draws = [ranked(sample(words, rng), lists, family)
                             for _ in range(times if len(words) > SIZE else 1)]
                    for q in lists:
                        rank, hits = (statistics.median(d[q][0] for d in draws), sum(recognised(d) == q for d in draws))
                        found[q].append((f"{name}, {kind}", share_of_a(words), rank, hits / len(draws)))
    out = {q: {"lists": len(some), "recognised": round(100 * statistics.mean(x[3] for x in some), 1),
               "beyond 50%": round(100 * sum(x[2] > 0.5 for x in some) / len(some)),
               "which": [x[0] for x in some if x[3]],
               "with a in 45% of the vowels or more": sum(x[1] >= 0.45 for x in some),
               "recognised of these": sum(x[3] > 0 for x in some if x[1] >= 0.45),
               "rank correlation of the share of a with the rank": round(
                   statistics.correlation([x[1] for x in some], [x[2] for x in some], method="ranked"), 2)}
           for q, some in found.items()}
    out["share of a"] = {name: round(100 * share_of_a(in_all_ways(name)[0])) for q in LISTS for name in LISTS[q]}
    return out


# -------------------------------------------------------------------------------------------------------- parts 6 to 8
AGAINST = ("Cretan places", "Greek words", "Greek names")                                 # R761's lists, in its order


def linear_a() -> dict:
    """The three distances of Linear A's words, as R761 has published them."""
    d = json.loads((ROOT / "reports" / "r761" / "words_and_towns.json").read_text(encoding="utf-8"))["decides"]
    return dict(zip(AGAINST, (d["towns"], d["greek_words"], d["greek_names"])))


def written(word: str, instead: dict) -> str:
    out = []
    for sign in word.split("-"):
        s = R761.sound(sign)
        out.append(sign if s is None else "".join(instead.get(x, x) for x in (R761.ROWS[s[0]], "aeiu"[s[1]])))
    return "-".join(out)


def now_and_then(words: list, habit: dict, rng: random.Random) -> list:
    """The words as somebody would write them who gives a sign another vowel now and then: `habit` has for a vowel the
    other one and the chance of it."""
    def one(sign: str) -> str:
        m = R761.SOUND.fullmatch(R761.OTHER_SIGNS.get(sign, sign))
        other, chance = habit.get(m[2], ("", 0)) if m else ("", 0)
        return m[1] + other if rng.random() < chance else sign
    return ["-".join(map(one, w.split("-"))) for w in words]


def by_r761(words, front: list | None = None, tables: range = ALL, levelled: bool = False) -> list:
    """R761's distances (nothing levelled, unless asked for) to the 77 places, to Greek words and to Greek names; words
    that stand in one of these lists are taken out of it. `front`: the words as a scribe with other habits would have
    written them."""
    here = set(words)
    mine = Counted(front or words, levelled)
    return [round(distance(mine, Counted([w for w in linear_b()[name] if w not in here], levelled), tables))
            for name in R761.DECIDE]


def three(found: list) -> dict:
    """The lowest, the middle and the highest of each distance."""
    return {"trials": len(found), **{name: [min(x), sorted(x)[len(x) // 2], max(x)]
                                     for name, x in zip(AGAINST, zip(*found))}}


def told(found: list) -> dict:
    """The distances; how many of 100 lists get the label of Linear A's words; how many lie as far from Greek words and
    from Greek names as these do; and how many do so and are near the places, as these are."""
    share = lambda hits: round(100 * sum(hits) / len(found), 1)
    _, words, names = linear_a().values()
    return {**three(found), "one kind with the places": share(R761.label(*d) == R761.ONE for d in found),
            "as far from Greek as Linear A": share(d[1] >= words and d[2] >= names for d in found),
            "and within 600 of the places": share(d[0] <= R761.NEAR and d[1] >= words and d[2] >= names for d in found)}


HABITS = {"e written as i": {"e": "i"}, "w, j not written, q as k": {"w": "", "j": "", "q": "k"},
          "d written as t, z as s": {"d": "t", "z": "s"}}
# (o written as u does not show, since R761 has the two in one row)
NOW_AND_THEN = {"half of the e written as i": {"e": ("i", 0.5)}, "seven of ten e written as i": {"e": ("i", 0.7)},
                "half of the e written as i, half of the o as a": {"e": ("i", 0.5), "o": ("a", 0.5)},
                "seven of ten e written as i, seven of ten o as a": {"e": ("i", 0.7), "o": ("a", 0.7)}}


def share_of(vowel: str, words) -> float:
    """The share of a vowel among those before the last sign, in per cent."""
    signs = [R761.SOUND.fullmatch(R761.OTHER_SIGNS.get(s, s)) for w in words for s in w.split("-")[:-1]]
    vowels = [m[2] for m in signs if m]
    return round(100 * vowels.count(vowel) / len(vowels), 1)


def by_the_rule_of_r761(rng: random.Random, times: int) -> dict:
    out = {"Linear A's accounts (R761, registered)": linear_a()}
    of_the_lists = {w for name in R761.DECIDE for w in linear_b()[name]}
    for name in ("Knossos", "Pylos"):
        words = once(words_at(name))
        for state, share in {"as they stand": 0.0, "a tenth misread": 0.1, "a fifth misread": 0.2}.items():
            out[f"{name}, {state}"] = told([by_r761(sample(words, rng, share)) for _ in range(times)])
        left = [w for w in words if w not in of_the_lists]                             # as R761 did it for Linear A
        out[f"{name}, without the words of the three lists"] = told([by_r761(sample(left, rng)) for _ in range(times)])
        for habit, instead in HABITS.items():
            some = [sample(words, rng) for _ in range(times)]
            out[f"{name}, {habit}"] = told([by_r761(x, [written(w, instead) for w in x]) for x in some])
    for name in ("Knossos", "Pylos"):
        words = once(words_at(name))
        for habit, other in NOW_AND_THEN.items():
            some = [sample(words, rng) for _ in range(times)]
            out[f"{name}, {habit}"] = told([by_r761(x, now_and_then(x, other, rng)) for x in some])
    out["e and o among the vowels before the last sign"] = {
        name: [share_of(vowel, once(words)) for vowel in "eo"]
        for name, words in (("Knossos", words_at("Knossos")), ("the 77 places", linear_b()["towns"]))}
    return out


def greek_and_made_up(n: int, rng: random.Random) -> list:
    """A list of Linear A's size: n common Greek words of the accounts, the rest made up with the signs of the 77 places
    (R761's recombined())."""
    return rng.sample(linear_b()["words"], n) + rng.sample(R761.recombined(linear_b()["towns"], rng), SIZE - n)


def greek_words_among_names(rng: random.Random, times: int) -> dict:
    """Many names at Knossos are Greek themselves. So: lists of which a share are common Greek words and the rest built
    like the places, and the same with names of Knossos that are not surely Greek. One share is that of Knossos itself.
    Three times as many trials as elsewhere, since rare cases decide."""
    lists, out, knossos = linear_b(), {}, words_at("Knossos")
    its_own = len(once(knossos & set(lists["words"]))) / len(once(knossos))                               # 173 of 1,291
    for share in (0, 0.1, its_own, 0.2, 0.3):
        n = round(share * SIZE)
        for name, some in (("built like the places", lambda: greek_and_made_up(n, rng)),
                           ("names of Knossos, not surely Greek", lambda: rng.sample(lists["words"], n) + rng.sample(
                               lists["names of Knossos, the others"], SIZE - n))):
            out[f"{round(100 * share)}% Greek words, the rest {name}"] = told(
                [by_r761(some()) for _ in range(3 * times)])
    return out


def by_the_consonants_alone(rng: random.Random, times: int) -> dict:
    """R761's distances over the two tables of consonants; those of Linear A's words are made by r761_after_the_run.py
    and read from its report."""
    out, by = {}, lambda some: three([by_r761(some(), None, CONSONANTS) for _ in range(times)])
    for name in ("Knossos", "Pylos"):
        words = once(words_at(name))
        for state, share in {"as they stand": 0.0, "a fifth misread": 0.2}.items():
            out[f"{name}, {state}"] = by(lambda: sample(words, rng, share))
    for share in (0, 0.1, 0.2):
        out[f"{round(100 * share)}% Greek words, the rest built like the places"] = by(
            lambda: greek_and_made_up(round(share * SIZE), rng))
    words = once(words_at("Knossos"))
    out["Knossos, as they stand; w, j, q, d and z levelled"] = three(
        [by_r761(sample(words, rng), None, CONSONANTS, True) for _ in range(times)])
    after = json.loads((ROOT / "reports/r761/after_the_run.json").read_text(encoding="utf-8"))["by_one_half"]
    for name, state in (("Linear A's accounts (R761, after its run)", ""),
                        ("Linear A's accounts; w, j, q, d and z levelled", ", w, j, q, d and z levelled")):
        out[name] = dict(zip(AGAINST, after[f"the consonants alone{state}"].values()))
    return out


# --------------------------------------------------------------------------------------------- part 9: the local trials
LOCAL_HEAD = """\
# Trials of R765 that need lists which are not in the repository; made by analysis/r765_what_sounds_can_tell.py with
# --local. Known languages and the tablets of Linear B only. part: what was tried. list: what stood in the place of the
# accounts. asked: against which language or pair of languages. trials: how many lists were drawn (1: the whole list).
# recognised, other_pair (the other pair recognised instead), within_10, beyond_50 (the rank): per cent of the trials.
# rank: the middle one, in per cent. nearest, distance, farthest: lowest, middle and highest distance. The rows of the
# part "R761's rule" have its distance to one list each; recognised says there how many got the label of Linear A's
# words. The README of this folder names the lists and says why they are not here."""
COLUMNS = ("part", "list", "state", "asked", "words", "trials", "recognised", "other_pair", "within_10", "beyond_50",
           "rank", "nearest", "distance", "farthest")
SCRIBES = "Luwian as the scribes wrote it, against headwords of other words"
HITTITE = "Hittite words of another dictionary"
SECOND = "Akkadian words of the second millennium, against those of the first"
INFLECTED = "Akkadian as the texts inflect it, against other words"
# {list: (its file, the pair to which its language is related)}; each in both ways of spelling
ANCIENT = {"Hebrew words": ("hebrew_words", SEMITIC), "Hebrew names of persons": ("hebrew_names_of_persons", SEMITIC),
           "Hebrew names of places": ("hebrew_names_of_places", SEMITIC), "Eblaite words": ("eblaite_words", SEMITIC),
           "Akkadian words of the first millennium": ("akkadian_words_1st_millennium", SEMITIC),
           "Akkadian names of persons": ("akkadian_names_of_persons", SEMITIC),
           "names of persons in Hittite texts": ("names_in_hittite_texts", ANATOLIAN),
           "Lycian words": ("lycian_words", ANATOLIAN), "Lycian names": ("lycian_names", ANATOLIAN),
           "Old Persian words": ("old_persian_words", ANATOLIAN), "Old Persian names": ("old_persian_names", ANATOLIAN),
           "Sumerian words": ("sumerian_words", ""), "Sumerian words, second source": ("sumerian_words_wiktionary", ""),
           "Hurrian words": ("hurrian_words_oracc", ""),
           "Hurrian words, second source": ("hurrian_words_palaeolexicon", ""),
           "Urartian words": ("urartian_words", ""), "Hattic words": ("hattic_words", ""),
           "Etruscan words": ("etruscan_words", ""), "Etruscan names": ("etruscan_names", "")}


def local_cases(folder: Path) -> tuple:
    """The other sources: [(pair, name, how it is made)], and {name of a local list: its words in both ways}"""
    rows = {path.stem: table(path) for path in sorted(folder.glob("*.tsv"))}
    own = {name: ways(r) for name, r in rows.items()}

    def in_the_texts(name: str, dictionary: str, sister: str):
        """One form for each word of one half of the headwords, as it stands in the texts, against the dictionary
        without these words and their forms."""
        forms = collections.defaultdict(list)
        for r in rows[name]:
            forms[r["gloss"]].append(r)

        def make(rng: random.Random) -> tuple:
            some, way = rng.sample(sorted(forms), len(forms) // 2), rng.choice(WAYS)
            gone = {r[k] for x in some for r in forms[x] for k in (*WAYS, "head_k", "head_0")}
            return (once({rng.choice(forms[x])[way] for x in some}),
                    [*([w for w in words if w not in gone] for words in in_all_ways(dictionary)), *in_all_ways(sister)])
        return make

    second = ways(rows_of("akkadian_words"))
    return [(ANATOLIAN, SCRIBES, in_the_texts("luwian_forms_as_written", "luwian_words", "hittite_words")),
            (ANATOLIAN, HITTITE, lambda rng: (own["hittite_words_wiktionary"][rng.choice(WAYS)],
                                              in_all_ways(*LISTS[ANATOLIAN]))),
            (SEMITIC, SECOND, lambda rng: (second[rng.choice(WAYS)], [*own["akkadian_words_1st_millennium"].values(),
                                                                      *in_all_ways("ugaritic_words")])),
            (SEMITIC, INFLECTED, in_the_texts("akkadian_forms_in_the_texts", "akkadian_words", "ugaritic_words"))], own


def with_names(make, names: dict, share: float):
    """A made-up archive: `share` of its words are names, the rest words of the language. All words that `make` gives
    are taken out of the lists, not only those that come into the archive."""
    def made(rng: random.Random) -> tuple:
        words, lists = make(rng)
        every, own = set(words), sample(words, rng)
        others = [w for w in names[rng.choice(WAYS)] if w not in every]
        size = min(SIZE, round(len(own) / (1 - share)))
        n = round(size * (1 - share))
        return (rng.sample(own, n) + rng.sample(others, min(len(others), size - n)),
                [[w for w in some if w not in every] for some in lists])
    return made


def whole(m, documents: list) -> set:
    return {w for w, at in m.occurrences(documents).items() if any(unbroken for _, unbroken, _ in at)}


def tablets(m, documents: list) -> list:
    """[(the words that stand whole on a tablet, those of them before its first number)]"""
    out = []
    for doc in documents:
        words, tokens = whole(m, [doc]), [x for line in doc[2] for x in line]
        first = next((i for i, x in enumerate(tokens) if x.isdigit()), len(tokens))
        if words:
            out.append((words, words & set(tokens[:first])))
    return out


def by_tablets(some: list, rng: random.Random) -> dict:
    """Whole tablets by lot until they have as many words as Linear A's accounts: all their words, and those that rules
    without any knowledge of the language would pick out."""
    on, first = collections.Counter(), set()
    for words, head in rng.sample(some, len(some)):
        on.update(words)
        first |= head
        if len(on) >= SIZE and len(once(on)) >= SIZE:
            break
    every = once(on)
    return {"all their words": rng.sample(every, SIZE) if len(every) > SIZE else every,
            "words on two tablets or more": once(w for w in on if on[w] > 1),
            "words before the first number": once(first)}


def on_tablets(times: int, add) -> list:
    """Whole tablets by lot: against Greek, and by R761's rule."""
    m, rows = _load("r765_r761_lists", "analysis/r761_linear_b_lists.py"), []
    documents = m.documents(m.folder_of_the_files())
    for code in ("KN", "PY"):
        some = tablets(m, [d for d in documents if d[0] == code])
        for state, share in {"as they stand": 0.0, "a tenth misread": 0.1, "a fifth misread": 0.2}.items():
            rng = random.Random(f"765/tablets/{code}/{state}")
            drawn = [by_tablets(some, rng) for _ in range(times)]
            read = lambda words: R761.misread(words, share, rng) if share else words
            for which in ("all their words",) if share else tuple(drawn[0]):
                lists = [read(x[which]) for x in drawn]
                add("whole tablets by lot", f"{FULL_NAME[code]}, {which}", state, GREEK,
                    sorted(map(len, lists))[times // 2], rates([ranked(words, asked(GREEK)) for words in lists], GREEK))
            found = told([by_r761(read(x["all their words"])) for x in drawn])
            rows += [["R761's rule, whole tablets by lot", FULL_NAME[code], state, name, SIZE, times,
                      found["one kind with the places"], "", "", "", "", *found[name]] for name in AGAINST]
    return rows


def local_rows(folder: Path, times: int) -> list:
    """The rows of local_trials.tsv. Each has a random generator of its own, so that none hangs on the others."""
    out = []

    def add(part: str, name: str, state: str, q: str, words: int, x: dict) -> None:
        out.append([part, name, state, q, words, x["trials"], x["recognised"], x.get("the other pair", ""),
                    x["within 10%"], x["beyond 50%"], x["rank"], *x["distance"]])

    def in_both_states(part: str, some: list) -> None:
        for q, name, make in some:
            for state, share in STATES.items():
                rng = random.Random(f"765/{part}/{name}/{state}")
                add(part, name, state, q, min(SIZE, len(make(rng)[0])), tried(q, make, times, rng, share))

    others, own = local_cases(folder)
    in_both_states("words of the language", cases() + others)
    make = {name: make for _, name, make in cases() + others}
    names = {"names of Hittite texts": own["names_in_hittite_texts"],
             "Akkadian names": own["akkadian_names_of_persons"], "Hebrew names": own["hebrew_names_of_persons"]}
    in_both_states("made-up archives, three quarters names of persons", [
        (q, f"{name.split(',')[0]}; {people}", with_names(make[name], names[people], 0.75)) for q, name, people in (
            (ANATOLIAN, SCRIBES, "names of Hittite texts"), (ANATOLIAN, HITTITE, "names of Hittite texts"),
            (SEMITIC, SECOND, "Akkadian names"), (SEMITIC, INFLECTED, "Akkadian names"),
            (SEMITIC, "Ugaritic words, one half against the other", "Hebrew names"))])
    in_both_states("names of persons alone", [
        (q, people, lambda rng, q=q, people=people: (names[people][rng.choice(WAYS)], in_all_ways(*LISTS[q])))
        for q, people in zip((ANATOLIAN, SEMITIC, SEMITIC), names)])
    west = {r["region"] for r in R761.table(ROOT / "reports" / "r763" / "regions.tsv") if "Asia Minor" in r["group"]}
    there = once(r["written"] for r in R761.table(ROOT / "reports" / "r763" / "lists_by_region.tsv")
                 if r["region"] in west)
    in_both_states("made-up archives, four fifths names of places of western Asia Minor", [
        (q, name.split(",")[0], with_names(make[name], dict.fromkeys(WAYS, there), 0.8)) for q, name in (
            (ANATOLIAN, SCRIBES), (ANATOLIAN, HITTITE), (SEMITIC, SECOND), (SEMITIC, INFLECTED))])
    for name, (file, _) in ANCIENT.items():
        rng = random.Random(f"765/ancient/{name}")
        found = [ranked(sample(words, rng), asked(ANATOLIAN, SEMITIC)) for words in own[file].values()
                 for _ in range(max(1, times // 15) if len(words) > SIZE else 1)]
        for q in (ANATOLIAN, SEMITIC):
            add("ancient lists", name, "as it is", q, max(map(len, own[file].values())), rates(found, q))
    dictionary = {GREEK: [Counted(own["greek_words_of_the_whole_dictionary"]["written"])]}
    for name, x in greek_in_sorted_lists(random.Random("765/dictionary"), times, dictionary).items():
        for state in STATES:
            add("Greek, against the whole dictionary", name, state, GREEK, min(SIZE, x["words"]), x[state])
    return out + on_tablets(times, add)


def local_trials() -> dict:
    """What the table says, for the report: {part: {list, state, language: its numbers}}; and the means for each
    pair."""
    out, mean = collections.defaultdict(dict), collections.defaultdict(list)
    for r in table(LOCAL_TSV):
        number = {k: float(r[k]) if "." in r[k] else int(r[k]) for k in COLUMNS[4:] if r[k]}
        out[r["part"]][f"{r['list']}; {r['state']}; {r['asked']}"] = number
        if r["part"].startswith(("words of", "made-up")):
            mean[r["part"], r["asked"], r["state"]].append(number["recognised"])
    out["means over the lists"] = {"; ".join(k): {"recognised": round(statistics.mean(v)), "from": min(v), "to": max(v),
                                                  "lists": len(v)} for k, v in mean.items()}
    for q in (ANATOLIAN, SEMITIC):
        rate = {name: out["ancient lists"][f"{name}; as it is; {q}"]["recognised"] for name, (_, kin) in ANCIENT.items()
                if kin != q}
        out["means over the lists"][f"ancient lists that are not related; {q}"] = {
            "recognised": round(statistics.mean(rate.values())), "lists": len(rate),
            "which": [name for name, x in rate.items() if x]}
    return dict(out)


# -------------------------------------------------------------------------------------- the two tables made from others
ARCHIVES_HEAD = """\
# The words of the accounts of Knossos (KN), Pylos (PY), Mycenae (MY) and Thebes (TH), for R765: every word that
# stands at least once neither beside a break nor erased. Made by analysis/r765_what_sounds_can_tell.py --archives from
# the digital texts of linearb.xyz (commit 84e0b00). Words alone: no text, no tablet, no gloss.
word\tsites"""
LIVING_HEAD = """\
# The words of 107 languages, all living but Latin, for R765, spelled as a scribe of Linear B would write them. Made by
# analysis/r765_what_sounds_can_tell.py --living from NorthEuraLex 0.9 (J. Dellert and others 2020, CC BY 4.0,
# github.com/lexibank/northeuralex); changed here: the spelling. The rules are those of R748, with j after i and w after
# u before another vowel (i-jo, u-wa). Two spellings with a stroke between them where they differ: a velar or uvular
# fricative as k / not written; a word that has fewer than two signs in one of them is empty there. kind: the nouns, the
# other words.
language\tfamily\tkind\twords"""


def make_archives() -> str:
    m, at = _load("r765_r761_lists", "analysis/r761_linear_b_lists.py"), collections.defaultdict(list)
    documents = m.documents(m.folder_of_the_files())
    for code in sorted(FULL_NAME):
        for w in whole(m, [d for d in documents if d[0] == code]):
            at[w].append(code)
    return "\n".join([ARCHIVES_HEAD, *(f"{w}\t{','.join(sites)}" for w, sites in sorted(at.items()))]) + "\n"


def glide(signs: list) -> list:
    """i-o is written i-jo, u-a u-wa, as on the tablets."""
    out = []
    for s in signs:
        if out and len(s) == 1 and s != out[-1][-1]:
            s = {"I": "J", "U": "W"}.get(out[-1][-1], "") + s
        out.append(s)
    return out


def make_living(folder: Path) -> str:
    for name, want in R761.NORTHEURALEX.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != want:
            raise SystemExit(f"R765: {name} is not the file of NorthEuraLex 0.9 that R761 names")
    r748 = _load("r765_r748", "analysis/r748_other_languages_control.py")
    csv.field_size_limit(10 ** 7)

    def read(name: str) -> list:
        with (folder / name).open(encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file))

    def spelled(word: list, uvular: str, fricative_is_k: bool) -> str:
        sounds = []
        for segment in word:
            x = r748.sounds(segment, uvular)
            soft = x and x[0] in "KQ" and unicodedata.normalize("NFD", segment)[:1] in tuple("xχɣʁ")
            sounds += [r748.BREAK] if soft and not fricative_is_k else x
        signs = glide(r748.spell(sounds))
        return "-".join(signs).lower() if len(signs) > 1 else ""

    noun = {r["ID"]: r["NorthEuralex_Gloss"].split("::")[-1].startswith("N") for r in read("parameters.csv")}
    forms, out = collections.defaultdict(list), [LIVING_HEAD]
    for r in read("forms.csv"):
        for part in " ".join(r["Segments"].split()).split("+"):
            forms[r["Language_ID"]].append((noun[r["Parameter_ID"]], part.split()))
    for r in read("languages.csv"):
        words = forms[r["ID"]]
        has = {c for _, word in words for segment in word for c in segment}
        uvular = "K" if r748.R_SOUNDS & has and "ʀ" not in has else "R"
        for kind, is_noun in (("nouns", True), ("other words", False)):
            pairs = {(spelled(w, uvular, True), spelled(w, uvular, False)) for n, w in words if n == is_noun}
            some = sorted(a if a == b else f"{a}/{b}" for a, b in pairs if a or b)
            out.append("\t".join((r["Name"], r["Family"], kind, " ".join(some))))
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------------------------------------- the report
def build(times: int = TRIALS) -> dict:
    rng = lambda part: random.Random(f"765/{part.__name__}")
    parts = (greek_in_sorted_lists, accounts_as_they_stand, by_kind_of_word, the_four_languages, by_chance,
             by_the_rule_of_r761, greek_words_among_names, by_the_consonants_alone)
    return {"round": "r765", "post_hoc": True, "words in a sample": SIZE,
            **{part.__name__: part(rng(part), max(1, times // 40) if part is by_chance else times) for part in parts},
            "local_trials": local_trials()}


def lines(name: str, x, depth: int = 0) -> list:
    """A part of the report: in one line if it has no further parts, else its name and its parts below it."""
    if not isinstance(x, dict):
        return [f"{'   ' * depth}{name}: {x}"]
    if not any(isinstance(v, dict) for v in x.values()):
        return [f"{'   ' * depth}{name}: " + "; ".join(f"{k} {v}" for k, v in x.items())]
    return [f"{'   ' * depth}{name}", *(line for k, v in x.items() for line in lines(k, v, depth + 1))]


def text(d: dict) -> str:
    out = ["R765 -- WHAT CAN A COUNT OF SOUNDS TELL OF THE LANGUAGE OF ACCOUNTS? (post hoc; nothing is counted on "
           "Linear A)", "rates and ranks in per cent; of three distances the lowest, the middle and the highest", ""]
    for part, x in d.items():
        if isinstance(x, dict):
            out += [*lines(part.upper().replace("_", " "), x), ""]
    return "\n".join(out)


def folder_named_by(variable: str, what: str) -> Path:
    if not os.environ.get(variable) or not Path(os.environ[variable]).is_dir():
        raise SystemExit(f"R765: nothing was made. {variable} has to name the folder with {what}.")
    return Path(os.environ[variable])


def write(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")


def main(argv: list) -> None:
    if "--living" in argv:
        write(LIVING_TSV, make_living(folder_named_by("LINA_NORTHEURALEX", "the tables of NorthEuraLex 0.9")))
    elif "--archives" in argv:
        write(ARCHIVES_TSV, make_archives())
    elif "--local" in argv:
        rows = local_rows(folder_named_by("LINA_R765_LISTS", "the lists that are not in the repository"), LOCAL_TRIALS)
        write(LOCAL_TSV, "\n".join([LOCAL_HEAD, *("\t".join(map(str, r)) for r in (COLUMNS, *rows))]) + "\n")
    else:
        d = json.loads(json.dumps(build(), ensure_ascii=False))
        write(OUT_JSON, json.dumps(d, ensure_ascii=False, indent=1) + "\n")
        write(OUT_RESULTS, text(d))
        print(text(d))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
