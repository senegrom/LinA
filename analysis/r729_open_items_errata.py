"""
R729 -- WHAT R728 LEFT OPEN, AS DATA (post hoc)
===============================================

Why. R728 (analysis/r728_pr14_errata.py) adopted lineara.xyz PR #14's readings as R710's step F and left four things
open: upstream lineara.xyz 9c81beb's split of '*304+PA' in six records; HT 24a's line .4/.5 boundary and the labels of
the MA+RU monogram; KH 43's ]MA+RU RE; and the R654 open variants that later steps settled. An investigation (four
investigators, a synthesis, two sceptics per change) and the user's decisions of 2026-10-12 decide how the current
corpus treats them: four records are corrected, the split and other readings stay open variants, and six settled
variants are marked resolved. This module records the outcome as data. R710's step G applies the text corrections;
R710's annotation pass records the rest.

What is recorded.
  TEXT (step G), four records. Each names the earlier steps that touched it (after_steps). Edits run in the order
  listed; each names the tokens it expects in the lists it touches, at the index those lists have when it runs. The
  glyph strings change by named fragments, each of which must occur exactly once.
    HT 24a      the MA+RU ME group that opened line .5 ends line .4 (GORILA I 42-43); the monogram is stored as
                U+106E2 (A559) in lines .1-.4, as in .5, so both glyph strings equal PR #14's build; its label is the
                type label *559 (*559+ME with ME); KI stays its own token; translatedWords takes the same split and
                line with the site's glosses (KI, *560, MA-RU-ME).
    KH 43       the transcription stores the monogram as U+106E2, as words and parsedInscription do; the group is one
                complex logogram, *559+RE, not a syllabic word (GORILA III 71, V p. XX and 266, Younger).
    HT 119      the glyph token, its gloss and both glyph strings follow step D's 68 (GORILA I 203).
    HT Wc 3017  the transcription's duplicated A629 goes: A303 A703D A629 is the site's own composite for *625.
  OPEN_VARIANTS: upstream 9c81beb's split on all six records it touches; HT Wc 3017b's divider; HT Wa <1021bis>'s
    second sign. Recorded, not applied.
  VARIANT_RECORDS: R654's GO 2 decision is filed under 'GO2r/GO2v', which is not a record; it goes on GO2r only.
  VARIANT_NOTES: notes on R654 open variants. R635 ordered SigLA's words for GO 2, KN Za 10 and KH 104 by a column that
    is not a line number. Where step A, F or H rewrote a variant's locus (AP Za 2, KN Za 10, PK 1, PE 1, PE 2), a
    'layer' entry gives the layer's reading.
  RESOLVED_VARIANTS: six R654 variants that steps A and E settled (HT 107, HT 127b, HT 131b, HT 67, TY 2; HT 94b).
  NOTES: where the layer and PR #14's build still differ on purpose. 'HT24a' and 'MA+RU labels' supersede R728's
    EARLIER_STEP_NOTES of the same names (R728's module is pinned and unchanged); 'erasures' and 'ZAWc2' carry R728's
    text over, limited to the fields it describes; 'translatedWords' lists the census records whose translatedWords
    steps B, C and E left behind.
  GORILA_NUMBERS: GORILA V 266's per-attestation numbers for the monogram, which the type label does not write.
  OUTSIDE: the build's other changes to step G's records, which are not readings (a GORILA link).
  Not applied (the user's decision of 2026-10-12): the split of *304+PA. GORILA V 287 numbers each roundel or nodule
    pair as one complex sign (A 625, A 630, A 631), and the baseline writes five other complex signs of GORILA V 286
    that have no code point as one token each (SI-CYP, TA₂-CYP, *304-CYP, *306-CYP+E, *348-CYP). Nor the
    translatedWords residue of steps A-E (NOTES['translatedWords']).
Census (main(), where the build is present): every record whose text the build changes against the baseline, by
  what the layer does with it, and whether the regenerated layer equals the build (transliteratedWords compared
  without step H's marks). Every record that differs is explained by NOTES or by an R728 or R729 open variant.

Claim ceiling. Errata of the digital transcription against its printed editions and its own fields, and bookkeeping of
open variants. No reading, value, name or affiliation beyond the listed, individually sourced corrections.
translatedWords takes lineara.xyz's own glosses, the ones the baseline gives every other occurrence of the word.
GORILA (© École française d'Athènes) is cited by page. No image is committed. Post hoc: nothing here was
pre-registered.
Usage: r729_open_items_errata.py (the PR build is read from LINA_PR14_BUILD, default
data/intake/local/lineara_pr14/LinearAInscriptions.js, when that file exists). Standard library only; deterministic.
"""
from __future__ import annotations

import collections
import copy
import csv
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
SIGLA_SIGNS = ROOT / "data" / "external" / "zolden" / "sigla_signs.tsv"
OUT_DIR = ROOT / "reports" / "r729"
OUT_JSON = OUT_DIR / "open_items_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r729_open_items_errata_results.txt"
BUILD = Path(os.environ.get("LINA_PR14_BUILD", ROOT / "data" / "intake" / "local" / "lineara_pr14" /
                            "LinearAInscriptions.js"))
BUILD_SHA256 = "2e191de5846ce51a087f9f44ce06536b2c05f381477691522c56fcd6a48a1a3f"     # R728's build of PR #14
LISTS = ("words", "transliteratedWords", "translatedWords")
WT = ("words", "transliteratedWords")
W = ("words",)
TL = ("transliteratedWords",)
TR = ("translatedWords",)
STRINGS = ("parsedInscription", "transcription")
TEXT_FIELDS = LISTS + STRINGS
NL = "\n"
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
KI, MA, RU, ME, RE, JA = "\U00010638", "\U00010641", "\U00010618", "\U0001060B", "\U00010619", "\U00010631"
A559 = "\U000106E2"           # LINEAR A SIGN A559, the MA+RU monogram
A629 = "\U0001071D"           # LINEAR A SIGN A629, *304+PA
VIR = "\U00010647"            # LINEAR A SIGN A100-102
N6, N7, N8, N10, N60 = "\U0001010C", "\U0001010D", "\U0001010E", "\U00010110", "\U00010115"
U9C = "upstream lineara.xyz 9c81beb (2026-09-28, after A. Acedo)"


def both(old: str, new: str) -> dict:
    """The same fragment replacement in parsedInscription and transcription."""
    return {"parsedInscription": [(old, new)], "transcription": [(old, new)]}


