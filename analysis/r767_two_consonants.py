"""
R767 (registered: docs/R767_TWO_CONSONANTS_REGISTRATION.md): HOW DOES LINEAR A WRITE TWO CONSONANTS IN A ROW?
=============================================================================================================

Why. A syllabary has no sign for a consonant alone. Linear B and, as a rule, the syllabary of Cyprus write a stop
before r (or l) and before s with the vowel of the next syllable: ti-ri-po for tripos, to-ko-so-ta for toxotas. There
the sign with the stop and the sign after it have the same vowel more often than chance gives. Do the words of Linear
A show this, if they are read with Linear B's sounds?

WHAT IS READ. The corpus of 25 December 2026, texts of every kind, by the rules of R761 for whole words.
- A word has two signs or more. Groups of more than ten signs are left out: they are no single words.
- A broken word does not count, nor a word with a lost sign directly beside it (the break is taken from the word, from
  its glyphs and from the line of text), nor one with a sign that cannot be read or a sign for a vessel, a spice or
  wine.
- A word that the editors doubt counts like any other. A side count leaves out what is marked in J. Younger's
  transcription (the table and the placing of R758).
- The words of account KU-RO, PO-TO-KU-RO, KI-RO and SA-RA2 are left out; they hold no pair that counts.
- A word counts once, however often it occurs: on one side or several, on one tablet, bar, lame or vessel or on many.
  Of words of three signs or more with the same signs but the last, one counts.
- A special sign counts like the plain one (RA2 as RA, PA3 as PA, AU as A), and *21F inside a word is QI. A sign
  without a known sound makes no pair.

WHAT IS COUNTED: neighbouring signs of one word. The last sign of the word is left out.
- THE TESTED PAIRS: first a stop (p, t, k, q, d), then r or s.
- THE OTHER PAIRS: first no stop (a plain vowel too), then a consonant that is neither r nor s; not m before n, n
  before w and s before m, which Linear B writes with the next vowel as well. They take out what a language does
  everywhere, such as vowel harmony.
Of each kind K is the surplus of like vowels as a share of the pairs:
    K = (like - expected) / (pairs - expected)
like: the pairs whose two signs have the same vowel; expected: how many would, if the vowels of the second signs were
dealt anew among the second signs with the same consonant. K is 0 by chance and 1 if all are alike. p is the exact
chance of as many like vowels among the tested pairs under that dealing.
    D = K(tested pairs) - K(other pairs)
In known languages D is about the share of the tested pairs that stand for two consonants in a row.

THE LABEL
    NEXT_VOWEL    D is 0.30 or more, and p is below 0.01: a stop takes the vowel of the next syllable
    NO_TRACE      D is 0.05 or less
    OPEN          everything else
The lines hold for the numbers as they are, not rounded.

BESIDE IT, without weight and without a label: the middle 95% of D when the words are drawn again; p, t and k alone,
since q and d need not have been stops; the accounts alone, Haghia Triada, the other places; r and s apart; clear
readings alone; o taken with u and e with i; the last sign counted too; without the words that stand in R761's lists
of Linear B; Y, the same surplus for signs WITHOUT a stop before r and s, which is high where these are written with
the vowel before them, as on Cyprus, but does not tell the two later scripts apart; the vowels of the tested pairs as
a table; and every word that holds a tested pair, so that a reader can judge.

THE KNOWN CASES (--known-case), in five parts, each with a random generator of its own:
linear_b      the archives of Knossos, of Pylos, of Mycenae with Thebes as they stand, and R761's lists of names, whole;
              and samples of the tablets of Knossos and Pylos drawn as Linear A came to us: whole tablets by lot until
              there are as many words of every length, one word of each front, and of their pairs as many as Linear A
              has in words of the same lengths; also with wrong sounds, with the vowels dealt anew, with e and o
              written otherwise, and with a third of the pairs free of the rule; and how often the 95% hold the value
languages     107 languages (NorthEuraLex) written in nine ways: as in Linear B, as on Cyprus, in six ways that leave
              no such trace, and without their words with such clusters
made_up       lists with a known share of clusters
foreseen      what two numbers that were known of Linear A before the run foretell
wrong_sounds  how many wrong sounds the result of R761 leaves room for

Usage: r767_two_consonants.py --registered            checks the hashes of the registration, counts, writes the report
       r767_two_consonants.py --selftest              the reader, the count and the label on cases with a known answer
       r767_two_consonants.py --known-case [part ..]  all parts (some minutes) or those named (a minute each). Needs
                                                      LINA_LINEARB_JS (LinearBInscriptions.js of linearb.xyz, with
                                                      lexicon.js beside it) and LINA_NORTHEURALEX (the folder with
                                                      forms.csv and languages.csv of NorthEuraLex 0.9)
Standard library only. Without one of the three it counts nothing and says so.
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
import re
import statistics
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRATION = ROOT / "docs" / "R767_TWO_CONSONANTS_REGISTRATION.md"
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
ARCHIVES_TSV = ROOT / "reports" / "r765" / "archives.tsv"
FOLDER = ROOT / "reports" / "r767"
KNOWN_JSON, KNOWN_TXT = FOLDER / "known_cases.json", FOLDER / "known_cases.txt"
LANGUAGES_TSV = FOLDER / "living_languages.tsv"
OUT_JSON = FOLDER / "two_consonants.json"
OUT_RESULTS = ROOT / "analysis" / "r767_two_consonants_results.txt"
SEED, DRAWS = 767, 2000
UP, DOWN, ALPHA = 0.30, 0.05, 0.01                                                          # the lines of the label
LOW = 0.15                                                               # the line of an addition to one sentence
RULE, NO, OPEN = "NEXT_VOWEL", "NO_TRACE", "OPEN"
LABELS = (RULE, OPEN, NO)
LONGEST = 10

STOPS, SECOND, VOWELS = frozenset("ptkqd"), frozenset("rs"), "aeiou"
WITH_THE_NEXT = {("m", "n"), ("n", "w"), ("s", "m"), ("w", "r")}   # no stops, but Linear B writes them so too (R748)

# Linear A by sizes alone, counted without its vowels: words by their length (six signs or more as six); the tested
# pairs by the length of the word and the second consonant, the other pairs by the length; the tested pairs with p, t, k
LENGTHS = {2: 153, 3: 208, 4: 113, 5: 46, 6: 21}
TESTED = {(3, "r"): 19, (3, "s"): 9, (4, "r"): 18, (4, "s"): 11, (5, "r"): 6, (5, "s"): 4, (6, "r"): 1, (6, "s"): 3}
OTHERS = {3: 62, 4: 76, 5: 53, 6: 30}
WITH_PTK = {"r": 29, "s": 16}

# what the registration holds by its hash
PINNED = ("analysis/r767_two_consonants.py", "analysis/r761_words_and_towns.py",
          "analysis/r758_clear_readings_alone.py", "reports/r761/towns_of_crete.tsv",
          "reports/r761/linear_b_lists.tsv", "reports/r765/archives.tsv", "reports/r767/known_cases.json",
          "reports/r767/living_languages.tsv", "data/corpus_2026_12_25/linear_a_2026_12_25.json",
          "data/external/zolden/underdots.tsv", "tests/test_r767_two_consonants.py")

# what will be written; the numbers of the known cases come from known_cases.json, the others from the run
HEAD = ("Linear B and the syllabary of Cyprus as a rule write a stop before r or s with the vowel of the next "
        "syllable, so that the two signs often have the same vowel. In the words of Linear A, read with Linear B's "
        "sounds and without their last sign, {like} of {tested} such pairs of signs do; chance gives {expected} (p "
        "{p}, one-sided). On a scale from 0 (chance) to 1 (all pairs alike) that is {K}, against {R} for pairs of "
        "other signs. The difference, {D} (95% {low} to {high}), is in known languages written by this rule about the "
        "share of such pairs that stand for two consonants in a row; the archives of Linear B have {archives}.")
SENTENCES = {
    RULE: " So the words of Linear A show the mark of this rule. The count finds it in {found} of 100 samples of this "
          "size from the tablets of Knossos and Pylos, in {false} of 100 lists of words that are written in another "
          "way, and in {few} of 100 from {few_all} languages with few such clusters, most of them from one "
          "({few_most}), whose vowels agree before r and s for other reasons. But over all neighbouring signs Linear A "
          "has no more like vowels than chance (0.98, known before this count), which none of {all_pairs} such samples "
          "shows. Of lists of other languages that are like Linear A in this and in how often a stop stands before r "
          "or s, {known_rule} of 100 have the mark if they are written by the rule, and {known_other} of 100 if not. "
          "So this answer needs other evidence beside it. If it is the rule, the language had such clusters, and the "
          "vowels of these signs hold as a set. The count does not tell Linear B's way from that of Cyprus, gives no "
          "sound to a single sign and names no language.",
    NO: " So the words of Linear A do not show the mark of this rule. Of {samples} samples of this size from the "
        "tablets of Knossos and Pylos {none} gives so little, and {fifth} of 100 do if the signs of a fifth of the "
        "text have wrong values. The names of persons at Knossos that are not surely Greek show the mark ({persons} "
        "pairs), and the names of Cretan places point the same way ({places} pairs, p {places_p}). So Linear A writes "
        "such clusters in another way, or its words hold fewer of them; the count cannot say which, since words of "
        "Japanese or Tamil, which have hardly any, show as little. That many of its signs had other vowels than in "
        "Linear B is a poor explanation, because the words of the accounts are built like the names of those places. "
        "A single word with the mark, such as SU-KI-RI-TA, does not speak against this. The answer was likely "
        "beforehand, since over all neighbouring signs Linear A has no more like vowels than chance (0.98).",
    OPEN: " Whether the words of Linear A follow this rule could not be decided (a count fixed beforehand: yes from "
          "0.30 on if p is below 0.01, no up to 0.05)."}
ADDED = {
    "all": " The other pairs have more like vowels than chance gives as well, so that these do not point to the rule.",
    "low": " As many such clusters as in the archives of Linear B, written by this rule, are unlikely: of 100 samples "
           "of this size from the tablets of Knossos and Pylos {low_0} give 0.15 or less, and {low_10} if the signs of "
           "a tenth of the text have wrong values.",
    "high": " There are more like vowels than chance gives, but that is weak evidence for the rule: samples from the "
            "tablets of Knossos and Pylos give this answer in {high_0} of 100 cases, and in {high_10} if the signs of "
            "a tenth of the text have wrong values, lists written by the rule with such clusters in 15 to 30% of the "
            "pairs in {high_few}, lists of words written in another way in {high_other}."}
TAIL = (" With p, t and k alone (q and d need not have been stops) the difference is {ptk} ({ptk_pairs} pairs), in the "
        "words of the accounts alone {accounts} ({accounts_pairs} pairs).")
# The short form, for PAPER.md
SHORT = ("Linear B writes a stop before *r* or *s* with the vowel of the next syllable (*ti-ri-po*, tripod), as the "
         "syllabary of Cyprus does as a rule, so that the two signs often share their vowel. A test fixed and "
         "published beforehand (R767) counted this in Linear A, read with Linear B's sounds: {like} of {tested} such "
         "pairs of signs do, and chance gives {expected} (p {p}). On a scale from 0 (chance) to 1 (all {tested}), less "
         "the same for other neighbouring signs, that is {D} (95% {low} to {high}). In other languages, written by "
         "this rule, it is about the share of such pairs that stand for two consonants in a row; the archives of "
         "Linear B have {archives}.")
SHORT_SENTENCES = {
    RULE: " So the words of Linear A show the mark; lists written in another way do in {false} of 100 cases. But over "
          "all neighbouring signs Linear A has no more like vowels than chance gives, and of lists like it in this "
          "and in how often a stop stands before *r* or *s* {known_rule} of 100 have the mark if written by the rule "
          "and {known_other} if not, so that this needs other evidence.",
    NO: " So the words of Linear A do not show the mark, which the names of persons at Knossos that are not surely "
        "Greek have in Linear B ({persons_D}). Linear A writes such clusters in another way, or its words hold fewer "
        "of them; the count cannot say which. This was likely beforehand, since over all neighbouring signs Linear A "
        "has no more like vowels than chance gives.",
    OPEN: " That does not decide whether Linear A follows this rule (fixed beforehand: yes from 0.30 on if p is below "
          "0.01, no up to 0.05)."}
SHORT_ADDED = {
    "low": " But as many such clusters as in the archives of Linear B, written by this rule, are unlikely.",
    "high": " There are more like vowels than chance gives, but lists written in another way give this answer too, in "
            "{high_other} of 100 cases."}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R761 = _load("r767_r761", "analysis/r761_words_and_towns.py")     # whole words, the lists of Linear B, wrong values


# --------------------------------------------------------------------------------------------------------- the pairs
@functools.lru_cache(None)
def sound(sign: str):
    """(consonant, vowel) of a sign by the values of Linear B, o and u apart; None without a known sound."""
    m = R761.SOUND.fullmatch(R761.OTHER_SIGNS.get(sign, sign))
    return (m[1], m[2]) if m else None


def kind(c: str, d: str) -> str | None:
    """What two neighbouring signs with the consonants c and d count for; a plain vowel has the consonant ''."""
    if not d or (c, d) in WITH_THE_NEXT:
        return None
    if d in SECOND:
        return "tested" if c in STOPS else "no stop"
    return None if c in STOPS else "others"


def places(word: str, last: bool = False) -> list:
    """The neighbouring signs of a word that count, by their consonants alone: [(kind, place of the first sign)]"""
    x = [(sound(s) or (None,))[0] for s in word.split("-")]
    found = [(None if x[i] is None or x[i + 1] is None else kind(x[i], x[i + 1]), i)
             for i in range(len(x) - (1 if last else 2))]
    return [(k, i) for k, i in found if k]


@functools.lru_cache(1 << 17)
def in_word(word: str, last: bool = False) -> tuple:
    """((kind, (consonant and vowel of the first sign, consonant and vowel of the second, word, place)), ...)"""
    x = [sound(s) for s in word.split("-")]
    return tuple((k, (*x[i], *x[i + 1], word, i)) for k, i in places(word, last))


def pairs(words, last: bool = False) -> dict:
    out = {"tested": [], "others": [], "no stop": []}
    for w in words:
        for k, pair in in_word(w, last):
            out[k].append(pair)
    return out


def share(some: list) -> tuple:
    """(like, expected, K) of some pairs"""
    first, second, n = (collections.Counter(x) for x in (
        ((p[2], p[1]) for p in some), ((p[2], p[3]) for p in some), (p[2] for p in some)))
    like, expected = sum(p[1] == p[3] for p in some), sum(k * second[x] / n[x[0]] for x, k in first.items())
    return like, expected, (like - expected) / (len(some) - expected) if len(some) > expected else 0.0


def product(x: list, y: list) -> list:
    """The ways to have 0, 1, 2 ... of something together, from the ways in two parts"""
    out = [0] * (len(x) + len(y) - 1)
    for i, a in enumerate(x):
        for j, b in enumerate(y):
            out[i + j] += a * b
    return out


def dealt(a: dict, b: dict, n: int) -> list:
    """n second signs with the vowels b are dealt to n first signs with the vowels a: in how many of the n! orders are
    0, 1, 2 ... vowels alike? (The ways to place k like ones, then inclusion and exclusion.)"""
    ways = [1]
    for v in a.keys() & b.keys():
        ways = product(ways, [math.comb(a[v], j) * math.comb(b[v], j) * math.factorial(j)
                              for j in range(min(a[v], b[v]) + 1)])
    ways = [x * math.factorial(n - k) for k, x in enumerate(ways)]
    return [sum((-1) ** (k - m) * math.comb(k, m) * ways[k] for k in range(m, len(ways))) for m in range(len(ways))]


def exact_p(some: list) -> float:
    """The chance of as many like vowels or more, the second vowels dealt anew inside each second consonant"""
    orders = [1]
    for d in sorted({p[2] for p in some}):
        part = [p for p in some if p[2] == d]
        orders = product(orders, dealt(collections.Counter(p[1] for p in part),
                                       collections.Counter(p[3] for p in part), len(part)))
    return float(Fraction(sum(orders[sum(p[1] == p[3] for p in some):]), sum(orders)))


def label(d: float, p: float) -> str:
    return RULE if d >= UP and p < ALPHA else NO if d <= DOWN else OPEN


def measure(words, last: bool = False, stops=STOPS) -> dict:
    """The count for some words; `stops`: those that count as such."""
    x = pairs(words, last)
    tested = [p for p in x["tested"] if p[0] in stops]
    (like, expected, k), other = share(tested), share(x["others"])[2]
    return {"tested": len(tested), "with_r": sum(p[2] == "r" for p in tested), "like": like, "expected": expected,
            "p": exact_p(tested), "K": k, "others": len(x["others"]), "K_others": other, "D": k - other,
            "no_stop": len(x["no stop"]), "Y": share(x["no stop"])[2] - other}


def interval(words, rng: random.Random, draws: int = DRAWS) -> list:
    """The middle 95% of D if the words are drawn again, with repetition"""
    each, found = [x for x in map(in_word, words) if x], []
    for _ in range(draws):
        some = [x for w in rng.choices(each, k=len(each)) for x in w]
        found.append(share([p for k, p in some if k == "tested"])[2] - share([p for k, p in some if k == "others"])[2])
    found.sort()
    return [found[int(0.025 * draws)], found[math.ceil(0.975 * draws) - 1]]


# ---------------------------------------------------------------------------------------------- the words of Linear A
def whole_words(corpus: dict, aside: dict | None = None, accounts: bool = False) -> dict:
    """{word: the sites where it stands whole}, of ten signs or fewer, one of each front. R761's reader takes accounts
    alone; for texts of every kind it is told that each of them is a tablet."""
    texts = corpus if accounts else {k: {**rec, "support": R761.TABLETS[0]} for k, rec in corpus.items()}
    words = R761.account_words(texts, aside)
    return R761.once({w: at for w, at in words.items() if w.count("-") < LONGEST})


def with_i_and_u(words) -> list:
    """The words with e taken as i and o as u"""
    def sign(s: str) -> str:
        x = sound(s)
        return x[0] + {"e": "i", "o": "u"}.get(x[1], x[1]) if x else s
    return ["-".join(map(sign, w.split("-"))) for w in words]


def count(corpus: dict, doubtful: dict, lists: dict, draws: int = DRAWS) -> dict:
    """All that the registered run finds. `doubtful`: the marked tokens of R758; `lists`: R761's lists of Linear B."""
    mine, accounts = whole_words(corpus), list(whole_words(corpus, accounts=True))
    words, known = list(mine), {w for some in lists.values() for w in some}
    x, tested = measure(words), pairs(words)["tested"]
    parts = {"p, t and k alone": (words, False, "ptk"), "the accounts alone": (accounts,),
             "Haghia Triada": ([w for w, at in mine.items() if R761.HT in at],),
             "found only elsewhere": ([w for w, at in mine.items() if R761.HT not in at],),
             "clear readings alone": (list(whole_words(corpus, doubtful)),),
             "o taken with u, e with i": (with_i_and_u(words),), "the last sign counted too": (words, True),
             "without the words in R761's lists of Linear B": ([w for w in words if w not in known],)}
    apart = {}
    for c in "rs":
        some = [p for p in tested if p[2] == c]
        apart[f"before {c}"] = {"pairs": len(some), **dict(zip(("like", "expected", "K"), share(some)))}
    table = collections.Counter((p[1], p[3]) for p in tested)
    pair = lambda p: "-".join(p[4].split("-")[p[5]:p[5] + 2]).upper()
    return {"words": len(words), "decides": {**x, "interval": interval(words, random.Random(SEED), draws),
                                             "label": label(x["D"], x["p"])},
            "beside_it": {name: {"words": len(some[0]), **measure(*some)} for name, some in parts.items()},
            "r_and_s_apart": apart, "vowels": {v: {u: table[v, u] for u in VOWELS} for v in VOWELS},
            "the_words": [{"word": p[4].upper(), "pair": pair(p), "like": p[1] == p[3], "sites": sorted(mine[p[4]])}
                          for p in sorted(tested, key=lambda p: (p[1] != p[3], p[4], p[5]))]}


