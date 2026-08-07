from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one literal match, found {count}")
    return text.replace(old, new, 1)


def replace_block(text: str, pattern: str, replacement: str, label: str) -> str:
    updated, count = re.subn(pattern, lambda _match: replacement, text, count=1, flags=re.S)
    if count != 1:
        raise RuntimeError(f"{label}: expected one regex match, found {count}")
    return updated


# ---------------------------------------------------------------------------
# R617: corrections are FC-H re-editions, not newly excavated tablets.
# ---------------------------------------------------------------------------
path = ROOT / "analysis/r617_external_corpus_reconciliation.py"
text = path.read_text(encoding="utf-8")

text = replace_block(
    text,
    r"def _is_libation_or_z\(.*?\n\ndef _is_mm",
    '''def _is_libation_or_z(record_id: str, record: Mapping[str, Any]) -> bool:
    """Identify cult/libation evidence without treating every Zg/Zb object as Za."""

    support = _upper(record.get("support"))
    # True Za series use a mixed-case series marker after a site prefix
    # (for example IOZa2 or PRZa1). Zakros tablets start with uppercase
    # ZA and must not be swept into the cult register.
    za_series = bool(re.match(r"^[A-Z]{2,5}Za\\d", record_id))
    return za_series or any(marker in support for marker in ("STONE", "LIBATION", "OFFERING"))


def _is_mm''',
    "r617 libation classifier",
)

text = replace_block(
    text,
    r"def infer_find_classes\(.*?\n\ndef _status_for_prediction",
    '''def infer_find_classes(delta: Mapping[str, Any], candidate: Mapping[str, dict[str, Any]]) -> tuple[set[str], dict[str, Any]]:
    """Classify additions separately from corrections and re-editions.

    R563 defines FC-A--G and FC-J as genuinely new written material.
    Transcription, join, support, and attribution corrections belong to
    FC-H. Mixing those channels would falsely turn six corrected numbers
    into six newly excavated tablets.
    """

    added = [str(item) for item in delta.get("added_records", [])]
    removed = [str(item) for item in delta.get("removed_records", [])]
    changed = [str(item.get("candidate_id", "")) for item in delta.get("changed_records", [])]
    metadata_ids = sorted(
        {
            str(item.get("candidate_id", ""))
            for item in delta.get("metadata_changes", [])
            if str(item.get("candidate_id", ""))
        }
    )
    added_records = [(record_id, _candidate_record(candidate, record_id)) for record_id in added]
    correction_ids = sorted(set(changed) | set(metadata_ids) | set(removed))

    classes: set[str] = set()
    diagnostics: dict[str, Any] = {
        "added": len(added),
        "removed": len(removed),
        "changed_text": len(changed),
        "metadata_change_records": len(metadata_ids),
        "corrected_or_reclassified_records": len(correction_ids),
        "added_ht_tablets": 0,
        "added_non_ht_tablets": 0,
        "added_kh_tablets": 0,
        "added_kh_roundels": 0,
        "added_libation_or_za": 0,
        "added_mm": 0,
        "added_off_island": 0,
        "added_sealings_by_site": {},
    }

    if added:
        classes.add("FC-J")
    if correction_ids:
        classes.add("FC-H")

    sealings_by_site: Counter[str] = Counter()
    for record_id, record in added_records:
        site = _upper(record.get("site"))
        rid = record_id.upper()
        if rid.startswith("HT") and _is_tablet(record):
            diagnostics["added_ht_tablets"] += 1
        if not rid.startswith("HT") and _is_tablet(record):
            diagnostics["added_non_ht_tablets"] += 1
        if rid.startswith("KH") and _is_tablet(record):
            diagnostics["added_kh_tablets"] += 1
        if rid.startswith("KH") and (_is_sealing(record) or "WC" in rid):
            diagnostics["added_kh_roundels"] += 1
        if _is_libation_or_z(record_id, record):
            diagnostics["added_libation_or_za"] += 1
        if _is_mm(record):
            diagnostics["added_mm"] += 1
        if site in OFF_ISLAND_SITES:
            diagnostics["added_off_island"] += 1
        if _is_sealing(record):
            sealings_by_site[site or "<UNKNOWN>"] += 1

    diagnostics["added_sealings_by_site"] = dict(sorted(sealings_by_site.items()))
    if diagnostics["added_ht_tablets"]:
        classes.add("FC-B")
    if diagnostics["added_non_ht_tablets"]:
        classes.add("FC-A")
    if diagnostics["added_kh_tablets"] and diagnostics["added_kh_roundels"]:
        classes.add("FC-C")
    if any(count >= 15 for count in sealings_by_site.values()):
        classes.add("FC-D")
    if diagnostics["added_libation_or_za"]:
        classes.add("FC-E")
    if diagnostics["added_mm"]:
        classes.add("FC-F")
    if diagnostics["added_off_island"]:
        classes.add("FC-G")
    # FC-I can only be triggered by a bilingual/digraphic publication or
    # a protocol-passing reading; corpus growth alone never triggers it.
    return classes, diagnostics


def _status_for_prediction''',
    "r617 event classification",
)

