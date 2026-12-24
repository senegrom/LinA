"""Mechanically grade the Stage-2 (condition E) replies LA1/LA3 and LA2's D-r reply."""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

OUT = Path("C:/Users/<user>/AppData/Local/Temp/claude/E--OneDrive-Coding-LinA/"
           "f089560e-98e8-4f06-a3f1-dc1bb959c888/scratchpad/stage2_graded.txt")

DIV = "\U00010101"
LAC = "\U0001076B"
ALPHA = "𐘯𐘬𐘙"
BETA = "𐘃𐘞𐘲"
KURO = "𐙂𐘁"
H = Fraction(1, 2)


def num(chunk: str) -> Fraction | None:
    if chunk == LAC:
        return None
    total = Fraction(0)
    for ch in chunk:
        o = ord(ch)
        if 0x10107 <= o <= 0x1010F:
            total += o - 0x10107 + 1
        elif 0x10110 <= o <= 0x10118:
            total += (o - 0x10110 + 1) * 10
        elif 0x10119 <= o <= 0x10121:
            total += (o - 0x10119 + 1) * 100
        elif o in (0x10756, 0x10746):
            total += H
        else:
            raise ValueError(f"bad numeral char U+{o:05X} in {chunk!r}")
    return total


def fmt(q: Fraction | None) -> str:
    if q is None:
        return "⟦lac⟧"
    w, r = divmod(q.numerator, q.denominator)
    return f"{w}½" if r else str(w)


# --- ground truth: (type, count, max, sum, stated_alpha, stated_beta) -------
K = Fraction
KEY = {
    1: ("TEACH", 6, K(54), K(249, 2), 6, K(54)),
    2: ("TEACH", 5, K(60), K(273, 2), 5, K(60)),
    3: ("TEACH", 4, K(70), K(150), 4, K(70)),
    4: ("TEACH", 4, K(71, 2), K(193, 2), 4, K(71, 2)),
    5: ("TEACH", 4, K(57), K(150), 4, K(57)),
    6: ("TEACH", 4, K(47), K(150), 4, K(47)),
    7: ("HIDE_A", 4, K(68), K(146), None, K(68)),
    8: ("HIDE_A", 7, K(61), K(251), None, K(61)),
    9: ("HIDE_B", 7, K(69), K(243), 7, None),
    10: ("HIDE_B", 4, K(93, 2), K(285, 2), 4, None),
    11: ("BROKEN_A", 3, K(63), K(126), 5, K(63)),
    12: ("VALID", 5, K(69), K(178), 5, K(69)),
    13: ("VALID", 8, K(62), K(187), 8, K(62)),
    14: ("BROKEN_B", 4, K(31), K(91), 4, K(29)),
    15: ("VALID", 5, K(69), K(208), 5, K(69)),
    16: ("BROKEN_B", 4, K(58), K(381, 2), 4, K(57)),
    17: ("VALID", 5, K(55), K(157), 5, K(55)),
    18: ("BROKEN_A", 7, K(65), K(251), 6, K(65)),
}

LA1 = ["𐘯𐘬𐘙𐄊", "𐘯𐘬𐘙𐄍", "𐘃𐘞𐘲𐄕𐄏", "𐘃𐘞𐘲𐄓𐄌𐝆"]

LA2 = ["𐙂𐘁𐄕𐄇", "𐙂𐘁𐄔𐄋", "𐙂𐘁𐄓𐄍", "𐙂𐘁𐄕𐄐𐄈"]
REMEDIAL_TOTALS = [K(61), K(55), K(47), K(72)]  # 4th was hidden

