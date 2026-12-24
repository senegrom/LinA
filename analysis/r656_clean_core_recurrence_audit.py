#!/usr/bin/env python3
"""R656: audit exact recurrence inside R655's 93-token clean core.

R559's registered recurrence feature marks types with frequency >= 3.  The
open-and-opaque residue therefore contains types with frequency one *or two*;
"open" is a threshold term, not a synonym for hapax.  R646 and R655 described
that set as corpus-unrepeated.  This round corrects that wording and inventories
all exact repeats at token, physical-object, site, and support level.

FIREWALL: recurrence and provenance only.  No sound value, gloss, lexical READ,
named morpheme, or language-affiliation claim can be promoted here.

Since R757 (2026-12-24) the page begins with a note on what the corrected corpus
leaves of the count (NOTE).  The results file and the reports did not change.
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "reports/r655/clean_core.json"
BASELINE = ROOT / "data/lineara.xyz/inscriptions.json"
OUT_JSON = ROOT / "reports/r656/clean_core_recurrence.json"
OUT_TSV = ROOT / "reports/r656/clean_core_recurrence.tsv"
OUT_MD = ROOT / "CLEAN_CORE_RECURRENCE.md"
OUT_RESULTS = ROOT / "analysis/r656_clean_core_recurrence_audit_results.txt"

SUBS = str.maketrans({"₂": "2", "₃": "3", "₄": "4"})
FACE_RE = re.compile(r"^(.*\d)([a-drv])$")
# What the corrected corpus leaves of this count; written at the head of the page.
NOTE = (
    "> **Counted in August 2026 on the uncorrected text.** Two of the seven repeats on independent "
    "objects do not hold in the corrected corpus: ARKH Zc 8 and FO Zc 1 are one object entered twice, and "
    "`PU2` is a piece of a word at both places. Five are left. Four of these come from one site each, "
    "with neighbouring numbers, so that their keeping to one kind of support says little (R685). "
    "What holds today: [`PAPER.md`](PAPER.md)."
)
EXPECTED_REPEATED = {
    "*301-*301", "*306-TA-JE", "*338", "*659",
    "*805-MI", "*82", "PU2", "QI",
}


def norm(value: str) -> str:
    return str(value).translate(SUBS)


def physical_object_id(record: str) -> str:
    """Conservative face collapse used throughout the audit.

    A final a-d/r/v immediately following a digit is treated as a face marker.
    The only repeated clean-core type affected is *659 on MA10a/MA10c.
    """
    match = FACE_RE.fullmatch(record)
    return match.group(1) if match else record


def load() -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    payload = json.loads(INPUT.read_text(encoding="utf-8"))
    if payload.get("round") != "r655" or payload.get("clean_core_count") != 93:
        raise SystemExit("ABORT: R655 input gate failed")
    items = list(payload.get("tokens") or [])
    if len(items) != 93:
        raise SystemExit(f"ABORT: expected 93 R655 token occurrences, found {len(items)}")
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    return items, baseline


def audit() -> dict[str, Any]:
    items, baseline = load()
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        record = str(item["record"])
        rec = baseline.get(record) or {}
        token = norm(str(item["token"]))
        grouped[token].append({
            **item,
            "token": token,
            "record": record,
            "physical_object": physical_object_id(record),
            "actual_site": str(rec.get("site") or item.get("site") or "?"),
            "support": str(rec.get("support") or item.get("support") or "?"),
        })

    repeated = {token: rows for token, rows in grouped.items() if len(rows) > 1}
    if set(repeated) != EXPECTED_REPEATED:
        raise SystemExit(
            "ABORT: repeated-type gate drifted: "
            f"expected {sorted(EXPECTED_REPEATED)}, found {sorted(repeated)}"
        )
    if any(len(rows) != 2 for rows in repeated.values()):
        raise SystemExit("ABORT: R656 expects all repeated clean-core types to occur twice")

    table: list[dict[str, Any]] = []
    for token, rows in sorted(grouped.items()):
        physical = sorted({str(row["physical_object"]) for row in rows})
        sites = sorted({str(row["actual_site"]) for row in rows})
        supports = sorted({str(row["support"]) for row in rows})
        if len(rows) == 1:
            recurrence_class = "HAPAX"
        elif len(physical) == 1:
            recurrence_class = "SAME_OBJECT_FACE_REPEAT"
        elif len(sites) > 1:
            recurrence_class = "INDEPENDENT_CROSS_SITE_REPEAT"
        else:
            recurrence_class = "INDEPENDENT_SAME_SITE_REPEAT"
        table.append({
            "token": token,
            "occurrences": len(rows),
            "physical_objects": len(physical),
            "sites": len(sites),
            "recurrence_class": recurrence_class,
            "record_ids": ";".join(sorted(str(row["record"]) for row in rows)),
            "physical_object_ids": ";".join(physical),
            "site_names": ";".join(sites),
            "supports": ";".join(supports),
        })

    class_counts = Counter(row["recurrence_class"] for row in table)
    independent = [row for row in table if row["recurrence_class"].startswith("INDEPENDENT_")]
    result = {
        "round": "r656",
        "status": "PASS",
        "method_correction": {
            "r559_frequency_gate": "f2 = 1 when type_occurrence_count >= 3",
            "correct_definition": "threshold-open: exact type frequency < 3",
            "retired_definition": "open = corpus-unrepeated / occurs once",
        },
        "clean_core_occurrences": len(items),
        "distinct_exact_types": len(grouped),
        "hapax_types": class_counts["HAPAX"],
        "repeated_exact_types": len(repeated),
        "occurrences_in_repeated_types": sum(len(rows) for rows in repeated.values()),
        "independent_repeated_types": len(independent),
        "same_object_face_repeat_types": class_counts["SAME_OBJECT_FACE_REPEAT"],
        "independent_cross_site_types": class_counts["INDEPENDENT_CROSS_SITE_REPEAT"],
        "independent_same_site_types": class_counts["INDEPENDENT_SAME_SITE_REPEAT"],
        "repeated_types": [row for row in table if row["occurrences"] > 1],
        "all_types": table,
        "promotion": "NONE; recurrence audit and terminology correction only",
    }
    return result


def write_outputs(result: dict[str, Any]) -> None:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    fields = [
        "token", "occurrences", "physical_objects", "sites", "recurrence_class",
        "record_ids", "physical_object_ids", "site_names", "supports",
    ]
    with OUT_TSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for row in result["all_types"]:
            writer.writerow({key: row[key] for key in fields})

    repeated = result["repeated_types"]
    md = [
        "# CLEAN CORE RECURRENCE — R656 correction and audit",
        "",
        NOTE,
        "",
        "R655's 93 entries are **token occurrences**, not 93 corpus-hapax types. ",
        "The registered R559 recurrence gate activates only at frequency three, so ",
        "the open-and-opaque stream permits types occurring once or twice.",
        "",
        "## Correct census",
        "",
        f"- {result['clean_core_occurrences']} clean-core occurrences",
        f"- {result['distinct_exact_types']} distinct normalized exact types",
        f"- {result['hapax_types']} hapax types",
        f"- {result['repeated_exact_types']} exact types occurring twice ",
        f"  ({result['occurrences_in_repeated_types']} occurrences)",
        f"- {result['independent_repeated_types']} repeat on at least two independent physical objects",
        f"- {result['same_object_face_repeat_types']} repeats only across faces of one object",
        "",
        "## Repeated exact types",
        "",
        "| token | class | records | sites | support |",
        "|---|---|---|---|---|",
    ]
    for row in repeated:
        md.append(
            f"| `{row['token']}` | {row['recurrence_class']} | "
            f"{row['record_ids']} | {row['site_names']} | {row['supports']} |"
        )
    md += [
        "",
        "The correction does not create a lexical reading. It changes the description of ",
        "the frontier: it is **low-frequency and largely sign-catalogue blocked**, not ",
        "strictly corpus-unrepeated. R657 tests the support conditioning of the seven ",
        "independent repeat pairs.",
        "",
    ]
    OUT_MD.write_text("\n".join(md), encoding="utf-8")

    lines = [
        "=" * 78,
        "R656 -- CLEAN-CORE EXACT-RECURRENCE AUDIT",
        "=" * 78,
        "STATUS: PASS",
        "",
        "METHOD CORRECTION",
        "R559 defines f2 = 1 at exact type frequency >= 3. Therefore the",
        "open-and-opaque residue includes frequency-1 and frequency-2 types.",
        "The R646/R655 phrase 'corpus-unrepeated' is retired.",
        "",
        f"Clean-core token occurrences: {result['clean_core_occurrences']}",
        f"Distinct exact types: {result['distinct_exact_types']}",
        f"Hapax types: {result['hapax_types']}",
        f"Exact types occurring twice: {result['repeated_exact_types']}",
        f"Occurrences in repeated types: {result['occurrences_in_repeated_types']}",
        f"Independent repeated types: {result['independent_repeated_types']}",
        f"Same-object face repeats: {result['same_object_face_repeat_types']}",
        f"Cross-site independent repeats: {result['independent_cross_site_types']}",
        f"Same-site independent repeats: {result['independent_same_site_types']}",
        "",
        "REPEATED TYPES",
    ]
    for row in repeated:
        lines.append(
            f"  {row['token']:<15} {row['recurrence_class']:<31} "
            f"{row['record_ids']} | {row['site_names']} | {row['supports']}"
        )
    lines += [
        "",
        "VERDICT",
        "The clean frontier contains 85 exact types, not 93 unique types. Seven",
        "types recur on independent physical objects; *659 repeats only on two",
        "faces of MA10. No READ/FUNCTION/phonetic/affiliation promotion follows.",
        "=" * 78,
    ]
    OUT_RESULTS.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    result = audit()
    write_outputs(result)
    print(OUT_RESULTS.read_text(encoding="utf-8"), end="")


if __name__ == "__main__":
    main()
