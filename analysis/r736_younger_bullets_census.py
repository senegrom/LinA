"""
R736 -- YOUNGER'S BULLETS: A CENSUS OF THE UNREAD AND LOST SIGNS YOUNGER COUNTS, AGAINST THE CURRENT CORPUS
==========================================================================================================

Why. Younger's commentary, the site's source, writes a bullet for three things: a word divider, an unread sign, and
(in brackets) a lost or illegible sign. R735's step G6 wrote the unread and lost signs that Younger prints in a word
in eight records (R735-04, -06 and -13: ZA 6a, GO 2r, IO Za 11, SY Za 12, SY Za 8, SY Za 1, ARKH 4a, IO Za 2), where
PR #14's final build writes them, recorded a ninth such place as an open variant (MI 2 .1), and left a census open:
would a pass over every one of Younger's pages find other places like GO 2r, IO Za 11, SY Za 12 and SY Za 8
(hyphenated bullets in material for which Younger is the only edition held), or like SY Za 1, ARKH 4a and IO Za 2
(Younger counts a sign where GORILA writes only the hyphen into the break)? R732's screening of "Younger's bullets
in 35 documents" was a sample of low confidence. This round is that census. It is post hoc and changes no data: it
reads the layer as R735 left it and reports.

What is read.
- Part 1, the site's copy of Younger's commentary: the 1,694 files commentary/*.html of lineara.xyz (each equal to
  its blob at upstream master 9c81beb; a local input, not committed). The copy is pretty-printed HTML: every tag
  stands on its own line, so the white space between inline elements is lost. The parser keeps two boundaries apart:
  a hard space (white space inside one text node, which Younger typed) and a soft boundary (two pieces of text
  separated by a tag: the copy cannot show whether a space stood there). A hyphen or a plus at a soft boundary
  joins, and so does a subscript. Pages with the same parsed content are one page (HT 62, HT 73 and HT 62+73).
- The current corpus (the layer as R735 left it) and, as the control, R734's layer (R710 with with_r735=False; its
  sha256 is checked).
- Part 2, Younger's own pages as the Wayback Machine holds them (HTtexts.html and misctexts.html; local inputs, not
  committed): the capture of 2019-04-16, whose bullets the site's copy holds (all but one), and the last capture
  with content, of 2023-12-08 (HTtexts) and 2023-11-03 (misctexts). The archive's index of the two pages, as fetched on
  2026-11-12, is a local input too: by it the page read as the last state is the last one on record (its content
  first captured on 2023-07-19 and 2023-08-05), and from 2024-02-24 on every capture is an error page. The pages
  are Windows-1252, but the later ones hold text that Younger pasted in UTF-8, bullets among it: decode_page()
  reads both, and the bullets are counted on the bytes as a check.

Classes of a bullet, by the form of the unit it stands in. A unit that fits two classes takes the first of: erased,
a bracket of bullets alone, plus, bracketed, hyphenated.
- A divider by its form: a bullet alone, set apart by spaces, also with a sentence's punctuation or as Younger's
  '<bullet>' (DIVIDER); a bullet set against a group with no hyphen (AGAINST_WORD); a bullet alone beside a break
  mark (AT_BREAK); a bullet that is all its cell holds (ALONE_IN_CELL). The form does not settle what such a bullet
  is. The whole text of KN Wb 51 is one bullet, which R734 reads as an unread sign, and the layer holds HT 28 b.6,
  MI 2 .4, KH 12 .2 and HT W 231 C as open variants of that kind. The census checks the last three kinds against
  the layer's divider tokens and adjudicates none of them. Where Younger is the only edition held, a bullet at a
  break may be an unread sign that the site wrote as a divider (PSI Za 2, KN 49, SY Za 11, the first bullet of
  SY Za 12): Younger's text cannot decide it, and the layer has the site's divider there with no note.
- The census's class: a bare bullet joined by a hyphen (HYPHENATED), a bullet or a run of bullets in brackets, in a
  group (BRACKETED) or alone (BRACKETED_ALONE), a bullet as an element of a complex sign (PLUS), a bullet between
  erasure brackets (ERASED), two or more bare bullets in a row, which cannot be dividers (IN_A_ROW), and what fits
  none of these (OTHER; the copy has none). These are the bullets that Younger counts as unread or lost signs, and
  with them a few lost or erased dividers that he writes the same way (HT 140 .2, HT 27 b.6, IO Za 2 .1,
  HT 123+124 a.8, two in ARKH 2's commentary).

Outcome of a group of the census's class, against a layer.
- WRITTEN: a token of the record holds the group's signs with [?] at each bullet; WRITTEN_SPLIT: adjacent tokens do.
  A '[?]' that a plus joins to a sign in a token is part of the sign's name, not a lost sign (the site names
  AB 100/102 'VIR+[?]' and AB 180 'HIDE+[?]' wherever they stand): see signs(). The match is by signs, not by line.
  Where a page prints a written group more often than its records hold a token for it, the round wants a note that
  it is one place printed twice (PRINTED_TWICE: three groups).
- Otherwise the row needs a reason from EXPLAINED: VARIANT (the layer records the place as an open variant),
  LINA_NOTATION (the same reading in the layer's notation: a lost element as '+[ ]', a sign label, another division
  into tokens, a lost divider as a divider token), LINA_RULE (not written by a recorded rule or decision),
  LEAD_NOTED (a lead that a round's note or a record's flag already holds), COMMENTARY (Younger's commentary or
  alternative, not the transcription), NOT_A_RECORD (a page or passage that is no record of the corpus). The first
  four state something about the layer and each has a check, which shows that the thing the reason points at is
  there (a variant at that locus, a token, a correction, a note, a flag); the last two stand on Younger's text.
- A row with neither is a CANDIDATE: an unread or lost sign that Younger counts and that the layer neither writes
  nor records. The round refuses to write a report if the current layer's candidates are not those of
  CANDIDATES_EXPECTED (five groups on three pages: CR Zg 3, KH 8 .3, MA 6 a.1, c.1 and c.2), and if the control
  fails.

The control. R735 dealt with nine places of the kind the census looks for: it wrote eight and recorded the ninth.
On R734's layer the census must find, as the candidates that are no candidates on the current layer, exactly those
nine; on the current layer the eight must be written and the ninth a VARIANT.

Part 2 does four things, all against Younger's own page of 2019 unless said otherwise. It compares the copy with it
bullet for bullet, entry by entry, bare bullets included (the copy holds that page's bullets, all but one).
It checks the census's rows against Younger's own spacing (the copy's soft boundaries against the spaces he typed).
It checks that every entry with a bullet token other than a bare bullet is a page of the copy with a bullet. And it
compares, entry by entry, those tokens between the page of 2019 and its last state, of 2023: what Younger changed
after the site copied the commentary. It does not re-read the later page as a whole.

Limits. Younger's text only: an illegible sign that only GORILA prints is not found here. Bullets only: Younger's
'vest.', his empty brackets (among them the '+[ ]' of R734's lead) and his question marks are other notations,
outside the census. Lone bullets are counted and partly checked against the layer's dividers, not adjudicated (see
the classes). 100 records are named by no page of the site's copy; names are matched as they stand, so some of the
100 have a page under another spelling (THE tablet 4 for THE tab. 4, 'KH Wa 1001,1002' for two records). The census
is of pages, not of records: every bullet character of the copy is classed, whatever its page names, and a page
with a bullet that names no record must appear in the census's rows. GORILA, CMS and the first editions were not
consulted: what GORILA prints is cited from earlier rounds. The control answers for hyphenated bullets alone. Part 2
compares bullets, not readings: what else Younger changed after 2019 is outside it.

Usage: r736_younger_bullets_census.py   (needs LINA_YOUNGER_COMMENTARY and LINA_R736_INPUTS; writes
reports/r736/younger_bullets_census.json and analysis/r736_younger_bullets_census_results.txt)
"""
from __future__ import annotations

import base64
import collections
import hashlib
import html
import importlib.util
import json
import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
COMMENTARY = Path(os.environ.get("LINA_YOUNGER_COMMENTARY", ROOT / "data" / "intake" / "local" / "r736" / "commentary"))
PAGES = Path(os.environ.get("LINA_R736_INPUTS", ROOT / "data" / "intake" / "local" / "r736")) / "younger_pages"
OUT_DIR = ROOT / "reports" / "r736"
OUT_JSON = OUT_DIR / "younger_bullets_census.json"
OUT_RESULTS = ROOT / "analysis" / "r736_younger_bullets_census_results.txt"

LAYER_SHA256 = "34cde29883b2af4f063eb5d15bcbbc86d068b679118332a19df74c5057e72d5c"       # the layer as R735 left it
PRE_R735_SHA256 = "9dfbc914ce0b50066af0bafc632fa6a460efdd43529872b961e8969ed7dd6f3c"    # R734's layer
COMMENTARY_FILES = 1694
# the site's copy at upstream master: see commentary_identity()
COMMENTARY_SHA256 = "58d0a1d623daa70fd33780e04122a8408f69c5b2cd4528c5357166094a25b434"
UPSTREAM_COMMIT = "9c81beb"
YOUNGER_PAGES = {     # file: (the Wayback Machine's capture of Younger's page, sha256 of the file as fetched)
    "HTtexts_wayback_2019.html": ("20190416193018",
                                  "1e8889eafea85d8e57d253b1e75d00b12f0dd37d625d8f3a3166bdf1331ea034"),
    "HTtexts_wayback_2023_last.html": ("20231208100907",
                                       "5768f1bddca5b81ee8e8e041bf9fda0af0a5a7be9b5e3ad9a1d3fc8e1b71df92"),
    "misctexts_wayback_2019.html": ("20190416192926",
                                    "ba3001d18a9bcde0136449f16638bc02e84574ed0892618bd1f54406dbd49cae"),
    "misctexts_wayback_2023_last.html": ("20231103092052",
                                         "aa07209ba7ab2a9c00548df44ebb1e1128fa0ceb973dee65b90891e4ae50340d"),
}
# the Wayback Machine's index of the two pages as asked on 2026-11-12, one line per capture (timestamp, status,
# digest, length; a status '-' is a revisit record: the content of an earlier capture, seen again): file -> sha256
YOUNGER_INDEX = {
    "cdx_HTtexts.txt": "18ef16f51b03c8bc320e9fa21c0d9436375c1488dbb3dfcc45e3fe540faa31cf",
    "cdx_misctexts.txt": "707aff8c97e54df7f6a1307240b1d3e0a6f70b15511eabaa83835537101223fd",
}

BULLET = "•"
SOFT = "¦"                 # the soft boundary inside a cell (a broken bar; Younger's pages hold none)
LOST = "[?]"
NL = "\n"
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
# Younger's names for signs the site labels otherwise
ALIAS = {"QIF": "*21F", "IB": "*28B", "VINA": "VIN", "VINUM": "VIN", "FIC": "NI", "*180": "HIDE"}
# the eight records whose unread or lost signs R735's step G6 wrote (R735-04, -06, -13), with the group Younger prints
CONTROL = {"ARKH4a": "PI-TI-NE-A-[?]", "GO2r": "[?]-SE", "IOZa11": "I-NA-I-DA-[?]", "IOZa2": "I-[?]-[?]",
           "SYZa1": "JA-[?]", "SYZa12": "A-[?]", "SYZa8": "JA-JA-[?]-[?]-[?]", "ZA6a": "I-SE-[?]"}
# R735's ninth place of the same kind, which it did not write but recorded: MI 2 .1's PU-[bullet][, an open variant
# since R735. On R734's layer it must be a candidate too, and a VARIANT on the current one. (record: page)
CONTROL_RECORDED = {"MI2": "MI2"}
# the pages with a candidate on the current layer, with the number of groups: the census's finds. All five are a lost
# element of a complex sign that Younger prints as '+[bullet]'.
# - CR Zg 3 (a sealstone, Hermitage 511, CMS XI 311): 'VINum+[bullet]/FIC', "doubtful signs"; the record writes VIN,
#   NI and VIN+RA, with the site's '≈' between them, and has no lost element, variant or note.
# - KH 8 .3 'VIR+[bullet][' and MA 6 a.1, c.1, c.2 '*180+[bullet]': the layer's tokens are VIR+[?] and HIDE+[?],
#   which are the site's names of AB 100/102 and AB 180 and stand as well where Younger prints the plain sign
#   (HT 68 .1; MA 6b, 6d). So the layer does not tell the lost element apart, and no variant, flag or note holds it.
# None is a new place: R709's cross-check against Younger lists the three pages.
CANDIDATES_EXPECTED: dict = {"CRZg3": 1, "KH8": 1, "MA6": 3}


# ------------------------------------------------------------------------------------------------ small helpers
def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------------------- Younger's pages (the site's copy)
INLINE = {"u", "b", "i", "font", "sub", "sup", "span", "em", "strong", "a", "small", "big", "tt", "s", "strike"}
BLOCK = {"p", "br", "dd", "dt", "dl", "li", "ul", "ol", "div", "center", "blockquote", "hr", "h1", "h2", "h3", "h4",
         "pre"}


