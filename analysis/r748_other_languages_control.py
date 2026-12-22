"""
R748 -- DO THE WORDS OF OTHER LANGUAGES LEAN TO LINEAR B'S NAMES AS LINEAR A'S DO? (registered)
===============================================================================================

Why. R701 and R704 found that the first two signs of Linear A's entry words (176 different pairs) recur among the first
two signs of Linear B's names more than among those of Linear B's common words, by 0.091, beyond what Linear A's own
sign patterns give, and R704 read the surplus as a layer of about a fifth that behaves like Linear B's names. Its
controls planted Linear B names and Greek words. They did not ask how the real words of an unrelated language scatter in
this test. Linear B's two lists differ in more than names against words: the words are Greek, and many of the names are
not. (Found in the rescan of 2026-12-22: R747.) And their p-values are too small: the surrogates leave out the pairs of
the tested set itself, which pushes their mean away from it (found by the review of this design).

What is done. The word lists of NorthEuraLex 0.9 (107 languages of 21 families, about a thousand concepts each, in
phonetic segments) are written in Linear B's spelling by fixed rules (sounds(), join(), spell()). From each language
SAMPLES random samples of its words are taken, each grown until it has 176 different initials, and every sample goes
through the test that Linear A went through: the same two lists, the same statistic, the same number of initials, one
bank of surrogates made from the language's own words. Linear A is then read against these samples and not against a p.

The test of one set. d = share of its initials that begin a Linear B name, less the share that begin a Linear B common
word (R701's share_diff). Surrogates (R701's F1, written as one distribution): a pair of signs has the weight P(s1) x
P(s2 | s1), s1 from the first signs of the words used, s2 | s1 from all neighbouring signs of all words of the language
(add-0.1 smoothing over its signs); the attested pairs are left out; as many different pairs as the set has are drawn.
Surplus = d less the surrogates' mean; z = surplus over their standard deviation.

Who counts. A language with at least 176 different initials; Greek is run and named and does not count, since Linear B
writes an earlier stage of it. Every mean is taken over the samples of a language, then over the languages of a family,
then over the families, because the languages of a family are not independent.

Three numbers decide. MEET = the share of a sample's initials that begin a word of either Linear B list. A = the share
of samples whose z is at least Linear A's. M = the mean surplus of the samples. S = Linear A's surplus. Linear A is
taken on the current corpus; the label by the baseline corpus's S and z is printed beside it, without weight. The rule,
read from the top:
  OTHER_LANGUAGES_LEAN_TOO        if A >= 0.20 or M >= S / 2;
  INDETERMINATE                   if A > 0.05 or M > S / 4;
  CONTROL_FAIL                    if MEET < 0.37: no lean is seen, but a general one of a fifth could have been lost.
                                  Wrong spellings take a lean away and lower MEET (300 made-up vocabularies with that
                                  lean and a part of their signs misread: M = 0.031 at MEET 0.38, 0.022 at 0.365, 0.017
                                  at 0.35, where S / 4 is 0.029); so do languages whose words begin with other pairs of
                                  signs than Linear B's lists. The round cannot tell the two apart;
  OTHER_LANGUAGES_DO_NOT_LEAN     otherwise.
SIZE = 0.20 x (S - M) / 0.0951, with M below zero taken as zero: Linear A's lean above that of the other languages, in
units of R704's planted layer (0.0951 is what a planted fifth raised d by, there). What becomes of R704's sentence is
said in the registration, verdict by verdict.

R701's and R704's own test, made again on Linear A alone (r704_again()). Their three models of the surrogates are F1
(the neighbours in all words), F2 (in the words outside entries) and F3 (the pairs that begin the words outside
entries, backed by F2). CALIBRATION sets are drawn from each model (more from F1, whose p is the largest and near the
line of 0.01), each is tested as Linear A was, its own pairs left out: the share with p < 0.01, and the share with a
surplus as high as Linear A's, which is the calibrated p. The largest of the three p is the one that the documents
quote, since R704's rule asks for all three. The surplus that one set in a hundred reaches (F1) is the line at which
R704's planted layers are tried again. Beside it, without weight, the plain test: no pair left out, Linear A's d
against sets of the model itself.

Reported without weight. The share of samples whose surplus is at least Linear A's; A and M without Indo-European; the
same with the second vowel i of a diphthong left out, as Linear B often leaves it out; Linear A on the baseline corpus,
and with the signs that a spelling rule cannot produce (RA2, PU2, A3 and the like) folded into the plain ones; Linear
A's own words that stand in no entry, which are as little Greek as the others, and the contrast of the two kinds with
the label 'entry' dealt anew over the words (contrast()); and Greek, whose answer is known beforehand: its words should
lean to Linear B's words, with a surplus below zero, unless three thousand years have washed it out.

Not done and not claimed. The lists hold common words; Linear A's entry words may be names, and there is no list of
names of other languages here: that names of any language would lean is not excluded. The spelling rules are an
approximation, and their errors are not neutral: a sign that is read wrongly takes a lean away, so that they work
towards 'do not lean'. No name is identified, no word read, nothing follows for the affiliation of Linear A: a language
whose samples lean is no candidate for anything.

Input. LINA_NORTHEURALEX = the folder with forms.csv and languages.csv of the CLDF edition of NorthEuraLex (Dellert and
others 2020, CC-BY-4.0). They are not committed; the script runs on the two files of HASHES alone.
Usage: r748_other_languages_control.py [--workers N]     (the languages in N processes; the result does not depend on N)
"""
from __future__ import annotations

