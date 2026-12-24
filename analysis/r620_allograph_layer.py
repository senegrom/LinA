#!/usr/bin/env python3
"""R620: construct a sign/allograph/codepoint layer from aligned corpus streams.

The corpus preserves both transliteration units and Linear A Unicode glyphs.
This round aligns only exact, damage-free token pairs and records the empirical
mapping between canonical sign labels and code points.  It distinguishes:

* stable one-label/one-codepoint mappings;
* one label represented by multiple code points (allograph candidates);
* one codepoint used for multiple catalogue labels (aliases/ambiguities);
* manual palaeographic observations from the preliminary KN Zg 57/58 report.

No codepoint-to-sign suggestion is accepted when the empirical mapping is
ambiguous or thin.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CORPUS = ROOT / "data/lineara.xyz/inscriptions.json"
DEFAULT_CANDIDATE = ROOT / "data/intake/upstream/inscriptions.json"
DEFAULT_CONSTRAINTS = ROOT / "data/intake/anetaki_constraints.json"
DEFAULT_CROSSWALK = ROOT / "data/allographs/sign_codepoint_crosswalk.tsv"
DEFAULT_MANUAL = ROOT / "data/allographs/manual_observations.tsv"
DEFAULT_SUGGESTIONS = ROOT / "data/allographs/knzg57b_suggestions.tsv"
DEFAULT_RESULTS = ROOT / "analysis/r620_allograph_layer_results.txt"
DEFAULT_JSON = ROOT / "reports/r620_allograph_layer.json"

SUBSCRIPT_TRANSLATION = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
NUMBER_RE = re.compile(r"^[0-9./+¼½¾⅐⅑⅒⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞]+$")
DAMAGE_MARKERS = {"?", "[", "]", "𐝫", "𐝬"}
STRUCTURAL = {"", "\n", "\\N", ".", "..", "...", "𐄀", "𐄁", "—", "-"}


@dataclass(frozen=True)
class MappingRow:
    canonical_sign: str
    codepoint: str
    unicode_hex: str
    unicode_name: str
    occurrences: int
    documents: int
    sites: int
    sign_mapping_status: str
    codepoint_mapping_status: str
    source: str = "aligned_corpus"


def normalize_sign(value: Any) -> str:
    return unicodedata.normalize("NFKC", str(value or "")).translate(SUBSCRIPT_TRANSLATION).strip().upper()


def is_linear_a_codepoint(char: str) -> bool:
    return len(char) == 1 and 0x10600 <= ord(char) <= 0x1077F


def sign_units(token: str) -> list[str] | None:
    """Split an exact transliterated word into sign units.

    A plus compound is one encoded unit; a hyphenated syllabic word is split.
    Damage, uncertain restorations, numbers, and punctuation are rejected.
    """

    token = normalize_sign(token)
    if token in STRUCTURAL or NUMBER_RE.fullmatch(token):
        return None
    if any(marker in token for marker in ("?", "[", "]")):
        return None
    if "+" in token:
        if "-" in token:
            # Mixed compound/word segmentation is not unambiguously aligned at
            # codepoint level without a richer parser.
            return None
        return [token]
    units = [unit for unit in token.split("-") if unit]
    if not units or any(NUMBER_RE.fullmatch(unit) for unit in units):
        return None
    return units


def glyph_units(glyph: Any) -> list[str] | None:
    value = str(glyph or "")
    if value in STRUCTURAL or any(marker in value for marker in DAMAGE_MARKERS):
        return None
    chars = [char for char in value if is_linear_a_codepoint(char)]
    if len(chars) != len(value):
        return None
    return chars or None


def align_pair(transliteration: Any, glyph: Any) -> list[tuple[str, str]]:
    signs = sign_units(str(transliteration or ""))
    glyphs = glyph_units(glyph)
    if signs is None or glyphs is None or len(signs) != len(glyphs):
        return []
    return list(zip(signs, glyphs))


def iter_aligned_pairs(corpus: Mapping[str, Mapping[str, Any]]) -> Iterable[tuple[str, str, str, str]]:
    for record_id, record in corpus.items():
        transliterated = record.get("transliteratedWords", [])
        glyphs = record.get("words", [])
        if not isinstance(transliterated, list) or not isinstance(glyphs, list):
            continue
        if len(transliterated) != len(glyphs):
            continue
        site = str(record.get("site", ""))
        for transliteration, glyph in zip(transliterated, glyphs):
            for sign, codepoint in align_pair(transliteration, glyph):
                yield str(record_id), site, sign, codepoint


def build_crosswalk(corpus: Mapping[str, Mapping[str, Any]]) -> tuple[list[MappingRow], dict[str, set[str]], dict[str, set[str]]]:
    counts: Counter[tuple[str, str]] = Counter()
    documents: defaultdict[tuple[str, str], set[str]] = defaultdict(set)
    sites: defaultdict[tuple[str, str], set[str]] = defaultdict(set)
    signs_to_codepoints: defaultdict[str, set[str]] = defaultdict(set)
    codepoints_to_signs: defaultdict[str, set[str]] = defaultdict(set)

    for record_id, site, sign, codepoint in iter_aligned_pairs(corpus):
        key = (sign, codepoint)
        counts[key] += 1
        documents[key].add(record_id)
        if site:
            sites[key].add(site)
        signs_to_codepoints[sign].add(codepoint)
        codepoints_to_signs[codepoint].add(sign)

    rows: list[MappingRow] = []
    for (sign, codepoint), occurrence_count in sorted(counts.items()):
        sign_status = "stable" if len(signs_to_codepoints[sign]) == 1 else "allograph_candidate"
        codepoint_status = "unique" if len(codepoints_to_signs[codepoint]) == 1 else "catalogue_alias_or_ambiguity"
        rows.append(
            MappingRow(
                canonical_sign=sign,
                codepoint=codepoint,
                unicode_hex=f"U+{ord(codepoint):04X}",
                unicode_name=unicodedata.name(codepoint, "UNNAMED LINEAR A SIGN"),
                occurrences=occurrence_count,
                documents=len(documents[(sign, codepoint)]),
                sites=len(sites[(sign, codepoint)]),
                sign_mapping_status=sign_status,
                codepoint_mapping_status=codepoint_status,
            )
        )
    return rows, dict(signs_to_codepoints), dict(codepoints_to_signs)


def write_manual_observations(constraints_path: Path, output_path: Path) -> int:
    payload = json.loads(constraints_path.read_text(encoding="utf-8"))
    observations = payload.get("hand_observations", [])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "source",
                "canonical_sign",
                "catalogue",
                "object_a",
                "object_a_observation",
                "object_b",
                "object_b_observation",
                "certainty",
                "machine_action",
            ]
        )
        for row in observations:
            writer.writerow(
                [
                    "Kanta et al. 2024 preliminary article",
                    row.get("canonical_sign", ""),
                    row.get("catalogue", ""),
                    "KNZg57",
                    row.get("KNZg57", ""),
                    "KNZg58",
                    row.get("KNZg58", ""),
                    "published qualitative observation",
                    "retain as separate-hand/allograph evidence; do not assign a new canonical sign",
                ]
            )
    return len(observations)


def write_crosswalk(rows: Sequence[MappingRow], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "canonical_sign",
                "codepoint",
                "unicode_hex",
                "unicode_name",
                "occurrences",
                "documents",
                "sites",
                "sign_mapping_status",
                "codepoint_mapping_status",
                "source",
            ]
        )
        for row in rows:
            writer.writerow(
                [
                    row.canonical_sign,
                    row.codepoint,
                    row.unicode_hex,
                    row.unicode_name,
                    row.occurrences,
                    row.documents,
                    row.sites,
                    row.sign_mapping_status,
                    row.codepoint_mapping_status,
                    row.source,
                ]
            )


def codepoint_candidates(rows: Sequence[MappingRow], min_occurrences: int = 3) -> dict[str, list[MappingRow]]:
    result: defaultdict[str, list[MappingRow]] = defaultdict(list)
    for row in rows:
        if row.occurrences >= min_occurrences:
            result[row.codepoint].append(row)
    return dict(result)


def write_knzg57b_suggestions(
    candidate_path: Path,
    rows: Sequence[MappingRow],
    output_path: Path,
    record_id: str = "KNZg57b",
    min_occurrences: int = 3,
) -> tuple[int, int]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    candidate = {}
    if candidate_path.exists():
        payload = json.loads(candidate_path.read_text(encoding="utf-8"))
        if isinstance(payload, dict):
            candidate = payload
    record = candidate.get(record_id, {}) if isinstance(candidate, dict) else {}
    glyph_tokens = record.get("words", []) if isinstance(record, dict) else []
    mapping = codepoint_candidates(rows, min_occurrences=min_occurrences)
    total = 0
    accepted = 0
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "record_id",
                "token_index",
                "codepoint",
                "unicode_hex",
                "suggested_sign",
                "status",
                "corpus_occurrences",
                "reason",
            ]
        )
        for token_index, token in enumerate(glyph_tokens, 1):
            for char in str(token):
                if not is_linear_a_codepoint(char):
                    continue
                total += 1
                candidates = mapping.get(char, [])
                stable = [
                    row
                    for row in candidates
                    if row.sign_mapping_status == "stable"
                    and row.codepoint_mapping_status == "unique"
                ]
                if len(stable) == 1:
                    row = stable[0]
                    accepted += 1
                    writer.writerow(
                        [
                            record_id,
                            token_index,
                            char,
                            row.unicode_hex,
                            row.canonical_sign,
                            "suggested",
                            row.occurrences,
                            "unique stable mapping above occurrence gate; still provisional until epigraphic edition",
                        ]
                    )
                else:
                    writer.writerow(
                        [
                            record_id,
                            token_index,
                            char,
                            f"U+{ord(char):04X}",
                            "",
                            "withheld",
                            max((row.occurrences for row in candidates), default=0),
                            "mapping absent, thin, allographic, or catalogue-ambiguous",
                        ]
                    )
    return total, accepted


def write_results(
    rows: Sequence[MappingRow],
    manual_count: int,
    suggestion_total: int,
    suggestion_accepted: int,
    results_path: Path,
    json_path: Path,
) -> None:
    sign_groups: defaultdict[str, list[MappingRow]] = defaultdict(list)
    codepoint_groups: defaultdict[str, list[MappingRow]] = defaultdict(list)
    for row in rows:
        sign_groups[row.canonical_sign].append(row)
        codepoint_groups[row.codepoint].append(row)
    allograph_candidates = sorted(sign for sign, group in sign_groups.items() if len(group) > 1)
    aliases = sorted(f"U+{ord(codepoint):04X}" for codepoint, group in codepoint_groups.items() if len(group) > 1)

    payload = {
        "mapping_rows": len(rows),
        "canonical_signs": len(sign_groups),
        "codepoints": len(codepoint_groups),
        "allograph_candidate_signs": allograph_candidates,
        "catalogue_alias_codepoints": aliases,
        "manual_observations": manual_count,
        "knzg57b_glyphs_examined": suggestion_total,
        "knzg57b_suggestions": suggestion_accepted,
        "suggestion_training_excludes_knzg57_58": True,
    }
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "=" * 78,
        "R620 -- SIGN / ALLOGRAPH / CODEPOINT LAYER",
        "=" * 78,
        "",
        f"Exact aligned mapping rows: {len(rows)}",
        f"Canonical sign labels represented: {len(sign_groups)}",
        f"Linear A codepoints represented: {len(codepoint_groups)}",
        f"Canonical labels with >1 codepoint: {len(allograph_candidates)}",
        f"Codepoints mapped to >1 catalogue label: {len(aliases)}",
        f"Manual KN Zg 57/58 hand observations: {manual_count}",
        f"KNZg57b glyphs examined: {suggestion_total}",
        f"KNZg57b suggestions above strict gate: {suggestion_accepted}",
        "KN Zg 57/58 excluded from suggestion training: yes",
        "",
        "ALLOGRAPH-CANDIDATE LABELS (first 40)",
        "  " + (", ".join(allograph_candidates[:40]) if allograph_candidates else "none"),
        "",
        "CATALOGUE-ALIAS / AMBIGUOUS CODEPOINTS (first 40)",
        "  " + (", ".join(aliases[:40]) if aliases else "none"),
        "",
        "ADJUDICATION",
        "  The crosswalk is empirical, not a normalized sign list. A one-to-many",
        "  label mapping is an allograph candidate; a many-to-one codepoint mapping",
        "  may instead be a catalogue alias. Neither is collapsed automatically.",
        "  KNZg57b suggestions are trained with every KN Zg 57/58 record excluded and",
        "  require a unique one-to-one mapping with at least three",
        "  corpus occurrences and remain provisional until a full epigraphic edition.",
        "",
        "END R620",
    ]
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--candidate", type=Path, default=DEFAULT_CANDIDATE)
    parser.add_argument("--constraints", type=Path, default=DEFAULT_CONSTRAINTS)
    parser.add_argument("--crosswalk", type=Path, default=DEFAULT_CROSSWALK)
    parser.add_argument("--manual", type=Path, default=DEFAULT_MANUAL)
    parser.add_argument("--suggestions", type=Path, default=DEFAULT_SUGGESTIONS)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--json", type=Path, default=DEFAULT_JSON)
    return parser


def suggestion_training_corpus(
    corpus: Mapping[str, Mapping[str, Any]],
) -> dict[str, Mapping[str, Any]]:
    """Return a leakage-free corpus for KN Zg 57b sign suggestions."""

    return {
        str(record_id): record
        for record_id, record in corpus.items()
        if not str(record_id).upper().startswith(("KNZG57", "KNZG58"))
    }


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.candidate.is_file():
        raise SystemExit(f"R620: {args.candidate} is missing; START_HERE.md has the download")
    corpus = json.loads(args.corpus.read_text(encoding="utf-8"))
    if not isinstance(corpus, dict):
        raise ValueError("corpus must be a JSON object")
    rows, _signs_to_codepoints, _codepoints_to_signs = build_crosswalk(corpus)
    write_crosswalk(rows, args.crosswalk)
    training_rows, _training_signs, _training_codepoints = build_crosswalk(
        suggestion_training_corpus(corpus)
    )
    manual_count = write_manual_observations(args.constraints, args.manual)
    suggestion_total, suggestion_accepted = write_knzg57b_suggestions(
        args.candidate, training_rows, args.suggestions
    )
    write_results(
        rows,
        manual_count,
        suggestion_total,
        suggestion_accepted,
        args.results,
        args.json,
    )
    print(args.results.read_text(encoding="utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
