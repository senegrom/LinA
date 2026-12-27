"""
R769 -- OLD LISTS AND LATER TEXTS: DOES A COUNT OF SOUNDS FIND A LANGUAGE AGAIN A THOUSAND YEARS LATER?
(post hoc; nothing is counted on Linear A, and Eteocretan is held against nothing)
========================================================================================================

Why. Some inscriptions of eastern Crete, of the 7th to 3rd centuries BC, are in Greek letters but not in Greek:
Eteocretan. Is it a later form of the language of Linear A? A count of consonants and vowels was designed to tell it,
tried where the answer is known, and not made: a list of words seldom leads to a later text of its own language, and a
list and a text in the state of ours hardly ever do. This program makes the trials. Section 65 of
docs/REEVALUATION_2026_09.md tells the rest.

WHAT IS READ. The normal run reads reports/r769/trials.json, which has rates and sizes and no word, and prints them. The
trials themselves (--local) need lists of old and living languages, spelled as a scribe of Linear B would, and running
texts as sounds; the README of reports/r769/ names them. Of Linear A two sizes: 382 words of accounts, 64 on stone and
metal. Of Eteocretan sizes too: how many letters there are, and how long the stretches without a gap. No word of Linear
A and no letter of Eteocretan is read.

WHAT IS COUNTED. In a list every sign, the last one too: its consonant (p, t, k, r, m, n, s, w or none; voiced and
aspirated sounds and l folded in, j as none) and its vowel (a, e, i, o or u). In a text every vowel and the consonant
right before it. A text is 434 letters in 54 stretches as long as those of the stones; the first vowel of a stretch
counts without what stood before it. The two are compared by the square roots of the 9 and the 4 shares. Their
difference, less the mean difference between a list and a text of one language, is weighed by the inverse of the scatter
between a list of one language and a text of a SISTER, a language of the same branch. This is learned on the "living"
languages, the 107 of NorthEuraLex, of which only Latin is dead; a pair of sisters weighs one over the square root of
the number of pairs in its branch.

A TRIAL. An older list, the text of a later stage, and a text of each living language that is related to neither: the
family of the list and that of the text are left out of the weights and of the comparison. FOUND: no other text lies
nearer to the list. Beside it the same for a text of an unrelated language in the place of the later stage. Where ways
to count are compared, the line is drawn so that 2 of 100 unrelated texts pass; the place is taken among the texts or,
the other way round, among the lists of the other languages beside the one text. In a rate every older stage weighs the
same, in a rate of false alarms every family.

AS MESSY AS OURS (the mess is a guess). Names of persons and places, half of them of another language; the signs that
make up a tenth of the list exchange their sounds; of the text one letter in 25 is another one, and a tenth is Greek.
All lists are misread and all texts damaged alike, those of the other languages too.

OTHER WAYS TO COUNT. 24 set-ups: w counted or as no consonant, e apart or as i, with the last sign or without, weights
learned on sisters, on list and text of ONE language, or none; each with the place among the texts or among the lists.

Usage: r769_old_lists_and_later_texts.py                 prints the results from trials.json and writes them to
                                                         analysis/r769_old_lists_and_later_texts_results.txt
       r769_old_lists_and_later_texts.py --local [n ..]  makes all runs of the trials or those named, some minutes each,
                                                         and puts them into trials.json. LINA_R769_LISTS: the folder
                                                         with the lists and texts of this round; LINA_R765_LISTS: that
                                                         with the trial lists of R765
Standard library only.
"""
from __future__ import annotations

import collections
import functools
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
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
TRIALS_JSON = REPORTS / "r769" / "trials.json"
OUT_RESULTS = ROOT / "analysis" / "r769_old_lists_and_later_texts_results.txt"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R767 = _load("r769_r767", "analysis/r767_two_consonants.py")             # Linear B's spelling, the sounds of its signs

# the stones by sizes alone, counted by two programs that name no letter; the stretches, {letters: how many}, with the
# scraps
STRETCHES = {1: 6, 2: 4, 3: 1, 4: 7, 5: 5, 6: 2, 7: 2, 8: 5, 9: 2, 10: 3, 11: 4, 12: 4, 13: 1, 15: 1, 17: 1, 18: 2,
             19: 3, 20: 1}
STONES = {"letters on the five stones": 386, "vowels": 178, "consonants right before a vowel": 125,
          "consonants before another one": 64, "damaged letters": 28,
          "letters with the scraps": sum(n * k for n, k in STRETCHES.items()), "stretches": sum(STRETCHES.values()),
          "letters of the shortest and the longest": [min(STRETCHES), max(STRETCHES)]}
SIZES = {"accounts": 382, "vessels": 64}                                                 # words of Linear A, by number
CUT, LONG = [n for n, k in STRETCHES.items() for _ in range(k)], [19] * 300                 # the stones; 5,700 letters

