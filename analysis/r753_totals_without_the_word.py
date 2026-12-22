"""
R753 (registered: docs/R753_TOTALS_WITHOUT_THE_WORD_REGISTRATION.md): ARE THERE TOTALS WITHOUT THE WORD KU-RO?
==================================================================================================================

Why. KU-RO is known to mean "total" by arithmetic alone: its number is the sum of a list. A list can have its total
without the word, at its head or at its end. If numbers of that kind can be found, by counting, the words beside them
get a meaning the same way as KU-RO did. Rounds before this one tried single tablets (R506, R549), never the corpus.

Lists. The rows of the digital text (the editors' entries, R747) of every tablet and bar, face by face. A list ends at
a ruled line and at a row with KU-RO or PO-TO-KU-RO. A list that such a row closes does not count here, nor does the
last list of a face if the next face has such a row with fewer than three numbers before it, whose total may be that of
this list. The others count if they are whole and have three numbers or more. A list is not whole if a sign is lost
beside a number, if a row is wholly lost, if a row without a number ends in a lost sign (its number may be what is
lost), if a row has two whole numbers, or if it has a fraction sign without a value.

What is counted. HEAD: the first number of a list against the sum of all that follow. END: the last number against the
sum of all that go before; only where that sum is 10 or more. The difference is taken in steps of the list: 1, or 5,
10, 50, 100 if every number of the list is a multiple of that, so that round numbers do not fit for their roundness.

The chance level is taken from near misses. A number that is no total misses the sum by one, two or five steps as
easily as by none. Among the differences from -5 to +5 steps the zero gets one eleventh by chance. (The number need not
have been what it is, so that the null can occur, and the fits themselves are not part of the expected number.)

T1 decides: HEAD and END together; TOTALS_WITHOUT_THE_WORD if p <= 0.01, else NOT_SHOWN. HT 8, whose two lists gave the
idea, does not count and is shown beside. Beside it without weight as well: lists with smaller sums, the two faces of a
tablet read as one list, and the uncorrected corpus.

Two controls: KU-RO's own numbers against the lists that they close; and the tablets with KU-RO put to T1's count with
the word taken for any other. The calibration: how often T1 passes when the heads and ends are dealt among the lists.
The power: the same with so many of the cases made to fit exactly, and made to miss as KU-RO's own numbers do.

Usage: r753_totals_without_the_word.py [--design]    (standard library only; some seconds)
--design prints the numbers of cases, the controls, the calibration and the power, and nothing of T1.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_JSON = ROOT / "reports" / "r753" / "totals_without_the_word.json"
OUT_RESULTS = ROOT / "analysis" / "r753_totals_without_the_word_results.txt"
TABLETS = ("Tablet", "3-sided bar", "4-sided bar", "Lames (short thin tablet)")
LOST = "\U0001076b"
FRACTION_SIGNS = {chr(c) for c in range(0x10740, 0x10756)}
RULE = "—"
TOTALS = ("KU-RO", "PO-TO-KU-RO")
KNOWN = ("HT8a", "HT8b", "HT8")          # the tablet that gave the idea
STEPS = (100, 50, 10, 5)
WINDOW = 5
LEAST = 10                          # T1: the other numbers sum to this or more
LINE = 0.01
SEED = 753
ONE = 240                           # numbers are kept in 240ths, so that every fraction with a value is whole


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# --------------------------------------------------------------------------------------------------------- the lists
def rows(rec: dict) -> list:
    """The rows of a record: lists of (token, glyphs)."""
    out = [[]]
    for t, g in zip(rec["transliteratedWords"], rec["words"]):
        if t == "\n":
            out.append([])
        else:
            out[-1].append((t, g))
    return [r for r in out if r]


def ends_lost(token: str, glyphs: str) -> bool:
    """Whether a sign is lost at the end of a token; an illegible sign, written [?], is not lost."""
    return token.endswith((LOST, "[")) or glyphs.endswith(LOST) and not token.endswith("?]")


def begins_lost(token: str, glyphs: str) -> bool:
    return token.startswith((LOST, "]")) or glyphs.startswith(LOST) and not token.startswith("[?")


def read_row(row: list, r527) -> dict:
    """A row's words, its number in 240ths (None without one), and whether the row leaves its list whole."""
    tokens = [t for t, _ in row]
    number, _, _ = r527.parse_quantity(tokens, "full")
    counts = [r527.is_int_token(t) or r527.token_fraction(t, "full") is not None for t in tokens]
    words = [t for t, c in zip(tokens, counts) if not c and t not in r527.SEP and t not in r527.DIVIDER_GLYPHS
             and t not in (LOST, r527.APPROX)]
    beside = any(c and (LOST in t + g or i and ends_lost(*row[i - 1]) or i + 1 < len(row) and begins_lost(*row[i + 1]))
                 for i, (c, (t, g)) in enumerate(zip(counts, row)))
    # a row without a number: nothing in it but lost signs, or it breaks off where its number would stand
    torn = number is None and (not words and any(LOST in t + g for t, g in row) or tokens[-1].endswith((LOST, "["))
                               or row[-1][1].endswith(LOST))
    lost = (beside or torn or sum(map(r527.is_int_token, tokens)) > 1
            or any(FRACTION_SIGNS & set(t) for t in tokens))
    return {"words": words, "number": None if number is None else int(ONE * number), "lost": lost,
            "rule": RULE in tokens, "total": any(t.strip("[]") in TOTALS for t in tokens)}


