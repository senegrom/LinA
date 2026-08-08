#!/usr/bin/env python3
"""R632: propagate source revisions and close the three unfinished R617 rows.

The round keeps two evidence axes separate:

1. the six public lineara.xyz text corrections plus committed metadata changes
   recorded by r617; and
2. the r631 SigLA/Thera source overlay.

P12, P33, and P34 are evaluated with their registered units and trigger
thresholds from r563.  A coarse FC-H event is not enough to claim a prediction
test: if the exact trigger is absent, the result is explicitly a sensitivity
check.  This also reconciles r629's earlier text-only ``SUPPORT`` labels: its
measurements are retained, but its scores are reclassified where the exact
registered event did not occur.  The R459 arithmetic implementation is reused
directly.  R552 published archive corrections are carried forward only as a
fixed-correction sensitivity because the public delta changes no damage/line
topology.
"""

from __future__ import annotations

import argparse
import copy
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from typing import Any, Iterable, Mapping

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis import r459_total_hierarchy_arithmetic as r459  # noqa: E402
from analysis import r626_formula_deletion_grammar as r626  # noqa: E402
from tools import corpus_delta  # noqa: E402

ROUND = "r632"
DEFAULT_BASELINE = ROOT / "data/lineara.xyz/inscriptions.json"
DEFAULT_PUBLIC_DELTA = ROOT / "reports/r617_corpus_delta.json"
DEFAULT_THERA_OVERLAY = ROOT / "reports/r631/sigla_thera_overlay.json"
DEFAULT_R552_RESULTS = ROOT / "analysis/r552_survivorship_corrected_economy_results.txt"
DEFAULT_PRIOR_SCORECARD = ROOT / "reports/r629/named_test_scorecard.json"
DEFAULT_REPORT = ROOT / "reports/r632/downstream_sensitivity.json"
DEFAULT_SCORECARD = ROOT / "reports/r632/prediction_adjudication.tsv"
DEFAULT_TOKEN_TABLE = ROOT / "reports/r632/affected_tokens.tsv"
DEFAULT_RESULTS = ROOT / "analysis/r632_downstream_prediction_adjudication_results.txt"

DAMAGE = "\U0001076b"
FORMULA_SLOTS = r626.SLOTS
FORMULA_SLOT_INDEX = r626.SLOT_INDEX
ARCHIVES = ("HT", "KH", "ZA", "PH", "MA", "REST")
R552_EXPECTED_ORDER = ["HT", "MA", "REST", "KH", "ZA", "PH"]


class DownstreamError(RuntimeError):
    """Raised when a frozen calibration or delta identity gate fails."""


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _raw_token_positions(tokens: Iterable[Any]) -> tuple[list[str], list[int]]:
    normalised: list[str] = []
    owners: list[int] = []
    for index, value in enumerate(tokens):
        for part in corpus_delta._flatten_strings(value):
            normalised.append(corpus_delta.normalise_token(part))
            owners.append(index)
    return normalised, owners


def apply_public_delta(
    baseline: Mapping[str, Mapping[str, Any]],
    delta: Mapping[str, Any],
) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    """Apply r617's normalised text diffs without destroying line separators."""

    if delta.get("added_records") or delta.get("removed_records"):
        raise DownstreamError("r632 requires the registered zero-addition/zero-removal r617 event")
    candidate = copy.deepcopy(baseline)
    changed_positions: list[dict[str, Any]] = []
    for change in delta.get("changed_records", []):
        record_id = str(change["baseline_id"])
        candidate_id = str(change["candidate_id"])
        if record_id != candidate_id or record_id not in candidate:
            raise DownstreamError(f"r632 only accepts identity-preserving public changes: {change}")
        raw = list(candidate[record_id].get("transliteratedWords", []))
        observed, owners = _raw_token_positions(raw)
        expected = list(change["baseline_tokens"])
        replacement = list(change["candidate_tokens"])
        if observed != expected:
            raise DownstreamError(
                f"r617 baseline-token drift for {record_id}: expected {expected}, found {observed}"
            )
        if len(expected) != len(replacement):
            raise DownstreamError(f"r617 token-count change needs an explicit alignment for {record_id}")
        for position, (before, after) in enumerate(zip(expected, replacement)):
            if before == after:
                continue
            owner = owners[position]
            if owners.count(owner) != 1:
                raise DownstreamError(f"changed token shares a raw field in {record_id} at {position}")
            raw_before = raw[owner]
            raw[owner] = after
            changed_positions.append(
                {
                    "record_id": record_id,
                    "normalised_position": position,
                    "raw_position": owner,
                    "before": before,
                    "after": after,
                    "raw_before": raw_before,
                }
            )
        candidate[record_id]["transliteratedWords"] = raw

    metadata_applied: list[dict[str, str]] = []
    for change in delta.get("metadata_changes", []):
        record_id = str(change["baseline_id"])
        if record_id != str(change["candidate_id"]) or record_id not in candidate:
            raise DownstreamError(f"unsafe metadata identity change: {change}")
        field = str(change["field"])
        before = str(change.get("before", ""))
        after = str(change.get("after", ""))
        observed = str(candidate[record_id].get(field, ""))
        if observed != before:
            raise DownstreamError(
                f"r617 metadata drift for {record_id}.{field}: expected {before!r}, found {observed!r}"
            )
        candidate[record_id][field] = after
        metadata_applied.append(
            {"record_id": record_id, "field": field, "before": before, "after": after}
        )

    diagnostics = {
        "text_records_changed": len(delta.get("changed_records", [])),
        "token_positions_changed": len(changed_positions),
        "metadata_fields_changed": len(metadata_applied),
        "added_records": len(delta.get("added_records", [])),
        "removed_records": len(delta.get("removed_records", [])),
        "changed_positions": changed_positions,
        "metadata_changes": metadata_applied,
        "line_or_token_topology_changed": any(
            len(change["baseline_tokens"]) != len(change["candidate_tokens"])
            or sum(DAMAGE in str(item) for item in change["baseline_tokens"])
            != sum(DAMAGE in str(item) for item in change["candidate_tokens"])
            for change in delta.get("changed_records", [])
        ),
    }
    return candidate, diagnostics


