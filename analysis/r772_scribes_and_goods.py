"""
R772 (registered: docs/R772_SCRIBES_AND_GOODS_REGISTRATION.md): DID THE SCRIBES OF HAGHIA TRIADA HAVE FIELDS OF THEIR
OWN?
======================================================================================================================

Why. In the palaces of Linear B many scribes wrote about one matter: one about sheep, another about oil or cloth. Nobody
signed a tablet of Linear A, but editors tell the writers apart by their writing; such a writer is called a hand. If two
tablets of one hand name the same goods much more often than chance gives, the scribes kept to a matter; if not, each
wrote about what came. No word has to be read for this.

WHAT IS READ. One unit is a tablet (or bar), all its sides together. Its goods are of eleven kinds: grain, figs, olives,
oil, wine, spices, people, animals, cloth and wool, vessels, hides.
- A sign for goods counts wherever it stands on the tablet, by itself or in a '+', also beside a break, and also if the
  sign that is joined to it cannot be read. Four such signs are syllables as well, NI (figs), QI, MU and AU (sheep,
  cattle, pig): they count only by themselves, in a row with a number or as the heading of such rows. Beside a lost sign
  they count (words that end in -NI are rare before a number); with a bracket, as NI[, they are the rest of a word.
- In a word (signs joined by '-') no sign names a good, but for a drawn vessel and for a sign at the head of the word
  that is no syllable, such as VIR+[?]-*329.
- A side with a list of five entries or more in which every number is a 1, and without a known good, is about people
  (in Linear B 25 of 26 such lists name persons, R759). Each side is read by itself, so that their order is no matter.
- What is broken off is not guessed. A tablet without a known good is left out.

THE HANDS (reports/r772/hands.tsv). Two tablets are of one hand only if both L. Godart (GORILA V, 1985) and P. Militello
(1989, after J. Younger's pages) say so; a tablet to which one of them gives no hand, or two, is left out.

THE COUNT
    W   how often a tablet shares a good with the other tablets of its hand: the mean over the tablets of all hands with
        two or more, each tablet counted once
    C   the mean of W if the hands are dealt anew among the tablets of the same building (villa, Casa del Lebete); it is
        exact, over all possible deals
    E = (W - C) / (1 - C): 0 as dealt, 1 if two tablets of one hand always share a good
    p   the share of 9,999 deals, with the true hands as one more, in which W is as high or higher
three times: with all agreed hands; without hands 9 and 6, of which something was known before; and E for the hands with
four tablets or more by themselves.
THE LABEL
    ONE_MATTER              p < 0.01 and E >= 0.55 in both counts, and E >= 0.55 for the hands with four tablets or more
    ONE_MATTER_OR_ONE_DAY   the same, but the hands with four tablets or more fall short of 0.55
    LESS_THAN_AT_KNOSSOS    p < 0.01 in both counts, and E < 0.55 in one of them or in both
    HANGS_ON_TWO_HANDS      p < 0.01 with all hands, but not without hands 9 and 6
    NO_MORE_THAN_CHANCE     p >= 0.01 and E < 0.10 in both counts
    OPEN                    everything else
The lines hold for the numbers as they are, not as they are printed.

BESIDE IT, without weight and without a label: the hands of Militello, of GORILA V and of B. Montecchi (2019), each by
themselves; dealt among all tablets; dealt inside the rooms (Montecchi's); without people; tablets with one good only;
one good drawn from each tablet; each hand left out in turn; Khania; Zakros; the two buildings apart. After all this the
table of hands and goods.

THE KNOWN CASES (--known-case) are samples of Linear B, as many tablets a hand as here, and made-up offices: the true
hands and buildings of Haghia Triada with the goods of its tablets WITHOUT a hand. They need two local copies that are
not in the repository: LINA_R772_DAMOS, the folder with the search results of DAMOS (Oslo; hands, places, signs for
goods), and LINA_LINEARB_JS, the file LinearBInscriptions.js of linearb.xyz.

THE BAN. Before the registered run nobody counts, lists or looks at which goods stand on the tablets of which hand. The
program reads a text of a tablet with a hand only with --registered.

Usage: r772_scribes_and_goods.py --registered            checks the hashes of the registration, counts, writes the
                                                         report; only once
       r772_scribes_and_goods.py --selftest              the reader, the count, the labels and the sentences on cases
                                                         with a known answer
       r772_scribes_and_goods.py --known-case [part ..]  all parts (some minutes) or those named
Standard library only. Without one of the three it counts nothing and says so.
"""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import os
import random
import re
import statistics
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRATION = ROOT / "docs" / "R772_SCRIBES_AND_GOODS_REGISTRATION.md"
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
FOLDER = ROOT / "reports" / "r772"
HANDS_TSV, KNOWN_JSON = FOLDER / "hands.tsv", FOLDER / "known_cases.json"
OUT_JSON = FOLDER / "scribes_and_goods.json"
OUT_RESULTS = ROOT / "analysis" / "r772_scribes_and_goods_results.txt"
HT = "Haghia Triada"
SEED, DEALS = 772, 9999
HIGH, NOUGHT, LINE = 0.55, 0.10, 0.01                                              # the lines for E, E and p
LABELS = ONE_MATTER, ONE_DAY, LESS, TWO_HANDS, NO_MORE, OPEN = (
    "ONE_MATTER", "ONE_MATTER_OR_ONE_DAY", "LESS_THAN_AT_KNOSSOS", "HANGS_ON_TWO_HANDS", "NO_MORE_THAN_CHANCE", "OPEN")
KNOWN_BEFORE = ("9/9", "6/6")                                                      # hands of Militello / of GORILA V
FOUR = 4                                                                           # "hands with four tablets or more"

# what the registration holds by its hash
PINNED = ("analysis/r772_scribes_and_goods.py", "reports/r772/hands.tsv", "reports/r772/known_cases.json",
          "data/corpus_2026_12_25/linear_a_2026_12_25.json", "tests/test_r772_scribes_and_goods.py")

# What will be written; the numbers come from the run and from known_cases.json. First the long sentence, at most 200
# words, for the report and docs/REEVALUATION_2026_09.md: its beginning and its end are the same for every label.
BEGINNING = ("Editors tell the writers of unsigned tablets apart by their writing and call each a hand. Here two "
             "tablets of Haghia Triada are of one hand only if both L. Godart (GORILA V) and P. Militello (1989) say "
             "so. Such tablets share a known good (or people) in {W} of 100 cases, and in {C} if the hands are dealt "
             "anew among the tablets of each building ({tablets} tablets; E = {E}, where 0 is chance and 1 always; "
             "dealing gives as much in {p} of 10,000 trials). On tablets of three lines or more it is {kn_W} and "
             "{kn_C} at Knossos, {py_W} and {py_C} at Pylos.")
