"""
R791 -- DOES THE RARE i AND u BEFORE A VOWEL SPEAK AGAINST A LANGUAGE? IT CANNOT BE TOLD (post hoc, known languages)
====================================================================================================================

In Linear A's words i or u hardly ever stands before another vowel (ti-ja, ti-a, ku-wa). Can that speak against one of
the languages proposed for it? Tried on known languages. NO OLD ONE BUT GREEK IS COUNTED: the others stay unseen.

THE COUNT. R775's words: every different word once, of words that differ in the last sign alone what they share. A
PLACE is a sign with a consonant and i or u that has a sign of known sound behind it; a HIT, if that sign is a plain
vowel or begins with j (after i) or w (after u), and has another vowel: ti-ja, ti-a, ku-wa; not ti-i, ti-wa.
  as written   every sign has the sound that it has in Linear B, RA2 that of RA
  worst case   every sign that can hide such a sequence does. One place and one hit of i: RA2 (rja), TA2, PA3, PU2, the
               row of z; of u: the row of q, NWA, *82, *86. (ZU and QI stay places by their own vowel, too.)
  finer        i only after consonants with few such signs (not r, p, k, d), u not after k; the rows of z, q no hits
  written out  for known lists: as written, but tja as ti-ja and kwa as ku-wa

THE RULE that was tried: a language is struck out if its list has T or more hits of 100 places. It is wrong if another
list of it, as long as Linear A's, is as low as Linear A: errors(). How would a scribe of Linear A have written it? WAYS
has four answers. And a line drawn for a habit that was picked for being odd is wrong more often than it says: choice().

Usage: r791_rare_i_and_u.py               from the repository's own files and reports/r791/known_cases.json
       r791_rare_i_and_u.py --known-case  counts the known lists first (five minutes; LINA_R791_LISTS: reports/r791/)
"""
from __future__ import annotations

import collections
import functools
import importlib.util
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FOLDER, OUT_RESULTS = ROOT / "reports" / "r791", ROOT / "analysis" / "r791_rare_i_and_u_results.txt"
OUT_JSON, KNOWN_JSON = FOLDER / "rare_i_and_u.json", FOLDER / "known_cases.json"
_spec = importlib.util.spec_from_file_location("r775_for_r791", ROOT / "analysis" / "r775_sounds_inside.py")
R775 = sys.modules[_spec.name] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R775)
SEED, LINES, DRAWS, LEAST = 791, (30, 40, 50, 60, 70), 5, 40
OLD = ("Latin", "Old High German")                              # the local file has them too; they are not counted
NAMES, PLACES = "names at Knossos, not surely Greek", "77 Cretan places"
WAYS = {"scribe of Linear B": "as Linear B's scribes wrote",    # a stop before a consonant takes the next vowel; v is w
        "b": "v as w",                                                     # a consonant before another one is left out
        "a": "v a consonant",                                                                # the same but for the v
        "c": "no h"}                                       # the same, and an h between two vowels does not part them
SPELLED, CHOICE, AS_A = "spelled otherwise", "the choice of the habit", {"as in a": "as above, v a consonant"}
# signs with a j (~) or w (^) behind the consonant; those for rja, tja, nwa, which both scripts can write with two signs
HIDES = {"ra2": "ra~", "ta2": "ta~", "pa3": "pa~", "pu2": "pu~", "ro2": "ro~", "pte": "pe~", "nwa": "na^",
         "two": "to^", "twe": "te^", "dwe": "de^", "dwo": "do^", "*82": "sa^", "*86": "da^"}
ONE, TWO = ("ra2", "ta2", "nwa"), (("ri", "ja"), ("ri", "a"), ("ti", "ja"), ("ti", "a"), ("nu", "wa"), ("nu", "a"))
AS_WRITTEN, WORST, FINER, OUT = "as written", "worst case", "finer", "written out"
OF_LISTS = OUT, WORST, FINER                                                              # what is kept of a known list
# {reading: (the consonants after which i counts, and u; whether signs with ~ and ^ are hits; the rows that are)}
READ = {AS_WRITTEN: (R775.CONSONANTS, R775.CONSONANTS, False, ""), OUT: (R775.CONSONANTS, R775.CONSONANTS, True, "q"),
        WORST: (R775.CONSONANTS, R775.CONSONANTS, True, "qz"), FINER: ("jmnqstwz", "djmnpqrstwz", True, "")}


