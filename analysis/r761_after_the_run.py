"""
R761, AFTER THE RUN -- HOW MUCH DOES THE LIKENESS TO THE NAMES OF CRETAN PLACES SAY? (post hoc)
================================================================================================

The registered count (r761_words_and_towns.py, docs/R761_WORDS_AND_TOWNS_REGISTRATION.md) found the words of Linear A's
accounts at 37 from the names of 77 Cretan places on the tablets of Knossos, where two lists of one language lie at about
250. A critical review after the run counted this again with a program of its own (39) and tried to explain it away. This
script makes the numbers of that review that the documents use, once more and with code of its own. All of them were asked
for after the outcome was known. The registered files are read and not changed.

1. can_be_told_apart(): the words and the places thrown together and divided at random into two lists of the same sizes: how
   often do these lie as far apart as the real ones?
2. sounds_dealt_anew(): does the likeness hang on the sounds that the signs have in Linear B? The sounds are dealt anew
   among the signs of the words of Linear A: all of them; the vowels only, inside each row of one consonant; the
   consonants only, inside each vowel; and all of them among ten signs that are about equally common. The places keep
   theirs. How often is the distance as small as it is, and how often is it 600 or less (the registered line)?
3. left_out(): what the registered count leaves out or takes together: *o* apart from *u*, and the last sign.
4. two_parts(): the words of Haghia Triada against those found only elsewhere, as they are and without a plain vowel at the
   beginning.
5. without_one_place(): the distance without any one of the places.
6. by_one_half(): the distances to the three registered lists by the consonants alone and by the vowels alone; and by
   the consonants with w and j counted as plain vowels, q as k, d as t and z as s in every list. Added with R765
   (section 61), which found that "far from Greek" hangs on the vowels e and o, if all is counted; the review had the
   first two rows.

Usage: r761_after_the_run.py     (standard library; about a minute)
"""
from __future__ import annotations

import collections
import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "reports" / "r761" / "after_the_run.json"
OUT_RESULTS = ROOT / "analysis" / "r761_after_the_run_results.txt"
SEED, DEALS = 76100, 100000
VOWELS = "aeiou"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def before_the_last(words) -> list:
    return [w.split("-")[:-1] for w in words]


# ----------------------------------------------------------------------------------------------- 1, can they be told apart
def can_be_told_apart(one: list, other: list, r761, rng: random.Random, sets: int = 20000) -> dict:
    a, b = ([r761.cells(w) for w in words if r761.cells(w)] for words in (one, other))
    both, total, n = a + b, r761.tally(a + b), min(len(a), len(b))
    small = r761.tally(min(a, b, key=len))
    apart = lambda x: r761.misfit(x, [t - k for t, k in zip(total, x)])
    real, more, chance = apart(small), 0, 0.0
    for _ in range(sets):
        g = apart(r761.tally(rng.sample(both, n)))
        more += g >= real
        chance += g / sets
    return {"g": real, "g0": chance, "scale": 1000 * (1 / len(a) + 1 / len(b)),
            "random_divisions_as_far_apart_pct": round(100 * more / sets)}


# ------------------------------------------------------------------------------------------------- 2, other sounds
def signs_of(words, r761) -> dict:
    """{sign: [times first, times inner]} for the signs of known sound that the count takes."""
    out = collections.defaultdict(lambda: [0, 0])
    for word in before_the_last(words):
        for i, sign in enumerate(word):
            if r761.sound(sign):
                out[sign][i > 0] += 1
    return dict(out)


def groups_of(sounds: list, times: list, kind: str) -> list:
    """The places in the list of signs among which the sounds are dealt."""
    at = range(len(sounds))
    if kind == "all sounds":
        return [list(at)]
    if kind == "all sounds, among ten signs about equally common":
        order = sorted(at, key=lambda i: -times[i])
        return [order[i:i + 10] for i in range(0, len(order), 10)]
    by = collections.defaultdict(list)
    for i in at:
        by[sounds[i][0 if kind.startswith("the vowels") else 1]].append(i)
    return list(by.values())


KINDS = ("all sounds", "the vowels, inside each row of one consonant", "the consonants, inside each vowel",
         "all sounds, among ten signs about equally common")


