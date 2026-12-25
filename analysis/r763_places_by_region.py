"""
R763 -- ARE THE CRETAN PLACES ON THE TABLETS OF KNOSSOS OF A CRETAN MAKE? (post hoc; nothing is counted on Linear A)
====================================================================================================================

Why. R761 found the words of Linear A's accounts built like the names of 77 Cretan places on the tablets of Knossos.
Is that make Cretan, or that of old names of places all round the Aegean? A count of Linear A's words against the later
names of eight groups of regions was designed, tried on known cases and given up: at Linear A's size it would find the
right answer too seldom, and most of its outcome follows from R761 already (part 10). So the words of Linear A have not
been held against these names, and this program does not read them; it uses their number and their lengths. What the
trials say of the places on the tablets is counted here. Section 60 of docs/REEVALUATION_2026_09.md tells the rest.

WHAT IS READ. From reports/r761/: 79 places of Crete on the tablets of Knossos (77 count), 122 places on those of Pylos,
466 Greek words of the accounts, 530 names of persons at Knossos that are not surely Greek. From reports/r763/
(its README says where each table comes from): the later names of places by region, spelled as a scribe of Linear B
would (r763_lists_by_region.py made them); the names taken out as plainly Greek; the places known from tablets and from
later writing; the places of Pylos that are plainly Greek by a reviewer's eye; other languages.

WHAT IS COUNTED. R761's distance: consonants and vowels of the first sign and of the inner signs, the last sign left
out; 0 for two halves of one list. One thing is new: what the Greek alphabet has no letter for is folded in every list.
w and j count as plain vowels (wi-na-to, Inatos), q as t before e and i and else as p (qa-ra-i-so, Praisos). This was
added after a first count without it had failed, when both archives had been seen; part 2 has the count without it.
p, for "nearer to Crete than to the mainland": the names of the two later lists are dealt anew between them, their sizes
kept; p is the share of deals in which the first list is nearer than the second by as much as it is, or more.

THE PARTS
 1 known_cases     the lists of the tablets against the eight groups, and their own region against each other one
 2 choices         no folding; consonants alone, vowels alone; a with e, t with d
 3 features        how often e, d- and t- occur
 4 later_dialect   if every eta of the mainland's names were an old a
 5 suffixes        the names in -nth-, -ss-, -tt-
 6 greek_or_not    names that count against those taken out as Greek; the places of Pylos in two parts
 7 look_alikes     without names that may be the same place in another spelling
 8 areas           neighbouring names, as many as Crete has
 9 drawn_again     how loose the difference is
10 for_linear_a    made-up lists of Linear A's size: how often would the count find what they are?
11 languages       other languages in the place of a list of the tablets (from the table languages.tsv)

Usage: r763_places_by_region.py                 some minutes; writes reports/r763/places_by_region.json and
                                                analysis/r763_places_by_region_results.txt
       r763_places_by_region.py --languages     makes reports/r763/languages.tsv; needs LINA_NORTHEURALEX, the
                                                folder with the three tables of NorthEuraLex 0.9 that R761 names
Standard library only.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import os
import random
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r763"
OUT_JSON, LANGUAGES_TSV = FOLDER / "places_by_region.json", FOLDER / "languages.tsv"
OUT_RESULTS = ROOT / "analysis" / "r763_places_by_region_results.txt"
DEALS, LISTS = 10000, 200                                          # deals for one distance; made-up lists of one kind


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R761 = _load("r763_r761", "analysis/r761_words_and_towns.py")      # the lists of the tablets, the sounds, the misfit
ROW, BLOCKS, WIDTH = {c: i for i, c in enumerate(R761.ROWS)}, R761.BLOCKS, R761.BLOCKS[-1][1]
A, E, I = (R761.VOWELS[v] for v in "aei")
CRETE, MAINLAND, ISLANDS = "Crete", "mainland of Greece", "Aegean islands"
WEST, SOUTH_WEST = "west coast of Asia Minor", "south-west of Asia Minor"
PLACES, NOT_LATER = "places of Crete at Knossos", "places without a later counterpart"
PERSONS, PYLOS = "names of persons at Knossos, not surely Greek", "places of Pylos"
GREEK = "Greek words of the accounts"
HOME = {PLACES: CRETE, NOT_LATER: CRETE, PERSONS: CRETE, PYLOS: MAINLAND, GREEK: MAINLAND}
SUFFIX = re.compile(r"(nth|ss|tt)[aeiouy]+[sn]?$|ns$")                 # -nth-, -ss-, -tt- before the ending; Tiryns
# those of them in which the e before the suffix is an eta, by the reviewer's knowledge of the Greek forms
ETA = set("ardettos bessa brilessos galessos gargettos hyettos hymettos kettos lessa lykabettos marpessa mykalessos "
          "sphettos sypalettos teumessos".split())


def table(name: str) -> list:
    return R761.table(FOLDER / name)


# ------------------------------------------------------------------------------------------------------------ the count
def fold(consonant: int, vowel: int) -> int:
    if consonant in (ROW["w"], ROW["j"]):
        return ROW[""]
    if consonant == ROW["q"]:
        return ROW["t"] if vowel in (E, I) else ROW["p"]
    return consonant


def cells(word: str, folded: bool = True, one_row: str = "") -> list:
    """The places of a word in R761's four tables, for each sign but the last. one_row: 'ae' counts e as a, 'td' d as
    t."""
    out = []
    for i, sign in enumerate(word.split("-")[:-1]):
        sound = R761.sound(sign)
        if sound:
            c, v = sound
            c = fold(c, v) if folded else c
            c = ROW["t"] if "td" in one_row and c == ROW["d"] else c
            v = A if "ae" in one_row and v == E else v
            out += [c + 13 * (i > 0), 26 + v + 4 * (i > 0)]
    return out


def packed(places) -> int:
    """A word as one large number with 16 bits for each of the 34 places, so that a list is added up in one step."""
    return sum(1 << 16 * k for k in places)


def counts(total: int) -> tuple:
    return struct.unpack(f"<{WIDTH}H", total.to_bytes(2 * WIDTH, "little"))


def counted(words, **how) -> list:
    return [packed(x) for x in (cells(w, **how) for w in words) if x]


def misfit(one: int, other: int, blocks: tuple = BLOCKS) -> float:
    return R761.misfit(counts(one), counts(other), blocks)


def scale(n: int, m: int) -> float:
    return 1000 * (1 / n + 1 / m)


def distance(one: list, other: list, rng: random.Random, deals: int, blocks: tuple = BLOCKS) -> float:
    """R761's distance: how much worse one set of shares fits both lists than it does if their words are dealt anew."""
    a, b = sorted((one, other), key=len)
    both, total = a + b, sum(a) + sum(b)
    chance = sum(misfit(x, total - x, blocks) for x in (sum(rng.sample(both, len(a))) for _ in range(deals))) / deals
    return scale(len(a), len(b)) * (misfit(sum(a), sum(b), blocks) - chance)


