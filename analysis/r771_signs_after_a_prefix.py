"""
R771 -- IS A- A PREFIX? THE SIGN THAT FOLLOWS IT, TRIED ON KNOWN LANGUAGES
(a way that was tried and given up; nothing is counted on Linear A)
==========================================================================

Why. A begins 66 of the 387 words of Linear A that R770 counted. Is it a prefix, as Y. Duhoux and B. Davis hold, or
only a frequent first sound? Section 66 of docs/REEVALUATION_2026_09.md had an idea: after a prefix should stand such
signs as begin words, after a mere first sound such as stand second. This program tries the idea on languages whose
grammar gives the answer. Section 67 tells the rest.

WHAT CAME OUT. In lists of names as long as Linear A's the count finds a true prefix that is a plain vowel in 14 to 18
of 100 cases, and takes a mere first vowel for one in 6 to 7. So it does not tell the two apart, and it was not made on
Linear A. A made-up prefix, put before free words of lists that have none, is found in 70 to 74 of 100: the count is
sound, but the known languages with such a prefix are seldom like that.

WHAT IS READ. The normal run reads reports/r771/trials.json, which has rates and no word of a list, and prints them.
The trials themselves (--local) need R770's lists of names and words in known languages, spelled as a scribe of Linear B
would write them, and the known cases, reports/r771/cases.tsv. No file of Linear A's texts is opened, and for this round
nobody has counted the signs after its A-. Of Linear A the program knows what R770 has printed: 66 words in A-, 275 in a
consonant, how many words there are of each length, and that the five commonest first signs with a consonant begin 32 of
100 of the 275.

WHAT IS COUNTED. A case is a list and a frequent first sign p. It gives three heaps of signs:
    X  the second signs of the words that begin with p
    F  the first signs of the words that begin with a consonant (with another sign than p)
    S  the second signs of these same words
A second sign that is a plain vowel is left aside, since F has none. X is taken for a mixture of F and S, and W is the
share of F that fits best, to a hundredth: 0 if the signs after p are like second signs, 1 if they are like first signs.
(F and S get 15 signs more each, spread like both together, so that a rare sign says little.) From the line on, a list
passes: such signs follow p as begin words. Below the line nothing is said, since true prefixes often have a low W too.
TWO SIGNS. The same is asked of the first two signs after p. How much likelier are they as the first and second sign of
a word than as its second and third? On this scale 1 is the mean of the other words' beginnings, 0 that of what stands
behind these.

THE KNOWN CASES. By the grammar p is a prefix, a mere first sound ("plain"), or a prefix of some words only ("partly",
kept apart). p is a plain vowel, and in names also a sign with a consonant (mu-, za-). The languages were dealt out into
two halves, whole branches together, before any second sign was counted. The line is drawn on half A: the lowest
hundredth that fewer than 5 of 100 plain lists reach, in names, in mixtures, in misread mixtures and in words, whether
every list, every branch or every family of languages has the same weight (500 draws of each list). Half B shows
whether it holds.

A TRIAL. 66 different words in p and 275 others by lot, with the lengths of Linear A's words; a name is as likely as it
is frequent in its list. 100 trials for each case. The names are also made as messy as ours may be: a tenth of the signs
misread; half of the words in p from a language without the prefix; names of two languages, half and half; all this,
with e read as i and o as u. THE MADE-UP PREFIX is p put before other words of a list without a prefix, in all, in half
or in a third of the words in p; these words are not among the 275 (in one row they may be).

Usage: r771_signs_after_a_prefix.py                    prints the results from trials.json and writes them to
                                                       analysis/r771_signs_after_a_prefix_results.txt
       r771_signs_after_a_prefix.py --local [part ..]  makes the trials, all (three to four minutes) or those named:
                                                       "names", "mixtures", "words", "consonant signs", "the lines",
                                                       "the rest"; and puts them into trials.json. LINA_R770_LISTS: the
                                                       folder with R770's lists
Standard library only.
"""
from __future__ import annotations

import bisect
import collections
import functools
import importlib.util
import itertools
import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r771"
CASES_TSV, TRIALS_JSON = FOLDER / "cases.tsv", FOLDER / "trials.json"
OUT_RESULTS = ROOT / "analysis" / "r771_signs_after_a_prefix_results.txt"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R770 = _load("r771_r770", "analysis/r770_beginnings_and_ends.py")                # the readers of the lists, the lengths

# Linear A by the numbers that R770 has printed: words that begin with A and with a consonant, all that count there, and
# of 100 in a consonant how many begin with one of the five commonest signs
IN_A, IN_A_CONSONANT, ALL, FIVE = 66, 275, 387, 32
SIZE = {n: k for n, k in R770.SIZE.items() if n > 2}                        # its words of three signs or more by length

