"""
R750 -- THE NUMBERS OF THE SHORT PAPER (PAPER.md): WHAT HOLDS TODAY, WITH ITS SOURCES (post hoc)
================================================================================================

Why. The long paper (PAPER_admin_system.md, June 2026) carries its corrections beside its text. On 2026-12-22 the user
decided that a new, short one should say only what holds today. This script makes every number in it, on the current
corpus where the source round can be run on it, else from the committed report of the round, and writes the sentences
that carry the numbers, and some of those without a number that rest on a finding. tests/test_r750_short_paper.py
holds the paper to them both ways: each of these sentences stands in the paper, and each count in figures in the
paper's text stands in one of them.

What is computed here (each part a function; the corpus is the current layer).
1. corpus(): how much there is, how much of it occurs once, how much comes from Haghia Triada, and beside how much of
   what counts as undamaged the digital text marks a lost sign (its field `words`; the count of R747 goes by the
   transliteration alone).
2. totals(): R527's testable KU-RO sections. R527 tries three sums (the entries since the last total, those of one kind
   of goods, the earlier totals) and keeps what fits best; its chance level (any number of the list is the total) has no
   such choice. Here like stands beside like: the plain sum of the entries since the last total, against the chance of
   the same lists. Then, among the lists that agree and among those that do not, how many have a lost sign beside one of
   their numbers. In the report only: R547's count (KU-RO too large, on a damaged tablet) and the sections without a
   broken edge among their entries, which R527 does not take for damage.
3. examples(): the sums of HT 89, HT 104 and HT 122, from the tablets' rows. The 97 of HT 122 is 65 + 31 + 1, as
   Younger's commentary reckons; the row after the first total has a 1.
4. order(): whether the word stands before the sign for goods, in the rows of the tablets that have both. The rule is
   plain: a word is two or more signs joined, one of them at least a syllable that is read, and no matter which
   syllables (NI is figs only by itself, *21 is sheep only by itself and the syllable QI in a word); a sign for goods
   stands by itself or begins a '+' compound. (R478 takes a word that holds the syllable NI for the sign of figs,
   MI-DA-NI for instance, and leaves out some words by a list; by its rule R747 counted 82 of 86.)
5. counted_rows(): in how many rows of the tablets with a number a known sign says what is counted, in the row or in the
   nearest heading over it.
6. offices(): R547's comparison of the four words of account, with its bands of damage. Its units are inscribed sides.
   R547 takes the sides of fifteen series; here every side of a tablet with a number counts. The same for the sides
   elsewhere that are of the date of Haghia Triada's tablets.
7. sealings(): the six commonest signs that stand alone on nodules; what stands on the roundels; how many roundels and
   how many inscribed sides of tablets have a written number. recurring(): how many words stand on more than one tablet,
   and the pairs of tablets that share three words or more, against the words dealt anew: each word on as many tablets,
   each tablet with as many words. (R520 looks for goods and amounts that come back, and keeps how often a word does.)
8. understood(): everything written, sorted by what the paper can say of it, from R747's line (numbers, read, assigned
   to a class, plain words, opaque), whose sums stay as they are. Two things in that line had not been said. Over half
   of the tokens "assigned to a class" are those six signs on sealings: KU, KA, RO, ZE and SI are there as tags (R567,
   R572), and *301 as a "count-unit / classifier" of a hand-made list, which it is not on a nodule. And the class part
   holds signs for goods: the sign for figs, which is the syllable NI, the animals, some signs for wine and olives that
   are written with a number, and the vessels. In the paper's table they stand with the other signs for goods. The words
   that the line counts as read are told apart: words for totals, names of places that Linear B writes with the same
   signs, and readings that are customary and not proved.
9. sounds(): R687's test of the sign values on the current corpus, with its seed, in three ways. As R687 has it; with
   the signs of the grid alone (R687 takes AU and NWA for signs with a consonant of their own, which lowers what chance
   gives); and with a null in which each sign keeps the number of its pairs. R691 had made that last comparison, on the
   uncorrected corpus, and found nothing left (1.02), but its null lets a sign be paired with itself, which two
   different words cannot give. The last one is made on the uncorrected corpus as well.
10. written_alike(): the words of three signs or more that both scripts write with the same signs, against the
   consonants dealt anew among the signs of the same vowel (R683's idea, on the current corpus). whole_names(): the
   words of the accounts, as R696 takes them, that are whole a name in Linear B, against R696's made-up words. R696
   counts longer matches, words that open a name whole or but for their last sign, and finds eight against six; but its
   made-up words start with two signs of a tested word and mostly go on like it, so that they copy the beginnings it
   then looks for. copied() counts how many of their matches do.
11. formula(): R462's pairs of slots of the libation formula, on the digital text and on the current corpus.
12. committed(): the values that are read from the reports of R688, R696, R711, R724, R744, R747, R748, R749, R751,
    R753, R754 and R755.
(R751, run after this script was first written, brought two sentences of the paper: what Linear A's own common syllables
would give for the eleven words and for the five names.)

What is not done. No status, verdict or tier is issued again; no reading or value follows.
Usage: r750_short_paper_numbers.py    (standard library only; under half a minute)
"""
from __future__ import annotations

import collections
import hashlib
import importlib.util
import itertools
import json
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINEAR_B = ROOT / "data" / "external" / "zolden"
OUT_JSON = ROOT / "reports" / "r750" / "short_paper_numbers.json"
OUT_RESULTS = ROOT / "analysis" / "r750_short_paper_numbers_results.txt"
HT = "Haghia Triada"
TABLETS = ("Tablet", "3-sided bar", "4-sided bar", "Lames (short thin tablet)")
SIX = ("KU", "KA", "SI", "RO", "ZE", "*301")                       # the signs that stand on forty nodules or more
ACCOUNT_WORDS = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2"}       # R547's four, in its spelling
W_REGISTER = re.compile(r"[A-Z]+W[a-z]")                           # GORILA's W: nodules, sealings, roundels
J_SIGN = "\U00010746"                                              # the fraction sign that GORILA calls J
PLACES = {"PA-I-TO", "SU-KI-RI-TA", "SE-TO-I-JA", "SU-KI-RI-TE-I-JA"}   # as in Linear B, and a form of the second
ANIMAL = re.compile(r"\*2[1-3][FM](\+.*)?")                         # sheep, goats, cattle, with their sex
BY_NUMBER = re.compile(r"\*131[BC]?(\+.*)?|\*OLIV(\+.*)?")          # signs for wine and olives written with a number
SIGN = re.compile(r"[A-Z]+[₂₃]?|\*\d+[a-zA-Z]?")                    # one sign inside a word
GRID = {"", *"DJKMNPQRSTWZ"}                                       # the consonants of the syllabary's grid
SETS = {"linear_a": 2000, "linear_a_uncorrected": 2000, "linear_b": 40}   # how often sounds() deals the pairs anew
WORDS = ("no one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen twenty").split()


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r747 = _load("r750_r747", "analysis/r747_headline_claims_reread.py")
LOST = r747.LACUNA


def report(rel: str) -> dict:
    return json.loads((ROOT / "reports" / rel).read_text(encoding="utf-8"))


def tokens(rec: dict, r490) -> list:
    """What is written in a record: its tokens without line breaks, dividers and rules."""
    return [t for t in rec.get("transliteratedWords") or [] if not r490.is_structural(t)]


def rows(rec: dict, r490) -> list:
    """The rows of the digital text, which are the editors' entries (R747), as lists of tokens."""
    out = [[]]
    for t in rec["transliteratedWords"]:
        if t == "\n":
            out.append([])
        elif not r490.is_structural(t):
            out[-1].append(t)
    return [r for r in out if r]