text = replace_block(
    text,
    r"def _status_for_prediction\(.*?\n\ndef write_scorecard",
    '''def _status_for_prediction(entry: Mapping[str, Any], event_classes: set[str], diagnostics: Mapping[str, Any]) -> tuple[str, str]:
    prediction_id = str(entry.get("id", ""))
    relevant = sorted(set(entry.get("fc", [])) & event_classes)
    if prediction_id == "P35":
        return "NON_PREDICTION", "Affiliation slot remains explicitly unpredicted; no language-family update is permitted."
    if not relevant:
        return "NOT_TRIGGERED", "No registered find class for this prediction occurred in the candidate delta."

    # Trigger text contains heterogeneous quantities (documents, clean
    # entries, slot pairs, hands, signs). A generic record count cannot
    # establish any of those power gates. Register the exact named test as
    # due instead of manufacturing a power or evidential verdict.
    return (
        "TRIGGERED_REQUIRES_NAMED_TEST",
        f"Relevant find class {','.join(relevant)} occurred. Run the prediction's registered instrument at its stated unit of analysis; no automatic support, contradiction, or power verdict assigned.",
    )


def write_scorecard''',
    "r617 prediction status",
)

helper = '''def _display_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return str(path)


'''
text = replace_once(text, "def run_delta_tool(\n", helper + "def run_delta_tool(\n", "r617 display helper")

text = replace_block(
    text,
    r"def run_delta_tool\(.*?\n\ndef write_results",
    '''def run_delta_tool(
    baseline: Path,
    candidate: Path,
    crosswalk: Path | None,
    delta_json: Path,
    delta_md: Path,
) -> dict[str, Any]:
    command = [
        sys.executable,
        str(ROOT / "tools/corpus_delta.py"),
        _display_path(baseline),
        _display_path(candidate),
        "--markdown",
        _display_path(delta_md),
        "--json",
        _display_path(delta_json),
    ]
    if crosswalk is not None and crosswalk.exists():
        command.extend(["--crosswalk", _display_path(crosswalk)])
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    if completed.returncode != 0:
        raise ReconciliationError(
            "corpus_delta failed:\n" + completed.stdout + "\n" + completed.stderr
        )
    return json.loads(delta_json.read_text(encoding="utf-8"))


def write_results''',
    "r617 delta runner",
)

