"""
R787 (registered: docs/R787_ENTRY_AND_LINE_REGISTRATION.md): DID THE SCRIBES OF HAGHIA TRIADA KEEP AN ENTRY WHOLE?
=======================================================================================================================

We write lists with one item to a line. Did the scribes of Linear A take care that an entry (a word, a sign for the
goods, an amount) stayed whole on its line, or did the text run on to the edge of the clay?

PIECES AND ENTRIES. A piece is a token of the corpus: a word, a sign for goods with what is joined to it, a single sign,
read or not. A whole number and its fractions are one piece, the amount. An entry is all that stands after an amount, up
to and with the next one. Dividers, ruled lines and breaks are no pieces. Two numbers in a row are one amount if the
second can go on from the first (thousands, hundreds, tens, units, fractions), else the second is a new entry.

THE LINE ENDS that count lie between the first and the last number of a side or cut one of them, not at a ruled line;
the sign before and the sign after can be read. At each of them one piece did not fit any more: it began the next line,
or was cut. F is the share of the line ends at which this was the FIRST piece of an entry. However much a scribe cuts, F
does not change by it. THE SECOND COUNT leaves out the line ends at an amount: it shows care for the whole entry, not
for the amount alone.

THE CARELESS SCRIBE writes the same pieces and looks no further than the next one: when it does not fit, a new line
begins with it, or it is cut. The edge falls by luck, so most often into the widest pieces, and these are mostly words,
the first of their entries. F0 is what comes of it, reckoned side by side, without a lot; a line holds as much as the
longest line of the side.

q: a scribe who looks ahead moves a whole entry that does not fit any more, but would fit on a line, to the next line in
a share q of the cases: q = 0 is careless, q = 1 keeps every entry whole that fits on a line. The q whose F is the real
one is the estimate: the lines end AS IF so many entries had been moved on purpose. Its range (95%) comes from drawing
the hands again, each with all its tablets (a tablet without a known hand on its own); p is for q = 0.

THE LABEL, for Haghia Triada alone. PARTED: so few first pieces or fewer are less likely than 0.01 for q = 0. Else
KEPT_WHOLE: p < 0.01; the whole range of q lies above 1/4; and the cuts do not speak against it: W, the share of line
ends that split no entry, is above F0, which is W of a careless scribe who never cuts, and at most 20 of 100 line ends
cut the first piece of an entry (a scribe with q = 1/4 who cuts whatever fits in part has 20). CARELESS: the whole range
of q lies below 1/4. OPEN: else.

THE BAN. Before the registered run nobody counts on Linear A where its lines end inside the entries.

Usage: --registered             the one run on Linear A: checks the hashes of the registration, counts, reports
       --selftest               cases with a known answer, without a side of Linear A (some seconds)
       --known-case [part ...]  the known cases, all or some. Local files: LINA_LINEARB_JS, LinearBInscriptions.js of
                                linearb.xyz; LINA_R787_BOOKS, a folder with the text of books, line by line as printed
       --draw-line-ends         sixty line ends to be held against the edition; what stands there is not shown. The
                                answers belong into a copy of this list, line_ends_checked.tsv
"""
from __future__ import annotations

import collections
import csv
import datetime
import difflib
import hashlib
import itertools
import json
import math
import os
import random
import re
import statistics
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(os.environ.get("LINA_ROOT") or Path(__file__).resolve().parents[1])
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
HANDS = ROOT / "reports" / "r772" / "hands.tsv"
FOLDER = Path(os.environ.get("LINA_R787_FOLDER") or ROOT / "reports" / "r787")
REGISTRATION = ROOT / "docs" / "R787_ENTRY_AND_LINE_REGISTRATION.md"
KNOWN_JSON, CHECK, CHECKED, OUT_JSON = (FOLDER / x for x in (
    "known_cases.json", "line_ends_to_check.tsv", "line_ends_checked.tsv", "entry_and_line.json"))
OUT_RESULTS = ROOT / "analysis" / "r787_entry_and_line_results.txt"
NOT_BEFORE = "2027-01-02 18:00"                                                     # UTC, as the registration promises
BAN = ("R787: nothing was counted. Where the lines of Linear A end inside its entries is counted by the one registered "
       "run alone (--registered), after docs/R787_ENTRY_AND_LINE_REGISTRATION.md has been published.")
HT, TABLETS = "Haghia Triada", ("Tablet", "3-sided bar", "4-sided bar", "Lames (short thin tablet)")
LOST, DIVIDER, TOTALS = "\U0001076b", "\U00010101", ("KU-RO", "PO-TO-KU-RO", "KI-RO")
GRID, LINE, SURE, MOST = (0.0, 0.25, 0.5, 0.75, 1.0), 0.25, 0.01, 0.2     # the q that are reckoned; lines of the label
CUT, SPREAD, SEED, DEALS = 0.5, 0.15, 787, 9_999
KEPT, CARELESS, OPEN, PARTED = LABELS = "KEPT_WHOLE", "CARELESS", "OPEN", "PARTED"
KINDS = {"N": "with a new entry", "f": "inside the first piece of an entry", "s": "with a later word or sign",
         "a": "with an amount", "c": "inside a later piece"}                                  # how the next line begins


# ------------------------------------------------------------------------------------------------ the reading of a side
def whole(c: str) -> bool:
    return 0x10107 <= ord(c) <= 0x10133


def fraction(c: str) -> bool:
    return 0x10740 <= ord(c) <= 0x10755


def number(c: str) -> bool:
    return whole(c) or fraction(c)


def written(c: str) -> bool:
    return number(c) or 0x10600 <= ord(c) <= 0x10767


def order(c: str) -> int:
    """0 for a fraction, 1 for units, 2 for tens, 3 for hundreds ..."""
    return 0 if fraction(c) else 1 + (ord(c) - 0x10107) // 9


SYLLABLE = re.compile(r"(?:[DJKMNPQRSTWZ]?[AEIOU]|AU|NWA|TWE|SWA)[₂₃]?")


def step(sign: str, before: str, goods: bool, inner: bool) -> float:
    """How much of the line a sign takes, a sign of a word being 1: from right edge to right edge, as measured on the
    pictures of Haghia Triada's tablets; units and tens by their strokes"""
    if whole(sign):
        strokes = 1 + (ord(sign) - 0x10107) % 9
        return {1: 0.4 + 0.125 * strokes, 2: 0.45 + 0.175 * strokes}.get(order(sign), 0.8)
    if fraction(sign):
        return 0.65 if before and number(before) else 0.8
    return 1.1 if goods else 0.95 if inner else 1.0


