"""
R774, AFTER THE RUN -- WHAT DOES THE PHAISTOS DISK'S OWN VALUE REST ON? (post hoc)
====================================================================================

The registered count (r774_phaistos_disk.py, docs/R774_PHAISTOS_DISK_REGISTRATION.md) tried two arguments of B. Davis on
texts in known languages. The test of 2018 can tell one language from two (TELLS), the fit of 2026 adds little
(ADDS_LITTLE). Beside the labels it counted the Phaistos Disk: fourteen of its signs look like signs of Linear A, they
make 23 pairs of neighbours with each other, 16 of these occur in Linear A, and that is 2.12 standard deviations more
than by chance: by the words fixed beforehand it "speaks for one language". One reviewer counted everything again with a
program of their own; another held the readings behind the 16 pairs against the printed edition
(reports/r774/readings_in_print.tsv). This script makes the numbers that the documents use, with code of its own. All of
them were asked for after the outcome was known. The registered files are read and not changed; no label changes.

1. on_each_list(): the value on our list as it stands, and as the supplement of 2024 has two readings (B. Davis 2026,
   note 11): the silver pin ARKH Zf 9 with RU-RA2 for MA-RA2, and no whorls from Troy (TRO Zg 1 and 2). The run's third
   list was meant to show what these are worth, but took for granted that our corpus had dropped them. The same for
   stricter lists: whole words alone, words without a sign that J. Younger marks as doubtful.
2. one_pair(): how much one pair more or less moves the value.
3. what_it_is_worth(): for each of these values the run's own answer to "how many times as often does such a value come
   in the same language as in another", the word that follows by the rule, how often this word comes if the languages
   and texts are drawn again, and what becomes of even odds.
4. company(): does the value rest on who stands beside whom, or on signs that have many partners in both scripts? The
   second signs of the 23 pairs are exchanged by lot, so that each sign keeps the number of its partners.
5. look_alikes(): how many of the fourteen Y. Duhoux had in 1983, and how many Davis's own solution of 2026 gives
   another value; the value without the sign that both lost pairs hold.

Usage: r774_after_the_run.py            about half a minute; keeps the numbers of J. Younger's pages that are there
       r774_after_the_run.py --local    makes these as well; needs LINA_R736_INPUTS, as R774 does
"""
from __future__ import annotations

import collections
import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r774"
OUT_JSON, OUT_RESULTS = FOLDER / "after_the_run.json", ROOT / "analysis" / "r774_after_the_run_results.txt"
SEED, REWIRINGS, DRAWS = 77401, 4000, 2000
PIN, WHORLS = "ARKHZf9", ("TROZg1", "TROZg2")             # read otherwise in the supplement of 2024; left out there
OLD, NEW, FOR_DRAWS = "MI-DA-MA-RA₂", "MI-DA-RU-RA₂", "the word 'for', of 100 draws"
OLD_WORDS = {("mi", "da", "ma", "ra2"), ("pi", "mi", "ta", "ti", "ra2"), ("du", "mi", "ta", "ti", "ra2")}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


P = _load("r774_for_after_the_run", "analysis/r774_phaistos_disk.py")
CLEAR = _load("r758_for_r774", "analysis/r758_clear_readings_alone.py")


# ------------------------------------------------------------------------------------------- 1. the lists of Linear A
def as_in_the_supplement(corpus: dict) -> dict:
    """The corpus with the two readings of 2024: another word on the silver pin, no whorls from Troy"""
    pin = corpus[PIN]
    if pin["transliteratedWords"].count(OLD) != 1:
        raise SystemExit(f"R774: {PIN} does not have {OLD} once")
    words = [NEW if w == OLD else w for w in pin["transliteratedWords"]]
    return {k: {**rec, "transliteratedWords": words} if k == PIN else rec
            for k, rec in corpus.items() if k not in WHORLS}


def words_of(corpus: dict, marked: dict | None = None, whole: bool = False) -> dict:
    """{word or unbroken piece of two to ten signs: the inscriptions that have it}, as the run reads them; whole: whole
    words alone; marked: {inscription: places of words that hold a doubtful sign}, which are left out"""
    out = collections.defaultdict(list)
    for name, rec in corpus.items():
        for i, (token, glyphs) in enumerate(zip(rec["transliteratedWords"], rec["words"])):
            if "-" not in token or marked and i in marked.get(name, ()):
                continue
            pieces, complete = P.unbroken(token, glyphs)
            for w in pieces if complete or not whole else ():
                if len(w) <= P.LONGEST:
                    out[w].append(name)
    return dict(out)


