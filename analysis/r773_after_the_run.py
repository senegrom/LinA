"""
R773, AFTER THE RUN -- WHAT DO THE TWO OUTCOMES REST ON, AND ARE KU-RO'S TOTALS ROUND? (post hoc)
==================================================================================================

The registered count (r773_round_wholes.py, docs/R773_ROUND_WHOLES_REGISTRATION.md) asked two things of Linear A. Do the
irregular amounts of a list (no multiples of ten) add up to a multiple of ten, as in the flocks of Knossos? In none of
four lists: NOT_THE_RULE. Are two amounts of one tablet both round (multiples of ten) or both not more often than chance
gives? In 62 of 100 cases, by chance in 50, but inside one kind of goods this is not shown: TOGETHER_OR_BY_GOODS. Beside
these the run printed that nine of 20 numbers of KU-RO are round, where sums of their entries would give 2.3. One
reviewer counted everything again with a program of their own; another held the totals and the lists against the printed
edition. This script makes the numbers of the reviews that the documents use, with code of its own. All of them were
asked for after the outcome was known. The registered files are read and not changed, and nothing here changes a label.

1. four_lists(): what is "none of four" worth? How often does it come if no list, three in ten or half of them are
   divided round wholes, and what share of such lists does it still allow (95%)? The same for the looser rules of the
   registration. One of the four, KH 7b, has two different signs that nobody understands: the label without it. And all
   15 lists: a list with one irregular amount cannot add up to a multiple of ten either, one of round amounts always
   does.
2. round_together(): the third condition of the second label sat on its line. What is it without the amounts that the
   edition prints as broken off, where the digital text has the break at the beginning of the next row, and
   without those that J. Younger marks as doubtful? And without any one of the tablets? Which goods are round, which
   irregular? And the other sites alone?
3. the_totals(): KU-RO's 20 numbers as the edition prints them (reports/r773/totals_in_print.tsv), and those with a
   clear end that the run had left out. How many are round, and how many would be by chance: as the run dealt, and by a
   fairer chance, in which round entries stay where they are and a list that is not whole can have lost any digit?
4. totals_of_linear_b(): the known case that was missing: written totals of Linear B over lists of two entries or more.

Usage: r773_after_the_run.py            about a minute; keeps the counts of Linear B that stand in the report
       r773_after_the_run.py --local    makes these as well; needs LINA_LINEARB_JS and LINA_R772_DAMOS, as R773's known
                                        cases do
"""
from __future__ import annotations

import collections
import csv
import importlib.util
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r773"
OUT_JSON, OUT_RESULTS = FOLDER / "after_the_run.json", ROOT / "analysis" / "r773_after_the_run_results.txt"
PRINT = FOLDER / "totals_in_print.tsv"
SEED, DEALS, MANY, FEW = 77301, 9999, 59999, 3999        # MANY: for the third condition, which sits on its line of 0.05
SHARES = {"none": 0, "three in ten": .3, "half": .5}
KH7B = ("KH7b", "no known sign")
# amounts that the edition prints with a break behind them; the digital text has it at the beginning of the next row
OPEN_IN_PRINT = {"HT27": (90, 20, 43), "HT58": (41,), "ZA6": (15,)}
WITH_A_FRACTION = {"HT9a": ("31 3/4", "31"), "HT13": ("130 1/2", "131")}    # totals of whole lists, and what these make


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


P = _load("r773_for_after_the_run", "analysis/r773_round_wholes.py")


# --------------------------------------------------------------------------------------------- 1. what four lists say
def allowed(chances: list, seen: int) -> float:
    """The largest share of divided round wholes that still gives as few sums as seen in 5 of 100 cases; chances: how
    often each list adds up if it is none"""
    def as_few(share: float) -> float:
        d = [1.0]
        for c in chances:
            p, new = share + (1 - share) * c, [0.0] * (len(d) + 1)
            for i, x in enumerate(d):
                new[i] += x * (1 - p)
                new[i + 1] += x * p
            d = new
        return sum(d[:seen + 1])
    low, high = 0.0, 1.0
    for _ in range(40):
        mid = (low + high) / 2
        low, high = (mid, high) if as_few(mid) >= .05 else (low, mid)
    return low