# {older stage: (years between it and today, about; its family; the living languages that come from it)}
STAGES = {
    "Old English": (1100, "Indo-European", ("English",)), "Old High German": (1100, "Indo-European", ("German",)),
    "Old Dutch": (1050, "Indo-European", ("Dutch",)), "Old Irish": (1200, "Indo-European", ("Irish",)),
    "Old Norse": (800, "Indo-European", ("Icelandic", "Norwegian (Bokmål)", "Danish", "Swedish")),
    "Old Church Slavonic": (1050, "Indo-European", ("Bulgarian",)),
    "Old East Slavic": (850, "Indo-European", ("Russian", "Ukrainian", "Belarusian")),
    "Old Armenian": (1550, "Indo-European", ("Armenian",)), "Old French": (850, "Indo-European", ("French",)),
    "Prakrit": (1500, "Indo-European", ("Hindi", "Bengali")), "Old Georgian": (1400, "Kartvelian", ("Georgian",)),
    "Old Turkic": (1250, "Turkic", ("Turkish", "North Azerbaijani", "Northern Uzbek", "Kazakh", "Tatar", "Bashkir",
                                    "Sakha")),
    "Old Japanese": (1250, "Japonic", ("Japanese",))}
DRAWS, TRIALS, FEW = 20, 100, 10             # of the living languages; for a pair; for a list and an unrelated language
FOR_THE_LIST, LETTERS = 420, 700                 # so many words are kept for a list, the others for a text; its letters
WELL_READ, ENOUGH = 0.08, 64            # wrong sounds in a text at most; a stage counts with so many words or names
MISREAD, WRONG, GREEK_PART, FALSE_ALARMS = 0.1, 0.04, 0.1, 0.02
RUNS = range(1, 7)

# ----------------------------------------------------------------------------------------------------------- the count
CONSONANTS, VOWELS = "ptkrmnsw-", "aeiu"
CELL = {**{c: i for i, c in enumerate(CONSONANTS)}, "b": 0, "d": 1, "q": 2, "z": 6, "j": 8, "": 8,
        **{v: 9 + i for i, v in enumerate(VOWELS)}, "o": 12}


@functools.lru_cache(None)
def spelled(sounds: str) -> tuple:
    """The signs of a word, ("da", "a"), as a scribe of Linear B would write it. In the sounds a capital is a series of
    consonants, a small letter a vowel, "-" a sound that Linear B does not write."""
    return tuple(c + v for c, v, _ in R767.written(tuple(sounds)))


def signs(word: str) -> tuple:
    """The same for a word that is given in signs, a-ke-ro; one without a known sound is passed over."""
    return tuple(c + v for c, v in filter(None, map(R767.sound, word.split("-"))))


def of_list(words, last: bool = True) -> list:
    """How often each consonant and each vowel stands in the signs of the words, with the last sign or without."""
    n = [0] * 13
    for word in words:
        for sign in word if last else word[:-1]:
            n[CELL[sign[:-1]]] += 1
            n[CELL[sign[-1]]] += 1
    return n


def both(words) -> tuple:
    return of_list(words), of_list(words, False)


def letters(words) -> str:
    """A text in a Greek alphabet, without divisions: j is written as i, h not at all."""
    return "".join(w.replace("-", "").replace("iJ", "i").replace("J", "i") for w in words)


def of_text(text: str, cut=CUT) -> list:
    """The same for a text: its vowels and the consonants right before them, in stretches with two letters lost after
    each."""
    n, at = [0] * 13, 0
    for size in cut:
        if at + size > len(text):
            at = 0
        for before, x in itertools.pairwise(" " + text[at:at + size]):
            if x.islower():
                n[CELL[x]] += 1
                if before != " ":
                    n[CELL["" if before.islower() else before.lower()]] += 1
        at += size + 2
    return n


def shares(n: list, w: bool = True, e: bool = True) -> tuple:
    """The square roots of the shares, of the consonants and of the vowels. Without w it is no consonant, without e it
    is an i."""
    c, v = n[:9], n[9:]
    if not w:
        c = [*c[:7], c[7] + c[8]]
    if not e:
        v = [v[0], v[1] + v[2], v[3]]
    return tuple(math.sqrt(x / sum(some)) for some in (c, v) for x in some)


# ----------------------------------------------------------------------------------------------- damage, and the draws
def misread(words: list, rng: random.Random, part: float = MISREAD) -> list:
    """The signs that make up a tenth of the list exchange their sounds."""
    number = collections.Counter(s for w in words for s in w)
    order, some, got, need = list(number), [], 0, part * sum(number.values())
    rng.shuffle(order)
    for s in order:
        if not some or got + number[s] <= 1.25 * need:
            some.append(s)
            got += number[s]
        if got >= need and len(some) > 1:
            break
    to = dict(zip(some, some[1:] + some[:1]))
    return [tuple(to.get(s, s) for s in w) for w in words]


def passage(text: str, rng: random.Random, size: int = LETTERS) -> str:
    at = rng.randrange(len(text))
    return (text[at:] + text[:at])[:size]


def damaged(text: str, greek_text: str, rng: random.Random) -> str:
    """One letter in 25 becomes another one of the text, and a tenth of the pieces of ten letters become Greek."""
    out = [rng.choice(text) if rng.random() < WRONG else x for x in text]
    for i in range(0, len(out), 10):
        if rng.random() < GREEK_PART:
            out[i:i + 10] = passage(greek_text, rng, 10)
    return "".join(out)


Living = collections.namedtuple("Living", "family branch words text")      # words as sounds; the text as letters, or ""