class Signs:
    """Which tokens are signs for goods and people, and which are words, by the rule of order() and counted_rows()."""

    def __init__(self, layer: dict, r490):
        self.why = {t: reason for t, (_, reason) in r747.tiers(layer, r490)["tier"].items()}
        self.heads = r490.READ_LOGOGRAM_HEADS

    def read(self, t: str) -> bool:
        return self.why.get(t, "").startswith("commodity/object logogram")

    def goods(self, t: str) -> bool:
        return self.read(t) or t.split("+")[0] == "NI" or bool(ANIMAL.fullmatch(t) or BY_NUMBER.fullmatch(t))

    def known(self, t: str) -> bool:
        return self.goods(t) or "-VS" in t

    def word(self, t: str) -> bool:
        parts = t.split("-")
        return (len(parts) > 1 and t.replace("₂", "2") not in ACCOUNT_WORDS and any(p[:1] != "*" for p in parts)
                and all(SIGN.fullmatch(p) and (p == "NI" or p not in self.heads) for p in parts))


# ---------------------------------------------------------------------------------------------------------- the texts
def corpus(layer: dict, baseline: dict, r490) -> dict:
    texts = {rid: tokens(rec, r490) for rid, rec in layer.items()}
    slots = r747.lexical_slots(layer, r490)
    occ = collections.Counter(t for _, _, t in slots)
    marks = re.compile(r"\+\[[? ]\]|-\[[? ]\]|\[[? ]\]-|\[[? ]\]|[\[\]" + LOST + "]")
    bare = lambda rec: [t for t in (marks.sub("", t) for t in rec["transliteratedWords"]) if t]
    changed = [k for k in layer if layer[k]["transliteratedWords"] != baseline[k]["transliteratedWords"]]
    beside = sum(LOST in g and not r490.is_structural(t) and not r747.damaged(t) for rec in layer.values()
                 for t, g in zip(rec["transliteratedWords"], rec["words"]))
    return {"records": len(layer), "with_text": sum(map(bool, texts.values())),
            "find_places_with_text": len({layer[k]["site"] for k in layer if texts[k]}),
            "text_corrected": len(changed), "by_marks_of_damage_alone": sum(bare(layer[k]) == bare(baseline[k])
                                                                            for k in changed),
            "different_signs_and_words": len(occ), "of_these_once": sum(v == 1 for v in occ.values()),
            "signs_and_words": len(slots), "from_haghia_triada": sum(layer[r]["site"] == HT for r, _, _ in slots),
            "undamaged_with_a_lost_sign_beside": beside,
            "nodules_with_text": sum(bool(texts[k]) and layer[k]["support"] == "Nodule" for k in layer),
            "nodules_with_one_sign_or_word": sum(len(texts[k]) == 1 and layer[k]["support"] == "Nodule"
                                                 for k in layer)}


# ------------------------------------------------------------------------------------------------ totals and entries
def testable(layer: dict, r527) -> list:
    return [s for s in r527.analyse_single_level(layer, "full")
            if s["verdict"] in ("EXACT", "NEAR-FRAC", "MISMATCH") and not s["damaged"]]


def with_rule(module, name: str, rule, call):
    """What `call` gives while `module`.`name` is `rule`; the module's own is put back."""
    was = getattr(module, name)
    setattr(module, name, rule)
    try:
        return call()
    finally:
        setattr(module, name, was)


def lost_beside_a_number(rec: dict, s: dict, r527, r490) -> bool:
    """Whether a lost sign stands beside a number of the list that R527 adds up, or beside its total."""
    pairs, lines = [[]], r527.split_lines(rec["transliteratedWords"])
    for t, g in zip(rec["transliteratedWords"], rec["words"]):
        if t == "\n":
            pairs.append([])
        else:
            pairs[-1].append((t, g))
    pairs, end = [p for p in pairs if p], s["kuro_line"]
    total = [x[0] in r527.TOTAL_WORDS for x in lines]
    start = max([i + 1 for i in range(end) if total[i] or "—" in lines[i]], default=0)
    if s["model"] == "column":
        use = [i for i in range(end) if not total[i] and r527.first_commodity(lines[i]) == s["kuro_comm"]]
    else:
        use = [*range(start, end)] + [i for i in range(end) if s["model"] == "grand" and lines[i][0] == "KU-RO"]
    return any(r490.is_numeral(t) and LOST in g for i in [*use, end] for t, g in pairs[i])


def chance(lists: list) -> float:
    """The share of the lists, in per cent, that agree within one unit when each number in turn is the total."""
    share = [Fraction(sum(abs(2 * x - sum(p, Fraction(0))) <= 1 for x in p), len(p)) for p in lists]
    return round(100 * float(sum(share) / len(share)), 1)


def totals(layer: dict, r527, r547, r490) -> dict:
    sections = testable(layer, r527)
    agree = [s for s in sections if s["verdict"] != "MISMATCH"]
    miss = [s for s in sections if s["verdict"] == "MISMATCH"]
    # no kind of goods named: what is left is the plain list, or the earlier totals with it ('grand'); a list with a
    # damaged entry of another kind of goods is left out, and so is a total with no entry of its own (HT 123+124a, the
    # second)
    plain = [s for s in with_rule(r527, "first_commodity", lambda ts: None, lambda: testable(layer, r527))
             if s["n_items"]]
    lost = lambda s: lost_beside_a_number(layer[s["tablet"]], s, r527, r490)
    band = lambda s: r547.census_doc(s["tablet"], layer[s["tablet"]])["band"]
    unbroken = with_rule(r527, "is_damaged", lambda ts: any(map(r747.damaged, ts)), lambda: testable(layer, r527))
    return {"testable": len(sections), "agree": len(agree), "exactly": sum(s["verdict"] == "EXACT" for s in agree),
            "chance_pct": chance([[*s["addends"], s["kuro_val"]] for s in sections]),
            "with_a_list": len(plain), "agree_with_the_list": sum(s["model"] == "local" and s["verdict"] != "MISMATCH"
                                                                  for s in plain),
            "chance_of_the_lists_pct": chance([[*s["addends"][-s["n_items"]:], s["kuro_val"]] for s in plain]),
            "agree_with_the_list_exactly": sum(s["model"] == "local" and s["verdict"] == "EXACT" for s in plain),
            "agree_by_one_kind_of_goods": sum(s["model"] == "column" for s in agree),
            "without_a_whole_list": sum(s["model"] == "column" for s in sections),
            "agree_with_a_single_entry": [s["tablet"] for s in agree if len(s["addends"]) == 1],
            "disagree": len(miss),
            "a_lost_sign_beside_a_number": {k: sum(map(lost, v)) for k, v in (("agree", agree), ("disagree", miss))},
            "a_lost_sign_beside_a_number_of_the_list": {
                k: [sum(map(lost, v)), len(v)] for k, v in (
                    ("agree", [s for s in plain if s["model"] == "local" and s["verdict"] != "MISMATCH"]),
                    ("disagree", [s for s in plain if s["model"] != "local" or s["verdict"] == "MISMATCH"]))},
            "too_large_on_a_damaged_tablet": sorted(s["tablet"] for s in miss
                                                    if s["residual"] > 0 and band(s) != "INTACT"),
            "without_a_broken_edge": [sum(s["verdict"] != "MISMATCH" for s in unbroken), len(unbroken)]}


def examples(layer: dict, r527, r490) -> dict:
    value = lambda row: r527.parse_quantity(row, "full")[0]
    table = {rid: rows(layer[rid], r490) for rid in ("HT34", "HT89", "HT104", "HT122a", "HT122b")}
    owed = next(i for i, r in enumerate(table["HT34"]) if r[0] == "KI-RO")
    one = lambda rid, word: next(value(r) for r in table[rid] if r[0] == word)
    first = next(i for i, r in enumerate(table["HT122a"]) if r[0] == "KU-RO")
    above = lambda rid: [r for r in table[rid][:[r[0] for r in table[rid]].index("KU-RO")]
                         if any(map(r490.is_numeral, r))]
    whole = [(r[0], int(next(t for t in r if r490.is_numeral(t)))) for r in above("HT104")]
    return {"HT 34, before KI-RO": [str(value(r)) for r in table["HT34"][owed - 2:owed]],
            "HT 34, KI-RO": str(one("HT34", "KI-RO")),
            "HT 88, after the sign for figs": [r[1] for r in rows(layer["HT88"], r490) if r[0] == "NI" and len(r) > 1],
            "HT 89, entries": [str(value(r)) for r in above("HT89")], "HT 89, KU-RO": str(one("HT89", "KU-RO")),
            "HT 104, words and whole numbers": whole, "HT 104, sum of the whole numbers": sum(n for _, n in whole),
            "HT 104, KU-RO": str(one("HT104", "KU-RO")),
            "HT 104, J": sum(g.count(J_SIGN) for g in layer["HT104"]["words"]),
            "HT 122, KU-RO": [str(one("HT122a", "KU-RO")), str(one("HT122b", "KU-RO"))],
            "HT 122, after the first KU-RO": [str(value(r)) for r in table["HT122a"][first + 1:]],
            "HT 122, PO-TO-KU-RO": str(one("HT122b", "PO-TO-KU-RO"))}


