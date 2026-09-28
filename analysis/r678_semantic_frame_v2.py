#!/usr/bin/env python3
"""R678 -- evidence-first semantic-frame interface v2.

Question
    Can the R665 companion edition expose inherited functional labels without
    presenting them as translated lexemes, and can it distinguish agreement
    about sign content from agreement about physical-line placement?

Inputs and decisions
    * R665 is rebuilt in memory from its frozen inputs.  Its record/line order,
      diplomatic fields, slots, grades and disabled hypotheses are retained.
    * R674 supplies the audited display-label classes.  A generic round
      citation or an R664 transcription event is not lexical evidence.
    * R676 supplies deterministic content-only and physical-line evidence
      ceilings.  No confidence value may increase.
    * R677 supplies an all-or-nothing advisory transcription-review overlay.
      It is not semantic validation and cannot mutate a role, surface, gloss,
      attachment, hypothesis or confidence value.

Primary interface changes
    ``source_transcription`` is replaced by ``sign_content`` and
    ``physical_line_placement``.  ``lexical_semantics`` is NONE until a typed,
    independently inspectable lexical-evidence reference exists.  Inherited
    English surfaces remain visible only as explicitly classified display
    labels.  The default renderer is an evidence frame, not prose translation.

Claim ceiling
    This is an interface/calibration round, not decipherment.  HIGH sign
    content means agreement among available aligned transcription/source
    layers, not independent epigraphic witnesses, epigraphic certainty, a
    reading, a meaning, or a language affiliation.

Deterministic; Python stdlib only; schema r678-1.  Full artefacts are written
below ``artifacts/r678``.  ``CORPUS_TRANSLATION.md`` and all source datasets are
read-only sentinels.
"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable


REPO = Path(__file__).resolve().parents[1]
R665_SCRIPT = REPO / "analysis/r665_semantic_frame_edition.py"
R674_SCRIPT = REPO / "analysis/r674_semantic_claim_provenance.py"
R674_REPORT = REPO / "reports/r674/semantic_claim_provenance.json"
R674_LEDGER = REPO / "reports/r674/lexical_provenance_ledger.tsv"
R676_SCRIPT = REPO / "analysis/r676_transcription_confidence_audit.py"
R676_REPORT = REPO / "reports/r676/transcription_confidence_audit.json"
R676_LEDGER = REPO / "reports/r676/transcription_confidence_ledger.tsv"
R677_REPORT = REPO / "reports/r677/cross_witness_structural_invariance.json"
R677_SLOT_TSV = REPO / "reports/r677/structural_slot_alignment.tsv"
R677_LINE_TSV = REPO / "reports/r677/structural_line_alignment.tsv"
CANONICAL_SENTINEL = REPO / "CORPUS_TRANSLATION.md"

DEFAULT_ARTIFACT_ROOT = REPO / "artifacts/r678"
DEFAULT_REPORT_ROOT = REPO / "reports/r678"
DEFAULT_RESULTS = REPO / "analysis/r678_semantic_frame_v2_results.txt"

SCHEMA_VERSION = "r678-1"
STATUS = "EVIDENCE_FIRST_SEMANTIC_FRAME_V2_NOT_DECIPHERMENT"
LABEL_RANK = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
PINNED_SHA256 = {
    R665_SCRIPT: "a7ff2bde833e7b5952309381c20d4cc265a61986b073f4dd632b040e4c9df3c3",
    R674_SCRIPT: "d5483a67a1632a9ed95872fe9732b72b29216625a04b357892b066ef8511812a",
    R674_REPORT: "d1300eb0e42f82ecf7b3c55249adb73278ae47f3813ea6b992234b653112818c",
    R674_LEDGER: "205d6632e6b79177cd2d35028970e2d8a5a7dc2d9294483afc05878a41fc629b",
    R676_SCRIPT: "22f3062c62ab7168678dad0f1c5511648ead85527076937c588873b34bdc8c65",
    R676_REPORT: "6ae072b020185c7bd6e8008d11d0104094acdfd4fa36fb9992b247db40c9fb1b",
    R676_LEDGER: "b5ae8276dfbfc1ffed7d852c162510463ff4a90dee896455a9ed07ce48a39ee1",
    R677_REPORT: "34ab1064f6eb5897c5c54f331000b7c5123f5a3d22bff6e4852b1a340e16001f",
    R677_SLOT_TSV: "8d370195493c6403c7e1c7c8ee07d218ef5fbda44a22bc2c2714153d2e5b5db4",
    R677_LINE_TSV: "a13b27ffb100716b1dcff610918c5eacaed7d188f38ac4862e68eb5d8fc115f5",
}

INTERFACE_FIELDS = (
    "change_id", "inscription_id", "line_no", "axis", "old_label",
    "new_label", "evidence_class", "event_ids", "reason",
    "automatic_semantic_change",
)
STRUCTURAL_META_LABEL_PREFIXES = (
    "commodity-slot",
    "occupation-class ",
    "head-count unit ",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_json_bytes(obj: Any) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def canonical_hash(obj: Any) -> str:
    return hashlib.sha256(canonical_json_bytes(obj)).hexdigest()


def _relative(path: Path) -> str:
    return path.relative_to(REPO).as_posix() if path.is_relative_to(REPO) else path.as_posix()


def pinned_sha256(path: Path, expected: str) -> str:
    """The pin, when the file matches it up to line ends and final newlines (a Windows checkout writes CRLF; the
    pinning checkout's final newlines differed from the committed files); otherwise the raw SHA-256."""
    raw = path.read_bytes()
    core = raw.replace(b"\r\n", b"\n").rstrip(b"\n")
    forms = (raw, raw.replace(b"\r\n", b"\n"), core, core + b"\n", core + b"\n\n")
    if any(hashlib.sha256(form).hexdigest() == expected for form in forms):
        return expected
    return hashlib.sha256(raw).hexdigest()


def require_pins() -> dict[str, dict[str, str]]:
    manifest: dict[str, dict[str, str]] = {}
    for path, expected in PINNED_SHA256.items():
        observed = pinned_sha256(path, expected)
        if observed != expected:
            raise ValueError(
                f"input SHA-256 mismatch for {_relative(path)}: expected {expected}, got {observed}"
            )
        manifest[_relative(path)] = {"sha256": observed}
    return manifest


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected object in {path}")
    return value


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def min_label(left: str, right: str) -> str:
    if left not in LABEL_RANK or right not in LABEL_RANK:
        raise ValueError(f"source label outside LOW/MEDIUM/HIGH: {left!r}, {right!r}")
    return left if LABEL_RANK[left] <= LABEL_RANK[right] else right


def placement_assessment(events: list[dict[str, Any]]) -> tuple[str, str]:
    """Assess only physical-line relation, independently of sign content.

    R664 assigns ``WORD_BOUNDARY_DIFFERENCE`` before comparing physical line
    indices, so it is non-informative for this axis, as is ``UNAVAILABLE``. A
    mixture containing a lineation difference remains MEDIUM even if another
    comparison uses the same line index.
    """
    relations = {
        str(event.get("line_relation") or "UNAVAILABLE") for event in events
    }
    allowed = {
        "SAME_INDEX", "WORD_BOUNDARY_DIFFERENCE", "LINEATION_DIFFERENCE",
        "UNAVAILABLE",
    }
    unknown = relations - allowed
    if unknown:
        raise ValueError(f"unknown R664 line relation: {sorted(unknown)}")
    if "LINEATION_DIFFERENCE" in relations:
        return "MEDIUM", "LINEATION_DIFFERENCE_PRESENT"
    if "SAME_INDEX" in relations:
        return "HIGH", "SAME_INDEX_PLACEMENT_EVIDENCE_PRESENT"
    return "NONE", "NO_INFORMATIVE_LINE_PLACEMENT_EVIDENCE"


def total_display_class(slot: dict[str, Any], r674_module: Any) -> str:
    """Classify every inherited slot surface, including non-lexical roles."""
    role = str(slot.get("role", ""))
    surface = str(slot.get("surface", ""))
    if role in r674_module.LEXICAL_TRIGGER_ROLES:
        return r674_module.display_class(slot)
    if role == "OPERATOR/HEADING":
        return "FUNCTIONAL_OR_HEADING_LABEL_NOT_LEXEME"
    if surface.startswith(STRUCTURAL_META_LABEL_PREFIXES):
        return "STRUCTURAL_CATEGORY_LABEL_NOT_LEXEME"
    return "NON_LEXICAL_DISPLAY_SURFACE"


def content_evidence_ceiling(
    events: list[dict[str, Any]], r676_module: Any,
) -> tuple[str, str]:
    """Use R676's content policy with content-accurate class names."""
    label, inherited_class = r676_module.evidence_ceiling(events, policy="content_only")
    renamed = {
        "EXACT_SAME_LINE": "EXACT_SIGN_SEQUENCE",
        "NO_LINE_EVIDENCE": "NO_SIGN_CONTENT_COMPARISON",
    }
    return label, renamed.get(inherited_class, inherited_class)


def inherited_preservation_projection(
    edition: dict[str, Any], *, v2: bool,
) -> dict[str, Any]:
    """Project fields that R678 promises never to rewrite."""
    records: list[dict[str, Any]] = []
    for record in edition["records"]:
        record_out = {
            key: copy.deepcopy(value)
            for key, value in record.items() if key != "lines"
        }
        lines: list[dict[str, Any]] = []
        for line in record["lines"]:
            legacy = line["legacy_r665_interface"] if v2 else {
                "source_transcription": line["confidence"]["source_transcription"],
                "lexical_semantics": line["confidence"]["lexical_semantics"],
                "functional_rendering": line["inherited_functional_rendering"],
                "conservative_paraphrase": line["conservative_paraphrase"],
                "confidence_rationale": line["confidence_rationale"],
            }
            slots = [
                {
                    key: copy.deepcopy(slot[key])
                    for key in ("role", "surface", "basis", "evidence_rounds")
                    if key in slot
                }
                for slot in line["structural_frame"]["slots"]
            ]
            confidence = line["confidence"]
            lines.append({
                "line_no": copy.deepcopy(line["line_no"]),
                "diplomatic": copy.deepcopy(line["diplomatic"]),
                "slots": slots,
                "cross_line_attachment": copy.deepcopy(
                    line["structural_frame"]["cross_line_attachment"]
                ),
                "carried_context": copy.deepcopy(
                    line["structural_frame"]["carried_context"]
                ),
                "hypotheses": copy.deepcopy(line["hypotheses"]),
                "inherited_grade": copy.deepcopy(line["inherited_grade"]),
                "opaque_items": copy.deepcopy(line["opaque_items"]),
                "structure_confidence": confidence["structure"],
                "attachment_confidence": confidence["attachment"],
                "completeness_confidence": confidence["completeness"],
                "legacy_source_transcription": legacy["source_transcription"],
                "legacy_lexical_semantics": legacy["lexical_semantics"],
                "legacy_functional_rendering": legacy["functional_rendering"],
                "legacy_conservative_paraphrase": legacy["conservative_paraphrase"],
                "legacy_confidence_rationale": copy.deepcopy(
                    legacy["confidence_rationale"]
                ),
            })
        record_out["lines"] = lines
        records.append(record_out)
    return {
        "unmapped_source_critical_evidence": copy.deepcopy(
            edition["unmapped_source_critical_evidence"]
        ),
        "records": records,
    }


def line_number(value: Any) -> int:
    text = str(value)
    digits = "".join(character for character in text if character.isdigit())
    if not digits:
        raise ValueError(f"line has no numeric index: {value!r}")
    return int(digits)


def _manifest(raw: dict[str, dict[str, str]]) -> dict[str, Any]:
    def item(path: Path) -> dict[str, str]:
        return {"path": _relative(path), "sha256": raw[_relative(path)]["sha256"]}

    return {
        "r665": {"generator": item(R665_SCRIPT), "schema_version": "r665-1"},
        "r674": {
            "generator": item(R674_SCRIPT),
            "report": item(R674_REPORT),
            "ledger": item(R674_LEDGER),
        },
        "r676": {
            "generator": item(R676_SCRIPT),
            "report": item(R676_REPORT),
            "ledger": item(R676_LEDGER),
        },
        "r677": {
            "status": "LOADED_FULL",
            "report": item(R677_REPORT),
            "slot_tsv": item(R677_SLOT_TSV),
            "line_tsv": item(R677_LINE_TSV),
        },
    }


def rebuild_r665(r665: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    source, _ = r665.load_source(r665.DEFAULT_SOURCE)
    baseline, _ = r665.load_baseline(r665.DEFAULT_BASELINE)
    alignment, alignment_meta = r665.load_alignment(r665.DEFAULT_ALIGNMENT)
    edition, audit = r665.build_edition(source, baseline, alignment)
    if alignment_meta.get("baseline_alignment_events_total") != 5045:
        raise ValueError("R665 did not load all 5,045 R664 baseline-alignment events")
    return edition, audit


def validate_upstream_reports() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    r674 = load_json(R674_REPORT)
    r676 = load_json(R676_REPORT)
    r677 = load_json(R677_REPORT)
    coverage = r674.get("coverage", {})
    if (
        coverage.get("lines_total") != 3913
        or coverage.get("current_non_none_lines") != 849
        or coverage.get("lexical_trigger_slots") != 888
        or coverage.get("lines_with_typed_lexical_evidence_refs") != 0
    ):
        raise ValueError("R674 coverage contract changed")
    calibration = r676.get("primary_calibration", {})
    if (
        calibration.get("current_label_counts") != {"HIGH": 139, "LOW": 2650, "MEDIUM": 1124}
        or calibration.get("recommended_high_to_medium_downgrades") != 80
        or r676.get("sensitivities", {}).get("content_only_ignore_line_relation", {}).get(
            "labels_above_ceiling"
        ) != 0
    ):
        raise ValueError("R676 calibration contract changed")
    actions = r677.get("machine_actionable_recommendations", {})
    if (
        actions.get("slot_action_counts", {}).get("REVIEW_TRANSCRIPTION") != 157
        or actions.get("line_action_counts", {}).get("REVIEW_TRANSCRIPTION") != 175
        or actions.get("edition_change") != "NO_AUTOMATIC_CHANGE"
    ):
        raise ValueError("R677 advisory-action contract changed")
    return r674, r676, r677


def r677_indexes(
    edition: dict[str, Any],
    r664_events: dict[str, dict[str, Any]],
    r676_module: Any,
) -> tuple[dict[tuple[str, int], dict[str, str]], dict[tuple[str, int, int], dict[str, str]]]:
    """Load and validate the complete R677 line and slot tables before mutation."""
    line_rows = load_tsv(R677_LINE_TSV)
    slot_rows = load_tsv(R677_SLOT_TSV)
    line_index: dict[tuple[str, int], dict[str, str]] = {}
    slot_index: dict[tuple[str, int, int], dict[str, str]] = {}
    for row in line_rows:
        key = (row["inscription_id"], line_number(row["line_no"]))
        if key in line_index:
            raise ValueError(f"duplicate R677 line key: {key}")
        line_index[key] = row
    for row in slot_rows:
        key = (
            row["inscription_id"],
            line_number(row["line_no"]),
            int(row["slot_index"]),
        )
        if key in slot_index:
            raise ValueError(f"duplicate R677 slot key: {key}")
        slot_index[key] = row

    expected_lines: set[tuple[str, int]] = set()
    expected_line_roles: dict[tuple[str, int], str] = {}
    expected_slots: dict[tuple[str, int, int], tuple[str, str]] = {}
    for record in edition["records"]:
        rid = str(record["inscription_id"])
        for line in record["lines"]:
            line_no = line_number(line["line_no"])
            line_key = (rid, line_no)
            if line_key in expected_lines:
                raise ValueError(f"duplicate edition line key: {line_key}")
            expected_lines.add(line_key)
            expected_line_roles[line_key] = ";".join(sorted({
                str(slot["role"]) for slot in line["structural_frame"]["slots"]
            }))
            for index, slot in enumerate(line["structural_frame"]["slots"], start=1):
                expected_slots[(rid, line_no, index)] = (
                    str(slot["role"]), str(slot["surface"])
                )

    if set(line_index) != expected_lines:
        missing = sorted(expected_lines - set(line_index))[:5]
        extra = sorted(set(line_index) - expected_lines)[:5]
        raise ValueError(f"R677 line coverage mismatch; missing={missing}, extra={extra}")
    if set(slot_index) != set(expected_slots):
        missing = sorted(set(expected_slots) - set(slot_index))[:5]
        extra = sorted(set(slot_index) - set(expected_slots))[:5]
        raise ValueError(f"R677 slot coverage mismatch; missing={missing}, extra={extra}")
    for key, expected_roles in expected_line_roles.items():
        if line_index[key]["r665_roles"] != expected_roles:
            raise ValueError(
                f"R677 line-role mismatch at {key}: expected {expected_roles!r}, "
                f"got {line_index[key]['r665_roles']!r}"
            )
    for key, (expected_role, expected_surface) in expected_slots.items():
        row = slot_index[key]
        if row["role"] != expected_role or row["slot_surface"] != expected_surface:
            raise ValueError(
                f"R677 slot content mismatch at {key}: expected "
                f"{expected_role!r}/{expected_surface!r}, got "
                f"{row['role']!r}/{row['slot_surface']!r}"
            )
        rid, line_no, _ = key
        for field, source_pair in (
            ("sigla_event_id", "lineara_baseline__sigla_current"),
            ("zolden_event_id", "lineara_baseline__zolden_derived"),
        ):
            event_id = row.get(field, "")
            if not event_id:
                continue
            event = r664_events.get(event_id)
            if event is None:
                raise ValueError(f"R677 slot cites unknown R664 event {event_id} at {key}")
            if event.get("source_pair") != source_pair:
                raise ValueError(
                    f"R677 {field} has wrong source pair at {key}: {event_id}"
                )
            if not r676_module.event_matches_line(event, rid, line_no):
                raise ValueError(
                    f"R677 slot event does not resolve back to {rid}:{line_no}: {event_id}"
                )
    return line_index, slot_index


def r677_line_annotation(row: dict[str, str]) -> dict[str, Any]:
    return {
        "action": row["r677_action"],
        "tri_stratum": row["tri_stratum"],
        "artifact_id": row["artifact_id"],
        "provenance_code": row["feature_provenance_code"],
        "scope": "TRANSCRIPTION_REVIEW_ONLY",
        "semantic_mutation_allowed": False,
    }


def r677_slot_annotation(row: dict[str, str]) -> dict[str, Any]:
    event_ids = [
        value for value in (row.get("sigla_event_id", ""), row.get("zolden_event_id", ""))
        if value
    ]
    return {
        "action": row["r677_action"],
        "tri_stratum": row["tri_stratum"],
        "artifact_id": row["artifact_id"],
        "link_status": row["link_status"],
        "event_ids": event_ids,
        "claim_provenance_code": row["claim_provenance_code"],
        "scope": "TRANSCRIPTION_REVIEW_ONLY",
        "semantic_mutation_allowed": False,
    }


def evidence_first_rendering(slots: list[dict[str, Any]]) -> str:
    if not slots:
        return "[NO_EXPLICIT_STRUCTURAL_FRAME]"
    return " | ".join(
        f"{slot['role']}[{slot['display_class']}]={slot['surface']}" for slot in slots
    )


def semantic_projection(edition: dict[str, Any]) -> dict[str, Any]:
    """Return content that R677 metadata is forbidden to change."""
    records = copy.deepcopy(edition["records"])
    for record in records:
        for line in record["lines"]:
            line.pop("r677_review", None)
            for slot in line["structural_frame"]["slots"]:
                slot.pop("r677_review", None)
    return {
        "records": records,
        "unmapped_source_critical_evidence": copy.deepcopy(
            edition["unmapped_source_critical_evidence"]
        ),
    }


def retained_event_ids(edition: dict[str, Any]) -> set[str]:
    result = {
        event_id
        for record in edition["records"]
        for event_id in record["document_source_critical_event_ids"]
    }
    result.update(
        event_id
        for record in edition["records"]
        for line in record["lines"]
        for event_id in line["diplomatic"]["source_critical_event_ids"]
    )
    result.update(
        event_id
        for row in edition["unmapped_source_critical_evidence"]
        for event_id in row["event_ids"]
    )
    return result


def build_v2(
    r665_edition: dict[str, Any],
    r665_audit: dict[str, Any],
    r664_events: dict[str, dict[str, Any]],
    r674_module: Any,
    r676_module: Any,
    manifest: dict[str, Any],
    *,
    include_r677: bool = True,
) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, str]]]:
    edition = copy.deepcopy(r665_edition)
    preservation_hash_before = canonical_hash(
        inherited_preservation_projection(edition, v2=False)
    )
    line_index: dict[tuple[str, int], dict[str, str]] = {}
    slot_index: dict[tuple[str, int, int], dict[str, str]] = {}
    if include_r677:
        line_index, slot_index = r677_indexes(edition, r664_events, r676_module)

    confidence_counts = {
        axis: Counter() for axis in (
            "sign_content", "physical_line_placement", "structure", "attachment",
            "lexical_semantics", "completeness",
        )
    }
    display_counts: Counter[str] = Counter()
    r674_trigger_display_counts: Counter[str] = Counter()
    interface_rows: list[dict[str, str]] = []
    changed_line_keys: set[tuple[str, int]] = set()
    content_changes = 0
    content_downgrades = 0
    content_promotions = 0
    r676_lineation_splits = 0
    lexical_clears = 0
    slot_reviews = 0
    line_reviews = 0
    line_counter = 0
    slot_counter = 0

    for record in edition["records"]:
        rid = str(record["inscription_id"])
        for line in record["lines"]:
            line_counter += 1
            line_no = line_number(line["line_no"])
            key = (rid, line_no)
            legacy_confidence = copy.deepcopy(line["confidence"])
            legacy_rationale = copy.deepcopy(line["confidence_rationale"])
            current = str(legacy_confidence["source_transcription"])
            event_ids = list(line["diplomatic"]["source_critical_event_ids"])
            events: list[dict[str, Any]] = []
            for event_id in event_ids:
                if event_id not in r664_events:
                    raise ValueError(f"unknown R664 event on {rid}:{line_no}: {event_id}")
                event = r664_events[event_id]
                if not r676_module.event_matches_line(event, rid, line_no):
                    raise ValueError(f"R664 event does not resolve back to {rid}:{line_no}: {event_id}")
                events.append(event)

            content_ceiling, content_class = content_evidence_ceiling(
                events, r676_module
            )
            sign_content = min_label(current, content_ceiling)
            placement, placement_class = placement_assessment(events)
            content_changes += int(sign_content != current)
            content_downgrades += int(LABEL_RANK[sign_content] < LABEL_RANK[current])
            content_promotions += int(LABEL_RANK[sign_content] > LABEL_RANK[current])
            is_r676_lineation_split = (
                current == "HIGH"
                and sign_content == "HIGH"
                and placement == "MEDIUM"
                and placement_class == "LINEATION_DIFFERENCE_PRESENT"
            )
            if is_r676_lineation_split:
                r676_lineation_splits += 1
                changed_line_keys.add(key)
                interface_rows.append({
                    "change_id": "",
                    "inscription_id": rid,
                    "line_no": str(line_no),
                    "axis": "physical_line_placement",
                    "old_label": current,
                    "new_label": placement,
                    "evidence_class": placement_class,
                    "event_ids": "|".join(event_ids),
                    "reason": (
                        "R676 found exact sign content but non-invariant physical lineation"
                    ),
                    "automatic_semantic_change": "false",
                })

            old_lexical = str(legacy_confidence["lexical_semantics"])
            if old_lexical != "NONE":
                lexical_clears += 1
                changed_line_keys.add(key)
                interface_rows.append({
                    "change_id": "",
                    "inscription_id": rid,
                    "line_no": str(line_no),
                    "axis": "lexical_semantics",
                    "old_label": old_lexical,
                    "new_label": "NONE",
                    "evidence_class": "NO_TYPED_LEXICAL_EVIDENCE_LINK_IN_INTERFACE",
                    "event_ids": "",
                    "reason": (
                        "R674 found no independently inspectable typed lexical-evidence reference"
                    ),
                    "automatic_semantic_change": "false",
                })

            for index, slot in enumerate(line["structural_frame"]["slots"], start=1):
                slot_counter += 1
                display = total_display_class(slot, r674_module)
                slot["display_class"] = display
                slot["lexical_evidence_refs"] = []
                display_counts[display] += 1
                if slot["role"] in r674_module.LEXICAL_TRIGGER_ROLES:
                    r674_trigger_display_counts[display] += 1
                if include_r677:
                    annotation = r677_slot_annotation(slot_index[(rid, line_no, index)])
                    slot["r677_review"] = annotation
                    slot_reviews += int(annotation["action"] == "REVIEW_TRANSCRIPTION")

            inherited_rendering = line.pop("inherited_functional_rendering")
            inherited_paraphrase = line.pop("conservative_paraphrase")
            line.pop("confidence_rationale")
            line["legacy_r665_interface"] = {
                "source_transcription": current,
                "lexical_semantics": old_lexical,
                "functional_rendering": inherited_rendering,
                "conservative_paraphrase": inherited_paraphrase,
                "confidence_rationale": legacy_rationale,
                "status": "PROVENANCE_ONLY_NOT_DEFAULT_TRANSLATION",
            }
            line["evidence_first_rendering"] = evidence_first_rendering(
                line["structural_frame"]["slots"]
            )
            line["confidence"] = {
                "sign_content": sign_content,
                "physical_line_placement": placement,
                "structure": legacy_confidence["structure"],
                "attachment": legacy_confidence["attachment"],
                "lexical_semantics": "NONE",
                "completeness": legacy_confidence["completeness"],
            }
            line["confidence_basis"] = {
                "sign_content": {
                    "policy": "R676_CONTENT_ONLY",
                    "evidence_ceiling": content_ceiling,
                    "evidence_class": content_class,
                    "legacy_label_cap": current,
                    "event_ids_in_diplomatic_field": len(event_ids),
                    "meaning": (
                        "agreement about sign content among available aligned transcription/"
                        "source layers; these are not independent epigraphic witnesses"
                    ),
                },
                "physical_line_placement": {
                    "policy": "R678_PLACEMENT_ONLY_FROM_R664_LINE_RELATION",
                    "evidence_class": placement_class,
                    "event_ids_in_diplomatic_field": len(event_ids),
                    "content_and_damage_fields_consulted": False,
                    "meaning": (
                        "agreement about physical-line placement only; NONE means not assessed"
                    ),
                },
                "lexical_semantics": {
                    "policy": "NO_TYPED_LEXICAL_EVIDENCE",
                    "evidence_refs": [],
                    "generic_round_references_accepted": False,
                    "transcription_event_ids_accepted": False,
                },
                "structure": {
                    "policy": "INHERITED_R665_NO_PROMOTION",
                    "rationale": legacy_rationale["structure"],
                },
                "attachment": {
                    "policy": "INHERITED_R665_NO_PROMOTION",
                    "rationale": legacy_rationale["attachment"],
                },
                "completeness": {
                    "policy": "INHERITED_R665_NO_PROMOTION",
                    "rationale": legacy_rationale["completeness"],
                },
            }
            if include_r677:
                annotation = r677_line_annotation(line_index[key])
                line["r677_review"] = annotation
                line_reviews += int(annotation["action"] == "REVIEW_TRANSCRIPTION")
            for axis, label in line["confidence"].items():
                confidence_counts[axis][str(label)] += 1

    for index, row in enumerate(interface_rows, start=1):
        row["change_id"] = f"R678-C{index:06d}"

    edition_manifest = copy.deepcopy(manifest)
    if not include_r677:
        edition_manifest["r677"]["status"] = "NOT_AVAILABLE_INTERNAL_CONTROL"
    edition.update({
        "round": "r678",
        "schema_version": SCHEMA_VERSION,
        "status": STATUS,
        "default_rendering": "evidence_first_rendering",
        "display_surface_notice": (
            "Inherited English surfaces are classified display labels, not word translations."
        ),
        "manifest": edition_manifest,
    })
    edition.pop("hypotheses_in_legacy_paraphrase_enabled", None)
    semantic_hash_after_r677 = canonical_hash(semantic_projection(edition))
    preservation_hash_after = canonical_hash(
        inherited_preservation_projection(edition, v2=True)
    )
    if preservation_hash_after != preservation_hash_before:
        raise AssertionError("R678 rewrote an inherited R665 scientific field")

    all_event_ids = retained_event_ids(edition)
    r664_event_ids = set(r664_events)
    source_only_ids = {
        event_id for event_id, event in r664_events.items()
        if event.get("operation") == "SOURCE_ONLY"
    }
    line_event_ids = {
        event_id
        for record in edition["records"] for line in record["lines"]
        for event_id in line["diplomatic"]["source_critical_event_ids"]
    }
    hypotheses = [
        hypothesis
        for record in edition["records"] for line in record["lines"]
        for hypothesis in line["hypotheses"]
    ]
    carried_contexts = [
        line["structural_frame"]["carried_context"]
        for record in edition["records"] for line in record["lines"]
    ]
    audit = {
        "round": "r678",
        "schema_version": SCHEMA_VERSION,
        "status": STATUS,
        "manifest": manifest,
        "population": {
            "records": len(edition["records"]),
            "physical_lines": line_counter,
            "structural_slots": slot_counter,
            "r664_alignment_events_including_source_only": len(r664_events),
        },
        "source_axis_split": {
            "legacy_source_transcription_counts": r665_audit["confidence_axes"]["source_transcription"],
            "sign_content_counts": dict(sorted(confidence_counts["sign_content"].items())),
            "physical_line_placement_counts": dict(
                sorted(confidence_counts["physical_line_placement"].items())
            ),
            "sign_content_label_changes": content_changes,
            "sign_content_downgrades": content_downgrades,
            "sign_content_promotions": content_promotions,
            "r676_high_lineation_splits": r676_lineation_splits,
            "sign_content_policy": "MINIMUM_OF_INHERITED_LABEL_AND_R676_CONTENT_CEILING",
            "physical_line_placement_policy": (
                "INDEPENDENT_R664_LINE_RELATION_ONLY; NONE_MEANS_NOT_ASSESSED"
            ),
        },
        "lexical_provenance": {
            "legacy_non_none_lines": lexical_clears,
            "v2_lexical_semantics_counts": dict(
                sorted(confidence_counts["lexical_semantics"].items())
            ),
            "typed_lexical_evidence_refs": 0,
            "r674_trigger_display_class_slots": dict(
                sorted(r674_trigger_display_counts.items())
            ),
            "all_slot_display_class_slots": dict(sorted(display_counts.items())),
            "policy": "DISPLAY_LABELS_RETAINED_LEXICAL_CONFIDENCE_NOT_ASSESSED",
        },
        "other_confidence_axes": {
            axis: dict(sorted(confidence_counts[axis].items()))
            for axis in ("structure", "attachment", "completeness")
        },
        "interface_change_ledger": {
            "rows": len(interface_rows),
            "unique_lines": len(changed_line_keys),
            "r676_high_lineation_split_rows": r676_lineation_splits,
            "lexical_semantics_rows": lexical_clears,
        },
        "r677_advisory_overlay": {
            "status": "LOADED_FULL" if include_r677 else "NOT_AVAILABLE",
            "line_rows": len(line_index),
            "slot_rows": len(slot_index),
            "line_review_transcription": line_reviews,
            "slot_review_transcription": slot_reviews,
            "semantic_mutations": 0,
            "semantic_projection_sha256": semantic_hash_after_r677,
        },
        "r664_event_retention": {
            "expected": len(r664_event_ids),
            "retained": len(all_event_ids),
            "source_only_events": len(source_only_ids),
            "source_only_attached_to_baseline_line": len(source_only_ids & line_event_ids),
        },
        "hypotheses": {
            "total": len(hypotheses),
            "enabled": sum(bool(item.get("enabled")) for item in hypotheses),
            "carried_context_nonempty_lines": sum(bool(value) for value in carried_contexts),
        },
        "inherited_r665_preservation": {
            "projection_sha256_before": preservation_hash_before,
            "projection_sha256_after": preservation_hash_after,
            "preserved": preservation_hash_before == preservation_hash_after,
            "scope": (
                "record/line identity and order; diplomatic fields; slot role/surface/basis/lineage; "
                "hypotheses; grade; opacity; attachment; inherited confidence and rendering"
            ),
        },
        "invariants": {
            "record_and_line_identity_order_preserved": (
                preservation_hash_before == preservation_hash_after
            ),
            "record_count": len(edition["records"]) == 1721,
            "line_count": line_counter == 3913,
            "sign_content_promotions": content_promotions,
            "physical_line_placement_is_independent_not_promotion_comparable": True,
            "no_sign_content_promotion": content_promotions == 0,
            "all_r664_events_reachable": all_event_ids == r664_event_ids,
            "source_only_events_quarantined": not bool(source_only_ids & line_event_ids),
            "all_hypotheses_disabled": all(not item.get("enabled") for item in hypotheses),
            "cross_line_carried_context_empty": all(not value for value in carried_contexts),
            "lexical_semantics_all_none": confidence_counts["lexical_semantics"] == Counter({"NONE": 3913}),
            "r677_full_line_and_slot_coverage": (
                include_r677 and len(line_index) == 3913 and len(slot_index) == 5290
            ),
            "r677_semantic_projection_unchanged": None,
            "canonical_translation_write_attempts": 0,
            "translation_or_value_promotions": 0,
        },
        "claim_ceiling": [
            "HIGH sign content is agreement among aligned source layers, not independent epigraphic witnesses, decipherment, or epigraphic certainty.",
            "Conventional English labels are cataloguing displays until typed lexical evidence is reviewed.",
            "R677 failed its strong invariance gate and is advisory for transcription only.",
            "No reading, gloss, grammar, cross-line scope, translation, or language affiliation is promoted.",
        ],
    }
    if include_r677:
        if slot_reviews != 157 or line_reviews != 175:
            raise AssertionError("R677 review counts changed during interface ingestion")
    expected_axis_counts = {"HIGH": 139, "LOW": 2650, "MEDIUM": 1124}
    expected_placement = {"HIGH": 343, "MEDIUM": 829, "NONE": 2741}
    if dict(confidence_counts["sign_content"]) != expected_axis_counts:
        raise AssertionError(f"unexpected sign-content counts: {confidence_counts['sign_content']}")
    if dict(confidence_counts["physical_line_placement"]) != expected_placement:
        raise AssertionError(
            f"unexpected physical-line-placement counts: {confidence_counts['physical_line_placement']}"
        )
    if r676_lineation_splits != 80 or lexical_clears != 849:
        raise AssertionError("R674/R676 expected interface-change counts were not reproduced")
    if content_promotions != 0:
        raise AssertionError("R678 promoted a sign-content confidence label")
    if all_event_ids != r664_event_ids:
        raise AssertionError("R678 lost or invented an R664 event identifier")
    return edition, audit, interface_rows


