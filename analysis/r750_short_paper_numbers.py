"""
R750 -- THE NUMBERS OF THE SHORT PAPER (PAPER.md): WHAT HOLDS TODAY, WITH ITS SOURCES (post hoc)
================================================================================================

Why. The long paper (PAPER_admin_system.md, June 2026) carries its corrections beside its text. On 2026-12-22 the user
decided that a new, short one should say only what holds today. This script makes every number in it, on the current
corpus where the source round can be run on it, else from the committed report of the round, and writes the sentences
that carry the numbers, and some of those without a number that rest on a finding. tests/test_r750_short_paper.py
holds the paper to them both ways: each of these sentences stands in the paper, and each count in figures in the
paper's text stands in one of them.

Corrected on 2026-12-24 (R757), after a review of the whole project. (1) Everything reads the corpus through
prepared(): the layer writes a break beside a word into it ('KU-RO['), and the counts asked for the exact word, so that
nine sides with a word of account and two totals were missed; fractions with an odd label were lost, and words with a
lost sign counted as undamaged. (2) Signs.known() knows the vessels by their glyph and goods in the second place of a
compound. (3) A heading has to be whole and holds no longer than its list (counted()). (4) The chance level beside
KU-RO's totals was made of the hits themselves; now the totals are exchanged among the lists. (5) The words are dealt
anew among the tablets of one place. (6) The formula is counted without two doubtful parts. (7) What the words in the
accounts have to do with names in Linear B, and how they end, comes from R757's report. And new counts stand behind new
sentences: the lists that are whole, totals on the other side of a tablet, KI beside the entries of HT 118, the order of
the goods, lists of ones, people followed by food, the vowel signs at the beginning of words. After two more readings
of the corrected paper on the same night: (8) sheep and pigs without a mark of sex, and wool, are known by their glyph;
(9) a sign that is not understood is told from no sign, and the roundels stand apart from the nodules; (10) the word and
the sign for goods are compared in the text between two numbers too, which does not hang on the editors' rows; (11)
KU-RO's totals are counted once more by one plain rule (plain_totals()). And after a third reading: (12) one rule says
what is damaged. A word beside a break had been left out as broken, a number or a sign for goods beside a break had been
kept, because the layer writes the bracket into words and syllables only; so 54% of everything seemed to be followed,
where it is 47% if both are left out and 47% if both are kept. Now both are left out (prepared() with `breaks`).

What is computed here (each part a function; the corpus is the current layer).
1. corpus(): how much there is, how much of it occurs once, how much comes from Haghia Triada, and how much is left out
   because it stands beside a break or holds a lost sign (by the digital text's field `words` too; the count of R747
   goes by the transliteration alone).
2. totals(): R527's testable KU-RO sections. R527 tries three sums (the entries since the last total, those of one kind
   of goods, the earlier totals) and keeps what fits best. Here the plain sum of the entries since the last total
   counts, and beside it how often a total fits another list (exchanged()). Then which lists are whole, by R753's rule.
   In the report only: R527's own chance level, which is made of the hits; how many lists have a lost sign beside one of
   their numbers; R547's count (KU-RO too large, on a damaged tablet) and the sections without a broken edge among their
   entries, which R527 does not take for damage. plain_totals() counts by one plain rule instead of R527's.
3. examples(): what the paper says of single tablets (HT 8, 9, 13, 30, 34, 88, 104, 110, 116, 118, 122, 123+124, 127,
   ZA 15 and the wall HT Zd 157+156), from their rows, and at the head of how many tablets KA-PA stands.
4. order(): whether the word stands before the sign for goods, in the rows of the tablets that have both. The rule is
   plain: a word is two or more signs joined, one of them at least a syllable that is read, and no matter which
   syllables (NI is figs only by itself, *21 is sheep only by itself and the syllable QI in a word); a sign for goods
   stands by itself or begins a '+' compound. (R478 takes a word that holds the syllable NI for the sign of figs,
   MI-DA-NI for instance, and leaves out some words by a list; by its rule R747 counted 82 of 86.) The same in the text
   between two numbers (between_numbers()), and for the tablets from elsewhere without PH(?) 31, whose find place is not
   known, and PH 10, on which it is not known where the reading begins.
5. counted_rows(): in how many rows of the tablets with a number a known sign says what is counted, in the row or in the
   heading over it; and in how many of the others a sign stands before the number that is not understood, or is broken.
6. offices(): R547's comparison of the four words of account, with its bands of damage. Its units are inscribed sides.
   R547 takes the sides of fifteen series; here every side of a tablet with a number counts. The same for the sides
   elsewhere that are of the date of Haghia Triada's tablets, and for sides with as many numbers.
7. sealings(): the six commonest signs that stand alone on nodules; what stands on the roundels; how many roundels and
   how many inscribed sides of tablets have a written number. recurring(): how many words stand on more than one tablet,
   and the pairs of tablets that share three words or more, against the words dealt anew: each word on as many tablets,
   each tablet with as many words. (R520 looks for goods and amounts that come back, and keeps how often a word does.)
8. understood(): everything written, sorted by what the paper can say of it, from R747's line (numbers, read, assigned
   to a class, plain words, opaque), whose sums stay as they are. Two things in that line had not been said. Over half
   of the tokens "assigned to a class" are those six signs on sealings: KU, KA, RO, ZE and SI are there as tags (R567,
   R572), and *301 as a "count-unit / classifier" of a hand-made list, which it is not on a nodule. And the class part
   holds signs for goods: the sign for figs, which is the syllable NI, the animals, some signs for wine and olives that
   are written with a number, and the vessels. In the paper's table they stand with the other signs for goods. The words
   that the line counts as read are told apart: words for totals, names of places that Linear B writes with the same
   signs, and readings that are customary and not proved. Of the words that are not read it counts how many ever have a
   number behind them in their row; R747's 273 are those with the number right behind them or behind a sign for goods.
9. sounds(): R687's test of the sign values on the current corpus, with its seed, in three ways. As R687 has it; with
   the signs of the grid alone (R687 takes AU and NWA for signs with a consonant of their own, which lowers what chance
   gives); and with a null in which each sign keeps the number of its pairs. R691 had made that last comparison, on the
   uncorrected corpus, and found nothing left (1.02), but its null lets a sign be paired with itself, which two
   different words cannot give. The last one is made on the uncorrected corpus as well.
10. written_alike(): the words of three signs or more that both scripts write with the same signs, against the
   consonants dealt anew among the signs of the same vowel (R683's idea, on the current corpus). whole_names(): the
   words of the accounts, as R696 takes them, that are whole a name in Linear B, against R696's made-up words. R696
   counts longer matches, words that open a name whole or but for their last sign, and finds eight against six; but its
   made-up words start with two signs of a tested word and mostly go on like it, so that they copy the beginnings it
   then looks for. copied() counts how many of their matches do.
11. formula(): R462's pairs of slots of the libation formula, on the digital text and on the current corpus.
12. committed(): the values that are read from the reports of R688, R696, R711, R724, R744, R747, R748, R749, R751,
    R753, R754, R755 and R757.
In sentences() a dagger stands behind a count that was designed after the data had been seen, as in the paper.

What is not done. No status, verdict or tier is issued again; no reading or value follows.
Usage: r750_short_paper_numbers.py    (standard library only; one or two minutes)
"""
from __future__ import annotations

import collections
import hashlib
import importlib.util
import itertools
import json
import math
import random
import re
import sys
import types
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINEAR_B = ROOT / "data" / "external" / "zolden"
OUT_JSON = ROOT / "reports" / "r750" / "short_paper_numbers.json"
OUT_RESULTS = ROOT / "analysis" / "r750_short_paper_numbers_results.txt"
HT = "Haghia Triada"
TABLETS = ("Tablet", "3-sided bar", "4-sided bar", "Lames (short thin tablet)")
SIX = ("KU", "KA", "SI", "RO", "ZE", "*301")                       # the signs that stand on forty nodules or more
ACCOUNT_WORDS = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2"}       # R547's four, in its spelling
W_REGISTER = re.compile(r"[A-Z]+W[a-z]")                           # GORILA's W: nodules, sealings, roundels
ASIDE = re.compile(r"PH\(\?\)31[a-d]?|PH10[a-d]?")                  # these cannot show what comes first elsewhere
J_SIGN = "\U00010746"                                              # the fraction sign that GORILA calls J
WALL_SIGNS = {J_SIGN: ("J", Fraction(1, 2)), "\U00010743": ("E", Fraction(1, 4)), "\U00010744": ("F", Fraction(1, 8))}
PLACES = {"PA-I-TO", "SU-KI-RI-TA", "SE-TO-I-JA", "SU-KI-RI-TE-I-JA"}   # as in Linear B, and a form of the second
ANIMAL = re.compile(r"\*2[1-3][FM](\+.*)?")                         # sheep, goats, cattle, with their sex
BY_NUMBER = re.compile(r"\*131[BC]?(\+.*)?|\*OLIV(\+.*)?")          # signs for wine and olives written with a number
SIGN = re.compile(r"[A-Z]+[₂₃]?|\*\d+[a-zA-Z]?")                    # one sign inside a word
GRID = {"", *"DJKMNPQRSTWZ"}                                       # the consonants of the syllabary's grid
NUMBERS = {*range(0x10107, 0x10134), *range(0x10740, 0x10756)}      # the glyphs of whole numbers and of fractions
# sheep, goats, cattle and pigs, by themselves and as compounds of one glyph, and wool
LIVESTOCK = re.compile("[\U0001060F-\U00010616\U00010644\U000106BD\U000106BE\U000106E2]")
VESSEL = re.compile("[\U000106A0-\U000106B2\U00010727-\U00010736\U000106C4]")   # GORILA's drawn vessels
UNLISTED = re.compile(r"(VIR|HIDE|QA2)\+\[\?\]")                     # whole signs, of which one part is in no list
ACCOUNT = re.compile(r"\]?((?:PO-TO-)?KU-RO|KI-RO|SA-RA₂)\[?")      # a word of account, also beside a break
VOWELS = ("A", "E", "I", "O", "U")
# what later rounds moved out of R490's part "opaque" into a class (R440, R537, R564, R565; R572 lists them); R567 and
# R572 moved five of the SIX as well, but only where they stand on sealings
LATER = set("NI TE KI O DI RE TI E SU SE SA PU TA2 *131B *312 *316 *317 *318 *322 *326 *327 *309 *309-DA-PU *309-JU-KI "
            "*309-RI-JU *309-RI-WA-JU *309B *309B-*34-PU-PI *309B-KI-PU *309B-RI-JU *309C-DA-JU *309C-RU-KA *815 "
            "*815-QA-PA3 *815-SU-PA3-RA *815-PA-TA-QE".split())
SETS = {"linear_a": 2000, "linear_a_uncorrected": 2000, "linear_b": 40}   # how often sounds() deals the pairs anew
WORDS = ("no one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen twenty").split()


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r747 = _load("r750_r747", "analysis/r747_headline_claims_reread.py")
LOST = r747.LACUNA
# the corpus that the paper counts in, and the version before it, on which the registered tests and the long trials ran
BEFORE = r747.CURRENT
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"


def report(rel: str) -> dict:
    return json.loads((ROOT / "reports" / rel).read_text(encoding="utf-8"))


def prepared(layer: dict, r490, accounts: bool = True, breaks: bool = False) -> dict:
    """The corpus as the counts read it (since R757). The field `words`, and with it every mark of damage, stays as it
    is. (1) A number is told by its glyphs: the site's labels '?' and 'L' had hidden seven fraction signs, and the mark
    of a lost sign beside a raw fraction sign thirty more. (2) A word that holds a sign that is lost or cannot be read
    ('[?]', but in VIR+[?] and the like) is marked as damaged, by a bracket at its end; it had passed as whole. (3) With
    `accounts` a word of account that stands beside a break ('KU-RO[', step H of the layer) is that word: for this
    bracket nine sides of tablets and two totals had been missed. (4) With `breaks` whatever stands beside a break is
    marked as damaged. Step H writes the bracket into words and syllables only, so that numbers and signs for goods
    beside a break had passed as undamaged where words had not."""
    out = {}
    for rid, rec in layer.items():
        text = []
        for t, g in zip(rec["transliteratedWords"], rec["words"]):
            body = g.replace(LOST, "")
            if body and all(ord(c) in NUMBERS for c in body):
                t = t if r490.is_numeral(t) and not r490.is_structural(t) and LOST not in t else body
            elif "[?]" in UNLISTED.sub(r"\1", t):
                t += "["
            elif accounts and ACCOUNT.fullmatch(t):
                t = ACCOUNT.fullmatch(t).group(1)
            if breaks and body and LOST in g and not r490.is_structural(t) and not r747.damaged(t):
                t += "["
            text.append(t)
        out[rid] = {**rec, "transliteratedWords": text}
    return out


def legible(t: str) -> bool:
    """Whether anything of a token can be read."""
    return bool(re.sub(r"[\[\]?\-+ ]", "", t.replace(LOST, "")))


def tokens(rec: dict, r490) -> list:
    """What is written in a record: its tokens without line breaks, dividers and rules."""
    return [t for t in rec.get("transliteratedWords") or [] if not r490.is_structural(t)]


def rows(rec: dict, r490) -> list:
    """The rows of the digital text, which are the editors' entries (R747), as lists of tokens."""
    out = [[]]
    for t in rec["transliteratedWords"]:
        if t == "\n":
            out.append([])
        elif not r490.is_structural(t):
            out[-1].append(t)
    return [r for r in out if r]


class Signs:
    """Which tokens are signs for goods and people, and which are words, by the rule of order() and counted_rows()."""

    def __init__(self, layer: dict, r490):
        self.why = {t: reason for t, (_, reason) in r747.tiers(layer, r490)["tier"].items()}
        self.heads = r490.READ_LOGOGRAM_HEADS
        # the vessels by their glyph: the digital text writes '-VS' into the label of half of them only
        by = lambda glyphs: {t for rec in layer.values() for t, g in zip(rec["transliteratedWords"], rec["words"])
                             if glyphs.search(g)}
        self.vessels = by(VESSEL)
        # the animals too, which it writes QI, MU and AU where their sex is not marked, and wool (*559)
        self.livestock = {t for t in by(LIVESTOCK) if not re.search(r"[-\[\]]", t)}

    def read(self, t: str) -> bool:
        return self.why.get(t, "").startswith("commodity/object logogram")

    def by_label(self, t: str) -> bool:
        return self.read(t) or t.split("+")[0] == "NI" or bool(ANIMAL.fullmatch(t) or BY_NUMBER.fullmatch(t))

    def goods(self, t: str) -> bool:
        return self.by_label(t) or t in self.livestock

    def vessel(self, t: str) -> bool:
        return "-VS" in t or t in self.vessels

    def known(self, t: str) -> bool:
        """A sign for goods, animals, people or vessels, by itself, before others or in the second place of a '+'. (Not
        by MU there: KI+MU is one glyph, a sign of its own.)"""
        return self.goods(t) or self.vessel(t) or "-" not in t and any(
            self.by_label(p) or p in self.heads for p in t.split("+")[1:])

    def word(self, t: str) -> bool:
        parts = t.split("-")
        return (len(parts) > 1 and t.replace("₂", "2") not in ACCOUNT_WORDS and any(p[:1] != "*" for p in parts)
                and all(SIGN.fullmatch(p) and (p == "NI" or p not in self.heads) for p in parts))


# ---------------------------------------------------------------------------------------------------------- the texts
def corpus(layer: dict, baseline: dict, r490, raw: dict | None = None) -> dict:
    """`layer` is the prepared corpus in which all that stands beside a break is damaged, `raw` the corpus itself."""
    raw = raw or layer
    texts = {rid: list(filter(legible, tokens(rec, r490))) for rid, rec in layer.items()}
    slots = r747.lexical_slots(layer, r490)
    occ = collections.Counter(t for _, _, t in slots)
    marks = re.compile(r"\+\[[? ]\]|-\[[? ]\]|\[[? ]\]-|\[[? ]\]|[\[\]" + LOST + "]")
    bare = lambda rec: [t for t in (marks.sub("", t) for t in rec["transliteratedWords"]) if t]
    changed = [k for k in raw if raw[k]["transliteratedWords"] != baseline[k]["transliteratedWords"]]
    return {"records": len(layer), "with_text": sum(map(bool, texts.values())),
            "find_places_with_text": len({layer[k]["site"] for k in layer if texts[k]}),
            "text_corrected": len(changed), "by_marks_of_damage_alone": sum(bare(raw[k]) == bare(baseline[k])
                                                                            for k in changed),
            "different_signs_and_words": len(occ), "of_these_once": sum(v == 1 for v in occ.values()),
            "signs_and_words": len(slots), "from_haghia_triada": sum(layer[r]["site"] == HT for r, _, _ in slots),
            "damaged_and_left_out": sum(legible(t) and r747.damaged(t) for rec in layer.values()
                                        for t in tokens(rec, r490)),
            "nodules_with_text": sum(bool(texts[k]) and layer[k]["support"] == "Nodule" for k in layer),
            "nodules_with_one_sign_or_word": sum(len(texts[k]) == 1 and layer[k]["support"] == "Nodule"
                                                 for k in layer)}


# ------------------------------------------------------------------------------------------------ totals and entries
def testable(layer: dict, r527) -> list:
    return [s for s in r527.analyse_single_level(layer, "full")
            if s["verdict"] in ("EXACT", "NEAR-FRAC", "MISMATCH") and not s["damaged"]]


def with_rule(module, name: str, rule, call):
    """What `call` gives while `module`.`name` is `rule`; the module's own is put back."""
    was = getattr(module, name)
    setattr(module, name, rule)
    try:
        return call()
    finally:
        setattr(module, name, was)


def lost_beside_a_number(rec: dict, s: dict, r527, r490) -> bool:
    """Whether a lost sign stands beside a number of the list that R527 adds up, or beside its total."""
    pairs, lines = [[]], r527.split_lines(rec["transliteratedWords"])
    for t, g in zip(rec["transliteratedWords"], rec["words"]):
        if t == "\n":
            pairs.append([])
        else:
            pairs[-1].append((t, g))
    pairs, end = [p for p in pairs if p], s["kuro_line"]
    total = [x[0] in r527.TOTAL_WORDS for x in lines]
    start = max([i + 1 for i in range(end) if total[i] or "—" in lines[i]], default=0)
    if s["model"] == "column":
        use = [i for i in range(end) if not total[i] and r527.first_commodity(lines[i]) == s["kuro_comm"]]
    else:
        use = [*range(start, end)] + [i for i in range(end) if s["model"] == "grand" and lines[i][0] == "KU-RO"]
    return any(r490.is_numeral(t) and LOST in g for i in [*use, end] for t, g in pairs[i])


def chance(lists: list) -> float:
    """The share of the lists, in per cent, that agree within one unit when each number in turn is the total."""
    share = [Fraction(sum(abs(2 * x - sum(p, Fraction(0))) <= 1 for x in p), len(p)) for p in lists]
    return round(100 * float(sum(share) / len(share)), 1)