def pairs_of_the_disk(disk) -> list:
    """The pairs of the fourteen look-alikes of 2018 with each other, with the values of their shapes"""
    return sorted((disk.shape[a], disk.shape[b]) for a, b in disk.among(disk.first))


def count(pairs: list, words) -> dict:
    inside = P.pairs_of(words)
    return {"of": len(pairs), "occur": sum(p in inside for p in pairs), "value": round(P.value(pairs, inside), 4)}


def on_each_list(corpus: dict, pairs: list) -> dict:
    marks, out = CLEAR.align(corpus, P.table(CLEAR.MARKS))[0], {}
    later = as_in_the_supplement(corpus)
    for name, how in (("as in the run", {}), ("whole words alone", {"whole": True}),
                      ("words without a sign marked as doubtful", {"marked": marks}),
                      ("whole words without such a sign", {"whole": True, "marked": marks})):
        out[name] = {"our corpus": count(pairs, words_of(corpus, **how)),
                     "with the two readings of 2024": count(pairs, words_of(later, **how))}
    return out


def on_youngers_pages(pairs: list) -> dict:
    """The same for the list of J. Younger's pages, read as in the run; ti-i stands there in one word of ZA 6, the last
    sign of which Younger writes in another way and doubts"""
    P.need(*P.YOUNGER_PAGES)
    words = P.younger(P.local(P.YOUNGER_PAGES[0]).parent)
    if not OLD_WORDS <= words:
        raise SystemExit("R774: J. Younger's pages do not have the three words")
    later = words - OLD_WORDS | {("mi", "da", "ru", "ra2")}
    return {"as in the run": count(pairs, words), "with the two readings of 2024": count(pairs, later),
            "and without the doubted ti-i": count(pairs, {w for w in later if ("ti", "i") not in zip(w, w[1:])})}


# ----------------------------------------------------------------------------------------------------- 2. a single pair
def one_pair(corpus: dict, pairs: list) -> dict:
    words, later = words_of(corpus), as_in_the_supplement(corpus)
    inside, at = P.pairs_of(words), collections.defaultdict(set)
    for w, names in words.items():
        for p in set(zip(w, w[1:])) & set(pairs):
            at[p] |= {tablet(name) for name in names}
    span = lambda some: [round(min(some), 2), round(max(some), 2)]
    return {"lost": ["-".join(p) for p in sorted(at) if p not in P.pairs_of(words_of(later))],
            "in one inscription alone": ["-".join(p) for p in sorted(at) if len(at[p]) == 1],
            "without any one of those that occur": span([P.value(pairs, inside - {p}) for p in at]),
            "with any one of the others": span([P.value(pairs, inside | {p}) for p in set(pairs) - set(at)])}


def tablet(name: str) -> str:
    """The name of an inscription without the letter of its side"""
    return name[:-1] if name[-1] in "abcd" and name[-2:-1].isdigit() else name


# --------------------------------------------------------------------------------------- 3. what such a value is worth
def what_it_is_worth(value: float, run: dict, known: dict, rng: random.Random) -> dict:
    times = P.standing(P.BAR, value, run["like"], run["same"], known)["times"]
    low, high = P.span(times)
    drawn = collections.Counter(drawn_again(value, run, known, rng, DRAWS))
    after = lambda odds: round(100 * odds / (1 + odds))
    return {"times as often": {k: round(x, 2) for k, x in times.items()}, "word": P.form(run["first"], times),
            FOR_DRAWS: round(100 * drawn[P.FOR] / DRAWS),
            "even odds become, of 100": [after(low), after(high)]}


