"""
R772, AFTER THE RUN -- WHAT DOES THE OUTCOME "HANGS ON TWO HANDS" REST ON? (post hoc)
=====================================================================================

The registered count (r772_scribes_and_goods.py, docs/R772_SCRIBES_AND_GOODS_REGISTRATION.md) asked whether two tablets
in one handwriting name the same goods more often than chance gives. At Haghia Triada they do so in 65 of 100 cases, by
chance in 46 (p 0.0026). Without the hands 9 and 6, of which something was known beforehand, it is 68 and 53 (p 0.038),
and the line was 0.01: HANGS_ON_TWO_HANDS. A reviewer counted it again with a program of their own and found the same;
another held the goods against the print. This script makes the numbers of the reviews that the documents use, with code
of its own. All of them were asked for after the outcome was known. The registered files are read and not changed, and
nothing here changes the label.

W, C, E and p are those of the registration: W is how often a tablet shares a known good (or people) with the others of
its hand, C the same if the hands are dealt anew among the tablets of each building, E = (W - C) / (1 - C).

1. who_carries_it(): W - C is a sum over the pairs of tablets of one hand. How much of it does each hand bring?
2. as_many_left_out(): without the hands 9 and 6 twelve of the 49 tablets are gone. How often does the count miss its
   line if other sets of whole hands with twelve tablets together are left out? And if any twelve tablets are?
3. all_in_the_deal(): and if all 49 tablets stay in the deal, and only the pairs of the other hands are counted?
4. small_and_large(): the hands with two tablets apart from those with three or more, for the agreed hands and for each
   of the three lists by itself.
5. what_it_fits(): made-up offices with our 49 tablets, their hands and buildings, and goods drawn from the tablets of
   Haghia Triada without a hand, or from the 49 themselves. How many of 100 come out as strongly as ours, how many as
   weakly, how many with the likeness in the small hands alone (E 0.6 or more there, 0.2 or less in the others), and
   how many with as wide a gap between the villa and the Casa del Lebete? In the last kinds of office nobody has a
   field, but editors join two tablets more easily if they share a good; there our own tablets are dealt out.
6. against_the_print(): a reviewer held the goods of all 57 agreed tablets against the edition. Five are doubted in
   print. What is the count without them?
7. small_faults(): two places where the program reads otherwise than the text of the registration says; the corpus as it
   was before the correction of 25 December 2026; signs for goods that nobody understands, counted as well, all of them
   and one kind alone.
8. finer(): the side count of the registration in which one good is drawn from each tablet, for the parts of 4, without
   the hands 9 and 6, and for hand 9 alone.

Usage: r772_after_the_run.py         one to two minutes
"""
from __future__ import annotations

import collections
import importlib.util
import itertools
import json
import math
import random
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r772"
OUT_JSON, OUT_RESULTS = FOLDER / "after_the_run.json", ROOT / "analysis" / "r772_after_the_run_results.txt"
OLDER = ROOT / "data" / "corpus_current" / "linear_a_current.json"                   # as it was before 25 December 2026
SEED, DEALS, SAMPLES = 77202, 9999, 1000
MANY = 39999                                                # deals for the numbers that stand in the text of section 68
TWO = ("9/9", "6/6")                                                               # hands of Militello / of GORILA V
SMALL, LARGE = 0.6, 0.2                                    # "the likeness in the small hands alone": E there, elsewhere
# doubted in print; the pages are those of GORILA V and of B. Montecchi, Contare a Haghia Triada (2019)
DOUBTED = {"HT128": ("people", "GORILA V 176: the syllable *21F, no person"),
           "HT58": ("people", "dotted, a trace at the break; Montecchi 161: doubtful"),
           "HT82": ("vessels", "not in GORILA I, dotted in V 73; Montecchi 190: perhaps"),
           "HT112": ("animals", "*21F before a break, set apart in GORILA V 176; Montecchi 185: perhaps a syllable"),
           "HT20": ("animals", "a fraction in GORILA I, a goat in V 71; Montecchi 185: open")}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


P = _load("r772_for_after_the_run", "analysis/r772_scribes_and_goods.py")
Tablet = collections.namedtuple("Tablet", "name hand place goods")