SENTENCES = {
    ONE_MATTER: " So most of these tablets were written by scribes who kept to one matter; the hands with four "
                "tablets or more show it too (E = {E_four}). Without people it is {W_plain} and {C_plain}. Reading the "
                "tablets had led to another view:",
    ONE_DAY: " So the scribes mostly kept to one matter, at least for some tablets; whether that was their field or "
             "one day's work stays open, since the hands with four tablets or more show it less (E = {E_four}). "
             "Without people it is {W_plain} and {C_plain}.",
    LESS: " That is more than chance, but less clear than at Knossos. Editors who told hands apart by the goods could "
          "cause it, or scribes who wrote only lists of people or only lists of goods. Without people it is {W_plain} "
          "and {C_plain}.",
    TWO_HANDS: " That is more than chance, but only with two hands, 9 and 6, of which something was known. Without "
               "them it is {W_two} and {C_two}, and dealing gives as much in {p_two} of 10,000 trials; under 100 was "
               "needed. Perhaps too few tablets are left.",
    NO_MORE: " So a hand tells next to nothing of the goods. Fields as clear as at Knossos these scribes did not have; "
             "weaker ones are not excluded. That agrees with a judgement from reading:",
    OPEN: " So neither chance nor a field weaker than at Knossos is excluded. Such a result comes in {open_none} of "
          "100 made-up offices in which everybody writes about everything, and in {open_half} of 100 in which each "
          "scribe keeps to one matter in half of the tablets."}
END = (" B. Montecchi holds that the scribes were no specialised professionals and seem to have dealt with different "
       "products (2019, 81 and 92). Of training and profession the count says nothing. Half of the tablets have no "
       "hand, and hands are judgements of editors who knew the contents.")
# The short one, for PAPER.md, at most 40 words
TWO_TABLETS = ("Two tablets in one handwriting (Godart and Militello agreeing) share known goods (or people) in {W} of "
               "100 cases at Haghia Triada, by chance in {C}")
SHORT_SENTENCES = {
    ONE_MATTER: TWO_TABLETS + " (Knossos: {kn_W} and {kn_C}): most were written by scribes who kept to one matter.",
    ONE_DAY: TWO_TABLETS + " (Knossos: {kn_W} and {kn_C}). That may be a field or one day's work.",
    LESS: TWO_TABLETS + " (Knossos: {kn_W} and {kn_C}, Pylos: {py_W} and {py_C}). Perhaps editors went by the "
                        "goods.",
    TWO_HANDS: TWO_TABLETS + ", but without two hands, 9 and 6 ({W_two} and {C_two}), chance is not excluded.",
    NO_MORE: "Two tablets in one handwriting (Godart and Militello agreeing) share known goods (or people) no more "
             "often than chance allows at Haghia Triada: in {W} of 100 cases, by chance in {C} (Knossos, with clear "
             "fields: {kn_W} and {kn_C}).",
    OPEN: "Whether the scribes of Haghia Triada had fields of their own cannot be told: two tablets in one handwriting "
          "(Godart and Militello agreeing) share known goods (or people) in {W} of 100 cases, by chance in {C}."}


# ----------------------------------------------------------------------------------- the goods on a tablet of Linear A
SUPPORTS = ("Tablet", "3-sided bar", "4-sided bar", "Lames (short thin tablet)")
LOST, RULE, ROW = "\U0001076b", "\N{EM DASH}", "\n"
NUMBERS = {*range(0x10107, 0x10134), *range(0x10740, 0x10756)}          # the glyphs of whole numbers and of fractions
NOTHING = {"", "None", "|", "?", "[", "]", "\N{ALMOST EQUAL TO}", "\U00010100", "\U00010101", "\U00010102",
           "\U0001076d", "\U0001076e"}                                  # dividers and the like
SYLLABLES = ("NI", "QI", "MU", "AU")                                    # signs for goods that are syllables as well
TOTALS = ("KU-RO", "PO-TO-KU-RO")
LEAST = 5                                                               # entries of a list of ones
KINDS = {name: re.compile(pattern) for name, pattern in {
    "grain": r"GRA|FAR|HORD", "figs": r"NI|FI[CG]", "olives": r"\*?OLIV", "oil": r"OLE",
    "wine": r"VIN[ab]?|\*131[BC]?", "spices": r"CYP|AROM|CROC", "people": r"VIR|MUL",
    "animals": r"\*2[1-3][FM]|(?:OVIS|CAP|BOS|SUS)[mf]?", "cloth": r"TELA?|LANA|\*559",
    "vessels": r"VS|VAS|\*\d+VAS", "hides": r"HIDE"}.items()}
ANIMAL = re.compile("[\U0001060F-\U00010616\U00010644\U000106BD\U000106BE]")             # drawn without a mark of sex
VESSEL = re.compile("[\U000106A0-\U000106B2\U00010727-\U00010736\U000106C4]")                  # GORILA's drawn vessels


def good(token: str, glyphs: str) -> str | None:
    """The kind of goods that a sign names, or None"""
    sign = re.sub(r"[\[\]]", "", token)
    head, *rest = sign.split("-")
    if VESSEL.search(glyphs) or "VS" in rest:
        return "vessels"
    if sign in SYLLABLES and sign != token:                                 # beside a break: perhaps the rest of a word
        return None
    named = next((kind for part in head.split("+") for kind, pattern in KINDS.items() if pattern.fullmatch(part)), None)
    if rest:                                                                # in a word NI and the animals are syllables
        return None if named in ("figs", "animals") else named
    return named or ("animals" if ANIMAL.search(glyphs) else None)


def is_number(token: str, glyphs: str) -> bool:
    signs = set(glyphs) - {LOST}
    return token == "double mina" or bool(signs) and all(ord(c) in NUMBERS for c in signs)


def rows(side: dict) -> list:
    """The rows of one side as [(token, glyphs)], without dividers and lost signs; None stands for a ruled line."""
    out = [[]]
    for token, glyphs in zip(side["transliteratedWords"], side["words"]):
        if token == ROW:
            out.append([])
        elif token == RULE:
            out += [None, []]
        elif token.strip() not in NOTHING and set(token) != {LOST}:
            out[-1].append((token, glyphs))
    return [row for row in out if row is None or row]


