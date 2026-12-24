"""
R757 -- THE NAMES AND THE ENDINGS ONCE MORE: WHAT THE REVIEW OF 23 DECEMBER 2026 CHANGED IN THE SHORT PAPER (post hoc)
=====================================================================================================================

Why. The short paper (R750) made two statements on the words in the accounts: they do not end as names in Linear B end,
and they begin like these names more often than chance allows. A review of the whole project on 2026-12-23 found that
the second rests on one of two lists of names, on a few entries of it, and on a test that had never been shown to find
real names; and that the first says less than it seemed to. This script makes these counts; R750's script takes the
paper's sentences from its report. Everything here was counted after the data had been seen.

1. names_by_list(): R748's calibrated p of Linear A's lean (its model F1, which gives the largest p of the three) with
   the first list of names, with the second, and with both joined (a word is a name if either list has it as one). Then
   the same after six entries that stand in both lists and name no person have been put to the other words. On their
   tablets they are ki-ni-di-ja, women of Knidos (PY 189, PY 792); ra-ti-jo and pa-i-ti-ja, people or things of two
   towns; ku-re-we, a troop of 20 to 60 men (PY 519, PY 654); pi-ru-te and u-de-wi-ne, places (PY 519, PY 3, PY 595).
   They were found by looking at the entries that carry the lean, so that this shows how much hangs on a few words and
   not what a clean list would give. Names that a list has missed work the other way: te-ja-ro (in a list of men, KN V
   479), u-re-u (PY Vn 865) and o-ta-ki (in a list of women, MY Fo 101) stand among the first list's other words, and a
   third count puts them to the names as well.
2. real_names(): whether R748's test finds real names. The names found only at Knossos are tested against the names and
   other words of Pylos, and the reverse, as if they were a language of their own; and once more with the names that
   both places have left in, which the test then finds again in the list.
3. whole_names(): R750's five words of the accounts that are written like names in Linear B, if a word is a name only by
   the rules N1 to N5 of the lists. The rules N6 and N7 were added by their maker after da-i-pi-ta and ki-da-ro had been
   found missing (data/external/zolden/hypotheses.tsv, row onomasticon_slot).
4. single_readings(): R751's count of the words that both scripts write alike, with A-TI-KA (the first three signs of
   the roundel ZA Wc 2, which GORILA II divides from the rest and GORILA V does not), and without PA-I-TO or
   SU-KI-RI-TA, whose last or third sign is disputed. The registered result stands; this shows on how little its label
   hangs. by_one_length(): the same count for the words of three and of four signs apart, each with the factor that the
   words of its length have in the other languages. R751 took one factor for both and says itself that it expects too
   few words of four signs (needs LINA_NORTHEURALEX).
5. first_test(): R706's question, whether the last sign of a word is easier to guess from the one before it than the
   first from the one after it, asked of as many of Linear B's other words as of its names. R706 had counted its power
   for names only. And the same with some signs of the names misread on purpose: the editors mark about one word or
   number in five of Linear A as hard to read, and these marks are not carried over. And for lists of which only half
   are names, the others Linear B's other words, since nobody knows what the words in the accounts name.
6. second_test(): R690's question, whether a pair of vowels is preferred where two words differ only in the last vowel,
   with its power by the length of the words: most of Linear A's pairs are words of two signs. Linear B's pairs differ
   from chance in two ways, a and o are preferred and u is rare, so the preference for a and o is also tried alone; and
   beside the line of the test stands one made of pairs drawn one by one, as those of Linear B are here.
7. favourite_last_vowel(): how much one vowel stands out in the last place over the other places, in the words of three
   signs or more of Linear A's accounts and in the languages of R748 as Linear B would write them, by the difference of
   the two shares and by their ratio (needs LINA_NORTHEURALEX).

What is not done. No registered result is changed, no status is issued. A new test of the names would need lists that
somebody has cleaned by rules fixed beforehand, without seeing Linear A's beginnings.
Usage: r757_names_and_endings_again.py     (standard library; some ten minutes, most of them for the first part)
"""
from __future__ import annotations

