"""
R776 -- COUNTS OF OTHER PROJECTS, MADE AGAIN ON OUR CORPUS (post hoc)
======================================================================

In 2026 some thirty projects worked on Linear A, most of them with AI systems, and published what they found (many stand
in N. Correll, The Linear A Atlas, December 2026). Six readers held them against our texts, a seventh looked every point
up at its source. Most of it is credit that we owe, or a word that was too strong (docs/REEVALUATION_2026_09.md, section
71). Two results bear on what the accounts are, and are counted here once more, by our own reading of the texts and with
Linear B as the known case. The outcome was known before, from the others' reports; the rules below were written down
before our own count.

1. by_size(): do the scribes write larger amounts first? D. Bourdeau (September 2026) and N. Correll (December 2026)
   found that they do at Haghia Triada, Bourdeau above all in lists with a written total. Our round R525 had found no
   order of size worth the name; it counted runs up and down alike and could not see a direction. A list: the amounts of
   one kind of goods on one side of a tablet in the order of the rows (R773's reader; totals, what is owed after KI-RO
   and headings are no entries), three amounts or more. T: of all pairs of amounts that are not equal, how many have the
   larger one first, less how many have the smaller one first, as a part of the pairs; the mean over the lists. Chance:
   the amounts of each list are shuffled inside it. For the difference between lists with and without a total: which
   lists have one is dealt anew.
2. known_places(): how many words of Linear A are names of the Cretan places that stand on the tablets of Knossos
   (reports/r761/towns_of_crete.tsv), and how many would be, if its accounts named them as often as those tablets do?
   G. Goi (10 December 2026) had asked this first. The tablets of Knossos are drawn by lot until they have as many
   different words as Linear A's accounts.

Usage: r776_neighbours_recounted.py            some seconds; keeps the counts of Linear B that stand in the report
       r776_neighbours_recounted.py --local    makes these as well; needs LINA_LINEARB_JS and LINA_R772_DAMOS
"""
from __future__ import annotations

import collections
import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r776"
OUT_JSON, OUT_RESULTS = FOLDER / "recounted.json", ROOT / "analysis" / "r776_neighbours_recounted_results.txt"
SEED, DEALS, SAMPLES = 77601, 9999, 200
HT, LEAST = "Haghia Triada", 3
WITH, WITHOUT, ELSEWHERE = "with a written total", "without", "elsewhere"
SHOW_IT = "samples like Haghia Triada that show it, of 100"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


P = _load("r773_for_r776", "analysis/r773_round_wholes.py")
R767 = _load("r767_for_r776", "analysis/r767_two_consonants.py")


# ------------------------------------------------------------------------------------------- 1. larger amounts first?
def larger_first(amounts: list) -> float | None:
    """T of one list: 1 if every amount is larger than all behind it, -1 if smaller, None if all are equal"""
    signs = [(a > b) - (a < b) for i, a in enumerate(amounts) for b in amounts[i + 1:]]
    unequal = sum(map(abs, signs))
    return sum(signs) / unequal if unequal else None


def usable(lists: dict) -> dict:
    return {k: v for k, v in lists.items() if len(v) >= LEAST and len(set(v)) > 1}


def amount(a) -> float:
    """An amount as a number; a sign for a fraction behind it counts as a half, since only the order matters"""
    return a.n + (.5 if a.part else 0)


def lists_of(sides: dict) -> dict:
    """{(side, kind of goods): its amounts in their order}, without those that are damaged"""
    out = {}
    for name, side in sides.items():
        of = collections.defaultdict(list)
        for row in side.rows:
            if row.kind == "entry":
                of[row.goods] += [amount(a) for a in row.amounts if a.whole]
        out |= {(name, goods): some for goods, some in of.items()}
    return usable(out)


def mean(values) -> float:
    values = list(values)
    return sum(values) / len(values)


def against_shuffled(lists: dict, rng: random.Random, deals: int = DEALS) -> dict:
    """The mean T of some lists, and how often shuffled ones have as much; 400 orders of each list are drawn first, and
    each deal takes one of them"""
    if not lists:
        return {"lists": 0}
    own, as_much, orders = mean(map(larger_first, lists.values())), 0, []
    for v in map(list, lists.values()):
        orders.append([larger_first(rng.sample(v, len(v))) for _ in range(400)])
    for _ in range(deals):
        as_much += mean(map(rng.choice, orders)) >= own - 1e-9
    tablets = {P.tablet_of(k[0]) if isinstance(k[0], str) else k[0] for k in lists}
    return {"lists": len(lists), "tablets": len(tablets),
            "T": round(own, 3), "larger first, of 100 pairs": round(50 + 50 * own),
            "p": round((as_much + 1) / (deals + 1), 4)}