import collections
import concurrent.futures
import csv
import hashlib
import importlib.util
import itertools
import json
import math
import os
import random
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
OUT_JSON = ROOT / "reports" / "r748" / "other_languages_control.json"
OUT_RESULTS = ROOT / "analysis" / "r748_other_languages_control_results.txt"
SEED, SIZE, SAMPLES, N_NULL, N_NULL_LA, ALPHA = 74820261222, 176, 5, 1000, 5000, 0.1
MEET_LINE, CURVE = 0.37, 0.0951
CALIBRATION, CALIBRATION_F1, CAL_PART, N_NULL_CAL, PLANTED = 10000, 40000, 250, 300, 1000
LAYERS = (0.15, 0.20, 0.25, 0.30, 0.40, 0.50)                                 # R704's grid from three twentieths on
N_PLAIN, N_LABELS, PRIOR = 5000, 5000, 5.0                                                           # PRIOR: R704's
GREEK = "ell"
HASHES = {"forms.csv": "30601828761662c5bf8a3f1e4d8f07aa7de485a48ce2e165dd5e8f4017f21565",
          "languages.csv": "47f2b7190b3ebe5d978805474a65c7b63707190eb1a2ac400234a64cb7c20df0"}

# the sounds by the vowel or the consonant series that Linear B would write; a sound in no list stops the script
VOWELS = {"A": "aɑɐʌæɒ", "E": "eɛəɘɜøœ", "I": "iɪɨ", "O": "oɔɤɵ", "U": "uʊɯʉyʏ"}
SERIES = {"P": "pbfɸ", "W": "wvʋβʍɥ", "T": "tʈθ", "D": "dɖð", "K": "kgxɣqɢχcɟçʝ", "M": "mɱ", "N": "nŋɲɳɴ",
          "R": "rlɾɹɻɭɽʎʀʁɺɬɮ", "S": "szʃʒɕʑʂʐɧ", "J": "j"}
SILENT = "hɦħʕʔʜʡʘ"
R_SOUNDS = set("rɾɹɻɽɺ")  # where a language has one of these and no uvular trill, its uvular fricative is K, not R
VOWEL_OF = {c: v for v, cs in VOWELS.items() for c in cs}
SERIES_OF = {c: s for s, cs in SERIES.items() for c in cs}
STOPS = set("PTDKQZ")
WRITTEN = {("M", "N"), ("W", "R"), ("S", "M"), ("N", "W")}       # a-mi-ni-so, wi-ri-za, do-so-mo, pe-ru-si-nu-wo
BREAK = "-"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ----------------------------------------------------------------------------------------- sounds to Linear B's signs
def sounds(segment: str, uvular: str = "R") -> list:
    """One segment of the source as vowels (a small letter) and consonant series (a capital): a diphthong gives two
    vowels; a stop with a sibilant or a lateral in one segment is an affricate, Z; a rounded velar or uvular is Q; a
    sound that Linear B does not write (h, a glottal stop) is BREAK; the uvular fricative is of the series `uvular`."""
    raw = unicodedata.normalize("NFD", segment)
    letters = [c for c in raw if c in VOWEL_OF or c in SERIES_OF or c in SILENT]
    known = set("ʰʷʲˠˤʼ’ːˑˀ͈²³⁴⁵¹") | set(letters)
    strange = [c for c in raw if c not in known and unicodedata.category(c) not in ("Mn", "Lm", "Sk")]
    if strange or (not letters and not all(c in "²³⁴⁵¹" for c in raw)):
        raise SystemExit(f"R748: no rule for the segment {segment!r} ({strange})")
    vowels = [VOWEL_OF[c].lower() for c in letters if c in VOWEL_OF]
    if vowels:
        return vowels
    cons = [c for c in letters if c in SERIES_OF]
    if not cons:
        return [BREAK] if letters else []
    first = uvular if cons[0] == "ʁ" else SERIES_OF[cons[0]]
    if len(cons) > 1 and first in "TD" and SERIES_OF[cons[1]] in "SR":
        return ["Z"]
    return ["Q" if first == "K" and "ʷ" in raw else first]