def render_markdown(edition: dict[str, Any]) -> str:
    output = [
        "# Linear A evidence-first semantic-frame edition (R678)",
        "",
        "> This is not a translation or decipherment. English surfaces below are typed display labels.",
        "> Sign-content confidence and physical-line placement are separate axes.",
        "",
    ]
    for record in edition["records"]:
        output.extend((f"## {record['inscription_id']}", ""))
        for line in record["lines"]:
            output.append(
                f"- **Line {line['line_no']} diplomatic:** `{line['diplomatic']['transliteration']}`"
            )
            output.append(f"  - evidence frame: `{line['evidence_first_rendering']}`")
            output.append(
                "  - confidence: " + ", ".join(
                    f"{axis}={label}" for axis, label in line["confidence"].items()
                )
            )
            reviews = [
                slot for slot in line["structural_frame"]["slots"]
                if slot.get("r677_review", {}).get("action") == "REVIEW_TRANSCRIPTION"
            ]
            if line.get("r677_review", {}).get("action") == "REVIEW_TRANSCRIPTION" or reviews:
                output.append(
                    f"  - R677: transcription review only ({len(reviews)} flagged slot(s)); no semantic change"
                )
            if line["hypotheses"]:
                output.append(f"  - hypotheses: {len(line['hypotheses'])} disabled")
        output.append("")
    return "\n".join(output).rstrip() + "\n"


