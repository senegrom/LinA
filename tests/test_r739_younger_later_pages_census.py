"""R739: the census of Younger's pages after the site's copy (post hoc; no data changes).

Three groups of tests. Parser and forms: on made-up snippets, no input needed. Report: the committed report against
the tables of the script and the layer it describes, with no local input -- every explanation's check is run again on
the layer, and the texts that the report holds from the script's tables (places, notes, added entries, the copy's
notes, Del Freo and Zurbach's rows, the commentary lines, the log) are the tables'. Live: with the site's copy of
Younger's commentary (LINA_YOUNGER_COMMENTARY) and his archived pages (LINA_R736_INPUTS: R736's six pinned files
and the five control files), the whole round runs again and must give the committed report byte for byte; with
any of them missing the test is skipped, and a file that is there with other bytes stops the run. (The two builds
of the pull request are inputs of their own: where they are absent the recorded part stands.)

The Report tests pin the report and recompute what the layer alone can show: they guard against a change of the
layer, of the tables or of the report, not against an error in the reading of Younger's pages, which only the Parser
tests and the Live test exercise.

The census describes the layer as R738 left it. R740 adopted its finds and changed the current corpus, so the script
and these tests rebuild R738's layer (R710's build with with_r740=False) and check its sha256; R740's errata module
runs the census's tables again on the new layer.
"""
import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r739_younger_later_pages_census.py"
REPORT = ROOT / "reports" / "r739" / "younger_later_pages_census.json"
RESULTS = ROOT / "analysis" / "r739_younger_later_pages_census_results.txt"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class ParserAndForms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = _load("r739_census_parser_test", "analysis/r739_younger_later_pages_census.py")
        cls.b = cls.m.BULLET

    def test_items_keep_youngers_spaces_and_drop_inline_tags(self):
        """A table row is its cells; running text is a line; an inline tag does not part a cell's text; the erasure
        images are double brackets; with marks, underlining is kept, and one left open ends with its cell."""
        b, m = self.b, self.m
        body = ("(HM 1) page tablet<TABLE><TR><TD>.1</TD><TD>KU-<U>RO</U> &#149;</TD><TD><B>10</TD></TR>"
                "<TR><TD>.2</TD><TD>]<U>SA</U>-RA<sub>2</sub><img src='x/openerase.gif'>TE<img src='x/closeerase.gif'>"
                "</TD><TD>]<B><U>7</TD></TR></TABLE><P>.1: perhaps <U>KU</U>-RO")
        self.assertEqual(m.structure(body), [("line", "(HM 1) page tablet"), ("row", [".1", f"KU-RO {b}", "10"]),
                                             ("row", [".2", "]SA-RA2[[TE]]", "]7"]), ("line", ".1: perhaps KU-RO")])
        o, c = m.U_OPEN, m.U_CLOSE
        marked = m.structure(body, marks=True)
        self.assertEqual(marked[1], ("row", [".1", f"KU-{o}RO{c} {b}", "10"]))
        self.assertEqual(marked[2], ("row", [".2", f"]{o}SA{c}-RA2[[TE]]", f"]{o}7{c}"]))
        self.assertEqual(m.underlined(m.item_text(marked[2])), ["SA", "7"])
        self.assertEqual(m.CELL, " │ ")
        self.assertEqual(m.item_text(("row", ["a", "", "b"])), "a │  │ b")
        self.assertEqual(m.item_squashed(("row", [".1", "KU-RO " + b, "10"])), f".1KU-RO{b}10")
        self.assertEqual(m.item_squashed(("line", " a  b ")), "ab")

    def test_open_cells_rows_and_broken_tags_are_read_as_a_browser_reads_them(self):
        """Younger's pages leave cells and rows open. KH 8 .3 in the capture of 2019 is '<TD>*303<TD><TD>..': the
        text of the open cell must not be lost (R736's parser, made for the site's copy, drops it). PH 16 b.2 is
        '<TD width=45%]<U>TI</U>[': the cell's tag ends at the '>' of '<U>', and the cell reads TI[."""
        m = self.m
        body = ("<TABLE><TR><TD>.3</TD><TD>&nbsp;&nbsp;</TD><TD>*303<TD><TD>&nbsp;&nbsp;</TD><TD>E</TD></TR>"
                "<TR><TD>.4<TD>]FIC<TD><B>1</TD><TR><TD>.5</TD><TD>KU-RO</TABLE>after the table")
        self.assertEqual(m.structure(body), [("row", [".3", "", "*303", "", "", "E"]), ("row", [".4", "]FIC", "1"]),
                                             ("row", [".5", "KU-RO"]), ("line", "after the table")])
        lost = [c for kind, cells in m.r736.parse_html(body) if kind == "row" for c in cells]
        self.assertNotIn("*303", lost)                     # why the census does not use R736's parser here
        self.assertEqual(m.structure("<TABLE><TR><TD>b.2</TD><TD width=45%]<U>TI</U>[</TD><TD>1</TD></TR></TABLE>"),
                         [("row", ["b.2", "TI[", "1"])])
        # a mistyped tag ('<sup2</sup>', as at MA Wc <5>) is one unknown tag: the text around it is kept
        self.assertEqual(m.structure("x<sup2</sup> y"), [("line", "x y")])
        self.assertEqual(m.structure("<DD>VINum<P>a remark<BR>on two lines"),
                         [("line", "VINum"), ("line", "a remark"), ("line", "on two lines")])

    def test_an_entry_ends_at_the_next_section_heading(self):
        page = ("<DL><DT><B>XX 1</B> (HM 1)<P><DT>.1: KU-RO<P><CENTER><H2>NEXT SITE</H2></CENTER><P>An introduction."
                "<DT><B>YY Za 2</B> a table<DD>remark<DT><B>YY Za 2</B> again<DT><B>YY 5+6</B>, q.v. YY 6+5"
                "<DT><B>YY 6+5</B> the joined tablet<DT><B>YY 6</B> an older entry of the same key</DL>")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "page.html"
            path.write_bytes(page.encode("ascii"))
            got = self.m.raw_entries(path)
        self.assertEqual([n for n, _ in got], ["XX 1", self.m.SECTION_MARK + "NEXT SITE", "YY Za 2", "YY Za 2 (2)",
                                               "YY 5+6", "YY 6+5", "YY 6"])
        self.assertEqual(self.m.structure(got[0][1]), [("line", "(HM 1)"), ("line", ".1: KU-RO")])
        self.assertEqual(self.m.structure(got[1][1]), [("line", "NEXT SITE"), ("line", "An introduction.")])
        k = self.m.keyed(got)
        # a second entry of a name keeps its '(2)' and is an entry of its own; a cross-reference ('q.v.') and a second
        # entry of a key (the first number of the name) are left out
        self.assertEqual(sorted(k["entries"]), ["XX1", "YY6", "YYZa2", "YYZa2(2)", self.m.SECTION_MARK + "NEXT SITE"])
        self.assertEqual(k["entries"]["YY6"][0], "YY 6+5")
        self.assertEqual(k["left_out"], ["YY 5+6", "YY 6"])

    def test_forms(self):
        b, m = self.b, self.m
        for tok, want in (("KU-RO", True), ("SA-*315/RO", True), ("QIf-[", True), ("]-KA", True), ("*306-QE-U[", True),
                          ("OLE+KI", True), ("12", True), ("]7[", True), (b, True), (f"I-DA-{b}[", True),
                          (f"][{b}]-TU-SE-SU-KI", True), (f"][{b}]-MA-I-[", True), (".b:-RE-JA[", True),
                          ("VINum", True), ("VIR]-KA", True),
                          ("tablet", False), ("Villa,", False), ("|", False), ("perhaps", False), ("", False)):
            self.assertEqual(m.is_group(tok), want, tok)
        for line in ("fragment 2: ]QA-KI-TI[", f".2: SI-RU-TE {b} I-DA-{b}[", "c. vestigia", "inf mut", "c: vacat",
                     "supra mutila", "Illegible", "g: not preserved", "____________", "JE (sign, not fraction)",
                     "(HMs 94)"):
            self.assertTrue(m.transcription_line(line), line)
        for line in ("a.3: KU-RO is probably the total for a.1-3", "a fine jug", "retrograde, with a seal impression",
                     ", probably the same amphora handle as Zg 22 below"):
            self.assertFalse(m.transcription_line(line), line)
        cell = m.CELL
        self.assertEqual(m.form_of("row", f".1{cell}TI-[", "row", f".1{cell}QIf-["), ("ROW", True))
        self.assertEqual(m.form_of("line", "JA-WA-PI 1", "line", ".b: JA-WA-VIR (100/102) [" + b + "]"), ("LINE", True))
        self.assertEqual(m.form_of("line", "VINum", "line", ""), ("LINE", True))
        self.assertEqual(m.form_of("line", "the total is lost", "line", "the total (19) is lost"), ("COMMENTARY", True))
        self.assertEqual(m.form_of("line", "a fine jug", "line", "a fine ewer"), ("COMMENTARY", False))

    def test_hunks_pair_the_most_similar_items(self):
        """Inside a replaced block the items are paired by likeness, in the page's order; an item with no like is a
        hunk of its own (KN Wa 40, SAM Wa 1 and IO Za 16 have such blocks)."""
        m, cell = self.m, self.m.CELL
        a = [("row", [".1", "KU-RO", "10"]), ("row", [".2", "SA-RO", "5"]), ("line", "a remark on the tablet")]
        b = [("row", [".1", "KU-RO", "10"]), ("row", [".2", "SA-*315/RO", "5"]), ("row", [".3", "KI-RO", "1"]),
             ("line", "a remark on the tablet")]
        hunks = m.diff_items(a, b)
        self.assertEqual([(h["form"], h["old"], h["new"]) for h in hunks],
                         [("ROW", f".2{cell}SA-RO{cell}5", f".2{cell}SA-*315/RO{cell}5"),
                          ("ROW", "", f".3{cell}KI-RO{cell}1")])
        self.assertEqual(hunks[0]["old_squashed"], ".2SA-RO5")
        self.assertEqual(m.diff_items(a, a), [])
        # an equal number of items on both sides, and the first old one has no successor: not paired by position
        a = [("line", "a: ]X L["), ("line", "TA-NA-MA-JE"), ("line", "the tablet is burnt")]
        b = [("line", ".2: TA-NA-MA-JE X"), ("line", "a ladder design across the top"), ("line", "the tablet is burnt")]
        self.assertEqual([(h["old"], h["new"]) for h in m.diff_items(a, b)],
                         [("a: ]X L[", ""), ("TA-NA-MA-JE", ".2: TA-NA-MA-JE X"),
                          ("", "a ladder design across the top")])

    def test_which_state_the_copy_holds(self):
        """NEW says that the copy holds the later item and not that of 2019; where one of the two is too short to be
        looked for, nothing is said."""
        m = self.m
        text = "XX1.1KU-RO10.2SA-RO5"
        self.assertEqual(m.copy_state({"old_squashed": ".2SA-RO5", "new_squashed": ".2SA-*315/RO5"}, text), "OLD")
        self.assertEqual(m.copy_state({"old_squashed": ".2SA5", "new_squashed": ".2SA-RO5"}, text), "NEW")
        self.assertEqual(m.copy_state({"old_squashed": ".1KU-RO10", "new_squashed": ".2SA-RO5"}, text), "BOTH")
        self.assertEqual(m.copy_state({"old_squashed": "", "new_squashed": ".3KI-RO1"}, text), "NEITHER")
        self.assertEqual(m.copy_state({"old_squashed": ".2SA-RO5", "new_squashed": ""}, text), "OLD")
        self.assertEqual(m.copy_state({"old_squashed": ".3E", "new_squashed": ".2SA-RO5"}, text), "-")   # too short
        self.assertEqual(m.copy_state({"old_squashed": ".2SA-RO5", "new_squashed": ""}, None), "-")

    def test_a_page_is_walked_with_an_entrys_items(self):
        m = self.m
        items = ["alpha", "beta", "gamma"]
        self.assertEqual(m._walk("XX1alphabetagamma", 3, items), ([], 0, True))
        self.assertEqual(m._walk("XX1alphabetabetagamma", 3, items), ([], 1, True))          # a part twice
        self.assertEqual(m._walk("XX1betaalphagamma", 3, items), ([], 0, False))             # another order
        self.assertEqual(m._walk("XX1alphaOTHERbetagamma", 3, items), ([1, 2], 0, True))     # other text between

    def test_names(self):
        m = self.m
        self.assertEqual([m.name_key(n) for n in ("KN Ze <56>", "KN Zb, sherd <53>", "KN 49 tablet?", "MO Zb 3?",
                                                  "PETS Wc no no.")],
                         ["KNZE56", "KNZB53", "KN49", "MOZB3", "PETSWC"])
        names = m.record_names({"KNZb56": {"names": ["KNZb56", "KNZ36", "KNZb<53>"]}, "KN49": {"names": ["KNWy49"]}})
        self.assertEqual(names["KNZB53"], {"KNZb56"})
        self.assertEqual(names["KNWY49"], {"KN49"})

    def test_the_tables_are_well_formed(self):
        m = self.m
        for e in m.CHANGES:
            self.assertIn(e["outcome"], m.OUTCOMES)
            self.assertTrue(e["why"] and isinstance(e["has"], tuple) and isinstance(e["records"], list))
            self.assertIn(e["page"], m.PAGES_READ)
            if e.get("check") is not None:
                self.assertIn(e["check"][0], ("token", "tokens", "variant", "flag", "r736_note", "r737_note"))
            if "reading" in e:                                    # a remark that the form rule took for a line
                self.assertEqual(e["outcome"], m.NOT_T, e["entry"])
            if e["outcome"] in (m.HAS, m.VAR, m.FLAG, m.LEAD):
                self.assertIsNotNone(e.get("check"), e["entry"])    # what the layer or a note holds is shown
            if e["outcome"] in (m.SAME, m.NOT_T):
                self.assertNotIn("kind", e, e["entry"])
            elif e["outcome"] != m.NOTATION:
                self.assertIn("kind", e, e["entry"])
            if "edition" in e:
                self.assertIn(e["edition"], m.EDITION)
                self.assertTrue(e.get("edition_text"), e["entry"])
        # an entry has at most one catch-all (no 'has'); explain() looks at the specific explanations first
        seen = {}
        for e in m.CHANGES:
            seen.setdefault((e["page"], e["entry"]), []).append(bool(e["has"]))
        for key, flags in seen.items():
            self.assertLessEqual(flags.count(False), 1, key)
        for page, table in m.ADDED.items():
            for name, row in table.items():
                self.assertIn(row[0], m.ADDED_OUTCOMES)
                self.assertTrue(row[2])
        for name, (cls, note) in m.COPY_NOTES.items():
            self.assertIn(cls, ("LACKS_TRANSCRIPTION", "LACKS_REMARK", "LACKS_NAME", "PAGE_FURNITURE", "OTHER_BLOCK"))
            self.assertTrue(note)
        self.assertEqual([k for k, v in m.COPY_NOTES.items() if v[0] == "LACKS_TRANSCRIPTION"], ["SKO Zc 1"])
        self.assertEqual(sorted(m.REVERSE_NOTES), ["HT85", "IOZb10"])
        self.assertEqual(len(m.COMMENTARY_READINGS), 29)
        self.assertEqual(len(m.DEL_FREO), 24)
        self.assertEqual(sorted(d["entry"] for d in m.DEL_FREO if d["status"] == "renamed"),
                         ["KN 49 tablet?", "KN Wb 50", "KN Wy 43", "PK Zg 22"])
        self.assertEqual(len(m.HOMEPAGE_315), 3)
        self.assertEqual(sorted(m.DEL_FREO_NOT_A_RENAME), ["KN Zg no no."])
        self.assertEqual(sorted(m.PR_CANDIDATE_PLACES), ["HT62+73", "PEZg6"])
        self.assertEqual(sorted(d["entry"] for d in m.DEL_FREO if d["page"] == 86),
                         ["ARG Zg 1", "ARKH Zb <10>", "ARM Zg 1", "CR Wc 2", "CR Zg 3", "DRA Zg 1", "HAR Zb 1",
                          "HT Wc 3023", "IN Zb 1"])
        self.assertTrue(all((d["page"] == 86) == (d["page_86"] is not None) for d in m.DEL_FREO))


    def test_a_run_needs_its_files(self):
        """R736's six pinned files and the five control files (the log of updates, the homepage, the two captures
        of the third page and its index) are inputs of a run: with the two folders there and the files missing,
        inputs_missing() names all eleven and run() stops; with the files there and a control file of other bytes,
        nothing is missing and run() stops at that file."""
        m = self.m
        self.assertEqual(sorted(m.CONTROL_FILES), ["cdx_religioustexts.txt", "index_wayback_2023.html",
                                                   "religioustexts_wayback_20131111.html",
                                                   "religioustexts_wayback_2023.html", "updates_wayback_2023.html"])
        needed = list(m.r736.YOUNGER_PAGES) + list(m.r736.YOUNGER_INDEX) + list(m.CONTROL_FILES)
        self.assertEqual(len(needed), 11)
        keep = (m.r736.COMMENTARY, m.r736.PAGES)
        with tempfile.TemporaryDirectory() as tmp:
            try:
                m.r736.COMMENTARY = m.r736.PAGES = Path(tmp)
                missing = m.inputs_missing()
                self.assertEqual(len(missing), 11)
                self.assertTrue(all(any(f in x for x in missing) for f in needed))
                with self.assertRaises(SystemExit) as stop:
                    m.run()
                self.assertIn("needs, and does not find", str(stop.exception))
                for f in needed:
                    (Path(tmp) / f).write_bytes(b"not the pinned file\n")
                self.assertEqual(m.inputs_missing(), [])
                with self.assertRaises(SystemExit) as stop:
                    m.run()
                self.assertIn("is not the pinned file", str(stop.exception))
                m.r736.PAGES = Path(tmp) / "absent"
                self.assertEqual(len(m.inputs_missing()), 1)
            finally:
                m.r736.COMMENTARY, m.r736.PAGES = keep


