"""Torch-free checks of the PR #14 comparison: crop alignment, folds, evaluation groups and the registered decision
rule (tools/signreader/build_pr14.py, compare_kfold_pr14.py)."""
import importlib
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "signreader"


def _import(name):
    if str(TOOL) not in sys.path:
        sys.path.insert(0, str(TOOL))
    return importlib.import_module(name)


class Pr14ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = _import("build_pr14")
        cls.cmp = _import("compare_kfold_pr14")

    def test_align_boxes_kinds_of_change(self):
        a = [[0, 0, 10, 10, "KU"], [20, 0, 30, 10, "RO"], [40, 0, 50, 10, "10"], [60, 0, 70, 10, "MA"],
             [60, 0, 70, 6, "RU"], [90, 0, 99, 9, "*"]]
        b = [[0, 0, 10, 10, "KU"], [20, 0, 30, 10, "KI"], [40, 0, 50, 10, "—"], [60, 0, 71, 10, "*561"],
             [120, 0, 130, 10, "2"]]
        rows = self.build.align_boxes(a, b)
        got = {(i, j): cat for i, j, cat, _ in rows}
        self.assertEqual(got[(0, 0)], "same")
        self.assertEqual(got[(1, 1)], "label")
        self.assertEqual(got[(2, 2)], "label")
        self.assertEqual(got[(3, 3)], "box+label")            # the best overlap wins (MA, not RU)
        self.assertEqual(got[(4, None)], "removed")
        self.assertEqual(got[(5, None)], "removed")           # no overlap with the new box
        self.assertEqual(got[(None, 4)], "added")
        self.assertEqual(len(rows), 7)

    def test_align_boxes_same_label_moved_box_and_replaced_picture(self):
        a = [[10, 10, 50, 50, "DA"], [60, 10, 90, 50, "KA"]]
        b = [[12, 10, 52, 50, "DA"], [60, 10, 90, 50, "KA"]]
        self.assertEqual([r[2] for r in self.build.align_boxes(a, b)], ["box", "same"])
        b2 = [[0, 0, 40, 40, "DA"], [50, 0, 80, 40, "TA"], [90, 0, 99, 40, "1"]]
        self.assertEqual([r[2] for r in self.build.align_boxes(a, b2, same_picture=False)],
                         ["picture", "picture+label", "added"])

    def test_identical_maps_align_as_same(self):
        a = [[i * 10, 0, i * 10 + 8, 8, lab] for i, lab in enumerate(["A", "B", "A", "C"])]
        self.assertTrue(all(r[2] == "same" for r in self.build.align_boxes(a, [list(x) for x in a])))

    def test_fold_of_stems_is_train_classifier_kfolds_rule(self):
        stems = [f"T{i}" for i in range(23)]
        order = sorted(stems)
        random.Random(7140).shuffle(order)
        self.assertEqual(self.build.fold_of_stems(reversed(stems)), {s: i % 5 for i, s in enumerate(order)})

    def test_classifier_boxes_drop_excluded_labels(self):
        im = {"boxes": [[0, 0, 9, 9, "KU", 1], [0, 0, 9, 9, "UNIDENTIFIED", 0], [0, 0, 2, 9, "RO", 2]]}
        self.assertEqual(self.build.classifier_boxes(im), [0])

    def test_group_keys(self):
        rec = {"set": "new", "doc": "HT117a", "kind": "photo"}
        keys = self.cmp.group_keys(rec, changed=True, vocab=True, heldout_stems={"HT117"})
        self.assertEqual(keys, ["new|all|photo", "new|all|both", "new|changed|both", "new|vocab|both",
                                "new|heldout|both", "new|HT|both"])
        rec = {"set": "old", "doc": "KH5", "kind": "drawing"}
        self.assertEqual(self.cmp.group_keys(rec, changed=False, vocab=False, heldout_stems=set()),
                         ["old|all|drawing", "old|all|both", "old|unchanged|both"])

    def test_decision_rule(self):
        self.assertEqual(self.cmp.PRIMARY, "new|unchanged|both")   # the crops identical in both arms
        v = lambda *a: self.cmp.verdict(*a)["verdict"]  # noqa: E731
        h = lambda d, p: {"diff_top1": d, "signflip_p": p}  # noqa: E731
        self.assertEqual(v(h(0.001, 0.30)), "NO_MEASURABLE_CHANGE")
        self.assertEqual(v(h(0.001, 0.30), h(0.004, 0.01)), "NO_MEASURABLE_CHANGE")   # the noise control adds nothing
        self.assertEqual(v(h(0.005, 0.01)), "PENDING_NOISE_CONTROL")
        self.assertEqual(v(h(0.005, 0.01), h(0.006, 0.20)), "NOT_DECIDABLE")          # noise control larger
        self.assertEqual(v(h(0.005, 0.01), h(0.002, 0.04)), "NOT_DECIDABLE")          # noise control significant
        self.assertEqual(v(h(0.005, 0.01), h(0.002, 0.50)), "GAIN")
        self.assertEqual(v(h(-0.005, 0.01), h(0.002, 0.50)), "HARM")
        self.assertEqual(v(h(-0.005, 0.01), h(-0.005, 0.50)), "NOT_DECIDABLE")        # as large as run-to-run noise


if __name__ == "__main__":
    unittest.main()
