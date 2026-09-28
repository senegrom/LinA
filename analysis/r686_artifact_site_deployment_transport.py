#!/usr/bin/env python3
"""R686 -- artifact/site-conditioned deployment-transport calibration.

R662 showed that a global sign-type deployment classifier separates its known
syllabogram and named-logogram controls, and described ``*118`` as
syllabogram-control-like in that global feature space.  R684 correctly records
that the R662 permutation statistic validates the global control separation,
not the classification of any individual target sign.  R686 therefore asks a
narrower, falsification-oriented question: does that descriptive compatibility
transport across physically disjoint site domains after repeated tokens on the
same artifact receive equal total weight?

The controlling panel compares Haghia-Triada tablets with non-Haghia-Triada
tablets.  It uses nine newly and completely specified position/boundary
features, fold-wise training-only scaling and centroids, leave-one-sign-out
known controls, and a joint inventory-label permutation over the paired domain
vectors.  Named sensitivities remain separate.  The report is standalone: it
does not overlay R684, mutate the corpus or edition, or promote a sign class,
value, role, reading, gloss, morpheme, translation, or affiliation.

Only the transliteration, sign-token, record, site, and support layers of the
pinned baseline are used.  The semantic translation layer is never indexed.
The physical-artifact identifier is obtained from the exact pinned R669 helper.

Reports are written only with ``--write-reports``.  Checked writes require at
least 100,000 deterministic permutations; smaller runs require
``--allow-smoke`` and cannot write outputs.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import math
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

import numpy as np


REPO = Path(__file__).resolve().parents[1]
BASELINE = REPO / "data/lineara.xyz/LinearAInscriptions.json"
R661 = REPO / "reports/r661/priority_sign_deployment_modes.json"
R662 = REPO / "reports/r662/sign_deployment_classifier.json"
R663 = REPO / "reports/r663/star118_function_dossier.json"
R669_SCRIPT = REPO / "analysis/r669_la_numbered_sign_masked_recovery.py"
R679_QUEUE = REPO / "reports/r679/transcription_review_queue.tsv"
R684_AUDIT = REPO / "reports/r684/semantic_frame_v3_frontier_audit.json"
R684_REFS = REPO / "reports/r684/opaque_frontier_refs.tsv"
CANONICAL_SENTINEL = REPO / "CORPUS_TRANSLATION.md"

REPORT_ROOT = REPO / "reports/r686"
REPORT_PATH = REPORT_ROOT / "artifact_site_deployment_transport.json"
OCCURRENCE_PATH = REPORT_ROOT / "deployment_occurrence_ledger.tsv"
CONTROL_PATH = REPORT_ROOT / "control_transport_scores.tsv"
TARGET_PATH = REPORT_ROOT / "target_transport_scores.tsv"
FRONTIER_PATH = REPORT_ROOT / "frontier_impact.tsv"
RESULTS_PATH = REPO / "analysis/r686_artifact_site_deployment_transport_results.txt"

ROUND = "r686"
PASS_STATUS = "CROSS_SITE_SYLLABOGRAM_CONTROL_COMPATIBLE_DEPLOYMENT_NOT_INTRINSIC_CLASS"
FAIL_STATUS = "SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN"
OUTPUT_CONTRACT = "STANDALONE_CALIBRATION_NO_R684_EDITION_OR_SCHEMA_OVERLAY"
PERMUTATIONS = 100_000
SEED = 686_662_118
MASK64 = (1 << 64) - 1
ALPHA = 0.05
MIN_ARTIFACTS = 5
MIN_CLASS_RECALL = 0.50
MIN_BALANCED_ACCURACY = 0.50
PRIMARY_PANEL = "PRIMARY_TABLET_ONLY_HT_NON_HT_TRANSPORT"
ALL_SITE_PANEL = "SENSITIVITY_ALL_SUPPORT_HT_NON_HT_TRANSPORT"
STRICT_SUPPORT_PANEL = "SENSITIVITY_STRICT_NON_HT_TABLET_NON_TABLET_TRANSPORT"
FULL_PANEL = "SENSITIVITY_FULL_CORPUS_ARTIFACT_EQUAL_LOO_NON_TRANSPORT"
R679_PANEL = "SENSITIVITY_R679_RECORD_EXCLUSION_PRIMARY_TRANSPORT"
SUBSCRIPT_TRANSLATION = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
NUMBER_RE = re.compile(r"^(?:\d+(?:/\d+)?|\.\d+)$")
UNICODE_FRACTION_RE = re.compile(
    r"^(?:≈\s*)?[⁰¹²³⁴⁵⁶⁷⁸⁹]+⁄[₀₁₂₃₄₅₆₇₈₉]+$"
)
VULGAR_FRACTIONS = frozenset("¼½¾⅐⅑⅒⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞")

FEATURES = (
    "standalone",
    "plus_compound",
    "initial_multi",
    "medial_multi",
    "final_multi",
    "followed_numeral",
    "preceded_numeral",
    "line_initial",
    "line_final",
)

PINNED_SHA256 = {
    BASELINE: "cb3353688126f77f7f7af3059afed7cd582920fc03926b332057c639c333e660",
    R661: "da216c82dff27532df3436fc2107618c38d930d555df6fc77c9b3235c091bc69",
    R662: "28b87f4c76ff1f627296c42622dd1fb75ec096f445b3cbaa6e352ca8fb69143c",
    R663: "66a347783371b288b9a4a81bec8d8479598416c312469fbabffbbbd26e41a0fd",
    R669_SCRIPT: "e0e6325f0934b94d42944a077d4b2bda1ee66abfcb3fb77c4f212bb3ee7347fc",
    R679_QUEUE: "d79aa0f4bd225c785ffd40bd622b0d34ad33379f9cdd1730646f591a2b76a1e7",
    R684_AUDIT: "978b8fd91484630da32750308e23128b7cccaaceb33e5becf05d92117fb22f56",
    R684_REFS: "462904bbb7706d0418492d91ddbaee08003242f70c905a024cd649b3b45215ed",
    CANONICAL_SENTINEL: "71d0240b7e9113e80c3b53825894d0c2910718c5318602fac91c9c02b8fb2383",
}

EXPECTED_TARGET_ORDER = ("*301", "*306", "*118", "*314", "*47", "*333", "*805")
EXPECTED_R662_TARGET_OCCURRENCES = {
    "*301": 290,
    "*306": 23,
    "*118": 26,
    "*314": 6,
    "*47": 9,
    "*333": 3,
    "*805": 4,
}
EXPECTED_STAR118_RECORD_SURFACES = (
    ("HT12", "*118"),
    ("HT13", "DA-SI-*118"),
    ("HT24b", "*118"),
    ("HT24b", "SI+ME-KI-*118"),
    ("HT24b", "*539-*118"),
    ("HT38", "*554-*118"),
    ("HT44a", "I-QA-*118"),
    ("HT70", "QA-*118-SA"),
    ("HT85a", "DA-SI-*118"),
    ("HT96b", "QA-*118-RA-RE"),
    ("HT99b", "DA-SI-*118"),
    ("HT122a", "DA-SI-*118"),
    ("HT131a", "I-QA-*118"),
    ("HT140", "*86-SI-*118-KA"),
    ("KH10", "QA-*118"),
    ("KH88", "*21F-*118"),
    ("KH99", "A-SI-*118"),
    ("KN2", "*118"),
    ("KNZa19", "*118-MI-NA"),
    ("PA1", "A-KU-JU-PA-*118"),
    ("SIZg1", "DA-*118"),
    ("ZA5a", "*21F-*118"),
    ("ZA14", "*21F-*118"),
    ("ZA21a", "*118-MI"),
    ("ARKH1a", "A-SU-MI-*118"),
    ("ARKH2", "ZU-*301-SE-DE-*21F-*118"),
)
EXPECTED_FRONTIER_IDS = (
    "R684-R000014", "R684-R000040", "R684-R000051",
    "R684-R000064", "R684-R000085",
)
EXPECTED_R679_EXPOSED_STAR118_RECORDS = {
    "HT13", "HT85a", "HT99b", "HT122a", "KH99", "ARKH1a",
}

OCCURRENCE_FIELDS = (
    "occurrence_id", "sign", "inventory_role", "record_id",
    "physical_artifact_id", "site", "support", "line_no_1based",
    "token_index_1based", "baseline_word_index_0based",
    "transliteration_token", "sign_token", "sign_token_alignment_status",
    "segment_index_0based",
    "component_index_0based", "occurrence_index_within_token_1based",
    "component_surface", "component_alignment_status", "standalone",
    "plus_compound", "initial_multi", "medial_multi", "final_multi",
    "followed_numeral", "preceded_numeral", "line_initial", "line_final",
    "followed_numeral_class", "preceded_numeral_class",
    "r679_record_exposed", "r684_reference_ids", "semantic_layer_accessed",
    "reading_promotion_allowed",
)

CONTROL_FIELDS = (
    "panel_id", "panel_class", "direction_id", "train_domain", "test_domain",
    "sign", "inventory_class", "train_occurrences", "train_artifacts",
    "test_occurrences", "test_artifacts", "minimum_artifacts_each_domain",
    "eligible", "predicted_control_class", "distance_syllabogram",
    "distance_named_logogram", "margin_named_logogram_positive",
    "minimum_distance", "correct", "fold_train_only_scaling",
    "heldout_sign_excluded_from_scaling_and_centroids",
)

TARGET_FIELDS = (
    "panel_id", "panel_class", "direction_id", "train_domain", "test_domain",
    "target_sign", "historical_r662_occurrences", "train_target_occurrences",
    "train_target_artifacts", "test_target_occurrences", "test_target_artifacts",
    "minimum_test_artifacts", "eligible", "control_direction_gate_pass",
    "predicted_control_class", "distance_syllabogram",
    "distance_named_logogram", "margin_named_logogram_positive",
    "minimum_distance", "syllabogram_empirical_loo_rank_fraction",
    "named_logogram_empirical_loo_rank_fraction",
    "overall_empirical_loo_rank_fraction",
    "syllabogram_rank_numerator", "syllabogram_rank_denominator",
    "named_logogram_rank_numerator", "named_logogram_rank_denominator",
    "overall_rank_numerator", "overall_rank_denominator",
    "target_compatibility_gate_pass", "target_direction_status",
    "named_logogram_exclusion_allowed", "reading_promotion_allowed",
)

FRONTIER_FIELDS = (
    "r684_reference_id", "r686_occurrence_id", "deployment_evidence_id",
    "record_id", "physical_artifact_id", "site", "support",
    "line_no_1based", "token_index_1based", "baseline_word_index_0based",
    "transliteration_token", "sign", "r684_reading_status",
    "r684_role_status", "r686_status", "r686_effect",
    "r684_overlay_written", "reading_promotion_allowed",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def relative(path: Path) -> str:
    return path.relative_to(REPO).as_posix()


def canonical_json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise AssertionError(f"expected JSON object: {relative(path)}")
    return value


def load_tsv(path: Path) -> list[dict[str, str]]:
    return list(csv.DictReader(path.read_text(encoding="utf-8").splitlines(), delimiter="\t"))


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import {relative(path)}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def tsv_bytes(rows: Sequence[dict[str, Any]], fields: Sequence[str]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(fields), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def bool_text(value: bool) -> str:
    return "true" if value else "false"


def float_text(value: float | None) -> str:
    return "" if value is None else f"{value:.12f}"


def pinned_sha256(path: Path, expected: str) -> str:
    """The pin, when the file matches it up to line ends and final newlines (a Windows checkout writes CRLF; the
    pinning checkout's final newlines differed from the committed files); otherwise the raw SHA-256."""
    raw = path.read_bytes()
    core = raw.replace(b"\r\n", b"\n").rstrip(b"\n")
    forms = (raw, raw + b"\n", raw.replace(b"\r\n", b"\n"), core, core + b"\n", core + b"\n\n")
    if any(hashlib.sha256(form).hexdigest() == expected for form in forms):
        return expected
    return hashlib.sha256(raw).hexdigest()


def require_pins() -> dict[str, dict[str, str]]:
    manifest: dict[str, dict[str, str]] = {}
    for path, expected in PINNED_SHA256.items():
        observed = pinned_sha256(path, expected)
        if observed != expected:
            raise AssertionError(
                f"R686 pin mismatch for {relative(path)}: {observed} != {expected}"
            )
        manifest[relative(path)] = {"sha256": expected, "policy": "EXACT_BYTES"}
    return dict(sorted(manifest.items()))


class SplitMix64:
    """Specified 64-bit stream with rejection-sampled uniform integers."""

    def __init__(self, seed: int):
        self.state = seed & MASK64

    def next_u64(self) -> int:
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK64
        value = self.state
        value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & MASK64
        return (value ^ (value >> 31)) & MASK64

    def randbelow(self, upper: int) -> int:
        if upper <= 0:
            raise ValueError(upper)
        limit = (1 << 64) - ((1 << 64) % upper)
        while True:
            value = self.next_u64()
            if value < limit:
                return value % upper

    def sample_subset(self, population: int, selected: int) -> list[int]:
        """Uniform fixed-size subset using Floyd's algorithm."""
        chosen: set[int] = set()
        for upper in range(population - selected, population):
            value = self.randbelow(upper + 1)
            chosen.add(upper if value in chosen else value)
        if len(chosen) != selected:
            raise AssertionError("SplitMix64 fixed-size subset failed")
        return sorted(chosen)


def monte_carlo_summary(exceedances: int, permutations: int) -> dict[str, float | int]:
    """Report +1 Monte Carlo p, with Wilson interval on raw exceedances/n."""
    raw_estimate = exceedances / permutations
    p_add_one = (exceedances + 1) / (permutations + 1)
    z = 1.959963984540054
    denominator = 1.0 + z * z / permutations
    center = (raw_estimate + z * z / (2.0 * permutations)) / denominator
    half = z * math.sqrt(
        raw_estimate * (1.0 - raw_estimate) / permutations
        + z * z / (4.0 * permutations * permutations)
    ) / denominator
    return {
        "exceedances": exceedances,
        "permutations": permutations,
        "raw_exceedance_rate": raw_estimate,
        "p_add_one": p_add_one,
        "wilson_95_lower": max(0.0, center - half),
        "wilson_95_upper": min(1.0, center + half),
    }


def empirical_quantile(counts: Counter[int], population: int, q: float) -> int:
    rank = int(q * (population - 1))
    seen = 0
    for value in sorted(counts):
        seen += counts[value]
        if seen > rank:
            return value
    raise AssertionError("empty empirical distribution")


def normalize_component(value: str) -> str:
    return value.translate(SUBSCRIPT_TRANSLATION).strip()


def numeral_class(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    text = value.strip()
    if NUMBER_RE.fullmatch(text):
        return "ASCII_INTEGER_OR_SIMPLE_FRACTION"
    if UNICODE_FRACTION_RE.fullmatch(text):
        return "UNICODE_SUPERSCRIPT_FRACTION"
    if text in VULGAR_FRACTIONS:
        return "UNICODE_VULGAR_FRACTION"
    numeric_ranges = (
        (0x10107, 0x10133, "AEGEAN_NUMBER_SEQUENCE"),
        (0x10140, 0x1018F, "AEGEAN_FRACTION_SEQUENCE"),
        (0x10740, 0x1075F, "LINEAR_A_FRACTION_SEQUENCE"),
    )
    for lower, upper, class_name in numeric_ranges:
        if (
            text
            and any(lower <= ord(character) <= upper for character in text)
            and all(
                lower <= ord(character) <= upper or character in ", .≈"
                for character in text
            )
        ):
            return class_name
    return None


def is_numeral(value: Any) -> bool:
    return numeral_class(value) is not None


def numeral_inventory_audit(baseline: dict[str, Any]) -> dict[str, Any]:
    if numeral_class("PA3") is not None or numeral_class("TA2") is not None:
        raise AssertionError("alphanumeric control sign misclassified as numeral")
    if numeral_class("¹⁄₂") != "UNICODE_SUPERSCRIPT_FRACTION":
        raise AssertionError("representative Unicode fraction not recognized")
    counts: Counter[str] = Counter()
    surfaces: set[str] = set()
    for record in baseline.values():
        for token in record.get("transliteratedWords") or []:
            class_name = numeral_class(token)
            if class_name is not None:
                counts[class_name] += 1
                surfaces.add(str(token))
    expected = Counter({
        "ASCII_INTEGER_OR_SIMPLE_FRACTION": 1304,
        "UNICODE_SUPERSCRIPT_FRACTION": 320,
        "LINEAR_A_FRACTION_SEQUENCE": 41,
        "UNICODE_VULGAR_FRACTION": 1,
        "AEGEAN_NUMBER_SEQUENCE": 1,
    })
    if counts != expected or len(surfaces) != 161 or sum(counts.values()) != 1667:
        raise AssertionError(
            f"baseline numeral inventory changed: {counts}, surfaces={len(surfaces)}"
        )
    return {
        "tokens": sum(counts.values()),
        "unique_surfaces": len(surfaces),
        "classes": dict(sorted(counts.items())),
        "aegean_fraction_sequence_tokens": counts["AEGEAN_FRACTION_SEQUENCE"],
        "adversarial_pa3_ta2_not_numerals": True,
        "representative_unicode_fraction_recognized": True,
    }


def artifact_census(
    baseline: dict[str, Any], physical_object_id: Callable[[str], str],
) -> dict[str, Any]:
    records: dict[str, list[str]] = defaultdict(list)
    supports: dict[str, set[str]] = defaultdict(set)
    sites: dict[str, set[str]] = defaultdict(set)
    for record_id, record in baseline.items():
        artifact = physical_object_id(record_id)
        records[artifact].append(record_id)
        supports[artifact].add(str(record.get("support") or "UNKNOWN"))
        sites[artifact].add(str(record.get("site") or "UNKNOWN"))
    conflicts = sorted(artifact for artifact, values in supports.items() if len(values) > 1)
    site_conflicts = sorted(artifact for artifact, values in sites.items() if len(values) > 1)
    if (
        len(records) != 1595
        or sum(len(value) > 1 for value in records.values()) != 104
        or conflicts != ["MA1"]
        or sorted(records["MA1"]) != ["MA1a", "MA1b", "MA1c"]
        or supports["MA1"] != {"3-sided bar", "Tablet"}
        or sites["MA1"] != {"Malia"}
        or site_conflicts
    ):
        raise AssertionError("baseline physical-artifact/support census changed")
    return {
        "physical_artifacts": len(records),
        "multi_record_artifacts": sum(len(value) > 1 for value in records.values()),
        "heterogeneous_support_artifacts": len(conflicts),
        "heterogeneous_site_artifacts": len(site_conflicts),
        "support_conflicts": {
            artifact: {
                "records": sorted(records[artifact]),
                "supports": sorted(supports[artifact]),
                "sites": sorted(sites[artifact]),
                "policy": "EXCLUDE_FROM_EVERY_SUPPORT_CONDITIONED_PANEL",
            }
            for artifact in conflicts
        },
    }


def mean_vectors(values: Sequence[Sequence[float]]) -> tuple[float, ...]:
    if not values:
        raise ValueError("cannot average empty vectors")
    return tuple(sum(row[index] for row in values) / len(values) for index in range(len(FEATURES)))


@dataclass(frozen=True)
class PanelSpec:
    panel_id: str
    panel_class: str
    name: str
    domain_a: str
    domain_b: str
    predicate_a: Callable[[dict[str, Any]], bool]
    predicate_b: Callable[[dict[str, Any]], bool]
    excluded_records: frozenset[str] = frozenset()
    excluded_artifacts: frozenset[str] = frozenset()
    cross_domain_transport: bool = True
    controlling: bool = False


def inventory_role(sign: str, syllabograms: set[str], logograms: set[str]) -> str:
    if sign in syllabograms:
        return "KNOWN_SYLLABOGRAM_CONTROL"
    if sign in logograms:
        return "KNOWN_NAMED_LOGOGRAM_CONTROL"
    return "FROZEN_PRIORITY_TARGET"


def build_occurrence_ledger(
    baseline: dict[str, Any], signs: set[str], syllabograms: set[str],
    logograms: set[str], r679_records: set[str], physical_object_id: Callable[[str], str],
) -> list[dict[str, Any]]:
    if len(baseline) != 1721:
        raise AssertionError(f"baseline record count changed: {len(baseline)}")
    rows: list[dict[str, Any]] = []
    occurrence_number = 0
    for record_id in sorted(baseline):
        record = baseline[record_id]
        transliterations = list(record.get("transliteratedWords") or [])
        sign_tokens = list(record.get("words") or [])
        arrays_aligned = len(transliterations) == len(sign_tokens)
        if not arrays_aligned:
            if record_id != "KNZg57b" or len(transliterations) != 0 or len(sign_tokens) != 10:
                raise AssertionError(
                    f"unexpected baseline token/sign array mismatch: {record_id} "
                    f"{len(transliterations)}/{len(sign_tokens)}"
                )
            # The pinned record has no transliteration layer and therefore cannot
            # contribute an authorized transliteration occurrence.  Never zip or
            # infer a transliteration from its ten sign-token entries.
            continue
        line_items: list[tuple[int, Any, Any]] = []
        lines: list[list[tuple[int, Any, Any]]] = []
        for global_index, token in enumerate(transliterations):
            sign_token = sign_tokens[global_index] if arrays_aligned else ""
            if token == "\n":
                if line_items:
                    lines.append(line_items)
                    line_items = []
                continue
            line_items.append((global_index, token, sign_token))
        if line_items:
            lines.append(line_items)

        for line_index, line in enumerate(lines, 1):
            for token_index, (global_index, raw_token, raw_sign_token) in enumerate(line, 1):
                if not isinstance(raw_token, str):
                    continue
                # Preserve the source surface through segmentation.  Normalize
                # only the component identity used to join the frozen sign
                # inventories; otherwise declared subscript normalization would
                # be mislabeled as a raw-exact surface alignment.
                token = raw_token
                segments = token.split("-")
                within_token = 0
                for segment_index, segment in enumerate(segments):
                    components = segment.split("+")
                    for component_index, component_surface in enumerate(components):
                        component = normalize_component(component_surface)
                        if component not in signs:
                            continue
                        within_token += 1
                        occurrence_number += 1
                        multi_segment = len(segments) > 1
                        followed_numeral_class = (
                            numeral_class(line[token_index][1])
                            if token_index < len(line) else None
                        )
                        preceded_numeral_class = (
                            numeral_class(line[token_index - 2][1])
                            if token_index > 1 else None
                        )
                        features = {
                            "standalone": len(segments) == 1 and len(components) == 1,
                            "plus_compound": len(components) > 1,
                            "initial_multi": multi_segment and segment_index == 0,
                            "medial_multi": multi_segment and 0 < segment_index < len(segments) - 1,
                            "final_multi": multi_segment and segment_index == len(segments) - 1,
                            "followed_numeral": followed_numeral_class is not None,
                            "preceded_numeral": preceded_numeral_class is not None,
                            "line_initial": token_index == 1,
                            "line_final": token_index == len(line),
                        }
                        rows.append({
                            "occurrence_id": f"R686-O{occurrence_number:07d}",
                            "sign": component,
                            "inventory_role": inventory_role(component, syllabograms, logograms),
                            "record_id": record_id,
                            "physical_artifact_id": physical_object_id(record_id),
                            "site": str(record.get("site") or "UNKNOWN"),
                            "support": str(record.get("support") or "UNKNOWN"),
                            "line_no_1based": line_index,
                            "token_index_1based": token_index,
                            "baseline_word_index_0based": global_index,
                            "transliteration_token": raw_token,
                            "sign_token": str(raw_sign_token),
                            "sign_token_alignment_status": (
                                "ALIGNED_PARALLEL_ARRAY" if arrays_aligned
                                else "UNAVAILABLE_RECORD_ARRAY_LENGTH_MISMATCH"
                            ),
                            "segment_index_0based": segment_index,
                            "component_index_0based": component_index,
                            "occurrence_index_within_token_1based": within_token,
                            "component_surface": component_surface,
                            "component_alignment_status": (
                                "RAW_EXACT" if component_surface == component
                                else "UNICODE_SUBSCRIPT_NORMALIZED"
                            ),
                            **features,
                            "followed_numeral_class": followed_numeral_class or "NONE",
                            "preceded_numeral_class": preceded_numeral_class or "NONE",
                            "feature_vector": tuple(float(features[name]) for name in FEATURES),
                            "r679_record_exposed": record_id in r679_records,
                            "r684_reference_ids": [],
                            "semantic_layer_accessed": False,
                            "reading_promotion_allowed": False,
                        })
    return rows


def validate_frozen_sources() -> tuple[
    dict[str, Any], dict[str, Any], dict[str, Any], set[str], list[dict[str, str]],
    list[dict[str, str]], dict[str, Any], Callable[[str], str],
]:
    r661 = load_json(R661)
    r662 = load_json(R662)
    if r661.get("round") != "r661" or r661.get("status") != "PASS":
        raise AssertionError("R661 identity/status changed")
    r661_signs = tuple(row["sign"] for row in r661.get("priority_signs", []))
    if set(r661_signs) != set(EXPECTED_TARGET_ORDER) or len(r661_signs) != 7:
        raise AssertionError(f"R661 priority-sign set changed: {r661_signs}")
    if r662.get("round") != "r662" or r662.get("status") != "SCORED":
        raise AssertionError("R662 identity/status changed")
    controls = r662.get("controls", {})
    syllabograms = tuple(controls.get("syllabograms", []))
    logograms = tuple(controls.get("named_logograms", []))
    if len(syllabograms) != 57 or len(logograms) != 9:
        raise AssertionError("R662 frozen control counts changed")
    if set(syllabograms) & set(logograms):
        raise AssertionError("R662 control classes overlap")
    if controls.get("minimum_occurrences") != 5:
        raise AssertionError("R662 historical minimum occurrence count changed")
    historical_features = tuple(controls.get("feature_names", []))
    if len(historical_features) != 17:
        raise AssertionError("R662 historical feature count changed")
    target_rows = r662.get("targets", [])
    target_order = tuple(row["sign"] for row in target_rows)
    target_occurrences = {row["sign"]: row["occurrences"] for row in target_rows}
    if target_order != EXPECTED_TARGET_ORDER or target_occurrences != EXPECTED_R662_TARGET_OCCURRENCES:
        raise AssertionError("R662 target population/counts changed")
    historical_star118 = next(row for row in target_rows if row["sign"] == "*118")
    if historical_star118.get("verdict") != "SYLLABOGRAM_CONTROL_LIKE_DEPLOYMENT":
        raise AssertionError("R662 historical *118 deployment verdict changed")

    r663_source = load_json(R663)
    r663_safe = {
        "target": r663_source.get("target"),
        "census": r663_source.get("census"),
    }
    if r663_safe != {
        "target": "*118",
        "census": {
            "occurrences": 26,
            "positions": {"standalone": 3, "final": 18, "medial": 3, "initial": 2},
            "terminal_types": 12,
            "bare_pairs": 4,
            "repeated_forms": 3,
            "standalone_quantified": 3,
            "animal_cluster": 3,
            "token_types": 18,
            "documents": 24,
            "sites": [
                "Arkhalkhori", "Haghia Triada", "Khania", "Knossos",
                "Papourou", "Sitia", "Zakros",
            ],
            "support_groups": ["LIB_VESSEL", "OTHER", "TABLET"],
        },
    }:
        raise AssertionError("R663 safe *118 census changed")

    queue_rows = load_tsv(R679_QUEUE)
    if len(queue_rows) != 157 or any(row["automatic_change"] != "false" for row in queue_rows):
        raise AssertionError("R679 review-queue contract changed")
    r679_records = {row["inscription_id"] for row in queue_rows}
    if len(r679_records) != 111:
        raise AssertionError(f"R679 unique record count changed: {len(r679_records)}")

    r684_audit = load_json(R684_AUDIT)
    if (
        r684_audit.get("round") != "r684"
        or r684_audit.get("status") != "TYPED_OPAQUE_FRONTIER_EVIDENCE_NOT_READING"
        or r684_audit.get("dependence_context", {}).get(
            "r662_global_sign_type_statistic_is_per_sign_replication"
        ) is not False
    ):
        raise AssertionError("R684 deployment-scope firewall changed")
    r684_refs = load_tsv(R684_REFS)
    if len(r684_refs) != 93:
        raise AssertionError("R684 reference population changed")

    r669 = load_module("r669_for_r686", R669_SCRIPT)
    examples = {
        "HT9a": "HT9", "HT9b": "HT9", "GO2r": "GO2",
        "GO2v": "GO2", "HTWa1001": "HTWa1001",
    }
    if {key: r669.physical_object_id(key) for key in examples} != examples:
        raise AssertionError("R669 physical-object collapse semantics changed")
    return (
        r661, r662, r663_safe, r679_records, queue_rows, r684_refs, r684_audit,
        r669.physical_object_id,
    )


def align_star118_and_frontier(
    ledger: list[dict[str, Any]], r684_refs: Sequence[dict[str, str]],
    r679_queue_rows: Sequence[dict[str, str]],
) -> tuple[list[dict[str, Any]], list[dict[str, str]], dict[str, Any]]:
    star118 = [row for row in ledger if row["sign"] == "*118"]
    observed_surfaces = tuple(
        sorted((row["record_id"], row["transliteration_token"]) for row in star118)
    )
    if observed_surfaces != tuple(sorted(EXPECTED_STAR118_RECORD_SURFACES)):
        raise AssertionError(f"*118 exact occurrence surfaces changed: {observed_surfaces}")
    artifacts = {row["physical_artifact_id"] for row in star118}
    records = {row["record_id"] for row in star118}
    site_occurrences = Counter(row["site"] for row in star118)
    site_artifacts: dict[str, set[str]] = defaultdict(set)
    support_occurrences = Counter(row["support"] for row in star118)
    support_artifacts: dict[str, set[str]] = defaultdict(set)
    for row in star118:
        site_artifacts[row["site"]].add(row["physical_artifact_id"])
        support_artifacts[row["support"]].add(row["physical_artifact_id"])
    if len(star118) != 26 or len(records) != 24 or len(artifacts) != 24:
        raise AssertionError("*118 occurrence/record/artifact counts changed")
    if site_occurrences != Counter({
        "Haghia Triada": 14, "Khania": 3, "Zakros": 3, "Arkhalkhori": 2,
        "Knossos": 2, "Papourou": 1, "Sitia": 1,
    }):
        raise AssertionError(f"*118 site occurrence counts changed: {site_occurrences}")
    if {key: len(value) for key, value in site_artifacts.items()} != {
        "Haghia Triada": 12, "Khania": 3, "Zakros": 3, "Arkhalkhori": 2,
        "Knossos": 2, "Papourou": 1, "Sitia": 1,
    }:
        raise AssertionError("*118 site artifact counts changed")
    if support_occurrences != Counter({"Tablet": 21, "Stone vessel": 4, "Stone object": 1}):
        raise AssertionError(f"*118 support occurrence counts changed: {support_occurrences}")
    if {key: len(value) for key, value in support_artifacts.items()} != {
        "Tablet": 19, "Stone vessel": 4, "Stone object": 1,
    }:
        raise AssertionError("*118 support artifact counts changed")
    if Counter(
        name for name in ("standalone", "initial_multi", "medial_multi", "final_multi")
        for row in star118 if row[name]
    ) != Counter({"standalone": 3, "initial_multi": 2, "medial_multi": 3, "final_multi": 18}):
        raise AssertionError("*118 position counts changed")
    exposed_records = {row["record_id"] for row in star118 if row["r679_record_exposed"]}
    if exposed_records != EXPECTED_R679_EXPOSED_STAR118_RECORDS:
        raise AssertionError(f"*118 R679-exposed records changed: {exposed_records}")
    queued_loci = {
        (row["inscription_id"], int(row["line_no"])) for row in r679_queue_rows
    }
    target_loci = {(row["record_id"], row["line_no_1based"]) for row in star118}
    exact_target_line_intersection = sorted(target_loci & queued_loci)
    if exact_target_line_intersection:
        raise AssertionError(
            f"an exact *118 line entered the R679 review queue: {exact_target_line_intersection}"
        )

    selected_refs = [
        row for row in r684_refs
        if "R684-D000002" in row["deployment_evidence_ids"].split(";")
    ]
    if tuple(row["reference_id"] for row in selected_refs) != EXPECTED_FRONTIER_IDS:
        raise AssertionError("R684 *118 frontier reference IDs/order changed")
    by_locator = {
        (row["record_id"], str(row["baseline_word_index_0based"])): row
        for row in star118
    }
    for ref in selected_refs:
        key = (ref["inscription_id"], ref["baseline_word_index_0based"])
        occurrence = by_locator.get(key)
        if occurrence is None:
            raise AssertionError(f"R684 *118 locator absent from baseline ledger: {key}")
        checks = {
            "physical_artifact_id": occurrence["physical_artifact_id"],
            "site": occurrence["site"],
            "support": occurrence["support"],
            "line_no_1based": str(occurrence["line_no_1based"]),
            "token_index_1based": str(occurrence["token_index_1based"]),
            "transliteration_token": occurrence["transliteration_token"],
            "sign_token": occurrence["sign_token"],
        }
        if any(ref[field] != value for field, value in checks.items()):
            raise AssertionError(f"R684/source locator mismatch: {ref['reference_id']}")
        if (
            ref["reading_status"] != "OPAQUE"
            or ref["role_status"] != "ABSTAIN"
            or ref["semantic_mutation"] != "false"
            or ref["hypothesis_enabled"] != "false"
            or ref["surface_alignment_status"] != "RAW_EXACT"
            or ref["source_path"] != "data/lineara.xyz/LinearAInscriptions.json"
            or ref["join_rule"]
            != "R655_RECORD_PLUS_DECLARED_SURFACE_ALIGNMENT_THEN_EXACT_BASELINE_GLOBAL_WORD_INDEX"
        ):
            raise AssertionError(f"R684 frontier firewall changed: {ref['reference_id']}")
        occurrence["r684_reference_ids"].append(ref["reference_id"])

    population = {
        "occurrences": 26,
        "records": 24,
        "face_collapsed_artifacts": 24,
        "sites": 7,
        "supports": 3,
        "site_occurrence_counts": dict(sorted(site_occurrences.items())),
        "site_artifact_counts": dict(sorted(
            (key, len(value)) for key, value in site_artifacts.items()
        )),
        "support_occurrence_counts": dict(sorted(support_occurrences.items())),
        "support_artifact_counts": dict(sorted(
            (key, len(value)) for key, value in support_artifacts.items()
        )),
        "position_counts": {
            name: sum(bool(row[name]) for row in star118)
            for name in ("standalone", "initial_multi", "medial_multi", "final_multi")
        },
        "r679_exposed_records": sorted(exposed_records),
        "r679_exposed_target_occurrences": sum(row["record_id"] in exposed_records for row in star118),
        "r679_exact_target_lines_queued": len(exact_target_line_intersection),
        "r684_frontier_references": len(selected_refs),
    }
    return star118, selected_refs, population


def build_panel_specs(
    r679_records: set[str], support_conflicted_artifacts: set[str],
) -> list[PanelSpec]:
    support_conflicts = frozenset(support_conflicted_artifacts)
    return [
        PanelSpec(
            panel_id=PRIMARY_PANEL,
            panel_class="CONTROLLING_CROSS_SITE_TRANSPORT_DIAGNOSTIC",
            name="Tablet-only Haghia Triada versus non-Haghia Triada transport",
            domain_a="HAGHIA_TRIADA_TABLET",
            domain_b="NON_HAGHIA_TRIADA_TABLET",
            predicate_a=lambda row: row["site"] == "Haghia Triada" and row["support"] == "Tablet",
            predicate_b=lambda row: row["site"] != "Haghia Triada" and row["support"] == "Tablet",
            excluded_artifacts=support_conflicts,
            controlling=True,
        ),
        PanelSpec(
            panel_id=ALL_SITE_PANEL,
            panel_class="NAMED_SENSITIVITY_ONLY",
            name="All-support Haghia Triada versus non-Haghia Triada transport",
            domain_a="HAGHIA_TRIADA_ALL_SUPPORTS",
            domain_b="NON_HAGHIA_TRIADA_ALL_SUPPORTS",
            predicate_a=lambda row: row["site"] == "Haghia Triada",
            predicate_b=lambda row: row["site"] != "Haghia Triada",
        ),
        PanelSpec(
            panel_id=STRICT_SUPPORT_PANEL,
            panel_class="NAMED_SENSITIVITY_ONLY",
            name="Strict non-Haghia-Triada Tablet versus non-Tablet transport",
            domain_a="NON_HAGHIA_TRIADA_TABLET",
            domain_b="NON_HAGHIA_TRIADA_NON_TABLET",
            predicate_a=lambda row: row["site"] != "Haghia Triada" and row["support"] == "Tablet",
            predicate_b=lambda row: row["site"] != "Haghia Triada" and row["support"] != "Tablet",
            excluded_artifacts=support_conflicts,
        ),
        PanelSpec(
            panel_id=FULL_PANEL,
            panel_class="NAMED_SENSITIVITY_ONLY_NON_TRANSPORT_HISTORICAL_COMPARATOR",
            name="Full-corpus artifact-equal leave-one-sign-out comparator",
            domain_a="FULL_CORPUS",
            domain_b="FULL_CORPUS",
            predicate_a=lambda row: True,
            predicate_b=lambda row: True,
            cross_domain_transport=False,
        ),
        PanelSpec(
            panel_id=R679_PANEL,
            panel_class="NAMED_SENSITIVITY_ONLY",
            name="Primary transport after excluding every R679-exposed record",
            domain_a="HAGHIA_TRIADA_TABLET_R679_RECORDS_EXCLUDED",
            domain_b="NON_HAGHIA_TRIADA_TABLET_R679_RECORDS_EXCLUDED",
            predicate_a=lambda row: row["site"] == "Haghia Triada" and row["support"] == "Tablet",
            predicate_b=lambda row: row["site"] != "Haghia Triada" and row["support"] == "Tablet",
            excluded_records=frozenset(r679_records),
            excluded_artifacts=support_conflicts,
        ),
    ]


def domain_vectors(
    ledger: Sequence[dict[str, Any]], predicate: Callable[[dict[str, Any]], bool],
    excluded_records: frozenset[str], excluded_artifacts: frozenset[str],
) -> tuple[dict[str, tuple[float, ...]], dict[str, int], dict[str, int]]:
    by_sign_artifact: dict[str, dict[str, list[tuple[float, ...]]]] = defaultdict(
        lambda: defaultdict(list)
    )
    occurrences: Counter[str] = Counter()
    for row in ledger:
        if (
            row["record_id"] in excluded_records
            or row["physical_artifact_id"] in excluded_artifacts
            or not predicate(row)
        ):
            continue
        sign = row["sign"]
        occurrences[sign] += 1
        by_sign_artifact[sign][row["physical_artifact_id"]].append(row["feature_vector"])
    vectors: dict[str, tuple[float, ...]] = {}
    artifacts: dict[str, int] = {}
    for sign, artifact_rows in by_sign_artifact.items():
        artifact_vectors = [mean_vectors(values) for values in artifact_rows.values()]
        vectors[sign] = mean_vectors(artifact_vectors)
        artifacts[sign] = len(artifact_vectors)
    return vectors, dict(occurrences), artifacts


def scale_contract(
    train_vectors: dict[str, tuple[float, ...]], train_signs: Sequence[str],
) -> tuple[tuple[float, ...], tuple[float, ...], tuple[str, ...]]:
    means = tuple(
        sum(train_vectors[sign][feature] for sign in train_signs) / len(train_signs)
        for feature in range(len(FEATURES))
    )
    scales_list: list[float] = []
    zero_variance: list[str] = []
    for feature, name in enumerate(FEATURES):
        variance = sum(
            (train_vectors[sign][feature] - means[feature]) ** 2 for sign in train_signs
        ) / len(train_signs)
        scale = math.sqrt(variance)
        if scale == 0.0:
            scale = 1.0
            zero_variance.append(name)
        scales_list.append(scale)
    return means, tuple(scales_list), tuple(zero_variance)


def scaled(
    vector: Sequence[float], means: Sequence[float], scales: Sequence[float],
) -> tuple[float, ...]:
    return tuple((vector[index] - means[index]) / scales[index] for index in range(len(FEATURES)))


def euclidean(left: Sequence[float], right: Sequence[float]) -> float:
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(left, right)))


