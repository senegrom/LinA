"""
R754 -- THE NAMES OF THE VESSELS ON HT 31: WHAT CAN FIVE WORDS CARRY? (post hoc; no label)
==========================================================================================

Why. HT 31 writes words on and beside drawn vessels: QA-PA3, SU-PU, KA-RO-PA3, SU-PA3-RA, PA-TA-QE. C. H. Gordon (1966,
section 115) took the first four for Semitic names of vessels, and T. di Mino (2026) all five. It is the best known
argument that a word of Linear A can be understood, because the drawing gives the meaning and no likeness is needed for
that. This script asks how many likenesses chance gives, and whether the same count would know Linear B's names of
vessels for Greek.

A word FITS a word of another language if its consonants are that word's, in order, by the classes of the Linear B
syllabary: p b ph; t th; d; k g kh q; l r; s sh; m; n; w; y; z. A consonant that no vowel follows may be missing in
writing if it is l, r, m, n, s, or the last one; a double one counts once. The word of the other language may go on for
one consonant more (karpat- for KA-RO-PA). If one begins with a vowel, so does the other. LOOSE: the vowels are free,
as Gordon left them. STRICT: the first vowel agrees as well (e with i, o with u). Hebrew is written without vowels here.

The lists: every noun of a dictionary that names a vessel in the first words of its gloss, by one expression (VESSEL).
The names: the five of HT 31; beside them these with PU-KO (HT 31, before a drawn tripod) and DA-RO-PA (HT 38, before a
drawn vessel). Two chance levels:
1. OTHER WORDS OF LINEAR A with as many signs against the same list (exact, by the share of the words of each length).
2. OTHER WORDS OF THE DICTIONARY against the same names: as many nouns as the list has, each with as many consonants as
   the entry it stands for.
The control: Linear B's names of vessels, the handbook's twelve, against the Greek list, all twelve and five at a time.

Usage: r754_names_of_vessels.py     (standard library only; LINA_LEXICA = the folder with the five dictionaries)
"""
from __future__ import annotations

import collections
import functools
import hashlib
import importlib.util
import itertools
import json
import os
import random
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
OUT_JSON = ROOT / "reports" / "r754" / "names_of_vessels.json"
OUT_RESULTS = ROOT / "analysis" / "r754_names_of_vessels_results.txt"
LEXICA = os.environ.get("LINA_LEXICA")
SEED, DRAWS, FIVES = 754, 1000, 100

NAMES = ("QA-PA3", "SU-PU", "KA-RO-PA3", "SU-PA3-RA", "PA-TA-QE")
MORE = ("PU-KO", "DA-RO-PA")
VESSEL = re.compile(r"bowls?|cups?|goblets?|beakers?|jars?|jugs?|pitchers?|pots?|cauldrons?|kettles?|basins?|vats?|"
                    r"flasks?|bottles?|vessels?|amphorae?|kraters?|tureens?|dish(es)?|plates?|buckets?|pails?|urns?|"
                    r"pans?|containers?")
# file, the field of the form, how many words of the gloss may bring the name of a vessel, the parts of speech
DICTIONARIES = {
    "Akkadian, 2nd millennium": ("ba_semitic_admin_lexicon.jsonl", "normalized", 4, ("N",)),
    "Akkadian, literary": ("akkadian_lexicon.jsonl", "normalized", 4, ("N",)),
    "Hebrew": ("hebrew_lexicon.jsonl", "normalized", 4, ("noun",)),
    "Sumerian": ("sumerian_epsd2_lexicon.jsonl", "normalized", 4, None),
    "Greek": ("lsj_glosses.jsonl", "lb_key", 1, None),
}
# M. Ventris and J. Chadwick, Documents in Mycenaean Greek (2nd ed. 1973), 324-331, the names beside their drawings
LINEAR_B = ("ti-ri-po", "di-pa", "qe-to", "pi-a2-ra", "ka-ti", "u-do-ro", "ka-ra-re-u", "a-pi-po-re-u", "i-po-no",
            "ku-ru-su-pa3", "ko-no-no", "po-ro-e-ke-te-ri-ja")
