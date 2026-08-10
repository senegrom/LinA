#!/usr/bin/env python3
"""One-time, fail-closed migration for the R643 corpus/screen scope defect."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = ROOT / "data" / "patches" / "r643"
INSTRUMENT = ROOT / "analysis" / "r643_cretan_hieroglyphic_operator_screen.py"

ANCHOR = '''def _document_mean_score(
    positions: list[dict[str, Any]], role: str
) -> float:
    return sum(role_score(item, role) for item in positions) / len(positions)
'''

OLD_SETUP = '''    rows: list[dict[str, Any]] = []
    heldout: dict[str, Any] = {
        "raw_group": HELD_OUT_RAW_GROUP,
        "status": "NOT_ATTESTED_IN_NUMERAL_RICH_INPUT",
    }
'''
NEW_SETUP = '''    rows: list[dict[str, Any]] = []
    heldout = heldout_target_summary(
        structures,
        sign_positions,
        minimum_numeric_lines=minimum_numeric_lines,
    )
'''

OLD_LOOP = '''    for signature, occurrences in sorted(candidates.items()):
        docs = sorted({item["document_id"] for item in occurrences})
        sites = sorted({item["site"] for item in occurrences if item["site"]})
        if signature == HELD_OUT_RAW_GROUP:
            heldout = {
                "raw_group": signature,
                "status": "HELD_OUT_FROM_DISCOVERY",
                "documents": docs,
                "sites": sites,
                "occurrences": len(occurrences),
                "role_scores": {
                    role: sum(role_score(item, role) for item in occurrences)
                    / len(occurrences)
                    for role in ROLES
                },
                "contexts": occurrences,
            }
            continue
'''
NEW_LOOP = '''    for signature, occurrences in sorted(candidates.items()):
        if signature == HELD_OUT_RAW_GROUP:
            continue
        docs = sorted({item["document_id"] for item in occurrences})
        sites = sorted({item["site"] for item in occurrences if item["site"]})
'''


def replace_literal(text: str, old: str, new: str, label: str) -> tuple[str, bool]:
    if new in text:
        return text, False
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one old block; found {count}")
    return text.replace(old, new, 1), True


def patch_instrument(write: bool) -> bool:
    text = INSTRUMENT.read_text(encoding="utf-8")
    original = text
    helper = (PAYLOAD / "heldout_helpers.pyfrag").read_text(encoding="utf-8")
    if "def heldout_target_summary(" not in text:
        text, _ = replace_literal(text, ANCHOR, ANCHOR + helper, "helper insertion")
    text, _ = replace_literal(text, OLD_SETUP, NEW_SETUP, "score setup")
    text, _ = replace_literal(text, OLD_LOOP, NEW_LOOP, "held-out loop")
    changed = text != original
    if changed and write:
        INSTRUMENT.write_text(text, encoding="utf-8")
    return changed


def patch_regex(path: Path, pattern_text: str, replacement: str, write: bool) -> bool:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(pattern_text, re.MULTILINE | re.DOTALL)
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise RuntimeError(f"{path.relative_to(ROOT)}: expected one target; found {len(matches)}")
    match = matches[0]
    if match.group(0) == replacement:
        return False
    corrected = text[: match.start()] + replacement + text[match.end() :]
    if write:
        path.write_text(corrected, encoding="utf-8")
    return True


def patch_markdown(write: bool) -> list[str]:
    config = json.loads((PAYLOAD / "markdown_replacements.json").read_text(encoding="utf-8"))
    changed = []
    for item in config["replacements"]:
        relative = Path(item["path"])
        if patch_regex(ROOT / relative, item["pattern"], item["replacement"], write):
            changed.append(relative.as_posix())

    batch = ROOT / "reports" / "batches" / "R642_R643_SUMMARY.md"
    replacement = (PAYLOAD / "batch_r643.md").read_text(encoding="utf-8")
    if patch_regex(
        batch,
        r"^## R643 — raw-sign operator screen\n.*?(?=^## Source programme)",
        replacement,
        write,
    ):
        changed.append(batch.relative_to(ROOT).as_posix())
    return changed


def install_payload(source_name: str, target: Path, write: bool) -> bool:
    source = PAYLOAD / source_name
    expected = source.read_bytes()
    current = target.read_bytes() if target.is_file() else b""
    changed = current != expected
    if changed and write:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(expected)
    return changed


def verify_report() -> None:
    report_path = ROOT / "reports" / "r643" / "operator_screen.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    heldout = report["heldout_target"]
    if heldout["corpus_attestations"]["documents"] != ["118", "321"]:
        raise RuntimeError("whole-corpus held-out accounting is still wrong")
    if heldout["documents"] != ["118"]:
        raise RuntimeError("screen-eligible held-out accounting is still wrong")
    if report["candidate_role_tests"] != 9 or report["promoted_function_candidates"]:
        raise RuntimeError("R643 scored verdict changed during reporting correction")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()

    changed = []
    if patch_instrument(args.write):
        changed.append(INSTRUMENT.relative_to(ROOT).as_posix())
    changed.extend(patch_markdown(args.write))
    if install_payload(
        "test_r643_heldout_scope.py",
        ROOT / "tests" / "test_r643_heldout_scope.py",
        args.write,
    ):
        changed.append("tests/test_r643_heldout_scope.py")
    if install_payload(
        "heldout_scope_reconciliation.json",
        ROOT / "reports" / "r643" / "heldout_scope_reconciliation.json",
        args.write,
    ):
        changed.append("reports/r643/heldout_scope_reconciliation.json")

    if args.check:
        if changed:
            raise SystemExit("R643 scope reconciliation still required in: " + ", ".join(changed))
        verify_report()
        print("R643 scope reconciled; 9 tests and 0 promotions preserved.")
    else:
        print("R643 migration applied to: " + (", ".join(changed) if changed else "nothing"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
