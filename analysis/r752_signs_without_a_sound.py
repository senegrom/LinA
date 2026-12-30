"""
R752 -- THE SIGNS WITHOUT A SOUND: WHAT THREE ROUTES TO THEM CAN GIVE TODAY (post hoc; no sign gets a value)
============================================================================================================

Why. R691 had closed the way from the signs that a sign changes with to its consonant, by an expected value that cannot
occur (R750). Here that way is measured with the right one, and two others beside it.

1. THE SIGNS IT CHANGES WITH, on Linear B alone, where the answers are known. Two words that differ in one sign share
   the consonant of that sign more often than chance allows (R687). Each sign is hidden in turn. Its partners are the
   signs it changes with in such pairs. Under the consonant c a partner Y has the probability f(Y) x (rho if Y has the
   consonant c, else 1) / Z, f(Y) being Y's share of the ends of all pairs that do not hold the hidden sign. rho, the
   tilt, is fitted on those pairs as well, so that a sign meets another one with these odds and never itself. Before the
   partners are looked at every consonant is as likely as any other. A sign is TOLD when one consonant has a probability
   of 0.8 or more. The same for the vowel. This is done on the whole list of Linear B, on parts of it, and on parts that
   have as many words as Linear A, of the same lengths; Linear A comes in with nothing but these sizes. The five signs
   of a bare vowel are left out. control() puts the consonants to R691's registered rule for Linear B: of the signs
   that are told 80% have to be right, and at most half may stay untold; at this line, and at R691's own (0.6).
2. THE SAME WORD ON A TABLET THAT BELONGS WITH ANOTHER. Some tablets share words beyond chance (R750). If a word of one
   stands on the other with one sign changed, the two signs may sound alike. near_words() counts words of three signs
   or more that differ in one sign and stand on two tablets that share three words or more, and what the words give when
   they are dealt anew among the tablets.
3. THE SAME WORD IN LINEAR B. A word of Linear A with one sign of unknown sound, and a word of Linear B that agrees in
   all the others: counterparts() lists them.
4. THE COMPANY IT KEEPS. Added on 29 December 2026: by_company() hides signs of known languages and foretells vowel and
   consonant from what stands before and after them. It runs with --local alone, since it takes R770's word lists, which
   are not in the repository (LINA_R770_LISTS), and R775's program; of Linear A it has sizes, and tries no sign of it.

What follows. How far each route reaches with the texts there are. No sign of Linear A gets a value here.
Usage: r752_signs_without_a_sound.py            parts 1 to 3 (standard library only; under a minute)
       r752_signs_without_a_sound.py --local    part 4 alone (numpy, the local lists; about two minutes)
"""
from __future__ import annotations

import collections
import importlib.util
import itertools
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
OUT_JSON = ROOT / "reports" / "r752" / "signs_without_a_sound.json"
OUT_RESULTS = ROOT / "analysis" / "r752_signs_without_a_sound_results.txt"
SYLLABLE = re.compile(r"([djkmnpqrstwz]?)([aeiou])")
SEED, TOLD, R691S_LINE, LINEAR_A_DRAWS = 752, 0.8, 0.6, 20
PARTS = {"2,400 words": (2400, 2), "1,200 words": (1200, 4)}          # so many words, drawn so often
DEALS = 400                                                          # how often part 2 deals the words anew


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def pairs_of(words, r687) -> list:
    """The two signs of each pair of words that differ in one sign, both of them a consonant and a vowel."""
    both = [(x, y) for *_, x, y in r687.minimal_pairs(collections.Counter(dict.fromkeys(words, 1)))]
    return [(x, y) for x, y in both if all((m := SYLLABLE.fullmatch(s)) and m.group(1) for s in (x, y))]


def expected_same(ends: dict, kind: dict, rho: float) -> float:
    """The share of pairs of one kind when each sign meets another with these odds, and never itself."""
    whole, by = sum(ends.values()), collections.Counter()
    for s, k in ends.items():
        by[kind[s]] += k
    out = 0.0
    for s, k in ends.items():
        like = by[kind[s]] - k
        out += k / whole * rho * like / (whole - k + (rho - 1) * like)
    return out


def fit(pairs: list, kind: dict) -> float:
    """The tilt at which the model gives as many pairs of one kind as there are; 1 where there are no more than that."""
    ends = collections.Counter(s for p in pairs for s in p)
    same = sum(kind[a] == kind[b] for a, b in pairs) / len(pairs)
    low, high = 1.0, 50.0
    if expected_same(ends, kind, low) >= same:
        return low
    for _ in range(40):
        mid = (low + high) / 2
        low, high = (mid, high) if expected_same(ends, kind, mid) < same else (low, mid)
    return low


