"""
R789 -- WAS LINEAR A'S d AN l? SIGNS WITH d BESIDE SIGNS WITH r (post hoc, by lines written before the count)
============================================================================================================

Linear B has one series of signs for d and one for r and l together. M. Lejeune (1958) took the signs with d for those
of a Minoan l: labyrinthos is da-pu2-ri-to- on the tablets. R775 cannot tell: signs of one series behave alike whatever
their consonant is. This count can tell a little: in most languages l and r avoid each other in neighbouring syllables;
d and r do not, but d and t do.

THE COUNT. The words are R775's 541. O: how often a sign with d stands beside one with r, in either order; the same for
d and t. E: by chance, R775's level: two different consonants have a(first) b(second), with the sums that the consonants
have as first and as second. p: how often O / E is as low if the signs of all words are dealt anew among the first, the
inner and the last places.

THE LINES were written before the count (1 January 2027, 11:00 UTC; the count at 11:02): LIKE_L if O / E is below 0.6
with p below 0.01, NO_L from 0.8 on, else OPEN. They were tried first on lists of known languages. BOTH was added after
the count by an independent check, which had found the single line weaker on lists of its own: d beside r 0.8 of chance
or more, and d beside t 0.7 or less.

THE KNOWN CASES. Words in which l, r, d and a th are still apart are written as Linear B would write them (R748); WAYS
says which sound stands in the series of d. The first set is cut to Linear A's size: as many words of each length, signs
with d and with r as often. The second set is the checker's, other lists read in another way; they are too short to be
cut and count as a whole, if each of the two pairs is expected ten times or more.

Usage: r789_d_beside_r.py                         Linear A, Linear B, the rates of the known lists (half a minute)
       r789_d_beside_r.py --known-case [seconds]  counts the known lists, one after the other; the next call goes on, or
                                                  begins anew (ten minutes; LINA_R789_SOUNDS: reports/r789/README.md)
"""
from __future__ import annotations

import collections
import importlib.util
import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FOLDER, OUT_RESULTS = ROOT / "reports" / "r789", ROOT / "analysis" / "r789_d_beside_r_results.txt"
OUT_JSON, KNOWN_JSON = FOLDER / "d_beside_r.json", FOLDER / "known_cases.json"
SEED, DEALS, KNOWN_DEALS, DRAWS, LEAST = 789, 9999, 299, 10, 10
LOW, HIGH, LINE, APART_FROM_T = 0.6, 0.8, 0.01, 0.7
LIKE_L, OPEN, NO_L = "LIKE_L", "OPEN", "NO_L"
HITS = LIKE_L, NO_L, BOTH, AS_HIGH = LIKE_L, NO_L, "BOTH", "as high as Linear A"       # what is asked of each cut list


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R775 = _load("r775_for_r789", "analysis/r775_sounds_inside.py")
R748 = _load("r748_for_r789", "analysis/r748_other_languages_control.py")
R748.WRITTEN.add(("W", "L"))                                                  # w is written before l as it is before r
AT, UNKNOWN = {c: i for i, c in enumerate((*R775.CONSONANTS, ""))}, 13                       # the last: a plain vowel
NOT_ONE, PAIRS = 1.0 - np.eye(12), {"d-r": ("d", "r"), "d-t": ("d", "t")}
# {way: (what other sounds are written as, the series of l, the sounds of which a list needs forty)}. H: the th of thin,
# G: that of this, X: a lateral that is no plain l
GROUPS, CLUSTER, WITH_TH = "no stop before r or l", re.compile("[PTDKQZHG][RL]"), "with a th"
WAYS = {"d": ({"H": "T", "G": "D", "X": "S"}, "r", ("DG",)),
        "l": ({"D": "T", "H": "T", "G": "T", "X": "S"}, "d", ("L",)),
        "both": ({"H": "T", "G": "D", "X": "S"}, "d", ("DG", "L")),
        "a th": ({"H": "D", "G": "D", "D": "T", "X": "S"}, "r", ("HG",)),
        "another lateral": ({"X": "D", "D": "T", "H": "T", "G": "T"}, "r", ("X",))}
