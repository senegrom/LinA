#!/usr/bin/env python3
"""R661: full-corpus deployment modes of R659's priority numbered signs.

R659 prioritised seven mapped *NNN signs using the clean-core burden.  This
round examines their exact hyphen-segment deployment across the full corpus,
without decomposing '+' ligatures into their components.  It distinguishes
standalone use from word-initial, medial, and final use and checks the R620
codepoint mapping.

The result can identify graphological deployment classes (dual deployment,
word-bound base, support-restricted base). It cannot decide whether the
underlying mechanism is phonography, morphography, logographic adjuncts,
polyvalence, or palaeographic conflation; no value or gloss is assigned.
"""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/lineara.xyz/inscriptions.json"
CROSSWALK = ROOT / "data/allographs/sign_codepoint_crosswalk.tsv"
R659 = ROOT / "reports/r659/numbered_sign_ecology_priority.json"
OUT_JSON = ROOT / "reports/r661/priority_sign_deployment_modes.json"
OUT_TSV = ROOT / "reports/r661/priority_sign_deployment_modes.tsv"
OUT_PRED = ROOT / "reports/r661/P40_palaeographic_identity_prediction.json"
OUT_RESULTS = ROOT / "analysis/r661_priority_sign_deployment_modes_results.txt"

EXPECTED = {
    "*301": (238, 6, 22, 8, 23, 272, 16, 8),
    "*306": (7, 12, 0, 3, 12, 21, 4, 3),
    "*118": (3, 2, 3, 18, 18, 24, 7, 3),
    "*314": (1, 1, 3, 1, 6, 6, 4, 3),
    "*47": (2, 3, 2, 2, 8, 9, 6, 5),
    "*333": (0, 3, 0, 0, 3, 3, 2, 2),
    "*805": (0, 3, 1, 0, 3, 4, 1, 2),
}


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def classify(row: dict[str, Any]) -> str:
    standalone = row["standalone_occurrences"]
    inword = row["inword_occurrences"]
    positions = set(row["inword_positions"])
    if standalone >= 2 and inword >= 3 and len(positions) >= 2:
        return "DUAL_DEPLOYMENT_MOBILE_SIGN_CANDIDATE"
    if standalone == 1 and inword >= 3 and len(positions) >= 2:
        return "WORD_MOBILE_WITH_SINGLE_STANDALONE_CANDIDATE"
    if standalone == 0 and inword >= 3 and positions == {"INITIAL"}:
        return "WORD_BOUND_INITIAL_BASE_CANDIDATE"
    if standalone == 0 and inword >= 3 and row["sites"] == 1:
        return "SUPPORT_RESTRICTED_WORD_BASE_CANDIDATE"
    return "DEPLOYMENT_UNRESOLVED"


