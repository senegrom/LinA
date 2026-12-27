"""
R770 (registered: docs/R770_BEGINNINGS_AND_ENDS_REGISTRATION.md): DO LINEAR A'S WORDS BEGIN WITH FEWER DIFFERENT SIGNS
THAN THEY END WITH?
======================================================================================================================

Why. Y. Duhoux and B. Davis take pairs of words such as PA-RA-NE and A-PA-RA-NE as evidence that Linear A has prefixes.
In lists of names from known languages such pairs tell little (part A: known cases, no test). Another count tells more
there: where many words share a few prefixes, the words begin with fewer different signs than they end with; where many
share a few endings, it is the other way round (part B: the registered test).

WHAT IS READ. The corpus of 25 December 2026, texts of every kind, by the rules of R761 and R767 for whole words.
- A broken word does not count, nor a word with a lost sign directly beside it, nor one with a sign that cannot be read
  or a sign for a vessel, a spice or wine, nor the words of account KU-RO, PO-TO-KU-RO, KI-RO and SA-RA2, nor a group of
  more than ten signs. A word that the editors doubt counts like any other.
- A word counts once, however often it occurs. Every word counts, and not one of each front as in R767, since here the
  last sign matters.
- A special sign counts like the plain one (RA2 as RA, PA3 as PA, AU as A).

PART B, THE TEST. The words of three signs or more whose first and last sign have a known sound. The variety of the
signs in one place of the words is their entropy in bits; at one bit more the signs are as varied as if twice as many
were in use, all equally often. ("Fewer different signs" is short for less variety: a place can have more different
signs and still less variety, if a few of them stand in most words.)
    E = variety of the last signs - variety of the first signs
THE LABEL
    FEW_BEGINNINGS   E is +0.50 or more with all these words, and also without those that begin with a plain vowel
    VOWELS_FIRST     E is +0.50 or more with all these words, but not without those that begin with a plain vowel
    FEW_ENDS         E is -0.50 or less with all these words
    OPEN             everything else
The lines hold for the numbers as they are, not as they are printed. The second count, without the words in a plain
vowel, keeps two findings apart. One sign stands for all words that begin with the same vowel, whatever the vowel is
there for: in suffixing languages E rises with the share of such words. Prefixes that are plain vowels themselves, such
as A- and I-, bring VOWELS_FIRST and never FEW_BEGINNINGS; but so does anything else that lets many words begin with a
vowel.

PART A, THE PAIRS, without a label: words of four signs or more that are another word and ONE sign, at the front or at
the end; and how many known lists have about the same two numbers.

BESIDE IT, without weight and without a label: the middle 95% of E when the words are drawn again; the accounts alone,
Haghia Triada, the other places; clear readings alone (the marks of doubt of R758); each family of words once (two words
belong together if they are alike but for one sign at the beginning or at the end); every sign, also those without a
known sound; where E stands among the known lists; and, after all this, the two tables of first and of last signs.

THE KNOWN CASES (--known-case) are lists of names and of other words in languages whose affixes are known (M. Dryer's
classes, WALS chapter 26), written as Linear B would write them and drawn as long as Linear A's list. The lists are not
in the repository; reports/r770/README.md says where they come from.

Usage: r770_beginnings_and_ends.py --registered             checks the hashes of the registration, counts, writes the
                                                            report; only once
       r770_beginnings_and_ends.py --selftest               the reader, the count, the labels and the sentences on cases
                                                            with a known answer
       r770_beginnings_and_ends.py --known-case [part ..]   all parts (some minutes) or those named; needs the folder
                                                            LINA_R770_LISTS
Standard library only. Without one of the three it counts nothing and says so.
"""
from __future__ import annotations

import collections
import functools
import hashlib
import importlib.util
import json
import math
import os
import random
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRATION = ROOT / "docs" / "R770_BEGINNINGS_AND_ENDS_REGISTRATION.md"
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
FOLDER = ROOT / "reports" / "r770"
KNOWN_JSON, KNOWN_TXT = FOLDER / "known_cases.json", FOLDER / "known_cases.txt"
OUT_JSON = FOLDER / "beginnings_and_ends.json"
OUT_RESULTS = ROOT / "analysis" / "r770_beginnings_and_ends_results.txt"
SEED, DRAWS = 770, 2000
UP, DOWN = 0.50, -0.50                                                                      # the two lines, in bits
BEGINNINGS, VOWELS, OPEN, ENDS = LABELS = ("FEW_BEGINNINGS", "VOWELS_FIRST", "OPEN", "FEW_ENDS")

# Linear A by sizes alone: its different whole words by their number of signs, special signs not yet taken as plain ones
SIZE = {2: 153, 3: 239, 4: 116, 5: 46, 6: 15, 7: 4, 8: 3}

# what the registration holds by its hash
PINNED = ("analysis/r770_beginnings_and_ends.py", "analysis/r767_two_consonants.py", "analysis/r761_words_and_towns.py",
          "analysis/r758_clear_readings_alone.py", "reports/r770/known_cases.json", "reports/r761/linear_b_lists.tsv",
          "data/corpus_2026_12_25/linear_a_2026_12_25.json", "data/external/zolden/underdots.tsv",
          "tests/test_r770_beginnings_and_ends.py")

# What will be written; the numbers come from the run and from known_cases.json. First the long sentence, for the report
# and docs/REEVALUATION_2026_09.md: what the published argument is worth, the test, its outcome, the accounts alone.
PAIRS = ("Y. Duhoux and B. Davis take pairs of words such as PA-RA-NE and A-PA-RA-NE as evidence that Linear A has "
         "prefixes. Tried on lists of names in known languages, written as Linear B would write them, such pairs do "
         "not show prefixes: in about half of our modern lists of names from languages that prefer endings (suffixing "
         "languages) as many pairs have the added sign at the front as at the end, or more. Linear A has {front} such "
         "pairs with one sign added at the front and {end} with one added at the end; of 100 modern lists {near_with} "
         "have about these two numbers in languages with prefixes and {near_without} in suffixing ones. (Seven ancient "
         "lists of names, Akkadian, Hebrew and Lycian ones among them, have more at the end, as the accounts of Linear "
         "B do; but no ancient list of names from a prefixing language is at hand.) Davis also concludes, from "
         "prefixes and suffixes in about equal numbers, that the language is not Afroasiatic. That does not follow: of "
         "53 such languages classified in the World Atlas of Language Structures 14 have about as many prefixes as "
         "suffixes or more, all six Berber ones among them. (Davis's other reason, affixes of several syllables around "
         "a root that never changes, is not touched here. And in running text, unlike in names, such pairs do tell: "
         "there {texts_with} of 100 lists with prefixes ({texts_with_families} if every family counts once) have as "
         "many at the front as at the end, and {texts_without} of 100 suffixing ones.)")
TEST = (" A test fixed and published beforehand (R770) asked instead whether the words begin more alike than they end. "
        "It takes the variety of the last signs less that of the first, in bits, in the {words} words of three signs "
        "or more that have a known sound at both ends; at +1 the last signs are as varied as if twice as many were in "
        "use as at the beginning. The value is {E} (95% {low} to {high}), and {without} without the words that begin "
        "with a plain vowel. (In Linear B the names of persons have {names_kn} at Knossos and {names_py} at Pylos, the "
        "words of the tablets {tablets_kn} and {tablets_py}.)")
