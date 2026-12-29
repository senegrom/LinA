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
   by_names(), added on 29 December 2026: the same for lists of names, in which two of three entries or more have a word
   in their row and all these words differ. Linear B's order of size had turned out to come from set items (rams, ewes,
   missing sheep; women, girls, boys) and not from its lists of names, so the two had to be parted here as well. The
   rule for it was made when the outcome of by_size() was known. A reviewer saw then that R773's reader knows KI-RO only
   beside a number: what stands below a heading with it (HT 37, HT 88) had been counted. not_owed() leaves it out.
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
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r776"
OUT_JSON, OUT_RESULTS = FOLDER / "recounted.json", ROOT / "analysis" / "r776_neighbours_recounted_results.txt"
SEED, DEALS, SAMPLES = 77601, 9999, 200
HT, LEAST = "Haghia Triada", 3
WITH, WITHOUT, ELSEWHERE = "with a written total", "without", "elsewhere"
SHOW_IT = "samples like Haghia Triada that show it, of 100"
NAMES, OTHERS = "names", "all other lists"
BOTH, LONG, NO_FLOCKS = "both", "both, five entries or more", "Knossos, all lists but the flocks"
DRAWN = "draws of as few lists from all that show the difference, of 100"
NOT_OWED = "without what stands below a heading with KI-RO"
# words of Linear B for one item of a set or for the kind of an entry, which name nobody (rows with a word for a total
# are no entries); fixed before the count
SET_ITEMS = frozenset("""
    a-ne-ta a-pu-do-si a-re-se-si di-da-ka-re do-so-mo e-qe-si-ja e-re-u-te-ra ki-ri-ta ko-ro-to ko-wa ko-wo me-u-jo
    me-wi-jo-e me-zo-a2 me-zo-e ne-ki-ri-de ne-wa ne-wo o-da-a2 o-pe-re-ta o-pe-ro o-u-di-do-si o-u-di-do-to pa-ra-ja
    pa-ra-jo pe-ru-si-nu-wo pe-ru-si-nwa we-we-e-a wo-we-a za-we-te""".split())
SITES = (("KN", "Knossos"), ("PY", "Pylos"))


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


def entries(corpus: dict, sides: dict):
    """(side, row, its tokens, whether it stands below a heading with KI-RO) of each entry, beside R773's rows"""
    r750, _, r490 = P.readers()
    layer = r750.prepared(corpus, r490)
    for name, side in sides.items():
        rows, owed = iter([row for row in side.rows if row.kind in ("entry", "rest", "total")]), False  # with a number
        for marked in P.rows_with_marks(layer[name]):
            text = [t for t, _ in marked or () if not r490.is_structural(t)]
            if any(map(r490.is_numeral, text)):
                row = next(rows)
                owed &= row.kind != "total"
                if row.kind == "entry":
                    yield name, row, text, owed
            else:
                owed = marked is not None and (owed or "KI-RO" in text)                    # a ruled line ends it too


def not_owed(corpus: dict, sides: dict) -> dict:
    """lists_of() without what stands below a heading with KI-RO"""
    out = collections.defaultdict(list)
    for name, row, _, owed in entries(corpus, sides):
        out[name, row.goods] += [amount(a) for a in row.amounts if a.whole and not owed]
    return usable(out)


def groups(sides: dict, lists: dict | None = None) -> dict:
    """The lists of Haghia Triada on tablets with a written total and on the others, and those of the other places"""
    total, lists = P.with_totals(sides), lists_of(sides) if lists is None else lists
    group = lambda side: ELSEWHERE if side.place != HT else WITH if side.tablet in total else WITHOUT
    return {g: {k: v for k, v in lists.items() if group(sides[k[0]]) == g} for g in (WITH, WITHOUT, ELSEWHERE)}


def compared(first: dict, second: dict, rng: random.Random) -> dict:
    """Lists with and without a total: the difference, list by list and tablet by tablet, and whether it hangs on one"""
    left = [mean(larger_first(v) for k, v in first.items() if P.tablet_of(k[0]) != t) for t in {
        P.tablet_of(k[0]) for k in first}]
    return {"with and without a total": difference([*map(larger_first, first.values())],
                                                   [*map(larger_first, second.values())], rng),
            "the same by tablets": difference(by_tablet(first), by_tablet(second), rng),
            "with a total, T without any one tablet": [round(f(left), 2) for f in (min, max)]}


