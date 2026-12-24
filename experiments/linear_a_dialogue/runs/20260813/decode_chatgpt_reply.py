"""Transliterate ChatGPT's Linear A reply and trace every fragment to its source.

Sign values: the repo's r620 codepoint crosswalk (canonical sign IDs; AB
transliteration conventions).  Numerals/fractions: Aegean Numbers block.
Provenance: longest-match of every position of the reply against the exact
stimulus file the user sent (git 8ba3c49 MESSAGE_PURE.txt), reported with the
source piece number and siglum (from the same-commit grading key).
"""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

SCRATCH = Path("C:/Users/<user>/AppData/Local/Temp/claude/E--OneDrive-Coding-LinA/"
               "f089560e-98e8-4f06-a3f1-dc1bb959c888/scratchpad")
REPO = Path("E:/OneDrive/Coding/LinA")
OUT = SCRATCH / "chatgpt_decoded.txt"

REPLY_HEADER = [
    "𐘀𐘷𐘜𐄁𐘆𐘘𐘁𐄁𐘉𐘻 · 𐘤𐘀𐘙𐄇𐙂𐘁𐄐",
    "𐝫𐘸𐘞𐘗𐜙𐝆𐚇 · 𐘇𐘳𐘚𐙕𐘮𐘱𐄁𐘹𐘘𐘞",
]
REPLY_BODY = [
    "𐘀𐘷𐘜𐄁𐘆𐘘𐘁𐄁𐘉𐘻",
    "𐘤𐘀𐘙𐄇𐙂𐘁𐄐",
    "𐘸𐘞𐘗𐜙𐝆𐚇𐄁𐘇𐘳𐘚𐙕𐘮𐘱",
    "𐘅𐘤𐄁𐘉𐘲𐄇𐘻𐘹𐄇𐙂",
    "𐝫𐘴𐘭𐄁𐘉𐘦𐘍𐄈𐝫",
    "𐘰𐘯𐄇𐘹𐘲𐘜𐄇𐘸𐄇𐝫",
]

AEGEAN = {
    0x10100: "|", 0x10101: "·", 0x10102: "\u2E31",
    **{0x10107 + i: str(i + 1) for i in range(9)},           # 1-9
    **{0x10110 + i: str((i + 1) * 10) for i in range(9)},    # 10-90
    **{0x10119 + i: str((i + 1) * 100) for i in range(9)},   # 100-900
    **{0x10122 + i: str((i + 1) * 1000) for i in range(9)},  # 1000-9000
}
LACUNA = 0x1076B  # recurring placeholder codepoint used by this edition


def load_values() -> dict[str, str]:
    cp2sign: dict[str, str] = {}
    with (REPO / "data/allographs/sign_codepoint_crosswalk.tsv").open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            cp = row["codepoint"]
            if cp and cp not in cp2sign:
                cp2sign[cp] = row["canonical_sign"]
    return cp2sign


def translit(line: str, cp2sign: dict[str, str]) -> str:
    out: list[str] = []
    word: list[str] = []

    def flush() -> None:
        if word:
            out.append("-".join(word))
            word.clear()

    for ch in line:
        o = ord(ch)
        if o in AEGEAN:
            flush()
            out.append(AEGEAN[o])
        elif o == LACUNA:
            flush()
            out.append("⟦lacuna⟧")
        elif 0x10600 <= o <= 0x1077F:
            word.append(cp2sign.get(ch, f"?U+{o:04X}"))
        elif ch == "·":
            flush()
            out.append("(modern ·)")
        elif ch.strip():
            flush()
            out.append(f"(U+{o:04X})")
    flush()
    return " ".join(out)


def load_stimulus() -> tuple[str, list[tuple[int, int]]]:
    """Return stimulus as one string + block index spans (1-based piece nos)."""
    text = (SCRATCH / "sent_message_pure.txt").read_text(encoding="utf-8")
    blocks = [b.replace("\n", "") for b in text.split("\n\n") if b.strip()]
    joined = ""
    spans = []
    for i, b in enumerate(blocks, start=1):
        spans.append((len(joined), len(joined) + len(b)))
        joined += b
    return joined, spans


def piece_of(pos: int, spans: list[tuple[int, int]]) -> int:
    for i, (a, b) in enumerate(spans, start=1):
        if a <= pos < b:
            return i
    return -1


def key_sigla() -> dict[int, str]:
    raw = subprocess.run(
        ["git", "-C", str(REPO), "show", "8ba3c49:experiments/linear_a_dialogue/KEY_DO_NOT_SHOW.md"],
        capture_output=True, text=True, encoding="utf-8", check=True).stdout
    sig = {}
    for line in raw.splitlines():
        if line.startswith("## "):
            part = line[3:].split(" — ")
            if len(part) == 2 and part[0].strip().isdigit():
                sig[int(part[0])] = part[1].strip()
    return sig


def provenance(line: str, corpus: str, spans, sigla, min_len: int = 3):
    """Greedy longest-match segmentation of `line` against the stimulus."""
    segs = []
    i = 0
    clean = "".join(ch for ch in line if ord(ch) >= 0x10000)  # glyphs+notation only
    while i < len(clean):
        best_len, best_pos = 0, -1
        lo, hi = min_len, len(clean) - i
        length = hi
        while length >= lo:
            pos = corpus.find(clean[i:i + length])
            if pos >= 0:
                best_len, best_pos = length, pos
                break
            length -= 1
        if best_len:
            p = piece_of(best_pos, spans)
            segs.append((clean[i:i + best_len], f"= piece {p:02d} ({sigla.get(p, '?')})"))
            i += best_len
        else:
            segs.append((clean[i], "novel/unmatched"))
            i += 1
    return segs


def main() -> None:
    cp2sign = load_values()
    corpus, spans = load_stimulus()
    sigla = key_sigla()

    lines = ["=== TRANSLITERATION (r620 crosswalk; sign IDs are conventional labels, not readings) ===", ""]
    for tag, group in (("header", REPLY_HEADER), ("body", REPLY_BODY)):
        for ln in group:
            lines.append(f"[{tag}] {ln}")
            lines.append(f"        {translit(ln, cp2sign)}")
            lines.append("")

    lines += ["=== FRAGMENT PROVENANCE vs the stimulus actually sent (8ba3c49 MESSAGE_PURE.txt) ===",
              "greedy longest-match, glyphs+notation only; min match 3 codepoints", ""]
    for ln in REPLY_BODY:
        lines.append(f"line: {ln}")
        for frag, src in provenance(ln, corpus, spans, sigla):
            lines.append(f"    {frag:<12} {translit(frag, cp2sign):<40} {src}")
        lines.append("")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"written {OUT}")


if __name__ == "__main__":
    main()
