#!/usr/bin/env python3
"""R619: out-of-sample iconographic transfer from KN Zg 57.

The preliminary publication independently associates PA/RU with vessel signs
and KA with a textile sign on the ivory ring.  This round asks whether those
adjuncts are enriched on the same broad object classes in the *pre-existing*
corpus.  KN Zg 57 itself is excluded from the test, preventing the pictured
examples from serving as their own confirmation.

Only broad class/function evidence can be promoted.  No phonetic value,
commodity gloss, or language-family inference is licensed by this analysis.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CORPUS = ROOT / "data/lineara.xyz/inscriptions.json"
DEFAULT_CONSTRAINTS = ROOT / "data/intake/anetaki_constraints.json"
DEFAULT_RESULTS = ROOT / "analysis/r619_knzg57_iconographic_transfer_results.txt"
DEFAULT_TSV = ROOT / "reports/r619_iconographic_transfer.tsv"
DEFAULT_JSON = ROOT / "reports/r619_iconographic_transfer.json"

NUMERIC_RE = re.compile(r"^[0-9./+¼½¾⅐⅑⅒⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞]+$")
STAR_RE = re.compile(r"^\*(\d{3})(?:-[A-Z0-9]+)?$")


@dataclass(frozen=True)
class Compound:
    record_id: str
    site: str
    token: str
    base: str
    adjunct: str
    object_class: str


@dataclass(frozen=True)
class HypothesisResult:
    object_class: str
    adjunct: str
    target_hit: int
    target_other: int
    other_hit: int
    other_other: int
    odds_ratio: float
    p_value: float
    q_value: float
    target_bases: int
    total_occurrences: int
    verdict: str


def _comb(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    return math.comb(n, k)


def fisher_exact_greater(a: int, b: int, c: int, d: int) -> float:
    """One-sided Fisher exact p for enrichment in the first row."""

    if min(a, b, c, d) < 0:
        raise ValueError("contingency counts must be non-negative")
    row1 = a + b
    row2 = c + d
    col1 = a + c
    total = row1 + row2
    denominator = _comb(total, row1)
    if denominator == 0:
        return 1.0
    max_a = min(row1, col1)
    probability = 0.0
    for x in range(a, max_a + 1):
        probability += _comb(col1, x) * _comb(total - col1, row1 - x) / denominator
    return min(1.0, probability)


def benjamini_hochberg(p_values: Sequence[float]) -> list[float]:
    indexed = sorted(enumerate(p_values), key=lambda item: item[1])
    adjusted = [1.0] * len(p_values)
    running = 1.0
    for reverse_rank, (index, value) in enumerate(reversed(indexed), 1):
        rank = len(p_values) - reverse_rank + 1
        running = min(running, value * len(p_values) / rank)
        adjusted[index] = min(1.0, running)
    return adjusted


def normalize_token(value: Any) -> str:
    return str(value or "").strip().upper().replace("₀", "0").replace("₁", "1").replace("₂", "2").replace("₃", "3")


def classify_base(base: str) -> str:
    """Conservative, pre-registered broad object classes."""

    base = normalize_token(base)
    if base == "VAS":
        return "vessel"
    match = STAR_RE.fullmatch(base)
    if match and 401 <= int(match.group(1)) <= 418:
        return "vessel"
    if base in {"TELA", "TEXTILE", "*159"} or base.startswith("TELA-"):
        return "textile"
    if base in {"HIDE", "*164"}:
        return "hide"
    return "other"


def iter_transliterated_tokens(record: Mapping[str, Any]) -> Iterable[str]:
    value = record.get("transliteratedWords", [])
    if isinstance(value, str):
        value = value.split()
    if not isinstance(value, list):
        return []
    return [normalize_token(item) for item in value if normalize_token(item) not in {"", "\\N", "\n"}]


def extract_compounds(corpus: Mapping[str, Mapping[str, Any]]) -> list[Compound]:
    compounds: list[Compound] = []
    for record_id, record in corpus.items():
        # The baseline normally predates KN Zg 57; retain an explicit exclusion
        # so the test remains independent if the baseline is later refreshed.
        if str(record_id).upper().startswith("KNZG57"):
            continue
        site = str(record.get("site", ""))
        for token in iter_transliterated_tokens(record):
            if "+" not in token or NUMERIC_RE.fullmatch(token):
                continue
            parts = [part for part in token.split("+") if part]
            if len(parts) != 2:
                continue
            base, adjunct = parts
            compounds.append(
                Compound(
                    record_id=str(record_id),
                    site=site,
                    token=token,
                    base=base,
                    adjunct=adjunct,
                    object_class=classify_base(base),
                )
            )
    return compounds


def load_hypotheses(path: Path) -> list[tuple[str, str, str]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    ring = payload["documents"]["KNZg57"]["faces"]
    result: list[tuple[str, str, str]] = []
    for adjunct in ring["A"].get("secure_ligature_adjunct_examples", []):
        result.append(("vessel", normalize_token(adjunct), "KN Zg 57 face A"))
    for adjunct in ring["C"].get("secure_ligature_adjunct_examples", []):
        result.append(("textile", normalize_token(adjunct), "KN Zg 57 face C"))
    # Face D restorations are explicitly uncertain and are not in the primary
    # battery.  They remain in the evidence JSON for future sensitivity work.
    return result


def analyse_hypotheses(
    compounds: Sequence[Compound], hypotheses: Sequence[tuple[str, str, str]]
) -> list[HypothesisResult]:
    raw: list[dict[str, Any]] = []
    for object_class, adjunct, _source in hypotheses:
        target = [item for item in compounds if item.object_class == object_class]
        other = [item for item in compounds if item.object_class != object_class]
        a = sum(item.adjunct == adjunct for item in target)
        b = len(target) - a
        c = sum(item.adjunct == adjunct for item in other)
        d = len(other) - c
        odds = math.inf if b * c == 0 and a * d > 0 else (a * d / (b * c) if b * c else 0.0)
        raw.append(
            {
                "object_class": object_class,
                "adjunct": adjunct,
                "target_hit": a,
                "target_other": b,
                "other_hit": c,
                "other_other": d,
                "odds_ratio": odds,
                "p_value": fisher_exact_greater(a, b, c, d),
                "target_bases": len({item.base for item in target if item.adjunct == adjunct}),
                "total_occurrences": a + c,
            }
        )
    q_values = benjamini_hochberg([row["p_value"] for row in raw]) if raw else []
    results: list[HypothesisResult] = []
    for row, q_value in zip(raw, q_values):
        powered = (
            row["target_hit"] >= 2
            and row["target_hit"] + row["target_other"] >= 5
            and row["other_hit"] + row["other_other"] >= 10
        )
        if powered and q_value <= 0.05 and row["odds_ratio"] > 1 and row["target_bases"] >= 2:
            verdict = "CANDIDATE_BROAD_CLASS_NEEDS_CLUSTER_TEST"
        elif powered and q_value <= 0.05 and row["odds_ratio"] > 1:
            verdict = "ENRICHED_SINGLE_BASE_ONLY"
        elif not powered:
            verdict = "UNDERPOWERED"
        else:
            verdict = "NO_ENRICHMENT"
        results.append(HypothesisResult(q_value=q_value, verdict=verdict, **row))
    return results


def write_outputs(
    compounds: Sequence[Compound],
    hypotheses: Sequence[tuple[str, str, str]],
    results: Sequence[HypothesisResult],
    results_path: Path,
    tsv_path: Path,
    json_path: Path,
) -> None:
    tsv_path.parent.mkdir(parents=True, exist_ok=True)
    source_by_key = {(object_class, adjunct): source for object_class, adjunct, source in hypotheses}
    with tsv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "object_class",
                "adjunct",
                "iconographic_source",
                "target_hit",
                "target_other",
                "other_hit",
                "other_other",
                "odds_ratio",
                "p_value",
                "q_value",
                "distinct_target_bases",
                "verdict",
            ]
        )
        for row in results:
            writer.writerow(
                [
                    row.object_class,
                    row.adjunct,
                    source_by_key[(row.object_class, row.adjunct)],
                    row.target_hit,
                    row.target_other,
                    row.other_hit,
                    row.other_other,
                    "inf" if math.isinf(row.odds_ratio) else f"{row.odds_ratio:.6g}",
                    f"{row.p_value:.8g}",
                    f"{row.q_value:.8g}",
                    row.target_bases,
                    row.verdict,
                ]
            )

    json_payload = {
        "compound_tokens": len(compounds),
        "compound_types": len({item.token for item in compounds}),
        "object_class_counts": dict(Counter(item.object_class for item in compounds)),
        "results": [row.__dict__ for row in results],
        "firewall": "broad class/function only; no phonetic, lexical, or affiliation inference",
    }
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(json_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "=" * 78,
        "R619 -- KN Zg 57 ICONOGRAPHIC TRANSFER TO THE FROZEN CORPUS",
        "=" * 78,
        "",
        f"Baseline compound occurrences: {len(compounds)}",
        f"Baseline compound types: {len({item.token for item in compounds})}",
        "KN Zg 57 records excluded from the statistical corpus: yes",
        "Primary hypotheses: PA/RU -> vessel class; KA -> textile class",
        "Uncertain face-D hide restorations excluded from the primary battery: yes",
        "",
        "RESULTS",
    ]
    for row in results:
        odds = "inf" if math.isinf(row.odds_ratio) else f"{row.odds_ratio:.3f}"
        lines.append(
            f"  {row.adjunct:>4} on {row.object_class:<8}  table="
            f"[{row.target_hit},{row.target_other};{row.other_hit},{row.other_other}] "
            f"OR={odds} token_p={row.p_value:.6g} token_q={row.q_value:.6g} "
            f"bases={row.target_bases} -> {row.verdict}"
        )
    lines.extend(
        [
            "",
            "TOKEN-DEPENDENCE GUARD",
            "  Fisher p/q values use compound-token cells and are descriptive screening",
            "  statistics: repeated spellings on one base or document are not independent.",
            "  No semantic promotion can rely on them unless the >=2 target-base gate",
            "  also passes and a document/base-clustered follow-up reproduces the effect.",
            "",
            "ADJUDICATION",
            "  A pictorial association is treated as an independently generated class",
            "  hypothesis and tested against old corpus compounds. Significance alone is",
            "  insufficient: candidate status requires power and recurrence on at least two",
            "  independently classified target bases. A single-base enrichment remains a",
            "  local spelling fact, not a semantic decipherment.",
            "",
            "  No result here licenses a word meaning, sound value, or language-family",
            "  update. The descriptive-versus-affiliation firewall remains absolute.",
            "",
            "END R619",
        ]
    )
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--constraints", type=Path, default=DEFAULT_CONSTRAINTS)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--tsv", type=Path, default=DEFAULT_TSV)
    parser.add_argument("--json", type=Path, default=DEFAULT_JSON)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    corpus = json.loads(args.corpus.read_text(encoding="utf-8"))
    if not isinstance(corpus, dict):
        raise ValueError("corpus must be a JSON object")
    compounds = extract_compounds(corpus)
    hypotheses = load_hypotheses(args.constraints)
    results = analyse_hypotheses(compounds, hypotheses)
    write_outputs(compounds, hypotheses, results, args.results, args.tsv, args.json)
    print(args.results.read_text(encoding="utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
