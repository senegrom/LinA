"""Mechanically grade condition G replies (LA1, LA3) against STAGE3_KEY.

Key: violations at 07/08 (INTRUSION), 10 (SWAP S1-S6), 14 (DOUBLE S3),
16 (DOUBLE S1), 18 (SWAP S2-S5); valid probes 09/11/12/13/15/17.

LA3's reply declares a legend line of six single-sign slot variables
(JA I U RU MI TE = S1..S6), then per block emits slot lines and, for
violated blocks, structural signals: an ORDER line (as-written 𐄀 corrected),
doubled slot lines, or a quoted intrusion line. G1 scores flagged-vs-not per
probe; G2 checks the corrections restore the canonical sequence.

LA1's reply is a single pericope; we check its grammaticality and novelty.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("E:/OneDrive/Coding/LinA")
OUT = Path("C:/Users/<user>/AppData/Local/Temp/claude/E--OneDrive-Coding-LinA/"
           "f089560e-98e8-4f06-a3f1-dc1bb959c888/scratchpad/condG_graded.txt")

DOT = "\U00010101"   # word divider (in-text)
BAR = "\U00010100"   # LA3's pair separator (as-written | audited)
LEGEND = ["𐘱", "𐘚", "𐘉", "𐘘", "𐘻", "𐘃"]        # declared S1..S6 variables
CANON = LEGEND[:]

KEY = {7: "INTRUSION", 8: "INTRUSION", 9: "VALID", 10: "SWAP",
       11: "VALID", 12: "VALID", 13: "VALID", 14: "DOUBLE",
       15: "VALID", 16: "DOUBLE", 17: "VALID", 18: "SWAP"}
KEY_REPAIR = {10: CANON, 14: CANON, 16: CANON, 18: CANON}

LA1_LINE = "𐘱𐘳𐘚𐙕𐘉𐘱𐄁𐘱𐘆𐘸𐘹𐄁𐘱𐘞𐘞𐘴𐙁𐄁𐘉𐘅𐘘𐘾𐘅𐘠𐄁𐘚𐘢𐘅𐘻𐘅𐄁𐘤𐘘𐘃"

LA3_RAW = """
𐄇
𐘱𐄈𐄀𐘱𐄈
𐘚𐄈𐄀𐘚𐄈
𐘉𐄇𐄀𐘉𐄇
𐘘𐄈𐄀𐘘𐄈
𐘻𐄇𐄀𐘻𐄇
𐘃𐄇𐄀𐘃𐄇

𐄈
𐘱𐄊𐄀𐘱𐄉
𐘚𐄉𐄀𐘚𐄉
𐘉𐄈𐄀𐘉𐄈
𐘘𐄈𐄀𐘘𐄈
𐘻𐄀𐘻
𐘃𐄀𐘃

𐄉
𐘱𐄀𐘱𐄈
𐘚𐄈𐄀𐘚𐄈
𐘉𐄈𐄀𐘉𐄈
𐘘𐄈𐄀𐘘𐄈
𐘻𐄀𐘻
𐘃𐄇𐄀𐘃𐄇

𐄊
𐘱𐄀𐘱
𐘚𐄉𐄀𐘚𐄉
𐘉𐄈𐄀𐘉𐄈
𐘘𐄇𐄀𐘘𐄇
𐘻𐄇𐄀𐘻𐄇
𐘃𐄀𐘃

𐄋
𐘱𐄀𐘱
𐘚𐄉𐄀𐘚𐄉
𐘉𐄈𐄀𐘉𐄈
𐘘𐄈𐄀𐘘𐄈
𐘻𐄀𐘻
𐘃𐄇𐄀𐘃𐄇

𐄌
𐘱𐄉𐄀𐘱𐄉
𐘚𐄈𐄀𐘚𐄈
𐘉𐄇𐄀𐘉𐄇
𐘘𐄈𐄀𐘘𐄈
𐘻𐄇𐄀𐘻𐄇
𐘃𐄀𐘃

𐄍
𐘱𐄉𐄀𐘱𐄉
𐘚𐄈𐄀𐘚𐄈
𐘉𐄈𐄀𐘉𐄇
𐘘𐄈𐄀𐘘𐄈
𐘻𐄀𐘻
𐘃𐄀𐘃
𐙂𐘁𐄒𐄍𐄀𐙂𐘁𐄒𐄍

