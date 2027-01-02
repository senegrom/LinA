"""
R776, ADDED ON 2 JANUARY 2027 -- HOW OFTEN DOES ONE TABLET NAME DIFFERENT GOODS? (post hoc)
===========================================================================================

N. Correll (15 December 2026) counted 2.0 kinds of goods on a tablet of Haghia Triada, 1.2 at Pylos and 1.1 at Knossos.
Is that how the offices worked, or only that the tablets of Haghia Triada are longer? I. Schoep (2002, 69) had seen by
eye that Linear A's tablets "mostly contain multiple entries which relate to different commodities".

THE COUNT. Two rows with goods on one tablet: how often do they name different goods? A row is what stands with one
number, and it names the goods whose signs stand in it (a heading does not count). For each tablet with two such rows or
more the share of its pairs of rows that have no good in common; then the mean over the tablets, so that a long tablet
counts no more than a short one. 95%: the tablets drawn again. Beside it Correll's number, the kinds on a tablet.

THE KINDS are R772's eleven: grain, figs, olives, oil, wine, spices (with CYP), people, animals, cloth (with wool),
vessels, hides; in Linear B also metal, arms, chariots and wheels, and every other sign for a good by itself. People are
no goods here. STATES counts it in other ways; AS_LONG weighs the tablets of a place so that as many of them have two,
three, four to six, or more rows with goods as at Haghia Triada.

THE FAIR COUNT: ABOVE. So far only rows that name a good were asked, and Linear A often writes the sign once for a whole
list (R780): a list of one good then has no two rows with a sign and is not in the count. A fresh reader objected to
that on 2 January 2027, and was right: more than half of the lead over Pylos came from it. So ABOVE lets a row that has
a number and only a word, or nothing, beside it take the goods last named above it, in a heading too. A sign by itself
that is no known good, a total, a ruled line and the end of a side end their reach. Lost signs and the notes of editors
are passed over, in both scripts. ABOVE_UNREAD is the same with the signs that nobody understands as kinds of their own.
LEAD is by how much Haghia Triada is ahead of a place, with its 95% (the tablets of both drawn again), and the same for
tablets as long.

An independent check had thought of this measure and counted it first, with a program and a list of kinds of its own.

Usage: r776_goods_on_one_tablet.py            Linear A; keeps the numbers of Linear B that stand in the report
       r776_goods_on_one_tablet.py --local    makes these as well; needs LINA_LINEARB_JS (R761's two files)
"""
from __future__ import annotations

import importlib.util
import itertools
import json
import os
import random
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "reports" / "r776" / "goods_on_one_tablet.json"
OUT_RESULTS = ROOT / "analysis" / "r776_goods_on_one_tablet_results.txt"
SEED, DRAWS = 77602, 4000


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R772 = _load("r772_for_goods", "analysis/r772_scribes_and_goods.py")
HT, KHANIA, ELSEWHERE, KNOSSOS, PYLOS = R772.HT, "Khania", "all but Haghia Triada", "Knossos", "Pylos"
OTHERS_OF_B = {name: re.compile(pattern) for name, pattern in {
    "oil": r"\*130", "wine": r"\*131", "animals": r"EQU|CERV", "metal": r"AES|AUR|ARG|\*14[01]|\*167",
    "arms": r"ARM|GAL|GUP|PUG|HAS|SAG|JAC|ARC|GLA",
    "chariots and wheels": r"BIG|CUR|CAPS|ROTA|\*24[0-3]|\*253"}.items()}
OWN_SIGN = re.compile(r"(?!LUNA|CMS|VS1B)(?:[A-Z]{3,}|[A-Z0-9]+(?:±[A-Z0-9]+)+|\*[12]\d\d)")
SMALLER = set("TVZSLMNPQ")                                                             # the smaller units of an amount
NOT_UNDERSTOOD, UNREAD, SHORT = re.compile(r"\*\d{3}[A-Z]?(?:\+.*)?"), "not understood: ", "by a syllable: "
SYLLABLES = ("RI", "KE", "O", "ME")                       # goods on the tablets Ma of Pylos; and SA, flax, on any there