SENTENCES = {
    BEGINNINGS: " So the words of Linear A begin more alike than they end, by the line fixed beforehand (+0.50, with "
                "and without the words that begin with a plain vowel). Of 100 modern lists {up_with} do so in "
                "languages with prefixes, "
                "{up_little} in languages with little inflection, such as Malagasy and Fijian, and {up_without} in "
                "suffixing ones. None of the seven ancient lists of names does, but two come near to the line (Lycian "
                "{lycian}, Akkadian as a whole {akkadian}), and lists drawn from Hebrew words pass it in {hebrew} of "
                "100 cases. Prefixes other than A- and I- would explain this, but so would articles or a few first "
                "parts of names; the count cannot tell them apart. It names no language and no family.",
    ENDS: " So the words of Linear A end more alike than they begin, by the line fixed beforehand "
          "(\N{MINUS SIGN}0.50). Of 100 modern lists {down_without} do so in suffixing languages and {down_with} in "
          "languages with prefixes; the names of persons in Linear B do so too. In this the words are like the names "
          "of many suffixing languages. That does not exclude prefixes beside the endings, and it names no language "
          "and no family.",
    OPEN: " By the rule fixed beforehand this decides nothing: the value lies between the two lines, "
          "\N{MINUS SIGN}0.50 and +0.50. Of 100 modern lists {as_high} from suffixing languages have a value as high "
          "or higher, and {as_low} from languages with prefixes one as low or lower. The seven ancient lists of names, "
          "none from a prefixing language, lie between {lowest_ancient} and {highest_ancient}; {ancient_as_high} of "
          "them {has} a value as high or higher. So by this rule it counts neither for prefixes nor against them.",
    VOWELS: " So all words together reach the line fixed beforehand (+0.50), but without those that begin with a plain "
            "vowel they do not: these words carry the value over the line. Prefixes such as A- (Duhoux and Davis) and "
            "I- (Davis) can do this. But known lists seldom do: of 100 modern ones {vowels_with} in languages with "
            "prefixes, all from Ghana, and {vowels_without} in suffixing ones. And anything else that lets many words "
            "begin with a vowel would do it too, since one sign stands for all words with the same one: names in "
            "Hausa, many of them Arabic, reach the line only by such words. The further the value falls without these "
            "words, the more this leans towards prefixes of this kind; it does not prove them. It names no language "
            "and no family."}
ACCOUNTS = " In the words of the accounts alone the value is {accounts} ({accounts_words} words)."
# The short form, at most 44 words, for PAPER.md. It follows "Zolden and Tsirkas find more such pairs than chance gives,
# at the beginning of words as at the end" and takes the place of "; ours are too few to decide."
SHORT = "; no proof, since modern names from languages that prefer endings give as many."
SHORT_SENTENCES = {
    BEGINNINGS: " Linear A's words begin clearly more alike than they end (R770, fixed beforehand), as hardly ever in "
                "such names; prefixes other than A-, articles or frequent name parts would explain it.",
    ENDS: " Linear A's words end clearly more alike than they begin (R770, fixed beforehand), as often in such names "
          "and hardly ever in those with prefixes; that does not exclude prefixes.",
    VOWELS: " Linear A's words begin clearly more alike than they end (R770, fixed beforehand), but not without those "
            "that begin with vowels; prefixes such as A- and I- could do this.",
    "above": " Linear A's words begin more alike than they end; {per_cent_as_high} of such lists and {ancient_as_high} "
             "of seven ancient ones do so as much (R770, fixed beforehand: open).",
    "below": " Linear A's words end more alike than they begin; {per_cent_as_low} of lists with prefixes do as much, "
             "{per_cent_as_high} of those with endings less (R770, fixed beforehand: open).",
    "level": " Linear A's words begin as alike as they end (R770, fixed beforehand: open); {per_cent_as_high} of such "
             "lists begin more alike, {per_cent_as_low} with prefixes end so."}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R767 = _load("r770_r767", "analysis/r767_two_consonants.py")                       # the words of Linear A, the sounds
R761 = R767.R761


# --------------------------------------------------------------------------------------------------------- the count
def plain(word: str) -> tuple:
    """The signs of a word, special ones as plain ones (ra2 as ra); a sign without a known sound stays as it is."""
    return tuple("".join(R767.sound(s)) if R767.sound(s) else s for s in word.split("-"))


def counts(word: tuple) -> bool:
    """Whether a word counts in the test: three signs or more, the first and the last one with a known sound"""
    return len(word) > 2 and R767.sound(word[0]) is not None and R767.sound(word[-1]) is not None


def with_a_vowel(word: tuple) -> bool:
    """Whether a word begins with the sign of a plain vowel"""
    sound = R767.sound(word[0])
    return sound is not None and not sound[0]


def variety(votes: dict) -> float:
    """The entropy, in bits, of {sign: how often it stands in this place}"""
    n = sum(votes.values())
    return math.log2(n) - sum(k * math.log2(k) for k in votes.values()) / n


def edges(words, votes: dict | None = None) -> float:
    """E: the variety of the last signs less that of the first. `votes`: {word: its weight}, one for each if not given.
    Nine decimals, so that a value exactly on a line is on it for the computer as well."""
    first, last = collections.Counter(), collections.Counter()
    for w in words:
        k = votes[w] if votes else 1
        first[w[0]] += k
        last[w[-1]] += k
    return round(variety(last) - variety(first), 9) if first else 0.0


def without_vowels(words) -> float:
    """E without the words that begin with a plain vowel"""
    return edges([w for w in words if not with_a_vowel(w)])


def label(e: float, without: float) -> str:
    """`without`: the same value without the words that begin with a plain vowel"""
    if e >= UP:
        return BEGINNINGS if without >= UP else VOWELS
    return ENDS if e <= DOWN else OPEN


def interval(words: list, rng: random.Random, draws: int = DRAWS) -> list:
    """The middle 95% of E if the words are drawn again, with repetition"""
    found = sorted(edges(rng.choices(words, k=len(words))) for _ in range(draws))
    return [found[int(0.025 * draws)], found[math.ceil(0.975 * draws) - 1]]


def one_vote_each(words: list) -> tuple:
    """({word: its part of the one vote of its family}, the number of families). Two words belong to one family if they
    are alike but for one sign at the beginning or at the end: another sign there, or one more."""
    top, seen = {w: w for w in words}, {}

    def head(w: tuple) -> tuple:
        while top[w] != w:
            top[w] = top[top[w]]
            w = top[w]
        return w

    for w in words:
        for part in (("front", w[:-1]), ("back", w[1:])):
            top[head(w)] = head(seen.setdefault(part, w))
            if part[1] in top:
                top[head(w)] = head(part[1])
    size = collections.Counter(map(head, words))
    return {w: 1 / size[head(w)] for w in words}, len(size)


