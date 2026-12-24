"""
R755 -- COUNTED OR MEASURED? WHAT THE NUMBER SAYS WHERE NO SIGN SAYS WHAT IT COUNTS (post hoc; no label)
========================================================================================================

Why. In about six of ten rows with a number no known sign says what the number counts (R750). The number itself says
something. People, animals and pieces of cloth come in whole numbers; grain, oil, wine, figs, olives and spices are
measured, and their numbers often have a fraction (R431). So a fraction gives a measured thing away, also where no
sign stands. How safely, is seen on the rows whose goods are known; how often, on the others.

The rows and the known signs are those of R750's counted(): every row with a number on a tablet or bar, without totals
and what goes on with them; the sign stands in the row, or in a whole heading above it. The first known sign of the row
(else the heading's) gives the kind, by its first part that is one:
  COUNTED    people, animals, cloth
  MEASURED   grain, oil, wine, figs, olives, cyperus and the other spices
  OTHER      drawn vessels (they stand for what they hold as well as for themselves) and all other known signs
A number has a fraction if one stands in the row, of any value and also one without a known value.

What follows. known_case(): of the rows with a fraction whose goods are known, how many are measured things? rest(): how
many of the rows without a known sign have a fraction; how many of these could be counted things all the same, if
counted things have fractions there as often as in the known rows, with the 95% limits of that rate; and how many rows
more stand in one list with them.
A fraction tells that something was measured, and not what. A row without one tells little: most rows of measured
things have none.

with_people(), added on the same day: the words of two signs or more that stand in a row with two people or more. Such
a word is not the name of one of the people that are counted. It may name a place, a trade, a group or somebody in
charge, or be a word for the entry itself, as A-DU seems to be, which heads lists of every kind and is left out, like
the words of the accounts themselves.

Corrected on 2026-12-24 (R757): the corpus is read by R750's prepared(), so that a total beside a break is a total and
a number is told by its glyphs; and a heading has to be whole. Before, five broken totals stood among the rows, HT 85a's
66 people as a row of its own, and 51 rows had their goods from a heading that breaks off or from one long past.

Usage: r755_counted_or_measured.py     (standard library only; some seconds)
"""
from __future__ import annotations

import collections
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "reports" / "r755" / "counted_or_measured.json"
OUT_RESULTS = ROOT / "analysis" / "r755_counted_or_measured_results.txt"
KINDS = {
    "COUNTED": {"people": r"VIR|MUL", "animals": r"\*2[1-3][FM]|QI|MU|AU|OVIS|CAP[mf]?|BOS[mf]?|SUS",
                "cloth": r"TELA?"},
    "MEASURED": {"grain": r"GRA|FAR", "oil": r"OLE", "wine": r"VIN[ab]?|\*131[BC]?", "figs": r"NI|FI[CG]",
                 "olives": r"\*?OLIV", "spices": r"CYP|AROM|CROC"}}
PATTERNS = [(kind, name, re.compile(f"(?:{p})(?:\\+.*)?")) for kind, names in KINDS.items()
            for name, p in names.items()]
FRACTION_SIGNS = {chr(c) for c in range(0x10740, 0x10756)}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def kind_of(sign: str) -> tuple:
    """The kind and the name of the goods, by the sign or by the first of the later parts of a '+' that is one."""
    parts = [sign, *sign.split("+")[1:]] if "-" not in sign else [sign]
    return next(((kind, name) for part in parts for kind, name, p in PATTERNS if p.fullmatch(part)),
                ("OTHER", "other signs"))


def has_a_fraction(row: list) -> bool:
    return any(t == "double mina" or FRACTION_SIGNS & set(t) or re.search(r"\d/\d|[⁰¹²³⁴-⁹]+⁄|⅝|^\.3$", t) for t in row)


def table(layer: dict, r490, r750, signs) -> list:
    """[(record, number of its list, kind, name of the goods, whether a fraction stands in the row)]; kind is None in
    a row without a known sign. A list ends at a ruled line and at a row with a total."""
    out = []
    for rid, rec in layer.items():
        if rec["support"] not in r750.TABLETS:
            continue
        said = {i: sign for i, _, sign, _ in r750.counted(rec, r490, signs)}
        part, broken, i = 0, [[]], -1
        for t in rec["transliteratedWords"]:                       # rows(), but the ruled lines are kept
            if t == "\n":
                broken.append([])
            else:
                broken[-1].append(t)
        for tokens in broken:
            row = [t for t in tokens if not r490.is_structural(t)]
            part += "—" in tokens
            if not row:
                continue
            i += 1
            if row[0] in ("KU-RO", "PO-TO-KU-RO"):
                part += 1
            elif i in said:
                kind, name = kind_of(said[i]) if said[i] else (None, "")
                out.append((rid, part, kind, name, has_a_fraction(row)))
    return out


def known_case(rows: list) -> dict:
    out = {}
    for kind in ("COUNTED", "MEASURED"):
        goods = {n: [sum(k == kind and m == n for _, _, k, m, _ in rows),
                     sum(k == kind and m == n and f for _, _, k, m, f in rows)] for n in KINDS[kind]}
        out[kind] = {"rows": sum(a for a, _ in goods.values()), "with_a_fraction": sum(b for _, b in goods.values()),
                     "goods": goods}
    return out