def sums_of(lists: list, rng: random.Random, fives: bool = False) -> dict:
    """How many lists add up to a multiple of ten, how many do if the last digits are dealt anew as in the run, and what
    share of divided wholes this still allows"""
    seen, each, none = P.tens(lists), [0] * len(lists), 0
    for digits in P.dealt_among(lists, rng, DEALS, fives):
        hits = [sum(v) % 10 == 0 for v in digits]
        each = [a + b for a, b in zip(each, hits)]
        none += sum(hits) <= seen
    chances = [x / DEALS for x in each]
    return {"lists": len(lists), "add_up": seen, "by_chance": round(sum(chances), 2),
            "so_few_by_chance_of_100": round(100 * none / DEALS),
            "still_allowed_of_100": round(100 * allowed(chances, seen))}


def four_lists(sides: dict, line: dict, rng: random.Random) -> dict:
    lists = P.lists_of(sides)
    counting = {k: v for k, n in lists.items() if (v := P.irregular(n))}
    others = lambda some, fives=False: [v for n in some.values() if (v := P.irregular(n, fives))]
    main = sums_of(list(counting.values()), rng)
    n, chance = main["lists"], main["so_few_by_chance_of_100"] / 100
    without = {k: v for k, v in counting.items() if k != KH7B}
    whole = sums_of(list(lists.values()), rng, True)
    return {"main_rule": {**main, "comes_of_100_if_so_many_are_wholes": {
                name: round(100 * (1 - share) ** n * chance) for name, share in SHARES.items()}},
            "as_designed": sums_of(others(P.lists_of(sides, P.AS_DESIGNED), True), rng, True),
            "whole_sides": sums_of(others(P.lists_of(sides, whole_side=True)), rng),
            "without_KH7b": {"lists": len(without), "label": P.first_label(
                {"lists": len(without), "tens": P.tens(without.values()), "p": 1.0}, line)},
            "all_lists_round_amounts_too": {**whole, "which": sorted(
                k[0] for k, v in lists.items() if sum(v) % 10 == 0)},
            "one_irregular_amount": sum(sum(x % 10 > 0 for x in v) == 1 for v in lists.values())}


# --------------------------------------------------------------------------------- 2. round amounts that stand together
def single_entries(sides: dict) -> list:
    """[(goods, amount)] of all entries of ten or more, undamaged and without a fraction, also alone on their tablet"""
    return [(row.goods, a.n) for s in sides.values() for row in s.rows if row.kind == "entry"
            for a in row.amounts if a.n > 9 and a.whole and not a.part]


def without_amounts(tablets: dict, gone: dict) -> dict:
    """The tablets without the amounts named; those left with fewer than two go"""
    out = {t: [m for m in v if m.number[0] not in gone.get(t, ())] for t, v in tablets.items()}
    return {t: v for t, v in out.items() if len(v) > 1}


def conditions(tablets: dict, before: set, rng: random.Random) -> dict:
    """The three counts of the second label, and the label; the third, which sits on its line, with more deals"""
    short = lambda m: {**{k: m[k] for k in ("tablets", "amounts")}, **{k: round(m[k], 4) for k in "WCEp"}}
    all_, goods = (P.together(list(tablets.values()), rng, DEALS, goods=g) for g in (False, True))
    rest = P.together([v for t, v in tablets.items() if t not in before], rng, MANY)
    return {"all": short(all_), "inside_goods": short(goods), "not_known_before": short(rest),
            "label": P.second_label(all_, goods, rest)}


def without_doubtful(corpus: dict) -> dict:
    """The corpus with every number that J. Younger marks as doubtful taken for damaged (R758)"""
    r758 = _load("r758_for_r773", "analysis/r758_clear_readings_alone.py")
    with r758.MARKS.open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["kind"] == "NUM"]
    return r758.struck(corpus, r758.align(corpus, rows)[0])


def round_together(corpus: dict, sides: dict, rng: random.Random) -> dict:
    tablets, before = P.tablets_of(sides), P.seen_before(sides)
    clear = without_amounts(tablets, OPEN_IN_PRINT)
    doubtful = without_amounts(P.tablets_of(P.read(without_doubtful(corpus), True)), OPEN_IN_PRINT)
    goods = collections.defaultdict(lambda: [0, 0])
    for name, n in single_entries(sides):
        goods[name][0] += n % 10 == 0
        goods[name][1] += 1
    elsewhere = P.together([v for v in tablets.values() if v[0].place != P.HT], rng, DEALS)
    left = [P.together([v for t, v in tablets.items() if t != gone], rng, 199)["E"] for gone in tablets]
    unseen = {t: v for t, v in tablets.items() if t not in before}
    over = [P.together([v for t, v in unseen.items() if t != gone], rng, FEW)["p"] >= P.LOOSE for gone in unseen]
    return {"as_in_the_run": conditions(tablets, before, rng),
            "without_those_open_in_print": conditions(clear, before, rng),
            "nor_those_marked_as_doubtful": conditions(doubtful, before, rng),
            "round_by_goods": dict(sorted(((k, v) for k, v in goods.items()), key=lambda x: -x[1][1])),
            "elsewhere": {**{k: elsewhere[k] for k in ("tablets", "amounts")},
                          **{k: round(elsewhere[k], 4) for k in "WCEp"}},
            "E_without_any_one_tablet": [round(min(left), 2), round(max(left), 2)],
            "third_condition_fails_without_one_of": [sum(over), len(over)]}


