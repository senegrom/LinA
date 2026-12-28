"""
R770, AFTER THE RUN -- WHAT DOES THE VALUE OF +0.38 HANG ON? (post hoc)
=======================================================================

The registered count (r770_beginnings_and_ends.py, docs/R770_BEGINNINGS_AND_ENDS_REGISTRATION.md) found that Linear A's
words begin more alike than they end, by E = +0.38 bits, between its lines of -0.50 and +0.50: OPEN. Two reviewers
counted it again and got the same. This script makes the numbers of their reviews that the documents use, once more and
with code of its own. All of them were asked for after the outcome was known. The registered files are read and not
changed, and nothing here changes the label.

1. two_ends(): E is a difference. How varied are the first signs, how varied the last, in Linear A and in the names of
   persons in Linear B? In bits, and as so many signs as would give the same variety if all were equally common. How
   many of the words begin with the commonest first sign? And of the words that begin with a consonant, how many have
   one of the five commonest first signs?
2. one_sign_less(): E without the words that begin with A; and the largest change that any other first or last sign
   makes if the words with it are left out.
3. two_places(): Haghia Triada has +0.05, the words found only elsewhere +0.73. How often do two parts of these sizes
   differ as much if the words are dealt anew? How often if the words that begin with a plain vowel are dealt among
   themselves, so that each part keeps its share of them (known before: rare at Haghia Triada, common elsewhere)?
4. without_the_cup(): two of the seven pairs with a sign at the front need the word SA-SA-RA-ME. It stands in the corpus
   for the painted cup KH Zc 106, but in no edition at hand (section 39 of docs/REEVALUATION_2026_09.md).
5. small_faults(): what the reading rules did against their own words, or without saying so: a sign for a vessel at the
   beginning of three words (HT 31, *815), *21F read as QI, and TO-PA3-DI (PK Zb 26), which the corpus writes with a
   plain 3, not read. None of the three touches the label.
6. what_fits(): of the registered known cases, which lists from suffixing languages have a value as high as Linear A's,
   and which from languages with little inflection? How many lists of 100 have one within 0.10 of it, if every language
   has the same weight and if every family has?
7. known_lists(): in how many of 100 known lists are the first signs as little varied as in Linear A, in how many the
   last signs as varied, in how many do the five commonest first signs with a consonant take as few words, and in how
   many does A begin as many? And where does Linear A stand if every list loses the words with its commonest first
   sign? Made with --local, since the lists are not in the repository, and kept in
   reports/r770/two_ends_of_known_lists.json.
8. cut_short(): a shorter list has less variety. What have Linear A's words if as few are taken as the shorter ones of
   the seven ancient lists of names have?
9. a_alone(): the reading rules take the signs for ai, au and ha as A. How many words begin with the sign A itself, in
   Linear A and in the names of persons in Linear B? (For the known lists see 7.)
10. a_pair_of_davis(): B. Davis (2025, 47) names a pair that our corpus has not, KI-DA-RO and A-KI-DA-RO: on KH Wa 1001
   and 1002 it follows the last volume of the edition, which has two pairs of joined signs. And the pairs with it?
The points 9 and 10, and in 6 the lists from languages with little inflection and the words in Hattic, were asked for by
a reader of the documents.

Usage: r770_after_the_run.py            some seconds
       r770_after_the_run.py --local    some minutes; needs LINA_R770_LISTS, as R770's known cases do
"""
from __future__ import annotations

import collections
import importlib.util
import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r770"
KNOWN, OUT_JSON = FOLDER / "two_ends_of_known_lists.json", FOLDER / "after_the_run.json"
OUT_RESULTS = ROOT / "analysis" / "r770_after_the_run_results.txt"
SEED, DEALS = 77001, 20000
CUP, NOT_READ, VESSEL = ("sa", "sa", "ra", "me"), ("to", "pa", "di"), "*815"
OF_DAVIS = ("a", "ki", "da", "ro")


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


P = _load("r770_for_after_the_run", "analysis/r770_beginnings_and_ends.py")