DRAWS, FOR_THE_LINES, SMOOTH, SMOOTH_PAIRS, FEW = 100, 500, 15, 3, 5
LINES = {"W": 0.67, "two signs": 0.53, "consonant signs": 0.60}           # drawn on half A; the last one is a W as well
WHAT = {"prefix": "a prefix", "plain": "a mere first sound", "partly": "partly a prefix"}
PREFIX, PLAIN, PARTLY = LABELS = tuple(WHAT)
MADE_UP = {"made up, all": 1, "made up, half": 1 / 2, "made up, a third": 1 / 3}
ALSO_ALONE = "made up, all, stems also alone"
STATES = {"names": "names of persons and places", "misread": "names, a tenth of the signs misread",
          "half plain": "names, half of the words in p from a language without the prefix",
          "two languages": "names of two languages, half and half",
          "messy": "names of two languages, misread, e as i and o as u",
          "mixed": "three quarters names, a quarter words of a text",
          "mixed, misread": "the same, a tenth of the signs misread", "words": "words of texts and dictionaries",
          "made up, all": "names, a made-up prefix in all words in p", "made up, half": "names, in half of them",
          "made up, a third": "names, in a third of them",
          ALSO_ALONE: "names, in all of them, and what follows it may stand among the 275 as well",
          "consonant signs": "names, p is a sign with a consonant (mu-, za-)"}
WITH_TWO = ("names", "half plain", "messy", *MADE_UP, ALSO_ALONE)                    # where two signs are tried as well
VARIED = "first signs as varied as in Linear A"
GROUPS = {                                                                      # {name: (which lists, in which states)}
    "all lists": (lambda r: True, tuple(STATES)),
    "p is a-": (lambda r: r["p"] == "a", ("names", "messy")),
    VARIED: (lambda r: r["five commonest"] <= 40, ("names", "half plain", "messy", "words")),
    "without O' in Ireland": (lambda r: r["list"] != "persons|Ireland", ("names",)),
    "without Ireland, Ghana and Rwanda": (
        lambda r: r["list"].split("|")[1] not in ("Ireland", "Ghana", "Rwanda"), ("names",))}

Case = collections.namedtuple("Case", "list p label reason branch family half")


# --------------------------------------------------------------------------------------------------------- the count
@functools.cache
def consonant(sign: str) -> str | None:
    """The consonant of a sign, "" for a plain vowel; None without a known sound"""
    return (R770.R767.sound(sign) or (None,))[0]


class Scale:
    """The words that begin with a consonant, as a scale for what follows p: 1 is what they begin with, 0 what stands
    behind that"""

    def __init__(self, others: list):
        self.words, self.places = others, list(zip(*others))[:3]                      # all have three signs at least
        self.first, self.second, self.third = map(collections.Counter, self.places)
        self.inner = {t: k for t, k in self.second.items() if consonant(t)}

    def one_sign(self, after: list) -> float:
        """W: the share of F in the mixture of F and S that fits the second signs of the words in p best"""
        x = collections.Counter(w[1] for w in after if consonant(w[1]))
        f, s, pairs = len(self.words), sum(self.inner.values()), []
        more = SMOOTH / (f + s + len({*x, *self.first, *self.inner}) / 2)
        for t, k in x.items():
            in_f, in_s = self.first.get(t, 0), self.inner.get(t, 0)
            both = more * (in_f + in_s + 0.5)
            pairs.append((k, (in_f + both) / (f + SMOOTH), (in_s + both) / (s + SMOOTH)))
        # by how much (as a logarithm) w + 1 hundredths of F fit better than w; the fit has one top only
        rise = lambda w: sum(k * math.log1p((a - b) / (w * a + (100 - w) * b)) for k, a, b in pairs)
        return bisect.bisect_left(range(100), True, key=lambda w: rise(w) <= 0) / 100

    @functools.cached_property
    def pairs(self) -> tuple:
        """How often two signs are the first and second sign of a word, and how often its second and third"""
        return tuple(collections.Counter(zip(*both)) for both in itertools.pairwise(self.places))

    @functools.cached_property
    def odds(self) -> object:
        """A function: how much likelier two signs s, t are as the first and second of a word than as its second and
        third (a logarithm). It is the chance of s in that place, and then the chance of t behind s"""
        (begin, inner), n = self.pairs, 2 * len(self.words)
        first, second, third = self.first, self.second, self.third
        more_s = SMOOTH / (n + len({*first, *second}) / 2)                      # for each time s stands in either place
        more_t = SMOOTH_PAIRS / (n + len({*second, *third}) / 2)
        of_s = {}
        for s in {*first, *second}:
            f, k = first.get(s, 0), second.get(s, 0)
            more = more_s * (f + k + 0.5)
            of_s[s] = math.log((f + more) * (k + SMOOTH_PAIRS) / ((k + more) * (f + SMOOTH_PAIRS)))

        def of(pair: tuple) -> float:
            s, t = pair
            more = more_t * (second.get(t, 0) + third.get(t, 0) + 0.5)
            return of_s.get(s, 0) + math.log((begin.get(pair, 0) + more) / (inner.get(pair, 0) + more))
        return of

    def mean(self, pairs: dict) -> float:
        """The mean of these odds, {two signs: how often}"""
        return sum(k * self.odds(pair) for pair, k in pairs.items()) / sum(pairs.values())

    @functools.cached_property
    def ends(self) -> tuple:
        """The ends of the scale: the mean for the second and third signs of these words, and for their beginnings"""
        begin, inner = self.pairs
        return self.mean({pair: k for pair, k in inner.items() if consonant(pair[0])}), self.mean(begin)

    def two_signs(self, after: list) -> float:
        """Where the first two signs after p lie between these ends"""
        low, high = self.ends
        behind = collections.Counter(w[1:3] for w in after if consonant(w[1]))
        return round((self.mean(behind) - low) / (high - low), 2)


