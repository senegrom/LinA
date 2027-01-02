"""
R788 (registered: docs/R788_BY_SIGN_OR_BY_SEAL_REGISTRATION.md): WERE THE SEALED LUMPS OF HAGHIA TRIADA PUT AWAY BY
SIGN OR BY SEAL?
=======================================================================================================================

Half of all pieces of Linear A are small lumps of clay from Haghia Triada with the impression of one seal and, mostly,
one sign: KA, KU, RO, SI, *301 and some others. What the signs mean is not known. The lumps came out of the ground in
two lots: some 475 from room 13 in 1902, over 430 from portico 11 in 1903. How many lumps of each SEAL lay in room 13 is
in print (B. Montecchi 2019, 348-351, table 10), and how many of each SIGN (F. Halbherr 1903, cols 46 to 55). If only
the seal mattered to where a lump lay, the signs of room 13 follow from its seals. Do they?

THE COUNT. Today's catalogue gives sign and seal of 821 lumps in 373 entries (an entry: neighbouring numbers with the
same seal, sign and hand, at most 15). Of 26 seals 378 lumps lay in room 13. How do the pieces there with KA, KU, RO or
SI divide among these signs? The seals foretell the shares: for each sign the sum over the seals of (the seal's lumps in
room 13) times (the share of the sign among all lumps of the seal). Halbherr's shares are held against them; the
distance is the sum of (share - foretold share)^2 / spread^2. KU and SI, turned by a quarter, can be taken for each
other: a yes has to stand with the two as ONE class (KA; RO; KU or SI), a no with the two apart as well, and with both
readings of the 15 lumps that may have either.

THE DEAL. Under each seal the entries are laid in a ring in any order, and a stretch of as many lumps as lay in room 13
goes there. So the entries stay whole but for the two that are cut, and every lump has the same chance. Halbherr has
more pieces than the 378; their seals are not known. Each dealt room is filled up to his number of pieces with these
signs: the seals are drawn by lot, like the recognised ones, but in each deal every seal is up to three times harder or
easier to recognise. p is the share of DEALS such deals with a distance as large as Halbherr's. Beside it, without a
label: those pieces given to the seals as suits his numbers best; single lumps dealt; each sign alone.

THE LABEL. BY_SIGN_TOO if p < 0.01, SEAL_ALONE if every p >= 0.1, else OPEN; for both readers of Halbherr, and for every
way to take numbers given as "about" and signs without a name. NOT_RUN if the article does not give what Montecchi says
it gives (faults()).
THE BAN. Before the registration was published nobody of us had opened the article. The table of its numbers
(reports/r788/halbherr_1903.tsv) is made after that, by two readers who did not design this count.

Usage: --registered            the one run: checks the hashes of the registration, counts, writes the report
       --selftest              cases with a known answer, on made-up tables (some seconds)
       --known-case [seconds]  made-up rooms of our own lumps, and Linear B (local: LINA_R772_DAMOS), part by part;
                               the next call goes on
       --table                 makes reports/r788/lumps_today.tsv anew from J. Younger's page (local: LINA_R736_INPUTS)
"""
from __future__ import annotations

import collections
import datetime
import glob
import hashlib
import importlib.util
import itertools
import json
import math
import os
import random
import re
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(os.environ.get("LINA_ROOT") or Path(__file__).resolve().parents[1])
FOLDER = Path(os.environ.get("LINA_R788_FOLDER") or ROOT / "reports" / "r788")
REGISTRATION = ROOT / "docs" / "R788_BY_SIGN_OR_BY_SEAL_REGISTRATION.md"
LUMPS, ROOM = FOLDER / "lumps_today.tsv", FOLDER / "room_13_by_seal.tsv"
ARTICLE, KNOWN_JSON = FOLDER / "halbherr_1903.tsv", FOLDER / "known_cases.json"
OUT_JSON = FOLDER / "by_sign_or_by_seal.json"
OUT_RESULTS = ROOT / "analysis" / "r788_by_sign_or_by_seal_results.txt"
BAN = ("R788: nothing was counted. Halbherr's numbers by sign are held against the seals by the one registered run "
       "alone (--registered), after docs/R788_BY_SIGN_OR_BY_SEAL_REGISTRATION.md has been published.")
FOUR = ("KA", "KU", "RO", "SI")
THREE = [("KA",), ("RO",), ("KU", "SI")]                                # the classes that a yes has to stand with
APART = [(s,) for s in FOUR]                                            # a no has to hold with these as well
DOUBT = ("KU", "SI")                                                    # what the 15 lumps Wa 1562 to 1576 may have
NINE, SEEN = (*FOUR, "*301", "ZE", "TE", "I", "TA"), "I-RA2"            # nine I-RA2 in room 13: known before
NAMES = (*NINE, "DA", "A", "O", "RA2", "other")                         # what a reader may call a sign
WAYS = (("KU or SI as one class", THREE, DOUBT[0]), *((f"KU and SI apart, Wa 1562-1576 as {x}", APART, x)
                                                      for x in DOUBT))
BY_SIGN_TOO, SEAL_ALONE, OPEN, NOT_RUN = "BY_SIGN_TOO", "SEAL_ALONE", "OPEN", "NOT_RUN"
YES, NO = 0.01, 0.1
SEED, DEALS, BLOCK = 788, 99_999, 10_000
PIECES, LEAST, MOST = 475, 425, 525                     # Halbherr's pieces by sign, added up (Montecchi 36, note 145)
MORE = 20                                               # so many pieces above today's: the signs do not match ours
HARD, HALF = 3.0, 0.5                                   # the pieces without a seal: see Count
ABOUT = (1.0, 0.9, 1.1)                                 # a number given as "about" is taken three ways


# ----------------------------------------------------------------------------------------------- the tables, the deal
def tsv(path: Path) -> list:
    """The rows of a table, by the names of its columns; lines with # are remarks"""
    rows = [x.split("\t") for x in path.read_text("utf-8").splitlines() if x.strip() and not x.startswith("#")]
    return [dict(zip(rows[0], [y.strip() for y in x] + [""] * len(rows[0]))) for x in rows[1:]]


