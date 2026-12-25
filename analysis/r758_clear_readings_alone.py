"""
R758 -- THE MAIN RESULTS ON CLEAR READINGS ALONE (post hoc)
===========================================================

Why. The editors mark what is hard to make out, about one number or word in five. The corrected corpus does not have
these marks, so that a doubtful sign counts in the short paper like a clear one (PAPER.md, section 1). This script sets
all that is marked aside and makes the main counts again.

The marks are those of J. Younger's transcription, which mostly follow the edition, as Zolden collected them
(data/external/zolden/underdots.tsv: 453 words and signs, 264 numbers). align() finds their places in the corpus. A
number counts there as one with its fraction. A mark whose reading the corpus no longer has goes to the word at the same
place if at least half of its signs are the same, or else is listed as not placed.

1. share(): what can be followed, among all undamaged items and among those without a mark.
2. counts(): the word before the goods, the order of the goods, the words of account by find place, the fractions with
   measured goods and with people and animals, the plain vowels at the beginning of words, the last vowel, the tablets
   that share words, the libation formula; each on the whole corpus and with every marked token taken for damaged.
3. totals(): the lists closed by KU-RO that can be added up, as R750 counts them: has the list an entry with a doubtful
   number, and does its total agree with the sum? If KU-RO is the total and the misfits come from misread or lost
   strokes, the doubtful numbers should stand in the lists that do not agree. Two exact tests: by lists, and by entries
   (the doubtful ones dealt anew among all entries, so that a long list has more chances). For these lists the marks
   were read from the printed pages of the edition itself (reports/r758/doubtful_numerals_in_print.tsv), by a run of the
   same AI system that was not told what for; the count with Younger's marks stands beside it.
   The editors may have doubted a number because it does not fit; the two are not fully independent.

Seen before this script was written: all of these counts, in a first draft with Younger's marks. Nothing here is a test
fixed beforehand.

Usage: r758_clear_readings_alone.py     (standard library; about a minute)
"""
from __future__ import annotations

import collections
import copy
import csv
import importlib.util
import json
import re
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKS = ROOT / "data" / "external" / "zolden" / "underdots.tsv"
PRINT = ROOT / "reports" / "r758" / "doubtful_numerals_in_print.tsv"
OTHER_FIGURE = {("HT27a", "9"): (355, 335)}                         # the print and the digital text: R757
OUT_JSON = ROOT / "reports" / "r758" / "clear_readings_alone.json"
OUT_RESULTS = ROOT / "analysis" / "r758_clear_readings_alone_results.txt"
LOST = "\U0001076b"
ELEVEN = ("DA-I-PI-TA I-TA-JA KI-DA-RO PA-RA-NE TA-NA-TI PA-I-TO SE-TO-I-JA SU-KI-RI-TA DA-MA-TE I-JA-TE "
          "A-RO-TE").split()                                        # R751: written alike in both scripts
FRACTION = re.compile(r"≈? ?([¹²³])⁄([₁₂₃₄₅₆₈]+)")
SMALL = "₀₁₂₃₄₅₆₇₈₉"
DIGIT = {c: str(i) for i, c in enumerate(SMALL)} | {"¹": "1", "²": "2", "³": "3"}
# what the text has for a fraction sign without a value
UNREAD = re.compile("\\.\\d|[?L]|[\U00010740-\U00010755\U0001076b]+")


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------------------------------------ the marks of doubt
def plain(t: str) -> str:
    """A token as the table writes it: without brackets, lost signs at the ends and small numerals."""
    t = "".join(DIGIT[c] if c in SMALL else c for c in t.replace(LOST, "")).strip("[]- ")
    return re.sub(r"(-\[[? ]\])+$|^(\[[? ]\]-)+", "", t)


def value(t: str):
    """The value of a whole number or of a fraction that the digital text writes out; 0 for a raw fraction sign; None
    for what is no number."""
    if "[?]" in t:                                                    # a sign that cannot be read
        return None
    t = t.strip("[]")
    if t.isdigit():
        return Fraction(int(t))
    f = FRACTION.fullmatch(t)
    if f:
        return Fraction(int(DIGIT[f[1]]), int("".join(DIGIT[c] for c in f[2])))
    return Fraction(0) if UNREAD.fullmatch(t) and t != LOST else None