# ---------------------------------------------------------------------------------------------------------- the count
def pairs_of(tablets: list, keep=lambda hand, number: True) -> list:
    """[(i, j, weight)]: the pairs of tablets of one hand, for the hands that keep() passes; each tablet counts once"""
    of = collections.defaultdict(list)
    for i, t in enumerate(tablets):
        of[t.hand].append(i)
    some = [ii for hand, ii in of.items() if len(ii) > 1 and keep(hand, len(ii))]
    counted = sum(map(len, some))
    return [(i, j, 2 / (counted * (len(ii) - 1))) for ii in some for i, j in itertools.combinations(ii, 2)]


def alike(tablets: list, how=P.share) -> list:
    return [[how(a.goods, b.goods) for b in tablets] for a in tablets]


def count(tablets: list, rng: random.Random, keep=lambda hand, number: True, deals: int = DEALS,
          line: float = 0, how=P.share) -> dict:
    """W, C, E and p for the pairs that keep() passes; all tablets stay in the deal. With a line the dealing stops as
    soon as p cannot fall below it any more. how: P.share, a good in common, or P.drawn, one good drawn from each."""
    pairs, same = pairs_of(tablets, keep), alike(tablets, how)
    if not pairs:
        return {"tablets": 0, "hands": 0, "W": 0.0, "C": 0.0, "E": 0.0, "p": 1.0}
    houses = collections.defaultdict(list)
    for i, t in enumerate(tablets):
        houses[t.place].append(i)
    chance = P.by_deals(same, [t.place for t in tablets], pairs)
    w = lambda now: math.fsum([k * same[now[i]][now[j]] for i, j, k in pairs])
    seen, now, as_high, lot = w(range(len(tablets))), list(range(len(tablets))), 1, lambda _: rng.random()
    for _ in range(deals):
        for ii in houses.values():
            for i, x in zip(ii, sorted(ii, key=lot)):
                now[i] = x
        as_high += w(now) >= seen - 1e-9
        if as_high >= line * (deals + 1) > 0:
            break
    counted = {i for i, j, _ in pairs} | {j for i, j, _ in pairs}
    return {"tablets": len(counted), "hands": len({tablets[i].hand for i in counted}), "W": round(seen, 6), "C": round(
        chance, 6), "E": round((seen - chance) / (1 - chance), 6) if chance < 1 else 0.0, "p": as_high / (deals + 1)}


def others(hand: str, number: int) -> bool:
    return hand not in TWO


def finer(tablets: list, rng: random.Random) -> dict:
    """The side count of the registration in which one good is drawn from each tablet, for the same parts"""
    of = lambda some, keep=lambda hand, number: True: count(some, rng, keep, MANY, how=P.drawn)
    five = without_goods(tablets, {name: good for name, (good, _) in DOUBTED.items()})
    return {"all hands": of(tablets), "without hands 9 and 6": of([t for t in tablets if t.hand not in TWO]),
            "hands with two tablets": of(tablets, lambda hand, number: number == 2),
            "hands with three or more": of(tablets, lambda hand, number: number > 2),
            "hand 9 alone": of(tablets, lambda hand, number: hand == TWO[0]),
            "hands with three or more, without the doubted goods": of(five, lambda hand, number: number > 2)}


# ------------------------------------------------------------------------------------------------------ the two hands
def who_carries_it(tablets: list, how=P.share) -> dict:
    """The part of each hand in W - C, in points of 100, the largest first; and the share of the hands 9 and 6"""
    same, place, part = alike(tablets, how), [t.place for t in tablets], collections.Counter()
    for i, j, k in pairs_of(tablets):
        part[tablets[i].hand] += 100 * k * (same[i][j] - P.by_deals(same, place, [(i, j, 1)]))
    whole = sum(part.values())
    return {"surplus": round(whole, 1), "of_each_hand": {h: round(x, 1) for h, x in sorted(
        part.items(), key=lambda x: (-x[1], x[0]))}, "of_9_and_6": round(sum(part[h] for h in TWO), 1),
            "their_share_of_100": round(100 * sum(part[h] for h in TWO) / whole)}


