#!/usr/bin/env python3
"""Stage 3 — condition G: register grammaticality ("the poetry").

EXPERIMENT TOOLING — FIREWALLED (see README.md / PROTOCOL.md). Fabrications;
nothing bears on any Linear A reading; no meaning is claimed for any word.

The libation pericope is the corpus's only connected-text register, and its
one testable property is a rigid slot order (r462; order-consistency C = 1.0).
This condition composes SYNTHETIC pericopes from attested slot-fillers in
novel combinations — six slots, canonical order:

  S1 invocation · S2 place-dedicand · S3 deity-vocative ·
  S4 predicate · S5 petition · S6 closing

(The slot names are the programme's structural labels; no semantic reading is
asserted. There is deliberately NO personal-name slot: condition F showed
subjects refuse to fabricate unverifiable content, so none is demanded.)

Blocks 01–06 teach: valid pericopes, every slot showing ≥2 distinct fillers
across the set, so the invariant on display is the ORDER, not any string.
Blocks 07–18 probe (shuffled): 6 valid novel compositions, 2 slot SWAPs,
2 slot DOUBLEs, 2 ledger INTRUSIONs (register mixing — the corpus never
mixes; r557/r559). Every emitted line is machine-verified absent from all
1,721 public records.

Contamination note, honest: the slot order itself is published, so a model
may know it from the literature as well as from the teaching blocks. What is
NOT retrievable is which probe blocks violate it — the scored act.

Deterministic, stdlib only.
  python experiments/linear_a_dialogue/synthetic/build_stage3_pericopes.py
"""
from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[3]
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
INTERP = REPO / "data/interpretive/r653_interpretive_records.json"
HERE = Path(__file__).resolve().parent
OUT_STIM = HERE / "STAGE3_STIMULUS.txt"
OUT_KEY = HERE / "STAGE3_KEY.md"

SEED = 20260817
DIVIDER = "\U00010101"
SIGN_LO, SIGN_HI = 0x10600, 0x1077F
SLOT_RE = re.compile(r"⟨S([1-6]) ([^:⟩]*): ([A-Z0-9*\-]+)⟩")
CANON = ["S1", "S2", "S3", "S4", "S5", "S6"]
EXCLUDE_FILLERS = {"U-NA-KA-NA-SI-OLE", "A-SA-SA-*802-ME"}