def posterior(partners: list, rest: list, kind: dict) -> dict:
    """{kind: probability} for a hidden sign from its partners; f and rho come from the pairs of the other signs."""
    rho, ends = fit(rest, kind), collections.Counter(s for p in rest for s in p)
    whole, share = sum(ends.values()), collections.Counter()
    for s, k in ends.items():
        share[kind[s]] += k / whole
    count = collections.Counter(kind[y] for y in partners)
    logs = {c: count[c] * math.log(rho) - len(partners) * math.log(1 + (rho - 1) * share[c])
            for c in set(kind.values())}
    top = max(logs.values())
    weights = {c: math.exp(v - top) for c, v in logs.items()}
    return {c: w / sum(weights.values()) for c, w in weights.items()}


def leave_one_out(pairs: list, kind: dict) -> dict:
    """Each sign hidden in turn: how many come out right (kinds that are equally likely share the point), how many are
    told, how many of these are right, and how many guessing gives."""
    signs, out = sorted({s for p in pairs for s in p}), collections.Counter()
    kind = {s: kind[s] for s in signs}
    for s in signs:
        partners, rest = [b if a == s else a for a, b in pairs if s in (a, b)], [p for p in pairs if s not in p]
        if not rest:
            continue
        odds = posterior(partners, rest, kind)
        best = [c for c, p in odds.items() if p > max(odds.values()) - 1e-12]
        out["signs"] += 1
        out["right"] += (kind[s] in best) / len(best)
        out["told"] += max(odds.values()) >= TOLD
        out["told_and_right"] += max(odds.values()) >= TOLD and best == [kind[s]]
        out["told_at_0.6"] += max(odds.values()) >= R691S_LINE
        out["told_at_0.6_and_right"] += max(odds.values()) >= R691S_LINE and best == [kind[s]]
        out["by_guessing"] += 1 / len(odds)
    keys = ("signs", "right", "told", "told_and_right", "told_at_0.6", "told_at_0.6_and_right", "by_guessing")
    return {**{k: out[k] for k in keys}, "pairs": len(pairs), "tilt": fit(pairs, kind)}


def control(row: dict) -> dict:
    """R691's rule for its control, at both lines: the share of the told signs that are right, the share of the signs
    that stay untold, and whether the control passes."""
    out = {}
    for line, told in ((str(TOLD), "told"), (str(R691S_LINE), "told_at_0.6")):
        right = row[told + "_and_right"] / row[told] if row[told] else 0.0
        untold = 1 - row[told] / row["signs"]
        out[line] = {"right": round(right, 2), "untold": round(untold, 2), "passes": right >= 0.8 and untold <= 0.5}
    return out