WAYS |= {f"{way}, {GROUPS}": WAYS[way] for way in "dl"}


# ------------------------------------------------------------------------------------------------------------ the count
def read(rows: list) -> tuple:
    """Rows of R775's shared() as places one behind the other: the consonant of each; whether it is the first, an inner
    or the last one of its word; the numbers of the places that follow on another of the same word"""
    code, kind, after = [], [], []
    for word, last_counts in rows:
        for i, sign in enumerate(word if last_counts else word[:-1]):
            sound = R775.sound(sign)
            after += [len(code)] * (i > 0)
            code.append(AT[sound[0]] if sound else UNKNOWN)
            kind.append(0 if i == 0 else 2 if i == len(word) - 1 else 1)
    return np.array(code), np.array(kind), np.array(after, int)


def chance(o: np.ndarray, rounds: int = 12) -> np.ndarray:
    """R775's level: a(row) b(column) off the diagonal, fitted until rows and columns have their sums"""
    rows, columns, over = o.sum(-1), o.sum(-2), lambda x, y: x / np.maximum(y, 1e-12)
    b = columns
    for _ in range(rounds):
        a = over(rows, b.sum(-1, keepdims=True) - b)
        b = over(columns, a.sum(-1, keepdims=True) - a)
    return a[..., :, None] * b[..., None, :] * NOT_ONE


def count(rows: list, deals: int = 0, rng=None) -> dict:
    """{pair: [side by side, by chance, p of as few (if anything is dealt)]}; "one way": d before r, r before d"""
    code, kind, after = read(rows)
    codes, out = np.repeat(code[None], deals + 1, 0), {}
    for k in range(3) if deals else ():
        some = np.flatnonzero(kind == k)
        codes[1:, some] = code[some][np.argsort(rng.random((deals, len(some))), 1)]
    at = codes[:, after - 1] * 14 + codes[:, after] + 196 * np.arange(deals + 1)[:, None]
    o = np.bincount(at.ravel(), minlength=196 * (deals + 1)).reshape(-1, 14, 14)[:, :12, :12] * NOT_ONE
    e = chance(o)
    for name, (i, j) in {k: (AT[x], AT[y]) for k, (x, y) in PAIRS.items()}.items():
        n, by_chance = o[:, i, j] + o[:, j, i], e[:, i, j] + e[:, j, i]
        ratio = n / np.maximum(by_chance, 1e-9)
        p = [round(float((ratio <= ratio[0] + 1e-9).mean()), 4)] if deals else []
        out[name] = [int(n[0]), round(float(by_chance[0]), 1), *p]
    d, r = AT["d"], AT["r"]
    return out | {"one way": [[int(o[0, x, y]), round(float(e[0, x, y]), 1)] for x, y in ((d, r), (r, d))]}


def times(x: list) -> float:
    """O / E of an entry of count()"""
    return x[0] / max(x[1], 1e-9)


def label(ratio: float, p: float) -> str:
    return LIKE_L if ratio < LOW and p < LINE else NO_L if ratio >= HIGH else OPEN


def as_with_d(found: dict) -> bool:
    """Both numbers as a known d has them, and a known l hardly ever"""
    return times(found["d-r"]) >= HIGH and times(found["d-t"]) <= APART_FROM_T


# ------------------------------------------------------------------------------------------------------ the known cases
def spelled(phones: str, way: str) -> tuple:
    """The signs of a word, one letter for a sound, in one of WAYS. An l follows the rules of r, whatever its series"""
    others, series, _ = WAYS[way]
    signs = R748.spell([others.get(x, x) for x in phones])
    return tuple((series if s[0] == "L" else s[0].lower()) + s[1:].lower() for s in signs)


def pool(phones: list, way: str) -> list:
    """The different words of two to ten signs of a list"""
    some = (w for w in phones if GROUPS not in way or not CLUSTER.search(w))
    return sorted({s for w in some if 2 <= len(s := spelled(w, way)) <= 10})


