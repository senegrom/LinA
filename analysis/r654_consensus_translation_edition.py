#!/usr/bin/env python3
"""R654 -- consensus transcription overlay and dual whole-corpus translation.

This edition deliberately separates four layers that earlier corpus renderings
could blur:

1. the exact R573 edition-2 control (immutable, hash-gated);
2. a conservative consensus transcription, where only independently
   adjudicated changes are selected;
3. an explicit critical apparatus for unresolved source variants;
4. a best-effort interpretive English rendering based on that consensus layer.

The frozen R573 analytical classifications (READ/FUNCTION/OPAQUE, genre,
register, formula and name-slot assignments) are not silently recomputed.  A
support correction may change a displayed header without changing the frozen
analytical tier.  Open alternatives are rendered with ``⟦baseline |
alternative⟧`` or in the per-record apparatus; they are never adopted merely
because they improve arithmetic closure or an interpretation.

Inputs are versioned, hash-gated files committed with this script:
  CORPUS_TRANSLATION_R573.md (tree alias of the exact R573 git blob)
  data/interpretive/r653_interpretive_records.json

Outputs are deterministic and stdlib-only.  Run from any working directory:
  python analysis/r654_consensus_translation_edition.py

Packaging note (master follow-up to the R654 merge): this file is the
R654 generator source committed as plain readable Python.  It originally
shipped as a hash-locked xz/base64 payload behind an exec shim; the
original pinned source (sha256
6b6241eea235bffa05da289743c590e82ecc05bb7237df7fed613249a16650ff) is
recoverable from git history at commit 5c7bc6e.  The only source changes
made at conversion: the frozen interpretive input is read as plain JSON
instead of base64 parts, with the matching manifest/README wording.  The
companion decision-data module is committed byte-identical to its pinned
source (sha256
0d9a75dfed2f1b266ccaa75078de70117cf82e03789a789d4217637557ca4dd5).
"""
from __future__ import annotations

import argparse
import base64
import csv
import gzip
import hashlib
import html
import io
import json
import lzma
import re
import sys
from collections import defaultdict
from dataclasses import asdict
from pathlib import Path
from typing import Iterable

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from analysis.r654_consensus_translation_data import (
    CANDIDATE_NOTES, COMPLEX_ALTERNATIVES, DECISIONS, LINE_VARIANTS,
    METADATA_CHANGES, ZA_TABLETS, Decision, LineVariant,
)

B64_PART_WIDTH = 12_000

def part_paths(stem: str, count: int) -> tuple[Path, ...]:
    return tuple(REPO / f"{stem}.part{i:02d}.b64" for i in range(count))

R573_CONTROL = REPO / "CORPUS_TRANSLATION_R573.md"
INTERPRETIVE_SOURCE = REPO / "data/interpretive/r653_interpretive_records.json"
# Revision 1 (analysis/r654_interpretive_gloss_revision.py): the legacy
# formula ≈-glosses — value-semantic readings of libation-formula words, the
# r518-failed class — are neutralized. As-delivered payload sha256 was
# 0e0420f0cc96de9823dcf4dbbd581d0831a5124bc906c0ae19d2ce29ec0b170a.
INTERPRETIVE_SOURCE_SHA256 = "4059b7a1e7435b60c8a4a3e445e85dd5a90158e3adeebc41525732db64626823"

OUT_CANONICAL = REPO / "CORPUS_TRANSLATION.md"
OUT_CONSENSUS = REPO / "CORPUS_TRANSLATION_CONSENSUS.md"
OUT_INTERPRETIVE = REPO / "CORPUS_TRANSLATION_INTERPRETIVE.md"
OUT_COMPARISON_MD = REPO / "CORPUS_TRANSLATION_COMPARISON.md"
OUT_COMPARISON_HTML = REPO / "CORPUS_TRANSLATION_COMPARISON.html"
OUT_DECISIONS = REPO / "data/consensus/transcription_decisions.tsv.xz.b64"
OUT_CONSENSUS_TSV_PARTS = part_paths("data/consensus/linear_a_consensus.tsv.xz", 6)
OUT_CONSENSUS_JSON_PARTS = part_paths("data/consensus/linear_a_consensus.json.xz", 7)
OUT_CONSENSUS_MD_PARTS = part_paths("artifacts/r654/CORPUS_TRANSLATION_CONSENSUS.md.xz", 4)
OUT_INTERPRETIVE_MD_PARTS = part_paths("artifacts/r654/CORPUS_TRANSLATION_INTERPRETIVE.md.xz", 6)
OUT_BROWSER_PAYLOAD_PARTS = tuple(
    REPO / f"data/consensus/corpus_translation_comparison_payload.part{i:02d}.js"
    for i in range(8)
)
OUT_MANIFEST = REPO / "data/consensus/manifest.json"
OUT_INTERPRETIVE_README = REPO / "data/interpretive/README.md"
OUT_INTERPRETIVE_MANIFEST = REPO / "data/interpretive/r653_interpretive_source_manifest.json"
OUT_OPEN = REPO / "reports/consensus/open_variants.tsv.xz.b64"
OUT_IMPACT_TSV = REPO / "reports/consensus/transcription_impact.tsv.xz.b64"
OUT_IMPACT_MD = REPO / "reports/consensus/transcription_impact.md"
OUT_README = REPO / "reports/consensus/README.md"
OUT_RESULTS = REPO / "analysis/r654_consensus_translation_edition_results.txt"

R573_SHA256 = "dc68d3c63e0068a688dad73b86cd75b2426f505a36a5ce2b851d23aa6a5f5500"
R573_GIT_BLOB = "fdce171f47fd321a7c6ea883f47e88080f1a4f78"
R653_SOURCE_TRUST_GIT_BLOB = "684203e7a35dfb3b9c69aa5daccd3777b243b991"
N_RECORDS = 1721
VALID_CLASSES = {
    "ADOPTED",
    "BASELINE_RETAINED",
    "OPEN_VARIANT",
    "PARTIAL_CONSENSUS",
    "METADATA_ONLY",
}


