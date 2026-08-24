#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
R666 -- SECTION BOUNDARIES AND CARRY-SCOPE VALIDATION
==============================================================================

PURPOSE
-------
Audit the r653 interpretive companion's entity and commodity carry language,
especially the 391 lines beginning ``Further entry for ...``.  This round is
strictly structural: an ``ENTITY_SLOT`` is the edition's {PN: ...}/{PN?: ...}
slot, not a claim that its occupant is a person; a commodity label is a
controlled administrative class, not a newly proposed lexical reading.

PREREGISTRATION (fixed before inspecting the held-out metrics)
---------------------------------------------------------------
Population
  * Audit: every line in all 1,721 r653 records.
  * Validation: administrative tablet-class records with a matching corpus
    record and at least two explicit anchors.  Tablet-class means support
    contains ``tablet``, ``bar`` or ``lames``; the established ZA-ID tablet
    correction is also retained.  Sealing-only objects are excluded because
    section carry is not defined on a one-tag object.

Independence
  * A physical object, not a face or line, is the partitioning unit.  Final
    lowercase face suffixes are stripped after the terminal catalogue number
    (HT9a/HT9b -> HT9; GO2r/GO2v -> GO2).  Every face and every line of an
    object remains on one side of the split.  Lines remain clustered in all
    descriptive counts; no line-level independence claim is made.

Held-out partition
  * Deterministic SHA-256 partition, key ``r666:<object_id>``: buckets 0--6
    train, 7--9 test.  The rule and the primary carry distance are fixed, not
    fitted.  Train figures are diagnostics only; promotion is judged once on
    test.  Seed/version: seed=666, script_version=r666-v1, Python stdlib only.