def sounds_dealt_anew(words, places, r761, base: dict, rng: random.Random, deals: int = DEALS) -> dict:
    count = signs_of(words, r761)
    signs = sorted(count)
    sounds, first, inner = ([r761.sound(s) for s in signs], [count[s][0] for s in signs], [count[s][1] for s in signs])
    other = r761.tally([r761.cells(w) for w in places if r761.cells(w)])

    def distance(now: list) -> float:
        x = [0] * 34
        for (c, v), f, i in zip(now, first, inner):
            x[c] += f
            x[13 + c] += i
            x[26 + v] += f
            x[30 + v] += i
        return base["scale"] * (r761.misfit(x, other) - base["g0"])

    real, out = distance(sounds), {}
    for kind in KINDS:
        groups = groups_of(sounds, [a + b for a, b in zip(first, inner)], kind)
        as_near, line, some = 0, 0, []
        for _ in range(deals):
            now = list(sounds)
            for g in groups:
                new = rng.sample(g, len(g))
                for i, j in zip(g, new):
                    now[i] = sounds[j]
            d = distance(now)
            as_near += d <= real + 1e-9
            line += d <= r761.NEAR
            some.append(d)
        out[kind] = {"deals": deals, "as_near_as_it_is": as_near, "p": round((as_near + 1) / (deals + 1), 5),
                     "at_600_or_less_pct": round(100 * line / deals, 1), "middle": round(sorted(some)[deals // 2])}
    return {"signs": len(signs), "distance": round(real), **out}


# ------------------------------------------------------------------------------------------ 3, what the count leaves out
def own_distance(one: list, other: list, blocks: tuple, r761, rng: random.Random, sets: int = 4000) -> int:
    """The registered distance for lists of cells of another shape."""
    width = blocks[-1][1]

    def tally(some: list) -> list:
        x = [0] * width
        for cells in some:
            for k in cells:
                x[k] += 1
        return x

    a, b = sorted((one, other), key=len)
    both, total = a + b, tally(a + b)
    apart = lambda x: r761.misfit(x, [t - k for t, k in zip(total, x)], blocks)
    chance = sum(apart(tally(rng.sample(both, len(a)))) for _ in range(sets)) / sets
    return round(1000 * (apart(tally(a)) - chance) * (1 / len(a) + 1 / len(b)))


def sound_of(sign: str, r761):
    """(row, vowel) with o and u apart; None without a known sound."""
    s = r761.sound(sign)
    m = r761.SOUND.fullmatch(r761.OTHER_SIGNS.get(sign, sign))
    return (s[0], VOWELS.index(m[2])) if s and m else None


def left_out(words: list, lists: dict, r761, rng: random.Random) -> dict:
    def five(word: str) -> list:
        cells = []
        for i, sign in enumerate(word.split("-")[:-1]):
            s = sound_of(sign, r761)
            if s:
                cells += [s[0] + 13 * (i > 0), 26 + s[1] + 5 * (i > 0)]
        return cells

    def last(word: str) -> list:
        s = sound_of(word.split("-")[-1], r761)
        return [s[0], 13 + s[1]] if s else []

    all_ = {"words": words, **{k: list(lists[k]) for k in ("towns", "words of Greek", "Greek names")}}
    kept = lambda f, some: [c for c in map(f, some) if c]
    vowels, ends = ((0, 13), (13, 26), (26, 31), (31, 36)), ((0, 13), (13, 18))
    in_o = {k: [sum(c[1] == 13 + 3 for c in x), len(x)] for k, x in ((k, kept(last, v)) for k, v in all_.items())}
    return {"with_o_apart_from_u": {k: own_distance(kept(five, words), kept(five, all_[k]), vowels, r761, rng)
                                    for k in list(all_)[1:]},
            "the_last_sign_alone": {k: own_distance(kept(last, words), kept(last, all_[k]), ends, r761, rng)
                                    for k in list(all_)[1:]},
            "end_in_o": {"words of the accounts": in_o["words"], "names of the places": in_o["towns"]}}


# -------------------------------------------------------------------------------------- 4 and 5, parts and single places
def without_first_vowel(words, r761) -> list:
    """Words without a plain vowel at their beginning, if two signs are left."""
    out = {}
    for w in words:
        signs = w.split("-")
        s = r761.sound(signs[0])
        out["-".join(signs[1:]) if len(signs) > 2 and s and s[0] == 0 else w] = None
    return list(out)


def two_parts(words: dict, r761, rng: random.Random) -> dict:
    here = [w for w in words if r761.HT in words[w]]
    there = [w for w in words if r761.HT not in words[w]]
    return {"haghia_triada_against_the_rest": r761.distance(here, there, rng),
            "the_same_without_a_plain_vowel_at_the_beginning": r761.distance(
                *(without_first_vowel(x, r761) for x in (here, there)), rng)}


def without_one_place(words: list, places: list, r761, rng: random.Random, deals: int = 300) -> list:
    some = sorted(r761.distance(words, [p for p in places if p != out], rng, deals) for out in places)
    return [some[0], some[-1]]


# --------------------------------------------------------------------------------- 6, the consonants or the vowels alone
LEVELLED = {"w": "", "j": "", "q": "k", "d": "t", "z": "s"}


def by_one_half(words: list, lists: dict, r761, rng: random.Random, sets: int = 4000) -> dict:
    row = {c: i for i, c in enumerate(r761.ROWS)}
    to = [row[LEVELLED.get(c, c)] for c in r761.ROWS]                                 # where each row of consonants goes

    def levelled(word: str) -> list:
        sounds = [(i, r761.sound(s)) for i, s in enumerate(word.split("-")[:-1])]
        return [to[s[0]] + 13 * (i > 0) for i, s in sounds if s]

    halves = {"the consonants alone": r761.BLOCKS[:2], "the vowels alone": r761.BLOCKS[2:]}
    kept = lambda some: [c for c in map(levelled, some) if c]
    return {**{name: {k: r761.distance(words, v, rng, sets, blocks) for k, v in lists.items()}
               for name, blocks in halves.items()},
            "the consonants alone, w, j, q, d and z levelled": {
                k: own_distance(kept(words), kept(v), r761.BLOCKS[:2], r761, rng, sets) for k, v in lists.items()}}


def build(deals: int = DEALS) -> dict:
    r761, rng = _load("r761_registered", "analysis/r761_words_and_towns.py"), random.Random(SEED)
    lists = r761.linear_b()
    words = r761.usable(r761.account_words(json.loads(r761.CURRENT.read_text(encoding="utf-8"))), lists)
    names = {"towns": lists["towns"], "words of Greek": lists["words"], "Greek names": lists["names"]}
    some, places = [w for w in words if r761.cells(w)], [w for w in names["towns"] if r761.cells(w)]
    base = can_be_told_apart(some, places, r761, rng)
    return {"round": "r761", "post_hoc": True, "words": len(some), "places": len(places),
            "can_be_told_apart": {"distance": round(base["scale"] * (base["g"] - base["g0"])),
                                  "random_divisions_as_far_apart_pct": base["random_divisions_as_far_apart_pct"]},
            "sounds_dealt_anew": sounds_dealt_anew(some, places, r761, base, rng, deals),
            "left_out": left_out(list(words), names, r761, rng),
            "two_parts": two_parts({w: words[w] for w in some}, r761, rng),
            "without_any_one_place": without_one_place(some, places, r761, rng),
            "by_one_half": by_one_half(some, names, r761, random.Random(f"{SEED}, one half"))}


def text(d: dict) -> str:
    out = ["R761, AFTER THE RUN -- HOW MUCH DOES THE LIKENESS TO THE NAMES OF CRETAN PLACES SAY? (post hoc)", "",
           f"{d['words']} words of the accounts, {d['places']} names of Cretan places", ""]
    for part, values in d.items():
        if isinstance(values, dict):
            out.append(part.upper().replace("_", " "))
            out += [f"   {k}: {json.dumps(v, ensure_ascii=False)}" for k, v in values.items()] + [""]
    return "\n".join(out + [f"WITHOUT ANY ONE PLACE the distance lies between {d['without_any_one_place'][0]} and "
                            f"{d['without_any_one_place'][1]}", ""])


def main() -> None:
    d = json.loads(json.dumps(build()))
    OUT_JSON.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text(text(d), encoding="utf-8", newline="\n")
    print(text(d))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