LETTERS = {**dict.fromkeys("pbfφ", "P"), **dict.fromkeys("tṭθ", "T"), "d": "D", **dict.fromkeys("kgqχxḫḥ", "K"),
           **dict.fromkeys("lr", "R"), **dict.fromkeys("sšṣśσ", "S"), "z": "Z", "m": "M", **dict.fromkeys("nŋ", "N"),
           "w": "W", **dict.fromkeys("yj", "J")}
VOWELS = set("aeiouăĕĭŏŭə")
OPEN = set("RMNS")                                        # may be left out before another consonant


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# --------------------------------------------------------------------------------------------------- how a word fits
def sounds(form: str) -> list:
    """The classes of a foreign word's consonants and its vowels ('v') in order; what is neither is left out. Two
    letters for one sound count as one, and so does a double consonant."""
    form = form.lower()
    for two, one in (("sh", "š"), ("ph", "p"), ("th", "θ"), ("kh", "χ"), ("ch", "χ"), ("ps", "ps"), ("ts", "ṣ")):
        form = form.replace(two, one)
    keep = {"š": "š", "ṣ": "ṣ", "ṭ": "ṭ", "ḫ": "ḫ", "ḥ": "ḥ", "ś": "ś", "ŋ": "ŋ"}
    out = []
    for ch in unicodedata.normalize("NFC", form):
        base = keep.get(ch) or unicodedata.normalize("NFD", ch)[0]
        kind = "v" if base in VOWELS else LETTERS.get(base)
        if kind and not (out and out[-1] == kind and kind != "v"):
            out.append(kind)
    return out


def first_vowel(form: str) -> str:
    """The first vowel of a word, e with i and o with u; '' in a script without vowels."""
    found = [unicodedata.normalize("NFD", c)[0] for c in form.lower()]
    return next(({"e": "i", "o": "u"}.get(c, c) for c in found if c in "aeiou"), "")


def spellings(form: str, consonants_only: bool = False) -> tuple:
    """(begins with a vowel, {the consonants that writing may show}, the first vowel). In a script without vowels
    (Hebrew) every consonant may have had one, and w and y may stand for a vowel."""
    s = sounds(form)
    if consonants_only:
        first = form[:1] in "ʾʿʔ"
        slots = [(c,) if c not in "WJ" or i == 0 else (c, "") for i, c in enumerate(s)]
    else:
        first = bool(s) and s[0] == "v"
        slots = []
        for i, c in enumerate(s):
            if c != "v":
                closes = i + 1 == len(s) or s[i + 1] != "v"
                slots.append((c, "") if closes and (c in OPEN or i + 1 == len(s)) else (c,))
    return first, {"".join(x) for x in itertools.product(*slots)}, "" if consonants_only else first_vowel(form)


def of_linear_a(word: str) -> tuple:
    """(begins with a vowel, consonants, first vowel) of a word in syllables; None if a sign has no sound, or no sign
    a consonant."""
    out = []
    for i, sign in enumerate(word.upper().replace("₂", "2").replace("₃", "3").split("-")):
        m = re.fullmatch(r"([DJKMNPQRSTWZ]?)([AEIOU])U?[23]?", sign)
        if not m:
            return None
        out.append("K" if m[1] == "Q" else m[1])
    return (out[0] == "", "".join(out), first_vowel(word)) if any(out) else None


def fits(word: tuple, entry: tuple, strict: bool) -> bool:
    return (word[0] == entry[0] and any(s == word[1] or s[:-1] == word[1] and s for s in entry[1]) and
            not (strict and entry[2] and word[2] != entry[2]))