def order(layer: dict, r490, signs: Signs) -> dict:
    """The rows of the tablets, undamaged, that hold a word and a sign for goods."""
    first, odd = collections.defaultdict(collections.Counter), []
    for rid, rec in layer.items():
        if rec["support"] not in TABLETS:
            continue
        for row in rows(rec, r490):
            word = [i for i, t in enumerate(row) if signs.word(t)]
            goods = [i for i, t in enumerate(row) if signs.goods(t)]
            if word and goods and not any(map(r747.damaged, row)):
                before = max(word) < min(goods)
                first[rec["site"]][before] += 1
                odd += [] if before else [rid]
    both = lambda sites: [sum(first[s][True] for s in sites), sum(sum(first[s].values()) for s in sites)]
    by_r478 = report("r747/headline_claims_reread.json")["template"]["raw"]["by_pair"]
    return {"word_first": both(list(first)), "outside_haghia_triada": both([s for s in first if s != HT]),
            "sites_outside": {s: sum(c.values()) for s, c in sorted(first.items()) if s != HT}, "not_word_first": odd,
            "by_r478s_rule": [by_r478["PN COM"], by_r478["PN COM"] + by_r478["COM PN"]]}


def counted_rows(layer: dict, r490, signs: Signs) -> dict:
    n = here = over = 0
    for rec in layer.values():
        heading = False
        for row in rows(rec, r490) if rec["support"] in TABLETS else []:
            named = any(map(signs.known, row))
            if not any(map(r490.is_numeral, row)):
                heading = named
            elif row[0] not in ("KU-RO", "PO-TO-KU-RO"):
                n, here, over = n + 1, here + named, over + (heading and not named)
    return {"rows_with_a_number": n, "a_known_sign_in_the_row": here, "in_the_heading_alone": over,
            "pct": round(100 * (here + over) / n)}


def offices(layer: dict, r490, r547) -> dict:
    """The sides of tablets with a number and those of them that have a word of account, at Haghia Triada and elsewhere;
    the share in each of R547's bands of damage at Haghia Triada gives what the same bands elsewhere would hold."""
    pool = []
    for rid, rec in layer.items():
        written = tokens(rec, r490)
        if rec["support"] in TABLETS and any(map(r490.is_numeral, written)):
            pool.append((rec, r547.census_doc(rid, rec)["band"],
                         any(r547.norm_a(t).strip() in ACCOUNT_WORDS for t in written), rid))
    home, away = [x for x in pool if x[0]["site"] == HT], [x for x in pool if x[0]["site"] != HT]
    share = {b: Fraction(sum(x[2] for x in home if x[1] == b), max(1, sum(x[1] == b for x in home)))
             for b in r547.BAND_ORDER}
    dates = collections.Counter(x[0]["context"] for x in home)
    same = [x for x in away if x[0]["context"] == dates.most_common(1)[0][0]]
    count = lambda xs: [sum(x[2] for x in xs), len(xs)]
    expected = lambda xs: round(float(sum(share[x[1]] for x in xs)), 1)
    return {"haghia_triada": count(home), "elsewhere": count(away),
            "elsewhere_which": sorted(x[3] for x in away if x[2]), "expected_elsewhere": expected(away),
            "date_of_haghia_triadas_tablets": dates.most_common(1)[0],
            "elsewhere_of_the_same_date": count(same), "expected_of_the_same_date": expected(same)}


def recurring(layer: dict, r490, signs: Signs, sets: int = 1000) -> dict:
    """Words, undamaged, by the tablets they stand on (the two sides of a tablet are one)."""
    on = collections.defaultdict(set)
    for rid, rec in layer.items():
        if rec["support"] in TABLETS:
            on[re.sub(r"[a-d]$", "", rid)] |= set(filter(signs.word, tokens(rec, r490)))
    times = collections.Counter(t for ts in on.values() for t in ts)
    pairs = [[a, b, n] for (a, b), n in sorted(shared(on).items(), key=lambda x: (-x[1], x[0])) if n >= 3]
    dealt = [shared(x) for x in words_dealt_anew(on, random.Random(750), sets)]
    of_three = [sum(n >= 3 for n in c.values()) for c in dealt]
    return {"words": len(times), "on_more_than_one_tablet": sum(n > 1 for n in times.values()),
            "pairs_with_three_or_more": pairs, "the_first_two_share": sorted(on[pairs[0][0]] & on[pairs[0][1]]),
            "such_pairs_when_dealt_anew": round(sum(of_three) / sets, 2),
            "sets_without_such_a_pair_pct": round(100 * of_three.count(0) / sets), "most_such_pairs": max(of_three)}


def shared(on: dict) -> dict:
    """How many words each pair of tablets shares."""
    by = collections.defaultdict(list)
    for tablet, words in on.items():
        for t in words:
            by[t].append(tablet)
    return collections.Counter(p for tablets in by.values() for p in itertools.combinations(sorted(tablets), 2))


def words_dealt_anew(on: dict, rng: random.Random, sets: int):
    """The words dealt anew among the tablets by swaps: each word on as many tablets, each tablet with as many words."""
    now = {tablet: set(words) for tablet, words in on.items()}
    ends = [(tablet, t) for tablet in sorted(on) for t in sorted(on[tablet])]
    for k in range(sets + 10):                                      # the first ten sets are for the mixing
        for _ in range(3 * len(ends)):
            i, j = rng.randrange(len(ends)), rng.randrange(len(ends))
            (a, x), (b, y) = ends[i], ends[j]
            if a != b and x not in now[b] and y not in now[a]:
                now[a] ^= {x, y}
                now[b] ^= {x, y}
                ends[i], ends[j] = (a, y), (b, x)
        if k >= 10:
            yield {tablet: set(words) for tablet, words in now.items()}


# --------------------------------------------------------------------------------------- sealings, and what is known
def sealings(layer: dict, r490, signs: Signs) -> dict:
    texts = {k: tokens(v, r490) for k, v in layer.items()}
    alone = collections.Counter(texts[k][0] for k, v in layer.items()
                                if v["support"] == "Nodule" and len(texts[k]) == 1)
    with_text = lambda kinds: [k for k, v in layer.items() if v["support"] in kinds and texts[k]]
    written = lambda kinds: [sum(any(map(r490.is_numeral, texts[k])) for k in with_text(kinds)), len(with_text(kinds))]
    kind = collections.Counter()
    for k in with_text(("Roundel",)):
        kind["man" if any(signs.read(t) and t.startswith("VIR") for t in texts[k]) else
             "goods" if any(map(signs.read, texts[k])) else
             "vessel" if any("-VS" in t for t in texts[k]) else "other"] += 1
    return {"alone_on_nodules": {s: alone[s] for s in SIX}, "next": alone.most_common(8)[6:],
            "on_the_w_documents": sum(t in SIX for k, ts in texts.items() if W_REGISTER.match(k) for t in ts),
            "roundels_by_what_stands_on_them": dict(sorted(kind.items())),
            "with_a_number": {"roundels": written(("Roundel",)), "sides_of_tablets": written(TABLETS)}}


