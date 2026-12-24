"""R749: the reader of Younger's page, the join and the counts by hand; the committed output against the rules and,
where the page is at hand, against a fresh run (analysis/r749_seals_of_the_nodules.py)."""
import collections
import hashlib
import importlib.util
import itertools
import json
import os
import random
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r749_seals_of_the_nodules.py"
REPORT = ROOT / "reports" / "r749" / "seals_of_the_nodules.json"
RESULTS = ROOT / "analysis" / "r749_seals_of_the_nodules_results.txt"
LAYER = ROOT / "data" / "corpus_current" / "linear_a_current.json"

SEAL_A = "<BR>b: seal impression: AT 125 (= CMS II, 6 no. 11: man in kilt)"
PAGE = f"""<DT><B>HT Wa 1001</B> (HMs 442.60) (GORILA II: 4)<DD>DA-KA {SEAL_A}
<DT><B>HT Wa 1002-1004</B> (HMs 442.61-63) KU {SEAL_A}
<DT><B>HT Wa 1005</B> (Pigorini 7) KU<BR>b: seal impression (Hallager): AT 9 (= CMS II, 6 no. 11: man in kilt)
<DT><B>HT Wa 1006</B> (HMs Ab) KU
<DT><B>HT Wa 1007</B> (HMs 443.1) KA<BR>seal impressions: AT 9 (= CMS II, 6 no. 45: lion; cf. AT 125)
<DT><B>HT Wa 1008</B> (HMs 443.2) KA<BR>seal impression: AT 9 (= CMS II, 6 no. 45: lion)
<DT><B>HT We 1009</B> (HMs 443.3) KA<BR>supra sigillum: AT 9 (= CMS II, 6 no. 45: lion)
<DT><B>HT Wa 1010-1011</B> (HMs 443.4-5) Illegible<BR>seal impression: AT 9 (= CMS II, 6 no. 45: lion)
""".encode("cp1252")


def word(*texts):
    return {"transliteratedWords": list(texts)}


