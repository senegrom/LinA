"""
R767, AFTER THE RUN -- WHAT THE SMALL SURPLUS HANGS ON, AND WHAT IT FITS (post hoc)
===================================================================================

The registered count (r767_two_consonants.py, docs/R767_TWO_CONSONANTS_REGISTRATION.md) found the same vowel in 26 of
71 pairs of a stop and r or s in the words of Linear A, where chance gives 18. The surplus D, 0.12, lies between its
two lines, 0.05 and 0.30: OPEN. Three reviewers counted this again with code of their own and got the same. This script
makes the numbers of their reviews that the documents use, once more and with code of its own. All of them were
asked for after the outcome was known. The registered files are read and not changed; nothing here changes the label.

1. without_doubtful_pairs(): reports/r767/the_71_pairs.tsv has every tested pair with its documents and says which ones
   hang on a doubtful sign, division or word. The rules for that were written down before the count without these
   pairs, but by a reader who had seen which pairs are alike. Beside it: without the two words with *21F, which the
   program takes for QI. (The registration's text does not say so; the program that it holds by its hash does.)
   clear_readings(): the registered side count without the words that J. Younger marks reads his marks from Zolden's
   table (data/external/zolden/underdots.tsv). At least eleven of them are missing there, as his pages show; the count
   is made without these words as well.
2. each_family_once(): forms of one word, such as SU-KI-RI-TA and SU-KI-RI-TE-I-JA, are not two cases. Pairs of the
   same two signs count once if the sign before them or the sign after them is the same as well ("close"), or if they
   stand at the beginning of their words ("main": both rules), or always ("every pair once"). The tested pairs and the
   others alike, and a special sign counts as the plain one (TA2 as TA). The three rules were written down before the
   first count with them. Beside it the same for the archives of Linear B.
3. what_it_fits(): how often does a trial of Linear A's size have a D near its own, from 0.09 to 0.16? In samples of
   the tablets of Knossos and Pylos, as they stand and with wrong sounds; in the words of other languages, written by
   Linear B's rule, as on Cyprus and in six other ways; and in their words without such clusters. It needs files that
   are not in the repository; --local makes it and keeps it in reports/r767/what_it_fits.json. rows_for_the_record()
   makes the table of section 63 from it.

Usage: r767_after_the_run.py            some seconds
       r767_after_the_run.py --local    some minutes; needs LINA_LINEARB_JS and LINA_NORTHEURALEX, as R767 does
"""
from __future__ import annotations

import importlib.util
import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r767"
PAIRS_TSV, FITS = FOLDER / "the_71_pairs.tsv", FOLDER / "what_it_fits.json"
OUT_JSON = FOLDER / "after_the_run.json"
OUT_RESULTS = ROOT / "analysis" / "r767_after_the_run_results.txt"
SEED, NEAR = 76701, (0.09, 0.16)
RULES = ("close", "main", "every pair once")
E_AND_O = "half of the e written as i, half of the o as a"
# words with a sign that J. Younger marks (his pages, last state of 2023) and Zolden's table does not have
MARKS_MISSING = ("a-ra-tu-me", "a-sa-da-ka", "a-sa-su-ma-i-se", "ja-i-nwa-za", "je-ta-na", "ko-mu",
                 "na-ma-ma-ti-ti-*319", "ni-ja-nu", "qi-ri-tu-qa", "ri-qe-ti-a-sa-sa-ra-*325", "ti-du")


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


P = _load("r767_for_after_the_run", "analysis/r767_two_consonants.py")


def told(tested: list, others: list) -> dict:
    (like, expected, k), other = P.share(tested), P.share(others)[2]
    return {"tested": len(tested), "like": like, "expected": round(expected, 1), "p": round(P.exact_p(tested), 4),
            "K": round(k, 3), "others": len(others), "K_others": round(other, 3), "D": round(k - other, 3)}


# ------------------------------------------------------------------------------------------------- 1, doubtful readings
def table() -> list:
    """The rows of the table of the 71 pairs"""
    lines = [x for x in PAIRS_TSV.read_text(encoding="utf-8").splitlines() if x and not x.startswith("#")]
    head = lines[0].split("\t")
    return [dict(zip(head, x.split("\t"))) for x in lines[1:]]


def named(p: tuple) -> str:
    """The two signs of a pair, as the corpus writes them"""
    return "-".join(p[4].split("-")[p[5]:p[5] + 2]).upper()


def without_doubtful_pairs(words: list, rows: list) -> dict:
    x = P.pairs(words)
    doubt = {(w.strip(), r["pair"]): r["doubt"] for r in rows for w in r["words"].split(",")}
    kept = [p for p in x["tested"] if not doubt[p[4].upper(), named(p)]]
    sure = [p for p in x["tested"] if "QI" not in named(p)]
    return {"all": told(x["tested"], x["others"]), "without_doubtful_pairs": told(kept, x["others"]),
            "doubtful": {"pairs": len(x["tested"]) - len(kept), "like": P.share(x["tested"])[0] - P.share(kept)[0]},
            "without_the_words_with_21F": told(sure, [p for p in x["others"] if "QI" not in named(p)])}