def goods_of_side(side: dict) -> set:
    found, heading, broken, ones, a_list_of_ones = set(), None, False, [], False
    for row in [*rows(side), None]:
        first = re.sub(r"[\[\]]", "", row[0][0]) if row else None
        numbers = [token for token, glyphs in row or [] if is_number(token, glyphs)]
        if row is None or first in TOTALS or first == "KI-RO" and not numbers:                      # here a list ends
            a_list_of_ones |= len(ones) >= LEAST and all(ones)
            ones, heading = [], None
        if row is None:
            continue
        named = [(kind, token.split("+")[0] in SYLLABLES) for token, glyphs in row if (kind := good(token, glyphs))]
        found |= {kind for kind, syllable in named if numbers or not syllable}
        if not numbers:                                     # a heading; if it breaks off, it holds for one number alone
            heading, broken = named[0][0] if named else None, row[-1][0].endswith("[") or row[-1][1].endswith(LOST)
        else:
            if heading and not named and (not broken or len(numbers) == len(row)):
                found.add(heading)
            if broken or named and named[0][0] != heading:
                heading = None
            if first not in TOTALS:
                ones.append(numbers == ["1"])
    return found or ({"people"} if a_list_of_ones else set())


def tablet_of(record: str) -> str:
    """HT9a and HT9b are sides of HT 9; the pieces called HT 154a to n are no sides of one tablet."""
    return record if record.startswith("HT154") else re.sub(r"(?<=\d)[a-d]$", "", record)


def sides_of(corpus: dict, wanted) -> dict:
    """{tablet: its sides} of the tablets and bars that wanted(tablet) lets pass; of the others no text is touched"""
    out = collections.defaultdict(list)
    for record, side in corpus.items():
        if side["support"] in SUPPORTS and wanted(tablet_of(record)):
            out[tablet_of(record)].append(side)
    return dict(out)


def goods_of(sides: list) -> frozenset:
    return frozenset().union(*map(goods_of_side, sides))


# ------------------------------------------------------------------------------------------------------------ the hands
def table(path: Path) -> list:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t"))


def hands_of(rows_: list, who: str, site: str = HT) -> dict:
    """{tablet: its hand} by one of the lists, without the marks of doubt; a tablet of two hands is left out"""
    return {r["tablet"]: r[who].rstrip("?") for r in rows_ if r["site"] == site and r[who] != "-" and "+" not in r[who]}


def agreed(rows_: list) -> dict:
    """{tablet: 'hand of Militello/hand of GORILA V'} of the tablets to which both give a hand"""
    ours, theirs = hands_of(rows_, "militello"), hands_of(rows_, "gorila5")
    return {t: f"{ours[t]}/{theirs[t]}" for t in ours if t in theirs}


def large(hands: dict) -> set:
    """The hands with four tablets or more"""
    return {h for h, n in collections.Counter(hands.values()).items() if n >= FOUR}


# ------------------------------------------------------------------------------------------------------------ the count
def share(a: frozenset, b: frozenset) -> float:
    return float(not a.isdisjoint(b))


def drawn(a: frozenset, b: frozenset) -> float:
    """How often a good drawn from the one and a good drawn from the other are the same"""
    return len(a & b) / (len(a) * len(b))


def places_of(places: list) -> dict:
    """{place: the numbers of its tablets}"""
    at = collections.defaultdict(list)
    for i, place in enumerate(places):
        at[place].append(i)
    return at


def by_deals(alike: list, places: list, pairs: list) -> float:
    """C: the mean of W over all deals. Two tablets of one hand become any two of the places in which they lie."""
    at, both = places_of(places), lambda i, j: tuple(sorted((places[i], places[j])))
    mean = {}
    for a, b in {both(i, j) for i, j, _ in pairs}:
        some = [alike[i][j] for i in at[a] for j in at[b] if i != j]
        mean[a, b] = sum(some) / len(some)
    return sum(weight * mean[both(i, j)] for i, j, weight in pairs)


def count(tablets: list, places: list, rng: random.Random, deals: int = DEALS, how=share, quick: bool = False) -> dict:
    """W, C, E (to nine decimals, so that a value on a line is on it for the computer too) and p. tablets: [(hand,
    goods)]; places: one for each. `quick`: the dealing stops as soon as p cannot fall below its line any more."""
    of = collections.defaultdict(list)
    for i, (hand, _) in enumerate(tablets):
        of[hand].append(i)
    some = [ii for ii in of.values() if len(ii) > 1]
    out = {"tablets": len(tablets), "hands": len(of), "hands_of_two": len(some)}
    if not some:
        return {**out, "W": 0.0, "C": 0.0, "E": 0.0, "p": 1.0}
    alike = [[how(a, b) for _, b in tablets] for _, a in tablets]
    counted = sum(map(len, some))
    pairs = [(i, j, 2 / (counted * (len(ii) - 1))) for ii in some for n, i in enumerate(ii) for j in ii[:n]]
    w = lambda now: sum(weight * alike[now[i]][now[j]] for i, j, weight in pairs)
    seen, chance, at = w(range(len(tablets))), by_deals(alike, places, pairs), places_of(places)
    now, as_high, lot = list(range(len(tablets))), 1, lambda _: rng.random()
    for _ in range(deals):
        for ii in at.values():
            for i, x in zip(ii, sorted(ii, key=lot)):
                now[i] = x
        as_high += w(now) >= seen - 1e-9
        if quick and as_high >= LINE * (deals + 1):
            break
    e = (seen - chance) / (1 - chance) if chance < 1 - 1e-12 else 0.0
    return {**out, "W": round(seen, 9), "C": round(chance, 9), "E": round(e, 9), "p": as_high / (deals + 1)}


def label(first: dict, second: dict, four: float) -> str:
    """first: all agreed hands; second: without hands 9 and 6; four: E of the hands with four tablets or more"""
    sure, still_sure = first["p"] < LINE, second["p"] < LINE
    if sure and still_sure:
        return LESS if min(first["E"], second["E"]) < HIGH else ONE_MATTER if four >= HIGH else ONE_DAY
    if sure:
        return TWO_HANDS
    return NO_MORE if not still_sure and max(first["E"], second["E"]) < NOUGHT else OPEN


def judged(tablets: list, places: list, left_out, big, rng: random.Random, deals: int = DEALS,
           quick: bool = False) -> dict:
    """The three counts and the label"""
    def of(keep) -> tuple:
        ii = [i for i, (hand, _) in enumerate(tablets) if keep(hand)]
        return [tablets[i] for i in ii], [places[i] for i in ii]

    first = count(tablets, places, rng, deals, quick=quick)
    second = count(*of(lambda hand: hand not in left_out), rng, deals, quick=quick)
    four = count(*of(lambda hand: hand in big), rng, 0 if quick else deals)
    return {"all": first, "without_two": second, "four_or_more": four, "label": label(first, second, four["E"])}


