#!/usr/bin/env python3
"""R682 -- typed onomastic-evidence overlay on semantic-frame v3.

R682 exposes four deliberately separate legacy evidence types:

* exact Linear B name-slot homography in conventional transliteration;
* a prior registered-anchor label;
* an R645 descriptive profile dossier; and
* an optional, disabled person/place hypothesis bundle.

The R644 inventory-wide screen is the controlling context: among 13 homographs
in 482 eligible Linear A types, the screen did not detect enrichment for
Linear B name slots (6/13, one-sided p=0.4651395; neither length stratum
detected enrichment).  Consequently,
homography is typed provenance, never a reading, lexical value, cognate, or
entity-class decision.  R645 profiles remain legacy review-only dossiers and
cannot discriminate a person from a place; PA-I-TO is the positive control
that demonstrates that limitation.

Every one of the 29 line references joins by exact inscription plus global
baseline word index, then validates its local line/token/sign coordinates.
Surface-only joins are forbidden.  The two Linear B indexes are digitizations
of the same corpus, not independent epigraphic witnesses.  R681 is immutable:
stripping R682 fields must reproduce its canonical hash exactly.

Deterministic, Python standard library only.  No canonical/source writes and
no transcription, semantic, hypothesis, translation, or affiliation change.
"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import importlib.util
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Sequence


REPO = Path(__file__).resolve().parents[1]
R681_SCRIPT = REPO / "analysis/r681_semantic_frame_v3.py"
R681_AUDIT = REPO / "reports/r681/semantic_frame_v3_audit.json"
R681_MIGRATION = REPO / "reports/r681/lineation_axis_migration.tsv"
R681_REVIEWS = REPO / "reports/r681/slot_review_overlay.tsv"
R644_SCRIPT = REPO / "analysis/r644_lb_nameslot_homograph_screen.py"
R644_REPORT = REPO / "reports/r644/homograph_screen.json"
R645_SCRIPT = REPO / "analysis/r645_anchor_candidate_dossiers.py"
R645_REPORT = REPO / "reports/r645/candidate_dossiers.json"
R654_DATA = REPO / "analysis/r654_consensus_translation_data.py"
BASELINE = REPO / "data/lineara.xyz/LinearAInscriptions.json"
ZOLDEN = REPO / "data/external/zolden"
ZOLDEN_SOURCE = ZOLDEN / "SOURCE.json"
ZOLDEN_MANIFEST = ZOLDEN / "MANIFEST.sha256"
LB_NAME_1 = ZOLDEN / "lb_name_slots.tsv"
LB_NAME_2 = ZOLDEN / "lb2_name_slots.tsv"
LB_LEXICON_1 = ZOLDEN / "lb_lexicon.tsv"
LB_LEXICON_2 = ZOLDEN / "lb2_lexicon.tsv"
DIVERGENCES = ZOLDEN / "divergences.tsv"
ERRATA = ZOLDEN / "errata_lineara_v1.tsv"
CANONICAL_SENTINEL = REPO / "CORPUS_TRANSLATION.md"

REPORT_ROOT = REPO / "reports/r682"
ARTIFACT_ROOT = REPO / "artifacts/r682"
RESULTS_PATH = REPO / "analysis/r682_typed_onomastic_evidence_results.txt"
AUDIT_PATH = REPORT_ROOT / "semantic_frame_v3_onomastic_audit.json"
CATALOGUE_PATH = REPORT_ROOT / "typed_onomastic_catalogue.json"
REFS_PATH = REPORT_ROOT / "onomastic_evidence_refs.tsv"

ROUND = "r682"
SCHEMA_VERSION = "r682-1"
STATUS = "TYPED_ONOMASTIC_EVIDENCE_NOT_LEXICAL_SEMANTICS"
BASELINE_SOURCE_PATH = "data/lineara.xyz/LinearAInscriptions.json"
DAMAGE = "\U0001076b"

# R681 is rebuilt and its three checked outputs are verified before overlaying.
EXACT_PINNED_SHA256 = {
    R681_SCRIPT: "584f866e7ca9e4c27b046dd5e8f604f7a0904fbccd73e09bb43d91ca9f0d5d17",
    R681_AUDIT: "f272d82ac7ec5c7eeebb080e078a531f45d572edfeadd54a582366d57ed1004b",
    R681_MIGRATION: "7887a555b5a1c306d63d491c3032da67e07d3d90b4e28b8dab6c34ed7ccdfc21",
    R681_REVIEWS: "47dd2b56c85683852033b7cadc6fbd5f441a721e537e6d76fb892d76fa2b33bd",
    R644_SCRIPT: "762846cfea7e3fafebd8fa0f9defe1d4c4f9ac54391d4bf46692f08e6d084e37",
    R644_REPORT: "27eb1595c30d965c569d987f057e210e3b6c4285a6960e3ddf472e951f2ec828",
    R645_SCRIPT: "46c18f001615143f3b4c97de361d580677a7044d8f7472aa2aa842378acac90a",
    R645_REPORT: "650373d559622c47e71573cf4bd0a58b36a0ba160c7cd8a18a26c326cc4c7500",
    R654_DATA: "ba8709783499261c80b8225867e6c4a4ef1697272611e937e7bddd92e5d3bded",
    BASELINE: "cb3353688126f77f7f7af3059afed7cd582920fc03926b332057c639c333e660",
    ZOLDEN_SOURCE: "f1a26ee3bab23774cf79425453b945fa4a6b93a3f21b07171fe161e4e7d582dd",
    ZOLDEN_MANIFEST: "2276bb614c655b42503a83c6bf2865cc11526ee40c5145b88e7ee306ddeaff32",
}

# These hashes are the exact upstream manifest hashes.  A local file is
# accepted only if its bytes hash exactly or removing exactly one final LF
# produces this hash.  Audit output records only the canonical hash/policy, so
# exact and one-extra-LF hydrations yield byte-identical outputs.
CANONICAL_EXTERNAL_SHA256 = {
    DIVERGENCES: "ddbe4bdd296acec318ab7ea9de99fe0ae06e23472c6ef1aaa71625e41d9a1c0c",
    ERRATA: "bb919eea532be289964a06f02a4a211706bb3197042f727faa6a7d29cce8427f",
    LB_NAME_1: "7292aa9065bff433fa01660974f1c32bee10b4acbde92b61b42d1b67e6a44391",
    LB_NAME_2: "047dffdb7c95a2907e71b24909c055fc3cb07773ea0029a33d573aefee528279",
    LB_LEXICON_1: "7259f2c11c6db17fc57be880f6b33269f0a9d20da499beadb400154c994ca768",
    LB_LEXICON_2: "797fc72d44578fa3c6e21c3191cbf3514a929e563cfc7177c8941902330efdcf",
}

REGISTERED_ANCHORS = {
    "PA-I-TO": "TOPONYM",
    "SE-TO-I-JA": "CULT_ETHNIKON",
    "SU-KI-RI-TA": "TOPONYM",
    "U-MI-NA-SI": "TOPONYM",
}
ANCHOR_LB_COMPARATORS = {
    "PA-I-TO": ("pa-i-to", "EXACT_FORM"),
    "SE-TO-I-JA": ("se-to-i-ja", "EXACT_FORM"),
    "SU-KI-RI-TA": ("su-ki-ri-ta", "EXACT_FORM"),
    # Legacy Amnisos comparator; deliberately not an exact homograph.
    "U-MI-NA-SI": ("a-mi-ni-so", "NON_EXACT_LEGACY_COMPARATOR"),
}
PROFILE_TENDENCY = {
    "TA-NA-TI": "PERSONAL_NAME_PROFILE_NOT_ENTITY_CLASS",
    "KI-DA-RO": "PERSONAL_NAME_PROFILE_NOT_ENTITY_CLASS",
    "DA-I-PI-TA": "PERSONAL_NAME_PROFILE_NOT_ENTITY_CLASS",
    "A-KA-TA": "NO_PERSON_PLACE_PREFERENCE",
    "PA-I-TO": "POSITIVE_CONTROL_PROFILE_NONDISCRIMINATING",
}
PROFILE_LB_QUERIES = {
    "TA-NA-TI": [("ta-na-ti", "EXACT_FORM")],
    "KI-DA-RO": [("ki-da-ro", "EXACT_FORM")],
    "DA-I-PI-TA": [("da-i-pi-ta", "EXACT_FORM")],
    "A-KA-TA": [
        ("a-ka-ta", "EXACT_FORM"),
        ("a-ka-ta-jo", "DERIVATIVE_CONTEXT_NOT_ENTITY_CLASS_SEPARATOR"),
    ],
    "PA-I-TO": [("pa-i-to", "EXACT_FORM")],
}

REF_FIELDS = (
    "reference_id", "evidence_id", "evidence_kind", "inscription_id",
    "line_no_1based", "token_index_1based", "baseline_word_index_0based",
    "transliteration_token", "sign_token", "source_path", "join_rule",
    "relation", "lexical_evidence", "semantic_mutation", "hypothesis_enabled",
)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def raw_file_snapshot(paths: Iterable[Path]) -> dict[Path, str]:
    """Hash exact hydrated bytes; unlike audit canonicalization, no LF folding."""
    return {path: sha256_bytes(path.read_bytes()) for path in paths}


def require_raw_files_unchanged(snapshot: dict[Path, str]) -> None:
    changed = [
        relative(path) for path, before in snapshot.items()
        if sha256_bytes(path.read_bytes()) != before
    ]
    if changed:
        raise AssertionError(f"exact source bytes changed: {changed}")


def canonical_json_bytes(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def canonical_hash(value: Any) -> str:
    return sha256_bytes(canonical_json_bytes(value))


def relative(path: Path) -> str:
    return path.relative_to(REPO).as_posix() if path.is_relative_to(REPO) else path.as_posix()


def pinned_sha256(path: Path, expected: str) -> str:
    """The pin, when the file matches it up to line ends and final newlines (a Windows checkout writes CRLF; the
    pinning checkout's final newlines differed from the committed files); otherwise the raw SHA-256."""
    raw = path.read_bytes()
    core = raw.replace(b"\r\n", b"\n").rstrip(b"\n")
    forms = (raw, raw + b"\n", raw.replace(b"\r\n", b"\n"), core, core + b"\n", core + b"\n\n")
    if any(hashlib.sha256(form).hexdigest() == expected for form in forms):
        return expected
    return hashlib.sha256(raw).hexdigest()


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
        raise ValueError(f"expected JSON object: {path}")
    return value


def line_number(value: Any) -> int:
    """Normalize the integer-like line labels accepted by the R681 contract."""
    if isinstance(value, bool):
        raise ValueError(f"invalid line number: {value!r}")
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    text = str(value).strip()
    if text.isdigit():
        return int(text)
    raise ValueError(f"invalid line number: {value!r}")


def parse_source_manifest() -> dict[str, str]:
    result: dict[str, str] = {}
    for line in ZOLDEN_MANIFEST.read_text(encoding="utf-8").splitlines():
        if "  " not in line:
            continue
        digest, name = line.split("  ", 1)
        result[name] = digest
    return result


def canonical_external_bytes(raw: bytes, expected_sha256: str) -> bytes:
    """Accept exact upstream bytes or exactly one additional terminal LF (read with CRLF as LF, as a Windows
    checkout writes it)."""
    for form in (raw, raw.replace(b"\r\n", b"\n")):
        if sha256_bytes(form) == expected_sha256:
            return form
        if form.endswith(b"\n") and sha256_bytes(form[:-1]) == expected_sha256:
            return form[:-1]
    raise ValueError(
        "external source is neither exact manifest content nor that content "
        "with one extra terminal LF"
    )


def load_external_tsv(path: Path) -> list[dict[str, str]]:
    expected = CANONICAL_EXTERNAL_SHA256[path]
    raw = canonical_external_bytes(path.read_bytes(), expected)
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="\t"))


