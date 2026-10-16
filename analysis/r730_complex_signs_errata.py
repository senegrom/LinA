"""
R730 -- GORILA COMPLEX SIGNS AND R729'S LEADS, AS DATA (post hoc)
=================================================================

Why. GORILA V numbers A 501-A 664 as complex signs: ligatures or juxtapositions of signs that do not form sign groups
worth words (GORILA V p. XX). Two independent censuses of them against the current corpus (GORILA V's index, 443
attestations; Younger's numbers and SigLA's boxes, 451) found the same seven tokens in seven records that the layer
wrote as hyphenated syllabic words, so that every syllabic word filter counted them: TY 3a NE-KI (A 514), HT 93a
GRA-PA₃ (A 577), HT 24b *539-*118 and HT 38 *554-*118 (A 539 and A 554, each beside the separate logogram *118), KH Wc
2054 and 2055 *805-MI (A 605) and KH Wc 2065 *805-*351 (A 607). The same pages settle R729's smaller leads. An
investigation (two censuses, a synthesis, two sceptics per change) and the user's decisions of 2026-10-12 and
2026-10-14 decide how the current corpus treats them. This module records the outcome as data. R710's step G2, after G
and before H, applies the text corrections; R710's annotation pass records the rest.

What is recorded.
  TEXT (step G2), 58 records. Each names the earlier steps that touched it (after_steps). Edits run in the order listed;
  each names the tokens it expects in the lists it touches, at the index those lists have when it runs. The glyph
  strings change by named fragments, each of which must occur exactly once. Every G2 record ends with its three token
  lists in step (words, transliteratedWords, translatedWords: the same length, dividers and line breaks at the same
  indices), as F and G records do; translatedWords takes the site's own glosses (for a relabelled sign, the site's
  gloss, usually its old label, as R729 kept KH 43's *560-RE; NOTES['translatedWords']).
    R730-01  a GORILA complex sign made only of syllabograms is one '+' token (the user's decision of 2026-10-12):
             TY 3a NE+KI+[ ] (A 514, with GORILA's lost element), KH Wc 2054 and 2055 *805+MI (A 605), KH Wc 2065
             *805+*351 (A 607), HT 24b SI+ME+KI (A 531), KH 74's split-off *805+MI, KH 94 QA+[?]+PU.
    R730-02  HT 93a GRA+PA3 (A 577), keeping both glyphs (the user's decision of 2026-10-14).
    R730-15  '+' replaces the hyphen in the 19 complex-sign tokens that contain a logogram (the user's decision of
             2026-10-14); each stays one token. Each was checked against the two censuses' merged table and GORILA V's
             table and index: all 19 are complex signs there (A 507, 517 three times, 518, 522 twice, 533, 543, 593,
             625, 630 twice, 631, 632, 635, 636, 639, 647), none a sign group, so none was dropped.
    R730-03  twelve tokens that join a complex sign, or a sign, to an item that GORILA's tabular copy sets apart and
             GORILA V indexes apart become two tokens. GORILA V's numbering governs over the tabular copies' columns
             (V p. XX: a complex sign may be a mere juxtaposition of signs): R730-15's tokens stay one token where the
             tabular copy sets their parts in two columns (NOTES['complex signs']).
    R730-04  HT 23a's two cups and HT 82's vase take the glyphs every source's reading gives.
    R730-05  TY 3a .7 is the complex logogram KI+[ ] (A 544).
    R730-06  fifteen labels that contradict the stored glyph's GORILA formula and Younger follow the glyph.
    R730-07  AP Za 2's two step-A merges are undone: GORILA IV 5 prints an open gap between two fragments.
    R730-08  HT 127a line .3's numeral carries the break GORILA I 219 prints after it (a glyph-field-only erratum:
             numerals keep their damage in the glyph field, so transliteratedWords and translatedWords stay '1').
    R730-09  HT 23b.1's divider, which GORILA I 41, GORILA V 71 and Younger print and every field of the record lacks
             (HT 24a's three dividers, HT 14.3's, HT 16.4's and HT 121.1's, which only GORILA prints, are open
             variants).
    R730-12  words that run across a corner or face break of a stone are one token, as lineara.xyz encodes KO Za 1 (the
             user's decision of 2026-10-14): the token sits on the face line that holds most of its signs, the divider
             after it stays with it, parsedInscription follows the token lists, and only the transcription keeps the
             physical break; translatedWords drops the second part's gloss and keeps the first part's (KN Za 10, PK Za
             11 b-c, PK Za 14, IO Za 16, IO Za 12).
    R730-13  IO Za 2's step-A merge is undone (a partly preserved divider, not a lost sign; the user's decision of
             2026-10-14); its transcription loses a duplicated TU glyph.
    HT 27b   step A's '[?]-GRA' is undone: Younger's '[•]' there is a divider restored between spaces, not a sign.
    HT 140   step A's 'U-*34-SI-[?]' is undone, by the same rule: GORILA I 237 sets the traces after the word in its
             divider column, and Younger reads a divider there.
  OPEN_VARIANTS: 20 readings that the printed pages do not settle, recorded and not applied (R730-14 and the variants
    the decisions add: KH 94's A 510, KH Wa 1001/1002's first component, HT 24a's, HT 14's, HT 16's and HT 121's
    dividers, PH Wc 37, 39 and 40).
  VARIANT_NOTES: AP Za 2's and KN Za 10's R654 variants get a 'layer' entry for the layer's new reading; it supersedes
    R729's.
  R729_VARIANT_LAYERS: R729's six open variants on the four roundel and nodule pairs, whose token G2 writes with '+',
    get a 'layer' entry too ('layer' wherever an earlier step or G2 rewrote a variant's locus).
  RESOLVED_VARIANTS: KN Za 10's R654 variant R635-KNZA10 (step A settled DA-WA, G2 settles NA's place, and the word
    order is R635's sort artefact).
  NOTES: the conventions, where the layer and PR #14's build still differ on purpose, and leads. GORILA_NUMBERS: GORILA
    V's numbers for the complex-sign tokens whose labels do not write them. OUTSIDE: the build's other changes to G2's
    records, which are links, not readings.
  Not applied: HT 24a's three dividers, which only GORILA prints (an open variant: R730 records as open variants the
    GORILA-against-Younger disagreements it examined and could not settle, and corrects only where GORILA and Younger
    agree against the record); KH 43's lineation (the token lists follow the tabular rows; the transcription
    gives the physical line); U+106F0 (A577) in HT 93a's glyph fields (the user's decision: both glyphs stay); MA 4a's
    first sign as a lost sign (GORILA I 273's bracket-shaped sign is its TA); KH 103, PE Ws and PE Wy 5 (post-GORILA,
    edition not read); A805 as *301 and A806 as *316+RO (labels follow the stored glyph, R709 part C); step H's brackets
    on logograms and at restoration brackets (documented in NOTES, for a later round behind its own flag).
Census (main()): (1) the GORILA V attestations of the printed census (LINA_R730_CENSUS, a local transcription of
  GORILA V's index; the recorded census stands where it is absent), mapped onto the new layer: no complex sign is still a
  multi-sign syllabic word for the standard filter (R687/R692/R698) or R705's lexicon, except the GORILA sign group HT 34
  SI-*516; (2) every record whose text differs from PR #14's build (step H's marks set aside): each is explained by
  R729's or R730's NOTES or by an R728, R729 or R730 open variant.

Claim ceiling. Errata of the digital transcription against its printed editions and its own fields, a writing
convention the user decided, and bookkeeping of open variants. No reading, value, name or affiliation beyond the listed,
individually sourced corrections. GORILA (© École française d'Athènes) is cited by page; no image is committed. Post hoc:
nothing here was pre-registered.
Usage: r730_complex_signs_errata.py (the PR build is read from LINA_PR14_BUILD, default
data/intake/local/lineara_pr14/LinearAInscriptions.js; the printed census from LINA_R730_CENSUS, default
data/intake/local/r730/r730_census_printed_attestations.tsv; each is used when it exists). Standard library only;
deterministic.
"""
from __future__ import annotations

import collections
import copy
import csv
import hashlib
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
OUT_DIR = ROOT / "reports" / "r730"
OUT_JSON = OUT_DIR / "complex_signs_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r730_complex_signs_errata_results.txt"
BUILD = Path(os.environ.get("LINA_PR14_BUILD", ROOT / "data" / "intake" / "local" / "lineara_pr14" /
                            "LinearAInscriptions.js"))
BUILD_SHA256 = "2e191de5846ce51a087f9f44ce06536b2c05f381477691522c56fcd6a48a1a3f"     # R728's build of PR #14
CENSUS_TSV = Path(os.environ.get("LINA_R730_CENSUS", ROOT / "data" / "intake" / "local" / "r730" /
                                 "r730_census_printed_attestations.tsv"))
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
# syllabograms (lineara.xyz's labels)
A, DI, DU, I, JA, KA, KI, KO, KU = ("\U00010607", "\U00010606", "\U0001062C", "\U0001061A", "\U00010631", "\U0001063E",
                                    "\U00010638", "\U0001063A", "\U00010642")
MA, ME, MI, NA, NI, PA3, PI, PO = ("\U00010641", "\U0001060B", "\U0001063B", "\U00010605", "\U0001061D", "\U00010630",
                                   "\U00010622", "\U0001060A")
QA, RA, RE, RU, SA, SI, TA, TE = ("\U0001060C", "\U00010634", "\U00010619", "\U00010618", "\U0001061E", "\U00010624",
                                  "\U00010633", "\U00010603")
TU, U, WA, ZE = "\U00010639", "\U00010609", "\U0001062E", "\U0001063C"
X34 = "\U0001061F"                                              # *34
# logograms and signs written by number
GRA, VIN, CYP = "\U00010649", "\U0001064D", "\U00010657"
X118, X304, X805 = "\U00010648", "\U00010658", "\U00010765"     # *118, *304, *805
# complex signs that have a code point (LINEAR A SIGN Annn)
A508, A509, A510 = "\U000106B9", "\U000106BA", "\U000106BB"
A529, A531, A532, A539, A541, A554 = "\U000106C9", "\U000106CB", "\U000106CC", "\U000106D2", "\U000106D4", "\U000106DE"
A568, A578, A582, A602 = "\U000106E7", "\U000106F1", "\U000106F5", "\U00010705"
A628, A638, A653 = "\U0001071C", "\U00010720", "\U0001072B"
N1, N10 = "\U00010107", "\U00010110"
USER12 = "the user's decision of 2026-10-12"
USER14 = "the user's decision of 2026-10-14"


def both(old: str, new: str) -> dict:
    """The same fragment replacement in parsedInscription and transcription."""
    return {"parsedInscription": [(old, new)], "transcription": [(old, new)]}


def _relabel(kind: str, i: int, old: str, new: str) -> tuple:
    return (kind, TL, i, [(old,)], [(new,)])


# ---------------------------------------------------------------------------- step G2: the text corrections
# record -> changes: the R730 change ids; after_steps: the correction classes earlier steps logged for it (M aside),
# checked when G2 runs; edits: [(kind, fields, index, [before tuples], [after tuples])], one tuple entry per field, run in
# order; strings: {field: [(old fragment, new fragment)]}; string_kind: the log kind of the string rows (default
# 'glyph_string'); ref: the sources, short; evidence: what they show.
_LOGO = ("GORILA V's table and index number the token as one complex sign that contains a logogram and has no code point "
         "({n}). R729 kept the baseline's hyphen; by the user's decision of 2026-10-14 '+' replaces it, and the token stays "
         "one token. Only transliteratedWords changes; translatedWords keeps the site's gloss. The syllabic filters "
         "already rejected the token; R727's word test, which needs a hyphen, counted it")