def classify_vector(
    train_vectors: dict[str, tuple[float, ...]], test_vector: tuple[float, ...],
    train_signs: Sequence[str], labels: dict[str, str], excluded_sign: str | None,
) -> dict[str, Any]:
    fitted_signs = [sign for sign in train_signs if sign != excluded_sign]
    means, scales, zero_variance = scale_contract(train_vectors, fitted_signs)
    transformed = {sign: scaled(train_vectors[sign], means, scales) for sign in fitted_signs}
    classes = ("SYLLABOGRAM", "NAMED_LOGOGRAM")
    centroids: dict[str, tuple[float, ...]] = {}
    class_counts: dict[str, int] = {}
    for class_name in classes:
        members = [transformed[sign] for sign in fitted_signs if labels[sign] == class_name]
        if not members:
            raise AssertionError(f"empty training class: {class_name}")
        centroids[class_name] = mean_vectors(members)
        class_counts[class_name] = len(members)
    query = scaled(test_vector, means, scales)
    distance_syll = euclidean(query, centroids["SYLLABOGRAM"])
    distance_logo = euclidean(query, centroids["NAMED_LOGOGRAM"])
    if distance_syll < distance_logo:
        predicted = "SYLLABOGRAM"
    elif distance_logo < distance_syll:
        predicted = "NAMED_LOGOGRAM"
    else:
        predicted = "TIE_ABSTAIN"
    return {
        "predicted_control_class": predicted,
        "distance_syllabogram": distance_syll,
        "distance_named_logogram": distance_logo,
        "margin_named_logogram_positive": distance_syll - distance_logo,
        "minimum_distance": min(distance_syll, distance_logo),
        "training_class_counts": class_counts,
        "zero_variance_features": list(zero_variance),
    }


