#!/usr/bin/env python3
"""R643 entry point with explicit corpus-versus-screen held-out accounting.

The original scored implementation is preserved in the sibling ``_core``
module. Candidate discovery, conditional randomisation, multiplicity control,
and promotion rules are unchanged. This entry point replaces only the held-out
diagnostic, which formerly derived a corpus claim from the numeral-rich
candidate pool.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any

_CORE_PATH = Path(__file__).with_name(
    "r643_cretan_hieroglyphic_operator_screen_core.py"
)
_SPEC = importlib.util.spec_from_file_location("_r643_operator_screen_core", _CORE_PATH)
if _SPEC is None or _SPEC.loader is None:
    raise ImportError(f"cannot load R643 core instrument from {_CORE_PATH}")
_core = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = _core
_SPEC.loader.exec_module(_core)
_CORE_SCORE = _core.score

# Preserve the public surface of the registered implementation. Definitions
# below deliberately override only score() and the held-out helper.
for _name in dir(_core):
    if not _name.startswith("__"):
        globals()[_name] = getattr(_core, _name)


def _role_means(occurrences: list[dict[str, Any]]) -> dict[str, float]:
    return {
        role: sum(role_score(item, role) for item in occurrences) / len(occurrences)
        for role in ROLES
    }


def heldout_target_summary(
    structures: dict[str, dict[str, Any]],
    sign_positions: dict[str, list[dict[str, Any]]],
    *,
    minimum_numeric_lines: int,
) -> dict[str, Any]:
    """Report corpus attestations separately from screen-eligible ones."""

    corpus_occurrences = [
        position
        for positions in sign_positions.values()
        for position in positions
        if position["signature"] == HELD_OUT_RAW_GROUP
    ]
    eligible_occurrences = [
        position
        for position in corpus_occurrences
        if structures[position["document_id"]]["numeric_lines"]
        >= minimum_numeric_lines
    ]

    corpus_documents = sorted(
        {position["document_id"] for position in corpus_occurrences}
    )
    eligible_documents = sorted(
        {position["document_id"] for position in eligible_occurrences}
    )
    excluded_from_screen: list[dict[str, Any]] = []
    for document_id in sorted(set(corpus_documents) - set(eligible_documents)):
        document_occurrences = [
            position
            for position in corpus_occurrences
            if position["document_id"] == document_id
        ]
        excluded_from_screen.append(
            {
                "document_id": document_id,
                "site": structures[document_id]["site"],
                "occurrences": len(document_occurrences),
                "numeric_lines": structures[document_id]["numeric_lines"],
                "minimum_numeric_lines": minimum_numeric_lines,
                "reason": "INSUFFICIENT_NUMERAL_BEARING_LINES",
            }
        )

    if not corpus_occurrences:
        status = "NOT_ATTESTED_IN_INPUT"
    elif not eligible_occurrences:
        status = "ATTESTED_BUT_NOT_SCREEN_ELIGIBLE"
    else:
        status = "HELD_OUT_FROM_DISCOVERY"

    return {
        "raw_group": HELD_OUT_RAW_GROUP,
        "status": status,
        "scope": "NUMERAL_RICH_SCREEN_ELIGIBLE_ONLY",
        # Compatibility fields retain their original screen-eligible meaning.
        "documents": eligible_documents,
        "sites": sorted(
            {position["site"] for position in eligible_occurrences if position["site"]}
        ),
        "occurrences": len(eligible_occurrences),
        "role_scores": _role_means(eligible_occurrences)
        if eligible_occurrences
        else {},
        "contexts": eligible_occurrences,
        "corpus_attestations": {
            "documents": corpus_documents,
            "sites": sorted(
                {position["site"] for position in corpus_occurrences if position["site"]}
            ),
            "occurrences": len(corpus_occurrences),
            "contexts": corpus_occurrences,
        },
        "excluded_from_screen": excluded_from_screen,
        "scope_note": (
            "Top-level documents/occurrences/contexts describe only attestations "
            "eligible for the numeral-rich screen. corpus_attestations describes "
            "all imported documents. The held-out group never enters candidate "
            "ranking in either scope."
        ),
    }


def score(
    documents: list[dict[str, str]],
    tokens: list[dict[str, str]],
    *,
    permutations: int,
    minimum_numeric_lines: int,
    minimum_documents: int,
    minimum_sites: int,
) -> dict[str, Any]:
    """Run the registered score and replace only its held-out scope report."""

    result = _CORE_SCORE(
        documents,
        tokens,
        permutations=permutations,
        minimum_numeric_lines=minimum_numeric_lines,
        minimum_documents=minimum_documents,
        minimum_sites=minimum_sites,
    )
    structures, sign_positions = build_structure(documents, tokens)
    result["heldout_target"] = heldout_target_summary(
        structures,
        sign_positions,
        minimum_numeric_lines=minimum_numeric_lines,
    )
    return result


# The core main() resolves score in its own module namespace.
_core.score = score


def main() -> int:
    return _core.main()


if __name__ == "__main__":
    raise SystemExit(main())
