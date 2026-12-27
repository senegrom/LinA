"""
R768 -- FRACTIONS OR MEASURES? DO THE SIGNS FOR PARTS OF A UNIT GO WITH THE GOODS? (post hoc)
=============================================================================================

Why. Linear B has no signs for fractions. For less than a unit its scribes name measures, and dry goods and liquids
have measures of their own: T stands with grain, figs, olives and spices, S with oil and wine; V and Z stand with both.
Linear A has some sixteen signs that are taken for fractions. If they were names of measures as well, some of them
should stand with dry goods only and others with liquids. R451 made the table of Linear A in June 2026 and saw no such
division, but did not ask whether its count would have found one. So the outcome was known before this program was
written: post hoc.

The rows are those of R750 and R755: rows with a number on a tablet or bar, whose goods are known from a sign in the
row or in a whole heading above it, here grain, figs, olives, spices (CYP and others; dry) and oil, wine (liquid). A
row counts if it has a sign for a fraction; one with two such signs counts once with each. The statistic is
G = 2 sum(n log(n / expected)) of the table goods by signs. By chance: the goods are exchanged among the rows, all of
them, or only among the rows on one side of a tablet, so that a scribe who likes a sign does not count for the goods
he wrote about.

1. linear_a(): dry against liquid, and the six goods apart; each portion of a side once as well, because some lists
   repeat one portion from row to row. Beside it, how often a sign for a fraction is not part of the number but joined
   to the sign for the good (GRA+F); such signs have glyphs of their own, and the count above does not see them.
2. known_case(): the same count on rows of Linear B with T, S, V or Z, as many of each of the six goods as Linear A has
   (or all there are), 300 samples of each archive, as they are and with a tenth of the signs exchanged; how often is p
   below 0.01? The rows come from reports/r768/linear_b_measures.json, which has numbers only; --local makes it from
   the digital text of linearb.xyz (LINA_LINEARB_JS names its file LinearBInscriptions.js), which has no licence and is
   not committed.
3. how_small(): if a tenth, a fifth, three tenths of Linear A's liquid rows had a sign of their own, how often would it
   show?
A reviewer made the count again with code of their own, written before they had seen this program, and got the same
table, G and p. The joined signs, and dry against liquid with each portion once, were asked for in that review.

Usage: r768_fractions_by_goods.py [--local]     (standard library; about a minute)
"""
from __future__ import annotations

import collections
import importlib.util
import json
import math
import os
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
MEASURES = ROOT / "reports" / "r768" / "linear_b_measures.json"
OUT_JSON = ROOT / "reports" / "r768" / "fractions_by_goods.json"
OUT_RESULTS = ROOT / "analysis" / "r768_fractions_by_goods_results.txt"
NAMES = dict(zip(map(chr, range(0x10740, 0x10756)),
                 "A B D E F H J K L L2 L3 L4 L6 W X Y OMEGA ABB BB DD EYYY JE".split()))
# signs for goods with a fraction joined to them, by the table of complex signs in GORILA V, pp. XXV-XXVI
JOINED = {0x106F3: "A 580: *120 with B", 0x106F4: "A 581: *120 with E", 0x106F5: "A 582: *120 with F",
          0x106F6: "A 583: *120 with H", 0x106F7: "A 584: *120 with K L2", 0x106F8: "A 585: *120 with L2",
          0x106F9: "A 586: *120 with L3 L3", 0x10719: "A 624: *303 with D", 0x1071A: "A 626: *303 with E",
          0x1071B: "A 627: *303 with K"}
GOODS = ("grain", "figs", "olives", "spices", "oil", "wine")
LIQUID = {"oil", "wine"}
LINEAR_B = {"grain": r"GRA|HORD|FAR", "figs": r"NI|FIC", "olives": r"OLIV", "spices": r"CYP|AROM|CROC|KO|PYC",
            "oil": r"OLE", "wine": r"VIN"}
ARCHIVES = {"Knossos": ("KN",), "Pylos": ("PY",), "Mycenae and Thebes": ("MY", "TH")}
SEED, EXCHANGES, SAMPLES, LINE = 76800, 5000, 300, 0.01


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------------------------------------------------ the count
def g_of(rows: list) -> float:
    """G of the table goods by signs; a row is (side, goods, signs)"""
    cells = collections.Counter((goods, sign) for _, goods, signs in rows for sign in signs)
    by_goods, by_sign, n = collections.Counter(), collections.Counter(), sum(cells.values())
    for (goods, sign), k in cells.items():
        by_goods[goods] += k
        by_sign[sign] += k
    return 2 * sum(k * math.log(k * n / (by_goods[goods] * by_sign[sign])) for (goods, sign), k in cells.items())


