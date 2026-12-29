"""
R778 -- DO NAMES OF THE ACCOUNTS COME BACK AT KNOSSOS WITH A GREEK ENDING? (post hoc)
======================================================================================

DI-DE-RU stands in the accounts of Haghia Triada, di-de-ro is a shepherd on the Greek tablets of Knossos. Such pairs
have been listed since the 1950s, and D. W. Packard (1974, 90-92) gave the rule: leave the last vowel aside, since a
foreign name may take a Greek ending. N. Correll (14 December 2026) saw that the surplus sits in one group: words whose
last sign begins with r. The rule of the count was written down before it was made here, but the group was known.

A PAIR: a word of three or four plain signs that Knossos has with -o in place of its own last vowel, while Linear B does
not have the word itself. Words of Linear A: whole, in the corpus of 25 December 2026. Words of Linear B: the two
digital lists of data/external/zolden/, joined as in R751.

How many pairs does chance give?
  own signs       the signs of Linear A's words dealt anew among them, place by place (exact; R751's level)
  beginnings kept each word keeps its signs but for the last, and the last signs are dealt anew among the words of one
                  length. This is the fair level: only the last sign is in question (exact sums; p from the exact chance
                  that so many of the words are met, each for itself)
  neighbours      made-up words in which each sign depends on the one before it
  other sounds    the words stay as they are, and the sounds are dealt anew among signs about equally common
                  (Packard's way)

looks(): the group was picked because it stands out. So for made-up lists of Linear A's words (beginnings kept) and for
the words of 106 other languages (NorthEuraLex, spelled as Linear B would, R748) the same search is made: the least p of
all groups that one might have picked. How often is it as small as Linear A's? Four widths of the search, from "the
consonant" alone to the vowel in Linear B, the place, and names or not as well (ten kinds of targets).

Usage: r778_names_at_knossos.py            under a minute; keeps the counts of the languages that stand in the report
       r778_names_at_knossos.py --local    makes these as well; needs LINA_NORTHEURALEX, the folder of R748
"""
from __future__ import annotations

import collections
import csv
import importlib.util
import json
import math
import os
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
FOLDER = ROOT / "reports" / "r778"
NINE = FOLDER / "nine_words.tsv"
OUT_JSON, OUT_RESULTS = FOLDER / "names_at_knossos.json", ROOT / "analysis" / "r778_names_at_knossos_results.txt"
SEED, LISTS, DEALS, SAMPLES = 77801, 2000, 1000, 40
VOWELS = "AEIOU"
HERE, THERE = "Knossos", "elsewhere"
KINDS = {                                                      # ten kinds of targets: (where the word stands, a name?)
    "all": lambda where, name: True, HERE: lambda where, name: HERE in where,
    THERE: lambda where, name: THERE in where, "at Knossos only": lambda where, name: where == {HERE},
    "elsewhere only": lambda where, name: where == {THERE}, "names": lambda where, name: name,
    "names, Knossos": lambda where, name: name and HERE in where,
    "names, elsewhere": lambda where, name: name and THERE in where, "no names": lambda where, name: not name,
    "no names, Knossos": lambda where, name: not name and HERE in where}
LOOKS = {"the consonant": ((HERE,), "O"), "and the last vowel in Linear B": ((HERE,), VOWELS),
         "and the place": (("all", HERE, THERE), VOWELS), "and names or not": (tuple(KINDS), VOWELS)}
# the same share as in languages(), by a reviewer who spelled the 106 languages in a way of their own (30 lists each, 29
# December 2026); that spelling is not made again here
SPELLED_ANEW = {"the consonant": 1.3, "and the last vowel in Linear B": 4.2, "and the place": 2.9,
                "and names or not": 4.1}