def analyse() -> dict[str, Any]:
    priority = json.loads(R659.read_text(encoding="utf-8"))
    targets = [row["sign"] for row in priority["high_burden_signs"]]
    if set(targets) != set(EXPECTED):
        raise SystemExit("ABORT: R659 priority inventory drift")

    crosswalk_rows = load_tsv(CROSSWALK)
    mapping: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in crosswalk_rows:
        mapping[row["canonical_sign"]].append(row)

    data = json.loads(DATA.read_text(encoding="utf-8"))
    profiles: dict[str, dict[str, Any]] = {}
    for sign in targets:
        profiles[sign] = {
            "sign": sign,
            "standalone_occurrences": 0,
            "word_initial_occurrences": 0,
            "word_medial_occurrences": 0,
            "word_final_occurrences": 0,
            "token_types": set(),
            "documents": set(),
            "sites_set": set(),
            "supports_set": set(),
            "left_neighbors": Counter(),
            "right_neighbors": Counter(),
        }

    for record_id, record in data.items():
        for token in record.get("transliteratedWords") or []:
            if not isinstance(token, str):
                continue
            segments = token.replace("₂", "2").replace("₃", "3").replace("₄", "4").split("-")
            for index, segment in enumerate(segments):
                if segment not in profiles:
                    continue
                profile = profiles[segment]
                profile["token_types"].add(token)
                profile["documents"].add(record_id)
                profile["sites_set"].add(str(record.get("site") or "?"))
                profile["supports_set"].add(str(record.get("support") or "?"))
                if len(segments) == 1:
                    profile["standalone_occurrences"] += 1
                elif index == 0:
                    profile["word_initial_occurrences"] += 1
                    profile["right_neighbors"][segments[index + 1]] += 1
                elif index == len(segments) - 1:
                    profile["word_final_occurrences"] += 1
                    profile["left_neighbors"][segments[index - 1]] += 1
                else:
                    profile["word_medial_occurrences"] += 1
                    profile["left_neighbors"][segments[index - 1]] += 1
                    profile["right_neighbors"][segments[index + 1]] += 1

    rows: list[dict[str, Any]] = []
    for sign in targets:
        profile = profiles[sign]
        map_rows = mapping.get(sign, [])
        if len(map_rows) != 1:
            raise SystemExit(f"ABORT: expected one R620 row for {sign}, found {len(map_rows)}")
        map_row = map_rows[0]
        if map_row["sign_mapping_status"] != "stable" or map_row["codepoint_mapping_status"] != "unique":
            raise SystemExit(f"ABORT: {sign} no longer has a stable unique R620 mapping")
        inword_positions = []
        for name, key in (
            ("INITIAL", "word_initial_occurrences"),
            ("MEDIAL", "word_medial_occurrences"),
            ("FINAL", "word_final_occurrences"),
        ):
            if profile[key]:
                inword_positions.append(name)
        row = {
            "sign": sign,
            "codepoint": map_row["codepoint"],
            "unicode_hex": map_row["unicode_hex"],
            "mapping_status": "stable_unique_r620",
            "standalone_occurrences": profile["standalone_occurrences"],
            "word_initial_occurrences": profile["word_initial_occurrences"],
            "word_medial_occurrences": profile["word_medial_occurrences"],
            "word_final_occurrences": profile["word_final_occurrences"],
            "inword_occurrences": (
                profile["word_initial_occurrences"]
                + profile["word_medial_occurrences"]
                + profile["word_final_occurrences"]
            ),
            "inword_positions": inword_positions,
            "token_types": len(profile["token_types"]),
            "documents": len(profile["documents"]),
            "sites": len(profile["sites_set"]),
            "supports": len(profile["supports_set"]),
            "left_neighbor_types": len(profile["left_neighbors"]),
            "right_neighbor_types": len(profile["right_neighbors"]),
            "top_left_neighbors": profile["left_neighbors"].most_common(5),
            "top_right_neighbors": profile["right_neighbors"].most_common(5),
        }
        row["deployment_class"] = classify(row)
        row["value_status"] = "UNVALUED"
        rows.append(row)

    observed = {
        row["sign"]: (
            row["standalone_occurrences"], row["word_initial_occurrences"],
            row["word_medial_occurrences"], row["word_final_occurrences"],
            row["token_types"], row["documents"], row["sites"], row["supports"],
        )
        for row in rows
    }
    if observed != EXPECTED:
        raise SystemExit(f"ABORT: priority deployment gate drifted: {observed}")

    expected_classes = {
        "*301": "DUAL_DEPLOYMENT_MOBILE_SIGN_CANDIDATE",
        "*306": "DUAL_DEPLOYMENT_MOBILE_SIGN_CANDIDATE",
        "*118": "DUAL_DEPLOYMENT_MOBILE_SIGN_CANDIDATE",
        "*47": "DUAL_DEPLOYMENT_MOBILE_SIGN_CANDIDATE",
        "*314": "WORD_MOBILE_WITH_SINGLE_STANDALONE_CANDIDATE",
        "*333": "WORD_BOUND_INITIAL_BASE_CANDIDATE",
        "*805": "SUPPORT_RESTRICTED_WORD_BASE_CANDIDATE",
    }
    if {row["sign"]: row["deployment_class"] for row in rows} != expected_classes:
        raise SystemExit("ABORT: deployment-class gate drift")

    return {
        "round": "r661",
        "status": "PASS",
        "unit": "exact hyphen segment; '+' ligatures not decomposed",
        "priority_signs": rows,
        "dual_deployment_mobile": ["*301", "*306", "*118", "*47"],
        "word_mobile_single_standalone": ["*314"],
        "word_bound_initial_base": ["*333"],
        "support_restricted_word_base": ["*805"],
        "verdict": "PRIORITY_SIGNS_HAVE_DISTINCT_GRAPHIC_DEPLOYMENT_MODES",
        "interpretive_options": [
            "phonographic/logographic polyvalence",
            "morphographic or classifier use",
            "logographic base plus syllabic adjunct",
            "palaeographic homography or over-normalisation",
        ],
        "promotion": "graphological deployment class only; no sound or gloss",
    }