# ---------------------------------------------------------------------------- step G: the text corrections
# record -> after_steps: the correction classes earlier steps logged for it (M aside), checked when G runs;
# edits: [(kind, fields, index, [before tuples], [after tuples])], one tuple entry per field, run in order;
# strings: {field: [(old fragment, new fragment)]}; string_kind: the log kind of the string rows (default
# 'glyph_string'); ref: the sources, short; evidence: what they show.
TEXT = {
    "HT24a": {
        "after_steps": ["B2", "C"],
        "edits": [
            ("line_placement", WT, 16, [(NL, NL), (MA + RU + ME + LACUNA, "MA+RU+ME")],
             [(MA + RU + ME + LACUNA, "MA+RU+ME"), (NL, NL)]),
            ("line_placement", TR, 15, [(NL,), ("MA-RU-ME",)], [("MA-RU-ME",), (NL,)]),
            ("monogram_glyph_and_type_label", WT, 16, [(MA + RU + ME + LACUNA, "MA+RU+ME")],
             [(A559 + ME + LACUNA, "*559+ME")]),
            ("monogram_glyph_and_type_label", WT, 12, [(MA + RU + ME, "MA+RU+ME")], [(A559 + ME, "*559+ME")]),
            ("monogram_glyph_and_type_label", WT, 6, [(MA + RU + ME, "MA+RU+ME")], [(A559 + ME, "*559+ME")]),
            ("monogram_glyph_and_type_label", WT, 2, [(MA + RU + LACUNA, "MA+RU")], [(A559 + LACUNA, "*559")]),
            ("glosses_in_step", TR, 1, [("KI-MA-RU",)], [("KI",), ("*560",)]),
        ],
        "strings": {
            "parsedInscription": [(KI + MA + RU + LACUNA, KI + A559 + LACUNA), (MA + RU + ME + N10, A559 + ME + N10),
                                  (MA + RU + ME + N6, A559 + ME + N6),
                                  (JA + MA + RU + ME + NL, JA + A559 + ME + LACUNA + NL)],
            "transcription": [(KI + MA + RU + LACUNA, KI + A559 + LACUNA), (MA + RU + ME + N10, A559 + ME + N10),
                              (MA + RU + ME + N6, A559 + ME + N6), (JA + A559 + LACUNA + NL, JA + A559 + ME + LACUNA + NL)],
        },
        "ref": "GORILA I 42-43 (drawing; normalised and tabular copies .1-.5); GORILA V 266 (A 546, A 560, A 561); Younger "
               "HT 24 a.1-5; PR #14 (T08, T09); type label by the user's decision of 2026-10-12",
        "evidence": "GORILA I 43's normalised copy reads '.4 PA-SA-RI-JA · MA+RU ME[' and '.5 RU-I-KO · MA+RU[' "
                    "(transliterated, underdots omitted: both copies underdot the .4 ME and the .5 RU and I), and its "
                    "tabular copy sets the same groups on rows .4 and .5; the drawing on GORILA I 42 puts the monogram "
                    "at the right end of line 4. Younger agrees (a.4 'PA-SA-RI-JA MA+RU <u>ME</u> "
                    "{*561}['), and so do the record's own glyph strings: only the token lists had the group on the "
                    "RU-I-KO line. GORILA I 43 draws one monogram in all five lines. The baseline spells it with the "
                    "syllable glyphs MA RU in the groups of lines .1-.4 in words and parsedInscription, and of lines "
                    ".1-.3 in the transcription, whose .4 group stores U+106E2 (Unicode's A559) without ME; all three "
                    "store U+106E2 in .5. Step B2 kept MA RU in words (R709 requires new glyphs to partition the old "
                    "ones). Both glyph strings now equal PR #14's build, which also restores the lacuna after the .4 "
                    "ME (parsedInscription) and the .4 ME itself (transcription). The label is "
                    "the type label *559, which step C gives the stored glyph, with ME joined by '+'; GORILA V 266 "
                    "numbers the attestations A 546 (.1, with KI), A 561 (.2-.4) and A 560 (.5) (GORILA_NUMBERS). KI "
                    "stays its own token: GORILA I 43's tabular copy sets it in the word column after a tick (step "
                    "B2). translatedWords takes the site's glosses: KI, as for all 19 other standalone KI in the "
                    "baseline; *560 for the monogram, as in HT 12, PH 3a and HT 24a .5; MA-RU-ME for MA+RU+ME."},
    "KH43": {
        "after_steps": ["C"],
        "edits": [("complex_logogram_not_a_word", TL, 0, [("*559-RE",)], [("*559+RE",)])],
        "strings": {"transcription": [(LACUNA + MA + RU + RE, LACUNA + A559 + RE)]},
        "ref": "GORILA III 70-71 (.1 ]MA+RU RE 2, logogram column); GORILA V p. XX and 266 (A 562); Younger KH 43; "
               "PR #14 build (transcription)",
        "evidence": "GORILA III 71's tabular copy sets ']MA+RU RE 2' in the logogram column (apparatus: RE 'peut-être "
                    "ajouté après coup'). GORILA V 266 indexes the group as the complex sign A 562, and V p. XX defines "
                    "complex signs as ligatures or juxtapositions of signs that do not form sign groups worth words. "
                    "Younger sets ']<u>MA</u>+RU-RE {*562}' in the logogram column. The record's words and "
                    "parsedInscription store LACUNA A559 RE; only the transcription spelled the monogram MA RU, and it "
                    "now equals PR #14's build. With a hyphen, ']*559-RE' was a two-sign syllabic word for R710's sign "
                    "test, which is why step H bracketed it; with '+' it is a logogram, like HT 24a's *559+ME. "
                    "translatedWords keeps *560-RE, the site's gloss of this token."},
    "HT119": {
        "after_steps": ["D"],
        "edits": [("glyph_follows_adopted_reading", W, 4, [(N60 + N7,)], [(N60 + N8,)]),
                  ("gloss_follows_adopted_reading", TR, 4, [("67",)], [("68",)])],
        "strings": both(VIR + N60 + N7, VIR + N60 + N8),
        "ref": "R654 R617-HT119 (step D); GORILA I 203 (.1 VIR 68); Younger HT 119; upstream lineara.xyz b74138b; PR #14 "
               "build",
        "evidence": "Step D (R654's one edition-anchored decision) set transliteratedWords to 68 and left the glyph token "
                    "(60 7), its gloss (67) and both glyph strings (VIR 60 7) at the baseline's 67. GORILA I 203's "
                    "tabular copy reads '.1 VIR 68', and its apparatus calls one more unit stroke 'fort peu "
                    "vraisemblable'; Younger reads VIR 68. The record now equals PR #14's build in all five fields."},
    "HTWc3017": {
        "after_steps": [],
        "edits": [],
        "strings": {"transcription": [(A629 + A629, A629)]},
        "string_kind": "duplicated_glyph",
        "ref": "lineara.xyz's ideograms.js and tags.js (*625); GORILA II 77; GORILA V 287 (A 625); Younger HT Wc 3017",
        "evidence": "The transcription reads QA KU RE · DI A303 A703D A629 A629. lineara.xyz's own sign tables write *625 "
                    "as the three glyphs A303 A703D A629 (ideograms.js 'CYP+D+*304+PA', tags.js '*625'), and this "
                    "transcription is the only one in the baseline that holds them. GORILA II 77, GORILA V 287 (A 625) "
                    "and Younger ('*625 [*303+D {*624} *304+PA {*629}]') have one *304+PA on face b, as do the record's "
                    "words, parsedInscription and token lists, so the last A629 is a stray duplicate. The token stays "
                    "CYP+D-*304+PA (the user's decision of 2026-10-12; OPEN_VARIANTS). The transcription keeps its "
                    "other differences from parsedInscription: it has no *306 and no second divider."},
}

