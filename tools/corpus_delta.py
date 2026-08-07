#!/usr/bin/env python3
"""Compare two Linear A corpus snapshots and expose evidence-changing deltas.

The program intentionally does not infer readings.  It answers the prior
question that must be settled before a new analysis round: what records,
transcriptions, metadata, sites, and type-frequency thresholds changed?

Inputs may be a lineara.xyz-style JSON object (record id -> record) or a TSV
with an id/siglum column and an optional transliteration column.  An explicit
crosswalk can reconcile source-specific identifiers.  Output is a deterministic
Markdown report plus optional JSON.

Example::

    python tools/corpus_delta.py \
        data/lineara.xyz/inscriptions.json \
        data/intake/rila_s1.json \
        --crosswalk data/provenance/rila_s1_crosswalk.tsv \
        --markdown reports/r617_corpus_delta.md \
        --json reports/r617_corpus_delta.json

Only Python's standard library is required.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

ID_FIELDS = ("id", "record_id", "artifact_id", "siglum", "name")
TOKEN_FIELDS = (
    "transliteratedWords",
    "transliterated_words",
    "transliteration",
    "transcription",
    "text",
)
METADATA_FIELDS = ("site", "findspot", "support", "context", "period", "date")
SKIP_CROSSWALK_STATUSES = {"exclude", "excluded", "dubious", "unmatched", "pending"}
DEFAULT_THRESHOLDS = (2, 3, 5, 10)

SUBSCRIPT_TRANSLATION = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
STRUCTURAL_TOKENS = {
    "",
    ".",
    "..",
    "...",
    "—",
    "–",
    "-",
    "|",
    "||",
    "/",
    "𐄀",
    "𐄁",
    "vacat",
    "lacuna",
    "vest.",
}
NUMERIC_RE = re.compile(r"^[0-9+./,:;=<>?\-¼½¾⅐⅑⅒⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞]+$")
TOKEN_SPLIT_RE = re.compile(r"\s+")
ID_NORMALIZE_RE = re.compile(r"[^A-Z0-9]+")
UNCERTAINTY_RE = re.compile(r"(?:\+?\[\?\]|\[\s*\]|[\[\]])")


class CorpusDeltaError(ValueError):
    """Raised for an input ambiguity that would make the comparison unsafe."""


@dataclass(frozen=True)
class Record:
    record_id: str
    tokens: tuple[str, ...]
    metadata: dict[str, str]


@dataclass(frozen=True)
class ChangedRecord:
    baseline_id: str
    candidate_id: str
    baseline_tokens: tuple[str, ...]
    candidate_tokens: tuple[str, ...]


@dataclass(frozen=True)
class MetadataChange:
    baseline_id: str
    candidate_id: str
    field: str
    before: str
    after: str


@dataclass(frozen=True)
class ThresholdCrossing:
    token_type: str
    baseline_count: int
    candidate_count: int
    crossed: tuple[int, ...]


@dataclass
class DeltaReport:
    baseline_path: str
    candidate_path: str
    crosswalk_path: str | None
    baseline_records: int
    candidate_records: int
    matched_records: int
    added_records: list[str] = field(default_factory=list)
    removed_records: list[str] = field(default_factory=list)
    changed_records: list[ChangedRecord] = field(default_factory=list)
    metadata_changes: list[MetadataChange] = field(default_factory=list)
    new_sites: list[str] = field(default_factory=list)
    new_supports: list[str] = field(default_factory=list)
    threshold_crossings: list[ThresholdCrossing] = field(default_factory=list)
    baseline_lexical_tokens: int = 0
    candidate_lexical_tokens: int = 0
    baseline_lexical_types: int = 0
    candidate_lexical_types: int = 0
    notes: list[str] = field(default_factory=list)

    def to_jsonable(self) -> dict[str, Any]:
        data = asdict(self)
        # JSON has no tuple distinction; explicit lists make the schema clear.
        for row in data["changed_records"]:
            row["baseline_tokens"] = list(row["baseline_tokens"])
            row["candidate_tokens"] = list(row["candidate_tokens"])
        for row in data["threshold_crossings"]:
            row["crossed"] = list(row["crossed"])
        return data


def canonical_id(value: str) -> str:
    """Conservative identifier key used only for exact-source matching."""

    return ID_NORMALIZE_RE.sub("", unicodedata.normalize("NFKC", value).upper())


def normalise_token(value: str) -> str:
    token = unicodedata.normalize("NFKC", value).translate(SUBSCRIPT_TRANSLATION)
    token = token.strip().strip("·•")
    token = UNCERTAINTY_RE.sub("", token)
    token = token.strip()
    return token.upper()


def is_lexical_token(value: str) -> bool:
    token = normalise_token(value)
    if token.lower() in STRUCTURAL_TOKENS or token in STRUCTURAL_TOKENS:
        return False
    if not token or NUMERIC_RE.fullmatch(token):
        return False
    # Require either a letter or a catalogue-star sign.  This deliberately
    # excludes glyph-only punctuation and numeral code points.
    return bool(re.search(r"[A-Z]", token) or re.search(r"\*\d", token))


def _flatten_strings(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [item for item in TOKEN_SPLIT_RE.split(value.strip()) if item]
    if isinstance(value, (list, tuple)):
        out: list[str] = []
        for item in value:
            out.extend(_flatten_strings(item))
        return out
    return []


def _first_present(mapping: Mapping[str, Any], names: Iterable[str]) -> Any:
    for name in names:
        if name in mapping and mapping[name] not in (None, ""):
            return mapping[name]
    return None


def _metadata(record: Mapping[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    for field_name in METADATA_FIELDS:
        value = record.get(field_name)
        if value not in (None, ""):
            out[field_name] = str(value).strip()
    return out


def _record_from_mapping(record_id: str, raw: Mapping[str, Any]) -> Record:
    token_value = _first_present(raw, TOKEN_FIELDS)
    tokens = tuple(normalise_token(item) for item in _flatten_strings(token_value))
    return Record(record_id=record_id.strip(), tokens=tokens, metadata=_metadata(raw))


def load_json_corpus(path: Path) -> dict[str, Record]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CorpusDeltaError(f"cannot read JSON corpus {path}: {exc}") from exc

    records: dict[str, Record] = {}
    if isinstance(payload, dict):
        iterable = payload.items()
    elif isinstance(payload, list):
        rows: list[tuple[str, Any]] = []
        for index, item in enumerate(payload, 1):
            if not isinstance(item, Mapping):
                raise CorpusDeltaError(f"JSON list item {index} is not an object")
            record_id = _first_present(item, ID_FIELDS)
            if record_id is None:
                raise CorpusDeltaError(f"JSON list item {index} has no id/siglum field")
            rows.append((str(record_id), item))
        iterable = rows
    else:
        raise CorpusDeltaError("JSON corpus must be an object or a list of objects")

    key_owner: dict[str, str] = {}
    for raw_id, raw in iterable:
        if not isinstance(raw, Mapping):
            raise CorpusDeltaError(f"record {raw_id!r} is not an object")
        record_id = str(raw_id).strip()
        key = canonical_id(record_id)
        if not key:
            raise CorpusDeltaError(f"empty canonical id for record {record_id!r}")
        if key in key_owner:
            raise CorpusDeltaError(
                f"identifier collision: {record_id!r} and {key_owner[key]!r} normalise to {key!r}"
            )
        key_owner[key] = record_id
        records[key] = _record_from_mapping(record_id, raw)
    return records


def load_tsv_corpus(path: Path) -> dict[str, Record]:
    try:
        handle = path.open("r", encoding="utf-8", newline="")
    except OSError as exc:
        raise CorpusDeltaError(f"cannot read TSV corpus {path}: {exc}") from exc

    with handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if not reader.fieldnames:
            raise CorpusDeltaError(f"TSV corpus {path} has no header")
        lower_to_real = {name.lower(): name for name in reader.fieldnames}
        id_column = next((lower_to_real[name.lower()] for name in ID_FIELDS if name.lower() in lower_to_real), None)
        if id_column is None:
            raise CorpusDeltaError(f"TSV corpus {path} needs one of the id columns: {', '.join(ID_FIELDS)}")
        token_column = next(
            (lower_to_real[name.lower()] for name in TOKEN_FIELDS if name.lower() in lower_to_real),
            None,
        )

        records: dict[str, Record] = {}
        key_owner: dict[str, str] = {}
        for line_no, row in enumerate(reader, 2):
            record_id = (row.get(id_column) or "").strip()
            if not record_id:
                raise CorpusDeltaError(f"TSV line {line_no} has an empty {id_column!r}")
            key = canonical_id(record_id)
            if key in key_owner:
                raise CorpusDeltaError(
                    f"identifier collision on TSV line {line_no}: {record_id!r} and {key_owner[key]!r}"
                )
            key_owner[key] = record_id
            tokens = tuple(
                normalise_token(item)
                for item in _flatten_strings(row.get(token_column) if token_column else None)
            )
            metadata: dict[str, str] = {}
            for field_name in METADATA_FIELDS:
                real_name = lower_to_real.get(field_name.lower())
                if real_name and row.get(real_name):
                    metadata[field_name] = str(row[real_name]).strip()
            records[key] = Record(record_id=record_id, tokens=tokens, metadata=metadata)
    return records


def load_corpus(path: Path) -> dict[str, Record]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        return load_json_corpus(path)
    if suffix in {".tsv", ".tab"}:
        return load_tsv_corpus(path)
    raise CorpusDeltaError(f"unsupported corpus format {suffix!r}; use .json or .tsv")


def load_crosswalk(path: Path | None) -> tuple[dict[str, str], list[str]]:
    if path is None:
        return {}, []
    notes: list[str] = []
    mapping: dict[str, str] = {}
    try:
        handle = path.open("r", encoding="utf-8", newline="")
    except OSError as exc:
        raise CorpusDeltaError(f"cannot read crosswalk {path}: {exc}") from exc

    with handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if not reader.fieldnames:
            raise CorpusDeltaError(f"crosswalk {path} has no header")
        required = {"baseline_id", "candidate_id"}
        missing = required.difference(reader.fieldnames)
        if missing:
            raise CorpusDeltaError(f"crosswalk is missing columns: {', '.join(sorted(missing))}")
        for line_no, row in enumerate(reader, 2):
            baseline_id = (row.get("baseline_id") or "").strip()
            candidate_id = (row.get("candidate_id") or "").strip()
            status = (row.get("status") or "matched").strip().lower()
            if status in SKIP_CROSSWALK_STATUSES:
                continue
            if not baseline_id or not candidate_id:
                notes.append(f"crosswalk line {line_no} ignored: blank baseline_id or candidate_id")
                continue
            candidate_key = canonical_id(candidate_id)
            baseline_key = canonical_id(baseline_id)
            prior = mapping.get(candidate_key)
            if prior is not None and prior != baseline_key:
                raise CorpusDeltaError(
                    f"crosswalk maps candidate {candidate_id!r} to more than one baseline id"
                )
            mapping[candidate_key] = baseline_key
    return mapping, notes


def lexical_counts(records: Mapping[str, Record]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for record in records.values():
        for token in record.tokens:
            if is_lexical_token(token):
                counts[normalise_token(token)] += 1
    return counts


def _metadata_values(records: Mapping[str, Record], field_name: str) -> set[str]:
    return {
        record.metadata[field_name]
        for record in records.values()
        if record.metadata.get(field_name)
    }


def compare_corpora(
    baseline: Mapping[str, Record],
    candidate: Mapping[str, Record],
    *,
    baseline_path: Path,
    candidate_path: Path,
    crosswalk_path: Path | None,
    crosswalk: Mapping[str, str],
    thresholds: Sequence[int],
    notes: Sequence[str] = (),
) -> DeltaReport:
    candidate_to_baseline: dict[str, str] = {}
    claimed_baselines: dict[str, str] = {}

    for candidate_key, candidate_record in candidate.items():
        baseline_key = crosswalk.get(candidate_key, candidate_key)
        if baseline_key not in baseline:
            continue
        if baseline_key in claimed_baselines:
            other = claimed_baselines[baseline_key]
            raise CorpusDeltaError(
                f"candidate records {other!r} and {candidate_record.record_id!r} both map to "
                f"baseline {baseline[baseline_key].record_id!r}"
            )
        candidate_to_baseline[candidate_key] = baseline_key
        claimed_baselines[baseline_key] = candidate_record.record_id

    matched_baseline_keys = set(candidate_to_baseline.values())
    matched_candidate_keys = set(candidate_to_baseline)
    added = sorted(
        (record.record_id for key, record in candidate.items() if key not in matched_candidate_keys),
        key=canonical_id,
    )
    removed = sorted(
        (record.record_id for key, record in baseline.items() if key not in matched_baseline_keys),
        key=canonical_id,
    )

    changed_records: list[ChangedRecord] = []
    metadata_changes: list[MetadataChange] = []
    for candidate_key, baseline_key in sorted(candidate_to_baseline.items()):
        before = baseline[baseline_key]
        after = candidate[candidate_key]
        if before.tokens != after.tokens:
            changed_records.append(
                ChangedRecord(
                    baseline_id=before.record_id,
                    candidate_id=after.record_id,
                    baseline_tokens=before.tokens,
                    candidate_tokens=after.tokens,
                )
            )
        for field_name in METADATA_FIELDS:
            old_value = before.metadata.get(field_name, "")
            new_value = after.metadata.get(field_name, "")
            if old_value != new_value:
                metadata_changes.append(
                    MetadataChange(
                        baseline_id=before.record_id,
                        candidate_id=after.record_id,
                        field=field_name,
                        before=old_value,
                        after=new_value,
                    )
                )

    baseline_counts = lexical_counts(baseline)
    candidate_counts = lexical_counts(candidate)
    crossing_rows: list[ThresholdCrossing] = []
    threshold_set = tuple(sorted(set(int(value) for value in thresholds if int(value) > 0)))
    for token_type in sorted(set(baseline_counts) | set(candidate_counts)):
        old = baseline_counts[token_type]
        new = candidate_counts[token_type]
        crossed = tuple(value for value in threshold_set if old < value <= new)
        if crossed:
            crossing_rows.append(
                ThresholdCrossing(
                    token_type=token_type,
                    baseline_count=old,
                    candidate_count=new,
                    crossed=crossed,
                )
            )
    crossing_rows.sort(key=lambda row: (-max(row.crossed), -row.candidate_count, row.token_type))

    report_notes = list(notes)
    report_notes.append(
        "Record counts are source records, not necessarily physical-document counts; "
        "faces, fragments, joined pieces, and dubious items require an explicit crosswalk."
    )
    if not crosswalk:
        report_notes.append(
            "No explicit crosswalk was supplied; matching used conservative canonical-id equality only."
        )

    return DeltaReport(
        baseline_path=str(baseline_path),
        candidate_path=str(candidate_path),
        crosswalk_path=str(crosswalk_path) if crosswalk_path else None,
        baseline_records=len(baseline),
        candidate_records=len(candidate),
        matched_records=len(candidate_to_baseline),
        added_records=added,
        removed_records=removed,
        changed_records=sorted(changed_records, key=lambda row: canonical_id(row.candidate_id)),
        metadata_changes=sorted(
            metadata_changes,
            key=lambda row: (canonical_id(row.candidate_id), row.field),
        ),
        new_sites=sorted(_metadata_values(candidate, "site") - _metadata_values(baseline, "site")),
        new_supports=sorted(
            _metadata_values(candidate, "support") - _metadata_values(baseline, "support")
        ),
        threshold_crossings=crossing_rows,
        baseline_lexical_tokens=sum(baseline_counts.values()),
        candidate_lexical_tokens=sum(candidate_counts.values()),
        baseline_lexical_types=len(baseline_counts),
        candidate_lexical_types=len(candidate_counts),
        notes=report_notes,
    )


def _md_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def _token_string(tokens: Sequence[str], limit: int = 18) -> str:
    if not tokens:
        return "_(no transliteration supplied)_"
    shown = list(tokens[:limit])
    if len(tokens) > limit:
        shown.append(f"… (+{len(tokens) - limit})")
    return " ".join(shown)


def render_markdown(report: DeltaReport) -> str:
    lines = [
        "# Corpus delta report",
        "",
        "> This is an evidence-intake report, not a decipherment. A threshold crossing",
        "> identifies a newly testable target; it does not license a reading or gloss.",
        "",
        "## Inputs",
        "",
        f"- Baseline: `{report.baseline_path}`",
        f"- Candidate: `{report.candidate_path}`",
        f"- Crosswalk: `{report.crosswalk_path}`" if report.crosswalk_path else "- Crosswalk: none",
        "",
        "## Summary",
        "",
        "| Measure | Baseline | Candidate | Delta |",
        "|---|---:|---:|---:|",
        f"| Source records | {report.baseline_records} | {report.candidate_records} | {report.candidate_records - report.baseline_records:+d} |",
        f"| Lexical tokens | {report.baseline_lexical_tokens} | {report.candidate_lexical_tokens} | {report.candidate_lexical_tokens - report.baseline_lexical_tokens:+d} |",
        f"| Lexical types | {report.baseline_lexical_types} | {report.candidate_lexical_types} | {report.candidate_lexical_types - report.baseline_lexical_types:+d} |",
        "",
        f"Matched records: **{report.matched_records}**  ",
        f"Added records: **{len(report.added_records)}**  ",
        f"Removed records: **{len(report.removed_records)}**  ",
        f"Changed transliterations: **{len(report.changed_records)}**  ",
        f"Metadata-field changes: **{len(report.metadata_changes)}**",
        "",
    ]

    if report.threshold_crossings:
        lines.extend(
            [
                "## Frequency-threshold crossings",
                "",
                "These are the first targets to route into a preregistered follow-up round.",
                "",
                "| Type | Before | After | Threshold(s) crossed |",
                "|---|---:|---:|---|",
            ]
        )
        for row in report.threshold_crossings:
            values = ", ".join(str(value) for value in row.crossed)
            lines.append(
                f"| `{_md_cell(row.token_type)}` | {row.baseline_count} | "
                f"{row.candidate_count} | {values} |"
            )
        lines.append("")

    if report.added_records:
        lines.extend(["## Added records", "", "```text"])
        lines.extend(report.added_records)
        lines.extend(["```", ""])

    if report.removed_records:
        lines.extend(["## Removed or unmatched baseline records", "", "```text"])
        lines.extend(report.removed_records)
        lines.extend(["```", ""])

    if report.changed_records:
        lines.extend(
            [
                "## Changed transliterations",
                "",
                "| Baseline | Candidate | Before | After |",
                "|---|---|---|---|",
            ]
        )
        for row in report.changed_records:
            lines.append(
                f"| `{_md_cell(row.baseline_id)}` | `{_md_cell(row.candidate_id)}` | "
                f"{_md_cell(_token_string(row.baseline_tokens))} | "
                f"{_md_cell(_token_string(row.candidate_tokens))} |"
            )
        lines.append("")

    if report.metadata_changes:
        lines.extend(
            [
                "## Metadata changes",
                "",
                "| Baseline | Candidate | Field | Before | After |",
                "|---|---|---|---|---|",
            ]
        )
        for row in report.metadata_changes:
            lines.append(
                f"| `{_md_cell(row.baseline_id)}` | `{_md_cell(row.candidate_id)}` | "
                f"{row.field} | {_md_cell(row.before)} | {_md_cell(row.after)} |"
            )
        lines.append("")

    if report.new_sites or report.new_supports:
        lines.extend(["## New metadata values", ""])
        lines.append(
            "- Sites: " + (", ".join(f"`{value}`" for value in report.new_sites) or "none")
        )
        lines.append(
            "- Supports: "
            + (", ".join(f"`{value}`" for value in report.new_supports) or "none")
        )
        lines.append("")

    lines.extend(["## Interpretation discipline", ""])
    lines.extend(f"- {note}" for note in report.notes)
    lines.extend(
        [
            "- Re-run the standing damage, register, numeral, and ZA-series guards before",
            "  any candidate changes tier.",
            "- A new phonetic or lexical proposal must pass the repository's within-corpus",
            "  null and look-elsewhere controls; corpus growth alone does not validate it.",
            "",
        ]
    )
    return "\n".join(lines)


def parse_thresholds(raw: str) -> tuple[int, ...]:
    try:
        values = tuple(sorted(set(int(item.strip()) for item in raw.split(",") if item.strip())))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("thresholds must be comma-separated integers") from exc
    if not values or any(value <= 0 for value in values):
        raise argparse.ArgumentTypeError("thresholds must contain positive integers")
    return values


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path, help="baseline .json or .tsv corpus")
    parser.add_argument("candidate", type=Path, help="candidate .json or .tsv corpus")
    parser.add_argument("--crosswalk", type=Path, help="TSV id crosswalk")
    parser.add_argument(
        "--thresholds",
        type=parse_thresholds,
        default=DEFAULT_THRESHOLDS,
        help="frequency thresholds to report (default: 2,3,5,10)",
    )
    parser.add_argument("--markdown", type=Path, help="write Markdown report to this path")
    parser.add_argument("--json", type=Path, help="write machine-readable JSON report")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        baseline = load_corpus(args.baseline)
        candidate = load_corpus(args.candidate)
        crosswalk, notes = load_crosswalk(args.crosswalk)
        report = compare_corpora(
            baseline,
            candidate,
            baseline_path=args.baseline,
            candidate_path=args.candidate,
            crosswalk_path=args.crosswalk,
            crosswalk=crosswalk,
            thresholds=args.thresholds,
            notes=notes,
        )
    except CorpusDeltaError as exc:
        print(f"corpus-delta error: {exc}", file=sys.stderr)
        return 2

    markdown = render_markdown(report)
    if args.markdown:
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text(markdown, encoding="utf-8")
    else:
        print(markdown)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(
            json.dumps(report.to_jsonable(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