class Cut:
    """Lists of a language, as many words of each length as count in Linear A, and signs with d and with r as often. A
    word is drawn with the chance exp(x times its signs with d + y times those with r), x and y fitted: that changes how
    often the two series occur, and not how they keep company inside a word. `good`: whether the list gives so much"""
    WANT, GOAL = sum(R775.LENGTHS.values()), np.array(
        [sum(n for s, n in R775.OFTEN.items() if R775.sound(s)[0] == c) for c in "dr"], float)

    def __init__(self, words: list, rng: np.random.Generator):
        self.words, self.rng, self.x, seen = words, rng, np.zeros(2), []
        self.has = np.array([[sum(R775.sound(s)[0] == c for s in w) for c in "dr"] for w in words], float)
        self.of = {k: np.array([i for i, w in enumerate(words) if min(6, len(w)) == k], int) for k in R775.LENGTHS}
        most = {k: int(0.9 * len({R775.front(words[i]) for i in some})) for k, some in self.of.items()}
        self.size = {k: min(n, most[k]) for k, n in R775.LENGTHS.items()}
        for k in (3, 2, 4, 5):                                                   # what one length lacks the others give
            self.size[k] += min(self.WANT - sum(self.size.values()), most[k] - self.size[k])
        self.good = sum(self.size.values()) >= self.WANT - 60 and bool(self.has.any(0).all())
        for step in (0.5,) * 12 + (0.25,) * 14 if self.good else ():
            seen.append(self.x)
            self.x = self.x + step * np.log((self.GOAL + 1) / (self.often() + 1))
        if self.good:
            self.x = np.mean(seen[-8:], 0)
            self.good = bool((np.mean([self.often() for _ in range(5)], 0) >= 0.85 * self.GOAL).all())

    def often(self) -> np.ndarray:
        code = read(R775.shared(self.draw()))[0]
        return np.array([(code == AT[c]).sum() for c in "dr"])

    def draw(self) -> list:
        key, out = self.has @ self.x + self.rng.gumbel(size=len(self.words)), []
        for k, some in self.of.items():
            fronts = set()
            for w in (self.words[i] for i in some[np.argsort(-key[some])]):
                if len(fronts) >= self.size[k] and R775.front(w) not in fronts:
                    break
                fronts.add(R775.front(w))
                out.append(w)
        return out


def one_list(v: dict, rng: np.random.Generator, as_high: float) -> dict:
    """{way: {"whole": [d-r, by chance, d-t, by chance], "cut": how many of DRAWS lists of Linear A's size are as each
    of HITS says, and the middle O / E of d-r and of d-t}}"""
    out, has = {}, collections.Counter("".join(v["words"]))
    for way, (_, _, needed) in WAYS.items():
        if min(sum(has[x] for x in some) for some in needed) < 40 or has["R"] < 30 or (
                v["kind"] == WITH_TH and way != "a th"):       # these languages are in the first set for their th alone
            continue
        words = pool(v["words"], way)
        whole, cut = count(R775.shared(words)), Cut(words, rng) if v["set"] == 1 else None
        out[way] = {"whole": whole["d-r"] + whole["d-t"]}
        if cut and cut.good:
            hits, middle = np.zeros(4, int), []
            for rows in (R775.shared(cut.draw()) for _ in range(DRAWS)):
                x = count(rows)
                beside_r, beside_t = times(x["d-r"]), times(x["d-t"])
                low = beside_r < LOW and count(rows, KNOWN_DEALS, rng)["d-r"][2] < LINE
                hits += [low, beside_r >= HIGH, as_with_d(x), beside_r >= as_high - 1e-9]
                middle.append((beside_r, beside_t))
            out[way]["cut"] = hits.tolist() + np.median(middle, 0).round(2).tolist()
    return out