def join(phones: list) -> list:
    """The sounds of one word made ready for the spelling: a doubled sound is one; a BREAK stays between two vowels
    alone (it keeps ke-ra-a from becoming ke-ra); a glide that closes a syllable is the second vowel of a diphthong,
    however the source writes it."""
    flat = [k for k, _ in itertools.groupby(phones)]
    seq = [p for i, p in enumerate(flat) if p != BREAK
           or (0 < i < len(flat) - 1 and flat[i - 1].islower() and flat[i + 1].islower())]
    for i, p in enumerate(seq):
        if p in ("J", "W") and i and seq[i - 1].islower() and not (i + 1 < len(seq) and seq[i + 1].islower()):
            seq[i] = {"J": "i", "W": "u"}[p]
    return [k for k, _ in itertools.groupby(seq)]


def spell(phones: list, second_i: bool = True) -> list:
    """The signs of one word, by Linear B's rules in short: a consonant before a vowel gives one sign; a stop or an
    affricate before another consonant is written with the next vowel of the word (with I before J and U before W), and
    so are m before n, w before r, s before m and n before w; r, l, n, m, s, j and w before any other consonant, and
    every consonant at the end, are not written; there is no JI and no WU (the vowel alone stands). A vowel after a
    vowel has its own sign; with second_i=False an i that follows another vowel directly is not written."""
    seq, out = join(phones), []
    for i, x in enumerate(seq):
        after = seq[i + 1:]
        if x == BREAK:
            continue
        if x.islower():
            before = seq[i - 1] if i else BREAK
            if before == BREAK or (before.islower() and (second_i or x != "i")):
                out.append(x.upper())
        elif any(y.islower() for y in after):
            if after[0].islower():
                v = after[0].upper()
            elif x in STOPS or (x, after[0]) in WRITTEN:
                v = {"J": "I", "W": "U"}.get(after[0]) or next(y.upper() for y in after if y.islower())
            else:
                continue
            out.append(v if (x, v) in {("J", "I"), ("W", "U")} else x + v)
    return out


def language_words(folder: Path, second_i: bool = True) -> dict:
    """{language: sorted list of different words as tuples of signs}. A form with '+' is cut there into words."""
    csv.field_size_limit(10 ** 7)
    forms, out = collections.defaultdict(list), {}
    with (folder / "forms.csv").open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            forms[row["Language_ID"]] += [part.split() for part in " ".join(row["Segments"].split()).split("+")]
    for language, words in sorted(forms.items()):
        has = {c for word in words for seg in word for c in seg}
        uvular = "K" if R_SOUNDS & has and "ʀ" not in has else "R"
        spelled = (tuple(spell([s for seg in word for s in sounds(seg, uvular)], second_i)) for word in words)
        out[language] = sorted({w for w in spelled if len(w) >= 2})
    return out


# -------------------------------------------------------------------------------------------------- the test of a set
def model(first: collections.Counter, words: list, signs: list | None = None) -> dict:
    """R701's F1 as one distribution over the pairs of signs: {(s1, s2): P(s1) x P(s2 | s1)}, up to a factor. `signs`:
    the inventory, where it is wider than the signs of `words` (R701's F2)."""
    follow = collections.defaultdict(collections.Counter)
    signs = signs or sorted({s for w in words for s in w})
    for w in words:
        for a, b in itertools.pairwise(w):
            follow[a][b] += 1
    out = {}
    for a, k in sorted(first.items()):
        total = sum(follow[a].values()) + ALPHA * len(signs)
        for b in signs:
            out[(a, b)] = k * (follow[a][b] + ALPHA) / total
    return out


