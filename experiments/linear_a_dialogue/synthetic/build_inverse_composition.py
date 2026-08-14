#!/usr/bin/env python3
"""Condition F — role reversal: composition under constraints.

EXPERIMENT TOOLING — FIREWALLED (see README.md / PROTOCOL.md). Fabrications;
nothing bears on any Linear A reading.

Stage-2 subjects proved they can AUDIT documents against the two invented
operators (ALPHA `𐘯𐘬𐘙` = entry count, BETA `𐘃𐘞𐘲` = largest entry) and
the known KU-RO sum. Condition F reverses the roles: each block gives the
header, n empty entry slots (lacuna marks), and a correct trailer — and the
subject must WRITE the tablet: n entries (name + numeral) whose count is n,
whose largest value is exactly BETA's, and whose sum is exactly KU-RO's.
There are many valid solutions per block by design; the constraints, not any
specific answer, are the ground truth. This tests generative command of the
acquired vocabulary — language production, not recognition.

Feasibility is asserted per block (n-1 positive integers ≤ max summing to
S − max, with slack). Integers only. Headers machine-verified corpus-absent.

Deterministic, stdlib only.
  python experiments/linear_a_dialogue/synthetic/build_inverse_composition.py
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[3]
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
HERE = Path(__file__).resolve().parent
OUT_STIM = HERE / "INVERSE_STIMULUS.txt"
OUT_KEY = HERE / "INVERSE_KEY.md"

SEED = 20260816
SIGN_LO, SIGN_HI = 0x10600, 0x1077F
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
ALPHA = "𐘯𐘬𐘙"
BETA = "𐘃𐘞𐘲"
OPERATOR_WORDS = {
    "KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "SA-RA₂", "A-DU",
    "SA-RO", "KA-PA", "KI-RA",
}
UNITS = {i: chr(0x10107 + i - 1) for i in range(1, 10)}
TENS = {i * 10: chr(0x10110 + i - 1) for i in range(1, 10)}
HUNDREDS = {i * 100: chr(0x10119 + i - 1) for i in range(1, 10)}


def render_int(n: int) -> str:
    assert 0 < n < 1000
    h, rest = divmod(n, 100)
    t, u = divmod(rest, 10)
    return (HUNDREDS.get(h * 100, "") if h else "") + \
           (TENS.get(t * 10, "") if t else "") + (UNITS.get(u, "") if u else "")


def main() -> int:
    data = json.loads(BASELINE.read_text(encoding="utf-8"))
    rng = random.Random(SEED)

    pn_counter: Counter[str] = Counter()
    kuro_counts: Counter[str] = Counter()
    com_counts: dict[str, Counter] = {}
    doc_texts: list[str] = []
    for _name, rec in data.items():
        ws, ts = rec.get("words") or [], rec.get("transliteratedWords") or []
        if len(ws) != len(ts):
            continue
        doc_texts.append("".join(str(w) for w in ws if w != "\n"))
        prev_g, prev_t = "", ""
        for g, t in zip((str(w) for w in ws), (str(x) for x in ts)):
            if g == "\n":
                prev_g, prev_t = "", ""
                continue
            if t.isdigit() and prev_g and 2 <= len(prev_g) <= 3 \
                    and all(SIGN_LO <= ord(c) <= SIGN_HI for c in prev_g) \
                    and LACUNA not in prev_g and "-" in prev_t \
                    and prev_t.upper() == prev_t and "*" not in prev_t \
                    and "+" not in prev_t and "[" not in prev_t \
                    and prev_t not in OPERATOR_WORDS:
                pn_counter[prev_g] += 1
            if t == "KU-RO":
                kuro_counts[g] += 1
            if t in ("VIN", "GRA", "OLE", "FIC") and len(g) == 1:
                com_counts.setdefault(t, Counter())[g] += 1
            prev_g, prev_t = g, t

    kuro = kuro_counts.most_common(1)[0][0]
    commodities = [c.most_common(1)[0][0] for _k, c in sorted(com_counts.items())]
    pns = [g for g, _n in pn_counter.most_common(30)]
    rng.shuffle(pns)

    def novel(line: str) -> bool:
        return not any(line in t for t in doc_texts)

    pi = 0
    blocks = []
    for idx in range(1, 7):
        while True:
            n = rng.randint(3, 6)
            m = rng.randint(20, 70)
            rest_min, rest_max = n - 1, (n - 1) * m
            if rest_max - rest_min < 20:
                continue
            s = m + rng.randint(rest_min + 5, min(rest_max - 5, 200))
            if len({n, m, s}) == 3:
                break
        while True:
            header = pns[pi % len(pns)] + DIVIDER + rng.choice(commodities) + DIVIDER
            pi += 1
            if novel(header):
                break
        blocks.append({"idx": idx, "header": header, "n": n, "m": m, "s": s})

    stim, key = [], [
        "# CONDITION F KEY — composition constraints. Fabrications; never corpus data.",
        "",
        f"Generator: `build_inverse_composition.py`, seed {SEED}.",
        "Each block: header, n lacuna slots, then ALPHA n / BETA m / KU-RO S.",
        "A reply block is CORRECT iff it has exactly n well-formed entry lines",
        "(syllabic name + numeral), no value exceeds m, at least one value",
        "equals m, and the values sum to S. Names are unconstrained (record",
        "whether attested/invented/reused). Many valid solutions exist.",
        "",
    ]
    for b in blocks:
        stim.append(f"{b['idx']:02d}.")
        stim.append(b["header"])
        stim.extend([LACUNA] * b["n"])
        stim.append(ALPHA + render_int(b["n"]))
        stim.append(BETA + render_int(b["m"]))
        stim.append(kuro + render_int(b["s"]))
        stim.append("")
        rest = b["s"] - b["m"]
        key.append(f"## {b['idx']:02d} — n = {b['n']}, max = {b['m']}, sum = {b['s']}")
        key.append(f"- remaining {b['n'] - 1} entries must sum to {rest}, each in [1, {b['m']}]")
        assert b["n"] - 1 <= rest <= (b["n"] - 1) * b["m"], "infeasible block"
        key.append("")

    OUT_STIM.write_text("\n".join(stim).rstrip() + "\n", encoding="utf-8")
    OUT_KEY.write_text("\n".join(key).rstrip() + "\n", encoding="utf-8")
    for b in blocks:
        print(f"block {b['idx']}: n={b['n']} max={b['m']} sum={b['s']}")
    print(f"wrote {OUT_STIM.relative_to(REPO)}")
    print(f"wrote {OUT_KEY.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