# ---------------------------------------------------------------------------- recorded, not applied
_KEEP = ("the layer keeps one token, as the baseline writes five other complex signs of GORILA V 286 that have no code "
         "point as one token each (SI-CYP, TA₂-CYP, *304-CYP, *306-CYP+E and *348-CYP: A 533, A 543, A 632, A 636, "
         "A 647), by the user's decision of 2026-10-12")
_GV = "GORILA V 287 numbers the pair as one complex sign, {n}, and GORILA V p. XX defines complex signs as juxtapositions "\
      "of signs that do not form words; "
OPEN_VARIANTS = {
    "HT127a": [{"locus": "line 3 (token 5)", "baseline": "*304+PA-DA-*47-KU", "alternative": "*304+PA | DA-*47-KU",
                "status": "OPEN_INTERPRETATION",
                "source": f"R729: {U9C} splits the group; Younger's commentary proposes ']*304+PA {{*629}} <•> DA-*47-KU[' "
                          "with an editorial divider; GORILA I 218-219, GORILA V 287 ('304+03-01-47-81', a sign group "
                          "under A 629) and Younger's own text (']*304+PA-DA-*47-KU[') write one group"}],
    "HTWa1020": [{"locus": "face α (token 0)", "baseline": "*304+PA-KU-PA", "alternative": "*304+PA | KU-PA",
                  "status": "OPEN_EDITION_VS_YOUNGER",
                  "source": f"R729: Younger prints 'a: *304+PA {{*629}} KU-PA', and Valério reads 'probably *304+PA ... "
                            f"and KU-PA (transaction term?)'; {U9C} splits likewise; GORILA V 287 indexes one sign group "
                            "('304+03-81-03', HT Wa 1020α) and GORILA II 7 marks no division"}],
    "HTWa1021bis": [
        {"locus": "token 0", "baseline": "*304+PA-CYP+D", "alternative": "*304+PA | CYP+D", "status": "OPEN_CONVENTION",
         "source": f"R729: {U9C} writes two tokens, and Younger writes two logograms ('*304+PA {{*629}} *303+D {{*624}} "
                   "3'); " + _GV.format(n="A 631") + _KEEP},
        {"locus": "second element of token 0", "baseline": "CYP+D (*624)",
         "alternative": "*316+D (GORILA A 631: *304+PA beside *316 with D)", "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R729: GORILA V 287 lists HT Wa <1021bis> under A 631 ('304+03''316'D''); A 631's drawing on GORILA "
                   "V p. XXVI and the nodule's drawing on GORILA II 7 give the second sign the hooked top of *316; "
                   "Younger reads *303+D {*624}, citing GORILA II 7's drawing; the record's transcription holds A807 "
                   "where its words and parsedInscription hold A624"}],
    "HTWc3016": [{"locus": "face b (token 1)", "baseline": "*304+PA-CYP+D", "alternative": "*304+PA | CYP+D",
                  "status": "OPEN_CONVENTION",
                  "source": f"R729: {U9C} writes two tokens, and Younger's logogram column has two logograms ('b: "
                            "*304+PA {*629} *303+D {*624}'); " + _GV.format(n="A 630") + _KEEP}],
    "HTWc3017": [
        {"locus": "face b (token 4)", "baseline": "CYP+D-*304+PA", "alternative": "CYP+D | *304+PA",
         "status": "OPEN_CONVENTION",
         "source": f"R729: {U9C} writes two tokens; Younger's logogram column reads 'b: *625 [*303+D {{*624}} *304+PA "
                   "{*629}]'; " + _GV.format(n="A 625") + _KEEP},
        {"locus": "face b, between CYP+D and *304+PA (inside token 4)", "baseline": "no divider",
         "alternative": "word divider (U+10101)", "status": "OPEN_EDITION",
         "source": "R729: GORILA II 77 draws a dot between the two signs, and its normalised text sets there the same "
                   "tick as after RE and after *306 on face a; GORILA V 287 draws the dot inside the complex sign A 625; "
                   "GORILA V 77 (corrigenda to GORILA II) deletes the line label .1-2 and gives face b the apparatus "
                   "'sur [[ ]]'; Younger (*625) and the record's fields have no divider"}],
    "HTWeWc3020": [{"locus": "face b (token 1)", "baseline": "*304+PA-CYP+D", "alternative": "*304+PA | CYP+D",
                    "status": "OPEN_CONVENTION",
                    "source": f"R729: {U9C} writes two tokens, and Younger's logogram column has two logograms ('b: "
                              "*304+PA {*629} *303+D {*624}'); " + _GV.format(n="A 630") + _KEEP}],
}
# R654 variants filed under an id that is not a corpus record -> the records that carry them
VARIANT_RECORDS = {"GO2r/GO2v": ["GO2r"]}
_SORT = ("R729: R635 ordered SigLA's words by the 'line' column of data/external/zolden/sigla_signs.tsv, which takes only "
         "the values 0, 1 and 2 and is not a line number. In SigLA's own order (word_idx, the order of the sign boxes on "
         "its drawings) ")