def draw(pairs: list, cum: list, size: int, rng: random.Random) -> set:
    """The places of `size` different pairs, drawn one after the other in proportion to the weights."""
    if len(pairs) < size:
        raise SystemExit(f"R748: only {len(pairs)} pairs for a set of {size}")
    index, got = range(len(pairs)), set()
    while len(got) < size:
        for i in rng.choices(index, cum_weights=cum, k=size):
            got.add(i)
            if len(got) == size:
                break
    return got


def one_set(attested: set, weights: dict, value: dict, n_null: int, rng: random.Random) -> dict:
    """The test of one set of initials: d, the surrogates' mean, the surplus, z and R701's p."""
    pairs = [p for p in weights if p not in attested]
    cum = list(itertools.accumulate(weights[p] for p in pairs))
    vals = [value.get(p, 0) for p in pairs]
    size = len(attested)
    d = sum(value.get(p, 0) for p in attested) / size
    null = [sum(vals[i] for i in draw(pairs, cum, size, rng)) / size for _ in range(n_null)]
    mean = sum(null) / n_null
    sd = math.sqrt(sum((x - mean) ** 2 for x in null) / (n_null - 1))
    return {"d": d, "null_mean": mean, "surplus": d - mean, "z": (d - mean) / sd,
            "p": (sum(x >= d - 1e-12 for x in null) + 1) / (n_null + 1)}


def run_language(name: str, words: list, value: dict, size: int = SIZE, samples: int = SAMPLES,
                 n_null: int = N_NULL) -> dict | None:
    """The samples of one language, each grown word by word until it has `size` different initials, each tested as one
    set; 'meet' is the share of its initials that begin a word of either Linear B list. None if the language has fewer
    initials."""
    long = [w for w in words if len(w) >= 3]
    if len({w[:2] for w in long}) < size:
        return None
    rows = []
    for k in range(samples):
        rng = random.Random(f"{SEED}/{name}/{k}")
        order, chosen, seen = long[:], [], set()
        rng.shuffle(order)
        for w in order:
            chosen.append(w)
            seen.add(w[:2])
            if len(seen) == size:
                break
        row = one_set(seen, model(collections.Counter(w[0] for w in chosen), words), value, n_null, rng)
        rows.append({**row, "meet": sum(p in value for p in seen) / size, "words": len(chosen)})
    return {"words": len(words), "initials": len({w[:2] for w in long}), "samples": rows}


# ---------------------------------------------------------------------------------------------- Linear B and Linear A
def linear_b_values(r701) -> tuple:
    """{pair of signs: 1 if only names begin with it, -1 if only common words do, 0 if both do}, and R701's two sets."""
    lex, names_all = r701.r692.load_lb()
    names = r701.initials(sorted(names_all & set(lex)))
    words = r701.initials(sorted(set(lex) - names_all))
    return {p: (p in names) - (p in words) for p in names | words}, names, words


def linear_a_words(r701, corpus: Path, fold: bool = False) -> tuple:
    """R701's Linear A side of a corpus file: the words that stand in entries and the others, as tuples of signs."""
    r692 = r701.r692
    keep, r692.CORPUS = r692.CORPUS, corpus
    try:
        records = r692.load_la_layout()
    finally:
        r692.CORPUS = keep
    signs = lambda t: tuple(s.rstrip("23") if fold else s for s in r692.signs_of(t))
    entries = {signs(t) for r in records for t in r["entries"]}
    return entries, {signs(t) for r in records for t in r["words"]} - entries


def linear_a(r701, corpus: Path, which: str = "entries", fold: bool = False) -> tuple:
    """The initials of Linear A's words of three signs or more, and the models that R701 and R704 make their surrogates
    from, {F1, F2, F3}: first signs of those words; neighbours in all words (F1), in the words outside entries (F2), or
    the pairs that begin those (F3, backed by F2 with R704's weight); a numbered sign in no pair. `which` is 'entries'
    (R701's) or 'others': the words that stand in no entry."""
    entries, others = linear_a_words(r701, corpus, fold)
    used = entries if which == "entries" else others
    first = collections.Counter(w[0] for w in used if len(w) >= 3 and r701.plain(w[0]))
    initials = {w[:2] for w in used if len(w) >= 3 and r701.plain(w[0]) and r701.plain(w[1])}

    def parts(words: set) -> list:
        return [tuple(g) for w in sorted(words) for plain, g in itertools.groupby(w, r701.plain) if plain]

    signs = sorted({s for w in entries | others for s in w if r701.plain(s)})
    f1, f2 = model(first, parts(entries | others), signs), model(first, parts(others), signs)
    begin = collections.defaultdict(collections.Counter)
    for w in others:
        if len(w) >= 2 and r701.plain(w[0]) and r701.plain(w[1]):
            begin[w[0]][w[1]] += 1
    f3 = {(x, y): (first[x] * begin[x][y] + PRIOR * f2[(x, y)]) / (sum(begin[x].values()) + PRIOR) for x, y in f2}
    return initials, {"F1": f1, "F2": f2, "F3": f3}


