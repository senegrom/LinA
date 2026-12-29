"""
R780 -- HOW FAR DOES A SIGN FOR GOODS REACH? (post hoc)
=======================================================

Six of ten rows of the accounts with a number have no sign for goods that we know. Does the last sign above still hold
for them? That it does is an old rule (D. W. Packard 1974, 40-42 and 61; I. Schoep 2002; J. Younger's "continuity
principle"; B. Montecchi 2019, 108). The witness is Packard's as well: people, animals and cloth come in whole numbers,
grain, oil, wine, figs, olives and CYP often with a fraction (R755).

THE ROWS are R750's, the kinds of things (measured or counted) and the fractions R755's. A row has a known sign itself,
or stands under one in a heading, or has none. For these the sign above is the last known one on the same side; a ruled
line, a total or a row with another word of account ends its reach, and a known sign in such a row opens a new one.

THE COUNT. share() reckons from the rates of fractions, held against those of the rows that name their goods, how many
of the rows below a measured good hold something measured, how many of those below counted things, and the first less
the second: 1 if the kind always goes on, 0 if the rows take no notice of the sign. 95%: the tablets drawn again. p: the
kinds dealt anew among the blocks (one tablet, one kind). sign_or_tablet(): is it the sign, or the matter of the tablet?
very_good(): is it the very same good? The amounts seem to say so. But they say it as well of rows that have a sign of
their own for ANOTHER measured good, where the one above has surely stopped: they show the tablet, whose amounts are
alike whatever they count. So the rows without a sign are set on a scale from such rows (0) to rows that repeat it (1).

with_people(), added on 29 December 2026: the words that by this rule stand with two people or more.

KNOWN CASES. linear_b(): R759's rows of Linear B, smaller units in the place of fractions. made_up(): lists on Linear
A's own tablets of which a known part goes on.

Usage: r780_how_far_a_sign_reaches.py            under a minute; keeps the rates of Linear B that stand in the report
       r780_how_far_a_sign_reaches.py --local    makes these as well; needs LINA_LINEARB_JS (R761's two files)
"""
from __future__ import annotations

