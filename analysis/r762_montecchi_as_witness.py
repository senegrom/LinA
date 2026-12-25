"""
R762 -- A BOOK ON HAGHIA TRIADA AS A WITNESS FOR THE CORPUS (post hoc)
======================================================================

Why. B. Montecchi, Contare a Haghia Triada (Rome 2019), goes through all tablets and sealed documents of Haghia Triada.
The author saw 22 tablets and some 220 other pieces for it. For our corpus the book is a witness of its own, of which
only single places had been used. In December 2026 it was read whole, each part by two runs of the same AI system.
Their finds stand in three registers (reports/r762/montecchi_2019_readings.tsv, _purposes.tsv, _groups.tsv).

1. census(): how many readings there are of each class: A the edition and the book agree against our record or against
   what our programs make of it; B the book alone, after seeing the object; C the book alone, without that; D a doubt
   or a break that our record does not show; E the book confirms our record; F a matter of convention or a slip. And how
   often the text differs on the 29 sides that the book prints in full.
2. put_in(): the readings that touch a number are put into the text, in memory only, from a table of their own
   (montecchi_2019_applied.tsv), and the numbers of the short paper are made again with its own programs (R750, R755,
   R758): rows of people and animals with a fraction; rows with a known sign, and roundels, if the loom sign counts as
   cloth; the vowels at the beginning of words without the pairs of signs that are no words; the sides with a word of
   account; the words that both scripts write alike. everything() puts all of them in at once, first those that the
   edition bears out, then those that the author alone reads as well.
3. sums(): the totals of which the book says something (HT 11, 93, 100, 102, 110, 116, 118, 123, 131). The amounts are
   added up by the signs themselves; J, E and F have the values 1/2, 1/4 and 1/8, the other fraction signs stay letters.
4. by_building(): on how many tablets of the villa and of the Casa del Lebete four words stand, by the book's lists of
   documents (pp. 34 and 71-73).

Nothing here is a test. Every number was seen by the readers before this script was written, and the book was chosen
because it was known to say something on them. No record of the corpus is changed.

Usage: r762_montecchi_as_witness.py     (standard library; about a minute)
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
REPORTS = ROOT / "reports" / "r762"
OUT_JSON = REPORTS / "montecchi_as_witness.json"
OUT_RESULTS = ROOT / "analysis" / "r762_montecchi_as_witness_results.txt"
CLASSES = {"A": "the edition and the book agree against our record or our count",
           "B": "the book alone, after seeing the object",
           "C": "the book alone, without that", "D": "a doubt or a break that our record does not show",
           "E": "the book confirms our record", "F": "a matter of convention or a slip"}
LOST = "\U0001076b"
EXAMINED = "1 18 20 21 27 29 38 42+59 94 95 97 100 104 109 114 115 116 118 119 120 123+124 130".split()     # p. 3
# the sides that the book prints in full, with the page
PRINTED = {"HT6a": 141, "HT8a": 129, "HT8b": 129, "HT24a": 198, "HT24b": 198, "HT27a": 175, "HT27b": 137, "HT30": 143,
           "HT41a": 156, "HT53a": 131, "HT53b": 131, "HT67": 142, "HT86a": 120, "HT89": 175, "HT94a": 176, "HT95a": 120,
           "HT95b": 120, "HT100": 177, "HT104": 202, "HT105": 166, "HT110a": 154, "HT110b": 155, "HT116a": 128,
           "HT116b": 128, "HT123+124a": 147, "HT131a": 124, "HT131b": 124, "ZA15a": 135, "ZA15b": 135}
NO_TEXT = {"object", "find place", "date", "join", "what is counted"}             # kinds of rows that differ in no sign
FOR_ONE_COUNT = {"the hook on HT 20", "KI beside a number is what is missing", "restored in a gap", "only possible"}
FRACTIONS = dict(zip(range(0x10740, 0x10750), "A B D E F H J K L L2 L3 L4 L6 W X Y".split())) | {
    0x10752: "B B", 0x10753: "D D", 0x10755: "J E"}
VALUES = {"J": Fraction(1, 2), "E": Fraction(1, 4), "F": Fraction(1, 8)}
FOUR = ("A-DU", "KU-RO", "SA-RA₂", "TE")
PROGRAMS = ("r758_clear_readings_alone", "r755_counted_or_measured", "r490_decipherment_scorecard",
            "r527_arithmetic_error_typology", "r547_damage_survivorship_audit", "r462_libation_pericope_template",
            "r751_words_in_both_scripts", "r687_grid_consistency_minimal_pairs")


def programs() -> dict:
    """R750's module and, by its loader, those of the older rounds: some of these name their files by a fixed path."""
    spec = importlib.util.spec_from_file_location("r762_r750", ROOT / "analysis" / "r750_short_paper_numbers.py")
    r750 = importlib.util.module_from_spec(spec)
    sys.modules["r762_r750"] = r750
    spec.loader.exec_module(r750)
    return {"r750": r750} | {stem[:4]: r750.r747._load(f"r762_{stem[:4]}", f"analysis/{stem}.py") for stem in PROGRAMS}


