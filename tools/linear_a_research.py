#!/usr/bin/env python3
"""Shared, calibration-first helpers for post-r624 Linear A experiments.

The historical repository contains several corpus surfaces with slightly
different schemas.  This module deliberately discovers and scores them rather
than hard-coding an author-specific machine path.  A source is accepted only if
it reproduces a small frozen set of document/token anchors used by r623-r624.

Conventional sign labels are handled as strings.  Nothing in this module treats
a transliteration label as a proved phonetic value or a gloss.
"""
from __future__ import annotations

import csv
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Iterator, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_JE = {
    "KH6": "RI-TA-JE",
    "KN22A": "KA-JE",
    "PEZG6": "TA-NA-MA-JE",
    "THEZB7": "A-JE",
    "ARKHZC8": "*306-TA-JE",
    "FOZC1": "*306-TA-JE",
    "THEZB6": "A-TA-NA-JE",
    "LACHZA1": "SE-JE",
}

ID_KEYS = (
    "id", "name", "siglum", "identifier", "code", "document", "doc_id",
    "inscription_id", "inscriptionId", "title",
)
SITE_KEYS = ("site", "findspot", "provenance", "place", "location")
SUPPORT_KEYS = ("support", "object", "medium", "material", "document_type", "type")
TEXT_KEYS = (
    # The committed lineara.xyz snapshot stores Unicode sign glyphs in
    # ``transcription`` and the conventional sign labels used by the analyses
    # in ``transliteratedWords``.  Prefer the latter whenever both exist.
    "transliteratedWords", "transliterated_words",
    "transliteration", "transliterations", "transcription", "transcriptions",
    "text", "inscribedText", "inscriptionText", "reading", "content",
    "lines", "line", "words", "tokens", "faces", "sides", "inscription",
)
META_EXCLUDE = {
    "site", "findspot", "provenance", "place", "location", "support", "object",
    "medium", "material", "context", "description", "bibliography", "image",
    "imageurl", "imagerightsurl", "url", "date", "period", "museum", "notes",
    "translation", "translatedwords", "comment", "comments",
}

SUBSCRIPT_TRANS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
WORD_RE = re.compile(
    r"(?<![A-Za-z0-9*])"
    r"(?:\*\d+[A-Z]?|[A-Z]+[0-9]?)"
    r"(?:-(?:\*\d+[A-Z]?|[A-Z]+[0-9]?)){1,}"
    r"(?![A-Za-z0-9])"
)
CONTENT_RE = re.compile(
    r"(?:\*\d+[A-Z]?|[A-Z]+[0-9]?)"
    r"(?:[+-](?:\*\d+[A-Z]?|[A-Z]+[0-9]?))*"
    r"|\d+(?:[.,]\d+)?(?:[½¼¾⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞])?"
)
NUMERAL_RE = re.compile(r"^\d+(?:[.,]\d+)?(?:[½¼¾⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞])?$|^[½¼¾⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞]$")


@dataclass(frozen=True)
class Document:
    doc_id: str
    raw_id: str
    site: str
    support: str
    text: str
    source: str


@dataclass(frozen=True)
class Occurrence:
    doc_id: str
    raw_id: str
    site: str
    support: str
    token: str
    word_index: int
    word_count: int
    content_index: int
    content_count: int
    followed_by_numeral: bool
    document_final_content: bool


def normalise_id(value: Any) -> str:
    return re.sub(r"[^A-Z0-9*]", "", str(value).upper().translate(SUBSCRIPT_TRANS))


def normalise_token(value: str) -> str:
    value = value.upper().translate(SUBSCRIPT_TRANS)
    value = value.replace("—", "-").replace("–", "-").replace("−", "-")
    value = re.sub(r"\s+", "", value)
    return value.strip(".,;:|/\\[](){}<>?")


def _first_text(mapping: Mapping[str, Any], keys: Sequence[str]) -> str:
    lower = {str(k).lower(): k for k in mapping}
    for candidate in keys:
        key = lower.get(candidate.lower())
        if key is not None:
            value = mapping[key]
            if value not in (None, "", [], {}):
                return _flatten_text(value)
    return ""


def _first_scalar(mapping: Mapping[str, Any], keys: Sequence[str]) -> str:
    lower = {str(k).lower(): k for k in mapping}
    for candidate in keys:
        key = lower.get(candidate.lower())
        if key is not None:
            value = mapping[key]
            if isinstance(value, (str, int, float)) and str(value).strip():
                return str(value).strip()
    return ""