# ----------------------------------------------------------------------------------------------- what will be written
def shown(x: float, lines: tuple = (DOWN, LOW, UP), least: int = 2) -> str:
    """A number with two decimals, or with as many as it needs to stand on its own side of every line"""
    side = lambda y: [(y > line) - (y < line) for line in lines]
    k = next((k for k in range(least, 9) if side(round(x, k)) == side(x)), 9)
    text = f"{x:.{k}f}"
    return text.replace("-", "\N{MINUS SIGN}" if float(text) else "")                             # no minus before 0.00


def chance(p: float) -> str:
    return "below 0.0001" if p < 0.0001 else shown(p, (ALPHA,), 4 if p < 0.02 else 2)


def of_100(*rates: float) -> str:
    """One number of 100, or two if the lowest and the highest differ"""
    a, b = f"{min(rates):.0f}", f"{max(rates):.0f}"
    return "none" if not max(rates) else "fewer than 1" if max(rates) < 1 else a if a == b else f"{a} to {b}"


def quoted(known: dict) -> dict:
    """What the sentences and the report take from the known cases"""
    whole, samples, x = known["linear_b"]["whole"], known["linear_b"]["samples"], known["languages"]
    of = lambda state, what: [samples[site][state][what] for site in samples]
    six = lambda what: statistics.mean(x["ways"][way][half][what] for way in SIX for half in HALVES)
    two = lambda values: " to ".join(dict.fromkeys(shown(v, ()) for v in (min(values), max(values))))
    few, archives = x["few_clusters"], [whole[k] for k in ARCHIVES]
    none = sum(round(n * r / 100) for n, r in zip(of(AS_IT_IS, "trials"), of(AS_IT_IS, NO)))
    return {"archives": two([v["D"] for v in archives]), "found": of_100(*of(AS_IT_IS, RULE)),
            "false": of_100(six(RULE)), "few": of_100(statistics.mean(r[RULE] for r in few.values())),
            "few_all": len(few), "few_most": max(few, key=lambda k: few[k][RULE]),
            "all_pairs": 600, "known_rule": of_100(known["foreseen"]["linear_b"][RULE]),
            "known_other": of_100(known["foreseen"]["the six other ways"][RULE]), "none": none or "none",
            "samples": f"{sum(of(AS_IT_IS, 'trials')):,}", "fifth": f"at most {math.ceil(max(of(A_FIFTH, NO)))}",
            "persons": whole[PERSONS]["tested"], "places": whole[TOWNS]["tested"],
            "persons_D": shown(whole[PERSONS]["D"], ()),
            "places_p": f"{whole[TOWNS]['p']:.3f}", "low_0": of_100(*of(AS_IT_IS, LOW_ONES)),
            "low_10": of_100(*of(A_TENTH, LOW_ONES)), "high_0": of_100(*of(AS_IT_IS, HIGH_ONES)),
            "high_10": of_100(*of(A_TENTH, HIGH_ONES)), "high_other": of_100(six(HIGH_ONES)),
            "high_few": of_100(known["languages"]["by_share"]["0.15 to 0.30"][HIGH_ONES]),
            "y_archives": two([v["Y"] for v in archives]), "y_only": shown(whole[ONLY_THERE]["Y"], ()),
            "y_cyprus": two([x["ways"]["cyprus"][half]["Y"] for half in HALVES])}