def today(doubt: str = "KU", lumps: list | None = None, room: list | None = None) -> dict:
    """{seal: ([(sign, lumps) of its entries, its lumps without a sign as one more], its lumps in room 13)}"""
    table = collections.defaultdict(list)
    there = {x["seal"]: x for x in (tsv(ROOM) if room is None else room)}
    for x in tsv(LUMPS) if lumps is None else lumps:
        sign = doubt if x["sign"] == "KU/SI" else x["sign"]
        table[x["seal"]] += [(sign, int(k)) for k in x["entries"].split()]
    out = {}
    for seal, some in table.items():
        x = there.get(seal, {"room 13": 0, "all": 0})
        bare = int(x["all"]) - sum(k for _, k in some)
        out[seal] = (some + [("-", bare)] * (bare > 0), int(x["room 13"]))
    return out


def ring(entries: list, q, of: dict, k: int, draws: int, rng) -> np.ndarray:
    """q lumps of one seal (a number, or one for each deal) go to room 13: the entries lie in a ring in any order, a
    stretch of q lumps is taken. Lumps by class, a row for each deal"""
    size, what = np.array([m for _, m in entries]), np.array([of.get(s, k) for s, _ in entries])
    n, out, q = int(size.sum()), np.zeros((draws, k + 1)), np.broadcast_to(q, draws)[:, None]
    order = np.argsort(rng.random((draws, len(size))), 1)
    m = size[order]
    begin = np.cumsum(m, 1) - m
    a = rng.integers(n, size=(draws, 1))
    cut = lambda low, high: np.clip(np.minimum(begin + m, high) - np.maximum(begin, low), 0, None)
    np.add.at(out, (np.arange(draws)[:, None], what[order]), cut(a, a + q) + cut(0, a + q - n))
    return out[:, :k]


def middle(goes_on, low, high, steps: int = 60):
    """Halving: the place between low and high up to which goes_on() is true (numbers, or rows of them)"""
    for _ in range(steps):
        x = (low + high) / 2
        more = goes_on(x)
        low, high = np.where(more, x, low), np.where(more, high, x)
    return low


def project(u: np.ndarray, total: np.ndarray, left: np.ndarray) -> np.ndarray:
    """The nearest rows with 0 <= u <= left and the sum `total`, which is given row by row"""
    less = middle(lambda x: np.clip(u - x[:, None], 0, left).sum(1) > total, (u - left).min(1) - 1, u.max(1) + 1)
    return np.clip(u - less[:, None], 0, left)


def as_hard(rng, shape) -> np.ndarray:
    """How hard each seal was to recognise: a factor between 1 / HARD and HARD, by lot"""
    return np.exp(rng.uniform(-math.log(HARD), math.log(HARD), shape))


class Count:
    """What the seals foretell for the shares of some classes of signs in room 13, and the deals. pieces: so many
    pieces with these signs the article counts there; each dealt room is filled up with pieces whose seals are drawn by
    lot, like the recognised ones (HALF a lump more for every seal), but each seal up to HARD times harder or easier to
    recognise"""
    def __init__(self, table: dict, classes: list, rng, pieces: float, draws: int = DEALS, single: bool = False):
        self.classes, k, pairs = classes, len(classes), list(table.values())
        if single:
            pairs = [([(s, 1) for s, m in some for _ in range(m)], q) for some, q in pairs]
        of = {s: i for i, c in enumerate(classes) for s in c}
        lumps = np.array([sum(m for _, m in some) for some, _ in pairs], float)
        known = np.array([q for _, q in pairs], float)
        self.by = np.array([np.bincount([of.get(s, k) for s, _ in some], [m for _, m in some], k + 1)[:k]
                            for some, _ in pairs]).T                                             # classes by seals
        ours = self.by.sum(0)
        self.first, room = self.by / lumps @ known, lambda f: np.minimum(f * known, lumps)
        self.fill = float(middle(lambda f: room(f) @ (ours / lumps) < pieces, 1.0, 1000.0))
        self.room, x = room(self.fill), []                                                # lumps of each seal, all told
        for b in range(0, draws, BLOCK):
            odds = (known + HALF) * as_hard(rng, (min(BLOCK, draws - b), len(known)))
            more = rng.multinomial(round(float((self.room - known).sum())), odds / odds.sum(1, keepdims=True))
            there = np.minimum(known + more, lumps).astype(int)
            x.append(sum(ring(some, there[:, i], of, k, len(there), rng) for i, (some, _) in enumerate(pairs)))
        x = np.concatenate(x)
        x = x / np.maximum(x.sum(1, keepdims=True), 1)
        self.foretold, self.spread = x.mean(0), np.maximum(x.std(0), 1e-3)
        x = x - self.foretold
        self.off, self.sums = np.sort(np.abs(x), 0), np.sort(((x / self.spread) ** 2).sum(1))
        self.part, self.left = self.by / np.maximum(ours, 1), ours - ours / lumps * known

    def far(self, numbers) -> np.ndarray:
        """How far the shares are from what is foretold, by rows"""
        n = np.atleast_2d(np.asarray(numbers, float))
        return (((n / n.sum(1, keepdims=True) - self.foretold) / self.spread) ** 2).sum(1)

    def nearest(self, numbers, rounds: int = 200) -> tuple:
        """The same if the pieces over those of the recognised lumps are given to the seals, as many as each has left,
        in the way that brings the shares nearest: (pieces by seal, distance), by rows (steps down the slope, with a
        push, back into the bounds)"""
        n = np.atleast_2d(np.asarray(numbers, float))
        total = np.clip(n.sum(1) - self.first.sum(), 0, self.left.sum())
        full = self.first.sum() + total
        d = (n * (full / n.sum(1))[:, None] - self.first) / self.spread
        w = self.part / self.spread[:, None]
        step = 1 / np.linalg.norm(w, 2) ** 2
        u = z = project(np.zeros((len(n), len(self.left))), total, self.left)
        t = 1.0
        for _ in range(rounds):
            new = project(z + step * ((d - z @ w.T) @ w), total, self.left)
            s = (1 + math.sqrt(1 + 4 * t * t)) / 2
            z, u, t = new + (t - 1) / s * (new - u), new, s
        return u, (((d - u @ w.T) / full[:, None]) ** 2).sum(1)

    def p(self, distance) -> np.ndarray:
        """The share of the deals, the real room among them, with a distance as large"""
        n = len(self.sums)
        return (1 + n - np.searchsorted(self.sums, np.asarray(distance) - 1e-9)) / (1 + n)

    def undone(self, numbers) -> int:
        """How many pieces, read as another sign of these classes, would take a p below the line for a yes over it"""
        n = np.asarray(numbers, float)
        for k in range(int(n.sum())):
            moved = np.array([(*x, -sum(x)) for x in itertools.product(range(-k, k + 1), repeat=len(n) - 1)])
            moved = n + moved[np.abs(moved).sum(1) == 2 * k]
            if (self.p(self.far(moved[(moved >= 0).all(1)])) >= YES).any():
                break
        return k

    def each(self, numbers) -> dict:
        """{class: the share of the deals in which this class alone is as far off}"""
        n, k = np.asarray(numbers, float), len(self.sums)
        off = np.abs(n / n.sum() - self.foretold)
        return {name(c): float(1 + k - np.searchsorted(self.off[:, i], off[i] - 1e-9)) / (1 + k)
                for i, c in enumerate(self.classes)}