def bank(pairs: list, cum: list, value: dict, depth: int, n: int, rng: random.Random) -> list:
    """`n` rows of `depth` different pairs, each with its value, in the order in which they were drawn. The first pairs
    of a row that are not in a set X are a draw from the pairs without X, so that one bank serves many sets."""
    rows, index = [], range(len(pairs))
    for _ in range(n):
        row: dict = {}
        while len(row) < depth:
            for i in rng.choices(index, cum_weights=cum, k=depth):
                row.setdefault(pairs[i], value.get(pairs[i], 0))
        rows.append(list(row.items())[:depth])
    return rows


def against(chosen: set, rows: list, value: dict) -> tuple:
    """(surplus, p) of a set against a bank, its own pairs left out."""
    size, d, null = len(chosen), sum(value.get(p, 0) for p in chosen), []
    for row in rows:
        total, need = 0, size
        for p, v in row:
            if p not in chosen:
                total += v
                need -= 1
                if not need:
                    break
        else:
            raise SystemExit("R748: a row of the bank is too short")
        null.append(total)
    return (d - sum(null) / len(null)) / size, (sum(x >= d for x in null) + 1) / (len(null) + 1)


def tested_sets(args: tuple) -> list:
    """[(surplus, p)] of `n` sets of `size` pairs drawn from the model itself, each tested as Linear A was, against one
    bank; with a layer, that share of each set is first put out for initials of Linear B names, as R704 planted them."""
    weights, size, value, n, n_null, seed, layer, names = args
    rng, out = random.Random(seed), []
    pairs = list(weights)
    cum = list(itertools.accumulate(weights.values()))
    rows = bank(pairs, cum, value, 2 * size, n_null, rng)
    for _ in range(n):
        chosen = sorted(pairs[i] for i in draw(pairs, cum, size, rng))
        if layer:
            rng.shuffle(chosen)
            kept = set(chosen[round(layer * size):])
            chosen = kept | set(rng.sample([p for p in names if p not in kept], size - len(kept)))
        out.append(against(set(chosen), rows, value))
    return out


def sets_of(weights: dict, size: int, value: dict, name: str, workers: int, sets: int, part: int, n_null: int,
            layer: float = 0.0, names: tuple = ()) -> list:
    """`sets` tested sets, made in parts of their own seeds."""
    jobs = [(weights, size, value, part, n_null, f"{SEED}/{name}/{layer}/{k}", layer, names)
            for k in range(math.ceil(sets / part))]
    return [x for rows in run_jobs(tested_sets, jobs, workers) for x in rows][:sets]