TEXT = {
    # ---- R730-01, R730-05: TY 3a
    "TY3a": {
        "changes": ["R730-01", "R730-05"], "after_steps": ["A"],
        "edits": [
            _relabel("complex_sign_not_a_word", 8, "NE-KI", "NE+KI+[ ]"),
            _relabel("complex_logogram_label", 60, "KI", "KI+[ ]"),
            ("glosses_in_step", TR, 24, [(DIVIDER,)], []),
        ],
        "strings": {},
        "ref": "GORILA I 326-327 (drawing; both copies draw .1-2's KI with a lost element at its upper right, and the "
               "tabular copy sets NE left of the logogram column; .7 ]KI+[ ] 5 in the logogram column); GORILA V p. XX, "
               "XXIV, 181 and 248 (A 514 '24''[ ]67' at TY 3a.1-2; A 544 ']67+[ ]' "
               "at TY 3a.7); Younger TY 3 a.1-2 ('NE KI+[ ] 5') and a.7 (']KI+[ ] 5'), both in the logogram column; SigLA "
               "TY 3a (occ 6 A514, 'Logogram?'; occ 37 AB67, logogram, unsure); " + USER12,
        "evidence": "GORILA V 181 and 248 number the group of TY 3a .1-2 A 514, '24''[ ]67': NE beside KI with a lost "
                    "element at its upper right, which GORILA I 327 draws in both copies; it is attested only here. "
                    "Younger's logogram column has one entry, 'NE KI+[ ] 5'. With a hyphen, NE-KI was a two-sign word for "
                    "every syllabic filter. By the user's decision it is one '+' token; the label adds GORILA's and "
                    "Younger's lost element, as .7 does (A 544 ']67+[ ]', GORILA V 248; Younger ']KI+[ ] 5' in the "
                    "logogram column), written as the layer writes KU+[ ], DU+[ ] and E+[ ]. Step H no longer brackets .7's "
                    "KI. Neither A 514 nor A 544 has a code point (GORILA_NUMBERS). translatedWords keeps the site's glosses "
                    "(NE-KI, KI) and drops step A's stale divider gloss at token 24, so the three lists are in step (67). "
                    "GORILA I 327's tabular copy sets NE apart from the logogram column, and NE ends line .1 while KI+[ ] "
                    "begins .2 (GORILA V's locus TY 3a.1-2): an open variant"},
    # ---- R730-01: syllabogram-only complex signs
    "KHWc2054": {
        "changes": ["R730-01"], "after_steps": [],
        "edits": [_relabel("complex_sign_not_a_word", 0, "*805-MI", "*805+MI")], "strings": {},
        "ref": "GORILA III 134; GORILA V p. XX, XXV, 254 and 283 (A 605 '301''73' at KH 74.2, Wc 2054, 2055); Younger KH Wc "
               "2054 ('*301+MI {*605; cf. *553}'); SigLA A605; lineara.xyz's ideograms.js ('*301+MI' for A805 MI); " + USER12,
        "evidence": "GORILA V 283 numbers the roundel's sign A 605, '301''73': the R-shaped 301 beside MI, as GORILA III 134 "
                    "draws it. Younger reads '*301+MI {*605}' and SigLA A605. With a hyphen, *805-MI was a two-sign word for "
                    "every syllabic filter. The label keeps *805, the stored glyph's label (R709 part C), joined to MI by "
                    "'+'; A 605 has no code point (GORILA_NUMBERS). translatedWords keeps the site's gloss, *805-MI"},
    "KHWc2055": {
        "changes": ["R730-01"], "after_steps": [],
        "edits": [_relabel("complex_sign_not_a_word", 0, "*805-MI", "*805+MI")], "strings": {},
        "ref": "GORILA III 134; GORILA V p. XX, XXV, 254 and 283 (A 605 '301''73'); Younger KH Wc 2055 ('*301+MI {*605}'); "
               "SigLA A605; " + USER12,
        "evidence": "As KH Wc 2054: one complex sign, A 605 (GORILA V 283), written *805+MI"},
    "KHWc2065": {
        "changes": ["R730-01"], "after_steps": [],
        "edits": [_relabel("complex_sign_not_a_word", 0, "*805-*351", "*805+*351")], "strings": {},
        "ref": "GORILA III 138; GORILA V p. XX, XXV, 283 and 305 (A 607 '301''351'); Younger KH Wc 2065 ('*301+*351 "
               "{*607}'); SigLA A607; " + USER12,
        "evidence": "GORILA V 283 numbers the sign A 607, '301''351'; Younger reads '*301+*351 {*607}' and SigLA A607. With "
                    "a hyphen it was a two-sign word for every syllabic filter, because star numbers pass the sign test. "
                    "*351 occurs only inside A 607 (GORILA V 305), so 'made only of syllabograms' is an assumption here; "
                    "'+' is the only form that keeps it out of the syllabic filters, and GORILA, Younger and SigLA all read "
                    "one complex sign. The label keeps *805, the stored glyph's (A 607 has no code point)"},
    "KH94": {
        "changes": ["R730-01"], "after_steps": [],
        "edits": [_relabel("complex_sign_not_a_word", 2, "QA-PU", "QA+[?]+PU")], "strings": {},
        "ref": "Hallager, Vlasakis & Markoulakis, 'New and hitherto unpublished Linear A documents from Kastelli, Khania' "
               "(papers/KH94.pdf), 36-37 ('.1 ]A 510[', the number underdotted: a tentative identification, 'might "
               "perhaps be restored'; n. 9); Younger KH 94 (']QA+[ ]+PU', QA underlined; note 'perhaps QA2+[?]+PU "
               "{*510}'); SigLA KH 94 (one unread syllabogram); the record's own words and parsedInscription (LACUNA QA "
               "LACUNA PU); the A 510 identification stays an open variant",
        "evidence": "No source reads a two-sign word on line .1. The first edition sees 'three almost parallel bent strokes' "
                    "that 'might perhaps be restored as A 510' and prints ']A 510[' with the number underdotted; Younger "
                    "reads ']QA+[ ]+PU'. With a hyphen, QA-PU was a word for R710's sign test before step H and for R727. "
                    "The label joins the stored glyphs' own labels with '+' (words and parsedInscription store QA and PU, "
                    "AB016 and AB050; only the transcription stores U+106BB, A510), as the layer labels every other "
                    "complex sign by its stored glyphs; the identification as A 510 is tentative and is an open variant. "
                    "KH 94 is post-GORILA. translatedWords keeps the site's gloss, QA-PU"},
    # ---- R730-03, R730-01: HT 24b
    "HT24b": {
        "changes": ["R730-03", "R730-01"], "after_steps": [],
        "edits": [
            ("complex_sign_and_logogram_apart", LISTS, 8, [(A539 + X118, "*539-*118", "*539-*118")],
             [(A539, "*539", "*539"), (X118, "*118", "talent")]),
            ("complex_sign_and_logogram_apart", LISTS, 4, [(A531 + X118, "SI+ME-KI-*118", "SI+ME-KI-*118")],
             [(A531, "SI+ME-KI", "SI+ME-KI"), (X118, "*118", "talent")]),
            _relabel("complex_sign_not_a_word", 4, "SI+ME-KI", "SI+ME+KI"),
        ],
        "strings": {},
        "ref": "GORILA I 43 (tabular copy: .1-2 SI+ME KI | *118 1 JE, *118 underdotted; .2 JA+KA | *118 1); GORILA V p. "
               "XXIV, 210 (A 531 "
               "41+13'67' at HT 24b.1), 259 (A 539 57+77 at HT 24b.2) and 273 (118 isolated at HT 24b.1.2.2 and HT 38.3); "
               "Younger HT 24 b.1-2 ('SI+ME KI {*531} *118 1 J E', 'JA+KA {*539} *118 1'); SigLA HT 24b (separate boxes, "
               "occ 4/5 and 8/9); " + USER12,
        "evidence": "GORILA I 43's tabular copy sets each complex sign in the word column and *118 in the logogram column, "
                    "and GORILA V 273 indexes *118 as an isolated logogram on both lines; Younger and SigLA separate them "
                    "too. As one hyphenated token, *539-*118 was a two-sign word for every syllabic filter (star numbers "
                    "pass the sign test), and SI+ME-KI-*118 for R727. Each becomes two tokens in all three lists; the glyph "
                    "strings have no token separators and do not change. translatedWords takes the site's glosses: "
                    "'talent' for *118 (3 of 3), the label for *539 and SI+ME-KI, which the site has nowhere else. A 531 has "
                    "a code point, U+106CB, whose site label is 'SI+ME-KI'; by the user's decision of 2026-10-12 the layer "
                    "writes it SI+ME+KI, joining its components with '+' (NOTES)"},
    # ---- R730-02, R730-15: HT 93a
    "HT93a": {
        "changes": ["R730-02", "R730-15"], "after_steps": [],
        "edits": [
            _relabel("complex_logogram_not_a_word", 2, "GRA-PA₃", "GRA+PA3"),
            _relabel("complex_logogram_joiner", 19, "I-GRA+PA", "I+GRA+PA"),
            _relabel("complex_logogram_joiner", 28, "I-GRA+PA", "I+GRA+PA"),
        ],
        "strings": {},
        "ref": "GORILA I 146-147 (.1 GRA PA3 between ticks in both copies; the tabular copy puts it in the word column); "
               "GORILA V p. XX, XXV, 227 and 274 (A 577 '120''56' at HT 93a.1, its only attestation; the PA3 rubric has no "
               "sign group 120-56); GORILA V p. XXIV and its index (A 517 '28''120+03' at HT 93a.3-4 and .5); Younger HT 93 "
               "(logogram column '• GRA PA3 • RE+SE {*515} 12'); SigLA HT 93a (occ 4 A577, Logogram); lineara.xyz's "
               "ideograms.js and tags.js ('GRA+PA3' for A577); " + USER14,
        "evidence": "GORILA V 274 numbers HT 93a.1's GRA beside PA3 as the complex sign A 577, and V 227 files the PA3 there "
                    "under it; Younger sets the pair in his logogram column with no number (his note: the two signs 'are of "
                    "equal size and separated') and SigLA reads A577 as a logogram. The case for 'not a word' rests on "
                    "GORILA V p. XX, XXV, 227 and 274, Younger's logogram column and SigLA's Logogram role: GORILA I 147 "
                    "sets GRA PA3 between ticks in both copies, and its tabular copy puts it in the word column, unlike KH "
                    "43's group. With a hyphen, GRA-PA₃ was a word for every syllabic filter, because GRA passes the sign "
                    "test. A 577 has a code point (U+106F0) that no field of the record stores; by the user's decision the "
                    "layer keeps the two glyphs and writes lineara.xyz's own label for A577, GRA+PA3, with an ASCII digit as "
                    "every '+' label in the baseline does. The two I-GRA+PA tokens are A 517 (GORILA V p. XXIV), one complex "
                    "sign with a logogram and no code point, which takes '+' by the user's decision of 2026-10-14. "
                    "translatedWords keeps the site's glosses (GRA-PA₃, I-GRA+PA)"},
    # ---- R730-15: the complex signs that contain a logogram
    "ZA15a": {
        "changes": ["R730-15"], "after_steps": [],
        "edits": [_relabel("complex_logogram_joiner", 1, "SA-VIN", "SA+VIN"),
                  _relabel("complex_logogram_joiner", 9, "ME-VIN", "ME+VIN")],
        "strings": {},
        "ref": "GORILA V p. XXIV (A 507 '13''131a'; A 522 '31''131a') and its index (A 522 at ZA 15a.1, A 507 at ZA 15a.3); "
               "Younger ZA 15 ({*522}, {*507}); " + USER14,
        "evidence": _LOGO.format(n="A 522 at .1, A 507 at .3") + ". lineara.xyz's sign tables label the pair ME VIN "
                    "'ME+VINa' (ideograms.js) and 'ME+VINA' (tags.js); the layer keeps its own label for the glyph, VIN "
                    "(NOTES)"},
    "HT114b": {
        "changes": ["R730-15"], "after_steps": [],
        "edits": [_relabel("complex_logogram_joiner", 0, "SA-VIN", "SA+VIN")], "strings": {},
        "ref": "GORILA V p. XXIV and its index (A 522 '31''131a' at HT 114b.1); Younger HT 114 ({*522}); " + USER14,
        "evidence": _LOGO.format(n="A 522")},
    "HT120": {
        "changes": ["R730-06", "R730-15"], "after_steps": [],
        "edits": [_relabel("label_follows_glyph", 4, "GRA+K+L", "GRA+K+L2"),
                  _relabel("complex_logogram_joiner", 13, "I-GRA+PA", "I+GRA+PA")],
        "strings": {},
        "ref": "GORILA V p. XXV and 275 (A 584 120'KL2' at HT 120.2); GORILA V p. XXIV and its index (A 517 '28''120+03' at "
               "HT 120.4); GORILA I 205; Younger HT 120 ('GRA+K+L2 {*584}'); " + USER14,
        "evidence": "Token 4 is A 584, 120'KL2' (GORILA V p. XXV, 275), which Younger reads GRA+K+L2: the site's label "
                    "GRA+K+L contradicts the stored glyph's formula and follows it now (R709 part C); translatedWords keeps "
                    "the site's gloss, 'grain'. " + _LOGO.format(n="A 517 at .4, I-GRA+PA")},
    "ZA11b": {
        "changes": ["R730-15"], "after_steps": [],
        "edits": [_relabel("complex_logogram_joiner", 9, "I-OLIV", "I+OLIV")], "strings": {},
        "ref": "GORILA V p. XXIV and its index (A 518 '28''122' at ZA 11b.2a, the 28 underdotted); Younger ZA 11 b.2a "
               "('I OLIV 1[', unnumbered); " + USER14,
        "evidence": _LOGO.format(n="A 518")},
    "ZA5a": {
        "changes": ["R730-15"], "after_steps": [],
        "edits": [_relabel("complex_logogram_joiner", 2, "VIN-SU", "VIN+SU")], "strings": {},
        "ref": "GORILA V p. XXV and its index (A 593 '131a''58' at ZA 5a.1); Younger ZA 5 ({*593}); lineara.xyz's "
               "ideograms.js ('VIN+SU'); " + USER14,
        "evidence": _LOGO.format(n="A 593") + "; VIN+SU is also lineara.xyz's own label for the pair"},
    "KH11": {
        "changes": ["R730-15"], "after_steps": ["A"],
        "edits": [
            ("glosses_in_step", TR, 0, [('"assessment"?',), (DIVIDER,), ("ZA",)], [("A-DU-[?]-ZA",)]),
            _relabel("complex_logogram_joiner", 19, "*348-CYP", "*348+CYP"),
            _relabel("complex_logogram_joiner", 39, "SI-CYP", "SI+CYP"),
        ],
        "strings": {},
        "ref": "GORILA V p. XXIV and XXVI and 286 (A 647 '348''303' at KH 11.3; A 533 '41''303' at KH 11.6); Younger KH 11 "
               "('.3-4 *348 *303', '.6 SI *303', unnumbered); step A (R709 part A: A-DU-[?]-ZA); " + USER14,
        "evidence": _LOGO.format(n="A 647 at .3, A 533 at .6") + ". lineara.xyz's ideograms.js labels the pair *348 CYP "
                    "'CYP+*348', in the reverse of the glyphs' and GORILA's order, and SI CYP '*533'; the layer joins the "
                    "components in order. translatedWords: step A had merged A-DU | DIVIDER | ZA into one token and left the "
                    "three glosses; the merged word's gloss is its label, because the site has no occurrence of it (the "
                    "rule R730-03 follows for words the site has nowhere else), so the three lists are in step (41)"},
    "KH60": {
        "changes": ["R730-15"], "after_steps": [],
        "edits": [_relabel("complex_logogram_joiner", 5, "TA₂-CYP", "TA2+CYP")], "strings": {},
        "ref": "GORILA V p. XXIV and 286 (A 543 '66''303' at KH 60.2); Younger KH 60 ('.2 TA2 *303[', unnumbered); "
               "lineara.xyz's ideograms.js and tags.js ('TA2+CYP'); " + USER14,
        "evidence": _LOGO.format(n="A 543") + "; TA2+CYP, with an ASCII digit, is lineara.xyz's own label for the pair"},
    "KH13": {
        "changes": ["R730-15"], "after_steps": [],
        "edits": [_relabel("complex_logogram_joiner", 9, "*304-CYP", "*304+CYP")], "strings": {},
        "ref": "GORILA V p. XXVI, 286 and 287 (A 632 '304[]''303' at KH 13.3); Younger KH 13 ({*629}, the component); "
               + USER14,
        "evidence": _LOGO.format(n="A 632") + ". GORILA's formula has a lost element, which the glyph field records "
                    "(LACUNA between *304 and CYP) and the label, as for every logogram, does not"},
    "KH2": {
        "changes": ["R730-15"], "after_steps": [],
        "edits": [_relabel("complex_logogram_joiner", 9, "*306-CYP+E", "*306+CYP+E")], "strings": {},
        "ref": "GORILA V p. XXVI and 286 (A 636 '306''303'E'' at KH 2.2); Younger KH 2 ({*626}, the component); lineara.xyz's "
               "ideograms.js ('*306+CYP+E', the same label for the decomposed glyphs); " + USER14,
        "evidence": _LOGO.format(n="A 636")},
    "KH19": {
        "changes": ["R730-15"], "after_steps": [],
        "edits": [_relabel("complex_logogram_joiner", 0, "*306-VIR+*307", "*306+VIR+*307")], "strings": {},
        "ref": "GORILA V p. XXVI and its index (A 635 ]'306''100/102+307' at KH 19.1); Younger KH 19 ({*569}, the "
               "component); lineara.xyz's ideograms.js ('*306+VIR+*307', the same label for the decomposed glyphs); "
               + USER14,
        "evidence": _LOGO.format(n="A 635")},
    "PYR1": {
        "changes": ["R730-15"], "after_steps": [],
        "edits": [_relabel("complex_logogram_joiner", 1, "*806-VIN", "*806+VIN")], "strings": {},
        "ref": "GORILA V p. XXVI and its index (A 639 '316+02''131a' at PYR 1.2); GORILA I 322; Younger PYR 1 ({*639}); "
               + USER14,
        "evidence": _LOGO.format(n="A 639") + ". GORILA I 322's tabular copy sets 316+02 and VIN 90 in separate columns; "
                    "GORILA V numbers the pair one complex sign. The label keeps *806, the stored glyph's (NOTES)"},
    "HTWc3016": {
        "changes": ["R730-15"], "after_steps": [],
        "edits": [_relabel("complex_logogram_joiner", 1, "*304+PA-CYP+D", "*304+PA+CYP+D")], "strings": {},
        "ref": "GORILA V p. XXVI and 287 (A 630 '304+03''303'D'' at HT Wc 3016b); lineara.xyz's ideograms.js "
               "('*304+PA+CYP+D', the same label for the decomposed glyphs); " + USER14,
        "evidence": _LOGO.format(n="A 630") + ". R729's open variant (upstream 9c81beb's split) stays; its 'baseline' is the "
                    "frozen baseline's reading"},
    "HTWeWc3020": {
        "changes": ["R730-15"], "after_steps": [],
        "edits": [_relabel("complex_logogram_joiner", 1, "*304+PA-CYP+D", "*304+PA+CYP+D")], "strings": {},
        "ref": "GORILA V p. XXVI and 287 (A 630 at HT Wc 3020b); lineara.xyz's ideograms.js ('*304+PA+CYP+D', the same "
               "label for the decomposed glyphs); " + USER14,
        "evidence": _LOGO.format(n="A 630") + ". R729's open variant stays"},
    "HTWa1021bis": {
        "changes": ["R730-15"], "after_steps": [],
        "edits": [_relabel("complex_logogram_joiner", 0, "*304+PA-CYP+D", "*304+PA+CYP+D")], "strings": {},
        "ref": "GORILA V p. XXVI and 287 (A 631 '304+03''316'D'' at HT Wa <1021bis>); " + USER14,
        "evidence": _LOGO.format(n="A 631") + ". R729's two open variants (the split; *316+D in GORILA against CYP+D) stay"},
    "HTWc3017": {
        "changes": ["R730-15"], "after_steps": ["G"],
        "edits": [_relabel("complex_logogram_joiner", 4, "CYP+D-*304+PA", "CYP+D+*304+PA")], "strings": {},
        "ref": "GORILA V p. XXVI and 287 (A 625 '303'D''304+03' at HT Wc 3017b); lineara.xyz's ideograms.js and tags.js "
               "('CYP+D+*304+PA', '*625': the same label for the decomposed glyphs); " + USER14,
        "evidence": _LOGO.format(n="A 625") + ". R729's open variants (the split; the dot) stay"},
    # ---- R730-03: complex signs, or signs, merged with an item GORILA prints apart
    "HT38": {
        "changes": ["R730-03"], "after_steps": [],
        "edits": [("complex_sign_and_logogram_apart", LISTS, 14, [(A554 + X118, "*554-*118", "*554-*118")],
                   [(A554, "*554", "*554"), (X118, "*118", "talent")])],
        "strings": {},
        "ref": "GORILA I 73 (.2-3 KA+A | *118 3); GORILA V 259 (A 554 77+08 at HT 38.2) and 273 (118 isolated at HT 38.3); "
               "Younger HT 38 ('.2-3 KA+A {*554} *118 3')",
        "evidence": "GORILA I 73 sets the complex sign KA+A at the end of line .2 and *118 3 apart (the record's "
                    "transcription breaks the line before *118), and GORILA V 273 indexes *118 as an isolated logogram; "
                    "Younger separates them. As one token, *554-*118 was a two-sign word for every syllabic filter. "
                    "translatedWords: the label for *554, 'talent' for *118"},
    "KH74": {
        "changes": ["R730-03", "R730-01"], "after_steps": [],
        "edits": [("sign_and_complex_sign_apart", LISTS, 4, [(LACUNA + SI + X805 + MI, "SI-*805-MI", "SI-*805-MI")],
                   [(LACUNA + SI, "SI", "SI"), (X805 + MI, "*805+MI", "*805-MI")])],
        "strings": {},
        "ref": "GORILA III 93 (.2 ]SI 301'MI[ in both copies, SI underdotted, with a space after SI); GORILA V 209 (]41, "
               "class F, at KH 74.2, underdotted) and 283 (A 605 at KH 74.2); Younger KH 74 (table ']SI-*301-MI {*605}'; note 'probably an independent signgroup also here: "
               "]SI *605'); " + USER12,
        "evidence": "GORILA III 93 sets ]SI apart from the complex sign 301'MI (A 605, GORILA V 283), and GORILA V 209 "
                    "indexes ]SI at KH 74.2 as a single sign after a break; Younger's note separates them too. The split-off "
                    "complex sign is written *805+MI, as on KH Wc 2054 and 2055; translatedWords takes the site's glosses, "
                    "SI and *805-MI (the gloss on KH Wc 2054 and 2055). Step H's bracket moves to ]SI"},
    "KH9": {
        "changes": ["R730-03"], "after_steps": [],
        "edits": [("complex_sign_and_logogram_apart", LISTS, 28, [(A532 + X304, "SI+TA2-*304", "SI+TA2-*304")],
                   [(A532, "SI+TA2", "SI+TA2"), (X304, "*304", "olive oil")])],
        "strings": {},
        "ref": "GORILA III 35 (.6 SI+TA2 | *304 1[, tabular copy); GORILA V 210 (A 532 at KH 9.6) and 287 (304 isolated at "
               "KH 9.6); Younger KH 9 ('SI+TA2 {*532} *304 1 [')",
        "evidence": "GORILA III 35's tabular copy sets the complex sign SI+TA2 (A 532) and the logogram *304 in separate "
                    "columns, and GORILA V 287 indexes *304 there as isolated; Younger separates them. translatedWords: the "
                    "label for SI+TA2, 'olive oil' for *304 (25 of 25)"},
    "HT99b": {
        "changes": ["R730-03"], "after_steps": [],
        "edits": [("complex_sign_and_logogram_apart", LISTS, 0, [(A529 + NI, "SI+SE-NI", "SI+SE-NI")],
                   [(A529, "SI+SE", "SI+SE"), (NI, "NI", "figs")])],
        "strings": {},
        "ref": "GORILA I 163 (.1 SI+SE | FIC 6); GORILA V 210 (A 529 at HT 99b.1 and HT Wa 1021γ); Younger HT 99 ('SI+SE "
               "{*529} FIC 6')",
        "evidence": "GORILA I 163 sets the complex sign SI+SE (A 529) apart from the fig sign (NI read as FIC) and its 6; "
                    "Younger reads 'SI+SE {*529} FIC 6'. translatedWords: SI+SE, 'figs' for NI (75 of 76)"},
    "HTWa1021": {
        "changes": ["R730-03"], "after_steps": [],
        "edits": [("two_complex_signs", LISTS, 5, [(A529 + A541, "SI+SE-RA+KA", "SI+SE-RA+KA")],
                   [(A529, "SI+SE", "SI+SE"), (A541, "RA+KA", "RA+KA")])],
        "strings": {},
        "ref": "GORILA II 7 (face γ: SI+SE and RA+KA drawn apart); GORILA V 210 (A 529) and 259 (A 541), each at HT Wa "
               "1021γ",
        "evidence": "GORILA II 7 draws face γ's two complex signs apart, and GORILA V indexes each on its own (A 529, A 541), "
                    "with no sign group for the pair. translatedWords: SI+SE and the label RA+KA, which the site has "
                    "nowhere else"},
    "HT28a": {
        "changes": ["R730-03"], "after_steps": [],
        "edits": [("complex_sign_and_logogram_apart", LISTS, 30, [(A568 + VIN, "VIR+KA-VIN", "VIR+KA-VIN")],
                   [(A568, "VIR+KA", "VIR+KA"), (VIN, "VIN", "wine")])],
        "strings": {},
        "ref": "GORILA I 53 (.4 VIR+KA | VIN 6); GORILA V 259 (A 568); Younger HT 28 ('VIR+KA {*568} VINa 6')",
        "evidence": "GORILA I 53 sets the complex sign VIR+KA (A 568) apart from VIN 6; Younger agrees. translatedWords: "
                    "VIR+KA, 'wine' for VIN (53 of 53)"},
    "HT36": {
        "changes": ["R730-03", "R730-06"], "after_steps": ["E"],
        "edits": [
            ("two_complex_signs", LISTS, 1, [(A638 + A578, "*307+*387-GRA+QE", "*307+*387-GRA+QE")],
             [(A638, "*307+*387", "*307+*387"), (A578, "GRA+QE", "grain")]),
            _relabel("label_follows_glyph", 1, "*307+*387", "*307+*307"),
            ("gloss_follows_adopted_reading", TR, 3, [("64",)], [("44",)]),
            ("glosses_in_step", TR, 11, [(NL,), ("6",)], []),
        ],
        "strings": {},
        "ref": "GORILA I 69 (.1-2 JE-DI | 307+307 | 120'78' [[20]] 44 J, in three columns; the second 307 underdotted in "
               "the normalised copy); GORILA V p. XXVI and 290 (A 638 307+307 at HT 36.1, underdotted) and 274 (A 578 at HT "
               "36.1); Younger HT 36 ('JE-DI *307+*307 {*638} GRA+QE {*578}'); "
               "R715 (step E)",
        "evidence": "GORILA I 69 prints JE-DI, the complex sign 307+307 (A 638) and GRA+QE (A 578) in three columns, and "
                    "GORILA V indexes each complex sign on its own; Younger agrees. The token becomes two. A 638 is 307+307 "
                    "(GORILA V p. XXVI; Younger '*307+*307'), so the site's label *307+*387 follows the glyph (R709 part C); "
                    "GORILA's A-signs stop at 371. translatedWords takes the site's glosses (*307+*387, 'grain' for GRA+QE, "
                    "4 of 4), the numeral 44 that step E read for the erased [[20]] 44 (as R729 did for HT 119), and loses "
                    "step E's erased line .5 ('6'), so the three lists are in step (11)"},
    "HT44b": {
        "changes": ["R730-03"], "after_steps": [],
        "edits": [("sign_and_complex_sign_apart", LISTS, 2, [(TE + A582 + LACUNA, "TE-GRA+F", "TE-GRA+F")],
                   [(TE, "TE", "TE"), (A582 + LACUNA, "GRA+F", "grain")])],
        "strings": {},
        "ref": "GORILA I 85 (.1 ]JA · TE | GRA+F[: TE after a tick in the word column, GRA+F[ in the logogram column); "
               "GORILA V 149 (TE at HT 44b.1, A[3], transaction sign) and 275 (A 582 at HT 44b.1); Younger HT 44 (statement "
               "column ']-JA', logogram column '• TE GRA+F {*582} [')",
        "evidence": "GORILA I 85 sets TE after a tick in the word column and the complex sign GRA+F (A 582) in the logogram "
                    "column; GORILA V 149 indexes TE there as a transaction sign. translatedWords: TE, 'grain' for GRA+F "
                    "(3 of 3). Step H's NI[ row moves from token 6 to 7"},
    "MA4a": {
        "changes": ["R730-03"], "after_steps": [],
        "edits": [("sign_and_complex_sign_apart", LISTS, 0, [(TA + A602, "TA-HIDE+B", "TA-HIDE+B")],
                   [(TA, "TA", "TA"), (A602, "HIDE+B", "HIDE+B")])],
        "strings": {},
        "ref": "GORILA I 273 (both copies: TA, sign 59, drawn as a hooked ⊏, in column 2 of the tabular copy; 180'B' 15 in "
               "column 3); GORILA V 235 (59 isolated at MA 4a, class A [2]) and 280 (A 602 180'B' at MA 4a and 6a,c.1); "
               "Younger MA 4 a.1 ('TA *180B 15'); SigLA MA 4a (occ 1 AB59, occ 2 A602)",
        "evidence": "The bracket-shaped first sign of GORILA I 273 is GORILA's TA (sign 59), set alone in column 2 of the "
                    "tabular copy, and GORILA V 235 indexes it as an isolated sign (class A [2]); the complex sign HIDE+B "
                    "(A 602, GORILA V 280) stands in column 3. SigLA reads TA and HIDE+B in two boxes. Younger's single "
                    "logogram-column cell, 'TA *180B 15', does not decide: he writes complex signs made by juxtaposition "
                    "the same way ('SA VINa {*522}'), so the split rests on GORILA V 235 and 280 and on SigLA. R728's open "
                    "variant on MA 4a's numeral is unaffected"},
    "HT130": {
        "changes": ["R730-03"], "after_steps": [],
        "edits": [("sign_and_logogram_apart", LISTS, 16, [(SI + CYP, "SI-CYP", "SI-CYP")],
                   [(SI, "SI", "SI"), (CYP, "CYP", "cyperus")])],
        "strings": {},
        "ref": "GORILA I 225 (.5 SI | CYP 8); GORILA V 207 (41 isolated, class A [2], at HT 130.5), 286 (303 isolated at HT "
               "130.2.5) and 210 (A 533 only at KH 11.6); Younger HT 130 ('.5 SI *303 8')",
        "evidence": "GORILA I 225 prints SI and CYP 8 in two columns, and GORILA V indexes both as isolated signs at HT 130.5; "
                    "the complex sign A 533 (SI beside CYP) is attested only at KH 11.6. Younger's 'SI *303 8' does not "
                    "decide: he writes KH 11.6's complex sign the same way ('SI *303'), so the split rests on GORILA I 225 "
                    "and GORILA V 207 and 286. translatedWords: SI, 'cyperus' for CYP (52 of 52)"},
    # ---- R730-04: complex-sign glyphs that every source's reading contradicts
    "HT23a": {
        "changes": ["R730-04"], "after_steps": [],
        "edits": [
            ("complex_sign_glyph_follows_edition", WT, 23, [(A508, "QA2+[?]+RE")], [(A510, "QA2+[?]+PU")]),
            ("complex_sign_glyph_follows_edition", WT, 26, [(A509, "QA2+[?]+RE+PU")], [(A508, "QA2+[?]+RE")]),
        ],
        "strings": {"parsedInscription": [(A508 + N10 + NL + A509, A510 + N10 + NL + A508)],
                    "transcription": [(A508 + N10 + A509, A510 + N10 + A508)]},
        "ref": "GORILA I 40-41 (drawing; normalised copy '.3 · cup with PU · cup with RE · E ·⁞⁞⁞⁞', after VIN at the end "
               "of .2, each dot a ten (apparatus on .3: 'dizaine inscrite après les unités'); tabular copy VIN 10, "
               "16+[?]+50 10, then 16+[?]+27 10, E 17); GORILA V p. XXIV (A 508 16+[?]+27, A 509 16+[?]+27+50, A 510 16+[?]+50), "
               "71 (the HT 23a.3 corrigendum redraws only the E) and 173 (A 508 and A 510 at HT 23a.3 and b.2; A 509 only "
               "at HT 45b.1); SigLA HT 23a (occ 16 A510, occ 17 A508); Younger HT 23 a.3 (readings QA+[?]+PU, then "
               "QA+[?]+RE; numbers {*508}, {*509})",
        "evidence": "Line .3 has two cups: first the cup with PU (A 510), then the cup with RE's prongs (A 508), in GORILA I "
                    "40-41's drawing and both copies, in GORILA V 173's index and in SigLA. Younger's readings and their "
                    "order agree; only his numbers {*508}/{*509} do not, and the baseline took its glyphs from the numbers. "
                    "Every source's reading contradicts the stored glyphs, so both tokens and both glyph strings take A510, "
                    "then A508, as HT 23b already stores them. translatedWords keeps 'liquid?', the site's gloss of every "
                    "A508, A509 and A510"},
    "HT82": {
        "changes": ["R730-04"], "after_steps": [],
        "edits": [("complex_sign_glyph_follows_edition", LISTS, 5, [(A628, "*304+[ ]", "*304+[ ]")],
                   [(LACUNA + A653, "*401+*304", "*401+*304")])],
        "strings": both(NL + A628, NL + LACUNA + A653),
        "ref": "GORILA I 129 ('.2 ] ⌞304⌟ E[', broken before); GORILA V 73 (corrigenda to vol. I: the underdotted vase with "
               "arrow, A 653, in both copies), p. XXVI (A 628 ]304+[·]; A 653 401VAS+304), 287 and 311 (HT 82.2, "
               "underdotted, under A 653; A 628 only at KH 37.1.2); Younger HT 82 ('*400VAS+*304 {*653} E['); SigLA HT 82 "
               "(occ 4 A653); lineara.xyz's ideograms.js ('*401+*304' for A653)",
        "evidence": "GORILA V 73 corrects GORILA I 129's sign to the underdotted A 653, the vase with *304, and GORILA V 287 "
                    "and 311 index HT 82.2 only under A 653; A 628 occurs only at KH 37.1.2. Younger ({*653}) and SigLA "
                    "(A653) agree; no source reads A 628 here. The token takes A653 with the leading lacuna of GORILA's ']', "
                    "as line .1 stores LACUNA A575; the label and gloss are the baseline's for A653 at HT 33 and KH 12. The "
                    "layer cannot show GORILA's underdot. Younger's vase is *400VAS (NOTES)"},
    # ---- R730-06: labels that contradict the stored glyph's GORILA formula
    "KH31": {
        "changes": ["R730-06"], "after_steps": [],
        "edits": [_relabel("label_follows_glyph", 8, "*401+RO", "*401+RA")], "strings": {},
        "ref": "GORILA V p. XXVI (A 652 401VAS+60; 60 is RA), 241 and 311 (A 652 at KH 31.2); GORILA III 63; Younger KH 31 "
               "('*401VAS+RA {*652}')",
        "evidence": "The stored glyph is A652, 401VAS+60 (GORILA V p. XXVI), and 60 is RA; Younger reads *401VAS+RA. The "
                    "site's label *401+RO contradicts the glyph and follows it now (R709 part C). translatedWords keeps the "
                    "site's gloss, *401+RO"},
    "KH91": {
        "changes": ["R730-06"], "after_steps": ["A"],
        "edits": [_relabel("label_follows_glyph", 27, "*401+RO", "*401+RA"),
                  ("gloss_follows_adopted_reading", TR, 3, [(DIVIDER,)], [("[?]",)])], "strings": {},
        "ref": "GORILA V p. XXVI, 241 and 311 (A 652 at KH 91.4); GORILA V 45; Younger KH 91 ('*401VAS+RA {*652}', RA "
               "underlined); step A (R709 part A: the divider read as an illegible sign)",
        "evidence": "As KH 31: A652 is 401VAS+RA; the label follows the glyph. translatedWords kept the divider's gloss at "
                    "token 3, which step A reads as an illegible sign; the gloss follows that reading, [?], as R729's "
                    "HT 119 gloss follows step D's 68, so the three lists are in step, dividers included"},
    "MI2": {
        "changes": ["R730-06"], "after_steps": ["A"],
        "edits": [_relabel("label_follows_glyph", 10, "*401+RO", "*401+RA"),
                  ("gloss_follows_adopted_reading", TR, 6, [(DIVIDER,)], [("[?]",)])], "strings": {},
        "ref": "GORILA V p. XXVI, 241 and 311 (A 652 at MI 2.3); GORILA V 57; Younger MI 2 ('*401VAS+RA {*652}', RA "
               "underlined); step A (R709 part A: the divider read as an illegible sign)",
        "evidence": "As KH 31: A652 is 401VAS+RA; the label follows the glyph. translatedWords kept the divider's gloss at "
                    "token 6, which step A reads as an illegible sign; the gloss follows that reading, [?], as at KH 91"},
    "MA10b": {
        "changes": ["R730-06"], "after_steps": [],
        "edits": [_relabel("label_follows_glyph", 10, "*402+A", "*404+A")], "strings": {},
        "ref": "GORILA V p. XXVI (A 654 404VAS+08), 164 and 312 (A 654 at MA 10b.2); GORILA V 52; Younger MA 10 "
               "('*404VAS+A {*654}')",
        "evidence": "The stored glyph is A654, 404VAS+08 (08 is A); Younger reads *404VAS+A. The site's *402+A follows the "
                    "glyph now; translatedWords keeps the site's gloss"},
    "HT39": {
        "changes": ["R730-06"], "after_steps": [],
        "edits": [_relabel("label_follows_glyph", 14, "*414+A", "*407+A")], "strings": {},
        "ref": "GORILA V p. XXVI (A 657 407VAS+08), 164 and 312 (A 657 at HT 39.5); GORILA I 75; Younger HT 39 "
               "('*407VAS+A {*657}')",
        "evidence": "The stored glyph is A657, 407VAS+08; Younger reads *407VAS+A. The site's *414+A follows the glyph now. "
                    "The token is the commodity of HT 39's KU-RO line, so the KU-RO rounds are re-run"},
    "PH8a": {
        "changes": ["R730-06"], "after_steps": [],
        "edits": [_relabel("label_follows_glyph", 2, "*416+L2", "*417+L2")], "strings": {},
        "ref": "GORILA V p. XXVII (A 663 417VAS'L2') and 315 (A 663 at PH 8a.1); GORILA I 297; Younger PH 8 (']*417VAS+L2 "
               "{*663}')",
        "evidence": "The stored glyph is A663, 417VAS'L2'; Younger reads *417VAS+L2. The site's *416+L2 follows the glyph now "
                    "(416VAS is a different vase, at HT 31.3)"},
    "HT85a": {
        "changes": ["R730-06"], "after_steps": [],
        "edits": [_relabel("label_follows_glyph", 2, "*307+*387", "*307+*307")], "strings": {},
        "ref": "GORILA V p. XXVI (A 638 307+307) and 290 (A 638 at HT 85a.1); GORILA I 131; Younger HT 85 ('*307+*307 "
               "{*638}')",
        "evidence": "The stored glyph is A638, 307+307; Younger reads *307+*307. The site's *307+*387 follows the glyph now "
                    "(GORILA's A-signs stop at 371). HT 85a holds a KU-RO line"},
    "HT97a": {
        "changes": ["R730-06"], "after_steps": ["A"],
        "edits": [_relabel("label_follows_glyph", 2, "*307+*387", "*307+*307"),
                  ("glosses_in_step", TR, 38, [(DIVIDER,)], [])],
        "strings": {},
        "ref": "GORILA V p. XXVI and 290 (A 638 at HT 97a.1); GORILA I 159; Younger HT 97 ('*307+*307 {*638}'); step A "
               "(R709 part A: DE-[?])",
        "evidence": "As HT 85a: A638 is 307+307; the label follows the glyph. translatedWords drops step A's stale divider "
                    "gloss after DE, so the three lists are in step (44)"},
    "HT86a": {
        "changes": ["R730-06"], "after_steps": [],
        "edits": [_relabel("label_follows_glyph", 4, "GRA+K+L", "GRA+K+L2")], "strings": {},
        "ref": "GORILA V p. XXV (A 584 120'KL2') and 275 (A 584 at HT 86a.2, 120.2 and the erased 86b); GORILA I 135; "
               "Younger HT 86 ('GRA+K+L2 {*584}')",
        "evidence": "The stored glyph is A584, 120'KL2' (the table's fraction cells show L2's two strokes); Younger reads "
                    "GRA+K+L2. The site's GRA+K+L follows the glyph now; translatedWords keeps 'grain'"},
    "HT15": {
        "changes": ["R730-06"], "after_steps": [],
        "edits": [_relabel("label_follows_glyph", 6, "GRA+L4+L4", "GRA+L3+L3")], "strings": {},
        "ref": "GORILA V p. XXV (A 586 120'L3L3') and 275 (A 586 at HT 15.2); GORILA I 31 (three strokes on each mark); "
               "Younger HT 15 ('GRA+L3L3 {*586}')",
        "evidence": "The stored glyph is A586, 120'L3L3'; GORILA I 31 draws three strokes on each mark, and Younger reads "
                    "GRA+L3L3. The site's GRA+L4+L4 follows the glyph now. HT 15 holds a KI-RO line"},
    "HT115a": {
        "changes": ["R730-06"], "after_steps": ["B"],
        "edits": [
            _relabel("label_follows_glyph", 4, "GRA+BOSm", "GRA+*22M"),
            ("glosses_in_step", TR, 26, [("RI-SU-MA",), (NL,), ("SU",), ("2",), ("¹⁄₅",)], [(NL,)]),
            ("glosses_in_step", TR, 9, [("*301-U-RA",)], []),
        ],
        "strings": {},
        "ref": "GORILA V p. XXV (A 576 120'22m', the 22 underdotted), 178 and 274 (A 576 at HT 115a.1); GORILA I 189; "
               "Younger HT 115 ('GRA+*22m {*576}'); lineara.xyz's tags.js (AB022M is CAPM, *22M); R709 part B (step B)",
        "evidence": "The stored glyph is A576, 120'22m' (GORILA V p. XXV; the 22 is underdotted); Younger reads GRA+*22m. "
                    "The site's GRA+BOSm contradicts the glyph and its own tags (BOSM is AB023M); the label joins GRA and the "
                    "site's own label for AB022M, *22M. translatedWords keeps 'grain' and loses the glosses of the text step "
                    "B erased (*301-U-RA; RI-SU-MA, SU 2 ¹⁄₅), so the three lists are in step (28)"},
    "KHWa1001": {
        "changes": ["R730-06"], "after_steps": [],
        "edits": [_relabel("label_follows_glyph", 0, "*316+KI", "*317+KI")], "strings": {},
        "ref": "GORILA V p. XXVI (the table prints the formula 316'67' but draws 317, as in A 641 below it), 248 and 296 "
               "(A 640 317'67' at KH Wa 1001α and 1002α; the 316 rubric lists only A 639 and A 631); Younger KH Wa 1001 "
               "(transcription '*317+KI {*640}')",
        "evidence": "The stored glyph is A640, which GORILA V's index gives as 317'67' under sign 317 (V 248, 296); the "
                    "table's formula 316'67' is contradicted by its own drawing. The label follows the glyph as GORILA V "
                    "defines it. Whether the first component is *317 or AB08 (A-KI-DA-RO: GORILA III 104, Younger's note, "
                    "Davis via R709) is an open variant: R730 settles the label, not the sign's identity"},
    "KHWa1002": {
        "changes": ["R730-06"], "after_steps": [],
        "edits": [_relabel("label_follows_glyph", 0, "*316+KI", "*317+KI")], "strings": {},
        "ref": "GORILA V p. XXVI, 248 and 296 (A 640 317'67' at KH Wa 1002α); Younger KH Wa 1002 ('*317+KI {*640}')",
        "evidence": "As KH Wa 1001"},
    # ---- R730-07: AP Za 2
    "APZa2": {
        "changes": ["R730-07"], "after_steps": ["A"],
        "edits": [
            ("open_gap_between_fragments", WT, 2,
             [(I + PI + NA + MA + LACUNA + LACUNA + I + KU + PA3 + NA + TU + NA + TE + LACUNA,
               "I-PI-NA-MA-[?]-I-KU-PA₃-NA-TU-NA-TE")],
             [(I + PI + NA + MA + LACUNA, "I-PI-NA-MA"),
              (LACUNA + I + KU + PA3 + NA + TU + NA + TE + LACUNA, "I-KU-PA₃-NA-TU-NA-TE")]),
            ("open_gap_between_fragments", WT, 7, [(I + NA + JA + RE + TA + LACUNA + LACUNA + QA, "I-NA-JA-RE-TA-[?]-QA")],
             [(I + NA + JA + RE + TA + LACUNA, "I-NA-JA-RE-TA"), (LACUNA + QA, "QA")]),
            ("glosses_in_step", TR, 3, [(DIVIDER,)], []),
            ("glosses_in_step", TR, 8, [(DIVIDER,)], []),
        ],
        "strings": {},
        "ref": "GORILA IV 4-5 (HM 2479[+]2480, drawn apart; both copies: .1 ]NA-SI · I-PI-NA-MA[ ]-KU-PA3-NA-TU-NA-TE[, "
               "apparatus 'trace à gauche de KU, peut-être I'; .2 ]PI-MI-NA-TE · I-NA-JA-RE-TA[ ]QA ·, TA underdotted); "
               "GORILA V 265 ('28-39-06-80', class G), 268 (']-81-56-06-69-06-04[', class E), 237 ('28-06-57-27-59̣[', "
               "class G) and 173 (']16', class F) at AP Za 2.1-2; Younger AP Za 2 ('[ • • • • • • ]', '[ • • • ]-QA')",
        "evidence": "Step A turns every LACUNA-DIVIDER-LACUNA between syllabic fragments into one lost sign. Here the "
                    "divider tokens rendered the gap between two fragments that do not join (GORILA IV 4: HM 2479[+]2480): "
                    "GORILA IV 5 prints I-PI-NA-MA[ ]-KU-... and I-NA-JA-RE-TA[ ]QA with an open gap, GORILA V's index files "
                    "the four fragments as four entries, and Younger has six and three lost signs. Of step A's 20 merges, "
                    "these two and IO Za 2's are the only ones that Younger does not set inside one word. The layer writes "
                    "adjacent broken fragments with no gap token, as at HT 111b NA[ ]NI. translatedWords is in step again "
                    "(10), without the two divider glosses; the glyph strings stay as step A left them. R729's note read "
                    "']-QA': both copies print ]QA, with no hyphen. R654's variant R636-APZA2 (TA / NU) stays open"},
    # ---- R730-08: HT 127a
    "HT127a": {
        "changes": ["R730-08"], "after_steps": [],
        "edits": [("break_after_numeral", W, 6, [(N1,)], [(N1 + LACUNA,)])],
        "strings": both(KU + N1, KU + N1 + LACUNA),
        "ref": "GORILA I 218 (drawing and photograph: the stroke stands on preserved surface right after KU, then a short "
               "clear stretch, then lost surface) and 219 (tabular copy '.3 ]*304+PA DA *47 KU 1̣ [', with a space before "
               "'[', where .2 has '1̣[' with none; normalised copy '.3 *304+PA DA *47 KU 1̣ ['); GORILA V 70-74 (the "
               "corrigenda to vol. I have no entry for HT 127a)",
        "evidence": "GORILA I 219 prints the break after line .3's underdotted numeral in both copies, and the drawing and "
                    "photograph on GORILA I 218 agree (SigLA's drawing is a tracing of GORILA's). Younger sets the '[' after "
                    "KU, which the drawing contradicts; the baseline encodes neither. Numerals keep their damage in the "
                    "glyph field (data/corpus_current/README.md): words[6] and both glyph strings take the lacuna, attached "
                    "to the numeral as the baseline attaches it in 203 numeral tokens (and in line .2's 1[); "
                    "transliteratedWords and translatedWords stay '1'. The layer cannot show GORILA's underdot or its space "
                    "before '['. R729's open variant on token 5 is unaffected"},
    # ---- R730-09: HT 23b
    "HT23b": {
        "changes": ["R730-09"], "after_steps": [],
        "edits": [("divider_restored", LISTS, 0, [(NI + RA, "NI-RA", "NI-RA")],
                   [(NI + RA, "NI-RA", "NI-RA"), (DIVIDER, DIVIDER, DIVIDER)])],
        "strings": both(RA + CYP, RA + DIVIDER + CYP),
        "string_kind": "divider_restored",
        "ref": "GORILA I 41 (normalised copy '.1 NI RA · CYP'); GORILA V 71 (corrigenda to vol. I, Tabulaire: a tick on row "
               "HT 23b.1); Younger HT 23 b.1 ('NI-RA •' in the statement column)",
        "evidence": "GORILA I 41's normalised copy, GORILA V 71's corrigenda and Younger all print a word divider after "
                    "NI-RA, which the baseline, the layer and PR #14's build lack in every field. The divider goes in all "
                    "three lists and both glyph strings. Step H's OLE[ and ]MU[ rows move from tokens 4 and 9 to 5 and 10"},
    # ---- R730-12: words across a corner or face break
    "KNZa10": {
        "changes": ["R730-12", "R730-11"], "after_steps": ["A"],
        "edits": [
            ("glosses_in_step", TR, 6, [("DA-WA",), (DIVIDER,), ("DU-WA-TO",)], [("DA-WA-[?]-DU-WA-TO",)]),
            ("sign_group_across_corner", LISTS, 2,
             [(JA + SA + SA + RA + MA, "JA-SA-SA-RA-MA", "this dedication"), (NL, NL, NL), (NA, "NA", "NA"),
              (DIVIDER, DIVIDER, DIVIDER)],
             [(JA + SA + SA + RA + MA + NA, "JA-SA-SA-RA-MA-NA", "this dedication"), (DIVIDER, DIVIDER, DIVIDER),
              (NL, NL, NL)]),
        ],
        "strings": {"parsedInscription": [(MA + NL + NA + DIVIDER, MA + NA + DIVIDER + NL)]},
        "string_kind": "sign_group_across_corner",
        "ref": "GORILA IV 8-9 (face a ends ...JA SA SA RA MA with no divider, face b begins NA ·; continuous copy ...RA MA NA "
               "· DA-WA-[·]-DU-WA-TO · I-JA[); GORILA V 156 and 229 ('57-31-31-60-80-06', KN Za 10a-b) and 141 "
               "('01-54-[·]-51-54-05', KN Za 10b); Younger KN Za 10 ('.a-.b: ...JA-SA-SA-RA-MA-NA •'); lineara.xyz's KO Za 1 "
               "(GORILA IV 20, V 154); " + USER14,
        "evidence": "GORILA IV 9's face copy ends face a with MA and no divider and begins face b with NA ·; its continuous "
                    "copy reads JA-SA-SA-RA-MA-NA as one group, and GORILA V 156 and 229 index '57-31-31-60-80-06' at KN Za "
                    "10a-b; Younger joins them too. SigLA cannot show a word across faces (10a and 10b are two documents). "
                    "By the user's decision a word across a corner is one token, as lineara.xyz encodes KO Za 1's I-DA-A and "
                    "I-PI-NA-MA: on the face line that holds most of its signs (face a: five of six), with the divider after "
                    "it; parsedInscription follows the token lists, and only the transcription keeps the physical break. "
                    "translatedWords keeps the site's gloss of the first part, 'this dedication' (the site's gloss of "
                    "JA-SA-SA-RA-MA and of every JA-SA-SA-RA-ME), and step A's merged DA-WA-[?]-DU-WA-TO takes its label, "
                    "because the site has no occurrence of the word; the three lists are in step (8). No word count moves"},
    "PKZa11": {
        "changes": ["R730-12"], "after_steps": ["A"],
        "edits": [
            ("glosses_in_step", TR, 21, [(DIVIDER,)], []),
            ("sign_group_across_corner", LISTS, 12,
             [(A, "A", "A"), (NL, NL, NL), (SA + SA + RA + ME, "SA-SA-RA-ME", "SA-SA-RA-ME")],
             [(NL, NL, NL), (A + SA + SA + RA + ME, "A-SA-SA-RA-ME", "A")]),
        ],
        "strings": {"parsedInscription": [(A + NL + SA, NL + A + SA)]},
        "string_kind": "sign_group_across_corner",
        "ref": "GORILA IV 34 (face b ends · A, underdotted; face c begins SA SA RA ME; the continuous copy's line 3 begins A "
               "SA SA RA ME); GORILA V 161 ('08-31-31-60-13', A-SA-SA-RA-ME, one sign group at PK Za 11b-c); Younger PK Za "
               "11 ('b: ... • A-', 'c: SA-SA-RA-ME •'); lineara.xyz's KO Za 1; " + USER14,
        "evidence": "GORILA IV 34's continuous copy moves face b's last sign, A, to the start of face c's line, before "
                    "SA-SA-RA-ME, GORILA V 161 indexes A-SA-SA-RA-ME as one sign group across faces b-c, and Younger "
                    "writes 'A-' with a continuation hyphen. The token sits on face c's line (four of five signs); the "
                    "divider before it stays on face b's line, as KO Za 1's I-PI-NA-MA. translatedWords drops the second "
                    "part's gloss and keeps the first part's site gloss, A, and drops step A's stale divider gloss after "
                    "SI-RU, so the three lists are in step (23). Not joined: the a-b place, where the two DIV tokens render "
                    "Younger's bracketed bullets and GORILA reads TE-[··]-DA against the baseline's RE (NOTES)"},
    "PKZa14": {
        "changes": ["R730-12"], "after_steps": [],
        "edits": [("sign_group_across_corner", LISTS, 0,
                   [(LACUNA + TU + ME, "TU-ME", "TU-ME"), (NL, NL, NL), (I, "I", "I"), (DIVIDER, DIVIDER, DIVIDER)],
                   [(LACUNA + TU + ME + I, "TU-ME-I", "TU-ME"), (DIVIDER, DIVIDER, DIVIDER), (NL, NL, NL)])],
        "strings": {"parsedInscription": [(ME + NL + I + DIVIDER, ME + I + DIVIDER + NL)]},
        "string_kind": "sign_group_across_corner",
        "ref": "GORILA IV 39-40 (face a ]TU ME, face b I · JA SA SA[; continuous copy ]TU ME I · JA SA SA[); GORILA V 249 "
               "('69-13-28', TU-ME-I, one sign group at PK Za 14a-b and PK Za 8a); Younger PK Za 14 ('a-b: ]TU-ME-I'); "
               "lineara.xyz's KO Za 1; " + USER14,
        "evidence": "GORILA IV 40's continuous copy reads ]TU-ME-I with no divider between ME and I, GORILA V 249 indexes "
                    "TU-ME-I as one sign group across faces a-b (and at PK Za 8a), and Younger joins them. "
                    "The token sits on face a's line (two of three signs), with the divider after it. translatedWords drops "
                    "the second part's gloss and keeps the first part's site gloss, TU-ME. Step H brackets ]TU-ME-I"},
    "IOZa16": {
        "changes": ["R730-12"], "after_steps": [],
        "edits": [("sign_group_across_corner", LISTS, 2,
                   [(JA + SA + SA + RA, "JA-SA-SA-RA", '"to" A-SA-SA-RA'), (NL, NL, NL), (ME, "ME", "ME"),
                    (DIVIDER, DIVIDER, DIVIDER)],
                   [(JA + SA + SA + RA + ME, "JA-SA-SA-RA-ME", '"to" A-SA-SA-RA'), (DIVIDER, DIVIDER, DIVIDER),
                    (NL, NL, NL)])],
        "strings": {"parsedInscription": [(RA + NL + ME + DIVIDER, RA + ME + DIVIDER + NL)]},
        "string_kind": "sign_group_across_corner",
        "ref": "Younger IO Za 16 ('.a: ... JA-SA-SA-RA-', '.b: -ME •'; '.a-.b: ... JA-SA-SA-RA-ME •'), after "
               "Kar.-Gar.-Ol. 2002-2003, 443-44 (Younger's citation; not in GORILA); lineara.xyz's KO Za 1; " + USER14,
        "evidence": "Younger reads JA-SA-SA-RA-ME across the corner; the edition he follows has not been consulted. The "
                    "token sits on face a's line (four of five signs), with the divider after it. translatedWords drops the "
                    "second part's gloss and keeps the first part's site gloss, '\"to\" A-SA-SA-RA'"},
    "IOZa12": {
        "changes": ["R730-12"], "after_steps": ["A"],
        "edits": [("gloss_follows_adopted_reading", TR, 0, [(DIVIDER,)], [("[?]",)]),
                  ("sign_group_across_corner", LISTS, 2,
                   [(JA + SA, "JA-SA", "JA-SA"), (NL, NL, NL), (SA + RA + ME, "SA-RA-ME", "SA-RA-ME")],
                   [(NL, NL, NL), (JA + SA + SA + RA + ME, "JA-SA-SA-RA-ME", "JA-SA")])],
        "strings": {"parsedInscription": [(JA + SA + NL + SA, NL + JA + SA + SA)]},
        "string_kind": "sign_group_across_corner",
        "ref": "Younger IO Za 12 ('.a: ][• •] • JA-SA-', '.b: -SA-RA-ME • I-TI-['; 'the two sides break up the word "
               "JA-SA- | -SA-RA-ME'), after Kar.-God.-Ol. 1985, 143 (Younger's citation; not in GORILA); lineara.xyz's KO Za 1; "
               + USER14 + "; step A (R709 part A: token 0's divider read as an illegible sign)",
        "evidence": "Younger reads one word split by the corner; the edition he follows has not been consulted. The token "
                    "sits on face b's line (three of five signs); the divider before it stays on face a's line. "
                    "translatedWords drops the second part's gloss and keeps the first part's site gloss, JA-SA, and at "
                    "token 0, which step A reads as an illegible sign, the gloss follows that reading, [?], where the "
                    "divider's gloss had stayed, so the three lists are in step, dividers included"},
    # ---- R730-13: IO Za 2
    "IOZa2": {
        "changes": ["R730-13"], "after_steps": ["A"],
        "edits": [
            ("divider_partly_preserved_not_a_sign", WT, 6,
             [(U + NA + KA + NA + LACUNA + SI + LACUNA + LACUNA + I + PI + NA + MA, "U-NA-KA-NA-SI-[?]-I-PI-NA-MA")],
             [(U + NA + KA + NA + LACUNA + SI + LACUNA, "U-NA-KA-NA-SI"), (DIVIDER, DIVIDER),
              (LACUNA + I + PI + NA + MA, "I-PI-NA-MA")]),
            ("glosses_in_step", TR, 16, [(DIVIDER,)], []),
        ],
        "strings": {"transcription": [(JA + DI + KI + TU + TU, JA + DI + KI + TU)]},
        "string_kind": "duplicated_glyph",
        "ref": "GORILA V 18-19 (face d.1 ']SI ⌞·⌟ I-PI-NA-MA ·', a partly preserved divider, in both copies; face b.1 "
               "JA-DI-KI-TU · JA-SA); GORILA V 189 ('28-39-06-80', I-PI-NA-MA, at IO Za 2d.1, class D) and 209 "
               "('10-06-77-06-]41', U-NA-KA-NA-]SI, at IO Za 2c-d.1, class G); Younger IO Za 2 (24 signs in 24 facets on "
               "line 1, 'all signs perfectly placed'; his note on the SI/I ridge); " + USER14,
        "evidence": "GORILA V 19 prints a partly preserved divider (⌞·⌟) between ]SI and I-PI-NA-MA in both copies, and "
                    "GORILA V 189 and 209 index U-NA-KA-NA-]SI and I-PI-NA-MA as two whole groups. Younger hypothesizes a "
                    "divider there, adding that the ridge 'is preserved well enough that it is possible that it carried no "
                    "word-divider'; his count of 24 signs in 24 facets on line 1 leaves no room for a lost sign. Step A's "
                    "lost sign goes and the baseline's two tokens and divider return; translatedWords drops step A's stale "
                    "divider gloss after I, so the three lists are in step (16). Step H then writes U-NA-KA-NA-[?]-SI[ and "
                    "]I-PI-NA-MA: its marks miss GORILA's index, which has both groups whole; the inner [?] is the edge of "
                    "the restoration bracket around U-NA-KA-NA, not a lost sign, as at JA-SA-SA-RA-[?]-ME (a later round on "
                    "step H). The transcription stores JA DI KI TU TU where words, parsedInscription and GORILA's face b.1 "
                    "have JA-DI-KI-TU: one TU goes, the class of duplicate R729 removed in HT Wc 3017"},
    # ---- HT 27b, the class of R730-07 and R730-13
    "HT27b": {
        "changes": ["R730-13"], "after_steps": ["A"],
        "edits": [("restored_divider_not_a_sign", WT, 35, [(LACUNA + GRA, "[?]-GRA")],
                   [(DIVIDER, DIVIDER), (LACUNA + GRA, "GRA")])],
        "strings": {},
        "ref": "Younger HT 27 b.6 (logogram column 'VINa [•] GRA • SA 4', VINa underlined, with spaces around [•]; b.2 "
               "']VINa • GRA • SA 1'); GORILA I 51 (.6 ']VIN GRA ·', nothing between VIN and GRA); GORILA V 274 and 277 (A 597, drawn with a "
               "dot between VIN and GRA, after .2)",
        "evidence": "Younger sets '[•]' between spaces in his logogram column, where b.2 has '•': a divider restored in a "
                    "lacuna, not a sign inside a word. Step A read it as an illegible sign only because GRA passes R710's "
                    "sign test, so its '[?]-GRA' matches no source. The baseline's VIN | DIVIDER | GRA returns, and "
                    "translatedWords is in step again (43). GORILA I 51 prints nothing between VIN and GRA at .6: an open "
                    "variant. Step H brackets the restored GRA (]GRA), as it brackets other logograms with a glyph lacuna "
                    "(NOTES)"},
    "HT140": {
        "changes": ["R730-13"], "after_steps": ["A"],
        "edits": [("restored_divider_not_a_sign", WT, 15, [(U + X34 + SI + LACUNA, "U-*34-SI-[?]")],
                   [(U + X34 + SI + LACUNA, "U-*34-SI"), (DIVIDER, DIVIDER)])],
        "strings": {},
        "ref": "GORILA I 237 (tabular copy '.2 U *34 SI' with empty half brackets in the divider column, where line .1's "
               "rows carry ticks; normalised copy '.2 U *34 SI ⌞ ⌟ *86 SI *118 KA'); Younger HT 140 (his table as GORILA "
               "gives it, '.2 U-*34-SI [•]', with a space before [•]; his own reading '.2 U-*34-SI • [•]-SI-*118 KA 3', "
               "and his note that 'U-*34-SI [•]-SI' is then parallel with line .1's 'U-*34-SI *86-SI-NI')",
        "evidence": "GORILA I 237 sets the traces after U-*34-SI in the divider column of its tabular copy, and Younger "
                    "reads a divider after the word, with his lost sign at the start of the next one, where GORILA reads "
                    "*86. Step A's U-*34-SI-[?], a lost sign at the end of the word, matches neither source: the class of "
                    "HT 27b, whose criterion (Younger's [•] set apart from the word) holds here. The baseline's "
                    "U-*34-SI | DIVIDER returns; translatedWords had kept the baseline's tokens, so the three lists are in "
                    "step again (50). The glyph strings keep the site's LACUNA DIVIDER LACUNA, as step A left them. Step H "
                    "brackets the restored word (U-*34-SI[), because its glyph token ends in a lacuna"},
}

