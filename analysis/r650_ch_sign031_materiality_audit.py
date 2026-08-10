#!/usr/bin/env python3
"""Adjudicate the apparent Cretan Hieroglyphic final-sign 031 paradigm.

The source is Steele 2024, pp. 130–132. Because the volume is CC BY-NC-ND,
this repository records source-located aggregate accounting and decisive
material counterexamples rather than republishing the complete sequence table.
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports/r650"
RESULT = ROOT / "analysis/r650_ch_sign031_materiality_audit_results.txt"

ACCOUNTING = {
    "apparent_stem_families": 5,
    "attestation_rows": 66,
    "bare_attestations": 29,
    "extended_031_attestations": 37,
    "unique_bare_documents": 26,
    "unique_extended_documents": 30,
}
SECURE_LINEAR_EXTENDED = {
    "document_id": "058", "face": "b", "form": "047-070-031",
    "format": "four-sided bar", "findspot": "Knossos",
    "bare_counterpart": {"document_id": "286", "form": "047-070", "format": "prism seal"},
    "same_material_control": False,
}
ORIENTATION_COUNTEREXAMPLES = [
    {"document_id": "254", "issue": "031 positioned among other signs on a seal; editorial finality is not physical terminality"},
    {"document_id": "272", "issue": "031 positioned among other signs on a seal; editorial finality is not physical terminality"},
]


def evaluate() -> dict:
    gates = {
        "at_least_two_apparent_stem_families": ACCOUNTING["apparent_stem_families"] >= 2,
        "at_least_two_secure_linear_extended_attestations": False,
        "at_least_two_secure_within_material_pairs": False,
        "physical_terminality_secure_across_families": False,
        "orientation_invariant_on_seals": not ORIENTATION_COUNTEREXAMPLES,
    }
    return {
        "round": "r650", "status": "SCORED_SOURCE_ADJUDICATION",
        "source": {"work": "Philippa M. Steele, Scribal Practices, Syntax and Morphology, in Cretan Hieroglyphic (2024)", "doi": "10.1017/9781009490122.008", "pages": "130-132", "source_boundary": "Aggregate/source-located adjudication; complete sequence table not republished."},
        **ACCOUNTING,
        "material_counts": {"editorially_linearised_seal_sequences": 65, "securely_linear_non_seal_sequences": 1},
        "secure_linear_attestations": 1,
        "secure_linear_extended_attestations": 1,
        "secure_within_material_pairs": 0,
        "only_secure_linear_extended_example": SECURE_LINEAR_EXTENDED,
        "orientation_counterexamples": ORIENTATION_COUNTEREXAMPLES,
        "gates": gates,
        "verdict": "MORPHOLOGICAL_SUFFIX_NOT_IDENTIFIED",
        "promotion": False,
        "maximum_claim": "Five apparent bare/+031 families occur in editorial transnumerations, but almost all are seal sequences whose order is not physically linear. No support-matched, securely ordered bare/+031 paradigm exists.",
        "data_rule": "Exclude seal-derived final-031 forms from morphological training unless physical order and terminality are independently established.",
        "future_trigger": "Reopen after two independent stem families have bare and +031 forms on comparable securely linear supports, physically terminal and cross-site replicated.",
    }


def render(d: dict) -> str:
    g = "\n".join(f"{k}: {'PASS' if v else 'FAIL'}" for k, v in d["gates"].items())
    e = d["only_secure_linear_extended_example"]
    return f"""ROUND r650 — CRETAN HIEROGLYPHIC SIGN 031 MATERIALITY AUDIT
{'='*78}

STATUS: {d['status']}

PUBLISHED APPARENT PARADIGM
{'-'*78}
Apparent stem families: {d['apparent_stem_families']}
Attestation rows: {d['attestation_rows']} ({d['bare_attestations']} bare / {d['extended_031_attestations']} +031)
Unique documents: {d['unique_bare_documents']} bare / {d['unique_extended_documents']} +031

MATERIAL AND ORDER CONTROL
{'-'*78}
Securely linear +031 attestations: {d['secure_linear_extended_attestations']}
Secure within-material bare/+031 pairs: {d['secure_within_material_pairs']}
Only secure linear extended form: #{e['document_id']}.{e['face']} {e['form']} on a {e['format']} from {e['findspot']}.
Its bare counterpart #{e['bare_counterpart']['document_id']} is a {e['bare_counterpart']['format']}, not a same-material control.
Orientation counterexamples: 254 and 272.

PROMOTION GATES
{'-'*78}
{g}

ADJUDICATION
{'-'*78}
{d['verdict']}

{d['maximum_claim']}

DATA RULE
{'-'*78}
{d['data_rule']}

FUTURE TRIGGER
{'-'*78}
{d['future_trigger']}
"""


def main() -> int:
    d = evaluate(); REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "sign031_materiality_audit.json").write_text(json.dumps(d, indent=2) + "\n", encoding="utf-8")
    RESULT.write_text(render(d), encoding="utf-8"); print(render(d)); return 0

if __name__ == "__main__": raise SystemExit(main())