# --------------------------------------------------------------------------------------------------- drawing the lists
def by_first_sign(words, p: str) -> tuple:
    """(the words that begin with p, those that begin with another sign that has a consonant)"""
    return [w for w in words if w[0] == p], [w for w in words if w[0] != p and consonant(w[0])]


def pot(words) -> dict:
    """{number of signs: the words of this length, each as often as it occurs}; under 0 all of them"""
    out = {0: list(words)}
    for w in out[0]:
        out.setdefault(len(w), []).append(w)
    return out


@functools.cache
def lengths(number: int) -> dict:
    """How many of so many words have three signs, four signs ..., if they have the lengths of Linear A's words"""
    exact = {n: number * k / sum(SIZE.values()) for n, k in SIZE.items()}
    out = {n: math.floor(x) for n, x in exact.items()}
    for n in sorted(SIZE, key=lambda n: out[n] - exact[n])[:number - sum(out.values())]:
        out[n] += 1
    return out


def put(got: dict, words: list, number: int, rng: random.Random) -> int:
    """Puts so many new words by lot into `got`; gives back how many are lacking"""
    left = list(words) if number else []
    while number and left:
        i = int(rng.random() * len(left))
        w, left[i] = left[i], left[-1]
        left.pop()
        if w not in got:
            got[w] = None
            number -= 1
    return number


def drawn(parts: list, number: int, rng: random.Random, without=frozenset()) -> list:
    """So many different words by lot, with the lengths of Linear A's. `parts`: [(share, pot)]. Where a length runs out,
    other words of the same list take the place, and where a list runs out, words of the others, the first one first"""
    got, lack = dict.fromkeys(without), 0
    cuts = [round(number * x) for x in itertools.accumulate((share for share, _ in parts), initial=0)]
    for (_, some), low, high in zip(parts, cuts, cuts[1:]):
        short = sum(put(got, some.get(n, []), k, rng) for n, k in lengths(high - low).items())
        lack += put(got, some[0], short, rng)
    for _, some in parts:
        lack = put(got, some[0], lack, rng)
    return [w for w in got if w not in without]


def a_list(parts: list, rng: random.Random) -> tuple:
    """A list like Linear A's: 66 words in p, 275 in a consonant. `parts`: [(share, (pot in p, pot of the others))]"""
    return tuple(drawn([(share, pots[i]) for share, pots in parts], number, rng)
                 for i, number in enumerate((IN_A, IN_A_CONSONANT)))


@functools.cache
def with_i_and_u(sign: str) -> str:
    """The same sign with e read as i and o as u"""
    return sign.replace("e", "i").replace("o", "u")


# ------------------------------------------------------------------------------------------------------ the known lists
class Known:
    """R770's lists of names and words in known languages, in signs. A list is called "persons|Ghana"; under "mixtures|"
    stands the text of a mixture"""

    def __init__(self):
        self.lists = R770.the_lists()

    @functools.cache
    def signs(self, name: str) -> list:
        """The words of a list, of two to eight signs, each as often as it occurs there"""
        kind, what = name.split("|")
        x = self.lists[kind][what]
        some = R770.as_signs(x["text" if kind == "mixtures" else "words"], x["class"] == "Linear B")
        if name == "places|Georgia":                                               # these have a list of their own
            aside = set(self.signs("places|Abkhazia"))
            some = [w for w in some if w not in aside]
        return some

    @functools.cache
    def pots(self, name: str, p: str) -> tuple:
        """Its words of three signs or more: those that begin with p, and those with another consonant"""
        return tuple(map(pot, by_first_sign([w for w in self.signs(name) if len(w) > 2], p)))

    def with_p(self, name: str, p: str) -> dict:
        """The made-up prefix: p before each word of the list that begins with a consonant"""
        return pot(dict.fromkeys((p, *w) for w in self.signs(name) if len(w) < max(SIZE) and consonant(w[0])))

    def part(self, case: Case) -> str:
        """Among which trials a case belongs"""
        kind, what = case.list.split("|")
        if kind == "mixtures":
            return kind
        words = kind in ("texts", "dictionary") or kind == "ancient" and self.lists[kind][what]["kind"] != "names"
        return "words" if words else "consonant signs" if consonant(case.p) else "names"