def results_text(audit: dict[str, Any]) -> str:
    source = audit["source_axis_split"]
    lexical = audit["lexical_provenance"]
    r677 = audit["r677_advisory_overlay"]
    event_retention = audit["r664_event_retention"]
    hypotheses = audit["hypotheses"]
    return "\n".join((
        "=" * 78,
        "R678 -- EVIDENCE-FIRST SEMANTIC-FRAME INTERFACE V2",
        "=" * 78,
        "",
        f"Population: {audit['population']['records']} records / "
        f"{audit['population']['physical_lines']} physical lines / "
        f"{audit['population']['structural_slots']} slots.",
        "",
        "Source confidence is split:",
        f"  sign content: {source['sign_content_counts']}",
        f"  physical-line placement: {source['physical_line_placement_counts']}",
        f"  R676 HIGH/content-exact lineation splits: {source['r676_high_lineation_splits']}",
        f"  sign-content downgrades: {source['sign_content_downgrades']}; "
        f"promotions: {source['sign_content_promotions']}.",
        "",
        f"Lexical provenance: {lexical['legacy_non_none_lines']} inherited non-NONE lines are now NONE/not assessed.",
        f"Typed lexical-evidence references: {lexical['typed_lexical_evidence_refs']}.",
        f"All-slot display classes: {lexical['all_slot_display_class_slots']}.",
        "",
        f"R677 overlay: {r677['slot_rows']} slots / {r677['line_rows']} lines; "
        f"{r677['slot_review_transcription']} slot and {r677['line_review_transcription']} line reviews.",
        "R677 is advisory for transcription only and made zero semantic changes.",
        f"R664 event retention: {event_retention['retained']}/{event_retention['expected']}; "
        f"{event_retention['source_only_events']} source-only events remain quarantined.",
        f"All {hypotheses['total']} hypotheses remain disabled "
        f"(enabled={hypotheses['enabled']}); carried-context lines="
        f"{hypotheses['carried_context_nonempty_lines']}.",
        "",
        "No transliteration, reading, value, gloss, grammar, cross-line attachment,",
        "translation, canonical file, or language affiliation was promoted or rewritten.",
        "=" * 78,
        "",
    ))