NO_ENTRY = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "KU-RA"}
# words that stand only on finds which D. W. Packard's book of 1974 did not yet have
LATER = re.compile(r"ZA\d|ZA[WZ]|KH|PE|ARKH|SY|IO|THE|VRY|LACH|GO|POR|KY|SAM|MIL|TEL|PYR|SKO|MO|KNZg5")


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r751 = _load("r751_for_r778", "analysis/r751_words_in_both_scripts.py")


# --------------------------------------------------------------------------------------------------------- the words
def cut(word: str) -> tuple:
    """(the beginning, the last consonant, the last vowel): A-RA-NA-RE gives A-RA-NA, R, E."""
    head, _, last = word.rpartition("-")
    return (head, *r751.SYLLABLE.fullmatch(last).groups())


def by_length(words) -> dict:
    out = collections.defaultdict(list)
    for w in words:
        out[w.count("-") + 1].append(w)
    return out


class Targets:
    """Linear B's words: {beginning: {(last consonant, last vowel): the kinds of targets to which the word belongs}}."""
    def __init__(self, lb: dict):
        self.lb, self.by = lb, collections.defaultdict(dict)
        for t, entry in lb.items():
            head, c, v = cut(t)
            self.by[head][c, v] = [k for k, rule in KINDS.items() if rule(entry["where"], entry["name"])]

    def pairs(self, words, kind: str = HERE, vowels: str = "O", whole: bool = False) -> list:
        """The words that Linear B has with one of `vowels` in place of their own last one. `whole`: a word that stands
        in Linear B itself counts too."""
        out = []
        for w in words:
            head, c, own = cut(w)
            if (whole or w not in self.lb) and any(
                    v != own and kind in self.by.get(head, {}).get((c, v), ()) for v in vowels):
                out.append(w)
        return out

    def table(self, words) -> tuple:
        """({(kind, consonant, vowel): pairs}, {the same: for each word the chance that it makes a pair there if the
        last signs are dealt anew among the words of one length})."""
        found, chances = collections.Counter(), collections.defaultdict(list)
        for some in by_length(words).values():
            last = collections.Counter(w.rpartition("-")[2] for w in some)
            for w in some:
                head, own, _ = cut(w)
                for (c, v), kinds in self.by.get(head, {}).items():
                    q = sum(last[c + x] for x in VOWELS if f"{head}-{c}{x}" not in self.lb) / len(some)
                    for kind in kinds:
                        if q:
                            chances[kind, c, v].append(q)
                        if c == own and w not in self.lb:
                            found[kind, c, v] += 1
        return found, chances


def at_least(k: int, chances: list) -> float:
    """How likely `k` or more of the words are met, each with its own chance."""
    some = [1.0] + [0.0] * k                                                   # the last place collects k and more
    for q in chances:
        for i in range(k, 0, -1):
            some[i] = some[i] * (1 - q if i < k else 1) + some[i - 1] * q
        some[0] *= 1 - q if k else 1
    return some[k]


# --------------------------------------------------------------------------------------------------- the chance levels
def own_signs(words: list, targets: Targets) -> dict:
    """{a Knossos word in -o: how many words of Linear A would make a pair with it if their signs were dealt anew}."""
    of = {f"{t[:-1]}{v}": t for t in targets.lb if t.endswith("O") and HERE in targets.lb[t]["where"] for v in "AEIU"}
    out = collections.Counter()
    for w, x in r751.dealt(words, sorted(set(of) - set(targets.lb))).items():
        out[of[w]] += x
    return dict(out)


def kept(words: list, targets: Targets, kind: str = HERE, whole: bool = False, among: list | None = None) -> dict:
    """{"r": the chances of the single words to make a pair in r, "others": in any other consonant}, beginnings kept.
    `among`: the words whose last signs are dealt, if `words` are only a part of them."""
    out = {"r": [], "others": []}
    pool = by_length(among or words)
    for n, some in by_length(words).items():
        last = collections.Counter(w.rpartition("-")[2] for w in pool[n])
        for w in some:
            q = collections.Counter()
            for s, k in last.items():
                if targets.pairs([f"{cut(w)[0]}-{s}"], kind, whole=whole):
                    q["r" if s[0] == "R" else "others"] += k / len(pool[n])
            for group, x in q.items():
                out[group].append(x)
    return out


