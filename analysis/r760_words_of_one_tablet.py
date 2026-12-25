"""
R760 -- DO THE WORDS OF ONE TABLET END ALIKE? (post hoc; the design: docs/R760_WORDS_OF_ONE_TABLET_DESIGN.md)
========================================================================================================

Why. A list of Linear B often holds one kind of word, or words in one case: towns with -de, "to"; smiths; the men of
one trade. So at Knossos and at Pylos two words of one tablet share their last sign more often than chance gives. What
the endings of Linear A mean, nobody knows. But whether they go with the list in which a word stands can be counted
without its sounds and without a meaning.

WHAT IS READ. The current corpus: tablets, bars and lames (short thin tablets), all sides of one tablet together (the
pieces called HT 154 are tablets of their own). A row is a row of the digital text, which is the editors' entry. A word
counts if it is the only word of a row with a number. A row that begins with KU-RO or PO-TO-KU-RO is left out.
- A broken word does not count, nor a word with a lost sign directly beside it; the break is taken from the word, from
  its glyphs and from the line of text. A word with a sign that cannot be read ([?]) does not count either. All of them
  still are words of their row: a row with a whole word and a broken one gives nothing.
- A word has two signs or more, all of them signs of the syllabary. What holds a sign for goods or for a vessel (-VIN,
  -AROM, -VS) or a compound with '+' is left out. So are entries made of signs with a number only (there are four),
  because nobody can say whether they are words or two signs for goods. Else a sign without a known sound counts like
  any other: only the identity of the signs is used. RA and RA₂ are two signs.
- The words of account KU-RO, PO-TO-KU-RO, KI-RO, SA-RA₂ and A-DU do not count, nor KU-RA, which is KU-RO but for a
  vowel and has by far the largest number of ZA 20.
- Words that the editors doubt count. A second count, which does not decide, leaves out what is marked in J. Younger's
  transcription (the table and the placing of R758).
- A word that comes back on a tablet counts once there. A word on several tablets stands on each of them.
- Thirteen tablets are left out (SEEN), because it had been noted or remembered before the run, in print or by somebody
  who worked on this question, that words of theirs end alike or do not.

THE COUNT. Two different words of one tablet are a pair. A pair counts once, on the tablet with the fewest words, and
on a tablet of n words it has 1 / (n - 1) votes, so that long lists do not decide alone. A pair is left out if it may
be one word in two forms: without their last signs the two are the same or, from two signs up, one sign apart. This
rule never looks at the last sign. V is the sum of the votes of the pairs that share the last sign.
Chance: the last signs are dealt anew among the different words of one find place and one length (two, three, or four
signs and more); the rest of every word stays where it is. p is the share of 19,999 deals with a V as high (the true
one counted in); z says by how many standard deviations V lies above the mean of the deals. At Haghia Triada the find
places are the magazine of the Villa, rooms 7 and 9 of the Casa, the Casa del Lebete and the portico; a word that stands
in several of them is dealt in the one that has the most words. Every other site is one place. The first sign and the
last but one are counted in the same way.

THE LABEL, read from the top:
    NOT_FOUND                   p of the last sign is above 0.01
    SINGLE_TABLETS              p is above 0.05 when the count is made without the tablet that adds most
    PLACE_OPEN                  z of the last sign is not at least 2.33 above z of the first and of the last but one
    ENDINGS_GO_WITH_THE_LIST    otherwise

BESIDE IT, without weight but where the design says so: words of three signs and more; clear readings alone; the
count without the three tablets that add most; only pairs with another last sign but one; the signs dealt within one
scribe's hand; Haghia Triada and the other places apart; all tablets, the thirteen with them; the uncorrected text; and
the tablets on which words end alike, with these words.

THE KNOWN CASES (--known-case) are the lists of Linear B: whole archives, and lists cut to the sizes of Linear A's,
their endings made as rare. There a label can be right or wrong. Of Linear A they need the number of words on each
tablet, and no outcome. Their table, reports/r760/linear_b_lists.tsv, is made by analysis/r760_linear_b_lists.py from
a local
copy of linearb.xyz; it is not in the repository, since that site gives no licence. What it gave is in
reports/r760/known_cases.txt.

HOW IT WAS MADE. The rule, this program, the known cases and the sentences were finished on 2026-12-25 as a test to be
registered. Before the registration a trial of the tests started the count on Linear A by accident. Nobody saw a number,
but it could be inferred that the label is not the last one of the list above. So the round is no registered test. The
count was then made with the finished program as it stood, sha256
0d666ec40e9363a8aea6f456ba64a4dc1104a471ab227ea92ae5950416ae1f00;
this file differs from it in what it says of itself, in this paragraph and in the check of the hashes.

Usage: r760_words_of_one_tablet.py                counts and writes the report; half a minute
       r760_words_of_one_tablet.py --selftest      the reader and the label on cases with a known answer; some seconds
       r760_words_of_one_tablet.py --known-case    the known cases once more, with the table; some ten minutes
Standard library only.
"""
from __future__ import annotations