def sentence(d: dict, known: dict) -> str:
    """The sentence that the registration has for this outcome, with its numbers"""
    x, ptk, accounts = d["decides"], d["beside_it"]["p, t and k alone"], d["beside_it"]["the accounts alone"]
    out = HEAD + SENTENCES[x["label"]]
    if x["label"] == NO and x["p"] < ALPHA:
        out += ADDED["all"]
    if x["label"] == OPEN:
        out += ADDED["low"] if x["D"] <= LOW else ADDED["high"] if x["p"] < ALPHA else ""
    return (out + TAIL).format(
        **quoted(known), like=x["like"], tested=x["tested"], expected=f"{x['expected']:.0f}", p=chance(x["p"]),
        K=shown(x["K"], ()), R=shown(x["K_others"], ()), D=shown(x["D"]), low=shown(x["interval"][0], ()),
        high=shown(x["interval"][1], ()), ptk=shown(ptk["D"], ()), ptk_pairs=ptk["tested"],
        accounts=shown(accounts["D"], ()), accounts_pairs=accounts["tested"])


def in_the_paper(d: dict, known: dict) -> str:
    """The short form of the sentence"""
    x = d["decides"]
    out = SHORT + SHORT_SENTENCES[x["label"]]
    if x["label"] == OPEN:
        out += SHORT_ADDED["low"] if x["D"] <= LOW else SHORT_ADDED["high"] if x["p"] < ALPHA else ""
    return out.format(**quoted(known), like=x["like"], tested=x["tested"], expected=f"{x['expected']:.0f}",
                      p=chance(x["p"]), D=shown(x["D"]), low=shown(x["interval"][0], ()),
                      high=shown(x["interval"][1], ()))


