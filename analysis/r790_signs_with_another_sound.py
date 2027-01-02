"""
R790 -- HOW MANY SIGNS CAN HAVE ANOTHER SOUND THAN IN LINEAR B? (post hoc, on known languages)
==============================================================================================

R775 found that signs which share a consonant in Linear B behave alike in Linear A's words, and that those which share a
vowel do so weakly: its two sums of z are 6.88 and 4.90. How many of the signs can then have another sound than in
Linear B? In known languages the sounds are right; if some signs are given wrong ones, both numbers fall.

THE COUNT. R775's hundred known languages, six lists each, as long as Linear A's. A share of the signs, by lot, exchange
their sounds two by two, each with a sign about as frequent that has another consonant and another vowel (R775's
exchanged()), and R775's test counts again. Asked is: how many of 100 lists show the consonants at least as clearly as
Linear A? How many the vowels as weakly? And how well does a share of wrong signs foretell both numbers at once, held
against no wrong sign: how densely do the lists lie around Linear A's pair of numbers (a bell of the width WIDTH)?

BESIDE IT. The rarest signs exchanged first, since they weigh little. Right consonants with two kinds of vowels (a, e, o
and i, u) and nothing more, the other reason why vowels could look weak. And all of it on R781's lists like Linear A,
from 27 languages: with about its frequencies of signs, and as few plain vowels inside words.

WHAT IT CANNOT SEE. The count knows groups, not sounds: if two whole series exchange their consonants, both numbers stay
what they were (a test holds the program to that). And it supposes that Linear A's language has habits like known ones.

An independent check counted the same with a program and an exchange of its own; docs/REEVALUATION_2026_09.md, section
79, gives its numbers beside these.

Usage: r790_signs_with_another_sound.py                         from reports/r790/known_cases.json (some seconds)
       r790_signs_with_another_sound.py --known-case [seconds]  counts the known lists, language by language; the next
                                                                call goes on, or begins anew; a quarter of an hour in
                                                                all (LINA_R770_LISTS: reports/r775/README.md)
"""
from __future__ import annotations

import importlib.util
import itertools
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FOLDER, OUT_RESULTS = ROOT / "reports" / "r790", ROOT / "analysis" / "r790_signs_with_another_sound_results.txt"
OUT_JSON, KNOWN_JSON = FOLDER / "signs_with_another_sound.json", FOLDER / "known_cases.json"
SEED, SHARES, AGAIN = 790, (0.0, 0.1, 0.2, 0.3, 0.4, 0.5), 4000
WIDTH, OTHER_WIDTHS = 0.8, (0.6, 1.1)
BY_LOT, RAREST, TWO_KINDS = "signs by lot", "the rarest signs first", "two kinds of vowels"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R781 = _load("r781_for_r790", "analysis/r781_e_and_i_o_and_u.py")
R775 = R781.m                                                                          # R775's program, as R781 has it
LISTS = {R775.AS_THEY_ARE: 6, R775.SECOND: 6, R775.LIKE_A: 10}                # of each language of the kind


# ------------------------------------------------------------------------------------------------ the sounds made wrong
def rarest(signs, share: float, rng: np.random.Generator):
    """The rarest signs exchange their sounds among them as R775's exchanged() does it, the others keep theirs"""
    n = len(signs.names)
    some = np.lexsort((rng.random(n), signs.often))[:min(2 * round(share * n / 2), n - n % 2)]
    new = R775.exchanged(R775.Signs([signs.names[i] for i in some], signs.consonant[some], signs.vowel[some], None,
                                    signs.place[some], None), 1.0, rng)
    consonant, vowel = signs.consonant.copy(), signs.vowel.copy()
    consonant[some], vowel[some] = new.consonant, new.vowel
    return replace(signs, consonant=consonant, vowel=vowel)


def two_kinds(signs, rng: np.random.Generator):
    """The vowels are right as to their kind alone: inside a, e, o and inside i, u they are dealt anew in each series"""
    kinds = 2 * signs.consonant + np.isin(signs.vowel, [R775.VOWELS.index(v) for v in "iu"])
    return replace(signs, vowel=R775.deal(signs.vowel, kinds, 1, rng)[0])