# ------------------------------------------------------------------------------------------------------ dictionaries
@functools.lru_cache(maxsize=None)
def entries(name: str) -> tuple:
    """(names of vessels, the other nouns) of a dictionary, each {form: how writing may show it}."""
    file, field, words, parts = DICTIONARIES[name]
    vessels, others = {}, {}
    for line in (Path(LEXICA) / file).open(encoding="utf-8"):
        r = json.loads(line)
        form, gloss = r.get(field) or "", re.findall(r"[a-z]+", (r.get("meaning") or "").lower())
        if not form or " " in form or parts and r.get("pos") not in parts:
            continue
        shown = spellings(form, consonants_only=name == "Hebrew")
        if not any(shown[1]):
            continue
        (vessels if any(VESSEL.fullmatch(w) for w in gloss[:words]) else others)[form] = shown
    return vessels, {f: s for f, s in others.items() if f not in vessels}


def pool() -> dict:
    """Linear A's other words: {number of signs: [how each is written]}, undamaged words of signs with a sound."""
    layer = json.loads(CURRENT.read_text(encoding="utf-8"))
    out = collections.defaultdict(dict)
    for rec in layer.values():
        for t in rec["transliteratedWords"]:
            t = t.replace("₂", "2").replace("₃", "3")
            if "-" in t and t not in NAMES + MORE and of_linear_a(t):
                out[len(t.split("-"))][t] = of_linear_a(t)
    return {n: list(ws.values()) for n, ws in out.items()}


# ----------------------------------------------------------------------------------------------- the two chance levels
def at_least(k: int, shares: list) -> float:
    """The chance that k or more of the words fit, each at its own share."""
    odds = [1.0]
    for p in shares:
        odds = [a * (1 - p) + b * p for a, b in zip([*odds, 0.0], [0.0, *odds])]
    return sum(odds[k:])


def length(entry: tuple) -> int:
    return max(map(len, entry[1]))


def prepare(names: list, vessels: dict, others: dict, words: dict, strict: bool) -> dict:
    """names: [(name, number of signs, how it is written)]. The names of vessels that each name fits, the share of the
    other words of each length that fit one, and which names each other noun of the dictionary fits."""
    listed = list(vessels.values())
    share = {n: sum(any(fits(w, e, strict) for e in listed) for w in words[n]) / len(words[n])
             for n in sorted({n for _, n, _ in names})}
    by = collections.defaultdict(list)
    for e in others.values():
        by[length(e)].append(frozenset(name for name, _, w in names if fits(w, e, strict)))
    return {"signs": {name: n for name, n, _ in names}, "share": share, "by_length": by,
            "lengths_of_the_list": collections.Counter(map(length, listed)),
            "found": {name: sorted(f for f, e in vessels.items() if fits(w, e, strict)) for name, _, w in names}}


def against(names: tuple, x: dict, rng: random.Random, draws: int = DRAWS) -> dict:
    """How many of the names fit the list, and how many by the two chance levels; x is what prepare() gives."""
    shares = [x["share"][x["signs"][name]] for name in names]
    t, by, drawn = sum(bool(x["found"][name]) for name in names), x["by_length"], []
    near = lambda n: by[min(by, key=lambda m: (abs(m - n), m))]       # the longest entries may have no noun beside them
    for _ in range(draws):
        got = set()
        for n, k in x["lengths_of_the_list"].items():
            got = got.union(*rng.sample(near(n), min(k, len(near(n)))))
        drawn.append(len(got.intersection(names)))
    return {"entries": sum(x["lengths_of_the_list"].values()), "fit": t, "of": len(names),
            "found": {name: x["found"][name] for name in names},
            "other_words_expected": round(sum(shares), 2), "p_other_words": round(at_least(t, shares), 5),
            "other_nouns_expected": round(sum(drawn) / draws, 2),
            "p_other_nouns": round((1 + sum(n >= t for n in drawn)) / (1 + draws), 5),
            "p_if_all_fit": round(at_least(len(names), shares), 5),
            "share_of_other_words": {str(x["signs"][name]): round(p, 3) for name, p in sorted(
                zip(names, shares), key=lambda y: x["signs"][y[0]])}}