def understood(layer: dict, r490, six: int, signs: Signs) -> dict:
    was = report("r747/headline_claims_reread.json")
    all_, plain = was["shares"]["everything_written"], was["function_tier"]["plain_words"]
    line = {k: all_[k][0] for k in ("numerals", "read", "assigned_to_a_class", "opaque")}
    line["plain_words"] = all_["plain_words_in_an_entry"][0] + all_["plain_words_elsewhere"][0]
    whole = sum(line.values())
    if whole != was["function_tier"]["r572"]["everything_written"]:
        raise SystemExit("R750: the parts are not the whole")
    x = r747.tiers(layer, r490)
    if {t for t in SIX if x["tier"][t][0] == "FUNCTION"} != {"*301"}:
        raise SystemExit("R750: of the six signs R490's rules do not class *301 alone")
    count = lambda rule: sum(n for t, n in x["occ"].items() if rule(t))
    goods = {"read": count(signs.read), "figs": count(lambda t: t == "NI"), "animals": count(ANIMAL.fullmatch),
             "wine_and_olives_by_number": count(BY_NUMBER.fullmatch), "vessels": count(lambda t: "-VS" in t)}
    as_read = {t: n for t, n in x["occ"].items() if x["tier"][t][0] == "READ" and not signs.read(t)}
    for_totals = {"KU-RO", "PO-TO-KU-RO"}
    by_habit = {t: n for t, n in as_read.items() if t not in PLACES | for_totals}
    named = lambda words: sum(as_read.get(t, 0) for t in words)
    if goods["read"] + sum(as_read.values()) != line["read"]:
        raise SystemExit("R750: the signs and words that count as read are not R747's")
    parts = {"numbers": line["numerals"], "goods_and_people": sum(goods.values()),
             "words_for_totals": named(for_totals), "places": named(PLACES), "read_by_habit": sum(by_habit.values()),
             "six_signs_on_sealings": six,
             "kind_suggested": line["assigned_to_a_class"] - six - (sum(goods.values()) - goods["read"]),
             "words_not_read": line["plain_words"], "nothing_known": line["opaque"]}
    followed = parts["numbers"] + parts["goods_and_people"] + parts["words_for_totals"]
    return {"everything_written": whole, "parts": {k: [n, round(100 * n / whole, 1)] for k, n in parts.items()},
            "r747s_line": line, "signs_for_goods_and_people": goods, "read_by_habit": by_habit,
            "can_be_followed": [followed, round(100 * followed / whole)],
            "numbers_among_them_pct": round(100 * parts["numbers"] / followed),
            "words_not_read": {"different": plain["types"], "ever_in_an_entry_with_a_number":
                               plain["types_ever_in_an_entry"]}}


# ---------------------------------------------------------------------------------------------------------- the words
def dealt_anew(edges: list, labels: dict, rng: random.Random, sets: int) -> dict:
    """How often the two signs of a pair have the same label, for each kind of label, against `sets` sets of pairs dealt
    anew: two pairs swap an end, unless a sign would meet itself, so that each sign keeps the number of its pairs."""
    n, es = len(edges), [list(e) for e in edges]
    same = lambda pairs: {k: sum(v[a] == v[b] for a, b in pairs) for k, v in labels.items()}
    found, dealt = same(edges), []
    for k in range(sets + 10):                                      # the first ten sets are for the mixing
        for _ in range(3 * n):
            i, j = rng.randrange(n), rng.randrange(n)
            (a, b), (c, d) = es[i], es[j] if rng.random() < 0.5 else es[j][::-1]
            if i != j and a != d and c != b:
                es[i], es[j] = [a, d], [c, b]
        if k >= 10:
            dealt.append(same(es))
    out = {k: {"found": x, "times_chance": round(x * sets / sum(y[k] for y in dealt), 2)} for k, x in found.items()}
    if sets >= 1000:                                                # fewer sets give the expectation, and no p
        for k, x in found.items():
            out[k]["p"] = round((1 + sum(y[k] >= x for y in dealt)) / (1 + sets), 4)
    return out


def sounds(r687) -> dict:
    """R687's first test on the current corpus and its control on Linear B, with R687's own seeds and order of calls;
    the same with the signs of the grid alone; and with each sign's number of pairs kept."""
    _, counts, sites = with_rule(r687, "CORPUS", r747.CURRENT, r687.load_la)
    out = {}
    for name, count, where, plain, step in (("linear_a", counts, sites, r687.LA_PLAIN_RE, 0),
                                            ("linear_b", r687.load_lb(), None, r687.LB_PLAIN_RE, 3)):
        whole = r687.plain_values(sorted({s for t in count for s in t.split("-")}), plain)
        pairs = r687.minimal_pairs(count)
        grid = {s: v for s, v in whole.items() if v[0].upper() in GRID}
        out[name] = {}
        for rule, values in (("as_r687", whole), ("grid", grid)):
            keys, strata, _ = r687.build_strata(pairs, values, count, where, "")
            take = list(strata.values()) if where else [strata[k] for k in ("all_L2", "final_L2", "all_L3", "final_L3")]
            got = r687.permutation_test(take, keys, values, random.Random(r687.SEED + step), "full")
            one = out[name][rule] = {
                "signs": len(values), "pairs": got["all_L2"]["n"], "same_consonant": got["all_L2"]["obs_sc"],
                "times_chance": round(got["all_L2"]["ratio_sc"], 2), "p": round(got["all_L2"]["p_sc"], 4)}
            if where:
                one["p_of_the_halves"] = [round(got[k]["p_sc"], 2) for k in ("ht_only_all_L2", "nonht_only_all_L2")]
        labels = {what: {s: v[k] for s, v in grid.items()} for k, what in enumerate(("consonant", "vowel"))}
        out[name]["each_sign_keeps_its_pairs"] = dealt_anew(
            [(x, y) for *_, x, y in pairs if x in grid and y in grid], labels, random.Random(r687.SEED), SETS[name])
    _, old, _ = r687.load_la()
    grid = {s: v for s, v in r687.plain_values(sorted({s for t in old for s in t.split("-")}), r687.LA_PLAIN_RE).items()
            if v[0].upper() in GRID}
    out["linear_a_uncorrected"] = {"each_sign_keeps_its_pairs": dealt_anew(
        [(x, y) for *_, x, y in r687.minimal_pairs(old) if x in grid and y in grid],
        {"consonant": {s: v[0] for s, v in grid.items()}}, random.Random(r687.SEED), SETS["linear_a_uncorrected"])}
    if not {("A-KA-RA", "A-KA-RU"), ("A-KA-RU", "A-KA-RA")} & {(a, b) for a, b, *_ in r687.minimal_pairs(counts)}:
        raise SystemExit("R750: the paper's example is no pair of the corpus")
    return out


def linear_b(name: str, files=("lb", "lb2")) -> set:
    """The words of a list of Linear B, by default of both digitisations, in the spelling of the corpus of Linear A."""
    files = [LINEAR_B / f"{x}_{name}.tsv" for x in files]
    return {line.split("\t")[0].upper().translate(str.maketrans("23", "₂₃"))
            for f in files for line in f.read_text(encoding="utf-8").split("\n")[1:] if line}


def written_alike(words: set, other: set, values: dict, rng: random.Random, sets: int) -> dict:
    """Which words stand in both lists; how many do when the consonants are dealt anew among the signs of one vowel."""
    by, split = collections.defaultdict(list), [t.split("-") for t in sorted(words)]
    for s in sorted({s for t in split for s in t}):
        if values.get(s, ("",))[0]:
            by[values[s][1]].append(s)
    found, counts = sorted(words & other), []
    for _ in range(sets):
        new = {}
        for signs in by.values():
            new.update(zip(signs, rng.sample(signs, len(signs))))
        counts.append(sum("-".join(new.get(s, s) for s in t) in other for t in split))
    return {"found": found, "mean_of_the_sets": round(sum(counts) / sets, 1),
            "p": round((1 + sum(n >= len(found) for n in counts)) / (1 + sets), 4)}


def alike(r687) -> dict:
    long = lambda ts: {t for t in ts if t.count("-") >= 2}
    words = long(with_rule(r687, "CORPUS", r747.CURRENT, r687.load_la)[1])
    values = r687.plain_values(sorted({s for t in words for s in t.split("-")}), r687.LA_PLAIN_RE)
    out = written_alike(words, long(linear_b("lexicon")), values, random.Random(r687.SEED), 2000)
    return {"words": len(words), **out,
            "of_these_names_in_linear_b": sorted(set(out["found"]) & linear_b("name_slots"))}