def in_a_line(x: dict) -> str:
    return (f"{x['like']} of {x['tested']} pairs like, by chance {x['expected']:.1f} (p {chance(x['p'])}); K "
            f"{shown(x['K'], ())}, others {shown(x['K_others'], ())} ({x['others']} pairs), D {shown(x['D'])}")


def results_lines(d: dict, known: dict) -> list:
    x, y = d["decides"], quoted(known)
    ends = " to ".join(shown(v, ()) for v in x["interval"])
    out = ["R767 -- HOW DOES LINEAR A WRITE TWO CONSONANTS IN A ROW? (registered)", "",
           f"{d['words']} words; D is the surplus of like vowels, tested pairs less others; the lines are 0.30 and "
           "0.05", "", f"THE COUNT THAT DECIDES: {x['label']}", f"   {in_a_line(x)}, 95% {ends}", "",
           "BESIDE IT, without weight and without a label"]
    out += [f"   {k} ({v['words']} words): {in_a_line(v)}" for k, v in d["beside_it"].items()]
    out += [f"   {k}: {v['like']} of {v['pairs']} like, by chance {v['expected']:.1f}, K {shown(v['K'], ())}"
            for k, v in d["r_and_s_apart"].items()]
    out += [f"   no stop before r or s: Y {shown(x['Y'], ())} ({x['no_stop']} pairs). Living languages written as on "
            f"Cyprus have {y['y_cyprus']}, the", f"      archives of Linear B {y['y_archives']}; but the names found "
            f"only at Knossos, which its scribes wrote, have {y['y_only']},",
            "      so that this does not tell the two later scripts apart", "",
            "THE VOWELS OF THE TESTED PAIRS (the first sign in the rows, the second in the columns)",
            "      " + "".join(f"{u:>4}" for u in VOWELS)]
    out += [f"   {v}  " + "".join(f"{d['vowels'][v][u]:>4}" for u in VOWELS) for v in VOWELS]
    for title, like in (("THE WORDS WITH THE SAME VOWEL", True), ("THE WORDS WITH ANOTHER VOWEL", False)):
        some = [f"{w['word']} ({w['pair']}; {', '.join(w['sites'])})" for w in d["the_words"] if w["like"] == like]
        out += ["", title, "   " + "; ".join(some)]
    return out + ["", "THE SENTENCE", d["sentence"], "", "IN THE PAPER", d["in_the_paper"]]


# ---------------------------------------------------------------------------------------- the known cases: Linear B
HALVES = ("development", "trial")
AS_IT_IS, A_TENTH, A_FIFTH = "as it stands", "a tenth of the text misread", "a fifth of the text misread"
LOW_ONES, HIGH_ONES, BOTH_HIGH = "0.15 or less", "OPEN above 0.15, p below 0.01", "NO_TRACE, p below 0.01"
ARCHIVES = {"Knossos": ("KN",), "Pylos": ("PY",), "Mycenae with Thebes": ("MY", "TH")}
PERSONS, TOWNS = "names of persons at Knossos, not surely Greek", "77 Cretan places"
ONLY_THERE = "of these, only at Knossos and without a Greek ending"


@functools.lru_cache(None)
def front(word: str) -> tuple:
    """(length, six signs or more as six; what is left without the last sign, of two signs the word itself)"""
    n = word.count("-") + 1
    return min(6, n), word if n == 2 else word.rsplit("-", 1)[0]


def words_of(*sites: str) -> list:
    """All words that stand whole on a tablet of these archives (R765's table), one of each front"""
    rows = R761.table(ARCHIVES_TSV)
    return list(R761.once({r["word"]: () for r in rows if set(sites) & set(r["sites"].split(","))}))


def whole_lists(lists: dict) -> dict:
    """The count for lists of Linear B, whole: the archives as they stand, and R761's lists"""
    persons, elsewhere = lists["names of Knossos, the others"], set(map(front, words_of("PY", "MY", "TH")))
    greek_ending = lambda w: w.rsplit("-", 1)[1] in ("jo", "ja", "wo", "we", "u") or w.endswith("o-ro")
    some = {**{name: words_of(*sites) for name, sites in ARCHIVES.items()}, PERSONS: persons,
            ONLY_THERE: [w for w in persons if front(w) not in elsewhere and not greek_ending(w)],
            "names of persons at Knossos, Greek beyond doubt": lists["names of Knossos, Greek beyond doubt"],
            TOWNS: lists["towns"], "names of persons at Pylos, not surely Greek": lists["names of Pylos, the others"],
            "names of persons at Pylos, Greek beyond doubt": lists["names"],
            "places on the tablets of Pylos": lists["places on the tablets of Pylos"],
            "words of the Greek accounts": lists["words"]}
    return {k: {"words": len(v), **measure(R761.once(dict.fromkeys(v, ())))} for k, v in some.items()}


def before_each(words) -> dict:
    """{r, s, n, m, another stop: (pairs of a stop and such a sign, K)}, without the last sign: r and s have the mark"""
    out = {name: [] for name in ("r", "s", "n", "m", "another stop")}
    for w in words:
        x = [sound(s) for s in w.split("-")]
        for a, b in zip(x[:-2], x[1:-1]):
            name = "another stop" if b and b[0] in STOPS else b and b[0]
            if a and a[0] in STOPS and name in out:
                out[name].append((*a, *b))
    return {name: [len(some), share(some)[2]] for name, some in out.items()}


@functools.lru_cache(None)
def tablets() -> dict:
    """{archive: [the whole words of one tablet]}, from the local copy of linearb.xyz"""
    maker = _load("r767_r761_lists", "analysis/r761_linear_b_lists.py")
    out = {"KN": [], "PY": []}
    for document in maker.documents(maker.folder_of_the_files()):
        if document[0] in out:
            words = [w for w, at in maker.occurrences([document]).items()
                     if any(whole for _, whole, _ in at) and w.count("-") < LONGEST]
            out[document[0]] += [words] if words else []
    return {"Knossos": out["KN"], "Pylos": out["PY"]}


def as_it_came(some: list, rng: random.Random) -> list:
    """Whole tablets by lot, until the different fronts of their words are as many of each length as Linear A has"""
    got, wanted = {k: {} for k in LENGTHS}, sum(LENGTHS.values())
    for words in rng.sample(some, len(some)):
        for w in words:
            k, stem = front(w)
            if len(got[k]) < LENGTHS[k]:
                got[k].setdefault(stem, w)
        if sum(map(len, got.values())) == wanted:
            break
    return [w for of in got.values() for w in of.values()]


def by_length(words) -> dict:
    """{'r' and 's' for the tested pairs, 'others', 'no stop': {length of the word: the pairs}}"""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    for w in words:
        for k, p in in_word(w):
            out[p[2] if k == "tested" else k][front(w)[0]].append(p)
    return out