def split(words: list) -> list:
    """[how many end in r with a vowel, how many do not]"""
    return [sum(cut(w)[1] == "R" for w in words), sum(cut(w)[1] != "R" for w in words)]


def neighbours(words: list, fit: list, targets: Targets, weight: float) -> list:
    """Pairs in r and in the others for made-up words in which each sign depends on the one before it: a chain with
    a beginning and an end, fitted on `fit`; `weight`: how much the plain frequency of a sign counts beside it."""
    after = collections.defaultdict(collections.Counter)
    for w in fit:
        signs = ["^", *w.split("-"), "$"]
        for a, b in zip(signs, signs[1:]):
            after[a][b] += 1
    often = collections.Counter(s for w in fit for s in w.split("-"))
    signs, total = sorted({s for w in words for s in w.split("-")} | set(often)), sum(often.values())
    plain = {"$": 0.25} | {s: 0.75 * often[s] / total for s in signs}
    step = lambda a, b: (after[a][b] + weight * plain[b]) / (sum(after[a].values()) + weight)

    def path(word: str) -> float:
        line = ["^", *word.split("-"), "$"]
        return math.prod(step(a, b) if b in plain else 0.0 for a, b in zip(line, line[1:]))

    out, size = [0.0, 0.0], {n: len(some) for n, some in by_length(words).items()}
    every = {}
    for n in size:                                          # the chance of all words of this length, to be divided by
        now = {s: step("^", s) for s in signs}
        for _ in range(n - 1):
            now = {s: sum(now[a] * step(a, s) for a in signs) for s in signs}
        every[n] = sum(now[s] * step(s, "$") for s in signs)
    for t, entry in targets.lb.items():
        n = t.count("-") + 1
        if n in size and t.endswith("O") and HERE in entry["where"]:
            for v in "AEIU":
                if (w := t[:-1] + v) not in targets.lb:
                    out[cut(w)[1] != "R"] += size[n] * path(w) / every[n]
    return [round(x, 1) for x in out]


def other_sounds(words: list, targets: Targets, rng: random.Random, deals: int = DEALS) -> list:
    """Packard's way: pairs in r and in the others if the sounds are dealt anew among signs about equally common, six
    and six."""
    often = collections.Counter(s for w in words for s in w.split("-"))
    signs, out = sorted(often, key=lambda s: (-often[s], s)), [0, 0]
    for _ in range(deals):
        new = {}
        for i in range(0, len(signs), 6):
            new |= dict(zip(signs[i:i + 6], rng.sample(signs[i:i + 6], len(signs[i:i + 6]))))
        got = split(targets.pairs(["-".join(new[s] for s in w.split("-")) for w in words]))
        out = [a + b for a, b in zip(out, got)]
    return [round(x / deals, 1) for x in out]


# ------------------------------------------------------------------------------------- if the group is picked freely
def least(table: tuple, factor: dict, kinds, vowels) -> float:
    """The least p of all groups with one kind of target, one consonant and one vowel in Linear B. `factor`: how much
    more than their beginnings give the words of real languages have."""
    found, chances = table
    return min([at_least(k, [min(q * factor.get(f"{kind}, {v}", 1.0), 0.95) for q in chances[kind, c, v]])
                for (kind, c, v), k in found.items() if kind in kinds and v in vowels] or [1.0])


def made_up(words: list, rng: random.Random) -> list:
    """The words with their last signs dealt anew among those of one length."""
    out = []
    for some in by_length(words).values():
        last = [w.rpartition("-")[2] for w in some]
        rng.shuffle(last)
        out += [f"{w.rpartition('-')[0]}-{s}" for w, s in zip(some, last)]
    return out