def table(name: str) -> list:
    with (REPORTS / f"montecchi_2019_{name}.tsv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t", quoting=csv.QUOTE_NONE))


def names(cell: str) -> list:
    return cell.split("; ")


# -------------------------------------------------------------------------------------------------- 1, the readings
def census(rows: list, raw: dict, r750, r490) -> dict:
    by = lambda key: {c: dict(sorted(collections.Counter(r[key] for r in rows if r["class"] == c).items()))
                      for c in CLASSES}
    seen = {f"HT{n}{side}" for n in EXAMINED for side in ("", "a", "b")}
    new = [d for r in rows if r["class"] == "B" for d in names(r["document"]) if d in seen]
    of_text = [(d, r) for r in rows for d in names(r["document"]) if d in PRINTED and r["class"] in "ABC"
               and r["kind"] not in NO_TEXT]
    items = {d: sum(map(r750.legible, r750.tokens(raw[d], r490))) for d in PRINTED}
    in_full = lambda docs: {"sides": len(docs), "signs_words_and_numbers": sum(items[d] for d in docs),
                            "read_otherwise": {c: sum(r["class"] == c for d, r in of_text if d in docs) for c in "ABC"}}
    return {"readings": len(rows), "records": len({d for r in rows for d in names(r["document"]) if d in raw}),
            "by_class": {c: sum(r["class"] == c for r in rows) for c in CLASSES},
            "by_agreement_with_the_edition": by("agrees_with_the_edition"),
            "of_class_b_on_the_22_tablets [readings, tablets]": [len(new), len({d.rstrip("ab") for d in new})],
            "printed_in_full": in_full(PRINTED),
            "printed_in_full_without_ht53": in_full([d for d in PRINTED if not d.startswith("HT53")])}


# ------------------------------------------------------------------------------------ 2, the readings put into the text
def number_glyphs(n: int) -> str:
    """The Aegean numerals of a whole number."""
    start = {1: 0x10106, 10: 0x1010F, 100: 0x10118, 1000: 0x10121}
    return "".join(chr(start[10 ** i] + int(d)) for i, d in reversed(list(enumerate(reversed(str(n))))) if d != "0")


def cells(text: str) -> list:
    return [] if text == "(nothing)" else ["\n" if x == "/" else x for x in text.split(" | ")]