TOTALS_OF_B = {"to-so", "to-sa", "to-so-de", "to-sa-de"}
ALONE = re.compile(r"[djkmnpqrstwz]?[aeiou][234]?|(?:[dnt]w|pt)[aeo]|\*\d+[a-z]?")            # a syllable, *56: no note

STATES = MAIN, ABOVE, ABOVE_UNREAD, OIL, APART, WITH_PEOPLE, SAME_KINDS, WITH_UNREAD, WITH_SYLLABLES, WHOLE = (
    "as said", "a row without a sign takes the one above",
    "the same with the signs that nobody understands as kinds of their own", "oil and olives one kind",
    "every animal a kind of its own", "people a kind as well", "only the kinds that Linear A's signs name",
    "signs that nobody understands as kinds of their own", "what Pylos writes by a syllable as well",
    "tablets without a break")
LENGTHS = {"2": (2, 2), "3": (3, 3), "4 to 6": (4, 6), "7 or more": (7, 10 ** 6)}
NO_SHEEP, LONG, AS_LONG, KINDS, LEAD, FAIR = (
    ", without the tablets of sheep (series D)", "by the number of rows with goods", "as long as at Haghia Triada",
    "kinds on a tablet, people one of them", "by how much Haghia Triada is ahead", ", the sign above counted")


# ---------------------------------------------------------------------------------------------------------- the tablets
def sign_of_a(token: str, glyphs: str) -> tuple | None:
    """(the kind, the sign by itself) of a sign for goods of Linear A; an animal by the number of its sign, AB 21, 22,
    23 or 85, with and without a mark of sex"""
    kind = R772.good(token, glyphs)
    if kind == "animals":
        numbers = (re.search(r"AB(\d+)", unicodedata.name(c, "")) for c in glyphs)
        return kind, next((m[1] for m in numbers if m), token)
    return (kind, token) if kind else (UNREAD + token.split("+")[0], token) if NOT_UNDERSTOOD.fullmatch(token) else None


def tablets_of_a(corpus: dict) -> dict:
    """{(place, tablet): {"lines": each line of its sides as line_of_a() has it, None for a ruled line and the end of a
    side; "kinds": how many goods R772 finds on the tablet; "whole": whether nothing is lost on it}}"""
    out = {}
    for name, sides in R772.sides_of(corpus, lambda tablet: True).items():
        out[sides[0]["site"], name] = {
            "lines": [row and line_of_a(row) for side in sides for row in (*R772.rows(side), None)], "kinds": len(
                R772.goods_of(sides)), "whole": not any(R772.LOST in "".join(side["words"]) for side in sides)}
    return out


def line_of_a(row: list) -> tuple:
    """(its signs for goods, whether it has a number, a sign by itself that is no known good, a total)"""
    left = [x for x in row if not R772.is_number(*x) and x[1].replace(R772.LOST, "").strip()]
    return ({x for x in itertools.starmap(sign_of_a, row) if x}, any(R772.is_number(*x) for x in row), any(
        "-" not in token and not sign_of_a(token, glyphs) for token, glyphs in left), any(
            token.strip("[]") in R772.TOTALS for token, _ in left))


def sign_of_b(token: str, syllables: tuple = ()) -> tuple | None:
    """(the kind, the sign by itself) of a sign for goods of Linear B"""
    head = R772.bare(token)
    kind = R772.good_of_b(token) or next((k for k, p in OTHERS_OF_B.items() if p.fullmatch(head)), None)
    if kind or OWN_SIGN.fullmatch(head):
        return kind or head, head
    return (SHORT + token, token) if token in syllables else None


