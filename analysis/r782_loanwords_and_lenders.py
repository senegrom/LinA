"""
R782 -- CAN LOANWORDS TELL WHO LENT THEM? (known languages alone; nothing of Linear A is counted)
=================================================================================================

Why. Greek has hundreds of words that seem to come from languages spoken before it in the Aegean (R. S. P. Beekes 2010).
If Linear A's language or a relative lent them, its words should be nearer to them than to the inherited words of Greek,
and more so than the words of other languages. Such a count has to find the lender first where it is known; it does not,
often enough. So no word of Linear A was held against these lists (docs/REEVALUATION_2026_09.md, section 77).

THE LISTS. WOLD (Haspelmath and Tadmor 2009) says which words of 41 languages are borrowed, and from whom; 48 pairs of a
recipient and a lender have 60 loans or more that count. In the place of Linear A stands a list of the lender's words,
without those for the things that were borrowed, or of names: as many and as long as Linear A's (R761: 382), spelled as
a scribe of Linear B would (R748, R765), and none written like a loan or an own word. The last sign never counts.

THE RULES say how much a list looks like the source of the loans.
  A  the first idea: R761's distance from the recipient's own words less the distance from the loans.
  B  the best of 63 variants on the pairs of ten lenders; those of ten others were then tried once. A list is the square
     roots of the shares of its signs, first and inner ones apart, as Greek letters show them (w and j as plain vowels,
     q as t or p), less those of the average other language; the score is its cosine with what this average leaves of
     the step from the own words to the loans.
  D  the same by the consonants alone.
(C, B against own words weighed to the loans' vowels and first consonants, found fewer lenders than B. Other variants,
other scores, sounds or single tables, found at most 52 of 100 by words and 40 by names on the pairs tried once.)
FOUND: among the best five of a hundred languages related to neither side. Asked for: 70 of 100 lenders, 5 wrong ones.

Usage: r782_loanwords_and_lenders.py                     writes the results text from reports/r782/known_cases.json
       r782_loanwords_and_lenders.py --local [part ..]   counts PARTS again, all or some; needs FILES (python -I)
"""
from __future__ import annotations

import csv
import functools
import importlib.util
import json
import os
import random
import re
import statistics
import sys
import unicodedata
from pathlib import Path

np = importlib.import_module("numpy") if importlib.util.find_spec("numpy") else None    # table() does without it

ROOT = Path(__file__).resolve().parents[1]
FOLDER, OUT_RESULTS = ROOT / "reports" / "r782", ROOT / "analysis" / "r782_loanwords_and_lenders_results.txt"
OUT_JSON, WOLD, NEL = FOLDER / "known_cases.json", "LINA_R782_WOLD", "LINA_NORTHEURALEX"
FILES = {WOLD: "borrowings.csv", NEL: "forms.csv", "LINA_R770_LISTS": "ancient.json",
         "LINA_R782_GREEK": "", "LINA_R782_AKKADIAN": ""}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R748 = _load("r748_for_r782", "analysis/r748_other_languages_control.py")                         # sounds to signs
R765 = _load("r765_for_r782", "analysis/r765_what_sounds_can_tell.py")                            # R761's distance
R763 = _load("r763_for_r782", "analysis/r763_places_by_region.py")                       # what Greek letters show
GREEK = _load("r763_lists_for_r782", "analysis/r763_lists_by_region.py")                          # Greek to signs
R761 = R765.R761
LENDERS = {r["language"]: r for r in R761.table(FOLDER / "lenders.tsv")}               # and eleven with names alone
counted = functools.lru_cache(4096)(lambda words: R765.Counted(words, False))                   # a list, for rule A
pack = functools.lru_cache(None)(lambda file: json.loads(
    (Path(os.environ["LINA_R770_LISTS"]) / f"{file}.json").read_text(encoding="utf-8")))              # R770's lists