def known_case(seconds: float) -> None:
    path = Path(os.environ.get("LINA_R789_SOUNDS") or "nothing")
    if not path.is_file():
        raise SystemExit("R789: LINA_R789_SOUNDS is missing (reports/r789/README.md); nothing was counted.")
    begin, lists = time.time(), json.loads(path.read_text(encoding="utf-8"))
    done = json.loads(KNOWN_JSON.read_text(encoding="utf-8")) if KNOWN_JSON.is_file() else {}
    done, as_high = {} if len(done) == len(lists) else done, times(count(R775.shared(linear_a()))["d-r"])
    for name, v in lists.items():
        if name not in done and time.time() - begin < seconds:
            rng = np.random.default_rng([SEED, *name.encode("utf-8")])                    # its own, whenever it is made
            done[name] = {k: v[k] for k in ("set", "kind", "family")} | one_list(v, rng, as_high)
    FOLDER.mkdir(parents=True, exist_ok=True)
    KNOWN_JSON.write_bytes(R775.as_json({name: done[name] for name in lists if name in done}).encode("utf-8"))
    print(f"{len(done)} of {len(lists)} lists, {time.time() - begin:.0f} s")


def rates(known: dict) -> tuple:
    """Of 100 known lists, every list one vote: ({way: the first set, cut to Linear A's size}, {way: the second set,
    whole lists}); "together": d beside r in all whole lists of the set, and by chance"""
    rng, out = np.random.default_rng(SEED), ({}, {})
    of_100 = lambda some: round(100 * float(np.mean(some)), 1)
    for way in WAYS:
        first, second = ({k: v[way] for k, v in known.items() if v["set"] == which and way in v} for which in (1, 2))
        cut = {k: np.array(v["cut"], float) for k, v in first.items() if "cut" in v}
        together = lambda some: {"whole lists": len(some), "together": np.sum(
            [v["whole"][:2] for v in some.values()], 0).round(1).tolist()}
        if cut:
            x, of = 100 * np.array([*cut.values()])[:, :4] / DRAWS, collections.defaultdict(list)
            again = np.quantile(x[rng.integers(len(x), size=(4000, len(x)))].mean(1), (0.025, 0.975), axis=0)
            for k, row in zip(cut, x):
                of[known[k]["family"]].append(row)
            families = np.mean([np.mean(y, 0) for y in of.values()], 0).round(1).tolist()
            out[0][way] = {"lists": len(x), "families": [len(of), *families], "in the middle": np.median(
                [y[4:] for y in cut.values()], 0).round(2).tolist()} | {
                what: np.round([x[:, i].mean(), *again[:, i]], 1).tolist() for i, what in enumerate(HITS)}
            out[0][way] |= together(first)
        if x := [v["whole"] for v in second.values() if min(v["whole"][1], v["whole"][3]) >= LEAST]:
            r, t = np.array([(times(y[:2]), times(y[2:])) for y in x]).T
            out[1][way] = {"lists": len(x), "d-r 0.8 or more": of_100(r >= HIGH), BOTH: of_100(
                (r >= HIGH) & (t <= APART_FROM_T)), "in the middle": np.round([np.median(r), np.median(t)], 2).tolist()}
            out[1][way] |= together(second)
    return out


# ----------------------------------------------------------------------------------------------------------- the report
def linear_a(keep=lambda sites: True) -> list:
    """R775's words, those whose sites pass"""
    words = R775.words_of(json.loads(R775.CORPUS.read_text("utf-8")), registered=True)
    return [w for w, sites in words.items() if keep(sites)]


def parts() -> dict:
    """Linear A's words in parts and counted in other ways, as rows of shared()"""
    after = _load("r775_after_for_r789", "analysis/r775_after_the_run.py")
    corpus, r761 = json.loads(R775.CORPUS.read_text("utf-8")), R775.r767().R761
    doubtful, _ = _load("r758_for_r789", "analysis/r758_clear_readings_alone.py").align(corpus, r761.table(r761.MARKS))
    missing = _load("r767_after_for_r789", "analysis/r767_after_the_run.py").MARKS_MISSING
    clear = [w for w in R775.words_of(corpus, doubtful, registered=True)
             if w not in missing and not w.endswith((*after.MARKS.values(),))]
    return {"Haghia Triada": R775.shared(linear_a(lambda at: R775.HT in at)),
            "found only elsewhere": R775.shared(linear_a(lambda at: R775.HT not in at)),
            "every word as often as it stands": [(R775.signs_of(w), True) for _, w in after.places(corpus)],
            "clear readings alone": R775.shared(clear)}