# ---------------------------------------------------------------------------- recorded, not applied
_YG = "against Younger"
OPEN_VARIANTS = {
    "TY3a": [{"locus": "token 8 (.1-2)", "baseline": "NE-KI", "alternative": "NE | KI+[ ]", "status": "OPEN_EDITION",
              "source": "R730: GORILA I 327's tabular copy sets NE left of the logogram column and KI+[ ] in it, and NE "
                        "ends line .1 while KI+[ ] begins .2 (GORILA V's locus TY 3a.1-2); GORILA V 181 and 248 number the "
                        "group one complex sign, A 514 '24''[ ]67'; Younger's logogram column has one entry, 'NE KI+[ ] 5'. "
                        "Where only the tabular columns set a complex sign's parts apart, GORILA V's numbering governs "
                        "(NOTES['complex signs'])",
              "layer": {"step": "G2", "reading": ["NE+KI+[ ]"],
                        "note": "R730-01 writes the group as one complex sign with its lost element (the user's decision "
                                "of 2026-10-12)"}}],
    "KH7a": [{"locus": "line .1 (tokens 0-1)", "baseline": "NE | DIVIDER | KI, *334",
              "alternative": "]NE | *317+KI+*334 (A 641, underdotted)", "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R730: GORILA V 78 (corrigendum to GORILA III 29: an underdotted 317 beside KI replaces "
                        "']NE-[·]-KI'), V 180 (']24', class F, underdotted, at KH 7a.1) and V 248 and 296 (A 641 "
                        "'317''67''334'); SigLA KH 7a (occ 1 unidentified, occ 2 A641); " + _YG + " (']NE-[•]-KI *334 4') "
                        "and the uncorrected GORILA III 29 (']NE-[·]-KI | *334 4', KI 'inséré après coup ou en ligature?')",
              "layer": {"step": "A", "reading": ["NE-[?]-KI"],
                        "note": "step A writes Younger's and GORILA III 29's illegible sign into the word"}}],
    "HT27b": [{"locus": "line .6 (tokens 34-36)", "baseline": "VIN | DIVIDER | GRA",
               "alternative": "VIN GRA, nothing between (A 597 ]131a'120')", "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R730: GORILA I 51 (.6 ']VIN GRA ·' in the tabular copy, 'VIN GRA ·' in the normalised copy) and "
                         "GORILA V 274 (A 597 at HT 27b.2.6); GORILA V 274 and 277 draw A 597 with a dot between VIN and "
                         "GRA, after .2; " + _YG + " ('VINa [•] GRA •', a divider restored as at b.2) and the record's "
                         "fields. Step A had written '[?]-GRA'; R730's step G2 restores the baseline's tokens",
               "layer": {"step": "H", "reading": ["]GRA"],
                         "note": "step H marks the lacuna the glyph field stores before GRA, the closing bracket of "
                                 "Younger's restored divider (the opening one follows VIN, whose label step H does not "
                                 "mark); GORILA I 51 prints no break between VIN and GRA"}}],
    "HT33": [{"locus": "line .2 (token 4)", "baseline": "QA2+[?]+RE+PU (A509)", "alternative": "QA2+[?]+PU (A 510)",
              "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R730: GORILA V 173 (A 510 at HT 33.2; A 509 only at HT 45b.1) and GORILA I 63 (a cup with PU and "
                        "no RE prongs); " + _YG + " ({*509}) and SigLA HT 33 (occ 5 A509), which agree with the baseline"}],
    "HT45b": [{"locus": "line .3 (token 20)", "baseline": "QA2+[?]+RE+PU (A509)", "alternative": "QA2+[?]+PU (A 510)",
               "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R730: GORILA V 173 (HT 45b.3, underdotted, under A 510); GORILA I 86-87 draws the .3 cup in the "
                         "break much like .1's A 509, so the disagreement may be internal to GORILA; " + _YG + " ({*509}) "
                         "and SigLA HT 45b (occ 9 A509)"}],
    "KN2": [{"locus": "line .2 (token 6)", "baseline": "I+*301 (A520)",
             "alternative": "A 519 '28''301' (I beside *301; no code point)", "status": "OPEN_EDITION_VS_YOUNGER",
             "source": "R730: GORILA V 191 and 283 (A 519 at KN 2.2; A 520 only at HT Wa 1022) and SigLA KN 2 (occ 4 A519); "
                       "the record's transcription stores I and *301 as two glyphs (AB028 A301), which fits A 519; GORILA I "
                       "258-259 draws I's stem meeting the long stroke of 301; " + _YG + " ({*520})"}],
    "KHWc2117": [{"locus": "face b (token 2)", "baseline": "*86+'*188' (A565)", "alternative": "*86+*188 (A 566)",
                  "status": "OPEN_EDITION_VS_YOUNGER",
                  "source": "R730: GORILA V 271 and 281 (KH Wc 2117b under A 566), GORILA V 47's copy and SigLA (A566); the "
                            "record's transcription stores A566; " + _YG + " ({*565})"}],
    "KH14": [{"locus": "line .1 (token 5)", "baseline": "CYP", "alternative": "CYP+E (A 626)",
              "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R730: GORILA V 286 (KH 14.1 under A 626); GORILA III 45's normalised copy draws CYP with E (its "
                        "tabular copy plain CYP 6[), and GORILA V 78 (corrigenda to vol. III) adds the E to the tabular "
                        "copy; SigLA KH 14 (occ 5 A626); " + _YG + " ('*303 6[')"}],
    "TY3b": [{"locus": "line .4 (token 18)", "baseline": "PA-OLE+MI", "alternative": "PA-MI[ (a sign group)",
              "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R730: GORILA V 253 ('03-73[' at TY 3b.4) and 285 (A 622 only at TY 3a.2.5 and 3b.1-2); GORILA I "
                        "329 sets 'PA MI[' in the word column; SigLA TY 3b (occ 13-14 pa, mi); " + _YG + " ('PA OLE+MI[')"}],
    "KH94": [
        {"locus": "line .1 (token 2)", "baseline": "QA-PU", "alternative": "QA2+[?]+PU (A 510, one complex sign)",
         "status": "OPEN_EDITION",
         "source": "R730: the first edition (Hallager, Vlasakis & Markoulakis, papers/KH94.pdf, 36-37) prints '.1 ]A "
                   "5̣1̣0̣[' with the number underdotted: three almost parallel bent strokes that 'might perhaps be restored "
                   "as A 510', and its n. 9 notes that the PU element would be atypical; Younger's note 'perhaps QA2+[?]+PU "
                   "{*510}' (his text ']QA+[ ]+PU', QA underlined); the record's transcription stores U+106BB (A510), its "
                   "words and parsedInscription QA and PU; SigLA reads one unread syllabogram. KH 94 is not in GORILA",
         "layer": {"step": "G2", "reading": ["QA+[?]+PU"],
                   "note": "R730-01 writes the stored glyphs' labels joined by '+'; the identification as A 510 stays "
                           "open"}},
        {"locus": "lines .2-.3 (token 6)", "baseline": "I-ZA", "alternative": ".2 ]17 I[ | .3 ]ZA[",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R730: the first edition (36-37: '.2 ]17 AB 28[', '.3 ] AB 17[') and the record's transcription (]17 I[ "
                   "and ]ZA[ on separate lines); " + _YG + " ('.2-3 I [ ] ZA[')",
         "layer": {"step": "H", "reading": ["I-[?]-ZA["],
                   "note": "step H marks the glyph field's two lacunae: Younger's shape, not the first edition's"}}],
    "KHWa1001": [{"locus": "token 0", "baseline": "*316+KI",
                  "alternative": "A+KI: first component AB08, read A-KI-DA-RO with token 1",
                  "status": "OPEN_EDITION",
                  "source": "R730: GORILA III 104 (normalised text 08-67-01-02, A-KI-DA-RO), Younger's note (the sign "
                            "resembles *08 rather than *317; '.a-.g: A-KI-DA-RO') and Davis (after R709's "
                            "INTERPRETIVE_COMPOSITES, which leaves the first component's identity unsettled), against "
                            "GORILA V 248 and 296 (A 640 317'67') and Younger's transcription ('*317+KI {*640}')",
                  "layer": {"step": "G2", "reading": ["*317+KI"],
                            "note": "R730-06 gives the label of the stored glyph as GORILA V defines it; the sign's "
                                    "identity stays open"}}],
    "KHWa1002": [{"locus": "token 0", "baseline": "*316+KI",
                  "alternative": "A+KI: first component AB08, read A-KI-DA-RO with token 1",
                  "status": "OPEN_EDITION",
                  "source": "R730: as KH Wa 1001 (GORILA III 104; Younger's note; Davis after R709), against GORILA V 248 "
                            "and 296 (A 640 at KH Wa 1002α)",
                  "layer": {"step": "G2", "reading": ["*317+KI"],
                            "note": "R730-06 gives the label of the stored glyph as GORILA V defines it; the sign's "
                                    "identity stays open"}}],
    "HT24a": [{"locus": "lines .1, .4, .5 (after tokens 0, 15, 18)", "baseline": "no divider",
               "alternative": "word divider (U+10101) after KU-PA₃-RI-JA, PA-SA-RI-JA and RU-I-KO",
               "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R730: GORILA I 42 (drawing: a dot at each place) and 43 (normalised copy '.1 KU-PA3-RI-JA · KI', "
                         "'.4 PA-SA-RI-JA · MA+RU ME[', '.5 RU-I-KO · MA+RU['; tabular copy: a tick before KI on .1), "
                         "GORILA V 71 (corrigenda, Tabulaire: ticks on rows HT 24a.4 and .5) and V 266 (A 546 with the dot "
                         "before KI); " + _YG + " (HT 24 a.1, a.4, a.5: no divider, although his tables mark dividers "
                         "elsewhere in this layout, e.g. HT 2.1 'A-KA-RU •', HT 23 b.1 'NI-RA •'), every field of the "
                         "record and PR #14's build. SigLA's drawing is a tracing of GORILA I 42"}],
    "HT14": [{"locus": "line .3 (after token 19)", "baseline": "no divider",
              "alternative": "word divider (U+10101) after A-PU₂-NA-DU", "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R730: GORILA I 28's drawing (a dot after A-PU₂-NA-DU) and GORILA V 71 (corrigenda, Tabulaire: a "
                        "tick before GRA 45 on row HT 14.3); GORILA I 29's copies lack it; " + _YG + " ('.3-5 A-PU₂-NA-DU "
                        "GRA 45') and every field of the record"}],
    "HT16": [{"locus": "line .4 (after token 13)", "baseline": "no divider",
              "alternative": "word divider (U+10101) after SA-PO", "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R730: GORILA I 33's normalised copy ('.4 SA PO · ZE') and GORILA V 71 (corrigenda, Tabulaire: a "
                        "tick on row HT 16.4; GORILA I 33's tabular copy has none); " + _YG + " ('.4 SA-PO ZE K') and every "
                        "field of the record"}],
    "HT121": [{"locus": "line .1 (after token 0)", "baseline": "no divider",
               "alternative": "word divider (U+10101) after KI-RI-TA₂", "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R730: GORILA I 205's normalised copy ('.1 KI RI TA2 · OLE+QE+DI') and GORILA V 74 (corrigenda, "
                         "Tabulaire: a tick on row HT 121.1; GORILA I 205's tabular copy has none); " + _YG + " ('.1 "
                         "KI-RI-TA2 OLE+QE+DI {*623} 10') and every field of the record"}],
    "PHWc37": [{"locus": "faces a-b (tokens 0-1)", "baseline": "KA-*314-SI | *320",
                "alternative": "KA-*314-SI-*320 (one sign group across faces a-b)", "status": "OPEN_EDITION_VS_YOUNGER",
                "source": "R730: GORILA V 209 and 295 ('77-314-41-320', PH Wc 37a-b, the 314 underdotted) and GORILA II 94 "
                          "(KA *314 SI on face a, *320 on face b); " + _YG + " (a: KA-PU3-SI in the statement column, *320 "
                          "in the logogram column)"}],
    "PHWc39": [{"locus": "faces a-b (tokens 0-1)", "baseline": "JA-DI | RO",
                "alternative": "JA-DI-RO (one sign group across faces a-b)", "status": "OPEN_EDITION_VS_YOUNGER",
                "source": "R730: GORILA V 228 ('57-07-02', PH Wc 39a-b) and GORILA II 94 (JA DI on face a, RO on face b); "
                          + _YG + " (a: JA-DI in the statement column, b: RO in the logogram column)"}],
    "PHWc40": [{"locus": "faces a-b (tokens 0-1)", "baseline": "TI-TI-MA | NA",
                "alternative": "*320-*320-MA-RO (one sign group across faces a-b; RO underdotted)",
                "status": "OPEN_EDITION_VS_YOUNGER",
                "source": "R730: GORILA V 265 ('320-320-80-02', PH Wc 40a-b, the 02 underdotted), GORILA II 95 (*320 *320 MA "
                          "on face a, RO on face b) and SigLA PH Wc 40a (A320 A320 AB80); " + _YG + " (a: TI-TI-MA in the "
                          "statement column, b: NA in the logogram column) and every field of the record"}],
}
# notes on R654 open variants; 'layer': the layer's reading where a step rewrote the locus (a changelog row of that step
# for the record must contain the reading, and the reading must occur once in transliteratedWords). Each supersedes
# R729's 'layer' entry for the variant.
VARIANT_NOTES = {
    "APZa2": {"decision": "R636-APZA2",
              "layer": {"step": "H", "reading": ["I-NA-JA-RE-TA["],
                        "note": "since R730 the layer reads the two fragments apart, as GORILA IV 5 prints them "
                                "(I-NA-JA-RE-TA[ ]QA ·, TA underdotted; HM 2479 and 2480 drawn apart), and step H marks "
                                "the break after TA; step G2 undid step A's single [?] for the gap. Younger has three lost "
                                "signs there (TA [ • • • ]-QA). R729's note read ]-QA: both copies print ]QA. The variant "
                                "(TA / NU) stays open"}},
    "KNZa10": {"decision": "R635-KNZA10",
               "layer": {"step": "G2", "reading": ["JA-SA-SA-RA-MA-NA"],
                         "note": "since R730 the layer joins NA to JA-SA-SA-RA-MA across the corner, as GORILA IV 9's "
                                 "continuous copy, GORILA V 156 and 229 ('57-31-31-60-80-06', KN Za 10a-b) and Younger read "
                                 "it, on face a's line, as lineara.xyz encodes KO Za 1; the transcription keeps the face "
                                 "break. Step A joins DA-WA-[?]-DU-WA-TO, as GORILA IV 9, GORILA V 141 and Younger print it; "
                                 "SigLA reads the same word with its third sign unread"}},
}
# R729's open variants whose locus step G2 rewrote (R730-15's '+' in the four roundel and nodule pairs): a 'layer'
# entry gives the layer's reading, checked as above; R729's fields stay as they are ('baseline' is the frozen baseline's
# reading). Each is matched on R729's locus and source prefix, exactly once.
_PAIR = ("since R730 the layer writes the pair {t}, with '+', as it writes every GORILA complex sign that contains a "
         "logogram (R730-15, the user's decision of 2026-10-14); it stays one token")
