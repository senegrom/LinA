from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


repo_audit = load_module("repo_audit", ROOT / "tools" / "repo_audit.py")
corpus_delta = load_module("corpus_delta", ROOT / "tools" / "corpus_delta.py")


class RepoAuditTests(unittest.TestCase):
    def test_minimal_valid_repository(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            required_files = (
                "README.md",
                "STATE.md",
                "FINDINGS.md",
                "PAPER_admin_system.md",
                "CORPUS_TRANSLATION.md",
                "analysis/README.md",
                "docs/README.md",
                "docs/REPOSITORY_GUIDE.md",
                "docs/CORPUS_PROVENANCE.md",
                "docs/DECIPHERMENT_ROADMAP.md",
                "data/lineara.xyz/inscriptions.json",
                "data/provenance/corpus_sources.tsv",
                "tools/repo_audit.py",
                "tools/corpus_delta.py",
            )
            for rel in required_files:
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(
                    "{}\n" if path.suffix == ".json" else "# fixture\n",
                    encoding="utf-8",
                )
            (root / "analysis/r001_fixture.py").write_text(
                "print('ok')\n", encoding="utf-8"
            )
            (root / "analysis/r001_fixture_results.txt").write_text(
                "PASS\n", encoding="utf-8"
            )

            report = repo_audit.run_audit(root)
            self.assertEqual(report.errors, 0)
            self.assertEqual(report.warnings, 0)
            self.assertEqual(report.highest_analysis_round, 1)

    def test_escapes_in_source_are_not_unc_paths(self) -> None:
        # tools/lineara_js_to_json.py:33 and analysis/r478_admin_entry_template.py:753.
        escapes = (
            r'''_ES6_ESCAPE = re.compile(r"\\u\{([0-9A-Fa-f]+)\}")''',
            r'''wrap("SEGMENTATION RULE (non-circular): split on \"\\n\"; each line "''',
        )
        for line in escapes:
            self.assertEqual(repo_audit._path_hits(line + "\n"), [], line)

    def test_drive_and_unc_paths_are_still_flagged(self) -> None:
        # Built from pieces, so that this file does not itself contain a machine path.
        backslash = chr(92)
        lines = (
            'DATA = r"' + "E" + ':/data/lineara.xyz/inscriptions.json"',
            "DATA = r'" + "C" + ":" + backslash + "data" + backslash + "inscriptions.json'",
            'SHARE = r"' + backslash * 2 + "fileserver" + backslash + 'share"',
            'SHARE = "' + backslash * 4 + "fileserver" + backslash * 2 + 'share"',
        )
        for line in lines:
            self.assertEqual([hit for hit, _ in repo_audit._path_hits(line + "\n")], [1], line)

    def test_pairing_exception_is_one_note_and_other_orphans_still_warn(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            analysis = Path(tmp) / "analysis"
            analysis.mkdir()
            for name in (
                "r643_cretan_hieroglyphic_operator_screen.py",
                "r643_cretan_hieroglyphic_operator_screen_results.txt",
                "r643_cretan_hieroglyphic_operator_screen_core.py",
                "r002_orphan.py",
                "r003_orphan_results.txt",
            ):
                (analysis / name).write_text("# fixture\n", encoding="utf-8")
            findings, scripts, results, _ = repo_audit.audit_round_pairs(Path(tmp))
            codes = sorted((item.severity, item.code, item.path) for item in findings)
            self.assertEqual(
                codes,
                [
                    ("NOTE", "DUPLICATE_ANALYSIS_ROUND", "analysis"),
                    ("NOTE", "PAIRING_EXCEPTIONS", "analysis"),
                    ("WARNING", "ROUND_RESULT_MISSING", "analysis/r002_orphan.py"),
                    ("WARNING", "ROUND_SCRIPT_MISSING", "analysis/r003_orphan_results.txt"),
                ],
            )
            self.assertEqual((scripts, results), (3, 2))

    def test_pairing_exceptions_name_unpaired_archive_files(self) -> None:
        analysis = ROOT / "analysis"
        for name, reason in repo_audit.PAIRING_EXCEPTIONS.items():
            self.assertTrue(reason.strip(), name)
            self.assertTrue((analysis / name).is_file(), f"{name} is gone; drop its exception")
            if name.endswith("_results.txt"):
                partner = name.removesuffix("_results.txt") + ".py"
            else:
                partner = name.removesuffix(".py") + "_results.txt"
            self.assertFalse(
                (analysis / partner).exists(), f"{name} is paired now; drop its exception"
            )


class CorpusDeltaTests(unittest.TestCase):
    def test_crosswalk_and_frequency_crossing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline_path = root / "baseline.json"
            candidate_path = root / "candidate.tsv"
            crosswalk_path = root / "crosswalk.tsv"

            baseline_path.write_text(
                json.dumps(
                    {
                        "HT1": {
                            "site": "Haghia Triada",
                            "support": "Tablet",
                            "transliteratedWords": ["A-DU", "1"],
                        },
                        "HT2": {
                            "site": "Haghia Triada",
                            "support": "Tablet",
                            "transliteratedWords": ["KU-RO", "10"],
                        },
                    }
                ),
                encoding="utf-8",
            )
            candidate_path.write_text(
                "id\ttransliteration\tsite\tsupport\n"
                "HT1\tA-DU 1\tHaghia Triada\tTablet\n"
                "HT2a\tKU-RO 10\tHaghia Triada\tTablet\n"
                "KNZg57\tA-DU PA-DE\tKnossos\tIvory ring\n",
                encoding="utf-8",
            )
            crosswalk_path.write_text(
                "baseline_id\tcandidate_id\tstatus\nHT2\tHT2a\texact\n",
                encoding="utf-8",
            )

            baseline = corpus_delta.load_corpus(baseline_path)
            candidate = corpus_delta.load_corpus(candidate_path)
            crosswalk, notes = corpus_delta.load_crosswalk(crosswalk_path)
            report = corpus_delta.compare_corpora(
                baseline,
                candidate,
                baseline_path=baseline_path,
                candidate_path=candidate_path,
                crosswalk_path=crosswalk_path,
                crosswalk=crosswalk,
                thresholds=(2, 3, 5, 10),
                notes=notes,
            )

            self.assertEqual(report.matched_records, 2)
            self.assertEqual(report.added_records, ["KNZg57"])
            crossing = {row.token_type: row for row in report.threshold_crossings}
            self.assertIn("A-DU", crossing)
            self.assertEqual(crossing["A-DU"].crossed, (2,))
            self.assertEqual(report.new_sites, ["Knossos"])

    def test_identifier_collision_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "collision.json"
            path.write_text(json.dumps({"HT 1": {}, "HT1": {}}), encoding="utf-8")
            with self.assertRaises(corpus_delta.CorpusDeltaError):
                corpus_delta.load_corpus(path)


if __name__ == "__main__":
    unittest.main()