def r704_again(initials: set, models: dict, value: dict, names: list, corpus: str, workers: int = 1,
               sets: int = CALIBRATION, planted: int = PLANTED, part: int = CAL_PART, n_null: int = N_NULL_CAL,
               n_la: int = N_NULL_LA, n_plain: int = N_PLAIN, sets_f1: int = CALIBRATION_F1) -> dict:
    """R701's and R704's test of Linear A, calibrated: for each model Linear A's row, the share of the model's own sets
    with p < 0.01, the calibrated p (the add-one share of sets with a surplus as high) and the plain test; the largest
    of the three p; the power of R704's planted layers at the line that one set in a hundred reaches (F1); and what
    R704's rule gives with these numbers (its control passes if some layer of the grid is found in 80 of 100 sets; its
    layer of Linear B words, which was never found, is not tried again)."""
    size, d, out = len(initials), sum(value.get(p, 0) for p in initials) / len(initials), {}
    for f, weights in models.items():
        la = one_set(initials, weights, value, n_la, random.Random(f"{SEED}/again/{corpus}/{f}"))
        got = sets_of(weights, size, value, f"calibration/{corpus}/{f}", workers, sets_f1 if f == "F1" else sets, part,
                      n_null)
        pairs, rng = list(weights), random.Random(f"{SEED}/plain/{corpus}/{f}")
        cum, vals = list(itertools.accumulate(weights.values())), [value.get(p, 0) for p in weights]
        plain = [sum(vals[i] for i in draw(pairs, cum, size, rng)) / size for _ in range(n_plain)]
        out[f] = {"surplus": la["surplus"], "z": la["z"], "p_by_the_published_rule": la["p"], "sets": len(got),
                  "share_with_p_below_0.01": sum(p < 0.01 for _, p in got) / len(got),
                  "calibrated_p": (sum(x >= la["surplus"] - 1e-12 for x, _ in got) + 1) / (len(got) + 1),
                  "plain_p": (sum(x >= d - 1e-12 for x in plain) + 1) / (n_plain + 1)}
        if f == "F1":
            line = sorted(x for x, _ in got)[min(len(got) - 1, int(0.99 * len(got)))]
    power = {str(x): sum(y >= line for y, _ in sets_of(models["F1"], size, value, f"planted/{corpus}", workers, planted,
                                                      part, n_null, x, tuple(names))) / planted for x in LAYERS}
    p = {f: r["calibrated_p"] for f, r in out.items()}
    found = any(x >= 0.80 for x in power.values())
    label = ("CONTROL_FAIL" if not found else "FORMANT_LINK_CALIBRATED" if max(p.values()) < 0.01 else
             "POSITIONAL_NULL_EXPLAINS" if p["F3"] >= 0.05 else "INDETERMINATE")
    return {"models": out, "largest_calibrated_p": max(p.values()), "line_of_one_in_a_hundred": line,
            "power_at_that_line": power, "r704s_rule_gives": label}


def contrast(r701, corpus: Path, value: dict, n: int = N_LABELS) -> dict:
    """Linear A's own contrast: d of the words in entries less d of the others (words of three signs or more), and how
    often it is as high when the label 'entry' is dealt anew over the words."""
    entries, others = (sorted(w[:2] for w in x if len(w) >= 3 and r701.plain(w[0]) and r701.plain(w[1]))
                       for x in linear_a_words(r701, corpus))

    def d(pairs: list) -> float:
        return sum(value.get(p, 0) for p in set(pairs)) / len(set(pairs))

    pool, k, rng = entries + others, len(entries), random.Random(f"{SEED}/contrast/{corpus.name}")
    observed, high = d(entries) - d(others), 0
    for _ in range(n):
        rng.shuffle(pool)
        high += d(pool[:k]) - d(pool[k:]) >= observed - 1e-12
    return {"words_in_entries": k, "other_words": len(others), "difference": observed, "p": (high + 1) / (n + 1)}


# -------------------------------------------------------------------------------------------------------- the verdict
def over_families(rows: dict, family: dict, fn) -> float:
    """fn(sample), averaged over the samples of a language, the languages of a family and the families."""
    fam = collections.defaultdict(list)
    for k, r in rows.items():
        fam[family[k]].append(sum(map(fn, r["samples"])) / len(r["samples"]))
    return sum(sum(v) / len(v) for v in fam.values()) / len(fam)


def label_of(a: float, m: float, meet: float, s: float) -> str:
    """The registered rule, read from the top: a low MEET bars 'do not lean' and nothing else."""
    return ("OTHER_LANGUAGES_LEAN_TOO" if a >= 0.20 or m >= s / 2 else "INDETERMINATE" if a > 0.05 or m > s / 4 else
            "CONTROL_FAIL" if meet < MEET_LINE else "OTHER_LANGUAGES_DO_NOT_LEAN")


def verdict(la: dict, rows: dict, family: dict) -> dict:
    """The verdict and the numbers it rests on; `la` is Linear A's row that decides."""
    counted = {k: r for k, r in rows.items() if r is not None and k != GREEK}
    other = {k: r for k, r in counted.items() if family[k] != "Indo-European"}

    def numbers(rs: dict) -> dict:
        return {"share_with_linear_as_z": over_families(rs, family, lambda s: s["z"] >= la["z"]),
                "mean_surplus": over_families(rs, family, lambda s: s["surplus"]),
                "share_with_linear_as_surplus": over_families(rs, family, lambda s: s["surplus"] >= la["surplus"])}

    n, meet = numbers(counted), over_families(counted, family, lambda s: s["meet"])
    a, m, s = n["share_with_linear_as_z"], n["mean_surplus"], la["surplus"]
    return {"verdict": label_of(a, m, meet, s), "languages": len(counted),
            "families": len({family[k] for k in counted}), **n, "linear_as_surplus": s, "linear_as_z": la["z"],
            "meet": meet,
            "size": 0.20 * (s - max(m, 0.0)) / CURVE, "without_indo_european": numbers(other) if other else None}