R729_VARIANT_LAYERS = {
    "HTWc3016": [{"locus": "face b (token 1)",
                  "layer": {"step": "G2", "reading": ["*304+PA+CYP+D"], "note": _PAIR.format(t="*304+PA+CYP+D")}}],
    "HTWc3017": [{"locus": "face b (token 4)",
                  "layer": {"step": "G2", "reading": ["CYP+D+*304+PA"], "note": _PAIR.format(t="CYP+D+*304+PA")}},
                 {"locus": "face b, between CYP+D and *304+PA (inside token 4)",
                  "layer": {"step": "G2", "reading": ["CYP+D+*304+PA"],
                            "note": _PAIR.format(t="CYP+D+*304+PA") + ", with no divider"}}],
    "HTWeWc3020": [{"locus": "face b (token 1)",
                    "layer": {"step": "G2", "reading": ["*304+PA+CYP+D"], "note": _PAIR.format(t="*304+PA+CYP+D")}}],
    "HTWa1021bis": [{"locus": "token 0",
                     "layer": {"step": "G2", "reading": ["*304+PA+CYP+D"], "note": _PAIR.format(t="*304+PA+CYP+D")}},
                    {"locus": "second element of token 0",
                     "layer": {"step": "G2", "reading": ["*304+PA+CYP+D"],
                               "note": _PAIR.format(t="*304+PA+CYP+D") + "; its second element stays CYP+D"}}],
}
# R654 variants a later step settled: R654's five fields stay as they are; 'resolution' says how. Guards: R654's
# decision equals the open variant (its five fields) exactly once; each listed change-log row exists; the reading is
# transliteratedWords without line breaks and dividers; normalised (brackets and '-[?]' dropped) it is SigLA's own
# order, with R635's sort undone and the joined word read as one; R635's order is R654's alternative; translatedWords is
# in step and holds the listed glosses.
RESOLVED_VARIANTS = {
    "KNZa10": [{"decision": "R635-KNZA10",
                "rows": [["A", "illegible_sign_split (merged)", "divider token 7", "DA-WA | DIVIDER | DU-WA-TO",
                          "DA-WA-[?]-DU-WA-TO"],
                         ["G2", "sign_group_across_corner", "tokens 2-5", "JA-SA-SA-RA-MA \n NA DIVIDER",
                          "JA-SA-SA-RA-MA-NA DIVIDER \n"]],
                "reading": ["]TA-NU-MU-TI", "JA-SA-SA-RA-MA-NA", "DA-WA-[?]-DU-WA-TO", "I-JA["],
                "joined": ["JA-SA-SA-RA-MA; NA", "JA-SA-SA-RA-MA-NA"],
                "glosses": ["TA-NU-MU-TI", "this dedication", "DA-WA-[?]-DU-WA-TO", "I-JA"],
                "reads": "superseded_lost_sign_marked",
                "ref": "step A (R709 part A): GORILA IV 9 (face b DA-WA-[·]-DU-WA-TO, DU underdotted), GORILA V 141 "
                       "('01-54-[·]-51-54-05', KN Za 10b, one sign group), Younger (DA-WA-[•]-DU-WA-TO) and SigLA's own data "
                       "(KN Za 10b: nine signs, three words; sign 4 unread inside the word of signs 2-7; the alternative's "
                       "DA-WA-DU-WA-TO is the zolden table's rendering, which drops unread signs); step G2 (R730-12): GORILA "
                       "IV 9's continuous copy, GORILA V 156 and 229 ('57-31-31-60-80-06', KN Za 10a-b) and Younger join "
                       "JA-SA-SA-RA-MA-NA; the alternative's word order is R635's sort of SigLA's 'line' column (R729's "
                       "sigla_orders): in SigLA's own order the words are the baseline's"}],
}
FRACTIONS = {"¹⁄₂": "1/2"}
# GORILA V's numbers for R730's complex-sign tokens whose labels do not write them (layer token indices)
GORILA_NUMBERS = {"source": "GORILA V pp. XXIV-XXVII and its index (pp. 143-315)",
                  "TY3a": {"token 8 (.1-2)": "A 514", "token 60 (.7)": "A 544"},
                  "HT93a": {"token 2 (.1)": "A 577", "token 19 (.3-4)": "A 517", "token 28 (.5)": "A 517"},
                  "HT120": {"token 13 (.4)": "A 517"},
                  "HT24b": {"token 4 (.1-2)": "A 531", "token 9 (.2)": "A 539"},
                  "HT38": {"token 14 (.2)": "A 554"},
                  "KHWc2054": {"token 0": "A 605"}, "KHWc2055": {"token 0": "A 605"}, "KH74": {"token 5 (.2)": "A 605"},
                  "KHWc2065": {"token 0": "A 607"},
                  "ZA15a": {"token 1 (.1)": "A 522", "token 9 (.3)": "A 507"}, "HT114b": {"token 0 (.1)": "A 522"},
                  "ZA11b": {"token 9 (.2a)": "A 518"}, "ZA5a": {"token 2 (.1)": "A 593"},
                  "KH11": {"token 19 (.3)": "A 647", "token 39 (.6)": "A 533"}, "KH60": {"token 5 (.2)": "A 543"},
                  "KH13": {"token 9 (.3)": "A 632"}, "KH2": {"token 9 (.2)": "A 636"}, "KH19": {"token 0 (.1)": "A 635"},
                  "PYR1": {"token 1 (.2)": "A 639"}, "HTWc3016": {"token 1 (b)": "A 630"},
                  "HTWeWc3020": {"token 1 (b)": "A 630"}, "HTWa1021bis": {"token 0": "A 631"},
                  "HTWc3017": {"token 4 (b)": "A 625"}}
