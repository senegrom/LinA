#!/usr/bin/env python3
"""Extract a named ``new Map([...])`` from lineara.xyz JavaScript as JSON.

The source file is data, but it is published as JavaScript rather than JSON.
This parser deliberately implements only the small, auditable subset used by
lineara.xyz: a named ``new Map`` whose payload is a JSON-like array of
``[key, value]`` pairs. It does not execute JavaScript.

Duplicate keys are an upstream data-quality issue. The safe default is to fail.
For an explicitly audited upstream import, ``--duplicate-policy last`` applies
the actual JavaScript ``Map`` constructor rule (the last value wins) and writes
a duplicate report so that no collision is silent.

Example
-------
python tools/lineara_js_to_json.py LinearAInscriptions.js \
    --map inscriptions --output inscriptions.json \
    --duplicate-policy last --duplicates-report duplicate_keys.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any, MutableSequence

_MAP_START = re.compile(
    r"\b(?:var|let|const)\s+(?P<name>[A-Za-z_$][\w$]*)\s*=\s*new\s+Map\s*\(\s*(?P<bracket>\[)"
)
_ES6_ESCAPE = re.compile(r"\\u\{([0-9A-Fa-f]+)\}")
_TRAILING_COMMA = re.compile(r",(\s*[}\]])")
_DUPLICATE_POLICIES = {"error", "identical", "first", "last"}


class JavaScriptMapError(ValueError):
    """Raised when a source map cannot be extracted without ambiguity."""


def _balanced_array(source: str, start: int) -> str:
    """Return the balanced JSON-like array beginning at ``start``."""

    if start >= len(source) or source[start] != "[":
        raise JavaScriptMapError("map payload does not start with '['")

    depth = 0
    in_string = False
    escaped = False
    quote = ""
    for index in range(start, len(source)):
        char = source[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                in_string = False
            continue

        if char in {'"', "'"}:
            # lineara.xyz map payloads use JSON double-quoted strings. Single
            # quotes are accepted for balancing only; json.loads will reject
            # them rather than silently transforming JavaScript.
            in_string = True
            quote = char
        elif char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
            if depth == 0:
                return source[start : index + 1]
            if depth < 0:
                break

    raise JavaScriptMapError("unterminated map array")


def _value_sha256(value: Any) -> str:
    canonical = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _differing_top_level_fields(first: Any, second: Any) -> list[str]:
    if not isinstance(first, dict) or not isinstance(second, dict):
        return ["<value>"] if first != second else []
    keys = set(first) | set(second)
    return sorted(str(key) for key in keys if first.get(key) != second.get(key))


def extract_map(
    source: str,
    map_name: str,
    *,
    duplicate_policy: str = "error",
    duplicate_log: MutableSequence[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Extract ``map_name`` and return an insertion-ordered Python dict.

    ``duplicate_policy`` is deliberately explicit:

    - ``error``: reject every duplicate (default);
    - ``identical``: collapse only byte-equivalent decoded values;
    - ``first``: retain the first value and record the collision;
    - ``last``: retain the last value, matching JavaScript ``Map`` semantics.

    Every accepted duplicate is appended to ``duplicate_log`` when supplied.
    The report fingerprints both values and lists differing top-level fields,
    allowing a conflicting duplicate to be audited without copying its full
    payload into a summary document.
    """

    if duplicate_policy not in _DUPLICATE_POLICIES:
        raise JavaScriptMapError(
            f"unknown duplicate policy {duplicate_policy!r}; "
            f"choose one of {', '.join(sorted(_DUPLICATE_POLICIES))}"
        )

    matches = [match for match in _MAP_START.finditer(source) if match.group("name") == map_name]
    if not matches:
        raise JavaScriptMapError(f"map {map_name!r} not found")
    if len(matches) != 1:
        raise JavaScriptMapError(f"map {map_name!r} occurs {len(matches)} times")

    match = matches[0]
    payload = _balanced_array(source, match.start("bracket"))
    payload = _ES6_ESCAPE.sub(lambda item: chr(int(item.group(1), 16)), payload)

    # The generated source contains trailing commas before closing brackets.
    # Remove only that JSON-incompatible syntax; do not reinterpret any value.
    while True:
        cleaned = _TRAILING_COMMA.sub(r"\1", payload)
        if cleaned == payload:
            break
        payload = cleaned

    try:
        pairs = json.loads(payload)
    except json.JSONDecodeError as exc:
        context = payload[max(0, exc.pos - 120) : exc.pos + 120]
        raise JavaScriptMapError(
            f"map {map_name!r} is not JSON-compatible at offset {exc.pos}: "
            f"{exc.msg}; context={context!r}"
        ) from exc

    if not isinstance(pairs, list):
        raise JavaScriptMapError(f"map {map_name!r} payload is not a list")

    result: dict[str, Any] = {}
    first_entry: dict[str, int] = {}
    for index, pair in enumerate(pairs, 1):
        if not isinstance(pair, list) or len(pair) != 2:
            raise JavaScriptMapError(f"map entry {index} is not a [key, value] pair")
        key, value = pair
        if not isinstance(key, str):
            raise JavaScriptMapError(f"map entry {index} has a non-string key")

        if key not in result:
            result[key] = value
            first_entry[key] = index
            continue

        first_value = result[key]
        identical = first_value == value
        record = {
            "key": key,
            "first_entry": first_entry[key],
            "duplicate_entry": index,
            "values_identical": identical,
            "first_value_sha256": _value_sha256(first_value),
            "duplicate_value_sha256": _value_sha256(value),
            "differing_top_level_fields": _differing_top_level_fields(first_value, value),
            "policy": duplicate_policy,
        }

        if duplicate_policy == "error":
            raise JavaScriptMapError(
                f"duplicate key {key!r} in map {map_name!r} "
                f"(entries {first_entry[key]} and {index}; identical={identical})"
            )
        if duplicate_policy == "identical" and not identical:
            raise JavaScriptMapError(
                f"conflicting duplicate key {key!r} in map {map_name!r} "
                f"(entries {first_entry[key]} and {index})"
            )
        if duplicate_log is not None:
            duplicate_log.append(record)
        if duplicate_policy == "last":
            # Assignment updates the value without moving insertion order,
            # which is the behaviour of ``new Map([[key, a], [key, b]])``.
            result[key] = value
        # ``first`` and accepted ``identical`` retain the existing value.

    return result