def exchanged(lists: list) -> float:
    """The share, in per cent, of the pairs of two different lists in which the total of the one agrees within a unit
    with the sum of the other."""
    sums = [sum(p[:-1], Fraction(0)) for p in lists]
    n = len(lists)
    hits = sum(abs(sums[i] - lists[j][-1]) <= 1 for i in range(n) for j in range(n) if i != j)
    return round(100 * hits / (n * (n - 1)), 1)


def plain_totals(layer: dict, r527, r490) -> list:
    """By one rule for every tablet: a whole number stands right after KU-RO, and above it, back to the last total or
    ruled line on the same side, stand two rows or more with a number that can be read. [such totals, those within one
    unit of the sum, those that agree exactly]. (R527, whose lists the paper counts, drops a list with a lost sign that
    stands by itself and keeps one in which a word breaks off.)"""
    out = [0, 0, 0]
    for rid, rec in layer.items():
        if rec["support"] not in TABLETS:
            continue
        run, line = [], []
        for t in [*rec["transliteratedWords"], "\n"]:
            if t != "\n":
                line.append(t)
                continue
            texts = [a for a in line if not r490.is_structural(a)]
            number = r527.parse_quantity(texts, "full")[0]
            if "—" in line or texts[:1] == ["KI-RO"] and number is None:
                run = []
            elif texts and texts[0] in ("KU-RO", "PO-TO-KU-RO"):
                if texts[0] == "KU-RO" and len(texts) > 1 and texts[1].isdigit() and len(run) > 1:
                    out = [n + ok for n, ok in zip(out, (True, abs(sum(run) - number) <= 1, sum(run) == number))]
                run = []
            elif number is not None:
                run.append(number)
            line = []
    return out


def totals(layer: dict, r527, r547, r490, raw: dict | None = None, whole: set = frozenset()) -> dict:
    """`raw` is the corpus before it was prepared, for the bands of damage; `whole` the tablets whose list under KU-RO
    is whole by R753's rule."""
    raw = raw or layer
    sections = testable(layer, r527)
    agree = [s for s in sections if s["verdict"] != "MISMATCH"]
    miss = [s for s in sections if s["verdict"] == "MISMATCH"]
    # no kind of goods named: what is left is the plain list, or the earlier totals with it ('grand'); a list with a
    # damaged entry of another kind of goods is left out, and so is a total with no entry of its own (HT 123+124a, the
    # second)
    plain = [s for s in with_rule(r527, "first_commodity", lambda ts: None, lambda: testable(layer, r527))
             if s["n_items"]]
    lost = lambda s: lost_beside_a_number(layer[s["tablet"]], s, r527, r490)
    band = lambda s: r547.census_doc(s["tablet"], raw[s["tablet"]])["band"]
    unbroken = with_rule(r527, "is_damaged", lambda ts: any(map(r747.damaged, ts)), lambda: testable(layer, r527))
    fits = lambda s: s["model"] == "local" and s["verdict"] != "MISMATCH"
    in_whole = [s for s in plain if s["tablet"] in whole]
    rows_of = [[*s["addends"][-s["n_items"]:], s["kuro_val"]] for s in plain]
    return {"with_a_list_at": sorted({layer[s["tablet"]]["site"] for s in plain}),
            "the_totals_exchanged_pct": exchanged(rows_of) if len(rows_of) > 1 else None,
            "whole_lists": {"lists": len(in_whole), "agree": sum(map(fits, in_whole)),
                            "exactly": sum(fits(s) and s["verdict"] == "EXACT" for s in in_whole),
                            "disagree": sorted(s["tablet"] for s in in_whole if not fits(s))},
            "damaged_lists_that_agree": sorted(s["tablet"] for s in plain if s["tablet"] not in whole and fits(s)),
            "damaged_lists_that_do_not": {s["tablet"]: "the total is larger" if s["residual"] > 0 else "smaller"
                                          for s in plain if s["tablet"] not in whole and not fits(s)},
"testable": len(sections), "agree": len(agree), "exactly": sum(s["verdict"] == "EXACT" for s in agree),
            "chance_pct": chance([[*s["addends"], s["kuro_val"]] for s in sections]),
            "with_a_list": len(plain), "agree_with_the_list": sum(s["model"] == "local" and s["verdict"] != "MISMATCH"
                                                                  for s in plain),
            "chance_of_the_lists_pct": chance([[*s["addends"][-s["n_items"]:], s["kuro_val"]] for s in plain]),
            "agree_with_the_list_exactly": sum(s["model"] == "local" and s["verdict"] == "EXACT" for s in plain),
            "agree_by_one_kind_of_goods": sum(s["model"] == "column" for s in agree),
            "without_a_whole_list": sum(s["model"] == "column" for s in sections),
            "agree_with_a_single_entry": [s["tablet"] for s in agree if len(s["addends"]) == 1],
            "disagree": len(miss),
            "a_lost_sign_beside_a_number": {k: sum(map(lost, v)) for k, v in (("agree", agree), ("disagree", miss))},
            "a_lost_sign_beside_a_number_of_the_list": {
                k: [sum(map(lost, v)), len(v)] for k, v in (
                    ("agree", [s for s in plain if s["model"] == "local" and s["verdict"] != "MISMATCH"]),
                    ("disagree", [s for s in plain if s["model"] != "local" or s["verdict"] == "MISMATCH"]))},
            "too_large_on_a_damaged_tablet": sorted(s["tablet"] for s in miss
                                                    if s["residual"] > 0 and band(s) != "INTACT"),
            "without_a_broken_edge": [sum(s["verdict"] != "MISMATCH" for s in unbroken), len(unbroken)]}


def examples(layer: dict, r527, r490, signs: Signs) -> dict:
    value = lambda row: r527.parse_quantity(row, "full")[0]
    table = {rid: rows(layer[rid], r490) for rid in ("HT34", "HT9b", "HT104", "HT122a", "HT122b", "HT118", "HT127b",
                                                     "ZA15a", "ZA15b", "HT116a", "HT116b", "HTZd157+156", "HT30",
                                                     "HT123+124a", "HT110a", "HT9a", "HT13", "HT8a", "HT8b")}
    pigs, olives = table["HT118"], [str(value(r)) for r in table["HT123+124a"] if any(t.startswith("OLIV") for t in r)]
    after = [i for i, r in enumerate(pigs) if r[0] == "KI"]
    here = lambda rid, head: [str(value(r)) for r in table[rid] if any(t.split("+")[0] == head for t in r)]
    wall = []                                  # each whole number with the fraction signs that follow it, by the glyphs
    for text, g in zip(layer["HTZd157+156"]["transliteratedWords"], layer["HTZd157+156"]["words"]):
        parts = [WALL_SIGNS[x] for x in g if x in WALL_SIGNS]
        if text.isdigit():
            wall.append([text, Fraction(text)])
        elif parts and wall:
            wall[-1] = [" ".join([wall[-1][0], *(a for a, _ in parts)]), wall[-1][1] + sum(b for _, b in parts)]
    owed = next(i for i, r in enumerate(table["HT34"]) if r[0] == "KI-RO")
    one = lambda rid, word: next(value(r) for r in table[rid] if r[0] == word)
    head_a, *list_a = table["HT8a"]                            # its first list goes on in the first line of the back
    end_a, head_b, *list_b = table["HT8b"]
    make = lambda some: str(sum(map(value, some)))
    first = next(i for i, r in enumerate(table["HT122a"]) if r[0] == "KU-RO")
    above = lambda rid: [r for r in table[rid][:[r[0] for r in table[rid]].index("KU-RO")]
                         if any(map(r490.is_numeral, r))]
    whole = [(r[0], int(next(t for t in r if r490.is_numeral(t)))) for r in above("HT104")]
    heads = [rid for rid, rec in layer.items() if rec["site"] == HT and rec["support"] in TABLETS
             and rows(rec, r490)[:1] and rows(rec, r490)[0][0].strip("[]") == "KA-PA"]
    return {"HT 8, the head of each list and what its entries make, the second without its last": [
                [str(value(head_a)), make([*list_a, end_a])], [str(value(head_b)), make(list_b[:-2])]],
            "HT 34, before KI-RO": [str(value(r)) for r in table["HT34"][owed - 2:owed]],
            "HT 34, KI-RO": str(one("HT34", "KI-RO")),
            "HT 88, after the sign for figs": [r[1] for r in rows(layer["HT88"], r490) if r[0] == "NI" and len(r) > 1],
            "HT 9 b, entries": [str(value(r)) for r in above("HT9b")], "HT 9 b, KU-RO": str(one("HT9b", "KU-RO")),
            "HT 118, names": [str(value(r)) for r in pigs if signs.word(r[0])],
            "HT 118, KI beside the names": [str(value(pigs[i])) for i in after[:-1]],
            "HT 118, KU-RO and KI after it": [str(one("HT118", "KU-RO")), str(value(pigs[after[-1]]))],
            "HT 127 b, the total less what stands above it": str(value(table["HT127b"][-1]) - sum(
                value(r) or 0 for r in table["HT127b"][next(i for i, r in enumerate(table["HT127b"])
                                                            if r[0] == "KU-RO"):-1])),
            "ZA 15 a, entries": [str(value(r)) for r in table["ZA15a"] if value(r)],
            "ZA 15 b, before and after KU-RO": [str(value(r)) for r in table["ZA15b"] if value(r)],
            "HT 116 a, entries": {h: here("HT116a", h) for h in ("GRA", "*304", "OLE")},
            "HT 116 b, totals": {h: here("HT116b", h) for h in ("GRA", "*304", "OLE")},
            "HT Zd 157+156, the first four numbers": [a for a, _ in wall[:4]],
            "HT Zd 157+156, each against the one before": [str(b / a) for (_, a), (_, b) in
                                                           itertools.pairwise(wall[:4])],
            "HT 123+124 a, olives and their total": [str(sum(Fraction(v) for v in olives[:-1])), olives[-1]],
            "HT 30, the goods after KI-RO with both amounts": again_after_kiro(table["HT30"], r490, signs),
            "HT 104, words and whole numbers": whole, "HT 104, sum of the whole numbers": sum(n for _, n in whole),
            "HT 104, KU-RO": str(one("HT104", "KU-RO")),
            "HT 104, J": sum(g.count(J_SIGN) for g in layer["HT104"]["words"]),
            "PE 1, people and grain by turns, J as 1/2": [str(value(r)) for r in rows(layer["PE1"], r490) if value(r)],
            "PE 1, J": [g for g in layer["PE1"]["words"] if J_SIGN in g] == [J_SIGN],
            "HT 122, KU-RO": [str(one("HT122a", "KU-RO")), str(one("HT122b", "KU-RO"))],
            "HT 122, after the first KU-RO": [str(value(r)) for r in table["HT122a"][first + 1:]],
            "HT 122, PO-TO-KU-RO": str(one("HT122b", "PO-TO-KU-RO")),
            "HT 110 a, entries and KU-RO": [str(value(r)) for r in above("HT110a")] + [str(one("HT110a", "KU-RO"))],
            "HT 110 a, a break after the 100": any(t == "100" and g.endswith(LOST) for t, g in zip(
                layer["HT110a"]["transliteratedWords"], layer["HT110a"]["words"])),
            "the total less the entries, HT 9 a and HT 13": [
                str(one(rid, "KU-RO") - sum(value(r) for r in above(rid))) for rid in ("HT9a", "HT13")],
            "KA-PA at the head of": len(heads),
            "PO-TO-KU-RO stands on": sorted({re.sub(r"^([A-Z]+)(\d+)[a-d]?$", r"\1 \2", rid)
                                             for rid, rec in layer.items()
                                             if "PO-TO-KU-RO" in rec["transliteratedWords"]}),
            "the forms of JA-DI-KI-TU": sorted(rid for rid, rec in layer.items() if rec["support"] not in TABLETS
                                               and any(re.match(r"\]?J?A-DI-KI-T[UE]", x)
                                                       for x in rec["transliteratedWords"]))}


def again_after_kiro(table: list, r490, signs: Signs) -> list:
    """[how many of the goods that stand after KI-RO stand before it too, whether none has more there than before]: by
    the whole numbers, and where both have the same whole number, by how many fraction signs follow it."""
    at, side = next(i for i, r in enumerate(table) if "KI-RO" in r), ({}, {})
    waiting = None
    for i, row in enumerate(table):
        sign = next(filter(signs.known, row), None)
        numbers = [x for x in row if r490.is_numeral(x)]
        if sign:
            waiting = sign
        if numbers and waiting:
            whole = sum(int(x) for x in numbers if x.isdecimal())
            signs_after = sum(len(x) if ord(x[0]) >= 0x10740 else 1 for x in numbers if not x.isdecimal())
            side[i >= at].setdefault(waiting, (whole, signs_after))
            waiting = None
    both = [g for g in side[1] if g in side[0]]
    return [len(both), all(side[1][g] <= side[0][g] for g in both)]


def between_numbers(rec: dict, r490) -> list:
    """The text of a record cut at its numbers and ruled lines only: lists of (number of the row, token)."""
    out, n = [[]], 0
    for t in rec["transliteratedWords"]:
        n += t == "\n"
        if t == "—" or r490.is_numeral(t) and not r490.is_structural(t):
            out.append([])
        elif not r490.is_structural(t):
            out[-1].append((n, t))
    return [x for x in out if x]


def order(layer: dict, r490, signs: Signs, corpus_: dict | None = None) -> dict:
    """The rows of the tablets, undamaged, that hold a word and a sign for goods."""
    first, odd, runs = collections.defaultdict(collections.Counter), [], collections.Counter()
    sure = collections.defaultdict(collections.Counter)                          # elsewhere, without the two set aside
    for rid, rec in layer.items():
        if rec["support"] not in TABLETS:
            continue
        for run in between_numbers(rec, r490):
            word = [(n, i) for i, (n, t) in enumerate(run) if signs.word(t)]
            goods = [(n, i) for i, (n, t) in enumerate(run) if signs.goods(t)]
            if word and goods and not any(r747.damaged(t) for _, t in run):
                after = [(n, w) for n, i in goods for w, j in word if j > i]
                runs["word first" if not after else "goods before a word in one row" if any(n == w for n, w in after)
                     else "goods in a row without a number"] += 1
        for row in rows(rec, r490):
            word = [i for i, t in enumerate(row) if signs.word(t)]
            goods = [i for i, t in enumerate(row) if signs.goods(t)]
            if word and goods and not any(map(r747.damaged, row)):
                before = max(word) < min(goods)
                first[rec["site"]][before] += 1
                if rec["site"] != HT and not ASIDE.fullmatch(rid):
                    sure[rec["site"]][before] += 1
                odd += [] if before else [rid]
    both = lambda sites: [sum(first[s][True] for s in sites), sum(sum(first[s].values()) for s in sites)]
    r478 = _load("r750_r478", "analysis/r478_admin_entry_template.py")
    by_r478 = r747.template(corpus_ or layer, r478)["raw"]["by_pair"]
    return {"word_first": both(list(first)), "outside_haghia_triada": both([s for s in first if s != HT]),
            "sites_outside": {s: sum(c.values()) for s, c in sorted(first.items()) if s != HT}, "not_word_first": odd,
            "outside_without_two_doubtful_tablets": [sum(c[True] for c in sure.values()),
                                                     sum(sum(c.values()) for c in sure.values()), len(sure)],
            "in_the_text_between_two_numbers": dict(runs),
            "by_r478s_rule": [by_r478.get("PN COM", 0), by_r478.get("PN COM", 0) + by_r478.get("COM PN", 0)]}


def counted(rec: dict, r490, signs: Signs) -> list:
    """The rows of a tablet with a number, but for totals and what goes on with one: [(number of the row, the row, the
    known sign that says what is counted or None, "row" or "heading")]. A heading is a row without a number, whole at
    its end, that holds such a sign; it holds until the next row without a number, a ruled line or a total, or until an
    entry has such a sign of its own that is another one. (Until R757 a row that breaks off behind its sign counted as a
    heading too, and a heading was kept after entries of other goods: so 51 rows had their goods from no sound heading.)
    A number by itself right after a row that breaks off behind its sign belongs to that sign.
    A total for several goods goes on in rows that hold no word (HT 116b, ZA 15b): these are no entries."""
    out, heading, torn, total = [], None, None, False
    pairs = [[]]
    for t, g in zip(rec["transliteratedWords"], rec["words"]):
        if t == "\n":
            pairs.append([])
        elif t == "—":
            pairs += [None, []]
        elif not r490.is_structural(t):
            pairs[-1].append((t, g))
    head, i = (lambda t: t.split("+")[0]), -1
    for row in (p for p in pairs if p is None or p):
        if row is None:
            heading, torn, total = None, None, False
            continue
        i += 1
        texts = [t for t, _ in row]
        sign = next(filter(signs.known, texts), None)
        if not any(map(r490.is_numeral, texts)):
            broken = r747.damaged(texts[-1]) or row[-1][1].endswith(LOST)
            heading, torn, total = (None, sign, False) if broken else (sign, None, False)
            continue
        if texts[0] in ("KU-RO", "PO-TO-KU-RO"):
            heading, torn, total = None, None, sign is not None
            continue
        if total and sign and not any(map(signs.word, texts)):
            continue
        total = False
        if sign:
            if heading and head(sign) != head(heading):
                heading = None
            out.append((i, texts, sign, "row"))
        elif torn and all(map(r490.is_numeral, texts)):
            out.append((i, texts, torn, "heading"))
        else:
            out.append((i, texts, heading, "heading" if heading else None))
        torn = None
    return out


def counted_rows(layer: dict, r490, signs: Signs) -> dict:
    where, rest = collections.Counter(), collections.Counter()
    for rec in layer.values():
        for _, row, _, w in counted(rec, r490, signs) if rec["support"] in TABLETS else []:
            where[w] += 1
            if w is None:                               # what stands right before the number: a word, a sign or nothing
                i = next(i for i, t in enumerate(row) if r490.is_numeral(t))
                before = row[i - 1] if i else ""
                rest["none" if not before or "-" in before and not r747.damaged(before) else
                     "a broken sign or word" if r747.damaged(before) else
                     "a compound or a sign without a sound" if re.search(r"\+|^\*", before) else
                     "a sign of the syllabary"] += 1
    n, unread = sum(where.values()), rest["a compound or a sign without a sound"] + rest["a sign of the syllabary"]
    return {"rows_with_a_number": n, "a_known_sign_in_the_row": where["row"], "in_the_heading_alone": where["heading"],
            "pct": round(100 * (where["row"] + where["heading"]) / n), "before_the_number_in_the_others": dict(rest),
            "a_sign_not_understood": unread, "a_sign_not_understood_pct": round(100 * unread / n, 1)}


