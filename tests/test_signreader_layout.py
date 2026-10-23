"""Torch-free checks of the sign reader's reading order, tokenisation, sequence model and scoring."""
import contextlib
import importlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "signreader"


def _import(name):
    if str(TOOL) not in sys.path:
        sys.path.insert(0, str(TOOL))
    return importlib.import_module(name)


class SignReaderLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layout = _import("layout")
        cls.scoring = _import("scoring")
        cls.seqlm = _import("seqlm")
        cls.config = _import("config")

    def test_order_lines_groups_rows_and_sorts_left_to_right(self):
        boxes = [(120, 12, 150, 40), (10, 10, 40, 40), (60, 60, 90, 92), (15, 58, 45, 90), (60, 14, 95, 42)]
        labels = ["C", "A", "E", "D", "B"]
        lines = self.layout.order_lines(boxes, labels)
        self.assertEqual([[p for _, p in line] for line in lines], [["A", "B", "C"], ["D", "E"]])

    def test_to_tokens_words_numerals_logograms(self):
        line = [((0, 0, 10, 10), "KU"), ((11, 0, 21, 10), "RO"), ((23, 0, 33, 10), "90"), ((34, 0, 44, 10), "7"),
                ((60, 0, 70, 10), "VIN"), ((72, 0, 82, 10), "RARE"), ((84, 0, 94, 10), "SA"), ((140, 0, 150, 10), "RA2")]
        self.assertEqual(self.layout.to_tokens([line]), [["KU-RO", "97", "VIN", "SA", "RA2"]])

    def test_to_tokens_model_breaks_replace_spacing_between_syllabic_signs(self):
        line = [((0, 0, 10, 10), "KU"), ((11, 0, 21, 10), "RO"), ((22, 0, 32, 10), "SA"), ((60, 0, 70, 10), "RA"),
                ((71, 0, 81, 10), "10"), ((82, 0, 92, 10), "5")]
        self.assertEqual(self.layout.to_tokens([line]), [["KU-RO-SA", "RA", "15"]])
        breaks = [[False, False, True, False, True, False]]  # a break before SA; none before RA despite the wide gap
        self.assertEqual(self.layout.to_tokens([line], breaks), [["KU-RO", "SA-RA", "15"]])

    def test_benchmark_gold_mapping_and_registration(self):
        bench = _import("benchmark_bothros")
        table = {"AB008": "A", "AB060": "RA"}
        self.assertEqual([bench.map_gold(c, table) for c in ("AB08", "AB60", "\U0001010c", "*301")],
                         ["A", "RA", "6", "*301"])
        imagemap = {"X-Inscription": [[10, 10, 50, 60, "RA2", 0]]}
        self.assertEqual(bench.registration("X-Inscription.jpg", (10, 10, 50, 61), imagemap), ("lineara_imagemap", "RA2"))
        self.assertEqual(bench.registration("X-Inscription.jpg", (80, 10, 120, 60), imagemap), ("unverified", None))
        self.assertEqual(bench.registration("PSZa2-Inscription.jpg", (0, 0, 5, 5), imagemap), ("misregistered", None))
        lo, hi = bench.wilson(69, 87)
        self.assertAlmostEqual(lo, 0.696, places=3)
        self.assertAlmostEqual(hi, 0.865, places=3)

    def test_benchmark_not_in_training_strata_and_resummarise(self):
        bench = _import("benchmark_bothros")
        shared = next(iter(bench.IN_TRAINING))  # a benchmark photograph whose copy under another tablet is in training

        def row(image, i, ok, registration="lineara_imagemap"):
            return {"image": f"photographs/{image}", "gt_idx": i, "code": "AB77", "gold": "KA",
                    "top5": ["KA" if ok else "TA", "KA"], "top1_ok": ok, "top5_ok": True, "gold_in_label_space": True,
                    "registration": registration,
                    "imagemap_label": "KA" if registration == "lineara_imagemap" else None}

        ours = [row("A-Inscription.jpg", 0, False), row("B-Inscription.jpg", 0, True), row(shared, 0, False),
                row(shared, 1, True), row("PSZa2-Inscription.jpg", 0, False, "misregistered")]
        both = [dict(r, top1_ok=True, top5_probs=[0.9, 0.1]) for r in ours]
        s = bench.summary(ours)
        self.assertEqual([s[k]["n"] for k in ("all", "all_not_in_training", bench.LIKE_FOR_LIKE,
                                              bench.LIKE_FOR_LIKE_CLEAN)], [5, 3, 4, 2])
        self.assertEqual(bench.paired(ours, both)["top1_ok"]["bothros_only"], 2)
        self.assertEqual(bench.paired(ours, both, clean=True),
                         {"n": 2, "top1_ok": {"bothros_only": 1, "ours_only": 0, "mcnemar_exact_p": 1.0},
                          "top5_ok": {"bothros_only": 0, "ours_only": 0, "mcnemar_exact_p": 1.0}})
        with tempfile.TemporaryDirectory() as t:
            # a result stored before the '_not_in_training' strata existed
            old = {k: v for k, v in s.items() if not k.endswith(bench.NOT_IN_TRAINING)}
            old_both = {k: v for k, v in bench.summary(both).items() if not k.endswith(bench.NOT_IN_TRAINING)}
            stored, other = Path(t) / "result.json", Path(t) / "other.json"
            stored.write_text(json.dumps({"classifiers": ["v3"], "ours": {"summary": old, "rows": ours},
                                          "bothros": {"summary": old_both, "meta": {}, "rows": both},
                                          "paired": bench.paired(ours, both)}), encoding="utf-8")
            other.write_text(json.dumps({"classifiers": ["v1"], "ours": {"rows": [dict(r, top5=["KA"], top1_ok=True)
                                                                                  for r in ours]}}), encoding="utf-8")
            before = stored.read_bytes()
            with contextlib.redirect_stdout(io.StringIO()):
                out, unchanged = bench.resummarise(stored, [other])
            self.assertEqual((out, unchanged, stored.read_bytes()),
                             (Path(t) / "result.resummarised.json", True, before))
            res = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(res["ours"]["summary"][bench.LIKE_FOR_LIKE_CLEAN]["n"], 2)
            self.assertEqual(res["paired_not_in_training"]["top1_ok"]["bothros_only"], 1)
            v = res["versus"][0]["strata"][bench.LIKE_FOR_LIKE_CLEAN]
            self.assertEqual((v["n"], v["first_choice_differs"], v["top1_ok"]["other_only"]), (2, 1, 1))
            with self.assertRaises(SystemExit):  # a re-summarised output is not a stored result
                bench.resummarise(out)
            # a stored stratum that no longer comes out the same is reported
            moved = {**old, "all": {**old["all"], "n": 6}}
            stored.write_text(json.dumps({"classifiers": ["v3"], "ours": {"summary": moved, "rows": ours}}),
                              encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertFalse(bench.resummarise(stored)[1])
            # and so is a stored comparison without the shared photographs (results written since 2026-10-21)
            stored.write_text(json.dumps({"classifiers": ["v3"], "ours": {"summary": s, "rows": ours},
                                          "bothros": {"summary": bench.summary(both), "meta": {}, "rows": both},
                                          "paired": bench.paired(ours, both),
                                          "paired_not_in_training": {**bench.paired(ours, both, clean=True), "n": 3}}),
                              encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertFalse(bench.resummarise(stored)[1])

    def test_decode_top1_without_lm(self):
        lines_c = [[((0, 0, 1, 1), [("KU", 0.6), ("KA", 0.4)]), ((2, 0, 3, 1), [("RO", 0.9), ("RU", 0.1)])]]
        self.assertEqual([[l for _, l in line] for line in self.layout.decode(lines_c)], [["KU", "RO"]])

    def test_viterbi_prefers_frequent_bigram_when_weighted(self):
        lm = self.seqlm.BigramLM([["KU", "RO"]] * 50 + [["KA", "RU"]] * 1)
        cands = [[("KA", 0.55), ("KU", 0.45)], [("RO", 0.55), ("RU", 0.45)]]
        self.assertEqual(self.seqlm.viterbi(cands, lm, 0.0), ["KA", "RO"])
        self.assertEqual(self.seqlm.viterbi(cands, lm, 1.0), ["KU", "RO"])

    def test_scoring_alignment(self):
        gold = (["KU", "RO", "SA", "RA"], [97], ["KU-RO", "SA-RA"])
        pred = self.scoring.pred_tokens([["KU-RO", "97"], ["SA-RU"]])
        s = self.scoring.score(gold, pred)
        self.assertEqual((s["sign_matches"], s["gold_signs"], s["pred_signs"]), (3, 4, 4))
        self.assertEqual((s["num_matches"], s["word_hits"]), (1, 1))

    def test_gold_tokens_damage_keeps_legible_signs_but_not_the_word(self):
        data = {"X": {"transliteratedWords": ["]RA-RI", "KU-RO", "PI-[?]-SE", "KU-RO[", "[?]", "\n", "5", "]E["]}}
        signs, nums, words = self.scoring.gold_tokens("X", data)
        self.assertEqual(signs, ["RA", "RI", "KU", "RO", "PI", "SE", "KU", "RO", "E"])
        self.assertEqual((nums, words), ([5], ["KU-RO"]))

    def test_gold_tokens_from_the_corpus(self):
        signs, nums, words = self.scoring.gold_tokens("HT13")
        self.assertIn("KU-RO", words)
        self.assertTrue(signs and nums)

    def test_default_work_dirs_are_gitignored_local_tree(self):
        if "LINA_SIGNREADER_WORK" in os.environ or "LINA_IMAGE_CATALOGUE" in os.environ:
            self.skipTest("work directories overridden by the environment")
        local = ROOT / "data" / "intake" / "local"
        self.assertEqual(self.config.WORK.parent, local)
        self.assertEqual(self.config.CATALOGUE.parent, local)
        self.assertEqual(sorted(self.config.HELDOUT_DOCS)[:3], ["HT1", "HT102", "HT104"])


if __name__ == "__main__":
    unittest.main()