class Drawn:
    """A list and a text of every living language, drawn again and again. The text is a passage of a real one if there
    is one and `real` is set, else words of the dictionary in a row, others than those of the list. With a Greek text
    the state is the messy one. size None: half of all words, against 5,700 letters."""

    def __init__(self, living: dict, size: int | None, rng: random.Random, greek_text: str = "", real: bool = True):
        self.names, self.family = list(living), [x.family for x in living.values()]
        self.branch, self.lists, self.texts = [(x.family, x.branch) for x in living.values()], [], []
        cut, long = (CUT, LETTERS) if size else (LONG, 6300)
        for _ in range(DRAWS):
            self.lists.append([])
            self.texts.append([])
            for x in living.values():
                words = rng.sample(x.words, len(x.words))
                keep = FOR_THE_LIST if size else len(words) // 2
                some = [s for s in map(spelled, words[:keep]) if len(s) > 1][:size]
                text = passage(x.text, rng, long) if real and x.text else (letters(words[keep:]) * 4)[:long]
                if greek_text:
                    some, text = misread(some, rng), damaged(text, greek_text, rng)
                self.lists[-1].append(both(some))
                self.texts[-1].append(of_text(text, cut))


# ------------------------------------------------------------------------------------------------- weights and places
class Moments:
    """Number, sums and sums of products of some differences: enough for their scatter around any point."""

    def __init__(self, some: list):
        columns = list(zip(*some))
        self.n, self.sums = len(some), [sum(c) for c in columns]
        self.products = [[math.sumprod(a, b) for b in columns] for a in columns]

    def around(self, mean: list) -> list:
        return [[(self.products[i][j] - self.sums[i] * mean[j] - mean[i] * self.sums[j]) / self.n + mean[i] * mean[j]
                 for j in range(len(mean))] for i in range(len(mean))]


def root_of_the_inverse(a: list) -> list:
    """The matrix W for which the length of W x, squared, is x a^-1 x: the inverse of Cholesky's triangle."""
    low, out = [], []
    for i, row in enumerate(a):
        x = []
        for j in range(i):
            x.append((row[j] - math.sumprod(x, low[j][:j])) / low[j][j])
        low.append([*x, math.sqrt(row[i] - math.sumprod(x, x))])
        out.append([((i == k) - sum(low[i][j] * out[j][k] for j in range(i))) / low[i][i] for k in range(len(a))])
    return out


class Measure:
    """The distance of a list and a text by one way to count, learned on the drawn languages."""

    def __init__(self, drawn: Drawn, w: bool = True, e: bool = True, last: bool = True, weights: str = "sisters"):
        self.drawn, self.how, self.last, self.weights = drawn, (w, e), 0 if last else 1, weights
        self.lists = [[shares(n[self.last], w, e) for n in some] for some in drawn.lists]
        self.texts = [[shares(n, w, e) for n in some] for some in drawn.texts]
        pairs, languages = collections.defaultdict(list), range(len(drawn.names))       # {branch: (list of, text of)}
        for a, b in itertools.product(languages, repeat=2):
            if drawn.branch[a] == drawn.branch[b] and (a == b) == (weights != "sisters"):
                pairs[drawn.branch[a]].append((a, b))
        self.scatter = {branch: (math.sqrt(len(some)) if weights == "sisters" else len(some), self.moments(some))
                        for branch, some in pairs.items()}
        self.one = {f: self.moments([(j, j) for j in languages if drawn.family[j] == f]) for f in set(drawn.family)}
        self.known, self.near = {}, {}                                                       # what was worked out once

    def moments(self, pairs: list) -> Moments:
        return Moments([[x - y for x, y in zip(some[a], other[b])]
                        for some, other in zip(self.lists, self.texts) for a, b in pairs])

    def learned(self, out: frozenset) -> tuple:
        """(the mean difference between list and text of one language, the weights), without the families `out`"""
        if out not in self.known:
            one = [self.one[f] for f in sorted(self.one) if f not in out]
            mean = [sum(x) / sum(m.n for m in one) for x in zip(*(m.sums for m in one))]
            size, weights = range(len(mean)), [[float(i == j) for j in range(len(mean))] for i in range(len(mean))]
            if self.weights != "none":
                parts = [(k, m.around(mean)) for (f, _), (k, m) in self.scatter.items() if f not in out]
                total = sum(k for k, _ in parts)
                weights = root_of_the_inverse([[sum(k * m[i][j] for k, m in parts) / total + 1e-4 * (i == j)
                                                for j in size] for i in size])
            self.known[out] = mean, weights
        return self.known[out]

    def turned(self, x: tuple, out: frozenset, is_list: bool) -> tuple:
        """Shares turned so that the plain distance between two of them is the weighed one"""
        mean, weights = self.learned(out)
        x = [a - b for a, b in zip(x, mean)] if is_list else x
        return tuple(math.sumprod(row, x) for row in weights)

    def others(self, out: frozenset, draw: int) -> tuple:
        """The lists and the texts of the unrelated languages in one draw"""
        if (out, draw) not in self.near:
            if len(self.near) > 255:
                self.near.clear()
            left = [j for j, f in enumerate(self.drawn.family) if f not in out]
            self.near[out, draw] = tuple([self.turned(side[draw][j], out, side is self.lists) for j in left]
                                         for side in (self.lists, self.texts))
        return self.near[out, draw]

    def place(self, some_list: tuple, text: list, draw: int, out: frozenset) -> tuple:
        """What share of the unrelated texts lies nearer to the list than this text, and what share of the unrelated
        lists nearer to the text than this list; and how many unrelated languages there are."""
        lists, texts = self.others(out, draw % DRAWS)
        a = self.turned(shares(some_list[self.last], *self.how), out, True)
        b = self.turned(shares(text, *self.how), out, False)
        own = math.dist(a, b)
        return (sum(math.dist(a, x) < own for x in texts) / len(texts),
                sum(math.dist(x, b) < own for x in lists) / len(lists), len(lists))


