"""
R756 -- A SHARE FOR EACH AT KHANIA? THE FRACTION SIGNS B, K AND L2 (post hoc; an observation, no test of the values)
====================================================================================================================

Why. The totals fix the value of one fraction sign, J = 1/2 (R468, R747). Values for the others have been proposed
(Corazza and others 2021: B = 1/5, K = 1/10, L2 = 1/20). On KH 7 ten men stand with 1/2 of cyperus and four men with B;
if every man gets the same, B is 1/5. J. Younger had seen that. This script asks it of all places of the kind: is the
share of one, amount through count, the same in several of them?

The places. On every tablet: a row with a whole number and no sign for a measured thing, and in the very next row a sign
for a measured thing, alone or as a part of a sign, with an amount and no word of its own. The rule was written before
the shares were seen. A place is WHOLE if no sign is lost beside either number. The share is the amount divided by the
number, by the published values.

What is counted. LARGEST: how many places have the commonest share. The chance level: the counts dealt anew among the
amounts, DEALS times, which keeps every count, every amount and every value. It is given for all places, which is what
the rule asks for, and for cyperus at Khania, where the places with one share lie. That cut was made after the shares
had been seen, so that its p is too small. ONCE: the same without KH 7, where the values may come from, and with like
entries (one count and one amount) taken once.

What it cannot do. It does not test the values. B = 1/5 had been inferred from KH 7 before, so that B is no independent
evidence there; and four different entries fix four unknowns (the share, B, K, L2), so that some values always agree.
rest_of_the_share() says what the signs without a fixed value come to in the whole places if one gets 1/20.

Usage: r756_shares_at_khania.py     (standard library only; some seconds)
"""
from __future__ import annotations

import collections
import itertools
import json
import random
import re
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_JSON = ROOT / "reports" / "r756" / "shares_at_khania.json"
OUT_RESULTS = ROOT / "analysis" / "r756_shares_at_khania_results.txt"
SEED, DEALS = 756, 20000
LOST = "\U0001076b"
SIGNS = dict(zip(map(chr, range(0x10740, 0x10750)), "A B D E F H J K L L2 L3 L4 L6 W X Y".split()))
JE = "\U00010755"                                                     # one glyph for J and E
PUBLISHED = {"J": F(1, 2), "E": F(1, 4), "B": F(1, 5), "D": F(1, 6), "F": F(1, 8), "K": F(1, 10), "H": F(1, 16),
             "A": F(1, 24), "L2": F(1, 20), "L3": F(1, 30), "L4": F(1, 40), "L6": F(1, 60)}
CYPERUS = re.compile(r"(?:[^-]+\+)?CYP(?:\+.*)?")
MEASURED = re.compile(r"(?:[^-]+\+)?(?:CYP|GRA|FAR|OLE|VIN[ab]?|\*131[BC]?|NI|FI[CG]|\*?OLIV|AROM)(?:\+.*)?")
TABLET = re.compile(r"Tablet|bar")


# --------------------------------------------------------------------------------------------------------- the places
def rows(rec: dict) -> list:
    out = [[]]
    for t, g in zip(rec["transliteratedWords"], rec["words"]):
        if t == "\n":
            out.append([])
        else:
            out[-1].append((t, g))
    return [r for r in out if r]


def amount(row: list) -> tuple:
    """(the whole number, the fraction signs, whether a sign is lost beside them) of a row."""
    whole, signs, lost = 0, [], False
    for i, (t, g) in enumerate(row):
        here = [s for c in g for s in (("J", "E") if c == JE else (SIGNS[c],) if c in SIGNS else ())]
        if t.isdecimal() or here:
            whole += int(t) if t.isdecimal() else 0
            signs += here
            lost |= LOST in g or any(LOST in (row[j][0], row[j][1]) for j in (i - 1, i + 1) if 0 <= j < len(row))
    return whole, tuple(signs), lost


def places(layer: dict) -> list:
    """Dicts: the tablet, its site, what is counted, the count, the goods, the amount, and whether both are whole."""
    out = []
    for rid, rec in layer.items():
        if not TABLET.search(rec["support"]) or len(rec["transliteratedWords"]) != len(rec["words"]):
            continue
        for first, second in itertools.pairwise(rows(rec)):
            a, b = [t for t, _ in first], [t for t, _ in second]
            goods = next((t for t in b if MEASURED.fullmatch(t)), None)
            if goods is None or any("-" in t for t in b) or any(MEASURED.fullmatch(t) for t in a) or any(
                    t.strip("[]") == "KU-RO" for t in a):                 # step H of the layer writes a break into it
                continue
            (count, odd, lost_a), (whole, signs, lost_b) = amount(first), amount(second)
            if count and not odd and (whole or signs):
                counted = " ".join(t for t in a if not t.isdecimal() and t != LOST)
                out.append({"tablet": rid, "site": rec["site"], "counted": counted, "count": count, "goods": goods,
                            "whole": whole, "signs": signs, "lost": lost_a or lost_b})
    return out


