#!/usr/bin/env python3
"""Round 667: leakage-safe masked-context broad-role calibration.

PREREGISTRATION (frozen before inspecting the primary outcome)
================================================================

Question and target population
------------------------------
Can target-free context and layout distinguish three deliberately broad,
controlled roles in the frozen lineara.xyz baseline, and—only if that test
passes—assign the same *contextual slot* classes to the 93 occurrences in the
R655 clean core?  The classes are TOTAL_OPERATOR_CONTEXT,
COMMODITY_LOGOGRAM_SLOT, and SYLLABIC_LABEL_SLOT.  They are structural/function
classes, not readings, glosses, sign values, or language identifications.

Corpus snapshot, source, and crosswalk
--------------------------------------
Declared inputs are data/lineara.xyz/LinearAInscriptions.json (1,721-record
frozen baseline) and reports/r655/clean_core.json (93 target occurrences).
Their SHA-256 hashes are recorded in the output.  Calibration occurrences use
the baseline record key directly.  R655 targets crosswalk by exact record key
and Unicode/subscript-normalized token solely to locate the occurrence; target
text is then masked and is never supplied to the feature builder or model.

Unit of independence
--------------------
The physical object is the split and permutation unit.  Terminal face suffixes
a-d after a document number are collapsed (for example HT9a/HT9b -> HT9 and
HT123+124a/b -> HT123+124).  No physical object occurs in both train and test
within a fold.

Primary statistic and directional prediction
--------------------------------------------
The primary statistic is five-fold out-of-physical-object macro-F1 from a
fixed categorical context/backoff model.  The directional prediction is that
it exceeds the stronger of (i) the training-fold global-majority and
(ii) a training-fold hierarchical site/support/position-majority baseline by
at least 0.05.  Balanced accuracy must independently exceed the stronger
baseline by at least 0.05, and held-out recall must be at least 0.25 for every
declared role.

Null construction and simulation count
--------------------------------------
There are 5,000 deterministic conditional permutations.  Gold labels are
independently shuffled within each face-collapsed physical object; for every
replicate the categorical model is refit on permuted training labels and
predicts permuted held-out labels under the same frozen folds.  This preserves
every object's role composition, site, support, and clustering; single-role
objects are necessarily invariant.  The one-sided p-value is
(1 + null >= observed) / (5,001).  Informative-object and
informative-occurrence counts are reported.

Multiplicity and look-elsewhere correction
-------------------------------------------
There is one claim-bearing primary statistic and one predeclared model, so no
multiple-testing correction is required.  Site/support tables and a
no-site/support ablation are descriptive sensitivity checks and cannot rescue
a failed primary gate.  No role, feature, confidence threshold, or R655 target
is selected after looking at R655 outcomes.

Held-out partition
------------------
Five deterministic greedy group-stratified partitions (seed 6672026) are fixed
at the physical-object level.  Each occurrence is predicted exactly once by a
model that saw no face of its object.  Hyperparameters and abstention cutoffs
are fixed here rather than tuned on the held-out predictions.

Damage, uncertain signs, ligatures, numerals, and dividers
----------------------------------------------------------
Damaged/uncertain targets and star signs cannot enter ordinary-syllabic gold.
Ligatured targets enter gold only through the explicit secure commodity list.
Numerals and dividers are not calibration target classes; as *visible
neighbors* they are reduced to coarse NUMBER or DIVIDER shapes.  Star-number
identifiers are classified as STAR_OR_UNKNOWN before any digit test, so digits
inside sign identifiers are never treated as quantities.  The R655 target is
fully masked regardless of whether it is damaged, ligatured, or numeral-like.

Register and support gates
--------------------------
The model may use site group, support family, period bucket, target position,
and coarse shapes/counts of visible neighbors.  It may never use record ID,
scribe, target shape, target length, target token, or target transliteration.
R655 output requires: a globally validated model; max probability >= 0.60;
top-two margin >= 0.20; known site/support/position categories; and at least
eight calibration occurrences in the training cell
(site_group, support_family, position).  Otherwise the result is ABSTAIN.
Site/support sensitivity is reported both by subgroup and by a feature
ablation.

Seed and software version
-------------------------
The deterministic seed is 6672026.  The analysis uses the Python standard
library only, and the Python version is recorded.

Claim-promotion rule
--------------------
The model validates only if both predeclared 0.05 improvements pass, every
role's held-out recall is >= 0.25, and the conditional-permutation p-value is
<= 0.01.  Only then may an individually gated R655 occurrence receive one of
the three contextual-slot labels.  A
passing label promotes at most OPAQUE -> broad FUNCTION/STRUCTURAL ROLE.  It
never licenses READ, a lexical gloss, a sign value, a language assignment, or
semantic backfilling.  A failed global or individual gate yields ABSTAIN; null
and wholesale abstention are valid outcomes.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import platform
import random
import re
import statistics
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence


ROUND = "r667"
SEED = 6672026
N_PERMUTATIONS = 5000
N_FOLDS = 5

ROLE_ORDER = (
    "COMMODITY_LOGOGRAM_SLOT",
    "SYLLABIC_LABEL_SLOT",
    "TOTAL_OPERATOR_CONTEXT",
)

REPO = Path(__file__).resolve().parents[1]
BASELINE_RELATIVE = Path("data/lineara.xyz/LinearAInscriptions.json")
R655_RELATIVE = Path("reports/r655/clean_core.json")
REPORT_RELATIVE = Path("reports/r667/masked_role_classifier.json")
TSV_RELATIVE = Path("reports/r667/masked_role_predictions.tsv")
RESULTS_RELATIVE = Path("analysis/r667_masked_context_role_classifier_results.txt")
BASELINE_PATH = REPO / BASELINE_RELATIVE
R655_PATH = REPO / R655_RELATIVE
REPORT_PATH = REPO / REPORT_RELATIVE
TSV_PATH = REPO / TSV_RELATIVE
RESULTS_PATH = REPO / RESULTS_RELATIVE

MIN_PROBABILITY = 0.60
MIN_MARGIN = 0.20
MIN_CALIBRATION_CELL = 8
MIN_MODEL_CONTEXT_CELL = 8
MIN_BASELINE_GAIN = 0.05
MIN_PER_CLASS_RECALL = 0.25
MAX_PERMUTATION_P = 0.01

# Ordered most-specific to least-specific.  The first training context with at
# least MIN_MODEL_CONTEXT_CELL occurrences supplies Laplace-smoothed class
# probabilities; otherwise the model uses its training-fold class prior.
MODEL_KEY_LEVELS = (
    (
        "site_group",
        "support_family",
        "position",
        "previous_shape",
        "next_shape",
        "visible_number_count",
    ),
    (
        "support_family",
        "position",
        "previous_shape",
        "next_shape",
        "visible_number_count",
    ),
    ("position", "previous_shape", "next_shape", "visible_number_count"),
)

STRATIFIED_BASELINE_LEVELS = (
    ("site_group", "support_family", "position"),
    ("support_family", "position"),
    ("position",),
    tuple(),
)

# Only these target identities may define the controlled total/operator gold.
# They are used to assign y and are never passed to masked_features().
SECURE_TOTAL_OPERATORS = frozenset({"KI-RO", "KU-RO", "PO-TO-KU-RO"})

# Only exact, non-questioned frozen-baseline glosses in this conservative list
# define named commodity/logogram gold.  Speculative strings such as "hide?",
# "liquid?", "textile?", and "fodder?" are intentionally excluded.
SECURE_COMMODITY_GLOSSES = frozenset(
    {
        "bovine",
        "bull",
        "cloth",
        "cyperus",
        "ewe",
        "figs",
        "flax",
        "flour",
        "goat",
        "grain",
        "he-goat",
        "helmet",
        "olive oil",
        "olives",
        "pig",
        "ram",
        "she-goat",
        "spice",
        "wine",
    }
)

# Conservative ordinary syllabogram inventory for target-label eligibility.
# A label must contain >=2 hyphen-separated members and be unchanged in the
# frozen translatedWords column.  Single-sign forms are excluded because of
# homographic logogram risk.
ORDINARY_SYLLABOGRAMS = frozenset(
    """
    A E I O U DA DE DI DO DU JA JE JI JO JU KA KE KI KO KU MA ME MI MO MU
    NA NE NI NO NU PA PE PI PO PU PU2 QA QE QI QO RA RA2 RA3 RE RI RO RU
    SA SE SI SO SU TA TA2 TE TI TO TU WA WE WI WO ZA ZE ZO ZU
    """.split()
)

SUBSCRIPT_TRANSLATION = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


@dataclass(frozen=True)
class Occurrence:
    record: str
    physical_object: str
    global_index: int
    line_index: int
    line_position: int
    line_tokens: tuple[str, ...]
    line_count: int


@dataclass
class CalibrationRow:
    record: str
    physical_object: str
    role: str
    features: dict[str, Any]
    occurrence: Occurrence


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_token(token: str) -> str:
    """Normalization used only for deterministic occurrence crosswalks."""

    return token.translate(SUBSCRIPT_TRANSLATION).strip()


def physical_object_id(record: str) -> str:
    """Collapse a terminal face letter following the final document number."""

    return re.sub(r"(?<=\d)[a-d]$", "", record)


def site_group(site: str) -> str:
    return {
        "Haghia Triada": "HT",
        "Khania": "KH",
        "Phaistos": "PH",
        "Zakros": "ZA",
    }.get(site.strip(), "REST")


def support_family(support: str) -> str:
    value = support.strip().lower()
    if value in {"nodule", "roundel", "sealing", "label"}:
        return "SEALING_OR_LABEL"
    if value == "tablet" or "lames" in value or "sided bar" in value:
        return "ADMIN_TABLET_OR_BAR"
    if "vessel" in value or value == "triton":
        return "VESSEL"
    if value == "architecture":
        return "ARCHITECTURE"
    return "PORTABLE_OTHER"


def period_bucket(context: str) -> str:
    value = context.strip().upper()
    if not value:
        return "UNSTAMPED"
    if "LMIB" in value:
        return "LMIB"
    if value.startswith("LM"):
        return "OTHER_LM"
    if value.startswith("MM"):
        return "MM"
    return "OTHER_OR_MIXED"


def _ordinary_components(token: str) -> list[str] | None:
    normalized = normalize_token(token)
    if any(marker in normalized for marker in ("*", "+", "[", "]", "?")):
        return None
    parts = normalized.split("-")
    if not parts or not all(part in ORDINARY_SYLLABOGRAMS for part in parts):
        return None
    return parts


def controlled_role(transliteration: str, frozen_translation: str) -> str | None:
    """Assign calibration y from the three preregistered controlled sources."""

    if transliteration in SECURE_TOTAL_OPERATORS:
        return "TOTAL_OPERATOR_CONTEXT"

    gloss = frozen_translation.strip().strip('"')
    if "?" not in frozen_translation and gloss in SECURE_COMMODITY_GLOSSES:
        return "COMMODITY_LOGOGRAM_SLOT"

    parts = _ordinary_components(transliteration)
    if (
        parts is not None
        and len(parts) >= 2
        and transliteration == frozen_translation
    ):
        return "SYLLABIC_LABEL_SLOT"
    return None


def visible_shape(token: str) -> str:
    """Coarse shape for a *visible neighbor*, never for the masked target."""

    value = token.strip()
    if not value:
        return "EMPTY"
    if value == "\n":
        return "BOUNDARY"
    if value in {"𐄁", "·", "—", "-", "≈"}:
        return "DIVIDER_OR_MARK"
    # Star-number identifiers must be caught before the numeric test.
    if "*" in value:
        return "STAR_OR_UNKNOWN"
    if any(mark in value for mark in ("[", "]", "?")):
        return "DAMAGED_OR_UNCERTAIN"
    if "+" in value:
        return "LIGATURE_OR_LOGOGRAM"
    if (
        re.fullmatch(r"\d+(?:/\d+)?", value)
        or any(ch in value for ch in "⁄¼½¾⅓⅔⅛⅜⅝⅞")
        or re.search(r"[\U00010100-\U0001013f\U00010740-\U0001075f]", value)
        or value.lower() in {"double mina", "mina", "talent"}
    ):
        return "NUMBER"
    parts = _ordinary_components(value)
    if parts is not None:
        return "SYLLABIC_SINGLE" if len(parts) == 1 else "SYLLABIC_MULTI"
    if re.fullmatch(r"[A-Z]+", value):
        return "NAMED_SIGN_OR_LOGOGRAM"
    return "OTHER"


def record_occurrences(record: str, doc: dict[str, Any]) -> list[Occurrence]:
    tokens = list(doc.get("transliteratedWords", []))
    lines: list[list[tuple[int, str]]] = []
    current: list[tuple[int, str]] = []
    for global_index, token in enumerate(tokens):
        if token == "\n":
            if current:
                lines.append(current)
                current = []
            continue
        current.append((global_index, token))
    if current:
        lines.append(current)

    out: list[Occurrence] = []
    for line_index, line in enumerate(lines):
        line_tokens = tuple(token for _, token in line)
        for line_position, (global_index, _) in enumerate(line):
            out.append(
                Occurrence(
                    record=record,
                    physical_object=physical_object_id(record),
                    global_index=global_index,
                    line_index=line_index,
                    line_position=line_position,
                    line_tokens=line_tokens,
                    line_count=len(lines),
                )
            )
    return out


def _bucket_count(value: int) -> str:
    if value == 0:
        return "0"
    if value == 1:
        return "1"
    if value == 2:
        return "2"
    if value <= 4:
        return "3-4"
    if value <= 8:
        return "5-8"
    return "9+"


def _distance_bucket(distance: int | None) -> str:
    if distance is None:
        return "NONE"
    if distance == 1:
        return "1"
    if distance == 2:
        return "2"
    return "3+"


def _position_name(position: int, line_length: int) -> str:
    if line_length == 1:
        return "ONLY"
    if position == 0:
        return "INITIAL"
    if position == line_length - 1:
        return "FINAL"
    return "MEDIAL"


def masked_features(doc: dict[str, Any], occurrence: Occurrence) -> dict[str, Any]:
    """Build features after logically replacing occurrence with [MASK].

    Crucially, this function never reads line_tokens[line_position].  Tests
    mutate that target and require byte-for-byte identical features.
    """

    tokens = occurrence.line_tokens
    target_position = occurrence.line_position
    left = tokens[:target_position]
    right = tokens[target_position + 1 :]
    visible = left + right
    visible_shapes = tuple(visible_shape(token) for token in visible)

    def neighbor_shape(offset: int) -> str:
        index = target_position + offset
        if index < 0 or index >= len(tokens):
            return "BOUNDARY"
        # offset is never zero in callers; target is never inspected.
        assert offset != 0
        return visible_shape(tokens[index])

    left_number_distance = next(
        (
            target_position - index
            for index in range(target_position - 1, -1, -1)
            if visible_shape(tokens[index]) == "NUMBER"
        ),
        None,
    )
    right_number_distance = next(
        (
            index - target_position
            for index in range(target_position + 1, len(tokens))
            if visible_shape(tokens[index]) == "NUMBER"
        ),
        None,
    )

    features: dict[str, Any] = {
        "site_group": site_group(str(doc.get("site", ""))),
        "support_family": support_family(str(doc.get("support", ""))),
        "period_bucket": period_bucket(str(doc.get("context", ""))),
        "position": _position_name(target_position, len(tokens)),
        "previous_shape": neighbor_shape(-1),
        "next_shape": neighbor_shape(+1),
        "previous2_shape": neighbor_shape(-2),
        "next2_shape": neighbor_shape(+2),
        "visible_token_count": _bucket_count(len(visible)),
        "left_visible_count": _bucket_count(len(left)),
        "right_visible_count": _bucket_count(len(right)),
        "visible_number_count": _bucket_count(visible_shapes.count("NUMBER")),
        "visible_divider_count": _bucket_count(
            visible_shapes.count("DIVIDER_OR_MARK")
        ),
        "visible_star_count": _bucket_count(
            visible_shapes.count("STAR_OR_UNKNOWN")
        ),
        "left_number_distance": _distance_bucket(left_number_distance),
        "right_number_distance": _distance_bucket(right_number_distance),
        "line_index": _bucket_count(occurrence.line_index),
        "document_line_count": _bucket_count(occurrence.line_count),
    }
    return features


def build_calibration(
    corpus: dict[str, dict[str, Any]],
) -> list[CalibrationRow]:
    rows: list[CalibrationRow] = []
    for record, doc in corpus.items():
        transliterations = doc.get("transliteratedWords", [])
        translations = doc.get("translatedWords", [])
        if len(transliterations) != len(translations):
            raise AssertionError(f"unaligned frozen arrays: {record}")
        by_global_index = {
            occurrence.global_index: occurrence
            for occurrence in record_occurrences(record, doc)
        }
        for global_index, (transliteration, translation) in enumerate(
            zip(transliterations, translations)
        ):
            role = controlled_role(transliteration, translation)
            if role is None:
                continue
            occurrence = by_global_index[global_index]
            rows.append(
                CalibrationRow(
                    record=record,
                    physical_object=occurrence.physical_object,
                    role=role,
                    features=masked_features(doc, occurrence),
                    occurrence=occurrence,
                )
            )
    return rows


def locate_r655_targets(
    corpus: dict[str, dict[str, Any]], r655: dict[str, Any]
) -> list[dict[str, Any]]:
    targets = r655.get("tokens", [])
    if r655.get("clean_core_count") != 93 or len(targets) != 93:
        raise AssertionError("inherited R655 clean-core total is not 93")

    located: list[dict[str, Any]] = []
    for r655_index, target in enumerate(targets):
        record = target["record"]
        if record not in corpus:
            raise AssertionError(f"R655 record not in frozen baseline: {record}")
        doc = corpus[record]
        target_norm = normalize_token(str(target["token"]))
        matches = [
            occurrence
            for occurrence in record_occurrences(record, doc)
            if normalize_token(
                occurrence.line_tokens[occurrence.line_position]
            )
            == target_norm
        ]
        if len(matches) != 1:
            raise AssertionError(
                f"R655 crosswalk expected one occurrence: {record} "
                f"{target['token']!r}; found {len(matches)}"
            )
        occurrence = matches[0]
        features = masked_features(doc, occurrence)
        masked_line = list(occurrence.line_tokens)
        masked_line[occurrence.line_position] = "[MASK]"
        located.append(
            {
                "r655_index": r655_index,
                "record": record,
                "physical_object": occurrence.physical_object,
                "target_token_id_only": target["token"],
                "site": target["site"],
                "support": target["support"],
                "position_r655": target["position"],
                "masked_context": " · ".join(masked_line),
                "features": features,
                "occurrence": occurrence,
            }
        )
    return located


def metric_bundle(
    y_true: Sequence[str], y_pred: Sequence[str], labels: Sequence[str] = ROLE_ORDER
) -> dict[str, Any]:
    label_to_index = {label: index for index, label in enumerate(labels)}
    cm = [[0 for _ in labels] for _ in labels]
    for true_label, predicted_label in zip(y_true, y_pred):
        if true_label not in label_to_index or predicted_label not in label_to_index:
            raise AssertionError("metric label outside declared label order")
        cm[label_to_index[true_label]][label_to_index[predicted_label]] += 1
    total = sum(sum(row) for row in cm)
    per_class: dict[str, dict[str, Any]] = {}
    f1_values: list[float] = []
    recall_values: list[float] = []
    for index, label in enumerate(labels):
        tp = cm[index][index]
        support = sum(cm[index])
        predicted = sum(row[index] for row in cm)
        precision = tp / predicted if predicted else 0.0
        recall = tp / support if support else 0.0
        f1 = (
            2.0 * precision * recall / (precision + recall)
            if precision + recall
            else 0.0
        )
        per_class[label] = {
            "support": support,
            "predicted": predicted,
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }
        f1_values.append(f1)
        recall_values.append(recall)
    return {
        "n": total,
        "accuracy": sum(cm[i][i] for i in range(len(labels))) / total if total else 0.0,
        "macro_f1": statistics.fmean(f1_values),
        "balanced_accuracy": statistics.fmean(recall_values),
        "per_class": per_class,
        "confusion_matrix": cm,
        "label_order": list(labels),
    }


def _choose_majority(counter: Counter[str]) -> str:
    return sorted(counter.items(), key=lambda item: (-item[1], item[0]))[0][0]


def _feature_key(feature: dict[str, Any], fields: Sequence[str]) -> tuple[str, ...]:
    return tuple(str(feature[field]) for field in fields)


def _model_levels(drop_site_support: bool = False) -> tuple[tuple[str, ...], ...]:
    if not drop_site_support:
        return MODEL_KEY_LEVELS
    levels: list[tuple[str, ...]] = []
    for level in MODEL_KEY_LEVELS:
        filtered = tuple(
            field for field in level if field not in {"site_group", "support_family"}
        )
        if filtered not in levels:
            levels.append(filtered)
    return tuple(levels)


def deterministic_group_folds(rows: Sequence[CalibrationRow]) -> list[int]:
    """Greedily balance class totals while keeping every object intact."""

    group_indices: dict[str, list[int]] = defaultdict(list)
    for index, row in enumerate(rows):
        group_indices[row.physical_object].append(index)
    total_classes = Counter(row.role for row in rows)
    target_classes = {
        label: total_classes[label] / N_FOLDS for label in ROLE_ORDER
    }
    target_size = len(rows) / N_FOLDS
    target_groups = len(group_indices) / N_FOLDS

    def seeded_tie(group: str) -> int:
        material = f"{SEED}:{group}".encode("utf-8")
        return int(hashlib.sha256(material).hexdigest()[:16], 16)

    ordered_groups = sorted(
        group_indices,
        key=lambda group: (
            -len(group_indices[group]),
            -max(Counter(rows[index].role for index in group_indices[group]).values()),
            seeded_tie(group),
        ),
    )
    fold_class_counts = [Counter() for _ in range(N_FOLDS)]
    fold_sizes = [0 for _ in range(N_FOLDS)]
    fold_group_counts = [0 for _ in range(N_FOLDS)]
    group_to_fold: dict[str, int] = {}

    def objective(
        candidate_fold: int, group_counts: Counter[str], group_size: int
    ) -> float:
        score = 0.0
        for fold in range(N_FOLDS):
            added = group_counts if fold == candidate_fold else Counter()
            for label in ROLE_ORDER:
                projected = fold_class_counts[fold][label] + added[label]
                scale = target_classes[label] + 1.0
                score += ((projected - target_classes[label]) / scale) ** 2
            projected_size = fold_sizes[fold] + (group_size if fold == candidate_fold else 0)
            score += 0.20 * ((projected_size - target_size) / (target_size + 1.0)) ** 2
            projected_groups = fold_group_counts[fold] + (
                1 if fold == candidate_fold else 0
            )
            score += 0.05 * (
                (projected_groups - target_groups) / (target_groups + 1.0)
            ) ** 2
        return score

    for order_index, group in enumerate(ordered_groups):
        indices = group_indices[group]
        counts = Counter(rows[index].role for index in indices)
        if order_index < N_FOLDS:
            selected_fold = order_index
        else:
            selected_fold = min(
                range(N_FOLDS),
                key=lambda fold: (
                    objective(fold, counts, len(indices)),
                    fold_sizes[fold],
                    fold,
                ),
            )
        group_to_fold[group] = selected_fold
        fold_class_counts[selected_fold].update(counts)
        fold_sizes[selected_fold] += len(indices)
        fold_group_counts[selected_fold] += 1

    fold_ids = [group_to_fold[row.physical_object] for row in rows]
    for group, indices in group_indices.items():
        if len({fold_ids[index] for index in indices}) != 1:
            raise AssertionError(f"object split across folds: {group}")
    return fold_ids


def _fit_context_tables_from_keys(
    train_indices: Sequence[int],
    labels: Sequence[str],
    keys_by_level: Sequence[Sequence[tuple[str, ...]]],
) -> tuple[list[dict[tuple[str, ...], Counter[str]]], Counter[str]]:
    tables: list[dict[tuple[str, ...], Counter[str]]] = [
        defaultdict(Counter) for _ in keys_by_level
    ]
    prior: Counter[str] = Counter()
    for index in train_indices:
        label = labels[index]
        prior[label] += 1
        for level_index, keys in enumerate(keys_by_level):
            tables[level_index][keys[index]][label] += 1
    return tables, prior


def _predict_context_key(
    index: int,
    tables: Sequence[dict[tuple[str, ...], Counter[str]]],
    prior: Counter[str],
    keys_by_level: Sequence[Sequence[tuple[str, ...]]],
) -> tuple[str, list[float], int]:
    selected = prior
    selected_n = sum(prior.values())
    for table, keys in zip(tables, keys_by_level):
        candidate = table.get(keys[index], Counter())
        candidate_n = sum(candidate.values())
        if candidate_n >= MIN_MODEL_CONTEXT_CELL:
            selected = candidate
            selected_n = candidate_n
            break
    denominator = selected_n + len(ROLE_ORDER)
    probabilities = [
        (selected[label] + 1) / denominator for label in ROLE_ORDER
    ]
    predicted = sorted(
        zip(ROLE_ORDER, probabilities), key=lambda item: (-item[1], item[0])
    )[0][0]
    return predicted, probabilities, selected_n


def _crossfit_model(
    features: Sequence[dict[str, Any]],
    labels: Sequence[str],
    fold_ids: Sequence[int],
    *,
    drop_site_support: bool = False,
) -> tuple[list[str], list[list[float]], list[int]]:
    levels = _model_levels(drop_site_support)
    keys_by_level = [
        [_feature_key(feature, level) for feature in features] for level in levels
    ]
    predictions = ["" for _ in labels]
    probabilities = [[0.0 for _ in ROLE_ORDER] for _ in labels]
    selected_cell_n = [0 for _ in labels]
    for fold in range(N_FOLDS):
        train_indices = [i for i, value in enumerate(fold_ids) if value != fold]
        test_indices = [i for i, value in enumerate(fold_ids) if value == fold]
        tables, prior = _fit_context_tables_from_keys(
            train_indices, labels, keys_by_level
        )
        for index in test_indices:
            prediction, probability_row, context_n = _predict_context_key(
                index, tables, prior, keys_by_level
            )
            predictions[index] = prediction
            probabilities[index] = probability_row
            selected_cell_n[index] = context_n
    return predictions, probabilities, selected_cell_n


def _hierarchical_stratified_majority(
    train_features: Sequence[dict[str, Any]],
    train_y: Sequence[str],
    test_features: Sequence[dict[str, Any]],
) -> list[str]:
    levels = STRATIFIED_BASELINE_LEVELS
    tables: list[dict[tuple[str, ...], Counter[str]]] = []
    for level in levels:
        table: dict[tuple[str, ...], Counter[str]] = defaultdict(Counter)
        for feature, label in zip(train_features, train_y):
            key = tuple(str(feature[field]) for field in level)
            table[key][label] += 1
        tables.append(table)

    output: list[str] = []
    for feature in test_features:
        for level, table in zip(levels, tables):
            key = tuple(str(feature[field]) for field in level)
            if key in table:
                output.append(_choose_majority(table[key]))
                break
    return output


def cross_validated_predictions(
    rows: Sequence[CalibrationRow], *, drop_site_support: bool = False,
    labels_override: Sequence[str] | None = None,
    fixed_fold_ids: Sequence[int] | None = None,
) -> dict[str, Any]:
    y = list(labels_override) if labels_override is not None else [row.role for row in rows]
    groups = [row.physical_object for row in rows]
    all_features = [row.features for row in rows]
    fold_ids = (
        list(fixed_fold_ids)
        if fixed_fold_ids is not None
        else deterministic_group_folds(rows)
    )
    model_predictions, model_probabilities, model_context_n = _crossfit_model(
        all_features, y, fold_ids, drop_site_support=drop_site_support
    )
    majority_predictions = ["" for _ in rows]
    stratified_predictions = ["" for _ in rows]
    fold_summaries: list[dict[str, Any]] = []
    ood_flags = [False for _ in rows]
    cell_counts = [0 for _ in rows]

    for fold in range(N_FOLDS):
        train_index = [i for i, value in enumerate(fold_ids) if value != fold]
        test_index = [i for i, value in enumerate(fold_ids) if value == fold]
        train_groups = {groups[index] for index in train_index}
        test_groups = {groups[index] for index in test_index}
        if train_groups & test_groups:
            raise AssertionError("physical-object leakage across a fold")
        train_features = [all_features[index] for index in train_index]
        test_features = [all_features[index] for index in test_index]
        train_y = [y[index] for index in train_index]

        global_majority = _choose_majority(Counter(train_y))
        for index in test_index:
            majority_predictions[index] = global_majority
        if drop_site_support:
            for index in test_index:
                stratified_predictions[index] = global_majority
        else:
            stratified_fold = _hierarchical_stratified_majority(
                train_features, train_y, test_features
            )
            for index, prediction in zip(test_index, stratified_fold):
                stratified_predictions[index] = prediction

        known_critical = {
            f"{name}={feature[name]}"
            for feature in train_features
            for name in ("site_group", "support_family", "position")
        }
        train_cells = Counter(
            (
                feature["site_group"],
                feature["support_family"],
                feature["position"],
            )
            for feature in train_features
        )

        for local_index, feature in zip(test_index, test_features):
            if drop_site_support:
                continue
            critical_values = {
                f"{name}={feature[name]}"
                for name in ("site_group", "support_family", "position")
            }
            ood_flags[local_index] = not critical_values.issubset(known_critical)
            cell = (
                feature["site_group"],
                feature["support_family"],
                feature["position"],
            )
            cell_counts[local_index] = train_cells.get(cell, 0)

        fold_summaries.append(
            {
                "fold": fold,
                "train_n": len(train_index),
                "test_n": len(test_index),
                "train_physical_objects": len(train_groups),
                "test_physical_objects": len(test_groups),
                "test_class_counts": dict(
                    sorted(Counter(y[index] for index in test_index).items())
                ),
            }
        )

    if any(not prediction for prediction in model_predictions):
        raise AssertionError("not every calibration occurrence was held out once")

    return {
        "y": y,
        "groups": groups,
        "features": all_features,
        "predictions": model_predictions,
        "probabilities": model_probabilities,
        "majority_predictions": majority_predictions,
        "stratified_predictions": stratified_predictions,
        "fold_ids": fold_ids,
        "folds": fold_summaries,
        "ood_flags": ood_flags,
        "cell_counts": cell_counts,
        "model_context_n": model_context_n,
    }


def _macro_f1_fast(y_true: Sequence[str], y_pred: Sequence[str]) -> float:
    return metric_bundle(y_true, y_pred)["macro_f1"]


def _macro_f1_codes(
    true_codes: Sequence[int], predicted_codes: Sequence[int]
) -> float:
    n_classes = len(ROLE_ORDER)
    matrix = [[0 for _ in range(n_classes)] for _ in range(n_classes)]
    for true_code, predicted_code in zip(true_codes, predicted_codes):
        matrix[true_code][predicted_code] += 1
    f1_values: list[float] = []
    for class_code in range(n_classes):
        true_positive = matrix[class_code][class_code]
        support = sum(matrix[class_code])
        predicted = sum(row[class_code] for row in matrix)
        precision = true_positive / predicted if predicted else 0.0
        recall = true_positive / support if support else 0.0
        f1_values.append(
            2.0 * precision * recall / (precision + recall)
            if precision + recall
            else 0.0
        )
    return statistics.fmean(f1_values)


def _encoded_context_keys(
    features: Sequence[dict[str, Any]],
) -> tuple[list[list[int]], list[int]]:
    """Encode frozen context keys once for the 5,000 refits."""

    encoded_levels: list[list[int]] = []
    key_counts: list[int] = []
    for level in _model_levels(False):
        lookup: dict[tuple[str, ...], int] = {}
        encoded: list[int] = []
        for feature in features:
            key = _feature_key(feature, level)
            if key not in lookup:
                lookup[key] = len(lookup)
            encoded.append(lookup[key])
        encoded_levels.append(encoded)
        key_counts.append(len(lookup))
    return encoded_levels, key_counts


def _crossfit_model_codes_fast(
    label_codes: Sequence[int],
    fold_ids: Sequence[int],
    encoded_keys: Sequence[Sequence[int]],
    key_counts: Sequence[int],
) -> list[int]:
    """Same frozen backoff model using compact stdlib arrays for null refits."""

    n_classes = len(ROLE_ORDER)
    total_prior = [0] * n_classes
    fold_prior = [0] * (N_FOLDS * n_classes)
    total_tables = [
        [0] * (count * n_classes) for count in key_counts
    ]
    fold_tables = [
        [0] * (N_FOLDS * count * n_classes) for count in key_counts
    ]

    for row_index, (label_code, fold) in enumerate(zip(label_codes, fold_ids)):
        total_prior[label_code] += 1
        fold_prior[fold * n_classes + label_code] += 1
        for level_index, encoded_level in enumerate(encoded_keys):
            key_code = encoded_level[row_index]
            total_offset = key_code * n_classes + label_code
            fold_offset = (
                (fold * key_counts[level_index] + key_code) * n_classes
                + label_code
            )
            total_tables[level_index][total_offset] += 1
            fold_tables[level_index][fold_offset] += 1

    predictions: list[int] = []
    for row_index, fold in enumerate(fold_ids):
        counts = [
            total_prior[class_code]
            - fold_prior[fold * n_classes + class_code]
            for class_code in range(n_classes)
        ]
        for level_index, encoded_level in enumerate(encoded_keys):
            key_code = encoded_level[row_index]
            total_base = key_code * n_classes
            fold_base = (
                (fold * key_counts[level_index] + key_code) * n_classes
            )
            candidate = [
                total_tables[level_index][total_base + class_code]
                - fold_tables[level_index][fold_base + class_code]
                for class_code in range(n_classes)
            ]
            if sum(candidate) >= MIN_MODEL_CONTEXT_CELL:
                counts = candidate
                break
        # ROLE_ORDER supplies the deterministic tie break.
        predictions.append(
            min(range(n_classes), key=lambda code: (-counts[code], code))
        )
    return predictions


def _quantile(values: Sequence[float], probability: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def conditional_permutation_test(
    rows: Sequence[CalibrationRow],
    y: Sequence[str],
    predictions: Sequence[str],
    groups: Sequence[str],
    fold_ids: Sequence[int],
) -> dict[str, Any]:
    label_to_code = {label: index for index, label in enumerate(ROLE_ORDER)}
    true_codes = [label_to_code[label] for label in y]
    observed_prediction_codes = [label_to_code[label] for label in predictions]
    observed = _macro_f1_codes(true_codes, observed_prediction_codes)
    group_indices: dict[str, list[int]] = defaultdict(list)
    for index, group in enumerate(groups):
        group_indices[str(group)].append(index)
    informative = [
        indices
        for indices in group_indices.values()
        if len({y[index] for index in indices}) > 1
    ]
    informative_occurrences = sum(len(indices) for indices in informative)

    features = [row.features for row in rows]
    encoded_keys, key_counts = _encoded_context_keys(features)
    fast_observed_predictions = _crossfit_model_codes_fast(
        true_codes, fold_ids, encoded_keys, key_counts
    )
    if fast_observed_predictions != observed_prediction_codes:
        raise AssertionError("optimized null model differs from audited model")
    rng = random.Random(SEED)
    null_statistics: list[float] = []
    for _ in range(N_PERMUTATIONS):
        permuted = list(true_codes)
        for indices in informative:
            shuffled = [permuted[index] for index in indices]
            rng.shuffle(shuffled)
            for index, label_code in zip(indices, shuffled):
                permuted[index] = label_code
        null_predictions = _crossfit_model_codes_fast(
            permuted, fold_ids, encoded_keys, key_counts
        )
        null_statistics.append(_macro_f1_codes(permuted, null_predictions))
    exceedances = sum(value >= observed - 1e-15 for value in null_statistics)
    return {
        "simulations": N_PERMUTATIONS,
        "scheme": (
            "shuffle gold labels within each face-collapsed physical object; "
            "refit on permuted training labels and re-predict permuted heldout "
            "labels under frozen folds for every replicate"
        ),
        "informative_physical_objects": len(informative),
        "informative_occurrences": informative_occurrences,
        "observed_macro_f1": observed,
        "null_mean_macro_f1": statistics.fmean(null_statistics),
        "null_sd_macro_f1": statistics.stdev(null_statistics),
        "null_q95_macro_f1": _quantile(null_statistics, 0.95),
        "null_max_macro_f1": max(null_statistics),
        "exceedances": exceedances,
        "p_one_sided": (exceedances + 1) / (N_PERMUTATIONS + 1),
    }


def abstention_summary(cv: dict[str, Any]) -> dict[str, Any]:
    probabilities = cv["probabilities"]
    max_probability = [max(row) for row in probabilities]
    margin = [
        sorted(row, reverse=True)[0] - sorted(row, reverse=True)[1]
        for row in probabilities
    ]
    accepted = [
        probability >= MIN_PROBABILITY
        and row_margin >= MIN_MARGIN
        and not ood
        and cell_n >= MIN_CALIBRATION_CELL
        for probability, row_margin, ood, cell_n in zip(
            max_probability,
            margin,
            cv["ood_flags"],
            cv["cell_counts"],
        )
    ]
    accepted_indices = [index for index, value in enumerate(accepted) if value]
    if accepted_indices:
        accepted_metrics = metric_bundle(
            [cv["y"][index] for index in accepted_indices],
            [cv["predictions"][index] for index in accepted_indices],
        )
    else:
        accepted_metrics = None
    return {
        "thresholds": {
            "min_max_probability": MIN_PROBABILITY,
            "min_top_two_margin": MIN_MARGIN,
            "min_calibration_cell": MIN_CALIBRATION_CELL,
        },
        "accepted_n": len(accepted_indices),
        "coverage": len(accepted_indices) / len(accepted),
        "accepted_metrics": accepted_metrics,
        "rejection_counts_nonexclusive": {
            "low_probability": sum(
                value < MIN_PROBABILITY for value in max_probability
            ),
            "low_margin": sum(value < MIN_MARGIN for value in margin),
            "critical_category_ood": sum(cv["ood_flags"]),
            "sparse_calibration_cell": sum(
                value < MIN_CALIBRATION_CELL for value in cv["cell_counts"]
            ),
        },
    }


def subgroup_metrics(
    rows: Sequence[CalibrationRow], y: Sequence[str], predictions: Sequence[str]
) -> dict[str, Any]:
    output: dict[str, Any] = {}
    for field in ("site_group", "support_family"):
        by_value: dict[str, list[int]] = defaultdict(list)
        for index, row in enumerate(rows):
            by_value[str(row.features[field])].append(index)
        field_output: dict[str, Any] = {}
        for value, indices in sorted(by_value.items()):
            subset_y = [y[index] for index in indices]
            subset_predictions = [predictions[index] for index in indices]
            metrics = metric_bundle(subset_y, subset_predictions)
            metrics["class_counts"] = dict(sorted(Counter(subset_y).items()))
            field_output[value] = metrics
        output[field] = field_output
    return output


def train_final_and_apply(
    rows: Sequence[CalibrationRow],
    targets: Sequence[dict[str, Any]],
    validated: bool,
) -> list[dict[str, Any]]:
    train_features = [row.features for row in rows]
    train_y = [row.role for row in rows]
    test_features = [target["features"] for target in targets]
    all_features = train_features + test_features
    levels = _model_levels(False)
    keys_by_level = [
        [_feature_key(feature, level) for feature in all_features]
        for level in levels
    ]
    train_indices = list(range(len(train_features)))
    tables, prior = _fit_context_tables_from_keys(
        train_indices, train_y, keys_by_level
    )
    predicted: list[str] = []
    probabilities: list[list[float]] = []
    for index in range(len(train_features), len(all_features)):
        prediction, probability_row, _ = _predict_context_key(
            index, tables, prior, keys_by_level
        )
        predicted.append(prediction)
        probabilities.append(probability_row)
    known_critical = {
        f"{name}={feature[name]}"
        for feature in train_features
        for name in ("site_group", "support_family", "position")
    }
    cell_counts = Counter(
        (
            feature["site_group"],
            feature["support_family"],
            feature["position"],
        )
        for feature in train_features
    )

    output: list[dict[str, Any]] = []
    for target, raw_prediction, probability_row in zip(
        targets, predicted, probabilities
    ):
        ordered = sorted(
            zip(ROLE_ORDER, probability_row), key=lambda item: (-item[1], item[0])
        )
        top_probability = float(ordered[0][1])
        margin = float(ordered[0][1] - ordered[1][1])
        features = target["features"]
        critical_values = {
            f"{name}={features[name]}"
            for name in ("site_group", "support_family", "position")
        }
        ood = not critical_values.issubset(known_critical)
        cell = (
            features["site_group"],
            features["support_family"],
            features["position"],
        )
        cell_n = cell_counts.get(cell, 0)

        reasons: list[str] = []
        if not validated:
            reasons.append("GLOBAL_MODEL_NOT_VALIDATED")
        if top_probability < MIN_PROBABILITY:
            reasons.append("LOW_PROBABILITY")
        if margin < MIN_MARGIN:
            reasons.append("LOW_MARGIN")
        if ood:
            reasons.append("CRITICAL_CATEGORY_OOD")
        if cell_n < MIN_CALIBRATION_CELL:
            reasons.append("SPARSE_CALIBRATION_CELL")
        accepted = not reasons

        output.append(
            {
                "r655_index": target["r655_index"],
                "record": target["record"],
                "physical_object": target["physical_object"],
                "site": target["site"],
                "support": target["support"],
                "position_r655": target["position_r655"],
                "masked_context": target["masked_context"],
                "context_role": str(raw_prediction) if accepted else "ABSTAIN",
                "max_probability": top_probability,
                "top_two_margin": margin,
                "critical_category_ood": bool(ood),
                "calibration_cell_n": int(cell_n),
                "decision": "FUNCTION_CANDIDATE" if accepted else "ABSTAIN",
                "reason": "PASS_ALL_GATES" if accepted else ";".join(reasons),
                # Retained only so a human can cross-reference R655.  The
                # target string is appended after prediction and never enters
                # features, context tables, thresholds, or role output.
                "target_token_id_only": target["target_token_id_only"],
            }
        )
    return output


def write_tsv(rows: Sequence[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "r655_index",
        "record",
        "physical_object",
        "site",
        "support",
        "position_r655",
        "masked_context",
        "context_role",
        "max_probability",
        "top_two_margin",
        "critical_category_ood",
        "calibration_cell_n",
        "decision",
        "reason",
        "target_token_id_only",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        for row in rows:
            serialized = dict(row)
            serialized["max_probability"] = f"{row['max_probability']:.9f}"
            serialized["top_two_margin"] = f"{row['top_two_margin']:.9f}"
            writer.writerow(serialized)


def _round_floats(value: Any) -> Any:
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            raise ValueError("non-finite report value")
        return round(value, 12)
    if isinstance(value, dict):
        return {key: _round_floats(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_round_floats(item) for item in value]
    return value


def render_results(report: dict[str, Any]) -> str:
    calibration = report["calibration"]
    metrics = report["heldout_evaluation"]
    permutation = report["conditional_permutation"]
    gate = report["promotion_gate"]
    target = report["r655_application"]
    lines = [
        "ROUND 667 — MASKED-CONTEXT BROAD-ROLE CLASSIFIER",
        "==================================================",
        "",
        "Declared inputs",
        f"  baseline: {report['inputs']['baseline']['path']}",
        f"  baseline sha256: {report['inputs']['baseline']['sha256']}",
        f"  R655: {report['inputs']['r655']['path']}",
        f"  R655 sha256: {report['inputs']['r655']['sha256']}",
        "",
        "Calibration",
        f"  occurrences: {calibration['occurrences']}",
        f"  physical objects: {calibration['physical_objects']}",
    ]
    for label, count in calibration["class_counts"].items():
        lines.append(f"  {label}: {count}")
    lines.extend(
        [
            "",
            "Five-fold held-out evaluation (physical-object grouped)",
            f"  model macro-F1: {metrics['model']['macro_f1']:.6f}",
            f"  model balanced accuracy: {metrics['model']['balanced_accuracy']:.6f}",
            f"  global-majority macro-F1: {metrics['global_majority']['macro_f1']:.6f}",
            f"  stratified-majority macro-F1: {metrics['stratified_majority']['macro_f1']:.6f}",
            f"  strongest-baseline macro-F1: {gate['strongest_baseline_macro_f1']:.6f}",
            f"  macro-F1 gain: {gate['macro_f1_gain']:.6f}",
            f"  balanced-accuracy gain: {gate['balanced_accuracy_gain']:.6f}",
            f"  minimum per-class recall: {gate['observed_minimum_per_class_recall']:.6f}",
            "  per-class held-out recall:",
        ]
    )
    for label in ROLE_ORDER:
        lines.append(
            f"    {label}: {metrics['model']['per_class'][label]['recall']:.6f}"
        )
    lines.extend(
        [
            "",
            "Conditional null",
            f"  simulations: {permutation['simulations']}",
            f"  informative objects: {permutation['informative_physical_objects']}",
            f"  informative occurrences: {permutation['informative_occurrences']}",
            f"  null mean macro-F1: {permutation['null_mean_macro_f1']:.6f}",
            f"  null 95% macro-F1: {permutation['null_q95_macro_f1']:.6f}",
            f"  one-sided p: {permutation['p_one_sided']:.6f}",
            "",
            "Promotion decision",
            f"  model validated: {str(gate['validated']).upper()}",
            f"  reason: {gate['decision']}",
            "  gate checks:",
        ]
    )
    for name, passed in gate["checks"].items():
        lines.append(f"    {name}: {'PASS' if passed else 'FAIL'}")
    lines.extend(
        [
            "",
            "R655 application",
            f"  inherited target occurrences: {target['target_occurrences']}",
            f"  crosswalked: {target['crosswalked_occurrences']}",
            f"  FUNCTION_CANDIDATE: {target['decision_counts'].get('FUNCTION_CANDIDATE', 0)}",
            f"  ABSTAIN: {target['decision_counts'].get('ABSTAIN', 0)}",
            "",
            "Interpretation",
            "  Output labels, if any, are context-slot FUNCTION candidates only.",
            "  They are not READs, glosses, sign values, or language evidence.",
            "  A failed global gate forces all 93 R655 targets to ABSTAIN.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    corpus = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    r655 = json.loads(R655_PATH.read_text(encoding="utf-8"))

    if len(corpus) != 1721:
        raise AssertionError("inherited frozen baseline count is not 1,721")
    calibration_rows = build_calibration(corpus)
    r655_targets = locate_r655_targets(corpus, r655)

    # Inherited and preregistered anchor totals.
    class_counts = Counter(row.role for row in calibration_rows)
    expected_counts = {
        "COMMODITY_LOGOGRAM_SLOT": 586,
        "SYLLABIC_LABEL_SLOT": 891,
        "TOTAL_OPERATOR_CONTEXT": 55,
    }
    if dict(sorted(class_counts.items())) != expected_counts:
        raise AssertionError(
            f"controlled calibration totals changed: {dict(class_counts)}"
        )
    if len(calibration_rows) != 1532:
        raise AssertionError("controlled calibration total changed")
    if len({row.physical_object for row in calibration_rows}) != 467:
        raise AssertionError("controlled physical-object total changed")

    cv = cross_validated_predictions(calibration_rows)
    model_metrics = metric_bundle(cv["y"], cv["predictions"])
    majority_metrics = metric_bundle(cv["y"], cv["majority_predictions"])
    stratified_metrics = metric_bundle(cv["y"], cv["stratified_predictions"])
    permutation = conditional_permutation_test(
        calibration_rows,
        cv["y"],
        cv["predictions"],
        cv["groups"],
        cv["fold_ids"],
    )
    abstention = abstention_summary(cv)

    ablation_cv = cross_validated_predictions(
        calibration_rows, drop_site_support=True
    )
    ablation_metrics = metric_bundle(
        ablation_cv["y"], ablation_cv["predictions"]
    )
    strongest_macro = max(
        majority_metrics["macro_f1"], stratified_metrics["macro_f1"]
    )
    strongest_balanced = max(
        majority_metrics["balanced_accuracy"],
        stratified_metrics["balanced_accuracy"],
    )
    macro_gain = model_metrics["macro_f1"] - strongest_macro
    balanced_gain = model_metrics["balanced_accuracy"] - strongest_balanced
    minimum_observed_recall = min(
        class_metrics["recall"]
        for class_metrics in model_metrics["per_class"].values()
    )
    gate_checks = {
        "macro_f1_gain": macro_gain >= MIN_BASELINE_GAIN,
        "balanced_accuracy_gain": balanced_gain >= MIN_BASELINE_GAIN,
        "minimum_per_class_recall": (
            minimum_observed_recall >= MIN_PER_CLASS_RECALL
        ),
        "conditional_permutation_p": (
            permutation["p_one_sided"] <= MAX_PERMUTATION_P
        ),
    }
    failed_checks = [name for name, passed in gate_checks.items() if not passed]
    validated = all(gate_checks.values())

    application_rows = train_final_and_apply(
        calibration_rows, r655_targets, validated
    )
    decision_counts = Counter(row["decision"] for row in application_rows)
    role_counts = Counter(row["context_role"] for row in application_rows)

    report: dict[str, Any] = {
        "round": ROUND,
        "title": "Leakage-safe masked-context broad-role classifier",
        "claim_level": "FUNCTION_OR_STRUCTURAL_ROLE_ONLY",
        "inputs": {
            "baseline": {
                "path": BASELINE_RELATIVE.as_posix(),
                "sha256": sha256_file(BASELINE_PATH),
                "record_count": len(corpus),
            },
            "r655": {
                "path": R655_RELATIVE.as_posix(),
                "sha256": sha256_file(R655_PATH),
                "clean_core_count": r655["clean_core_count"],
            },
            "crosswalk": (
                "exact record key + Unicode/subscript-normalized token used "
                "only for occurrence location; target then masked"
            ),
        },
        "software": {
            "python": platform.python_version(),
            "dependencies": "Python standard library only",
            "seed": SEED,
        },
        "preregistration": {
            "unit_of_independence": "face-collapsed physical object",
            "heldout": (
                f"{N_FOLDS}-fold deterministic greedy group-stratified split"
            ),
            "primary_statistic": "out-of-physical-object macro-F1",
            "directional_prediction": (
                "macro-F1 and balanced accuracy each exceed strongest "
                f"predeclared baseline by >= {MIN_BASELINE_GAIN:.2f}"
            ),
            "null": (
                "gold-label shuffle within physical object; refit and "
                "re-predict every replicate under frozen folds"
            ),
            "simulations": N_PERMUTATIONS,
            "multiplicity": "one claim-bearing statistic; no correction",
            "promotion_p_max": MAX_PERMUTATION_P,
            "minimum_per_class_recall": MIN_PER_CLASS_RECALL,
            "allowed_claim": "broad contextual FUNCTION/STRUCTURAL ROLE",
            "forbidden_claims": [
                "READ",
                "gloss",
                "sign value",
                "language identification",
            ],
        },
        "feature_firewall": {
            "allowed": [
                "visible-neighbor coarse shapes",
                "layout and target position",
                "site group",
                "support family",
                "period bucket",
            ],
            "forbidden": [
                "target identity",
                "target transliteration",
                "target shape",
                "target length",
                "record ID",
                "scribe",
            ],
            "target_identity_use": (
                "crosswalk and post-prediction human identifier only"
            ),
        },
        "calibration": {
            "occurrences": len(calibration_rows),
            "physical_objects": len(
                {row.physical_object for row in calibration_rows}
            ),
            "class_counts": dict(sorted(class_counts.items())),
            "controlled_gold": {
                "total_operators": sorted(SECURE_TOTAL_OPERATORS),
                "secure_commodity_glosses": sorted(SECURE_COMMODITY_GLOSSES),
                "ordinary_syllabic_rule": (
                    ">=2 explicit ordinary syllabograms; frozen translation "
                    "identical; no damage, star sign, or ligature"
                ),
            },
        },
        "heldout_evaluation": {
            "model_specification": {
                "type": "categorical context/backoff frequency model",
                "context_levels": [list(level) for level in MODEL_KEY_LEVELS],
                "minimum_context_cell": MIN_MODEL_CONTEXT_CELL,
                "smoothing": "add one per declared role",
            },
            "model": model_metrics,
            "global_majority": majority_metrics,
            "stratified_majority": stratified_metrics,
            "folds": cv["folds"],
            "abstention_audit": abstention,
        },
        "conditional_permutation": permutation,
        "site_support_sensitivity": {
            "subgroups": subgroup_metrics(
                calibration_rows, cv["y"], cv["predictions"]
            ),
            "without_site_and_support_features": ablation_metrics,
            "full_minus_ablation_macro_f1": (
                model_metrics["macro_f1"] - ablation_metrics["macro_f1"]
            ),
            "interpretation": (
                "descriptive only; no subgroup or ablation can rescue the "
                "primary gate"
            ),
        },
        "promotion_gate": {
            "validated": bool(validated),
            "minimum_gain": MIN_BASELINE_GAIN,
            "minimum_per_class_recall": MIN_PER_CLASS_RECALL,
            "maximum_permutation_p": MAX_PERMUTATION_P,
            "strongest_baseline_macro_f1": strongest_macro,
            "strongest_baseline_balanced_accuracy": strongest_balanced,
            "macro_f1_gain": macro_gain,
            "balanced_accuracy_gain": balanced_gain,
            "observed_minimum_per_class_recall": minimum_observed_recall,
            "permutation_p": permutation["p_one_sided"],
            "checks": gate_checks,
            "failed_checks": failed_checks,
            "decision": (
                "PASS: eligible only for individually gated contextual roles"
                if validated
                else (
                    "FAIL (" + ", ".join(failed_checks) + "): no R655 role "
                    "assignment; wholesale abstention"
                )
            ),
        },
        "r655_application": {
            "target_occurrences": r655["clean_core_count"],
            "crosswalked_occurrences": len(r655_targets),
            "decision_counts": dict(sorted(decision_counts.items())),
            "role_counts": dict(sorted(role_counts.items())),
            "predictions_tsv": TSV_RELATIVE.as_posix(),
            "records": application_rows,
            "interpretive_ceiling": (
                "contextual slot only; never READ/gloss/sign value/language"
            ),
        },
        "limitations": [
            "Calibration labels come from the frozen baseline and are not an independent semantic edition.",
            "The conditional null is informative only for objects containing more than one controlled role.",
            "Site/support associations may reflect archive composition rather than transferable syntax.",
            "Target masking prevents lexical identity from contributing, so abstention is expected for sparse layouts.",
        ],
    }
    rounded_report = _round_floats(report)

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(
        json.dumps(rounded_report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    write_tsv(application_rows, TSV_PATH)
    RESULTS_PATH.write_text(render_results(report), encoding="utf-8")

    print(render_results(report), end="")


if __name__ == "__main__":
    main()
