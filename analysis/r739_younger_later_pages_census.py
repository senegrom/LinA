"""
R739 -- YOUNGER'S PAGES AFTER THE SITE'S COPY: WHAT HE CHANGED IN HIS TRANSCRIPTIONS, AND WHAT THE COPY LACKS
=============================================================================================================
(a census against the current corpus and PR #14; post hoc; no data changes)

Why. lineara.xyz copied John Younger's commentary as it stood in 2019, and the corpus's rounds have read Younger
through that copy. R736 compared the two archived states of his pages (2019 and the last one, of 2023) in their
bullets only and found two changed readings (IO Za 2 .2, PE Zb 7 .b). The review of PR #14's commit 26 then found
that about a quarter of the entries differ in some way between the two states, and that the copy lacks the two
lines of Younger's transcription of SKO Zc 1, one of which reads a sign otherwise than the first edition does. So
two things were not known: what else Younger changed in his transcriptions after 2019, and what else the copy
lacks. This round counts both. It changes no data: it reads the layer as R738 left it and reports.

What is read.
- Younger's own pages as the Wayback Machine holds them (HTtexts.html and misctexts.html; R736's local inputs,
  pinned there by sha256 and checked against the archive's index): the captures of 2019-04-16 and the last ones
  with content, of 2023-12-08 (HTtexts) and 2023-11-03 (misctexts).
- The site's copy of the commentary (1,694 files; R736's local input, pinned by its identity).
- The current corpus as R738 left it (data/corpus_current/linear_a_current.json at that round; since R740, which
  adopted this census's finds, R710's build with with_r740=False). It is rebuilt and its sha256 is checked against
  LAYER_SHA256, so the census still runs after later rounds have moved the layer on.
- PR #14's build of 26 commits (head df5ad1f) and the pull request's base (upstream master 9c81beb), each the file
  LinearAInscriptions.js (local inputs, pinned by sha256; used when present). The base holds the key KH101 twice;
  the later entry is taken.
- As controls: Younger's log of updates, his homepage, and his third page of texts ('Presumably Religious
  Inscriptions') with the archive's index of it (local inputs in the folder of his pages, pinned by sha256 below;
  a run needs them). These are not compared.

How.
- An entry is the text from one heading of a page to the next (R736's rule for headings), cut at the next section
  heading: a section's heading and introduction are a pseudo-entry of their own. The rule takes eight bold lines
  for headings that head no inscription (NOT_INSCRIPTIONS); they are compared like entries. R736's rule drops the
  bracket that Younger sets before the name of a document that he excludes ('[HT Wc 3023]'). The pages are written
  by hand. Tags are read as a browser reads them: a tag runs to the next '>', an open cell ends at the next cell
  and an open row at the next row. Inline tags are taken out, so that a table cell or a line is one run of text
  with Younger's own spaces; an entry is then a list of items, each a table row (its cells) or a line of running
  text. The round checks, for every entry of the four files, that its items hold the entry's text. The text
  before a page's first heading (title, dates, links) is in no entry.
- Part 1, the two states. Entries are matched by R736's key (the first number of the name), then by RENAMES. For a
  matched pair the items are compared as whole items (difflib over the two lists; inside a replaced block the
  items are paired by similarity, and an item with no like stands alone). Every changed, added or dropped item is
  a hunk, with a form:
    ROW         a table row;
    LINE        running text with no word of Younger's own beside labels and Latin remarks: a line of
                transcription, a ruling, a 'vest.' or a reference with no lower-case word;
    COMMENTARY  other running text; 'names_signs' says whether the changed words hold a sign group.
  The form rule is a rule of thumb. A line that mixes a reading with a description (a seal's line) is commentary
  for it, and so is the line that follows an entry's name (museum number, references, findspot) and a reading
  that stands in it. Every ROW and LINE hunk must be explained by an entry of CHANGES, and every entry of CHANGES
  must explain one: the round refuses to write a report otherwise. COMMENTARY hunks are counted; every one of them
  was read for this round, by the lead and independently by the reviewer, and those that state or bear on a
  reading are listed in COMMENTARY_READINGS: a line that reads, restores or doubts signs, or that divides what is
  written otherwise than the row does (a word over several lines, a word in two). A remark that restates signs as
  the row and the layer have them is not listed.
- Outcomes of a ROW or LINE hunk. The first three say that there is nothing to record; the others say where the
  layer stands:
    SAME               the same signs, numerals, dividers and break marks in the same order: the table's layout,
                       a label, a sign's number or formula, the column that Younger sets a sign in, the way of
                       writing a complex sign or the characters that draw a ruling differ;
    NOT_TRANSCRIPTION  a heading, a reference or a remark that the form rule took for a line of transcription;
    LINA_NOTATION      the later text differs from the layer's in something that a named rule of the layer does
                       not write (a break mark on a logogram, a hyphen out of a break);
    LAYER_HAS_IT       the layer's text is the later reading;
    VARIANT            an open variant of the record holds the later reading, or the place;
    FLAG               a flag of the record names the place;
    LEAD               a committed note of an earlier round names the change, and the layer holds nothing;
    CANDIDATE          the layer writes the reading of 2019, or another, and nothing recorded names the later one.
  An entry that states something about the layer or about an earlier note has a check (R736's form: a token, a
  variant, a flag; and a note of R736's script or of R737's report), which shows that the thing it points at is
  there. 'kind' says what differs. 'edition' says how Younger's later text, as it stands at the place, stands to
  the printed edition, where a page was read for this round or by an earlier one: 'with' (it is the edition's
  reading), 'against', or 'partly' (a part of it is the edition's and a part is not: so wherever he now sets *315
  and RO side by side, whichever of the two the edition reads there). The mark is of the later text, not of what
  changed. 'edition_text' says what the page prints and who read it; an entry with none had no edition read. In
  the layer's adoption rounds a reading that GORILA and Younger share against the record has been written as a
  correction, and one on which they differ recorded as an open variant. The census adjudicates nothing: what
  follows from an outcome is put to the user.
- Underlining is Younger's mark of a doubtful sign. The comparison reads the text without it. The rows of the
  report show it; the marks that a changed place loses or gains are listed with the place, and the items whose
  text is the same and whose underlining is not are listed apart (doubt_marks). No token of the layer carries a
  mark of doubt; its open variants and flags quote such marks.
- Part 2, names. The entries that only the last state has, after RENAMES: each needs an entry of ADDED. The
  layer's records are looked up by name and by their other names; a record that an entry's name finds must be
  named in the entry of ADDED.
- Part 3, the copy, three ways. (a) Every entry of Younger's page of 2019 is looked for in the copy, item by
  item, on the text with all white space taken out, with its name, and as one run of text; the section
  introductions are looked for item by item, on any page. An entry of which the copy lacks an item, or the name,
  needs a note in COPY_NOTES; a section whose introduction it lacks, one in COPY_SECTION_NOTES. Every item that
  the copy lacks is counted with its kind (a table row, a line of transcription by the form rule, or another
  line) and by entry, and the lines of transcription are listed. An item of eight characters or more that the
  entry's page holds more often than the pages of 2019 hold it is counted as written twice. (b) The other way
  round: every item of the copy's pages is looked for in the captures of 2019; a page that holds something else
  needs a note in REVERSE_NOTES. (c) How the copy was cut: the site made a page for each <dt> element of
  Younger's page that holds bold text, under its first bold text. The <dt> elements are counted, and those whose
  text is on no page are listed: for the ones without bold text this gives the losses whole, where (a) finds
  them one by one. The copy's 1,694 files hold 1,094 distinct texts (a page is repeated under the number of a
  range, the part of a join or a second form of the name); the counts of Part 3 are of entries, each on the
  first page that holds it.
- Part 4, Del Freo and Zurbach 2011. The entries of the last state that cite their list of documents with a
  status (doubtful, uninscribed, unpublished) or for a name alone, against the one page of the list that is
  held (p. 86) and against the records. Two scans of the last state, for a word of status and for a word of
  renaming near the citation, must find nothing that the tables do not account for.
- Part 5, PR #14. The records whose five text fields differ between the base and the 26-commit build are the pull
  request's changed records. For every record that an entry of CHANGES or of ADDED names, the report says whether
  the pull request changes it, and whether the build's transliteration of the record equals the layer's. That the
  pull request changes a record does not say that it changes the place: for the candidates' records that it
  changes, the tokens of the candidate's place (transliteration, glyphs and gloss) must stand in the base and in
  the build alike (PR_CANDIDATE_PLACES).

Limits. Younger's two pages of texts only, and only what differs between their two states or between the page of
2019 and the copy: a reading in which Younger and the layer have differed all along is not found here (some were
seen on the way and are in NOTES). His third page of texts and his homepage are not compared. The archive holds
further captures between the two that are compared; they would date each change and were not read. The outcomes
are the lead's reading of short texts against the layer; they were reviewed independently, with a recount from
the pages, but none is a collation of the object. The pages of the editions were read as renders of the local
PDFs; a sign's identity in a hand-drawn copy is a reading of its shape.

Usage: r739_younger_later_pages_census.py   (needs LINA_YOUNGER_COMMENTARY and LINA_R736_INPUTS, and in the
latter's folder of Younger's pages, beside R736's pinned files, the five control files: his log of updates, his
homepage, the two captures of his third page and the archive's index of it; reads R737's report for its notes,
and the two builds from LINA_PR14_BUILD_26 and LINA_PR14_BASE when they are present as pinned (where they are
not, the recorded part on the pull request stands); writes reports/r739/younger_later_pages_census.json and
analysis/r739_younger_later_pages_census_results.txt)
"""
from __future__ import annotations

import base64
import collections
import difflib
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
R737_REPORT = ROOT / "reports" / "r737" / "younger_census_errata.json"
OUT_DIR = ROOT / "reports" / "r739"
OUT_JSON = OUT_DIR / "younger_later_pages_census.json"
OUT_RESULTS = ROOT / "analysis" / "r739_younger_later_pages_census_results.txt"
BUILD = Path(os.environ.get("LINA_PR14_BUILD_26", ROOT / "data" / "intake" / "local" / "lineara_pr14_26" /
                            "LinearAInscriptions.js"))
BASE = Path(os.environ.get("LINA_PR14_BASE", ROOT / "data" / "intake" / "local" / "lineara_pr14_base" /
                           "LinearAInscriptions.js"))

