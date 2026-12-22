"""
R751 -- WORDS IN BOTH SCRIPTS: DO LINEAR A'S WORDS STAND IN LINEAR B MORE OFTEN THAN THEIR SIGNS ALONE WOULD GIVE?
(registered: docs/R751_WORDS_IN_BOTH_SCRIPTS_REGISTRATION.md)
=================================================================================================================

Why. Eleven words of three signs or more are written alike in Linear A and Linear B; with the consonants dealt anew
among the signs it is two (R683, R750). That shows that the sound values fit. It does not show that the words are
shared: common syllables are common in both scripts, and words made of them meet by chance. How many do?

The expected number. OWN: Linear A's own words of three and of four plain syllables, their signs dealt anew among them
place by place, would meet so many words of Linear B (exact, dealt()). Real words are no such mixture: their signs hang
together. How much this moves the number is measured on the words of 106 languages (NorthEuraLex 0.9 without Greek, in
the spelling of R748): RATIO, the words of Linear B that they meet over the words that their own signs would, both as
means over the families of languages. Linear A's expected number is OWN x RATIO, with one RATIO for both lengths, and
another one for T2.

  T1  whole words: how likely are as many as Linear A has, or more? The same without the three names of Cretan places.
  T2  the same signs but for the vowel of the last one (a word that is there whole does not count).
  T3  where the met words of Linear B stand: at Knossos alone or on the mainland alone, against the share that Linear
      A's own signs would give. The three places are left out. Not read where neither T1 nor T2 gives MORE.
  T5  a description, no test: how often Linear A has U where Linear B has O among the pairs of T2.

The rules are in LINES. planted() says how large a share of shared words T1 would see.
(T4 of the first draft, whether the met words are names, is left out: R644 and R683 have answered it.)

Usage: LINA_NORTHEURALEX=<folder with forms.csv and languages.csv> r751_words_in_both_scripts.py    (under a minute)
"""
from __future__ import annotations

import collections
import csv
import hashlib
import importlib.util
import json
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
LINEAR_B = ROOT / "data" / "external" / "zolden"
OUT_JSON = ROOT / "reports" / "r751" / "words_in_both_scripts.json"
OUT_RESULTS = ROOT / "analysis" / "r751_words_in_both_scripts_results.txt"
SYLLABLE = re.compile(r"([DJKMNPQRSTWZ]?)([AEIOU])")
LENGTHS = (3, 4)
KINDS = ("whole", "last vowel")
LINES = {"more": 0.01, "yes": 0.01, "hint": 0.05}
PLACES = {"PA-I-TO", "SE-TO-I-JA", "SU-KI-RI-TA"}
GREEK = "ell"
KNOSSOS = {"KN", "Knossos"}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# --------------------------------------------------------------------------------------------------------- the words
def tested(words) -> list:
    """The different words of three or four plain syllables."""
    return sorted(t for t in set(words) if len(t.split("-")) in LENGTHS and all(map(SYLLABLE.fullmatch, t.split("-"))))


def linear_a(r687, corpus: Path) -> list:
    r687.CORPUS = corpus
    return tested(r687.load_la()[1])


def linear_b(folder: Path = LINEAR_B) -> dict:
    """{word: {"where": the regions, "name": whether it stands in a name slot}} of both digitised lists."""
    out = {}
    for lexicon, slots in (("lb_lexicon.tsv", "lb_name_slots.tsv"), ("lb2_lexicon.tsv", "lb2_name_slots.tsv")):
        with (folder / slots).open(encoding="utf-8", newline="") as fh:
            names = {row["word"].upper() for row in csv.DictReader(fh, delimiter="\t")}
        with (folder / lexicon).open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                entry = out.setdefault(row["word"].upper(), {"where": set(), "name": False})
                entry["where"] |= {"Knossos" if s in KNOSSOS else "elsewhere" for s in row["sites"].split(",") if s}
                entry["name"] |= row["word"].upper() in names
    return {t: out[t] for t in tested(out)}


# --------------------------------------------------------------------------------------------------------- what is met
def met(word: str, lb: dict) -> tuple:
    """('whole', [the word]) or ('last vowel', [the words that differ in the vowel of the last sign]) or ('', [])."""
    if word in lb:
        return "whole", [word]
    head, _, last = word.rpartition("-")
    consonant, vowel = SYLLABLE.fullmatch(last).groups()
    others = [t for t in (f"{head}-{consonant}{v}" for v in "AEIOU" if v != vowel) if t in lb]
    return ("last vowel", others) if others else ("", [])


def meetings(words: list, lb: dict) -> dict:
    """{kind: {word: the words of Linear B that it meets}}."""
    found = {kind: {} for kind in KINDS}
    for t in words:
        kind, there = met(t, lb)
        if kind:
            found[kind][t] = there
    return found


def targets(lb: dict) -> dict:
    """{kind: the words that would meet Linear B in this way}."""
    return {"whole": sorted(lb), "last vowel": sorted({t[:-1] + v for t in lb for v in "AEIOU"} - set(lb))}