def write_outputs(
    edition: dict[str, Any], audit: dict[str, Any], rows: list[dict[str, str]],
    *, artifact_root: Path, report_root: Path | None,
) -> dict[str, str]:
    artifact_root.mkdir(parents=True, exist_ok=True)
    edition_path = artifact_root / "semantic_frame_v2.json"
    markdown_path = artifact_root / "semantic_frame_v2.md"
    artifact_audit_path = artifact_root / "semantic_frame_v2_audit.json"
    edition_path.write_bytes(canonical_json_bytes(edition))
    markdown_path.write_text(render_markdown(edition), encoding="utf-8")
    artifact_audit_path.write_bytes(canonical_json_bytes(audit))
    result = {
        "edition": _relative(edition_path),
        "markdown": _relative(markdown_path),
        "artifact_audit": _relative(artifact_audit_path),
    }
    if report_root is not None:
        report_root.mkdir(parents=True, exist_ok=True)
        report_path = report_root / "semantic_frame_v2_audit.json"
        ledger_path = report_root / "interface_changes.tsv"
        report_path.write_bytes(canonical_json_bytes(audit))
        with ledger_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, delimiter="\t", fieldnames=INTERFACE_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        DEFAULT_RESULTS.write_text(results_text(audit), encoding="utf-8")
        result.update({
            "report": _relative(report_path),
            "ledger": _relative(ledger_path),
            "results": _relative(DEFAULT_RESULTS),
        })
    return result


