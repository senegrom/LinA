"""R736: the census of Younger's bullets against the current corpus (post hoc; no data changes).

Three groups of tests. Parser and classes: on made-up snippets, no input needed. Report: the committed report against
the layer it describes, with no local input -- every row's outcome and every checked divider's answer is derived again
from the report's own units and the layer. Live: with the site's copy of Younger's commentary
(LINA_YOUNGER_COMMENTARY) and Younger's archived pages (LINA_R736_INPUTS), the whole round runs again and must give
the committed report byte for byte.

The Report tests pin the report and recompute it with the round's own functions: they guard against a change of the
layer, of the functions or of the report, not against an error that the functions and the report share. The Parser
tests and the Live test are what test the functions and the inputs.

The census describes the layer as R735 left it. R737 adopted its finds and changed the current corpus, so the script
and these tests rebuild R735's layer (R710's build with with_r737=False) and check its sha256; R737's errata module
runs the census again on the new layer.
"""
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r736" / "younger_bullets_census.json"
RESULTS = ROOT / "analysis" / "r736_younger_bullets_census_results.txt"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class ParserAndClasses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = _load("r736_census_parser_test", "analysis/r736_younger_bullets_census.py")
        cls.b, cls.s = cls.m.BULLET, cls.m.SOFT

    def test_hard_spaces_and_soft_boundaries(self):
        """White space inside a text node is a hard space; a tag between two pieces of text leaves a soft boundary;
        a hyphen at a soft boundary joins, and so does a subscript; the erasure images are double brackets."""
        b, s = self.b, self.s
        page = ("<dt><b>XX 1</b></dt><table><tr><td>a.1</td>"
                f"<td>\n KU-RO\n <u>\n  {b}\n </u>\n</td>"
                f"<td>RA\n<sub>\n2\n</sub>\n-U {b} TE</td>"
                f"<td>I-\n<u>\nDA\n</u>\n-{b}[</td>"
                f"<td>]PA-RI-DE\n<img src=\"./commentary/images/openerase.jpg\"/>\n{b}\n"
                "<img src=\"./commentary/images/closeerase.jpg\"/></td></tr></table>"
                f"<p>TE <font>FIC</font> {b} [</p>")
        items = self.m.parse_html(page)
        self.assertEqual(items[0], ("prose", ["XX 1"]))
        self.assertEqual(items[1], ("row", ["a.1", f"KU-RO{s}{b}", f"RA2-U {b} TE", f"I-DA-{b}[",
                                            f"]PA-RI-DE{s}[[{b}]]"]))
        self.assertEqual(items[2], ("prose", [f"TE{s}FIC{s}{b} ["]))
        self.assertEqual(self.m.row_label("a.1"), ("a", "1"))
        self.assertEqual(self.m.row_label("r04."), ("r", "04"))
        self.assertEqual(self.m.row_label(".2-3"), ("", "2-3"))
        self.assertIsNone(self.m.row_label("statement"))

    def test_page_names(self):
        self.assertEqual(self.m.page_name("PH(_3f_)31"), "PH(?)31")
        self.assertEqual(self.m.page_name("APZa_3c_3_3e_"), "APZa<3>")
        self.assertEqual(self.m.page_name("HT62[+]73"), "HT62+73")
        names = ["HT62+73", "HT154b", "ARKH4a", "ARKH4b", "GO2r", "GO2v", "THEtab.5", "HT116a", "HT116b"]
        self.assertEqual(self.m.records_of("HT62", "", names), ["HT62+73"])
        self.assertEqual(self.m.records_of("HT154B", "", names), ["HT154b"])
        self.assertEqual(self.m.records_of("ARKH4", "b", names), ["ARKH4b", "ARKH4a"])
        self.assertEqual(self.m.records_of("GO2", "r", names), ["GO2r", "GO2v"])
        self.assertEqual(self.m.records_of("THEtablet5", "", names), ["THEtab.5"])
        self.assertEqual(self.m.records_of("16", "a", names), ["HT116a", "HT116b"])
        self.assertEqual(self.m.records_of("HTWe1021", "", names + ["HTWa1021"]), ["HTWa1021"])
        self.assertEqual(self.m.records_of("TypesofSupports", "", names), [])
        self.assertEqual(self.m.records_of("THEZb11", "", names + ["THEZb13"]), [])

    def test_classes(self):
        """A unit's class by its form. A bullet with only a sentence's punctuation or Younger's angle brackets
        around it is a lone bullet, a divider by its form."""
        b, s, c = self.b, self.s, self.m.classify
        for unit, cls in ((f"{b}-SE[", "HYPHENATED"), (f"I-{b}-{b}[", "HYPHENATED"), (f"JA-JA[-{b}-]{b}-{b}[", "HYPHENATED"),
                          (f"MA-RI-[{b}]-I", "BRACKETED"), (f"A-I-[{b}{b}]", "BRACKETED"), (f"A-[{b}]-{b}-JU", "BRACKETED"),
                          (f"[{b}]", "BRACKETED_ALONE"), (f"][{b}{b}]", "BRACKETED_ALONE"), (f"[{b}][", "BRACKETED_ALONE"),
                          (f"VIR+[{b}][", "PLUS"), (f"GRA[+{b}]", "PLUS"), (f"{b}]+NE", "PLUS"), (f"OLE+{b}", "PLUS"),
                          (f"*308[[{b}]]", "ERASED"), (f"[[{b}]]", "ERASED"),
                          (f"SA-RA2{b}", "AGAINST_WORD"), (f"{b}SI{b}", "AGAINST_WORD"), (f"]TA{b}", "AGAINST_WORD"),
                          (b, "LONE"), (f"]{b}[", "LONE"), (f"{b}[", "LONE"),
                          (f"<{b}>", "LONE"), (f"{b}).", "LONE"), (f"{b}.", "LONE"), (f"[{b}].", "BRACKETED_ALONE"),
                          (f"={b}=", "OTHER")):
            self.assertEqual(c(unit), cls, unit)
        self.assertEqual(c(f"QI{s}f-TU-[{b}]"), "BRACKETED")            # a soft boundary inside a group is markup

    def test_a_sign_name_is_not_a_lost_sign(self):
        """The site names A 100/102 'VIR+[?]' and AB 180 'HIDE+[?]' wherever they stand. A '[?]' joined by a plus is
        part of a name and is left out, so a bullet that Younger sets on such a sign is not written by the name. A
        slash and a comma end a group."""
        b, m = self.b, self.m
        self.assertEqual(m.signs("VIR+[?]"), ["VIR"])
        self.assertEqual(m.signs("HIDE+[?]"), ["HIDE"])
        self.assertEqual(m.signs("QA2+[?]+PU"), ["QA2", "PU"])
        self.assertEqual(m.signs("SI-VIR+[?]-[?]"), ["SI", "VIR", "[?]"])
        self.assertEqual(m.signs("A-[?]"), ["A", "[?]"])                       # a hyphenated [?] is a lost sign
        self.assertEqual(m.signs("E+[ ]"), ["E", "[ ]"])                       # the layer's lost element
        self.assertEqual(m.signs(f"VINum+[{b}]/FIC", alias=True), ["VIN", "[?]", "[ ]", "NI"])
        self.assertEqual(m.groups_of(f"VINum+[{b}]/FIC"), [["VIN", "[?]"]])
        self.assertEqual(m.groups_of(f"A-DU-[{b}]-KA,A-DU-[{b}]-QE,"),
                         [["A", "DU", "[?]", "KA"], ["A", "DU", "[?]", "QE"]])
        layer = {"X1": {"transliteratedWords": ["VIR+[?]", "\n", "SI-VIR+[?]-[?]"]},
                 "X2": {"transliteratedWords": ["HIDE+[?]", "941"]},
                 "X3": {"transliteratedWords": ["E+[ ]"]}}
        self.assertEqual(m.match(f"VIR+[{b}][", ["X1"], layer), ("LACKS", "X1", "VIR+[?]"))
        self.assertEqual(m.match(f"VIR-{b}", ["X1"], layer)[0], "LACKS")       # a made-up bullet on a plain VIR
        self.assertEqual(m.match(f"SI-VIR-[{b}][", ["X1"], layer), ("WRITTEN", "X1", "SI-VIR+[?]-[?]"))
        self.assertEqual(m.match(f"]*180+[{b}]", ["X2"], layer), ("LACKS", "X2", "HIDE+[?]"))
        self.assertEqual(m.match(f"E+[{b}]", ["X3"], layer)[0], "OTHER")       # '+[ ]' needs a reason, not a match

    def test_bare_bullets_in_a_row(self):
        """Two or more bare bullets with only spaces or soft boundaries between them are no dividers: one group of
        unread signs. A bullet with a break mark, a bracketed bullet or a group between two bullets ends a run."""
        b, s, m = self.b, self.s, self.m
        self.assertEqual(m.bare_runs([".1:", b, b, b, f"VIN+TE{s}120"]), {(1, 0): 3, (2, 0): 0, (3, 0): 0})
        self.assertEqual(m.bare_runs(["KU-RO", f"{b}{s}{b}", "TE"]), {(1, 0): 2, (1, 1): 0})
        self.assertEqual(m.bare_runs(["KU-RO", b, "TE", b, "NI"]), {})
        self.assertEqual(m.bare_runs([f"]{b}", b, f"[{b}]", b]), {})
        self.assertEqual(m.bare_runs([b, b, "A", b, b, b]), {(0, 0): 2, (1, 0): 0, (3, 0): 3, (4, 0): 0, (5, 0): 0})
        self.assertEqual(m.unit_class(f"{b} {b} {b}"), "IN_A_ROW")
        self.assertEqual(m.unit_class(b), "LONE")
        self.assertEqual(m.unit_class(f"I-{b}-{b}["), "HYPHENATED")
        self.assertEqual(m.unit_to_match(f"{b} {b} {b}"), f"{b}-{b}-{b}")
        self.assertEqual(m.unit_to_match(f"A-{b}["), f"A-{b}[")
        self.assertEqual(m.groups_of(m.unit_to_match(f"{b} {b}")), [["[?]", "[?]"]])
        # the census takes the run as one row, of the census's class, and counts no divider for it
        layer = {"X1": {"transliteratedWords": ["[?]-[?]-[?]", "VIN+TE", "120"]}}
        got = m.census({"X1": [("prose", [f".1: {b} {b} {b} VIN+TE{s}120"])], "X2": [("prose", [f"A {b} B"])]},
                       layer, [])
        self.assertEqual(got["counts"], {"DIVIDER": 1, "IN_A_ROW": 3})
        self.assertEqual([(r["page"], r["class"], r["bullets"], r["unit"], r["outcome"]) for r in got["rows"]],
                         [("X1", "IN_A_ROW", 3, f"{b} {b} {b}", "WRITTEN")])
        self.assertEqual(got["dividers"], [])

    def test_a_bullet_that_is_all_its_cell_holds(self):
        """Such a bullet has no group in its cell: the groups beside it are those of the row's other cells. With
        none, the answer is 'EDGE' if the record has a divider at a line's edge, and nothing in Younger's commentary."""
        b, m = self.b, self.m
        d = m.DIVIDER
        layer = {"X1": {"transliteratedWords": ["KI-RO", d, "\n", "A", "15"]},
                 "X2": {"transliteratedWords": ["JE-DI", "1", "\n", d, "\n", "U-SI"]},
                 "X3": {"transliteratedWords": ["VIN", "3", "\n", "E"]}, "X4": {"transliteratedWords": []}}
        pages = {"X1": [("row", [".5", "KI-RO", b, "", ""])], "X2": [("row", [".2", "", b, "", ""])],
                 "X3": [("row", ["b.6", "", b, "", "E"])], "X4": [("prose", [f"a: {b}"])]}
        got = m.census(pages, layer, [])
        self.assertEqual(got["counts"], {"ALONE_IN_CELL": 4})
        self.assertEqual(got["rows"], [])
        self.assertEqual([(x["page"], x["class"], x["before"], x["after"], x["divider_in_layer"]) for x in got["dividers"]],
                         [("X1", "ALONE_IN_CELL", "KI-RO", "", True), ("X2", "ALONE_IN_CELL", "", "", "EDGE"),
                          ("X3", "ALONE_IN_CELL", "", "E", False), ("X4", "ALONE_IN_CELL", "", "", None)])
        # a bullet with a group in its own cell is not of this class
        self.assertEqual(m.census({"X1": [("row", [".5", f"KI-RO {b}", "", ""])]}, layer, [])["counts"], {"DIVIDER": 1})

    def test_the_report_quotes_only_the_text_around_a_bullet(self):
        """Younger's commentary is not committed, and the report quotes it only as far as a bullet needs: a short
        cell whole, a long one cut to its token with 60 characters on each side."""
        b, m = self.b, self.m
        short = ["KU-RO", b, "KI-RO"]
        self.assertEqual(m.context(short, 1), f"KU-RO {b} KI-RO")
        long = ["x" * 9] * 20 + [f"A-{b}["] + ["y" * 9] * 20
        got = m.context(long, 20)
        self.assertEqual(len(got), 2 + 60 + len(f"A-{b}[") + 60)
        self.assertTrue(got.startswith("…") and got.endswith("…"))
        self.assertIn(f" A-{b}[ ", got)
        self.assertEqual(m.context(long, 0)[:9], "x" * 9)                       # no cut at the cell's start
        rows = m.census({"X1": [("prose", [" ".join(long)])]}, {"X1": {"transliteratedWords": ["A-[?]"]}}, [])["rows"]
        self.assertEqual([(r["unit"], r["outcome"], r["cell"]) for r in rows], [(f"A-{b}[", "WRITTEN", got)])

    def test_part_2_tokens(self):
        """Part 2's tokens: a spaced bracket of bullets is one token with its group, bare bullets in a row inside one
        cell are one token, and bullets in two table cells are not a row."""
        b, m = self.b, self.m
        self.assertEqual(m.sign_bullets(f"I-NA-JA-RE-TA [ {b} {b} {b} ]-QA {b} A-{b}["), [f"[{b}{b}{b}]-QA", f"A-{b}["])
        self.assertEqual(m.sign_bullets(f".1: {b} {b} {b} VIN+TE 120"), [f"{b} {b} {b}"])
        self.assertEqual(m.sign_bullets(f"]KU-MA-RO {b} | {b} TE FIC | 20"), [])
        self.assertEqual(m.sign_bullets(f"KU-RO {b} KI-RO [{b}] GRA[+ {b} ]"), [f"[{b}]", f"GRA[+{b}]"])
        self.assertEqual(m.sign_bullets(f"KU-RO{b} {b} PA3{b} ]{b} <{b}>"), [f"KU-RO{b}", f"PA3{b}", f"]{b}", f"<{b}>"])
        # the tokens of the census's class: every token with a bullet but the dividers by their form
        self.assertEqual(m.class_tokens(f"KU-RO {b} SA-RA2{b} ]{b}[ <{b}> A-{b}[ [ {b} {b} ] | {b} {b} VIN *308[[{b}]]"),
                         [f"A-{b}[", f"[{b}{b}]", f"{b} {b}", f"*308[[{b}]]"])
        self.assertEqual(m.class_tokens(f"KU-RO{b} {b} PA3{b} ]{b} {b}."), [])

    def test_part_2_reads_pasted_utf8_and_counts_bullets_on_the_bytes(self):
        """Younger's pages are Windows-1252; the later ones hold text pasted in UTF-8. Both are read, a stray high
        byte stays Windows-1252, and the bullets are counted on the bytes in every spelling the pages use."""
        m, b = self.m, self.b
        raw = (b"A \xe2\x80\xa2 B caf\xe9 C \x95 D &#149; E &#149 F &#8226; G \xe2\x80\x94 H \xe9\xe2\x80\xa2 "
               b"&#1490; \x9d")
        text = m.decode_page(raw)
        self.assertTrue(text.startswith(f"A {b} B café C {b} D &#149; E &#149 F &#8226; G "), text)
        self.assertIn("— H é" + b, text)
        self.assertEqual(m.bullet_bytes(raw), 6)
        import html
        self.assertEqual(html.unescape(text).count(b), 6)
        self.assertEqual(m.decode_page(b"plain"), "plain")

    def test_part_2_entries(self):
        """Younger's page as entries: inline tags join (the true spacing stays), a table cell ends with a bar, the
        erasure images are double brackets, and '<bullet>' and '<29>', which are no tags, stay text. An entry begins
        at a bold name after <DT>, also with a bracket or <menu> before the name, or at a bold name of a text after
        <P> or <BR>; a bold numeral, a bold 'see 12' or a bold cross-reference inside a line begins none."""
        m = self.m
        page = ("<DL><DT><B>XX 1</B>, a tablet\n<DD><TABLE><TR><TD>a.1<TD>KU-<U>RO</U> &#149;<TD>&#149; TE</TR>"
                "</TABLE>\nI-<U>DA</U>-&#149;[ and A <&#149;> B<BR>]PA-RI-DE<img \nsrc=\"../pix/openerase.jpg\">&#149;"
                "<img src=../pix/closeerase.jpg> NU-RO <U>&#149;</U>-&#149; <P><B>120</B> units, see <B>XX 30+77</B>\n"
                "<p><b>see 12</b> and SA-<em>RA</em>-<a href=x>&#149;</a>\n"
                "<DT><font color=red><B>XX &lt;2&gt;</B></font> q.v.<DT><B>XX <3></B> [&#149;]<DT><B>XX 1</B> again"
                "<P><BR><B>XX W 231C</B>, a plaque <P><DD>]&#149;[ <P> <B>YY Zg\n1</B> (a seal) <DD>A"
                "<DT>[<B>XX Wc 3023</B>] gone<DT><menu><B>ZZ Zb 2?</B></menu> unpublished <P><BR> <B>PE 6</B>, a rod")
        b = self.b
        got = m.entries_of(page)
        self.assertEqual(list(got), ["XX 1", "XX <2>", "XX <3>", "XX 1 (2)", "XX W 231C", "YY Zg 1", "XX Wc 3023",
                                     "ZZ Zb 2?", "PE 6"])
        self.assertEqual(got["XX 1"], f", a tablet | a.1 | KU-RO {b} | {b} TE I-DA-{b}[ and A <{b}> B ]PA-RI-DE[[{b}]] "
                                      f"NU-RO {b}-{b} 120 units, see XX 30+77 see 12 and SA-RA-{b}")
        self.assertEqual(got["XX 1 (2)"], "again")
        self.assertEqual(got["XX <3>"], f"[{b}]")
        self.assertEqual(got["XX W 231C"], f", a plaque ]{b}[")
        self.assertEqual(got["XX Wc 3023"], "] gone")
        self.assertEqual(m.sign_bullets(got["XX 1"]),
                         [f"I-DA-{b}[", f"<{b}>", f"]PA-RI-DE[[{b}]]", f"{b}-{b}", f"SA-RA-{b}"])
        self.assertEqual(m.class_tokens(got["XX 1"]), [f"I-DA-{b}[", f"]PA-RI-DE[[{b}]]", f"{b}-{b}", f"SA-RA-{b}"])
        # the round's guard compares the bullets of the bytes with those of the entries: a bullet that stands before
        # the first heading is in the bytes and in no entry
        raw = b"<P>&#149; stray<DT><B>XX 9</B> A &#149; B"
        self.assertEqual(m.bullet_bytes(raw), 2)
        self.assertEqual(sum(v.count(b) for v in m.entries_of(m.decode_page(raw)).values()), 1)
        self.assertEqual(m._entry_page("HT 62 [+] 73,"), "HT62+73")
        self.assertEqual(m.entry_key("HT 128+134"), "HT128")
        self.assertEqual(m.entry_key("Notes to HT Zd 155-157:"), m.entry_key("Notes to HT Zd 155-157"))

    def test_units_and_groups(self):
        b, s, m = self.b, self.s, self.m
        self.assertEqual(m.prepare(f"][{b} {b}]-JA {b} [{b} {b} {b}]-JA"), f"][{b}{b}]-JA {b} [{b}{b}{b}]-JA")
        self.assertEqual(m.prepare(f"GRA[+ {b} ]"), f"GRA[+{b}]")
        self.assertEqual(m.units_of(f"]{s}{b}{s}A-{b}["), ["]", b, f"A-{b}["])       # a divider, then A and a sign
        self.assertEqual(m.units_of(f"QI{s}f-TU-[{b}]"), [f"QI{s}f-TU-[{b}]"])
        self.assertEqual(m.units_of(f"VINa{s}[{b}]"), ["VINa", f"[{b}]"])
        self.assertEqual(m.units_of(f"]PA-RI-DE{s}[[{b}]]"), ["]PA-RI-DE", f"[[{b}]]"])
        self.assertEqual(m.signs(f"JA-JA[-{b}-]{b}-{b}["), ["JA", "JA", "[?]", "[?]", "[?]"])
        self.assertEqual(m.signs(f"QI{s}f-TU-[{b}]", alias=True), ["*21F", "TU", "[?]"])
        self.assertEqual(m.signs("]KU-PA₃-NU["), ["KU", "PA3", "NU"])
        self.assertEqual(m.strip_dividers(f"SA-RA2{b}"), "SA-RA2")
        self.assertEqual(m.strip_dividers(f"DA-WA-[{b}]-DU-WA-TO{b}"), f"DA-WA-[{b}]-DU-WA-TO")
        self.assertEqual(m.strip_dividers(f"I-{b}-{b}["), f"I-{b}-{b}[")              # hyphenated bullets stay
        # an empty bracket is a break: it ends a group
        self.assertEqual(m.groups_of(f"]-KE-JU-MI[][{b}]["), [["[?]"]])
        self.assertEqual(m.groups_of(f"]-NA-[{b}]-DA-DA-[{b}{b}{b}][]"), [["NA", "[?]", "DA", "DA", "[?]", "[?]", "[?]"]])

    def test_match_and_dividers_on_a_small_layer(self):
        b, m = self.b, self.m
        div = m.DIVIDER
        layer = {"X1": {"transliteratedWords": ["A-[?]", "\n", "NU-RO", "[?]-[?]-[?]", "\n", "PU[", div, "KI-RO", div,
                                                "\n", "VIR+[?]", div, "\n", div, "TE"]}}
        self.assertEqual(m.match(f"A-{b}[", ["X1"], layer), ("WRITTEN", "X1", "A-[?]"))
        self.assertEqual(m.match(f"NU-RO{b}-{b}-{b}", ["X1"], layer)[0], "WRITTEN_SPLIT")
        self.assertEqual(m.match(f"PU-{b}[", ["X1"], layer), ("LACKS", "X1", "PU["))
        self.assertEqual(m.match(f"KU-{b}", ["X1"], layer), ("OTHER", "X1", ""))
        self.assertEqual(m.match(f"KU-{b}", [], layer), ("NO_RECORD", "", ""))
        self.assertIs(m.divider_beside("KI-RO", "", ["X1"], layer), True)
        self.assertIs(m.divider_beside("", "TE", ["X1"], layer), True)
        self.assertIs(m.divider_beside("VIR", "", ["X1"], layer), True)        # the site's VIR+[?], then a divider
        self.assertIs(m.divider_beside("NU-RO", "", ["X1"], layer), False)
        # no group beside the bullet: the answer is not tied to the place, and commentary gets none
        self.assertEqual(m.divider_beside("vest.", "", ["X1"], layer), "EDGE")
        self.assertIsNone(m.divider_beside("vest.", "", ["X1"], layer, transcription=False))
        self.assertIsNone(m.divider_beside("", "", ["X1"], {"X1": {"transliteratedWords": ["A", div, "B"]}}))
        self.assertTrue(m.is_transcription("row", "the citation of OVISm is unique"))
        self.assertTrue(m.is_transcription("prose", f"]vest. {b} NA-TU-*301-NE["))
        self.assertTrue(m.is_transcription("prose", f"]{b}"))
        self.assertFalse(m.is_transcription("prose", f": 1. invocation, placename]{b} KU-PA3-NA-TU-NA-TE["))

    def test_a_check_looks_at_the_place_it_names(self):
        """A variant check takes the variant at its locus: a quote in another variant's text does not pass. Every
        kind of check fails on a layer that lacks the thing."""
        m, b = self.m, self.b
        q = f"PU-{b}["
        layer = {"MI2": {"transliteratedWords": ["PU[", "A", m.DIVIDER], "r710": {
            "corrections": ["H"], "flags": ["x: quoted"],
            "open_variants": [{"locus": "line .4 (token 12)", "alternative": f"on MI 2 his bare bullet at .1, {q}, ..."}]}}}
        self.assertFalse(m.check_holds(("variant", "MI2", "line .1", q), layer, []))
        layer["MI2"]["r710"]["open_variants"].append({"locus": "line .1 (token 0)", "alternative": f"Younger '.1 {q}'"})
        self.assertTrue(m.check_holds(("variant", "MI2", "line .1", q), layer, []))
        self.assertTrue(m.check_holds(("token", "MI2", "PU["), layer, []))
        self.assertTrue(m.check_holds(("tokens", "MI2", ["A", m.DIVIDER]), layer, []))
        self.assertFalse(m.check_holds(("tokens", "MI2", ["PU[", m.DIVIDER]), layer, []))
        self.assertTrue(m.check_holds(("correction", "MI2", "H"), layer, []))
        self.assertFalse(m.check_holds(("correction", "MI2", "G4"), layer, []))
        self.assertTrue(m.check_holds(("flag", "MI2", "quoted"), layer, []))
        self.assertTrue(m.check_holds(("r734_lead", "MI2"), layer, ["MI2"]))
        self.assertTrue(m.check_holds(None, {}, []))
        for chk in (("variant", "MI2", "line .1", q), ("token", "MI2", "PU["), ("tokens", "MI2", ["A"]),
                    ("correction", "MI2", "H"), ("flag", "MI2", "quoted"), ("r734_lead", "MI2")):
            self.assertFalse(m.check_holds(chk, {}, []), chk)
        with self.assertRaises(AssertionError):
            m.check_holds(("nonsense", "MI2"), layer, [])
        with self.assertRaises(AssertionError):                       # an empty locus would match any variant
            m.check_holds(("variant", "MI2", "", q), layer, [])