def exchanged(rows: list, rng: random.Random, inside: bool = False) -> list:
    """The goods dealt anew among all rows, or among the rows of each side"""
    groups = collections.defaultdict(list)
    for i, (side, _, _) in enumerate(rows):
        groups[side if inside else None].append(i)
    goods = [row[1] for row in rows]
    for places in groups.values():
        some = [goods[i] for i in places]
        rng.shuffle(some)
        for i, x in zip(places, some):
            goods[i] = x
    return [(side, x, signs) for (side, _, signs), x in zip(rows, goods)]


def test(rows: list, rng: random.Random, inside: bool = False, times: int = EXCHANGES) -> dict:
    seen, others = g_of(rows), []
    for _ in range(times):
        others.append(g_of(exchanged(rows, rng, inside)))
    return {"G": round(seen, 1), "by_chance": round(sum(others) / times, 1),
            "p": round((sum(x >= seen - 1e-9 for x in others) + 1) / (times + 1), 4)}


def below_the_line(rows: list, rng: random.Random, times: int = 999) -> bool:
    """Whether p is below 0.01; the exchanging stops as soon as it cannot be any more"""
    seen, allowed = g_of(rows), math.ceil(LINE * (times + 1)) - 2
    for _ in range(times):
        allowed -= g_of(exchanged(rows, rng)) >= seen - 1e-9
        if allowed < 0:
            return False
    return True


def by_kind(rows: list) -> list:
    return [(side, "liquid" if goods in LIQUID else "dry", signs) for side, goods, signs in rows]


# ------------------------------------------------------------------------------------------------------------- Linear A
def rows_of_linear_a() -> tuple:
    """[(side, goods, signs)] of the rows with known measured goods and a sign for a fraction; how many such rows there
    are with and without one; and [(side, goods, sign, whether a fraction stands in the number)] of those whose sign for
    the good, in the row or in the heading, has a fraction joined to it"""
    r755 = _load("r755_for_r768", ROOT / "analysis" / "r755_counted_or_measured.py")
    r750 = _load("r750_for_r768", ROOT / "analysis" / "r750_short_paper_numbers.py")
    r490 = r750.r747._load("r490_for_r768", "analysis/r490_decipherment_scorecard.py")
    layer = r750.prepared(json.loads(CORPUS.read_text(encoding="utf-8")), r490)
    signs, out, joined, every = r750.Signs(layer, r490), [], [], collections.Counter()
    labels = {t for rec in layer.values() for t, glyphs in zip(rec["transliteratedWords"], rec["words"])
              if JOINED.keys() & set(map(ord, glyphs))}
    for rid, rec in layer.items():
        if rec["support"] not in r750.TABLETS:
            continue
        said = {i: sign for i, _, sign, _ in r750.counted(rec, r490, signs)}
        rows = [[]]
        for t, glyphs in zip(rec["transliteratedWords"], rec["words"]):
            if t == "\n":
                rows.append([])
            elif not r490.is_structural(t):
                rows[-1].append(glyphs)
        for i, row in enumerate(r for r in rows if r):
            kind, goods = r755.kind_of(said[i]) if said.get(i) else (None, "")
            if kind == "MEASURED":
                every[goods] += 1
                parts = sorted({NAMES[c] for glyphs in row for c in glyphs if c in NAMES})
                if parts:
                    out.append((rid, goods, parts))
                if said[i] in labels:
                    joined.append((rid, goods, said[i], bool(parts)))
    return out, every, joined


