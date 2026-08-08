#!/usr/bin/env python3
"""R626: rerun r625 after removing epigraphically uncertain documents.

The audit is intentionally conservative: if an external uncertainty or
divergence table mentions a corpus document, the entire physical object
is removed in that scenario.  This prevents one damaged sign or editorial
segmentation from driving a putative morphological result.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import re
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
R625_PATH = ROOT / "analysis/r625_suffix_paradigm_network.py"
BASELINE_PATH = ROOT / "reports/r625/suffix_paradigm_network.json"
OUT_TXT = ROOT / "analysis/r626_morphology_uncertainty_audit_results.txt"
OUT_JSON = ROOT / "reports/r626/morphology_uncertainty_audit.json"
OUT_TSV = ROOT / "reports/r626/scenario_candidates.tsv"

spec = importlib.util.spec_from_file_location("r625", R625_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError("Cannot import r625")
r625 = importlib.util.module_from_spec(spec)
import sys
sys.modules[spec.name] = r625
spec.loader.exec_module(r625)

def norm(value: str) -> str:
    return re.sub(r"[^A-Z0-9*]", "", value.upper())

def artifact_map(records):
    return {norm(r.doc): r.artifact for r in records}

def match_docs(path: Path, known: dict[str, str]) -> set[str]:
    if not path.exists():
        return set()
    hits: set[str] = set()
    with path.open(encoding="utf-8", errors="replace", newline="") as handle:
        sample = handle.read(4096)
        handle.seek(0)
        delimiter = "\t" if sample.count("\t") >= sample.count(",") else ","
        reader = csv.reader(handle, delimiter=delimiter)
        for row in reader:
            for cell in row:
                compact = norm(cell)
                if compact in known:
                    hits.add(known[compact])
                    continue
                # Cells often include line/sign offsets after the siglum.
                for doc, artifact in known.items():
                    if len(doc) >= 4 and compact.startswith(doc) and (
                        len(compact) == len(doc) or compact[len(doc):len(doc)+1].isdigit()
                    ):
                        hits.add(artifact)
    return hits

def scenario_result(records, excluded: set[str], permutations: int):
    retained = [r for r in records if r.artifact not in excluded]
    r625.N_PERM = permutations
    result = r625.analyse(retained, r625.build_occurrences(retained))
    result["records_retained"] = len(retained)
    result["artifacts_excluded"] = len(excluded)
    return result

def row_map(result):
    return {row["ending"]: row for row in result["rows"]}

def main() -> None:
    records, corpus_diag = r625.load_records()
    known = artifact_map(records)
    external = ROOT / "data/external/zolden"
    sources = {
        "underdots": external / "underdots.tsv",
        "divergences": external / "divergences.tsv",
        "errata": external / "errata_lineara_v1.tsv",
    }
    exclusions = {name: match_docs(path, known) for name, path in sources.items()}
    union = set().union(*exclusions.values()) if exclusions else set()

    sigla_docs = match_docs(external / "sigla_docs.tsv", known)
    all_artifacts = {r.artifact for r in records}
    strict_exclusion = union | (all_artifacts - sigla_docs) if sigla_docs else union

    baseline = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    baseline_rows = row_map(baseline)
    fixed = sorted(set(["TE", "JE", "TI"] + baseline.get("promotions", [])))
    scenarios = {
        "baseline_reproduction": set(),
        "remove_underdotted": exclusions["underdots"],
        "remove_source_divergences": exclusions["divergences"],
        "remove_candidate_errata": exclusions["errata"],
        "remove_union": union,
        "strict_sigla_consensus": strict_exclusion,
    }
    results = {}
    for name, excluded in scenarios.items():
        # The baseline and every exclusion scenario use the same reduced
        # finalizer budget for comparable Monte Carlo error.
        results[name] = scenario_result(records, excluded, 10_000)

    comparison = []
    for ending in fixed:
        item = {"ending": ending, "scenarios": {}}
        for name, result in results.items():
            row = row_map(result).get(ending)
            item["scenarios"][name] = row
        available = [row for row in item["scenarios"].values() if row]
        baseline_row = baseline_rows.get(ending)
        item["baseline_original"] = baseline_row
        item["direction_stable"] = bool(available) and all(
            (row["final_rate"] >= 0.5 or row["numeral_rate"] <= 0.25)
            for row in available
        )
        item["paradigm_survives_union"] = bool(item["scenarios"].get("remove_union")) and (
            item["scenarios"]["remove_union"]["q_paradigm"] < 0.10
        )
        item["strict_consensus_survives"] = bool(item["scenarios"].get("strict_sigla_consensus")) and (
            item["scenarios"]["strict_sigla_consensus"]["q_paradigm"] < 0.10
        )
        item["robust_function_candidate"] = (
            bool(baseline_row)
            and baseline_row.get("promotion_gate", False)
            and item["paradigm_survives_union"]
            and item["strict_consensus_survives"]
            and item["direction_stable"]
        )
        comparison.append(item)

    triplet_docs = {"ZA9", "ZA10A", "THEZB6"}
    triplet_artifacts = {known[norm(doc)] for doc in triplet_docs if norm(doc) in known}
    triplet_flags = {
        source: sorted(triplet_artifacts & docs)
        for source, docs in {**exclusions, "union": union}.items()
    }

    payload = {
        "corpus": corpus_diag,
        "external_sources": {k: str(v.relative_to(ROOT)) for k, v in sources.items()},
        "exclusion_counts": {k: len(v) for k, v in exclusions.items()},
        "union_exclusions": len(union),
        "sigla_artifacts": len(sigla_docs),
        "strict_exclusions": len(strict_exclusion),
        "scenarios": results,
        "candidate_comparison": comparison,
        "a_ta_na_triplet_uncertainty": triplet_flags,
        "robust_candidates": [x["ending"] for x in comparison if x["robust_function_candidate"]],
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "ROUND r626 — UNCERTAINTY-ROBUST MORPHOLOGY AUDIT",
        "=" * 78,
        "",
        "DESIGN",
        "-" * 78,
        "Rerun the complete r625 candidate analysis after excluding whole physical",
        "objects mentioned in independent underdot, source-divergence, or errata",
        "tables. A strict scenario additionally retains only SigLA-represented",
        "objects. Each scenario uses 10,000 length-conditioned permutations.",
        "",
        "EXCLUSIONS",
        "-" * 78,
    ]
    for name, count in payload["exclusion_counts"].items():
        lines.append(f"{name}: {count} physical artifacts")
    lines += [
        f"union: {len(union)} physical artifacts",
        f"SigLA-represented: {len(sigla_docs)} physical artifacts",
        f"strict scenario exclusions: {len(strict_exclusion)} physical artifacts",
        "",
        "FIXED CANDIDATE SENSITIVITY",
        "-" * 78,
    ]
    for item in comparison:
        lines.append(f"-{item['ending']}")
        for name in scenarios:
            row = item["scenarios"].get(name)
            if not row:
                lines.append(f"  {name}: below eligibility threshold")
            else:
                lines.append(
                    f"  {name}: types={row['types']}, occ={row['occurrences']}, "
                    f"bare={row['bare_stems']}, alt={row['alternant_stems']}, "
                    f"q_par={row['q_paradigm']:.6g}, q_final={row['q_final']:.6g}, "
                    f"q_num={row['q_num_deplete']:.6g}, gate={'PASS' if row['promotion_gate'] else '-'}"
                )
        lines.append(
            "  uncertainty-robust function gate: "
            + ("PASS" if item["robust_function_candidate"] else "FAIL")
        )
    lines += [
        "",
        "A-TA-NA / -TE / -JE TRIPLET",
        "-" * 78,
    ]
    for source, flagged in triplet_flags.items():
        lines.append(f"{source}: {', '.join(flagged) if flagged else 'no triplet artifact flagged'}")
    lines += ["", "VERDICT", "-" * 78]
    if payload["robust_candidates"]:
        lines.append(
            "Candidates surviving the original promotion gate, the union exclusion, "
            "and strict SigLA consensus: " + ", ".join("-" + x for x in payload["robust_candidates"])
        )
    else:
        lines.append("No new candidate survives every original and uncertainty-robust promotion gate.")
    lines += [
        "This audit can strengthen segmentation/function only. It cannot establish a",
        "specific grammatical case, phonetic value, lexical gloss, or affiliation.",
    ]
    OUT_TXT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    cols = ["ending", "scenario", "types", "occurrences", "bare_stems", "alternant_stems", "q_paradigm", "q_final", "q_num_deplete", "promotion_gate"]
    with OUT_TSV.open("w", encoding="utf-8") as handle:
        handle.write("\t".join(cols) + "\n")
        for item in comparison:
            for name in scenarios:
                row = item["scenarios"].get(name)
                if row:
                    values = [item["ending"], name] + [row[c] for c in cols[2:]]
                    handle.write("\t".join(map(str, values)) + "\n")
    print(OUT_TXT.read_text(encoding="utf-8"))

if __name__ == "__main__":
    main()
