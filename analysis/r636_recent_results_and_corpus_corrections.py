"""R636 -- recent-source audit and exact corpus-correction overlays.

This round answers two deliberately separate questions:

1. Did a newer public corpus or recent computational study add decipherment
   evidence?
2. Did current primary evidence expose exact transcription/sign-identity
   corrections that can be represented without rewriting the frozen corpus?

The answer to (1) is no: the public lineara.xyz HEAD is unchanged, and the two
new computational studies supply useful controls rather than lexical or
phonetic readings.  The answer to (2) is yes at a narrow level: the published
D4 AB21/AB22 conflict can now be localized to 18 exact codepoints in 14
documents and checked against the current official SigLA witness.  KH101's
duplicate is also adjudicated in favour of the populated last entry already in
the baseline.

Rights boundary: SigLA data and drawings are CC BY-NC-SA 4.0, attributed to
Ester Salgarella and Simon Castellan.  This repository commits only factual
sign mappings, source hashes, and derived comparisons; it does not redistribute
the database or drawings.  The frozen 1,721-record corpus is never modified.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
DEFAULT_CORRECTIONS = ROOT / "data" / "provenance" / "r636_ab21_ab22_corrections.tsv"
DEFAULT_KH101 = ROOT / "data" / "provenance" / "r636_kh101_adjudication.tsv"
DEFAULT_SOURCES = ROOT / "data" / "provenance" / "r636_recent_source_audit.tsv"
DEFAULT_RESULTS = ROOT / "data" / "provenance" / "r636_recent_results.tsv"
DEFAULT_DUPLICATES = ROOT / "reports" / "r617_upstream_duplicate_keys.json"
DEFAULT_R635_QUEUE = ROOT / "reports" / "r635" / "correction_candidate_queue.tsv"

OUT_TEXT = ROOT / "analysis" / "r636_recent_results_and_corpus_corrections_results.txt"
OUT_DIR = ROOT / "reports" / "r636"
OUT_JSON = OUT_DIR / "recent_results_audit.json"
OUT_OVERLAY = OUT_DIR / "ab21_ab22_correction_overlay.tsv"
OUT_DAMAGE = OUT_DIR / "damage_marker_annex.tsv"
OUT_QUEUE = OUT_DIR / "correction_queue_status.tsv"

DAMAGE = "\U0001076b"
WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
RULE = "—"
STRUCTURAL_TOKENS = {
    "",
    "\n",
    WORDDIV,
    WORDDIV2,
    "None",
    "?",
    RULE,
    "·",
    ":",
    "–",
    " ",
}

EXPECTED_DAMAGE = {
    "countable_slots": 5875,
    "union_damaged_slots": 1936,
    "glyph_damaged_slots": 1930,
    "glyph_only_damaged_slots": 1335,
    "partial_words_or_numerals": 1384,
    "raw_marker_occurrences": 2171,
    "attached_tokens": 1378,
    "attached_linear_tokens": 1054,
    "attached_other_tokens": 324,
    "standalone_tokens": 553,
    "attached_linear_marker_occurrences": 1267,
    "attached_other_marker_occurrences": 351,
    "standalone_marker_occurrences": 553,
    "attached_linear_preserved_in_transliteration": 31,
    "attached_other_preserved_in_transliteration": 0,
    "standalone_preserved_in_transliteration": 552,
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sign_id(character: str) -> str:
    name = unicodedata.name(character, "")
    prefix = "LINEAR A SIGN "
    if not name.startswith(prefix):
        raise ValueError(f"not a Linear A sign: U+{ord(character):04X} {name!r}")
    return name[len(prefix):]


def sign_family(identifier: str) -> str:
    match = re.match(r"^(AB0(?:21|22))", identifier)
    if not match:
        raise ValueError(f"not an AB021/AB022 identifier: {identifier}")
    return match.group(1)


def validate_source_audit(rows: list[dict[str, str]]) -> dict[str, Any]:
    required = {
        "sigla_current_20260809",
        "lineara_xyz_public_20260809",
        "tsirkas_corpus_validation_20260805",
        "briakos_msc_202605",
        "logos_falsification_20260702",
        "sigla_kh101_20260809",
    }
    ids = [row["source_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate source_id in r636 source audit")
    if set(ids) != required:
        raise ValueError(f"r636 source set changed: {sorted(set(ids) ^ required)}")
    if any(not row["authority_url"] or not row["audit_status"] for row in rows):
        raise ValueError("every r636 source needs an authority URL and audit status")
    lineara_revision = next(
        row["revision_or_version"]
        for row in rows
        if row["source_id"] == "lineara_xyz_public_20260809"
    )
    if lineara_revision != "43fe7cf1abc8e6bb1ea3228c3a1bd5938709620a":
        raise ValueError("the public lineara.xyz revision no longer matches r617")
    sigla_revision = next(
        row["revision_or_version"]
        for row in rows
        if row["source_id"] == "sigla_current_20260809"
    )
    if sigla_revision != "latest listed release 2026-06-26":
        raise ValueError("the registered latest SigLA release changed")
    return {
        "sources_reviewed": len(rows),
        "source_ids": ids,
        "lineara_public_head": lineara_revision,
        "new_public_lineara_delta": False,
        "newer_sigla_release_after_2026_06_26": False,
    }


def validate_corrections(
    corpus: dict[str, dict[str, Any]], rows: list[dict[str, str]]
) -> dict[str, Any]:
    seen_ids: set[str] = set()
    seen_positions: set[tuple[str, int, int]] = set()
    overlay: list[dict[str, Any]] = []

    for row in rows:
        correction_id = row["correction_id"]
        if correction_id in seen_ids:
            raise ValueError(f"duplicate correction id: {correction_id}")
        seen_ids.add(correction_id)

        doc = row["baseline_doc"]
        word_index = int(row["baseline_word_index"])
        char_index = int(row["baseline_char_index"])
        position = (doc, word_index, char_index)
        if position in seen_positions:
            raise ValueError(f"duplicate correction position: {position}")
        seen_positions.add(position)

        if doc not in corpus:
            raise ValueError(f"correction document absent from baseline: {doc}")
        words = corpus[doc].get("words") or []
        transliterated = corpus[doc].get("transliteratedWords") or []
        if word_index >= len(words) or not isinstance(words[word_index], str):
            raise ValueError(f"invalid word index for {correction_id}")
        word = words[word_index]
        if char_index >= len(word):
            raise ValueError(f"invalid character index for {correction_id}")

        observed = sign_id(word[char_index])
        if observed != row["baseline_sign_id"]:
            raise ValueError(
                f"{correction_id}: expected {row['baseline_sign_id']}, observed {observed}"
            )
        baseline_family = sign_family(observed)
        corrected_family = sign_family(row["corrected_sign_id"])
        if {baseline_family, corrected_family} != {"AB021", "AB022"}:
            raise ValueError(f"{correction_id}: correction is not the AB021/AB022 swap")
        if corrected_family != row["sigla_sign_id"]:
            raise ValueError(f"{correction_id}: corrected family disagrees with SigLA")
        if observed.removeprefix(baseline_family) != row["corrected_sign_id"].removeprefix(
            corrected_family
        ):
            raise ValueError(f"{correction_id}: M/F suffix was not preserved")

        transliterated_token = (
            transliterated[word_index]
            if word_index < len(transliterated) and isinstance(transliterated[word_index], str)
            else ""
        )
        compact_label = row["baseline_label"].replace("-", "")
        if compact_label and compact_label not in transliterated_token.replace("-", ""):
            raise ValueError(
                f"{correction_id}: baseline label {row['baseline_label']!r} "
                f"not found in token {transliterated_token!r}"
            )

        overlay.append(
            {
                **row,
                "observed_baseline_sign_id": observed,
                "observed_transliterated_token": transliterated_token,
                "family_direction": f"{baseline_family}->{corrected_family}",
                "applied_to_frozen_baseline": "false",
            }
        )

    directions = Counter(row["family_direction"] for row in overlay)
    documents = sorted({row["baseline_doc"] for row in overlay})
    if len(overlay) != 18 or len(documents) != 14:
        raise ValueError("the registered D4 overlay must contain 18 sites in 14 documents")
    if directions != Counter({"AB022->AB021": 14, "AB021->AB022": 4}):
        raise ValueError(f"unexpected D4 direction counts: {dict(directions)}")

    return {
        "correction_sites": len(overlay),
        "documents": len(documents),
        "document_ids": documents,
        "direction_counts": dict(sorted(directions.items())),
        "scope": "AB021_AB022_FAMILY_IDENTITY_ONLY",
        "sex_variant_policy": "PRESERVE_BASELINE_M_OR_F_SUFFIX_PENDING_VARIANT_LEVEL_WITNESS",
        "frozen_baseline_modified": False,
        "rows": overlay,
    }


def audit_kh101(
    corpus: dict[str, dict[str, Any]],
    rows: list[dict[str, str]],
    duplicate_report: dict[str, Any],
) -> dict[str, Any]:
    if len(rows) != 1 or rows[0]["doc"] != "KH101":
        raise ValueError("KH101 adjudication must contain exactly one KH101 row")
    row = rows[0]
    duplicates = duplicate_report.get("duplicates") or []
    if duplicate_report.get("duplicate_count") != 1 or len(duplicates) != 1:
        raise ValueError("r617 duplicate report no longer has exactly one duplicate")
    duplicate = duplicates[0]
    if duplicate.get("key") != "KH101":
        raise ValueError("r617 duplicate is no longer KH101")
    if duplicate.get("first_value_sha256") != row["duplicate_first_sha256"]:
        raise ValueError("KH101 first-value fingerprint changed")
    if duplicate.get("duplicate_value_sha256") != row["duplicate_last_sha256"]:
        raise ValueError("KH101 populated last-value fingerprint changed")

    baseline = corpus["KH101"]
    expected = ["32", "CYP", "\n", "³⁄₄"]
    if baseline.get("transliteratedWords") != expected:
        raise ValueError("the frozen KH101 record is no longer the populated last entry")
    if row["outcome"] != "RESOLVED_POPULATED_LAST_ENTRY_SOURCE_SUPPORTED":
        raise ValueError("KH101 adjudication outcome changed")

    return {
        "doc": "KH101",
        "outcome": row["outcome"],
        "source_attestations": row["sigla_attestation_sequence"].split(";"),
        "source_certainty": row["sigla_certainty_sequence"].split(";"),
        "baseline_transliterated_words": expected,
        "baseline_already_contains_supported_variant": True,
        "baseline_content_change_required": False,
        "duplicate_parser_hazard_remains": True,
        "source_url": row["source_url"],
        "drawing_sha256": row["drawing_sha256"],
    }


def is_linear_a_character(character: str) -> bool:
    return 0x10600 <= ord(character) <= 0x1077F and character != DAMAGE


def _damage_categories_in_transliteration(token: str) -> set[str]:
    categories: set[str] = set()
    if DAMAGE in token:
        categories.add("LACUNA")
    if "[ ]" in token:
        categories.add("LIG_LOST")
    stripped = token.replace("+[?]", "").replace("[?]", "").replace("[ ]", "")
    if "[" in stripped or "]" in stripped:
        categories.add("EDGE_BRACKET")
    return categories


def _is_countable_slot(token: Any) -> bool:
    if not isinstance(token, str):
        return False
    stripped = token.strip()
    return bool(stripped) and stripped not in STRUCTURAL_TOKENS


def audit_damage_markers(
    corpus: dict[str, dict[str, Any]],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    annex: list[dict[str, Any]] = []
    category_tokens: Counter[str] = Counter()
    category_markers: Counter[str] = Counter()
    category_preserved: Counter[str] = Counter()
    raw_marker_occurrences = 0

    countable_slots = 0
    union_damaged = 0
    glyph_damaged = 0
    glyph_only = 0
    partial = 0

    for doc, record in corpus.items():
        words = record.get("words") or []
        transliterated = record.get("transliteratedWords") or []
        aligned = len(words) == len(transliterated)

        for index, token in enumerate(words):
            if not isinstance(token, str) or DAMAGE not in token:
                continue
            marker_count = token.count(DAMAGE)
            raw_marker_occurrences += marker_count
            core = token.replace(DAMAGE, "")
            if not core:
                category = "standalone"
            elif any(is_linear_a_character(character) for character in core):
                category = "attached_linear"
            else:
                category = "attached_other"
            transliterated_token = (
                transliterated[index]
                if aligned and index < len(transliterated) and isinstance(transliterated[index], str)
                else ""
            )
            preserves = DAMAGE in transliterated_token
            category_tokens[category] += 1
            category_markers[category] += marker_count
            category_preserved[category] += int(preserves)

            if category != "standalone":
                annex.append(
                    {
                        "doc": doc,
                        "word_index": index,
                        "raw_word": token,
                        "transliterated_token": transliterated_token,
                        "marker_class": category,
                        "marker_count": marker_count,
                        "leading_damage": str(token.startswith(DAMAGE)).lower(),
                        "trailing_damage": str(token.endswith(DAMAGE)).lower(),
                        "internal_damage": str(DAMAGE in token.strip(DAMAGE)).lower(),
                        "transliteration_preserves_marker": str(preserves).lower(),
                        "parallel_arrays_aligned": str(aligned).lower(),
                    }
                )

        for index, token in enumerate(transliterated):
            if not _is_countable_slot(token):
                continue
            countable_slots += 1
            tw_categories = _damage_categories_in_transliteration(token)
            glyph = bool(
                aligned
                and index < len(words)
                and isinstance(words[index], str)
                and DAMAGE in words[index]
            )
            damaged = bool(tw_categories or glyph)
            union_damaged += int(damaged)
            glyph_damaged += int(glyph)
            glyph_only += int(glyph and not tw_categories)
            pure_lacuna = bool(token.strip()) and all(
                character == DAMAGE for character in token.strip()
            )
            partial += int(damaged and not pure_lacuna)

    summary = {
        "countable_slots": countable_slots,
        "union_damaged_slots": union_damaged,
        "glyph_damaged_slots": glyph_damaged,
        "glyph_only_damaged_slots": glyph_only,
        "partial_words_or_numerals": partial,
        "raw_marker_occurrences": raw_marker_occurrences,
        "attached_tokens": category_tokens["attached_linear"]
        + category_tokens["attached_other"],
        "attached_linear_tokens": category_tokens["attached_linear"],
        "attached_other_tokens": category_tokens["attached_other"],
        "standalone_tokens": category_tokens["standalone"],
        "attached_linear_marker_occurrences": category_markers["attached_linear"],
        "attached_other_marker_occurrences": category_markers["attached_other"],
        "standalone_marker_occurrences": category_markers["standalone"],
        "attached_linear_preserved_in_transliteration": category_preserved[
            "attached_linear"
        ],
        "attached_other_preserved_in_transliteration": category_preserved[
            "attached_other"
        ],
        "standalone_preserved_in_transliteration": category_preserved["standalone"],
        "r547_reconciliation": "EXACT",
        "mechanism_new_to_project": False,
        "headline_retest_required": False,
    }
    mismatches = {
        key: (EXPECTED_DAMAGE[key], summary.get(key))
        for key in EXPECTED_DAMAGE
        if summary.get(key) != EXPECTED_DAMAGE[key]
    }
    if mismatches:
        raise ValueError(f"damage-marker audit drifted from the frozen baseline: {mismatches}")
    if len(annex) != summary["attached_tokens"]:
        raise ValueError("damage annex row count does not match attached-token count")
    return summary, annex


def build_queue(rows: list[dict[str, str]]) -> tuple[dict[str, Any], list[dict[str, str]]]:
    output: list[dict[str, str]] = []
    for row in rows:
        doc = row["doc"]
        status = "OPEN_CARRIED_FORWARD"
        evidence = "No new adjudicating surface in r636."
        next_action = row["blocking"]
        candidate_reading = row["sigla_reading"]
        if doc == "KH 101":
            status = "RESOLVED_POPULATED_LAST_ENTRY_SOURCE_SUPPORTED"
            candidate_reading = "32 ; CYP ; 3/4"
            evidence = (
                "Current official SigLA metadata and drawing support four attestations "
                "corresponding to the populated last entry already in the baseline."
            )
            next_action = "Retain populated baseline record and fail closed on duplicate keys."
        elif doc == "KH 105":
            status = "PARTIALLY_RESOLVED_BASELINE_LENGTH_SUPPORTED"
            evidence = (
                "The current SigLA drawing has three signs whereas the extracted KI-TI layer "
                "has two; do not replace baseline DE-KI-TI from the shorter extraction."
            )
            next_action = "Collate exact sign identities against the edition or a higher-grade image."
        elif doc == "PH 54":
            status = "SOURCE_OVERLAY_CANDIDATE"
            evidence = (
                "The current SigLA drawing visibly includes a lower group consistent with DU-TI."
            )
            next_action = "Keep DU-TI in the source overlay pending edition-level rebasing."

        source = "sigla_current_20260809" if row["release"].startswith("2026-") else "zolden"
        output.append(
            {
                "doc": doc,
                "kind": row["kind"],
                "baseline_reading": row["baseline_reading"],
                "candidate_reading": candidate_reading,
                "candidate_source": source,
                "release": row["release"],
                "catalogued": row["catalogued"],
                "priority": row["priority"],
                "r636_status": status,
                "evidence": evidence,
                "next_action": next_action,
            }
        )

    numeral_candidates = {
        "HT10a": ("14", "104"),
        "HT113": ("30", "2"),
        "HT17": ("37", "38"),
        "HT4": ("1", "2"),
    }
    for doc, (baseline, candidate) in numeral_candidates.items():
        output.append(
            {
                "doc": doc,
                "kind": "D7_NUMERAL_DIVERGENCE",
                "baseline_reading": baseline,
                "candidate_reading": candidate,
                "candidate_source": "Younger via tsirkas_corpus_validation_20260805",
                "release": "2026-08-05",
                "catalogued": "true",
                "priority": "high",
                "r636_status": "OPEN_PLATE_COLLATION_REQUIRED",
                "evidence": "Two public transcription witnesses disagree; no plate adjudication was available.",
                "next_action": "Collate the named numeral against the GORILA plate before arithmetic reuse.",
            }
        )
    output.append(
        {
            "doc": "APZa2",
            "kind": "D11_SIGN_IDENTITY_DIVERGENCE",
            "baseline_reading": "I-NA-JA-RE-TA",
            "candidate_reading": "I-NA-JA-RE-NU",
            "candidate_source": "three editors via tsirkas_corpus_validation_20260805",
            "release": "2026-08-05",
            "catalogued": "true",
            "priority": "high",
            "r636_status": "OPEN_PLATE_COLLATION_REQUIRED",
            "evidence": "Three editors report -NU against the GORILA-derived -TA baseline.",
            "next_action": "Collate AP Za 2 (HM 2479+2480) against the GORILA 4 plate.",
        }
    )

    output.sort(key=lambda row: (row["priority"] != "high", row["doc"], row["kind"]))
    statuses = Counter(row["r636_status"] for row in output)
    return {
        "r635_rows_carried": len(rows),
        "new_open_candidates": 5,
        "total_rows": len(output),
        "status_counts": dict(sorted(statuses.items())),
        "resolved_docs": ["KH 101"],
        "partial_resolution_docs": ["KH 105"],
        "source_overlay_candidate_docs": ["PH 54"],
    }, output


def validate_recent_results(rows: list[dict[str, str]]) -> dict[str, Any]:
    expected = {
        "R636-C1",
        "R636-C2",
        "R636-T1",
        "R636-T2",
        "R636-T3",
        "R636-L1",
        "R636-L2",
        "R636-L3",
    }
    ids = {row["finding_id"] for row in rows}
    if ids != expected:
        raise ValueError(f"r636 result assessment changed: {sorted(ids ^ expected)}")
    return {
        "assessments": len(rows),
        "new_computational_studies": 2,
        "new_corpus_validation_release": 1,
        "lexical_or_phonetic_promotions": 0,
        "rows": rows,
    }


def render_text(report: dict[str, Any]) -> str:
    correction = report["ab21_ab22_overlay"]
    damage = report["damage_marker_audit"]
    queue = report["correction_queue"]
    lines = [
        "=" * 78,
        "R636 -- RECENT RESULTS AND CORPUS-CORRECTION AUDIT",
        "=" * 78,
        "",
        "SOURCE CURRENCY",
        "---------------",
        "SigLA's newest listed release remains 2026-06-26.  The public",
        "lineara.xyz HEAD remains the r617 pinned revision",
        "43fe7cf1abc8e6bb1ea3228c3a1bd5938709620a.  No newer upstream",
        "transcription delta is available to merge into the frozen baseline.",
        "",
        "EXACT SIGN-IDENTITY OVERLAY",
        "---------------------------",
        f"Confirmed correction sites: {correction['correction_sites']}",
        f"Affected documents:        {correction['documents']}",
        "Directions:                 "
        + ", ".join(f"{key}={value}" for key, value in correction["direction_counts"].items()),
        "Scope: AB021/AB022 family identity only.  M/F suffixes are retained",
        "pending a variant-level witness.  The baseline is not rewritten.",
        "",
        "KH101 DUPLICATE",
        "---------------",
        "Outcome: RESOLVED_POPULATED_LAST_ENTRY_SOURCE_SUPPORTED.",
        "The official source metadata and drawing support the populated record",
        "already present in the frozen baseline (32; CYP; 3/4).  Duplicate-key",
        "parsing remains fail-closed because the upstream source still contains",
        "both values.",
        "",
        "DAMAGE-MARKER ANNEX",
        "-------------------",
        f"Raw U+1076B occurrences:              {damage['raw_marker_occurrences']}",
        f"Attached marker tokens in annex:      {damage['attached_tokens']}",
        f"Glyph-only damaged slots:             {damage['glyph_only_damaged_slots']}",
        f"Union damaged slots / total slots:    {damage['union_damaged_slots']} / {damage['countable_slots']}",
        f"Partial words or numerals:             {damage['partial_words_or_numerals']}",
        "The r547 census is reproduced exactly.  D1 confirms an already-known",
        "parallel-layer mechanism; r547 already conditioned the headlines on it.",
        "",
        "RECENT COMPUTATIONAL RESULTS",
        "----------------------------",
        "Briakos (2026): older 2025-11-12 corpus snapshot; structural embedding",
        "results are exploratory under a random tablet split.  The final PDF",
        "also disagrees with its repository HTML on parameter count and several",
        "reported metrics; the deposited PDF values control.",
        "Logos (2026): useful falsification and adequacy controls, including a",
        "0.6% best-of-100 false-graduation calibration and successful Linear B",
        "morphology control; Linear A remains at the no-power/chance boundary.",
        "Neither work supplies a new transcription, phonetic value, lexical",
        "reading, named grammatical function, or affiliation result.",
        "",
        "CORRECTION QUEUE",
        "----------------",
        f"Rows carried from r635: {queue['r635_rows_carried']}",
        f"New open candidates:    {queue['new_open_candidates']}",
        "KH 101 is resolved; KH 105 is partially resolved in favour of retaining",
        "the three-sign baseline length; PH 54 remains a source-overlay candidate.",
        "D7 numeral disagreements and AP Za 2 -TA/-NU are explicitly queued for",
        "plate collation rather than silently adopted.",
        "",
        "BOTTOM LINE",
        "-----------",
        report["promotion_verdict"],
        "",
        "FIREWALL: conventional sign identities are not sound values; source",
        "agreement is not a translation; methodological controls are not lexical",
        "evidence.",
        "",
        "=" * 78,
        "END OF R636 RESULTS",
        "=" * 78,
        "",
    ]
    return "\n".join(lines)


def run(
    baseline_path: Path = DEFAULT_BASELINE,
    corrections_path: Path = DEFAULT_CORRECTIONS,
    kh101_path: Path = DEFAULT_KH101,
    sources_path: Path = DEFAULT_SOURCES,
    results_path: Path = DEFAULT_RESULTS,
    duplicates_path: Path = DEFAULT_DUPLICATES,
    r635_queue_path: Path = DEFAULT_R635_QUEUE,
    *,
    write_outputs: bool = False,
) -> dict[str, Any]:
    corpus = load_json(baseline_path)
    baseline_sha256 = sha256_file(baseline_path)
    source_summary = validate_source_audit(read_tsv(sources_path))
    correction_summary = validate_corrections(corpus, read_tsv(corrections_path))
    kh101_summary = audit_kh101(
        corpus, read_tsv(kh101_path), load_json(duplicates_path)
    )
    damage_summary, damage_annex = audit_damage_markers(corpus)
    queue_summary, queue_rows = build_queue(read_tsv(r635_queue_path))
    recent_summary = validate_recent_results(read_tsv(results_path))

    report = {
        "round": "r636",
        "baseline": {
            "path": str(baseline_path.relative_to(ROOT)).replace("\\", "/"),
            "records": len(corpus),
            "sha256": baseline_sha256,
            "modified": False,
        },
        "source_currency": source_summary,
        "ab21_ab22_overlay": {
            key: value for key, value in correction_summary.items() if key != "rows"
        },
        "kh101_adjudication": kh101_summary,
        "damage_marker_audit": damage_summary,
        "recent_results": recent_summary,
        "correction_queue": queue_summary,
        "promotion_verdict": (
            "INGEST_EXACT_CORRECTION_OVERLAYS_AND_METHOD_CONTROLS; "
            "FROZEN_BASELINE_AND_DECIPHERMENT_HEADLINES_UNCHANGED"
        ),
    }

    if write_outputs:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        OUT_TEXT.write_text(render_text(report), encoding="utf-8")
        OUT_JSON.write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        overlay_fields = list(correction_summary["rows"][0])
        write_tsv(OUT_OVERLAY, correction_summary["rows"], overlay_fields)
        damage_fields = [
            "doc",
            "word_index",
            "raw_word",
            "transliterated_token",
            "marker_class",
            "marker_count",
            "leading_damage",
            "trailing_damage",
            "internal_damage",
            "transliteration_preserves_marker",
            "parallel_arrays_aligned",
        ]
        write_tsv(OUT_DAMAGE, damage_annex, damage_fields)
        queue_fields = [
            "doc",
            "kind",
            "baseline_reading",
            "candidate_reading",
            "candidate_source",
            "release",
            "catalogued",
            "priority",
            "r636_status",
            "evidence",
            "next_action",
        ]
        write_tsv(OUT_QUEUE, queue_rows, queue_fields)
        if sha256_file(baseline_path) != baseline_sha256:
            raise RuntimeError("frozen baseline changed during r636")

    return report


def main() -> None:
    report = run(write_outputs=True)
    sys.stdout.write(render_text(report))
    for path in (OUT_TEXT, OUT_JSON, OUT_OVERLAY, OUT_DAMAGE, OUT_QUEUE):
        print(f"wrote: {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
