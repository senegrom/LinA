"""Checks for the committed R709 outputs; the cheap mechanical parts are recomputed from the committed corpus."""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r709" / "plate_collation_errata.json"
SPLITS_TSV = ROOT / "reports" / "r709" / "illegible_sign_splits.tsv"
ERASED_TSV = ROOT / "reports" / "r709" / "erased_text_overlay.tsv"
RERUNS_TSV = ROOT / "reports" / "r709" / "reruns.tsv"
RESULTS_PATH = ROOT / "analysis" / "r709_plate_collation_errata_results.txt"
EDITION = ROOT / "CORPUS_TRANSLATION_2026_09.md"
LEDGER = ROOT / "reports" / "r700" / "reading_edition_ledger.json"


def _module():
    spec = importlib.util.spec_from_file_location("r709_test", ROOT / "analysis" / "r709_plate_collation_errata.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r709_test"] = mod
    spec.loader.exec_module(mod)
    return mod


class R709Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.mod = _module()
        cls.corpus = cls.mod.load_corpus()

    def test_split_scan_reproduces(self):
        splits = self.mod.detect_splits(self.corpus)
        block = self.data["illegible_sign_splits"]
        self.assertEqual(block["occurrences"], len(splits))
        self.assertEqual(block["records"], len({s["record"] for s in splits}))
        self.assertEqual(block["aligned"], len(splits))
        self.assertEqual(block["fragments_flagged_in_glyph_field"], block["syllabic_fragment_tokens"])
        self.assertTrue(block["gorila_verified_all_detected"])
        classes = {g["class"] for g in block["gorila_verified"]}
        self.assertEqual(classes, {"internal", "initial", "final", "isolated"})
        rows = SPLITS_TSV.read_text(encoding="utf-8").strip().split("\n")
        self.assertEqual(len(rows) - 1, len(splits))

    def test_erased_overlay_before_values_hold(self):
        _, log = self.mod.apply_erased_overlay(self.corpus)
        self.assertEqual(sorted(e["record"] for e in log), sorted(self.data["erased_text"]))
        _, mlog = self.mod.apply_logogram_overlay(self.corpus)
        self.assertEqual(sorted(e["record"] for e in mlog), sorted(self.data["monogram_as_syllables"]))
        rows = ERASED_TSV.read_text(encoding="utf-8").strip().split("\n")
        self.assertEqual(len(rows) - 1, sum(len(v["delete"]) for v in self.data["erased_text"].values())
                         + sum(len(v["replace"]) for v in self.data["monogram_as_syllables"].values()))

    def test_label_errata_reproduce(self):
        self.assertEqual(self.mod.label_glyph_errata(self.corpus), self.data["label_errata"])
        pairs = {(e["label"], e["glyph"]) for e in self.data["label_errata"]}
        self.assertIn(("*904", "A319"), pairs)
        self.assertIn(("*560", "A559"), pairs)

    def test_hidden_damage_census_reproduces(self):
        self.assertEqual(self.mod.hidden_damage_census(self.corpus), self.data["hidden_damage"])

    def test_overlays_build(self):
        splits = self.mod.detect_splits(self.corpus)
        o1 = self.mod.build_o1(self.corpus, splits)
        kh11 = [t for t in o1["KH11"]["transliteratedWords"] if t != "\n"]
        self.assertEqual(kh11[:2], ["A-DU-[?]", "[?]-ZA"])
        self.assertNotIn("A-TI-KA-A-DU-KO-MI", o1["ZAWc2"]["transliteratedWords"])
        for rid, rec in o1.items():
            base = self.corpus[rid]
            if len(base.get("transliteratedWords") or []) == len(base.get("words") or []):
                self.assertEqual(len(rec.get("transliteratedWords") or []), len(rec.get("words") or []), rid)

    def test_reruns_and_verdict(self):
        rounds = [r["round"] for r in self.data["reruns"]]
        self.assertEqual(rounds, [r for r, _ in self.mod.RERUN_ROUNDS])
        self.assertIn(self.data["verdict"], ("REPRODUCTION_FAIL", "CORRECTED_VERDICTS_CHANGED", "CORRECTED_VERDICTS_UNCHANGED"))
        failed = [r["round"] for r in self.data["reruns"] if not r["reproduced"]]
        changed = [r["round"] for r in self.data["reruns"] if r["labels_changed"]]
        self.assertEqual(failed, self.data["reproduction_failures"])
        self.assertEqual(changed, self.data["changed"])
        if failed:
            self.assertEqual(self.data["verdict"], "REPRODUCTION_FAIL")
        elif changed:
            self.assertEqual(self.data["verdict"], "CORRECTED_VERDICTS_CHANGED")
        else:
            self.assertEqual(self.data["verdict"], "CORRECTED_VERDICTS_UNCHANGED")
        rows = RERUNS_TSV.read_text(encoding="utf-8").strip().split("\n")
        self.assertEqual(len(rows) - 1, len(rounds))
        audit = self.data["hash_order_audit"]
        self.assertEqual(sorted(audit), sorted(failed))
        for rnd, a in audit.items():
            self.assertEqual(a["hash_seeds"], list(self.mod.AUDIT_HASH_SEEDS), rnd)
            self.assertEqual(len(a["o1_labels"]), len(a["hash_seeds"]), rnd)

    def test_no_images_or_pdfs_committed(self):
        for pattern in ("*.pdf", "*.jpg", "*.png"):
            self.assertFalse(list((ROOT / "reports" / "r709").glob(pattern)))

    def test_edition_carries_the_notes(self):
        text = EDITION.read_text(encoding="utf-8")
        present = 0
        for rid, notes in self.data["edition_notes"].items():
            if f"### {rid}\n" not in text:
                continue
            present += 1
            block = text.split(f"### {rid}\n", 1)[1].split("\n### ", 1)[0]
            for n in notes:
                self.assertIn(n, block, rid)
        self.assertGreater(present, 40)
        ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
        self.assertEqual(ledger["edition"], "5.9")            # 5.4; since then (R747 to R752) sentences of the preface
        self.assertRegex(ledger["input_hashes"]["r709_collation"], r"^[0-9a-f]{64}$")

    def test_results_transcript(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)


if __name__ == "__main__":
    unittest.main()