RULES, EACH, DRAWS = "ABD", 6, 30                               # lists drawn for another language, and for the lender
drawn = lambda words, rng, n=EACH: [tuple(R761.drawn(words, R761.LENGTHS, rng)) for _ in range(n)]
RARER = 0.5           # makes e and o as rare in false loans beside the rest as in pre-Greek nouns beside inherited ones
TABLES = {"all": range(4), "vowels": range(2, 4), "consonants": range(2)}                    # of R761's four tables
BANDS = {"15% or less": (0, 0.15), "25% or less": (0, 0.25), "13 to 23%": (0.13, 0.23)}       # e and o of the vowels
FAMILY = {"Niger-Congo": "Atlantic-Congo", "Japanese": "Japonic", "Altaic": "Turkic"}     # names of families in WALS
JOINED = ("MandarinChinese", "Vietnamese", "WhiteHmong", "Thai")        # the parts of a compound make one word there
SOUNDS = str.maketrans("ɓɗɠɡɿʅɰʟ", "bdggɨɨɣɮ", "⁰")                                # sounds of WOLD that R748 has not
MADE = set("af affix suffix prefix compound com confix suf univerbation univ blend clip clipping back-formation bf "
           "deverbal surf nominalization redup ellipsis from".split())             # Wiktionary: formed inside Greek
FROM, OWN = set("der bor inh uder lbor slbor obor ubor psm".split()), set("- ine ine-pro grk-pro gmy grc".split())
FOREIGN = {"Latin": {"la", "la-lat", "itc", "itc-pro"},
           "Semitic": set("sem sem-pro sem-wes-pro sem-nwe phn xpu hbo he arc akk uga syc ebl amw".split())}


@functools.lru_cache(None)
def cells(word: str, rule: str) -> list:
    """The places of a word among 13 x 4 signs (B) or 13 consonants (D), first and inner ones apart, as in Greek"""
    x = R763.cells(word)
    return x[::2] if rule == "D" else [4 * (c % 13) + (v - 26) % 4 + 52 * (c > 12) for c, v in zip(x[::2], x[1::2])]


@functools.lru_cache(4096)
def make(words: tuple, rule: str) -> np.ndarray:
    """The square roots of the shares of a list's signs or consonants; 1/4 is added to every count"""
    width = {"B": 52, "D": 13}[rule]
    n = np.bincount([c for w in words for c in cells(w, rule)], minlength=2 * width).reshape(2, -1) + 0.25
    return np.sqrt(n / n.sum(1, keepdims=True)).ravel()


def nearer(lists: list, own, loans, tables: str = "all") -> np.ndarray:
    """By R761's distance: how much nearer each list lies to the loans than to the own words"""
    own, loans = counted(tuple(own)), counted(tuple(loans))
    return np.array([R765.distance(x, own, TABLES[tables]) - R765.distance(x, loans, TABLES[tables])
                     for x in map(counted, lists)])


def places(lists: list, own, loans, others: list) -> tuple:
    """({rule: the place of every list among the other languages, as a share}, {rule: the places of these languages
    among themselves}). others: some lists of each language, which counts by their mean"""
    every, out, inside = lists + [w for some in others for w in some], {}, {}
    for rule in RULES:
        if rule == "A":
            got = nearer(every, own, loans)
        else:
            x, own_, loans_ = np.array([make(w, rule) for w in every]), make(tuple(own), rule), make(tuple(loans), rule)
            mean = x[len(lists):].mean(0)                                                # the average other language
            step, lean, x = loans_ - own_, mean - own_, x - mean
            left = step - np.clip(step @ lean / (lean @ lean), 0, 1.5) * lean
            got = x @ left / np.maximum(np.linalg.norm(x, axis=1) * np.linalg.norm(left), 1e-12)
        rest = got[len(lists):].reshape(len(others), -1).mean(1)
        out[rule] = [float((1 + (rest >= x).sum()) / (1 + len(rest))) for x in got[:len(lists)]]
        inside[rule] = [float((rest >= x).sum() / len(rest)) for x in rest]
    return out, inside


def found(some, line: float = 0.05) -> int:
    """How many of a hundred places lie within the line"""
    return round(100 * float(np.mean([x <= line for x in some] or [0])))


def e_and_o(words) -> list:
    """For every vowel before the last sign of a word whether it is e or o"""
    return [m[2] in "eo" for w in words for s in w.split("-")[:-1]
            if (m := R761.SOUND.fullmatch(R761.OTHER_SIGNS.get(s, s)))]


def without(words, others=()) -> list:
    """Every word once (R765), and none that is written, but for the last sign, like one of the others"""
    gone = set(map(GREEK.front, others))
    return [w for w in R765.once(set(filter(None, words))) if GREEK.front(w) not in gone]