import collections
import csv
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
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
LINEAR_B = ROOT / "data" / "external" / "zolden"
OUT_JSON = ROOT / "reports" / "r757" / "names_and_endings_again.json"
OUT_RESULTS = ROOT / "analysis" / "r757_names_and_endings_again_results.txt"
SEED, SETS, SAMPLES = 757, 4000, 40
SIX = ("ki-ni-di-ja", "ra-ti-jo", "pa-i-ti-ja", "ku-re-we", "pi-ru-te", "u-de-wi-ne")
MISSED = ("te-ja-ro", "u-re-u", "o-ta-ki")                         # names that stand among the first list's other words
FIRST_RULES = {"N1", "N1b", "N2", "N3", "N4", "N5"}
ARCHIVES = {"first": ("KN", "PY"), "second": ("Knossos", "Pylos")}
PLAIN = re.compile(r"([DJKMNPQRSTWZ]?)([AEIOU])")
VOWELS = "AEIOU"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# --------------------------------------------------------------------------------------------- the lists of Linear B
def table(name: str) -> dict:
    with (LINEAR_B / name).open(encoding="utf-8", newline="") as fh:
        return {row["word"]: row for row in csv.DictReader(fh, delimiter="\t")}


def lists() -> dict:
    """{list: (all its words, its names)} in the lists' own spelling."""
    out = {}
    for which, stem in (("first", "lb"), ("second", "lb2")):
        lexicon = table(f"{stem}_lexicon.tsv")
        out[which] = set(lexicon), set(table(f"{stem}_name_slots.tsv")) & set(lexicon)
    out["joined"] = tuple(a | b for a, b in zip(out["first"], out["second"]))
    return out


def value_of(names: set, others: set, r701) -> dict:
    """{beginning: 1 if only names have it, -1 if only other words do, 0 if both do}, as R748 has it."""
    n, o = r701.initials(sorted(names)), r701.initials(sorted(others))
    return {p: (p in n) - (p in o) for p in n | o}


# --------------------------------------------------------------------------------------------------- 1, 2: the names
def names_by_list(r748, r701, sets: int = SETS, only: set | None = None) -> dict:
    initials, models = r748.linear_a(r701, r748.CURRENT)
    model, out = models["F1"], {}
    for which, (lexicon, names) in lists().items():
        ways = [("as_printed", (), ()), ("six_entries_moved", SIX, ())]
        if which == "first":
            ways.append(("six_entries_moved and three missed names added", SIX, MISSED))
        for how, moved, added in ways:
            if only and f"{which}, {how}" not in only:                   # so that the parts can be made side by side
                continue
            if not set(moved) <= names or not set(added) <= lexicon - names:
                raise SystemExit("R757: an entry stands on the other side of this list")
            mine = names - set(moved) | set(added)
            value = value_of(mine, lexicon - mine, r701)
            la = r748.one_set(initials, model, value, r748.N_NULL_LA, random.Random(f"{SEED}/{which}/{how}"))
            got = r748.sets_of(model, len(initials), value, f"r757/{which}/{how}", 1, sets, r748.CAL_PART,
                               r748.N_NULL_CAL)
            out[f"{which}, {how}"] = {
                "names": len(mine), "beginnings": len(initials),
                "before_names_only": sum(value.get(p) == 1 for p in initials),
                "before_other_words_only": sum(value.get(p) == -1 for p in initials),
                "surplus": round(la["surplus"], 3),
                "p": round((1 + sum(x >= la["surplus"] - 1e-12 for x, _ in got)) / (1 + len(got)), 4)}
    return out


def real_names(r748, r701, samples: int = 8, size: int = 150, shared: bool = False) -> dict:
    """R748's test on the names of one archive against the names and other words of the other. The names that both have
    are left out, so that each is new to the list; with `shared` they stay in."""
    signs = lambda words: [tuple(r701.r692.signs_of(t)) for t in sorted(words)]
    out = {}
    for which, stem in (("first", "lb"), ("second", "lb2")):
        at = {t: set(row["sites"].split(",")) for t, row in table(f"{stem}_lexicon.tsv").items()}
        names = lists()[which][1]
        for here, there in itertools.permutations(ARCHIVES[which]):
            value = value_of({t for t in names if there in at[t]},
                             {t for t in at if there in at[t]} - names, r701)
            mine = [t for t in names if here in at[t] and (shared or there not in at[t])]
            got = r748.run_language(f"r757/{which}/{here}", signs(mine), value, size, samples)
            rows = got["samples"]
            out[f"{which} list, {here} against {there}"] = {
                "names": len(mine), "samples": len(rows),
                "mean_surplus": round(sum(x["surplus"] for x in rows) / len(rows), 3),
                "highest_surplus": round(max(x["surplus"] for x in rows), 3),
                "p_below_0.01": sum(x["p"] < 0.01 for x in rows)}
    return out