# notes on R654 open variants; 'layer': the layer's reading where a step rewrote the locus (the step's changelog row
# must end in that reading, and the reading must occur once in transliteratedWords)
VARIANT_NOTES = {
    "APZa2": {"decision": "R636-APZA2",
              "layer": {"step": "A", "reading": ["I-NA-JA-RE-TA-[?]-QA"],
                        "note": "the sign at issue (TA / NU) is the fifth of the merged token. GORILA IV 5 (.2) prints "
                                "I-NA-JA-RE-TA[ ]-QA, with TA underdotted and an open gap between the two fragments "
                                "(HM 2479 and 2480, drawn apart); Younger has three lost signs there (TA [ • • • ]-QA). "
                                "Step A's single [?] for that gap is a lead, not applied"}},
    "GO2r": {"decision": "R635-GO2",
             "note": _SORT + "GO 2a reads RO; KA; SI-TE; SI-RO-PA; KU-SE and GO 2b DA; RE; SE-SI (as sigla_signs.tsv "
                     "renders them, without the three signs SigLA leaves unread). The alternative's order is that sort's. "
                     "On the verso SigLA equals the baseline (DA; RE; SE-SI), so no variant is recorded on GO2v"},
    "KH104": {"decision": "R635-KH104",
              "note": _SORT + "KH 104 reads SE; PA-AB47; DA-RE (as sigla_signs.tsv renders it, without the erasure, the "
                      "unread sign and the logograms and fraction SigLA marks). The alternative's order is that sort's"},
    "KNZa10": {"decision": "R635-KNZA10",
               "layer": {"step": "A", "reading": ["DA-WA-[?]-DU-WA-TO"],
                         "note": "step A joins DA-WA-[?]-DU-WA-TO as GORILA IV 9 (face b) and Younger print it "
                                 "(DA-WA-[·]-DU-WA-TO); SigLA reads the same word, with its third sign unread (sign 4 "
                                 "of face b). GORILA IV 9's continuous copy has no divider between MA and NA, and "
                                 "Younger reads JA-SA-SA-RA-MA-NA across the corner; the baseline, the layer and SigLA "
                                 "separate NA (not applied)"},
               "note": _SORT + "KN Za 10 reads TA-NU-MU-TI; JA-SA-SA-RA-MA (face a) and NA; DA-WA-DU-WA-TO; I-JA (face b), "
                       "as sigla_signs.tsv renders them: the baseline's word order. The alternative's order is that "
                       "sort's"},
    "PE1": {"decision": "R635-PE1",
            "layer": {"step": "F", "reading": ["U-KA-RE", "A-SE-SI-NA"],
                      "note": "step F splits U-KA-RE A-SE-SI-NA without a divider token (Younger prints none). "
                              "Free-standing strokes after RE and after NA are visible in lineara.xyz's facsimile and "
                              "photograph, in SigLA's tracing and in a photograph on Wikimedia Commons (the file 'Linear "
                              "A tablet from Petras, AM Sitia, 258614'). The first edition (Tsipopoulou & Hallager 1996, "
                              "25-30) has not been consulted, so the variant stays open"}},
    "PE2": {"decision": "R635-PE2",
            "layer": {"step": "H", "reading": ["RU-PI-[?]-*305-MI"],
                      "note": "step H marks the lacuna of the glyph field; Younger reads RU-PI[ ]-*305-MI; SigLA reads two "
                              "words there, RU-PI-[?] and SA-*305-MI. PE 2 is not in GORILA (Tsipopoulou & Hallager "
                              "1996, 30-31, after Younger)"}},
    "PK1": {"decision": "R635-PK1",
            "layer": {"step": "A", "reading": ["SI-[?]-NE-TI"],
                      "note": "GORILA I 281 (.1) and Younger read SI-[·]-NE-TI, as step A does; SigLA reads a-[?]-ne-ti "
                              "(A for SI; sigla_signs.tsv renders it A-NE-TI)"}},
}
# R654 variants a later step settled: R654's five fields stay as they are; 'resolution' says how. Guards: R654's
# decision equals the recorded variant; it is open exactly once; the step's changelog row exists; the reading occurs
# once in transliteratedWords and equals the alternative (' · ' read as a token break, '¹⁄₂' as '1/2'), or equals it
# once '-[?]' is removed ('alternative_lost_sign_marked'). 'legacy': the stale translatedWords tokens, checked.
RESOLVED_VARIANTS = {
    "HT107": [{"decision": "R617-HT107", "step": "E", "row": ["numeral_misread", "token 7", "84", "86"], "reading": ["86"],
               "reads": "alternative", "legacy": [7, ["84"]],
               "ref": "R715 NUMERAL_MISREAD, adopted by R716 (step E): GORILA I 175 (.3) prints TE 86; the glyphs encode "
                      "86"}],
    "HT127b": [{"decision": "R617-HT127B", "step": "E", "row": ["numeral_misread", "token 27", "291", "292"],
                "reading": ["292"], "reads": "alternative", "legacy": [27, ["291"]],
                "ref": "R715 NUMERAL_MISREAD, adopted by R716 (step E): GORILA I 219 (.7) prints KU-RO 292. The total counts "
                       "the erased [[KI+MU 14]] of .6 (Younger: 'including ... the erasure in b.6'), which step E removes, "
                       "so the live entries sum to 278 and R654's arithmetic argument does not carry over"}],
    "HT131b": [{"decision": "R617-HT131B", "step": "E", "row": ["numeral_misread", "token 13", "451", "452"],
                "reading": ["452", "¹⁄₂"], "reads": "alternative", "legacy": [13, ["451"]],
                "ref": "R715 NUMERAL_MISREAD, adopted by R716 (step E): GORILA I 227 (.4-5) prints PO-TO-KU-RO []452 J[; "
                       "the glyphs encode 452"}],
    "HT67": [{"decision": "R617-HT67", "step": "E", "row": ["numeral_misread", "token 5", "402", "420"], "reading": ["420"],
              "reads": "alternative", "legacy": [5, ["402"]],
              "ref": "R715 NUMERAL_MISREAD, adopted by R716 (step E): GORILA I 121 (.2) prints ]KU-RO 42̣0[, the 2 "
                     "underdotted (a damaged sign completed by the editors, GORILA I p. XXXIV); Younger 4<u>2</u>0[; "
                     "the glyphs encode 420; no source prints 402"}],
    "HT94b": [{"decision": "R635-HT94B", "step": "A",
               "row": ["illegible_sign_split (merged)", "divider token 25", "RA | DIVIDER | DE-ME-TE", "RA-[?]-DE-ME-TE"],
               "reading": ["RA-[?]-DE-ME-TE"], "reads": "alternative_lost_sign_marked", "legacy": [24, ["RA", DIVIDER,
                                                                                                         "DE-ME-TE"]],
               "ref": "step A (R709 part A); GORILA I 153 (.5; drawing I 152), checked in R729: *86 · RA-[·]-DE-ME-TE 1 "
                      "(DE underdotted); apparatus 'peut-être RA-RI-DE-ME-TE' (RI and DE underdotted); Younger b.4 the "
                      "same, 'or: RA-RI-DE-ME-TE'. SigLA itself reads ra-[?]-de-me-te (sign 19 unread, one word); the "
                      "alternative RA-DE-ME-TE is the zolden table's rendering, which drops unread signs. No theonym "
                      "reading follows"}],
    "TY2": [{"decision": "R617-TY2", "step": "E", "row": ["numeral_misread", "token 22", "82", "84"], "reading": ["84"],
             "reads": "alternative", "legacy": [22, ["82"]],
             "ref": "R715 NUMERAL_MISREAD, TY 2 added by R717 (step E): GORILA I 325 (.3-4) prints 84; the glyphs encode "
                    "84"}],
}
FRACTIONS = {"¹⁄₂": "1/2"}
# GORILA V 266's numbers for the MA+RU monogram, which the type label *559 does not write (layer token indices)
GORILA_NUMBERS = {"source": "GORILA V 266",
                  "HT12": {"token 16 (.4)": "A 559"},
                  "HT24a": {"tokens 1-2 (.1, KI and the monogram)": "A 546", "token 6 (.2)": "A 561",
                            "token 12 (.3)": "A 561", "token 16 (.4)": "A 561", "token 19 (.5)": "A 560"},
                  "KH43": {"token 0 (.1)": "A 562"},
                  "PH3a": {"token 11 (.3)": "A 558"}}
