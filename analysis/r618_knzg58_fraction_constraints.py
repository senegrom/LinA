#!/usr/bin/env python3
"""R618: formal constraint analysis of the KN Zg 58 fraction sequence.

The preliminary publication states that six distinct fraction signs occur on
face delta, but it does not publish the six sign identities, a direction of
value ordering, or absolute values.  This script encodes that evidence exactly
and measures what follows.  It also provides a reusable solver for a future
fully published sequence without baking speculative values into the corpus.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from typing import Iterable, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONSTRAINTS = ROOT / "data/intake/anetaki_constraints.json"
DEFAULT_SEQUENCE = ROOT / "data/intake/knzg58_fraction_sequence.tsv"
DEFAULT_ANCHORS = ROOT / "data/intake/fraction_anchors.tsv"
DEFAULT_RESULTS = ROOT / "analysis/r618_knzg58_fraction_constraints_results.txt"
DEFAULT_JSON = ROOT / "reports/r618_knzg58_fraction_constraints.json"


class FractionConstraintError(ValueError):
    """Raised when a supplied constraint system is internally inconsistent."""


def reduced_fraction_grid(max_denominator: int = 16) -> tuple[Fraction, ...]:
    """Return all reduced fractions strictly between zero and one."""

    if max_denominator < 2:
        raise ValueError("max_denominator must be at least 2")
    values = {
        Fraction(numerator, denominator)
        for denominator in range(2, max_denominator + 1)
        for numerator in range(1, denominator)
    }
    return tuple(sorted(values))


def _transitive_closure(signs: Sequence[str], relations: Iterable[tuple[str, str]]) -> dict[str, set[str]]:
    after: dict[str, set[str]] = {sign: set() for sign in signs}
    for left, right in relations:
        if left not in after or right not in after:
            raise FractionConstraintError(f"relation {left!r} < {right!r} names an unknown sign")
        if left == right:
            raise FractionConstraintError(f"self-inequality {left!r} < {right!r}")
        after[left].add(right)
    changed = True
    while changed:
        changed = False
        for sign in signs:
            expanded = set(after[sign])
            for child in tuple(after[sign]):
                expanded.update(after[child])
            if expanded != after[sign]:
                after[sign] = expanded
                changed = True
    if any(sign in after[sign] for sign in signs):
        raise FractionConstraintError("inequality cycle detected")
    return after


def count_linear_extensions(signs: Sequence[str], relations: Iterable[tuple[str, str]]) -> int:
    """Count total orders consistent with ``left < right`` relations."""

    signs = tuple(signs)
    if len(set(signs)) != len(signs):
        raise FractionConstraintError("duplicate sign identifiers")
    closure = _transitive_closure(signs, relations)
    predecessors: dict[str, set[str]] = {sign: set() for sign in signs}
    for left, rights in closure.items():
        for right in rights:
            predecessors[right].add(left)
    index = {sign: i for i, sign in enumerate(signs)}
    memo: dict[int, int] = {0: 1}
    for mask in range(1 << len(signs)):
        if mask not in memo:
            continue
        ways = memo[mask]
        for sign in signs:
            bit = 1 << index[sign]
            if mask & bit:
                continue
            required = sum(1 << index[item] for item in predecessors[sign])
            if required & ~mask:
                continue
            memo[mask | bit] = memo.get(mask | bit, 0) + ways
    return memo.get((1 << len(signs)) - 1, 0)


def count_injective_grid_assignments(
    signs: Sequence[str],
    relations: Iterable[tuple[str, str]],
    grid: Sequence[Fraction],
    anchors: Mapping[str, Fraction] | None = None,
) -> int:
    """Count injective assignments on a finite grid satisfying inequalities.

    This is an audit/witness count, not a claim that the Aegean system used the
    selected denominator cap.  It is feasible for the six-sign KN Zg 58 case.
    """

    signs = tuple(signs)
    anchors = dict(anchors or {})
    unknown_anchors = set(anchors).difference(signs)
    if unknown_anchors:
        raise FractionConstraintError(f"anchors name unknown signs: {sorted(unknown_anchors)}")
    if len(set(anchors.values())) != len(anchors):
        raise FractionConstraintError("distinct signs cannot share an anchored value")
    closure = _transitive_closure(signs, relations)
    grid = tuple(sorted(set(grid)))
    if any(value not in grid for value in anchors.values()):
        raise FractionConstraintError("an anchored value is outside the candidate grid")

    order = sorted(signs, key=lambda sign: (-len(closure[sign]), sign))
    assigned: dict[str, Fraction] = {}
    used: set[Fraction] = set()
    total = 0

    def valid(sign: str, value: Fraction) -> bool:
        for other, other_value in assigned.items():
            if other in closure[sign] and not value < other_value:
                return False
            if sign in closure[other] and not other_value < value:
                return False
        return True

    def visit(position: int) -> None:
        nonlocal total
        if position == len(order):
            total += 1
            return
        sign = order[position]
        candidates = (anchors[sign],) if sign in anchors else grid
        for value in candidates:
            if value in used or not valid(sign, value):
                continue
            assigned[sign] = value
            used.add(value)
            visit(position + 1)
            used.remove(value)
            del assigned[sign]

    visit(0)
    return total


def load_sequence(path: Path) -> tuple[list[str], list[tuple[str, str]], dict[str, Fraction], list[str]]:
    """Load a future sign-level sequence; blank/unknown rows stay unresolved."""

    if not path.exists():
        return [], [], {}, [f"sequence file absent: {path}"]
    rows: list[dict[str, str]] = []
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        required = {"slot", "sign_id", "relation_to_next", "exact_value"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise FractionConstraintError(f"{path} needs columns {sorted(required)}")
        rows = [{key: (value or "").strip() for key, value in row.items()} for row in reader]

    signs: list[str] = []
    notes: list[str] = []
    for row in rows:
        sign = row["sign_id"]
        if not sign or sign in {"?", "UNKNOWN", "UNPUBLISHED"}:
            notes.append(f"slot {row['slot']}: sign identity unpublished")
            continue
        signs.append(sign)
    if len(signs) != len(rows):
        return [], [], {}, notes
    if len(set(signs)) != len(signs):
        raise FractionConstraintError("published sequence marks signs distinct but sign_id column repeats")

    relations: list[tuple[str, str]] = []
    anchors: dict[str, Fraction] = {}
    for index, row in enumerate(rows):
        exact = row["exact_value"]
        if exact:
            anchors[signs[index]] = Fraction(exact)
        if index == len(rows) - 1:
            continue
        relation = row["relation_to_next"]
        if relation == "<":
            relations.append((signs[index], signs[index + 1]))
        elif relation == ">":
            relations.append((signs[index + 1], signs[index]))
        elif relation in {"", "?", "UNKNOWN", "UNPUBLISHED"}:
            notes.append(f"slots {row['slot']}-{rows[index + 1]['slot']}: value relation unpublished")
        elif relation == "=":
            raise FractionConstraintError("six signs are published as distinct; equality is inadmissible")
        else:
            raise FractionConstraintError(f"unknown relation {relation!r}")
    return signs, relations, anchors, notes


def load_anchors(path: Path) -> dict[str, Fraction]:
    if not path.exists():
        return {}
    result: dict[str, Fraction] = {}
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if not reader.fieldnames or not {"sign_id", "value", "status"}.issubset(reader.fieldnames):
            raise FractionConstraintError(f"{path} has an invalid header")
        for row in reader:
            if (row.get("status") or "").strip().lower() not in {"robust", "secure", "firm"}:
                continue
            sign = (row.get("sign_id") or "").strip()
            value = (row.get("value") or "").strip()
            if sign and value:
                result[sign] = Fraction(value)
    return result


def analyse(
    constraints_path: Path,
    sequence_path: Path,
    anchors_path: Path,
    max_denominator: int,
) -> dict[str, object]:
    constraints = json.loads(constraints_path.read_text(encoding="utf-8"))
    published = constraints["documents"]["KNZg58"]["fraction_sequence"]
    published_count = int(published["count"])
    signs, relations, row_anchors, notes = load_sequence(sequence_path)
    external_anchors = load_anchors(anchors_path)

    result: dict[str, object] = {
        "published_fraction_sign_count": published_count,
        "published_distinct": bool(published.get("distinct")),
        "published_sign_ids": list(published.get("published_sign_ids", [])),
        "published_explicit_inequalities": list(published.get("published_explicit_inequalities", [])),
        "absolute_values_published": bool(published.get("absolute_values_published")),
        "sequence_signs_loaded": signs,
        "relations_loaded": [list(item) for item in relations],
        "sequence_anchors_loaded": {key: str(value) for key, value in row_anchors.items()},
        "external_robust_anchors": {key: str(value) for key, value in external_anchors.items()},
        "notes": notes,
        "grid_max_denominator": max_denominator,
    }

    if not signs:
        anonymous_orders = math.factorial(published_count)
        grid = reduced_fraction_grid(max_denominator)
        result.update(
            {
                "identified": False,
                "relative_rank_assignments": anonymous_orders,
                "grid_fraction_count": len(grid),
                "injective_grid_assignments": math.perm(len(grid), published_count),
                "conclusion": (
                    "NON-IDENTIFIABLE: six distinct fraction signs are published, but their identities and "
                    "value relations are not. All 6! relative rank assignments remain possible; the secure "
                    "J=1/2 anchor cannot constrain an anonymous sequence."
                ),
            }
        )
        return result

    all_anchors = {key: value for key, value in external_anchors.items() if key in signs}
    all_anchors.update(row_anchors)
    grid = reduced_fraction_grid(max_denominator)
    result.update(
        {
            "identified": True,
            "relative_rank_assignments": count_linear_extensions(signs, relations),
            "grid_fraction_count": len(grid),
            "injective_grid_assignments": count_injective_grid_assignments(
                signs, relations, grid, all_anchors
            ),
            "conclusion": "Constraint system evaluated; values are promoted only if the surviving assignment set is unique.",
        }
    )
    return result


def write_outputs(result: Mapping[str, object], results_path: Path, json_path: Path) -> None:
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "=" * 78,
        "R618 -- KN Zg 58 FRACTION-CONSTRAINT SYSTEM",
        "=" * 78,
        "",
        f"Published distinct fraction signs: {result['published_fraction_sign_count']}",
        f"Published sign identities: {result['published_sign_ids'] or 'none'}",
        f"Published explicit inequalities: {result['published_explicit_inequalities'] or 'none'}",
        f"Absolute values published: {result['absolute_values_published']}",
        f"Loaded sign-level sequence: {result['sequence_signs_loaded'] or 'none'}",
        f"Relative rank assignments remaining: {result['relative_rank_assignments']}",
        f"Finite-grid witness fractions (denominator <= {result['grid_max_denominator']}): {result['grid_fraction_count']}",
        f"Injective finite-grid assignments remaining: {result['injective_grid_assignments']}",
        "",
        "ROBUST ANCHORS",
    ]
    anchors = result.get("external_robust_anchors", {})
    if anchors:
        for sign, value in sorted(dict(anchors).items()):
            lines.append(f"  {sign} = {value}")
    else:
        lines.append("  none")
    lines.extend(
        [
            "",
            "VERDICT",
            f"  {result['conclusion']}",
            "",
            "The finite denominator grid is an audit witness only. It is not an assertion",
            "about the historical metrology. The script is ready to consume the exact six",
            "sign IDs and explicit ordering/restoration constraints when the full edition is",
            "published; until then it refuses to infer values from spatial order alone.",
            "",
            "END R618",
        ]
    )
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--constraints", type=Path, default=DEFAULT_CONSTRAINTS)
    parser.add_argument("--sequence", type=Path, default=DEFAULT_SEQUENCE)
    parser.add_argument("--anchors", type=Path, default=DEFAULT_ANCHORS)
    parser.add_argument("--max-denominator", type=int, default=16)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--json", type=Path, default=DEFAULT_JSON)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = analyse(args.constraints, args.sequence, args.anchors, args.max_denominator)
    write_outputs(result, args.results, args.json)
    print(args.results.read_text(encoding="utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