# --------------------------------------------------------------------------------------------------------- the pairs
def pairs(words) -> tuple:
    """Words of four signs or more that are another word and ONE sign: [(word, the other)] with the sign at the front,
    and with the sign at the end"""
    known = set(words)
    return ([(w, w[1:]) for w in words if len(w) > 3 and w[1:] in known],
            [(w, w[:-1]) for w in words if len(w) > 3 and w[:-1] in known])


def by_chance(words) -> float:
    """How many pairs with the sign at the front are to be expected if the signs are dealt anew, place by place, among
    the words of one length"""
    of = collections.defaultdict(list)
    for w in words:
        of[len(w)].append(w)
    places, out = {n: [collections.Counter(c) for c in zip(*some)] for n, some in of.items()}, 0.0
    for n in of:
        if n > 3 and n - 1 in of:
            long, short, both = places[n], places[n - 1], len(of[n]) * len(of[n - 1])
            out += both * math.prod(sum(k * short[i][s] for s, k in long[i + 1].items()) / both for i in range(n - 1))
    return out


def above_chance(k: int, mean: float) -> bool:
    """Whether as many pairs or more have a chance below 0.01 where `mean` are expected (Poisson)"""
    return 1 - sum(math.exp(-mean) * mean ** i / math.factorial(i) for i in range(k)) < 0.01


def measure(words) -> dict:
    """Both counts for a list of different words of two signs or more; and of 100 of them, how many begin with a plain
    vowel"""
    some, (front, end) = [w for w in words if counts(w)], pairs(words)
    added = collections.Counter(w[0] for w, _ in front)
    return {"words": len(some), "E": edges(some), "without": without_vowels(some), "front": len(front), "end": len(end),
            "one sign": max(added.values(), default=0), "by chance": by_chance(words),
            "vowels": 100 * sum(map(with_a_vowel, words)) / len(words)}


# ---------------------------------------------------------------------------------------------- the words of Linear A
def whole_words(corpus: dict, aside: dict | None = None, accounts: bool = False) -> dict:
    """{word in plain signs: the sites where it stands whole}, of ten signs or fewer. R761's reader takes accounts
    alone; for texts of every kind it is told that each of them is a tablet, as in R767."""
    texts = corpus if accounts else {k: {**rec, "support": R761.TABLETS[0]} for k, rec in corpus.items()}
    out = collections.defaultdict(set)
    for w, at in R761.account_words(texts, aside).items():
        if w.count("-") < R767.LONGEST:
            out[plain(w)] |= at
    return dict(out)


def table_of(words: list, place: int) -> dict:
    """{sign: how many words have it in this place}, the commonest first"""
    return dict(sorted(collections.Counter(w[place].upper() for w in words).items(), key=lambda x: (-x[1], x[0])))


def count(corpus: dict, doubtful: dict, draws: int = DRAWS) -> dict:
    """All that the registered run finds. `doubtful`: the marked tokens of R758."""
    mine, accounts, clear = whole_words(corpus), whole_words(corpus, accounts=True), whole_words(corpus, doubtful)
    tested = [w for w in mine if counts(w)]
    e, without, (votes, families) = edges(tested), without_vowels(tested), one_vote_each(tested)
    parts = {"the accounts alone": [w for w in accounts if counts(w)],
             "Haghia Triada": [w for w in tested if R761.HT in mine[w]],
             "found only elsewhere": [w for w in tested if R761.HT not in mine[w]],
             "clear readings alone": [w for w in clear if counts(w)],
             "every sign, also without a known sound": [w for w in mine if len(w) > 2]}
    beside = {name: {"words": len(some), "E": edges(some)} for name, some in parts.items()}
    beside["each family of words once"] = {"words": len(tested), "families": families, "E": edges(tested, votes)}
    front, end = pairs(mine)
    show = lambda some: [" / ".join("-".join(w).upper() for w in pair) for pair in some]
    return {"words": {"all": len(mine), "of three signs or more": sum(len(w) > 2 for w in mine), "tested": len(tested)},
            "decides": {"words": len(tested), "E": e, "interval": interval(tested, random.Random(SEED), draws),
                        "without_vowels": {"words": sum(not with_a_vowel(w) for w in tested), "E": without},
                        "label": label(e, without)},
            "beside_it": beside,
            "pairs": {"front": len(front), "end": len(end), "front_by_chance": by_chance(mine),
                      "added_at_the_front": table_of([w for w, _ in front], 0),
                      "the_front_pairs": show(front), "the_end_pairs": show(end)},
            "first_signs": table_of(tested, 0), "last_signs": table_of(tested, -1)}


# ------------------------------------------------------------------------------------------- where the known lists lie
SIDES = WITH, WITHOUT, LITTLE = ("with prefixes", "suffixing", "little affixation")
KINDS = {"persons": "names of persons", "places": "names of places",
         "mixed": "three quarters names, a quarter of a text", "misread": "the same, a tenth of the signs misread",
         "texts": "words of a text", "dictionary": "words of a dictionary"}
FOUR = tuple(KINDS)[:4]                                                       # the kinds that the sentences speak of
SITES = {"Knossos": "kn", "Pylos": "py"}
PERSONS = {site: f"Linear B, names of persons, {site}" for site in SITES}
TABLETS = {site: f"Linear B, whole tablets of {site}" for site in SITES}
IN_WORDS = ("none", "one", "two", "three", "four", "five", "six", "seven")


def lists_of(known: dict, kind: str, side: str) -> list:
    """The rows of one kind and one side that have draws, each language once"""
    part = "mixtures" if kind in ("mixed", "misread") else kind
    return [r for r in known[part] if r["kind"] == kind and r["class"] == side and r["draws"] and not r.get("double")]


def ancient(known: dict, kind: str = "names", side: str = "ancient") -> dict:
    """{list: its row}: the ancient lists that have draws, or those of Linear B"""
    return {r["list"]: r for r in known["ancient"] if (r["class"], r["kind"]) == (side, kind) and r["draws"]}


def of_rows(rows: list, value, families: bool = False) -> float:
    """The mean of some value over lists, every language with the same weight, or every family"""
    if not families:
        return statistics.mean(map(value, rows))
    of = collections.defaultdict(list)
    for r in rows:
        of[r["family"]].append(value(r))
    return statistics.mean(map(statistics.mean, of.values()))


def drawn_again(rows: list, value, draws: int = 4000) -> tuple:
    """The middle 95% of that mean if the languages are drawn again, with repetition"""
    rng, some = random.Random(SEED), list(map(value, rows))
    found = sorted(statistics.fmean(rng.choices(some, k=len(some))) for _ in range(draws))
    return found[int(0.025 * draws)], found[math.ceil(0.975 * draws) - 1]


@functools.lru_cache(None)
def in_numbers(line: str) -> tuple:
    return tuple(map(int, line.split()))


def each(row: dict, key: str) -> tuple:
    """The draws of a list one by one: E in thousandths, or the pairs"""
    return in_numbers(row["each"][key])


def of_draws(row: dict, hit) -> float:
    """Of 100 draws of a list, how many are a hit by E in thousandths and by their pairs"""
    return 100 * sum(map(hit, each(row, "E"), each(row, "front"), each(row, "end"))) / row["draws"]