# ------------------------------------------------------------------------------------------------------------ the count
@functools.lru_cache(None)
def value(sign: str, hidden: bool = True):
    """(consonant, vowel, mark) of a sign of Linear A or B, or of a known list: ta~ is tja, na^ nwa, a' an a that an h
    parts from the vowel before it; None without a known sound. Not `hidden`: the sound that it has in Linear B"""
    sign = HIDES.get(sign, sign) if hidden else sign
    bare = sign.rstrip("~^'")
    return (*sound, sign[len(bare):]) if (sound := R775.sound(bare)) else None


def hits(signs, reading: str) -> list:
    """[hits of i, places of i, hits of u, places of u] of the signs of a word"""
    after_i, after_u, hidden, rows = READ[reading]
    n, x = [0, 0, 0, 0], [value(s, hidden) for s in signs]
    for one, behind in zip(x, [*x[1:], None]):
        if not one or not one[0]:
            continue
        c, v, mark = one
        if mark == "~" and c in after_i or c == "z" and c in rows:                     # a sign is one place and one hit
            n[0], n[1] = n[0] + 1, n[1] + 1
        elif mark == "^" and c in after_u or c == "q" and c in rows:
            n[2], n[3] = n[2] + 1, n[3] + 1
        if v in "iu" and not mark and behind and c in (after_i if v == "i" else after_u):
            k, glide = (0, "j") if v == "i" else (2, "w")
            n[k] += behind[0] in ("", glide) and behind[1] != v and not behind[2]
            n[k + 1] += 1
    return n


both = lambda x: (float(x[0] + x[2]), float(x[1] + x[3]))                           # (hits, places) of i and u together
of_100 = lambda x: 100 * x[0] / max(x[1], 1e-9)
odds = lambda x: math.log((x[0] + 1) / (x[1] - x[0] + 1))
tenth = lambda x: round(100 * float(x), 1)


def counted(words) -> list:
    """[(how many signs a word has, those of them that count)]"""
    return [(len(word), word if last else word[:-1]) for word, last in R775.shared(words)]


def shares(words, readings=OF_LISTS) -> dict:
    """{reading: (hits, places)} of a list. Words of each length weigh as much as in Linear A; for a length that the
    list lacks the others stand"""
    rows, out = [(min(6, k), signs) for k, signs in counted(words)], {}
    n = collections.Counter(k for k, _ in rows)
    fill = sum(R775.LENGTHS.values()) / sum(R775.LENGTHS[k] for k in n)
    for reading in readings:
        by = {k: np.zeros(4) for k in n}
        for k, signs in rows:
            by[k] += hits(signs, reading)
        out[reading] = both(sum(by[k] * R775.LENGTHS[k] * fill / n[k] for k in n))
    return out


def as_low(x, goal) -> float:
    """The chance that a list with the share of x and as many places as Linear A has its hits or fewer"""
    (k, n), q = goal, min(max(x[0] / max(x[1], 1e-9), 1e-6), 1 - 1e-6)
    return sum(math.comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(k + 1))


# ------------------------------------------------------------------------------------------- how often is a line wrong?
def errors(known: dict, reading: str, goal: tuple) -> dict:
    """{T: [languages with a list of T or more; of 100 true languages struck out: counted in these, for a list just at
    T, over all lists at T or above]}. The last two come from a straight line through all pairs of lists of a language,
    in log odds, and from how far the pairs lie from it. Languages weigh alike"""
    there = WORST if reading == WORST else OUT
    some = [(k, of_100(x[OUT]), odds(x[OUT]), odds(y[there]), as_low(y[there], goal)) for k, lists in known.items()
            for x, y in itertools.permutations(lists.values(), 2)]
    name, a, x, y, low = map(np.array, zip(*some))
    w, out = np.array([1 / (name == k).sum() for k in name]), {}
    slope, level = np.polyfit(x, y, 1, w=np.sqrt(w))
    below = lambda at: w[y - level - slope * x <= odds(goal) - level - slope * at].sum() / w.sum()
    for line in LINES:
        up = a >= line
        each = [low[up & (name == k)].mean() for k in sorted({*name[up]})]
        over = np.average([below(at) for at in x[up]], weights=w[up])
        out[line] = [len(each), *map(tenth, (np.mean(each), below(math.log(line / (100 - line))), over))]
    return out