def the_cases() -> list:
    """The known cases, as cases.tsv has them"""
    head, *rows = [x.split("\t") for x in CASES_TSV.read_text(encoding="utf-8").splitlines()]
    if tuple(head) != Case._fields:
        raise SystemExit("R771: cases.tsv has other columns; nothing was made.")
    return [Case(*row) for row in rows]


# ---------------------------------------------------------------------------------------------------------- the trials
def names_in_all_states(p: str, own: tuple, foreign: list, made: dict | None, rng: random.Random) -> dict:
    """One draw of a list of names, {state: (words in p, the scale of the others)}. own: the pots of the list; foreign:
    those of all lists without the prefix from other branches; made: the words with the made-up prefix, if the list has
    none"""
    after, others = a_list([(1, own)], rng)
    half, both = a_list([(1 / 2, own), (1 / 2, rng.choice(foreign))], rng)
    scale = Scale(others)
    out = {"names": (after, scale), "half plain": (half, scale), "two languages": (half, Scale(both))}
    some, rest = by_first_sign(R770.misread(after + others, rng), p)
    out["misread"] = some, Scale(rest)
    messy = [tuple(map(with_i_and_u, w)) for w in R770.misread(half + both, rng)]
    some, rest = by_first_sign(messy, with_i_and_u(p))
    out["messy"] = some, Scale(rest)
    if made:
        new, also = (drawn([(1, made)], len(after), rng, without)
                     for without in ({(p, *w) for w in others}, frozenset()))
        rng.shuffle(new)
        rng.shuffle(after)
        for state, share in MADE_UP.items():
            k = round(share * len(after))
            out[state] = new[:k] + after[k:], scale
        out[ALSO_ALONE] = also, scale
    return out


def mixed_list(parts: list, p: str, rng: random.Random) -> dict:
    """One draw of a list of names and words of a text, the same way, as it is and misread"""
    after, others = a_list(parts, rng)
    some, rest = by_first_sign(R770.misread(after + others, rng), p)
    return {"mixed": (after, Scale(others)), "mixed, misread": (some, Scale(rest))}


def as_it_is(part: str, pots: tuple, rng: random.Random) -> dict:
    """One draw of a list that is tried as it is"""
    after, others = a_list([(1, pots)], rng)
    return {part: (after, Scale(others))}


def one_draw(case: Case, known: Known, foreign: list) -> object:
    """The function that makes one draw of this case, {state: (words in p, the scale of the others)}; a list of names is
    tried in all states if there are foreign lists for it"""
    part, pots = known.part(case), lambda name: known.pots(name, case.p)
    if part == "mixtures":                 # persons and places half and half, if both exist; last a quarter of a text
        name = case.list.split("|")[1]
        persons = known.lists["mixtures"][name]["persons"]
        names = [f"persons|{persons}"] * bool(persons) + [f"places|{name}"] * (name in known.lists["places"])
        parts = [*((3 / 4 / len(names), pots(x)) for x in names), (1 / 4, pots(case.list))]
        return functools.partial(mixed_list, parts, case.p)
    if not foreign:
        return functools.partial(as_it_is, part, pots(case.list))
    made = known.with_p(case.list, case.p) if case.label == PLAIN else None
    return functools.partial(names_in_all_states, case.p, pots(case.list), foreign, made)


def without_the_prefix(case: Case, known: Known, cases: list) -> list:
    """The pots of the lists of names from other branches in which p is a mere first sound"""
    return [known.pots(x.list, x.p) for x in cases if (x.p, x.label) == (case.p, PLAIN) and x.branch != case.branch
            and known.part(x) == "names"]


def tried(case: Case, known: Known, foreign: list = (), draws: int = 0) -> dict:
    """{state: {count: its values}} for one case, in 100 draws or as many as asked for. Each has a random generator of
    its own"""
    draw, found = one_draw(case, known, foreign), collections.defaultdict(lambda: collections.defaultdict(list))
    for i in range(draws or DRAWS):
        for state, (after, scale) in draw(random.Random(f"r771/{case.list}/{case.p}/{i}")).items():
            found[state]["W"].append(scale.one_sign(after))
            if state in WITH_TWO:
                found[state]["two signs"].append(scale.two_signs(after))
    return found


def passing(values: list, line: float) -> float:
    """Of 100 draws, how many reach the line"""
    return 100 * sum(v >= line for v in values) / len(values)


def row(case: Case, known: Known, found: dict) -> dict:
    """What trials.json keeps of a case: what it is; how many different words its list has in p and in another
    consonant, and of 100 of the latter how many begin with one of the five commonest signs; for each state the mean W
    and how many of 100 draws pass, then the same for two signs"""
    out = {k: getattr(case, k) for k in ("list", "p", "label", "half", "branch", "family")}
    if not case.list.startswith("mixtures"):
        after, others = (set(some[0]) for some in known.pots(case.list, case.p))
        five = collections.Counter(w[0] for w in others).most_common(5)
        out |= {"words in p": len(after), "others": len(others),
                "five commonest": round(100 * sum(k for _, k in five) / len(others), 1)}
    for state, counts in found.items():
        out[state] = [x for count, values in counts.items() for x in (
            round(statistics.fmean(values), 2), round(passing(values, LINES[state if state in LINES else count])))]
    if "names" in found:
        out["W 0.20 or less"] = sum(v <= 0.2 for v in found["names"]["W"])
    return out