def by_kind(known: dict, hit) -> dict:
    """{kind: {side: of 100 lists, how many are a hit}} for the four kinds of the sentences; hit(side) gives the test"""
    return {kind: {side: of_rows(rows, lambda r: of_draws(r, hit(side))) for side in SIDES
                   if (rows := lists_of(known, kind, side))} for kind in FOUR}


def standing(e: float, known: dict) -> dict:
    """Of 100 lists as long as Linear A's, how many from suffixing languages and from those with little affixation have
    a value as high as e or higher, and how many from languages with prefixes one as low or lower"""
    t = round(1000 * e)
    return by_kind(known, lambda side: (lambda v, f, b: v <= t) if side == WITH else (lambda v, f, b: v >= t))


def near(front: int, end: int, known: dict) -> dict:
    """Of 100 such lists, how many have these numbers of pairs, or one more or less of each"""
    return by_kind(known, lambda side: lambda v, f, b: abs(f - front) <= 1 and abs(b - end) <= 1)


# ----------------------------------------------------------------------------------------------- what will be written
def shown(x: float) -> str:
    """A value of E with its sign and two decimals, or as many as it needs to stand on its own side of the lines"""
    text = R767.shown(x, (DOWN, UP))
    return text if text.startswith("\N{MINUS SIGN}") or not float(text) else "+" + text


def one_of(table: dict, side: str) -> str:
    """The lowest and the highest rate of one side over the kinds, in words"""
    return R767.of_100(*(v[side] for v in table.values() if side in v))


def per_cent(rate: str) -> str:
    """The same with the sign for per cent, for the short sentences"""
    return {"none": "none", "fewer than 1": "under 1%"}.get(rate, f"{rate}%")


def form(e: float, without: float) -> str:
    """Which short sentence: that of a label, or one of the three of OPEN"""
    named = label(e, without)
    return named if named != OPEN else "level" if not float(f"{e:.2f}") else "above" if e > 0 else "below"


def quoted(known: dict) -> dict:
    """What the sentences take from the known cases alone"""
    rate = lambda side, value: one_of({kind: {side: of_rows(rows, value)} for kind in FOUR
                                       if (rows := lists_of(known, kind, side))}, side)
    up, vowels, down = (lambda r: r[BEGINNINGS], lambda r: r[VOWELS], lambda r: r[ENDS])
    texts = lambda side, families=False: "{:.0f}".format(  # in running text: as many pairs at the front as at the end
        of_rows(lists_of(known, "texts", side), lambda r: r["as many at the front"], families))
    old, tablets = ancient(known), ancient(known, "accounts", "Linear B")
    names, values = ancient(known, "names", "Linear B"), sorted(r["E"] for r in old.values())
    return {"up_with": rate(WITH, up), "up_without": rate(WITHOUT, up), "up_little": rate(LITTLE, up),
            "down_with": rate(WITH, down), "down_without": rate(WITHOUT, down), "vowels_with": rate(WITH, vowels),
            "vowels_without": rate(WITHOUT, vowels), "texts_with": texts(WITH), "texts_without": texts(WITHOUT),
            "texts_with_families": texts(WITH, True), "lycian": shown(old["Lycian names"]["E"]),
            "akkadian": shown(old["Akkadian names of persons"]["whole"]["E"]),
            "hebrew": f"{ancient(known, 'words')['Hebrew words'][BEGINNINGS]:.0f}",
            "lowest_ancient": shown(values[0]), "highest_ancient": shown(values[-1]),
            **{f"names_{k}": shown(names[PERSONS[site]]["E"]) for site, k in SITES.items()},
            **{f"tablets_{k}": shown(tablets[TABLETS[site]]["E"]) for site, k in SITES.items()}}


def numbers(d: dict, known: dict) -> dict:
    """All numbers for the sentences"""
    x, accounts, p = d["decides"], d["beside_it"]["the accounts alone"], d["pairs"]
    stands, alike = standing(x["E"], known), near(p["front"], p["end"], known)
    old = sum(round(1000 * r["E"]) >= round(1000 * x["E"]) for r in ancient(known).values())
    as_high, as_low = one_of(stands, WITHOUT), one_of(stands, WITH)
    return {**quoted(known), "front": p["front"], "end": p["end"], "near_with": one_of(alike, WITH),
            "near_without": one_of(alike, WITHOUT), "words": x["words"], "E": shown(x["E"]),
            "low": shown(x["interval"][0]), "high": shown(x["interval"][1]), "without": shown(x["without_vowels"]["E"]),
            "as_high": as_high, "as_low": as_low, "per_cent_as_high": per_cent(as_high),
            "per_cent_as_low": per_cent(as_low), "ancient_as_high": IN_WORDS[old], "has": "has" if old == 1 else "have",
            "accounts": shown(accounts["E"]), "accounts_words": accounts["words"]}


def sentence(d: dict, known: dict) -> str:
    """The long sentence that the registration has for this outcome, with its numbers"""
    which = form(d["decides"]["E"], d["decides"]["without_vowels"]["E"])
    return (PAIRS + TEST + SENTENCES.get(which, SENTENCES[OPEN]) + ACCOUNTS).format(**numbers(d, known))


def in_the_paper(d: dict, known: dict) -> str:
    """The short one"""
    which = form(d["decides"]["E"], d["decides"]["without_vowels"]["E"])
    return (SHORT + SHORT_SENTENCES[which]).format(**numbers(d, known))


def results_lines(d: dict, known: dict) -> list:
    x, p, n = d["decides"], d["pairs"], d["words"]
    in_families = lambda v: f" in {v['families']} families" if "families" in v else ""
    cell = lambda v: "no list" if v is None else f"{v:.1f}" if v else "0"

    def rows(table: dict) -> list:
        return [" " * 47 + "".join(f"{side:>19s}" for side in SIDES)] + [
            f"   {KINDS[kind]:44s}" + "".join(f"{cell(table[kind].get(side)):>19s}" for side in SIDES) for kind in FOUR]

    signs = lambda table: "   " + ", ".join(f"{s} {k}" for s, k in table.items())
    old = sorted(ancient(known).items(), key=lambda r: -r[1]["E"])
    return ["R770 -- DO LINEAR A'S WORDS BEGIN WITH FEWER DIFFERENT SIGNS THAN THEY END WITH? (registered)", "",
            f"{n['all']} different whole words, {n['of three signs or more']} of three signs or more, {n['tested']} of "
            "these with a known sound at both ends.",
            "E: the variety of the last signs less that of the first, in bits. The lines are +0.50, with and without",
            "the words that begin with a plain vowel, and \N{MINUS SIGN}0.50.", "",
            f"THE COUNT THAT DECIDES: {x['label']}",
            f"   E {shown(x['E'])}, 95% {shown(x['interval'][0])} to {shown(x['interval'][1])} ({x['words']} words); "
            f"without the words that begin with a plain vowel {shown(x['without_vowels']['E'])} "
            f"({x['without_vowels']['words']} words)", "",
            "WHERE IT STANDS: of 100 lists as long as Linear A's, how many have a value as high or higher (those with",
            "prefixes: as low or lower)", *rows(standing(x["E"], known)),
            "   the seven ancient lists of names: " + ", ".join(f"{name} {shown(r['E'])}" for name, r in old), "",
            "BESIDE IT, without weight and without a label",
            *(f"   {name}: E {shown(v['E'])} ({v['words']} words{in_families(v)})"
              for name, v in d["beside_it"].items()), "",
            "THE PAIRS, without a label: words of four signs or more that are another word and one sign",
            f"   {p['front']} with the sign at the front ({p['front_by_chance']:.1f} if the signs are dealt anew place "
            f"by place), {p['end']} with the sign at the end",
            f"   at the front: {'; '.join(p['the_front_pairs']) or 'none'}",
            f"   at the end: {'; '.join(p['the_end_pairs']) or 'none'}",
            "   of 100 lists as long as Linear A's, how many have these two numbers, or one more or less of each",
            *rows(near(p["front"], p["end"], known)), "", "THE SENTENCE", d["sentence"], "", "IN THE PAPER",
            d["in_the_paper"], "", f"THE FIRST SIGNS of the {x['words']} words", signs(d["first_signs"]),
            "THE LAST SIGNS", signs(d["last_signs"])]