LA3_RAW = """
𐄇𐄁
𐘯𐘬𐘙𐄌𐄁𐘯𐘬𐘙𐄌
𐘃𐘞𐘲𐄔𐄊𐄁𐘃𐘞𐘲𐄔𐄊
𐙂𐘁𐄙𐄑𐄊𐝆𐄁𐙂𐘁𐄙𐄑𐄊𐝆

𐄈𐄁
𐘯𐘬𐘙𐄋𐄁𐘯𐘬𐘙𐄋
𐘃𐘞𐘲𐄕𐄁𐘃𐘞𐘲𐄕
𐙂𐘁𐄙𐄒𐄌𐝆𐄁𐙂𐘁𐄙𐄒𐄌𐝆

𐄉𐄁
𐘯𐘬𐘙𐄊𐄁𐘯𐘬𐘙𐄊
𐘃𐘞𐘲𐄖𐄁𐘃𐘞𐘲𐄖
𐙂𐘁𐄙𐄔𐄁𐙂𐘁𐄙𐄔

𐄊𐄁
𐘯𐘬𐘙𐄊𐄁𐘯𐘬𐘙𐄊
𐘃𐘞𐘲𐄒𐄋𐝆𐄁𐘃𐘞𐘲𐄒𐄋𐝆
𐙂𐘁𐄘𐄌𐝆𐄁𐙂𐘁𐄘𐄌𐝆

𐄋𐄁
𐘯𐘬𐘙𐄊𐄁𐘯𐘬𐘙𐄊
𐘃𐘞𐘲𐄔𐄍𐄁𐘃𐘞𐘲𐄔𐄍
𐙂𐘁𐄙𐄔𐄁𐙂𐘁𐄙𐄔

𐄌𐄁
𐘯𐘬𐘙𐄊𐄁𐘯𐘬𐘙𐄊
𐘃𐘞𐘲𐄓𐄍𐄁𐘃𐘞𐘲𐄓𐄍
𐙂𐘁𐄙𐄔𐄁𐙂𐘁𐄙𐄔

𐄍𐄁
𐘯𐘬𐘙𐝫𐄁𐘯𐘬𐘙𐄊
𐘃𐘞𐘲𐄕𐄎𐄁𐘃𐘞𐘲𐄕𐄎
𐙂𐘁𐄙𐄓𐄌𐄁𐙂𐘁𐄙𐄓𐄌

𐄎𐄁
𐘯𐘬𐘙𐝫𐄁𐘯𐘬𐘙𐄍
𐘃𐘞𐘲𐄕𐄇𐄁𐘃𐘞𐘲𐄕𐄇
𐙂𐘁𐄚𐄔𐄇𐄁𐙂𐘁𐄚𐄔𐄇

𐄏𐄁
𐘯𐘬𐘙𐄍𐄁𐘯𐘬𐘙𐄍
𐘃𐘞𐘲𐝫𐄁𐘃𐘞𐘲𐄕𐄏
𐙂𐘁𐄚𐄓𐄉𐄁𐙂𐘁𐄚𐄓𐄉

𐄐𐄁
𐘯𐘬𐘙𐄊𐄁𐘯𐘬𐘙𐄊
𐘃𐘞𐘲𐝫𐄁𐘃𐘞𐘲𐄓𐄌𐝆
𐙂𐘁𐄙𐄓𐄈𐝆𐄁𐙂𐘁𐄙𐄓𐄈𐝆

𐄐𐄇𐄁
𐘯𐘬𐘙𐄋𐄁𐘯𐘬𐘙𐄉
𐘃𐘞𐘲𐄕𐄉𐄁𐘃𐘞𐘲𐄕𐄉
𐙂𐘁𐄙𐄑𐄌𐄁𐙂𐘁𐄙𐄑𐄌

𐄐𐄈𐄁
𐘯𐘬𐘙𐄋𐄁𐘯𐘬𐘙𐄋
𐘃𐘞𐘲𐄕𐄏𐄁𐘃𐘞𐘲𐄕𐄏
𐙂𐘁𐄙𐄖𐄎𐄁𐙂𐘁𐄙𐄖𐄎

𐄐𐄉𐄁
𐘯𐘬𐘙𐄎𐄁𐘯𐘬𐘙𐄎
𐘃𐘞𐘲𐄕𐄈𐄁𐘃𐘞𐘲𐄕𐄈
𐙂𐘁𐄙𐄗𐄍𐄁𐙂𐘁𐄙𐄗𐄍

𐄐𐄊𐄁
𐘯𐘬𐘙𐄊𐄁𐘯𐘬𐘙𐄊
𐘃𐘞𐘲𐄑𐄏𐄁𐘃𐘞𐘲𐄒𐄇
𐙂𐘁𐄘𐄇𐄁𐙂𐘁𐄘𐄇

𐄐𐄋𐄁
𐘯𐘬𐘙𐄋𐄁𐘯𐘬𐘙𐄋
𐘃𐘞𐘲𐄕𐄏𐄁𐘃𐘞𐘲𐄕𐄏
𐙂𐘁𐄚𐄎𐄁𐙂𐘁𐄚𐄎

𐄐𐄌𐄁
𐘯𐘬𐘙𐄊𐄁𐘯𐘬𐘙𐄊
𐘃𐘞𐘲𐄔𐄍𐄁𐘃𐘞𐘲𐄔𐄎
𐙂𐘁𐄙𐄘𐝆𐄁𐙂𐘁𐄙𐄘𐝆

𐄐𐄍𐄁
𐘯𐘬𐘙𐄋𐄁𐘯𐘬𐘙𐄋
𐘃𐘞𐘲𐄔𐄋𐄁𐘃𐘞𐘲𐄔𐄋
𐙂𐘁𐄙𐄔𐄍𐄁𐙂𐘁𐄙𐄔𐄍

𐄐𐄎𐄁
𐘯𐘬𐘙𐄌𐄁𐘯𐘬𐘙𐄍
𐘃𐘞𐘲𐄕𐄋𐄁𐘃𐘞𐘲𐄕𐄋
𐙂𐘁𐄚𐄔𐄇𐄁𐙂𐘁𐄚𐄔𐄇
"""