# ----------------------------------------------------------------------------------------------- 3. the written totals
def by_chance(lists: list, seen: int, rng: random.Random, fair: bool = False, broken: list = ()) -> dict:
    """How many sums are round if the last digits are dealt anew inside the classes of size. `fair`: round entries stay
    where they are, only irregular digits are dealt, and a list that is not whole gets an unknown digit more."""
    at, base = collections.defaultdict(list), [[n % 10 for n in v] for v in lists]
    for i, v in enumerate(lists):
        for j, n in enumerate(v):
            if n % 10 or not fair:
                at[P.size_class(n)].append((i, j))
    pools, digits, dealt = [(x, [base[i][j] for i, j in x]) for x in at.values()], [list(v) for v in base], []
    for _ in range(DEALS):
        for places, pool in pools:
            rng.shuffle(pool)
            for (i, j), digit in zip(places, pool):
                digits[i][j] = digit
        dealt.append(sum((sum(v) + (rng.randrange(10) if fair and broken[i] else 0)) % 10 == 0
                         for i, v in enumerate(digits)))
    return {"by_chance": round(sum(dealt) / DEALS, 1), "p": round((1 + sum(x >= seen for x in dealt)) / (DEALS + 1), 4)}


def lists_under_totals(sides: dict) -> list:
    """[(side, total, its entries)] as the run counted them (written_totals() of the registered program)"""
    out = []
    for name, side in sides.items():
        since = []
        for row in side.rows:
            if row.kind == "entry":
                since += [a.n for a in row.amounts if a.n]
            elif row.kind in ("total", "line"):
                a = row.amounts[0] if len(row.amounts) == 1 else P.Amount(0, "", False)
                if row.goods == P.TOTALS[0] and since and a.n > 9 and a.whole and not a.part:
                    out.append((name, a.n, since))
                since = []
    return out


