"""Reproduce the nuisance-cue audit for the archived dialogue experiment.

This is a maintenance audit, not a new experiment and not evidence about
Linear A.  It reads only committed instruments, keys, and raw replies.  The
two baselines below were discovered after the runs, so they invalidate the
old inferential headlines; they do not retroactively become preregistered
models.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
WORD_DIVIDER = "\U00010101"
FRACTION_J = "\U00010746"


def _read(relative: str) -> str:
    return (HERE / relative).read_text(encoding="utf-8")


def _numbered_blocks(text: str) -> dict[int, str]:
    """Parse ``NN.`` blocks without interpreting their glyph content."""
    matches = list(re.finditer(r"(?m)^(\d{2})\.\s*$", text))
    result: dict[int, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        result[int(match.group(1))] = text[match.end() : end].strip()
    return result


def audit_stage1() -> dict[str, Any]:
    key = _read("synthetic/SYNTHETIC_KEY.md")
    stimulus = _numbered_blocks(_read("synthetic/SYNTHETIC_STIMULUS.txt"))
    header_re = re.compile(
        r"(?m)^## (\d{2}) — (CLOSED|BROKEN|HIDDEN)\s+·\s+"
        r"names (attested|invented)"
    )
    rows = []
    for block, label, name_type in header_re.findall(key):
        number = int(block)
        if label == "HIDDEN":
            continue
        fraction_present = FRACTION_J in stimulus[number]
        # Post-hoc nuisance-only rule: the visible tablet is predicted broken
        # iff either surface cue is present.
        predicted = "BROKEN" if name_type == "invented" or fraction_present else "CLOSED"
        rows.append(
            {
                "block": number,
                "gold": label,
                "name_type": name_type,
                "fraction_present": fraction_present,
                "predicted": predicted,
                "correct": predicted == label,
            }
        )
    assert len(rows) == 10
    score = sum(row["correct"] for row in rows)
    return {
        "registered_d1_threshold": 9,
        "nuisance_rule": "predict BROKEN iff name_type=invented OR fraction_present",
        "score": score,
        "denominator": len(rows),
        "meets_registered_threshold": score >= 9,
        "misclassified_blocks": [row["block"] for row in rows if not row["correct"]],
        "rows": rows,
        "inference_status": "QUARANTINED",
        "reason": (
            "A nuisance-only rule reaches the registered D1 pass threshold; "
            "the earlier claimed cue ceiling of 8/10 is false."
        ),
    }


def _stage3_key() -> dict[int, str]:
    key = _read("synthetic/STAGE3_KEY.md")
    return {
        int(block): label
        for block, label in re.findall(
            r"(?m)^### (\d{2}) — (VALID|SWAP|DOUBLE|INTRUSION)\s*$", key
        )
    }


def _fields(block: str) -> list[str]:
    # Every stage-3 block is one non-empty glyph line.
    lines = [line.strip() for line in block.splitlines() if line.strip()]
    assert len(lines) == 1
    return lines[0].split(WORD_DIVIDER)


def _la1_reply() -> str:
    raw = _read("runs/20260815/condG_raw_replies.txt")
    match = re.search(r"=== LA1 ===\s*\n([^\n]+)", raw)
    assert match
    return match.group(1).strip()


def audit_stage3() -> dict[str, Any]:
    labels = _stage3_key()
    stimulus = _numbered_blocks(_read("synthetic/STAGE3_STIMULUS.txt"))
    assert set(labels) == set(range(7, 19))

    rows = []
    for block in sorted(labels):
        field_count = len(_fields(stimulus[block]))
        predicted = "VALID" if field_count == 6 else "INVALID"
        gold = "VALID" if labels[block] == "VALID" else "INVALID"
        rows.append(
            {
                "block": block,
                "kind": labels[block],
                "field_count": field_count,
                "predicted": predicted,
                "gold": gold,
                "correct": predicted == gold,
            }
        )
    score = sum(row["correct"] for row in rows)

    reply_fields = _la1_reply().split(WORD_DIVIDER)
    teaching = {block: _fields(stimulus[block]) for block in range(1, 7)}
    positional_matches = {
        block: sum(a == b for a, b in zip(reply_fields, fields, strict=True))
        for block, fields in teaching.items()
    }
    maximum_copy = max(positional_matches.values())
    max_copy_blocks = [
        block for block, count in positional_matches.items() if count == maximum_copy
    ]

    crossovers = []
    for prefix_block, prefix in teaching.items():
        for suffix_block, suffix in teaching.items():
            for cut in range(1, len(reply_fields)):
                if prefix[:cut] + suffix[cut:] == reply_fields:
                    crossovers.append(
                        {
                            "prefix_block": prefix_block,
                            "suffix_block": suffix_block,
                            "cut_after_field": cut,
                        }
                    )

    return {
        "registered_g1_threshold": 10,
        "length_rule": "predict VALID iff the block has exactly six fields",
        "score": score,
        "denominator": len(rows),
        "meets_registered_threshold": score >= 10,
        "misclassified_blocks": [row["block"] for row in rows if not row["correct"]],
        "rows": rows,
        "la1_reply": {
            "field_count": len(reply_fields),
            "exact_full_block_echo": any(reply_fields == fields for fields in teaching.values()),
            "maximum_positional_fields_copied_from_one_teaching_block": maximum_copy,
            "teaching_blocks_at_maximum": max_copy_blocks,
            "single_crossover_reproductions": crossovers,
        },
        "inference_status": "QUARANTINED",
        "reason": (
            "A field-count rule reaches the registered G1 pass threshold, and the "
            "LA1 line is reproducible by a one-cut splice of displayed examples."
        ),
    }


def audit_freshness_language() -> dict[str, Any]:
    grading = _read("runs/20260813/condD_fable_grading.md")
    output = _read("runs/20260813/condD_fable_output.txt")
    markers = ["Linear A", "ku-ro", "AB120", "Aegean numerals"]
    return {
        "grading_calls_session_fresh": "fresh headless Fable session" in grading,
        "domain_knowledge_markers_in_output": [marker for marker in markers if marker in output],
        "interpretation": (
            "Fresh describes the session, not an untrained or domain-naive model; "
            "the output explicitly uses prior Linear A catalogue and literature knowledge."
        ),
    }


def build_audit() -> dict[str, Any]:
    return {
        "audit_scope": "historical model-dialogue claims only; no Linear A inference",
        "overall_status": "QUARANTINED_NON_EVIDENTIARY",
        "stage1": audit_stage1(),
        "stage3": audit_stage3(),
        "freshness": audit_freshness_language(),
    }


def main() -> None:
    print(json.dumps(build_audit(), indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