def by_lot(some: list, n: int, rng: random.Random) -> list:
    """n of some pairs, with repetition only if there are fewer"""
    return rng.sample(some, n) if len(some) >= n else rng.choices(some, k=n) if some else []


def cut(pool: dict, rng: random.Random) -> tuple:
    """As many tested pairs with r and with s, and as many others, as Linear A has, from words of the same lengths;
    where a length has too few, the next ones help out"""
    def some(name: str, length: int, n: int) -> list:
        near, of = [], pool[name]
        for k in sorted(of, key=lambda k: abs(k - length)):
            near += of[k]
            if len(near) >= n:
                break
        return by_lot(near, n, rng)

    return ([p for (length, d), n in TESTED.items() for p in some(d, length, n)],
            [p for length, n in OTHERS.items() for p in some("others", length, n)])


def outcome(tested: list, others: list) -> tuple:
    """(D, whether p is below 0.01) of a trial; the exact p is asked only where K leaves a doubt"""
    k = share(tested)[2]
    return k - share(others)[2], k > 0.27 or k > 0.1 and exact_p(tested) < ALPHA


def rates(found: list) -> dict:
    """What became of the trials, of 100; and the middle D"""
    of = lambda hit: round(100 * sum(hit(d, sure) for d, sure in found) / len(found), 1)
    named = {name: of(lambda d, sure: label(d, 0 if sure else 1) == name) for name in LABELS}
    return {"trials": len(found), **named, LOW_ONES: of(lambda d, sure: d <= LOW),
            HIGH_ONES: of(lambda d, sure: LOW < d < UP and sure), BOTH_HIGH: of(lambda d, sure: d <= DOWN and sure),
            "D": round(statistics.median(d for d, _ in found), 3)}


def other_vowels(words, rng: random.Random) -> list:
    """Every sign gets the vowel of a sign of its own row of consonants, by lot"""
    rows = collections.defaultdict(list)
    for s in sorted({s for w in words for s in w.split("-") if sound(s)}):
        rows[sound(s)[0]].append(s)
    value = {a: b for row in rows.values() for a, b in zip(row, rng.sample(row, len(row)))}
    return ["-".join(value.get(s, s) for s in w.split("-")) for w in words]


def fewer_e_and_o(words, rng: random.Random) -> list:
    """Half of the e written as i and half of the o as a, now and then: Linear A has few signs with e and o (R765)"""
    def sign(s: str) -> str:
        x = sound(s)
        return x[0] + {"e": "i", "o": "a"}[x[1]] if x and x[1] in "eo" and rng.random() < 0.5 else s
    return ["-".join(map(sign, w.split("-"))) for w in words]


def free_of_the_rule(tested: list, pool: dict, rng: random.Random) -> list:
    """The first vowels of 26 of the 71 pairs dealt anew among them. So many begin with q or d in Linear A."""
    r, s = ([p for p in tested if p[2] == d] for d in "rs")
    rng.shuffle(r)
    rng.shuffle(s)
    free = r[:15] + s[:11]
    vowels = rng.sample([p[1] for p in free], len(free))
    return r[15:] + s[11:] + [(p[0], v, *p[2:]) for p, v in zip(free, vowels)]


def ptk_alone(tested: list, pool: dict, rng: random.Random) -> list:
    """Only pairs with p, t or k, as many as Linear A has"""
    return [p for d, n in WITH_PTK.items() for p in by_lot(
        [p for some in pool[d].values() for p in some if p[0] in "ptk"], n, rng)]


misread = lambda part: lambda words, rng: R761.misread(words, part, rng)
STATES = {                          # name: (what is done with the words, what with the tested pairs, number of samples)
    AS_IT_IS: (None, None, 1000), A_TENTH: (misread(0.1), None, 1000), A_FIFTH: (misread(0.2), None, 1000),
    "a third of the text misread": (misread(1 / 3), None, 400),
    "the vowels dealt anew in every row": (other_vowels, None, 400),
    "half of the e written as i, half of the o as a": (fewer_e_and_o, None, 400),
    "26 of the 71 pairs free of the rule": (None, free_of_the_rule, 400),
    "the same, a fifth of the text misread": (misread(0.2), free_of_the_rule, 400),
    "p, t and k alone, 45 pairs": (None, ptk_alone, 400)}


def in_samples(some: list, rng: random.Random) -> dict:
    """Samples of the tablets of one archive, as Linear A came to us"""
    out = {}
    for state, (change, after, samples) in STATES.items():
        found = []
        for _ in range(samples):
            words = as_it_came(some, rng)
            pool = by_length(change(words, rng) if change else words)
            tested, others = cut(pool, rng)
            found.append(outcome(after(tested, pool, rng) if after else tested, others))
        out[state] = rates(found)
    return out


def held_by_the_interval(words, rng: random.Random, samples: int = 200) -> dict:
    """How often the middle 95% of a sample hold the mean of all. The samples have Linear A's lengths of words and are
    drawn with repetition, as the interval draws the words of its sample again."""
    of = collections.defaultdict(list)
    for w in words:
        of[front(w)[0]].append(w)
    some, d = [[w for k, n in LENGTHS.items() for w in rng.choices(of[k], k=n)] for _ in range(samples)], []
    for drawn in some:
        x = pairs(drawn)
        d.append(share(x["tested"])[2] - share(x["others"])[2])
    mean, ends = statistics.mean(d), [interval(drawn, rng, 200) for drawn in some]
    return {"samples": samples, "D": mean, "held in": round(100 * sum(a <= mean <= b for a, b in ends) / samples, 1),
            "width": statistics.median(b - a for a, b in ends)}


def part_linear_b(rng: random.Random) -> dict:
    return {"whole": whole_lists(R761.linear_b()), "a stop before": {
        name: before_each(words_of(*sites)) for name, sites in ARCHIVES.items()},
            "samples": {k: in_samples(v, rng) for k, v in tablets().items()},
            "interval": {k: held_by_the_interval(words_of(*ARCHIVES[k]), rng) for k in tablets()}}


# --------------------------------------------------------------------------------- the known cases: other languages
WAYS = {"linear_b": "a stop before a consonant takes the vowel of the next syllable, as in Linear B",
        "cyprus": "the same, and r, l, s, j, w before a consonant take the vowel before them, as on Cyprus",
        "stop_out": "a stop before a consonant is not written",
        "second_out": "r, l, n, m, s after a stop are not written",
        "always_a": "a stop before a consonant always takes a", "always_i": "always i", "always_u": "always u",
        "vowel_before": "it takes the vowel before it (at the beginning of a word the next)",
        "no_clusters": "as in Linear B, without the words in which a vowel is borrowed"}
SIX = tuple(WAYS)[2:8]                                                      # the ways of writing that leave no trace
# the families on which the rule was chosen, by lot (54 languages); the other eleven (53) were kept for the trial
DEVELOPMENT = {"Abkhaz-Adyge", "Afro-Asiatic", "Ainu", "Chukotko-Kamchatkan", "Dravidian", "Indo-European",
               "Kartvelian", "Koreanic", "Mongolic-Khitan", "Sino-Tibetan"}
SHARES = ("under 0.15", "0.15 to 0.30", "0.30 to 0.45", "0.45 and more")


@functools.lru_cache(None)
def r748():
    return _load("r767_r748", "analysis/r748_other_languages_control.py")          # sounds to Linear B's spelling


@functools.lru_cache(None)
def languages() -> dict:
    """{language: (its family, its different words as sounds, ready for the spelling)}"""
    m, folder = r748(), Path(os.environ["LINA_NORTHEURALEX"])
    for name, want in m.HASHES.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != want:
            raise SystemExit(f"R767: {name} is not the file of NorthEuraLex 0.9 that the round was made with")
    csv.field_size_limit(10 ** 7)

    def read(name: str) -> list:
        with (folder / name).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    forms, out = collections.defaultdict(list), {}
    for r in read("forms.csv"):
        forms[r["Language_ID"]] += [part.split() for part in " ".join(r["Segments"].split()).split("+")]
    for r in read("languages.csv"):
        has = {c for word in forms[r["ID"]] for segment in word for c in segment}
        uvular = "K" if m.R_SOUNDS & has and "ʀ" not in has else "R"
        words = (tuple(m.join([x for segment in word for x in m.sounds(segment, uvular)])) for word in forms[r["ID"]])
        out[r["Name"]] = r["Family"], [w for w in dict.fromkeys(words) if w]
    return out