def merged(words: list) -> list:
    """The numbering of the table: [(places in the text, reading)]; a whole number and what follows it is one item,
    line breaks and dividers count."""
    out, before = [], False
    for i, t in enumerate(words):
        v = value(t)
        if v is not None and before:
            out[-1] = (out[-1][0] + [i], out[-1][1] + v)
        else:
            out.append(([i], plain(t) if v is None else v))
        before = v is not None
    return out


def align(corpus: dict, rows: list) -> tuple:
    """({record: places of marked tokens}, [marks that were not placed])"""
    places, left = collections.defaultdict(set), []
    for r in rows:
        rid = next((k for k in (r["doc_id"], r["doc_id"].replace("PH31", "PH(?)31")) if k in corpus), None)
        items, at = merged(corpus[rid]["transliteratedWords"]) if rid else [], int(r["tok_index"])
        number = r["kind"] == "NUM"
        want = Fraction(r["norm"]) if number else r["norm"].strip("[]")
        same = lambda x: x == want or not number and str(x).replace("QI", "*21F") == want
        kind = [j for j, (_, x) in enumerate(items) if isinstance(x, Fraction) == number]
        found = [j for j in kind if same(items[j][1])]
        if not found:                                                 # a reading that has been corrected since
            near = [j for j in kind if abs(j - at) <= 2]
            signs = set() if number else set(str(want).split("-"))
            found = ([j for j in near if int(items[j][1]) == int(want)] if number else
                     [j for j in near if 2 * len(signs & set(str(items[j][1]).split("-"))) >= len(signs)])
        if found:
            places[rid].update(items[min(found, key=lambda j: abs(j - at))][0])
        else:
            left.append([r["doc_id"], r["norm"]])
    return dict(places), left


def printed_rows() -> list:
    with PRINT.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t"))


def in_print(corpus: dict) -> dict:
    """{record: places of the numbers that the edition prints with a dot}; an erased number has no place."""
    places = collections.defaultdict(set)
    for r in (r for r in printed_rows() if r["numeral"]):
        at = [x for x in merged(corpus[r["record"]]["transliteratedWords"]) if isinstance(x[1], Fraction)]
        some, ours = at[int(r["numeral"]) - 1]
        figure = re.search(r"\d+", r["figure_in_print"])
        printed = int(figure[0]) if figure else 0
        if (printed, int(ours)) not in ((printed, printed), OTHER_FIGURE.get((r["record"], r["numeral"]))):
            raise SystemExit(f"R758: {r['record']} has {ours} where the print has {r['figure_in_print']}")
        places[r["record"]].update(some)
    return dict(places)


def struck(corpus: dict, places: dict) -> dict:
    """The corpus with every marked token taken for damaged: a bracket at its end, a lost sign among its glyphs."""
    out = copy.deepcopy(corpus)
    for rid, some in places.items():
        for i in some:
            words, glyphs = out[rid]["transliteratedWords"], out[rid]["words"]
            words[i] += "" if words[i].endswith("[") else "["
            glyphs[i] += "" if LOST in glyphs[i] else LOST
    return out


# --------------------------------------------------------------------------------------------------------- the counts
def share(raw: dict, places: dict, r490, r750) -> dict:
    """What can be followed: numbers, signs for goods and people, words for totals (R750's first three rows)."""
    r747, table = r750.r747, r750.prepared(raw, r490, accounts=False, breaks=True)
    signs, all_, clear = r750.Signs(r750.prepared(raw, r490), r490), collections.Counter(), collections.Counter()
    x = r747.tiers(raw, r490)
    names = r747.plain_words(x, r490)

    def kind(rid: str, t: str) -> str:
        if t not in r750.SIX and signs.known(t):
            return "goods_and_people"
        return "words_for_totals" if t in ("KU-RO", "PO-TO-KU-RO") else "words_not_read" if t in names else "the_rest"

    for rid, i, t in x["slots"]:
        now = table[rid]["transliteratedWords"][i]
        if not r490.is_numeral(now) and not r747.damaged(now):
            all_[kind(rid, t)] += 1
            clear[kind(rid, t)] += i not in places.get(rid, ())
    for rid, rec in table.items():
        for i, t in enumerate(rec["transliteratedWords"]):
            if r490.is_numeral(t) and not r490.is_structural(t) and not r747.damaged(t):
                all_["numbers"] += 1
                clear["numbers"] += i not in places.get(rid, ())
    out = {}
    for name, c in (("all", all_), ("clear", clear)):
        n, got = sum(c.values()), c["numbers"] + c["goods_and_people"] + c["words_for_totals"]
        out[name] = {"items": n, "parts": dict(sorted(c.items())), "can_be_followed": [got, round(100 * got / n, 1)],
                     "without_the_numbers": [got - c["numbers"], n - c["numbers"],
                                             round(100 * (got - c["numbers"]) / (n - c["numbers"]), 1)]}
    out["marked_pct"] = {k: round(100 * (all_[k] - clear[k]) / all_[k]) for k in sorted(all_)}
    return out