def averages(rows: list, value) -> list:
    """The mean of a value of the rows if every list, every branch or every family of languages has the same weight.
    The p of one list are averaged first"""
    lists, out = collections.defaultdict(list), []
    for r in rows:
        lists[r["list"], r["branch"], r["family"]].append(value(r))
    for place in range(3):
        groups = collections.defaultdict(list)
        for key, values in lists.items():
            groups[key[place]].append(statistics.fmean(values))
        out.append(statistics.fmean(map(statistics.fmean, groups.values())))
    return out


def lowest_line(some: list) -> float:
    """The lowest hundredth that on average fewer than 5 of 100 draws reach, whatever has the same weight. some: [(case,
    its values)]"""
    rows = [{**case._asdict(), "values": values} for case, values in some]
    most = lambda line: max(averages(rows, lambda r: passing(r["values"], line)))
    return bisect.bisect_left(range(300), True, key=lambda k: most(k / 100) < FEW) / 100


def part_trials(part: str, known: Known, cases: list) -> list:
    """The rows of one part"""
    out = []
    for case in cases:
        if known.part(case) == part:
            foreign = without_the_prefix(case, known, cases) if part == "names" and case.label != PARTLY else ()
            out.append(row(case, known, tried(case, known, foreign)))
    return out


def the_lines(known: Known, cases: list) -> dict:
    """{state: {count: the line that its plain lists of half A alone would give}}. The lists are drawn as they are, 500
    times; the first hundred draws are those of the trials"""
    some, out = collections.defaultdict(list), collections.defaultdict(dict)
    for case in cases:
        if (case.label, case.half) == (PLAIN, "A"):
            for state, counts in tried(case, known, draws=FOR_THE_LINES).items():
                for count, values in counts.items():
                    some[state, count].append((case, values))
    for (state, count), found in some.items():
        out[state][count] = lowest_line(found)
    return dict(out)


# ------------------------------------------------------------------------------------------------- why it does not work
def whole_lists(known: Known, cases: list, least: int = 150) -> list:
    """[list, p, label, W] of whole lists of names, every word once, with 150 words in p or more: is it only that the
    drawn lists are short?"""
    out = []
    for case in cases:
        if known.part(case) == "names":
            after, others = (list(dict.fromkeys(some[0])) for some in known.pots(case.list, case.p))
            if len(after) >= least:
                out.append([case.list, case.p, case.label, Scale(others).one_sign(after)])
    return out


def after_a_in_turkey(known: Known, _=None) -> dict:
    """{consonant: of 100 names of persons in Turkey how many have it after a-; of 100 in a consonant how many begin
    with it, and how many have it in the second place}, without second signs that are plain vowels"""
    after, others = (dict.fromkeys(some[0]) for some in known.pots("persons|Turkey", "a"))
    heaps = [collections.Counter(filter(None, (consonant(w[place]) for w in words)))
             for words, place in ((after, 1), (others, 0), (others, 1))]
    return {c: [round(100 * heap[c] / heap.total()) for heap in heaps] for c in ("k", "r")}


def in_a(known: Known, cases: list) -> dict:
    """{list: [its different words of three signs or more, of 100 how many begin with a-]}: names from languages that
    prefer endings and ancient ones, but no list in which a- is a prefix, as a rule or partly; Linear B's accounts"""
    aside, out = {x.list for x in cases if x.p == "a" and x.label != PLAIN}, {}
    for kind in ("persons", "places", "ancient"):
        for what, x in known.lists[kind].items():
            name, fits = f"{kind}|{what}", x["class"] == R770.WITHOUT
            if kind == "ancient":
                fits = x["class"] in ("ancient", "Linear B") and x["kind"] in ("names", "accounts")
            words = {w for w in known.signs(name) if len(w) > 2} if fits and name not in aside else ()
            if len(words) >= 100:
                out[name] = [len(words), round(100 * sum(w[0] == "a" for w in words) / len(words), 1)]
    return out


# -------------------------------------------------------------------------------------------------- what is kept of it
def summary(rows: list) -> dict:
    """{group of lists: {state: {label: {half: rates}}}}: of 100 lists how many pass, and the mean value, for W and,
    where it was tried, for two signs; each a mean over lists, over branches and over families"""
    out = {}
    for group, (fits, states) in GROUPS.items():
        for state, label, half in itertools.product(states, LABELS, ("A", "B", "both")):
            some = [r for r in rows if state in r and r["label"] == label and half in (r["half"], "both") and fits(r)]
            if some:
                mean = lambda i: [round(x, 2) for x in averages(some, lambda r: r[state][i])]
                rates = {"how many": [len({r[k] for r in some}) for k in ("list", "branch", "family")],
                         "W": mean(1), "mean W": mean(0)}
                if state in WITH_TWO:
                    rates |= {"two signs": mean(3), "mean of two signs": mean(2)}
                out.setdefault(group, {}).setdefault(state, {}).setdefault(label, {})[half] = rates
    return out