# where the layer and PR #14's build differ on purpose, the conventions R730 applies, and leads; the census needs every
# record whose text differs from the build to be listed in R729's or R730's NOTES or to carry an open variant
G2_RECORDS = sorted(TEXT)
NOTES = {
    "R730 vs PR #14": {
        "records": G2_RECORDS,
        "note": "since R730 the layer differs on purpose from PR #14's build in every step G2 record but HT 27b and HT 140, "
                "where G2 restores the baseline's tokens, which the build keeps. In the other G2 records the build keeps the "
                "baseline's text, apart from what R728's and R729's notes and open variants already record: the erasures "
                "steps B and E removed (HT 115a, HT 36), upstream 9c81beb's split of *304+PA (HT 127a and the four "
                "roundel and nodule pairs) and MA 4a's numeral. HT 127a's difference includes line .3's lacuna after the "
                "numeral, in words and both glyph strings"},
    "step A": {
        "records": ["ARKH4a", "HT106", "HT108", "HT11a", "HT122a", "HT126a", "HT128b", "HT135b", "HT29", "HT31",
                    "HT37", "HT49a", "HT62+73", "HT68", "HT72", "HT79+83", "HT87", "HT94b", "HT95b", "HTW231c",
                    "HTZb158a", "IOZa11", "IOZa13", "KANZa1", "KH50", "KH90", "KN22c", "KNWc43", "KNZa18", "KNZa19",
                    "KNZc7", "PEZg6", "PH1b", "PHZb48", "PK1", "PKZa17", "PKZa9", "PLZf1", "PYRWc4", "SIZg1", "ZA22",
                    "ZA4a", "ZA9"],
        "note": "step A (R709 part A) writes an illegible sign that the digital transcription had turned into a word "
                "divider into the word, as [?] (GORILA's and Younger's notation for one illegible sign); PR #14's build "
                "keeps the baseline's divider. These are the step A records that no other note or open variant covers; "
                "step A's other records are G2 records, or are covered by R729's notes. translatedWords keeps the site's "
                "glosses there (R729's and R730's residue counts)"},
    "complex signs": {
        "records": [],
        "note": "every GORILA complex sign (A 501-A 664) that the layer wrote as one hyphenated token is now one token "
                "written with '+': made only of syllabograms by the user's decision of 2026-10-12, containing a logogram "
                "by the user's decision of 2026-10-14 (the 19 tokens R729 had kept with the baseline's hyphen). GORILA "
                "V's numbering governs over the columns of GORILA I-III's tabular copies (V p. XX: a complex sign may be "
                "a mere juxtaposition of signs): the tabular copies set the parts of 12 of the 19 tokens in two columns "
                "(HT 93a .3-4 and .4-5, HT 120, HT 114b, ZA 11b, KH 2, KH 11 twice, KH 13, KH 19, KH 60, PYR 1) and HT "
                "93a.1's GRA PA3 in the word column, and the layer writes them as GORILA V numbers them; R730-03's splits "
                "are items that the tabular copy sets apart and GORILA V indexes apart. TY 3a's A 514 is an open "
                "variant because its parts also sit on two lines. Some complex signs of GORILA V's index stay separate "
                "tokens: HT 24a.1's A 546 (KI | *559[, R729's split), HT 43.2's A 517 (I | DIVIDER | GRA+PA, a lead), HT "
                "27b's A 590 (tokens 17-19, VIN | DIVIDER | SI) and A 597 (tokens 7-9 and 34-36, VIN | DIVIDER | GRA), "
                "and KH 85's A 633 (]*304[ and CYP, with a line break between). Labels write sign indices in ASCII "
                "digits, as lineara.xyz and the baseline do (GRA+PA3, TA2+CYP, SI+TA2), and join the stored glyphs' "
                "labels in their order. lineara.xyz's sign tables (ideograms.js, tags.js) have the same strings, keyed "
                "to the stored glyphs for TA2+CYP and VIN+SU, to U+106F0 (A577, which HT 93a does not store) for "
                "GRA+PA3, and to decomposed sequences (A303 with the fraction sign D or E; A100-102 with A307) for "
                "*306+CYP+E, *306+VIR+*307, *304+PA+CYP+D and CYP+D+*304+PA; the code points' type labels are the "
                "site's (e.g. *401+*304). Not used, as R730-01 sets aside *301+MI and "
                "*351+*351 (labels that contradict the stored glyph A805): the reversed CYP+*348 for the glyphs *348 "
                "CYP (GORILA's A 647 '348''303'; the layer writes *348+CYP), ME+VINa (ideograms.js; tags.js ME+VINA), "
                "whose VINa differs from the site's own label of the glyph, VIN (the layer writes ME+VIN), bare numbers "
                "(*514, *518, *522, *533) and the hyphenated I-GRA+PA. A complex sign's lost element is written in the "
                "label as GORILA and Younger print it (NE+KI+[ ], KI+[ ]), as the layer writes KU+[ ] and DU+[ ]; at KH "
                "13 the glyph field stores A 632's lost element as a lacuna between *304 and CYP, and the label *304+CYP "
                "leaves it out, as the site's labels of logograms do (the site's table has *304+[ ]+CYP, keyed to the "
                "glyphs *304 *316, which KH 13 does not store); at KH 94 the label QA+[?]+PU renders the stored inner "
                "lacuna as [?], since no edition reads a sign there (the first edition's A 510 is tentative). *351 "
                "occurs only inside A 607 (GORILA V 305), so 'made only of syllabograms' is an assumption for KH Wc "
                "2065's *805+*351"},
    "A 531": {
        "records": ["HT24b"],
        "note": "A 531 has a code point, U+106CB, whose lineara.xyz label is SI+ME-KI; by the user's decision of 2026-10-12 "
                "the layer writes it SI+ME+KI. translatedWords keeps the site's SI+ME-KI"},
    "A805/A806 labels": {
        "records": ["KHWc2054", "KHWc2055", "KHWc2065", "KH74", "PYR1"],
        "note": "A805 stands where GORILA reads *301 (KH Wc 2054, 2055, 2065, KH 74: A 605, A 607) and A806 where GORILA "
                "reads 316+RO (PYR 1: A 639). The labels follow the stored glyph (R709 part C): *805+MI, *805+*351, "
                "*806+VIN. lineara.xyz's own table labels the pair A805 MI '*301+MI'"},
    "KH 94": {
        "records": ["KH94"],
        "note": "KH 94 is post-GORILA (first edition: Hallager, Vlasakis & Markoulakis, papers/KH94.pdf, 36-37). Its line "
                ".1 is written QA+[?]+PU, the stored glyphs' labels; the first edition's tentative A 510 is an open variant, "
                "and so are lines .2-.3, where the first edition and the transcription read ]17 I[ and ]ZA[ on two lines "
                "and Younger one group I[ ]ZA["},
    "HT 82": {
        "records": ["HT82"],
        "note": "Younger reads the vase of HT 82.2 as *400VAS ('*400VAS+*304 {*653}', underlined) where GORILA V 73, 287 "
                "and 311 read 401VAS; he still numbers the sign {*653}, the glyph the layer stores"},
    "translatedWords": {
        "records": [],
        "note": "every G2 record has its three token lists in step: the same length, with dividers and line breaks at the "
                "same indices. Splits take the site's glosses of the parts (the label where the site has the part "
                "nowhere else). A word joined across a corner drops the second part's gloss and keeps the first part's "
                "site gloss, by the decision (KN Za 10 'this dedication', PK Za 11 A, PK Za 14 TU-ME, IO Za 16 '\"to\" "
                "A-SA-SA-RA', IO Za 12 JA-SA); the site itself writes KO Za 1's I-PI-NA-MA whole and glosses it 'a "
                "favour'. Step A's merged words, which the site has nowhere else, take their label (KH 11's "
                "A-DU-[?]-ZA, KN Za 10's DA-WA-[?]-DU-WA-TO); its word-and-lost-sign tokens keep the word's gloss (TY 3a "
                "A-DU-[?], HT 97a DE-[?], PK Za 11 SI-RU-[?], IO Za 2 I-[?]). A gloss follows the reading an earlier "
                "step adopted (HT 36's 44; [?] at KH 91, MI 2 and IO Za 12, where step A read a divider as an illegible "
                "sign and the divider's gloss had stayed). Glosses of text earlier steps removed go (HT 36, HT 115a: "
                "R729's notes 'erasures' and 'translatedWords', which describe those glosses, no longer apply to these "
                "two records), and so do step A's stale divider glosses (TY 3a, HT 97a, PK Za 11, AP Za 2, IO Za 2). "
                "Relabels change transliteratedWords only and keep the site's gloss by design, usually the old label "
                "(e.g. *401+RO, *307+*387, NE-KI, *805-MI, GRA-PA₃), as R729 kept *560-RE"},
    "corner joins": {
        "records": ["KNZa10", "PKZa11", "PKZa14", "IOZa16", "IOZa12"],
        "note": "a word across a corner or face break is one token on the face line that holds most of its signs, with "
                "the divider after it; parsedInscription follows the token lists and only the transcription keeps the "
                "physical break, as lineara.xyz encodes KO Za 1 (GORILA IV 20, V 154). PK Za 12's JA-PA-QA crosses a "
                "corner only in Younger (GORILA IV 38 and V 228 place it on face d), and HT Wc 3014's faces are merged "
                "into one line in every field"},
    "KH Wa 1001/1002": {
        "records": ["KHWa1001", "KHWa1002"],
        "note": "R730 settles the label, not the sign's identity: *317+KI is the stored glyph A640 as GORILA V 248 and 296 "
                "define it; whether its first component is *317 or AB08 (A-KI-DA-RO: GORILA III 104, Younger's note, Davis "
                "after R709) is an open variant"},
    "KU-RO lines": {
        "records": [],
        "note": "R730-06's relabels touch three records with a KU-RO or KI-RO line: HT 39 (the commodity of ]KU-RO *407+A "
                "100), HT 85a (KU-RO[ 66) and HT 15 (KI-RO 400). HT 130, which also holds ]KU-RO[, is an R730-03 record "
                "(its .5 SI CYP 8 is split), not an R730-06 one. R730's adoption round re-runs the KU-RO and KI-RO rounds "
                "(R397, R459, R533, R558)"},
    "HT 127a": {
        "records": ["HT127a"],
        "note": "line .3's numeral takes GORILA I 219's break in the glyph field only (words and both glyph strings), as "
                "the README's damage conventions require; PR #14's build ends the line in a bare 1. R547, one of R712's "
                "sources, counts one more glyph-damaged slot in HT 127a"},
    "underdots": {
        "records": [],
        "note": "the layer encodes no underdots. GORILA's underdotted readings that R730 adopts or records carry no mark, "
                "among them HT 82's vase, HT 127a's numeral, the cup of HT 45b.3, KH 7a's 317, the 22 of HT 115a's A 576, "
                "the MA of the monogram at PH 3a .3 and KH 43 .1, KH 74.2's ]SI, HT 36.1's A 638, HT 24b's *118 on .1-2, "
                "the 28 of ZA 11b's A 518, PK Za 11's A (now inside A-SA-SA-RA-ME), AP Za 2's TA, KN Za 10's DU, the 314 "
                "of PH Wc 37 and the RO of PH Wc 40"},
    "KH 43": {
        "records": [],
        "note": "not edited. The token lists and parsedInscription follow tabular rows (GORILA III 71's tabular copy has "
                "two rows, both numbered .1), and the transcription gives the physical line; GORILA III 70-71 and V 206 "
                "and 255 put WI+ZE[ (A 527) on line .1, as V 266 puts the monogram (A 562), and Younger numbers his row "
                ".2"},
    "HT 24a": {
        "records": [],
        "note": "not edited by R730: its three dividers, which only GORILA prints, are an open variant, and R729's NOTES "
                "and GORILA_NUMBERS for HT 24a stand"},
    "step H": {
        "records": [],
        "note": "step H brackets single logogram tokens whose labels pass R710's sign test: at least 78 rows on R729's "
                "layer and 79 on R730's (counted for twelve labels: GRA, OLE, NI read as FIC, *118, *131C, *21F, *21M, "
                "*22F, *556, *557, *559, *801), although data/corpus_current/README.md limited it to syllabic tokens; "
                "the main filters read the glyph field and are not affected, but transliteration-only readers are (R558 "
                "counts HT 24a's *559[ as damaged; the sign reader scores TY 3a's OLE[ as gold signs). It also writes a "
                "[?] inside a word wherever the glyph field "
                "has a lacuna there (24 rows on either layer). Some of these are lost signs (PE 2's RU-PI-[?]-*305-MI); "
                "others are the edge of a restoration bracket, not a lost sign (IO Za 2's JA-SA-SA-RA-[?]-ME and, since "
                "R730, U-NA-KA-NA-[?]-SI[; IO Za 9's JA-SA-SA-[?]-RA-ME; TL Za 1's I-PI-[?]-NA-MA). A later round "
                "changes step H behind its own build flag, so that earlier layers still rebuild"},
    "R709 part A": {
        "records": ["APZa2", "IOZa2", "HT27b", "HT140"],
        "note": "R709 part A's 69 detections include five that are not illegible signs: AP Za 2's two gaps between "
                "fragments, IO Za 2's partly preserved divider, and the dividers Younger sets apart from the word at HT "
                "27b and HT 140. Step G2 undoes them; R709 and step A stay as they are (pinned), so the README's class A "
                "line counts the detections. R730's review read Younger's notation at the other detections that have a "
                "Younger file and found no other [•] set apart from the word step A attached it to (KN Za 18's and 19's "
                "are separated from it only by a lacuna); HT 62+73, HT 79+83 and HT W 231c have no Younger file. Step A "
                "leaves the glyph strings as the site writes them (LACUNA DIVIDER LACUNA) at all its detections, so AP Za "
                "2's glyph strings still show a divider glyph between the fragments, which its token lists no longer "
                "carry"},
    "leads": {
        "records": [],
        "note": "not R730's: KN Zg 57a's token 0 is labelled *401+RU on glyph A652 (401VAS+RA), the same label-glyph "
                "contradiction, with no GORILA or Younger file (Kanta, Nakassis, Palaima & Perna 2024 mention only "
                "'vas+PA, vas+RU'); HT 128a a.1 'PA-RA •' and KH 99 .1 'PA-RI-DE •' are line-final dividers in Younger "
                "that the baseline lacks, unchecked against GORILA (for a divider census); PK Za 11's a-b place, where "
                "the two DIV tokens render Younger's bracketed bullets and GORILA IV 34 reads TE-[··]-DA against the "
                "baseline's RE; IO Za 2 line .2, where GORILA V 19 reads I-DA-[ against the layer's I-[?]; HT 34's "
                "possible lost sign (GORILA's half brackets; Younger 'SI[ ]I+[?]'); HT 43.2, where GORILA V numbers I "
                "beside GRA+PA A 517 (written I+GRA+PA at HT 93a and HT 120) but the layer, after Younger ('I • GRA+PA'), "
                "has I | DIVIDER | GRA+PA, and GORILA I 83's apparatus leaves the divider uncertain; HT 27b's A 590 and "
                "A 597 and KH 85's A 633, complex signs of GORILA V's index that the layer writes as separate tokens; HT "
                "11b.1, where GORILA I 23's normalised copy has a mark between ]DE-NU and RU-RA₂ and GORILA V 71 a "
                "Tabulaire row (for the divider census); GORILA V's other sign groups indexed across two faces (loci "
                "'a-b'), which R730 did not check one by one (it records PH Wc 37, 39 and 40); HT 140.2's next word, "
                "where Younger reads a lost sign ([•]-SI-*118) and GORILA *86; KH 103's OLE-JA and OLE-TA, PE Ws "
                "GRA-TI-E and PE Wy 5 OLE-*307, which every filter counts (post-GORILA; editions not read)"},
}
# the build's other changes to step G2's records, which are not readings (GORILA links)
_OUTSIDE = {
    "APZa2": ["papers/GORILA-Vol4.pdf#page=46", "papers/GORILA-Vol4.pdf#page=47"],
    "HT27b": ["papers/GORILA-Vol1.pdf#page=84", "papers/GORILA-Vol1.pdf#page=86"],
    "KH11": ["papers/GORILA-Vol3.pdf#page=62", "papers/GORILA-Vol3.pdf#page=63"],
    "KH13": ["papers/GORILA-Vol3.pdf#page=66", "papers/GORILA-Vol3.pdf#page=67"],
    "KH19": ["papers/GORILA-Vol3.pdf#page=74", "papers/GORILA-Vol3.pdf#page=75"],
    "KH2": ["papers/GORILA-Vol3.pdf#page=46", "papers/GORILA-Vol3.pdf#page=47"],
    "KH31": ["papers/GORILA-Vol3.pdf#page=86", "papers/GORILA-Vol3.pdf#page=87"],
    "KH60": ["papers/GORILA-Vol3.pdf#page=106", "papers/GORILA-Vol3.pdf#page=107"],
    "KH74": ["papers/GORILA-Vol3.pdf#page=116", "papers/GORILA-Vol3.pdf#page=117"],
    "KH9": ["papers/GORILA-Vol3.pdf#page=58", "papers/GORILA-Vol3.pdf#page=59"],
    "KHWa1001": ["papers/GORILA-Vol3.pdf#page=128", "papers/GORILA-Vol3.pdf#page=129"],
    "KHWa1002": ["papers/GORILA-Vol3.pdf#page=128", "papers/GORILA-Vol3.pdf#page=129"],
    "KHWc2054": ["papers/GORILA-Vol3.pdf#page=158", "papers/GORILA-Vol3.pdf#page=159"],
    "KHWc2055": ["papers/GORILA-Vol3.pdf#page=158", "papers/GORILA-Vol3.pdf#page=159"],
    "KHWc2065": ["papers/GORILA-Vol3.pdf#page=162", "papers/GORILA-Vol3.pdf#page=163"],
    "PKZa11": ["papers/GORILA-Vol4.pdf#page=74", "papers/GORILA-Vol4.pdf#page=75"],
    "PKZa14": ["papers/GORILA-Vol4.pdf#page=82", "papers/GORILA-Vol4.pdf#page=83"],
    "ZA11b": ["papers/GORILA-Vol3.pdf#page=196", "papers/GORILA-Vol3.pdf#page=199"],
    "ZA15a": ["papers/GORILA-Vol3.pdf#page=206", "papers/GORILA-Vol3.pdf#page=207"],
    "ZA5a": ["papers/GORILA-Vol3.pdf#page=176", "papers/GORILA-Vol3.pdf#page=177"],
}
OUTSIDE = {rid: {"imageRightsURL": v} for rid, v in sorted(_OUTSIDE.items())}
# GORILA sign groups that contain a complex sign and stay one multi-sign word (GORILA V indexes them as sign groups)
SIGN_GROUPS = {"HT34": "SI-*516 (GORILA V 191 and 208: '41-28+[?]', a sign group, at HT 34.1)",
               "HT26b": "*188-*86 (GORILA V 281: '188-86', a sign group, at HT 26b.4; Younger's {*565} is a cross-reference)"}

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
        if not spec.get("changes") or not spec.get("ref") or not spec.get("evidence"):
            raise AssertionError(f"{rid}: every record names its changes, ref and evidence")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            if set(v) - {"locus", "baseline", "alternative", "status", "source", "layer"} or not v["source"].startswith(
                    "R730:"):
                raise AssertionError(f"{rid}: an open variant has unknown keys or no 'R730:' source")
    for rid, entries in R729_VARIANT_LAYERS.items():
        for e in entries:
            lay = e["layer"]
            if set(e) != {"locus", "layer"} or set(lay) != {"step", "reading", "note"} or not isinstance(
                    lay["reading"], list):
                raise AssertionError(f"{rid}: an R729 variant's 'layer' entry has unknown keys")
    for rid, entries in RESOLVED_VARIANTS.items():
        for e in entries:
            if not (isinstance(e["rows"], list) and all(len(r) == 5 for r in e["rows"]) and isinstance(e["reading"], list)):
                raise AssertionError(f"{rid}: 'rows' must be lists of five, 'reading' a list")
            if e["reads"] != "superseded_lost_sign_marked":
                raise AssertionError(f"{rid}: unknown 'reads'")
    if set(OUTSIDE) - set(TEXT):
        raise AssertionError("OUTSIDE names a record step G2 does not touch")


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
    if not bad and not (len(lists["words"]) == len(lists["transliteratedWords"]) == len(lists["translatedWords"])):
        bad.append(f"{rid}: the three token lists end out of step ({len(lists['words'])}, "
                   f"{len(lists['transliteratedWords'])}, {len(lists['translatedWords'])})")
    if not bad:
        for mark, name in ((DIVIDER, "dividers"), (NL, "line breaks")):
            at = [[k for k, t in enumerate(lists[f]) if t == mark] for f in LISTS]
            if not at[0] == at[1] == at[2]:
                bad.append(f"{rid}: {name} at different indices in the three token lists")
    return lists, strings, bad