class Report(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = _load("r739_census_report_test", "analysis/r739_younger_later_pages_census.py")
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.layer = cls.m.layer_as_r738_left_it()          # R738's layer, as R710 rebuilds it (R740 came later)
        cls.cen = cls.data["census"]

    def test_the_report_is_of_this_script_and_this_layer(self):
        self.assertEqual(self.data["input_hashes"]["script"], self.m.text_sha(SCRIPT))
        self.assertEqual(self.data["layer_sha256"], self.m.LAYER_SHA256)
        text = json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), self.m.LAYER_SHA256)
        self.assertNotEqual(self.m.text_sha(CURRENT), self.m.LAYER_SHA256)      # R740 moved the layer on
        self.assertEqual((self.data["round"], self.data["post_hoc"]), ("r739", True))
        self.assertEqual(self.data["notes"], self.m.NOTES)
        self.assertEqual(self.data["captures"], {"HTtexts_wayback_2019.html": "20190416193018",
                                                 "HTtexts_wayback_2023_last.html": "20231208100907",
                                                 "misctexts_wayback_2019.html": "20190416192926",
                                                 "misctexts_wayback_2023_last.html": "20231103092052"})
        self.assertEqual(self.data["page_dates"], {"HTtexts_wayback_2019.html": "13 January 2019",
                                                   "HTtexts_wayback_2023_last.html": "4 July 2023",
                                                   "misctexts_wayback_2019.html": "9 February 2019",
                                                   "misctexts_wayback_2023_last.html": "1 August 2023"})
        pc = self.data["parser_check"]
        self.assertEqual((pc["entries_read"], pc["equal"]), (2370, 2368))
        self.assertEqual(pc["another_order"], ["misctexts 2019: KH Wc 2114", "misctexts last: KH Wc 2114"])
        self.assertEqual(self.m.problems(self.data), {})

    def test_the_two_states(self):
        """Every entry of 2019 is matched, by its key or by RENAMES; about a quarter of the entries changed."""
        ht, misc = self.cen["pages"]["HTtexts"], self.cen["pages"]["misctexts"]
        self.assertEqual((ht["entries_2019"], ht["entries_last"], misc["entries_2019"], misc["entries_last"]),
                         (599, 600, 511, 537))
        self.assertEqual((ht["matched_by_key"], ht["matched_by_rename"], misc["matched_by_key"],
                          misc["matched_by_rename"]), (599, 0, 491, 20))
        self.assertEqual((ht["only_2019"], misc["only_2019"]), ([], []))
        self.assertEqual((len(ht["only_last"]), len(misc["only_last"])), (1, 30))
        self.assertEqual(len(ht["left_out_last"]), 13)                    # the cross-references of joined tablets
        self.assertEqual((ht["entries_changed"], misc["entries_changed"]), (164, 118))
        self.assertEqual(ht["hunks"], {"COMMENTARY": 46, "COMMENTARY+signs": 312, "LINE": 5, "ROW": 23})
        self.assertEqual(misc["hunks"], {"COMMENTARY": 44, "COMMENTARY+signs": 139, "LINE": 24, "ROW": 27})
        self.assertEqual((ht["sections_matched"], misc["sections_matched"]), (1, 52))
        self.assertEqual((ht["sections_changed"], misc["sections_changed"]), (1, 8))
        self.assertEqual((len(ht["renamed"]), len(misc["renamed"])), (11, 22))
        self.assertEqual(sum("+" in x.split(" -> ")[1] for x in ht["renamed"]), 10)      # ten names gain their joins
        self.assertEqual((ht["entries_that_head_no_inscription"], misc["entries_that_head_no_inscription"]),
                         (self.m.NOT_INSCRIPTIONS["HTtexts"], self.m.NOT_INSCRIPTIONS["misctexts"]))
        changed = ht["entries_changed"] + misc["entries_changed"]
        self.assertEqual((changed, ht["entries_2019"] + misc["entries_2019"]), (282, 1110))

    def test_every_row_is_explained_and_every_check_holds(self):
        m, cen = self.m, self.cen
        self.assertEqual(len(cen["rows"]), 79)
        # every hunk that has the form of a row or a line is a row of the report, section headings included
        self.assertEqual(sum(v for pg in cen["pages"].values() for k, v in pg["hunks"].items()
                             if k in ("ROW", "LINE")), 79)
        self.assertEqual((cen["unexplained"], cen["stale_changes"], cen["stale_commentary_readings"],
                          cen["failed_checks"]), ([], [], [], []))
        self.assertEqual(len(cen["changes"]), len(m.CHANGES))
        leads = m.r736.r734_lead_records()
        notes = json.loads(m.R737_REPORT.read_text(encoding="utf-8"))["notes"]
        for e, row in zip(m.CHANGES, cen["changes"]):
            # a place of the report is its entry of CHANGES, field for field, with what the run adds to it
            got = {k: v for k, v in row.items() if k not in ("hunks", "doubt_marks_lost", "doubt_marks_gained")}
            self.assertEqual(got, json.loads(json.dumps(e, ensure_ascii=False)), e["entry"])
            self.assertGreater(row["hunks"], 0, e["entry"])
            self.assertTrue(m.check_holds(e.get("check"), self.layer, leads, notes), e["entry"])
            for r in e["records"]:
                self.assertIn(r, self.layer)
        for r in cen["rows"]:
            self.assertEqual(r["outcome"], m.CHANGES[r["change"]]["outcome"])
            self.assertIn(r["copy_holds"], ("OLD", "NEW", "BOTH", "NEITHER", "-"))
        self.assertEqual(cen["by_outcome"], {"CANDIDATE": 14, "FLAG": 8, "LAYER_HAS_IT": 3, "LEAD": 3,
                                             "LINA_NOTATION": 2, "NOT_TRANSCRIPTION": 9, "SAME": 31, "VARIANT": 9})
        self.assertEqual(cen["places_by_outcome"], {"CANDIDATE": 11, "FLAG": 2, "LAYER_HAS_IT": 3, "LEAD": 2,
                                                    "LINA_NOTATION": 2, "NOT_TRANSCRIPTION": 9, "SAME": 18,
                                                    "VARIANT": 8})
        # of no changed item does the copy hold the later state and not that of 2019
        self.assertEqual(cen["copy_holds"], {"-": 4, "BOTH": 8, "NEITHER": 10, "OLD": 57})
        self.assertTrue(all(not r["old"] for r in cen["rows"] if r["copy_holds"] == "NEITHER"))   # new items all
        # KH 8 .3: the capture of 2019 leaves the cell of *303 open; the signs are the same in both states
        cell = m.CELL
        kh8 = next(r for r in cen["rows"] if r["entry_2019"] == "KH 8" and "*303" in r["new"])
        self.assertEqual((kh8["old"], kh8["new"], kh8["outcome"], kh8["copy_holds"]),
                         (f".3{cell}{cell}*303{cell}{cell}{cell}E", f".3{cell}{cell}*303{cell}{cell}E", "SAME", "BOTH"))

    def test_the_outcomes(self):
        """What the layer lacks, records or has, entry by entry."""
        by = {}
        for e in self.cen["changes"]:
            by.setdefault(e["outcome"], []).append((e["entry"], e["records"]))
        self.assertEqual(by["CANDIDATE"], [("HT 62 [+] 73", ["HT62+73"]), ("HT 8", ["HT8b"]), ("KH 21", ["KH21"]),
                                           ("KH 82", ["KH82"]), ("PK Zb 24", ["PKZb24", "PKZg22"]),
                                           ("PH 22", ["PH22a"]), ("PH 9", ["PH9b"]), ("PH 9", ["PH9a"]),
                                           ("ZA Zg 34", ["ZAZg34"]), ("PE Zg 6", ["PEZg6"]),
                                           ("SAM We 4", ["SAMWe4"])])
        self.assertEqual(by["VARIANT"], [("HT 154", ["HT154."]), ("HT 17", ["HT17"]), ("HT 19", ["HT19"]),
                                         ("HT 42 [+] 59", ["HT42+59"]), ("HT 9", ["HT9a"]), ("HT 97", ["HT97b"]),
                                         ("KH 94", ["KH94"]), ("PE Zb 7", ["PEZb7"])])
        self.assertEqual(by["LAYER_HAS_IT"], [("HT Wa 1582", ["HTWa1582"]), ("HT Wa 1608", ["HTWa1608"]),
                                              ("IO Za 2", ["IOZa2"])])
        self.assertEqual(by["LINA_NOTATION"], [("HT 33", ["HT33"]), ("HT 93", ["HT93a"])])
        self.assertEqual(by["LEAD"], [("HT 123+124", ["HT123+124b"]), ("PE Zg 6", ["PEZg6"])])
        self.assertEqual(by["FLAG"], [("KN Wa 40", ["KN49"]), ("SAM Wa 1", ["SAMWa1"])])
        # PE Zg 6 is three places: its dividers (a lead of R737's), its second ruling (a candidate), its first (same)
        self.assertEqual([(e["outcome"], e.get("kind")) for e in self.cen["changes"] if e["entry"] == "PE Zg 6"],
                         [("LEAD", "dividers"), ("CANDIDATE", "a ruling"), ("SAME", None)])
        self.assertEqual([t for t in self.layer["PEZg6"]["transliteratedWords"] if t != "\n"],
                         ["I-NA-[?]-TE", "\u2014", "TA-NA-MA-JE", "\u2014"])
        self.assertEqual([e for e, _ in by["NOT_TRANSCRIPTION"]],
                         ["HT 8", "KH 54", "KN Wb 33", "PE Ws", "PH 2", "ZA Wa 36", "ZA Wa 38", "ZA Wb 37",
                          self.m.SECTION_MARK + "TEL HAROR, ISRAEL"])
        # how Younger's later text stands to the printed edition, where a page was read
        stands = {}
        for e in self.cen["changes"]:
            if "edition" in e:
                stands.setdefault(e["edition"], []).append((e["entry"], e["records"][0]))
        self.assertEqual(stands["with"], [("HT 154", "HT154."), ("HT 93", "HT93a"), ("IO Za 2", "IOZa2")])
        self.assertEqual(stands["against"], [("HT 123+124", "HT123+124b"), ("KH 21", "KH21"), ("PH 22", "PH22a"),
                                             ("PH 9", "PH9a")])
        # the mark is of the later text as it stands: where he sets *315 and RO side by side, one of the two is the
        # edition's (the number at the four places where GORILA V reads sign 315, the RO at HT 73 .3)
        self.assertEqual(stands["partly"], [("HT 17", "HT17"), ("HT 19", "HT19"), ("HT 42 [+] 59", "HT42+59"),
                                            ("HT 9", "HT9a"), ("HT 62 [+] 73", "HT62+73"), ("HT 8", "HT8b"),
                                            ("HT 97", "HT97b"), ("PH 9", "PH9b")])
        # the layer's tokens at the candidates and at the two variants that the edition now shares with Younger
        tw = {r: self.layer[r]["transliteratedWords"] for r in ("HT62+73", "HT8b", "KH21", "KH82", "PH9a", "PH9b",
                                                                "ZAZg34", "SAMWe4", "HT154.", "HT97b", "HT93a")}
        self.assertIn("SA-RO-QE[", tw["HT62+73"])
        self.assertEqual(tw["HT8b"][:2], ["SU-PU₂-*188", "1"])
        self.assertIn("PA₃-*188", tw["HT8b"])
        self.assertEqual(tw["KH21"][-1], "*306-QE-DU[")
        self.assertIn("*315", tw["KH82"])
        self.assertEqual(tw["PH9a"][0], "*317-QE-*353")
        self.assertEqual(tw["PH9b"][:2], ["*412-VS-VIN", "1"])
        self.assertEqual(tw["ZAZg34"], ["WA", "60"])
        self.assertEqual(tw["SAMWe4"], ["*800"])
        self.assertIn("TI[", tw["HT154."])
        self.assertEqual(tw["HT97b"], ["SA-RA₂"])
        self.assertEqual(tw["HT93a"][-2:], ["]KA", "4"])
        # 'nothing recorded names the later one': the candidates' records, those of the added entries too, carry no
        # open variant and no flag, but HT 62[+]73, whose two open variants are of other lines
        cand = [r for e in self.m.CHANGES if e["outcome"] == self.m.CAND for r in e["records"]]
        cand += [r for table in self.m.ADDED.values() for row in table.values() if row[0] == "CANDIDATE"
                 for r in row[1]]
        self.assertEqual(cand, ["HT62+73", "HT8b", "KH21", "KH82", "PKZb24", "PKZg22", "PH22a", "PH9b", "PH9a",
                                "ZAZg34", "PEZg6", "SAMWe4", "LACHZa1", "MAZb15", "PKZa27"])
        for rec in cand:
            ann = self.layer[rec].get("r710") or {}
            self.assertFalse(ann.get("flags"), rec)
            if rec != "HT62+73":
                self.assertFalse(ann.get("open_variants"), rec)
        self.assertEqual(len(self.layer["HT62+73"]["r710"]["open_variants"]), 2)
        self.assertFalse(any("*315" in v["alternative"] or "SA-RO-QE" in json.dumps(v, ensure_ascii=False)
                             for v in self.layer["HT62+73"]["r710"]["open_variants"]))

    def test_sign_315(self):
        """Six rows gain '*315/RO'; four of them are places where the layer holds SA-*315 as an open variant; at
        HT 49a .4, which Younger's homepage lists and his page does not change, the layer holds ]*315 as one."""
        self.assertFalse(any(r["entry_2019"].startswith("HT 49") for r in self.cen["rows"]))   # HT 49 does not change
        # the six rows are every place where the pages of 2019 had the string SA-RO (five) or *315 (one); the seventh
        # *315 of the last state is the bare number in a new remark at HT 95
        self.assertEqual(self.cen["strings_of_sign_315"], {"2019": {"SA-RO": 5, "*315": 1},
                                                           "last": {"SA-RO": 0, "*315/RO": 6, "*315": 7}})
        b_rows = [r for r in self.cen["rows"] if "*315/" in r["new"]]
        self.assertEqual([r["entry_2019"] for r in b_rows], ["HT 17", "HT 19", "HT 42 [+] 59", "HT 62 [+] 73", "HT 9",
                                                             "KH 82"])
        self.assertTrue(all("*315/" not in r["old"] for r in b_rows))
        o, c = self.m.U_OPEN, self.m.U_CLOSE
        self.assertTrue(all(f"*315/{o}RO{c}" in r["new_underlined"] for r in b_rows))     # RO is underlined
        self.assertTrue(all(r["doubt_marks_gained"] == ["RO"] for r in b_rows))
        grouped = [e["entry"] for e in self.cen["changes"] if e.get("group") == "sign 315"]
        self.assertEqual(sorted(grouped), ["HT 17", "HT 19", "HT 42 [+] 59", "HT 62 [+] 73", "HT 9", "KH 82"])
        for rec in ("HT17", "HT19", "HT42+59", "HT9a"):
            self.assertTrue(any("SA-*315" in v["alternative"] for v in self.layer[rec]["r710"]["open_variants"]))
        self.assertTrue(any("*315" in v["alternative"] for v in self.layer["HT49a"]["r710"]["open_variants"]))
        home = self.data["other_pages"]["homepage"]
        self.assertIn("49a.4", home["on_sign_315"][0])
        self.assertNotIn("73", home["on_sign_315"][0])                    # HT 73 .3 is not in Younger's list
        self.assertIn("(vols. 1 & 4) GORILA does not specifically cite that sign but draws it as if it were simply "
                      "sign A02 RO", home["on_sign_315"][1])             # volume 5 cites it; the older volumes draw RO
        marks = {e["entry"]: e.get("edition") for e in self.cen["changes"] if e.get("group") == "sign 315"}
        self.assertEqual(marks, {"HT 17": "partly", "HT 19": "partly", "HT 42 [+] 59": "partly", "HT 9": "partly",
                                 "HT 62 [+] 73": "partly", "KH 82": None})          # no page was read for KH 82
        for rec in ("HT154.", "HT9a", "HT17", "HT19", "HT42+59", "HT97b"):  # the six variants 'against Younger'
            self.assertTrue(any(v["status"] == "OPEN_EDITION_VS_YOUNGER"
                                for v in self.layer[rec]["r710"]["open_variants"]), rec)

    def test_doubt_marks(self):
        """The marks that a changed place loses or gains, and the three items where nothing else changed."""
        got = {(e["entry"], e["records"][0]): (e["doubt_marks_lost"], e["doubt_marks_gained"])
               for e in self.cen["changes"] if "doubt_marks_lost" in e}
        self.assertEqual(got, {
            ("HT 154", "HT154."): (["TI"], ["QIf"]), ("HT 17", "HT17"): ([], ["RO"]), ("HT 19", "HT19"): ([], ["RO"]),
            ("HT 42 [+] 59", "HT42+59"): ([], ["U"]), ("HT 9", "HT9a"): ([], ["RO"]),
            ("HT 62 [+] 73", "HT62+73"): ([], ["RO"]), ("HT 8", "HT8b"): ([], ["1"]),
            ("HT 97", "HT97b"): (["RA2", "SA"], ["*332 E"]), ("IO Za 2", "IOZa2"): ([], ["DA"]),
            ("KH 21", "KH21"): (["DU"], ["U"]), ("KH 8", "KH8"): ([], ["QA"]), ("KH 82", "KH82"): ([], ["RO"]),
            ("PH 9", "PH9b"): (["412"], []), ("ZA Zg 34", "ZAZg34"): (["60", "TELA"], [])})
        # HT 42[+]59 has two places with the record HT42+59: the dict above keeps the second (.7-8, U); the first
        both = [(e["doubt_marks_lost"], e["doubt_marks_gained"]) for e in self.cen["changes"]
                if e["entry"] == "HT 42 [+] 59" and "doubt_marks_lost" in e]
        self.assertEqual(both, [([], ["RO"]), ([], ["U"])])
        marks = self.data["doubt_marks"]
        self.assertEqual([r["entry"] for r in marks["HTtexts"]], ["HT 42 [+] 59"])
        self.assertEqual([r["entry"] for r in marks["misctexts"]], ["KH 34", "TEL Zb 1"])
        # no token of the layer carries a mark of doubt of its own: no combining dot below, no underline
        self.assertFalse(any("̣" in t or "̲" in t
                             for rec in self.layer.values() for t in rec["transliteratedWords"]))

    def test_commentary_and_the_log(self):
        cr = self.cen["commentary_readings"]
        self.assertEqual([(c["page"], c["entry"], c["has"], c["what"]) for c in cr],
                         [tuple(x) for x in self.m.COMMENTARY_READINGS])
        self.assertEqual([(c["entry"], c["hunks"]) for c in cr], [
            ("HT 8", 1), ("HT 11", 1), ("HT 93", 1), ("HT 93", 1), ("HT 93", 1), ("HT 95", 1), ("HT 97", 1),
            ("HT 123+124", 1), ("HT Wc 3004", 4), (self.m.SECTION_MARK + "HAGHIA TRIADA", 1), ("ARKH Zc 8", 1),
            ("GO Wc 1", 1), ("IO Za 10", 1), ("KE Zb 5", 1), ("KH 100", 1), ("KH 21", 1), ("KN Wb 33", 1),
            ("KN Wb 33", 1), ("KN Zb <27>", 1), ("PE Zb 7", 1), ("PH 12", 1), ("PH 13", 1), ("PH 2", 1), ("PH 2", 1),
            ("PH 6", 1), ("PH 22", 1), ("PH 9", 1), ("TEL Zb 1", 1), ("ZA Zg 34", 1)])
        # of the nine remarks that the form rule took for a line of transcription three bear on signs; KN Wb 33's
        # and PH 2's are covered by lines of the list above, KH 54's E carries a 'reading' of its own
        self.assertEqual([(e["entry"], e["records"]) for e in self.cen["changes"] if e.get("reading")],
                         [("KH 54", ["KH54"])])
        # the layer's variant at HT 42[+]59 .3 quotes GORILA I 81's apparatus in French
        self.assertTrue(any("Traces compatibles avec PA3 NU" in v["source"]
                            for v in self.layer["HT42+59"]["r710"]["open_variants"]))
        self.assertEqual(self.layer["KH54"]["transliteratedWords"][0], "CYP+E")
        self.assertIn("I-DA-PA₃-I-SA-RI", self.layer["PH6"]["transliteratedWords"])
        self.assertIn("KU[", self.layer["HT42+59"]["transliteratedWords"])
        # what the layer has at the places that the listed commentary bears on
        tok = {r: [t for t in self.layer[r]["transliteratedWords"] if t != "\n"]
               for r in ("HT93a", "GOWc1a", "KEZb5", "KH100", "PH2", "ARKHZc8", "HT115b", "TELZb1", "HT11b")}
        self.assertEqual(tok["HT93a"][2], "GRA+PA3")
        self.assertEqual(tok["GOWc1a"], ["A-SA-SU-MA-I-SE"])
        self.assertEqual(tok["KEZb5"], ["VIN+RA"])
        self.assertEqual(tok["KH100"][0], "*352-*306[")
        self.assertEqual(tok["PH2"][:3], ["A-SE-TU-*21F", "1", "RA-O-DI-KI"])
        self.assertEqual(tok["ARKHZc8"], ["*306-TA-JE"])
        self.assertIn("*306-TU-JA", tok["HT115b"])
        self.assertEqual(tok["TELZb1"], ["MU", "≈", "WA-TE", "≈", "NI"])
        self.assertEqual(tok["HT11b"][0], "]DE-NU")
        log = self.data["updates_log"]
        self.assertEqual(log["last_update_it_gives"], "30 April 2023")
        self.assertEqual([(e["date"], e["log"], e["census"]) for e in log["entries_after_the_capture_of_2019"]],
                         [tuple(x) for x in self.m.UPDATES_LOG])
        self.assertEqual(len(log["entries_after_the_capture_of_2019"]), 13)
        self.assertEqual(log["limits"], self.m.UPDATES_LIMITS)
        for f, d in self.m.UPDATES_LAST_DATES.items():
            self.assertEqual(self.data["page_dates"][f], d)

    def test_added_entries(self):
        add = self.data["added"]
        self.assertEqual(add["by_outcome"], {"CANDIDATE": 3, "CROSS_REFERENCE": 1, "LAYER_HAS_IT": 1, "MOVED": 2,
                                             "NOT_IN_CORPUS": 3, "NO_TEXT": 15, "RECORD_HAS_TEXT": 6})
        self.assertEqual((add["missing"], add["stale"], add["records_found_and_not_named"]), ([], [], []))
        for page, table in self.m.ADDED.items():              # the report's rows are the table's, text for text
            got = {r["entry"]: r for r in add["pages"][page]}
            self.assertEqual(sorted(got), sorted(table))
            for name, (outcome, recs, what, *rest) in table.items():
                self.assertEqual((got[name]["outcome"], got[name]["records"], got[name]["what"]),
                                 (outcome, list(recs), what), name)
                self.assertEqual(got[name].get("other_objects", {}), rest[0] if rest else {}, name)
        rows = {r["entry"]: r for p in add["pages"].values() for r in p}
        self.assertEqual(sorted(k for k, r in rows.items() if r["outcome"] == "CANDIDATE"),
                         ["LACH Za 1", "MA Zb 15", "PK Za 27"])
        self.assertEqual(sorted(k for k, r in rows.items() if r["outcome"] == "NOT_IN_CORPUS"),
                         ["KE Zb", "KN Zb 57", "SA Wc 1"])
        self.assertEqual({k: r["record_tokens"] for k, r in rows.items() if r["outcome"] == "RECORD_HAS_TEXT"},
                         {"DRA Zg 1": {"DRAZg1": ["DA-DU-*301["]}, "KN Zb, sherd <53>": {"KNZb56": ["RO-VIR+KA"]},
                          "KN Ze <56>": {"KNZe56": ["O-DA["]}, "PK Zb 26": {"PKZb26": ["TO-PA3-DI"]},
                          "POR Zf 2": {"PORZf2": ["TU-PI-TA"]}, "VRY Zb 2": {"VRYZb2": ["PO-SA"]}})
        # a record that the name finds and that is another object, or another document's name on a record
        self.assertEqual({k: sorted(r["other_objects"]) for k, r in rows.items() if "other_objects" in r},
                         {"ARKH Zb <10>": ["ARKHZc8"], "KN Zg 58": ["KNZg58"]})
        self.assertIn("ARKHZb<10>", self.layer["ARKHZc8"]["names"])
        self.assertEqual([t for t in self.layer["KNZg58"]["transliteratedWords"] if t.strip()], [])
        # the two records that their first editions and Younger agree against
        self.assertEqual([t for t in self.layer["LACHZa1"]["transliteratedWords"]],
                         ["MI", "\U00010101", "RI-DA-U", "\U00010101", "SE-JE"])
        self.assertEqual(self.layer["LACHZa1"]["words"][-1], "\U00010608\U00010755")      # SE and the fraction A 732
        self.assertEqual(sum(self.layer[r]["words"].count("\U00010755") for r in self.layer), 23)
        self.assertEqual([t for t in self.layer["PKZa27"]["transliteratedWords"] if t != "\n"],
                         ["JA-SA-SA-RA-ME", "U-NA-KA-NA-SI"])
        self.assertEqual(self.layer["MAZb15"]["transliteratedWords"], ["*405-VS-*906"])
        self.assertEqual(self.layer["INZb1"]["transliteratedWords"], ["NU-RO"])
        self.assertFalse(any("PO-ZU" in t for r in self.layer.values() for t in r["transliteratedWords"]))

    def test_the_copy(self):
        """The copy holds every line of Younger's transcription of 2019 but SKO Zc 1's two: of the 38 items that it
        lacks none is a table row, and two are lines of transcription by the form rule."""
        cop = self.data["copy"]
        self.assertEqual(cop["lacking_items"], {
            "items_looked_for": 6806, "lacking": 38, "table_rows": 0,
            "lines_of_transcription": [{"entry": "SKO Zc 1", "text": "fragment 1: ]vest. " + self.m.BULLET
                                        + " NA-TU-*301-NE["},
                                       {"entry": "SKO Zc 1", "text": "fragment 2: ]QA-KI-TI["}],
            "by_entry": {"Types of Supports": 1, self.m.SECTION_MARK + "HAGHIA TRIADA": 8, "HT 72": 1,
                         "HT Wa 1321": 1, "HT Zd 155, 156, 157": 1, "Notes to HT Zd 155-157:": 5, "HT Zg 163": 5,
                         self.m.SECTION_MARK + "KEA": 1, self.m.SECTION_MARK + "MOKHLOS": 1,
                         self.m.SECTION_MARK + "PSEIRA": 1, "SKO Zc 1": 2, self.m.SECTION_MARK + "SYME": 3,
                         self.m.SECTION_MARK + "THERA": 3, "ZO ZA 1": 5}})
        self.assertEqual(cop["counts"], {"HELD": 1075, "HELD_ON_ANOTHER_PAGE": 18, "NAME_LACKING": 1, "PART": 6,
                                         "SPLIT": 2})
        self.assertEqual(cop["entries"], 1102)
        self.assertEqual((cop["without_note"], cop["stale_notes"]), ([], []))
        # the notes that the report holds are the tables', text for text
        for r in cop["rows"]:
            self.assertEqual(r["note"], list(self.m.COPY_NOTES[r["entry"]]) if r["entry"] in self.m.COPY_NOTES
                             else None, r["entry"])
        for x in cop["lines_that_head_no_inscription"]:
            if x["status"] == "PART":
                self.assertEqual(x["note"], list(self.m.COPY_NOTES[x["line"]]))
        for s in cop["sections"]["lacking"]:
            self.assertEqual(s["note"], self.m.COPY_SECTION_NOTES[(s["page"], s["section"])])
        for k, v in cop["reverse"]["pages"].items():
            self.assertEqual(v["note"], list(self.m.REVERSE_NOTES[k]))
        need = {r["entry"]: r for r in cop["rows"] if r["status"] in ("PART", "NAME_LACKING", "NO_PAGE_HELD")}
        self.assertEqual({k: r["note"][0] for k, r in need.items()},
                         {"HT 72": "LACKS_REMARK", "HT Wa 1321": "LACKS_REMARK", "HT Zd 155, 156, 157": "LACKS_REMARK",
                          "HT Zf 163": "LACKS_NAME", "HT Zg 163": "PAGE_FURNITURE",
                          "SKO Zc 1": "LACKS_TRANSCRIPTION", "ZO ZA 1": "PAGE_FURNITURE"})
        self.assertEqual(need["SKO Zc 1"]["lacking"],
                         ["fragment1:]vest." + self.m.BULLET + "NA-TU-*301-NE[", "fragment2:]QA-KI-TI["])
        self.assertEqual((need["SKO Zc 1"]["items"], need["SKO Zc 1"]["items_lacking"]), (4, 2))
        self.assertEqual((need["HT Zf 163"]["status"], need["HT Zf 163"]["copy_page"],
                          need["HT Zf 163"]["name_held"]), ("NAME_LACKING", "HTZd155", False))
        self.assertEqual(self.layer["HTZf163"]["transliteratedWords"], ["DA"])
        self.assertEqual(sorted((r["entry"], r["copy_page"], r["other_page"]) for r in cop["rows"]
                                if r["status"] == "SPLIT"),
                         [("HT 116", "HT116", "16"), ("PH(?) 31", "PH(?)31", "2")])
        other = [(r["entry"], r["copy_page"]) for r in cop["rows"] if r["status"] == "HELD_ON_ANOTHER_PAGE"]
        self.assertEqual(len(other), 18)
        self.assertTrue(all(r["in_one_run"] for r in cop["rows"] if r["status"] == "HELD_ON_ANOTHER_PAGE"))
        self.assertEqual(sorted(x for x in other if x[0] in ("KN Wa 40", "THE Zb 5", "THE Zb 6", "MO Zb 3?")),
                         [("KN Wa 40", "KN49"), ("MO Zb 3?", "MOZb2?"), ("THE Zb 5", "THEZg5"), ("THE Zb 6", "THEZb5")])
        named = [(r["entry"], r["copy_page"]) for r in cop["rows"]
                 if r["status"] == "HELD_ON_ANOTHER_PAGE" and r["page_of_its_name"]]
        self.assertEqual(named, [("THE Zb 5", "THEZg5")])              # the page THE Zb 5 holds Younger's THE Zb 6
        self.assertEqual(self.layer["THEZb5"]["names"], ["THEZb5", "TEZ5", "THEZb6"])
        self.assertEqual(cop["held_and_not_in_one_run"],
                         {"a_part_twice": ["HT 31", "HT 103", "HT 123+124", "MA 10"], "another_order": ["KH Wc 2114"],
                          "otherwise": []})
        # thirteen entries have a part twice on their page; four of them in the middle of the entry (above)
        self.assertEqual([(x["entry"], x["copy_page"]) for x in cop["a_part_twice"]],
                         [("HT 8", "HT8"), ("HT 24", "HT24"), ("HT 31", "HT31"), ("HT 34", "HT34"), ("HT 103", "HT103"),
                          ("HT 123+124", "HT123+124"), ("HT We 1020", "HTWe1020"), ("AP Za 2", "APZa2"),
                          ("MA 10", "MA10"), ("PK 1", "PK1"), ("PK Za 8", "PKZa8"), ("PK Za 15", "PKZa15"),
                          ("ZA 21", "ZA21")])
        self.assertEqual((cop["copy_pages"], cop["copy_pages_with_distinct_text"]), (1694, 1094))
        lines = cop["lines_that_head_no_inscription"]
        self.assertEqual([(x["page"], x["line"], x["status"]) for x in lines], [
            ("HTtexts", "Types of Supports", "PART"), ("HTtexts", "Notes to HT Zd 155-157:", "PART"),
            ("misctexts", "Types of Supports", "HELD"), ("misctexts", "tablets", "HELD"),
            ("misctexts", "nodules", "HELD"), ("misctexts", "roundels", "HELD"), ("misctexts", "2", "HELD"),
            ("misctexts", "Problem: SUS+SI[ (b.4) and SUS+SI+RE (a.3)", "HELD")])
        self.assertEqual([(x["items_lacking"], x["note"][0]) for x in lines if x["status"] == "PART"],
                         [(1, "OTHER_BLOCK"), (5, "LACKS_REMARK")])
        sec = cop["sections"]
        self.assertEqual((sec["read"], sec["with_an_introduction"], sec["items_lacking"]), (53, 14, 17))
        self.assertEqual([(s["section"], s["items_lacking"], s["items"]) for s in sec["lacking"]],
                         [("HAGHIA TRIADA", 8, 9), ("KEA", 1, 1), ("MOKHLOS", 1, 1), ("PSEIRA", 1, 1), ("SYME", 3, 3),
                          ("THERA", 3, 3)])
        # R738's open variant holds the reading that the copy lacks
        self.assertTrue(any("QA-KI-TI" in v["alternative"] for v in self.layer["SKOZc1"]["r710"]["open_variants"]))

    def test_the_copy_the_other_way_round_and_its_rule(self):
        """What the copy holds that the captures of 2019 do not: a passage of the homepage on HT 85's page and the
        later heading of IO Zb 10. The <dt> elements that do not begin with bold text: 23 are on no page of the
        copy, and SKO Zc 1's two are the only lines of transcription among them."""
        rev = self.data["copy"]["reverse"]
        self.assertEqual((rev["items"], rev["in_the_captures_of_2019"], rev["in_two_pieces"],
                          rev["not_in_the_captures_of_2019"]), (8071, 8060, 1, 10))
        self.assertEqual({k: (len(v["items"]), v["in_the_last_state"], v["on_the_homepage"], v["note"][0])
                          for k, v in rev["pages"].items()},
                         {"HT85": (9, 0, 9, "HOMEPAGE"), "IOZb10": (1, 1, 0, "LATER_STATE")})
        self.assertEqual((rev["without_note"], rev["stale_notes"]), ([], []))
        # neither capture has both names of the entry, and the copy has a page for each
        self.assertEqual(rev["io_za_10_and_io_zb_10"], {"entries_2019": ["IO Za 10"], "entries_last": ["IO Zb 10"],
                                                        "copy_pages": ["IOZa10", "IOZb10"]})
        self.assertIn("IOZb10", self.layer)
        self.assertNotIn("IOZa10", self.layer)
        dt = self.data["copy"]["dt_elements"]
        self.assertEqual({p: (d["dt_elements"], d["begin_with_bold_text"], d["others"], d["others_empty"],
                              d["others_held"], len(d["others_on_no_page"])) for p, d in dt.items()},
                         {"HTtexts": (598, 586, 12, 3, 1, 8), "misctexts": (526, 507, 19, 2, 2, 15)})
        # one <dt> that begins with bold text lacks text in the copy: the notes on the graffiti of HT Zd 155-157
        self.assertEqual({p: [(x["text"][:23], x["items_on_no_page"]) for x in d["begin_with_bold_text_and_lack_text"]]
                          for p, d in dt.items()},
                         {"HTtexts": [("Notes to HT Zd 155-157:", 6)], "misctexts": []})
        self.assertEqual([x["text"] for d in dt.values() for x in d["others_on_no_page"] if x["transcription"]],
                         ["fragment 1: ]vest. " + self.m.BULLET + " NA-TU-*301-NE[", "fragment 2: ]QA-KI-TI["])

    def test_other_pages(self):
        """Younger's third page of texts has had one content since the capture of 2013-11-11, with I-DA-[ at IO Za
        2.2 and the name IO Zb 10; his homepage says how he cites sign 315."""
        other = self.data["other_pages"]
        rel = other["religious_texts"]
        self.assertEqual(rel["last_update_it_gives"], "12 October 2013")
        self.assertEqual(rel["row_IO_Za_2.2"], ["IO Za 2.2", "TA-NA-RA-TE-U-TI-NU", "I-DA-["])
        self.assertEqual(rel["doubt_marks_in_row_IO_Za_2.2"], [])            # 'with no mark of doubt'
        self.assertEqual(self.data["updates_log"]["sha256"], self.m.UPDATES_SHA256)
        self.assertEqual(rel["row_IO_Zb_10"], ["IO Zb 10", "]A-SA-SA-RA-ME"])
        self.assertEqual(rel["captures_with_content_since"],
                         {"first": "20131111225324", "last": "20230609165708", "captures": 41, "digests": 1,
                          "the_files_are_that_content": True})
        self.assertEqual(rel["sha256"], self.m.RELIGIOUS_SHA256)
        self.assertEqual(other["homepage"]["on_sign_315"], list(self.m.HOMEPAGE_315))
        self.assertEqual(self.layer["IOZa2"]["transliteratedWords"][-1], "I-DA-[?]")       # R737's step G7

    def test_del_freo_and_zurbach(self):
        dfz = self.data["del_freo"]
        self.assertEqual(dfz["problems"], [])
        self.assertEqual([{k: row[k] for k in d} for d, row in zip(self.m.DEL_FREO, dfz["rows"])], self.m.DEL_FREO)
        self.assertEqual(len(dfz["rows"]), len(self.m.DEL_FREO))
        self.assertEqual(dfz["doubtful_on_page_86_with_a_text_and_no_flag"],
                         ["ARGZg1", "ARMZg1", "DRAZg1", "TELZb1", "INZb1"])
        self.assertEqual(dfz["doubtful_by_younger_alone_with_a_text_and_no_flag"], ["KNZe56", "LACHZa1"])
        self.assertEqual(dfz["unpublished_by_younger_with_a_text"], ["PKZb26", "PORZf2", "VRYZb2"])
        self.assertEqual(sorted(dfz["not_a_status"]), ["MIL Zb 1"])
        # the scan for a status word finds every entry of the table but four, which are in it for page 86's own mark
        # (IN Zb 1) and for the name that the list uses (PK Zg 22, KN Wb 50, KN Wy 43), and one entry that states no
        # status; the scan for a word of renaming finds the four renames, HAR Zb 1, which is in the table for its
        # status and speaks of its name too, and one entry that is no rename
        table, scan = {d["entry"] for d in self.m.DEL_FREO}, set(dfz["entries_found_by_the_scan"])
        self.assertEqual((scan - table, table - scan),
                         ({"MIL Zb 1"}, {"IN Zb 1", "PK Zg 22", "KN Wb 50", "KN Wy 43"}))
        renamed = sorted(d["entry"] for d in self.m.DEL_FREO if d["status"] == "renamed")
        self.assertEqual(dfz["entries_found_by_the_scan_for_names"], sorted(renamed + ["HAR Zb 1", "KN Zg no no."]))
        self.assertEqual(next(d["status"] for d in self.m.DEL_FREO if d["entry"] == "HAR Zb 1"), "doubtful")
        self.assertEqual(sorted(dfz["not_a_rename"]), ["KN Zg no no."])
        # KN Wb 50: the last state names the list's KN Wa 50, as R734's flag concluded
        self.assertTrue(any(f.startswith("duplicate_record") and "KN Wa 50" in f
                            for f in self.layer["KNWb50"]["r710"]["flags"]))
        flags = {d["record"]: d["record_flags"] for d in dfz["rows"] if d["record"]}
        self.assertEqual({k: v for k, v in flags.items() if v},
                         {"CRZg3": ["attribution_disputed"], "KN49": ["divider_or_unread_sign"],
                          "KNWb50": ["duplicate_record"], "KNWc43": ["bracket_token_undetermined"],
                          "MIZb3": ["attribution_disputed"]})
        for d in dfz["rows"]:
            if d["record"]:
                now = [f.split(":")[0] for f in (self.layer[d["record"]].get("r710") or {}).get("flags", [])]
                self.assertEqual(now, d["record_flags"], d["entry"])

    def test_the_pull_request(self):
        pr = self.data["pull_request"]
        self.assertEqual((pr["head"], pr["commits"], pr["base"]), ("df5ad1f", 26, "9c81beb"))
        self.assertEqual((pr["records_changed"], pr["records_changed_in_transliteration"]), (178, 163))
        self.assertEqual(len(pr["named_records"]), 60)
        self.assertEqual(pr["named_and_changed"], ["HT123+124b", "HT17", "HT33", "HT38", "HT42+59", "HT62+73", "HT93a",
                                                   "HT95b", "IOZa16", "IOZa2", "KH94", "KNWc43", "PEZg6", "PSZa2",
                                                   "SAMWa1"])
        self.assertEqual(len(pr["named_with_something_to_record"]), 38)
        self.assertEqual(pr["named_with_something_to_record_and_changed"],
                         ["HT123+124b", "HT17", "HT33", "HT42+59", "HT62+73", "HT93a", "IOZa2", "KH94", "PEZg6",
                          "SAMWa1"])
        by = {x["record"]: x for x in pr["named_records"]}
        for rec in ("HT154.", "HT97b", "HT8b", "KH21", "PKZa27", "LACHZa1", "PH9a", "PH9b", "PH22a", "ZAZg34"):
            self.assertFalse(by[rec]["pull_request_changes_it"], rec)
        # of the candidates' fifteen records the pull request changes two, and neither at the candidate's place
        cand = [r for e in self.m.CHANGES if e["outcome"] == self.m.CAND for r in e["records"]]
        cand += [r for table in self.m.ADDED.values() for row in table.values() if row[0] == "CANDIDATE"
                 for r in row[1]]
        self.assertEqual(pr["candidates_records"], cand)
        self.assertEqual(len(cand), 15)
        self.assertEqual(pr["candidates_records_changed"],
                         [r for r in cand if by[r]["pull_request_changes_it"]])
        self.assertEqual(pr["candidates_records_changed"], ["HT62+73", "PEZg6"])
        self.assertEqual(pr["candidates_places"],
                         {"HT62+73": {"tokens_of_the_place": ["SA-RO-QE"], "in_the_base": True, "in_the_build": True,
                                      "glyphs_and_gloss_the_same": True},
                          "PEZg6": {"tokens_of_the_place": ["TA-NA-MA-JE", "\n", "\u2014"], "in_the_base": True,
                                    "in_the_build": True, "glyphs_and_gloss_the_same": True}})
        self.assertEqual([t for t in by["PEZg6"]["build_tokens"]], ["I-NA-[?]-TE", "\u2014", "TA-NA-MA-JE", "\u2014"])
        self.assertIn("SA-RO-QE", by["HT62+73"]["build_tokens"])
        self.assertIn("JA-SA", by["SAMWa1"]["build_tokens"])          # the build keeps the seal's text as a token
        self.assertNotIn("JA-SA", self.layer["SAMWa1"]["transliteratedWords"])

    def test_the_leads_that_the_layer_shows(self):
        """What NOTES 'leads' says of the records' metadata and of HT 34 .5, as far as the layer alone can show it.
        (That KH 21's link opens the page before its own was seen in the PDF, which is not in the repository; the
        test pins the link.)"""
        self.assertEqual({r: self.layer[r]["site"] for r in ("ARGZg1", "ARKHZc8", "LACHZa1")},
                         {"ARGZg1": "Arkhalkhori", "ARKHZc8": "Arkhalkhori", "LACHZa1": "Larani"})
        self.assertEqual(self.layer["KH21"]["imageRightsURL"], "papers/GORILA-Vol3.pdf#page=78")
        self.assertIn("MI+JA+I", self.layer["HT34"]["transliteratedWords"])
        self.assertNotIn("MI+JA+RU", self.layer["HT34"]["transliteratedWords"])
        self.assertEqual(self.layer["THEZb5"]["names"], ["THEZb5", "TEZ5", "THEZb6"])
        self.assertTrue(any("PE Wy 5 has no source" in f for f in self.layer["PEWy5"]["r710"]["flags"]))

    def test_no_long_quotation_of_younger(self):
        """The report quotes Younger's rows and lines of transcription, not his commentary: no quoted item is long,
        and of what the copy lacks or holds beside his pages only the first sixty characters of an item are kept."""
        rows = self.cen["rows"]
        self.assertLess(max(len(r["old"]) for r in rows), 130)
        self.assertLess(max(len(r["new"]) for r in rows), 130)
        cop = self.data["copy"]
        self.assertLessEqual(max(len(x) for r in cop["rows"] for x in r.get("lacking", [])), 60)
        self.assertLessEqual(max(len(x["text"]) for v in cop["reverse"]["pages"].values() for x in v["items"]), 60)
        self.assertLessEqual(max(len(x["text"]) for d in cop["dt_elements"].values() for x in d["others_on_no_page"]),
                             70)
        self.assertLessEqual(max(len(x["text"]) for x in cop["lacking_items"]["lines_of_transcription"]), 60)
        self.assertNotIn("old", self.cen["pages"]["HTtexts"]["changed_entries"][0])      # commentary is counted only

    def test_results_file(self):
        text = RESULTS.read_bytes().decode("utf-8").replace("\r\n", "\n")
        self.assertEqual(text, self.m.results_text(self.data))
        self.assertIn("places by outcome: CANDIDATE 11, FLAG 2, LAYER_HAS_IT 3, LEAD 2", text)
        self.assertIn("LACKS_TRANSCRIPTION", text)


class Live(unittest.TestCase):
    def test_the_round_runs_again_to_the_same_report(self):
        m = _load("r739_census_live_test", "analysis/r739_younger_later_pages_census.py")
        missing = m.inputs_missing()
        if missing:
            self.skipTest("needs, and does not find: " + "; ".join(missing))
        report = m.run()
        self.assertEqual((json.dumps(report, ensure_ascii=False, indent=1) + "\n").encode("utf-8"),
                         REPORT.read_bytes().replace(b"\r\n", b"\n"))


if __name__ == "__main__":
    unittest.main()