def convert_file(
    source_path: Path,
    output_path: Path,
    map_name: str = "inscriptions",
    *,
    duplicate_policy: str = "error",
    duplicates_report: Path | None = None,
) -> dict[str, Any]:
    source = source_path.read_text(encoding="utf-8")
    duplicates: list[dict[str, Any]] = []
    result = extract_map(
        source,
        map_name,
        duplicate_policy=duplicate_policy,
        duplicate_log=duplicates,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
    )
    if duplicates_report is not None:
        duplicates_report.parent.mkdir(parents=True, exist_ok=True)
        duplicates_report.write_text(
            json.dumps(
                {
                    "map": map_name,
                    "policy": duplicate_policy,
                    "duplicate_count": len(duplicates),
                    "duplicates": duplicates,
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="lineara.xyz JavaScript source")
    parser.add_argument("--map", dest="map_name", default="inscriptions", help="Map variable name")
    parser.add_argument("--output", type=Path, required=True, help="destination JSON file")
    parser.add_argument(
        "--duplicate-policy",
        choices=sorted(_DUPLICATE_POLICIES),
        default="error",
        help="duplicate-key handling; use 'last' only with an audit report",
    )
    parser.add_argument(
        "--duplicates-report",
        type=Path,
        help="write every accepted duplicate key and resolution as JSON",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = convert_file(
        args.source,
        args.output,
        args.map_name,
        duplicate_policy=args.duplicate_policy,
        duplicates_report=args.duplicates_report,
    )
    duplicate_note = f"; duplicate audit -> {args.duplicates_report}" if args.duplicates_report else ""
    print(f"{args.map_name}: {len(result)} entries -> {args.output}{duplicate_note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