def by_size(corpus: dict, rng: random.Random) -> dict:
    sides = P.read(corpus, registered=True)
    of, less = groups(sides), groups(sides, not_owed(corpus, sides))
    first, second = of[WITH], of[WITHOUT]
    return {HT: against_shuffled({**first, **second}, rng),
            **{name: against_shuffled(v, rng) for name, v in of.items()}, **compared(first, second, rng),
            "with a total, without the first amount": against_shuffled(
                usable({k: v[1:] for k, v in first.items()}), rng),
            "the first amount alone is the largest": {name: [
                sum(v[0] > max(v[1:]) for v in of[name].values()),
                round(sum((v.count(max(v)) == 1) / len(v) for v in of[name].values()), 1)] for name in (WITH, WITHOUT)},
            "lengths": sorted(len(v) for v in {**first, **second}.values()),
            NOT_OWED: {g: against_shuffled(less[g], rng) for g in (WITH, WITHOUT)} | compared(
                less[WITH], less[WITHOUT], rng)}


def names(words: list) -> bool:
    """Whether a list is one of names: two of three entries or more have a word, all these words differ, and none stands
    for an item of a set. words: the first word in the row of each entry, or None"""
    some = [w for w in words if w]
    return 3 * len(some) >= 2 * len(words) and len(set(some)) == len(some) and not SET_ITEMS & set(some)


def first_words(corpus: dict, sides: dict) -> dict:
    """{(side, kind of goods): the first undamaged word in the row of each amount, or None}, beside lists_of()"""
    r750, _, r490 = P.readers()
    signs, out = r750.Signs(r750.prepared(corpus, r490), r490), collections.defaultdict(list)
    for name, row, text, _ in entries(corpus, sides):
        word = next(filter(signs.word, text), None)
        out[name, row.goods] += [word for a in row.amounts if a.whole]
    return out


def by_names(corpus: dict, rng: random.Random) -> dict:
    """The lists of names of Haghia Triada by themselves, and all other lists. And how much so few lists can show: as
    many as there are of names, drawn from all lists with a total and from all without"""
    sides = P.read(corpus, registered=True)
    of, words, out = groups(sides), first_words(corpus, sides), {}
    for kind in (NAMES, OTHERS):
        some = [{k: v for k, v in of[g].items() if names(words[k]) == (kind == NAMES)} for g in (WITH, WITHOUT)]
        out[kind] = {g: against_shuffled(v, rng) for g, v in zip((WITH, WITHOUT), some)} | compared(*some, rng)
    draw = lambda g: rng.sample([*map(larger_first, of[g].values())], out[NAMES][g]["lists"])
    seen = sum(difference(draw(WITH), draw(WITHOUT), rng, 999)["p"] < .01 for _ in range(SAMPLES))
    return out | {DRAWN: round(100 * seen / SAMPLES)}


def documents_of_b() -> list:
    """[(document, for each of its amounts the first word before it in its line, or None)]; no broken words, which the
    digital text marks by a hyphen at the end"""
    need = P.local("LINA_LINEARB_JS"), P.local("LINA_R772_DAMOS")
    if None in need:
        raise SystemExit("R776: --local needs LINA_LINEARB_JS and LINA_R772_DAMOS; nothing was made.")
    words, whole = [], lambda w: "-" not in (w[0], w[-1])
    for label, lines in P.digital_text(need[0]):
        if re.match(r"(KN|PY)\s.*?\d+\b", P.without_hand(label)) and (entries := P.entries_of_b(lines)[0]):
            words.append([next(filter(whole, e["words"]), None) for e in entries
                          if not P.TOTALS_OF_B & set(e["words"])])
    documents = P.linear_b(*need)
    if [len(d.amounts) for d in documents] != [*map(len, words)]:
        raise SystemExit("R776: the words of Linear B do not go with its amounts; nothing was made.")
    return [*zip(documents, words)]


def lists_of_b(documents: list, site: str, keep=lambda words: True) -> dict:
    """{(document, goods): its amounts} without smaller measures and what is damaged, if `keep` takes their words"""
    lists = {}
    for d, words in documents:
        if d.site == site:
            of = collections.defaultdict(list)
            for (goods, a, small), word in zip(d.amounts, words):
                if a.whole and not small:
                    of[goods].append((amount(a), word))
            lists |= {((site, d.series, d.number), goods): [n for n, _ in v] for goods, v in of.items() if keep(
                [w for _, w in v])}
    return usable(lists)