def line(false: list, which: int, share: float = FALSE_ALARMS):
    """false: [places of unrelated texts], in groups that weigh the same. A function that says of a place whether it
    passes (1) by the line that this share of them passes; at the line itself it gives the part that is needed."""
    some, below = sorted((x[which], 1 / len(group) / len(false)) for group in false for x in group), 0.0
    for at, group in itertools.groupby(some, key=lambda x: x[0]):
        here = sum(weight for _, weight in group)
        if below + here >= share:
            return lambda x: float(x[which] < at) + (x[which] == at) * (share - below) / here
        below += here
    raise ValueError(f"no line for {share}")


def rates(measure: Measure, hits: dict, false: dict) -> dict:
    """In per cent, for each group of `hits`, {(group, language): trials}, the mean over its languages: "first", the
    later text in the first place among the texts; "by the texts" and "by the lists", at 2 false alarms by the one place
    or the other; "place", the middle place among the texts. "unrelated": the texts of `false` in the first place."""
    found = collections.defaultdict(list)
    for (group, _), some in hits.items():
        found[group].append([measure.place(*x) for x in some])
    wrong = [[measure.place(*x) for x in some] for some in false.values()]
    mean = lambda rule, some: 100 * statistics.fmean(map(rule, some))
    rules = {"first": lambda x: x[0] == 0, "by the texts": line(wrong, 0), "by the lists": line(wrong, 1)}
    return {**{k: {group: statistics.fmean(mean(rule, some) for some in x) for group, x in found.items()}
               for k, rule in rules.items()},
            "place": {group: 100 * statistics.median((x[0] * x[2] + 1) / (x[2] + 1) for some in x for x in some)
                      for group, x in found.items()},
            "unrelated": statistics.fmean(mean(rules["first"], some) for some in wrong)}


# ------------------------------------------------------------------------------------------------- the lists and texts
def folder_named_by(variable: str, what: str) -> Path:
    if not os.environ.get(variable) or not Path(os.environ[variable]).is_dir():
        raise SystemExit(f"R769: nothing was made. {variable} has to name the folder with {what}; the README of "
                         "reports/r769/ says what stands in it.")
    return Path(os.environ[variable])


GREEK = {**dict(zip("αεηιοωυπβφτθδκγχλρμνσςζϝ", "aeeioouPPPTTDKKKRRMNSSZW")), "ξ": "KS", "ψ": "PS"}
LATIN = {**dict(zip("aeiouybpftdckgqlrmnszvj", "aeiouuPPPTDKKKKRRMNSZWJ")), "x": "KS"}


def greek(text: str) -> str:
    plain = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))
    return "".join(GREEK.get(c, "") for c in plain)


def latin(text: str) -> str:
    """Without Roman numbers; i before a vowel at the beginning of a word is j."""
    text = re.sub(r"\b[ivxlcdm]+\b", " ", text.lower())
    text = re.sub(r"(?<![a-z])i(?=[aeou])", "j", text.replace("qu", "q"))
    return letters("".join(LATIN.get(c, "") for c in w) for w in re.findall("[a-z]+", text))


def table(path: Path) -> list:
    if not path.is_file():
        raise SystemExit(f"R769: nothing was made. {path.name} is missing in the folder {path.parent.name}.")
    head, *rows = [x.split("\t") for x in path.read_text(encoding="utf-8").splitlines() if x and x[0] != "#"]
    return [dict(itertools.zip_longest(head, row, fillvalue="")) for row in rows]


def once(words) -> list:
    """Each word of two signs or more once, in the order of the alphabet"""
    return sorted({w for w in words if len(w) > 1})


def column(path: Path) -> list:
    """The words of a list that an earlier round has spelled in Linear B's signs"""
    return once(signs(r["way_k"] if "way_k" in r else r["written"]) for r in table(path))


def linear_b() -> dict:
    """The lists of the tablets that stand in the repository. In archives.tsv commas join the sites of a word."""
    words, archives = table(REPORTS / "r761" / "linear_b_lists.tsv"), table(REPORTS / "r765" / "archives.tsv")
    names = [r["word"] for r in words if r["greek_beyond_doubt"] and r["list"] in ("name, Knossos", "name, Pylos")]
    at = lambda site: once(signs(r["word"]) for r in archives if site in r["sites"].split(","))
    return {"common words of the tablets": once(signs(r["word"]) for r in words if r["list"] == "word of the accounts"),
            "names surely Greek on the tablets": once(map(signs, names)),
            "accounts of Knossos as they stand": at("KN"), "accounts of Pylos as they stand": at("PY")}


