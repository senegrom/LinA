"""
R766 -- ONE LANGUAGE OR SEVERAL? WORDS ON VESSELS BESIDE THE WORDS OF THE ACCOUNTS (post hoc; nothing new is counted on
Linear A)
=======================================================================================================================

Why. Are the inscriptions on vessels, with their formula, in the language of the accounts? A count of consonants and
vowels was designed for it and tried where the answer is known, and it is not made here: another language of the same
land can lie as near to an archive as the language of its scribes. This program makes the trials. It also puts three
numbers that had been counted before on a scale of known lists. Section 62 of docs/REEVALUATION_2026_09.md tells the
rest.

WHAT IS READ. The lists of R765 (reports/r765/: words of languages, the words of the archives of Linear B) and of R761
(names of persons, Greek words of the accounts, 77 Cretan places); the outcome of the trials that need lists which are
not in the repository (reports/r766/local_trials.tsv). Of Linear A: how many words of which length there are, how often
the words on stone and metal repeat each other, and the three numbers. The Cretan places are held against nothing but
the accounts of Knossos.

A TRIAL. The FRONT stands for the words on stone and metal: 64 words of another kind of text, as long as those, 14 of
them forms of five words (5, 3, 2, 2, 2), as in the libation formula. The ACCOUNTS are 382 words, as long as those of
Linear A: an archive of Linear B, or one made up of words and names, three quarters names if nothing else is said. Words
of the front, and words that differ from one of them in the last sign alone, are taken out of the accounts. Signs that
make up a tenth of the text exchange their sounds, alike in both lists. A list of short words lies nearer by that alone.
Hattic and the names of the places have few long words; what is compared with them is drawn in their lengths as well.

THE COUNT. R761's distance (consonants and vowels of the first sign and of the inner signs, without the last sign; o as
u), here with two more rules: words with three signs in a row in common count as one, the longest; a plain vowel at the
beginning of a word is taken off. NEAR 400 or less, FAR 1,000 or more, OPEN between them. The design chose the two rules
and the lines on one half of its known cases and tried them once on the other.

THE CHAINS. Three numbers had been counted on Linear A. (1) The words on stone and metal lie at 782 from the 77 Cretan
places (R761's distance; section 58), the accounts at 37. (2) The signs of the words found only on stone vessels and
only in the accounts differ more than chance gives (R702: G 126.1 and 92.6; 37 and 222 groups of words that differ in
one sign); on the scale of the distance, 1000 (G - chance) (1/37 + 1/222), that is 1,057. (3) The words on stone and
metal lie at 705 from those of the accounts, by R761's distance, and at 576 without a plain vowel at the beginning: the
review of R761's run had counted this on 25 December 2026, before the question of this round was put. A chain counts all
three on known lists of these sizes: a front, 77 words that stand for the places, drawn first, and 382 for the accounts,
all misread alike; for (2) 44 words of the front, as long as those of the stone vessels. Only chains whose 77 words lie
at 130 or less from the accounts are looked at. "Both": (1) at 650 to 910 and (2) at 700 to 1,400; these windows are the
design's, drawn when the two numbers were known.

Usage: r766_one_language_or_several.py            a few minutes; writes reports/r766/one_language_or_several.json and
                                                  analysis/r766_one_language_or_several_results.txt
       r766_one_language_or_several.py --local    makes local_trials.tsv, some minutes. LINA_R765_LISTS: the folder with
                                                  the lists that are not in the repository (as for R765)
Standard library only.
"""
from __future__ import annotations

import collections
import functools
import importlib.util
import json
import math
import random
import statistics
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r766"
OUT_JSON, LOCAL_TSV = FOLDER / "one_language_or_several.json", FOLDER / "local_trials.tsv"
OUT_RESULTS = ROOT / "analysis" / "r766_one_language_or_several_results.txt"
TRIALS, CHAINS, DEALS = 400, 1200, 100                 # for each row; for each class; for the chance level of a chain


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R765 = _load("r766_r765", "analysis/r765_what_sounds_can_tell.py")                          # the lists, the distance
R761, once = R765.R761, R765.once                                                     # the sounds, draws, the damage