# ------------------------------------------------------------------------------------------------ the registered count
LISTS = ("militello", "gorila5", "montecchi", "corpus")
BAN = "R772: nobody reads goods beside the hands of Linear A but in the one registered run; nothing was counted."


def with_goods(corpus: dict, rows_: list, registered: bool = False) -> dict:
    """{tablet: its goods} of the tablets with a hand in one of the lists and with a known good. The real corpus, which
    is told by its size, is refused but in the registered run."""
    if len(corpus) > 1000 and not registered:
        raise SystemExit(BAN)
    listed = {r["tablet"] for r in rows_}
    return {t: g for t, sides in sides_of(corpus, listed.__contains__).items() if (g := goods_of(sides))}


def count_all(corpus: dict, rows_: list, registered: bool = False, deals: int = DEALS) -> dict:
    """All that the registered run finds"""
    goods, rng = with_goods(corpus, rows_, registered), random.Random(SEED)
    building, room = ({r["tablet"]: r[key].rstrip("?") for r in rows_} for key in ("building", "room"))
    ours = {t: h for t, h in agreed(rows_).items() if t in goods}
    decides = judged([(h, goods[t]) for t, h in ours.items()], [building[t] for t in ours], KNOWN_BEFORE,
                     large(agreed(rows_)), rng, deals)

    def run(hands: dict, place=building.get, named: dict = goods, how=share) -> dict:
        some = [t for t in hands if named.get(t)]
        return count([(hands[t], named[t]) for t in some], [place(t) for t in some], rng, deals, how)

    beside = {"the hands of Militello": run(hands_of(rows_, "militello")),
              "the hands of GORILA V": run(hands_of(rows_, "gorila5")),
              "the hands of Montecchi": run(hands_of(rows_, "montecchi")),
              "dealt among all tablets": run(ours, lambda t: "all"),
              "dealt inside the rooms": run(ours, room.get),
              "without people": run(ours, named={t: g - {"people"} for t, g in goods.items()}),
              "tablets with one good only": run(ours, named={t: g for t, g in goods.items() if len(g) == 1}),
              "one good drawn from each tablet": run(ours, how=drawn),
              "the villa alone": run({t: h for t, h in ours.items() if building[t] == "villa"}),
              "the Casa del Lebete alone": run({t: h for t, h in ours.items() if building[t] == "casa"}),
              "Khania": run(hands_of(rows_, "gorila5", "Khania")), "Zakros": run(hands_of(rows_, "gorila5", "Zakros"))}
    left = {h: run({t: x for t, x in ours.items() if x != h})
            for h, n in collections.Counter(ours.values()).items() if n > 1}
    order = sorted(left, key=lambda h: (left[h]["E"], h))
    return {"decides": decides, "beside_it": beside,
            "each_hand_left_out": {"lowest": {"without": order[0], **left[order[0]]},
                                   "highest": {"without": order[-1], **left[order[-1]]}} if order else {},
            "hands_and_goods": hands_and_goods(ours, goods, building),
            "other_tablets": {t: {"building": building[t], "hands": [r[k] for k in LISTS], "goods": sorted(goods[t])}
                              for r in rows_ if (t := r["tablet"]) in goods and t not in ours}}


def hands_and_goods(hands: dict, goods: dict, building: dict) -> dict:
    """{hand: its tablets with their goods, and how many of its pairs share one}, the largest hands first"""
    out = {}
    for h, _ in sorted(collections.Counter(hands.values()).items(), key=lambda x: (-x[1], by_number(x[0]))):
        some = [t for t in hands if hands[t] == h]
        pairs = [share(goods[a], goods[b]) for n, a in enumerate(some) for b in some[:n]]
        out[h] = {"pairs": len(pairs), "that_share": int(sum(pairs)),
                  "tablets": {t: [building[t], *sorted(goods[t])] for t in some}}
    return out


# ----------------------------------------------------------------------------------------------- what will be written
def shown(e: float) -> str:
    """E with two decimals, or with as many as it needs to stand on its own side of its lines"""
    for n in range(2, 10):
        text = f"{e:.{n}f}"
        if all((float(text) >= line) == (e >= line) for line in (NOUGHT, HIGH)):
            break
    return (text if float(text) else text.lstrip("-")).replace("-", "\N{MINUS SIGN}")


def of_100(x: float) -> str:
    return f"{100 * x:.0f}"


def case(known: dict, part: str, name: str) -> dict:
    return next(r for r in known[part]["rows"] if r["case"] == name)


def quoted(known: dict) -> dict:
    """What the sentences take from the known cases"""
    long = {site: case(known, "long_tablets", f"{site}, {LONG}") for site in ("Knossos", "Pylos")}
    often = lambda name: "{:.0f}".format(case(known, "offices", name)["labels"][OPEN])
    return {"kn_W": of_100(long["Knossos"]["W"]), "kn_C": of_100(long["Knossos"]["C"]),
            "py_W": of_100(long["Pylos"]["W"]), "py_C": of_100(long["Pylos"]["C"]),
            "open_none": often("everybody writes about everything"), "open_half": often("in half")}


def numbers(d: dict, known: dict) -> dict:
    """All numbers for the sentences. W and C are always those of all agreed hands."""
    x, plain = d["decides"], d["beside_it"]["without people"]
    first, second = x["all"], x["without_two"]
    trials = lambda p: f"{round(p * (DEALS + 1)):,}"
    return {**quoted(known), "tablets": first["tablets"], "W": of_100(first["W"]), "C": of_100(first["C"]),
            "E": shown(first["E"]), "p": trials(first["p"]), "E_four": shown(x["four_or_more"]["E"]),
            "W_two": of_100(second["W"]), "C_two": of_100(second["C"]), "p_two": trials(second["p"]),
            "W_plain": of_100(plain["W"]), "C_plain": of_100(plain["C"])}


def sentence(d: dict, known: dict) -> str:
    """The long sentence that the registration has for this outcome, with its numbers"""
    which = d["decides"]["label"]
    return (BEGINNING + SENTENCES[which] + END).format(**numbers(d, known))


def in_the_paper(d: dict, known: dict) -> str:
    """The short one"""
    return SHORT_SENTENCES[d["decides"]["label"]].format(**numbers(d, known))