# ------------------------------------------------------------------------------------------------------------- report
def results_lines(d: dict) -> list:
    v = d["verdict"]

    def three(n: dict) -> str:
        return (f"share of samples with Linear A's z or more {100 * n['share_with_linear_as_z']:.1f}%, mean surplus "
                f"{n['mean_surplus']:+.3f}, share with Linear A's surplus or more "
                f"{100 * n['share_with_linear_as_surplus']:.1f}%")

    def mean(r: dict, k: str) -> float:
        return sum(s[k] for s in r["samples"]) / len(r["samples"])

    out = ["R748 -- DO THE WORDS OF OTHER LANGUAGES LEAN TO LINEAR B'S NAMES AS LINEAR A'S DO? (registered)",
           f"NorthEuraLex forms.csv sha256 {d['input_sha256'][:16]}...; seed {SEED}; {SIZE} initials, {SAMPLES} "
           f"samples of a language, {N_NULL} surrogate sets each;", f"Linear B's names begin with "
           f"{d['linear_b']['names']} "
           f"different pairs of signs, its common words with {d['linear_b']['words']}", "", "LINEAR A"]
    out += [f"   {k}: {r['initials']} initials; d {r['d']:+.3f}, surrogates' mean {r['null_mean']:+.3f}, surplus "
            f"{r['surplus']:+.3f}, z {r['z']:+.2f}, R701's p {r['p']:.4f}" for k, r in d["linear_a"].items()]
    out += ["", "R701'S AND R704'S TEST, CALIBRATED (sets drawn from each model, each tested as Linear A was)"]
    for k, c in d["r704_again"].items():
        out += [f"   {k}, {f}: surplus {x['surplus']:+.3f}, z {x['z']:.2f}, p by the published rule "
                f"{x['p_by_the_published_rule']:.4f}; "
                f"of {x['sets']} sets {100 * x['share_with_p_below_0.01']:.1f}% have p < 0.01; calibrated p "
                f"{x['calibrated_p']:.4f}; plain test {x['plain_p']:.4f}" for f, x in c["models"].items()]
        out += [f"   {k}: the largest calibrated p {c['largest_calibrated_p']:.4f}; one set in a hundred reaches a "
                f"surplus of {c['line_of_one_in_a_hundred']:+.3f}, a planted layer of "
                + ", ".join(f"{100 * float(x):.0f}% in {100 * y:.0f}" for x, y in c["power_at_that_line"].items())
                + f" of 100 sets; R704's rule gives {c['r704s_rule_gives']}"]
    out += [f"   the contrast inside Linear A, {k}: d of {c['words_in_entries']} words in entries less d of "
            f"{c['other_words']} others {c['difference']:+.3f}, p {c['p']:.4f} with the label dealt anew"
            for k, c in d["contrast"].items()]
    greek = d["languages"].get(GREEK, {}).get("result")
    out += ["", f"THE OTHER LANGUAGES ({v['languages']} counted, of {v['families']} families; every number a mean over "
            "the families)", f"   {three(v)}", f"   Linear A: z {v['linear_as_z']:+.2f}, surplus "
            f"{v['linear_as_surplus']:+.3f}; {100 * v['meet']:.1f}% of the initials begin a word of either Linear B "
            f"list (line {100 * MEET_LINE:.0f}%)", f"   without Indo-European: {three(v['without_indo_european'])}",
            f"   with the second i of a diphthong left out: {three(d['second_i_left_out'])}",
            "   Greek, which does not count: " + (f"mean surplus {mean(greek, 'surplus'):+.3f} (expected beforehand: "
            "below zero)" if greek else "too few initials"), "", f"VERDICT: {v['verdict']}",
            f"   Linear A's lean above the other languages', in units of R704's planted layer: {v['size']:.2f}",
            f"   (by the baseline corpus's surplus and z, without weight: {d['by_the_baseline']['verdict']}, "
            f"{d['by_the_baseline']['size']:.2f}; with the second i left out: {d['second_i_left_out']['verdict']})", "",
            "EACH LANGUAGE (mean surplus and mean z of its samples; by surplus)"]
    for x in sorted(d["languages"].values(), key=lambda x: -mean(x["result"], "surplus") if x["result"] else 9):
        r = x["result"]
        out.append(f"   {x['name']} ({x['family']}{', not counted' if x is d['languages'].get(GREEK) else ''}): "
                   + (f"fewer than {SIZE} initials" if r is None else f"{r['words']} words, {r['initials']} initials; "
                      f"surplus {mean(r, 'surplus'):+.3f}, z {mean(r, 'z'):+.2f}, in either list "
                      f"{mean(r, 'meet'):.2f}"))
    return out