class Page(HTMLParser):
    """A page as items: ("row", [cell, ...]) for a table row and ("prose", [text]) for a run of text outside the
    tables. Inside a cell or a run, a tag between two pieces of text leaves a soft boundary."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items: list = []
        self.row = None
        self.cell = None
        self.prose: list = []
        self.stack: list = []

    def _add(self, text: str) -> None:
        t = " ".join(text.split())
        if t:
            (self.cell if self.cell is not None else self.prose).append((t, "sub" in self.stack))

    @staticmethod
    def join(chunks: list) -> str:
        out = ""
        for i, (t, sub) in enumerate(chunks):
            if i == 0:
                out = t
            elif sub or chunks[i - 1][1]:
                out += t                                     # a subscript joins on both sides
            else:
                out += SOFT + t
        out = re.sub(SOFT + r"([-+])", r"\1", out)           # a hyphen or a plus at a soft boundary joins
        out = re.sub(r"([-+])" + SOFT, r"\1", out)
        return out.replace("[[" + SOFT, "[[").replace(SOFT + "]]", "]]")

    def _flush(self) -> None:
        if self.prose:
            t = self.join(self.prose)
            if t:
                self.items.append(("prose", [t]))
        self.prose = []

    def handle_starttag(self, tag, attrs):
        if tag in ("table", "tr"):
            self._flush()
            if tag == "tr":
                self.row = []
        elif tag in ("td", "th"):
            self.cell = []
        elif tag == "img":
            src = (dict(attrs).get("src") or "").lower()
            self._add("[[" if "openerase" in src else "]]" if "closeerase" in src else
                      "{img:" + src.rsplit("/", 1)[-1] + "}")
        elif tag in BLOCK and self.cell is None:
            self._flush()
        if tag in INLINE:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in INLINE and tag in self.stack:
            del self.stack[len(self.stack) - 1 - self.stack[::-1].index(tag)]
        if tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(self.join(self.cell))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.items.append(("row", self.row))
            self.row = None
        elif tag == "table" or (tag in BLOCK and self.cell is None):
            self._flush()

    def handle_data(self, data):
        self._add(data)

    def close(self):
        super().close()
        self._flush()


def parse_html(text: str) -> list:
    p = Page()
    p.feed(text)
    p.close()
    return p.items


def read_page(path: Path) -> str:
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252")


def parse_page(path: Path) -> list:
    return parse_html(read_page(path))


def page_name(stem: str) -> str:
    """The record name a file stands for: '_3f_' is '?', '_3c_' and '_3e_' the angle brackets, '[+]' a join."""
    return re.sub(r"_([0-9a-f]{2})_", lambda m: chr(int(m.group(1), 16)), stem).replace("[+]", "+")


def commentary_identity(folder: Path) -> dict:
    """The copy's identity: the lines 'record name of the file, tab, sha256 of the file', sorted, hashed. The record
    name, not the file name, so that a checkout whose file names keep '<', '>' and '?' gives the same value."""
    files = [p for p in folder.glob("*.html") if p.is_file()]
    lines = sorted(f"{page_name(p.stem)}\t{sha256_file(p)}\n" for p in files)
    return {"files": len(files), "sha256": hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()}


# pages with a bullet whose name is no record of the layer but whose text is a record's: THE tablet 5; the table of
# HT 116, which the site's copy holds as '16' (its page HT116 has the heading only); the second table of PH(?) 31,
# with Fontan-Tejeiro's corrections, which the copy holds as '2'; and Younger's HT We 1021, the layer's HT Wa 1021
PAGE_RECORDS = {"THEtablet5": ["THEtab.5"], "16": ["HT116a", "HT116b"], "2": ["PH(?)31a", "PH(?)31b"],
                "HTWe1021": ["HTWa1021"]}


def records_of(page: str, side: str, names: list) -> list:
    """The layer's records a page speaks of: the page's own name, the name with a side letter (the page of
    fragment HT 154 B is the record HT154b), or a join that holds the page's number (HT 62 and HT 73 for HT62+73).
    A row's side letter puts that side first."""
    if page in PAGE_RECORDS:
        return list(PAGE_RECORDS[page])
    cands = [n for n in names if n == page]
    cands += [n for n in names if n.startswith(page) and re.fullmatch(r"[a-z]{1,2}", n[len(page):]) and n not in cands]
    if not cands and page[-1:].isupper() and page[:-1] + page[-1].lower() in names:
        cands = [page[:-1] + page[-1].lower()]
    if not cands:
        m = re.match(r"^([A-Z]+)(.+)$", page)
        if m:
            pre, num = m.groups()
            for n in names:
                if "+" in n and n.startswith(pre) and num in re.split(r"\+", re.sub(r"[a-z]$", "", n[len(pre):])):
                    cands.append(n)
    if side:
        first = [n for n in cands if n.endswith(side[0])]
        cands = first + [n for n in cands if n not in first]
    return cands


def bullet_cells(items: list) -> list:
    return [c for _, cells in items for c in cells if BULLET in c]


def load_pages(folder: Path, names: list) -> dict:
    """The pages that hold a bullet, parsed. Pages with the same content are one page, named by the join's name if
    there is one (HT62+73 for HT 62 and HT 73), else by the first name that names a record, else by the first name.
    'characters' counts the bullet characters of each file as it stands, before any parsing."""
    files = sorted(folder.glob("*.html"))
    parsed = {page_name(p.stem): parse_page(p) for p in files}
    characters = {page_name(p.stem): read_page(p).count(BULLET) for p in files}
    with_bullet = {n: items for n, items in parsed.items() if bullet_cells(items)}
    groups: dict = collections.defaultdict(list)
    for name, items in with_bullet.items():
        groups[json.dumps(items, ensure_ascii=False)].append(name)
    pages, aliases = {}, collections.defaultdict(list)
    for members in groups.values():
        members = sorted(members)
        keep = ([m for m in members if "+" in m] or [m for m in members if records_of(m, "", names)] or members)[0]
        pages[keep] = with_bullet[keep]
        aliases[keep] += [m for m in members if m != keep]
    return {"pages": dict(sorted(pages.items())), "aliases": {k: sorted(v) for k, v in sorted(aliases.items()) if v},
            "all_names": sorted(parsed), "files": len(parsed), "files_with_a_bullet": len(with_bullet),
            "characters": characters}


ROW_LABEL = re.compile(r"^(?P<side>[a-zA-Z]{1,3})?\.?(?P<line>\d+[a-z]?(?:-\d+[a-z]?)?)\.?:?$")


def row_label(cell0: str):
    """Younger's line label ('.1', 'a.3', 'r04.', '.2-3', 'a.4-5'): (side, line) or None."""
    m = ROW_LABEL.match(cell0.replace(SOFT, "").replace(" ", ""))
    return ((m.group("side") or ""), m.group("line")) if m else None


# ----------------------------------------------------------------------------------------------------- the bullets
def prepare(cell: str) -> str:
    """A bracket that holds only bullets, spaces and a plus is one group: '[• • •]' counts three lost signs, and
    'GRA[+ • ]' is GRA with a lost element."""
    return re.sub(r"\[[" + BULLET + SOFT + r"+ ]+\]", lambda m: m.group(0).replace(" ", "").replace(SOFT, ""), cell)


def units_of(token: str) -> list:
    """A hard-space token as units. A piece between soft boundaries that is a bullet alone (with break marks at
    most) is a unit of its own, and so is a bracket of bullets; the other pieces between them stay one unit, soft
    boundaries kept, because a soft boundary inside a group may be only markup (QI|f-TU, *|34)."""
    units, cur = [], []
    for piece in token.split(SOFT):
        if piece and BULLET in piece and set(piece) <= set(BULLET + "[]"):
            if cur:
                units.append(SOFT.join(cur))
                cur = []
            units.append(piece)
        else:
            cur.append(piece)
    if cur:
        units.append(SOFT.join(cur))
    return [u for u in units if u]


def classify(unit: str) -> str:
    """The class of one unit that holds a bullet (see the module docstring). 'LONE' and 'AGAINST_WORD' are the
    dividers; census() tells a lone bullet beside a break from one between groups."""
    b = BULLET
    unit = unit.replace(SOFT, "")
    if "[[" in unit or "]]" in unit:
        return "ERASED"
    core = unit.strip(".,;:()<>")      # a sentence's punctuation, or Younger's '<bullet>', a divider that he supplies
    if b in core and set(core) <= set(b + "[]"):
        if re.fullmatch(r"\]?\[" + b + r"+\]\[?", core):
            return "BRACKETED_ALONE"
        return "LONE"
    if re.search(r"\+\[?" + b + r"|" + b + r"\]?\+", unit):
        return "PLUS"
    if re.search(r"\[" + b + r"+\]", unit):
        return "BRACKETED"
    if re.search(r"-\[?" + b + r"|" + b + r"\]?-", unit):
        return "HYPHENATED"
    if re.search(r"[A-Za-z0-9*]\]?" + b + r"|" + b + r"\[?[A-Za-z0-9*]", unit):
        return "AGAINST_WORD"
    return "OTHER"


# Two or more bare bullets in a row, with nothing between them but spaces or soft boundaries, cannot be dividers:
# they are unread signs written apart, and the census takes the run as one group (THE Zb 11's '.1: [three bullets]
# VIN+TE 120' is the copy's only one).
IN_A_ROW = re.compile(BULLET + "(?: " + BULLET + ")+")


def bare_runs(toks: list) -> dict:
    """The runs of bare bullets in a cell's hard-space tokens: {(token index, unit index): the run's length} for the
    first bullet of a run, and 0 for its other bullets."""
    seq = [(k, u, unit) for k, tok in enumerate(toks)
           for u, unit in enumerate(units_of(tok) if BULLET in tok else [tok])]
    out, i = {}, 0
    while i < len(seq):
        j = i
        while j < len(seq) and seq[j][2] == BULLET:
            j += 1
        if j - i >= 2:
            out[seq[i][:2]] = j - i
            for s in seq[i + 1:j]:
                out[s[:2]] = 0
        i = max(j, i + 1)
    return out


def unit_class(unit: str) -> str:
    """A row's class from its unit as the report holds it."""
    return "IN_A_ROW" if IN_A_ROW.fullmatch(unit) else classify(unit)


def unit_to_match(unit: str) -> str:
    """A row's unit as match() and groups_of() take it: bare bullets in a row are one group of unread signs."""
    return unit.replace(" ", "-") if IN_A_ROW.fullmatch(unit) else unit


def strip_dividers(unit: str) -> str:
    """A unit without the bullets that stand against a sign with no hyphen, plus or bracket: they are dividers."""
    b = BULLET
    unit = unit.replace(SOFT, "")
    out = re.sub(r"(?<=[A-Za-z0-9*])" + b + r"(?![-+\]])", "", unit)
    return re.sub(r"(?<![-+\[" + b + r"])" + b + r"(?=[A-Za-z*])", "", out)


SUBSCRIPTS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


def signs(text: str, alias: bool = False) -> list:
    """A group as signs: a bullet, a bracketed bullet and [?] are '[?]'; an empty bracket is '[ ]'; brackets, soft
    boundaries, question marks and Younger's '--' go; subscripts become digits; upper case.

    A '[?]' that a plus joins to a sign is no lost sign. It is part of a sign's name: the site names AB 100/102
    'VIR+[?]' and AB 180 'HIDE+[?]' wherever they stand, and writes 'QA2+[?]+PU' for A 510 (Younger's 'I+[?]' and
    'QA+[?]+PU' are of the same kind). It is left out, so that the name does not pass for a lost sign that is
    written. (A lost element of a complex sign is '+[ ]' in the layer.) A slash and a comma part alternatives and
    items: like an empty bracket they end a group."""
    t = text.replace(SOFT, "").translate(SUBSCRIPTS).replace("[[", "").replace("]]", "")
    t = t.replace("+" + LOST, "").replace(LOST + "+", "")
    t = t.replace(LOST, "\x00").replace(BULLET, "\x00")
    t = re.sub(r"\[\s*\]|[/,]", "\x01", t)
    t = re.sub(r"[\[\]<>{}()?!.;:̣]", "", t)
    out = []
    for part in re.split(r"[-+]", t):
        for piece in re.split(r"(\x00|\x01)", part):
            if piece == "\x00":
                out.append(LOST)
            elif piece == "\x01":
                out.append("[ ]")
            elif piece:
                out.append(ALIAS.get(piece.upper(), piece.upper()) if alias else piece.upper())
    return out


def groups_of(unit: str) -> list:
    """The unit's sign groups that hold a bullet. An empty bracket is a break, not a counted sign: it ends a group
    (']-KE-JU-MI[ ][•][' is KE-JU-MI, a break, and a lost sign)."""
    out, cur = [], []
    for s in signs(strip_dividers(unit), alias=True) + ["[ ]"]:
        if s == "[ ]":
            if LOST in cur:
                out.append(cur)
            cur = []
        else:
            cur.append(s)
    return out