def drawn_again(value: float, run: dict, known: dict, rng: random.Random, draws: int):
    """The word that such a value gets if the languages (with their texts and names), or the texts of the three kinds
    in the same language, are drawn again with replacement"""
    of = P.worlds(P.BAR, run["like"], run["same"], known)
    others = sorted(z for values in of[P.RIGHT].values() for z in values)
    edge = len(others) // 40
    near = min(max(value, others[edge]), others[-1 - edge])
    share = {world: [100 * sum(abs(z - near) <= P.NEAR for z in v) / len(v) for v in some.values()]
             for world, some in of.items()}
    size = {world: len(some[""]) for world, some in of.items() if "" in some}
    for _ in range(draws):
        rate = {}
        for world, values in share.items():
            if world in size:                                                    # one kind of texts: draw the texts
                rate[world] = 100 * rng.binomialvariate(size[world], values[0] / 100) / size[world]
            else:                                                                 # many languages: draw the languages
                rate[world] = sum(rng.choices(values, k=len(values))) / len(values)
        there = max(rate[P.RIGHT], 50 / len(others))
        yield P.form(run["first"], {w: x / there for w, x in rate.items() if w not in (P.RIGHT, P.NOTHING)})


# ----------------------------------------------------------------------------------------- 4. partners, or their number
def exchanged(pairs: list, rng: random.Random) -> list:
    """The pairs with their second signs exchanged by lot, two at a time: no pair twice, and each sign with as many
    partners after it and before it as it had"""
    pairs, there = list(pairs), set(pairs)
    for _ in range(10 * len(pairs)):
        i, j = int(rng.random() * len(pairs)), int(rng.random() * len(pairs))
        (a, b), (c, d) = pairs[i], pairs[j]
        if a != c and b != d and (a, d) not in there and (c, b) not in there:
            there -= {(a, b), (c, d)}
            there |= {(a, d), (c, b)}
            pairs[i], pairs[j] = (a, d), (c, b)
    return pairs


def company(disk, words, rng: random.Random) -> dict:
    """In how many of 100 rewirings of the 23 pairs as many occur, and how many on average"""
    inside, own = P.pairs_of(words), pairs_of_the_disk(disk)
    occur = lambda pairs: sum(p in inside for p in pairs)
    mine, found = occur(own), [occur(exchanged(own, rng)) for _ in range(REWIRINGS)]
    return {"occur": mine, "in rewirings": round(sum(found) / len(found), 1),
            "of 100 rewirings as many": round(100 * sum(x >= mine for x in found) / len(found))}


# ------------------------------------------------------------------------------------------------- 5. the look-alikes
def look_alikes(disk, words) -> dict:
    inside, first = P.pairs_of(words), disk.first
    among = lambda signs: sorted((disk.shape[a], disk.shape[b]) for a, b in disk.among(signs))
    told = lambda pairs: {"of": len(pairs), "occur": sum(p in inside for p in pairs),
                          "value": round(P.value(pairs, inside), 2)}
    return {"of 2018": len(first), "of these in Y. Duhoux 1983 too": sum(disk.nine.get(s) == disk.shape[s]
                                                                         for s in first),
            "with another value in Davis's solution of 2026": {s: [disk.shape[s], disk.solution[s]] for s in sorted(
                first) if disk.solution[s] != disk.shape[s]},
            "without sign 45, the look-alike of ra2": told(among(first - {"45"})),
            "Duhoux's nine alone": told(sorted((disk.nine[a], disk.nine[b]) for a, b in disk.among(disk.nine)))}


# ----------------------------------------------------------------------------------------------------------- the report
def build(younger: dict | None) -> dict:
    corpus, known, run = (json.loads(p.read_text(encoding="utf-8")) for p in (P.CORPUS, P.KNOWN_JSON, P.OUT_JSON))
    disk = P.the_disk()
    pairs, later = pairs_of_the_disk(disk), as_in_the_supplement(corpus)
    lists = on_each_list(corpus, pairs)
    younger = on_youngers_pages(pairs) if younger is None else younger
    ours = lists["as in the run"]
    values = {"our corpus": ours["our corpus"]["value"],
              "our corpus with the two readings of 2024": ours["with the two readings of 2024"]["value"],
              **{f"J. Younger's pages, {name}": x["value"] for name, x in younger.items()}}
    by_shape = next(r for r in known["texts"] if r["case"] == f"by shape, {P.OWN} against the rest")
    beside = run["beside"][P.BAR_TURNED]["reach"]
    return json.loads(json.dumps({
        "round": "r774", "post_hoc": True, "lists": lists, "younger": younger, "one_pair": one_pair(corpus, pairs),
        "worth": {name: {"value": v, **what_it_is_worth(v, run, known, random.Random(f"{SEED} {name}"))}
                  for name, v in values.items()},
        "company": {name: company(disk, words_of(some), random.Random(f"{SEED} company")) for name, some in (
            ("our corpus", corpus), ("with the two readings of 2024", later))},
        "look_alikes": look_alikes(disk, words_of(corpus)),
        "miss the bar, of 100 texts": {P.NAMES: 100 - round(run["first"]["same"]),
                                       P.OWN: 100 - round(by_shape[P.BAR]["reach"])},
        "backwards": {"value": run["the_disk"][P.BAR_TURNED], **{k: round(beside[k], 1) for k in (P.OWN, P.RIGHT)}},
    }, ensure_ascii=False))


