"""
R761 (registered: docs/R761_WORDS_AND_TOWNS_REGISTRATION.md): ARE THE WORDS OF THE ACCOUNTS BUILT LIKE THE NAMES OF
CRETAN TOWNS?
===================================================================================================================

Why. The tablets of Knossos are in Greek, but most of the Cretan towns that they name have names that are not Greek. If
the words of Linear A's accounts are of the kind of these names, both should use the signs of the syllabary equally
often, read with the values that the signs have in Linear B. Greek words and Greek names should not.

WHAT IS READ. Linear A: the current corpus; tablets, bars and lames (short thin tablets). A word has two signs or more.
- A broken word does not count, nor a word with a lost sign directly beside it. The break is taken from the word, from
  its glyphs and from the line of text: three breaks stand only there (KH 102, KH 104, PH 54).
- A word with a sign that cannot be read ([?]) does not count, nor one that holds a sign for a vessel, a spice or wine
  (PU-VIN on HT 14 and HT 123+124a).
- A word that the editors doubt counts like any other. A second count, which does not decide, leaves out whatever is
  marked in J. Younger's transcription (the table and the placing of R758).
- The words of account KU-RO, PO-TO-KU-RO, KI-RO and SA-RA2 do not count.
- A word counts once, however often it occurs: on one side or several, on one tablet or many. Of words of three signs or
  more with the same signs but the last, one counts. Words of two signs all count.
- A word that stands in one of the three lists of Linear B does not count, so that no shared word carries the answer.
Linear B, from two small tables that r761_linear_b_lists.py made (reports/r761/): TOWNS, 79 places of Crete on the
tablets of Knossos, each with its source (called towns for short; one is a mountain, one a sanctuary); WORDS, 466 words
of the Greek accounts that are no names; NAMES, 99 names of persons at Pylos that the author of the design took for
Greek beyond doubt.

WHAT IS COUNTED. A word is taken without its last sign, where Greek has its endings. Of the first sign and of every
inner sign two things count: its consonant (13 rows, the plain vowels being one of them) and its vowel (a, e, i, and o
with u, since Linear A has few signs with o). A special sign counts like the plain one (RA2 as RA, PA3 as PA, A2, AI and
AU as A, NWA as NA, TWO as TO), and *21F inside a word is QI. A sign without a known sound is passed over; a word that
has no other sign is left out (twelve words of Linear A, and two of the towns, so that 77 count). So every list has
four tables of counts: the consonants of first signs and of inner signs, and the vowels of both.

THE DISTANCE of two lists of n and m words. G says how badly one set of shares fits both lists (the likelihood ratio,
summed over the four tables, 1/4 added to every count); G0 is its mean when the words are dealt anew between the lists.
    D = 1000 x (G - G0) x (1/n + 1/m), as a whole number
D is about 0 for two halves of one list, whatever their length.

THE LABEL. T, W and N are the distances of Linear A's words to TOWNS, WORDS and NAMES.
    ONE_KIND_WITH_THE_TOWNS    T <= 600, W >= 900 and N >= 900
    MIXED_OR_NOT_SPECIFIC      T <= 600, but W or N is below 900
    ANOTHER_KIND               T >= 900
    UNDECIDED                  T lies between the two lines
The lines were drawn on the word lists of 52 languages and tried on 41 languages of other families.

BESIDE IT, without weight but where the registration says so: how many of 105 languages come as near to the towns; T by
the consonants and by the vowels alone; T without a tenth of the words or of the towns; the label for Haghia Triada and
for the other places apart, and on clear readings alone; the distances to five other lists of Linear B.

THE KNOWN CASES (--known-case). (1) In Linear B: Greek words and places of Pylos must be ANOTHER_KIND; the names of
persons at Knossos, Cretan and Greek ones together, must be MIXED_OR_NOT_SPECIFIC; Greek words must be of one kind with
the names and the places of Pylos, and not with the towns. (2) In other languages (NorthEuraLex, in Linear B's spelling
by the rules of R748): words that are no nouns, as many and as long as Linear A's (all of them if there are fewer),
stand for the accounts, 77 nouns for the towns, and for the Greek lists words and nouns of an unrelated language that
lie at 900 or more from these nouns. How often is a language recognised, also if the unrelated language is as near as
Greek is to the towns, if signs have a wrong value, or if a part of the words is foreign? (3) The same words of every
language against the real towns.

Usage: r761_words_and_towns.py --registered    checks the hashes of the registration, counts, writes the report
       r761_words_and_towns.py --selftest      the reader and the label on cases with a known answer; some seconds
       r761_words_and_towns.py --known-case    some minutes; parts 2 and 3 need LINA_NORTHEURALEX, the folder with
                                               forms.csv, languages.csv and parameters.csv of NorthEuraLex 0.9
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
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRATION = ROOT / "docs" / "R761_WORDS_AND_TOWNS_REGISTRATION.md"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MARKS = ROOT / "data" / "external" / "zolden" / "underdots.tsv"
FOLDER = ROOT / "reports" / "r761"
TOWNS_TSV, LISTS_TSV = FOLDER / "towns_of_crete.tsv", FOLDER / "linear_b_lists.tsv"
LANGUAGES_TSV = FOLDER / "languages_and_the_towns.tsv"
KNOWN_JSON, KNOWN_TXT = FOLDER / "known_cases.json", FOLDER / "known_cases.txt"
OUT_JSON = FOLDER / "words_and_towns.json"
OUT_RESULTS = ROOT / "analysis" / "r761_words_and_towns_results.txt"
SEED, DEALS = 761, 2000
NEAR, FAR = 600, 900                                                                                 # the two lines
ONE, MIXED, OTHER, OPEN = "ONE_KIND_WITH_THE_TOWNS", "MIXED_OR_NOT_SPECIFIC", "ANOTHER_KIND", "UNDECIDED"
LABELS, DECIDE = (ONE, MIXED, OTHER, OPEN), ("towns", "words", "names")

TABLETS = ("Tablet", "3-sided bar", "4-sided bar", "Lames (short thin tablet)")
HT = "Haghia Triada"
LOST = "\U0001076b"
SIGN = re.compile(r"[A-Z]+[₂₃]?|\*\d+[a-zA-Z]?")                                            # one sign inside a word
NO_SYLLABLES = {"AROM", "VAS", "VS", "VIN"}                                               # spices, vessels and wine
ACCOUNT = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂"}

ROWS = ("", *"djkmnpqrstwz")
VOWELS = {"a": 0, "e": 1, "i": 2, "o": 3, "u": 3}
SOUND = re.compile(r"([djkmnpqrstwz]?)([aeiou])[234]?")
OTHER_SIGNS = {"ai": "a", "au": "a", "nwa": "na", "nwo": "no", "two": "to", "twe": "te", "dwe": "de", "dwo": "do",
               "pte": "pe"}
BLOCKS = ((0, 13), (13, 26), (26, 30), (30, 34))                 # consonants: first, inner; vowels: first, inner
XLNX = [(k + 0.25) * math.log(k + 0.25) for k in range(20000)]                                # a count with its 1/4
XLNX2 = [(k + 0.5) * math.log(k + 0.5) for k in range(40000)]                              # the counts of both lists

# Linear A's usable words by length (sizes only; six signs or more as six), and how many of them Haghia Triada has
LENGTHS = {2: 106, 3: 167, 4: 80, 5: 26, 6: 3}
AT_HT, CLEAR = 262, 327                                                       # CLEAR: usable on clear readings alone

# what the registration holds by its hash
PINNED = ("analysis/r761_words_and_towns.py", "analysis/r761_linear_b_lists.py",
          "analysis/r758_clear_readings_alone.py", "reports/r761/towns_of_crete.tsv",
          "reports/r761/linear_b_lists.tsv", "reports/r761/languages_and_the_towns.tsv",
          "reports/r761/known_cases.json", "data/corpus_current/linear_a_current.json",
          "data/external/zolden/underdots.tsv", "tests/test_r761_words_and_towns.py")
NORTHEURALEX = {"forms.csv": "30601828761662c5bf8a3f1e4d8f07aa7de485a48ce2e165dd5e8f4017f21565",
                "languages.csv": "47f2b7190b3ebe5d978805474a65c7b63707190eb1a2ac400234a64cb7c20df0",
                "parameters.csv": "b32bacf932a08b511e762d0fb14093314cb43d791626737a53a90f8a7213206b"}
GREEK = "ell"                                                    # Modern Greek does not count among the languages

# what will be written for each label; the numbers are filled in by the run. (The 77 places are the towns that count.)
SCALE = "the usual distance of two lists of one language is about 250, of two unrelated languages above 2,000"
CANNOT_SAY = " So the words, the values or the habits of spelling differ; the count cannot say which."
SENTENCES = {
    ONE: "In how often their signs occur, read with Linear B's values, the words of the accounts are as near to the "
         "names of 77 Cretan places on the tablets of Knossos as two lists of one language are to each other (distance "
         "{towns}; of 105 other languages none is nearer than {nearest} on average), and far from Greek words "
         "({greek_words}) and names ({greek_names}). Related languages look the same in about one case of ten, and a "
         "list of which half is from a third language in about half of the cases. This is a likeness of whole lists: "
         "it names no language, reads no word, and does not show that the vowels are read rightly.",
    MIXED: "In how often their signs occur, read with Linear B's values, the words of the accounts are near to the "
           "names of 77 Cretan places on the tablets of Knossos (distance {towns}), but at least one of the two Greek "
           "lists is not far either (words {greek_words}, names {greek_names}; " + SCALE + "). The names of persons at "
           "Knossos, Cretan and Greek ones together, give the same picture. So this does not tell of what kind the "
           "words are.",
    OTHER: "In how often their signs occur, read with Linear B's values, the words of the accounts are as far from the "
           "names of 77 Cretan places on the tablets of Knossos as lists of two languages are from each other "
           "(distance {towns}; from Greek words {greek_words}, from Greek names {greek_names}; " + SCALE + "). Two "
           "lists of one language lie at 900 or more in {false} of 100 cases, in Hebrew and Arabic in {semitic}, and "
           "in {false_fifth} if the signs of a fifth of the text have a wrong value." + CANNOT_SAY,
    OPEN: "Whether the words of the accounts are built like the names of 77 Cretan places on the tablets of Knossos "
          "could not be decided (a count fixed beforehand: distance {towns}, between the lines of 600 and 900; "
          + SCALE + ")."}
ADDED = {                                      # "vowels" takes the place of CANNOT_SAY, the others stand after the rest
    "vowels": " By the consonants alone the words and the names of the places are near to each other ({consonants}), "
              "so that it is the vowels that differ.",
    "parts": " The words of Haghia Triada and those found only elsewhere do not agree (distances {ht_towns} and "
             "{else_towns}); two parts of one list lie so far apart in fewer than 2 of 100 cases. So the answer for "
             "the whole list does not hold for each of the two.",
    "clear": " On clear readings alone (by J. Younger's marks of doubt, not by those of the printed edition) the "
             "distances to the places, to Greek words and to Greek names are {c_towns}, {c_words} and {c_names}, which "
             "would give another answer ({c_answer}), so that this one is not firm."}
IN_WORDS = {ONE: "near to the places and far from Greek", OTHER: "far from the places", OPEN: "not decided",
            MIXED: "near to the places, but a Greek list is not far either"}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------------------------------------ the words of Linear A
def countable(token: str) -> bool:
    signs = token.split("-")
    return (len(signs) > 1 and token not in ACCOUNT
            and all(SIGN.fullmatch(s) and s not in NO_SYLLABLES for s in signs))


def spelled(token: str) -> str:
    """A word in the spelling of Linear B's lists; *21F inside a word is the syllable QI."""
    word = "-".join("QI" if s == "*21F" else s for s in token.split("-"))
    return word.lower().replace("₂", "2").replace("₃", "3")