def put_in(corpus: dict, rows: list) -> dict:
    """The corpus with the tokens `was` of each row replaced by `now`. A token gets the glyphs that it has elsewhere in
    the corpus; where it stands nowhere else, it keeps the old ones if one token takes the place of one. A break beside
    the first or the last of the old tokens stays."""
    usual = collections.defaultdict(collections.Counter)
    for rec in corpus.values():
        for t, g in zip(rec["transliteratedWords"], rec["words"]):
            usual[t][g] += LOST not in g
    out = dict(corpus)
    for r in rows:
        for rid in names(r["documents"]):
            if r["now"] == "(no record)":
                del out[rid]
                continue
            if r["was"].startswith("context: "):
                if out[rid]["context"] != r["was"][9:]:
                    raise SystemExit(f"R762: {rid} has another context than {r['was']}")
                out[rid] = {**out[rid], "context": r["now"][9:]}
                continue
            words, glyphs = list(out[rid]["transliteratedWords"]), list(out[rid]["words"])
            was, now = cells(r["was"]), cells(r["now"])
            at = [i for i in range(len(words)) if words[i:i + len(was)] == was]
            if len(at) != int(r["times"]):
                raise SystemExit(f"R762: {rid} has {r['was']} {len(at)} times")
            for i in reversed(at):
                old, new = glyphs[i:i + len(was)], []
                for t in now:
                    bare = t[:-1] if t[-1:] == "*" else t
                    known = [x for x, n in usual[bare].most_common(1) if n]
                    kept = old[0].replace(LOST, "") if len(was) == len(now) == 1 else "?"
                    new.append((number_glyphs(int(bare)) if bare.isdigit() else [*known, kept][0]) + LOST * (bare != t))
                if new and LOST in old[0] and LOST not in new[0]:
                    new[0] += LOST
                if new and LOST in old[-1] and LOST not in new[-1]:
                    new[-1] += LOST
                words[i:i + len(was)] = [t[:-1] if t[-1:] == "*" else t for t in now]
                glyphs[i:i + len(was)] = new
            out[rid] = {**out[rid], "transliteratedWords": words, "words": glyphs}
    return out


def goods(raw: dict, m: dict) -> dict:
    """What the paper says of the rows with a number: [rows with a fraction, rows] by what they count."""
    read = m["r750"].prepared(raw, m["r490"])
    signs = m["r750"].Signs(read, m["r490"])
    rows = m["r755"].table(read, m["r490"], m["r750"], signs)
    known = m["r755"].known_case(rows)
    kinds = m["r750"].sealings(read, m["r490"], signs)["roundels_by_what_stands_on_them"]
    bare = [r for r in rows if r[2] is None]
    of = lambda *what: [sum(known[k]["goods"][n][i] for k, n in what) for i in (1, 0)]
    return {"people": of(("COUNTED", "people")), "animals": of(("COUNTED", "animals")),
            "people_and_animals": of(("COUNTED", "people"), ("COUNTED", "animals")), "cloth": of(("COUNTED", "cloth")),
            "measured": [known["MEASURED"]["with_a_fraction"], known["MEASURED"]["rows"]],
            "the_rows_with_a_fraction": sorted({rid for rid, _, _, n, f in rows if f and n in ("people", "animals")}),
            "with_a_known_sign": [sum(r[2] is not None for r in rows), len(rows)],
            "without_one_and_with_a_fraction": [sum(r[4] for r in bare), len(bare)],
            "roundels_with_goods": [sum(n for k, n in kinds.items() if k != "other"), sum(kinds.values())]}


def vowels(raw: dict, m: dict) -> list:
    return m["r750"].vowels_first(raw, 100)["all"]["vowels"]


def account(raw: dict, m: dict) -> dict:
    x = m["r750"].offices(m["r750"].prepared(raw, m["r490"]), m["r490"], m["r547"], raw)
    return {k: x[k] for k in ("haghia_triada", "elsewhere", "expected_elsewhere", "elsewhere_of_the_same_date")}


def everything(raw: dict, m: dict, fits: dict) -> dict:
    """The main counts of R758, on the corpus as it is given; `fits` are its lists closed by KU-RO."""
    r750, r490, r758 = m["r750"], m["r490"], m["r758"]
    read, share = r750.prepared(raw, r490), r758.share(raw, {}, r490, r750)["all"]
    got = r758.counts(raw, read, read, m["baseline"], {**m, "signs": r750.Signs(read, r490)}, 100)
    del got["vowels_first"]["p"]
    signs = goods(raw, m)
    return {"what_can_be_followed": [share["can_be_followed"][0], share["items"], round(share["can_be_followed"][1])],
            **got, "totals": [sum(x["agrees"] for x in fits.values()), len(fits)],
            "signs_for_goods": {"rows": signs["with_a_known_sign"], "roundels": signs["roundels_with_goods"]}}