def both(signs, rng: np.random.Generator, questions=("consonants", "vowels")) -> list:
    """R775's sums of z of a list, for the consonants and for the vowels"""
    return [round(R775.test(signs, q, R775.KNOWN_DEALS, rng)["sum"], 2) for q in questions]


def wrong(right, now) -> list:
    """Of 100 signs, and of 100 places of theirs, how many have another consonant"""
    other = right.consonant != now.consonant
    return [round(100 * float(x), 1) for x in (other.mean(), right.often[other].sum() / right.often.sum())]


def one_language(make, rng: np.random.Generator, lists: int) -> dict:
    """{way: for each share of wrong signs the two sums of every list (of the rarest signs the consonants' alone)};
    "wrong": what wrong() says for each share, on average"""
    out = {BY_LOT: [[] for _ in SHARES], RAREST: [[] for _ in SHARES], TWO_KINDS: []}
    shares = {way: np.zeros((len(SHARES), 2)) for way in (BY_LOT, RAREST)}
    for _ in range(lists):
        signs = R775.tally(make())
        for i, share in enumerate(SHARES):
            for way, change in ((BY_LOT, R775.exchanged), (RAREST, rarest)):
                now = change(signs, share, rng) if share else signs
                shares[way][i] += np.array(wrong(signs, now)) / lists
                out[way][i].append(both(now, rng, ("consonants", "vowels")[:2 if way == BY_LOT else 1]) if share or (
                    way == BY_LOT) else out[BY_LOT][0][-1][:1])
        out[TWO_KINDS].append([out[BY_LOT][0][-1][0], *both(two_kinds(signs, rng), rng, ("vowels",))])
    return out | {"wrong": {way: x.round(1).tolist() for way, x in shares.items()}}


def like_linear_a(only: set):
    """As R775's alone(): (kind, language, a function that draws a list, random numbers, how many lists) for the
    languages that are asked for"""
    for which, some in ((1, R775.LIKE), (2, R781.LIKE_SECOND)):
        for language in some:
            if (R775.LIKE_A, language) in only:
                rng = np.random.default_rng([SEED, *language.encode()])
                yield (R775.LIKE_A, language, R781.LikeLinearA(R775.lists(which)[language][0], rng), rng,
                       LISTS[R775.LIKE_A])


def known_case(seconds: float) -> None:
    R775.local("LINA_R770_LISTS", "persons.json")                                     # says so if the lists are missing
    begin, name = time.time(), lambda kind, language: f"{language}, {kind}"
    jobs = [(kind, x) for kind, some in ((R775.AS_THEY_ARE, R775.lists(1)), (R775.SECOND, R775.lists(2)), (
        R775.LIKE_A, (*R775.LIKE, *R781.LIKE_SECOND))) for x in some]
    done = json.loads(KNOWN_JSON.read_text(encoding="utf-8")) if KNOWN_JSON.is_file() else {}
    done = {} if len(done) == len(jobs) else done
    left = {job for job in jobs if name(*job) not in done}
    plain = {kind: LISTS[kind] for kind in (R775.AS_THEY_ARE, R775.SECOND)}
    for kind, language, make, rng, lists in itertools.chain(R775.alone("r790", plain, left), like_linear_a(left)):
        if time.time() - begin > seconds:
            break
        done[name(kind, language)] = one_language(make, rng, lists)
    FOLDER.mkdir(parents=True, exist_ok=True)
    KNOWN_JSON.write_bytes(R775.as_json({name(*job): done[name(*job)] for job in jobs if name(*job) in done}).encode())
    print(f"{len(done)} of {len(jobs)} languages, {time.time() - begin:.0f} s")


# ----------------------------------------------------------------------------------------------------- what comes of it
def near(x: np.ndarray, at: tuple, width: float) -> np.ndarray:
    """How near each list (a row of one number or two) lies to Linear A's numbers"""
    return np.exp(-0.5 * (((x - np.array(at)[:x.shape[1]]) / width) ** 2).sum(1))


