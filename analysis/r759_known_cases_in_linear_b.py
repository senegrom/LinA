"""
R759 -- FIVE QUESTIONS THAT LINEAR A CANNOT ANSWER YET, TRIED ON LINEAR B (post hoc; nothing is counted on Linear A)
====================================================================================================================

Why. A test on Linear A says something only if it finds the answer where it is known. On 2026-12-25 five open questions
of the short paper were tried on the archives of Linear B, which is deciphered, at the size that Linear A has: how far
a sign for goods reaches down a list; whether the ending of a word goes with its place in the entry; whether *303 is a
second grain or a spice; what the words in the accounts name; whether goods came in or went out. None of the five can be
answered. Section 55 of docs/REEVALUATION_2026_09.md tells the trials. This script makes the numbers that can be used
whatever becomes of Linear A, from four tables of labelled cases (reports/r759/), so that no text of Linear B is
needed:

1. rows_without_a_sign.tsv: what a row without a sign for goods counts when it stands below a row with one.
2. came_in_or_went_out.tsv: whether the size of the amounts tells goods that came in from goods that went out. I. Schoep
   (2002) takes small amounts for allocations and large ones for contributions. The line between small and large was
   drawn at Knossos and tried at Pylos. B. Montecchi (2019, 108) goes by the word KI-RO, a rest, and only where nothing
   else helps by very high numbers, as a possible sign of goods that came in; both are counted too (what is "very high",
   above 7.5 units, was set after the amounts had been seen).
3. lists_of_five_entries.tsv: what the words of a list name in which (nearly) every entry has a one.
4. lists_of_foods.tsv: which food stands first in a list.

The labels were given by eye from the texts by runs of the same AI system, one reader for each table, partly with the
numbers masked; no specialist has checked them. All of these numbers were seen before the script was written.

Usage: r759_known_cases_in_linear_b.py     (standard library; some seconds)
"""
from __future__ import annotations

import collections
import csv
import json
import random
import sys
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "reports" / "r759"
OUT_JSON = TABLES / "known_cases_in_linear_b.json"
OUT_RESULTS = ROOT / "analysis" / "r759_known_cases_in_linear_b_results.txt"
ARCHIVES = {"KN": "Knossos", "PY": "Pylos", "MY": "Mycenae", "TH": "Thebes"}
LINE = 2.45                                                       # units; between the two middle cases of Knossos