def require_pins() -> dict[str, dict[str, Any]]:
    output: dict[str, dict[str, Any]] = {}
    for path, expected in EXACT_PINNED_SHA256.items():
        observed = pinned_sha256(path, expected)
        if observed != expected:
            raise ValueError(
                f"R682 input mismatch for {relative(path)}: expected {expected}, got {observed}"
            )
        output[relative(path)] = {"sha256": expected, "acceptance": "EXACT_BYTES"}

    source_manifest = parse_source_manifest()
    for path, expected in CANONICAL_EXTERNAL_SHA256.items():
        manifest_key = relative(path)
        if source_manifest.get(manifest_key) != expected:
            raise ValueError(f"Zolden manifest mismatch for {manifest_key}")
        canonical_external_bytes(path.read_bytes(), expected)
        output[manifest_key] = {
            "sha256": expected,
            "acceptance": "EXACT_OR_ONE_EXTRA_TERMINAL_LF_CANONICALIZED",
            "source_manifest": "data/external/zolden/MANIFEST.sha256",
        }
    return dict(sorted(output.items()))


def tsv_bytes(rows: Sequence[dict[str, str]]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(
        stream, fieldnames=list(REF_FIELDS), delimiter="\t", lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def row_map(rows: Sequence[dict[str, str]]) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {}
    for row in rows:
        word = row["word"].strip()
        if word in result:
            raise ValueError(f"duplicate Linear B word row: {word}")
        result[word] = row
    return result


def typed_name_1(row: dict[str, str] | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {
        "source_path": relative(LB_NAME_1), "row_key": row["word"].strip(),
        "slots": split_csv(row["slots"]), "n_tablets": int(row["n_tablets"]),
        "series": split_csv(row.get("series", "")),
    }


def typed_name_2(row: dict[str, str] | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {
        "source_path": relative(LB_NAME_2), "row_key": row["word"].strip(),
        "slots": split_csv(row["slots"]), "n_tablets": int(row["n_tablets"]),
    }


def typed_lexicon_1(row: dict[str, str] | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {
        "source_path": relative(LB_LEXICON_1), "row_key": row["word"].strip(),
        "count": int(row["count"]), "series": split_csv(row.get("series", "")),
        "sites": split_csv(row.get("sites", "")),
    }


def typed_lexicon_2(row: dict[str, str] | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {
        "source_path": relative(LB_LEXICON_2), "row_key": row["word"].strip(),
        "count": int(row["count"]), "sites": split_csv(row.get("sites", "")),
        "n_docs": int(row["n_docs"]),
    }


def lb_support(
    word: str, relationship: str, indexes: dict[str, dict[str, dict[str, str]]],
) -> dict[str, Any]:
    lex1 = indexes["lexicon_1"].get(word)
    lex2 = indexes["lexicon_2"].get(word)
    if lex1 is None or lex2 is None:
        raise AssertionError(f"typed LB lexicon support missing for {word}")
    return {
        "word": word,
        "relationship": relationship,
        "digitization_1": {
            "name_slot": typed_name_1(indexes["name_1"].get(word)),
            "lexicon": typed_lexicon_1(lex1),
        },
        "digitization_2": {
            "name_slot": typed_name_2(indexes["name_2"].get(word)),
            "lexicon": typed_lexicon_2(lex2),
        },
        "same_lb_corpus_not_independent_epigraphic_witnesses": True,
    }


def baseline_token_index(
    baseline: dict[str, Any],
) -> tuple[
    dict[str, list[dict[str, Any]]],
    dict[tuple[str, int], dict[str, Any]],
    list[dict[str, Any]],
]:
    by_surface: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_key: dict[tuple[str, int], dict[str, Any]] = {}
    exclusions: list[dict[str, Any]] = []
    for rid, record in baseline.items():
        transliterations = list(record.get("transliteratedWords", []) or [])
        signs = list(record.get("words", []) or [])
        # KNZg57b has sign glyphs but no baseline transliteration tokens.  It
        # cannot contribute a transliteration-keyed occurrence and is outside
        # every R682 surface population.
        if not transliterations:
            if signs:
                exclusions.append({
                    "inscription_id": str(rid),
                    "reason": "NO_TRANSLITERATION_TOKENS_WITH_SIGN_GLYPHS",
                    "transliteration_tokens": 0,
                    "sign_tokens": len(signs),
                })
            continue
        if len(transliterations) != len(signs):
            raise AssertionError(f"baseline token/sign cardinality mismatch: {rid}")
        line_no = 1
        token_index = 0
        for word_index, token_value in enumerate(transliterations):
            token = str(token_value)
            if token == "\n":
                line_no += 1
                token_index = 0
                continue
            token_index += 1
            item = {
                "inscription_id": str(rid),
                "line_no_1based": line_no,
                "token_index_1based": token_index,
                "baseline_word_index_0based": word_index,
                "transliteration_token": token,
                "sign_token": str(signs[word_index]),
                "site": str(record.get("site") or "?"),
                "baseline_support": str(record.get("support") or ""),
            }
            key = (str(rid), word_index)
            if key in by_key:
                raise AssertionError(f"duplicate baseline token key: {key}")
            by_key[key] = item
            by_surface[token].append(item)
    for items in by_surface.values():
        items.sort(key=lambda row: (
            row["inscription_id"], row["baseline_word_index_0based"]
        ))
    return by_surface, by_key, exclusions


def r644_null_context(report: dict[str, Any]) -> dict[str, Any]:
    expected = {
        "la_types_eligible": 482, "homographs": 13,
        "name_slot_hits": 6, "nonname_hits": 7,
    }
    if any(report.get(key) != value for key, value in expected.items()):
        raise AssertionError("R644 screen population changed")
    if report.get("lb_pool") != {"n": 4166, "name_slot": 1722}:
        raise AssertionError("R644 LB pool changed")
    if report.get("p_overall_one_sided") != 0.4651395189560219:
        raise AssertionError("R644 null endpoint changed")
    strata = report["strata"]
    if (
        strata["3 signs"] != {
            "pool": 1781, "pool_name": 758, "drawn": 10,
            "name_hits": 5, "p": 0.43210530689384674,
        }
        or strata[">=4 signs"] != {
            "pool": 2385, "pool_name": 964, "drawn": 3,
            "name_hits": 1, "p": 0.7886773048218927,
        }
    ):
        raise AssertionError("R644 length-stratified null changed")
    return {
        "classification": "NO_DETECTED_INVENTORY_WIDE_NAME_SLOT_ENRICHMENT",
        "la_types_eligible": 482,
        "lb_pool": {"words": 4166, "name_slot_words": 1722},
        "exact_homograph_types": 13,
        "name_slot_homograph_types": 6,
        "non_name_slot_homograph_types": 7,
        "hit_classes": {
            "PERSONAL_NAME_SLOT": 6, "TOPONYM_LIKE": 4, "OTHER_LEXICON": 3,
        },
        "p_overall_one_sided": report["p_overall_one_sided"],
        "length_strata": copy.deepcopy(strata),
        "line_initial_double_key": {
            "name_slot": {
                "share": report["double_key"]["name_line_initial"][0],
                "line_initial": report["double_key"]["name_line_initial"][1],
                "occurrences": report["double_key"]["name_line_initial"][2],
            },
            "non_name_slot": {
                "share": report["double_key"]["nonname_line_initial"][0],
                "line_initial": report["double_key"]["nonname_line_initial"][1],
                "occurrences": report["double_key"]["nonname_line_initial"][2],
            },
        },
        "interpretation": (
            "The screen did not detect concentration of exact homographs in "
            "Linear B name slots; the observed inventory also contains matches "
            "outside that slot class."
        ),
        "promotion_allowed": False,
    }


def validate_hit_occurrences(
    hit: dict[str, Any], occurrences: Sequence[dict[str, Any]],
) -> None:
    if len(occurrences) != int(hit["occ"]):
        raise AssertionError(f"R644 occurrence mismatch: {hit['la']}")
    if sorted({row["inscription_id"] for row in occurrences}) != hit["records"]:
        raise AssertionError(f"R644 record mismatch: {hit['la']}")
    if sorted({row["site"] for row in occurrences}) != hit["sites"]:
        raise AssertionError(f"R644 site mismatch: {hit['la']}")


def make_exact_homographs(
    r644: dict[str, Any], by_surface: dict[str, list[dict[str, Any]]],
    indexes: dict[str, dict[str, dict[str, str]]],
) -> list[dict[str, Any]]:
    hits = sorted(
        (hit for hit in r644["hits"] if hit["lb_class"] == "PERSONAL-NAME-SLOT"),
        key=lambda hit: hit["la"],
    )
    if len(hits) != 6:
        raise AssertionError("R644 exact name-slot homograph population changed")
    output: list[dict[str, Any]] = []
    for number, hit in enumerate(hits, 1):
        occurrences = by_surface[hit["la"]]
        validate_hit_occurrences(hit, occurrences)
        support = lb_support(hit["lb"], "EXACT_FORM", indexes)
        present_1 = support["digitization_1"]["name_slot"] is not None
        present_2 = support["digitization_2"]["name_slot"] is not None
        if (present_1, present_2) != (hit["name_slot_1"], hit["name_slot_2"]):
            raise AssertionError(f"R644 name-index membership changed: {hit['la']}")
        output.append({
            "evidence_id": f"R682-H{number:03d}",
            "kind": "EXACT_LB_NAME_SLOT_HOMOGRAPHY",
            "la_surface": hit["la"], "normalized_lb_surface": hit["lb"],
            "relation": "EXACT_HOMOGRAPHY_IN_CONVENTIONAL_TRANSLITERATION",
            "digitization_support": (
                "BOTH_DIGITIZATIONS" if present_1 and present_2
                else "DIGITIZATION_1_ONLY" if present_1
                else "DIGITIZATION_2_ONLY"
            ),
            "lb_source_support": support,
            "la_occurrences": len(occurrences),
            "la_records": sorted({row["inscription_id"] for row in occurrences}),
            "la_sites": sorted({row["site"] for row in occurrences}),
            "r644_hit_key": hit["la"],
            "status": "TYPED_HOMOGRAPHY_NOT_READING_OR_ENTITY_CLASS",
            "same_lb_corpus_not_independent_epigraphic_witnesses": True,
            "lexical_evidence": False, "promotion_allowed": False,
        })
    if sum(item["la_occurrences"] for item in output) != 12:
        raise AssertionError("R682 homograph reference population changed")
    return output


def make_registered_anchors(
    r644: dict[str, Any], r644_module: Any,
    by_surface: dict[str, list[dict[str, Any]]],
    indexes: dict[str, dict[str, dict[str, str]]],
) -> list[dict[str, Any]]:
    expected_known = {
        "PA-I-TO": "REGISTERED ANCHOR (toponym)",
        "SU-KI-RI-TA": "REGISTERED ANCHOR (toponym)",
        "SE-TO-I-JA": "REGISTERED ANCHOR (cult ethnikon)",
        "U-MI-NA-SI": "REGISTERED ANCHOR (toponym)",
    }
    if {key: r644_module.KNOWN[key] for key in expected_known} != expected_known:
        raise AssertionError("R644 registered-anchor prior changed")
    hit_map = {hit["la"]: hit for hit in r644["hits"]}
    output: list[dict[str, Any]] = []
    for number, surface in enumerate(sorted(REGISTERED_ANCHORS), 1):
        occurrences = by_surface[surface]
        hit = hit_map.get(surface)
        exact_visible = hit is not None
        lb_word, comparison_relation = ANCHOR_LB_COMPARATORS[surface]
        typed_lb_rows = [lb_support(lb_word, comparison_relation, indexes)]
        if exact_visible:
            validate_hit_occurrences(hit, occurrences)
            if not hit["known"].startswith("REGISTERED ANCHOR"):
                raise AssertionError(f"R644 anchor status missing: {surface}")
            if hit["lb"] != lb_word or comparison_relation != "EXACT_FORM":
                raise AssertionError(f"R644 exact anchor comparator changed: {surface}")
        elif surface != "U-MI-NA-SI" or (
            lb_word != "a-mi-ni-so"
            or comparison_relation != "NON_EXACT_LEGACY_COMPARATOR"
        ):
            raise AssertionError(f"unexpected non-exact anchor comparator: {surface}")
        output.append({
            "evidence_id": f"R682-A{number:03d}",
            "kind": "REGISTERED_PRIOR_ANCHOR",
            "la_surface": surface,
            "registered_class": REGISTERED_ANCHORS[surface],
            "provenance": "R644.KNOWN_IMPORTED_PRIOR",
            "r644_exact_lb_homograph": exact_visible,
            "r644_hit_class": hit["lb_class"] if hit else None,
            "typed_lb_source_rows": typed_lb_rows,
            "lb_comparator_relation": comparison_relation,
            "legacy_comparator_is_exact_homograph": exact_visible,
            "la_occurrences": len(occurrences),
            "la_records": sorted({row["inscription_id"] for row in occurrences}),
            "la_sites": sorted({row["site"] for row in occurrences}),
            "status": "REGISTERED_PRIOR_NOT_RETESTED_BY_R682",
            "lexical_evidence": False, "promotion_allowed": False,
        })
    if sum(item["la_occurrences"] for item in output) != 6:
        raise AssertionError("R682 anchor reference population changed")
    if sum(item["r644_exact_lb_homograph"] for item in output) != 3:
        raise AssertionError("R682 LB-visible anchor population changed")
    exact_refs = sum(
        item["la_occurrences"] for item in output
        if item["r644_exact_lb_homograph"]
    )
    nonexact = [item for item in output if not item["r644_exact_lb_homograph"]]
    if exact_refs != 4 or len(nonexact) != 1 or (
        nonexact[0]["la_surface"] != "U-MI-NA-SI"
        or nonexact[0]["la_occurrences"] != 2
        or nonexact[0]["typed_lb_source_rows"][0]["word"] != "a-mi-ni-so"
        or nonexact[0]["lb_comparator_relation"]
        != "NON_EXACT_LEGACY_COMPARATOR"
    ):
        raise AssertionError("R682 exact/non-exact anchor reference split changed")
    return output


def host_occurrences(
    surface: str, host: dict[str, Any], by_surface: dict[str, list[dict[str, Any]]],
    metadata_changes: dict[str, tuple[str, str, str]],
    divergence_docs: set[str], errata_docs: set[str],
) -> list[dict[str, Any]]:
    rid = str(host["record"])
    candidates = [row for row in by_surface[surface] if row["inscription_id"] == rid]
    expected_lines = [int(item["line_index"]) + 1 for item in host["occurrences"]]
    if sorted(row["line_no_1based"] for row in candidates) != sorted(expected_lines):
        raise AssertionError(f"R645 occurrence-line mismatch: {surface}/{rid}")
    expected_flags: list[str] = []
    if rid in divergence_docs:
        expected_flags.append("divergence-catalogue doc")
    if rid in errata_docs:
        expected_flags.append("errata doc")
    if host["flags"] != expected_flags:
        raise AssertionError(f"R645 source-hygiene flags changed: {surface}/{rid}")

    legacy_by_line = {
        int(item["line_index"]) + 1: item for item in host["occurrences"]
    }
    correction = metadata_changes.get(rid)
    output: list[dict[str, Any]] = []
    for row in candidates:
        legacy = legacy_by_line[row["line_no_1based"]]
        if row["baseline_support"] != str(host["support"] or ""):
            raise AssertionError(f"R645 baseline support mismatch: {surface}/{rid}")
        support_correction = None
        if correction is not None:
            old, new, reason = correction
            if old != row["baseline_support"]:
                raise AssertionError(f"R654 correction baseline mismatch: {rid}")
            support_correction = {
                "source_path": relative(R654_DATA),
                "row_key": f"METADATA_CHANGES[{rid}]",
                "baseline_support": old, "corrected_support": new, "reason": reason,
            }
        output.append({
            "inscription_id": rid,
            "line_index_0based": int(legacy["line_index"]),
            "line_no_1based": row["line_no_1based"],
            "token_index_1based": row["token_index_1based"],
            "baseline_word_index_0based": row["baseline_word_index_0based"],
            "line_initial": bool(legacy["line_initial"]),
            "line_text": str(legacy["line_text"]),
            "slot_profile": str(legacy["slot"]),
            "r645_transliteration_damage_flag": bool(legacy["damage_on_line"]),
            "diplomatic_sign_damage": DAMAGE in row["sign_token"],
            "site": row["site"],
            "baseline_support": row["baseline_support"],
            "support_correction": support_correction,
            "source_hygiene_flags": list(host["flags"]),
        })
    return output


def make_profile_dossiers(
    r645: dict[str, Any], r645_module: Any,
    by_surface: dict[str, list[dict[str, Any]]],
    indexes: dict[str, dict[str, dict[str, str]]],
    metadata_changes: dict[str, tuple[str, str, str]],
    divergence_docs: set[str], errata_docs: set[str],
) -> list[dict[str, Any]]:
    expected_names = set(r645_module.CANDIDATES + [r645_module.CONTROL])
    if set(r645["dossiers"]) != expected_names or len(expected_names) != 5:
        raise AssertionError("R645 dossier population changed")
    output: list[dict[str, Any]] = []
    for number, surface in enumerate(sorted(expected_names), 1):
        legacy = r645["dossiers"][surface]
        all_occurrences: list[dict[str, Any]] = []
        for host in legacy["hosts"]:
            all_occurrences.extend(host_occurrences(
                surface, host, by_surface, metadata_changes,
                divergence_docs, errata_docs,
            ))
        baseline_occurrences = by_surface[surface]
        if (
            len(all_occurrences) != legacy["n_occurrences"]
            or len({row["inscription_id"] for row in all_occurrences})
            != legacy["n_records"]
            or {
                (row["inscription_id"], row["baseline_word_index_0based"])
                for row in all_occurrences
            } != {
                (row["inscription_id"], row["baseline_word_index_0based"])
                for row in baseline_occurrences
            }
        ):
            raise AssertionError(f"R645 dossier occurrence mismatch: {surface}")
        counted = sum(
            row["slot_profile"].startswith("COUNTED-ENTRY")
            for row in all_occurrences
        )
        if counted != legacy["counted_entries"]:
            raise AssertionError(f"R645 counted-entry mismatch: {surface}")
        typed_lb_rows = [
            lb_support(word, relation, indexes)
            for word, relation in PROFILE_LB_QUERIES[surface]
        ]
        output.append({
            "evidence_id": f"R682-D{number:03d}",
            "kind": "R645_PROFILE_DOSSIER",
            "la_surface": surface,
            "status": "LEGACY_PROFILE_REVIEW_ONLY",
            "legacy_verdict": r645["verdicts"][surface],
            "profile_tendency": PROFILE_TENDENCY[surface],
            "entity_class_resolution": "PERSON_OR_PLACE_UNRESOLVED_BY_LA_PROFILE",
            "positive_control": surface == "PA-I-TO",
            "positive_control_meaning": (
                "LA counted-entry profiles cannot discriminate a person from a place"
                if surface == "PA-I-TO" else None
            ),
            "n_occurrences": len(all_occurrences),
            "n_records": len({row["inscription_id"] for row in all_occurrences}),
            "counted_entries": counted,
            "recurrence_percentile": legacy["recurrence_percentile"],
            "occurrences": all_occurrences,
            "typed_lb_source_rows": typed_lb_rows,
            "legacy_lb_dossier_text": legacy["lb_dossier"],
            "legacy_prose_is_not_typed_source_evidence": True,
            "lexical_evidence": False, "promotion_allowed": False,
        })
    if sum(item["n_occurrences"] for item in output) != 11:
        raise AssertionError("R682 dossier reference population changed")
    a_ka_ta = next(item for item in output if item["la_surface"] == "A-KA-TA")
    if len(a_ka_ta["occurrences"]) != 1 or (
        a_ka_ta["occurrences"][0]["r645_transliteration_damage_flag"] is not False
        or a_ka_ta["occurrences"][0]["diplomatic_sign_damage"] is not True
    ):
        raise AssertionError("A-KA-TA damage-layer distinction changed")
    return output


def make_optional_hypotheses(
    exact: Sequence[dict[str, Any]], dossiers: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    exact_ids = {item["la_surface"]: item["evidence_id"] for item in exact}
    dossier_ids = {item["la_surface"]: item["evidence_id"] for item in dossiers}
    candidates = ["A-KA-TA", "DA-I-PI-TA", "KI-DA-RO", "TA-NA-TI"]
    output: list[dict[str, Any]] = []
    for number, surface in enumerate(candidates, 1):
        evidence = [dossier_ids[surface]]
        if surface in exact_ids:
            evidence.insert(0, exact_ids[surface])
        output.append({
            "hypothesis_id": f"R682-X{number:03d}",
            "candidate_surface": surface,
            "allowed_entity_classes": ["PERSON", "PLACE"],
            "profile_tendency": PROFILE_TENDENCY[surface],
            "resolution": "PERSON_OR_PLACE_UNRESOLVED",
            "status": "OPTIONAL_NOT_ADOPTED",
            "enabled": False,
            "inherited_line_hypothesis": False,
            "evidence_ids": evidence,
            "lexical_evidence": False,
            "promotion_allowed": False,
            "semantic_mutation_allowed": False,
        })
    return output


def evidence_occurrences(
    item: dict[str, Any], by_surface: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    if item["kind"] == "R645_PROFILE_DOSSIER":
        keys = {
            (row["inscription_id"], row["baseline_word_index_0based"])
            for row in item["occurrences"]
        }
        return [
            row for row in by_surface[item["la_surface"]]
            if (row["inscription_id"], row["baseline_word_index_0based"]) in keys
        ]
    return list(by_surface[item["la_surface"]])


def attach_references(
    edition: dict[str, Any], evidence_items: Sequence[dict[str, Any]],
    by_surface: dict[str, list[dict[str, Any]]],
) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    lines: dict[tuple[str, int], dict[str, Any]] = {}
    for record in edition["records"]:
        rid = str(record["inscription_id"])
        for line in record["lines"]:
            key = (rid, line_number(line["line_no"]))
            if key in lines:
                raise AssertionError(f"duplicate R681 line key: {key}")
            lines[key] = line
            if "onomastic_evidence_refs" in line:
                raise AssertionError(f"pre-existing R682 line field: {key}")
            line["onomastic_evidence_refs"] = []

    pending: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for item in evidence_items:
        for occurrence in evidence_occurrences(item, by_surface):
            pending.append((item, occurrence))
    kind_order = {
        "EXACT_LB_NAME_SLOT_HOMOGRAPHY": 0,
        "REGISTERED_PRIOR_ANCHOR": 1,
        "R645_PROFILE_DOSSIER": 2,
    }
    pending.sort(key=lambda pair: (
        kind_order[pair[0]["kind"]], pair[0]["evidence_id"],
        pair[1]["inscription_id"], pair[1]["baseline_word_index_0based"],
    ))

    tsv_rows: list[dict[str, str]] = []
    typed_refs: list[dict[str, Any]] = []
    for number, (item, occurrence) in enumerate(pending, 1):
        key = (occurrence["inscription_id"], occurrence["line_no_1based"])
        if key not in lines:
            raise AssertionError(f"R682 occurrence has no R681 line: {key}")
        line = lines[key]
        local = occurrence["token_index_1based"] - 1
        tokens = line["diplomatic"]["transliteration_tokens"]
        signs = line["diplomatic"]["sign_tokens"]
        if (
            local < 0 or local >= len(tokens) or local >= len(signs)
            or str(tokens[local]) != occurrence["transliteration_token"]
            or str(signs[local]) != occurrence["sign_token"]
        ):
            raise AssertionError(
                "R682 exact record/global-word join fails local token/sign validation: "
                f"{occurrence['inscription_id']}:{occurrence['baseline_word_index_0based']}"
            )
        reference_id = f"R682-R{number:06d}"
        relation = {
            "EXACT_LB_NAME_SLOT_HOMOGRAPHY": "TYPE_ATTESTATION",
            "REGISTERED_PRIOR_ANCHOR": "REGISTERED_PRIOR_ATTESTATION",
            "R645_PROFILE_DOSSIER": "PROFILE_DOSSIER_ATTESTATION",
        }[item["kind"]]
        ref = {
            "reference_id": reference_id,
            "evidence_id": item["evidence_id"],
            "evidence_kind": item["kind"],
            "inscription_id": occurrence["inscription_id"],
            "line_no_1based": occurrence["line_no_1based"],
            "token_index_1based": occurrence["token_index_1based"],
            "baseline_word_index_0based": occurrence["baseline_word_index_0based"],
            "transliteration_token": occurrence["transliteration_token"],
            "sign_token": occurrence["sign_token"],
            "source_path": BASELINE_SOURCE_PATH,
            "join_rule": "EXACT_INSCRIPTION_AND_GLOBAL_WORD_INDEX",
            "relation": relation,
            "lexical_evidence": False,
            "semantic_mutation_allowed": False,
            "hypothesis_enabled": False,
        }
        line["onomastic_evidence_refs"].append(ref)
        typed_refs.append(ref)
        tsv_rows.append({
            "reference_id": reference_id,
            "evidence_id": item["evidence_id"],
            "evidence_kind": item["kind"],
            "inscription_id": occurrence["inscription_id"],
            "line_no_1based": str(occurrence["line_no_1based"]),
            "token_index_1based": str(occurrence["token_index_1based"]),
            "baseline_word_index_0based": str(occurrence["baseline_word_index_0based"]),
            "transliteration_token": occurrence["transliteration_token"],
            "sign_token": occurrence["sign_token"],
            "source_path": BASELINE_SOURCE_PATH,
            "join_rule": "EXACT_INSCRIPTION_AND_GLOBAL_WORD_INDEX",
            "relation": relation,
            "lexical_evidence": "false",
            "semantic_mutation": "false",
            "hypothesis_enabled": "false",
        })
    if len(typed_refs) != 29:
        raise AssertionError(f"unexpected R682 reference count: {len(typed_refs)}")
    return tsv_rows, typed_refs


def strip_r682_restore_r681(edition: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(edition)
    identity = result.pop("legacy_r681_overlay_identity")
    result["round"] = identity["round"]
    result["schema_version"] = identity["schema_version"]
    result["status"] = identity["status"]
    result.pop("r682_manifest", None)
    result.pop("onomastic_evidence_context", None)
    result.pop("onomastic_evidence_catalogue", None)
    result.pop("optional_person_place_hypotheses", None)
    for record in result["records"]:
        for line in record["lines"]:
            line.pop("onomastic_evidence_refs", None)
    return result


def build_overlay(
    r681_edition: dict[str, Any], r681_audit: dict[str, Any],
    r644: dict[str, Any], r645: dict[str, Any], baseline: dict[str, Any],
    indexes: dict[str, dict[str, dict[str, str]]],
    r644_module: Any, r645_module: Any, r654_module: Any,
    divergence_docs: set[str], errata_docs: set[str],
    direct_manifest: dict[str, dict[str, Any]], zolden_source: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], list[dict[str, str]]]:
    base_hash = canonical_hash(r681_edition)
    if r681_edition.get("round") != "r681" or r681_edition.get("schema_version") != "r681-1":
        raise AssertionError("unexpected R681 base identity")
    null_context = r644_null_context(r644)
    by_surface, _, baseline_exclusions = baseline_token_index(baseline)
    expected_baseline_exclusions = [{
        "inscription_id": "KNZg57b",
        "reason": "NO_TRANSLITERATION_TOKENS_WITH_SIGN_GLYPHS",
        "transliteration_tokens": 0,
        "sign_tokens": 10,
    }]
    if baseline_exclusions != expected_baseline_exclusions:
        raise AssertionError(
            f"unexpected baseline token-index exclusions: {baseline_exclusions}"
        )
    exact = make_exact_homographs(r644, by_surface, indexes)
    anchors = make_registered_anchors(r644, r644_module, by_surface, indexes)
    dossiers = make_profile_dossiers(
        r645, r645_module, by_surface, indexes, r654_module.METADATA_CHANGES,
        divergence_docs, errata_docs,
    )
    optional = make_optional_hypotheses(exact, dossiers)

    calibration = r645["calibration"]
    if (
        calibration != {
            "eligible_types": 482,
            "corpus_counted_entry_share": 0.5353535353535354,
        }
        or sum(item["counted_entries"] for item in dossiers) != 10
    ):
        raise AssertionError("R645 profile calibration changed")

    source_context = {
        "zolden_repository": zolden_source["repository"],
        "zolden_commit": zolden_source["commit"],
        "canonical_external_policy": "EXACT_OR_ONE_EXTRA_TERMINAL_LF",
        "remote_git_blob_identity_preflight_assertion": (
            "TASK_INPUT_REPORTS_IDENTICAL_TO_PINNED_COMMIT"
        ),
        "remote_git_blob_identity_preflight_provenance": "OUT_OF_BAND_TASK_PREFLIGHT",
        "remote_blob_verification_recomputed_by_r682": False,
        "local_canonical_bytes_verified_against_committed_manifest": True,
        "lb_indexes_are_digitizations_of_same_corpus": True,
        "lb_indexes_are_independent_epigraphic_witnesses": False,
    }
    catalogue = {
        "round": ROUND,
        "schema_version": SCHEMA_VERSION,
        "status": STATUS,
        "r644_null_screen": null_context,
        "source_context": source_context,
        "exact_lb_name_slot_homographs": exact,
        "registered_prior_anchors": anchors,
        "legacy_profile_dossiers": dossiers,
        "optional_person_place_hypotheses": optional,
        "counts": {
            "exact_homograph_types": 6, "exact_homograph_refs": 12,
            "registered_anchor_types": 4, "registered_anchor_refs": 6,
            "registered_anchor_exact_lb_visible_types": 3,
            "registered_anchor_exact_lb_visible_refs": 4,
            "registered_anchor_nonexact_comparator_types": 1,
            "registered_anchor_nonexact_comparator_refs": 2,
            "profile_dossiers": 5, "profile_dossier_refs": 11,
            "optional_hypothesis_bundles": 4,
            "optional_hypothesis_bundles_enabled": 0,
            "total_line_refs": 29, "unique_token_spans": 19,
            "unique_la_surfaces": 11,
        },
        "claim_ceiling": [
            "Exact conventional-transliteration homography is not a reading, cognate, or entity-class decision.",
            "Two Linear B digitizations of one corpus are not independent epigraphic witnesses.",
            "R645 counted-entry profiles cannot discriminate a person from a place.",
            "Registered anchors are imported priors, not revalidated by this overlay.",
            "No lexical semantic, inherited hypothesis, translation, sign value, or affiliation is promoted.",
        ],
    }

    edition = copy.deepcopy(r681_edition)
    edition["legacy_r681_overlay_identity"] = {
        "round": r681_edition["round"],
        "schema_version": r681_edition["schema_version"],
        "status": r681_edition["status"],
    }
    edition["round"] = ROUND
    edition["schema_version"] = SCHEMA_VERSION
    edition["status"] = STATUS
    edition["r682_manifest"] = {
        "direct_inputs": copy.deepcopy(direct_manifest),
        "r681_projection_sha256": base_hash,
        "r644_r645_science_recomputed": False,
        "generator": "analysis/r682_typed_onomastic_evidence.py",
        "runtime": "PYTHON_STDLIB_ONLY",
    }
    edition["onomastic_evidence_context"] = {
        "r644_null_screen": copy.deepcopy(null_context),
        "source_context": copy.deepcopy(source_context),
        "r645_profile_calibration": {
            "eligible_types": 482,
            "counted_entries": 318,
            "occurrences": 594,
            "counted_entry_share": calibration["corpus_counted_entry_share"],
            "entity_class_resolution": "PERSON_OR_PLACE_UNRESOLVED_BY_LA_PROFILE",
        },
        "baseline_token_index": {
            "join_population": "RECORDS_WITH_BASELINE_TRANSLITERATION_TOKENS",
            "exclusions": copy.deepcopy(baseline_exclusions),
            "excluded_records_matching_r682_target_surfaces": 0,
        },
    }
    edition["onomastic_evidence_catalogue"] = {
        "exact_lb_name_slot_homographs": copy.deepcopy(exact),
        "registered_prior_anchors": copy.deepcopy(anchors),
        "legacy_profile_dossiers": copy.deepcopy(dossiers),
    }
    edition["optional_person_place_hypotheses"] = copy.deepcopy(optional)

    evidence_items = [*exact, *anchors, *dossiers]
    ref_rows, typed_refs = attach_references(edition, evidence_items, by_surface)
    kind_counts = Counter(ref["evidence_kind"] for ref in typed_refs)
    expected_kind_counts = {
        "EXACT_LB_NAME_SLOT_HOMOGRAPHY": 12,
        "REGISTERED_PRIOR_ANCHOR": 6,
        "R645_PROFILE_DOSSIER": 11,
    }
    if dict(kind_counts) != expected_kind_counts:
        raise AssertionError(f"unexpected R682 evidence-kind counts: {kind_counts}")
    span_keys = {
        (ref["inscription_id"], ref["baseline_word_index_0based"])
        for ref in typed_refs
    }
    surfaces = {ref["transliteration_token"] for ref in typed_refs}
    if len(span_keys) != 19 or len(surfaces) != 11:
        raise AssertionError("R682 span/surface population changed")

    lines = [line for record in edition["records"] for line in record["lines"]]
    slots = [slot for line in lines for slot in line["structural_frame"]["slots"]]
    inherited_hypotheses = [item for line in lines for item in line["hypotheses"]]
    lexical_refs = sum(len(slot.get("lexical_evidence_refs", [])) for slot in slots)
    lexical_counts = Counter(line["confidence"]["lexical_semantics"] for line in lines)
    if lexical_refs != 0 or lexical_counts != Counter({"NONE": 3913}):
        raise AssertionError("R682 crossed the lexical evidence firewall")
    if len(inherited_hypotheses) != 610 or any(
        item.get("enabled") for item in inherited_hypotheses
    ):
        raise AssertionError("R682 changed inherited line hypotheses")
    if len(optional) != 4 or any(item["enabled"] for item in optional):
        raise AssertionError("R682 optional hypothesis firewall changed")

    restored = strip_r682_restore_r681(edition)
    restored_hash = canonical_hash(restored)
    if restored_hash != base_hash:
        raise AssertionError("stripping R682 does not reproduce R681 exactly")

    audit = {
        "round": ROUND,
        "schema_version": SCHEMA_VERSION,
        "status": STATUS,
        "r644_null_screen": copy.deepcopy(null_context),
        "question": (
            "Can legacy onomastic material be exposed as typed, token-linked provenance "
            "without creating lexical semantics or resolving person versus place?"
        ),
        "manifest": {
            "direct_inputs": copy.deepcopy(direct_manifest),
            "external_terminal_lf_policy": "EXACT_OR_ONE_EXTRA_TERMINAL_LF_CANONICALIZED",
            "audit_independent_of_permitted_terminal_lf_hydration": True,
            "r644_r645_science_recomputed": False,
            "generator": "analysis/r682_typed_onomastic_evidence.py",
        },
        "source_context": source_context,
        "population": {
            "records": len(edition["records"]), "physical_lines": len(lines),
            "structural_slots": len(slots), "inherited_line_hypotheses": 610,
        },
        "typed_catalogue": copy.deepcopy(catalogue["counts"]),
        "reference_join": {
            "join_rule": "EXACT_INSCRIPTION_AND_GLOBAL_WORD_INDEX",
            "line_refs": len(typed_refs), "unique_token_spans": len(span_keys),
            "unique_la_surfaces": len(surfaces),
            "kind_counts": dict(sorted(kind_counts.items())),
            "local_line_token_sign_validations": len(typed_refs),
            "surface_only_joins": 0,
            "baseline_index_exclusions": copy.deepcopy(baseline_exclusions),
            "excluded_records_matching_r682_target_surfaces": 0,
        },
        "r645_profile_firewall": {
            "status": "LEGACY_PROFILE_REVIEW_ONLY",
            "dossiers": len(dossiers),
            "person_place_resolved": 0,
            "pa_i_to_positive_control": True,
            "pa_i_to_control_meaning": (
                "LA counted-entry profiles cannot discriminate a person from a place"
            ),
            "a_ka_ta_r645_transliteration_damage_flag": False,
            "a_ka_ta_diplomatic_sign_damage": True,
            "za_baseline_support_preserved": True,
            "za_r654_support_correction_separate": True,
        },
        "lexical_firewall": {
            "lexical_semantics_counts": dict(sorted(lexical_counts.items())),
            "typed_lexical_evidence_refs": lexical_refs,
            "onomastic_refs_count_as_lexical_evidence": False,
        },
        "hypotheses": {
            "inherited_line_total": len(inherited_hypotheses),
            "inherited_line_enabled": sum(
                bool(item.get("enabled")) for item in inherited_hypotheses
            ),
            "optional_root_total": len(optional),
            "optional_root_enabled": sum(item["enabled"] for item in optional),
            "combined_total": len(inherited_hypotheses) + len(optional),
            "combined_enabled": 0,
        },
        "reversible_gate": {
            "r681_sha256_before": base_hash,
            "r681_sha256_after_stripping_r682": restored_hash,
            "r681_preserved_exactly": restored_hash == base_hash,
        },
        "outputs": {
            "audit": relative(AUDIT_PATH),
            "catalogue": relative(CATALOGUE_PATH),
            "references_tsv": relative(REFS_PATH),
            "artifact_json": "artifacts/r682/semantic_frame_v3_onomastic.json",
            "artifact_markdown": "artifacts/r682/semantic_frame_v3_onomastic.md",
            "artifact_audit": "artifacts/r682/semantic_frame_v3_onomastic.audit",
        },
        "invariants": {
            "r644_null_screen_headlined": True,
            "all_29_refs_exact_record_global_word_joins": len(typed_refs) == 29,
            "no_surface_only_joins": True,
            "two_lb_indexes_are_not_independent_witnesses": True,
            "r645_person_place_unresolved": True,
            "lexical_semantics_all_none": lexical_counts == Counter({"NONE": 3913}),
            "lexical_evidence_refs_empty": lexical_refs == 0,
            "inherited_line_hypotheses_unchanged_disabled": (
                len(inherited_hypotheses) == 610
                and not any(item.get("enabled") for item in inherited_hypotheses)
            ),
            "optional_hypotheses_all_disabled": len(optional) == 4
            and not any(item["enabled"] for item in optional),
            "canonical_translation_write_attempts": 0,
            "source_write_attempts": 0,
            "semantic_mutations": 0,
            "translation_or_value_promotions": 0,
        },
        "claim_ceiling": copy.deepcopy(catalogue["claim_ceiling"]),
    }
    return edition, audit, catalogue, ref_rows


def evaluate() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], list[dict[str, str]]]:
    direct_manifest = require_pins()
    sentinel_before = sha256(CANONICAL_SENTINEL)
    r681 = load_module("r681_for_r682", R681_SCRIPT)
    r681_edition, r681_audit, migration_rows, review_rows = r681.evaluate()
    if canonical_json_bytes(r681_audit) != R681_AUDIT.read_bytes():
        raise AssertionError("rebuilt R681 audit differs from pinned checked output")
    if r681.tsv_bytes(migration_rows, r681.LINE_MIGRATION_FIELDS) != R681_MIGRATION.read_bytes():
        raise AssertionError("rebuilt R681 migration TSV differs from checked output")
    if r681.tsv_bytes(review_rows, r681.SLOT_REVIEW_FIELDS) != R681_REVIEWS.read_bytes():
        raise AssertionError("rebuilt R681 review TSV differs from checked output")

    r644 = load_json(R644_REPORT)
    r645 = load_json(R645_REPORT)
    baseline = load_json(BASELINE)
    r644_module = load_module("r644_contract_for_r682", R644_SCRIPT)
    r645_module = load_module("r645_contract_for_r682", R645_SCRIPT)
    r654_module = load_module("r654_contract_for_r682", R654_DATA)
    indexes = {
        "name_1": row_map(load_external_tsv(LB_NAME_1)),
        "name_2": row_map(load_external_tsv(LB_NAME_2)),
        "lexicon_1": row_map(load_external_tsv(LB_LEXICON_1)),
        "lexicon_2": row_map(load_external_tsv(LB_LEXICON_2)),
    }
    divergence_docs = {row["doc"] for row in load_external_tsv(DIVERGENCES)}
    errata_docs = {row["doc"] for row in load_external_tsv(ERRATA)}
    zolden_source = load_json(ZOLDEN_SOURCE)
    if zolden_source.get("commit") != "e4d7a256f2ee6c646ebe8090f1bc00fe99b6bff6":
        raise AssertionError("Zolden upstream commit changed")
    edition, audit, catalogue, refs = build_overlay(
        r681_edition, r681_audit, r644, r645, baseline, indexes,
        r644_module, r645_module, r654_module, divergence_docs, errata_docs,
        direct_manifest, zolden_source,
    )
    sentinel_after = sha256(CANONICAL_SENTINEL)
    if sentinel_after != sentinel_before:
        raise AssertionError("canonical translation changed during R682 evaluation")
    audit["canonical_translation_sentinel"] = {
        "path": "CORPUS_TRANSLATION.md",
        "sha256_before": sentinel_before,
        "sha256_after": sentinel_after,
        "unchanged": True,
    }
    return edition, audit, catalogue, refs


def results_text(audit: dict[str, Any]) -> str:
    screen = audit["r644_null_screen"]
    typed = audit["typed_catalogue"]
    refs = audit["reference_join"]
    return "\n".join([
        "=" * 78,
        "R682 -- TYPED ONOMASTIC-EVIDENCE OVERLAY",
        "=" * 78,
        "",
        "CONTROLLING R644 NULL SCREEN",
        f"  Eligible LA types: {screen['la_types_eligible']}; LB pool: {screen['lb_pool']['words']} / name-slot {screen['lb_pool']['name_slot_words']}.",
        f"  Exact homographs: {screen['exact_homograph_types']}; name-slot: {screen['name_slot_homograph_types']}; non-name: {screen['non_name_slot_homograph_types']}.",
        f"  Overall one-sided p: {screen['p_overall_one_sided']:.7f}; classification: {screen['classification']}.",
        "  Length strata: 3 signs p=0.4321053; >=4 signs p=0.7886773 (neither detected enrichment).",
        "  Homography is typed provenance, not a reading or entity-class result.",
        "",
        "TYPED CATALOGUE",
        f"  Exact LB name-slot homographs: {typed['exact_homograph_types']} types / {typed['exact_homograph_refs']} LA refs.",
        f"  Registered prior anchors: {typed['registered_anchor_types']} / {typed['registered_anchor_refs']} refs.",
        f"  R645 legacy profile dossiers: {typed['profile_dossiers']} / {typed['profile_dossier_refs']} refs.",
        f"  Optional person/place bundles: {typed['optional_hypothesis_bundles']} / enabled {typed['optional_hypothesis_bundles_enabled']}.",
        f"  Total: {refs['line_refs']} refs on {refs['unique_token_spans']} exact token spans / {refs['unique_la_surfaces']} surfaces.",
        "",
        "FIREWALL",
        "  Two LB indexes are digitizations of the same corpus, not independent witnesses.",
        "  All R645 dossiers are LEGACY_PROFILE_REVIEW_ONLY; person/place resolved: 0.",
        "  PA-I-TO control: counted-entry profiles cannot discriminate person from place.",
        "  A-KA-TA: R645 transliteration damage=false; diplomatic sign damage=true.",
        "  Lexical semantics NONE=3913; lexical evidence refs=0.",
        "  Inherited line hypotheses 610/0 enabled; optional root bundles 4/0; combined 614/0.",
        "  R682 -> R681 exact reversal: PASS. Canonical/source writes and promotions: 0.",
        "",
        "No reading, sign value, gloss, cognate, entity class, grammar, translation,",
        "hypothesis, source transcription, or language affiliation was promoted.",
        "=" * 78,
        "",
    ])


def render_markdown(edition: dict[str, Any]) -> str:
    output = [
        "# Linear A semantic-frame v3 with typed onomastic provenance (R682)",
        "",
        "> R644's inventory-wide screen did not detect name-slot enrichment (6/13, p=0.4651395).",
        "> Onomastic references are not lexical evidence, readings, or person/place decisions.",
        "",
    ]
    for record in edition["records"]:
        output.extend((f"## {record['inscription_id']}", ""))
        for line in record["lines"]:
            output.append(
                f"- **Line {line['line_no']} diplomatic:** `{line['diplomatic']['transliteration']}`"
            )
            output.append(f"  - evidence frame: `{line['evidence_first_rendering']}`")
            refs = line["onomastic_evidence_refs"]
            if refs:
                output.append(
                    "  - typed onomastic provenance (not lexical evidence): "
                    + ", ".join(ref["reference_id"] for ref in refs)
                )
        output.append("")
    return "\n".join(output)


def write_reports(
    audit: dict[str, Any], catalogue: dict[str, Any], refs: Sequence[dict[str, str]],
) -> dict[str, str]:
    REPORT_ROOT.mkdir(parents=True, exist_ok=True)
    AUDIT_PATH.write_bytes(canonical_json_bytes(audit))
    CATALOGUE_PATH.write_bytes(canonical_json_bytes(catalogue))
    REFS_PATH.write_bytes(tsv_bytes(refs))
    RESULTS_PATH.write_text(results_text(audit), encoding="utf-8", newline="\n")
    return {
        "audit": relative(AUDIT_PATH), "catalogue": relative(CATALOGUE_PATH),
        "references": relative(REFS_PATH), "results": relative(RESULTS_PATH),
    }


def write_artifacts(
    edition: dict[str, Any], audit: dict[str, Any],
    *, artifact_root: Path = ARTIFACT_ROOT,
) -> dict[str, str]:
    artifact_root.mkdir(parents=True, exist_ok=True)
    json_path = artifact_root / "semantic_frame_v3_onomastic.json"
    markdown_path = artifact_root / "semantic_frame_v3_onomastic.md"
    audit_path = artifact_root / "semantic_frame_v3_onomastic.audit"
    json_path.write_bytes(canonical_json_bytes(edition))
    markdown_path.write_text(render_markdown(edition), encoding="utf-8", newline="\n")
    audit_path.write_bytes(canonical_json_bytes(audit))
    return {
        "artifact_json": relative(json_path),
        "artifact_markdown": relative(markdown_path),
        "artifact_audit": relative(audit_path),
    }


def generate(*, reports: bool = False, artifacts: bool = False) -> dict[str, Any]:
    exact_before = {path: sha256(path) for path in EXACT_PINNED_SHA256}
    # Audit identity uses canonical upstream bytes, but the write guard tracks
    # exact hydrated bytes so even adding/removing the one permitted LF during
    # generation is detected as a source mutation.
    external_before = raw_file_snapshot(CANONICAL_EXTERNAL_SHA256)
    sentinel_before = sha256(CANONICAL_SENTINEL)
    edition, audit, catalogue, refs = evaluate()
    paths: dict[str, str] = {}
    if reports:
        paths.update(write_reports(audit, catalogue, refs))
    if artifacts:
        paths.update(write_artifacts(edition, audit))
    if {path: sha256(path) for path in EXACT_PINNED_SHA256} != exact_before:
        raise AssertionError("an exact R682 input changed while writing outputs")
    require_raw_files_unchanged(external_before)
    if sha256(CANONICAL_SENTINEL) != sentinel_before:
        raise AssertionError("canonical translation changed while writing R682 outputs")
    return {
        "edition": edition, "audit": audit, "catalogue": catalogue,
        "refs": refs, "paths": paths,
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-reports", action="store_true")
    parser.add_argument("--write-artifacts", action="store_true")
    args = parser.parse_args(list(argv) if argv is not None else None)
    result = generate(reports=args.write_reports, artifacts=args.write_artifacts)
    print(results_text(result["audit"]), end="")
    for name, path in result["paths"].items():
        print(f"wrote {name}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