GENERATION_LINE_RE = re.compile(r"^\*\*Generated by `analysis/r573_corpus_translation_v3\.py`.*$", re.MULTILINE)
EDITION4_GENERATION_LINE = (
    "**Generated from the hash-locked R573 edition-2 control by "
    "`analysis/r654_consensus_translation_edition.py` (deterministic, stdlib only). "
    "Do not edit generated surfaces by hand.** **EDITION 4 / CONSENSUS EDITION** — "
    "the R573 analytical rendering is retained as the immutable control; one "
    "edition-anchored transcription change (HT119 67→68) and 53 support-metadata "
    "corrections are selected, while every unresolved source disagreement remains "
    "an explicit parallel variant or apparatus entry. R653's source-trust layer is "
    "preserved as `CORPUS_TRANSLATION_SOURCE_TRUST.md`; this edition adds the "
    "decision and consensus layer rather than erasing that audit surface."
)
EDITION4_PARAGRAPH = (
    "**WHAT CHANGED IN EDITION 4 (consensus transcription overlay, r654).** "
    "This is now a critical edition rather than a silent rebase. Decision classes "
    "are `ADOPTED`, `BASELINE_RETAINED`, `OPEN_VARIANT`, `PARTIAL_CONSENSUS`, and "
    "`METADATA_ONLY`. Only HT119's personnel numeral 67→68 is selected at the text "
    "level because it is independently anchored to the printed GORILA reading. The "
    "other five R617 numeral revisions, five later numeral candidates, and all "
    "word/sign/segmentation disputes remain visibly paired. Fifty-three support "
    "corrections are selected in headers, but the frozen R573 genre, register and "
    "READ/FUNCTION/OPAQUE assignments are not recomputed. The official R527 frozen "
    "closure headline remains 16/26 = 61.5%; under the adopted-only HT119 overlay it "
    "would be 17/26 = 65.4%. The separately registered R632 event cell is 17/27 = "
    "63.0%. These denominators are not conflated."
)
APPARATUS_LEGEND = (
    "**CONSENSUS NOTATION.** `⟦baseline | alternative⟧` means the baseline remains "
    "selected and the alternative is unresolved. Per-record `Consensus apparatus "
    "(r654)` bullets give the decision class, source and unlock. A displayed support "
    "correction is metadata only unless stated otherwise. Candidate notes never "
    "license a reading. The complete machine-readable ledger is "
    "`data/consensus/transcription_decisions.tsv.xz.b64`; open items are filtered in "
    "`reports/consensus/open_variants.tsv.xz.b64`."
)

R573_FOOTER = (
    "*End of corpus rendering. EDITION 2 — generated by "
    "analysis/r573_corpus_translation_v3.py (r573, seed 573; coverage v3 per r572); "
    "validation, statistics and the edition-1→2 delta census in "
    "analysis/r573_corpus_translation_v3_results.txt. Edition-1 record: "
    "analysis/r560_corpus_translation.py and "
    "analysis/r560_corpus_translation_results.txt.*"
)
EDITION4_FOOTER = (
    "*End of corpus rendering. EDITION 4 / CONSENSUS EDITION — generated by "
    "analysis/r654_consensus_translation_edition.py from the hash-locked R573 "
    "edition-2 control. Exact historical and source-trust snapshots remain in "
    "CORPUS_TRANSLATION_R573.md and "
    "CORPUS_TRANSLATION_SOURCE_TRUST.md; audit outputs are in "
    "analysis/r654_consensus_translation_edition_results.txt and "
    "reports/consensus/.*"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def read_gzip_bytes(path: Path) -> bytes:
    with gzip.open(path, "rb") as f:
        return f.read()


def read_xz_bytes(path: Path) -> bytes:
    return lzma.decompress(path.read_bytes(), format=lzma.FORMAT_XZ)


def read_base64_parts(paths: tuple[Path, ...]) -> bytes:
    encoded = "".join(path.read_text(encoding="ascii").strip() for path in paths)
    return base64.b64decode(encoded, validate=True)


def write_base64_parts(paths: tuple[Path, ...], data: bytes) -> None:
    encoded = base64.b64encode(data).decode("ascii")
    chunks = [encoded[i:i + B64_PART_WIDTH] for i in range(0, len(encoded), B64_PART_WIDTH)]
    if len(chunks) != len(paths):
        raise AssertionError(f"part count drift for {paths[0]}: expected {len(paths)}, got {len(chunks)}")
    for path, chunk in zip(paths, chunks, strict=True):
        write_text(path, chunk + "\n")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def deterministic_gzip(data: bytes) -> bytes:
    out = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=out, mtime=0, compresslevel=9) as gz:
        gz.write(data)
    return out.getvalue()


def deterministic_xz(data: bytes) -> bytes:
    return lzma.compress(
        data, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64,
        preset=9 | lzma.PRESET_EXTREME,
    )


def split_markdown(text: str) -> tuple[str, list[str], dict[str, str]]:
    matches = list(re.finditer(r"(?m)^### ([^\n]+)\n", text))
    if len(matches) != N_RECORDS:
        raise AssertionError(f"expected {N_RECORDS} R573 records, found {len(matches)}")
    preamble = text[: matches[0].start()]
    order: list[str] = []
    sections: dict[str, str] = {}
    for i, match in enumerate(matches):
        rid = match.group(1).strip()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        if rid in sections:
            raise AssertionError(f"duplicate record heading {rid}")
        order.append(rid)
        sections[rid] = text[match.start():end].rstrip() + "\n\n"
    return preamble, order, sections


def parse_code_lines(section: str) -> list[tuple[int, str]]:
    match = re.search(r"```\n(.*?)\n```", section, re.DOTALL)
    if not match:
        return []
    rows: list[tuple[int, str]] = []
    for raw in match.group(1).splitlines():
        m = re.match(r"\s*(\d+)\s*│\s?(.*)$", raw)
        if m:
            rows.append((int(m.group(1)), m.group(2)))
    return rows