def p_nearer(some: list, one: list, other: list, rng: random.Random, deals: int, blocks: tuple = BLOCKS) -> float:
    """How often `some` lies nearer to the first list than to the second by as much as it does, or more, if the names of
    the two are dealt anew between them."""
    x, both, total, small = sum(some), one + other, sum(one) + sum(other), min(len(one), len(other))

    def lead(first: int) -> float:
        return (scale(len(some), len(other)) * misfit(x, total - first, blocks)
                - scale(len(some), len(one)) * misfit(x, first, blocks))

    real, more = lead(sum(one)) - 1e-9, 0
    for _ in range(deals):
        dealt = sum(rng.sample(both, small))
        more += lead(dealt if small == len(one) else total - dealt) >= real
    return (1 + more) / (1 + deals)


def between(some: list, crete: list, mainland: list, rng: random.Random, deals: int, blocks: tuple = BLOCKS) -> dict:
    """The distances to later Crete and to the mainland, which of the two is nearer, and p for that."""
    far = {g: distance(some, x, rng, deals, blocks) for g, x in ((CRETE, crete), (MAINLAND, mainland))}
    pair = (crete, mainland) if far[CRETE] < far[MAINLAND] else (mainland, crete)
    return {"names": len(some), **{g: round(d) for g, d in far.items()}, "nearer": min(far, key=far.get),
            "p": round(p_nearer(some, *pair, rng, deals, blocks), 4)}