def as_many_left_out(tablets: list, rng: random.Random, trials: int = SAMPLES, look: int = 999) -> dict:
    """How often p misses the line of 0.01 if other sets of whole hands, or any tablets, are left out, as many tablets
    as the hands 9 and 6 have. 999 deals are a first look. For the whole hands the 9,999 deals of the registered run
    decide, unless p lies far below the line: 999 alone put 38 to 40 of 100 sets over it, 9,999 or more 35 or 36."""
    size, again = collections.Counter(t.hand for t in tablets), random.Random(f"{SEED} near the line")
    gone, hands = sum(size[h] for h in TWO), [h for h in size if size[h] > 1]
    whole = [set(some) for k in range(1, len(hands) + 1) for some in itertools.combinations(hands, k)
             if sum(size[h] for h in some) == gone and set(some) != set(TWO)]
    first = lambda left: count(left, rng, deals=look, line=P.LINE)["p"]
    missed = lambda left: first(left) >= P.LINE / 4 and count(left, again, line=P.LINE)["p"] >= P.LINE
    of = lambda some: round(100 * statistics.mean(some))
    return {"tablets": gone, "of": len(tablets), "sets_of_whole_hands": len(whole), "missed_without_whole_hands": of(
        [missed([t for t in tablets if t.hand not in some]) for some in whole]), "missed_without_any_tablets": of(
        [first(rng.sample(tablets, len(tablets) - gone)) >= P.LINE for _ in range(trials)])}


# --------------------------------------------------------------------------------------------------- small and large
def small_and_large(tablets: list, rng: random.Random, deals: int = DEALS) -> dict:
    return {"hands with two tablets": count(tablets, rng, lambda hand, number: number == 2, deals),
            "hands with three or more": count(tablets, rng, lambda hand, number: number > 2, deals)}


class Shape:
    """Our tablets with their hands and houses: E for any goods, given as bits, of all of them and of some parts"""

    def __init__(self, tablets: list):
        house = [t.place for t in tablets]
        both = lambda i, j: tuple(sorted((house[i], house[j])))
        self.neighbours = collections.defaultdict(list)
        for i, j in itertools.combinations(range(len(tablets)), 2):
            self.neighbours[both(i, j)].append((i, j))
        self.parts = {"all": pairs_of(tablets), "small": pairs_of(tablets, lambda hand, number: number == 2),
                      "large": pairs_of(tablets, lambda hand, number: number > 2)}
        for name in sorted(set(house)):
            some = [i for i, h in enumerate(house) if h == name]
            self.parts[name] = [(some[i], some[j], k) for i, j, k in pairs_of([tablets[i] for i in some])]
        self.shares = {name: collections.Counter() for name in self.parts}
        for name, pairs in self.parts.items():
            for i, j, k in pairs:
                self.shares[name][both(i, j)] += k

    def e(self, bits: list) -> dict:
        mean = {two: sum(1 for i, j in some if bits[i] & bits[j]) / len(some) for two, some in self.neighbours.items()}
        out = {}
        for name, pairs in self.parts.items():
            chance = sum(k * mean[two] for two, k in self.shares[name].items())
            seen = math.fsum(k for i, j, k in pairs if bits[i] & bits[j])
            out[name] = (seen - chance) / (1 - chance) if chance < 1 - 1e-12 else 0.0
        return out


# ------------------------------------------------------------------------------------------------------- what it fits
OFFICES = {
    "nobody has a field": lambda *x: P.fields(*x, tablets_=0),
    "each scribe keeps to one matter in a third of the tablets": lambda *x: P.fields(*x, tablets_=1 / 3),
    "in half": lambda *x: P.fields(*x, tablets_=1 / 2), "in two thirds": lambda *x: P.fields(*x, tablets_=2 / 3),
    "in four fifths": lambda *x: P.fields(*x, tablets_=4 / 5), "in all tablets": P.fields,
    "a quarter of the scribes have a field, the others none": lambda *x: P.fields(*x, scribes=1 / 4),
    "half of the scribes": lambda *x: P.fields(*x, scribes=1 / 2),
    "three quarters of the scribes": lambda *x: P.fields(*x, scribes=3 / 4),
    "only hands 9 and 6 have a field": lambda *x: P.fields(*x, who=("9", "6")),
    "nobody has a field, but two tablets in a row are about one matter": lambda *x: P.batches(*x, size=2),
    "three in a row": lambda *x: P.batches(*x, size=3),
    "each scribe writes only lists of people or only lists of goods": P.documents}
ALIKE_IN_BOTH_HOUSES = ("in half", "in two thirds", "in four fifths", "half of the scribes")
EDITORS = {"nobody has a field, but editors join tablets that share a good twice as easily": 2,
           "three times as easily": 3}


def as_bits(goods: list) -> list:
    kinds = {kind: 1 << n for n, kind in enumerate(sorted(set().union(*goods)))}
    return [sum(map(kinds.get, g)) for g in goods]