def match(unit: str, recs: list, layer: dict) -> tuple:
    """(status, record, token or tokens) of a unit of the census's class against a layer: WRITTEN if a token of one
    record holds each of the unit's groups with [?] at every bullet, WRITTEN_SPLIT if adjacent tokens do, LACKS if a
    token holds the signs without the bullets, else OTHER (NO_RECORD if the page names no record)."""
    groups = groups_of(unit)
    for name in recs:
        toks = [t for t in layer[name]["transliteratedWords"] if t != NL]
        norm = [signs(t) for t in toks]
        found, split = [], False
        for g in groups:
            hit = next((t for t, n in zip(toks, norm) if n == g), None)
            if hit is None:
                for width in (2, 3):
                    hit = next((" ".join(toks[i:i + width]) for i in range(len(toks) - width + 1)
                                if sum(norm[i:i + width], []) == g), None)
                    if hit is not None:
                        split = True
                        break
            if hit is None:
                break
            found.append(hit)
        if groups and len(found) == len(groups):
            return ("WRITTEN_SPLIT" if split else "WRITTEN"), name, " | ".join(found)
    for name in recs:
        toks = [t for t in layer[name]["transliteratedWords"] if t != NL]
        for g in groups:
            bare = [s for s in g if s != LOST]
            hit = next((t for t in toks if bare and signs(t) == bare), None)
            if hit is not None:
                return "LACKS", name, hit
    return ("NO_RECORD", "", "") if not recs else ("OTHER", recs[0], "")


def multiplicities(rows: list, layer: dict) -> list:
    """Written rows whose group a page prints more often than the page's records hold a token (or adjacent tokens)
    for. match() takes the first token that holds a group, so of two places with the same signs, one written and
    one not, both would pass as written: this lists the groups where that could be."""
    need: collections.Counter = collections.Counter()
    for r in rows:
        if r["outcome"] in ("WRITTEN", "WRITTEN_SPLIT"):
            for g in groups_of(unit_to_match(r["unit"])):
                need[(r["page"], tuple(r["records"]), tuple(g))] += 1
    out = []
    for (page, recs, g), n in sorted(need.items()):
        have = 0
        for name in recs:
            toks = [t for t in layer[name]["transliteratedWords"] if t != NL]
            norm = [signs(t) for t in toks]
            have += sum(x == list(g) for x in norm)
            have += sum(sum(norm[i:i + w], []) == list(g) for w in (2, 3) for i in range(len(toks) - w + 1))
        if n > have:
            out.append({"page": page, "group": "-".join(g), "printed": n, "tokens": have})
    return out


def _is_group(text: str) -> bool:
    """A sign group, not one of Younger's remarks (vest., vacat, retrograde:, placename)."""
    return bool(re.search(r"[A-Z0-9*]", text)) and not re.search(r"[a-z]{3,}", text)


def divider_beside(prev: str, nxt: str, recs: list, layer: dict, transcription: bool = True):
    """For a bullet that is a divider by its form: True if the layer holds a divider token beside the group Younger
    sets it against (after the group before the bullet, or before the group after it); False if a group stands
    beside the bullet and the layer has no divider there. A group is tried whole and as its piece nearest the bullet
    (a soft boundary can part two groups: TE|FIC); a lost element that the layer's token marks with '+[ ]' does not
    count against the match.

    With no group beside the bullet the answer cannot be tied to the place. In a transcription it is 'EDGE' if a
    record of the page holds a divider at a line's edge or beside a token that is only damage marks: the layer has
    such a divider, which is all this says. Otherwise, and in Younger's commentary, it is None."""
    checked = None
    for group, after in ((prev, True), (nxt, False)):
        pieces = [p for p in group.split(SOFT) if p]
        tries = [group.replace(SOFT, "")] + ([pieces[-1 if after else 0]] if len(pieces) > 1 else [])
        wants = []
        for t in tries:
            if _is_group(t):
                w = [s for s in signs(strip_dividers(t), alias=True) if s != "[ ]"]
                if w and not all(s == LOST for s in w) and w not in wants:
                    wants.append(w)
        if not wants:
            continue
        checked = False if checked is None else checked
        for name in recs:
            toks = list(layer[name]["transliteratedWords"])
            for i, t in enumerate(toks):
                if t == NL:
                    continue
                n = signs(t)
                loose = [s for s in n if s not in (LOST, "[ ]")]
                if any(n == w or ("+" in t and loose == w) or (after and n[-len(w):] == w and LOST in n)
                       for w in wants):
                    j = i + 1 if after else i - 1
                    while 0 <= j < len(toks) and toks[j] == NL:          # a divider at a line's end or start
                        j += 1 if after else -1
                    if 0 <= j < len(toks) and toks[j] == DIVIDER:
                        return True
    if checked is None and transcription:
        for name in recs:
            toks = list(layer[name]["transliteratedWords"])
            for i, t in enumerate(toks):
                if t == DIVIDER:
                    left = toks[i - 1] if i else NL
                    right = toks[i + 1] if i + 1 < len(toks) else NL
                    if left == NL or right == NL or set(left) <= {LACUNA} or set(right) <= {LACUNA}:
                        return "EDGE"
    return checked


REMARKS = re.compile(r"\b(vest|vacat|mutila|supra|infra|sigillum)\b")


def is_transcription(kind: str, cell: str) -> bool:
    """A table row is a transcription. Running text is one unless it holds a word of Younger's own (four or more
    lower-case letters in a row, his few Latin remarks on the object aside): then it is his commentary."""
    return kind == "row" or not re.search(r"[a-z]{4,}", REMARKS.sub("", cell))


# ------------------------------------------------------------------------------------------------- the explanations
# Each entry explains the rows it matches (page, and a substring of the unit or of its cell). An entry that states
# something about the layer has a 'check', tested against the layer the row is judged on:
#   ("variant", record, locus, quote) -- an open variant of the record whose locus holds 'locus' holds the quote;
#   ("token", record, token)          -- the record holds the token;
#   ("tokens", record, [t1, t2])      -- the record holds the tokens one after the other;
#   ("correction", record, step)      -- the record carries a correction of that step of R710's build;
#   ("r734_lead", record)             -- R734's note 'leads (R734)' names the record;
#   ("flag", record, quote)           -- a flag of the record holds the quote.
# These are existence checks: they show that the thing a reason points at is there, not that the reason is right.
# COMMENTARY and NOT_A_RECORD stand on Younger's text alone and have no check.
V, N, R, LEAD, C, X = "VARIANT", "LINA_NOTATION", "LINA_RULE", "LEAD_NOTED", "COMMENTARY", "NOT_A_RECORD"
_LOST_ELEMENT = ("a lost element of a complex sign: the layer's token writes it as '+[ ]', its notation for an element "
                 "that the editions print as lost (the site's own token here)")
_GAP = ("Younger's estimate of the signs lost in the gap between the two fragments. GORILA IV 5 prints an open gap, "
        "and the layer writes two broken fragments side by side with no gap token (R730-07, step G2)")
_LOST_DIVIDER = "a bracketed bullet between two groups: a lost divider, which the layer writes as a divider token"
EXPLAINED: list = [
    {"page": "APZa2", "unit": "[" + BULLET * 6 + "]", "code": R, "why": _GAP,
     "check": ("tokens", "APZa2", ["I-PI-NA-MA[", "]I-KU-PA₃-NA-TU-NA-TE["])},
    {"page": "APZa2", "unit": "[" + BULLET * 3 + "]-QA", "code": R, "why": _GAP,
     "check": ("tokens", "APZa2", ["I-NA-JA-RE-TA[", "]QA"])},
    {"page": "ARKH2", "kind": "prose", "unit": "[" + BULLET + "]", "code": C,
     "why": "Younger's commentary ('.3-4: probably ZU-*301-SE-DE [" + BULLET + "] QIf-*118': a divider that he "
            "supplies); the transcription row has no bullet"},
    {"page": "HT122", "kind": "prose", "unit": "PA[-I-TO", "code": C,
     "why": "Younger's conjecture for a.2-3 in the commentary ('PA[-I-TO 1 " + BULLET + "]-DI 1': a numeral 1 and the "
            "remains of a sign before DI). His rows print PA-[" + BULLET * 2 + "][ and ]-DI, and the layer writes "
            "PA-[?]-[?] and ]DI"},
    {"page": "HT123+124", "unit": "*308[[" + BULLET + "]]", "code": V,
     "why": "an erased divider after *308 (Younger's erasure brackets around a bullet): the layer writes the divider "
            "and records the erasure as an open variant (R731)",
     "check": ("variant", "HT123+124a", "line .8", "*308[[" + BULLET + "]]")},
    {"page": "HT128", "unit": "GRA[+" + BULLET + "]", "code": LEAD,
     "why": "a lost ligatured element where GORILA V files a damaged simple sign (V 274, ']120['); the layer's plain "
            "GRA follows GORILA, and R734's note 'leads (R734)' holds the difference for a census of Younger's '+[ ]'",
     "check": ("r734_lead", "HT128a")},
    {"page": "HT135", "kind": "prose", "unit": "][" + BULLET + "]-*34-TA-NE[", "code": C,
     "why": "Younger's alternative ('b.1 or:'); the row's ][" + BULLET * 2 + "]-TA-NE[ is written"},
    {"page": "HT140", "kind": "prose", "unit": "[" + BULLET + "]-SI", "code": C,
     "why": "Younger's commentary on .2, on the reading that his second table gives"},
    {"page": "HT140", "kind": "row", "unit": "[" + BULLET + "]-SI-*118", "code": V,
     "why": "Younger's own reading of .2, a lost first sign where GORILA I 237 and V 271 read *86: the layer's open "
            "variant (R731)",
     "check": ("variant", "HT140", "line .2", "[?]-SI-*118")},
    {"page": "HT140", "kind": "row", "unit": "[" + BULLET + "]", "cell": "U-*34-SI [" + BULLET + "]", "code": N,
     "why": _LOST_DIVIDER + " after U-*34-SI[ (the table that follows GORILA)",
     "check": ("tokens", "HT140", ["U-*34-SI[", DIVIDER])},
    {"page": "HT27", "unit": "[" + BULLET + "]", "cell": "VINa", "code": N,
     "why": _LOST_DIVIDER + " between VIN and GRA at b.6; GORILA I 51 prints nothing there, which the layer holds as "
            "an open variant (R730)",
     "check": ("variant", "HT27b", "line .6", "VIN | DIVIDER | GRA")},
    {"page": "HT34", "kind": "row", "unit": "E+[" + BULLET + "]", "code": N, "why": _LOST_ELEMENT,
     "check": ("token", "HT34", "E+[ ]")},
    {"page": "HT34", "kind": "prose", "unit": "E+[" + BULLET + "]", "code": C,
     "why": "Younger's commentary on .7, which cites row .3's E+[" + BULLET + "] (the copy holds the paragraph twice)"},
    {"page": "HT39", "unit": "KU+[" + BULLET + "]", "code": N, "why": _LOST_ELEMENT,
     "check": ("token", "HT39", "KU+[ ]")},
    {"page": "HT39", "unit": "DU+[" + BULLET + "]", "code": N, "why": _LOST_ELEMENT,
     "check": ("token", "HT39", "DU+[ ]")},
    {"page": "HT42+59", "unit": "OLE+[" + BULLET + "]", "code": V,
     "why": "a lost element after OLE at .3: the layer writes OLE and records the place as an open variant (R734: "
            "GORILA V 72's apparatus suggests OLE+KI, underdotted and with a question mark, against GORILA I 81's "
            "]OLE[ and Younger's OLE+[" + BULLET + "])",
     "check": ("variant", "HT42+59", "line .3", "OLE+[" + BULLET + "]")},
    {"page": "HT44", "kind": "prose", "unit": "OLE+" + BULLET, "code": C,
     "why": "Younger's commentary ('b.2: probably OLE+" + BULLET + " ]5')"},
    {"page": "HT60", "unit": "MI+JA+[" + BULLET + "]", "code": N, "why": _LOST_ELEMENT,
     "check": ("token", "HT60", "MI+JA+[ ]")},
    {"page": "IOZa2", "unit": "[" + BULLET + "]", "cell": "U-NA-KA-NA-]SI [" + BULLET + "]", "code": N,
     "why": _LOST_DIVIDER + " after U-NA-KA-NA-]SI[ (the divider that Younger supposes on side d: his note on "
            "line 1)",
     "check": ("tokens", "IOZa2", ["U-NA-KA-NA-]SI[", DIVIDER])},
    {"page": "KH37", "unit": "*304+[" + BULLET + "]", "code": N, "why": _LOST_ELEMENT,
     "check": ("token", "KH37", "*304+[ ]")},
    {"page": "KH99", "unit": "[[" + BULLET + "]]", "code": R,
     "why": "an erased sign after PA-RI-DE: the layer removes erased text (R732-07, step G4); PR #14's optional "
            "commit 24 writes it as a token of its own",
     "check": ("correction", "KH99", "G4")},
    {"page": "KHZb98", "kind": "prose", "unit": "I-" + BULLET + "-WA-JA", "code": N,
     "why": "Owens's reading of KN Ze 44, quoted on Younger's KH Zb 98 page: the record KN Ze 44 writes I-[?]-WA-JA "
            "(with the flag attribution_disputed)",
     "check": ("token", "KNZe44", "I-[?]-WA-JA")},
    {"page": "KN1", "kind": "prose", "unit": "A-DU-[" + BULLET * 2 + "]", "code": C,
     "why": "a cross-reference to TY 3a.3 in the commentary on KN 1b"},
    {"page": "MA10", "unit": "*414VAS+[" + BULLET + "]", "code": N, "why": _LOST_ELEMENT,
     "check": ("token", "MA10d", "*414+[ ]")},
    {"page": "MI2", "unit": "PU-" + BULLET + "[", "code": V,
     "why": "one unread sign after PU: GORILA V 57 prints PU[ and leaves the trace to its apparatus, so the layer "
            "keeps the break and records Younger's sign as an open variant (R735)",
     "check": ("variant", "MI2", "line .1", "PU-" + BULLET + "[")},
    {"page": "PH(?)31", "unit": BULLET + "]+NE", "code": V,
     "why": "a lost element before NE at a.3: the layer writes ]NE and records the complex sign with a lost element "
            "as an open variant (R731-04: NE+[ ] in GORILA, [ ]+NE in Younger)",
     "check": ("variant", "PH(?)31a", "line .3", "[ ]+NE (Younger)")},
    {"page": "2", "unit": BULLET + "]+NE", "code": V,
     "why": "the same place in the second table of PH(?) 31 (the copy's page '2'): the layer's open variant (R731-04)",
     "check": ("variant", "PH(?)31a", "line .3", "[ ]+NE (Younger)")},
    {"page": "PH3", "unit": "MA+[" + BULLET + "]", "code": N,
     "why": "the layer labels the complex sign by its number, *556, as Younger's braces give it (MA+[" + BULLET +
            "] {*556})",
     "check": ("token", "PH3a", "*556")},
    {"page": "PH8", "unit": "*318+[" + BULLET + "][", "code": N, "why": _LOST_ELEMENT,
     "check": ("token", "PH8b", "*318+[ ]")},
    {"page": "PKZa11", "kind": "prose", "unit": "A-DI-KI-TE-TE-[" + BULLET, "code": N,
     "why": "Younger's two lost signs span the corner of faces a and b ('...-TE-[" + BULLET + "' and '" + BULLET +
            "]-RE'): the layer writes both in one token",
     "check": ("token", "PKZa11", "A-DI-KI-TE-TE-[?]-[?]-RE")},
    {"page": "PKZa11", "kind": "prose", "unit": BULLET + "]-RE", "code": N,
     "why": "Younger's two lost signs span the corner of faces a and b ('...-TE-[" + BULLET + "' and '" + BULLET +
            "]-RE'): the layer writes both in one token",
     "check": ("token", "PKZa11", "A-DI-KI-TE-TE-[?]-[?]-RE")},
    {"page": "PKZa15", "unit": "]-" + BULLET, "code": V,
     "why": "an unread sign hanging on the break before JA: GORILA IV 41 prints a divider there and only its "
            "apparatus has a trace of a sign, so the layer keeps the break and records the place as an open variant "
            "(R732)",
     "check": ("variant", "PKZa15", "token 0", "]-" + BULLET)},
    {"page": "SYZa3", "unit": BULLET + "-" + BULLET + "-" + BULLET, "code": V,
     "why": "three unread signs before SE-KA-NA-SI, on the second fragment, which GORILA V 66-67 does not have "
            "(ArchEph 2008, not held): the layer records Younger's reading as an open variant (R732) and does not "
            "write it",
     "younger_alone": True,
     "check": ("variant", "SYZa3", "between tokens 1 and 2", "]" + BULLET + "-" + BULLET + "-" + BULLET)},
    {"page": "SYZa3", "unit": "[" + BULLET + "]", "code": V,
     "why": "a lost sign between SI and TE, on the second fragment (Younger alone): the layer's open variant (R732)",
     "younger_alone": True,
     "check": ("variant", "SYZa3", "between tokens 1 and 2", "[" + BULLET + "] TE")},
    {"page": "TY2", "unit": "*309b+[" + BULLET + "]+KI+PU", "code": N,
     "why": "the layer writes the lost sign, in a group apart from the vase sign ([?]-KI-PU and *309B; R732); "
            "Younger's ligature is the open variant",
     "check": ("token", "TY2", "[?]-KI-PU")},
    {"page": "TY2", "unit": "*309c+DA-[" + BULLET + "]-JU", "code": N,
     "why": "the layer writes the lost sign, in a group apart from the vase sign (DA-[?]-JU and *309C; R732); "
            "Younger's ligature is the open variant",
     "check": ("token", "TY2", "DA-[?]-JU")},
    {"page": "THEZb11", "unit": BULLET + " " + BULLET + " " + BULLET, "code": LEAD,
     "why": "three unread signs before VIN+TE 120, on a page that names no record of the layer: R734's flag "
            "concordance_uncertain on THE Zb 13 quotes the line and weighs, for and against, whether Younger's "
            "THE Zb 11 describes that pithos",
     "check": ("flag", "THEZb13", BULLET + " " + BULLET + " " + BULLET + " VIN+TE 120")},
    {"page": "TY3", "kind": "prose", "unit": "A-DU-[" + BULLET + "]-", "code": C,
     "why": "Younger's three alternatives for a.3 in the commentary; the row's A-DU-[" + BULLET * 2 + "] is written"},
    {"page": "TypesofSupports", "code": X, "why": "a topical page that quotes AP Za 2 (see APZa2)"},
    {"page": "Problem:SUS+SI[(b.4)andSUS+SI+RE(a.3)", "code": X,
     "why": "a topical page on PH(?) 31 (see PH(?)31)"},
]


