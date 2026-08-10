#!/usr/bin/env python3
"""Audit whether R643's positional scores identify their semantic labels."""
from __future__ import annotations

import csv
import itertools
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r648"
RESULT = ROOT / "analysis" / "r648_ch_role_identifiability_audit_results.txt"
ROLES = ("LIST_HEADER", "TOTAL_OR_SUBTOTAL", "QUANTIFIED_ENTRY_HEAD")
FEATURES = ("doc_initial", "line_initial", "followed_numeric", "late_line")


def scores(c: dict[str, bool]) -> dict[str, int]:
    return {
        "LIST_HEADER": 2 * c["doc_initial"] + c["line_initial"] + (not c["followed_numeric"]),
        "TOTAL_OR_SUBTOTAL": c["line_initial"] + 2 * c["followed_numeric"] + c["late_line"],
        "QUANTIFIED_ENTRY_HEAD": c["line_initial"] + 2 * c["followed_numeric"],
    }


def evaluate() -> dict:
    lattice = []
    for values in itertools.product((False, True), repeat=4):
        c = dict(zip(FEATURES, values, strict=True))
        if c["doc_initial"] and not c["line_initial"]:
            continue
        s = scores(c); top = max(s.values()); winners = [r for r in ROLES if s[r] == top]
        lattice.append({**c, **{f"score_{r.lower()}": s[r] for r in ROLES},
                        "winner_count": len(winners), "winners": winners,
                        "winner_label": "|".join(winners)})
    unique = Counter(r["winners"][0] for r in lattice if r["winner_count"] == 1)
    held = next(r for r in lattice if r["doc_initial"] and r["line_initial"]
                and r["followed_numeric"] and not r["late_line"])
    assertions = {
        "valid_cell_count": len(lattice) == 12,
        "quantified_entry_never_unique": unique["QUANTIFIED_ENTRY_HEAD"] == 0,
        "total_equals_entry_when_not_late": all(r["score_total_or_subtotal"] == r["score_quantified_entry_head"] for r in lattice if not r["late_line"]),
        "total_is_entry_plus_one_when_late": all(r["score_total_or_subtotal"] == r["score_quantified_entry_head"] + 1 for r in lattice if r["late_line"]),
        "heldout_is_three_way_tie": held["winner_count"] == 3,
    }
    if not all(assertions.values()):
        raise AssertionError(assertions)
    return {
        "round": "r648", "status": "SCORED",
        "valid_context_cells": 12,
        "cells_with_unique_top_score": sum(r["winner_count"] == 1 for r in lattice),
        "cells_with_tied_top_score": sum(r["winner_count"] > 1 for r in lattice),
        "unique_winner_counts": {r: unique[r] for r in ROLES},
        "two_way_tie_cells": sum(r["winner_count"] == 2 for r in lattice),
        "three_way_tie_cells": sum(r["winner_count"] == 3 for r in lattice),
        "structural_relations": {
            "total_equals_quantified_when_not_late": True,
            "total_equals_quantified_plus_one_when_late": True,
            "arithmetic_closure_feature_present": False,
            "section_boundary_feature_present": False,
        },
        "r643_heldout_context": {"features": {k: held[k] for k in FEATURES},
                                  "scores": {r: held[f"score_{r.lower()}"] for r in ROLES},
                                  "winners": held["winners"],
                                  "interpretation": "NON_DISCRIMINATING_THREE_WAY_TIE"},
        "r643_verdict_invariance": {"candidate_role_tests": 9,
                                     "promoted_function_candidates": 0,
                                     "changed_by_this_audit": False},
        "verdict": "SEMANTIC_ROLE_LABELS_NOT_IDENTIFIED_BY_POSITIONAL_SCORES",
        "maximum_claim": "R643 is a corrected null screen over overlapping positional profiles; its labels do not independently identify header, total/subtotal, or quantified-entry semantics.",
        "next_method": "Use atomic observable profiles and require arithmetic closure or independently established section structure before semantic operator labels.",
        "assertions": assertions, "lattice": lattice,
    }


def render(d: dict) -> str:
    u = d["unique_winner_counts"]; h = d["r643_heldout_context"]
    return f"""ROUND r648 — R643 ROLE-IDENTIFIABILITY AUDIT
============================================================================

STATUS: {d['status']}

COMPLETE VALID BOOLEAN LATTICE
----------------------------------------------------------------------------
Valid context cells: {d['valid_context_cells']}
Unique top score: {d['cells_with_unique_top_score']}
Tied top score: {d['cells_with_tied_top_score']}
Two-way ties: {d['two_way_tie_cells']}
Three-way ties: {d['three_way_tie_cells']}

UNIQUE-WINNER COUNTS
----------------------------------------------------------------------------
LIST_HEADER: {u['LIST_HEADER']}
TOTAL_OR_SUBTOTAL: {u['TOTAL_OR_SUBTOTAL']}
QUANTIFIED_ENTRY_HEAD: {u['QUANTIFIED_ENTRY_HEAD']}

R643 HELD-OUT CONTEXT
----------------------------------------------------------------------------
Features: {json.dumps(h['features'], sort_keys=True)}
Scores: {json.dumps(h['scores'], sort_keys=True)}
Top roles: {', '.join(h['winners'])}
Interpretation: {h['interpretation']}

ADJUDICATION
----------------------------------------------------------------------------
{d['verdict']}

{d['maximum_claim']}
R643 remains 9 candidate-role tests and zero corrected promotions.

NEXT METHOD
----------------------------------------------------------------------------
{d['next_method']}
"""


def main() -> int:
    d = evaluate(); REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "role_identifiability.json").write_text(json.dumps(d, indent=2) + "\n")
    fields = [*FEATURES, *(f"score_{r.lower()}" for r in ROLES), "winner_count", "winner_label"]
    with (REPORT / "role_lattice.tsv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t", extrasaction="ignore"); w.writeheader(); w.writerows(d["lattice"])
    RESULT.write_text(render(d)); print(render(d)); return 0

if __name__ == "__main__":
    raise SystemExit(main())