def quartiles(some: list) -> list:
    """The numbers below which a quarter, half and three quarters of the lists lie"""
    return statistics.quantiles(some, n=4, method="inclusive")


def could_have_it(plain: float) -> int:
    """How many of the 66 words in A- could have a prefix, if of 100 words without it so many begin with a mere a-"""
    return max(0, round((IN_A - plain / 100 * ALL) / (1 - plain / 100)))


def a_in_short(shares: dict) -> dict:
    """{kind of lists: of 100 words how many begin with a-}, from the list with the fewest to that with the most, for
    the many modern ones their quartiles; Linear A; and how many of its words in A- could have a prefix, if as many of
    the others begin with a mere A- as in the middle one of the modern lists, of the ancient ones, or by the quartiles
    of both"""
    of = {"modern names": [], "ancient names": [], "Linear B, names": [], "Linear B, accounts": []}
    for name, (_, share) in shares.items():
        of["modern names" if not name.startswith("ancient") else "ancient names" if "Linear B" not in name else
           "Linear B, accounts" if "accounts" in name else "Linear B, names"].append(share)
    modern, ancient, tablets, accounts = map(sorted, of.values())
    both, digit = quartiles(modern + ancient), lambda some: [round(x, 1) for x in some]
    return {"modern names": {"lists": len(modern), "quartiles": digit(quartiles(modern))}, "ancient names": ancient,
            "Linear B, names": tablets, "Linear B, accounts": accounts, "Linear A": round(100 * IN_A / ALL, 1),
            "modern and ancient names, quartiles": digit(both),
            "so many of Linear A's 66 could have a prefix": {
                "by the middle one of the modern lists": could_have_it(statistics.median(modern)),
                "of the ancient ones": could_have_it(statistics.median(ancient)),
                "by the quartiles of both together": [could_have_it(x) for x in both]}}


def by_the_rule(own: dict) -> dict:
    """The lines that the plain lists of half A give: the highest of those that names, mixtures, misread mixtures and
    words would give alone; signs with a consonant have a line of their own"""
    alone = [lines for state, lines in own.items() if state != "consonant signs"]
    highest = lambda count: max(lines[count] for lines in alone if count in lines)
    return {"W": highest("W"), "two signs": highest("two signs"), "consonant signs": own["consonant signs"]["W"]}


def as_json(d: dict) -> str:
    """The report as JSON, one line for each case and each small part"""
    one = lambda x: json.dumps(x, ensure_ascii=False)
    inside = {list: lambda v: "[\n  " + ",\n  ".join(map(one, v)) + "\n ]",
              dict: lambda v: "{\n  " + ",\n  ".join(f"{one(k)}: {one(x)}" for k, x in v.items()) + "\n }"}
    return "{\n" + ",\n".join(f" {one(k)}: {inside.get(type(v), one)(v)}" for k, v in d.items()) + "\n}\n"


TRIALS = ("names", "mixtures", "words", "consonant signs")
OWN, TURKEY = "lines that each state alone would give", "after a- in the names of persons in Turkey"
SHARES, SHORT = "words in a-", "words in a-, in short"
REST = {OWN: the_lines, "whole lists": whole_lists, TURKEY: after_a_in_turkey, SHARES: in_a}
PARTS = {**{part: () for part in TRIALS}, "the lines": (OWN,), "the rest": tuple(REST)[1:]}


def local(asked: list) -> None:
    """Makes all parts of the trials or those named, and puts them into trials.json after each part"""
    known, cases = Known(), the_cases()
    d = json.loads(TRIALS_JSON.read_text(encoding="utf-8")) if asked and TRIALS_JSON.is_file() else {}
    rows = {(r["list"], r["p"]): r for r in d.get("cases", [])}
    for part in asked or PARTS:
        d |= {k: REST[k](known, cases) for k in PARTS[part]}
        if part in TRIALS:
            rows |= {(r["list"], r["p"]): r for r in part_trials(part, known, cases)}
        some = [rows[c.list, c.p] for c in cases if (c.list, c.p) in rows]
        d = {"round": "r771", "what": "trials on known languages; nothing is counted on Linear A",
             "of Linear A, as R770 printed it": {
                 "words in A-": IN_A, "words in a consonant": IN_A_CONSONANT, "all": ALL,
                 "of 100 in a consonant, in the five commonest signs": FIVE},
             "lines": LINES, "rates": summary(some), **{k: d[k] for k in REST if k in d},
             **({SHORT: a_in_short(d[SHARES])} if SHARES in d else {}), "cases": some}
        TRIALS_JSON.write_text(as_json(d), encoding="utf-8", newline="\n")
        print(f"made: {part}", flush=True)
    if OWN in d and by_the_rule(d[OWN]) != LINES:
        print(f"By the rule the lines are {by_the_rule(d[OWN])}: put them into LINES and make the trials again.")


