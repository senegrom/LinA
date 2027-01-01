"""
R783 -- DO NAMES OF CRETAN PLACES STAND IN LINEAR A WITH OTHER VOWELS? (post hoc)
=================================================================================

Of the 79 Cretan places on the tablets of Knossos only four stand among Linear A's words as Linear B spells them
(R776). But a Greek scribe wrote what a Greek heard: perhaps the consonants are the same and the vowels are not. So
KU-NI-SU can be set beside ko-no-so (Knossos), U-MI-NA-SI beside a-mi-ni-so (Amnisos), TU-RU-SA beside tu-ri-so
(Tylissos) and RI-KA-TA beside ru-ki-to (Lyktos). Are there more such pairs than chance gives? D. W. Packard (1974, 90)
had asked it of all words of Knossos: Linear B's sounds give more of them than made-up sounds, "but not by an
impressive margin".

A PARTNER of a place is a word of Linear A with as many signs and the same consonant in every place, whatever the
vowels (a plain vowel has none). Places of three signs or more with known sounds; special signs as plain ones (RA2 as
RA, TA2 as TA).

THE RULE was written down before the count (30 December 2026). Chance, twice: dealt(), the consonants are dealt anew
among the signs with one vowel; wrong_lists(), other lists of names and words of Linear B, as many of each length, in
the place of the Cretan places, and these turned round. Shown if p < 0.01 by the first, and more than in 95 of 100
draws of every wrong list. Seen before it: PA-I-TO, SE-TO-I-JA and SU-KI-RI-TA, which are spelled alike, and KU-NI-SU,
U-MI-NA-SI and RI-KA-TA. So the places of these six are also left out once.

ADDED on 1 January 2027 by an independent check, which had first counted the same with a program of its own. The first
chance is too low for this question: it also undoes that both lists have the same common consonants in the same places.
fair(): the same count in made-up lists that keep this but share no name. In two of them the signs are dealt anew among
the words of one length, place by place: Linear A's signs (R751's way), or those of the places. In the third Linear A's
words exchange their ends at a sign that they share, so that every sign keeps its neighbours. Beside it: do the inner
vowels of the pairs agree more than there (e taken as i, o as u)? How often does each place find a partner there?
true_names(): some places are planted in such a list, changed as often as known names are between the tablets and later
Greek (R763's trial). How often are they found, by the rule and by the fair chance? And how many of the pairs with
other vowels could be true?

Usage: r783_places_with_other_vowels.py    (about a minute)
"""
from __future__ import annotations

import collections
import importlib.util
import itertools
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r783"
OUT_JSON = FOLDER / "places_with_other_vowels.json"
OUT_RESULTS = ROOT / "analysis" / "r783_places_with_other_vowels_results.txt"
SEED, DEALS, DRAWS, LEAST, LINE = 783, 9999, 1000, 3, .01
MADE, WORLDS, PLANTED = 1999, 500, (0, 5, 10, 15)                     # made-up lists, and names of places put into them
SEEN = ("ko-no-so", "a-mi-ni-so", "ru-ki-to", "pa-i-to", "se-to-i-ja", "su-ki-ri-ta")
WRONG = {"places of Pylos": "places on the tablets of Pylos", "persons at Knossos, not surely Greek":
         "names of Knossos, the others", "words of the accounts of Linear B": "words"}
ALL, REST, UNSEEN, LONG = "all", "without those spelled alike", "without those seen before", "four signs or more"
ALIKE, LESS, VOWELS = "spelled alike", "one sign less at the end", "inner vowels"
SIGNS, ENDS, PLACES = "Linear A's signs dealt anew", "its words with their neighbours", "the places' signs dealt anew"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R776 = _load("r776_for_r783", "analysis/r776_neighbours_recounted.py")
R763 = _load("r763_for_r783", "analysis/r763_lists_by_region.py")
OTHER_SIGNS = {"ai": "a", "au": "a", "nwa": "na", "nwo": "no", "two": "to", "twe": "te", "dwe": "de", "dwo": "do",
               "pte": "pe"}


def sounds(word: str) -> tuple | None:
    """((consonant, vowel) of each sign), or None if one of them has no known sound"""
    out = []
    for sign in word.lower().translate(str.maketrans("₂₃", "23")).split("-"):
        m = re.fullmatch(r"([djkmnpqrstwz]?)([aeiou])[23]?", OTHER_SIGNS.get(sign, sign))
        if not m:
            return None
        out.append((m[1], m[2]))
    return tuple(out)


def frame(word: tuple) -> tuple:
    return tuple(c for c, _ in word)


def by_consonants(words) -> dict:
    """{the consonants: the words that have them}"""
    out = collections.defaultdict(set)
    for w in words:
        out[frame(w)].add(w)
    return out