# ------------------------------------------------------------------------------------------------------- the two ends
def signs(words, place: int) -> collections.Counter:
    return collections.Counter(w[place] for w in words)


def five_commonest(words) -> float:
    """Of 100 words that begin with a consonant, how many begin with one of the five signs commonest there"""
    first = signs([w for w in words if not P.with_a_vowel(w)], 0)
    return 100 * sum(sorted(first.values())[-5:]) / sum(first.values())


def in_a(words) -> float:
    """Of 100 words, how many begin with A"""
    return 100 * signs(words, 0)["a"] / len(words)


def two_ends(words) -> dict:
    """The variety of the first and of the last signs, and the shares of the commonest first signs"""
    first, last = signs(words, 0), signs(words, -1)
    a, b, (sign, n) = P.variety(first), P.variety(last), min(first.items(), key=lambda x: (-x[1], x[0]))
    return {"words": len(words), "first": round(a, 3), "last": round(b, 3), "first_as_so_many": round(2 ** a, 1),
            "last_as_so_many": round(2 ** b, 1), "commonest_first": sign.upper(),
            "of_100_words": round(100 * n / len(words), 1), "five_with_a_consonant": round(five_commonest(words), 1)}


def e_of(words) -> float:
    """E with six decimals, so that it is printed as in the registered report"""
    return round(P.edges(words), 6)


def without_the_commonest(words) -> float:
    """E without the words that begin with the commonest first sign"""
    first = signs(words, 0)
    sign = min(first, key=lambda s: (-first[s], s))
    return P.edges([w for w in words if w[0] != sign])


def one_sign_less(words) -> dict:
    """E without the words in A, and the largest change that another first or last sign makes"""
    whole = P.edges(words)
    moves = {(which, s): P.edges([w for w in words if w[place] != s]) - whole
             for which, place in (("first", 0), ("last", -1)) for s in signs(words, place)}
    others = {k: v for k, v in moves.items() if k != ("first", "a")}
    (which, sign), change = max(others.items(), key=lambda x: (abs(x[1]), x[0]))
    return {"without_A": round(whole + moves["first", "a"], 6), "words_in_A": signs(words, 0)["a"],
            "signs_tried": len(moves), "next": f"{sign.upper()} as {which} sign", "changes_by": round(change, 3)}


# --------------------------------------------------------------------------------------------------------- two places
def two_places(mine: dict, words: list, rng: random.Random, deals: int = DEALS) -> dict:
    """p: how often two parts of the same sizes differ as much or more if the words are dealt anew. (The variety of k1,
    k2 ... signs is log n less the mean of the logs of k, so E of a part is a difference of two sums of k log k.)"""
    here = {i for i, w in enumerate(words) if P.R761.HT in mine[w]}
    of_k = [0.0, *(k * math.log2(k) for k in range(1, len(words) + 1))]
    ends = [([w[place] for w in words], signs(words, place)) for place in (0, -1)]

    def apart(some: list) -> float:
        inside, outside = [], []
        for at, whole in ends:
            n = collections.Counter([at[i] for i in some])
            inside.append(sum([of_k[k] for k in n.values()]))
            outside.append(sum([of_k[k - n.get(s, 0)] for s, k in whole.items()]))
        return ((outside[0] - outside[1]) / (len(words) - len(some)) - (inside[0] - inside[1]) / len(some))

    def chance(groups: list) -> float:
        seen, hits = abs(apart(sorted(here))), 0
        sizes = [(group, len(here.intersection(group))) for group in groups]
        for _ in range(deals):
            hits += abs(apart([i for group, k in sizes for i in rng.sample(group, k)])) >= seen - 1e-9
        return round((hits + 1) / (deals + 1), 4)

    out, vowel = {}, [P.with_a_vowel(w) for w in words]
    for name, side in (("Haghia Triada", True), ("found only elsewhere", False)):
        some = [w for i, w in enumerate(words) if (i in here) == side]
        out[name] = {"words": len(some), "E": e_of(some), "with_a_plain_vowel": sum(map(P.with_a_vowel, some)),
                     "without_them": round(P.without_vowels(some), 6)}
    return {**out, "p": chance([range(len(words))]), "p_with_the_shares_of_vowels_kept": chance(
        [[i for i, v in enumerate(vowel) if v == kind] for kind in (True, False)])}


