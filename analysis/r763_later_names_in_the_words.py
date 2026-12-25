"""
R763, A FURTHER QUESTION TRIED ON LINEAR B: could a count find the later names of Cretan places among the words of an
archive? (post hoc; nothing is counted on Linear A)
====================================================================================================================

Why. Three words of Linear A are written like names of Cretan places on the tablets of Knossos, and scholars have added
others by eye (TU-RU-SA beside Tylissos, KU-ZU-NI beside Kydonia). The lists of names by region that R763 made from the
Pleiades gazetteer would allow a count instead: do the names that Cretan places have in Greek and Roman sources stand
among the words of Linear A more often than chance gives? Before anybody looks, the count has to find what is known: the
tablets of Knossos do name Cretan places.

How. A name of three or four signs, written as a scribe of Linear B would write it (R763's column 'written'), stands
among the words if one of them has the same signs in the same order but for the last, which is free (endings differ);
o counts as u, as in R761, since Linear A hardly has signs with o. What chance gives: the second, third and fourth signs
of the names of one region and one length are dealt anew among them, place by place, so that each deal has names of the
same make. p is the share of deals that stand among the words at least as often. The words are those of Knossos and of
the other archives in Zolden's two digital lists of Linear B (data/external/zolden, as R751 reads them); samples of them
have the size of Linear A's list of words in the accounts with three signs or more.

Answer. At Knossos the Cretan names stand among the words more often than chance gives, but the names of the mainland do
so too, because Greek words and names of Greek make are alike; and in samples as small as Linear A's list the count
finds the Cretan names in a small part of the cases. So it is not made on Linear A, and more places cannot be found in
this way. This script was written after a first trial of the same day had given this answer.

Usage: r763_later_names_in_the_words.py     (standard library; about ten seconds)
"""
from __future__ import annotations

import collections
import csv
import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LISTS = ROOT / "reports" / "r763" / "lists_by_region.tsv"
OUT_JSON = ROOT / "reports" / "r763" / "later_names_in_the_words.json"
OUT_RESULTS = ROOT / "analysis" / "r763_later_names_in_the_words_results.txt"
MAINLAND = ("Peloponnese", "Central Greece and Thessaly", "North-western Greece")
DEALS, SAMPLES, SEED = 1000, 200, 763


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def signs(word: str) -> tuple:
    return tuple(s.replace("O", "U") for s in word.upper().split("-"))


def names_by_region(path: Path = LISTS) -> dict:
    """{Crete, the mainland: the different names of three or four signs, as written, o as u}"""
    out = {"Crete": set(), "the mainland": set()}
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader((x for x in fh if not x.startswith("#")), delimiter="\t"):
            where = "Crete" if row["region"] == "Crete" else "the mainland" if row["region"] in MAINLAND else None
            if where and len(signs(row["written"])) in (3, 4):
                out[where].add(signs(row["written"]))
    return {k: sorted(v) for k, v in out.items()}


def dealt(names: list, rng: random.Random) -> list:
    """The same first signs; the signs of every later place dealt anew among the names of one length."""
    out = []
    for size in sorted({len(n) for n in names}):
        places = [list(p) for p in zip(*(n for n in names if len(n) == size))]
        for p in places[1:]:
            rng.shuffle(p)
        out += zip(*places)
    return out


def standing(names: list, words) -> int:
    """How many of the names have a word with the same signs but for the last."""
    heads = {w[:-1] for w in words}
    return sum(n[:-1] in heads for n in names)


def count(names: list, words, deals: list) -> dict:
    seen, chance = standing(names, words), [standing(d, words) for d in deals]
    return {"names": len(names), "stand_among_the_words": seen, "by_chance": round(sum(chance) / len(chance), 1),
            "p": round((1 + sum(c >= seen for c in chance)) / (1 + len(chance)), 4)}


def build(lists: Path = LISTS) -> dict:
    r751 = _load("r763_r751", "analysis/r751_words_in_both_scripts.py")
    lb, names, rng = r751.linear_b(), names_by_region(lists), random.Random(SEED)
    words = {site: sorted({signs(w) for w, e in lb.items() if site in e["where"]}) for site in ("Knossos", "elsewhere")}
    deals = {region: [dealt(ns, rng) for _ in range(DEALS)] for region, ns in names.items()}
    paper = json.loads((ROOT / "reports/r750/short_paper_numbers.json").read_text(encoding="utf-8"))
    size = paper["last_vowels"]["linear_a_e"][1]
    found = collections.Counter()
    for _ in range(SAMPLES):
        p = count(names["Crete"], rng.sample(words["Knossos"], size), deals["Crete"][:300])["p"]
        found.update([line for line in (0.01, 0.05) if p < line])
    return {"round": "r763", "post_hoc": True, "nothing_is_counted_on_linear_a": True,
            "words": {k: len(v) for k, v in words.items()},
            "whole_lists": {site: {region: count(names[region], words[site], deals[region]) for region in names}
                            for site in words},
            "samples_of_linear_a_size": {"words": size, "samples": SAMPLES,
                                         "found_at_0.01_pct": round(100 * found[0.01] / SAMPLES),
                                         "found_at_0.05_pct": round(100 * found[0.05] / SAMPLES)}}


def text(d: dict) -> str:
    out = ["R763, LATER NAMES OF PLACES AMONG THE WORDS OF AN ARCHIVE OF LINEAR B (post hoc; nothing on Linear A)", ""]
    for site, regions in d["whole_lists"].items():
        for region, c in regions.items():
            out.append(f"words of {site} ({d['words'][site]:,}), names of {region}: {c['stand_among_the_words']} of "
                       f"{c['names']} stand among them, by chance {c['by_chance']}, p {c['p']}")
    s = d["samples_of_linear_a_size"]
    out += ["", f"samples of {s['words']} words of Knossos: the Cretan names are found at p < 0.01 in "
                f"{s['found_at_0.01_pct']} of 100, at p < 0.05 in {s['found_at_0.05_pct']}"]
    return "\n".join(out) + "\n"


def main() -> None:
    d = build()
    OUT_JSON.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text(text(d), encoding="utf-8", newline="\n")
    sys.stdout.reconfigure(encoding="utf-8")
    print(text(d))


if __name__ == "__main__":
    main()