def offices(layer: dict, r490, r547, raw: dict | None = None) -> dict:
    """The sides of tablets with a number and those of them that have a word of account, at Haghia Triada and elsewhere;
    the share in each of R547's bands of damage at Haghia Triada gives what the same bands elsewhere would hold."""
    pool = []
    for rid, rec in layer.items():
        written = tokens(rec, r490)
        if rec["support"] in TABLETS and any(map(r490.is_numeral, written)):
            pool.append((rec, r547.census_doc(rid, (raw or layer)[rid])["band"],
                         any(r547.norm_a(t).strip() in ACCOUNT_WORDS for t in written), rid,
                         min(4, int(math.log2(sum(map(r490.is_numeral, written)))))))
    home, away = [x for x in pool if x[0]["site"] == HT], [x for x in pool if x[0]["site"] != HT]
    share = {b: Fraction(sum(x[2] for x in home if x[1] == b), max(1, sum(x[1] == b for x in home)))
             for b in r547.BAND_ORDER}
    # the same by the number of numbers on the side: 1, 2 or 3, 4 to 7, 8 to 15, 16 and more
    long = {n: Fraction(sum(x[2] for x in home if x[4] == n), max(1, sum(x[4] == n for x in home))) for n in range(5)}
    dates = collections.Counter(x[0]["context"] for x in home)
    same = [x for x in away if x[0]["context"] == dates.most_common(1)[0][0]]
    count = lambda xs: [sum(x[2] for x in xs), len(xs)]
    expected = lambda xs: round(float(sum(share[x[1]] for x in xs)), 1)
    return {"haghia_triada": count(home), "elsewhere": count(away),
            "elsewhere_which": sorted(x[3] for x in away if x[2]), "expected_elsewhere": expected(away),
            "expected_by_the_length_of_the_side": round(float(sum(long[x[4]] for x in away)), 1),
            "date_of_haghia_triadas_tablets": dates.most_common(1)[0],
            "elsewhere_of_the_same_date": count(same), "expected_of_the_same_date": expected(same)}


def recurring(layer: dict, r490, signs: Signs, sets: int = 1000) -> dict:
    """Words, undamaged, by the tablets they stand on (the two sides of a tablet are one)."""
    on = collections.defaultdict(set)
    for rid, rec in layer.items():
        if rec["support"] in TABLETS:
            on[re.sub(r"[a-d]$", "", rid)] |= set(filter(signs.word, tokens(rec, r490)))
    times = collections.Counter(t for ts in on.values() for t in ts)
    pairs = [[a, b, n] for (a, b), n in sorted(shared(on).items(), key=lambda x: (-x[1], x[0])) if n >= 3]
    place = {re.sub(r"[a-d]$", "", rid): rec["site"] for rid, rec in layer.items() if rec["support"] in TABLETS}
    dealt = [shared(x) for x in words_dealt_anew(on, random.Random(750), sets, place)]
    of_three = [sum(n >= 3 for n in c.values()) for c in dealt]
    return {"words": len(times), "on_more_than_one_tablet": sum(n > 1 for n in times.values()),
            "pairs_with_three_or_more": pairs, "the_first_two_share": sorted(on[pairs[0][0]] & on[pairs[0][1]]),
            "such_pairs_when_dealt_anew": round(sum(of_three) / sets, 2),
            "sets_without_such_a_pair_pct": round(100 * of_three.count(0) / sets), "most_such_pairs": max(of_three)}


def shared(on: dict) -> dict:
    """How many words each pair of tablets shares."""
    by = collections.defaultdict(list)
    for tablet, words in on.items():
        for t in words:
            by[t].append(tablet)
    return collections.Counter(p for tablets in by.values() for p in itertools.combinations(sorted(tablets), 2))


def words_dealt_anew(on: dict, rng: random.Random, sets: int, place: dict | None = None):
    """The words dealt anew by swaps among the tablets, with `place` only among those of one place: each word on as many
    tablets, each tablet with as many words."""
    now = {tablet: set(words) for tablet, words in on.items()}
    ends = [(tablet, t) for tablet in sorted(on) for t in sorted(on[tablet])]
    for k in range(sets + 10):                                      # the first ten sets are for the mixing
        for _ in range(3 * len(ends)):
            i, j = rng.randrange(len(ends)), rng.randrange(len(ends))
            (a, x), (b, y) = ends[i], ends[j]
            if a != b and x not in now[b] and y not in now[a] and (place is None or place[a] == place[b]):
                now[a] ^= {x, y}
                now[b] ^= {x, y}
                ends[i], ends[j] = (a, y), (b, x)
        if k >= 10:
            yield {tablet: set(words) for tablet, words in now.items()}


# --------------------------------------------------------------------------------------- sealings, and what is known
def sealings(layer: dict, r490, signs: Signs) -> dict:
    texts = {k: list(filter(legible, tokens(v, r490))) for k, v in layer.items()}
    alone = collections.Counter(texts[k][0] for k, v in layer.items()
                                if v["support"] == "Nodule" and len(texts[k]) == 1)
    with_text = lambda kinds: [k for k, v in layer.items() if v["support"] in kinds and texts[k]]
    written = lambda kinds: [sum(any(map(r490.is_numeral, texts[k])) for k in with_text(kinds)), len(with_text(kinds))]
    kind, discs = collections.Counter(), collections.defaultdict(list)
    for k in with_text(("Roundel",)):
        discs[re.sub(r"(?<=\d)[ab]$", "", k)] += texts[k]                                  # the two sides of GO Wc 1
    for ts in discs.values():
        kind["person" if any(t.startswith("VIR") for t in ts) else "vessel" if any(map(signs.vessel, ts)) else
             "goods or animal" if any(map(signs.known, ts)) else "other"] += 1
    return {"alone_on_nodules": {s: alone[s] for s in SIX}, "next": alone.most_common(8)[6:],
            "on_the_w_documents": sum(t in SIX for k, ts in texts.items() if W_REGISTER.match(k) for t in ts),
            "roundels_by_what_stands_on_them": dict(sorted(kind.items())),
            "with_a_number": {"roundels": written(("Roundel",)), "sides_of_tablets": written(TABLETS)}}


def coverage_line(raw: dict, r490) -> dict:
    """R747's line on a corpus: how many tokens R490's rules read, give to a class or leave opaque, with what later
    rounds moved into a class; the plain words apart."""
    x = r747.tiers(raw, r490)
    plain = r747.plain_words(x, r490)
    of = lambda tier: sum(n for t, n in x["occ"].items() if x["tier"][t][0] == tier)
    moved = sum(x["tier"][t][0] == "OPAQUE" and (r490.norm(t) in LATER or t in SIX and bool(W_REGISTER.match(rid)))
                for rid, _, t in x["slots"])
    words = sum(x["occ"][t] for t in plain)
    ever = {t for rid, i, t in x["slots"] if t in plain and r747.in_an_entry(raw[rid]["transliteratedWords"], i, r490)}
    return {"line": {"read": of("READ"), "assigned_to_a_class": of("FUNCTION") - words + moved,
                     "opaque": of("OPAQUE") - moved, "plain_words": words},
            "plain": {"types": len(plain), "types_ever_in_an_entry": len(ever)}}


def line_is_r747s(r490) -> None:
    """On the version that R747 read, the line is the one of its report."""
    was = report("r747/headline_claims_reread.json")
    all_, plain = was["shares"]["everything_written"], was["function_tier"]["plain_words"]
    want = {k: all_[k][0] for k in ("read", "assigned_to_a_class", "opaque")}
    want["plain_words"] = all_["plain_words_in_an_entry"][0] + all_["plain_words_elsewhere"][0]
    got = coverage_line(json.loads(BEFORE.read_text(encoding="utf-8")), r490)
    if got != {"line": want, "plain": {k: plain[k] for k in ("types", "types_ever_in_an_entry")}}:
        raise SystemExit(f"R750: not R747's line on R747's corpus: {got}")


def understood(raw: dict, table: dict, layer: dict, r490, signs: Signs) -> dict:
    """The paper's table. It starts from R747's line, on the corpus as it stands (`raw`), and carries over what
    prepared() changes: what stands beside a break or holds a lost or unread sign goes out, and what is a number by its
    glyphs goes to the numbers. (`table` has the breaks marked at every item, `layer` as the rows are read.)
    Then the signs for goods, animals, people and vessels leave the parts in which R490's rules have them."""
    line, plain = (coverage_line(raw, r490)[k] for k in ("line", "plain"))
    x = r747.tiers(raw, r490)
    if {t for t in SIX if x["tier"][t][0] == "FUNCTION"} != {"*301"}:
        raise SystemExit("R750: of the six signs R490's rules do not class *301 alone")
    now = lambda rid, i: table[rid]["transliteratedWords"][i]
    six = sum(t in SIX for rid, rec in table.items() if W_REGISTER.match(rid) for t in tokens(rec, r490))
    part_of = {"READ": "read", "FUNCTION": "assigned_to_a_class", "OPAQUE": "opaque"}
    later = lambda rid, t: x["tier"][t][0] == "OPAQUE" and (r490.norm(t) in LATER or t in SIX and W_REGISTER.match(rid))
    gone, known, vessels, counted_words = collections.Counter(), collections.Counter(), 0, set()
    as_read, plain_names = collections.Counter(), r747.plain_words(x, r490)
    for rid, i, t in x["slots"]:
        tier = "assigned_to_a_class" if later(rid, t) else part_of[x["tier"][t][0]]
        if r490.is_numeral(now(rid, i)) or r747.damaged(now(rid, i)):
            if t in plain_names:
                raise SystemExit(f"R750: a plain word is damaged or a number: {t}")
            gone[tier] += 1
        elif t not in SIX and signs.known(t):
            known[tier] += 1
            vessels += signs.vessel(t)
        elif tier == "read":
            as_read[t] += 1
        elif t in plain_names:
            behind = itertools.takewhile(lambda x: x != "\n", layer[rid]["transliteratedWords"][i + 1:])
            counted_words |= {t} if any(r490.is_numeral(x) and not r490.is_structural(x) for x in behind) else set()
    numbers = sum(r490.is_numeral(t) and not r490.is_structural(t) and not r747.damaged(t)
                  for rec in table.values() for t in rec["transliteratedWords"])
    line = {**{k: n - gone[k] for k, n in line.items()}, "numerals": numbers}
    whole, for_totals = sum(line.values()), {"KU-RO", "PO-TO-KU-RO"}
    by_habit = {t: n for t, n in as_read.items() if t not in PLACES | for_totals}
    if known["read"] + sum(as_read.values()) != line["read"]:
        raise SystemExit("R750: the signs and words that count as read are not R747's")
    parts = {"numbers": numbers, "goods_and_people": sum(known.values()),
             "words_for_totals": sum(as_read[t] for t in for_totals), "places": sum(as_read[t] for t in PLACES),
             "read_by_habit": sum(by_habit.values()), "six_signs_on_sealings": six,
             "kind_suggested": line["assigned_to_a_class"] - six - known["assigned_to_a_class"],
             "words_not_read": line["plain_words"], "nothing_known": line["opaque"] - known["opaque"]}
    if sum(parts.values()) != whole:
        raise SystemExit("R750: the rows of the table are not the whole")
    followed = parts["numbers"] + parts["goods_and_people"] + parts["words_for_totals"]
    return {"everything_written": whole, "parts": {k: [n, round(100 * n / whole, 1)] for k, n in parts.items()},
            "left_out_since_r757": dict(gone), "r747s_line_carried_over": line, "vessels_among_the_goods": vessels,
            "read_by_habit": by_habit, "can_be_followed": [followed, round(100 * followed / whole)],
            "numbers_among_them_pct": round(100 * parts["numbers"] / followed),
            "without_the_numbers": [followed - numbers, whole - numbers,
                                    round(100 * (followed - numbers) / (whole - numbers))],
            "by_support": followed_by_support(table, r490, signs),
            "if_what_is_damaged_counts_too": with_the_damaged(layer, r490, signs),
            "words_not_read": {"different": plain["types"], "ever_with_a_number_behind_them_in_their_row":
                               len(counted_words), "by_r747s_rule": plain["types_ever_in_an_entry"]}}


def with_the_damaged(layer: dict, r490, signs: Signs) -> list:
    """[what can be followed, everything written, per cent], if what stands beside a break or holds a lost sign counts
    as well."""
    some = [re.sub(r"^\]+|\[+$", "", t) for rec in layer.values() for t in filter(legible, tokens(rec, r490))]
    got = sum(r490.is_numeral(t) or t in ("KU-RO", "PO-TO-KU-RO") or t not in SIX and signs.known(t) for t in some)
    return [got, len(some), round(100 * got / len(some))]


def followed_by_support(table: dict, r490, signs: Signs) -> dict:
    """{group: [numbers, signs for goods and the like and words for totals; everything written and not damaged]}."""
    out = {k: [0, 0] for k in ("tablets", "nodules and other sealings", "roundels", "the rest")}
    for rec in table.values():
        group = ("tablets" if rec["support"] in TABLETS else "roundels" if rec["support"] == "Roundel" else
                 "nodules and other sealings" if rec["support"] in ("Nodule", "Sealing") else "the rest")
        for t in tokens(rec, r490):
            if not r747.damaged(t):
                number = r490.is_numeral(t)
                out[group][0] += number or t in ("KU-RO", "PO-TO-KU-RO") or t not in SIX and signs.known(t)
                out[group][1] += 1
    return {k: [a, n, round(100 * a / max(1, n))] for k, (a, n) in out.items()}


def fractions_among_the_numbers(table: dict, r490) -> dict:
    """The numbers that are fractions, by their glyphs, and those of them that are J alone."""
    got = [g.replace(LOST, "") for rec in table.values() for t, g in zip(rec["transliteratedWords"], rec["words"])
           if r490.is_numeral(t) and not r490.is_structural(t) and not r747.damaged(t)]
    some = [g for g in got if g and all(0x10740 <= ord(c) <= 0x10755 for c in g)]
    return {"fractions": len(some), "j_alone": some.count(J_SIGN)}


# ----------------------------------------------------------------------------------------- what R757 added to section 2
def goods_order(layer: dict, r490, signs: Signs) -> dict:
    """On the sides of tablets with two kinds of goods: which stands first, by the first place of each."""
    kinds = {"grain": ("GRA", "FAR"), "oil": ("OLE",), "figs": ("NI",), "wine": ("VIN", "*131B", "*131C"),
             "CYP": ("CYP",)}
    of = {head: kind for kind, heads in kinds.items() for head in heads}
    first = collections.Counter()
    for rec in layer.values():
        seen = {}
        for i, t in enumerate(tokens(rec, r490) if rec["support"] in TABLETS else []):
            head = re.sub(r"^VIN[abc]$", "VIN", t.strip("[]").split("+")[0])              # VINb+WI on KH 5
            kind = of.get(head) if "-" not in t else None
            if kind:
                seen.setdefault(kind, i)
        for a, b in itertools.permutations(seen, 2):
            if seen[a] < seen[b]:
                first.update([(a, b), (a, b, "at Haghia Triada" if rec["site"] == HT else "elsewhere")])
    pair = lambda a, b, *at: [first[a, b, *at], first[a, b, *at] + first[b, a, *at]]
    out = {f"{a} before {b}": pair(a, b) for a, b in (("grain", "oil"), ("grain", "figs"), ("grain", "wine"),
                                                      ("CYP", "figs"), ("figs", "wine"))}
    return {**out, **{f"figs before wine, {at}": pair("figs", "wine", at) for at in ("at Haghia Triada", "elsewhere")}}


def lists_of_ones(layer: dict, r490, least: int = 5) -> dict:
    """The lists of five entries or more in which every number is a 1 (a list ends at a ruled line and at a total), with
    whether KI-RO stands in the heading, and those of them that KU-RO closes with the number of the entries."""
    found = []
    for rid, rec in layer.items():
        if rec["support"] not in TABLETS:
            continue
        run, line, head = [], [], []
        for t in [*rec["transliteratedWords"], "\n", None]:
            if t is not None and t != "\n":
                line.append(t)
                continue
            texts = [x for x in line if not r490.is_structural(x)]
            total = bool(texts) and texts[0] in ("KU-RO", "PO-TO-KU-RO")
            if total or "—" in line or t is None:
                if len(run) >= least and set(run) == {"1"}:
                    closed = next((x for x in texts if r490.is_numeral(x)), None) if total else None
                    found.append([rid, rec["site"], len(run), closed, "KI-RO" in head])
                run, head = [], []
            if not total and texts:
                numbers = [x for x in texts if r490.is_numeral(x)]
                if texts[0] == "KI-RO" and not numbers:                 # it opens a list of its own (HT 88)
                    run = []
                head = head if numbers else texts
                run += ["1" if numbers == ["1"] else "other"] if numbers else []
            line = []
    return {"lists": found, "at_haghia_triada": sum(x[1] == HT for x in found),
            "closed_with_the_number_of_the_entries": [x[0] for x in found if x[3] == str(x[2])]}


def people_and_food(layer: dict, r490, signs: Signs) -> dict:
    """The tablets on which a total of a list of people is followed at once by CYP and then figs, with the goods that
    follow, and the other totals of lists of people."""
    follow, others, between = {}, [], []
    for rid, rec in layer.items():
        table = rows(rec, r490) if rec["support"] in TABLETS else []
        for i, row in enumerate(table):
            if row[0] != "KU-RO" or not any(t.startswith("VIR") for r in table[:i] for t in r):
                continue
            goods = []
            for r in table[i + 1:]:
                sign = next((t.split("+")[0] for t in r if signs.known(t)), None)
                if r[0] in ("KU-RO", "PO-TO-KU-RO") or sign is None and any(signs.word(t) for t in r):
                    break
                goods += [sign] if sign and sign not in goods else []
            if goods[:2] == ["CYP", "NI"]:
                follow[rid] = goods
                between += [rid] if table[i + 1][0] == "SA-RA₂" else []
            else:
                others.append(rid)
    return {"followed_by_food": follow, "after_sa_ra2": sorted(between), "others": others}


def sums(layer: dict, r490, r527, signs: Signs) -> dict:
    """The written sums at Haghia Triada by the rows of counted(): whole numbers and fractions, by the sign's head; and
    the largest number on any tablet."""
    names = {"GRA": "grain", "FAR": "grain", "OLE": "oil", "NI": "figs", "VIN": "wine", "*131B": "wine",
             "*131C": "wine", "VIR": "people"}
    out, largest = collections.Counter(), (0, "", "")
    for rid, rec in layer.items():
        for _, row, sign, _ in counted(rec, r490, signs) if rec["support"] in TABLETS else []:
            value = r527.parse_quantity(row, "full")[0] or 0
            if rec["site"] == HT:
                kind = "vessels" if sign and signs.vessel(sign) else next(
                    (names[p] for p in (sign or "").split("+") if p in names), "")
                out[kind] += value
            largest = max(largest, (float(value), rid, sign or ""))
    vessels = [r527.parse_quantity(row, "full")[0] for _, row, sign, _ in counted(layer["HT31"], r490, signs)
               if sign and signs.vessel(sign)]
    return {"by_these_rows": {k: round(float(v)) for k, v in out.most_common() if k},
            "largest_number": [round(largest[0]), *largest[1:]],
            "largest_number_beside_a_vessel": signs.vessel(largest[2]), "vessels_of_ht31": round(float(sum(vessels)))}