def counts(raw: dict, read: dict, blank: dict, baseline: dict, m: dict, sets: int = 200000) -> dict:
    """`raw` is the corpus, `read` the prepared one, `blank` the prepared one with '?' for a marked token (for the count
    that reads a sign beside a bracket as well)."""
    r490, r750 = m["r490"], m["r750"]
    signs = m["signs"]
    order, offices = r750.order(read, r490, signs), r750.offices(read, r490, m["r547"], raw)
    kinds, vowels = m["r755"].known_case(m["r755"].table(read, r490, r750, signs)), r750.vowels_first(raw, sets)["all"]
    again = r750.recurring(read, r490, signs, 200)
    formula = r750.formula_pairs(raw, baseline, m["r462"])["current"]
    return {"word_before_goods": order["word_first"], "the_same_outside_haghia_triada": order["outside_haghia_triada"],
            "goods_order": {k: v for k, v in r750.goods_order(blank, r490, signs).items() if "," not in k},
            "words_of_account": {k: offices[k] for k in ("haghia_triada", "elsewhere", "expected_elsewhere")},
            "fractions": {"measured_goods": [kinds["MEASURED"]["with_a_fraction"], kinds["MEASURED"]["rows"]],
                          "people_and_animals": [sum(kinds["COUNTED"]["goods"][k][q] for k in ("people", "animals"))
                                                 for q in (1, 0)]},
            "vowels_first": {k: vowels[k] for k in ("vowels", "all_others", "p")},
            "last_vowel_e": r750.last_vowels(raw)["linear_a_e"],
            "pairs_of_tablets_with_three_words": again["pairs_with_three_or_more"],
            "libation_formula": formula}


def tail(marked: int, inside: int, all_marked: int, everything: int) -> float:
    """The probability that at least `marked` of `all_marked` things, dealt anew among `everything`, fall `inside`."""
    top = min(inside, all_marked)
    return sum(comb(inside, k) * comb(everything - inside, all_marked - k) for k in range(marked, top + 1)
               ) / comb(everything, all_marked)


def totals(read: dict, places: dict, m: dict) -> dict:
    """R750's lists: no kind of goods is named and the list has an entry of its own."""
    r527, r750 = m["r527"], m["r750"]
    lists = [s for s in r750.with_rule(r527, "first_commodity", lambda ts: None, lambda: r750.testable(read, r527))
             if s["n_items"]]
    rows = []
    for s in lists:
        words, lines = read[s["tablet"]]["transliteratedWords"], [[]]
        for i, t in enumerate(words):
            lines.append([]) if t == "\n" else lines[-1].append(i)
        if len(lines) != len(r527.split_lines(words)):
            lines = [x for x in lines if x]
        text = [[words[i] for i in x] for x in lines]
        if text != [list(x) for x in r527.split_lines(words)]:
            raise SystemExit(f"R758: the lines of {s['tablet']} are not R527's")
        ends = [i for i, x in enumerate(text) if x and (x[0] in r527.TOTAL_WORDS or "—" in x) and i < s["kuro_line"]]
        block, marked = lines[max(ends, default=-1) + 1:s["kuro_line"]], places.get(s["tablet"], set())
        number = lambda i: value(words[i]) is not None
        entries = [x for x in block if any(map(number, x))]
        rows.append({"tablet": s["tablet"], "agrees": s["model"] == "local" and s["verdict"] != "MISMATCH",
                     "sum": str(s["sum"]), "total": str(s["kuro_val"]), "entries": len(entries),
                     "marked_entries": sum(any(i in marked and number(i) for i in x) for x in entries),
                     "total_marked": any(i in marked and number(i) for i in lines[s["kuro_line"]])})
    fit, off = [[r for r in rows if r["agrees"] == a] for a in (True, False)]
    some = lambda x: sum(r["marked_entries"] > 0 for r in x)
    either = lambda x: sum(r["marked_entries"] > 0 or r["total_marked"] for r in x)
    of = lambda x, k: sum(r[k] for r in x)
    out = {"lists": rows,
           "with_a_marked_entry": {"agree": [some(fit), len(fit)], "do_not": [some(off), len(off)],
                                   "p": tail(some(off), len(off), some(rows), len(rows))},
           "with_a_marked_entry_or_total": {"agree": [either(fit), len(fit)], "do_not": [either(off), len(off)],
                                            "p": tail(either(off), len(off), either(rows), len(rows))},
           "marked_entries": {k: [of(x, "marked_entries"), of(x, "entries")] for k, x in (("agree", fit),
                                                                                          ("do_not", off))},
           "all_numbers_clear": [len(fit) - either(fit), len(rows) - either(rows)],
           "clear_and_off": sorted(r["tablet"] for r in off if not r["marked_entries"] and not r["total_marked"]),
           "marked_and_the_total_is_larger": [sum(Fraction(r["total"]) > Fraction(r["sum"]) for r in off
                                                  if r["marked_entries"]), some(off)]}
    e = out["marked_entries"]
    e["p"] = tail(e["do_not"][0], e["do_not"][1], of(rows, "marked_entries"), of(rows, "entries"))
    return out