# ---------------------------------------------------------------------------------------------------------- the report
def three(some: list, digits: int = 0) -> str:
    """Every list, every branch and every family with the same weight"""
    return " / ".join(f"{x:.{digits}f}" for x in some)


def name_of(some_list: str) -> str:
    """"persons|Ghana" in words"""
    kind, what = some_list.split("|")
    return what if kind == "ancient" else f"{what}, {kind}"


def table_lines(d: dict, title: str, group: str, states, labels=(PREFIX, PLAIN), count: str = "W") -> list:
    """A table: for each state and label the rates in half A, in half B and in both, and the mean value"""
    out = ["", title, f"{'':46s}{'half A':17s}{'half B':17s}{'both':17s}mean"]
    for state in states:
        out.append(STATES[state])
        for label in labels:
            if halves := d["rates"][group][state].get(label):
                both, told = halves["both"], "a made-up prefix" if state.startswith("made up") else WHAT[label]
                cells = "".join(f"{three(halves[h][count]) if h in halves else '':17s}" for h in ("A", "B", "both"))
                mean = three(both["mean W" if count == "W" else "mean of two signs"], 2)
                out.append(f"   {told + ' ({}, {}, {})'.format(*both['how many']):43s}{cells}{mean}")
    return out


def tables(d: dict) -> list:
    """All tables of rates"""
    lines, made, varied = d["lines"], (*MADE_UP, ALSO_ALONE), GROUPS[VARIED][1]
    real = [state for state in STATES if state not in (*made, "consonant signs")]
    return [
        *table_lines(d, "ONE SIGN AFTER p (in brackets: how many lists, branches, families)", "all lists", real,
                     LABELS),
        *table_lines(d, f"TWO SIGNS AFTER p (the line is {lines['two signs']:.2f})", "all lists",
                     ("names", "half plain", "messy"), count="two signs"),
        *table_lines(d, "A MADE-UP PREFIX in the lists without one: one sign after p", "all lists", made, (PLAIN,)),
        *table_lines(d, "the same: two signs after p", "all lists", made, (PLAIN,), "two signs"),
        *table_lines(d, f"p IS A SIGN WITH A CONSONANT (the line is {lines['consonant signs']:.2f})", "all lists",
                     ("consonant signs",), LABELS),
        *table_lines(d, "p IS A-: one sign after it", "p is a-", GROUPS["p is a-"][1]),
        *table_lines(d, "the same: two signs", "p is a-", GROUPS["p is a-"][1], count="two signs"),
        *table_lines(d, "FIRST SIGNS AS VARIED AS IN LINEAR A: the five commonest begin at most 40 of 100 words in a "
                     f"consonant (Linear A {FIVE})", VARIED, varied),
        *table_lines(d, "the same: two signs after p", VARIED, varied[:-1], count="two signs"),
        *(x for group in tuple(GROUPS)[3:] for x in table_lines(
            d, f"WHERE THE PREFIXES WERE FOUND: {group}", group, ("names",), (PREFIX,)))]


def part_lines(title: str, some) -> list:
    """An empty line, a title, and lines that are set in"""
    return ["", *title.split("\n"), *(f"   {x}" for x in some)]


def worth(rates: dict) -> list:
    """How many lists with a prefix pass for each one without, by the rates of one state"""
    both = (rates[label]["both"]["W"] for label in (PREFIX, PLAIN))
    return [a / b if b else math.inf for a, b in zip(*both)]


def lines_and_values(d: dict) -> list:
    """How the lines were drawn, and what a high and a low W would say"""
    names = [r for r in d["cases"] if "names" in r]
    low = {label: averages([r for r in names if r["label"] == label], lambda r: r["W 0.20 or less"])
           for label in (PREFIX, PLAIN)}
    return [
        *part_lines("HOW THE LINES WERE DRAWN: the lowest hundredth that fewer than 5 of 100 plain lists of half A "
                    "reach.\nThe highest one counts; a sign with a consonant has a line of its own", (
                        f"{STATES[state]}: " + ", ".join(f"{count} {line:.2f}" for count, line in some.items())
                        for state, some in d[OWN].items())),
        *part_lines("WHAT IT WOULD BE WORTH IF A LIST PASSES: for each list without a prefix so many with one pass", (
            f"{STATES[state]}{', ' + group if group == VARIED else ''}: {three(worth(d['rates'][group][state]), 1)}"
            for group in ("all lists", VARIED) for state in ("names", "messy"))),
        *part_lines("A LOW W SAYS NOTHING: of 100 lists of names so many have 0.20 or less", (
            f"{WHAT[label]}: {three(some)}" for label, some in low.items()))]