def partners(places, words: dict) -> list:
    """[how many places have a partner, how many of these only one with other vowels]"""
    found = [(w, words.get(frame(w), ())) for w in places]
    return [sum(bool(x) for _, x in found), sum(bool(x) and w not in x for w, x in found)]


def held(own: int, made: list) -> list:
    """[the number found, its mean in the made-up lists, the chance of as many, how many p < 0.01 needs]"""
    p = lambda k: (1 + sum(x >= k for x in made)) / (len(made) + 1)
    needed = next((k for k in range(max(made) + 2) if p(k) < LINE), None)                 # None: fewer than 100 lists
    return [own, round(sum(made) / len(made), 2), round(p(own), 4), needed]


# ----------------------------------------------------------------------------------------------- the chance of the rule
def dealt(words, sets: dict, rng: random.Random, deals: int = DEALS) -> dict:
    """The consonants dealt anew among the signs with one vowel: {set: [held() for each of the two numbers]}"""
    rows, got = collections.defaultdict(list), collections.defaultdict(list)
    for c, v in sorted({s for w in words for s in w if s[0]}):
        rows[v].append(c)
    for _ in range(deals):
        new = {(c, v): (d, v) for v, cs in rows.items() for c, d in zip(cs, rng.sample(cs, len(cs)))}
        there = by_consonants({tuple(new.get(s, s) for s in w) for w in words})
        for name, places in sets.items():
            got[name].append(partners(places, there))
    there = by_consonants(words)
    return {name: [held(partners(places, there)[k], [x[k] for x in got[name]]) for k in (0, 1)]
            for name, places in sets.items()}


def pools(lists: dict, places: list) -> dict:
    """{list: {length: its words, without the places}}"""
    out = {name: collections.defaultdict(list) for name in lists}
    for name, some in lists.items():
        for w in sorted(set(some) - set(places)):
            out[name][len(w)].append(w)
    return out


def wrong_lists(lists: dict, places: list, words: dict, rng: random.Random) -> dict:
    """{list: [names drawn, [mean, of 100 draws as many or more] for each of the two numbers]}"""
    own, sizes, out = partners(places, words), collections.Counter(map(len, places)), {}
    for name, pool in pools(lists, places).items():
        got = [partners([w for n, k in sorted(sizes.items()) for w in rng.sample(pool[n], min(k, len(pool[n])))], words)
               for _ in range(DRAWS)]
        out[name] = [sum(min(k, len(pool[n])) for n, k in sizes.items()), *(
            [round(sum(x[k] for x in got) / DRAWS, 2), round(100 * sum(x[k] >= own[k] for x in got) / DRAWS, 1)]
            for k in (0, 1))]
    return out


def as_many(pool: dict, sizes: dict, words: dict, k: int) -> float:
    """The exact chance that names drawn from a wrong list, as many of each length, have k partners or more"""
    ways = [1.0]
    for n, names in sizes.items():
        some, good = len(pool[n]), sum(frame(w) in words for w in pool[n])
        names = min(names, some)
        part = [math.comb(good, j) * math.comb(some - good, names - j) / math.comb(some, names)
                for j in range(names + 1)]
        ways = [sum(ways[i - j] * x for j, x in enumerate(part) if 0 <= i - j < len(ways))
                for i in range(len(ways) + names)]
    return sum(ways[k:])


# ------------------------------------------------------------------------------------------------------ the fair chance
def by_length(words) -> dict:
    """{length: the words that have it}"""
    out = collections.defaultdict(list)
    for w in sorted(words):
        out[len(w)].append(w)
    return dict(out)


def every(groups: dict) -> list:
    return [w for some in groups.values() for w in some]


def columns(groups: dict, rng: random.Random) -> dict:
    """Made-up words by length: at each place in the word the signs are dealt anew among the words of one length"""
    return {n: [*zip(*(rng.sample(x, len(x)) for x in zip(*some)))] for n, some in groups.items()}


def ends(groups: dict, rng: random.Random) -> dict:
    """Made-up words in which every sign keeps its neighbours: at each inner sign the rest of the word is dealt anew
    among the words of one length that have the same sign there"""
    out = {}
    for n, some in groups.items():
        for i in range(1, n - 1):
            rest = collections.defaultdict(list)
            for w in some:
                rest[w[i]].append(w[i + 1:])
            for x in rest.values():
                rng.shuffle(x)
            some = [w[:i + 1] + rest[w[i]].pop() for w in some]
        out[n] = some
    return out


def like(place: tuple, word: tuple) -> int:
    """How many inner vowels (all but the last) agree, e taken as i and o as u"""
    one = lambda v: {"e": "i", "o": "u"}.get(v, v)
    return sum(one(a) == one(b) for (_, a), (_, b) in zip(place[:-1], word[:-1]))