def _flatten_text(value: Any, *, key_hint: str = "") -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, (int, float, bool)):
        return str(value)
    if isinstance(value, (list, tuple)):
        return "\n".join(part for item in value if (part := _flatten_text(item, key_hint=key_hint)))
    if isinstance(value, Mapping):
        # Prefer explicit text-bearing children before a broad recursive fall-back.
        preferred = _first_text(value, TEXT_KEYS)
        if preferred:
            return preferred
        parts: list[str] = []
        for key, item in value.items():
            if str(key).lower() in META_EXCLUDE:
                continue
            part = _flatten_text(item, key_hint=str(key))
            if part:
                parts.append(part)
        return "\n".join(parts)
    return ""


def _records_from_json(path: Path) -> list[Document]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, Mapping):
        for key in ("inscriptions", "records", "documents", "data", "items"):
            if key in payload and isinstance(payload[key], (Mapping, list)):
                payload = payload[key]
                break

    rows: list[tuple[str, Any]] = []
    if isinstance(payload, Mapping):
        rows = [(str(key), value) for key, value in payload.items()]
    elif isinstance(payload, list):
        rows = [(str(index), value) for index, value in enumerate(payload)]
    else:
        return []

    documents: list[Document] = []
    for fallback, value in rows:
        if isinstance(value, Mapping):
            raw_id = _first_scalar(value, ID_KEYS) or fallback
            site = _first_scalar(value, SITE_KEYS)
            support = _first_scalar(value, SUPPORT_KEYS)
            text = _first_text(value, TEXT_KEYS)
            if not text:
                text = _flatten_text(value)
        else:
            raw_id = fallback
            site = ""
            support = ""
            text = _flatten_text(value)
        doc_id = normalise_id(raw_id)
        if doc_id and text:
            documents.append(Document(doc_id, raw_id, site, support, text, str(path.relative_to(ROOT))))
    return _deduplicate_documents(documents)


def _infer_csv_columns(rows: list[dict[str, str]]) -> tuple[str, str, str | None, str | None]:
    if not rows:
        raise ValueError("empty CSV")
    columns = list(rows[0])

    def id_score(column: str) -> float:
        values = [str(row.get(column, "")) for row in rows[:5000]]
        nonempty = [v for v in values if v.strip()]
        if not nonempty:
            return -1.0
        pattern = sum(bool(re.search(r"[A-Za-z]{1,8}\s*(?:W|Z|T)?\s*\d+", v)) for v in nonempty)
        unique = len(set(nonempty)) / len(nonempty)
        name_bonus = 2.0 if column.lower() in {k.lower() for k in ID_KEYS} else 0.0
        return pattern / len(nonempty) + unique + name_bonus

    def text_score(column: str) -> float:
        values = [str(row.get(column, "")) for row in rows[:5000]]
        joined = "\n".join(values)
        matches = len(WORD_RE.findall(joined.translate(SUBSCRIPT_TRANS).upper()))
        name_bonus = 50 if column.lower() in {k.lower() for k in TEXT_KEYS} else 0
        return matches + name_bonus

    id_column = max(columns, key=id_score)
    text_column = max((c for c in columns if c != id_column), key=text_score)
    lower = {c.lower(): c for c in columns}
    site_column = next((lower[k.lower()] for k in SITE_KEYS if k.lower() in lower), None)
    support_column = next((lower[k.lower()] for k in SUPPORT_KEYS if k.lower() in lower), None)
    return id_column, text_column, site_column, support_column


def _records_from_csv(path: Path) -> list[Document]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        return []
    id_col, text_col, site_col, support_col = _infer_csv_columns(rows)
    grouped: dict[str, dict[str, Any]] = {}
    for row in rows:
        raw_id = str(row.get(id_col, "")).strip()
        doc_id = normalise_id(raw_id)
        if not doc_id:
            continue
        item = grouped.setdefault(doc_id, {
            "raw_id": raw_id,
            "site": "",
            "support": "",
            "parts": [],
        })
        part = str(row.get(text_col, "")).strip()
        if part:
            item["parts"].append(part)
        if site_col and not item["site"]:
            item["site"] = str(row.get(site_col, "")).strip()
        if support_col and not item["support"]:
            item["support"] = str(row.get(support_col, "")).strip()
    documents = [
        Document(doc_id, item["raw_id"], item["site"], item["support"], "\n".join(item["parts"]), str(path.relative_to(ROOT)))
        for doc_id, item in grouped.items() if item["parts"]
    ]
    return _deduplicate_documents(documents)