def words_and_names(known: dict, goal: tuple, line: int = 30) -> list:
    """Languages whose words and names both have 30 or more by the finer reading: [how many of 100 are struck out, since
    a third list of theirs is as low as Linear A; how many they are; those struck out]"""
    out = {}
    for k, lists in known.items():
        high = {kind for kind, x in lists.items() if of_100(x[FINER]) >= line}
        if wrong := [as_low(x[FINER], goal) for kind, x in lists.items()
                     if {y.split(",")[0] for y in high - {kind}} == {"words", "names"}]:
            out[k] = tenth(np.mean(wrong))
    return [round(float(np.mean([*out.values()])), 1), len(out), {k: x for k, x in out.items() if x}]


def how_they_lie(known: dict, goal: dict) -> dict:
    """How many of 100 known lists and languages are as low as Linear A; points between two lists of a language"""
    every, far = [of_100(x[OUT]) for lists in known.values() for x in lists.values()], collections.defaultdict(list)
    worst = [np.mean([of_100(x[WORST]) for x in lists.values()]) for lists in known.values()]
    for lists in known.values():
        for (k, x), (l, y) in itertools.combinations(lists.items(), 2):
            far[" and ".join(sorted({k.split(",")[0], l.split(",")[0]}))].append(abs(of_100(x[OUT]) - of_100(y[OUT])))
    return {"languages": len(known), "lists": len(every),
            "lists as low as written": tenth(np.mean(np.array(every) <= of_100(goal[AS_WRITTEN]))),
            "languages as low as the worst case": tenth(np.mean(np.array(worst) <= of_100(goal[WORST]))),
            "points apart": {k: round(float(np.mean(v)), 1) for k, v in sorted(far.items())}}


def spelled_otherwise(known: dict, goal: tuple, line: int = 30) -> dict:
    """{how the scribe in Linear A's place writes: of 100 true languages struck out, as written at 30}; the other list
    of the language is written in the first of these ways"""
    out, first = {}, next(iter(known.values()))
    for how, by in known.items():
        each = [[as_low(y[OUT], goal) for a, x in lists.items() for b, y in by.get(k, {}).items()
                 if a != b and of_100(x[OUT]) >= line] for k, lists in first.items()]
        out[how] = tenth(np.mean([np.mean(v) for v in each if v]))
    return out


# ------------------------------------------------------------------------------------------------ the choice of a habit
def habits(words) -> np.ndarray:
    """(times, of) for 17 habits: how often a plain vowel, a j and a w follow a sign with each of the five vowels; a
    plain vowel after i and u together; and ours. tja counts as ti-ja, nwa as nu-wa"""
    n, glide = collections.Counter(), {"~": "ij", "^": "uw"}
    for _, signs in counted(words):
        x = [y for c, v, mark in map(value, signs) for y in (
            ((c, glide[mark][0]), (glide[mark][1], v)) if mark in glide else ((c, v),))]
        for (c, v), (behind, other) in itertools.pairwise(x):
            n.update([(v, "all"), (v, behind)] if c else [])
            n["ours"] += bool(c) and v in "iu" and other != v and behind in ("", "j" if v == "i" else "w")
    of = n["i", "all"] + n["u", "all"]
    return np.array([*((n[v, k], n[v, "all"]) for v in R775.VOWELS for k in ("", "j", "w")),
                     (n["i", ""] + n["u", ""], of), (n["ours"], of)], float)


def choice(lists: dict, rng: np.random.Generator) -> list:
    """Every known list, cut to Linear A's size, stands in Linear A's place. For each habit a line is drawn that is
    wrong in 1 of 100 cases, as in errors(). [Of 100 true languages struck out: by the line of the habit in which the
    list is oddest (rarest among other languages); by that of our habit, among lists with 3.5 to 7 of 100; how many
    languages have such a list]"""
    name, full, cut = [], [], []
    half = lambda x: np.log((x[:, 0] + 0.5) / (x[:, 1] - x[:, 0] + 0.5))
    for language, words in ((k, words) for k, some in lists.items() for words in some.values()):
        if (x := habits(words))[-1, 1] >= 60:
            by = collections.defaultdict(list)
            for w in words:
                by[min(6, w.count("-") + 1)].append(w)
            name.append(language)
            full.append(half(x))
            cut.append([half(habits([by[k][i] for k, size in R775.LENGTHS.items() for i in rng.permutation(
                len(by[k]))[:size]])) for _ in range(DRAWS)])
    name, b, a = map(np.array, (name, full, cut))
    i, j = np.array([p for p in itertools.permutations(range(len(name)), 2) if name[p[0]] == name[p[1]]]).T
    pairs, alike = collections.Counter(name[i]), np.array([1 / (name == k).sum() for k in name])
    w, struck = np.repeat([1 / pairs[k] for k in name[i]], DRAWS), []
    for h in range(b.shape[1]):
        x, y = np.repeat(b[j, h], DRAWS), a[i, :, h].ravel()
        left = y - np.polyval(np.polyfit(x, y, 1, w=np.sqrt(w)), x)
        order = np.argsort(left)
        struck.append(left <= left[order][np.searchsorted(np.cumsum(w[order]), 0.01 * w.sum())])
    rare = np.array([[np.average(b <= x, axis=0, weights=alike * (name != k)) for x in y] for k, y in zip(name, a)])
    oddest, ours = np.array(struck)[rare.argmin(2)[i].ravel(), np.arange(len(w))], a[i, :, -1].ravel()
    near = (ours >= math.log(3.5 / 96.5)) & (ours < math.log(7 / 93))
    alone = tenth(np.average(struck[-1], weights=w * near)) if near.any() else None
    return [tenth(np.average(oddest, weights=w)), alone, len({*np.repeat(name[i], DRAWS)[near]})]


