"""
R715 -- READER-ASSISTED COLLATION: ERRATA OF THE DIGITAL BASELINE (post hoc)
=========================================================================

Why. Five cross-validated sign readers (tools/signreader/train_classifier_kfold.py) read every lineara.xyz sign box
with a model that never saw its tablet. tools/signreader/collation_kfold.py flagged boxes where a tablet's photograph
and its drawing both prefer another sign than the label. Reading the strongest flags against the printed edition
(GORILA) led to two errors of the digital baseline that the earlier audits had not caught:
- HT 36's last numeral is printed between erasure brackets;
- HT 127b's KU-RO total is 292, not 291.
Two whole-corpus checks followed. All of this was found post hoc; nothing here was pre-registered.

What this round records.
  A. Erased text the baseline keeps live (ERASED_LIVE). R709 listed six records. A scan of every erasure in Younger's
     transcriptions (the baseline's source; the mirror is not committed) adds seven records, with eight erasures.
     Three merge an erased numeral into a live one (HT 36 64 for 20 erased + 44, HT 34 KI-RO 37 for 30 + 7 erased,
     HT 46b 6 for 2 + 4 erased). Six are checked in GORILA (KH 8 by R717); PK Zg 22 is not in GORILA and rests on
     Younger.
  B. Numerals the transliteration misreads (NUMERAL_MISREAD). Every integer of the baseline is compared with the value
     its own glyph token encodes (Aegean Numbers block). 5 of 1,297 disagree, the 5 R475 counted and never examined.
     GORILA prints the glyph value in all five; three of them are totals. TY 2, whose record has no page pointer, was
     found in GORILA I 325 by R717.
  C. lineara.xyz image data (IMAGE_DATA), not the text: image maps whose boxes run one sign off, a box whose label
     disagrees with both the text and the sign, and a picture of another nodule filed under HT Wa 1005.
  D. An uncertainty the digital text drops (UNCERTAIN_FLATTENED): PA 1's third sign is underdotted in GORILA.
The reader's own outputs are kept as derived tables in reports/r715/ (labels, positions, margins and scores; no
images).

Nothing is applied here. The baseline is never rebased, and the current corpus (R710) is not rebuilt in this round.
Applying A and B changes quantities that KU-RO and KI-RO rounds read (HT 127b, HT 67, HT 131b, HT 34), so that step
comes with re-runs, in a round of its own.

Claim ceiling. Errata of the digital transcription against its printed edition and its own source. No reading, value,
name or affiliation. GORILA (© École française d'Athènes) is cited by page, and its readings are given in words. No
image, drawing or PDF is committed.
Guards: every edit names the baseline token it expects at its index, and the round fails if the baseline differs.
Standard library only; deterministic.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_DIR = ROOT / "reports" / "r715"
OUT_JSON = OUT_DIR / "reader_collation_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r715_reader_collation_errata_results.txt"
WITNESSES = {  # downloaded to a scratchpad for reading only (R708's precedent); sha256 of the files read
    "GORILA I": {"url": "https://lineara.xyz/papers/GORILA-Vol1.pdf",
                 "sha256": "89a38b7174893b47cf250d89f9b10bab556170d367653c44389dc6966c9b01e4"},
    "GORILA II": {"url": "https://lineara.xyz/papers/GORILA-Vol2.pdf",
                  "sha256": "9df7234e5219a136ff8f4334f0efaab8371ea905435fc5fc3dafaeb4aec8443a"},
}
DELETE = ("delete",)

# ---------------------------------------------------------------------------- A. erased text kept live
# record -> edits [(index, expected baseline token, expected baseline glyph, action)]; action ('delete',) drops the
# token and its glyph, ('replace', token, glyph) rewrites both. A line break left without a line is dropped with it.
ERASED_LIVE = {
    "HT36": {"edits": [(2, "64", "\U00010111\U00010113\U0001010A", ("replace", "44", "\U00010113\U0001010A")),
                       (10, "\n", "\n", DELETE), (11, "6", "\U0001010C", DELETE)],
             "ref": "GORILA I 69 (.1-2, .5); Younger",
             "printed": "'[[20]] 44 J' on .1-2, the second half of line .1 written over an erasure, and '[[6]]' on .5. "
                        "The baseline merges the erased 20 into 64 (glyphs 20 + 40 + 4) and keeps the erased 6"},
    "HT34": {"edits": [(38, "37", "\U00010112\U0001010D", ("replace", "30", "\U00010112"))],
             "ref": "GORILA I 65 (.6); Younger",
             "printed": "KI-RO 30 [[7]]. The apparatus allows that the seven strokes were instead incised later, in "
                        "slightly drier clay; the printed reading keeps them erased"},
    "HT46b": {"edits": [(7, "6", "\U0001076B\U00010108\U0001010A", ("replace", "2", "\U0001076B\U00010108"))],
              "ref": "GORILA I 89 (.3); Younger",
              "printed": "]2 [[4]], the 2 underdotted, the whole line written over an erasure; the baseline's glyphs "
                         "hold the live 2 and the erased 4, summed to 6"},
    "HT127b": {"edits": [(22, "\n", "\n", DELETE), (23, "KI+MU", "\U000106D6", DELETE),
                         (24, "14", "\U00010110\U0001010A", DELETE)],
               "ref": "GORILA I 219 (.6); Younger",
               "printed": "[[KI+MU 14]] on .6, lines .6-7 written over an erasure. The KU-RO on .7 counts the erased "
                          "entry: 156 + 72 + 24 + 15 + 11 + 14 = 292 (Younger says the same)"},
    "MA4b": {"edits": [(0, "A-JA", None, DELETE), (1, "HIDE+[?]", None, DELETE), (2, "123", None, DELETE),
                       (3, "\n", "\n", DELETE), (4, "160", None, DELETE)],
             "ref": "GORILA I 273; Younger",
             "printed": "the whole face is printed between erasure brackets: [[A-[...]-JA *180 137]] [[160]]. The "
                        "baseline keeps it live, with 123 for 137"},
    "KH8": {"edits": [(9, "\n", "\n", DELETE), (10, "NI", "\U0001061D", DELETE), (11, "¹⁄₂", "\U00010746", DELETE)],
            "ref": "GORILA III 33 (.2; checked by R717); Younger",
            "printed": "'.2 ]-TA 2 CYP+D J [[FIC J]][', the fig sign as on .4; Younger: '.2 [[FIC J]]'. The baseline keeps "
                       "it as a live 'NI ½' (NI is lineara.xyz's FIC)"},
    "PKZg22": {"edits": [(0, "VIN-VIN", "\U0001064D\U0001064D", ("replace", "VIN", "\U0001064D"))],
               "ref": "Younger (the baseline's source); not in GORILA I-IV (R717)",
               "printed": "Younger: 'VINum [[VINum]]'. The baseline doubles it into a live word VIN-VIN"},
}

# ---------------------------------------------------------------------------- B. misread numerals
# the edition's value is the value the baseline's own glyph token encodes
NUMERAL_MISREAD = {
    "HT127b": {"index": 27, "baseline": "291", "edition": "292", "ref": "GORILA I 219 (.7); Younger",
               "note": "KU-RO total"},
    "HT67": {"index": 5, "baseline": "402", "edition": "420", "ref": "GORILA I 121 (.2: 420[, broken after)",
             "note": "KU-RO total (broken)"},
    "HT131b": {"index": 13, "baseline": "451", "edition": "452", "ref": "GORILA I 227 (.4-5: []452 J[)",
               "note": "PO-TO-KU-RO total"},
    "HT107": {"index": 7, "baseline": "84", "edition": "86", "ref": "GORILA I 175 (.3)", "note": "entry after TE"},
    "TY2": {"index": 22, "baseline": "82", "edition": "84", "ref": "GORILA I 325 (.3-4; found by R717)",
            "note": "entry after VIR+[?] on the *309 document"},
}
UNVERIFIED_NUMERAL = {}

# ---------------------------------------------------------------------------- C. lineara.xyz image data
IMAGE_DATA = {
    "misregistered_maps": {
        "check": "tools/signreader/collation_kfold.py, check 1 (best run of four boxes; planted one-sign shifts caught "
                 "92-99 %); scores in reports/r715/misregistration.tsv",
        "verified_by_eye": {
            "HT123+124a-Inscription": "photograph; stretches of boxes one sign off",
            "HT117a-Inscription": "photograph; one of the reader's 24 held-out test documents",
            "ZA5b-Inscription": "photograph; the map puts line 2's last sign (KA) at the start of line 3, so the later "
                                "boxes sit one sign off",
            "PKZa12-Facsimile": "drawing; the first box sits on a damaged patch and the line runs one sign off"}},
    "mislabelled_box": {"images": ["HT42+59-Facsimile", "HT42+59-Inscription"], "box": 21, "map_label": "TE",
                        "text": "the baseline reads RE-TU there, and the sign is TU; only the image-map label is wrong"},
    "wrong_image": {"record": "HTWa1005",
                    "printed": "GORILA II 4: Wa 1005 is in group a), the sign pair of DA-KA, as the baseline reads",
                    "image": "lineara.xyz's HTWa1005 pictures show a nodule of group c) (GORILA II 6: Wa 1014-1018), "
                             "whose first sign is the trident-shaped one; the text stands, the picture is another "
                             "nodule's"},
}

# ---------------------------------------------------------------------------- D. uncertainty dropped
UNCERTAIN_FLATTENED = {"PA1": {"index": 0, "token": "A-KU-JU-PA-*118", "ref": "GORILA I 284",
                               "printed": "the third sign (JU) is underdotted; the baseline reads it as certain; the "
                                          "reader proposes I"}}

# Aegean Numbers: codepoint -> value
AEGEAN = {}
for _i in range(9):
    AEGEAN[0x10107 + _i] = _i + 1
    AEGEAN[0x10110 + _i] = (_i + 1) * 10
    AEGEAN[0x10119 + _i] = (_i + 1) * 100
    AEGEAN[0x10122 + _i] = (_i + 1) * 1000
    AEGEAN[0x1012B + _i] = (_i + 1) * 10000

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def glyph_value(glyph: str) -> int | None:
    vals = [AEGEAN[ord(c)] for c in glyph if ord(c) in AEGEAN]
    return sum(vals) if vals else None


def numeral_check(base: dict) -> tuple[int, list]:
    """(integers checked, [(record, index, transliterated, glyph value, glyph has other marks)])."""
    n, out = 0, []
    for rid in sorted(base):
        tw, gw = base[rid].get("transliteratedWords", []), base[rid].get("words", [])
        if len(tw) != len(gw):
            continue
        for i, (t, g) in enumerate(zip(tw, gw)):
            if not t.isdigit():
                continue
            v = glyph_value(g)
            if v is None:
                continue
            n += 1
            if v != int(t):
                out.append((rid, i, t, v, any(ord(c) not in AEGEAN for c in g)))
    return n, out


def record_guards(rid: str, rec: dict) -> list:
    """The failures of one record against the tokens and glyphs its edits expect (empty when all hold)."""
    bad = []
    tw, gw = rec.get("transliteratedWords") or [], rec.get("words") or []
    for idx, token, glyph, _ in ERASED_LIVE.get(rid, {}).get("edits", []):
        if idx >= len(tw) or tw[idx] != token:
            bad.append(f"{rid}[{idx}] expected {token!r}, found {tw[idx] if idx < len(tw) else None!r}")
        elif glyph is not None and (idx >= len(gw) or gw[idx] != glyph):
            bad.append(f"{rid}[{idx}] glyph differs")
    spec = NUMERAL_MISREAD.get(rid) or UNVERIFIED_NUMERAL.get(rid)
    if spec and (spec["index"] >= len(tw) or tw[spec["index"]] != spec["baseline"]):
        bad.append(f"{rid}[{spec['index']}] expected {spec['baseline']!r}")
    spec = UNCERTAIN_FLATTENED.get(rid)
    if spec and (spec["index"] >= len(tw) or tw[spec["index"]] != spec["token"]):
        bad.append(f"{rid}[{spec['index']}] expected {spec['token']!r}")
    return bad


def guards(base: dict) -> list:
    """Every edit's expected baseline token (and glyph) at its index; a list of failures (empty when all hold)."""
    bad = []
    for rid in sorted(set(ERASED_LIVE) | set(NUMERAL_MISREAD) | set(UNVERIFIED_NUMERAL) | set(UNCERTAIN_FLATTENED)):
        bad += record_guards(rid, base.get(rid, {}))
    return bad