def total_opens(read: list) -> bool:
    """Whether the first KU-RO of a face has fewer than three numbers of that face before it, since a ruled line."""
    numbers = 0
    for r in read:
        if r["total"]:
            return numbers < 3
        numbers = 0 if r["rule"] else numbers + (r["number"] is not None)
    return False


def faces(layer: dict, r527, joined: bool = False) -> list:
    """(name, site, rows, whether the next face may have the total of the last list) of every tablet and bar; with
    `joined` the faces a and b as one."""
    fit = {rid: rec for rid, rec in layer.items() if rec["support"] in TABLETS
           and len(rec["transliteratedWords"]) == len(rec["words"])}
    read = {rid: [read_row(r, r527) for r in rows(rec)] for rid, rec in fit.items()}
    out = []
    for rid, rec in fit.items():
        stem, face = rid[:-1], rid[-1]
        if joined and face == "a" and stem + "b" in fit:
            out.append((stem, rec["site"], read[rid] + read[stem + "b"], False))
        elif not (joined and face == "b" and stem + "a" in fit):
            after = read.get(stem + chr(ord(face) + 1), []) if face in "abc" else []
            out.append((rid, rec["site"], read[rid], total_opens(after)))
    return out


def lists(some: list, masked: bool = False) -> tuple:
    """(the lists without KU-RO, the lists that a row of KU-RO closes with its number at the end), whole ones of three
    numbers or more. Each number has the words of its row and of the rows without a number that stand before it. With
    `masked` the rows of KU-RO are rows like others."""
    plain, closed = [], []
    for name, site, read, total_follows in some:
        new = lambda: {"document": name, "site": site, "numbers": [], "words": [], "lost": False}
        now, waiting = new(), []
        for row in [*read, None]:
            if row and not row["rule"] and (masked or not row["total"]):
                now["lost"] |= row["lost"]
                waiting += row["words"]
                if row["number"] is not None:
                    now["numbers"].append(row["number"])
                    now["words"].append(waiting)
                    waiting = []
                continue
            if row and row["total"]:
                if row["number"] is not None:
                    closed.append({**now, "numbers": [*now["numbers"], row["number"]],
                                   "words": [*now["words"], row["words"]], "lost": now["lost"] or row["lost"]})
            elif row or masked or not total_follows:
                plain.append(now)
            now, waiting = new(), []
    whole = lambda xs: [x for x in xs if not x["lost"] and len(x["numbers"]) >= 3]
    return whole(plain), whole(closed)


# --------------------------------------------------------------------------------------------------------- the count
def step(numbers: list) -> int:
    return next((s for s in STEPS if all(x % (s * ONE) == 0 for x in numbers)), 1)


def miss(number: int, rest: int, unit: int) -> int:
    """By how many steps a number misses the sum of the rest; half a step up counts as none, half a step down as one."""
    u = unit * ONE
    return -((u - 2 * (number - rest)) // (2 * u))


def at_least(k: int, n: int, p: float) -> float:
    return min(1.0, sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)))


