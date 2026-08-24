"""R675 -- SIGLA SNAPSHOT-MISMATCH FORENSIC AUDIT.

Audit contract
--------------
Question
    Does the historical 802-document / 5,144-attestation SigLA claim describe
    the committed ``data/sigla/database.js`` witness, a decoder/filtering
    artefact, or a different source snapshot?
Method
    Re-decode both OCaml-Marshal blobs with the r664 decoder; validate the
    entire document map, canonical attestation arrays, occurrence-index and
    confidence/flag fields; separate the local hydrated byte file from the
    Git-tracked blob; reconcile the historical registry against a pinned
    primary-source extractor description; and localise only the part of the
    document delta supported by the committed Zolden-derived tables.
Evidence classes
    ``DIRECT_LOCAL`` is recomputed from committed files. ``DIRECT_PINNED`` is
    a frozen observation from an exact public GitHub commit/blob and includes
    a recheckable URL. ``INFERENCE`` is explicitly labelled and never silently
    promoted to an exact historical diff.
Claim ceiling
    This round may diagnose snapshot identity and data provenance.  It cannot
    reconstruct the absent historical bytes, assign every changed document or
    sign, or promote a transcription, reading, value, gloss, grammar, or
    language affiliation.
Randomness / software
    None; deterministic; Python stdlib only.  Schema version 1.0.

Outputs
-------
``reports/r675/sigla_snapshot_mismatch_audit.json``
``reports/r675/snapshot_delta_candidates.tsv``
``analysis/r675_sigla_snapshot_mismatch_audit_results.txt``
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


REPO = Path(__file__).resolve().parents[1]
SIGLA_DB = REPO / "data/sigla/database.js"
CORPUS_SOURCES = REPO / "data/provenance/corpus_sources.tsv"
ZOLDEN_DOCS = REPO / "data/external/zolden/sigla_docs.tsv"
ZOLDEN_SIGNS = REPO / "data/external/zolden/sigla_signs.tsv"
R664_SCRIPT = REPO / "analysis/r664_source_critical_alignment.py"
R635_SCRIPT = REPO / "analysis/r635_sigla_2026_remainder_reconciliation.py"

OUT_DIR = REPO / "reports/r675"
OUT_JSON = OUT_DIR / "sigla_snapshot_mismatch_audit.json"
OUT_TSV = OUT_DIR / "snapshot_delta_candidates.tsv"
OUT_TEXT = REPO / "analysis/r675_sigla_snapshot_mismatch_audit_results.txt"

SCHEMA_VERSION = "1.0"

# Pinned primary evidence, inspected at the exact public commit below.
# The repository deliberately gitignores both data/database.js and the derived
# data/sigla_corpus.json.  All seven public commits (initial release through
# this tip) return 404 for both paths.  The README and extractor are therefore
# evidence ABOUT the absent snapshot, not copies of it.
UPSTREAM_REPOSITORY = (
    "ChristosTsirkas/corpus-validation-for-undeciphered-scripts-linear-a"
)
UPSTREAM_COMMIT = "26c1dab15189cd924edf83a55ed10cc982f13b32"
UPSTREAM_INITIAL_COMMIT = "46e7c1297f7b7e5b31aa2a66cdeeb05367111e7b"
UPSTREAM_README_BLOB = "bf17019be084313854f8b5c0ae246b34da16fc12"
UPSTREAM_EXTRACTOR_BLOB = "33a24a27af6e067b19cdb3d85b02da45ace71bb4"
UPSTREAM_README_URL = (
    "https://github.com/ChristosTsirkas/"
    "corpus-validation-for-undeciphered-scripts-linear-a/blob/"
    f"{UPSTREAM_COMMIT}/data/README.md"
)
UPSTREAM_EXTRACTOR_URL = (
    "https://github.com/ChristosTsirkas/"
    "corpus-validation-for-undeciphered-scripts-linear-a/blob/"
    f"{UPSTREAM_COMMIT}/src/extract_sigla.py"
)
UPSTREAM_PUBLIC_COMMITS = [
    "46e7c1297f7b7e5b31aa2a66cdeeb05367111e7b",
    "d5d1e5bb17327ee8905bfb3b99b222193623f2d7",
    "2325e2d41e1461b0ad800f22dbdb78b7cc8d8627",
    "64d33e0afaa34392c0091cbbcde94bdb09647f13",
    "35c7f8aa3129e16ea714ba41bad24bcb42b200f1",
    "2c176f8db0310c988357bcaf50d653cfe2b06c3a",
    "26c1dab15189cd924edf83a55ed10cc982f13b32",
]
HISTORICAL_OUTPUT_SHA256 = (
    "7e2157090b847a1bafccd2a7465babd8a9c9b4f7de5b28ce22ecf9ce3f5106b8"
)
HISTORICAL_COUNTS = {
    "documents": 802,
    "attestations": 5144,
    "confident": 4712,
    "doubtful": 44,
    "unreadable_or_unclassified": 388,
    "erasures": 104,
    "ghosts": 7,
}

# Frozen GitHub history observation for this repository.  The 100 consecutive
# master commits from 2026-08-08 through 2026-08-24 (including r636, where the
# historical hash was registered) all returned this one Git blob.  The same
# blob is present at the file-introduction commit.  This is deliberately
# metadata only: the historical cc624... payload was never substituted into
# the tracked path.
LINA_TRACKED_BLOB = "d0787664fb0fb5a9cebdc311bf59d4d355467c29"
LINA_FILE_INTRODUCTION_COMMIT = "15cb2b9e3e071640412ac22c0fa4acc1c3815293"
LINA_R636_COMMIT = "a8f8db60ff737af8c3bdfe4b1e63be9cee5ad292"
LINA_HISTORY_WINDOW = {
    "commits_checked": 100,
    "newest_commit": "2702bc54ec072cf0c11c5bafc5f6eb51125a28f9",
    "newest_date": "2026-08-24T19:00:48Z",
    "oldest_commit": "5c8fa481d57d11154211a564b92f94cae6ce2199",
    "oldest_date": "2026-08-08T04:41:34Z",
}

THERAN_2026_FACES = {
    "THE 7a", "THE 7b", "THE 8", "THE 9", "THE 10", "THE 11", "THE 12"
}


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    prefix = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(prefix + data).hexdigest()


def canonicalise_terminal_newlines(data: bytes) -> bytes:
    """Return tracked-source bytes independent of outer CR/LF transport."""
    return data.rstrip(b"\r\n") + b"\n"


def historical_registry_claim(r664: Any) -> dict[str, Any]:
    rows = load_tsv(CORPUS_SOURCES)
    claim = r664.sigla_provenance_claim(rows)
    return claim


def validate_map(root: Any, block_type: type) -> dict[str, int]:
    seen: set[int] = set()

    def visit(node: Any, low: bytes | None = None,
              high: bytes | None = None) -> tuple[int, int]:
        if node == 0:
            return 0, 0
        if not isinstance(node, block_type) or node.tag != 0 \
                or len(node.fields) != 5:
            raise ValueError("invalid OCaml map node")
        if id(node) in seen:
            raise ValueError("cycle or shared node in OCaml map spine")
        seen.add(id(node))
        left, key, option, right, stored_height = node.fields
        if not isinstance(key, bytes):
            raise ValueError("non-byte document-map key")
        if low is not None and key <= low:
            raise ValueError("document map violates lower bound")
        if high is not None and key >= high:
            raise ValueError("document map violates upper bound")
        if not isinstance(option, block_type) or option.tag != 0 \
                or len(option.fields) != 1:
            raise ValueError("unexpected document option wrapper")
        left_height, left_n = visit(left, low, key)
        right_height, right_n = visit(right, key, high)
        expected_height = max(left_height, right_height) + 1
        if stored_height != expected_height:
            raise ValueError("stored OCaml map height is inconsistent")
        if abs(left_height - right_height) > 2:
            raise ValueError("OCaml map balance invariant violated")
        return expected_height, left_n + right_n + 1

    height, nodes = visit(root)
    return {"nodes": nodes, "height": height, "unique_spine_nodes": len(seen)}


def audit_current_witness(r664: Any) -> tuple[dict[str, Any], set[str]]:
    local_bytes = SIGLA_DB.read_bytes()
    # Canonicalise only the run of transport-level CR/LF bytes after the JS
    # source.  This reproduces the tracked Git blob whether a checkout has one
    # terminal LF or a file hydrator appended more.  None of these outer bytes
    # belongs to either embedded Marshal literal.
    tracked_bytes = canonicalise_terminal_newlines(local_bytes)

    text = local_bytes.decode("utf-8")
    js_variables = re.findall(r"var\s+([A-Za-z_$][\w$]*)\s*=", text)
    if js_variables != ["signs", "data"]:
        raise ValueError(f"unexpected database.js variables: {js_variables}")

    blobs: dict[str, dict[str, Any]] = {}
    decoded: dict[str, Any] = {}
    readers: dict[str, Any] = {}
    for name in ("signs", "data"):
        raw = r664.js_marshaled_bytes(text, name)
        reader = r664.OcamlMarshalReader(raw)
        decoded[name] = reader.decode()
        readers[name] = reader
        blobs[name] = {
            "raw_bytes": len(raw),
            "payload_bytes": reader.data_length,
            "declared_objects": reader.declared_objects,
            "decoded_object_table_entries": len(reader.objects),
            "size32": reader.size32,
            "size64": reader.size64,
            "consumed_to_eof": reader.pos == len(raw),
            "sha256": sha256_bytes(raw),
        }

    data_root = decoded["data"]
    if not isinstance(data_root, r664.Block) or data_root.tag != 0 \
            or len(data_root.fields) != 1:
        raise ValueError("data root is not the one-field document-map root")
    map_audit = validate_map(data_root.fields[0], r664.Block)
    entries = list(r664.walk_map(data_root.fields[0]))
    if len(entries) != map_audit["nodes"]:
        raise ValueError("map traversal count differs from validated spine")

    raw_keys: list[str] = []
    option_ids: set[int] = set()
    document_ids: set[int] = set()
    occurrence_ids: set[int] = set()
    confidence = Counter()
    position = Counter()
    empty_docs: list[str] = []
    index_gap_docs: list[dict[str, Any]] = []
    metadata_mismatches: list[str] = []

    for key, option in entries:
        if not isinstance(key, bytes):
            raise ValueError("non-byte key after map validation")
        raw_id = key.decode("utf-8", "replace")
        raw_keys.append(raw_id)
        option_ids.add(id(option))
        document = option.fields[0]
        if not isinstance(document, r664.Block) or document.tag != 0 \
                or len(document.fields) != 5:
            raise ValueError(f"unexpected document record for {raw_id}")
        document_ids.add(id(document))
        metadata = document.fields[0]
        if not isinstance(metadata, r664.Block) or len(metadata.fields) < 2 \
                or metadata.fields[1] != key:
            metadata_mismatches.append(raw_id)
        flat = document.fields[4]
        if not isinstance(flat, r664.Block):
            raise ValueError(f"canonical attestation array absent for {raw_id}")
        if not flat.fields:
            empty_docs.append(raw_id)
        indices: list[int] = []
        for occurrence in flat.fields:
            if not isinstance(occurrence, r664.Block) \
                    or occurrence.tag != 0 or len(occurrence.fields) != 8:
                raise ValueError(f"malformed canonical attestation in {raw_id}")
            if id(occurrence) in occurrence_ids:
                raise ValueError("canonical attestation object shared across documents")
            occurrence_ids.add(id(occurrence))
            number = occurrence.fields[2]
            if not isinstance(number, int):
                raise ValueError(f"non-integer occurrence index in {raw_id}")
            indices.append(number)

            label = occurrence.fields[1]
            if isinstance(label, r664.Block) and len(label.fields) == 2:
                if bool(label.fields[1]):
                    confidence["confident"] += 1
                else:
                    confidence["doubtful"] += 1
            else:
                confidence["unreadable_or_unclassified"] += 1
            if bool(occurrence.fields[4]):
                confidence["erasures"] += 1
            if bool(occurrence.fields[6]):
                confidence["ghosts"] += 1

            bounds = occurrence.fields[3]
            if not isinstance(bounds, r664.Block) or len(bounds.fields) != 2:
                raise ValueError(f"unknown position structure in {raw_id}")
            if isinstance(bounds.fields[0], r664.Block) \
                    and len(bounds.fields[0].fields) == 2:
                position["word_assigned"] += 1
            elif isinstance(bounds.fields[0], int):
                position["nonword_or_ungrouped"] += 1
            else:
                raise ValueError(f"unknown boundary variant in {raw_id}")

        if len(indices) != len(set(indices)):
            raise ValueError(f"duplicate occurrence index in {raw_id}")
        if indices:
            missing = sorted(set(range(1, max(indices) + 1)) - set(indices))
            if missing:
                index_gap_docs.append({"document": raw_id, "missing": missing})

    norm_groups: dict[str, list[str]] = defaultdict(list)
    for raw_id in raw_keys:
        norm_groups[r664.norm_id(raw_id)].append(raw_id)
    collisions = [
        {"normalised_id": key, "raw_ids": values}
        for key, values in sorted(norm_groups.items()) if len(values) > 1
    ]

    attestation_total = sum(confidence[key] for key in (
        "confident", "doubtful", "unreadable_or_unclassified"
    ))
    if attestation_total != len(occurrence_ids):
        raise ValueError("confidence census does not exhaust attestations")
    if sum(position.values()) != attestation_total:
        raise ValueError("position census does not exhaust attestations")

    result = {
        "evidence_class": "DIRECT_LOCAL",
        "path": str(SIGLA_DB.relative_to(REPO)),
        "tracked_canonical_bytes": len(tracked_bytes),
        "tracked_canonical_sha256": sha256_bytes(tracked_bytes),
        "tracked_canonical_git_blob_sha1": git_blob_sha1(tracked_bytes),
        "tracked_blob_matches_frozen_github_observation":
            git_blob_sha1(tracked_bytes) == LINA_TRACKED_BLOB,
        "transport_newline_normalisation": {
            "policy": "STRIP_TRAILING_CR_LF_BYTES_THEN_APPEND_ONE_LF",
            "scope": "OUTSIDE_EMBEDDED_MARSHAL_LITERALS",
            "marshal_payload_affected": False,
        },
        "javascript_variables": js_variables,
        "marshal_blobs": blobs,
        "data_root": {"tag": data_root.tag, "fields": len(data_root.fields)},
        "map": {
            **map_audit,
            "raw_keys": len(raw_keys),
            "unique_raw_keys": len(set(raw_keys)),
            "unique_option_objects": len(option_ids),
            "unique_document_objects": len(document_ids),
            "metadata_key_mismatches": metadata_mismatches,
            "empty_attestation_documents": sorted(empty_docs),
            "normalisation_collision_groups": collisions,
            "normalisation_collision_group_count": len(collisions),
        },
        "attestations": {
            "canonical_total": attestation_total,
            "unique_canonical_objects": len(occurrence_ids),
            **{key: confidence[key] for key in (
                "confident", "doubtful", "unreadable_or_unclassified",
                "erasures", "ghosts"
            )},
            "word_assigned": position["word_assigned"],
            "nonword_or_ungrouped": position["nonword_or_ungrouped"],
            "documents_with_occurrence_index_gaps": index_gap_docs,
            "duplicate_occurrence_indices_within_document": 0,
        },
        "decoder_exhaustion": {
            "all_declared_objects_decoded": all(
                item["declared_objects"] == item["decoded_object_table_entries"]
                for item in blobs.values()),
            "both_payloads_consumed_to_eof": all(
                item["consumed_to_eof"] for item in blobs.values()),
            "all_map_nodes_reached": len(entries) == map_audit["nodes"],
            "all_canonical_attestations_counted": True,
            "frontend_lexical_filter_applied_to_primary_count": False,
        },
    }
    return result, set(raw_keys)


def known_release_faces(r635: Any) -> set[str]:
    return {face for target in r635.TARGETS for face in target[2]} \
        | THERAN_2026_FACES


def audit_derived_delta(current_ids: set[str], r635: Any) \
        -> tuple[dict[str, Any], list[dict[str, Any]]]:
    docs = load_tsv(ZOLDEN_DOCS)
    signs = load_tsv(ZOLDEN_SIGNS)
    zolden_ids = {row["id"] for row in docs}
    zolden_only = sorted(zolden_ids - current_ids)
    current_only = sorted(current_ids - zolden_ids)
    release_faces = known_release_faces(r635)
    sign_counts = Counter(row["doc"] for row in signs)

    rows = []
    for doc_id in zolden_only:
        registered_release = doc_id in release_faces
        rows.append({
            "document_id": doc_id,
            "in_committed_map": "false",
            "in_zolden_derived": "true",
            "registered_2026_release_face": str(registered_release).lower(),
            "zolden_word_sign_rows": sign_counts[doc_id],
            "evidence_status": (
                "REGISTERED_2026_RELEASE_FACE"
                if registered_release else "LATER_DERIVED_ONLY_UNCLASSIFIED"
            ),
        })

    zolden_only_word_signs = sum(sign_counts[item] for item in zolden_only)
    summary = {
        "evidence_class": "DIRECT_LOCAL_WITH_INFERENCE_CEILING",
        "zolden_documents": len(zolden_ids),
        "current_documents": len(current_ids),
        "intersection": len(zolden_ids & current_ids),
        "zolden_only_documents": len(zolden_only),
        "current_only_documents": len(current_only),
        "zolden_only_ids": zolden_only,
        "registered_2026_release_faces_total": len(release_faces),
        "registered_release_faces_present_in_current":
            sorted(release_faces & current_ids),
        "registered_release_faces_absent_from_current":
            sorted(release_faces - current_ids),
        "zolden_only_registered_release_faces": sum(
            item in release_faces for item in zolden_only),
        "zolden_only_other_ids": sorted(set(zolden_only) - release_faces),
        "zolden_word_sign_rows_on_zolden_only_ids": zolden_only_word_signs,
        "historical_minus_current_attestations":
            HISTORICAL_COUNTS["attestations"] - 4942,
        "unaccounted_if_nested_addition_model":
            HISTORICAL_COUNTS["attestations"] - 4942 - zolden_only_word_signs,
        "interpretation": (
            "The exact 30-ID cardinality match and 29 registered release "
            "faces strongly localise the document difference.  Because the "
            "historical raw snapshot is absent and the Zolden table omits "
            "54 current IDs plus non-word signs, this is not an exact "
            "snapshot diff and cannot prove a purely additive history."
        ),
        "exact_historical_delta_reconstructed": False,
    }
    return summary, rows


def build_report() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    r664 = load_module("r675_r664", R664_SCRIPT)
    r635 = load_module("r675_r635", R635_SCRIPT)
    current, current_ids = audit_current_witness(r664)
    registry = historical_registry_claim(r664)
    if registry["claimed_documents"] != HISTORICAL_COUNTS["documents"] \
            or registry["claimed_sign_attestations"] != \
            HISTORICAL_COUNTS["attestations"]:
        raise ValueError("historical registry counts changed")
    derived, delta_rows = audit_derived_delta(current_ids, r635)

    historical = {
        "evidence_class": "DIRECT_PINNED_AND_LOCAL_REGISTRY",
        "registry_source_id": registry["source_id"],
        "retrieval_date": "2026-08-09",
        "raw_database_sha256": registry["claimed_database_sha256"],
        "generated_sigla_corpus_sha256": HISTORICAL_OUTPUT_SHA256,
        "hash_scope_warning": (
            "cc624... hashes raw database.js; 7e215... hashes generated "
            "sigla_corpus.json. They are different artefacts."
        ),
        "counts": HISTORICAL_COUNTS,
        "primary_source": {
            "repository": UPSTREAM_REPOSITORY,
            "commit": UPSTREAM_COMMIT,
            "initial_release_commit": UPSTREAM_INITIAL_COMMIT,
            "readme_blob_sha1": UPSTREAM_README_BLOB,
            "extractor_blob_sha1": UPSTREAM_EXTRACTOR_BLOB,
            "readme_url": UPSTREAM_README_URL,
            "extractor_url": UPSTREAM_EXTRACTOR_URL,
            "readme_statement": (
                "Expected generated result: 802 documents and 5144 "
                "attestations; a different result means SigLA changed."
            ),
            "count_semantics": (
                "document-map entries and every eight-field attestation in "
                "document field 4; same population definition as r664/r675"
            ),
            "public_commits_checked": UPSTREAM_PUBLIC_COMMITS,
            "raw_database_path_present_in_any_checked_commit": False,
            "generated_corpus_path_present_in_any_checked_commit": False,
            "absence_reason": (
                "Both paths are explicitly gitignored and the README says "
                "third-party corpus data are not redistributed."
            ),
        },
    }

    history = {
        "evidence_class": "DIRECT_PINNED_GITHUB_METADATA",
        "tracked_path": "data/sigla/database.js",
        "file_introduction_commit": LINA_FILE_INTRODUCTION_COMMIT,
        "tracked_git_blob_at_introduction": LINA_TRACKED_BLOB,
        "r636_registry_commit": LINA_R636_COMMIT,
        "history_window": LINA_HISTORY_WINDOW,
        "distinct_git_blobs_in_100_commit_window": [LINA_TRACKED_BLOB],
        "r636_commit_inside_checked_window": True,
        "claimed_cc624_payload_committed_at_tracked_path": False,
        "scope": (
            "The relevant Aug 8-24 window is exhaustive at 100 consecutive "
            "master commits and the introduction commit is checked. This "
            "does not assert that SHA-256 content can be searched as a Git "
            "object identifier; cc624... is not a Git SHA-1."
        ),
    }

    current_counts = {
        key: current["attestations"][key]
        for key in ("confident", "doubtful", "unreadable_or_unclassified",
                    "erasures", "ghosts")
    }
    aggregate_delta = {
        "documents": HISTORICAL_COUNTS["documents"] - current["map"]["nodes"],
        "attestations": HISTORICAL_COUNTS["attestations"]
            - current["attestations"]["canonical_total"],
        **{
            key: HISTORICAL_COUNTS[key] - current_counts[key]
            for key in current_counts
        },
    }

    report = {
        "round": "r675",
        "schema_version": SCHEMA_VERSION,
        "question": (
            "What explains the registered 802/5144 versus committed "
            "772/4942 SigLA mismatch?"
        ),
        "current_committed_witness": current,
        "historical_snapshot_claim": historical,
        "repository_history": history,
        "aggregate_historical_minus_current": aggregate_delta,
        "derived_document_localisation": derived,
        "diagnosis": {
            "status": "HISTORICAL_SNAPSHOT_SUPERSEDED",
            "decoder_or_frontend_undercount": False,
            "byte_hash_note": (
                "Canonicalising only terminal transport CR/LF bytes "
                "reproduces tracked SHA-256 229024... / Git blob d078.... "
                "Such outer newlines do not affect either embedded Marshal "
                "payload or the 772/4942 logical counts. The tracked raw "
                "witness is not historical cc624...."
            ),
            "logical_count_note": (
                "The pinned primary extractor counts the same map entries "
                "and field-4 attestations and reports 802/5144 plus a distinct "
                "generated-output hash. The 30/202 difference is therefore a "
                "two-snapshot logical-data difference, not whitespace, word "
                "filtering, normalisation, or incomplete Marshal traversal."
            ),
            "delta_membership_status": "PARTIALLY_LOCALISED_NOT_RECONSTRUCTED",
            "claim_ceiling": (
                "Exact historical per-document/sign changes require the "
                "cc624... raw bytes or its 7e215... generated output. Neither "
                "is present in the checked Git histories."
            ),
            "translation_or_value_promotions": 0,
        },
        "invariants": {
            "different_raw_snapshot_hashes":
                historical["raw_database_sha256"] !=
                current["tracked_canonical_sha256"],
            "historical_output_hash_not_mislabelled_as_raw_hash":
                historical["raw_database_sha256"] !=
                historical["generated_sigla_corpus_sha256"],
            "tracked_blob_reproduced_after_terminal_newline_canonicalisation":
                current["tracked_blob_matches_frozen_github_observation"],
            "current_map_and_attestations_fully_exhausted": all((
                current["decoder_exhaustion"]["all_declared_objects_decoded"],
                current["decoder_exhaustion"]["both_payloads_consumed_to_eof"],
                current["decoder_exhaustion"]["all_map_nodes_reached"],
                current["decoder_exhaustion"]["all_canonical_attestations_counted"],
            )),
            "historical_raw_or_output_available_for_exact_diff": False,
            "no_translation_or_value_promotion": True,
        },
    }
    return report, delta_rows


def write_outputs(report: dict[str, Any], rows: list[dict[str, Any]]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    fields = [
        "document_id", "in_committed_map", "in_zolden_derived",
        "registered_2026_release_face", "zolden_word_sign_rows",
        "evidence_status",
    ]
    with OUT_TSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, delimiter="\t", fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    current = report["current_committed_witness"]
    historical = report["historical_snapshot_claim"]
    delta = report["aggregate_historical_minus_current"]
    derived = report["derived_document_localisation"]
    lines = [
        "=" * 78,
        "R675 -- SIGLA SNAPSHOT-MISMATCH FORENSIC AUDIT",
        "=" * 78,
        "",
        "Verdict: HISTORICAL_SNAPSHOT_SUPERSEDED.",
        "",
        f"Tracked witness: {current['map']['nodes']} documents / "
        f"{current['attestations']['canonical_total']} attestations.",
        f"Historical generated snapshot: {historical['counts']['documents']} "
        f"documents / {historical['counts']['attestations']} attestations.",
        f"Aggregate delta: +{delta['documents']} documents / "
        f"+{delta['attestations']} attestations "
        f"(+{delta['confident']} confident, +{delta['doubtful']} doubtful, "
        f"+{delta['unreadable_or_unclassified']} unreadable; "
        f"+{delta['erasures']} erasures, +{delta['ghosts']} ghosts).",
        "",
        "Decoder exhaustion: both Marshal payloads reach EOF; declared object",
        "tables match; the balanced map has 772 unique raw keys and all 4,942",
        "canonical field-4 attestations are counted. The primary population",
        "includes 3,286 word-assigned plus 1,656 non-word/ungrouped signs.",
        "Normalised-ID collisions are diagnostic aliases and do not collapse",
        "the 772 raw map keys. Two occurrence-index gaps account for at most two",
        "indices, not the 202-attestation difference.",
        "",
        f"Byte provenance: tracked canonical SHA-256 "
        f"{current['tracked_canonical_sha256']} / Git blob "
        f"{current['tracked_canonical_git_blob_sha1']}. Terminal transport",
        "CR/LF bytes are canonicalised to one LF; these outer bytes do not",
        "affect embedded Marshal payloads or logical counts. Historical raw",
        "cc624... and generated JSON 7e215... are",
        "different artefacts and neither is the tracked witness.",
        "",
        f"History: 100 consecutive LinA commits "
        f"({LINA_HISTORY_WINDOW['oldest_date']} through",
        f"{LINA_HISTORY_WINDOW['newest_date']}), including r636, retain",
        f"Git blob {LINA_TRACKED_BLOB}; the introduction commit has the same blob.",
        "The upstream validation repository explicitly gitignores database.js",
        "and sigla_corpus.json; neither exists in any of its seven public commits.",
        f"Pinned source: {UPSTREAM_README_URL}",
        "",
        f"Partial localisation: the later derived table has exactly "
        f"{derived['zolden_only_documents']} IDs absent from the committed map;",
        f"{derived['zolden_only_registered_release_faces']} are registered 2026",
        f"release faces and the remaining ID is "
        f"{', '.join(derived['zolden_only_other_ids'])}. They carry "
        f"{derived['zolden_word_sign_rows_on_zolden_only_ids']} word-sign rows;",
        f"{derived['unaccounted_if_nested_addition_model']} of the 202-attestation",
        "aggregate difference remain non-word signs and/or other snapshot edits",
        "under a nested-addition model. This is cardinality concordance, not an",
        "exact historical diff, because the historical raw/output is absent.",
        "",
        "No transcription, reading, value, gloss, grammar, or affiliation was",
        "promoted.",
        "=" * 78,
    ]
    OUT_TEXT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    report, rows = build_report()
    write_outputs(report, rows)
    print(OUT_TEXT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
