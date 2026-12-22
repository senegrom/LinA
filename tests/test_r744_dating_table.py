"""R744: the dating table for the documents of account (analysis/r744_dating_table.py, reports/r744/dating.tsv). The
checks read the committed table and the layer; with Younger's pages at hand (env LINA_R736_INPUTS) one more rebuilds
the table and compares it. They hold: the rule for periods and for find spots on made-up heads (a period with and
without a doubt mark, a sub-phase set apart from the numeral, a head that names two periods, words that look like a
period and are none, a find spot only where a comma stands directly before the period); the order head, statement over
the section, layer's field; the check of the statements over the sections on made-up sections; the rule for a record's
entry on made-up entries (the longest name wins: HT 154ja under HT 154J and not under HT 154; the two states of a
joined tablet under the join's entry and none under a cross-reference); the table's counts as the registration states
them; that the records of one document have one period and one find spot; seventeen records as the lead read them in
the page (typed here, not derived); and that the results file states the table's hash and counts.

Since R746 (step G13) the current corpus is no longer the layer that the table was built on. The script is pinned by
R744's registration and is not changed: it pins that layer by its hash and stops on any other, and the committed
table stands. The checks here read R743's layer rebuilt in memory (R710's build(with_r746=False)), held to the hash
that the script pins; one check holds that the script stops on the layer on disk before it writes anything."""
import collections
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "reports" / "r744" / "dating.tsv"
RESULTS = ROOT / "analysis" / "r744_dating_table_results.txt"
TABLE_SHA256 = "8963da64c1f853dcef9539c88201f9e048d6ce65e416877f448a4ce0c386c29f"   # the table's text (LF)

# record: (period, doubted, source, find spot), as the lead read the entry's head or its section in Younger's page
READ_IN_THE_PAGE = {
    "PH8a": ("MMII", False, "head", "Vano 25"),
    "PH10": ("MMII", False, "head", "Vano 25"),
    "PH25": ("MMII", False, "head", "between Vani LIII & LV"),
    "MA6a": ("MMIII", False, "head", "Palace room III 8"),
    "KN1a": ("MMIIIB", False, "head", "Temple Repository"),
    "KN28a": ("MMIIIB", True, "head", "Corridor by SE Insula"),
    "KN49": ("MMIIA", False, "head", "South-West House"),
    "KH5": ("LMIB", False, "head", ""),
    "KH94": ("LMIIIC", False, "head", ""),
    "KH1": ("LMIB", True, "section statement", ""),
    "ZA13": ("LMIB", False, "section statement", ""),
    "HT1": ("LMIB", False, "section statement", ""),
    "THEtab.4": ("LMIA", False, "head", "Akrotiri D18"),
    "PK1": ("LMI", False, "head", "House beta, room thirteen"),
    "MI2": ("LBI", False, "head", ""),
    "PE1": ("", False, "none", ""),
    "PH1a": ("", False, "none", ""),
}