def name(some) -> str:
    return " or ".join(s for s in NAMES if s in some)


# --------------------------------------------------------------------------------------------- Halbherr's ten columns
signs_of = lambda x: set(x["sign"].split("/"))


def readers(rows: list) -> dict:
    """{reader: that reader's rows}. A row is a heading of Halbherr's: reader, column, heading, shape (in words), sign
    (our name; two with / if the heading joins them, with - if a piece has both; - for pieces without a sign; ? if it
    cannot be named), pieces, how (figures, words, about, none)"""
    out = collections.defaultdict(list)
    for x in rows:
        reader, sign, pieces, how = (x.get(k, "") for k in ("reader", "sign", "pieces", "how"))
        named = sign in ("-", "?") or all(s in NAMES for s in re.split("[/-]", sign))
        if not reader or not named or how not in ("figures", "words", "about", "none") or (how == "none") != (
                pieces == ""):
            raise SystemExit(f"R788: the row {x} of Halbherr's table cannot be read; nothing was counted.")
        out[reader].append(x | {"pieces": int(pieces) if pieces else None})
    return dict(out)


def joined(rows: list, classes: list) -> list:
    """The classes, with signs that the article counts under one heading in one class"""
    out = [set(c) for c in classes]
    for some in (signs_of(x) for x in rows if "/" in x["sign"]):
        if hit := [c for c in out if c & some]:
            out = [c for c in out if c not in hit] + [some.union(*hit)]
    return [frozenset(c) for c in out]


def numbers(rows: list, classes: list) -> tuple:
    """(the classes that can be counted, Halbherr's numbers for them): the plain numbers first, then a row for every
    other way to take the numbers given as "about", class by class, and the pieces without a name, in each class in
    turn. A class is left out if one of its signs has no number, or if one of the four is missing in the article"""
    classes, there = joined(rows, classes), set().union(*map(signs_of, rows))
    sure, about, lost = (np.zeros(len(classes)) for _ in range(3))
    for x in rows:
        for i in (i for i, c in enumerate(classes) if c & signs_of(x)):
            (about if x["how"] == "about" else sure)[i] += x["pieces"] or 0
            lost[i] += x["pieces"] is None
    dark = sum(x["pieces"] or 0 for x in rows if x["sign"] == "?")
    out = [sure + about * np.array(way) for way in itertools.product(*[ABOUT if y else ABOUT[:1] for y in about])]
    out += [n + dark * (np.arange(len(classes)) == i) for n in out for i in range(len(classes))] if dark else []
    keep = [i for i, c in enumerate(classes) if not lost[i] and not (c & set(FOUR)) - there]
    return [classes[i] for i in keep], np.array(out)[:, keep]


def faults(rows: list, lumps: list | None = None) -> list:
    """What keeps the article from being counted, if anything"""
    some = [x for x in rows if x["pieces"] is not None]
    total, dark = sum(x["pieces"] for x in some), sum(x["pieces"] for x in some if x["sign"] == "?")
    missing = [s for s in FOUR if not any(s in signs_of(x) for x in some) or any(
        x["pieces"] is None and s in signs_of(x) for x in rows)]
    there = lambda c: sum(sum(map(int, x["entries"].split())) for x in (tsv(LUMPS) if lumps is None else lumps)
                          if c & signs_of(x))
    classes, n = numbers(rows, APART)
    many = [f"{name(c)} {k:.0f}" for c, k in zip(classes, n[0]) if k > there(c) + MORE]
    return [why for bad, why in (
        (not LEAST <= total <= MOST, f"the pieces by sign are {total}, not some {PIECES} (Montecchi 36, note 145)"),
        (dark > total / 10, f"{dark} pieces, more than a tenth, have signs that cannot be named"),
        (len(missing) > 1, f"no number for {', '.join(missing)}"),
        (len(missing) < 2 and len(numbers(rows, THREE)[0]) < 2, "fewer than two classes of signs are left to compare"),
        (many, f"more pieces than the whole site has today: {', '.join(many)}")) if bad]


def label(three, apart) -> str:
    """One label for all p, of both readers and of every doubtful reading. `three`, with KU or SI as one class, decide
    on a yes; for a no `apart`, with KU and SI apart, have to say the same"""
    return BY_SIGN_TOO if max(three) < YES else SEAL_ALONE if min(*three, *apart) >= NO else OPEN


def all_counts(article: list, lumps: list | None = None, room: list | None = None, draws: int = DEALS) -> dict:
    """All that the run finds"""
    by, out, three, apart = readers(article), {}, [], []
    if len(by) != 2:
        raise SystemExit(f"R788: two readers were promised, the table has {len(by)}; nothing was counted.")
    if why := {k: x for k, rows in by.items() if (x := faults(rows, lumps))}:
        return {"label": NOT_RUN, "why": why}
    for k, rows in by.items():
        for way, some, doubt in WAYS:
            table = today(doubt, lumps, room)
            classes, n = numbers(rows, some)
            c = Count(table, classes, np.random.default_rng(SEED), n[0].sum(), draws)
            p = c.p(c.far(n)).tolist()
            (three if some is THREE else apart).extend(p)
            one = {"p": p[0], "smallest p": min(p), "largest p": max(p), "pieces": float(n[0].sum()),
                   "without a seal": round(float(n[0].sum() - c.first.sum())), "classes": [
                       {"signs": name(x), "pieces": float(a), "of 100": float(100 * a / n[0].sum()),
                        "foretold": float(100 * b), "spread": float(100 * s)} for x, a, b, s in zip(
                            classes, n[0], c.foretold, c.spread)]}
            if some is THREE:
                one |= {"undone by": c.undone(n[0]), "beside it": beside(rows, table, c, n[:1], draws)}
            out.setdefault(f"reader {k}", {})[way] = one
    return {"label": label(three, apart), "p": [min(three), max(three)], "p, KU and SI apart": [min(apart), max(apart)],
            "readers": out}