def dealt(words: list, wanted: list) -> dict:
    """{wanted word: how many of `words` would be this one if their signs were dealt anew among the words of one length,
    place by place}."""
    split = [t.split("-") for t in words]
    size = collections.Counter(map(len, split))
    place = collections.Counter((len(w), i, s) for w in split for i, s in enumerate(w))
    return {t: size[len(s)] * math.prod(place[len(s), i, x] / size[len(s)] for i, x in enumerate(s))
            for t in wanted if size[len(s := t.split("-"))]}


def by_length(own: dict) -> dict:
    return {n: sum(x for t, x in own.items() if len(t.split("-")) == n) for n in LENGTHS}


def binomial(n: int, p: float) -> list:
    return [math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)]


def at_least(count: int, sizes: dict, shares: dict) -> float:
    """How likely `sizes` words of each length, each met with its length's share, meet `count` words or more."""
    total = [1.0]
    for n in LENGTHS:
        one, new = binomial(sizes[n], shares[n]), [0.0] * (len(total) + sizes[n])
        for i, a in enumerate(total):
            for j, b in enumerate(one):
                new[i + j] += a * b
        total = new
    return max(0.0, 1.0 - sum(total[:count]))


def over_families(values: dict, family: dict) -> float:
    """The mean over the families of the means over their languages."""
    by = collections.defaultdict(list)
    for language, x in values.items():
        by[family[language]].append(x)
    return sum(sum(v) / len(v) for v in by.values()) / len(by)


def ratio(rows: dict, family: dict, kind: str) -> float:
    """Words met by the languages over the words that their own signs, dealt anew, would meet."""
    return (over_families({k: r[kind]["met"] for k, r in rows.items()}, family)
            / over_families({k: r[kind]["own"] for k, r in rows.items()}, family))


def language(words: list, lb: dict, wanted: dict) -> dict:
    found = meetings(words, lb)
    return {kind: {"met": len(found[kind]), "own": sum(dealt(words, wanted[kind]).values())} for kind in KINDS}


# ------------------------------------------------------------------------------------------------------- the questions
def surplus(count: int, sizes: dict, own: dict, times: float) -> dict:
    """`count` words or more, where each length's words are met at the rate of their own signs times `times`."""
    expected = {n: times * x for n, x in by_length(own).items()}
    p = at_least(count, sizes, {n: min(1.0, expected[n] / sizes[n]) for n in LENGTHS})
    return {"linear_a": count, "expected": round(sum(expected.values()), 2), "p": p,
            "label": "MORE" if p <= LINES["more"] else "NOT_SHOWN"}


def by_single_length(found: dict, own: dict, times: float) -> dict:
    """[found, expected] for each length, without a p: one RATIO for both lengths gives too few words of four signs."""
    return {f"{n} signs": [sum(len(t.split("-")) == n for t in found), round(times * x, 2)]
            for n, x in by_length(own).items()}


def region(there: list, lb: dict) -> str:
    """'Knossos' or 'elsewhere' where all the words that one word meets stand in one region alone, else ''."""
    where = set().union(*(lb[t]["where"] for t in there))
    return where.pop() if len(where) == 1 else ""


def at_knossos(found: dict, own: dict, lb: dict) -> dict:
    """T3: the met words against the share of Knossos among the words that Linear A's own signs would meet."""
    here = [region(there, lb) for kind in KINDS for t, there in found[kind].items() if t not in PLACES]
    chance = collections.Counter()
    for kind in KINDS:
        for t, x in own[kind].items():
            chance[region(met(t, lb)[1], lb)] += x
    share = chance["Knossos"] / (chance["Knossos"] + chance["elsewhere"])
    hits, of = here.count("Knossos"), here.count("Knossos") + here.count("elsewhere")
    p = sum(binomial(of, share)[hits:])
    return {"linear_a": [hits, of], "share_by_its_own_signs": round(share, 3), "p": p,
            "label": "YES" if p <= LINES["yes"] else "HINT" if p <= LINES["hint"] else "NOT_SHOWN"}


def u_for_o(found: dict, own: dict, lb: dict) -> dict:
    """T5, a description: pairs with U in Linear A and O in a word of Linear B that it meets."""
    is_one = lambda t, there: t[-1] == "U" and any(x[-1] == "O" for x in there)
    chance = [sum(x for t, x in own.items() if is_one(t, met(t, lb)[1])), sum(own.values())]
    return {"linear_a": [sum(is_one(t, there) for t, there in found.items()), len(found)],
            "share_by_its_own_signs": round(chance[0] / chance[1], 3)}


def planted(sizes: dict, own: dict, times: float) -> dict:
    """T1's line (the least number of whole words with p of 0.01 or less) and how often it is reached when a share of
    the words is Linear B's own."""
    shares = {n: min(1.0, times * x / sizes[n]) for n, x in by_length(own).items()}
    line = next(c for c in range(1, sum(sizes.values()) + 1) if at_least(c, sizes, shares) <= LINES["more"])
    return {"line": line, "reached_with_a_share_of": {
        str(s): round(at_least(line, sizes, {n: s + (1 - s) * x for n, x in shares.items()}), 2)
        for s in (0.01, 0.02, 0.03, 0.04, 0.05)}}