def reasons(d: dict) -> list:
    """Why it does not work: not the short lists, but other prefixes, the sound after a first vowel, plain words"""
    whole = {label: sorted(x[3] for x in d["whole lists"] if x[2] == label) for label in (PREFIX, PLAIN)}
    five = {label: {r["list"]: r["five commonest"] for r in d["cases"] if "names" in r and r["label"] == label}
            for label in (PREFIX, PLAIN)}
    a, line, told = d[SHORT], d["lines"]["W"], lambda some: ", ".join(map(str, some))
    low, middle, high = a["modern names"]["quartiles"]
    by_modern, by_ancient, by_both = a["so many of Linear A's 66 could have a prefix"].values()
    return [
        *part_lines("IT IS NOT THAT THE LISTS ARE SHORT: W of whole lists of names with 150 words in p or more", (
            f"{WHAT[label]}: {len(v)} cases, the middle one {statistics.median(v):.2f}; 0.06 or less in "
            f"{sum(x <= 0.06 for x in v)}, {line:.2f} or more in {sum(x >= line for x in v)}"
            for label, v in whole.items())),
        *part_lines("OTHER PREFIXES IN THE SAME LANGUAGES: lists of names in which the five commonest first signs "
                    f"with a\nconsonant begin more than 40 of 100 words (in Linear A {FIVE})", (
                        f"{WHAT[label]}: {sum(x > 40 for x in v.values())} of {len(v)}" for label, v in five.items())),
        *part_lines("THE SOUND AFTER A MERE FIRST VOWEL: of 100 names of persons in Turkey after a-; of the other "
                    "names at\nthe beginning, in the second place", (
                        f"{c}: {x}; {f}, {s}" for c, (x, f, s) in d[TURKEY].items())),
        *part_lines("PLAIN WORDS IN a-: of 100 words so many begin with it", (
            f"modern names, {a['modern names']['lists']} lists: a quarter of them has less than {low}, half less than "
            f"{middle}, three quarters less than {high}",
            *(f"{kind}: {told(a[kind])}" for kind in ("ancient names", "Linear B, names", "Linear B, accounts")),
            f"Linear A: {a['Linear A']} ({IN_A} of {ALL})",
            f"if as many of the others begin with a mere A- as in the middle one of the modern lists, {by_modern} of "
            f"its {IN_A}",
            f"   words in A- could have a prefix; as in the middle one of the ancient lists, {by_ancient}",
            "   (modern and ancient lists together, a quarter, half and three quarters of them, "
            f"{told(a['modern and ancient names, quartiles'])}: {told(by_both)})"))]


def one_by_one(d: dict) -> list:
    """The cases of names, those without a prefix only if 5 of 100 lists pass"""
    def line(r: dict) -> str:
        messy = [f"{r['messy'][i]:4d}" if "messy" in r else "   -" for i in (1, 3)]
        return (f"{name_of(r['list']) + ' ' + r['p'] + '-':53s}{r['branch']:14s}{r['names'][0]:.2f} {r['names'][1]:4d} "
                f"{messy[0]}   {r['names'][2]:.2f} {r['names'][3]:4d} {messy[1]}")
    some = [r for r in d["cases"] if "names" in r and (r["label"] != PLAIN or r["names"][1] >= FEW)]
    some.sort(key=lambda r: (-r["names"][1], -r["names"][0], r["list"], r["p"]))
    return [x for label in LABELS for x in part_lines(
        f"NAMES ONE BY ONE, p is {WHAT[label]}{' (if 5 pass or more)' if label == PLAIN else ''}: mean W; how many of "
        "100 lists pass, how many\nin the messy state; the same for two signs",
        (line(r) for r in some if r["label"] == label))]


def text(d: dict) -> str:
    """What is printed of trials.json"""
    line, other = d["lines"]["W"], IN_A_CONSONANT
    head = f"""R771 -- IS A- A PREFIX? THE SIGN THAT FOLLOWS IT, TRIED ON KNOWN LANGUAGES
(a way that was tried and given up; nothing is counted on Linear A)

Lists in known languages, as long as Linear A's: {IN_A} words begin with p, {other} with a consonant. By the grammar p
is a prefix there or a mere first sound. W says whether the signs after p are like first signs (1) or like second signs
(0). A list passes if W is {line:.2f} or more. Of 100 lists so many pass; three numbers: every list, every branch, every
family of languages has the same weight. The line was drawn on the languages of half A; those of half B were kept
aside for the trial."""
    parts = [head, *tables(d), *lines_and_values(d), *reasons(d), *one_by_one(d)]
    return "\n".join(x.rstrip() for x in parts) + "\n"


def main(argv: list) -> None:
    if argv[:1] == ["--local"] and set(argv[1:]) <= set(PARTS):
        local(argv[1:])
    elif argv:
        raise SystemExit("R771: nothing was made. Without arguments the results are printed; --local [part ..] makes "
                         f"the trials, all of them or these parts: {', '.join(PARTS)}.")
    d = json.loads(TRIALS_JSON.read_text(encoding="utf-8"))
    missing = [x for x in (*REST, *STATES) if x not in d and x not in d["rates"].get("all lists", {})]
    if missing:
        raise SystemExit(f"R771: trials.json is not whole; still to be made: {', '.join(missing)}.")
    found = text(d)
    OUT_RESULTS.write_text(found, encoding="utf-8", newline="\n")
    print(found, end="")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