def beside(rows: list, table: dict, c: Count, n: np.ndarray, draws: int) -> dict:
    """Without a label: the pieces without a seal given to the seals as suits Halbherr's numbers best; single lumps
    dealt; each of the four signs alone; and for every sign the pieces counted and foretold, but for signs without a
    number of their own"""
    rng = np.random.default_rng(SEED + 1)
    one, (classes, m) = Count(table, c.classes, rng, n.sum(), draws, True), numbers(rows, APART)
    each = Count(table, classes, rng, m[0].sum(), draws).each(m[0])
    lumps = lambda some, sign: sum(k for s, k in some if s == sign) / sum(k for _, k in some)
    return {"the pieces without a seal as suits best": float(c.p(c.nearest(n)[1])[0]),
            "single lumps dealt": float(one.p(one.far(n))[0]), "each sign alone": each,
            "pieces counted and foretold": {s: [sum(x["pieces"] or 0 for x in rows if x["sign"] == s), round(float(sum(
                q * lumps(some, s) for (some, _), q in zip(table.values(), c.room))), 1)] for s in (*NINE, SEEN) if all(
                    x["sign"] == s and x["pieces"] is not None for x in rows if s in signs_of(x))}}


# ------------------------------------------------------------------------------------ the known cases: made-up rooms
LIKE, ANY = "like the others", "any lumps"                # where a made-up room has its pieces without a seal from
CLOSE = (0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5)            # how often is every p as large as this?


def made_room(table: dict, pull: dict, lot, pieces: int = PIECES, where=LIKE) -> collections.Counter:
    """Room 13 made up: under each seal the entries of a sign with the pull z have the odds e^z to go there, the last
    one is cut; then, by the same pull, more lumps with a sign whose seal nobody can tell, until `pieces` with a sign
    are there: from the seals like the recognised ones (but each up to HARD times harder or easier to recognise), any
    lumps that are left, or first of all from the seals named. Lumps by sign"""
    got, left = collections.Counter(), []
    key = lambda seal, s: pull.get((seal, s), pull.get(s, 0)) - math.log(-math.log(lot.random()))
    for seal, (some, q) in table.items():
        quota = q
        for _, s, m in sorted(((key(seal, s), s, m) for s, m in some), reverse=True):
            k = min(quota, m)
            got[s] += k
            quota -= k
            left += [(s, seal)] * (m - k if s != "-" else 0)
    there = collections.Counter(seal for _, seal in left)
    hard = math.log(HARD)
    first = {seal: math.log((table[seal][1] + HALF) / k) + lot.uniform(-hard, hard) if where == LIKE else
             0.0 if where == ANY or seal in where else -50.0 for seal, k in there.items()}
    keys = sorted(((first[seal] + key(seal, s), s) for s, seal in left), reverse=True)
    got.update(s for _, s in keys[:max(0, pieces - sum(k for s, k in got.items() if s != "-"))])
    return got


def against(lot, signs, up: int, pull: float) -> dict:
    """`up` of these signs, drawn by lot, are favoured, the others held back"""
    return {s: pull if i < up else -pull for i, s in enumerate(lot.sample(signs, len(signs)))}


def in_batches(table: dict, k: int) -> dict:
    """k entries of one seal and one sign are one batch"""
    out = {}
    for seal, (some, q) in table.items():
        cell = collections.defaultdict(list)
        for s, m in some:
            cell[s].append(m)
        out[seal] = ([(s, sum(c[i:i + k])) for s, c in cell.items() for i in range(0, len(c), k)], q)
    return out


def misread(got: collections.Counter, lot, share: float) -> collections.Counter:
    """A share of the lumps is counted under another of the nine signs"""
    out = collections.Counter()
    for s, k in got.items():
        for _ in range(k):
            other = s != "-" and lot.random() < share
            out[lot.choice([x for x in NINE if x != s]) if other else s] += 1
    return out


def taken_for(got: collections.Counter, a: str, b: str, k: int) -> collections.Counter:
    """k lumps with the sign a are counted under b"""
    k = min(k, got[a])
    return got + collections.Counter({b: k}) - collections.Counter({a: k})


def made_kinds() -> dict:
    """{kind: (the lumps as they really are, the pulls of one room, how it is misread, its pieces with a sign, where
    those without a seal come from)}"""
    table, right = today(), lambda room, lot: room
    flat, two = lambda lot: {}, lambda z: lambda lot: against(lot, FOUR, 2, z)
    one = lambda z: lambda lot: {lot.choice(FOUR): z * lot.choice((1, -1))}
    own = lambda z: lambda lot: {(seal, s): x for seal in table for s, x in against(lot, FOUR, 2, z).items()}
    tenth = lambda room, lot: misread(room, lot, 0.1)
    swap = lambda a, b: lambda room, lot: taken_for(room, a, b, 20)
    return {
        "the seal alone": (table, flat, right, PIECES, LIKE),
        "the seal alone, the rest any lumps": (table, flat, right, PIECES, ANY),
        "the seal alone, the rest first from AT 95, 19, 116": (table, flat, right, PIECES, ("95", "19", "116")),
        "the seal alone, the rest first from AT 19, 116, 27": (table, flat, right, PIECES, ("19", "116", "27")),
        "the seal alone, the rest first from AT 13, 9, 45": (table, flat, right, PIECES, ("13", "9", "45")),
        "the seal alone, a tenth misread": (table, flat, tenth, PIECES, LIKE),
        "the seal alone, 20 SI taken for KU": (table, flat, swap("SI", "KU"), PIECES, LIKE),
        "the seal alone, 20 SI taken for RO": (table, flat, swap("SI", "RO"), PIECES, LIKE),
        "the seal alone, 20 KA taken for RO": (table, flat, swap("KA", "RO"), PIECES, LIKE),
        "the seal alone, batches of three entries": (in_batches(table, 3), flat, right, PIECES, LIKE),
        "the seal alone, one seal and sign one batch": (in_batches(table, 999), flat, right, PIECES, LIKE),
        **{f"two against two, pull {z}": (table, two(z), right, PIECES, LIKE) for z in (0.5, 0.75, 1.0, 1.25)},
        "two against two, pull 1.0, the rest any lumps": (table, two(1.0), right, PIECES, ANY),
        "two against two, pull 1.0, a tenth misread": (table, two(1.0), tenth, PIECES, LIKE),
        "two against two, pull 1.0, each seal its own": (table, own(1.0), right, PIECES, LIKE),
        "one of the four alone, pull 1.5": (table, one(1.5), right, PIECES, LIKE),
        "one of the four alone, pull 3": (table, one(3.0), right, PIECES, LIKE),
        "430 pieces, the seal alone": (table, flat, right, 430, LIKE),
        "430 pieces, two against two, pull 1.0": (table, two(1.0), right, 430, LIKE)}