def analyse(words: list, lb: dict, times: dict) -> dict:
    """The questions for the words of Linear A; `times` is RATIO for each kind."""
    sizes = dict(collections.Counter(len(t.split("-")) for t in words))
    found, wanted = meetings(words, lb), targets(lb)
    own = {kind: dealt(words, wanted[kind]) for kind in KINDS}
    whole, ends = found["whole"], found["last vowel"]
    t1 = surplus(len(whole), sizes, own["whole"], times["whole"])
    t2 = surplus(len(ends), sizes, own["last vowel"], times["last vowel"])
    t3 = at_knossos(found, own, lb)
    if "MORE" not in (t1["label"], t2["label"]):
        t3["label"] = "NOT_READ"
    return {"words": {str(n): sizes[n] for n in LENGTHS}, "met": found, "questions": {
        "T1 whole words": t1,
        "T1a without the three places": surplus(len(set(whole) - PLACES), sizes, own["whole"], times["whole"]),
        "T1 by length [found, expected]": by_single_length(whole, own["whole"], times["whole"]),
        "T2 but for the last vowel": t2,
        "T3 at Knossos": t3,
        "T5 U for O (a description)": u_for_o(ends, own["last vowel"], lb),
        "planted": planted(sizes, own["whole"], times["whole"])}}


# -------------------------------------------------------------------------------------------------------------- the run
def results_lines(d: dict) -> list:
    out = ["R751 -- WORDS IN BOTH SCRIPTS (registered)",
           f"corpus: the current layer, sha256 {d['layer_sha256'][:16]}...; {d['languages']} languages of "
           f"{len(d['ratio_by_family'])} families; {d['linear_b_words']} words of Linear B",
           f"RATIO, words met by the languages over the words that their own signs would meet: {d['ratio']}", ""]
    for corpus in ("current", "uncorrected"):
        r = d[corpus]
        out.append(f"{corpus.upper()} CORPUS ({'decides' if corpus == 'current' else 'beside it, without weight'})")
        out.append(f"   words of three and of four signs: {r['words']['3']} and {r['words']['4']}")
        out += [f"   {k}: {json.dumps(v)}" for k, v in r["questions"].items()]
        for kind in KINDS:
            out.append(f"   {kind}:")
            for t, there in r["met"][kind].items():
                out.append(f"      {t}  =  " + ", ".join(
                    f"{x.lower()} ({'/'.join(d['linear_b_entries'][x]['where'])}"
                    f"{', a name' if d['linear_b_entries'][x]['name'] else ''})" for x in there))
        out.append("")
    out.append("RATIO BY FAMILY, without weight [languages, whole words, but for the last vowel]")
    out += [f"   {f}: {json.dumps(v)}" for f, v in d["ratio_by_family"].items()]
    return out


def main() -> dict:
    folder = os.environ.get("LINA_NORTHEURALEX")
    r748 = _load("r748_for_r751", "analysis/r748_other_languages_control.py")
    if not folder or any(hashlib.sha256((Path(folder) / f).read_bytes()).hexdigest() != h
                         for f, h in r748.HASHES.items()):
        raise SystemExit("R751: LINA_NORTHEURALEX must name the folder with R748's two files")
    with (Path(folder) / "languages.csv").open(encoding="utf-8", newline="") as fh:
        family = {r["ID"]: r["Family"] for r in csv.DictReader(fh)}
    lb = linear_b()
    wanted = targets(lb)
    rows = {k: language(tested("-".join(w) for w in words), lb, wanted)
            for k, words in r748.language_words(Path(folder)).items() if k != GREEK}
    times = {kind: ratio(rows, family, kind) for kind in KINDS}
    of_family = collections.defaultdict(dict)
    for k, r in rows.items():
        of_family[family[k]][k] = r
    r687 = _load("r687_for_r751", "analysis/r687_grid_consistency_minimal_pairs.py")
    d = {"round": "r751", "registered": True, "layer_sha256": hashlib.sha256(CURRENT.read_bytes()).hexdigest(),
         "languages": len(rows), "linear_b_words": len(lb), "ratio": {k: round(x, 3) for k, x in times.items()},
         "ratio_by_family": {f: [len(rs), *(round(ratio(rs, family, kind), 2) for kind in KINDS)]
                             for f, rs in sorted(of_family.items())},
         "by_language": {k: {kind: [r[kind]["met"], round(r[kind]["own"], 2)] for kind in KINDS}
                         for k, r in rows.items()},
         "current": analyse(linear_a(r687, CURRENT), lb, times),
         "uncorrected": analyse(linear_a(r687, BASELINE), lb, times)}
    used = {x for c in ("current", "uncorrected") for kind in KINDS for there in d[c]["met"][kind].values()
            for x in there}
    d["linear_b_entries"] = {t: {"where": sorted(lb[t]["where"]), "name": lb[t]["name"]} for t in sorted(used)}
    d = json.loads(json.dumps(d))
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)
    return d


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