def like_ours(found: list, ours: dict) -> dict:
    """Of 100 offices, how many are as strong as ours or stronger, how many as weak or weaker, and what else"""
    of = lambda hit: round(100 * sum(map(hit, found)) / len(found), 1)
    gap = abs(ours["casa"] - ours["villa"])
    return {"E": round(statistics.median(x["all"] for x in found), 2), "as strong": of(lambda x: x["all"] >= ours[
        "all"] - 1e-9), "as weak": of(lambda x: x["all"] <= ours["all"] + 1e-9),
            "in the small hands alone": of(lambda x: x["small"] >= SMALL and x["large"] <= LARGE),
            "as wide a gap between the houses": of(lambda x: abs(x["casa"] - x["villa"]) >= gap - 1e-9)}


def joined_by_editors(tablets: list, shape: Shape, ease: float, rng: random.Random, samples: int,
                      every: int = 60) -> list:
    """E of deals of our own tablets inside the houses, in which a pair of one hand is `ease` times as likely if the two
    share a good (a chain of exchanges of two tablets; one deal of each `every` exchanges is taken)"""
    bits, now = as_bits([t.goods for t in tablets]), list(range(len(tablets)))
    houses = [[i for i, t in enumerate(tablets) if t.place == name] for name in sorted({t.place for t in tablets})]
    mates = [[j for j, u in enumerate(tablets) if u.hand == t.hand and j != i] for i, t in enumerate(tablets)]
    weigh, out = [len(ii) ** 2 for ii in houses], []
    for ii in houses:
        for i, x in zip(ii, rng.sample(ii, len(ii))):
            now[i] = x
    for step in range((samples + 100) * every):
        ii = rng.choices(houses, weigh)[0]
        i, j = rng.choice(ii), rng.choice(ii)
        if tablets[i].hand != tablets[j].hand:
            a, b = bits[now[i]], bits[now[j]]
            more = sum(bool(b & bits[now[k]]) - bool(a & bits[now[k]]) for k in mates[i])
            more += sum(bool(a & bits[now[k]]) - bool(b & bits[now[k]]) for k in mates[j])
            if more >= 0 or rng.random() < ease ** more:
                now[i], now[j] = now[j], now[i]
        if step >= 100 * every and step % every == 0:
            out.append(shape.e([bits[x] for x in now]))
    return out


def what_it_fits(tablets: list, truth: dict, stacks: dict, samples: int = SAMPLES) -> dict:
    """{kind of office: {stack of goods: what like_ours() finds}}. truth: {tablet: its hand} of all tablets to which
    Militello gives one, as in the registered offices"""
    shape, out = Shape(tablets), {}
    ours = shape.e(as_bits([t.goods for t in tablets]))
    for name, office in OFFICES.items():
        out[name] = {}
        for stack, goods in stacks.items():
            rng, pool, found = random.Random(f"{SEED} {name} {stack}"), P.Pool(goods), []
            for _ in range(samples):
                made = office(pool, truth, rng)
                found.append(shape.e(as_bits([made[t.name] for t in tablets])))
            out[name][stack] = like_ours(found, ours)
    for name, ease in EDITORS.items():
        rng = random.Random(f"{SEED} {name}")
        out[name] = {"our own tablets": like_ours(joined_by_editors(tablets, shape, ease, rng, samples), ours)}
    return {"ours": {k: round(v, 6) for k, v in ours.items()}, "samples": samples, "offices": out}


# -------------------------------------------------------------------------------------- the print, and small faults
def label_of(tablets: list, rng: random.Random, large: set) -> dict:
    """The registered label for these goods, with the two counts that it rests on; with more deals than the registered
    run, since these numbers are compared with it"""
    some = [t for t in tablets if t.goods]
    whole, rest = count(some, rng, deals=MANY), count([t for t in some if t.hand not in TWO], rng, deals=MANY)
    four = count([t for t in some if t.hand in large], rng, deals=0)
    return {"label": P.label(whole, rest, four["E"]), "all": {k: whole[k] for k in "WCEp"},
            "without_two": {k: rest[k] for k in "WCEp"}}


def without_goods(tablets: list, gone: dict) -> list:
    """gone: {tablet: the good that is taken away}"""
    return [t._replace(goods=t.goods - {gone.get(t.name)}) for t in tablets]


def against_the_print(tablets: list, rng: random.Random, large: set) -> dict:
    five = {name: good for name, (good, _) in DOUBTED.items()}
    return {"goods": sum(len(t.goods) for t in tablets), "tablets": len(tablets), "doubted": five,
            "without_one": {name: label_of(without_goods(tablets, {name: good}), rng, large)
                            for name, good in five.items()},
            "without_the_five": label_of(without_goods(tablets, five), rng, large)}