def tokens(record: dict) -> list:
    """[(its signs without breaks, its label, what the editors print as one entry)] for each token with a sign"""
    out, group = [], 0
    for glyphs, label in zip(record["words"], record["transliteratedWords"]):
        group += label == "\n"
        if signs := "".join(filter(written, glyphs)):
            out.append((signs, label.strip("[]"), group))
    return out


def lines(record: dict) -> list:
    """The lines of the clay, each a string of signs and breaks; spaces and dividers do not count"""
    text = (record.get("transcription") or "").replace("\r", "").strip("\n")
    return [re.sub(f"[ {DIVIDER}]", "", x) for x in text.split("\n")] if text.strip() else []


def arrange(s: SimpleNamespace) -> SimpleNamespace:
    """From the pieces [(first sign, is it an amount)]: for each sign where its piece and its entry begin, where the
    entry ends and how many pieces it has; whether it stands in the first piece; and whether a line end before it
    counts, that is, lies between the first and the last number"""
    pieces, n = s.pieces, len(s.x) - 1
    heads = [i for i in range(len(pieces)) if i == 0 or pieces[i - 1][1]]
    s.begin, s.amount, s.entry, s.until, s.size = [], [], [], [], []
    for (a, amount), (b, _) in itertools.pairwise([*pieces, (n, None)]):
        s.begin += [a] * (b - a)
        s.amount += [amount] * (b - a)
    for i, j in itertools.pairwise([*heads, len(pieces)]):
        a, b = pieces[i][0], pieces[j][0] if j < len(pieces) else n
        s.entry += [a] * (b - a)
        s.until += [b] * (b - a)
        s.size += [j - i] * (b - a)
    numbers = [k for k in range(n) if s.amount[k]]
    s.first = [s.begin[k] == s.entry[k] for k in range(n)]
    s.counts = [bool(numbers) and numbers[0] < k <= numbers[-1] for k in range(n)]
    return s


def side(name: str, record: dict, even: bool = False) -> SimpleNamespace:
    """The pieces of a side and its line ends; `even`: every sign takes as much of the line as any other"""
    s = SimpleNamespace(name=name, tablet=re.sub("[a-d]$", "", name), site=record["site"], memo={}, heads=set())
    s.lot = s.tablet                                                                  # what is drawn again: see sides()
    s.x, s.pieces, of, before = [0.0], [], [], ""
    for signs, label, group in tokens(record):
        n, amount = len(s.x) - 1, number(signs[0])
        if not (amount and before and number(before) and (
                order(signs[0]) < order(before) or fraction(signs[0]) and fraction(before))):
            s.pieces.append((n, amount))
            s.heads |= {n} if label in TOTALS else set()
        goods = len(signs) == 1 and not SYLLABLE.fullmatch(label)
        for i, c in enumerate(signs):
            s.x.append(s.x[-1] + (1.0 if even else step(c, before, goods, i > 0)))
            of.append((group, number(c)))
            before = c
    counted = {group for group, amount in of if amount}
    for k in range(1, len(of)):                                # a heading: what the editors print apart, without number
        if of[k - 1][0] != of[k][0] and not {of[k - 1][0], of[k][0]} <= counted:
            s.heads.add(k)
    s.broken = any(LOST in x or "[" in y or "]" in y for x, y in zip(record["words"], record["transliteratedWords"]))
    return line_ends(arrange(s), record)


def line_ends(s: SimpleNamespace, record: dict) -> SimpleNamespace:
    """Lays the lines of the clay beside the tokens, sign by sign. `ends`: the line ends that count, each by the number
    of the sign that begins the next line; `at_line`: the line that ends there; how wide the lines are, and how many"""
    clay, row = lines(record), [c for signs, _, _ in tokens(record) for c in signs]
    flat, to = [(c, i) for i, x in enumerate(clay) for c in x if written(c)], {}
    for _, a, b, c, d in difflib.SequenceMatcher(None, [c for c, _ in flat], row, autojunk=False).get_opcodes():
        to |= dict(zip(range(a, b), range(c, d))) if b - a == d - c else {}
    s.ends, s.at_line, reach = [], {}, collections.defaultdict(list)
    for i, (_, n) in enumerate(flat):
        if i not in to:
            reach[n].append(1.0)
            continue
        reach[n].append(s.x[to[i] + 1] - s.x[to[i]])
        if i and flat[i - 1][1] == n - 1 and to.get(i - 1) == to[i] - 1 and s.counts[to[i]] and (
                written(clay[n - 1][-1]) and written(clay[n][0])):
            s.ends.append(to[i])
            s.at_line[to[i]] = n
    s.widths = [sum(x) for x in reach.values()]                             # a sign that the tokens lack is taken as 1
    s.longest, s.lines = max(s.widths, default=0.0), len({n for _, n in flat})
    return s