def record_guards(rid: str, rec: dict) -> list:
    """The failures of one record against the tokens and fragments its edits expect (empty when all hold)."""
    return _simulate(rid, rec)[2]


def guards(base: dict) -> list:
    """The baseline-anchored records (after_steps []): every edit's expected baseline tokens and fragments. The other
    records are guarded inside R710's build, where step G2 runs."""
    bad = []
    for rid in sorted(TEXT):
        if not TEXT[rid]["after_steps"]:
            bad += record_guards(rid, base[rid]) if rid in base else [f"{rid}: not in the baseline"]
    return bad


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's corrections in place. Returns the log entries [(kind, locus, before, after, ref)]; a
    parsedInscription and transcription with the same fragment list share one row, as in R728 and R729."""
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


def provenance(rid: str, n_before: int) -> list:
    """For a G2 record whose words and transliteratedWords had n_before tokens before G2: for each token after G2, the
    set of earlier token indices it comes from (an edit that keeps the number of tokens maps them one to one; any other
    gives each new token the whole replaced slice)."""
    prov = [{i} for i in range(n_before)]
    for kind, fields, i, before, after in TEXT[rid]["edits"]:
        if "transliteratedWords" not in fields:
            continue
        if len(before) == len(after):
            continue
        merged = set().union(*prov[i:i + len(before)]) if before else set()
        prov[i:i + len(before)] = [set(merged) for _ in after]
    return prov


def _variant(d) -> dict:
    """An R654 decision as R710 records an open variant."""
    return {"locus": d.locus, "baseline": d.baseline, "alternative": d.alternative, "status": d.status, "source": d.source}


def _occurs_once(tokens: list, reading: list) -> bool:
    n = len(reading)
    return len([i for i in range(len(tokens) - n + 1) if tokens[i:i + n] == reading]) == 1


def _row_has(log_rows: list, rid: str, step: str, reading: list) -> bool:
    """A change-log row of `step` for `rid` whose 'after' value holds the reading's tokens as a run (labels may contain
    a space, as KI+[ ] does, so the run is matched as text between token boundaries)."""
    want = show(reading)
    for r in log_rows:
        if r[0] == rid and r[1] == step:
            a = r[5]
            if a == want or a.startswith(want + " ") or a.endswith(" " + want) or f" {want} " in a:
                return True
    return False


_R729 = None


def _r729():
    """R729's module (pinned), for its SigLA orders."""
    global _R729
    if _R729 is None:
        spec = importlib.util.spec_from_file_location("r729_for_r730", ROOT / "analysis" / "r729_open_items_errata.py")
        _R729 = importlib.util.module_from_spec(spec)
        sys.modules["r729_for_r730"] = _R729
        spec.loader.exec_module(_R729)
    return _R729


