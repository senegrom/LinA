#!/usr/bin/env python3
"""Freeze the non-semantic replacement for R643's positional screen."""
from __future__ import annotations
import argparse, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "external" / "cretan_hieroglyphic" / "derived"
RESULT = ROOT / "analysis" / "r649_ch_atomic_position_profiles_results.txt"
REPORT = ROOT / "reports" / "r649" / "atomic_position_profiles.json"
HELD_OUT = "U+F2025 U+F20B1"
PROFILES = ("DOCUMENT_INITIAL", "DOCUMENT_FINAL", "LINE_INITIAL", "LINE_FINAL",
            "IMMEDIATELY_PRE_NUMERAL", "IMMEDIATELY_POST_NUMERAL",
            "ISOLATED_SIGN_GROUP_DOCUMENT")


def pending(input_dir: Path, permutations: int, minimum_documents: int, minimum_sites: int) -> dict:
    try: display = input_dir.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError: display = input_dir.as_posix()
    return {
        "round": "r649", "status": "PREREGISTERED_NOT_SCORED",
        "reason": f"Derived raw-sign tables are absent at {display}. Initialise the pinned submodule and run tools/import_cretan_hieroglyphic.py.",
        "profiles": list(PROFILES),
        "parameters": {"permutations": permutations, "minimum_documents": minimum_documents,
                       "minimum_sites": minimum_sites, "primary_unit": "physical document hint with equal document weighting",
                       "null": "within-document position sampling preserving multiplicity",
                       "multiplicity": "Benjamini-Hochberg across the complete candidate-profile inventory"},
        "heldout_raw_group": HELD_OUT, "semantic_role_names_tested": False,
        "promotion_firewall": "A future pass may name only an observable positional profile; no operator, syntax, sound, meaning, cognate, or language relationship."
    }


def render(d: dict) -> str:
    bullets = "\n".join(f"• {p}" for p in d["profiles"])
    return f"""ROUND r649 — ATOMIC CRETAN HIEROGLYPHIC POSITION PROFILES
============================================================================

STATUS: {d['status']}

{d['reason']}

FROZEN DESIGN
----------------------------------------------------------------------------
{bullets}

Candidate discovery will use raw codepoint signatures only.
The suspect KU-RO-annotated raw group is held out.
No semantic operator labels are tested.

PROMOTION FIREWALL
----------------------------------------------------------------------------
{d['promotion_firewall']}
"""


def main() -> int:
    p = argparse.ArgumentParser(); p.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT)
    p.add_argument("--permutations", type=int, default=10000); p.add_argument("--minimum-documents", type=int, default=3); p.add_argument("--minimum-sites", type=int, default=2)
    a = p.parse_args(); d = pending(a.input_dir, a.permutations, a.minimum_documents, a.minimum_sites)
    REPORT.parent.mkdir(parents=True, exist_ok=True); REPORT.write_text(json.dumps(d, indent=2) + "\n")
    RESULT.write_text(render(d)); print(render(d)); return 0

if __name__ == "__main__":
    raise SystemExit(main())