def copied(made_up: list, tested: list) -> int:
    """How many of the made-up words begin with the same three signs as one of the tested words."""
    heads = {tuple(t[:3]) for t in tested}
    return sum(tuple(t[:3]) in heads for t in made_up)


def whole_names(r696, sets: int = 300) -> dict:
    r692 = r696.r692
    lexicon, in_slots = r692.load_lb()
    names = r696.build_index(sorted(in_slots & set(lexicon)))
    entries = {t for rec in with_rule(r692, "CORPUS", r747.CURRENT, r692.load_la_layout) for t in rec["entries"]}
    words = [t for t in map(r692.signs_of, sorted(entries)) if len(t) >= 3 and all(map(r696.is_plain, t))]
    match = lambda ts: [t for t in ts if r696.stem_matches(t, names)]
    whole = lambda ts: [t for t in ts if any(kind == "FULL" for *_, kind in r696.stem_matches(t, names))]
    model, rng, n = r696.markov_model(words), random.Random(r696.SEED), collections.Counter()
    for _ in range(sets):
        made_up = r696.sample_words(model, len(words), rng, exclude=set(map(tuple, words)))
        longer, exact = match(made_up), len(whole(made_up))
        n.update(longer=len(longer), copied=copied(longer, match(words)), whole=exact,
                 as_many=exact >= len(whole(words)))
    found = ["-".join(t) for t in whole(words)]
    return {"words_of_the_accounts": len(words), "whole": found,
            "in_both_lists_of_names": sorted(set(found) & linear_b("name_slots", ["lb"])
                                             & linear_b("name_slots", ["lb2"])),
            "made_up_words_whole": round(n["whole"] / sets, 2), "sets_with_as_many": [n["as_many"], sets],
            "r696s_matches": len(match(words)), "made_up_words_by_r696s_rule": round(n["longer"] / sets, 1),
            "of_these_copied_pct": round(100 * n["copied"] / n["longer"])}


def formula(layer: dict, baseline: dict, r462) -> dict:
    out = {}
    for name, data in (("digital_text", baseline), ("current", layer)):
        several, right, wrong = 0, 0, 0
        for rec in r462.build_records(data)[1]:
            got = [r462.SLOT_IDS.index(s) for s in r462.realised_slot_order(rec)]
            pairs = [(a, b) for i, a in enumerate(got) for b in got[i + 1:]]
            several, right = several + 1, right + sum(a < b for a, b in pairs)
            wrong += sum(a > b for a, b in pairs)
        out[name] = {"inscriptions": several, "pairs": right + wrong, "out_of_order": wrong}
    return out


# ------------------------------------------------------------------------------------------------ the committed values
def committed() -> dict:
    r711 = report("r711/current_corpus_reruns.json")["rows"]
    moved = {r["round"]: {k: v for k, _, v in r["moved_p_or_power"]} for r in r711}
    label = {r["round"]: r["labels_current"][0] for r in r711}
    r688, r696, r724 = (report(x) for x in ("r688/power_audit.json", "r696/stem_equations.json",
                                            "r724/theonym_positive_control.json"))
    r744, r748 = report("r744/commodity_mix_by_date.json"), report("r748/other_languages_control.json")
    r749 = report("r749/seals_of_the_nodules.json")
    r751 = report("r751/words_in_both_scripts.json")
    alike = r751["current"]["questions"]["T1 whole words"]
    alike |= {"own": round(alike["expected"] / r751["ratio"]["whole"], 2), "ratio": r751["ratio"]["whole"],
              "languages": r751["languages"]}
    invented = sum(r["category"] == "CONTROL" for r in r688["census_rows"])
    lap = lambda a, b: r749["overlap"].get(f"{a} {b}", r749["overlap"].get(f"{b} {a}"))
    on_seal = collections.Counter(s for t in SIX for s in r749["table"][t])
    now, before = r748["verdict"], r748["by_the_baseline"]
    again = {k: r748["r704_again"][f"the {k} corpus"] for k in ("current", "baseline")}
    early, late, greek = r744["early"], r744["late"], r748["languages"]["ell"]["result"]["samples"]
    could = [v["testable_with_same_length_comparand"] for v in r688["census"].values()]
    sums = report("r747/headline_claims_reread.json")["written_sums"][HT]["with_its_gaps_closed"]
    return {
        "endings": {"samples_found": round(30 * moved["r706"][".d3_power.power"]), "samples": 30,
                    "p_linear_a": round(moved["r706"][".d2_entropy.LA name-slot types.p_less"], 2),
                    "vowel_pairs": moved["r690"][".gates.power_n_final"],
                    "vowels_p": round(moved["r690"][".gates.p1"], 2),
                    "vowels_would_be_seen_pct": round(100 * moved["r690"][".post_hoc_power_lb_strength"]),
                    "labels": [label["r690"]["verdict"], label["r706"]["labels"]["q6"]]},
        "names": {"verdict": now["verdict"], "languages": now["languages"], "families": now["families"],
                  "share_as_far_pct": round(100 * now["share_with_linear_as_z"], 1),
                  "size": [round(now["size"], 2), round(before["size"], 2)],
                  "p": [round(again[k]["largest_calibrated_p"], 3) for k in ("current", "baseline")],
                  "r704s_rule": [again[k]["r704s_rule_gives"] for k in ("current", "baseline")],
                  "p_of_the_contrast": [round(r748["contrast"][f"the {k} corpus"]["p"], 3)
                                        for k in ("current", "baseline")],
                  "greek_surplus": round(sum(x["surplus"] for x in greek) / len(greek), 3),
                  "r696": {"label": label["r696"]["verdict"], "found": r696["observed"]["matched_in_names"],
                           "by_its_made_up_words": round(r696["t2"]["expected_chance_matched"], 1)}},
        "planted_quarter_found_in": round(100 * again["current"]["power_at_that_line"]["0.25"]),
        "readings": {"could_have_passed": sum(could),
                     "cases": sum(v["denominator"] for v in r688["census"].values()) - invented, "invented": invented,
                     "gods": [r724["passed"], len(r724["controls"])]},
        "dates": {"verdict": r744["verdict"], "sign": early["mix"]["HIDE"], "late_with_it": late["mix"].get("HIDE", 0),
                  "rooms": sorted({d["spot"] for d in early["documents"] if "HIDE" in d["tokens"]}),
                  "early_and_late_sites": sorted({d["site"] for d in early["documents"]} & set(late["mix_by_site"]))},
        "sums_at_haghia_triada": dict(sums),
        "seals_of_the_six": {"each_sign_on": {t: len(r749["table"][t]) for t in SIX}, "seals": len(on_seal),
                             "with_more_than_one": sum(n > 1 for n in on_seal.values())},
        "places_in_linear_b": sorted(PLACES & linear_b("lexicon")),
        "names_of_vessels": report("r754/names_of_vessels.json")["loose"],
        "without_the_word": report("r753/totals_without_the_word.json"),
        "counted_or_measured": report("r755/counted_or_measured.json"),
        "own_syllables_give": {"words_alike": alike, "names_of_the_accounts": report("r751/after_the_run.json")[
            "names_of_either_list"]["times_ratio"]},
        "seals_shared": {"*301 with ZE": round(lap("*301", "ZE"), 2),
                         "*301 with KA, KU, RO, SI": round(max(lap("*301", s) for s in ("KA", "KU", "RO", "SI")), 2)}}


def fraction_signs(layer: dict) -> dict:
    signs, sites = collections.Counter(), collections.defaultdict(set)
    for rec in layer.values():
        for g in rec.get("words") or []:
            for ch in g:
                if 0x10740 <= ord(ch) <= 0x10755:
                    signs[ch] += 1
                    sites[ch].add(rec["site"])
    if signs.most_common(1)[0][0] != J_SIGN:
        raise SystemExit("R750: J is not the commonest fraction sign")
    return {"different": len(signs), "sites_with_j": len(sites[J_SIGN])}


# ------------------------------------------------------------------------------------------------ the paper's sentences
def word(n: int) -> str:
    return WORDS[n] if n < len(WORDS) else f"{n:,}"


def say(words: str, holds: bool) -> str:
    """A sentence whose words depend on a condition: marked where the condition no longer holds."""
    return words if holds else f"NOT SO ANY MORE: {words}"