def inner_vowels(places, there: dict) -> list:
    """[alike, all] inner vowels of the pairs that have other vowels, each place with its nearest partner"""
    pairs = [(w, max(like(w, x) for x in got)) for w in places if (got := there.get(frame(w))) and w not in got]
    return [sum(n for _, n in pairs), sum(len(w) - 1 for w, _ in pairs)]


def one_less(places, there: dict) -> int:
    """How many places of four signs or more have no partner, but would have one without their last sign (as KU-DO-NI
    would be for ku-do-ni-ja)"""
    return sum(len(w) > LEAST and frame(w) not in there and frame(w[:-1]) in there for w in places)


def fair(words, sets: dict, rng: random.Random, made: int = MADE) -> tuple:
    """{way: {set: held(); ALIKE, LESS: held() for all places; VOWELS: [alike, all, of 100 by chance]}}, and {place: in
    how many of 100 made-up lists of Linear A's own signs it has a partner}"""
    real, places, out, each = by_consonants(words), sets[ALL], {}, collections.Counter()
    groups, of_places = by_length(words), {name: by_length(some) for name, some in sets.items()}
    for way, make in ((SIGNS, columns), (ENDS, ends), (PLACES, None)):
        got, vowels = collections.defaultdict(list), [0, 0]
        for _ in range(made):
            there = by_consonants(every(make(groups, rng))) if make else real
            now = sets if make else {name: every(columns(some, rng)) for name, some in of_places.items()}
            for name, some in now.items():
                got[name].append(partners(some, there)[0])
            with_any, with_others = partners(now[ALL], there)
            got[ALIKE].append(with_any - with_others)
            got[LESS].append(one_less(now[ALL], there))
            vowels = [a + b for a, b in zip(vowels, inner_vowels(now[ALL], there))]
            if way == SIGNS:
                each.update(w for w in places if frame(w) in there)
        out[way] = {name: held(partners(some, real)[0], got[name]) for name, some in sets.items()} | {
            ALIKE: held(sum(w in words for w in places), got[ALIKE]), LESS: held(one_less(places, real), got[LESS]),
            VOWELS: [*inner_vowels(places, real), round(100 * vowels[0] / vowels[1])]}
    return out, {w: round(100 * n / made) for w, n in each.items()}


# ------------------------------------------------------------------------------------ would true names have been found?
def another(signs: list, k: int, was: str, rng: random.Random) -> str:
    """A consonant (k = 0) or a vowel (k = 1), drawn as often as Linear A's words have it, but not `was`"""
    while (x := rng.choice(signs)[k]) in ("", was):
        pass
    return x


def planted(groups: dict, places: list, number: int, rng: random.Random, vowel: float, consonant: float) -> dict:
    """A made-up list without any name of a place, in which `number` of the places then stand as another ear hears them:
    an inner vowel is another one with the chance `vowel`, a consonant with the chance `consonant`, and the last vowel
    is drawn anew. By consonants."""
    made, signs = columns(groups, rng), [s for w in every(groups) for s in w]
    for w in rng.sample(places, number):
        new = [(another(signs, 0, c, rng) if c and rng.random() < consonant else c,
                another(signs, 1, v, rng) if rng.random() < vowel else v) for c, v in w]
        new[-1] = new[-1][0], another(signs, 1, "", rng)
        made[len(w)] = [tuple(new), *made[len(w)][:-1]]                          # in the place of a word of its length
    return by_consonants(every(made))


def true_names(words, places: list, lists: dict, lines: tuple, rng: random.Random) -> dict:
    """{names planted: [of 100 lists found by the rule, by the fair chance]}, and how many of the pairs with other
    vowels could be true. lines: how many partners p < 0.01 needs by the first chance, and by the fair one"""
    trial = R763.trial_of_the_spelling()["Knossos"]
    changed = [1 - trial[what] / trial["signs"] for what in ("vowel", "consonant")]
    sizes, pool, groups, out = collections.Counter(map(len, places)), pools(lists, places), by_length(words), {}
    for number in PLANTED:
        got = [0, 0]
        for _ in range(WORLDS):
            there = planted(groups, places, number, rng, *changed)
            k = partners(places, there)[0]
            got[0] += k >= lines[0] and all(as_many(x, sizes, there, k) < .05 for x in pool.values())
            got[1] += k >= lines[1]
        out[str(number)] = [round(100 * n / WORLDS) for n in got]
    rest = [w for w in places if w not in words]
    found, lists_made = partners(rest, by_consonants(words))[0], 2 * WORLDS
    few = lambda number: sum(partners(rest, planted(groups, rest, number, rng, 1, 0))[0] <= found
                             for _ in range(lists_made)) / lists_made
    return {"changed, of 100": [round(100 * x) for x in changed], "found, of 100": out,
            "pairs that could be true, at most": next(k for k in itertools.count() if few(k + 1) < .05)}