# Linear A by numbers alone: words on stone and metal by length (six signs or more as six), groups of forms of one word;
# the words that R702 found only on stone vessels, by length
STONE, FORMS, ACCOUNTS = {2: 8, 3: 20, 4: 14, 5: 12, 6: 10}, (5, 3, 2, 2, 2), R761.LENGTHS
VESSELS, SIZE = {2: 4, 3: 13, 4: 10, 5: 8, 6: 9}, sum(ACCOUNTS.values())
NEAR, FAR, MISREAD = 400, 1000, 0.1
AS_THE_ACCOUNTS = 130                                    # the 77 words of a chain lie at this or less from the accounts
TO_THE_PLACES, WINDOW_1, WINDOW_2 = 782, (650, 910), (700, 1400)               # section 58; the windows of the design
TO_THE_ACCOUNTS, WITHOUT_THE_VOWEL = 705, 576                      # counted by the review of R761's run, quoted here


# ---------------------------------------------------------------------------------------------------------- the count
def signs(word: str) -> int:
    return word.count("-") + 1


def one_of_each(words) -> list:
    """Words with three signs in a row in common, directly or by way of others, count as one: the longest, of several
    the first of the alphabet."""
    words = sorted(words, key=lambda w: (-signs(w), w))
    first, seen = list(range(len(words))), {}

    def find(i: int) -> int:
        while first[i] != i:
            i = first[i]
        return i

    for i, w in enumerate(words):
        s = w.split("-")
        for run in zip(s, s[1:], s[2:]):
            a, b = sorted((find(i), find(seen.setdefault(run, i))))
            first[b] = a
    return [w for i, w in enumerate(words) if first[i] == i]


def bare(word: str) -> str:
    """A word without a plain vowel at its beginning."""
    head, _, rest = word.partition("-")
    sound = R761.sound(head)
    return rest if sound and not sound[0] else word


def distance(one, other) -> float:
    """R761's, nothing levelled."""
    return R765.distance(R765.Counted(one, False), R765.Counted(other, False))


def by_the_rule(front, accounts) -> float:
    return distance(*([bare(w) for w in one_of_each(words)] for words in (front, accounts)))


def share(hits, digits: int = 0) -> float:
    hits = list(hits)
    return round(100 * sum(hits) / len(hits), digits or None)


def labels(far) -> dict:
    return {"NEAR": share(d <= NEAR for d in far), "OPEN": share(NEAR < d < FAR for d in far),
            "FAR": share(d >= FAR for d in far)}


def middle_90(some) -> list:
    """What 5, 50 and 95 of 100 do not exceed."""
    some = sorted(some)
    return [round(some[round(q * (len(some) - 1))]) for q in (0.05, 0.5, 0.95)]


# ------------------------------------------------------------------------------------------------------------ a trial
def others(words, front) -> list:
    """The words that neither stand in the front nor differ from one of its words in the last sign alone."""
    same, stems = set(front), {w.rpartition("-")[0] for w in front if signs(w) > 2}
    return [w for w in words if w not in same and not (signs(w) > 2 and w.rpartition("-")[0] in stems)]


def with_forms(front: list, rng: random.Random) -> list:
    """Nine of the longer words make room for other forms of five of them: with another first sign, with one more in
    front, with other signs at the end."""
    long = sorted(rng.sample(front, len(front)), key=lambda w: -min(signs(w), 5))[:sum(FORMS)]
    base, gone, parts = long[:len(FORMS)], set(long[len(FORMS):]), [w.split("-") for w in front]
    first, inner, last = [p[0] for p in parts], [s for p in parts for s in p[1:-1]], [p[-1] for p in parts]
    out = dict.fromkeys(w for w in front if w not in gone)
    for word, size in zip(base, FORMS):
        s, made = word.split("-"), 0
        for _ in range(200):
            head, end = rng.choice(first), [rng.choice(inner), rng.choice(last)]
            ways = [[head, *s[1:]], [head, *s], s[:-1] + end] + [s[:-2] + end] * (len(s) > 4)
            form = "-".join(rng.choice(ways))
            if made < size - 1 and form not in out:
                out[form] = None
                made += 1
    return once(out)


def misread(rng: random.Random, *lists, part: float = MISREAD) -> list:
    """Some signs exchange their sounds, the same ones in all the lists."""
    every = [w for words in lists for w in words]
    wrong = dict(zip(every, R761.misread(every, part, rng)))
    return [[wrong[w] for w in words] for words in lists]