def clear_readings(corpus: dict) -> dict:
    doubtful, _ = _load("r758_for_after_the_run", "analysis/r758_clear_readings_alone.py").align(
        corpus, P.R761.table(P.R761.MARKS))
    clear, out = list(P.whole_words(corpus, doubtful)), {}
    for name, words in (("as_registered", clear), ("without_the_eleven", [w for w in clear if w not in MARKS_MISSING])):
        x = P.pairs(words)
        out[name] = {"words": len(words), **told(x["tested"], x["others"])}
    return out


# ------------------------------------------------------------------------------------------------- 2, families of words
def plain(sign: str) -> str:
    """A special sign as the plain one (RA2 as RA); a sign without a known sound as itself"""
    return "".join(P.sound(sign) or (sign,))


def families(some: list, rule: str) -> list:
    """The pairs in groups; each group is one case. If one pair belongs with two groups, all three are one."""
    groups = []
    for p in some:
        signs, i = [plain(s) for s in p[4].split("-")], p[5]
        two = signs[i], signs[i + 1]
        if rule == "every pair once":
            keys = {two}
        else:
            keys = {(*two, "before", signs[i + 2])}
            if i:
                keys.add((*two, "after", signs[i - 1]))
            elif rule == "main":
                keys.add((*two, "at the beginning"))
        same = [g for g in groups if g[0] & keys]
        groups = [g for g in groups if not g[0] & keys]
        groups.append((keys.union(*(g[0] for g in same)), [q for g in same for q in g[1]] + [p]))
    return [g[1] for g in groups]


def each_family_once(words: list) -> dict:
    x, out = P.pairs(words), {}
    for rule in RULES:
        tested, others = (families(x[kind], rule) for kind in ("tested", "others"))
        out[rule] = {**told([g[0] for g in tested], [g[0] for g in others]),
                     "taken_together": sorted(sorted({p[4].upper() for p in g}) for g in tested if len(g) > 1)}
    return out


def in_the_archives() -> dict:
    """D of the archives of Linear B as they stand and by the rules for families"""
    out = {}
    for name, sites in P.ARCHIVES.items():
        words = P.words_of(*sites)
        x = P.pairs(words)
        out[name] = {"as it stands": told(x["tested"], x["others"])["D"],
                     **{rule: v["D"] for rule, v in each_family_once(words).items()}}
    return out


# ------------------------------------------------------------------------------------------------------ 3, what it fits
def difference(two: tuple) -> float:
    return P.share(two[0])[2] - P.share(two[1])[2]


def near(found: list, own: float) -> dict:
    of = lambda hit: round(100 * sum(map(hit, found)) / len(found), 1)
    return {"trials": len(found), "near_it": of(lambda d: NEAR[0] <= d <= NEAR[1]),
            "as_low_or_lower": of(lambda d: d <= own), "middle": round(statistics.median(found), 2)}


def in_linear_b(own: float, rng: random.Random, samples: int = 1000) -> dict:
    out = {}
    for state in (P.AS_IT_IS, P.A_TENTH, P.A_FIFTH, "a third of the text misread", E_AND_O):
        change = P.STATES[state][0] or (lambda words, _: words)
        out[state] = {name: near([difference(P.cut(P.by_length(change(P.as_it_came(some, rng), rng)), rng))
                                  for _ in range(samples)], own) for name, some in P.tablets().items()}
    return out


def in_languages(own: float, rng: random.Random, trials: int = 80) -> dict:
    """As R767's known cases: every language whose list has enough pairs, 80 trials each"""
    by_share, ways = {name: [] for name in P.SHARES}, {}
    for way in P.WAYS:                                                  # the last one, no_clusters, by Linear B's rule
        found = []
        for _, words in P.languages().values():
            signs = P.in_this_way(words, way)
            r, s = (sum(p[2] == d for p in P.pairs(signs)["tested"]) for d in "rs")
            if r < 10 or s < 5 or r + s < 25:
                continue
            pool = P.by_length(signs)
            some = [difference(P.cut(pool, rng)) for _ in range(trials)]
            found += some
            if way == "linear_b":
                share = P.for_two_consonants(signs.values())
                by_share[P.SHARES[sum(share >= line for line in (0.15, 0.30, 0.45))]] += some
        ways[way] = found
    return {"by_the_rule_and_the_share_of_clusters": {name: near(some, own) for name, some in by_share.items()},
            "by_way": {way: near(some, own) for way, some in ways.items()},
            "in_six_other_ways": near([d for way in P.SIX for d in ways[way]], own)}