def written(phones: tuple, way: str = "linear_b") -> list:
    """The signs of a word by one of the WAYS: [(consonant, vowel, whether the vowel is borrowed)]. linear_b gives the
    signs of R748's spell()."""
    m, out, spoken, skip = r748(), [], "", -1

    def add(x: str, vowel: str, borrowed: bool) -> None:                                   # there is no ji and no wu
        out.append(("", vowel, False) if (x, vowel) in {("J", "i"), ("W", "u")} else (x.lower(), vowel, borrowed))

    for i, x in enumerate(phones):
        after = phones[i + 1:]
        following = next((y for y in after if y.islower()), "")
        if x == m.BREAK or i == skip:
            continue
        if x.islower():
            if not i or phones[i - 1] == m.BREAK or phones[i - 1].islower():
                add("", x, False)
            spoken = x
        elif not following:                                                                    # the end of the word
            if way == "cyprus" and i and not (x in "NM" and after):
                add(x, "e", True)
        elif after[0].islower():
            add(x, after[0], False)
        elif x in m.STOPS or (x, after[0]) in m.WRITTEN:
            vowel, stop = {"J": "i", "W": "u"}.get(after[0], following), x in m.STOPS
            if stop and way == "stop_out":
                continue
            if stop and way == "second_out" and after[0] in "RNMS" and len(after) > 1 and after[1].islower():
                add(x, after[1], False)
                skip = i + 1
                continue
            if stop and way.startswith("always"):
                vowel = way[-1]
            if stop and way == "vowel_before":
                vowel = spoken or vowel
            add(x, vowel, True)
        elif way == "cyprus" and x in "RSWJ":
            add(x, spoken or following, True)
    return out


def in_this_way(words: list, way: str) -> dict:
    """{word of two signs or more: its signs}, one of each front, by one of the WAYS"""
    fronts = {}
    for phones in words:
        signs = written(phones, "linear_b" if way == "no_clusters" else way)
        if len(signs) > 1 and not (way == "no_clusters" and any(borrowed for _, _, borrowed in signs)):
            word = "-".join(c + v for c, v, _ in signs)
            key = len(signs) == 2, front(word)[1]                        # ka-ra and ka-ra-ta are two different fronts
            if key not in fronts or word < fronts[key][0]:
                fronts[key] = word, signs
    return dict(fronts.values())


def for_two_consonants(some) -> float:
    """The share of the tested pairs whose first vowel is borrowed: they stand for two consonants in a row"""
    borrowed = [w[i][2] for w in some for i in range(len(w) - 2) if w[i][0] in STOPS and w[i + 1][0] in SECOND]
    return sum(borrowed) / len(borrowed) if borrowed else 0.0