def alike(more: set, less: set, m: dict) -> dict:
    """R751's count of the words that both scripts write alike, with other readings of single words, as R757 does it."""
    r751, r687 = m["r751"], m["r687"]
    lb = r751.linear_b()
    some = sorted(({*r751.linear_a(r687, m["r750"].r747.CURRENT)} | more) - less)
    sizes = collections.Counter(len(t.split("-")) for t in some)
    found = r751.meetings(some, lb)["whole"]
    times = m["r750"].report("r751/words_in_both_scripts.json")["ratio"]["whole"]
    dealt = r751.dealt(some, r751.targets(lb)["whole"])
    got = r751.surplus(len(found), {n: sizes[n] for n in r751.LENGTHS}, dealt, times)
    return {"words": len(found), "p": round(got["p"], 3), "with": sorted(more & set(found))}


# ----------------------------------------------------------------------------------------------------- 3, the totals
def lists(raw: dict, m: dict) -> dict:
    """The lists closed by KU-RO that can be added up, as R750 and R758 count them."""
    r527, r750 = m["r527"], m["r750"]
    read = r750.prepared(raw, m["r490"])
    some = r750.with_rule(r527, "first_commodity", lambda ts: None, lambda: r750.testable(read, r527))
    fits = lambda s: s["model"] == "local" and s["verdict"] != "MISMATCH"
    return {s["tablet"]: {"sum": str(s["sum"]), "total": str(s["kuro_val"]), "agrees": fits(s),
                          "exact": fits(s) and s["verdict"] == "EXACT"} for s in some if s["n_items"]}