def without_one(words: list) -> dict:
    """O / E of d beside r without any one word (the lowest and the highest), and without each sign with d or r"""
    of, rows = lambda some: round(times(count(some)["d-r"]), 2), R775.shared(words)
    signs = {s for w in words for s in w.split("-") if (R775.sound(s) or "?")[0] in ("d", "r")}
    less = {s: of([(tuple("?" if x == s else x for x in w), last) for w, last in rows]) for s in signs}
    word = [of(R775.shared([w for w in words if w != one])) for one in words]
    return {"word": [min(word), max(word)], "sign": dict(sorted(less.items(), key=lambda x: (x[1], x[0])))}


def build(known: dict) -> dict:
    words, archives = linear_a(), R775.r767().R761.table(R775.r767().ARCHIVES_TSV)
    main = count(R775.shared(words), DEALS, np.random.default_rng([SEED, 1]))
    return json.loads(json.dumps({
        "round": "r789", "post_hoc": True, "words": len(R775.shared(words)), "linear_a": main,
        "label": label(times(main["d-r"]), main["d-r"][2]), BOTH: as_with_d(main), "parts": {
            name: count(rows, DEALS, np.random.default_rng([SEED, 2])) for name, rows in parts().items()},
        "without one": without_one(words), "linear_b": {name: count(R775.shared(
            [r["word"] for r in archives if site in r["sites"].split(",")])) for name, site in (
                ("Knossos", "KN"), ("Pylos", "PY"))}, "known": rates(known)}))


def results_lines(d: dict) -> list:
    told = lambda x: f"{x[0]:.0f} for {x[1]:.1f} = {times(x):.2f}" + (f" (p {x[2]:.4f})" if len(x) > 2 else "")
    line = lambda name, x: f"   {name:34} d beside r {told(x['d-r'])}; d beside t {told(x['d-t'])}"
    out = ["R789 -- WAS LINEAR A'S d AN l? (post hoc, by lines written before the count)", "",
           f"LINEAR A, {d['words']} words: how often side by side, and by chance", line("all", d["linear_a"]),
           "      d before r {} for {}, r before d {} for {}".format(*(y for x in d["linear_a"]["one way"] for y in x)),
           f"      {d['label']}; {BOTH}: {'yes' if d[BOTH] else 'no'}", *(line(*x) for x in d["parts"].items()),
           "   d beside r without any one word {:.2f} to {:.2f}; without one sign ".format(*d["without one"]["word"])
           + ", ".join(f"{s.upper()} {x:.2f}" for s, x in d["without one"]["sign"].items()),
           "LINEAR B, the words of the accounts", *(line(*x) for x in d["linear_b"].items()), "",
           f"KNOWN LISTS CUT TO LINEAR A'S SIZE, {DRAWS} from each: of 100, every list one vote (95% if the lists are",
           "drawn again); every family one vote; the middle list; d beside r in all these lists, whole"]
    for way, x in d["known"][0].items():
        out += [f"   {way} in the series of d, {x['lists']} lists: " + "; ".join("{} {:.1f} ({:.0f} to {:.0f})".format(
            k, *x[k]) for k in HITS), "      {} families: {}, {}, {}, {}; d beside r {}, d beside t {}; ".format(
                *x["families"], *x["in the middle"]) + f"{x['whole lists']} whole: {told(x['together'])}"]
    return out + ["", "OTHER KNOWN LISTS, whole: of 100; the middle list; all together", *(
        f"   {way} in the series of d, {x['lists']} lists: d beside r 0.8 or more {x['d-r 0.8 or more']}; {BOTH} "
        f"{x[BOTH]}; " + "d beside r {}, d beside t {}; {} whole: {}".format(
            *x["in the middle"], x["whole lists"], told(x["together"]))
        for way, x in d["known"][1].items())]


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