class Data:
    """The lists and the texts, from the repository and from the two folders."""
    LYCIAN = ("44a", "44b", "44c", "N320", "29", "65", "26", "N324", "149", "84", "118")            # the longest texts

    def __init__(self):
        self.folder = folder_named_by("LINA_R769_LISTS", "the lists and texts of this round")
        trial_lists = folder_named_by("LINA_R765_LISTS", "the trial lists of R765")
        trial, own = (lambda name, at=at: column(at / f"{name}.tsv") for at in (trial_lists, REPORTS / "r765"))
        words, sounds, wrong = (json.loads(self.read(f"{x}.json")) for x in ("nel", "udhr_sounds", "udhr_errors"))
        self.living = {k: Living(family, branch, some, letters(sounds[k]) if wrong.get(k, 1) < WELL_READ else "")
                       for k, (family, branch, some) in words.items()}
        self.old = {stage: {kind: self.stage(stage, kind) for kind in ("word", "name")} for stage in STAGES}
        self.names_of_others = {
            "Hebrew": ("Afro-Asiatic", trial("hebrew_names_of_persons")),
            "Akkadian": ("Afro-Asiatic", trial("akkadian_names_of_persons")),
            "Etruscan": ("Etruscan", trial("etruscan_names")),
            **{x: (STAGES[x][1], self.old[x]["name"] + self.old[x]["word"])
               for x in ("Old Georgian", "Old Turkic", "Old Japanese")}}
        self.lists = {**linear_b(), "Luwian words": own("luwian_words"),
                      "Luwian forms as written": trial("luwian_forms_as_written"),
                      "names in Hittite texts": trial("names_in_hittite_texts"),
                      "Greek words cited from Homer": own("greek_words_cited_from_homer"),
                      "Latin words": self.stage("Latin", "word"), "Lycian words": trial("lycian_words")}
        law, lycian = self.read("texts/gortyn.txt").splitlines(), json.loads(self.read("texts/lycian.json"))
        self.texts = {"the law of Gortyn": greek("\n".join(x for x in law if x[:1] != "#")),
                      "the Iliad": greek(self.xml("iliad")), "Caesar": latin(self.xml("caesar")),
                      "Lycian inscriptions": letters(x for name in self.LYCIAN for x in lycian[name])}

    def read(self, name: str) -> str:
        path = self.folder / name
        if not path.is_file():
            raise SystemExit(f"R769: nothing was made. {name} is missing in the folder that LINA_R769_LISTS names.")
        return path.read_text(encoding="utf-8")

    def xml(self, name: str) -> str:
        return re.sub(r"(?s)<teiHeader.*?</teiHeader>|<note.*?</note>|<[^>]+>", " ",
                      self.read(f"texts/{name}.xml"))[:600000]

    def stage(self, stage: str, kind: str) -> list:
        rows = [x.split("\t") for x in self.read(f"old/{stage.replace(' ', '')}.tsv").splitlines()[1:]]
        return [s for _, k, sounds in rows if k == kind and len(s := spelled(sounds)) > 1]


# ---------------------------------------------------------------------------------------------------------- the trials
# (list, text, about how many years lie between them)
ANCIENT = (*((some, text, years) for some in (
    "common words of the tablets", "names surely Greek on the tablets", "accounts of Knossos as they stand",
    "accounts of Pylos as they stand") for text, years in (("the law of Gortyn", 800), ("the Iliad", 500))),
    *((some, "Lycian inscriptions", 900) for some in (
        "Luwian words", "Luwian forms as written", "names in Hittite texts")),
    ("Greek words cited from Homer", "the Iliad", 0), ("Latin words", "Caesar", 0),
    ("Lycian words", "Lycian inscriptions", 0))
CASES = {f"{some} > {text}": years for some, text, years in ANCIENT}
MESSY, HALF = ", messy", "names, half from elsewhere"
AS_OURS, LONG_TEXTS = HALF + MESSY, "whole lists, 5,700 letters"
KINDS = {"words": ("word", 0.0), "names": ("name", 0.0), HALF: ("name", 0.5), "names" + MESSY: ("name", 0.0),
         "names, a quarter from elsewhere" + MESSY: ("name", 0.25), AS_OURS: ("name", 0.5)}  # {row: (kind, foreign)}
WAYS = [dict(zip(("w", "e", "last", "weights"), x)) for x in itertools.product(
    (True, False), (True, False), (True, False), ("sisters", "one language", "none"))]      # the first one is the rule


def one_language(drawn: Drawn, usable: list) -> tuple:
    """List and text of one living language, and of two unrelated ones; `usable`: those whose real text could be read,
    so that the row with words of the dictionary has the same languages."""
    hits, false = collections.defaultdict(list), collections.defaultdict(list)
    for j in usable:
        hits[drawn.branch[j], drawn.names[j]] = [(lists[j], texts[j], t, frozenset([drawn.family[j]])) for t, (
            lists, texts) in enumerate(zip(drawn.lists, drawn.texts))]
    for a, family in enumerate(drawn.family):
        for b in usable[a % 2::2]:
            if family != drawn.family[b]:
                t = (a + b) % DRAWS
                false[family, drawn.family[b]].append(
                    (drawn.lists[t][a], drawn.texts[t][b], t, frozenset([family, drawn.family[b]])))
    return hits, false