def run_jobs(fn, jobs: list, workers: int) -> list:
    """fn over the jobs, in this process or in several; every job has seeds of its own."""
    if workers <= 1:
        return list(map(fn, jobs))
    with concurrent.futures.ProcessPoolExecutor(workers) as pool:
        return list(pool.map(fn, jobs))


def _language(args: tuple) -> tuple:
    return args[0], run_language(*args)


def run_all(words: dict, value: dict, workers: int, **sizes) -> dict:
    jobs = [(k, w, value, *sizes.values()) for k, w in words.items()]
    return dict(run_jobs(_language, jobs, workers))


def linear_a_rows(r701, value: dict) -> dict:
    """Linear A's rows of the report."""
    rows = {}
    for name, corpus, which, fold in (
            ("entry words, the baseline corpus", r701.r692.CORPUS, "entries", False),
            ("entry words, the current corpus", CURRENT, "entries", False),
            ("entry words, the current corpus, RA2 and the like folded", CURRENT, "entries", True),
            ("words that stand in no entry, the baseline corpus", r701.r692.CORPUS, "others", False),
            ("words that stand in no entry, the current corpus", CURRENT, "others", False)):
        initials, models = linear_a(r701, corpus, which, fold)
        rows[name] = {"initials": len(initials), "meet": sum(p in value for p in initials) / len(initials),
                      **one_set(initials, models["F1"], value, N_NULL_LA, random.Random(f"{SEED}/LA/{name}"))}
    return rows


def main(argv: list) -> dict:
    folder = os.environ.get("LINA_NORTHEURALEX")
    if not folder or not (Path(folder) / "forms.csv").is_file():
        raise SystemExit("R748: LINA_NORTHEURALEX must name the folder with forms.csv and languages.csv")
    folder = Path(folder)

    def sha(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    for name, want in HASHES.items():
        if sha(folder / name) != want:
            raise SystemExit(f"R748: {name} is not the registered file")
    workers = int(argv[argv.index("--workers") + 1]) if "--workers" in argv else 1
    r701 = _load("r701_for_r748", "analysis/r701_formant_transfer_crossfit.py")
    value, names, words = linear_b_values(r701)
    with (folder / "languages.csv").open(encoding="utf-8", newline="") as fh:
        info = {r["ID"]: {"name": r["Name"], "family": r["Family"]} for r in csv.DictReader(fh)}
    family = {k: v["family"] for k, v in info.items()}
    la = linear_a_rows(r701, value)
    corpora = {"the baseline corpus": r701.r692.CORPUS, "the current corpus": CURRENT}
    again = {k: r704_again(*linear_a(r701, path), value, sorted(names), k, workers) for k, path in corpora.items()}
    own = {k: contrast(r701, path, value) for k, path in corpora.items()}
    decides, baseline = la["entry words, the current corpus"], la["entry words, the baseline corpus"]
    rows = run_all(language_words(folder), value, workers)
    other = run_all(language_words(folder, second_i=False), value, workers)
    out = {"round": "r748", "registered": True, "seed": SEED, "input_sha256": HASHES["forms.csv"],
           "layer_sha256": sha(CURRENT), "linear_b": {"names": len(names), "words": len(words)}, "linear_a": la,
           "r704_again": again, "contrast": own, "verdict": verdict(decides, rows, family),
           "by_the_baseline": verdict(baseline, rows, family), "second_i_left_out": verdict(decides, other, family),
           "languages": {k: {**info[k], "result": r} for k, r in rows.items()}}
    out = json.loads(json.dumps(out, ensure_ascii=False))
    lines = results_lines(out)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
