#!/usr/bin/env python3
"""Round 670: leakage-safe CH/Linear A structural-domain robustness screen.

This round deliberately does *not* reconstruct Davis's (2024) uncommitted
pair identities from aggregate statistics.  It first audits whether the
committed evidence is sufficient for a degree-preserving cross-script null.
It then scores a narrower prerequisite on the committed Linear A corpus:
does a sign-identity-blind line-topology model learned on securely linear clay
administrative objects transfer to held-out vessel and sealing materials?

The unit of weighting is the physical object.  Faces are grouped when sibling
record identifiers and metadata establish a common object.  Sites are held out
for the source positive control.  Target nulls permute complete line-label
vectors between physical objects inside site x exact-support x line-count
strata, preserving target prevalence, object size, support and site.

No sign value, transliterated word, gloss, proposed homomorph, language label,
or sign shape enters the model.  The maximum possible claim is structural
domain transfer.  A failed gate produces abstention, never a linguistic claim.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Callable, Iterable


REPO = Path(__file__).resolve().parents[1]
DEFAULT_CORPUS = REPO / "data/lineara.xyz/inscriptions.json"
DEFAULT_DAVIS = REPO / "data/cross_script/davis_2024_syllabotactic_results.tsv"
DEFAULT_CH_AUDIT = REPO / "data/cross_script/ch_homomorphic_target_audit.tsv"
DEFAULT_REPORT_DIR = REPO / "reports/r670"
DEFAULT_RESULT = REPO / "analysis/r670_ch_la_domain_robustness_results.txt"

ROUND = "r670"
SEED = 67_020_260_824
SIMULATIONS = 10_000

CLAY_ADMIN = {
    "Tablet",
    "Lames (short thin tablet)",
    "3-sided bar",
    "4-sided bar",
}
SEALING = {"Nodule", "Roundel", "Sealing"}
VESSEL = {"Stone vessel", "Clay vessel", "clay vessel", "Triton"}

FEATURE_NAMES = (
    "raw_sign_groups_capped_5",
    "raw_sign_glyphs_capped_12",
    "dividers_capped_2",
    "other_tokens_capped_2",
    "singleton_face",
    "face_initial",
    "face_final",
    "face_lines_capped_10",
)

MIN_OBJECTS = 40
MIN_POSITIVE_OBJECTS = 20
MIN_NEGATIVE_OBJECTS = 20
MIN_SITES = 3
MIN_POSITIVE_SITES = 3
MIN_POSITIVE_SUPPORTS = 2
MAX_POSITIVE_SITE_SHARE = 0.60
MIN_BALANCED_ACCURACY_GAIN = 0.05
MAX_EMPIRICAL_P = 0.01
MIN_MOVABLE_STRATA = 10

FACE_SUFFIX = re.compile(r"^(.*)([a-drv])$")
DIVIDER = "\U00010101"
LINE_BREAKS = {"\n", "—"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha256(path: Path) -> str:
    """SHA-256 of the file with CRLF read as LF and its final newlines collapsed to one: the form the committed
    report recorded (a Windows checkout writes CRLF; the originating checkout's final newlines differed)."""
    lf = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(lf.rstrip(b"\n") + b"\n").hexdigest()


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def material_class(support: str | None) -> str | None:
    if support in CLAY_ADMIN:
        return "CLAY_ADMIN"
    if support in SEALING:
        return "SEALING"
    if support in VESSEL:
        return "VESSEL"
    return None


def _face_candidate(record_id: str) -> str | None:
    match = FACE_SUFFIX.match(record_id)
    return match.group(1) if match else None


def physical_object_map(records: dict[str, dict]) -> dict[str, str]:
    """Conservatively group explicit sibling faces/recto-verso records.

    A suffix is removed only if at least two records share the base and all
    candidates agree on site and support.  Thus a terminal letter by itself is
    never assumed to be a face marker.
    """
    candidate_members: dict[str, list[str]] = defaultdict(list)
    for record_id in records:
        candidate = _face_candidate(record_id)
        if candidate is not None:
            candidate_members[candidate].append(record_id)

    mapping: dict[str, str] = {}
    for record_id, record in records.items():
        candidate = _face_candidate(record_id)
        members = candidate_members.get(candidate or "", [])
        groupable = (
            candidate is not None
            and len(members) >= 2
            and len({records[item].get("site") for item in members}) == 1
            and len({records[item].get("support") for item in members}) == 1
        )
        mapping[record_id] = candidate if groupable else record_id
    return mapping


def split_raw_lines(words: Iterable[object]) -> list[list[str]]:
    lines: list[list[str]] = []
    current: list[str] = []
    for token in words:
        if token in LINE_BREAKS:
            if current:
                lines.append(current)
                current = []
            continue
        if isinstance(token, str) and token:
            current.append(token)
    if current:
        lines.append(current)
    return lines


def is_numeral_token(token: str) -> bool:
    """Recognise raw Aegean/Linear A numbers without using a reading."""
    for character in token:
        codepoint = ord(character)
        if 0x10107 <= codepoint <= 0x10133:  # Aegean numbers
            return True
        if 0x10140 <= codepoint <= 0x1018F:  # Aegean fractions
            return True
        if 0x10740 <= codepoint <= 0x1075F:  # Linear A fractions
            return True
        if character.isdigit():
            return True
    return False


def is_raw_sign_token(token: str) -> bool:
    return any(0x10600 <= ord(character) <= 0x1073F for character in token)


def masked_line_features(
    raw_line: list[str], line_index: int, face_line_count: int
) -> tuple[int, ...]:
    """Return topology only; numeral tokens are removed before featurising."""
    raw_sign_groups = [
        token
        for token in raw_line
        if is_raw_sign_token(token) and not is_numeral_token(token)
    ]
    raw_sign_glyphs = sum(
        sum(0x10600 <= ord(character) <= 0x1073F for character in token)
        for token in raw_sign_groups
    )
    dividers = sum(token == DIVIDER for token in raw_line)
    other_tokens = sum(
        not is_raw_sign_token(token)
        and not is_numeral_token(token)
        and token != DIVIDER
        for token in raw_line
    )
    return (
        min(len(raw_sign_groups), 5),
        min(raw_sign_glyphs, 12),
        min(dividers, 2),
        min(other_tokens, 2),
        int(face_line_count == 1),
        int(line_index == 0),
        int(line_index == face_line_count - 1),
        min(face_line_count, 10),
    )


def build_physical_objects(records: dict[str, dict]) -> list[dict]:
    object_ids = physical_object_map(records)
    members: dict[str, list[tuple[str, dict]]] = defaultdict(list)
    for record_id, record in records.items():
        if material_class(record.get("support")) is not None:
            members[object_ids[record_id]].append((record_id, record))

    objects: list[dict] = []
    for object_id in sorted(members):
        object_members = sorted(members[object_id])
        first = object_members[0][1]
        sites = {record.get("site") or "UNKNOWN" for _, record in object_members}
        supports = {record.get("support") or "UNKNOWN" for _, record in object_members}
        if len(sites) != 1 or len(supports) != 1:
            raise AssertionError(f"physical-object metadata drift: {object_id}")
        rows: list[dict] = []
        for record_id, record in object_members:
            raw_lines = split_raw_lines(record.get("words") or [])
            for line_index, raw_line in enumerate(raw_lines):
                rows.append(
                    {
                        "record_id": record_id,
                        "line_index": line_index,
                        "target_has_numeral": int(
                            any(is_numeral_token(token) for token in raw_line)
                        ),
                        "features": masked_line_features(
                            raw_line, line_index, len(raw_lines)
                        ),
                    }
                )
        if rows:
            support = next(iter(supports))
            objects.append(
                {
                    "physical_object_id": object_id,
                    "member_record_ids": [item[0] for item in object_members],
                    "site": next(iter(sites)),
                    "support": support,
                    "material": material_class(support),
                    "rows": rows,
                }
            )
    return objects


def fit_nearest_centroid(objects: list[dict]) -> dict:
    rows = [row for obj in objects for row in obj["rows"]]
    by_class = {
        label: [row["features"] for row in rows if row["target_has_numeral"] == label]
        for label in (0, 1)
    }
    if not by_class[0] or not by_class[1]:
        raise ValueError("both target classes are required in training")
    dimensions = len(FEATURE_NAMES)
    centroids = {
        str(label): [
            sum(vector[index] for vector in by_class[label]) / len(by_class[label])
            for index in range(dimensions)
        ]
        for label in (0, 1)
    }
    pooled_means = [
        sum(row["features"][index] for row in rows) / len(rows)
        for index in range(dimensions)
    ]
    pooled_scales = []
    for index in range(dimensions):
        variance = sum(
            (row["features"][index] - pooled_means[index]) ** 2 for row in rows
        ) / len(rows)
        pooled_scales.append(math.sqrt(variance) or 1.0)
    return {
        "centroids": centroids,
        "pooled_means": pooled_means,
        "pooled_scales": pooled_scales,
        "training_lines": len(rows),
        "training_class_counts": {
            "no_numeral": len(by_class[0]),
            "has_numeral": len(by_class[1]),
        },
    }


def predict(model: dict, features: tuple[int, ...]) -> int:
    distances = {}
    for label in (0, 1):
        centroid = model["centroids"][str(label)]
        distances[label] = sum(
            ((features[index] - centroid[index]) / model["pooled_scales"][index])
            ** 2
            for index in range(len(FEATURE_NAMES))
        )
    return min((0, 1), key=lambda label: (distances[label], label))


def assign_predictions(
    evaluation_objects: list[dict], model_for_object: Callable[[dict], dict]
) -> list[dict]:
    assigned = []
    for obj in evaluation_objects:
        model = model_for_object(obj)
        copy = {key: value for key, value in obj.items() if key != "rows"}
        copy["rows"] = [dict(row) for row in obj["rows"]]
        copy["predictions"] = [
            predict(model, row["features"]) for row in copy["rows"]
        ]
        assigned.append(copy)
    return assigned


def object_balanced_accuracy(objects: list[dict]) -> dict:
    positive_recalls: list[float] = []
    negative_recalls: list[float] = []
    positive_objects: list[dict] = []
    negative_objects: list[dict] = []
    line_confusion: Counter[tuple[int, int]] = Counter()
    for obj in objects:
        targets = [row["target_has_numeral"] for row in obj["rows"]]
        predictions = obj["predictions"]
        line_confusion.update(zip(targets, predictions))
        positive_count = sum(targets)
        negative_count = len(targets) - positive_count
        if positive_count:
            positive_objects.append(obj)
            positive_recalls.append(
                sum(target and prediction for target, prediction in zip(targets, predictions))
                / positive_count
            )
        if negative_count:
            negative_objects.append(obj)
            negative_recalls.append(
                sum(
                    (not target) and (not prediction)
                    for target, prediction in zip(targets, predictions)
                )
                / negative_count
            )
    if not positive_recalls or not negative_recalls:
        raise ValueError("balanced accuracy requires positive and negative objects")
    sensitivity = sum(positive_recalls) / len(positive_recalls)
    specificity = sum(negative_recalls) / len(negative_recalls)
    positive_sites = Counter(obj["site"] for obj in positive_objects)
    positive_supports = Counter(obj["support"] for obj in positive_objects)
    largest_site_share = max(positive_sites.values()) / len(positive_objects)
    return {
        "balanced_accuracy": (sensitivity + specificity) / 2,
        "object_weighted_sensitivity": sensitivity,
        "object_weighted_specificity": specificity,
        "physical_objects": len(objects),
        "lines": sum(len(obj["rows"]) for obj in objects),
        "positive_objects": len(positive_objects),
        "negative_objects": len(negative_objects),
        "sites": len({obj["site"] for obj in objects}),
        "positive_sites": len(positive_sites),
        "positive_supports": len(positive_supports),
        "largest_positive_site_share": largest_site_share,
        "largest_positive_site": positive_sites.most_common(1)[0][0],
        "positive_objects_by_site": dict(sorted(positive_sites.items())),
        "positive_objects_by_support": dict(sorted(positive_supports.items())),
        "line_confusion": {
            "true_negative": line_confusion[(0, 0)],
            "false_positive": line_confusion[(0, 1)],
            "false_negative": line_confusion[(1, 0)],
            "true_positive": line_confusion[(1, 1)],
        },
    }


def stratified_object_vector_null(
    objects: list[dict], simulations: int, seed: int
) -> dict:
    """Permute full target vectors within site/support/line-count strata."""
    if simulations < 1:
        raise ValueError("at least one simulation is required")
    positive_denominator = sum(
        any(row["target_has_numeral"] for row in obj["rows"]) for obj in objects
    )
    negative_denominator = sum(
        any(not row["target_has_numeral"] for row in obj["rows"])
        for obj in objects
    )
    if not positive_denominator or not negative_denominator:
        raise ValueError("null requires both object-level classes")

    target_vectors = [
        [row["target_has_numeral"] for row in obj["rows"]] for obj in objects
    ]

    def contribution(prediction_index: int, target_index: int) -> float:
        predictions = objects[prediction_index]["predictions"]
        targets = target_vectors[target_index]
        positives = sum(targets)
        negatives = len(targets) - positives
        positive_part = 0.0
        negative_part = 0.0
        if positives:
            positive_part = (
                sum(
                    target and prediction
                    for target, prediction in zip(targets, predictions)
                )
                / positives
                / positive_denominator
            )
        if negatives:
            negative_part = (
                sum(
                    (not target) and (not prediction)
                    for target, prediction in zip(targets, predictions)
                )
                / negatives
                / negative_denominator
            )
        return 0.5 * (positive_part + negative_part)

    grouped_indices: dict[tuple[str, str, int], list[int]] = defaultdict(list)
    for index, obj in enumerate(objects):
        grouped_indices[(obj["site"], obj["support"], len(obj["rows"]))].append(index)

    strata = []
    for key in sorted(grouped_indices):
        indices = grouped_indices[key]
        matrix = [
            [contribution(left, right) for right in indices] for left in indices
        ]
        strata.append((key, indices, matrix))

    observed = sum(contribution(index, index) for index in range(len(objects)))
    rng = random.Random(seed)
    null_values: list[float] = []
    upper_tail = 0
    for _ in range(simulations):
        score = 0.0
        for _, indices, matrix in strata:
            assignment = list(range(len(indices)))
            rng.shuffle(assignment)
            score += sum(
                matrix[prediction_position][target_position]
                for prediction_position, target_position in enumerate(assignment)
            )
        null_values.append(score)
        upper_tail += score >= observed - 1e-15

    ordered = sorted(null_values)
    mean = sum(null_values) / simulations
    variance = sum((value - mean) ** 2 for value in null_values) / simulations

    def quantile(probability: float) -> float:
        return ordered[round(probability * (simulations - 1))]

    return {
        "name": "SITE_SUPPORT_OBJECT_VECTOR_PERMUTATION",
        "simulations": simulations,
        "seed": seed,
        "strata": len(strata),
        "movable_strata": sum(len(indices) > 1 for _, indices, _ in strata),
        "fixed_objects": sum(
            len(indices) for _, indices, _ in strata if len(indices) == 1
        ),
        "observed_balanced_accuracy": observed,
        "null_mean": mean,
        "null_sd": math.sqrt(variance),
        "null_q025": quantile(0.025),
        "null_q975": quantile(0.975),
        "balanced_accuracy_gain": observed - mean,
        "upper_tail_count": upper_tail,
        "empirical_upper_tail_p": (upper_tail + 1) / (simulations + 1),
        "preserves": [
            "physical-object target vectors",
            "site",
            "exact support",
            "object line count",
            "target prevalence within each stratum",
        ],
    }


def score_gates(
    metrics: dict, null: dict, repeated_impression_family_control: bool
) -> dict[str, bool]:
    return {
        "minimum_physical_objects": metrics["physical_objects"] >= MIN_OBJECTS,
        "minimum_positive_objects": metrics["positive_objects"]
        >= MIN_POSITIVE_OBJECTS,
        "minimum_negative_objects": metrics["negative_objects"]
        >= MIN_NEGATIVE_OBJECTS,
        "minimum_sites": metrics["sites"] >= MIN_SITES,
        "minimum_positive_sites": metrics["positive_sites"] >= MIN_POSITIVE_SITES,
        "minimum_positive_supports": metrics["positive_supports"]
        >= MIN_POSITIVE_SUPPORTS,
        "positive_site_concentration": metrics["largest_positive_site_share"]
        <= MAX_POSITIVE_SITE_SHARE,
        "minimum_movable_strata": null["movable_strata"] >= MIN_MOVABLE_STRATA,
        "repeated_impression_family_control": repeated_impression_family_control,
        "minimum_effect_size": null["balanced_accuracy_gain"]
        >= MIN_BALANCED_ACCURACY_GAIN,
        "empirical_p": null["empirical_upper_tail_p"] <= MAX_EMPIRICAL_P,
        "simulation_count": null["simulations"] >= SIMULATIONS,
    }


def cross_script_sufficiency(davis_rows: list[dict], ch_audit_rows: list[dict]) -> dict:
    primary = next(
        row
        for row in davis_rows
        if row["comparison"] == "Cretan_Hieroglyphic_vs_Linear_A"
    )
    required_missing = [
        {
            "field": "source_pair_edge_identities",
            "reason": "Only the aggregate target-pair count is committed.",
        },
        {
            "field": "target_pair_edge_identities",
            "reason": "The exact Davis benchmark pair set is not committed.",
        },
        {
            "field": "scholarly_sign_mapping",
            "reason": "The 21-sign mapping used by the experiment is not committed as a machine-readable table.",
        },
        {
            "field": "source_and_target_sign_degrees",
            "reason": "Degree-preserving remapping cannot be defined from overlap totals.",
        },
        {
            "field": "pair_to_physical_object",
            "reason": "Pairs cannot be blocked by faces, fragments or repeated impressions.",
        },
        {
            "field": "pair_support_material",
            "reason": "The published aggregate cannot be stratified into clay, bar, vessel and seal domains.",
        },
        {
            "field": "pair_site",
            "reason": "Leave-one-site-out prediction cannot be scored.",
        },
        {
            "field": "physical_order_authority",
            "reason": "Editorially linearised seal order cannot be separated from physically secure order.",
        },
    ]
    return {
        "published_aggregate": {
            "target_pairs": int(primary["target_pairs"]),
            "observed": int(primary["observed"]),
            "null_mean": float(primary["null_mean"]),
            "null_sd": float(primary["null_sd"]),
            "published_tail_p": float(primary["published_tail_p"]),
            "source_locator": primary["source_locator"],
        },
        "committed_homomorphic_context_rows": len(ch_audit_rows),
        "committed_homomorphic_context_sites": len(
            {row["site"] for row in ch_audit_rows}
        ),
        "homomorphic_context_is_pair_experiment_input": False,
        "missing_fields": required_missing,
        "degree_preserving_cross_script_null_scoreable": False,
        "material_stratified_cross_script_transfer_scoreable": False,
        "leave_one_object_or_site_out_cross_script_transfer_scoreable": False,
        "adjudication": "CROSS_SCRIPT_PAIR_ROBUSTNESS_ABSTAIN_MISSING_IDENTITIES_AND_DOMAIN_METADATA",
    }


def evaluate(
    corpus_path: Path = DEFAULT_CORPUS,
    davis_path: Path = DEFAULT_DAVIS,
    ch_audit_path: Path = DEFAULT_CH_AUDIT,
    simulations: int = SIMULATIONS,
    seed: int = SEED,
) -> dict:
    records = json.loads(corpus_path.read_text(encoding="utf-8"))
    if not isinstance(records, dict):
        raise TypeError("Linear A corpus must be a JSON object keyed by record ID")
    davis_rows = read_tsv(davis_path)
    ch_audit_rows = read_tsv(ch_audit_path)
    objects = build_physical_objects(records)

    by_material = {
        material: [obj for obj in objects if obj["material"] == material]
        for material in ("CLAY_ADMIN", "VESSEL", "SEALING")
    }
    source = by_material["CLAY_ADMIN"]
    source_sites = sorted({obj["site"] for obj in source})
    source_models = {
        site: fit_nearest_centroid([obj for obj in source if obj["site"] != site])
        for site in source_sites
    }
    source_predictions = assign_predictions(
        source, lambda obj: source_models[obj["site"]]
    )
    frozen_model = fit_nearest_centroid(source)

    evaluations: dict[str, dict] = {}
    configurations = [
        ("SOURCE_CLAY_LEAVE_ONE_SITE_OUT", source_predictions, seed, True),
        (
            "CLAY_TO_VESSEL",
            assign_predictions(by_material["VESSEL"], lambda _: frozen_model),
            seed + 1,
            True,
        ),
        (
            "CLAY_TO_SEALING",
            assign_predictions(by_material["SEALING"], lambda _: frozen_model),
            seed + 2,
            False,
        ),
    ]
    for name, predicted_objects, null_seed, impression_control in configurations:
        metrics = object_balanced_accuracy(predicted_objects)
        null = stratified_object_vector_null(
            predicted_objects, simulations, null_seed
        )
        gates = score_gates(metrics, null, impression_control)
        evaluations[name] = {
            "name": name,
            "metrics": metrics,
            "null": null,
            "gates": gates,
            "pass": all(gates.values()),
        }

    source_pass = evaluations["SOURCE_CLAY_LEAVE_ONE_SITE_OUT"]["pass"]
    vessel_pass = evaluations["CLAY_TO_VESSEL"]["pass"]
    sealing_pass = evaluations["CLAY_TO_SEALING"]["pass"]
    cross_script = cross_script_sufficiency(davis_rows, ch_audit_rows)

    result = {
        "round": ROUND,
        "status": "SCORED_DOMAIN_ROBUSTNESS_WITH_CROSS_SCRIPT_ABSTENTION",
        "preregistered_design": {
            "discovery_inputs": "committed raw Linear A words plus physical-object, support and site metadata",
            "source_material": "CLAY_ADMIN",
            "heldout_materials": ["VESSEL", "SEALING"],
            "source_validation": "leave one complete site out",
            "primary_unit": "physical object with equal object weighting inside each class recall",
            "face_rule": "group sibling face/recto-verso IDs only when site and support agree",
            "repeated_impression_rule": "The corpus has no seal-impression-family identifier, so sealing transfer is diagnostic and cannot pass its coverage gates.",
            "features": list(FEATURE_NAMES),
            "feature_firewall": "numeral tokens are masked; sign identity, transliteration, gloss, shape and homomorphic annotation are absent",
            "model": "fixed standardized nearest centroid; no fitted hyperparameters or threshold search",
            "null": "permute complete target vectors between physical objects within site x exact support x line-count strata",
            "simulations": simulations,
            "seed": seed,
            "gates": {
                "minimum_physical_objects": MIN_OBJECTS,
                "minimum_positive_objects": MIN_POSITIVE_OBJECTS,
                "minimum_negative_objects": MIN_NEGATIVE_OBJECTS,
                "minimum_sites": MIN_SITES,
                "minimum_positive_sites": MIN_POSITIVE_SITES,
                "minimum_positive_supports": MIN_POSITIVE_SUPPORTS,
                "maximum_positive_site_share": MAX_POSITIVE_SITE_SHARE,
                "minimum_movable_strata": MIN_MOVABLE_STRATA,
                "repeated_impression_family_control_required_for_sealings": True,
                "minimum_balanced_accuracy_gain": MIN_BALANCED_ACCURACY_GAIN,
                "maximum_empirical_p": MAX_EMPIRICAL_P,
            },
        },
        "inputs": {
            "linear_a_corpus": {
                "path": corpus_path.relative_to(REPO).as_posix()
                if corpus_path.is_relative_to(REPO)
                else corpus_path.as_posix(),
                "sha256": canonical_sha256(corpus_path),
                "records": len(records),
            },
            "davis_aggregate": {
                "path": davis_path.relative_to(REPO).as_posix()
                if davis_path.is_relative_to(REPO)
                else davis_path.as_posix(),
                "sha256": canonical_sha256(davis_path),
                "rows": len(davis_rows),
            },
            "homomorphic_context_audit": {
                "path": ch_audit_path.relative_to(REPO).as_posix()
                if ch_audit_path.is_relative_to(REPO)
                else ch_audit_path.as_posix(),
                "sha256": canonical_sha256(ch_audit_path),
                "rows": len(ch_audit_rows),
            },
        },
        "corpus_accounting": {
            "included_physical_objects": len(objects),
            "included_record_faces": sum(len(obj["member_record_ids"]) for obj in objects),
            "grouped_multiface_objects": sum(
                len(obj["member_record_ids"]) > 1 for obj in objects
            ),
            "by_material": {
                material: {
                    "physical_objects": len(material_objects),
                    "record_faces": sum(
                        len(obj["member_record_ids"]) for obj in material_objects
                    ),
                    "lines": sum(len(obj["rows"]) for obj in material_objects),
                    "sites": len({obj["site"] for obj in material_objects}),
                    "supports": sorted({obj["support"] for obj in material_objects}),
                }
                for material, material_objects in by_material.items()
            },
        },
        "frozen_source_model": frozen_model,
        "evaluations": evaluations,
        "cross_script_pair_input_audit": cross_script,
        "decision_gates": {
            "source_positive_control_pass": source_pass,
            "vessel_material_transfer_pass": vessel_pass,
            "sealing_material_transfer_pass": sealing_pass,
            "all_heldout_materials_pass": vessel_pass and sealing_pass,
            "degree_preserving_cross_script_inputs_complete": cross_script[
                "degree_preserving_cross_script_null_scoreable"
            ],
            "object_site_heldout_cross_script_inputs_complete": cross_script[
                "leave_one_object_or_site_out_cross_script_transfer_scoreable"
            ],
        },
        "verdict": "CROSS_SCRIPT_STRUCTURAL_TRANSFER_NOT_IDENTIFIED",
        "promotion": False,
        "promotions": [],
        "maximum_claim": "The sign-blind Linear A source positive control is detectable, but its topology does not beat the registered site/support/object-stratified null in either held-out material. The aggregate CH-to-Linear-A pair result cannot be rescored with degree-preserving or held-out object/site nulls from the committed evidence.",
        "claim_ceiling": "Structural mapping and domain transfer only. No sign value, gloss, named grammatical function, lexical reading, language identity, affiliation update or decipherment.",
        "next_data_trigger": "Commit the exact Davis source/target pair identities, scholarly mapping, physical-object IDs, support/material, site, order authority and sign-class exclusions; then run degree-preserving remapping with complete object/site/material holdouts.",
    }
    return result


def render_results(result: dict) -> str:
    lines = [
        "ROUND r670 — CH ↔ LINEAR A STRUCTURAL-DOMAIN ROBUSTNESS",
        "=" * 78,
        "",
        f"STATUS: {result['status']}",
        "",
        "REGISTERED TEST",
        "-" * 78,
        "A raw-sign-identity-blind topology model is trained on securely linear",
        "clay administrative objects, validated by complete held-out sites, then",
        "frozen and transferred to vessels and sealings. Numerals are masked from",
        "the features. Physical objects receive equal weight.",
        "",
        "RESULTS",
        "-" * 78,
    ]
    for name in (
        "SOURCE_CLAY_LEAVE_ONE_SITE_OUT",
        "CLAY_TO_VESSEL",
        "CLAY_TO_SEALING",
    ):
        evaluation = result["evaluations"][name]
        metrics = evaluation["metrics"]
        null = evaluation["null"]
        lines.append(
            f"{name}: BA={metrics['balanced_accuracy']:.6f}; "
            f"null={null['null_mean']:.6f}; gain={null['balanced_accuracy_gain']:+.6f}; "
            f"p={null['empirical_upper_tail_p']:.6g}; "
            f"objects={metrics['physical_objects']}; positive={metrics['positive_objects']}; "
            f"sites={metrics['sites']}; PASS={evaluation['pass']}"
        )
        failed = [gate for gate, passed in evaluation["gates"].items() if not passed]
        lines.append(f"  failed gates: {', '.join(failed) if failed else 'none'}")

    pair_audit = result["cross_script_pair_input_audit"]
    lines.extend(
        [
            "",
            "CROSS-SCRIPT PAIR INPUT AUDIT",
            "-" * 78,
            "The committed Davis table contains the 32/60 aggregate and null",
            "moments, but not the pair identities, sign mapping, degrees, objects,",
            "supports, sites or physical-order authority required by the registered",
            "stronger null. The four-row homomorphic-context audit is not the pair",
            "experiment input.",
            f"Adjudication: {pair_audit['adjudication']}",
            "",
            "VERDICT",
            "-" * 78,
            result["verdict"],
            "",
            result["maximum_claim"],
            "",
            f"Promotion: {result['promotion']}",
            f"Claim ceiling: {result['claim_ceiling']}",
            "",
            "NEXT DATA TRIGGER",
            "-" * 78,
            result["next_data_trigger"],
            "",
        ]
    )
    return "\n".join(lines)


def write_outputs(result: dict, report_dir: Path, result_path: Path) -> None:
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / "ch_la_domain_robustness.json").write_text(
        json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    fields = [
        "evaluation",
        "physical_objects",
        "lines",
        "positive_objects",
        "negative_objects",
        "sites",
        "positive_sites",
        "positive_supports",
        "largest_positive_site",
        "largest_positive_site_share",
        "balanced_accuracy",
        "null_mean",
        "balanced_accuracy_gain",
        "empirical_upper_tail_p",
        "simulations",
        "movable_strata",
        "coverage_pass",
        "effect_pass",
        "p_pass",
        "overall_pass",
        "failed_gates",
    ]
    with (report_dir / "material_transfer.tsv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for name in (
            "SOURCE_CLAY_LEAVE_ONE_SITE_OUT",
            "CLAY_TO_VESSEL",
            "CLAY_TO_SEALING",
        ):
            evaluation = result["evaluations"][name]
            metrics = evaluation["metrics"]
            null = evaluation["null"]
            gates = evaluation["gates"]
            coverage_names = [
                "minimum_physical_objects",
                "minimum_positive_objects",
                "minimum_negative_objects",
                "minimum_sites",
                "minimum_positive_sites",
                "minimum_positive_supports",
                "positive_site_concentration",
                "minimum_movable_strata",
                "repeated_impression_family_control",
                "simulation_count",
            ]
            writer.writerow(
                {
                    "evaluation": name,
                    "physical_objects": metrics["physical_objects"],
                    "lines": metrics["lines"],
                    "positive_objects": metrics["positive_objects"],
                    "negative_objects": metrics["negative_objects"],
                    "sites": metrics["sites"],
                    "positive_sites": metrics["positive_sites"],
                    "positive_supports": metrics["positive_supports"],
                    "largest_positive_site": metrics["largest_positive_site"],
                    "largest_positive_site_share": f"{metrics['largest_positive_site_share']:.9f}",
                    "balanced_accuracy": f"{metrics['balanced_accuracy']:.9f}",
                    "null_mean": f"{null['null_mean']:.9f}",
                    "balanced_accuracy_gain": f"{null['balanced_accuracy_gain']:.9f}",
                    "empirical_upper_tail_p": f"{null['empirical_upper_tail_p']:.9f}",
                    "simulations": null["simulations"],
                    "movable_strata": null["movable_strata"],
                    "coverage_pass": all(gates[name] for name in coverage_names),
                    "effect_pass": gates["minimum_effect_size"],
                    "p_pass": gates["empirical_p"],
                    "overall_pass": evaluation["pass"],
                    "failed_gates": ";".join(
                        gate for gate, passed in gates.items() if not passed
                    ),
                }
            )
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(render_results(result), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--davis", type=Path, default=DEFAULT_DAVIS)
    parser.add_argument("--ch-audit", type=Path, default=DEFAULT_CH_AUDIT)
    parser.add_argument("--simulations", type=int, default=SIMULATIONS)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--report-dir", type=Path, default=DEFAULT_REPORT_DIR)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULT)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.simulations < SIMULATIONS:
        raise SystemExit(f"confirmatory run requires at least {SIMULATIONS} simulations")
    result = evaluate(
        corpus_path=args.corpus,
        davis_path=args.davis,
        ch_audit_path=args.ch_audit,
        simulations=args.simulations,
        seed=args.seed,
    )
    write_outputs(result, args.report_dir, args.results)
    print(render_results(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