def trial(front, accounts, rng: random.Random) -> tuple:
    """(the distance by the rule, how many words of the front stand in the accounts too)"""
    front, accounts = with_forms(R761.drawn(front, STONE, rng), rng), R761.drawn(accounts, ACCOUNTS, rng)
    return by_the_rule(*misread(rng, front, others(accounts, front))), len(set(front) & set(accounts))


def rates(make, name: str, times: int) -> dict:
    """`make` gives a list for the front and one for the accounts. Every row has a random generator of its own."""
    rng = random.Random(f"766/{name}")
    far, both = zip(*(trial(*make(rng), rng) for _ in range(times)))
    return {"trials": times, **labels(far), "distance": middle_90(far), "words on both sides": middle_90(both)}


def as_long_as(short, words, rng: random.Random) -> list:
    """64 words, in the lengths in which they can be drawn from a list with few long words."""
    return R761.drawn(words, R761.lengths(R761.drawn(short, STONE, rng)), rng)


def in_part(sizes: dict, part: float) -> dict:
    return {k: round(v * part) for k, v in sizes.items()}


def archive(words, names, rng: random.Random, part: float = 0.75, size: int = SIZE) -> list:
    """Accounts made up of words and names; `part`: the share of the names."""
    n = in_part(ACCOUNTS, part * size / SIZE)
    m = {k: v - n[k] for k, v in in_part(ACCOUNTS, size / SIZE).items()}
    return list(dict.fromkeys(w for some, k in ((words, m), (names, n)) if any(k.values())
                              for w in R761.drawn(some, k, rng)))


# ----------------------------------------------------------------------------------------------------------- the chains
XLOGX = [0.0, *(k * math.log(k) for k in range(1, 6000))]


def groups(words) -> list:
    """R695's families: words that differ in one sign (another, one more, one less) go together, also by way of others;
    the one with the fewest letters stands for each, of several the last of the alphabet."""
    parent, seen = {w: w for w in sorted(set(words))}, {}

    def find(w: str) -> str:
        while parent[w] != w:
            w = parent[w]
        return w

    for w in list(parent):
        s = w.split("-")
        for i in range(len(s)):
            less = "-".join(s[:i] + s[i + 1:])
            if less in parent:
                parent[find(less)] = find(w)
            parent[find(seen.setdefault((i, len(s), less), w))] = find(w)
    found = collections.defaultdict(list)
    for w in parent:
        found[find(w)].append(w)
    return [max(some, key=lambda w: (-len(w), w)) for some in found.values()]


def on_the_scale(g: float, chance: float, n: int, m: int) -> float:
    return 1000 * (g - chance) * (1 / n + 1 / m)


def signs_apart(one, other, rng: random.Random, deals: int = DEALS) -> float:
    """R702's number for two lists, on the scale of the distance: G for the signs of the groups of the two lists, less
    its mean if the groups are dealt anew."""
    a, b = groups(one), groups(other)
    at = {s: 16 * i for i, s in enumerate(sorted({s for w in a + b for s in w.split("-")}))}
    every, counts = [sum(1 << at[s] for s in w.split("-")) for w in a + b], struct.Struct(f"<{len(at)}H")
    unpacked = lambda x: counts.unpack(x.to_bytes(2 * len(at), "little"))
    total = unpacked(sum(every))
    size, fixed = sum(total), sum(XLOGX[t] for t in total)

    def g(some: int) -> float:
        x = unpacked(some)
        n = sum(x)
        return 2 * (sum(XLOGX[k] + XLOGX[t - k] for k, t in zip(x, total)) - fixed
                    - XLOGX[n] - XLOGX[size - n] + XLOGX[size])

    chance = statistics.fmean(g(sum(rng.sample(every, len(a)))) for _ in range(deals))
    return on_the_scale(g(sum(every[:len(a)])), chance, len(a), len(b))


@functools.lru_cache(None)
def like_the_places() -> dict:
    """The lengths of the 77 Cretan places that count."""
    return R761.lengths(once(R765.linear_b()["towns"]))