# --------------------------------------------------------------------------------- the known cases: drawing the lists
PARTS = ("persons", "places", "mixtures", "texts", "dictionary", "ancient", "made_up", "foreseen", "interval")
FILES = ("persons", "places", "texts", "dictionary", "ancient", "tablets", "mixtures")
DOUBLES = ("Turkey", "Finland", "Estonia", "Hungary")        # persons by country: their languages have surnames as well
LEAST, MOST = 18, 32              # of 100 words so many begin with a plain vowel: about as in Linear A, where 25 do


def as_signs(words, fold: bool = False) -> list:
    """Words of two to eight signs; `fold`: with special signs as plain ones, as in Linear A"""
    some = (plain(w) if fold else tuple(w.split("-")) for w in words)
    return [w for w in some if 2 <= len(w) <= 8]


def enough(words) -> bool:
    """Whether a list has at least 40 different words of three signs and as many of four"""
    n = collections.Counter(map(len, set(words)))
    return min(n[3], n[4]) >= 40


def by_lot(words: list, rng: random.Random, size: dict = SIZE) -> list:
    """Words by lot until as many different ones of each length are there as Linear A has, or none is left"""
    want, got, left = dict(size), {}, sum(size.values())
    for w in rng.sample(words, len(words)):
        if want.get(len(w), 0) and w not in got:
            got[w] = None
            want[len(w)] -= 1
            left -= 1
            if not left:
                break
    return list(got)


def by_tablets(tablets: list, rng: random.Random) -> list:
    """The same, but whole tablets by lot, as Linear A came to us"""
    want, got = dict(SIZE), {}
    for tablet in rng.sample(tablets, len(tablets)):
        for w in tablet:
            if want.get(len(w), 0) and w not in got:
                got[w] = None
                want[len(w)] -= 1
        if not any(want.values()):
            break
    return list(got)