LAYER_SHA256 = "cd5066754f164a09220a809b2c9565cd679479590908a92391f7409f6c1ccec7"       # the layer as R738 left it
BUILD_SHA256 = "c14f6c677f287951e1aced192541cbebde564f83ef8871b8db983142a9c82e68"       # PR #14 at df5ad1f
BUILD_HEAD, BUILD_COMMITS = "df5ad1f", 26
BASE_SHA256 = "9a14cc300201ac8ed07563c09b92142ab59de91a74e646b2e743ca6aeb695f5e"        # upstream master 9c81beb
BASE_HEAD = "9c81beb"
TEXT_FIELDS = ("words", "transliteratedWords", "translatedWords", "parsedInscription", "transcription")
PAGES_READ = ("HTtexts", "misctexts")
NL = "\n"
DIVIDER = "\U00010101"
SECTION_MARK = "§ "
TAG = r"</?[A-Za-z!][^>]*>"
CELL = " │ "          # between the cells of a row as the report prints it; Younger's pages hold no such bar
U_OPEN, U_CLOSE = "⟦", "⟧"          # white square brackets: Younger's underlining, kept as marks
PAIR_AT = 0.5              # two items of a replaced block are one changed item if their texts are this alike


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r736 = _load("r736_for_r739", "analysis/r736_younger_bullets_census.py")
BULLET, SOFT = r736.BULLET, r736.SOFT
SECTION = re.compile(r"(?is)(?:<center>\s*)?<h[1-3][^>]*>.*?</h[1-3]>")
_OPEN, _CLOSE = r"(?is)<img[^>]*?openerase[^>]*>", r"(?is)<img[^>]*?closeerase[^>]*>"
_IMG = r"(?is)<img[^>]*?src=[\"']?([^\"' >]+)[^>]*>"
BLOCK = r736.BLOCK | {"menu", "caption", "tbody", "thead"}
# the bold lines that R736's rule takes for headings and that head no inscription: page -> names in the page of 2019
NOT_INSCRIPTIONS = {
    "HTtexts": ["Types of Supports", "Notes to HT Zd 155-157:"],
    "misctexts": ["Types of Supports", "tablets", "nodules", "roundels", "2",
                  "Problem: SUS+SI[ (b.4) and SUS+SI+RE (a.3)"],
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


# ----------------------------------------------------------------------------------- Younger's pages as entries
def _erasures(body: str) -> str:
    return re.sub(_CLOSE, "]]", re.sub(_OPEN, "[[", body))


def raw_entries(path: Path) -> list:
    """A page as [(name, html of the entry's body)], in the page's order, by R736's rule for headings. An entry ends
    at the next section heading; the heading and what follows it up to the next entry are a pseudo-entry whose name
    begins with the section mark. A second entry of the same name is 'name (2)', as in R736."""
    text = r736.decode_page(path.read_bytes())
    heads = list(r736.HEADING.finditer(text))
    out, seen = [], collections.Counter()
    for m, nxt in zip(heads, heads[1:] + [None]):
        name = " ".join(html.unescape(re.sub(TAG, "", m.group("dt") or m.group("bare") or "")).split())
        seen[name] += 1
        if seen[name] > 1:
            name = f"{name} ({seen[name]})"
        body = text[m.end():nxt.start() if nxt else len(text)]
        cut = SECTION.search(body)
        tail = ""
        if cut:
            body, tail = body[:cut.start()], body[cut.start():]
        out.append((name, body))
        if tail.strip():
            sec = " ".join(html.unescape(re.sub(TAG, " ", SECTION.search(tail).group(0))).split())
            out.append((SECTION_MARK + sec, tail))
    return out


class Items(HTMLParser):
    """An entry's body as items: ("row", [cell, ...]) and ("line", text). Younger's pages are written by hand: a cell
    is often left open at the next <td> and a row at the next <tr>, and a browser closes them there. So does this
    parser. (R736's parser, made for the site's pretty-printed copy, starts a new cell at <td> and drops the text of
    one left open.) Text that stands in a table outside any cell is kept as a line."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items: list = []
        self.row = None
        self.cell = None
        self.text: list = []

    @staticmethod
    def _clean(parts: list) -> str:
        return " ".join("".join(parts).split())

    def _flush_text(self) -> None:
        t = self._clean(self.text)
        if t:
            self.items.append(("line", t))
        self.text = []

    def _close_cell(self) -> None:
        if self.cell is not None:
            if self.row is None:
                self.row = []
            self.row.append(self._clean(self.cell))
            self.cell = None

    def _close_row(self) -> None:
        self._close_cell()
        if self.row is not None:
            self.items.append(("row", self.row))
            self.row = None

    def handle_starttag(self, tag, attrs):
        if tag in ("table", "tr"):
            self._close_row()
            self._flush_text()
            if tag == "tr":
                self.row = []
        elif tag in ("td", "th"):
            self._close_cell()
            self._flush_text()
            if self.row is None:
                self.row = []
            self.cell = []
        elif tag == "img":
            src = (dict(attrs).get("src") or "").lower()
            self.handle_data("{img:" + src.rsplit("/", 1)[-1] + "}")
        elif tag in BLOCK:
            if self.cell is not None:
                self.cell.append(" ")
            else:
                self._flush_text()

    def handle_endtag(self, tag):
        if tag in ("td", "th"):
            self._close_cell()
        elif tag == "tr":
            self._close_row()
        elif tag == "table":
            self._close_row()
            self._flush_text()
        elif tag in BLOCK:
            if self.cell is not None:
                self.cell.append(" ")
            else:
                self._flush_text()

    def handle_data(self, data):
        (self.cell if self.cell is not None else self.text).append(data)

    def close(self):
        super().close()
        self._close_row()
        self._flush_text()


_TAG_TOKEN = re.compile(r"<(/?)([A-Za-z][A-Za-z0-9]*)[^>]*>")


def drop_inline(body: str, marks: bool = False) -> str:
    """The body without its inline tags, taken tag by tag in the page's own order: a tag runs from '<' and a letter
    to the next '>', as a browser reads it. So a tag that the page leaves open keeps what a browser gives it (PH 16
    b.2 is '<TD width=45%]<U>TI</U>[': the cell's tag ends at the '>' of '<U>', and the cell reads TI[), and a
    mistyped one is no inline tag ('<sup2</sup>'). With `marks`, <u> and </u> become the two marks."""
    def one(m):
        name = m.group(2).lower()
        if name not in r736.INLINE:
            return m.group(0)
        if marks and name == "u":
            return U_CLOSE if m.group(1) else U_OPEN
        return ""
    return _TAG_TOKEN.sub(one, body)


def _balanced(text: str) -> str:
    """Marks of underlining made to pair within a cell or a line: a closing mark with no opening one before it goes,
    and an underlining left open ends with the text."""
    out, depth = [], 0
    for ch in text:
        if ch == U_OPEN:
            depth += 1
        elif ch == U_CLOSE:
            if not depth:
                continue
            depth -= 1
        out.append(ch)
    return "".join(out) + U_CLOSE * depth


def structure(body: str, marks: bool = False) -> list:
    """An entry's body as items: ("row", [cell, ...]) for a table row and ("line", text) for a run of text outside
    the tables. Inline tags are taken out first, so a cell or a line is one run with Younger's own spaces. With
    `marks`, Younger's underlining (his mark of a doubtful sign) is kept as a pair of marks around the run; an
    underlining that the page leaves open ends with its cell or line."""
    parser = Items()
    parser.feed(drop_inline(_erasures(body), marks))
    parser.close()
    if not marks:
        return parser.items
    return [("row", [_balanced(c) for c in cells]) if kind == "row" else ("line", _balanced(cells))
            for kind, cells in parser.items]


def item_text(item) -> str:
    """An item as the report prints it: a row's cells with the cell mark between them."""
    return CELL.join(item[1]) if item[0] == "row" else item[1]


def squash(s: str) -> str:
    return re.sub(r"\s+", "", s.replace(SOFT, ""))


def item_squashed(item) -> str:
    """An item as text with no white space, a row's cells run together: the form in which a page of the site's
    copy can be searched for it."""
    return squash("".join(item[1])) if item[0] == "row" else squash(item[1])


def keyed(entries: list) -> dict:
    """{key: (name, items)} by R736's key, with the entries left out of the comparison: a cross-reference of the
    later page ('q.v.') and a second entry of a key."""
    out, left, bodies = {}, [], {}
    for name, body in entries:
        items = structure(body)
        flat = " ".join(item_text(i) for i in items)
        k = name if name.startswith(SECTION_MARK) else r736.entry_key(name)
        if "q.v." in flat[:14] or k in out:
            left.append(name)
        else:
            out[k] = (name, items)
            bodies[k] = body
    return {"entries": out, "left_out": left, "bodies": bodies}


# ------------------------------------------------------------------------------------------------- the hunks
# labels and Latin remarks that a line of transcription may hold beside its signs
LABELS = {"fragment", "frag", "side", "sides", "line", "lines", "rim", "base", "handle", "vest", "vestigia", "vacat",
          "vacant", "mutila", "supra", "infra", "sigillum", "retrograde", "desunt", "recto", "verso", "left", "right",
          "top", "bottom", "edge", "inside", "outside", "interior", "exterior", "face", "shoulder", "body", "upper",
          "lower", "front", "back", "obverse", "reverse", "word", "divider", "erasure", "erased", "traces", "trace",
          "blank", "over", "inscription", "graffito", "painted", "incised", "inf", "sup", "mut", "statement",
          "logogram", "number", "fraction", "transaction", "term", "impressions", "illegible", "not", "preserved",
          "sign"}
_SIGN = r"(?:[A-Z]{1,5}\d?[a-z]{0,2}|\*\d+[A-Za-z]*|[A-Z]{2,5}(?:\+[A-Z0-9*]+)*)"
_ELEMENT = r"(?:" + _SIGN + r"|" + BULLET + r"|\d+|\?)"
_GROUP = re.compile(r"^[-\[\]<>(){}?.,;:!'\"|]*" + _ELEMENT + r"[\[\]?]*(?:[-+/][\[\]?]*" + _ELEMENT +
                    r"[\[\]?]*)*[-\[\]<>(){}?.,;:!'\"|]*$")
_LINE_LABEL = re.compile(r"^\.?[a-z]{0,2}\.?\d*(?:-\d+)?[a-z]?:")          # '.b:', 'a.1:', 'a:' set against a group
_RULING = re.compile(r"[\s_—–-]{4,}")


def is_group(tok: str) -> bool:
    """A sign group, a logogram, a numeral or a bullet, as Younger writes them; a line label set against it with no
    space ('.b:-RE-JA[') is taken off first."""
    t = _LINE_LABEL.sub("", tok.strip(), count=1)
    if not t or t == "|" or not re.search(r"[A-Z0-9*" + BULLET + r"]", t):
        return False
    return bool(_GROUP.match(t)) and not re.search(r"[a-z]{3,}", t)


def own_words(text: str) -> list:
    """The words of running text that are Younger's own: three lower-case letters or more (a capital before them
    counts), less the labels and Latin remarks."""
    return [w for w in re.findall(r"\b[A-Z]?[a-z]{3,}", text) if w.lower() not in LABELS]


def transcription_line(text: str) -> bool:
    """Running text with no word of Younger's own that holds a sign group, a label or remark ('vest.', 'inf mut')
    or is a ruling."""
    if own_words(text):
        return False
    return (any(is_group(t) for t in text.split()) or bool(re.search(r"[a-z]{3,}", text))
            or bool(_RULING.fullmatch(text)))


def changed_words(old: str, new: str) -> list:
    a, b = old.split(), new.split()
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if op != "equal":
            out += a[i1:i2] + b[j1:j2]
    return out


def form_of(kind_old: str, old: str, kind_new: str, new: str) -> tuple:
    """(form, names_signs) of a hunk."""
    names = any(is_group(t) for t in changed_words(old, new) if t != CELL.strip())
    if "row" in (kind_old, kind_new):
        return "ROW", names
    if any(transcription_line(t) for t in (old, new) if t):
        return "LINE", names
    return "COMMENTARY", names


def _align(ta: list, tb: list, i1: int, i2: int, j1: int, j2: int) -> list:
    """The items of a replaced block as pairs (old index or None, new index or None), in the page's order: the
    pairing in order with the largest sum of likenesses among pairs that are at least PAIR_AT alike; an item with no
    such partner stands alone, as dropped or as added."""
    n, m = i2 - i1, j2 - j1
    ratio = [[difflib.SequenceMatcher(a=ta[i1 + i], b=tb[j1 + j], autojunk=False).ratio() for j in range(m)]
             for i in range(n)]
    best = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            v = max(best[i + 1][j], best[i][j + 1])
            if ratio[i][j] >= PAIR_AT:
                v = max(v, ratio[i][j] + best[i + 1][j + 1])
            best[i][j] = v
    pairs, i, j = [], 0, 0
    while i < n or j < m:
        if i < n and j < m and ratio[i][j] >= PAIR_AT and best[i][j] == ratio[i][j] + best[i + 1][j + 1]:
            pairs.append((i1 + i, j1 + j))
            i, j = i + 1, j + 1
        elif i < n and (j == m or best[i][j] == best[i + 1][j]):
            pairs.append((i1 + i, None))
            i += 1
        else:
            pairs.append((None, j1 + j))
            j += 1
    return pairs


def diff_items(items_a: list, items_b: list) -> list:
    """The hunks between two lists of items. Whole items are compared; inside a replaced block the items are paired
    by likeness (_align), and what has no partner is a hunk of its own, dropped or added."""
    ta, tb = [item_text(i) for i in items_a], [item_text(i) for i in items_b]
    hunks = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=ta, b=tb, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        if op == "replace":
            pairs = _align(ta, tb, i1, i2, j1, j2)
        else:
            pairs = [(i, None) for i in range(i1, i2)] + [(None, j) for j in range(j1, j2)]
        for i, j in pairs:
            ko = items_a[i][0] if i is not None else ""
            kn = items_b[j][0] if j is not None else ""
            old = ta[i] if i is not None else ""
            new = tb[j] if j is not None else ""
            form, names = form_of(ko, old, kn, new)
            hunks.append({"form": form, "names_signs": names, "old": old, "new": new,
                          "old_squashed": item_squashed(items_a[i]) if i is not None else "",
                          "new_squashed": item_squashed(items_b[j]) if j is not None else ""})
    return hunks


# ----------------------------------------------------------------------------------------------------- names
# Entries of the page of 2019 that the last state holds under another name (the key differs): page -> {2019: last}.
# Each pair was read; the texts are the same but for what CHANGES and the notes below say.
RENAMES = {
    "misctexts": {
        "IO Za 10": "IO Zb 10", "KN Wa 40": "KN 49 tablet?", "KN Zb <27>": "KN Zb 27;", "MO Zb 2?": "MO Zb 2",
        "MO Zb 3?": "MO Zb 3", "PETS Wc": "PETS Wc no no.", "PE Zc 4": "PE Zc <4>", "PE Zg 6": "PE 6",
        "PO Zc 1": "POR Zc 1", "PSI Za 1": "PSE Zb 1", "PSI Za 2": "PSE Zb 2", "SAM Wa 1": "SA Wa 1",
        "SAM We 4": "SA We 4", "TEL Zb 1": "HAR Zb 1",
        "THE small tablet fragment 1": "THE small page? tablet fragment 1",
        "THE small tablet fragment 2": "THE small page? tablet fragment 2",
        "THE small tablet fragment 3": "THE small page? tablet fragment 3", "THE tablet 5": "THE page? tablet 5",
        "THE tablet 6": "THE page? tablet 6", "ZO ZA 1": "ZO Za 1",
        SECTION_MARK + "TEL HAROR, ISRAEL": SECTION_MARK + "HAROR, ISRAEL",
        SECTION_MARK + "SKHINIA": SECTION_MARK + "\"SKHINIA\"",
    },
    "HTtexts": {},
}
# Two entries of 2019 whose text the last state holds under two names: the old name keeps a cross-reference and the
# new name has the text. They are matched by key (the old name stands in both states), and CHANGES explains the rows
# that leave the old entry; ADDED explains the new one.
MOVED = {"KN Wc 43": "KN Wy 43", "PE Zg 5": "PE Wy 5"}


def pair_entries(page: str, old: dict, new: dict) -> dict:
    ren = RENAMES[page]
    by_name_old = {v[0]: k for k, v in old.items()}
    by_name_new = {v[0]: k for k, v in new.items()}
    pairs = [(k, k) for k in sorted(set(old) & set(new))]
    for a, b in sorted(ren.items()):
        if a not in by_name_old or b not in by_name_new:
            raise SystemExit(f"{page}: the rename {a!r} -> {b!r} names an entry that the pages do not have")
        ka, kb = by_name_old[a], by_name_new[b]
        if ka in new or kb in old:
            raise SystemExit(f"{page}: the rename {a!r} -> {b!r} names an entry that is matched by its key")
        pairs.append((ka, kb))
    used_old, used_new = {a for a, _ in pairs}, {b for _, b in pairs}
    return {"pairs": pairs, "only_2019": sorted(old[k][0] for k in set(old) - used_old),
            "only_last": sorted(new[k][0] for k in set(new) - used_new)}


# ------------------------------------------------------------------------------------------- the explanations
SAME, NOT_T, NOTATION = "SAME", "NOT_TRANSCRIPTION", "LINA_NOTATION"
HAS, VAR, FLAG, LEAD, CAND = "LAYER_HAS_IT", "VARIANT", "FLAG", "LEAD", "CANDIDATE"
OUTCOMES = (SAME, NOT_T, NOTATION, HAS, VAR, FLAG, LEAD, CAND)
NOTHING_TO_RECORD = (SAME, NOT_T, NOTATION)
EDITION = ("with", "against", "partly")
_SA_RO = ("{place}'s SA-RO is SA-*315/RO in the last state, RO underlined: his way of citing sign 315 since 2023. His "
          "homepage says that GORILA's volume 5 cites *315 at this place, that its volumes of the texts draw 'it as "
          "if it were simply sign A02 RO', and 'I have followed their lead and have cited the sign as *315/RO'. The "
          "layer writes SA-RO and holds SA-*315 as R734's open variant (OPEN_EDITION_VS_YOUNGER), whose source sets "
          "GORILA V against Younger's SA-RO in the words of his page of 2019: in the last state he has the number "
          "too, and keeps RO beside it")
_315_PARTLY = (" The number is GORILA V's; the RO that he keeps beside it is the sign of GORILA's volumes of the "
               "texts and of the record")
# Each entry explains the ROW and LINE hunks of one entry of Younger's page that hold one of its 'has' strings in
# their old or new text (an empty tuple: every other such hunk of the entry). 'records' are the layer's records the
# place belongs to. 'check' is R736's: ("token", record, token), ("tokens", record, [...]), ("variant", record,
# locus, quote), ("flag", record, quote); or ("r736_note", table, key, quote), a note of R736's script; or
# ("r737_note", key, quote), a note of R737's report. It must hold.
CHANGES: list = [
    # ------------------------------------------------------------------------------------------ HTtexts
    {"page": "HTtexts", "entry": "HT 11", "has": (), "outcome": SAME, "records": ["HT11b"],
     "why": "b.1's two rows, ]DE-NU and RU-RA2, are one row in the last state, and the two alternatives of his "
            "note on b.1 stand on one line: the same signs. The layer keeps them as two token lines, as the record "
            "has them",
     "check": ("tokens", "HT11b", ["]DE-NU", NL, "RU-RA₂"])},
    {"page": "HTtexts", "entry": "HT 123+124", "has": ("*188-DU",), "outcome": LEAD, "kind": "a divider",
     "records": ["HT123+124b"], "edition": "against",
     "edition_text": "GORILA V 74's corrigendum sets a tick, a divider, on the row HT 123 b.3 (R731's step G3 "
                     "cites it; not read again)",
     "why": "the divider after *188-DU (b.3) is gone from the entry's main table; his log calls it a correction "
            "('punctuation mark after *188 DU removed'), and the entry's second table keeps the divider. The layer "
            "has the divider and no annotation on the record. R736's note names the change, and PR #14's texts "
            "name it at commit 10, whose optional divider it is",
     "check": ("r736_note", "BULLET_COUNT_NOTES", "HT 123+124", "the divider after *188-DU at b.3 is gone")},
    {"page": "HTtexts", "entry": "HT 154", "has": ("QIf-[",), "outcome": VAR, "kind": "a sign",
     "records": ["HT154."], "edition": "with",
     "edition_text": "GORILA I 243 prints TI, underdotted, then the break; GORILA V 75's corrigendum prints another "
                     "sign there, underdotted, which V 176's index files as 21f (R734's census, row 75-04; the "
                     "three pages read again for this round, the sign's identity taken from the index)",
     "why": ".1's TI-[ is QIf-[ in the last state, whose heading cites GORILA V 75; both are underlined. The layer "
            "writes TI[ and holds *21F as R734's open variant, GORILA V against GORILA I, Younger and the record: "
            "Younger now reads as GORILA V does",
     "check": ("variant", "HT154.", "line .1", "*21F[")},
    {"page": "HTtexts", "entry": "HT 17", "has": ("SA-*315/RO",), "outcome": VAR, "kind": "a sign named otherwise",
     "records": ["HT17"], "edition": "partly", "group": "sign 315",
     "edition_text": "GORILA V 71's corrigendum and V 197's index read 31-315 (R734's census; V 197 read again for "
                     "this round)." + _315_PARTLY,
     "why": _SA_RO.format(place=".2"), "check": ("variant", "HT17", "line .2", "SA-*315")},
    {"page": "HTtexts", "entry": "HT 19", "has": ("SA-*315/RO",), "outcome": VAR, "kind": "a sign named otherwise",
     "records": ["HT19"], "edition": "partly", "group": "sign 315",
     "edition_text": "GORILA V 197's index reads 31-315 at HT 19.2 (R734's census; read again for this round)."
                     + _315_PARTLY,
     "why": _SA_RO.format(place=".2-3"), "check": ("variant", "HT19", "lines .2-3", "SA-*315")},
    {"page": "HTtexts", "entry": "HT 42 [+] 59", "has": ("SA-*315/RO",), "outcome": VAR,
     "kind": "a sign named otherwise", "records": ["HT42+59"], "edition": "partly", "group": "sign 315",
     "edition_text": "GORILA V 197's index reads 31-315 at HT 42[+]59.2 (R734's census; read again for this round)."
                     + _315_PARTLY,
     "why": _SA_RO.format(place=".2-3"), "check": ("variant", "HT42+59", "line .2", "SA-*315")},
    {"page": "HTtexts", "entry": "HT 42 [+] 59", "has": ("]OLE+U",), "outcome": SAME, "records": ["HT42+59"],
     "why": ".7-8: the same signs. In 2019 a red bar stood between the logogram and the break mark, in the same "
            "cell (']OLE+U {*610} | ['); it is gone, and the U of OLE+U is underlined, a new doubt mark. What the "
            "bar stood for, his page does not say",
     "check": ("token", "HT42+59", "OLE+U")},
    {"page": "HTtexts", "entry": "HT 9", "has": ("SA-*315/RO",), "outcome": VAR, "kind": "a sign named otherwise",
     "records": ["HT9a"], "edition": "partly", "group": "sign 315",
     "edition_text": "GORILA V 71's corrigendum to I 19 redraws the second sign, and V 197's index reads 31-315 at "
                     "HT 9a.1, the place that his homepage's list has as 9a.2 (R734's census; V 197 read again for "
                     "this round)." + _315_PARTLY,
     "why": _SA_RO.format(place="a.1"), "check": ("variant", "HT9a", "line .1", "SA-*315")},
    {"page": "HTtexts", "entry": "HT 62 [+] 73", "has": ("SA-*315/RO-QE[",), "outcome": CAND,
     "kind": "a sign named otherwise", "records": ["HT62+73"], "edition": "partly", "group": "sign 315",
     "edition_text": "GORILA I 117 prints the second sign of HT 73 .3 as a plain cross, RO, in both copies; GORILA "
                     "V has no corrigendum on the line (V 73's rows correct the fragment HT 62) and indexes the "
                     "group as 31-02-78[ (V 196), not under 31-315 (V 197: HT 9a.1, 17.2, 19.2, 42[+]59.2, and "
                     "]31-315 at HT 49a.4) (read for this round). The RO that he keeps is the edition's sign "
                     "there; the number that he now sets beside it is not",
     "why": "HT 73 .3's SA-RO-QE[ is SA-*315/RO-QE[ in the last state. All five places where the page of 2019 had "
            "the string SA-RO now have SA-*315/RO, and no SA-RO is left, so the change here may be the replacement "
            "of a string and not a reading of the place: GORILA reads RO at it, and the list on his homepage of "
            "the places where GORILA V cites *315 (HT 9a.2, 17.2, 19.2, 42[+]59.2, 49a.4 and KH 82.3) does not "
            "name it. The layer writes SA-RO-QE[, GORILA's reading, and nothing names Younger's later text",
     "check": ("token", "HT62+73", "SA-RO-QE[")},
    {"page": "HTtexts", "entry": "HT 33", "has": ("{*653}",), "outcome": NOTATION, "kind": "a break mark",
     "records": ["HT33"],
     "why": ".1: a break mark after the logogram *401VAS+*304, new in the last state (his log: 'HT 33.1 (final "
            "[)'). The layer's token is the logogram, and step H marks no logogram (R731's rule, by the user's "
            "decision of 2026-10-18)",
     "check": ("token", "HT33", "*401+*304")},
    {"page": "HTtexts", "entry": "HT 34", "has": ("MI+JA+RU", "SA+MU+KU"), "outcome": SAME, "records": ["HT34"],
     "why": ".5 and .6: Younger writes the two complex signs with '+' for his earlier hyphens, as the layer writes "
            "complex signs since R730. (His *550, MI+JA+RU, at .5 stands in both states against the layer's "
            "MI+JA+I, GORILA V's A 551: not a change, see NOTES)",
     "check": ("token", "HT34", "SA+MU+KU")},
    {"page": "HTtexts", "entry": "HT 38", "has": ("TELA+KU", "TELA+*312"), "outcome": SAME, "records": ["HT38"],
     "why": ".3: the sign numbers in braces gain their formulas (*535: 54+81; *536: 54+312), and the second row's "
            "braces lose 'TELA+KU;' (his log: 'superfluous second TELA+KU removed'): the same signs",
     "check": ("tokens", "HT38", ["TELA+KU", "2"])},
    {"page": "HTtexts", "entry": "HT 8", "has": ("cf. PS",), "outcome": NOT_T, "records": [],
     "why": "a remark: the site's name PSI becomes PSE in a cross-reference", "check": None},
    {"page": "HTtexts", "entry": "HT 8", "has": ("*188", "PA3" + CELL + "1"), "outcome": CAND,
     "kind": "the division into tokens; a numeral", "records": ["HT8b"], "edition": "partly",
     "edition_text": "GORILA V 70's corrigendum to I 17 sets *188 in the logogram column after SU PU2 (b.1) and "
                     "after PA3 (b.3), and sets a mark after PA3 in both copies: an upright stroke with a dot "
                     "beneath it, in the tabular copy outside the number column, whose numbers are Arabic figures "
                     "(read for this round; R734's census, rows 70-21 and 70-22, took it for an anomalous stroke, "
                     "perhaps an uncertain divider). GORILA V's index keeps the groups 58-29-188 (V 233) and "
                     "56-188 (V 226)",
     "why": "b.1 and b.3: *188 leaves the words SU-PU2-*188 and PA3-*188 for the logogram column, and a new row "
            "has PA3 in the logogram column with the numeral 1, underlined; the heading now cites GORILA V 70. The "
            "columns are the corrigendum's. The 1 can only be Younger's reading of the corrigendum's mark after "
            "PA3 as a doubtful unit; whether the mark is a unit, a divider or GORILA's mark for 'sic' is not "
            "decided here. R734 read the corrigendum and kept the two tokens by R730-03's rule (GORILA V's index "
            "keeps the groups), 'as Younger and every field do'. In the last state Younger's main table no longer "
            "does; the second table of the entry and his remarks at HT 63 and PSE Zb 1 still write SU-PU2-*188 and "
            "PA3-*188. Nothing on the record names either point",
     "check": ("tokens", "HT8b", ["SU-PU₂-*188", "1"])},
    {"page": "HTtexts", "entry": "HT 93", "has": ("]-KA",), "outcome": NOTATION, "kind": "a hyphen out of a break",
     "records": ["HT93a"], "edition": "with",
     "edition_text": "GORILA I 147 prints ]-KA 4, the hyphen after the break drawn in both copies (read for this "
                     "round)",
     "why": "a.9's ]KA is ]-KA in the last state, as GORILA prints it: KA ends a group whose beginning is lost "
            "(his new note: 'a.9: probably VIR]-KA'). The layer writes ]KA: step H's edge mark stands for the "
            "break, and the layer writes no hyphen out of a break (KH 8 .2 is ]TA for his ]-TA)",
     "check": ("tokens", "HT93a", ["]KA", "4"])},
    {"page": "HTtexts", "entry": "HT 93", "has": ("]vacat",), "outcome": SAME, "records": ["HT93b"],
     "why": "b.2: ]vacat moves one column: no sign", "check": None},
    {"page": "HTtexts", "entry": "HT 94", "has": ("*318-*306",), "outcome": SAME, "records": ["HT94a"],
     "why": "a.4: *318-*306 moves from the logogram column to the statement column: the same two signs, which the "
            "layer writes as one hyphenated token",
     "check": ("tokens", "HT94a", ["*318-*306", "11"])},
    {"page": "HTtexts", "entry": "HT 95", "has": (), "outcome": SAME, "records": ["HT95b"],
     "why": "b.2: the row loses two empty cells: the same bracketed bullet, which the layer writes as [?]",
     "check": ("token", "HT95b", "[?]")},
    {"page": "HTtexts", "entry": "HT 97", "has": ("SA-*332 E",), "outcome": VAR, "kind": "signs",
     "records": ["HT97b"], "edition": "partly",
     "edition_text": "GORILA I 159 prints three signs, SA and two more, none underdotted; GORILA V 73's corrigendum "
                     "repeats them with a dot under each. R734's census reads them SA *332 E (row 73-35), as "
                     "Younger does ('*31-*332 *704/E'). GORILA V's index lists SA alone at HT 97b (V 196) and, as "
                     "Younger notes, sign 332 by itself (V 301) (I 159, V 73 and V 196 read for this round; the "
                     "second and third sign were not identified from their shapes)",
     "why": "side b's SA-RA2, both signs underlined, is SA-*332 E in the last state, *332 and E underlined: 'I "
            "give the reading that GORILA draws', with the question whether it is a badly written SA-RA2. The "
            "three signs are GORILA's. The hyphen that joins SA and *332 into a group is Younger's, and he notes "
            "that GORILA V's index does not list that group. The layer writes SA-RA₂ and holds GORILA's SA, *332 "
            "and the fraction E as R732's open variant (OPEN_EDITION_VS_YOUNGER), whose source sets GORILA against "
            "Younger's SA-RA2 and quotes a remark of his page of 2019 that the last state drops",
     "check": ("variant", "HT97b", "token 0", "*332")},
    {"page": "HTtexts", "entry": "HT Wa 1582", "has": (), "outcome": HAS, "kind": "a text added",
     "records": ["HTWa1582"],
     "why": "the entry gains its text, KU; the record has it", "check": ("token", "HTWa1582", "KU")},
    {"page": "HTtexts", "entry": "HT Wa 1608", "has": (), "outcome": HAS, "kind": "a text added",
     "records": ["HTWa1608"],
     "why": "the entry gains its text, KU; the record has it", "check": ("token", "HTWa1608", "KU")},
    # ---------------------------------------------------------------------------------------- misctexts
    {"page": "misctexts", "entry": "IO Za 16", "has": (), "outcome": SAME, "records": ["IOZa16"],
     "why": "the line that restated the two faces as one ('.a-.b: ] AROM ...') is gone; the lines of face a and "
            "face b stand in both states with the same signs. The layer joins the word across the corner on "
            "Younger's reading (R730). R736's note names the change, and PR #14's texts name it at commit 9",
     "check": ("token", "IOZa16", "U-NA-RU-KA[-NA-SI")},
    {"page": "misctexts", "entry": "IO Za 2", "has": ("I-DA-",), "outcome": HAS, "kind": "a sign",
     "records": ["IOZa2"], "edition": "with",
     "edition_text": "GORILA V 19 reads DA (read on the page in R737)",
     "why": ".2's last word is I-DA and one unread sign in the last state, DA underlined. R737's step G7 wrote "
            "I-DA-[?]",
     "check": ("token", "IOZa2", "I-DA-[?]")},
    {"page": "misctexts", "entry": "KH 21", "has": ("*306-QE-",), "outcome": CAND, "kind": "signs",
     "records": ["KH21"], "edition": "against",
     "edition_text": "GORILA III 55 prints, after *306, a circle with a mark inside and then the break; its "
                     "tabular copy reads the circle as the numeral 100, underdotted ('marques indéterminées à "
                     "l'intérieur du cercle'). The apparatus of the normalised copy adds traces to the right of "
                     "the circle, 'peut-être' a sign with a dot under it, which is AB 10 (U) in GORILA V's table "
                     "of signs (p. XXII); GORILA V 78's corrigendum replaces that sign by another, underdotted, "
                     "which matches AB 51 (DU) in the same table. No page reads the circle as QE (III 55, V 78 "
                     "and V p. XXII read for this round; the two signs identified by their shapes)",
     "why": ".3's *306-QE-DU[ is *306-QE-U[ in the last state, QE and the third sign underlined in both. The "
            "third sign of 2019, and of the record, is the sign of GORILA V 78's corrigendum, which he did not "
            "cite (his heading names GORILA III alone, and his remark of 2019 was that GORILA 'gives no "
            "interpretation of the second sign'); the later U is the sign of GORILA III 55's apparatus, which the "
            "corrigendum replaced (his remark now: GORILA gives 'a doubtful interpretation of the second sign, "
            "*10 U'). In both states QE is Younger's own for the "
            "circle that GORILA reads as the numeral 100. So the layer's *306-QE-DU[ joins into one word a sign "
            "that only Younger reads and a sign that GORILA offers as 'perhaps', in its apparatus. Nothing on the "
            "record names GORILA's text or Younger's later U",
     "check": ("token", "KH21", "*306-QE-DU[")},
    {"page": "misctexts", "entry": "KH 54", "has": (), "outcome": NOT_T, "records": ["KH54"],
     "why": "a new remark ('.1: E = fraction, 1/4'), not a line of the text",
     "reading": ".1: 'E = fraction, 1/4': how the E of his ]*303+E {*626} is to be read; the record writes the "
                "complex sign CYP+E",
     "check": ("token", "KH54", "CYP+E")},
    {"page": "misctexts", "entry": "KH 8", "has": ("*303",), "outcome": SAME, "records": ["KH8"],
     "why": ".3: the capture of 2019 leaves the cell of *303 open, and the last state closes it: the row loses an "
            "empty cell, and its signs are the same (*303 and the fraction E, the record's CYP and its fraction)",
     "check": ("tokens", "KH8", ["CYP", "¹⁄₄"])},
    {"page": "misctexts", "entry": "KH 8", "has": ("*510",), "outcome": SAME, "records": ["KH8"],
     "why": ".4: *510 is written out as QA+[?]+PU {*510}, QA underlined: the same complex sign, the layer's "
            "QA2+[?]+PU",
     "check": ("token", "KH8", "QA2+[?]+PU")},
    {"page": "misctexts", "entry": "KH 82", "has": ("*315",), "outcome": CAND, "kind": "a sign named otherwise",
     "records": ["KH82"], "group": "sign 315",
     "why": ".3's ]*315 is ]*315/RO in the last state, RO underlined: the same sign, whose number now has RO "
            "beside it, as he now writes the sign at HT 9, 17, 19, 42[+]59 and 73, where the number came to stand "
            "beside RO (his log, 30 April 2023: 'I cite sign *315 as *315/RO'). The layer writes the sign's number, "
            "*315, and nothing names his RO",
     "check": ("token", "KH82", "*315")},
    {"page": "misctexts", "entry": "KH 94", "has": ("QA+[ ]+PU",), "outcome": VAR, "kind": "a sign's number",
     "records": ["KH94"],
     "why": ".1: the complex sign gains its number in the row, {*510}, and the note of 2019 that proposed it "
            "('perhaps QA2+[?]+PU {*510}') is gone. The layer writes QA+[?]+PU and holds the identification as A "
            "510 as R730's open variant, whose source quotes that note: it quotes his page of 2019",
     "check": ("variant", "KH94", "line .1", "perhaps QA2+[?]+PU")},
    {"page": "misctexts", "entry": "KN Wb 33", "has": ("QA-KI-SE-NU-",), "outcome": NOT_T, "records": ["KNWb33"],
     "why": "a line of a new remark, not the transcription: the two inscriptions 'can be read as one', "
            "QA-KI-SE-NU-[, side b from right to left (COMMENTARY_READINGS). His lines for the two sides stand as "
            "before (a: QA-KI[, b: NU-SE-[), and so does the layer",
     "check": ("tokens", "KNWb33", ["QA-KI[", NL, "NU-SE["])},
    {"page": "misctexts", "entry": "KN Wc 43", "has": (), "outcome": SAME, "records": ["KNWc43"],
     "why": "the table leaves the entry for the new entry KN Wy 43, with the same text (MOVED)",
     "check": ("flag", "KNWc43", "bracket_token_undetermined")},
    {"page": "misctexts", "entry": "PE Ws", "has": (), "outcome": NOT_T, "records": ["PEWs"],
     "why": "the entry's opening words, not its text ('(HM)' gains 'nodule unspecified')", "check": None},
    {"page": "misctexts", "entry": "PE Zb 7", "has": ("]-A",), "outcome": SAME, "records": ["PEZb7"],
     "why": "the first line gains its label, '.a:': the same sign", "check": ("token", "PEZb7", "]A")},
    {"page": "misctexts", "entry": "PE Zb 7", "has": ("JA-WA-",), "outcome": VAR, "kind": "signs",
     "records": ["PEZb7"],
     "why": ".b's JA-WA-PI 1 is JA-WA-VIR (100/102) and a bracketed bullet in the last state. R737 recorded it as "
            "an open variant; the text does not change without Hallager 2008",
     "check": ("variant", "PEZb7", "line .b", "JA-WA-VIR")},
    {"page": "misctexts", "entry": "PE Zg 5", "has": (), "outcome": SAME, "records": ["PEZg5"],
     "why": "the line of text leaves the entry for the new entry PE Wy 5, where it is the same (MOVED)",
     "check": ("tokens", "PEZg5", ["OLE", "*307", "1"])},
    {"page": "misctexts", "entry": "PK Zb 24", "has": (), "outcome": CAND, "kind": "a text removed",
     "records": ["PKZb24", "PKZg22"],
     "why": "the entry's one line of text, VINum, is gone: the last state says only that the object is 'probably "
            "the same amphora handle as Zg 22 below', and PK Zg 22 gains the matching remark, where it is a "
            "'pithos handle', with Del Freo and Zurbach's name for it, PK Wy 22. Both records hold VIN (PK Zb 24 "
            "links an edition of its own, not read), and nothing says that Younger takes the two for one object",
     "check": ("token", "PKZb24", "VIN")},
    {"page": "misctexts", "entry": "PH 13", "has": (), "outcome": SAME, "records": ["PH13b"],
     "why": "side b's label: 'side' becomes 'edge'", "check": ("token", "PH13b", "*356")},
    {"page": "misctexts", "entry": "PH 2", "has": (), "outcome": NOT_T, "records": ["PH2"],
     "why": "a remark on .1's numeral ('1 or [bullet]': a numeral or a divider), which gives way to a longer one "
            "(COMMENTARY_READINGS). The row of the text keeps the 1, as the layer does. R736's note names the "
            "change, and PR #14's texts name it at commit 3",
     "check": ("r736_note", "REVISION_NOTES", "PH 2", "The alternative of 2019 on .1")},
    {"page": "misctexts", "entry": "PH 22", "has": ("E E[",), "outcome": CAND,
     "kind": "signs; the side of the break", "records": ["PH22a"], "edition": "against",
     "edition_text": "GORILA I 311 prints the break on the left and the fraction J twice, ']J J' as Younger wrote "
                     "it in 2019; it has no apparatus (read for this round)",
     "why": "side a's ]J J is E E[ in the last state. His remark has GORILA read '[J J' and finds two quarters "
            "the better sense. A reading of Younger's own against GORILA's, in the signs and in the side of the "
            "break. The record's glyphs are GORILA's (a lacuna, then J twice), and nothing names the later reading",
     "check": ("token", "PH22a", "\U0001076b\U00010746\U00010746")},
    {"page": "misctexts", "entry": "PH 6", "has": (), "outcome": SAME, "records": ["PH6"],
     "why": ".1's two rows, I-NA-WA with its divider and A-RI, are one row: the same signs. The layer keeps two "
            "token lines, as the record has them",
     "check": ("tokens", "PH6", ["I-NA-WA", DIVIDER, NL, "A-RI"])},
    {"page": "misctexts", "entry": "PH 9", "has": ("VAS VINa",), "outcome": CAND,
     "kind": "a numeral; a sign's number withdrawn", "records": ["PH9b"], "edition": "partly",
     "edition_text": "GORILA I 298 prints a numeral 1 between the logograms and the two fractions of side b, in "
                     "both copies (read for this round); GORILA V 314 cites *412VAS at PH 9b (Younger's remark; "
                     "not read)",
     "why": "side b, now labelled 'b1-2', gains the numeral 1 before its two fractions, which GORILA prints and "
            "the record has. And the vase sign loses its number, which was underlined in 2019: his new remark "
            "says that GORILA V 314 cites *412VAS at PH 9b, 'but the drawing is obviously of an animal-head "
            "rhyton'. The layer's token keeps "
            "the site's label of the sign, *412-VS, and nothing names his doubt",
     "check": ("tokens", "PH9b", ["*412-VS-VIN", "1"])},
    {"page": "misctexts", "entry": "PH 9", "has": ("*317-QE-*353",), "outcome": CAND, "kind": "a break mark",
     "records": ["PH9a"], "edition": "against",
     "edition_text": "GORILA I 298 prints no break before the group of side a, in either copy (read for this "
                     "round)",
     "why": "side a's *317-QE-*353 is ]|*317-QE-*353 in the last state: a break mark and a bar before the group. "
            "What the bar stands for, his page does not say; the row's label is now 'a1-2', two lines to the side, "
            "where GORILA prints one. The record's glyphs have no lacuna there, the layer writes none, and nothing "
            "names the later text",
     "check": ("token", "PH9a", "*317-QE-*353")},
    {"page": "misctexts", "entry": "PS Za 2", "has": (), "outcome": SAME, "records": ["PSZa2"],
     "why": "the labels of the two lines name the fragments otherwise; the signs are the same", "check": None},
    {"page": "misctexts", "entry": "ZA 1", "has": (), "outcome": SAME, "records": ["ZA1a", "ZA1b"],
     "why": "the table gains a column, 'transaction term'. I+[?] {*516} (a.1) and ZA (a.2), which stood in the "
            "logogram column, stand in it; FIC and GRA stay logograms. The same signs: Younger classes two of "
            "them otherwise, and the layer's token lists hold no such class",
     "check": ("tokens", "ZA1a", ["ZA", "5"])},
    {"page": "misctexts", "entry": "ZA Wa 36", "has": (), "outcome": NOT_T, "records": [],
     "why": "the museum number gains a reference", "check": None},
    {"page": "misctexts", "entry": "ZA Wa 38", "has": (), "outcome": NOT_T, "records": [],
     "why": "the museum number gains a reference", "check": None},
    {"page": "misctexts", "entry": "ZA Wb 37", "has": (), "outcome": NOT_T, "records": [],
     "why": "the museum number gains a reference", "check": None},
    {"page": "misctexts", "entry": "ZA Zg 34", "has": (CELL + "A" + CELL + "60",), "outcome": CAND,
     "kind": "a sign", "records": ["ZAZg34"],
     "why": "the weight's sign, TELA in 2019 after Raison-Pope 1994, is A in the last state: 'JGY would amend "
            "Raison-Pope (TELA 60) to read a haftless double ax set vertically'. TELA and 60 were underlined; A "
            "and 60 are not. The record writes WA, the site's label of the sign that is TELA as a logogram (AB "
            "54), and nothing names the later reading. Raison-Pope 1994 is not held; not in GORILA",
     "check": ("tokens", "ZAZg34", ["WA", "60"])},
    {"page": "misctexts", "entry": SECTION_MARK + "TEL HAROR, ISRAEL", "has": (), "outcome": NOT_T, "records": [],
     "why": "a section's title: Tel Haror becomes Haror", "check": None},
    # ------------------------------------------------------------------------------- renamed entries
    {"page": "misctexts", "entry": "PE Zg 6", "has": ("I-NA-", "TA-NA-MA-JE"), "outcome": LEAD,
     "kind": "dividers", "records": ["PEZg6"],
     "why": "the entry is PE 6 in the last state, a 'folded half, page tablet'. Each of its two words gains a "
            "divider; the unread sign of I-NA-[bullet]-TE stays. The record has no divider. R736's note names the "
            "rename and the dividers, and R737's note of leads holds them",
     "check": ("r737_note", "leads (R737)", "PE Zg 6: in Younger's last")},
    # of the two rulings of 2019 the one after the second word is drawn with thirteen underscores and the one after
    # the first with twelve: the string of thirteen takes the second (no word of the line before a ruling can be
    # used, a ruling is an item of its own)
    {"page": "misctexts", "entry": "PE Zg 6", "has": ("inf mut", "_____________"), "outcome": CAND,
     "kind": "a ruling", "records": ["PEZg6"],
     "why": "the ruling after the second word is gone, and 'inf mut' (broken below) stands in its place. The "
            "record has a ruling after each word, and no note names the change",
     "check": ("tokens", "PEZg6", ["TA-NA-MA-JE", NL, "\u2014"])},
    {"page": "misctexts", "entry": "PE Zg 6", "has": (), "outcome": SAME, "records": ["PEZg6"],
     "why": "the ruling after the first word is drawn with other characters: the same ruling, which the record has",
     "check": ("tokens", "PEZg6", ["I-NA-[?]-TE", NL, "\u2014"])},
    {"page": "misctexts", "entry": "KN Wa 40", "has": (), "outcome": FLAG, "kind": "a name; the layout",
     "records": ["KN49"],
     "why": "the entry is KN 49 in the last state, and its text is a table row: the same bullet and L. R737's flag "
            "on KN 49 names the rename and the bullet",
     "check": ("flag", "KN49", "divider_or_unread_sign")},
    {"page": "misctexts", "entry": "SAM Wa 1", "has": (), "outcome": FLAG,
     "kind": "a seal's text; the layout", "records": ["SAMWa1"],
     "why": "the entry is SA Wa 1 in the last state. Its table now has the Linear A text on face a (TE 10 K, "
            "'retrograde'), which is the same and which the layer holds, and the seal's Hieroglyphic text on face "
            "b, read A-SA where 2019 had 'H: JA-SA <-SA-RA>'. The layer holds no seal text: R732 took it out, and "
            "its flag script_mixed names the seal's text in the words of his page of 2019 ('H: JA-SA <-SA-RA>', "
            "with A-SA from his Hieroglyphic commentary). PR #14's build keeps JA-SA as a token of the record",
     "check": ("flag", "SAMWa1", "script_mixed")},
    {"page": "misctexts", "entry": "SAM We 4", "has": (), "outcome": CAND, "kind": "a text removed",
     "records": ["SAMWe4"],
     "why": "the entry is SA We 4 in the last state, and its line 'b. A+TE (or A609=A302+A, or A+A303)' is gone: "
            "the entry now describes the seal impression alone, with '(A ?)' beside its left part. The record "
            "holds one token, *800, and nothing says that Younger no longer prints a text",
     "check": ("token", "SAMWe4", "*800")},
]

# COMMENTARY hunks that state or bear on a reading (the rest are counted only): (page, entry, a string of the new
# or old text, what it says). Each must match a COMMENTARY hunk.
COMMENTARY_READINGS = [
    ("HTtexts", "HT 8", "SU-PU2 *188 1",
     "b.1: the remark on the number writes SU-PU2 and *188 apart, as the row now does (see CHANGES)"),
    ("HTtexts", "HT 11", "the total (19) is lost",
     "a.3-5: 'the total (19) is lost at the beginning of b.1': a numeral that Younger restores in the break before "
     "]DE-NU. The layer writes the break and no numeral"),
    ("HTtexts", "HT 93", "are of equal size and separated",
     "a.1: the remark of 2019 that GRA and PA3 stand apart there, 'of equal size and separated', where the rest of "
     "the tablet has them in ligature, is gone; the new text still reads 'PA3-NI-NA GRA PA3' at a.1. The layer "
     "writes GRA+PA3 there, GORILA V's A 577 (R730's step G2, by the user's decision of 2026-10-14)"),
    ("HTtexts", "HT 93", "a.9: probably VIR]-KA",
     "a.9: the group that ends in ]-KA is 'probably VIR]-KA' (see CHANGES)"),
    ("HTtexts", "HT 93", "now identified collectively by logogram as KA",
     "a.9: the new summary of the tablet takes KA as a logogram for 'the 4 containers'"),
    ("HTtexts", "HT 95", "trace of a sign with curved top",
     "b.2's unread sign: 'trace of a sign with curved top, probably GRA, *315, or KA'. The layer writes [?] (R732); "
     "R708 read GORILA's page there (one illegible sign without quantity)"),
    ("HTtexts", "HT 97", "I give the reading that GORILA draws",
     "side b: why the transcription now has GORILA's three signs, and the question whether they are a badly "
     "written SA-RA2 (see CHANGES)"),
    ("HTtexts", "HT 123+124", "Montecchi 2010: 21 n. 38",
     "b.1: Montecchi 2010 reads *312 as *20 (ZO); Younger's row keeps *312, as the layer does"),
    ("HTtexts", "HT Wc 3004", "SU-NI-KA",
     "the reading SU-NI-KA of Brice and Nagy against GORILA's TA-NI-KA, which Younger keeps, as the layer does"),
    ("HTtexts", SECTION_MARK + "HAGHIA TRIADA", "also appears on six other tablet",
     "the new introduction to the Haghia Triada tablets lists KU-PA3-NU on six other tablets, 'HT 42.3?' among "
     "them; the layer writes KU[ at HT 42[+]59 .3, and the source of an open variant there quotes GORILA I 81's "
     "apparatus, 'Traces compatibles avec PA3 NU' (R734)"),
    ("misctexts", "ARKH Zc 8", "*306-TA-JE may be",
     "the remark names the reading *306-TA-JE as a possible personal name, and its cross-reference to HT 115b.3 "
     "reads *306-TU-JA where it read *306-TA-JA; the layer reads *306-TA-JE here and *306-TU-JA there"),
    ("misctexts", "GO Wc 1", "6-syllabogram word",
     "verso: the word of six signs is written across three lines, two signs to a line (A-SA, SU-MA, I-SE); the "
     "record's token is A-SA-SU-MA-I-SE"),
    ("misctexts", "IO Za 10", "JGY hypothesizes",
     "the hypothesis that the word before ]A-SA-SA-RA-ME ended in -I is gone from the entry, which is IO Zb 10 in "
     "the last state"),
    ("misctexts", "KE Zb 5", "Sign 60 RA faces left",
     "the ligature that GORILA V lists as its only *595: the remark now says that RA faces left in it and right in "
     "the two examples of *594 (ZA 6b.2, ZA 15b.3); the observation of 2019 on the photograph is gone. The "
     "layer's token is VIN+RA, which names neither number"),
    ("misctexts", "KH 100", "*352 seems certain",
     ".1: '*352 seems certain', with a second occurrence of the sign on KH Wc 2100, whose own remark changes to "
     "match, and '*306 may be A2'. The layer reads *352-*306["),
    ("misctexts", "KH 21", "doubtful interpretation of the second sign",
     ".3: GORILA's comment on the second sign after *306, 'a doubtful interpretation' as U (see CHANGES)"),
    ("misctexts", "KN Wb 33", "can be read as one",
     "the two inscriptions read as one group, QA-KI-SE-NU-[ (see CHANGES)"),
    ("misctexts", "KN Wb 33", "In Evans, the first Linear A inscription",
     "the same new remark sets Evans against GORILA: in Evans the first inscription is 'really only a single sign "
     "QA followed by what looks like a bull-head rhyton', and GORILA's sealing 'looks like it is missing its right "
     "edge'. That bears on the break marks of the record's QA-KI[ and NU-SE["),
    ("misctexts", "KN Zb <27>", "16 is certain",
     "the numeral after VINa: 'of the number, 16 is certain' for 'only 6 is certain'; Christakis's 117 is said to "
     "follow 'a misreading by Olivier'. The transcription line is the same (17)"),
    ("misctexts", "PE Zb 7", "a small arc at its base",
     "line b's last sign, 'the number 1' of 2019: 'a small arc at its base might refer to sign *60, RA?' (see "
     "CHANGES: the row now ends in a bracketed bullet)"),
    ("misctexts", "PH 12", "13 and 22",
     "the double fraction 'recurs on PH 13 and 22': the cross-reference that goes with PH 22a's new E E (see "
     "CHANGES)"),
    ("misctexts", "PH 13", "12 and 22",
     "the double fraction 'recurs on PH 12 and 22': the cross-reference that goes with PH 22a's new E E (see "
     "CHANGES)"),
    ("misctexts", "PH 2", "slightly curved up-stroke",
     ".1's numeral: the mark may be an up-stroke of RA, or the numeral 1 (see CHANGES)"),
    ("misctexts", "PH 2", "finishes the word started",
     ".2 'finishes the word started at the end of line .1, with -O-DI-KI': Younger sets RA at the end of line .1. "
     "The layer sets the line break before RA-O-DI-KI"),
    ("misctexts", "PH 6", "ends in the consonant -S",
     ".4: A-RI is read as a tag after each of the three words, so that 'I-DA-PA3-I-S ends in the consonant -S': a "
     "division of the row's I-DA-PA3-I-SA-RI, which the record writes as one token"),
    ("misctexts", "PH 22", "GORILA reads the fraction as",
     "side a: Younger's E E[ against GORILA's reading (see CHANGES)"),
    ("misctexts", "PH 9", "animal-head rhyton",
     "side b's vase sign: GORILA V 314's *412VAS doubted (see CHANGES)"),
    ("misctexts", "TEL Zb 1", "marked the transcription of the ligature",
     "why the ligature TELA+TE is now underlined: GORILA V's ligatures with TELA and VIN 'leave a rectangular "
     "space at the top', unlike the closed box on the sherd; 'the BOS, however, is clear'. The record's tokens "
     "are MU, WA-TE and NI, the site's labels of the three signs, and carry no note of the doubt"),
    ("misctexts", "ZA Zg 34", "JGY would amend Raison-Pope",
     "the weight's sign read as a double ax, A, for TELA (see CHANGES)"),
]

# Entries that only the last state has, after RENAMES: name -> (outcome, records, what the entry holds[, other]).
# Outcomes: NO_TEXT (the entry prints no transcription; no record of the name, or its token lists are empty),
# RECORD_HAS_TEXT (the entry prints none, and the record of the name holds a text from a source of its own),
# LAYER_HAS_IT, CANDIDATE (the record's text differs from the entry's), NOT_IN_CORPUS (the entry prints a text and
# no record holds it), MOVED (the text of an entry of 2019 under a new name, see MOVED), CROSS_REFERENCE. 'other'
# names a record that the entry's name finds among the layer's names and that is not the entry's object.
_DFZ = "Del Freo and Zurbach 2011"
ADDED = {
    "HTtexts": {
        "HT 148 - 153": ("NO_TEXT", [], "small fragments incorporated into other tablets"),
    },
    "misctexts": {
        "ARKH Zb <10>": ("NO_TEXT", [], _DFZ + ", 86: 'Inscription not published'",
                         {"ARKHZc8": "the record of ARKH Zc 8, the painted larnax rim, carries ARKH Zb <10> as a "
                                     "second name; " + _DFZ + ", 86, list the two as two documents, the second "
                                     "unpublished"}),
        "CR Wc 2": ("NO_TEXT", [], _DFZ + ", 86: an uninscribed roundel; Younger brackets the name"),
        "DRA Zg 1": ("RECORD_HAS_TEXT", ["DRAZg1"],
                     _DFZ + ", 86: 'doubtful inscription'; Younger prints no reading. The record holds DA-DU-*301[, "
                     "links an edition of its own (not read) and carries no note of the doubt"),
        "IN Zb 1": ("LAYER_HAS_IT", ["INZb1"], "NU-RO; the record has it. The entry cites " + _DFZ + ", 86, where "
                                               "the document is marked doubtful, and does not say so"),
        "KAST Wy 1": ("NO_TEXT", [], _DFZ + ", 87: unpublished"),
        "KE 6": ("NO_TEXT", ["KE6"], _DFZ + ", 87: an uninscribed fragment of a tablet; the record's token lists "
                                     "are empty"),
        "KE Zb": ("NOT_IN_CORPUS", [], "Kea Mus. 283, a clay disc 'incised with Linear A WE or fraction D': one "
                                       "sign, no record"),
        "KN Wy 40": ("CROSS_REFERENCE", ["KN49"], "'see above, KN 49'"),
        "KN Wy 43": ("MOVED", ["KNWc43"], "the text of KN Wc 43, the same (a: vestigia, b: a bracketed bullet)"),
        "KN Zb, sherd <53>": ("RECORD_HAS_TEXT", ["KNZb56"],
                              "a reference only (CTLA 238, KN Z 36; " + _DFZ + ", 89). The record KN Zb 56 carries "
                              "the names KN Z 36 and KN Zb <53> and holds RO-VIR+KA"),
        "KN Zb 57": ("NOT_IN_CORPUS", [], "a jug (Kanta 2018, 278, no. 56; MM IIIB): PO-ZU-QI; no record"),
        "KN Ze <56>": ("RECORD_HAS_TEXT", ["KNZe56"],
                       _DFZ + ", 89: '?\"doubtful document\"' (Younger's words); he prints no reading. The record "
                       "holds O-DA[ and carries no note of the doubt"),
        "KN Zg 58": ("NO_TEXT", [], "a steatite amygdaloid (HM 843; CMS II 3, no. 23) 'with two lines of "
                                    "Hieroglyphic signs'",
                     {"KNZg58": "another object under the same name: the record KN Zg 58 is an ivory object of "
                                "Kanta, Nakassis, Palaima and Perna 2024, and holds no text"}),
        "KN Zg no no.": ("NO_TEXT", [], "an amygdaloid (CMS II 3, no. 23, the number of his KN Zg 58): 'at the "
                                        "top, 4 small signs', not read"),
        "KN Zh no no.": ("NO_TEXT", [],
                         "an ivory band with a handle, the 'Sceptre' of Kanta 2018: Younger prints no text ('Kanta "
                         "will be publishing the Linear A text'). The corpus holds an ivory object from Knossos as "
                         "KN Zg 57a, 57b and 58 (Kanta, Nakassis, Palaima and Perna 2024); that it is this object "
                         "is likely and was not checked"),
        "LACH Za 1": ("CANDIDATE", ["LACHZa1"],
                      "a.1 ']MI* RI-DA-U', the logogram SE and the fractions J E; the heading cites " + _DFZ +
                      ", 89: 'doubtful inscription'. The first edition (Finkelberg, Uchitel and Ussishkin 1996, "
                      "197) prints '-m]i(?) ' ri-da-u ' SE JE[', with SE as the commodity and JE (*732) as one "
                      "fraction sign (198, 203). The record's glyphs are SE and the fraction sign A 732, which "
                      "the layer labels ³⁄₄ in 23 other tokens; its transliteration joins the two as a word, "
                      "SE-JE, and marks no break. The edition and Younger agree against the transliteration in "
                      "that SE is a logogram followed by a fraction. They differ in the fraction (one sign JE, or "
                      "J and E), in the break after it, which Younger does not print, and in the edition's two "
                      "word dividers, which the record has and Younger does not print (the edition read for "
                      "this round)"),
        "MA Zb 15": ("CANDIDATE", ["MAZb15"],
                     "a jug base (Pelon 1995): '*405VAS+E?'. The record writes *405-VS-*906: the vase sign with an "
                     "adjunct that the site numbers *906, where Younger reads E with a question mark. Nothing on "
                     "the record names his reading; Pelon 1995 is not held"),
        "MO Zb 4": ("NO_TEXT", [], _DFZ + ", 90: unpublished"),
        "PE Wy 5": ("MOVED", ["PEZg5", "PEWy5"],
                    "the text of PE Zg 5, the same (OLE *307 1 J); the new entry says '(formerly PE Zg 5)'. So the "
                    "name has a source now, and Younger takes the two for one object, as R734's duplicate flag "
                    "concluded from the pictures; the layer's sentences 'PE Wy 5 has no source' (the flag of PE Wy "
                    "5) and 'not in GORILA, Younger or SigLA' (quoted in PE Zg 5's variant) were written from his "
                    "page of 2019"),
        "PK Za 27": ("CANDIDATE", ["PKZa27"],
                     "'a-b:] • JA-SA-SA-RA-ME • U-NA-KA-[', U underlined. The first edition (Knappett, Del Freo "
                     "and Zurbach 2017, 78) prints a divider before and after JA-SA-SA-RA-ME, which runs across "
                     "faces a and b, then U (underdotted), NA and KA and a break, with 'traces at right "
                     "compatible with' NA; NA-SI is its restoration (79). The record has no divider and writes "
                     "U-NA-KA-NA-SI whole. The edition and Younger agree against the record (the edition read "
                     "for this round). R736 found the dividers, and R737's note of leads holds them"),
        "PK Zb 26": ("RECORD_HAS_TEXT", ["PKZb26"], _DFZ + ", 91: unpublished. The record holds TO-PA3-DI"),
        "POR Zf 2": ("RECORD_HAS_TEXT", ["PORZf2"], _DFZ + ", 91: unpublished. The record holds TU-PI-TA"),
        "SA Wc 1": ("NOT_IN_CORPUS", [], "a roundel from Samothrace (CMS VS 1B no. 326): 'Linear A KA at left, "
                                         "Hieroglyphic A-SA at right'; no record"),
        "SA Wc 2": ("NO_TEXT", [], "a roundel from Samothrace with a Hieroglyphic seal text only (A-SA)"),
        "VRY Zb 2": ("RECORD_HAS_TEXT", ["VRYZb2"],
                     _DFZ + ", 93: 'isolated sign (unpublished)'. The record holds two signs, PO-SA, and links "
                     "an edition of its own (not read)"),
        "ZA Zb <39>": ("NO_TEXT", ["ZAZb39"], _DFZ + ", 93: unpublished; the record's token lists are empty"),
        SECTION_MARK + "DRAMA": ("NO_TEXT", [], "a section heading"),
        SECTION_MARK + "INATOS, CAVE OF EILEITHYIA": ("NO_TEXT", [], "a section heading"),
        SECTION_MARK + "KASTELLI PEDIADOS": ("NO_TEXT", [], "a section heading"),
        SECTION_MARK + "LACHISH, ISRAEL": ("NO_TEXT", [], "a section heading"),
    },
}
ADDED_OUTCOMES = ("NO_TEXT", "RECORD_HAS_TEXT", "LAYER_HAS_IT", "CANDIDATE", "NOT_IN_CORPUS", "MOVED",
                  "CROSS_REFERENCE")

# Part 3: entries of the page of 2019 of which the copy lacks an item or the name: name -> (class, note).
_FURNITURE = ("PAGE_FURNITURE", "the links at the foot of Younger's page, which follow its last entry")
COPY_NOTES: dict = {
    "Types of Supports": ("OTHER_BLOCK", "the heading opens both of Younger's pages, and the copy's page is the "
                                         "block of misctexts (R736): the block of HTtexts has 'Zc = inked "
                                         "inscriptions' for its 'Zc = painted inscriptions'"),
    "HT 72": ("LACKS_REMARK", "the cross-reference that ends the entry ('For HT 73, see HT 62[+]73 and 73[+]62, "
                              "above.')"),
    "HT Wa 1321": ("LACKS_REMARK", "the remark on the nodules HT Wa 1322-1470 that follow, 'all of which list KA'"),
    "HT Zd 155, 156, 157": ("LACKS_REMARK", "the line that introduces P. Militello's observations on the graffiti"),
    "Notes to HT Zd 155-157:": (
        "LACKS_REMARK", "the heading and the first five paragraphs of Younger's notes on the three graffiti, "
                        "which no page of the copy holds: on the repetitions MA-MA and TI-TI, on WI-JA- and A-JU, "
                        "on NE and *319 ('It is tempting to see 156's NE and *319 as the same sign'), on the NA of "
                        "155, and the opening of Pope's arithmetical progression. The copy's page HTZd155 holds "
                        "the rest. The paragraphs bear on HT Zd 155-157's NE and *319, which R732's step G4 reads"),
    "HT Zf 163": ("LACKS_NAME", "no page of the copy holds the entry's name and heading. Its text, DA, stands on "
                                "the page HTZd155 after Younger's notes on the graffiti and before the heading of "
                                "HT Zf 164, with nothing that says whose it is. The record HT Zf 163 reads DA"),
    "HT Zg 163": _FURNITURE,
    "ZO ZA 1": _FURNITURE,
    "SKO Zc 1": ("LACKS_TRANSCRIPTION", "both lines of Younger's transcription ('fragment 1: ]vest. • "
                                        "NA-TU-*301-NE[' and 'fragment 2: ]QA-KI-TI['): the page holds the heading "
                                        "and the remark on fragment 1. R738 recorded fragment 2's reading as an "
                                        "open variant"),
}
# Part 3 the other way round: pages of the copy that hold text which the captures of 2019 do not: page -> (class,
# note)
REVERSE_NOTES = {
    "HT85": ("HOMEPAGE", "after the entry as the capture of 2019 has it, the page holds Younger's analysis of the "
                         "tablet ('Analysis of HT 85 (thanks to Brent Davis for relating side b to side a): ...'), "
                         "a passage of his homepage and of neither capture of his page of texts: the copy is not a "
                         "copy of the two pages of texts alone. The passage holds no line of transcription"),
    "IOZb10": ("LATER_STATE", "the page's heading, 'IO Zb 10 ... terracotta', is that of the last state, and the "
                              "remark under it is the one of 2019 that the last state drops: a state between the "
                              "two captures. Younger's log dates the correction of IO Za 10 to IO Zb 10 to 21 "
                              "April 2019, five days after the capture. The copy also holds a page IO Za 10 with "
                              "the capture's text; the corpus's record is IO Zb 10"),
}
# the section introductions of 2019 of which no page of the copy holds an item: (page, section) -> what is lacking
COPY_SECTION_NOTES = {
    ("HTtexts", "HAGHIA TRIADA"): "the introduction to the Haghia Triada tablets: their findspots after Schoep "
                                  "2002 and Militello, the remark that PH(?) 31 is probably from HT, and the "
                                  "attribution of scribes; no page of the copy holds it",
    ("misctexts", "KEA"): "a reference for the peg sealing (CMS V no. 479)",
    ("misctexts", "MOKHLOS"): "Brogan's note on two inscribed sherds, which introduces MO Zb 2? and MO Zb 3?",
    ("misctexts", "PSEIRA"): "the reference for the two pithoi (Floyd 1995)",
    ("misctexts", "SYME"): "the reference to Muhly and Olivier 2008 and the note 'Olivier presents the documents "
                           "in drawings and in transnumeration; JGY has transliterated the signs': the copy does "
                           "not say that Younger's readings of the Syme documents are his transliteration of "
                           "Olivier's sign numbers",
    ("misctexts", "THERA"): "references for the tablets, the ostracon and the sealings from Akrotiri",
}

# Part 4: the entries of the last state that cite Del Freo and Zurbach 2011 (BCH 135, 'Liste des documents et des
# éditions princeps respectives') with a status (doubtful, uninscribed, unpublished: twenty) or for the name alone
# (renamed: four). One of the twenty, HAR Zb 1, also speaks of its name. Page 86 is the one page of the list that
# is held (the page image that R737 read for CR Zg 3; read again for this round, and by the review): 'page_86'
# says what it prints. The
# other pages are cited from Younger. Each: the entry's name in the last state, a quote of the entry that must be
# there and must be new, the page, what page 86 prints, the record, a note.
DEL_FREO = [
    {"entry": "ARG Zg 1", "quote": "Del Freo & Zurbach 2011, 86: doubtful inscription", "page": 86,
     "page_86": "'ARG fr. pierre', marked doubtful; 'inédit' (note 40: Protonotariou-Deilaki 1990, 81, fig. 28, "
                "the figure that Younger's entry cites)", "record": "ARGZg1", "status": "doubtful"},
    {"entry": "ARKH Zb <10>", "quote": "Inscription not published", "page": 86,
     "page_86": "'ARKH Zb <10>', 'inédit' (note 41: only the vase's profile is published); not marked doubtful",
     "record": None, "status": "unpublished",
     "note": "the record ARKH Zc 8 carries the name as a second name (ADDED)"},
    {"entry": "ARM Zg 1", "quote": "Del Freo & Zurbach 2011, p. 86 \"doubtful inscription\"", "page": 86,
     "page_86": "'ARM Zg 1', marked doubtful", "record": "ARMZg1", "status": "doubtful"},
    {"entry": "CR Wc 2", "quote": "uninscribed roundel", "page": 86,
     "page_86": "'{CR Wc 2}', excluded: 'Anépigraphe'", "record": None, "status": "uninscribed"},
    {"entry": "CR Zg 3", "quote": "Del Freo & Zurbach 2011, p. 86", "page": 86,
     "page_86": "'CR (?) Zg 3', marked doubtful", "record": "CRZg3", "status": "doubtful",
     "note": "R737's flag attribution_disputed"},
    {"entry": "DRA Zg 1", "quote": "\"doubtful inscription\"", "page": 86,
     "page_86": "'DRA Zg 1', marked doubtful", "record": "DRAZg1", "status": "doubtful"},
    {"entry": "HAR Zb 1", "quote": "Del Freo & Zurbach 2011, p. 86", "page": 86,
     "page_86": "'HAR Zb 1', marked doubtful ('[TEL Zb 1]'; note 44: the prefix HAR will replace TEL)",
     "record": "TELZb1", "status": "doubtful",
     "note": "Younger marks his own reading of the ligature TELA+TE as doubtful and does not say that the list "
             "marks the document; his entry says that the inscription 'used to be filed under \"TEL\"'"},
    {"entry": "HT Wc 3023", "quote": "just the one seal impression, no text", "page": 86,
     "page_86": "'{HT Wc 3023}', excluded: 'Anépigraphe'", "record": "HTWc3023", "status": "uninscribed",
     "note": "Younger brackets the name"},
    {"entry": "IN Zb 1", "quote": "Del Freo & Zurbach 2011, p. 86", "page": 86,
     "page_86": "'IN Zb 1', marked doubtful", "record": "INZb1", "status": "doubtful",
     "note": "Younger cites the page and does not say that it marks the document"},
    {"entry": "KAST Wy 1", "quote": "Del Freo & Zurbach 2011, p. 87: unpublished", "page": 87, "page_86": None,
     "record": None, "status": "unpublished"},
    {"entry": "KE 6", "quote": "\"uninscribed fragment of a tablet\"", "page": 87, "page_86": None,
     "record": "KE6", "status": "uninscribed"},
    {"entry": "KH 93", "quote": "\"uninscribed fragment of a tablet\"", "page": 87, "page_86": None,
     "record": "KH93", "status": "uninscribed"},
    {"entry": "KN 49 tablet?", "quote": "mistakenly given the wrong number 40", "page": 89, "page_86": None,
     "record": "KN49", "status": "renamed"},
    {"entry": "KN Wb 50", "quote": "Del Freo & Zurbach 2011, 88; s.n. KN Wa 50", "page": 88, "page_86": None,
     "record": "KNWb50", "status": "renamed",
     "note": "the last state cites Hallager 1995 and the list's name, KN Wa 50, for the nodule: what R734's flag "
             "duplicate_record concluded from the museum number"},
    {"entry": "KN Wy 43", "quote": "formerly KN Wc, 43 [Del Freo & Zurbach 2011, p. 88", "page": 88, "page_86": None,
     "record": "KNWc43", "status": "renamed"},
    {"entry": "KN Ze <56>", "quote": "?\"doubtful document\"", "page": 89, "page_86": None, "record": "KNZe56",
     "status": "doubtful", "note": "the question mark is Younger's"},
    {"entry": "LACH Za 1", "quote": "\"doubtful inscription\"", "page": 89, "page_86": None, "record": "LACHZa1",
     "status": "doubtful"},
    {"entry": "MI Zb 3", "quote": "inscription doubtful (Del Freo & Zurbach 2011, p. 89)", "page": 89,
     "page_86": None, "record": "MIZb3", "status": "doubtful",
     "note": "the record's flag attribution_disputed (R728) names another reason and RILA-S1's doubt"},
    {"entry": "MO Zb 4", "quote": "also unpublished", "page": 90, "page_86": None, "record": None,
     "status": "unpublished"},
    {"entry": "PK Zb 26", "quote": "Del Freo & Zurbach 2011 p. 91: unpublished", "page": 91, "page_86": None,
     "record": "PKZb26", "status": "unpublished"},
    {"entry": "PK Zg 22", "quote": "cite \"PK Wy 22\"", "page": 91, "page_86": None, "record": "PKZg22",
     "status": "renamed"},
    {"entry": "POR Zf 2", "quote": "unpublished; Del Freo & Zurbach 2011, p. 91", "page": 91, "page_86": None,
     "record": "PORZf2", "status": "unpublished"},
    {"entry": "VRY Zb 2", "quote": "isolated sign (unpublished)", "page": 93, "page_86": None, "record": "VRYZb2",
     "status": "unpublished"},
    {"entry": "ZA Zb <39>", "quote": "Del Freo & Zurbach 2011, p. 93, unpublished", "page": 93, "page_86": None,
     "record": "ZAZb39", "status": "unpublished"},
]
# entries of the last state that name Del Freo and Zurbach beside one of the status words and are not in DEL_FREO
DEL_FREO_NOT_A_STATUS = {
    "MIL Zb 1": "the entry reports seven more texts from Miletos, all unpublished: no statement about MIL Zb 1",
}
_STATUS_WORD = re.compile(r"doubtful|uninscribed|unpublished|not published|no text|isolated sign|mistakenly", re.I)
# a word of renaming that stands within 150 characters of the citation; an entry that the scan finds and that is
# no rename of the list's. (In KN 49's heading 'wrong number' begins ninety characters after the citation.)
_RENAME_WORD = re.compile(r"formerly|s\.n\.|wrong number|cite \"|filed under", re.I)
_RENAME_WINDOW = 150
DEL_FREO_NOT_A_RENAME = {"KN Zg no no.": "'s.n. V.12' is the number that Brice gives the seal, not a name of the "
                                         "list's"}

NOTES = {
    "what the census reads (R739)":
        "two captures of each of Younger's two pages of texts (2019-04-16, and the last one with content, of 2023), "
        "the site's copy of his commentary, the layer as R738 left it, and PR #14's build of 26 commits with its "
        "base. Every table row and every line of transcription that differs between the two captures is "
        "explained by hand (CHANGES). The commentary is counted; every changed line of it was read for this round, "
        "by the lead and, independently, by the reviewer, and the lines that state or bear on a reading are listed "
        "(COMMENTARY_READINGS). Underlining, Younger's mark of a doubtful sign, is shown on the rows; the marks "
        "that a changed place loses or gains are listed, and so are the items whose text is the same and whose "
        "underlining is not. No token of the layer carries a mark of doubt; its open variants and flags quote "
        "such marks, from the editions and from Younger's page of 2019. Not compared: the text before the first "
        "heading of each page, Younger's third page of texts ('Presumably Religious Inscriptions') and his "
        "homepage; the last two are read as controls. Younger's own log of updates is a control too",
    "IO Za 2 .2 and Younger's third page (R739)":
        "Younger's page 'Presumably Religious Inscriptions' gives 12 October 2013 as its last update, and the "
        "archive's index has one content for it from the capture of 2013-11-11 to its last capture with content, "
        "of 2023. It has the reading DA at IO Za 2.2 ('I-DA-[', there with no mark of doubt and without the "
        "unread sign that follows DA on his page of texts) and the name IO Zb 10, both of which his page of texts "
        "took on after the capture of April 2019. So at IO Za 2 .2 his page of texts caught up with a reading "
        "that he had printed on another page since 2013 at the latest. What R736 and R737 say of 'Younger's later "
        "pages' is said of his page of texts and holds for it; R737's step G7 rests on GORILA V 19 and on his "
        "text, and this does not touch it",
    "where Younger's later text is the edition's (R739)":
        "in the layer's adoption rounds a reading that GORILA and Younger share against the record has been "
        "written as a correction (as R737 did at IO Za 2 .2), and one on which they differ has been recorded as "
        "an open variant. Beside IO Za 2 .2, Younger's later text is the edition's reading against the record at "
        "HT 154 .1 (QIf, the sign of GORILA V 75's corrigendum; R734's open variant) and at PK Za 27 (two "
        "dividers, and NA-SI a restoration: Knappett, Del Freo and Zurbach 2017). At LACH Za 1 the first edition "
        "(Finkelberg, Uchitel and Ussishkin 1996) and Younger agree against the record in one point: SE is a "
        "logogram followed by a fraction, not a word SE-JE; in the dividers, the fraction and the break they "
        "differ. At HT 97b his later text has GORILA's three signs, in a group of his own (R732's open variant "
        "holds GORILA's reading). At HT 8b his main table follows the columns of GORILA V 70's corrigendum (*188 "
        "as a logogram), which GORILA V's own index does not, and has a doubtful numeral 1 after PA3, where the "
        "corrigendum sets a mark; the second table of his entry keeps the two groups. At the four places where "
        "GORILA V reads sign 315 he now has the number, beside the RO that he read before (next note). At HT 93a "
        ".9 he now prints GORILA's hyphen, which the layer's notation does not write, and at PH 9b GORILA's "
        "numeral 1, which the record has. At HT 154, at HT 97b and at the four places of sign 315 the layer's "
        "open variants are of the kind OPEN_EDITION_VS_YOUNGER and quote his page of 2019: in the last state he "
        "is no longer the other side of them, or only in part. None of this is adopted here: each is the user's "
        "decision",
    "sign 315 (R739)":
        "since 30 April 2023 Younger cites sign 315 as '*315/RO' in his rows, RO underlined (a new remark at HT 95 "
        "has the bare number). His homepage says why: GORILA's volume 5 cites *315 at HT 9a.2, 17.2, 19.2, "
        "42[+]59.2, 49a.4 and KH 82.3; its volumes of the texts draw 'it as if it were simply sign A02 RO'; and "
        "'I have followed their lead and have cited the sign as *315/RO'. Six rows change, and they are every "
        "place where the pages of 2019 had the string SA-RO (five) or *315 (one). At HT 9 a.1 (his list's 9a.2), "
        "HT 17 .2, HT 19 .2-3 and HT 42[+]59 .2-3 GORILA V reads 31-315, and the layer writes SA-RO with SA-*315 "
        "as R734's open variant. HT 73 .3 is not in his list, and GORILA I and V read RO there (31-02-78[): the "
        "change there looks like the replacement of a string; the layer writes SA-RO-QE[. At HT 49a .4, which is "
        "in his list and where the layer holds GORILA V's ]*315 as an open variant, his page has 'vest.' in both "
        "states. At KH 82 .3 RO is added to the sign's number. '*315/RO' sets the number of GORILA's volume 5 "
        "beside the RO of its older volumes; whether the layer's token at the four places should be SA-RO or "
        "SA-*315 is a question of the sign's value, which his text leaves open. The census gives these four "
        "places, and HT 73 .3, where the RO is the edition's and the number is not, as 'partly' the edition's",
    "readings of Younger's own (R739)":
        "later readings that stand against the edition, or with no edition held, and that no other note treats: "
        "PH 22a (two signs of E and the break on the right, where GORILA I 311 prints the break on the left and J "
        "twice), PH 9a (a break mark before the group, where GORILA I 298 prints none), PH 9b's vase sign (GORILA "
        "V's *412VAS doubted), ZA Zg 34 (a double ax, A, for Raison-Pope's TELA), MA Zb 15, an added entry "
        "('*405VAS+E?', where the record has the adjunct that the site numbers *906; Pelon 1995 is not held) and "
        "SA Wa 1's seal text (A-SA for JA-SA <-SA-RA>; the layer holds no seal text there). SA We 4 and PK Zb 24 "
        "lose their line of text, and the records keep a token. PE 6 loses its second ruling to 'inf mut'. PE Zb "
        "7 .b is R737's open variant",
    "KH 21 .3 (R739)":
        "the record's *306-QE-DU[ is Younger's text of 2019. GORILA III 55 prints *306, a circle that its tabular "
        "copy reads as the numeral 100, underdotted, and a break; its apparatus adds traces to the right, perhaps "
        "U, and GORILA V 78's corrigendum makes that perhaps DU. Younger reads the circle as QE in both states; "
        "his third sign was the sign of the corrigendum in 2019, though he cited GORILA III alone and wrote that "
        "GORILA gives no interpretation of it, and it is the older apparatus's U in the last state. The layer "
        "writes his text of 2019 as a word, and no variant names GORILA's text. The census found this because "
        "the third sign changed; that the record follows Younger against GORILA's numeral there is older than "
        "the change",
    "the copy (R739)":
        "what the copy is: the text of Younger's two pages as the capture of 2019-04-16 has it, with one page "
        "more, IO Zb 10, which has the heading of the last state and stands beside the page IO Za 10 with the "
        "capture's text (his log dates that correction to 21 April 2019), and without the corrections that the "
        "log dates to 8 September 2019. Neither capture has both entries, so the copy was not made from one state "
        "of his page, or from a state that the two captures do not show. The page HT 85 also holds a passage of "
        "his homepage. On the text with no white space the copy holds every entry of his page of 2019 whole but "
        "seven: of six it lacks an item, of one the name (HT Zf 163, whose DA stands unattributed on another "
        "page). Of Younger's transcription it lacks two lines, both of SKO Zc 1, which R738 recorded. The site "
        "made a page for each <dt> element of his page that holds bold text, under its first bold text. Of the "
        "1,093 <dt> that begin with bold text one lacks text in the copy, 'Notes to HT Zd 155-157:', whose "
        "heading and five paragraphs are on no page. Of the 31 others two have a page under a numeral of their "
        "table ('16', '2'), one is PK Za 8's, five are empty, and twenty-three are on no page; SKO Zc 1's two are "
        "the only lines of transcription among those. What else the copy lacks is remarks (HT 72, HT Wa 1321, HT "
        "Zd 155-157), the foot of his pages, one block that his two pages hold twice, and the introductions of "
        "six sections, among them his note that he transliterated the Syme documents himself from Olivier's sign "
        "numbers. Two entries are cut over two pages of the copy (HT 116, PH(?) 31), and eighteen stand on a page "
        "of another name: fifteen follow another entry on its page, and three stand on a page that the site "
        "named otherwise (KN 49 for his KN Wa 40; THE Zg 5 for his THE Zb 5, the ostracon; THE Zb 5 for his THE Zb "
        "6). Thirteen entries have a part twice on their page (AP Za 2, HT 8, HT 24, HT 31, HT 34, HT 103, HT "
        "123+124, HT We 1020, MA 10, PK 1, PK Za 8, PK Za 15, ZA 21). The review read the markup of all "
        "thirteen: the site's tool wrote, for each <dt>, its text and every <dd> after it up to the next <dt>, "
        "wherever they stand, so that a <dd> that stands inside the <dt> or inside another <dd> is written with "
        "the element around it and once more on its own (the census counts the repeats and does not look at the "
        "elements; R736's notes name HT 34 and AP Za 2). The copy's 1,694 files hold 1,094 distinct texts: a "
        "page is repeated under the number of a range, the part of a join or a second form of the name. Item by "
        "item the copy lacks 38 of the items of his page of 2019; none is a table row, and SKO Zc 1's two are "
        "the only lines of transcription among them. At every changed row or line that could be looked for, the "
        "copy has the text of the capture of 2019",
    "Del Freo and Zurbach 2011 (R739)":
        "Younger's last state cites their list of documents throughout. Twenty entries cite it with a status, "
        "and four for a name alone (one of the twenty, HAR Zb 1, also says that the inscription 'used to be "
        "filed under \"TEL\"'). Page 86, the one page held (R737), was read: it marks six of the "
        "documents that he cites as doubtful (ARG fr. pierre, ARM Zg 1, CR (?) Zg 3, DRA Zg 1, HAR Zb 1 and IN Zb "
        "1) and two as uninscribed (CR Wc 2, HT Wc 3023), and gives ARKH Zb <10> as unpublished. Of the records, "
        "CR Zg 3 carries R737's flag; ARG Zg 1, ARM Zg 1, DRA Zg 1, TEL Zb 1 (their HAR Zb 1) and IN Zb 1 hold a "
        "text and carry no note of the doubt. Pages 87 to 93 are not held: by Younger's citations they call LACH "
        "Za 1 and MI Zb 3 doubtful and, with a question mark of his own, KN Ze <56> (of these MI Zb 3 is "
        "flagged), and PK Zb 26, POR Zf 2 and VRY Zb 2 unpublished, where the records hold texts",
    "PR #14 (R739)":
        "the pull request changes fifteen of the records that the census names; the report lists them. Of the "
        "candidates' fifteen records it changes two, HT 62[+]73 and PE Zg 6, and neither at the candidate's "
        "place: HT 73 .3's group and PE Zg 6's second ruling are the base's. Its texts as pushed on 2026-11-20 "
        "already name these changes of Younger's last state: HT 123+124 b.3 (his main table no longer has the "
        "divider that commit 10's optional change writes), IO Za 16, PH 2, PE Zg 6's dividers, IO Za 2 .2 (commit "
        "26), HT 93 a.9's hyphen, PE Zb 7 .b, PK Za 27, and SA-*315/RO at HT 9 a.1, HT 17 .2 and HT 19 .2-3 'for "
        "example' (the lead's reading of those texts; the census does not read them). New for it: at PK Za 27 its "
        "text says that the first edition was not consulted, and this round read it (the edition and Younger "
        "agree against the record); at SAM Wa 1 the build keeps the seal's JA-SA as a token and its evidence says "
        "that Younger prints the seal text as JA-SA <-SA-RA>, where his last state prints A-SA; at KH 94 .1 his "
        "last state has the number {*510} in the row, where the optional commit 25 cites him for 'perhaps A "
        "510'; at HT 95b .2, where it writes [?], his last state adds 'trace of a sign with curved top, probably "
        "GRA, *315, or KA'; at IO Za 2 .2 his third page had I-DA-[ since 2013. Whether anything found here goes "
        "upstream is the user's call",
    "leads (R739)":
        "seen on the way, not acted on. Readings in which Younger and the layer differ in both states: HT 34 .5, "
        "where he reads the complex sign as *550 (MI+JA+RU) and the layer writes MI+JA+I, the composition of A "
        "551, under which R730's census of GORILA V's printed attestations files the place (the reviewer read "
        "GORILA V's table of complex signs and GORILA I 65, which draws sign 28, I, on top); KH 21 .3's QE "
        "(above); HT 93 a.1, where he reads GRA and PA3 apart and the layer writes GRA+PA3, GORILA V's A 577, by "
        "the user's decision of 2026-10-14; TEL Zb 1, where the record labels as syllabograms (MU, WA-TE, NI) "
        "the signs that he reads as logograms (BOS, TELA+TE, FIC), and ZA Zg 34, where the record's WA is the "
        "syllabic label of the sign that he read as TELA in 2019. Texts that his last state adds and no record "
        "holds: KN Zb 57 (a jug, PO-ZU-QI; Kanta 2018), SA Wc 1 (a roundel from Samothrace with 'Linear A KA') "
        "and KE Zb (a disc with one sign). Names: the last state has PSE, POR, SA and HAR for PSI, PO, SAM and "
        "TEL (PSI Za 1 and 2 are PSE Zb 1 and 2: the class changes too), IO Zb 10 for IO Za 10, KN 49 for KN Wa "
        "40, KN Wy 43 for KN Wc 43, PE Wy 5 for PE Zg 5 and PE 6 for PE Zg 6; with PE Wy 5 '(formerly PE Zg 5)' "
        "the layer's 'PE Wy 5 has no source' is overtaken; his KN Zg 58 is a steatite seal, not the ivory object "
        "that the record of that name is; the record ARKH Zc 8 carries the name of another document, ARKH Zb "
        "<10>; his last state cites Del Freo and Zurbach's row of HT Zg 163 (Militello 1988-1989) at HT Zf 163. "
        "Metadata: the records give Arkhalkhori as the site of ARG Zg 1 and ARKH Zc 8 and Larani as that of LACH "
        "Za 1; KH 21's imageRightsURL opens the page before its own (seen in the lookups; not checked further)",
}


# ------------------------------------------------------------------------------------------- part 1: the states
def _plain(markup: str) -> str:
    t = re.sub(_IMG, lambda m: "{img:" + m.group(1).rsplit("/", 1)[-1].lower() + "}", _erasures(markup))
    return html.unescape(re.sub(TAG, " ", t))


def parser_check(folder: Path) -> dict:
    """A guard on the item parser: for every entry of the four files, the items' text run together must be the
    entry's plain text (tags taken out as a browser reads them, no white space). Where the characters are the same
    in another order, text stood in a table outside any cell; anything else stops the round. The pages must not
    hold the marks that the report uses for a cell's border and for underlining."""
    counts, reordered = collections.Counter(), []
    for f in sorted(r736.YOUNGER_PAGES):
        text = r736.decode_page((folder / f).read_bytes())
        if any(ch in text for ch in (CELL.strip(), U_OPEN, U_CLOSE)):
            raise SystemExit(f"{f} holds a character that the report uses as a mark")
        for name, body in raw_entries(folder / f):
            got = "".join(item_squashed(it) for it in structure(body))
            want = squash(_plain(body))
            if got == want:
                counts["equal"] += 1
            elif collections.Counter(got) == collections.Counter(want):
                counts["another order"] += 1
                reordered.append(f"{f.split('_wayback')[0]} {'last' if 'last' in f else '2019'}: {name}")
            else:
                raise SystemExit(f"{f}: the items of {name!r} do not hold the entry's text")
    return {"entries_read": sum(counts.values()), "equal": counts["equal"], "another_order": reordered}


def states(folder: Path) -> dict:
    got = {f: sha256_file(folder / f) for f in sorted(r736.YOUNGER_PAGES)}
    if got != {f: digest for f, (_, digest) in sorted(r736.YOUNGER_PAGES.items())}:
        raise SystemExit(f"Younger's archived pages are not the pinned files: {got}")
    out = {}
    for page in PAGES_READ:
        out[page] = {"2019": keyed(raw_entries(folder / f"{page}_wayback_2019.html")),
                     "last": keyed(raw_entries(folder / f"{page}_wayback_2023_last.html"))}
        names = [v[0] for v in out[page]["2019"]["entries"].values()]
        if not set(NOT_INSCRIPTIONS[page]) <= set(names):
            raise SystemExit(f"{page}: NOT_INSCRIPTIONS names an entry that the page of 2019 does not have")
    return out


def underlined(marked: str) -> list:
    """The runs of an item that Younger underlines (the item's text with its marks)."""
    return re.findall(re.escape(U_OPEN) + "([^" + U_OPEN + U_CLOSE + "]*)" + re.escape(U_CLOSE), marked or "")


_DATE_LINE = re.compile(r"(?i)last up(?:date)?:\s*(\d{1,2}\s+[A-Z][a-z]+\s+\d{4})")


def date_lines(folder: Path) -> dict:
    """The date that the head of each capture gives as the page's last update. The text before a page's first
    heading (title, dates, links) is in no entry and is not compared."""
    out = {}
    for f in sorted(r736.YOUNGER_PAGES):
        flat = " ".join(html.unescape(re.sub(TAG, " ", r736.decode_page((folder / f).read_bytes())[:6000])).split())
        m = _DATE_LINE.search(flat)
        out[f] = " ".join(m.group(1).split()) if m else None
    return out


def explain(page: str, entry: str, hunk: dict):
    """The index of the CHANGES entry that explains a ROW or LINE hunk, or None."""
    text = hunk["old"] + "\n" + hunk["new"]
    for i, e in enumerate(CHANGES):
        if e["page"] == page and e["entry"] == entry and e["has"] and any(s in text for s in e["has"]):
            return i
    for i, e in enumerate(CHANGES):
        if e["page"] == page and e["entry"] == entry and not e["has"]:
            return i
    return None


def check_holds(chk, layer: dict, leads: list, r737_notes: dict) -> bool:
    """One check of an explanation: R736's kinds on the layer, and the two kinds that point at an earlier note."""
    if chk is None:
        return True
    if chk[0] == "r736_note":
        return chk[3] in getattr(r736, chk[1]).get(chk[2], "")
    if chk[0] == "r737_note":
        return chk[2] in r737_notes.get(chk[1], {}).get("note", "")
    return r736.check_holds(chk, layer, leads)


def copy_state(hunk: dict, text) -> str:
    """Which state of a changed item a page of the copy holds: OLD (the item of 2019 and not the later one), NEW (the
    later one and not that of 2019), BOTH or NEITHER; '-' with no page of the entry's name, or when it cannot be
    said: an item of under four characters is not looked for. An item that a state does not have is not held."""
    if text is None:
        return "-"

    def held(x):
        return False if not x else None if len(x) < 4 else x in text
    a, b = held(hunk["old_squashed"]), held(hunk["new_squashed"])
    if a is None or b is None:
        return "-"
    return {(True, True): "BOTH", (True, False): "OLD", (False, True): "NEW", (False, False): "NEITHER"}[(a, b)]


def census(st: dict, layer: dict, leads: list, copy: dict, r737_notes: dict, where: dict) -> dict:
    """Part 1. `where` is the copy check's answer to which page of the copy holds each entry of 2019; a changed item
    is looked for there."""
    out = {"pages": {}, "rows": [], "unexplained": [], "commentary_readings": []}
    used, used_cr = collections.Counter(), collections.Counter()
    for page in PAGES_READ:
        old, new = st[page]["2019"]["entries"], st[page]["last"]["entries"]
        pr = pair_entries(page, old, new)
        forms, per_entry = collections.Counter(), []
        for ka, kb in pr["pairs"]:
            (na, ia), (nb, ib) = old[ka], new[kb]
            hunks = diff_items(ia, ib)
            marked = {}
            for state, key, items in (("2019", ka, ia), ("last", kb, ib)):
                with_marks = structure(st[page][state]["bodies"][key], marks=True)
                if len(with_marks) != len(items):
                    raise SystemExit(f"{page} {na}: the marked reading has another number of items")
                marked[state] = {item_text(a): item_text(b) for a, b in zip(items, with_marks)}
            if not hunks:
                continue
            c = collections.Counter((h["form"] + ("+signs" if h["form"] == "COMMENTARY" and h["names_signs"] else ""))
                                    for h in hunks)
            forms.update(c)
            per_entry.append({"entry_2019": na, "entry_last": nb, **dict(sorted(c.items()))})
            for h in hunks:
                if h["form"] == "COMMENTARY":
                    for k, (p, e, s, what) in enumerate(COMMENTARY_READINGS):
                        if p == page and e == na and s in (h["old"] + "\n" + h["new"]):
                            used_cr[k] += 1
                    continue
                i = explain(page, na, h)
                if i is None:
                    out["unexplained"].append({"page": page, "entry": na, "old": h["old"], "new": h["new"]})
                    continue
                used[i] += 1
                e = CHANGES[i]
                cp = where.get((page, na))
                row = {"page": page, "entry_2019": na, "entry_last": nb, "form": h["form"], "old": h["old"],
                       "new": h["new"], "outcome": e["outcome"], "records": e["records"], "change": i,
                       "copy_holds": copy_state(h, copy.get(cp))}
                for state, side in (("2019", "old"), ("last", "new")):
                    m = marked[state].get(h[side])
                    if m and U_OPEN in m:
                        row[side + "_underlined"] = m
                was = collections.Counter(underlined(row.get("old_underlined")))
                now = collections.Counter(underlined(row.get("new_underlined")))
                if was != now:                  # doubt marks that the row loses or gains with its change
                    row["doubt_marks_lost"] = sorted((was - now).elements())
                    row["doubt_marks_gained"] = sorted((now - was).elements())
                out["rows"].append(row)

        def n_sec(d):
            return sum(v[0].startswith(SECTION_MARK) for v in d.values())
        out.setdefault("pairs", {})[page] = pr["pairs"]
        out["pages"][page] = {
            "entries_2019": len(old) - n_sec(old), "entries_last": len(new) - n_sec(new),
            "entries_that_head_no_inscription": NOT_INSCRIPTIONS[page],
            "sections_2019": n_sec(old), "sections_last": n_sec(new),
            "left_out_2019": st[page]["2019"]["left_out"], "left_out_last": st[page]["last"]["left_out"],
            "matched_by_key": sum(a == b and not old[a][0].startswith(SECTION_MARK) for a, b in pr["pairs"]),
            "matched_by_rename": sum(a != b and not old[a][0].startswith(SECTION_MARK) for a, b in pr["pairs"]),
            "sections_matched": sum(old[a][0].startswith(SECTION_MARK) for a, b in pr["pairs"]),
            "renamed": sorted(f"{old[a][0]} -> {new[b][0]}" for a, b in pr["pairs"] if old[a][0] != new[b][0]),
            "entries_changed": sum(not e["entry_2019"].startswith(SECTION_MARK) for e in per_entry),
            "sections_changed": sum(e["entry_2019"].startswith(SECTION_MARK) for e in per_entry),
            "hunks": dict(sorted(forms.items())),
            "only_2019": pr["only_2019"], "only_last": pr["only_last"], "changed_entries": per_entry}
    stale = [f"{e['page']} {e['entry']} {e['has']}" for i, e in enumerate(CHANGES) if not used[i]]
    stale_cr = [f"{p} {e} {s!r}" for k, (p, e, s, _) in enumerate(COMMENTARY_READINGS) if not used_cr[k]]
    checks = []
    for i, e in enumerate(CHANGES):
        if e["outcome"] not in OUTCOMES or e.get("edition", "with") not in EDITION:
            raise SystemExit(f"CHANGES[{i}]: unknown outcome or edition")
        if (e["outcome"] in NOTHING_TO_RECORD) != ("kind" not in e) and e["outcome"] != NOTATION:
            raise SystemExit(f"CHANGES[{i}]: an entry says what differs ('kind') unless there is nothing to record")
        if e["outcome"] in (HAS, VAR, FLAG, LEAD) and e.get("check") is None:
            raise SystemExit(f"CHANGES[{i}]: what the layer or a note holds is shown by a check")
        for r in e["records"]:
            if r not in layer:
                raise SystemExit(f"CHANGES[{i}] names {r}, which is not a record")
        if not check_holds(e.get("check"), layer, leads, r737_notes):
            checks.append(f"{e['page']} {e['entry']}: {e['check']!r}")
    out["changes"] = [{k: (list(v) if isinstance(v, tuple) else v) for k, v in e.items()} | {"hunks": used[i]}
                      for i, e in enumerate(CHANGES)]
    # the doubt marks that a place loses or gains, over its rows together (a mark that moves with its text from one
    # row to another is no change); the entries whose text moves to another entry (MOVED) aside
    for i, e in enumerate(CHANGES):
        lost, gained = collections.Counter(), collections.Counter()
        for r in out["rows"]:
            if r["change"] == i:
                lost.update(r.get("doubt_marks_lost", []))
                gained.update(r.get("doubt_marks_gained", []))
        if e["entry"] not in MOVED and lost != gained:
            out["changes"][i]["doubt_marks_lost"] = sorted((lost - gained).elements())
            out["changes"][i]["doubt_marks_gained"] = sorted((gained - lost).elements())
    out["commentary_readings"] = [{"page": p, "entry": e, "has": s, "what": what, "hunks": used_cr[k]}
                                  for k, (p, e, s, what) in enumerate(COMMENTARY_READINGS)]
    out["stale_changes"], out["stale_commentary_readings"], out["failed_checks"] = stale, stale_cr, checks
    out["by_outcome"] = dict(sorted(collections.Counter(r["outcome"] for r in out["rows"]).items()))
    out["places_by_outcome"] = dict(sorted(collections.Counter(e["outcome"] for e in CHANGES).items()))
    out["copy_holds"] = dict(sorted(collections.Counter(r["copy_holds"] for r in out["rows"]).items()))
    return out


def name_key(name: str) -> str:
    """A name as a key for the layer's record names and other names: no spaces, brackets, question marks or
    punctuation, upper case; the words that Younger adds to a name ('sherd', 'tablet?', 'no no.') taken out."""
    name = re.sub(r"\b(?:sherd|tablet\??|page\??|no no\.?)", "", name)
    return re.sub(r"[\s<>()?;,.]", "", name).upper()


def record_names(layer: dict) -> dict:
    out: dict = {}
    for rid, rec in layer.items():
        for a in [rid] + list(rec.get("names") or []):
            out.setdefault(name_key(a), set()).add(rid)
    return out


def added(cen: dict, layer: dict) -> dict:
    """The entries that only the last state has, each with its entry of ADDED. A record that the entry's name finds
    among the layer's names must be named by the entry of ADDED, as one of its records or as another object."""
    names = record_names(layer)
    out, missing, stale, unnamed = {}, [], [], []
    for page in PAGES_READ:
        only = cen["pages"][page]["only_last"]
        table = ADDED[page]
        missing += [f"{page}: {n}" for n in only if n not in table]
        stale += [f"{page}: {n}" for n in table if n not in only]
        rows = []
        for n in only:
            if n not in table:
                continue
            oc, recs, what, *rest = table[n]
            other = rest[0] if rest else {}
            if oc not in ADDED_OUTCOMES:
                raise SystemExit(f"ADDED[{n!r}]: unknown outcome")
            for r in list(recs) + list(other):
                if r not in layer:
                    raise SystemExit(f"ADDED[{n!r}] names {r}, which is not a record")
            found = sorted(names.get(name_key(n), [])) if not n.startswith(SECTION_MARK) else []
            unnamed += [f"{n}: {r}" for r in found if r not in recs and r not in other]
            tokens = {r: [t for t in layer[r].get("transliteratedWords") or [] if t != NL] for r in recs}
            if oc == "NO_TEXT" and any(any(t for t in toks) for toks in tokens.values()):
                raise SystemExit(f"ADDED[{n!r}]: NO_TEXT, and a record of the entry holds a text")
            if oc == "RECORD_HAS_TEXT" and not any(any(t for t in toks) for toks in tokens.values()):
                raise SystemExit(f"ADDED[{n!r}]: RECORD_HAS_TEXT, and no record of the entry holds a text")
            rows.append({"entry": n, "outcome": oc, "records": recs, "record_tokens": tokens, "what": what,
                         "found_by_name": found, **({"other_objects": other} if other else {})})
        out[page] = rows
    return {"pages": out, "missing": missing, "stale": stale, "records_found_and_not_named": unnamed,
            "by_outcome": dict(sorted(collections.Counter(r["outcome"] for p in out.values() for r in p).items()))}


def doubt_marks(st: dict, cen_pairs: dict) -> dict:
    """The items of matched entries whose text is the same in both states and whose underlining is not: Younger
    marks a doubtful sign by underlining it, and the comparison above reads the text without its marks. Only table
    rows and lines of transcription are listed (a title that is underlined in a reference is not a doubt mark)."""
    def unmarked(t):
        return t.replace(U_OPEN, "").replace(U_CLOSE, "")
    out = {}
    for page in PAGES_READ:
        rows = []
        for ka, kb in cen_pairs[page]:
            (na, ia), (nb, ib) = st[page]["2019"]["entries"][ka], st[page]["last"]["entries"][kb]
            ma = structure(st[page]["2019"]["bodies"][ka], marks=True)
            mb = structure(st[page]["last"]["bodies"][kb], marks=True)
            ta, tb = [item_text(i) for i in ia], [item_text(i) for i in ib]
            for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=ta, b=tb, autojunk=False).get_opcodes():
                if op != "equal":
                    continue
                for k in range(i2 - i1):
                    a, b = item_text(ma[i1 + k]), item_text(mb[j1 + k])
                    if a != b and unmarked(a) == unmarked(b) and (
                            ma[i1 + k][0] == "row" or transcription_line(unmarked(a))):
                        rows.append({"entry": na, "old": a, "new": b})
        out[page] = rows
    return out


# Younger's own log of updates (updates.html as the Wayback Machine held it in 2023; a file of R736's local inputs
# that R736 did not pin; its text gives its last update as 30 April 2023, and the capture's timestamp was not
# recorded when it was fetched on 2026-11-11): the entries dated after the capture of 2019-04-16, as a control of
# the comparison. (the date as the log prints it, what the log says, what the census shows). Each date must stand
# in the file.
UPDATES_FILE = "updates_wayback_2023.html"
UPDATES_SHA256 = "43868fa04b8654c1e655e9f61c6e393291d84875922c2a60a8cdbae030ba6ae5"
UPDATES_LOG = [
    ("30 April 2023", "sign *315 is cited as *315/RO, following GORILA; 'see Homepage, §9'",
     "six rows: HT 9 a.1, HT 17 .2, HT 19 .2-3, HT 42[+]59 .2-3, HT 73 .3 and KH 82 .3 (CHANGES); RO is underlined"),
    ("26 October 2022", "a proposal in the commentary to HT 94", "commentary of HT 94 and HT Wc 3017 (counted)"),
    ("2 September to 26 October 2022", "typographical and formatting corrections; Montecchi 2010's classes",
     "the Montecchi lines in the entries' headings (commentary, counted)"),
    ("1 September 2022", "texts discovered since GORILA, after Del Freo and Zurbach 2011",
     "the added entries and references (ADDED, DEL_FREO)"),
    ("6 August 2022", "addition of INA Zb 1", "the added entry IN Zb 1 (ADDED)"),
    ("16 June - 3 July 2022", "minor corrections", "the log names no place"),
    ("15 June 2022", "corrections to the comments to HT 93", "commentary of HT 93 (COMMENTARY_READINGS)"),
    ("24 March 2021", "KN Wb 33's two inscriptions read as one", "the new remark of KN Wb 33 (CHANGES)"),
    ("18 March 2021", "corrections after Del Freo and Zurbach 2011, 'especially KN Wa 40 or KN Wy 49 = now KN 40'",
     "on the page KN Wa 40 is KN 49 (RENAMES, CHANGES) and 'KN Wy 40' a cross-reference to it: the log has the two "
     "numbers the other way round"),
    ("1 November 2020", "a more detailed discussion of the findspots of the HT tablets at the top of HTtexts.html, "
                        "and the findspot at each HT text",
     "the introduction of the section HAGHIA TRIADA (a section's hunks) and the findspot lines in the entries' "
     "headings (commentary, counted)"),
    ("2 January 2020", "HT Wc 3004 and 3005: G. Nagy's interpretation", "commentary (COMMENTARY_READINGS)"),
    ("8 September 2019", "HT 33.1, HT 34.5 and .6, HT 38.3, HT 42+59.1-2 ('doubtful ] 7'), HT 108 (a note removed), "
                         "HT 123+124b.3, KH 6.7 ('303+D 1'), KH 94, PH 7b, and the note to HT 93",
     "HT 33, HT 34, HT 38, HT 123+124 and KH 94 in CHANGES; HT 42[+]59's 7 gains its underlining (doubt marks); "
     "PH 7 and HT 93 in the commentary. HT 108 and KH 6 .6-7 show no such change between the captures (HT 108 "
     "gains its findspot line alone): the log names two changes that the pages do not show"),
    ("21 April 2019", "IO Za 10 corrected to IO Zb 10", "the rename (RENAMES); the copy's page IO Zb 10 has it"),
]
# what the log cannot show; the two dates are the ones that the heads of the last captures give (date_lines)
UPDATES_LAST_DATES = {"HTtexts_wayback_2023_last.html": "4 July 2023",
                      "misctexts_wayback_2023_last.html": "1 August 2023"}
UPDATES_LIMITS = ("the log's last entry is of 30 April 2023, and the heads of the last captures give 4 July 2023 "
                  "(HTtexts) and 1 August 2023 (misctexts) as their last update: what changed in those months the log "
                  "cannot name. The control runs one way: it shows that the comparison finds what the log names, not "
                  "that the comparison misses nothing")


def updates_log(folder: Path) -> dict:
    path = folder / UPDATES_FILE
    if sha256_file(path) != UPDATES_SHA256:
        raise SystemExit("Younger's page of updates is not the pinned file")
    text = " ".join(html.unescape(re.sub(TAG, " ", r736.decode_page(path.read_bytes()))).split())
    missing = [d for d, _, _ in UPDATES_LOG if d not in text]
    if missing or "last update: 30 April 2023" not in text:
        raise SystemExit(f"the log of updates does not hold the dates of UPDATES_LOG: {missing}")
    dates = date_lines(folder)
    if {k: dates.get(k) for k in UPDATES_LAST_DATES} != UPDATES_LAST_DATES:
        raise SystemExit(f"the last captures do not give the dates of UPDATES_LIMITS: {dates}")
    return {"file": UPDATES_FILE, "sha256": UPDATES_SHA256, "last_update_it_gives": "30 April 2023",
            "limits": UPDATES_LIMITS,
            "entries_after_the_capture_of_2019": [{"date": d, "log": a, "census": b} for d, a, b in UPDATES_LOG]}


# -------------------------------------------------------------------------------------------- part 3: the copy
def copy_pages(folder: Path) -> dict:
    """The copy's pages as text with no white space (page name -> text), the site's own footer taken out."""
    out = {}
    for p in sorted(folder.glob("*.html")):
        t = re.sub(r"(?is)<br>\s*<a href='http://www\.people\.ku\.edu[^>]*>.*?</a>", "", r736.read_page(p))
        out[r736.page_name(p.stem)] = squash(_plain(t))
    return out


def entry_items(body: str) -> list:
    """An entry's items as text with no white space: a table row's cells run together, as a page's text has them."""
    return [t for t in (item_squashed(it) for it in structure(body)) if t]


def _walk(text: str, start: int, items: list) -> tuple:
    """A page's text walked from `start` with an entry's items: at each step the longest item that stands there is
    taken, one not yet taken before one taken already. Returns (the items never reached, how many items were taken a
    second time, whether the items were first taken in the entry's order)."""
    left, order, pos, again = set(range(len(items))), [], start, 0
    while left:
        here = [k for k in range(len(items)) if text.startswith(items[k], pos)]
        if not here:
            break
        k = max([q for q in here if q in left] or here, key=lambda q: len(items[q]))
        if k in left:
            left.discard(k)
            order.append(k)
        else:
            again += 1
        pos += len(items[k])
    return sorted(left), again, order == sorted(order)


def copy_against_2019(copy: dict, pages_folder: Path) -> dict:
    """Every entry of Younger's page of 2019 against the copy, item by item, on the text with no white space. The
    entry's page is the page of its name if that page holds the entry's name or one of its items of twelve
    characters or more; else the page that holds most of those items; for an entry with no such item, a page that
    holds its name. HELD: the page holds the name and every item. HELD_ON_ANOTHER_PAGE: a page of another name
    does. SPLIT: the page holds a part and one other page holds the rest (the copy cut the entry in two). PART: an
    item of two characters or more is on neither. NAME_LACKING: the items are held and the entry's name is on
    neither page. NO_PAGE_HELD: no page holds the name or an item. PART, NAME_LACKING and NO_PAGE_HELD need a note.
    An entry that is HELD and does not stand on its page as one run of text (the name, then the items in order) is
    walked item by item (_walk): the page holds a part of it twice, or holds its items in another order; anything
    else is a problem. The bold lines that head no inscription (NOT_INSCRIPTIONS) are no entries: each is looked
    for whole on any page. The section introductions are looked for like the entries, each item on any page."""
    names = sorted(copy)
    by_key = {}
    for name in names:
        by_key.setdefault(r736._entry_page(name), name)
    rows, counts, sections, lines = [], collections.Counter(), [], []
    apart = {"a_part_twice": [], "another_order": [], "otherwise": []}
    where = {}                                   # (page, entry) -> the page of the copy that holds the entry
    twice = []                                   # entries of which the page holds a part twice
    old_text = _pages_text(pages_folder, "2019")
    distinct = len(set(copy.values()))
    looked, lost = 0, []                         # the items looked for; the items that the copy lacks, with their kind

    def note_lost(page, name, body, lacking):
        kinds = {}
        for it in structure(body):
            kinds.setdefault(item_squashed(it), (it[0], item_text(it)))
        for t in lacking:
            kind, text = kinds[t]
            lost.append({"page": page, "entry": name, "kind": kind, "text": text[:60],
                         "transcription": kind == "row" or (transcription_line(text)
                                                            and any(is_group(x) for x in text.split()))})
    for page in PAGES_READ:
        for name, body in raw_entries(pages_folder / f"{page}_wayback_2019.html"):
            items = entry_items(body)
            if name.startswith(SECTION_MARK):
                title = name[len(SECTION_MARK):]
                rest = [it for it in items if it != squash(title)]
                lack = [it for it in rest if not any(it in t for t in copy.values())]
                looked += len(rest)
                note_lost(page, name, body, lack)
                sections.append({"page": page, "section": title, "items": len(rest), "items_lacking": len(lack),
                                 "lacking": [x[:60] for x in lack[:8]],
                                 "note": COPY_SECTION_NOTES.get((page, title))})
                continue
            base = re.sub(r" \(\d+\)$", "", name)          # 'PK Zb ? (2)' is the second entry PK Zb ?
            head = squash(base)
            looked += sum(len(it) >= 2 for it in items)
            if name in NOT_INSCRIPTIONS[page]:
                whole = [p for p in names if all(it in copy[p] for it in items if len(it) >= 2)]
                if whole:
                    where[(page, name)] = whole[0]
                    lines.append({"page": page, "line": name, "status": "HELD", "copy_pages": whole[:6]})
                else:
                    best = max(names, key=lambda p: sum(it in copy[p] for it in items))
                    lack = [it for it in items if it not in copy[best] and len(it) >= 2]
                    note_lost(page, name, body, lack)
                    lines.append({"page": page, "line": name, "status": "PART", "copy_pages": [best],
                                  "items": len(items), "items_lacking": len(lack),
                                  "lacking": [x[:60] for x in lack[:8]], "note": COPY_NOTES.get(name)})
                continue
            long = [it for it in items if len(it) >= 12]
            # the page of the entry's name; a file name cannot hold a slash ('HT We/Wc 3020' is the page HTWeWc3020)
            own = by_key.get(r736._entry_page(base)) or by_key.get(r736._entry_page(base.replace("/", "")))
            located = own if own is not None and (head in copy[own] or any(it in copy[own] for it in long)) else None
            if located is None and long:
                score = {p: sum(it in copy[p] for it in long) for p in names}
                best = max(names, key=lambda p: score[p])
                located = best if score[best] else None
            if located is None and not long:          # a bare name, or short items only: a page that holds the name
                located = next((p for p in names if head in copy[p]), None)
            if located is None:
                counts["NO_PAGE_HELD"] += 1
                note_lost(page, name, body, [it for it in items if len(it) >= 2])
                rows.append({"page": page, "entry": name, "status": "NO_PAGE_HELD", "copy_page": None,
                             "page_of_its_name": own, "note": COPY_NOTES.get(name)})
                continue
            where[(page, name)] = located
            lacking = [it for it in items if it not in copy[located]]
            other = None
            if lacking:
                score = {p: sum(it in copy[p] for it in lacking if len(it) >= 12) for p in names if p != located}
                best = max(sorted(score), key=lambda p: score[p]) if score else None
                other = best if best is not None and score[best] else None
            still = [it for it in lacking if (other is None or it not in copy[other]) and len(it) >= 2]
            note_lost(page, name, body, still)
            name_held = head in copy[located] or (other is not None and head in copy[other])
            status = ("PART" if still else "NAME_LACKING" if not name_held else "SPLIT" if lacking and other else
                      "HELD" if located == own else "HELD_ON_ANOTHER_PAGE")
            counts[status] += 1
            in_one_run = (head + "".join(items)) in copy[located]
            # a part that the page holds more often than both pages of 2019 together hold it: written twice
            again_here = sorted({it for it in items if len(it) >= 8
                                 and copy[located].count(it) > max(1, old_text.count(it))}, key=items.index)
            if again_here:
                twice.append({"entry": name, "copy_page": located, "items_twice": len(again_here),
                              "characters": sum(len(x) for x in again_here)})
            if status in ("HELD", "HELD_ON_ANOTHER_PAGE") and not in_one_run:
                at = copy[located].find(head)
                unreached, again, in_order = _walk(copy[located], at + len(head), items)
                apart["otherwise" if unreached or not (again or not in_order) else
                      "a_part_twice" if again else "another_order"].append(name)
            if status == "HELD":
                continue
            rows.append({"page": page, "entry": name, "status": status, "copy_page": located,
                         "page_of_its_name": own, "other_page": other, "name_held": name_held,
                         "in_one_run": in_one_run, "items": len(items), "items_lacking": len(still),
                         "lacking": [x[:60] for x in still[:8]], "note": COPY_NOTES.get(name)})
    need = ("PART", "NAME_LACKING", "NO_PAGE_HELD")
    lacking_sections = [s for s in sections if s["items_lacking"]]
    noted = ({r["entry"] for r in rows if r["status"] in need}
             | {x["line"] for x in lines if x["status"] == "PART"})
    return {"entries": sum(counts.values()), "counts": dict(sorted(counts.items())), "rows": rows,
            "where": where,
            "copy_pages": len(copy), "copy_pages_with_distinct_text": distinct,
            "a_part_twice": twice,
            # every item that the copy lacks (an entry's items on the page or the two pages that hold the entry, a
            # section's on any page), with its kind
            "lacking_items": {"items_looked_for": looked, "lacking": len(lost),
                              "table_rows": sum(x["kind"] == "row" for x in lost),
                              "lines_of_transcription": [{"entry": x["entry"], "text": x["text"]} for x in lost
                                                         if x["kind"] != "row" and x["transcription"]],
                              "by_entry": dict(collections.Counter(x["entry"] for x in lost))},
            "lines_that_head_no_inscription": lines,
            "held_and_not_in_one_run": apart,
            "sections": {"read": len(sections), "with_an_introduction": sum(bool(s["items"]) for s in sections),
                         "lacking": lacking_sections,
                         "items_lacking": sum(s["items_lacking"] for s in sections)},
            "without_note": [r["entry"] for r in rows if r["status"] in need and not r["note"]]
            + [x["line"] for x in lines if x["status"] == "PART" and not x.get("note")]
            + [f"section {s['section']}" for s in lacking_sections if not s["note"]]
            + [f"{n}: held, and the page cannot be walked with its items" for n in apart["otherwise"]],
            "stale_notes": sorted(set(COPY_NOTES) - noted)
            + sorted(f"section {k[1]}" for k in set(COPY_SECTION_NOTES)
                     - {(s["page"], s["section"]) for s in lacking_sections})}


_IMG_MARK = re.compile(r"\{img:[^}]*\}")
_SITE_FOOT = re.compile(r"(?is)<br>\s*<a href='http://www\.people\.ku\.edu[^>]*>.*?</a>")
_DT = re.compile(r"(?i)<dt\b[^>]*>")
_DT_END = re.compile(r"(?i)<dt\b|<dd\b|</dl\b")
_BOLD = re.compile(r"(?is)<(b|strong)\b[^>]*>(.*?)</\1\s*>")


def _pages_text(pages_folder: Path, state: str) -> str:
    """The text of the two pages in one state, with no white space and no image names."""
    return "\n".join(_IMG_MARK.sub("", squash(_plain(r736.decode_page(
        (pages_folder / f"{p}_wayback_{state}.html").read_bytes())))) for p in PAGES_READ)


def copy_reverse(copy_folder: Path, pages_folder: Path) -> dict:
    """What the copy holds that Younger's pages of 2019 do not. Every item of five characters or more of every page
    of the copy (the site's own footer and the image names taken out) is looked for in the text of the two captures
    of 2019: whole, or in two pieces that both stand there (a browser moves text that a table holds outside its
    cells, and the copy was made with such a parser). An item that is not there is looked for in the last state and
    in the capture of Younger's homepage. A page with such an item needs a note in REVERSE_NOTES. NOTES says that
    the copy holds a page IO Za 10 and a page IO Zb 10 and that neither capture has both entries: the names are
    looked up."""
    old, new = _pages_text(pages_folder, "2019"), _pages_text(pages_folder, "2023_last")
    home_path = pages_folder / HOMEPAGE_FILE
    if sha256_file(home_path) != HOMEPAGE_SHA256:
        raise SystemExit("the homepage capture is not the pinned file")
    home = _IMG_MARK.sub("", squash(_plain(r736.decode_page(home_path.read_bytes()))))
    io10 = ("IO Za 10", "IO Zb 10")
    two_names = {state: [n for n, _ in raw_entries(pages_folder / f"misctexts_wayback_{state}.html") if n in io10]
                 for state in ("2019", "2023_last")}
    copy_names = {r736.page_name(p.stem) for p in copy_folder.glob("*.html")}
    n = held = pieces = 0
    odd: dict = {}
    for p in sorted(copy_folder.glob("*.html")):
        for it in structure(_SITE_FOOT.sub("", r736.read_page(p))):
            t = _IMG_MARK.sub("", item_squashed(it))
            if len(t) < 5:
                continue
            n += 1
            if t in old:
                held += 1
                continue
            words = _IMG_MARK.sub("", item_text(it)).replace(CELL.strip(), " ").split()
            if any(squash("".join(words[:k])) in old and squash("".join(words[k:])) in old
                   for k in range(1, len(words))):
                pieces += 1
                continue
            odd.setdefault(r736.page_name(p.stem), []).append(
                {"text": item_text(it)[:60], "in_the_last_state": t in new, "on_the_homepage": t in home})
    pages = {k: {"items": v, "in_the_last_state": sum(x["in_the_last_state"] for x in v),
                 "on_the_homepage": sum(x["on_the_homepage"] for x in v),
                 "note": REVERSE_NOTES.get(k)} for k, v in sorted(odd.items())}
    return {"items": n, "in_the_captures_of_2019": held, "in_two_pieces": pieces,
            "not_in_the_captures_of_2019": sum(len(v) for v in odd.values()), "pages": pages,
            "io_za_10_and_io_zb_10": {"entries_2019": two_names["2019"], "entries_last": two_names["2023_last"],
                                      "copy_pages": sorted(squash(n) for n in io10 if squash(n) in copy_names)},
            "without_note": sorted(k for k, v in pages.items() if not v["note"]),
            "stale_notes": sorted(set(REVERSE_NOTES) - set(pages))}


def dt_elements(pages_folder: Path, copy: dict) -> dict:
    """How the copy was cut, as its pages show it: the site made a page for each <dt> element of Younger's page that
    holds bold text, under its first bold text (the copy's pages '16' and '2' are two <dt> whose first bold text is a
    numeral of their table). This counts the <dt> elements of the pages of 2019 (a <dt> ends at the next <dt>, <dd>
    or </dl>) and looks for the text of each in the copy: of those that begin with bold text, the ones whose text
    is on no page; of the others, what is on no page, with whether it is a line of transcription. For the <dt>
    without bold text the rule gives the losses whole, where the comparison entry by entry finds them one by one."""
    everything = "\n".join(copy.values())
    out = {}
    for page in PAGES_READ:
        text = r736.decode_page((pages_folder / f"{page}_wayback_2019.html").read_bytes())
        n = named = empty = held = 0
        lacking, named_lacking = [], []
        for m in _DT.finditer(text):
            n += 1
            end = _DT_END.search(text, m.end())
            chunk = text[m.end():end.start() if end else len(text)]
            bold = _BOLD.search(chunk)
            sq = _IMG_MARK.sub("", squash(_plain(chunk)))
            texts = [item_text(i) for i in structure(chunk)]
            if (bold and not html.unescape(re.sub(TAG, "", chunk[:bold.start()])).strip()
                    and html.unescape(re.sub(TAG, "", bold.group(2))).strip()):
                named += 1
                # its own text (up to its first <dd>) is looked for item by item: a table may stand in it
                lost = [x for x in (item_squashed(i) for i in structure(chunk))
                        if len(x) >= 12 and x not in everything]
                if lost:
                    named_lacking.append({"text": " / ".join(texts)[:70], "items_on_no_page": len(lost)})
                continue
            if not sq:
                empty += 1
            elif sq in _IMG_MARK.sub("", everything):
                held += 1
            else:
                lacking.append({"text": " / ".join(texts)[:70], "transcription": any(
                    transcription_line(x) and any(is_group(t) for t in x.split()) for x in texts)})
        out[page] = {"dt_elements": n, "begin_with_bold_text": named,
                     "begin_with_bold_text_and_lack_text": named_lacking,
                     "others": n - named, "others_empty": empty, "others_held": held, "others_on_no_page": lacking}
    return out


# Two other pages of Younger's site, and the archive's index of one of them: not compared; controls that a run
# needs (they stand beside R736's inputs). The homepage as the Wayback Machine held it in
# 2023 (the file R736's inputs name index_wayback_2023.html; its capture's timestamp was not recorded), and his
# third page of texts, 'Presumably Religious Inscriptions' (religioustexts.html): the capture of 2013-11-11, fetched
# on 2026-11-24, which is byte for byte the file that R736's inputs hold as religioustexts_wayback_2023.html, and
# the archive's index of that page from 2013 on, as fetched on 2026-11-24.
HOMEPAGE_FILE = "index_wayback_2023.html"
HOMEPAGE_SHA256 = "454c06f0c2880679ab0a3cdb1746be8f4a50dc68aa6dcdb94a16c9500d2b43a0"
RELIGIOUS_FILES = ("religioustexts_wayback_2023.html", "religioustexts_wayback_20131111.html")
RELIGIOUS_SHA256 = "8fbc9cc744d662512edd8bccbe5abcf856dab7bcd2daeb1921375af3fb743744"
RELIGIOUS_INDEX = "cdx_religioustexts.txt"
RELIGIOUS_INDEX_SHA256 = "ef132d2ffdad541b7bdd576e82994bef9c9450c6cdd34dd4add93bcdacdc54a5"
RELIGIOUS_FIRST = "20131111225324"          # the first capture of the content that the page has kept since
HOMEPAGE_315 = ("GORILA cites sign *315 (vol. 5, pp. xlviii, 295) as occuring in the following documents: HT 9a.2, "
                "17.2, 19.2, 42[+]59.2, 49a.4; and KH 82.3.",
                "In its presentation of those documents (vols. 1 & 4) GORILA does not specifically cite that sign "
                "but draws it as if it were simply sign A02 RO.",
                "I have followed their lead and have cited the sign as *315/")


# the five control files of a run, in the folder of Younger's pages
CONTROL_FILES = {UPDATES_FILE: UPDATES_SHA256, HOMEPAGE_FILE: HOMEPAGE_SHA256, RELIGIOUS_FILES[0]: RELIGIOUS_SHA256,
                 RELIGIOUS_FILES[1]: RELIGIOUS_SHA256, RELIGIOUS_INDEX: RELIGIOUS_INDEX_SHA256}


def inputs_missing() -> list:
    """What a run needs and does not find: the two folders, and in the folder of Younger's pages R736's six pinned
    files (four captures, two index files) and the five control files. (A file that is there and is not the pinned
    one stops the run.)"""
    missing = []
    if not r736.COMMENTARY.is_dir():
        missing.append("the site's copy of Younger's commentary (LINA_YOUNGER_COMMENTARY)")
    if not r736.PAGES.is_dir():
        missing.append("Younger's archived pages (LINA_R736_INPUTS)")
    else:
        missing += [f"{f} in the folder of Younger's pages"
                    for f in list(r736.YOUNGER_PAGES) + list(r736.YOUNGER_INDEX) + list(CONTROL_FILES)
                    if not (r736.PAGES / f).exists()]
    return missing


def strings_315(folder: Path) -> dict:
    """NOTES 'sign 315' says that the six rows that gain '*315/RO' are every place where the pages of 2019 had the
    string SA-RO or *315: the strings are counted in the text of the two pages (no white space, so that a tag
    between two signs does not part them)."""
    old, new = _pages_text(folder, "2019"), _pages_text(folder, "2023_last")
    return {"2019": {"SA-RO": old.count("SA-RO"), "*315": old.count("*315")},
            "last": {"SA-RO": new.count("SA-RO"), "*315/RO": new.count("*315/RO"), "*315": new.count("*315")}}


def other_pages(folder: Path) -> dict:
    """The controls from Younger's homepage and from his third page of texts. Each quoted string must stand in its
    file, and the files of the third page must be the content that the archive's index counts."""
    home = folder / HOMEPAGE_FILE
    files = [folder / f for f in RELIGIOUS_FILES]
    index = folder / RELIGIOUS_INDEX
    if (sha256_file(home) != HOMEPAGE_SHA256 or any(sha256_file(f) != RELIGIOUS_SHA256 for f in files)
            or sha256_file(index) != RELIGIOUS_INDEX_SHA256):
        raise SystemExit("the homepage capture, the page of religious texts or its index is not the pinned file")
    flat = " ".join(html.unescape(re.sub(TAG, " ", r736.decode_page(home.read_bytes()))).split())
    tight = squash(flat)
    if any(squash(q) not in tight for q in HOMEPAGE_315):
        raise SystemExit("the homepage capture does not hold the passage on sign 315 as quoted")
    out = {"homepage": {"file": HOMEPAGE_FILE, "sha256": HOMEPAGE_SHA256, "on_sign_315": list(HOMEPAGE_315)}}
    raw = r736.decode_page(files[0].read_bytes())
    flat = " ".join(html.unescape(re.sub(TAG, " ", raw)).split())
    m = _DATE_LINE.search(flat)
    rows = [cells for kind, cells in structure(raw) if kind == "row"]
    marked = [cells for kind, cells in structure(raw, marks=True) if kind == "row"]
    io2 = next((k for k, c in enumerate(rows) if c and c[0] == "IO Za 2.2"), None)
    io10 = next((k for k, c in enumerate(rows) if c and c[0] == "IO Zb 10"), None)
    if io2 is None or io10 is None or m is None or len(marked) != len(rows):
        raise SystemExit("the page of religious texts does not hold the rows of IO Za 2.2 and IO Zb 10")
    caps = [line.split() for line in index.read_text(encoding="ascii").splitlines() if line.strip()]
    ok = [c for c in caps if c[1] == "200"]
    since = [c for c in ok if c[0] >= RELIGIOUS_FIRST]
    digests = sorted({c[2] for c in since})
    if len(digests) != 1 or not since or since[0][0] != RELIGIOUS_FIRST:
        raise SystemExit("the archive's index of the page of religious texts is not as recorded")
    sha1 = base64.b32encode(hashlib.sha1(files[0].read_bytes()).digest()).decode("ascii")
    if sha1 != digests[0]:                         # the index's digest is the SHA-1 of a capture's bytes, in base32
        raise SystemExit("the files of the page of religious texts are not the content that the index counts")
    out["religious_texts"] = {
        "files": list(RELIGIOUS_FILES), "sha256": RELIGIOUS_SHA256, "index": RELIGIOUS_INDEX,
        "index_sha256": RELIGIOUS_INDEX_SHA256, "last_update_it_gives": " ".join(m.group(1).split()),
        "row_IO_Za_2.2": [c for c in rows[io2] if c],
        # the row with its marks: Younger underlines no sign of it
        "doubt_marks_in_row_IO_Za_2.2": underlined(item_text(("row", marked[io2]))),
        "row_IO_Zb_10": [c for c in rows[io10] if c],
        "captures_with_content_since": {"first": since[0][0], "last": since[-1][0], "captures": len(since),
                                        "digests": len(digests), "the_files_are_that_content": True},
        "earlier_captures_in_the_index": len(ok) - len(since)}
    return out


# ------------------------------------------------------------------------ part 4: Del Freo and Zurbach 2011
def del_freo(folder: Path, layer: dict) -> dict:
    """DEL_FREO against the pages and the layer. Every quote must stand in its entry in the last state and must not
    stand in the entry of the same key in 2019. Every entry of the last state that names Del Freo and Zurbach and
    holds a status word must be in the table or in DEL_FREO_NOT_A_STATUS."""
    last, old = {}, {}
    for page in PAGES_READ:
        for state, store in (("2019", old), ("2023_last", last)):
            for name, body in raw_entries(folder / f"{page}_wayback_{state}.html"):
                flat = " ".join(item_text(i) for i in structure(body))
                store.setdefault(name if state == "2023_last" else r736.entry_key(name), flat)
    rows, bad = [], []
    for d in DEL_FREO:
        flat = last.get(d["entry"])
        if flat is None or d["quote"] not in flat:
            bad.append(f"{d['entry']}: the quote is not in the entry of the last state")
            continue
        if d["quote"] in old.get(r736.entry_key(d["entry"]), ""):
            bad.append(f"{d['entry']}: the quote stands in the entry of 2019 too")
        rec = d["record"]
        if rec is not None and rec not in layer:
            raise SystemExit(f"DEL_FREO names {rec}, which is not a record")
        ann = (layer.get(rec) or {}).get("r710") or {}
        rows.append({**d, "record_tokens": [t for t in (layer.get(rec) or {}).get("transliteratedWords") or []
                                            if t != NL] if rec else None,
                     "record_flags": [f.split(":")[0] for f in ann.get("flags", [])] if rec else None})
    scan = sorted(n for n, flat in last.items()
                  if re.search(r"Del F[Rr]eo", flat) and _STATUS_WORD.search(flat) and not n.startswith(SECTION_MARK))
    known = {d["entry"] for d in DEL_FREO} | set(DEL_FREO_NOT_A_STATUS)
    bad += [f"{n}: names Del Freo and Zurbach with a status word and is in no table" for n in scan if n not in known]

    def renames(flat):
        return any(re.search(r"Del F[Rr]eo", flat[max(0, w.start() - _RENAME_WINDOW):w.end() + _RENAME_WINDOW])
                   for w in _RENAME_WORD.finditer(flat))
    scan_names = sorted(n for n, flat in last.items() if not n.startswith(SECTION_MARK) and renames(flat))
    renamed = {d["entry"] for d in DEL_FREO if d["status"] == "renamed"}
    # an entry of the table with a status may speak of its name too (HAR Zb 1: 'used to be filed under "TEL"')
    bad += [f"{n}: names Del Freo and Zurbach beside a word of renaming and is in no table" for n in scan_names
            if n not in {d["entry"] for d in DEL_FREO} and n not in DEL_FREO_NOT_A_RENAME]
    bad += [f"{n}: 'renamed' in the table, and the scan for a word of renaming does not find it"
            for n in sorted(renamed) if n not in scan_names]

    def text_and_no_flag(status, read):
        return [r["record"] for r in rows if r["status"] == status and (r["page"] == 86) == read
                and r["record_tokens"] and not r["record_flags"]]
    return {"rows": rows, "problems": bad, "entries_found_by_the_scan": scan,
            "not_a_status": DEL_FREO_NOT_A_STATUS,
            "entries_found_by_the_scan_for_names": scan_names, "not_a_rename": DEL_FREO_NOT_A_RENAME,
            "doubtful_on_page_86_with_a_text_and_no_flag": text_and_no_flag("doubtful", True),
            "doubtful_by_younger_alone_with_a_text_and_no_flag": text_and_no_flag("doubtful", False),
            "unpublished_by_younger_with_a_text": [r["record"] for r in rows if r["status"] == "unpublished"
                                                    and r["record_tokens"]]}


# --------------------------------------------------------------------------------------------- part 5: PR #14
# The candidates' records that the pull request changes, each with a run of tokens that holds the candidate's place
# and that must stand in the base and in the build alike (the builds write no break mark on HT 73 .3's group): the
# run in the transliteration, the parallel tokens of the glyphs and of the gloss, and the glyphs of the run in the
# two glyph strings.
PR_CANDIDATE_PLACES = {"HT62+73": ["SA-RO-QE"],                       # HT 73 .3
                       "PEZg6": ["TA-NA-MA-JE", NL, "\u2014"]}        # the ruling after the second word


def read_build(path: Path, policy: str) -> dict:
    mod = _load("lineara_js_to_json_r739", "tools/lineara_js_to_json.py")
    return mod.extract_map(path.read_text(encoding="utf-8"), "inscriptions", duplicate_policy=policy)


def builds_present() -> bool:
    return (BUILD.exists() and sha256_file(BUILD) == BUILD_SHA256 and BASE.exists()
            and sha256_file(BASE) == BASE_SHA256)


def pull_request(layer: dict, add: dict):
    """The pull request's changed records, and for every record that an entry of CHANGES or of ADDED names: whether
    the pull request changes it, and whether the build's transliteration equals the layer's; apart, the records
    named by an outcome that says that there is something to record. None when the builds are not here."""
    if not builds_present():
        return None
    build = read_build(BUILD, "error")
    base = read_build(BASE, "last")          # the base holds the key KH101 twice; the later entry is the one served

    def text(rec):
        return None if rec is None else {f: rec.get(f) for f in TEXT_FIELDS}
    changed = sorted(k for k in set(base) | set(build) if text(base.get(k)) != text(build.get(k)))
    named = collections.OrderedDict()             # every record that an entry of CHANGES or of ADDED names
    quiet = (SAME, NOT_T, "NO_TEXT", "MOVED", "CROSS_REFERENCE")
    loud = set()
    for e in CHANGES:
        for r in e["records"]:
            named.setdefault(r, []).append(f"{e['entry']}: {e['outcome']}")
            if e["outcome"] not in quiet:
                loud.add(r)
    for page in PAGES_READ:
        for row in add["pages"][page]:
            for r in row["records"]:
                named.setdefault(r, []).append(f"{row['entry']} (added): {row['outcome']}")
                if row["outcome"] not in quiet:
                    loud.add(r)
    cand = [r for e in CHANGES if e["outcome"] == CAND for r in e["records"]]
    cand += [r for page in PAGES_READ for row in add["pages"][page] if row["outcome"] == "CANDIDATE"
             for r in row["records"]]
    cand = list(dict.fromkeys(cand))
    cand_changed = [r for r in cand if r in changed]
    if sorted(cand_changed) != sorted(PR_CANDIDATE_PLACES):
        raise SystemExit(f"PR_CANDIDATE_PLACES is not the candidates' records that the pull request changes: "
                         f"{cand_changed}")

    def place(rec, run):
        """The run's parallel tokens of the glyphs and of the gloss, and whether the run's glyphs stand in the two
        glyph strings; None where the run is not in the transliteration or the token lists are not parallel."""
        tw = rec["transliteratedWords"]
        k = next((k for k in range(len(tw) - len(run) + 1) if tw[k:k + len(run)] == run), None)
        if k is None or len(rec["words"]) != len(tw) or len(rec["translatedWords"]) != len(tw):
            return None
        glyphs = rec["words"][k:k + len(run)]
        return {"words": glyphs, "translatedWords": rec["translatedWords"][k:k + len(run)],
                "in_the_glyph_strings": all("".join(glyphs) in rec[f] for f in ("parsedInscription", "transcription"))}
    places = {}
    for r, run in PR_CANDIDATE_PLACES.items():
        a, b = place(base[r], run), place(build[r], run)
        places[r] = {"tokens_of_the_place": run, "in_the_base": a is not None, "in_the_build": b is not None,
                     "glyphs_and_gloss_the_same": a is not None and a == b and a["in_the_glyph_strings"]}
    if not all(v["in_the_base"] and v["in_the_build"] and v["glyphs_and_gloss_the_same"] for v in places.values()):
        raise SystemExit(f"the pull request changes a candidate's place: {places}")
    rows = []
    for r, why in named.items():
        b = build.get(r)
        rows.append({"record": r, "outcomes": why, "pull_request_changes_it": r in changed,
                     "in_the_build": b is not None,
                     "build_transliteration_equals_layer": None if b is None else
                     b.get("transliteratedWords") == layer[r].get("transliteratedWords"),
                     "build_tokens": None if b is None else [t for t in b.get("transliteratedWords") or [] if t != NL]})
    return {"head": BUILD_HEAD, "commits": BUILD_COMMITS, "sha256": BUILD_SHA256, "base": BASE_HEAD,
            "base_sha256": BASE_SHA256, "records_changed": len(changed),
            "records_changed_in_transliteration": sum(
                (base.get(k) or {}).get("transliteratedWords") != (build.get(k) or {}).get("transliteratedWords")
                for k in changed),
            "named_records": rows,
            "named_and_changed": sorted(x["record"] for x in rows if x["pull_request_changes_it"]),
            # of those, the records named by an outcome other than SAME, NOT_TRANSCRIPTION, NO_TEXT, MOVED or
            # CROSS_REFERENCE; that the pull request changes a record does not say that it changes the place
            "named_with_something_to_record": sorted(loud),
            "named_with_something_to_record_and_changed": sorted(
                x["record"] for x in rows if x["pull_request_changes_it"] and x["record"] in loud),
            # the records of the candidates (CHANGES and ADDED), those that the pull request changes, and whether
            # the tokens of the candidate's place stand in the base and in the build
            "candidates_records": cand, "candidates_records_changed": cand_changed, "candidates_places": places}


# ------------------------------------------------------------------------------------------------------- main
def problems(report: dict) -> dict:
    """What keeps the round from writing a report: a hunk with no explanation, an explanation with no hunk, a check
    that does not hold, an added entry or a gap of the copy with no note, a quote that is not where it is said to be."""
    cen, add, cop = report["census"], report["added"], report["copy"]
    found = {"unexplained": cen["unexplained"], "stale_changes": cen["stale_changes"],
             "stale_commentary_readings": cen["stale_commentary_readings"], "failed_checks": cen["failed_checks"],
             "added_missing": add["missing"], "added_stale": add["stale"],
             "added_records_not_named": add["records_found_and_not_named"],
             "copy_without_note": cop["without_note"], "copy_stale_notes": cop["stale_notes"],
             "copy_reverse_without_note": cop["reverse"]["without_note"],
             "copy_reverse_stale_notes": cop["reverse"]["stale_notes"],
             "del_freo": report["del_freo"]["problems"]}
    return {k: v for k, v in found.items() if v}


def layer_as_r738_left_it() -> dict:
    """The layer as R738 left it, as R710 builds it: R710 without R740, the next round to change the layer."""
    r710 = _load("r710_for_r739", "analysis/r710_current_corpus.py")
    return r710.build(with_r740=False)[1]


def run(draft: bool = False) -> dict:
    missing = inputs_missing()
    if missing:
        raise SystemExit("R739 needs, and does not find: " + "; ".join(missing))
    for f, digest in CONTROL_FILES.items():
        if sha256_file(r736.PAGES / f) != digest:
            raise SystemExit(f"{f} is not the pinned file")
    ident = r736.commentary_identity(r736.COMMENTARY)
    if (ident["files"], ident["sha256"]) != (r736.COMMENTARY_FILES, r736.COMMENTARY_SHA256):
        raise SystemExit(f"the commentary copy is not R736's pinned one: {ident}")
    layer = layer_as_r738_left_it()
    layer_sha = hashlib.sha256((json.dumps(layer, ensure_ascii=False, indent=0) + "\n").encode("utf-8")).hexdigest()
    if layer_sha != LAYER_SHA256:                 # the layer as R710 writes it to its file
        raise SystemExit(f"R710's build(with_r740=False) is not the layer this census was made on: {layer_sha}")
    r737_notes = json.loads(R737_REPORT.read_text(encoding="utf-8"))["notes"]
    leads = r736.r734_lead_records()
    index = r736.archive_index(r736.PAGES)
    st = states(r736.PAGES)
    parsed = parser_check(r736.PAGES)
    copy = copy_pages(r736.COMMENTARY)
    cop = copy_against_2019(copy, r736.PAGES)
    cen = census(st, layer, leads, copy, r737_notes, cop.pop("where"))
    marks = doubt_marks(st, cen.pop("pairs"))
    cen["strings_of_sign_315"] = strings_315(r736.PAGES)
    add = added(cen, layer)
    cop["reverse"] = copy_reverse(r736.COMMENTARY, r736.PAGES)
    cop["dt_elements"] = dt_elements(r736.PAGES, copy)
    dfz = del_freo(r736.PAGES, layer)
    pr = pull_request(layer, add)
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    report = {"round": "r739", "post_hoc": True, "commentary": ident, "layer_sha256": layer_sha,
              "captures": {f: cap for f, (cap, _) in sorted(r736.YOUNGER_PAGES.items())}, "archive_index": index,
              "page_dates": date_lines(r736.PAGES),
              "parser_check": parsed, "census": cen, "doubt_marks": marks, "added": add, "copy": cop,
              "del_freo": dfz, "updates_log": updates_log(r736.PAGES), "other_pages": other_pages(r736.PAGES),
              # the two builds are local inputs of their own: where they are absent the recorded values stand
              "pull_request": pr if pr is not None else prev.get("pull_request"),
              "notes": NOTES, "input_hashes": {"script": text_sha(Path(__file__))}}
    bad = problems(report)
    if bad and not draft:
        raise SystemExit("the census is not explained in full, no report is written: "
                         + "; ".join(f"{k} {len(v)}: {v[:5]}" for k, v in bad.items()))
    return json.loads(json.dumps(report, ensure_ascii=False))


def results_text(report: dict) -> str:
    cen, add, cop, pr = report["census"], report["added"], report["copy"], report["pull_request"]
    out = ["=" * 78, "R739 -- YOUNGER'S PAGES AFTER THE SITE'S COPY: A CENSUS (post hoc; no data changes)",
           "=" * 78, ""]
    w = out.append
    w("INPUTS   Younger's pages, the Wayback Machine's captures: " + ", ".join(
        f"{f.split('_wayback')[0]} {cap[:8]}" for f, cap in report["captures"].items()))
    w("         the date that each capture's head gives as its last update: " + ", ".join(
        f"{f.split('_wayback')[0]} {'2019' if '2019' in f else 'last'}: {d}" for f, d in report["page_dates"].items()))
    w(f"         the site's copy: {report['commentary']['files']} files; the layer {report['layer_sha256'][:16]}...")
    pc = report["parser_check"]
    w(f"         the item parser holds every entry's text: {pc['equal']} of {pc['entries_read']} entries read "
      f"(four files, section introductions included) item for item, {len(pc['another_order'])} with the same "
      f"characters in another order")
    for page in PAGES_READ:
        p = cen["pages"][page]
        w(f"{page:<10}{p['entries_2019']} entries in 2019 ({len(p['entries_that_head_no_inscription'])} of them head "
          f"no inscription), {p['entries_last']} in the last state; matched {p['matched_by_key']} by key and "
          f"{p['matched_by_rename']} by RENAMES; {p['entries_changed']} changed (section introductions: "
          f"{p['sections_2019']} and {p['sections_last']}, {p['sections_matched']} matched, "
          f"{p['sections_changed']} changed)")
        w("          hunks: " + ", ".join(f"{k} {v}" for k, v in p["hunks"].items())
          + f"; entries only in 2019: {len(p['only_2019'])}; only in the last state: {len(p['only_last'])}; left out "
            f"of the comparison in the last state: {len(p['left_out_last'])}")
        w(f"          matched entries whose name differs ({len(p['renamed'])}): " + "; ".join(p["renamed"]))
    w("")
    w(f"ROWS AND LINES OF TRANSCRIPTION THAT CHANGED: {len(cen['rows'])} hunks in {len(cen['changes'])} places.")
    w("         hunks by outcome: " + ", ".join(f"{k} {v}" for k, v in cen["by_outcome"].items()))
    w("         places by outcome: " + ", ".join(f"{k} {v}" for k, v in cen["places_by_outcome"].items()))
    w("         the site's copy holds, of the two states of a changed item: " + ", ".join(
        f"{k} {v}" for k, v in cen["copy_holds"].items()))
    stands = {"with": "Younger's later text is the edition's", "against": "against the edition",
              "partly": "partly the edition's"}
    for code in (CAND, LEAD, VAR, FLAG, HAS, NOTATION):
        for i, e in enumerate(cen["changes"]):
            if e["outcome"] != code:
                continue
            mark = f" [{stands[e['edition']]}]" if e.get("edition") else " [no edition read]"
            w(f"  {code} {e['entry']} ({', '.join(e['records']) or '-'}; {e.get('kind', '-')}){mark}")
            for r in (r for r in cen["rows"] if r["change"] == i):
                w(f"      - {r.get('old_underlined', r['old'])[:110]}")
                w(f"      + {r.get('new_underlined', r['new'])[:110]}")
            w(f"      {e['why']}")
            if e.get("edition_text"):
                w(f"      Edition: {e['edition_text']}")
    w("")
    w("DOUBT MARKS (Younger's underlining) THAT A CHANGED PLACE LOSES OR GAINS:")
    for e in cen["changes"]:
        if "doubt_marks_lost" in e:
            w(f"  {e['entry']} ({e['outcome']}): lost {', '.join(e['doubt_marks_lost']) or '-'}; gained "
              f"{', '.join(e['doubt_marks_gained']) or '-'}")
    w("DOUBT MARKS that differ where the text is the same: " + ", ".join(
        f"{page} {len(report['doubt_marks'][page])}" for page in PAGES_READ))
    for page in PAGES_READ:
        for r in report["doubt_marks"][page]:
            w(f"  {r['entry']:<14} - {r['old'][:100]}")
            w(f"  {'':<14} + {r['new'][:100]}")
    w("")
    remarks = [e for e in cen["changes"] if e.get("reading")]
    w(f"COMMENTARY THAT STATES OR BEARS ON A READING ({len(cen['commentary_readings'])} lines of commentary, and "
      f"{len(remarks)} remark among the rows and lines that bears on a sign and that none of them covers; listed, "
      f"not adjudicated):")
    for c in cen["commentary_readings"]:
        w(f"  {c['entry']}: {c['what']}")
    for e in remarks:
        w(f"  {e['entry']}: {e['reading']}")
    w("")
    w("ENTRIES THAT ONLY THE LAST STATE HAS, BY OUTCOME: " + ", ".join(
        f"{k} {v}" for k, v in add["by_outcome"].items()))
    for page in PAGES_READ:
        for r in add["pages"][page]:
            if r["outcome"] not in ("NO_TEXT", "CROSS_REFERENCE", "MOVED"):
                w(f"  {r['outcome']} {r['entry']} ({', '.join(r['records']) or 'no record'}): {r['what']}")
            for rec, why in r.get("other_objects", {}).items():
                w(f"  {r['outcome']} {r['entry']} (not the record {rec}): {r['what']}. {why[0].upper()}{why[1:]}")
    w("")
    w("THE COPY AGAINST YOUNGER'S PAGE OF 2019: " + ", ".join(f"{k} {v}" for k, v in cop["counts"].items())
      + f" (of {cop['entries']} entries that head an inscription)")
    for r in cop["rows"]:
        if r["status"] in ("PART", "NAME_LACKING", "NO_PAGE_HELD"):
            w(f"  {r['status']} {r['entry']} ({r.get('items_lacking', '-')} of {r.get('items', '-')} items lacking on "
              f"{r['copy_page']}): {r['note'][0]}: {r['note'][1]}")
        elif r["status"] == "SPLIT":
            w(f"  SPLIT {r['entry']}: on {r['copy_page']} and {r['other_page']}")
    held = [r for r in cop["rows"] if r["status"] == "HELD_ON_ANOTHER_PAGE"]
    w("  HELD_ON_ANOTHER_PAGE: " + "; ".join(
        f"{r['entry']} on {r['copy_page']}" + (f" (its own name's page, {r['page_of_its_name']}, holds another entry)"
                                               if r["page_of_its_name"] else "") for r in held))
    apart = cop["held_and_not_in_one_run"]
    w(f"  a part of the entry stands twice on its page ({len(cop['a_part_twice'])} entries; items of eight "
      f"characters or more that the page holds more often than the pages of 2019 do): "
      + "; ".join(f"{x['entry']} ({x['characters']} characters)" for x in cop["a_part_twice"]))
    w(f"  held, and not as one run of text: with a part twice in the middle of the entry: "
      f"{', '.join(apart['a_part_twice']) or 'none'}; with the items in another order: "
      f"{', '.join(apart['another_order']) or 'none'}")
    w(f"  the copy's {cop['copy_pages']} files hold {cop['copy_pages_with_distinct_text']} distinct texts (a page is "
      f"repeated under the number of a range, the part of a join or a second form of the name)")
    li = cop["lacking_items"]
    w(f"  item by item: of {li['items_looked_for']} items of the page of 2019 the copy lacks {li['lacking']}; table "
      f"rows among them: {li['table_rows']}; lines of transcription: "
      + ("; ".join(f"{x['entry']}: {x['text']}" for x in li["lines_of_transcription"]) or "none"))
    lines = cop["lines_that_head_no_inscription"]
    w(f"  the {len(lines)} bold lines that head no inscription, each looked for whole on any page: "
      + "; ".join(f"{x['line']} ({x['page']}): " + (f"held on {', '.join(x['copy_pages'][:2])}" if x["status"] == "HELD"
                                                   else f"in part, {x['items_lacking']} of {x['items']} items "
                                                        f"lacking: {x['note'][0]}: {x['note'][1]}") for x in lines))
    sec = cop["sections"]
    w(f"  section introductions: {sec['read']} sections, {sec['with_an_introduction']} with text after the title; "
      f"{len(sec['lacking'])} lack {sec['items_lacking']} items on every page of the copy:")
    for s in sec["lacking"]:
        w(f"    {s['section']} ({s['items_lacking']} of {s['items']}): {s['note']}")
    w("  the <dt> elements of the pages of 2019 (the site made a page for each one that holds bold text, under "
      "its first bold text):")
    for page in PAGES_READ:
        d = cop["dt_elements"][page]
        w(f"    {page}: {d['dt_elements']} <dt>, {d['begin_with_bold_text']} begin with bold text, and "
          f"{len(d['begin_with_bold_text_and_lack_text'])} of those lack text in the copy"
          + "".join(f" ({x['text'][:40]}: {x['items_on_no_page']} items on no page)"
                    for x in d["begin_with_bold_text_and_lack_text"])
          + f"; of the other {d['others']}: {d['others_empty']} empty, {d['others_held']} with their text in the "
            f"copy, {len(d['others_on_no_page'])} on no page; lines of transcription among those: "
          + ("; ".join(x["text"] for x in d["others_on_no_page"] if x["transcription"]) or "none"))
    rev = cop["reverse"]
    w(f"  the other way round: {rev['items']} items of the copy's pages (five characters or more); "
      f"{rev['in_the_captures_of_2019']} are in the captures of 2019, {rev['in_two_pieces']} in two pieces; "
      f"{rev['not_in_the_captures_of_2019']} are not, on {len(rev['pages'])} pages:")
    for name, v in rev["pages"].items():
        w(f"    {name} ({len(v['items'])} items; in the last state {v['in_the_last_state']}; on Younger's homepage "
          f"{v['on_the_homepage']}): {v['note'][0]}: {v['note'][1]}")
    two = rev["io_za_10_and_io_zb_10"]
    w(f"    the entry's name in the capture of 2019: {', '.join(two['entries_2019'])}; in the last state: "
      f"{', '.join(two['entries_last'])}; pages of the copy: {', '.join(two['copy_pages'])}")
    w("")
    dfz = report["del_freo"]
    w(f"DEL FREO AND ZURBACH 2011 IN THE LAST STATE: {len(dfz['rows'])} entries cite the list with a status or "
      f"for a name alone (page 86 read; the other pages cited from Younger); the scan for a word of renaming "
      f"finds: {', '.join(dfz['entries_found_by_the_scan_for_names'])}")
    for d in dfz["rows"]:
        w(f"  {d['entry']:<14} p. {d['page']:<3} {d['status']:<12} record {d['record'] or '-':<9} tokens "
          f"{' '.join(d['record_tokens'] or []) or '-'}; flags: {', '.join(d['record_flags'] or []) or 'none'}"
          + (f"; page 86: {d['page_86']}" if d["page_86"] else "") + (f" ({d['note']})" if d.get("note") else ""))
    w("         doubtful on page 86, a text and no flag: "
      + ", ".join(dfz["doubtful_on_page_86_with_a_text_and_no_flag"]))
    w(f"         doubtful by Younger's citation alone, a text and no flag: "
      f"{', '.join(dfz['doubtful_by_younger_alone_with_a_text_and_no_flag'])}")
    w(f"         unpublished by Younger's citation, and the record holds a text: "
      f"{', '.join(dfz['unpublished_by_younger_with_a_text'])}")
    w("")
    log = report["updates_log"]
    w(f"YOUNGER'S OWN LOG OF UPDATES (last update {log['last_update_it_gives']}), the entries after the capture "
      f"of 2019:")
    for e in log["entries_after_the_capture_of_2019"]:
        w(f"  {e['date']}: {e['log']} -- {e['census']}")
    w(f"  Limits: {log['limits']}")
    w("")
    other = report["other_pages"]
    w("OTHER PAGES OF YOUNGER'S SITE (not compared; controls):")
    w("  homepage, on sign 315: '" + " ".join(other["homepage"]["on_sign_315"][:2]) + " [...] "
      + other["homepage"]["on_sign_315"][2] + "RO'")
    s315 = cen["strings_of_sign_315"]
    w("  the strings in the text of the two pages: in 2019 " + ", ".join(f"'{k}' {v}" for k, v in s315["2019"].items())
      + "; in the last state " + ", ".join(f"'{k}' {v}" for k, v in s315["last"].items()))
    rel = other["religious_texts"]
    c = rel["captures_with_content_since"]
    w(f"  'Presumably Religious Inscriptions': its head gives {rel['last_update_it_gives']} as its last "
      f"update; the archive's index has one content for it in {c['captures']} captures from {c['first'][:8]} "
      f"to {c['last'][:8]}; rows: {' | '.join(rel['row_IO_Za_2.2'])} (underlined signs: "
      f"{len(rel['doubt_marks_in_row_IO_Za_2.2'])}); {' | '.join(rel['row_IO_Zb_10'])}")
    w("")
    if pr:
        w(f"PR #14 ({pr['head']}, {pr['commits']} commits, on {pr['base']}): {pr['records_changed']} records "
          f"changed, {pr['records_changed_in_transliteration']} in their transliteration. Of the "
          f"{len(pr['named_records'])} records that the census names it changes {len(pr['named_and_changed'])}: "
          f"{', '.join(pr['named_and_changed'])}")
        w(f"         of the {len(pr['named_with_something_to_record'])} named by an outcome other than SAME, "
          f"NOT_TRANSCRIPTION, NO_TEXT, MOVED or CROSS_REFERENCE it changes "
          f"{len(pr['named_with_something_to_record_and_changed'])}: "
          f"{', '.join(pr['named_with_something_to_record_and_changed'])} (the record, not always the place)")
        w(f"         of the {len(pr['candidates_records'])} records of the candidates it changes "
          f"{len(pr['candidates_records_changed'])}: {', '.join(pr['candidates_records_changed'])}; the tokens of the "
          f"candidate's place (transliteration, glyphs, gloss) stand in the base and in the build alike: "
          + ", ".join(f"{r} " + ("yes" if v["in_the_base"] and v["in_the_build"] and v["glyphs_and_gloss_the_same"]
                                   else "NO") for r, v in pr["candidates_places"].items()))
        w("")
    for k, note in report["notes"].items():
        w(f"NOTE {k}: {note}")
    return "\n".join(out) + "\n"


def main() -> dict:
    report = run(draft="--draft" in sys.argv)
    text = results_text(report)
    print(text, end="")
    for k, v in problems(report).items():
        print(f"PROBLEM {k}: {len(v)}: {v[:8]}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text(text, encoding="utf-8", newline="\n")
    return report


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