def account_words(corpus: dict, aside: dict | None = None) -> dict:
    """{word: the sites where it stands whole}. `aside`: {record: places of tokens that are left out}."""
    out = collections.defaultdict(set)
    for rid, rec in corpus.items():
        if rec["support"] not in TABLETS:
            continue
        tokens, glyphs, line, at = rec["transliteratedWords"], rec["words"], rec["parsedInscription"], 0
        if len(tokens) != len(glyphs):
            raise SystemExit(f"R761: the tokens and the glyphs of {rid} do not go together")
        for i, (token, glyph) in enumerate(zip(tokens, glyphs)):
            core = glyph.replace(LOST, "")
            if not core.strip():                                             # the end of a line, or a lost sign alone
                continue
            word, start = countable(token) and LOST not in glyph, line.find(core, at)
            if start < 0:
                if word:
                    raise SystemExit(f"R761: {token} of {rid} is not in the line of text")
                continue
            at = start + len(core)
            beside_a_break = LOST in line[max(0, start - 1):start] + line[at:at + 1]
            if word and not beside_a_break and i not in (aside or {}).get(rid, ()):
                out[spelled(token)].add(rec["site"])
    return dict(out)


def once(words: dict) -> dict:
    """Of words of three signs or more with the same signs but the last, the first in the order of the alphabet, with
    the sites of them all."""
    fronts = {}
    for w in sorted(words):
        *front, _ = w.split("-")
        first = fronts.setdefault(tuple(front) if len(front) > 1 else w, (w, set()))
        first[1].update(words[w])
    return dict(sorted(fronts.values()))