# where the layer and PR #14's build differ on purpose; the census needs every differing record to be listed here
# or to carry an R728 / R729 open variant
NOTES = {
    "HT24a": {"records": ["HT24a"],
              "note": "since R729 the line placement and the monogram glyph follow PR #14 (GORILA I 42-43): the .4 group "
                      "ends line .4 and U+106E2 stands in all five lines, so both glyph strings equal the build's. The "
                      "layer keeps KI as its own token (GORILA I 43's tabular copy sets it after a tick in the word column) "
                      "and labels the monogram *559, with ME joined by '+', where the PR writes GORILA V 266's numbers "
                      "*546 (KI with the monogram), *561 and *560; translatedWords keeps the site's glosses (KI, *560, "
                      "MA-RU-ME)"},
    "MA+RU labels": {"records": ["HT24a", "KH43", "PH3a"],
                     "note": "the PR numbers the monogram per attestation after GORILA V 266 (HT 12 *559, PH 3a *558, "
                             "HT 24a *546 / *561 / *560, KH 43 *562). The layer writes the type label *559 at every "
                             "attestation, with adjuncts joined by '+' (HT 24a *559+ME; KH 43 *559+RE, two glyphs in "
                             "both), by the user's decision of 2026-10-12, and keeps GORILA's numbers in GORILA_NUMBERS: "
                             "the stored glyph is Unicode's A559, and Unicode encodes none of A546, A558, A560, A561 or "
                             "A562. translatedWords keeps the site's glosses (*560, *560-RE, MA-RU-ME)"},
    "R709 part D": {"records": ["HT24a"],
                    "note": "R709 part D files the baseline's *560 in HT 12, HT 24a, KH 43 and PH 3a as "
                            "RESOLVED_LABEL_ERRATUM, because the stored glyph is Unicode's A559. That holds under the "
                            "type-label convention. GORILA V 266 numbers HT 24a .5 A 560, so under GORILA's "
                            "per-attestation numbers *560 is right there (HT 12 is A 559, PH 3a A 558, KH 43 A 562). "
                            "R709's module and report are pinned and unchanged"},
    "erasures": {"records": ["ARKH1b", "ARKH3a", "HT115a", "HT127b", "HT34", "HT36", "HT46b", "HT86b", "KH8", "MA4b",
                             "PKZg22", "ZA21b"],
                 "note": "the PR keeps erased text and marks it [[ ]]; the layer removes it from words and "
                         "transliteratedWords (R709 step B, R715 step E), and translatedWords keeps it unmarked (see "
                         "'translatedWords'). MA 4b's erased number is 137 in the PR; the layer removes the face (after "
                         "R728's note)"},
    "ZAWc2": {"records": ["ZAWc2"],
              "note": "the PR reads A-TI-KA A-DU-KO [[MI]]; in words and transliteratedWords the layer keeps one flagged "
                      "token, A-TI-KA-A-DU-KO-[?] (R709: word division undecided, last sign contested), and translatedWords "
                      "keeps the baseline's two copies (see 'translatedWords') (after R728's note)"},
    "translatedWords": {"records": ["ARKH1b", "ARKH3a", "HT107", "HT115a", "HT12", "HT127b", "HT131b", "HT132", "HT34",
                                    "HT36", "HT46b", "HT67", "HT86b", "HTZd155", "HTZd157+156", "KH8", "MA4b", "PH3a",
                                    "PKZg22", "TY2", "ZA21b", "ZAWc2"],
                        "note": "steps B, C and E corrected transliteratedWords (B and E also words: erased text removed, "
                                "ZA Wc 2's two copies made one flagged token, misread numerals read as their glyphs) and "
                                "left translatedWords with the site's glosses of the baseline readings: the erased text, "
                                "whole tokens or part of a token (ARKH 1b, ARKH 3a, HT 115a, HT 86b, ZA 21b by step B; HT "
                                "127b, HT 34, HT 36, HT 46b, KH 8, MA 4b, PK Zg 22 by step E), ZA Wc 2's two copies, *560 "
                                "/ *904 for the relabelled signs (HT 12, PH 3a, HT 132, HT Zd 155, HT Zd 157+156) and the "
                                "misread numerals (HT 107, HT 67, HT 131b, TY 2, HT 127b). PR #14's build writes its own "
                                "readings into translatedWords (and marks the erased text [[ ]]). R729 changes "
                                "translatedWords only in its own records; the rest is left to a later structural round"},
}
# the build's other changes to step G's records, which are not readings
OUTSIDE = {"KH43": {"imageRightsURL": ["papers/GORILA-Vol3.pdf#page=94", "papers/GORILA-Vol3.pdf#page=95"]}}
# R635-ordered SigLA faces whose variants this module annotates
SIGLA_FACES = {"GO2r": ["GO 2a", "GO 2b"], "KH104": ["KH 104"], "KNZa10": ["KN Za 10a", "KN Za 10b"]}

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _check_tables() -> None:
    for rid, spec in TEXT.items():
        for kind, fields, i, before, after in spec["edits"]:
            if not before or not set(fields) <= set(LISTS):
                raise AssertionError(f"{rid}: an edit replaces nothing or names an unknown field")
            if any(len(t) != len(fields) for t in before + after):
                raise AssertionError(f"{rid}: a token does not have one entry per field")
        if not set(spec["strings"]) <= set(STRINGS):
            raise AssertionError(f"{rid}: unknown glyph string")
    for rid, entries in RESOLVED_VARIANTS.items():
        for e in entries:
            if not (isinstance(e["row"], list) and len(e["row"]) == 4 and isinstance(e["reading"], list)):
                raise AssertionError(f"{rid}: 'row' must be a list of four, 'reading' a list")
            if e["reads"] not in ("alternative", "alternative_lost_sign_marked"):
                raise AssertionError(f"{rid}: unknown 'reads'")
    for key, rids in VARIANT_RECORDS.items():
        if not isinstance(rids, list):
            raise AssertionError(f"{key}: the mapped records must be a list")


_check_tables()


def show(tokens: list) -> str:
    return " ".join(tokens).replace(DIVIDER, "DIVIDER")


def _simulate(rid: str, rec: dict):
    """One record's edits and fragments run on copies, in order: (lists, strings, failures)."""
    spec, bad = TEXT[rid], []
    lists = {f: list(rec.get(f) or []) for f in LISTS}
    for kind, fields, i, before, after in spec["edits"]:
        for col, f in enumerate(fields):
            want, got = [t[col] for t in before], lists[f][i:i + len(before)]
            if got != want:
                bad.append(f"{rid}.{f}[{i}:{i + len(before)}] expected {want!r}, found {got!r}")
        if bad:
            break
        for col, f in enumerate(fields):
            lists[f][i:i + len(before)] = [t[col] for t in after]
    strings = {f: rec.get(f) or "" for f in STRINGS}
    for f, reps in spec["strings"].items():
        for old, new in reps:
            if strings[f].count(old) != 1:
                bad.append(f"{rid}.{f}: the fragment {old!r} occurs {strings[f].count(old)} times")
                break
            strings[f] = strings[f].replace(old, new, 1)
    return lists, strings, bad