def not_understood(sides: list) -> set:
    """Signs that stand by themselves in a row, are no numbers, name no known good and are numbered or joined ones, such
    as *304 or QA2+PU: very likely signs for goods as well"""
    out = set()
    for token, glyphs in (x for side in sides for row in P.rows(side) if row for x in row):
        sign = re.sub(r"[\[\]]", "", token)
        if not P.is_number(token, glyphs) and not P.good(token, glyphs) and "-" not in sign and re.fullmatch(
                r"\*\d+\w*(\+.*)?|\w.*\+.*", sign):
            out.add(sign)
    return out


def small_faults(corpus: dict, older: dict, rows: list, tablets: list, rng: random.Random, large: set) -> dict:
    ours, building = P.agreed(rows), {r["tablet"]: r["building"] for r in rows}
    of = lambda goods: [Tablet(t, h, building[t], frozenset(goods.get(t, ()))) for t, h in ours.items()]
    before = P.with_goods(older, rows, True)
    sides = P.sides_of(corpus, ours.__contains__)
    known = {t.name: t.goods for t in tablets}
    more = {t: known.get(t, frozenset()) | not_understood(sides[t]) for t in ours}
    letter = {**known, "HT115": known["HT115"] | {"animals"}, "HT128": known["HT128"] - {"people"}}
    alone = lambda part: {t: known.get(t, frozenset()) | {x for x in not_understood(sides[t]) if part in x}
                          for t in ours}
    return {"by_the_letter_of_the_registration": label_of(of(letter), rng, large),
            "on_the_corpus_before_25_december": label_of(of(before), rng, large),
            "with_goods_that_nobody_understands": {"tablets": sum(map(bool, more.values())), **label_of(
                of(more), rng, large)}, "with_one_kind_of_these_alone": {part: label_of(of(alone(part)), rng, large)
                                                                         for part in ("*304", "*305", "QA2")}}


# --------------------------------------------------------------------------------------------------------- the report
def our_tablets(report: dict) -> list:
    """The 49 agreed tablets with a known good, from the committed report of the run"""
    return [Tablet(name, hand, place, frozenset(goods)) for hand, x in report["hands_and_goods"].items()
            for name, (place, *goods) in x["tablets"].items()]


def build(samples: int = SAMPLES) -> dict:
    report, corpus = (json.loads(path.read_text(encoding="utf-8")) for path in (P.OUT_JSON, P.CORPUS))
    rows, tablets, rng = P.table(P.HANDS_TSV), our_tablets(report), random.Random(SEED)
    large, building = P.large(P.agreed(rows)), {r["tablet"]: r["building"] for r in rows}
    goods = {**{t: v["goods"] for t, v in report["other_tablets"].items()}, **{t.name: t.goods for t in tablets}}
    listed = lambda who: [Tablet(t, h, building[t], frozenset(goods[t])) for t, h in P.hands_of(rows, who).items()
                          if t in goods]
    of_haghia_triada = {P.tablet_of(k) for k, side in corpus.items() if side["site"] == P.HT and side[
        "support"] in P.SUPPORTS}
    grain = [t for t in tablets if t.place == "casa"]
    return {"round": "r772", "post_hoc": True, "tablets": len(tablets),
            "tablets_of_haghia_triada": len(of_haghia_triada), "with_a_hand_in_both_lists": len(P.agreed(rows)),
            "casa": {"tablets": len(grain), "with_grain": sum("grain" in t.goods for t in grain),
                     "with_people": sum("people" in t.goods for t in grain)},
            "who_carries_it": {**who_carries_it(tablets), "their_share_by_the_finer_count": who_carries_it(
                tablets, P.drawn)["their_share_of_100"]}, "as_many_left_out": as_many_left_out(tablets, rng, samples),
            "all_in_the_deal": count(tablets, rng, others, MANY),
            "small_and_large": {"the agreed hands": small_and_large(tablets, rng, MANY), **{name: small_and_large(
                listed(who), rng) for name, who in (("Militello's", "militello"), ("those of GORILA V", "gorila5"),
                                                    ("Montecchi's", "montecchi"))}},
            "what_it_fits": what_it_fits(tablets, P.hands_of(rows, "militello"), {
                "tablets without a hand": P.without_a_hand(corpus, rows), "our own tablets": [
                    t.goods for t in tablets]}, samples),
            "against_the_print": against_the_print(tablets, rng, large),
            "small_faults": small_faults(corpus, json.loads(OLDER.read_text(encoding="utf-8")), rows, tablets, rng,
                                         large), "finer": finer(tablets, rng)}


