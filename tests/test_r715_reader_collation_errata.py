"""R715: the errata of the digital baseline found by reader-assisted collation. Each edit names the baseline token it
expects; the numeral check reproduces from the committed baseline; the edition's values equal the glyph values; the
KU-RO arithmetic stated for HT 127b holds; the recorded derived tables are the committed ones."""
import csv
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r715"


def _module():
    spec = importlib.util.spec_from_file_location("r715_test", ROOT / "analysis" / "r715_reader_collation_errata.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r715_test"] = mod
    spec.loader.exec_module(mod)
    return mod


class R715ReaderCollationErrata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _module()
        cls.base = json.loads(cls.mod.BASELINE.read_text(encoding="utf-8"))
        cls.data = json.loads((REPORT / "reader_collation_errata.json").read_text(encoding="utf-8"))

    def test_every_edit_names_the_baseline_token_it_expects(self):
        self.assertEqual(self.mod.guards(self.base), [])

    def test_numeral_check_reproduces(self):
        n, mism = self.mod.numeral_check(self.base)
        self.assertEqual(n, self.data["numeral_check"]["integers"])
        self.assertEqual([list(m) for m in mism], self.data["numeral_check"]["mismatches"])
        self.assertEqual({m[0] for m in mism}, set(self.mod.NUMERAL_MISREAD) | set(self.mod.UNVERIFIED_NUMERAL))

    def test_edition_values_are_the_glyph_values(self):
        for rid, spec in self.mod.NUMERAL_MISREAD.items():
            glyph = self.base[rid]["words"][spec["index"]]
            self.assertEqual(self.mod.glyph_value(glyph), int(spec["edition"]), rid)
            self.assertNotEqual(spec["baseline"], spec["edition"], rid)

    def test_ht127b_total_counts_the_erased_entry(self):
        tw = self.base["HT127b"]["transliteratedWords"]
        entries = [int(tw[i]) for i in (12, 15, 18, 21)]           # KU 72, VIR+*313c 24, KI+MU 15, *301 11
        subtotal = int(tw[9])                                        # KU-RO *307 156 (b.4)
        erased = int(tw[24])                                         # [[KI+MU 14]]
        self.assertEqual(subtotal + sum(entries) + erased, int(self.mod.NUMERAL_MISREAD["HT127b"]["edition"]))

    def test_corrected_records_follow_from_the_tables(self):
        corrected = self.mod.apply_errata(self.base)
        self.assertEqual(corrected, self.data["corrected_records"])
        for rid, rec in corrected.items():
            self.assertEqual(len(rec["transliteratedWords"]), len(rec["words"]), rid)
            for t, g in zip(rec["transliteratedWords"], rec["words"]):
                if t.isdigit() and self.mod.glyph_value(g) is not None:
                    self.assertEqual(self.mod.glyph_value(g), int(t), (rid, t))   # numerals agree with their glyphs
        self.assertEqual(corrected["HT36"]["transliteratedWords"][2], "44")
        self.assertEqual(corrected["PKZg22"]["transliteratedWords"], ["VIN"])
        self.assertEqual(corrected["MA4b"]["transliteratedWords"], [])

    def test_verified_misregistered_maps_score_high(self):
        with (REPORT / "misregistration.tsv").open(encoding="utf-8", newline="") as fh:
            scores = {r["image"]: float(r["score"]) for r in csv.DictReader(fh, delimiter="\t")}
        for image in self.mod.IMAGE_DATA["misregistered_maps"]["verified_by_eye"]:
            self.assertGreaterEqual(scores[image], 8.0, image)

    def test_recorded_inputs_are_the_committed_ones(self):
        for name, digest in self.data["input_hashes"].items():
            path = self.mod.BASELINE if name == "baseline" else REPORT / name
            self.assertEqual(self.mod.text_sha(path), digest, name)
        self.assertFalse(self.data["applied_to_current_corpus"])


if __name__ == "__main__":
    unittest.main()