def _deduplicate_documents(documents: Iterable[Document]) -> list[Document]:
    best: dict[str, Document] = {}
    for document in documents:
        prior = best.get(document.doc_id)
        if prior is None or len(document.text) > len(prior.text):
            best[document.doc_id] = document
    return [best[key] for key in sorted(best)]


def _candidate_sources() -> Iterator[Path]:
    preferred = [
        ROOT / "data" / "corpus.json",
        ROOT / "corpus.json",
        ROOT / "data" / "lineara.xyz" / "inscriptions.json",
        ROOT / "data" / "lineara2-inscriptions" / "inscriptions.json",
        ROOT / "transliterations.csv",
        ROOT / "data" / "transliterations.csv",
    ]
    yielded: set[Path] = set()
    for path in preferred:
        if path.exists():
            yielded.add(path.resolve())
            yield path
    for pattern in ("**/*inscription*.json", "**/*corpus*.json", "**/*transliteration*.csv"):
        for path in sorted(ROOT.glob(pattern)):
            resolved = path.resolve()
            if resolved in yielded or ".git" in path.parts or "reports" in path.parts:
                continue
            if path.stat().st_size > 80_000_000:
                continue
            yielded.add(resolved)
            yield path


def extract_words(text: str) -> list[str]:
    normalised = text.upper().translate(SUBSCRIPT_TRANS)
    normalised = normalised.replace("—", "-").replace("–", "-").replace("−", "-")
    return [normalise_token(match.group(0)) for match in WORD_RE.finditer(normalised)]


def extract_content(text: str) -> list[str]:
    normalised = text.upper().translate(SUBSCRIPT_TRANS)
    normalised = normalised.replace("—", "-").replace("–", "-").replace("−", "-")
    return [normalise_token(match.group(0)) for match in CONTENT_RE.finditer(normalised)]


def _source_score(documents: Sequence[Document]) -> tuple[int, int, int, int]:
    by_id = {doc.doc_id: doc for doc in documents}
    anchors = 0
    for doc_id, token in EXPECTED_JE.items():
        document = by_id.get(doc_id)
        if document and token in extract_words(document.text):
            anchors += 1
    total_words = sum(len(extract_words(doc.text)) for doc in documents)
    near_baseline = -abs(len(documents) - 1721)
    # Tuple ordering makes frozen token anchors dominate all other heuristics.
    return anchors, near_baseline, min(total_words, 100_000), -len(str(documents[0].source) if documents else "")


def load_documents(*, require_calibration: bool = True) -> tuple[list[Document], dict[str, Any]]:
    attempts: list[dict[str, Any]] = []
    candidates: list[tuple[tuple[int, int, int, int], list[Document], Path]] = []
    for path in _candidate_sources():
        try:
            documents = _records_from_csv(path) if path.suffix.lower() == ".csv" else _records_from_json(path)
            score = _source_score(documents)
            attempts.append({
                "path": str(path.relative_to(ROOT)),
                "documents": len(documents),
                "anchor_matches": score[0],
                "total_words": sum(len(extract_words(doc.text)) for doc in documents),
                "score": score,
            })
            if documents:
                candidates.append((score, documents, path))
        except Exception as exc:
            attempts.append({"path": str(path.relative_to(ROOT)), "error": repr(exc)})
    if not candidates:
        raise RuntimeError("no usable corpus surface found")
    score, documents, path = max(candidates, key=lambda item: item[0])
    diagnostics = {
        "selected": str(path.relative_to(ROOT)),
        "documents": len(documents),
        "anchor_matches": score[0],
        "attempts": attempts,
    }
    if require_calibration and score[0] < 7:
        raise RuntimeError(
            "corpus parser failed frozen r623/r624 calibration: "
            f"only {score[0]}/8 -JE document/token anchors reproduced; diagnostics={diagnostics}"
        )
    return documents, diagnostics