def known_case() -> None:
    """Counts the known lists and writes the numbers of each, no word"""
    data = json.loads(R775.local("LINA_R791_LISTS").read_text(encoding="utf-8"))
    living = lambda some: {k: lists for k, lists in some.items() if k not in OLD}
    numbers = lambda lists: {kind: x for kind, words in lists.items() if (
        x := [round(n, 1) for y in shares(words).values() for n in y])[-1] >= LEAST}       # places by the finer reading
    asked = {way: data[k] for k, way in WAYS.items()} | {
        f"{SPELLED}: {AS_A.get(k, k)}": some for k, some in data["spelled"].items()}
    out = {way: {k: x for k, lists in living(some).items() if (x := numbers(lists))} for way, some in asked.items()}
    out[CHOICE] = {way: choice(living(data[k]), np.random.default_rng([SEED, *k.encode()])) for k, way in WAYS.items()}
    FOLDER.mkdir(parents=True, exist_ok=True)
    KNOWN_JSON.write_bytes(R775.as_json(out).encode("utf-8"))


# ----------------------------------------------------------------------------------------------------------- the report
def linear_b() -> dict:
    """The words of three archives and those cited from Homer, all ancient Greek; then names and places"""
    r767, sites = R775.r767(), {"KN": "Knossos", "PY": "Pylos", "TH": "Thebes"}
    rows, names = r767.R761.table(r767.ARCHIVES_TSV), r767.R761.linear_b()
    homer = r767.R761.table(ROOT / "reports" / "r765" / "greek_words_cited_from_homer.tsv")
    return {site: [r["word"] for r in rows if k in r["sites"].split(",")] for k, site in sites.items()} | {
        "Homer": [r["written"] for r in homer], NAMES: names["names of Knossos, the others"], PLACES: names["towns"]}


def chance(a: int, b: int, c: int, d: int) -> float:
    """How often chance gives a or more of a + b, beside c of c + d (Fisher's exact test)"""
    n, r, k = a + b + c + d, a + b, a + c
    ways = sum(math.comb(r, i) * math.comb(n - r, k - i) for i in range(a, min(r, k) + 1))
    return float(f"{ways / math.comb(n, k):.2g}")


def found_on_the_way(words) -> tuple:
    """How often rja, tja and nwa are written by one sign and by two; and the hits and places as written of the signs
    that do not stand before the last sign of their word"""
    some = [signs for _, signs in counted(words)]
    return ([sum(s in ONE for w in some for s in w), sum(p in TWO for w in some for p in itertools.pairwise(w))],
            [int(x) for x in both(np.sum([hits(w[:-1], AS_WRITTEN) for w, _ in R775.shared(words)], 0))])


