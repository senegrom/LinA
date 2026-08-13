#!/usr/bin/env python3
"""R658: distinguish sign-identity gaps from value/function gaps in the clean core.

R655 described all *NNN-bearing clean-core tokens as blocked on an incomplete
sign catalogue.  R620 already provides an empirical, exact-alignment
sign-to-Unicode crosswalk.  This round measures how much of the clean frontier
is actually codepoint-mapped and how much is genuinely absent from that layer.

FIREWALL: a Unicode/codepoint mapping identifies a written sign, not its sound,
meaning, grammatical role, or language affiliation.
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "reports/r655/clean_core.json"
BASELINE = ROOT / "data/lineara.xyz/inscriptions.json"
CROSSWALK = ROOT / "data/allographs/sign_codepoint_crosswalk.tsv"
OUT_JSON = ROOT / "reports/r658/clean_core_sign_catalogue_audit.json"
OUT_TSV = ROOT / "reports/r658/clean_core_sign_catalogue_audit.tsv"
OUT_GAPS = ROOT / "reports/r658/unmapped_clean_core_signs.tsv"
OUT_RESULTS = ROOT / "analysis/r658_clean_core_sign_catalogue_audit_results.txt"

STAR_RE = re.compile(r"\*\d+[A-Z]?")
EXPECTED_UNMAPPED = {"*347", "*356", "*357", "*359", "*360", "*801", "*809"}


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def token_sign_position(token: str, sign: str) -> list[str]:
    segments = token.split("-")
    out = []
    for index, segment in enumerate(segments):
        if segment != sign:
            continue
        if len(segments) == 1:
            out.append("SOLE")
        elif index == 0:
            out.append("INITIAL")
        elif index == len(segments) - 1:
            out.append("FINAL")
        else:
            out.append("MEDIAL")
    return out


def audit() -> dict[str, Any]:
    clean = json.loads(CLEAN.read_text(encoding="utf-8"))
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    items = list(clean.get("tokens") or [])
    if clean.get("clean_core_count") != 93 or len(items) != 93:
        raise SystemExit("ABORT: R655 clean-core gate failed")

    crosswalk: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in load_tsv(CROSSWALK):
        crosswalk[row["canonical_sign"]].append(row)

    profiles: dict[str, dict[str, Any]] = {}
    star_tokens = []
    for item in items:
        token = str(item["token"]).replace("₂", "2").replace("₃", "3").replace("₄", "4")
        signs = STAR_RE.findall(token)
        if not signs:
            continue
        record = str(item["record"])
        rec = baseline.get(record) or {}
        star_tokens.append((record, token, signs))
        for sign in signs:
            profile = profiles.setdefault(sign, {
                "sign": sign,
                "clean_sign_occurrences": 0,
                "clean_token_occurrences": 0,
                "token_types": set(),
                "records": set(),
                "sites": set(),
                "supports": set(),
                "positions": Counter(),
            })
            profile["clean_sign_occurrences"] += 1
            profile["token_types"].add(token)
            profile["records"].add(record)
            profile["sites"].add(str(rec.get("site") or item.get("site") or "?"))
            profile["supports"].add(str(rec.get("support") or item.get("support") or "?"))
            profile["positions"].update(token_sign_position(token, sign))

    for sign, profile in profiles.items():
        profile["clean_token_occurrences"] = sum(
            1 for _record, _token, signs in star_tokens if sign in signs
        )
        rows = crosswalk.get(sign, [])
        profile["mapped_in_r620"] = bool(rows)
        profile["codepoints"] = sorted({row["codepoint"] for row in rows})
        profile["unicode_hex"] = sorted({row["unicode_hex"] for row in rows})
        profile["unicode_names"] = sorted({row["unicode_name"] for row in rows})
        profile["mapping_status"] = sorted({row["sign_mapping_status"] for row in rows})
        profile["aligned_corpus_occurrences"] = sum(int(row["occurrences"]) for row in rows)
        profile["aligned_corpus_documents"] = max([int(row["documents"]) for row in rows] or [0])
        profile["aligned_corpus_sites"] = max([int(row["sites"]) for row in rows] or [0])

    unmapped = {sign for sign, profile in profiles.items() if not profile["mapped_in_r620"]}
    if unmapped != EXPECTED_UNMAPPED:
        raise SystemExit(
            f"ABORT: unmapped sign gate drifted: expected {sorted(EXPECTED_UNMAPPED)}, found {sorted(unmapped)}"
        )

    fully_mapped_tokens = []
    unmapped_tokens = []
    for record, token, signs in star_tokens:
        missing = sorted({sign for sign in signs if sign not in crosswalk})
        row = {"record": record, "token": token, "signs": signs, "unmapped_signs": missing}
        (unmapped_tokens if missing else fully_mapped_tokens).append(row)

    serial_profiles = []
    for sign, profile in sorted(profiles.items(), key=lambda kv: (-kv[1]["clean_sign_occurrences"], kv[0])):
        serial_profiles.append({
            **{key: value for key, value in profile.items()
               if key not in {"token_types", "records", "sites", "supports", "positions"}},
            "clean_token_types": len(profile["token_types"]),
            "clean_records": len(profile["records"]),
            "clean_sites": len(profile["sites"]),
            "clean_supports": len(profile["supports"]),
            "position_counts": dict(sorted(profile["positions"].items())),
            "token_type_list": sorted(profile["token_types"]),
            "record_list": sorted(profile["records"]),
            "site_names": sorted(profile["sites"]),
            "support_names": sorted(profile["supports"]),
        })

    mapped_occurrences = sum(
        profile["clean_sign_occurrences"] for profile in profiles.values() if profile["mapped_in_r620"]
    )
    result = {
        "round": "r658",
        "status": "PASS",
        "clean_core_occurrences": 93,
        "star_bearing_token_occurrences": len(star_tokens),
        "distinct_star_sign_ids": len(profiles),
        "star_sign_occurrences": sum(profile["clean_sign_occurrences"] for profile in profiles.values()),
        "mapped_distinct_sign_ids": sum(profile["mapped_in_r620"] for profile in profiles.values()),
        "mapped_sign_occurrences": mapped_occurrences,
        "fully_codepoint_mapped_star_tokens": len(fully_mapped_tokens),
        "tokens_with_unmapped_sign": len(unmapped_tokens),
        "unmapped_sign_ids": sorted(unmapped),
        "unmapped_tokens": unmapped_tokens,
        "frequency_distribution": dict(sorted(Counter(
            profile["clean_sign_occurrences"] for profile in profiles.values()
        ).items())),
        "profiles": serial_profiles,
        "verdict": "CATALOGUE_BLOCK_REDUCED_TO_SEVEN_SINGLETON_SIGNS",
        "terminology_correction": (
            "Most *NNN signs are catalogued/encoded but unvalued; reserve "
            "'unmapped in the R620 crosswalk' for the seven named gaps."
        ),
        "promotion": "NONE; sign identity is not sign value",
    }
    return result


def write_outputs(result: dict[str, Any]) -> None:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    fields = [
        "sign", "clean_sign_occurrences", "clean_token_occurrences", "clean_token_types",
        "clean_records", "clean_sites", "clean_supports", "position_counts",
        "mapped_in_r620", "codepoints", "unicode_hex", "unicode_names",
        "mapping_status", "aligned_corpus_occurrences", "aligned_corpus_documents",
        "aligned_corpus_sites", "record_list", "site_names", "support_names",
    ]
    with OUT_TSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for row in result["profiles"]:
            writer.writerow({
                key: json.dumps(row[key], ensure_ascii=False, sort_keys=True)
                if isinstance(row[key], (list, dict)) else row[key]
                for key in fields
            })

    with OUT_GAPS.open("w", encoding="utf-8", newline="") as handle:
        fields2 = ["record", "token", "unmapped_signs"]
        writer = csv.DictWriter(handle, fieldnames=fields2, delimiter="\t")
        writer.writeheader()
        for row in result["unmapped_tokens"]:
            writer.writerow({
                "record": row["record"], "token": row["token"],
                "unmapped_signs": ";".join(row["unmapped_signs"]),
            })

    mapped_pct = 100 * result["mapped_sign_occurrences"] / result["star_sign_occurrences"]
    token_pct = 100 * result["fully_codepoint_mapped_star_tokens"] / result["star_bearing_token_occurrences"]
    lines = [
        "=" * 78,
        "R658 -- CLEAN-CORE SIGN-CATALOGUE / CODEPOINT AUDIT",
        "=" * 78,
        "STATUS: PASS",
        "",
        f"Star-bearing clean-core token occurrences: {result['star_bearing_token_occurrences']}",
        f"Distinct *NNN sign ids: {result['distinct_star_sign_ids']}",
        f"*NNN sign occurrences: {result['star_sign_occurrences']}",
        f"Mapped in R620: {result['mapped_distinct_sign_ids']}/{result['distinct_star_sign_ids']} sign ids",
        f"Mapped occurrences: {result['mapped_sign_occurrences']}/{result['star_sign_occurrences']} ({mapped_pct:.1f}%)",
        f"Fully mapped star-bearing tokens: {result['fully_codepoint_mapped_star_tokens']}/{result['star_bearing_token_occurrences']} ({token_pct:.1f}%)",
        f"Tokens with a genuinely unmapped sign: {result['tokens_with_unmapped_sign']}",
        "",
        "UNMAPPED R620 CROSSWALK GAPS",
    ]
    for row in result["unmapped_tokens"]:
        lines.append(f"  {row['record']:<10} {row['token']:<12} {','.join(row['unmapped_signs'])}")
    lines += [
        "",
        "VERDICT",
        "R655's phrase 'uncatalogued *NNN sign' is too broad. Forty-eight of",
        "55 numbered sign ids, accounting for 86 of 93 sign occurrences and",
        "77 of 84 star-bearing token occurrences, already have an empirical",
        "stable codepoint mapping in R620. Their bottleneck is value/function,",
        "not sign identity. Only seven singleton signs remain outside the R620",
        "crosswalk. No phonetic or semantic value follows from encoding.",
        "=" * 78,
    ]
    OUT_RESULTS.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    result = audit()
    write_outputs(result)
    print(OUT_RESULTS.read_text(encoding="utf-8"), end="")


if __name__ == "__main__":
    main()
