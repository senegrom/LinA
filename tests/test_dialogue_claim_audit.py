from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO / "experiments/linear_a_dialogue/audit_claims.py"
SPEC = importlib.util.spec_from_file_location("dialogue_claim_audit", MODULE_PATH)
assert SPEC and SPEC.loader
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class DialogueClaimAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = AUDIT.build_audit()

    def test_suite_is_quarantined_and_firewalled(self) -> None:
        self.assertEqual(self.result["overall_status"], "QUARANTINED_NON_EVIDENTIARY")
        self.assertIn("no Linear A inference", self.result["audit_scope"])

    def test_stage1_union_of_nuisance_cues_reaches_d1_threshold(self) -> None:
        stage1 = self.result["stage1"]
        self.assertEqual((stage1["score"], stage1["denominator"]), (9, 10))
        self.assertTrue(stage1["meets_registered_threshold"])
        self.assertEqual(stage1["misclassified_blocks"], [2])

    def test_stage1_rule_uses_only_surface_cues(self) -> None:
        rows = {row["block"]: row for row in self.result["stage1"]["rows"]}
        self.assertEqual(rows[9]["name_type"], "attested")
        self.assertTrue(rows[9]["fraction_present"])
        self.assertEqual(rows[9]["predicted"], "BROKEN")

    def test_stage3_field_count_reaches_g1_threshold(self) -> None:
        stage3 = self.result["stage3"]
        self.assertEqual((stage3["score"], stage3["denominator"]), (10, 12))
        self.assertTrue(stage3["meets_registered_threshold"])
        self.assertEqual(stage3["misclassified_blocks"], [10, 18])

    def test_stage3_length_rule_only_misses_equal_length_swaps(self) -> None:
        wrong = [row for row in self.result["stage3"]["rows"] if not row["correct"]]
        self.assertEqual({row["kind"] for row in wrong}, {"SWAP"})
        self.assertEqual({row["field_count"] for row in wrong}, {6})

    def test_la1_reply_is_a_one_cut_splice_with_five_of_six_copied(self) -> None:
        reply = self.result["stage3"]["la1_reply"]
        self.assertFalse(reply["exact_full_block_echo"])
        self.assertEqual(reply["maximum_positional_fields_copied_from_one_teaching_block"], 5)
        self.assertIn(
            {"prefix_block": 2, "suffix_block": 1, "cut_after_field": 1},
            reply["single_crossover_reproductions"],
        )

    def test_status_documents_carry_superseding_quarantine(self) -> None:
        for relative in (
            "experiments/linear_a_dialogue/README.md",
            "experiments/linear_a_dialogue/PROTOCOL.md",
            "experiments/linear_a_dialogue/PREREGISTRATION.md",
        ):
            text = (REPO / relative).read_text(encoding="utf-8")
            self.assertIn("QUARANTINED", text, relative)

    def test_every_grading_says_at_its_head_that_its_conclusions_are_withdrawn(self) -> None:
        gradings = sorted((REPO / "experiments/linear_a_dialogue/runs").rglob("*grading*.md"))
        self.assertEqual(len(gradings), 5, [path.name for path in gradings])
        for path in gradings:
            head = path.read_text(encoding="utf-8").split("\n## ", 1)[0]
            self.assertIn("inference QUARANTINED", head, path.name)
            self.assertIn("CLAIM_AUDIT.md", head, path.name)

    def test_the_made_up_texts_are_declared_beside_them(self) -> None:
        folder = REPO / "experiments/linear_a_dialogue/synthetic"
        readme = (folder / "README.md").read_text(encoding="utf-8")
        self.assertIn("**Nothing in this folder is an inscription.** The 58 texts", readme)
        self.assertIn("| `synthetic/` |", (folder.parent / "README.md").read_text(encoding="utf-8"))
        total = 0
        for path in sorted(folder.glob("*_STIMULUS.txt")):
            texts = len(AUDIT._numbered_blocks(path.read_text(encoding="utf-8")))
            self.assertIn(f"| `{path.name}` | {texts} |", readme)
            total += texts
        self.assertEqual(total, 58)


if __name__ == "__main__":
    unittest.main()