def replace_once(text: str, old: str, new: str, *, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise AssertionError(f"{label}: expected one occurrence of {old!r}, found {count}")
    return text.replace(old, new, 1)


def normalize_header_support(section: str, rid: str, old: str, new: str) -> str:
    lines = section.splitlines()
    if len(lines) < 2 or not lines[1].startswith("**"):
        raise AssertionError(f"{rid}: header line not found")
    header = lines[1]
    if rid in ZA_TABLETS:
        annotated = "Tablet [data mistag ‘Stone vessel’ — corrected by the ZA ID-series gate, r529/r534]"
        if annotated not in header:
            raise AssertionError(f"{rid}: ZA annotated support not found")
        header = header.replace(annotated, new, 1)
    else:
        needle = f" · {old} ·"
        if needle not in header:
            raise AssertionError(f"{rid}: support {old!r} not found in header")
        header = header.replace(needle, f" · {new} ·", 1)
    lines[1] = header
    return "\n".join(lines) + ("\n" if section.endswith("\n") else "")


def insert_bullets(section: str, bullets: Iterable[str]) -> str:
    bullets = list(bullets)
    if not bullets:
        return section
    markers = ["\n```\n", "\n*(no surviving content tokens)*"]
    positions = [(section.find(marker), marker) for marker in markers if section.find(marker) >= 0]
    if not positions:
        raise AssertionError("section content anchor not found")
    idx, _marker = min(positions, key=lambda item: item[0])
    prefix = section[:idx].rstrip()
    suffix = section[idx:]
    return prefix + "\n" + "\n".join(bullets) + "\n" + suffix


def short_decision_bullet(d: Decision) -> str:
    if d.decision_class == "METADATA_ONLY":
        return (
            f"- Consensus metadata (r654): **{d.decision_class}** — "
            f"{d.baseline} → {d.alternative}; {d.note}. Frozen analytical labels retained."
        )
    chosen = "selected " + d.selected if d.decision_class == "ADOPTED" else "baseline retained"
    if d.decision_class == "PARTIAL_CONSENSUS":
        chosen = "partial agreement recorded; baseline display retained"
    return (
        f"- Consensus apparatus (r654): **{d.decision_class} / {d.status}** — "
        f"{d.locus}: `{d.baseline}` ↔ `{d.alternative}`; {chosen}. "
        f"Source: {d.source}. Unlock: {d.action_or_unlock}."
    )


def update_preamble(preamble: str) -> str:
    if not GENERATION_LINE_RE.search(preamble):
        raise AssertionError("R573 generation line not found")
    out = GENERATION_LINE_RE.sub(EDITION4_GENERATION_LINE, preamble, count=1)
    anchor = "**WHAT CHANGED IN EDITION 2"
    idx = out.find(anchor)
    if idx < 0:
        raise AssertionError("edition-2 paragraph anchor not found")
    out = out[:idx] + EDITION4_PARAGRAPH + "\n\n" + APPARATUS_LEGEND + "\n\n" + out[idx:]
    return out


def build_consensus(r573_text: str) -> tuple[str, list[str], dict[str, str], dict[str, list[Decision]]]:
    preamble, order, sections = split_markdown(r573_text)
    by_record: dict[str, list[Decision]] = defaultdict(list)
    for d in DECISIONS:
        # The GO2 decision is shared by two record faces.
        if d.record_id == "GO2r/GO2v":
            by_record["GO2r"].append(d)
            by_record["GO2v"].append(d)
        else:
            by_record[d.record_id].append(d)

    # Adopted text change and its arithmetic summary.
    s = sections["HT119"]
    s = replace_once(s, "PERSONNEL(+unread-adjunct) 67", "PERSONNEL(+unread-adjunct) 68", label="HT119 line 2")
    s = replace_once(
        s,
        "- Closure (r527): does NOT close — KU-RO 160 vs sum 158 (residual +2)",
        "- Closure (r527; adopted consensus overlay r654): NEAR-MISS — KU-RO 160 vs sum 159 (residual +1)",
        label="HT119 closure",
    )
    s = replace_once(
        s,
        "- Summary: Named-allocation roster; 9 quantified entry-line(s); commodities: PERSONNEL; total does NOT close (KU-RO 160, residual +2).",
        "- Summary: Named-allocation roster; 9 quantified entry-line(s); commodities: PERSONNEL; adopted-overlay total NEAR-MISS at 160 (residual +1).",
        label="HT119 summary",
    )
    sections["HT119"] = s

    # Simple unresolved alternatives become visible inline.
    for v in LINE_VARIANTS:
        sections[v.record_id] = replace_once(
            sections[v.record_id], v.old_fragment, v.replacement,
            label=f"{v.record_id} {v.decision_id}",
        )

    # Selected support metadata.
    for rid, (old, new, _kind) in METADATA_CHANGES.items():
        if rid not in sections:
            raise AssertionError(f"metadata record {rid} absent from corpus")
        sections[rid] = normalize_header_support(sections[rid], rid, old, new)

    # Per-record apparatus, exact complex alternatives, and candidate tier.
    for rid in order:
        bullets = [short_decision_bullet(d) for d in by_record.get(rid, [])]
        if rid in COMPLEX_ALTERNATIVES:
            bullets.append(f"- Parallel source sequence (r654): {COMPLEX_ALTERNATIVES[rid]}")
        if rid in CANDIDATE_NOTES:
            bullets.append(f"- Candidate status (r654): {CANDIDATE_NOTES[rid]}")
        sections[rid] = insert_bullets(sections[rid], bullets)

    consensus = update_preamble(preamble) + "".join(sections[rid] for rid in order)
    consensus = replace_once(consensus, R573_FOOTER, EDITION4_FOOTER, label="edition footer")
    return consensus.rstrip() + "\n", order, sections, by_record


def line_variant_lookup() -> dict[tuple[str, int], LineVariant]:
    out: dict[tuple[str, int], LineVariant] = {}
    for v in LINE_VARIANTS:
        key = (v.record_id, v.line_no)
        if key in out:
            raise AssertionError(f"duplicate inline variant key {key}")
        out[key] = v
    return out


def extract_header(section: str) -> str:
    lines = section.splitlines()
    if len(lines) < 2 or not (lines[1].startswith("**") and lines[1].endswith("**")):
        raise AssertionError("record header malformed")
    return lines[1][2:-2]


def extract_bullet(section: str, prefix: str) -> str:
    for line in section.splitlines():
        if line.startswith(prefix):
            return line[len(prefix):]
    return ""


def update_interpretive_translation(rid: str, line_no: int, baseline: str, translation: str) -> str:
    if rid == "HT119" and line_no == 2:
        translation = translation.replace("67 personnel", "68 personnel", 1)
    variant = line_variant_lookup().get((rid, line_no))
    if variant:
        translation = translation.rstrip()
        if translation.endswith("."):
            translation = translation[:-1]
        translation += f" [open transcription variant: {variant.alternative_note}]."
    return translation


def build_record_payload(
    order: list[str], sections: dict[str, str], by_record: dict[str, list[Decision]],
    interpretive_source: dict,
) -> list[dict]:
    source_by_id = {r["inscription_id"]: r for r in interpretive_source["records"]}
    if len(source_by_id) != N_RECORDS:
        raise AssertionError(f"interpretive source expected {N_RECORDS} records")
    variants = line_variant_lookup()
    payload: list[dict] = []
    for rid in order:
        source = source_by_id.get(rid)
        if source is None:
            raise AssertionError(f"interpretive source missing {rid}")
        parsed = parse_code_lines(sections[rid])
        source_lines = {int(x["line_no"]): x for x in source["lines"]}
        lines: list[dict] = []
        for line_no, consensus_line in parsed:
            src = source_lines.get(line_no)
            if src is None:
                raise AssertionError(f"{rid}: interpretive source missing line {line_no}")
            baseline = src["old"]
            if rid == "HT119" and line_no == 2:
                expected = baseline.replace("67", "68", 1)
                if consensus_line != expected:
                    raise AssertionError(f"HT119 consensus line drift: {consensus_line!r}")
            elif (rid, line_no) not in variants and consensus_line != baseline:
                raise AssertionError(
                    f"{rid} line {line_no}: unexplained transcription change\n"
                    f"baseline={baseline!r}\nconsensus={consensus_line!r}"
                )
            lines.append({
                "line_no": line_no,
                "baseline": baseline,
                "consensus": consensus_line,
                "interpretive": update_interpretive_translation(rid, line_no, baseline, src["translation"]),
                "confidence": src.get("confidence", ""),
                "decision_id": variants[(rid, line_no)].decision_id if (rid, line_no) in variants else ("R617-HT119" if rid == "HT119" and line_no == 2 else ""),
            })
        header = extract_header(sections[rid])
        summary = extract_bullet(sections[rid], "- Summary: ")
        closure = extract_bullet(sections[rid], "- Closure (r527): ") or extract_bullet(sections[rid], "- Closure (r527; adopted consensus overlay r654): ")
        decisions = [asdict(d) for d in by_record.get(rid, [])]
        payload.append({
            "inscription_id": rid,
            "site": source.get("site", ""),
            "header": header,
            "summary": summary,
            "closure": closure,
            "genre": source.get("genre", ""),
            "register": source.get("register", ""),
            "damage": source.get("damage", ""),
            "document_confidence": source.get("document_confidence", ""),
            "decisions": decisions,
            "candidate_status": CANDIDATE_NOTES.get(rid, ""),
            "complex_alternative": COMPLEX_ALTERNATIVES.get(rid, ""),
            "lines": lines,
        })
    return payload


def build_interpretive_markdown(records: list[dict]) -> str:
    out = [
        "# CORPUS TRANSLATION — consensus-aware interpretive English",
        "",
        "**Generated by `analysis/r654_consensus_translation_edition.py`.** This is the adventurous English surface, not an asserted decipherment. It uses the edition-4 consensus transcription: one adopted text correction, 53 adopted support-metadata corrections, and explicit unresolved variants. English paraphrases inherit the confidence and caveats of the R653 interpretive draft; an alternative transcription is never silently translated as though selected.",
        "",
        "Notation: `⟦baseline | alternative⟧` is an unresolved source variant. The left reading remains the selected display. `Consensus apparatus` bullets identify the source and unlock. For the conservative function-level rendering, use `CORPUS_TRANSLATION_CONSENSUS.md`.",
        "",
    ]
    for rec in records:
        out.append(f"### {rec['inscription_id']}")
        out.append(f"**{rec['header']}**")
        if rec["closure"]:
            out.append(f"- Closure: {rec['closure']}")
        out.append(f"- Summary: {rec['summary']}")
        for d in rec["decisions"]:
            out.append(short_decision_bullet(Decision(**d)))
        if rec["complex_alternative"]:
            out.append(f"- Parallel source sequence (r654): {rec['complex_alternative']}")
        if rec["candidate_status"]:
            out.append(f"- Candidate status (r654): {rec['candidate_status']}")
        out.append("")
        out.append("```text")
        for line in rec["lines"]:
            out.append(f"{line['line_no']:>4} │ {line['consensus']}")
            conf = f" [{line['confidence']}]" if line["confidence"] else ""
            out.append(f"     → {line['interpretive']}{conf}")
        out.append("```")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def decision_rows() -> list[dict[str, str]]:
    return [{k: str(v) for k, v in asdict(d).items()} for d in DECISIONS]


def write_tsv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=fieldnames, delimiter="\t", lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in fieldnames})
    raw = buf.getvalue().encode("utf-8")
    if path.name.endswith(".xz.b64"):
        write_text(path, base64.b64encode(deterministic_xz(raw)).decode("ascii") + "\n")
    elif path.suffix == ".gz":
        path.write_bytes(deterministic_gzip(raw))
    elif path.suffix == ".xz":
        path.write_bytes(deterministic_xz(raw))
    else:
        path.write_bytes(raw)


