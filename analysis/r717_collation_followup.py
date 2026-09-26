"""
R717 -- COLLATION FOLLOW-UP: WHAT R715 LEFT OPEN, AND ONE MORE WHOLE-CORPUS CHECK (post hoc)
===========================================================================================

Why. R715 left three items open, and its numeral check raised a question it did not ask of the signs.
- TY 2's misread numeral: its record has no GORILA page pointer.
- KH 8's erased entry: checked on Younger only.
- PK Zg 22's doubled word: checked on Younger only.
- The glyph check: R715 compared every numeral with its own glyphs and found 5 errors. Is the syllabic layer clean
  too? R709 compared only '*NNN' labels with their glyphs.
- The reader's two-view numeral flags: are they worth checking one by one, now that the erasure class is covered
  exhaustively?

Findings.
  1. TY 2 is in GORILA I 325. The entry on .3-4 is printed 84, the value its glyphs encode; the baseline reads 82. It
     joins R715's misread numerals, and R710's step E applies it (13 corrections in 11 records).
  2. KH 8: GORILA III 33 prints '.2 ]-TA 2 CYP+D J [[FIC J]][', the fig sign as on .4. The erased entry is confirmed
     by the edition.
  3. PK Zg 22 is not in GORILA I-IV (the graffiti section of IV runs KN, KY, SI, TY); the later Palaikastro finds are
     published outside GORILA. Its correction stays on Younger's transcription.
  4. Syllabic labels against their glyphs (mechanical; re-derived below):
     - no disagreement among 5,683 signs in 1,550 records, and no glyph carries two competing labels;
     - the 38 tokens whose sign count differs from their glyph count are notation: the vessel signs *4NN-VS are one
       Unicode sign written as two labels, the *8NN signs have no Unicode code point, *903 is the Aegean check mark;
     - one record has glyphs and no transliteration (KN Zg 57b, a preliminary publication).
     The text's errors were in the numerals and the erasures, both now checked corpus-wide.
  5. The reader's numeral flags, sampled. Nine flags in eight documents were checked against GORILA's printed numbers
     (NUMERAL_FLAG_SAMPLE). The corpus agrees with the edition every time. Two flags are explained by GORILA's own
     apparatus: HT 85a's "seventh unit" is an accidental fingernail mark, and HT 89's VIN 6 may be written over an
     original 3 or 4. Outside the erasure class the reader's numeral flags are its own miscounts, and they are not
     worth a full pass.

Claim ceiling. Bookkeeping of a collation. No reading, value, name or affiliation. GORILA (© École française
d'Athènes) is cited by page and its readings given in words; nothing of it is committed. Standard library only;
deterministic.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
OUT_DIR = ROOT / "reports" / "r717"
OUT_JSON = OUT_DIR / "collation_followup.json"
OUT_RESULTS = ROOT / "analysis" / "r717_collation_followup_results.txt"
WITNESSES = {"GORILA I": "89a38b7174893b47cf250d89f9b10bab556170d367653c44389dc6966c9b01e4",
             "GORILA III": "b64919651686168e38e0f86bb2c0db9535a8aad093d20e7adc0190d262757bae",
             "GORILA IV": "28f5e2fb42492e2b4fc043cb891470bf24e468c6c6df64bbe8e66115108b9ece"}
SIGN = re.compile(r"^(?:[A-Z]+[₂₃]?|\*\d+[A-Z]?)$")

# the reader's two-view numeral flags checked against the printed numbers (reports/r715/collation_flags.tsv)
NUMERAL_FLAG_SAMPLE = [
    {"record": "HT119", "flag": "units of *327 34 read as 5", "gorila": "GORILA I 203: *327 34", "corpus": "34",
     "verdict": "corpus = edition"},
    {"record": "HT119", "flag": "KU-PA3-NA-TU 7 read as 8", "gorila": "GORILA I 203: KU-PA3-NA-TU 7", "corpus": "7",
     "verdict": "corpus = edition"},
    {"record": "MA2c", "flag": "JA-MA-U-TI 6 read as 9", "gorila": "GORILA I 271: JA-MA-U-TI 6", "corpus": "6",
     "verdict": "corpus = edition"},
    {"record": "HT85a", "flag": "units of KU-RO 66 read as 7", "gorila": "GORILA I 131: KU-RO ]66; the apparatus calls "
     "the apparent seventh unit an accidental fingernail mark", "corpus": "66", "verdict": "corpus = edition"},
    {"record": "ZA12a", "flag": "tens of RU 28 read as 10", "gorila": "GORILA III 177: RU 28", "corpus": "28",
     "verdict": "corpus = edition"},
    {"record": "ZA6a", "flag": "units of *171 19 read as 8", "gorila": "GORILA III 157: *305-WA-NA *171 19",
     "corpus": "19", "verdict": "corpus = edition"},
    {"record": "HT15", "flag": "hundreds of 570 read as 400", "gorila": "GORILA I 31: 570 (five hundreds circles)",
     "corpus": "570", "verdict": "corpus = edition"},
    {"record": "HT129", "flag": "OLE+KI 6 read as 5", "gorila": "GORILA I 223: ]OLE+KI 6", "corpus": "6",
     "verdict": "corpus = edition"},
    {"record": "HT89", "flag": "VIN 6 read as 4", "gorila": "GORILA I 141: VIN 6[ ]; the apparatus allows an original "
     "3 or 4 under the numeral", "corpus": "6", "verdict": "corpus = edition"},
]
OPEN_ITEMS = {
    "TY2": {"status": "confirmed and applied", "gorila": "GORILA I 325 (.3-4): 84", "baseline": "82",
            "applied_by": "R715 NUMERAL_MISREAD, R710 step E"},
    "KH8": {"status": "confirmed", "gorila": "GORILA III 33 (.2): [[FIC J]]", "applied_by": "R715 ERASED_LIVE (R716)"},
    "PKZg22": {"status": "not in GORILA; stays on Younger", "gorila": "absent from GORILA I-IV",
               "applied_by": "R715 ERASED_LIVE (R716)"},
}

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def is_la(c: str) -> bool:
    return unicodedata.name(c, "").startswith("LINEAR A SIGN")


def sign_glyph_check(base: dict) -> dict:
    """Every syllabic label against its glyph: the glyph -> label mapping read from the corpus itself."""
    pairs, count_differs, out_of_step, other = [], [], [], 0
    for rid in sorted(base):
        tw, gw = base[rid].get("transliteratedWords") or [], base[rid].get("words") or []
        if len(tw) != len(gw):
            out_of_step.append(rid)
            continue
        for i, (t, g) in enumerate(zip(tw, gw)):
            if "-" not in t and not SIGN.match(t):
                continue
            labels = t.split("-")
            if not all(SIGN.match(x) for x in labels):
                other += 1
                continue
            chars = [c for c in g if is_la(c)]
            if len(chars) != len(labels):
                count_differs.append((rid, i, t))
                continue
            pairs += [(rid, i, lab, c) for lab, c in zip(labels, chars)]
    by_glyph = defaultdict(Counter)
    for _, _, lab, c in pairs:
        by_glyph[c][lab] += 1
    usual = {c: cnt.most_common(1)[0] for c, cnt in by_glyph.items()}
    mism = [(rid, i, lab, c) for rid, i, lab, c in pairs if lab != usual[c][0]]
    ambiguous = [c for c, cnt in by_glyph.items() if len(cnt) > 1]
    notation = [x for x in count_differs if re.search(r"\*4\d\d-VS|\*8\d\d|\*903", x[2])]
    return {"signs": len(pairs), "records": len({p[0] for p in pairs}), "glyphs": len(usual),
            "disagreements": [[r, i, lab, unicodedata.name(c)] for r, i, lab, c in mism],
            "glyphs_with_two_labels": len(ambiguous), "count_differs": len(count_differs),
            "count_differs_notation": len(notation), "count_differs_other": [list(x) for x in count_differs
                                                                             if x not in notation],
            "out_of_step": out_of_step, "tokens_with_non_sign_parts": other}


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    cur = json.loads(CURRENT.read_text(encoding="utf-8"))
    r715 = _load("r715_for_r717", "analysis/r715_reader_collation_errata.py")
    w("=" * 78)
    w("R717 -- COLLATION FOLLOW-UP (post hoc)")
    w("=" * 78)
    w()
    ty2 = r715.NUMERAL_MISREAD["TY2"]
    assert r715.glyph_value(base["TY2"]["words"][ty2["index"]]) == int(ty2["edition"]) == 84
    assert "84" in cur["TY2"]["transliteratedWords"] and "82" not in cur["TY2"]["transliteratedWords"]
    w("OPEN ITEMS")
    for rid, s in OPEN_ITEMS.items():
        w(f"  {rid:<7} {s['status']:<32} {s['gorila']}")
    w()
    chk = sign_glyph_check(base)
    w(f"SIGNS    {chk['signs']} syllabic labels in {chk['records']} records against their glyphs ({chk['glyphs']} "
      f"distinct): {len(chk['disagreements'])} disagreements; glyphs with two labels: {chk['glyphs_with_two_labels']}")
    w(f"         sign count differs from glyph count in {chk['count_differs']} tokens, all notation "
      f"({chk['count_differs_notation']}: *4NN-VS, *8NN, *903); records out of step: {', '.join(chk['out_of_step'])}")
    w()
    w(f"READER'S NUMERAL FLAGS, SAMPLED: {len(NUMERAL_FLAG_SAMPLE)} flags in "
      f"{len({s['record'] for s in NUMERAL_FLAG_SAMPLE})} documents; corpus = edition in "
      f"{sum(s['verdict'] == 'corpus = edition' for s in NUMERAL_FLAG_SAMPLE)}")
    for s in NUMERAL_FLAG_SAMPLE:
        w(f"  {s['record']:<6} {s['flag']:<34} {s['gorila']}")
    result = {"round": "r717", "post_hoc": True, "open_items": OPEN_ITEMS, "sign_glyph_check": chk,
              "numeral_flag_sample": NUMERAL_FLAG_SAMPLE, "witnesses_sha256": WITNESSES,
              "input_sha256": {"baseline": hashlib.sha256(BASELINE.read_bytes()).hexdigest()}}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