def one_kind(kind: str, rooms: int = 400, draws: int = 10_000) -> dict:
    """Of 100 made-up rooms: how many get which label (BY_SIGN_TOO, OPEN, SEAL_ALONE); how many get a yes with the
    pieces without a seal given as suits best; in how many every p is as large as the steps of CLOSE; and the share of
    the four signs' lumps that lay in room 13. The deals are made for 15 pieces more or less at a time"""
    table, pull, wrong, pieces, where = made_kinds()[kind]
    lot, share, got = random.Random(f"r788, {kind}"), collections.defaultdict(list), []
    there = collections.Counter()
    for some, q in table.values():
        for s, m in some:
            there[s] += m * (q > 0)
    for _ in range(rooms):
        z = pull(lot)
        room, bare = wrong(made_room(table, z, lot, pieces, where), lot), made_room(table, z, lot, 0)
        got.append([room[s] for s in FOUR])
        for s in FOUR:
            share["favoured" if z.get(s, 0) > 0 else "held back" if z.get(s, 0) < 0 else "the rest"].append(
                bare[s] / there[s])
    got = np.array(got, float)
    full, ps, best = 15 * np.rint(got.sum(1) / 15), [], np.zeros(rooms)
    for _, classes, doubt in WAYS:
        n, p = got @ np.array([[s in c for c in classes] for s in FOUR], float), np.zeros(rooms)
        for pieces_ in np.unique(full):
            now = full == pieces_
            c = Count(today(doubt), [frozenset(x) for x in classes], np.random.default_rng(SEED), pieces_, draws)
            p[now] = c.p(c.far(n[now]))
            if classes is THREE:
                best[now] = c.p(c.nearest(n[now])[1])
        ps.append(p)
    three, *apart = ps
    all_of = collections.Counter(label([a], b) for a, b in zip(three, zip(*apart)))
    of_100 = lambda some: round(100 * float(np.mean(some)), 1)
    return {"of 100 lumps in room 13": {k: of_100(v) for k, v in sorted(share.items())},
            "labels": [round(100 * all_of[x] / rooms, 1) for x in (BY_SIGN_TOO, OPEN, SEAL_ALONE)],
            "yes as suits best": of_100((three < YES) & (best < YES)),
            "every p as large as": {str(x): of_100(np.min(ps, 0) >= x) for x in CLOSE}}


# ------------------------------------------------------------------ Linear B: a hand for a seal, a series for a sign
PLACES = (("PY", "Room 7", "Room 8"), ("PY", "Room 23", "Room 8"), ("KN", "F10", "F14"), ("KN", "F14", "F18"),
          ("PY", "Chasm", "Room 8"), ("PY", "Chasm", "Room 7"), ("PY", "Room 2", "Room 8"),
          ("KN", "I2: NEP", "I3: NEP"))
HIDDEN, ENOUGH = 0.24, 20                   # the share that loses its hand (113 of 475 pieces); tablets in a place


def tablets(site: str) -> list:
    """[(hand, series, number, place)] of the tablets with a certain hand and place (DAMOS, local)"""
    out, folder = {}, os.environ.get("LINA_R772_DAMOS")
    if not folder:
        raise SystemExit("R788: the known cases need LINA_R772_DAMOS, the local folder with DAMOS's tablets")
    for path in sorted(glob.glob(f"{folder}/{site}_*.json")):
        for h in json.loads(Path(path).read_text("utf-8"))["hits"]:
            if m := re.match(r"\S+ ([A-Z][a-z]?)\D*(\d+)", h["itemheading"]):
                area = h["findarea"] or "-"
                rooms = set(re.findall(r"Room (\d+)", area))
                place = area.split(",", 1)[1].strip() if "," in area else "-"
                if site == "PY":
                    place = "Chasm" if area.startswith("PY, Chasm") else (
                        f"Room {rooms.pop()}" if len(rooms) == 1 else "-")
                out.setdefault(h["itemid"], (re.sub(r"\?+$", "", h["writers"] or "-"), m[1], int(m[2]), place))
    return [x for x in out.values() if x[0] not in ("-", "", "124", "Ci", "Cii", "Ciii", "Civ") and x[3] != "-"]


def linear_b(all_of: list, a: str, b: str, lot, sizes: list) -> dict:
    """{hand: [(series, the places of the tablets of an entry)]} for the hands that wrote in both places: neighbouring
    numbers of one hand and one series, in pieces as long as the entries of our catalogue"""
    some, both = [x for x in all_of if x[3] in (a, b)], collections.defaultdict(set)
    for hand, _, _, place in some:
        both[hand].add(place)
    cell, out = collections.defaultdict(list), collections.defaultdict(list)
    for hand, series, number, place in some:
        if len(both[hand]) == 2:
            cell[hand, series].append((number, place))
    for (hand, series), v in sorted(cell.items()):
        v = [place for _, place in sorted(v)]
        while v:
            k = lot.choice(sizes)
            out[hand].append((series, v[:k]))
            v = v[k:]
    return dict(out)


def classes_as_ours(ent: dict) -> tuple:
    """The four commonest series, as KU, KA, RO, SI are ours: the first and the fourth as one class, and all apart"""
    n = collections.Counter(s for some in ent.values() for s, v in some for _ in v)
    a, b, c, d = sorted(n, key=lambda s: (-n[s], s))[:4]
    return [frozenset(x) for x in ((b,), (c,), (a, d))], [frozenset({x}) for x in (a, b, c, d)]


def truth(ent: dict, a: str, rng, draws: int = 1_000) -> float:
    """p if all is known: series by hand by place, the entries of each hand dealt"""
    classes = classes_as_ours(ent)[1]
    of, k = {s: i for i, c in enumerate(classes) for s in c}, len(classes)
    sums, seen = np.zeros(draws), 0.0
    for some in ent.values():
        x = ring([(s, len(v)) for s, v in some], sum(y == a for _, v in some for y in v), of, k, draws, rng)
        mean, spread = x.mean(0), np.maximum(x.std(0), 0.5)
        got = np.bincount([of.get(s, k) for s, v in some], [sum(y == a for y in v) for _, v in some], k + 1)[:k]
        sums += (((x - mean) / spread) ** 2).sum(1)
        seen += (((got - mean) / spread) ** 2).sum()
    return float((1 + (sums >= seen - 1e-9).sum()) / (1 + draws))