# ------------------------------------------------------------------------------------------- a word without an edition
def in_words(rates: dict) -> dict:
    """{side: [the lowest, the highest]} over the four kinds of lists"""
    return {side: [min(x), max(x)] for side in (P.WITH, P.WITHOUT)
            for x in [[round(of[side], 1) for of in rates.values()]]}


def without_the_cup(mine: dict, known: dict) -> dict:
    some = [w for w in mine if w != CUP]
    front, end = map(len, P.pairs(some))
    return {"stood_in_the_corpus": CUP in mine, "front": front, "end": end,
            "E": e_of([w for w in some if P.counts(w)]),
            "near_these_numbers_of_100": in_words(P.near(front, end, known))}


def a_pair_of_davis(mine: dict) -> dict:
    """The pairs, front and end, if A-KI-DA-RO is a word beside KI-DA-RO"""
    count = lambda words: list(map(len, P.pairs(words)))
    return {"KI-DA-RO_is_there": OF_DAVIS[1:] in mine, "A-KI-DA-RO_is_there": OF_DAVIS in mine, "with_it": count(
        [*mine, OF_DAVIS]), "with_it_and_without_the_cup": count([*(w for w in mine if w != CUP), OF_DAVIS])}


def a_alone(raw, words: list) -> float:
    """Of 100 of the words that count, how many begin with the sign A itself; `raw`: the words as they are written"""
    itself = {P.plain(w) for w in raw if w.split("-")[0] == "a"}
    return round(100 * len(itself & set(words)) / len(words), 1)


def small_faults(mine: dict, words: list) -> dict:
    long = [w for w in mine if len(w) > 2]
    plain = [w for w in long if VESSEL not in w]
    by_21f = [w for w in words if "qi" in (w[0], w[-1])]
    return {"words_with_a_sign_for_a_vessel": len(long) - len(plain), "E_of_every_sign_without_them": e_of(plain),
            "words_that_hang_on_21F": len(by_21f), "E_without_them": e_of([w for w in words if w not in by_21f]),
            "TO-PA3-DI_was_read": NOT_READ in mine, "E_with_it": e_of([*words, NOT_READ])}


# ------------------------------------------------------------------------------------------ the registered known cases
def what_fits(e: float, known: dict) -> dict:
    """`as_high`: the suffixing lists with a value as high as Linear A's or higher, and in how many of 100 draws;
    `little_inflection`: the same for every list from such languages; `within_0.10`: of 100 lists, how many have a value
    so near to it; `hattic`: the few words in the one ancient language with prefixes at hand"""
    t, sides = round(1000 * e), (P.WITH, P.WITHOUT)
    high, close = (lambda v, f, b: v >= t), (lambda v, f, b: abs(v - t) <= 100)
    rows = {kind: {side: P.lists_of(known, kind, side) for side in sides} for kind in P.FOUR}
    return {"as_high": {kind: dict(sorted(((r["list"], round(P.of_draws(r, high))) for r in rows[kind][P.WITHOUT]
                                           if P.of_draws(r, high)), key=lambda x: (-x[1], x[0]))) for kind in P.FOUR},
            "within_0.10": {name: {kind: {side: round(P.of_rows(some, lambda r: P.of_draws(r, close), families), 1)
                                          for side, some in rows[kind].items()} for kind in P.FOUR}
                            for name, families in (("every language once", False), ("every family once", True))},
            "little_inflection": {kind: {r["list"]: round(P.of_draws(r, high)) for r in P.lists_of(
                known, kind, P.LITTLE)} for kind in P.FOUR if kind != "persons"},
            "ancient_lists_whole": {name: r["whole"]["E"] for name, r in P.ancient(known).items()},
            "hattic": next({"words": r["whole"]["words"], "E": r["whole"]["E"]} for r in known["ancient"]
                           if r["list"] == "Hattic words")}