# --------------------------------------------------------------------------------- the known cases: tablets of Linear B
SITES = {"KN": "Knossos", "PY": "Pylos", "TH": "Thebes"}
LONG = "tablets of three lines or more"
KINDS_OF_B = {name: re.compile(pattern) for name, pattern in {                   # only what Linear A's signs name too
    "grain": r"GRA|HORD|FAR", "figs": r"NI|FIC", "olives": r"OLIV", "oil": r"OLE", "wine": r"VIN",
    "spices": r"CYP|AROM|CROC|PYC|KO", "people": r"VIR|MUL", "animals": r"OVIS|CAP|BOS|SUS",
    "cloth": r"TELA|LANA|TUN|\*(?:146|158|16[14-8]|172)", "vessels": r"\*2\d\d[ab]?VAS|\*155VAS",
    "hides": r"\*15[234]|WI"}.items()}
FOODS_AND_PEOPLE = {"grain", "figs", "olives", "oil", "wine", "spices", "people"}        # what most of our tablets name
NO_HANDS = ("-", "", "124", "Ci", "Cii", "Ciii", "Civ")                            # groups of tablets that are no hands
ROOMS = {"KN": ("I3: NEP", "C"), "PY": ("Room 7", "Room 8", "Chasm"),             # the places in which many hands met
         "TH": ("Odos Pelopidou", "Odos Oidipodos")}
# the hands were halved by a coin before anything was looked at; the lines were drawn on halves A
HALF_A = {"KN": "101 102 102b 103 104 105 106 107 108 109 112 114 115 116 121 124-D 124-E 124-I 124-M 124-S 124-X "
                "124-ζ 135 140 141 201 208 209 211 216 217 219 221 222 226 228 232".split(),
          "PY": "3 6 9 19 20 23 24 27 28 29 30 34 41 42 43 45 46".split()}
# Of the 76 tablets to which the corpus gives a hand 62 name a known good: one total, counted when the design was made,
# with no hand and no good beside it. Every sample loses as large a share.
KEPT = 62 / 76
SAMPLES, QUICK_DEALS = 500, 499


def bare(sign: str) -> str:
    """A sign of Linear B without the marks of its editors, and only the first of joined ones"""
    plain = "".join(c for c in unicodedata.normalize("NFD", sign) if not unicodedata.combining(c))
    return re.split(r"[+:;]", re.sub(r"[\[\]?•⟦⟧<>\s]", "", plain))[0]


def good_of_b(sign: str) -> str | None:
    return next((kind for kind, pattern in KINDS_OF_B.items() if pattern.fullmatch(bare(sign))), None)


def place_of_b(site: str, area: str) -> str:
    """Rooms at Pylos, areas at Knossos, streets at Thebes"""
    if site == "PY":
        found = set(re.findall(r"Room (\d+)", area))
        return "Chasm" if area.startswith("PY, Chasm") else f"Room {found.pop()}" if len(
            found) == 1 and "Chasm" not in area else "-"
    return area.split(",", 1)[1].strip() if "," in area else "-"


def linear_b(folder: Path, site: str, ones: bool = False) -> dict:
    """{hand: its tablets with a known good}, from the search results of DAMOS; the '?' behind a hand is dropped.
    `ones`: a tablet with five entries or more, all of them a 1, and no known good is about people, as in Linear A."""
    found = {}
    for path in sorted(folder.glob(f"{site}_*.json")):
        for hit in json.loads(path.read_text(encoding="utf-8"))["hits"]:
            x = found.setdefault(hit["itemid"], {"hand": re.sub(r"\?+$", "", hit["writers"] or "-"), "goods": set(),
                                                 "place": place_of_b(site, hit["findarea"] or "-"), "lines": set(),
                                                 "name": hit["itemheading"], "numbers": []})
            sign = hit["wordtype"].startswith("logogram")
            if sign or hit["wordtype"] == "number":
                x["lines"].add(hit["lineid"])
                x["goods"] |= {good_of_b(hit["wordcontent"])} - {None} if sign else set()
                x["numbers"] += [] if sign else [bare(hit["wordcontent"])]
    out = collections.defaultdict(list)
    for x in found.values():
        if ones and not x["goods"] and len(x["numbers"]) >= LEAST and set(x["numbers"]) == {"1"}:
            x["goods"] = {"people"}
        if x["goods"] and x["hand"] not in NO_HANDS:
            out[x["hand"]].append({**x, "goods": frozenset(x["goods"]), "lines": len(x["lines"])})
    return dict(out)


def second_source(path: Path) -> dict:
    """The same for Knossos from the digital text of linearb.xyz, which gives hands for Knossos only"""
    text = re.search(r"new Map\(\s*(\[.*\])\s*\)", path.read_text(encoding="utf-8"), re.S)[1]
    out = collections.defaultdict(list)
    for name, x in json.loads(re.sub(r",(\s*[\]}])", r"\1", text)):
        hand, signs = (x.get("scribe") or "").replace("Scribe ", ""), map(str.strip, x["transliteratedWords"])
        goods = {good_of_b(s) for s in signs if re.match(r"[A-Z*]", s) and "-" not in s and s[:4] != "CAPS"} - {None}
        if x["site"] == "Knossos" and hand not in NO_HANDS and goods:
            out[hand].append({"goods": frozenset(goods), "place": "-", "lines": 0, "name": name})
    return dict(out)


def only(hands: dict, keep=lambda tablet: True, kinds: set | None = None) -> dict:
    """The hands with the tablets that pass, and with these kinds of goods alone"""
    some = {h: [{**t, "goods": t["goods"] & kinds if kinds else t["goods"]} for t in ts if keep(t)]
            for h, ts in hands.items()}
    return {h: left for h, ts in some.items() if (left := [t for t in ts if t["goods"]])}


def drawn_like_ours(hands: dict, sizes: list, rng: random.Random) -> tuple:
    """A sample of the shape of the agreed tablets: for each of our hands one of Linear B with as many tablets, so many
    of its tablets by lot, and of these the share that would name a known good. The first hand stands for hand 9, the
    first of three tablets for hand 6. (tablets, places, left out, large)"""
    free, tablets, places = list(hands), [], []
    for n, size in enumerate(sizes):
        fit = [h for h in free if len(hands[h]) >= size]
        if fit:
            hand = rng.choice(fit)
            free.remove(hand)
            some = [t for t in rng.sample(hands[hand], size) if rng.random() < KEPT]
            tablets += [(n, t["goods"]) for t in some]
            places += [t["place"] for t in some]
    return tablets, places, (0, sizes.index(3)), {n for n, size in enumerate(sizes) if size >= FOUR}