def chain(front, pool, rng: random.Random, local=(), foreign: float = 1.0) -> tuple | None:
    """(number 1, number 2, number 3, the distance by the rule) for one chain; None if the pool is too small or if its
    77 words lie too far from its accounts. `foreign`: the share of the front's words that are of its own language, the
    forms of a word among them; the others are drawn from `local`, names of the accounts' land."""
    own = in_part(STONE, foreign)
    front = with_forms(R761.drawn(front, own, rng), rng)
    if foreign < 1:
        front += R761.drawn([w for w in local if w not in front], {k: v - own[k] for k, v in STONE.items()}, rng)
    pool = others(pool, front)
    if len(pool) < 260:
        return None
    places = R761.drawn(pool, like_the_places(), rng)
    taken = set(places)
    accounts = R761.drawn([w for w in pool if w not in taken], ACCOUNTS, rng)
    front, accounts, places = misread(rng, front, accounts, places)
    if distance(accounts, places) > AS_THE_ACCOUNTS:
        return None
    vessels = R761.drawn(front, VESSELS, rng)
    return (distance(front, places), signs_apart(vessels, accounts, rng), distance(front, accounts),
            by_the_rule(front, accounts))


@functools.lru_cache(None)
def counted_before() -> dict:
    """What had been counted on Linear A."""
    path = ROOT / "reports" / "r702" / "zakros_mistag_correction.json"
    d = json.loads(path.read_text(encoding="utf-8"))["corrected"]["r695"]                  # R695's test, made again
    n, m, t1 = d["census"]["libation_families"], d["census"]["admin_families"], d["t1_counts"]
    shared = d["census"]["shared_types"]
    return {"1, words on stone and metal from the 77 places": TO_THE_PLACES,
            "words of the accounts from the 77 places": R765.linear_a()["Cretan places"],
            "2, signs of the words on stone vessels and in the accounts": round(
                on_the_scale(t1["g_obs"], t1["null_mean"], n, m)),
            "2, as printed: G, by chance, groups": [round(t1["g_obs"], 1), round(t1["null_mean"], 1), n, m],
            "3, words on stone and metal from the words of the accounts": TO_THE_ACCOUNTS,
            "3, without a plain vowel at the beginning": WITHOUT_THE_VOWEL,
            "words on stone vessels, and how many of them stand in the accounts too": [
                d["census"]["libation_only_types"] + shared, shared]}


def told(found: list) -> dict:
    """What the chains of one class say."""
    one, two, three, far = zip(*found)
    second = counted_before()["2, signs of the words on stone vessels and in the accounts"]
    as_low = lambda some, line: share((x <= line for x in some), 1)
    within = lambda x, window: window[0] <= x <= window[1]
    return {"chains": len(found), "both": share((within(a, WINDOW_1) and within(b, WINDOW_2)
                                                 for a, b in zip(one, two)), 1),
            "1 as low": as_low(one, TO_THE_PLACES), "2 as low": as_low(two, second),
            "3 as low": as_low(three, TO_THE_ACCOUNTS),
            **{f"middle of {k}": round(statistics.median(x)) for k, x in enumerate((one, two, three), 1)},
            **labels(far)}


def class_of(pairs: dict, times: int, name: str, **how) -> dict:
    """Chains of the pairs in turn. A pair gives a list for the front, a pool for the accounts and, if a part of the
    front is local, a list for it. The number "both" is given for each pair too if there are a few."""
    rng, found = random.Random(f"766/chains/{name}"), collections.defaultdict(list)
    for i in range(times):
        pair = list(pairs)[i % len(pairs)]
        front, pool, *local = pairs[pair](rng)
        if x := chain(front, pool, rng, *local, **how):
            found[pair].append(x)
    each = ", ".join(f"{pair} {told(x)['both']:.0f}" for pair, x in found.items()) if 1 < len(pairs) < 7 else ""
    return {**told([x for some in found.values() for x in some]), "both, each": each}


# ------------------------------------------------------------------------------- parts 1 to 3: the repository's lists
def knossos_as_it_stands(times: int) -> dict:
    """The one real archive, in Greek, with Greek and Cretan names. The names of persons are those of R761's list; a
    word that differs from one of them in the last sign alone is taken for another form of it."""
    lists, here = R765.linear_b(), sorted(R765.words_at("Knossos"))
    not_sure = lists["names of Knossos, the others"]
    persons = {*lists["names of Knossos, Greek beyond doubt"], *not_sure}
    greek, places = once(lists["words"]), once(lists["towns"])
    accounts = {"all words": once(here), "without the names of persons": once(others(here, persons)),
                "the names of persons alone": once(persons)}
    out = {}

    def add(which: str, name: str, front) -> None:
        words = accounts[which]
        out[f"{which} | {name}"] = {"words": len(words), **rates(lambda rng: (front(rng), words),
                                                                 f"knossos/{which}/{name}", times)}
    for which in accounts:
        add(which, "names of Cretan places", lambda rng: places)
        add(which, "Greek words, in the lengths of the places", lambda rng: as_long_as(places, greek, rng))
    add("all words", "Greek words", lambda rng: greek)
    add("all words", "Greek words cited from Homer", lambda rng: R765.in_all_ways("greek_words_cited_from_homer")[0])
    add("all words", "names of persons not surely Greek", lambda rng: once(not_sure))
    return out


