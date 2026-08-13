#!/usr/bin/env python3
"""R660: sensitivity of the R530 logography index to *NNN-syllable tokens.

R530 operationally classified every token containing both a generic *NNN sign
and syllabic material as PHONO.  R656-R659 show that recurrent numbered signs
can instead behave as support-conditioned labels, mobile compositional signs,
or bases with syllabic adjuncts.  This round does not choose among those
analyses.  It measures how much the R530 index moves under three transparent
alternatives:

  HOLD  -- remove every STAR+SYLL token from the primary denominator;
  SPLIT -- score each as one LOGO unit plus one PHONO unit;
  LOGO  -- treat the complete token as logogram-based/morphographic.

The original R530 result is retained as the control.  This is a methodological
sensitivity analysis of script deployment, not a reading or language claim.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/lineara.xyz/inscriptions.json"
R530_PATH = ROOT / "analysis/r530_logography_index.py"
OUT_JSON = ROOT / "reports/r660/star_syllable_logography_sensitivity.json"
OUT_TSV = ROOT / "reports/r660/star_syllable_types.tsv"
OUT_RESULTS = ROOT / "analysis/r660_star_syllable_logography_sensitivity_results.txt"

EXPECTED_BASE = {
    "LOGO": 1088, "PHONO": 1334, "AMBIG": 1126,
    "NUM": 1717, "MIXED": 56, "EXCL": 9,
}
EXPECTED_STAR_SYLL = {"occurrences": 183, "types": 146, "documents": 139}


def load_r530():
    spec = importlib.util.spec_from_file_location("r530_for_r660", R530_PATH)
    if spec is None or spec.loader is None:
        raise SystemExit("ABORT: cannot load R530 classifier")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def index(counts: Counter[str]) -> float:
    denominator = counts["LOGO"] + counts["PHONO"]
    return counts["LOGO"] / denominator if denominator else 0.0


def is_star_syllable_token(module: Any, token: str) -> tuple[bool, list[str]]:
    clean = "".join(char for char in str(token) if char != module.DAMAGE).strip()
    text = module.norm(clean).replace("'", "")
    kinds: list[str] = []
    for segment in [item for item in text.split("-") if item]:
        kind, _units = module.seg_kind(segment)
        if kind != "SKIP":
            kinds.append(kind)
    return (
        "STARSEG" in kinds and "SYLLSEG" in kinds and "LOGOSEG" not in kinds,
        kinds,
    )


def placement(kinds: list[str]) -> str:
    positions = [index for index, kind in enumerate(kinds) if kind == "STARSEG"]
    if len(positions) > 1:
        return "MULTIPLE_STAR"
    position = positions[0]
    if position == 0:
        return "STAR_INITIAL"
    if position == len(kinds) - 1:
        return "STAR_FINAL"
    return "STAR_MEDIAL"


def analyse() -> dict[str, Any]:
    r530 = load_r530()
    data = json.loads(DATA.read_text(encoding="utf-8"))

    base: Counter[str] = Counter()
    by_support: dict[str, Counter[str]] = defaultdict(Counter)
    star_rows: list[dict[str, Any]] = []
    type_profiles: dict[str, dict[str, Any]] = {}
    placement_counts: Counter[str] = Counter()
    support_star_counts: Counter[str] = Counter()
    followed_by_numeral = 0

    for record_id, record in data.items():
        support_group = r530.support_group(record.get("support", ""))
        content = [
            token for token in (record.get("transliteratedWords") or [])
            if isinstance(token, str) and token not in r530.STRUCT and token != "\n"
        ]
        for token_index, token in enumerate(content):
            klass = r530.classify_token(token)
            if klass is None:
                continue
            base[klass] += 1
            by_support[support_group][klass] += 1
            is_target, kinds = is_star_syllable_token(r530, token)
            if not is_target:
                continue
            if klass != "PHONO":
                raise SystemExit(f"ABORT: R530 no longer classes {token!r} as PHONO")
            place = placement(kinds)
            placement_counts[place] += 1
            support_star_counts[support_group] += 1
            direct_numeral = (
                token_index + 1 < len(content)
                and r530.is_numeral(content[token_index + 1])
            )
            followed_by_numeral += int(direct_numeral)
            row = {
                "record": record_id,
                "site": str(record.get("site") or "?"),
                "support": str(record.get("support") or "?"),
                "support_group": support_group,
                "token": token,
                "placement": place,
                "sign_units": len(kinds),
                "directly_followed_by_numeral": direct_numeral,
            }
            star_rows.append(row)
            profile = type_profiles.setdefault(token, {
                "token": token,
                "occurrences": 0,
                "documents": set(),
                "sites": set(),
                "support_groups": set(),
                "placements": Counter(),
                "direct_numeral_occurrences": 0,
            })
            profile["occurrences"] += 1
            profile["documents"].add(record_id)
            profile["sites"].add(str(record.get("site") or "?"))
            profile["support_groups"].add(support_group)
            profile["placements"][place] += 1
            profile["direct_numeral_occurrences"] += int(direct_numeral)

    if dict(base) != EXPECTED_BASE:
        raise SystemExit(f"ABORT: R530 control census drifted: {dict(base)}")
    observed_gate = {
        "occurrences": len(star_rows),
        "types": len(type_profiles),
        "documents": len({row["record"] for row in star_rows}),
    }
    if observed_gate != EXPECTED_STAR_SYLL:
        raise SystemExit(f"ABORT: STAR+SYLL census drifted: {observed_gate}")

    n = len(star_rows)
    variants: dict[str, dict[str, Any]] = {}

    control = Counter(base)
    variants["R530_PRIMARY"] = {
        "counts": dict(control),
        "index": index(control),
        "rule": "STAR+SYLL tokens classed PHONO",
    }

    held = Counter(base)
    held["PHONO"] -= n
    held["MIXED"] += n
    variants["STAR_SYLL_HELD_OUT"] = {
        "counts": dict(held),
        "index": index(held),
        "rule": "STAR+SYLL tokens excluded from LOGO/PHONO denominator",
    }

    split = Counter(base)
    split["LOGO"] += n
    # remove one PHONO token and add one PHONO component: PHONO is unchanged.
    variants["STAR_SYLL_SPLIT_1_PLUS_1"] = {
        "counts": dict(split),
        "index": index(split),
        "rule": "each STAR+SYLL token contributes one LOGO and one PHONO unit",
    }

    logo = Counter(base)
    logo["PHONO"] -= n
    logo["LOGO"] += n
    variants["STAR_SYLL_LOGO_BASED"] = {
        "counts": dict(logo),
        "index": index(logo),
        "rule": "complete STAR+SYLL token classed logogram-based/morphographic",
    }

    expected_indices = {
        "R530_PRIMARY": 0.44921552436003304,
        "STAR_SYLL_HELD_OUT": 0.4859312192943278,
        "STAR_SYLL_SPLIT_1_PLUS_1": 0.48790786948176584,
        "STAR_SYLL_LOGO_BASED": 0.5247729149463254,
    }
    for name, expected in expected_indices.items():
        if abs(variants[name]["index"] - expected) > 1e-15:
            raise SystemExit(f"ABORT: {name} index drifted")

    support_table: list[dict[str, Any]] = []
    for support_group in r530.GROUPS:
        counts = Counter(by_support[support_group])
        if counts["LOGO"] + counts["PHONO"] == 0:
            continue
        star_n = support_star_counts[support_group]
        hold_counts = Counter(counts)
        hold_counts["PHONO"] -= star_n
        split_counts = Counter(counts)
        split_counts["LOGO"] += star_n
        logo_counts = Counter(counts)
        logo_counts["PHONO"] -= star_n
        logo_counts["LOGO"] += star_n
        support_table.append({
            "support_group": support_group,
            "star_syll_occurrences": star_n,
            "r530_primary": index(counts),
            "held_out": index(hold_counts),
            "split_1_plus_1": index(split_counts),
            "logo_based": index(logo_counts),
            "logo": counts["LOGO"],
            "phono": counts["PHONO"],
        })

    type_table = []
    for token, profile in sorted(type_profiles.items(), key=lambda item: (-item[1]["occurrences"], item[0])):
        type_table.append({
            "token": token,
            "occurrences": profile["occurrences"],
            "documents": len(profile["documents"]),
            "sites": len(profile["sites"]),
            "support_groups": ";".join(sorted(profile["support_groups"])),
            "placements": ";".join(
                f"{key}:{value}" for key, value in sorted(profile["placements"].items())
            ),
            "direct_numeral_occurrences": profile["direct_numeral_occurrences"],
        })

    major_groups = {"NODULE", "ROUNDEL", "TABLET", "OTHER", "LIB_VESSEL"}
    major_rank_orders = []
    all_rank_orders = []
    for variant in ("r530_primary", "held_out", "split_1_plus_1", "logo_based"):
        ordered = [
            row["support_group"]
            for row in sorted(support_table, key=lambda row: (-row[variant], row["support_group"]))
        ]
        all_rank_orders.append(ordered)
        major_rank_orders.append([group for group in ordered if group in major_groups])
    stable_major_order = all(order == major_rank_orders[0] for order in major_rank_orders[1:])

    return {
        "round": "r660",
        "status": "PASS",
        "r530_control_counts": dict(base),
        "star_syllable": {
            **observed_gate,
            "sites": len({row["site"] for row in star_rows}),
            "support_groups": dict(support_star_counts),
            "placements": dict(placement_counts),
            "directly_followed_by_numeral": followed_by_numeral,
            "direct_numeral_share": followed_by_numeral / n,
        },
        "variants": variants,
        "support_table": support_table,
        "type_table": type_table,
        "stable_major_support_rank_order": stable_major_order,
        "major_support_rank_orders": major_rank_orders,
        "all_support_rank_orders": all_rank_orders,
        "small_n_order_note": "GRAFFITO crosses SEALING only in the LOGO_BASED variant; both are small-N.",
        "verdict": "R530_POINT_INDEX_SENSITIVE_MAJOR_REGISTER_GRADIENT_STABLE_SMALL_N_ORDER_CHANGES",
        "promotion": "NONE; methodological sensitivity only",
    }


def write_outputs(result: dict[str, Any]) -> None:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = [
        "token", "occurrences", "documents", "sites", "support_groups",
        "placements", "direct_numeral_occurrences",
    ]
    with OUT_TSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for row in result["type_table"]:
            writer.writerow(row)

    s = result["star_syllable"]
    lines = [
        "=" * 78,
        "R660 -- STAR+SYLLABLE SENSITIVITY OF THE R530 LOGOGRAPHY INDEX",
        "=" * 78,
        "STATUS: PASS",
        "",
        f"R530 control census reproduced: {result['r530_control_counts']}",
        f"STAR+SYLL occurrences/types/documents: {s['occurrences']}/{s['types']}/{s['documents']}",
        f"Sites: {s['sites']}",
        f"Directly followed by numeral: {s['directly_followed_by_numeral']}/{s['occurrences']} "
        f"({100*s['direct_numeral_share']:.1f}%)",
        "Placement: " + ", ".join(f"{key}={value}" for key, value in sorted(s["placements"].items())),
        "",
        "CORPUS-WIDE SENSITIVITY",
    ]
    for name, payload in result["variants"].items():
        lines.append(f"  {name:<29} index={payload['index']:.6f}  {payload['rule']}")
    lines += [
        "",
        "SUPPORT-GROUP INDICES",
        "  group          Nstar   primary   held-out   split     logo-based",
    ]
    for row in result["support_table"]:
        lines.append(
            f"  {row['support_group']:<13} {row['star_syll_occurrences']:>5}   "
            f"{row['r530_primary']:.4f}    {row['held_out']:.4f}     "
            f"{row['split_1_plus_1']:.4f}    {row['logo_based']:.4f}"
        )
    lines += [
        "",
        "ADJUDICATION",
        "R530's 0.449 point estimate depends on a structural assumption: all 183",
        "hyphenated generic-*NNN plus syllabic tokens are phonographic words.",
        "Holding them out gives 0.486; splitting each into one logographic base",
        "and one phonographic component gives 0.488; classing them as complete",
        "logogram-based/morphographic tokens gives 0.525. The major support",
        "gradient NODULE > ROUNDEL > TABLET > OTHER > LIB_VESSEL survives; only",
        "the small-N GRAFFITO/SEALING order changes. The broad register result",
        "therefore survives, but the single corpus-wide point estimate should be",
        "reported as analysis-sensitive.",
        "No individual token is translated or regraded.",
        "=" * 78,
    ]
    OUT_RESULTS.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    result = analyse()
    write_outputs(result)
    print(OUT_RESULTS.read_text(encoding="utf-8"), end="")


if __name__ == "__main__":
    main()
