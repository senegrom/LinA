"""
R728 -- THE PR #14 READING CORRECTIONS, AS DATA (post hoc)
==========================================================

Why. The user's second pull request to lineara.xyz (mwenge/lineara.xyz#14, a draft opened on 2026-10-09) corrects the
data that the frozen baseline (data/lineara.xyz/inscriptions.json) copies. Most of its reading corrections are already
in the current corpus (R710):
- the erasures, ZA Wc 2 and HT 24a's monogram through R709 (steps B and B2);
- the sign labels through R709 (step C);
- HT 119 through R654 (step D);
- the misread totals through R715 (step E).
This module records the rest, each with its evidence, as data. R710's step F applies them, and R728's adoption round
(analysis/r728_current_corpus_pr14_adoption.py) re-runs what they move.

What is recorded.
  TEXT, the reading corrections. Each record's edits name the baseline tokens they replace, at their baseline index, in
  the three token lists at once (words, transliteratedWords and translatedWords stay in step). The glyph strings
  (parsedInscription, transcription) change by named fragments, each of which must occur exactly once. The new values
  are those of the PR's final build (BUILD_SHA256) for these records; main() checks them against the build where a
  local copy exists.
    PE 1        U-KA-RE-A-SE-SI-NA is two words, U-KA-RE and A-SE-SI-NA.
    SY Za 2     JA-SU-MA-TU-OLIV and U-NA-KA-NA-SI-OLE are a word and a logogram each; the '1' after OLIV is a word
                divider.
    SKO Zc 1    the last sign of fragment B is ZU, not TI.
    ZA 6a       the divider at the end of face a goes, and the line breaks follow GORILA III 157.
    GO Wc 3     the token '20,2' is the two numerals 20 and 2.
    KN Zg 57b   its glyph strings were a copy of KN Zg 57a's face A, and it had no transliteration; both now follow the
                record's own words (face B), which do not change.
    HT W 231d, e, f   the string 'None' (an empty value written out) leaves the three token lists.
  OPEN_VARIANTS: MA 4a's HIDE+SA+L 53 / 63. The PR's eighth commit reads 63; GORILA and Younger read 53. Not applied.
  FLAGS: KN Zg 57b's face B reading is the site's own and has not been checked against any edition.
  KH 101: lineara.xyz lists it twice, an empty stub before the real entry, and the PR removes the stub. The baseline is
    a JSON object and holds only the real entry, so nothing changes (checked).
  Not recorded: the PR's image maps, pictures, GORILA links and photo credits, which are not readings. For this
    module's records the build also moves two links (SY Za 2, ZA 6a) and one credit (KN Zg 57b): checked and listed
    (OUTSIDE).
  Census (main(), where the build is present): every record whose text the build changes against the baseline, by
    what the current corpus does with it. Besides F and MA 4a, the earlier steps handle 25, sometimes in another
    notation (EARLIER_STEP_NOTES), and six carry the maintainer's own split of '*304+PA' (upstream 9c81beb), which is in
    the PR's base but not in the PR or the current corpus (UPSTREAM_NOT_PR14). Nothing in this paragraph is applied.

Claim ceiling. Errata of the digital transcription against its printed editions, its own text source and its own
fields. No reading, value, name or affiliation beyond the listed, individually sourced corrections. translatedWords
takes lineara.xyz's own glosses for the new tokens, the ones the baseline gives every other occurrence of these words. GORILA (© École française d'Athènes) is cited by page. No image is committed. Post hoc: nothing here was
pre-registered.
Guards: every edit names the baseline tokens and fragments it expects, and the round fails if the baseline differs.
Usage: r728_pr14_errata.py (the PR build is read from LINA_PR14_BUILD, default
data/intake/local/lineara_pr14/LinearAInscriptions.js, when that file exists). Standard library only; deterministic.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_DIR = ROOT / "reports" / "r728"
OUT_JSON = OUT_DIR / "pr14_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r728_pr14_errata_results.txt"
BUILD = Path(os.environ.get("LINA_PR14_BUILD", ROOT / "data" / "intake" / "local" / "lineara_pr14" /
                            "LinearAInscriptions.js"))
# LinearAInscriptions.js of the PR's final build (eight commits; rebuilt 2026-10-11). The branch head pushed on
# 2026-10-10 (6952f59) differs from it only in three image credits (KH Wa 1017, 1018, 1020), none read here.
BUILD_SHA256 = "2e191de5846ce51a087f9f44ce06536b2c05f381477691522c56fcd6a48a1a3f"
PR = "lineara.xyz PR #14"
LISTS = ("words", "transliteratedWords", "translatedWords")
STRINGS = ("parsedInscription", "transcription")
TEXT_FIELDS = LISTS + STRINGS
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
NL = ("\n", "\n", "\n")
DIV = (DIVIDER, DIVIDER, DIVIDER)          # the baseline writes the word divider as the glyph in all three lists


def both(old: str, new: str) -> dict:
    """The same fragment replacement in parsedInscription and transcription."""
    return {"parsedInscription": [(old, new)], "transcription": [(old, new)]}


# ---------------------------------------------------------------------------- the reading corrections
# record -> item: the PR's item id; edits: [(kind, baseline index, [before (glyph, transliteration, translation)],
# [after ...])]; strings: {field: [(old fragment, new fragment)]}; fill (KN Zg 57b only): the two empty token lists
# filled beside unchanged words; ref: the sources, short; evidence: what they show.
_HTW231 = {
    "item": "T18",
    "edits": [("empty_value_written_out", 0, [("None", "None", "None")], [])],
    "strings": {},
    "ref": f"the record's own fields; {PR} (T18)",
    "evidence": "words, transliteratedWords and translatedWords hold the string 'None', the text of an empty value, "
                "while parsedInscription and transcription are empty; the eight other records without a "
                "transcription have []. No reading is lost: there is none."}

TEXT = {
    "PE1": {
        "item": "T12",
        "edits": [("word_division", 0,
                   [("\U00010609\U0001063E\U00010619\U00010607\U00010608\U00010624\U00010605", "U-KA-RE-A-SE-SI-NA",
                     "U-KA-RE-A-SE-SI-NA")],
                   [("\U00010609\U0001063E\U00010619", "U-KA-RE", "U-KA-RE"),
                    ("\U00010607\U00010608\U00010624\U00010605", "A-SE-SI-NA", "A-SE-SI-NA")])],
        "strings": {},
        "ref": f"Younger (the baseline's source); SigLA; lineara.xyz issue #5; {PR} (T12)",
        "evidence": "Younger reads '.1-2 U-KA-RE A-SE-SI-NA' (after Tsipopoulou & Hallager 1996, 25-30), SigLA divides "
                    "u-ka-re | a-se-si-na, and the maintainer's open issue #5 asks for the split. lineara.xyz's own "
                    "drawing shows a short free-standing stroke between RE and A, the photograph an incision there. No "
                    "divider token is added: Younger prints none. PE 1 postdates GORILA."},
    "SYZa2": {
        "item": "T13",
        "edits": [("logogram_not_part_of_word", 2,
                   [("\U00010631\U00010632\U00010641\U00010639\U0001064B", "JA-SU-MA-TU-OLIV", "JA-SU-MA-TU-OLIV")],
                   [("\U00010631\U00010632\U00010641\U00010639", "JA-SU-MA-TU", "JA-SU-MA-TU"),
                    ("\U0001064B", "OLIV", "olives")]),
                  ("divider_read_as_numeral", 3, [("\U00010107", "1", "1")], [DIV]),
                  ("logogram_not_part_of_word", 5,
                   [("\U00010609\U00010605\U0001063E\U00010605\U00010624\U00010656", "U-NA-KA-NA-SI-OLE",
                     "U-NA-KA-NA-SI-OLE")],
                   [("\U00010609\U00010605\U0001063E\U00010605\U00010624", "U-NA-KA-NA-SI", "requesting"),
                    ("\U00010656", "OLE", "olive oil")])],
        "strings": both("\U0001064B\U00010107\n", "\U0001064B\U00010101\n"),
        "ref": f"GORILA V 64-65; Younger; {PR} (T13)",
        "evidence": "GORILA V 65's normalised text sets OLIV and OLE in the logogram column, apart from the words "
                    "(its apparatus: OLE 'curieusement rattaché' to SI); Younger has 'JA-SU-MA-TU OLIV •' and "
                    "'U-NA-KA-NA-SI OLE'. In GORILA V 64's drawing the mark after OLIV is the same round dot as the "
                    "divider after WA-JA; the hand copy on p. 65 gives it the same short tick; Younger's '•' is a "
                    "divider. The glosses of the split tokens are the site's own for every other occurrence."},
    "SKOZc1": {
        "item": "C06",
        "edits": [("sign_misread", 3,
                   [("\U0001076B\U0001060C\U00010638\U00010620\U0001076B", "QA-KI-TI", "QA-KI-TI")],
                   [("\U0001076B\U0001060C\U00010638\U00010640\U0001076B", "QA-KI-ZU", "QA-KI-ZU")])],
        "strings": both("\U0001060C\U00010638\U00010620", "\U0001060C\U00010638\U00010640"),
        "ref": f"Perna, Kanta & Tyree 2005, 327-330 (the edition, the record's linked source); {PR} (C06)",
        "evidence": "the edition reads fragment B ']AB 16-AB 67-AB 79[' = QA-KI-ZU, all three signs underdotted; the "
                    "third sign is an arch with a dot inside (fig. 10a-b), compared with the ZU of KN Zc 6.3, which the "
                    "baseline also reads ZU. No other reading of fragment B is published. The underdots are not "
                    "carried, as for QA and KI before."},
    "ZA6a": {
        "item": "C07",
        "edits": [("spurious_divider_and_line_breaks", 24,
                   [NL, NL, NL, NL, NL, DIV, ("\U0001064B\U0001076B", "OLIV", "olives"),
                    ("\U0001076B\U00010111\U0001010B", "25", "25"), ("\U00010658\U0001076B", "*304", "olive oil"),
                    ("\U0001076B\U00010111", "20", "20")],
                   [NL, ("\U0001076B\U0001064B\U0001076B", "OLIV", "olives"), NL,
                    ("\U0001076B\U00010111\U0001010B", "25", "25"), NL, ("\U00010658\U0001076B", "*304", "olive oil"),
                    NL, ("\U0001076B\U00010111", "20", "20"), NL])],
        "strings": {"parsedInscription": [("\U0001061A\U00010608\U0001076B\U00010101",
                                           "\U0001061A\U00010608\U0001076B")],
                    "transcription": [("\U00010608\n\U0001076B\U00010101", "\U00010608\n\U0001076B")]},
        "ref": f"GORILA III 157; Younger; the record's own parsedInscription; {PR} (C07)",
        "evidence": "the token lists end with five line breaks in a row, a divider, then OLIV, 25, *304, 20 and I-SE on "
                    "one line. GORILA III 157's normalised text, Younger (a.7-a.10) and the record's own "
                    "parsedInscription put each entry on its own line. The divider is Younger's '•' for one illegible "
                    "sign in 'I-SE-[•'; GORILA reads '.9-10 I-SE-[' with a trace on .10, and the drawing shows a sign "
                    "fragment there, not a divider. OLIV takes the leading break of both editions and of "
                    "parsedInscription."},
    "GOWc3": {
        "item": "C13",
        "edits": [("two_numerals_written_as_one", 1,
                   [("\U00010111,\U00010108", "\U00010111,\U00010108", "\U00010111,\U00010108")],
                   [("\U00010111", "20", "20"), ("\U00010108", "2", "2")])],
        "strings": both("\U00010111,\U00010108", "\U00010111\U00010108"),
        "ref": f"Younger (the baseline's source); {PR} (C13)",
        "evidence": "Younger gives the number as '20 , 2': 'two horizontal strokes (20) are followed by two lightly "
                    "incised vertical strokes (2)', 'the two sets of numbers'. His comma separates the numbers; the "
                    "baseline copied it into one token, the only comma in any glyph field. The roundel postdates "
                    "GORILA, and its publication (Watrous et al. 2015) was not checked."},
    "KNZg57b": {
        "item": "T11",
        "fill": {"words": ["\U0001061A", "\U00010642", "\U00010623", "\U00010634", "\U0001063E", "\U0001062C",
                           "\U0001076B", "\U00010649", "\U00010649", "\U0001064B"],
                 "transliteratedWords": ["I", "KU", "WI", "RA", "KA", "DU", "\U0001076B", "GRA", "GRA", "OLIV"],
                 "translatedWords": ["I", "KU", "WI", "RA", "KA", "DU", "\U0001076B", "grain", "grain", "olives"]},
        "edits": [],
        "strings": both("\U0001072A\U0001072A\U0001072B\U00010729\U00010736\U0001076B\U0001076B\U0001076B\U0001076B"
                        "\U0001061D\U0001076B\U0001076B\U0001076B\U0001076B\U000106AA\U0001076B\U0001076B",
                        "\U0001061A\U00010642\U00010623\U00010634\U0001063E\U0001062C\U0001076B\U00010649\U00010649"
                        "\U0001064B"),
        "ref": f"Kanta, Nakassis, Palaima & Perna 2024, 37-39 (the record's linked source); {PR} (T11)",
        "evidence": "parsedInscription and transcription were a copy of KN Zg 57a's face A (the vases, the rhyton, NI, "
                    "VAS), pasted in when the record was created; its words hold a different ten-token face B reading "
                    "(I KU WI RA KA DU, a trace, GRA GRA OLIV), and its other two lists were empty. The article puts "
                    "the vases on face A (37-38) and describes face B as sign groups (KU, WI, RA named) followed by "
                    "GRA, 'probably FAR' and OLIV (39), which fits the words. The glyph strings now hold the words "
                    "and the lists transliterate them with the site's own labels; the words do not change."},
    "HTW231d": _HTW231,
    "HTW231e": copy.deepcopy(_HTW231),
    "HTW231f": copy.deepcopy(_HTW231),
}

# ---------------------------------------------------------------------------- recorded, not applied
OPEN_VARIANTS = {
    "MA4a": [{"locus": "line 3 numeral (HIDE+SA+L)", "baseline": "53", "alternative": "63",
              "status": "OPEN_COLLATION",
              "source": "R728: lineara.xyz PR #14, commit 8, reads 63 from a collation of GORILA I 272's photograph and "
                        "the INSCRIBE project's 3D relief of MA 4 (INSCRIBE-derived observation): a sixth ten-dot at "
                        "the edge of a break; GORILA I 273 and Younger read 53, and the sixth dot may equally be a notch "
                        "in the break edge"}]}
FLAGS = {"KNZg57b": ["reading_unverified: face B's words are lineara.xyz's own; Kanta, Nakassis, Palaima & Perna 2024 "
                     "(39) describe the face but print no sign-by-sign reading, and read its second logogram as "
                     "probably FAR (the words have GRA)"]}
NOT_IN_BASELINE = {"KH101": "lineara.xyz lists KH101 twice, an empty stub before the real entry (PR #14 removes the "
                            "stub; R654's R636-KH101 kept the populated entry). The baseline is a JSON object and holds "
                            "only the real entry"}
# the build's other changes to this module's records, which are not readings (support: already R710's step M)
OUTSIDE = {"SYZa2": {"imageRightsURL": ["papers/GORILA-Vol5.pdf#page=115", "papers/GORILA-Vol5.pdf#page=117"]},
           "ZA6a": {"imageRightsURL": ["papers/GORILA-Vol3.pdf#page=180", "papers/GORILA-Vol3.pdf#page=181"],
                    "support": ["Stone vessel", "Tablet"]},
           "KNZg57b": {"imageRights": ["Ph Saperstein", "Excavator's archive"]}}
MA4A_BUILD = {"index": 7, "baseline": ("\U00010114\U00010109", "53"), "build": ("\U00010115\U00010109", "63")}
# in the PR's base (upstream 9c81beb, the maintainer's own commit of 2026-09-28: '*304+PA' split from the next word,
# "as suggested by Alberto Acedo"), so in the build, but not part of PR #14 and not in the current corpus
UPSTREAM_NOT_PR14 = ("HT127a", "HTWa1020", "HTWa1021bis", "HTWc3016", "HTWc3017", "HTWeWc3020")
# where the earlier steps and the PR's final build write the same correction differently (not changed here)
EARLIER_STEP_NOTES = {
    "erasures": "the PR keeps erased text and marks it [[ ]]; the layer removes it (R709 step B, R715 step E). MA 4b's "
                "erased number is 137 in the PR; the layer removes the face",
    "ZAWc2": "the PR reads A-TI-KA A-DU-KO [[MI]]; the layer keeps one flagged token, A-TI-KA-A-DU-KO-[?] (R709: word "
             "division undecided, last sign contested)",
    "HT24a": "the PR moves the MA+RU+ME that opens line 5 to the end of line 4, after PA-SA-RI-JA (GORILA I 43), and "
             "writes the ligatures as GORILA's *546 and *561 over the monogram glyph; the layer keeps the baseline's "
             "line and writes KI + MA+RU and MA+RU+ME (R709 step B2)",
    "MA+RU labels": "the PR numbers the MA+RU glyph per occurrence after GORILA (HT 12 *559, PH 3a *558, KH 43 *562, "
                    "HT 24a's last *560); step C maps every *560 to *559, so the labels of PH 3a and of HT 24a's last "
                    "sign differ, and KH 43's *559-RE is one sign, *562, in the PR",
}
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _check_tables() -> None:
    for rid, spec in TEXT.items():
        prev_end = -1
        for kind, i, before, after in sorted(spec["edits"], key=lambda e: e[1]):
            if i < prev_end or not before:
                raise AssertionError(f"{rid}: edits overlap or replace nothing")
            prev_end = i + len(before)
            if any(len(t) != 3 for t in before + after):
                raise AssertionError(f"{rid}: a token is not a (glyph, transliteration, translation) triple")


_check_tables()


def show(tokens: list) -> str:
    return " ".join(tokens).replace(DIVIDER, "DIVIDER")


def record_guards(rid: str, rec: dict) -> list:
    """The failures of one record against the tokens and fragments its edits expect (empty when all hold)."""
    spec, bad = TEXT[rid], []
    lists = {f: rec.get(f) or [] for f in LISTS}
    fill = spec.get("fill")
    if fill:
        if lists["words"] != fill["words"]:
            bad.append(f"{rid}.words differ from the words the fill transliterates")
        for f in ("transliteratedWords", "translatedWords"):
            if lists[f]:
                bad.append(f"{rid}.{f} expected empty, found {len(lists[f])} tokens")
    elif not len(lists["words"]) == len(lists["transliteratedWords"]) == len(lists["translatedWords"]):
        bad.append(f"{rid}: the three token lists are out of step")
    for kind, i, before, _ in spec["edits"]:
        for col, field in enumerate(LISTS):
            want, got = [t[col] for t in before], lists[field][i:i + len(before)]
            if got != want:
                bad.append(f"{rid}.{field}[{i}:{i + len(before)}] expected {want!r}, found {got!r}")
    for field, reps in spec["strings"].items():
        s = rec.get(field) or ""
        for old, new in reps:
            if s.count(old) != 1:
                bad.append(f"{rid}.{field}: the fragment {old!r} occurs {s.count(old)} times")
                break
            s = s.replace(old, new, 1)
    return bad


def guards(base: dict) -> list:
    """Every edit's expected baseline tokens and fragments; a list of failures (empty when all hold)."""
    bad = []
    for rid in sorted(TEXT):
        bad += record_guards(rid, base.get(rid, {})) if rid in base else [f"{rid}: not in the baseline"]
    return bad


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's corrections in place: the three token lists in step, then the glyph strings. Returns the log
    entries [(kind, locus, before, after, ref)]. The record must still carry the baseline's tokens."""
    bad = record_guards(rid, rec)
    if bad:
        raise AssertionError("; ".join(bad))
    spec, log = TEXT[rid], []
    lists = {f: list(rec.get(f) or []) for f in LISTS}
    fill = spec.get("fill")
    if fill:
        for f in ("transliteratedWords", "translatedWords"):
            lists[f] = list(fill[f])
        log.append(("transliteration_filled", "transliteratedWords, translatedWords", "(empty)",
                    show(fill["transliteratedWords"]), spec["ref"]))
    for kind, i, before, after in sorted(spec["edits"], key=lambda e: e[1]):
        locus = f"token {i}" if len(before) == 1 else f"tokens {i}-{i + len(before) - 1}"
        log.append((kind, locus, show([t[1] for t in before]), show([t[1] for t in after]), spec["ref"]))
    for kind, i, before, after in sorted(spec["edits"], key=lambda e: -e[1]):     # from the end: indices stay valid
        for col, field in enumerate(LISTS):
            lists[field][i:i + len(before)] = [t[col] for t in after]
    if not len(lists["words"]) == len(lists["transliteratedWords"]) == len(lists["translatedWords"]):
        raise AssertionError(f"{rid}: the token lists fell out of step")
    strings = {f: rec.get(f) for f in STRINGS}
    for field, reps in spec["strings"].items():
        for old, new in reps:
            strings[field] = strings[field].replace(old, new, 1)
    reps = spec["strings"]
    groups = ([("parsedInscription, transcription", reps["parsedInscription"])]
              if reps and reps.get("parsedInscription") == reps.get("transcription")
              else [(f, reps[f]) for f in STRINGS if f in reps])
    for locus, rr in groups:
        for old, new in rr:
            log.append(("glyph_string", locus, old, new, spec["ref"]))
    rec.update(lists)
    rec.update(strings)
    return log