def looks(words: list, targets: Targets, factor: dict, rng: random.Random, lists: int = LISTS) -> dict:
    """{look: [Linear A's least p, in how many of 100 made-up lists it is as small]}"""
    own = {k: least(targets.table(words), factor, *how) for k, how in LOOKS.items()}
    hits = collections.Counter()
    for _ in range(lists):
        table = targets.table(made_up(words, rng))
        for k, how in LOOKS.items():
            hits[k] += least(table, factor, *how) <= own[k] * (1 + 1e-9)
    return {k: [float(f"{own[k]:.2g}"), round(100 * hits[k] / lists, 1)] for k in LOOKS}


def languages(words: list, targets: Targets, samples: int = SAMPLES) -> dict:
    """The words of the other languages, cut to Linear A's numbers of three and four signs: `factor`, how many pairs
    they have for one by their beginnings, all consonants together (families alike); `as_small`, in how many of 100
    languages' samples a least p is as small as Linear A's; `r_alone`, the factor of r at Knossos."""
    folder = os.environ.get("LINA_NORTHEURALEX")
    if not folder:
        raise SystemExit("R778 --local: LINA_NORTHEURALEX must name the folder with R748's two files")
    r748 = _load("r748_for_r778", "analysis/r748_other_languages_control.py")
    with (Path(folder) / "languages.csv").open(encoding="utf-8", newline="") as fh:
        family = {r["ID"]: r["Family"] for r in csv.DictReader(fh)}
    size, tables = {n: len(some) for n, some in by_length(words).items()}, {}
    for language, forms in r748.language_words(Path(folder)).items():
        if language == r751.GREEK:
            continue
        pool = by_length(r751.tested("-".join(w) for w in forms))
        rng = random.Random(f"r778 {language}")
        tables[language] = [targets.table([w for n, k in size.items()
                                           for w in rng.sample(pool[n], min(k, len(pool[n])))]) for _ in range(samples)]
    mean = lambda of: r751.over_families({k: sum(map(of, some)) / samples for k, some in tables.items()}, family)
    factor = {}
    for kind in KINDS:
        for v in VOWELS:
            here = lambda key: key[0] == kind and key[2] == v
            factor[f"{kind}, {v}"] = round(mean(lambda t: sum(x for key, x in t[0].items() if here(key)))
                                           / mean(lambda t: sum(sum(q) for key, q in t[1].items() if here(key))), 3)
    r = (HERE, "R", "O")
    own = {k: least(targets.table(words), factor, *how) for k, how in LOOKS.items()}
    share = {k: {name: sum(least(t, factor, *how) <= own[k] * (1 + 1e-9) for t in some) / samples
                 for name, some in tables.items()} for k, how in LOOKS.items()}
    return {"languages": len(tables), "samples": samples, "factor": factor,
            "r_alone": round(mean(lambda t: t[0][r]) / mean(lambda t: sum(t[1][r])), 2),
            "as_small": {k: round(100 * sum(x.values()) / len(x), 2) for k, x in share.items()},
            "as_small, families alike": {k: round(100 * r751.over_families(x, family), 2) for k, x in share.items()}}


# ------------------------------------------------------------------------------------------- where the nine words stand
def value(token: str) -> float | None:
    """The number of a token of the text, or None; a fraction counts as a half here, with a known value or without."""
    return int(token) if token.isdecimal() else 0.5 if re.search("⁄|[\U00010740-\U00010755]", token) else None


def entries(tokens: list) -> list:
    """[(word, its amount or None, whether KI-RO stands over it, the number of its list)]: a new list begins after
    KU-RO, KI-RO and the like. The amount: the first number after the word, with the fraction behind it."""
    out, owed, which, near = [], False, 0, False                      # `near`: a number stands right before the token
    for t in tokens:
        if t in NO_ENTRY:
            owed, which = t == "KI-RO", which + 1
            out.append([None, None, owed, which])
        elif re.fullmatch(r"[A-Z*]\S*-\S+", t) and "+" not in t:
            out.append([t, None, owed, which])
        elif out and (x := value(t)) is not None and (out[-1][1] is None or x == 0.5 and out[-1][1] % 1 == 0 and near):
            out[-1][1] = (out[-1][1] or 0) + x
        near = value(t) is not None
    return [tuple(e) for e in out if e[0]]