def lines_of_b(lines: list, syllables: tuple = ()) -> list:
    """The same four of each row, that is of what stands before one number or one amount in measures; and of what is
    left at the end of a line, as a heading. An amount that breaks off behind a measure is no number"""
    out = []
    for line in lines:
        row, unit = [set(), False, False, False], False
        for token in [t for t in line if t not in ("[", "]")] + [""]:
            if not token or row[1] and not unit and token not in SMALLER:             # the amount is over, a row ends
                out.append((row[0], row[1] and not unit, *row[2:]))
                row = [set(), False, False, False]
            unit, sign = token in SMALLER, sign_of_b(token, syllables)
            row[0] |= {sign} - {None}
            row[1] |= token.isdecimal()
            row[2] |= not sign and not unit and bool(ALONE.fullmatch(R772.bare(token).lower()))
            row[3] |= R772.bare(token) in TOTALS_OF_B
    return [row for row in out if any(row)]


def tablets_of_b(documents: list) -> dict:
    """The same of Knossos and Pylos, from R761's documents, without sealings and jars (series W, Z); "series": D for
    the tablets of sheep at Knossos"""
    out = {}
    for place, label, lines in documents:
        series = re.match(r"\S+ ?([A-Z]?[a-z]?)", label)[1]
        if place in ("KN", "PY") and series[:1] not in ("W", "Z"):
            syllables = () if place == "KN" else ("SA", *SYLLABLES) if series == "Ma" else ("SA",)
            every = {x[0] for line in lines for token in line if (x := sign_of_b(token))}
            out[{"KN": KNOSSOS, "PY": PYLOS}[place], label] = {
                "lines": lines_of_b(lines, syllables), "kinds": len(every), "series": series[:1] * (place == "KN"),
                "whole": not any(re.search(r"[\[\]]", token) for line in lines for token in line)}
    return out


# ------------------------------------------------------------------------------------------------------------ the count
def named(row: set, state: str = MAIN) -> set:
    """The goods that a row names, as a state counts them"""
    out = set()
    for kind, sign in row:
        if (state == SAME_KINDS and kind not in R772.KINDS or kind == "people" and state != WITH_PEOPLE
                or kind.startswith(UNREAD) and state not in (WITH_UNREAD, ABOVE_UNREAD)
                or kind.startswith(SHORT) and state != WITH_SYLLABLES):
            continue
        out.add(sign if (kind, state) == ("animals", APART) else "oil" if (kind, state) == ("olives", OIL) else kind)
    return out


def rows_of(tablet: dict, state: str = MAIN) -> list:
    """The goods of each row with a number, as a state counts them, of those that have any"""
    out, above = [], set()
    for signs, number, alone, total in (line or (set(), False, False, True) for line in tablet["lines"]):
        own = named(signs, state)
        if number:
            out.append(above if state in (ABOVE, ABOVE_UNREAD) and not (signs or alone or total) else own)
        if signs or alone or total:
            above = set() if total else own
    return [x for x in out if x]


def different(tablet: dict, state: str = MAIN) -> tuple | None:
    """(the share of the pairs of rows with goods that have no good in common, the number of such rows), or None"""
    rows = rows_of(tablet, state)
    if len(rows) < 2 or state == WHOLE and not tablet["whole"]:
        return None
    pairs = [a.isdisjoint(b) for a, b in itertools.combinations(rows, 2)]
    return sum(pairs) / len(pairs), len(rows)


mean = lambda values: sum(values) / len(values)
inside = lambda found: {k: [x for x, n in found if a <= n <= b] for k, (a, b) in LENGTHS.items()}