def totals(ent: dict, a: str, lot, rng, dealt: bool = False, draws: int = 2_000) -> str:
    """The label of the count itself: only the totals by series and by hand of place a are known, and of a quarter of
    the tablets there (HIDDEN) not even the hand. dealt: the hand alone decides the place"""
    there = []
    for hand, some in ent.items():
        flat = [(s, x) for s, v in (lot.sample(some, len(some)) if dealt else some) for x in v]
        if dealt:
            k, q = lot.randrange(len(flat)), sum(x == a for _, x in flat)
            there += [(hand, flat[(k + i) % len(flat)][0]) for i in range(q)]
        else:
            there += [(hand, s) for s, x in flat if x == a]
    dark = set(lot.sample(range(len(there)), round(HIDDEN * len(there))))
    known, got, ps = collections.Counter(h for i, (h, _) in enumerate(there) if i not in dark), collections.Counter(
        s for _, s in there), []
    for classes in classes_as_ours(ent):
        n = [sum(got[s] for s in x) for x in classes]
        c = Count({h: ([(s, len(v)) for s, v in some], known[h]) for h, some in ent.items()}, classes, rng, sum(n),
                  draws)
        ps.append(c.p(c.far(n))[0])
    return label(ps[:1], ps[1:])


def one_pair(site: str, a: str, b: str, times: int = 40, more: int = 100) -> dict:
    """One pair of places: p if all is known (the middle of `times` cuts into entries); then for each place with ENOUGH
    tablets: of 100 trials how many say yes, and how many no, and the same (`more` trials) if the hand alone decides"""
    lot, rng = random.Random(f"r788, {site}, {a}, {b}"), np.random.default_rng(SEED)
    sizes, all_of = [m for some, _ in today().values() for s, m in some if s != "-"], tablets(site)
    ent = linear_b(all_of, a, b, lot, sizes)
    four = set().union(*classes_as_ours(ent)[1])
    there = collections.Counter(x for some in ent.values() for s, v in some if s in four for x in v)
    got, all_known = collections.defaultdict(list), []
    for i in range(more):
        ent = linear_b(all_of, a, b, lot, sizes)
        if i < times:
            all_known.append(truth(ent, a, rng))
        for place in (x for x in (a, b) if there[x] >= ENOUGH):
            got[f"{place}, the hand alone"].append(totals(ent, place, lot, rng, True))
            if i < times:
                got[place].append(totals(ent, place, lot, rng))
    return {"hands": len(ent), "tablets of the four series": dict(there), "p if all is known": round(float(np.median(
        all_known)), 4), **{k: [round(100 * v.count(x) / len(v), 1) for x in (BY_SIGN_TOO, SEAL_ALONE)]
                            for k, v in sorted(got.items())}}


def known_case(seconds: float = 1e9) -> None:
    """Goes on with the known cases, part by part"""
    begin = time.time()
    done = json.loads(KNOWN_JSON.read_text("utf-8")) if KNOWN_JSON.is_file() else {"made up": {}, "Linear B": {}}
    parts = [("made up", k, one_kind, (k,)) for k in made_kinds()] + [
        ("Linear B", f"{x[0]} {x[1]} / {x[2]}", one_pair, x) for x in PLACES]
    for group, k, count, what in parts:
        if k not in done[group] and time.time() - begin < seconds:
            done[group][k] = count(*what)
            KNOWN_JSON.write_bytes(as_json(done).encode("utf-8"))
            print(f"{time.time() - begin:4.0f} s  {group}, {k}: {done[group][k]}", flush=True)
    print(f"R788, the known cases: {sum(k not in done[g] for g, k, *_ in parts)} are left", flush=True)


# ----------------------------------------------------------------------------------------------- what will be written
QUESTION = ("Of 100 lumps with KA, KU, RO or SI in room 13 of Haghia Triada some {foretold} are expected if only the "
            "seal mattered; F. Halbherr (1903) counted {counted} ({pieces} pieces, some {without} without a "
            "usable seal).")
STRONG = ("Strong sorting ({up} of 100 lumps of two signs there, {down} of the other two) comes so close in {miss} of "
          "100 trials")
RECORD = {
    BY_SIGN_TOO: "So they lay apart by sign as well (p = {p}, KU and SI taken as one; {undone} pieces read otherwise "
                 "would undo it): the sign stands for something by which they were sorted, or that changed with time.",
    SEAL_ALONE: "The seals explain this (p = {p} or more). " + STRONG + "; weaker sorting, or of one sign alone, is "
                "not excluded.",
    OPEN: "That decides nothing (p = {p}). " + STRONG + ".",
    NOT_RUN: "Whether the sealed lumps of Haghia Triada were put away by sign or by seal could not be counted: {why}."}
# OPEN, if all p are below 0.01 with the two apart; and if only some p are
KU_OR_SI = ("With KU and SI as one class that decides nothing (p = {p}); apart they would say yes, but the two can be "
            "mistaken for each other.")
DOUBTFUL = "That decides nothing: it hangs on doubtful readings (p = {p})."
PAPER = {
    BY_SIGN_TOO: "At Haghia Triada lumps with KA, KU, RO, SI lay apart by sign as well as by seal (p = {p}; R788): "
                 "they were sorted by sign, or the signs changed with time.",
    SEAL_ALONE: "In both find places of Haghia Triada's sealed lumps the signs KA, KU, RO, SI are what the seals let "
                "expect (p = {p} or more; R788); weak sorting, or of one sign, is not excluded.",
    OPEN: "Whether the sealed lumps of Haghia Triada were put away by sign as well as by seal stays open (p = {p}; "
          "R788).",
    NOT_RUN: "(no sentence)"}
SORTED = "two against two, pull 0.75"                                               # what the sentences call strong


def length(text: str) -> int:
    """Words; what has no letter and no figure is none"""
    return sum(bool(re.search(r"\w", x)) for x in text.split())


def chance(p: float) -> str:
    return "0.0001 or less" if p <= 0.0001 else f"{p:.4f}" if p < 0.0095 else f"{p:.3f}" if p < 0.095 else f"{p:.2f}"