# ----------------------------------------------------------------------------------------- what R757 added to section 4
def whole_words(layer: dict, supports: tuple | None = None) -> dict:
    """{word: its places} of the undamaged words of two signs or more in signs of the syllabary, known sound or not."""
    heads = {"AROM", "VAS", "VS"}
    out = collections.defaultdict(set)
    for rid, rec in layer.items():
        if supports is None or rec["support"] in supports:
            for t, g in zip(rec["transliteratedWords"], rec["words"]):
                parts = t.split("-")
                if (len(parts) > 1 and LOST not in g and all(SIGN.fullmatch(p) and p not in heads for p in parts)):
                    out[t].add(rec["site"])
    return out


def vowels_first(layer: dict, sets: int = 200000) -> dict:
    """The signs that are plain vowels in Linear B: how often they stand at the beginning of a word, against the other
    signs, over the different words; and how often five signs taken at random have as high a mean share. Signs with five
    places or more. R640 (after Zolden) had made this count on the uncorrected corpus."""
    words = whole_words(layer)

    def share(some) -> dict:
        at = collections.defaultdict(lambda: [0, 0])
        for t in some:
            for i, s in enumerate(t.split("-")):
                at[s][0] += i == 0
                at[s][1] += 1
        every = [v for s, v in at.items() if s not in VOWELS]
        at = {s: v for s, v in at.items() if v[1] >= 5}
        mine = [at[v] for v in VOWELS if v in at]
        if not mine:
            return {"vowel_signs": 0}
        rest = [v for s, v in at.items() if s not in VOWELS]
        mean, shares, rng = sum(a / n for a, n in mine) / len(mine), [a / n for a, n in at.values()], random.Random(757)
        high = sum(sum(rng.sample(shares, len(mine))) / len(mine) >= mean - 1e-12 for _ in range(sets))
        return {"vowels": [sum(a for a, _ in mine), sum(n for _, n in mine)], "vowel_signs": len(mine),
                "others": [sum(a for a, _ in rest), sum(n for _, n in rest)], "other_signs": len(rest),
                "all_others": [sum(a for a, _ in every), sum(n for _, n in every)],
                "mean_share_of_the_vowels_pct": round(100 * mean), "p": round((1 + high) / (1 + sets), 5)}
    return {"all": share(words), "haghia_triada": share([t for t, s in words.items() if HT in s]),
            "elsewhere": share([t for t, s in words.items() if HT not in s])}


def last_vowels(layer: dict) -> dict:
    """The words of three signs or more on tablets, in signs of the grid: how many end in a sign that Linear B reads
    with e, and what share of their other signs is read so; the same for Linear B's names (o)."""
    def share(words, vowel: str) -> list:
        ends, rest = 0, [0, 0]
        for t in words:
            *front, last = [re.sub(r"[₂₃23]", "", s)[-1:].upper() for s in t.split("-")]
            ends += last == vowel
            rest[0] += front.count(vowel)
            rest[1] += len(front)
        return [ends, len(words), round(100 * ends / len(words)), round(100 * rest[0] / rest[1])]
    plain = re.compile(r"[A-Z]{1,3}[₂₃]?(-[A-Z]{1,3}[₂₃]?){2,}")
    mine = [t for t in whole_words(layer, TABLETS) if plain.fullmatch(t)]
    names = [t for t in linear_b("name_slots", ["lb"]) if plain.fullmatch(t)]
    return {"linear_a_e": share(mine, "E"), "names_of_linear_b_o": share(names, "O")}


def bare_vowels(layer: dict) -> dict:
    """The different words on tablets that begin with a sign for a bare vowel, at Haghia Triada, elsewhere, and of the
    words elsewhere those that Haghia Triada does not have."""
    words = {t: s for t, s in whole_words(layer, TABLETS).items() if t.replace("₂", "2") not in ACCOUNT_WORDS}
    begin = lambda ts: [sum(t.split("-")[0] in VOWELS for t in ts), len(ts)]
    return {"haghia_triada": begin([t for t, s in words.items() if HT in s]),
            "elsewhere": begin([t for t, s in words.items() if set(s) - {HT}]),
            "elsewhere_only": begin([t for t, s in words.items() if HT not in s])}


# ---------------------------------------------------------------------------------------------------------- the words
def dealt_anew(edges: list, labels: dict, rng: random.Random, sets: int) -> dict:
    """How often the two signs of a pair have the same label, for each kind of label, against `sets` sets of pairs dealt
    anew: two pairs swap an end, unless a sign would meet itself, so that each sign keeps the number of its pairs."""
    n, es = len(edges), [list(e) for e in edges]
    same = lambda pairs: {k: sum(v[a] == v[b] for a, b in pairs) for k, v in labels.items()}
    found, dealt = same(edges), []
    for k in range(sets + 10):                                      # the first ten sets are for the mixing
        for _ in range(3 * n):
            i, j = rng.randrange(n), rng.randrange(n)
            (a, b), (c, d) = es[i], es[j] if rng.random() < 0.5 else es[j][::-1]
            if i != j and a != d and c != b:
                es[i], es[j] = [a, d], [c, b]
        if k >= 10:
            dealt.append(same(es))
    out = {k: {"found": x, "times_chance": round(x * sets / sum(y[k] for y in dealt), 2)} for k, x in found.items()}
    if sets >= 1000:                                                # fewer sets give the expectation, and no p
        for k, x in found.items():
            out[k]["p"] = round((1 + sum(y[k] >= x for y in dealt)) / (1 + sets), 4)
    return out


def sounds(r687) -> dict:
    """R687's first test on the current corpus and its control on Linear B, with R687's own seeds and order of calls;
    the same with the signs of the grid alone; and with each sign's number of pairs kept."""
    _, counts, sites = with_rule(r687, "CORPUS", CORPUS, r687.load_la)
    out = {}
    for name, count, where, plain, step in (("linear_a", counts, sites, r687.LA_PLAIN_RE, 0),
                                            ("linear_b", r687.load_lb(), None, r687.LB_PLAIN_RE, 3)):
        whole = r687.plain_values(sorted({s for t in count for s in t.split("-")}), plain)
        pairs = r687.minimal_pairs(count)
        grid = {s: v for s, v in whole.items() if v[0].upper() in GRID}
        out[name] = {}
        for rule, values in (("as_r687", whole), ("grid", grid)):
            keys, strata, _ = r687.build_strata(pairs, values, count, where, "")
            take = list(strata.values()) if where else [strata[k] for k in ("all_L2", "final_L2", "all_L3", "final_L3")]
            got = r687.permutation_test(take, keys, values, random.Random(r687.SEED + step), "full")
            one = out[name][rule] = {
                "signs": len(values), "pairs": got["all_L2"]["n"], "same_consonant": got["all_L2"]["obs_sc"],
                "times_chance": round(got["all_L2"]["ratio_sc"], 2), "p": round(got["all_L2"]["p_sc"], 4)}
            if where:
                one["p_of_the_halves"] = [round(got[k]["p_sc"], 2) for k in ("ht_only_all_L2", "nonht_only_all_L2")]
        labels = {what: {s: v[k] for s, v in grid.items()} for k, what in enumerate(("consonant", "vowel"))}
        out[name]["each_sign_keeps_its_pairs"] = dealt_anew(
            [(x, y) for *_, x, y in pairs if x in grid and y in grid], labels, random.Random(r687.SEED), SETS[name])
    _, old, _ = r687.load_la()
    grid = {s: v for s, v in r687.plain_values(sorted({s for t in old for s in t.split("-")}), r687.LA_PLAIN_RE).items()
            if v[0].upper() in GRID}
    out["linear_a_uncorrected"] = {"each_sign_keeps_its_pairs": dealt_anew(
        [(x, y) for *_, x, y in r687.minimal_pairs(old) if x in grid and y in grid],
        {"consonant": {s: v[0] for s, v in grid.items()}}, random.Random(r687.SEED), SETS["linear_a_uncorrected"])}
    if not {("A-KA-RA", "A-KA-RU"), ("A-KA-RU", "A-KA-RA")} & {(a, b) for a, b, *_ in r687.minimal_pairs(counts)}:
        raise SystemExit("R750: the paper's example is no pair of the corpus")
    return out


def linear_b(name: str, files=("lb", "lb2")) -> set:
    """The words of a list of Linear B, by default of both digitisations, in the spelling of the corpus of Linear A."""
    files = [LINEAR_B / f"{x}_{name}.tsv" for x in files]
    return {line.split("\t")[0].upper().translate(str.maketrans("23", "₂₃"))
            for f in files for line in f.read_text(encoding="utf-8").split("\n")[1:] if line}


def written_alike(words: set, other: set, values: dict, rng: random.Random, sets: int) -> dict:
    """Which words stand in both lists; how many do when the consonants are dealt anew among the signs of one vowel."""
    by, split = collections.defaultdict(list), [t.split("-") for t in sorted(words)]
    for s in sorted({s for t in split for s in t}):
        if values.get(s, ("",))[0]:
            by[values[s][1]].append(s)
    found, counts = sorted(words & other), []
    for _ in range(sets):
        new = {}
        for signs in by.values():
            new.update(zip(signs, rng.sample(signs, len(signs))))
        counts.append(sum("-".join(new.get(s, s) for s in t) in other for t in split))
    return {"found": found, "mean_of_the_sets": round(sum(counts) / sets, 1),
            "p": round((1 + sum(n >= len(found) for n in counts)) / (1 + sets), 4)}


def alike(r687) -> dict:
    long = lambda ts: {t for t in ts if t.count("-") >= 2}
    words = long(with_rule(r687, "CORPUS", CORPUS, r687.load_la)[1])
    values = r687.plain_values(sorted({s for t in words for s in t.split("-")}), r687.LA_PLAIN_RE)
    out = written_alike(words, long(linear_b("lexicon")), values, random.Random(r687.SEED), 2000)
    rest = written_alike(words - PLACES, long(linear_b("lexicon")), values, random.Random(r687.SEED), 2000)
    return {"words": len(words), **out, "without_the_places": {**rest, "found": len(rest["found"])},
            "of_these_names_in_linear_b": sorted(set(out["found"]) & linear_b("name_slots"))}


def copied(made_up: list, tested: list) -> int:
    """How many of the made-up words begin with the same three signs as one of the tested words."""
    heads = {tuple(t[:3]) for t in tested}
    return sum(tuple(t[:3]) in heads for t in made_up)


def whole_names(r696, sets: int = 300) -> dict:
    r692 = r696.r692
    lexicon, in_slots = r692.load_lb()
    names = r696.build_index(sorted(in_slots & set(lexicon)))
    entries = {t for rec in with_rule(r692, "CORPUS", CORPUS, r692.load_la_layout) for t in rec["entries"]}
    words = [t for t in map(r692.signs_of, sorted(entries)) if len(t) >= 3 and all(map(r696.is_plain, t))]
    match = lambda ts: [t for t in ts if r696.stem_matches(t, names)]
    whole = lambda ts: [t for t in ts if any(kind == "FULL" for *_, kind in r696.stem_matches(t, names))]
    model, rng, n = r696.markov_model(words), random.Random(r696.SEED), collections.Counter()
    for _ in range(sets):
        made_up = r696.sample_words(model, len(words), rng, exclude=set(map(tuple, words)))
        longer, exact = match(made_up), len(whole(made_up))
        n.update(longer=len(longer), copied=copied(longer, match(words)), whole=exact,
                 as_many=exact >= len(whole(words)))
    found = ["-".join(t) for t in whole(words)]
    return {"words_of_the_accounts": len(words), "whole": found,
            "in_both_lists_of_names": sorted(set(found) & linear_b("name_slots", ["lb"])
                                             & linear_b("name_slots", ["lb2"])),
            "made_up_words_whole": round(n["whole"] / sets, 2), "sets_with_as_many": [n["as_many"], sets],
            "r696s_matches": len(match(words)), "made_up_words_by_r696s_rule": round(n["longer"] / sets, 1),
            "of_these_copied_pct": round(100 * n["copied"] / n["longer"])}


def formula(layer: dict, baseline: dict, r462) -> dict:
    """R462's pairs, without its seventh part, which stands on one stone, and without I-DA-A and I-DA-MI, which R462 put
    into its second part for their supposed meaning."""
    doubtful = {t for t, (slot, _) in r462.TOKEN_SLOT.items() if slot == "S7_TANARATE" or t in ("I-DA-A", "I-DA-MI")}
    kept = {t: slot for t, slot in r462.TOKEN_SLOT.items() if t not in doubtful}
    return with_rule(r462, "TOKEN_SLOT", kept, lambda: formula_pairs(layer, baseline, r462))


def formula_pairs(layer: dict, baseline: dict, r462) -> dict:
    out = {}
    for name, data in (("digital_text", baseline), ("current", layer)):
        several, right, wrong = 0, 0, 0
        for rec in r462.build_records(data)[1]:
            got = [r462.SLOT_IDS.index(s) for s in r462.realised_slot_order(rec)]
            pairs = [(a, b) for i, a in enumerate(got) for b in got[i + 1:]]
            several, right = several + 1, right + sum(a < b for a, b in pairs)
            wrong += sum(a > b for a, b in pairs)
        out[name] = {"inscriptions": several, "pairs": right + wrong, "out_of_order": wrong}
    return out


# ------------------------------------------------------------------------------------------------ the committed values
def counted_or_measured(layer: dict, r490, signs: Signs) -> dict:
    """R755's counts, made on this corpus with R755's functions."""
    r755 = _load("r750_r755", "analysis/r755_counted_or_measured.py")
    r527 = _load("r750_r527_again", "analysis/r527_arithmetic_error_typology.py")
    me = types.SimpleNamespace(**globals())                          # what R755 asks of this program
    rows_ = r755.table(layer, r490, me, signs)
    known = r755.known_case(rows_)
    return {"rows": len(rows_), "known_case": known, "rest": r755.rest(rows_, known),
            "with_people": r755.with_people(layer, r490, me, signs, r527)}


