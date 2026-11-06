"""
R735 -- PR #14'S FINAL BUILD AND THE CURRENT CORPUS: STEP G6, AS DATA (post hoc)
================================================================================

Why. R728 adopted PR #14's first eight commits (the 8-commit build, 7bd94cc), and R729-R734 checked each of their layers
against that build. The pull request has since grown to 23 commits (head a527928: commits 9-23 add reading fixes, the
lost-sign notation of the follow-up and its optional commits). R735's census compared R734's layer with the final build
record by record: once step H's marks are set aside, 155 records differ, in 612 differences, each with one class (ADOPT
50, QUESTION 3, OPEN_VARIANT 1, LINA_AHEAD 8, SAME_IN_NOTATION 231, LINA_DELIBERATE 319). Three classifiers, two
sceptics (the printed sources, 22 items, and the layer, 38 items: 47 confirmed, 13 corrected, none refuted) and a final
synthesis made the plan, and the user answered its two questions on 2026-11-04: Q1 B (where Younger reads an unread sign
and GORILA writes the word into the break, a hyphen that GORILA V's index counts as a sign, the transliteration takes
the [?]: SY Za 1, ARKH 4a .4-5, IO Za 2 .2) and Q2 A (LinA keeps its decisions where commits 9-23 write a place
otherwise). This module records the outcome as data. R710's build applies it behind build(with_r735): it forks a
fourth time, after step G5 (a copy runs R734's tail exactly as before, which gives the inherited annotations), then runs
step G6, R732's step H unchanged and R735's annotation pass.

What is recorded.
  TEXT (step G6, after G5 and before H), 17 records in R732's and R734's format: each names the R735 change groups, the
    earlier steps that touched it and the tokens its edits expect; glyph strings change by named fragments that occur
    exactly once; every record ends with its three token lists in step.
    R735-01  token lines as the editions' tabular rows (entries) and the record's own glyph strings set them: HT 97a, MI
             2, PH 28b (R734-02's class; it settles R732-18's token_lines flags).
    R735-02  signs and sign groups both editions write apart and GORILA V indexes apart: MA 1a's check mark *903 and
             I-DU-WI, HT 96a's TE and NI (R730-03's and R732-05's class).
    R735-03  PYR Wc 4's side b logogram, the site's *829 (U+1076F), which the token lists omitted (decision Q3 a of
             2026-10-21; it settles R732-18's glyph_strings_only_sign flag).
    R735-04  ZA 6a .9-10 I-SE-[?]: the illegible sign GORILA III 157's normalised copy and Younger count (decision Q1
             A of 2026-10-21, in R734-07's form).
    R735-05  HT 72 .1: the lost sign hyphenated into the word both editions attach it to (SI-VIR+[?]-[?]).
    R735-06  lost or unread signs Younger prints in a word, in records Younger alone edits: GO 2r, IO Za 11, SY Za 12,
             SY Za 8 (decision Q3 a with Q1 A of 2026-10-21).
    R735-07  AP Za 2's parsedInscription drops the two divider glyphs the token lists no longer hold (decision Q2 A of
             2026-10-21).
    R735-08  MA 4b's erased number in the transcription: 137, as both editions read it.
    R735-13  the user's answer B to question Q1 (2026-11-04): SY Za 1 JA-[?], ARKH 4a .4-5 PI-TI-NE-A-[?], IO Za 2 .2
             I-[?]-[?] (transliteratedWords only; the glyph and the gloss stay, R734-07's form).
  Step H: R732's, unchanged (R731's rule with R732-04's edge marks). G6 removes the rows on IO Za 11, SY Za 12, SY Za 8,
    ZA 6a token 33, SY Za 1 and ARKH 4a (a final [?] takes no '['), GO 2r's ]SE[ becomes the edge mark [?]-SE[, and HT
    97a's ]A row moves from token 41 to 40: 607 rows, 11 edge marks (EDGE_ROWS_R735), 111 withheld marks; R732's
    INNER_LOSSES do not move. step_h_rows() keys the rows by token index (R734's keyed them by their text, which takes
    ZA 6a's second I-SE -> I-SE[ row for a move of the first).
  OPEN_VARIANTS (sources 'R735:'): R735-09, MI 2 .1, where GORILA prints the break alone and Younger reads an unread
    sign (question Q1's answer B adds none).
  RESOLVED_VARIANTS: none.
  LAYER_UPDATES (R735-10): notes on the inherited variants whose loci step G6 moves (MA 1a, MI 2, PH 28b, HT 96a, HT
    72), and IO Za 2's R731 variant, whose 'layer' entry (step A's I-[?]) gives way to R735-13's I-[?]-[?].
  FLAGS (R735-11): KN Ze 44's attribution_disputed, and resolution flags on MI 2, PH 28b and PYR Wc 4, whose R732 flags
    describe the layer before R735.
  NOTES (R735-12): the comparison with the final build, the differences carried from the 8-commit build, the deliberate
    differences, LinA's notation, leads for upstream, lost signs, records hygiene, step H and what R735 supersedes.
Census (main()): the baseline-anchored guards; the G6 rows; step H on R734's layer and on R735's; the lost-sign tokens
  and the uncounted gaps; the glyph-string census; the word census (the standard damage filter and R705's lexicon);
  translatedWords (R734's census against the baseline, and step G6's transliteration-only edits against R734's layer);
  the annotations; and every record whose text differs from PR #14's final build
  (LINA_PR14_FINAL_BUILD), each explained, on R735's layer and on R734's. main() reads build() and
  build(with_r735=False) (R734's layer) and the change logs of both. The report records this module's text sha256
  (input_hashes), so that its test fails when the report is older than the tables.

Claim ceiling. Errata of the digital transcription against its printed editions and its own fields, taken from or
checked against PR #14's final build under LinA's rules and the user's decisions, and bookkeeping of open variants and
flags. No reading, value, name or affiliation beyond the listed, individually sourced corrections. GORILA (© École
française d'Athènes) is cited by page; no image is committed. Post hoc: nothing here was pre-registered.
Usage: r735_pr14_final_errata.py (PR #14's final build is read from LINA_PR14_FINAL_BUILD, default
data/intake/local/lineara_pr14_final/LinearAInscriptions.js; it is used when it exists with the pinned sha256, and the
recorded values stand where it is absent; LINA_PR14_BUILD keeps the 8-commit build for R728-R734's checks and is not
read here). Standard library only; deterministic.
"""
from __future__ import annotations

import collections
import copy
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
OUT_DIR = ROOT / "reports" / "r735"
OUT_JSON = OUT_DIR / "pr14_final_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r735_pr14_final_errata_results.txt"
FINAL_BUILD = Path(os.environ.get("LINA_PR14_FINAL_BUILD", ROOT / "data" / "intake" / "local" / "lineara_pr14_final" /
                                  "LinearAInscriptions.js"))
FINAL_BUILD_SHA256 = "cf741f036a1108e306aff8ac10c4aded5acc50e89042c4057bc4364bc9a053de"   # PR #14's final build
FINAL_BUILD_BLOB = "cde281941293e4957fa4d32aa147f2af19f30d14"      # its git blob, commit 23's LinearAInscriptions.js
FINAL_BUILD_HEAD = "a527928"                                       # PR #14's head (23 commits)
LISTS = ("words", "transliteratedWords", "translatedWords")
WT = ("words", "transliteratedWords")
TL = ("transliteratedWords",)
TLTR = ("transliteratedWords", "translatedWords")
STRINGS = ("parsedInscription", "transcription")
TEXT_FIELDS = LISTS + STRINGS
NL = "\n"
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
LOST = "[?]"
# the user's answers of 2026-11-04 to R735's two questions, and R735-13's records under each answer to question Q1
ANSWERS = {"Q1": "B", "Q2": "A"}
R735_13 = {"A": [], "B": ["ARKH4a", "IOZa2", "SYZa1"], "C": ["ARKH4a", "IOZa2"]}
G6_CHANGES = ("R735-01", "R735-02", "R735-03", "R735-04", "R735-05", "R735-06", "R735-07", "R735-08", "R735-13")
EARLIER_STEPS = {"A", "B", "B2", "C", "E", "F", "G", "G2", "T", "G3", "G4", "G5"}


def show(tokens: list) -> str:
    return " ".join(tokens).replace(DIVIDER, "DIVIDER")


# ---------------------------------------------------------------------------- step G6: the text corrections
# R732's and R734's format: record -> changes: the R735 change ids; after_steps: the correction classes earlier steps
# logged for it (M aside), checked when G6 runs; edits: [(kind, fields, index, [before tuples], [after tuples])], one
# tuple entry per field (the fields named by R734's constants LISTS and TL), run in order, each index the one the lists
# have when the edit runs; strings: {field: [(old fragment, new fragment[, kind])]}; string_kind: the log kind of the
# string rows whose fragment names none (default 'glyph_string'); ref: the sources, short; evidence: what they show. The
# tables are the final plan's (step G6, R735-01..08, and R735-13 under the user's answer Q1 B), with the sceptics'
# corrections applied; PR #14's evidence files are cited by name. PYR Wc 4's insertion is written as a replacement of
# token 0 by token 0 and *829, since an edit must replace something.
# ---- the glyphs step G6 names (lineara.xyz's code points, as the layer stores them)
RULING = "—"     # EM DASH: the site's ruling token
CHECK = "\U00010102"  # AEGEAN CHECK MARK: the check mark X, labelled *903
N2 = "\U00010108"
N3 = "\U00010109"
N5 = "\U0001010B"
N6 = "\U0001010C"
N7 = "\U0001010D"
N20 = "\U00010111"
N30 = "\U00010112"
N100 = "\U00010119"
TE = "\U00010603"     # LINEAR A SIGN AB004
A = "\U00010607"      # LINEAR A SIGN AB008
QA = "\U0001060C"     # LINEAR A SIGN AB016
I = "\U0001061A"      # LINEAR A SIGN AB028  # noqa: E741
NI = "\U0001061D"     # LINEAR A SIGN AB030
TI = "\U00010620"     # LINEAR A SIGN AB037
WI = "\U00010623"     # LINEAR A SIGN AB040
SI = "\U00010624"     # LINEAR A SIGN AB041
DU = "\U0001062C"     # LINEAR A SIGN AB051
KA = "\U0001063E"     # LINEAR A SIGN AB077
VIR = "\U00010647"    # LINEAR A SIGN A100-102
X304 = "\U00010658"   # LINEAR A SIGN A304
X652 = "\U0001072A"   # LINEAR A SIGN A652: the site's *401+RA (401VAS+RA)
X829 = "\U0001076F"   # the site's *829: a code point Unicode's Linear A block leaves unassigned