def record_guards(rid: str, rec: dict) -> list:
    """The failures of one record against the tokens and fragments its edits expect (empty when all hold)."""
    return _simulate(rid, rec)[2]


def guards(base: dict) -> list:
    """The baseline-anchored records (after_steps []): every edit's expected baseline tokens and fragments. The other
    records are guarded inside R710's build, where step G runs."""
    bad = []
    for rid in sorted(TEXT):
        if not TEXT[rid]["after_steps"]:
            bad += record_guards(rid, base[rid]) if rid in base else [f"{rid}: not in the baseline"]
    return bad


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's corrections in place. Returns the log entries [(kind, locus, before, after, ref)]; a
    parsedInscription and transcription with the same fragment list share one row, as in R728."""
    lists, strings, bad = _simulate(rid, rec)
    if bad:
        raise AssertionError("; ".join(bad))
    spec, log = TEXT[rid], []
    for kind, fields, i, before, after in spec["edits"]:
        col = fields.index("transliteratedWords") if "transliteratedWords" in fields else 0
        locus = f"token {i}" if len(before) == 1 else f"tokens {i}-{i + len(before) - 1}"
        if fields != LISTS:
            locus = f"{', '.join(fields)} {locus}"
        log.append((kind, locus, show([t[col] for t in before]), show([t[col] for t in after]), spec["ref"]))
    reps = spec["strings"]
    groups = ([("parsedInscription, transcription", reps["parsedInscription"])]
              if reps and reps.get("parsedInscription") == reps.get("transcription")
              else [(f, reps[f]) for f in STRINGS if f in reps])
    for locus, rr in groups:
        for old, new in rr:
            log.append((spec.get("string_kind", "glyph_string"), locus, old, new, spec["ref"]))
    for kind, fields, *_ in spec["edits"]:
        for f in fields:
            rec[f] = lists[f]
    for f in reps:
        rec[f] = strings[f]
    return log


def _variant(d) -> dict:
    """An R654 decision as R710 records an open variant."""
    return {"locus": d.locus, "baseline": d.baseline, "alternative": d.alternative, "status": d.status, "source": d.source}


def _occurs_once(tokens: list, reading: list) -> bool:
    n = len(reading)
    return len([i for i in range(len(tokens) - n + 1) if tokens[i:i + n] == reading]) == 1


def annotate(corpus: dict, variants: dict, log_rows: list, decisions: list):
    """R729's annotation pass, run by R710's build after step H, once the R654 and R728 variants are merged. Adds R729's
    open variants, puts the variants filed under a non-record id on their records (any other non-record id raises),
    writes the notes, and moves the settled R654 variants to resolved_variants. Returns (variants, resolved)."""
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    dec = {d.decision_id: d for d in decisions}
    rows = {tuple(r[:6]) for r in log_rows}
    for rid, vs in OPEN_VARIANTS.items():
        variants[rid] = variants.get(rid, []) + copy.deepcopy(vs)
    for key, rids in VARIANT_RECORDS.items():
        if key not in variants:
            raise AssertionError(f"R729: no open variant is filed under {key!r}")
        vs = variants.pop(key)
        for rid in rids:
            variants[rid] = variants.get(rid, []) + copy.deepcopy(vs)
    stray = sorted(k for k in variants if k not in corpus)
    if stray:
        raise AssertionError(f"R729: open variants filed under ids that are not records: {stray}")
    for rid, spec in VARIANT_NOTES.items():
        v = _variant(dec[spec["decision"]])
        hits = [x for x in variants.get(rid, []) if {k: x.get(k) for k in v} == v]
        if len(hits) != 1:
            raise AssertionError(f"R729 {rid}: {spec['decision']} is open {len(hits)} times")
        if "layer" in spec:
            lay = spec["layer"]
            after = " ".join(lay["reading"])
            if not any(r[0] == rid and r[1] == lay["step"] and r[5] == after for r in log_rows):
                raise AssertionError(f"R729 {rid}: no step {lay['step']} row ends in {after!r}")
            if not _occurs_once(corpus[rid].get("transliteratedWords") or [], lay["reading"]):
                raise AssertionError(f"R729 {rid}: {after!r} does not occur once in transliteratedWords")
            hits[0]["layer"] = {"round": "R729", "step": lay["step"], "reading": after, "note": lay["note"]}
        if "note" in spec:
            hits[0]["note"] = spec["note"]
    resolved = {}
    for rid, entries in sorted(RESOLVED_VARIANTS.items()):
        for e in entries:
            d = dec[e["decision"]]
            v = _variant(d)
            if d.record_id != rid or d.decision_class != "OPEN_VARIANT":
                raise AssertionError(f"R729 {rid}: {e['decision']} is not an open variant of this record")
            if variants.get(rid, []).count(v) != 1:
                raise AssertionError(f"R729 {rid}: {e['decision']} is not open exactly once")
            if (rid, e["step"], *e["row"]) not in rows:
                raise AssertionError(f"R729 {rid}: the step {e['step']} row {e['row']} is not in the change log")
            rec = corpus[rid]
            if not _occurs_once(rec.get("transliteratedWords") or [], e["reading"]):
                raise AssertionError(f"R729 {rid}: the reading does not occur once in transliteratedWords")
            text = " ".join(FRACTIONS.get(t, t) for t in e["reading"])
            alt = d.alternative.replace(" · ", " ")
            if (text if e["reads"] == "alternative" else text.replace("-[?]", "")) != alt:
                raise AssertionError(f"R729 {rid}: {text!r} is not R654's alternative {d.alternative!r}")
            i, old = e["legacy"]
            if (rec.get("translatedWords") or [])[i:i + len(old)] != old:
                raise AssertionError(f"R729 {rid}: translatedWords[{i}] is not {old!r}")
            variants[rid].remove(v)
            if not variants[rid]:
                del variants[rid]
            where = f"token {i}" if len(old) == 1 else f"tokens {i}-{i + len(old) - 1}"
            resolved.setdefault(rid, []).append({**v, "resolution": {
                "round": "R729", "decision": e["decision"], "step": e["step"], "reading": " ".join(e["reading"]),
                "reads": e["reads"], "ref": e["ref"],
                "translatedWords": f"still '{show(old)}' at {where}: a legacy field, not updated by steps A-E"}})
    return variants, resolved


# ---------------------------------------------------------------------------- checks against the PR build

def read_build(path: Path) -> dict:
    """The PR build's inscriptions map, parsed with the repository's reader (tools/lineara_js_to_json.py)."""
    spec = importlib.util.spec_from_file_location("lineara_js_to_json_r729", ROOT / "tools" / "lineara_js_to_json.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.extract_map(path.read_text(encoding="utf-8"), "inscriptions", duplicate_policy="error")


def h_undo(log_rows: list) -> dict:
    """{(record, token index): the token before step H marked it}, from the change log."""
    return {(r[0], int(r[3].split()[-1])): r[4] for r in log_rows if r[1] == "H"}


def without_h(rid: str, rec: dict, undo: dict) -> dict:
    out = {f: rec.get(f) for f in TEXT_FIELDS}
    out["transliteratedWords"] = [undo.get((rid, i), t) for i, t in enumerate(rec.get("transliteratedWords") or [])]
    return out


def _explained(rid: str, layer: dict) -> list:
    why = [k for k, n in NOTES.items() if rid in n["records"]]
    if any(v.get("source", "").startswith(("R728:", "R729:"))
           for v in (layer[rid].get("r710") or {}).get("open_variants", [])):
        why.append("open_variant")
    return why


def build_check(base: dict, layer: dict, build: dict, undo: dict) -> dict:
    """Step G's records in the regenerated layer against the PR build (transliteratedWords without step H's marks),
    and the other fields the build moves for them."""
    text = {}
    for rid in sorted(TEXT):
        rec = without_h(rid, layer[rid], undo)
        diff = [f for f in TEXT_FIELDS if rec[f] != build[rid].get(f)]
        text[rid] = {"equal": not diff, "fields_differ": diff, "explained_by": _explained(rid, layer) if diff else []}
    other = {}
    for rid in sorted(TEXT):
        diff = {k: [base[rid].get(k), build[rid].get(k)] for k in sorted(set(base[rid]) | set(build[rid]))
                if k not in TEXT_FIELDS and base[rid].get(k) != build[rid].get(k)}
        if diff:
            other[rid] = diff
    return {"text": text, "other_fields_moved_by_the_build": other, "other_fields_as_recorded": other == OUTSIDE,
            "unexplained": [rid for rid, t in text.items() if not t["equal"] and not t["explained_by"]]}


def census(base: dict, build: dict, layer: dict, undo: dict) -> dict:
    """Every record whose text the PR build changes against the baseline: what the layer does with it (step G, step F,
    an earlier step, only an open variant, nothing) and whether the layer now equals the build. A record that differs
    must be listed in NOTES or carry an R728 / R729 open variant."""
    out = {"G": [], "F": [], "earlier_steps": {}, "open_variant": [], "none": [], "equal_to_build": [],
           "differs": {}, "unexplained": []}
    for rid in sorted(base):
        if all(base[rid].get(f) == build.get(rid, {}).get(f) for f in TEXT_FIELDS):
            continue
        ann = layer[rid].get("r710") or {}
        classes = [c for c in ann.get("corrections", []) if c not in ("H", "M")]
        if "G" in classes:
            out["G"].append(rid)
        elif "F" in classes:
            out["F"].append(rid)
        elif classes:
            out["earlier_steps"][rid] = classes
        elif ann.get("open_variants"):
            out["open_variant"].append(rid)
        else:
            out["none"].append(rid)
        rec = without_h(rid, layer[rid], undo)
        diff = [f for f in TEXT_FIELDS if rec[f] != build[rid].get(f)]
        if not diff:
            out["equal_to_build"].append(rid)
            continue
        why = _explained(rid, layer)
        out["differs"][rid] = {"fields": diff, "explained_by": why}
        if not why:
            out["unexplained"].append(rid)
    return out


def translated_words_residue(base: dict, layer: dict, undo: dict) -> dict:
    """Records an earlier step corrected (F and G aside, which set translatedWords themselves): those whose
    translatedWords has a different length from words, and those in step that keep, at a token a step corrected, the
    gloss of the baseline reading."""
    out_of_step, stale = {}, {}
    for rid, rec in layer.items():
        classes = [c for c in (rec.get("r710") or {}).get("corrections", []) if c not in ("H", "M")]
        if not classes or "F" in classes or "G" in classes:
            continue
        key = "+".join(classes)
        trw, words = rec.get("translatedWords") or [], rec.get("words") or []
        if len(trw) != len(words):
            out_of_step.setdefault(key, []).append(rid)
            continue
        tw = without_h(rid, rec, undo)["transliteratedWords"]
        btw, btr = base[rid].get("transliteratedWords") or [], base[rid].get("translatedWords") or []
        if len(btw) != len(tw) or len(btr) != len(trw):
            continue
        pos = [i for i in range(len(tw)) if tw[i] != btw[i] and trw[i] == btr[i]]
        if pos:
            stale.setdefault(key, []).append(rid)
    return {"out_of_step": {k: sorted(v) for k, v in sorted(out_of_step.items())},
            "stale_in_place": {k: sorted(v) for k, v in sorted(stale.items())},
            "n_out_of_step": sum(len(v) for v in out_of_step.values()),
            "n_stale_in_place": sum(len(v) for v in stale.values())}


def sigla_orders(decisions: list | None = None) -> dict:
    """SigLA's words for the faces R635 ordered, from data/external/zolden/sigla_signs.tsv: in R635's order (by the
    0/1/2 'line' column, then word_idx) and in SigLA's own order (word_idx). With R654's decisions, whether R635's
    order reproduces each variant's alternative."""
    with SIGLA_SIGNS.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    out = {"line_values": sorted({r["line"] for r in rows})}
    alt = {}
    if decisions is not None:
        alt = {rid: next(d.alternative for d in decisions if d.decision_id == VARIANT_NOTES[rid]["decision"])
               for rid in SIGLA_FACES}

    def words(face: str, key) -> list:
        ws = collections.defaultdict(list)
        for r in rows:
            if r["doc"] == face:
                ws[key(r)].append((int(r["pos"]), r["reading"].strip().upper() or r["code"].strip()))
        return ["-".join(x for _, x in sorted(v)) for _, v in sorted(ws.items())]

    for rid, faces in SIGLA_FACES.items():
        out[rid] = {"r635_order": "; ".join(w for f in faces for w in words(f, lambda r: (int(r["line"]),
                                                                                      int(r["word_idx"])))),
                    "sigla_order": "; ".join(w for f in faces for w in words(f, lambda r: int(r["word_idx"])))}
        if alt:
            out[rid]["r635_order_is_r654_alternative"] = out[rid]["r635_order"] == alt[rid]
    return out