def _layer_entry(rid: str, lay: dict, corpus: dict, log_rows: list) -> dict:
    after = " ".join(lay["reading"])
    if not _row_has(log_rows, rid, lay["step"], lay["reading"]):
        raise AssertionError(f"R730 {rid}: no step {lay['step']} row holds {after!r}")
    if not _occurs_once(corpus[rid].get("transliteratedWords") or [], lay["reading"]):
        raise AssertionError(f"R730 {rid}: {after!r} does not occur once in transliteratedWords")
    return {"round": "R730", "step": lay["step"], "reading": after, "note": lay["note"]}


def annotate(corpus: dict, variants: dict, resolved: dict, log_rows: list, decisions: list):
    """R730's annotation pass, run by R710's build after step H and R729's pass. Adds 'layer' entries to R729's open
    variants whose locus step G2 rewrote, adds R730's open variants (with their 'layer' entries checked), replaces R729's
    'layer' entries on the noted R654 variants, and moves the settled R654 variants to resolved_variants. Returns
    (variants, resolved)."""
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    resolved = {k: copy.deepcopy(v) for k, v in resolved.items()}
    dec = {d.decision_id: d for d in decisions}
    rows = {tuple(r[:6]) for r in log_rows}
    for rid, entries in R729_VARIANT_LAYERS.items():
        for e in entries:
            hits = [x for x in variants.get(rid, []) if x.get("locus") == e["locus"]
                    and x.get("source", "").startswith("R729:")]
            if len(hits) != 1 or "layer" in hits[0]:
                raise AssertionError(f"R730 {rid}: R729's variant at {e['locus']!r} is not open exactly once without a "
                                     f"'layer' entry")
            hits[0]["layer"] = _layer_entry(rid, e["layer"], corpus, log_rows)
    for rid, vs in OPEN_VARIANTS.items():
        if rid not in corpus:
            raise AssertionError(f"R730: open variant on {rid}, which is not a record")
        for v in vs:
            v = copy.deepcopy(v)
            if "layer" in v:
                v["layer"] = _layer_entry(rid, v["layer"], corpus, log_rows)
            variants[rid] = variants.get(rid, []) + [v]
    for rid, spec in VARIANT_NOTES.items():
        v = _variant(dec[spec["decision"]])
        hits = [x for x in variants.get(rid, []) if {k: x.get(k) for k in v} == v]
        if len(hits) != 1:
            raise AssertionError(f"R730 {rid}: {spec['decision']} is open {len(hits)} times")
        hits[0]["layer"] = _layer_entry(rid, spec["layer"], corpus, log_rows)
    sig = None
    for rid, entries in sorted(RESOLVED_VARIANTS.items()):
        for e in entries:
            d = dec[e["decision"]]
            v = _variant(d)
            if d.record_id != rid or d.decision_class != "OPEN_VARIANT":
                raise AssertionError(f"R730 {rid}: {e['decision']} is not an open variant of this record")
            hits = [x for x in variants.get(rid, []) if {k: x.get(k) for k in v} == v]
            if len(hits) != 1:
                raise AssertionError(f"R730 {rid}: {e['decision']} is not open exactly once")
            for step, *row in e["rows"]:
                if (rid, step, *row) not in rows:
                    raise AssertionError(f"R730 {rid}: the step {step} row {row} is not in the change log")
            rec = corpus[rid]
            tw, trw = rec.get("transliteratedWords") or [], rec.get("translatedWords") or []
            if [t for t in tw if t not in (NL, DIVIDER)] != e["reading"]:
                raise AssertionError(f"R730 {rid}: the layer does not read {e['reading']}")
            if sig is None:
                sig = _r729().sigla_orders(decisions)
            text = "; ".join(t.strip("[]").replace("-[?]", "") for t in e["reading"])
            if text != sig[rid]["sigla_order"].replace(*e["joined"]):
                raise AssertionError(f"R730 {rid}: {text!r} is not SigLA's own order")
            if sig[rid]["r635_order"] != d.alternative:
                raise AssertionError(f"R730 {rid}: R635's order is not R654's alternative")
            pos = [i for i, t in enumerate(tw) if t not in (NL, DIVIDER)]
            if len(trw) != len(tw) or [trw[i] for i in pos] != e["glosses"]:
                raise AssertionError(f"R730 {rid}: translatedWords is not in step with the listed glosses")
            hit = hits[0]
            variants[rid].remove(hit)
            if not variants[rid]:
                del variants[rid]
            resolved.setdefault(rid, []).append({**hit, "resolution": {
                "round": "R730", "decision": e["decision"], "step": ", ".join(r[0] for r in e["rows"]),
                "reading": " ".join(e["reading"]), "reads": e["reads"], "ref": e["ref"],
                "translatedWords": "in step since R730's step G2: " + "; ".join(
                    f"'{g}' for {t}" for g, t in zip(e["glosses"], e["reading"]))}})
    return variants, resolved