def older_list(data, stage: str, kind: str, foreign: float, size: int, rng: random.Random) -> tuple:
    """(the words of a list, or all if there are fewer; the family of those from another language)"""
    own, other = data.old[stage][kind], ""
    some = rng.sample(own, min(round(size * (1 - foreign)), len(own)))
    if foreign:
        other, words = data.names_of_others[rng.choice([
            x for x, (family, _) in data.names_of_others.items() if family != STAGES[stage][1]])]
        some += rng.sample(words, min(round(len(some) * foreign / (1 - foreign)), len(words)))
    return some, other


def later_stages(data, size: int, rng: random.Random, kind: str = "word", foreign: float = 0.0, messy: bool = False,
                 real: bool = True) -> tuple:
    """Lists of the older stages, beside texts of their later languages and beside those of unrelated ones."""
    hits, false = collections.defaultdict(list), collections.defaultdict(list)
    for stage, (_, own_family, later) in STAGES.items():
        if len(data.old[stage][kind]) < ENOUGH or real and not any(data.living[x].text for x in later):
            continue
        lists = [older_list(data, stage, kind, foreign, size, rng) for _ in range(TRIALS)]
        lists = [(both(misread(some, rng) if messy else some), other) for some, other in lists]
        for j, (name, x) in enumerate(data.living.items()):
            if real and not x.text or name not in later and x.family == own_family:
                continue
            for t in range(TRIALS if name in later else FEW):
                some, other = lists[(t * 11 + j) % TRIALS]
                if other == x.family:
                    continue
                text = passage(x.text, rng) if real else letters(rng.sample(x.words, len(x.words)))[:LETTERS]
                text = damaged(text, data.texts["the Iliad"], rng) if messy else text
                (hits[stage, name] if name in later else false[stage, x.family]).append(
                    (some, of_text(text), t, frozenset({own_family, x.family, other} - {""})))
    return hits, false


def ancient(data, size: int, rng: random.Random) -> dict:
    """{list: (its trials with ancient texts, all Indo-European; those with unrelated living languages)}"""
    out = {}
    for name in dict.fromkeys(some for some, *_ in ANCIENT):
        lists = [both(rng.sample(data.lists[name], min(size, len(data.lists[name])))) for _ in range(TRIALS)]
        trial = lambda t, text, *other: (lists[t % TRIALS], of_text(passage(text, rng)), t,
                                         frozenset(["Indo-European", *other]))
        false = collections.defaultdict(list)
        for j, x in enumerate(data.living.values()):
            if x.text and x.family != "Indo-European":
                false[x.family] += [trial(t * 11 + j, x.text, x.family) for t in range(2 * FEW)]
        out[name] = {(f"{name} > {text}", ""): [trial(t, data.texts[text]) for t in range(TRIALS)]
                     for some, text, _ in ANCIENT if some == name}, false
    return out


def whole_lists(data, rng: random.Random) -> tuple:
    """All words of an older stage beside 5,700 letters."""
    hits, false = collections.defaultdict(list), collections.defaultdict(list)
    for stage, (_, own_family, later) in STAGES.items():
        some = both(data.old[stage]["word"])
        for name, x in data.living.items():
            if x.text and (name in later or x.family != own_family):
                (hits[stage, name] if name in later else false[stage, x.family]).extend(
                    (some, of_text(passage(x.text, rng, 6300), LONG), t, frozenset([own_family, x.family]))
                    for t in range(DRAWS))
    return hits, false


def told(x: dict, *which: str) -> dict:
    """Some rates of a row, as means over its groups"""
    return {k: round(statistics.fmean(x[k].values()) if isinstance(x[k], dict) else x[k], 1) for k in which}


def one_by_one(measure: Measure, cases: dict) -> dict:
    """{ancient case: its rates}; each list has a line of its own"""
    out = {}
    for hits, false in cases.values():
        x = rates(measure, hits, false)
        out |= {case: {k: round(v[case] if isinstance(v, dict) else v, 1) for k, v in x.items()} for case in x["first"]}
    return out


def in_24_set_ups(drawn: dict, rows: dict, cases: dict) -> dict:
    """{row or ancient case: {rate: a number for each of WAYS}}, with every second trial"""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    half = lambda side: {k: some[::2] for k, some in side.items()}
    for way in WAYS:
        measures = {messy: Measure(x, **way) for messy, x in drawn.items()}
        for name, (hits, false) in rows.items():
            x = rates(measures[name.endswith(MESSY)], half(hits), half(false))
            for k, v in told(x, "by the texts", "by the lists").items():
                out[name][k].append(v)
        for hits, false in cases.values():
            x = rates(measures[False], half(hits), half(false))
            for case, v in x["first"].items():
                out[case]["first"].append(round(v))
                out[case]["unrelated"].append(round(x["unrelated"], 1))
    return out


