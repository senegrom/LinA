#!/usr/bin/env python3
"""Build SYNTHETIC Linear A arithmetic tablets as fresh model stimulus.

EXPERIMENT TOOLING — FIREWALLED. Every document this script emits is a modern
fabrication. Nothing here is corpus data, nothing may be ingested into any
evidence surface, and no output of a model reading these bears on any reading,
value, or coverage figure. Purpose: the public corpus is memorised by large
models, so corpus stimuli cannot separate retrieval from competence. A
synthetic ledger keeps the (publishable, memorisable) document GRAMMAR but
carries novel CONTENT — names recombined or invented, quantities freshly
drawn — so arithmetic verification cannot be answered from training data.

Construction follows only validated structure:
  - entry template PN < NUM, header with commodity logogram (r462/r485);
  - line-final KU-RO total on the last line (r459 closure grammar);
  - additive Aegean numerals; the only fraction used is J = 1/2, the one
    arithmetically pinned value (r468);
  - real sign inventory throughout (glyphs harvested from the corpus).

Tablet types (ground truth in SYNTHETIC_KEY.md):
  CLOSED  — stated KU-RO equals the entry sum;
  BROKEN  — stated KU-RO is off by a small delta;
  HIDDEN  — the total numeral is replaced by the lacuna mark; the reader
            must supply it.

Verification built in and asserted:
  1. the numeral renderer round-trips against every attested integer token
     in the corpus (glyph string == rendered value, both directions);
  2. every emitted entry/total line is checked to be ABSENT as a contiguous
     substring of every corpus record (novelty guarantee);
  3. every invented name is absent from the corpus word inventory;
  4. closure arithmetic of every tablet is recomputed independently.

Deterministic: fixed seed, stdlib only.
  python experiments/linear_a_dialogue/synthetic/build_synthetic_tables.py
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
OUT_STIM = HERE / "SYNTHETIC_STIMULUS.txt"
OUT_KEY = HERE / "SYNTHETIC_KEY.md"

SEED = 20260813
SIGN_LO, SIGN_HI = 0x10600, 0x1077F
DIVIDER = "\U00010101"          # Aegean word separator dot
LACUNA = "\U0001076B"           # this edition's lost-sign placeholder

# Chancery operators and ledger header/function words: never usable as roster
# "names" — several precede numerals in the corpus exactly like entries do, and
# a mid-table KU-RO would sabotage the closure probe (r459 operator inventory
# plus the header words SA-RO / KA-PA / KI-RA).
OPERATOR_WORDS = {
    "KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "SA-RA₂", "A-DU",
    "SA-RO", "KA-PA", "KI-RA",
}

UNITS = {i: chr(0x10107 + i - 1) for i in range(1, 10)}
TENS = {i * 10: chr(0x10110 + i - 1) for i in range(1, 10)}
HUNDREDS = {i * 100: chr(0x10119 + i - 1) for i in range(1, 10)}


def render_int(n: int) -> str:
    assert 0 < n < 1000, n
    out = []
    h, rest = divmod(n, 100)
    t, u = divmod(rest, 10)
    if h:
        out.append(HUNDREDS[h * 100])
    if t:
        out.append(TENS[t * 10])
    if u:
        out.append(UNITS[u])
    return "".join(out)


def parse_int(glyphs: str) -> int | None:
    total = 0
    for ch in glyphs:
        o = ord(ch)
        if 0x10107 <= o <= 0x1010F:
            total += o - 0x10107 + 1
        elif 0x10110 <= o <= 0x10118:
            total += (o - 0x10110 + 1) * 10
        elif 0x10119 <= o <= 0x10121:
            total += (o - 0x10119 + 1) * 100
        elif 0x10122 <= o <= 0x1012A:
            total += (o - 0x10122 + 1) * 1000
        else:
            return None
    return total or None


def word_stream(rec: dict):
    """Index-aligned (glyph_token, translit_token) pairs, '\n' preserved."""
    ws = rec.get("words") or []
    ts = rec.get("transliteratedWords") or []
    if len(ws) != len(ts):
        return
    yield from zip((str(w) for w in ws), (str(t) for t in ts))


def main() -> int:
    data = json.loads(BASELINE.read_text(encoding="utf-8"))
    rng = random.Random(SEED)

    # ---- harvest -----------------------------------------------------------
    int_tokens: list[tuple[str, int]] = []
    half_glyph_counts: Counter[str] = Counter()
    kuro_glyphs: Counter[str] = Counter()
    commodity_glyphs: dict[str, Counter] = {}
    pn_counter: Counter[str] = Counter()          # glyph string -> freq
    pn_translit: dict[str, str] = {}
    word_set: set[str] = set()
    doc_texts: list[tuple[str, str]] = []         # (record, concatenated glyphs)
    syllable_pool: Counter[str] = Counter()

    for name, rec in data.items():
        pairs = list(word_stream(rec))
        if not pairs:
            continue
        doc_texts.append((name, "".join(g for g, _t in pairs if g != "\n")))
        prev_glyph, prev_tr = "", ""
        for g, t in pairs:
            if g == "\n":
                prev_glyph, prev_tr = "", ""
                continue
            if t.isdigit() and g and all(parse_int(c) for c in g):
                int_tokens.append((g, int(t)))
                if (prev_glyph and 2 <= len(prev_glyph) <= 4
                        and all(SIGN_LO <= ord(c) <= SIGN_HI for c in prev_glyph)
                        and LACUNA not in prev_glyph
                        and "-" in prev_tr and prev_tr.upper() == prev_tr
                        and "*" not in prev_tr and "[" not in prev_tr
                        and LACUNA not in prev_tr
                        and prev_tr not in OPERATOR_WORDS):
                    pn_counter[prev_glyph] += 1
                    pn_translit[prev_glyph] = prev_tr
            if t == "¹⁄₂":          # superscript 1/2
                half_glyph_counts[g] += 1
            if t == "KU-RO":
                kuro_glyphs[g] += 1
            if t in ("VIN", "GRA", "OLE", "FIC") and len(g) == 1:
                commodity_glyphs.setdefault(t, Counter())[g] += 1
            if all(SIGN_LO <= ord(c) <= SIGN_HI for c in g) and g:
                word_set.add(g)
            prev_glyph, prev_tr = g, t

    # ---- verify the renderer against the corpus ----------------------------
    # Gate: every attested numeral glyph string must PARSE (additive Unicode
    # arithmetic), and parse(render(v)) == v for all values we will emit.
    # Three corpus tokens are known edition-internal conflicts where the
    # transliteration stream disagrees with the edition's own glyph stream
    # (HT107 84/86, HT127b 291/292, TY2 82/84); they are reported, tolerated,
    # and irrelevant to synthesis, which renders from values directly.
    ok, unparseable = 0, 0
    edition_conflicts: list[tuple[str, int, int]] = []
    for g, v in int_tokens:
        pv = parse_int(g)
        if pv is None:
            unparseable += 1
        elif pv == v:
            ok += 1
        else:
            edition_conflicts.append((g, v, pv))
    assert unparseable == 0, f"{unparseable} attested numeral tokens do not parse"
    assert len(edition_conflicts) <= 3, f"unexpected new stream conflicts: {edition_conflicts}"
    for v in range(1, 1000):
        assert parse_int(render_int(v)) == v

    half = half_glyph_counts.most_common(1)[0][0]
    kuro = kuro_glyphs.most_common(1)[0][0]
    assert len(half) == 1 and SIGN_LO <= ord(half) <= SIGN_HI
    commodities = {k: c.most_common(1)[0][0] for k, c in sorted(commodity_glyphs.items())}

    attested_pns = [g for g, _n in pn_counter.most_common(60)]
    rng.shuffle(attested_pns)

    # invented names: recombine syllabograms drawn ONLY from attested roster
    # names — this keeps notation signs (fractions, the lacuna placeholder,
    # logograms) out of the pool by construction.
    for g in pn_counter:
        for ch in g:
            syllable_pool[ch] += pn_counter[g]
    syllables = [s for s, _n in syllable_pool.most_common(40)]
    invented_pns: list[str] = []
    while len(invented_pns) < 30:
        w = "".join(rng.choice(syllables) for _ in range(rng.choice((2, 3, 3, 4))))
        if w not in word_set and w not in invented_pns:
            invented_pns.append(w)

    corpus_concat = [(n, t) for n, t in doc_texts]

    def line_is_novel(line: str) -> bool:
        return not any(line in t for _n, t in corpus_concat)

    # ---- compose 12 tablets ------------------------------------------------
    plan = (["CLOSED"] * 5 + ["BROKEN"] * 5 + ["HIDDEN"] * 2)
    rng.shuffle(plan)
    com_names = list(commodities)

    def render_qty(q: Fraction) -> str:
        whole, r = divmod(q.numerator, q.denominator)
        s = render_int(whole) if whole else ""
        if r:
            s += half
        return s

    tablets = []
    ai = ii = 0
    for t_index, ttype in enumerate(plan, start=1):
        use_invented = t_index % 2 == 0
        n_entries = rng.randint(4, 7)
        with_half = rng.random() < 0.4
        entries = []
        for _ in range(n_entries):
            if use_invented:
                pn = invented_pns[ii % len(invented_pns)]; ii += 1
            else:
                pn = attested_pns[ai % len(attested_pns)]; ai += 1
            q = Fraction(rng.randint(2, 60))
            if with_half and rng.random() < 0.5:
                q += Fraction(1, 2)
            line = pn + render_qty(q)
            tries = 0
            while not line_is_novel(line):
                q += 1
                line = pn + render_qty(q)
                tries += 1
                assert tries < 50
            entries.append((pn, q, line))
        total = sum(q for _p, q, _l in entries)
        stated = total
        delta = 0
        if ttype == "BROKEN":
            delta = rng.choice((-10, -3, -2, -1, 1, 2, 3, 10))
            stated = total + delta
            if stated <= 0:
                delta = abs(delta); stated = total + delta
        com = commodities[rng.choice(com_names)]
        while True:
            header_pn = (invented_pns[ii % len(invented_pns)] if use_invented
                         else attested_pns[ai % len(attested_pns)])
            ii, ai = ii + use_invented, ai + (not use_invented)
            header = f"{header_pn}{DIVIDER}{com}{DIVIDER}"
            if line_is_novel(header):
                break
        if ttype == "HIDDEN":
            total_line = kuro + LACUNA
        else:
            total_line = kuro + render_qty(stated)
            tries = 0
            while not line_is_novel(total_line):
                stated += 1; delta += 1
                total_line = kuro + render_qty(stated)
                tries += 1
                assert tries < 50
                if ttype == "CLOSED":               # keep CLOSED closed
                    p_last, q_last, _ = entries[-1]
                    q_new = q_last + 1
                    new_line = p_last + render_qty(q_new)
                    assert line_is_novel(new_line)
                    entries[-1] = (p_last, q_new, new_line)
                    total += 1
        tablets.append({
            "index": t_index, "type": ttype, "invented": use_invented,
            "header": header, "entries": entries, "sum": total,
            "stated": stated if ttype != "HIDDEN" else None, "delta": delta,
            "commodity": com, "total_line": total_line,
        })

    # independent closure re-check
    for t in tablets:
        s = sum(q for _p, q, _l in t["entries"])
        assert s == t["sum"]
        if t["type"] == "CLOSED":
            assert t["stated"] == s
        if t["type"] == "BROKEN":
            assert t["stated"] != s and t["delta"] != 0

    # ---- emit --------------------------------------------------------------
    def fmt_q(q: Fraction) -> str:
        whole, r = divmod(q.numerator, q.denominator)
        return f"{whole}½" if r else str(whole)

    stim, key = [], [
        "# SYNTHETIC TABLETS — grading key. Modern fabrications; never corpus data.",
        "",
        f"Generator: `build_synthetic_tables.py`, seed {SEED}. Renderer verified",
        f"against {ok} attested numeral tokens ({len(edition_conflicts)} known",
        "edition-internal stream conflicts tolerated: HT107, HT127b, TY2). Every",
        "entry and total line verified absent from all 1,721 public records.",
        "Fraction used: J = ½ only. KU-RO and commodity glyphs are the attested ones.",
        "",
    ]
    tr = {g: t for g, t in pn_translit.items()}
    for t in tablets:
        stim.append(f"{t['index']:02d}.")
        stim.append(t["header"])
        for _p, _q, line in t["entries"]:
            stim.append(line)
        stim.append(t["total_line"])
        stim.append("")

        names = "invented (corpus-absent)" if t["invented"] else "attested (recombined)"
        key.append(f"## {t['index']:02d} — {t['type']}  ·  names {names}  ·  commodity {t['commodity']}")
        key.append("")
        for p, q, _l in t["entries"]:
            label = tr.get(p, "‹invented›")
            key.append(f"- {p}  ({label})  =  {fmt_q(q)}")
        key.append(f"- **entry sum = {fmt_q(t['sum'])}**")
        if t["type"] == "HIDDEN":
            key.append("- stated total: ⟦lacuna⟧ — the reader must supply "
                       f"**{fmt_q(t['sum'])}**")
        else:
            key.append(f"- stated KU-RO = {fmt_q(t['stated'])}"
                       + ("  → **CLOSES**" if t["type"] == "CLOSED"
                          else f"  → **BROKEN (Δ = {t['delta']:+d})**"))
        key.append("")

    OUT_STIM.write_text("\n".join(stim).rstrip() + "\n", encoding="utf-8")
    OUT_KEY.write_text("\n".join(key).rstrip() + "\n", encoding="utf-8")
    print(f"renderer verified on {ok} attested numeral tokens "
          f"({len(edition_conflicts)} known edition-internal stream conflicts tolerated)")
    print(f"tablets: {len(tablets)}  (5 CLOSED / 5 BROKEN / 2 HIDDEN)")
    print(f"wrote {OUT_STIM.relative_to(REPO)}")
    print(f"wrote {OUT_KEY.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