# ------------------------------------------------------------------------------------------------------ the known lists
def drawn(lists: dict, draws: int) -> list:
    """[(kind, class, list, [the draws])] of the four kinds, each language once"""
    out = []
    for kind in ("persons", "places"):
        for name, x in lists[kind].items():
            words = P.as_signs(x["words"])
            if P.enough(words) and not (kind == "persons" and name in P.DOUBLES):
                rng = random.Random(f"{SEED} {kind} {name}")
                out.append((kind, x["class"], name, [P.by_lot(words, rng) for _ in range(draws)]))
    for name, x in lists["mixtures"].items():
        persons = P.as_signs(lists["persons"][x["persons"]]["words"]) if x["persons"] else []
        places, text = P.as_signs(lists["places"].get(name, {"words": []})["words"]), P.as_signs(x["text"])
        rng = random.Random(f"{SEED} mixed {name}")
        some = [P.mixture(persons if P.enough(persons) else [], places, text, rng) for _ in range(draws // 2)]
        out.append(("mixed", x["class"], name, some))
        out.append(("misread", x["class"], name, [P.misread(words, rng) for words in some]))
    return out


def known_lists(own: dict, lists: dict, draws: int = 100) -> dict:
    """`own`: Linear A's varieties, its E without the words in A, what its five commonest first signs take, and A"""
    rows = collections.defaultdict(lambda: collections.defaultdict(list))
    for kind, side, _, found in drawn(lists, draws):
        some = [[w for w in words if P.counts(w)] for words in found]
        ends = [(P.variety(signs(w, 0)), P.variety(signs(w, -1)), without_the_commonest(w), five_commonest(w), in_a(w))
                for w in some]
        of = lambda hit: 100 * sum(map(hit, ends)) / len(ends)
        rows[kind][side].append({
            "first": statistics.mean(e[0] for e in ends), "last": statistics.mean(e[1] for e in ends),
            "words in A": statistics.mean(e[4] for e in ends), "A begins as many": of(lambda e: e[4] >= own["in_a"]),
            "first signs as little varied": of(lambda e: e[0] <= own["first"]),
            "last signs as varied": of(lambda e: e[1] >= own["last"]),
            "five first signs take as few": of(lambda e: e[3] <= own["five"]),
            "E as high without the commonest first sign": of(lambda e: e[2] >= own["without"]),
            "E as low without the commonest first sign": of(lambda e: e[2] <= own["without"])})
    out = {"own": own, "draws": draws, "kinds": {kind: {side: {"lists": len(some), **{
        key: round(statistics.mean(r[key] for r in some), 2 if key in ("first", "last") else 1) for key in some[0]}}
        for side, some in sides.items()} for kind, sides in rows.items()}, "ancient": {}}
    for name, x in lists["ancient"].items():
        words = [w for w in dict.fromkeys(P.as_signs(x["words"])) if P.counts(w)]
        if x["class"] == "ancient" and x["kind"] == "names" and P.enough(P.as_signs(x["words"])):
            out["ancient"][name] = {"words": len(words), "first": round(P.variety(signs(words, 0)), 2),
                                    "last": round(P.variety(signs(words, -1)), 2), "words in A": round(in_a(words), 1)}
    if "Fiji" in lists["places"]:
        words = [w for w in dict.fromkeys(P.as_signs(lists["places"]["Fiji"]["words"])) if P.counts(w)]
        out["places of Fiji in na-"] = round(100 * signs(words, 0)["na"] / len(words), 1)
    return out


def cut_short(words: list, ancient: dict, rng: random.Random, draws: int = 400) -> dict:
    """{ancient list: the mean variety of the first and of the last signs in as many of Linear A's words}"""
    out = {}
    for name, x in ancient.items():
        if x["words"] < len(words):
            some = [rng.sample(words, x["words"]) for _ in range(draws)]
            mean = lambda place: round(statistics.mean(P.variety(signs(w, place)) for w in some), 2)
            out[name] = {"words": x["words"], "first": mean(0), "last": mean(-1)}
    return out


# --------------------------------------------------------------------------------------------------------- the report
def corpus_words() -> tuple:
    """({word: its sites}, the words of the test)"""
    mine = P.whole_words(json.loads(P.CORPUS.read_text(encoding="utf-8")))
    return mine, [w for w in mine if P.counts(w)]


def as_written() -> list:
    """The same words with their special signs"""
    corpus = json.loads(P.CORPUS.read_text(encoding="utf-8"))
    return list(P.R761.account_words({k: {**r, "support": P.R761.TABLETS[0]} for k, r in corpus.items()}, None))


def of_linear_b(site: str) -> list:
    return [w for w in dict.fromkeys(P.as_signs(P.names_of_linear_b(site), True)) if P.counts(w)]


def build(deals: int = DEALS) -> dict:
    mine, words = corpus_words()
    known, lists = (json.loads(path.read_text(encoding="utf-8")) for path in (P.KNOWN_JSON, KNOWN))
    return {"round": "r770", "post_hoc": True, "E": e_of(words), "words": len(words),
            "two_ends": {"Linear A": two_ends(words), **{
                f"Linear B, names of persons, {site}": two_ends(of_linear_b(site)) for site in P.SITES}},
            "with_the_sign_A_itself": {"Linear A": a_alone(as_written(), words), **{
                f"Linear B, names of persons, {site}": a_alone(P.names_of_linear_b(site), of_linear_b(site))
                for site in P.SITES}},
            "one_sign_less": one_sign_less(words),
            "two_places": two_places(mine, words, random.Random(SEED), deals),
            "without_the_cup": without_the_cup(mine, known), "a_pair_of_davis": a_pair_of_davis(mine),
            "small_faults": small_faults(mine, words),
            "what_fits": what_fits(P.edges(words), known),
            "as_short_as_the_ancient_lists": cut_short(words, lists["ancient"], random.Random(SEED))}


def results_lines(d: dict, known: dict) -> list:
    b, cup, small = P.shown, d["without_the_cup"], d["small_faults"]
    out = ["R770, AFTER THE RUN -- WHAT DOES THE VALUE OF +0.38 HANG ON? (post hoc)", "",
           f"E {b(d['E'])} in {d['words']} words, as registered", "",
           "THE TWO ENDS: variety in bits (as so many equally common signs)"]
    for name, x in d["two_ends"].items():
        out.append(f"   {name}, {x['words']} words: first signs {x['first']:.2f} ({x['first_as_so_many']:.0f}), last "
                   f"{x['last']:.2f} ({x['last_as_so_many']:.0f}); {x['commonest_first']} begins {x['of_100_words']} "
                   f"of 100 words; of 100 with a consonant the five commonest begin {x['five_with_a_consonant']}")
    out += ["   with the sign A itself, without the signs for ai, au and ha: " + ", ".join(
        f"{name} {x}" for name, x in d["with_the_sign_A_itself"].items())]
    x = d["one_sign_less"]
    out += ["", f"WITHOUT THE {x['words_in_A']} WORDS THAT BEGIN WITH A: E {b(x['without_A'])}. Of the other "
                f"{x['signs_tried'] - 1} first and last signs {x['next']} moves it most, by {b(x['changes_by'])}.", "",
            "TWO PLACES"]
    x = d["two_places"]
    for name in ("Haghia Triada", "found only elsewhere"):
        y = x[name]
        out.append(f"   {name}: E {b(y['E'])} ({y['words']} words); {y['with_a_plain_vowel']} begin with a plain "
                   f"vowel, without them {b(y['without_them'])}")
    near = "; ".join(f"{side} {lo:g} to {hi:g}" for side, (lo, hi) in cup["near_these_numbers_of_100"].items())
    out += [f"   as far apart by chance: p {x['p']:.4f}; if each part keeps its share of words with a plain vowel at "
            f"the beginning: p {x['p_with_the_shares_of_vowels_kept']:.2f}", "",
            f"WITHOUT SA-SA-RA-ME (KH Zc 106): {cup['front']} pairs with the sign at the front, {cup['end']} at the "
            f"end; E {b(cup['E'])}", f"   of 100 modern lists so many have about these two numbers: {near}",
            "   with A-KI-DA-RO (Davis) beside KI-DA-RO as well: " + " and ".join(map(str, d["a_pair_of_davis"][
                "with_it_and_without_the_cup"])), "",
            "SMALL FAULTS OF THE READING RULES",
            f"   {small['words_with_a_sign_for_a_vessel']} words with a sign for a vessel (*815, HT 31): every sign, "
            f"without them E {b(small['E_of_every_sign_without_them'])}",
            f"   {small['words_that_hang_on_21F']} words begin or end with *21F, read as QI: without them E "
            f"{b(small['E_without_them'])}",
            f"   TO-PA3-DI (PK Zb 26) not read: with it E {b(small['E_with_it'])}", "",
            "WHAT HAS SUCH A VALUE (registered known cases)",
            "   suffixing lists as high in some draws of 100: " + "; ".join(
                f"{P.KINDS[kind]}: " + (", ".join(f"{name} {n}" for name, n in some.items()) or "none")
                for kind, some in d["what_fits"]["as_high"].items()),
            "   lists from languages with little inflection: " + "; ".join(
                f"{P.KINDS[kind]}: " + ", ".join(f"{name} {n}" for name, n in some.items())
                for kind, some in d["what_fits"]["little_inflection"].items()),
            *(f"   within 0.10 of it, of 100 lists, {name} (with prefixes : suffixing): " + ", ".join(
                f"{P.KINDS[kind]} {x[P.WITH]:.0f} : {x[P.WITHOUT]:.0f}" for kind, x in of.items())
              for name, of in d["what_fits"]["within_0.10"].items()),
            "   the ancient lists of names, whole: " + ", ".join(
                f"{name} {b(e)}" for name, e in d["what_fits"]["ancient_lists_whole"].items()),
            f"   {d['what_fits']['hattic']['words']} words in Hattic: {b(d['what_fits']['hattic']['E'])}", "",
            "THE KNOWN LISTS, of 100 as long as Linear A's (suffixing; with prefixes; little affixation)"]
    for kind, sides in known["kinds"].items():
        out.append(f"   {P.KINDS[kind]}")
        for key in ("words in A", "A begins as many", "first signs as little varied", "last signs as varied",
                    "five first signs take as few", "E as high without the commonest first sign",
                    "E as low without the commonest first sign"):
            out.append(f"      {key}: " + "; ".join(
                f"{sides[side][key]:g}" for side in (P.WITHOUT, P.WITH, P.LITTLE) if side in sides))
    both = lambda of: ", ".join(f"{name} {x['first']:.2f} and {x['last']:.2f} ({x['words']})"
                                for name, x in of.items())
    return out + ["   of 100 ancient names, how many begin with A: " + ", ".join(
        f"{name} {x['words in A']}" for name, x in known["ancient"].items()),
                  f"   of 100 places in Fiji {known['places of Fiji in na-']} begin with na-",
                  "   ancient names, whole lists, variety of the first and of the last signs (words): "
                  + both(known["ancient"]),
                  "   as many of Linear A's words as the shorter ones have: " + both(
                      d["as_short_as_the_ancient_lists"])]


def write(path: Path, x) -> None:
    text = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, indent=1) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def main(args: list) -> None:
    if args == ["--local"]:
        words = corpus_words()[1]
        x = two_ends(words)
        own = {"first": x["first"], "last": x["last"], "without": one_sign_less(words)["without_A"],
               "five": x["five_with_a_consonant"], "in_a": x["of_100_words"]}
        write(KNOWN, known_lists(own, P.the_lists()))
    d = build()
    text = "\n".join(results_lines(d, json.loads(KNOWN.read_text(encoding="utf-8")))) + "\n"
    write(OUT_JSON, d)
    write(OUT_RESULTS, text)
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