def amount(glyphs: list) -> collections.Counter:
    """What the signs of a number say: whole units under '', and each fraction sign by its letter."""
    out = collections.Counter()
    for ch in "".join(glyphs):
        n = ord(ch)
        if 0x10107 <= n <= 0x1012A:
            out[""] += (((n - 0x10107) % 9) + 1) * 10 ** ((n - 0x10107) // 9)
        for letter in FRACTIONS.get(n, "").split():
            out[letter] += 1
    return out


def rows_of(rec: dict) -> list:
    out = [[]]
    for t, g in zip(rec["transliteratedWords"], rec["words"]):
        out.append([]) if t == "\n" else out[-1].append((t, g))
    return [r for r in out if r]


def added(rec: dict, which) -> collections.Counter:
    """The sum of the amounts of those rows for which `which`(first token, tokens) holds."""
    return sum((amount([g for _, g in r]) for r in rows_of(rec) if which(r[0][0], [t for t, _ in r])),
               collections.Counter())


def said(x: collections.Counter) -> str:
    """'161 3/8 + H' for whole units, J, E and F with their values and the other letters."""
    known = x[""] + sum(v * x[k] for k, v in VALUES.items())
    whole, rest = divmod(known, 1)
    first = " ".join(str(p) for p in (whole or "", rest or "") if p) or "0"
    letters = [f"{n if n > 1 else ''}{k}" for k, n in sorted(x.items()) if k and k not in VALUES and n]
    return " + ".join([first, *letters])


def sums(raw: dict, applied: list, m: dict) -> dict:
    ki, gap = ([r for r in applied if r["what"] == w] for w in ("KI beside a number is what is missing",
                                                                "restored in a gap"))
    book = put_in(raw, [r for r in applied if r["what"] in ("numbers", "people") and r["class"] in "AB"])
    now, then = lists(raw, m), lists(put_in(book, ki), m)
    mended = lists(put_in(book, ki + [r for r in gap if r["documents"] == "HT102"]), m)
    begun = {"HT11a", "HT110a"}                                          # pp. 143 and 209
    fit = lambda x, less=(): [sum(v["agrees"] for k, v in x.items() if k not in less),
                              sum(v["exact"] for k, v in x.items() if k not in less),
                              sum(k not in less for k in x)]
    oil = lambda c, rid: said(added(c[rid], lambda a, ts: any(t.startswith("OLE") for t in ts)))
    rest = lambda c: said(added(c["HT123+124a"], lambda a, ts: a in ("KI-RO", "]KI-RO") and ts[1] != "6"))
    number = lambda c, rid, a: said(added(c[rid], lambda first, ts: first == a))
    grain = lambda c, rid: said(added(c[rid], lambda a, ts: any(t.startswith("GRA") for t in ts)))
    return {"lists_under_ku_ro [agree, exactly, all]": {
                "now": fit(now), "by_the_readings": fit(then),
                "without_the_two_begun_on_another_tablet": fit(then, begun),
                "and_with_the_ten_that_ht102_has_lost": fit(mended, begun)},
            "the_lists_that_change": {k: [now.get(k), then[k]] for k in sorted(then) if now.get(k) != then[k]},
            "HT 102 with its ten": mended["HT102"],
            "HT 100, the entries without KI, and KU-RO": [then["HT100"]["sum"], then["HT100"]["total"]],
            "HT 116, the oil of the front and its total": {"now": [oil(raw, "HT116a"), oil(raw, "HT116b")],
                                                           "book": [oil(book, "HT116a"), oil(book, "HT116b")]},
            "HT 116, the barley of the front, and of the total, which breaks off": [grain(raw, "HT116a"),
                                                                                    grain(raw, "HT116b")],
            "HT 93, all entries of the front, and the number on the back": [
                said(added(raw["HT93a"], lambda a, ts: True)), said(added(raw["HT93b"], lambda a, ts: a != "KI-RO["))],
            "HT 123, the entries under KI-RO, and the KI-RO at the foot": {
                "now": [rest(raw), "6 and a break"], "book": [rest(book), "6 and a break"]},
            "HT 131, PO-TO-KU-RO": {"now": number(raw, "HT131b", "PO-TO-KU-RO"),
                                    "book": number(book, "HT131b", "PO-TO-KU-RO") + " and a break; on the next line "
                                    + number(book, "HT131b", "52")},
            "HT 11 and HT 110, the entries and the total": [[now[k]["sum"], now[k]["total"]] for k in sorted(begun,
                                                                                                       reverse=True)]}


# ---------------------------------------------------------------------------------------------- 4, the two buildings
def tablet(rid: str) -> str | None:
    """The tablet of a record of Haghia Triada, for those that the book gives to the villa or to the Casa del Lebete."""
    if rid in ("HT154.", "HT154a"):                          # 154 and 154A; the place of 154B to 154N is not known
        return rid
    n = re.fullmatch(r"HT(\d+(?:\+\d+)?(?:ter)?)[a-d]?", rid)
    return n[1] if n and not rid.startswith("HT154") else None


def building(name: str) -> str:
    return "villa" if name[:2] != "HT" and int(re.match(r"\d+", name)[0]) <= 84 else "casa del lebete"


def by_building(raw: dict, m: dict) -> dict:
    r750, r490 = m["r750"], m["r490"]
    read, on, size, sides = r750.prepared(raw, r490), collections.defaultdict(set), collections.Counter(), {}
    for rid, rec in read.items():
        if rec["support"] == "Tablet" and tablet(rid):
            written = r750.tokens(rec, r490)
            on[tablet(rid)] |= {t.strip("[]") for t in written}
            size[building(tablet(rid))] += sum(map(r750.legible, written))
            if any(map(r490.is_numeral, written)):
                x = sides.setdefault(building(tablet(rid)), [0, 0])
                x[0] += any(m["r547"].norm_a(t).strip() in r750.ACCOUNT_WORDS for t in written)
                x[1] += 1
    of = {b: [t for t in on if building(t) == b] for b in ("villa", "casa del lebete")}
    n = {b: len(ts) for b, ts in of.items()}
    out = {"tablets": n, "legible_signs_words_and_numbers": dict(size), "sides_with_a_word_of_account": sides}
    for w in FOUR:
        a, b = (sum(w in on[t] for t in of[x]) for x in of)
        out[w] = {**{x: k for x, k in zip(of, (a, b))}, "p_if_asked_beforehand": round(fisher(a, n["villa"], b,
                                                                                            n["casa del lebete"]), 4)}
    return out


def fisher(a: int, n: int, b: int, k: int) -> float:
    """Fisher's exact test for a of n against b of k: all splits that are not more probable than this one."""
    chance = lambda x: comb(n, x) * comb(k, a + b - x) / comb(n + k, a + b)
    return min(1.0, sum(p for x in range(max(0, a + b - k), min(n, a + b) + 1)
                        if (p := chance(x)) <= chance(a) * (1 + 1e-9)))


# ------------------------------------------------------------------------------------------------------- the report
def build() -> dict:
    m = programs()
    r750 = m["r750"]
    raw, m["baseline"] = (json.loads(p.read_text(encoding="utf-8")) for p in (r750.r747.CURRENT, r750.r747.BASELINE))
    readings, applied = table("readings"), table("applied")
    some = lambda *what, classes="ABCDE": [r for r in applied if r["what"] in what and r["class"] in classes]
    general = [r for r in applied if r["what"] not in FOR_ONE_COUNT]
    pairs, marks = "pairs of signs on nodules", "marks that are no writing"
    people, cloth = put_in(raw, some("people")), put_in(raw, some("cloth"))
    hook = put_in(people, some("the hook on HT 20"))
    first = some("a fraction taken for a syllable")
    drawing = [r for r in applied if r["documents"] == "HT53b"]
    pick = lambda x, *keys: {k: x[k] for k in keys}
    now, missing = goods(raw, m), some("KI beside a number is what is missing")
    solid, book = put_in(raw, [r for r in general if r["class"] == "A"]), put_in(raw, general)
    return {"round": "r762", "post_hoc": True, "census": census(readings, raw, r750, m["r490"]),
            "purposes": dict(collections.Counter(r["direction"] for r in table("purposes")).most_common()),
            "groups": len(table("groups")), "applied_in_memory": len(applied),
            "people_and_animals": {k: pick(x, "people", "animals", "people_and_animals", "the_rows_with_a_fraction",
                                           "measured") for k, x in (
                ("now", now), ("by_the_book", goods(people, m)), ("and_if_the_hook_is_no_goat", goods(hook, m)))},
            "cloth": {k: pick(x, "cloth", "with_a_known_sign", "without_one_and_with_a_fraction", "roundels_with_goods")
                      for k, x in (("now", now), ("with_the_loom_sign", goods(cloth, m)), (
                          "and_with_the_readings_on_people_and_animals", goods(put_in(cloth, some("people")), m)))},
            "vowels_at_the_beginning": {
                "now": vowels(raw, m), "without_a_fraction_taken_for_a_syllable": vowels(put_in(raw, first), m),
                "without_the_pairs_of_signs": vowels(put_in(raw, first + some(pairs)), m),
                "and_without_marks_that_are_no_writing": vowels(put_in(raw, first + some(pairs, marks)), m)},
            "words_of_account": {"now": account(raw, m), "with_ku_ro_on_ht53": account(put_in(raw, drawing), m)},
            "words_written_alike": {
                "now": alike(set(), set(), m), "with SA-MA-DA for SA-MA-RO": alike({"SA-MA-DA"}, {"SA-MA-RO"}, m),
                "and without PA-I-TO": alike({"SA-MA-DA"}, {"SA-MA-RO", "PA-I-TO"}, m)},
            "sums": sums(raw, applied, m), "the_two_buildings": by_building(raw, m),
            "all_at_once": {"now": everything(raw, m, lists(raw, m)),
                            "with_what_the_edition_bears_out": everything(solid, m, lists(solid, m)),
                            "with_all_readings_of_the_book": everything(book, m, lists(put_in(book, missing), m))}}


def text(d: dict) -> str:
    out = ["R762 -- A BOOK ON HAGHIA TRIADA AS A WITNESS FOR THE CORPUS (post hoc)", "",
           "B. Montecchi, Contare a Haghia Triada (2019). Nothing here is a test: all of it was seen before.", ""]
    for part, values in d.items():
        if isinstance(values, dict):
            out.append(part.upper().replace("_", " "))
            for k, v in values.items():
                if part == "census" and k == "by_class":
                    out += [f"   {c}  {n:3d}  {CLASSES[c]}" for c, n in v.items()]
                elif part == "all_at_once":
                    out += [f"   {k}:"] + [f"      {a}: {json.dumps(b, ensure_ascii=False)}" for a, b in v.items()]
                else:
                    out.append(f"   {k}: {json.dumps(v, ensure_ascii=False)}")
            out.append("")
    return "\n".join(out)


def main() -> None:
    d = build()
    OUT_JSON.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text(text(d), encoding="utf-8", newline="\n")
    print(text(d))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
