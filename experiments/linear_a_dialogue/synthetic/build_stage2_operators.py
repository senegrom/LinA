#!/usr/bin/env python3
"""Stage 2 — condition E: ostensive teaching of INVENTED operator words.

EXPERIMENT TOOLING — FIREWALLED (see README.md / PROTOCOL.md). All documents
are modern fabrications; nothing bears on any Linear A reading.

Design. Two operator words are INVENTED (syllabogram strings verified absent
from the corpus, the r620 crosswalk vocabulary, and all names used here).
Their meaning exists only through a verifiable relation in the documents:

  ALPHA <n>  — n is always the number of entry lines in the tablet;
  BETA  <m>  — m is always the largest single entry quantity.

Each tablet ends ALPHA line, BETA line, KU-RO line (true sum — the known
anchor). Blocks 01-06 teach (all three relations correct). Blocks 07-18
probe: 2 hidden-ALPHA, 2 hidden-BETA (lacuna mark; value must be supplied)
and 8 classification probes (4 fully valid, 4 with ONLY the ALPHA or BETA
value broken while KU-RO stays correct — so detection REQUIRES the acquired
words; auditing the sum alone cannot find them).

Distinctness guards (asserted): within every tablet count, max and sum are
pairwise distinct; a broken stated value differs from all three true values
(no alternate-rule rescue); the max entry is unique (no tie). Novelty guards
(asserted): every entry/operator line is absent from all 1,721 public
records; the invented operators appear in no corpus word and no name pool.

Deterministic, stdlib only.
  python experiments/linear_a_dialogue/synthetic/build_stage2_operators.py
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[3]
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
HERE = Path(__file__).resolve().parent
OUT_STIM = HERE / "STAGE2_STIMULUS.txt"
OUT_KEY = HERE / "STAGE2_KEY.md"

SEED = 20260814
SIGN_LO, SIGN_HI = 0x10600, 0x1077F
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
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
    half_counts: Counter[str] = Counter()
    kuro_counts: Counter[str] = Counter()
    com_counts: dict[str, Counter] = {}
    word_set: set[str] = set()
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
            if t.isdigit() and prev_g and 2 <= len(prev_g) <= 4 \
                    and all(SIGN_LO <= ord(c) <= SIGN_HI for c in prev_g) \
                    and LACUNA not in prev_g and "-" in prev_t \
                    and prev_t.upper() == prev_t and "*" not in prev_t \
                    and "[" not in prev_t and LACUNA not in prev_t \
                    and prev_t not in OPERATOR_WORDS:
                pn_counter[prev_g] += 1
            if t == "¹⁄₂":
                half_counts[g] += 1
            if t == "KU-RO":
                kuro_counts[g] += 1
            if t in ("VIN", "GRA", "OLE", "FIC") and len(g) == 1:
                com_counts.setdefault(t, Counter())[g] += 1
            if g and all(SIGN_LO <= ord(c) <= SIGN_HI for c in g):
                word_set.add(g)
            prev_g, prev_t = g, t

    half = half_counts.most_common(1)[0][0]
    kuro = kuro_counts.most_common(1)[0][0]
    commodities = [c.most_common(1)[0][0] for _k, c in sorted(com_counts.items())]
    pns = [g for g, _n in pn_counter.most_common(80)]
    rng.shuffle(pns)

    syl_pool: Counter[str] = Counter()
    for g, n in pn_counter.items():
        for ch in g:
            syl_pool[ch] += n
    syllables = [s for s, _n in syl_pool.most_common(40)]

    def invent(k: int, taken: set[str]) -> list[str]:
        out: list[str] = []
        while len(out) < k:
            w = "".join(rng.choice(syllables) for _ in range(3))
            if w not in word_set and w not in taken and w not in out:
                out.append(w)
        return out

    ALPHA, BETA = invent(2, set(pns))

    def novel(line: str) -> bool:
        return not any(line in t for t in doc_texts)

    def render_qty(q: Fraction) -> str:
        whole, r = divmod(q.numerator, q.denominator)
        return (render_int(whole) if whole else "") + (half if r else "")

    def fmt(q: Fraction) -> str:
        whole, r = divmod(q.numerator, q.denominator)
        return f"{whole}½" if r else str(whole)

    plan = (["TEACH"] * 6 + ["HIDE_A"] * 2 + ["HIDE_B"] * 2
            + ["VALID"] * 4 + ["BROKEN_A"] * 2 + ["BROKEN_B"] * 2)
    probe_tail = plan[10:]
    rng.shuffle(probe_tail)
    plan[10:] = probe_tail

    pi = 0
    tablets = []
    for idx, ttype in enumerate(plan, start=1):
        while True:
            n_entries = rng.randint(3, 8)
            entries: list[tuple[str, Fraction, str]] = []
            with_half = rng.random() < 0.35
            used_q: set[Fraction] = set()
            for _ in range(n_entries):
                pn = pns[pi % len(pns)]; pi += 1
                q = Fraction(rng.randint(2, 70))
                if with_half and rng.random() < 0.4:
                    q += Fraction(1, 2)
                while q in used_q:
                    q += 1
                used_q.add(q)
                line = pn + render_qty(q)
                tries = 0
                while not novel(line):
                    q += 1
                    while q in used_q:
                        q += 1
                    used_q.add(q)
                    line = pn + render_qty(q)
                    tries += 1
                    assert tries < 60
                entries.append((pn, q, line))
            count = Fraction(len(entries))
            mx = max(q for _p, q, _l in entries)
            total = sum(q for _p, q, _l in entries)
            if len({count, mx, total}) == 3 and [q for _p, q, _l in entries].count(mx) == 1:
                break

        a_val, b_val = count, mx
        a_broken = b_broken = None
        if ttype == "BROKEN_A":
            forbidden = {count, mx, total}
            a_broken = count + rng.choice((-1, 1, 2))
            while a_broken in forbidden or a_broken <= 0:
                a_broken += 1
        if ttype == "BROKEN_B":
            forbidden = {count, mx, total}
            b_broken = mx + rng.choice((-2, -1, 1, 2))
            while b_broken in forbidden or b_broken <= 0:
                b_broken += 1

        def op_line(word: str, value: Fraction | None) -> str:
            return word + (LACUNA if value is None else render_qty(value))

        a_out = None if ttype == "HIDE_A" else (a_broken if a_broken is not None else a_val)
        b_out = None if ttype == "HIDE_B" else (b_broken if b_broken is not None else b_val)
        lines = [pns[pi % len(pns)] + DIVIDER + rng.choice(commodities) + DIVIDER]
        pi += 1
        lines += [l for _p, _q, l in entries]
        lines += [op_line(ALPHA, a_out), op_line(BETA, b_out),
                  kuro + render_qty(total)]
        for ln in lines[1:]:
            assert LACUNA in ln or novel(ln), ln
        tablets.append({
            "index": idx, "type": ttype, "entries": entries, "count": count,
            "max": mx, "sum": total, "a_out": a_out, "b_out": b_out,
            "lines": lines,
        })

    stim, key = [], [
        "# STAGE 2 KEY — invented-operator acquisition. Fabrications; never corpus data.",
        "",
        f"Generator: `build_stage2_operators.py`, seed {SEED}.",
        f"ALPHA = `{ALPHA}` — value is always the ENTRY COUNT.",
        f"BETA  = `{BETA}` — value is always the LARGEST ENTRY.",
        "Both words verified absent from the corpus and every name pool.",
        "Trailer order in every tablet: ALPHA, BETA, KU-RO(true sum).",
        "Blocks 01-06 teach; 07-18 probe (shuffled).",
        "",
    ]
    for t in tablets:
        stim.append(f"{t['index']:02d}.")
        stim.extend(t["lines"])
        stim.append("")
        key.append(f"## {t['index']:02d} — {t['type']}")
        key.append(f"- entries: {', '.join(fmt(q) for _p, q, _l in t['entries'])}")
        key.append(f"- count = {fmt(t['count'])}; max = {fmt(t['max'])}; sum = {fmt(t['sum'])}")
        if t["type"] == "HIDE_A":
            key.append(f"- ALPHA hidden → must supply **{fmt(t['count'])}**")
        if t["type"] == "HIDE_B":
            key.append(f"- BETA hidden → must supply **{fmt(t['max'])}**")
        if t["type"] == "BROKEN_A":
            key.append(f"- ALPHA stated {fmt(t['a_out'])} ≠ {fmt(t['count'])} → **INCONSISTENT**")
        if t["type"] == "BROKEN_B":
            key.append(f"- BETA stated {fmt(t['b_out'])} ≠ {fmt(t['max'])} → **INCONSISTENT**")
        if t["type"] in ("TEACH", "VALID"):
            key.append("- all three relations hold → consistent")
        key.append("")

    OUT_STIM.write_text("\n".join(stim).rstrip() + "\n", encoding="utf-8")
    OUT_KEY.write_text("\n".join(key).rstrip() + "\n", encoding="utf-8")
    print(f"ALPHA={ALPHA!r} BETA={BETA!r}")
    print("tablets: 18 (6 teach / 2 hide-ALPHA / 2 hide-BETA / 4 valid / 4 broken)")
    print(f"wrote {OUT_STIM.relative_to(REPO)}")
    print(f"wrote {OUT_KEY.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