def linear_a(rows: list, every: dict, joined: list, rng: random.Random) -> dict:
    cells = collections.Counter((goods, sign) for _, goods, signs in rows for sign in signs)
    seen = collections.Counter(s for _, _, signs in rows for s in signs)
    order, kinds = sorted(seen, key=lambda s: (-seen[s], s)), by_kind(rows)
    once = [(side, goods, list(signs)) for side, goods, signs in sorted({(d, g, tuple(s)) for d, g, s in rows})]
    held = {kind: {s for _, k, signs in kinds if k == kind for s in signs} for kind in ("dry", "liquid")}
    return {"rows_with_known_goods": sum(every.values()), "rows": len(rows), "sides": len({r[0] for r in rows}),
            "goods": {g: sum(r[1] == g for r in rows) for g in GOODS},
            "dry": sum(k == "dry" for _, k, _ in kinds), "liquid": sum(k == "liquid" for _, k, _ in kinds),
            "signs": order, "table": {g: [cells[g, s] for s in order] for g in GOODS},
            "five_times_or_more": {s: {k: sum(s in signs for _, kind, signs in kinds if kind == k)
                                       for k in ("dry", "liquid")} for s in order if seen[s] >= 5},
            "of_one_kind_only": sorted((held["dry"] ^ held["liquid"])),
            "dry_and_liquid": {"all": test(kinds, rng), "inside_a_side": test(kinds, rng, True)},
            "six_goods": {"all": test(rows, rng), "inside_a_side": test(rows, rng, True)},
            "each_portion_once_on_a_side": {"rows": len(once), "all": test(once, rng),
                                            "inside_a_side": test(once, rng, True),
                                            "dry_and_liquid": {"all": test(by_kind(once), rng), "inside_a_side": test(
                                                by_kind(once), rng, True)}},
            "joined_to_the_sign_for_the_good": {
                "rows": {g: [sum(r[1] == g for r in joined), every[g]] for g in GOODS},
                "with_a_whole_number": sum(not r[3] for r in joined),
                "signs": dict(sorted(collections.Counter(r[2] for r in joined).items()))}}


# --------------------------------------------------------------------------------------------- Linear B, the known case
def measures_of_linear_b(file: Path) -> dict:
    """{archive: {goods: {"T V": rows with these measures}}}; a row is what stands before an amount"""
    whole = re.search(r"new Map\(\s*(\[.*\])\s*\)", file.read_text(encoding="utf-8"), re.S)[1]
    out = {name: {g: collections.Counter() for g in GOODS} for name in ARCHIVES}
    for _, record in json.loads(re.sub(r",(\s*[\]}])", r"\1", whole)):
        site = record["label"].split()[0]
        archive = next((name for name, sites in ARCHIVES.items() if site in sites), None)
        if archive is None:
            continue
        line = []
        for token in [*record["transliteratedWords"], "\n"]:
            if token != "\n":
                line.append(token.strip())
                continue
            goods, unit, units, number = set(), None, set(), False
            for t in [*line, "."]:
                if t.isdecimal():
                    if number and unit is None:                                # a second number: a new row begins
                        note(out[archive], goods, units)
                        goods, units = set(), set()
                    units |= {unit} - {None}
                    unit, number = None, True
                elif t in set("TSVZLMNPQ"):
                    unit = t
                elif t and t not in "[]/," and "[" not in t and "]" not in t:
                    if number:
                        note(out[archive], goods, units)
                        goods, units, number = set(), set(), False
                    head = re.split(r"[+(]", t)[0]
                    goods |= {g for g, pattern in LINEAR_B.items() if re.fullmatch(pattern, head)}
            line = []
    return {name: {g: dict(sorted(c.items())) for g, c in goods.items()} for name, goods in out.items()}


def note(archive: dict, goods: set, units: set) -> None:
    some = sorted(units & set("TSVZ"))
    if len(goods) == 1 and some:
        archive[next(iter(goods))][" ".join(some)] += 1


def misread(rows: list, rng: random.Random, part: float) -> list:
    """This part of the rows gets the signs of another row"""
    hit = rng.sample(range(len(rows)), round(part * len(rows)))
    given = [rows[i][2] for i in hit]
    rng.shuffle(given)
    out = list(rows)
    for i, signs in zip(hit, given):
        out[i] = (*rows[i][:2], signs)
    return out


def known_case(measures: dict, wanted: dict, rng: random.Random, samples: int = SAMPLES) -> dict:
    out = {}
    for name, archive in measures.items():
        pool = {g: [(None, g, key.split()) for key, n in archive[g].items() for _ in range(n)] for g in GOODS}
        found = collections.Counter()
        for _ in range(samples):
            some = by_kind([r for g in GOODS for r in rng.sample(pool[g], min(len(pool[g]), wanted[g]))])
            found["as they are"] += test(some, rng, times=199)["p"] < LINE
            found["a tenth misread"] += test(misread(some, rng, .1), rng, times=199)["p"] < LINE
        out[name] = {"rows": {g: len(v) for g, v in pool.items()},
                     "rows_in_a_sample": sum(min(len(pool[g]), wanted[g]) for g in GOODS),
                     "found_of_100": {k: round(100 * found[k] / samples, 1)
                                      for k in ("as they are", "a tenth misread")}}
    return out