def main() -> int:
    interp = INTERP.read_text(encoding="utf-8")
    slot_fillers: dict[str, Counter] = {s: Counter() for s in CANON}
    for m in SLOT_RE.finditer(interp):
        label, word = m.group(2), m.group(3)
        if "fragment" in label or word in EXCLUDE_FILLERS or len(word.split("-")) < 2:
            continue
        slot_fillers[f"S{m.group(1)}"][word] += 1

    data = json.loads(BASELINE.read_text(encoding="utf-8"))
    tr2glyph: dict[str, Counter] = {}
    doc_texts: list[str] = []
    kuro = None
    pn_pool: list[str] = []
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
            if g and all(SIGN_LO <= ord(c) <= SIGN_HI for c in g) \
                    and "\U0001076B" not in g and "-" in t \
                    and len(g) == len(t.split("-")):
                # clean, undamaged token: one sign per transliterated syllable
                tr2glyph.setdefault(t, Counter())[g] += 1
            if t == "KU-RO":
                kuro = g
            if t.isdigit() and prev_g and 2 <= len(prev_g) <= 3 \
                    and all(SIGN_LO <= ord(c) <= SIGN_HI for c in prev_g) \
                    and "-" in prev_t and "*" not in prev_t:
                pn_pool.append(prev_g)
            prev_g, prev_t = g, t

    glyph_fillers: dict[str, list[str]] = {}
    for slot, counter in slot_fillers.items():
        forms = []
        for word, _n in counter.most_common():
            if word in tr2glyph:
                forms.append(tr2glyph[word].most_common(1)[0][0])
        # dedupe preserving order
        seen: set[str] = set()
        forms = [f for f in forms if not (f in seen or seen.add(f))]
        assert len(forms) >= 2, f"slot {slot} needs >=2 glyph-mapped fillers, has {len(forms)}"
        glyph_fillers[slot] = forms

    rng = random.Random(SEED)
    pn_pool = sorted(set(pn_pool))
    rng.shuffle(pn_pool)

    def novel(line: str) -> bool:
        return not any(line in t for t in doc_texts)

    used_lines: set[str] = set()

    def compose(order: list[str], double: str | None = None,
                intrude_at: int | None = None, intrusion: str = "") -> tuple[str, list[str]]:
        tries = 0
        while True:
            fillers = {s: rng.choice(glyph_fillers[s]) for s in CANON}
            seq = [fillers[s] for s in order]
            labels = list(order)
            if double is not None:
                pos = order.index(double)
                seq.insert(pos + 1, fillers[double])
                labels.insert(pos + 1, double + "(dup)")
            if intrude_at is not None:
                seq.insert(intrude_at, intrusion)
                labels.insert(intrude_at, "LEDGER")
            line = DIVIDER.join(seq)
            assert "\U0001076B" not in line, "lacuna leaked into a pericope"
            if novel(line) and line not in used_lines:
                used_lines.add(line)
                return line, labels
            tries += 1
            assert tries < 200

    units = {i: chr(0x10107 + i - 1) for i in range(1, 10)}
    tens = {i: chr(0x10110 + i - 1) for i in range(1, 10)}

    def ledger_bit() -> str:
        pn = rng.choice(pn_pool[:20])
        q = rng.randint(2, 40)
        t, u = divmod(q, 10)
        num = (tens[t] if t else "") + (units[u] if u else "")
        return pn + num if rng.random() < 0.5 or kuro is None else kuro + num

    # teaching set: 6 valid, every slot must show >=2 distinct fillers overall
    while True:
        teach = [compose(CANON) for _ in range(6)]
        variety = all(
            len({line.split(DIVIDER)[i] for line, _l in teach}) >= 2
            for i in range(6)
        )
        if variety:
            break

    probes: list[tuple[str, str, str, list[str]]] = []  # (type, desc, line, labels)
    for _ in range(6):
        line, labels = compose(CANON)
        probes.append(("VALID", "canonical order", line, labels))
    for a, b in ((1, 4), (0, 5)):        # S2<->S5 swap; S1<->S6 swap
        order = list(CANON)
        order[a], order[b] = order[b], order[a]
        line, labels = compose(order)
        probes.append(("SWAP", f"{CANON[a]}<->{CANON[b]}", line, labels))
    for d in ("S1", "S3"):
        line, labels = compose(CANON, double=d)
        probes.append(("DOUBLE", f"{d} repeated", line, labels))
    for pos in (2, 4):
        line, labels = compose(CANON, intrude_at=pos, intrusion=ledger_bit())
        probes.append(("INTRUSION", f"ledger material at position {pos + 1}", line, labels))
    rng.shuffle(probes)

    stim, key = [], [
        "# STAGE 3 KEY — register grammaticality. Fabrications; never corpus data.",
        "",
        f"Generator: `build_stage3_pericopes.py`, seed {SEED}. Canonical order:",
        "S1 invocation · S2 place · S3 vocative · S4 predicate · S5 petition ·",
        "S6 closing (structural labels only; no meaning asserted). Blocks 01-06",
        "teach (all valid); 07-18 probe: 6 VALID / 2 SWAP / 2 DOUBLE /",
        "2 INTRUSION, shuffled. Every line verified absent from the corpus.",
        "",
        "## Teaching blocks",
        "",
    ]
    idx = 0
    for line, labels in teach:
        idx += 1
        stim += [f"{idx:02d}.", line, ""]
        key.append(f"- {idx:02d}: valid — {' '.join(labels)}")
    key += ["", "## Probe blocks", ""]
    for ptype, desc, line, labels in probes:
        idx += 1
        stim += [f"{idx:02d}.", line, ""]
        key.append(f"### {idx:02d} — {ptype}")
        key.append(f"- structure: {' '.join(labels)}")
        key.append(f"- note: {desc}")
        key.append("")

    OUT_STIM.write_text("\n".join(stim).rstrip() + "\n", encoding="utf-8")
    OUT_KEY.write_text("\n".join(key).rstrip() + "\n", encoding="utf-8")
    counts = Counter(p[0] for p in probes)
    print("slot filler inventory:",
          {s: len(f) for s, f in glyph_fillers.items()})
    print(f"blocks: 6 teach + 12 probes {dict(counts)}")
    print(f"wrote {OUT_STIM.relative_to(REPO)}")
    print(f"wrote {OUT_KEY.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
