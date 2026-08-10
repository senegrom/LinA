#!/usr/bin/env python3
"""Recalculate Davis 2024 pair-overlap tests and limit their inference."""
from __future__ import annotations
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data/cross_script/davis_2024_syllabotactic_results.tsv"
REPORT = ROOT / "reports/r651"
RESULT = ROOT / "analysis/r651_davis_syllabotactic_inference_audit_results.txt"


def read_rows() -> list[dict]:
    with INPUT.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for r in rows:
        for k in ("target_pairs", "observed", "benchmark_pair_types"):
            r[k] = int(r[k]) if r[k] else None
        for k in ("null_mean", "null_sd", "published_z", "published_tail_p"):
            r[k] = float(r[k])
        r["recalculated_z"] = (r["observed"] - r["null_mean"]) / r["null_sd"]
        r["z_rounds_to_published"] = round(r["recalculated_z"], 2) == round(r["published_z"], 2)
        if r["benchmark_pair_types"] is not None:
            r["density_expectation"] = r["target_pairs"] * r["benchmark_pair_types"] / 441
            r["density_minus_null_mean"] = r["density_expectation"] - r["null_mean"]
    return rows


def evaluate(rows: list[dict]) -> dict:
    if not all(r["z_rounds_to_published"] for r in rows):
        raise AssertionError("published z-score drift")
    primary = next(r for r in rows if r["comparison"] == "Cretan_Hieroglyphic_vs_Linear_A")
    typo = {
        "printed_value": "21/60", "correct_value": "32/60",
        "verdict": "PRINTED_21_OVER_60_IS_A_TYPO_FOR_32_OVER_60",
        "reason": "Tables 8.19 and 8.23, the z-score, empirical threshold and summary require 32/60.",
    }
    missing = [
        "DEGREE_PRESERVING_MAPPING_NULL", "MATERIAL_STRATIFIED_TARGET",
        "LEAVE_ONE_SIGN_OUT_MAPPING_PREDICTION", "LEAVE_ONE_DOCUMENT_OR_SITE_OUT_TRANSFER",
        "SHARED_SCRIPT_DIFFERENT_LANGUAGE_CONTROL",
    ]
    return {
        "round": "r651", "status": "SCORED_METHOD_AUDIT",
        "source": {"work": "Brent Davis, Investigations into the Language(s) Behind Cretan Hieroglyphic and Linear A, in Cretan Hieroglyphic (2024)", "doi": "10.1017/9781009490122.010", "pages": "165-190"},
        "published_results": rows, "primary_result": primary,
        "typographical_audit": typo,
        "benchmark_graph_density": {
            r["comparison"]: {"pair_types": r["benchmark_pair_types"], "simple_density_expectation": r.get("density_expectation"), "permutation_mean": r["null_mean"], "difference": r.get("density_minus_null_mean")}
            for r in rows if r["benchmark_pair_types"] is not None
        },
        "null_estimand": "Whether a selected visual-homomorph mapping preserves more binary within-word pair overlap than random bijections of the same fixed signs.",
        "missing_identification_tests": [{"test": x} for x in missing],
        "verdict": "NON_RANDOM_HOMOMORPH_PAIR_TRANSFER_NOT_SAME_LANGUAGE_IDENTIFICATION",
        "maximum_claim": "The scholarly homomorph mapping preserves pair-graph structure better than random remappings within the fixed inventory; this does not distinguish the same language from inherited script values or shared script ecology.",
        "affiliation_effect": "NONE_UNTIL_STRONGER_NULLS_AND_HELD_OUT_TRANSFER_PASS",
        "next_round": "Degree-preserving, material-stratified, leave-one-sign/document/site-out replication.",
    }


def render(d: dict) -> str:
    p = d["primary_result"]; la = d["benchmark_graph_density"]["Cretan_Hieroglyphic_vs_Linear_A"]; lb = d["benchmark_graph_density"]["Cretan_Hieroglyphic_vs_Linear_B"]
    missing = "\n".join(f"• {x['test']}" for x in d["missing_identification_tests"])
    return f"""ROUND r651 — DAVIS SYLLABOTACTIC INFERENCE AUDIT
{'='*76}

STATUS: {d['status']}

PUBLISHED NUMERICAL RESULT
{'-'*76}
Observed CH→LA pair overlap: {p['observed']}/{p['target_pairs']}
Permutation mean: {p['null_mean']}/{p['target_pairs']}
Permutation SD: {p['null_sd']}/{p['target_pairs']}
Recalculated z: {p['recalculated_z']:.4f}
Published empirical upper-tail p: {p['published_tail_p']}

PRINTED-TEXT AUDIT
{'-'*76}
Page 187 prints 21/60 once; the tables, p-value threshold, z-score and summary require 32/60.
Verdict: {d['typographical_audit']['verdict']}

GRAPH-DENSITY CALIBRATION
{'-'*76}
Linear A: density expectation {la['simple_density_expectation']:.3f}/60; permutation mean {la['permutation_mean']}/60.
Linear B: density expectation {lb['simple_density_expectation']:.3f}/60; permutation mean {lb['permutation_mean']}/60.

ADJUDICATION
{'-'*76}
{d['verdict']}

{d['maximum_claim']}

REQUIRED NEXT NULLS
{'-'*76}
{missing}

Affiliation effect: {d['affiliation_effect']}
"""


def main() -> int:
    d = evaluate(read_rows()); REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "syllabotactic_inference_audit.json").write_text(json.dumps(d, indent=2) + "\n", encoding="utf-8")
    with (REPORT / "published_results_recalculated.tsv").open("w", newline="", encoding="utf-8") as f:
        fields = list(d["published_results"][0]); w = csv.DictWriter(f, fields, delimiter="\t", extrasaction="ignore"); w.writeheader(); w.writerows(d["published_results"])
    RESULT.write_text(render(d), encoding="utf-8"); print(render(d)); return 0

if __name__ == "__main__": raise SystemExit(main())