TEXT = {
    "HT97a": {
        "changes": ["R735-01"], "after_steps": ["A", "G2"],
        "edits": [
            ("line_breaks_as_editions", LISTS, 38,
             [(NL, NL, NL), (NL, NL, NL), (N3 + LACUNA, "3", "3"), (LACUNA + A, "A", "A"), (N5, "5", "5")],
             [(N3 + LACUNA, "3", "3"), (NL, NL, NL), (LACUNA + A, "A", "A"), (N5, "5", "5"), (NL, NL, NL)]),
        ],
        "strings": {},
        "string_kind": "line_breaks_as_editions",
        "ref": "GORILA I 159 (tabular copy, seen on the PR's crop; normalised '.6 DE-[·]3[ ]A 5'); Younger HT 97 "
               "(local commentary page: 'a.6 DE-[•] 3[', 'a.6 ]A 5'); the record's parsedInscription; PR #14 commit "
               "18 (25af828); PR #14's lost-sign evidence, EVIDENCE.md 'HT 97a .6'",
        "evidence": "The token lists put two line breaks between DE-[?] and 3 and none after 3 or 5; GORILA I 159's "
                    "tabular rows ('.6 DE-[·] 3[', '.6 ]A 5'), Younger's rows ('a.6 DE-[•] 3[', 'a.6 ]A 5') and the "
                    "record's parsedInscription break after 3 and after 5. The two breaks move there (commit 18 moves "
                    "them the same way). Both .6 rows are tabular entries on one physical line (the record's "
                    "transcription and GORILA's normalised copy set DE-[·] 3[ ]A 5 on one line .6): the breaks are "
                    "the site's per-entry token lines, not line ends."},
    "MI2": {
        "changes": ["R735-01"], "after_steps": ["A", "G2", "G4"],
        "edits": [
            ("line_breaks_as_editions", LISTS, 7,
             [(NL, NL, NL), (NL, NL, NL), (NL, NL, NL), (X652 + LACUNA, "*401+RA", "*401+RO"), (RULING, RULING, RULING),
              (KA, "KA", "KA")],
             [(X652 + LACUNA, "*401+RA", "*401+RO"), (NL, NL, NL), (RULING, RULING, RULING), (NL, NL, NL),
              (KA, "KA", "KA"), (NL, NL, NL)]),
        ],
        "strings": {},
        "string_kind": "line_breaks_as_editions",
        "ref": "GORILA V 57 (both copies; seen on the PR's crop MI2_gorila_V57_both_copies.jpg and read on the page by "
               "R735's source sceptic); Younger MI 2 (local commentary page: '.3 ][••] *401VAS+RA {*652}[', ruling, "
               "'.4 ] • ['); R732 FLAGS['MI2'] (token_lines); the record's parsedInscription; PR #14 commit 11 "
               "(61c45d1); PR #14's evidence, EVIDENCE_new.md 'MI2, PH28b — line breaks of the word arrays'",
        "evidence": "The token lists hold three line breaks between line .3's lost signs and *401+RA and none before "
                    "the ruling and KA of .4 (R732's token_lines flag). GORILA V 57 (both copies: .1 PU[, ruling, .2 "
                    "]DU KA[, .3 ][· ·] *401VAS+RA[, ruling, .4 ]KA[), Younger's rows and the record's "
                    "parsedInscription set *401+RA on line .3, then the ruling, then .4 KA. The three breaks move "
                    "there (commit 11 moves them the same way)."},
    "PH28b": {
        "changes": ["R735-01"], "after_steps": ["G4"],
        "edits": [
            ("line_breaks_as_editions", LISTS, 1,
             [(NL, NL, NL), (NL, NL, NL), (NL, NL, NL), (NL, NL, NL), (NL, NL, NL), (N100 + N2 + LACUNA, "102", "102"),
              (LACUNA + N2, "2", "2"), (X304, "*304", "olive oil"), (N6, "6", "6"), (LACUNA + N6, "6", "6")],
             [(NL, NL, NL), (N100 + N2 + LACUNA, "102", "102"), (NL, NL, NL), (LACUNA + N2, "2", "2"), (NL, NL, NL),
              (X304, "*304", "olive oil"), (N6, "6", "6"), (NL, NL, NL), (LACUNA + N6, "6", "6")]),
        ],
        "strings": {},
        "string_kind": "line_breaks_as_editions",
        "ref": "GORILA I 315 (both copies; seen on the PR's crop PH28b_gorila_I315_both_copies.jpg and read on the "
               "page by R735's source sceptic); Younger PH 28 (local commentary page); R732 FLAGS['PH28b'] "
               "(token_lines); the record's parsedInscription; PR #14 commit 11 (61c45d1); PR #14's evidence, "
               "EVIDENCE_new.md 'MI2, PH28b — line breaks of the word arrays'",
        "evidence": "All five line breaks stand before the first numeral (R732's token_lines flag). GORILA I 315's "
                    "tabular rows (sup. mut.; ]! 102[; ]2; *304 6[; ]6; the graffito), Younger's rows (b.1 ]vest.[ "
                    "102[, b.2 ]2, b.2 *304 6, b.3 ]6, b.3 [[graffito]]) and the record's parsedInscription set a "
                    "break after the lacuna line for 'sup. mut.' (token 0), after 102, after 2 and after *304 6 "
                    "(GORILA's normalised line .2 holds both ]2 and *304 6). The breaks move there; the fifth, which "
                    "stood before the graffito R732 removed, goes with it (commit 11 keeps it with *811)."},
    "MA1a": {
        "changes": ["R735-02"], "after_steps": ["G3"],
        "edits": [
            ("sign_and_group_apart", LISTS, 0,
             [(CHECK + I + DU + WI, "*903-I-DU-WI", "*903-I-DU-WI")],
             [(CHECK, "*903", "*903"), (I + DU + WI, "I-DU-WI", "I-DU-WI")]),
        ],
        "strings": {},
        "string_kind": "sign_and_group_apart",
        "ref": "GORILA I 268-269 and V 206 (seen on the PR's crop MA1a_gorila_I268-269_V206.jpg); Younger MA 1 (local "
               "commentary page: 'a.1 X I-DU-WI • *47'); R731 TEXT['MA1a'] (quotes the same copies); PR #14 commit 13 "
               "(b91dffd); PR #14's evidence, EVIDENCE_new.md 'MA1a — X joined to I-DU-WI'",
        "evidence": "The record joins the opening X (*903) to I-DU-WI. GORILA I 269's normalised copy sets X off ('X  "
                    "I DU WI · *47 ·'), GORILA V 206 indexes the sign group 28-51-40 (I-DU-WI) at MA 1a without X, "
                    "and Younger writes 'a.1 X I-DU-WI •' ('side a begins with X'): both editions write X apart, "
                    "against the record. Commit 13 (its second, non-optional part) splits it."},
    "HT96a": {
        "changes": ["R735-02"], "after_steps": ["G4"],
        "edits": [
            ("signs_apart", LISTS, 31,
             [(TE + NI, "TE-NI", "TE-NI")],
             [(TE, "TE", "TE"), (NI, "NI", "figs")]),
        ],
        "strings": {},
        "string_kind": "signs_apart",
        "ref": "GORILA V pp. 138-139, 149, 194 (seen on the PR's crop HT96a_gorila_V_index_TE_NI_317_323_344.jpg); "
               "GORILA I 157 (tabular: '.5 ]KU MA RO' in the statement column, 'TE NI 20' in the logogram column, TE "
               "written apart from NI; normalised '.5 ]KU MA RO · TE NI'; read on the page by R735's source sceptic); "
               "Younger HT 96 (local commentary page: 'a.5 ]KU-MA-RO • • TE FIC 20'); R732 TEXT['HT96a']; PR #14 "
               "commit 11 (61c45d1); PR #14's evidence, EVIDENCE_new.md 'HT96a — logograms and TE joined into words'",
        "evidence": "TE-NI at a.5: GORILA V indexes TE alone as a transaction sign (A[3], p. 149, at HT 96a.5) and NI "
                    "alone as a logogram (A[4], p. 194, at HT 96a.5.6), and Younger writes '• TE FIC 20' (and 'a.6 "
                    "]FIC 2'): both editions write TE apart from the fig sign, against the record. R732-05 split the "
                    "same record's *323 | *317 and *323 | *344 and left TE-NI unexamined; commit 11 splits all three."},
    "PYRWc4": {
        "changes": ["R735-03"], "after_steps": ["A", "T"],
        "edits": [
            ("sign_the_token_lists_omit", LISTS, 0,
             [(TI + LACUNA + LACUNA + I + SI, "TI-[?]-I-SI", "TI-[?]-I-SI")],
             [(TI + LACUNA + LACUNA + I + SI, "TI-[?]-I-SI", "TI-[?]-I-SI"), (X829, "*829", "*829")]),
        ],
        "strings": {},
        "string_kind": "sign_the_token_lists_omit",
        "ref": "Younger PYR Wc 4 (local commentary page); R732 FLAGS['PYRWc4']; the record's parsedInscription and "
               "transcription; not in GORILA; Rehak and Younger 1995 and Hallager 1996 not held; PR #14 commit 11 "
               "(61c45d1); PR #14's evidence, EVIDENCE_new.md 'PYRWc4 — side b's sign missing from the word arrays'",
        "evidence": "Side b's logogram, the site's *829 (U+1076F), ends both glyph strings and Younger records it "
                    "unidentified ('b: logogram unknown', 'looks like a double Linear B *141/AURUM'), but the token "
                    "lists omit it (R732's flag glyph_strings_only_sign, filed without a user question). The record "
                    "misrenders Younger's text, its only edition held: Q3 a admits the token; commit 11 adds it on "
                    "the same line, as parsedInscription has it. The layer already stores one site-private code point "
                    "in a token (GO Wc 3's U+1076C *809). The label *829 (U+1076F) is the site's code for the glyph, "
                    "not Younger's."},
    "ZA6a": {
        "changes": ["R735-04"], "after_steps": ["F"],
        "edits": [
            ("illegible_sign_as_editions", TL, 33,
             [("I-SE",)],
             [("I-SE-[?]",)]),
        ],
        "strings": {},
        "ref": "GORILA III 157 (normalised copy '.9 ]= I SE' and '.10 [·][': one illegible sign, then a break; read "
               "on the page by K_B, image read 1; tabular copy '.9-10 I SE-[', a hyphen and a break, no dot); GORILA "
               "V 188 ('28-09-[' at ZA 6a.9-10, no dot, unstarred); GORILA V 79 (no ZA 6a row); Younger ZA 6 ('a.9-10 "
               "I-SE-[•'); R728 TEXT['ZA6a'] ('GORILA reads .9-10 I-SE-[ with a trace on .10'); PR #14 commit 17 "
               "(f4a25da)",
        "evidence": "GORILA's normalised copy (a bracketed dot) and Younger count one lost sign after SE; V 188's "
                    "index entry '28-09-[' counts the hyphen into the break as a sign by the index's own convention "
                    "(GORILA V 137, item 2), and the tabular copy prints that hyphen without a dot, which does not "
                    "contradict the count. The token takes the [?] in its transliteration only, as R734 wrote HT 9b's "
                    "WA-JA-PI-[?]: the glyph keeps the site's mark and the gloss stays. GORILA's break after the [·] "
                    "cannot be shown after a final [?] (R732 NOTES['lost signs (R732)']). Here GORILA's explicit "
                    "count is the normalised copy's dot alone (at HT 122a V 146's index and I 207's tabular copy "
                    "printed the dots; at HT 9b V 71 and V 222 printed '[·]')."},
    "HT72": {
        "changes": ["R735-05"], "after_steps": ["A", "T"],
        "edits": [
            ("lost_sign_attached", LISTS, 0,
             [(SI + VIR + LACUNA, "SI-VIR+[?]", "SI-VIR+[?]"), (LACUNA, "[?]", "[?]")],
             [(SI + VIR + LACUNA + LACUNA, "SI-VIR+[?]-[?]", "SI-VIR+[?]")]),
        ],
        "strings": {},
        "ref": "GORILA I 125 (both copies '.1 SI VIR-[·][', the dot in closed brackets after a hyphen); GORILA I 124 "
               "(the drawing: a looped trace at the broken right edge); GORILA V 73 (row HT 72.1: 'SI VIR-[', no dot) "
               "and V 208 ('41-100/102-[', unstarred) withdraw the dot (R734's open variant, kept); Younger HT 72 "
               "('.1 SI-VIR-[•]['); PR #14 commits 18 (25af828: the divider goes) and 20 (5f353a0, optional: the join)",
        "evidence": "Step A wrote the site's divider as a [?] token of its own (mode 'divider->[?]'); R732 kept HT "
                    "72's token 2 as the break and said nothing of token 1's attachment. Both editions that print the "
                    "lost sign hyphenate it to the group (GORILA I 125 'VIR-[·]', Younger 'VIR-[•]'), so by R732's "
                    "rule it is hyphenated into the word. Only the attachment is taken from PR #14: its other change "
                    "at this place, writing the break with the lost sign's one mark, is not (BREAK_TOKEN_KEPT). Step "
                    "H marks no token with a logogram part (R731's wide line), so no H row moves. PR #14 files the "
                    "join under 'editions differ' because GORILA V withdraws the sign; the layer already reads the "
                    "sign (GORILA I and Younger) and keeps V as its open variant, so the join changes no reading."},
    "GO2r": {
        "changes": ["R735-06"], "after_steps": [],
        "edits": [
            ("unread_sign_written_younger", TL, 15,
             [("SE",)],
             [("[?]-SE",)]),
        ],
        "strings": {},
        "ref": "Younger GO 2 ('r04. •-SE[', the statement column; Watrous et al. 2015, 443-446, not held), the only "
               "edition held; not in GORILA (V 128: Gournia has one Wc only); the user's decision of 2026-10-21 (Q3 "
               "a); PR #14 commit 21 (b9af0d5)",
        "evidence": "Younger joins an unread sign to SE with a hyphen (r04 '•-SE['); the record writes it as the "
                    "glyph field's leading lacuna and drops it from the transliteration (step H writes ]SE[). The "
                    "token takes [?]-SE: an unread sign Younger prints in a group is written as [?] (NOTES['lost "
                    "signs (R732)']), on Younger alone for a post-GORILA record (decision Q3 a). The glyph keeps the "
                    "site's LACUNA SE LACUNA (P7), translatedWords keeps 'SE' (a word keeps its gloss beside a lost "
                    "sign) and the glyph strings keep the site's text. Step H's row on token 15 becomes R732's edge "
                    "mark, [?]-SE[ (the glyph's closing lacuna). The site's facsimile has a curved stroke before SE "
                    "and no dot (read in R735 and in PR #14's S8 P077). R654's GO 2 variant (SigLA's KU-SE among its "
                    "words) keeps R729's note: a 'layer' entry on it would need a new LAYER_UPDATES form, and no "
                    "reader reads the variant"},
    "IOZa11": {
        "changes": ["R735-06"], "after_steps": ["A", "T", "G3", "G4"],
        "edits": [
            ("unread_sign_written_younger", TL, 4,
             [("I-NA-I-DA",)],
             [("I-NA-I-DA-[?]",)]),
        ],
        "strings": {},
        "ref": "Younger IO Za 11 ('.b (lower line, retrograde): ]U-TI-NU • I-NA-I-DA-•['; Davis 2011, 449 via "
               "Younger: lower line, sign 8 could be MI), the only edition held (not in GORILA: V 104's concordance; "
               "Karetsou, Godart and Olivier 1985 not held); the user's decision of 2026-10-21 (Q3 a and Q1 A); PR "
               "#14 commit 21 (b9af0d5)",
        "evidence": "Younger hyphenates an unread sign to I-NA-I-DA; the record writes it as the glyph's closing "
                    "lacuna (step H's I-NA-I-DA[). The token takes I-NA-I-DA-[?] (decision Q3 a, Younger alone, as "
                    "R732 took line .a's count); the glyph keeps the site's I NA I DA LACUNA (P7), translatedWords "
                    "keeps 'I-NA-I-DA'. Step H's row on token 4 goes: the notation writes no '[' after a final [?]. "
                    "R731 NOTES['divider census'] already cited this bullet as an unread sign"},
    "SYZa12": {
        "changes": ["R735-06"], "after_steps": [],
        "edits": [
            ("unread_sign_written_younger", TL, 1,
             [("A",)],
             [("A-[?]",)]),
        ],
        "strings": {},
        "ref": "Younger SY Za 12 ('] • A-•[', the first bullet and A underlined; ArchEph 2008, 199, 215-16, not "
               "held), the only edition held; not in GORILA (V 129: three Syme Za documents, SY Za 1-3); the user's "
               "decision of 2026-10-21 (Q3 a); PR #14 commit 21 (b9af0d5)",
        "evidence": "Younger hyphenates an unread sign to A; the record writes it as the glyph's closing lacuna (step "
                    "H's A[). The token takes A-[?] (decision Q3 a); the glyph keeps A LACUNA (P7) and "
                    "translatedWords keeps 'A'. Step H's row on token 1 goes. Token 0's divider, for Younger's "
                    "underlined spaced bullet, stays (not a difference; the site's drawing has a slanted stroke "
                    "there). The site's inset drawing has a short stroke after A at the break"},
    "SYZa8": {
        "changes": ["R735-06"], "after_steps": [],
        "edits": [
            ("lost_and_unread_signs_written_younger", TL, 2,
             [("JA-JA",)],
             [("JA-JA-[?]-[?]-[?]",)]),
        ],
        "strings": {},
        "ref": "Younger SY Za 8 ('A-TA-]I-*301-WA-JA • JA-JA[-•-]•-•['; ArchEph 2008, 198-9, 211-12, not held), the "
               "only edition held; not in GORILA (V 129); the user's decision of 2026-10-21 (Q3 a and Q1 A); PR #14 "
               "commit 21 (b9af0d5)",
        "evidence": "Younger prints three sign positions after JA-JA inside the word: one counted in a gap ('[-•-]') "
                    "and two unread signs ('•-•'), then a break; the record writes one closing lacuna (step H's "
                    "JA-JA[). The token takes JA-JA-[?]-[?]-[?] (decisions Q3 a and Q1 A: Younger's count, as at IO "
                    "Za 11 and IO Za 12); the glyph keeps JA JA LACUNA (P7), translatedWords keeps 'JA-JA', and the "
                    "glyph strings keep the site's text. Step H's row on token 2 goes. The site's drawing has a "
                    "stretch about one sign wide and two traces after JA-JA"},
    "APZa2": {
        "changes": ["R735-07"], "after_steps": ["A", "G2"],
        "edits": [],
        "strings": {
            "parsedInscription": [
                (LACUNA + DIVIDER + LACUNA + I, LACUNA + LACUNA + I),
                (LACUNA + DIVIDER + LACUNA + QA, LACUNA + LACUNA + QA),
            ],
        },
        "string_kind": "divider_the_lists_no_longer_hold",
        "ref": "GORILA IV 5 (both copies: '.1 ]NA SI · I PI NA MA[ ]-KU PA3 NA TU NA TE[', '.2 ]PI MI NA TE · I NA JA "
               "RE TA[ ]QA ·': nothing between the brackets of either gap); GORILA IV 4 (caption 'HM 2479[+]2480'); "
               "GORILA V 151 and 230 (no count for either gap); Younger AP Za 2 ('.1 ... I-PI-NA-MA [ • • • • • • ] "
               "I-KU-PA3-NA-TU-NA-TE [', '.2 ... I-NA-JA-RE-TA [ • • • ]-QA •': no divider in either gap); R730's G2 "
               "rows 'open_gap_between_fragments' (tokens 2 and 7); PR #14 commit 16 (d17fda7)",
        "evidence": "R730's G2 wrote the fragments apart and took the two divider tokens out of the token lists; the "
                    "glyph strings kept LACUNA DIVIDER LACUNA at both gaps (R730 NOTES['R709 part A']). No edition "
                    "prints a divider there, and the layer reads no lost sign there (G2 undid step A's [?]). By "
                    "decision Q2 A parsedInscription drops the divider glyph the token lists no longer hold, as R732 "
                    "did at PH(?)31a; the transcription keeps it (Q2 A; PH(?)31a's sceptic correction). The two "
                    "fragments occur once each in the layer's parsedInscription (checked)."},
    "MA4b": {
        "changes": ["R735-08"], "after_steps": ["E", "T", "G4"],
        "edits": [],
        "strings": {
            "transcription": [
                (N100 + N20 + N3, N100 + N30 + N7),
            ],
        },
        "string_kind": "numeral_as_editions",
        "ref": "GORILA I 273 (both copies: the whole face in erasure brackets, '⟦A-[· · ·]-JA *180 137⟧' over "
               "'⟦160⟧', the normalised copy with a dot between JA and *180; read on the page by R735's source "
               "sceptic); GORILA I 272 (the drawing: three tens dots, at least five unit strokes); Younger MA 4 ('b.1 "
               "[[A-[...]-JA *180 137]]', the 7 underlined; 'b.1 [[160]]'); R729 NOTES['erasures']; against the "
               "record's 123 (the transcription's ONE_HUNDRED TWENTY THREE); PR #14 commit 1 (af6cfd3; in the "
               "8-commit build, which R728 did not take here)",
        "evidence": "Both editions read the erased number as 137 against the record's 123. The layer removed the face "
                    "from the token lists and parsedInscription; its transcription keeps the erased text by decision "
                    "Q2 A, and with it the site's misread number. 'Physical text' in Q2 A and R732 NOTES['glyph "
                    "strings (R732)'] is lineation, order and erasures, and R732-10 and R732-01 corrected readings in "
                    "transcriptions; so the number takes both editions' reading in the transcription only. The "
                    "fragment occurs once (checked). The transcription's two lacunae in A-JA stay (P7), so PR #14's "
                    "third mark is not taken."},
    "SYZa1": {
        "changes": ["R735-13"], "after_steps": [],
        "edits": [
            ("unread_sign_where_gorila_hyphenates", TL, 4,
             [("JA",)],
             [("JA-[?]",)]),
        ],
        "strings": {},
        "ref": "GORILA V 63 (both copies '... I DA MI · JA-[': a hyphen and a break, no bracketed dot; a small dot "
               "below the bracket's foot in the upper copy only); V 62 (the drawing: JA at the broken edge, only "
               "stipple after it); V 228 (class D, sign groups: 'JA-[  57 -[' at SY Za 1, the hyphen into the break "
               "counted as a sign by the index's convention, V 137 item 2); Younger SY Za 1 ('... JA • I-DA-MI • "
               "JA-•-[', headed 'GORILA V: 62-63; ArchEph 2008, 197-8, 201-3'; ArchEph 2008 not held); GORILA V 137 "
               "(the sign index's conventions, item 2: 'le tiret précédé ou suivi d'un crochet droit (]- ou -[) doit "
               "être compté comme un signe'; read on the page in R735); the user's answer B to question Q1 "
               "(2026-11-04); PR #14 commit 20 (5f353a0, optional)",
        "evidence": "Both editions place a sign position after JA: GORILA writes the word into the break ('JA-['), "
                    "which its index counts as a sign (V 228 '57 -[' in class D; V 137 item 2), and Younger reads an "
                    "unread sign there ('JA-•-['). By the user's answer B to question Q1 (2026-11-04) the "
                    "transliteration takes the [?] (R734-07's form: glyph and gloss kept); step H's JA[ row goes (a "
                    "final [?] takes no '['). Younger's further hyphen into the break cannot be shown after a final "
                    "[?] (R732 NOTES['lost signs (R732)'])."},
    "ARKH4a": {
        "changes": ["R735-13"], "after_steps": ["A", "T", "G4"],
        "edits": [
            ("unread_sign_where_gorila_hyphenates", TL, 15,
             [("PI-TI-NE-A",)],
             [("PI-TI-NE-A-[?]",)]),
        ],
        "strings": {},
        "ref": "GORILA III 13 (normalised '.5 A-[', tabular '.4-5 PI TI NE A-[': a hyphen and a break, no bracketed "
               "dot); III 12 (the drawing: a short wavy stroke after A on the broken edge, not identifiable as a "
               "sign); V 204 and V 180 ('39-37-24-08-[' at ARKH 4a.4-5, unstarred: five sign positions by V 137 item "
               "2); Younger ARKH 4 ('a.4-5 PI-TI-NE-A-•[': five sign positions); GORILA V 137 (the sign index's "
               "conventions, item 2: 'le tiret précédé ou suivi d'un crochet droit (]- ou -[) doit être compté comme "
               "un signe'; read on the page in R735); the user's answer B to question Q1 (2026-11-04); PR #14 commit "
               "20 (5f353a0, optional)",
        "evidence": "GORILA V's index and Younger agree on five sign positions (V 204 '39-37-24-08-[', the hyphen "
                    "into the break counted as a sign by V 137 item 2; Younger 'PI-TI-NE-A-•['), and GORILA III 12's "
                    "drawing has a trace after A on the broken edge. By the user's answer B to question Q1 "
                    "(2026-11-04) the transliteration takes the [?] (R734-07's form: glyph and gloss kept); step H's "
                    "PI-TI-NE-A[ row goes."},
    "IOZa2": {
        "changes": ["R735-13"], "after_steps": ["A", "G2"],
        "edits": [
            ("unread_sign_where_gorila_hyphenates", TL, 15,
             [("I-[?]",)],
             [("I-[?]-[?]",)]),
        ],
        "strings": {},
        "ref": "GORILA V 19 (normalised: b.2 '... TE U TI NU · I', c.2 'DA-['; tabular '... NU ' I DA-['); V 188 "
               "('28-01-[' at IO Za 2b-c.2, unstarred: three sign positions by V 137 item 2); Younger IO Za 2 ('.2: "
               "SI-RU-TE • TA-NA-RA-TE-U-TI-NU • I-•-•[': three sign positions; 'for the second sign, GORILA reads "
               "DA, but it could be something else'); GORILA V 137 (the sign index's conventions, item 2: 'le tiret "
               "précédé ou suivi d'un crochet droit (]- ou -[) doit être compté comme un signe'; read on the page in "
               "R735); the user's answer B to question Q1 (2026-11-04); PR #14 commit 20 (5f353a0, optional)",
        "evidence": "GORILA V's index and Younger agree on three sign positions (V 188 '28-01-['; Younger 'I-•-•['); "
                    "the layer writes the second as [?] (Younger's illegible sign; GORILA's DA is R731's open variant "
                    "on token 15, which stays) and, by the user's answer B to question Q1 (2026-11-04), the third as "
                    "[?]: the sign GORILA's hyphen into the break places and Younger reads as unread. R731's own "
                    "layer note on the variant already says both editions continue the word into a break ('GORILA's "
                    "-[, which V 137 counts as a sign'). No step H row on token 15 moves (its glyph's one final "
                    "lacuna is accounted for before and after); R731's 'layer' entry (step A's I-[?]) is replaced by "
                    "R735's LAYER_UPDATES entry."},
}