def crossing(shares, rates, line: float = 5.0) -> float:
    """The share of wrong signs with which `line` of 100 lists are still as clear: straight between the logarithms; the
    last share if they never become so few"""
    y = np.log(np.maximum(rates, 0.05))
    i = next((i for i in range(1, len(y)) if y[i] < np.log(line) <= y[i - 1]), 0)
    if not i:
        return float(shares[-1] if y[0] >= np.log(line) else shares[0])
    return float(shares[i - 1] + (shares[i] - shares[i - 1]) * (y[i - 1] - np.log(line)) / (y[i - 1] - y[i]))


def bet(shares, density) -> list:
    """If every share of wrong signs from none to a half were as likely beforehand: [half of the cases lie below, 95 of
    100 lie below, of 100 cases above a fifth, above a third], of 100 signs"""
    grid = np.linspace(0, shares[-1], 1001)
    weight = np.interp(grid, shares, density)
    weight = weight / weight.sum()
    below = lambda q: float(grid[np.searchsorted(np.cumsum(weight), q)])
    return [below(0.5), below(0.95), *(100 * float(weight[grid > x].sum()) for x in (20, 100 / 3))]


def measured(known: dict, kinds: tuple, at: tuple, rng: np.random.Generator) -> dict:
    """All that the texts say, every language with the same weight; 95%: the languages drawn again"""
    some = [v for k, v in known.items() if k.rsplit(", ", 1)[1] in kinds]
    again = rng.integers(len(some), size=(AGAIN, len(some)))
    lists = lambda way, i=None: [np.array(v[way] if i is None else v[way][i], float) for v in some]
    each = lambda hit, way, i=None: np.array([hit(x).mean() for x in lists(way, i)])
    limits = lambda x: np.round([x[0], *np.quantile(x[1:], (0.025, 0.975))], 1).tolist()
    with_95 = lambda x: limits(np.array([x.mean(), *x[again].mean(1)]))
    clear, weak = lambda x: 100.0 * (x[:, 0] >= at[0]), lambda x: 100.0 * (x[:, 1] <= at[1])
    out = {"languages": len(some), "lists": sum(len(x) for x in lists(BY_LOT, 0))}
    for way in (BY_LOT, RAREST):
        share = np.mean([v["wrong"][way] for v in some], 0)
        rate = np.stack([each(clear, way, i) for i in range(len(SHARES))], 1)                     # language by share
        drawn = [rate.mean(0), *rate[again].mean(1)]
        out[way] = {"wrong, of 100 signs and of 100 places": share.round(1).tolist(),
                    "consonants as clear as in Linear A": [with_95(x) for x in rate.T],
                    "five of 100 as clear, signs wrong": limits(np.array([crossing(share[:, 0], x) for x in drawn])),
                    "five of 100 as clear, places wrong": limits(np.array([crossing(share[:, 1], x) for x in drawn]))}
    share = np.mean([v["wrong"][BY_LOT] for v in some], 0)[:, 0]
    dense = lambda width, what=slice(None): np.stack([each(
        lambda x: near(x[:, what], np.array(at)[what], width), BY_LOT, i) for i in range(len(SHARES))], 1)
    fit = lambda x: (x.mean(0) / x[:, 0].mean()).round(1).tolist()
    against = lambda y, none: limits(np.array([y.mean() / none.mean(), *(y[again].mean(1) / none[again].mean(1))]))
    x = dense(WIDTH)
    bets = np.array([bet(share, x.mean(0)), *(bet(share, y) for y in x[again[:1000]].mean(1))])
    out |= {"vowels as weak as in Linear A": [with_95(each(weak, BY_LOT, i)) for i in range(len(SHARES))],
            "both numbers foretold, none wrong = 1": [against(y, x[:, 0]) for y in x.T],
            "the same with another width of the bell": {str(h): fit(dense(h)) for h in OTHER_WIDTHS},
            "by the consonants alone": fit(dense(WIDTH, slice(0, 1))),
            "by the vowels alone": fit(dense(WIDTH, slice(1, 2))),
            "an even bet: half below, 95 below, above a fifth, above a third": [limits(y) for y in bets.T]}
    two = lambda what: each(lambda x: near(x[:, what], np.array(at)[what], WIDTH), TWO_KINDS)
    return out | {TWO_KINDS: {name: against(two(what), dense(WIDTH, what)[:, 0]) for name, what in (
        ("by the vowels", slice(1, 2)), ("by both", slice(None)))}}


