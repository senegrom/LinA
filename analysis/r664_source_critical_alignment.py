"""R664 -- DETERMINISTIC MULTI-SOURCE CRITICAL ALIGNMENT.

PREREGISTRATION (frozen in this file before inspecting the generated result)
-----------------------------------------------------------------------------
Exact question
    Where do the frozen lineara.xyz baseline, the current local SigLA
    ``database.js`` witness, and the older Zolden-derived SigLA tables agree
    or disagree at document, word-boundary, sign-family, and lineation level?
    This is source criticism only.  It cannot promote a reading, gloss,
    grammatical role, or language affiliation.
Target population / corpus snapshot / source / identifier crosswalk
    All 1,721 baseline records in ``data/lineara.xyz/LinearAInscriptions.json``;
    every document reachable from the OCaml-map root in the locally pinned
    ``data/sigla/database.js`` (local file hash emitted at run time); all rows
    in ``sigla_docs.tsv`` and ``sigla_signs.tsv``; the frozen
    ``data/provenance/corpus_sources.tsv`` claim for that source; and every
    committed r636/r647 source overlay.  The current and Zolden witnesses are
    compared both to the baseline and directly to each other.  IDs
    are joined through exact IDs, baseline aliases, face aliases, joined-
    fragment aliases, and an explicit a/b <-> r/v rule.  Unmatched witnesses
    remain explicit.  RILA-S1 has no committed rows and is represented as a
    missing witness, never silently imputed.
Independence unit
    Physical artefact after collapsing faces and joined fragments.  Counts of
    source records and faces are reported separately and are never treated as
    independent inscriptions.
Primary statistic / directional prediction
    Primary statistic: for each ordered source pair, number and fraction of
    comparable word events whose effective sign sequence is exact or differs
    only by an exact split/join after applying only the already-frozen r636
    AB21/AB22 overlay to the baseline.  Prediction: exact-or-boundary-only
    events exceed true sign-substitution events in each baseline comparison.
    This is descriptive source audit, not a hypothesis test.
Null / simulations
    Not applicable: zero simulations.  A permutation null would destroy the
    ordered-source relationship that is being audited.
Multiple testing / look-elsewhere correction
    Not applicable to the descriptive inventory.  Every event is emitted;
    no item is selected by a p-value or hidden after inspection.
Held-out partition
    No inferential holdout is claimed.  Two frozen mechanical controls are
    nevertheless reserved from score tuning: HT9a must be represented as a
    word-boundary join rather than a sign conflict, and all 18 r636 overlay
    rows must remain traceable.  They validate implementation only.
Damage / uncertain signs / ligatures / numerals / word dividers
    Baseline doubt/damage comes from lineara2 tabulation grades plus damage
    sigla.  SigLA unidentified AB000 signs and occurrence flags are retained.
    Ligatures/composites remain atomic when no unambiguous sign-family
    decomposition exists.  Numerals and fractions remain in the diplomatic
    source inventory but are excluded from lexical word alignment because the
    older Zolden word extraction deliberately omits them.
Register / support gates
    Register labels are retained as source metadata but not used to pool or
    promote readings.  The Zakros support/ID gate is not invoked because no
    lexical or affiliation claim is tested.
    An event is ``EXACT`` only for identical ordered sign-family sequences;
    ``OVERLAY_RESOLVED`` requires a named r636 row; split/join requires exact
    concatenated sign sequences; surface-only equality is labelled separately.
    Unmapped or damaged signs cannot create an exact event.
Seed / software version
    No randomness; seed = none.  Schema version 1.1; Python 3.12; stdlib only.
Claim-promotion rule
    None.  No baseline or translation file is changed.  Results are a critical
    apparatus.  Any future corpus promotion still requires independent
    epigraphic adjudication under the repository's existing protocol.

Outputs
-------
``reports/r664/source_critical_alignment.json``
    Full machine-readable apparatus.
``reports/r664/alignment_events.tsv``
    One compact row per alignment event.
``reports/r664/document_crosswalk.tsv``
    Physical-artefact/source crosswalk.
``reports/r664/source_inventory.tsv``
    Hashes, populations, and witness status.
``analysis/r664_source_critical_alignment_results.txt``
    Concise human-readable result.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
BASELINE = REPO / "data/lineara.xyz/LinearAInscriptions.json"
SUPPLEMENT = REPO / "data/lineara2-inscriptions/supplement.json"
SIGLA_DB = REPO / "data/sigla/database.js"
ZOLDEN_DOCS = REPO / "data/external/zolden/sigla_docs.tsv"
ZOLDEN_SIGNS = REPO / "data/external/zolden/sigla_signs.tsv"
ZOLDEN_DIVERGENCES = REPO / "data/external/zolden/divergences.tsv"
AB_OVERLAY = REPO / "reports/r636/ab21_ab22_correction_overlay.tsv"
GAP_OVERLAY = REPO / "data/provenance/r647_sigla_gap_overlay.tsv"
RILA_CROSSWALK = REPO / "data/provenance/rila_s1_crosswalk.tsv"
CORPUS_SOURCES = REPO / "data/provenance/corpus_sources.tsv"

OUT_DIR = REPO / "reports/r664"
OUT_JSON = OUT_DIR / "source_critical_alignment.json"
OUT_EVENTS = OUT_DIR / "alignment_events.tsv"
OUT_DOCS = OUT_DIR / "document_crosswalk.tsv"
OUT_INVENTORY = OUT_DIR / "source_inventory.tsv"
OUT_TEXT = REPO / "analysis/r664_source_critical_alignment_results.txt"

SCHEMA_VERSION = "1.1"
SUBSCRIPT_ASCII = str.maketrans({"₀": "0", "₁": "1", "₂": "2",
                                 "₃": "3", "₄": "4", "₅": "5",
                                 "₆": "6", "₇": "7", "₈": "8",
                                 "₉": "9"})
SEPARATORS = {"", "\n", "𐄁", "𐄀", "𐄂", "—", "–", "|", ":", "·",
              "?", "\U0001076b"}
FRACTION_RE = re.compile(r"^[¹²³⁵⅓⅕⅙⅛⅝¼½¾⁄₀-₉0-9/.≈ ]+$")
CODE_RE = re.compile(r"^(AB|A|B|N)0*(\d{1,3})([A-Z]*)$")
STAR_RE = re.compile(r"^\*(\d{1,3})([A-Z]*)$")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def sigla_provenance_claim(rows: list[dict[str, str]]) -> dict[str, Any]:
    row = next((item for item in rows
                if item.get("source_id") == "sigla_current_20260809"), None)
    if row is None:
        raise ValueError("sigla_current_20260809 provenance row absent")
    coverage_numbers = [int(value.replace(",", "")) for value in
                        re.findall(r"\d[\d,]*", row.get("coverage", ""))]
    if len(coverage_numbers) < 2:
        raise ValueError("SigLA provenance coverage lacks document/sign counts")
    pinned = row.get("pinned_revision", "")
    digest = re.search(r"[0-9a-fA-F]{64}", pinned)
    return {
        "source_id": row["source_id"],
        "claimed_documents": coverage_numbers[0],
        "claimed_sign_attestations": coverage_numbers[1],
        "claimed_database_sha256": digest.group(0).lower() if digest else None,
        "coverage_text": row.get("coverage", ""),
        "pinned_revision": pinned,
    }


def norm_id(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def strip_face(value: str) -> str:
    """Normalized physical-object key; lower-case a/b/c and r/v are faces."""
    value = re.sub(r"\s+", "", value.strip().lstrip("`"))
    value = re.sub(r"(?<=\d)[abcrv]$", "", value)
    return norm_id(value)


def canonical_code(value: str) -> str:
    value = value.upper().replace("/", "").replace("_", "")
    m = CODE_RE.fullmatch(value)
    if not m:
        return value
    return f"{m.group(1)}{int(m.group(2)):03d}"


def is_word_token(token: Any) -> bool:
    if not isinstance(token, str):
        return False
    token = token.strip()
    if not token or token in SEPARATORS or token.isdigit():
        return False
    if FRACTION_RE.fullmatch(token):
        return False
    return True


@dataclass(slots=True)
class Block:
    tag: int
    fields: list[Any]


class OcamlMarshalReader:
    """Small-format OCaml Marshal reader for the two SigLA blobs.

    Zero-field blocks are immediate values and therefore do *not* enter the
    shared-object table.  This detail is essential: treating them as heap
    objects silently corrupts all later shared references while still reaching
    EOF.
    """

    def __init__(self, data: bytes):
        self.data = data
        self.pos = 20
        self.objects: list[Any] = []
        magic, dlen, nobj, self.size32, self.size64 = struct.unpack_from(
            ">IIIII", data, 0)
        if magic != 0x8495A6BE:
            raise ValueError(f"not an OCaml Marshal small header: {magic:#x}")
        if len(data) != 20 + dlen:
            raise ValueError("Marshal payload length disagrees with header")
        self.data_length = dlen
        self.declared_objects = nobj

    def _read(self, n: int) -> bytes:
        result = self.data[self.pos:self.pos + n]
        if len(result) != n:
            raise ValueError("unexpected EOF in OCaml Marshal payload")
        self.pos += n
        return result

    def _uint(self, n: int) -> int:
        return int.from_bytes(self._read(n), "big")

    def _int(self, n: int) -> int:
        return int.from_bytes(self._read(n), "big", signed=True)

    def value(self) -> Any:
        code = self._uint(1)
        if code >= 0x80:
            block = Block(code & 0x0F, [])
            size = (code >> 4) & 0x07
            if size:
                self.objects.append(block)
            block.fields.extend(self.value() for _ in range(size))
            return block
        if code >= 0x40:
            return code & 0x3F
        if code >= 0x20:
            value = self._read(code & 0x1F)
            self.objects.append(value)
            return value
        if code in (0x00, 0x01, 0x02, 0x03):
            return self._int({0x00: 1, 0x01: 2, 0x02: 4, 0x03: 8}[code])
        if code in (0x04, 0x05, 0x06):
            offset = self._uint({0x04: 1, 0x05: 2, 0x06: 4}[code])
            if offset <= 0 or offset > len(self.objects):
                raise ValueError("invalid OCaml shared-object offset")
            return self.objects[-offset]
        if code == 0x08:
            header = self._uint(4)
            block = Block(header & 0xFF, [])
            size = header >> 10
            if size:
                self.objects.append(block)
            block.fields.extend(self.value() for _ in range(size))
            return block
        if code in (0x09, 0x0A):
            value = self._read(self._uint(1 if code == 0x09 else 4))
            self.objects.append(value)
            return value
        if code in (0x0B, 0x0C):
            value = struct.unpack(">d" if code == 0x0B else "<d",
                                  self._read(8))[0]
            self.objects.append(value)
            return value
        if code in (0x0D, 0x0E, 0x0F, 0x07):
            count = self._uint(1 if code in (0x0D, 0x0E) else 4)
            endian = ">" if code in (0x0D, 0x0F) else "<"
            value = list(struct.unpack(endian + "d" * count,
                                       self._read(8 * count)))
            self.objects.append(value)
            return value
        if code in (0x12, 0x18, 0x19):
            ident = bytearray()
            while True:
                char = self._uint(1)
                if not char:
                    break
                ident.append(char)
            if code == 0x18:
                self._read(12)
            widths = {b"_i": 4, b"_j": 8, b"_n": 8}
            if bytes(ident) not in widths:
                raise ValueError(f"unsupported OCaml custom value {ident!r}")
            value = self._int(widths[bytes(ident)])
            self.objects.append(value)
            return value
        raise ValueError(f"unsupported OCaml Marshal code {code:#04x}")

    def decode(self) -> Any:
        result = self.value()
        if self.pos != len(self.data):
            raise ValueError("trailing bytes in OCaml Marshal payload")
        if len(self.objects) != self.declared_objects:
            raise ValueError("decoded object count disagrees with header")
        return result


def js_marshaled_bytes(text: str, name: str) -> bytes:
    match = re.search(r"var\s+%s\s*=\s*'(.*?)';" % re.escape(name),
                      text, re.S)
    if not match:
        raise ValueError(f"SigLA JS variable {name!r} absent")
    literal = match.group(1)
    if len(literal) < 2 or literal[0] != '"' or literal[-1] != '"':
        raise ValueError(f"SigLA JS variable {name!r} has unknown wrapper")
    inner = literal[1:-1]
    if not re.fullmatch(r"(?:\\\\\d{3})+", inner):
        raise ValueError(f"SigLA JS variable {name!r} has unknown escapes")
    return bytes(int(inner[i + 2:i + 5]) for i in range(0, len(inner), 5))


def walk_map(tree: Any) -> Iterable[tuple[Any, Any]]:
    if tree == 0:
        return
    if not isinstance(tree, Block) or len(tree.fields) != 5:
        raise ValueError("unexpected OCaml map node")
    left, key, value, right, _height = tree.fields
    yield from walk_map(left)
    yield key, value
    yield from walk_map(right)


def iter_blocks(root: Any) -> Iterable[Block]:
    seen: set[int] = set()
    stack = [root]
    while stack:
        item = stack.pop()
        if not isinstance(item, Block) or id(item) in seen:
            continue
        seen.add(id(item))
        yield item
        stack.extend(x for x in item.fields if isinstance(x, Block))


def strings_below(root: Any, max_depth: int = 5) -> list[str]:
    found: list[str] = []
    seen: set[int] = set()

    def visit(item: Any, depth: int) -> None:
        if isinstance(item, bytes):
            found.append(item.decode("utf-8", "replace"))
            return
        if not isinstance(item, Block) or depth > max_depth or id(item) in seen:
            return
        seen.add(id(item))
        for child in item.fields:
            visit(child, depth + 1)

    visit(root, 0)
    return found


def sign_definition_code(block: Block) -> str | None:
    fields = block.fields
    if (len(fields) == 9 and isinstance(fields[0], bytes)
            and fields[0] in (b"AB", b"A", b"B", b"N")
            and isinstance(fields[1], int)):
        return canonical_code(fields[0].decode() + str(fields[1]))
    return None


def find_sign_definition(root: Any) -> Block | None:
    seen: set[int] = set()
    stack = [root]
    while stack:
        item = stack.pop()
        if not isinstance(item, Block) or id(item) in seen:
            continue
        seen.add(id(item))
        if sign_definition_code(item):
            return item
        # Occurrence descriptors contain only a shallow sign-definition graph.
        if len(seen) > 32:
            break
        stack.extend(reversed(item.fields))
    return None


def sigla_sign_catalogue(signs_root: Block) -> tuple[dict[str, str],
                                                     dict[str, str]]:
    definitions: dict[str, Block] = {}
    for block in iter_blocks(signs_root):
        code = sign_definition_code(block)
        if code:
            definitions[code] = block

    readings: dict[str, str] = {}
    logograms: dict[str, str] = {}
    for code, block in definitions.items():
        # Field 2 is the reading/allograph option; field 4 is the conventional
        # logogram label in the current SigLA schema.
        rstrings = strings_below(block.fields[2], 4)
        letters = next((x for x in rstrings
                        if re.fullmatch(r"[a-z]{1,4}", x)), "")
        suffix = next((x for x in rstrings if re.fullmatch(r"[2-9]", x)), "")
        if letters:
            readings[code] = (letters + suffix).upper()
        lstrings = strings_below(block.fields[4], 3)
        label = next((x for x in lstrings
                      if re.fullmatch(r"[A-Z][A-Z0-9_-]{1,12}", x)), "")
        if label:
            logograms[code] = label.upper()
    return readings, logograms


def decode_sigla() -> dict[str, Any]:
    text = SIGLA_DB.read_text(encoding="utf-8")
    sign_bytes = js_marshaled_bytes(text, "signs")
    data_bytes = js_marshaled_bytes(text, "data")
    sign_reader = OcamlMarshalReader(sign_bytes)
    signs_root = sign_reader.decode()
    data_reader = OcamlMarshalReader(data_bytes)
    data_root = data_reader.decode()
    if not isinstance(signs_root, Block) or not isinstance(data_root, Block):
        raise ValueError("unexpected SigLA roots")
    readings, logograms = sigla_sign_catalogue(signs_root)

    docs: dict[str, Block] = {}
    for key, option in walk_map(data_root.fields[0]):
        if not isinstance(key, bytes) or not isinstance(option, Block):
            raise ValueError("unexpected SigLA document map entry")
        docs[key.decode("utf-8", "replace")] = option.fields[0]

    # Count document-like strings only as a diagnostic.  This heuristic is not
    # a document parser and neither proves nor explains the older 802-document
    # provenance claim; the claimed/observed discrepancy remains unresolved.
    embedded_ids: set[str] = set()
    for block in iter_blocks(data_root):
        direct = [x.decode("utf-8", "replace") for x in block.fields
                  if isinstance(x, bytes)]
        if len(block.fields) >= 3 and direct:
            for value in direct:
                if re.fullmatch(r"[A-Z`][A-Za-z0-9 ()?+α-ω.-]{1,30}", value):
                    if any(ch.isdigit() for ch in value):
                        embedded_ids.add(value)

    current: dict[str, dict[str, Any]] = {}
    all_occurrences = 0
    word_occurrences = 0
    for doc_id, doc in docs.items():
        if len(doc.fields) != 5:
            continue
        metadata = doc.fields[0]
        meta_strings = [x.decode("utf-8", "replace")
                        for x in metadata.fields if isinstance(x, bytes)] \
            if isinstance(metadata, Block) else []
        flat = doc.fields[4].fields if isinstance(doc.fields[4], Block) else []
        groups = doc.fields[2].fields if isinstance(doc.fields[2], Block) else []
        occurrence_by_word: dict[int, list[tuple[int, dict[str, Any]]]] = defaultdict(list)
        all_signs: list[dict[str, Any]] = []
        for occurrence in flat:
            if not isinstance(occurrence, Block) or len(occurrence.fields) != 8:
                continue
            definition = find_sign_definition(occurrence.fields[1])
            code = sign_definition_code(definition) if definition else "AB000"
            index = occurrence.fields[2] if isinstance(occurrence.fields[2], int) else -1
            flags = [x for x in occurrence.fields[4:7] if x not in (0, None)]
            item = {"occurrence_index": index, "code": code,
                    "reading": readings.get(code, ""),
                    "logogram": logograms.get(code, ""),
                    "flags_present": bool(flags)}
            all_signs.append(item)
            position = occurrence.fields[3]
            if (isinstance(position, Block) and len(position.fields) == 2
                    and isinstance(position.fields[0], Block)
                    and len(position.fields[0].fields) == 2):
                # occurrence position = (Some-like word position, layer);
                # in the current blob the word position itself is the direct
                # pair (position-within-word, word-index).  Integer variants
                # in the same slot denote numerals, dividers, and ungrouped
                # marks and must not be invented as lexical words.
                pos, word_index = position.fields[0].fields
                if isinstance(pos, int) and isinstance(word_index, int):
                    occurrence_by_word[word_index].append((pos, item))

        words = []
        for group in groups:
            if not isinstance(group, Block) or len(group.fields) != 4:
                continue
            word_index = group.fields[3]
            coords = group.fields[2]
            if (not isinstance(word_index, int) or not isinstance(coords, Block)
                    or len(coords.fields) != 2):
                continue
            line, wpos = coords.fields
            rows = sorted(occurrence_by_word.get(word_index, []),
                          key=lambda item: (item[0], item[1]["occurrence_index"]))
            signs = [item for _, item in rows]
            if not signs:
                continue
            surface = "-".join(item["reading"] or item["logogram"]
                               or ("*" + str(int(item["code"][1:])))
                               if item["code"].startswith("A")
                               and not item["code"].startswith("AB")
                               else item["reading"] or item["logogram"]
                               or item["code"] for item in signs)
            words.append({"source_doc": doc_id, "word_index": word_index,
                          "line": line, "wpos": wpos, "surface": surface,
                          "signs": [item["code"] for item in signs],
                          "damage": any(item["code"] == "AB000"
                                        or item["flags_present"] for item in signs)})
            word_occurrences += len(signs)
        all_occurrences += len(all_signs)
        current[doc_id] = {
            "kind": meta_strings[0] if meta_strings else "",
            "site": meta_strings[2] if len(meta_strings) > 2 else "",
            "words": sorted(words, key=lambda w: w["word_index"]),
            "all_signs": sorted(all_signs,
                                key=lambda s: s["occurrence_index"]),
        }
    return {
        "documents": current, "readings": readings, "logograms": logograms,
        "sign_objects": sign_reader.declared_objects,
        "data_objects": data_reader.declared_objects,
        "map_documents": len(docs), "embedded_document_ids": len(embedded_ids),
        "all_occurrences": all_occurrences,
        "word_occurrences": word_occurrences,
    }


def reverse_catalogue(readings: dict[str, str],
                      logograms: dict[str, str]) -> tuple[dict[str, str],
                                                         dict[str, str]]:
    by_reading: dict[str, list[str]] = defaultdict(list)
    by_logogram: dict[str, list[str]] = defaultdict(list)
    for code, value in readings.items():
        by_reading[value.translate(SUBSCRIPT_ASCII).upper()].append(code)
    for code, value in logograms.items():
        by_logogram[value.upper()].append(code)
    # Only unique mappings may create sign-family equality.
    return ({k: sorted(v)[0] for k, v in by_reading.items() if len(v) == 1},
            {k: sorted(v)[0] for k, v in by_logogram.items() if len(v) == 1})


def segment_code(segment: str, by_reading: dict[str, str],
                 by_logogram: dict[str, str]) -> str:
    clean = segment.translate(SUBSCRIPT_ASCII).upper().strip("[]? ")
    star = STAR_RE.fullmatch(clean)
    if star:
        number = int(star.group(1))
        # 001-191 are AB-family catalogue numbers; 300+ are A-only.
        return canonical_code(("AB" if number < 300 else "A") + str(number))
    if clean in by_reading:
        return by_reading[clean]
    if clean in by_logogram:
        return by_logogram[clean]
    return "TXT:" + clean


def token_signs(token: str, by_reading: dict[str, str],
                by_logogram: dict[str, str]) -> list[str]:
    # Plus-linked composites remain atomic unless SigLA itself gives an exact
    # catalogue label; decomposing them would manufacture sign boundaries.
    return [segment_code(part, by_reading, by_logogram)
            for part in token.split("-") if part]


def supplement_index() -> dict[str, dict[str, Any]]:
    return {row["name"]: row for row in json.loads(
        SUPPLEMENT.read_text(encoding="utf-8"))}


def baseline_words(base: dict[str, Any], supplements: dict[str, dict[str, Any]],
                   by_reading: dict[str, str], by_logogram: dict[str, str],
                   overlays: list[dict[str, str]]) -> dict[str, list[dict[str, Any]]]:
    overlay_by_word: dict[tuple[str, int], list[dict[str, str]]] = defaultdict(list)
    for row in overlays:
        overlay_by_word[(row["baseline_doc"],
                         int(row["baseline_word_index"]))].append(row)
    output: dict[str, list[dict[str, Any]]] = {}
    for doc_id, record in base.items():
        supplement = supplements.get(doc_id, {})
        phys_by_word: dict[int, list[tuple[int, str, str]]] = defaultdict(list)
        for line_no, line in enumerate(supplement.get("tabulation") or []):
            for glyph, grade, word_index in line:
                phys_by_word[int(word_index)].append((line_no, grade, glyph))

        logical_line = 0
        nonnewline_index = -1
        words = []
        raw_words = record.get("words") or []
        for raw_index, token in enumerate(record.get("transliteratedWords") or []):
            if token == "\n":
                logical_line += 1
                continue
            nonnewline_index += 1
            if not is_word_token(token):
                continue
            raw_signs = token_signs(token, by_reading, by_logogram)
            effective = list(raw_signs)
            overlay_ids: list[str] = []
            for overlay in overlay_by_word.get((doc_id, raw_index), []):
                old = canonical_code(re.sub(r"[A-Z]$", "",
                                            overlay["baseline_sign_id"]))
                new = canonical_code(re.sub(r"[A-Z]$", "",
                                            overlay["corrected_sign_id"]))
                positions = [i for i, code in enumerate(effective) if code == old]
                if positions:
                    effective[positions[0]] = new
                    overlay_ids.append(overlay["correction_id"])
                elif len(effective) == 1:
                    # Damage before the sign makes baseline_char_index differ
                    # from the transliterated segment index (HT136a).
                    effective[0] = new
                    overlay_ids.append(overlay["correction_id"])
            physical = phys_by_word.get(nonnewline_index, [])
            damage = any(grade.lower() not in ("", "certain")
                         or "\U0001076b" in glyph for _, grade, glyph in physical)
            if raw_index < len(raw_words):
                damage = damage or "\U0001076b" in raw_words[raw_index]
            words.append({
                "source_doc": doc_id, "word_index": raw_index,
                "logical_line": logical_line,
                "physical_lines": sorted({line for line, _, _ in physical}),
                "surface": token, "signs_raw": raw_signs,
                "signs": effective, "damage": damage,
                "overlay_ids": overlay_ids,
            })
        output[doc_id] = words
    return output


def zolden_words(rows: list[dict[str, str]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[tuple[str, int], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[(row["doc"], int(row["word_idx"]))].append(row)
    output: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for (doc, word_index), members in sorted(grouped.items()):
        members.sort(key=lambda row: int(row["pos"]))
        surface = "-".join((row["reading"].upper() if row["reading"]
                            else row["code"]) for row in members)
        output[doc].append({
            "source_doc": doc, "word_index": word_index,
            "line": int(members[0]["line"]),
            "wpos": int(members[0]["wpos"]), "surface": surface,
            "signs": [canonical_code(row["code"]) for row in members],
            "damage": any(canonical_code(row["code"]) == "AB000"
                          for row in members),
        })
    return dict(output)


def baseline_aliases(base: dict[str, Any]) -> dict[str, set[str]]:
    aliases: dict[str, set[str]] = defaultdict(set)
    for doc_id, record in base.items():
        for value in [doc_id] + list(record.get("names") or []):
            aliases[norm_id(value)].add(doc_id)
    return aliases


def match_baseline(source_id: str, base: dict[str, Any],
                   aliases: dict[str, set[str]]) -> list[str]:
    source_norm = norm_id(source_id.lstrip("`"))
    if source_norm in aliases:
        return sorted(aliases[source_norm])
    candidates: set[str] = set()
    source_phys = strip_face(source_id)
    for alias, ids in aliases.items():
        if strip_face(alias) == source_phys:
            candidates.update(ids)
    if candidates:
        return sorted(candidates)
    # SigLA a/b versus baseline recto/verso.
    if source_id.rstrip().endswith("a"):
        candidates.update(aliases.get(source_norm[:-1] + "R", set()))
    if source_id.rstrip().endswith("b"):
        candidates.update(aliases.get(source_norm[:-1] + "V", set()))
    if candidates:
        return sorted(candidates)
    # Joined legacy sigla: HT123a -> HT123+124a, KH68 -> KH68+71.
    for doc_id, record in base.items():
        for value in [doc_id] + list(record.get("names") or []):
            if "+" not in value:
                continue
            first = value.split("+", 1)[0]
            side = value[-1] if value[-1:] in "abcrv" else ""
            expanded = norm_id(first + side)
            if source_norm == expanded or source_phys == strip_face(first):
                candidates.add(doc_id)
    return sorted(candidates)


def artifact_key(doc_ids: list[str], fallback: str) -> str:
    if doc_ids:
        keys = sorted({strip_face(value) for value in doc_ids})
        return keys[0] if len(keys) == 1 else "+".join(keys)
    return strip_face(fallback)


def relaxed_family(signs: list[str]) -> list[str]:
    return ["AB021/022" if value in ("AB021", "AB022") else value
            for value in signs]


def surface_key(surface: str) -> str:
    return re.sub(r"[^A-Z0-9*+]", "", surface.translate(
        SUBSCRIPT_ASCII).upper())


def edit_distance(a: list[str], b: list[str]) -> int:
    row = list(range(len(b) + 1))
    for i, left in enumerate(a, 1):
        nxt = [i]
        for j, right in enumerate(b, 1):
            nxt.append(min(nxt[-1] + 1, row[j] + 1,
                           row[j - 1] + (left != right)))
        row = nxt
    return row[-1]


def event_kind(left: list[dict[str, Any]], right: list[dict[str, Any]]) -> str:
    ls = sum((item["signs"] for item in left), [])
    rs = sum((item["signs"] for item in right), [])
    raw = sum((item.get("signs_raw", item["signs"]) for item in left), [])
    if not left:
        return "SOURCE_ONLY"
    if not right:
        return "BASELINE_ONLY"
    if len(left) == 2 and len(right) == 1 and ls == rs:
        return "JOIN_IN_SOURCE"
    if len(left) == 1 and len(right) == 2 and ls == rs:
        return "SPLIT_IN_SOURCE"
    if ls == rs:
        return "OVERLAY_RESOLVED" if raw != ls else "EXACT"
    if relaxed_family(ls) == relaxed_family(rs):
        return "AB21_AB22_FAMILY_DIFFERENCE"
    if surface_key("".join(x["surface"] for x in left)) == surface_key(
            "".join(x["surface"] for x in right)):
        return "SURFACE_EQUIVALENT"
    return "SIGN_SUBSTITUTION"


def alignment_cost(left: list[dict[str, Any]],
                   right: list[dict[str, Any]]) -> tuple[float, int]:
    kind = event_kind(left, right)
    rank = {"EXACT": 0, "OVERLAY_RESOLVED": 1,
            "JOIN_IN_SOURCE": 2, "SPLIT_IN_SOURCE": 2,
            "AB21_AB22_FAMILY_DIFFERENCE": 3,
            "SURFACE_EQUIVALENT": 4,
            "SIGN_SUBSTITUTION": 5,
            "BASELINE_ONLY": 6, "SOURCE_ONLY": 6}[kind]
    if kind in ("EXACT", "OVERLAY_RESOLVED"):
        return 0.0, rank
    if kind in ("JOIN_IN_SOURCE", "SPLIT_IN_SOURCE"):
        return 0.05, rank
    if kind == "AB21_AB22_FAMILY_DIFFERENCE":
        return 0.2, rank
    if kind == "SURFACE_EQUIVALENT":
        return 0.3, rank
    if not left or not right:
        return 1.0, rank
    ls = sum((item["signs"] for item in left), [])
    rs = sum((item["signs"] for item in right), [])
    return 0.8 + edit_distance(ls, rs) / max(1, len(ls), len(rs)), rank


def align_words(left: list[dict[str, Any]], right: list[dict[str, Any]]) \
        -> list[tuple[list[dict[str, Any]], list[dict[str, Any]]]]:
    n, m = len(left), len(right)
    dp: list[list[tuple[float, tuple[int, int, int] | None]]] = [
        [(float("inf"), None) for _ in range(m + 1)] for _ in range(n + 1)]
    dp[0][0] = (0.0, None)
    moves = [(1, 1), (2, 1), (1, 2), (1, 0), (0, 1)]
    for i in range(n + 1):
        for j in range(m + 1):
            base_cost = dp[i][j][0]
            if base_cost == float("inf"):
                continue
            for take_l, take_r in moves:
                if i + take_l > n or j + take_r > m:
                    continue
                lpart = left[i:i + take_l]
                rpart = right[j:j + take_r]
                # Split/join is only allowed for exact concatenation.
                kind = event_kind(lpart, rpart)
                if (take_l, take_r) in ((2, 1), (1, 2)) and kind not in (
                        "JOIN_IN_SOURCE", "SPLIT_IN_SOURCE"):
                    continue
                cost, rank = alignment_cost(lpart, rpart)
                candidate = base_cost + cost
                incumbent = dp[i + take_l][j + take_r]
                back = (i, j, rank)
                if candidate < incumbent[0] - 1e-12 or (
                        abs(candidate - incumbent[0]) <= 1e-12
                        and (incumbent[1] is None or back < incumbent[1])):
                    dp[i + take_l][j + take_r] = (candidate, back)
    aligned = []
    i, j = n, m
    while i or j:
        back = dp[i][j][1]
        if back is None:
            raise ValueError("alignment backtrace failed")
        pi, pj, _rank = back
        aligned.append((left[pi:i], right[pj:j]))
        i, j = pi, pj
    aligned.reverse()
    return aligned


def line_indices(items: list[dict[str, Any]], layer: str) -> list[int]:
    """Return comparable, explicitly zero-based physical line indexes."""
    if layer == "lineara_baseline":
        # The supplement is the only committed source of physical baseline
        # lineation.  Do not silently substitute the logical token line when a
        # supplement row is unavailable.
        return sorted({line for item in items
                       for line in item.get("physical_lines", [])
                       if isinstance(line, int)})
    return sorted({item["line"] for item in items
                   if isinstance(item.get("line"), int)})


def line_relation(left: list[dict[str, Any]], right: list[dict[str, Any]],
                  kind: str, left_layer: str,
                  right_layer: str) -> str:
    if not left or not right:
        return "UNAVAILABLE"
    if kind in ("JOIN_IN_SOURCE", "SPLIT_IN_SOURCE"):
        return "WORD_BOUNDARY_DIFFERENCE"
    llines = line_indices(left, left_layer)
    rlines = line_indices(right, right_layer)
    if not llines or not rlines:
        return "UNAVAILABLE"
    return "SAME_INDEX" if llines == rlines else "LINEATION_DIFFERENCE"


def refs(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    for item in items:
        line_index = item.get("line", item.get("logical_line"))
        physical_indexes = [value for value in item.get("physical_lines", [])
                            if isinstance(value, int)]
        output.append({
            "doc": item["source_doc"],
            "word_index": item["word_index"],
            "word_position": item.get("wpos"),
            "line_index": line_index if isinstance(line_index, int) else None,
            "line_no": line_index + 1 if isinstance(line_index, int) else None,
            "physical_line_indexes": physical_indexes,
            "physical_line_nos": [value + 1 for value in physical_indexes],
        })
    return output


def make_event(event_id: str, artifact: str, left_layer: str,
               right_layer: str, left: list[dict[str, Any]],
               right: list[dict[str, Any]]) \
        -> dict[str, Any]:
    internal_kind = event_kind(left, right)
    kind = internal_kind
    if left_layer != "lineara_baseline":
        if internal_kind == "BASELINE_ONLY":
            kind = "LEFT_ONLY"
        elif internal_kind == "SOURCE_ONLY":
            kind = "RIGHT_ONLY"
    raw = sum((item.get("signs_raw", item["signs"]) for item in left), [])
    effective = sum((item["signs"] for item in left), [])
    right_signs = sum((item["signs"] for item in right), [])
    overlay_ids = sorted({value for item in left
                          for value in item.get("overlay_ids", [])})
    damaged = any(item.get("damage") for item in left + right)
    grade = ("EXACT_SIGN_SEQUENCE" if kind in ("EXACT", "OVERLAY_RESOLVED")
             else "EXACT_SIGNS_BOUNDARY_ONLY" if kind in (
                 "JOIN_IN_SOURCE", "SPLIT_IN_SOURCE")
             else "FAMILY_LEVEL_ONLY" if kind == "AB21_AB22_FAMILY_DIFFERENCE"
             else "SURFACE_ONLY" if kind == "SURFACE_EQUIVALENT"
             else "NONCOMPARABLE" if kind in (
                 "BASELINE_ONLY", "SOURCE_ONLY", "LEFT_ONLY", "RIGHT_ONLY")
             else "SIGN_CONFLICT")
    result = {
        "event_id": event_id, "artifact_id": artifact,
        "source_pair": f"{left_layer}__{right_layer}",
        "left_layer": left_layer, "right_layer": right_layer,
        "operation": kind,
        "left_refs": refs(left), "right_refs": refs(right),
        "left_surface": " + ".join(x["surface"] for x in left),
        "right_surface": " + ".join(x["surface"] for x in right),
        "left_signs_raw": raw, "left_signs_effective": effective,
        "right_signs": right_signs,
        "evidence_grade": grade,
        "line_relation": line_relation(
            left, right, internal_kind, left_layer, right_layer),
        "damage": damaged, "overlay_ids": overlay_ids,
        "variant_sensitive": kind != "EXACT" or damaged or bool(overlay_ids),
    }
    # Backward-compatible aliases occur only when the left layer really is
    # the baseline.  Direct current-vs-Zolden events must never mislabel the
    # current witness as a baseline.
    if left_layer == "lineara_baseline":
        result.update({
            "baseline_refs": result["left_refs"],
            "source_refs": result["right_refs"],
            "baseline_surface": result["left_surface"],
            "source_surface": result["right_surface"],
            "baseline_signs_raw": raw,
            "baseline_signs_effective": effective,
            "source_signs": right_signs,
        })
    return result


COMPARABLE_OPERATIONS = (
    "EXACT", "OVERLAY_RESOLVED", "JOIN_IN_SOURCE", "SPLIT_IN_SOURCE",
    "AB21_AB22_FAMILY_DIFFERENCE", "SURFACE_EQUIVALENT",
    "SIGN_SUBSTITUTION",
)
EXACT_OR_BOUNDARY_OPERATIONS = (
    "EXACT", "OVERLAY_RESOLVED", "JOIN_IN_SOURCE", "SPLIT_IN_SOURCE",
)


def summarize_events(events: list[dict[str, Any]]) -> dict[str, Any]:
    counts = Counter(event["operation"] for event in events)
    comparable = sum(counts[value] for value in COMPARABLE_OPERATIONS)
    exactish = sum(counts[value] for value in EXACT_OR_BOUNDARY_OPERATIONS)
    return {
        "alignment_events": len(events),
        "event_counts": dict(sorted(counts.items())),
        "comparable_events": comparable,
        "exact_or_boundary_events": exactish,
        "exact_or_boundary_fraction": round(exactish / comparable, 6)
            if comparable else None,
    }


def main() -> None:
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    sigla = decode_sigla()
    readings, logograms = sigla["readings"], sigla["logograms"]
    by_reading, by_logogram = reverse_catalogue(readings, logograms)
    overlays = load_tsv(AB_OVERLAY)
    gaps = load_tsv(GAP_OVERLAY)
    rila_rows = load_tsv(RILA_CROSSWALK)
    zdocs = load_tsv(ZOLDEN_DOCS)
    zsign_rows = load_tsv(ZOLDEN_SIGNS)
    divergences = load_tsv(ZOLDEN_DIVERGENCES)
    corpus_sources = load_tsv(CORPUS_SOURCES)
    provenance_claim = sigla_provenance_claim(corpus_sources)
    supplements = supplement_index()
    bwords = baseline_words(base, supplements, by_reading, by_logogram,
                            overlays)
    zwords = zolden_words(zsign_rows)
    zolden_documents = {row["id"]: row for row in zdocs}
    aliases = baseline_aliases(base)

    # Physical artefact containers begin with all baseline records.
    artefacts: dict[str, dict[str, Any]] = {}
    for baseline_id in base:
        key = artifact_key([baseline_id], baseline_id)
        artefacts.setdefault(key, {"baseline_ids": [], "sigla_current_ids": [],
                                   "zolden_ids": []})["baseline_ids"].append(
                                       baseline_id)

    source_to_key: dict[tuple[str, str], str] = {}
    for layer, documents in (("sigla_current", sigla["documents"]),
                             ("zolden", zolden_documents)):
        for source_id in documents:
            matched = match_baseline(source_id, base, aliases)
            key = artifact_key(matched, source_id)
            if key not in artefacts:
                artefacts[key] = {"baseline_ids": [], "sigla_current_ids": [],
                                  "zolden_ids": []}
            field = "sigla_current_ids" if layer == "sigla_current" else "zolden_ids"
            artefacts[key][field].append(source_id)
            for baseline_id in matched:
                if baseline_id not in artefacts[key]["baseline_ids"]:
                    artefacts[key]["baseline_ids"].append(baseline_id)
            source_to_key[(layer, source_id)] = key

    # Move baseline records into a matched joined-artefact container when a
    # source witness linked several face records to one physical object.
    owner: dict[str, str] = {}
    for key, item in sorted(artefacts.items()):
        if item["sigla_current_ids"] or item["zolden_ids"]:
            for baseline_id in item["baseline_ids"]:
                owner[baseline_id] = key
    for key in list(artefacts):
        kept = [b for b in artefacts[key]["baseline_ids"]
                if owner.get(b, key) == key]
        artefacts[key]["baseline_ids"] = kept
        if not kept and not artefacts[key]["sigla_current_ids"] \
                and not artefacts[key]["zolden_ids"]:
            del artefacts[key]

    all_events: list[dict[str, Any]] = []
    baseline_events: list[dict[str, Any]] = []
    source_change_events: list[dict[str, Any]] = []
    documents = []
    event_number = 0
    overlay_by_doc: dict[str, list[str]] = defaultdict(list)
    for row in overlays:
        overlay_by_doc[row["baseline_doc"]].append(row["correction_id"])
    gap_by_doc: dict[str, list[str]] = defaultdict(list)
    for row in gaps:
        gap_by_doc[row["baseline_id"]].append(row["sigla_id"])

    for key, item in sorted(artefacts.items()):
        for field in item:
            item[field] = sorted(set(item[field]))
        left = sum((bwords.get(doc, []) for doc in item["baseline_ids"]), [])
        document_events = []
        for layer, field, lookup in (
                ("sigla_current", "sigla_current_ids", sigla["documents"]),
                ("zolden_derived", "zolden_ids", zwords)):
            if layer == "sigla_current":
                right = sum((lookup[doc]["words"] for doc in item[field]), [])
            else:
                right = sum((lookup.get(doc, []) for doc in item[field]), [])
            if not right and not item[field]:
                continue
            for lpart, rpart in align_words(left, right):
                event_number += 1
                event = make_event(f"R664-E{event_number:06d}", key,
                                   "lineara_baseline", layer, lpart, rpart)
                document_events.append(event)
                all_events.append(event)
                baseline_events.append(event)

        document_source_change_events = []
        if item["sigla_current_ids"] and item["zolden_ids"]:
            current_words = sum((sigla["documents"][doc]["words"]
                                 for doc in item["sigla_current_ids"]), [])
            older_words = sum((zwords.get(doc, [])
                               for doc in item["zolden_ids"]), [])
            for lpart, rpart in align_words(current_words, older_words):
                event_number += 1
                event = make_event(
                    f"R664-E{event_number:06d}", key,
                    "sigla_current", "zolden_derived", lpart, rpart)
                document_source_change_events.append(event)
                source_change_events.append(event)
                all_events.append(event)

        relation = ("SOURCE_ONLY" if not item["baseline_ids"]
                    else "BASELINE_ONLY" if not item["sigla_current_ids"]
                    and not item["zolden_ids"]
                    else "JOIN_OR_SPLIT" if len(item["baseline_ids"]) > 1
                    or len(item["sigla_current_ids"]) > 1
                    else "MATCHED")
        overlay_ids = sorted({value for doc in item["baseline_ids"]
                              for value in overlay_by_doc.get(doc, [])})
        gap_ids = sorted({value for doc in item["baseline_ids"]
                          for value in gap_by_doc.get(doc, [])})
        documents.append({
            "artifact_id": key, **item, "crosswalk_relation": relation,
            "rila_s1": {"status": "MISSING_WITNESS",
                        "witness": None,
                        "reason": "committed crosswalk has zero data rows"},
            "overlays": {"ab21_ab22": overlay_ids,
                         "r647_gap_faces": gap_ids},
            "status": "ALIGNED" if document_events else "NO_COMPARABLE_WORDS",
            "counts": {"baseline_words": len(left),
                       "alignment_events": len(document_events),
                       "source_change_alignment_events":
                           len(document_source_change_events)},
            "alignments": document_events,
            # Kept outside ``alignments`` so baseline-translation consumers do
            # not mistake a source-snapshot comparison for a baseline choice.
            "source_change_alignments": document_source_change_events,
        })

    counts = Counter(event["operation"] for event in all_events)
    baseline_summary = summarize_events(baseline_events)
    comparable = baseline_summary["comparable_events"]
    exactish = baseline_summary["exact_or_boundary_events"]
    lineation = Counter(event["line_relation"] for event in all_events)
    pairwise: dict[str, dict[str, Any]] = {}
    for source_pair in sorted({event["source_pair"] for event in all_events}):
        pairwise[source_pair] = summarize_events(
            [event for event in all_events
             if event["source_pair"] == source_pair])
    source_only_current = sum(1 for doc in documents
                              if doc["sigla_current_ids"]
                              and not doc["baseline_ids"])
    summary = {
        "physical_artifacts": len(documents),
        "baseline_records": len(base),
        "sigla_current_map_documents": sigla["map_documents"],
        "sigla_current_all_sign_occurrences": sigla["all_occurrences"],
        "sigla_current_word_assigned_occurrences": sigla["word_occurrences"],
        "sigla_document_like_string_diagnostic":
            sigla["embedded_document_ids"],
        "sigla_provenance_claim_documents":
            provenance_claim["claimed_documents"],
        "sigla_provenance_claim_sign_attestations":
            provenance_claim["claimed_sign_attestations"],
        "sigla_provenance_claim_sha256":
            provenance_claim["claimed_database_sha256"],
        "sigla_observed_database_sha256": sha256(SIGLA_DB),
        "sigla_claim_observation_status": "UNRESOLVED_SNAPSHOT_MISMATCH",
        "zolden_document_rows": len(zdocs),
        "zolden_sign_rows": len(zsign_rows),
        "zolden_divergence_rows": len(divergences),
        "r636_overlay_rows": len(overlays),
        "r647_gap_overlay_rows": len(gaps),
        "rila_s1_crosswalk_rows": len(rila_rows),
        "source_only_current_artifacts": source_only_current,
        "event_counts": dict(sorted(counts.items())),
        "pairwise": pairwise,
        "baseline_comparisons_pooled_descriptive": baseline_summary,
        "source_change_comparison": summarize_events(source_change_events),
        "line_relation_counts": dict(sorted(lineation.items())),
        "comparable_events": comparable,
        "exact_or_boundary_events": exactish,
        "exact_or_boundary_fraction": round(exactish / comparable, 6)
            if comparable else None,
    }

    apparatus = {
        "schema_version": SCHEMA_VERSION, "round": "r664",
        "preregistration": {
            "question": "Where do the declared witnesses agree or disagree at document, word-boundary, ordered sign-family, and lineation level?",
            "target_population": "all 1721 baseline records, every current SigLA map document, all Zolden document/sign rows, all r636/r647 overlays, and explicit absent RILA-S1",
            "snapshot_and_sources": [
                "data/lineara.xyz/LinearAInscriptions.json",
                "data/sigla/database.js",
                "data/external/zolden/sigla_docs.tsv",
                "data/external/zolden/sigla_signs.tsv",
                "data/provenance/corpus_sources.tsv",
            ],
            "identifier_crosswalk": "exact IDs, baseline aliases, face aliases, joined-fragment aliases, and a/b to r/v",
            "independence_unit": "physical artefact",
            "primary_statistic": "pairwise exact-or-exact-boundary event fraction",
            "directional_prediction": "exact-or-boundary events exceed sign substitutions in each baseline comparison",
            "null_construction": "not applicable because permutation destroys ordered source relationships",
            "simulation_count": 0,
            "multiplicity": "complete inventory; no p-value selection or look-elsewhere search",
            "holdout_partition": "no inferential holdout",
            "mechanical_controls": ["HT9a boundary join", "18 named r636 overlays"],
            "damage_ligature_numeral_divider_treatment": "damage and AB000 retained; undecomposable ligatures atomic; numerals/fractions/dividers inventoried but excluded from lexical alignment",
            "register_treatment": "metadata retained; no register pooling or promotion",
            "support_gates": "exact requires ordered identity; overlay-resolved requires named r636 row; split/join requires exact concatenation; surface equality is separate",
            "seed": None,
            "software_version": "Python 3.12; stdlib only; schema 1.1",
            "promotion_rule": "none; critical apparatus only",
        },
        "sources": {
            "lineara_baseline": {"path": str(BASELINE.relative_to(REPO)),
                                  "sha256": sha256(BASELINE),
                                  "records": len(base)},
            "sigla_current": {"path": str(SIGLA_DB.relative_to(REPO)),
                              "sha256": sha256(SIGLA_DB),
                              "marshal_objects": {
                                  "signs": sigla["sign_objects"],
                                  "data": sigla["data_objects"]},
                              "map_documents": sigla["map_documents"],
                              "document_like_string_diagnostic_nonparser":
                                  sigla["embedded_document_ids"],
                              "provenance_claim": {
                                  **provenance_claim,
                                  "observed_map_documents":
                                      sigla["map_documents"],
                                  "observed_sign_occurrences":
                                      sigla["all_occurrences"],
                                  "observed_database_sha256": sha256(SIGLA_DB),
                                  "status":
                                      "UNRESOLVED_SNAPSHOT_MISMATCH",
                              },
                              "license": "CC BY-NC-SA 4.0"},
            "zolden_derived": {"docs_sha256": sha256(ZOLDEN_DOCS),
                               "signs_sha256": sha256(ZOLDEN_SIGNS),
                               "document_rows": len(zdocs),
                               "sign_rows": len(zsign_rows)},
            "rila_s1": {"path": str(RILA_CROSSWALK.relative_to(REPO)),
                        "sha256": sha256(RILA_CROSSWALK), "rows": len(rila_rows),
                        "status": "MISSING_WITNESS_PENDING_ACQUISITION"},
        },
        "id_policy": {
            "normalization": "case-fold; remove punctuation/space",
            "physical_collapse": "a/b/c/r/v faces collapsed",
            "special_relations": ["a/b <-> r/v", "joined-fragment first siglum",
                                  "baseline names aliases"],
            "coordinate_convention": {
                "line_index": "zero-based source line index",
                "line_no": "one-based source line number",
                "physical_line_indexes": "zero-based baseline supplement physical indexes",
                "physical_line_nos": "one-based baseline supplement physical numbers",
            },
        },
        "summary": summary, "documents": documents,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(apparatus, ensure_ascii=False, indent=1) + "\n",
                        encoding="utf-8")

    event_fields = ["event_id", "artifact_id", "source_pair", "left_layer",
                    "right_layer", "operation", "left_refs", "right_refs",
                    "left_surface", "right_surface", "left_signs_raw",
                    "left_signs_effective", "right_signs",
                    "baseline_refs", "source_refs", "baseline_surface",
                    "source_surface", "baseline_signs_raw",
                    "baseline_signs_effective", "source_signs",
                    "evidence_grade", "line_relation", "damage",
                    "overlay_ids", "variant_sensitive"]
    with OUT_EVENTS.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=event_fields)
        writer.writeheader()
        for event in all_events:
            writer.writerow({key: (json.dumps(event.get(key), ensure_ascii=False,
                                                   separators=(",", ":"))
                                   if isinstance(event.get(key), (list, dict))
                                   else str(event.get(key)).lower()
                                   if isinstance(event.get(key), bool)
                                   else event.get(key, ""))
                             for key in event_fields})

    doc_fields = ["artifact_id", "baseline_ids", "sigla_current_ids",
                  "zolden_ids", "crosswalk_relation", "rila_s1_status",
                  "ab21_ab22_overlay_ids", "r647_gap_faces", "status",
                  "alignment_events", "source_change_alignment_events"]
    with OUT_DOCS.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=doc_fields)
        writer.writeheader()
        for doc in documents:
            writer.writerow({
                "artifact_id": doc["artifact_id"],
                "baseline_ids": ";".join(doc["baseline_ids"]),
                "sigla_current_ids": ";".join(doc["sigla_current_ids"]),
                "zolden_ids": ";".join(doc["zolden_ids"]),
                "crosswalk_relation": doc["crosswalk_relation"],
                "rila_s1_status": doc["rila_s1"]["status"],
                "ab21_ab22_overlay_ids": ";".join(
                    doc["overlays"]["ab21_ab22"]),
                "r647_gap_faces": ";".join(doc["overlays"]["r647_gap_faces"]),
                "status": doc["status"],
                "alignment_events": doc["counts"]["alignment_events"],
                "source_change_alignment_events":
                    doc["counts"]["source_change_alignment_events"],
            })

    inventory = [
        {"source": "lineara_baseline", "path": str(BASELINE.relative_to(REPO)),
         "sha256": sha256(BASELINE), "documents": len(base), "signs": "",
         "claimed_documents": "", "claimed_signs": "",
         "status": "FROZEN_BASELINE"},
        {"source": "sigla_current", "path": str(SIGLA_DB.relative_to(REPO)),
         "sha256": sha256(SIGLA_DB), "documents": sigla["map_documents"],
         "signs": sigla["all_occurrences"],
         "claimed_documents": provenance_claim["claimed_documents"],
         "claimed_signs": provenance_claim["claimed_sign_attestations"],
         "status": "DIRECT_MARSHAL_WITNESS;UNRESOLVED_SNAPSHOT_MISMATCH"},
        {"source": "zolden_derived", "path": "data/external/zolden/*.tsv",
         "sha256": sha256(ZOLDEN_SIGNS), "documents": len(zdocs),
         "signs": len(zsign_rows), "claimed_documents": "",
         "claimed_signs": "", "status": "OLDER_DERIVED_WITNESS"},
        {"source": "rila_s1", "path": str(RILA_CROSSWALK.relative_to(REPO)),
         "sha256": sha256(RILA_CROSSWALK), "documents": 0, "signs": 0,
         "claimed_documents": "", "claimed_signs": "",
         "status": "MISSING_WITNESS_PENDING_ACQUISITION"},
        {"source": "source_provenance_registry",
         "path": str(CORPUS_SOURCES.relative_to(REPO)),
         "sha256": sha256(CORPUS_SOURCES), "documents": "", "signs": "",
         "claimed_documents": provenance_claim["claimed_documents"],
         "claimed_signs": provenance_claim["claimed_sign_attestations"],
         "status": "DECLARED_INPUT"},
    ]
    with OUT_INVENTORY.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=list(inventory[0]))
        writer.writeheader()
        writer.writerows(inventory)

    ht9a = [e for e in all_events if e["artifact_id"] == "HT9"
            and e["source_pair"].endswith("sigla_current")
            and e["operation"] == "JOIN_IN_SOURCE"]
    text = "\n".join([
        "=" * 78,
        "R664 -- DETERMINISTIC MULTI-SOURCE CRITICAL ALIGNMENT",
        "=" * 78, "",
        f"Baseline: {len(base)} records; SigLA map: {sigla['map_documents']} documents, "
        f"{sigla['all_occurrences']} sign occurrences.",
        f"SigLA provenance claim: {provenance_claim['claimed_documents']} documents, "
        f"{provenance_claim['claimed_sign_attestations']} sign attestations; "
        "claimed-vs-observed status UNRESOLVED_SNAPSHOT_MISMATCH.",
        f"Document-like string diagnostic (non-parser): "
        f"{sigla['embedded_document_ids']} (does not resolve the discrepancy).",
        f"Older Zolden layer: {len(zdocs)} document rows, {len(zsign_rows)} sign rows.",
        f"RILA-S1 committed witness rows: {len(rila_rows)} (explicitly MISSING).", "",
        f"Physical-artifact containers: {len(documents)}",
        f"Pooled baseline-comparison word events (descriptive): {comparable}",
        f"Pooled baseline exact or boundary-only: {exactish}/{comparable} "
        f"({100 * exactish / comparable:.2f}%)" if comparable else
        "Pooled baseline exact or boundary-only: n/a",
        "Pairwise summaries:",
        *[
            "  " + pair + ": "
            + f"{values['exact_or_boundary_events']}/"
              f"{values['comparable_events']} exact-or-boundary"
            + (f" ({100 * values['exact_or_boundary_fraction']:.2f}%)"
               if values["exact_or_boundary_fraction"] is not None else "")
            + "; " + ", ".join(
                f"{name}={count}" for name, count
                in values["event_counts"].items())
            for pair, values in pairwise.items()
        ],
        "Event inventory: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())),
        "Lineation inventory: " + ", ".join(f"{k}={v}" for k, v in sorted(lineation.items())),
        "",
        f"Holdout HT9a boundary join events: {len(ht9a)}",
        f"Named AB21/AB22 overlays traceable: "
        f"{len({x for e in all_events for x in e['overlay_ids']})}/{len(overlays)}",
        "",
        "Interpretation: word-boundary and lineation differences are retained as",
        "critical-apparatus facts instead of being misreported as sign conflicts.",
        "No transcription, READ grade, gloss, grammar, or affiliation was promoted.",
        "=" * 78,
    ]) + "\n"
    OUT_TEXT.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    for path in (OUT_JSON, OUT_EVENTS, OUT_DOCS, OUT_INVENTORY, OUT_TEXT):
        print("wrote:", path)


if __name__ == "__main__":
    main()