def build_consensus_tsv(records: list[dict]) -> list[dict]:
    rows: list[dict] = []
    for rec in records:
        for line in rec["lines"]:
            rows.append({
                "inscription_id": rec["inscription_id"],
                "site": rec["site"],
                "header": rec["header"],
                "line_no": line["line_no"],
                "baseline_transcription": line["baseline"],
                "consensus_transcription": line["consensus"],
                "interpretive_english": line["interpretive"],
                "confidence": line["confidence"],
                "decision_id": line["decision_id"],
            })
    return rows


def build_comparison_markdown(records: list[dict]) -> str:
    affected = [r for r in records if r["decisions"] or r["candidate_status"] or r["complex_alternative"]]
    decision_record_ids: set[str] = set()
    for d in DECISIONS:
        if d.record_id == "GO2r/GO2v":
            decision_record_ids.update({"GO2r", "GO2v"})
        else:
            decision_record_ids.add(d.record_id)
    rows = [
        "# Corpus translation comparison — R573 control / R654 consensus / interpretive English",
        "",
        "The searchable three-column browser is `CORPUS_TRANSLATION_COMPARISON.html`; its deterministic payload is split across `data/consensus/corpus_translation_comparison_payload.part00.js` through `part07.js`. It displays the exact frozen R573 line, the consensus line, and the consensus-aware interpretive English for all 1,721 records.",
        "",
        "## Edition policy",
        "",
        "- **Selected text change:** HT119 line 2, 67 → 68, independently edition-anchored.",
        "- **Selected metadata changes:** 53 support corrections.",
        "- **Unresolved readings:** shown as `⟦baseline | alternative⟧` or as full-sequence apparatus; none is silently selected.",
        "- **Analytical firewall:** R573 READ/FUNCTION/OPAQUE, genre, register and formula assignments stay frozen unless a future round explicitly reruns their dependencies.",
        "",
        "## Impact summary",
        "",
        f"- Records in corpus: {len(records)}",
        f"- Records carrying a decision/candidate/apparatus annotation: {len(affected)}",
        f"- Distinct corpus records represented in the decision ledger: {len(decision_record_ids)}",
        f"- Decision-ledger rows: {len(DECISIONS)}",
        f"- Open-variant rows: {sum(d.decision_class == 'OPEN_VARIANT' for d in DECISIONS)}",
        f"- Partial-consensus rows: {sum(d.decision_class == 'PARTIAL_CONSENSUS' for d in DECISIONS)}",
        "",
        "See `reports/consensus/transcription_impact.md` for the closure and dependency audit and `data/consensus/transcription_decisions.tsv.xz.b64` for every materialized decision.",
        "",
        "## Records with selected text or visible inline variants",
        "",
        "| record | status | locus | selected / displayed policy |",
        "|---|---|---|---|",
    ]
    for d in DECISIONS:
        if d.decision_class in {"ADOPTED", "OPEN_VARIANT", "PARTIAL_CONSENSUS"} and d.kind != "dating":
            policy = f"selected `{d.selected}`" if d.decision_class == "ADOPTED" else f"baseline `{d.selected}` retained; alternative visible"
            rows.append(f"| {d.record_id} | {d.decision_class} | {d.locus} | {policy} |")
    return "\n".join(rows).rstrip() + "\n"


def html_payload(records: list[dict]) -> list[dict]:
    compact = []
    for rec in records:
        compact.append({
            "id": rec["inscription_id"],
            "site": rec["site"],
            "header": rec["header"],
            "summary": rec["summary"],
            "closure": rec["closure"],
            "apparatus": [
                f"{d['decision_class']} / {d['status']}: {d['locus']} — {d['baseline']} ↔ {d['alternative']}; selected {d['selected']}."
                for d in rec["decisions"]
            ] + ([rec["complex_alternative"]] if rec["complex_alternative"] else []) + ([rec["candidate_status"]] if rec["candidate_status"] else []),
            "lines": [[x["line_no"], x["baseline"], x["consensus"], x["interpretive"], x["confidence"]] for x in rec["lines"]],
        })
    return compact