# ------------------------------------------------------------------------------------------------ 3, 4: whole words
def whole_names(r750, r751, r692, times: float) -> dict:
    entries = {t for rec in r750.with_rule(r692, "CORPUS", CURRENT, r692.load_la_layout) for t in rec["entries"]}
    words = r751.tested(entries)
    everything = set(r751.linear_b())
    slots = collections.defaultdict(set)
    for name in ("lb_name_slots.tsv", "lb2_name_slots.tsv"):
        for t, row in table(name).items():
            slots[t.upper()] |= set(row["slots"].split(","))
    out = {}
    for which, rules in (("all_rules", None), ("the_first_rules", FIRST_RULES)):
        names = {t for t in slots if (rules is None or slots[t] & rules) and t in everything}
        found = sorted(set(words) & names)
        own = r751.dealt(words, sorted(names))
        sizes = collections.Counter(len(t.split("-")) for t in words)
        got = r751.surplus(len(found), {n: sizes[n] for n in r751.LENGTHS}, own, times)
        out[which] = {"found": found, "expected": got["expected"], "p": round(got["p"], 4)}
    return out


def single_readings(r751, r687, times: float) -> dict:
    words, lb = r751.linear_a(r687, CURRENT), r751.linear_b()
    wanted, out = r751.targets(lb)["whole"], {}
    for which, more, less in (("as_registered", [], []), ("with A-TI-KA", ["A-TI-KA"], []),
                              ("without PA-I-TO", [], ["PA-I-TO"]), ("without SU-KI-RI-TA", [], ["SU-KI-RI-TA"])):
        some = sorted({*words, *more} - {*less})
        sizes = collections.Counter(len(t.split("-")) for t in some)
        found = sorted(r751.meetings(some, lb)["whole"])
        got = r751.surplus(len(found), {n: sizes[n] for n in r751.LENGTHS}, r751.dealt(some, wanted), times)
        out[which] = {"words": len(found), "expected": got["expected"], "p": round(got["p"], 4), "label": got["label"]}
    return out


def by_one_length(r748, r751, r687, folder: Path) -> dict:
    """R751's words of three and of four signs apart, each with a factor of its own."""
    with (folder / "languages.csv").open(encoding="utf-8", newline="") as fh:
        family = {row["ID"]: row["Family"] for row in csv.DictReader(fh)}
    lb, words = r751.linear_b(), r751.linear_a(r687, CURRENT)
    wanted, of = r751.targets(lb)["whole"], lambda some, n: [t for t in some if len(t.split("-")) == n]
    met, own, out = collections.defaultdict(dict), collections.defaultdict(dict), {}
    for language, there in r748.language_words(folder).items():
        if language != r748.GREEK:
            some = r751.tested("-".join(w) for w in there)
            for n, x in r751.by_length(r751.dealt(some, wanted)).items():
                met[n][language], own[n][language] = sum(t in lb for t in of(some, n)), x
    for n, mine in r751.by_length(r751.dealt(words, wanted)).items():
        times = r751.over_families(met[n], family) / r751.over_families(own[n], family)
        size, found = len(of(words, n)), sorted(t for t in of(words, n) if t in lb)
        p = sum(r751.binomial(size, times * mine / size)[len(found):])
        out[f"{n} signs"] = {"words": size, "found": found, "factor": round(times, 2),
                             "expected": round(times * mine, 2), "p": float(f"{p:.2g}")}
    return {"languages": len(met[r751.LENGTHS[0]]), **out}


# --------------------------------------------------------------------------------------------- 5, 6: the two tests
def unevenness(words: list) -> float:
    """H(last sign | the one before it) less H(first sign | the one after it), in bits."""
    def given(pairs) -> float:
        both, first, n = collections.Counter(pairs), collections.Counter(a for a, _ in pairs), len(pairs)
        return -sum(k / n * math.log2(k / first[a]) for (a, _), k in both.items())
    return given([(t[-2], t[-1]) for t in words]) - given([(t[1], t[0]) for t in words])


def first_test(words: list, rng: random.Random, deals: int = 99) -> float:
    """How often the unevenness is as low when the signs are dealt anew inside each word."""
    seen, low = unevenness(words), 0
    for _ in range(deals):
        low += unevenness([rng.sample(t, len(t)) for t in words]) <= seen + 1e-12
    return (1 + low) / (1 + deals)