class Report(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = _load("r736_census_report_test", "analysis/r736_younger_bullets_census.py")
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.layers = cls.m.layers()                  # R734's layer and R735's, as R710 rebuilds them
        cls.layer = cls.layers["current"]
        cls.cur = cls.data["current"]

    def test_the_layer_is_the_one_the_census_describes(self):
        """The census is of the layer as R735 left it, which R710 rebuilds byte for byte with with_r737=False (R737
        changed the current corpus); its control runs on R734's layer (with_r735=False)."""
        self.assertEqual(self.data["inputs"]["layer_sha256"], self.m.LAYER_SHA256)
        for name, want in (("current", self.m.LAYER_SHA256), ("pre_r735", self.m.PRE_R735_SHA256)):
            text = json.dumps(self.layers[name], ensure_ascii=False, indent=0) + "\n"
            self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), want, name)
        self.assertEqual(sorted(self.data["inputs"]), ["commentary", "layer_sha256", "pre_r735_layer_sha256",
                                                       "younger_index", "younger_pages"])
        self.assertEqual(self.data["inputs"]["pre_r735_layer_sha256"], self.m.PRE_R735_SHA256)
        self.assertEqual(self.data["inputs"]["commentary"],
                         {"files": self.m.COMMENTARY_FILES, "sha256": self.m.COMMENTARY_SHA256,
                          "upstream_commit": self.m.UPSTREAM_COMMIT})
        self.assertEqual({f: v["sha256"] for f, v in self.data["inputs"]["younger_pages"].items()},
                         {f: d for f, (_, d) in self.m.YOUNGER_PAGES.items()})
        self.assertEqual(self.data["inputs"]["younger_index"], dict(sorted(self.m.YOUNGER_INDEX.items())))
        self.assertTrue(self.data["post_hoc"])

    def test_counts(self):
        cur = self.cur
        self.assertEqual(self.data["pages"]["files"], 1694)
        self.assertEqual((self.data["pages"]["files_with_a_bullet"], self.data["pages"]["distinct_with_a_bullet"]),
                         (244, 235))
        self.assertEqual(sum(len(v) for v in self.data["pages"]["aliases"].values()), 244 - 235)
        self.assertEqual(cur["bullets"], 626)
        # every bullet character of the copy is classed: 672 in the files, 46 in the nine pages that repeat another
        self.assertEqual(self.data["pages"]["bullet_characters"],
                         {"in_the_files": 672, "in_pages_that_repeat_another": 46, "classed": 626})
        self.assertEqual(cur["bullets_by_class"],
                         {"AGAINST_WORD": 66, "ALONE_IN_CELL": 5, "AT_BREAK": 22, "BRACKETED": 89, "BRACKETED_ALONE": 30,
                          "DIVIDER": 356, "ERASED": 2, "HYPHENATED": 29, "IN_A_ROW": 3, "PLUS": 24})
        self.assertEqual(sum(cur["bullets_by_class"].values()), cur["bullets"])
        rows = cur["rows"]
        self.assertEqual((cur["groups_in_class"], cur["bullets_in_class"], cur["pages_in_class"]), (135, 177, 92))
        self.assertEqual((len(rows), sum(r["bullets"] for r in rows), len({r["page"] for r in rows})), (135, 177, 92))
        self.assertEqual(cur["bullets_in_class"], sum(cur["bullets_by_class"][c] for c in
                                                      ("BRACKETED", "BRACKETED_ALONE", "ERASED", "HYPHENATED",
                                                       "IN_A_ROW", "PLUS")))
        self.assertEqual(cur["by_outcome"], {"CANDIDATE": 5, "COMMENTARY": 12, "LEAD_NOTED": 3, "LINA_NOTATION": 17,
                                             "LINA_RULE": 3, "NOT_A_RECORD": 3, "VARIANT": 9, "WRITTEN": 81,
                                             "WRITTEN_SPLIT": 2})
        self.assertEqual(sum(cur["by_outcome"].values()), 135)
        self.assertEqual(cur["groups_by_kind"], {"prose": 56, "row": 79})
        self.assertEqual(cur["groups_by_kind"], {k: sum(r["kind"] == k for r in rows) for k in ("prose", "row")})

    def test_pages_and_records(self):
        """The census is of pages. 100 records are named by no page (names are matched as they stand), 169 pages
        name no record, and the three of those that hold a bullet are in the census's rows."""
        pg = self.data["pages"]
        self.assertEqual(len(pg["records_with_no_page"]), 100)
        self.assertNotIn("HTWa1021", pg["records_with_no_page"])          # Younger's HT We 1021
        self.assertEqual(set(pg["records_with_no_page"]) - set(self.layer), set())
        self.assertEqual(pg["pages_that_name_no_record"],
                         {"pages": 169, "with_a_bullet": ["Problem:SUS+SI[(b.4)andSUS+SI+RE(a.3)", "THEZb11",
                                                          "TypesofSupports"]})
        in_rows = {r["page"] for r in self.cur["rows"]}
        self.assertLessEqual(set(pg["pages_that_name_no_record"]["with_a_bullet"]), in_rows)
        the = [r for r in self.cur["rows"] if r["page"] == "THEZb11"]
        b = self.m.BULLET
        self.assertEqual([(r["class"], r["bullets"], r["unit"], r["outcome"], r["records"]) for r in the],
                         [("IN_A_ROW", 3, f"{b} {b} {b}", "LEAD_NOTED", [])])
        self.assertTrue(any(f"{b} {b} {b} VIN+TE 120" in f for f in self.layer["THEZb13"]["r710"]["flags"]))
        self.assertEqual([r["page"] for r in self.cur["rows"] if r["class"] == "IN_A_ROW"], ["THEZb11"])

    def test_every_row_follows_from_its_unit_and_the_layer(self):
        """No local input: the outcome of each of the 135 rows is derived again from the row's unit, its records and
        the committed layer, and every reason's check still holds on that layer."""
        leads = self.m.r734_lead_records()
        for r in self.cur["rows"]:
            status, rec, tok = self.m.match(self.m.unit_to_match(r["unit"]), r["records"], self.layer)
            if r["outcome"] in ("WRITTEN", "WRITTEN_SPLIT"):
                self.assertEqual((status, rec, tok), (r["outcome"], r["record"], r["layer_token"]), r["unit"])
                self.assertEqual(r["why"], "")
                # the token that writes the group holds a lost sign of its own, not only a sign's name
                self.assertIn("[?]", self.m.signs(tok.replace(" | ", "-").replace(" ", "-")), r["unit"])
            else:
                self.assertNotIn(status, ("WRITTEN", "WRITTEN_SPLIT"), r["unit"])
                self.assertEqual((r["match"], r["layer_token"]), (status, ""), r["unit"])
                got = self.m.explain(r, self.layer, leads)
                if r["outcome"] == "CANDIDATE":
                    self.assertIsNone(got, r["unit"])
                else:
                    self.assertEqual(got[:2], (r["outcome"], r["why"]), r["unit"])
            self.assertEqual(self.m.unit_class(r["unit"]), r["class"], r["unit"])
            self.assertEqual(r["unit"].count(self.m.BULLET), r["bullets"])
            self.assertEqual(" | ".join("-".join(g) for g in self.m.groups_of(self.m.unit_to_match(r["unit"]))),
                             r["signs"])

    def test_no_written_row_hides_a_second_place(self):
        """The match is by signs, not by line. A page prints three written groups more often than its record holds a
        token for them; each is one place printed twice. A second place with the same signs would be listed."""
        m, b = self.m, self.m.BULLET
        self.assertEqual(m.multiplicities(self.cur["rows"], self.layer),
                         [{k: t[k] for k in ("page", "group", "printed", "tokens")} for t in self.cur["printed_twice"]])
        self.assertEqual({(t["page"], t["group"]): t["note"] for t in self.cur["printed_twice"]}, m.PRINTED_TWICE)
        self.assertEqual([(t["printed"], t["tokens"]) for t in self.cur["printed_twice"]], [(2, 1)] * 3)
        rows = [{"page": "X1", "records": ["X1"], "unit": f"A-{b}[", "outcome": "WRITTEN"},
                {"page": "X1", "records": ["X1"], "unit": f"]A-{b}", "outcome": "WRITTEN"},
                {"page": "X1", "records": ["X1"], "unit": f"KU-{b}", "outcome": "WRITTEN"},
                {"page": "X1", "records": ["X1"], "unit": f"KU-{b}", "outcome": "VARIANT"}]
        layer = {"X1": {"transliteratedWords": ["A-[?]", "\n", "KU-[?]"]}}
        self.assertEqual(m.multiplicities(rows, layer), [{"page": "X1", "group": "A-[?]", "printed": 2, "tokens": 1}])

    def test_every_reason_is_used_and_checked(self):
        """Each entry of EXPLAINED explains at least one row of the report. A reason that states something about the
        layer has a check, which holds on the layer and fails on an empty one; the other two codes have none."""
        rows = [r for r in self.cur["rows"] if r["outcome"] not in ("WRITTEN", "WRITTEN_SPLIT", "CANDIDATE")]
        self.assertEqual(len(rows), 12 + 3 + 17 + 3 + 3 + 9)
        leads = self.m.r734_lead_records()
        with_check = 0
        for e in self.m.EXPLAINED:
            used = [r for r in rows if r["page"] == e["page"] and r["why"] == e["why"]
                    and (not e.get("unit") or e["unit"] in r["unit"]) and (not e.get("kind") or e["kind"] == r["kind"])]
            self.assertTrue(used, e["page"])
            if e["code"] in ("VARIANT", "LINA_NOTATION", "LINA_RULE", "LEAD_NOTED"):
                self.assertIsNotNone(e.get("check"), e["page"])
                self.assertTrue(self.m.check_holds(e["check"], self.layer, leads), e["page"])
                self.assertFalse(self.m.check_holds(e["check"], {}, []), e["page"])
                with_check += len(used)
            else:
                self.assertIn(e["code"], ("COMMENTARY", "NOT_A_RECORD"))
                self.assertIsNone(e.get("check"), e["page"])
        # 32 of the 47 rows with a reason carry a statement about the layer, and each of those has a check
        self.assertEqual(with_check, 17 + 3 + 3 + 9)
        self.assertEqual({e["check"][0] for e in self.m.EXPLAINED if e.get("check")},
                         {"variant", "token", "tokens", "correction", "r734_lead", "flag"})
        self.assertIn("HT128a", leads)
        # a check that fails leaves the row a candidate
        row = next(r for r in rows if r["page"] == "MI2")
        self.assertIsNone(self.m.explain(row, {"MI2": {"transliteratedWords": ["PU["]}}, leads))
        the = next(r for r in rows if r["page"] == "THEZb11")
        self.assertIsNone(self.m.explain(the, {"THEZb13": {"r710": {"flags": ["concordance_uncertain: another"]}}},
                                         leads))
        # the three bracketed bullets that are lost dividers have one outcome, and the layer has the divider token
        lost = [r for r in rows if r["why"].startswith(self.m._LOST_DIVIDER)]
        self.assertEqual([(r["page"], r["outcome"]) for r in lost],
                         [("HT140", "LINA_NOTATION"), ("HT27", "LINA_NOTATION"), ("IOZa2", "LINA_NOTATION")])

    def test_the_control(self):
        """R735 dealt with nine places: it wrote eight (R735-04, -06, -13) and recorded MI 2 .1 as an open variant.
        On R734's layer the census finds exactly those nine as candidates that are no candidates now; on the current
        layer the eight are written and MI 2 .1 is a VARIANT."""
        ctl = self.data["control"]
        eight = ["ARKH4a", "GO2r", "IOZa11", "IOZa2", "SYZa1", "SYZa12", "SYZa8", "ZA6a"]
        self.assertTrue(ctl["holds"])
        self.assertEqual((ctl["expected_written"], ctl["expected_recorded"]), (eight, ["MI2"]))
        self.assertEqual((sorted(self.m.CONTROL), sorted(self.m.CONTROL_RECORDED)), (eight, ["MI2"]))
        self.assertEqual(ctl["candidates_on_r734_layer_only"], sorted(eight + ["MI2"]))
        self.assertEqual(ctl["written_on_the_current_layer"], eight)
        self.assertEqual(ctl["recorded_as_a_variant_on_the_current_layer"], ["MI2"])
        stay = ["CRZg3", "KH8", "MA6a", "MA6c"]
        self.assertEqual(ctl["candidates_on_the_current_layer"], stay)
        self.assertEqual(ctl["candidates_on_r734_layer"], sorted(eight + ["MI2"] + stay))
        pre = self.data["pre_r735"]
        self.assertEqual((pre["by_outcome"]["CANDIDATE"], pre["by_outcome"]["WRITTEN"], pre["by_outcome"]["WRITTEN_SPLIT"],
                          pre["by_outcome"]["VARIANT"]), (14, 72, 3, 8))
        # 75 written groups on R734's layer; the current 83 are those, the eight, and no other
        self.assertEqual(72 + 3 + 8, self.cur["by_outcome"]["WRITTEN"] + self.cur["by_outcome"]["WRITTEN_SPLIT"])
        self.assertEqual(pre["by_class_and_outcome"]["HYPHENATED / CANDIDATE"], 9)
        for rec, token in self.m.CONTROL.items():                    # the tokens R735 wrote are in the layer
            self.assertTrue(any(self.m.signs(t) == self.m.signs(token) for t in self.layer[rec]["transliteratedWords"]),
                            rec)
        mi2 = [v for v in self.layer["MI2"]["r710"]["open_variants"] if "line .1" in v["locus"]]
        self.assertEqual(len(mi2), 1)
        self.assertTrue(mi2[0]["source"].startswith("R735"))

    def test_the_candidates(self):
        """Five groups on three pages, each a lost element of a complex sign that Younger prints as '+[bullet]'. At
        KH 8 and MA 6 the layer's token is the site's name of the sign, which also stands for the plain sign in
        other records: it does not tell the lost element apart, and nothing records it."""
        cur, b = self.cur, self.m.BULLET
        self.assertEqual(dict((p, sum(c["page"] == p for c in cur["candidates"])) for p in ("CRZg3", "KH8", "MA6")),
                         self.m.CANDIDATES_EXPECTED)
        self.assertEqual([(c["page"], c["label"], c["class"], c["unit"]) for c in cur["candidates"]],
                         [("CRZg3", "", "PLUS", f"VINum+[{b}]/FIC"), ("KH8", ".3", "PLUS", f"VIR+[{b}]["),
                          ("MA6", "a.1", "PLUS", f"]*180+[{b}]"), ("MA6", "c.1", "PLUS", f"*180+[{b}]"),
                          ("MA6", "c.2", "PLUS", f"]*180+[{b}]")])
        for c in cur["candidates"]:
            self.assertEqual(c["layer_tokens"], {n: self.layer[n]["transliteratedWords"] for n in c["records"]})
        rows = {(r["page"], r["label"]): r for r in cur["rows"] if r["outcome"] == "CANDIDATE"}
        self.assertEqual({k: r["match"] for k, r in rows.items()},
                         {("CRZg3", ""): "LACKS", ("KH8", ".3"): "LACKS", ("MA6", "a.1"): "LACKS",
                          ("MA6", "c.1"): "LACKS", ("MA6", "c.2"): "LACKS"})
        self.assertEqual(self.layer["CRZg3"]["transliteratedWords"], ["VIN", "≈", "NI", "≈", "VIN+RA"])
        # the same token where Younger and GORILA have the plain sign (HT 68 .1; MA 6b and 6d)
        self.assertIn("VIR+[?]", self.layer["KH8"]["transliteratedWords"])
        self.assertIn("VIR+[?]", self.layer["HT68"]["transliteratedWords"])
        for rec in ("MA6a", "MA6b", "MA6c", "MA6d"):
            self.assertIn("HIDE+[?]", self.layer[rec]["transliteratedWords"], rec)
        for rec in ("CRZg3", "KH8", "MA6a", "MA6c"):                 # no variant, flag or note of the layer holds it
            self.assertFalse(self.layer[rec].get("r710", {}).get("open_variants"), rec)
            self.assertFalse(self.layer[rec].get("r710", {}).get("flags"), rec)
            self.assertNotIn(rec, self.m.r734_lead_records())
        # the one place the layer leaves unwritten on a fragment for which Younger is the only edition held
        self.assertEqual(cur["not_written_where_younger_is_the_only_edition_held"], ["SYZa3"])
        alone = [r for r in cur["rows"] if r.get("younger_alone")]
        self.assertEqual([(r["page"], r["outcome"]) for r in alone], [("SYZa3", "VARIANT"), ("SYZa3", "VARIANT")])
        sy = self.data["younger_2019_to_2023"]["sy_za_3"]
        self.assertEqual(sy, {"run": f"]{b}-{b}-{b}SE-KA-NA-SI[{b}]TE[", "in_2019": True, "in_2023": True})

    def test_dividers(self):
        """The bullets that are dividers by their form and can be checked: each answer is derived again from what
        stood beside the bullet and the committed layer. A divider that the layer does not show has a note, whose
        check holds; an answer of 'EDGE' says only that the record has a divider at an edge."""
        m, div = self.m, self.cur["dividers"]
        d = self.cur["dividers_checked"]
        self.assertEqual(d, {"bullets": 93, "divider_token_beside_the_group": 71,
                             "no_group_beside_the_bullet_and_a_divider_at_an_edge_of_the_record": 9,
                             "a_group_beside_the_bullet_and_no_divider_token": 7,
                             "no_group_beside_the_bullet_and_no_such_divider": 6})
        self.assertEqual(len(div), 93)
        self.assertEqual(sum(self.cur["bullets_by_class"][c] for c in ("AGAINST_WORD", "AT_BREAK", "ALONE_IN_CELL")), 93)
        leads = m.r734_lead_records()
        soft = m.SOFT
        for x in div:
            got = m.divider_beside(x["before"], x["after"], x["records"], self.layer, x["transcription"])
            self.assertEqual(got, x["divider_in_layer"], (x["page"], x["unit"]))
            if x["class"] != "ALONE_IN_CELL":                # there the neighbours are the row's other cells
                for side in ("before", "after"):
                    self.assertIn(x[side].replace(soft, ""), x["cell"].replace(soft, ""), (x["page"], x["unit"]))
            self.assertEqual(x["note"] is None, x["divider_in_layer"] in (True, "EDGE"), x["unit"])
            if x["note"] is not None:
                self.assertEqual(x["note"], m.divider_note(x, self.layer, leads))
                self.assertIsNone(m.divider_note(x, {}, []) if any(n[2] == x["note"] and n[3] for n in m.DIVIDER_NOTES)
                                  else None)
        self.assertEqual([(x["page"], x["label"]) for x in div if x["divider_in_layer"] == "EDGE"],
                         [("ARKH1", "a.2"), ("HT123+124", "b.4"), ("HT140", ".2"), ("HT62+73", ".2"), ("KH83", ".1"),
                          ("KHWa1020", ""), ("PSIZa2", ""), ("ZA18", "a.1"), ("ZA20", ".2")])
        noted = [x for x in div if x["note"] is not None]
        self.assertEqual(sorted({x["page"] for x in noted}),
                         ["APZa2", "HT154N", "HT28", "HT93", "KH12", "KNWb51", "MI2", "POZc1",
                          "Problem:SUS+SI[(b.4)andSUS+SI+RE(a.3)", "TypesofSupports"])
        self.assertEqual({n[0] for n in m.DIVIDER_NOTES}, {x["page"] for x in noted})
        # the five bullets that are all their cell holds
        self.assertEqual([(x["page"], x["label"], x["divider_in_layer"]) for x in div if x["class"] == "ALONE_IN_CELL"],
                         [("HT123+124", "b.4", "EDGE"), ("HT140", ".2", "EDGE"), ("HT28", "b.6", False),
                          ("HT37", ".5", True), ("KNWb51", "", None)])
        self.assertEqual(self.layer["KNWa51"]["transliteratedWords"], ["[?]"])     # Younger's KN Wb 51: one bullet
        self.assertEqual(self.layer["KNWb51"]["transliteratedWords"], [])

    def test_part_2(self):
        rev = self.data["younger_2019_to_2023"]
        self.assertEqual(rev["captures"], {f: cap for f, (cap, _) in sorted(self.m.YOUNGER_PAGES.items())})
        b = self.m.BULLET
        misc, ht = rev["pages"]["misctexts"], rev["pages"]["HTtexts"]
        io = next(c for c in misc["changed"] if c["entry_2019"] == "IO Za 2")
        self.assertEqual((io["gone"], io["new"]), ([f"I-{b}-{b}["], [f"I-DA-{b}["]))
        self.assertEqual(self.layer["IOZa2"]["transliteratedWords"][-1], "I-[?]-[?]")
        pe = next(c for c in misc["changed"] if c["entry_2019"] == "PE Zb 7")
        self.assertEqual((pe["gone"], pe["new"]), ([], [f"[{b}]"]))
        self.assertEqual(self.layer["PEZb7"]["transliteratedWords"], ["]A", "\n", "JA-WA-PI", "1"])
        self.assertFalse(self.layer["PEZb7"].get("r710", {}).get("open_variants"))
        self.assertEqual([c["entry_2019"] for c in misc["changed"]], ["IO Za 2", "KN Wc 43", "PE Zb 7", "PH 2"])
        self.assertEqual([(c["entry_2019"], c["new"]) for c in ht["changed"]], [("HT 93", [f"O-TI-{b}."])])
        self.assertIn("O-TI-[?]", self.layer["HT93a"]["transliteratedWords"])
        self.assertEqual(len(ht["renamed"]), 11)
        self.assertEqual((ht["entries_2019"], ht["entries_2023"], misc["entries_2019"], misc["entries_2023"]),
                         (599, 613, 511, 537))
        self.assertEqual((ht["matched"], misc["matched"]), (599, 491))
        self.assertEqual((ht["bullets_2019"], ht["bullets_2023"], misc["bullets_2019"], misc["bullets_2023"]),
                         (282, 286, 323, 324))
        for p in (misc, ht):
            for e in (p["changed"] + p["only_2019"] + p["only_2023"] + p["bullet_counts_changed"]
                      + p["bullets_of_names_only_2019"] + p["bullets_of_names_only_2023"]):
                self.assertTrue(e["note"])
            # the listed differences are all there is: they add up to the difference of the two totals
            self.assertEqual(p["bullets_2023"] - p["bullets_2019"],
                             sum(c["bullets_2023"] - c["bullets_2019"] for c in p["bullet_counts_changed"])
                             + sum(c["bullets"] for c in p["bullets_of_names_only_2023"])
                             - sum(c["bullets"] for c in p["bullets_of_names_only_2019"]))
            # the entries that only one state has and that hold a bullet other than a bare one are among the names
            self.assertLessEqual({e["entry"] for e in p["only_2019"]}, set(p["names_only_2019"]))
            self.assertLessEqual({e["entry"] for e in p["only_2023"]}, set(p["names_only_2023"]))
        self.assertEqual([e["entry"] for e in misc["only_2019"]], ["KN Wa 40", "PE Zg 6", "PSI Za 2", "THE tablet 5"])
        self.assertEqual([e["entry"] for e in misc["only_2023"]],
                         ["KN 49 tablet?", "KN Wy 43", "PE 6", "PSE Zb 2", "THE page? tablet 5"])
        self.assertEqual((ht["only_2019"], ht["only_2023"]), ([], []))
        # PE Zg 6 is not gone: it is PE 6 in the last state, with the same bracketed bullet
        self.assertEqual(next(e["bullets"] for e in misc["only_2023"] if e["entry"] == "PE 6"), [f"I-NA-[{b}]-TE"])
        self.assertEqual(self.layer["PEZg6"]["transliteratedWords"][0], "I-NA-[?]-TE")
        self.assertEqual([(c["entry_2019"], c["bullets_2019"], c["bullets_2023"]) for c in ht["bullet_counts_changed"]],
                         [("HT 123+124", 7, 6), ("HT 93", 6, 7), ("HT 96", 10, 11), ("HT Wc 3004", 0, 3)])
        self.assertEqual([(c["entry_2019"], c["bullets_2019"], c["bullets_2023"]) for c in misc["bullet_counts_changed"]],
                         [("IO Za 16", 4, 2), ("IO Za 2", 10, 9), ("KN Wc 43", 1, 0), ("PE Zb 7", 0, 1), ("PH 2", 1, 0)])
        self.assertEqual((len(ht["names_only_2019"]), len(ht["names_only_2023"]), len(misc["names_only_2019"]),
                          len(misc["names_only_2023"])), (0, 1, 20, 46))
        self.assertEqual([(c["entry"], c["bullets"]) for c in misc["bullets_of_names_only_2019"]],
                         [("KN Wa 40", 1), ("KN Zb <27>", 1), ("PE Zg 6", 1), ("PO Zc 1", 1), ("PSI Za 2", 1),
                          ("THE tablet 5", 1)])
        self.assertEqual([(c["entry"], c["bullets"]) for c in misc["bullets_of_names_only_2023"]],
                         [("KN 49 tablet?", 1), ("KN Wy 43", 1), ("KN Zb 27;", 1), ("PE 6", 3), ("PK Za 27", 2),
                          ("POR Zc 1", 1), ("PSE Zb 2", 1), ("THE page? tablet 5", 1)])
        self.assertEqual((ht["bullets_of_names_only_2019"], ht["bullets_of_names_only_2023"]), ([], []))
        # PK Za 27, an entry that Younger added, has two dividers where the layer's record has none
        self.assertNotIn(self.m.DIVIDER, self.layer["PKZa27"]["transliteratedWords"])
        self.assertEqual(set(self.m.UNMATCHED_NOTES),
                         {c["entry"] for c in misc["bullets_of_names_only_2019"] + misc["bullets_of_names_only_2023"]}
                         - set(self.m.REVISION_NOTES))
        self.assertIn("PK Za 27", misc["names_only_2023"])
        self.assertNotIn("MY Zg 1", misc["names_only_2023"])              # on the page of 2019 too, with no <DT>
        self.assertEqual(rev["coverage_2019"]["entries_not_on_a_census_page"],
                         [e["entry"] for e in rev["coverage_2019"]["noted"]])
        self.assertEqual(rev["coverage_2019"]["entries_not_on_a_census_page"], ["HT W 231C", "KN Wa 40"])
        self.assertEqual(rev["coverage_2019"]["bullet_tokens_other_than_a_bare_bullet"], 150)
        notes = self.m.REVISION_NOTES
        self.assertEqual(set(notes), {e.get("entry_2019") or e["entry"] for p in (misc, ht)
                                      for e in p["changed"] + p["only_2019"] + p["only_2023"]})

    def test_the_last_state_of_youngers_pages(self):
        """Part 2 reads the last capture with content of each page. The archive's index, a pinned local input, bears
        that out: the report holds its dates, and the round stops if the files are not the captures it lists."""
        rev = self.data["younger_2019_to_2023"]
        self.assertEqual(rev["captures"], {"HTtexts_wayback_2019.html": "20190416193018",
                                           "HTtexts_wayback_2023_last.html": "20231208100907",
                                           "misctexts_wayback_2019.html": "20190416192926",
                                           "misctexts_wayback_2023_last.html": "20231103092052"})
        ix = rev["archive_index"]
        self.assertEqual(ix["HTtexts"], {"index_rows": 203, "rows_with_status_200": 104,
                                         "last_capture_with_content": "20231208100907",
                                         "its_content_first_captured": "20230719090635",
                                         "its_content_last_seen": "20240109172638",
                                         "first_error_page_after_it": "20240224175146", "last_row": "20250113080034",
                                         "contents_from_the_capture_of_2019_on": 15})
        self.assertEqual(ix["misctexts"], {"index_rows": 202, "rows_with_status_200": 110,
                                           "last_capture_with_content": "20231103092052",
                                           "its_content_first_captured": "20230805093900",
                                           "its_content_last_seen": "20240109172456",
                                           "first_error_page_after_it": "20240224175301", "last_row": "20250113080034",
                                           "contents_from_the_capture_of_2019_on": 19})
        for page, x in ix.items():
            self.assertEqual(x["last_capture_with_content"], rev["captures"][f"{page}_wayback_2023_last.html"])
            self.assertLess(x["its_content_last_seen"], x["first_error_page_after_it"])

    def test_the_copy_against_youngers_page_of_2019(self):
        """Bullet for bullet, entry by entry: the copy holds every bullet of Younger's page of 2019 but one, the
        divider of SKO Zc 1's first fragment, and its other differences are text that it repeats or holds on
        another page."""
        cp = self.data["younger_2019_to_2023"]["copy_against_2019"]
        self.assertEqual((cp["bullets_2019"], cp["bullets_in_the_copy"], cp["in_pages_that_repeat_another"]),
                         (605, 672, 46))
        differ = {(e["page"], e["entry"]): (e["bullets_2019"], e["bullets_in_the_copy"])
                  for e in cp["entries_that_differ"]}
        self.assertEqual(differ, {("HTtexts+misctexts", "Types of Supports"): (0, 17), ("HTtexts", "HT 34"): (6, 7),
                                  ("HTtexts", "HT 116"): (3, 0), ("HTtexts", "HT 154N"): (0, 1),
                                  ("HTtexts", "HT W 231C"): (1, None), ("HTtexts", "HT Zd 155"): (1, 2),
                                  ("HTtexts", "Notes to HT Zd 155-157:"): (1, None),
                                  ("misctexts", "AP Za 2"): (16, 20),
                                  ("misctexts", "KN Wa 40"): (1, None), ("misctexts", "2"): (0, 1),
                                  ("misctexts", "PH(?) 31"): (2, 1), ("misctexts", "SKO Zc 1"): (1, 0)})
        self.assertEqual([(e["page"], e["bullets"]) for e in cp["pages_with_a_bullet_that_no_entry_names"]],
                         [("16", 3), ("KN49", 1)])
        for e in cp["entries_that_differ"] + cp["pages_with_a_bullet_that_no_entry_names"]:
            self.assertTrue(e["note"])
        self.assertEqual({e["entry"] for e in cp["entries_that_differ"]}, set(self.m.COPY_2019_NOTES))
        # the listed differences are all there is: they add up to the copy's surplus over the page
        listed = (sum((e["bullets_in_the_copy"] or 0) - e["bullets_2019"] for e in cp["entries_that_differ"])
                  + sum(e["bullets"] for e in cp["pages_with_a_bullet_that_no_entry_names"]))
        self.assertEqual(cp["bullets_in_the_copy"] - cp["in_pages_that_repeat_another"] - cp["bullets_2019"], listed)
        self.assertEqual(listed, 21)                                  # 22 that the copy repeats, less SKO Zc 1's
        self.assertEqual(cp["bullets_in_the_copy"] - cp["in_pages_that_repeat_another"], self.cur["bullets"])
        self.assertEqual(self.layer["SKOZc1"]["transliteratedWords"][0], self.m.DIVIDER)

    def test_the_rows_agree_with_youngers_own_spacing(self):
        """The copy has lost the white space between inline elements. Against Younger's page of 2019, which has it,
        the census's groups agree in 82 entries; each of the ten others has a note, and none of them moves a group
        between written and not written: the rows they touch are no candidates, and a row that is written there is
        written under Younger's spacing too."""
        ag = self.data["younger_2019_to_2023"]["rows_against_2019"]
        self.assertEqual(ag["entries_that_agree"], 82)
        self.assertEqual(ag["census_pages_with_a_row_and_no_entry"], [])
        differ = ag["entries_that_differ"]
        self.assertEqual([(e["page"], e["entry"]) for e in differ],
                         [("HTtexts+misctexts", "Types of Supports"), ("HTtexts", "HT 34"), ("HTtexts", "HT 97"),
                          ("HTtexts", "HT 122"), ("HTtexts", "HT 140"), ("misctexts", "AP Za 2"),
                          ("misctexts", "KAM Zb 1"), ("misctexts", "2"), ("misctexts", "PH(?) 31"),
                          ("misctexts", "SY Za 3")])
        self.assertEqual({e["entry"] for e in differ}, set(self.m.ROWS_2019_NOTES))
        for e in differ:
            self.assertEqual(e["note"], self.m.ROWS_2019_NOTES[e["entry"]])
            self.assertTrue(e["younger_only"] or e["census_only"])
        # the pages of the differing entries hold no candidate
        pages = {self.m._entry_page(e["entry"]) for e in differ}
        touched = [r for r in self.cur["rows"] if self.m._entry_page(r["page"]) in pages]
        self.assertTrue(touched)
        self.assertNotIn("CANDIDATE", {r["outcome"] for r in touched})
        # where Younger's spacing gives another group than the census's, the layer bears Younger's group out too:
        # HT 97's DE-[?] and KAM Zb 1's three unread signs are tokens of their records
        self.assertIn("DE-[?]", self.layer["HT97a"]["transliteratedWords"])
        self.assertIn("[?]-[?]-[?]", self.layer["KAMZb1"]["transliteratedWords"])

    def test_no_long_quotation_of_younger(self):
        """No cell of the committed report is longer than a bullet's context (the token and 60 characters a side),
        and what stood beside a divider is a token or a table cell."""
        cells = [x["cell"] for x in self.cur["rows"] + self.cur["dividers"]]
        cells += [c["cell"] for c in self.cur["candidates"] + self.data["pre_r735"]["candidates"]]
        self.assertEqual(len(cells), 135 + 93 + 5 + 14)
        self.assertLess(max(len(c) for c in cells), 160)
        self.assertLess(max(len(x["before"]) + len(x["after"]) for x in self.cur["dividers"]), 60)

    def test_results_file(self):
        text = RESULTS.read_bytes().decode("utf-8").replace("\r\n", "\n")
        self.assertEqual(text, self.m.results_text(self.data))
        self.assertIn("HOLDS", text)
        self.assertIn("Candidates on the current layer: 5", text)


class Live(unittest.TestCase):
    def test_the_round_runs_again_to_the_same_report(self):
        m = _load("r736_census_live_test", "analysis/r736_younger_bullets_census.py")
        if not m.COMMENTARY.is_dir() or not m.PAGES.is_dir():
            self.skipTest("needs the site's copy of Younger's commentary (LINA_YOUNGER_COMMENTARY) and Younger's "
                          "archived pages (LINA_R736_INPUTS)")
        report = m.run(m.COMMENTARY, m.PAGES)
        self.assertEqual((json.dumps(report, ensure_ascii=False, indent=1) + "\n").encode("utf-8"),
                         REPORT.read_bytes().replace(b"\r\n", b"\n"))


if __name__ == "__main__":
    unittest.main()