def difference(one: list, other: list, rng: random.Random, deals: int = DEALS) -> dict:
    """By how much the mean of one group is higher, and how often it is if the groups are dealt anew"""
    own, all_, as_much = mean(one) - mean(other), [*one, *other], 0
    for _ in range(deals):
        rng.shuffle(all_)
        as_much += mean(all_[:len(one)]) - mean(all_[len(one):]) >= own - 1e-9
    return {"by": round(own, 2), "p": round((as_much + 1) / (deals + 1), 4)}


def by_tablet(lists: dict) -> list:
    """The mean T of the lists of each tablet"""
    of = collections.defaultdict(list)
    for (side, _), v in lists.items():
        of[P.tablet_of(side)].append(larger_first(v))
    return [mean(v) for v in of.values()]


def by_size(corpus: dict, rng: random.Random) -> dict:
    sides = P.read(corpus, registered=True)
    total, lists = P.with_totals(sides), lists_of(sides)
    group = lambda k: ELSEWHERE if sides[k[0]].place != HT else (
        WITH if sides[k[0]].total or sides[k[0]].tablet in total else WITHOUT)
    of = {name: {k: v for k, v in lists.items() if group(k) == name} for name in (WITH, WITHOUT, ELSEWHERE)}
    first, second = of[WITH], of[WITHOUT]
    left = {k: [larger_first(v) for x, v in first.items() if P.tablet_of(x[0]) != k] for k in {
        P.tablet_of(x[0]) for x in first}}
    return {HT: against_shuffled({**first, **second}, rng),
            **{name: against_shuffled(v, rng) for name, v in of.items()},
            "with and without a total": difference([*map(larger_first, first.values())],
                                                   [*map(larger_first, second.values())], rng),
            "the same by tablets": difference(by_tablet(first), by_tablet(second), rng),
            "with a total, T without any one tablet": [round(f(map(mean, left.values())), 2) for f in (min, max)],
            "with a total, without the first amount": against_shuffled(
                usable({k: v[1:] for k, v in first.items()}), rng),
            "the first amount alone is the largest": {name: [
                sum(v[0] > max(v[1:]) for v in of[name].values()),
                round(sum((v.count(max(v)) == 1) / len(v) for v in of[name].values()), 1)] for name in (WITH, WITHOUT)},
            "lengths": sorted(len(v) for v in {**first, **second}.values())}


def by_size_in_linear_b(lengths: list, rng: random.Random) -> dict:
    """The same in the documents of Knossos and Pylos; and how often samples with lists as long as those of Haghia
    Triada show it"""
    need = P.local("LINA_LINEARB_JS"), P.local("LINA_R772_DAMOS")
    if None in need:
        raise SystemExit("R776: --local needs LINA_LINEARB_JS and LINA_R772_DAMOS; nothing was made.")
    out = {}
    for site, name in (("KN", "Knossos"), ("PY", "Pylos")):
        lists = {}
        for d in P.linear_b(*need):
            if d.site == site:
                of = collections.defaultdict(list)
                for goods, a, small in d.amounts:
                    if a.whole and not small:
                        of[goods].append(amount(a))
                lists |= {((site, d.series, d.number), goods): v for goods, v in of.items()}
        lists, seen = usable(lists), 0
        for _ in range(SAMPLES):
            pool, some = list(lists.items()), {}
            for n in lengths:
                near = min(abs(len(v) - n) for _, v in pool)
                i = rng.choice([i for i, (_, v) in enumerate(pool) if abs(len(v) - n) == near])
                k, v = pool.pop(i)
                some[k] = v
            seen += against_shuffled(some, rng, 299)["p"] < .01
        out[name] = {**against_shuffled(lists, rng), SHOW_IT: round(100 * seen / SAMPLES)}
    return out


# ------------------------------------------------------------------------------------------------- 2. the known places
def words_of(corpus: dict, accounts: bool) -> set:
    """Whole words of two to ten signs, of the accounts alone or of all texts (R761's reader)"""
    texts = corpus if accounts else {k: {**r, "support": R767.R761.TABLETS[0]} for k, r in corpus.items()}
    return set(R767.R761.account_words(texts, None))