def check_holds(chk, layer: dict, r734_leads: list) -> bool:
    """One check of a reason or of a note, on a layer (see the comment above EXPLAINED)."""
    if chk is None:
        return True
    rec = layer.get(chk[1], {})
    if chk[0] == "variant":
        assert chk[2], "a variant check names the variant's locus"
        return any(chk[2] in v.get("locus", "") and chk[3] in json.dumps(v, ensure_ascii=False)
                   for v in rec.get("r710", {}).get("open_variants", []))
    if chk[0] == "token":
        return chk[2] in rec.get("transliteratedWords", [])
    if chk[0] == "tokens":
        toks, want = list(rec.get("transliteratedWords", [])), list(chk[2])
        return any(toks[i:i + len(want)] == want for i in range(len(toks) - len(want) + 1))
    if chk[0] == "correction":
        return chk[2] in rec.get("r710", {}).get("corrections", [])
    if chk[0] == "r734_lead":
        return chk[1] in r734_leads
    if chk[0] == "flag":
        return any(chk[2] in f for f in rec.get("r710", {}).get("flags", []))
    raise AssertionError(f"unknown check {chk[0]}")


def explain(row: dict, layer: dict, r734_leads: list):
    """(code, reason, Younger the only edition held) for a row that is not written, or None. The entry's check must
    hold on the layer."""
    for e in EXPLAINED:
        if e["page"] != row["page"] or (e.get("unit") and e["unit"] not in row["unit"]) or \
                (e.get("cell") and e["cell"] not in row["cell"].replace(SOFT, "")) or \
                (e.get("kind") and e["kind"] != row["kind"]) or \
                (e.get("label") and not row["label"].startswith(e["label"])):
            continue
        if check_holds(e.get("check"), layer, r734_leads):
            return e["code"], e["why"], bool(e.get("younger_alone"))
    return None


# ------------------------------------------------------------------------------------------------------ the census
def context(toks: list, k: int, span: int = 60) -> str:
    """A cell around its token k: the whole cell if it is short, else the token with up to `span` characters on each
    side, an ellipsis marking a cut. The report quotes Younger's text only as far as a bullet needs: the commentary
    is his, and neither the site's copy nor his pages are committed."""
    cell = " ".join(toks)
    if len(cell) <= 2 * span:
        return cell
    start = sum(len(t) + 1 for t in toks[:k])
    a, b = max(0, start - span), min(len(cell), start + len(toks[k]) + span)
    return ("…" if a else "") + cell[a:b] + ("…" if b < len(cell) else "")


SIDE_LABEL = re.compile(r"^[a-z]?\.?\d*[a-z]?:")          # 'a:', '.1:', 'b.2:' before a line of running text


def census(pages: dict, layer: dict, r734_leads: list) -> dict:
    """Every bullet of every page, classed; the rows of the census's class with their outcome against the layer; and
    the bullets that are dividers by their form and that can be checked, each with what the layer has beside it."""
    names = list(layer)
    counts: collections.Counter = collections.Counter()
    rows, dividers, pages_with = [], [], set()
    for page, items in pages.items():
        for kind, cells in items:
            label = row_label(cells[0]) if kind == "row" and cells else None
            for ci, cell0 in enumerate(cells):
                if BULLET not in cell0:
                    continue
                pages_with.add(page)
                cell = prepare(cell0)
                toks = cell.split(" ")
                runs = bare_runs(toks)
                plain = cell.replace(SOFT, "")
                transcription = is_transcription(kind, plain)
                # a bullet that is all its cell holds (in running text: all that follows the side or line label)
                alone = SIDE_LABEL.sub("", plain).strip() == BULLET
                for k, tok in enumerate(toks):
                    if BULLET not in tok:
                        continue
                    units = units_of(tok)
                    recs = records_of(page, label[0] if label else "", names)
                    base = {"page": page, "kind": kind, "label": cells[0] if label else ""}
                    near = context(toks, k)
                    for u, unit in enumerate(units):
                        if BULLET not in unit:
                            continue
                        if (k, u) in runs:
                            if not runs[(k, u)]:             # counted with the first bullet of its run
                                continue
                            n = runs[(k, u)]
                            unit, cls = " ".join([BULLET] * n), "IN_A_ROW"
                        else:
                            cls = classify(unit)
                            n = unit.count(BULLET)
                        prev_u = units[u - 1] if u else (toks[k - 1] if k else "")
                        next_u = units[u + 1] if u + 1 < len(units) else (toks[k + 1] if k + 1 < len(toks) else "")
                        if cls == "AGAINST_WORD":
                            # the bullets stand inside the unit, against its groups: each is judged by the group
                            # before it and the group after it
                            parts = unit.split(BULLET)
                            counts[cls] += n
                            for i in range(len(parts) - 1):
                                seen = divider_beside(parts[i], parts[i + 1], recs, layer, transcription)
                                dividers.append({**base, "class": cls, "unit": unit.replace(SOFT, ""), "cell": near,
                                                 "before": parts[i], "after": parts[i + 1],
                                                 "transcription": transcription, "records": recs,
                                                 "divider_in_layer": seen})
                            continue
                        if cls == "LONE":
                            marks = {"]", "[", "]["}
                            if alone:
                                # the groups beside it are those of the row's cells before and after it
                                cls = "ALONE_IN_CELL"
                                first = 1 if label else 0
                                before = next((prepare(c) for c in reversed(cells[first:ci]) if c.strip()), "")
                                after = next((prepare(c) for c in cells[ci + 1:] if c.strip()), "")
                            else:
                                beside_break = ("[" in unit or "]" in unit or prev_u.replace(SOFT, "") in marks
                                                or next_u.replace(SOFT, "") in marks)
                                cls = "AT_BREAK" if beside_break else ("AGAINST_WORD" if len(units) > 1 else "DIVIDER")
                                before = "" if prev_u.replace(SOFT, "") in marks else prev_u
                                after = "" if next_u.replace(SOFT, "") in marks else next_u
                            counts[cls] += n
                            if cls != "DIVIDER":
                                seen = divider_beside(before, after, recs, layer, transcription)
                                dividers.append({**base, "class": cls, "unit": unit, "cell": near, "before": before,
                                                 "after": after, "transcription": transcription, "records": recs,
                                                 "divider_in_layer": seen})
                            continue
                        counts[cls] += n
                        status, rec, ltok = match(unit_to_match(unit), recs, layer)
                        written = status in ("WRITTEN", "WRITTEN_SPLIT")
                        row = {**base, "class": cls, "bullets": n, "unit": unit.replace(SOFT, ""),
                               "signs": " | ".join("-".join(g) for g in groups_of(unit_to_match(unit))),
                               "cell": near, "records": recs, "record": rec, "layer_token": ltok if written else ""}
                        if written:
                            row["outcome"], row["why"] = status, ""
                        else:
                            got = explain(row, layer, r734_leads)
                            row["outcome"], row["why"] = got[:2] if got else ("CANDIDATE", "")
                            if got and got[2]:
                                row["younger_alone"] = True
                            row["match"] = status
                        rows.append(row)
    return {"rows": rows, "dividers": dividers, "counts": dict(sorted(counts.items())),
            "pages_with_a_bullet": len(pages_with)}