# ------------------------------------------------------------------------------------------------------------ the lists
def front(word: str):
    """What makes two names one: all signs but the last; of two signs both."""
    return tuple(word.split("-")[:-1]) if word.count("-") > 1 else word


def once(words) -> list:
    out = {}
    for w in words:
        out.setdefault(front(w), w)
    return list(out.values())


def later_names() -> tuple:
    """({group: its names as written, one of each front}, all rows of the table, each with its group)"""
    group = {r["region"]: r["group"] for r in table("regions.tsv")}
    rows = [{**r, "group": group[r["region"]]} for r in table("lists_by_region.tsv")]
    order = dict.fromkeys([CRETE, MAINLAND, WEST, SOUTH_WEST, ISLANDS, *filter(None, group.values())])
    return {g: once(r["written"] for r in rows if r["group"] == g) for g in order}, rows


def tablets(later: dict) -> dict:
    """The lists of the tablets. A place has a later counterpart if pairs.tsv names one, or if a later Cretan name has
    the same signs but the last."""
    lists, known = R761.linear_b(), {r["tablet"] for r in table("pairs.tsv")}
    fronts = {front(w) for w in later[CRETE]}
    some = {PLACES: lists["towns"], PERSONS: lists["names of Knossos, the others"], GREEK: lists["words"],
            NOT_LATER: [w for w in lists["towns"] if w not in known and front(w) not in fronts],
            PYLOS: lists["places on the tablets of Pylos"]}
    return {k: [w for w in some[k] if cells(w)] for k in HOME}


# --------------------------------------------------------------------------------------------------------- parts 1 to 3
def known_cases(lists: dict, later: dict, rng: random.Random, deals: int) -> dict:
    """The distances to the eight groups; and p for "nearer to its own region than to this group", Crete for the lists
    of Knossos and the mainland for the others. (The two pairs that the paper names have ten times as many deals.)"""
    names, out = {g: counted(w) for g, w in later.items()}, {}
    for k, words in lists.items():
        some, home = counted(words), HOME[k]
        finer = lambda g: 10 if k in (PLACES, NOT_LATER) and g in (MAINLAND, WEST) else 1
        out[k] = {"names": len(some), "distance": {g: round(distance(some, x, rng, deals)) for g, x in names.items()},
                  f"p, rather {home} than": {g: round(p_nearer(some, names[home], x, rng, deals * finer(g)), 4)
                                             for g, x in names.items() if g != home}}
    return out


CHOICES = {"w, j and q not folded": ({"folded": False}, BLOCKS), "consonants alone": ({}, BLOCKS[:2]),
           "vowels alone": ({}, BLOCKS[2:]), "a and e in one row": ({"one_row": "ae"}, BLOCKS),
           "t and d in one row": ({"one_row": "td"}, BLOCKS),
           "a and e in one row, t and d in one row": ({"one_row": "ae td"}, BLOCKS)}


def choices(lists: dict, later: dict, rng: random.Random, deals: int) -> dict:
    out = {}
    for name, (how, blocks) in CHOICES.items():
        names = {g: counted(later[g], **how) for g in (CRETE, MAINLAND, WEST, SOUTH_WEST)}
        for k in (PLACES, NOT_LATER):
            some = counted(lists[k], **how)
            out[f"{name}; {k}"] = {
                **between(some, names[CRETE], names[MAINLAND], rng, deals, blocks),
                **{g: round(distance(some, names[g], rng, deals, blocks)) for g in (WEST, SOUTH_WEST)}}
    return out