def build(known: dict) -> dict:
    run = json.loads(R775.OUT_JSON.read_text(encoding="utf-8"))["decides"]
    at, rng = tuple(run[q]["sum"] for q in ("consonants", "vowels")), np.random.default_rng(SEED)
    return json.loads(json.dumps({
        "round": "r790", "post_hoc": True, "linear_a": [round(x, 2) for x in at], "asked": SHARES,
        "a hundred languages": measured(known, (R775.AS_THEY_ARE, R775.SECOND), at, rng),
        "lists like Linear A": measured(known, (R775.LIKE_A,), at, rng)}))


def results_lines(d: dict) -> list:
    row = lambda name, x: f"      {name:46}" + "".join(f"{y:>18}" for y in x)
    with_95 = lambda x: ["{:.1f} ({:.1f}-{:.1f})".format(*y) for y in x]
    out = ["R790 -- HOW MANY SIGNS CAN HAVE ANOTHER SOUND THAN IN LINEAR B? (post hoc, on known languages)", "",
           "Linear A's two sums of z (R775): consonants {}, vowels {}".format(*d["linear_a"])]
    for name in ("a hundred languages", "lists like Linear A"):
        x = d[name]
        out += ["", f"{name.upper()}: {x['languages']} languages, {x['lists']} lists; of 100 (95%: the languages drawn "
                "again)"]
        for way in (BY_LOT, RAREST):
            y = x[way]
            signs, places = zip(*y["wrong, of 100 signs and of 100 places"])
            out += [f"   {way}", row("signs wrong", signs), row("places wrong", places),
                    row("consonants as clear as in Linear A", with_95(y["consonants as clear as in Linear A"])),
                    *(row("vowels as weak as in Linear A", with_95(x["vowels as weak as in Linear A"]))
                      for _ in range(way == BY_LOT)),
                    "      five of 100 lists are as clear with {:.0f} of 100 signs wrong ({:.0f} to {:.0f}), ".format(
                        *y["five of 100 as clear, signs wrong"]) + "{:.0f} of 100 places ({:.0f} to {:.0f})".format(
                        *y["five of 100 as clear, places wrong"])]
        out += ["   how well a share of wrong signs, by lot, foretells Linear A's numbers, none wrong = 1",
                row("both numbers", with_95(x["both numbers foretold, none wrong = 1"])),
                *(row(f"both numbers, the bell {h} wide", y) for h, y in x[
                    "the same with another width of the bell"].items()),
                row("the consonants alone", x["by the consonants alone"]),
                row("the vowels alone", x["by the vowels alone"]),
                "   an even bet on every share up to a half, by both numbers: " + "; ".join(
                    "{} {:.0f} ({:.0f} to {:.0f})".format(what, *y) for what, y in zip(
                        ("half below", "95 below", "above a fifth", "above a third"),
                        x["an even bet: half below, 95 below, above a fifth, above a third"])),
                "   right consonants and two kinds of vowels, no sign wrong: " + "; ".join(
                    f"{how} {y}" for how, y in zip(x[TWO_KINDS], with_95(x[TWO_KINDS].values())))]
    return out


def main(argv: list) -> None:
    if argv[:1] == ["--known-case"] and len(argv) < 3:
        return known_case(float(argv[1]) if argv[1:] else 1e9)
    if argv or not KNOWN_JSON.is_file():
        raise SystemExit(__doc__)
    d = build(json.loads(KNOWN_JSON.read_text(encoding="utf-8")))
    OUT_JSON.write_bytes(R775.as_json(d).encode("utf-8"))
    OUT_RESULTS.write_bytes(("\n".join(results_lines(d)) + "\n").encode("utf-8"))
    print("\n".join(results_lines(d)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