import collections
import csv
import functools
import importlib.util
import itertools
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / "docs" / "R760_WORDS_OF_ONE_TABLET_DESIGN.md"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
UNCORRECTED = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
MARKS = ROOT / "data" / "external" / "zolden" / "underdots.tsv"
FOLDER = ROOT / "reports" / "r760"
LISTS_TSV = FOLDER / "linear_b_lists.tsv"
KNOWN_JSON, KNOWN_TXT = FOLDER / "known_cases.json", FOLDER / "known_cases.txt"
OUT_JSON = FOLDER / "words_of_one_tablet.json"
OUT_RESULTS = ROOT / "analysis" / "r760_words_of_one_tablet_results.txt"

SEED, DEALS, FEWER = 760, 19999, 1999                                    # FEWER: for what cannot change a sentence
LINE, HOLDS, LEAD = 0.01, 0.05, 2.33
ENDINGS, OPEN = "ENDINGS_GO_WITH_THE_LIST", "PLACE_OPEN"
SINGLE, NOT_FOUND = "SINGLE_TABLETS", "NOT_FOUND"
LABELS = (ENDINGS, OPEN, SINGLE, NOT_FOUND)
PLACES = {"last": -1, "first": 0, "last but one": -2}                              # which sign of a word is held
OTHERS = ("first", "last but one")

HT = "Haghia Triada"
TABLETS = ("Tablet", "3-sided bar", "4-sided bar", "Lames (short thin tablet)")
SEEN = ("HT9", "HT13", "HT20", "HT28", "HT31", "HT86", "HT88", "HT89", "HT95", "HT104", "HT117", "HT119", "TY2")
ACCOUNT = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂", "A-DU", "KU-RA"}
TOTAL = re.compile(r"\]?(PO-TO-)?KU-RO\[?")
LOST = "\U0001076b"
NUMBERS = {*map(chr, range(0x10107, 0x10134)), *map(chr, range(0x10740, 0x10756)), "|"}       # whole ones, fractions
NO_TEXT = {"\U00010100", "\U00010101", "\U00010102", "—", LOST, "[", "]", "", "None"}      # dividers, lost signs
SIGN = re.compile(r"[A-Z]+[₂₃]?|\*\d+[a-zA-Z]?")                                              # one sign inside a word
GOODS = set("GRA OLE OLIV VIN CYP FIC FAR AROM CROC HORD VIR MUL HIDE TELA TEL LANA VAS VS GAL BOS OVIS CAP SUS EQU "
            "AES AUR".split())                                            # names of signs that are no syllables

Tablet = collections.namedtuple("Tablet", "name site place hand words")                 # each word a tuple of its signs


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def table(path: Path) -> list:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t"))


# ---------------------------------------------------------------------------------------------- the lists of Linear A
def tablet_of(record: str) -> str:
    """HT9a and HT9b are sides of HT 9; the pieces called HT 154a to n are no sides of one tablet."""
    return record if record.startswith("HT154") else re.sub(r"(?<=\d)[a-drv]$", "", record)


def rows(rec: dict) -> list:
    """The rows of the digital text without dividers, ruled lines and lost signs: lists of (place in the text, token,
    glyphs, whether a lost sign stands directly beside it in the line of text)."""
    out, line, at = [[]], rec["parsedInscription"], 0
    for i, (token, glyphs) in enumerate(zip(rec["transliteratedWords"], rec["words"])):
        if token == "\n":
            out.append([])
        elif token.strip() not in NO_TEXT:
            core, torn = glyphs.replace(LOST, ""), False
            start = line.find(core, at) if core else -1
            if start >= 0:
                at = start + len(core)
                torn = LOST in line[max(0, start - 1):start] + line[at:at + 1]
            out[-1].append((i, token, glyphs, torn))
    return [row for row in out if row]


def is_number(glyphs: str) -> bool:
    signs = set(glyphs) - {LOST}
    return bool(signs) and signs <= NUMBERS


def is_word(token: str) -> bool:
    """Two signs or more that are joined, whole or damaged."""
    return "-" in token and bool(re.search(r"[A-Z*]", token))


def countable(token: str) -> bool:
    """Whether a token is a whole word that counts."""
    signs = token.split("-")
    return (len(signs) > 1 and token not in ACCOUNT and any(s[:1] != "*" for s in signs)
            and all(SIGN.fullmatch(s) and s not in GOODS for s in signs))


def lists(corpus: dict, without: tuple = SEEN, aside: dict | None = None) -> list:
    """The tablets with a word that counts, each with its different words. `aside`: {record: places of tokens in the
    text that are taken for damaged}."""
    found, about = collections.defaultdict(list), {}
    for rid, rec in corpus.items():
        name = tablet_of(rid)
        if rec["support"] not in TABLETS or name in without:
            continue
        for row in rows(rec):
            words = [x for x in row if is_word(x[1]) and not is_number(x[2])]
            if len(words) != 1 or TOTAL.fullmatch(row[0][1]) or not any(is_number(g) for _, _, g, _ in row):
                continue
            i, token, glyphs, torn = words[0]
            if countable(token) and not torn and LOST not in glyphs and i not in (aside or {}).get(rid, ()):
                found[name].append(tuple(token.split("-")))
        _, spots, hands = about.setdefault(name, (rec["site"], set(), set()))
        spots.add(rec.get("findspot") or "")
        hands.add(rec.get("scribe") or "")
    out = []
    for name, words in found.items():
        site, spots, hands = about[name]
        place = " or ".join(sorted(spots - {""})) if site == HT else ""
        out.append(Tablet(name, site, place, next(iter(hands)) if len(hands) == 1 else "",
                          tuple(dict.fromkeys(words))))
    return out


