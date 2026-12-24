#!/usr/bin/env python3
"""R659: classify the highest-burden mapped *NNN signs by distributional ecology.

R658 shows that most clean-core numbered signs are already codepoint-mapped.
This round asks which mapped signs are mobile components of many different
strings and which are support-restricted label bases.  The classification is
an explicit descriptive gate, not a phonetic decipherment.

Since R757 (2026-12-24) the page begins with a note on what became of these signs
(NOTE).  The results file and the reports did not change.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
R658 = ROOT / "reports/r658/clean_core_sign_catalogue_audit.json"
R655 = ROOT / "reports/r655/clean_core.json"
OUT_JSON = ROOT / "reports/r659/numbered_sign_ecology_priority.json"
OUT_TSV = ROOT / "reports/r659/numbered_sign_ecology_priority.tsv"
OUT_MD = ROOT / "SIGN_PRIORITY.md"
MANUAL_MARKER = "<!-- manual sections below are preserved by r659 -->"
OUT_PRED = ROOT / "reports/r659/P39_numbered_sign_ecology_prediction.json"
OUT_RESULTS = ROOT / "analysis/r659_numbered_sign_ecology_priority_results.txt"

# What became of these signs; written at the head of the page.
NOTE = (
    "> **Rounds R658 and R659 (August 2026), counted on the uncorrected text. Three ways to the sounds "
    "of these signs have been tried since; none led to one (R752; [`PAPER.md`](PAPER.md), section 5).**"
)
EXPECTED_HIGH_BURDEN = {"*118", "*301", "*306", "*314", "*333", "*47", "*805"}


def classify(profile: dict[str, Any]) -> str:
    positions = set(profile["position_counts"])
    if (
        profile["clean_token_types"] >= 3
        and profile["clean_sites"] >= 2
        and profile["clean_supports"] >= 2
        and len(positions) >= 2
    ):
        return "MOBILE_COMPOSITIONAL_SIGN_CANDIDATE"
    if (
        profile["clean_token_types"] >= 3
        and profile["clean_sites"] >= 2
        and profile["clean_supports"] >= 2
        and positions <= {"INITIAL"}
    ):
        return "INITIAL_COMPOSITIONAL_BASE_CANDIDATE"
    if (
        profile["clean_sites"] == 1
        and profile["clean_supports"] == 1
        and positions <= {"INITIAL", "SOLE"}
    ):
        return "SUPPORT_RESTRICTED_LABEL_BASE_CANDIDATE"
    return "DISTRIBUTIONALLY_UNRESOLVED"


def analyse() -> dict[str, Any]:
    source = json.loads(R658.read_text(encoding="utf-8"))
    profiles = [row for row in source["profiles"] if row["mapped_in_r620"]]
    high = [row for row in profiles if row["clean_sign_occurrences"] >= 3]
    if {row["sign"] for row in high} != EXPECTED_HIGH_BURDEN:
        raise SystemExit("ABORT: high-burden sign inventory drift")

    rows = []
    for profile in high:
        rows.append({
            "sign": profile["sign"],
            "codepoints": profile["codepoints"],
            "clean_sign_occurrences": profile["clean_sign_occurrences"],
            "clean_token_occurrences": profile["clean_token_occurrences"],
            "clean_token_types": profile["clean_token_types"],
            "clean_sites": profile["clean_sites"],
            "clean_supports": profile["clean_supports"],
            "positions": sorted(profile["position_counts"]),
            "aligned_corpus_occurrences": profile["aligned_corpus_occurrences"],
            "aligned_corpus_documents": profile["aligned_corpus_documents"],
            "aligned_corpus_sites": profile["aligned_corpus_sites"],
            "class": classify(profile),
            "value_status": "UNVALUED",
        })
    rows.sort(key=lambda row: (-row["clean_token_occurrences"], row["sign"]))

    all_profiles = sorted(profiles, key=lambda row: (-row["clean_token_occurrences"], row["sign"]))
    clean = json.loads(R655.read_text(encoding="utf-8"))
    star_token_signs = []
    import re
    star_re = re.compile(r"\*\d+[A-Z]?")
    for item in clean["tokens"]:
        signs = set(star_re.findall(str(item["token"])))
        if signs:
            star_token_signs.append(signs)
    if len(star_token_signs) != 84:
        raise SystemExit("ABORT: expected 84 star-bearing clean-core tokens")
    coverage = {}
    for n in (1, 4, 7, 10):
        chosen = {row["sign"] for row in all_profiles[:n]}
        coverage[str(n)] = sum(bool(signs & chosen) for signs in star_token_signs)
    if coverage != {"1": 12, "4": 27, "7": 36, "10": 42}:
        raise SystemExit(f"ABORT: top-sign token coverage drifted: {coverage}")

    expected_classes = {
        "*301": "MOBILE_COMPOSITIONAL_SIGN_CANDIDATE",
        "*306": "MOBILE_COMPOSITIONAL_SIGN_CANDIDATE",
        "*118": "MOBILE_COMPOSITIONAL_SIGN_CANDIDATE",
        "*314": "MOBILE_COMPOSITIONAL_SIGN_CANDIDATE",
        "*47": "MOBILE_COMPOSITIONAL_SIGN_CANDIDATE",
        "*333": "INITIAL_COMPOSITIONAL_BASE_CANDIDATE",
        "*805": "SUPPORT_RESTRICTED_LABEL_BASE_CANDIDATE",
    }
    found_classes = {row["sign"]: row["class"] for row in rows}
    if found_classes != expected_classes:
        raise SystemExit(f"ABORT: ecology-class gate drifted: {found_classes}")

    return {
        "round": "r659",
        "status": "PASS",
        "high_burden_threshold": "at least three clean-core sign occurrences",
        "high_burden_signs": rows,
        "top_sign_token_coverage": coverage,
        "star_bearing_clean_tokens": 84,
        "top_10_token_coverage": 42,
        "top_10_token_coverage_pct": 50.0,
        "interpretation": {
            "mobile": ["*301", "*306", "*118", "*314", "*47"],
            "initial_base": ["*333"],
            "support_restricted": ["*805"],
        },
        "verdict": "MAPPED_NUMBERED_SIGNS_SPLIT_INTO_MOBILE_AND_SUPPORT_RESTRICTED_CLASSES",
        "promotion": "sign-function class candidates only; all values remain unknown",
    }


def write_outputs(result: dict[str, Any]) -> None:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = [
        "sign", "codepoints", "clean_sign_occurrences", "clean_token_occurrences",
        "clean_token_types", "clean_sites", "clean_supports", "positions",
        "aligned_corpus_occurrences", "aligned_corpus_documents", "aligned_corpus_sites",
        "class", "value_status",
    ]
    with OUT_TSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for row in result["high_burden_signs"]:
            writer.writerow({
                key: json.dumps(row[key], ensure_ascii=False) if isinstance(row[key], list) else row[key]
                for key in fields
            })

    pred = {
        "prediction_id": "P39",
        "registered_by": "r659",
        "status": "LIVE_FUTURE_EVIDENCE",
        "predictions": [
            {
                "signs": ["*301", "*306", "*118", "*314", "*47"],
                "expected": "new secure occurrences continue to span supports/sites and occur compositionally inside multi-sign strings",
                "failure": "authoritative collation resolves a sign label as multiple unrelated palaeographic signs or confines it to one support-specific object class",
            },
            {
                "signs": ["*805"],
                "expected": "next secure occurrence remains a Khania-roundel/category-label context",
                "failure": "secure independent occurrence in an unrelated support and syntactic ecology",
            },
        ],
        "claim_ceiling": "distributional sign-function class; never sound or English meaning",
    }
    OUT_PRED.write_text(json.dumps(pred, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md = [
        "# NUMBERED-SIGN PRIORITY — R658/R659",
        "",
        NOTE,
        "",
        "The clean frontier is not blocked uniformly. R620 already codepoint-maps ",
        "48 of its 55 numbered sign IDs. The first priority is therefore value and ",
        "function for recurrent mapped signs; only seven singleton signs still need ",
        "basic crosswalk completion.",
        "",
        "## High-burden mapped signs",
        "",
        "| sign | clean tokens | corpus aligned occurrences | sites | supports | positions | class |",
        "|---|---:|---:|---:|---:|---|---|",
    ]
    for row in result["high_burden_signs"]:
        md.append(
            f"| `{row['sign']}` | {row['clean_token_occurrences']} | "
            f"{row['aligned_corpus_occurrences']} | {row['clean_sites']} | "
            f"{row['clean_supports']} | {', '.join(row['positions'])} | {row['class']} |"
        )
    md += [
        "",
        "The top ten mapped signs occur in **42 of 84** star-bearing clean-core ",
        "token occurrences. Securing their values or broad functions would give at ",
        "least one internal anchor to half of that frontier; it would not by itself ",
        "translate those tokens.",
        "",
        "### True R620 crosswalk gaps",
        "",
        "`*347`, `*356`, `*357`, `*359`, `*360`, `*801`, `*809`.",
        "",
        "All seven are singleton gaps. They are the material best suited to RILA-S1 ",
        "sign tables and plate collation. The recurrent mapped signs are instead ",
        "suited to distributional, allographic and biscriptal testing.",
        "",
    ]
    # Preserve hand-written sections appended after the marker (they are not
    # generated here; rerunning the round must not clobber them).
    generated = "\n".join(md)
    if OUT_MD.exists():
        existing = OUT_MD.read_text(encoding="utf-8")
        if MANUAL_MARKER in existing:
            generated = generated.rstrip("\n") + "\n\n" + existing[existing.index(MANUAL_MARKER):]
    OUT_MD.write_text(generated, encoding="utf-8")

    lines = [
        "=" * 78,
        "R659 -- NUMBERED-SIGN ECOLOGY AND PRIORITY",
        "=" * 78,
        "STATUS: PASS",
        "",
        "High-burden mapped signs (>=3 clean-core sign occurrences): 7",
    ]
    for row in result["high_burden_signs"]:
        lines.append(
            f"  {row['sign']:<6} clean_tokens={row['clean_token_occurrences']:<2} "
            f"aligned_occ={row['aligned_corpus_occurrences']:<3} "
            f"sites={row['clean_sites']} supports={row['clean_supports']} "
            f"positions={','.join(row['positions']):<20} {row['class']}"
        )
    lines += [
        "",
        "PRIORITY RESULT",
        "  *301, *306, *118, *314 and *47 are mobile compositional sign",
        "  candidates: multiple token types, sites, supports and positions.",
        "  *333 is a recurrent initial compositional base candidate.",
        "  *805 is a Khania-roundel-restricted label-base candidate.",
        "",
        "Top 10 mapped signs touch 42/84 star-bearing clean-core tokens (50%).",
        "The next decipherment target is therefore a small recurrent sign set, not",
        "55 equally opaque catalogue entries. All signs remain unvalued; P39 freezes",
        "the distributional replication test for new evidence.",
        "=" * 78,
    ]
    OUT_RESULTS.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    result = analyse()
    write_outputs(result)
    print(OUT_RESULTS.read_text(encoding="utf-8"), end="")


if __name__ == "__main__":
    main()