def spelled(words: list) -> list:
    """The words of one language, in phonetic segments, as Linear B would write them (R748); '' for one sign or none"""
    has = {c for w in words for segment in w for c in segment}
    uvular = "K" if R748.R_SOUNDS & has and "ʀ" not in has else "R"
    out = (R765.glide(R748.spell([x for segment in w for x in R748.sounds(segment, uvular)])) for w in words)
    return ["-".join(signs).lower() if len(signs) > 1 else "" for signs in out]


@functools.lru_cache(None)
def read(variable: str) -> dict:
    """WOLD or NorthEuraLex: {language: (family, branch, its number in Glottolog, [(signs, concept, "1" clearly borrowed
    to "5" not, its lenders)])}. A form of two parts is two words in NorthEuraLex and none in WOLD"""
    folder, lenders, rows = Path(os.environ[variable]), {}, {}
    table = lambda name: csv.DictReader((folder / f"{name}.csv").read_text(encoding="utf-8").splitlines(True))
    concept = {r["ID"]: r["Concepticon_ID"] for r in table("parameters")}
    for r in table("borrowings") if variable == WOLD else ():
        lenders.setdefault(r["Target_Form_ID"], set()).add(r["Source_languoid"])
    for r in table("forms"):                                                   # segments: "letters/sound" or "sound"
        text = r["Segments"].replace("+", "") if r["Language_ID"] in JOINED else r["Segments"]
        parts = [[s for t in part.split() if t not in "_#" and (s := unicodedata.normalize("NFD", t.split("/")[
            -1]).translate(SOUNDS))] for part in text.split("+")]
        rows.setdefault(r["Language_ID"], []).extend((r, x) for x in parts if variable == NEL or len(parts) == 1)
    return {x["Name"]: (x["Family"], x.get("Subfamily", ""), x["Glottocode"], [
        (w, concept[r["Parameter_ID"]], r.get("Borrowed", "")[:1], lenders.get(r["ID"], set())) for (r, _), w in zip(
            rows[x["ID"]], spelled([part for _, part in rows[x["ID"]]])) if w]) for x in table("languages")}


@functools.lru_cache(None)
def languages() -> dict:
    """NorthEuraLex's, and those of WOLD that it lacks"""
    has = {x[2] for x in read(NEL).values()}
    return read(NEL) | {k: x for k, x in read(WOLD).items() if x[2] not in has}


@functools.lru_cache(None)
def samples() -> list:
    """[(family, some lists drawn from all words of a language, the share of e and o in them)]"""
    some = [(x[0], drawn(without(w[0] for w in x[3]), random.Random(f"r782/{k}"))) for k, x in languages().items()]
    return [(family, lists, float(np.mean(e_and_o(w for x in lists for w in x)))) for family, lists in some]


def listed(some: str) -> list:
    """The words of R770's lists, written 'file:list; file:list', with R765's glides"""
    return without("-".join(R765.glide(w.upper().split("-"))).lower() for x in some.split("; ") for w in pack(
        x.split(":")[0])[x.split(":")[1]]["words"])


@functools.lru_cache(None)
def names() -> dict:
    """{language: (family, "", "", up to 1,500 names)}, of persons and places: R775's languages, and those of LENDERS"""
    rows = [r for r in R761.table(ROOT / "reports" / "r775" / "languages.tsv") if r["kind"] == "names"]
    some = {r["language"]: (FAMILY.get(r["family"], r["family"]), r["lists"]) for r in rows} | {
        k: (r["family"], r["names"]) for k, r in LENDERS.items() if r["names"]}
    return {k: (family, "", "", random.Random(k).sample(words := listed(x), min(1500, len(words))))
            for k, (family, x) in some.items()}


def pairs(kind: str) -> dict:
    """{"recipient from lender": one_pair()} for the lenders with 60 loans that count, and with names if they do"""
    out = {}
    for r, (_, _, code, words) in read(WOLD).items():
        for k, x in LENDERS.items():
            mine = [w for w in words if w[2] in "12" and w[3] & set(x["called"].split("|"))]
            loans = without(w[0] for w in mine)
            if len(loans) >= 60 and languages()[x["words"]][2] != code and (kind == "words" or x["names"]):
                own = without(w[0] for w in words if w[2] in "45")
                out[f"{r} from {k}"] = one_pair(r, k, loans, own, {w[1] for w in mine if w[1]}, kind)
    return out