def apply_errata(base: dict) -> dict:
    """The records R728 corrects: their five text fields after the corrections, applied to copies of the baseline."""
    out = {}
    for rid in sorted(TEXT):
        rec = {f: copy.deepcopy(base[rid][f]) for f in TEXT_FIELDS}
        apply_record(rid, rec)
        out[rid] = rec
    return out


def read_build(path: Path) -> dict:
    """The PR build's inscriptions map, parsed with the repository's reader (tools/lineara_js_to_json.py)."""
    spec = importlib.util.spec_from_file_location("lineara_js_to_json_r728", ROOT / "tools" / "lineara_js_to_json.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.extract_map(path.read_text(encoding="utf-8"), "inscriptions", duplicate_policy="error")


def build_check(base: dict, corrected: dict, build: dict) -> dict:
    """Against the PR build: the corrected text fields, the other fields of these records, MA 4a and KH 101."""
    text_equal = {rid: all(corrected[rid][f] == build[rid][f] for f in TEXT_FIELDS) for rid in sorted(TEXT)}
    other = {}
    for rid in sorted(TEXT):
        diff = {k: [base[rid].get(k), build[rid].get(k)] for k in sorted(set(base[rid]) | set(build[rid]))
                if k not in TEXT_FIELDS and base[rid].get(k) != build[rid].get(k)}
        if diff:
            other[rid] = diff
    ma = build["MA4a"]
    i = MA4A_BUILD["index"]
    ma4a_ok = ((base["MA4a"]["words"][i], base["MA4a"]["transliteratedWords"][i]) == MA4A_BUILD["baseline"]
               and (ma["words"][i], ma["transliteratedWords"][i]) == MA4A_BUILD["build"]
               and all(base["MA4a"][f][:i] + base["MA4a"][f][i + 1:] == ma[f][:i] + ma[f][i + 1:] for f in LISTS))
    kh101 = {f: base["KH101"][f] == build["KH101"][f] for f in TEXT_FIELDS}
    return {"text_equal_to_build": text_equal, "other_fields_moved_by_the_build": other,
            "other_fields_as_recorded": other == OUTSIDE, "ma4a_build_reads_63_at_the_recorded_token": ma4a_ok,
            "kh101_baseline_equals_build_text": all(kh101.values())}


def census(base: dict, build: dict, layer: dict) -> dict:
    """Every record whose text the PR build changes against the baseline, by what the current corpus does with it:
    step F (this module), an open variant, an earlier step (the classes in the layer's 'r710' annotation, H and M
    aside), or nothing (the upstream commit listed in UPSTREAM_NOT_PR14, or unexplained)."""
    out = {"F": [], "open_variant": [], "earlier_steps": {}, "upstream_not_pr14": [], "unexplained": []}
    for rid in sorted(base):
        if all(base[rid].get(f) == build.get(rid, {}).get(f) for f in TEXT_FIELDS):
            continue
        classes = [c for c in (layer.get(rid, {}).get("r710") or {}).get("corrections", []) if c not in ("F", "H", "M")]
        if rid in TEXT:
            out["F"].append(rid)
        elif rid in OPEN_VARIANTS:
            out["open_variant"].append(rid)
        elif classes:
            out["earlier_steps"][rid] = classes
        elif rid in UPSTREAM_NOT_PR14:
            out["upstream_not_pr14"].append(rid)
        else:
            out["unexplained"].append(rid)
    return out


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    w("=" * 78)
    w("R728 -- THE PR #14 READING CORRECTIONS, AS DATA (post hoc)")
    w("=" * 78)
    w()
    bad = guards(base)
    w(f"GUARDS   {'all hold' if not bad else 'FAIL: ' + '; '.join(bad)}")
    if bad:
        raise SystemExit("the baseline differs from the tokens R728 was written against")
    corrected = apply_errata(base)
    w()
    w(f"CORRECTIONS ({len(TEXT)} records; adopted into the current corpus as R710's step F):")
    for rid in sorted(TEXT):
        rec = {f: copy.deepcopy(base[rid][f]) for f in TEXT_FIELDS}
        for kind, locus, before, after, _ in apply_record(rid, rec):
            if kind == "glyph_string":
                continue
            w(f"  {rid:<8} {kind:<33} {locus:<14} '{before}' -> '{after}'".replace("\n", "/").replace(LACUNA, "[?]"))
        w(f"           tokens {len(base[rid]['words'])} -> {len(rec['words'])}; [{TEXT[rid]['ref']}]")
    w()
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            w(f"OPEN VARIANT  {rid} {v['locus']}: {v['baseline']} (kept) / {v['alternative']} ({v['status']})")
    for rid, fl in FLAGS.items():
        w(f"FLAG          {rid}: {fl[0].split(':')[0]}")
    w(f"KH101         {'one entry in the baseline; nothing to change' if 'KH101' in base else 'MISSING'}")
    w()
    check = cen = None
    if BUILD.exists():
        digest = hashlib.sha256(BUILD.read_bytes()).hexdigest()
        if digest != BUILD_SHA256:
            raise SystemExit(f"{BUILD}: sha256 {digest} differs from the recorded build")
        build = read_build(BUILD)
        check = build_check(base, corrected, build)
        n_eq = sum(check["text_equal_to_build"].values())
        w(f"PR BUILD {BUILD.name} sha256 {BUILD_SHA256[:16]}...: corrected text equals the build in {n_eq} of {len(TEXT)} "
          f"records; other fields the build moves are the recorded ones: {check['other_fields_as_recorded']}; MA4a "
          f"reads 63 there at the recorded token: {check['ma4a_build_reads_63_at_the_recorded_token']}; KH101's text "
          f"equals the build's: {check['kh101_baseline_equals_build_text']}")
        if n_eq != len(TEXT) or not all(v for k, v in check.items() if isinstance(v, bool)):
            raise SystemExit("the corrections differ from the PR build")
        cen = census(base, build, json.loads(CURRENT.read_text(encoding="utf-8")))
    else:
        w(f"PR BUILD not present ({BUILD}); the recorded check stands")
        prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
        check, cen = prev.get("build_check"), prev.get("census")
    if cen:
        n = len(cen["F"]) + len(cen["open_variant"]) + len(cen["earlier_steps"]) + len(cen["upstream_not_pr14"]) + \
            len(cen["unexplained"])
        by_step = {}
        for rid, cl in cen["earlier_steps"].items():
            by_step.setdefault("+".join(cl), []).append(rid)
        w()
        w(f"CENSUS   the build's text differs from the baseline in {n} records:")
        w(f"  step F (this module): {len(cen['F'])}; open variant: {', '.join(cen['open_variant'])}")
        w(f"  handled by earlier steps ({len(cen['earlier_steps'])}): "
          + "; ".join(f"{k} {', '.join(v)}" for k, v in sorted(by_step.items())))
        for k, note in EARLIER_STEP_NOTES.items():
            w(f"    {k}: {note}")
        w(f"  upstream commit 9c81beb, not part of PR #14 and not in the current corpus: {', '.join(cen['upstream_not_pr14'])}")
        w(f"  unexplained: {', '.join(cen['unexplained']) or 'none'}")
    result = {"round": "r728", "post_hoc": True, "pr": "mwenge/lineara.xyz#14", "build_sha256": BUILD_SHA256,
              "text": {rid: {k: v for k, v in spec.items()} for rid, spec in TEXT.items()},
              "open_variants": OPEN_VARIANTS, "flags": FLAGS, "not_in_baseline": NOT_IN_BASELINE, "outside": OUTSIDE,
              "upstream_not_pr14": list(UPSTREAM_NOT_PR14), "earlier_step_notes": EARLIER_STEP_NOTES,
              "corrected_records": corrected, "build_check": check,
              "census": cen, "input_hashes": {"baseline": text_sha(BASELINE)}}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