# ----------------------------------------------------------------------------------------------------------- the report
def rows_for_the_record(fits: dict) -> list:
    """The table of section 63: so many of 100 trials have a D near Linear A's"""
    whole = lambda x: f"{round(x, 1):g}" if x < 1 else str(int(x + 0.5))
    b, share = fits["linear_b"], fits["languages"]["by_the_rule_and_the_share_of_clusters"]
    many, ways = [share[name] for name in P.SHARES[2:]], fits["languages"]["by_way"]
    six, two = [ways[way]["near_it"] for way in P.SIX], lambda state: ", ".join(
        whole(x["near_it"]) for x in b[state].values())
    rows = [("written by Linear B's rule: the tablets of Knossos, of Pylos", two(P.AS_IT_IS)),
            ("with a tenth of the text misread", two(P.A_TENTH)), ("with a fifth", two(P.A_FIFTH)),
            ("with a third", two("a third of the text misread")),
            ("other languages, two consonants in 30% of the pairs or more",
             whole(sum(x["near_it"] * x["trials"] for x in many) / sum(x["trials"] for x in many))),
            ("in 15 to 30%", whole(share["0.15 to 0.30"]["near_it"])),
            ("in fewer", whole(share["under 0.15"]["near_it"])),
            ("**written in six other ways**", f"{whole(fits['languages']['in_six_other_ways']['near_it'])} "
                                              f"({whole(min(six))} to {whole(max(six))})"),
            ("**words without such clusters**", whole(ways["no_clusters"]["near_it"]))]
    return ["| | of 100 |", "|---|---:|", *(f"| {a} | {n} |" for a, n in rows)]


def words_of_linear_a() -> list:
    return list(P.whole_words(json.loads(P.CORPUS.read_text(encoding="utf-8"))))


def build() -> dict:
    words = words_of_linear_a()
    return {"round": "r767", "post_hoc": True, **without_doubtful_pairs(words, table()),
            "clear_readings": clear_readings(json.loads(P.CORPUS.read_text(encoding="utf-8"))),
            "each_family_once": each_family_once(words), "families_in_linear_b": in_the_archives()}


def in_a_line(x: dict) -> str:
    return (f"{x['like']} of {x['tested']} alike, by chance {x['expected']:.1f} (p {x['p']:.4f}); K {x['K']:.2f}, "
            f"others {x['K_others']:.2f} ({x['others']}), D {x['D']:.2f}")


def results_lines(d: dict, fits: dict) -> list:
    out = ["R767, AFTER THE RUN -- WHAT THE SMALL SURPLUS HANGS ON, AND WHAT IT FITS (post hoc)", "",
           f"AS REGISTERED: {in_a_line(d['all'])}", "",
           f"DOUBTFUL READINGS (reports/r767/the_71_pairs.tsv): {d['doubtful']['pairs']} pairs, "
           f"{d['doubtful']['like']} of them alike",
           f"   without them: {in_a_line(d['without_doubtful_pairs'])}",
           f"   without the words with *21F, read as QI: {in_a_line(d['without_the_words_with_21F'])}",
           f"   clear readings alone, as registered: {in_a_line(d['clear_readings']['as_registered'])}",
           "      without eleven words more that Younger marks and the table lacks: "
           f"{in_a_line(d['clear_readings']['without_the_eleven'])}", "",
           "EACH FAMILY OF WORDS ONCE"]
    for rule, x in d["each_family_once"].items():
        out.append(f"   {rule}: {in_a_line(x)}")
        out.append("      taken together: " + "; ".join(" = ".join(g) for g in x["taken_together"]))
    out += ["   the same for Linear B, D: " + "; ".join(
        f"{name} " + ", ".join(f"{rule} {v:.2f}" for rule, v in x.items())
        for name, x in d["families_in_linear_b"].items()), "",
            f"WHAT IT FITS: a D from {NEAR[0]:.2f} to {NEAR[1]:.2f} in so many of 100 trials of Linear A's size (in "
            "brackets: a D as low as Linear A's or lower)", "   the tablets of Knossos and of Pylos"]
    say = lambda x: f"{x['near_it']:g} ({x['as_low_or_lower']:g})"
    out += [f"      {state}: " + ", ".join(say(x) for x in v.values()) for state, v in fits["linear_b"].items()]
    out.append("   other languages, by Linear B's rule; the share of the pairs that stand for two consonants")
    out += [f"      {name}: {say(x)}"
            for name, x in fits["languages"]["by_the_rule_and_the_share_of_clusters"].items()]
    out.append(f"   other languages, in six other ways: {say(fits['languages']['in_six_other_ways'])}")
    out.append("   by the way of writing (WAYS in r767_two_consonants.py; no_clusters: words without such clusters)")
    return out + [f"      {way}: {say(x)}" for way, x in fits["languages"]["by_way"].items()]


def write(path: Path, x) -> None:
    text = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, indent=1) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def main(args: list) -> None:
    d = build()
    if args == ["--local"]:
        own = d["all"]["D"]
        write(FITS, {"near": NEAR, "own": own, "linear_b": in_linear_b(own, random.Random(f"{SEED}, Linear B")),
                     "languages": in_languages(own, random.Random(f"{SEED}, languages"))})
    text = "\n".join(results_lines(d, json.loads(FITS.read_text(encoding="utf-8")))) + "\n"
    write(OUT_JSON, d)
    write(OUT_RESULTS, text)
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