# ------------------------------------------------------------------------------------ the known cases: made-up offices
class Pool:
    """The goods of the tablets of Haghia Triada WITHOUT a hand in any of the lists"""

    def __init__(self, goods: list):
        self.goods, often = goods, collections.Counter(kind for g in goods for kind in sorted(g))
        self.kinds, self.often = sorted(often), [often[k] for k in sorted(often)]
        self.with_kind = {k: [g for g in goods if k in g] for k in often}
        self.no_people = [g for g in goods if "people" not in g]

    def matter(self, rng: random.Random) -> str:
        return rng.choices(self.kinds, self.often)[0]


def without_a_hand(corpus: dict, rows_: list) -> list:
    """The goods of those tablets; the others are left out before a text is touched."""
    listed = {r["tablet"] for r in rows_} | {tablet_of(k) for k, side in corpus.items() if side["scribe"]}
    ours = {tablet_of(k) for k, side in corpus.items() if side["site"] == HT} - listed
    return [g for sides in sides_of(corpus, ours.__contains__).values() if (g := goods_of(sides))]


def by_number(tablet: str) -> tuple:
    return int(re.search(r"\d+", tablet)[0]), tablet


def fields(pool: Pool, truth: dict, rng: random.Random, tablets_: float = 1.0, scribes: float = 1.0,
           who: tuple | None = None) -> dict:
    """{tablet: goods}: this share of the scribes (of those named by `who`) has a matter of their own, on this share of
    their tablets; all the others name what any tablet names"""
    own = {h: pool.matter(rng) if (who is None or h in who) and rng.random() < scribes else None
           for h in sorted(set(truth.values()))}
    return {t: rng.choice(pool.with_kind[own[h]] if own[h] and rng.random() < tablets_ else pool.goods)
            for t, h in truth.items()}


def batches(pool: Pool, truth: dict, rng: random.Random, size: int) -> dict:
    """Nobody has a matter, but each scribe writes `size` tablets in a row about one, then about another"""
    done, now, out = collections.Counter(), {}, {}
    for t in sorted(truth, key=by_number):
        h = truth[t]
        now[h] = now[h] if done[h] % size else pool.matter(rng)
        done[h] += 1
        out[t] = rng.choice(pool.with_kind[now[h]])
    return out


def documents(pool: Pool, truth: dict, rng: random.Random) -> dict:
    """A third of the scribes write only lists of people, the others only lists of goods, about any of them"""
    people = {h: rng.random() < 1 / 3 for h in sorted(set(truth.values()))}
    return {t: frozenset({"people"}) if people[h] else rng.choice(pool.no_people) for t, h in truth.items()}


OFFICES = {                                                             # name: (whose hands are the true ones, office)
    "everybody writes about everything": ("militello", lambda *x: fields(*x, tablets_=0)),
    "a matter of their own in a third of the tablets": ("militello", lambda *x: fields(*x, tablets_=1 / 3)),
    "in half": ("militello", lambda *x: fields(*x, tablets_=1 / 2)),
    "in two thirds": ("militello", lambda *x: fields(*x, tablets_=2 / 3)),
    "in four fifths": ("militello", lambda *x: fields(*x, tablets_=4 / 5)),
    "in all tablets": ("militello", fields),
    "in all, if GORILA V has the true hands": ("gorila5", fields),
    "in all, if Montecchi has the true hands": ("montecchi", fields),
    "a third of the scribes in all, the others in none": ("militello", lambda *x: fields(*x, scribes=1 / 3)),
    "half of the scribes in all, the others in none": ("militello", lambda *x: fields(*x, scribes=1 / 2)),
    "hands 9 and 6 in all, the others in none": ("militello", lambda *x: fields(*x, who=("9", "6"))),
    "nobody, but two tablets in a row about one matter": ("militello", lambda *x: batches(*x, size=2)),
    "three tablets in a row": ("militello", lambda *x: batches(*x, size=3)),
    "four tablets in a row": ("militello", lambda *x: batches(*x, size=4)),
    "only lists of people or only lists of goods": ("militello", documents)}


# -------------------------------------------------------------------------------------- the known cases: what they give
def rates(name: str, draw, samples: int = SAMPLES) -> dict:
    """What `samples` draws give: the means of W and C, E (5, 50 and 95 of 100) and the labels of 100"""
    rng, found = random.Random(f"r772 {name}"), []
    for _ in range(samples):
        tablets, places, left_out, big = draw(rng)
        found.append(judged(tablets, places, left_out, big, rng, QUICK_DEALS, quick=True))
    mean = lambda key, places_=4: round(statistics.mean(x["all"][key] for x in found), places_)

    def middle(which: str) -> list:
        e = sorted(x[which]["E"] for x in found)
        return [round(e[int(q * (samples - 1))], 2) for q in (0.05, 0.5, 0.95)]

    return {"case": name, "samples": samples, "tablets": mean("tablets", 1), "hands": mean("hands_of_two", 1),
            "W": mean("W"), "C": mean("C"), "E": middle("all"), "E_four": middle("four_or_more"),
            "labels": {k: round(100 * sum(x["label"] == k for x in found) / samples, 1) for k in LABELS}}


def sizes_of_ours(rows_: list) -> list:
    """The agreed tablets by hand: 10, 7, 4, 4, 4, 3, 3, 3, nine times 2, 1"""
    return sorted(collections.Counter(agreed(rows_).values()).values(), reverse=True)


def of_an_office(name: str, rows_: list, pool: Pool):
    """draw(rng) for a made-up office: the agreed tablets with their true hands and buildings, and made-up goods"""
    who, office = OFFICES[name]
    truth, ours, building = hands_of(rows_, who), agreed(rows_), {r["tablet"]: r["building"] for r in rows_}

    def draw(rng: random.Random) -> tuple:
        goods = office(pool, truth, rng)
        some = [t for t in ours if rng.random() < KEPT]
        return ([(ours[t], goods.get(t) or rng.choice(pool.goods)) for t in some], [building[t] for t in some],
                KNOWN_BEFORE, large(ours))
    return draw


def of_linear_b(hands: dict, sizes: list, rooms: tuple | None):
    """draw(rng) for samples of Linear B, dealt among all or, with `rooms`, inside the places where many hands met"""
    some = only(hands, lambda t: t["place"] in rooms) if rooms else hands

    def draw(rng: random.Random) -> tuple:
        while True:
            tablets, places, left_out, big = drawn_like_ours(some, sizes, rng)
            if len({hand for hand, _ in tablets}) > 3:
                return tablets, places if rooms else ["all"] * len(places), left_out, big
    return draw


def half(hands: dict, site: str, which: str) -> dict:
    return {h: ts for h, ts in hands.items() if (h in HALF_A[site]) == (which == "A")}