def hands() -> dict:
    """{tablet: its hand}, after Militello (reports/r772/hands.tsv); tablets without a hand are missing"""
    with HANDS.open(encoding="utf-8", newline="") as f:
        rows = [*csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t")]
    return {r["tablet"]: f"hand {r['militello'].replace('?', '')}" for r in rows if r["militello"] != "-"}


def sides(corpus: dict, of: dict | None = None, **how) -> list:
    """The sides of tablets that have a line end that counts. `of`: hands(), since the tablets of one hand are drawn
    together; a tablet without a hand is a lot of its own"""
    some = [side(k, r, **how) for k, r in corpus.items() if r["support"] in TABLETS and lines(r) and tokens(r)]
    for s in some:
        s.lot = (of or {}).get(s.tablet, s.tablet)
    return [s for s in some if s.ends]


def kind(s: SimpleNamespace, k: int) -> str:
    if s.first[k]:
        return "N" if s.begin[k] == k else "f"
    return "c" if s.begin[k] < k else "a" if s.amount[k] else "s"


# --------------------------------------------------------------------------------------------------- the made-up scribe
def phi(z: float) -> float:
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def reckon(s: SimpleNamespace, wide: float, q: float = 0.0, cut=(CUT, CUT), spread: float = SPREAD) -> tuple:
    """(how many line ends that count this scribe makes, at how many of them the first piece of an entry did not fit),
    both as expected, without a lot. `wide`: a line holds so much, give or take `spread` of it (normal); `cut`: how
    often a word, and an amount, is cut if a part of it still fits; q: how often a whole entry that does not fit is
    moved"""
    x, begin, entry, until, n = s.x, s.begin, s.entry, s.until, len(s.begin)
    begins, ends, first = [1.0] + [0.0] * n, 0.0, 0.0                             # how likely a line begins with sign i
    for i in range(n):
        if (here := begins[i]) < 1e-12:
            continue
        below = phi((x[i + 1] - x[i] - wide) / spread / wide)
        places = [(i + 1, here * below)]                                      # one sign at least is written on a line
        for k in range(i + 1, n):
            if below > 1 - 1e-9:
                break
            upto = phi((x[k + 1] - x[i] - wide) / spread / wide)                # sign k is the first that does not fit
            share, below, a, p = here * (upto - below), upto, entry[k], begin[k]
            if q and a > i and x[until[k]] - x[a] <= wide:
                places.append((a, share * q))
                share *= 1 - q
            c = 1.0 if p <= i or p == k else cut[s.amount[k]]                  # longer than the line: it goes on there
            places += [(k, share * c), (p, share * (1 - c))]
        for k, share in places:
            if k < n and share:
                begins[k] += share
                if s.counts[k]:
                    ends += share
                    first += share * s.first[k]
    return ends, first


def write(s: SimpleNamespace, wide: float, q: float, rng, cut=(CUT, CUT), spread: float = SPREAD, squeeze: float = 0.0,
          turn: bool = False, hold: bool = False, along: bool = False) -> list:
    """The same scribe by lot: the signs that begin the next lines. squeeze: an amount no wider than this is squeezed in
    at the edge; turn: a new line is begun after and before a heading, and before a total; along: an amount that does
    not fit takes the piece before it along; hold: no amount is parted from the piece before it: this is cut, so that
    its last sign goes with the amount, or the amount is squeezed in"""
    x, n, out, at = s.x, len(s.begin), [], 0
    while True:
        edge, k = x[at] + max(1.0, rng.gauss(wide, spread * wide)), at + 1
        while k < n and x[k + 1] <= edge and not (turn and k in s.heads):
            k += 1
        if k < n and not (turn and k in s.heads):
            a, p, end = s.entry[k], s.begin[k], next((j for j in range(k, n) if s.begin[j] > k), n)
            if hold and s.amount[k] and not s.first[k]:
                k = p - 1 if at < s.begin[p - 1] < p - 1 or at == s.begin[p - 1] < p - 2 else end
            elif s.amount[k] and p == k and x[end] - x[k] <= squeeze:
                k = end
            elif along and s.amount[k] and not s.first[k] and s.begin[p - 1] > at:
                k = s.begin[p - 1]
            elif q and a > at and x[s.until[k]] - x[a] <= wide and rng.random() < q:
                k = a
            elif p > at and k > p and rng.random() >= cut[s.amount[k]]:
                k = p
        if k >= n:
            return out
        out.append(k)
        at = k


def copy(s: SimpleNamespace, **other) -> SimpleNamespace:
    return SimpleNamespace(**{**vars(s), **other})


def rewritten(s: SimpleNamespace, places: list, rng) -> SimpleNamespace:
    """The side with the lines of a made-up scribe; as many line ends can be read as on the real one, which by lot"""
    there, edges = [k for k in places if s.counts[k]], [0, *places, len(s.begin)]
    widths = [s.x[b] - s.x[a] for a, b in itertools.pairwise(edges)]
    return copy(s, ends=rng.sample(there, min(len(there), len(s.ends))), widths=widths, longest=max(widths),
                lines=len(widths))


# ------------------------------------------------------------------------------------------------- the count, the label
def at_an_amount(s: SimpleNamespace, k: int) -> bool:
    """To leave these line ends out: then only an entry that is kept whole shows, not an amount that is"""
    return s.amount[k]


def expected(s: SimpleNamespace, widths: list, cut=(CUT, CUT), spread: float = SPREAD) -> list:
    """For each q of GRID how often a line end that counts falls at the first piece of an entry; none if none comes"""
    key = (*widths, *cut, spread)
    if key not in s.memo:
        two = [[*map(sum, zip(*(reckon(s, w, q, cut, spread) for w in widths)))] for q in GRID]
        s.memo[key] = [first / ends for ends, first in two] if min(two)[0] > 1e-6 else []
    return s.memo[key]


def fullest(s: SimpleNamespace) -> list:
    """What a line of the side holds: as much as its longest line, rounded up to a quarter of a sign, so that what
    stands on this line fits"""
    return [math.ceil(4 * s.longest - 1e-6) / 4]


def chance(first: int, each: list) -> float:
    """How likely so many line ends or more fall at a first piece, if each does so with its own chance (and 1 less this
    for one more: how likely so few or fewer)"""
    p = [1.0]
    for x in each:
        p = [a * (1 - x) + b * x for a, b in zip([*p, 0.0], [0.0, *p])]
    return min(1.0, sum(p[first:]))


def q_of(first: float, of: list) -> float:
    """The q of the scribe who has so many first pieces at the edge; `of`: how many there are for each q of GRID"""
    for (a, x), (b, y) in itertools.pairwise(zip(GRID, of)):
        if first <= y:
            return max(0.0, a + (b - a) * (first - x) / (y - x)) if y > x else a
    return 1.0


def label(d: dict) -> str:
    """The label of a count that has p, the chance of so few, the range of q, W, F0 and the share of first pieces cut"""
    if d["p of so few"] < SURE:
        return PARTED
    if d["p"] < SURE and d["low"] > LINE and d["W"] > d["F0"] and d["first pieces cut"] <= MOST:
        return KEPT
    return CARELESS if d["high"] < LINE else OPEN


def count(some: list, rng, deals: int = DEALS, wide=fullest, leave=None, **how) -> dict:
    """F, W, F0, p, q and its range, the label. `wide`: the widths of a side's lines; `leave`: line ends to leave out"""
    rows, each, kinds, tablets = {}, [], collections.Counter(), set()
    for s in some:
        if leave:
            s = copy(s, memo=s.memo.setdefault(leave, {}),
                     counts=[x and not leave(s, k) for k, x in enumerate(s.counts)])
        ends = [k for k in s.ends if s.counts[k]]
        of = expected(s, wide(s), **how) if ends else []
        if not of:
            kinds["left out, since the made-up scribe ends no line there"] += len(ends)
            continue
        each += [of[0]] * len(ends)
        new = (sum(s.first[k] for k in ends), len(ends), *(len(ends) * x for x in of))
        rows[s.lot] = [a + b for a, b in zip(rows.get(s.lot, [0] * len(new)), new)]
        tablets.add(s.tablet)
        kinds.update(KINDS[kind(s, k)] for k in ends)
        kinds["sides"] += 1
    if not rows:
        return {"line ends": 0}
    first, n, *of = map(sum, zip(*(lots := [*rows.values()])))
    drawn = []
    for _ in range(deals):
        x, _, *y = map(sum, zip(*rng.choices(lots, k=len(lots))))
        drawn.append(q_of(x, y))
    drawn.sort()
    d = {"line ends": n, "tablets": len(tablets), "lots": len(lots), **{k: kinds[k] for k in sorted(kinds) if kinds[k]},
         "F": first / n, "F0": of[0] / n, "F with q = 1": of[-1] / n, "W": kinds[KINDS["N"]] / n,
         "first pieces cut": kinds[KINDS["f"]] / n, "p": chance(first, each),
         "p of so few": max(0.0, 1 - chance(first + 1, each)), "q": q_of(first, of),
         "low": drawn[int(0.025 * deals)], "high": drawn[int(0.975 * deals)]}
    return {**d, "label": label(d)}


# ---------------------------------------------------------------------------- the known cases: Linear B, printed books
ARCHIVES = {"PY": "Pylos", "KN": "Knossos", "MY": "Mycenae", "TH": "Thebes"}
MEASURES, NO_PIECE = frozenset("TVZSLMNPQ"), re.compile(r"v(ac|est)\b.*|[/,•~⌞⌟:.]*|BIG|X|[αβγδεζηθ]")


def signs_of(amount: str) -> str:
    """'35' as thirty and five in the signs of the script"""
    return "".join(chr(0x10107 + 9 * p + int(d) - 1) for p, d in zip(reversed(range(len(amount))), amount)
                   if d != "0" and p < 5)


def in_the_form_of_linear_a(text: list, place: str) -> dict:
    """A tablet of Linear B, [[token, ...] for each line], as a record of Linear A: a sign for each syllable, for goods
    and for each place of a number; a measure and its number belong to the amount before them"""
    words, labels, clay, last = [], [], [], ""
    for some in text:
        line = ""
        for t in some:
            if NO_PIECE.fullmatch(t):
                continue
            core = re.sub(r"[][⟦⟧<>?'\"⌞⌟]", "", t).strip("-.")
            a_word, signs = re.match("[a-z]", core), ""
            if core.isdigit() or core in MEASURES:
                signs = signs_of(core) if core.isdigit() else chr(0x10740)
                if signs and last and (core in MEASURES or last in MEASURES):
                    words[-1] += signs
                elif signs:
                    words, labels = [*words, signs], [*labels, "1"]
                last = core if signs else last
            else:
                signs = (chr(0x10600) * (core.count("-") + 1 if a_word else 1)) if core else LOST
                words, labels, last = [*words, signs], [*labels, "DA" if a_word else "GRA" if core else LOST], ""
            line += LOST * (t[0] in "[]" and core != "") + signs + LOST * (t[-1] in "[]" and core != "")
        clay.append(line)
    return {"words": words, "transliteratedWords": labels, "transcription": "\n".join(clay), "site": place,
            "support": TABLETS[0]}


def local(name: str, what: str) -> Path:
    if not (path := Path(os.environ.get(name) or "nothing")).exists():
        raise SystemExit(f"R787: {name} must name {what}; it is not in the repository")
    return path


def linear_b() -> dict:
    """{archive: its tablets with a line end that counts}"""
    path = local("LINA_LINEARB_JS", "LinearBInscriptions.js of linearb.xyz")
    text = re.search(r"new Map\(\s*(\[.*\])\s*\)", path.read_text(encoding="utf-8"), re.S)[1]
    out = {name: {} for name in ARCHIVES.values()}
    for key, e in json.loads(re.sub(r",(\s*[\]}])", r"\1", text)):
        clay = [[]]
        for t in e["transliteratedWords"]:
            clay = [*clay, []] if t == "\n" else [*clay[:-1], [*clay[-1], *t.split()]]
        if (place := ARCHIVES.get(e["label"].split()[0])) in out:
            out[place][f"{e['label']}, text {key}."] = in_the_form_of_linear_a(clay, place)
    return {place: sides(some) for place, some in out.items()}


NUMERAL = re.compile(r"[(\[«“]*\d+[a-d]?(?:[-–/.]\d+[a-d]?)*[)\]»”.,;:]*")


def printed() -> list:
    """The printer, a real careless writer: lists that run on in the running text of books, which is broken where the
    line is full. A list is three or more entries in a row, each of one to eight words and a number, in lines that are
    nearly full (so no tables, no indexes). Its row begins with the line in which the list begins, a letter is a quarter
    of a sign, and the line ends are those of the printed page"""
    out = []
    for path in sorted(local("LINA_R787_BOOKS", "a folder with the text of books").glob("*.txt")):
        rows = [x.strip() for x in path.read_text("utf-8", errors="replace").split("\n")]
        lengths = sorted(len(x) for x in rows if len(x) > 30) or [0]
        enough = max(31, 0.87 * lengths[len(lengths) * 9 // 10])
        for full, block in itertools.groupby(rows, key=lambda x: len(x) >= enough):
            block, words, new = [*block] if full else [], [], []                    # words: [letters, a number?, cut?]
            for row in block:
                glue = bool(words) and words[-1][2]
                new.append((len(words) - 1, words[-1][0]) if glue else (len(words), 0))            # where a line begins
                for i, t in enumerate(row.split()):
                    if glue and i == 0:
                        words[-1] = [words[-1][0] + len(t) + 1, False, False]
                    else:
                        words.append([len(t) + 1, bool(NUMERAL.fullmatch(t)), False])
                if re.search(r"[^\W\d_]-$", row):
                    words[-1] = [words[-1][0] - 2, False, True]                                       # cut by a hyphen
            heads = [i for i in range(len(words)) if i == 0 or words[i - 1][1] and not words[i][1]] + [len(words)]
            short = lambda two: 1 <= sum(not x[1] for x in words[slice(*two)]) <= 8 and words[two[1] - 1][1]
            for good, some in itertools.groupby(itertools.pairwise(heads), key=short):
                some = [*some]
                if good and len(some) > 2:
                    s = printed_list(words, new, some[0][0], some[-1][1], max(map(len, block)) / 4)
                    out += [copy(s, tablet=len(out), lot=len(out))] if s.ends else []
    return out


def printed_list(words: list, new: list, a: int, b: int, longest: float) -> SimpleNamespace:
    """The list of the words a to b - 1, as a side"""
    begin = max(x for x in new if x <= (a, 0))                                       # the line in which the list begins
    x, pieces, at = [0.0], [], {}
    for i in range(begin[0], b):
        gone = begin[1] if i == begin[0] else 0                                  # letters that stand on the line before
        at[i] = len(x) - 1 - gone
        if not (words[i][1] and pieces and pieces[-1][1]):
            pieces.append((len(x) - 1, words[i][1]))
        x += [x[-1] + (j + 1) / 4 for j in range(words[i][0] - gone)]
    s = arrange(SimpleNamespace(name=f"list {a}", x=x, pieces=pieces, memo={}, heads=set(), longest=longest))
    numbers = [k for k in range(at[a], len(s.begin)) if s.amount[k]]
    s.counts = [bool(numbers) and numbers[0] < k <= numbers[-1] for k in range(len(s.begin))]
    s.ends = sorted({k for i, j in new if begin < (i, j) and i < b and s.counts[k := at[i] + j]})
    return s


def cut_down(some: list, sizes: list, rng) -> list:
    """For each size a tablet by lot among those with so many line ends, and so many of these by lot"""
    out = []
    for i, n in enumerate(sizes):
        s = rng.choice([s for s in some if len(s.ends) >= n] or [max(some, key=lambda s: len(s.ends))])
        out.append(copy(s, tablet=i, lot=i, ends=rng.sample(s.ends, min(n, len(s.ends)))))
    return out


def misread(s: SimpleNamespace, share: float, rng) -> SimpleNamespace:
    """The side as somebody reads it who takes a share of the amounts for something else"""
    return arrange(copy(s, memo={}, pieces=[(k, x and rng.random() >= share) for k, x in s.pieces]))


# ------------------------------------------------------------------------------------ the known cases: made-up scribes
STATES = {                                 # q, and what the scribe does besides; on the rows of pieces of Haghia Triada
    "q = 0, careless": {}, "q = 0.1": {"q": 0.1}, "q = 0.25": {"q": 0.25}, "q = 0.5": {"q": 0.5}, "q = 1": {"q": 1.0},
    "half of the hands q = 0, half 0.5": {"q": (0.0, 0.5)}, "half of the hands q = 0, half 1": {"q": (0.0, 1.0)},
    "q = 0, only words are cut": {"cut": (0.9, 0.0)}, "q = 0, only amounts are cut": {"cut": (0.0, 0.9)},
    "q = 0, nothing is cut": {"cut": (0.0, 0.0)},
    "q = 0.5, all is cut that fits in part": {"q": 0.5, "cut": (1.0, 1.0)},
    "q = 0, lines half as wide again": {"factor": 1.7}, "q = 0, lines very uneven": {"spread": 0.3},
    "q = 0, a new line for each heading and total": {"turn": True},
    "q = 0, 1, 2 and 10 always squeezed in": {"squeeze": 0.7},
    "q = 0, headings on a new line, 1, 2, 10 squeezed in": {"turn": True, "squeeze": 0.7},
    "q = 0, amounts up to a sign wide squeezed in": {"squeeze": 1.05},
    "q = 0, an amount takes the piece before it along": {"along": True},
    "q = 0, a word is cut so that its end goes with the amount": {"hold": True},
    "q = 0, a tenth of the amounts misread": {"spoiled": 0.1},
    "q = 0.5, a tenth of the amounts misread": {"q": 0.5, "spoiled": 0.1},
    "q = 0, all signs equally wide": {"even": True}, "q = 0.25, all signs equally wide": {"q": 0.25, "even": True},
    "q = 0.5, all signs equally wide": {"q": 0.5, "even": True}}
WORLDS, FEW, LEVELS, PRINTED, AB = 400, 499, "the careless scribe's F0", "printed books", "the tablets Ab of Pylos"
BETWEEN, REVIEW = "places between two pieces that part two entries", "the reviewer's count"
SHOWN = [x for x in STATES if x in (                                      # the rows that the registration shows
    "q = 0, careless", "q = 0.25", "q = 0.5", "half of the hands q = 0, half 1",
    "q = 0, headings on a new line, 1, 2, 10 squeezed in", "q = 0, amounts up to a sign wide squeezed in",
    "q = 0, an amount takes the piece before it along", "q = 0.5, a tenth of the amounts misread",
    "q = 0.25, all signs equally wide")]


def world(some: list, rng, q=0.0, factor: float = 1.15, as_=None, read=None, **how) -> list:
    """The sides as a made-up scribe writes them (a q for each hand by lot, if there are several): only how many lines a
    side has and how many of its line ends can be read is taken from the real one. `as_`: the same sides with other
    widths of the signs, if the scribe's signs are not as wide as we think; `read`: the same sides as somebody reads
    them who takes some amounts for something else"""
    of = {lot: rng.choice(q) if isinstance(q, tuple) else q for lot in dict.fromkeys(s.lot for s in some)}
    return [rewritten(r, write(t, factor * t.x[-1] / t.lines, of[s.lot], rng, **how), rng)
            for s, t, r in zip(some, as_ or some, read or some, strict=True)]


def both(some: list, rng, deals: int = DEALS) -> dict:
    """The count, and p of the same without the line ends at an amount"""
    return {**count(some, rng, deals), "p without the amounts": count(some, rng, 1, leave=at_an_amount).get("p", 1.0)}


def rates(found: list, q=None) -> dict:
    """Of 100 sets how many get each label, and p < 0.01; the mean q, its spread; how many ranges hold the true q"""
    of_100 = lambda some: round(100 * statistics.mean(some), 1)
    mean = lambda k: round(statistics.mean(d[k] for d in found), 3)
    later = round(statistics.mean(d.get(KINDS["c"], 0) / d["line ends"] for d in found), 3)
    out = {"sets": len(found), **{x: of_100([d["label"] == x for d in found]) for x in LABELS},
           "p < 0.01": of_100([d["p"] < SURE for d in found]),
           "without the amounts, p < 0.01": of_100([d["p without the amounts"] < SURE for d in found]),
           "line ends": round(mean("line ends")), "F": mean("F"), "F0": mean("F0"), "W": mean("W"),
           "first pieces cut": mean("first pieces cut"), "later pieces cut": later,
           "q": mean("q"), "spread of q": round(statistics.pstdev(d["q"] for d in found), 3)}
    return out if q is None else {**out, "the range holds q": of_100([d["low"] <= q <= d["high"] for d in found])}


def ways(some: list) -> dict:
    """Four ways to say how wide the lines of a side are. The second serves F0 alone: real lines are shorter than what
    a line holds, so an entry would seldom fit on one, and q would come out too large"""
    middle = round(4 * statistics.median(s.longest for s in some)) / 4
    return {"lines as wide as the longest of the side": {},
            "lines as wide as the side's own, in any order": {
                "wide": lambda s: [max(1.0, round(4 * w) / 4) for w in s.widths], "spread": 0.05},
            "lines of one width for all sides": {"wide": lambda s: [middle]},
            "as many lines as the side has": {"wide": lambda s: [round(4.6 * s.x[-1] / s.lines) / 4]}}


def level(some: list, wide=fullest, **how) -> float:
    """F0 alone: of the real line ends only their number on each side is used, not where they fall"""
    of = [(len(s.ends), expected(s, wide(s), **how)) for s in some]
    return round(sum(n * x[0] for n, x in of if x) / sum(n for n, x in of if x), 3)


def between_entries(some: list) -> float:
    """The share of the places between two pieces, from the first number to the last, that part two entries; each side
    weighs as much as its line ends. Where the lines end is not asked"""
    of = [(len(s.ends), [s.first[k] for k in range(1, len(s.begin)) if s.counts[k] and s.begin[k] == k]) for s in some]
    return round(sum(n * sum(x) / len(x) for n, x in of) / sum(n for n, _ in of), 3)


def known_levels(corpus: dict) -> dict:
    """How far the careless scribe's F0 moves with what we do not know"""
    some, even = ([s for s in sides(corpus, even=x) if s.site == HT] for x in (False, True))
    more = {"only words are cut": {"cut": (0.9, 0.0)}, "only amounts are cut": {"cut": (0.0, 0.9)},
            "nothing is cut": {"cut": (0.0, 0.0)}, "all is cut that fits in part": {"cut": (1.0, 1.0)},
            "lines very even (5 of 100)": {"spread": 0.05}, "lines very uneven (30 of 100)": {"spread": 0.3},
            "lines a tenth narrower": {"wide": lambda s: [0.9 * s.longest]},
            "lines three tenths wider": {"wide": lambda s: [1.3 * s.longest]}}
    return {**{name: level(some, **how) for name, how in (ways(some) | more).items()},
            "every sign as wide as any other": level(even), BETWEEN: between_entries(some), "sides": len(some),
            "tablets": len({s.tablet for s in some}), "line ends": sum(len(s.ends) for s in some)}


def known_archive(name: str, some: list, sizes: dict) -> dict:
    """An archive of Linear B whole, and cut down to the sizes of Linear A"""
    rng = random.Random(f"r787, {name}")
    few = lambda read, n: rates([both(cut_down(read[i % len(read)], n, rng), rng, FEW) for i in range(WORLDS // 2)])
    poor = [[misread(s, 0.1, rng) for s in some] for _ in range(5)]
    return {"whole": rounded(both(some, rng)), **{f"as few as {place}": few([some], n) for place, n in sizes.items()},
            f"as few as {HT}, a tenth of the amounts misread": few(poor, sizes[HT])}


def rounded(d: dict) -> dict:
    return {k: round(x, 4) if isinstance(x, float) else x for k, x in d.items()}


PARTS = (LEVELS, *STATES, *ARCHIVES.values(), AB, PRINTED)


def known_case(parts: list) -> None:
    """Makes the parts named, or all; the others stay as they are, and so does the reviewer's count, which the program
    does not make"""
    known = json.loads(KNOWN_JSON.read_text("utf-8")) if KNOWN_JSON.is_file() else {}
    corpus = json.loads(CORPUS.read_text("utf-8"))
    some = {place: [s for s in sides(corpus, hands()) if s.site == place] for place in (HT, "Zakros")}
    even = [s for s in sides(corpus, hands(), even=True) if s.site == HT]
    sizes = {place: [len(s.ends) for s in of] for place, of in some.items()}
    b = linear_b() if {*(parts or PARTS)} & {*ARCHIVES.values(), AB} else {}
    for part in parts or PARTS:
        rng, how = random.Random(f"r787, {part}"), dict(STATES.get(part, {}))
        how |= {"as_": even} if how.pop("even", False) else {}
        share = how.pop("spoiled", 0.0)
        poor = [[misread(s, share, rng) for s in some[HT]] for _ in range(20)] if share else [None]
        if part == LEVELS:
            known[part] = known_levels(corpus)
        elif part == PRINTED:
            known[part] = rounded(count(printed(), rng, spread=0.05))
        elif part == AB:
            known[part] = rounded(count([s for s in b["Pylos"] if s.name.startswith("PY Ab ")], rng))
        elif part in b:
            known[part] = known_archive(part, b[part], sizes)
        else:
            q = how.get("q", 0.0)
            known[part] = rates([both(world(some[HT], rng, read=poor[i % len(poor)], **how), rng, FEW)
                                 for i in range(WORLDS)], statistics.mean(q) if isinstance(q, tuple) else q)
        print(f"{part}: {json.dumps(known[part])}", flush=True)
    FOLDER.mkdir(parents=True, exist_ok=True)
    KNOWN_JSON.write_bytes(as_json({k: known[k] for k in (*PARTS, REVIEW) if k in known}).encode("utf-8"))


def as_json(d: dict) -> str:
    """One entry to a line, and one of its own to a line if it holds others"""
    one = lambda x: json.dumps(x, ensure_ascii=False)
    more = lambda v: "{\n  " + ",\n  ".join(f"{one(a)}: {one(x)}" for a, x in v.items()) + "\n }"
    rows = [f" {one(k)}: " + (more(v) if isinstance(v, dict) and any(isinstance(x, dict) for x in v.values())
                              else one(v)) for k, v in d.items()]
    return "{\n" + ",\n".join(rows) + "\n}\n"


# ------------------------------------------------------------------------------------------------- what will be written
SPLIT = ("At {W} of 100 line ends in the lists of Haghia Triada no entry (word, goods, amount) is split; a scribe who "
         "looks no further than the next piece, and cuts as many, would have {W0}.")
AS_IF = ("That is as if {q} of 100 entries that no longer fitted had been moved whole on purpose (95%: {low} to "
         "{high}); in Linear B's four archives {b}.")
WHAT = "entries whole on their line", "amounts beside what they count"     # the first if the amounts are not all of it
ENDS = {KEPT: "So some care was taken to keep {what}, and line ends help to tell entries apart.",
        CARELESS: "So the text mostly ran on to the edge of the clay; where a line ends hardly tells where an entry "
                  "ends.",
        PARTED: "That is fewer than luck gives ({p}): either an entry is not what we take for one, or our level of "
                "chance is too high. Nothing is decided.",
        "more than small numbers": "So it is not luck ({p}) and not the small numbers alone: some care was taken, but "
                                   "how much stays open.",
        "more than luck": "So it is not luck ({p}), but it need not be care: small numbers squeezed in at the edge "
                          "would do it.",
        "nothing": "Whether that is care or luck stays open."}
PAPER = ("At Haghia Triada {clause}, as if {q} of 100 entries that overran were moved whole (95%: {low} to {high}; "
         "Linear B {b}; R787).")
CLAUSE = {KEPT: "some care was taken to keep {what}", CARELESS: "the lists mostly ran on to the edge of the clay"}
NOT_IN_THE_PAPER = "No sentence: an open answer stands in the record alone."


def of_100(x: float) -> str:
    return str(int(100 * x + 0.5))


def texts(d: dict, known: dict) -> dict:
    """The sentences of a count. W0 is F0 less the share of first pieces that are cut. KEPT_WHOLE speaks of whole
    entries, and OPEN of care, only if the second count shows them too; PARTED has no q"""
    b = sorted(known[k]["whole"]["q"] for k in ARCHIVES.values())
    words_too = d.get("p without the amounts", 1.0) < SURE
    p = d["p of so few" if d["label"] == PARTED else "p"]
    fill = {**{k: of_100(d[k]) for k in ("W", "q", "low", "high")}, "b": f"{of_100(b[0])} to {of_100(b[-1])}",
            "W0": of_100(max(0.0, d["F0"] - d["F"] + d["W"])), "p": "p below 0.0001" if p < 0.0001 else f"p = {p:.4f}",
            "what": WHAT[not words_too]}
    end = d["label"] if d["label"] != OPEN else "nothing" if d["p"] >= SURE else (
        "more than small numbers" if words_too else "more than luck")
    some = (SPLIT, ENDS[end]) if end == PARTED else (SPLIT, AS_IF, ENDS[end])
    short = PAPER.format(clause=CLAUSE[end].format(**fill), **fill) if end in CLAUSE else NOT_IN_THE_PAPER
    return {"for_the_record": " ".join(some).format(**fill), "in_the_paper": short}


# -------------------------------------------------------------------------------------------------- the run, the report
def all_counts(corpus: dict, deals: int = DEALS) -> dict:
    """What decides, and what stands beside it"""
    of, rng = hands(), random.Random(SEED)
    everywhere = sides(corpus, of)
    some, even = ([s for s in z if s.site == HT] for z in (everywhere, sides(corpus, of, even=True)))
    fullest_first = sorted(some, key=lambda s: (-len(s.ends), s.name))
    best = {s.tablet: s.name for s in reversed(fullest_first)}                                 # a tablet's fullest side
    ten = {s.name for s in fullest_first[:10]}
    one = lambda some_, n=deals, **how: count(some_, rng, n, **how)
    decides = one(some)
    beside = {name: one(some, **how) for name, how in [*ways(some).items()][2:]}         # by the second way q is no use
    beside |= {
        "tablets drawn in the place of hands": one([copy(s, lot=s.tablet) for s in some]),
        "every sign as wide as any other": one(even),
        "without line ends beside a heading or before a total": one(some, leave=lambda s, k: k in s.heads),
        "without line ends at an amount": one(some, leave=at_an_amount),
        "entries of two pieces alone": one(some, leave=lambda s, k: s.size[k] != 2),
        "entries of three pieces or more": one(some, leave=lambda s, k: s.size[k] < 3),
        "without entries of one piece": one(some, leave=lambda s, k: s.size[k] < 2),
        "without the last line end of each side": one([copy(s, ends=sorted(s.ends)[:-1]) for s in some]),
        "one side for each tablet": one([s for s in some if best[s.tablet] == s.name]),
        "without the ten sides with most line ends": one([s for s in some if s.name not in ten]),
        "sides without a break": one([s for s in some if not s.broken])}
    less = {k: one([s for s in some if s.lot != k], min(deals, 999))
            for k in sorted({s.lot for s in some} & {*of.values()})}
    order_ = sorted(less, key=lambda k: (less[k]["q"], k))
    beside |= {f"without one hand, {which} q ({k})": less[k] for which, k in (
        ("lowest", order_[0]), ("highest", order_[-1]))} if less else {}
    beside |= {"Zakros": one([s for s in everywhere if s.site == "Zakros"]),
               "all other places": one([s for s in everywhere if s.site not in (HT, "Zakros")])}
    decides["p without the amounts"] = beside["without line ends at an amount"].get("p", 1.0)
    return {"decides": rounded(decides), "beside it": {k: rounded(d) for k, d in beside.items()},
            "the line ends of each side": {s.name: "".join(kind(s, k) for k in sorted(s.ends)) for s in everywhere}}


def results_lines(d: dict, known: dict) -> list:
    """The report in words"""
    x, two = d["decides"], lambda x: f"{x:.2f}"
    row = lambda y: (f"{y['line ends']:6}{y['F']:7.3f}{y['W']:7.3f}{y['F0']:7.3f}{y['p']:9.4f}{y['q']:7.2f}   "
                     f"{two(y['low'])} to {two(y['high'])}") if y["line ends"] else "     0"
    head = "line ends, F, W, F0, p for q = 0, q and its range"
    out = ["R787 -- DID THE SCRIBES OF HAGHIA TRIADA KEEP AN ENTRY WHOLE ON ITS LINE? (registered)", "",
           f"Counted from {d['begin']} to {d['end']} UTC; of sixty line ends held against the edition {d['wrong']} are "
           "wrong", "", f"WHAT DECIDES: {x['label']}", f"   {x['line ends']} line ends on {x['sides']} sides of "
           f"{x['tablets']} tablets ({x['lots']} hands, or tablets without one); the next line begins"]
    out += [f"   {k:36}{x.get(k, 0):5}" for k in KINDS.values()]
    out += [f"   F {x['F']:.3f}, F0 (careless) {x['F0']:.3f}, F with q = 1 {x['F with q = 1']:.3f}; W {x['W']:.3f}",
            f"   p for q = 0 {x['p']:.5f}, of so few {x['p of so few']:.5f}; q {two(x['q'])}, 95% {two(x['low'])} to "
            f"{two(x['high'])}", "",
            f"BESIDE IT, without a label: {head}"]
    out += [f"   {k:58}{row(y)}" for k, y in d["beside it"].items()]
    out += ["", f"HOW OFTEN {x['label']} COMES, of 100 made-up sets on the same rows of pieces"]
    out += [f"   {k:58}{known[k][x['label']]:6.1f}" for k in STATES]
    out += ["", f"KNOWN WRITERS: {head}"]
    out += [f"   {k:58}{row(known[k].get('whole', known[k]))}" for k in (*ARCHIVES.values(), AB, PRINTED)]
    return out + ["", "FOR THE RECORD", d["for_the_record"], "", "IN THE PAPER", d["in_the_paper"]]


def draw_line_ends(corpus: dict) -> list:
    """Sixty of the line ends that decide, by lot: (side, the line of the field `transcription` that ends there)"""
    some = [(s.name, s.at_line[k]) for s in sides(corpus) if s.site == HT for k in s.ends]
    return sorted(random.Random(SEED).sample(some, 60))


def checked(corpus: dict) -> int:
    """How many of the sixty line ends are wrong, by somebody who held them against the edition and did not count"""
    list_, rows = ([x.split("\t") for x in path.read_text("utf-8").splitlines()[1:]] if path.is_file() else []
                   for path in (CHECK, CHECKED))
    if [(x[0], int(x[1])) for x in list_] != draw_line_ends(corpus) or [x[:4] for x in rows] != [
            x[:4] for x in list_] or {x[4] for x in rows} - {"right", "wrong"}:
        raise SystemExit(f"R787: reports/r787/{CHECKED.name} does not say right or wrong for each of the sixty line "
                         "ends of the list; nothing was counted.")
    if (wrong := sum(x[4] == "wrong" for x in rows)) > 3:
        raise SystemExit(f"R787: {wrong} of the sixty line ends are wrong, more than three; nothing was counted.")
    return wrong


def made_up(q: float, seed: int, tablets: int = 100) -> dict:
    """Tablets that do not exist, in the form of Linear A's records, by a scribe with this q"""
    rng, out = random.Random(f"{seed}, {q}"), {}
    for i in range(1, tablets + 1):
        words, labels = [], []
        for _ in range(rng.randint(6, 12)):
            n = rng.choice((1, 2, 2, 3, 3, 4))
            words.append("".join(chr(0x10600 + rng.randrange(60)) for _ in range(n)))
            labels.append("-".join(["DA"] * n))
            if rng.random() < 0.3:
                words, labels = [*words, chr(0x106a0)], [*labels, "GRA"]
            words.append(signs_of(str(rng.choice((1, 2, 3, 5, 12, 20, 31)))) + chr(0x10746) * (rng.random() < 0.2))
            words, labels = [*words, "\n"], [*labels, "1", "\n"]
        record = {"words": words, "transliteratedWords": labels, "site": HT, "support": TABLETS[0]}
        s, signs = side(f"T{i}", record), "".join(words).replace("\n", "")
        edges = [0, *write(s, rng.uniform(5, 9), q, rng), len(signs)]
        out[f"T{i}"] = {**record, "transcription": "\n".join(signs[a:b] for a, b in itertools.pairwise(edges))}
    return out


def selftest(say=print) -> bool:
    """Cases with a known answer; no side of Linear A is read, no local file is needed"""
    passed, rng, known = [], random.Random(1), {k: {"whole": {"q": 1.0}} for k in ARCHIVES.values()}

    def check(what: str, got, want) -> None:
        passed.append(got == want)
        say(f"as it should be: {what}: {got}" if got == want else f"WRONG: {what}: {got}, not {want}")

    a, b, one, ten = chr(0x10600), chr(0x10601), signs_of("1"), signs_of("10")
    record = {"words": [a * 3, ten + one, b * 2, one, a * 2, b, one], "transliteratedWords": [
        "DA-DA-DA", "11", "RE-RE", "1", "DA-DA", "GRA", "1"], "site": HT, "support": TABLETS[0],
        "transcription": "\n".join((a * 3 + ten, one + b * 2, one + a, a + b, one))}
    s, even = side("T1a", record), (0.0, 0.0)
    check("how four lines begin", [(k, KINDS[kind(s, k)]) for k in s.ends], [
        (4, "inside a later piece"), (7, "with an amount"), (9, "inside the first piece of an entry"),
        (11, "with an amount")])
    check("lines of three signs, nothing cut: where they begin", write(s, 3.2, 0.0, rng, even, 1e-9), [3, 7, 10])
    check("the same with whole entries moved", write(s, 3.2, 1.0, rng, even, 1e-9), [3, 5, 8, 11])
    check("both reckoned without a lot", [tuple(round(x, 6) for x in reckon(s, 3.2, q, even, 1e-9)) for q in (
        0.0, 1.0)], [(2.0, 0.0), (3.0, 2.0)])
    check("chance of two or more of three with a half each", chance(2, [0.5] * 3), 0.5)
    for q, want in ((0.0, CARELESS), (1.0, KEPT)):
        d = count(sides(made_up(q, 7)), rng, 999)
        check(f"a hundred made-up tablets, q = {q:.0f}", d["label"], want)
        check("its sentences, without a gap", re.findall(r"[{}]|\bnan\b", " ".join(texts(d, known).values())), [])
    return all(passed)


PINNED = ("analysis/r787_entry_and_line.py", "tests/test_r787_entry_and_line.py", "reports/r787/known_cases.json",
          "reports/r787/line_ends_to_check.tsv", "data/corpus_2026_12_25/linear_a_2026_12_25.json",
          "reports/r772/hands.tsv")


def sha(path: Path) -> str:
    """With line ends LF"""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def registered() -> None:
    """The one run on Linear A"""
    if any(os.environ.get(x) for x in ("LINA_ROOT", "LINA_R787_FOLDER")):
        raise SystemExit("R787: LINA_ROOT and LINA_R787_FOLDER are for trials elsewhere; nothing was counted.")
    if OUT_JSON.exists():
        raise SystemExit(f"R787: the one run has been made (reports/r787/{OUT_JSON.name}); nothing was counted.")
    if (begin := utc()) < NOT_BEFORE:
        raise SystemExit(f"R787: the registration promises that the run is not made before {NOT_BEFORE} UTC; nothing "
                         "was counted.")
    text = REGISTRATION.read_text("utf-8") if REGISTRATION.is_file() else ""
    want = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", text, re.M))
    if other := [f for f in PINNED if not (ROOT / f).is_file() or sha(ROOT / f) != want.get(f)]:
        raise SystemExit(f"R787: not the registered files: {', '.join(other)}; nothing was counted.")
    corpus, known = json.loads(CORPUS.read_text("utf-8")), json.loads(KNOWN_JSON.read_text("utf-8"))
    wrong = checked(corpus)
    if not selftest(say=lambda line: None):
        raise SystemExit("R787: the self-test failed; nothing was counted.")
    print(f"R787, the registered run: begin {begin} UTC", flush=True)
    d = {"round": "r787", "registered": True, "corpus_sha256": sha(CORPUS), "line_ends_checked_sha256": sha(CHECKED),
         "begin": begin, "wrong": wrong, **all_counts(corpus), "end": utc()}
    d |= texts(d["decides"], known)
    OUT_JSON.write_bytes(as_json(d).encode("utf-8"))
    OUT_RESULTS.write_bytes(("\n".join(results_lines(d, known)) + "\n").encode("utf-8"))
    print(OUT_RESULTS.read_text("utf-8"))
    print(f"R787, the registered run: end {d['end']} UTC", flush=True)


def main(argv: list) -> None:
    if argv == ["--selftest"]:
        raise SystemExit(0 if selftest() else "R787: the self-test failed")
    if argv[:1] == ["--known-case"] and {*argv[1:]} <= {*PARTS}:
        return known_case(argv[1:])
    if argv == ["--draw-line-ends"]:
        corpus = json.loads(CORPUS.read_text("utf-8"))
        rows = [(k, n, corpus[k]["imageRightsURL"], "; ".join(corpus[k]["facsimileImages"]), "", "")
                for k, n in draw_line_ends(corpus)]
        head = ("side", "line that ends there", "page", "drawing", "right or wrong", "what the edition has")
        FOLDER.mkdir(parents=True, exist_ok=True)
        CHECK.write_bytes("".join("\t".join(map(str, x)) + "\n" for x in (head, *rows)).encode("utf-8"))
        return print(f"written: reports/r787/{CHECK.name}")
    if argv != ["--registered"]:
        raise SystemExit(BAN)
    registered()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