class Seals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r749_seals", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.report = json.loads(REPORT.read_text(encoding="utf-8")) if REPORT.exists() else None

    def rows(self):
        layer = {"HTWa1001": word("DA-KA"), "HTWa1002": word("KU"), "HTWa1003": word("KU", "\n", "KA"),
                 "HTWa1005": word("KU"), "HTWa1006": word("KU"), "HTWa1007": word("KA"), "HTWa1008": word("KA"),
                 "HTWa1009": word("KA"), "HTWa1010": word(self.m.LOST), "HTWa1011": word(), "HTWc3001": word("KU"),
                 "HTWa1001bis": word("KA"), "HT1": word("KU-RO")}
        return self.m.join(self.m.read_page(PAGE), layer)

    def test_the_page_is_read_entry_by_entry(self):
        self.assertEqual(self.m.read_page(PAGE), [
            ((1001,), "442", "125", "11"), ((1002, 1003, 1004), "442", "125", "11"), ((1005,), None, "9", "11"),
            ((1006,), None, None, None), ((1007,), "443", "9", "45"), ((1008,), "443", "9", "45"),
            ((1010, 1011), "443", "9", "45")])

    def test_two_seals_in_one_entry_stop_the_script(self):
        with self.assertRaises(ValueError):
            self.m.read_page(PAGE + f"<DT><B>HT Wa 1009</B> KU {SEAL_A} {SEAL_A.replace('125', '13')}".encode("cp1252"))

    def test_an_entry_that_describes_another_seal(self):
        self.assertEqual(self.m.odd_entries(self.m.read_page(PAGE)),
                         [{"HT Wa": [1005], "seal": "9", "described as CMS II, 6 no.": "11", "the seal's own": "45"}])

    def test_the_join_by_hand(self):
        rows, left = self.rows()
        self.assertEqual(rows, [(1001, 0, "DA-KA", "125"), (1002, 1, "KU", "125"), (1003, 1, "KU KA", "125"),
                                (1005, 2, "KU", "9"), (1007, 4, "KA", "9"), (1008, 5, "KA", "9")])
        self.assertEqual(left, {"nodules in the corpus": 11, "with more than a number in their name": ["1001bis"],
                                "not under HT Wa on the page": [1009],
                                "without a seal on the page": [1006], "without a readable text": [1010, 1011]})
        self.assertEqual(self.m.table(rows)["KU"], {"125": 1, "9": 1})

    def test_one_nodule_for_each_text_of_an_entry(self):
        rows = [(1, 0, "KU", "a"), (2, 0, "KU", "a"), (3, 0, "KA", "a"), (4, 1, "KU", "a")]
        self.assertEqual(sorted(self.m.one_of_each(rows)), [(1, 0, "KU", "a"), (3, 0, "KA", "a"), (4, 1, "KU", "a")])

    def test_equal_numbers_by_hand(self):
        rng = random.Random(1)
        self.assertEqual(self.m.as_few({"a": 9}, 4, 1, rng, 50), {"mean seals": 1, "as few": 1.0})
        self.assertEqual(self.m.as_few({"a": 1, "b": 1}, 2, 1, rng, 50), {"mean seals": 2, "as few": 0.0})
        self.assertIsNone(self.m.as_few({"a": 1, "b": 1}, 3, 1, rng, 50))
        got = self.m.as_few({"a": 2, "b": 2}, 2, 1, rng, 20000)                   # one seal in 2 of 6 pairs
        self.assertAlmostEqual(got["as few"], 1 / 3, delta=0.02)
        self.assertAlmostEqual(got["mean seals"], 5 / 3, delta=0.02)

    def test_the_owner_by_hand(self):
        both = [("KU", "a")] * 7 + [("KA", "a")] * 4 + [("KU", "b"), ("RO", "c")]
        got = self.m.owner([(i, i, t, s) for i, (t, s) in enumerate(both)])
        self.assertEqual((got["seals"], got["nodules"], got["not the commonest text of their seal"]), (3, 13, 4))
        self.assertEqual((got["commonest seal"], got["its texts"]), ("a", {"KU": 7, "KA": 4}))
        self.assertEqual(got["seals with ten nodules or more"],
                         {"a": {"nodules": 11, "texts": 2, "commonest": ["KU", 7]}})

    def test_information_and_overlap_by_hand(self):
        self.assertAlmostEqual(self.m.information([("x", 1), ("x", 2), ("y", 1), ("y", 2)]), 0)
        self.assertAlmostEqual(self.m.information([("x", 1), ("y", 2)] * 3), 1)
        self.assertAlmostEqual(self.m.overlap({"a": 3, "b": 1}, {"a": 1, "c": 1}), 0.5)

    def test_together_sees_a_link_and_none(self):
        linked = [(i, i, "KU" if i % 2 else "KA", "a" if i % 2 else "b") for i in range(40)]
        self.assertLess(self.m.together(linked, random.Random(2), 200)["p"], 0.01)
        free = [(i, i, "KU" if i % 2 else "KA", "a" if i % 4 < 2 else "b") for i in range(40)]
        self.assertGreater(self.m.together(free, random.Random(2), 200)["p"], 0.5)

    def test_the_committed_report_against_the_rules(self):
        r = self.report
        self.assertEqual(r["corpus_sha256"], hashlib.sha256(LAYER.read_bytes()).hexdigest())
        self.assertEqual(sum(sum(c.values()) for c in r["table"].values()), r["nodules with text and seal"])
        self.assertEqual(r["left out"]["nodules in the corpus"], r["nodules with text and seal"]
                         + sum(len(x) for x in r["left out"].values() if isinstance(x, list)))
        self.assertFalse(any(self.m.LOST == t or not t for t in r["table"]))
        words = max(len(r["table"][w]) for w in self.m.WORDS)
        self.assertEqual(r["P2"]["line"], 5 * words)
        for s in self.m.SIGNS:
            self.assertEqual((r["signs"][s]["seals"], r["signs"][s]["nodules"]),
                             (len(r["table"][s]), sum(r["table"][s].values())))
        for s in self.m.TARGETS:
            self.assertEqual(r["P2"]["targets"][s], len(r["table"][s]) >= 5 * words)
        per = collections.defaultdict(collections.Counter)
        for t, c in r["table"].items():
            for s, n in c.items():
                per[s][t] += n
        self.assertEqual(r["owner"]["not the commonest text of their seal"],
                         sum(sum(c.values()) - max(c.values()) for c in per.values()))
        self.assertEqual(r["owner"]["its texts"], dict(per[r["owner"]["commonest seal"]]))

    def test_the_results_are_the_reports(self):
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.lines(self.report)) + "\n")

    def test_a_fresh_run_gives_the_committed_report(self):
        page = Path(os.environ.get("LINA_R736_INPUTS", "missing")) / self.m.PAGE
        if not page.exists():
            self.skipTest("Younger's page is not at hand (LINA_R736_INPUTS)")
        raw = page.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), self.m.PAGE_SHA256)
        entries = self.m.read_page(raw)
        got = self.m.measure(*self.m.join(entries, json.loads(LAYER.read_bytes())), entries)
        got = json.loads(json.dumps(got, ensure_ascii=False))
        own = ("round", "corpus_sha256", "page_sha256", "seed")
        self.assertEqual(got, {k: v for k, v in self.report.items() if k not in own})

    def test_the_documents_quote_the_report(self):
        """Section 45 and STATE's entry, number for number; the other documents keep the sentence."""
        r, flat = self.report, lambda rel: re.sub(r"\s+", " ", (ROOT / rel).read_text(encoding="utf-8"))
        section = flat("docs/REEVALUATION_2026_09.md").split("## 45. ", 1)[1].split("## 46. ", 1)[0]
        state = next(x for x in (ROOT / "STATE.md").read_text(encoding="utf-8").split("\n")
                     if x.startswith("- **R749 — "))
        for s, x in r["signs"].items():
            name = s.replace("*", "\\*")
            self.assertIn(f"| {name} | {x['nodules']} | {x['entries']} | {x['seals']} |", section)
        texts, four = r["owner"]["its texts"], self.m.TARGETS
        self.assertEqual((len(texts), r["owner"]["commonest seal"]), (12, "125"))
        words = [(sum(r["table"][w].values()), r["table"][w]["125"]) for w in self.m.WORDS]
        self.assertEqual((sum(n for n, _ in words), sum(k for _, k in words)), (19, 17))
        mean = [r["at equal numbers"][w][s]["mean seals"] for w in self.m.WORDS for s in four]
        few = [[100 * r["at equal numbers"][w][s]["as few"] for s in four] for w in self.m.WORDS]
        self.assertEqual([f"{min(mean):.1f}", f"{max(mean):.1f}"], ["3.2", "5.0"])
        self.assertEqual([(f"{min(x):.1f}", f"{max(x):.1f}") for x in few[:2]], [("0.1", "1.0"), ("0.3", "4.1")])
        self.assertEqual([round(min(few[2])), round(max(few[2]))], [2, 12])
        lap = lambda a, b: round(r["overlap"].get(f"{a} {b}", r["overlap"].get(f"{b} {a}")), 2)
        pairs = [lap(a, b) for a, b in itertools.combinations(("KA", "KU", "RO", "SI"), 2)]
        self.assertEqual((min(pairs), max(pairs), lap("*301", "ZE")), (0.55, 0.81, 0.61))
        self.assertEqual({lap("*301", x) for x in ("KA", "KU", "RO", "SI")}, {0.07, 0.08})
        self.assertEqual({lap("ZE", x) for x in ("KA", "KU", "RO", "SI")}, {0.21, 0.22})
        merged = [str(r["signs"][s]["seals, the five as one"]) for s in four]
        left = {k: len(v) for k, v in r["left out"].items() if isinstance(v, list)}
        self.assertEqual(sorted(left.values()), [2, 5, 8, 22])
        for x in (f"{r['nodules with text and seal']} have a readable text and a seal, in {r['entries']} entries",
                  f"{r['left out']['nodules in the corpus']} nodules named HT Wa", "stands with twelve different texts",
                  ", ".join(f"{t} {n}" for t, n in list(texts.items())[:5]), "17 of their 19 nodules",
                  f"Of the {r['owner']['nodules']} nodules {r['owner']['not the commonest text of their seal']} have",
                  "3.2 to 5.0 seals", "in 0.1 to 1.0% of such draws", "in 0.3 to 4.1%", "in 2 to 12%",
                  f"({r['together']['bits']:.2f} bits over the {r['entries']} entries, "
                  f"{r['together']['dealt anew']:.2f} when",
                  "overlaps of 0.55 to 0.81", f"{merged[0]}, {merged[1]}, {merged[2]} and {merged[3]} seals",
                  f"only {r['museum numbers']['in more than one entry']} of the {r['museum numbers']['with a seal']}"):
            self.assertIn(x, section)
        for x in (f"{r['nodules with text and seal']} nodules", f"{r['entries']} entries", "13, 15, 11 and 11 seals",
                  "3.2 to 5.0 seals", "twelve different texts", "17 of the 19 nodules"):
            self.assertIn(x, state)
        self.assertEqual([r["signs"][s]["seals"] for s in four], [13, 15, 11, 11])
        for rel in ("docs/HISTORY.md", "ABSTRACT.md", "FINDINGS.md", "PAPER_admin_system.md", "STATE.md"):
            self.assertRegex(flat(rel), r"not name the owner of the seal[^.]*R749", rel)
        self.assertNotIn("pending seal-identity data", flat("PAPER_admin_system.md"))

    def test_nothing_of_the_page_is_committed(self):
        text = REPORT.read_text(encoding="utf-8") + RESULTS.read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"griffin|bird|kilt|HMs? ?\d", text))


if __name__ == "__main__":
    unittest.main()