def context(corpus: dict, words: list, nine: list) -> dict:
    """How many of the words with an amount on tablets stand under KI-RO, and how many in a list of ones (five entries
    or more, nine in ten of them 1)? [the nine: with, of; the other words: with, of; p of Fisher's test, one-sided]"""
    amount, owed, ones = set(), set(), set()
    for name, rec in corpus.items():
        if not rec["support"].startswith("Tablet"):
            continue
        lists = collections.defaultdict(list)
        for w, x, under, which in entries(rec["transliteratedWords"]):
            if x is not None:
                lists[which].append((w, x))
                amount.add(w)
                owed |= {w} if under else set()
        for some in lists.values():
            if len(some) >= 5 and sum(x == 1 for _, x in some) >= 0.9 * len(some):
                ones |= {w for w, _ in some}
    amount &= set(words)

    def against(group: set) -> list:
        a, n = len(amount & set(nine) & group), len(amount & set(nine))
        b, m = len((amount - set(nine)) & group), len(amount - set(nine))
        p = sum(math.comb(a + b, i) * math.comb(n + m - a - b, n - i) for i in range(a, min(n, a + b) + 1))
        return [a, n, b, m, round(p / math.comb(n + m, n), 3)]

    return {"with_an_amount": len(amount), "under KI-RO": against(owed), "in a list of ones": against(ones)}


