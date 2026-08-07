#!/usr/bin/env python3
"""R621: recurrence-gated lexical work after external corpus growth.

This round does not run another unconstrained cognate sweep.  It identifies
forms whose attestation count changed enough to make a previously impossible
internal test possible, evaluates six explicit promotion gates, and produces a
queue for function-level or lexical follow-up.

A READ is never promoted automatically.  Even a row passing all six gates is
only a human-review candidate because epigraphic and comparative-linguistic
judgement cannot be reduced to a frequency crossing.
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
DEFAULT_BASELINE = ROOT / "data/lineara.xyz/inscriptions.json"
DEFAULT_CANDIDATE = ROOT / "data/intake/upstream/inscriptions.json"
DEFAULT_DELTA = ROOT / "reports/r617_corpus_delta.json"
DEFAULT_ALLOGRAPHS = ROOT / "data/allographs/sign_codepoint_crosswalk.tsv"
DEFAULT_HYPOTHESES = ROOT / "data/intake/lexical_hypotheses.tsv"
DEFAULT_QUEUE = ROOT / "data/lexical_unlock_queue.tsv"
DEFAULT_RESULTS = ROOT / "analysis/r621_recurrence_unlock_results.txt"
DEFAULT_JSON = ROOT / "reports/r621_recurrence_unlock.json"

SUBSCRIPT_TRANSLATION = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
NUMERIC_RE = re.compile(r"^[0-9./+¼½¾⅐⅑⅒⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞]+$")
STAR_RE = re.compile(r"\*\d")
UNCERTAIN_VALUE_RE = re.compile(r"(?:RA2|PA3|[A-Z]+[2-9])(?:-|$)")
STRUCTURAL = {"", "\n", "\\N", ".", "..", "...", "𐄀", "𐄁", "—", "-"}


@dataclass(frozen=True)
class CandidateRow:
    token: str
    baseline_count: int
    candidate_count: int
    crossed: tuple[int, ...]
    documents: int
    sites: int
    context_signatures: int
    gate1_secure_sign_identity: bool
    gate2_defensible_sign_values: bool
    gate3_internal_paradigm: bool
    gate4_two_correspondences_one_rule: bool
    gate5_look_elsewhere_control: bool
    gate6_held_out_prediction: bool
    verdict: str
    blockers: str


def normalize_token(value: Any) -> str:
    token = unicodedata.normalize("NFKC", str(value or "")).translate(SUBSCRIPT_TRANSLATION)
    return token.strip().upper()


def iter_tokens(record: Mapping[str, Any]) -> list[str]:
    raw = record.get("transliteratedWords", [])
    if isinstance(raw, str):
        raw = raw.split()
    if not isinstance(raw, list):
        return []
    result = []
    for item in raw:
        token = normalize_token(item)
        if token in STRUCTURAL or NUMERIC_RE.fullmatch(token):
            continue
        if not (re.search(r"[A-Z]", token) or STAR_RE.search(token)):
            continue
        result.append(token)
    return result


def corpus_counts(corpus: Mapping[str, Mapping[str, Any]]) -> Counter[str]:
    result: Counter[str] = Counter()
    for record in corpus.values():
        result.update(iter_tokens(record))
    return result


def contexts_for_token(corpus: Mapping[str, Mapping[str, Any]], target: str) -> tuple[set[str], set[str], set[str]]:
    documents: set[str] = set()
    sites: set[str] = set()
    signatures: set[str] = set()
    for record_id, record in corpus.items():
        tokens = iter_tokens(record)
        for index, token in enumerate(tokens):
            if token != target:
                continue
            documents.add(str(record_id))
            if record.get("site"):
                sites.add(str(record.get("site")))
            previous = classify_context_token(tokens[index - 1]) if index else "START"
            following = classify_context_token(tokens[index + 1]) if index + 1 < len(tokens) else "END"
            signatures.add(f"{previous}>{following}")
    return documents, sites, signatures


def classify_context_token(token: str) -> str:
    if NUMERIC_RE.fullmatch(token):
        return "NUM"
    if "+" in token or token.startswith("*"):
        return "LOGO/CLASS"
    if "-" in token:
        return "WORD"
    return "SHORT"


def load_stable_signs(path: Path) -> set[str]:
    if not path.exists():
        return set()
    stable: set[str] = set()
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        for row in reader:
            if (
                (row.get("sign_mapping_status") or "") == "stable"
                and (row.get("codepoint_mapping_status") or "") == "unique"
            ):
                stable.add(normalize_token(row.get("canonical_sign", "")))
    return stable


def split_units(token: str) -> list[str]:
    if "+" in token:
        return [token]
    return [part for part in token.split("-") if part]


def load_hypotheses(path: Path) -> dict[str, dict[str, str]]:
    if not path.exists():
        return {}
    result: dict[str, dict[str, str]] = {}
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if not reader.fieldnames:
            return {}
        for row in reader:
            token = normalize_token(row.get("token", ""))
            if token:
                result[token] = {key: (value or "").strip() for key, value in row.items()}
    return result


def hypothesis_gates(row: Mapping[str, str]) -> tuple[bool, bool, bool]:
    correspondences = [item.strip() for item in row.get("correspondences", "").split(";") if item.strip()]
    sound_rule = row.get("sound_rule", "").strip()
    gate4 = len(correspondences) >= 2 and bool(sound_rule)
    try:
        search_space = int(row.get("search_space_size", "0") or 0)
        adjusted_p = float(row.get("adjusted_p", "1") or 1)
    except ValueError:
        search_space = 0
        adjusted_p = 1.0
    gate5 = search_space > 0 and adjusted_p <= 0.05 and bool(row.get("correction_method", "").strip())
    gate6 = (
        bool(row.get("held_out_prediction", "").strip())
        and row.get("held_out_result", "").strip().lower() == "pass"
    )
    return gate4, gate5, gate6


def candidate_items(delta: Mapping[str, Any], baseline_counts: Counter[str], candidate_counts: Counter[str]) -> list[tuple[str, int, int, tuple[int, ...]]]:
    result: dict[str, tuple[int, int, tuple[int, ...]]] = {}
    for row in delta.get("threshold_crossings", []):
        token = normalize_token(row.get("token_type", ""))
        if not token:
            continue
        result[token] = (
            int(row.get("baseline_count", baseline_counts.get(token, 0))),
            int(row.get("candidate_count", candidate_counts.get(token, 0))),
            tuple(int(value) for value in row.get("crossed", [])),
        )

    # Ensure the new-object vocabulary is still visible when no standard
    # threshold is crossed: a 0->1 or 1->2 increase can be the evidence needed
    # for palaeographic or function-level work, though never for a READ.
    for token, count in candidate_counts.items():
        before = baseline_counts.get(token, 0)
        if count > before and token not in result:
            result[token] = (before, count, tuple())
    return [
        (token, before, after, crossed)
        for token, (before, after, crossed) in sorted(
            result.items(), key=lambda item: (-(item[1][1] - item[1][0]), -item[1][1], item[0])
        )
    ]


def evaluate_candidates(
    items: Sequence[tuple[str, int, int, tuple[int, ...]]],
    candidate_corpus: Mapping[str, Mapping[str, Any]],
    stable_signs: set[str],
    hypotheses: Mapping[str, Mapping[str, str]],
) -> list[CandidateRow]:
    rows: list[CandidateRow] = []
    for token, before, after, crossed in items:
        documents, sites, signatures = contexts_for_token(candidate_corpus, token)
        units = split_units(token)
        gate1 = (
            bool(units)
            and not any(marker in token for marker in ("?", "[", "]"))
            and all(unit in stable_signs for unit in units)
        )
        gate2 = (
            gate1
            and not STAR_RE.search(token)
            and not UNCERTAIN_VALUE_RE.search(token)
            and all(re.fullmatch(r"[A-Z]+", unit) for unit in units)
        )
        gate3 = after >= 3 and len(documents) >= 2 and len(signatures) >= 2
        gate4, gate5, gate6 = hypothesis_gates(hypotheses.get(token, {}))
        gates = [gate1, gate2, gate3, gate4, gate5, gate6]
        blockers = [f"G{index}" for index, passed in enumerate(gates, 1) if not passed]
        if all(gates):
            verdict = "READ_CANDIDATE_HUMAN_REVIEW"
        elif gate1 and gate3:
            verdict = "FUNCTION_RETEST_ELIGIBLE"
        elif after > before:
            verdict = "NEW_EVIDENCE_DATA_BOUNDED"
        else:
            verdict = "NO_UNLOCK"
        rows.append(
            CandidateRow(
                token=token,
                baseline_count=before,
                candidate_count=after,
                crossed=crossed,
                documents=len(documents),
                sites=len(sites),
                context_signatures=len(signatures),
                gate1_secure_sign_identity=gate1,
                gate2_defensible_sign_values=gate2,
                gate3_internal_paradigm=gate3,
                gate4_two_correspondences_one_rule=gate4,
                gate5_look_elsewhere_control=gate5,
                gate6_held_out_prediction=gate6,
                verdict=verdict,
                blockers=",".join(blockers),
            )
        )
    return rows


def write_outputs(rows: Sequence[CandidateRow], queue_path: Path, results_path: Path, json_path: Path) -> None:
    queue_path.parent.mkdir(parents=True, exist_ok=True)
    with queue_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "token",
                "baseline_count",
                "candidate_count",
                "crossed_thresholds",
                "documents",
                "sites",
                "context_signatures",
                "gate1_secure_sign_identity",
                "gate2_defensible_sign_values",
                "gate3_internal_paradigm",
                "gate4_two_correspondences_one_rule",
                "gate5_look_elsewhere_control",
                "gate6_held_out_prediction",
                "verdict",
                "blockers",
            ]
        )
        for row in rows:
            writer.writerow(
                [
                    row.token,
                    row.baseline_count,
                    row.candidate_count,
                    ",".join(map(str, row.crossed)),
                    row.documents,
                    row.sites,
                    row.context_signatures,
                    int(row.gate1_secure_sign_identity),
                    int(row.gate2_defensible_sign_values),
                    int(row.gate3_internal_paradigm),
                    int(row.gate4_two_correspondences_one_rule),
                    int(row.gate5_look_elsewhere_control),
                    int(row.gate6_held_out_prediction),
                    row.verdict,
                    row.blockers,
                ]
            )

    verdict_counts = Counter(row.verdict for row in rows)
    payload = {
        "candidates": [row.__dict__ for row in rows],
        "verdict_counts": dict(verdict_counts),
        "automatic_read_promotions": 0,
    }
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "=" * 78,
        "R621 -- RECURRENCE-GATED LEXICAL UNLOCK",
        "=" * 78,
        "",
        f"Forms with increased evidence examined: {len(rows)}",
        f"Standard threshold crossings: {sum(bool(row.crossed) for row in rows)}",
        f"Function-retest eligible: {verdict_counts.get('FUNCTION_RETEST_ELIGIBLE', 0)}",
        f"READ candidates requiring human review: {verdict_counts.get('READ_CANDIDATE_HUMAN_REVIEW', 0)}",
        "Automatic READ promotions: 0",
        "",
        "TOP EVIDENCE CHANGES",
    ]
    for row in rows[:30]:
        lines.append(
            f"  {row.token:<24} {row.baseline_count:>3}->{row.candidate_count:<3} "
            f"cross={','.join(map(str, row.crossed)) or '-':<8} docs={row.documents:<3} "
            f"ctx={row.context_signatures:<2} {row.verdict} blockers={row.blockers or '-'}"
        )
    lines.extend(
        [
            "",
            "SIX-GATE POLICY",
            "  G1 secure sign identity; G2 independently defensible sign values;",
            "  G3 repeated internal paradigm; G4 two independent correspondences under",
            "  one sound rule; G5 declared search space and multiple-testing correction;",
            "  G6 held-out semantic/distributional prediction.",
            "",
            "  Frequency is an unlock condition, not evidence of meaning. New recurrence",
            "  can justify a function-level test even when lexical gates remain closed.",
            "  No external comparand sweep was run, and no affiliation posterior moved.",
            "",
            "END R621",
        ]
    )
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE)
    parser.add_argument("--candidate", type=Path, default=DEFAULT_CANDIDATE)
    parser.add_argument("--delta", type=Path, default=DEFAULT_DELTA)
    parser.add_argument("--allographs", type=Path, default=DEFAULT_ALLOGRAPHS)
    parser.add_argument("--hypotheses", type=Path, default=DEFAULT_HYPOTHESES)
    parser.add_argument("--queue", type=Path, default=DEFAULT_QUEUE)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--json", type=Path, default=DEFAULT_JSON)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
    candidate = json.loads(args.candidate.read_text(encoding="utf-8"))
    delta = json.loads(args.delta.read_text(encoding="utf-8"))
    if not isinstance(baseline, dict) or not isinstance(candidate, dict):
        raise ValueError("baseline and candidate corpora must be JSON objects")
    baseline_counts = corpus_counts(baseline)
    candidate_counts = corpus_counts(candidate)
    items = candidate_items(delta, baseline_counts, candidate_counts)
    stable_signs = load_stable_signs(args.allographs)
    hypotheses = load_hypotheses(args.hypotheses)
    rows = evaluate_candidates(items, candidate, stable_signs, hypotheses)
    write_outputs(rows, args.queue, args.results, args.json)
    print(args.results.read_text(encoding="utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