OPEN_VARIANTS = {
    "MI2": [
        {"locus": "line .1 (token 0)", "baseline": "PU (step H writes PU[)",
         "alternative": "PU-[?]: one unread sign after PU (Younger '.1 PU-•['; GORILA V 57's apparatus '.1 Trace de "
                        "signe à droite.')",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R735: Younger MI 2 ('.1 PU-•[', the bullet an unread sign, as R731's divider census reads it; "
                   "Younger's note on Brice's PU-RO or PU-TU) against GORILA V 57 (both copies '.1 PU[', the sign "
                   "kept to the apparatus) and the record; PR #14 commit 20 (5f353a0, optional) writes PU-[?] on "
                   "Younger's side",
         "layer": {"step": "H", "reading": ["PU["],
                   "note": "step H marks the break after PU; the layer counts no sign there, as GORILA V 57's text; "
                           "R735-01 moves MI 2's line breaks (tokens 7-12); token 0 does not move"}},
    ],
}

LAYER_UPDATES = [
    {"record": "MA1a", "match": {"locus": "line .1 (after token 2)", "source_prefix": "R731:"},
     "check": {3: "*47"},
     "note": "R735: since step G6 writes the check mark *903 apart from I-DU-WI (R735-02), the divider after *47 that "
             "only GORILA prints would stand after token 3"},
    {"record": "MI2", "match": {"locus": "line .4 (token 12)", "source_prefix": "R731:"},
     "check": {11: "KA"},
     "note": "R735: since step G6 moves the token lines to GORILA V 57's rows (R735-01), KA of line .4 is token 11"},
    {"record": "PH28b", "match": {"locus": "line .1 (before token 6, the numeral 102)", "source_prefix": "R732:"},
     "check": {2: "102"},
     "note": "R735: since step G6 moves the token lines to GORILA I 315's rows (R735-01), the numeral 102 is token 2"},
    {"record": "HT96a", "match": {"locus": "line .5 (tokens 29-30)", "source_prefix": "R732:"},
     "check": {29: DIVIDER, 30: DIVIDER, 31: "TE"},
     "note": "R735: since step G6 writes TE and NI apart (R735-02), the two dividers stand between ]KU-MA-RO and TE"},
    {"record": "HT72", "match": {"locus": "line .1 (token 1, the [?] after SI-VIR+[?])", "source_prefix": "R734:"},
     "check": {0: "SI-VIR+[?]-[?]", 1: LACUNA},
     "note": "R735: since step G6 attaches the lost sign to the group as both editions do (R735-05), the [?] is the "
             "last part of token 0, SI-VIR+[?]-[?], and the bare lacuna for the break is token 1"},
    {"record": "IOZa2", "match": {"locus": "line .2 (token 15)", "source_prefix": "R731:", "layer_reading": "I-[?]"},
     "pop": "layer", "check": {15: "I-[?]-[?]"},
     "note": "R735: since step G6 (R735-13, the user's answer B to question Q1) the token writes the third sign "
             "position both editions place: Younger's second unread sign ('I-•-•[') and GORILA V 188's '28-01-[', "
             "whose hyphen into the break the index counts as a sign (V 137, item 2); the alternative I-DA[ (GORILA's "
             "DA for the second sign) stays open"},
]

FLAGS = {
    "KNZe44": ["attribution_disputed: Owens 1993c, following Boskamp 1990, reads the drawing on a stone block at the "
               "NW corner of the Knossos palace (PM I fig. 98) as KN Ze 44, I-•-WA-JA (quoted on Younger's KH Zb 98 "
               "page); Younger doubts that it is writing ('if it must be interpreted as anything, it looks like an "
               "architectural plan'); not in GORILA (V 109); Owens and Boskamp not held; PR #14's verification S8 "
               "P085 found that the site's photograph does not show the four forms of its facsimile"],
    "MI2": ["token_lines_resolved: since R735 (R735-01) the token lines follow GORILA V 57, Younger and the record's "
            "glyph strings (.3 [?]-[?] *401+RA, the ruling, .4 KA); R732's token_lines flag above describes the layer "
            "before R735"],
    "PH28b": ["token_lines_resolved: since R735 (R735-01) the token lines follow GORILA I 315's tabular rows, "
              "Younger's rows and the record's parsedInscription (sup. mut. | ]102[ | ]2 | *304 6 | ]6; GORILA's "
              "normalised line .2 holds both ]2 and *304 6); R732's token_lines flag above describes the layer before "
              "R735"],
    "PYRWc4": ["glyph_strings_only_sign_resolved: since R735 (R735-03) the token lists end with side b's logogram, "
               "which Younger records ('b: logogram unknown'; decision Q3 a) and the site's glyph strings encode as "
               "*829 (U+1076F); R732's glyph_strings_only_sign flag above describes the layer before R735"],
}

NOTES = {
    "R735 vs PR #14 (final build)": {
        "records": ["APZa2", "ARKH1b", "ARKH3a", "ARKH4a", "FOZc1", "GO2r", "HT106", "HT108", "HT10a", "HT114b",
                    "HT115a", "HT115b", "HT11a", "HT12", "HT120", "HT122a", "HT126a", "HT127a", "HT127b", "HT128b",
                    "HT132", "HT135b", "HT15", "HT24a", "HT24b", "HT29", "HT31", "HT33", "HT34", "HT36", "HT37",
                    "HT39", "HT45b", "HT46b", "HT49a", "HT62+73", "HT68", "HT72", "HT79+83", "HT85a", "HT86b", "HT87",
                    "HT93a", "HT94b", "HT95b", "HT97a", "HT9b", "HTWa1020", "HTWa1021bis", "HTWa1733", "HTWc3016",
                    "HTWc3017", "HTWeWc3020", "HTZb158a", "HTZd155", "HTZd157+156", "IOZa11", "IOZa12", "IOZa13",
                    "IOZa16", "IOZa2", "KAMZb1", "KANZa1", "KH103", "KH11", "KH13", "KH19", "KH2", "KH31", "KH43",
                    "KH50", "KH60", "KH74", "KH79", "KH7a", "KH8", "KH85", "KH90", "KH91", "KH94", "KH99", "KHWa1001",
                    "KHWa1002", "KHWc2054", "KHWc2055", "KHWc2065", "KHWc2089", "KHWc2091", "KHWc2092", "KHWc2096",
                    "KHWc2123", "KN22c", "KNWb50", "KNWb51", "KNWc43", "KNZa10", "KNZa18", "KNZa19", "KNZb35", "KNZc6",
                    "KNZc7", "KNZe44", "KNZf31", "MA10b", "MA1a", "MA1b", "MA4a", "MA4b", "MI2", "MYZf1", "PE2",
                    "PEWs", "PEWy5", "PEZg6", "PH(?)31a", "PH1a", "PH1b", "PH28b", "PH3a", "PH8a", "PHZb48", "PK1",
                    "PKZa11", "PKZa12", "PKZa14", "PKZa16", "PKZa17", "PKZa8", "PKZa9", "PKZg22", "PLZf1", "PRZa1",
                    "PYR1", "PYRWc4", "SAMWa1", "SIZg1", "SYZa1", "SYZa12", "SYZa8", "SYZb7", "THEZb13", "THEZb3",
                    "TLZa1", "TY2", "TY3a", "ZA11b", "ZA15a", "ZA21b", "ZA22", "ZA4a", "ZA5a", "ZA6a", "ZA9", "ZAWc2"],
        "note": "since R735 the layer is compared with PR #14's final build (a527928, 23 commits; sha256 cf741f03..., "
                "git blob cde28194... = commit 23's), read through LINA_PR14_FINAL_BUILD; R728-R734's checks keep the "
                "8-commit build (LINA_PR14_BUILD). Step H's marks set aside, the layer's text differs from it in "
                "these records, each difference classed in R735's census: the same reading in LinA's notation, a "
                "deliberate difference under the user's decisions and R728-R734's rules, an open variant, a question "
                "the user decided (Q1, Q2), or a lead where LinA has a correction the build lacks. Step G6 adopts the "
                "PR's corrections that LinA's rules admit; HT 96a then equals the build. The user's answers of "
                "2026-11-04 to R735's two questions: Q1 B (the [?] at SY Za 1, ARKH 4a .4-5 and IO Za 2 .2; "
                "NOTES['lost signs (R735)']) and Q2 A (LinA keeps its decisions where commits 9-23 write a place "
                "otherwise: parsedInscription's lost-sign notation, the '[?]' and uncounted_gap flag at PR Za 1, PK "
                "Za 12 and PE 2, where commits 17 and 21 write '[ ]', KH 94 .2-.3 as one token, TL Za 1's "
                "parsedInscription and the transcriptions of PH(?)31a and SAM Wa 1; when upstream merges PR #14, a "
                "round of its own decides whether 'the site's text' moves with it)"},
    "carried differences (R735)": {
        "records": ["ARKH1b", "ARKH3a", "FOZc1", "HT114b", "HT12", "HT120", "HT127b", "HT132", "HT24a", "HT34",
                    "HT46b", "HTWa1020", "HTWa1021bis", "HTWa1733", "HTWc3016", "HTWc3017", "HTWeWc3020", "HTZd155",
                    "KH103", "KH13", "KH19", "KH2", "KH43", "KH60", "KH8", "KH85", "KH99", "KHWc2054", "KHWc2055",
                    "KHWc2065", "KHWc2089", "KHWc2091", "KHWc2092", "KHWc2096", "KNWb50", "MA4a", "MYZf1", "PEWs",
                    "PEWy5", "PH3a", "PKZg22", "THEZb3", "ZA11b", "ZA15a", "ZA21b", "ZA5a", "ZAWc2"],
        "note": "records whose every difference from the final build is one the 8-commit build already had (R734's "
                "test explains each by a NOTES key or an open variant): erased text removed, duplicates emptied, '+' "
                "for complex signs, the MA+RU type label, relabel glosses, the unsplit *304+PA, MA 4a's open variant, "
                "and three upstream leads (KH 85, KH 99, THE Zb 3)"},
    "deliberate differences from the final build (R735)": {
        "records": ["APZa2", "ARKH1b", "ARKH3a", "ARKH4a", "FOZc1", "GO2r", "HT106", "HT108", "HT10a", "HT115a",
                    "HT115b", "HT11a", "HT12", "HT122a", "HT126a", "HT127a", "HT127b", "HT128b", "HT132", "HT135b",
                    "HT15", "HT24a", "HT29", "HT31", "HT33", "HT34", "HT36", "HT37", "HT39", "HT46b", "HT49a",
                    "HT62+73", "HT72", "HT79+83", "HT85a", "HT86b", "HT93a", "HT94b", "HT95b", "HT97a", "HT9b",
                    "HTWa1020", "HTWa1021bis", "HTWa1733", "HTWc3016", "HTWc3017", "HTWeWc3020", "HTZb158a", "HTZd155",
                    "HTZd157+156", "IOZa11", "IOZa12", "IOZa13", "IOZa16", "IOZa2", "KAMZb1", "KH31", "KH43", "KH50",
                    "KH79", "KH8", "KH85", "KH90", "KH91", "KH94", "KHWa1001", "KHWa1002", "KHWc2089", "KHWc2091",
                    "KHWc2092", "KHWc2096", "KHWc2123", "KN22c", "KNWb50", "KNWb51", "KNZa18", "KNZc6", "KNZc7",
                    "KNZe44", "MA10b", "MA1a", "MA1b", "MA4a", "MA4b", "MI2", "MYZf1", "PE2", "PEWy5", "PH(?)31a",
                    "PH1b", "PH28b", "PH3a", "PH8a", "PHZb48", "PKZa11", "PKZa12", "PKZa14", "PKZa16", "PKZg22",
                    "PLZf1", "PRZa1", "PYR1", "SAMWa1", "SYZa1", "SYZa12", "SYZa8", "SYZb7", "THEZb13", "TLZa1", "TY2",
                    "TY3a", "ZA21b", "ZA22", "ZA4a", "ZA6a", "ZA9", "ZAWc2"],
        "note": "LinA differs on purpose: a word with a lost sign, a relabelled token and a joined word keep the "
                "site's gloss (R731 step T; decision 4 of 2026-10-18), where the build writes the new label or the "
                "transliteration with [?]; erased text is removed (R709 step B, R715 step E), where the build marks "
                "it [[ ]]; duplicates are emptied (the decision of 2026-10-23 and decision Q1 A of 2026-10-24); the "
                "transcription keeps the site's text (decision Q2 A of 2026-10-21), MA 4b's erased face included (its "
                "lacunae stay, P7); parsedInscription takes no restorations (TL Za 1, decision Q2 A of 2026-10-21) "
                "and follows the token lines (HT 95b); TY 2 is in GORILA V's structure (decision Q5 A of 2026-10-21); "
                "text that is not Linear A leaves the lists (decision Q4 A of 2026-10-21); upstream 9c81beb's *304+PA "
                "split is not applied (decision of 2026-10-12); the MA+RU type label is *559 (decision of "
                "2026-10-12); PYR 1's *806+VIN (decision of 2026-10-14); THE Zb 13's damage reading (R732); ZA Wc 2's "
                "flagged token (R729); KH 94 .2-.3 stays one token (R730's variant; decision Q4 A of 2026-10-24); "
                "open variants keep the layer's reading where the editions differ (HT 33's A 509, MA 1a's and MA 1b's "
                "divider after *47), or (MA 4a's 53) where only a collation differs (R728)"},
    "leads for upstream (R735)": {
        "records": ["KH85", "KH94", "KH99", "THEZb3"],
        "note": "LinA has a correction that the final build lacks (not acted on; any upstream change is the user's "
                "call): KH 94 .1 QA+[?]+PU, one complex sign with its lost element (the first edition's A 510; PR #14 "
                "names it 'a candidate for a later reading fix'); KH 85 .3 *304 and CYP as one token on one line "
                "(GORILA V's A 633; PR #14's evidence notes that its A 633 row 'matches no word'); KH 99 and THE Zb "
                "3, whose final lacuna renders an erased sign, not a break (R732-07; named in R732's upstream list, "
                "not carried by commits 9-23)"},
    "lost signs (R735)": {
        "records": ["ARKH4a", "GO2r", "HT72", "IOZa11", "IOZa2", "KNZe44", "MI2", "SYZa1", "SYZa12", "SYZa8", "ZA6a"],
        "note": "since R735: ZA 6a .9-10 takes the illegible sign GORILA III 157's normalised copy and Younger count "
                "(decision Q1 A of 2026-10-21; R734-07's form; V 188's '28-09-[' counts the hyphen into the break as "
                "a sign, GORILA V 137 item 2); HT 72 .1's lost sign is hyphenated into SI-VIR+[?] as GORILA I 125 and "
                "Younger attach it; in four post-GORILA records the transliteration writes the lost or unread signs "
                "Younger prints in a word (GO 2r .4 [?]-SE, IO Za 11 .b I-NA-I-DA-[?], SY Za 12 A-[?], SY Za 8 "
                "JA-JA-[?]-[?]-[?]; decision Q3 a with Q1 A of 2026-10-21). Where Younger reads an unread sign and "
                "GORILA writes the word into the break, a hyphen its index counts as a sign (V 137, item 2), both "
                "editions place a sign position in the word, and the transliteration takes the [?] (question Q1, the "
                "user's answer B of 2026-11-04: SY Za 1 JA-[?], ARKH 4a .4-5 PI-TI-NE-A-[?], IO Za 2 .2 I-[?]-[?]), "
                "as decision Q6 B of 2026-10-24 did with GORILA's count and Younger's hyphen (HT 9b). Where GORILA "
                "prints the break alone (MI 2 .1, the sign kept to GORILA's apparatus) the layer keeps GORILA's break "
                "and records Younger's sign as an open variant (TY 2 .2b's precedent). KN Ze 44's I-[?]-WA-JA is step "
                "H's inner loss, equal to the build with step H"},
    "notation against the final build (R735)": {
        "records": ["ARKH4a", "HT106", "HT108", "HT114b", "HT115a", "HT115b", "HT11a", "HT120", "HT122a", "HT126a",
                    "HT128b", "HT135b", "HT24b", "HT29", "HT31", "HT37", "HT45b", "HT49a", "HT62+73", "HT68", "HT72",
                    "HT79+83", "HT87", "HT93a", "HT94b", "HT95b", "HT97a", "HTZb158a", "IOZa11", "IOZa12", "IOZa13",
                    "IOZa2", "KANZa1", "KH103", "KH11", "KH13", "KH19", "KH2", "KH50", "KH60", "KH74", "KH7a", "KH90",
                    "KH91", "KHWc2054", "KHWc2055", "KHWc2065", "KN22c", "KNWc43", "KNZa10", "KNZa18", "KNZa19",
                    "KNZb35", "KNZc6", "KNZc7", "KNZe44", "KNZf31", "MI2", "PE2", "PEWs", "PEZg6", "PH1a", "PH1b",
                    "PHZb48", "PK1", "PKZa11", "PKZa12", "PKZa17", "PKZa8", "PKZa9", "PLZf1", "PRZa1", "PYRWc4",
                    "SIZg1", "SYZa8", "THEZb13", "TY3a", "ZA11b", "ZA15a", "ZA22", "ZA4a", "ZA5a", "ZA9"],
        "note": "the same reading, written in LinA's notation: the site's LACUNA DIVIDER LACUNA in both glyph strings "
                "(decision Q2 A of 2026-10-21; its option D declined), the site's lacunae in the glyph field (P7), a "
                "bare lacuna token for a break the editions print beside the lost sign's [?] (R732 NOTES['lost signs "
                "(R732)']: HT 72 and KH 91), '+' for complex signs (decisions of 2026-10-12 and 2026-10-14), a "
                "complex sign's lost element as GORILA and Younger print it (TY 3a's NE+KI+[ ], R730), the site's own "
                "label of AB022M, *22M (HT 115a, R730-06), fragments with their own breaks (R731-11: KN Zb 35, KN Zf "
                "31, PK Za 8), step H's marks, and '[?]' with an uncounted_gap flag for a gap no edition counts "
                "(decision Q4 A of 2026-10-24); commits 16-23 write one LACUNA per lost sign and no divider, one mark "
                "for a lost sign at a break, '[ ]' for an uncounted gap, and the site's hyphens"},
    "records hygiene (R735)": {
        "records": ["KNWc43", "KNZe44", "SYZa12"],
        "note": "KN Wc 43: the site's own facsimile (a cut from an edition it does not name) captions side a 'sup. "
                "mut.' and 'vest. [' and side b '[.]', which bears on R732's bracket_token_undetermined flag (token 0 "
                "may be side a's vestigia); the flag stays, as the drawing's source is not named. KN Ze 44: an "
                "attribution_disputed flag (Younger doubts that the drawing is writing; not in GORILA's concordance, "
                "V 109). SY Za 12 token 0: the divider renders Younger's spaced, underlined first bullet ('] • "
                "A-•['); the site's drawing has a slanted stroke there; not a difference from the final build"},
    "step H (R735)": {
        "records": ["GO2r", "IOZa11", "SYZa12", "SYZa8", "ZA6a", "HT97a", "SYZa1", "ARKH4a"],
        "note": "R735 keeps R732's step H unchanged (R731's wide line with R732-04's edge marks). G6 removes the rows "
                "on IO Za 11 token 4 (I-NA-I-DA[), SY Za 12 token 1 (A[), SY Za 8 token 2 (JA-JA[), ZA 6a token 33 "
                "(I-SE[), SY Za 1 token 4 (JA[) and ARKH 4a token 15 (PI-TI-NE-A[): a final [?] takes no '['; GO 2r "
                "token 15's ]SE[ (R731's rule) becomes [?]-SE[ (R732's edge mark), so the edge-mark rows go from 10 "
                "to 11; HT 97a's ]A row moves from token 41 to 40. Step H writes 607 rows (R734: 613); 111 marks stay "
                "withheld; R732's INNER_LOSSES do not move"},
    "superseded (R735)": {
        "records": ["HT72", "HT96a", "HT97a", "IOZa2", "MA1a", "MI2", "PH28b", "PYRWc4"],
        "note": "R735's notes supersede earlier ones where step G6 changes what they describe; the earlier modules "
                "stay pinned and unedited. R732-18's flags token_lines (MI 2, PH 28b) and glyph_strings_only_sign "
                "(PYR Wc 4) describe the layer before R735 (R735's flags say so). R732 NOTES['lost signs (R732)']'s "
                "'HT 72 token 2' is token 1 since R735-05, and R734's HT 72 variant names token 0 (LAYER_UPDATES). "
                "R731's MA 1a variant (after token 2) is after token 3; R731's MI 2 variant (token 12) is token 11; "
                "R732's PH 28b variant (before token 6) is before token 2; R732's HT 96a variant reads 'between "
                "]KU-MA-RO and TE'. Step H's ]A row on HT 97a moves from token 41 to 40. R729's to R734's errata "
                "modules read R710's build() and must not be re-run after R735: their censuses describe their own "
                "layers, which their tests rebuild. Under the user's answer Q1 B, R731's IO Za 2 variant keeps its "
                "alternative (GORILA's DA) and its 'layer' entry (step A's I-[?]) gives way to R735's LAYER_UPDATES "
                "entry (I-[?]-[?])"},
}

RESOLVED_VARIANTS: dict = {}
RESOLUTION_UPDATES: dict = {}

CENSUS_SUMMARY = {
    "final_build": {"head": FINAL_BUILD_HEAD, "commits": 23, "sha256": FINAL_BUILD_SHA256,
                    "git_blob": FINAL_BUILD_BLOB},
    "r734_layer_against_the_final_build": {
        "records": 1721, "differing_records": 155, "groups": {"A": 49, "B": 44, "C": 15, "D": 0, "carried": 47},
        "census_hunks": 607, "differences": 612,
        "classes": {"ADOPT": 50, "QUESTION": 3, "OPEN_VARIANT": 1, "FLAG": 0, "LINA_AHEAD": 8, "SAME_IN_NOTATION": 231,
                    "LINA_DELIBERATE": 319, "OUT_OF_SCOPE": 0},
        "classes_under_Q1_B": {"ADOPT": 53, "OPEN_VARIANT": 1, "FLAG": 0, "LINA_AHEAD": 8, "SAME_IN_NOTATION": 231,
                               "LINA_DELIBERATE": 319, "OUT_OF_SCOPE": 0},
    },
    "sceptics": {
        "V_sources": {"items": 22, "CONFIRMED": 17, "CORRECTED": 5, "REFUTED": 0},
        "V_layer": {"items": 38, "CONFIRMED": 30, "CORRECTED": 8, "REFUTED": 0},
    },
    "answers": {"Q1": "B: [?] at all three places (SY Za 1, ARKH 4a .4-5, IO Za 2 .2); R735-13",
                "Q2": "A: LinA keeps its decisions at all five items (parsedInscription's lost-sign notation, '[?]' "
                      "for the three uncounted gaps, KH 94's one token, TL Za 1's parsedInscription, the two "
                      "transcriptions); a later round decides when upstream merges PR #14"},
    "source": "R735's census, the three classifiers (K_A, K_B, K_C), the two sceptics (V_sources, V_layer), the final "
              "synthesis (r735_plan_final.json) and the user's answers of 2026-11-04 (local inputs, not committed)",
}

# ---------------------------------------------------------------------------- step H, the build
# R732's EDGE_ROWS and GO 2r's [?]-SE[ (record, token index on R735's layer); R732's INNER_LOSSES, which G6 does not
# move; R734's uncounted gaps (decision Q4 A of 2026-10-24; Q2 A of 2026-11-04 keeps their [?])
EDGE_ROWS_R735 = [("GO2r", 15), ("HT135b", 2), ("HT49a", 2), ("HT79+83", 12), ("IOZa11", 0), ("IOZa13", 0), ("KH7a", 0),
                  ("KH90", 2), ("KN22c", 2), ("PKZa9", 2), ("ZA4a", 6)]
INNER_LOSSES = [("KH94", 6), ("KNZc6", 7), ("KNZe44", 0), ("PE2", 5), ("PKZa12", 7), ("PKZa12", 9), ("PRZa1", 0)]
UNCOUNTED_GAPS = [("PRZa1", 0), ("PKZa12", 7), ("PKZa12", 9), ("KH94", 6), ("PE2", 5)]
# step G6's records whose text equals the final build (step H's marks set aside), and the other fields the final build
# moves in G6's records (GORILA links: the layer's, the final build's; the layer keeps the site's values, as in
# R728's and R732's OUTSIDE)
G6_EQUAL_TO_BUILD = ["HT96a"]
OUTSIDE = {"APZa2": {"imageRightsURL": ["papers/GORILA-Vol4.pdf#page=46", "papers/GORILA-Vol4.pdf#page=47"]},
           "ARKH4a": {"imageRightsURL": ["papers/GORILA-Vol3.pdf#page=35", "papers/GORILA-Vol3.pdf#page=37"]},
           "ZA6a": {"imageRightsURL": ["papers/GORILA-Vol3.pdf#page=180", "papers/GORILA-Vol3.pdf#page=181"]}}
# the records that R734's notes and variants leave unexplained against the final build, and that R735's notes name
R735_EXPLAINS_ON_R734_LAYER = ["GO2r", "KNZe44", "SYZa1", "SYZa12", "ZA6a"]

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def _check_tables() -> None:
    for rid, spec in TEXT.items():
        if set(spec) - {"changes", "after_steps", "edits", "strings", "string_kind", "ref", "evidence"}:
            raise AssertionError(f"{rid}: a G6 entry has unknown keys")
        for kind, fields, i, before, after in spec["edits"]:
            if not before or fields not in (LISTS, WT, TL, TLTR):
                raise AssertionError(f"{rid}: an edit replaces nothing or does not name R734's field constants")
            if any(len(t) != len(fields) for t in before + after):
                raise AssertionError(f"{rid}: a token does not have one entry per field")
        if not set(spec["strings"]) <= set(STRINGS):
            raise AssertionError(f"{rid}: unknown glyph string")
        if not all(isinstance(fr, tuple) and len(fr) in (2, 3) and all(isinstance(x, str) for x in fr) and
                   (len(fr) == 2 or fr[2]) for reps in spec["strings"].values() for fr in reps):
            raise AssertionError(f"{rid}: a glyph-string fragment is not (old, new) or (old, new, kind)")
        if not spec["edits"] and not spec["strings"]:
            raise AssertionError(f"{rid}: an entry changes nothing")
        if not spec.get("changes") or not spec.get("ref") or not spec.get("evidence"):
            raise AssertionError(f"{rid}: every record names its changes, ref and evidence")
        if not all(re.fullmatch(r"R735-(0[1-9]|1[0-3])", c) and c in G6_CHANGES for c in spec["changes"]):
            raise AssertionError(f"{rid}: an unknown change id, or one that is not step G6's")
        if not set(spec["after_steps"]) <= EARLIER_STEPS:
            raise AssertionError(f"{rid}: unknown earlier step")
    if sorted(rid for rid, spec in TEXT.items() if "R735-13" in spec["changes"]) != R735_13[ANSWERS["Q1"]]:
        raise AssertionError("R735-13's records are not those of the user's answer to question Q1")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            if set(v) - {"locus", "baseline", "alternative", "status", "source", "layer"} or not v["source"].startswith(
                    "R735:"):
                raise AssertionError(f"{rid}: an open variant has unknown keys or no 'R735:' source")
            if "layer" in v and (set(v["layer"]) != {"step", "reading", "note"} or not isinstance(v["layer"]["reading"],
                                                                                               list)):
                raise AssertionError(f"{rid}: a 'layer' entry has unknown keys")
    for rid, entries in RESOLVED_VARIANTS.items():
        for e in entries:
            if (set(e) != {"match", "decision", "rows", "reading", "glosses", "reads", "ref"}
                    or set(e["match"]) != {"locus", "source_prefix"} or len(e["reading"]) != len(e["glosses"])
                    or not all(len(r) == 5 and r[0] == "G6" for r in e["rows"]) or e["reads"] != "alternative"):
                raise AssertionError(f"{rid}: a resolution has unknown keys or rows of another step")
    for u in LAYER_UPDATES:
        if set(u) - {"record", "match", "pop", "check", "note"} or not u["note"].startswith("R735:"):
            raise AssertionError(f"{u['record']}: a layer update has unknown keys or no 'R735:' note")
        if set(u["match"]) - {"locus", "source_prefix", "layer_reading"} or not {"locus", "source_prefix"} <= set(
                u["match"]):
            raise AssertionError(f"{u['record']}: a layer update matches by locus, source prefix and 'layer' reading")
        if not all(isinstance(k, int) for k in u.get("check", {})):
            raise AssertionError(f"{u['record']}: a layer update checks tokens by their index")
        if u.get("pop", "layer") != "layer" or ("pop" in u) != ("layer_reading" in u["match"]):
            raise AssertionError(f"{u['record']}: a layer update pops a 'layer' entry, which it names by its reading")
    for rid, fl in FLAGS.items():
        if not all(re.match(r"[a-z_]+: ", f) for f in fl):
            raise AssertionError(f"{rid}: a flag does not begin with its kind")
    for k, n in NOTES.items():
        if set(n) != {"records", "note"} or not isinstance(n["records"], list):
            raise AssertionError(f"NOTES[{k!r}]: each note names its records and its text")
    final = set(NOTES["R735 vs PR #14 (final build)"]["records"])
    if not (set(TEXT) - set(G6_EQUAL_TO_BUILD)) <= final or set(G6_EQUAL_TO_BUILD) & final:
        raise AssertionError("NOTES['R735 vs PR #14 (final build)'] names every G6 record that differs from the final "
                             "build, and none that equals it")
    if set(G6_EQUAL_TO_BUILD) - set(TEXT) or set(OUTSIDE) - set(TEXT):
        raise AssertionError("G6_EQUAL_TO_BUILD or OUTSIDE names a record step G6 does not touch")
    if not set(R735_EXPLAINS_ON_R734_LAYER) <= final:
        raise AssertionError("a record R735's notes explain on R734's layer is not in the final build's note")


_check_tables()


# ---------------------------------------------------------------------------- the step

def in_step(rec: dict) -> bool:
    """The three token lists have the same length, with dividers and line breaks at the same indices (R731's test)."""
    lists = [rec.get(f) or [] for f in LISTS]
    if len({len(x) for x in lists}) > 1:
        return False
    return all(len({x[k] == mark for x in lists}) == 1 for mark in (DIVIDER, NL) for k in range(len(lists[0])))


def _simulate(rid: str, rec: dict):
    """One G6 record's edits and fragments run on copies, in order: (lists, strings, failures)."""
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
        for old, new, *_ in reps:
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
    """The failures of one G6 record against the tokens and fragments its edits expect (empty when all hold)."""
    return _simulate(rid, rec)[2]


def guards(base: dict) -> list:
    """The baseline-anchored G6 records (after_steps []): every edit's expected baseline tokens and fragments. The other
    records are guarded inside R710's build, where step G6 runs."""
    bad = []
    for rid in sorted(TEXT):
        if not TEXT[rid]["after_steps"]:
            bad += record_guards(rid, base[rid]) if rid in base else [f"{rid}: not in the baseline"]
    return bad


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's G6 corrections in place. Returns the log entries [(kind, locus, before, after, ref)]; a
    parsedInscription and transcription with the same fragment list share one row, as in R728-R734; a string row's kind
    is its fragment's own kind, else the record's string_kind, else 'glyph_string'."""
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
        for old, new, *own in rr:
            log.append((own[0] if own else spec.get("string_kind", "glyph_string"), locus, old, new, spec["ref"]))
    for kind, fields, *_ in spec["edits"]:
        for f in fields:
            rec[f] = lists[f]
    for f in reps:
        rec[f] = strings[f]
    return log


# ---------------------------------------------------------------------------- R735's annotation pass

def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def resolution_failures(rid: str, res: dict, corpus: dict, rows: set, r729, r730, r731, r732, r734) -> list:
    """The checks an inherited resolution's own round made, repeated on the new layer (empty when all hold): R729's,
    R730's and R732's as R734 repeats them, and R734's own as R734 made them (its rows are in the change log, and its
    reading occurs once with its glosses)."""
    if res["round"] in ("R729", "R730", "R732"):
        return r734.resolution_failures(rid, res, corpus, rows, r729, r730, r731, r732)
    if res["round"] == "R734":
        e = [x for x in r734.RESOLVED_VARIANTS.get(rid, []) if x["decision"] == res["decision"]]
        if len(e) != 1:
            return [f"{rid}: R734's resolution {res['decision']} is not in its table"]
        e, bad = e[0], []
        for step, *row in e["rows"]:
            if (rid, step, *row) not in rows:
                bad.append(f"{rid}: the step {step} row {row} is gone")
        tw, trw = corpus[rid].get("transliteratedWords") or [], corpus[rid].get("translatedWords") or []
        n = len(e["reading"])
        pos = [i for i in range(len(tw) - n + 1) if tw[i:i + n] == e["reading"]]
        if len(pos) != 1 or trw[pos[0]:pos[0] + n] != e["glosses"]:
            bad.append(f"{rid}: R734's reading does not occur once with its glosses")
        return bad
    return [f"{rid}: an inherited resolution of round {res['round']}"]


def _layer_entry(rid: str, lay: dict, corpus: dict, log_rows: list, r731) -> dict:
    """R735's own 'layer' entry, checked as R730-R734 check theirs: a row of its step holds the reading (as a run of
    tokens), and the reading occurs once in transliteratedWords."""
    after = " ".join(lay["reading"])
    if not r731._row_holds(log_rows, rid, lay["step"], show(lay["reading"]), exact=False):
        raise AssertionError(f"R735 {rid}: no step {lay['step']} row holds {after!r}")
    if not r731._occurs_once(corpus[rid].get("transliteratedWords") or [], lay["reading"]):
        raise AssertionError(f"R735 {rid}: {after!r} does not occur once in transliteratedWords")
    return {"round": "R735", "step": lay["step"], "reading": after, "note": lay["note"]}


def annotate(corpus: dict, variants: dict, resolved: dict, flags: dict, log_rows: list, held: dict, decisions: list,
             r729=None, r730=None, r731=None, r732=None, r734=None):
    """R735's annotation pass, run by R710's build after step H. The inherited variants, resolutions and flags come from
    R734's tail, run on a copy of the corpus forked after step G5. Every inherited 'layer' entry and resolution is
    re-checked against the new transliteratedWords and change log, each as its round checked it (R734's own resolution
    as R734 made it), and so are the tokens and held marks that R731's, R732's and R734's LAYER_UPDATES point at; a
    failure must be covered by LAYER_UPDATES or RESOLUTION_UPDATES, and any other failure raises, as does an update that
    covers nothing. Adds R735's notes to the inherited variants whose loci step G6 moves (popping IO Za 2's 'layer'
    entry), and R735's open variants (their 'layer' entries checked) and flags. Returns (variants, resolved, flags)."""
    r729 = r729 or _load_mod("r729_for_r735", "analysis/r729_open_items_errata.py")
    r730 = r730 or _load_mod("r730_for_r735", "analysis/r730_complex_signs_errata.py")
    r731 = r731 or _load_mod("r731_for_r735", "analysis/r731_open_leads_errata.py")
    r732 = r732 or _load_mod("r732_for_r735", "analysis/r732_fields_round_errata.py")
    r734 = r734 or _load_mod("r734_for_r735", "analysis/r734_corrigenda_duplicates_errata.py")
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    resolved = {k: copy.deepcopy(v) for k, v in resolved.items()}
    flags = {k: list(v) for k, v in flags.items()}
    rows = {tuple(r[:6]) for r in log_rows}
    # 1. the inherited 'layer' entries (R729-R734), re-checked
    layer_fail = []
    for rid in sorted(set(variants) | set(resolved)):
        for x in variants.get(rid, []) + resolved.get(rid, []):
            if "layer" in x and not r731._layer_holds(rid, x["layer"], corpus, log_rows):
                layer_fail.append((rid, x["locus"], x["layer"]["reading"]))
    covered = {(u["record"], u["match"]["locus"], u["match"]["layer_reading"]) for u in LAYER_UPDATES
               if u.get("pop") == "layer"}
    stray = [f for f in layer_fail if f not in covered]
    if stray:
        raise AssertionError(f"R735: inherited 'layer' entries fail on the new layer: {stray}")
    unused = sorted(covered - set(layer_fail))
    if unused:
        raise AssertionError(f"R735: a layer update pops an entry that still holds: {unused}")
    # 2. the inherited resolutions (R729-R734)
    for rid in sorted(resolved):
        for x in resolved[rid]:
            res = x["resolution"]
            bad = resolution_failures(rid, res, corpus, rows, r729, r730, r731, r732, r734)
            if bad and RESOLUTION_UPDATES.get(rid, {}).get("decision") != res["decision"]:
                raise AssertionError(f"R735: an inherited resolution fails on the new layer: {bad}")
    # 3. R731's, R732's and R734's notes point at their tokens (and R731's at its held marks)
    for u in list(r731.LAYER_UPDATES) + list(r732.LAYER_UPDATES) + list(r734.LAYER_UPDATES):
        tw = corpus[u["record"]].get("transliteratedWords") or []
        bad = [i for i, tok in u.get("check", {}).items() if i >= len(tw) or tw[i] != tok]
        if "held" in u and held.get((u["record"], u["held"]["token"])) != (u["held"]["label"], u["held"]["mark"]):
            bad.append("held")
        if bad:
            raise AssertionError(f"R735: an inherited note on {u['record']} no longer points at its tokens ({bad})")
    # 4. R735's updates of inherited variants
    for u in LAYER_UPDATES:
        rid, m = u["record"], u["match"]
        hits = [x for x in variants.get(rid, []) if x.get("locus") == m["locus"]
                and x.get("source", "").startswith(m["source_prefix"])
                and ("layer_reading" not in m or x.get("layer", {}).get("reading") == m["layer_reading"])]
        if len(hits) != 1 or "note" in hits[0]:
            raise AssertionError(f"R735 {rid}: the variant at {m['locus']!r} is not open exactly once without a note")
        tw = corpus[rid].get("transliteratedWords") or []
        for i, tok in u.get("check", {}).items():
            if i >= len(tw) or tw[i] != tok:
                raise AssertionError(f"R735 {rid}: token {i} is not {tok!r}")
        if u.get("pop"):
            hits[0].pop(u["pop"])
        hits[0]["note"] = u["note"]
    # 5. inherited variants that step G6 settles (none in R735; matched by their locus and source prefix)
    for rid, entries in sorted(RESOLVED_VARIANTS.items()):
        for e in entries:
            m = e["match"]
            hits = [x for x in variants.get(rid, []) if x.get("locus") == m["locus"]
                    and x.get("source", "").startswith(m["source_prefix"])]
            if len(hits) != 1:
                raise AssertionError(f"R735 {rid}: the variant to resolve is not open exactly once ({len(hits)})")
            for step, *row in e["rows"]:
                if (rid, step, *row) not in rows:
                    raise AssertionError(f"R735 {rid}: the step {step} row {row} is not in the change log")
            tw, trw = corpus[rid].get("transliteratedWords") or [], corpus[rid].get("translatedWords") or []
            n = len(e["reading"])
            pos = [i for i in range(len(tw) - n + 1) if tw[i:i + n] == e["reading"]]
            if len(pos) != 1 or trw[pos[0]:pos[0] + n] != e["glosses"]:
                raise AssertionError(f"R735 {rid}: the reading does not occur once with its glosses")
            hit = hits[0]
            variants[rid].remove(hit)
            if not variants[rid]:
                del variants[rid]
            resolved.setdefault(rid, []).append({**hit, "resolution": {
                "round": "R735", "decision": e["decision"], "step": ", ".join(r[0] for r in e["rows"]),
                "reading": " ".join(e["reading"]), "reads": e["reads"], "ref": e["ref"],
                "translatedWords": "in step since R735's step G6: " + "; ".join(
                    f"'{g}' for {t}" for g, t in zip(e["glosses"], e["reading"]))}})
    # 6. R735's own variants and flags
    for rid, vs in OPEN_VARIANTS.items():
        if rid not in corpus:
            raise AssertionError(f"R735: open variant on {rid}, which is not a record")
        for v in vs:
            v = copy.deepcopy(v)
            if "layer" in v:
                v["layer"] = _layer_entry(rid, v["layer"], corpus, log_rows, r731)
            variants[rid] = variants.get(rid, []) + [v]
    for rid, fl in FLAGS.items():
        if rid not in corpus:
            raise AssertionError(f"R735: a flag on {rid}, which is not a record")
        flags[rid] = flags.get(rid, []) + list(fl)
    return variants, resolved, flags