def printed() -> dict:
    """{(side, total): row} of the totals as the edition has them"""
    with PRINT.open(encoding="utf-8", newline="") as f:
        return {(r["record"], int(r["number"])): r
                for r in csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t")}


def the_totals(sides: dict, rng: random.Random) -> dict:
    found, table = {x[:2]: x[2] for x in lists_under_totals(sides)}, printed()
    if set(found) != {k for k, r in table.items() if r["counted"] == "run"}:
        raise SystemExit("R773: the totals of the run are not those of totals_in_print.tsv")

    def above(record: str) -> list:
        """The entries above the first total of a side"""
        rows = [row.kind for row in sides[record].rows]
        return [a.n for row in sides[record].rows[:rows.index("total")] if row.kind == "entry" for a in row.amounts]

    def some(counted: tuple, ends: tuple = ("clear",)) -> dict:
        """A total whose list is not whole, or not on its side, can come out with any last digit."""
        now = [(k, r) for k, r in table.items() if r["counted"] in counted and r["end"] in ends]
        broken = [k not in found and k[0] != "HT85a" or r["agrees"] == "list not whole" for k, r in now]
        lists = [found.get(k) or (above(k[0]) if k[0] == "HT85a" else [0]) for k, _ in now]
        seen = sum(n % 10 == 0 for (_, n), _ in now)
        return {"totals": len(now), "round": seen, "fairer": by_chance(lists, seen, rng, True, broken),
                **({"as_in_the_run": by_chance(lists, seen, rng)} if counted == ("run",) else {})}

    ends = collections.defaultdict(lambda: {"round": [], "irregular": []})
    for (record, n), r in table.items():
        if r["counted"] in ("run", "left out"):
            ends[r["end"]]["round" if n % 10 == 0 else "irregular"].append(f"{record} {n}")
    whole, off = {"agree": [0, 0], "miss": [0, len(WITH_A_FRACTION)]}, {}
    for (record, n), r in table.items():
        if r["counted"] in ("run", "left out") and r["end"] == "clear" and r["entries"]:
            kind = "agree" if r["agrees"] == "yes" else "miss" if re.search("less|more", r["agrees"]) else None
            if kind:
                whole[kind] = [whole[kind][0] + (n % 10 == 0), whole[kind][1] + 1]
            if kind == "miss" and n % 10 == 0:
                off[f"{record} {n}"] = r["agrees"]
    entries = [n for _, n in single_entries(sides)]
    return {"all": some(("run",), ("clear", "doubtful", "broken off")), "of_the_run_with_a_clear_end": some(("run",)),
            "all_with_a_clear_end": some(("run", "left out")),
            "and_of_further_goods": some(("run", "left out", "further goods")),
            "and_KU_RA": some(("run", "left out", "KU-RA")),
            "ends": {k: ends[k] for k in ("clear", "doubtful", "broken off")},
            "round_ones_by_agreement_with_a_whole_list": whole, "round_and_off": off,
            "single_entries": [sum(n % 10 == 0 for n in entries), len(entries)]}


# -------------------------------------------------------------------------------------------- 4. the totals of Linear B
def totals_of_b(text: Path, folder: Path) -> list:
    """[(site, goods, total, its entries)]: the sound numbers of ten or more behind a word for a total (without a
    smaller measure, a break or a doubtful digit), with the entries of the same goods and measure above them back to the
    total before, or, if there are none, below them; two entries or more"""
    other, out = P.doubts(folder), []
    for label, lines in P.digital_text(text):
        m = re.match(r"(KN|PY|TH|MY)\s+([A-Z][a-z]?)?.*?\s*(\d+)\b", P.without_hand(label))
        entries = P.entries_of_b(lines)[0] if m else []
        digits = [str(n) for e in entries for n in (e["n"], *e["parts"])]
        marks = next((d for d in other.get((m[1], int(m[3])), []) if [x[0] for x in d] == digits), None) if m else None
        k = 0
        for e in entries:
            some = marks[k:k + 1 + len(e["parts"])] if marks else []
            k += 1 + len(e["parts"])
            e["sound"] = not (e["broken"] or any(x[1] or x[3] for x in some) or any(x[2] for x in some[:1]))
            e["total"] = bool(P.TOTALS_OF_B & set(e["words"]))
        for i, e in enumerate(entries):
            if not e["total"] or not e["sound"] or e["parts"] or e["n"] < 10:
                continue
            same = lambda x: (x["goods"], x["small"]) == (e["goods"], e["small"])
            near = []
            for way in (entries[:i][::-1], entries[i + 1:]):
                for x in filter(same, way):
                    if x["total"]:
                        break
                    near.append(x["n"])
                if near:
                    break
            if len(near) > 1:
                out.append((m[1], e["goods"], e["n"], near))
    return out


def totals_of_linear_b(rng: random.Random) -> dict:
    need = P.local("LINA_LINEARB_JS"), P.local("LINA_R772_DAMOS")
    if None in need:
        raise SystemExit("R773: --local needs LINA_LINEARB_JS and LINA_R772_DAMOS; nothing was made.")
    found = totals_of_b(*need)
    seen, lists = sum(x[2] % 10 == 0 for x in found), [x[3] for x in found]
    return {"lists": len(found), "round": seen, "sites": dict(collections.Counter(x[0] for x in found)),
            "as_in_the_run": by_chance(lists, seen, rng),
            "fairer": by_chance(lists, seen, rng, True, [False] * len(found))}


# ----------------------------------------------------------------------------------------------------------- the report
def build(of_b: dict | None) -> dict:
    corpus, known = (json.loads(p.read_text(encoding="utf-8")) for p in (P.CORPUS, P.KNOWN_JSON))
    sides, line = P.read(corpus, True), {int(n): most for n, most in known["line"].items()}
    seeds = lambda part: random.Random(f"{SEED} {part}")                         # so that no part hangs on another
    return json.loads(json.dumps({
        "round": "r773", "post_hoc": True, "first": four_lists(sides, line, seeds(1)),
        "second": round_together(corpus, sides, seeds(2)), "totals": the_totals(sides, seeds(3)),
        "linear_b": of_b if of_b is not None else totals_of_linear_b(seeds(4))}, ensure_ascii=False))


def results_lines(d: dict) -> list:
    x, y, z, b = d["first"], d["second"], d["totals"], d["linear_b"]
    sums = lambda name, m: (f"   {name}: {m['add_up']} of {m['lists']} add up, by chance {m['by_chance']:.1f} "
                            f"(so few in {m['so_few_by_chance_of_100']} of 100 deals); a share of up to "
                            f"{m['still_allowed_of_100']} of 100 divided wholes is still allowed")
    three = lambda name, m: (f"   {name}: {m['label']}; p {m['all']['p']:.4f}, inside goods "
                             f"{m['inside_goods']['p']:.4f}, without the tablets known before "
                             f"{m['not_known_before']['p']:.4f} ({m['all']['tablets']} tablets, {m['all']['amounts']} "
                             f"amounts; W {100 * m['all']['W']:.0f}, C {100 * m['all']['C']:.0f})")
    chance = lambda m: ", ".join(f"by {name} {m[key]['by_chance']} (p {m[key]['p']:.4f})" for name, key in (
        ("chance as in the run", "as_in_the_run"), ("a fairer chance", "fairer")) if key in m)
    comes = x["main_rule"]["comes_of_100_if_so_many_are_wholes"]
    return ["R773, AFTER THE RUN -- WHAT DO THE TWO OUTCOMES REST ON, AND ARE KU-RO'S TOTALS ROUND? (post hoc)", "",
            "THE FIRST QUESTION: irregular amounts that add up to a multiple of ten",
            sums("the main rule", x["main_rule"]),
            "      so few come in " + ", ".join(
                f"{n} of 100 cases if {share} of the lists are divided wholes" for share, n in comes.items()),
            f"      without KH 7b, two different signs that nobody understands: {x['without_KH7b']['lists']} lists, "
            f"{x['without_KH7b']['label']}",
            sums("the rule of the design", x["as_designed"]), sums("whole sides, whatever the goods", x["whole_sides"]),
            sums("all lists that pass, round amounts too", x["all_lists_round_amounts_too"]) + "; they are "
            + ", ".join(x["all_lists_round_amounts_too"]["which"]),
            f"      {x['one_irregular_amount']} of them have one irregular amount", "",
            "THE SECOND QUESTION: two amounts of one tablet, both round or both not",
            three("as in the run", y["as_in_the_run"]),
            three("without five amounts that the edition prints as broken off", y["without_those_open_in_print"]),
            three("nor those that J. Younger marks as doubtful", y["nor_those_marked_as_doubtful"]),
            "   round, of all single entries: " + ", ".join(
                f"{k} {a} of {n}" for k, (a, n) in y["round_by_goods"].items()),
            f"   outside Haghia Triada: {y['elsewhere']['tablets']} tablets, E {y['elsewhere']['E']:.2f}, p "
            f"{y['elsewhere']['p']:.2f}",
            "   E without any one tablet: {:.2f} to {:.2f}".format(*y["E_without_any_one_tablet"]),
            "   p without the tablets known before is 0.05 or more without any one of {} of these {}".format(
                *y["third_condition_fails_without_one_of"]), "",
            "KU-RO'S NUMBERS (ten or more, whole)",
            *(f"   {name}: {z[key]['round']} of {z[key]['totals']} round; {chance(z[key])}" for name, key in (
                ("all that the run counted", "all"),
                ("of these with a clear end in print", "of_the_run_with_a_clear_end"),
                ("all with a clear end in print", "all_with_a_clear_end"),
                ("those and the ones of further goods", "and_of_further_goods"),
                ("those and KU-RA's on ZA 20", "and_KU_RA"))),
            *(f"   {end}: round {', '.join(v['round']) or 'none'}; not {', '.join(v['irregular']) or 'none'}"
              for end, v in z["ends"].items()),
            "   round ones among those that agree with a whole list: {} of {}; among those that miss one: {} of "
            "{}".format(*(n for v in z["round_ones_by_agreement_with_a_whole_list"].values() for n in v))
            + " (" + ", ".join(f"{k}: {v}" for k, v in z["round_and_off"].items()) + ")",
            f"   single entries, for comparison: {z['single_entries'][0]} of {z['single_entries'][1]} round", "",
            "LINEAR B, written totals over two entries or more (" + ", ".join(
                f"{k} {n}" for k, n in b["sites"].items()) + ")",
            f"   {b['round']} of {b['lists']} round; {chance(b)}"]


def main(argv: list) -> None:
    if argv not in ([], ["--local"]):
        raise SystemExit("usage: r773_after_the_run.py [--local]")
    old = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.is_file() else None
    if not argv and not old:
        raise SystemExit("R773: there is no report yet; the first time it needs --local")
    d = build(None if argv else old["linear_b"])
    text = "\n".join(results_lines(d)) + "\n"
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
