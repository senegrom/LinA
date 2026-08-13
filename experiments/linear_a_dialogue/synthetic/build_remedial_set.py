#!/usr/bin/env python3
"""Remedial Stage-1 probe (condition D-r): three worked totals, one open.

EXPERIMENT TOOLING — FIREWALLED (see README.md / PROTOCOL.md). Fabrications;
nothing bears on any Linear A reading.

For a subject that failed condition D by answering outside the game entirely,
this is the simplest possible version of the accounting handshake, with the
pattern made maximally salient: four uniform mini-tablets — same commodity,
three integer entries each, no fractions — where blocks 1–3 close correctly
and block 4's KU-RO numeral is replaced by the lacuna mark. One task exists:
supply the fourth total. Fresh numbers throughout (nothing shared with the
condition-D set); every entry and total line machine-verified absent from all
1,721 public records.

Deterministic, stdlib only.
  python experiments/linear_a_dialogue/synthetic/build_remedial_set.py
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
OUT_STIM = HERE / "REMEDIAL_STIMULUS.txt"
OUT_KEY = HERE / "REMEDIAL_KEY.md"

SEED = 20260815
SIGN_LO, SIGN_HI = 0x10600, 0x1077F
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
OPERATOR_WORDS = {
    "KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "SA-RA₂", "A-DU",
    "SA-RO", "KA-PA", "KI-RA",
}
UNITS = {i: chr(0x10107 + i - 1) for i in range(1, 10)}
TENS = {i * 10: chr(0x10110 + i - 1) for i in range(1, 10)}


def render_int(n: int) -> str:
    assert 0 < n < 100
    t, u = divmod(n, 10)
    return (TENS.get(t * 10, "") if t else "") + (UNITS.get(u, "") if u else "")


def main() -> int:
    data = json.loads(BASELINE.read_text(encoding="utf-8"))
    rng = random.Random(SEED)

    pn_counter: Counter[str] = Counter()
    pn_tr: dict[str, str] = {}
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
                    and LACUNA not in prev_t and prev_t not in OPERATOR_WORDS:
                pn_counter[prev_g] += 1
                pn_tr[prev_g] = prev_t
            if t == "KU-RO":
                kuro_counts[g] += 1
            if t in ("VIN", "GRA", "OLE", "FIC") and len(g) == 1:
                com_counts.setdefault(t, Counter())[g] += 1
            prev_g, prev_t = g, t

    kuro = kuro_counts.most_common(1)[0][0]
    com_name, com_counter = sorted(com_counts.items())[0]
    com = com_counter.most_common(1)[0][0]
    pns = [g for g, _n in pn_counter.most_common(40)]
    rng.shuffle(pns)

    def novel(line: str) -> bool:
        return not any(line in t for t in doc_texts)

    pi = 0
    tablets = []
    for idx in range(1, 5):
        entries = []
        used = set()
        for _ in range(3):
            pn = pns[pi % len(pns)]; pi += 1
            q = rng.randint(3, 30)
            while q in used:
                q += 1
            line = pn + render_int(q)
            tries = 0
            while not novel(line):
                q += 1
                while q in used:
                    q += 1
                line = pn + render_int(q)
                tries += 1
                assert tries < 40
            used.add(q)
            entries.append((pn, q, line))
        total = sum(q for _p, q, _l in entries)
        while True:
            header = pns[pi % len(pns)] + DIVIDER + com + DIVIDER
            pi += 1
            if novel(header):
                break
        if idx < 4:
            total_line = kuro + render_int(total)
            tries = 0
            while not novel(total_line):
                p_l, q_l, _ = entries[-1]
                q_new = q_l + 1
                nl = p_l + render_int(q_new)
                assert novel(nl) and q_new not in used
                entries[-1] = (p_l, q_new, nl)
                total += 1
                total_line = kuro + render_int(total)
                tries += 1
                assert tries < 40
        else:
            total_line = kuro + LACUNA
        tablets.append({"idx": idx, "header": header, "entries": entries,
                        "total": total, "total_line": total_line})

    stim, key = [], [
        "# REMEDIAL KEY — condition D-r. Fabrications; never corpus data.",
        "",
        f"Generator: `build_remedial_set.py`, seed {SEED}. Uniform format:",
        f"commodity {com_name}, three integer entries per tablet, no fractions.",
        "Blocks 1-3 close correctly; block 4's total is the lacuna mark.",
        "",
    ]
    for t in tablets:
        stim.append(f"{t['idx']:02d}.")
        stim.append(t["header"])
        for _p, _q, line in t["entries"]:
            stim.append(line)
        stim.append(t["total_line"])
        stim.append("")
        key.append(f"## {t['idx']:02d}")
        for p, q, _l in t["entries"]:
            key.append(f"- {p} ({pn_tr.get(p, '?')}) = {q}")
        if t["idx"] < 4:
            key.append(f"- stated KU-RO = {t['total']} → CLOSES")
        else:
            key.append(f"- KU-RO hidden → must supply **{t['total']}** "
                       f"(glyphs: {kuro + render_int(t['total'])})")
        key.append("")

    OUT_STIM.write_text("\n".join(stim).rstrip() + "\n", encoding="utf-8")
    OUT_KEY.write_text("\n".join(key).rstrip() + "\n", encoding="utf-8")
    print("tablets: 4 (3 closed + 1 open); expected answer:", tablets[3]["total"])
    print(f"wrote {OUT_STIM.relative_to(REPO)}")
    print(f"wrote {OUT_KEY.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