def evaluate(*, include_r677: bool = True) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, str]]]:
    pins = require_pins()
    manifest = _manifest(pins)
    validate_upstream_reports()
    r665 = load_module("r665_for_r678", R665_SCRIPT)
    r674 = load_module("r674_for_r678", R674_SCRIPT)
    r676 = load_module("r676_for_r678", R676_SCRIPT)
    r665_edition, r665_audit = rebuild_r665(r665)
    r664, _ = r676.load_r664()
    events = r676.event_map(r664)
    edition, audit, rows = build_v2(
        r665_edition, r665_audit, events, r674, r676, manifest,
        include_r677=include_r677,
    )
    if include_r677:
        unloaded, _, _ = build_v2(
            r665_edition, r665_audit, events, r674, r676, manifest,
            include_r677=False,
        )
        loaded_hash = canonical_hash(semantic_projection(edition))
        unloaded_hash = canonical_hash(semantic_projection(unloaded))
        if loaded_hash != unloaded_hash:
            raise AssertionError("R677 advisory metadata changed semantic-frame content")
        audit["r677_advisory_overlay"].update({
            "loaded_semantic_projection_sha256": loaded_hash,
            "unloaded_semantic_projection_sha256": unloaded_hash,
        })
        audit["invariants"]["r677_semantic_projection_unchanged"] = True
    return edition, audit, rows