def names_in_the_archives() -> dict:
    """How many of the different whole words of an archive are names by R761's lists, in per cent; a word that differs
    from a listed one in the last sign alone goes with it."""
    lists, out = R765.linear_b(), {}
    for name, greek, places in (("Knossos", "names of Knossos, Greek beyond doubt", "towns"),
                                ("Pylos", "names", "places on the tablets of Pylos")):
        left = [sorted(R765.words_at(name))]
        for some in ([*lists[greek], *lists[f"names of {name}, the others"]], lists[places], lists["words"]):
            left.append(others(left[-1], some))
        size = len(left[0])
        out[name] = {"different words": size, **{kind: round(100 * (len(a) - len(b)) / size) for kind, a, b in zip(
            ("names of persons", "names of places", "Greek words of the accounts"), left, left[1:])},
            "in none of the lists": round(100 * len(left[-1]) / size)}
    return out


def chains_from_the_repository(times: int) -> dict:
    """One language and two languages where both lists are here: living languages (words that are no nouns for the
    front; nouns and other words for the accounts, some nouns for the local names) and Linear B."""
    words = {name: (family, x["nouns"][0], x["other words"][0]) for name, (family, x) in R765.living().items()}
    enough = [name for name, x in words.items() if len(x[2]) >= 150]
    pool = lambda y: once([*words[y][1], *words[y][2]])

    def two(related: bool, local: bool = False) -> dict:
        pairs = [(x, y) for x in enough for y in words if x != y and (words[x][0] == words[y][0]) == related]

        def make(rng: random.Random) -> tuple:
            x, y = rng.choice(pairs)
            nouns = rng.sample(words[y][1], len(words[y][1]))
            n = len(nouns) // 4 if local else 0
            return words[x][2], once(nouns[n:] + words[y][2]) if n else pool(y), nouns[:n]
        return {"any": make}

    homer, places = R765.in_all_ways("greek_words_cited_from_homer")[0], once(R765.linear_b()["towns"])
    at = {name: once(R765.words_at(name)) for name in ("Knossos", "Pylos")}
    of = lambda front, some: lambda _: (front, some)
    return {"one living language": class_of({x: of(words[x][2], pool(x)) for x in enough}, times, "one living"),
            "Greek of Homer beside Linear B": class_of(
                {name: of(homer, some) for name, some in at.items()}, times // 2, "Homer"),
            "names of Cretan places beside Knossos": class_of({"": of(places, at["Knossos"])}, times // 2, "places"),
            "two related living languages": class_of(two(True), times, "related"),
            "two unrelated living languages": class_of(two(False), times, "unrelated"),
            **{f"the same for {round(100 * part)}% of the words, the rest nouns of the accounts": class_of(
                two(False, True), times, f"unrelated/{part}", foreign=part) for part in (0.67, 0.5)}}


# --------------------------------------------------------------------------------------------- part 4: the local trials
LOCAL_HEAD = """\
# Trials of R766 that need lists which are not in the repository; made by analysis/r766_one_language_or_several.py with
# --local. Known languages only. part: "archives" (64 words of a language beside made-up accounts) or "chains" (known
# lists in the place of the lists behind the three numbers). words: what stood for the words on vessels.
# accounts: what stood for the accounts. trials: how many. NEAR, OPEN, FAR: per cent of them. low, distance, high: what
# 5, 50 and 95 of 100 distances do not exceed; shared: the middle, 5 and 95 of the number of words on both sides. both:
# per cent of the chains with numbers 1 and 2 in their windows; one_as_low, two_as_low, three_as_low: with number 1 at
# 782 or less, number 2 at 1,057 or less, number 3 at 705 or less; one, two, three: the middle of each number;
# both_each: "both" for each pair, where they are few. The README of this folder names the lists."""
COLUMNS = ("part", "words", "accounts", "trials", "NEAR", "OPEN", "FAR", "low", "distance", "high", "shared", "both",
           "one_as_low", "two_as_low", "three_as_low", "one", "two", "three", "both_each")
CHAIN = ("both", "1 as low", "2 as low", "3 as low", "middle of 1", "middle of 2", "middle of 3", "both, each")
SCHOLARS, INFLECTED = "Akkadian of scholars", "Akkadian as inflected"
SUMERIAN = ("Sumerian (ePSD2)", "Sumerian (Wiktionary)")
HITTITE = ("Hittite (Wiktionary)", "Hittite (Sturtevant)")
HURRIAN = ("Hurrian (ORACC)", "Hurrian (Palaeolexicon)")
FRONTS = {SCHOLARS: "akkadian_words_1st_millennium", SUMERIAN[0]: "sumerian_words",
          SUMERIAN[1]: "sumerian_words_wiktionary", "Luwian": "luwian_words", HITTITE[0]: "hittite_words_wiktionary",
          HITTITE[1]: "hittite_words", "Hattic": "hattic_words", HURRIAN[0]: "hurrian_words_oracc",
          HURRIAN[1]: "hurrian_words_palaeolexicon"}
# {language: (its family, its words, its names)}; those with names can stand for accounts (Old Persian has too few)
LANGUAGES = {"Akkadian": ("Semitic", "akkadian_words", ("akkadian_names_of_persons",)),
             "Hittite": ("Indo-European", "hittite_words", ("names_in_hittite_texts",)),
             "Hebrew": ("Semitic", "hebrew_words", ("hebrew_names_of_persons", "hebrew_names_of_places")),
             "Lycian": ("Indo-European", "lycian_words", ("lycian_names",)),
             "Etruscan": ("Etruscan", "etruscan_words", ("etruscan_names",)),
             "Luwian": ("Indo-European", "luwian_words", ()), "Eblaite": ("Semitic", "eblaite_words", ()),
             "Old Persian": ("Indo-European", "old_persian_words", ()),
             "Sumerian": ("Sumerian", "sumerian_words", ()), "Hattic": ("Hattic", "hattic_words", ()),
             "Hurrian": ("Hurrian", "hurrian_words_oracc", ()), "Urartian": ("Hurrian", "urartian_words", ())}
ONE_LAND, SISTER = (("Sumerian", "Akkadian"), ("Hattic", "Hittite"), ("Hurrian", "Hittite")), ("Luwian", "Hittite")
FOREIGN = "a language that has left no names in the accounts"


class Local:
    """The words of a list by its name, from the repository or from the folder of the others."""

    def __init__(self, folder: Path):
        self.folder, self.known = folder, {}

    def __call__(self, *names: str, way: str = "way_k") -> list:
        if (names, way) not in self.known:
            rows = [R765.table(path) if (path := self.folder / f"{name}.tsv").is_file() else R765.rows_of(name)
                    for name in names]
            self.known[names, way] = once({r[way] for some in rows for r in some})
        return self.known[names, way]


def inflected(own: Local, rng: random.Random) -> tuple:
    """One form, as it stands in the texts, of every other headword; and the words of accounts without these."""
    forms = collections.defaultdict(list)
    for r in R765.table(own.folder / "akkadian_forms_in_the_texts.tsv"):
        forms[r["gloss"]].append(r)
    some = [rng.choice(forms[head]) for head in rng.sample(sorted(forms), len(forms) // 2)]
    gone = {r[k] for r in some for k in ("way_k", "head_k")}
    return once(r["way_k"] for r in some), [w for w in own("akkadian_words") if w not in gone]


def archives(own: Local) -> list:
    """[(the front, the accounts, how both are made)]"""
    out = []

    def add(front: str, land: str, part: float, like: str = "", way: str = "way_k", words: str = "",
            size: int = SIZE) -> None:
        kind = {0: "words alone", 1: "names alone"}.get(part, f"{round(100 * part)}% names")
        _, its_words, names = LANGUAGES[land]
        accounts = (f"{land}, {kind}" + ", words of Wiktionary" * bool(words) + f", {size} words" * (size < SIZE)
                    + ", the hooked h not written" * (way == "way_0"))

        def make(rng: random.Random) -> tuple:
            of_the_land = own(words or its_words, way=way)
            if front == INFLECTED:
                some, of_the_land = inflected(own, rng)
            else:
                some = own(FRONTS[front], way=way)
            return (as_long_as(own(FRONTS[like]), some, rng) if like else some,
                    archive(of_the_land, own(*names, way=way), rng, part, size))
        out.append((front + f", in {like}'s lengths" * bool(like), accounts, make))

    for part in (0.75, 0.5, 0.25, 0, 1):
        more_rows = part not in (0.5, 0.25)
        for front in (SCHOLARS, *(INFLECTED,) * more_rows, *SUMERIAN):
            add(front, "Akkadian", part)
        for front in HITTITE:
            add(front, "Hittite", part, like="Hattic")
        for front in ("Hattic", *HURRIAN * more_rows):
            add(front, "Hittite", part)
    for front, land in (("Luwian", "Akkadian"), ("Luwian", "Hittite"), (SCHOLARS, "Hittite"), (SUMERIAN[0], "Hittite"),
                        (HITTITE[0], "Hittite"), (HITTITE[1], "Hittite")):
        add(front, land, 0.75)
    add(HITTITE[1], "Hittite", 0.75, words="hittite_words_wiktionary")
    for front, land, like in ((SCHOLARS, "Akkadian", ""), (SUMERIAN[0], "Akkadian", ""), (SUMERIAN[1], "Akkadian", ""),
                              (HITTITE[0], "Hittite", "Hattic"), (HITTITE[1], "Hittite", "Hattic"),
                              ("Hattic", "Hittite", "")):
        add(front, land, 0.75, like, way="way_0")
        add(front, land, 0, like, size=80)

    with_names = [x for x, (_, _, names) in LANGUAGES.items() if names]
    pairs = [(x, y) for x in with_names for y in with_names if LANGUAGES[x][0] != LANGUAGES[y][0]]

    def exchanged(words: int, names: int):
        """The words, and the names, of the accounts are of the front's language (0) or of the other one (1)."""
        def make(rng: random.Random) -> tuple:
            pair = rng.choice(pairs)
            front = own(FRONTS[SCHOLARS] if pair[0] == "Akkadian" else LANGUAGES[pair[0]][1])
            return front, archive(own(LANGUAGES[pair[words]][1]), own(*LANGUAGES[pair[names]][2]), rng)
        return make

    return out + [("a language", f"accounts with {a} and {b}", exchanged(x, y)) for a, b, x, y in (
        ("its own words", "its own names", 0, 0), ("its own words", "names of another", 0, 1),
        ("words of another", "its own names", 1, 0), ("words of another", "names of another", 1, 1))]


def chains_of_ancient_lists(own: Local, times: int) -> list:
    """[(what stood on the vessels, the accounts, what the chains say)]"""
    words = lambda x: own(FRONTS[SCHOLARS] if x == "Akkadian" else LANGUAGES[x][1])
    names = lambda y: own(*LANGUAGES[y][2])

    def pair(x: str, y: str, local: bool = False, left: float = 0.0):
        """Accounts: all names of y and a third as many words; a sixth of the names is kept for the vessels if some of
        their words are local. `left`: this share of the words of the accounts are names of x."""
        def make(rng: random.Random) -> tuple:
            some, mine = rng.sample(names(y), len(names(y))), own(LANGUAGES[y][1])
            n = len(some) // 6 if local else 0
            accounts = some[n:] + rng.sample(mine, min(len(mine), (len(some) - n) // 3))
            if left:
                accounts = rng.sample(accounts, min(SIZE + 77, len(accounts)))
                accounts += rng.sample(names(x), min(len(names(x)), round(len(accounts) * left / (1 - left))))
            return words(x), list(dict.fromkeys(accounts)), some[:n]
        return make

    lands, family = [x for x, (_, _, some) in LANGUAGES.items() if some], lambda x: LANGUAGES[x][0]
    every = [(x, y) for x in LANGUAGES for y in lands if x != y and (x, y) not in (*ONE_LAND, SISTER)]
    kin, abroad = ([p for p in every if (family(p[0]) == family(p[1])) == related] for related in (True, False))
    named = lambda some, **how: {" -> ".join(p): pair(*p, **how) for p in some}
    whole, rows = "names and a third as many words", [
        ("one ancient language", {x: pair(x, x) for x in lands}, {}),
        ("two languages of one land", named(ONE_LAND), {}),
        ("two related languages of one land", named([SISTER]), {}),
        ("two related languages of different lands", named(kin), {}), (FOREIGN, named(abroad), {}),
        *((f"the same for {round(100 * part)}% of the words, the rest names of the land", named(abroad, local=True),
           {"foreign": part}) for part in (0.9, 0.8, 0.67, 0.5, 0.33))]
    return [(name, whole, class_of(some, times, name, **how)) for name, some, how in rows] + [
        ("a language of another land", f"with {round(100 * left)}% names of that language", class_of(
            named([p for p in abroad if p[0] in lands], left=left), times // 2, f"left/{left}"))
        for left in (0.05, 0.1, 0.25)]


def local_rows(folder: Path, times: int, chains: int) -> list:
    own, out = Local(folder), []
    label = lambda x: [x[k] for k in ("NEAR", "OPEN", "FAR")]
    for front, accounts, make in archives(own):
        x = rates(make, f"archives/{front}/{accounts}", times)
        out.append(["archives", front, accounts, x["trials"], *label(x), *x["distance"],
                    "{1} ({0} to {2})".format(*x["words on both sides"]), *[""] * len(CHAIN)])
    for front, accounts, x in chains_of_ancient_lists(own, chains):
        out.append(["chains", front, accounts, x["chains"], *label(x), *[""] * 4, *(x[k] for k in CHAIN)])
    return out


def local_trials() -> dict:
    """What the table says, for the report."""
    out = collections.defaultdict(dict)
    number = lambda x: float(x) if "." in x else int(x)
    for r in R765.table(LOCAL_TSV):
        label = {k: int(r[k]) for k in ("NEAR", "OPEN", "FAR")}
        if r["part"] == "archives":
            out["archives"][f"{r['accounts']} | {r['words']}"] = {
                "trials": int(r["trials"]), **label, "distance": [int(r[k]) for k in ("low", "distance", "high")],
                "words on both sides": r["shared"]}
        else:
            name = f"{r['words']}, {r['accounts']}" if r["accounts"].startswith("with ") else r["words"]
            out["chains"][name] = {"chains": int(r["trials"]), **{
                k: number(r[c]) for k, c in zip(CHAIN[:-1], COLUMNS[11:])}, **label, CHAIN[-1]: r[COLUMNS[-1]]}
    return dict(out)


# ---------------------------------------------------------------------------------------------------------- the report
def build(times: int = TRIALS, chains: int = CHAINS) -> dict:
    return {"round": "r766", "post_hoc": True, "counted before": counted_before(),
            "knossos as it stands": knossos_as_it_stands(times), "names in the archives": names_in_the_archives(),
            "chains from the repository": chains_from_the_repository(chains), "local trials": local_trials()}


def text(d: dict) -> str:
    out = ["R766 -- ONE LANGUAGE OR SEVERAL? WORDS ON VESSELS BESIDE THE WORDS OF THE ACCOUNTS (post hoc; nothing new "
           "is counted on Linear A)",
           "accounts | the words beside them: per cent of the trials NEAR, OPEN, FAR; of the distance and of the "
           "number of words on both sides what 5, 50 and 95 of 100 trials do not exceed",
           "chains: per cent with numbers 1 and 2 in their windows, with number 1 at 782 or less, 2 at 1,057 or less, "
           "3 at 705 or less; the middle of each; NEAR, OPEN, FAR", ""]
    for part, x in d.items():
        if isinstance(x, dict):
            out += [*R765.lines(part.upper(), x), ""]
    return "\n".join(out)


def main(argv: list) -> None:
    if "--local" in argv:
        rows = local_rows(R765.folder_named_by("LINA_R765_LISTS", "the lists that are not in the repository"),
                          TRIALS, CHAINS)
        R765.write(LOCAL_TSV, "\n".join([LOCAL_HEAD, *("\t".join(map(str, r)) for r in (COLUMNS, *rows))]) + "\n")
    else:
        d = json.loads(json.dumps(build(), ensure_ascii=False))
        R765.write(OUT_JSON, json.dumps(d, ensure_ascii=False, indent=1) + "\n")
        R765.write(OUT_RESULTS, text(d))
        print(text(d))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