text = replace_once(text, 'f"Baseline:  {baseline}",', 'f"Baseline:  {_display_path(baseline)}",', "r617 baseline display")
text = replace_once(text, 'f"Candidate: {candidate}",', 'f"Candidate: {_display_path(candidate)}",', "r617 candidate display")
text = replace_once(
    text,
    'f"Pinned public upstream commit: {PINNED_UPSTREAM_SHA}",',
    'f"Pinned public upstream commit: {PINNED_UPSTREAM_SHA}",\n        "Upstream duplicate-key audit: reports/r617_upstream_duplicate_keys.json",',
    "r617 duplicate audit pointer",
)
text = text.replace("scores the currently public upstream additions", "scores the currently public upstream revisions")
path.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------------------
# R619: token-level Fisher values are descriptive under dependence.
# ---------------------------------------------------------------------------
path = ROOT / "analysis/r619_knzg57_iconographic_transfer.py"
text = path.read_text(encoding="utf-8")
text = text.replace('verdict = "SUPPORTED_BROAD_CLASS"', 'verdict = "CANDIDATE_BROAD_CLASS_NEEDS_CLUSTER_TEST"')
text = replace_once(
    text,
    'f"OR={odds} p={row.p_value:.6g} q={row.q_value:.6g} "',
    'f"OR={odds} token_p={row.p_value:.6g} token_q={row.q_value:.6g} "',
    "r619 p-value label",
)
text = replace_once(
    text,
    '            "ADJUDICATION",\n',
    '            "TOKEN-DEPENDENCE GUARD",\n            "  Fisher p/q values use compound-token cells and are descriptive screening",\n            "  statistics: repeated spellings on one base or document are not independent.",\n            "  No semantic promotion can rely on them unless the >=2 target-base gate",\n            "  also passes and a document/base-clustered follow-up reproduces the effect.",\n            "",\n            "ADJUDICATION",\n',
    "r619 dependence guard",
)
text = text.replace(
    "promotion requires power and recurrence on at least two",
    "candidate status requires power and recurrence on at least two",
)
path.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------------------
# R620: exclude target objects from the sign-suggestion training set.
# ---------------------------------------------------------------------------
path = ROOT / "analysis/r620_allograph_layer.py"
text = path.read_text(encoding="utf-8")
helper = '''def suggestion_training_corpus(
    corpus: Mapping[str, Mapping[str, Any]],
) -> dict[str, Mapping[str, Any]]:
    """Return a leakage-free corpus for KN Zg 57b sign suggestions."""

    return {
        str(record_id): record
        for record_id, record in corpus.items()
        if not str(record_id).upper().startswith(("KNZG57", "KNZG58"))
    }


'''
text = replace_once(text, "def main(argv: list[str] | None = None) -> int:\n", helper + "def main(argv: list[str] | None = None) -> int:\n", "r620 training helper")
text = replace_once(
    text,
    '    rows, _signs_to_codepoints, _codepoints_to_signs = build_crosswalk(corpus)\n    write_crosswalk(rows, args.crosswalk)\n',
    '    rows, _signs_to_codepoints, _codepoints_to_signs = build_crosswalk(corpus)\n    write_crosswalk(rows, args.crosswalk)\n    training_rows, _training_signs, _training_codepoints = build_crosswalk(\n        suggestion_training_corpus(corpus)\n    )\n',
    "r620 training rows",
)
text = replace_once(
    text,
    '        args.candidate, rows, args.suggestions\n',
    '        args.candidate, training_rows, args.suggestions\n',
    "r620 suggestion rows",
)
text = replace_once(
    text,
    '        "knzg57b_suggestions": suggestion_accepted,\n',
    '        "knzg57b_suggestions": suggestion_accepted,\n        "suggestion_training_excludes_knzg57_58": True,\n',
    "r620 JSON guard",
)
text = replace_once(
    text,
    '        f"KNZg57b suggestions above strict gate: {suggestion_accepted}",\n',
    '        f"KNZg57b suggestions above strict gate: {suggestion_accepted}",\n        "KN Zg 57/58 excluded from suggestion training: yes",\n',
    "r620 result guard",
)
text = replace_once(
    text,
    '        "  KNZg57b suggestions require a unique one-to-one mapping with at least three",\n',
    '        "  KNZg57b suggestions are trained with every KN Zg 57/58 record excluded and",\n        "  require a unique one-to-one mapping with at least three",\n',
    "r620 adjudication guard",
)
path.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------------------
# Tests for duplicate fingerprints, event separation, and target leakage.
# ---------------------------------------------------------------------------
path = ROOT / "tests/test_research_rounds.py"
text = path.read_text(encoding="utf-8")
text = replace_once(
    text,
    '''                    "values_identical": False,
                    "policy": "last",
''',
    '''                    "values_identical": False,
                    "first_value_sha256": "6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b",
                    "duplicate_value_sha256": "d4735e3a265e16eee03f59718b9b5d03019c07d8b6c51f90da3a666eec13ab35",
                    "differing_top_level_fields": ["<value>"],
                    "policy": "last",
''',
    "duplicate fingerprint expectation",
)
text = replace_once(
    text,
    '''        self.assertIn("FC-J", classes)
        self.assertNotIn("FC-I", classes)
''',
    '''        self.assertIn("FC-J", classes)
        self.assertNotIn("FC-E", classes)
        self.assertNotIn("FC-I", classes)

    def test_correction_only_triggers_reedition_class(self):
        delta = {
            "added_records": [],
            "removed_records": [],
            "changed_records": [{"candidate_id": "HT107"}],
            "metadata_changes": [{"candidate_id": "ZA10a", "field": "support"}],
        }
        candidate = {
            "HT107": {"site": "Haghia Triada", "support": "Tablet"},
            "ZA10a": {"site": "Zakros", "support": "Tablet"},
        }
        classes, diagnostics = r617.infer_find_classes(delta, candidate)
        self.assertEqual(classes, {"FC-H"})
        self.assertEqual(diagnostics["added_ht_tablets"], 0)
        self.assertEqual(diagnostics["corrected_or_reclassified_records"], 2)
''',
    "r617 correction test",
)
text = replace_once(
    text,
    '''class RecurrenceGateTests(unittest.TestCase):
''',
    '''    def test_knossos_target_records_excluded_from_suggestion_training(self):
        corpus = {
            "KNZg57a": {"site": "Knossos"},
            "KNZg58": {"site": "Knossos"},
            "HT1": {"site": "Haghia Triada"},
        }
        filtered = r620.suggestion_training_corpus(corpus)
        self.assertEqual(set(filtered), {"HT1"})


class RecurrenceGateTests(unittest.TestCase):
''',
    "r620 leakage test",
)
path.write_text(text, encoding="utf-8")