def build(known: dict) -> dict:
    words = [*R775.words_of(json.loads(R775.CORPUS.read_text("utf-8")), registered=True)]
    some, lists = [signs for _, signs in counted(words)], linear_b()
    of_a = {r: np.sum([hits(w, r) for w in some], 0).tolist() for r in (AS_WRITTEN, WORST, FINER)}
    goal = {r: tuple(map(int, both(x))) for r, x in of_a.items()}
    n, plus = collections.Counter(s for w in some for s in w), lambda reading, more: [x + more for x in goal[reading]]
    how_many = lambda test: sum(k for s, k in n.items() if value(s) and test(*value(s)))
    unread, found = [k for s, k in n.items() if not value(s)], {k: found_on_the_way(x) for k, x in lists.items()}
    (one, two), (h, p) = found_on_the_way(words)
    read = lambda rows: {k: {kind: {r: x[2 * i:2 * i + 2] for i, r in enumerate(OF_LISTS)} for kind, x in y.items()}
                         for k, y in rows.items()}
    greek = {"ancient Greek": {k: shares(lists[k]) for k in [*lists][:4]}}
    return json.loads(json.dumps({
        "round": "r791", "post_hoc": True, "words": len(some), "linear_a": of_a, "signs that can hide one": {
            s: n[s] for s in HIDES if n[s]} | {f"the row of {row}": how_many(lambda c, *_: c == row) for row in "zq"},
        "without a known sound, the commonest": [sum(unread), max(unread)],
        "if all these hide one": {r: plus(r, sum(unread)) for r in (WORST, FINER)},
        "if RA2, TA2 and NWA alone do": plus(AS_WRITTEN, sum(n[s] for s in ONE)),
        "if the signs with e do too": plus(WORST, how_many(lambda c, v, mark: v == "e" and not mark and c not in "qz")),
        "linear_b": {k: {r: round(of_100(x), 1) for r, x in shares(y, (AS_WRITTEN, *OF_LISTS)).items()}
                     for k, y in lists.items()},
        "by one sign, by two": {"Linear A": [one, two]} | {
            k: [*x, chance(one, two, *x)] for k, (x, _) in found.items() if k != "Homer" and sum(x) > 5},
        "away from the end": {"Linear A": [h, p]} | {
            k: [*x, chance(x[0], x[1] - x[0], h, p - h)] for k, (_, x) in found.items()},
        "known": {way: how_they_lie(x := read(known[way]), goal) | {
            r: errors(x | greek, r, goal[r]) for r in (WORST, AS_WRITTEN)} | {
            "finer, words and names at 30": words_and_names(x | greek, goal[FINER]), CHOICE: known[CHOICE][way]}
            for way in WAYS.values()},
        SPELLED: spelled_otherwise({k.split(": ")[1]: read(x) for k, x in known.items() if k.startswith(SPELLED)},
                                   goal[AS_WRITTEN])}))


def results_lines(d: dict) -> list:
    told = lambda x: f"{x[0]} of {x[1]} = {of_100(x):.1f}"
    row = lambda x, tell=str: "; ".join(f"{k} {tell(y)}" for k, y in x.items()) if isinstance(x, dict) else tell(x)
    rows = lambda some, tell=str: [f"   {k}: {row(x, tell)}" for k, x in some.items()]
    of = lambda *begin: {k: x for k, x in d.items() if k.startswith(begin)}
    return [
        __doc__.split("\n")[1], "", f"LINEAR A, {d['words']} words: hits of places after i, after u, together", *rows({
            r: ", ".join(map(told, (x[:2], x[2:], [sum(x[::2]), sum(x[1::2])]))) for r, x in d["linear_a"].items()}),
        *rows(of("signs", "without")), *rows(of("if "), told), "", "LINEAR B AND HOMER, hits of 100 places",
        *rows(d["linear_b"]), "", "FOUND ON THE WAY (last: how often chance gives as much beside Linear A)",
        *rows(of("by one sign", "away")), "",
        "KNOWN LANGUAGES, with ancient Greek. T: [languages with a list of T or more; of 100 true ones struck out:",
        f"counted, just at T, over all at T or above]. {CHOICE}: [of 100 struck out by a line of 1 in 100 for",
        "the oddest of 17 habits; for ours alone, near Linear A; how many languages lie there]", *(
            y for way, x in d["known"].items() for y in (f"   {way.upper()}", *("   " + z for z in rows(x)))), "",
        f"{SPELLED.upper()} in Linear A's place (NorthEuraLex): of 100 struck out, as written at 30", *rows(d[SPELLED])]


def main(argv: list) -> None:
    if argv == ["--known-case"]:
        known_case()
    elif argv or not KNOWN_JSON.is_file():
        raise SystemExit(__doc__)
    d = build(json.loads(KNOWN_JSON.read_text(encoding="utf-8")))
    OUT_JSON.write_bytes(R775.as_json(d).encode("utf-8"))
    OUT_RESULTS.write_bytes(("\n".join(results_lines(d)) + "\n").encode("utf-8"))
    print("\n".join(results_lines(d)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