def named(words) -> list:
    return [(w, len(w.split("-")), of_linear_a(w)) for w in words]


# --------------------------------------------------------------------------------------------------------- the report
def control(strict: bool, rng: random.Random) -> dict:
    """Linear B's names of vessels against the Greek list, beside the other words of Linear B."""
    r750 = _load("r750_for_r754", "analysis/r750_short_paper_numbers.py")
    words = collections.defaultdict(list)
    for w in sorted(r750.linear_b("lexicon")):
        if w.lower() not in LINEAR_B and of_linear_a(w):
            words[len(w.split("-"))].append(of_linear_a(w))
    x = prepare(named(LINEAR_B), *entries("Greek"), words, strict)
    few = (against(tuple(rng.sample(LINEAR_B, 5)), x, rng, 200) for _ in range(FIVES))
    ps = [max(r["p_other_words"], r["p_other_nouns"]) for r in few]
    return {"twelve": against(LINEAR_B, x, rng),
            "five_at_a_time": {"sets": FIVES, "both_p_at_0.01_or_less": sum(p <= 0.01 for p in ps),
                               "both_p_at_0.05_or_less": sum(p <= 0.05 for p in ps)}}


def build() -> dict:
    rng, words = random.Random(SEED), pool()
    digest = lambda file: hashlib.sha256((Path(LEXICA) / file).read_bytes()).hexdigest()
    out = {"round": "r754", "post_hoc": True,
           "dictionaries": {file: digest(file) for file, *_ in DICTIONARIES.values()},
           "other_words_of_linear_a": {str(n): len(ws) for n, ws in sorted(words.items())}}
    for rule, strict in (("loose", False), ("strict", True)):
        out[rule] = {"lists": {}, "control": control(strict, rng)}
        for name in DICTIONARIES:
            x = prepare(named(NAMES + MORE), *entries(name), words, strict)
            out[rule]["lists"][name] = {"the five": against(NAMES, x, rng), "seven": against(NAMES + MORE, x, rng)}
    return out


def results_lines(d: dict) -> list:
    pc = lambda x: ", ".join(f"{p:.0%} of those of {n} signs" for n, p in x.items())
    chances = lambda x: (f"by other words {x['other_words_expected']} (p = {x['p_other_words']}), by other nouns "
                         f"{x['other_nouns_expected']} (p = {x['p_other_nouns']})")
    out = ["R754 -- THE NAMES OF THE VESSELS ON HT 31: WHAT CAN FIVE WORDS CARRY? (post hoc)"]
    for rule, title in (("loose", "THE VOWELS LEFT FREE"), ("strict", "THE FIRST VOWEL AGREES AS WELL")):
        out += ["", title]
        for name, r in d[rule]["lists"].items():
            five = r["the five"]
            out.append(f"{name}: {five['entries']} names of vessels; they fit {pc(five['share_of_other_words'])} "
                       "among the other words of Linear A")
            for key, x in r.items():
                out.append(f"   {key}: {x['fit']} of {x['of']} fit; {chances(x)}; all would give p = "
                           f"{x['p_if_all_fit']}")
            out += [f"      {w}: {', '.join(fs) or '-'}" for w, fs in r["seven"]["found"].items()]
        c = d[rule]["control"]
        x, few = c["twelve"], c["five_at_a_time"]
        out.append(f"the control, Linear B's twelve against {x['entries']} Greek names: {x['fit']} fit; {chances(x)}")
        out.append(f"   of {few['sets']} sets of five both p are 0.01 or less in {few['both_p_at_0.01_or_less']}, 0.05 "
                   f"or less in {few['both_p_at_0.05_or_less']}")
        out += [f"      {w}: {', '.join(fs) or '-'}" for w, fs in x["found"].items()]
    return out


def main() -> None:
    if not LEXICA:
        raise SystemExit("R754 needs the five dictionaries that data/provenance/corpus_sources.tsv names: "
                         "set LINA_LEXICA to their folder")
    d = build()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