# ------------------------------------------------------------------------------------------------------------ the count
def binomial(n: int, k: int, p: float) -> float:
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def build(of_languages: dict | None) -> dict:
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    r687 = _load("r687_for_r778", "analysis/r687_grid_consistency_minimal_pairs.py")
    words, targets = r751.linear_a(r687, CORPUS), Targets(r751.linear_b())
    plain = r687.load_la()[1]
    other_lengths = [w for w in plain if w.count("-") + 1 not in r751.LENGTHS
                     and all(map(r751.SYLLABLE.fullmatch, w.split("-")))]
    of_languages = of_languages or languages(words, targets)
    factor, rng = of_languages["factor"], random.Random(SEED)
    found = targets.pairs(words)
    nine = [w for w in found if cut(w)[1] == "R"]
    level = lambda some: [round(sum(some[g]), 1) for g in ("r", "others")]
    fair, single = kept(words, targets), own_signs(words, targets)
    with_whole, names = kept(words, targets, whole=True), kept(words, targets, "names, Knossos")
    chains = [neighbours(words, fit, targets, w) for fit in (words, words + other_lengths) for w in (0.5, 2, 8)]
    stands = {w: [k for k, r in corpus.items() if w in r["transliteratedWords"]] for w in words}
    later = [w for w in words if all(LATER.match(k) for k in stands[w])]
    older = [w for w in words if w not in later]
    parts = {}
    for name, some in (("older", older), ("later", later)):
        chances = kept(some, targets, among=words)["r"]
        k = split(targets.pairs(some))[0]
        parts[name] = {"words": len(some), "in_r": split(some)[0], "pairs_in_r": k, "by_chance": round(sum(chances), 1),
                       "p": round(at_least(k, chances), 3)}
    begins = {place: [sum(place in targets.by.get(cut(w)[0], {}).get(("R", "O"), ()) for w in words),
                      round(sum(x for t in targets.lb if t.endswith("-RO") and place in targets.lb[t]["where"]
                                for x in [_beginning(words, t)]), 1)] for place in (HERE, THERE)}
    new = [w for w in words if w[-2:] in ("RE", "RU")]
    q = {n: collections.Counter(w[-2:] for w in some) for n, some in by_length(words).items()}
    chance_of_a_word = sum(q[n][s] / len(some) for n, some in by_length(words).items() for s in ("RE", "RU")
                           for w in some if targets.pairs([f"{cut(w)[0]}-{s}"])) / len(new)
    all_of = lambda some: [a + b for a, b in zip(some["r"] + [0] * len(words), some["others"] + [0] * len(words))
                           if a + b]
    whole = targets.pairs(words, whole=True)
    r = split(words)[0]
    return {
        "round": "r778", "post_hoc": True,
        "words": {"linear_a": {str(n): len(some) for n, some in sorted(by_length(words).items())}, "in_r": r,
                  "linear_b": len(targets.lb), "at_knossos": sum(HERE in e["where"] for e in targets.lb.values()),
                  "at_knossos_in_ro": sum(t.endswith("-RO") and HERE in e["where"] for t, e in targets.lb.items())},
        "pairs": {"in_r": nine, "others": [w for w in found if w not in nine],
                  "elsewhere_in_r": [w for w in targets.pairs(words, THERE) if cut(w)[1] == "R"],
                  "elsewhere_in_r_by_chance": round(sum(kept(words, targets, THERE)["r"]), 1)},
        "by_chance": {
            "own signs": [round(sum(x for t, x in single.items() if (cut(t)[1] == "R") == is_r), 1)
                          for is_r in (True, False)],
            "beginnings kept": level(fair),
            "beginnings kept, times the factor of the languages": [
                round(factor[f"{HERE}, O"] * sum(fair[g]), 1) for g in ("r", "others")],
            "neighbours": [[min(x), max(x)] for x in zip(*chains)],
            "other sounds": other_sounds(words, targets, rng)},
        "p": {"in_r": float(f"{at_least(len(nine), fair['r']):.1g}"),
              "others_as_few": round(1 - at_least(len(found) - len(nine) + 1, fair["others"]), 3)},
        "all_consonants": {
            "pairs": len(found), "by_chance": round(sum(map(sum, fair.values())), 1),
            "p": round(at_least(len(found), all_of(fair)), 2),
            "words that Linear B has whole count too": {
                "others": split(whole)[1], "others_by_chance": level(with_whole)[1], "pairs": len(whole),
                "by_chance": round(sum(map(sum, with_whole.values())), 1),
                "p": round(at_least(len(whole), all_of(with_whole)), 2)},
            "more_pairs_at_the_rate_of_r": round((len(nine) - sum(fair["r"])) / r * (len(words) - r))},
        "names": {"in_r": split(targets.pairs(words, "names, Knossos"))[0], "by_chance": level(names)[0],
                  "p": round(at_least(split(targets.pairs(words, "names, Knossos"))[0], names["r"]), 3)},
        "beginnings that stand before -ro": begins, "by_the_book_of_1974": parts,
        "context": context(corpus, words, nine),
        "chance_of_each_pair_in_100": {w: round(100 * single[f"{w[:-1]}O"], 1) for w in nine},
        "looks": looks(words, targets, factor, rng), "languages": of_languages,
        "languages, spelled by a reviewer": SPELLED_ANEW,
        "new_words": {"in -RE and -RU": len(new), "chance_of_one": round(chance_of_a_word, 3),
                      "four_of_ten_by_chance": round(binomial(10, 4, chance_of_a_word), 3),
                      "two_signs_in_r": sum(w.count("-") == 1 and cut(w)[1] == "R" and w[-1] != "O"
                                            for w in other_lengths),
                      "five_or_more_in_r": sum(w.count("-") > 3 and cut(w)[1] == "R" for w in other_lengths)}}


def _beginning(words: list, target: str) -> float:
    """How many of the words would begin like `target` (all signs but the last) if their signs were dealt anew."""
    signs = target.split("-")
    some = [w.split("-") for w in words if w.count("-") == target.count("-")]
    return len(some) * math.prod(sum(w[i] == s for w in some) / len(some) for i, s in enumerate(signs[:-1]))