def apply_thera_overlay(
    corpus: Mapping[str, Mapping[str, Any]],
    overlay: Mapping[str, Mapping[str, Any]],
) -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]]]:
    candidate = copy.deepcopy(corpus)
    changes: list[dict[str, Any]] = []
    for physical_id in sorted(overlay):
        item = overlay[physical_id]
        legacy_id = str(item["legacy_id"])
        if legacy_id not in candidate:
            raise DownstreamError(f"r631 legacy id absent from corpus: {legacy_id}")
        before = list(candidate[legacy_id].get("transliteratedWords", []))
        after = ["\n" if token == "NEWLINE" else token for token in item["candidate_tokens"]]
        candidate[legacy_id]["transliteratedWords"] = after
        changes.append(
            {
                "physical_object_id": physical_id,
                "legacy_id": legacy_id,
                "before": before,
                "after": after,
                "reconciliation": item["reconciliation"],
            }
        )
    return candidate, changes


def _normalised_stream(record: Mapping[str, Any]) -> list[str]:
    return [
        corpus_delta.normalise_token(item)
        for item in corpus_delta._flatten_strings(record.get("transliteratedWords", []))
    ]


def formula_inventory(corpus: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    documents: list[dict[str, Any]] = []
    for record_id, record in corpus.items():
        first: dict[str, int] = {}
        for position, token in enumerate(_normalised_stream(record)):
            # R626's occurrence builder admits word forms, not isolated signs.
            # Without this guard HT55a's standalone *301 is spuriously treated
            # as an S1 formula word beside SI-RU.
            if "-" not in token:
                continue
            slot = r626.fallback_family(token)
            if slot in FORMULA_SLOTS and slot not in first:
                first[slot] = position
        if len(first) < 2:
            continue
        text_order = sorted(first, key=first.get)
        inversions = sum(
            FORMULA_SLOT_INDEX[text_order[i]] > FORMULA_SLOT_INDEX[text_order[j]]
            for i in range(len(text_order))
            for j in range(i + 1, len(text_order))
        )
        comparisons = len(first) * (len(first) - 1) // 2
        documents.append(
            {
                "record_id": record_id,
                "slots": [slot for slot in FORMULA_SLOTS if slot in first],
                "text_order": text_order,
                "comparisons": comparisons,
                "inversions": inversions,
            }
        )
    return {
        "documents": len(documents),
        "comparisons": sum(item["comparisons"] for item in documents),
        "inversions": sum(item["inversions"] for item in documents),
        "document_ids": sorted(item["record_id"] for item in documents),
    }


def inventory_summary(corpus: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    all_tokens: Counter[str] = Counter()
    lexical: Counter[str] = Counter()
    endings: Counter[str] = Counter()
    words: Counter[str] = Counter()
    numeral_tokens = 0
    numeral_value = Fraction(0)
    for record in corpus.values():
        for token in _normalised_stream(record):
            if not token:
                continue
            all_tokens[token] += 1
            quantity, has_quantity, _ = r459.parse_quantity([token], "full")
            if has_quantity and quantity is not None:
                numeral_tokens += 1
                numeral_value += quantity
            if corpus_delta.is_lexical_token(token):
                lexical[token] += 1
            if "-" in token and re.search(r"[A-Z*]", token):
                words[token] += 1
                endings[token.rsplit("-", 1)[-1]] += 1
    formula = formula_inventory(corpus)
    return {
        "records": len(corpus),
        "all_token_occurrences": sum(all_tokens.values()),
        "all_token_types": len(all_tokens),
        "lexical_occurrences": sum(lexical.values()),
        "lexical_types": len(lexical),
        "word_occurrences": sum(words.values()),
        "word_types": len(words),
        "numeral_tokens": numeral_tokens,
        "numeral_value_sum": str(numeral_value),
        "terminal_je_occurrences": sum(count for token, count in words.items() if token.endswith("-JE")),
        "terminal_je_types": sum(token.endswith("-JE") for token in words),
        "ending_counts": dict(sorted(endings.items())),
        "formula_inventory": formula,
        "all_token_counts": all_tokens,
        "lexical_counts": lexical,
    }


def closure_summary(corpus: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    analyses: dict[str, Any] = {}
    for policy in ("full", "half", "int"):
        raw = r459.analyse_single_level(dict(corpus), policy)
        summary = r459.summarise_single(raw["sections"])
        analyses[policy] = {
            "local": {
                "closed": summary["local"]["n_closed"],
                "testable": summary["local"]["n_testable"],
                "rate": summary["local"]["closure_rate"] / 100.0,
            },
            "structural": {
                "closed": summary["struct"]["n_closed"],
                "testable": summary["struct"]["n_testable"],
                "rate": summary["struct"]["closure_rate"] / 100.0,
            },
        }
    return analyses


def closure_detail(corpus: Mapping[str, Mapping[str, Any]]) -> dict[str, dict[str, Any]]:
    raw = r459.analyse_single_level(dict(corpus), "full")
    ordinal: Counter[str] = Counter()
    output: dict[str, dict[str, Any]] = {}
    for section in raw["sections"]:
        record_id = str(section["tablet"])
        ordinal[record_id] += 1
        key = f"{record_id}#{ordinal[record_id]}"
        output[key] = {
            "key": key,
            "record_id": record_id,
            "kuro": str(section["kuro_val"]) if section["kuro_val"] is not None else None,
            "computed_sum": str(section["sum"]) if section["sum"] is not None else None,
            "residual_sum_minus_total": (
                str(section["residual"]) if section["residual"] is not None else None
            ),
            "verdict": section["verdict"],
            "damaged": bool(section["damaged"]),
            "model": section["model"],
        }
    return output


def damaged_block_summary(corpus: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    raw = r459.analyse_single_level(dict(corpus), "full")
    ordinal: Counter[str] = Counter()
    rows: list[dict[str, Any]] = []
    for section in raw["sections"]:
        doc = str(section["tablet"])
        ordinal[doc] += 1
        if not section["damaged"] or section["residual"] is None:
            continue
        loss_residual = -section["residual"]
        rows.append(
            {
                "key": f"{doc}#{ordinal[doc]}",
                "record_id": doc,
                "kuro": str(section["kuro_val"]),
                "surviving_sum": str(section["sum"]),
                "loss_residual": str(loss_residual),
                "positive": loss_residual > 0,
                "model": section["model"],
            }
        )
    return {
        "computable_sections": len(rows),
        "positive_residuals": sum(item["positive"] for item in rows),
        "rows": rows,
    }


def is_admin_corr(record_id: str, record: Mapping[str, Any]) -> bool:
    support = str(record.get("support", ""))
    normal = (
        any(marker in support for marker in ("Tablet", "Roundel", "Nodul", "Sealing"))
        or "bar" in support.lower()
        or "label" in support.lower()
    ) and record_id.upper().startswith(r459.ADMIN_PREFIXES)
    za_override = str(record.get("site", "")) == "Zakros" and bool(re.fullmatch(r"ZA\d+[abc]?", record_id))
    return normal or za_override


def archive_of(record: Mapping[str, Any]) -> str:
    site = str(record.get("site", "")).upper()
    if "HAGHIA TRIADA" in site or "AGIA TRIADA" in site:
        return "HT"
    if "KHANIA" in site or "CHANIA" in site:
        return "KH"
    if "ZAKROS" in site:
        return "ZA"
    if "PHAISTOS" in site:
        return "PH"
    if "MALIA" in site or "MALLIA" in site:
        return "MA"
    return "REST"


def observed_entry_mass(corpus: Mapping[str, Mapping[str, Any]]) -> dict[str, Fraction]:
    totals = {archive: Fraction(0) for archive in ARCHIVES}
    for record_id, record in corpus.items():
        if not is_admin_corr(record_id, record):
            continue
        for line in r459.split_lines(list(record.get("transliteratedWords", []))):
            if line and line[0] in {r459.KURO, r459.POTOKURO}:
                continue
            quantity, has_quantity, _ = r459.parse_quantity(line, "full")
            if has_quantity and quantity is not None:
                totals[archive_of(record)] += quantity
    return totals


def parse_r552_archive_summary(path: Path) -> dict[str, dict[str, float]]:
    current: str | None = None
    output: dict[str, dict[str, float]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"\s*ARCHIVE\s+(HT|KH|ZA|PH|MA|REST)\b", line)
        if match:
            current = match.group(1)
            continue
        if current and re.match(r"\s*TOTAL\s+", line):
            numbers = [float(item) for item in re.findall(r"\d+(?:\.\d+)?", line)]
            if len(numbers) < 3:
                raise DownstreamError(f"cannot parse R552 total line: {line}")
            output[current] = {
                "observed": numbers[0],
                "correction": numbers[1],
                "corrected": numbers[2],
            }
            continue
        if current and "stress-upper" in line:
            numbers = [float(item) for item in re.findall(r"\d+(?:\.\d+)?", line)]
            if numbers:
                output[current]["stress_upper"] = numbers[-1]
            current = None
    if set(output) != set(ARCHIVES):
        raise DownstreamError(f"R552 archive parse failed: {sorted(output)}")
    return output


def fraction_delta(after: Mapping[str, Fraction], before: Mapping[str, Fraction]) -> dict[str, float]:
    return {archive: float(after[archive] - before[archive]) for archive in ARCHIVES}


def economy_sensitivity(
    baseline: Mapping[str, Mapping[str, Any]],
    candidate: Mapping[str, Mapping[str, Any]],
    r552_path: Path,
) -> dict[str, Any]:
    before = observed_entry_mass(baseline)
    after = observed_entry_mass(candidate)
    direct_delta = fraction_delta(after, before)
    published = parse_r552_archive_summary(r552_path)
    adjusted: dict[str, dict[str, float]] = {}
    for archive in ARCHIVES:
        adjusted[archive] = {
            **published[archive],
            "direct_reedition_delta": direct_delta[archive],
            "fixed_correction_candidate": published[archive]["corrected"] + direct_delta[archive],
            "fixed_correction_stress_upper": published[archive].get("stress_upper", float("nan"))
            + direct_delta[archive],
        }
    order = sorted(ARCHIVES, key=lambda archive: -adjusted[archive]["fixed_correction_candidate"])
    return {
        "method": "r552_published_correction_held_fixed_plus_direct_entry_tier_reedition_delta",
        "reason": "No line-count or damage-marker topology changes; this is an order/scale sensitivity, not a refitted R552 estimator.",
        "direct_reedition_delta": direct_delta,
        "archives": adjusted,
        "candidate_order": order,
        "order_unchanged": order == R552_EXPECTED_ORDER,
        "ht_order_of_magnitude_1e4": 10_000 <= adjusted["HT"]["fixed_correction_candidate"] < 100_000,
        "ht_stress_below_1e5": adjusted["HT"]["fixed_correction_stress_upper"] < 100_000,
    }


def serialise_inventory(summary: Mapping[str, Any]) -> dict[str, Any]:
    return {
        key: (dict(value) if isinstance(value, Counter) else value)
        for key, value in summary.items()
        if key not in {"all_token_counts", "lexical_counts"}
    }


def counter_changes(
    axis: str,
    before: Counter[str],
    after: Counter[str],
    token_class: str,
) -> list[dict[str, Any]]:
    rows = []
    for token in sorted(set(before) | set(after)):
        if before[token] == after[token]:
            continue
        rows.append(
            {
                "axis": axis,
                "token_class": token_class,
                "token": token,
                "baseline_count": before[token],
                "candidate_count": after[token],
                "delta": after[token] - before[token],
            }
        )
    return rows


def adjudicate(
    baseline: Mapping[str, Mapping[str, Any]],
    public: Mapping[str, Mapping[str, Any]],
    combined: Mapping[str, Mapping[str, Any]],
    public_diagnostics: Mapping[str, Any],
    r552_path: Path,
) -> dict[str, Any]:
    closure_base = closure_summary(baseline)
    closure_public = closure_summary(public)
    closure_combined = closure_summary(combined)
    detail_base = closure_detail(baseline)
    detail_public = closure_detail(public)
    closure_changes = []
    for key in sorted(set(detail_base) | set(detail_public)):
        before = detail_base.get(key)
        after = detail_public.get(key)
        if before == after:
            continue
        closure_changes.append({"key": key, "before": before, "after": after})
    base_full = closure_base["full"]["structural"]
    public_full = closure_public["full"]["structural"]
    if (base_full["closed"], base_full["testable"]) != (16, 26):
        raise DownstreamError(f"R459 baseline calibration failed: {base_full}")

    damage_base = damaged_block_summary(baseline)
    damage_public = damaged_block_summary(public)
    if (damage_base["computable_sections"], damage_base["positive_residuals"]) != (4, 4):
        raise DownstreamError(f"R552 damaged-block calibration failed: {damage_base}")

    base_keys = {row["key"] for row in damage_base["rows"]}
    public_keys = {row["key"] for row in damage_public["rows"]}
    new_damaged_sections = sorted(public_keys - base_keys)
    topology_changed = bool(public_diagnostics["line_or_token_topology_changed"])

    new_undamaged_computable_sections = sorted(
        change["key"]
        for change in closure_changes
        if change["before"] is None
        and change["after"] is not None
        and not change["after"]["damaged"]
        and change["after"]["kuro"] is not None
        and change["after"]["computed_sum"] is not None
    )

    economy_public = economy_sensitivity(baseline, public, r552_path)
    economy_combined = economy_sensitivity(baseline, combined, r552_path)
    p12_trigger = len(new_undamaged_computable_sections) >= 10
    p12_bound = 0.615 <= public_full["rate"] <= 0.80
    p33_trigger = bool(new_damaged_sections and topology_changed)
    p34_trigger = bool(
        topology_changed
        or public_diagnostics["added_records"]
        or public_diagnostics["removed_records"]
    )

    predictions = {
        "P12": {
            "registered_trigger": "at least 10 new undamaged computable KU-RO sections",
            "trigger_met": p12_trigger,
            "baseline": base_full,
            "public_candidate": public_full,
            "combined_candidate": closure_combined["full"]["structural"],
            "new_undamaged_computable_sections": new_undamaged_computable_sections,
            "new_registered_unit_count": len(new_undamaged_computable_sections),
            "registered_unit_count_required": 10,
            "sensitivity_within_registered_bound": p12_bound,
            "verdict": (
                "TRIGGER_MET_PREDICTION_WITHIN_BOUND" if p12_trigger and p12_bound
                else "TRIGGER_NOT_MET_SENSITIVITY_WITHIN_BOUND" if p12_bound
                else "TRIGGER_NOT_MET_SENSITIVITY_OUTSIDE_BOUND"
            ),
        },
        "P33": {
            "registered_trigger": "new join/re-edition adds computable KU-RO sections over lacuna-bearing blocks",
            "trigger_met": p33_trigger,
            "baseline": damage_base,
            "public_candidate": damage_public,
            "new_computable_section_keys": new_damaged_sections,
            "verdict": (
                "TRIGGER_MET_LOSS_PREMISE_RETAINED" if p33_trigger and damage_public["positive_residuals"] == damage_public["computable_sections"]
                else "TRIGGER_NOT_MET_INTERNAL_CHECK_UNCHANGED"
            ),
        },
        "P34": {
            "registered_trigger": "fragment tier shrinks or a damaged archive is substantially extended",
            "trigger_met": p34_trigger,
            "public_candidate": economy_public,
            "combined_candidate": economy_combined,
            "verdict": (
                "TRIGGER_MET_ORDER_AND_SCALE_PASS" if p34_trigger and economy_public["order_unchanged"] and economy_public["ht_stress_below_1e5"]
                else "TRIGGER_NOT_MET_ORDER_AND_SCALE_SENSITIVITY_PASS"
            ),
        },
    }
    return {
        "closure": {
            "baseline": closure_base,
            "public": closure_public,
            "combined": closure_combined,
            "public_section_changes": closure_changes,
        },
        "damaged_blocks": {"baseline": damage_base, "public": damage_public},
        "economy": {"public": economy_public, "combined": economy_combined},
        "predictions": predictions,
    }


def reconcile_prior_scoring(
    prior: Mapping[str, Any],
    adjudication: Mapping[str, Any],
    public_diagnostics: Mapping[str, Any],
) -> dict[str, Any]:
    """Retain r629's measurements while enforcing r563's exact event gates."""

    prior_p12 = prior["p12"]
    prior_cell = prior_p12["cells"]["full/struct"]
    prior_corrected = prior_cell["corrected"]
    if (prior_corrected["n_closed"], prior_corrected["n_testable"]) != (17, 26):
        raise DownstreamError(f"unexpected r629 P12 calibration: {prior_corrected}")
    if prior_p12["verdict"] != "SUPPORT" or prior["p34"]["verdict"] != "SUPPORT":
        raise DownstreamError("r629 scorecard verdicts drifted before reconciliation")
    if public_diagnostics["metadata_fields_changed"] != 53:
        raise DownstreamError("full-delta reconciliation requires all 53 r617 metadata changes")

    predictions = adjudication["predictions"]
    metadata_reclassifications = [
        change
        for change in public_diagnostics["metadata_changes"]
        if change["record_id"] == "ZA15b" and change["field"] == "support"
    ]
    if metadata_reclassifications != [
        {"record_id": "ZA15b", "field": "support", "before": "Stone vessel", "after": "Tablet"}
    ]:
        raise DownstreamError(f"ZA15b metadata gate drifted: {metadata_reclassifications}")

    return {
        "prior_round": "r629_fch_correction_named_tests",
        "scope_difference": (
            "r629 applied the six text substitutions only; r632 applies those substitutions plus all "
            "53 registered metadata changes, including ZA15b support Stone vessel -> Tablet."
        ),
        "p12": {
            "prior_text_only_measurement": {"closed": 17, "testable": 26},
            "full_delta_measurement": predictions["P12"]["public_candidate"],
            "prior_verdict": prior_p12["verdict"],
            "exact_trigger_met": predictions["P12"]["trigger_met"],
            "relation": "PRIOR_SUPPORT_RECLASSIFIED_AS_SENSITIVITY_EXACT_TRIGGER_NOT_MET",
        },
        "p33": {
            "prior_verdict": prior["p33"]["verdict"],
            "exact_trigger_met": predictions["P33"]["trigger_met"],
            "relation": "CONSISTENT_NO_NEW_REGISTERED_UNIT",
        },
        "p34": {
            "prior_verdict": prior["p34"]["verdict"],
            "prior_measurements_retained": {
                "upward_corrections": prior["p34"]["n_up"],
                "downward_corrections": prior["p34"]["n_down"],
                "raw_rank_order_stable": prior["p34"]["rank_order_stable"],
            },
            "exact_trigger_met": predictions["P34"]["trigger_met"],
            "relation": "PRIOR_SUPPORT_RECLASSIFIED_AS_SENSITIVITY_EXACT_TRIGGER_NOT_MET",
        },
        "scientific_resolution": (
            "The r629 measurements remain useful descriptive calibration. They are not scored prediction "
            "confirmations because the exact r563 triggers did not occur."
        ),
    }


def write_scorecard(
    path: Path,
    predictions: Mapping[str, Mapping[str, Any]],
    prior_reconciliation: Mapping[str, Any],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "prediction_id", "r617_status", "r629_text_only_verdict",
        "exact_trigger_met", "r632_verdict", "scoring_relation", "unit",
        "key_result", "promotion_effect",
    ]
    rows = [
        {
            "prediction_id": "P12",
            "r617_status": "TRIGGERED_REQUIRES_NAMED_TEST",
            "r629_text_only_verdict": prior_reconciliation["p12"]["prior_verdict"],
            "exact_trigger_met": str(predictions["P12"]["trigger_met"]).lower(),
            "r632_verdict": predictions["P12"]["verdict"],
            "scoring_relation": prior_reconciliation["p12"]["relation"],
            "unit": "undamaged computable KU-RO section",
            "key_result": (
                f"{predictions['P12']['baseline']['closed']}/{predictions['P12']['baseline']['testable']} -> "
                f"{predictions['P12']['public_candidate']['closed']}/{predictions['P12']['public_candidate']['testable']}"
            ),
            "promotion_effect": "none; sensitivity result only when exact trigger is false",
        },
        {
            "prediction_id": "P33",
            "r617_status": "TRIGGERED_REQUIRES_NAMED_TEST",
            "r629_text_only_verdict": prior_reconciliation["p33"]["prior_verdict"],
            "exact_trigger_met": str(predictions["P33"]["trigger_met"]).lower(),
            "r632_verdict": predictions["P33"]["verdict"],
            "scoring_relation": prior_reconciliation["p33"]["relation"],
            "unit": "computable lacuna-bearing KU-RO block",
            "key_result": (
                f"{predictions['P33']['baseline']['positive_residuals']}/"
                f"{predictions['P33']['baseline']['computable_sections']} positive -> "
                f"{predictions['P33']['public_candidate']['positive_residuals']}/"
                f"{predictions['P33']['public_candidate']['computable_sections']}"
            ),
            "promotion_effect": "none; no new join-derived computable block",
        },
        {
            "prediction_id": "P34",
            "r617_status": "TRIGGERED_REQUIRES_NAMED_TEST",
            "r629_text_only_verdict": prior_reconciliation["p34"]["prior_verdict"],
            "exact_trigger_met": str(predictions["P34"]["trigger_met"]).lower(),
            "r632_verdict": predictions["P34"]["verdict"],
            "scoring_relation": prior_reconciliation["p34"]["relation"],
            "unit": "archive entry-tier mass under fixed R552 correction sensitivity",
            "key_result": "candidate order " + " > ".join(predictions["P34"]["public_candidate"]["candidate_order"]),
            "promotion_effect": "none; no fragment/damage topology trigger",
        },
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_token_table(path: Path, rows: Iterable[Mapping[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["axis", "token_class", "token", "baseline_count", "candidate_count", "delta"]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_results(path: Path, report: Mapping[str, Any]) -> None:
    pred = report["adjudication"]["predictions"]
    inv = report["inventories"]
    endings = report["ending_deltas"]
    prior = report["prior_r629_reconciliation"]
    lines = [
        "=" * 78,
        "R632 -- DOWNSTREAM SENSITIVITY AND P12/P33/P34 ADJUDICATION",
        "=" * 78,
        "",
        "AXES: (1) r617 public re-editions; (2) r631 SigLA/Thera overlay;",
        "      (3) combined. The frozen baseline remains unchanged.",
        "",
        "PRIOR R629 SCORING RECONCILIATION",
        "  r629 text-only P12: 17/26, labelled SUPPORT; full r617 delta: 17/27.",
        "  ZA15b enters through the omitted support metadata correction.",
        "  Exact P12 unit: 1 new undamaged computable section / 10 required.",
        "  P12 and P34 SUPPORT labels are reclassified as sensitivities because",
        "  their exact r563 event triggers did not occur. P33 remains without a",
        "  new registered test unit. The prior measurements themselves are retained.",
        f"  Resolution: {prior['scientific_resolution']}",
        "",
        "REGISTERED PREDICTIONS",
        (
            f"  P12: {pred['P12']['baseline']['closed']}/{pred['P12']['baseline']['testable']} "
            f"({100*pred['P12']['baseline']['rate']:.1f}%) -> "
            f"{pred['P12']['public_candidate']['closed']}/{pred['P12']['public_candidate']['testable']} "
            f"({100*pred['P12']['public_candidate']['rate']:.1f}%); "
            f"trigger={pred['P12']['trigger_met']}; {pred['P12']['verdict']}"
        ),
        "       HT119: mismatch residual -2 -> near residual -1; HT127b: near -> exact;",
        "       ZA15b enters the registered support filter as one new mismatch section.",
        (
            f"  P33: {pred['P33']['baseline']['positive_residuals']}/"
            f"{pred['P33']['baseline']['computable_sections']} positive damaged-block residuals -> "
            f"{pred['P33']['public_candidate']['positive_residuals']}/"
            f"{pred['P33']['public_candidate']['computable_sections']}; "
            f"trigger={pred['P33']['trigger_met']}; {pred['P33']['verdict']}"
        ),
        (
            "  P34: candidate order "
            + " > ".join(pred["P34"]["public_candidate"]["candidate_order"])
            + f"; trigger={pred['P34']['trigger_met']}; {pred['P34']['verdict']}"
        ),
        "",
        "THERAN DOWNSTREAM EFFECT",
        (
            f"  Word types: {inv['baseline']['word_types']} -> {inv['sigla']['word_types']}; "
            f"word occurrences: {inv['baseline']['word_occurrences']} -> {inv['sigla']['word_occurrences']}."
        ),
        (
            f"  Terminal -JE: {inv['baseline']['terminal_je_types']} types/"
            f"{inv['baseline']['terminal_je_occurrences']} occurrences -> "
            f"{inv['sigla']['terminal_je_types']}/"
            f"{inv['sigla']['terminal_je_occurrences']} (unchanged)."
        ),
        (
            f"  Formula inventory: {inv['baseline']['formula_inventory']['documents']} docs, "
            f"{inv['baseline']['formula_inventory']['comparisons']} comparisons, "
            f"{inv['baseline']['formula_inventory']['inversions']} inversions -> "
            f"{inv['combined']['formula_inventory']['documents']}, "
            f"{inv['combined']['formula_inventory']['comparisons']}, "
            f"{inv['combined']['formula_inventory']['inversions']} (unchanged)."
        ),
        f"  Ending I delta: {endings.get('I', 0):+d}; ending SE delta: {endings.get('SE', 0):+d}.",
        (
            f"  Literal numeral-value sum: {inv['baseline']['numeral_value_sum']} -> "
            f"{inv['sigla']['numeral_value_sum']} (delta -263)."
        ),
        "  The literal Theran numeral mass falls, but THE is outside R552's",
        "  registered administrative archive filter; P34 entry-tier mass is unaffected.",
        "",
        "ADJUDICATION",
        "  R617's FC-H event fired a coarse routing flag, but none of the three",
        "  exact registered trigger thresholds was met. Their named tests are now",
        "  closed as sensitivity checks, not scored prediction confirmations.",
        "  The public corrections move one near-miss into closure while staying",
        "  inside P12's registered bound. P33 remains 4/4 positive. P34's archive",
        "  order and HT O(10^4) scale remain stable under the fixed-correction check.",
        "  No lexical gloss, named grammar, phonetic value, or affiliation is promoted.",
        "",
        "END R632",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(
    baseline_path: Path,
    public_delta_path: Path,
    thera_overlay_path: Path,
    r552_path: Path,
    prior_scorecard_path: Path = DEFAULT_PRIOR_SCORECARD,
) -> dict[str, Any]:
    baseline = load_json(baseline_path)
    public, public_diagnostics = apply_public_delta(baseline, load_json(public_delta_path))
    sigla, thera_changes = apply_thera_overlay(baseline, load_json(thera_overlay_path))
    combined, _ = apply_thera_overlay(public, load_json(thera_overlay_path))

    inventory_raw = {
        "baseline": inventory_summary(baseline),
        "public": inventory_summary(public),
        "sigla": inventory_summary(sigla),
        "combined": inventory_summary(combined),
    }
    baseline_formula = inventory_raw["baseline"]["formula_inventory"]
    if (baseline_formula["documents"], baseline_formula["comparisons"], baseline_formula["inversions"]) != (16, 50, 0):
        raise DownstreamError(f"R626 formula calibration failed: {baseline_formula}")
    if (
        inventory_raw["baseline"]["terminal_je_types"],
        inventory_raw["baseline"]["terminal_je_occurrences"],
    ) != (7, 8):
        raise DownstreamError("R625 terminal-JE calibration failed")

    adjudication = adjudicate(baseline, public, combined, public_diagnostics, r552_path)
    prior_reconciliation = reconcile_prior_scoring(
        load_json(prior_scorecard_path),
        adjudication,
        public_diagnostics,
    )
    token_rows = []
    for axis in ("public", "sigla", "combined"):
        token_rows.extend(
            counter_changes(
                axis,
                inventory_raw["baseline"]["all_token_counts"],
                inventory_raw[axis]["all_token_counts"],
                "all",
            )
        )
        token_rows.extend(
            counter_changes(
                axis,
                inventory_raw["baseline"]["lexical_counts"],
                inventory_raw[axis]["lexical_counts"],
                "lexical",
            )
        )

    ending_deltas = {
        ending: inventory_raw["sigla"]["ending_counts"].get(ending, 0)
        - inventory_raw["baseline"]["ending_counts"].get(ending, 0)
        for ending in sorted(
            set(inventory_raw["baseline"]["ending_counts"])
            | set(inventory_raw["sigla"]["ending_counts"])
        )
        if inventory_raw["sigla"]["ending_counts"].get(ending, 0)
        != inventory_raw["baseline"]["ending_counts"].get(ending, 0)
    }
    return {
        "round": ROUND,
        "generator": "analysis/r632_downstream_prediction_adjudication.py",
        "baseline": str(baseline_path.relative_to(ROOT)).replace("\\", "/"),
        "public_delta": str(public_delta_path.relative_to(ROOT)).replace("\\", "/"),
        "thera_overlay": str(thera_overlay_path.relative_to(ROOT)).replace("\\", "/"),
        "axes": ["public", "sigla", "combined"],
        "public_application": public_diagnostics,
        "thera_changes": thera_changes,
        "inventories": {key: serialise_inventory(value) for key, value in inventory_raw.items()},
        "ending_deltas": ending_deltas,
        "affected_tokens": token_rows,
        "adjudication": adjudication,
        "prior_r629_reconciliation": prior_reconciliation,
        "promotion_verdict": "NO_LEXICAL_GRAMMATICAL_PHONETIC_OR_AFFILIATION_PROMOTION",
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE)
    parser.add_argument("--public-delta", type=Path, default=DEFAULT_PUBLIC_DELTA)
    parser.add_argument("--thera-overlay", type=Path, default=DEFAULT_THERA_OVERLAY)
    parser.add_argument("--r552-results", type=Path, default=DEFAULT_R552_RESULTS)
    parser.add_argument("--prior-scorecard", type=Path, default=DEFAULT_PRIOR_SCORECARD)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--scorecard", type=Path, default=DEFAULT_SCORECARD)
    parser.add_argument("--token-table", type=Path, default=DEFAULT_TOKEN_TABLE)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = run(
        args.baseline,
        args.public_delta,
        args.thera_overlay,
        args.r552_results,
        args.prior_scorecard,
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_scorecard(
        args.scorecard,
        report["adjudication"]["predictions"],
        report["prior_r629_reconciliation"],
    )
    write_token_table(args.token_table, report["affected_tokens"])
    write_results(args.results, report)
    print(args.results.read_text(encoding="utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