def cases_of_b(b: dict, second: dict) -> dict:
    """{part: {case: (hands, rooms or None)}}"""
    parts = {part: {} for part in PARTS[1:]}
    for site, name in SITES.items():
        some = {"all hands": b[site], **({f"half {x}": half(b[site], site, x) for x in "AB"} if site in HALF_A else {})}
        for which, hands in some.items():
            for rooms, dealt in ((None, "among all"), (ROOMS[site], "inside a room")):
                parts[name.lower()][f"{name}, {which}, dealt {dealt}"] = hands, rooms
                if site in HALF_A:
                    parts[f"foods_at_{name.lower()}"][f"{name}, foods and people alone, {which}, dealt {dealt}"] = only(
                        hands, kinds=FOODS_AND_PEOPLE), rooms
        if site in HALF_A:
            parts["long_tablets"][f"{name}, {LONG}"] = only(b[site], lambda t: t["lines"] >= 3), None
            parts["other_readings"][f"{name}, lists of ones are about people too"] = b[f"{site} ones"], None
    parts["other_readings"]["Knossos, after linearb.xyz"] = second, None
    return parts


PARTS = ("offices", "knossos", "pylos", "thebes", "long_tablets", "foods_at_knossos", "foods_at_pylos",
         "other_readings")


def local(name: str) -> Path | None:
    path = Path(os.environ.get(name) or "nothing")
    return path if path.exists() else None


def as_json(parts: dict) -> str:
    """The file of the known cases, one row to a line"""
    one, out = lambda x: json.dumps(x, ensure_ascii=False), []
    for part in ("archives", *PARTS):
        if part in parts:
            some = [f"{one(k)}: {one(v)}" for k, v in parts[part].items() if k != "rows"]
            if rows_ := parts[part].get("rows"):
                some.append('"rows": [\n   ' + ",\n   ".join(map(one, rows_)) + "]")
            out.append(f'"{part}": {{' + ",\n  ".join(some) + "}")
    return "{\n " + ",\n ".join(out) + "\n}\n"


def known_case(asked: list) -> None:
    rows_, wanted = table(HANDS_TSV), asked or list(PARTS)
    found = json.loads(KNOWN_JSON.read_text(encoding="utf-8")) if KNOWN_JSON.is_file() else {}
    folder, file = local("LINA_R772_DAMOS"), local("LINA_LINEARB_JS")
    if wanted != ["offices"]:
        need = {"LINA_R772_DAMOS (the folder with the search results of DAMOS)": folder,
                "LINA_LINEARB_JS (LinearBInscriptions.js of linearb.xyz)": file}
        if missing := [what for what, path in need.items() if path is None]:
            raise SystemExit(f"R772: missing: {'; '.join(missing)}. Nothing was made. Only the part offices needs "
                             "neither.")
    if "offices" in wanted:
        pool = Pool(without_a_hand(json.loads(CORPUS.read_text(encoding="utf-8")), rows_))
        found["offices"] = {"tablets_without_a_hand": len(pool.goods), "kinds": dict(zip(pool.kinds, pool.often)),
                            "rows": [rates(name, of_an_office(name, rows_, pool)) for name in OFFICES]}
        print("made: offices", flush=True)
    if wanted != ["offices"]:
        b = {**{site: linear_b(folder, site) for site in SITES},
             **{f"{site} ones": linear_b(folder, site, ones=True) for site in HALF_A}}
        tablets = {name: [t for ts in hands.values() for t in ts] for name, hands in b.items()}
        found["archives"] = {name: {"tablets": len(tablets[name]), "hands": len(b[name]), "three_lines": sum(
            t["lines"] >= 3 for t in tablets[name])} for name in b}
        for part, cases in cases_of_b(b, second_source(file)).items():
            if part in wanted:
                found[part] = {"rows": [rates(name, of_linear_b(hands, sizes_of_ours(rows_), rooms))
                                        for name, (hands, rooms) in cases.items()]}
                print(f"made: {part}", flush=True)
    KNOWN_JSON.write_bytes(as_json(found).encode("utf-8"))
    if left := [part for part in PARTS if part not in found]:
        print("still to be made:", ", ".join(left))


# ------------------------------------------------------------------------------------------ the report and the table
def results_lines(d: dict, known: dict) -> list:
    x, left = d["decides"], d["each_hand_left_out"]
    line = lambda name, m: (f"   {name}: W {of_100(m['W'])}, C {of_100(m['C'])}, E {shown(m['E'])}, p {m['p']:.4f} "
                            f"({m['tablets']} tablets, {m['hands_of_two']} hands of two or more)")
    out = ["R772 -- DID THE SCRIBES OF HAGHIA TRIADA HAVE FIELDS OF THEIR OWN? (registered)", "",
           "W: of 100 cases, how often a tablet shares a known good (or people) with another of its hand. C: the same",
           "if the hands are dealt anew among the tablets of each building. E = (W - C) / (1 - C). p: 9,999 deals. Two",
           "tablets are of one hand only if both Godart (GORILA V) and Militello (1989) say so.", "",
           f"THE COUNT THAT DECIDES: {x['label']}", line("all agreed hands", x["all"]),
           line("without hands 9 and 6", x["without_two"]),
           line("the hands with four tablets or more", x["four_or_more"]), "",
           "HOW OFTEN THIS LABEL COMES, of 100: made-up offices of our size, then samples of Linear B"]
    out += [f"   {r['case']}: {r['labels'][x['label']]:.0f}" for part in PARTS[:5] for r in known[part]["rows"]]
    out += ["", "BESIDE IT, without weight and without a label", *(line(k, m) for k, m in d["beside_it"].items())]
    out += [line(f"each hand left out in turn, the {k} E: without {m['without']}", m) for k, m in left.items()]
    out += ["", "THE SENTENCE", d["sentence"], "", "IN THE PAPER", d["in_the_paper"], "",
            "THE HANDS AND THEIR GOODS (hand of Militello / of GORILA V; pairs of its tablets that share a good)"]
    for h, v in d["hands_and_goods"].items():
        out.append(f"   {h}: {v['that_share']} of {v['pairs']}")
        out += [f"      {t} ({place}): {', '.join(some)}" for t, (place, *some) in v["tablets"].items()]
    out += ["", "THE OTHER TABLETS with a hand in one of the lists (Militello, GORILA V, Montecchi, the corpus)"]
    return out + [f"   {t} ({v['building']}; {', '.join(v['hands'])}): {', '.join(v['goods'])}"
                  for t, v in d["other_tablets"].items()]