# ---------------------------------------------------------------------------- censuses

def read_final_build(path: Path) -> dict:
    """The final build's inscriptions map, parsed with the repository's reader (tools/lineara_js_to_json.py)."""
    spec = importlib.util.spec_from_file_location("lineara_js_to_json_r735", ROOT / "tools" / "lineara_js_to_json.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.extract_map(path.read_text(encoding="utf-8"), "inscriptions", duplicate_policy="error")


def final_build_present() -> bool:
    return FINAL_BUILD.exists() and hashlib.sha256(FINAL_BUILD.read_bytes()).hexdigest() == FINAL_BUILD_SHA256


def h_undo(log_rows: list) -> dict:
    """{(record, token index): the token before step H marked it}, from the change log."""
    return {(r[0], int(r[3].split()[-1])): r[4] for r in log_rows if r[1] == "H"}


def without_h(rid: str, rec: dict, undo: dict) -> dict:
    out = {f: rec.get(f) for f in TEXT_FIELDS}
    out["transliteratedWords"] = [undo.get((rid, i), t) for i, t in enumerate(rec.get("transliteratedWords") or [])]
    return out


SOURCE_ROUNDS = ("R728:", "R729:", "R730:", "R731:", "R732:", "R734:", "R735:")
SOURCE_ROUNDS_R734 = SOURCE_ROUNDS[:-1]


def _explained(rid: str, layer: dict, notes: dict, rounds: tuple = SOURCE_ROUNDS) -> list:
    why = [k for k, n in notes.items() if rid in n["records"]]
    ov = (layer[rid].get("r710") or {}).get("open_variants", [])
    if any(v.get("source", "").startswith(rounds) for v in ov):
        why.append("open_variant")
    return why


def build_check(layer: dict, build: dict, undo: dict, notes: dict) -> dict:
    """Step G6's records in the regenerated layer against the final build (transliteratedWords without step H's marks),
    and the other fields in which the final build differs from the layer in G6's records."""
    text = {}
    for rid in sorted(TEXT):
        rec = without_h(rid, layer[rid], undo)
        diff = [f for f in TEXT_FIELDS if rec[f] != build[rid].get(f)]
        text[rid] = {"equal": not diff, "fields_differ": diff,
                     "explained_by": _explained(rid, layer, notes) if diff else []}
    other = {}
    for rid in sorted(TEXT):
        mine = {k: v for k, v in layer[rid].items() if k != "r710"}
        diff = {k: [mine.get(k), build[rid].get(k)] for k in sorted(set(mine) | set(build[rid]))
                if k not in TEXT_FIELDS and mine.get(k) != build[rid].get(k)}
        if diff:
            other[rid] = diff
    return {"text": text, "equal_to_build": sorted(rid for rid, t in text.items() if t["equal"]),
            "other_fields_moved_by_the_build": other, "other_fields_as_recorded": other == OUTSIDE,
            "unexplained": [rid for rid, t in text.items() if not t["equal"] and not t["explained_by"]]}


def census(base: dict, build: dict, layer: dict, undo: dict, notes: dict, rounds: tuple = SOURCE_ROUNDS) -> dict:
    """Every record whose text differs from the final build (step H's marks set aside): whether the build changes it
    against the baseline, the layer's correction classes, and what explains the difference. A record that differs must
    be listed in R729's to R735's NOTES or carry an open variant of the given rounds."""
    out = {"differs": {}, "by_class": {}, "build_changes_baseline": [], "unexplained": [], "equal_to_build": 0}
    for rid in sorted(base):
        rec = without_h(rid, layer[rid], undo)
        diff = [f for f in TEXT_FIELDS if rec[f] != build.get(rid, {}).get(f)]
        if not diff:
            out["equal_to_build"] += 1
            continue
        classes = [c for c in (layer[rid].get("r710") or {}).get("corrections", []) if c not in ("H", "M")]
        why = _explained(rid, layer, notes, rounds)
        out["differs"][rid] = {"fields": diff, "classes": classes, "explained_by": why}
        out["by_class"].setdefault("+".join(classes) or "none", []).append(rid)
        if any(base[rid].get(f) != build.get(rid, {}).get(f) for f in TEXT_FIELDS):
            out["build_changes_baseline"].append(rid)
        if not why:
            out["unexplained"].append(rid)
    return out


def _h_by_index(rows: list) -> dict:
    return {(r[0], int(r[3].split()[1])): (r[4], r[5]) for r in rows if r[1] == "H"}


def step_h_rows(pre_rows: list, rows: list, pre_held: dict, held: dict, edge_ref: str) -> dict:
    """Step H on R734's layer against R735's, row by row, keyed by (record, token index): a row at the same index with
    the same text is unchanged; an unmatched row of R734's layer that the same record has at another index on R735's
    (the same token and mark; the k-th with the k-th, in index order) has moved; the other unmatched rows go or come
    (R734's version keyed the rows by their text, which takes ZA 6a's second I-SE -> I-SE[ row, at token 33, for a move
    of the first). Also R732-04's edge marks on both layers, and the withheld marks by label."""
    old, new = _h_by_index(pre_rows), _h_by_index(rows)
    same = {k for k in set(old) & set(new) if old[k] == new[k]}
    pool = collections.defaultdict(list)
    for rid, i in sorted(set(new) - same):
        pool[(rid, *new[(rid, i)])].append(i)
    moved, gone, used = [], [], set()
    for rid, i in sorted(set(old) - same):
        key = (rid, *old[(rid, i)])
        if pool.get(key):
            j = pool[key].pop(0)
            moved.append([rid, *old[(rid, i)], i, j])
            used.add((rid, j))
        else:
            gone.append([rid, i, *old[(rid, i)]])
    added = [[rid, j, *new[(rid, j)]] for rid, j in sorted(set(new) - same) if (rid, j) not in used]
    edge = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] == edge_ref)
    edge_pre = sorted((r[0], int(r[3].split()[1])) for r in pre_rows if r[1] == "H" and r[6] == edge_ref)
    lab_pre = collections.Counter(tok for tok, _ in pre_held.values())
    lab_new = collections.Counter(tok for tok, _ in held.values())
    return {"r734_rows": sum(1 for r in pre_rows if r[1] == "H"), "r735_rows": sum(1 for r in rows if r[1] == "H"),
            "gone": gone, "added": added, "moved": moved,
            "edge": [list(x) for x in edge], "edge_r734": [list(x) for x in edge_pre],
            "edge_as_recorded": edge == sorted(EDGE_ROWS_R735),
            "withheld": [sum(lab_pre.values()), sum(lab_new.values())],
            "withheld_labels_moved": {k: [lab_pre.get(k, 0), lab_new.get(k, 0)]
                                      for k in sorted(set(lab_pre) | set(lab_new))
                                      if lab_pre.get(k, 0) != lab_new.get(k, 0)}}


