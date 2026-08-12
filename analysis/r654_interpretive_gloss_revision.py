#!/usr/bin/env python3
"""R654 revision 1 -- neutralize legacy semantic glosses in the interpretive source.

The master merge review (reports/r654/MASTER_MERGE_REVIEW.md) flagged an
out-of-policy speculative gloss on IO Za 2: rendering the libation-formula
word SI-RU-TE as "perhaps 'sacred/divine closing'".  A full sweep of the
(now plain-JSON) frozen interpretive source shows the flagged case was one
instance of a systematic family: value-semantic glosses of libation-formula
words carried over from legacy translations, self-tagged
"(legacy formula translation)" plus one mixed-tag relational gloss
("I-DA-A / at/from Ida").  These are exactly the semantic readings the
canonical programme tested and refused to promote (theonym/semantic
readings fail their nulls, r518) -- repeating a tested-and-failed value
claim, even labeled, is different from labeled untested speculation.

This revision removes that family and nothing else:

- REMOVED: every speculative-items entry tagged "(legacy formula
  translation)" and the one "(toponym anchor plus legacy relational
  proposal)" entry, at record level and line level, plus each entry's
  paired "-- perhaps '...'" clause in the line translations.
- KEPT: canonical r462 slot vocabulary ("S3 deity-vocative", "S6 closing"
  and its paraphrases) -- structural document-grammar language used by the
  canonical flagship itself; role-class hedged glosses on administrative
  header words ("entry heading; perhaps 'summary account?'" etc.), which
  are FUNCTION-layer speculation, not sound/meaning value claims; and the
  carried-heading inferences reviewed as acceptable labeled speculation.

The file is a pinned frozen input, so this is a deliberate, documented
revision: the script records old/new SHA-256, writes a removal ledger to
its sibling results file, stamps a top-level "revision" key, and the
generator's INTERPRETIVE_SOURCE_SHA256 pin moves in the same commit.
Idempotent: a second run finds nothing removable and leaves the file
untouched.
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
SOURCE = REPO / "data/interpretive/r653_interpretive_records.json"
RESULTS = REPO / "analysis/r654_interpretive_gloss_revision_results.txt"

LEGACY_TAG = "(legacy formula translation)"
IDA_ENTRY = "I-DA-A≈at/from Ida (toponym anchor plus legacy relational proposal)"
ORIGINAL_SHA256 = "0e0420f0cc96de9823dcf4dbbd581d0831a5124bc906c0ae19d2ce29ec0b170a"
REVISION_NOTE = (
    "1 — legacy formula ≈-glosses neutralized on master (2026-08-12); "
    "see reports/r654/MASTER_MERGE_REVIEW.md"
)


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def removable(entry: str) -> bool:
    return LEGACY_TAG in entry or entry == IDA_ENTRY


def entry_word_value(entry: str) -> tuple[str, str]:
    head = entry.rsplit(" (", 1)[0]
    word, value = head.split("≈", 1)
    return word, value


def strip_clause(translation: str, word: str, value: str) -> str | None:
    """Remove the paired "word — perhaps 'value'" clause; None if not found."""
    candidates = [f"{word} — perhaps ‘{value}’"]
    if value.startswith("perhaps "):
        candidates.append(f"{word} — perhaps ‘{value[len('perhaps '):]}’")
    for pattern in candidates:
        if pattern in translation:
            return translation.replace(pattern, word, 1)
    return None


def main() -> int:
    raw = SOURCE.read_bytes()
    obj = json.loads(raw.decode("utf-8"))

    reserialized = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if reserialized != raw:
        print("ABORT: source does not round-trip byte-identically; refusing to edit")
        return 1

    already = obj.get("revision") is not None
    removed = Counter()
    affected_records: list[str] = []
    unmatched: list[tuple[str, object, str]] = []
    kept_inventory = Counter()

    for rec in obj["records"]:
        rid = rec["inscription_id"]
        touched = False
        rec_spec = rec.get("speculative_items", [])
        drop = [e for e in rec_spec if removable(e)]
        if drop:
            rec["speculative_items"] = [e for e in rec_spec if not removable(e)]
            for e in drop:
                removed[e] += 1
            touched = True
        for line in rec.get("lines", []):
            spec = line.get("speculative_items", [])
            drop = [e for e in spec if removable(e)]
            if not drop:
                continue
            line["speculative_items"] = [e for e in spec if not removable(e)]
            for e in drop:
                removed[e] += 1
                word, value = entry_word_value(e)
                new_translation = strip_clause(line["translation"], word, value)
                if new_translation is None:
                    unmatched.append((rid, line.get("line_no"), e))
                else:
                    line["translation"] = new_translation
            touched = True
        if touched:
            affected_records.append(rid)
        for e in rec.get("speculative_items", []):
            kept_inventory[e.rsplit(" (", 1)[-1]] += 1

    if not removed:
        state = "already revised" if already else "nothing removable found"
        print(f"No change: {state}. sha256 {sha256_bytes(raw)}")
        return 0

    if unmatched:
        print("ABORT: line entries without a matching translation clause:")
        for item in unmatched:
            print("  ", item)
        return 1

    if not already:
        stamped = {}
        for k, v in obj.items():
            stamped[k] = v
            if k == "round":
                stamped["revision"] = REVISION_NOTE
        obj = stamped

    out = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    text = out.decode("utf-8")
    assert LEGACY_TAG not in text, "legacy tag survived the edit"
    assert IDA_ENTRY not in text, "Ida entry survived the edit"
    for value in sorted({entry_word_value(e)[1] for e in removed}):
        bare = value[len("perhaps "):] if value.startswith("perhaps ") else value
        assert f"perhaps ‘{bare}’" not in text, f"clause survived: {value!r}"
    SOURCE.write_bytes(out)

    lines = [
        "R654 interpretive-source revision 1 — legacy semantic glosses neutralized",
        "",
        f"source: {SOURCE.relative_to(REPO)}",
        f"sha256 before: {sha256_bytes(raw)}",
        f"sha256 after : {sha256_bytes(out)}",
        f"original as-delivered payload sha256: {ORIGINAL_SHA256}",
        "",
        f"entries removed (record-level + line-level): {sum(removed.values())}",
        f"distinct glosses: {len(removed)}",
        f"records affected: {len(affected_records)}",
        "",
        "removal ledger:",
    ]
    for entry, n in sorted(removed.items(), key=lambda kv: (-kv[1], kv[0])):
        lines.append(f"  {n:3d} × {entry}")
    lines += ["", "affected records:", "  " + " ".join(affected_records), "",
              "speculative-item tags remaining after revision:"]
    for tag, n in sorted(kept_inventory.items(), key=lambda kv: (-kv[1], kv[0])):
        lines.append(f"  {n:3d} × ({tag}")
    lines += ["", "kept by design: canonical r462 slot vocabulary; role-class hedged",
              "glosses on administrative header words; carried-heading inferences.",
              ""]
    RESULTS.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:12]))
    print(f"ledger written to {RESULTS.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