# --------------------------------------------------------------------------------------------------------- the shares
def total(p: dict, values: dict) -> F:
    return p["whole"] + sum((values[s] for s in p["signs"]), F(0))


def largest(counts: list, amounts: list) -> int:
    return max(collections.Counter(a / n for a, n in zip(amounts, counts)).values(), default=0)


def counts_dealt_anew(some: list, rng: random.Random, deals: int = DEALS) -> dict:
    counts, amounts = [p["count"] for p in some], [total(p, PUBLISHED) for p in some]
    seen, more, mean = largest(counts, amounts), 0, 0
    for _ in range(deals):
        x = largest(rng.sample(counts, len(counts)), amounts)
        more += x >= seen
        mean += x
    return {"places": len(some), "largest": seen, "dealt_anew": round(mean / deals, 1),
            "p": round((1 + more) / (1 + deals), 4)}


def once(some: list) -> list:
    """The places without KH 7, like entries taken once."""
    seen, out = set(), []
    for p in some:
        entry = p["count"], p["whole"], p["signs"]
        if p["tablet"] not in ("KH7a", "KH7b") and entry not in seen:
            seen.add(entry)
            out.append(p)
    return out


def shares(some: list) -> dict:
    by = collections.defaultdict(list)
    for p in some:
        by[total(p, PUBLISHED) / p["count"]].append(p)
    text = lambda p: (f"{p['tablet']}: {p['count']} {p['counted']}, " + " ".join(
        [*([str(p["whole"])] if p["whole"] else []), *p["signs"]]) + (" (broken)" if p["lost"] else ""))
    return {str(s): list(map(text, by[s])) for s in sorted(by, key=lambda s: (-len(by[s]), s))}


def rest_of_the_share(some: list) -> list:
    """[(tablet, count, amount, the signs without a fixed value, what they come to)] in the whole places if one gets
    1/20, as the ten men of KH 7 do; only where something between 0 and 1/2 is left for them."""
    fixed, out = {"J": F(1, 2), "E": F(1, 4)}, []
    for p in some:
        open_ = [s for s in p["signs"] if s not in fixed]
        left = F(1, 20) * p["count"] - p["whole"] - sum((fixed[s] for s in p["signs"] if s in fixed), F(0))
        if open_ and not p["lost"] and 0 < left < F(1, 2):
            out.append([p["tablet"], p["count"], " ".join(p["signs"]), " + ".join(open_), str(left)])
    return out


# --------------------------------------------------------------------------------------------------------- the report
def build(deals: int = DEALS) -> dict:
    current, baseline = (json.loads(p.read_text(encoding="utf-8")) for p in (CURRENT, BASELINE))
    rng, out = random.Random(SEED), {"round": "r756", "post_hoc": True}
    for name, layer in (("current", current), ("uncorrected", baseline)):
        every = [p for p in places(layer) if all(s in PUBLISHED for s in p["signs"])]
        khania = [p for p in every if p["site"] == "Khania" and CYPERUS.fullmatch(p["goods"])]
        whole = lambda some: [p for p in some if not p["lost"]]
        out[name] = {"all": counts_dealt_anew(every, rng, deals),
                     "all_whole": counts_dealt_anew(whole(every), rng, deals),
                     "khania": counts_dealt_anew(khania, rng, deals),
                     "khania_whole": counts_dealt_anew(whole(khania), rng, deals),
                     "khania_once": counts_dealt_anew(once(khania), rng, deals),
                     "tablets": len({p["tablet"] for p in khania}), "shares": shares(khania),
                     "rest_of_the_share": rest_of_the_share(khania)}
    return out


def results_lines(d: dict) -> list:
    out = ["R756 -- A SHARE FOR EACH AT KHANIA? THE FRACTION SIGNS B, K AND L2 (post hoc; an observation)"]
    line = lambda x: (f"{x['places']} places, {x['largest']} of them with one and the same share; the counts dealt "
                      f"anew {x['dealt_anew']} (p = {x['p']})")
    for name in ("current", "uncorrected"):
        r = d[name]
        out += ["", f"THE {name.upper()} CORPUS", f"all places, as the rule asks: {line(r['all'])}",
                f"   the whole ones: {line(r['all_whole'])}",
                f"cyperus at Khania, a cut made afterwards: {line(r['khania'])}",
                f"   the whole ones: {line(r['khania_whole'])}",
                f"   without KH 7, like entries once: {line(r['khania_once'])}",
                f"the shares of one there, on {r['tablets']} tablets, by the published values:"]
        out += [f"   {s}: {'; '.join(x)}" for s, x in r["shares"].items()]
        out.append("what the signs without a fixed value come to in the whole places if one gets 1/20:")
        out += [f"   {t}: {n} and {s}: {signs} = {value}" for t, n, s, signs, value in r["rest_of_the_share"]]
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