def by_their_length(some: set) -> dict:
    by = collections.defaultdict(list)
    for t in sorted(some):
        if t.count("-"):
            by[min(t.count("-") + 1, 6)].append(t.split("-"))
    return by


def seen_by_the_first_test(some: set, lengths: dict, samples: int, rng: random.Random, misread: float = 0,
                           other_half: set = frozenset()) -> int:
    """In how many samples of these words, as many and as long as Linear A's, the test is at 0.01; `misread` is the
    share of the signs that are replaced by a sign drawn from all signs of the words; with `other_half` only half of
    the words of each length are from `some` and the others from that set."""
    by, more = by_their_length(some), by_their_length(other_half)
    every, seen = [s for ts in by.values() for t in ts for s in t], 0
    for _ in range(samples):                                                             # stops if there are too few
        words = [t for n, k in lengths.items() for t in rng.sample(by[n], k // 2 if more else k)]
        if more:
            words += [t for n, k in lengths.items() for t in rng.sample(more[n], k - k // 2)]
        if misread:
            words = [[rng.choice(every) if rng.random() < misread else s for s in t] for t in words]
        seen += first_test(words, rng) <= 0.01
    return seen


def power_of_the_first_test(entries: list, samples: int = SAMPLES) -> dict:
    lengths = collections.Counter(min(len(t), 6) for t in entries)
    out = {"linear_a": round(first_test(entries, random.Random(f"{SEED}/first"), 999), 3), "words": len(entries)}
    for which in ("first", "second"):
        lexicon, names = lists()[which]
        for kind, some, share in (("names", names, 0), ("other words", lexicon - names, 0),
                                  *((f"names, {q:.0%} of the signs misread", names, q) for q in (0.05, 0.1, 0.2))):
            seen = seen_by_the_first_test(some, lengths, samples, random.Random(f"{SEED}/first/{which}/{kind}"), share)
            out[f"{which} list, {kind}"] = [seen, samples]
        out[f"{which} list, half names and half other words"] = [seen_by_the_first_test(
            names, lengths, samples, random.Random(f"{SEED}/first/{which}/half"), 0, lexicon - names), samples]
    return out


def last_vowel_pairs(words) -> dict:
    """{(what stands before the last vowel): its vowels} where two words or more differ in the last vowel alone."""
    groups = collections.defaultdict(set)
    for t in sorted(words):                              # in one order, or the draws below change from run to run
        *front, last = t.upper().split("-")
        m = PLAIN.fullmatch(last)
        if front and m:
            groups["-".join(front), m.group(1)].add(m.group(2))
    return {k: v for k, v in groups.items() if len(v) > 1}


def second_test(words: dict, r750, sets: int = 3000) -> dict:
    """`words` are Linear A's with whether each stands on a tablet. G compares the pairs of vowels with what comes if
    each group takes as many vowels at random from those that its consonant has."""
    every = list(itertools.combinations(VOWELS, 2))
    count = lambda groups: collections.Counter(p for v in groups for p in itertools.combinations(sorted(v), 2))
    groups, rng = last_vowel_pairs(words), random.Random(f"{SEED}/second")
    has = collections.defaultdict(set)
    for t in words:
        for m in filter(None, map(PLAIN.fullmatch, t.split("-"))):
            has[m.group(1)].add(m.group(2))
    deal = [count(rng.sample(sorted(has[c]), len(v)) for (_, c), v in groups.items()) for _ in range(sets)]
    mean = {p: sum(d[p] for d in deal) / sets for p in every}
    g = lambda c: 2 * sum(c[p] * math.log(c[p] / mean[p]) for p in every if c[p])
    line, found = sorted(map(g, deal))[int(0.99 * sets)], count(groups.values())
    pairs = [(f"{a}-{c}{x}", f"{a}-{c}{y}") for (a, c), v in groups.items()
             for x, y in itertools.combinations(sorted(v), 2)]
    short = sum(p[0].count("-") == 1 for p in pairs)
    out = {"pairs": len(pairs), "of_two_signs": short, "both_on_tablets": sum(words[a] and words[b] for a, b in pairs),
           "p": round((1 + sum(g(d) >= g(found) for d in deal)) / (1 + sets), 2)}
    # by themselves drawn pairs differ more than those that come in groups of vowels: their own line at 1%
    draw = lambda c, n: rng.choices(list(c), list(c.values()), k=n)
    own = sorted(g(collections.Counter(draw(mean, len(pairs)))) for _ in range(sets))[int(0.99 * sets)]
    for name in ("lb", "lb2"):
        there = last_vowel_pairs(r750.linear_b("lexicon", [name]))
        two = count(v for (a, _), v in there.items() if "-" not in a)
        more = count(v for (a, _), v in there.items() if "-" in a)
        share = lambda c: round(100 * c["A", "O"] / sum(c.values()))
        out[f"{name}: a and o in pct of the pairs, two signs and more"] = [share(two), share(more)]
        # a and o as often as there, the other pairs as chance gives them here
        alone = lambda c: {p: c["A", "O"] / sum(c.values()) if p == ("A", "O") else
                           (1 - c["A", "O"] / sum(c.values())) * mean[p] / (sum(mean.values()) - mean["A", "O"])
                           for p in every}
        for how, a, b in (("the whole table", two, more), ("a and o alone", alone(two), alone(more))):
            drawn = [g(collections.Counter(draw(a, short) + draw(b, len(pairs) - short))) for _ in range(sets)]
            out[f"{name}, {how}: seen in pct of cases, by the test's line and by the pairs' own"] = [
                round(100 * sum(x >= y for x in drawn) / sets) for y in (line, own)]
    return out


# ----------------------------------------------------------------------------------------- 7: the favourite last vowel
def stands_out(words: list, ratio: bool = False) -> tuple:
    """(how many points the share of a vowel in the last place lies above its share in the other places, or how many
    times it is that share; the vowel), for the vowel for which this is most; words as lists of plain syllables."""
    last = collections.Counter(t[-1][-1] for t in words)
    rest = collections.Counter(s[-1] for t in words for s in t[:-1])
    n, m = len(words), sum(rest.values())
    by = (lambda v: last[v] / n / max(rest[v] / m, 0.5 / m)) if ratio else (lambda v: 100 * (last[v] / n - rest[v] / m))
    return max((by(v), v) for v in VOWELS)


def favourite_last_vowel(accounts: list, r748, folder: Path, samples: int = 8) -> dict:
    size, mine, times = len(accounts), stands_out(accounts), stands_out(accounts, True)
    points, ratios = {}, {}
    for language, words in r748.language_words(folder).items():
        long = [t for t in words if len(t) >= 3 and all(map(PLAIN.fullmatch, t))]
        if language != r748.GREEK and len(long) >= size:
            rng = random.Random(f"{SEED}/{language}")
            drawn = [rng.sample(long, size) for _ in range(samples)]
            points[language] = sum(stands_out(x)[0] for x in drawn) / samples
            ratios[language] = sum(stands_out(x, True)[0] for x in drawn) / samples
    return {"words": size, "linear_a": [round(mine[0], 1), mine[1]], "languages": len(points),
            "as_much_or_more": sum(x >= mine[0] for x in points.values()),
            "median_of_the_languages": round(sorted(points.values())[len(points) // 2], 1),
            "linear_a_by_the_ratio": [round(times[0], 1), times[1]],
            "as_much_or_more_by_the_ratio": sum(x >= times[0] for x in ratios.values())}


# --------------------------------------------------------------------------------------------------------- the report
def words_of_linear_a(r750) -> dict:
    """{word: whether it stands on a tablet or bar} of the undamaged words of two signs or more."""
    layer = json.loads(CURRENT.read_text(encoding="utf-8"))
    on = r750.whole_words(layer, r750.TABLETS)
    return {t: t in on for t in r750.whole_words(layer)}


def build(sets: int = SETS, samples: int = SAMPLES) -> dict:
    r748 = _load("r748_for_r757", "analysis/r748_other_languages_control.py")
    r701 = r748._load("r701_for_r757", "analysis/r701_formant_transfer_crossfit.py")
    r750 = _load("r750_for_r757", "analysis/r750_short_paper_numbers.py")
    r751 = _load("r751_for_r757", "analysis/r751_words_in_both_scripts.py")
    r687 = _load("r687_for_r757", "analysis/r687_grid_consistency_minimal_pairs.py")
    times = json.loads((ROOT / "reports" / "r751" / "words_in_both_scripts.json").read_text(encoding="utf-8"))[
        "ratio"]["whole"]
    words = words_of_linear_a(r750)
    entries = sorted(r748.linear_a_words(r701, CURRENT)[0])
    plain = [t.split("-") for t, on in words.items() if on and t.count("-") >= 2
             and all(map(PLAIN.fullmatch, t.split("-")))]
    folder = os.environ.get("LINA_NORTHEURALEX")
    if folder:
        last, apart = favourite_last_vowel(plain, r748, Path(folder)), by_one_length(r748, r751, r687, Path(folder))
    else:                                               # the lists of the languages are not in the repository
        last, apart = (json.loads(OUT_JSON.read_text(encoding="utf-8"))[k]
                       for k in ("favourite_last_vowel", "by_one_length"))
    return {"round": "r757", "post_hoc": True, "sets": sets, "names_by_list": names_by_list(r748, r701, sets),
            "real_names": real_names(r748, r701), "real_names_with_the_shared": real_names(r748, r701, shared=True),
            "whole_names": whole_names(r750, r751, r701.r692, times),
            "single_readings": single_readings(r751, r687, times), "by_one_length": apart,
            "first_test": power_of_the_first_test([list(t) for t in entries if len(t) >= 2], samples),
            "second_test": second_test(words, r750), "favourite_last_vowel": last}


def results_lines(d: dict) -> list:
    out = ["R757 -- THE NAMES AND THE ENDINGS ONCE MORE (post hoc)", "",
           f"1. THE LEAN TO THE NAMES, BY THE LIST ({d['sets']} sets each)"]
    for k, x in d["names_by_list"].items():
        out.append(f"   {k}: of {x['beginnings']} beginnings {x['before_names_only']} stand before names only and "
                   f"{x['before_other_words_only']} before other words only; surplus {x['surplus']}, p = {x['p']}")
    out += ["", "2. REAL NAMES IN THE SAME TEST"]
    for title, block in (("names found at the one place only", "real_names"),
                         ("with the names that both places have", "real_names_with_the_shared")):
        out += [f"   {title}:"]
        out += [f"      {k}: {x['names']} names; mean surplus {x['mean_surplus']}, highest {x['highest_surplus']}; p "
                f"below 0.01 in {x['p_below_0.01']} of {x['samples']} samples" for k, x in d[block].items()]
    out += ["", "3. THE WORDS OF THE ACCOUNTS THAT ARE WRITTEN LIKE NAMES"]
    out += [f"   {k}: {', '.join(x['found'])}; {x['expected']} expected, p = {x['p']}"
            for k, x in d["whole_names"].items()]
    out += ["", "4. R751'S COUNT WITH ONE READING CHANGED"]
    out += [f"   {k}: {x['words']} words, {x['expected']} expected, p = {x['p']}, by its rule {x['label']}"
            for k, x in d["single_readings"].items()]
    out += [f"   words of {k} alone: {len(x['found'])} of {x['words']}, {x['expected']} expected with a factor of "
            f"{x['factor']}, p = {x['p']} ({', '.join(x['found'])})"
            for k, x in d["by_one_length"].items() if isinstance(x, dict)]
    f, s, v = d["first_test"], d["second_test"], d["favourite_last_vowel"]
    out += ["", "5. THE FIRST TEST OF THE ENDINGS", f"   Linear A, {f['words']} words: p = {f['linear_a']}"]
    out += [f"   {k}, as many and as long: seen in {a} of {n} samples" for k, x in f.items()
            if isinstance(x, list) for a, n in [x]]
    out += ["", "6. THE SECOND TEST OF THE ENDINGS",
            f"   {s['pairs']} pairs, {s['of_two_signs']} of them of two signs, {s['both_on_tablets']} with both words "
            f"on tablets; p = {s['p']}"]
    out += [f"   {k}: {x}" for k, x in s.items() if k.startswith("lb")]
    out += ["", "7. THE FAVOURITE LAST VOWEL",
            f"   {v['words']} words of three signs or more on tablets: {v['linear_a'][1]}, {v['linear_a'][0]} points "
            f"above its share in the other places; as much or more in {v['as_much_or_more']} of {v['languages']} other "
            f"languages, whose median is {v['median_of_the_languages']}",
            f"   by the ratio: {v['linear_a_by_the_ratio'][1]}, {v['linear_a_by_the_ratio'][0]} times its share in the "
            f"other places; as much or more in {v['as_much_or_more_by_the_ratio']} of {v['languages']}"]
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