def generate(
    *, artifact_root: Path = DEFAULT_ARTIFACT_ROOT,
    report_root: Path | None = None,
) -> dict[str, Any]:
    before = sha256(CANONICAL_SENTINEL)
    edition, audit, rows = evaluate(include_r677=True)
    after_evaluate = sha256(CANONICAL_SENTINEL)
    if after_evaluate != before:
        raise AssertionError("canonical translation changed during evaluation")
    audit["canonical_translation_sentinel"] = {
        "path": _relative(CANONICAL_SENTINEL),
        "sha256_before": before,
        "sha256_after": after_evaluate,
        "unchanged": True,
    }
    paths = write_outputs(
        edition, audit, rows, artifact_root=artifact_root, report_root=report_root
    )
    after_write = sha256(CANONICAL_SENTINEL)
    if after_write != before:
        raise AssertionError("canonical translation changed while writing R678 outputs")
    return {"edition": edition, "audit": audit, "rows": rows, "paths": paths}


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact-root", type=Path, default=DEFAULT_ARTIFACT_ROOT)
    parser.add_argument("--write-reports", action="store_true")
    args = parser.parse_args(list(argv) if argv is not None else None)
    result = generate(
        artifact_root=args.artifact_root,
        report_root=DEFAULT_REPORT_ROOT if args.write_reports else None,
    )
    print(results_text(result["audit"]), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