def table_lines(known: dict) -> list:
    """The table of the registration: every known case with its labels, of 100"""
    sign = lambda x: f"{x + 0.0:.2f}".replace("-", "\N{MINUS SIGN}")                                     # -0.0 is 0.00
    e = lambda some: "{1} ({0} to {2})".format(*map(sign, some))
    out = [f"| of 100 | tablets | W | C | E (5 to 95 of 100) | {' | '.join(LABELS)} |",
           "|---|---:|---:|---:|---:|" + "---:|" * len(LABELS)]
    for title, parts in (("made-up offices", PARTS[:1]), ("samples of Linear B", PARTS[1:5]),
                         ("Linear B, other readings", PARTS[5:])):
        out.append(f"| **{title}** |" + " |" * (4 + len(LABELS)))
        for r in (r for part in parts for r in known[part]["rows"]):
            cells = [r["case"], f"{r['tablets']:.0f}", of_100(r["W"]), of_100(r["C"]), e(r["E"]),
                     *(f"{v:.0f}" for v in r["labels"].values())]
            out.append(f"| {' | '.join(cells)} |")
    return out


# ------------------------------------------------------------------------------------------------------ the self-test
def made_up(text: str, support: str = "Tablet", site: str = HT, scribe: str = "") -> dict:
    """A record in the form of the corpus from rows parted by '/'; '~' is a lost sign, '=' a ruled line. A number gets
    the glyph of a number, every other token itself."""
    tokens, glyphs = [], []
    for n, row in enumerate(text.split("/")):
        for t in ([ROW] if n else []) + row.split():
            tokens.append({"~": LOST, "=": RULE}.get(t, t))
            glyphs.append("\U00010107" if t.isdigit() else tokens[-1])
    return {"support": support, "site": site, "scribe": scribe, "transliteratedWords": tokens, "words": glyphs}


def made_up_corpus(rows_: list, goods_for) -> dict:
    """{tablet: its record} for every tablet of the table of hands, with rows that name goods_for(tablet, its row)"""
    sign = {"grain": "GRA", "figs": "NI", "olives": "OLIV", "oil": "OLE", "wine": "VIN", "spices": "CYP",
            "people": "VIR+KA", "animals": "*21F", "cloth": "TELA", "vessels": "*412-VS", "hides": "HIDE"}
    text = lambda r: " / ".join(f"KA-PA {sign[kind]} 2" for kind in goods_for(r["tablet"], r))
    return {r["tablet"]: made_up(text(r), site=r["site"]) for r in rows_}


def selftest(say=print) -> bool:
    """Made-up tablets, and the true table of hands with made-up goods; no file of Linear A's texts is opened."""
    passed, known, rows_ = [], json.loads(KNOWN_JSON.read_text(encoding="utf-8")), table(HANDS_TSV)

    def check(what: str, got, want) -> None:
        passed.append(got == want)
        say(f"as it should be: {what}: {got}" if got == want else f"WRONG: {what}: {got}, not {want}")

    sides = [made_up("KA-PA GRA 5 / *21F[ 3 / NI 2 / MI-NI 4 / VIN[ ~"), made_up(" / ".join(["DA-ME 1"] * LEAST))]
    check("the goods of a made-up tablet", sorted(goods_of(sides)), ["animals", "figs", "grain", "people", "wine"])
    check("the same with its sides the other way round", goods_of(sides[::-1]) == goods_of(sides), True)
    named = lambda *kinds: [frozenset({k}) for k in kinds]
    small = count(list(zip("aabbb", named("oil", "oil", "wine", "wine", "figs"))), ["villa"] * 5, random.Random(1), 99)
    check("W, C and E of five tablets", (small["W"], small["C"], small["E"]), (0.6, 0.2, 0.5))
    kinds, order = sorted(KINDS), sorted({(r["militello"], r["gorila5"]) for r in rows_})
    own = lambda tablet, r: [kinds[order.index((r["militello"], r["gorila5"])) % len(kinds)]]
    lot = random.Random(SEED)
    for what, goods_for, want in (("every scribe has a matter", own, ONE_MATTER),
                                  ("everybody writes about everything", lambda *_: [lot.choice(kinds[:5])], NO_MORE)):
        d = count_all(made_up_corpus(rows_, goods_for), rows_, deals=999)
        check(f"a made-up office in which {what}", d["decides"]["label"], want)
        check("   its sentences without a gap", re.findall(r"[{}]", sentence(d, known) + in_the_paper(d, known)), [])
    return all(passed)


# ------------------------------------------------------------------------------------------------- the registered run
def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def pins() -> dict:
    """{file: its hash} as the registration has them"""
    if not REGISTRATION.is_file():
        raise SystemExit(f"R772: the registration is missing (docs/{REGISTRATION.name}); nothing was counted.")
    return dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", REGISTRATION.read_text(encoding="utf-8"), re.M))


def build() -> dict:
    known = json.loads(KNOWN_JSON.read_text(encoding="utf-8"))
    found = {"round": "r772", "registered": True, "corpus_sha256": sha(CORPUS),
             **count_all(json.loads(CORPUS.read_text(encoding="utf-8")), table(HANDS_TSV), registered=True)}
    return json.loads(json.dumps({**found, "sentence": sentence(found, known),
                                  "in_the_paper": in_the_paper(found, known)}, ensure_ascii=False))


def registered() -> None:
    if OUT_JSON.exists():
        raise SystemExit(f"R772: the one run has been made (reports/r772/{OUT_JSON.name}); nothing was counted.")
    want = pins()
    changed = [f for f in PINNED if not (ROOT / f).is_file() or sha(ROOT / f) != want.get(f)]
    if changed:
        raise SystemExit(f"R772: not the registered files: {', '.join(changed)}; nothing was counted.")
    if not selftest(say=lambda line: None):
        raise SystemExit("R772: the self-test failed; nothing was counted.")
    found, known = build(), json.loads(KNOWN_JSON.read_text(encoding="utf-8"))
    text = "\n".join(results_lines(found, known)) + "\n"
    OUT_JSON.write_bytes((json.dumps(found, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


def main(argv: list) -> None:
    if argv == ["--selftest"]:
        raise SystemExit(0 if selftest() else "R772: the self-test failed")
    if argv[:1] == ["--known-case"] and set(argv[1:]) <= set(PARTS):
        known_case(argv[1:])
    elif argv == ["--registered"]:
        registered()
    else:
        raise SystemExit("R772: nothing was counted. This is a registered round: its one run on Linear A needs the "
                         "argument --registered, after docs/R772_SCRIBES_AND_GOODS_REGISTRATION.md has been published. "
                         f"--selftest and --known-case [{' '.join(PARTS)}] read no text of a tablet with a hand.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