def limits(k: int, n: int) -> tuple:
    """The 95% limits of a rate seen as k of n (Clopper and Pearson), to a ten-thousandth."""
    tail = lambda p, ks: sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in ks)
    grid = [i / 10000 for i in range(10001)]
    low = next((p for p in grid if tail(p, range(k, n + 1)) > 0.025), 0.0) if k else 0.0
    high = next((p for p in reversed(grid) if tail(p, range(k + 1)) > 0.025), 1.0) if k < n else 1.0
    return low, high


def rest(rows: list, known: dict) -> dict:
    left = [r for r in rows if r[2] is None]
    lists = collections.defaultdict(list)
    for rid, part, _, _, fraction in left:
        lists[rid, part].append(fraction)
    own, counted = sum(r[4] for r in left), known["COUNTED"]
    return {"rows": len(left), "with_a_fraction": own,
            "of_these_could_be_counted": round(len(left) * counted["with_a_fraction"] / counted["rows"]),
            "within_the_limits_of_the_rate": [round(len(left) * p) for p in limits(counted["with_a_fraction"],
                                                                                   counted["rows"])],
            "rows_in_one_list_with_a_fraction": sum(len(fs) for fs in lists.values() if any(fs)),
            "lists": len(lists), "lists_with_a_fraction": sum(any(fs) for fs in lists.values())}


def with_people(layer: dict, r490, r750, signs, r527) -> dict:
    """{word: {"people": [[record, number, where the sign for people stands]], "elsewhere": [the other records with the
    word in a row with a number]}} of the words that stand with two people or more; the sign stands in the row, else in
    the heading above it."""
    people, rows = collections.defaultdict(list), collections.defaultdict(set)
    for rid, rec in layer.items():
        for _, row, sign, where in r750.counted(rec, r490, signs) if rec["support"] in r750.TABLETS else []:
            number, _, _ = r527.parse_quantity(row, "full")
            several = sign and kind_of(sign)[1] == "people" and number is not None and (
                number >= 2 and number == int(number))
            for w in row:
                if signs.word(w) and w != "A-DU":
                    rows[w].add(rid)
                    if several:
                        people[w].append([rid, int(number), where])
    return {w: {"people": x, "elsewhere": sorted(rows[w] - {rid for rid, *_ in x})} for w, x in sorted(people.items())}


def build() -> dict:
    r750 = _load("r750_for_r755", "analysis/r750_short_paper_numbers.py")
    r490 = r750.r747._load("r755_r490", "analysis/r490_decipherment_scorecard.py")
    layer = r750.prepared(json.loads(r750.r747.CURRENT.read_text(encoding="utf-8")), r490)
    signs = r750.Signs(layer, r490)
    rows, by_r750 = table(layer, r490, r750, signs), r750.counted_rows(layer, r490, signs)
    known, r527 = known_case(rows), _load("r527_for_r755", "analysis/r527_arithmetic_error_typology.py")
    return {"round": "r755", "post_hoc": True, "rows": len(rows),
            "with_a_known_sign": sum(r[2] is not None for r in rows), "by_r750": by_r750,
            "other_known_signs": sum(r[2] == "OTHER" for r in rows), "known_case": known,
            "rest": rest(rows, known), "with_people": with_people(layer, r490, r750, signs, r527)}


def results_lines(d: dict) -> list:
    out = ["R755 -- COUNTED OR MEASURED? WHAT THE NUMBER SAYS WHERE NO SIGN SAYS WHAT IT COUNTS (post hoc)", "",
           f"{d['rows']} rows with a number; a known sign says what is counted in {d['with_a_known_sign']} "
           f"({d['with_a_known_sign'] / d['rows']:.0%}), in {d['other_known_signs']} of them a vessel or another sign"]
    for kind, x in d["known_case"].items():
        out.append(f"{kind}: {x['with_a_fraction']} of {x['rows']} rows have a fraction "
                   f"({x['with_a_fraction'] / x['rows']:.0%}): "
                   + ", ".join(f"{n} {b} of {a}" for n, (a, b) in x["goods"].items()))
    a, b = (d["known_case"][k]["with_a_fraction"] for k in ("MEASURED", "COUNTED"))
    r = d["rest"]
    out += [f"so of {a + b} known rows with a fraction {a} are of measured things ({a / (a + b):.0%})", "",
            f"rows without a known sign: {r['rows']}; {r['with_a_fraction']} have a fraction "
            f"({r['with_a_fraction'] / r['rows']:.0%}); if counted things have one there as often as in the known "
            f"rows, about {r['of_these_could_be_counted']} of these are counted things, and "
            f"{' to '.join(map(str, r['within_the_limits_of_the_rate']))} within the 95% limits of that rate",
            f"rows without a known sign that stand in one list with such a row, itself among them: "
            f"{r['rows_in_one_list_with_a_fraction']}; lists: {r['lists_with_a_fraction']} of {r['lists']}", "",
            f"words that stand with two people or more: {len(d['with_people'])}, "
            f"{sum(bool(x['elsewhere']) for x in d['with_people'].values())} of them on other tablets as well"]
    out += [f"   {w}: {', '.join(f'{n} on {rid} (the sign in the {where})' for rid, n, where in x['people'])}"
            + (f"; also {', '.join(x['elsewhere'])}" if x["elsewhere"] else "") for w, x in d["with_people"].items()]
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