def direction_summary(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    eligible = [row for row in rows if row["eligible"]]
    class_counts = Counter(row["inventory_class"] for row in eligible)
    correct_counts = Counter(
        row["inventory_class"] for row in eligible if row["correct"]
    )
    recalls = {
        class_name: (
            correct_counts[class_name] / class_counts[class_name]
            if class_counts[class_name] else 0.0
        )
        for class_name in ("SYLLABOGRAM", "NAMED_LOGOGRAM")
    }
    balanced_accuracy = sum(recalls.values()) / 2.0
    confusion = Counter(
        (row["inventory_class"], row["predicted_control_class"])
        for row in eligible
    )
    basic_gate = (
        balanced_accuracy > MIN_BALANCED_ACCURACY
        and recalls["SYLLABOGRAM"] >= MIN_CLASS_RECALL
        and recalls["NAMED_LOGOGRAM"] >= MIN_CLASS_RECALL
    )
    return {
        "eligible_controls": len(eligible),
        "syllabogram_controls": class_counts["SYLLABOGRAM"],
        "named_logogram_controls": class_counts["NAMED_LOGOGRAM"],
        "balanced_accuracy": balanced_accuracy,
        "recall_syllabogram": recalls["SYLLABOGRAM"],
        "recall_named_logogram": recalls["NAMED_LOGOGRAM"],
        "confusion": {
            "true_syll_pred_syll": confusion[("SYLLABOGRAM", "SYLLABOGRAM")],
            "true_syll_pred_named_logogram": confusion[("SYLLABOGRAM", "NAMED_LOGOGRAM")],
            "true_syll_pred_tie": confusion[("SYLLABOGRAM", "TIE_ABSTAIN")],
            "true_named_logogram_pred_syll": confusion[("NAMED_LOGOGRAM", "SYLLABOGRAM")],
            "true_named_logogram_pred_named_logogram": confusion[("NAMED_LOGOGRAM", "NAMED_LOGOGRAM")],
            "true_named_logogram_pred_tie": confusion[("NAMED_LOGOGRAM", "TIE_ABSTAIN")],
        },
        "minimum_balanced_accuracy_gate_strictly_greater_than": MIN_BALANCED_ACCURACY,
        "minimum_each_class_recall_gate": MIN_CLASS_RECALL,
        "basic_positive_control_gate_pass": basic_gate,
    }


def empirical_loo_rank(comparisons: Sequence[bool]) -> dict[str, Any]:
    """Add-one empirical rank over fold-matched held-out comparisons."""
    numerator = 1 + sum(comparisons)
    denominator = len(comparisons) + 1
    return {
        "numerator": numerator,
        "denominator": denominator,
        "rank_fraction_greater_equal": numerator / denominator,
        "tail": "HELDOUT_CONTROL_NONCONFORMITY_GREATER_THAN_OR_EQUAL_TO_FOLD_MATCHED_TARGET",
        "add_one": True,
        "formal_exchangeable_conformal_p_value": False,
    }


def score_panel(
    spec: PanelSpec, ledger: Sequence[dict[str, Any]], controls: Sequence[str],
    labels: dict[str, str], targets: Sequence[str], historical_counts: dict[str, int],
) -> tuple[
    dict[str, Any], list[dict[str, Any]], list[dict[str, Any]],
    dict[str, tuple[float, ...]], dict[str, tuple[float, ...]],
]:
    domain_a_artifact_set = {
        row["physical_artifact_id"] for row in ledger
        if row["record_id"] not in spec.excluded_records
        and row["physical_artifact_id"] not in spec.excluded_artifacts
        and spec.predicate_a(row)
    }
    domain_b_artifact_set = {
        row["physical_artifact_id"] for row in ledger
        if row["record_id"] not in spec.excluded_records
        and row["physical_artifact_id"] not in spec.excluded_artifacts
        and spec.predicate_b(row)
    }
    domain_a_sign_artifacts = {
        (row["sign"], row["physical_artifact_id"]) for row in ledger
        if row["record_id"] not in spec.excluded_records
        and row["physical_artifact_id"] not in spec.excluded_artifacts
        and spec.predicate_a(row)
    }
    domain_b_sign_artifacts = {
        (row["sign"], row["physical_artifact_id"]) for row in ledger
        if row["record_id"] not in spec.excluded_records
        and row["physical_artifact_id"] not in spec.excluded_artifacts
        and spec.predicate_b(row)
    }
    domain_artifact_overlap = domain_a_artifact_set & domain_b_artifact_set
    domain_sign_artifact_overlap = domain_a_sign_artifacts & domain_b_sign_artifacts
    if spec.cross_domain_transport and domain_artifact_overlap:
        raise AssertionError(
            f"physical-artifact leakage across {spec.panel_id}: {sorted(domain_artifact_overlap)}"
        )
    if spec.cross_domain_transport and domain_sign_artifact_overlap:
        raise AssertionError(f"sign-artifact leakage across {spec.panel_id}")
    vectors_a, occurrences_a, artifacts_a = domain_vectors(
        ledger, spec.predicate_a, spec.excluded_records, spec.excluded_artifacts
    )
    vectors_b, occurrences_b, artifacts_b = domain_vectors(
        ledger, spec.predicate_b, spec.excluded_records, spec.excluded_artifacts
    )
    eligible_controls = [
        sign for sign in controls
        if artifacts_a.get(sign, 0) >= MIN_ARTIFACTS
        and artifacts_b.get(sign, 0) >= MIN_ARTIFACTS
    ]
    if not eligible_controls:
        raise AssertionError(f"empty R686 panel control pool: {spec.panel_id}")
    class_counts = Counter(labels[sign] for sign in eligible_controls)
    if not class_counts["SYLLABOGRAM"] or not class_counts["NAMED_LOGOGRAM"]:
        raise AssertionError(f"R686 panel lost a control class: {spec.panel_id}")

    directions = [
        ("A_TO_B", spec.domain_a, spec.domain_b, vectors_a, vectors_b,
         occurrences_a, occurrences_b, artifacts_a, artifacts_b),
    ]
    if spec.cross_domain_transport:
        directions.append(
            ("B_TO_A", spec.domain_b, spec.domain_a, vectors_b, vectors_a,
             occurrences_b, occurrences_a, artifacts_b, artifacts_a)
        )

    control_rows: list[dict[str, Any]] = []
    direction_objects: list[dict[str, Any]] = []
    control_rows_by_direction: dict[str, list[dict[str, Any]]] = {}
    direction_inputs: list[dict[str, Any]] = []
    for (
        direction_id, train_domain, test_domain, train_vectors, test_vectors,
        train_occurrences, test_occurrences, train_artifacts, test_artifacts,
    ) in directions:
        rows: list[dict[str, Any]] = []
        for sign in eligible_controls:
            score = classify_vector(
                train_vectors, test_vectors[sign], eligible_controls, labels, sign
            )
            if score["zero_variance_features"]:
                raise AssertionError(
                    f"zero-variance training feature: {spec.panel_id} {direction_id} "
                    f"{sign} {score['zero_variance_features']}"
                )
            correct = score["predicted_control_class"] == labels[sign]
            row = {
                "panel_id": spec.panel_id,
                "panel_class": spec.panel_class,
                "direction_id": direction_id,
                "train_domain": train_domain,
                "test_domain": test_domain,
                "sign": sign,
                "inventory_class": labels[sign],
                "train_occurrences": train_occurrences.get(sign, 0),
                "train_artifacts": train_artifacts.get(sign, 0),
                "test_occurrences": test_occurrences.get(sign, 0),
                "test_artifacts": test_artifacts.get(sign, 0),
                "minimum_artifacts_each_domain": MIN_ARTIFACTS,
                "eligible": True,
                **score,
                "correct": correct,
                "fold_train_only_scaling": True,
                "heldout_sign_excluded_from_scaling_and_centroids": True,
            }
            rows.append(row)
            control_rows.append(row)
        summary = direction_summary(rows)
        direction_objects.append({
            "direction_id": direction_id,
            "train_domain": train_domain,
            "test_domain": test_domain,
            **summary,
        })
        control_rows_by_direction[direction_id] = rows
        direction_inputs.append({
            "direction_id": direction_id,
            "train_domain": train_domain,
            "test_domain": test_domain,
            "train_vectors": train_vectors,
            "test_vectors": test_vectors,
            "train_occurrences": train_occurrences,
            "test_occurrences": test_occurrences,
            "train_artifacts": train_artifacts,
            "test_artifacts": test_artifacts,
        })

    target_rows: list[dict[str, Any]] = []
    target_summary: dict[str, Any] = {}
    for target in targets:
        rows_for_target: list[dict[str, Any]] = []
        for direction, control_summary in zip(direction_inputs, direction_objects):
            train_vectors = direction["train_vectors"]
            test_vectors = direction["test_vectors"]
            test_artifacts = direction["test_artifacts"].get(target, 0)
            eligible = test_artifacts >= MIN_ARTIFACTS and target in test_vectors
            base = {
                "panel_id": spec.panel_id,
                "panel_class": spec.panel_class,
                "direction_id": direction["direction_id"],
                "train_domain": direction["train_domain"],
                "test_domain": direction["test_domain"],
                "target_sign": target,
                "historical_r662_occurrences": historical_counts[target],
                "train_target_occurrences": direction["train_occurrences"].get(target, 0),
                "train_target_artifacts": direction["train_artifacts"].get(target, 0),
                "test_target_occurrences": direction["test_occurrences"].get(target, 0),
                "test_target_artifacts": test_artifacts,
                "minimum_test_artifacts": MIN_ARTIFACTS,
                "eligible": eligible,
                "control_direction_gate_pass": control_summary[
                    "basic_positive_control_gate_pass"
                ],
            }
            if not eligible:
                row = {
                    **base,
                    "predicted_control_class": "UNDERPOWERED_ABSTAIN",
                    "distance_syllabogram": None,
                    "distance_named_logogram": None,
                    "margin_named_logogram_positive": None,
                    "minimum_distance": None,
                    "syllabogram_empirical_loo_rank_fraction": None,
                    "named_logogram_empirical_loo_rank_fraction": None,
                    "overall_empirical_loo_rank_fraction": None,
                    "syllabogram_rank_numerator": None,
                    "syllabogram_rank_denominator": None,
                    "named_logogram_rank_numerator": None,
                    "named_logogram_rank_denominator": None,
                    "overall_rank_numerator": None,
                    "overall_rank_denominator": None,
                    "target_compatibility_gate_pass": False,
                    "target_direction_status": "UNDERPOWERED_TRANSPORT_ABSTAIN",
                    "named_logogram_exclusion_allowed": False,
                    "reading_promotion_allowed": False,
                }
            else:
                score = classify_vector(
                    train_vectors, test_vectors[target], eligible_controls, labels, None
                )
                if score["zero_variance_features"]:
                    raise AssertionError(
                        f"zero-variance target model: {spec.panel_id} "
                        f"{direction['direction_id']} {target}"
                    )
                calibration = control_rows_by_direction[direction["direction_id"]]
                # Fold-match the target to every held-out control: both distances
                # use the scaling and centroids fitted after excluding that same
                # control sign.  These are empirical LOO compatibility ranks;
                # target selection and sign-type dependence preclude a formal
                # exchangeable conformal interpretation.
                fold_target_scores = {
                    control["sign"]: classify_vector(
                        train_vectors, test_vectors[target], eligible_controls,
                        labels, control["sign"],
                    )
                    for control in calibration
                }
                if any(
                    item["zero_variance_features"]
                    for item in fold_target_scores.values()
                ):
                    raise AssertionError(
                        f"zero-variance fold-matched target model: {spec.panel_id} "
                        f"{direction['direction_id']} {target}"
                    )
                syll = empirical_loo_rank([
                    control["distance_syllabogram"]
                    >= fold_target_scores[control["sign"]]["distance_syllabogram"]
                    for control in calibration
                    if control["inventory_class"] == "SYLLABOGRAM"
                ])
                logo = empirical_loo_rank([
                    control["distance_named_logogram"]
                    >= fold_target_scores[control["sign"]]["distance_named_logogram"]
                    for control in calibration
                    if control["inventory_class"] == "NAMED_LOGOGRAM"
                ])
                overall = empirical_loo_rank([
                    control["minimum_distance"]
                    >= fold_target_scores[control["sign"]]["minimum_distance"]
                    for control in calibration
                ])
                compatibility = (
                    control_summary["basic_positive_control_gate_pass"]
                    and score["predicted_control_class"] == "SYLLABOGRAM"
                    and syll["rank_fraction_greater_equal"] > ALPHA
                    and overall["rank_fraction_greater_equal"] > ALPHA
                )
                row = {
                    **base,
                    **score,
                    "syllabogram_empirical_loo_rank_fraction": syll[
                        "rank_fraction_greater_equal"
                    ],
                    "named_logogram_empirical_loo_rank_fraction": logo[
                        "rank_fraction_greater_equal"
                    ],
                    "overall_empirical_loo_rank_fraction": overall[
                        "rank_fraction_greater_equal"
                    ],
                    "syllabogram_rank_numerator": syll["numerator"],
                    "syllabogram_rank_denominator": syll["denominator"],
                    "named_logogram_rank_numerator": logo["numerator"],
                    "named_logogram_rank_denominator": logo["denominator"],
                    "overall_rank_numerator": overall["numerator"],
                    "overall_rank_denominator": overall["denominator"],
                    "target_compatibility_gate_pass": compatibility,
                    "target_direction_status": (
                        "SYLLABOGRAM_CONTROL_COMPATIBLE_DEPLOYMENT_ONLY"
                        if compatibility else "TRANSPORT_COMPATIBILITY_ABSTAIN"
                    ),
                    "named_logogram_exclusion_allowed": False,
                    "reading_promotion_allowed": False,
                }
            rows_for_target.append(row)
            target_rows.append(row)
        target_summary[target] = {
            "directions": [
                {
                    "direction_id": row["direction_id"],
                    "test_artifacts": row["test_target_artifacts"],
                    "eligible": row["eligible"],
                    "predicted_control_class": row["predicted_control_class"],
                    "distance_syllabogram": row["distance_syllabogram"],
                    "distance_named_logogram": row["distance_named_logogram"],
                    "margin_named_logogram_positive": row["margin_named_logogram_positive"],
                    "syllabogram_empirical_loo_rank_fraction": row[
                        "syllabogram_empirical_loo_rank_fraction"
                    ],
                    "named_logogram_empirical_loo_rank_fraction": row[
                        "named_logogram_empirical_loo_rank_fraction"
                    ],
                    "overall_empirical_loo_rank_fraction": row[
                        "overall_empirical_loo_rank_fraction"
                    ],
                    "compatibility_gate_pass": row["target_compatibility_gate_pass"],
                    "status": row["target_direction_status"],
                }
                for row in rows_for_target
            ],
            "all_directions_eligible": all(row["eligible"] for row in rows_for_target),
            "all_direction_control_gates_pass": all(
                row["control_direction_gate_pass"] for row in rows_for_target
            ),
            "compatibility_pass_before_primary_permutation_gate": all(
                row["target_compatibility_gate_pass"] for row in rows_for_target
            ),
        }

    panel = {
        "panel_id": spec.panel_id,
        "panel_class": spec.panel_class,
        "name": spec.name,
        "controlling": spec.controlling,
        "cross_domain_transport": spec.cross_domain_transport,
        "domain_a": spec.domain_a,
        "domain_b": spec.domain_b,
        "excluded_record_count": len(spec.excluded_records),
        "excluded_support_conflicted_artifacts": sorted(spec.excluded_artifacts),
        "domain_a_ledger_artifacts": len(domain_a_artifact_set),
        "domain_b_ledger_artifacts": len(domain_b_artifact_set),
        "cross_domain_artifact_overlap": len(domain_artifact_overlap),
        "domain_a_sign_artifacts": len(domain_a_sign_artifacts),
        "domain_b_sign_artifacts": len(domain_b_sign_artifacts),
        "cross_domain_sign_artifact_overlap": len(domain_sign_artifact_overlap),
        "minimum_artifacts_per_control_in_each_domain": MIN_ARTIFACTS,
        "eligible_control_signs": eligible_controls,
        "eligible_controls": len(eligible_controls),
        "eligible_syllabogram_controls": class_counts["SYLLABOGRAM"],
        "eligible_named_logogram_controls": class_counts["NAMED_LOGOGRAM"],
        "direction_diagnostics": direction_objects,
        "minimum_directional_balanced_accuracy": min(
            row["balanced_accuracy"] for row in direction_objects
        ),
        "all_direction_basic_positive_control_gates_pass": all(
            row["basic_positive_control_gate_pass"] for row in direction_objects
        ),
        "targets": target_summary,
        "permutation_test": None,
        "p_value_selected_or_combined": False,
    }
    return panel, control_rows, target_rows, vectors_a, vectors_b


def fold_geometry(
    source_vectors: dict[str, tuple[float, ...]],
    target_vectors: dict[str, tuple[float, ...]], signs: Sequence[str],
) -> dict[str, np.ndarray]:
    source = np.asarray([source_vectors[sign] for sign in signs], dtype=np.float64)
    target = np.asarray([target_vectors[sign] for sign in signs], dtype=np.float64)
    n_signs, n_features = source.shape
    transformed = np.zeros((n_signs, n_signs, n_features), dtype=np.float64)
    query = np.zeros((n_signs, n_features), dtype=np.float64)
    totals = np.zeros((n_signs, n_features), dtype=np.float64)
    for heldout in range(n_signs):
        keep = np.arange(n_signs) != heldout
        training = source[keep]
        means = training.mean(axis=0)
        scales = training.std(axis=0, ddof=0)
        if np.any(scales == 0.0):
            raise AssertionError("zero-variance primary permutation fold feature")
        transformed[heldout, keep, :] = (training - means) / scales
        query[heldout, :] = (target[heldout] - means) / scales
        totals[heldout, :] = transformed[heldout].sum(axis=0)
    return {"transformed": transformed, "query": query, "totals": totals}


def permutation_predictions(
    geometry: dict[str, np.ndarray], selected_logograms: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    transformed = geometry["transformed"]
    query = geometry["query"]
    totals = geometry["totals"]
    folds = transformed.shape[0]
    batch = selected_logograms.shape[0]
    labels = np.zeros((batch, folds), dtype=np.bool_)
    batch_indices = np.arange(batch)[:, None]
    labels[batch_indices, selected_logograms] = True
    # NumPy places the fold axis first for this mixed basic/advanced index.
    selected_vectors = transformed[:, selected_logograms, :]
    if selected_vectors.shape != (
        folds, batch, selected_logograms.shape[1], len(FEATURES)
    ):
        raise AssertionError(f"unexpected permutation tensor shape: {selected_vectors.shape}")
    log_sums = selected_vectors.sum(axis=2).transpose(1, 0, 2)
    heldout_is_log = labels
    log_counts = selected_logograms.shape[1] - heldout_is_log.astype(np.int64)
    syll_counts = (folds - 1) - log_counts
    log_centroids = log_sums / log_counts[:, :, None]
    syll_centroids = (totals[None, :, :] - log_sums) / syll_counts[:, :, None]
    squared_syll = ((query[None, :, :] - syll_centroids) ** 2).sum(axis=2)
    squared_logo = ((query[None, :, :] - log_centroids) ** 2).sum(axis=2)
    predictions = np.where(
        squared_syll < squared_logo,
        0,
        np.where(squared_logo < squared_syll, 1, -1),
    )
    return predictions, labels


def accuracy_numerators(
    predictions: np.ndarray, labels: np.ndarray, syllabograms: int,
    logograms: int,
) -> np.ndarray:
    correct_syll = ((~labels) & (predictions == 0)).sum(axis=1)
    correct_logo = (labels & (predictions == 1)).sum(axis=1)
    # BA = (correct_syll/syllabograms + correct_logo/logograms)/2.
    return logograms * correct_syll + syllabograms * correct_logo


def primary_permutation_test(
    panel: dict[str, Any], vectors_a: dict[str, tuple[float, ...]],
    vectors_b: dict[str, tuple[float, ...]], labels_by_sign: dict[str, str],
    permutations: int,
) -> dict[str, Any]:
    signs = list(panel["eligible_control_signs"])
    n_syll = panel["eligible_syllabogram_controls"]
    n_logo = panel["eligible_named_logogram_controls"]
    if (len(signs), n_syll, n_logo) != (46, 41, 5):
        raise AssertionError(
            f"primary permutation population changed: {len(signs)}/{n_syll}/{n_logo}"
        )
    denominator = 2 * n_syll * n_logo
    geometries = [
        fold_geometry(vectors_a, vectors_b, signs),
        fold_geometry(vectors_b, vectors_a, signs),
    ]
    observed_selected = np.asarray([[
        index for index, sign in enumerate(signs)
        if labels_by_sign[sign] == "NAMED_LOGOGRAM"
    ]], dtype=np.int64)
    observed_direction_numerators: list[int] = []
    observed_predictions: list[list[int]] = []
    for geometry in geometries:
        predictions, label_array = permutation_predictions(geometry, observed_selected)
        numerator = int(
            accuracy_numerators(predictions, label_array, n_syll, n_logo)[0]
        )
        observed_direction_numerators.append(numerator)
        observed_predictions.append(predictions[0].tolist())
    observed_statistic = min(observed_direction_numerators)
    expected_direction_ba = [
        row["balanced_accuracy"] for row in panel["direction_diagnostics"]
    ]
    if any(
        abs(numerator / denominator - expected) > 1e-15
        for numerator, expected in zip(observed_direction_numerators, expected_direction_ba)
    ):
        raise AssertionError("NumPy/Python observed direction accuracy mismatch")

    rng = SplitMix64(SEED)
    distribution: Counter[int] = Counter()
    exceedances = 0
    ties = 0
    sum_statistic = 0
    batch_size = 1000
    completed = 0
    while completed < permutations:
        count = min(batch_size, permutations - completed)
        selected = np.asarray(
            [rng.sample_subset(len(signs), n_logo) for _ in range(count)],
            dtype=np.int64,
        )
        direction_values: list[np.ndarray] = []
        for geometry in geometries:
            predictions, label_array = permutation_predictions(geometry, selected)
            ties += int((predictions == -1).sum())
            direction_values.append(
                accuracy_numerators(predictions, label_array, n_syll, n_logo)
            )
        statistics = np.minimum(direction_values[0], direction_values[1])
        exceedances += int((statistics >= observed_statistic).sum())
        sum_statistic += int(statistics.sum())
        values, counts = np.unique(statistics, return_counts=True)
        distribution.update({int(value): int(number) for value, number in zip(values, counts)})
        completed += count
    if sum(distribution.values()) != permutations:
        raise AssertionError("R686 permutation distribution size mismatch")
    test = monte_carlo_summary(exceedances, permutations)
    test.update({
        "test_id": "PRIMARY_JOINT_INVENTORY_LABEL_PERMUTATION",
        "statistic": "MINIMUM_OF_TWO_DIRECTIONAL_BALANCED_ACCURACIES",
        "observed_direction_accuracy_numerators": observed_direction_numerators,
        "balanced_accuracy_denominator": denominator,
        "observed_direction_balanced_accuracies": [
            value / denominator for value in observed_direction_numerators
        ],
        "observed_minimum_numerator": observed_statistic,
        "observed_minimum_balanced_accuracy": observed_statistic / denominator,
        "null_mean": sum_statistic / permutations / denominator,
        "null_q025": empirical_quantile(distribution, permutations, 0.025) / denominator,
        "null_q500": empirical_quantile(distribution, permutations, 0.500) / denominator,
        "null_q975": empirical_quantile(distribution, permutations, 0.975) / denominator,
        "alternative": "MINIMUM_DIRECTIONAL_BALANCED_ACCURACY_GREATER_THAN_OR_EQUAL_TO_OBSERVED",
        "rng": "SPLITMIX64_FLOYD_UNIFORM_FIXED_SIZE_SUBSET",
        "seed": SEED,
        "class_counts_preserved": {"SYLLABOGRAM": n_syll, "NAMED_LOGOGRAM": n_logo},
        "paired_domain_label_assignment_preserved": True,
        "fold_scaling_and_centroids_refit_under_each_label_assignment": True,
        "prediction_distance_ties_across_all_folds_and_permutations": ties,
        "mc_interval": "WILSON_95_PERCENT_ON_RAW_EXCEEDANCES_OVER_PERMUTATIONS",
        "plus_one_applied_to_p_value_only": True,
        "distribution": [
            {
                "minimum_accuracy_numerator": value,
                "balanced_accuracy_denominator": denominator,
                "minimum_balanced_accuracy": value / denominator,
                "permutations": count,
            }
            for value, count in sorted(distribution.items())
        ],
        "minimum_p_value_selected": False,
        "p_values_combined": False,
        "confirmatory_inference_allowed": False,
    })
    return test


def occurrence_tsv_rows(ledger: Sequence[dict[str, Any]]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    boolean_fields = set(FEATURES) | {
        "r679_record_exposed", "semantic_layer_accessed", "reading_promotion_allowed",
    }
    for source in ledger:
        row: dict[str, str] = {}
        for field in OCCURRENCE_FIELDS:
            value = source[field]
            if field in boolean_fields:
                row[field] = bool_text(bool(value))
            elif field == "r684_reference_ids":
                row[field] = ";".join(value)
            else:
                row[field] = str(value)
        rows.append(row)
    return rows


def control_tsv_rows(rows: Sequence[dict[str, Any]]) -> list[dict[str, str]]:
    output: list[dict[str, str]] = []
    float_fields = {
        "distance_syllabogram", "distance_named_logogram",
        "margin_named_logogram_positive", "minimum_distance",
    }
    boolean_fields = {
        "eligible", "correct", "fold_train_only_scaling",
        "heldout_sign_excluded_from_scaling_and_centroids",
    }
    for source in rows:
        row: dict[str, str] = {}
        for field in CONTROL_FIELDS:
            value = source[field]
            if field in float_fields:
                row[field] = float_text(value)
            elif field in boolean_fields:
                row[field] = bool_text(bool(value))
            else:
                row[field] = str(value)
        output.append(row)
    return output


def target_tsv_rows(rows: Sequence[dict[str, Any]]) -> list[dict[str, str]]:
    output: list[dict[str, str]] = []
    float_fields = {
        "distance_syllabogram", "distance_named_logogram",
        "margin_named_logogram_positive", "minimum_distance",
        "syllabogram_empirical_loo_rank_fraction",
        "named_logogram_empirical_loo_rank_fraction",
        "overall_empirical_loo_rank_fraction",
    }
    boolean_fields = {
        "eligible", "control_direction_gate_pass", "target_compatibility_gate_pass",
        "named_logogram_exclusion_allowed", "reading_promotion_allowed",
    }
    for source in rows:
        row: dict[str, str] = {}
        for field in TARGET_FIELDS:
            value = source[field]
            if field in float_fields:
                row[field] = float_text(value)
            elif field in boolean_fields:
                row[field] = bool_text(bool(value))
            elif value is None:
                row[field] = ""
            else:
                row[field] = str(value)
        output.append(row)
    return output


def build_frontier_rows(
    selected_refs: Sequence[dict[str, str]], ledger: Sequence[dict[str, Any]],
    status: str,
) -> list[dict[str, str]]:
    occurrence_by_reference = {
        reference: row
        for row in ledger
        for reference in row["r684_reference_ids"]
        if row["sign"] == "*118"
    }
    output: list[dict[str, str]] = []
    for ref in selected_refs:
        occurrence = occurrence_by_reference.get(ref["reference_id"])
        if occurrence is None:
            raise AssertionError(f"unjoined R684 frontier reference: {ref['reference_id']}")
        output.append({
            "r684_reference_id": ref["reference_id"],
            "r686_occurrence_id": occurrence["occurrence_id"],
            "deployment_evidence_id": "R684-D000002",
            "record_id": occurrence["record_id"],
            "physical_artifact_id": occurrence["physical_artifact_id"],
            "site": occurrence["site"],
            "support": occurrence["support"],
            "line_no_1based": str(occurrence["line_no_1based"]),
            "token_index_1based": str(occurrence["token_index_1based"]),
            "baseline_word_index_0based": str(occurrence["baseline_word_index_0based"]),
            "transliteration_token": occurrence["transliteration_token"],
            "sign": "*118",
            "r684_reading_status": ref["reading_status"],
            "r684_role_status": ref["role_status"],
            "r686_status": status,
            "r686_effect": "STANDALONE_CALIBRATION_ONLY_NO_R684_MUTATION",
            "r684_overlay_written": "false",
            "reading_promotion_allowed": "false",
        })
    if len(output) != 5:
        raise AssertionError("R686 frontier impact row count changed")
    return output


def assert_safe_outputs(*values: Any) -> None:
    forbidden_keys = {
        "function_candidate", "class_level_verdict", "candidate_dossiers",
        "candidate_verdict", "candidate_results", "candidate_syllables",
        "top_candidate", "second_candidate", "candidates",
    }
    forbidden_values = (
        "DUAL_DEPLOYMENT_CONFIRMED", "PRODUCTIVE_SUFFIX", "_CANDIDATE",
    )

    def visit(value: Any) -> None:
        if isinstance(value, dict):
            overlap = forbidden_keys & set(value)
            if overlap:
                raise AssertionError(f"unsafe R686 output keys: {sorted(overlap)}")
            for child in value.values():
                visit(child)
        elif isinstance(value, (list, tuple)):
            for child in value:
                visit(child)
        elif isinstance(value, str) and any(item in value for item in forbidden_values):
            raise AssertionError(f"unsafe inherited target-language value: {value}")

    for item in values:
        visit(item)


def expected_panel_population(panel: dict[str, Any]) -> None:
    expected = {
        PRIMARY_PANEL: (46, 41, 5),
        ALL_SITE_PANEL: (59, 53, 6),
        STRICT_SUPPORT_PANEL: (42, 39, 3),
        FULL_PANEL: (64, 56, 8),
        R679_PANEL: (38, 33, 5),
    }
    if panel["panel_id"] in expected:
        observed = (
            panel["eligible_controls"], panel["eligible_syllabogram_controls"],
            panel["eligible_named_logogram_controls"],
        )
        if observed != expected[panel["panel_id"]]:
            raise AssertionError(
                f"R686 panel population changed: {panel['panel_id']} {observed}"
            )
    expected_artifacts = {
        PRIMARY_PANEL: (138, 137, 0),
        ALL_SITE_PANEL: (1016, 437, 0),
        STRICT_SUPPORT_PANEL: (137, 299, 0),
        FULL_PANEL: (1453, 1453, 1453),
        R679_PANEL: (109, 117, 0),
    }
    if panel["panel_id"] in expected_artifacts:
        observed_artifacts = (
            panel["domain_a_ledger_artifacts"], panel["domain_b_ledger_artifacts"],
            panel["cross_domain_artifact_overlap"],
        )
        if observed_artifacts != expected_artifacts[panel["panel_id"]]:
            raise AssertionError(
                f"R686 domain artifact population changed: {panel['panel_id']} "
                f"{observed_artifacts}"
            )
    expected_sign_artifact_overlap = {
        PRIMARY_PANEL: 0,
        ALL_SITE_PANEL: 0,
        STRICT_SUPPORT_PANEL: 0,
        FULL_PANEL: 4698,
        R679_PANEL: 0,
    }
    if panel["cross_domain_sign_artifact_overlap"] != expected_sign_artifact_overlap[
        panel["panel_id"]
    ]:
        raise AssertionError(
            f"R686 sign-artifact overlap changed: {panel['panel_id']} "
            f"{panel['cross_domain_sign_artifact_overlap']}"
        )


def evaluate(
    *, permutations: int = PERMUTATIONS, allow_smoke: bool = False,
) -> tuple[
    dict[str, Any], list[dict[str, str]], list[dict[str, str]],
    list[dict[str, str]], list[dict[str, str]],
]:
    if permutations < PERMUTATIONS and not allow_smoke:
        raise ValueError("checked R686 analysis requires at least 100,000 permutations")
    if permutations <= 0:
        raise ValueError("permutations must be positive")
    manifest = require_pins()
    (
        r661, r662, r663_safe, r679_records, r679_queue_rows, r684_refs,
        r684_audit, physical_object_id,
    ) = (
        validate_frozen_sources()
    )
    syllabograms = tuple(r662["controls"]["syllabograms"])
    logograms = tuple(r662["controls"]["named_logograms"])
    controls = syllabograms + logograms
    targets = tuple(row["sign"] for row in r662["targets"])
    historical_counts = {
        row["sign"]: int(row["occurrences"]) for row in r662["targets"]
    }
    labels = {
        **{sign: "SYLLABOGRAM" for sign in syllabograms},
        **{sign: "NAMED_LOGOGRAM" for sign in logograms},
    }
    baseline = load_json(BASELINE)
    numeral_audit = numeral_inventory_audit(baseline)
    artifact_audit = artifact_census(baseline, physical_object_id)
    support_conflicted_artifacts = set(artifact_audit["support_conflicts"])
    queue_artifact_mismatches = [
        row for row in r679_queue_rows
        if row["artifact_id"] != physical_object_id(row["inscription_id"])
    ]
    if (
        len(queue_artifact_mismatches) != 21
        or len({row["inscription_id"] for row in queue_artifact_mismatches}) != 18
    ):
        raise AssertionError("R679 queue artifact-field disagreement audit changed")
    ledger = build_occurrence_ledger(
        baseline, set(controls) | set(targets), set(syllabograms), set(logograms),
        r679_records, physical_object_id,
    )
    component_alignment_counts = Counter(
        row["component_alignment_status"] for row in ledger
    )
    normalized_component_mappings = Counter(
        (row["component_surface"], row["sign"])
        for row in ledger
        if row["component_alignment_status"] == "UNICODE_SUBSCRIPT_NORMALIZED"
    )
    if (
        component_alignment_counts != Counter({
            "RAW_EXACT": 5923,
            "UNICODE_SUBSCRIPT_NORMALIZED": 128,
        })
        or normalized_component_mappings != Counter({
            ("RA₂", "RA2"): 52,
            ("PA₃", "PA3"): 45,
            ("TA₂", "TA2"): 17,
            ("PU₂", "PU2"): 14,
        })
    ):
        raise AssertionError(
            "R686 raw/subscript-normalized component alignment changed: "
            f"{component_alignment_counts}, {normalized_component_mappings}"
        )
    star118, selected_refs, star118_population = align_star118_and_frontier(
        ledger, r684_refs, r679_queue_rows
    )
    r686_safe_census = {
        "target": "*118",
        "occurrences": len(star118),
        "positions": {
            "standalone": sum(row["standalone"] for row in star118),
            "final": sum(row["final_multi"] for row in star118),
            "medial": sum(row["medial_multi"] for row in star118),
            "initial": sum(row["initial_multi"] for row in star118),
        },
        "token_types": len({row["transliteration_token"] for row in star118}),
        "documents": len({row["record_id"] for row in star118}),
        "sites": sorted({row["site"] for row in star118}),
        "support_groups": sorted({
            "TABLET" if row["support"] == "Tablet"
            else "LIB_VESSEL" if "vessel" in row["support"].lower()
            else "OTHER"
            for row in star118
        }),
    }
    r663_census = r663_safe["census"]
    if r686_safe_census != {
        "target": r663_safe["target"],
        "occurrences": r663_census["occurrences"],
        "positions": r663_census["positions"],
        "token_types": r663_census["token_types"],
        "documents": r663_census["documents"],
        "sites": r663_census["sites"],
        "support_groups": r663_census["support_groups"],
    }:
        raise AssertionError(f"R663 safe census/R686 ledger mismatch: {r686_safe_census}")
    non_ascii_numeral_classes = {
        "UNICODE_SUPERSCRIPT_FRACTION", "UNICODE_VULGAR_FRACTION",
        "AEGEAN_NUMBER_SEQUENCE", "AEGEAN_FRACTION_SEQUENCE",
        "LINEAR_A_FRACTION_SEQUENCE",
    }
    expanded_numeral_rows = [
        row for row in ledger
        if row["followed_numeral_class"] in non_ascii_numeral_classes
        or row["preceded_numeral_class"] in non_ascii_numeral_classes
    ]
    expanded_followed_classes = Counter(
        row["followed_numeral_class"] for row in expanded_numeral_rows
    )
    expanded_preceded_classes = Counter(
        row["preceded_numeral_class"] for row in expanded_numeral_rows
    )
    if (
        len(expanded_numeral_rows) != 286
        or len({row["sign"] for row in expanded_numeral_rows}) != 50
        or len({(row["sign"], row["physical_artifact_id"]) for row in expanded_numeral_rows}) != 229
        or expanded_followed_classes != Counter({
            "UNICODE_SUPERSCRIPT_FRACTION": 245,
            "LINEAR_A_FRACTION_SEQUENCE": 38,
            "UNICODE_VULGAR_FRACTION": 2,
            "NONE": 1,
        })
        or expanded_preceded_classes != Counter({
            "NONE": 285,
            "UNICODE_SUPERSCRIPT_FRACTION": 1,
        })
    ):
        raise AssertionError("R686 expanded numeral-adjacency exposure changed")
    extracted_target_counts = Counter(
        row["sign"] for row in ledger if row["sign"] in targets
    )
    expected_extracted_counts = {
        "*301": 289, "*306": 23, "*118": 26, "*314": 6,
        "*47": 9, "*333": 3, "*805": 4,
    }
    if {sign: extracted_target_counts[sign] for sign in targets} != expected_extracted_counts:
        raise AssertionError(f"R686 exact target extraction changed: {extracted_target_counts}")
    kh42 = baseline.get("KH42", {})
    if (
        kh42.get("site") != "Khania"
        or kh42.get("support") != "Tablet"
        or list(kh42.get("transliteratedWords") or [])[2] != "*307+*301["
    ):
        raise AssertionError("KH42 decorated *301 reconciliation locator changed")

    panels: dict[str, dict[str, Any]] = {}
    all_control_rows: list[dict[str, Any]] = []
    all_target_rows: list[dict[str, Any]] = []
    primary_vectors: tuple[
        dict[str, tuple[float, ...]], dict[str, tuple[float, ...]],
    ] | None = None
    for spec in build_panel_specs(r679_records, support_conflicted_artifacts):
        panel, control_rows, target_rows, vectors_a, vectors_b = score_panel(
            spec, ledger, controls, labels, targets, historical_counts
        )
        expected_panel_population(panel)
        panels[spec.panel_id] = panel
        all_control_rows.extend(control_rows)
        all_target_rows.extend(target_rows)
        if spec.controlling:
            primary_vectors = (vectors_a, vectors_b)
    if primary_vectors is None:
        raise AssertionError("R686 controlling panel absent")

    primary = panels[PRIMARY_PANEL]
    permutation = primary_permutation_test(
        primary, primary_vectors[0], primary_vectors[1], labels, permutations
    )
    primary["permutation_test"] = permutation
    primary_positive_control = (
        primary["minimum_directional_balanced_accuracy"] > MIN_BALANCED_ACCURACY
        and primary["all_direction_basic_positive_control_gates_pass"]
        and permutation["p_add_one"] <= ALPHA
        and permutation["wilson_95_upper"] <= ALPHA
    )
    primary["positive_control_gate"] = {
        "minimum_bidirectional_balanced_accuracy_strictly_greater_than_0_5": (
            primary["minimum_directional_balanced_accuracy"] > MIN_BALANCED_ACCURACY
        ),
        "each_class_recall_at_least_0_5_in_each_direction": primary[
            "all_direction_basic_positive_control_gates_pass"
        ],
        "joint_label_permutation_p_add_one_at_most_0_05": (
            permutation["p_add_one"] <= ALPHA
        ),
        "raw_binomial_wilson_95_upper_at_most_0_05": (
            permutation["wilson_95_upper"] <= ALPHA
        ),
        "pass": primary_positive_control,
        "fail_closed": True,
    }

    for panel_id, panel in panels.items():
        if panel_id == PRIMARY_PANEL:
            panel_control_pass = primary_positive_control
        else:
            panel_control_pass = panel["all_direction_basic_positive_control_gates_pass"]
        panel["panel_control_diagnostic_pass"] = panel_control_pass
        panel["panel_control_status"] = (
            "CONTROL_DIAGNOSTIC_PASS" if panel_control_pass
            else "CONTROL_DIAGNOSTIC_FAIL_CLOSED"
        )
        for target in targets:
            pre_gate = panel["targets"][target][
                "compatibility_pass_before_primary_permutation_gate"
            ]
            final_gate = panel_control_pass and pre_gate
            panel["targets"][target]["panel_compatibility_pass"] = final_gate
            panel["targets"][target]["panel_target_status"] = (
                "SYLLABOGRAM_CONTROL_COMPATIBLE_DEPLOYMENT_ONLY"
                if final_gate else "PANEL_TRANSPORT_ABSTAIN"
            )

    star118_all_panels_pass = all(
        panel["targets"]["*118"]["panel_compatibility_pass"]
        for panel in panels.values()
    )
    status = PASS_STATUS if star118_all_panels_pass else FAIL_STATUS
    for row in all_target_rows:
        if row["panel_id"] == PRIMARY_PANEL:
            row["control_direction_gate_pass"] = (
                row["control_direction_gate_pass"] and primary_positive_control
            )
            row["target_compatibility_gate_pass"] = (
                row["target_compatibility_gate_pass"] and primary_positive_control
            )
            if not row["target_compatibility_gate_pass"] and row["eligible"]:
                row["target_direction_status"] = "TRANSPORT_COMPATIBILITY_ABSTAIN"

    frontier_rows = build_frontier_rows(selected_refs, ledger, status)
    occurrence_rows = occurrence_tsv_rows(ledger)
    control_rows_tsv = control_tsv_rows(all_control_rows)
    target_rows_tsv = target_tsv_rows(all_target_rows)

    panel_order = [PRIMARY_PANEL, ALL_SITE_PANEL, STRICT_SUPPORT_PANEL, FULL_PANEL, R679_PANEL]
    report = {
        "round": ROUND,
        "status": status,
        "output_contract": OUTPUT_CONTRACT,
        "question": (
            "Does the sole R662 target-specific control-compatible deployment description "
            "transport across artifact-independent site domains under a newly specified "
            "position/boundary model?"
        ),
        "manifest": {
            "exact_input_pins": manifest,
            "generator": "analysis/r686_artifact_site_deployment_transport.py",
            "runtime_contract": {
                "python": sys.version.split()[0],
                "numpy": np.__version__,
                "deterministic_rng": "SPLITMIX64",
                "permutations": permutations,
                "checked_minimum_permutations": PERMUTATIONS,
                "checked_run": permutations >= PERMUTATIONS,
            },
        },
        "source_alignment": {
            "baseline_records": len(baseline),
            "baseline_record_array_exception": {
                "record_id": "KNZg57b",
                "transliteration_tokens": 0,
                "sign_tokens": 10,
                "status": "NO_TRANSLITERATION_LAYER_ROWS_EXACT_AUDITED_SKIP",
                "other_array_length_mismatches": 0,
            },
            "baseline_layers_accessed": [
                "transliteration_tokens", "sign_tokens", "record_identity", "site", "support"
            ],
            "semantic_translation_layer_accesses": 0,
            "r669_physical_artifact_helper_imported_from_pinned_source": True,
            "r661_priority_sign_set_reproduced": True,
            "r662_control_and_target_sets_reproduced": True,
            "r663_safe_census_metadata_parsed": True,
            "r663_safe_census_reproduced_from_r686_ledger": True,
            "r663_verdict_interpretation_function_and_suffix_fields_imported": False,
            "r684_status": r684_audit["status"],
            "r684_global_classifier_statistic_is_per_sign_replication": False,
            "r684_frontier_refs_exactly_rejoined_by_record_and_global_word_index": 5,
            "r684_frontier_sign_tokens_exact": 5,
            "r684_frontier_surface_alignment_raw_exact": 5,
            "r684_frontier_source_path_and_join_rule_exact": 5,
            "r679_exclusion_join_key": "EXACT_INSCRIPTION_ID_ONLY",
            "r679_artifact_id_field_used_for_exclusion": False,
            "r679_artifact_field_disagreement_rows": len(queue_artifact_mismatches),
            "r679_artifact_field_disagreement_records": len({
                row["inscription_id"] for row in queue_artifact_mismatches
            }),
            "r679_sensitivity_is_independent_replication": False,
            "source_or_corpus_writes": 0,
        },
        "population": {
            "known_control_signs_frozen_from_r662": 66,
            "known_syllabogram_controls_frozen_from_r662": 57,
            "known_named_logogram_controls_frozen_from_r662": 9,
            "frozen_priority_targets": list(targets),
            "new_raw_exact_plus_component_occurrence_counts": {
                sign: extracted_target_counts[sign] for sign in targets
            },
            "historical_r662_target_occurrence_counts": historical_counts,
            "historical_extraction_reconciliation": {
                "status": "HISTORICAL_EXTRACTION_MECHANISM_NOT_BYTE_REPRODUCIBLE",
                "only_count_difference": "*301_R686_289_VERSUS_R662_290",
                "decorated_near_match_excluded_by_r686": {
                    "record_id": "KH42",
                    "site": "Khania",
                    "support": "Tablet",
                    "line_no_1based": 2,
                    "token_index_1based": 1,
                    "baseline_word_index_0based": 2,
                    "transliteration_token": "*307+*301[",
                },
                "admitting_decorated_near_match_yields_historical_count": 290,
                "r661_exact_hyphen_no_plus_count_for_star301": 274,
            },
            "target_star118": star118_population,
            "ledger_occurrence_rows_controls_and_targets": len(ledger),
            "r679_queue_rows": 157,
            "r679_unique_exposed_records": len(r679_records),
            "physical_artifact_census": artifact_audit,
        },
        "feature_contract": {
            "features": list(FEATURES),
            "count": len(FEATURES),
            "unit": "RAW_EXACT_HYPHEN_SEGMENT_PLUS_COMPONENT",
            "subscript_policy": "UNICODE_SUBSCRIPT_DIGITS_TO_ASCII_FOR_CONTROL_IDENTITY",
            "component_surface_alignment_counts": dict(sorted(
                component_alignment_counts.items()
            )),
            "declared_subscript_normalization_mappings": [
                {
                    "source_surface": source,
                    "normalized_identity": normalized,
                    "occurrences": count,
                }
                for (source, normalized), count in sorted(
                    normalized_component_mappings.items()
                )
            ],
            "damaged_or_decorated_components_admitted": False,
            "standalone": "ONE_HYPHEN_SEGMENT_AND_ONE_PLUS_COMPONENT",
            "plus_compound": (
                "THE_TARGET_COMPONENT_OCCURS_INSIDE_A_PLUS_SEPARATED_HYPHEN_SEGMENT; "
                "A_PLUS_ELSEWHERE_IN_THE_TOKEN_DOES_NOT_SET_THE_FEATURE"
            ),
            "initial_medial_final": "POSITION_OF_TARGET_BEARING_SEGMENT_IN_A_MULTI_SEGMENT_HYPHENATED_TOKEN",
            "numeral_adjacency": (
                "IMMEDIATE_SAME_LINE_WHOLE_TOKEN_MATCHES_ASCII_INTEGER_OR_SIMPLE_FRACTION, "
                "SUPERSCRIPT_FRACTION, VULGAR_FRACTION, AEGEAN_NUMBER_U+10107-U+10133, "
                "AEGEAN_FRACTION_U+10140-U+1018F, OR_LINEAR_A_FRACTION_U+10740-U+1075F"
            ),
            "numeral_inventory_audit": numeral_audit,
            "rows_changed_relative_to_ascii_only_numeral_proxy": len(expanded_numeral_rows),
            "signs_changed_relative_to_ascii_only_numeral_proxy": len({
                row["sign"] for row in expanded_numeral_rows
            }),
            "sign_artifacts_changed_relative_to_ascii_only_numeral_proxy": len({
                (row["sign"], row["physical_artifact_id"])
                for row in expanded_numeral_rows
            }),
            "changed_row_followed_numeral_classes": dict(sorted(
                expanded_followed_classes.items()
            )),
            "changed_row_preceded_numeral_classes": dict(sorted(
                expanded_preceded_classes.items()
            )),
            "line_boundary": "TOKEN_IS_FIRST_OR_LAST_NON_NEWLINE_ITEM_ON_BASELINE_LINE",
            "artifact_equal_weighting": (
                "MEAN_OCCURRENCE_VECTOR_WITHIN_PHYSICAL_ARTIFACT_THEN_EQUAL_MEAN_ACROSS_ARTIFACTS"
            ),
            "scaling": "POPULATION_SD_DDOF_0_FIT_ON_TRAINING_CONTROL_SIGNS_ONLY",
            "centroids": "FIT_ON_TRAINING_CONTROL_SIGNS_ONLY",
            "heldout_control_sign_excluded_from_scaling_and_centroids": True,
            "zero_variance_training_features_across_all_folds": 0,
            "support_indicator_features_in_controlling_analysis": 0,
            "historical_r662_feature_count": 17,
            "historical_r662_generator_or_feature_ledger_available": False,
            "historical_r662_result_reproduced_as_new_model": False,
        },
        "method_change_audit": {
            "rejected_provisional_panel": (
                "NON_HT_TABLET_VERSUS_ALL_SITE_NON_TABLET_43_CONTROLS_39_SYLLABOGRAM_4_NAMED_LOGOGRAM"
            ),
            "rejection_reason": (
                "THE_NON_TABLET_DOMAIN_INCLUDED_HAGHIA_TRIADA_AND_WAS_NOT_A_GENUINELY_SITE_RESTRICTED_COMPARATOR"
            ),
            "adopted_strict_panel": STRICT_SUPPORT_PANEL,
            "adopted_strict_pool": {
                "controls": 42, "syllabograms": 39, "named_logograms": 3,
            },
            "change_silently_applied": False,
        },
        "controlling_panel": primary,
        "named_sensitivities": {
            panel_id: panels[panel_id]
            for panel_id in panel_order if panel_id != PRIMARY_PANEL
        },
        "target_selection_audit": {
            "all_seven_frozen_targets_reported": True,
            "historical_positive_target": "*118",
            "historical_target_was_post_hoc_selected": True,
            "confirmatory_target_inference_allowed": False,
            "minimum_p_value_selected": False,
            "p_values_combined": False,
        },
        "empirical_loo_compatibility_rank_contract": {
            "nonconformity": (
                "TRAIN_ONLY_SCALED_EUCLIDEAN_DISTANCE; TRUE_CLASS_DISTANCE_FOR_CLASS_CONDITIONAL_RANKS; "
                "MINIMUM_OF_TWO_CLASS_DISTANCES_FOR_OVERALL_RANK"
            ),
            "control_calibration": (
                "EACH_CONTROL_SCORE_USES_THE_OPPOSITE_DOMAIN_VECTOR_AND_EXCLUDES_THAT_SIGN_FROM_SCALING_AND_CENTROIDS"
            ),
            "fold_matched_target_score": (
                "FOR_EACH_HELDOUT_CONTROL_THE_TARGET_IS_RESCORED_WITH_THE_SAME_CONTROL_EXCLUDED_FROM_SCALING_AND_CENTROIDS"
            ),
            "point_prediction_score": (
                "TARGET_VECTOR_SCORED_AGAINST_ALL_ELIGIBLE_TRAINING_DOMAIN_CONTROLS"
            ),
            "tail": (
                "HELDOUT_CONTROL_NONCONFORMITY_GREATER_THAN_OR_EQUAL_TO_FOLD_MATCHED_TARGET"
            ),
            "add_one": True,
            "formal_exchangeable_conformal_p_value": False,
            "interpretation": "EMPIRICAL_POST_SELECTION_LOO_COMPATIBILITY_RANK_ONLY",
            "alpha": ALPHA,
            "primary_named_logogram_controls": 5,
            "minimum_primary_named_logogram_empirical_rank_fraction": 1 / 6,
            "named_logogram_class_exclusion_allowed": False,
        },
        "decision_logic": {
            "primary_positive_control_requires": [
                "MINIMUM_BIDIRECTIONAL_BALANCED_ACCURACY_STRICTLY_GREATER_THAN_0_5",
                "EACH_CLASS_RECALL_AT_LEAST_0_5_IN_EACH_DIRECTION",
                "JOINT_LABEL_PERMUTATION_P_ADD_ONE_AT_MOST_0_05",
                "RAW_BINOMIAL_WILSON_95_UPPER_AT_MOST_0_05",
            ],
            "direction_target_compatibility_requires": [
                "AT_LEAST_5_PHYSICAL_ARTIFACTS_IN_TEST_DOMAIN",
                "DIRECTION_CONTROL_GATE_PASS",
                "PREDICTED_SYLLABOGRAM_CONTROL_CLASS",
                "SYLLABOGRAM_EMPIRICAL_FOLD_MATCHED_LOO_RANK_FRACTION_GREATER_THAN_0_05",
                "OVERALL_EMPIRICAL_FOLD_MATCHED_LOO_RANK_FRACTION_GREATER_THAN_0_05",
            ],
            "maximum_status_requires_every_panel_control_and_star118_target_gate": True,
            "any_underpowered_flip_ood_or_control_failure": FAIL_STATUS,
            "maximum_status": PASS_STATUS,
            "observed_status": status,
            "fail_closed": True,
        },
        "frontier_impact": {
            "r684_reference_rows": len(frontier_rows),
            "reference_ids": [row["r684_reference_id"] for row in frontier_rows],
            "r684_overlay_written": False,
            "r684_remains_current_semantic_interface": True,
        },
        "outputs": {
            "report": relative(REPORT_PATH),
            "occurrence_ledger": relative(OCCURRENCE_PATH),
            "control_transport_scores": relative(CONTROL_PATH),
            "target_transport_scores": relative(TARGET_PATH),
            "frontier_impact": relative(FRONTIER_PATH),
            "results": relative(RESULTS_PATH),
        },
        "firewall": {
            "standalone_report_only": True,
            "r684_edition_overlay_fields_added": 0,
            "canonical_translation_writes": 0,
            "source_writes": 0,
            "semantic_mutations": 0,
            "readings_promoted": 0,
            "roles_promoted": 0,
            "sign_classes_promoted": 0,
            "sign_values_promoted": 0,
            "glosses_promoted": 0,
            "morphemes_promoted": 0,
            "translations_changed": 0,
            "language_affiliations_promoted": 0,
            "inherited_r663_semantic_labels_imported": 0,
            "minimum_p_value_selected": False,
            "p_values_combined": False,
        },
        "claim_ceiling": [
            "R686 is a post-discovery deployment-transport calibration, not decipherment.",
            "A passing result can show only cross-site compatibility with a control deployment geometry, never intrinsic sign class.",
            "The named-logogram class cannot be excluded: the primary class-conditional empirical rank fraction has minimum 1/6.",
            "No sound, value, role, reading, gloss, morpheme, translation, or affiliation is promoted.",
        ],
    }
    assert_safe_outputs(report, occurrence_rows, control_rows_tsv, target_rows_tsv, frontier_rows)
    return report, occurrence_rows, control_rows_tsv, target_rows_tsv, frontier_rows


def results_text(report: dict[str, Any]) -> str:
    primary = report["controlling_panel"]
    permutation = primary["permutation_test"]
    target = primary["targets"]["*118"]
    lines = [
        "=" * 78,
        "R686 -- ARTIFACT/SITE-CONDITIONED DEPLOYMENT TRANSPORT",
        "=" * 78,
        f"STATUS: {report['status']}",
        "",
        "SOURCE-ALIGNED POPULATION",
        "  Baseline: 1,721 records; semantic translation-layer accesses: 0.",
        "  Frozen controls/targets: 57 syllabograms + 9 named logograms; 7 targets.",
        "  *118: 26 occurrences / 24 records / 24 face-collapsed artifacts / 7 sites / 3 supports.",
        "  R684 exact frontier joins: 5, by record plus baseline global-word locator.",
        "  R669 physical-artifact collapse helper: exact pinned source import.",
        "",
        "CONTROLLING TABLET-ONLY SITE TRANSPORT",
        f"  Eligible controls: {primary['eligible_controls']} = {primary['eligible_syllabogram_controls']} syllabograms + {primary['eligible_named_logogram_controls']} named logograms.",
        "  *118 physical artifacts: Haghia Triada=12; non-Haghia Triada tablets=7.",
    ]
    for direction in primary["direction_diagnostics"]:
        lines.append(
            f"  {direction['direction_id']} {direction['train_domain']} -> {direction['test_domain']}: "
            f"BA={direction['balanced_accuracy']:.12f}; syll recall={direction['recall_syllabogram']:.12f}; "
            f"named-logogram recall={direction['recall_named_logogram']:.12f}; "
            f"basic gate={'PASS' if direction['basic_positive_control_gate_pass'] else 'FAIL'}."
        )
    lines.extend([
        f"  Primary statistic=min directional BA={permutation['observed_minimum_balanced_accuracy']:.12f}.",
        f"  Permutations={permutation['permutations']}; exceedances={permutation['exceedances']}; +1 p={permutation['p_add_one']:.12f}; Wilson95=[{permutation['wilson_95_lower']:.12f},{permutation['wilson_95_upper']:.12f}].",
        f"  Wilson-upper gate: {'PASS' if primary['positive_control_gate']['raw_binomial_wilson_95_upper_at_most_0_05'] else 'FAIL_CLOSED'} (upper <= 0.05 required).",
        f"  Positive-control gate: {'PASS' if primary['positive_control_gate']['pass'] else 'FAIL_CLOSED'}.",
        "",
        "*118 TARGET COMPATIBILITY / EMPIRICAL FOLD-MATCHED LOO RANKS",
    ])
    for direction in target["directions"]:
        lines.append(
            f"  {direction['direction_id']}: test artifacts={direction['test_artifacts']}; "
            f"prediction={direction['predicted_control_class']}; "
            f"margin(logogram-positive)={float_text(direction['margin_named_logogram_positive'])}; "
            f"rank_syll={float_text(direction['syllabogram_empirical_loo_rank_fraction'])}; "
            f"rank_log={float_text(direction['named_logogram_empirical_loo_rank_fraction'])}; "
            f"rank_overall={float_text(direction['overall_empirical_loo_rank_fraction'])}; "
            f"gate={'PASS' if direction['compatibility_gate_pass'] else 'FAIL'}."
        )
    lines.extend([
        "  These are post-selection empirical ranks, not exchangeable conformal p-values.",
        "  Named-logogram exclusion is forbidden; five primary controls imply minimum rank=1/6.",
        "",
        "NAMED SENSITIVITIES (NEVER SELECTED OR COMBINED)",
    ])
    for panel_id, panel in report["named_sensitivities"].items():
        star = panel["targets"]["*118"]
        direction_text = "; ".join(
            f"{item['direction_id']} BA={panel['direction_diagnostics'][index]['balanced_accuracy']:.6f} "
            f"pred={item['predicted_control_class']} artifacts={item['test_artifacts']}"
            for index, item in enumerate(star["directions"])
        )
        lines.append(
            f"  {panel_id}: controls={panel['eligible_controls']} "
            f"({panel['eligible_syllabogram_controls']}/{panel['eligible_named_logogram_controls']}); "
            f"control={panel['panel_control_status']}; target={'PASS' if star['panel_compatibility_pass'] else 'ABSTAIN'}; {direction_text}."
        )
    lines.extend([
        "  Rejected provisional pool: 43=39/4 compared non-HT Tablets with all-site",
        "  non-Tablets. Adopted strict non-HT pool: 42=39/3.",
        "",
        "CLAIM CEILING",
        "  R686 is standalone and post-discovery. R684 remains the current semantic interface.",
        "  No R684 overlay, source/canonical write, class/value/role/reading/gloss/",
        "  morpheme/translation/affiliation promotion, p-value selection, or combination.",
        "=" * 78,
        "",
    ])
    return "\n".join(lines)


def atomic_write(path: Path, value: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp-r686")
    temporary.write_bytes(value)
    temporary.replace(path)


def write_reports(
    report: dict[str, Any], occurrence_rows: Sequence[dict[str, str]],
    control_rows: Sequence[dict[str, str]], target_rows: Sequence[dict[str, str]],
    frontier_rows: Sequence[dict[str, str]],
) -> None:
    atomic_write(REPORT_PATH, canonical_json_bytes(report))
    atomic_write(OCCURRENCE_PATH, tsv_bytes(occurrence_rows, OCCURRENCE_FIELDS))
    atomic_write(CONTROL_PATH, tsv_bytes(control_rows, CONTROL_FIELDS))
    atomic_write(TARGET_PATH, tsv_bytes(target_rows, TARGET_FIELDS))
    atomic_write(FRONTIER_PATH, tsv_bytes(frontier_rows, FRONTIER_FIELDS))
    atomic_write(RESULTS_PATH, results_text(report).encode("utf-8"))


def generate(
    *, reports: bool = False, permutations: int = PERMUTATIONS,
    allow_smoke: bool = False,
) -> dict[str, Any]:
    if reports and permutations < PERMUTATIONS:
        raise ValueError("smoke runs cannot write checked R686 outputs")
    input_before = {path: sha256(path) for path in PINNED_SHA256}
    try:
        report, occurrence_rows, control_rows, target_rows, frontier_rows = evaluate(
            permutations=permutations, allow_smoke=allow_smoke
        )
        if reports:
            write_reports(report, occurrence_rows, control_rows, target_rows, frontier_rows)
    finally:
        input_after = {path: sha256(path) for path in PINNED_SHA256}
        if input_after != input_before:
            raise AssertionError("raw-byte guard: an exact R686 input changed")
    return {
        "report": report,
        "occurrence_rows": occurrence_rows,
        "control_rows": control_rows,
        "target_rows": target_rows,
        "frontier_rows": frontier_rows,
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-reports", action="store_true")
    parser.add_argument("--permutations", type=int, default=PERMUTATIONS)
    parser.add_argument("--allow-smoke", action="store_true")
    args = parser.parse_args(list(argv) if argv is not None else None)
    result = generate(
        reports=args.write_reports, permutations=args.permutations,
        allow_smoke=args.allow_smoke,
    )
    print(results_text(result["report"]), end="")
    if args.write_reports:
        print(f"wrote report: {relative(REPORT_PATH)}")
        print(f"wrote occurrence ledger: {relative(OCCURRENCE_PATH)}")
        print(f"wrote control scores: {relative(CONTROL_PATH)}")
        print(f"wrote target scores: {relative(TARGET_PATH)}")
        print(f"wrote frontier impact: {relative(FRONTIER_PATH)}")
        print(f"wrote results: {relative(RESULTS_PATH)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