def inner_losses(rows: list, edge_ref: str) -> list:
    """Step H's rows by R731's rule (edge marks aside) that keep a [?] inside a word: (record, token index)."""
    return [(r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] != edge_ref and "-[?]-" in r[5]]


def lost_sign_census(layer: dict) -> dict:
    """The tokens that carry a lost sign's [?] outside a complex sign (a token with '+' is left out whole), by where the
    [?] stands, and the uncounted gaps (each a [?] inside a word, in a record with its flag)."""
    pos = collections.Counter()
    n_rec = set()
    for rid, rec in layer.items():
        for t in rec.get("transliteratedWords") or []:
            if LOST in t and "+" not in t:
                n_rec.add(rid)
                parts = t.split("-")
                pos["alone" if all(p.lstrip("]").rstrip("[") == LOST for p in parts) else
                    "leading" if parts[0].lstrip("]") == LOST else "trailing" if parts[-1].rstrip("[") == LOST
                    else "inner"] += 1
    gaps = []
    for rid, i in UNCOUNTED_GAPS:
        tw = layer[rid].get("transliteratedWords") or []
        tok = tw[i] if i < len(tw) else None
        gaps.append([rid, i, tok, bool(tok and f"-{LOST}-" in tok),
                     any(f.startswith("uncounted_gap: ") for f in (layer[rid].get("r710") or {}).get("flags", []))])
    return {"tokens": sum(pos.values()), "records": len(n_rec), "by_position": dict(sorted(pos.items())),
            "uncounted_gaps": gaps, "uncounted_gaps_hold": all(g[3] and g[4] for g in gaps)}


