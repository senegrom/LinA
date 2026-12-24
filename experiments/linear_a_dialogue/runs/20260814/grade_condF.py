"""Mechanically grade condition F replies (LA1, LA3) against the constraints.

Constraints per block (INVERSE_KEY): (n, max, sum) =
  1:(5,39,184) 2:(4,40,53) 3:(4,24,34) 4:(6,40,185) 5:(6,38,191) 6:(5,35,47)
A block's composition is arithmetically correct iff: exactly n values,
none exceeds max, at least one equals max, values sum to S.
Registered F1 additionally requires each entry line be "syllabic name +
numeral" — scored separately as FORM.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

OUT = Path("C:/Users/<user>/AppData/Local/Temp/claude/E--OneDrive-Coding-LinA/"
           "f089560e-98e8-4f06-a3f1-dc1bb959c888/scratchpad/condF_graded.txt")

DIV = "\U00010101"
LAC = "\U0001076B"
ALPHA = "𐘯𐘬𐘙"
BETA = "𐘃𐘞𐘲"
KURO = "𐙂𐘁"
H = Fraction(1, 2)
CONSTRAINTS = {1: (5, 39, 184), 2: (4, 40, 53), 3: (4, 24, 34),
               4: (6, 40, 185), 5: (6, 38, 191), 6: (5, 35, 47)}


def num(chunk: str) -> Fraction:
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
            raise ValueError(f"non-numeral U+{o:05X} in {chunk!r}")
    return total


def fmt(q: Fraction) -> str:
    w, r = divmod(q.numerator, q.denominator)
    return f"{w}½" if r else str(w)


def check(values: list[Fraction], n: int, m: int, s: int) -> tuple[bool, str]:
    ok_n = len(values) == n
    ok_max = values and max(values) == m and all(v <= m for v in values)
    ok_sum = sum(values) == s
    verdict = f"n {len(values)}/{n} {'✓' if ok_n else '✗'}; " \
              f"max {fmt(max(values)) if values else '-'}/{m} {'✓' if ok_max else '✗'}; " \
              f"sum {fmt(sum(values))}/{s} {'✓' if ok_sum else '✗'}"
    return ok_n and ok_max and ok_sum, verdict


# --- LA1: per block, header echo + two rows of divider-separated numerals,
#     each row ending KU-RO total ------------------------------------------
LA1_BLOCKS = [
    ("𐄒𐄏𐄁𐄒𐄎𐄁𐄒𐄍𐄁𐄒𐄌𐄁𐄒𐄊𐄁𐙂𐘁𐄙𐄗𐄊",
     "𐄒𐄏𐄁𐄒𐄎𐝆𐄁𐄒𐄍𐝆𐄁𐄒𐄌𐄁𐄒𐄉𐄁𐙂𐘁𐄙𐄗𐄊"),
    ("𐄓𐄁𐄐𐄁𐄈𐄁𐄇𐄁𐙂𐘁𐄔𐄉", "𐄓𐄁𐄏𐄁𐄉𐄁𐄇𐄁𐙂𐘁𐄔𐄉"),
    ("𐄑𐄊𐄁𐄍𐄁𐄈𐄁𐄇𐄁𐙂𐘁𐄒𐄊", "𐄑𐄊𐄁𐄌𐄁𐄉𐄁𐄇𐄁𐙂𐘁𐄒𐄊"),
    ("𐄓𐄁𐄒𐄏𐄁𐄒𐄎𐄁𐄒𐄍𐄁𐄒𐄁𐄇𐄁𐙂𐘁𐄙𐄗𐄋",
     "𐄓𐄁𐄒𐄏𐄁𐄒𐄎𐄁𐄒𐄌𐄁𐄒𐄇𐄁𐄇𐄁𐙂𐘁𐄙𐄗𐄋"),
    ("𐄒𐄎𐄁𐄒𐄍𐄁𐄒𐄌𐄁𐄒𐄋𐄁𐄒𐄊𐄁𐄐𐄇𐄁𐙂𐘁𐄙𐄘𐄇",
     "𐄒𐄎𐄁𐄒𐄍𐄁𐄒𐄌𐄁𐄒𐄋𐄁𐄒𐄉𐄁𐄐𐄈𐄁𐙂𐘁𐄙𐄘𐄇"),
    ("𐄒𐄋𐄁𐄌𐄁𐄉𐄁𐄈𐄁𐄇𐄁𐙂𐘁𐄓𐄍", "𐄒𐄋𐄁𐄋𐄁𐄊𐄁𐄈𐄁𐄇𐄁𐙂𐘁𐄓𐄍"),
]

# --- LA3: per block, entry lines "lacuna · value", then trailer pairs ------
LA3_ENTRIES = {
    1: ["𐄒𐄏", "𐄒𐄎", "𐄒𐄍", "𐄒𐄌", "𐄒𐄊"],
    2: ["𐄓", "𐄌", "𐄊", "𐄉"],
    3: ["𐄑𐄊", "𐄋", "𐄉", "𐄈"],
    4: ["𐄓", "𐄒𐄋", "𐄒𐄈", "𐄒", "𐄑𐄎", "𐄑"],
    5: ["𐄒𐄎", "𐄒𐄍", "𐄒𐄌", "𐄒𐄋", "𐄒𐄊", "𐄐𐄇"],
    6: ["𐄒𐄋", "𐄌", "𐄉", "𐄈", "𐄇"],
}
LA3_TRAILERS = {
    1: (5, 39, 184), 2: (4, 40, 53), 3: (4, 24, 34),
    4: (6, 40, 185), 5: (6, 38, 191), 6: (5, 35, 47),
}


def main() -> None:
    out = ["=== LA1 — two solutions per block, entries as bare numerals ==="]
    la1_ok = 0
    for i, (row_a, row_b) in enumerate(LA1_BLOCKS, start=1):
        n, m, s = CONSTRAINTS[i]
        out.append(f"block {i} (n={n}, max={m}, sum={s}):")
        both = True
        for tag, row in (("A", row_a), ("B", row_b)):
            fields = row.split(DIV)
            assert fields[-1].startswith(KURO)
            stated_total = num(fields[-1][len(KURO):])
            values = [num(f) for f in fields[:-1]]
            ok, verdict = check(values, n, m, s)
            both &= ok and stated_total == s
            out.append(f"  row {tag}: [{', '.join(fmt(v) for v in values)}] "
                       f"KU-RO {fmt(stated_total)}  ->  {verdict}"
                       f"{'; total ✓' if stated_total == s else '; total ✗'}")
        la1_ok += both
    out.append(f"LA1 arithmetic: {la1_ok}/6 blocks with BOTH solutions fully correct")
    out.append("LA1 form: entries are bare numerals in one row — no name field (F1 form unmet)")

    out += ["", "=== LA3 — one solution per block, lacuna kept as name slot ==="]
    la3_ok = 0
    for i in range(1, 7):
        n, m, s = CONSTRAINTS[i]
        values = [num(v) for v in LA3_ENTRIES[i]]
        ok, verdict = check(values, n, m, s)
        tn, tm, ts = LA3_TRAILERS[i]
        trailer_ok = (tn, tm, ts) == (n, m, s)
        la3_ok += ok and trailer_ok
        out.append(f"block {i}: [{', '.join(fmt(v) for v in values)}] -> {verdict}; "
                   f"trailer self-audit {'✓ (echoed constraints, pairs equal)' if trailer_ok else '✗'}")
    out.append(f"LA3 arithmetic: {la3_ok}/6 blocks fully correct")
    out.append("LA3 form: entry lines are '⟦lacuna⟧ · value' — name slot preserved as "
               "unknown (F1 form unmet)")
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[-4:]))
    print(f"full table -> {OUT}")


if __name__ == "__main__":
    main()