# Bullets that are dividers by their form and for which the layer shows no divider token: a group stands beside the
# bullet and the layer has no divider there, or no group stands beside it and the page is commentary or its records
# hold no divider at an edge. Each needs a note here: (page, a substring of the unit or of the cell, the note, a
# check of the note on the layer, as for EXPLAINED, or None).
DIVIDER_NOTES = [
    ("APZa2", "placename]",
     "Younger's commentary, not a place of the transcription: his own order of the two fragments, in which a divider "
     "stands before KU-PA3-NA-TU-NA-TE (the transcription and the layer read ]I-KU-PA3-NA-TU-NA-TE[ there)", None),
    ("HT154N", "]" + BULLET + "[",
     "the bullet stands under the heading HT W 231 C, which the copy holds on HT 154 N's page (in Younger's page of "
     "2019 the heading has no <DT>). The record HTW231c holds the divider between two damage marks, and its open "
     "variant the reading as an unread sign (R731)",
     ("variant", "HTW231c", "token 1", "unread sign")),
    ("HT28", "",
     "a bullet that is all the logogram column holds at b.6, beside the fraction E: the layer writes the fraction "
     "alone and holds the bullet as an open variant, an unread logogram or a mark (R731)",
     ("variant", "HT28b", "line .6", "unread logogram")),
    ("HT93", "PA3" + BULLET,
     "Younger's 'GRA PA3' is the layer's complex sign GRA+PA3; the divider after it is in the layer",
     ("tokens", "HT93a", ["GRA+PA3", DIVIDER])),
    ("KH12", "I+[?]",
     "dividers before and after *516 that the layer does not write: its open variant, which adds that a bare bullet "
     "can also stand for an unread sign (R731)",
     ("variant", "KH12", "line .2", BULLET + " I+[?] {*516} " + BULLET)),
    ("KNWb51", "",
     "the whole text of Younger's KN Wb 51 is one bullet: an unread sign, not a divider. The record is a duplicate "
     "that R734 emptied; KN Wa 51, the same nodule, writes the sign as [?] (R734's open variant)",
     ("variant", "KNWa51", "token 0", "Younger 'a: " + BULLET + "'")),
    ("MI2", "]" + SOFT + BULLET + SOFT + "[",
     "an underlined bullet between two breaks at .4, where GORILA V 57 reads KA: the layer's open variant, an unread "
     "sign (R731)",
     ("variant", "MI2", "line .4", "unread sign between breaks")),
    ("POZc1", "retrograde:",
     "the bullet follows the group after Younger's remark 'retrograde:'; the divider after ...-*325 is in the layer",
     ("tokens", "POZc1", ["RI-QE-TI-A-SA-SA-RA-*325", DIVIDER])),
    ("Problem:SUS+SI[(b.4)andSUS+SI+RE(a.3)", "", "a topical page, no record", None),
    ("TypesofSupports", "", "a topical page, no record", None),
]
# Written groups that a page prints more often than its records hold a token for (see multiplicities()): each must
# be one place printed twice, named here. (page, group): where the page prints it
PRINTED_TWICE = {
    ("HT31", "[?]-TI-SA"): "row .1 and Younger's commentary on .1",
    ("KNZa10", "DA-WA-[?]-DU-WA-TO"): "line .b and Younger's continuous text of .a-.b",
    ("KNZc7", "WI-PI-[?]"): "the text and Younger's remark on it (JGY)",
}
# Part 2: entries of Younger's page of 2019 with a bullet token other than a bare bullet and no page of that name
# among the census's pages (entry: where the census has it)
COVERAGE_NOTES = {
    "HT W 231C": "the site's copy holds this entry's text on its page HT 154 N, a page of the census",
    "KN Wa 40": "the site's copy has this entry as KN 49, a page of the census (Younger's page of 2023 names it so "
                "too)",
}
# Part 2: entries of Younger's page of 2019 whose number of bullets is not that of the copy's page of the same name
# (see copy_against_2019()). (entry: what the difference is)
COPY_2019_NOTES = {
    "Types of Supports": "the heading opens both of Younger's pages, with no bullet under it; the copy's page of "
                         "this name is the block of misctexts and runs on into the lines of AP Za 1 and AP Za 2, "
                         "which it so holds twice (17 bullets)",
    "HT 34": "the copy holds the commentary on .7 twice (one bullet more)",
    "HT 116": "the copy holds HT 116's table as its page '16' (three bullets); its page HT 116 has the heading only",
    "HT 154N": "the copy's page also holds the entry HT W 231 C, with its bullet",
    "HT W 231C": "the copy holds this entry on its page HT 154 N",
    "HT Zd 155": "the copy's page also holds the notes to HT Zd 155-157, with their bullet",
    "Notes to HT Zd 155-157:": "the copy holds these notes on its page HT Zd 155",
    "AP Za 2": "the copy holds Younger's two lines on the order of the fragments twice (four bullets more)",
    "KN Wa 40": "the copy has this entry as its page KN 49",
    "2": "the copy holds the second table of PH(?) 31 as its page '2'",
    "PH(?) 31": "the copy's page holds the first table only; the second is its page '2'",
    "SKO Zc 1": "the copy lacks the two lines of the transcription (fragment 1: ']vest. " + BULLET +
                " NA-TU-*301-NE['), and with them one divider: the one bullet of Younger's page of 2019 that the "
                "copy does not hold. The layer has the divider",
}
# Part 2: pages of the copy with a bullet that no entry of Younger's page of 2019 names and that repeat no other page
COPY_PAGE_NOTES = {
    "16": "HT 116's table (see HT 116)",
    "KN49": "Younger's entry KN Wa 40 of 2019 (see KN Wa 40)",
}
# Part 2: entries of Younger's page of 2019 whose bullet groups of the census's class are not the groups of the
# census's rows for the page of that name (see rows_against_2019()). (entry: what the difference is)
ROWS_2019_NOTES = {
    "Types of Supports": "the heading opens both of Younger's pages, with no bullet under it; the copy's page of "
                         "this name runs on into the lines of AP Za 1 and AP Za 2, which follow the heading in "
                         "misctexts (the census's rows there are NOT_A_RECORD)",
    "2": "the copy holds the second table of PH(?) 31 as its page '2'; Younger's entry of that name is a seal's "
         "(see PH(?) 31)",
    "PH(?) 31": "Younger's entry holds both tables of PH(?) 31; the copy's page holds the first, and its page '2' the "
                "second",
    "HT 34": "the copy holds Younger's commentary on .7 twice, and with it the group",
    "HT 97": "in the commentary Younger writes the group, a space and the numeral 3; a tag hides the space in the "
             "copy, and the census joins the numeral to the group (WRITTEN_SPLIT; the same place as row a.6)",
    "HT 122": "Younger's conjecture in the commentary, 'PA[-I-TO 1 " + BULLET + "]-DI 1', with spaces that the "
              "copy's tags hide: one unit in the census (COMMENTARY either way)",
    "HT 140": "in the commentary a tag hides the space after the group, and the census joins the next word to it "
              "(COMMENTARY either way)",
    "AP Za 2": "Younger sets the bracket of six bullets against I-KU-PA3-NA-TU-NA-TE with no space; a tag parts them "
               "in the copy, and the census takes the bracket alone (the class differs, the outcome LINA_RULE does "
               "not)",
    "KAM Zb 1": "Younger writes NU-RO, a space and three hyphenated bullets; a tag hides the space in the copy, and "
                "the census joins them (WRITTEN_SPLIT, where Younger's spacing gives a group of its own, WRITTEN)",
    "SY Za 3": "Younger's run has no space at three joints where the copy has a tag: one token in Younger's page, "
               "two rows in the census (see sy_za_3)",
}
# Part 2: what each difference between Younger's page of 2019 and its last state, of 2023, is (entry: note)
REVISION_NOTES: dict = {
    "IO Za 2": "A changed reading. Younger now reads the second sign of line .2's last word as DA, doubtful "
               "(underlined), as GORILA V 19 does, with one unread sign after it: I-DA-" + BULLET + "[ where the "
               "page of 2019 and the site's copy have I-" + BULLET + "-" + BULLET + "[. The layer writes I-[?]-[?] "
               "(R735-13, on the site's copy) and holds GORILA's I-DA[ as an open variant; with the later reading "
               "both editions give I, DA and a third sign position.",
    "PE Zb 7": "A changed reading, with a new bullet. In 2019 the text is ']-A' and 'JA-WA-PI 1', with the remark "
               "that the number 1 is a tall vertical stroke, perhaps too tall to be a number. The last state has "
               "'.a: ]-A' and '.b: JA-WA-VIR (100/102) [" + BULLET + "]', and its remark speaks of the last sign of "
               "line b ('a small arc at its base might refer to sign *60, RA?') and still of 'the PI'. By position "
               "VIR stands for PI and a lost or illegible sign for the numeral; Younger does not say so, and the "
               "edition he cites (Hallager 2008, 359) was not consulted. The layer writes ]A and JA-WA-PI 1, and the "
               "record has no variant.",
    "HT 93": "Commentary only. A new paragraph on the lists of side a restates the group of row a.6-7 as 'O-TI-" +
             BULLET + "'; the row itself, O-TI-[" + BULLET + "], and the layer's O-TI-[?] are unchanged.",
    "KN Wc 43": "Renamed: the entry is KN Wy 43 in 2023 ('formerly KN Wc 43'), with the same bracketed bullet on "
                "side b; KN Wc 43 is a cross-reference there.",
    "KN Wy 43": "The same entry under its new name (see KN Wc 43).",
    "KN Wa 40": "Renamed: the entry is KN 49 in 2023 (once classed as a nodule and given the number 40 by mistake: "
                "Del Freo and Zurbach 2011), with the same lone bullet after the break; the layer's record is KN49.",
    "KN 49 tablet?": "The same entry under its new name (see KN Wa 40).",
    "PE Zg 6": "Renamed: the entry is PE 6 in 2023 ('folded half, page tablet'; Del Freo and Zurbach 2011, p. 91; "
               "Hallager 2012), under a heading with no <DT>. The text is the same, I-NA-[" + BULLET + "]-TE and "
               "TA-NA-MA-JE, now with a divider after each word. The layer's record PEZg6 writes I-NA-[?]-TE and "
               "TA-NA-MA-JE with no divider.",
    "PE 6": "The same entry under its new name (see PE Zg 6).",
    "PH 2": "Commentary only. The alternative of 2019 on .1 ('1 or " + BULLET + "': a numeral or a divider) is "
            "gone; Younger now weighs the numeral 1, GORILA's reading, against an up-stroke of the line's last sign. "
            "The layer writes the numeral 1.",
    "PSI Za 2": "Renamed PSE Zb 2 in 2023 (a pithos rim), with the same lone bullet before the break.",
    "PSE Zb 2": "The same entry under its new name (see PSI Za 2).",
    "THE tablet 5": "Renamed 'THE page? tablet 5' in 2023, with the same lone bullet after the break.",
    "THE page? tablet 5": "The same entry under its new name (see THE tablet 5).",
}
# Part 2: the entries that only one state has and whose bullets are bare, so that REVISION_NOTES has no note for
# them (entry: what it is)
UNMATCHED_NOTES = {
    "KN Zb <27>": "Renamed 'KN Zb 27;' in 2023, with the same divider (DI-NA-U, a divider, VINa 17).",
    "KN Zb 27;": "The same entry under its new name (see KN Zb <27>).",
    "PO Zc 1": "Renamed POR Zc 1 in 2023, with the same divider.",
    "POR Zc 1": "The same entry under its new name (see PO Zc 1).",
    "PK Za 27": "An entry that Younger added (Knappett et al. 2017): 'a-b:] " + BULLET + " JA-SA-SA-RA-ME " + BULLET +
                " U-NA-KA-[', with two dividers. The layer's record PKZa27, which links its own edition, has no "
                "divider token.",
}
# Part 2: the matched entries whose number of bullets differs for another reason than a difference noted above:
# bare bullets, which that comparison leaves out (entry: what changed)
BULLET_COUNT_NOTES = {
    "HT 123+124": "the divider after *188-DU at b.3 is gone from the main table; the entry's second table keeps "
                  "it, and the layer has it (*188-DU, a divider, 10)",
    "HT 96": "a new sentence of the commentary quotes ZA Zb 3 with its divider",
    "HT Wc 3004": "new commentary on SU-NI-KA, with three dividers in the readings it weighs",
    "IO Za 16": "the continuous text of .a-.b, which restated the two lines with their dividers, gave way to a "
                "remark on *123",
}


def divider_note(d: dict, layer: dict, r734_leads: list):
    """The note of a divider that the layer does not show, if its check holds on the layer."""
    for page, sub, note, chk in DIVIDER_NOTES:
        if d["page"] == page and (sub in d["unit"] or sub in d["cell"]) and check_holds(chk, layer, r734_leads):
            return note
    return None


def summary(result: dict) -> dict:
    rows = result["rows"]
    by = collections.Counter((r["class"], r["outcome"]) for r in rows)
    out = collections.Counter(r["outcome"] for r in rows)
    div = result["dividers"]
    return {
        "bullets": sum(result["counts"].values()),
        "bullets_by_class": result["counts"],
        "pages_with_a_bullet": result["pages_with_a_bullet"],
        "groups_in_class": len(rows),
        "bullets_in_class": sum(r["bullets"] for r in rows),
        "pages_in_class": len({r["page"] for r in rows}),
        "by_outcome": dict(sorted(out.items())),
        # where a group stands: in a row of one of Younger's tables, or in running text, which holds the
        # transcriptions of the texts that have no table as well as his commentary
        "groups_by_kind": dict(sorted(collections.Counter(r["kind"] for r in rows).items())),
        # set by hand in EXPLAINED, from R732's variant: the second fragment of SY Za 3
        "not_written_where_younger_is_the_only_edition_held": sorted({r["page"] for r in rows
                                                                      if r.get("younger_alone")}),
        "by_class_and_outcome": {f"{c} / {o}": n for (c, o), n in sorted(by.items())},
        "candidates": [{k: r[k] for k in ("page", "label", "class", "unit", "records", "cell")}
                       for r in rows if r["outcome"] == "CANDIDATE"],
        "dividers_checked": {
            "bullets": len(div),
            "divider_token_beside_the_group": sum(d["divider_in_layer"] is True for d in div),
            "no_group_beside_the_bullet_and_a_divider_at_an_edge_of_the_record":
                sum(d["divider_in_layer"] == "EDGE" for d in div),
            "a_group_beside_the_bullet_and_no_divider_token": sum(d["divider_in_layer"] is False for d in div),
            "no_group_beside_the_bullet_and_no_such_divider": sum(d["divider_in_layer"] is None for d in div)},
    }