def sentences(d: dict) -> list:
    """[(where in the paper, words that stand in it, their source)]."""
    c, t, x, o, r, q = (d[k] for k in ("corpus", "totals", "examples", "offices", "order", "fraction_signs"))
    s, u, v, f, k = d["sealings"], d["understood"], d["sounds"], d["formula"], d["committed"]
    sums, names, ends = k["sums_at_haghia_triada"], k["names"], k["endings"]
    lost = t["a_lost_sign_beside_a_number_of_the_list"]
    part, far, twice, on_seals = u["parts"], r["outside_haghia_triada"], d["recurring"], k["seals_of_the_six"]
    row = lambda name: f"{part[name][0]:,} | {part[name][1]}% |"
    rounds = s["with_a_number"]["roundels"]
    roundel = s["roundels_by_what_stands_on_them"]
    kept = {n: v[n]["each_sign_keeps_its_pairs"] for n in v}
    two = ("as_r687", "grid")
    listed = lambda ts: f"{', '.join(ts[:-1])} and {ts[-1]}"
    pairs = lambda result: f"{result['consonant']['times_chance']:.1f}"
    e89, w104 = x["HT 89, entries"], x["HT 104, words and whole numbers"]
    both, exact, five = d["written_alike"], d["whole_names"], k["own_syllables_give"]["words_alike"]
    vessels = k["names_of_vessels"]["lists"]["Akkadian, 2nd millennium"]["the five"]
    hidden = k["without_the_word"]
    by_kind, unnamed = k["counted_or_measured"]["known_case"], k["counted_or_measured"]["rest"]
    several = k["counted_or_measured"]["with_people"]
    (m_n, m_f), (c_n, c_f) = ((by_kind[x]["rows"], by_kind[x]["with_a_fraction"]) for x in ("MEASURED", "COUNTED"))
    t1, covered = hidden["current"]["T1"], hidden["design"]["controls"]["the_word_taken_for_any_other"]
    return [
        ("Summary", say("make up about half of everything written that is not damaged; seven in ten of these are "
                        "numbers", 46 <= u["can_be_followed"][1] <= 54 and 67 <= u["numbers_among_them_pct"] <= 73),
         "R747, R750"),
        ("Summary", say("in about four of ten rows with a number, what is counted",
                        37 <= d["counted_rows"]["pct"] <= 43), "R750"),
        ("Summary", f"which the common words of {names['languages']} other languages, nearly all of them living, do "
                    "not", "R748"),
        ("1", f"It has {c['records']:,} records, roughly one for each inscribed side or piece; on {c['with_text']:,} "
              "of them at least one sign survives", "R750"),
        ("1", f"comes to {u['everything_written']:,} items: numbers, single signs and words", "R747"),
        ("1", f"{c['undamaged_with_a_lost_sign_beside']} of the items stand beside a lost sign", "R750"),
        ("1", f"Without the numbers there are {c['different_signs_and_words']} different ones, and "
              f"{c['of_these_once']} of these occur once", "R750"),
        ("1", say("Two thirds of all signs and words come from one place, Haghia Triada",
                  0.64 < c["from_haghia_triada"] / c["signs_and_words"] < 0.69), "R750"),
        ("1", say("More than half of the records are nodules, small lumps of clay with a seal impression, and nearly "
                  "all of these bear a single sign or word", c["nodules_with_text"] > c["records"] / 2
                  and c["nodules_with_one_sign_or_word"] > 0.98 * c["nodules_with_text"]), "R750"),
        ("2", say(f"On tablet HT 89 five entries have the numbers {', '.join(e89[:-1])} and {e89[-1]}. After them "
                  f"stands KU-RO with {x['HT 89, KU-RO']}, which is their sum",
                  len(e89) == 5 and sum(map(Fraction, e89)) == Fraction(x["HT 89, KU-RO"])), "R750"),
        ("2", f"{t['with_a_list']} times it stands under a list that can be added up as a whole. "
              f"{word(t['agree_with_the_list']).capitalize()} of these totals agree with the sum within one unit, "
              f"{word(t['agree_with_the_list_exactly'])} of them exactly; if KU-RO's number were just any number of "
              f"its list, {t['chance_of_the_lists_pct']:.0f}% would agree", "R527, R750"),
        ("2", f"a lost sign stands beside one of the numbers in {word(lost['disagree'][0])} of the "
              f"{word(lost['disagree'][1])} lists that do not agree, and in {word(lost['agree'][0])} of the "
              f"{word(lost['agree'][1])} that do", "R750"),
        ("2", say(f"On HT 122 it has {x['HT 122, PO-TO-KU-RO']}, which is the totals {x['HT 122, KU-RO'][0]} and "
                  f"{x['HT 122, KU-RO'][1]} and the {' '.join(x['HT 122, after the first KU-RO'])} that stands after "
                  "the first of them", int(x["HT 122, PO-TO-KU-RO"])
                  == sum(map(int, x["HT 122, KU-RO"] + x["HT 122, after the first KU-RO"]))), "R750"),
        ("2", f"In {hidden['design']['lists']} whole lists we could test {t1['cases']} first or last numbers", "R753"),
        ("2", say(f"{word(t1['fit']).capitalize()} is the sum of the others but for a sixteenth, on HT 12, "
                  "as J. Younger had noted; chance alone gives "
                  f"{t1['expected']} (p = {t1['p']:.2f}). So no such habit is shown",
                  t1["label"] == "NOT_SHOWN" and [f["document"] for f in t1["found"]] == ["HT12"]), "R753"),
        ("2", say(f"with the word covered it finds {word(covered['fit'])} of KU-RO's own totals, where chance gives "
                  f"{covered['expected']}", covered["p"] < 0.01), "R753"),
        ("2", say("those are often off, and a few silent ones like them could have escaped us",
                  hidden["design"]["power"]["5"]["as_sloppy_as_ku_ro"] < 0.5), "R753"),
        ("2", say("KI-RO is usually read as \"owed\". One tablet fits: HT 34 has "
                  f"{x['HT 34, before KI-RO'][0]}, {x['HT 34, before KI-RO'][1]} and then KI-RO with "
                  f"{x['HT 34, KI-RO']}. That is one case, and the sums do not decide whether it is right",
                  int(x["HT 34, before KI-RO"][0]) - int(x["HT 34, before KI-RO"][1]) == int(x["HT 34, KI-RO"])),
         "R533, R747, R750"),
        ("2", say(f"it does so in {r['word_first'][0]} of the {r['word_first'][1]} rows of tablets that have both, and "
                  f"outside Haghia Triada in all {far[1]}, at {word(len(r['sites_outside']))} sites. The one "
                  "exception, on HT 88, is a word after the sign for figs", r["not_word_first"] == ["HT88"]
                  and far[0] == far[1] and x["HT 88, after the sign for figs"] == ["KI-KI-NA"]), "R750"),
        ("2", say(f"{word(len(twice['pairs_with_three_or_more'])).capitalize()} pairs of tablets share three or more "
                  "words: HT 86 and 95 share six; HT 10 and 85, HT 85 and 122, ZA 4 and 15 four each; HT 9 and 122, "
                  "HT 87 and 117 three each", twice["pairs_with_three_or_more"] == [
                      ["HT86", "HT95", 6], ["HT10", "HT85", 4], ["HT122", "HT85", 4], ["ZA15", "ZA4", 4],
                      ["HT117", "HT87", 3], ["HT122", "HT9", 3]]), "R750"),
        ("2", say("If the words are dealt anew among the tablets, there is mostly no such pair",
                  twice["sets_without_such_a_pair_pct"] >= 80 and twice["most_such_pairs"] < 5), "R750"),
        ("2", say("In about four of ten rows with a number such a sign stands in the row or in the heading over it; in "
                  "the others we do not know what is counted", 37 <= d["counted_rows"]["pct"] <= 43), "R750"),
        ("2", say(f"people and animals nearly always come in whole numbers ({c_f} of {c_n} rows have a fraction), "
                  f"grain, oil, wine, figs, olives and spices do not ({m_f} of {m_n}). Of the {unnamed['rows']} rows "
                  f"without a sign {unnamed['with_a_fraction']} have a fraction; up to a fifth of these, or more, "
                  "could still be counted things",
                  0.15 < unnamed["of_these_could_be_counted"] / unnamed["with_a_fraction"] < 0.2
                  and unnamed["within_the_limits_of_the_rate"][1] < unnamed["with_a_fraction"] / 2), "R431, R755"),
        ("2", f"the largest numbers stand with grain, {sums['grain']:,} in all, against {sums['figs']} with figs, "
              f"{sums['oil']} with oil and {sums['wine']} with wine", "R475, R747"),
        ("2", f"The corpus has {word(q['different'])} different signs for fractions", "R750"),
        ("2", say(f"HT 104 has three entries, with {w104[0][1]} and J, {w104[1][1]} and J, and {w104[2][1]}, "
                  f"and then KU-RO with {x['HT 104, KU-RO']}. The whole numbers "
                  f"make {x['HT 104, sum of the whole numbers']}, so the two signs J make one, and J is ½",
                  x["HT 104, J"] == 2 and len(w104) == 3
                  and int(x["HT 104, KU-RO"]) == x["HT 104, sum of the whole numbers"] + 1), "R468, R750"),
        ("2", say(f"Six signs, KU, KA, SI, RO, ZE and \\*301, stand alone on {sum(s['alone_on_nodules'].values())} of "
                  f"the {c['nodules_with_text']} nodules", min(s["alone_on_nodules"].values()) > s["next"][0][1] + 10),
         "R750"),
        ("2", "at Haghia Triada each of the six is found with "
              f"{word(min(on_seals['each_sign_on'].values()))} or more different seals, and of the"
              f" {on_seals['seals']} seals that are found with any of them {on_seals['with_more_than_one']} "
              "are found with more than one", "R749"),
        ("2", say("\\*301 and ZE stand mostly under other seals than KA, KU, RO and SI",
                  k["seals_shared"]["*301 with ZE"] > 0.5 and k["seals_shared"]["*301 with KA, KU, RO, SI"] < 0.1),
         "R749"),
        ("2", f"On {sum(roundel.values()) - roundel['other']} of {rounds[1]} stands a sign for goods, for a man or for "
              "a vessel, on the others mostly a sign that is not understood", "R473, R750"),
        ("2", f"J, the commonest fraction sign, stands at {word(q['sites_with_j'])} of them", "R541, R750"),
        ("2", say(f"stand on {o['haghia_triada'][0]} of the {o['haghia_triada'][1]} sides of tablets with a number "
                  f"from Haghia Triada, and on {word(o['elsewhere'][0])} of as many from elsewhere. If the sides from "
                  "elsewhere had such words as often as equally damaged ones from Haghia Triada, there would be "
                  f"{round(o['expected_elsewhere'])}", o["haghia_triada"][1] == o["elsewhere"][1]),
         "R547, R750"),
        ("2", say(f"{o['elsewhere_of_the_same_date'][1]} of the sides from elsewhere are of the same date (LM IB, the "
                  f"phase that ends about 1450 BC), and {word(o['elsewhere_of_the_same_date'][0])} of these has such a "
                  f"word, where {round(o['expected_of_the_same_date'])} would be expected",
                  o["date_of_haghia_triadas_tablets"][0] == "LMIB"), "R547, R744, R750"),
        ("3", f"| Numbers | {row('numbers')}", "R747"),
        ("3", f"| Signs for goods, animals, people and vessels | {row('goods_and_people')}", "R747, R750"),
        ("3", f"| KU-RO and PO-TO-KU-RO | {row('words_for_totals')}", "R747"),
        ("3", say(f"| Names of places known from Linear B | {row('places')}",
                  k["places_in_linear_b"] == ["PA-I-TO", "SE-TO-I-JA", "SU-KI-RI-TA"]), "R466, R750"),
        ("3", say("| Words with a customary reading that is not proved: KI-RO, JA-SA-SA-RA-ME and a few others | "
                  f"{row('read_by_habit')}", {"KI-RO", "JA-SA-SA-RA-ME"} < set(u["read_by_habit"])), "R747, R750"),
        ("3", f"| The six signs on nodules and other sealings, meaning unknown | {row('six_signs_on_sealings')}",
         "R750"),
        ("3", "| Other signs and words whose kind is suggested by a list, by their form or by their place, meaning "
              f"mostly unknown | {row('kind_suggested')}", "R747, R750"),
        ("3", f"| Words in signs of known sound, not read | {row('words_not_read')}", "R747"),
        ("3", f"| Nothing known | {row('nothing_known')}", "R747"),
        ("3", f"The first three rows are what can be followed: {u['can_be_followed'][0]:,} of "
              f"{u['everything_written']:,} items, {u['can_be_followed'][1]}%", "R747, R750"),
        ("3", say("Six words can be read: KU-RO, PO-TO-KU-RO and four names of places, three of these only "
                  "probably", len(PLACES) == 4),
         "R466, R750"),
        ("3", f"not read are {u['words_not_read']['different']} different ones, and "
              f"{u['words_not_read']['ever_in_an_entry_with_a_number']} of them stand in an entry with a number at "
              "least once", "R747"),
        ("4", say("Words that differ in one sign only, such as A-KA-RA and A-KA-RU, share the consonant of that sign "
                  f"{pairs(kept['linear_a'])} times as often as by chance (p below 0.02), and as often in Linear B. "
                  "(An allowance for signs that stand in many such pairs was made afterwards; without it the "
                  "numbers are higher", 0.005 < kept["linear_a"]["consonant"]["p"] < 0.02
                  and pairs(kept["linear_a"]) == pairs(kept["linear_b"])
                  and all(v[n][z]["times_chance"] > kept[n]["consonant"]["times_chance"] + 0.1
                          for n in ("linear_a", "linear_b") for z in two)), "R687, R750"),
        ("4", say("By the rule fixed beforehand the question is undecided, because neither Haghia Triada alone nor the "
                  "other sites alone show the effect, where the words are few",
                  min(min(v["linear_a"][y]["p_of_the_halves"]) for y in two) > 0.05), "R687"),
        ("4", say("for the vowels it finds no such effect", kept["linear_a"]["vowel"]["p"] > 0.05), "R750"),
        ("4", f"this shows in {ends['samples_found']} of {ends['samples']} samples", "R706, R711"),
        ("4", say("In Linear A it does not show", ends["p_linear_a"] > 0.05), "R706, R711"),
        ("4", say(f"no pair of vowels is preferred ({ends['vowel_pairs']} pairs of words, p = {ends['vowels_p']})",
                  ends["vowels_p"] > 0.2), "R690, R711"),
        ("4", f"would have been seen in {ends['vowels_would_be_seen_pct']}% of cases, provided that the vowels of the "
              "signs are those of Linear B", "R690, R711"),
        ("4", say("So the words in the accounts do not end as Greek words do, nor do they show, in this script, other "
                  "endings as regular as theirs. This does not say which language they belong to",
                  ends["labels"] == ["ORTHOGRAPHIC_VARIATION_FAVOURED", "Q6_GENRE_ROBUST"]), "R690, R706"),
        ("4", "five times as many parallels among the words of the Knossos tablets as with shuffled sounds",
         "Steele and Meißner 2017"),
        ("4", say(f"{word(len(both['found'])).capitalize()} words of three or more signs are written alike in the two "
                  "scripts, among them KI-DA-RO, DA-I-PI-TA and three names of places; if the consonants of the signs "
                  "are exchanged at random and the vowels kept, it is "
                  f"{word(round(both['mean_of_the_sets']))} (p below 0.001; counted afterwards)",
                  both["p"] < 0.001 and {"KI-DA-RO", "DA-I-PI-TA", *k["places_in_linear_b"]} <= set(both["found"])),
         "R683, R750"),
        ("4", say("words made of Linear A's common syllables would be met about "
                  f"{word(round(five['expected']))} times, by our estimate from {five['languages']} other "
                  f"languages, and by the rule fixed beforehand {word(five['linear_a'])} is not clearly more "
                  f"(p = {five['p']:.3f}; we ask for 0.01)", five["label"] == "NOT_SHOWN"
                  and five["linear_a"] == len(both["found"])), "R751"),
        ("4", say(f"{word(len(exact['whole'])).capitalize()} of the {word(len(both['found']))} words that both scripts "
                  "write alike stand in the accounts and are written like names in Linear B: "
                  f"{listed(exact['whole'])}, {word(len(exact['in_both_lists_of_names']))} of them in both "
                  f"lists; about {word(round(k['own_syllables_give']['names_of_the_accounts']))} would be expected",
                  exact["sets_with_as_many"][0] == 0 and set(exact["whole"]) <= set(both["found"])),
         "R644, R696, R750, R751"),
        ("4", say("An earlier count of ours had found nothing, but its made-up words mostly copied the real ones",
                  exact["of_these_copied_pct"] > 75 and names["r696"]["label"] == "EQUATIONS_NOT_ENRICHED"),
         "R696, R711, R750"),
        ("4", say(f"The lean is as large as if a quarter of these beginnings ({names['size'][0]}) came from those "
                  "names", 0.2 < names["size"][0] < 0.3), "R704, R748"),
        ("4", say("By a rule that we wrote after we had seen the lean, we count it as shown if p stays below 0.01 in "
                  "each of three ways of counting. On the corrected corpus it just does "
                  f"({names['p'][0]} at most); on the uncorrected one, where we first "
                  f"saw the lean, it does not ({names['p'][1]}, with a size of {names['size'][1]:.2f})",
                  names["r704s_rule"] == ["FORMANT_LINK_CALIBRATED", "INDETERMINATE"]), "R692, R704, R748"),
        ("4", "Linear A's words outside the accounts show no such lean, though by the same rule the difference between "
              f"the two groups is not shown (p = {names['p_of_the_contrast'][0]}, and "
              f"{names['p_of_the_contrast'][1]} on the uncorrected corpus)", "R748"),
        ("4", say(f"Nor do the common words of {names['languages']} languages from {names['families']} families, "
                  f"written as Linear B would write them: {names['share_as_far_pct']}% of the samples drawn from them "
                  "come as far", names["verdict"] == "OTHER_LANGUAGES_DO_NOT_LEAN"), "R748"),
        ("4", "where a quarter of the beginnings is taken from Linear B's names, it finds this in "
              f"{k['planted_quarter_found_in']} of 100 cases", "R748"),
        ("4", f"nearly all of the {names['languages']} are living languages", "R748"),
        ("4", say("Modern Greek was expected to lean to Linear B's ordinary words, and did not",
                  names["greek_surplus"] > 0), "R748"),
        ("4", "a wrong spelling would hide a lean and not create one", "R748"),
        ("4", say("Three names are written with the same signs in Linear B: PA-I-TO, which is Phaistos, SE-TO-I-JA, "
                  "a place on the tablets of Knossos and probably here too, and SU-KI-RI-TA, probably Sybrita",
                  len(k["places_in_linear_b"]) == 3), "R466, R750"),
        ("4", say(f"{f['digital_text']['inscriptions']} inscriptions have two or more of its main parts, and of the "
                  f"{f['digital_text']['pairs']} pairs of parts none stands in the wrong order",
                  not f["digital_text"]["out_of_order"]), "R462"),
        ("4", say(f"{word(f['current']['inscriptions'])} inscriptions with {f['current']['pairs']} pairs are left, "
                  "again without an exception", not f["current"]["out_of_order"]), "R745"),
        ("4", "No reading of an unread word has passed a test of ours", "R508, R517, R518, R519, R688"),
        ("4", f"of the {k['readings']['cases']} cases that we tried only {word(k['readings']['could_have_passed'])} "
              "could have passed at all", "R688"),
        ("4", f"lets only {word(k['readings']['gods'][0])} of {word(k['readings']['gods'][1])} gods pass", "R724"),
        ("4", say(f"{word(vessels['fit'])} of the {word(vessels['of'])} find a match among a hundred Akkadian names of "
                  "vessels of the second millennium, KA-RO-PA₃ for instance in *karpatu*", vessels["entries"] == 100
                  and "karpatu" in vessels["found"]["KA-RO-PA3"]), "R754"),
        ("4", f"other words of Linear A give {vessels['other_words_expected']:.1f} (p = "
              f"{vessels['p_other_words']:.2f})", "R754"),
        ("4", f"a hundred other Akkadian nouns give {vessels['other_nouns_expected']:.1f}", "R754"),
        ("4", "one of them with lists drawn from dictionaries (p about 0.01)", "R754"),
        ("4", say("five of Linear B's names of vessels do not show in this way that its language is Greek",
                  k["names_of_vessels"]["control"]["five_at_a_time"]["both_p_at_0.01_or_less"] == 0), "R754"),
        ("5", "the first tells few signs even in Linear B's much longer list", "R752"),
        ("5", f"{word(len(several)).capitalize()} of them stand with two to "
              f"{max(n for x in several.values() for _, n, _ in x['people'])} people (" + word(sum(
                  all(where == "heading" for *_, where in x["people"]) for x in several.values()))
              + " of these by the heading of the list)", "R755"),
        ("5", "The endings speak against Greek, and against any language whose names would show endings as regular in "
              "this script", "R690, R706"),
        ("5", "We found no dates, and amounts come back on other tablets no more often than chance allows",
         "R520, R522"),
        ("5", say("Early and late tablets differ above all in one sign, \\*180, which stands only on early ones, in "
                  "two rooms", len(k["dates"]["rooms"]) == 2 and not k["dates"]["late_with_it"]
                  and k["dates"]["verdict"] == "DIFFERENCE_CONFOUNDED"), "R744"),
        ("5", say("But no site has signs for goods on tablets of both times", not k["dates"]["early_and_late_sites"]),
         "R744"),
        ("Works cited", f"(the lists of the {names['languages']} and of the {five['languages']} languages)",
         "R748, R751"),
    ]