def write_outputs(result: dict[str, Any]) -> None:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = [
        "sign", "codepoint", "unicode_hex", "mapping_status",
        "standalone_occurrences", "word_initial_occurrences",
        "word_medial_occurrences", "word_final_occurrences", "inword_occurrences",
        "inword_positions", "token_types", "documents", "sites", "supports",
        "left_neighbor_types", "right_neighbor_types", "deployment_class", "value_status",
    ]
    with OUT_TSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for row in result["priority_signs"]:
            writer.writerow({
                key: ";".join(row[key]) if isinstance(row[key], list) else row[key]
                for key in fields
            })

    prediction = {
        "prediction_id": "P40",
        "registered_by": "r661",
        "status": "LIVE_FUTURE_EVIDENCE",
        "targets": ["*301", "*306", "*118", "*314", "*47"],
        "prediction": (
            "authoritative RILA-S1 or plate-level collation preserves the same "
            "canonical sign identity across standalone and word-bound uses"
        ),
        "supporting_outcome": (
            "same sign/allograph family is retained in both deployment modes, "
            "supporting graphic polyvalence or compositional notation"
        ),
        "falsifying_outcome": (
            "standalone and word-bound occurrences split into distinct signs or "
            "systematic palaeographic classes"
        ),
        "claim_ceiling": "graphological identity/deployment; never sound or lexical meaning",
    }
    OUT_PRED.write_text(json.dumps(prediction, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "=" * 78,
        "R661 -- FULL-CORPUS DEPLOYMENT MODES OF PRIORITY NUMBERED SIGNS",
        "=" * 78,
        "STATUS: PASS",
        "",
        "Exact hyphen segments are counted; '+' ligatures are not decomposed.",
        "All seven signs retain stable unique R620 codepoint mappings.",
        "",
        "  sign    stand  initial medial final  types docs sites supports  class",
    ]
    for row in sorted(result["priority_signs"], key=lambda item: -item["documents"]):
        lines.append(
            f"  {row['sign']:<7} {row['standalone_occurrences']:>5} "
            f"{row['word_initial_occurrences']:>8} {row['word_medial_occurrences']:>6} "
            f"{row['word_final_occurrences']:>5} {row['token_types']:>6} "
            f"{row['documents']:>4} {row['sites']:>5} {row['supports']:>8}  "
            f"{row['deployment_class']}"
        )
    lines += [
        "",
        "ADJUDICATION",
        "*301, *306, *118 and *47 are securely dual-deployment at the canonical",
        "transliteration/codepoint level: each occurs standalone and inside several",
        "multi-sign expressions over multiple documents and positions. *314 is",
        "word-mobile with one standalone occurrence. *333 is an initial word-bound",
        "base; *805 is a support/site-restricted word base.",
        "",
        "This does not decide among phonographic/logographic polyvalence, a",
        "morphographic classifier, a logographic base with syllabic adjuncts, or",
        "over-normalised palaeographic homographs. P40 makes that distinction a",
        "future plate-collation test. All seven values remain unknown.",
        "=" * 78,
    ]
    OUT_RESULTS.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    result = analyse()
    write_outputs(result)
    print(OUT_RESULTS.read_text(encoding="utf-8"), end="")


if __name__ == "__main__":
    main()