def results_lines(d: dict) -> list:
    told = lambda x: f"{x['occur']} of {x['of']} pairs occur, value {x['value']:.2f}"
    words = {P.FOR: "speaks for one language", P.NEITHER: "decides nothing", P.AGAINST: "speaks rather against"}
    lines = ["R774, AFTER THE RUN -- WHAT DOES THE PHAISTOS DISK'S OWN VALUE REST ON? (post hoc)", "",
             "THE VALUE OF 2018 ON SEVERAL LISTS OF LINEAR A"]
    for name, x in d["lists"].items():
        lines += [f"   {name}: {told(x['our corpus'])}; with the two readings of 2024 "
                  f"{told(x['with the two readings of 2024'])}"]
    lines += [f"   J. Younger's pages, {name}: {told(x)}" for name, x in d["younger"].items()]
    one = d["one_pair"]
    lines += ["", f"ONE PAIR. Lost with the two readings: {', '.join(one['lost'])}. In one inscription alone: "
              f"{', '.join(one['in one inscription alone'])}",
              "   the value without any one of the pairs that occur: {:.2f} to {:.2f}; with any one of the others "
              "{:.2f} to {:.2f}".format(*(x for key in ("without any one of those that occur",
                                                        "with any one of the others") for x in one[key])),
              "", "WHAT SUCH A VALUE IS WORTH: how many times as often it comes in the same language as in another"]
    for name, x in d["worth"].items():
        low, high = min(x["times as often"].values()), max(x["times as often"].values())
        lines += [f"   {x['value']:.2f} ({name}): {low:.2f} to {high:.2f} times: {words[x['word']]}; if languages and "
                  f"texts are drawn again, 'speaks for' comes in {x[FOR_DRAWS]} of 100 draws; even odds become "
                  "{} to {} of 100".format(*x["even odds become, of 100"])]
    lines += ["", "WHO STANDS BESIDE WHOM, or how many partners a sign has? If each gets others, but as many:"]
    lines += [f"   {name}: {x['occur']} pairs occur, in the rewirings {x['in rewirings']:.1f} on average, as many in "
              f"{x['of 100 rewirings as many']} of 100" for name, x in d["company"].items()]
    look = d["look_alikes"]
    lines += ["", f"THE {look['of 2018']} LOOK-ALIKES: {look['of these in Y. Duhoux 1983 too']} are in Y. Duhoux 1983 "
              "too; Davis's solution of 2026 gives another value to "
              + ", ".join(f"{s} ({a}, now {b})" for s, (a, b) in look[
                  "with another value in Davis's solution of 2026"].items()),
              "   without sign 45, the look-alike of ra2: " + told(look["without sign 45, the look-alike of ra2"]),
              "   Duhoux's nine alone: {occur} of {of} pairs occur, too few for a value".format(**look["Duhoux's nine alone"]),
              "", "OF 100 TEXTS IN THE LANGUAGE OF THEIR LIST SO MANY MISS THE BAR, 2: " + ", ".join(
                  f"{k} {v}" for k, v in d["miss the bar, of 100 texts"].items())]
    back = d["backwards"]
    lines += [f"BACKWARDS the Disk has {back['value']:.2f}; of 100 texts made like it as many: Linear A's own words "
              f"{back[P.OWN]}, texts in other languages {back[P.RIGHT]}"]
    return lines


def main(args: list) -> None:
    if args not in ([], ["--local"]):
        raise SystemExit(__doc__)
    if not args and not OUT_JSON.is_file():
        raise SystemExit("R774: the numbers of J. Younger's pages are not there yet; run it with --local")
    d = build(None if args else json.loads(OUT_JSON.read_text(encoding="utf-8"))["younger"])
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