def load(name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def r743_layer(sha256: str) -> dict:
    """R743's layer, the layer that the table was built on, rebuilt in memory by R710's build(with_r746=False) and
    held to the hash that R744's scripts pin (since R746 the layer on disk has step G13 and is another)."""
    layer = load("r710_current_corpus").build(with_r746=False)[1]
    text = json.dumps(layer, ensure_ascii=False, indent=0) + "\n"
    if hashlib.sha256(text.encode("utf-8")).hexdigest() != sha256:
        raise AssertionError("R710's build(with_r746=False) is not the layer that R744's scripts pin")
    return json.loads(text)


class DatingTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load("r744_dating_table")
        cls.rows = cls.mod.read_table(TABLE)
        cls.layer = r743_layer(cls.mod.LAYER_SHA256)

    def test_the_script_stops_on_the_layer_on_disk(self):
        """Since R746 the layer on disk is not the layer that the script pins: main() stops before it reads a page
        or writes the table (without Younger's pages it stops earlier still, with its other message), and the
        committed table is the pinned text still. The layer on disk is held against the pin BEFORE main() is
        called: on the pinned layer the script would run and write."""
        m = self.mod
        self.assertEqual(hashlib.sha256((json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n").encode(
            "utf-8")).hexdigest(), m.LAYER_SHA256)                         # what the checks here read
        self.assertNotEqual(m.sha256(m.LAYER), m.LAYER_SHA256)            # the layer on disk has moved on ...
        before = (TABLE.read_bytes(), RESULTS.read_bytes())
        with self.assertRaises(SystemExit) as cm:                         # ... so nothing is built or written
            m.main()
        pages = load("r736_younger_bullets_census").PAGES                 # which of the two stops it must be
        self.assertEqual(str(cm.exception),
                         "the current corpus is not the layer that this table was built on"
                         if (pages / "misctexts_wayback_2023_last.html").is_file() else
                         "Younger's pages are not at hand (env LINA_R736_INPUTS): the committed table stands")
        self.assertEqual((TABLE.read_bytes(), RESULTS.read_bytes()), before)
        src = (ROOT / "analysis" / "r744_dating_table.py").read_text(encoding="utf-8")
        stop = src.index("if sha256(LAYER) != LAYER_SHA256:")
        self.assertLess(stop, src.index("built = build(pages, layer)"))
        self.assertLess(stop, src.index("OUT_TSV.write_text("))

    def test_periods_in_a_head(self):
        p = self.mod.periods_in
        self.assertEqual([x[:2] + x[3:] for x in p("(GORILA I: 296-7; Vano 25, MM II context)")],
                         [("MMII", False, "Vano 25")])
        self.assertEqual([x[:2] + x[3:] for x in p("(Temple Repository, MM III B context)")],
                         [("MMIIIB", False, "Temple Repository")])
        self.assertEqual([x[:2] + x[3:] for x in p("(Corridor by SE Insula, MM IIIB? PM I 574 fig. 418)")],
                         [("MMIIIB", True, "Corridor by SE Insula")])     # the doubt mark; 'PM I' is a book
        self.assertEqual([x[:2] for x in p("(Corridor by SE Insula, MM III B? PM I 574)")], [("MMIIIB", True)])
        self.assertEqual([x[:2] + x[3:] for x in p("(House beta, room thirteen, LM I context)")],
                         [("LMI", False, "House beta, room thirteen")])
        self.assertEqual([x[:2] + x[3:] for x in p("(Palace XVI A[?], LM IB context) ZA Scribe 2?")],
                         [("LMIB", False, "Palace XVI A[?]")])
        # no comma directly before the period: no find spot (a citation is none)
        self.assertEqual([x[:2] + x[3:] for x in p("(Hallager, Vlasakis & Markoulakis 1991: 36-37 [LM IIIC disturbed")],
                         [("LMIIIC", False, "")])
        self.assertEqual([x[:2] + x[3:] for x in p("(KH MUS.) (GORILA III: 25) (LM IB context)")],
                         [("LMIB", False, "")])
        self.assertEqual([x[:2] + x[3:] for x in p("(Area N; found with KE Wc 2 and Zb 4; MM III context)")],
                         [("MMIII", False, "")])
        self.assertEqual([x[:2] for x in p("[LM IIIA context]; Del Freo")], [("LMIIIA", False)])
        self.assertEqual([x[:2] for x in p("(South-West House, MM IIA; the inscription")], [("MMIIA", False)])
        self.assertEqual([x[:2] for x in p("London 2007) (LB I")], [("LBI", False)])
        self.assertEqual(p("(GORILA III: 2-5) (HM 1673), page tablet, provenience unknown"), [])
        self.assertEqual([x[0] for x in p("LM I Building 4")], ["LMI"])           # a capital B that begins a word
        got = p("x" * 60 + " MM II context")
        self.assertLessEqual(len(got[0][2]), self.mod.QUOTE_BEFORE + len("MM II"))

    def test_period_of_a_record(self):
        f = self.mod.period_of
        got = f("(Vano 25, MM II context)", "misctexts", "PHAISTOS", "")
        self.assertEqual((got["period"], got["source"], got["find_spot"]), ("MMII", "head", "Vano 25"))
        # the head goes before the statement over the section and before the layer's field
        self.assertEqual(f("[LM IIIA context]", "misctexts", "KHANIA", "LMIB")["period"], "LMIIIA")
        ht = f("Villa, magazine 59", "HTtexts", "HAGHIA TRIADA", "")
        self.assertEqual((ht["period"], ht["doubted"], ht["source"], ht["quote"]),
                         ("LMIB", False, "section statement", "LM IB context"))
        kh = f(", page? tablet (KH MUS.) (GORILA III: 23)", "misctexts", "KHANIA", "")
        self.assertEqual((kh["period"], kh["doubted"], kh["source"]), ("LMIB", True, "section statement"))
        za = f(", page tablet (HM 1625), provenience unknown", "misctexts", "ZAKROS", "")
        self.assertEqual((za["period"], za["doubted"], za["source"]), ("LMIB", False, "section statement"))
        # a section without a statement: the layer's field, then none; the HT page's name alone is not enough
        self.assertEqual((f("context unknown", "misctexts", "PHAISTOS", "MMIII")["period"],
                          f("context unknown", "misctexts", "PHAISTOS", "MMIII")["source"]), ("MMIII", "layer"))
        self.assertEqual(f("context unknown", "misctexts", "PHAISTOS", "")["source"], "none")
        self.assertEqual(f("x", "misctexts", "HAGHIA TRIADA", "")["source"], "none")
        two = f("(MM II context; reused in LM IB)", "misctexts", "KHANIA", "LMIB")
        self.assertEqual((two["period"], two["source"]), ("", "head names several"))
        self.assertTrue(f("(MM IIIB? context, MM IIIB elsewhere)", "misctexts", "KNOSSOS", "")["doubted"])

    def test_statements_over_the_sections(self):
        m = self.mod
        over = {("HTtexts", "HAGHIA TRIADA"): "HAGHIA TRIADA LM IB context Schoep 2002, 179: according to",
                ("misctexts", "ZAKROS"): "ZAKROS LM IB context.",
                ("misctexts", "KHANIA"): "KHANIA The documents here all come from presumed LM IB contexts.",
                ("misctexts", "MOKHLOS"): "MOKHLOS the pottery from the LM I houses of Block C",
                ("misctexts", "KNOSSOS"): "KNOSSOS Owens 1993c sees the four mason marks"}
        self.assertEqual(m.check_statements(over, "last"),
                         [("HTtexts", "HAGHIA TRIADA"), ("misctexts", "KHANIA"), ("misctexts", "MOKHLOS"),
                          ("misctexts", "ZAKROS")])
        with self.assertRaises(SystemExit):                 # another section begins to name a period
            m.check_statements({**over, ("misctexts", "PHAISTOS"): "PHAISTOS MM II context."}, "last")
        with self.assertRaises(SystemExit):                 # a statement has gone
            m.check_statements({k: v for k, v in over.items() if k != ("misctexts", "ZAKROS")}, "last")
        with self.assertRaises(SystemExit):                 # a statement reads otherwise
            m.check_statements({**over, ("misctexts", "ZAKROS"): "ZAKROS LM IB contexts, mostly."}, "last")
        with self.assertRaises(SystemExit):                 # the older wording of Khania's is not the last state's
            m.check_statements(over, "2019")
        self.assertEqual(set(m.STATEMENTS), {("HTtexts", "HAGHIA TRIADA"), ("misctexts", "ZAKROS"),
                                             ("misctexts", "KHANIA")})
        self.assertEqual([v[2:] for v in m.STATEMENTS.values()], [("LMIB", False), ("LMIB", False), ("LMIB", True)])

    def test_entry_of_a_record(self):
        e = [("HTtexts", "HAGHIA TRIADA", "HT 154", "h0"), ("HTtexts", "HAGHIA TRIADA", "HT 154A", "h1"),
             ("HTtexts", "HAGHIA TRIADA", "HT 154J", "h2"), ("misctexts", "PHAISTOS", "PH 8", "h3"),
             ("misctexts", "PHAISTOS", "PH 10", "h4"), ("misctexts", "THERA", "THE tablet 4", "h5"),
             ("misctexts", "KHANIA", "KH 79+89", "h6"), ("misctexts", "KHANIA", "KH 89", ": see KH 79"),
             ("HTtexts", "HAGHIA TRIADA", "HT 42 [+] 59", "h8"), ("HTtexts", "HAGHIA TRIADA", "HT 123+124", "h9")]
        names = ["HT154a", "HT154ja", "HT154jb", "HT154.", "PH8a", "PH8b", "PH10", "PH100", "THEtab.4", "KH79",
                 "KH79+89", "HT42+59", "HT123+124a", "HT123+124b"]
        got = self.mod.entry_of(e, names, {"HT154.": "HT 154", "THEtab.4": "THE tablet 4"})
        self.assertEqual(got, {"HT154a": 1, "HT154ja": 2, "HT154jb": 2, "HT154.": 0, "PH8a": 3, "PH8b": 3, "PH10": 4,
                               "THEtab.4": 5, "KH79": 6, "KH79+89": 6, "HT42+59": 8, "HT123+124a": 9,
                               "HT123+124b": 9})             # PH100 is no side of PH 10; nothing stands under 'KH 89'
        with self.assertRaises(SystemExit):
            self.mod.entry_of(e, names, {"PH100": "PH 1000"})
        self.assertNotIn("KH79", self.mod.entry_of(e, names, {"KH79": None}))

    def test_the_table(self):
        rows = self.rows
        if TABLE_SHA256:
            self.assertEqual(self.mod.text_sha(TABLE), TABLE_SHA256)
        population = sorted(n for n, v in self.layer.items()
                            if isinstance(v, dict) and (v.get("support") or "").strip() in self.mod.ACCOUNT)
        self.assertEqual([r["record"] for r in rows], population)
        self.assertEqual(len(rows), 460)
        for r in rows:
            rec = self.layer[r["record"]]
            self.assertEqual((r["site"], r["support"], r["layer_context"]),
                             ((rec.get("site") or "").strip(), (rec.get("support") or "").strip(),
                              (rec.get("context") or "").strip()))
            self.assertEqual(r["document"], r["entry"] or r["record"])
            self.assertEqual(bool(r["period"]), r["source"] in ("head", "section statement", "layer"))
            self.assertTrue(r["source"] == "head" or not r["find_spot"])
        per_doc = collections.defaultdict(set)
        for r in rows:
            per_doc[r["document"]].add((r["period"], r["doubted"], r["site"], r["find_spot"]))
        self.assertEqual(len(per_doc), 351)
        self.assertTrue(all(len(v) == 1 for v in per_doc.values()))
        self.assertEqual(collections.Counter(r["source"] for r in rows),
                         {"head": 192, "section statement": 237, "none": 31})
        self.assertEqual(collections.Counter(r["site"] for r in rows if r["source"] == "section statement"),
                         {"Haghia Triada": 205, "Zakros": 21, "Khania": 11})
        periods = collections.Counter(r["period"] + ("?" if r["doubted"] else "") for r in rows)
        self.assertEqual(periods, {"LMIB": 348, "LMIB?": 11, "": 31, "MMII": 35, "MMIII": 20, "LMIA": 3, "MMIIIB?": 3,
                                   "LMIIIA": 2, "MMIIIB": 2, "LBI": 1, "LMI": 1, "LMII": 1, "LMIIIC": 1, "MMIIA": 1})
        filled = collections.Counter(r["period"] for r in rows if r["period"] and not r["layer_context"])
        self.assertEqual(sum(filled.values()), 119)
        self.assertEqual(filled, {"MMII": 26, "MMIII": 18, "MMIIIB": 5, "MMIIA": 1, "LMIA": 3, "LMIB": 64, "LMII": 1,
                                  "LMIIIC": 1})
        both = [r for r in rows if r["period"] and r["layer_context"]]
        self.assertEqual(len(both), 310)
        self.assertTrue(all(r["period"] == r["layer_context"] for r in both))
        self.assertEqual(sorted(r["record"] for r in rows if not r["entry"]),
                         ["KH103", "KH104", "KH105", "KNsceau", "PH54", "ZO1"])
        by = {r["record"]: r for r in rows}
        for rec, entry in self.mod.EXTRA_PAIRS.items():
            self.assertEqual(by[rec]["entry"], entry)
        self.assertEqual(len(self.mod.EXTRA_PAIRS), 13)
        self.assertEqual((by["KH79"]["document"], by["KH79+89"]["document"]), ("KH 79+89", "KH 79+89"))
        statement = [r for r in rows if r["source"] == "section statement"]
        self.assertEqual({(r["site"], r["period"], r["doubted"], r["quote"]) for r in statement},
                         {("Haghia Triada", "LMIB", False, "LM IB context"),
                          ("Zakros", "LMIB", False, "LM IB context."),
                          ("Khania", "LMIB", True, "The documents here all come from presumed LM IB contexts.")})
        # the two sections whose lines name a period and are not read hold no record of the table
        self.assertFalse([r["record"] for r in rows if r["site"].startswith(("Mokh", "Samothrace"))])
        self.assertTrue(all(len(r["quote"]) <= self.mod.QUOTE_BEFORE + 12 for r in rows if r["source"] == "head"))
        self.assertTrue(all(r["quote"] == "" for r in rows if r["source"] == "none"))
        self.assertEqual(collections.Counter(r["site"] for r in rows if not r["period"]),
                         {"Phaistos": 8, "Knossos": 7, "Khania": 3, "Thera": 3, "Tylissos": 3, "Petras": 2, "Kea": 1,
                          "Palaikastro": 1, "Papourou": 1, "Pyrgos": 1, "Zominthos": 1})

    def test_records_as_read_in_the_page(self):
        by = {r["record"]: r for r in self.rows}
        for rec, want in READ_IN_THE_PAGE.items():
            r = by[rec]
            self.assertEqual((r["period"], r["doubted"], r["source"], r["find_spot"]), want, rec)

    def test_results_text(self):
        text = RESULTS.read_text(encoding="utf-8")
        self.assertIn(f"dating.tsv sha256 {self.mod.text_sha(TABLE)}", text)
        self.assertIn("records on the supports of ACCOUNT: 460, in 351 documents", text)
        self.assertIn("records that the table dates and the layer's field does not: 119", text)
        self.assertIn("one in the layer's field: 310; the two differ in 0", text)
        self.assertIn("the statements over a section, by site: Haghia Triada 205, Khania 11, Zakros 21", text)

    def test_rebuilt_from_the_pages(self):
        r736 = load("r736_younger_bullets_census")
        if not (r736.PAGES / "misctexts_wayback_2023_last.html").is_file():
            self.skipTest("Younger's pages are not at hand (env LINA_R736_INPUTS)")
        built = self.mod.build(r736.PAGES, self.layer)
        chk = self.mod.checks(built)
        self.assertEqual(self.mod.tsv_text(built["rows"]), TABLE.read_text(encoding="utf-8"))
        self.assertEqual(chk["head_against_layer"], [])
        self.assertEqual([x[0] for x in chk["last_against_2019"]], ["KN49"])
        self.assertEqual(built["sections_naming_a_period"]["last"],
                         [("HTtexts", "HAGHIA TRIADA"), ("misctexts", "KHANIA"), ("misctexts", "MOKHLOS"),
                          ("misctexts", "SAMOTHRACE"), ("misctexts", "ZAKROS")])


if __name__ == "__main__":
    unittest.main()