def one_pair(r: str, lender: str, loans: list, own: list, concepts: set, kind: str) -> dict:
    """kind: "words"; "names", among names of other languages; "names among words". In per cent of the draws: the lender
    first, among the best five, among the best ten in a hundred"""
    rng, (home, _, code, _), me = random.Random(f"r782/{kind}/{r}/{lender}"), read(WOLD)[r], LENDERS[lender]["words"]
    some = {k: (*x[:3], [w[0] for w in x[3] if w[1] not in concepts]) for k, x in languages().items() if x[2] != code}
    if kind != "words":
        some, me = (names(), lender) if kind == "names" else (some | {"": (*some[me][:3], names()[lender][3])}, "")
    some = {k: (*x[:3], without(x[3], own + loans)) for k, x in some.items()}
    lists, (family, branch, *_) = drawn(some[me][3], rng, DRAWS), some[me]
    lists += [tuple(R761.misread(x, 0.1, rng)) for x in lists]
    others = [drawn(x[3], rng) for x in some.values() if x[0] not in (home, family) and len(x[3]) >= 150]
    kin = [x for k, x in some.items() if x[0] == family != home and k != me and len(x[3]) >= 150 and kind == "words"]
    got, _ = places(lists + [x for y in kin for x in drawn(y[3], rng)], own, loans, others)
    row = {"loans": len(loans), "languages": len(others), "tried": LENDERS[lender]["tried"], **{k: {
        state: [found(x[i:i + DRAWS], line) for line in (1.5 / (1 + len(others)), 0.05, 0.1)] for state, i in (
            ("as it is", 0), ("a tenth wrong", DRAWS))} for k, x in got.items()}}
    if kind == "words":
        plain = [w for of, x, _ in samples() if of not in (home, family) for w in x]
        row["nearer"] = [found(-nearer(plain, own, loans, t), 0) for t in TABLES]
        for name, near in (("same branch", True), ("another branch", False)):
            at = [i for i in range(EACH * len(kin)) if (kin[i // EACH][1] == branch != "") == near]
            row[name] = [len(at) // EACH, *(found(x[2 * DRAWS + i] for i in at) for x in got.values())]
        halves = [rng.sample(loans, len(loans)) for _ in range(3 if len(loans) >= 120 else 0)]     # a list with just
        two = [places([tuple(x[len(x) // 2:])], own, x[:len(x) // 2], others)[0] for x in halves]       # their make
        row["half of the loans"] = [found(x[rule][0] for x in two) for rule in RULES] if two else None
    return row


def no_lender() -> dict:
    """A third of a recipient's own words is called loans, drawn by their vowels alone: a word with k times e or o has
    the weight RARER ** k. {recipient: {rule: for each of BANDS (the languages' own share of e and o) [found, all];
    "e and o": their share in the false loans and in the rest, per cent, three times}}"""
    out = {}
    for r, (home, _, _, words) in read(WOLD).items():
        rng, own = random.Random(f"r782/vowels/{r}"), without(w[0] for w in words if w[2] in "45")
        others, n = [x for x in samples() if x[0] != home], len(own) // 3
        for _ in range(3 if n >= 80 else 0):
            row = out.setdefault(r, {"e and o": []} | {rule: [[0, 0] for _ in BANDS] for rule in RULES})
            luck = {w: rng.expovariate(1) / RARER ** sum(e_and_o([w])) for w in own}
            order = sorted(own, key=luck.get)
            row["e and o"].append([round(100 * float(np.mean(e_and_o(x)))) for x in (order[:n], order[n:])])
            for rule, x in places([], order[n:], order[:n], [lists for _, lists, _ in others])[1].items():
                for band, (low, high) in zip(row[rule], BANDS.values()):
                    here = [p <= 0.05 for p, (_, _, share) in zip(x, others) if low <= share <= high]
                    band[:] = band[0] + sum(here), band[1] + len(here)
    return out


def origin(e: dict) -> str:
    """What an entry of Wiktionary says of a Greek noun or name: "pre-Greek", "inherited", "Latin", "Semitic"; "" for
    any other origin and for words made inside Greek, variants and medieval words"""
    senses, sources = e.get("senses") or [], set()
    if e.get("pos") not in ("noun", "name") or '"Medieval Greek' in json.dumps(senses) or senses and all(
            {"form-of", "alt-of"} & set(s.get("tags") or ()) for s in senses):
        return ""
    for t in e.get("etymology_templates") or ():
        kind, a = t.get("name", "").rstrip("+"), t.get("args") or {}
        source = a.get("2") or ""
        if kind in ("ety", "etymon"):                                                       # ":bor", "la:caput"
            some = re.match(r":(\w+)", source), re.match(r"\[?'?([a-z-]+):", a.get("3") or "")
            kind, source = (m[1] if m else "" for m in some)
        if kind in MADE:
            return ""
        if kind in FROM and a.get("1") == "grc":
            sources |= {source, "inherited"} if kind == "inh" else {source}
    foreign = sources - OWN - {"inherited", "qsb-grc", "qfa-sub", ""}
    if "qsb-grc" in sources or re.search("(?i)pre-?greek", e.get("etymology_text") or ""):
        return "pre-Greek" if "qsb-grc" in sources and not foreign else ""
    return next((x for x, some in FOREIGN.items() if foreign <= some), "") if foreign else (
        "inherited" if "inherited" in sources and "qfa-sub" not in sources else "")


def held(old: dict, own: list, loans: list, others: list, seed: str) -> dict:
    """Old lists in the place of Linear A: {list: {rule: [its middle place in a hundred, found, per cent of draws]}}"""
    rng = random.Random(f"r782/{seed}")
    got, _ = places([x for w in old.values() for x in drawn(without(w, own + loans), rng, DRAWS)], own, loans,
                    [drawn(without(w, own + loans), rng) for w in others])
    return {k: {rule: [round(100 * statistics.median(x[i:i + DRAWS])), found(x[i:i + DRAWS])]
                for rule, x in got.items()} for k, i in zip(old, range(0, DRAWS * len(old), DRAWS))}


def greek() -> dict:
    """The pre-Greek nouns of Greek, and its Latin and Semitic words: which lists look like their source?"""
    words = {}
    with open(os.environ["LINA_R782_GREEK"], encoding="utf-8") as file:
        for e in map(json.loads, file):
            what, letters = origin(e), GREEK.plain(e.get("word", ""))
            if what and set(letters) <= set(GREEK.LATIN):
                words.setdefault(what if what in FOREIGN else f"{what} {e['pos']}s", set()).add(
                    GREEK.spell("".join(GREEK.LATIN[c] for c in letters).lower()))
    words = {k: without(w for w in some if "-" in w) for k, some in words.items()}
    pre, own = words["pre-Greek nouns"], words["inherited nouns"]
    old = {k: listed(f"ancient:{k}") for k, x in pack("ancient").items() if x["class"] == "ancient" and "Wikt" not in k}
    old |= {"Ugaritic words": without(r["way_k"] for r in R765.table(R765.FOLDER / "ugaritic_words.tsv")),
            "Latin words": without(w[0] for w in languages()["Latin"][3])}
    others = [without(w[0] for w in x[3]) for x in languages().values() if x[0] != "Indo-European"]
    plain = [x for x in samples() if x[0] != "Indo-European"]
    near = {t: nearer([x for _, lists, _ in plain for x in lists], own, pre, t) for t in TABLES}
    rank = statistics.correlation([*near["vowels"].reshape(-1, EACH).mean(1)], [x[2] for x in plain], method="ranked")
    return {"words that count, and e and o in per cent of their vowels": {
                k: [len(w), round(100 * float(np.mean(e_and_o(w))))] for k, w in sorted(words.items())},
            "other languages": len(others), "nearer to the pre-Greek nouns": {t: found(-x, 0) for t, x in near.items()},
            "nearer by the vowels, rank correlation with their share of e and o": round(rank, 2),
            **{f"source of the {k}": held(old, own, words[k], others, k) for k in ("pre-Greek nouns", *FOREIGN)}}


def akkadian() -> dict:
    """An old lender: the words that Akkadian has from Sumerian, beside those that it inherited"""
    words = {"sux": [], "sem-pro": []}
    for e in map(json.loads, Path(os.environ["LINA_R782_AKKADIAN"]).read_text(encoding="utf-8").splitlines()):
        plain = GREEK.plain(e["word"])
        if e.get("pos") in ("noun", "adj", "verb", "adv") and set(plain) <= set("abdeghijklmnpqrstuwyz'\u02be"):
            for t in e.get("etymology_templates") or ():
                kind, a = t.get("name", "").rstrip("+"), t.get("args") or {}
                if a.get("1") == "akk" and (kind, a.get("2")) in (("bor", "sux"), ("inh", "sem-pro")):
                    words[a["2"]].append([{"h": "x", "y": "j", "'": "ʔ", "\u02be": "ʔ"}.get(c, c) for c in plain])
    loans, own = (without(spelled(x)) for x in words.values())
    old = {f"{k} words": listed(f"ancient:{k} words") for k in "Sumerian Hurrian Urartian Hittite Luwian".split()}
    return {"loans, own words": [len(loans), len(own)], "source of the loans": held(old, own, loans, [
        without(w[0] for w in x[3]) for x in languages().values() if x[0] != "Afro-Asiatic"], "Akkadian")}


PARTS = {**{k: functools.partial(pairs, k) for k in ("words", "names", "names among words")},
         "no lender": no_lender, "greek": greek, "akkadian": akkadian}


def table(d: dict) -> dict:
    """What the texts quote: {row: a number for each of RULES}, in per cent; of all pairs, and of those tried once"""
    out, words, mean = {}, d["words"].values(), lambda some: round(statistics.mean(some))
    for part, tried in [(x, y) for x in ("words", "names", "names among words") for y in ("all", "kept")]:
        some = [x for x in d[part].values() if tried in ("all", x["tried"])]
        out |= {f"{part}, {state}, {line}, {tried}": [mean(x[k][state][i] for x in some) for k in RULES]
                for state in ("as it is", "a tenth wrong") for i, line in enumerate(("first", "best five", "best ten"))}
    for name in ("same branch", "another branch"):
        kin = [x[name][1:] for x in words for _ in range(x[name][0])]                          # every relative once
        out[f"relatives, {name}"] = list(map(mean, zip(*kin)))
    out["half of the loans"] = list(map(mean, zip(*filter(None, (x["half of the loans"] for x in words)))))
    for j, band in enumerate(BANDS):
        hits = [[sum(x[k][j][m] for x in d["no lender"].values()) for m in (0, 1)] for k in RULES]
        out[f"no lender, e and o in {band}"] = [round(100 * k / n) for k, n in hits]
    for name, kin in (("Latin", "Latin"), ("Semitic", "Akkadian Hebrew Ugaritic")):
        some = [x for k, x in d["greek"][f"source of the {name}"].items() if k.split()[0] not in kin.split()]
        out[f"{name} words of Greek, old lists that did not lend"] = [mean(x[k][1] for x in some) for k in RULES]
    false = zip(*(y for x in d["no lender"].values() for y in x["e and o"]))
    return out | {"no lender, e and o in the false loans, in the rest": list(map(mean, false))} | {
        f"nearer to the loans, {t}": mean(x["nearer"][i] for x in words) for i, t in enumerate(TABLES)}


def main(argv: list) -> None:
    now = argv[1:] or list(PARTS) if argv else []
    if argv[:1] not in ([], ["--local"]) or not set(now) <= set(PARTS):
        raise SystemExit(__doc__)
    if now and (missing := [x for x, f in FILES.items() if not (Path(os.environ.get(x) or "none") / f).is_file()]):
        raise SystemExit(f"R782: nothing was counted; files are missing (reports/r782/README.md): {', '.join(missing)}")
    d = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.is_file() else {}
    d = {k: PARTS[k]() if k in now else d[k] for k in PARTS if k in now or k in d}
    line = functools.partial(json.dumps, ensure_ascii=False)
    if now:                                                                                       # one row, one line
        got = [f'"{k}": {{\n ' + ",\n ".join(f"{line(r)}: {line(v)}" for r, v in x.items()) + "}" for k, x in d.items()]
        OUT_JSON.write_bytes(("{\n" + ",\n".join(got) + "}\n").encode("utf-8"))
    out = ["R782 -- CAN LOANWORDS TELL WHO LENT THEM? (known languages alone; nothing of Linear A is counted)"]
    for part, x in (({"the table": table(d)} if len(d) == len(PARTS) else {}) | d).items():
        out += ["", part.upper(), *(f"   {k}: {line(v)}" for k, v in x.items())]
    OUT_RESULTS.write_bytes(("\n".join(out) + "\n").encode("utf-8"))
    print("\n".join(out))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