def features(lists: dict, later: dict) -> dict:
    """Per cent of e among the vowels of first and of inner signs, and of names that begin with d and with t."""
    out = {}
    for k, words in (*lists.items(), *((f"later names, {g}", w) for g, w in later.items())):
        x = counts(sum(counted(words)))
        share = lambda place, block: round(100 * x[place] / sum(x[slice(*BLOCKS[block])]))
        out[k] = {"e": [share(26 + E, 2), share(30 + E, 3)], "d-": share(ROW["d"], 0), "t-": share(ROW["t"], 0)}
    return out


# --------------------------------------------------------------------------------------------------------- parts 4 to 7
def etas(rows: list) -> list:
    """[those that are an eta, all] for the e of first and of inner signs, in the names whose Greek form is known"""
    found = [[0, 0], [0, 0]]
    for r in rows:
        if r["greek"]:
            for i, (a, b) in enumerate(zip(r["written"].split("-")[:-1], r["eta_as_a"].split("-"))):
                if a.endswith("e"):
                    found[i > 0][0] += a != b
                    found[i > 0][1] += 1
    return found


def with_a(row: dict, found: list, rng: random.Random) -> str:
    """A name with a for eta. Where its Greek form is known this is in the table; else each e (but for the last sign)
    becomes an a as often as an e is an eta in the names whose form is known."""
    if row["greek"]:
        return row["eta_as_a"]
    *signs, last = row["written"].split("-")
    return "-".join([s[:-1] + "a" if s.endswith("e") and rng.random() < found[i > 0][0] / found[i > 0][1] else s
                     for i, s in enumerate(signs)] + [last])