def usable(words: dict, lists: dict) -> dict:
    """The words that count: none that stands in one of the three lists, one of each front, each with a known sound."""
    shared = {w for name in DECIDE for w in lists[name]}
    return {w: at for w, at in once({w: at for w, at in words.items() if w not in shared}).items() if cells(w)}


# --------------------------------------------------------------------------------------------------------- the distance
def sound(sign: str):
    """(consonant, vowel) of a sign as numbers, by the values of Linear B; None without a known sound."""
    m = SOUND.fullmatch(OTHER_SIGNS.get(sign, sign))
    return (ROWS.index(m[1]), VOWELS[m[2]]) if m else None


@functools.lru_cache(None)
def cells(word: str) -> tuple:
    """The places of a word in the four tables: a consonant and a vowel for each sign but the last."""
    out = []
    for i, sign in enumerate(word.split("-")[:-1]):
        x = sound(sign)
        if x:
            out += [x[0] + (13 if i else 0), 26 + x[1] + (4 if i else 0)]
    return tuple(out)


def tally(some: list) -> list:
    out = [0] * 34
    for word in some:
        for i in word:
            out[i] += 1
    return out


def misfit(x: list, y: list, blocks: tuple = BLOCKS) -> float:
    """G: twice the log of the likelihood with shares of their own for each list over that with common shares."""
    g = 0.0
    for i, j in blocks:
        a, b = x[i:j], y[i:j]
        n, m = sum(a) + (j - i) / 4, sum(b) + (j - i) / 4
        g += (sum(XLNX[k] for k in a) + sum(XLNX[k] for k in b) - sum(XLNX2[k + l] for k, l in zip(a, b))
              - n * math.log(n) - m * math.log(m) + (n + m) * math.log(n + m))
    return 2 * g


def distance(one, other, rng: random.Random, deals: int = DEALS, blocks: tuple = BLOCKS) -> int:
    a, b = sorted(([cells(w) for w in words if cells(w)] for words in (one, other)), key=len)
    both, total = a + b, tally(a + b)

    def g(some: list) -> float:
        x = tally(some)
        return misfit(x, [t - k for t, k in zip(total, x)], blocks)

    chance = sum(g(rng.sample(both, len(a))) for _ in range(deals)) / deals
    return round(1000 * (g(a) - chance) * (1 / len(a) + 1 / len(b)))


def label(t: int, w: int, n: int) -> str:
    return OTHER if t >= FAR else OPEN if t > NEAR else ONE if w >= FAR and n >= FAR else MIXED