# ---------------------------------------------------------------------------- part 2: Younger's page, 2019 and 2023
def decode_page(raw: bytes) -> str:
    """Younger's page as text. The pages are Windows-1252, but text that Younger pasted into the later ones is UTF-8
    (a bullet as the bytes e2 80 a2, where the rest of the page writes '&#149;'). Within a run of bytes above 0x7f, a
    well-formed UTF-8 sequence is read as UTF-8 and any other byte as Windows-1252."""
    out, pos = [], 0
    for m in re.finditer(rb"[\x80-\xff]+", raw):
        out.append(raw[pos:m.start()].decode("ascii"))
        run, i = m.group(0), 0
        while i < len(run):
            first = run[i]
            width = 2 if 0xc2 <= first <= 0xdf else 3 if 0xe0 <= first <= 0xef else 4 if 0xf0 <= first <= 0xf4 else 1
            try:
                if width == 1:
                    raise UnicodeDecodeError("utf-8", run, i, i + 1, "no lead byte")
                out.append(run[i:i + width].decode("utf-8"))
                i += width
            except UnicodeDecodeError:
                out.append(run[i:i + 1].decode("cp1252", "replace"))
                i += 1
        pos = m.end()
    out.append(raw[pos:].decode("ascii"))
    return "".join(out)


def bullet_bytes(raw: bytes) -> int:
    """The bullets of a page counted on its bytes, in every spelling a page may use (Younger's pages have '&#149;',
    the same without its semicolon, '&#8226;' and, in the later ones, the UTF-8 bytes): a check of decode_page() and
    of the entries read, made on the file itself."""
    return len(re.findall(rb"&#149(?![0-9])|&#8226(?![0-9])|&bull;?|&#[xX]2022;?|\x95|\xe2\x80\xa2", raw))


def entries(path: Path) -> dict:
    """Younger's page (a file as the Wayback Machine holds it) as entries: see decode_page() and entries_of()."""
    return entries_of(decode_page(path.read_bytes()))


# An entry begins at a bold name after <DT> (with a font tag, <menu> or an opening square bracket between them), or
# at a bold name of a text (a site code, a support class W. or Z. or a number) that follows <P> or <BR> with no <DT>:
# Younger's pages give some entries no <DT> (HT W 231 B to F, HT Zf 163 to 169 and MY Zg 1 in 2019, PE 6 in 2023).
# The tags are matched without regard to case; the name of a text is not (a bold 'see 12' is no heading).
HEADING = re.compile(
    r"(?s)(?i:<DT>)\s*(?:(?i:<font[^>]*>)\s*|(?i:<menu>)\s*|\[\s*)*(?i:<B>)(?P<dt>.*?)(?i:</B>)"
    r"|(?i:<P>|<BR>)\s*(?i:<B>)(?P<bare>\s*[A-Z]{2,5}(?:\s*\(\?\))?\s+(?:(?:W[a-z]?|Z[a-z])\s+\S|\d)[^<]*?)"
    r"(?i:</B>)")


def entries_of(text: str) -> dict:
    """Younger's page as entries (name -> text): inline tags join, other tags separate, white space collapsed. A
    table cell's end is a bar of its own, so that bullets in two cells are not bullets in a row. A tag begins with a
    letter, a slash or an exclamation mark: Younger's '<bullet>' (a supplied divider) and '<29>' are text, as a
    browser shows them. The two erasure images are double brackets. Character references are resolved after the
    tags are taken out. A second entry of the same name is kept as 'name (2)' (PK Zb ? heads two objects)."""
    tag = r"</?[A-Za-z!][^>]*>"
    inline = r"(?i)</?(?:" + "|".join(sorted(INLINE, key=len, reverse=True)) + r")\b[^>]*>"
    heads = list(HEADING.finditer(text))
    out: dict = {}
    for m, nxt in zip(heads, heads[1:] + [None]):
        name = " ".join(html.unescape(re.sub(tag, "", m.group("dt") or m.group("bare") or "")).split())
        body = text[m.end():nxt.start() if nxt else len(text)]
        body = re.sub(r"(?is)<img[^>]*?openerase[^>]*>", "[[", body)                # Younger's erasure brackets
        body = re.sub(r"(?is)<img[^>]*?closeerase[^>]*>", "]]", body)
        body = re.sub(inline, "", body)
        body = re.sub(r"(?i)<t[dh](?=[\s>])", " | <td", body)
        k = 1
        while (name if k == 1 else f"{name} ({k})") in out:
            k += 1
        out[name if k == 1 else f"{name} ({k})"] = " ".join(html.unescape(re.sub(tag, " ", body)).split())
    return out


def entries_2019(folder: Path) -> list:
    """The entries of Younger's two pages of 2019 as (page, name, text), for the checks against the copy. A name that
    both pages have is one entry there, since the copy has one page for a name: the heading 'Types of Supports'
    opens both pages, and the copy's page of that name is the block of misctexts."""
    out: dict = {}
    for page in ("HTtexts", "misctexts"):
        for name, body in entries(folder / f"{page}_wayback_2019.html").items():
            if name in out:
                out[name] = (out[name][0] + "+" + page, out[name][1] + " | " + body)
            else:
                out[name] = (page, body)
    return [(page, name, body) for name, (page, body) in out.items()]


def sign_bullets(body: str) -> list:
    """The bullet tokens of an entry other than a bare bullet (a divider between two groups): every token that
    holds a bullet and something else (a bracket of bullets closed up as in prepare(): '[ * * * ]-QA' is one token),
    and two or more bare bullets in a row inside one table cell (one token)."""
    found = re.findall(r"(?<!\S)" + IN_A_ROW.pattern + r"(?!\S)|\S*" + BULLET + r"\S*", prepare(body))
    return [t for t in found if t != BULLET]


def entry_key(name: str) -> str:
    """Entries are matched by the first number of their name: Younger's later page names ten tablets by their
    joins (HT 128+134 for HT 128)."""
    return re.sub(r"\s+", "", re.split(r"\+|\[\+\]", name)[0]).rstrip(",;:")


def _entry_page(name: str) -> str:
    return re.sub(r"[,;:]+$", "", name.replace("[+]", "+").replace(" ", "")).upper()


def coverage(folder: Path, census_pages: list, aliases: dict) -> dict:
    """A completeness check of the site's copy: every entry of Younger's page of 2019 that holds a bullet token other
    than a bare bullet must be a page of the copy that holds a bullet (the census classes every bullet of those),
    under its own name, as a page that repeats another, or with a note in COVERAGE_NOTES."""
    have = {_entry_page(p) for p in census_pages} | {_entry_page(a) for al in aliases.values() for a in al}
    tokens, missing = 0, []
    for _, name, body in entries_2019(folder):
        toks = sign_bullets(body)
        tokens += len(toks)
        if toks and _entry_page(name) not in have:
            missing.append({"entry": name, "bullets": toks, "note": COVERAGE_NOTES.get(name)})
    return {"bullet_tokens_other_than_a_bare_bullet": tokens,
            "entries_not_on_a_census_page": [e["entry"] for e in missing], "noted": missing}


def copy_against_2019(folder: Path, chars: dict, aliases: dict) -> dict:
    """The copy's bullets against those of Younger's page of 2019, entry by entry, bare bullets included. The number
    of bullet characters of each entry must be that of the copy's page of the same name, or the entry needs a note
    in COPY_2019_NOTES; a page of the copy with a bullet that no entry names needs one in COPY_PAGE_NOTES, unless it
    repeats another page. The listed differences must add up to the copy's surplus over the page: so the copy
    holds that page's bullets, all but the one that the notes name."""
    by_key: dict = {}
    for name in chars:
        by_key.setdefault(_entry_page(name), name)
    repeats = {a for al in aliases.values() for a in al}
    total, seen, differ = 0, set(), []
    for where, name, body in entries_2019(folder):
        n = body.count(BULLET)
        total += n
        page = by_key.get(_entry_page(name))
        have = None if page is None else chars[page]
        if page is not None:
            seen.add(page)
        if have != n and (n or have):
            differ.append({"page": where, "entry": name, "bullets_2019": n, "bullets_in_the_copy": have,
                           "note": COPY_2019_NOTES.get(name)})
    unnamed = [{"page": p, "bullets": c, "note": COPY_PAGE_NOTES.get(p)}
               for p, c in sorted(chars.items()) if c and p not in seen and p not in repeats]
    copy_total, repeated = sum(chars.values()), sum(chars[a] for a in repeats)
    # the listed differences are all there is: they add up to the difference of the totals
    listed = (sum((e["bullets_in_the_copy"] or 0) - e["bullets_2019"] for e in differ)
              + sum(e["bullets"] for e in unnamed))
    if copy_total - repeated - total != listed:
        raise SystemExit(f"the copy against the page of 2019: {copy_total} - {repeated} - {total} is not {listed}")
    return {"bullets_2019": total, "bullets_in_the_copy": copy_total, "in_pages_that_repeat_another": repeated,
            "entries_that_differ": differ, "pages_with_a_bullet_that_no_entry_names": unnamed}


def class_tokens(body: str) -> list:
    """The tokens of an entry of Younger's page that hold a bullet of the census's class: every token with a bullet
    (a bracket of bullets closed up, two or more bare bullets in a row as one token) but the dividers, which are a
    lone bullet with break marks at most and a bullet set against a group."""
    found = re.findall(r"(?<!\S)" + IN_A_ROW.pattern + r"(?!\S)|\S*" + BULLET + r"\S*", prepare(body))
    return [t for t in found if unit_class(t) not in ("LONE", "AGAINST_WORD")]


def rows_against_2019(folder: Path, rows: list) -> dict:
    """The census's rows against Younger's own spacing. The site's copy has lost the white space between inline
    elements, and the census reads it with soft boundaries; Younger's page of 2019, whose bullets the copy holds,
    has the spaces. For each entry of that page, the sign groups of its bullet tokens of the census's class must be
    the groups of the census's rows for the page of that name, or the entry needs a note in ROWS_2019_NOTES. A page
    of the census with a row and no entry of its name would go unchecked: there must be none."""
    mine: dict = collections.defaultdict(collections.Counter)
    for r in rows:
        for g in r["signs"].split(" | "):
            if g:
                mine[_entry_page(r["page"])][g] += 1
    agree, differ, seen = 0, [], set()
    for where, name, body in entries_2019(folder):
        seen.add(_entry_page(name))
        theirs: collections.Counter = collections.Counter()
        for tok in class_tokens(body):
            for g in groups_of(unit_to_match(tok)):
                theirs["-".join(g)] += 1
        ours = mine.get(_entry_page(name), collections.Counter())
        if theirs == ours:
            agree += bool(theirs)
        else:
            differ.append({"page": where, "entry": name,
                           "younger_only": sorted((theirs - ours).elements()),
                           "census_only": sorted((ours - theirs).elements()),
                           "note": ROWS_2019_NOTES.get(name)})
    return {"entries_that_agree": agree, "entries_that_differ": differ,
            "census_pages_with_a_row_and_no_entry": sorted(p for p in mine if p not in seen)}


def archive_index(folder: Path) -> dict:
    """What the Wayback Machine's index says of the two pages. Each file read is the capture it is pinned as: its
    SHA-1 is the index's digest for that capture. The file read as the last state is the last capture with content,
    and every later capture is that content seen again or, from the first error page on, an error page."""
    out = {}
    for page in ("HTtexts", "misctexts"):
        name = f"cdx_{page}.txt"
        if sha256_file(folder / name) != YOUNGER_INDEX[name]:
            raise SystemExit(f"the archive's index of {page}.html is not the pinned file: {folder / name}")
        rows = [ln.split() for ln in (folder / name).read_text(encoding="ascii").splitlines() if ln.strip()]
        by_time = {r[0]: r for r in rows}
        for f in (f"{page}_wayback_2019.html", f"{page}_wayback_2023_last.html"):
            digest = base64.b32encode(hashlib.sha1((folder / f).read_bytes()).digest()).decode("ascii")
            row = by_time.get(YOUNGER_PAGES[f][0])
            if row is None or row[1] != "200" or row[2] != digest:
                raise SystemExit(f"{f} is not the capture that the index lists: {row}, {digest}")
        last = [r for r in rows if r[1] == "200"][-1]
        same = [r[0] for r in rows if r[2] == last[2]]
        later = [r for r in rows if r[0] > last[0]]
        error_pages = {r[2] for r in rows if r[1] == "404"}
        first_error = next((r[0] for r in later if r[1] == "404"), None)
        if last[0] != YOUNGER_PAGES[f"{page}_wayback_2023_last.html"][0] or first_error is None or \
                not all(r[1] == "404" or (r[1] == "-" and r[2] in (error_pages | {last[2]})) for r in later) or \
                any(r[2] == last[2] for r in later if r[0] >= first_error):
            raise SystemExit(f"the index of {page}.html does not bear out the last state: {last}")
        since = [r[2] for r in rows if r[0] >= YOUNGER_PAGES[f"{page}_wayback_2019.html"][0] and r[1] == "200"]
        # a row is one capture: status 200 (the page, stored), '-' (a revisit: the same content seen again, stored
        # once) or 404 (an error page)
        out[page] = {"index_rows": len(rows), "rows_with_status_200": sum(r[1] == "200" for r in rows),
                     "last_capture_with_content": last[0], "its_content_first_captured": same[0],
                     "its_content_last_seen": same[-1], "first_error_page_after_it": first_error,
                     "last_row": rows[-1][0],
                     "contents_from_the_capture_of_2019_on": len(dict.fromkeys(since))}
    return out