def run(number: int, data, sizes: tuple = tuple(SIZES.values())) -> dict:
    """All trials once. Every row has a random generator of its own."""
    out, usable = {}, [j for j, x in enumerate(data.living.values()) if x.text]
    for size in sizes:
        rng = lambda name: random.Random(f"769/{number}/{size}/{name}")
        dictionary = Drawn(data.living, size, rng("words of the dictionary"), real=False)
        drawn = {False: Drawn(data.living, size, rng("clean")),
                 True: Drawn(data.living, size, rng("messy"), data.texts["the Iliad"])}
        by_words, rule = Measure(dictionary), {messy: Measure(x) for messy, x in drawn.items()}
        rows = {name: later_stages(data, size, rng(name), *how, name.endswith(MESSY)) for name, how in KINDS.items()}
        found = {"one language, words of the dictionary": rates(by_words, *one_language(dictionary, usable)),
                 "one language": rates(rule[False], *one_language(drawn[False], usable)),
                 "words, beside words of the dictionary": rates(by_words, *later_stages(
                     data, size, rng("later words of the dictionary"), real=False)),
                 **{name: rates(rule[name.endswith(MESSY)], *x) for name, x in rows.items()}}
        cases = ancient(data, size, rng("ancient"))
        out[str(size)] = {
            **{name: told(x, "first", "unrelated") for name, x in found.items()},
            "by stage": {name: {k: round(v) for k, v in found[name]["first"].items()} for name in KINDS},
            "ancient": {weights: one_by_one(Measure(drawn[False], weights=weights), cases)
                        for weights in ("sisters", "one language")},
            "24 set-ups": in_24_set_ups(drawn, {k: x for k, x in rows.items() if k != HALF}, cases)}
    out[LONG_TEXTS] = long_texts(number, data)
    return out


def long_texts(number: int, data) -> dict:
    drawn = Drawn(data.living, None, random.Random(f"769/{number}/long"))
    x = rates(Measure(drawn), *whole_lists(data, random.Random(f"769/{number}/whole lists")))
    return told(x, "first", "unrelated", "by the texts", "by the lists")


def sizes_of(data) -> dict:
    """How many words, names and letters the trials had"""
    family = collections.Counter(x.family for x in data.living.values())
    return {"languages": len(data.living), "with a real text": sum(bool(x.text) for x in data.living.values()),
            "not related to a list": sorted({len(data.living) - family[f] for _, f, _ in STAGES.values()}),
            "stages": {k: {"years": years, "words": len(data.old[k]["word"]), "names": len(data.old[k]["name"]),
                           "real text": [x for x in later if data.living[x].text]}
                       for k, (years, _, later) in STAGES.items()},
            "ancient lists": {k: len(x) for k, x in data.lists.items()},
            "ancient texts, letters": {k: len(x) for k, x in data.texts.items()}}


# ---------------------------------------------------------------------------------------------------------- the report
def together(runs: list):
    """The runs laid over each other: the same tree, with the numbers of all runs at every end"""
    return {k: together([x[k] for x in runs]) for k in runs[0]} if isinstance(runs[0], dict) else runs


def span(some, digits: int = 0) -> str:
    """The lowest and the highest of the runs"""
    low, high = (f"{x:.{digits}f}" for x in (min(some), max(some)))
    return low if low == high else f"{low} to {high}"


def and_mean(some) -> str:
    return f"{span(some)} ({statistics.fmean(some):.1f})"


def in_ways(x: dict, rate: str) -> list:
    """For each of the 24 set-ups the numbers of all runs"""
    return list(zip(*x[rate]))


def best_way(x: dict) -> tuple:
    """(the numbers of the runs, how it is counted) for the best of the 48 ways by the mean of the runs"""
    some, way, rate = max(((some, way, rate) for rate in ("by the texts", "by the lists")
                           for some, way in zip(in_ways(x, rate), WAYS)), key=lambda y: statistics.fmean(y[0]))
    return some, (f"{'w counted' if way['w'] else 'no w'}, e {'apart' if way['e'] else 'as i'}, last sign "
                  f"{'in' if way['last'] else 'out'}, weights: {way['weights']}, {rate}")


def worth(found: float, false: float) -> tuple:
    """From even odds beforehand: how likely it is the later stage after a first place, and after any other place"""
    return 100 * found / (found + false), 100 * (100 - found) / (200 - found - false)


def in_all_set_ups(x: dict) -> str:
    """First places of an ancient case: the lowest and the highest set-up; the same for the 12 that do not count w; how
    often an unrelated language is first in the set-up with the highest number"""
    first, unrelated = ([statistics.fmean(v) for v in in_ways(x, k)] for k in ("first", "unrelated"))
    without_w = [v for v, way in zip(first, WAYS) if not way["w"]]
    return f"{span(first)}; {span(without_w)}; {unrelated[first.index(max(first))]:.1f}"


def in_words(x) -> str:
    return ("; ".join(f"{k} {v:,}" for k, v in x.items()) if isinstance(x, dict) else
            ", ".join(map(str, x)) if isinstance(x, list) else str(x))