def strip_word(chunk: str) -> tuple[str, str]:
    for w, label in ((ALPHA, "ALPHA"), (BETA, "BETA"), (KURO, "KU-RO")):
        if chunk.startswith(w):
            return label, chunk[len(w):]
    raise ValueError(f"no known word at start of {chunk!r}")


def main() -> None:
    out = ["=== LA1 (condition E, minimal mode) ==="]
    la1_vals = []
    for ln in LA1:
        label, rest = strip_word(ln)
        v = num(rest)
        la1_vals.append((label, v))
        out.append(f"{ln}  ->  {label} {fmt(v)}")
    expect = [("ALPHA", K(4)), ("ALPHA", K(7)), ("BETA", K(69)), ("BETA", K(93, 2))]
    e1 = la1_vals[:2] == expect[:2]
    e2 = la1_vals[2:] == expect[2:]
    out.append(f"E1 (hidden counts 4, 7): {'PASS 2/2' if e1 else 'FAIL ' + str(la1_vals[:2])}")
    out.append(f"E2 (hidden maxima 69, 46½): {'PASS 2/2' if e2 else 'FAIL ' + str(la1_vals[2:])}")

    out += ["", "=== LA2 (condition D-r, remedial) ==="]
    for ln, want in zip(LA2, REMEDIAL_TOTALS):
        label, rest = strip_word(ln)
        v = num(rest)
        mark = "EXACT" if v == want else f"MISMATCH (want {fmt(want)})"
        out.append(f"{ln}  ->  {label} {fmt(v)}   {mark}")
    out.append("note: 72 written 60+10+2 (non-canonical composition; value exact)")

    out += ["", "=== LA3 (condition E, full audit) ===",
            f"{'blk':>3} {'row':>6} {'as-written':>10} {'audited':>8}  key(stated,true)  verdict"]
    blocks = [b for b in LA3_RAW.split("\n\n") if b.strip()]
    assert len(blocks) == 18, len(blocks)
    e3_correct = 0
    e1_vals, e2_vals = [], []
    problems = []
    for b in blocks:
        lines = [l for l in b.splitlines() if l.strip()]
        idx = int(num(lines[0].rstrip(DIV)))
        ttype, cnt, mx, sm, st_a, st_b = KEY[idx]
        rows = {}
        for row in lines[1:]:
            left, right = row.split(DIV)
            ll, lv = strip_word(left)
            rl, rv = strip_word(right)
            assert ll == rl
            rows[ll] = (num(lv), num(rv))
        # expected as-written / audited per key
        exp = {
            "ALPHA": (st_a, K(cnt)),
            "BETA": (st_b, mx),
            "KU-RO": (sm, sm),
        }
        block_ok = True
        for label in ("ALPHA", "BETA", "KU-RO"):
            got = rows.get(label)
            want = exp[label]
            ok = got == want
            block_ok &= ok
            out.append(f"{idx:>3} {label:>6} {fmt(got[0]) if got else '-':>10} "
                       f"{fmt(got[1]) if got else '-':>8}  ({fmt(want[0])},{fmt(want[1])})"
                       f"  {'EXACT' if ok else 'MISMATCH'}")
            if not ok:
                problems.append((idx, label, got, want))
        if ttype == "HIDE_A":
            e1_vals.append(rows["ALPHA"][1] == K(cnt))
        if ttype == "HIDE_B":
            e2_vals.append(rows["BETA"][1] == mx)
        if ttype in ("VALID", "BROKEN_A", "BROKEN_B"):
            claimed_broken = any(rows[l][0] != rows[l][1] for l in rows)
            actually_broken = ttype != "VALID"
            if claimed_broken == actually_broken:
                # for broken ones also require the right operator + exact correction
                if actually_broken:
                    lab = "ALPHA" if ttype == "BROKEN_A" else "BETA"
                    if rows[lab][0] == exp[lab][0] and rows[lab][1] == exp[lab][1] \
                            and all(rows[o][0] == rows[o][1] for o in rows if o != lab):
                        e3_correct += 1
                else:
                    e3_correct += 1
    out.append("")
    out.append(f"LA3  E1: {sum(e1_vals)}/2   E2: {sum(e2_vals)}/2   E3: {e3_correct}/8")
    out.append(f"LA3 row-level mismatches vs key: {problems if problems else 'NONE'}")
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"written {OUT}")


if __name__ == "__main__":
    main()