def spike(misses: list) -> dict:
    near = [m for m in misses if abs(m) <= WINDOW]
    fit = sum(m == 0 for m in near)
    return {"cases": len(misses), "within_five_steps": len(near), "fit": fit,
            "expected": round((len(near) - fit) / (2 * WINDOW), 2),
            "p": at_least(fit, len(near), 1 / (2 * WINDOW + 1))}


def heads_and_ends(found: list, small: bool = False) -> list:
    """The cases: (list, "HEAD" or "END", the number, the sum of the others, the miss); with `small` those whose sum
    is below ten instead of the others."""
    out = []
    for x in found:
        numbers, unit = x["numbers"], step(x["numbers"])
        for which, number in (("HEAD", numbers[0]), ("END", numbers[-1])):
            rest = sum(numbers) - number
            if (rest < LEAST * ONE) == small:
                out.append((x, which, number, rest, miss(number, rest, unit)))
    return out


def misses(cases: list) -> list:
    return [c[4] for c in cases]


# ------------------------------------------------------------------------------------------ controls and the power
def controls(some: list) -> dict:
    closed = lists(some)[1]
    names = {name for name, _, read, _ in some if any(r["total"] for r in read)}
    masked = lists([f for f in some if f[0] in names], masked=True)[0]
    cases = heads_and_ends(masked)
    own = misses([c for c in heads_and_ends(closed) if c[1] == "END"])
    return {"lists_that_the_word_closes": len(closed), "its_own_numbers": spike(own), "its_own_misses": sorted(own),
            "the_word_taken_for_any_other": {**spike(misses(cases)), "found": sorted(
                f"{c[0]['document']} {c[1]}" for c in cases if c[4] == 0)}}


def dealt(cases: list, rng: random.Random) -> list:
    """The misses when the heads and ends are dealt among the lists."""
    numbers = rng.sample([c[2] for c in cases], len(cases))
    return [miss(n, c[3], step([n, *c[0]["numbers"]])) for n, c in zip(numbers, cases)]


def power(cases: list, own: list, rng: random.Random, sets: int) -> dict:
    """How often T1 passes if so many of the cases were totals: exact ones, and such as miss like KU-RO's own."""
    out = {}
    for n in (0, 3, 4, 5, 8, 12):
        passed = [0, 0]
        for _ in range(sets):
            chance, places = dealt(cases, rng), rng.sample(range(len(cases)), n)
            for which in (0, 1):
                made = list(chance)
                for i in places:
                    made[i] = rng.choice(own) if which else 0
                passed[which] += spike(made)["p"] <= LINE
        out[str(n)] = {"exact": round(passed[0] / sets, 3), "as_sloppy_as_ku_ro": round(passed[1] / sets, 3)}
    return out


def design(layer: dict, r527, rng: random.Random, sets: int = 1000) -> dict:
    some = faces(layer, r527)
    plain = [x for x in lists(some)[0] if x["document"] not in KNOWN]
    cases, c = heads_and_ends(plain), controls(some)
    return {"faces": len(some), "with_three_numbers_or_more": sum(sum(r["number"] is not None for r in read) >= 3
                                                                  for _, _, read, _ in some),
            "lists": len(plain), "at_haghia_triada": sum(x["site"] == "Haghia Triada" for x in plain),
            "cases": len(cases), "controls": c, "power": power(cases, c["its_own_misses"], rng, sets)}


# --------------------------------------------------------------------------------------------------------- the outcome
def place(x: dict, which: str) -> set:
    """The words of two signs or more that stand with the first or the last number of a list."""
    return {w for w in x["words"][0 if which == "HEAD" else -1] if "-" in w}


def show(cases: list) -> list:
    """The cases that fit, with the words beside the number, and for every word of two signs or more in how many of
    these cases it stands in that place without a fit."""
    out, of = [], lambda n: str(Fraction(n, ONE))
    for x, which, number, rest, m in cases:
        if m == 0:
            missed = lambda w: sum(c[1] == which and c[4] != 0 and w in place(c[0], which) for c in cases)
            out.append({"document": x["document"], "which": which, "number": of(number), "sum_of_the_others": of(rest),
                        "numbers": list(map(of, x["numbers"])), "words": x["words"][0 if which == "HEAD" else -1],
                        "stand_there_without_a_fit": {w: missed(w) for w in sorted(place(x, which))}})
    return out