def text(d: dict) -> str:
    x, sizes, mean = together(list(d["runs"].values())), [str(n) for n in SIZES.values()], statistics.fmean
    out = ["R769 -- OLD LISTS AND LATER TEXTS (post hoc; nothing is counted on Linear A or held against Eteocretan)",
           f"Per cent of the trials: the lowest and the highest of {len(d['runs'])} runs, in brackets their mean."]

    def part(title: str, *lines) -> None:
        out.extend(["", *title.split("\n"), *(f"   {y}" for y in lines)])

    def row(name: str, cell, width: int = 46, wide: int = 26) -> str:
        return f"{name:{width}s}" + " | ".join(f"{cell(x[n]):{wide}s}" for n in sizes).rstrip()

    def found(y: dict) -> str:
        return f"{and_mean(y['first'])}; {span(y['unrelated'], 1)}"

    def ancient_case(y: dict) -> str:
        return (f"{span(y['first'])}; {span(y['place'])}; {span(y['by the texts'])} / {span(y['by the lists'])}; "
                f"{span(y['unrelated'], 1)}")

    part("THE STONES, BY SIZES ALONE", *(f"{k}: {in_words(v)}" for k, v in d["stones"].items()))
    head = " | ".join(f"{n + ' words':26s}" for n in sizes).rstrip()
    part("THE KNOWN CASES: found; an unrelated language in the first place", " " * 46 + head,
         *(row(name, lambda y: found(y[name])) for name in (
             "one language, words of the dictionary", "one language", "words, beside words of the dictionary", *KINDS)),
         f"{LONG_TEXTS}: {found(x[LONG_TEXTS])}")
    part("WHAT A FIRST PLACE WOULD BE WORTH, from even odds: after it; after any other place", *(
        row(name, lambda y: "{:.0f}; {:.0f}".format(*worth(mean(y[name]["first"]), mean(y[name]["unrelated"]))))
        for name in ("words", AS_OURS)))
    part("BY STAGE, mean of the runs (they hang on how the letters are read, and are no facts about a pair)", *(
        f"{name}, {n}: " + ", ".join(f"{stage} {mean(v):.0f}" for stage, v in x[n]["by stage"][name].items())
        for name in ("words", AS_OURS) for n in sizes))
    for weights in ("sisters", "one language"):
        part(f"ANCIENT LISTS AND TEXTS, weights learned on {weights}: found; the middle place among the texts;\nat 2 "
             "false alarms by the texts / by the lists; an unrelated language in the first place", *(
                 row(f"{case} ({years or 'no'} years)", lambda y: ancient_case(y["ancient"][weights][case]), 72, 44)
                 for case, years in CASES.items()))
    lines = []
    for n in sizes:
        for name in (name for name in KINDS if name in x[n]["24 set-ups"]):
            y = x[n]["24 set-ups"][name]
            rule, other = (" / ".join(and_mean(in_ways(y, rate)[i]) for rate in ("by the texts", "by the lists"))
                           for i in (0, 1))
            best, how = best_way(y)
            lines += [f"{n} {name}: {rule} | {other}", f"   best {and_mean(best)}: {how}"]
    part("AT 2 FALSE ALARMS IN 100, by the place among the texts / among the lists: weights learned on sisters (the\n"
         "rule) | on list and text of one language | the best of all 48 ways, picked afterwards", *lines,
         f"{LONG_TEXTS}: {and_mean(x[LONG_TEXTS]['by the texts'])} / {and_mean(x[LONG_TEXTS]['by the lists'])}")
    part("FIRST PLACE IN ALL 24 SET-UPS, means of the runs: lowest and highest; in the 12 that do not count w; an\n"
         "unrelated language in the first place where the number is highest", *(
             row(case, lambda y: in_all_set_ups(y["24 set-ups"][case]), 64) for case in CASES))
    part("WHAT THE TRIALS HAD", *(f"{k}: {in_words(v)}" for k, v in d["sizes"].items() if k != "stages"), *(
        f"{k}: about {v['years']:,} years, {v['words']:,} words, {v['names']} names; real text: "
        f"{in_words(v['real text']) or 'none'}" for k, v in d["sizes"]["stages"].items()))
    return "\n".join(out) + "\n"


def as_json(d: dict) -> str:
    """The report as JSON, each list and each part without further parts in one line"""
    lines = json.dumps(d, ensure_ascii=False, indent=1)
    return re.sub(r"[\[{][^\[\]{}]*[\]}]", lambda x: " ".join(x[0].split()), lines) + "\n"


def main(argv: list) -> None:
    if "--local" in argv:
        data = Data()
        runs = json.loads(TRIALS_JSON.read_text(encoding="utf-8"))["runs"] if TRIALS_JSON.is_file() else {}
        for number in [int(x) for x in argv if x.isdigit()] or RUNS:
            runs[str(number)] = run(number, data)
            d = {"round": "r769", "post_hoc": True, "stones": STONES, "sizes": sizes_of(data),
                 "runs": {k: runs[k] for k in sorted(runs, key=int)}}
            TRIALS_JSON.write_text(as_json(d), encoding="utf-8", newline="\n")
    found = text(json.loads(TRIALS_JSON.read_text(encoding="utf-8")))
    OUT_RESULTS.write_text(found, encoding="utf-8", newline="\n")
    print(found, end="")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