def table(name: str) -> list:
    with (TABLES / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t"))


def tail(found: int, inside: int, all_found: int, everything: int) -> float:
    """The probability that at least `found` of `all_found` things, dealt anew among `everything`, fall `inside`."""
    return sum(comb(inside, k) * comb(everything - inside, all_found - k)
               for k in range(found, min(inside, all_found) + 1)) / comb(everything, all_found)


# --------------------------------------------------------------------------------------------- 1, rows without a sign
def goes_on(rows: list) -> list:
    """[rows in which the good named above goes on, rows whose meaning is clear]"""
    clear = [r for r in rows if r["what_it_counts"] != "not clear"]
    return [sum(r["what_it_counts"] == "goes on" for r in clear), len(clear)]


def reach(rows: list) -> dict:
    below = [r for r in rows if r["between"] == "nothing"]
    plain = [r for r in below if not r["formula"]]
    between = lambda *words: [r for r in rows if set(words) & set(r["between"].split("+"))]
    return {"rows_directly_below": len(below), "without_the_formula": len(plain), "the_good_goes_on": goes_on(plain),
            "what_they_count": dict(collections.Counter(r["what_it_counts"] for r in plain).most_common()),
            "by_archive": {ARCHIVES[a]: goes_on([r for r in plain if r["archive"] == a]) for a in ARCHIVES},
            "by_step": {name: goes_on([r for r in plain if low <= int(r["step"]) <= high]) for name, low, high in (
                ("first row", 1, 1), ("second row", 2, 2), ("further down", 3, 999))},
            "after_a_heading": goes_on(between("heading")), "after_a_total": goes_on(between("total"))}


# ------------------------------------------------------------------------------------------------ 2, in or out
def area(high: list, low: list) -> float:
    """The chance that a case of the first kind has the larger value; 0.5 says nothing."""
    return sum((a > b) + 0.5 * (a == b) for a in high for b in low) / (len(high) * len(low))


def by_a_line(cases: list, key: str, came_in, sets: int = 20000) -> dict:
    """How often a line tells what came in from what went out; p by dealing the two labels anew among the cases."""
    value = lambda way: [float(c[key]) for c in cases if c["direction"] == way and c[key]]
    into, out, rng = value("in"), value("out"), random.Random(759)
    pool, size, found = into + out, len(into), abs(area(into, out) - 0.5)
    right = [sum(map(came_in, into)), len(into), sum(not came_in(x) for x in out), len(out)]
    more = 0
    for _ in range(sets):
        rng.shuffle(pool)
        more += abs(area(pool[:size], pool[size:]) - 0.5) >= found - 1e-12
    return {"right_in_and_out": right, "right_share": round((right[0] / right[1] + right[2] / right[3]) / 2, 2),
            "area": round(area(into, out), 2), "p": round((more + 1) / (sets + 1), 4)}


def directions(cases: list) -> dict:
    sure = [c for c in cases if c["grade"] in ("A", "B")]
    at = lambda a: [c for c in sure if c["archive"] == a]
    large, unequal = (lambda x: x > LINE), (lambda x: x <= 0.092)
    free = [c for c in sure if not c["by_the_rest"] and c["rest"]]
    into, out = ([c for c in free if c["direction"] == way] for way in ("in", "out"))
    rest = lambda some: sum(float(c["rest"]) > 0 for c in some)
    return {"cases": dict(collections.Counter(f"{ARCHIVES.get(c['archive'], c['archive'])}, {c['direction']}"
                                              for c in sure)),
            "large_amounts_came_in": {ARCHIVES[a]: by_a_line(at(a), "median", large) for a in ("KN", "PY")},
            "equal_amounts_went_out": {ARCHIVES[a]: by_a_line(at(a), "equal", unequal) for a in ("KN", "PY")},
            "very_large_amounts": {ARCHIVES[a]: {way: [sum(float(c["median"]) > 7.5 for c in some), len(some)]
                                                 for way in ("in", "out") if (some := [
                                                     c for c in at(a) if c["direction"] == way and c["median"]])}
                                   for a in ARCHIVES},
            "a_rest_is_written": {"came_in": [rest(into), len(into)], "went_out": [rest(out), len(out)],
                                  "p": round(tail(rest(into), len(into), rest(into + out), len(free)), 4)}}


# ----------------------------------------------------------------------------------------------- 3, lists of ones
def ones(lists: list) -> dict:
    some = [x for x in lists if x["list_of_ones"]]
    named = lambda x: x["kind_of_two_thirds"] == "persons"
    persons, others = [x for x in lists if named(x)], [x for x in lists if not named(x)]
    count = lambda rows, key: sum(int(x[key]) for x in rows)
    k, n = sum(x in some for x in others), len(others)
    # the highest share of lists of ones among the other lists that is still likely (one in forty)
    limit = next(q / 1000 for q in range(1, 1000) if sum(comb(n, i) * (q / 1000) ** i * (1 - q / 1000) ** (n - i)
                                                         for i in range(k + 1)) <= 0.025)
    share = sum(map(named, some)) / len(persons)
    return {"lists_of_five_entries": len(lists), "lists_of_ones": len(some),
            "of_these_name_persons": sum(map(named, some)),
            "their_words": [count(some, "persons"), count(some, "persons") + count(some, "other_kinds")],
            "lists_of_persons_that_are_lists_of_ones": [sum(map(named, some)), len(persons)],
            "other_lists_that_are": [k, n], "times_as_likely": round(share / (k / n)),
            "times_as_likely_at_the_limit": round(share / limit),
            "by_archive": {ARCHIVES[a]: [sum(map(named, x)), len(x)] for a in ARCHIVES
                           if (x := [y for y in some if y["archive"] == a])}}


# ----------------------------------------------------------------------------------------------- 4, lists of foods
def foods(lists: list) -> dict:
    whole = [{**x, "foods": x["foods_in_order"].split()} for x in lists if x["beginning_whole"]]
    first = lambda food, some: [sum(x["foods"][0] == food for x in some if food in x["foods"]),
                                sum(food in x["foods"] for x in some)]
    of = lambda a: [x for x in whole if x["archive"] == a]
    no_barley = [{**x, "foods": [f for f in x["foods"] if f != "HORD"]} for x in of("KN")]
    no_barley = [x for x in no_barley if len(x["foods"]) > 1 and "GRA" not in x["foods"]]
    return {"lists": len(lists), "beginning_whole": len(whole),
            "a_grain_first": {f"{g} at {ARCHIVES[a]}": first(g, of(a)) for g in ("HORD", "GRA") for a in ARCHIVES
                              if first(g, of(a))[1] > 2},
            "coriander_first": first("AROM", whole), "cyperus_first": first("CYP", whole),
            "figs_first_at_knossos_if_barley_is_left_out": first("NI", no_barley)}


def build() -> dict:
    return {"round": "r759", "post_hoc": True, "reach": reach(table("rows_without_a_sign.tsv")),
            "directions": directions(table("came_in_or_went_out.tsv")),
            "lists_of_ones": ones(table("lists_of_five_entries.tsv")), "foods": foods(table("lists_of_foods.tsv"))}


def text(d: dict) -> str:
    out = ["R759 -- FIVE QUESTIONS THAT LINEAR A CANNOT ANSWER YET, TRIED ON LINEAR B (post hoc)", ""]
    for part, values in d.items():
        if isinstance(values, dict):
            out.append(part.upper().replace("_", " "))
            out += [f"   {k}: {json.dumps(v, ensure_ascii=False)}" for k, v in values.items()] + [""]
    return "\n".join(out)


def main() -> None:
    d = build()
    OUT_JSON.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text(text(d), encoding="utf-8", newline="\n")
    print(text(d))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
