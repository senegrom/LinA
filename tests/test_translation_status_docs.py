import csv
import re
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
        self.assertIn("HISTORICAL_SNAPSHOT_SUPERSEDED", claimed["status"])
        self.assertIn("802", claimed["coverage"])
        self.assertIn("5144", claimed["coverage"])
        self.assertIn("cc624f148fd84c94", claimed["pinned_revision"])
        self.assertIn("7e2157090b847a1b", claimed["notes"])
        self.assertIn("unreconstructable", claimed["notes"])
        self.assertIn("772", observed["coverage"])
        self.assertIn("4942", observed["coverage"])
        self.assertIn("22902491c4edee9e", observed["pinned_revision"])
        self.assertIn("d0787664fb0fb5a9", observed["pinned_revision"])
        self.assertIn("89639e803ac6750b", observed["pinned_revision"])
        self.assertIn("superseded", observed["status"])

    def test_current_translation_status_is_fail_closed(self):
        text = (ROOT / "docs/TRANSLATION_STATUS.md").read_text(encoding="utf-8")
        self.assertIn("after R686", text)
        self.assertIn("zero provisional candidates", text)
        self.assertIn("93/93 abstain", text)
        self.assertIn("degree-preserving", text)
        self.assertIn("UNRESOLVED_SNAPSHOT_MISMATCH", text)
        self.assertIn("HISTORICAL_SNAPSHOT_SUPERSEDED", text)
        self.assertIn("849 lexical labels reset", text)
        self.assertIn("157-slot queue", text)
        self.assertIn("343 HIGH", text)
        self.assertIn("192 HIGH / 980 MEDIUM / 2,741 NONE", text)
        self.assertIn("29 refs on 19 exact token spans / 11 surfaces", text)
        self.assertIn("614 total / 0 enabled", text)
        self.assertIn("r682_semantic_frame_v3_onomastic.schema.json", text)
        self.assertIn("13 versus null mean 2.438690", text)
        self.assertIn("p = 0.000019999800", text)
        self.assertIn("p = 0.115698843012", text)
        self.assertIn("0.141268587314", text)
        self.assertIn("0.009059909401", text)
        self.assertIn("0.695043049570", text)
        self.assertIn("12 exact-name", text)
        self.assertIn("11 artifacts", text)
        self.assertIn("cross-site validation is 0/6", text)
        self.assertIn("r683_onomastic_selectivity_calibration.schema.json", text)
        self.assertIn("r684_semantic_frame_v3_frontier.schema.json", text)
        self.assertIn("r685_site_conditioned_support_recalibration.schema.json", text)
        self.assertIn("r686_artifact_site_deployment_transport.schema.json", text)
        self.assertIn("R684 is the current semantic edition/interface", text)
        self.assertIn("3/15 = 0.2", text)
        self.assertIn("1/175", text)
        self.assertIn("1/105", text)
        self.assertIn("1/7", text)
        self.assertIn(
            "SITE_CONDITIONED_ASSOCIATION_NOT_DETECTED_POST_DISCOVERY_NO_PROMOTION",
            text,
        )
        self.assertIn("historical arithmetic", text)
        self.assertIn("P38 stays live, unchanged, and unevaluated", text)
        self.assertIn("minimum balanced accuracy `0.887804878049`", text)
        self.assertIn("`0/100000`", text)
        self.assertIn("add-one `p = 0.000009999900`", text)
        self.assertIn("Wilson upper `0.000038413113`", text)
        self.assertIn("42 = 39 syllabograms + 3 named logograms", text)
        self.assertIn("named-logogram recall at `1/3`", text)
        self.assertIn("SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN", text)
        self.assertIn("not robustly promoted/current", text)
        self.assertIn("all five R684 references remain `OPAQUE`/`ABSTAIN`", text)
        self.assertIn("not a target-specific p-value", text)
        self.assertIn("No fluent paraphrase", text)

    def test_semantic_frame_derivatives_are_ignored(self):
        patterns = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn("artifacts/r665/", patterns)
        self.assertIn("artifacts/r678/", patterns)
        self.assertIn("artifacts/r681/", patterns)
        self.assertIn("artifacts/r682/", patterns)
        self.assertIn("artifacts/r684/", patterns)

    def test_current_reader_surfaces_separate_r684_interface_and_companions(self):
        for relative_path in (
            "docs/HISTORY.md",
            "STATE.md",
            "START_HERE.md",
            "analysis/README.md",
        ):
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertIn("r683", text.lower(), relative_path)
            self.assertIn("r682", text.lower(), relative_path)
            self.assertIn("r684", text.lower(), relative_path)
            self.assertIn("r685", text.lower(), relative_path)
            self.assertIn("r686", text.lower(), relative_path)
            self.assertIn("SEMANTIC_FRAME_EDITION_V3.md", text, relative_path)
            self.assertIn(
                "R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md", text, relative_path
            )
            self.assertIn(
                "r683_onomastic_selectivity_calibration.schema.json",
                text,
                relative_path,
            )
            self.assertIn("R684_TYPED_OPAQUE_FRONTIER.md", text, relative_path)
            self.assertIn(
                "r684_semantic_frame_v3_frontier.schema.json",
                text,
                relative_path,
            )
            self.assertIn(
                "R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md",
                text,
                relative_path,
            )
            self.assertIn(
                "r685_site_conditioned_support_recalibration.schema.json",
                text,
                relative_path,
            )
            self.assertIn(
                "R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md",
                text,
                relative_path,
            )
            self.assertIn(
                "r686_artifact_site_deployment_transport.schema.json",
                text,
                relative_path,
            )
            self.assertIn(
                "SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN",
                text,
                relative_path,
            )

        for relative_path in ("docs/HISTORY.md", "STATE.md"):
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertIn(
                "r682_semantic_frame_v3_onomastic.schema.json",
                text,
                relative_path,
            )
            self.assertIn(
                "r683_onomastic_selectivity_calibration.schema.json",
                text,
                relative_path,
            )
            self.assertIn(
                "r684_semantic_frame_v3_frontier.schema.json",
                text,
                relative_path,
            )
            self.assertIn(
                "r685_site_conditioned_support_recalibration.schema.json",
                text,
                relative_path,
            )
            self.assertIn(
                "r686_artifact_site_deployment_transport.schema.json",
                text,
                relative_path,
            )

        # Historical contracts remain findable, but they are no longer current.
        for relative_path in (
            "docs/SEMANTIC_FRAME_EDITION.md",
            "docs/SEMANTIC_FRAME_EDITION_V2.md",
        ):
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertIn("Historical interface", text, relative_path)
            self.assertIn("R682", text, relative_path)
            self.assertIn("R683", text, relative_path)
            self.assertIn("R684", text, relative_path)
            self.assertIn("R685", text, relative_path)
            self.assertIn("R686", text, relative_path)
            self.assertIn("standalone", text.lower(), relative_path)

        for relative_path in (
            "docs/R682_TYPED_ONOMASTIC_EVIDENCE.md",
            "docs/SEMANTIC_FRAME_EDITION.md",
            "docs/SEMANTIC_FRAME_EDITION_V2.md",
            "docs/SEMANTIC_FRAME_EDITION_V3.md",
        ):
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertIn("R683", text, relative_path)
            self.assertIn("R684", text, relative_path)
            self.assertIn("R685", text, relative_path)
            self.assertIn("R686", text, relative_path)
            self.assertIn(
                "r683_onomastic_selectivity_calibration.schema.json",
                text,
                relative_path,
            )
            self.assertIn(
                "r684_semantic_frame_v3_frontier.schema.json",
                text,
                relative_path,
            )
            self.assertIn(
                "r685_site_conditioned_support_recalibration.schema.json",
                text,
                relative_path,
            )
            self.assertIn(
                "r686_artifact_site_deployment_transport.schema.json",
                text,
                relative_path,
            )
            self.assertIn("current", text.lower(), relative_path)

    def test_acquisition_queue_separates_access_from_redistribution(self):
        with (ROOT / "data/provenance/evidence_acquisition_queue.tsv").open(
            encoding="utf-8", newline=""
        ) as handle:
            rows = {
                row["item_id"]: row
                for row in csv.DictReader(handle, delimiter="\t")
            }

        self.assertEqual(
            rows["rila_s1_concordance"]["status"],
            "PENDING_LAWFUL_ACQUISITION",
        )
        self.assertIn(
            "Do not commit",
            rows["rila_s1_concordance"]["redistribution_rule"],
        )
        self.assertEqual(
            rows["inscribe_kh6_ioza2"]["status"], "PERMISSION_REQUIRED"
        )
        self.assertEqual(
            rows["davis_ch_la_pairs"]["status"], "PAIR_METADATA_MISSING"
        )
        self.assertIn(
            "never same-language identity",
            rows["davis_ch_la_pairs"]["claim_unlock"],
        )