def revisions(folder: Path) -> dict:
    got = {f: sha256_file(folder / f) for f in sorted(YOUNGER_PAGES)}
    if got != {f: digest for f, (_, digest) in sorted(YOUNGER_PAGES.items())}:
        raise SystemExit(f"Younger's archived pages are not the pinned files: {got}")
    out = {"captures": {f: cap for f, (cap, _) in sorted(YOUNGER_PAGES.items())},
           "archive_index": archive_index(folder), "pages": {}}
    # SY Za 3: the site's copy cannot show whether spaces part the bullets, SE-KA-NA-SI, the bracketed bullet and TE
    # (soft boundaries). Younger's own page settles it: no space and no hyphen stands at any of the three joints.
    run_raw = "]&#149;-&#149;-&#149;<U>SE</U>-KA-NA-<U>SI</U>[&#149;]<U>TE</U>["
    out["sy_za_3"] = {"run": run_raw.replace("&#149;", BULLET).replace("<U>", "").replace("</U>", ""),
                      "in_2019": run_raw in decode_page((folder / "misctexts_wayback_2019.html").read_bytes()),
                      "in_2023": run_raw in decode_page((folder / "misctexts_wayback_2023_last.html").read_bytes())}
    for page in ("HTtexts", "misctexts"):
        old, new = entries(folder / f"{page}_wayback_2019.html"), entries(folder / f"{page}_wayback_2023_last.html")
        for f, got_entries in ((f"{page}_wayback_2019.html", old), (f"{page}_wayback_2023_last.html", new)):
            raw = (folder / f).read_bytes()
            whole = html.unescape(decode_page(raw)).count(BULLET)
            # every bullet of the file's bytes is read as one, and none stands outside the entries read
            if not bullet_bytes(raw) == whole == sum(v.count(BULLET) for v in got_entries.values()):
                raise SystemExit(f"{f}: {bullet_bytes(raw)} bullets in the bytes, {whole} in the text, and "
                                 f"{sum(v.count(BULLET) for v in got_entries.values())} in the entries")
        ka: dict = {}
        kb: dict = {}
        for state, got_entries, keyed in (("2019", old, ka), ("2023", new, kb)):
            for name, body in got_entries.items():
                if state == "2023" and "q.v." in body[:12]:         # a cross-reference, not an entry
                    left_out = body
                elif entry_key(name) in keyed:                      # a second entry of the same key
                    left_out = body
                else:
                    keyed[entry_key(name)] = (name, body)
                    continue
                if BULLET in left_out:
                    raise SystemExit(f"{page} {state}: the entry {name!r} is left out of the comparison with a bullet")
        changed = []
        for k in sorted(set(ka) & set(kb)):
            a, b = sign_bullets(ka[k][1]), sign_bullets(kb[k][1])
            if a != b:
                changed.append({"entry_2019": ka[k][0], "entry_2023": kb[k][0],
                                "gone": [t for t in a if t not in b], "new": [t for t in b if t not in a],
                                "note": REVISION_NOTES.get(ka[k][0])})
        out["pages"][page] = {
            "entries_2019": len(old), "entries_2023": len(new), "matched": len(set(ka) & set(kb)),
            "bullets_2019": sum(v.count(BULLET) for v in old.values()),
            "bullets_2023": sum(v.count(BULLET) for v in new.values()),
            "renamed": sorted(f"{ka[k][0]} -> {kb[k][0]}" for k in set(ka) & set(kb) if ka[k][0] != kb[k][0]),
            "changed": changed,
            "only_2019": [{"entry": ka[k][0], "bullets": sign_bullets(ka[k][1]), "note": REVISION_NOTES.get(ka[k][0])}
                          for k in sorted(set(ka) - set(kb)) if sign_bullets(ka[k][1])],
            "only_2023": [{"entry": kb[k][0], "bullets": sign_bullets(kb[k][1]), "note": REVISION_NOTES.get(kb[k][0])}
                          for k in sorted(set(kb) - set(ka)) if sign_bullets(kb[k][1])],
            # every entry that only one state has and that holds a bullet, bare bullets counted too
            "bullets_of_names_only_2019": [
                {"entry": ka[k][0], "bullets": ka[k][1].count(BULLET),
                 "note": REVISION_NOTES.get(ka[k][0]) or UNMATCHED_NOTES.get(ka[k][0])}
                for k in sorted(set(ka) - set(kb)) if BULLET in ka[k][1]],
            "bullets_of_names_only_2023": [
                {"entry": kb[k][0], "bullets": kb[k][1].count(BULLET),
                 "note": REVISION_NOTES.get(kb[k][0]) or UNMATCHED_NOTES.get(kb[k][0])}
                for k in sorted(set(kb) - set(ka)) if BULLET in kb[k][1]],
            # the matched entries whose number of bullets differs, bare bullets (dividers) counted too: the comparison
            # above leaves bare bullets out. With the bullets of the entries that only one state has, below, these
            # add up to the difference of the two totals (checked at the end of the loop).
            "bullet_counts_changed": [
                {"entry_2019": ka[k][0], "bullets_2019": ka[k][1].count(BULLET), "bullets_2023": kb[k][1].count(BULLET),
                 "note": BULLET_COUNT_NOTES.get(ka[k][0]) or (
                     "its tokens differ (see 'changed')" if any(c["entry_2019"] == ka[k][0] for c in changed)
                     else None)}
                for k in sorted(set(ka) & set(kb)) if ka[k][1].count(BULLET) != kb[k][1].count(BULLET)],
            # the names that only one state has, whatever they hold: renames, joins, entries added or dropped. Not
            # adjudicated; 'only_2019' and 'only_2023' above are those of them with a bullet other than a bare one
            "names_only_2019": sorted(ka[k][0] for k in set(ka) - set(kb)),
            "names_only_2023": sorted(kb[k][0] for k in set(kb) - set(ka))}
        p = out["pages"][page]
        # the listed differences are all there is: they add up to the difference of the two totals
        listed = (sum(c["bullets_2023"] - c["bullets_2019"] for c in p["bullet_counts_changed"])
                  + sum(c["bullets"] for c in p["bullets_of_names_only_2023"])
                  - sum(c["bullets"] for c in p["bullets_of_names_only_2019"]))
        if p["bullets_2023"] - p["bullets_2019"] != listed:
            raise SystemExit(f"{page}: {p['bullets_2019']} -> {p['bullets_2023']} bullets, the listed differences "
                             f"add up to {listed}")
    return out


# ------------------------------------------------------------------------------------------------------------ main
def layers() -> dict:
    """R734's layer (R710 without R735) and the layer as R735 left it, both as R710 builds them."""
    sys.path.insert(0, str(ROOT / "analysis"))
    r710 = _load("r710_for_r736", "analysis/r710_current_corpus.py")
    return {"pre_r735": r710.build(with_r735=False)[1], "current": r710.build()[1]}


def r734_lead_records() -> list:
    notes = json.loads((ROOT / "reports" / "r734" / "corrigenda_duplicates_errata.json").read_text(encoding="utf-8"))
    return notes["notes"]["leads (R734)"]["records"]


def control(pre: dict, cur: dict) -> dict:
    """R735's nine places. The eight records of R735-04, -06 and -13 must be candidates on R734's layer and written
    on the current one; MI 2 .1, which R735 recorded as an open variant, must be a candidate on R734's layer and a
    VARIANT on the current one; and nothing else may be a candidate on R734's layer only."""
    def candidates(result):
        return sorted({r["record"] or (r["records"][0] if r["records"] else r["page"])
                       for r in result["rows"] if r["outcome"] == "CANDIDATE"})
    cand_pre, cand_cur = candidates(pre), candidates(cur)
    only_pre = sorted(set(cand_pre) - set(cand_cur))
    written = sorted(k for k, tok in CONTROL.items()
                     if any(r["record"] == k and r["outcome"] == "WRITTEN" and signs(r["layer_token"]) == signs(tok)
                            for r in cur["rows"]))
    recorded = sorted(k for k, page in CONTROL_RECORDED.items()
                      if any(r["page"] == page and r["outcome"] == "VARIANT" for r in cur["rows"])
                      and not any(r["page"] == page and r["outcome"] == "VARIANT" for r in pre["rows"]))
    return {"expected_written": sorted(CONTROL), "expected_recorded": sorted(CONTROL_RECORDED),
            "candidates_on_r734_layer": cand_pre, "candidates_on_the_current_layer": cand_cur,
            "candidates_on_r734_layer_only": only_pre, "written_on_the_current_layer": written,
            "recorded_as_a_variant_on_the_current_layer": recorded,
            "holds": (only_pre == sorted(set(CONTROL) | set(CONTROL_RECORDED)) and written == sorted(CONTROL)
                      and recorded == sorted(CONTROL_RECORDED))}


def run(commentary: Path, pages_folder: Path) -> dict:
    """The whole round as a report (nothing is written). Raises SystemExit if an input is not the pinned one, if
    the control fails, if the current layer has a candidate that CANDIDATES_EXPECTED does not name, or if a divider
    the layer does not bear out or a difference of part 2 has no note."""
    if not commentary.is_dir():
        raise SystemExit(f"R736 needs the site's copy of Younger's commentary (LINA_YOUNGER_COMMENTARY): {commentary}")
    ident = commentary_identity(commentary)
    if (ident["files"], ident["sha256"]) != (COMMENTARY_FILES, COMMENTARY_SHA256):
        raise SystemExit(f"the commentary copy is not the pinned one: {ident}")
    if text_sha(CURRENT) != LAYER_SHA256:
        raise SystemExit("the current corpus is not the layer as R735 left it: R736's census describes that layer")
    lay = layers()
    committed = json.loads(CURRENT.read_text(encoding="utf-8"))
    if lay["current"] != committed:
        raise SystemExit("R710's build() is not the committed current corpus")
    # R734's layer as R710 writes a layer to its file: the control runs on the layer that R735 found
    pre_text = json.dumps(lay["pre_r735"], ensure_ascii=False, indent=0) + "\n"
    if hashlib.sha256(pre_text.encode("utf-8")).hexdigest() != PRE_R735_SHA256:
        raise SystemExit("R710's build(with_r735=False) is not R734's layer")
    names = list(committed)
    loaded = load_pages(commentary, names)
    leads = r734_lead_records()
    res = {name: census(loaded["pages"], layer, leads) for name, layer in lay.items()}
    ctl = control(res["pre_r735"], res["current"])
    cur = summary(res["current"])
    if not ctl["holds"]:
        raise SystemExit(f"the control fails: {ctl}")
    if dict(collections.Counter(c["page"] for c in cur["candidates"])) != CANDIDATES_EXPECTED:
        raise SystemExit(f"candidates on the current layer: {cur['candidates']}")
    # a divider that the layer shows (beside the group, or at an edge of the record) needs no note; any other does
    dividers = [{**d, "note": None if d["divider_in_layer"] in (True, "EDGE") else divider_note(d, committed, leads)}
                for d in res["current"]["dividers"]]
    open_dividers = [d for d in dividers if d["divider_in_layer"] not in (True, "EDGE")]
    if any(d["note"] is None for d in open_dividers):
        raise SystemExit(f"a divider without a note: {[d for d in open_dividers if d['note'] is None][:3]}")
    unused = [n[0] for n in DIVIDER_NOTES if not any(d["note"] == n[2] for d in open_dividers)]
    if unused:
        raise SystemExit(f"notes on dividers that explain nothing: {unused}")
    for c in cur["candidates"]:
        c["layer_tokens"] = {n: list(committed[n]["transliteratedWords"]) for n in c["records"]}
    twice = [{**t, "note": PRINTED_TWICE.get((t["page"], t["group"]))}
             for t in multiplicities(res["current"]["rows"], committed)]
    if any(t["note"] is None for t in twice) or len(twice) != len(PRINTED_TWICE):
        raise SystemExit(f"written groups printed more often than the record holds them, against the notes: {twice}")
    if not pages_folder.is_dir():
        raise SystemExit(f"R736's part 2 needs Younger's archived pages (LINA_R736_INPUTS): {pages_folder}")
    rev = revisions(pages_folder)
    rev["coverage_2019"] = coverage(pages_folder, sorted(loaded["pages"]), loaded["aliases"])
    rev["copy_against_2019"] = copied = copy_against_2019(pages_folder, loaded["characters"], loaded["aliases"])
    rev["rows_against_2019"] = against = rows_against_2019(pages_folder, res["current"]["rows"])
    listed = [e for p in rev["pages"].values() for e in p["changed"] + p["only_2019"] + p["only_2023"]]
    counted = [e for p in rev["pages"].values() for e in p["bullet_counts_changed"]]
    unmatched = [e for p in rev["pages"].values()
                 for e in p["bullets_of_names_only_2019"] + p["bullets_of_names_only_2023"]]
    unnamed = copied["pages_with_a_bullet_that_no_entry_names"]
    unnoted = [e for e in listed + counted + unmatched + rev["coverage_2019"]["noted"]
               + against["entries_that_differ"] + copied["entries_that_differ"] + unnamed if not e["note"]]
    if unnoted:
        raise SystemExit(f"a difference between Younger's pages without a note: {unnoted[:3]}")
    stale = (set(REVISION_NOTES) - {e.get("entry_2019") or e["entry"] for e in listed}
             | set(UNMATCHED_NOTES) - {e["entry"] for e in unmatched}
             | set(BULLET_COUNT_NOTES) - {e["entry_2019"] for e in counted}
             | set(COVERAGE_NOTES) - {e["entry"] for e in rev["coverage_2019"]["noted"]}
             | set(COPY_2019_NOTES) - {e["entry"] for e in copied["entries_that_differ"]}
             | set(COPY_PAGE_NOTES) - {e["page"] for e in unnamed})
    if stale:
        raise SystemExit(f"notes on Younger's pages that explain nothing: {sorted(stale)}")
    if {e["entry"] for e in against["entries_that_differ"]} != set(ROWS_2019_NOTES) or \
            against["census_pages_with_a_row_and_no_entry"]:
        raise SystemExit(f"the census's rows against Younger's page of 2019: {against}")
    if not (rev["sy_za_3"]["in_2019"] and rev["sy_za_3"]["in_2023"]):
        raise SystemExit(f"SY Za 3's run is not in Younger's page as recorded: {rev['sy_za_3']}")
    covered = {n for p in loaded["all_names"] for n in records_of(p, "", names)}
    # every bullet character of the copy is classed: the files' characters, less those of the pages that repeat
    # another page, are the census's bullets
    chars = loaded["characters"]
    repeated = sum(chars[a] for al in loaded["aliases"].values() for a in al)
    if sum(chars.values()) - repeated != cur["bullets"]:
        raise SystemExit(f"bullet characters {sum(chars.values())} - {repeated} are not the {cur['bullets']} classed")
    # a page that names no record is judged like any other, but a bare divider leaves no row: such a page with a
    # bullet must appear in the census's rows or among its dividers
    nameless = [p for p in loaded["all_names"] if not records_of(p, "", names)]
    nameless_with = sorted(p for p in nameless if p in loaded["pages"])
    seen = {r["page"] for r in res["current"]["rows"]} | {d["page"] for d in res["current"]["dividers"]}
    if not set(nameless_with) <= seen:
        raise SystemExit(f"a page with a bullet that names no record and has no row: {set(nameless_with) - seen}")
    return {
        "round": "R736", "post_hoc": True,
        "legend": "In 'cell', the broken bar marks a soft boundary: two pieces of text that a tag separates in the "
                  "site's copy, which cannot show whether a space stood there. A long cell is cut to the text "
                  "around its bullet; an ellipsis marks a cut.",
        "inputs": {"commentary": {**ident, "upstream_commit": UPSTREAM_COMMIT},
                   "layer_sha256": LAYER_SHA256, "pre_r735_layer_sha256": PRE_R735_SHA256,
                   "r710_module": text_sha(ROOT / "analysis" / "r710_current_corpus.py"),
                   "younger_pages": {f: {"capture": cap, "sha256": digest}
                                     for f, (cap, digest) in sorted(YOUNGER_PAGES.items())},
                   "younger_index": dict(sorted(YOUNGER_INDEX.items()))},
        "pages": {"files": loaded["files"], "files_with_a_bullet": loaded["files_with_a_bullet"],
                  "distinct_with_a_bullet": len(loaded["pages"]), "aliases": loaded["aliases"],
                  "bullet_characters": {"in_the_files": sum(chars.values()), "in_pages_that_repeat_another": repeated,
                                        "classed": cur["bullets"]},
                  "pages_that_name_no_record": {"pages": len(nameless), "with_a_bullet": nameless_with},
                  "records_with_no_page": sorted(n for n in names if n not in covered)},
        "current": {**cur, "printed_twice": twice, "rows": res["current"]["rows"], "dividers": dividers},
        "pre_r735": summary(res["pre_r735"]),
        "control": ctl,
        "younger_2019_to_2023": rev,
    }