# ----------------------------------------------------------------------------------------------------------- the report
def build() -> dict:
    corpus, linear_b = json.loads(R776.P.CORPUS.read_text(encoding="utf-8")), R776.R767.R761.linear_b()
    words = {s: w for w in sorted(R776.words_of(corpus, False))
             if w.count("-") < R776.R767.LONGEST and (s := sounds(w))}
    there = by_consonants(words)
    places = {w: s for w in sorted(R776.the_places()) if (s := sounds(w)) and len(s) >= LEAST}
    sets = {ALL: [*places.values()], REST: [s for s in places.values() if s not in words],
            UNSEEN: [s for w, s in places.items() if w not in SEEN],
            LONG: [s for s in places.values() if len(s) > LEAST]}
    rng = lambda part: random.Random(f"{SEED} {part}")                            # so that no part hangs on another
    lists = {name: [s for w in linear_b[key] if (s := sounds(w))] for name, key in WRONG.items()}
    first, (chance, each) = dealt(words, sets, rng(1)), fair(words, sets, rng(3))
    return json.loads(json.dumps({
        "round": "r783", "post_hoc": True, "words of Linear A": len(words),
        "places": {name: len(some) for name, some in sets.items()},
        "pairs": {w: {"words": sorted(words[x] for x in there[frame(s)]), "alike": s in words,
                      VOWELS: [max(like(s, x) for x in there[frame(s)]), len(s) - 1],
                      "of 100 made-up lists": each.get(s, 0)} for w, s in places.items() if frame(s) in there},
        LESS: {w: sorted(words[x] for x in there[frame(s[:-1])]) for w, s in places.items() if one_less([s], there)},
        "the rule": {"consonants dealt anew": first, "wrong lists": wrong_lists(lists, sets[ALL], there, rng(2)),
                     "turned round": partners([s[::-1] for s in sets[ALL]], there)},
        "fair chance": chance, "true names": true_names(
            words, sets[ALL], lists, (first[ALL][0][3], chance[SIGNS][ALL][3]), rng(4))}, ensure_ascii=False))


def results_lines(d: dict) -> list:
    told = lambda x: f"{x[0]} for {x[1]:.1f} (p {x[2]:.4f})"
    rule, chance, true = d["the rule"], d["fair chance"], d["true names"]
    return ["R783 -- DO NAMES OF CRETAN PLACES STAND IN LINEAR A WITH OTHER VOWELS? (post hoc)", "",
            f"{d['places'][ALL]} places of three signs or more, {d['words of Linear A']} words of Linear A, all with "
            "known sounds", "",
            "THE RULE: partners found, and by chance (the consonants dealt anew among the signs with one vowel)",
            *(f"   {name}, {d['places'][name]} places: {told(x[0])}; only with other vowels {told(x[1])}"
              for name, x in rule["consonants dealt anew"].items()),
            "   wrong lists in the place of the Cretan ones: partners on average (of 100 draws as many as the places)",
            *(f"      {name}, {n} names: {a[0]} ({a[1]}); only with other vowels {b[0]} ({b[1]})"
              for name, (n, a, b) in rule["wrong lists"].items()),
            f"      the places turned round: {rule['turned round'][0]}", "",
            "THE FAIR CHANCE: partners found, and in made-up lists that have the same signs in the same places",
            *(line for way, some in chance.items() for line in (
                f"   {way}", *(f"      {name}: {told(x)}" for name, x in some.items() if name != VOWELS),
                "      inner vowels alike in the pairs with other vowels: {} of {}, by chance {} of 100".format(
                    *some[VOWELS]))), "",
            "WOULD TRUE NAMES HAVE BEEN FOUND? (planted in made-up lists; of 100 inner vowels {} changed, of 100 "
            "consonants {})".format(*true["changed, of 100"]),
            *(f"   {n} names: the rule says 'shown' in {a} of 100 lists, the fair chance in {b}"
              for n, (a, b) in true["found, of 100"].items()),
            f"   pairs with other vowels that could be true: {true['pairs that could be true, at most']} at most (95%)",
            "", "THE PAIRS, and in how many of 100 made-up lists the place has a partner",
            *(f"   {w}: {', '.join(x['words'])}{' (alike)' if x['alike'] else ''}; inner vowels alike "
              f"{x[VOWELS][0]} of {x[VOWELS][1]}; {x['of 100 made-up lists']}" for w, x in d["pairs"].items()),
            f"   {LESS}: " + "; ".join(f"{w}: {', '.join(x)}" for w, x in d[LESS].items())]


def main() -> None:
    d = build()
    FOLDER.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