# ---------------------------------------------------------------------------- main

def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    w("=" * 78)
    w("R729 -- WHAT R728 LEFT OPEN, AS DATA (post hoc)")
    w("=" * 78)
    w()
    bad = guards(base)
    anchored = [rid for rid in sorted(TEXT) if not TEXT[rid]["after_steps"]]
    w(f"GUARDS   baseline-anchored ({', '.join(anchored)}): {'all hold' if not bad else 'FAIL: ' + '; '.join(bad)}; "
      f"the others are guarded inside R710's build, where step G runs")
    if bad:
        raise SystemExit("the baseline differs from the tokens R729 was written against")
    r710 = _load("r710_for_r729", "analysis/r710_current_corpus.py")
    _, layer, log, *_ = r710.build()
    pre = r710.build(with_r729=False)[1]
    undo = h_undo(log.rows)
    rows_g = [r for r in log.rows if r[1] == "G"]
    w()
    w(f"CORRECTIONS ({len(TEXT)} records, {len(rows_g)} rows; adopted into the current corpus as R710's step G):")
    for rid in sorted(TEXT):
        for _, _, kind, locus, before, after, _ in [r for r in rows_g if r[0] == rid]:
            w(f"  {rid:<9} {kind:<31} {locus:<44} '{before}' -> '{after}'".replace("\n", "/").replace(LACUNA, "[?]"))
        w(f"            tokens {len(pre[rid]['words'])} -> {len(layer[rid]['words'])}; [{TEXT[rid]['ref']}]")
    w()
    w(f"OPEN VARIANTS (R729: {sum(len(v) for v in OPEN_VARIANTS.values())} in {len(OPEN_VARIANTS)} records; not applied):")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            w(f"  {rid:<12} {v['locus']}: {v['baseline']} (kept) / {v['alternative']} ({v['status']})")
    w(f"R654 VARIANT ON A NON-RECORD ID: {', '.join(f'{k} -> {v}' for k, v in VARIANT_RECORDS.items())}")
    w(f"NOTES ON OPEN VARIANTS: " + "; ".join(f"{rid} ({d['decision']}: " + ", ".join(
        x for x in (f"layer, step {d['layer']['step']}" if 'layer' in d else '', 'note' if 'note' in d else '') if x)
        + ")" for rid, d in sorted(VARIANT_NOTES.items())))
    w(f"RESOLVED (moved to resolved_variants): " + "; ".join(
        f"{rid} {e['decision']} by step {e['step']}" for rid, es in sorted(RESOLVED_VARIANTS.items()) for e in es))
    ann = {rid: rec["r710"] for rid, rec in layer.items() if "r710" in rec}
    n_open = sum(len(a.get("open_variants", [])) for a in ann.values())
    n_open_recs = sum(1 for a in ann.values() if a.get("open_variants"))
    n_res = sum(len(a.get("resolved_variants", [])) for a in ann.values())
    w(f"LAYER    open variants {n_open} in {n_open_recs} records; resolved {n_res} in "
      f"{sum(1 for a in ann.values() if a.get('resolved_variants'))} records")
    layer_json = json.dumps(layer, ensure_ascii=False, indent=0) + "\n"           # R710's serialisation
    committed = CURRENT.exists() and CURRENT.read_text(encoding="utf-8") == layer_json
    layer_sha = hashlib.sha256(layer_json.encode("utf-8")).hexdigest()
    w(f"         R710's build sha256 {layer_sha[:16]}...; the committed layer is this build: {committed}")
    sig = sigla_orders(r710.r654d.DECISIONS)
    w()
    w(f"SIGLA ORDER (data/external/zolden/sigla_signs.tsv; 'line' takes the values {', '.join(sig['line_values'])}):")
    for rid in SIGLA_FACES:
        w(f"  {rid:<7} R635's order: {sig[rid]['r635_order']} (R654's alternative: "
          f"{'yes' if sig[rid]['r635_order_is_r654_alternative'] else 'NO'})")
        w(f"          SigLA's own:  {sig[rid]['sigla_order']}")
    res = translated_words_residue(base, layer, undo)
    w()
    w(f"TRANSLATEDWORDS on the layer (F and G records aside): {res['n_out_of_step']} records out of step "
      f"({', '.join(f'{k} {len(v)}' for k, v in res['out_of_step'].items())}); {res['n_stale_in_place']} more keep a "
      f"stale gloss in place ({', '.join(f'{k} {len(v)}' for k, v in res['stale_in_place'].items())})")
    w()
    check = cen = None
    if BUILD.exists():
        digest = hashlib.sha256(BUILD.read_bytes()).hexdigest()
        if digest != BUILD_SHA256:
            raise SystemExit(f"{BUILD}: sha256 {digest} differs from the recorded build")
        build = read_build(BUILD)
        check = build_check(base, layer, build, undo)
        cen = census(base, build, layer, undo)
        if check["unexplained"] or not check["other_fields_as_recorded"] or cen["unexplained"]:
            raise SystemExit("the layer differs from the PR build where nothing explains it")
    else:
        w(f"PR BUILD not present ({BUILD}); the recorded check stands")
        prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
        check, cen = prev.get("build_check"), prev.get("census")
    if check:
        eq = [rid for rid, t in check["text"].items() if t["equal"]]
        w(f"PR BUILD sha256 {BUILD_SHA256[:16]}...: step G's records equal to the build: {', '.join(eq) or 'none'}; "
          "differ, explained: " + "; ".join(f"{rid} ({', '.join(t['fields_differ'])}: {', '.join(t['explained_by'])})"
                                            for rid, t in check["text"].items() if not t["equal"]))
        w(f"         other fields the build moves are the recorded ones: {check['other_fields_as_recorded']}")
    if cen:
        n = len(cen["equal_to_build"]) + len(cen["differs"])
        w()
        w(f"CENSUS   the build's text differs from the baseline in {n} records; the layer now equals the build in "
          f"{len(cen['equal_to_build'])} of them (step H's damage marks set aside):")
        w(f"  step G: {', '.join(cen['G'])}; step F: {len(cen['F'])}; earlier steps: {len(cen['earlier_steps'])}; only an "
          f"open variant: {', '.join(cen['open_variant'])}; nothing: {', '.join(cen['none']) or 'none'}")
        by = collections.defaultdict(list)
        for rid, d in cen["differs"].items():
            by[" + ".join(d["explained_by"])].append(rid)
        for k, v in sorted(by.items()):
            w(f"  differs, explained by {k}: {', '.join(v)}")
        for k, note in NOTES.items():
            w(f"    {k}: {note['note']}")
        w(f"  unexplained: {', '.join(cen['unexplained']) or 'none'}")
    result = {"round": "r729", "post_hoc": True, "pr": "mwenge/lineara.xyz#14", "build_sha256": BUILD_SHA256,
              "text": TEXT, "open_variants": OPEN_VARIANTS, "variant_records": VARIANT_RECORDS,
              "variant_notes": VARIANT_NOTES, "resolved_variants": RESOLVED_VARIANTS, "notes": NOTES,
              "gorila_numbers": GORILA_NUMBERS, "outside": OUTSIDE,
              "g_rows": [list(r) for r in rows_g],
              "g_records": {rid: {f: layer[rid].get(f) for f in TEXT_FIELDS} for rid in sorted(TEXT)},
              "sigla_orders": sig, "translated_words": res, "build_check": check, "census": cen,
              "layer": {"sha256": layer_sha, "committed": committed},
              "input_hashes": {"baseline": text_sha(BASELINE), "sigla_signs": text_sha(SIGLA_SIGNS)}}
    result = json.loads(json.dumps(result, ensure_ascii=False))           # tuples as lists, as the report stores them
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