def held(words, lists: dict, rng: random.Random, deals: int = DEALS) -> dict:
    """The distances of some words to the three lists, and the label. (The list of Greek words is long, so that a
    quarter of the deals makes its distance as exact.)"""
    t, w, n = (distance(words, lists[name], rng, d) for name, d in zip(DECIDE, (deals, deals // 4, deals)))
    return {"words": sum(1 for x in words if cells(x)), "towns": t, "greek_words": w, "greek_names": n,
            "label": label(t, w, n)}


# ----------------------------------------------------------------------------------------------- the tables of Linear B
def table(path: Path) -> list:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t"))


def linear_b() -> dict:
    """The three lists that decide (DECIDE), and the five beside them."""
    rows, towns, of = table(LISTS_TSV), table(TOWNS_TSV), collections.defaultdict(list)
    for r in rows:
        of[r["list"], bool(r["greek_beyond_doubt"])].append(r["word"])
    return {"towns": [r["town"] for r in towns], "words": of["word of the accounts", False],
            "names": of["name, Pylos", True],
            "towns without a doubt or a remark in the table": [r["town"] for r in towns if not r["remark"]],
            "names of Knossos, Greek beyond doubt": of["name, Knossos", True],
            "names of Knossos, the others": of["name, Knossos", False],
            "names of Pylos, the others": of["name, Pylos", False],
            "places on the tablets of Pylos": of["place, Pylos", False]}


# ------------------------------------------------------------------------------------------------- the registered count
def halves(words, lists: dict, rng: random.Random, deals: int) -> dict:
    """The distance to the towns by the consonants and by the vowels alone; together they make the whole."""
    return {name: distance(words, lists["towns"], rng, deals, blocks)
            for name, blocks in (("consonants", BLOCKS[:2]), ("vowels", BLOCKS[2:]))}


def as_near(t: int) -> dict:
    """How many languages lie as near to the towns. Each has ten lists of nouns and ten of other words, as many and as
    long as Linear A's; it counts by the share of its lists that are as near. p = (1 + that number) / (1 + all), by
    nouns or by other words, whichever is larger."""
    rows, kinds = table(LANGUAGES_TSV), ("other_words", "nouns")
    lists = {kind: [list(map(int, r[kind].split())) for r in rows] for kind in kinds}
    near = {kind: sum(sum(d <= t for d in x) / len(x) for x in lists[kind]) for kind in kinds}
    every = [x for kind in kinds for x in lists[kind]]
    return {"languages": len(rows), **{kind: round(near[kind], 1) for kind in kinds},
            "nearest_on_average": round(min(sum(x) / len(x) for x in every)), "nearest_list": min(map(min, every)),
            "p": round((1 + max(near.values())) / (1 + len(rows)), 4)}


def disagree(a: dict, b: dict) -> bool:
    """Whether of two parts one is near to the towns and the other far from them."""
    return min(a["towns"], b["towns"]) <= NEAR and max(a["towns"], b["towns"]) >= FAR


def count(corpus: dict, lists: dict, places: dict, deals: int = DEALS) -> dict:
    """All that the registered run finds. `places`: the marked tokens of R758."""
    rng, words = random.Random(SEED), account_words(corpus)
    mine, clear = usable(words, lists), usable(account_words(corpus, places), lists)
    parts = {"haghia_triada": [w for w, at in mine.items() if HT in at],
             "elsewhere_only": [w for w, at in mine.items() if HT not in at]}
    decides = held(mine, lists, rng, deals)
    tenth = lambda some, k: [w for i, w in enumerate(some) if i % 10 != k]
    fewer = {"words": [distance(tenth(mine, k), lists["towns"], rng, deals // 5) for k in range(10)],
             "towns": [distance(mine, tenth(lists["towns"], k), rng, deals // 5) for k in range(10)]}
    return {"sizes": {"words": len(words), "in_one_of_the_lists": sorted(w for w in words if any(w in lists[n]
                                                                                                 for n in DECIDE)),
                      "usable": len(mine), "lengths": lengths(mine), "at_haghia_triada": len(parts["haghia_triada"])},
            "decides": decides, "as_near_as_this": as_near(decides["towns"]), "halves": halves(mine, lists, rng, deals),
            "without_a_tenth": {k: [min(v), max(v)] for k, v in fewer.items()},
            "parts": {k: held(v, lists, rng, deals) for k, v in parts.items()},
            "clear_readings": held(clear, lists, rng, deals),
            "other_lists": {k: distance(mine, [w for w in v if w not in mine], rng, deals)
                            for k, v in lists.items() if k not in DECIDE}}


def sentence(d: dict) -> str:
    """The sentence that the registration has for this outcome, with its numbers."""
    x, a, b, c = d["decides"], d["parts"]["haghia_triada"], d["parts"]["elsewhere_only"], d["clear_readings"]
    known = json.loads(KNOWN_JSON.read_text(encoding="utf-8"))["languages"]
    false, false_fifth = (round(100 * known["changed"][k]["kept"][OTHER]) for k in (AS_IT_IS, A_FIFTH))
    semitic = [known["by_language"][name][LABELS.index(OTHER)] for name in ("Modern Hebrew", "Standard Arabic")]
    n = lambda some: f"{some:,}"                                                              # 1,234 in prose, not 1234
    out = SENTENCES[x["label"]].format(towns=n(x["towns"]), greek_words=n(x["greek_words"]), false=false,
                                       greek_names=n(x["greek_names"]), semitic=round(50 * sum(semitic)),
                                       false_fifth=false_fifth, nearest=n(d["as_near_as_this"]["nearest_on_average"]))
    if x["label"] == OTHER and d["halves"]["consonants"] <= 200:
        out = out.removesuffix(CANNOT_SAY) + ADDED["vowels"].format(consonants=n(d["halves"]["consonants"]))
    if disagree(a, b):
        out += ADDED["parts"].format(ht_towns=n(a["towns"]), else_towns=n(b["towns"]))
    if c["label"] != x["label"]:
        out += ADDED["clear"].format(c_towns=n(c["towns"]), c_words=n(c["greek_words"]), c_names=n(c["greek_names"]),
                                     c_answer=IN_WORDS[c["label"]])
    return out


def results_lines(d: dict) -> list:
    line = lambda x: (f"{x['words']} words; towns {x['towns']}, Greek words {x['greek_words']}, Greek names "
                      f"{x['greek_names']}: {x['label']}")
    s, n = d["sizes"], d["as_near_as_this"]
    return ["R761 -- ARE THE WORDS OF THE ACCOUNTS BUILT LIKE THE NAMES OF CRETAN TOWNS? (registered)", "",
            f"words {s['words']}, usable {s['usable']} ("
            + ", ".join(f"{n} of {k}" for k, n in s["lengths"].items()) + " signs), at Haghia Triada "
            f"{s['at_haghia_triada']}; left out because they stand in a list: {', '.join(s['in_one_of_the_lists'])}",
            "", f"THE COUNT THAT DECIDES: {line(d['decides'])}", "", "BESIDE IT",
            f"as near to the towns: {n['other_words']} of {n['languages']} languages by words that are no nouns, "
            f"{n['nouns']} by nouns, p = {n['p']} (the nearest on average {n['nearest_on_average']}, the nearest "
            f"single list {n['nearest_list']})",
            f"the distance to the towns by the consonants {d['halves']['consonants']}, by the vowels "
            f"{d['halves']['vowels']}",
            "without a tenth, ten times: " + "; ".join(f"of the {k} {a} to {b}" for k, (a, b) in
                                                       d["without_a_tenth"].items()),
            f"Haghia Triada: {line(d['parts']['haghia_triada'])}",
            f"found only elsewhere: {line(d['parts']['elsewhere_only'])}",
            f"clear readings alone: {line(d['clear_readings'])}",
            *(f"distance to the {k}: {v}" for k, v in d["other_lists"].items()), "", "THE SENTENCE", d["sentence"]]


# ---------------------------------------------------------------------------------------------------- lists of one size
def lengths(words) -> dict:
    """{length: number of words}; six signs or more as six."""
    return dict(sorted(collections.Counter(min(6, w.count("-") + 1) for w in words).items()))


def drawn(words, wanted: dict, rng: random.Random) -> list:
    """Words without repetition, as many of each length as `wanted` has. If the list is shorter, all of it or as many in
    the same proportions; where it has too few words of a length, shorter ones and then any others take their place."""
    total, by = sum(wanted.values()), collections.defaultdict(list)
    n = min(total, len(words))
    share = {k: n * v / total for k, v in wanted.items()}
    need = {k: int(v) for k, v in share.items()}
    for k in sorted(share, key=lambda k: (need[k] - share[k], k))[:n - sum(need.values())]:
        need[k] += 1
    for w in words:
        by[min(6, w.count("-") + 1)].append(w)
    out, short = [], 0
    for k in sorted(need, reverse=True):
        take = min(need[k] + short, len(by[k]))
        short += need[k] - take
        out += rng.sample(by[k], take)
    chosen = set(out)
    return out + (rng.sample([w for w in words if w not in chosen], short) if short else [])


# -------------------------------------------------------------------------------------------- the known cases: Linear B
def shares(found: list) -> dict:
    """How often each label came, and the middle of the three distances."""
    middle = lambda k: sorted(x[k] for x in found)[len(found) // 2]
    return {"cases": len(found), **{k: round(sum(x["label"] == k for x in found) / len(found), 3) for k in LABELS},
            "middle": [middle(k) for k in ("towns", "greek_words", "greek_names")]}


def in_linear_b(lists: dict, rng: random.Random, draws: int = 200) -> dict:
    """Lists of Linear B in the place of Linear A's words: whole, and in samples of Linear A's size."""
    place = {"words of the Greek accounts": lists["words"], "Greek names of Pylos": lists["names"],
             **{k: v for k, v in lists.items() if k.startswith(("names of", "places"))}}
    place["names of Knossos, all"] = (lists["names of Knossos, Greek beyond doubt"]
                                      + lists["names of Knossos, the others"])
    # two groups that specialists judge (almost) all not Greek: Firth 2016, 381-382, table 2
    ends_in_i = lambda w: (sound(w.split("-")[-1]) or (0, 0))[1] == VOWELS["i"]
    place["names of Knossos, those of two signs or in -i"] = [w for w in place["names of Knossos, all"]
                                                              if w.count("-") == 1 or ends_in_i(w)]
    three = {w for name in DECIDE for w in lists[name]}                  # as with Linear A, no word of the three counts
    for k in list(place)[2:]:
        place[k] = [w for w in place[k] if w not in three]
    out = {"whole": {k: held(v, lists, rng) for k, v in place.items()}, "the_choice_of_the_towns": {}}
    table_11 = [r["town"] for r in table(TOWNS_TSV) if "table 11" in r["source"]]
    for name, towns in (("all", lists["towns"]), ("Firth's table 11 alone", table_11),
                        ("without a doubt or a remark", lists["towns without a doubt or a remark in the table"])):
        out["the_choice_of_the_towns"][name] = {
            "towns": len(towns), **{k: distance(towns, place[k], rng) for k in (
                "words of the Greek accounts", "Greek names of Pylos", "names of Knossos, all")}}
    out["samples"] = {k: shares([held(drawn(place[k], LENGTHS, rng), lists, rng, 40) for _ in range(draws)])
                      for k in ("words of the Greek accounts", "names of Knossos, all", "names of Knossos, the others")}
    # the parts exchanged: Greek words stand for the accounts, 77 names or places of Pylos for the towns, and the towns
    # for the two Greek lists
    usual, out["parts_exchanged"] = lengths(filter(cells, lists["towns"])), {}
    for name, some in (("names of Pylos", lists["names"] + lists["names of Pylos, the others"]),
                       ("places on the tablets of Pylos", lists["places on the tablets of Pylos"])):
        found = []
        for _ in range(5 * draws):
            words = drawn(lists["words"], LENGTHS, rng)
            near, far = distance(words, drawn(some, usual, rng), rng, 40), distance(words, lists["towns"], rng, 40)
            found.append({"towns": near, "greek_words": far, "greek_names": far, "label": label(near, far, far)})
        out["parts_exchanged"][name] = shares(found)
    return out


# ------------------------------------------------------------------------------------- the known cases: other languages
def languages(folder: Path) -> dict:
    """{language: its nouns (and numerals) and its other words, in Linear B's spelling by the rules of R748}"""
    for name, want in NORTHEURALEX.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != want:
            raise SystemExit(f"R761: {name} is not the registered file of NorthEuraLex 0.9")
    r748 = _load("r761_r748", "analysis/r748_other_languages_control.py")
    csv.field_size_limit(10 ** 7)

    def read(name: str) -> list:
        with (folder / name).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    kind = {r["ID"]: r["NorthEuralex_Gloss"].split("::")[-1] for r in read("parameters.csv")}
    forms, out = collections.defaultdict(list), {}
    for r in read("forms.csv"):
        for part in " ".join(r["Segments"].split()).split("+"):
            forms[r["Language_ID"]].append((kind[r["Parameter_ID"]].startswith("N"), part.split()))
    for r in read("languages.csv"):
        words = forms[r["ID"]]
        has = {c for _, w in words for segment in w for c in segment}
        uvular = "K" if r748.R_SOUNDS & has and "ʀ" not in has else "R"
        nouns, others = set(), set()
        for noun, w in words:
            signs = r748.spell([x for segment in w for x in r748.sounds(segment, uvular)])
            if len(signs) > 1:
                (nouns if noun else others).add("-".join(signs).lower())
        out[r["ID"]] = {"name": r["Name"], "family": r["Family"], "nouns": sorted(nouns),
                        "others": sorted(others - nouns)}
    return dict(sorted(out.items()))


def two_groups(langs: dict, least: int = 250) -> dict:
    """The languages with enough words, in two groups of families: those on which the lines were drawn, and those that
    were kept for the trial. (The families by size; the first and the fourth of every four for the lines.)"""
    size = collections.Counter(x["family"] for x in langs.values())
    order = sorted(size, key=lambda f: (-size[f], f))
    for_lines = {f for i, f in enumerate(order) if i % 4 in (0, 3)}
    enough = [k for k, x in langs.items() if k != GREEK and min(len(x["nouns"]), len(x["others"])) >= least]
    return {"kept": [k for k in enough if langs[k]["family"] not in for_lines],
            "lines": [k for k in enough if langs[k]["family"] in for_lines]}


def misread(words: list, share: float, rng: random.Random) -> list:
    """Signs that together make up `share` of the text exchange their values, so that each has one wrong value."""
    number = collections.Counter(s for w in words for s in w.split("-")[:-1])
    order, some, got, need = sorted(number), [], 0, share * sum(number.values())
    rng.shuffle(order)
    for s in order:
        if not some or got + number[s] <= 1.25 * need:
            some.append(s)
            got += number[s]
        if got >= need and len(some) > 1:
            break
    value = dict(zip(some, some[1:] + some[:1]))
    return ["-".join(value.get(s, s) for s in w.split("-")) for w in words]


def spoiled(words: list, share: float, rng: random.Random) -> list:
    """Every sign is replaced with the chance `share` by any sign."""
    signs = [c + v for c in ROWS for v in "aeiou"]
    return ["-".join(rng.choice(signs) if rng.random() < share else s for s in w.split("-")) for w in words]


def other_vowels(words: list, rng: random.Random) -> list:
    """The vowels of the signs are dealt anew inside every row of consonants."""
    value = {c + a: c + b for c in ROWS for a, b in zip("aeiou", rng.sample("aeiou", 5))}
    return ["-".join(value.get(s, s) for s in w.split("-")) for w in words]


def mixed(words: list, source: list, share: float, rng: random.Random) -> list:
    """A part of the words is replaced by words of another list."""
    others = drawn(source, LENGTHS, rng)
    n = min(round(share * len(words)), len(others))
    return rng.sample(words, len(words) - n) + rng.sample(others, n)


AS_IT_IS, A_FIFTH = "as it is", "signs of a fifth of the text with one wrong value each"
CHANGES = {                                                                   # name: (what is done, how many draws)
    AS_IT_IS: (lambda words, x, rng: words, 30),
    "signs of a tenth of the text with one wrong value each": (lambda words, x, rng: misread(words, 0.1, rng), 30),
    A_FIFTH: (lambda words, x, rng: misread(words, 0.2, rng), 30),
    "a tenth of the signs replaced at random": (lambda words, x, rng: spoiled(words, 0.1, rng), 10),
    "the vowels dealt anew in every row": (lambda words, x, rng: other_vowels(words, rng), 10),
    "a quarter from the foreign language": (lambda words, x, rng: mixed(words, x["foreign"], 0.25, rng), 10),
    "half from the foreign language": (lambda words, x, rng: mixed(words, x["foreign"], 0.5, rng), 10),
    "three quarters from the foreign language": (lambda words, x, rng: mixed(words, x["foreign"], 0.75, rng), 10),
    "half from a third language": (lambda words, x, rng: mixed(words, x["third"], 0.5, rng), 10)}


def setting(k: str, langs: dict, pool: list, like: dict, rng: random.Random) -> dict:
    """What stands for the three lists in a trial with the language k: 77 of its nouns for the towns, and words and
    nouns of a language of another family, both far from these nouns as the Greek lists are from the towns; and a third
    language."""
    towns = drawn(langs[k]["nouns"], like["towns"], rng)
    strange = [q for q in pool if langs[q]["family"] != langs[k]["family"]]
    while True:
        q = rng.choice(strange)
        words, names = drawn(langs[q]["others"], like["words"], rng), drawn(langs[q]["nouns"], like["names"], rng)
        if min(distance(towns, words, rng, 20), distance(towns, names, rng, 20)) >= FAR:
            break
    third = rng.choice([r for r in strange if langs[r]["family"] != langs[q]["family"]])
    return {"towns": towns, "words": words, "names": names, "foreign": langs[q]["others"],
            "third": langs[third]["others"]}


def as_near_as_greek(langs: dict, groups: dict, lists: dict, like: dict, rng: random.Random, draws: int = 6) -> dict:
    """The same trial with a foreign language whose words and nouns lie as near to the 77 nouns, within 200, as Greek
    words and names lie to the towns of Crete; draws for which none is found do not count."""
    real = [distance(lists["towns"], lists[name], rng) for name in ("words", "names")]
    pool, out = groups["kept"] + groups["lines"], {"greek_from_the_towns": real}
    for g, some in groups.items():
        found, tried = collections.defaultdict(list), 0
        for k in some:
            strange = [q for q in pool if langs[q]["family"] != langs[k]["family"]]
            for _ in range(draws):
                towns, tried = drawn(langs[k]["nouns"], like["towns"], rng), tried + 1
                for q in rng.sample(strange, len(strange)):
                    x = {"towns": towns, "words": drawn(langs[q]["others"], like["words"], rng)}
                    if abs(distance(towns, x["words"], rng, 10) - real[0]) > 200:
                        continue
                    x["names"] = drawn(langs[q]["nouns"], like["names"], rng)
                    if abs(distance(towns, x["names"], rng, 20) - real[1]) <= 200:
                        words = drawn(langs[k]["others"], LENGTHS, rng)
                        for name, share in ((AS_IT_IS, 0), ("a quarter foreign", 0.25), ("half foreign", 0.5)):
                            found[name].append(held(mixed(words, langs[q]["others"], share, rng), x, rng, 24))
                        break
        out[g] = {"draws": tried, **{name: {**shares(v), "towns_up_to_600": round(sum(
            r["towns"] <= NEAR for r in v) / len(v), 3)} for name, v in found.items()}}
    return out


def spread(rates: dict, langs: dict, rng: random.Random, sets: int = 4000) -> dict:
    """The mean of the rates of the languages, with the middle 95 % when languages or whole families are drawn again."""
    by = collections.defaultdict(list)
    for k, r in rates.items():
        by[langs[k]["family"]].append(r)
    values, families = list(rates.values()), list(by.values())
    mean = lambda xs: sum(xs) / len(xs)
    one = sorted(mean(rng.choices(values, k=len(values))) for _ in range(sets))
    two = sorted(mean([r for f in rng.choices(families, k=len(families)) for r in f]) for _ in range(sets))
    ends = lambda xs: [round(xs[int(0.025 * sets)], 2), round(xs[int(0.975 * sets)], 2)]
    return {"languages": len(values), "families": len(families), "found": round(mean(values), 3),
            "each_family_once": round(mean([mean(f) for f in families]), 3), "languages_drawn_again": ends(one),
            "families_drawn_again": ends(two)}


def in_languages(langs: dict, lists: dict, rng: random.Random) -> dict:
    groups = two_groups(langs)
    pool = groups["kept"] + groups["lines"]
    like = {name: lengths(filter(cells, lists[name])) for name in DECIDE}
    trials = {k: [(drawn(langs[k]["others"], LENGTHS, rng), setting(k, langs, pool, like, rng))
                  for _ in range(CHANGES[AS_IT_IS][1])] for k in pool}
    test = lambda words, x: held(words, x, rng, 24)
    few = [n for k in pool if (n := len(langs[k]["others"])) < sum(LENGTHS.values())]
    out = {"families_kept": sorted({langs[k]["family"] for k in groups["kept"]}),
           "with_fewer_words_than_linear_a": {"languages": len(pool), "of_them": len(few), "fewest": min(few)},
           "changed": {}}
    for name, (change, draws) in CHANGES.items():
        found = {k: [test(change(words, x, rng), x) for words, x in trials[k][:draws]] for k in pool}
        rate = {k: sum(r["label"] == ONE for r in found[k]) / draws for k in pool}
        out["changed"][name] = {g: {**shares([r for k in groups[g] for r in found[k]]),
                                    "rate": spread({k: rate[k] for k in groups[g]}, langs, rng)} for g in groups}
        if name == AS_IT_IS:                                                 # the languages, those found least first
            out["by_language"] = {langs[k]["name"]: [round(sum(r["label"] == x for r in found[k]) / draws, 2)
                                                     for x in LABELS] for k in sorted(pool, key=lambda k: rate[k])}
    out["as_near_as_greek"] = as_near_as_greek(langs, groups, lists, like, rng)
    out["parts"] = two_parts(pool, trials, test, rng)
    out["another_kind_and_consonants_up_to_200"] = by_the_vowels(langs, pool, trials, rng)
    out["pairs"] = pairs(langs, groups, like, rng)
    return out


def two_parts(pool: list, trials: dict, test, rng: random.Random) -> dict:
    """One list cut into two parts, as large as Haghia Triada's and as the others', and one with as many words as clear
    readings leave."""
    n, all_ = sum(LENGTHS.values()), []
    for k in pool:
        for words, x in trials[k][:10]:
            some = rng.sample(words, len(words))
            cut, clear = round(len(some) * AT_HT / n), round(len(some) * CLEAR / n)
            all_.append((test(some, x), test(some[:cut], x), test(some[cut:], x), test(some[:clear], x)))
    return {"cases": len(all_), "large_part": shares([x[1] for x in all_]), "small_part": shares([x[2] for x in all_]),
            "the_parts_disagree": sum(disagree(x[1], x[2]) for x in all_),
            "fewer_words_give_another_label": round(sum(x[3]["label"] != x[0]["label"] for x in all_) / len(all_), 3)}


def by_the_vowels(langs: dict, pool: list, trials: dict, rng: random.Random) -> dict:
    """Among lists at 900 or more from the towns: how often are the consonants alone within 200?"""
    own, trial = random.Random(f"{SEED}/related"), [t for k in pool for t in trials[k][:5]]
    kin = {k: [q for q in pool if q != k and langs[q]["family"] == langs[k]["family"]] for k in pool}

    def far_and_near(some, r: random.Random) -> dict:
        near = [distance(words, towns, r, 24, BLOCKS[:2]) <= 200 for words, towns in some
                if distance(words, towns, r, 24) >= FAR]
        return {"at_900_or_more": len(near), "consonants_up_to_200": sum(near)}

    return {"the same language with wrong vowels":
                far_and_near(((other_vowels(words, rng), x["towns"]) for words, x in trial), rng),
            "an unrelated language":
                far_and_near(((drawn(x["foreign"], LENGTHS, rng), x["towns"]) for _, x in trial), rng),
            "a related language":
                far_and_near(((drawn(langs[own.choice(kin[k])]["others"], LENGTHS, own), x["towns"])
                              for k in pool if kin[k] for _, x in trials[k][:15]), own)}


def pairs(langs: dict, groups: dict, like: dict, rng: random.Random) -> dict:
    """The words of every language against 77 nouns of every other language of its group."""
    out = {}
    for g, some in groups.items():
        found = {"same family": [], "other family": []}
        for i in some:
            words = drawn(langs[i]["others"], LENGTHS, rng)
            for j in some:
                if i != j:
                    which = "same family" if langs[i]["family"] == langs[j]["family"] else "other family"
                    found[which].append(distance(words, drawn(langs[j]["nouns"], like["towns"], rng), rng, 20))
        out[g] = {k: {"pairs": len(v), "middle": sorted(v)[len(v) // 2],
                      "up_to_600": round(sum(d <= NEAR for d in v) / len(v), 4),
                      "from_900": round(sum(d >= FAR for d in v) / len(v), 3)} for k, v in found.items()}
    return out


def against_the_towns(langs: dict, lists: dict, rng: random.Random, draws: int = 10) -> tuple:
    """Every language with 150 nouns and 150 other words against the real towns: the distances of ten lists of its other
    words and of ten lists of its nouns, each with as many and as long words as Linear A has. And how many of these
    lists are different ones: if a language has no more words, all ten are the same."""
    out, different = [], 0
    for k, x in langs.items():
        if k != GREEK and min(len(x["nouns"]), len(x["others"])) >= 150:
            out.append((x["name"], x["family"], *([distance(drawn(x[kind], LENGTHS, rng), lists["towns"], rng, 100)
                                                   for _ in range(draws)] for kind in ("others", "nouns"))))
            different += sum(draws if len(x[kind]) > sum(LENGTHS.values()) else 1 for kind in ("others", "nouns"))
    return sorted(out, key=lambda r: min(map(sum, r[2:]))), different


def known_lines(d: dict, rows: list) -> list:
    b, x, every = d["linear_b"], d["languages"], d["against_the_towns"]
    few = x["with_fewer_words_than_linear_a"]
    of = lambda r: ", ".join(f"{k} {r[k]:.2f}" for k in LABELS if r[k]) + f"; middle distances {r['middle']}"
    out = ["R761 -- THE KNOWN CASES (nothing of Linear A but the number and the lengths of its words)", "",
           "1. LINEAR B. Whole lists in the place of Linear A's words: distances to the towns, to Greek words and to",
           "   Greek names (a list against itself is below 0)",
           *(f"   {k} ({v['words']}): {v['towns']}, {v['greek_words']}, {v['greek_names']}: {v['label']}"
             for k, v in b["whole"].items()),
           f"   {b['samples']['names of Knossos, all']['cases']} samples of {sum(LENGTHS.values())} words in Linear "
           "A's lengths",
           *(f"   {k}: {of(v)}" for k, v in b["samples"].items()),
           *(f"   the parts exchanged, {v['cases']} samples, Greek words against 77 {k} and against the towns: "
             f"{of(v)}" for k, v in b["parts_exchanged"].items()),
           "   the choice of the towns: their distances to Greek words, Greek names, the names of Knossos",
           *("   " + f"{k}: " + ", ".join(map(str, v.values())) for k, v in b["the_choice_of_the_towns"].items()), "",
           "2. OTHER LANGUAGES (the kept families, then those on which the lines were drawn)",
           f"   {few['of_them']} of the {few['languages']} languages have fewer words that are no nouns than Linear A "
           f"has words (at least {few['fewest']}); all of these are taken"]
    for name, groups in x["changed"].items():
        out.append(f"   {name}")
        out += [f"      {g}: {of(v)}; ONE_KIND in {v['rate']['found']:.2f} ({v['rate']['languages']} languages of "
                f"{v['rate']['families']} families; languages drawn again {v['rate']['languages_drawn_again']}, "
                f"families {v['rate']['families_drawn_again']}; each family once {v['rate']['each_family_once']:.2f})"
                for g, v in groups.items()]
    p, n = x["parts"], x["as_near_as_greek"]
    for g in ("kept", "lines"):
        out.append(f"   a foreign language as near as Greek is to the towns ({n['greek_from_the_towns']}), {g}, "
                   f"{n[g]['draws']} draws")
        out += [f"      {name} ({n[g][name]['cases']}): {of(n[g][name])}; towns up to 600 in "
                f"{n[g][name]['towns_up_to_600']:.2f}" for name in list(n[g])[1:]]
    return out + [
        "   the languages found in less than half of the cases (ONE_KIND, MIXED, ANOTHER_KIND, UNDECIDED): "
        + "; ".join(f"{name} {r}" for name, r in x["by_language"].items() if r[0] < 0.5),
        f"   one list in two parts, {AT_HT} and {sum(LENGTHS.values()) - AT_HT} words, {p['cases']} cases: large "
        f"{of(p['large_part'])}; small {of(p['small_part'])}",
        f"   one part near and the other far in {p['the_parts_disagree']}; with {CLEAR} words another label in "
        f"{p['fewer_words_give_another_label']:.2f}",
        "   at 900 or more, but the consonants alone within 200: " + "; ".join(
            f"{k} {v['consonants_up_to_200']} of {v['at_900_or_more']}"
            for k, v in x["another_kind_and_consonants_up_to_200"].items()),
        *(f"   {g}, {k}: {v['pairs']} pairs, middle {v['middle']}, up to 600 {v['up_to_600']:.4f}, 900 or more "
          f"{v['from_900']:.2f}"
          for g, of_group in x["pairs"].items() for k, v in of_group.items()), "",
        f"3. {len(rows)} LANGUAGES AGAINST THE REAL TOWNS, ten lists of nouns and ten of other words of each",
        f"   lists at 600 or nearer: {every['up_to_600']} of {every['lists']}, the nearest {every['nearest']}; "
        f"{every['different_lists']} of these lists are different ones, since a language with no more words than "
        "Linear A gives the same list ten times",
        "   the nearest languages, by the mean of their lists of other words and of nouns: " + "; ".join(
            f"{name} ({family}) {round(sum(a) / len(a))}, {round(sum(b_) / len(b_))}"
            for name, family, a, b_ in rows[:10])]


def known_case() -> None:
    lists = linear_b()
    found = {"linear_a_sizes": {"lengths": LENGTHS, "at_haghia_triada": AT_HT, "clear": CLEAR},
             "linear_b": in_linear_b(lists, random.Random(f"{SEED}/linear b"))}
    folder = os.environ.get("LINA_NORTHEURALEX")
    if not folder or not all((Path(folder) / name).is_file() for name in NORTHEURALEX):
        print(json.dumps(found, ensure_ascii=False, indent=1))
        raise SystemExit("R761: parts 2 and 3 need LINA_NORTHEURALEX, the folder with forms.csv, languages.csv and "
                         "parameters.csv of NorthEuraLex 0.9. Nothing was written.")
    langs = languages(Path(folder))
    found["languages"] = in_languages(langs, lists, random.Random(f"{SEED}/languages"))
    rows, different = against_the_towns(langs, lists, random.Random(f"{SEED}/towns"))
    every = [n for r in rows for x in r[2:] for n in x]
    found["against_the_towns"] = {"languages": len(rows), "lists": len(every), "different_lists": different,
                                  "up_to_600": sum(n <= NEAR for n in every), "nearest": min(every)}
    KNOWN_JSON.write_bytes((json.dumps(found, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    head = [f"# How far the words of {len(rows)} languages (NorthEuraLex 0.9, CC BY 4.0, in Linear B's spelling) lie",
            "# from the 79 towns of Crete, by the distance of R761: ten lists of words that are no nouns and ten of",
            "# nouns, each with as many and as long words as Linear A has. Made by r761_words_and_towns.py with the",
            "# argument --known-case.",
            "language\tfamily\tother_words\tnouns"]
    body = ["\t".join((name, family, *(" ".join(map(str, x)) for x in lists_))) for name, family, *lists_ in rows]
    LANGUAGES_TSV.write_bytes(("\n".join(head + body) + "\n").encode("utf-8"))
    text = "\n".join(known_lines(found, rows)) + "\n"
    KNOWN_TXT.write_bytes(text.encode("utf-8"))
    print(text)


# -------------------------------------------------------------------------------------------------------- the self-test
def in_the_form_of_linear_a(words, sites: tuple = (HT, "Khania")) -> dict:
    """Words of Linear B's lists as a corpus like Linear A's: four on a tablet, each with a number."""
    small = lambda s: re.sub(r"(?<=[A-Z])[23]$", lambda m: "₂₃"[int(m[0]) - 2], s.upper())
    out, tokens = {}, ["-".join(map(small, w.split("-"))) for w in words]
    for i in range(0, len(tokens), 4):
        text = [t for w in tokens[i:i + 4] for t in (w, "1", "\n")]
        out[f"T{i // 4}"] = {"support": "Tablet", "site": sites[i // 4 % len(sites)], "transliteratedWords": text,
                             "words": text, "parsedInscription": "".join(text)}
    return out


def recombined(words, rng: random.Random) -> list:
    """Made-up words in Linear A's lengths: the first sign, the inner signs and the last sign are those of any words of
    the list."""
    parts = [w.split("-") for w in words if cells(w)]
    first, inner, last = [p[0] for p in parts], [s for p in parts for s in p[1:-1]], [p[-1] for p in parts]
    return ["-".join([rng.choice(first), *rng.choices(inner, k=k - 2), rng.choice(last)])
            for k, n in LENGTHS.items() for _ in range(n)]


def selftest() -> bool:
    lists, rng, passed = linear_b(), random.Random(f"{SEED}/selftest"), []

    def check(what: str, got, want) -> None:
        passed.append(got == want)
        print(f"as it should be: {what}: {got}" if got == want else f"WRONG: {what}: {got}, not {want}")

    text = ["DI-NA-U", "3", "\n", "KU-RO", "3", "\n", "A-[?]-RA", "KA-PA", "\n", "QA-RA₂-WA", LOST]
    tablet = {"support": "Tablet", "site": HT, "transliteratedWords": text, "words": text,
              "parsedInscription": "".join(text)}
    check("the words of a made-up tablet", sorted(account_words({"X 1": tablet})), ["di-na-u", "ka-pa"])
    check("those of them that count", sorted(usable(account_words({"X 1": tablet}), lists)), ["di-na-u"])
    persons = lists["names of Knossos, Greek beyond doubt"] + lists["names of Knossos, the others"]
    for what, words, want in (("made-up words with the signs of the towns", recombined(lists["towns"], rng), ONE),
                              ("the names of persons at Knossos", persons, MIXED),
                              ("the places on the tablets of Pylos", lists["places on the tablets of Pylos"], OTHER)):
        found = held(usable(account_words(in_the_form_of_linear_a(words)), lists), lists, rng, 200)
        check(f"{what} ({found['words']} words; {found['towns']}, {found['greek_words']}, {found['greek_names']})",
              found["label"], want)
    return all(passed)


# --------------------------------------------------------------------------------------------------- the registered run
def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def pins() -> dict:
    """{file: its hash} as the registration has them."""
    if not REGISTRATION.is_file():
        raise SystemExit("R761: the registration is missing (docs/R761_WORDS_AND_TOWNS_REGISTRATION.md)")
    return dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", REGISTRATION.read_text(encoding="utf-8"), re.M))


def build() -> dict:
    corpus = json.loads(CURRENT.read_text(encoding="utf-8"))
    places, _ = _load("r761_r758", "analysis/r758_clear_readings_alone.py").align(corpus, table(MARKS))
    found = {"round": "r761", "registered": True, "layer_sha256": sha(CURRENT), **count(corpus, linear_b(), places)}
    found["sentence"] = sentence(found)
    return json.loads(json.dumps(found, ensure_ascii=False))


def registered() -> None:
    want = pins()
    changed = [f for f in PINNED if not (ROOT / f).is_file() or sha(ROOT / f) != want.get(f)]
    if changed:
        raise SystemExit(f"R761: not the registered files: {', '.join(changed)}")
    found = build()
    OUT_JSON.write_bytes((json.dumps(found, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(found)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


def main(argv: list) -> None:
    if "--selftest" in argv:
        raise SystemExit(0 if selftest() else "R761: the self-test failed")
    if "--known-case" in argv:
        known_case()
    elif "--registered" in argv:
        registered()
    else:
        raise SystemExit("R761: nothing was counted. This is a registered round: its one run on Linear A needs the "
                         "argument --registered, after docs/R761_WORDS_AND_TOWNS_REGISTRATION.md has been committed. "
                         "--selftest and --known-case do not touch Linear A.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
