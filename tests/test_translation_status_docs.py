import csv
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class TranslationStatusDocumentationTests(unittest.TestCase):
    def test_sigla_claim_and_observation_are_separate_rows(self):
        with (ROOT / "data/provenance/corpus_sources.tsv").open(
            encoding="utf-8", newline=""
        ) as handle:
            rows = {row["source_id"]: row for row in csv.DictReader(handle, delimiter="\t")}

        claimed = rows["sigla_current_20260809"]
        observed = rows["sigla_observed_r664_20260824"]
        self.assertIn("historical", claimed["status"])
        self.assertIn("802", claimed["coverage"])
        self.assertIn("5144", claimed["coverage"])
        self.assertIn("772", observed["coverage"])
        self.assertIn("4942", observed["coverage"])
        self.assertIn("89639e803ac6750b", observed["pinned_revision"])
        self.assertIn("unresolved", observed["status"])

    def test_current_translation_status_is_fail_closed(self):
        text = (ROOT / "docs/TRANSLATION_STATUS.md").read_text(encoding="utf-8")
        self.assertIn("after R670", text)
        self.assertIn("zero provisional candidates", text)
        self.assertIn("93/93 abstain", text)
        self.assertIn("degree-preserving", text)
        self.assertIn("UNRESOLVED_SNAPSHOT_MISMATCH", text)
        self.assertIn("No fluent paraphrase", text)

    def test_r665_derivatives_are_ignored(self):
        patterns = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn("artifacts/r665/", patterns)


if __name__ == "__main__":
    unittest.main()
