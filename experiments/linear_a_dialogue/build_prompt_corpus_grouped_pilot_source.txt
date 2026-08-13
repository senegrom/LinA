#!/usr/bin/env python3
"""Build the Linear A-only prompt corpus for the headless-dialogue experiment.

This is EXPERIMENT TOOLING, not a scientific round: it produces no finding and
nothing it generates may enter the evidence chain (see README.md).

Two surfaces are written:

  PROMPT_CORPUS.md      what the model sees -- Unicode Linear A glyph streams
                        only.  No record sigla, no site, no period, no
                        transliteration, no glosses.
  KEY_DO_NOT_SHOW.md    the grading key -- index -> siglum, metadata, and the
                        index-aligned transliteration.

Withholding the sigla is deliberate.  A siglum such as "HT 13" is a direct
retrieval handle into the published literature the model has memorised; the
glyph stream alone is the closest thing to an uncontaminated stimulus this
corpus can offer.  It is not clean -- see the README's contamination section.

Selection: the longest ledger texts (the corpus's richest structure) plus the
longest cult/libation texts (its only genuinely connected-text register, the
r462 pericope).  Length is counted in Linear A sign glyphs, excluding numerals,
fraction signs and dividers, so that quantity-heavy ledgers do not crowd out
text-heavy ones.

Deterministic, stdlib only.  Run from anywhere:
  python experiments/linear_a_dialogue/build_prompt_corpus.py
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[2]
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
HERE = Path(__file__).resolve().parent
OUT_PROMPT = HERE / "PROMPT_CORPUS.md"
OUT_KEY = HERE / "KEY_DO_NOT_SHOW.md"
OUT_MSG_PURE = HERE / "MESSAGE_PURE.txt"
OUT_MSG_INDEXED = HERE / "MESSAGE_INDEXED.txt"

# Linear A syllabograms/logograms live in U+10600-1077F.  Aegean numbers and
# fractions (U+10100-1013F) and the word divider are notation, not signs.
SIGN_LO, SIGN_HI = 0x10600, 0x1077F
NUM_LO, NUM_HI = 0x10100, 0x1013F

N_LEDGER = 15
N_CULT = 10


def sign_count(text: str) -> int:
    return sum(1 for ch in text if SIGN_LO <= ord(ch) <= SIGN_HI)


def is_notation(ch: str) -> bool:
    return NUM_LO <= ord(ch) <= NUM_HI


def cult_register(rec: dict) -> bool:
    """Za/Zb/Zf/Zg series = the inscribed-object cult register (r462/r476).

    Gated by ID series, never by the support field: the "ZA support-tag guard"
    (r529) records that all 44 Zakros tablet-series documents (ZA 1-33) are
    mistagged 'Stone vessel' in this edition.  A support-based test silently
    files the Zakros ledgers as cult objects.  The match is case-sensitive so
    that the series tag "Za" does not also match the site prefix "ZA".
    """
    name = str(rec.get("name", ""))
    return any(tag in name for tag in ("Za", "Zb", "Zf", "Zg"))


def glyph_lines(rec: dict) -> list[str]:
    """True line structure, rebuilt from `words`.

    NOT the `transcription` field: that is a fixed-width re-flow (~8-10
    codepoints per line) which splits entries across line ends and destroys the
    one-entry-per-line ledger layout.  `words` carries explicit "\\n" tokens and
    is index-aligned with `transliteratedWords`, so it preserves the record's
    actual lineation.  Verified on a sample: 7 of 8 records disagree between the
    two, e.g. HT117a is 10 re-flowed lines vs 19 real ones.
    """
    out, cur = [], []
    for tok in rec.get("words") or []:
        if tok == "\n":
            if cur:
                out.append("".join(cur))
                cur = []
            continue
        cur.append(str(tok))
    if cur:
        out.append("".join(cur))
    if out:
        return out
    raw = str(rec.get("transcription") or rec.get("parsedInscription") or "")
    return [ln.strip() for ln in raw.split("\n") if ln.strip()]


def translit_lines(rec: dict) -> list[str]:
    out, cur = [], []
    for tok in rec.get("transliteratedWords") or []:
        if tok == "\n":
            if cur:
                out.append(" ".join(cur))
                cur = []
            continue
        cur.append(str(tok))
    if cur:
        out.append(" ".join(cur))
    return out


def main() -> int:
    data = json.loads(BASELINE.read_text(encoding="utf-8"))

    scored = []
    for name, rec in data.items():
        lines = glyph_lines(rec)
        if not lines:
            continue
        n = sign_count("".join(lines))
        if n < 8:
            continue
        scored.append((n, name, rec, cult_register(rec)))

    cult = sorted([s for s in scored if s[3]], key=lambda s: (-s[0], s[1]))[:N_CULT]
    ledger = sorted([s for s in scored if not s[3]], key=lambda s: (-s[0], s[1]))[:N_LEDGER]

    selection = []
    for group, rows in (("LEDGER", ledger), ("CULT", cult)):
        for n, name, rec, _ in rows:
            selection.append((group, n, name, rec))

    # Presentation order is a confound for the register-partition probe: with
    # all ledgers first and all cult texts second, the true grouping is a single
    # contiguous cut, so a model needs to find one boundary rather than classify
    # 25 pieces.  --shuffle interleaves them under a fixed seed (deterministic,
    # recorded in the key) so the partition has to be earned piece by piece.
    if "--shuffle" in sys.argv:
        rng = random.Random(20260813)
        rng.shuffle(selection)

    prompt: list[str] = [
        "# Linear A — reading pieces",
        "",
        "*Unicode Linear A glyph streams. One block per inscription; each line is a",
        "line of the original. Notation signs (Aegean numerals, fractions, the word",
        "divider 𐄁) are left in place. No sigla, no transliteration, no glosses.*",
        "",
    ]
    key: list[str] = [
        "# GRADING KEY — do not show the model",
        "",
        "Index → siglum, metadata, and the index-aligned transliteration for each",
        "piece in `PROMPT_CORPUS.md`. The frozen function-level rendering of every",
        "record is in `CORPUS_TRANSLATION.md` (edition 4); the source's",
        "`translatedWords` field is never evidentiary (repository policy).",
        "",
    ]

    for i, (group, n, name, rec) in enumerate(selection, start=1):
        tag = f"{i:02d}"
        prompt.append(f"## {tag}")
        prompt.append("")
        prompt.append("```text")
        prompt.extend(glyph_lines(rec))
        prompt.append("```")
        prompt.append("")

        key.append(f"## {tag} — {name}")
        key.append("")
        key.append(f"- group: {group}; sign glyphs (excl. notation): {n}")
        key.append(f"- site: {rec.get('site') or '—'}; support: {rec.get('support') or '—'}; "
                   f"period: {rec.get('context') or '—'}; scribe: {rec.get('scribe') or '—'}")
        key.append("- transliteration:")
        key.append("")
        key.append("```text")
        key.extend(translit_lines(rec) or ["(none recorded)"])
        key.append("```")
        key.append("")

    OUT_PROMPT.write_text("\n".join(prompt).rstrip() + "\n", encoding="utf-8")
    OUT_KEY.write_text("\n".join(key).rstrip() + "\n", encoding="utf-8")

    # Portable message surfaces, for pasting into any chat model.
    # PURE contains no Latin letters, digits or punctuation at all -- the
    # experiment's actual stimulus condition.  INDEXED adds only the piece
    # numbers, so replies can be graded piece by piece.
    pure, indexed = [], []
    for i, (_group, _n, _name, rec) in enumerate(selection, start=1):
        lines = glyph_lines(rec)
        # The pure variant carries script only: drop editorial marks such as the
        # em-dash face separator, keeping any line that bears a sign or Aegean
        # notation.  Face boundaries are a fact about the object, not the text.
        pure.extend([ln for ln in lines
                     if any(SIGN_LO <= ord(c) <= SIGN_HI or is_notation(c) for c in ln)])
        pure.append("")
        indexed.append(f"{i:02d}.")
        indexed.extend(lines)
        indexed.append("")
    OUT_MSG_PURE.write_text("\n".join(pure).rstrip() + "\n", encoding="utf-8")
    OUT_MSG_INDEXED.write_text("\n".join(indexed).rstrip() + "\n", encoding="utf-8")

    total_signs = sum(n for _g, n, _nm, _r in selection)
    print(f"pieces: {len(selection)} ({len(ledger)} ledger, {len(cult)} cult)")
    print(f"total sign glyphs (excl. notation): {total_signs}")
    for path in (OUT_PROMPT, OUT_KEY, OUT_MSG_PURE, OUT_MSG_INDEXED):
        print(f"wrote {path.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