def how_small(rows: list, rng: random.Random, samples: int = SAMPLES) -> dict:
    """Linear A's own rows, the goods dealt anew; then this part of the liquid ones gets a sign that no dry one has"""
    out = {}
    for part in (.1, .2, .3):
        found = 0
        for _ in range(samples):
            some = by_kind(exchanged(rows, rng))
            wet = [i for i, r in enumerate(some) if r[1] == "liquid"]
            for i in rng.sample(wet, round(part * len(wet))):
                some[i] = (some[i][0], "liquid", ["its own"])
            found += below_the_line(some, rng)
        out[f"{part:.1f}"] = round(100 * found / samples, 1)
    return out


# ----------------------------------------------------------------------------------------------------------- the report
def build(measures: dict, samples: int = SAMPLES) -> dict:
    rng = random.Random(SEED)
    rows, every, joined = rows_of_linear_a()
    found = linear_a(rows, every, joined, rng)
    return {"round": "r768", "post_hoc": True, "linear_a": found,
            "linear_b": known_case(measures, found["goods"], rng, samples), "how_small": how_small(rows, rng, samples)}


def results_lines(d: dict) -> list:
    a = d["linear_a"]
    width = max(len(s) for s in a["signs"]) + 2
    say = lambda x: f"G {x['G']}, by chance {x['by_chance']}, p {x['p']:.4f}"
    out = ["R768 -- FRACTIONS OR MEASURES? (post hoc)", "",
           f"LINEAR A: {a['rows']} of {a['rows_with_known_goods']} rows with known measured goods have a sign for a "
           f"fraction ({a['sides']} sides); {a['dry']} dry, {a['liquid']} liquid",
           " " * 10 + "".join(f"{s:>{width}}" for s in a["signs"])]
    out += [f"   {g:7}" + "".join(f"{n or '.':>{width}}" for n in a["table"][g]) for g in GOODS]
    out += ["", f"   dry against liquid: {say(a['dry_and_liquid']['all'])}; exchanged inside a side: "
                f"{say(a['dry_and_liquid']['inside_a_side'])}",
            "   signs that stand five times or more, dry/liquid: " + ", ".join(
                f"{s} {n['dry']}/{n['liquid']}" for s, n in a["five_times_or_more"].items()),
            "   found with one kind only: " + ", ".join(a["of_one_kind_only"]),
            f"   the six goods: {say(a['six_goods']['all'])}; inside a side: {say(a['six_goods']['inside_a_side'])}"]
    once = a["each_portion_once_on_a_side"]
    joined = a["joined_to_the_sign_for_the_good"]
    out += [f"   each portion of a side once ({once['rows']} rows): dry against liquid "
            f"{say(once['dry_and_liquid']['all'])}; inside a side: {say(once['dry_and_liquid']['inside_a_side'])}",
            f"      the six goods: {say(once['all'])}; inside a side: {say(once['inside_a_side'])}",
            "   not in the count, a sign for a fraction joined to the sign for the good: " + ", ".join(
                f"{g} {n} of {m} rows" for g, (n, m) in joined["rows"].items()),
            f"      {', '.join(f'{sign} {n}' for sign, n in joined['signs'].items())}; with a whole number "
            f"{joined['with_a_whole_number']}", "",
            "LINEAR B: dry against liquid in samples with as many rows of each kind of goods (or all there are);",
            "p below 0.01 in so many of 100"]
    for name, b in d["linear_b"].items():
        found = b["found_of_100"]
        out.append(f"   {name} ({b['rows_in_a_sample']} rows): {found['as they are']:g}, with a tenth of the signs "
                   f"exchanged {found['a tenth misread']:g}")
    return out + ["", "HOW SMALL A DIFFERENCE WOULD SHOW: if this part of Linear A's liquid rows had a sign of its "
                      "own,", "p below 0.01 in so many of 100",
                  "   " + ", ".join(f"{float(k):.0%} {v:g}" for k, v in d["how_small"].items())]


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def main(args: list) -> None:
    if args == ["--local"]:
        if not os.environ.get("LINA_LINEARB_JS"):
            raise SystemExit("R768: LINA_LINEARB_JS must name the file LinearBInscriptions.js of a copy of linearb.xyz")
        found = measures_of_linear_b(Path(os.environ["LINA_LINEARB_JS"]))
        write(MEASURES, json.dumps(found, ensure_ascii=False, indent=1) + "\n")
        print({name: {g: sum(v.values()) for g, v in goods.items()} for name, goods in found.items()})
        return
    d = build(json.loads(MEASURES.read_text(encoding="utf-8")))
    text = "\n".join(results_lines(d)) + "\n"
    write(OUT_JSON, json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    write(OUT_RESULTS, text)
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