def build_html(records: list[dict]) -> tuple[str, list[str]]:
    raw = json.dumps(html_payload(records), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    encoded = base64.b64encode(deterministic_gzip(raw)).decode("ascii")
    width = (len(encoded) + len(OUT_BROWSER_PAYLOAD_PARTS) - 1) // len(OUT_BROWSER_PAYLOAD_PARTS)
    chunks = [encoded[i:i + width] for i in range(0, len(encoded), width)]
    if len(chunks) != len(OUT_BROWSER_PAYLOAD_PARTS):
        raise AssertionError("browser payload part count drift")
    payload_parts = [
        f'window.R654_PAYLOAD_PARTS = window.R654_PAYLOAD_PARTS || []; window.R654_PAYLOAD_PARTS.push("{chunk}");\n'
        for chunk in chunks
    ]
    # All user-controlled corpus text is inserted via textContent, never innerHTML.
    shell = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Linear A corpus translation comparison — R654</title>
<style>
:root { color-scheme: light dark; font-family: system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; }
body { margin: 0; }
header { position: sticky; top: 0; z-index: 3; padding: .8rem 1rem; background: Canvas; border-bottom: 1px solid GrayText; }
.controls { display: grid; grid-template-columns: minmax(12rem,1fr) minmax(10rem,2fr) auto; gap: .6rem; align-items: center; }
input,select,button { font: inherit; padding: .45rem; }
main { padding: 1rem; }
.meta { margin-bottom: 1rem; }
.badge { display: inline-block; padding: .15rem .45rem; border: 1px solid currentColor; border-radius: 999px; margin: .1rem .2rem .1rem 0; font-size: .82rem; }
.grid { display: grid; grid-template-columns: repeat(3,minmax(0,1fr)); gap: .8rem; }
.panel { border: 1px solid GrayText; border-radius: .5rem; overflow: hidden; }
.panel h2 { font-size: 1rem; margin: 0; padding: .65rem .8rem; border-bottom: 1px solid GrayText; }
.line { display: grid; grid-template-columns: 3.2rem minmax(0,1fr); gap: .55rem; padding: .42rem .65rem; border-bottom: 1px dotted color-mix(in srgb, CanvasText 25%, transparent); }
.line:last-child { border-bottom: 0; }
.no { text-align: right; opacity: .6; font-variant-numeric: tabular-nums; }
.txt { white-space: pre-wrap; overflow-wrap: anywhere; }
.changed { font-weight: 700; }
.apparatus { margin: .8rem 0; padding: .8rem; border-left: .25rem solid currentColor; }
.status { margin-left: .5rem; opacity: .75; }
@media (max-width: 900px) { .grid { grid-template-columns: 1fr; } .controls { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<header>
  <div><strong>Linear A corpus translation comparison — R654</strong> <span class="status" id="status">loading…</span></div>
  <div class="controls">
    <select id="record"></select>
    <input id="search" type="search" placeholder="Search record ID, site, transcription, English…">
    <button id="next">Next match</button>
  </div>
</header>
<main>
  <div class="meta" id="meta"></div>
  <div class="apparatus" id="apparatus" hidden></div>
  <div class="grid">
    <section class="panel"><h2>Frozen R573 control</h2><div id="old"></div></section>
    <section class="panel"><h2>R654 consensus transcription</h2><div id="consensus"></div></section>
    <section class="panel"><h2>Consensus-aware interpretive English</h2><div id="interpretive"></div></section>
  </div>
</main>
<script src="data/consensus/corpus_translation_comparison_payload.part00.js"></script>
<script src="data/consensus/corpus_translation_comparison_payload.part01.js"></script>
<script src="data/consensus/corpus_translation_comparison_payload.part02.js"></script>
<script src="data/consensus/corpus_translation_comparison_payload.part03.js"></script>
<script src="data/consensus/corpus_translation_comparison_payload.part04.js"></script>
<script src="data/consensus/corpus_translation_comparison_payload.part05.js"></script>
<script src="data/consensus/corpus_translation_comparison_payload.part06.js"></script>
<script src="data/consensus/corpus_translation_comparison_payload.part07.js"></script>
<script>
const DATA_GZIP_BASE64 = (window.R654_PAYLOAD_PARTS || []).join("");
let records = [], filtered = [], current = 0, lastQuery = "";
const $ = id => document.getElementById(id);
async function loadData() {
  const bytes = Uint8Array.from(atob(DATA_GZIP_BASE64), c => c.charCodeAt(0));
  if (!("DecompressionStream" in window)) throw new Error("This browser lacks DecompressionStream support.");
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
  records = JSON.parse(await new Response(stream).text());
  filtered = records;
  populate(records);
  show(0);
  $("status").textContent = `${records.length.toLocaleString()} records · one adopted text change · unresolved variants explicit`;
}
function populate(list) {
  const select = $("record"); select.textContent = "";
  list.forEach((r,i) => { const o=document.createElement("option"); o.value=i; o.textContent=`${r.id} — ${r.site}`; select.appendChild(o); });
}
function appendLine(root,n,text,changed=false) {
  const row=document.createElement("div"); row.className="line";
  const no=document.createElement("div"); no.className="no"; no.textContent=n;
  const txt=document.createElement("div"); txt.className="txt"+(changed?" changed":""); txt.textContent=text;
  row.append(no,txt); root.appendChild(row);
}
function show(i) {
  if (!filtered.length) return;
  current=Math.max(0,Math.min(i,filtered.length-1)); $("record").value=String(current);
  const r=filtered[current];
  $("meta").textContent="";
  const h=document.createElement("h1"); h.textContent=r.id; $("meta").appendChild(h);
  [r.header,r.summary,r.closure].filter(Boolean).forEach(t=>{const p=document.createElement("p");p.textContent=t;$("meta").appendChild(p);});
  const a=$("apparatus"); a.textContent=""; a.hidden=!r.apparatus.length;
  r.apparatus.forEach(t=>{const p=document.createElement("div");p.textContent=t;a.appendChild(p);});
  ["old","consensus","interpretive"].forEach(id=>$(id).textContent="");
  r.lines.forEach(x=>{ appendLine($("old"),x[0],x[1]); appendLine($("consensus"),x[0],x[2],x[1]!==x[2]); appendLine($("interpretive"),x[0],x[3]+(x[4]?` [${x[4]}]`:"")); });
}
function runSearch(step=false) {
  const q=$("search").value.trim().toLocaleLowerCase();
  const sameQuery = q === lastQuery;
  if (!q) {
    filtered=records; populate(filtered);
    current = step && sameQuery ? (current+1)%filtered.length : 0;
    lastQuery=q; show(current); return;
  }
  const found=records.filter(r=>JSON.stringify(r).toLocaleLowerCase().includes(q));
  current = step && sameQuery && found.length ? (current+1)%found.length : 0;
  filtered=found; lastQuery=q; populate(filtered); if(found.length) show(current);
  $("status").textContent=`${found.length} match${found.length===1?"":"es"} of ${records.length}`;
}
$("record").addEventListener("change",e=>show(Number(e.target.value)));
$("search").addEventListener("input",()=>runSearch(false));
$("next").addEventListener("click",()=>runSearch(true));
loadData().catch(err=>{$("status").textContent="load failed: "+err.message; console.error(err);});
</script>
</body>
</html>
"""
    return shell, payload_parts


def build_surface_index(kind: str, artifact_parts: tuple[Path, ...]) -> str:
    browser = "`CORPUS_TRANSLATION_COMPARISON.html`"
    artifact_rel = artifact_parts[0].relative_to(REPO).as_posix().replace(".part00.b64", ".part*.b64")
    artifact_name = artifact_parts[0].name.split(".xz.part", 1)[0]
    if kind == "consensus":
        title = "# CORPUS TRANSLATION — R654 consensus edition"
        body = (
            "This is the canonical landing surface for the current consensus transcription. "
            f"The committed complete 1,721-record surface is preserved losslessly in the searchable three-column view {browser}. "
            f"Running the generator materializes the conservative Markdown derivative as `{artifact_rel}`."
        )
    else:
        title = "# CORPUS TRANSLATION — consensus-aware interpretive English"
        body = (
            f"The committed complete 1,721-record interpretive surface is {browser}. Running the "
            f"generator materializes the best-effort Markdown derivative as `{artifact_rel}`. Read it "
            "alongside the frozen R573 control and R654 critical text."
        )
    return "\n".join([
        title, "",
        "**Generated by `analysis/r654_consensus_translation_edition.py`; do not edit generated artifacts by hand.**",
        "", body, "",
        "## Policy", "",
        "- One selected transcription change: HT119 `67 → 68`.",
        "- Fifty-three selected support-metadata corrections.",
        "- Twenty-seven open variants and four partial-consensus decisions remain explicit.",
        "- No READ/FUNCTION/OPAQUE grade moved.",
        "- Exact R653 source-trust edition: `CORPUS_TRANSLATION_SOURCE_TRUST.md`.",
        "- Decision ledger: `data/consensus/transcription_decisions.tsv.xz.b64`.",
        "- Structured corpus: `data/consensus/linear_a_consensus.json.xz.part*.b64` and `.tsv.xz.part*.b64`.",
        "",
        "## Materialize the complete Markdown derivative", "",
        f"```bash\npython analysis/r654_consensus_translation_edition.py\ncat {artifact_rel} | base64 -d | xz -dc > /tmp/{artifact_name}\n```",
        "",
        "The rebuild-only compressed monolith is byte-for-byte deterministic and hash-listed in "
        "`analysis/r654_consensus_translation_edition_results.txt`.",
        "",
    ])


def build_impact(records: list[dict]) -> tuple[str, list[dict]]:
    inline_ids = {v.decision_id for v in LINE_VARIANTS}
    affected_records = sorted({d.record_id for d in DECISIONS} | set(CANDIDATE_NOTES) | set(COMPLEX_ALTERNATIVES))
    rows = []
    for d in DECISIONS:
        rows.append({
            "decision_id": d.decision_id,
            "record_id": d.record_id,
            "decision_class": d.decision_class,
            "kind": d.kind,
            "selected_text_or_metadata_changed": "YES" if d.decision_class in {"ADOPTED", "METADATA_ONLY"} else "NO",
            "visible_inline": "YES" if d.decision_id in inline_ids else "NO",
            "closure_effect": d.interpretation_effect if "closure" in d.interpretation_effect or d.record_id in {"HT119", "HT127b", "HT27a", "HT9a"} else "none",
            "dependency_rerun": "HT119 adopted-only closure cell" if d.decision_id == "R617-HT119" else "none; variant/apparatus or metadata only",
            "note": d.note,
        })
    md = f"""# R654 consensus-transcription impact audit

## Net result

- **Corpus coverage:** {len(records)}/{N_RECORDS} records and every parsed line represented.
- **Selected transcription changes:** 1 — HT119 line 2, personnel numeral 67 → 68.
- **Selected support-metadata changes:** {len(METADATA_CHANGES)}.
- **Open variants:** {sum(d.decision_class == 'OPEN_VARIANT' for d in DECISIONS)} decision rows; {len(LINE_VARIANTS)} are simple enough to display inline, and the remaining complex alternatives are preserved in apparatus text.
- **Partial-consensus decisions:** {sum(d.decision_class == 'PARTIAL_CONSENSUS' for d in DECISIONS)}.
- **Grade changes:** 0. No READ, FUNCTION, OPAQUE, formula, name-slot, genre or register grade is promoted here.

## Arithmetic and closure

The official frozen R527 headline remains **16/26 = 61.5%**. Selecting the independently edition-anchored HT119 correction changes its section from residual +2 to residual +1 and therefore gives an **adopted-only overlay of 17/26 = 65.4%**. The R632 registered correction-event cell is separately **17/27 = 63.0%** under its own event definition. These are intentionally reported side by side rather than merged.

HT127b 292 would close its nested total exactly, but 292 remains an open source variant. HT27a 355 would move its residual away from closure (+13 → +33). HT9a's 3/4 versus 1/5 dispute changes no registered fraction pin and no closure verdict. The fraction pins J=1/2 and 1/8 therefore remain correction-robust under r639.

## Dependency audit

Only the adopted HT119 closure cell is recomputed. The 53 support corrections alter displayed metadata but do not retroactively change R573's frozen analytical genre/tier assignments. Segmentation, sign and word alternatives are displayed without feeding them into formula, morphology, anchor, name or coverage tests. Future adoption must name and rerun the affected dependency before any headline moves.

## Reproducibility firewall

The exact R573 control is stored as `CORPUS_TRANSLATION_R573.md` and gated by SHA-256 `{R573_SHA256}` and Git blob `{R573_GIT_BLOB}`. The interpretive source payload is likewise versioned and compressed; its uncompressed SHA-256 is `0e0420f0cc96de9823dcf4dbbd581d0831a5124bc906c0ae19d2ce29ec0b170a`. R654 regenerates every output from those inputs without reading the mutable top-level translation files.
"""
    return md, rows


def build_manifests(r573_raw: bytes, interpretive_raw: bytes) -> tuple[str, str, str]:
    consensus_manifest = {
        "round": 654,
        "edition": 4,
        "generator": "analysis/r654_consensus_translation_edition.py",
        "r573_control": {
            "path": "CORPUS_TRANSLATION_R573.md",
            "uncompressed_sha256": R573_SHA256,
            "git_blob": R573_GIT_BLOB,
        },
        "r653_source_trust_snapshot": {
            "path": "CORPUS_TRANSLATION_SOURCE_TRUST.md",
            "git_blob": R653_SOURCE_TRUST_GIT_BLOB,
            "note": "tree alias of the exact edition-3 CORPUS_TRANSLATION.md blob",
        },
        "r653_interpretive_source": {
            "path": "data/interpretive/r653_interpretive_records.json",
            "uncompressed_sha256": INTERPRETIVE_SOURCE_SHA256,
            "records": N_RECORDS,
        },
        "policy": {
            "selected_text_changes": 1,
            "selected_metadata_changes": len(METADATA_CHANGES),
            "open_variants": sum(d.decision_class == "OPEN_VARIANT" for d in DECISIONS),
            "partial_consensus": sum(d.decision_class == "PARTIAL_CONSENSUS" for d in DECISIONS),
            "grade_moves": 0,
        },
        "publication": {
            "committed_complete_surface": "CORPUS_TRANSLATION_COMPARISON.html + data/consensus/corpus_translation_comparison_payload.part*.js",
            "heavy_markdown_tsv_json_derivatives": "rebuild-only; generated deterministically by the R654 script",
        },
    }
    interpretive_manifest = {
        "label": "frozen R653 full-corpus interpretive source (plain JSON, revision 1)",
        "path": "data/interpretive/r653_interpretive_records.json",
        "records": N_RECORDS,
        "revision": "1 — legacy formula ≈-glosses neutralized (analysis/r654_interpretive_gloss_revision.py)",
        "original_payload_sha256": "0e0420f0cc96de9823dcf4dbbd581d0831a5124bc906c0ae19d2ce29ec0b170a",
        "uncompressed_bytes": len(interpretive_raw),
        "uncompressed_sha256": INTERPRETIVE_SOURCE_SHA256,
        "r573_old_translation_blob": R573_GIT_BLOB,
        "status": "FROZEN_INPUT_NOT_A_DECIPHERMENT",
    }
    readme = f"""# Frozen interpretive source payload

`r653_interpretive_records.json` is the complete 1,721-record best-effort English source used by R654. It is committed as a frozen input in plain JSON (converted losslessly from the original base64/xz payload), not as an asserted decipherment and not as a replacement for the conservative rendering. R654 applies the consensus transcription and explicit variant apparatus on top of it.

**Revision 1** (`analysis/r654_interpretive_gloss_revision.py`): the legacy formula ≈-glosses — value-semantic readings of libation-formula words, the class the canonical programme tested and refused to promote (r518) — are neutralized; canonical slot vocabulary, role-class hedged glosses and carried-heading inferences are kept. Removal ledger: `analysis/r654_interpretive_gloss_revision_results.txt`.

- Uncompressed SHA-256: `{INTERPRETIVE_SOURCE_SHA256}`
- As-delivered payload SHA-256 (pre-revision): `0e0420f0cc96de9823dcf4dbbd581d0831a5124bc906c0ae19d2ce29ec0b170a`
- Records: {N_RECORDS}
- Frozen R573 transcription blob referenced by the payload: `{R573_GIT_BLOB}`

The payload already contains the old function-level line, the interpretive English, confidence, speculative items and opaque items per record. Its generation history predates the committed R654 consensus post-processor; therefore R654 hash-locks the file rather than pretending to regenerate the original English choices.
"""
    return (
        json.dumps(consensus_manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        json.dumps(interpretive_manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        readme,
    )


def build_reports_readme() -> str:
    return """# Consensus translation surfaces (R654)

This directory is the audit surface for the consensus transcription edition.

- `../../data/consensus/transcription_decisions.tsv.xz.b64` — canonical decision ledger. One row per adjudicated, open, partial or metadata departure materialized by R654.
- `open_variants.tsv.xz.b64` — the unresolved subset, including partial-consensus cases.
- `transcription_impact.tsv.xz.b64` — whether each decision changes selected text/metadata, appears inline, or triggers a dependency rerun.
- `transcription_impact.md` — narrative impact and arithmetic audit.
- `../../data/consensus/linear_a_consensus.tsv.xz.part*.b64` — rebuild-only base64-sharded XZ TSV, one row per corpus line.
- `../../data/consensus/linear_a_consensus.json.xz.part*.b64` — rebuild-only full structured record payload.

The top-level `CORPUS_TRANSLATION.md` and `CORPUS_TRANSLATION_CONSENSUS.md` are canonical landing pages; the committed complete record surface is the comparison browser, while the compressed Markdown/TSV/JSON derivatives are regenerated on demand. `CORPUS_TRANSLATION_SOURCE_TRUST.md` preserves the exact R653 edition-3 annotation surface by blob identity. `CORPUS_TRANSLATION_INTERPRETIVE.md` is deliberately more adventurous. `CORPUS_TRANSLATION_COMPARISON.html` is the searchable three-column browser.

No unresolved alternative is silently selected. The 218-row raw divergence catalogue remains a source-comparison input; R654 materializes the adjudicated/queued decisions rather than pretending every raw extraction difference is an editorial verdict.
"""


def validate_outputs(r573: bytes, consensus: str, records: list[dict], html_text: str, payload_parts: list[str]) -> dict[str, object]:
    if sha256_bytes(r573) != R573_SHA256:
        raise AssertionError("R573 SHA-256 mismatch")
    if git_blob_sha1(r573) != R573_GIT_BLOB:
        raise AssertionError("R573 git blob mismatch")
    if consensus.count("\n### ") != N_RECORDS:
        raise AssertionError("consensus record count mismatch")
    if len(records) != N_RECORDS:
        raise AssertionError("structured record count mismatch")
    if sum(d.decision_class == "ADOPTED" for d in DECISIONS) != 1:
        raise AssertionError("adopted text decision count drift")
    if sum(d.decision_class == "METADATA_ONLY" for d in DECISIONS) != 53:
        raise AssertionError("metadata decision count drift")
    by_id = {r["inscription_id"]: r for r in records}
    ht119 = by_id["HT119"]
    line2 = next(x for x in ht119["lines"] if x["line_no"] == 2)
    if line2["baseline"] != "PERSONNEL(+unread-adjunct) 67" or line2["consensus"] != "PERSONNEL(+unread-adjunct) 68":
        raise AssertionError("HT119 adoption not exact")
    if "residual +1" not in ht119["closure"]:
        raise AssertionError("HT119 closure not recomputed")
    for v in LINE_VARIANTS:
        rec = by_id[v.record_id]
        line = next(x for x in rec["lines"] if x["line_no"] == v.line_no)
        if "⟦" not in line["consensus"] or "|" not in line["consensus"]:
            raise AssertionError(f"{v.decision_id}: unresolved variant not visible")
    for rid, (_old, new, _kind) in METADATA_CHANGES.items():
        if f" · {new} ·" not in by_id[rid]["header"]:
            raise AssertionError(f"{rid}: metadata correction absent")
    if "corpus_translation_comparison_payload.part00.js" not in html_text or "DecompressionStream" not in html_text:
        raise AssertionError("comparison HTML shell missing")
    if len(payload_parts) != len(OUT_BROWSER_PAYLOAD_PARTS) or any("R654_PAYLOAD_PARTS.push" not in x for x in payload_parts):
        raise AssertionError("comparison payload parts missing")
    return {
        "records": len(records),
        "decisions": len(DECISIONS),
        "adopted_text": 1,
        "metadata": 53,
        "open_variants": sum(d.decision_class == "OPEN_VARIANT" for d in DECISIONS),
        "partial_consensus": sum(d.decision_class == "PARTIAL_CONSENSUS" for d in DECISIONS),
        "inline_variants": len(LINE_VARIANTS),
        "candidate_annotations": len(CANDIDATE_NOTES),
    }


def generate() -> dict[str, object]:
    r573 = R573_CONTROL.read_bytes()
    if sha256_bytes(r573) != R573_SHA256 or git_blob_sha1(r573) != R573_GIT_BLOB:
        raise SystemExit("ABORT: immutable R573 control hash mismatch")
    r573_text = r573.decode("utf-8")
    interpretive_raw = INTERPRETIVE_SOURCE.read_bytes()
    if sha256_bytes(interpretive_raw) != INTERPRETIVE_SOURCE_SHA256:
        raise SystemExit("ABORT: frozen R653 interpretive source hash mismatch")
    interpretive_source = json.loads(interpretive_raw.decode("utf-8"))

    consensus, order, sections, by_record = build_consensus(r573_text)
    records = build_record_payload(order, sections, by_record, interpretive_source)
    interpretive_md = build_interpretive_markdown(records)
    comparison_md = build_comparison_markdown(records)
    comparison_html, browser_payload_parts = build_html(records)
    impact_md, impact_rows = build_impact(records)

    consensus_index = build_surface_index("consensus", OUT_CONSENSUS_MD_PARTS)
    interpretive_index = build_surface_index("interpretive", OUT_INTERPRETIVE_MD_PARTS)
    write_text(OUT_CANONICAL, consensus_index)
    write_text(OUT_CONSENSUS, consensus_index)
    write_text(OUT_INTERPRETIVE, interpretive_index)
    write_base64_parts(OUT_CONSENSUS_MD_PARTS, deterministic_xz(consensus.encode("utf-8")))
    write_base64_parts(OUT_INTERPRETIVE_MD_PARTS, deterministic_xz(interpretive_md.encode("utf-8")))
    write_text(OUT_COMPARISON_MD, comparison_md)
    write_text(OUT_COMPARISON_HTML, comparison_html)
    for path, payload_part in zip(OUT_BROWSER_PAYLOAD_PARTS, browser_payload_parts, strict=True):
        write_text(path, payload_part)
    write_text(OUT_IMPACT_MD, impact_md)
    write_text(OUT_README, build_reports_readme())
    consensus_manifest, interpretive_manifest, interpretive_readme = build_manifests(
        r573, interpretive_raw
    )
    write_text(OUT_MANIFEST, consensus_manifest)
    write_text(OUT_INTERPRETIVE_MANIFEST, interpretive_manifest)
    write_text(OUT_INTERPRETIVE_README, interpretive_readme)

    decision_fields = [f.name for f in Decision.__dataclass_fields__.values()]
    write_tsv(OUT_DECISIONS, decision_rows(), decision_fields)
    write_tsv(
        OUT_OPEN,
        [asdict(d) for d in DECISIONS if d.decision_class in {"OPEN_VARIANT", "PARTIAL_CONSENSUS"}],
        decision_fields,
    )
    consensus_rows = build_consensus_tsv(records)
    tsv_buf = io.StringIO(newline="")
    tsv_fields = ["inscription_id", "site", "header", "line_no", "baseline_transcription", "consensus_transcription", "interpretive_english", "confidence", "decision_id"]
    tsv_writer = csv.DictWriter(tsv_buf, fieldnames=tsv_fields, delimiter="\t", lineterminator="\n")
    tsv_writer.writeheader()
    for row in consensus_rows:
        tsv_writer.writerow({k: row.get(k, "") for k in tsv_fields})
    write_base64_parts(OUT_CONSENSUS_TSV_PARTS, deterministic_xz(tsv_buf.getvalue().encode("utf-8")))
    write_tsv(
        OUT_IMPACT_TSV, impact_rows,
        ["decision_id", "record_id", "decision_class", "kind", "selected_text_or_metadata_changed", "visible_inline", "closure_effect", "dependency_rerun", "note"],
    )
    structured = {
        "round": 654,
        "edition": 4,
        "status": "CONSENSUS_TRANSCRIPTION_OVERLAY",
        "policy": {
            "r573_sha256": R573_SHA256,
            "r573_git_blob": R573_GIT_BLOB,
            "selected_text_changes": 1,
            "selected_metadata_changes": 53,
            "decision_classes": sorted(VALID_CLASSES),
            "official_frozen_closure": "16/26 = 61.5%",
            "adopted_only_closure_overlay": "17/26 = 65.4%",
            "r632_registered_event_cell": "17/27 = 63.0%",
        },
        "records": records,
    }
    structured_raw = (json.dumps(structured, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    write_base64_parts(OUT_CONSENSUS_JSON_PARTS, deterministic_xz(structured_raw))

    stats = validate_outputs(r573, consensus, records, comparison_html, browser_payload_parts)
    outputs = [
        OUT_CANONICAL, OUT_CONSENSUS, OUT_INTERPRETIVE,
        *OUT_CONSENSUS_MD_PARTS, *OUT_INTERPRETIVE_MD_PARTS,
        OUT_COMPARISON_MD, OUT_COMPARISON_HTML, *OUT_BROWSER_PAYLOAD_PARTS,
        OUT_DECISIONS, *OUT_CONSENSUS_TSV_PARTS, *OUT_CONSENSUS_JSON_PARTS,
        OUT_OPEN, OUT_IMPACT_TSV, OUT_IMPACT_MD, OUT_README, OUT_MANIFEST,
        OUT_INTERPRETIVE_MANIFEST, OUT_INTERPRETIVE_README,
    ]
    result_lines = [
        "R654 CONSENSUS TRANSLATION EDITION — RESULTS",
        "STATUS: PASS",
        f"R573_SHA256: {R573_SHA256}",
        f"R573_GIT_BLOB: {R573_GIT_BLOB}",
        f"R653_INTERPRETIVE_SOURCE_SHA256: {INTERPRETIVE_SOURCE_SHA256}",
        f"RECORDS: {stats['records']}",
        f"DECISION_ROWS: {stats['decisions']}",
        f"ADOPTED_TEXT_CHANGES: {stats['adopted_text']}",
        f"ADOPTED_METADATA_CHANGES: {stats['metadata']}",
        f"OPEN_VARIANTS: {stats['open_variants']}",
        f"PARTIAL_CONSENSUS: {stats['partial_consensus']}",
        f"INLINE_VARIANTS: {stats['inline_variants']}",
        f"CANDIDATE_ANNOTATIONS: {stats['candidate_annotations']}",
        "FROZEN_R527_CLOSURE: 16/26 = 61.5%",
        "ADOPTED_ONLY_OVERLAY_CLOSURE: 17/26 = 65.4%",
        "R632_REGISTERED_EVENT_CELL: 17/27 = 63.0%",
        "GRADE_MOVES: 0",
        "COMMIT_POLICY: complete browser + frozen inputs + audit ledgers committed; heavy Markdown/TSV/JSON derivatives rebuild-only",
        "OUTPUTS:",
    ]
    for p in outputs:
        data = p.read_bytes()
        result_lines.append(f"  {p.relative_to(REPO)}\t{len(data)} bytes\tsha256={sha256_bytes(data)}")
    write_text(OUT_RESULTS, "\n".join(result_lines) + "\n")
    return {**stats, "outputs": [str(p.relative_to(REPO)) for p in outputs]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true", help="print machine-readable summary")
    args = parser.parse_args(argv)
    stats = generate()
    if args.json:
        print(json.dumps(stats, ensure_ascii=False, sort_keys=True))
    else:
        print("R654 consensus translation edition generated and validated.")
        print(json.dumps(stats, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