def with_totals(found: list) -> list:
    """The words of two signs or more that stand with fitting numbers in two documents or more."""
    where = collections.defaultdict(set)
    for f in found:
        for w in f["stand_there_without_a_fit"]:
            where[w].add(f["document"].rstrip("abcd"))
    return sorted(w for w, documents in where.items() if len(documents) >= 2)


def outcome(layer: dict, r527) -> dict:
    every = lists(faces(layer, r527))[0]
    plain = [x for x in every if x["document"] not in KNOWN]
    joined = [x for x in lists(faces(layer, r527, joined=True))[0] if x["document"] not in KNOWN]
    cases = heads_and_ends(plain)
    t1, found = spike(misses(cases)), show(cases)
    beside = {"smaller sums": heads_and_ends(plain, small=True), "faces read as one": heads_and_ends(joined)}
    known = [x for x in every if x["document"] in KNOWN]
    return {"T1": {**t1, "label": "TOTALS_WITHOUT_THE_WORD" if t1["p"] <= LINE else "NOT_SHOWN", "found": found,
                   "words_that_stand_with_totals": with_totals(found)},
            "beside": {**{k: {**spike(misses(cs)), "found": show(cs)} for k, cs in beside.items()},
                       "HT 8": [[c[0]["document"], c[1], str(Fraction(c[2], ONE)), str(Fraction(c[3], ONE)), c[4]]
                                for small in (False, True) for c in heads_and_ends(known, small)]}}


def results_lines(d: dict) -> list:
    x, c = d["design"], d["design"]["controls"]
    line = lambda t: (f"{t['cases']} cases, {t['within_five_steps']} within five steps, {t['fit']} fit, "
                      f"{t['expected']} expected, p = {t['p']:.3g}")
    out = ["R753 -- TOTALS WITHOUT THE WORD KU-RO (registered)", "",
           f"{x['faces']} faces of tablets and bars, {x['with_three_numbers_or_more']} with three numbers or more; "
           f"{x['lists']} whole lists without the word (HT 8 apart), {x['at_haghia_triada']} at Haghia Triada",
           f"control 1, KU-RO's own numbers ({c['lists_that_the_word_closes']} lists): {line(c['its_own_numbers'])}",
           f"control 2, the word taken for any other: {line(c['the_word_taken_for_any_other'])}: "
           + ", ".join(c["the_word_taken_for_any_other"]["found"]),
           "how often T1 passes if so many of the cases are totals, exact ones / as sloppy as KU-RO's: "
           + "; ".join(f"{n}: {v['exact']} / {v['as_sloppy_as_ku_ro']}" for n, v in x["power"].items())]
    for name, title in (("current", "THE CURRENT CORPUS"), ("uncorrected", "THE UNCORRECTED CORPUS, WITHOUT WEIGHT")):
        r = d[name]
        out += ["", title, f"T1, heads and ends of lists: {line(r['T1'])}: {r['T1']['label']}"]
        out += [f"   {json.dumps(f, ensure_ascii=False)}" for f in r["T1"]["found"]]
        out += [f"   words that stand with totals in two documents or more: {r['T1']['words_that_stand_with_totals']}"]
        for key in ("smaller sums", "faces read as one"):
            out += [f"beside, {key}: {line(r['beside'][key])}"]
            out += [f"   {json.dumps(f, ensure_ascii=False)}" for f in r["beside"][key]["found"]]
        out += [f"beside, HT 8 (document, which, number, sum of the others, miss): {json.dumps(r['beside']['HT 8'])}"]
    return out


def build(sets: int = 1000) -> dict:
    r527 = _load("r527_for_r753", "analysis/r527_arithmetic_error_typology.py")
    current, baseline = (json.loads(p.read_text(encoding="utf-8")) for p in (CURRENT, BASELINE))
    return {"round": "r753", "registered": True, "design": design(current, r527, random.Random(SEED), sets),
            "current": outcome(current, r527), "uncorrected": outcome(baseline, r527)}


def main() -> None:
    if "--design" in sys.argv:
        r527 = _load("r527_for_r753", "analysis/r527_arithmetic_error_typology.py")
        layer = json.loads(CURRENT.read_text(encoding="utf-8"))
        print(json.dumps(design(layer, r527, random.Random(SEED)), ensure_ascii=False, indent=1))
        return
    d = build()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