def so_close(p: float, known: dict) -> str:
    """Of 100 made-up rooms with strong sorting: how many come as close to what is foretold (the next step below p)"""
    steps = {float(k): v for k, v in known["made up"][SORTED]["every p as large as"].items()}
    share = steps[max(x for x in steps if x <= p)]
    return f"{share:.0f}" if share >= 1 else "at most 1"


def texts(d: dict, known: dict) -> dict:
    """The two sentences for the label. Of several p a yes takes the largest, a no the smallest, OPEN both"""
    if d["label"] == NOT_RUN:
        why = "; ".join(sorted({y for x in d["why"].values() for y in x}))
        return {"for_the_record": RECORD[NOT_RUN].format(why=why), "in_the_paper": PAPER[NOT_RUN]}
    one = next(iter(d["readers"].values()))[WAYS[1][0]]
    three, apart, share = d["p"], d["p, KU and SI apart"], known["made up"][SORTED]["of 100 lumps in room 13"]
    low, high = min(three + apart), max(three + apart)
    said, low, high = {BY_SIGN_TOO: (RECORD[BY_SIGN_TOO], three[1], three[1]), SEAL_ALONE: (
        RECORD[SEAL_ALONE], low, low), OPEN: (RECORD[OPEN], low, high) if low >= YES else (
        KU_OR_SI, *three) if apart[1] < YES else (DOUBTFUL, low, high)}[d["label"]]
    fill = {"foretold": ", ".join(f"{x['foretold']:.0f} {x['signs']}" for x in one["classes"]),
            "counted": ", ".join(f"{x['of 100']:.0f}" for x in one["classes"]), "pieces": f"{one['pieces']:.0f}",
            "without": max(0, one["without a seal"]), "p": " to ".join(dict.fromkeys((chance(low), chance(high)))),
            "up": f"{share['favoured']:.0f}", "down": f"{share['held back']:.0f}",
            "miss": so_close(low, known) if "{miss}" in said else "",
            "undone": min(x[WAYS[0][0]]["undone by"] for x in d["readers"].values())}
    return {"for_the_record": f"{QUESTION} {said}".format(**fill), "in_the_paper": PAPER[d["label"]].format(**fill)}


def results_lines(d: dict, known: dict) -> list:
    """The report in words"""
    out = ["R788 -- WERE THE SEALED LUMPS OF HAGHIA TRIADA PUT AWAY BY SIGN OR BY SEAL? (registered)", "",
           f"Counted from {d['begin']} to {d['end']} UTC", ""]
    if d["label"] == NOT_RUN:
        out += [f"{NOT_RUN}: nothing was counted", *(f"   reader {k}: {'; '.join(x)}" for k, x in d["why"].items())]
        return out + ["", "FOR THE RECORD", d["for_the_record"], "", "IN THE PAPER", d["in_the_paper"]]
    span = lambda p: f"p {chance(p[0])} to {chance(p[1])}"
    out += [f"THE LABEL: {d['label']}; with KU or SI as one class {span(d['p'])}, with KU and SI apart "
            f"{span(d['p, KU and SI apart'])} (both readers, all doubtful numbers)"]
    for k, some in d["readers"].items():
        for way, x in some.items():
            out += ["", f"{k}, {way}: p {chance(x['p'])}, with every doubtful number "
                    f"{span((x['smallest p'], x['largest p']))[2:]}; {x['pieces']:.0f} pieces, over what the "
                    f"recognised lumps give: {x['without a seal']}",
                    "   signs        pieces   of 100  foretold  spread"]
            out += [f"   {y['signs']:10}{y['pieces']:9.0f}{y['of 100']:9.1f}{y['foretold']:10.1f}{y['spread']:8.1f}"
                    for y in x["classes"]]
            if more := x.get("beside it"):
                out += [f"   pieces read otherwise that would undo a yes: {x['undone by']}", "   beside it, without a "
                        "label:", *(f"      {w}: p {chance(y)}" for w, y in more.items() if isinstance(y, float)),
                        "      each sign alone: " + ", ".join(f"{s} {chance(y)}" for s, y in more[
                            "each sign alone"].items()),
                        "      pieces counted and foretold: " + ", ".join(f"{s} {a} and {b:.0f}" for s, (a, b) in more[
                            "pieces counted and foretold"].items())]
    which = (BY_SIGN_TOO, OPEN, SEAL_ALONE).index(d["label"])
    out += ["", f"HOW OFTEN {d['label']} COMES IN MADE-UP ROOMS OF OUR OWN LUMPS, of 100"]
    out += [f"   {k:56}{x['labels'][which]:6.1f}" for k, x in known["made up"].items()]
    return out + ["", "FOR THE RECORD", d["for_the_record"], "", "IN THE PAPER", d["in_the_paper"]]


as_json = lambda d: json.dumps(d, ensure_ascii=False, indent=1) + "\n"
sha = lambda path: hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
utc = lambda: datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def make_table() -> None:
    """lumps_today.tsv from J. Younger's page (local) and the current corpus, by the reader of R749"""
    spec = importlib.util.spec_from_file_location("r788_r749", ROOT / "analysis" / "r749_seals_of_the_nodules.py")
    r749 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r749)
    raw = (Path(os.environ["LINA_R736_INPUTS"]) / r749.PAGE).read_bytes()
    if hashlib.sha256(raw).hexdigest() != r749.PAGE_SHA256:
        raise SystemExit("R788: Younger's page is not the pinned capture")
    rows, _ = r749.join(r749.read_page(raw), json.loads(r749.CURRENT.read_text("utf-8")))
    cell, lumps = collections.defaultdict(collections.Counter), collections.Counter()
    for n, entry, text, seal in rows:
        cell[int(seal), "KU/SI" if 1562 <= n <= 1576 else text.replace("\u2082", "2")][entry] += 1
        lumps[int(seal)] += 1
    out = ["# The sealed lumps of Haghia Triada with a sign: how many under each seal with each sign, entry by entry "
           "(counts alone).",
           "# seal: D. Levi's number (AT); entries: the lumps of each entry of J. Younger's page (one seal, one text, "
           "neighbouring numbers), by the reader of R749.",
           "# KU/SI: the 15 lumps HT Wa 1562 to 1576, KU in the edition, SI possible (Montecchi 2019, 279); they cut "
           "one entry of AT 19 in two.",
           "seal\tsign\tlumps\tentries"]
    for (seal, sign), c in sorted(cell.items(), key=lambda x: (-lumps[x[0][0]], x[0][0], -x[1].total(), x[0][1])):
        out.append(f"{seal}\t{sign}\t{c.total()}\t{' '.join(map(str, sorted(c.values(), reverse=True)))}")
    LUMPS.write_bytes(("\n".join(out) + "\n").encode("utf-8"))
    print(f"{LUMPS.name}: {lumps.total()} lumps under {len(lumps)} seals, {sum(map(len, cell.values()))} entries")


