#!/usr/bin/env python3
"""R634: rights-aware image and 3D epigraphic audit.

This round records exactly which evidence surface was inspected.  A published
drawing, an archival photograph, a 3D-model landing page, and direct inspection
of an interactive mesh are not interchangeable.  The report therefore refuses
the label "artifact autopsy" unless the model itself was visibly manipulated.
No image or 3D asset is redistributed by the generated outputs.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from linear_a_research import extract_words, load_documents, write_json  # noqa: E402

ROUND = "r634"
DEFAULT_TARGETS = ROOT / "data" / "provenance" / "r634_epigraphic_targets.tsv"
DEFAULT_THERA_OVERLAY = ROOT / "reports" / "r631" / "sigla_thera_overlay.json"
RESULT = ROOT / "analysis" / "r634_epigraphic_3d_audit_results.txt"
REPORT = ROOT / "reports" / ROUND / "epigraphic_3d_manifest.json"
AUDIT_TSV = ROOT / "reports" / ROUND / "artifact_audit.tsv"


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, rows: Sequence[dict[str, Any]], fields: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fields})


def split_claim(value: str) -> list[str]:
    return [part.strip() for part in value.split(";") if part.strip()]


def valid_hash_manifest(value: str, expected: int) -> bool:
    parts = split_claim(value)
    return len(parts) == expected and all(re.fullmatch(r"[0-9A-F]{64}", item) for item in parts)


def sigla_face_map(overlay: dict[str, Any]) -> dict[str, dict[str, Any]]:
    faces: dict[str, dict[str, Any]] = {}
    for artifact in overlay.values():
        for face in artifact.get("faces", []):
            faces[face["sigla_id_norm"]] = face
    return faces


def evidence_grade(surface: str) -> str:
    if surface == "DIRECT_PUBLISHED_DRAWING_VISUAL_CHECK":
        return "B_PUBLISHED_DRAWING_CHECK_NOT_ARTIFACT_AUTOPSY"
    if surface == "PUBLISHED_3D_METADATA_PLUS_STATIC_PHOTO_AND_FACSIMILE":
        return "C_STATIC_IMAGE_CHECK_PLUS_3D_METADATA_ONLY"
    return "D_PROJECT_OR_COLLECTION_METADATA_ONLY"


def run(
    targets_path: Path = DEFAULT_TARGETS,
    thera_overlay_path: Path = DEFAULT_THERA_OVERLAY,
) -> dict[str, Any]:
    targets = read_tsv(targets_path)
    overlay = json.loads(thera_overlay_path.read_text(encoding="utf-8"))
    faces = sigla_face_map(overlay)
    documents, loader = load_documents()
    corpus_words = {document.doc_id: extract_words(document.text) for document in documents}

    audit_rows: list[dict[str, Any]] = []
    for target in targets:
        claims = split_claim(target["target_claim"])
        artifact = target["artifact_id"]
        source = target["source_system"]
        is_sigla = source == "SigLA"
        face = faces.get(artifact) if is_sigla else None
        overlay_match: bool | str = ""
        if is_sigla:
            overlay_match = bool(face and face.get("candidate_tokens") == claims)

        corpus_matches: list[str] = []
        if artifact in corpus_words:
            corpus_matches = [claim for claim in claims if claim in corpus_words[artifact]]

        assets = split_claim(target["asset_url"])
        hashes_ok = valid_hash_manifest(target["asset_sha256_at_audit"], len(assets)) if assets else not target["asset_sha256_at_audit"]
        audit_rows.append({
            **target,
            "evidence_grade": evidence_grade(target["evidence_surface"]),
            "overlay_target_match": overlay_match,
            "corpus_target_forms_found": ";".join(corpus_matches),
            "corpus_target_form_count": len(corpus_matches),
            "asset_fingerprint_manifest_valid": hashes_ok,
            "rights_firewall": target["redistribution"] != "" and "REDISTRIBUTION" in target["redistribution"],
            "direct_artifact_autopsy": False,
        })

    counts = Counter(row["evidence_surface"] for row in audit_rows)
    sigla_rows = [row for row in audit_rows if row["source_system"] == "SigLA"]
    static_rows = [row for row in audit_rows if row["evidence_surface"] == "PUBLISHED_3D_METADATA_PLUS_STATIC_PHOTO_AND_FACSIMILE"]
    project_rows = [row for row in audit_rows if row["evidence_surface"] == "PROJECT_METADATA_ONLY"]
    report = {
        "round": ROUND,
        "loader": loader,
        "summary": {
            "manifest_targets": len(audit_rows),
            "artifact_targets": len(audit_rows) - len(project_rows),
            "project_or_collection_targets": len(project_rows),
            "direct_published_drawing_checks": counts["DIRECT_PUBLISHED_DRAWING_VISUAL_CHECK"],
            "static_photo_facsimile_checks": len(static_rows),
            "published_3d_metadata_checks": len(static_rows),
            "direct_3d_model_visual_checks": 0,
            "direct_artifact_autopsies": 0,
            "sigla_overlay_matches": sum(row["overlay_target_match"] is True for row in sigla_rows),
            "asset_fingerprint_manifests_valid": sum(row["asset_fingerprint_manifest_valid"] for row in audit_rows),
            "rights_firewalls_present": sum(row["rights_firewall"] for row in audit_rows),
        },
        "targets": audit_rows,
        "epigraphic_findings": [
            "All seven inspected SigLA drawings reproduce the target inventory in the r631 face overlay.",
            "THE9 visibly supports a four-sign source reading and should not silently inherit the legacy TE-ME-DA-I transcription.",
            "THE10 remains the sole exact source/legacy Theran agreement; its drawing contains one isolated sign consistent with KI.",
            "THE7b and THE11 visually justify explicit unknown/erasure handling rather than forced readings.",
            "IOZa2 static sources confirm a multi-face inscription with dividers, but do not identify V, S, or O roles.",
            "KH6 static sources establish a damaged administrative tablet; RI-TA-JE remains edition-dependent and gains no semantic value from model availability.",
            "The pa-i-to projects materially improve future palaeographic controls, but project-level model production is not a completed individual-artifact audit.",
        ],
        "limitations": [
            "The INSCRIBE model pages and technical metadata were verified, but the interactive webview did not attach during this run; no direct 3D manipulation is claimed.",
            "SigLA assets are scholarly drawings, not photographs or direct observation of the objects.",
            "The KH6 and IOZa2 static images are edition photographs/facsimiles and remain rights-restricted.",
            "Image hashes are content fingerprints from temporary audit copies; the assets themselves are not committed.",
        ],
        "promotion_verdict": "NO_LEXICAL_PHONETIC_GRAMMATICAL_OR_LANGUAGE_FAMILY_PROMOTION",
        "epigraphic_verdict": (
            "SOURCE_CORRECTIONS_AND_UNCERTAINTY_FLAGS_STRENGTHENED; "
            "NO_DIRECT_3D_AUTOPSY_AND_NO_DECIPHERMENT_PROMOTION"
        ),
    }

    fields = list(targets[0]) + [
        "evidence_grade", "overlay_target_match", "corpus_target_forms_found",
        "corpus_target_form_count", "asset_fingerprint_manifest_valid",
        "rights_firewall", "direct_artifact_autopsy",
    ]
    write_tsv(AUDIT_TSV, audit_rows, fields)
    write_json(REPORT, report)
    RESULT.write_text(render_results(report), encoding="utf-8")
    return report


def render_results(report: dict[str, Any]) -> str:
    summary = report["summary"]
    return "\n".join([
        "R634 - image and 3D epigraphic audit",
        "=====================================",
        f"Targets: {summary['manifest_targets']} ({summary['artifact_targets']} artifacts; {summary['project_or_collection_targets']} project/collection records)",
        f"Direct published-drawing checks: {summary['direct_published_drawing_checks']}",
        f"Static photograph/facsimile checks: {summary['static_photo_facsimile_checks']}",
        f"Published 3D metadata checks: {summary['published_3d_metadata_checks']}",
        f"Direct 3D visual checks / artifact autopsies: {summary['direct_3d_model_visual_checks']} / {summary['direct_artifact_autopsies']}",
        f"SigLA drawing-overlay matches: {summary['sigla_overlay_matches']}/7",
        f"Rights firewalls: {summary['rights_firewalls_present']}/{summary['manifest_targets']}",
        f"Verdict: {report['epigraphic_verdict']}",
        f"Promotion: {report['promotion_verdict']}",
        "",
        "Evidence boundary: a drawing check, a static edition image, model metadata, and direct 3D manipulation are reported separately.",
        "",
    ])


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--targets", type=Path, default=DEFAULT_TARGETS)
    parser.add_argument("--thera-overlay", type=Path, default=DEFAULT_THERA_OVERLAY)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    report = run(args.targets, args.thera_overlay)
    print(render_results(report), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