def with_95(groups: list, weights: list | None = None, digits: int | None = None) -> list:
    """[the mean, and its 95% limits if the values are drawn again, of 100 (or with so many digits)]. groups: one list
    of values, or some, drawn each by itself, whose means have these weights (1 and -1: the first less the second)"""
    rng, weights = random.Random(SEED), weights or [1]
    whole = sum(w for w in weights if w > 0)
    one = lambda draw: sum(w * mean(draw(x)) for w, x in zip(weights, groups) if w) / whole
    draws = sorted(one(lambda x: rng.choices(x, k=len(x))) for _ in range(DRAWS))
    at = one(lambda x: x), draws[DRAWS // 40], draws[-1 - DRAWS // 40]
    return [round(x, digits) if digits else round(100 * x) for x in at]


def measured(tablets: list, first: list = ()) -> dict:
    """All numbers of one place: [the mean share of 100, its 95%, how many tablets]. first: Haghia Triada's tablets, if
    this place is to be held against them"""
    out, parts = {}, {"": tablets}
    if any(t.get("series") == "D" for t in tablets):
        parts[NO_SHEEP] = [t for t in tablets if t["series"] != "D"]
    shares = lambda some, state: [x for t in some if (x := different(t, state))]
    here = {state: shares(first, state) for state in STATES[:3]}
    for part, some in parts.items():
        of = {state: shares(some, state) for state in (STATES if not part else STATES[:5])}
        out |= {state + part: [*with_95([[x for x, _ in found]]), len(found)] for state, found in of.items() if found}
        ahead = {state: with_95([[x for x, _ in found] for found in (here[state], of[state])], [1, -1])
                 for state in here if first}
        for state, fair in ((MAIN, ""), (ABOVE, FAIR)):
            groups, long = inside(of[state]), inside(here[state])
            out[LONG + fair + part] = {k: [round(100 * mean(x)) if x else None, len(x)] for k, x in groups.items()}
            if first and all(groups.values()):
                like = [len(x) for x in long.values()]
                out[AS_LONG + fair + part] = [*with_95([*groups.values()], like), len(of[state])]
                ahead[f"{state}, tablets as long"] = with_95(
                    [*long.values(), *groups.values()], [*like, *(-n for n in like)])
        out |= {LEAD + part: ahead} if first else {}
    kinds = [t["kinds"] for t in tablets if t["kinds"]]
    return out | {KINDS: [*with_95([kinds], digits=2), len(kinds)]}


# ----------------------------------------------------------------------------------------------------------- the report
def build(of_b: dict | None) -> dict:
    every = tablets_of_a(json.loads(R772.CORPUS.read_text(encoding="utf-8")))
    of_a = {name: measured([t for (place, _), t in every.items() if place == name or name == ELSEWHERE and place != HT])
            for name in (HT, KHANIA, ELSEWHERE)}
    if of_b is None:
        path = Path(os.environ.get("LINA_LINEARB_JS") or "nothing")
        if not path.is_file():
            raise SystemExit("R776 --local: LINA_LINEARB_JS must name LinearBInscriptions.js of linearb.xyz")
        there = tablets_of_b(_load("r761_for_goods", "analysis/r761_linear_b_lists.py").documents(path.parent))
        of_b = {name: measured([t for (place, _), t in there.items() if place == name], [
            t for (place, _), t in every.items() if place == HT]) for name in (PYLOS, KNOSSOS)}
    return json.loads(json.dumps({"round": "r776", "added": "2027-01-02", "post_hoc": True, "linear_a": of_a,
                                  "linear_b": of_b}))


def results_lines(d: dict) -> list:
    out = ["R776, ADDED ON 2 JANUARY 2027 -- HOW OFTEN DOES ONE TABLET NAME DIFFERENT GOODS? (post hoc)", "",
           "Of 100 pairs of rows with goods on one tablet so many name different goods: the mean of the tablets that",
           "have two such rows or more (95%; how many tablets)"]
    for script in ("linear_a", "linear_b"):
        for place, x in d[script].items():
            out += ["", f"{place}: {KINDS} {{}} ({{}} to {{}}; {{}} tablets)".format(*x[KINDS])]
            out += [f"   {name}: " + ("{} ({} to {}; {})".format(*v) if isinstance(v, list) else ", ".join(
                f"{k}: " + ("{} ({})" if len(y) == 2 else "{} ({} to {})").format(*y) for k, y in v.items()))
                for name, v in x.items() if name != KINDS]
    return out


def main(args: list) -> None:
    if args not in ([], ["--local"]) or not args and not OUT_JSON.is_file():
        raise SystemExit(__doc__)
    d = build(None if args else json.loads(OUT_JSON.read_text(encoding="utf-8"))["linear_b"])
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