def part_languages(rng: random.Random, trials: int = 80) -> dict:
    """Every language in every way of writing; writes the table as well"""
    rows, found, own = [], {way: {half: ([], []) for half in HALVES} for way in WAYS}, {}
    for way in WAYS:
        for name, (family, words) in languages().items():
            half, signs = HALVES[family not in DEVELOPMENT], in_this_way(words, way)
            x, pool, two = pairs(signs), by_length(signs), for_two_consonants(signs.values())
            r, s = (sum(p[2] == d for p in x["tested"]) for d in "rs")
            k, other, no_stop = (share(x[what])[2] for what in ("tested", "others", "no stop"))
            some = [outcome(*cut(pool, rng)) for _ in range(trials)] if r >= 10 and s >= 5 and r + s >= 25 else []
            of = rates(some) if some else {}
            rows.append((name, family, half, way, len(signs), r, s, *(f"{v:.3f}" for v in (
                k, other, k - other, no_stop - other, two)), *(of.get(what, "") for what in (RULE, NO))))
            if some:
                found[way][half][0].extend(some)
                found[way][half][1].append(no_stop - other)
            if some and way == "linear_b":
                own[name] = {"share": two, "D": k - other, "half": half, "words": list(signs), "pool": pool,
                             "some": some}
    head = [f"# The words of {len(languages())} languages (NorthEuraLex 0.9, J. Dellert and others 2020, CC BY 4.0) in",
            "# the signs of Linear B, written in nine ways, and the count of R767 on each list. Made by",
            "# analysis/r767_two_consonants.py with --known-case. half: the families on which the rule was chosen, and",
            "# those kept for the trial.", *(f"# {way}: {what}." for way, what in WAYS.items()),
            "# share: the part of the tested pairs in which the stop stands directly before the consonant of the next",
            f"# sign. {RULE}, {NO}: of {trials} trials with as many pairs as Linear A has, per cent; empty where a",
            "# list has too few pairs (10 with r, 5 with s and 25 together are asked).",
            "\t".join(("language", "family", "half", "way", "words", "pairs_with_r", "pairs_with_s", "K_tested",
                       "K_others", "D", "Y", "share", RULE, NO))]
    LANGUAGES_TSV.write_bytes(("\n".join(head + ["\t".join(map(str, r)) for r in rows]) + "\n").encode("utf-8"))
    group = lambda x: SHARES[sum(x["share"] >= line for line in (0.15, 0.30, 0.45))]
    many = {half: [x for x in own.values() if x["share"] >= 0.3 and x["half"] == half] for half in HALVES}
    every = lambda some: rates([y for x in some for y in x["some"]])
    spoiled = lambda some, part, n=600: rates([outcome(*cut(by_length(R761.misread(x["words"], part, rng)), rng))
                                               for x in some for _ in range(math.ceil(n / len(some)))])
    off = sorted(x["D"] - x["share"] for x in own.values())
    return {"ways": {way: {half: {"languages": len(y), "Y": statistics.median(y), **rates(some)}
                           for half, (some, y) in x.items()} for way, x in found.items()},
            "by_share": {name: {"languages": len(some), **every(some)} for name in SHARES
                         for some in [[x for x in own.values() if group(x) == name]]},
            "share of 0.30 or more": {half: {"languages": len(some), AS_IT_IS: every(some), A_TENTH: spoiled(some, 0.1),
                                             A_FIFTH: spoiled(some, 0.2)} for half, some in many.items()},
            "few_clusters": {name: {"share": x["share"], "whole list": x["D"], **rates(
                [outcome(*cut(x["pool"], rng)) for _ in range(400)])} for name, x in own.items() if x["share"] < 0.15},
            "scale": {"languages": len(own), "correlation": statistics.correlation(
                [x["share"] for x in own.values()], [x["D"] for x in own.values()]),
                "middle of D less the share": statistics.median(off), "standard deviation": statistics.pstdev(off),
                "two thirds of them": [off[len(off) // 6], off[-(len(off) // 6) - 1]]}}


# ----------------------------------------------------------------------------------- the known cases: what is left
def part_made_up(rng: random.Random, lists: int = 1000) -> dict:
    """Lists with Linear A's numbers of pairs and with about its chance of like vowels (0.28 over all pairs, R725), in
    which a known share of the tested pairs takes the vowel of the next sign"""
    first, second, out = (40, 10, 24, 6, 20), (45, 15, 15, 10, 15), {}

    def some(d: str, n: int, part: float) -> list:
        both = zip(rng.choices(VOWELS, first, k=n), rng.choices(VOWELS, second, k=n))
        return [("t", u if rng.random() < part else v, d, u) for v, u in both]

    for part in (0.0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5):
        out[f"{part:.2f}"] = rates([outcome(some("r", 44, part) + some("s", 27, part), some("n", 221, 0.0))
                                    for _ in range(lists)])
    return out


def rate_of_all(words) -> float:
    """The rate of like vowels over ALL neighbouring signs, the last one too, against the shares of the vowels at the
    beginning, inside and at the end of words. R725 has 0.98 for Linear A."""
    of, both, like = [collections.Counter() for _ in range(3)], collections.Counter(), 0
    for w in words:
        x = [sound(s) for s in w.split("-")]
        for i, (a, b) in enumerate(zip(x, x[1:])):
            if a and b:
                last = i == len(x) - 2
                both[min(i, 1), 1 + last] += 1
                like += a[1] == b[1]
                of[min(i, 1)][a[1]] += 1
                of[2][b[1]] += last
    return like / sum(k * sum(of[i][v] * of[j][v] for v in VOWELS) / (of[i].total() * of[j].total())
                      for (i, j), k in both.items())


def odds_of_a_stop(words) -> float:
    """How much likelier a stop stands before r or s than before another consonant, by the odds of signs without a stop;
    by the consonants alone, without the last sign. Linear A has 1.10."""
    n = collections.Counter()
    for w in words:
        x = [(sound(s) or (None,))[0] for s in w.split("-")]
        n.update((a in STOPS, b in SECOND) for a, b in zip(x[:-2], x[1:-1]) if a is not None and b)
    q = lambda stop, second: n[stop, second] + 0.5
    return q(True, True) * q(False, False) / (q(True, False) * q(False, True))


def part_foreseen(rng: random.Random) -> dict:
    """How often a list that has both known numbers of Linear A gets each label: of living languages written as in
    Linear B, and in the six other ways; and at even odds between the two beforehand"""
    like_a = lambda words: 0.93 <= rate_of_all(words) <= 1.03
    found, trials, rate = {True: [], False: []}, collections.Counter(), {}
    for way in ("linear_b", *SIX):
        rule, draws, hits = way == "linear_b", 60 if way == "linear_b" else 10, 0
        for _, words in languages().values():
            some = list(in_this_way(words, way))
            for _ in range(draws):
                drawn = R761.drawn(some, LENGTHS, rng)
                trials[rule] += 1
                if like_a(drawn):
                    hits += 1
                    if 0.75 <= odds_of_a_stop(drawn) <= 1.45:
                        found[rule].append(outcome(*cut(by_length(drawn), rng)))
        rate[way] = 100 * hits / (len(languages()) * draws)
    both, of = {k: len(v) / trials[k] for k, v in found.items()}, {k: rates(v) for k, v in found.items()}
    samples = [as_it_came(some, rng) for some in tablets().values() for _ in range(300)]
    ends = lambda values: [sorted(values)[k] for k in (30, -31)]                               # 5 and 95 of 100
    return {"with the rate of 0.93 to 1.03, of 100": {**rate, "samples of Knossos and Pylos": 100 * sum(
        map(like_a, samples)) / 600}, "with both numbers, of 100": {
            "linear_b": 100 * both[True], "the six other ways": 100 * both[False], "samples of Knossos and Pylos":
            100 * sum(like_a(x) and 0.75 <= odds_of_a_stop(x) <= 1.45 for x in samples) / 600},
        "samples of Knossos and Pylos, 5 to 95 of 100": {
            "rate": ends([rate_of_all(x) for x in samples]), "odds": ends([odds_of_a_stop(x) for x in samples])},
        "linear_b": of[True], "the six other ways": of[False], "at even odds beforehand": {
            name: sum(both[k] * of[k][name] for k in of) / sum(both.values()) for name in (*LABELS, LOW_ONES)}}


def part_wrong_sounds(rng: random.Random, cases: int = 5) -> dict:
    """R761 found the words of the accounts at 37 from the 77 places. How often do two lists of one language, in R761's
    sizes, lie as near, if a part of the first has wrong sounds? (Its distance in the fast form of R765.)"""
    r765, out = _load("r767_r765", "analysis/r765_what_sounds_can_tell.py"), {}
    lists = [sorted({*x["nouns"][0], *x["other words"][0]}) for _, x in r765.living().values()]
    lists = [x for x in lists if len(x) >= 700]
    for name, part in ((AS_IT_IS, 0), (A_TENTH, 0.1), (A_FIFTH, 0.2), ("a third of the text misread", 1 / 3),
                       ("the vowels dealt anew in every row", None)):
        near = 0
        for some in (rng.sample(x, len(x)) for x in lists for _ in range(cases)):
            words = R761.drawn(some[77:], R761.LENGTHS, rng)
            words = other_vowels(words, rng) if part is None else R761.misread(words, part, rng) if part else words
            near += r765.distance(r765.Counted(words, False), r765.Counted(some[:77], False)) <= 37
        out[name] = 100 * near / (len(lists) * cases)
    return {"languages": len(lists), "cases": len(lists) * cases, "at 37 or less, of 100": out}


PARTS = {"linear_b": part_linear_b, "languages": part_languages, "made_up": part_made_up, "foreseen": part_foreseen,
         "wrong_sounds": part_wrong_sounds}


def known_lines(d: dict) -> list:
    """The known cases in words"""
    b, x, f, wrong = d["linear_b"], d["languages"], d["foreseen"], d["wrong_sounds"]
    line = lambda r: (f"D {r['D']:+.2f} | " + ", ".join(f"{k} {r[k]:.1f}" for k in LABELS)
                      + "".join(f" | {k} {r[k]:.1f}" for k in (LOW_ONES, HIGH_ONES, BOTH_HIGH)))
    out = ["R767 -- THE KNOWN CASES (nothing of Linear A but numbers of words and of pairs, counted without vowels)",
           "of 100 trials; D: the surplus of like vowels, tested pairs less others; the lines are 0.30 and 0.05", "",
           "1. LINEAR B. Whole lists: like of tested pairs, by chance, p; K, K of the others (their number), D; Y"]
    out += [f"   {k} ({v['words']} words): {v['like']} of {v['tested']}, by chance {v['expected']:.1f}, p "
            f"{chance(v['p'])}; {v['K']:+.2f}, {v['K_others']:+.2f} ({v['others']}), {v['D']:+.2f}; {v['Y']:+.2f}"
            for k, v in b["whole"].items()]
    out += [f"   K of a stop before (pairs), {name}: " + ", ".join(f"{d} {k:+.2f} ({n})" for d, (n, k) in each.items())
            for name, each in b["a stop before"].items()]
    out += ["   Samples as Linear A came to us: whole tablets by lot, 541 words in its lengths, one word of each",
            "   front, 71 tested and 221 other pairs in words of the same lengths"]
    out += [f"   {site}, {state} ({r['trials']}): {line(r)}" for site, states in b["samples"].items()
            for state, r in states.items()]
    out += [f"   {k}: the 95% hold the mean of all samples in {v['held in']} of 100 ({v['samples']} samples drawn with "
            f"repetition, mean D {v['D']:.2f}, width {v['width']:.2f})" for k, v in b["interval"].items()]
    out += ["", "2. OTHER LANGUAGES (NorthEuraLex 0.9), pairs drawn in the same way; the half on which the rule was "
            "chosen, and the other"]
    for way, halves in x["ways"].items():
        out += [f"   {way}: {WAYS[way]}"]
        out += [f"      {half} ({r['languages']} languages, middle Y {r['Y']:+.2f}): {line(r)}"
                for half, r in halves.items()]
    out += ["   as in Linear B, by the share of the tested pairs that stand for two consonants in a row",
            *(f"      {k} ({r['languages']} languages): {line(r)}" for k, r in x["by_share"].items()),
            *(f"      0.30 and more, {half} ({r['languages']} languages), {state}: {line(r[state])}"
              for half, r in x["share of 0.30 or more"].items() for state in (AS_IT_IS, A_TENTH, A_FIFTH)),
            f"   the languages with a share under 0.15 (share, D, {RULE} and {NO} of 100): " + "; ".join(
                f"{k} {r['share']:.2f}, {r['whole list']:+.2f}, {r[RULE]:.0f}, {r[NO]:.0f}" for k, r in sorted(
                    x["few_clusters"].items(), key=lambda r: (-r[1][RULE], r[1][NO])))]
    s, low, high = x["scale"], *x["scale"]["two thirds of them"]
    out += [f"   D and that share in {s['languages']} languages: correlation {s['correlation']:.2f}; D less the share: "
            f"middle {s['middle of D less the share']:+.2f}, two thirds of them {low:+.2f} to {high:+.2f}, standard "
            f"deviation {s['standard deviation']:.2f}", "",
            "3. MADE-UP LISTS in which this share of the tested pairs takes the next vowel",
            *(f"   {part}: {line(r)}" for part, r in d["made_up"].items()), "",
            "4. WHAT TWO KNOWN NUMBERS FORETELL: the rate of like vowels over all pairs (Linear A 0.98) and the odds",
            "   of a stop before r or s (1.10). Samples of Knossos and Pylos have, 5 to 95 of 100, "
            + ", ".join(f"{k} {a:.2f} to {b:.2f}" for k, (a, b) in f[
                "samples of Knossos and Pylos, 5 to 95 of 100"].items()),
            "   of 100 lists with a rate of 0.93 to 1.03: " + ", ".join(
                f"{k} {v:.1f}" for k, v in f["with the rate of 0.93 to 1.03, of 100"].items()),
            "   of 100 lists with this rate and odds of 0.75 to 1.45: " + ", ".join(
                f"{k} {v:.1f}" for k, v in f["with both numbers, of 100"].items()), "   the labels of these",
            *(f"   {k} ({f[k]['trials']}): {line(f[k])}" for k in ("linear_b", "the six other ways")),
            "   at even odds beforehand: " + ", ".join(
                f"{k} {v:.0f}" for k, v in f["at even odds beforehand"].items()), "",
            f"5. WRONG SOUNDS. Two lists of one language ({wrong['languages']} languages, {wrong['cases']} cases) at",
            "   37 or less from each other, as R761 found the words of the accounts and the 77 places, of 100: "
            + "; ".join(f"{k} {v:.1f}" for k, v in wrong["at 37 or less, of 100"].items())]
    return out


def in_short(x):
    """Numbers with six decimals at most, so that a report can be held against a second run"""
    if isinstance(x, float):
        return round(x, 6)
    if isinstance(x, dict):
        return {k: in_short(v) for k, v in x.items()}
    return [in_short(v) for v in x] if isinstance(x, (list, tuple)) else x


def known_case(asked: list) -> None:
    folder, texts = os.environ.get("LINA_NORTHEURALEX") or "", os.environ.get("LINA_LINEARB_JS") or ""
    if not all((Path(folder) / name).is_file() for name in ("forms.csv", "languages.csv")) or not Path(texts).is_file():
        raise SystemExit("R767: the known cases need LINA_LINEARB_JS, the file LinearBInscriptions.js of linearb.xyz "
                         "with lexicon.js beside it, and LINA_NORTHEURALEX, the folder with forms.csv and "
                         "languages.csv of NorthEuraLex 0.9. Nothing was written.")
    FOLDER.mkdir(parents=True, exist_ok=True)
    found = json.loads(KNOWN_JSON.read_text(encoding="utf-8")) if asked and KNOWN_JSON.is_file() else {}
    for part in asked or PARTS:
        found[part] = in_short(PARTS[part](random.Random(f"{SEED}/{part}")))
    found = {part: found[part] for part in PARTS if part in found}
    KNOWN_JSON.write_bytes((json.dumps(found, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    if len(found) < len(PARTS):
        print("made: " + ", ".join(found) + "; still to be made: " + ", ".join(p for p in PARTS if p not in found))
        return
    text = "\n".join(known_lines(found)) + "\n"
    KNOWN_TXT.write_bytes(text.encode("utf-8"))
    print(text)


# ------------------------------------------------------------------------------------------------------ the self-test
def with_one_vowel(words, vowel: str = "i") -> list:
    """The words with one vowel in every stop before r or s"""
    def one(word: str) -> str:
        signs = word.split("-")
        for k, i in places(word, last=True):
            signs[i] = sound(signs[i])[0] + vowel if k == "tested" else signs[i]
        return "-".join(signs)
    return [one(w) for w in words]


def selftest() -> bool:
    """Lists of Linear B in the form of Linear A's records, read by the same functions; no file of Linear A is
    opened."""
    lists, rng, passed = R761.linear_b(), random.Random(f"{SEED}/selftest"), []

    def check(what: str, got, want) -> None:
        passed.append(got == want)
        print(f"as it should be: {what}: {got}" if got == want else f"WRONG: {what}: {got}, not {want}")

    x = pairs(["ka-ra-pu-sa-ta", "a-ta-ni", "*301-ra-ta", "wi-ri-sa-ti", "a-mi-ni-so", "ta-ro", "sa-ra2-ka", "qa-a-ti"])
    signs = lambda some: [f"{p[0]}{p[1]}-{p[2]}{p[3]}" for p in some]
    check("the tested pairs", signs(x["tested"]), ["ka-ra", "pu-sa"])
    check("the other pairs", signs(x["others"]), ["ra-pu", "a-ta", "a-mi"])
    check("no stop before r or s", signs(x["no stop"]), ["ri-sa", "sa-ra"])
    persons = list(R761.once(dict.fromkeys(lists["names of Knossos, the others"], ())))
    known = json.loads(KNOWN_JSON.read_text(encoding="utf-8"))
    for what, words, want in (("the names of persons at Knossos", persons, RULE),
                              ("the same names, every stop before r or s written with i", with_one_vowel(persons), NO)):
        d = count(R761.in_the_form_of_linear_a(words), {}, lists, 100)
        check(f"{what} (D {shown(d['decides']['D'])}, {d['decides']['tested']} pairs)", d["decides"]["label"], want)
        check("   a sentence without a gap", re.findall(r"[{}]", sentence(d, known)), [])
    found = collections.Counter(label(x["D"], x["p"]) for _ in range(50) for x in [measure(other_vowels(persons, rng))])
    check(f"the same names, the vowels dealt anew 50 times ({dict(found)}): {RULE}", found[RULE], 0)
    return all(passed)


# ------------------------------------------------------------------------------------------------- the registered run
def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def pins() -> dict:
    """{file: its hash} as the registration has them"""
    if not REGISTRATION.is_file():
        raise SystemExit(f"R767: the registration is missing (docs/{REGISTRATION.name}); nothing was counted.")
    return dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", REGISTRATION.read_text(encoding="utf-8"), re.M))


def build() -> dict:
    lists, known = R761.linear_b(), json.loads(KNOWN_JSON.read_text(encoding="utf-8"))
    if in_short(whole_lists(lists)) != known["linear_b"]["whole"]:                 # the count itself, before the corpus
        raise SystemExit("R767: the lists of Linear B do not give their known numbers; nothing was counted.")
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    doubtful, _ = _load("r767_r758", "analysis/r758_clear_readings_alone.py").align(corpus, R761.table(R761.MARKS))
    found = {"round": "r767", "registered": True, "corpus_sha256": sha(CORPUS), **count(corpus, doubtful, lists)}
    return json.loads(json.dumps(in_short({**found, "sentence": sentence(found, known),
                                           "in_the_paper": in_the_paper(found, known)}), ensure_ascii=False))


def registered() -> None:
    want = pins()
    changed = [f for f in PINNED if not (ROOT / f).is_file() or sha(ROOT / f) != want.get(f)]
    if changed:
        raise SystemExit(f"R767: not the registered files: {', '.join(changed)}; nothing was counted.")
    found, known = build(), json.loads(KNOWN_JSON.read_text(encoding="utf-8"))
    OUT_JSON.write_bytes((json.dumps(found, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(found, known)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


def main(argv: list) -> None:
    if argv == ["--selftest"]:
        raise SystemExit(0 if selftest() else "R767: the self-test failed")
    if argv[:1] == ["--known-case"] and set(argv[1:]) <= set(PARTS):
        known_case(argv[1:])
    elif argv == ["--registered"]:
        registered()
    else:
        raise SystemExit("R767: nothing was counted. This is a registered round: its one run on Linear A needs the "
                         "argument --registered, after docs/R767_TWO_CONSONANTS_REGISTRATION.md has been published. "
                         f"--selftest and --known-case [{' '.join(PARTS)}] do not touch Linear A.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