def glyph_string_census(layer: dict) -> dict:
    """parsedInscription against the concatenated glyph tokens, record by record: equal, differs, empty (the differing
    and the empty records listed; every other record is equal)."""
    out = collections.Counter()
    differs, empty = [], []
    for rid, rec in sorted(layer.items()):
        pi = rec.get("parsedInscription") or ""
        if not pi:
            out["empty"] += 1
            empty.append(rid)
        elif pi == "".join(rec.get("words") or []):
            out["equal"] += 1
        else:
            out["differs"] += 1
            differs.append(rid)
    return {**{k: out[k] for k in ("equal", "differs", "empty")}, "differing_records": differs, "empty_records": empty}


def glyph_string_moves(before: dict, after: dict) -> dict:
    """The records whose glyph-string class moves between two censuses of the same records."""
    not_equal = {k: set(c["differing_records"]) | set(c["empty_records"]) for k, c in (("b", before), ("a", after))}
    return {"now_equal": sorted(not_equal["b"] - not_equal["a"]),
            "now_empty": sorted(set(after["empty_records"]) - set(before["empty_records"])),
            "now_differing": sorted(set(after["differing_records"]) - set(before["differing_records"]))}


SIGN_RE = re.compile(r"[A-Z]+[AEIOU][₂₃]?|[AEIOU][₂₃]?|\*\d+[A-Z]?")     # R687, R692, R698 and R705's sign test