def the_places() -> set:
    return {r["town"] for r in R767.R761.table(R767.R761.TOWNS_TSV)}


def known_places(corpus: dict) -> dict:
    accounts, every, places = words_of(corpus, True), words_of(corpus, False), the_places()
    return {"places": len(places),
            "words of the accounts": len(accounts), "names among them": sorted(accounts & places),
            "words of all texts": len(every), "names among these": sorted(every & places)}


def at_the_rate_of_knossos(tablets: list, places: set, size: int, rng: random.Random) -> dict:
    """How many names of these places stand among as many different words of Knossos, drawn tablet by tablet"""
    found = []
    for _ in range(SAMPLES):
        got = {}
        for words in rng.sample(tablets, len(tablets)):
            got |= dict.fromkeys(words)
            if len(got) >= size:
                break
        found.append(len(places & set(list(got)[:size])))
    found.sort()
    return {"names, on average": round(mean(found)), "middle 95 of 100": [found[len(found) // 40], found[-1 - len(
        found) // 40]], "fewest": found[0]}


# ----------------------------------------------------------------------------------------------------------- the report
def build(of_b: dict | None) -> dict:
    corpus = json.loads(P.CORPUS.read_text(encoding="utf-8"))
    rng = lambda part: random.Random(f"{SEED} {part}")                           # so that no part hangs on another
    size, places = by_size(corpus, rng(1)), known_places(corpus)
    if of_b is None:
        of_b = {"by size": by_size_in_linear_b(size["lengths"], rng(2)), "places": at_the_rate_of_knossos(
            R767.tablets()["Knossos"], the_places(), places["words of the accounts"], rng(3))}
    return json.loads(json.dumps({"round": "r776", "post_hoc": True, "by_size": size, "known_places": places,
                                  "linear_b": of_b}, ensure_ascii=False))


def results_lines(d: dict) -> list:
    x, b, k, away = d["by_size"], d["linear_b"], d["known_places"], d["linear_b"]["places"]
    told = lambda m: (f"{m['lists']} lists on {m['tablets']} tablets, T {m['T']:.2f}: the larger one first in "
                      f"{m['larger first, of 100 pairs']} of 100 pairs, p {m['p']:.4f}")
    lines = ["R776 -- COUNTS OF OTHER PROJECTS, MADE AGAIN ON OUR CORPUS (post hoc)", "",
             "1. LARGER AMOUNTS FIRST? (lists of one kind of goods on one side, three amounts or more)",
             f"   {HT}: {told(x[HT])}", *(f"      {name}: {told(x[name])}" for name in (WITH, WITHOUT)),
             "      with a total, without the first amount: " + told(x["with a total, without the first amount"]),
             "      with a total, T without any one tablet: {} to {}".format(
                 *x["with a total, T without any one tablet"]),
             "      the first amount alone is the largest: " + "; ".join(
                 f"{name} {n}, by chance {c}" for name, (n, c) in x["the first amount alone is the largest"].items()),
             "      with a total against without: higher by {by}, p {p:.4f}".format(**x["with and without a total"])
             + "; by tablets by {by}, p {p:.4f}".format(**x["the same by tablets"]),
             f"   {ELSEWHERE}: {told(x[ELSEWHERE])}",
             *(f"   Linear B, {name}: {told(m)}; of 100 samples like Haghia Triada {m[SHOW_IT]} show it"
               for name, m in b["by size"].items()), "",
             "2. NAMES OF KNOWN PLACES",
             f"   of {k['places']} Cretan places on the tablets of Knossos these stand among the "
             f"{k['words of the accounts']} words of the accounts: {', '.join(k['names among them']).upper()}; among "
             f"the {k['words of all texts']} words of all texts: {', '.join(k['names among these']).upper()}",
             f"   the tablets of Knossos have {away['names, on average']} among as many words as the accounts (middle "
             "95 of 100 samples: {} to {}; fewest {})".format(*away["middle 95 of 100"], away["fewest"])]
    return lines


def main(args: list) -> None:
    if args not in ([], ["--local"]):
        raise SystemExit(__doc__)
    if not args and not OUT_JSON.is_file():
        raise SystemExit("R776: the counts of Linear B are not there yet; run it with --local")
    d = build(None if args else json.loads(OUT_JSON.read_text(encoding="utf-8"))["linear_b"])
    FOLDER.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