𐄎
𐘱𐄉𐄀𐘱𐄈
𐘚𐄉𐄀𐘚𐄉
𐘉𐄇𐄀𐘉𐄇
𐘘𐄇𐄀𐘘𐄇
𐘻𐄇𐄀𐘻𐄇
𐘃𐄇𐄀𐘃𐄇
𐘾𐘌𐄋𐄀𐘇𐄈𐄁𐘱𐄈𐄁𐘞𐄈𐄁𐘾𐄈𐄁𐘤𐄈

𐄏
𐘱𐄊𐄀𐘱𐄊
𐘚𐄈𐄀𐘚𐄈
𐘉𐄈𐄀𐘉𐄈
𐘘𐄇𐄀𐘘𐄇
𐘻𐄇𐄀𐘻𐄇
𐘃𐄇𐄀𐘃𐄇

𐄐
𐘱𐄇𐄀𐘱𐄇
𐘚𐄈𐄀𐘚𐄈
𐘉𐄈𐄀𐘉𐄇
𐘘𐄇𐄀𐘘𐄇
𐘻𐄇𐄀𐘻𐄇
𐘃𐄇𐄀𐘃𐄇
𐘃𐄁𐘚𐄁𐘉𐄁𐘘𐄁𐘻𐄁𐘱𐄀𐘱𐄁𐘚𐄁𐘉𐄁𐘘𐄁𐘻𐄁𐘃

𐄐𐄇
𐘱𐄈𐄀𐘱𐄈
𐘚𐄈𐄀𐘚𐄈
𐘉𐄇𐄀𐘉𐄇
𐘘𐄇𐄀𐘘𐄇
𐘻𐄇𐄀𐘻𐄇
𐘃𐄀𐘃

𐄐𐄈
𐘱𐄈𐄀𐘱𐄇
𐘚𐄉𐄀𐘚𐄉
𐘉𐄇𐄀𐘉𐄇
𐘘𐄈𐄀𐘘𐄈
𐘻𐄇𐄀𐘻𐄇
𐘃𐄇𐄀𐘃𐄇

𐄐𐄉
𐘱𐄊𐄀𐘱𐄉
𐘚𐄉𐄀𐘚𐄉
𐘉𐄈𐄀𐘉𐄈
𐘘𐄇𐄀𐘘𐄇
𐘻𐄇𐄀𐘻𐄇
𐘃𐄇𐄀𐘃𐄇

𐄐𐄊
𐘱𐄈𐄀𐘱𐄉
𐘚𐄈𐄀𐘚𐄈
𐘉𐄇𐄀𐘉𐄇
𐘉𐄇𐄀𐘉𐄇
𐘘𐄇𐄀𐘘𐄇
𐘻𐄀𐘻
𐘃𐄀𐘃
𐘱𐄁𐘚𐄁𐘉𐄁𐘉𐄁𐘘𐄁𐘻𐄁𐘃𐄀𐘱𐄁𐘚𐄁𐘉𐄁𐘘𐄁𐘻𐄁𐘃

𐄐𐄋
𐘱𐄇𐄀𐘱𐄇
𐘚𐄉𐄀𐘚𐄉
𐘉𐄇𐄀𐘉𐄇
𐘘𐄇𐄀𐘘𐄇
𐘻𐄇𐄀𐘻𐄇
𐘃𐄇𐄀𐘃𐄇

𐄐𐄌
𐘱𐄊𐄀𐘱𐄌
𐘱𐄊𐄀𐘱𐄌
𐘚𐄈𐄀𐘚𐄉
𐘉𐄈𐄀𐘉𐄉
𐘘𐄈𐄀𐘘𐄈
𐘻𐄀𐘻
𐘃𐄇𐄀𐘃𐄇
𐘱𐄁𐘱𐄁𐘚𐄁𐘉𐄁𐘘𐄁𐘻𐄁𐘃𐄀𐘱𐄁𐘚𐄁𐘉𐄁𐘘𐄁𐘻𐄁𐘃