def mixture(persons: list, places: list, text: list, rng: random.Random) -> list:
    """Three quarters names (persons and places half and half, where both are there), a quarter words of a text"""
    quarter = {n: round(k / 4) for n, k in SIZE.items()}
    rest = {n: SIZE[n] - quarter[n] for n in SIZE}
    words = by_lot(text, rng, quarter)
    if persons and places:
        half = {n: k // 2 for n, k in rest.items()}
        some = by_lot(persons, rng, half)
        taken = set(some)
        words += some + by_lot([w for w in places if w not in taken], rng, {n: rest[n] - half[n] for n in rest})
    else:
        words += by_lot(persons or places, rng, rest)
    return list(dict.fromkeys(words))


def misread(words: list, rng: random.Random, share: float = 0.1) -> list:
    """Every sign is exchanged, with the chance `share`, for any sign of the list"""
    pool = [s for w in words for s in w]
    return list(dict.fromkeys(tuple(rng.choice(pool) if rng.random() < share else s for s in w) for w in words))


# ------------------------------------------------------------------------------- the known cases: counting the lists
def of_the_draws(found: list) -> dict:
    """The means of what measure() found in the draws of one list, and of 100 draws how many are what"""
    of, share = lambda key: [x[key] for x in found], lambda hits: round(100 * sum(hits) / len(found), 1)
    e, tail, middle = sorted(of("E")), len(found) // 20, [x for x in found if 5 <= x["front"] <= 8]
    named = [label(x["E"], x["without"]) for x in found]
    return {"draws": len(found), **{k: round(statistics.mean(of(k)), 3) for k in ("words", "E", "without")},
            "low": round(e[tail], 3), "high": round(e[-1 - tail], 3), "vowels": round(statistics.mean(of("vowels")), 1),
            **{which: share(x == which for x in named) for which in (BEGINNINGS, VOWELS, ENDS)},
            "front": round(statistics.mean(of("front")), 2), "end": round(statistics.mean(of("end")), 2),
            "as many at the front": share(x["front"] >= x["end"] and x["front"] + x["end"] >= 5 for x in found),
            "front above chance": share(above_chance(x["front"], x["by chance"]) for x in found),
            "5 to 8 at the front": len(middle),
            "one sign in two thirds": sum(3 * x["one sign"] >= 2 * x["front"] for x in middle)}


def every_draw(found: list) -> dict:
    """The draws one by one: E in thousandths, the pairs at the front and at the end"""
    line = lambda key, k: " ".join(str(round(k * x[key])) for x in found)
    return {"E": line("E", 1000), "front": line("front", 1), "end": line("end", 1)}


def about(name: str, kind: str, x: dict, **more) -> dict:
    """The head of a row: what the list is. `wals`: Dryer's class (P2 strongly and P1 weakly prefixing, P0 about as
    many of both, S1 weakly and S2 strongly suffixing), or P and S for a country whose languages are of one side"""
    return {"list": name, "kind": kind, **{k: x[k] for k in ("class", "wals", "family") if x.get(k)}, **more}


def counted(name: str, kind: str, x: dict, words: list, keep: bool = False, draws: int = 100, **more) -> dict:
    """The row of one list: whole, and in draws as long as Linear A's (none if it has too few words)"""
    whole = measure(list(dict.fromkeys(words)))
    out = about(name, kind, x, **more, whole={k: round(whole[k], 3) for k in ("words", "E", "without", "front", "end")})
    if not enough(words):
        return {**out, "draws": 0}
    rng = random.Random("r770 " + x["seed"])
    found = [measure(by_lot(words, rng)) for _ in range(draws)]
    return {**out, **of_the_draws(found), **({"each": every_draw(found)} if keep else {})}


def part_lists(lists: dict, kind: str) -> list:
    """`seen`: whether the list had been looked at before the lines were drawn"""
    return [counted(name, kind, x, as_signs(x["words"]), kind in FOUR, seen=x["seen"],
                    **({"double": True} if kind == "persons" and name in DOUBLES else {}))
            for name, x in lists[kind].items()]


def part_mixtures(lists: dict, draws: int = 50) -> list:
    out = {"mixed": [], "misread": []}
    for name, x in lists["mixtures"].items():
        persons = as_signs(lists["persons"][x["persons"]]["words"]) if x["persons"] else []
        places, text = as_signs(lists["places"].get(name, {"words": []})["words"]), as_signs(x["text"])
        rng, found = random.Random("kc mix " + x["seed"]), {"mixed": [], "misread": []}
        for _ in range(draws):
            words = mixture(persons if enough(persons) else [], places, text, rng)
            found["mixed"].append(measure(words))
            found["misread"].append(measure(misread(words, rng)))
        for kind, some in found.items():
            out[kind].append({**about(name, kind, x), **of_the_draws(some), "each": every_draw(some)})
    return out["mixed"] + out["misread"]


def part_ancient(lists: dict) -> list:
    """Lists of ancient languages, and names in Wiktionary; those of Linear B are read by Linear A's rules"""
    out = [counted(name, x["kind"], x, as_signs(x["words"], x["class"] == "Linear B"))
           for name, x in lists["ancient"].items()]
    for site, x in lists["tablets"].items():
        tablets, rng = [as_signs(some, True) for some in x["tablets"]], random.Random("tablets " + x["seed"])
        out.append({**about(f"Linear B, whole tablets of {site}", "accounts", {"class": "Linear B"}),
                    **of_the_draws([measure(by_tablets(tablets, rng)) for _ in range(100)])})
    return out


def part_made_up(lists: dict, draws: int = 20) -> dict:
    """What the test makes of prefixes that are plain vowels: a-, or a- and i-, put before a part of the words in the
    lists of names from suffixing languages. Of 100 draws, every list with the same weight; and of those draws alone in
    which as many words begin with a plain vowel as in Linear A (LEAST to MOST of 100)"""
    rng, found = random.Random(f"{SEED}/made up"), collections.defaultdict(list)
    for kind in ("persons", "places"):
        for name, x in lists[kind].items():
            words = as_signs(x["words"])
            if x["class"] != WITHOUT or kind == "persons" and name in DOUBLES or not enough(words):
                continue
            drawn = [by_lot(words, rng) for _ in range(draws)]
            for prefixes in ("a", "ai"):
                for part in (0.1, 0.2, 0.3, 0.4):
                    put = lambda w: (rng.choice(prefixes), *w) if rng.random() < part else w
                    some = [measure(list(dict.fromkeys(map(put, ws)))) for ws in drawn]
                    found[kind, prefixes, part].append(of_the_draws(some))
                    if like := [x for x in some if LEAST <= x["vowels"] <= MOST]:
                        found["both, as many vowels as Linear A", prefixes, part].append(of_the_draws(like))
    keys, order = ("E", "without", BEGINNINGS, VOWELS, ENDS), ("persons", "places", "both, as many vowels as Linear A")
    return {f"{kind}, {'- and '.join(prefixes)}- before {100 * part:.0f}%": {
        "lists": len(rows), "draws": sum(r["draws"] for r in rows),
        **{k: round(statistics.mean(r[k] for r in rows), 2) for k in keys}}
        for (kind, prefixes, part), rows in sorted(found.items(), key=lambda x: (order.index(x[0][0]), *x[0][1:]))}


def like_measure(words) -> float:
    """What R692 had measured in Linear A: how hard the last sign is to guess from the one before it, less how hard the
    first is to guess from the second (conditional entropies in bits, words of two signs or more)"""
    def guess(both: list) -> float:
        given, together = collections.Counter(a for a, _ in both), collections.Counter(both)
        return -sum(k * math.log2(k / given[a]) for (a, _), k in together.items()) / len(both)
    return guess([(w[-2], w[-1]) for w in words]) - guess([(w[1], w[0]) for w in words])


def ranks_together(a: list, b: list) -> float:
    """Spearman's rank correlation"""
    x, y = ({i: k for k, i in enumerate(sorted(range(len(v)), key=v.__getitem__))} for v in (a, b))
    return 1 - 6 * sum((x[i] - y[i]) ** 2 for i in x) / (len(a) * (len(a) ** 2 - 1))


def part_foreseen(lists: dict, draws: int = 25) -> dict:
    """What two numbers foretell that were known of Linear A: R692's measure, 0.13, and that 25% of the words begin with
    a plain vowel. Of the draws from lists of names and mixtures, those in which the first lies between 0.08 and 0.18
    and the second between LEAST and MOST; every list with the same weight"""
    rng, found = random.Random(f"{SEED}/foreseen"), collections.defaultdict(list)

    def add(kind: str, side: str, name: str, words: list) -> None:
        found[kind, side, name].append({**measure(words), "like": like_measure(words)})

    signs = {kind: {name: as_signs(x["words"], x["class"] == "Linear B") for name, x in lists[kind].items()}
             for kind in ("persons", "places", "ancient")}
    for kind, some in signs.items():
        for name, words in some.items():
            x = lists[kind][name]
            if enough(words) and not (kind == "persons" and name in DOUBLES or x.get("kind", "names") != "names"):
                for _ in range(draws):
                    add(kind, x["class"], name, by_lot(words, rng))
    for name, x in lists["mixtures"].items():
        persons, places = signs["persons"].get(x["persons"], []), signs["places"].get(name, [])
        for _ in range(draws):
            add("mixed", x["class"], name, mixture(persons if enough(persons) else [], places, as_signs(x["text"]),
                                                   rng))
    mean = lambda some, key: statistics.mean(x[key] for x in some)
    like = {k: hit for k, some in found.items() if (hit := [x for x in some if 0.08 <= x["like"] <= 0.18
                                                            and LEAST <= x["vowels"] <= MOST])}
    out, e = {}, sorted(x["E"] for some in like.values() for x in some)
    for side in dict.fromkeys(side for _, side, _ in like):
        rows = [of_the_draws(some) for (_, s, _), some in like.items() if s == side]
        out[side] = {"lists": len(rows), **{k: round(statistics.mean(r[k] for r in rows), 2)
                                            for k in ("E", "without", BEGINNINGS, VOWELS, ENDS)}}
    return {"lists": len(found), "rank correlation with E": round(ranks_together(
        [mean(some, "like") for some in found.values()], [mean(some, "E") for some in found.values()]), 2),
            "draws like Linear A": len(e), "E, 10 to 90 of 100": [round(e[len(e) // 10], 3), round(
                e[-1 - len(e) // 10], 3)], "by class": out}


def part_interval(lists: dict, samples: int = 60, tried: int = 20) -> dict:
    """How often do the 95% hold the mean of all samples as long as Linear A's list? The twenty lists of places with the
    most words, twenty samples of each"""
    rng, held, width = random.Random(f"{SEED}/interval"), [], []
    some = {name: [w for w in dict.fromkeys(as_signs(x["words"])) if counts(w)] for name, x in lists["places"].items()}
    names = sorted(some, key=lambda k: -len(some[k]))[:20]
    for name in names:
        drawn = [by_lot(some[name], rng, {k: n for k, n in SIZE.items() if k > 2}) for _ in range(samples)]
        mean = statistics.mean(map(edges, drawn))
        for words in drawn[:tried]:
            low, high = interval(words, rng, 200)
            held.append(low <= mean <= high)
            width.append(high - low)
    return {"lists": len(names), "samples": len(held), "held in": round(100 * sum(held) / len(held), 1),
            "width": round(statistics.median(width), 3)}


def the_lists() -> dict:
    """The lists of the folder that LINA_R770_LISTS names; without them nothing is made"""
    folder = Path(os.environ.get("LINA_R770_LISTS") or "no folder")
    missing = [f"{name}.json" for name in FILES if not (folder / f"{name}.json").is_file()]
    if missing:
        raise SystemExit("R770: the known cases need LINA_R770_LISTS, the folder with the spelled lists, which are not "
                         "in the repository (reports/r770/README.md says where they come from). Missing: "
                         f"{', '.join(missing)}. Nothing was written.")
    return {name: json.loads((folder / f"{name}.json").read_text(encoding="utf-8")) for name in FILES}


# ----------------------------------------------------------------------------------- the known cases: in tables
def with_range(rows: list, key: str) -> str:
    """Of 100 lists, with the middle 95% over languages"""
    value = lambda r: r[key]
    low, high = drawn_again(rows, value)
    return f"{of_rows(rows, value):.0f} ({low:.0f}\N{EN DASH}{high:.0f})" if high >= 0.5 else "0"


def table_lines(known: dict) -> list:
    """The table of the registration: the kinds of modern lists, then the ancient lists one by one"""
    out = ["| lists as long as Linear A's | languages (families) | E (without plain vowels) | FEW_BEGINNINGS | every "
           "family once | VOWELS_FIRST | every family once | FEW_ENDS | pairs, front : end | as many at the front |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|", "| **modern lists** | | | | | | | | | |"]
    row = lambda *cells: "| " + " | ".join(cells) + " |"
    both = lambda e, without: f"{shown(e)} ({shown(without)})"
    for kind, name in KINDS.items():
        for side in SIDES:
            if rows := lists_of(known, kind, side):
                mean = lambda key, families=False: of_rows(rows, lambda r: r[key], families)
                out.append(row(f"{name}, {side}", f"{len(rows)} ({len({r['family'] for r in rows})})",
                               both(mean("E"), mean("without")), with_range(rows, BEGINNINGS),
                               f"{mean(BEGINNINGS, True):.0f}", with_range(rows, VOWELS), f"{mean(VOWELS, True):.0f}",
                               with_range(rows, ENDS), f"{mean('front'):.1f} : {mean('end'):.1f}",
                               with_range(rows, "as many at the front")))
    out.append("| **ancient lists** | | | | | | | | | |")
    linear_b = {**ancient(known, "names", "Linear B"), **ancient(known, "accounts", "Linear B")}
    for r in (*ancient(known).values(), *ancient(known, "words").values(), *(linear_b[k] for k in PERSONS.values()),
              *(linear_b[k] for k in TABLETS.values())):
        out.append(row(r["list"], "", both(r["E"], r["without"]), f"{r[BEGINNINGS]:.0f}", "", f"{r[VOWELS]:.0f}", "",
                       f"{r[ENDS]:.0f}", f"{r['front']:.1f} : {r['end']:.1f}", f"{r['as many at the front']:.0f}"))
    return out


def with_as_many_vowels(known: dict) -> dict:
    """{side: the labels, of 100 draws} for the lists of names and mixtures in which about as many words begin with a
    plain vowel as in Linear A (LEAST to MOST of 100, mean of the draws)"""
    out = {}
    for side in SIDES:
        rows = [r for kind in FOUR[:3] for r in lists_of(known, kind, side) if LEAST <= r["vowels"] <= MOST]
        out[side] = {"lists": len(rows), **{k: of_rows(rows, lambda r: r[k]) for k in (BEGINNINGS, VOWELS, ENDS)}}
    return out


def scale_lines(known: dict) -> list:
    """What a value would mean: where the known lists lie"""
    out = ["| E | suffixing: as high or higher | with prefixes: as low or lower | little affixation: as high or higher "
           "|", "|---:|---:|---:|---:|"]
    for e in (-0.50, -0.25, 0.0, 0.25, 0.50):
        stands = standing(e, known)
        cell = lambda side: "; ".join(f"{stands[kind][side]:.0f}" for kind in FOUR if side in stands[kind])
        out.append(f"| {shown(e)} | {cell(WITHOUT)} | {cell(WITH)} | {cell(LITTLE)} |")
    return out


def known_lines(known: dict) -> list:
    """The known cases in words: the tables, the made-up prefixes, and every list"""
    out = ["R770 -- THE KNOWN CASES (of Linear A only the number of its words by length, and two numbers known before)",
           "",
           "Of 100 lists as long as Linear A's, or as long as there are words; in brackets the middle 95% if the",
           "languages are drawn again. FEW_BEGINNINGS: E is +0.50 or more; VOWELS_FIRST: the same, but not without the",
           "words that begin with a plain vowel; FEW_ENDS: E is \N{MINUS SIGN}0.50 or less. Linear B is read by the "
           "rules for", "Linear A.", "",
           *table_lines(known), "", "WHERE THE LISTS LIE, of 100: " + "; ".join(KINDS[k] for k in FOUR),
           "(there is no list of persons with little affixation)", "", *scale_lines(known), "",
           "A MADE-UP PREFIX before a part of the words in the lists of names from suffixing languages"]
    labels = lambda v: ", ".join(f"{k} {v[k]:.0f}" for k in (BEGINNINGS, VOWELS, ENDS))
    both = lambda v: f"E {shown(v['E'])}, without plain vowels {shown(v['without'])}; {labels(v)}"
    out += [f"   {name} ({v['lists']} lists): {both(v)}" for name, v in known["made_up"].items()]
    out += ["", f"NAMES AND MIXTURES in which {LEAST} to {MOST} of 100 words begin with a plain vowel (Linear A: 25)"]
    out += [f"   {side} ({v['lists']} lists): {labels(v)}" for side, v in with_as_many_vowels(known).items()]
    x = known["foreseen"]
    out += ["", "WHAT TWO KNOWN NUMBERS FORETELL. R692's measure (the last sign is harder to guess from the one before",
            f"it than the first from the second, by 0.13 bits in Linear A) goes along with E: rank correlation "
            f"{x['rank correlation with E']:.2f} over",
            f"{x['lists']} lists. The draws in which it is 0.08 to 0.18 and 18 to 32% of the words begin with a plain "
            "vowel (25% in Linear A):",
            "   E {} to {} (10 to 90 of 100 of {} draws)".format(*map(shown, x["E, 10 to 90 of 100"]),
                                                               x["draws like Linear A"])]
    out += [f"   {side} ({v['lists']} lists): {both(v)}" for side, v in x["by class"].items()]
    x = known["interval"]
    out += ["", f"THE MIDDLE 95% if the words are drawn again hold the mean of all samples in {x['held in']:.0f} of",
            f"100 trials ({x['samples']} samples from {x['lists']} lists of places; middle width {x['width']})", "",
            "EVERY LIST: words that count; E (5 to 95 of 100 draws), without plain vowels; FEW_BEGINNINGS,",
            "VOWELS_FIRST, FEW_ENDS; of 100 words, how many begin with a plain vowel; pairs front : end, as many at",
            "the front, front above chance; the whole list: words, E, without plain vowels"]
    for part in PARTS[:6]:
        for r in known[part]:
            what = [r["class"], r.get("wals"), r.get("family"), "seen before" if r.get("seen") else None]
            line = f"   {KINDS.get(r['kind'], r['kind'])}: {r['list']} ({', '.join(filter(None, what))}): "
            line += (f"{r['words']:.0f}; {shown(r['E'])} ({shown(r['low'])} to {shown(r['high'])}), "
                     f"{shown(r['without'])}; {r[BEGINNINGS]:.0f}, {r[VOWELS]:.0f}, {r[ENDS]:.0f}; {r['vowels']:.0f}; "
                     f"{r['front']:.1f} : {r['end']:.1f}, {r['as many at the front']:.0f}, "
                     f"{r['front above chance']:.0f}" if r["draws"] else "too few words")
            w = r.get("whole")
            out.append(line + (f"; whole {w['words']}, {shown(w['E'])}, {shown(w['without'])}" if w else ""))
    return out


def known_case(asked: list) -> None:
    lists = the_lists()
    found = json.loads(KNOWN_JSON.read_text(encoding="utf-8")) if asked and KNOWN_JSON.is_file() else {}
    make = {"mixtures": part_mixtures, "ancient": part_ancient, "made_up": part_made_up, "foreseen": part_foreseen,
            "interval": part_interval}
    for part in asked or PARTS:
        found[part] = make[part](lists) if part in make else part_lists(lists, part)
        print(f"made: {part}", flush=True)
    one = lambda x: json.dumps(x, ensure_ascii=False)
    text = ",\n".join(f' "{part}": ' + (("[\n  " + ",\n  ".join(map(one, found[part])) + "\n ]") if isinstance(
        found[part], list) else one(found[part])) for part in PARTS if part in found)              # one row to a line
    FOLDER.mkdir(parents=True, exist_ok=True)
    KNOWN_JSON.write_bytes(("{\n" + text + "\n}\n").encode("utf-8"))
    if len(found) < len(PARTS):
        print("still to be made: " + ", ".join(p for p in PARTS if p not in found))
        return
    lines = known_lines(json.loads(KNOWN_JSON.read_text(encoding="utf-8")))
    KNOWN_TXT.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))


# ------------------------------------------------------------------------------------------------------ the self-test
def names_of_linear_b(site: str) -> list:
    """The names of persons on the tablets of Knossos or of Pylos, from R761's table"""
    return sorted({r["word"] for r in R761.table(R761.LISTS_TSV) if r["list"] == f"name, {site}"})


def selftest() -> bool:
    """Lists of Linear B in the form of Linear A's records, read by the same functions; no file of Linear A is
    opened."""
    passed, known = [], json.loads(KNOWN_JSON.read_text(encoding="utf-8"))

    def check(what: str, got, want) -> None:
        passed.append(got == want)
        print(f"as it should be: {what}: {got}" if got == want else f"WRONG: {what}: {got}, not {want}")

    text = ["DI-NA-U", "3", "\n", "KU-RO", "3", "\n", "A-[?]-RA", "KA-PA", "\n", "QA-RA₂-WA", R761.LOST, "\n", "TA₂-RA"]
    tablet = {"support": "Tablet", "site": R761.HT, "transliteratedWords": text, "words": text,
              "parsedInscription": "".join(text)}
    check("the words of a made-up tablet", sorted("-".join(w) for w in whole_words({"X 1": tablet})),
          ["di-na-u", "ka-pa", "ta-ra"])
    names = names_of_linear_b("Knossos")
    turned = ["-".join(reversed(w.split("-"))) for w in names]
    half = [a if i % 2 else b for i, (a, b) in enumerate(zip(names, turned))]
    for what, words, want in (("the names of persons at Knossos", names, ENDS),
                              ("the same, written backwards", turned, BEGINNINGS),
                              ("the same, every second one backwards", half, OPEN),
                              ("the same, a- before four of five", ["a-" + w if i % 5 else w for i, w in
                                                                    enumerate(names)], VOWELS)):
        d = count(R761.in_the_form_of_linear_a(words), {}, 100)
        x = d["decides"]
        check(f"{what} (E {shown(x['E'])}, without plain vowels {shown(x['without_vowels']['E'])})", x["label"], want)
        check("   sentences without a gap", re.findall(r"[{}]", sentence(d, known) + in_the_paper(d, known)), [])
    return all(passed)


# ------------------------------------------------------------------------------------------------- the registered run
def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def pins() -> dict:
    """{file: its hash} as the registration has them"""
    if not REGISTRATION.is_file():
        raise SystemExit(f"R770: the registration is missing (docs/{REGISTRATION.name}); nothing was counted.")
    return dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", REGISTRATION.read_text(encoding="utf-8"), re.M))


def in_short(x):
    """Numbers with nine decimals at most, so that a report can be held against a second count"""
    if isinstance(x, float):
        return round(x, 9)
    if isinstance(x, dict):
        return {k: in_short(v) for k, v in x.items()}
    return [in_short(v) for v in x] if isinstance(x, (list, tuple)) else x


def build() -> dict:
    known = json.loads(KNOWN_JSON.read_text(encoding="utf-8"))
    for site, name in PERSONS.items():                                   # the count itself, before the corpus is opened
        got = measure(list(dict.fromkeys(as_signs(names_of_linear_b(site), True))))
        want = ancient(known, "names", "Linear B")[name]["whole"]
        if {k: round(got[k], 3) for k in want} != want:
            raise SystemExit("R770: the names in Linear B do not give their known numbers; nothing was counted.")
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    doubtful, _ = _load("r770_r758", "analysis/r758_clear_readings_alone.py").align(corpus, R761.table(R761.MARKS))
    found = {"round": "r770", "registered": True, "corpus_sha256": sha(CORPUS), **count(corpus, doubtful)}
    return json.loads(json.dumps(in_short({**found, "sentence": sentence(found, known),
                                           "in_the_paper": in_the_paper(found, known)}), ensure_ascii=False))


def registered() -> None:
    if OUT_JSON.exists():
        raise SystemExit(f"R770: the one run has been made (reports/r770/{OUT_JSON.name}); nothing was counted.")
    want = pins()
    changed = [f for f in PINNED if not (ROOT / f).is_file() or sha(ROOT / f) != want.get(f)]
    if changed:
        raise SystemExit(f"R770: not the registered files: {', '.join(changed)}; nothing was counted.")
    found, known = build(), json.loads(KNOWN_JSON.read_text(encoding="utf-8"))
    text = "\n".join(results_lines(found, known)) + "\n"
    OUT_JSON.write_bytes((json.dumps(found, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


def main(argv: list) -> None:
    if argv == ["--selftest"]:
        raise SystemExit(0 if selftest() else "R770: the self-test failed")
    if argv[:1] == ["--known-case"] and set(argv[1:]) <= set(PARTS):
        known_case(argv[1:])
    elif argv == ["--registered"]:
        registered()
    else:
        raise SystemExit("R770: nothing was counted. This is a registered round: its one run on Linear A needs the "
                         "argument --registered, after docs/R770_BEGINNINGS_AND_ENDS_REGISTRATION.md has been "
                         f"published. --selftest and --known-case [{' '.join(PARTS)}] do not touch Linear A.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