def committed(raw: dict, layer: dict, r490, signs: Signs) -> dict:
    r711 = report("r711/current_corpus_reruns.json")["rows"]
    moved = {r["round"]: {k: v for k, _, v in r["moved_p_or_power"]} for r in r711}
    label = {r["round"]: r["labels_current"][0] for r in r711}
    r688, r696, r724 = (report(x) for x in ("r688/power_audit.json", "r696/stem_equations.json",
                                            "r724/theonym_positive_control.json"))
    r744, r748 = report("r744/commodity_mix_by_date.json"), report("r748/other_languages_control.json")
    r749 = report("r749/seals_of_the_nodules.json")
    r751 = report("r751/words_in_both_scripts.json")
    alike = r751["current"]["questions"]["T1 whole words"]
    asked = r751["current"]["questions"]
    alike |= {"own": round(alike["expected"] / r751["ratio"]["whole"], 2), "ratio": r751["ratio"]["whole"],
              "languages": r751["languages"], "without_the_places": asked["T1a without the three places"],
              "by_length": asked["T1 by length [found, expected]"], "last_vowel": asked["T2 but for the last vowel"],
              "two_in_a_hundred_seen_pct": round(100 * asked["planted"]["reached_with_a_share_of"]["0.02"])}
    invented = sum(r["category"] == "CONTROL" for r in r688["census_rows"])
    lap = lambda a, b: r749["overlap"].get(f"{a} {b}", r749["overlap"].get(f"{b} {a}"))
    on_seal = collections.Counter(s for t in SIX for s in r749["table"][t])
    now, before = r748["verdict"], r748["by_the_baseline"]
    again = {k: r748["r704_again"][f"the {k} corpus"] for k in ("current", "baseline")}
    early, late, greek = r744["early"], r744["late"], r748["languages"]["ell"]["result"]["samples"]
    could = [v["testable_with_same_length_comparand"] for v in r688["census"].values()]
    r475 = _load("r750_r475", "analysis/r475_numeral_scale_economy.py")
    sums = r747.written_sums(raw, r475, r490)[HT]["with_its_gaps_closed"]
    r757, r758 = report("r757/names_and_endings_again.json"), report("r758/clear_readings_alone.json")
    r759, r762 = report("r759/known_cases_in_linear_b.json"), report("r762/montecchi_as_witness.json")
    r760, seen_in_b = report("r760/words_of_one_tablet.json"), report("r760/known_cases.json")
    r761, after = report("r761/words_and_towns.json"), report("r761/after_the_run.json")
    regions = report("r763/places_by_region.json")
    r766 = report("r766/one_language_or_several.json")["local trials"]["archives"]
    r767, r768 = report("r767/two_consonants.json"), report("r768/fractions_by_goods.json")
    r769 = [y[n] for y in report("r769/trials.json")["runs"].values() for n in ("382", "64")]
    r770 = report("r770/beginnings_and_ends.json")
    r772, after772 = report("r772/scribes_and_goods.json"), report("r772/after_the_run.json")
    r773, after773 = report("r773/round_wholes.json"), report("r773/after_the_run.json")
    r774, after774 = report("r774/phaistos_disk.json"), report("r774/after_the_run.json")
    r776, r778 = report("r776/recounted.json"), report("r778/names_at_knossos.json")
    r777 = report("r777/standing_round.json")["either way"]
    r780 = report("r780/how_far_a_sign_reaches.json")
    r783 = report("r783/places_with_other_vowels.json")
    r789, r790 = report("r789/d_beside_r.json"), report("r790/signs_with_another_sound.json")
    r791 = report("r791/rare_i_and_u.json")
    r787, after787 = report("r787/entry_and_line.json"), report("r787/after_the_run.json")
    goods, above = report("r776/goods_on_one_tablet.json"), "a row without a sign takes the one above"
    r782 = _load("r782_for_r750", "analysis/r782_loanwords_and_lenders.py").table(report("r782/known_cases.json"))
    r775, after775, r781 = (report(x) for x in ("r775/sounds_inside.json", "r775/after_the_run.json",
                                                "r781/e_and_i_o_and_u.json"))
    beside = {(r["words"] // 541, r["places"]): r for r in report("r752/signs_without_a_sound.json")["by_company"]}
    knossos, pylos = ([round(100 * r[q]) for q in "WC"]
                      for r in report("r772/known_cases.json")["long_tablets"]["rows"])
    r763 = regions["known_cases"]
    trials = {region: [v["right"] for q, v in regions["for_linear_a"].items() if q.startswith(f"{region}: moved")]
              for region in ("Crete", "mainland of Greece")}
    known, r765 = report("r761/known_cases.json"), report("r765/what_sounds_can_tell.json")
    pairs, as_it_is = known["languages"]["pairs"], known["languages"]["changed"]["as it is"]
    usual = {"one language": [v["middle"][0] for v in as_it_is.values()],
             "related": [v["same family"]["middle"] for v in pairs.values()],
             "unrelated": [v["other family"]["middle"] for v in pairs.values()]}
    dealt = after["sounds_dealt_anew"]
    print_ = (ROOT / "reports" / "r757" / "held_against_the_print.tsv").read_text(encoding="utf-8").split("\n")
    pages = [line.split("\t") for line in print_ if line and line[0] != "#"][1:]
    on_seals = collections.Counter(s for t in SIX for s, n in r749["table"][t].items() for _ in range(n))
    return {
        "endings": {"samples_found": round(30 * moved["r706"][".d3_power.power"]), "samples": 30,
                    "p_linear_a": round(moved["r706"][".d2_entropy.LA name-slot types.p_less"], 2),
                    "vowel_pairs": moved["r690"][".gates.power_n_final"],
                    "vowels_p": round(moved["r690"][".gates.p1"], 2),
                    "vowels_would_be_seen_pct": round(100 * moved["r690"][".post_hoc_power_lb_strength"]),
                    "labels": [label["r690"]["verdict"], label["r706"]["labels"]["q6"]]},
        "names": {"verdict": now["verdict"], "languages": now["languages"], "families": now["families"],
                  "share_as_far_pct": round(100 * now["share_with_linear_as_z"], 1),
                  "size": [round(now["size"], 2), round(before["size"], 2)],
                  "p": [round(again[k]["largest_calibrated_p"], 3) for k in ("current", "baseline")],
                  "r704s_rule": [again[k]["r704s_rule_gives"] for k in ("current", "baseline")],
                  "p_of_the_contrast": [round(r748["contrast"][f"the {k} corpus"]["p"], 3)
                                        for k in ("current", "baseline")],
                  "greek_surplus": round(sum(x["surplus"] for x in greek) / len(greek), 3),
                  "r696": {"label": label["r696"]["verdict"], "found": r696["observed"]["matched_in_names"],
                           "by_its_made_up_words": round(r696["t2"]["expected_chance_matched"], 1)}},
        "planted_quarter_found_in": round(100 * again["current"]["power_at_that_line"]["0.25"]),
        "readings": {"could_have_passed": sum(could),
                     "cases": sum(v["denominator"] for v in r688["census"].values()) - invented, "invented": invented,
                     "passed": sum(v["passes"] for v in r688["census"].values()),
                     "passed": sum(v["passes"] for v in r688["census"].values()),
                     "gods": [r724["passed"], len(r724["controls"])]},
        "dates": {"verdict": r744["verdict"], "sign": early["mix"]["HIDE"], "late_with_it": late["mix"].get("HIDE", 0),
                  "rooms": sorted({d["spot"] for d in early["documents"] if "HIDE" in d["tokens"]}),
                  "early_and_late_sites": sorted({d["site"] for d in early["documents"]} & set(late["mix_by_site"]))},
        "sums_at_haghia_triada": dict(sums),
        "seals_of_the_six": {"each_sign_on": {t: len(r749["table"][t]) for t in SIX}, "seals": len(on_seal),
                             "seals_on_two_nodules_or_more": sum(n > 1 for n in on_seals.values()),
                             "with_more_than_one": sum(n > 1 for n in on_seal.values())},
        "again": {k: r757[k] for k in ("names_by_list", "real_names", "real_names_with_the_shared", "whole_names",
                                       "single_readings", "by_one_length", "first_test", "second_test",
                                       "favourite_last_vowel")},
        # a page with ten nodules (" to ") was read beside the 36 sides of tablets
        "held_against_the_print": {"sides": sum(len(r[1].split("; ")) for r in pages if " to " not in r[1]),
                                   "breaks_not_marked": sum(int(r[3]) for r in pages),
                                   "totals": " ".join(line[2:] for line in print_ if line[:1] == "#")},
        "corrected_since_it_was_held_against_the_print": [
            q for q in ("HT27a", "HT113") if q in report("r764/corpus_2026_12_25.json")["changed_records"]],
        "clear": {q: r758[q] for q in ("in_print", "share", "counts_all", "counts_clear")}
        | {"lists": r758["totals"]["with_a_marked_entry"]},
        "tried_on_linear_b": {"the_good_goes_on": r759["reach"]["the_good_goes_on"],
                              "lists_of_ones": [r759["lists_of_ones"][q] for q in ("of_these_name_persons",
                                                                                   "lists_of_ones")],
                              "large_amounts_came_in": {q: v["p"] for q, v in r759["directions"][
                                  "large_amounts_came_in"].items()}},
        "one_tablet": {"label": r760["decides"]["label"], **{q: r760["decides"]["last"][q] for q in (
            "alike", "pairs", "expected", "p")},
                       "missed_in_samples": {q: seen_in_b["samples"][q]["NOT_FOUND"] for q in ("Knossos", "Pylos")},
                       "missed_in_lists_of_persons": [v["NOT_FOUND"] for q, v in seen_in_b["samples"].items()
                                                      if q.endswith("names of persons only")],
                       "mycenae_and_thebes": seen_in_b["whole_archives"]["Mycenae and Thebes"]["label"]},
        "places_of_crete": {"sentence": r761["sentence"], "all_sounds": dealt["all sounds"],
                            "vowels": dealt["the vowels, inside each row of one consonant"],
                            "end_in_o": after["left_out"]["end_in_o"], "places_that_count": after["places"],
                            "with_o_apart_from_u": after["left_out"]["with_o_apart_from_u"]["towns"],
                            "languages": known["against_the_towns"]["languages"], "usual_distances": usual,
                            "persons_at_knossos": known["linear_b"]["whole"]["names of Knossos, the others"]["towns"],
                            "the_last_sign_alone": after["left_out"]["the_last_sign_alone"]["towns"]},
        "places_by_region": [{"names": r763[q]["names"], "distance": r763[q]["distance"],
                              "p": r763[q]["p, rather Crete than"]}
                             for q in ("places of Crete at Knossos", "places without a later counterpart")],
        "trial_lists_recognised": {q: [min(v), max(v)] for q, v in trials.items()},
        "with_a_for_eta": regions["later_dialect"]["places of Crete at Knossos"],
        "near_to_made_up_accounts": {q: r766[q]["NEAR"] for q in (
            *(f"Akkadian, 75% names | {front}" for front in (
                "Akkadian of scholars", "Akkadian as inflected", "Sumerian (ePSD2)", "Sumerian (Wiktionary)")),
            *(f"Hittite, 75% names | {front}" for front in (
                "Hittite (Wiktionary), in Hattic's lengths", "Hittite (Sturtevant), in Hattic's lengths", "Hattic")))},
        "two_consonants": {"sentence": r767["in_the_paper"], **{q: r767["decides"][q] for q in (
            "label", "tested", "like", "expected")}},
        "beginnings_and_ends": {"sentence": r770["in_the_paper"], "label": r770["decides"]["label"],
                                "E": r770["decides"]["E"]},
        "hands_and_goods": {"sentence": r772["in_the_paper"], "label": r772["decides"]["label"],
                            "knossos": knossos, "pylos": pylos, "small_and_large_hands": [
                                x["E"] for x in after772["small_and_large"]["the agreed hands"].values()]},
        # of 100 hidden signs of known languages [vowels, consonants] told at the first guess: ten places in a list as
        # long as Linear A's, then twice, four and eight times both
        "signs_beside_a_sign": {str(n): [round(beside[n, 10 * n][q][0]) for q in ("vowel", "consonant")]
                                for n in (1, 2, 4, 8)},
        "on_one_circle": [round(r777[q]["one entry set aside"]) for q in (
            "their sides, HT 85a and 85b as one list", "their fourteen sides")],
        "names_at_knossos": {q: r778[q] for q in ("pairs", "by_chance", "names", "looks",
                                                  "languages, spelled by a reviewer")},
        "below_a_sign": dict(zip(("measured", "people_and_animals"), r780["fractions"]["without cloth"])) | {
            "p": r780["p"]["without cloth"], "kind_goes_on": r780["shares"]["the kind goes on"],
            "words": r780["words that stand with several people by this rule"],
            "same_good": r780["the very good"]["from another good (0) to the same (1), by the size"]},
        "places_with_other_vowels": {"words": r783["pairs"]["ko-no-so"]["words"], "found_and_by_lot": [
            x["without those spelled alike"][:3] for x in r783["fair chance"].values()]},
        "recounted": {q: r776[q] for q in ("by_size", "by_names", "known_places")} | {
            "in_linear_b": r776["linear_b"]["places"]},
        "series_of_d": {"both_numbers": r789["BOTH"], "label": r789["label"], "known": {
            way: [r789["known"][0][way]["BOTH"][0], r789["known"][1][way]["BOTH"]] for way in "dl"}},
        "other_sounds": {name: [x[0] for x in r790[name]["signs by lot"]["consonants as clear as in Linear A"]]
                         for name in ("a hundred languages", "lists like Linear A")},
        "above_a_third": [r790[name]["an even bet: half below, 95 below, above a fifth, above a third"][3][0]
                          for name in ("a hundred languages", "lists like Linear A")],
        "goods_on_one_tablet": {place: x[above][:3] for some in ("linear_a", "linear_b")
                                for place, x in goods[some].items()},
        "haghia_triada_is_ahead": {place: [n for part in ("", ", without the tablets of sheep (series D)") for n in (
            goods["linear_b"][place].get(f"by how much Haghia Triada is ahead{part}", {above: []}))[above]]
            for place in ("Pylos", "Knossos")},
        "rare_i_and_u": {"as_written": r791["linear_a"]["as written"], "worst_case": r791["linear_a"]["worst case"],
                         "the_tablets": [r791["linear_b"][x]["as written"] for x in ("Knossos", "Pylos", "Thebes")],
                         "languages_as_low": [x["languages as low as the worst case"] for x in r791["known"].values()]},
        "entry_and_line": {
            "sentence": r787["in_the_paper"], "label": r787["decides"]["label"], "low": r787["decides"]["low"],
            "no_entry_split": r787["decides"]["W"],
            "whole_sides": [after787["whole sides"]["whole"][q] for q in ("q", "low", "high")]},
        "sounds_inside": {
            "sentence": r775["in_the_paper"], "labels": [r775["decides"][q]["label"] for q in ("consonants", "vowels")],
            "elsewhere": r775["beside_it"]["found only elsewhere"]["consonants"],
            "the_places_come_back": [after775["consonants"][q]["place"] for q in (
                "the habits of Haghia Triada come back there", "the same, N and Q left as they are")],
            "a_plain_vowel_follows": [after775["habit"]["all words"][q] for q in ("i, u", "a, e, o")],
            "without_the_habit": after775["vowels"]["without the places before a plain vowel"],
            "vowels_clearer": [after775["known_lists"][q]["vowels clearer than in Linear A"] for q in (
                "all sounds right", "a third wrong")]},
        "e_and_i_o_and_u": {
            "sentence": r781["in_the_paper"], "pairs": len(after775["six_places"]),
            "without_them": after775["e_and_i_o_and_u"]["without the six places"]["p"],
            "with_the_broken_words": after775["e_and_i_o_and_u"]["with the broken words"]["p"]},
        "lenders_found": r782["words, as it is, best five, all"][:2],
        "phaistos_disk": {"sentence": r774["in_the_paper"], "lost": after774["one_pair"]["lost"],
                          "words": [after774["worth"][q]["word"] for q in (
                              "our corpus", "our corpus with the two readings of 2024",
                              "J. Younger's pages, with the two readings of 2024")]},
        "round_numbers": {"sentences": [r773["texts"][f"{q}_in_the_paper"] for q in ("first", "second")],
                          "lists": r773["first"]["lists"],
                          "still_allowed_of_100": after773["first"]["main_rule"]["still_allowed_of_100"],
                          "without_the_doubtful_one": [after773["first"]["without_KH7b"][q]
                                                       for q in ("lists", "label")]},
        "fractions_by_goods": {"p": r768["linear_a"]["dry_and_liquid"]["all"]["p"], "found_in_linear_b": [
            v["found_of_100"]["as they are"] for v in r768["linear_b"].values()]},
        "later_stage_found": {q: [min(v), max(v)] for q, v in {
            "as messy as ours": [y["names, half from elsewhere, messy"]["first"] for y in r769],
            "words of the tablets, the law of Gortyn": [y["ancient"]["sisters"][
                "common words of the tablets > the law of Gortyn"]["first"] for y in r769]}.items()},
        "accounts_of_knossos": {"recognised_as_greek": r765["accounts_as_they_stand"]["Knossos"]["as it is"],
                                "sorted_lists": [v["as it is"]["recognised"] for v in
                                                 r765["greek_in_sorted_lists"].values()],
                                "by_the_consonants_alone": r765["by_the_consonants_alone"],
                                "by_the_rule_of_r761": {q: v for q, v in r765["by_the_rule_of_r761"].items()
                                                        if q.startswith(("Linear A", "Knossos"))}},
        "montecchi": {"people_and_animals": r762["people_and_animals"]["by_the_book"]["people_and_animals"],
                      "sums": {q: v for q, v in r762["sums"].items() if q.startswith(("HT 100", "HT 116", "HT 93",
                                                                                      "HT 123", "HT 131"))},
                      "with_sa_ma_da": r762["words_written_alike"]["with SA-MA-DA for SA-MA-RO"]},
        "places_in_linear_b": sorted(PLACES & linear_b("lexicon")),
        "names_of_vessels": report("r754/names_of_vessels.json")["loose"],
        "four_signs_in_both": sorted(t for t in r751["current"]["met"]["whole"] if t.count("-") == 3),
        "without_the_word": report("r753/totals_without_the_word.json"),
        "counted_or_measured": counted_or_measured(layer, r490, signs),
        "own_syllables_give": {"words_alike": alike, "names_of_the_accounts": report("r751/after_the_run.json")[
            "names_of_either_list"]["times_ratio"]},
        "seals_shared": {"*301 with ZE": round(lap("*301", "ZE"), 2),
                         "*301 with KA, KU, RO, SI": round(max(lap("*301", s) for s in ("KA", "KU", "RO", "SI")), 2)}}


def fraction_signs(layer: dict) -> dict:
    signs, sites = collections.Counter(), collections.defaultdict(set)
    for rec in layer.values():
        for g in rec.get("words") or []:
            for ch in g:
                if 0x10740 <= ord(ch) <= 0x1074F:                    # JE and DD, composed ones, come after these
                    signs[ch] += 1
                    sites[ch].add(rec["site"])
    if signs.most_common(1)[0][0] != J_SIGN:
        raise SystemExit("R750: J is not the commonest fraction sign")
    return {"different": len(signs), "sites_with_j": len(sites[J_SIGN])}


# ------------------------------------------------------------------------------------------------ the paper's sentences
def table_of_zolden(row: str) -> str:
    """One row of Zolden's own register of hypotheses, as text."""
    text = (LINEAR_B / "hypotheses.tsv").read_text(encoding="utf-8")
    return next(line for line in text.split("\n") if line.startswith(row + "\t"))


def word(n: int) -> str:
    return WORDS[n] if n < len(WORDS) else f"{n:,}"


def say(words: str, holds: bool) -> str:
    """A sentence whose words depend on a condition: marked where the condition no longer holds."""
    return words if holds else f"NOT SO ANY MORE: {words}"


def the_same(clear: dict) -> bool:
    """R758: without what is marked as doubtful the main results stay as they are: the share that can be followed, the
    word before the goods, the words of account by place, the measured goods, the vowels, the tablets that share
    words."""
    share, old, new = clear["share"], clear["counts_all"], clear["counts_clear"]
    rate = lambda x: x[0] / x[1]
    near = lambda *key: abs(rate(at(old, key)) - rate(at(new, key))) < 0.05
    at = lambda x, key: at(x[key[0]], key[1:]) if key else x
    return (round(share["all"]["can_be_followed"][1]) == round(share["clear"]["can_be_followed"][1])
            and all(x[1] - x[0] == 1 for x in (old["word_before_goods"], new["word_before_goods"]))
            and near("words_of_account", "haghia_triada") and near("words_of_account", "elsewhere")
            and new["words_of_account"]["expected_elsewhere"] > 10 * new["words_of_account"]["elsewhere"][0]
            and near("fractions", "measured_goods") and near("fractions", "people_and_animals")
            and near("vowels_first", "vowels") and near("vowels_first", "all_others")
            and near("last_vowel_e") and all(near("goods_order", x) for x in ("grain before oil", "CYP before figs",
                                                                              "figs before wine"))
            and len(old["pairs_of_tablets_with_three_words"]) == len(new["pairs_of_tablets_with_three_words"]))


def sentences(d: dict) -> list:
    """[(where in the paper, words that stand in it, their source)], in the order of the paper."""
    c, t, x, o, r, q = (d[k] for k in ("corpus", "totals", "examples", "offices", "order", "fraction_signs"))
    s, u, v, f, k = d["sealings"], d["understood"], d["sounds"], d["formula"], d["committed"]
    names, ends, again, held = k["names"], k["endings"], k["again"], k["held_against_the_print"]
    part, far, twice, on_seals = u["parts"], r["outside_haghia_triada"], d["recurring"], k["seals_of_the_six"]
    sure = r["outside_without_two_doubtful_tablets"]
    row = lambda name: f"{part[name][0]:,} | {part[name][1]}% |"
    roundel, goods, first = s["roundels_by_what_stands_on_them"], d["goods_order"], d["vowels_first"]
    kept = {n: v[n]["each_sign_keeps_its_pairs"] for n in v}
    two, whole, plain = ("as_r687", "grid"), t["whole_lists"], d["totals_by_one_plain_rule"]
    listed = lambda ts: f"{', '.join(ts[:-1])} and {ts[-1]}"
    pairs = lambda result: f"{result['consonant']['times_chance']:.1f}"
    e9, w104, add = x["HT 9 b, entries"], x["HT 104, words and whole numbers"], lambda ns: sum(map(Fraction, ns))
    with_ki = list(zip(x["HT 118, names"], x["HT 118, KI beside the names"]))
    both, exact, five = d["written_alike"], d["whole_names"], k["own_syllables_give"]["words_alike"]
    no_places, fewer = both["without_the_places"], five["without_the_places"]
    vessels = k["names_of_vessels"]["lists"]["Akkadian, 2nd millennium"]["the five"]
    greek_vessels = k["names_of_vessels"]["control"]["five_at_a_time"]
    hidden, rows_ = k["without_the_word"], d["counted_rows"]
    kinds, unnamed = k["counted_or_measured"]["known_case"], k["counted_or_measured"]["rest"]
    live = [sum(kinds["COUNTED"]["goods"][n][i] for n in ("people", "animals")) for i in (0, 1)]
    marked, scale = (k["clear"]["share"]["all"]["items"] - k["clear"]["share"]["clear"]["items"],
                     k["places_of_crete"]["usual_distances"])
    measured = kinds["MEASURED"]
    several = k["counted_or_measured"]["with_people"]
    below = {w: max(n for _, n in x) for w, x in k["below_a_sign"]["words"].items() if w not in several}
    t1, covered = hidden["current"]["T1"], hidden["design"]["controls"]["the_word_taken_for_any_other"]
    lists, single, last = again["names_by_list"], again["single_readings"], again["favourite_last_vowel"]
    real, second, one = again["real_names"], again["second_test"], again["first_test"]
    apart, half = again["by_one_length"], [one[f"{y} list, half names and half other words"] for y in ("first",
                                                                                                       "second")]
    whole_table = [n for y in ("lb", "lb2") for n in second[
        f"{y}, the whole table: seen in pct of cases, by the test's line and by the pairs' own"]]
    a_and_o = [n for y in ("lb", "lb2") for n in second[
        f"{y}, a and o alone: seen in pct of cases, by the test's line and by the pairs' own"]]
    mended = lists["first, six_entries_moved and three missed names added"]
    ones, sides, between = d["lists_of_ones"], u["by_support"], r["in_the_text_between_two_numbers"]
    bare = [d["bare_vowels"][k_] for k_ in ("haghia_triada", "elsewhere")]
    near = {q.split(" | ")[1]: v for q, v in k["near_to_made_up_accounts"].items()}
    knossos, samples = k["accounts_of_knossos"], k["accounts_of_knossos"]["by_the_rule_of_r761"]
    linear_a, alone = samples["Linear A's accounts (R761, registered)"], knossos["by_the_consonants_alone"]
    by_size, by_names, named, there = (k["recounted"][q] for q in (
        "by_size", "by_names", "known_places", "in_linear_b"))
    ro, beneath = k["names_at_knossos"], k["below_a_sign"]
    lot = k["places_with_other_vowels"]["found_and_by_lot"]
    close = [x[0] / x[1] for x in k["sounds_inside"]["a_plain_vowel_follows"]]
    rare = [100 * (x[0] + x[2]) / (x[1] + x[3]) for x in (k["rare_i_and_u"][y] for y in ("as_written", "worst_case"))]
    free = [ro["looks"]["the consonant"][1] / 100, max(ro["languages, spelled by a reviewer"].values()) / 100]
    company, ahead = k["signs_beside_a_sign"], k["haghia_triada_is_ahead"]
    enough = next((n for n, (vowels, _) in company.items() if vowels >= 80), "0")
    return [
        ("Summary", say("in about four of ten rows with a number what is counted", 37 <= rows_["pct"] <= 43), "R750"),
        ("Summary", say("On the tablets about two in three of the undamaged signs and words are numbers, signs for "
                        "goods and people, or words for totals. On the nodules, small lumps of clay with a seal "
                        "impression that make up more than half of all pieces, it is one in fifty",
                        64 <= sides["tablets"][2] <= 69
                        and 45 <= sides["nodules and other sealings"][1] / sides["nodules and other sealings"][0] <= 55
                        and c["nodules_with_text"] > c["records"] / 2), "R750, R757"),
        ("1", f"The corpus has {c['records']:,} records, roughly one for each inscribed side or piece", "R750, R757"),
        ("1", say("We held 36 sides of tablets against the printed page", held["sides"] == 36),
         "R757 (reports/r757/held_against_the_print.tsv)"),
        ("1", say("Of 551 signs none was misread and two of 189 whole numbers differed (one is corrected now), but 11 "
                  "of 84 breaks are not marked",
                  held["breaks_not_marked"] == 11 and k["corrected_since_it_was_held_against_the_print"] == ["HT27a"]
                  and all(y in held["totals"] for y in (
                      "signs misread 0 of 551", "differ 2 of 189 (HT 27a, HT 113)", "printed breaks 84, of which 11"))),
         "R757 (reports/r757/held_against_the_print.tsv)"),
        ("1", say(f"but the main results are the same without {marked} items that J. Younger marks.†",
                  the_same(k["clear"])), "R758"),
        ("1", f"comes to {u['everything_written']:,} items: numbers, single signs and words", "R747, R757"),
        ("1", f"Another {c['damaged_and_left_out']:,} items stand beside a break or hold a lost sign and are left out",
         "R750, R757"),
        ("1", f"Without the numbers there are {c['different_signs_and_words']} different ones, and "
              f"{c['of_these_once']} of these occur once", "R750, R757"),
        ("1", say("Seven in ten of all signs and words come from one place, Haghia Triada",
                  0.68 < c["from_haghia_triada"] / c["signs_and_words"] < 0.73), "R750, R757"),
        # ---------------------------------------------------------------------------------------- 2, the totals
        ("2", say(f"On the back of tablet HT 9 seven entries have the numbers {listed(e9)}. After them stands KU-RO "
                  f"with {x['HT 9 b, KU-RO']}, which is their sum",
                  len(e9) == 7 and add(e9) == Fraction(x["HT 9 b, KU-RO"])), "R750, R757"),
        ("2", say(f"{t['with_a_list']} times it closes a list that can be added up, always at Haghia Triada"
                  f". {word(t['agree_with_the_list']).capitalize()} of these totals agree with the sum within one "
                  "unit, "
                  f"{word(t['agree_with_the_list_exactly'])} of them exactly; if the totals are exchanged among the "
                  f"lists, {t['the_totals_exchanged_pct']:.0f}% agree.†", t["with_a_list_at"] == [HT]
                  and plain[1:] == [t["agree_with_the_list"], t["agree_with_the_list_exactly"]]), "R527, R757"),
        ("2", "had counted the sums before us, with ten of 28 exact", "Gurdzhi 2026"),
        ("2", say(f"Of the {word(t['with_a_list'] - t['agree_with_the_list'])} that do not agree "
                  f"{word(len(t['damaged_lists_that_do_not']))} have a damaged list.†",
                  len(t["damaged_lists_that_do_not"]) + len(whole["disagree"])
                  == t["with_a_list"] - t["agree_with_the_list"]), "R753, R757"),
        ("2", say("on HT 110 two entries make 21, and the total is 100 or more",
                  x["HT 110 a, entries and KU-RO"] == ["20", "1", "100"] and x["HT 110 a, a break after the 100"]),
         "R757"),
        ("2", say(f"In two the list is whole. On HT 118 the entries make {add(x['HT 118, names'])}, and the "
                  f"total is {x['HT 118, KU-RO and KI after it'][0]}; on HT 127 the total is too large by "
                  f"{x['HT 127 b, the total less what stands above it']}", whole["disagree"] == ["HT118", "HT127b"]),
         "R753, R757"),
        ("2", say("Five more totals, for several goods or for a list on the other side, can be checked (HT 116, HT "
                  "123+124, ZA 15 from Zakros), and all agree within one unit",
                  x["HT 123+124 a, olives and their total"] == ["187/2", "187/2"]
                  and add(x["HT 116 a, entries"]["*304"]) == add(x["HT 116 b, totals"]["*304"])
                  and add(x["HT 116 a, entries"]["OLE"]) - add(x["HT 116 b, totals"]["OLE"]) == 1
                  and add(x["ZA 15 a, entries"][:5]) == Fraction(157, 2)
                  and add([*x["ZA 15 a, entries"][5:], x["ZA 15 b, before and after KU-RO"][0]]) == 17
                  and x["ZA 15 b, before and after KU-RO"][1:] == ["78", "17"]), "R757"),
        ("2", say("On HT 131 it has 400 or more",
                  k["montecchi"]["sums"]["HT 131, PO-TO-KU-RO"]["book"].startswith("400 and a break")), "R762"),
        ("2", say("On HT 123 the numbers after KI-RO do not make the last one, which is damaged",
                  k["montecchi"]["sums"]["HT 123, the entries under KI-RO, and the KI-RO at the foot"]["book"]
                  == ["4 1/2 + 2X", "6 and a break"]), "R762"),
        ("2", say(f"On HT 122 it has {x['HT 122, PO-TO-KU-RO']}, which, as J. Younger and Montecchi reckoned, is the "
                  f"totals "
                  f"{x['HT 122, KU-RO'][0]} and {x['HT 122, KU-RO'][1]} and the "
                  f"{' '.join(x['HT 122, after the first KU-RO'])} that stands after the first of them",
                  int(x["HT 122, PO-TO-KU-RO"])
                  == sum(map(int, x["HT 122, KU-RO"] + x["HT 122, after the first KU-RO"]))), "R750"),
        ("2", say("In the edition the 7 is doubtful, and a break follows it.",
                  k["clear"]["in_print"]["PO-TO-KU-RO on HT 122"] == ["97", "units"]),
         "R758 (reports/r758/doubtful_numerals_in_print.tsv)"),
        ("2", say(f"HT 34 has {x['HT 34, before KI-RO'][0]}, {x['HT 34, before KI-RO'][1]} and then KI-RO with "
                  f"{x['HT 34, KI-RO']}",
                  int(x["HT 34, before KI-RO"][0]) - int(x["HT 34, before KI-RO"][1]) == int(x["HT 34, KI-RO"])),
         "R533, R747, R750"),
        ("2", say("HT 30 lists goods and then, after KI-RO, five of them again, none with more than before",
                  x["HT 30, the goods after KI-RO with both amounts"][0] == 5
                  and x["HT 30, the goods after KI-RO with both amounts"][1]), "R757"),
        ("2", say("stands beside three of the four words with "
                  f"{listed(x['HT 118, KI beside the names'])}, which with their own {listed(x['HT 118, names'][:3])} "
                  f"make {listed([str(int(a) + int(b)) for a, b in with_ki])} (J. T. Killen 1969, after Montecchi), "
                  f"and beside the total with {x['HT 118, KU-RO and KI after it'][1]}, the sum of the three",
                  len(x["HT 118, names"]) == 4 and all((int(a) + int(b)) % 5 == 0 for a, b in with_ki)
                  and add(x["HT 118, KI beside the names"]) == Fraction(x["HT 118, KU-RO and KI after it"][1])),
         "R757"),
        ("2", f"On HT 118 a break follows the {x['HT 118, KU-RO and KI after it'][1]}, on HT 30 one of the numbers",
         "R757"),
        ("2", say(f"In {hidden['design']['lists']} whole lists we could test {t1['cases']} first or last numbers. "
                  f"{word(t1['fit']).capitalize()} is the sum of the others but for a small fraction, on HT 12, as J. "
                  f"Younger and Montecchi had noted; chance alone gives {t1['expected']} (p = {t1['p']:.2f})",
                  [y["document"] for y in t1["found"]] == ["HT12"]), "R753"),
        ("2", say("So no such habit is shown", t1["label"] == "NOT_SHOWN"), "R753"),
        ("2", say("HT 8, which gave us the idea (E. L. Bennett 1980; Montecchi 2019), was left out",
                  "HT8" not in [y["document"] for y in t1["found"]]
                  and x["HT 8, the head of each list and what its entries make, the second without its last"]
                  == [["10", "19/2"], ["5", "5"]]), "R753, R757"),
        ("2", say(f"with the word covered it finds {word(covered['fit'])} of the "
                  f"{word(d['totals_where_the_search_looks'])} totals of KU-RO that stand where it looks",
                  covered["p"] < 0.01), "R753, R757"),
        # ------------------------------------------------------------------------------------ 2, goods and entries
        ("2", say("In about four of ten rows with a number a known sign, CYP among them, stands in the row or in the "
                  "heading over it",
                  37 <= rows_["pct"] <= 43), "R750, R757"),
        ("2", say("In about one of seven stands a sign that is not understood, such as \\*304 or DI; the others have "
                  "none, or a broken one", 13.5 <= rows_["a_sign_not_understood_pct"] <= 15.5
                  and rows_["before_the_number_in_the_others"]["a sign of the syllabary"] > 50), "R757"),
        ("2", say(f"people and animals nearly always come in whole numbers ({live[1]} of {live[0]} rows have a "
                  "fraction), grain, "
                  "oil, wine, figs, olives and CYP do not "
                  f"({measured['with_a_fraction']} of "
                  f"{measured['rows']}).†", live[1] / live[0] < 0.06 < 0.3 < measured["with_a_fraction"]
                  / measured["rows"]), "R431, R755, R757"),
        ("2", say("Cloth is in neither group: two of four rows have one.†",
                  kinds["COUNTED"]["goods"]["cloth"] == [4, 2]), "R755, R764"),
        ("2", say(f"Of the {unnamed['rows']} rows without a known sign {unnamed['with_a_fraction']} have a fraction, "
                  "and most of these probably hold something measured.†",
                  unnamed["of_these_could_be_counted"] < unnamed["with_a_fraction"] / 3), "R755, R757"),
        ("2", say("Below a sign for measured goods {} of {} have one, ".format(*beneath["measured"])
                  + f"below people and animals {word(beneath['people_and_animals'][0])} of "
                  f"{beneath['people_and_animals'][1]} (p below 0.001).†", beneath["p"] < 0.001), "R780"),
        ("2", say("So the sign above probably still tells the kind of thing, measured or counted, in two more rows of "
                  "ten, as Packard, Younger and Montecchi held", beneath["kind_goes_on"][1] > 0 and 0.17 < (
                      beneath["measured"][1] + beneath["people_and_animals"][1]) / rows_["rows_with_a_number"] < 0.23),
         "R780"),
        ("2", say("That it is the same good is not shown; in Linear B it is in half of the cases.†",
                  beneath["same_good"][1] < 0 and 0.45 < k["tried_on_linear_b"]["the_good_goes_on"][0]
                  / k["tried_on_linear_b"]["the_good_goes_on"][1] < 0.55), "R759, R780"),
        ("2", say("On four tablets of Haghia Triada small amounts of CYP, figs and, where the sign is preserved, wine "
                  "follow the total of a list of people, on two of them after the word SA-RA₂.†",
                  sorted(d["people_and_food"]["followed_by_food"]) == ["HT100", "HT27a", "HT89", "HT94a"]
                  and all(g[2:3] in ([], ["VIN"]) for g in d["people_and_food"]["followed_by_food"].values())
                  and d["people_and_food"]["after_sa_ra2"] == ["HT100", "HT94a"]), "R757"),
        ("2", say("fewer than one row in ten has all three.†", d["rows_with_all_three_pct"] < 10), "R757"),
        ("2", say(f"it does so in {r['word_first'][0]} of the {r['word_first'][1]} rows of tablets that have both and "
                  "no broken word (KU-RO, KI-RO and SA-RA₂ not counted as words), and outside Haghia Triada in all "
                  f"{far[1]} ({sure[1]}, at {word(sure[2])} sites, without two doubtful tablets).†",
                  sure[0] == sure[1] and far[0] == far[1] and r["not_word_first"] == ["HT88"]), "R750, R757"),
        ("2", say("the exception, HT 88, where a word follows the sign for figs",
                  r["not_word_first"] == ["HT88"] and x["HT 88, after the sign for figs"] == ["KI-KI-NA"]), "R750"),
        ("2", f"grain stands before oil on {goods['grain before oil'][0]} of the {goods['grain before oil'][1]} "
              f"sides of tablets that have both, CYP before figs on {goods['CYP before figs'][0]} of "
              f"{goods['CYP before figs'][1]}.†", "R449, R757"),
        ("2", say(f"{word(len(twice['pairs_with_three_or_more'])).capitalize()} pairs of tablets share three or more "
                  "words, KU-RO, KI-RO and SA-RA₂ not counted; HT 86 and 95 share six",
                  twice["pairs_with_three_or_more"] == [
                      ["HT86", "HT95", 6], ["HT10", "HT85", 4], ["HT122", "HT85", 4], ["ZA15", "ZA4", 4],
                      ["HT117", "HT87", 3], ["HT122", "HT9", 3]]), "R750"),
        ("2", say("If the words are dealt anew among the tablets of one place, seven in ten trials have no such pair, "
                  f"and none of a thousand has more than {word(twice['most_such_pairs'])}.†",
                  66 <= twice["sets_without_such_a_pair_pct"] <= 74 and twice["most_such_pairs"] < 6), "R750, R757"),
        # -------------------------------------------------------------------------------- 2, fractions and sealings
        ("2", f"The corpus has {word(q['different'])} different signs for fractions", "R750, R757"),
        ("2", say(f"HT 104 has three entries, with {w104[0][1]} and J, {w104[1][1]} and J, and {w104[2][1]}, "
                  f"and then KU-RO with {x['HT 104, KU-RO']}. The whole numbers "
                  f"make {x['HT 104, sum of the whole numbers']}, so the two signs J make one",
                  x["HT 104, J"] == 2 and len(w104) == 3
                  and int(x["HT 104, KU-RO"]) == x["HT 104, sum of the whole numbers"] + 1), "R468, R750"),
        ("2", say("On PE 1, from Petras, 72 people have 36 of a grain, and 50 or more have 26 and J: at the same share "
                  "J is ½", x["PE 1, people and grain by turns, J as 1/2"] == ["50", "53/2", "72", "36"]
                  and x["PE 1, J"]), "R743"),
        ("2", say("on HT 9 and HT 13 the totals of lists with J are off by ¾ and ½",
                  x["the total less the entries, HT 9 a and HT 13"] == ["3/4", "-1/2"]), "R757"),
        ("2", say("the first four numbers written there, 1, 1 J, 2 E and 3 E F, grow by half each time if E is ¼ and F "
                  "is ⅛", x["HT Zd 157+156, the first four numbers"] == ["1", "1 J", "2 E", "3 E F"]
                  and x["HT Zd 157+156, each against the one before"] == ["3/2", "3/2", "3/2"]), "R757"),
        ("2", say("The signs serve dry goods and liquids alike (Younger, Corazza); Linear B has a measure of its own for each.†",
                  k["fractions_by_goods"]["p"] > 0.1 and min(k["fractions_by_goods"]["found_in_linear_b"]) > 95),
         "R768"),
        ("2", say(f"Six signs, KU, KA, SI, RO, ZE and \\*301, stand alone on {sum(s['alone_on_nodules'].values())} of "
                  f"the {c['nodules_with_text']} nodules", min(s["alone_on_nodules"].values()) > s["next"][0][1] + 10),
         "R750, R757"),
        ("2", "at Haghia Triada each of the six is found with "
              f"{word(min(on_seals['each_sign_on'].values()))} or more different seals, and of the "
              f"{on_seals['seals_on_two_nodules_or_more']} seals that stand on two or more such nodules "
              f"{on_seals['with_more_than_one']} are found with more than one of the signs.†", "R749, R757"),
        ("2", say("\\*301 and ZE stand mostly under other seals than KA, KU, RO and SI",
                  k["seals_shared"]["*301 with ZE"] > 0.5 and k["seals_shared"]["*301 with KA, KU, RO, SI"] < 0.1),
         "R749"),
        # they agree on HT Wc 3024 and GO Wc 1, perhaps on ZA Wc 2; not on one from Malia and one from Phaistos
        ("2", "On the few that also have a numeral the two do not always seem to agree", "Anastasiadou 2025"),
        ("2", f"On {sum(roundel.values()) - roundel['other']} of {sum(roundel.values())} discs stands a sign for "
              "goods, animals, people or vessels, on the others mostly one that is not understood",
         "R473, R750, R757"),
        ("2", f"J, the commonest fraction sign, stands at {word(q['sites_with_j'])} of them", "R541, R750"),
        ("2", say(f"stand on {o['haghia_triada'][0]} of the {o['haghia_triada'][1]} sides of tablets with a number "
                  f"from Haghia Triada, and on {word(o['elsewhere'][0])} of {o['elsewhere'][1]} from elsewhere: ZA 15, "
                  "and PH(?) 31, whose find place is not known and which Schoep, Younger and Montecchi give to Haghia "
                  "Triada", o["elsewhere_which"] == ["PH(?)31a", "ZA15b"]),
         "R547, R750, R757"),
        ("2", say("there would be some 35.†",
                  34.5 <= o["expected_elsewhere"] <= 35.5
                  and round(o["expected_by_the_length_of_the_side"]) == 33), "R547, R757"),
        ("2", say(f"{o['elsewhere_of_the_same_date'][1]} of the sides from elsewhere carry the same label of date as "
                  "the tablets of Haghia Triada (LM IB, the phase that ends about 1450 BC), and "
                  f"{word(o['elsewhere_of_the_same_date'][0])} of these has such a word, where "
                  f"{round(o['expected_of_the_same_date'])} would be expected.†",
                  o["date_of_haghia_triadas_tablets"][0] == "LMIB"), "R547, R744, R757"),
        ("2", "at Haghia Triada {:.0%} of the different words on tablets begin with a sign for a bare vowel, elsewhere "
              "{:.0%}, as R. J. Firth (2016) had found.†".format(*(a / n for a, n in bare)), "R545, R757"),
        # ------------------------------------------------------------------------------------------- 3, the table
        ("3", f"| Numbers | {row('numbers')}", "R747, R757"),
        ("3", f"| Signs for goods, animals, people and vessels | {row('goods_and_people')}", "R747, R750, R757"),
        ("3", f"| KU-RO and PO-TO-KU-RO | {row('words_for_totals')}", "R747"),
        ("3", say(f"| Possible names of places that Linear B has too, none read for certain | {row('places')}",
                  k["places_in_linear_b"] == ["PA-I-TO", "SE-TO-I-JA", "SU-KI-RI-TA"]), "R466, R750"),
        ("3", say("| Words with a customary reading that is not proved: KI-RO, JA-SA-SA-RA-ME and a few others | "
                  f"{row('read_by_habit')}", {"KI-RO", "JA-SA-SA-RA-ME"} < set(u["read_by_habit"])), "R747, R750"),
        ("3",
         f"| The six signs on nodules, roundels and other sealings, meaning unknown | {row('six_signs_on_sealings')}",
         "R750"),
        ("3", "| Signs and words of which only the kind can be guessed: headings such as SA-RA₂, signs before numbers "
              f"such as \\*304, parts of the libation formula | {row('kind_suggested')}", "R747, R750, R757"),
        ("3", f"| Words in signs of known sound, not understood ({u['words_not_read']['different']} different ones) | "
              f"{row('words_not_read')}", "R747, R757"),
        ("3", "| Other signs and words, not understood: single signs, and words with a sign that has only a number | "
              f"{row('nothing_known')}", "R747, R757"),
        ("3", f"The first three rows are what can be followed: {u['can_be_followed'][0]:,} of "
              f"{u['everything_written']:,} items, {u['can_be_followed'][1]}%. (It is "
              f"{u['if_what_is_damaged_counts_too'][2]}% too with what stands beside a break.) On the "
              f"tablets it is {sides['tablets'][2]}%, on nodules and other sealings "
              f"{sides['nodules and other sealings'][2]}%, on roundels {sides['roundels'][2]}%", "R747, R750, R757"),
        ("3", say(f"Most of the {u['can_be_followed'][0]:,} are numbers; without the numbers it is "
                  f"{u['without_the_numbers'][2]}%",
                  u["numbers_among_them_pct"] > 55), "R747, R750, R757"),
        ("3", f"{d['fractions_among_the_numbers']['fractions']} of the numbers are fractions, and only the "
              f"{d['fractions_among_the_numbers']['j_alone']} that are J alone have a value that a total bears out",
         "R757"),
        ("3", say("Two words are understood, KU-RO and PO-TO-KU-RO, though only one tablet bears the second out.",
                  x["PO-TO-KU-RO stands on"] == ["HT 122", "HT 131"]), "R466, R750, R757"),
        ("4", say("None of the three names written alike in both scripts is free of doubt",
                  len(k["places_in_linear_b"]) == 3), "R750, R757"),
        # ------------------------------------------------------------------------------------------- 4, the sounds
        ("4", "five times as many parallels among the names of the Knossos tablets as with shuffled sounds (15 to 3; "
              "Tsirkas found the same); among the words of the mainland it has not clearly more", "Packard 1974"),
        ("4", "in Linear B *ja* mostly follows a sign in *-i* (62 of 100 places), in Linear A no more often than by "
              "chance (14 of 56; so Packard, and again M. Vrancianu 2026)", "Vrancianu 2026"),
        ("4", say("Linear A hardly ever writes *i* or *u* before another vowel ({:.0f} of 100 places; the Greek of the "
                  "tablets {:.0f} to {:.0f}); that excludes no language, since signs such as RA₂ may hide it.†".format(
                      rare[0], *(f(k["rare_i_and_u"]["the_tablets"]) for f in (min, max))),
                  4 * rare[0] < min(k["rare_i_and_u"]["the_tablets"]) < rare[1]
                  and min(k["rare_i_and_u"]["languages_as_low"]) > 10), "R791"),
        ("4", k["sounds_inside"]["sentence"], "R775"),
        ("4", say("In words found only outside Haghia Triada the consonants do not show this, but they prefer the same "
                  "places in the word as there (*n* seldom first, *q* often).†", k["sounds_inside"]["elsewhere"] > 0.05
                  and max(k["sounds_inside"]["the_places_come_back"]) < 0.01), "R775"),
        ("4", say("They rest on one habit, which KLaci (2026) had seen: as in Linear B, a plain vowel seldom follows "
                  "*-i* or *-u*, more often *-a* (PA-I-TO).†", close[0] * 4 < close[1]
                  and k["sounds_inside"]["without_the_habit"] > 0.05), "R775"),
        ("4", say("The vowels show more weakly than the right ones do in "
                  f"{k['sounds_inside']['vowels_clearer'][0]:.0f} of 100 lists of known languages.†",
                  k["sounds_inside"]["vowels_clearer"][0] > 90), "R775"),
        ("4", k["e_and_i_o_and_u"]["sentence"], "R781"),
        ("2", k["entry_and_line"]["sentence"], "R787"),
        ("2", say("How much care is open: our line for a clear answer, 25, was only just reached, sides without damage do "
                  "not show it alone, and four of ten line ends split an entry (Montecchi).†",
                  0.25 < k["entry_and_line"]["low"] < 0.26 and k["entry_and_line"]["whole_sides"][1] == 0
                  and 0.35 < 1 - k["entry_and_line"]["no_entry_split"] < 0.45), "R787"),
        ("4", say("If its language is like known ones, Linear B's sounds are unlikely to group a third of the signs or "
                  "more wrongly; a tenth or a fifth is possible. That a whole group has another sound would not "
                  "show.†", max(k["above_a_third"]) < 20 and all(
                      max(x[3:]) < 5 and x[3] < x[0] / 10 and x[2] > 5 for x in k["other_sounds"].values())), "R790"),
        ("4", say("M. Lejeune (1958) took one such group, the signs with *d*, for a Minoan *l* of some sort; Packard "
                  "doubted it. Hardly a plain *l* alone: beside *r* and *t* they behave as *d* often does in known "
                  "languages, and *l* hardly ever.†",
                  k["series_of_d"]["both_numbers"] and k["series_of_d"]["label"] == "NO_L"
                  and min(k["series_of_d"]["known"]["d"]) > 40 and max(k["series_of_d"]["known"]["l"]) < 5), "R789"),
        ("2", say("Tablets at Haghia Triada are more mixed than at Knossos, and perhaps than at Pylos: two entries on "
                  "one tablet are of different goods in {} of 100 cases, at Pylos in {}, at Knossos in {}, if a row "
                  "without a sign goes with the one above (Schoep and Correll had seen it).†".format(*(
                      k["goods_on_one_tablet"][x][0] for x in ("Haghia Triada", "Pylos", "Knossos"))),
                  min(ahead["Knossos"][1::3]) > 0 and ahead["Pylos"][1] <= 0 < ahead["Pylos"][0]), "R776"),
        ("4", say(f"But this hangs on {word(k['e_and_i_o_and_u']['pairs'])} plain vowels after *-o*; with the broken "
                  f"words p is {k['e_and_i_o_and_u']['with_the_broken_words']:.2f}.†",
                  k["e_and_i_o_and_u"]["without_them"] > 0.05 < k["e_and_i_o_and_u"]["with_the_broken_words"]), "R781"),
        ("Summary", say("Linear A's own words support the consonants that Linear B gives the signs, the vowels only in "
                        "part.",
                        k["sounds_inside"]["labels"] == ["HOLD", "HOLD"]
                        and k["sounds_inside"]["vowels_clearer"][0] > 90), "R775"),
        ("4", say(f"{word(len(both['found'])).capitalize()} words of three or more signs are written alike in the two "
                  "scripts, among them KI-DA-RO, DA-I-PI-TA and three names of places. If the consonants of the signs "
                  "are exchanged at random and the vowels kept, it is "
                  f"{word(round(both['mean_of_the_sets']))} (p below 0.001; without the places it is "
                  f"{word(no_places['found'])} against {word(round(no_places['mean_of_the_sets']))}).†",
                  both["p"] < 0.001 and no_places["p"] < 0.005
                  and {"KI-DA-RO", "DA-I-PI-TA", *k["places_in_linear_b"]} <= set(both["found"])), "R683, R750, R757"),
        ("4", say("The signs that are plain vowels in Linear B stand at the beginning of a word in "
                  f"{first['all']['vowels'][0]} of {first['all']['vowels'][1]} places, the other signs in "
                  f"{first['all']['all_others'][0]} of {first['all']['all_others'][1]:,}, as is to be expected "
                  "where the other signs stand for a consonant with a vowel.†",
                  first["all"]["vowel_signs"] == 5), "R640, R757"),
        ("4", say("Five common signs taken at random reach this in fewer than one of a thousand trials.†",
                  first["all"]["p"] < 0.001), "R640, R757"),
        ("4", say("Words that differ in one sign only, such as A-KA-RA and A-KA-RU, share its consonant "
                  f"{pairs(kept['linear_a'])} times as often as by chance: not quite shown "
                  f"(p = {kept['linear_a']['consonant']['p']:.3f});†",
                  0.005 < kept["linear_a"]["consonant"]["p"] < 0.02
                  and all(v["linear_a"][z]["times_chance"] > kept["linear_a"]["consonant"]["times_chance"] + 0.1
                          for z in two)), "R687, R750"),
        # ----------------------------------------------------------------------------------- 4, words and names
        ("4", say("Words made of Linear A's common syllables would be met about "
                  f"{word(round(five['expected']))} times, by our estimate from {five['languages']} other languages",
                  five["linear_a"] == len(both["found"])), "R751"),
        ("4", say(f"by the rule fixed beforehand {word(five['linear_a'])} is not clearly more (p = {five['p']:.3f})",
                  five["label"] == "NOT_SHOWN"), "R751"),
        ("4", f"if two words in a hundred were shared, it would show this in {five['two_in_a_hundred_seen_pct']}% of "
              "cases", "R751"),
        ("4", say(f"Of the {word(five['by_length']['3 signs'][0])} words of three signs chance gives about "
                  f"{word(round(five['by_length']['3 signs'][1]))}; of the {word(five['by_length']['4 signs'][0])} of "
                  f"four signs, {listed(k['four_signs_in_both'])}, hardly any ({five['by_length']['4 signs'][1]} to "
                  f"{apart['4 signs']['expected']:.1f}), as Zolden had found, so that these three are probably the "
                  "same words, if their doubtful signs are read rightly.†",
                  sum(y[0] for y in five["by_length"].values()) == five["linear_a"] and apart["4 signs"]["p"] < 0.01
                  and apart["3 signs"]["p"] > 0.05 and apart["4 signs"]["found"] == sorted(k["four_signs_in_both"])),
         "R751, R757"),
        ("4", k["places_of_crete"]["sentence"], "R761"),
        ("4", say("Two lists of one language lie at about 250, of related ones at 1,300 to 1,600, of unrelated ones at "
                  "about 2,200",
                  [round(min(v), -2) for v in scale.values()] == [200, 1300, 2200]
                  and [round(max(v), -2) for v in scale.values()] == [300, 1600, 2200]), "R761"),
        ("4", f"With *o* apart from *u* the distance is {k['places_of_crete']['with_o_apart_from_u']}.†", "R761"),
        ("4", say("the names of persons at Knossos that are not surely Greek have it too (distance "
                  f"{k['places_of_crete']['persons_at_knossos']})", k["places_of_crete"]["persons_at_knossos"] < 250),
         "R761"),
        ("4", say(f"none of {k['places_of_crete']['all_sounds']['deals']:,} trials comes as near, and if only the "
                  "vowels are dealt anew inside each row of one consonant, one in 700 "
                  f"(p = {k['places_of_crete']['vowels']['p']:.4f}).†",
                  k["places_of_crete"]["all_sounds"]["as_near_as_it_is"] == 0
                  and 650 <= 1 / k["places_of_crete"]["vowels"]["p"] <= 750), "R761"),
        ("4", say("In the last sign the two lists are as unlike as unrelated languages: "
                  "{} of {} places end in *-o* (two more are counted here), and {} of {} words.†".format(
                      *k["places_of_crete"]["end_in_o"]["names of the places"],
                      *k["places_of_crete"]["end_in_o"]["words of the accounts"]),
                  k["places_of_crete"]["the_last_sign_alone"] > 2000
                  and k["places_of_crete"]["end_in_o"]["names of the places"][1]
                  == k["places_of_crete"]["places_that_count"] + 2), "R761"),
        ("4", say("These {} names are nearer to those of Cretan places in Greek and Roman sources than to mainland ones "
                  "(distance {} against {}, p = {:.4f}).†".format(*(
                      v for x in k["places_by_region"][:1] for v in (
                          x["names"], x["distance"]["Crete"], x["distance"]["mainland of Greece"],
                          x["p"]["mainland of Greece"]))),
                  all(x["p"]["mainland of Greece"] < 0.01 for x in k["places_by_region"])), "R763"),
        ("4", say(f"with *a* for every eta of the mainland p is {k['with_a_for_eta']['p']:.3f}.†",
                  0.01 < k["with_a_for_eta"]["p"] < 0.05), "R763"),
        ("4", say("Names of the west coast of Asia Minor may be as near ({}, p = {:.2f}).†".format(
                      k["places_by_region"][0]["distance"]["west coast of Asia Minor"],
                      k["places_by_region"][0]["p"]["west coast of Asia Minor"]),
                  k["places_by_region"][0]["p"]["west coast of Asia Minor"] > 0.05), "R763"),
        ("4", say(f"Greek in only {knossos['recognised_as_greek']['recognised']} of 100 samples of the accounts of "
                  "Knossos; names hide it.†",
                  set(knossos["sorted_lists"]) == {100} and knossos["recognised_as_greek"]["recognised"] < 20), "R765"),
        ("4", say("The samples lie at {} to {} from Greek words, Linear A's accounts at {:,}.†".format(
                      samples["Knossos, as they stand"]["Greek words"][0],
                      samples["Knossos, as they stand"]["Greek words"][2], linear_a["Greek words"]),
                  all(v["as far from Greek as Linear A"] == 0 and v["Greek words"][2] < linear_a["Greek words"]
                      for q, v in samples.items() if q.endswith(("they stand", "misread", "three lists")))),
         "R761, R765"),
        ("4", say("By the consonants alone it is {} to {} against {}.†".format(
                      *(str(x).replace("-", "−") for x in alone["Knossos, as they stand"]["Greek words"][::2]),
                      alone["Linear A's accounts (R761, after its run)"]["Greek words"]),
                  all(alone[f"Linear A's accounts{a}"][q] > alone[f"Knossos, as they stand{b}"][q][2]
                      for a, b in ((" (R761, after its run)", ""), ("; w, j, q, d and z levelled",) * 2)
                      for q in ("Greek words", "Greek names"))), "R761, R765"),
        ("4", k["two_consonants"]["sentence"], "R767"),
        ("4", say("The words may hold few or none, or write them otherwise (so D. Bourdeau and N. Correll 2026), or "
                  "some vowels are misread.",
                  k["two_consonants"]["label"] == "OPEN"
                  and k["two_consonants"]["expected"] > k["two_consonants"]["like"] / 2), "R767"),
        ("4", say("With A-TI-KA, on a roundel from Zakros whose division into words is disputed, or SA-MA-DA, which "
                  "Montecchi thinks possible on HT 88, it would be "
                  f"{word(single['with A-TI-KA']['words'])} (p = {single['with A-TI-KA']['p']:.3f} and "
                  f"{k['montecchi']['with_sa_ma_da']['p']:.3f}); without PA-I-TO "
                  f"{word(single['without PA-I-TO']['words'])} "
                  f"(p = {single['without PA-I-TO']['p']:.2f});†",
                  single["as_registered"]["words"] == five["linear_a"]),
         "R751, R757"),
        ("4", say(f"without all three places {word(fewer['linear_a'])} (p = {fewer['p']:.2f})",
                  fewer["label"] == "NOT_SHOWN"), "R751"),
        ("4", say(f"Another {five['last_vowel']['linear_a']} words agree in all but the last vowel",
                  five["last_vowel"]["label"] == "NOT_SHOWN"), "R751"),
        ("4", f"chance gives about {round(five['last_vowel']['expected'])} (p = {five['last_vowel']['p']:.2f})", "R751"),
        ("4", say(f"{word(len(ro['pairs']['in_r']))} words in *-re*, *-ru*, *-ra* or *-ri* stand at Knossos with *-ro*, such "
                  f"as DI-DE-RU and *di-de-ro*, where chance gives {word(round(ro['by_chance']['beginnings kept'][0]))}; "
                  "the other consonants show nothing.†", "DI-DE-RU" in ro["pairs"]["in_r"]
                  and len(ro["pairs"]["others"]) < ro["by_chance"]["beginnings kept"][1]), "R778"),
        ("4", say("Seven of the nine are persons there", (ro["names"]["in_r"], len(ro["pairs"]["in_r"])) == (7, 9)), "R778"),
        ("4", say("so that this is only a lead (p = {:.3f} to {:.2f})".format(*free), free[1] > 0.01), "R778"),
        ("4", say(f"{word(len(exact['whole']))} of the {word(len(both['found']))} in the accounts "
                  "and among the names of Linear B, where chance gives about "
                  f"{word(round(again['whole_names']['all_rules']['expected']))} "
                  f"(p = {again['whole_names']['all_rules']['p']:.3f});†",
                  again["whole_names"]["all_rules"]["found"] == exact["whole"]), "R696, R750, R751, R757"),
        ("4", say(f"(without them {word(len(again['whole_names']['the_first_rules']['found']))}, "
                  f"p = {again['whole_names']['the_first_rules']['p']:.2f}).†", set(exact["whole"])
                  - set(again["whole_names"]["the_first_rules"]["found"]) == {"DA-I-PI-TA", "KI-DA-RO"}), "R757"),
        ("4", say("found six, by chance 0.7 (p = 0.0002)",
                  "p=0.0002" in table_of_zolden("onomasticon_confirmatory_damos")), "Zolden 2026"),
        ("4", say("By either of two digital lists of names they do, and by the first the common words of "
                  f"{names['languages']} other languages hardly ever do so as clearly ({names['share_as_far_pct']}% of the "
                  "samples; R748)",
                  names["verdict"] == "OTHER_LANGUAGES_DO_NOT_LEAN" and lists["second, as_printed"]["p"] < 0.01),
         "R748, R757"),
        ("4", say("those found only at Knossos are not like those of Pylos by its measure, nor the other way "
                  "round.†",
                  not any(y["p_below_0.01"] for y in real.values())), "R757"),
        ("4", say(f"if they count as other words, p rises from {names['p'][0]} to "
                  f"{lists['first, six_entries_moved']['p']:.2f}, by the second list from "
                  f"{lists['second, as_printed']['p']:.3f} to {lists['second, six_entries_moved']['p']:.2f}.†",
                  abs(lists["first, as_printed"]["p"] - names["p"][0]) < 0.005 and mended["p"] > 0.01
                  and min(lists[f"{y}, six_entries_moved"]["p"] for y in ("first", "second")) > 0.01),
         "R704, R748, R757"),
        # ------------------------------------------------------------------------------------------ 4, the endings
        ("4", say(f"this shows in {one['first list, names'][0]} of {one['first list, names'][1]} samples "
                  f"({one['second list, names'][0]} with the second list), and in "
                  f"{one['first list, names, 10% of the signs misread'][0]} "
                  f"({one['second list, names, 10% of the signs misread'][0]}) if a tenth of the signs are misread on "
                  f"purpose; in Linear A it does not show (p = {one['linear_a']:.2f}).†", one["linear_a"] > 0.05
                  and one["second list, names"][0] >= 0.85 * one["second list, names"][1]), "R706, R757"),
        ("4", say("among as many of Linear B's other words it shows in "
                  f"{word(one['first list, other words'][0])} of {one['first list, other words'][1]}, and if half of "
                  f"the words are names in {half[0][0]}.†", one["second list, other words"]
                  == one["first list, other words"] and half[0] == half[1]), "R757"),
        ("4", say(f"no pair of vowels is preferred ({second['pairs']} pairs of words, {second['of_two_signs']} of "
                  f"them of two signs, p = {second['p']:.2f}).†", second["p"] > 0.2 and ends["vowels_p"] > 0.2
                  and second["pairs"] == ends["vowel_pairs"]), "R690, R711, R757"),
        ("4", say("this count would have shown it in about nine of ten cases, and Linear B's preference for *a* and *o* "
                  "alone in four to six of ten, if the vowels of the signs are those of Linear B.†",
                  85 <= min(whole_table) and max(whole_table) <= 98 and 36 <= min(a_and_o) and max(a_and_o) <= 63),
         "R757"),
        ("4", say("So the words in the accounts do not end as the names of persons in Linear B do",
                  ends["labels"] == ["ORTHOGRAPHIC_VARIATION_FAVOURED", "Q6_GENRE_ROBUST"]), "R690, R706"),
        ("4", say("a quarter of those with three or more signs end in a sign that is read with *e*, which has only "
                  f"{d['last_vowels']['linear_a_e'][3]}% of the other places in them.†",
                  24 <= d["last_vowels"]["linear_a_e"][2] <= 26 and last["linear_a"][1] == "E"
                  and last["linear_a_by_the_ratio"][1] == "E"), "R461, R510, R757"),
        ("4", say(f"That need not be unusual: one last vowel stands out as much in {last['as_much_or_more']} of "
                  f"{last['languages']} other languages by one way of counting, in "
                  f"{last['as_much_or_more_by_the_ratio']} by another.†",
                  last["as_much_or_more"] > last["languages"] / 2), "R757"),
        *(("2", sentence, "R773") for sentence in k["round_numbers"]["sentences"]),
        ("2", say("But one of the four is doubtful, and without it this would be open; up to half of such lists may still "
                  "be divided wholes.†", k["round_numbers"]["without_the_doubtful_one"] == [3, "OPEN"]
                  and k["round_numbers"]["lists"] == 4 and 40 < k["round_numbers"]["still_allowed_of_100"] <= 50), "R773"),
        ("2", k["hands_and_goods"]["sentence"], "R772"),
        ("2", say("Whether each kept to certain goods is open.",
                  k["hands_and_goods"]["label"] in ("HANGS_ON_TWO_HANDS", "OPEN")), "R772"),
        ("2", "On like tablets it is {} and {} at Knossos, {} and {} at Pylos (R772).".format(
            *k["hands_and_goods"]["knossos"], *k["hands_and_goods"]["pylos"]), "R772"),
        ("2", say("The likeness lies mostly in hands with two tablets;†",
                  k["hands_and_goods"]["small_and_large_hands"][0] > 0.6
                  and k["hands_and_goods"]["small_and_large_hands"][1] < 0.2), "R772"),
        ("2", "suspects after Schoep 2002 that only hand 9 specialised, in people", "R772"),
        # ------------------------------------------------------------------------- 4, vessels, places, the formula
        ("4", say(f"{word(vessels['fit'])} of the {word(vessels['of'])} find a match among a hundred Akkadian words "
                  "that a dictionary explains by a vessel, but a hundred other Akkadian nouns match "
                  f"{vessels['other_nouns_expected']:.1f} of them.†", vessels["entries"] == 100), "R754"),
        ("4", say("Linear B's own names of vessels, taken five at a time, would not be recognised as Greek in this way "
                  "either", greek_vessels["both_p_at_0.01_or_less"] == 0), "R754"),
        ("4", say("KA-PA, which heads four lists at Haghia Triada", x["KA-PA at the head of"] == 4), "R757"),
        ("4", say(f"{word(lot[0][0]).capitalize()} more places have a word with the same consonants but other vowels, "
                  "such as KU-NI-SU beside *ko-no-so* (Knossos); words made up by lot give about "
                  f"{word(round(sum(mean for _, mean, _ in lot) / len(lot)))}.†",
                  k["places_with_other_vowels"]["words"] == ["ku-ni-su"] and min(p for _, _, p in lot) > .05), "R783"),
        ("2", say("On tablets with a written total the lists mostly run from large to small amounts (the earlier of two "
                  "is the larger in {} of 100 pairs, on the other tablets of Haghia Triada in {}; so D. Bourdeau 2026): "
                  "perhaps they were put in order first, from other notes or one survey.†".format(
                      *(by_size[q]["larger first, of 100 pairs"] for q in ("with a written total", "without"))),
                  by_size["with a written total"]["p"] < 0.01 and by_size["the same by tablets"]["p"] < 0.01
                  and by_size["without"]["p"] > 0.1), "R776"),
        ("2", say("For lists of names alone the difference is not shown ({} and {}; too few lists).†".format(
                      *(by_names["names"][q]["larger first, of 100 pairs"] for q in (
                          "with a written total", "without"))),
                  min(by_names["names"][q]["p"] for q in ("with and without a total", "the same by tablets")) > 0.05
                  and by_names["draws of as few lists from all that show the difference, of 100"] < 50), "R776"),
        ("4", say(f"{word(len(named['names among them']))} of the {named['words of the accounts']} different words of the "
                  f"accounts are ({', '.join(named['names among them']).upper()}), where as many words of the tablets of "
                  f"Knossos hold {there['names, on average']} (so G. Goi 2026).†",
                  10 * len(named["names among them"]) < there["middle 95 of 100"][0]), "R776"),
        ("Summary", say("hardly any of them is such a name",
                        50 * len(named["names among them"]) < named["words of the accounts"]), "R776"),
        ("4", f"{f['digital_text']['inscriptions']} inscriptions have two or more of these parts, and of the "
              f"{f['digital_text']['pairs']} pairs of parts none stands in the wrong order (on IO Za 9 the two have no "
              "order).†"
              if not f["digital_text"]["out_of_order"] else "NOT SO ANY MORE", "R462, R757"),
        ("4", say(f"{word(f['current']['inscriptions'])} inscriptions with {f['current']['pairs']} pairs are left, "
                  "again without an exception.†", not f["current"]["out_of_order"]), "R745, R757"),
        ("4", say("the forms of JA-DI-KI-TU, often taken for Mount Dikte (Davis 2025, after M. Valério)",
                  len(x["the forms of JA-DI-KI-TU"]) == 5), "R462, R757"),
        ("4", say("No reading of an unread word has passed a test of ours", k["readings"]["passed"] == 0),
         "R508, R517, R518, R519, R688"),
        ("4", f"of the {k['readings']['cases']} cases that we tried only {word(k['readings']['could_have_passed'])} "
              "could have passed at all", "R688"),
        ("4", f"lets only {word(k['readings']['gods'][0])} of {word(k['readings']['gods'][1])} gods pass", "R724"),
        # ---------------------------------------------------------------------------------- 5, what is not known
        ("5", say("A count of sounds cannot tell whether the inscriptions on vessels are in the language of the "
                  "accounts, since in trials another language of the same land lies nearly as near.†",
                  min(near["Sumerian (ePSD2)"], near["Sumerian (Wiktionary)"]) > 0.65 * near["Akkadian of scholars"]
                  and near["Hittite (Wiktionary), in Hattic's lengths"] < near["Hattic"] + 5
                  and near["Hittite (Sturtevant), in Hattic's lengths"] < near["Hattic"] + 10), "R766"),
        ("5", say("Nor could it tell whether later Eteocretan inscriptions continue Linear A's language.†",
                  all(v[1] < 10 for v in k["later_stage_found"].values())), "R769"),
        ("5", say("Nor whether this lent Greek its pre-Greek words: known lenders are found in {:.0f} to {:.0f} of 100 "
                  "cases.†".format(*k["lenders_found"]), max(k["lenders_found"]) < 70), "R782"),
        ("5", k["beginnings_and_ends"]["sentence"].removeprefix("; "), "R770"),
        ("5", k["phaistos_disk"]["sentence"], "R774"),
        ("5", say("But the test hangs on two readings of Linear A that, as Davis notes, the supplement of 2024 gave up; "
                  "without them it decides nothing.† The 94% are the Disk's pairs of signs found in Linear A once its "
                  "unread signs were matched to fit", k["phaistos_disk"]["words"] == ["for", "neither", "neither"]
                  and k["phaistos_disk"]["lost"] == ["ma-ra2", "ti-ra2"]), "R774"),
        ("5", say("Prefixes, articles or frequent name parts would explain it.",
                  k["beginnings_and_ends"]["label"] in ("OPEN", "FEW_BEGINNINGS") and k["beginnings_and_ends"]["E"] > 0),
         "R770"),
        ("5", "their endings speak against Greek, and against any language whose names would show endings as regular "
              "in this script", "R690, R706"),
        ("5", f"{word(len(several)).capitalize()} of them stand with "
              f"{word(min(n for y in several.values() for _, n, _ in y['people']))} to "
              f"{max(n for y in several.values() for _, n, _ in y['people'])} people, so that none is simply the name of the "
              "one person counted.†",
         "R755, R757"),
        ("5", f"Below a sign for people {word(len(below))} more probably stand with {word(min(below.values()))} to "
              f"{max(below.values())}.†", "R780"),
        ("5", f"in Linear B {k['tried_on_linear_b']['lists_of_ones'][0]} of "
              f"{k['tried_on_linear_b']['lists_of_ones'][1]} such lists name persons.†", "R759"),
        ("5", say("But in Linear B small amounts do not tell the direction: a line that works at Knossos fails at "
                  "Pylos.†",
                  k["tried_on_linear_b"]["large_amounts_came_in"]["Knossos"] < 0.01
                  and k["tried_on_linear_b"]["large_amounts_came_in"]["Pylos"] > 0.1), "R759"),
        ("5", say(f"At Haghia Triada there are {word(ones['at_haghia_triada'])} such lists with five entries or more, "
                  f"and KU-RO closes {word(len(ones['closed_with_the_number_of_the_entries']))} of them with the "
                  "number of the entries: those under KI-RO, for Uchitel and Montecchi lists of missing people.†",
                  [y[0] for y in ones["lists"] if y[1] != HT] == ["PH(?)31a"]
                  and [y[0] for y in ones["lists"] if y[4]] == ones["closed_with_the_number_of_the_entries"]), "R757"),
        ("5", "with each list shuffled a circle fits as well in {} to {} of 100 cases: too few lists to decide.†".format(
            *k["on_one_circle"]), "R777"),
        ("5", "The first tells few signs even in Linear B", "R752"),
        ("5", say(f"A fourth, by the signs beside them, needs at least {word(int(enough))} times the text.†",
                  enough != "0" and company[enough][1] < 80), "R752"),
        ("5", say("Early and late tablets differ above all in one sign, \\*180, which stands only on early ones, in "
                  "two rooms", len(k["dates"]["rooms"]) == 2 and not k["dates"]["late_with_it"]
                  and k["dates"]["verdict"] == "DIFFERENCE_CONFOUNDED"), "R744"),
        ("5", say("But no site has signs for goods on tablets of both times", not k["dates"]["early_and_late_sites"]),
         "R744"),
        ("5", "We found neither, but have no known case for either search", "R520, R522"),
        ("Works cited", f"(the lists of the {names['languages']}, the {last['languages']}, the "
                        f"{k['places_of_crete']['languages']} and the {five['languages']} languages)",
         "R748, R751, R757, R761"),
    ]


def all_three(layer: dict, r490, signs: Signs) -> float:
    """The share, in per cent, of the rows with a number that have a word, a known sign and the number."""
    got = [(row, sign, where) for rec in layer.values() if rec["support"] in TABLETS
           for _, row, sign, where in counted(rec, r490, signs)]
    return round(100 * sum(where == "row" and any(map(signs.word, row)) for row, _, where in got) / len(got), 1)


def where_the_search_looks(raw: dict, r753, r527) -> int:
    """How many of the numbers that R753's control tests, with the word KU-RO covered, are KU-RO's own."""
    some = r753.faces(raw, r527)
    own = {x["document"]: x["numbers"][-1] for x in r753.lists(some)[1]}
    masked = r753.lists([f for f in some if f[0] in {n for n, _, read, _ in some if any(r["total"] for r in read)}],
                        masked=True)[0]
    return sum(which == "END" and own.get(x["document"]) == number
               for x, which, number, *_ in r753.heads_and_ends(masked))


def on_the_version_before(baseline: dict, r490, r527, r547, r753) -> dict:
    """The main counts once more on the corpus as it was before 25 December 2026: what the rounds up to R762 have."""
    raw = json.loads(BEFORE.read_text(encoding="utf-8"))
    table, layer = prepared(raw, r490, accounts=False, breaks=True), prepared(raw, r490)
    signs = Signs(layer, r490)
    some = lambda d, *keys: {k: d[k] for k in keys}
    whole = {x["document"] for x in r753.lists(r753.faces(raw, r527))[1]}
    return {"corpus": corpus(table, baseline, r490, raw), "understood": understood(raw, table, layer, r490, signs),
            "order": some(order(layer, r490, signs, raw), "word_first", "outside_haghia_triada"),
            "offices": some(offices(layer, r490, r547, raw), "haghia_triada", "elsewhere"),
            "totals": totals(layer, r527, r547, r490, raw, whole),
            "counted_rows": counted_rows(layer, r490, signs), "last_vowels": last_vowels(raw),
            "vowels_first": {"all": some(vowels_first(raw, 100)["all"], "vowels", "all_others")},
            "sealings": sealings(layer, r490, signs)}


def build() -> dict:
    raw = json.loads(CORPUS.read_text(encoding="utf-8"))
    baseline = json.loads(r747.BASELINE.read_text(encoding="utf-8"))
    load = lambda n, stem: r747._load(f"r750_{n}", f"analysis/{stem}.py")
    r490 = load("r490", "r490_decipherment_scorecard")
    r527, r547 = load("r527", "r527_arithmetic_error_typology"), load("r547", "r547_damage_survivorship_audit")
    r462, r687 = load("r462", "r462_libation_pericope_template"), load("r687", "r687_grid_consistency_minimal_pairs")
    r696, r753 = load("r696", "r696_onomastic_stem_equations"), load("r753", "r753_totals_without_the_word")
    line_is_r747s(r490)
    table, layer = prepared(raw, r490, accounts=False, breaks=True), prepared(raw, r490)
    signs = Signs(layer, r490)
    whole = {x["document"] for x in r753.lists(r753.faces(raw, r527))[1]}
    seal = sealings(layer, r490, signs)
    d = {"round": "r750", "post_hoc": True,
         "layer_sha256": hashlib.sha256(CORPUS.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
         "corpus": corpus(table, baseline, r490, raw), "totals": totals(layer, r527, r547, r490, raw, whole),
         "totals_by_one_plain_rule": plain_totals(layer, r527, r490),
         "totals_where_the_search_looks": where_the_search_looks(raw, r753, r527),
         "examples": examples(layer, r527, r490, signs), "order": order(layer, r490, signs, raw),
         "rows_with_all_three_pct": all_three(layer, r490, signs), "goods_order": goods_order(layer, r490, signs),
         "lists_of_ones": lists_of_ones(layer, r490), "people_and_food": people_and_food(layer, r490, signs),
         "counted_rows": counted_rows(layer, r490, signs), "sums": sums(layer, r490, r527, signs),
         "offices": offices(layer, r490, r547, raw), "recurring": recurring(layer, r490, signs),
         "bare_vowels": bare_vowels(raw), "fraction_signs": fraction_signs(raw), "sealings": seal,
         "understood": understood(raw, table, layer, r490, signs),
         "fractions_among_the_numbers": fractions_among_the_numbers(table, r490), "sounds": sounds(r687),
         "vowels_first": vowels_first(raw), "last_vowels": last_vowels(raw), "written_alike": alike(r687),
         "whole_names": whole_names(r696), "formula": formula(raw, baseline, r462),
         "on_the_version_before": on_the_version_before(baseline, r490, r527, r547, r753),
         "committed": committed(raw, layer, r490, signs)}
    return {**d, "sentences": [{"section": a, "words": b, "source": c} for a, b, c in sentences(d)]}


def results_lines(d: dict) -> list:
    out = ["R750 -- THE NUMBERS OF THE SHORT PAPER (post hoc)", f"corpus: the current layer, sha256 "
           f"{d['layer_sha256'][:16]}...", ""]
    for part in [k for k, v in d.items() if isinstance(v, dict)]:
        out.append(part.upper().replace("_", " "))
        out += [f"   {k}: {json.dumps(v, ensure_ascii=False)}" for k, v in d[part].items()]
        out.append("")
    out.append("THE SENTENCES OF THE PAPER THAT CARRY A NUMBER OR REST ON A FINDING, WITH THEIR SOURCES")
    out += [f"   [{s['section']}] {s['words']}   <- {s['source']}" for s in d["sentences"]]
    return out


def main() -> dict:
    d = build()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)
    return d


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
