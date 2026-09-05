"""Structural checks for the committed reading edition (no regeneration)."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "CORPUS_TRANSLATION_2026_09.md"
LEDGER = ROOT / "reports" / "r700" / "reading_edition_ledger.json"
EDITION4 = ROOT / "CORPUS_TRANSLATION.md"


class ReadingEditionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = MD.read_text(encoding="utf-8")
        cls.ledger = json.loads(LEDGER.read_text(encoding="utf-8"))

    def test_every_edition4_record_has_a_reading(self):
        ids4 = re.findall(r"^### (\S+)$", EDITION4.read_text(encoding="utf-8"), flags=re.M)
        ids5 = re.findall(r"^### (\S+)$", self.text, flags=re.M)
        self.assertEqual(ids4, ids5)
        self.assertEqual(len(ids5), self.ledger["records"])
        self.assertEqual(self.text.count("**Reading.**"), len(ids5))

    def test_header_states_the_ceiling_and_the_marks(self):
        head = self.text.split("---", 1)[0]
        for phrase in ("Linear A is not deciphered", "†", "‡", "R688", "R693", "R696", "No numbered sign receives a value"):
            self.assertIn(phrase, head)

    def test_sample_readings(self):
        ht13 = self.text.split("### HT13\n", 1)[1].split("### ", 1)[0]
        self.assertIn("RE-ZA", ht13)
        self.assertIn("TOTAL 130 1/2", ht13)
        self.assertIn("Arithmetic:", ht13)
        ioza2 = self.text.split("### IOZa2\n", 1)[1].split("### ", 1)[0]
        self.assertIn("[invocation-word] A-TA-I-*301-WA-JA", ioza2)
        self.assertIn("[closing-word] SI-RU-TE", ioza2)

    def test_no_value_claims_leak(self):
        body = self.text.split("---", 1)[1]
        for forbidden in ("Asherah", "sacred/divine", "= Semitic", "cognate with"):
            self.assertNotIn(forbidden, body)

    def test_ledger_hashes_recorded(self):
        for k in ("edition4", "corpus", "r573_source", "r693_shared_formants", "r696_stem_equations"):
            self.assertRegex(self.ledger["input_hashes"][k], r"^[0-9a-f]{64}$")


if __name__ == "__main__":
    unittest.main()