def word_census(before: dict, after: dict) -> dict:
    """The standard damage filter's word types and tokens (R687/R692/R698: a hyphen, every part a sign, no lacuna in the
    glyph, none of '[', ']', '?', '+'; the token and glyph lists in step) and R705's lexicon (a hyphen, every part a
    sign), on R734's layer and on the new layer, with the types each loses and gains (R732's adoption census)."""
    def standard(corpus):
        c = collections.Counter()
        for rec in corpus.values():
            tw, gw = rec.get("transliteratedWords") or [], rec.get("words") or []
            if len(tw) != len(gw):
                continue
            for t, g in zip(tw, gw):
                if "-" in t and LACUNA not in g and not any(ch in t for ch in "[]?+") and \
                        all(s and SIGN_RE.fullmatch(s) for s in t.split("-")):
                    c[t] += 1
        return c

    def r705(corpus):
        c = collections.Counter()
        for rec in corpus.values():
            for t in rec.get("transliteratedWords") or []:
                if "-" in t and all(s and SIGN_RE.fullmatch(s) for s in t.split("-")):
                    c[t] += 1
        return c

    out = {}
    for name, fn in (("standard", standard), ("r705", r705)):
        a, b = fn(before), fn(after)
        out[name] = {"types": [len(a), len(b)], "tokens": [sum(a.values()), sum(b.values())],
                     "types_lost": sorted(set(a) - set(b)), "types_gained": sorted(set(b) - set(a)),
                     "tokens_moved": {t: [a.get(t, 0), b.get(t, 0)] for t in sorted(set(a) | set(b))
                                      if a.get(t, 0) != b.get(t, 0)}}
    return out


def _strip_lost(tok: str) -> str:
    """A label with its [?] parts and edge marks removed (a word with a lost sign keeps the word's gloss)."""
    parts = [p.lstrip("]").rstrip("[") for p in tok.split("-")]
    return "-".join(p for p in parts if p != LOST)


def translated_words_residue(base: dict, layer: dict, undo: dict, r731) -> dict:
    """R734's census, extended to step G6: every record's three token lists (none is expected out of step), and, in the
    records an earlier step corrected (F, G and G2 aside, which set translatedWords themselves), the tokens that step
    changed in place while translatedWords keeps the baseline's gloss: a relabel that keeps the site's gloss by design
    (step C, step G3), a word with a lost sign that keeps the word's gloss (steps G4, G5 and G6: its label without the
    [?] parts is the baseline's), or a stale gloss (none is expected). The census compares with the baseline, so it
    leaves out the records whose token lists an earlier step lengthened or shortened, and those of F, G and G2: of step
    G6's eight transliteration-only records it sees four (GO 2r, SY Za 1, SY Za 12, SY Za 8), not ZA 6a (step F), IO Za
    2 (G2), IO Za 11 and ARKH 4a (step A changed their lengths). g6_glosses() checks all eight against R734's layer."""
    fixes = {"*319": "*904", "*559": "*560"}
    g3_relabels = {(rid, before[0][0], after[0][0]) for rid, spec in r731.TEXT.items()
                   for _, fields, _, before, after in spec["edits"] if fields == TL and len(before) == len(after) == 1}
    out_of_step = sorted(rid for rid, rec in layer.items() if not in_step(rec))
    stale, design = {}, {"C": [], "G3": [], "G4": [], "G5": [], "G6": []}
    for rid, rec in layer.items():
        classes = [c for c in (rec.get("r710") or {}).get("corrections", []) if c not in ("H", "M")]
        if not classes or {"F", "G", "G2"} & set(classes):
            continue
        tw = without_h(rid, rec, undo)["transliteratedWords"]
        trw = rec.get("translatedWords") or []
        btw, btr = base[rid].get("transliteratedWords") or [], base[rid].get("translatedWords") or []
        if len(btw) != len(tw) or len(btr) != len(trw):
            continue
        idx = [i for i in range(len(tw)) if tw[i] != btw[i] and trw[i] == btr[i]]
        if not idx:
            continue
        kinds = []
        for i in idx:
            if re.sub(r"\*319|\*559", lambda m: fixes[m.group()], tw[i]) == btw[i]:
                kinds.append("C")
            elif (rid, btw[i], tw[i]) in g3_relabels:
                kinds.append("G3")
            elif "G6" in classes and _strip_lost(tw[i]) == btw[i]:
                kinds.append("G6")
            elif "G5" in classes and _strip_lost(tw[i]) == btw[i]:
                kinds.append("G5")
            elif "G4" in classes and _strip_lost(tw[i]) == btw[i]:
                kinds.append("G4")
            else:
                kinds.append(None)
        if None in kinds or len(set(kinds)) != 1:
            stale.setdefault("+".join(classes), []).append(rid)
        else:
            design[kinds[0]].append(rid)
    return {"records_out_of_step": out_of_step, "n_out_of_step": len(out_of_step),
            "stale_in_place": {k: sorted(v) for k, v in sorted(stale.items())},
            "n_stale_in_place": sum(len(v) for v in stale.values()),
            "kept_by_design": {k: sorted(v) for k, v in design.items()}}


def g6_glosses(pre: dict, layer: dict, pre_undo: dict, undo: dict) -> dict:
    """Step G6's transliteration-only edits (fields TL; records whose every edit is one) against R734's layer, token by
    token, step H's marks set aside: the edit's token holds the label it expects before G6 and the label it writes
    after; the glyph (words) and the gloss (translatedWords) are R734's; the label without its [?] parts is R734's (a
    word with a lost sign keeps the word's gloss, R731 step T); and nothing else in the three lists moves. Unlike
    translated_words_residue(), which compares with the baseline, this covers every such record."""
    out = {}
    for rid in sorted(TEXT):
        edits = TEXT[rid]["edits"]
        if not edits or any(fields != TL for _, fields, *_ in edits):
            continue
        a = {**without_h(rid, pre[rid], pre_undo), "words": pre[rid].get("words") or [],
             "translatedWords": pre[rid].get("translatedWords") or []}
        b = {**without_h(rid, layer[rid], undo), "words": layer[rid].get("words") or [],
             "translatedWords": layer[rid].get("translatedWords") or []}
        same_len = all(len(a[f]) == len(b[f]) for f in LISTS)
        idx = sorted({i for _, _, i, _, _ in edits})
        moved = sorted(i for i in range(len(a["transliteratedWords"])) if same_len and
                       any(a[f][i] != b[f][i] for f in LISTS))
        tokens = []
        for _, _, i, before, after in edits:
            got = [x["transliteratedWords"][i] if i < len(x["transliteratedWords"]) else None for x in (a, b)]
            ok = (same_len and got == [before[0][0], after[0][0]] and a["words"][i] == b["words"][i]
                  and a["translatedWords"][i] == b["translatedWords"][i] and _strip_lost(got[1]) == _strip_lost(got[0]))
            tokens.append({"token": i, "r734": got[0], "r735": got[1],
                           "gloss": b["translatedWords"][i] if i < len(b["translatedWords"]) else None, "kept": ok})
        out[rid] = {"tokens": tokens, "only_these_move": moved == idx}
    return {"records": sorted(out), "edits": out,
            "all_kept": bool(out) and all(t["kept"] for e in out.values() for t in e["tokens"])
            and all(e["only_these_move"] for e in out.values())}


def annotation_counts(layer: dict) -> dict:
    ann = [r.get("r710") or {} for r in layer.values()]
    return {"open_variants": sum(len(a.get("open_variants", [])) for a in ann),
            "open_variant_records": sum(1 for a in ann if a.get("open_variants")),
            "resolved_variants": sum(len(a.get("resolved_variants", [])) for a in ann),
            "resolved_variant_records": sum(1 for a in ann if a.get("resolved_variants")),
            "flags": sum(len(a.get("flags", [])) for a in ann),
            "flag_records": sum(1 for a in ann if a.get("flags"))}


def notes_up_to(r710, with_r735: bool) -> dict:
    """R729's to R734's NOTES (keys prefixed by their round), and R735's (unprefixed) when asked."""
    notes = {**{f"R729 {k}": v for k, v in r710.r729.NOTES.items()},
             **{f"R730 {k}": v for k, v in r710.r730.NOTES.items()},
             **{f"R731 {k}": v for k, v in r710.r731.NOTES.items()},
             **{f"R732 {k}": v for k, v in r710.r732.NOTES.items()},
             **{f"R734 {k}": v for k, v in r710.r734.NOTES.items()}}
    return {**notes, **NOTES} if with_r735 else notes


def r734_layer_census(base: dict, build: dict, pre: dict, pre_undo: dict, r710) -> dict:
    """R734's layer against the final build: the records that differ, those R729-R734's notes and variants leave
    unexplained, and the R735 notes that name them."""
    old = census(base, build, pre, pre_undo, notes_up_to(r710, False), SOURCE_ROUNDS_R734)
    new = census(base, build, pre, pre_undo, notes_up_to(r710, True), SOURCE_ROUNDS)
    return {"differs": len(old["differs"]), "equal_to_build": old["equal_to_build"],
            "unexplained_by_r728_r734": old["unexplained"],
            "explained_by_r735": {rid: [k for k in new["differs"][rid]["explained_by"] if k in NOTES]
                                  for rid in old["unexplained"]},
            "unexplained_with_r735": new["unexplained"]}


# ---------------------------------------------------------------------------- main