import bisect
import collections
import csv
import functools
import importlib.util
import itertools
import json
import math
import os
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
FOLDER, LABELS = ROOT / "reports" / "r780", ROOT / "reports" / "r759" / "rows_without_a_sign.tsv"
OUT_JSON = FOLDER / "how_far_a_sign_reaches.json"
OUT_RESULTS = ROOT / "analysis" / "r780_how_far_a_sign_reaches_results.txt"
DEALS, DRAWS, SETS = 100000, 5000, 1000
M, C, METAL = "MEASURED", "COUNTED", "METAL AND WOOL"
TOTALS, ACCOUNT = ("KU-RO", "PO-TO-KU-RO"), ("KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "A-DU")
PLAIN, UNREAD, BROKEN = "a whole word or nothing", "a sign that nobody understands", "something broken"
SIZES = (0, 1, 2, 5, 10, 30)                                 # whole parts: 0, 1, 2, 3 to 5, 6 to 10, 11 to 30, more
IN_B = {M: "GRA HORD FAR OLIV NI CYP AROM PYC KA±PO *65 VIN OLE ME±RI TU±RO2 A±RE±PA CROC".split(),
        C: "VIR MUL OVIS CAP SUS BOS EQU CERV TELA".split(), METAL: "AES AUR LANA".split()}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R750 = _load("r750_for_r780", "analysis/r750_short_paper_numbers.py")
R755 = _load("r755_for_r780", "analysis/r755_counted_or_measured.py")
R760 = _load("r760_for_r780", "analysis/r760_words_of_one_tablet.py")
R527 = _load("r527_for_r780", "analysis/r527_arithmetic_error_typology.py")
R490 = R750.r747._load("r490_for_r780", "analysis/r490_decipherment_scorecard.py")


# ---------------------------------------------------------------------------------------------------------- the rows
def before(line: list) -> str:
    """What stands right before the first number of a row of (token, glyphs); a break there is something broken"""
    i = next(i for i, (t, _) in enumerate(line) if R490.is_numeral(t) and not R490.is_structural(t))
    t, glyphs = line[i - 1] if i else ("", "")
    torn = line[i][1].startswith(R750.LOST) or glyphs.endswith(R750.LOST) or t and (       # or a lost sign by itself
        R490.is_structural(t) or R750.r747.damaged(t))
    return BROKEN if torn else PLAIN if not t or "-" in t and "+" not in t else UNREAD


def side(name: str, rec: dict, signs) -> list:
    """The rows of one side. known: where R750 finds a known sign ("row", "heading", None), or "no entry"; own: (kind,
    good) of the sign in the row; above: of the last one above, in reach; far: the number of the row among the entries
    below it, from 1 on; part: the number of its list on the side, from 0 on."""
    told, lines = {i: (sign, where) for i, _, sign, where in R750.counted(rec, R490, signs)}, [[]]
    rows, above, far, part = [], None, 0, 0
    for t, glyphs in zip(rec["transliteratedWords"], rec["words"]):
        if t in ("\n", "—"):
            lines += [[]] if t == "\n" else [None, []]
        elif t != "\U00010101":                                                                     # the word divider
            lines[-1].append((t, glyphs))
    for line in lines:
        texts = [t for t, _ in line or () if not R490.is_structural(t)]
        if line is None:
            above, part = None, part + 1
        if not texts:
            continue
        own, has = next(filter(signs.known, texts), None), any(map(R490.is_numeral, texts))
        total, account = texts[0] in TOTALS, any(t.strip("[]").replace("₂", "2") in ACCOUNT for t in texts)
        sign, known = told.get(len(rows), (None, "no entry"))
        if account:
            above, part = None, part + (not total)
        rows.append({"side": name, "tablet": R760.tablet_of(name), "site": rec["site"], "text": " ".join(texts),
                     "known": known, "own": own and R755.kind_of(own), "heading": sign and R755.kind_of(sign),
                     "above": above, "far": far + 1, "part": part, "account": account,
                     "value": R527.parse_quantity(texts, "full")[0] or 0, "fraction": R755.has_a_fraction(texts),
                     "before": before(line) if has else ""})
        if total or has and known == "no entry":
            above = None
        elif own:
            above, far = R755.kind_of(own), 0
        else:
            far += has
        part += total
    return rows


def table(corpus: dict) -> dict:
    """All rows, and the entries: named (a sign for measured or counted things in the row), headed (in the heading),
    free (no known sign, no word of account) and reach (free, with one above in reach). on_side, on_tablet: the kinds of
    all known signs there; first: the first sign of the side, for the rows above it."""
    layer, rows, kinds = R750.prepared(corpus, R490), [], collections.defaultdict(set)
    signs = R750.Signs(layer, R490)
    for name, rec in layer.items():
        if rec["support"] in R750.TABLETS:
            here = side(name, rec, signs)
            for t in filter(signs.known, rec["transliteratedWords"]):
                for key in (name, ("tablet", R760.tablet_of(name))):
                    kinds[key].add(R755.kind_of(t)[0])
            top = next((i for i, r in enumerate(here) if r["own"]), 0)
            rows += [r | {"first": here[top]["own"] if i < top else None} for i, r in enumerate(here)]
    for r in rows:
        r |= {"on_side": kinds[r["side"]], "on_tablet": kinds["tablet", r["tablet"]]}
    entries = [r for r in rows if r["known"] != "no entry"]
    free = [r for r in entries if not r["known"] and not r["account"]]
    return {"rows": rows, "entries": entries, "free": free, "reach": [r for r in free if of(r, "above", M, C)],
            "named": [r for r in entries if r["known"] == "row" and of(r, "own", M, C)],
            "headed": [r | {"above": r["heading"]} for r in entries if r["known"] == "heading"]}


# --------------------------------------------------------------------------------------------------- rates, shares, p
def rate(rows) -> list:                                                                  # [with a fraction, all]
    some = [r["fraction"] for r in rows]
    return [sum(some), len(some)]


def of(row: dict, key: str, *kinds) -> bool:
    return bool(row[key]) and row[key][0] in kinds


def both(rows: list, key: str = "above") -> list:
    return [rate(r for r in rows if of(r, key, k)) for k in (M, C)]


def share(rates: list) -> tuple:
    """(the kind goes on, measured things below measured goods, below counted ones), from four rates of fractions: below
    measured goods, below counted things, in the rows that name measured goods, in those that name counted things"""
    a, b, c, d = rates
    return (a - b) / (c - d), (a - d) / (c - d), (b - d) / (c - d)


def drawn_again(values: list, measure, seed: str) -> list:
    """values: (tablet, column, number); `measure` makes one number or more of the means of the columns. For each of
    these [the number, its 95% limits by drawing the tablets again]"""
    width, rng = 1 + max(i for _, i, _ in values), random.Random(f"r780 {seed}")
    lines, got = collections.defaultdict(lambda: [0.0] * 2 * width), []
    for tablet, i, x in values:
        lines[tablet][i] += x
        lines[tablet][width + i] += 1
    some = list(lines.values())
    for n in range(DRAWS + 1):                                                                # the first: as they are
        added = [sum(x) for x in zip(*(rng.choices(some, k=len(some)) if n else some))]
        if all(added[width:]):
            got.append(measure([x / k for x, k in zip(added, added[width:])]))
    limit = lambda x, q: round(sorted(x)[min(len(x) - 1, int(q * len(x)))], 2)
    return [[round(x[0], 2), limit(x[1:], 0.025), limit(x[1:], 0.975)] for x in zip(*got)]


def dealt_anew(rows: list, seed: str, deals: int = DEALS) -> float:
    """rows: (tablet, in the first group?, a fraction?). How often is the rate of the first group at least as far above
    that of the second if the groups are dealt anew among the blocks (one tablet, one group)?"""
    blocks = collections.defaultdict(lambda: [0, 0])
    for tablet, group, fraction in rows:
        blocks[tablet, group][0] += fraction
        blocks[tablet, group][1] += 1
    values, rng = list(blocks.values()), random.Random(f"r780 {seed}")
    all_k, all_n = map(sum, zip(*values))
    small = 2 * sum(group for _, group in blocks) <= len(values)                      # the group with the fewer blocks

    def gap(some: list) -> float:
        k, n = map(sum, zip(*some))
        return (k / n - (all_k - k) / (all_n - n)) * (1 if small else -1)
    own = [v for (_, group), v in blocks.items() if group == small]
    found = gap(own) - 1e-12
    return (1 + sum(gap(rng.sample(values, len(own))) >= found for _ in range(deals))) / (deals + 1)


def p_of(rows: list, seed: str, second: list | None = None) -> float:
    """dealt_anew() for the kinds above; or, with `second`, for these rows against others"""
    pairs = [(r, True) for r in rows] + [(r, False) for r in second] if second else [
        (r, r["above"][0] == M) for r in rows if of(r, "above", M, C)]
    return round(dealt_anew([(r["tablet"], group, r["fraction"]) for r, group in pairs], seed), 5)


def sign_or_tablet(t: dict) -> dict:
    other = [r for r in t["named"] if of(r, "above", M, C) and r["above"] != r["own"]]
    mixed, bare = [r for r in t["reach"] if {M, C} <= r["on_tablet"]], [r for r in t["free"] if not r["on_side"]]
    back = [r | {"above": (k, "")} for r in bare for k in (M, C) if r["on_tablet"] - {"OTHER"} == {k}]
    return {
        "a known sign for another good than the one above": both(other),
        "of these name a measured good": [sum(of(r, "own", M) for r in other if of(r, "above", k)) for k in (M, C)],
        "tablets with both kinds (p: with and without HT 102)": [len({r["tablet"] for r in mixed}), *both(mixed), p_of(
            mixed, "both kinds"), p_of([r for r in mixed if r["tablet"] != "HT102"], "without HT 102")],
        "above the first sign of a side": both([r for r in t["free"] if r["first"] and not r["above"]], "first"),
        "only the other side has signs, of one kind": [*both(back), p_of(back, "other side")],
        "no known sign on the side": rate(bare),
        "below measured goods against these, p": p_of([r for r in t["reach"] if of(r, "above", M)], "measured", bare),
        "these against below people, p": p_of(bare, "people", [r for r in t["reach"] if r["above"][1] == "people"])}


# ------------------------------------------------------------------------------------------------------ the very good
VALUES = {"size": (len(SIZES) + 1, lambda r: bisect.bisect_left(SIZES, int(r["value"]))),
          "fraction": (2, lambda r: int(r["fraction"]))}


def likely(named: list, how: str):
    """A function of a row: {good: how likely its size (or that it has a fraction) is}, by the rows that name the good
    on other tablets, smoothed towards all measured goods as if three rows more were known"""
    width, value = VALUES[how]
    some = [(r["tablet"], r["own"][1], value(r)) for r in named if of(r, "own", M)]

    @functools.cache
    def chance(tablet: str, v: int) -> dict:
        left = {g: [x == v for t, good, x in some if good == g and t != tablet] for g in R755.KINDS[M]}
        every = [hit for hits in left.values() for hit in hits]
        mean = (sum(every) + 0.5) / (len(every) + 0.5 * width)
        return {g: (sum(hits) + 3 * mean) / (len(hits) + 3) for g, hits in left.items()}
    return lambda r: chance(r["tablet"], value(r))


def fits(rows: list, chance, seed: str) -> float:
    """p: are the amounts likelier under the good above than if the goods are dealt anew among the blocks?"""
    blocks, rng = collections.defaultdict(collections.Counter), random.Random(f"r780 {seed}")
    for r in rows:
        blocks[r["tablet"], r["above"][1]].update({g: math.log(x) for g, x in chance(r).items()})
    goods, total = [g for _, g in blocks], lambda: sum(x[g] for x, g in zip(blocks.values(), goods))
    found, hits = total() - 1e-9, 0
    for _ in range(DEALS // 5):
        rng.shuffle(goods)
        hits += total() >= found
    return round((hits + 1) / (DEALS // 5 + 1), 5)


def very_good(t: dict) -> dict:
    """For the rows below a measured good, by what they name themselves: in how many of 100 it seems to go on (the share
    that makes sizes and fractions likeliest, if the others have amounts like the rows on sides without any known sign),
    and p by either; then where the rows without a sign lie on the scale."""
    below = [r for r in t["reach"] + t["named"] if of(r, "above", M) and not of(r, "own", C)]
    bare, chance = [r for r in t["free"] if not r["on_side"]], {how: likely(t["named"], how) for how in VALUES}
    plain = {how: collections.Counter(map(value, bare)) for how, (_, value) in VALUES.items()}
    usual = lambda r: math.prod((plain[how][value(r)] + 0.5) / (len(bare) + 0.5 * width)
                                for how, (width, value) in VALUES.items())
    often, out, values = collections.Counter(r["own"][1] for r in t["named"] if of(r, "own", M)), {}, []
    for i, name in enumerate(("no known sign", "another good", "the same good")):
        rows = [r for r in below if i == (0 if not r["own"] else 1 if r["own"] != r["above"] else 2)]
        pairs = [(math.prod(chance[how](r)[r["above"][1]] for how in VALUES), usual(r)) for r in rows]
        best = max(range(101), key=lambda s: sum(math.log(s * a + (100 - s) * b) for a, b in pairs))
        out[name] = {"rows": len(rows), "seems to go on, of 100": best} | {
            f"p by the {how}": fits(rows, chance[how], f"{name}, {how}") for how in VALUES}
        for r in rows:                              # how much likelier its size is under the good above than under all
            x = {g: math.log(q) for g, q in chance["size"](r).items()}
            values.append((r["tablet"], i, x[r["above"][1]] - sum(often[g] * x[g] for g in x) / often.total()))
    return out | {"from another good (0) to the same (1), by the size": drawn_again(
        values, lambda x: ((x[0] - x[1]) / (x[2] - x[1]),), "scale")[0]}


def sums(rows: list) -> list:
    """The lists under KU-RO with an entry that names people and one without a known sign: [side, sum of the entries,
    KU-RO's number, entries without a known sign below one that names people]"""
    out = []
    for r in rows:
        if r["text"].startswith("KU-RO "):
            mine = [x for x in rows if (x["side"], x["part"]) == (r["side"], r["part"]) and x["known"] != "no entry"]
            if any(x["own"] == (C, "people") for x in mine) and not all(x["known"] for x in mine):
                out.append([r["side"], float(sum(x["value"] for x in mine)), float(r["value"]), sum(
                    not x["known"] and x["above"] == (C, "people") for x in mine)])
    return out


# ------------------------------------------------------------------------------------------------------- known cases
def named_in_b() -> dict:
    """{place: {kind: [with a smaller unit, all]}}: the rows of Linear B that name such a thing and have their number"""
    path = Path(os.environ.get("LINA_LINEARB_JS") or "nothing")
    if not path.is_file():
        raise SystemExit("R780 --local: LINA_LINEARB_JS must name LinearBInscriptions.js of linearb.xyz")
    kind, out = {sign: k for k, some in IN_B.items() for sign in some}, {}
    for place, _, lines in _load("r761_for_r780", "analysis/r761_linear_b_lists.py").documents(path.parent):
        for line in lines if place in ("KN", "PY") else ():
            for i, t in enumerate(line, 1):
                amount = [*itertools.takewhile(lambda x: x.isdecimal() or x in tuple("TVZSLMNPQ"), line[i:])]
                k = kind.get(re.split("[:;+]", t)[0])
                if k and amount and amount[-1].isdecimal() and line[i + len(amount):][:1] != ["["]:
                    x = out.setdefault(place, {}).setdefault(k, [0, 0])
                    x[:] = x[0] + (not all(map(str.isdecimal, amount))), x[1] + 1
    return out


def linear_b(rates: dict) -> dict:
    """R759's rows directly below a sign, without "women, girls, boys". For each kind above [rows, with a smaller unit,
    clear ones, the kind goes on, the very good goes on]; a row whose word names another thing goes by its unit. And
    how far the kind goes on (share()): [reckoned from the units, by the labels]."""
    with LABELS.open(encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader((x for x in fh if not x.startswith("#")), delimiter="\t")
                if r["between"] == "nothing" and not r["formula"]]

    def count(kinds: tuple, places: str = "KN PY MY TH") -> list:
        some = [r for r in rows if any(r["sign_above"] in IN_B[k] for k in kinds) and r["archive"] in places]
        clear, unit = [r for r in some if r["what_it_counts"] != "not clear"], lambda r: bool(r["has_a_smaller_unit"])
        same = lambda r: (r["what_it_counts"] in ("goes on", "another sort", "back to an earlier good")
                          or unit(r) == (kinds != (C,)))
        return [len(some), sum(map(unit, some)), len(clear), sum(map(same, clear)),
                sum(r["what_it_counts"] == "goes on" for r in clear)]
    out = {"below foods and spices": count((M,)), "below people, animals, cloth": count((C,))}
    for name, kinds in (("KN", (M,)), ("PY", (M,)), ("PY, metal and wool too", (M, METAL))):
        here, of_b = name[:2], rates[name[:2]]
        (n, k, clear, on, _), (n2, k2, clear2, on2, _) = count(kinds, here), count((C,), here)
        named = [sum(of_b[x][0] for x in kinds) / sum(of_b[x][1] for x in kinds), of_b[C][0] / of_b[C][1]]
        out[name] = [round(share([k / n, k2 / n2, *named])[0], 2), round(on / clear + on2 / clear2 - 1, 2)]
    return out | {"rows with a sign": rates}


def made_up(t: dict, on: float, real: float) -> list:
    """Lists on Linear A's own tablets: a part `on` goes on with the kind above, in the others a third of the rows hold
    something measured. Each tablet gets the rate of fractions of one that names measured goods. [the middle of share(),
    in how many of SETS it is as strong as Linear A's `real`: as high, and p at most 0.001]"""
    rng, named, got, strong = random.Random(f"r780 {on}"), t["named"], [], 0
    tablets = sorted({r["tablet"] for r in named + t["reach"]})
    rates = [k / n for x in tablets for k, n in [rate(r for r in named if of(r, "own", M) and r["tablet"] == x)] if n]
    (k, n), mean = both(named, "own")[1], lambda values: sum(values) / len(values)
    for _ in range(SETS):
        high, goes_on = {x: rng.choice(rates) for x in tablets}, collections.defaultdict(lambda: rng.random() < on)
        fraction = lambda r, measured: rng.random() < (high[r["tablet"]] if measured else k / n)
        names = [mean([fraction(r, x == M) for r in named if r["own"][0] == x]) for x in (M, C)]
        rows = [(r["tablet"], r["above"][0] == M, fraction(r, r["above"][0] == M if goes_on[
            r["tablet"], r["above"][0]] else rng.random() < 1 / 3)) for r in t["reach"]]
        got.append(share([*(mean([f for _, above, f in rows if above == x]) for x in (True, False)), *names])[0])
        strong += got[-1] >= real and dealt_anew(rows, f"{on} {len(got)}", 2000) <= 0.001
    return [round(sorted(got)[SETS // 2], 2), strong]


def with_people(t: dict) -> dict:
    """{word: [[side, number]]}: the whole words in rows without a known sign, below a sign for people, with a whole
    number of two or more (R755 has those with a sign). Not HT 102, whose rows may count barley"""
    out = collections.defaultdict(list)
    for r in t["free"]:
        if r["above"] and r["above"][1] == "people" and r["tablet"] != "HT102" and r["before"] == PLAIN and (
                r["value"] > 1 and not r["fraction"]):
            for w in r["text"].split():
                if "-" in w and "+" not in w:
                    out[w].append([r["side"], int(r["value"])])
    return dict(sorted(out.items()))


def build(rates: dict | None) -> dict:
    t = table(json.loads(CORPUS.read_text(encoding="utf-8")))
    reach, named = t["reach"], t["named"]
    place = lambda r: f"sign in the {r['known']}" if r["known"] else "no known sign, " + (
        "a word of account" if r["account"] else f"{r['above'][0]} above" if r["above"] else "none above")
    cuts = {"no known sign": reach, **{x: [r for r in reach if r["before"] == x] for x in (PLAIN, UNREAD, BROKEN)},
            "sign in the heading": t["headed"], "without cloth": [r for r in reach if r["above"][1] != "cloth"],
            "Haghia Triada": [r for r in reach if r["site"] == R750.HT], "HT 102 below barley": [
                r | {"above": (M, "grain")} if r["tablet"] == "HT102" else r for r in reach],
            "fourth row and further down": [r for r in reach if r["far"] > 3]}
    less = {x: [r for r in reach if r["tablet"] != x] for x in sorted({r["tablet"] for r in reach})}
    most = min(less, key=lambda x: (lambda a, b: a[0] / a[1] - b[0] / b[1])(*both(less[x])))
    shares = drawn_again([(r["tablet"], first + (r[key][0] == C), r["fraction"]) for rows, key, first in (
        (reach, "above", 0), (named, "own", 2)) for r in rows], share, "shares")
    return json.loads(json.dumps({
        "round": "r780", "post_hoc": True,
        "rows": {"all": len(t["entries"]), **collections.Counter(map(place, t["entries"]))},
        "fractions": {"sign in the row": both(named, "own"), **{x: both(rows) for x, rows in cuts.items()}},
        "p": {x: p_of(rows, x) for x, rows in cuts.items()} | {"without the tablet that matters most": [
            most, p_of(less[most], "one tablet less")]},
        "good by good [sign in the row, no known sign]": {x: [rate(r for r in some if r[key][1] == x) for some, key in (
            (named, "own"), (reach, "above"))] for x in (*R755.KINDS[M], *R755.KINDS[C])},
        "shares": dict(zip(("the kind goes on", "measured below measured goods", "below counted things"), shares)),
        "sign or tablet": sign_or_tablet(t), "the very good": very_good(t), "sums": {"lists": sums(t["rows"])},
        "words that stand with several people by this rule": with_people(t),
        "linear_b": linear_b(rates or named_in_b()), "made-up lists": {
            name: made_up(t, on, shares[0][0]) for name, on in (("nothing goes on", 0), ("half goes on", 0.5))}}))


def results_lines(d: dict) -> list:
    return ["R780 -- HOW FAR DOES A SIGN FOR GOODS REACH? (post hoc)", *(
        line for part, values in d.items() if isinstance(values, dict) for line in (
            "", part.upper(), *(f"   {k}: {json.dumps(v, ensure_ascii=False)}" for k, v in values.items())))]


def main(args: list) -> None:
    if args not in ([], ["--local"]):
        raise SystemExit(__doc__)
    d = build(None if args else json.loads(OUT_JSON.read_text(encoding="utf-8"))["linear_b"]["rows with a sign"])
    FOLDER.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