def eleven(raw: dict, places: dict) -> dict:
    """The words written alike in both scripts: where they stand, and where without a mark."""
    at = {w: [(rid, i) for rid, rec in raw.items() for i, t in enumerate(rec["transliteratedWords"])
              if t.strip("[]") == w] for w in ELEVEN}
    return {w: [len(x), sum(i not in places.get(rid, ()) for rid, i in x)] for w, x in at.items()}


def build(sets: int = 200000) -> dict:
    r750 = _load("r758_r750", "analysis/r750_short_paper_numbers.py")
    load = lambda name, stem: _load(f"r758_{name}", f"analysis/{stem}.py")
    r490 = load("r490", "r490_decipherment_scorecard")
    raw, baseline = (json.loads(p.read_text(encoding="utf-8")) for p in (r750.r747.CURRENT, r750.r747.BASELINE))
    with MARKS.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    places, left = align(raw, rows)
    read, clear_raw = r750.prepared(raw, r490), struck(raw, places)
    clear, blank = struck(read, places), copy.deepcopy(read)
    for rid, some in places.items():
        for i in some:
            blank[rid]["transliteratedWords"][i] = "?"
    m = {"r490": r490, "r750": r750, "signs": r750.Signs(read, r490),
         "r527": load("r527", "r527_arithmetic_error_typology"), "r547": load("r547", "r547_damage_survivorship_audit"),
         "r755": load("r755", "r755_counted_or_measured"), "r462": load("r462", "r462_libation_pericope_template")}
    return {"round": "r758", "post_hoc": True,
            "marks": {"in_the_table": len(rows), "not_placed": left, "records": len(places),
                      "tokens": sum(map(len, places.values()))},
            "in_print": {"doubtful_numerals": len(printed_rows()), "PO-TO-KU-RO on HT 122": next(
                [r["figure_in_print"], r["dotted"]] for r in printed_rows() if (r["record"], r["numeral"]) == (
                    "HT122b", "7"))},
            "share": share(raw, places, r490, r750), "counts_all": counts(raw, read, read, baseline, m, sets),
            "counts_clear": counts(clear_raw, clear, blank, baseline, m, sets),
            "totals": totals(read, in_print(raw), m),
            "totals_with_youngers_marks": {k: v for k, v in totals(read, places, m).items() if k != "lists"},
            "eleven_words": eleven(raw, places)}


def text(d: dict) -> str:
    out = ["R758 -- THE MAIN RESULTS ON CLEAR READINGS ALONE (post hoc)", ""]
    for part, values in d.items():
        if isinstance(values, dict):
            out.append(part.upper().replace("_", " "))
            for k, v in values.items():
                if k == "lists":
                    out += [f"   {r['tablet']}: sum {r['sum']}, total {r['total']}, "
                            f"{'agrees' if r['agrees'] else 'does not agree'}; {r['entries']} entries, "
                            f"{r['marked_entries']} marked{', total marked' if r['total_marked'] else ''}" for r in v]
                else:
                    out.append(f"   {k}: {json.dumps(v, ensure_ascii=False)}")
            out.append("")
    return "\n".join(out)


def main() -> None:
    d = build()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text(text(d), encoding="utf-8", newline="\n")
    print(text(d))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