def span(some) -> str:
    """The lowest and the highest, whole numbers of 100"""
    low, high = f"{min(some):.0f}", f"{max(some):.0f}"
    return low if low == high else f"{low} to {high}"


def results_lines(d: dict) -> list:
    pc, e = P.of_100, P.shown
    line = lambda x: f"W {pc(x['W'])}, C {pc(x['C'])}, E {e(x['E'])}, p {x['p']:.4f}"
    named = lambda x: f"{x['label']}; all hands {line(x['all'])}; without 9 and 6 {line(x['without_two'])}"
    who, left, fits, small = d["who_carries_it"], d["as_many_left_out"], d["what_it_fits"], d["small_faults"]
    out = ["R772, AFTER THE RUN -- WHAT DOES THE OUTCOME \"HANGS ON TWO HANDS\" REST ON? (post hoc)", "",
           f"WHO CARRIES THE SURPLUS of {who['surplus']} points of 100 (hand of Militello / of GORILA V)",
           "   " + ", ".join(f"{h} {x:+.1f}" for h, x in who["of_each_hand"].items()),
           f"   hands 9 and 6 together {who['of_9_and_6']:+.1f} points, {who['their_share_of_100']} of 100 of the "
           f"surplus (by the finer count below {who['their_share_by_the_finer_count']} of 100)", "",
           f"IF AS MANY TABLETS, {left['tablets']} OF {left['of']}, ARE LEFT OUT OTHERWISE the count misses its line "
           f"in {left['missed_without_whole_hands']} of 100 cases for other sets of whole hands (all "
           f"{left['sets_of_whole_hands']} sets), in {left['missed_without_any_tablets']} for any by lot (999 deals)",
           f"IF ALL TABLETS STAY IN THE DEAL, the pairs of the other {d['all_in_the_deal']['hands']} hands have "
           f"{line(d['all_in_the_deal'])}", "", "SMALL AND LARGE HANDS"]
    for name, two in d["small_and_large"].items():
        out += [f"   {name}, {part}: {line(x)} ({x['tablets']} tablets, {x['hands']} hands)" for part, x in two.items()]
    out += ["", "A FINER COUNT, registered as a side count: one good drawn from each tablet"]
    out += [f"   {name}: {line(x)} ({x['tablets']} tablets, {x['hands']} hands)" for name, x in d["finer"].items()]
    out += ["", f"WHAT IT FITS: of 100 offices with our {d['tablets']} tablets and hands ({fits['samples']} of each "
                "kind; the lowest and the highest of two stacks of goods)",
            "   as strong as ours or stronger; as weak or weaker; the likeness in the small hands alone; as wide a gap "
            "between villa and Casa"]
    for name, some in fits["offices"].items():
        of = lambda key: span([x[key] for x in some.values()])
        out.append(f"   {name}: {of('as strong')}; {of('as weak')}; {of('in the small hands alone')}; "
                   f"{of('as wide a gap between the houses')} (E {', '.join(e(x['E']) for x in some.values())})")
    x = d["against_the_print"]
    out += ["", f"AGAINST THE PRINT: {x['goods']} goods on {x['tablets']} tablets, {len(x['doubted'])} doubted in "
                "print"]
    out += [f"   without {good} on {name} ({DOUBTED[name][1]}): {named(x['without_one'][name])}"
            for name, good in x["doubted"].items()]
    out += [f"   without all five: {named(x['without_the_five'])}", "", "SMALL FAULTS",
            f"   by the letter of the registration (animals on HT 115, no people on HT 128): "
            f"{named(small['by_the_letter_of_the_registration'])}",
            f"   on the corpus before 25 December 2026: {named(small['on_the_corpus_before_25_december'])}",
            f"   with signs for goods that nobody understands "
            f"({small['with_goods_that_nobody_understands']['tablets']} tablets): "
            f"{named(small['with_goods_that_nobody_understands'])}",
            *(f"      of these only {part}: {named(x)}" for part, x in small["with_one_kind_of_these_alone"].items()),
            f"   {d['with_a_hand_in_both_lists']} of {d['tablets_of_haghia_triada']} tablets of Haghia Triada have a "
            "hand in both lists",
            f"   in the Casa del Lebete grain stands on {d['casa']['with_grain']} and people on "
            f"{d['casa']['with_people']} of the {d['casa']['tablets']} tablets"]
    return out


def main() -> None:
    d = build()
    text = "\n".join(results_lines(d)) + "\n"
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
