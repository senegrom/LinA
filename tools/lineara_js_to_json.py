#!/usr/bin/env python3
"""Extract a named ``new Map([...])`` from lineara.xyz JavaScript as JSON.

The source file is data, but it is published as JavaScript rather than JSON.
This parser deliberately implements only the small, auditable subset used by
lineara.xyz: a named ``new Map`` whose payload is a JSON-like array of
``[key, value]`` pairs.  It does not execute JavaScript.

Example
-------
python tools/lineara_js_to_json.py LinearAInscriptions.js \
    --map inscriptions --output inscriptions.json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

_MAP_START = re.compile(
    r"\b(?:var|let|const)\s+(?P<name>[A-Za-z_$][\w$]*)\s*=\s*new\s+Map\s*\(\s*(?P<bracket>\[)"
)
_ES6_ESCAPE = re.compile(r"\\u\{([0-9A-Fa-f]+)\}")
_TRAILING_COMMA = re.compile(r",(\s*[}\]])")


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
            # lineara.xyz map payloads use JSON double-quoted strings.  Single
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


def extract_map(source: str, map_name: str) -> dict[str, Any]:
    """Extract ``map_name`` and return an insertion-ordered Python dict."""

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
    for index, pair in enumerate(pairs, 1):
        if not isinstance(pair, list) or len(pair) != 2:
            raise JavaScriptMapError(f"map entry {index} is not a [key, value] pair")
        key, value = pair
        if not isinstance(key, str):
            raise JavaScriptMapError(f"map entry {index} has a non-string key")
        if key in result:
            raise JavaScriptMapError(f"duplicate key {key!r} in map {map_name!r}")
        result[key] = value
    return result


def convert_file(source_path: Path, output_path: Path, map_name: str = "inscriptions") -> dict[str, Any]:
    source = source_path.read_text(encoding="utf-8")
    result = extract_map(source, map_name)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
    )
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="lineara.xyz JavaScript source")
    parser.add_argument("--map", dest="map_name", default="inscriptions", help="Map variable name")
    parser.add_argument("--output", type=Path, required=True, help="destination JSON file")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = convert_file(args.source, args.output, args.map_name)
    print(f"{args.map_name}: {len(result)} entries -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