def same_length(on: dict) -> int:
    """How many pairs of different words of three signs or more have the same length."""
    size = collections.Counter(len(w.split("-")) for w in set().union(*on.values()))
    return sum(k * (k - 1) // 2 for n, k in size.items() if n >= 3)


def drawn(words: list, lengths: dict, rng: random.Random) -> list:
    """As many words of each length as `lengths` says."""
    by = collections.defaultdict(list)
    for w in words:
        by[len(w.split("-"))].append(w)
    return [w for n, k in sorted(lengths.items()) for w in rng.sample(by[n], min(k, len(by[n])))]


def mean_of(rows: list) -> dict:
    return {"draws": len(rows), **{k: round(sum(r[k] for r in rows) / len(rows), 2 if k == "tilt" else 1)
                                   for k in rows[0]}}


# ------------------------------------------------------------------------------------------------------ parts 2 and 3
def one_sign_other(words) -> dict:
    """{word: the words of the same length that differ from it in one sign}, for words of three signs or more."""
    by, out = collections.defaultdict(set), collections.defaultdict(set)
    for w in words:
        s = w.split("-")
        for i in range(len(s) if len(s) >= 3 else 0):
            by[len(s), i, tuple(s[:i] + s[i + 1:])].add(w)
    for ws in by.values():
        for a, b in itertools.permutations(ws, 2):
            out[a].add(b)
    return out


def near_words(on: dict, near: dict, r750, least: int = 3) -> list:
    """The pairs of near-equal words of which one stands on the one and the other on the other of two tablets that share
    `least` words or more: (word, word, number of shared words, tablets)."""
    out = {}
    for (t, u), n in r750.shared(on).items():
        if n >= least:
            for a in on[t] - on[u]:
                for b in near.get(a, set()) & (on[u] - on[t]):
                    key = tuple(sorted((a, b)))
                    out[key] = max(out.get(key, (0, "", "")), (n, t, u))
    return [[a, b, *v] for (a, b), v in sorted(out.items())]


def tablets(layer: dict, r490, r750) -> dict:
    """{tablet: its words}, the sides of a tablet taken together, as R750 has them."""
    signs, on = r750.Signs(layer, r490), collections.defaultdict(set)
    for rid, rec in layer.items():
        if rec["support"] in r750.TABLETS:
            on[re.sub(r"[a-d]$", "", rid)] |= set(filter(signs.word, r750.tokens(rec, r490)))
    return {t: ws for t, ws in on.items() if ws}


def counterparts(words, other: set) -> dict:
    """Words of three signs or more with one sign of unknown sound (a number with a star), by length: how many, and
    those that meet a word of `other` which agrees in all the other signs."""
    by = collections.defaultdict(list)
    for w in sorted(other):
        s = w.split("-")
        for i in range(len(s)):
            by[len(s), i, tuple(s[:i] + s[i + 1:])].append(w)
    out = {}
    for w in sorted(words):
        s = w.split("-")
        unknown = [i for i, x in enumerate(s) if x.startswith("*")]
        if len(s) >= 3 and len(unknown) == 1:
            one = out.setdefault(str(len(s)), {"words": 0, "meet": {}})
            one["words"] += 1
            there = by.get((len(s), unknown[0], tuple(x for x in s if not x.startswith("*"))), [])
            if there:
                one["meet"][w] = there
    return dict(sorted(out.items(), key=lambda x: int(x[0])))


# ----------------------------------------------------------------------------- part 4: known languages alone (--local)
def by_company(lists: dict, r775, sizes=(1, 2, 4, 8), places=(5, 10, 20, 40, 80), left: int = 15) -> list:
    """Every sign of known languages hidden in turn, all its places gone but a few: how often is its vowel, or its
    consonant, told from what stands on either side (an end of the word; a plain vowel, and which; a sign with a
    consonant, its vowel, its consonant)? For each syllable these shares are the shares in all x a factor of the
    consonant x a factor of the vowel, fitted in turn on the other signs and shrunk to 1; the signs of one syllable may
    differ (Dirichlet-multinomial). Every syllable is as likely before; `left`: or only so many are, the right one,
    those that no sign has, and others by lot (Linear A's known signs leave 15 of the 60). Languages count alike."""
    np, got = r775.np, collections.defaultdict(lambda: collections.defaultdict(list))
    width, columns, lgamma = np.tile((3, 5, 5, 12), 2), np.arange(50), np.vectorize(math.lgamma)
    alike = np.repeat((20, 10, 20, 40) * 2, width)           # the larger, the more alike are the signs of one syllable
    whole = lambda x: np.repeat(np.add.reduceat(x, np.cumsum(width) - width, -1), width, -1)
    lot, rng = random.Random(SEED), np.random.default_rng(SEED)

    def side(s: str) -> list:                                          # the columns that a neighbour fills, of the 25
        x = r775.sound(s)
        return [0] if s in "<>" else [] if not x else [1, 3 + r775.VOWELS.index(x[1])] if not x[0] else [
            2, 8 + r775.VOWELS.index(x[1]), 13 + r775.CONSONANTS.index(x[0])]

    def syllables(t, c, v):                                             # what stands beside each of the 60, in shares
        t = t / (1 + t[:, :3].sum(1) / 50)[:, None]                          # common signs do not drown the others
        share, a, b = (t.sum(0) + 1e-9) / whole(t.sum(0) + 1e-9), np.ones((12, 50)), np.ones((5, 50))
        for one, mine, other, its in ((a, c, b, v), (b, v, a, c)) * 6:
            member, x = (mine == np.arange(len(one))[:, None]).astype(float), share * other[its]
            one[:] = (member @ t + 20 * share) / (member @ (x * whole(t) / whole(x * one[mine])) + 20 * share)
        p = share * np.repeat(a, 5, 0) * np.tile(b, (12, 1))
        return p / whole(p)

    for times, (language, pool) in itertools.product(sizes, [(k, x) for k, pools in lists.items() for x in pools]):
        rows, at = r775.shared(r775.draw(pool, lot, {k: n * times for k, n in r775.LENGTHS.items()})), []
        if len(rows) < 450 * times:                                                 # too few words, as in R775
            continue
        for w, last_counts in rows:
            w = ("<", *w, ">") if last_counts else ("<", *w[:-1], "?")
            at += [(*w[i - 1:i + 2], side(w[i - 1]) + [25 + k for k in side(w[i + 1])])
                   for i in range(1, len(w) - 1) if side(w[i])[:1] == [2]]
        before, sign, after = (np.array([y[k] for y in at]) for k in range(3))
        x, (names, often) = np.array([np.isin(columns, y[3]) for y in at], float), np.unique(sign, return_counts=True)
        c, v = (np.array([side(s)[k] - z for s in names]) for k, z in ((2, 13), (1, 8)))
        cell, member = 5 * c + v, (sign == names[:, None]).astype(float)
        for h in np.flatnonzero(often >= min(places)):
            y = x * np.where(columns < 25, (before != names[h])[:, None], (after != names[h])[:, None])
            p = syllables(member @ y * (names != names[h])[:, None], c, v)
            some = sorted(range(60), key=lambda k: (k != cell[h], k in cell, rng.random()))
            for n in (n for n in places if n <= often[h]):
                own, result = y[rng.choice(np.flatnonzero(member[h]), n, replace=False)].sum(0), []
                a, own = (alike * p)[:, own > 0], own[own > 0]
                points = (lgamma(a + own) - lgamma(a)).sum(1)
                for these in (some, some[:left]):
                    q = np.exp(np.where(np.isin(np.arange(60), these), points - points[these].max(), -np.inf))
                    for chance, right in ((q.reshape(12, 5).sum(0), v[h]), (q.reshape(12, 5).sum(1), c[h])):
                        told, first = chance.max() >= TOLD * q.sum(), chance.argmax() == right
                        result += [first, told, told and first]
                got[times, n][language].append(result)
    kinds = ("vowel", "consonant", f"vowel, one of {left} syllables", f"consonant, one of {left} syllables")
    of_100 = lambda by: np.mean([np.mean(r, 0) for r in by.values()], 0).reshape(4, 3) * 100
    return [{"words": times * sum(r775.LENGTHS.values()), "places": n, "languages": len(by),
             "signs": sum(map(len, by.values())), **dict(zip(kinds, of_100(by).round(1).tolist()))}
            for (times, n), by in got.items()]


def company_lines(rows: list) -> list:
    out = ["4. THE COMPANY A SIGN KEEPS, KNOWN LANGUAGES ALONE",
           "Of 100 hidden signs: for how many the first guess is right (by guessing: the vowel 20, the consonant 8);",
           "in brackets how many are told with a probability of 0.8 or more, and how many so and rightly"]
    for r in rows:
        some = [f"{k} {x[0]:.0f} ({x[1]:.0f}, {x[2]:.0f})" for k, x in r.items() if isinstance(x, list)]
        out.append(f"   {r['words']:5,} words, {r['languages']:3} languages, {r['places']:2} places ({r['signs']:,} "
                   f"signs): {'; '.join(some)}")
    return out


def build() -> dict:
    r687 = _load("r687_for_r752", "analysis/r687_grid_consistency_minimal_pairs.py")
    r750 = _load("r750_for_r752", "analysis/r750_short_paper_numbers.py")
    words = sorted(w for w in r687.load_lb() if all(SYLLABLE.fullmatch(s) for s in w.split("-")))
    r687.CORPUS = CURRENT
    linear_a = sorted(r687.load_la()[1])
    plain = [t.lower() for t in linear_a if all(SYLLABLE.fullmatch(s) for s in t.lower().split("-"))]
    lengths = dict(sorted(collections.Counter(len(t.split("-")) for t in plain).items()))
    rng, lists = random.Random(SEED), {"the whole list": [words]}
    for name, (size, draws) in PARTS.items():
        lists[name] = [rng.sample(words, size) for _ in range(draws)]
    lists["as many words as Linear A, of the same lengths"] = [
        drawn(words, lengths, rng) for _ in range(LINEAR_A_DRAWS)]
    found = {name: [pairs_of(ws, r687) for ws in many] for name, many in lists.items()}
    result = {}
    for what, group in (("consonant", 1), ("vowel", 2)):
        result[what] = {}
        for name, many in found.items():
            rows = [leave_one_out(ps, {s: SYLLABLE.fullmatch(s).group(group) for p in ps for s in p}) for ps in many]
            result[what][name] = mean_of(rows)
    layer = json.loads(CURRENT.read_text(encoding="utf-8"))
    on = tablets(layer, r750.r747._load("r752_r490", "analysis/r490_decipherment_scorecard.py"), r750)
    near = one_sign_other(set().union(*on.values()))
    dealt = [len(near_words(x, near, r750)) for x in r750.words_dealt_anew(on, random.Random(SEED), DEALS)]
    found = near_words(on, near, r750)
    # by one count for all tablets: how many pairs of words of one length could have been near-equal there
    could = sum(len(a.split("-")) == len(b.split("-")) >= 3 for (t, u), n in r750.shared(on).items() if n >= 3
                for a in on[t] - on[u] for b in on[u] - on[t])
    return {"round": "r752", "post_hoc": True, "words_of_linear_b": len(words),
            "near_words": {"found": found, "when_dealt_anew": round(sum(dealt) / DEALS, 3),
                           "pairs_that_could_be": could, "near_equal_in_a_thousand": round(1000 * sum(
                               map(len, near.values())) / 2 / same_length(on), 2)},
            "counterparts_in_linear_b": counterparts(linear_a, r750.linear_b("lexicon")),
            "linear_a": {"words_of_plain_syllables": len(plain), "by_length": {str(n): k for n, k in lengths.items()},
                         "pairs": len(pairs_of(plain, r687))},
            "r691s_control": control(result["consonant"]["the whole list"]), "result": result}


def results_lines(d: dict) -> list:
    a = d["linear_a"]
    out = ["R752 -- THE SIGNS WITHOUT A SOUND (post hoc)", "", "1. THE SIGNS A SIGN CHANGES WITH, ON LINEAR B",
           f"{d['words_of_linear_b']} words of Linear B; Linear A has {a['words_of_plain_syllables']} words of plain "
           f"syllables ({', '.join(f'{k} of {n} signs' for n, k in a['by_length'].items())}) with {a['pairs']} pairs",
           ""]
    for what, rows in d["result"].items():
        out.append(f"the {what}")
        for name, r in rows.items():
            out.append(f"   {name} ({r['draws']} draw{'s' * (r['draws'] > 1)}): {r['pairs']:.0f} pairs, tilt "
                       f"{r['tilt']}; right {r['right']} of {r['signs']} signs (by guessing {r['by_guessing']}); told "
                       f"{r['told']}, of these right {r['told_and_right']}; at 0.6 told {r['told_at_0.6']}, right "
                       f"{r['told_at_0.6_and_right']}")
        out.append("")
    for line, c in d["r691s_control"].items():
        out.append(f"R691's rule for the consonants on the whole list, told at {line}: {c['right']:.0%} right (80% "
                   f"asked), {c['untold']:.0%} untold (at most 50%): {'passes' if c['passes'] else 'fails'}")
    out.append("")
    x = d["near_words"]
    out += ["2. NEAR-EQUAL WORDS ON TABLETS THAT SHARE THREE WORDS OR MORE",
            f"   found: {json.dumps(x['found'], ensure_ascii=False)}",
            f"   {x['pairs_that_could_be']} pairs of words of one length stand there; of all such pairs of the corpus "
            f"{x['near_equal_in_a_thousand']} in a thousand are near-equal: "
            f"{x['pairs_that_could_be'] * x['near_equal_in_a_thousand'] / 1000:.2f} expected",
            f"   with the words dealt anew among the tablets, which then share fewer words: {x['when_dealt_anew']}", "",
            "3. WORDS WITH ONE SIGN OF UNKNOWN SOUND, AND WORDS OF LINEAR B THAT AGREE IN ALL THE OTHERS"]
    for n, one in d["counterparts_in_linear_b"].items():
        out.append(f"   {n} signs: {one['words']} words, {len(one['meet'])} meet something")
        out += [f"      {w}: {', '.join(t.lower() for t in there)}" for w, there in one["meet"].items()]
    return out + ["", *company_lines(d["by_company"])]


def main(local: bool = False) -> dict:
    d = json.loads(OUT_JSON.read_text(encoding="utf-8"))                       # the other part stays as it was left
    if local:
        r775 = _load("r775_for_r752", "analysis/r775_sounds_inside.py")
        d["by_company"] = by_company(r775.lists(1) | r775.lists(2), r775)
    else:
        d = {**build(), "by_company": d["by_company"]}
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)
    return d


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main("--local" in sys.argv[1:])