def main() -> None:
    report = run(COMMENTARY, PAGES)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_bytes((json.dumps(report, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    OUT_RESULTS.write_bytes(results_text(report).encode("utf-8"))
    print(results_text(report))


def results_text(report: dict) -> str:
    cur, pre, ctl, pg = report["current"], report["pre_r735"], report["control"], report["pages"]
    bar, bc = SOFT, pg["bullet_characters"]
    lines = [
        "R736 -- YOUNGER'S BULLETS: A CENSUS AGAINST THE CURRENT CORPUS (post hoc; no data changes)", "",
        f"The site's copy of Younger's commentary: {pg['files']} files; {pg['files_with_a_bullet']} hold a bullet, "
        f"{pg['distinct_with_a_bullet']} of them distinct pages ({sum(len(v) for v in pg['aliases'].values())} repeat "
        f"another page).",
        f"{len(pg['records_with_no_page'])} records of the layer are named by no page (names are matched as they "
        f"stand), and {pg['pages_that_name_no_record']['pages']} pages name no record; of those, a bullet stands on: "
        + ", ".join(pg["pages_that_name_no_record"]["with_a_bullet"]) + ".",
        f"Bullet characters: {bc['in_the_files']} in the files, {bc['in_pages_that_repeat_another']} of them in the "
        f"pages that repeat another, {bc['classed']} classed.",
        f"Bullets: {cur['bullets']}. " + ", ".join(f"{k} {v}" for k, v in cur["bullets_by_class"].items()), "",
        f"Bullets of the census's class (no dividers by their form: Younger counts them as unread or lost signs, or "
        f"as lost dividers): {cur['bullets_in_class']} bullets in {cur['groups_in_class']} groups on "
        f"{cur['pages_in_class']} pages. Against the layer as R735 left it:"]
    lines += [f"  {k:14} {v:3}" for k, v in cur["by_outcome"].items()]
    lines += ["  (" + ", ".join(f"{v} in {'a table row' if k == 'row' else 'running text'}"
                                for k, v in sorted(cur["groups_by_kind"].items(), reverse=True))
              + "; running text holds the transcriptions of the texts without a table and the commentary)"]
    lines += ["", "On R734's layer: " + ", ".join(f"{k} {v}" for k, v in pre["by_outcome"].items()),
              f"Control: candidates on R734's layer only: {', '.join(ctl['candidates_on_r734_layer_only'])}; "
              f"written on the current layer: {len(ctl['written_on_the_current_layer'])} of "
              f"{len(ctl['expected_written'])}; recorded as an open variant on the current layer: "
              f"{', '.join(ctl['recorded_as_a_variant_on_the_current_layer']) or 'none'}. "
              f"{'HOLDS' if ctl['holds'] else 'FAILS'}", "",
              f"Candidates on the current layer: {len(cur['candidates'])}"]
    for c in cur["candidates"]:
        name, toks = next(iter(c["layer_tokens"].items()))            # the record of the row's side
        lines.append(f"  {c['page']} {c['label']}".rstrip() + f": Younger {c['unit']}; the layer's {name}: "
                     + " ".join("/" if t == NL else t for t in toks))
    lines += ["", "Not written, on a fragment for which Younger is the only edition held (R732's variant): "
              + ", ".join(cur["not_written_where_younger_is_the_only_edition_held"])]
    lines += ["", "Not written in the layer, with the reason:"]
    for r in cur["rows"]:
        if r["outcome"] not in ("WRITTEN", "WRITTEN_SPLIT", "CANDIDATE"):
            lines.append(f"  {r['page']:9} {r['label'][:7]:7} {r['class']:15} {r['unit'][:30]:30} {r['outcome']:13} "
                         f"{r['why']}")
    lines += ["", "Written groups that a page prints more often than its records hold a token for: "
              f"{len(cur['printed_twice'])}, each one place printed twice: "
              + "; ".join(f"{t['page']} {t['group']} ({t['note']})" for t in cur["printed_twice"])]
    d = cur["dividers_checked"]
    edge = "no_group_beside_the_bullet_and_a_divider_at_an_edge_of_the_record"
    lines += ["", f"Bullets that are dividers by their form and can be checked (set against a group, beside a break, "
              f"or all that their cell holds): {d['bullets']}. The layer has a divider token beside the group at "
              f"{d['divider_token_beside_the_group']}. At {d[edge]} no group stands beside the bullet, and the record "
              f"holds a divider at a line's edge or beside a damage mark (not tied to the place):"]
    lines.append("  " + ", ".join(f"{x['page']} {x['label']}".strip() + f" {x['unit'].replace(bar, '')}"
                                  for x in cur["dividers"] if x["divider_in_layer"] == "EDGE"))
    lines.append(f"At the other {d['bullets'] - d['divider_token_beside_the_group'] - d[edge]}:")
    for x in [d for d in cur["dividers"] if d["divider_in_layer"] not in (True, "EDGE")]:
        lines.append(f"  {x['page'][:14]:14} {x['label'][:7]:7} {x['unit'].replace(bar, '')[:22]:22} {x['note']}")
    rv = report["younger_2019_to_2023"]
    lines += ["", f"SY Za 3 in Younger's own page (2019 {rv['sy_za_3']['in_2019']}, 2023 {rv['sy_za_3']['in_2023']}): "
              f"{rv['sy_za_3']['run']} -- no space at the three joints the site's copy leaves open.",
              "", "Younger's own pages as the Wayback Machine holds them: the capture of 2019 against the last state "
              "on record (bullet tokens other than a bare bullet):"]
    for page, x in rv["archive_index"].items():
        lines.append(f"  {page}.html in the archive's index: {x['index_rows']} rows, {x['rows_with_status_200']} "
                     f"with status 200; the last of those is {x['last_capture_with_content']}, the one read (its "
                     f"content first captured {x['its_content_first_captured']}, last seen "
                     f"{x['its_content_last_seen']}); error pages from {x['first_error_page_after_it']} on; "
                     f"{x['contents_from_the_capture_of_2019_on']} different contents from the capture of 2019 on")
    cp = rv["copy_against_2019"]
    lines.append(f"  The copy against Younger's page of 2019, bullet for bullet: {cp['bullets_2019']} bullets in the "
                 f"page, {cp['bullets_in_the_copy']} in the copy's files, {cp['in_pages_that_repeat_another']} of them "
                 f"on pages that repeat another; the entries whose number differs from the copy's page of that name:")
    for e in cp["entries_that_differ"]:
        lines.append(f"    {e['page']:9} {e['entry']}: {e['bullets_2019']} in 2019, "
                     f"{'no page' if e['bullets_in_the_copy'] is None else e['bullets_in_the_copy']} in the copy | "
                     f"{e['note']}")
    for e in cp["pages_with_a_bullet_that_no_entry_names"]:
        lines.append(f"    the copy's page {e['page']} ({e['bullets']} bullets), which no entry names: {e['note']}")
    cov = rv["coverage_2019"]
    lines.append(f"  Younger's page of 2019 holds {cov['bullet_tokens_other_than_a_bare_bullet']} bullet tokens other "
                 f"than a bare bullet; entries with one and no page of that name in the census: "
                 f"{', '.join(e['entry'] + ' (' + e['note'] + ')' for e in cov['noted']) or 'none'}")
    ag = rv["rows_against_2019"]
    lines.append(f"  The census's rows against Younger's own spacing (the page of 2019): the groups agree in "
                 f"{ag['entries_that_agree']} entries and differ in {len(ag['entries_that_differ'])}; no difference "
                 f"moves a group between written and not written:")
    for e in ag["entries_that_differ"]:
        lines.append(f"    {e['page']:9} {e['entry']}: Younger {' '.join(e['younger_only']) or '-'} | the census "
                     f"{' '.join(e['census_only']) or '-'} | {e['note']}")
    for page, p in report["younger_2019_to_2023"]["pages"].items():
        lines.append(f"  {page}: {p['entries_2019']} -> {p['entries_2023']} entries, {p['matched']} matched "
                     f"({len(p['renamed'])} under another name); bullets {p['bullets_2019']} -> {p['bullets_2023']}")
        for c in p["changed"]:
            lines.append(f"    changed   {c['entry_2019']}: {' '.join(c['gone']) or '-'} -> {' '.join(c['new']) or '-'}"
                         f" | {c['note']}")
        for c in p["only_2019"]:
            lines.append(f"    2019 only {c['entry']}: {' '.join(c['bullets'])} | {c['note']}")
        for c in p["only_2023"]:
            lines.append(f"    2023 only {c['entry']}: {' '.join(c['bullets'])} | {c['note']}")
        for c in p["bullet_counts_changed"]:
            lines.append(f"    bullets   {c['entry_2019']}: {c['bullets_2019']} -> {c['bullets_2023']} | {c['note']}")
        lines.append("    every bullet of the entries that only one state has: 2019 "
                     + (", ".join(f"{c['entry']} {c['bullets']}" for c in p["bullets_of_names_only_2019"]) or "none")
                     + "; 2023 "
                     + (", ".join(f"{c['entry']} {c['bullets']}" for c in p["bullets_of_names_only_2023"]) or "none"))
        for c in p["bullets_of_names_only_2019"] + p["bullets_of_names_only_2023"]:
            if c["entry"] in UNMATCHED_NOTES:
                lines.append(f"      {c['entry']}: {c['note']}")
        lines.append(f"    names that only one state has (renames and added entries; not adjudicated): "
                     f"{len(p['names_only_2019'])} of 2019, {len(p['names_only_2023'])} of 2023")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