# The front page since 2026-12-24 (R757). The long one had grown past the paper that it introduces, and tests like the
# ones above, which ask for old names and labels, had kept it from being cut. Its text is now docs/HISTORY.md.
HEADLINE = "**The accounts can be followed; most words cannot be read.**"
ROUND_NUMBER = re.compile(r"\b[Rr]\d{3}\b")
LINK_TO_THE_PAPER = re.compile(r"\]\(PAPER\.md\)|href=\"PAPER\.md\"")
# The pages that a reader is meant to open next, and the two bibliographies.
NEED_NO_LINK = {
    "README.md", "PAPER.md", "STATE.md", "FINDINGS.md", "ABSTRACT.md", "START_HERE.md",
    "bibliography.md", "bibliography_complete.md",
}
# Later rounds hold these two by the hash of their bytes (R654's generator; R678 to R686), so that they cannot take a
# note. docs/TRANSLATION_EDITIONS.md says instead what in them has been withdrawn.
HELD_BY_THEIR_BYTES = {"CORPUS_TRANSLATION.md", "CORPUS_TRANSLATION_R573.md"}


class FrontPageTests(unittest.TestCase):
    def test_the_front_page_is_short_and_leads_to_the_paper(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(text.splitlines()), 130)
        first_screen, table, _ = text.partition("\n|")
        self.assertTrue(table, "the front page has no table")
        self.assertIn(HEADLINE, first_screen)
        self.assertRegex(first_screen, LINK_TO_THE_PAPER)
        self.assertEqual(ROUND_NUMBER.findall(first_screen), [])

    def test_the_front_page_has_the_numbers_of_the_paper(self):
        """The old page answered the paper's questions with other numbers. Each number in figures of the first screen
        stands in the paper, and so do the sentences that have theirs in words."""
        page, paper = ((ROOT / name).read_text(encoding="utf-8") for name in ("README.md", "PAPER.md"))
        first_screen = page.partition("\n|")[0]
        numbers = lambda text: set(re.findall(r"\d+(?:,\d{3})*%?", text))
        self.assertGreater(len(numbers(first_screen)), 5)
        self.assertEqual(sorted(numbers(first_screen) - numbers(paper)), [])
        for sentence in (
            "thirteen of these totals agree with the sum within one unit",
            "have a damaged list",
            "in about four of ten rows with a number",
            "at the beginning of a word in 146 of 214 places",
        ):
            for name, text in (("README.md", first_screen), ("PAPER.md", paper)):
                self.assertIn(sentence, text.lower(), name)

    def test_every_page_at_the_top_leads_to_the_paper(self):
        """Who comes to one of these pages from a search engine sees within fifteen lines where today's account is."""
        pages = {p.name for p in ROOT.iterdir() if p.suffix in (".md", ".html")}
        self.assertLessEqual(NEED_NO_LINK | HELD_BY_THEIR_BYTES, pages)
        without = [
            name for name in sorted(pages - NEED_NO_LINK - HELD_BY_THEIR_BYTES)
            if not LINK_TO_THE_PAPER.search(
                "\n".join((ROOT / name).read_text(encoding="utf-8").splitlines()[:15]))
        ]
        self.assertEqual(without, [], "no link to PAPER.md within the first 15 lines")

    def test_the_pages_that_can_take_no_note_are_described(self):
        """The two pages held by their bytes in the map of editions; the old front page as the record that it is."""
        editions = (ROOT / "docs/TRANSLATION_EDITIONS.md").read_text(encoding="utf-8")
        for name in sorted(HELD_BY_THEIR_BYTES):
            self.assertIn(f"`../{name}`", editions, name)
        self.assertRegex(editions, r"withdrawn")
        history = (ROOT / "docs/HISTORY.md").read_text(encoding="utf-8")
        head = "\n".join(history.splitlines()[:15])
        self.assertIn("This is a record, not the current account.", head)
        self.assertIn("](../PAPER.md)", head)
        self.assertIn("](docs/HISTORY.md)", (ROOT / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