def marked(corpus: dict) -> dict:
    """{record: places of the tokens that the editors doubt}, by the table and the placing of R758."""
    return _load("r758_for_r760", "analysis/r758_clear_readings_alone.py").align(corpus, table(MARKS))[0]


def uncorrected(corpus: dict) -> dict:
    """The records of the corpus with the words of the digital text as it was before its corrections. (That text calls
    the tablets of Zakros stone vessels, so that what a record is comes from the current corpus.)"""
    old = json.loads(UNCORRECTED.read_text(encoding="utf-8"))
    return {k: {**rec, **{f: old[k][f] for f in ("transliteratedWords", "words", "parsedInscription")}}
            for k, rec in corpus.items()}


def sizes(some: list) -> dict:
    n, words = [len(x.words) for x in some], {w for x in some for w in x.words}
    return {"tablets": len(some), "words_on_tablets": sum(n), "different_words": len(words),
            "tablets_with_two_or_more": sum(k > 1 for k in n), "pairs_on_tablets": sum(k * (k - 1) // 2 for k in n)}


# ---------------------------------------------------------------------------------------------------------- the count
def one_sign_apart(a: tuple, b: tuple) -> bool:
    """The same but for one sign that is exchanged, put in or left out."""
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    a, b = sorted((a, b), key=len)
    return len(b) - len(a) == 1 and any(a == b[:i] + b[i + 1:] for i in range(len(b)))


def one_word_twice(a: tuple, b: tuple, q: int) -> bool:
    """Whether two words may be one word in two forms. The sign at the place q, which is held, is not looked at."""
    a, b = (w[:q % len(w)] + w[q % len(w) + 1:] for w in (a, b))
    return a == b or min(len(a), len(b)) > 1 and one_sign_apart(a, b)


class Pairs:
    """The points (the different words of a site), their pairs, and the groups within which the signs are dealt: the
    words of one zone and one length. A word that stands in several zones is dealt in the one with the most words."""

    def __init__(self, some: list, sign: str = "last", least: int = 2, leave_out=one_word_twice, zone="place"):
        q, zones, pairs = PLACES[sign], collections.defaultdict(set), {}
        for x in some:
            words = sorted(w for w in set(x.words) if len(w) >= least)
            for w in words:
                zones[x.site, w].add(getattr(x, zone))
            for a, b in itertools.combinations(words, 2):
                if not leave_out(a, b, q):
                    key = x.site, a, b
                    pairs[key] = min(pairs.get(key, (math.inf, "")), (len(words), x.name))
        points, group = sorted(zones), collections.defaultdict(list)
        size = collections.Counter((site, z) for (site, _), here in zones.items() for z in here)
        for i, (site, w) in enumerate(points):
            largest = max(zones[site, w], key=lambda z: (size[site, z], z))
            group[site, largest, min(len(w), 4)].append(i)
        index = {p: i for i, p in enumerate(points)}
        self.words, self.signs = [w for _, w in points], [w[q] for _, w in points]
        self.groups = list(group.values())
        self.pairs = [(index[site, a], index[site, b], 1 / (n - 1), name)
                      for (site, a, b), (n, name) in sorted(pairs.items())]

    def chances(self) -> list:
        """For every pair the chance that its two words get the same sign when the signs are dealt."""
        of = {i: k for k, g in enumerate(self.groups) for i in g}
        have, known = [collections.Counter(self.signs[i] for i in g) for g in self.groups], {}
        for g, h in {(of[i], of[j]) for i, j, _, _ in self.pairs}:
            n, m = len(self.groups[g]), len(self.groups[h])
            known[g, h] = (sum(c * (c - 1) for c in have[g].values()) / (n * (n - 1)) if g == h else
                           sum(c * have[h][s] for s, c in have[g].items()) / (n * m))
        return [known[of[i], of[j]] for i, j, _, _ in self.pairs]

    def alike(self) -> list:
        return [(i, j, votes, name) for i, j, votes, name in self.pairs if self.signs[i] == self.signs[j]]

    def deals(self, number: int, seed):
        """The signs of the points, dealt anew so many times."""
        rng, out = random.Random(seed), list(self.signs)
        several = [(g, [self.signs[i] for i in g]) for g in self.groups if len(g) > 1]
        for _ in range(number):
            for g, signs in several:
                rng.shuffle(signs)
                for i, s in zip(g, signs):
                    out[i] = s
            yield out


def measure(some: list, sign: str = "last", deals: int = DEALS, seed=SEED, **how) -> dict:
    """The count for the sign at one place of the word. `surplus`: by how many votes a tablet lies above chance."""
    x = Pairs(some, sign, **how)
    chances, use = x.chances(), [pair[:3] for pair in x.pairs]
    votes = lambda signs: sum(v for i, j, v in use if signs[i] == signs[j])
    seen, mean, surplus = votes(x.signs), sum(p * pair[2] for p, pair in zip(chances, x.pairs)), collections.Counter()
    for p, (i, j, v, name) in zip(chances, x.pairs):
        surplus[name] += v * ((x.signs[i] == x.signs[j]) - p)
    above, square = 0, 0.0
    for signs in x.deals(deals, seed):
        v = votes(signs)
        above += v >= seen - 1e-9
        square += (v - mean) ** 2
    spread = math.sqrt(square / deals)
    return {"words": len(x.words), "pairs": len(use), "alike": len(x.alike()), "expected": round(sum(chances), 1),
            "votes": round(seen, 2), "votes_expected": round(mean, 2),
            "z": round((seen - mean) / spread, 2) if spread > 1e-9 else 0.0,
            "p": round((1 + above) / (1 + deals), 5), "surplus": {k: round(v, 3) for k, v in surplus.items()}}


def strongest(result: dict, k: int = 1) -> list:
    """The k tablets that add most."""
    return sorted(result["surplus"], key=lambda name: (-result["surplus"][name], name))[:k]


def without(some: list, names: list) -> list:
    """The lists as if these tablets had not been found."""
    return [x for x in some if x.name not in names]


def label(last: dict, less_one: dict, others: list) -> str:
    """The rule of the head, on the rounded numbers, so that what is printed and the label cannot disagree."""
    if last["p"] > LINE:
        return NOT_FOUND
    if less_one["p"] > HOLDS:
        return SINGLE
    return ENDINGS if round(last["z"] - max(x["z"] for x in others), 2) >= LEAD else OPEN


def judged(some: list, rng: random.Random, deals: int = 199) -> tuple:
    """The label of a sample, and how many times as many pairs are alike as chance gives. What can no longer matter for
    the label is not counted."""
    held = lambda x, sign="last": measure(x, sign, deals, rng.getrandbits(32))
    last = held(some)
    times = last["alike"] / last["expected"] if last["expected"] else 1.0
    if last["p"] > LINE:
        return NOT_FOUND, times
    return label(last, held(without(some, strongest(last))), [held(some, sign) for sign in OTHERS]), times


# ------------------------------------------------------------------------------------------------ the registered count
def decide(some: list, deals: int = DEALS) -> dict:
    found = {sign: measure(some, sign, deals) for sign in PLACES}
    top = strongest(found["last"])
    less_one = measure(without(some, top), "last", deals)
    return {"label": label(found["last"], less_one, [found[sign] for sign in OTHERS]), **found,
            "strongest": "".join(top), "without_the_strongest": less_one}


def also_before(a: tuple, b: tuple, q: int) -> bool:
    return one_word_twice(a, b, q) or a[-2] == b[-2]


def beside(corpus: dict, some: list, last: dict, deals: int, fewer: int) -> dict:
    """The counts without weight. The first two can add a sentence, so that they are made as exactly as the main one."""
    return {"words of three signs and more": measure(some, deals=deals, least=3),
            "clear readings": measure(lists(corpus, aside=marked(corpus)), deals=deals),
            "without the three tablets that add most": measure(without(some, strongest(last, 3)), deals=fewer),
            "pairs with another last sign but one": measure(some, deals=fewer, leave_out=also_before),
            "dealt within one hand": measure([x for x in some if x.hand], deals=fewer, zone="hand"),
            "Haghia Triada": measure([x for x in some if x.site == HT], deals=fewer),
            "the other places": measure([x for x in some if x.site != HT], deals=fewer),
            "all tablets, the thirteen with them": measure(lists(corpus, without=()), deals=fewer),
            "the same tablets in the uncorrected text": measure(lists(uncorrected(corpus)), deals=fewer)}


def carriers(some: list, result: dict, deals: int) -> dict:
    """The tablets on which two words that make a pair end alike, with these words, and how many chance would give."""
    x, words, about = Pairs(some), collections.defaultdict(set), {t.name: t for t in some}
    for i, j, _, name in x.alike():
        words[name] |= {x.words[i], x.words[j]}
    use = [(i, j, name) for i, j, _, name in x.pairs]
    chance = sum(len({name for i, j, name in use if signs[i] == signs[j]}) for signs in x.deals(deals, SEED)) / deals
    found = [{"tablet": name, "place": " ".join(filter(None, (about[name].site, about[name].place))),
              "words": len(about[name].words), "surplus": result["surplus"][name],
              "alike": {s: sorted("-".join(w) for w in some_ if w[-1] == s) for s in sorted({w[-1] for w in some_})}}
             for name, some_ in words.items()]
    return {"tablets": len(found), "expected": round(chance, 1), "of": len({name for _, _, name in use}),
            "found": sorted(found, key=lambda f: (-f["surplus"], f["tablet"]))}


# what will be written for each label; the numbers are filled in by the run
SENTENCES = {
    ENDINGS: "Two words of one tablet of Linear A share their last sign more often than chance gives ({alike} of "
             "{pairs} pairs, {expected} expected; counted afterwards), and this is clearer than for their first "
             "sign and their last but one. It rests on a part of the lists: on {tablets} of {of} tablets two words "
             "end alike, and chance would give {tablets_expected}. So it is at Knossos and Pylos, though not at "
             "Mycenae and Thebes. There it comes above all from lists that hold one kind of word, or words in one "
             "case. What it comes from in Linear A, and what any ending means, stays open.",
    OPEN: "Two words of one tablet of Linear A share their last sign more often than chance gives ({alike} of "
          "{pairs} pairs, {expected} expected; counted afterwards). But it is not clearly more than for their "
          "first sign or their last but one. So the words of a list are alike, and it is not shown that their endings "
          "make them so.",
    SINGLE: "On single tablets of Linear A the words end alike, above all on {strongest}: with it {alike} of {pairs} "
            "pairs of words share the last sign, {expected} expected (p = {p}; counted afterwards), without it "
            "the others do not show it (p = {p_without}).",
    NOT_FOUND: "It is not shown that two words of one tablet of Linear A share their last sign more often than chance "
               "gives ({alike} of {pairs} pairs, {expected} expected, p = {p}; counted afterwards). A likeness "
               "as strong as at Knossos and Pylos would have been found in {knossos} and {pylos} of 100 cases, one in "
               "half of the lists in {half_knossos} and {half_pylos}. This does not speak against endings: the words "
               "of Mycenae and Thebes have them, and their lists do not show it either."}
ADDED = {
    "words of three signs and more": " The words of three signs and more alone do not show it ({alike} of {pairs} "
                                     "pairs, {expected} expected, p = {p}); of shorter words Linear B has too few to "
                                     "try the rule.",
    "clear readings": " Without the words that the editors doubt it is not shown ({alike} of {pairs} pairs, "
                      "{expected} expected, p = {p})."}


def spoken(x: dict) -> dict:
    """The numbers of a count as the text has them."""
    return {"alike": f"{x['alike']:,}", "pairs": f"{x['pairs']:,}", "expected": f"{x['expected']:,}",
            "p": f"{x['p']:.5f}".rstrip("0").rstrip(".")}


def sentence(d: dict) -> str:
    """The sentence that the design has for this outcome, with its numbers."""
    x, t = d["decides"], d["tablets_on_which_words_end_alike"]
    found = {k: round(100 * (1 - v[NOT_FOUND])) for k, v in json.loads(KNOWN_JSON.read_text(encoding="utf-8"))[
        "samples"].items()}
    out = SENTENCES[x["label"]].format(
        **spoken(x["last"]), tablets=t["tablets"], of=t["of"], tablets_expected=t["expected"],
        strongest=re.sub(r"^([A-Z]+)(?=\d)", r"\1 ", x["strongest"]), p_without=spoken(x["without_the_strongest"])["p"],
        knossos=found["Knossos"], pylos=found["Pylos"],
        half_knossos=found["Knossos, half of the lists without likeness"],
        half_pylos=found["Pylos, half of the lists without likeness"])
    if x["label"] == ENDINGS:
        out += "".join(ADDED[k].format(**spoken(d["beside"][k])) for k in ADDED if d["beside"][k]["p"] > HOLDS)
    return out


def count(corpus: dict, deals: int = DEALS, fewer: int = FEWER) -> dict:
    """All that the run finds."""
    some = lists(corpus)
    d = {"sizes": sizes(some), "decides": decide(some, deals)}
    d["beside"] = beside(corpus, some, d["decides"]["last"], deals, fewer)
    d["tablets_on_which_words_end_alike"] = carriers(some, d["decides"]["last"], fewer)
    d["sentence"] = sentence(d)
    return {**d, "decides": without_surplus(d["decides"]), "beside": without_surplus(d["beside"])}


def without_surplus(d: dict) -> dict:
    """What the votes of every single tablet are does not go into the report."""
    return {k: {f: v for f, v in x.items() if f != "surplus"} if isinstance(x, dict) else x for k, x in d.items()}


TOLD = {"last": "last sign", "first": "first sign", "last but one": "last sign but one"}


def line(name: str, x: dict) -> str:
    s = spoken(x)
    return (f"{name}: {s['alike']} of {s['pairs']} pairs alike, {s['expected']} expected; votes {x['votes']} for "
            f"{x['votes_expected']}; z {x['z']}, p {s['p']}")


def results_lines(d: dict) -> list:
    s, x, t = d["sizes"], d["decides"], d["tablets_on_which_words_end_alike"]
    out = ["R760 -- DO THE WORDS OF ONE TABLET END ALIKE? (post hoc)", "",
           f"{s['tablets']} tablets with a word that counts, {s['tablets_with_two_or_more']} with two or more; "
           f"{s['words_on_tablets']} words on tablets, {s['different_words']} different; {s['pairs_on_tablets']} pairs "
           f"of words on tablets", "", "THE COUNT THAT DECIDES", *(line(TOLD[sign], x[sign]) for sign in PLACES),
           line(f"last sign, without {x['strongest']}", x["without_the_strongest"]), f"LABEL: {x['label']}", "",
           "BESIDE IT", *(line(k, v) for k, v in d["beside"].items()), "",
           f"THE TABLETS ON WHICH WORDS END ALIKE: {t['tablets']} of {t['of']}, {t['expected']} expected"]
    out += [f"   {f['tablet']} ({f['place']}), {f['words']} words, {f['surplus']:+} votes: "
            + "; ".join(", ".join(v) for v in f["alike"].values()) for f in t["found"]]
    return out + ["", "THE SENTENCE", d["sentence"]]


# ------------------------------------------------------------------------------------------- the known cases: Linear B
def linear_b() -> tuple:
    """({archive: its lists}, the words that the lexicon calls names of persons), from the table."""
    if not LISTS_TSV.is_file():
        raise SystemExit("R760: the lists of Linear B are not here; analysis/r760_linear_b_lists.py makes them")
    out, persons = collections.defaultdict(list), set()
    for r in table(LISTS_TSV):
        words = [tuple(w.rstrip("p").split("-")) for w in r["words"].split()]
        persons |= {word for word, w in zip(words, r["words"].split()) if w[-1] == "p"}
        out[r["archive"]].append(Tablet(r["tablet"], r["archive"], "", r["hand"], tuple(words)))
    return dict(out), persons


def shape(some: list) -> list:
    """The sizes of Linear A's lists, the longest first: (number of words, site, find place)."""
    return sorted(((len(x.words), x.site, x.place) for x in some), key=lambda t: (-t[0], t[1:]))


def drawn(some: list, wanted: list, rng: random.Random) -> list:
    """For every list of Linear A one of Linear B with at least as many words, or else the longest that is left, cut to
    its length at random. No list serves twice. The signs are dealt within one archive."""
    left, out = sorted(rng.sample(some, len(some)), key=lambda x: -len(x.words)), []
    for n, site, place in wanted[:len(left)]:
        fit = sum(len(x.words) >= n for x in left)
        x = left.pop(rng.randrange(fit) if fit else 0)
        out.append(Tablet(x.name, site, f"{place} {x.site}", x.hand, tuple(rng.sample(x.words, min(n, len(x.words))))))
    return out


def with_new(some: list, new: dict) -> list:
    return [x._replace(words=tuple(new.get(w, w) for w in x.words)) for x in some]


def as_rare(some: list, rng: random.Random, target: float = 0.026) -> list:
    """The endings made as rare as Linear A's: the commonest last sign is split in two at random by words, again and
    again, until two words share one with the chance `target`."""
    words = sorted({w for x in some for w in x.words})
    end, n, k = {w: w[-1] for w in words}, len(words), 0
    while True:
        have = collections.Counter(end.values())
        if sum(c * (c - 1) for c in have.values()) <= target * n * (n - 1):
            return with_new(some, {w: (*w[:-1], s) for w, s in end.items()})
        most, k = min(have, key=lambda s: (-have[s], s)), k + 1
        for w in words:
            if end[w] == most and rng.random() < 0.5:
                end[w] = f"{most.split('/')[0]}/{k}"


def spoiled(some: list, rng: random.Random, rate: float = 0.1) -> list:
    """The last, the first and the last but one sign of a word are each misread with the chance `rate`."""
    pool, new = [w for x in some for w in x.words], {}
    for w in dict.fromkeys(pool):
        signs = list(w)
        for q in PLACES.values():
            if rng.random() < rate:
                signs[q] = rng.choice(pool)[q]
        new[w] = tuple(signs)
    return with_new(some, new)


def dealt_in(some: list, chosen: set, rng: random.Random) -> list:
    """In the chosen lists the last signs are dealt anew among their words, so that these lists have no likeness."""
    words = sorted({w for i in chosen for w in some[i].words})
    ends = [w[-1] for w in words]
    rng.shuffle(ends)
    new = {w: (*w[:-1], s) for w, s in zip(words, ends)}
    return [with_new([x], new)[0] if i in chosen else x for i, x in enumerate(some)]


def half(some: list, rng: random.Random) -> list:
    return dealt_in(some, {i for i in range(len(some)) if rng.random() < 0.5}, rng)


def only_the_strongest(some: list, rng: random.Random, k: int) -> list:
    """All lists without likeness but the k that add most."""
    keep = strongest(measure(some, deals=1), k)
    return dealt_in(some, {i for i, x in enumerate(some) if x.name not in keep}, rng)


def made_up(wanted: list, pool: list, strength: float, rng: random.Random) -> list:
    """Five kinds of words, one kind on a tablet. A kind has three favourite signs for the first, for the last but one
    and for the last place, and a sign is one of them with the chance `strength`, the same at all three places; else it
    comes as often as in `pool`. The second sign is always a new one, so that no two words look like one."""
    common = {q: [w[q] for w in pool] for q in PLACES.values()}
    kinds = [{q: rng.sample(sorted(set(s)), 3) for q, s in common.items()} for _ in range(5)]
    sign = lambda kind, q: rng.choice(kind[q] if rng.random() < strength else common[q])
    out, number = [], itertools.count()
    for i, (n, site, place) in enumerate(wanted):
        kind = rng.choice(kinds)
        out.append(Tablet(f"made up {i}", site, place, "", tuple(
            (sign(kind, 0), f"new {next(number)}", sign(kind, -2), sign(kind, -1)) for _ in range(n))))
    return out


def as_short(some: list, lengths: dict, rng: random.Random) -> list:
    """The words cut at the front until as many of them have two and three signs as in Linear A. The last sign stays."""
    words = sorted({w for x in some for w in x.words})
    rng.shuffle(words)
    words.sort(key=len)
    two, three = (round(len(words) * lengths.get(k, 0) / sum(lengths.values())) for k in (2, 3))
    return with_new(some, {w: w[-(2 if i < two else 3 if i < two + three else len(w)):] for i, w in enumerate(words)})


def of_words(some: list, use) -> list:
    """The lists with those of their words alone that are to be used."""
    return [y for y in (x._replace(words=tuple(filter(use, x.words))) for x in some) if y.words]


MAIN = {"Knossos": "KN", "Pylos": "PY"}
STRONG = ("PY Vn 20", "PY An 1282")                                 # the two lists of Pylos that add most by far


def trials(archives: dict, persons: set, wanted: list, lengths: dict) -> dict:
    """{name of a known case: what draws one sample of it}."""
    def of(some: list, cut=lambda x, rng: x):
        """Lists of the sizes of Linear A's, with endings as rare as there."""
        return lambda rng: as_rare(cut(drawn(some, wanted, rng), rng), rng)

    def changed(draw, change):
        return lambda rng: change(draw(rng), rng)

    out = {name: of(archives[a]) for name, a in MAIN.items()}
    names = {a: of_words(some, persons.__contains__) for a, some in archives.items()}
    for what, change in (("a tenth of the signs misread", spoiled), ("half of the lists without likeness", half),
                         ("likeness in the strongest list only", functools.partial(only_the_strongest, k=1)),
                         ("likeness in the three strongest lists only", functools.partial(only_the_strongest, k=3)),
                         ("likeness in the five strongest lists only", functools.partial(only_the_strongest, k=5))):
        for name in MAIN:
            out[f"{name}, {what}"] = changed(out[name], change)
    for name, a in MAIN.items():
        out[f"{name}, words cut to Linear A's lengths"] = of(archives[a], lambda x, rng: as_short(x, lengths, rng))
        out[f"{name}, names of persons only"] = of(names[a])
        out[f"{name}, sizes of Mycenae and Thebes"] = functools.partial(
            drawn, archives[a], shape(archives["MY"] + archives["TH"]))
    every = [x for some in archives.values() for x in some]
    pool = [w for a in MAIN.values() for x in archives[a] for w in x.words if len(w) > 2]
    out["Pylos without its two strongest lists"] = of([x for x in archives["PY"] if not x.name.startswith(STRONG)])
    out["all four archives"] = of(every)
    out["all four archives, names of persons only"] = of([x for some in names.values() for x in some])
    out["made-up words, alike at all three places"] = lambda rng: made_up(wanted, pool, 0.45, rng)
    return out


def tablet_or_kind(archives: dict) -> dict:
    """Does the likeness belong to the tablet, or to the kind of list? For two different words of an archive: on one
    tablet; else on tablets of one series; else neither: [pairs with the same last sign, pairs, share in per cent]."""
    out = {}
    for name, a in MAIN.items():
        at, series = collections.defaultdict(set), collections.defaultdict(set)
        for x, r in zip(archives[a], [r for r in table(LISTS_TSV) if r["archive"] == a]):
            for w in x.words:
                at[w].add(x.name)
                series[w].add(r["series"])
        have = {k: [0, 0] for k in ("on one tablet", "on two tablets of one series", "neither")}
        for v, w in itertools.combinations(sorted(at), 2):
            k = ("on one tablet" if at[v] & at[w] else
                 "on two tablets of one series" if series[v] & series[w] else "neither")
            have[k][0] += v[-1] == w[-1]
            have[k][1] += 1
        out[name] = {k: [same, n, round(100 * same / n, 1)] for k, (same, n) in have.items()}
    return out


def long_ones(some: list) -> list:
    return of_words(some, lambda w: len(w) > 2)


def found_again(archives: dict, whole: list, clear: list, rng: random.Random, samples: int) -> dict:
    """How often the two counts that can add a sentence find the likeness of Knossos and Pylos at 0.05."""
    out = {}
    for name, a in MAIN.items():
        for what, some, wanted in (("words of three signs and more", long_ones(archives[a]), shape(long_ones(whole))),
                                   ("clear readings", archives[a], shape(clear))):
            draw = lambda: as_rare(drawn(some, wanted, rng), rng)
            found = sum(measure(draw(), deals=199, seed=rng.getrandbits(32))["p"] <= HOLDS for _ in range(samples))
            out[f"{name}, {what}"] = round(found / samples, 3)
    return out


def known_cases(corpus: dict, samples: int = 250) -> dict:
    """Linear B; of Linear A only the sizes of its lists and the lengths of its words."""
    (archives, persons), whole, clear = linear_b(), lists(corpus), lists(corpus, aside=marked(corpus))
    lengths = dict(sorted(collections.Counter(min(len(w), 4) for w in {w for x in whole for w in x.words}).items()))
    d = {"round": "r760", "sizes_of_linear_a": {"lists": sizes(whole), "words_by_length": lengths,
                                                "words of three signs and more": sizes(long_ones(whole)),
                                                "clear readings": sizes(clear)},
         "whole_archives": {}, "number_of_samples": samples, "samples": {}}
    for name, some in (*((name, archives[a]) for name, a in MAIN.items()),
                       ("Mycenae and Thebes", archives["MY"] + archives["TH"])):
        d["whole_archives"][name] = without_surplus(decide(some, 4999))
    d["knossos_dealt_within_one_hand"] = {k: v for k, v in measure(
        [x for x in archives["KN"] if x.hand], deals=4999, zone="hand").items() if k != "surplus"}
    for name, draw in trials(archives, persons, shape(whole), lengths).items():
        rng = random.Random(f"{SEED}/{name}")
        found = [judged(draw(rng), rng) for _ in range(samples)]
        d["samples"][name] = {**{k: round(sum(x == k for x, _ in found) / samples, 3) for k in LABELS},
                              "times_as_many_as_chance": round(sorted(x for _, x in found)[samples // 2], 1)}
        print(f"{name}: {d['samples'][name]}", flush=True)
    d["tablet_or_kind_of_list"] = tablet_or_kind(archives)
    d["found_again_at_0.05"] = found_again(archives, whole, clear, random.Random(f"{SEED}/again"), samples)
    return d


def known_lines(d: dict) -> list:
    n, per_cent = d["number_of_samples"], lambda x: f"{100 * x:.0f}"
    out = ["R760 -- THE KNOWN CASES (Linear B; of Linear A only sizes)", ""]
    out += [f"sizes of Linear A, {k}: {json.dumps(v)}" for k, v in d["sizes_of_linear_a"].items()]
    out += ["", "WHOLE ARCHIVES (4,999 deals)"]
    for name, x in d["whole_archives"].items():
        out += [f"{name}: {x['label']}", *(f"   {line(TOLD[sign], x[sign])}" for sign in PLACES),
                f"   {line('last sign, without ' + x['strongest'], x['without_the_strongest'])}"]
    out += [line("Knossos, dealt within one scribe's hand", d["knossos_dealt_within_one_hand"])]
    out += ["", f"SAMPLES ({n} of each, 199 deals), of the sizes of Linear A's lists and with endings as rare: how",
            "often each label comes, in per cent; in the last column how many times as many pairs are alike as",
            "chance gives (the middle sample)",
            f"{'':54s}" + "".join(f"{k.split('_')[0]:>9s}" for k in LABELS) + "    times"]
    out += [f"{name:54s}" + "".join(f"{per_cent(x[k]):>9s}" for k in LABELS) + f"{x['times_as_many_as_chance']:9.1f}"
            for name, x in d["samples"].items()]
    out += ["", "THE COUNTS THAT CAN ADD A SENTENCE find the likeness again at 0.05, in per cent of the samples"]
    out += [f"   {k}: {per_cent(v)}" for k, v in d["found_again_at_0.05"].items()]
    out += ["", "TABLET OR KIND OF LIST? Pairs of different words that share the last sign, by where the two stand"]
    return out + [f"   {name}, {k}: {share}% of {pairs:,}" for name, x in d["tablet_or_kind_of_list"].items()
                  for k, (_, pairs, share) in x.items()]


# ------------------------------------------------------------------------------------- self-test, hashes, entry point
def selftest() -> bool:
    passed = []

    def check(what: str, got, want) -> None:
        passed.append(got == want)
        print(f"as it should be: {what}: {got}" if got == want else f"WRONG: {what}: {got}, not {want}")

    text = "KA-NU 3 / DI-NA-U TA-RA 2 / KU-RO 5 / PA-DE[ 1 / QA-RA₂-WA 2".replace("/", "\n").split(" ")
    glyphs = [t if t == "\n" else "\U00010107" * int(t) if t.isdigit() else "\U00010600" * (t.count("-") + 1)
              + LOST * ("[" in t) for t in text]
    tablet = {"support": "Tablet", "site": HT, "transliteratedWords": text, "words": glyphs,
              "parsedInscription": "".join(glyphs)}
    check("the words that count on a made-up tablet", [x.words for x in lists({"X1a": tablet})],
          [(("KA", "NU"), ("QA", "RA₂", "WA"))])
    archives, _ = linear_b()
    for what, some, want in (("Knossos", archives["KN"], ENDINGS), ("Pylos", archives["PY"], ENDINGS),
                             ("Mycenae and Thebes", archives["MY"] + archives["TH"], NOT_FOUND)):
        check(f"the lists of {what}", decide(some, 499)["label"], want)
    return all(passed)


def build() -> dict:
    found = count(json.loads(CURRENT.read_text(encoding="utf-8")))
    return json.loads(json.dumps({"round": "r760", "post_hoc": True, **found}, ensure_ascii=False))


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def run() -> None:
    found = build()
    write(OUT_JSON, json.dumps(found, ensure_ascii=False, indent=1) + "\n")
    text = "\n".join(results_lines(found)) + "\n"
    write(OUT_RESULTS, text)
    print(text)


def known_case() -> None:
    d = json.loads(json.dumps(known_cases(json.loads(CURRENT.read_text(encoding="utf-8")))))
    write(KNOWN_JSON, json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    text = "\n".join(known_lines(d)) + "\n"
    write(KNOWN_TXT, text)
    print(text)


def main(argv: list) -> None:
    if argv == ["--selftest"]:
        raise SystemExit(0 if selftest() else "R760: the self-test failed")
    if argv == ["--known-case"]:
        known_case()
    elif not argv:
        run()
    else:
        raise SystemExit("R760: nothing was counted. Without an argument it counts; --selftest, --known-case")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