def later_dialect(lists: dict, later: dict, rows: list, rng: random.Random, deals: int, times: int = 10) -> dict:
    """In the dialect of Athens, which most writers follow, an old long a is mostly an eta, and that is an e here. The
    extreme case: every eta of the mainland's names was an a; drawn `times` times."""
    mine = [r for r in rows if r["group"] == MAINLAND]
    found, crete = etas(mine), counted(later[CRETE])
    drawn = [counted(once(with_a(r, found, rng) for r in mine)) for _ in range(times)]
    out = {"names_with_a_greek_form": sum(bool(r["greek"]) for r in mine), "eta_among_e": found}
    for k in (PLACES, NOT_LATER):
        some = counted(lists[k])
        out[k] = {MAINLAND: round(sum(distance(some, x, rng, deals // times) for x in drawn) / times),
                  "p": round(sum(p_nearer(some, crete, x, rng, deals // times) for x in drawn) / times, 4)}
    return out


def suffixes(lists: dict, later: dict, rows: list, rng: random.Random, deals: int) -> dict:
    """The names of the mainland and the islands in -nth-, -ss- and -tt-, long held to be older than Greek: as they are
    written, and with a for the e before the suffix where it is an eta (Hymettos, Brilessos; compare Parnassos)."""
    mine, crete = [r for r in rows if r["group"] in (MAINLAND, ISLANDS)], counted(later[CRETE])
    some = [r for r in mine if SUFFIX.search(r["name"])]
    read = lambda r: re.sub(r"e-(\w+)$", r"a-\1", r["written"]) if r["name"] in ETA else r["written"]
    written, others = (counted(once(r["written"] for r in x)) for x in (some, [r for r in mine if r not in some]))
    out = {"names": len(written), "with_an_eta": sum(r["name"] in ETA for r in some),
           "to_the_other_names_there": round(distance(written, others, rng, deals))}
    for name, x in (("as written", written), ("with a for the eta", counted(once(map(read, some))))):
        out[name] = {k: {"distance": round(distance(counted(lists[k]), x, rng, deals)),
                         "p": round(p_nearer(counted(lists[k]), crete, x, rng, deals), 4)}
                     for k in (PLACES, NOT_LATER)}
    return out


def greek_or_not(lists: dict, later: dict, rng: random.Random, deals: int) -> dict:
    group, taken = {r["region"]: r["group"] for r in table("regions.tsv")}, collections.defaultdict(list)
    for r in table("taken_out.tsv"):
        if r["language"] == "Greek" and "-" in r["written"]:
            taken[group[r["region"]]].append(r["written"])
    greek = {r["place"] for r in table("places_of_pylos.tsv") if r["plainly_greek"]}
    names, out = {g: counted(later[g]) for g in (CRETE, MAINLAND)}, {}
    for g, x in names.items():
        gone = counted(once(taken[g]))
        out[f"{g}: names that count, and names taken out as Greek"] = {
            "names": [len(x), len(gone)], "distance": round(distance(x, gone, rng, deals))}
    for name, some in (("plainly Greek", [w for w in lists[PYLOS] if w in greek]),
                       ("the others", [w for w in lists[PYLOS] if w not in greek])):
        out[f"{PYLOS}, {name}"] = between(counted(some), names[CRETE], names[MAINLAND], rng, deals)
    return out


def alike(one: str, other: str) -> bool:
    """Whether two names may be one in two spellings: of their folded signs but the last, one is another, missing or
    added; in a name of three signs or two only the vowel of one sign may differ. (Another vowel is half a change.)"""
    signs = lambda word: [(fold(*s), s[1]) if (s := R761.sound(x)) else (x, None) for x in word.split("-")[:-1]]
    a, b = signs(one), signs(other)
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        above, row = row, [i]
        for j, y in enumerate(b, 1):
            row.append(min(above[j] + 1, row[-1] + 1, above[j - 1] + (0 if x == y else 0.5 if x[0] == y[0] else 1)))
    return row[-1] <= (0.5 if min(len(a), len(b)) < 3 else 1)


def look_alikes(lists: dict, later: dict, rng: random.Random, deals: int) -> dict:
    """Without the places that have a look-alike in later Crete, and without all later names that look like a place."""
    left = [w for w in lists[NOT_LATER] if not any(alike(w, x) for x in later[CRETE])]
    names = {g: [x for x in later[g] if not any(alike(w, x) for w in lists[NOT_LATER])] for g in (CRETE, MAINLAND)}
    return {**between(counted(left), counted(names[CRETE]), counted(names[MAINLAND]), rng, deals),
            "later_names_left": {g: len(x) for g, x in names.items()}}


# -------------------------------------------------------------------------------------------------------- parts 8 and 9
def halved(some: list, most: int = 200) -> list:
    """Areas that do not overlap: the names are cut into halves along the longer side until no part has more than
    that."""
    if len(some) <= most:
        return [some]
    span = {k: max(r[k] for r in some) - min(r[k] for r in some) for k in ("north", "east")}
    some = sorted(some, key=lambda r: r[max(span, key=span.get)])
    return halved(some[:len(some) // 2], most) + halved(some[len(some) // 2:], most)


def areas(lists: dict, later: dict, rows: list, rng: random.Random, deals: int) -> dict:
    """The names of one area are alike among themselves, so that single names dealt anew say too little about chance. So
    round every place outside Crete that has coordinates the nearest names are taken, as many as Crete has: does such an
    area come as near to the places at Knossos as Crete does? And do areas that do not overlap? (These are held against
    the Cretan names that have coordinates.)"""
    here = [{**r, "front": front(r["written"]), "north": float(r["lat"]), "east": 0.79 * float(r["long"]),
             "n": packed(cells(r["written"]))} for r in rows if r["lat"]]              # 0.79: the cosine of 38 degrees
    outside, size = [r for r in here if r["group"] != CRETE], len(later[CRETE])
    names = lambda some: list({r["front"]: r["n"] for r in some}.values())                        # one of each front
    far_from = lambda c: lambda r: (r["north"] - c["north"]) ** 2 + (r["east"] - c["east"]) ** 2
    sums = [sum(names(sorted(outside, key=far_from(c)))[:size]) for c in outside]
    pool, apart, crete = names(outside), halved(outside), names(r for r in here if r["group"] == CRETE)
    where = lambda some: dict(collections.Counter(r["region"] for r in some).most_common())

    def by_chance(some: list, n: int) -> float:
        """The misfit of `some` and n names if they are of one make: names drawn from all regions, and dealt anew."""
        found = 0.0
        for _ in range(deals):
            both = some + rng.sample(pool, n)
            dealt = sum(rng.sample(both, len(some)))
            found += misfit(dealt, sum(both) - dealt)
        return found / deals

    out = {"areas": len(sums), "names_in_each": size, "separate_areas": len(apart),
           "names_in_these": [min(len(names(x)) for x in apart), max(len(names(x)) for x in apart)]}
    for k in (PLACES, NOT_LATER):
        some = counted(lists[k])
        chance = by_chance(some, size)
        far = [(scale(len(some), size) * (misfit(sum(some), x) - chance), r) for x, r in zip(sums, outside)]
        nearest = min(far, key=lambda x: x[0])
        to_crete = distance(some, counted(later[CRETE]), rng, deals)
        by_part = [distance(some, names(x), rng, deals) for x in apart]
        best = min(range(len(apart)), key=by_part.__getitem__)
        n = len(names(apart[best]))                              # as many names from all regions: how often as near?
        line = by_part[best] / scale(len(some), n) + by_chance(some, n)
        as_near = sum(misfit(sum(some), sum(rng.sample(pool, n))) <= line for _ in range(4 * deals)) / (4 * deals)
        out[k] = {"later_crete": round(to_crete), "areas_as_near": where(r for d, r in far if d <= to_crete),
                  "nearest": [round(nearest[0]), f"{nearest[1]['name']}, {nearest[1]['region']}"],
                  "nearest_on_the_mainland": round(min(d for d, r in far if r["group"] == MAINLAND)),
                  "cretan_names_with_coordinates": [len(crete), round(distance(some, crete, rng, deals))],
                  "separate": sorted(map(round, by_part)), "the_nearest_of_these": where(apart[best]),
                  "chance_of_one_in_16_as_near": round(1 - (1 - as_near) ** len(apart), 2)}
    return out


def drawn_again(lists: dict, later: dict, rng: random.Random, deals: int, times: int) -> dict:
    """How much farther the mainland is than Crete, and the middle 95 of 100 of this difference if the places and the
    two later lists are drawn again from themselves (what the drawing adds by itself is taken off)."""
    crete, mainland, out = counted(later[CRETE]), counted(later[MAINLAND]), {}
    for k in (PLACES, NOT_LATER):
        some, found = counted(lists[k]), []
        for _ in range(times):
            a, b, c = (sum(rng.choices(x, k=len(x))) for x in (some, crete, mainland))
            found.append(scale(len(some), len(mainland)) * misfit(a, c) - scale(len(some), len(crete)) * misfit(a, b))
        real = distance(some, mainland, rng, deals) - distance(some, crete, rng, deals)
        ends = [sorted(found)[round(q * (times - 1))] - sum(found) / times for q in (0.025, 0.975)]
        out[k] = {"difference": round(real), "middle_95": [round(real + x) for x in ends]}
    return out


# -------------------------------------------------------------------------------------------------------------- part 10
def label(some: list, names: dict, rng: random.Random, deals: int = 300, fine: int = 40) -> str:
    """The rule of the count that was given up: the nearer one of Crete and the mainland, if p < 0.05, if it lies at 600
    or less (R761's line for one kind), and if none of the six other groups is nearer; else NOT_DECIDED."""
    far = {g: distance(some, names[g], rng, fine) for g in (CRETE, MAINLAND)}
    one, other = sorted(far, key=far.get)
    if (far[one] <= R761.NEAR and p_nearer(some, names[one], names[other], rng, deals) < 0.05
            and all(distance(some, x, rng, fine) >= far[one] for g, x in names.items() if g not in far)):
        return one
    return "NOT_DECIDED"


def allowed(count: tuple, weight: int, mean: list, rng: random.Random) -> list:
    """Shares that a list with these counts allows, from a Dirichlet distribution round them. `weight` says how much the
    mean of the eight groups counts beside them: 160 for the later lists, 60 for those of the tablets, as the design had
    fitted them."""
    out = []
    for i, j in BLOCKS:
        some = [rng.gammavariate(count[k] + weight * mean[k], 1) for k in range(i, j)]
        out += [x / sum(some) for x in some]
    return out


def made_up(shares: list, rng: random.Random) -> list:
    """Words with these shares, as many and as long as Linear A's."""
    inner = [n - 2 for n, words in R761.LENGTHS.items() for _ in range(words)]
    draw = lambda block, k: rng.choices(range(*BLOCKS[block]), shares[slice(*BLOCKS[block])], k=k)
    signs = zip(draw(1, sum(inner)), draw(3, sum(inner)))
    return [packed([c, v, *(x for _ in range(n) for x in next(signs))])
            for c, v, n in zip(draw(0, len(inner)), draw(2, len(inner)), inner)]


def for_linear_a(lists: dict, later: dict, rng: random.Random, times: int) -> dict:
    """Made-up lists of the make of later Crete or of the mainland: as it stands, and moved as a list of names of the
    tablets lies beside the later names of its own region. How many of 100 get the right label, and how many the wrong
    one? Then lists of the make of the 77 places themselves that lie as near to these as R761 found Linear A's words
    (37; here 100 or less): how many are nearer to Crete, and how many get the label?"""
    names, places, out = {g: counted(w) for g, w in later.items()}, counted(lists[PLACES]), {}
    total = {g: counts(sum(x)) for g, x in names.items()}
    share = lambda x: [(x[k] + 0.25) / (sum(x[i:j]) + (j - i) / 4) for i, j in BLOCKS for k in range(i, j)]
    mean = [sum(x) / len(total) for x in zip(*map(share, total.values()))]
    persons = "Greek names of persons at Pylos"
    moves = {k: (counts(sum(counted(some))), home) for k, some, home in (
        *((k, lists[k], HOME[k]) for k in (PLACES, NOT_LATER, PYLOS)), (persons, R761.linear_b()["names"], MAINLAND))}

    def one_list(make: str, like: str | None) -> list:
        shares = allowed(total[make], 160, mean, rng)
        if like:
            count, home = moves[like]
            here, there = allowed(count, 60, mean, rng), allowed(total[home], 160, mean, rng)
            shares = [s * a / max(b, 1e-4) for s, a, b in zip(shares, here, there)]
        return made_up(shares, rng)

    for make, wrong in ((CRETE, MAINLAND), (MAINLAND, CRETE)):
        for like in (None, *moves):
            found = collections.Counter(label(one_list(make, like), names, rng) for _ in range(times))
            out[f"{make}: " + (f"moved like the {like}" if like else "as it stands")] = {
                "right": round(100 * found[make] / times), "wrong": round(100 * found[wrong] / times)}
    near = []
    while len(near) < times:
        some = made_up(allowed(moves[PLACES][0], 60, mean, rng), rng)
        if distance(some, places, rng, 40) <= 100:
            crete, mainland = (distance(some, names[g], rng, 40) for g in (CRETE, MAINLAND))
            near.append((crete < mainland, label(some, names, rng)))
    out["the 77 places: as near to them as Linear A's words"] = {
        "nearer to Crete": round(100 * sum(a for a, _ in near) / times),
        "right": round(100 * sum(b == CRETE for _, b in near) / times)}
    return {"words": sum(R761.LENGTHS.values()), "lists_of_each_kind": times, **out}


# -------------------------------------------------------------------------------------------------------------- part 11
LANGUAGES_HEAD = """# Words of other languages held against the later names of places (R763): R761's distance, folded,
# to each group of regions, and the label that the count would give them. As many and as long words as Linear A has,
# from the word lists of NorthEuraLex 0.9 (J. Dellert and others, CC BY 4.0), in Linear B's spelling as in R761. Made
# by analysis/r763_places_by_region.py --languages."""


def make_languages(folder: Path) -> str:
    """The nouns and the other words of every language with 150 of each: the table languages.tsv."""
    later, rng = later_names()[0], random.Random("763/languages")
    names = {g: counted(w) for g, w in later.items()}
    rows = [["language", "words", "number", *names, "label"]]
    for x in R761.languages(folder).values():
        if min(len(x["nouns"]), len(x["others"])) >= 150:
            for kind in ("nouns", "others"):
                some = counted(R761.drawn(x[kind], R761.LENGTHS, rng))
                far = [str(round(distance(some, y, rng, 200))) for y in names.values()]
                rows.append([x["name"], kind, str(len(some)), *far, label(some, names, rng, 1000, 200)])
    return "\n".join([LANGUAGES_HEAD, *map("\t".join, rows)]) + "\n"


def languages(later: dict) -> dict:
    rows = table("languages.tsv")
    of = lambda name, words: next({g: int(r[g]) for g in later} for r in rows
                                  if (r["language"], r["words"]) == (name, words))
    others = sorted((int(r[CRETE]), r["language"], r["words"]) for r in rows if r["language"] != "Modern Greek")
    hebrew = sorted(of("Modern Hebrew", "nouns").items(), key=lambda x: x[1])
    return {"lists": len(rows), "languages": len({r["language"] for r in rows}),
            "labelled": {g: [f"{r['language']}, {r['words']}" for r in rows if r["label"] == g]
                         for g in (CRETE, MAINLAND)},
            "modern_greek_nouns_to_crete": of("Modern Greek", "nouns")[CRETE],
            "the_nearest_of_the_others_to_crete": others[0], "modern_hebrew_nouns_nearest_to": dict(hebrew[:2])}


# ----------------------------------------------------------------------------------------------------------- the report
def build(deals: int = DEALS, made: int = LISTS) -> dict:
    later, rows = later_names()
    lists, rng = tablets(later), lambda part: random.Random(f"763/{part}")
    return {"round": "r763", "post_hoc": True,
            "later_names": {"all": len(rows), **{g: len(w) for g, w in later.items()}},
            "known_cases": known_cases(lists, later, rng("known cases"), deals),
            "choices": choices(lists, later, rng("choices"), deals),
            "features": features(lists, later),
            "later_dialect": later_dialect(lists, later, rows, rng("dialect"), deals),
            "suffixes": suffixes(lists, later, rows, rng("suffixes"), deals),
            "greek_or_not": greek_or_not(lists, later, rng("greek"), deals),
            "look_alikes": look_alikes(lists, later, rng("look-alikes"), deals),
            "areas": areas(lists, later, rows, rng("areas"), deals // 2),
            "drawn_again": drawn_again(lists, later, rng("drawn again"), deals, deals // 2),
            "for_linear_a": for_linear_a(lists, later, rng("made up"), made),
            "languages": languages(later)}


def text(d: dict) -> str:
    out = ["R763 -- ARE THE CRETAN PLACES ON THE TABLETS OF KNOSSOS OF A CRETAN MAKE? (post hoc; nothing is counted on "
           "Linear A)", ""]
    for part, values in d.items():
        if isinstance(values, dict):
            out.append(part.upper().replace("_", " "))
            out += [f"   {k}: {json.dumps(v, ensure_ascii=False)}" for k, v in values.items()] + [""]
    return "\n".join(out)


def main(argv: list) -> None:
    if "--languages" in argv:
        folder = os.environ.get("LINA_NORTHEURALEX")
        if not folder:
            raise SystemExit("R763: nothing was made. LINA_NORTHEURALEX has to name the folder with forms.csv, "
                             "languages.csv and parameters.csv of NorthEuraLex 0.9.")
        LANGUAGES_TSV.write_text(make_languages(Path(folder)), encoding="utf-8", newline="\n")
        return
    d = json.loads(json.dumps(build()))
    OUT_JSON.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text(text(d), encoding="utf-8", newline="\n")
    print(text(d))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