# ---------------------------------------------------------------------------- censuses

def read_build(path: Path) -> dict:
    """The PR build's inscriptions map, parsed with the repository's reader (tools/lineara_js_to_json.py)."""
    spec = importlib.util.spec_from_file_location("lineara_js_to_json_r730", ROOT / "tools" / "lineara_js_to_json.py")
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


def _explained(rid: str, layer: dict, notes: dict) -> list:
    why = [k for k, n in notes.items() if rid in n["records"]]
    if any(v.get("source", "").startswith(("R728:", "R729:", "R730:"))
           for v in (layer[rid].get("r710") or {}).get("open_variants", [])):
        why.append("open_variant")
    return why


def build_check(layer: dict, build: dict, undo: dict, notes: dict) -> dict:
    """Step G2's records in the regenerated layer against the PR build (transliteratedWords without step H's marks), and
    the other fields in which the build differs from the layer."""
    text = {}
    for rid in sorted(TEXT):
        rec = without_h(rid, layer[rid], undo)
        diff = [f for f in TEXT_FIELDS if rec[f] != build[rid].get(f)]
        text[rid] = {"equal": not diff, "fields_differ": diff, "explained_by": _explained(rid, layer, notes) if diff else []}
    other = {}
    for rid in sorted(TEXT):
        mine = {k: v for k, v in layer[rid].items() if k != "r710"}
        diff = {k: [mine.get(k), build[rid].get(k)] for k in sorted(set(mine) | set(build[rid]))
                if k not in TEXT_FIELDS and mine.get(k) != build[rid].get(k)}
        if diff:
            other[rid] = diff
    return {"text": text, "other_fields_moved_by_the_build": other, "other_fields_as_recorded": other == OUTSIDE,
            "unexplained": [rid for rid, t in text.items() if not t["equal"] and not t["explained_by"]]}


def census(base: dict, build: dict, layer: dict, undo: dict, notes: dict) -> dict:
    """Every record whose text differs from the PR build (step H's marks set aside): whether the build changes it against
    the baseline, the layer's correction classes, and what explains the difference. A record that differs must be listed
    in R729's or R730's NOTES or carry an R728, R729 or R730 open variant."""
    out = {"differs": {}, "by_class": {}, "build_changes_baseline": [], "unexplained": [], "equal_to_build": 0}
    for rid in sorted(base):
        rec = without_h(rid, layer[rid], undo)
        diff = [f for f in TEXT_FIELDS if rec[f] != build.get(rid, {}).get(f)]
        if not diff:
            out["equal_to_build"] += 1
            continue
        classes = [c for c in (layer[rid].get("r710") or {}).get("corrections", []) if c not in ("H", "M")]
        why = _explained(rid, layer, notes)
        out["differs"][rid] = {"fields": diff, "classes": classes, "explained_by": why}
        out["by_class"].setdefault("+".join(classes) or "none", []).append(rid)
        if any(base[rid].get(f) != build.get(rid, {}).get(f) for f in TEXT_FIELDS):
            out["build_changes_baseline"].append(rid)
        if not why:
            out["unexplained"].append(rid)
    return out


SIGN_RE = re.compile(r"[A-Z]+[AEIOU][₂₃]?|[AEIOU][₂₃]?|\*\d+[A-Z]?")      # R687, R692, R698 and R705's sign test


def word_tests(tok: str, glyph: str) -> dict:
    """Whether a token is a multi-sign syllabic word for the standard damage filter (R687/R692/R698: a hyphen, every
    part a sign, no lacuna in the glyph, none of '[', ']', '?', '+' in the token) and for R705's lexicon (a hyphen,
    every part a sign)."""
    syl = "-" in tok and all(p and SIGN_RE.fullmatch(p) for p in tok.split("-"))
    return {"standard": syl and LACUNA not in glyph and not any(c in tok for c in "[]?+"), "r705": syl}


def complex_sign_census(pre: dict, layer: dict, rows: list) -> dict:
    """The printed census's GORILA V attestations (on the layer before R730) mapped onto the new layer: through step G2's
    provenance for its records, one to one elsewhere. For each class, the attestations whose tokens are still multi-sign
    syllabic words for the standard filter or R705's lexicon; only GORILA's sign groups may remain."""
    by_class = collections.Counter()
    words_before = collections.defaultdict(list)
    words_after = collections.defaultdict(list)
    missing = 0
    for r in rows:
        by_class[r["class"]] += 1
        if not r["token_index"]:
            missing += 1
            continue
        rid = r["record"]
        olds = [int(x) for x in r["token_index"].split(";")]
        if rid in TEXT:
            prov = provenance(rid, len(pre[rid]["transliteratedWords"]))
            news = sorted({n for n, p in enumerate(prov) for o in olds if o in p})
        else:
            news = olds
        for name, rec, idx in (("before", pre[rid], olds), ("after", layer[rid], news)):
            for i in idx:
                t = word_tests(rec["transliteratedWords"][i], rec["words"][i])
                if t["standard"] or t["r705"]:
                    entry = f"{rid} {rec['transliteratedWords'][i]} (A {r['A']})"
                    (words_before if name == "before" else words_after)[r["class"]].append(entry)
    remaining = sorted({e for v in words_after.values() for e in v})
    allowed = [e for e in remaining if e.split()[0] in SIGN_GROUPS]
    return {"attestations": sum(by_class.values()), "by_class": dict(sorted(by_class.items())), "missing": missing,
            "words_before": {k: sorted(set(v)) for k, v in sorted(words_before.items())},
            "words_after": {k: sorted(set(v)) for k, v in sorted(words_after.items())},
            "remaining_are_sign_groups": remaining == allowed, "sign_groups": SIGN_GROUPS}


def translated_words_residue(base: dict, layer: dict, undo: dict) -> dict:
    """Records an earlier step corrected (F, G and G2 aside, which set translatedWords themselves): those whose
    translatedWords has a different length from words, and those in step that keep, at a token a step corrected, the
    gloss of the baseline reading. For G2's records: those whose lists differ in length, or whose dividers and line
    breaks are not at the same indices in all three lists (none is expected), and those whose relabels keep the site's
    gloss by design."""
    out_of_step, stale = {}, {}
    for rid, rec in layer.items():
        classes = [c for c in (rec.get("r710") or {}).get("corrections", []) if c not in ("H", "M")]
        if not classes or {"F", "G", "G2"} & set(classes):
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
        if [i for i in range(len(tw)) if tw[i] != btw[i] and trw[i] == btr[i]]:
            stale.setdefault(key, []).append(rid)
    g2_tl_only = sorted(rid for rid, spec in TEXT.items() if any(
        f == TL and len(b) == len(a) for _, f, _, b, a in spec["edits"]))

    def misaligned(rec: dict) -> bool:
        lists = [rec.get(f) or [] for f in LISTS]
        return len({len(x) for x in lists}) > 1 or any(
            len({x[i] == mark for x in lists}) > 1 for mark in (DIVIDER, NL) for i in range(len(lists[0])))
    return {"out_of_step": {k: sorted(v) for k, v in sorted(out_of_step.items())},
            "stale_in_place": {k: sorted(v) for k, v in sorted(stale.items())},
            "n_out_of_step": sum(len(v) for v in out_of_step.values()),
            "n_stale_in_place": sum(len(v) for v in stale.values()),
            "g2_records_with_relabels_keeping_the_site_gloss": g2_tl_only,
            "g2_records_out_of_step": sorted(rid for rid in TEXT if len(layer[rid].get("translatedWords") or []) !=
                                             len(layer[rid].get("words") or [])),
            "g2_records_with_dividers_or_line_breaks_misaligned": sorted(rid for rid in TEXT if misaligned(layer[rid]))}


# single logogram tokens whose labels pass R710's sign test; NI is the fig logogram (FIC) at 75 of its 76 standalone
# occurrences in the baseline (the site's gloss 'figs')
LOGOGRAM_LABELS = ("GRA", "OLE", "NI", "*118", "*131C", "*21F", "*21M", "*22F", "*556", "*557", "*559", "*801")


def step_h_census(log_rows: list) -> dict:
    """Step H's rows on single logogram tokens (LOGOGRAM_LABELS) and its rows with a [?] inside a word."""
    logo = collections.Counter()
    inner = []
    for rid, step, _, locus, before, after, _ in log_rows:
        if step != "H":
            continue
        if before in LOGOGRAM_LABELS:
            logo[before] += 1
        if "-[?]-" in after:
            inner.append(f"{rid} {locus}: {after}")
    return {"logogram_rows": dict(sorted(logo.items())), "n_logogram_rows": sum(logo.values()),
            "inner_lost_sign_rows": inner, "n_inner_lost_sign_rows": len(inner)}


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
    w("R730 -- GORILA COMPLEX SIGNS AND R729'S LEADS, AS DATA (post hoc)")
    w("=" * 78)
    w()
    bad = guards(base)
    anchored = [rid for rid in sorted(TEXT) if not TEXT[rid]["after_steps"]]
    w(f"GUARDS   {len(anchored)} baseline-anchored records: {'all hold' if not bad else 'FAIL: ' + '; '.join(bad)}; the "
      f"{len(TEXT) - len(anchored)} others are guarded inside R710's build, where step G2 runs")
    if bad:
        raise SystemExit("the baseline differs from the tokens R730 was written against")
    r710 = _load("r710_for_r730", "analysis/r710_current_corpus.py")
    _, layer, log, *_ = r710.build()
    pre, pre_log = r710.build(with_r730=False)[1:3]
    undo = h_undo(log.rows)
    rows_g2 = [r for r in log.rows if r[1] == "G2"]
    w()
    w(f"CORRECTIONS ({len(TEXT)} records, {len(rows_g2)} rows; adopted into the current corpus as R710's step G2):")
    for rid in sorted(TEXT):
        for _, _, kind, locus, before, after, _ in [r for r in rows_g2 if r[0] == rid]:
            w(f"  {rid:<11} {kind:<35} {locus:<36} '{before}' -> '{after}'".replace("\n", "/").replace(LACUNA, "[?]"))
        w(f"              {', '.join(TEXT[rid]['changes'])}; tokens {len(pre[rid]['words'])} -> "
          f"{len(layer[rid]['words'])}")
    w()
    n_ov = sum(len(v) for v in OPEN_VARIANTS.values())
    w(f"OPEN VARIANTS (R730: {n_ov} in {len(OPEN_VARIANTS)} records; not applied):")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            lay = f"; layer, step {v['layer']['step']}: {' '.join(v['layer']['reading'])}" if "layer" in v else ""
            w(f"  {rid:<9} {v['locus']}: {v['baseline']} (kept) / {v['alternative']} ({v['status']}{lay})")
    w(f"NOTES ON OPEN VARIANTS (superseding R729's 'layer' entries): " + "; ".join(
        f"{rid} ({d['decision']}: layer, step {d['layer']['step']})" for rid, d in sorted(VARIANT_NOTES.items())))
    w(f"R729'S OPEN VARIANTS whose locus G2 rewrote ('layer' added): " + "; ".join(
        f"{rid} {e['locus']} (step {e['layer']['step']}: {' '.join(e['layer']['reading'])})"
        for rid, es in sorted(R729_VARIANT_LAYERS.items()) for e in es))
    w(f"RESOLVED (moved to resolved_variants): " + "; ".join(
        f"{rid} {e['decision']} by steps {', '.join(r[0] for r in e['rows'])} ({e['reads']})"
        for rid, es in sorted(RESOLVED_VARIANTS.items()) for e in es))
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
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    w()
    if CENSUS_TSV.exists():
        with CENSUS_TSV.open(encoding="utf-8", newline="") as fh:
            crow = list(csv.DictReader(fh, delimiter="\t"))
        cs = complex_sign_census(pre, layer, crow)
        cs["input_sha256"] = text_sha(CENSUS_TSV)
        if not cs["remaining_are_sign_groups"]:
            raise SystemExit("a GORILA complex sign is still a multi-sign syllabic word")
    else:
        cs = prev.get("complex_sign_census")
        w(f"PRINTED CENSUS not present ({CENSUS_TSV.name}); the recorded census stands")
    if cs:
        w(f"COMPLEX SIGNS (GORILA V's index, {cs['attestations']} attestations; {cs['missing']} not in the layer): classes "
          "as the census classed them on the layer before R730: " + ", ".join(f"{k} {v}" for k, v in cs["by_class"].items()))
        before = sorted({e for v in cs["words_before"].values() for e in v})
        after = sorted({e for v in cs["words_after"].values() for e in v})
        w(f"         multi-sign syllabic words (standard filter or R705) before R730: {len(before)}: {', '.join(before)}")
        w(f"         after R730: {len(after)}: {', '.join(after) or 'none'} (GORILA sign groups only: "
          f"{cs['remaining_are_sign_groups']})")
    res = translated_words_residue(base, layer, undo)
    w()
    w(f"TRANSLATEDWORDS on the layer (F, G and G2 records aside): {res['n_out_of_step']} records out of step "
      f"({', '.join(f'{k} {len(v)}' for k, v in res['out_of_step'].items())}); {res['n_stale_in_place']} more keep a "
      f"stale gloss in place ({', '.join(f'{k} {len(v)}' for k, v in res['stale_in_place'].items())}); G2 records out "
      f"of step: {res['g2_records_out_of_step'] or 'none'}; with dividers or line breaks misaligned: "
      f"{res['g2_records_with_dividers_or_line_breaks_misaligned'] or 'none'}; G2 records whose relabels keep the "
      f"site's gloss: {len(res['g2_records_with_relabels_keeping_the_site_gloss'])}")
    if res["g2_records_out_of_step"] or res["g2_records_with_dividers_or_line_breaks_misaligned"]:
        raise SystemExit("a G2 record's token lists are not in step")
    hc, hc_pre = step_h_census(log.rows), step_h_census(pre_log.rows)
    w(f"STEP H   rows on single logogram tokens: {hc_pre['n_logogram_rows']} -> {hc['n_logogram_rows']} ("
      + ", ".join(f"{k} {v}" for k, v in hc["logogram_rows"].items()) + f"); rows with a [?] inside a word: "
      f"{hc_pre['n_inner_lost_sign_rows']} -> {hc['n_inner_lost_sign_rows']}")
    w()
    notes = {**{f"R729 {k}": v for k, v in r710.r729.NOTES.items()}, **NOTES}
    check = cen = None
    if BUILD.exists():
        digest = hashlib.sha256(BUILD.read_bytes()).hexdigest()
        if digest != BUILD_SHA256:
            raise SystemExit(f"{BUILD}: sha256 {digest} differs from the recorded build")
        build = read_build(BUILD)
        check = build_check(layer, build, undo, notes)
        cen = census(base, build, layer, undo, notes)
        if check["unexplained"] or not check["other_fields_as_recorded"] or cen["unexplained"]:
            raise SystemExit("the layer differs from the PR build where nothing explains it")
    else:
        w(f"PR BUILD not present ({BUILD.name}); the recorded check stands")
        check, cen = prev.get("build_check"), prev.get("census")
    if check:
        eq = [rid for rid, t in check["text"].items() if t["equal"]]
        w(f"PR BUILD sha256 {BUILD_SHA256[:16]}...: step G2's records equal to the build: {', '.join(eq) or 'none'}; "
          f"the other {len(check['text']) - len(eq)} differ, each explained; other fields the build moves are the "
          f"recorded ones: {check['other_fields_as_recorded']}")
    if cen:
        w()
        w(f"CENSUS   the layer's text differs from the build in {len(cen['differs'])} records (step H's marks set aside); "
          f"{len(cen['build_changes_baseline'])} of them are records the build changes; equal: {cen['equal_to_build']}")
        for k, v in sorted(cen["by_class"].items()):
            w(f"  classes {k}: {len(v)}")
        by = collections.Counter(" + ".join(d["explained_by"]) for d in cen["differs"].values())
        for k, v in sorted(by.items()):
            w(f"  explained by {k}: {v}")
        w(f"  unexplained: {', '.join(cen['unexplained']) or 'none'}")
    w()
    for k, note in NOTES.items():
        w(f"NOTE {k}: {note['note']}")
    result = {"round": "r730", "post_hoc": True, "pr": "mwenge/lineara.xyz#14", "build_sha256": BUILD_SHA256,
              "text": TEXT, "open_variants": OPEN_VARIANTS, "variant_notes": VARIANT_NOTES,
              "r729_variant_layers": R729_VARIANT_LAYERS,
              "resolved_variants": RESOLVED_VARIANTS, "notes": NOTES, "gorila_numbers": GORILA_NUMBERS,
              "outside": OUTSIDE, "sign_groups": SIGN_GROUPS,
              "g2_rows": [list(r) for r in rows_g2],
              "g2_records": {rid: {f: layer[rid].get(f) for f in TEXT_FIELDS} for rid in sorted(TEXT)},
              "complex_sign_census": cs, "translated_words": res, "step_h": {"before": hc_pre, "after": hc},
              "build_check": check, "census": cen,
              "layer": {"sha256": layer_sha, "committed": committed},
              "input_hashes": {"baseline": text_sha(BASELINE)}}
    result = json.loads(json.dumps(result, ensure_ascii=False))           # tuples as lists, as the report stores them
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