def selftest(say=print) -> bool:
    """Cases with a known answer, on made-up tables"""
    passed = []

    def check(what: str, got, want) -> None:
        passed.append(got == want)
        say(f"as it should be: {what}: {got}" if got == want else f"WRONG: {what}: {got}, not {want}")

    rng = np.random.default_rng(SEED)
    x = ring([("KA", 3), ("KU", 1)], 2, {"KA": 0, "KU": 1}, 2, 40_000, rng)
    check("two of four lumps, three of them KA in one entry: every lump has the same chance",
          (x.mean(0).round(1).tolist(), sorted({*x.sum(1).tolist()})), ([1.5, 0.5], [2.0]))
    lumps = [{"seal": seal, "sign": sign, "entries": " ".join(["2"] * k)} for seal, some in {
        "1": {"KA": 20, "KU": 20, "RO": 10, "SI": 10}, "2": {"KA": 10, "KU": 10, "RO": 10, "SI": 10, "*301": 5}
        }.items() for sign, k in some.items()]
    room = [{"seal": "1", "room 13": "60", "all": "120"}, {"seal": "2", "room 13": "45", "all": "90"}]
    table = today("KU", lumps, room)
    c = Count(table, joined([], APART), rng, 140, 20_000)
    check("105 lumps, 100 of them with the four signs; filled up to 140 in the same measure",
          (round(c.fill, 3), c.room.round(3).tolist(), round(float(c.first.sum()), 3), (
              100 * c.foretold).round().tolist()), (1.4, [84.0, 63.0], 100.0, [30.0, 30.0, 20.0, 20.0]))
    for what, n, want in (("the seals' own shares", [45, 45, 30, 30], SEAL_ALONE),
                          ("KA taken together, KU away", [70, 20, 30, 30], BY_SIGN_TOO)):
        p = c.p(c.far(n)).tolist()
        check(what, label(p, p), want)
    many = [70, 20, 30, 30]
    u, distance = c.nearest([many, [45, 45, 30, 30]])
    check("the 50 pieces without a seal given as suits best: all of them, and no farther than before",
          (u.sum(1).round(3).tolist(), bool(distance[0] < c.far(many)[0]), bool(distance[1] < 1e-6)),
          ([50.0, 50.0], True, True))
    row = lambda sign, pieces, how="figures": {"reader": "1", "sign": sign, "pieces": pieces, "how": how}
    some = [row("KA", 90), row("KU/SI", 150), row("RO", 50, "about"), row("*301", 100), row(SEEN, 9), row("-", 70),
            row("?", 6)]
    classes, n = numbers(some, APART)
    check("a heading for two signs, a number given as 'about', a sign without a name",
          ([name(c) for c in classes], len(n), n[0].tolist()), (["KA", "RO", "KU or SI"], 12, [90.0, 50.0, 150.0]))
    some_of = lambda *rows: [name(c) for c in numbers(list(rows), THREE)[0]]
    few = row("SI/I", 60), row("KA", 9), row("RO", None, "none")
    check("SI and I under one heading are one class; a class is left out if a sign has no number, or if KU is missing",
          (some_of(*few, row("KU", 5)), some_of(*few)), (["KA", "KU or SI or I"], ["KA"]))
    site = [{"sign": s, "entries": "150"} for s in NINE]
    check("faults of this article, and of one with two signs alone", (faults(some, site), len(faults(
        [row("KA", 190), row("KU", 20)], site))), ([], 3))
    return all(passed)


PINNED = ("analysis/r788_by_sign_or_by_seal.py", "tests/test_r788_by_sign_or_by_seal.py",
          "reports/r788/how_to_read.md", "reports/r788/lumps_today.tsv", "reports/r788/room_13_by_seal.tsv",
          "reports/r788/known_cases.json")


def registered() -> None:
    """The one run"""
    if any(os.environ.get(x) for x in ("LINA_ROOT", "LINA_R788_FOLDER")):
        raise SystemExit("R788: LINA_ROOT and LINA_R788_FOLDER are for trials elsewhere; nothing was counted.")
    if OUT_JSON.exists():
        raise SystemExit(f"R788: the one run has been made (reports/r788/{OUT_JSON.name}); nothing was counted.")
    text = REGISTRATION.read_text("utf-8") if REGISTRATION.is_file() else ""
    want = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", text, re.M))
    if other := [f for f in PINNED if not (ROOT / f).is_file() or sha(ROOT / f) != want.get(f)]:
        raise SystemExit(f"R788: not the registered files: {', '.join(other)}; nothing was counted.")
    if not ARTICLE.is_file():
        raise SystemExit(f"R788: reports/r788/{ARTICLE.name}, the table of the two readers, is not there; nothing was "
                         "counted.")
    if not selftest(say=lambda line: None):
        raise SystemExit("R788: the self-test failed; nothing was counted.")
    begin, known = utc(), json.loads(KNOWN_JSON.read_text("utf-8"))
    print(f"R788, the registered run: begin {begin} UTC", flush=True)
    d = {"round": "r788", "registered": True, "halbherr_sha256": sha(ARTICLE), "begin": begin,
         **all_counts(tsv(ARTICLE)), "end": utc()}
    d |= texts(d, known)
    OUT_JSON.write_bytes(as_json(d).encode("utf-8"))
    OUT_RESULTS.write_bytes(("\n".join(results_lines(d, known)) + "\n").encode("utf-8"))
    print(OUT_RESULTS.read_text("utf-8"))


def main(argv: list) -> None:
    if argv == ["--selftest"]:
        raise SystemExit(0 if selftest() else "R788: the self-test failed")
    if argv == ["--table"]:
        return make_table()
    if argv[:1] == ["--known-case"] and len(argv) < 3 and all(x.isdigit() for x in argv[1:]):
        return known_case(*map(float, argv[1:]))
    if argv != ["--registered"]:
        raise SystemExit(BAN)
    registered()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