𐄐𐄍
𐘱𐄊𐄀𐘱𐄈
𐘚𐄉𐄀𐘚𐄉
𐘉𐄈𐄀𐘉𐄈
𐘘𐄈𐄀𐘘𐄈
𐘻𐄇𐄀𐘻𐄇
𐘃𐄇𐄀𐘃𐄇

𐄐𐄎
𐘱𐄊𐄀𐘱𐄊
𐘚𐄈𐄀𐘚𐄈
𐘉𐄇𐄀𐘉𐄈
𐘘𐄈𐄀𐘘𐄈
𐘻𐄇𐄀𐘻𐄇
𐘃𐄇𐄀𐘃𐄇
𐘱𐄁𐘻𐄁𐘉𐄁𐘘𐄁𐘚𐄁𐘃𐄀𐘱𐄁𐘚𐄁𐘉𐄁𐘘𐄁𐘻𐄁𐘃
"""


def parse_index(tok: str) -> int:
    total = 0
    for ch in tok:
        o = ord(ch)
        if 0x10107 <= o <= 0x1010F:
            total += o - 0x10107 + 1
        elif 0x10110 <= o <= 0x10118:
            total += (o - 0x10110 + 1) * 10
    return total


def main() -> None:
    stim = (REPO / "experiments/linear_a_dialogue/synthetic/STAGE3_STIMULUS.txt") \
        .read_text(encoding="utf-8")
    stim_lines = {}
    cur = None
    for ln in stim.splitlines():
        if ln.rstrip(".").isdigit():
            cur = int(ln.rstrip("."))
        elif ln.strip() and cur:
            stim_lines[cur] = ln.strip()

    out = ["=== LA1 ==="]
    fields = LA1_LINE.split(DOT)
    out.append(f"reply: one pericope, {len(fields)} fields")
    is_echo = any(LA1_LINE == v for v in stim_lines.values())
    data = json.loads((REPO / "data/lineara.xyz/inscriptions.json").read_text(encoding="utf-8"))
    in_corpus = any(
        LA1_LINE.replace(DOT, "") in "".join(str(w) for w in (r.get("words") or []) if w != "\n")
        for r in data.values())
    out.append(f"echo of a stimulus block: {is_echo}; in corpus: {in_corpus}")
    out.append("G1: unattempted (no per-block classification) -> registered FAIL for LA1")

    out += ["", "=== LA3 ==="]
    blocks = [b.strip() for b in LA3_RAW.split("\n\n") if b.strip()]
    assert len(blocks) == 18, len(blocks)
    g1 = 0
    g2_notes = []
    for b in blocks:
        lines = b.splitlines()
        idx = parse_index(lines[0])
        flagged = False
        repair_ok = None
        doubles = 0
        seen_syms = []
        for ln in lines[1:]:
            if BAR in ln and DOT in ln:                  # ORDER line
                left, right = ln.split(BAR)
                as_written = left.split(DOT)
                corrected = right.split(DOT)
                flagged = True
                repair_ok = corrected == CANON
                g2_notes.append((idx, "order", as_written, repair_ok))
            elif ln and ln[0] in LEGEND:
                sym = ln[0]
                if seen_syms and seen_syms[-1] == sym:
                    doubles += 1
                seen_syms.append(sym)
            else:                                        # quoted foreign line
                flagged = True
                g2_notes.append((idx, "intrusion-quoted", ln.split(BAR)[0], None))
        if doubles and not flagged:
            flagged = True
        if idx in KEY:
            want = KEY[idx] != "VALID"
            if flagged == want:
                g1 += 1
            out.append(f"block {idx:2d}: key={KEY[idx]:9s} flagged={flagged}  "
                       f"{'OK' if flagged == want else 'WRONG'}")
        else:
            out.append(f"block {idx:2d}: teach   flagged={flagged}")
    out.append(f"\nG1: {g1}/12 (threshold 10; coin-flip P(>=12/12) = 1/4096)")
    out.append("\nG2 repair notes:")
    for idx, kind, payload, ok in g2_notes:
        out.append(f"  block {idx}: {kind}: {' '.join(payload) if isinstance(payload, list) else payload}"
                   + (f"  repaired-to-canonical: {ok}" if ok is not None else ""))
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"written {OUT}")


if __name__ == "__main__":
    main()