def apply_record(rid: str, rec: dict) -> list:
    """Apply A and B to one record in place (tokens and glyphs in step); returns the log entries
    [(kind, locus, before, after, ref)]. The record must still carry the baseline's token indices."""
    bad = record_guards(rid, rec)
    if bad:
        raise AssertionError("; ".join(bad))
    tw, gw = list(rec["transliteratedWords"]), list(rec["words"])
    log = []
    if rid in NUMERAL_MISREAD:
        spec = NUMERAL_MISREAD[rid]
        tw[spec["index"]] = spec["edition"]
        log.append(("numeral_misread", f"token {spec['index']}", spec["baseline"], spec["edition"], spec["ref"]))
    if rid in ERASED_LIVE:
        spec = ERASED_LIVE[rid]
        dropped = []
        for idx, token, _, action in spec["edits"]:
            if action == DELETE:
                if token != "\n":
                    dropped.append(token)
                tw[idx] = gw[idx] = None
            else:
                log.append(("erased_text_removed", f"token {idx}", token, action[1], spec["ref"]))
                tw[idx], gw[idx] = action[1], action[2]
        if dropped:
            idxs = [e[0] for e in spec["edits"] if e[3] == DELETE]
            log.append(("erased_text_removed", f"tokens {idxs}", " ".join(dropped), "", spec["ref"]))
    rec["transliteratedWords"] = [t for t in tw if t is not None]
    rec["words"] = [g for g in gw if g is not None]
    return log