def _jsonable(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    w("=" * 78)
    w("R735 -- PR #14'S FINAL BUILD AND THE CURRENT CORPUS: STEP G6, AS DATA (post hoc)")
    w("=" * 78)
    w()
    w(f"ANSWERS  the user's answers of 2026-11-04: Q1 {ANSWERS['Q1']}, Q2 {ANSWERS['Q2']}")
    bad = guards(base)
    anchored = [rid for rid in sorted(TEXT) if not TEXT[rid]["after_steps"]]
    w(f"GUARDS   {len(anchored)} baseline-anchored G6 records ({', '.join(anchored)}): "
      f"{'all hold' if not bad else 'FAIL: ' + '; '.join(bad)}; the {len(TEXT) - len(anchored)} others are guarded "
      f"inside R710's build")
    if bad:
        raise SystemExit("the baseline differs from the tokens R735 was written against")
    r710 = _load_mod("r710_for_r735", "analysis/r710_current_corpus.py")
    r731, r732 = r710.r731, r710.r732
    _, layer, log, *_ = r710.build()
    pre, pre_log = r710.build(with_r735=False)[1:3]                 # R734's layer
    undo, pre_undo = h_undo(log.rows), h_undo(pre_log.rows)
    rows_g6 = [r for r in log.rows if r[1] == "G6"]
    by_change = collections.Counter(c for spec in TEXT.values() for c in spec["changes"])
    w(f"STEP G6  {len(TEXT)} records, {len(rows_g6)} rows; records by change group: " + ", ".join(
        f"{k} {v}" for k, v in sorted(by_change.items())))
    for rid in sorted(TEXT):
        for _, _, kind, locus, before, after, _ in [r for r in rows_g6 if r[0] == rid]:
            w(f"  {rid:<12} {kind:<38} {locus:<36} '{before}' -> '{after}'".replace("\n", "/").replace(LACUNA, "#"))
        w(f"               {', '.join(TEXT[rid]['changes'])}; tokens {len(pre[rid].get('words') or [])} -> "
          f"{len(layer[rid].get('words') or [])}")
    w()
    hr = step_h_rows(pre_log.rows, log.rows, pre_log.held, log.held, r732.EDGE_REF)
    inner = inner_losses(log.rows, r732.EDGE_REF)
    w(f"STEP H   R732's rule, unchanged: rows {hr['r734_rows']} -> {hr['r735_rows']}; edge marks "
      f"{len(hr['edge_r734'])} -> {len(hr['edge'])} (EDGE_ROWS_R735: {hr['edge_as_recorded']})")
    w(f"         {len(hr['gone'])} rows go with step G6: " +
      "; ".join(f"{a} {i} {b} -> {c}" for a, i, b, c in hr["gone"]))
    w(f"         {len(hr['added'])} rows come with it: " + ("; ".join(f"{a} {i} {b} -> {c}"
                                                                for a, i, b, c in hr["added"]) or "none"))
    w("         rows that move: " + ("; ".join(f"{a} {b} -> {c}: token {i} -> {j}" for a, b, c, i, j in hr["moved"])
                                     or "none"))
    w(f"         withheld marks (R731's wide line) {hr['withheld'][0]} -> {hr['withheld'][1]}; labels that move: " +
      (", ".join(f"{k} {a} -> {b}" for k, (a, b) in hr["withheld_labels_moved"].items()) or "none"))
    w("         rows by R731's rule with a [?] inside a word: " + ", ".join(f"{a} {i}" for a, i in inner) +
      f" (R732's INNER_LOSSES: {sorted(inner) == sorted(INNER_LOSSES)})")
    if not hr["edge_as_recorded"] or sorted(inner) != sorted(INNER_LOSSES) or \
            sorted(INNER_LOSSES) != sorted(r732.INNER_LOSSES) or \
            sorted(set(EDGE_ROWS_R735) - {("GO2r", 15)}) != sorted(r732.EDGE_ROWS):
        raise SystemExit("step H's edge marks or inner losses are not the recorded ones")
    w()
    ls_pre, ls = lost_sign_census(pre), lost_sign_census(layer)
    w(f"LOST SIGNS tokens with a [?] outside a complex sign: {ls_pre['tokens']} in {ls_pre['records']} records -> "
      f"{ls['tokens']} in {ls['records']} ({ls['by_position']}); uncounted gaps keep their [?] and carry the flag: "
      f"{ls['uncounted_gaps_hold']} (" + ", ".join(f"{r} {i} {t}" for r, i, t, *_ in ls["uncounted_gaps"]) + ")")
    if not ls["uncounted_gaps_hold"]:
        raise SystemExit("an uncounted gap is not as recorded")
    gs_pre, gs = glyph_string_census(pre), glyph_string_census(layer)
    gs_moves = glyph_string_moves(gs_pre, gs)
    w(f"GLYPH STRINGS parsedInscription equal to the concatenated glyph tokens / differs / empty: {gs_pre['equal']} / "
      f"{gs_pre['differs']} / {gs_pre['empty']} -> {gs['equal']} / {gs['differs']} / {gs['empty']}; "
      + "; ".join(f"{k.replace('_', ' ')}: {', '.join(v) or 'none'}" for k, v in gs_moves.items()))
    wc = word_census(pre, layer)
    for name, label in (("standard", "standard damage filter (R687/R692/R698)"), ("r705", "R705's lexicon")):
        c = wc[name]
        w(f"WORDS    {label}: {c['types'][0]} types / {c['tokens'][0]} tokens -> {c['types'][1]} / {c['tokens'][1]}; "
          f"types lost: {', '.join(c['types_lost']) or 'none'}; gained: {', '.join(c['types_gained']) or 'none'}; "
          f"tokens moved: " + (", ".join(f"{t} {a} -> {b}" for t, (a, b) in c["tokens_moved"].items()) or "none"))
    res = translated_words_residue(base, layer, undo, r731)
    w(f"TRANSLATEDWORDS records out of step: {res['n_out_of_step']}; stale glosses: {res['n_stale_in_place']}; kept by "
      f"design (against the baseline, in the records whose token lists keep the baseline's lengths, F, G and G2 "
      f"aside): " + "; ".join(f"{k} {', '.join(v)}" for k, v in res["kept_by_design"].items()))
    if res["n_out_of_step"] or res["n_stale_in_place"]:
        raise SystemExit("a record's token lists are out of step, or a gloss is stale")
    g6g = g6_glosses(pre, layer, pre_undo, undo)
    w(f"         step G6's transliteration-only edits against R734's layer: {len(g6g['records'])} records, each token "
      f"with R734's glyph and gloss and nothing else moving: {g6g['all_kept']} (" + "; ".join(
          f"{rid} {t['token']} {t['r734']} -> {t['r735']} '{t['gloss']}'" for rid, e in g6g["edits"].items()
          for t in e["tokens"]) + ")")
    if not g6g["all_kept"]:
        raise SystemExit("a step G6 transliteration edit moved a glyph or a gloss, or more than its token")
    w()
    ann_pre, ann = annotation_counts(pre), annotation_counts(layer)
    n_ov = sum(len(v) for v in OPEN_VARIANTS.values())
    w(f"OPEN VARIANTS (R735: {n_ov} in {len(OPEN_VARIANTS)} records; not applied):")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            lay = f"; layer, step {v['layer']['step']}: {' '.join(v['layer']['reading'])}" if "layer" in v else ""
            w(f"  {rid:<11} {v['locus']}: {v['baseline']} (kept) / {v['alternative']} ({v['status']}{lay})")
    w("RESOLVED (variants step G6 settles): " + ("; ".join(
        f"{rid} {e['decision']}" for rid, es in RESOLVED_VARIANTS.items() for e in es) or "none"))
    w("LAYER UPDATES: " + "; ".join(f"{u['record']} {u['match']['locus']}" + (" (pops its 'layer' entry)"
                                                                            if u.get("pop") else "")
                                    for u in LAYER_UPDATES))
    w(f"FLAGS    {', '.join(sorted(FLAGS))}")
    w(f"LAYER    open variants {ann_pre['open_variants']} in {ann_pre['open_variant_records']} records -> "
      f"{ann['open_variants']} in {ann['open_variant_records']}; resolved {ann_pre['resolved_variants']} -> "
      f"{ann['resolved_variants']} (in {ann['resolved_variant_records']} records); flags {ann_pre['flags']} on "
      f"{ann_pre['flag_records']} records -> {ann['flags']} on {ann['flag_records']}")
    layer_json = json.dumps(layer, ensure_ascii=False, indent=0) + "\n"           # R710's serialisation
    committed = CURRENT.exists() and CURRENT.read_text(encoding="utf-8") == layer_json
    layer_sha = hashlib.sha256(layer_json.encode("utf-8")).hexdigest()
    pre_sha = hashlib.sha256((json.dumps(pre, ensure_ascii=False, indent=0) + "\n").encode("utf-8")).hexdigest()
    w(f"         R710's build sha256 {layer_sha[:16]}... (R734's layer {pre_sha[:16]}...); the committed layer is this "
      f"build: {committed}")
    w()
    notes = notes_up_to(r710, True)
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    if final_build_present():
        build = read_final_build(FINAL_BUILD)
        blob = git_blob(FINAL_BUILD.read_bytes())
        check = build_check(layer, build, undo, notes)
        cen = census(base, build, layer, undo, notes)
        cen_pre = r734_layer_census(base, build, pre, pre_undo, r710)
        if (blob != FINAL_BUILD_BLOB or check["unexplained"] or cen["unexplained"]
                or check["equal_to_build"] != G6_EQUAL_TO_BUILD or not check["other_fields_as_recorded"]
                or cen_pre["unexplained_by_r728_r734"] != R735_EXPLAINS_ON_R734_LAYER
                or cen_pre["unexplained_with_r735"]):
            raise SystemExit("the layer differs from the final build where nothing explains it")
    else:
        w(f"FINAL BUILD not present ({FINAL_BUILD.name}, sha256 {FINAL_BUILD_SHA256[:16]}...); the recorded check "
          f"stands")
        check, cen, cen_pre = prev.get("build_check"), prev.get("census"), prev.get("census_r734_layer")
    if check:
        w(f"FINAL BUILD {FINAL_BUILD_HEAD} (sha256 {FINAL_BUILD_SHA256[:16]}..., git blob {FINAL_BUILD_BLOB[:12]}): "
          f"step G6's records equal to it: {', '.join(check['equal_to_build']) or 'none'}; the other "
          f"{len(check['text']) - len(check['equal_to_build'])} differ, each explained; other fields it moves in G6's "
          f"records are the recorded ones: {check['other_fields_as_recorded']}")
    if cen:
        w(f"CENSUS   the layer's text differs from the final build in {len(cen['differs'])} records (step H's marks "
          f"set aside); {len(cen['build_changes_baseline'])} of them are records the build changes; equal: "
          f"{cen['equal_to_build']}")
        for k, v in sorted(cen["by_class"].items()):
            w(f"  classes {k}: {len(v)}")
        w(f"  unexplained: {', '.join(cen['unexplained']) or 'none'}")
    if cen_pre:
        w(f"R734'S LAYER against the final build: {cen_pre['differs']} records differ, {cen_pre['equal_to_build']} "
          f"equal; unexplained by R728-R734's notes and variants: "
          f"{', '.join(cen_pre['unexplained_by_r728_r734']) or 'none'}; with R735's notes: "
          f"{', '.join(cen_pre['unexplained_with_r735']) or 'none'}")
    w()
    for k, note in NOTES.items():
        w(f"NOTE {k}: {note['note']}")
    result = {"round": "r735", "post_hoc": True,
              "final_build": {"head": FINAL_BUILD_HEAD, "sha256": FINAL_BUILD_SHA256, "git_blob": FINAL_BUILD_BLOB},
              "decisions": "the user's answers of 2026-11-04 to R735's two questions: Q1 B (where Younger reads an "
                           "unread sign and GORILA writes the word into the break, a hyphen GORILA V's index counts as "
                           "a sign, V 137 item 2, the transliteration takes the [?]: SY Za 1 JA-[?], ARKH 4a .4-5 "
                           "PI-TI-NE-A-[?], IO Za 2 .2 I-[?]-[?]; glyph and gloss kept; change group R735-13; no open "
                           "variant of Q1's is added; IO Za 2's R731 'layer' entry gives way to R735's LAYER_UPDATES "
                           "entry, its GORILA DA variant stays); Q2 A (LinA keeps its decisions at all five places "
                           "where commits 9-23 write otherwise: parsedInscription's lost-sign notation, '[?]' for the "
                           "three uncounted gaps, KH 94's split, TL Za 1's parsedInscription, the two transcription "
                           "removals; a later round may revisit if upstream merges PR #14); the plan's ADOPT items "
                           "(R735-01..08), adopted under every answer by LinA's rules",
              "answers": ANSWERS,
              "text": TEXT, "open_variants": OPEN_VARIANTS, "resolved_variants": RESOLVED_VARIANTS,
              "layer_updates": LAYER_UPDATES, "resolution_updates": RESOLUTION_UPDATES, "flags": FLAGS, "notes": NOTES,
              "uncounted_gaps": UNCOUNTED_GAPS, "edge_rows": EDGE_ROWS_R735, "inner_losses": INNER_LOSSES,
              "outside": OUTSIDE, "census_summary": CENSUS_SUMMARY,
              "g6_rows": [list(r) for r in rows_g6],
              "g6_records": {rid: {f: layer[rid].get(f) for f in TEXT_FIELDS} for rid in sorted(TEXT)},
              "step_h": {**hr, "inner_losses": inner},
              "lost_signs": {"r734": ls_pre, "r735": ls},
              "glyph_strings": {"r734": gs_pre, "r735": gs, "moves": gs_moves},
              "word_census": wc, "translated_words": res, "translated_words_g6": g6g,
              "annotations": {"r734": ann_pre, "r735": ann},
              "build_check": check, "census": cen, "census_r734_layer": cen_pre,
              "layer": {"sha256": layer_sha, "committed": committed, "r734_sha256": pre_sha, **ann},
              "input_hashes": {"baseline": text_sha(BASELINE),
                               "r735_module": text_sha(ROOT / "analysis" / "r735_pr14_final_errata.py")}}
    result = _jsonable(result)                                            # tuples as lists, as the report stores them
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