def names_in_linear_b(documents: list, rng: random.Random) -> dict:
    """The lists of names of Knossos and Pylos. A tablet of series D at Knossos is about one flock, its rams, ewes and
    missing sheep: a set, though two different words may stand in it. So these are left out"""
    no_flock = [(d, words) for d, words in documents if (d.site, d.series[:1]) != ("KN", "D")]
    of = {name: lists_of_b(no_flock, site, names) for site, name in SITES}
    of[BOTH] = of["Knossos"] | of["Pylos"]
    of[LONG] = {k: v for k, v in of[BOTH].items() if len(v) > 4}
    of[NO_FLOCKS] = lists_of_b(no_flock, "KN")
    return {name: against_shuffled(v, rng) for name, v in of.items()}


def by_size_in_linear_b(documents: list, lengths: list, rng: random.Random) -> dict:
    """The same in the documents of Knossos and Pylos; and how often samples with lists as long as those of Haghia
    Triada show it"""
    out = {}
    for site, name in SITES:
        lists, seen = lists_of_b(documents, site), 0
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
        documents = documents_of_b()
        of_b = {"by size": by_size_in_linear_b(documents, size["lengths"], rng(2)),
                "names": names_in_linear_b(documents, rng(5)), "places": at_the_rate_of_knossos(
                    R767.tablets()["Knossos"], the_places(), places["words of the accounts"], rng(3))}
    return json.loads(json.dumps({"round": "r776", "post_hoc": True, "by_size": size, "by_names": by_names(
        corpus, rng(4)), "known_places": places, "linear_b": of_b}, ensure_ascii=False))


def results_lines(d: dict) -> list:
    x, b, k, away = d["by_size"], d["linear_b"], d["known_places"], d["linear_b"]["places"]
    told = lambda m: (f"{m['lists']} lists on {m['tablets']} tablets, T {m['T']:.2f}: the larger one first in "
                      f"{m['larger first, of 100 pairs']} of 100 pairs, p {m['p']:.4f}")
    gap = lambda m: ("      with a total against without: higher by {by}, p {p:.4f}".format(
        **m["with and without a total"]) + "; by tablets by {by}, p {p:.4f}".format(**m["the same by tablets"]))
    n, short = d["by_names"], lambda m: "      with a total, T without any one tablet: {} to {}".format(
        *m["with a total, T without any one tablet"])
    lines = ["R776 -- COUNTS OF OTHER PROJECTS, MADE AGAIN ON OUR CORPUS (post hoc)", "",
             "1. LARGER AMOUNTS FIRST? (lists of one kind of goods on one side, three amounts or more)",
             f"   {HT}: {told(x[HT])}", *(f"      {name}: {told(x[name])}" for name in (WITH, WITHOUT)),
             "      with a total, without the first amount: " + told(x["with a total, without the first amount"]),
             short(x),
             "      the first amount alone is the largest: " + "; ".join(
                 f"{name} {n}, by chance {c}" for name, (n, c) in x["the first amount alone is the largest"].items()),
             gap(x), *(f"      {NOT_OWED}, {name}: {told(x[NOT_OWED][name])}" for name in (WITH, WITHOUT)),
             gap(x[NOT_OWED]),
             f"   {ELSEWHERE}: {told(x[ELSEWHERE])}",
             *(f"   Linear B, {name}: {told(m)}; of 100 samples like Haghia Triada {m[SHOW_IT]} show it"
               for name, m in b["by size"].items()), "",
             "   LISTS OF NAMES (added on 29 December 2026: two of three entries or more have a word, all different)",
             *(line for kind in (NAMES, OTHERS) for line in (*(
                 f"   {HT}, {kind}, {name}: {told(n[kind][name])}" for name in (WITH, WITHOUT)), gap(n[kind]), short(
                 n[kind]))), f"      {DRAWN}: {n[DRAWN]}",
             *(f"   Linear B, {name if name == NO_FLOCKS else 'names without the flocks, ' + name}: {told(m)}"
               for name, m in b["names"].items()), "",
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