def results_lines(d: dict) -> list:
    c, p, a, n, g = d["by_chance"], d["pairs"], d["all_consonants"], d["names"], d["languages"]
    whole, parts = a["words that Linear B has whole count too"], d["by_the_book_of_1974"]
    pair = lambda x: f"{x[0]} in r, {x[1]} in the others"
    return [
        "R778 -- DO NAMES OF THE ACCOUNTS COME BACK AT KNOSSOS WITH A GREEK ENDING? (post hoc)", "",
        "PAIRS: words of three or four signs that Knossos has with -o in place of their last vowel",
        f"   {len(p['in_r'])} in r: {', '.join(p['in_r'])}",
        f"   {len(p['others'])} in the others: {', '.join(p['others'])}",
        f"   elsewhere in Linear B {len(p['elsewhere_in_r'])} in r ({', '.join(p['elsewhere_in_r'])}), by chance "
        f"{p['elsewhere_in_r_by_chance']}", "", "BY CHANCE",
        f"   own signs dealt anew place by place: {pair(c['own signs'])}",
        f"   beginnings kept, last signs dealt anew: {pair(c['beginnings kept'])}; p {d['p']['in_r']} in r; so few in "
        f"the others {d['p']['others_as_few']}; times {g['factor'][HERE + ', O']:.2f}, what the languages have beyond "
        f"it: {pair(c['beginnings kept, times the factor of the languages'])}",
        f"   made-up words with Linear A's neighbours: {' to '.join(map(str, c['neighbours'][0]))} in r, "
        f"{' to '.join(map(str, c['neighbours'][1]))} in the others",
        f"   the sounds dealt anew among signs about equally common: {pair(c['other sounds'])}",
        f"   all consonants together: {a['pairs']} for {a['by_chance']} (p {a['p']}); with words that Linear B has "
        f"whole {whole['pairs']} for {whole['by_chance']} (p {whole['p']}), without r {whole['others']} for "
        f"{whole['others_by_chance']}",
        f"   names alone, in r: {n['in_r']} for {n['by_chance']} (p {n['p']})", "",
        "IF THE GROUP IS PICKED FREELY: of 100 lists so many have as striking a group",
        *(f"   {k}: made-up lists {d['looks'][k][1]}, {g['languages']} languages {g['as_small'][k]} (families alike "
          f"{g['as_small, families alike'][k]}), spelled by a reviewer {SPELLED_ANEW[k]}; Linear A's least p "
          f"{d['looks'][k][0]}" for k in LOOKS), "",
        "BESIDE IT",
        "   beginnings that Knossos has before -ro: {}, by single signs {}; elsewhere {}, by single signs {}".format(
            *(x for place in (HERE, THERE) for x in d["beginnings that stand before -ro"][place])),
        *(f"   {k} finds: {x['pairs_in_r']} pairs in r for {x['by_chance']} (p {x['p']}); {x['words']} words, "
          f"{x['in_r']} in r" for k, x in parts.items()),
        *(f"   {k}: {x[0]} of the {x[1]}, {x[2]} of {x[3]} other words with an amount (p {x[4]})"
          for k, x in d["context"].items() if isinstance(x, list)),
        "   how rare each pair is, in 100: " + ", ".join(
            f"{w} {x}" for w, x in d["chance_of_each_pair_in_100"].items()),
        f"   new words in -RE or -RU: a pair by chance {d['new_words']['chance_of_one']} each, four of ten "
        f"{d['new_words']['four_of_ten_by_chance']}"]


def main(args: list) -> None:
    old = None if "--local" in args else json.loads(OUT_JSON.read_text(encoding="utf-8"))["languages"]
    d = json.loads(json.dumps(build(old)))
    FOLDER.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