def build() -> dict:
    layer = json.loads(r747.CURRENT.read_text(encoding="utf-8"))
    baseline = json.loads(r747.BASELINE.read_text(encoding="utf-8"))
    load = lambda n, stem: r747._load(f"r750_{n}", f"analysis/{stem}.py")
    r490 = load("r490", "r490_decipherment_scorecard")
    r527, r547 = load("r527", "r527_arithmetic_error_typology"), load("r547", "r547_damage_survivorship_audit")
    r462, r687 = load("r462", "r462_libation_pericope_template"), load("r687", "r687_grid_consistency_minimal_pairs")
    r696 = load("r696", "r696_onomastic_stem_equations")
    signs = Signs(layer, r490)
    seal = sealings(layer, r490, signs)
    d = {"round": "r750", "post_hoc": True,
         "layer_sha256": hashlib.sha256(r747.CURRENT.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
         "corpus": corpus(layer, baseline, r490), "totals": totals(layer, r527, r547, r490),
         "examples": examples(layer, r527, r490), "order": order(layer, r490, signs),
         "counted_rows": counted_rows(layer, r490, signs), "offices": offices(layer, r490, r547),
         "recurring": recurring(layer, r490, signs),
         "fraction_signs": fraction_signs(layer), "sealings": seal,
         "understood": understood(layer, r490, seal["on_the_w_documents"], signs), "sounds": sounds(r687),
         "written_alike": alike(r687), "whole_names": whole_names(r696), "formula": formula(layer, baseline, r462),
         "committed": committed()}
    return {**d, "sentences": [{"section": a, "words": b, "source": c} for a, b, c in sentences(d)]}


def results_lines(d: dict) -> list:
    out = ["R750 -- THE NUMBERS OF THE SHORT PAPER (post hoc)", f"corpus: the current layer, sha256 "
           f"{d['layer_sha256'][:16]}...", ""]
    for part in [k for k, v in d.items() if isinstance(v, dict)]:
        out.append(part.upper().replace("_", " "))
        out += [f"   {k}: {json.dumps(v, ensure_ascii=False)}" for k, v in d[part].items()]
        out.append("")
    out.append("THE SENTENCES OF THE PAPER THAT CARRY A NUMBER OR REST ON A FINDING, WITH THEIR SOURCES")
    out += [f"   [{s['section']}] {s['words']}   <- {s['source']}" for s in d["sentences"]]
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