def _metadata_fallback() -> dict[str, tuple[str, str]]:
    """Collect the best site/support metadata from every parseable JSON surface."""
    metadata: dict[str, tuple[str, str]] = {}
    for path in _candidate_sources():
        if path.suffix.lower() != ".json":
            continue
        try:
            for doc in _records_from_json(path):
                old_site, old_support = metadata.get(doc.doc_id, ("", ""))
                metadata[doc.doc_id] = (old_site or doc.site, old_support or doc.support)
        except Exception:
            continue
    return metadata


def build_occurrences(documents: Sequence[Document]) -> list[Occurrence]:
    fallback = _metadata_fallback()
    occurrences: list[Occurrence] = []
    for document in documents:
        site, support = document.site, document.support
        fallback_site, fallback_support = fallback.get(document.doc_id, ("", ""))
        site = site or fallback_site
        support = support or fallback_support
        words = extract_words(document.text)
        content = extract_content(document.text)
        if not words:
            continue

        # Match word instances to the next equal content token.  This preserves
        # the relative location of logograms and numerals without assuming a
        # particular JSON schema.
        search_from = 0
        content_positions: list[int] = []
        for word in words:
            position = next((i for i in range(search_from, len(content)) if content[i] == word), -1)
            if position < 0:
                position = next((i for i, item in enumerate(content) if item == word), -1)
            content_positions.append(position)
            if position >= 0:
                search_from = position + 1

        for index, (word, position) in enumerate(zip(words, content_positions)):
            next_item = content[position + 1] if 0 <= position + 1 < len(content) else ""
            later_content = content[position + 1:] if position >= 0 else []
            occurrences.append(Occurrence(
                doc_id=document.doc_id,
                raw_id=document.raw_id,
                site=site,
                support=support,
                token=word,
                word_index=index,
                word_count=len(words),
                content_index=position,
                content_count=len(content),
                followed_by_numeral=is_numeral(next_item),
                document_final_content=not any(not is_numeral(item) for item in later_content),
            ))
    return occurrences


def is_numeral(token: str) -> bool:
    return bool(NUMERAL_RE.fullmatch(token.strip()))


def is_administrative_support(support: str) -> bool:
    value = support.lower()
    return any(term in value for term in (
        "tablet", "roundel", "nodule", "seal impression", "clay document",
        "administrative", "label", "inventory",
    ))


def ending(token: str) -> str:
    return token.rsplit("-", 1)[-1] if "-" in token else ""


def stem(token: str) -> str:
    return token.rsplit("-", 1)[0] if "-" in token else ""


def component_length(token: str) -> int:
    return token.count("-") + 1


def frequency_bin(value: int) -> str:
    if value <= 1:
        return "1"
    if value == 2:
        return "2"
    if value <= 4:
        return "3-4"
    if value <= 9:
        return "5-9"
    return "10+"


def site_from_id(doc_id: str) -> str:
    match = re.match(r"([A-Z]+?)(?:W[ABCEDGY]|Z[ABCEFG]|T)?\d", doc_id)
    return match.group(1) if match else re.match(r"[A-Z]+", doc_id).group(0) if re.match(r"[A-Z]+", doc_id) else ""


def effective_site(occurrence: Occurrence) -> str:
    return occurrence.site.strip().upper() or site_from_id(occurrence.doc_id)


def load_external_doc_flags() -> dict[str, set[str]]:
    """Return conservative document-level uncertainty/source-divergence flags."""
    flags: dict[str, set[str]] = defaultdict(set)
    external = ROOT / "data" / "external" / "zolden"
    for filename, label in (("underdots.tsv", "underdot"), ("divergences.tsv", "source_divergence"), ("errata_lineara_v1.tsv", "candidate_erratum")):
        path = external / filename
        if not path.exists():
            continue
        try:
            with path.open(encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.DictReader(handle, delimiter="\t"))
            for row in rows:
                for value in row.values():
                    doc_id = normalise_id(value)
                    if re.search(r"[A-Z].*\d", doc_id):
                        flags[doc_id].add(label)
                        break
        except Exception:
            continue
    return flags


def beta_interval(successes: int, trials: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson interval; named neutrally to avoid a SciPy dependency."""
    if trials <= 0:
        return 0.0, 1.0
    p = successes / trials
    denominator = 1 + z * z / trials
    centre = (p + z * z / (2 * trials)) / denominator
    margin = z * math.sqrt((p * (1 - p) + z * z / (4 * trials)) / trials) / denominator
    return max(0.0, centre - margin), min(1.0, centre + margin)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