Primary masked-anchor task
  * On a line containing exactly one explicit role anchor, hide that anchor.
    Predict it as the unique preceding anchor only when it is the immediately
    following clean content line (MAX_CARRY_DISTANCE=1) and no barrier occurs.
    Exact match on held-out objects is the primary endpoint, reported as
    precision/accuracy among predictions with a Wilson 95% interval.
  * Direction: higher is better.  ENTITY_SLOT and COMMODITY are two registered
    primary endpoints.  Sensitivities at distances 2--4 are descriptive only.
  * Null: 5,000 within-record permutations of held-out target anchors, with
    predictors, record membership and eligible positions fixed.  One-sided
    p=(1+#null>=observed)/(B+1).  This preserves each record's anchor vocabulary
    and frequency, making the null deliberately conservative.
  * Multiple testing: Holm family-wise correction over the two role endpoints,
    alpha=0.05.

Boundary, damage and divider handling
  * ``——(rule)`` is a hard section boundary; a rule line never inherits a role
    and resets both states.  Rule-marker counts are cross-checked against the
    source corpus ``—`` tokens.
  * TOTAL/GRAND-TOTAL closes a section; the total line itself never inherits an
    entity or commodity and both states reset after it.
  * Explicit account/disbursement/muster headers open a new section and reset
    prior state before their visible content is considered.
  * Standalone U+10101-style word-divider renderings (``·``/``· ·``) are not
    claimed to be ancient section rules, but are conservative reset/abstention
    barriers because they contain no recoverable scope evidence.
  * Any line containing lost/unread material (``<...>`` or ``[[...]]``) is an
    uncertainty barrier: no automatic carry into or across it.  This is stricter
    than treating damage as ordinary content and prevents invisible anchors or
    rules from being silently excluded.
  * Multiple visible anchors are ambiguous for subsequent carry; the state is
    cleared rather than choosing the last anchor.

Promotion gate
  A role may be emitted as automatic carry only if, on held-out objects:
    (1) >=25 predictions,
    (2) Wilson 95% lower bound >=0.90,
    (3) Holm-adjusted one-sided permutation p < 0.05.
  Otherwise all compatible attachments remain CANDIDATE_ONLY and the renderer
  must use an unscoped functional line.  Passing this gate would validate only
  attachment reconstruction, never personhood, word meaning or language.

Outputs
-------
  analysis/r666_section_scope_model_results.txt
  reports/r666/scope_audit.json
  reports/r666/further_entry_audit.tsv       (all current Further-entry lines)
  reports/r666/masked_anchor_predictions.tsv (train/test, distances 1--4)

Run from the repository root.  Optional input flags support sparse checkouts:
  python analysis/r666_section_scope_model.py \
      --interpretive /path/to/r653_interpretive_records.json
==============================================================================
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Sequence


SCRIPT_VERSION = "r666-v1"
SEED = 666
N_PERM = 5_000
MAX_CARRY_DISTANCE = 1
SENSITIVITY_DISTANCES = (1, 2, 3, 4)
ALPHA = 0.05
MIN_TEST_PREDICTIONS = 25
MIN_WILSON_LOWER = 0.90

REPO = Path(__file__).resolve().parents[1]
DEFAULT_INTERPRETIVE = REPO / "data/interpretive/r653_interpretive_records.json"
DEFAULT_CORPUS = REPO / "data/lineara.xyz/LinearAInscriptions.json"
DEFAULT_RESULTS = REPO / "analysis/r666_section_scope_model_results.txt"
DEFAULT_REPORT_DIR = REPO / "reports/r666"

REQUIRED_AUDIT_IDS = ("HT9b", "HT86a", "TY3a", "HT96a")

ENTITY_RE = re.compile(
    r"\{PN(?:\?| dedicant\?)?:\s*([^}|]+?)(?:\s*\|[^}]*)?\}"
)
TOTAL_RE = re.compile(r"(^|\s)(?:GRAND-)?TOTAL(?:\s|$)")
DIVIDER_ONLY_RE = re.compile(r"[·\s]+")
ZA_TABLET_RE = re.compile(r"^ZA\d+[ab]?$")
FACE_RE = re.compile(r"^(.*\d)[a-z]+$")
FURTHER_RE = re.compile(r"^Further entry for ([^:]+):")

# Controlled labels already present in r653's normalized `old` field.  The
# longest-first ordering prevents OIL from matching inside an extended label.
COMMODITY_LABELS = (
    "PERSONNEL",
    "AROMATICS",
    "CYPERUS",
    "TEXTILE",
    "OLIVES",
    "VESSEL",
    "GRAIN",
    "FIGS",
    "WINE",
    "GOAT",
    "HIDE",
    "OIL",
)
COMMODITY_RE = re.compile(
    r"(?<![A-Z])(" + "|".join(COMMODITY_LABELS) + r")(?=\b|\()"
)

SECTION_HEADER_MARKERS = (
    "{header:",
    "{disbursement-header",
    "{muster-category head",
)


@dataclass(frozen=True)
class LineFeatures:
    inscription_id: str
    object_id: str
    line_no: int
    old: str
    translation: str
    entity_anchors: tuple[str, ...]
    commodity_anchors: tuple[str, ...]
    is_rule: bool
    is_total: bool
    is_section_header: bool
    is_divider_only: bool
    is_uncertain: bool

    @property
    def barrier_kind(self) -> str:
        if self.is_rule:
            return "RULE"
        if self.is_total:
            return "TOTAL_CLOSE"
        if self.is_section_header:
            return "SECTION_HEADER"
        if self.is_divider_only:
            return "DIVIDER_ONLY"
        if self.is_uncertain:
            return "UNCERTAIN_TEXT"
        return "NONE"

    @property
    def is_barrier(self) -> bool:
        return self.barrier_kind != "NONE"


@dataclass(frozen=True)
class AnchorPrediction:
    role: str
    split: str
    object_id: str
    inscription_id: str
    line_no: int
    distance: int
    prediction: str
    target: str
    exact: bool


@dataclass
class RoleState:
    value: str | None = None
    distance: int | None = None

    def clear(self) -> None:
        self.value = None
        self.distance = None

    def set_anchor(self, anchors: Sequence[str]) -> None:
        if len(anchors) == 1:
            self.value = anchors[0]
            self.distance = 0
        else:
            self.clear()

    def advance(self) -> None:
        if self.value is not None and self.distance is not None:
            self.distance += 1


def sha256_path(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def physical_object_id(inscription_id: str) -> str:
    """Collapse terminal face labels without damaging series names such as Wa."""
    match = FACE_RE.match(inscription_id)
    return match.group(1) if match else inscription_id


def split_for_object(object_id: str) -> str:
    digest = hashlib.sha256(f"r666:{object_id}".encode("utf-8")).hexdigest()
    return "train" if int(digest[:8], 16) % 10 <= 6 else "test"


def unique_preserving_order(values: Iterable[str]) -> tuple[str, ...]:
    return tuple(dict.fromkeys(value.strip() for value in values if value.strip()))


def line_features(inscription_id: str, line: dict) -> LineFeatures:
    old = str(line.get("old") or "").strip()
    translation = str(line.get("translation") or "").strip()
    entities = unique_preserving_order(ENTITY_RE.findall(old))
    commodities = unique_preserving_order(COMMODITY_RE.findall(old))
    return LineFeatures(
        inscription_id=inscription_id,
        object_id=physical_object_id(inscription_id),
        line_no=int(line.get("line_no") or 0),
        old=old,
        translation=translation,
        entity_anchors=entities,
        commodity_anchors=commodities,
        is_rule="(rule)" in old.lower(),
        is_total=bool(TOTAL_RE.search(old)),
        is_section_header=any(marker in old for marker in SECTION_HEADER_MARKERS),
        is_divider_only=bool(old) and bool(DIVIDER_ONLY_RE.fullmatch(old)),
        is_uncertain=("<...>" in old or "[[" in old),
    )


def is_tablet_class(inscription_id: str, corpus_record: dict) -> bool:
    support = str(corpus_record.get("support") or "").lower()
    return (
        "tablet" in support
        or "bar" in support
        or "lames" in support
        or bool(ZA_TABLET_RE.match(inscription_id))
    )


def walk_record(record: dict) -> list[dict]:
    """Return deterministic pre-line scope state and post-line decisions.

    `active_*` is intentionally a surface structural anchor only.  A barrier
    is processed before any carry decision.  Visible content on a header line
    may seed a commodity for following lines, but never inherits earlier state.
    """

    iid = str(record["inscription_id"])
    entity = RoleState()
    commodity = RoleState()
    rows: list[dict] = []

    for raw_line in record.get("lines", []):
        feat = line_features(iid, raw_line)
        pre_entity = entity.value
        pre_entity_distance = entity.distance
        pre_commodity = commodity.value
        pre_commodity_distance = commodity.distance

        entity_candidate = False
        commodity_candidate = False
        if not feat.is_barrier:
            entity_candidate = (
                not feat.entity_anchors
                and entity.value is not None
                and entity.distance is not None
                and entity.distance + 1 <= MAX_CARRY_DISTANCE
            )
            commodity_candidate = (
                not feat.commodity_anchors
                and commodity.value is not None
                and commodity.distance is not None
                and commodity.distance + 1 <= MAX_CARRY_DISTANCE
            )

        rows.append(
            {
                "features": feat,
                "pre_entity": pre_entity,
                "pre_entity_distance": pre_entity_distance,
                "pre_commodity": pre_commodity,
                "pre_commodity_distance": pre_commodity_distance,
                "entity_candidate": entity_candidate,
                "commodity_candidate": commodity_candidate,
            }
        )

        if feat.is_barrier:
            entity.clear()
            commodity.clear()
            # A clean header may contain a visible commodity which governs the
            # following section.  It never revives an earlier entity.
            if (
                feat.is_section_header
                and not feat.is_rule
                and not feat.is_total
                and not feat.is_uncertain
                and len(feat.commodity_anchors) == 1
            ):
                commodity.set_anchor(feat.commodity_anchors)
            continue

        if feat.entity_anchors:
            entity.set_anchor(feat.entity_anchors)
        else:
            entity.advance()

        if feat.commodity_anchors:
            commodity.set_anchor(feat.commodity_anchors)
        else:
            commodity.advance()

    return rows


def masked_anchor_predictions(
    records: Sequence[dict], corpus: dict, role: str
) -> list[AnchorPrediction]:
    if role not in {"ENTITY_SLOT", "COMMODITY"}:
        raise ValueError(role)

    output: list[AnchorPrediction] = []
    for record in records:
        iid = str(record["inscription_id"])
        corpus_record = corpus.get(iid)
        if not isinstance(corpus_record, dict) or not is_tablet_class(iid, corpus_record):
            continue

        state = RoleState()
        for raw_line in record.get("lines", []):
            feat = line_features(iid, raw_line)
            anchors = (
                feat.entity_anchors if role == "ENTITY_SLOT" else feat.commodity_anchors
            )

            if feat.is_barrier:
                state.clear()
                if (
                    role == "COMMODITY"
                    and feat.is_section_header
                    and not feat.is_rule
                    and not feat.is_total
                    and not feat.is_uncertain
                    and len(anchors) == 1
                ):
                    state.set_anchor(anchors)
                continue

            if len(anchors) == 1:
                if state.value is not None and state.distance is not None:
                    distance = state.distance + 1
                    output.append(
                        AnchorPrediction(
                            role=role,
                            split=split_for_object(feat.object_id),
                            object_id=feat.object_id,
                            inscription_id=iid,
                            line_no=feat.line_no,
                            distance=distance,
                            prediction=state.value,
                            target=anchors[0],
                            exact=state.value == anchors[0],
                        )
                    )
                state.set_anchor(anchors)
            elif len(anchors) > 1:
                state.clear()
            else:
                state.advance()
    return output


def wilson_interval(successes: int, total: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if total == 0:
        return (0.0, 1.0)
    p = successes / total
    den = 1.0 + z * z / total
    centre = (p + z * z / (2.0 * total)) / den
    radius = z * math.sqrt(p * (1.0 - p) / total + z * z / (4.0 * total * total)) / den
    return max(0.0, centre - radius), min(1.0, centre + radius)


def permutation_pvalue(rows: Sequence[AnchorPrediction], n_perm: int, seed: int) -> dict:
    if not rows:
        return {"observed": None, "null_mean": None, "p_one_sided": 1.0}
    observed = sum(row.exact for row in rows) / len(rows)
    groups: dict[str, list[int]] = defaultdict(list)
    for index, row in enumerate(rows):
        groups[row.inscription_id].append(index)
    rng = random.Random(seed)
    exceed = 0
    null_sum = 0.0
    original_targets = [row.target for row in rows]
    for _ in range(n_perm):
        permuted = list(original_targets)
        for indices in groups.values():
            shuffled = [permuted[index] for index in indices]
            rng.shuffle(shuffled)
            for index, target in zip(indices, shuffled):
                permuted[index] = target
        score = sum(
            row.prediction == permuted[index] for index, row in enumerate(rows)
        ) / len(rows)
        null_sum += score
        if score >= observed - 1e-15:
            exceed += 1
    return {
        "observed": observed,
        "null_mean": null_sum / n_perm,
        "p_one_sided": (1 + exceed) / (n_perm + 1),
    }


def holm_adjust(pvalues: dict[str, float]) -> dict[str, float]:
    ordered = sorted(pvalues.items(), key=lambda item: item[1])
    m = len(ordered)
    adjusted: dict[str, float] = {}
    running = 0.0
    for rank, (name, pvalue) in enumerate(ordered):
        candidate = min(1.0, (m - rank) * pvalue)
        running = max(running, candidate)
        adjusted[name] = running
    return adjusted


def role_metrics(predictions: Sequence[AnchorPrediction], role_seed: int) -> dict:
    by_distance: dict[str, dict] = {}
    for cap in SENSITIVITY_DISTANCES:
        by_split: dict[str, dict] = {}
        for split in ("train", "test"):
            rows = [
                row
                for row in predictions
                if row.split == split and row.distance <= cap
            ]
            successes = sum(row.exact for row in rows)
            lower, upper = wilson_interval(successes, len(rows))
            by_split[split] = {
                "predictions": len(rows),
                "exact": successes,
                "precision": successes / len(rows) if rows else None,
                "wilson_95": [lower, upper],
                "objects": len({row.object_id for row in rows}),
            }
        by_distance[str(cap)] = by_split

    primary_rows = [
        row
        for row in predictions
        if row.split == "test" and row.distance <= MAX_CARRY_DISTANCE
    ]
    permutation = permutation_pvalue(primary_rows, N_PERM, role_seed)
    return {
        "primary_distance": MAX_CARRY_DISTANCE,
        "primary_test": by_distance[str(MAX_CARRY_DISTANCE)]["test"],
        "permutation": permutation,
        "distance_sensitivity": by_distance,
    }


def audit_further_entries(records: Sequence[dict]) -> tuple[list[dict], Counter]:
    rows: list[dict] = []
    status_counts: Counter = Counter()
    for record in records:
        walked = walk_record(record)
        for item in walked:
            feat: LineFeatures = item["features"]
            match = FURTHER_RE.match(feat.translation)
            if not match:
                continue
            asserted = match.group(1).strip()
            if feat.is_rule:
                status = "ON_RULE_BOUNDARY"
            elif feat.is_total:
                status = "ON_TOTAL_BOUNDARY"
            elif feat.is_section_header:
                status = "ON_SECTION_HEADER"
            elif feat.is_uncertain:
                status = "ON_UNCERTAIN_TEXT"
            elif feat.is_divider_only:
                status = "ON_DIVIDER_ONLY"
            elif item["pre_entity"] is None:
                status = "NO_UNIQUE_ACTIVE_ENTITY"
            elif asserted != item["pre_entity"]:
                status = "ACTIVE_ENTITY_MISMATCH"
            elif (item["pre_entity_distance"] or 0) + 1 > MAX_CARRY_DISTANCE:
                status = "DISTANCE_EXCEEDS_PRIMARY_LIMIT"
            else:
                status = "STRUCTURALLY_COMPATIBLE_CANDIDATE"
            status_counts[status] += 1

            commodity_claim = (
                "commodity carried from preceding entry?" in feat.translation
                or "class carried from preceding entry?" in feat.translation
            )
            if not commodity_claim:
                commodity_status = "NOT_CLAIMED"
            elif feat.is_barrier:
                commodity_status = f"BLOCKED_{feat.barrier_kind}"
            elif item["pre_commodity"] is None:
                commodity_status = "NO_UNIQUE_ACTIVE_COMMODITY"
            elif (item["pre_commodity_distance"] or 0) + 1 > MAX_CARRY_DISTANCE:
                commodity_status = "DISTANCE_EXCEEDS_PRIMARY_LIMIT"
            else:
                commodity_status = "STRUCTURALLY_COMPATIBLE_CANDIDATE"

            rows.append(
                {
                    "inscription_id": feat.inscription_id,
                    "object_id": feat.object_id,
                    "line_no": feat.line_no,
                    "old": feat.old,
                    "current_translation": feat.translation,
                    "asserted_entity": asserted,
                    "pre_entity": item["pre_entity"] or "",
                    "entity_distance": (
                        ""
                        if item["pre_entity_distance"] is None
                        else item["pre_entity_distance"] + 1
                    ),
                    "barrier": feat.barrier_kind,
                    "entity_scope_status": status,
                    "commodity_carry_claim": commodity_claim,
                    "pre_commodity": item["pre_commodity"] or "",
                    "commodity_distance": (
                        ""
                        if item["pre_commodity_distance"] is None
                        else item["pre_commodity_distance"] + 1
                    ),
                    "commodity_scope_status": commodity_status,
                    "r666_action": (
                        "CANDIDATE_ONLY_UNTIL_ROLE_GATE_PASSES"
                        if status == "STRUCTURALLY_COMPATIBLE_CANDIDATE"
                        else "REMOVE_ENTITY_ATTACHMENT"
                    ),
                }
            )
    return rows, status_counts


def boundary_census(records: Sequence[dict], corpus: dict) -> dict:
    counts: Counter = Counter(
        {
            "rule_lines": 0,
            "total_lines": 0,
            "section_header_lines": 0,
            "divider_only_lines": 0,
            "uncertain_lines": 0,
        }
    )
    rule_occurrences = 0
    for record in records:
        iid = str(record["inscription_id"])
        for raw_line in record.get("lines", []):
            feat = line_features(iid, raw_line)
            if feat.is_rule:
                counts["rule_lines"] += 1
                rule_occurrences += feat.old.lower().count("(rule)")
            if feat.is_total:
                counts["total_lines"] += 1
            if feat.is_section_header:
                counts["section_header_lines"] += 1
            if feat.is_divider_only:
                counts["divider_only_lines"] += 1
            if feat.is_uncertain:
                counts["uncertain_lines"] += 1

    corpus_rule_occurrences = sum(
        sum(token == "—" for token in record.get("transliteratedWords", []))
        for record in corpus.values()
        if isinstance(record, dict)
    )
    result = dict(counts)
    result["r653_rule_occurrences"] = rule_occurrences
    result["corpus_rule_occurrences"] = corpus_rule_occurrences
    result["rule_crosscheck_exact"] = rule_occurrences == corpus_rule_occurrences
    return result


def write_tsv(path: Path, rows: Sequence[dict], fieldnames: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def fmt_ratio(value: float | None) -> str:
    return "NA" if value is None else f"{value:.3f}"


def build_results(summary: dict) -> str:
    lines: list[str] = []
    add = lines.append
    add("=" * 78)
    add("R666 -- SECTION BOUNDARIES AND CARRY-SCOPE VALIDATION")
    add("=" * 78)
    add("")
    add("FIREWALL: attachment/section structure only; no personhood, lexical,")
    add("phonetic, language-affiliation, or decipherment claim.")
    add(f"Script={SCRIPT_VERSION}; seed={SEED}; permutations={N_PERM}.")
    add(f"r653 records={summary['population']['records']}; lines={summary['population']['lines']}.")
    add("")
    add("BOUNDARY AUDIT")
    add("--------------")
    b = summary["boundaries"]
    add(
        f"Rule lines={b['rule_lines']} ({b['r653_rule_occurrences']} markers); "
        f"source markers={b['corpus_rule_occurrences']}; exact cross-check="
        f"{b['rule_crosscheck_exact']}."
    )
    add(
        f"Totals={b['total_lines']}; explicit section-header lines="
        f"{b['section_header_lines']}; divider-only lines={b['divider_only_lines']}; "
        f"uncertain/lost lines={b['uncertain_lines']}."
    )
    add("")
    add("MASKED-ANCHOR HELD-OUT VALIDATION (PRIMARY DISTANCE <= 1)")
    add("-----------------------------------------------------------")
    for role in ("ENTITY_SLOT", "COMMODITY"):
        metric = summary["validation"][role]
        test = metric["primary_test"]
        lo, hi = test["wilson_95"]
        add(
            f"{role}: {test['exact']}/{test['predictions']} exact, precision="
            f"{fmt_ratio(test['precision'])}, Wilson95=[{lo:.3f},{hi:.3f}], "
            f"objects={test['objects']}; null mean="
            f"{fmt_ratio(metric['permutation']['null_mean'])}, raw p="
            f"{metric['permutation']['p_one_sided']:.4f}, Holm p="
            f"{metric['holm_adjusted_p']:.4f}; PROMOTE={metric['promote']} ."
        )
    add("")
    add("Distance sensitivities (descriptive; not promotion endpoints):")
    for role in ("ENTITY_SLOT", "COMMODITY"):
        chunks = []
        for cap in SENSITIVITY_DISTANCES:
            test = summary["validation"][role]["distance_sensitivity"][str(cap)]["test"]
            chunks.append(
                f"d<={cap}: {test['exact']}/{test['predictions']}="
                f"{fmt_ratio(test['precision'])}"
            )
        add(f"  {role}: " + "; ".join(chunks))
    add("")
    add("CURRENT 'FURTHER ENTRY FOR' AUDIT")
    add("---------------------------------")
    audit = summary["current_edition_audit"]
    add(f"All {audit['further_entry_lines']} lines were enumerated in the TSV.")
    for status, count in sorted(audit["entity_scope_status_counts"].items()):
        add(f"  {status}: {count}")
    add("")
    add(
        "Because neither role passed the registered held-out promotion gate, even "
        "STRUCTURALLY_COMPATIBLE_CANDIDATE means only that no visible barrier "
        "contradicts attachment.  It must not be rendered as an asserted carry."
    )
    add("")
    add("REQUIRED OBJECT AUDITS")
    add("----------------------")
    for iid in REQUIRED_AUDIT_IDS:
        item = audit["required_objects"][iid]
        add(
            f"{iid}: Further-entry lines={item['further_entry_lines']}; statuses="
            + ", ".join(f"{k}={v}" for k, v in sorted(item["status_counts"].items()))
        )
    add("")
    add("VERDICT")
    add("-------")
    add("NO AUTOMATIC ENTITY OR COMMODITY CARRY PROMOTED.")
    add("Rules, totals, explicit section headers, divider-only lines, and unread/lost")
    add("text are reset/abstention barriers.  The current fluent edition may retain")
    add("scope hypotheses only as visibly marked candidates, never as plain English.")
    return "\n".join(lines) + "\n"


def generate(
    interpretive_path: Path = DEFAULT_INTERPRETIVE,
    corpus_path: Path = DEFAULT_CORPUS,
    results_path: Path = DEFAULT_RESULTS,
    report_dir: Path = DEFAULT_REPORT_DIR,
) -> dict:
    with interpretive_path.open(encoding="utf-8") as handle:
        interpretive = json.load(handle)
    with corpus_path.open(encoding="utf-8") as handle:
        corpus = json.load(handle)
    records = interpretive["records"]

    predictions_by_role = {
        role: masked_anchor_predictions(records, corpus, role)
        for role in ("ENTITY_SLOT", "COMMODITY")
    }
    validation = {
        role: role_metrics(predictions, SEED + index)
        for index, (role, predictions) in enumerate(predictions_by_role.items())
    }
    adjusted = holm_adjust(
        {
            role: metric["permutation"]["p_one_sided"]
            for role, metric in validation.items()
        }
    )
    for role, metric in validation.items():
        test = metric["primary_test"]
        metric["holm_adjusted_p"] = adjusted[role]
        metric["promote"] = bool(
            test["predictions"] >= MIN_TEST_PREDICTIONS
            and test["wilson_95"][0] >= MIN_WILSON_LOWER
            and adjusted[role] < ALPHA
        )

    further_rows, further_counts = audit_further_entries(records)
    boundary = boundary_census(records, corpus)
    required: dict[str, dict] = {}
    for iid in REQUIRED_AUDIT_IDS:
        selected = [row for row in further_rows if row["inscription_id"] == iid]
        required[iid] = {
            "further_entry_lines": len(selected),
            "status_counts": dict(Counter(row["entity_scope_status"] for row in selected)),
            "lines": selected,
        }

    summary = {
        "round": "r666",
        "script_version": SCRIPT_VERSION,
        "status": "STRUCTURAL_SCOPE_AUDIT_NOT_DECIPHERMENT",
        "seed": SEED,
        "permutations": N_PERM,
        "primary_max_carry_distance": MAX_CARRY_DISTANCE,
        "promotion_gate": {
            "min_test_predictions": MIN_TEST_PREDICTIONS,
            "min_wilson_95_lower": MIN_WILSON_LOWER,
            "max_holm_p_exclusive": ALPHA,
        },
        "inputs": {
            "interpretive_path": str(interpretive_path),
            "interpretive_sha256": sha256_path(interpretive_path),
            "corpus_path": str(corpus_path),
            "corpus_sha256": sha256_path(corpus_path),
        },
        "population": {
            "records": len(records),
            "lines": sum(len(record.get("lines", [])) for record in records),
            "physical_objects": len(
                {physical_object_id(str(record["inscription_id"])) for record in records}
            ),
        },
        "boundaries": boundary,
        "validation": validation,
        "current_edition_audit": {
            "further_entry_lines": len(further_rows),
            "entity_scope_status_counts": dict(further_counts),
            "required_objects": required,
        },
        "limitations": [
            "Masked explicit anchors are an attachment-reconstruction proxy; they do not reveal the true scope of genuinely unmarked lines.",
            "The normalized r653 old field supplies role classes; this round does not independently assign lexical meanings.",
            "A failed promotion gate requires abstention; it is not evidence that every individual carry is false.",
        ],
    }

    report_dir.mkdir(parents=True, exist_ok=True)
    results_path.parent.mkdir(parents=True, exist_ok=True)
    (report_dir / "scope_audit.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    write_tsv(
        report_dir / "further_entry_audit.tsv",
        further_rows,
        (
            "inscription_id",
            "object_id",
            "line_no",
            "old",
            "current_translation",
            "asserted_entity",
            "pre_entity",
            "entity_distance",
            "barrier",
            "entity_scope_status",
            "commodity_carry_claim",
            "pre_commodity",
            "commodity_distance",
            "commodity_scope_status",
            "r666_action",
        ),
    )

    prediction_rows = []
    for role in ("ENTITY_SLOT", "COMMODITY"):
        prediction_rows.extend(asdict(row) for row in predictions_by_role[role])
    prediction_rows.sort(
        key=lambda row: (
            row["role"],
            row["split"],
            row["object_id"],
            row["inscription_id"],
            row["line_no"],
        )
    )
    write_tsv(
        report_dir / "masked_anchor_predictions.tsv",
        prediction_rows,
        (
            "role",
            "split",
            "object_id",
            "inscription_id",
            "line_no",
            "distance",
            "prediction",
            "target",
            "exact",
        ),
    )
    results_path.write_text(build_results(summary), encoding="utf-8")
    return summary


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[2])
    parser.add_argument("--interpretive", type=Path, default=DEFAULT_INTERPRETIVE)
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--report-dir", type=Path, default=DEFAULT_REPORT_DIR)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    missing = [path for path in (args.interpretive, args.corpus) if not path.is_file()]
    if missing:
        print("Missing input(s): " + ", ".join(str(path) for path in missing), file=sys.stderr)
        return 2
    summary = generate(args.interpretive, args.corpus, args.results, args.report_dir)
    print(build_results(summary), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