def apply_errata(base: dict) -> dict:
    """The records R715 corrects, with A and B applied to copies of the baseline records."""
    out = {}
    for rid in sorted(set(ERASED_LIVE) | set(NUMERAL_MISREAD)):
        rec = {"transliteratedWords": list(base[rid]["transliteratedWords"]), "words": list(base[rid]["words"])}
        apply_record(rid, rec)
        out[rid] = rec
    return out


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    w("=" * 78)
    w("R715 -- READER-ASSISTED COLLATION: ERRATA OF THE DIGITAL BASELINE (post hoc)")
    w("=" * 78)
    w()
    bad = guards(base)
    w(f"GUARDS   {'all hold' if not bad else 'FAIL: ' + '; '.join(bad)}")
    if bad:
        raise SystemExit("baseline differs from the tokens R715 was written against")
    n_int, mism = numeral_check(base)
    w(f"NUMERALS {n_int} integers of the baseline checked against their own glyphs; {len(mism)} disagree:")
    for rid, i, t, v, other in mism:
        status = ("edition = glyph value (" + NUMERAL_MISREAD[rid]["ref"] + ")" if rid in NUMERAL_MISREAD
                  else "unverified" if rid in UNVERIFIED_NUMERAL else "(numeral within a damaged token)")
        w(f"  {rid:<8} token {i:>2}: transliterated {t:>4}, glyphs {v:>4}{' (+ other marks)' if other else ''}  {status}")
    checked = {rid for rid, *_ in mism}
    assert set(NUMERAL_MISREAD) <= checked and set(UNVERIFIED_NUMERAL) <= checked
    for rid, spec in NUMERAL_MISREAD.items():
        g = glyph_value(base[rid]["words"][spec["index"]])
        assert g == int(spec["edition"]), (rid, g, spec["edition"])
    w()
    w(f"ERASED TEXT KEPT LIVE (R709 had six records; {len(ERASED_LIVE)} more):")
    for rid, spec in ERASED_LIVE.items():
        edits = ", ".join(f"{e[1]!r} -> {'deleted' if e[3] == DELETE else repr(e[3][1])}" for e in spec["edits"]
                          if e[1] != "\n")
        w(f"  {rid:<7} {edits}  [{spec['ref']}]")
    w()
    w("IMAGE DATA (lineara.xyz pictures and image maps, not the text):")
    for key, desc in IMAGE_DATA["misregistered_maps"]["verified_by_eye"].items():
        w(f"  misregistered map  {key}: {desc}")
    mb = IMAGE_DATA["mislabelled_box"]
    w(f"  mislabelled box    HT 42+59 box {mb['box']}: map label {mb['map_label']}; {mb['text']}")
    w(f"  wrong image        HT Wa 1005: {IMAGE_DATA['wrong_image']['image']}")
    w()
    w("UNCERTAINTY DROPPED: PA 1 third sign (JU) underdotted in GORILA I 284, certain in the baseline")
    w()
    reader = json.loads((OUT_DIR / "collation_kfold.json").read_text(encoding="utf-8"))
    with (OUT_DIR / "collation_candidates.tsv").open(encoding="utf-8", newline="") as fh:
        n_cand = sum(1 for _ in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))
    w(f"READER   {reader['boxes']} boxes in {reader['images']} images read out of sample; two-view flags at margin 1: "
      f"{reader['collation']['natural_both_view_flags_theta_1']}; syllabogram / numeral candidates: {n_cand}")
    corrected = apply_errata(base)
    result = {
        "round": "r715", "post_hoc": True, "applied_to_current_corpus": False,
        "erased_live": ERASED_LIVE, "numeral_misread": NUMERAL_MISREAD, "unverified_numeral": UNVERIFIED_NUMERAL,
        "image_data": IMAGE_DATA, "uncertain_flattened": UNCERTAIN_FLATTENED,
        "numeral_check": {"integers": n_int, "mismatches": [list(m) for m in mism]},
        "corrected_records": corrected, "witnesses": WITNESSES,
        "reader": {"boxes": reader["boxes"], "images": reader["images"],
                   "two_view_flags_margin_1": reader["collation"]["natural_both_view_flags_theta_1"],
                   "candidates": n_cand},
        "input_hashes": {"baseline": text_sha(BASELINE),
                         **{p.name: text_sha(p) for p in sorted(OUT_DIR.glob("*.tsv"))},
                         "collation_kfold.json": text_sha(OUT_DIR / "collation_kfold.json")},
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
