"""
R734 -- GORILA V'S CORRIGENDA, DUPLICATE RECORDS AND R732'S MECHANICAL LEADS, AS DATA (post hoc)
=================================================================================================

Why. R732 left leads (KN Zc 6's line breaks, KAM Zb 1's parsedInscription, Younger's HT 26 b.3 KI+ME and THE Zb 11, a
notation for a gap of unknown length, a full census of GORILA V's corrigenda, of which R732's reviews had found two rows
by sampling) and a structural question, which the user decided on 2026-10-23: KH 79 holds KH 79+89's signs a second
time, and its token lists are emptied. Three investigations (I1, the whole table of GORILA V's corrigenda, pp. 70-80,
382 rows; I2, records that hold another record's signs a second time; I3, R732's mechanical leads), a synthesis (twelve
change groups R734-01..12 and precedents P1-P16), the user's decisions of 2026-10-24 (Q1 A, Q2 A, Q3 B, Q4 A, Q5 B, Q6
B, Q7 A; Q5 B is not the synthesis's recommendation), an apparatus builder for decision Q5 B and three sceptics (S1, S2,
S3: 128 items, 92 confirmed, 36 corrected, none refuted) decide how the current corpus treats them. This module records
the outcome as data. R710's build applies it behind build(with_r734): it forks a third time, after step G4 (a copy runs
R732's tail exactly as before, which gives the inherited annotations), then runs step G5, R732's step H unchanged and
R734's annotation pass.

What is recorded.
  TEXT (step G5, after G4 and before H), 18 records in R732's format: each names the R734 change groups, the earlier
    steps that touched it and the tokens its edits expect; glyph strings change by named fragments that occur exactly
    once; every record ends with its three token lists in step.
    R734-01  GORILA V's corrigenda that Younger shares, against every field of the record: MA 6a .1 35 -> 45 (GORILA V
             75; this settles R732's open variant) and HT 128a .4's entry ]GRA 1 (GORILA V 74), on a token line of its
             own (P11).
    R734-02  KN Zc 6's line breaks: the break after *34-TI-RI that GORILA IV 121, GORILA V's loci and the record's
             transcription print, and none before NI-JA-NU, which no source prints (R732-06's class).
    R734-03  KAM Zb 1's parsedInscription writes the token's three lacunae for the two divider glyphs R732-13's token
             replaced (decision Q2 A of 2026-10-21; P7).
    R734-04  KH 79's three token lists are emptied (the user's decision of 2026-10-23); the record, its flags and the
             site's glyph strings stay.
    R734-05  the other joins, emptied by the KH 79 rule (decision Q1 A): HT Wa 1733, KH Wc 2096, 2091, 2092 and 2089.
    R734-06  one object under two numbers, emptied by the KH 79 rule (decision Q1 A): PE Wy 5, KN Wb 50 and 51, MY Zf 1
             and FO Zc 1; MY Zf 2's transliteration and gloss, the Linear B glyph itself, take the label AI (decision Q2
             A).
    R734-07  HT 9b .1 WA-JA-PI-[?]: GORILA V 71's count of one illegible sign, which Younger's hyphenated '-[ ]' places
             in the word (decision Q6 B).
    R734-10  KN Wa 51's token becomes the editions' unread sign [?] (S2's correction, with S3's concurrence: the first
             edition prints vestiges and offers MI only as 'not incompatible with the remains', Younger an unread sign;
             MI is an open variant).
  Step H: R732's, unchanged (R731's rule with R732-04's edge marks). G5 removes the rows on KH 79 (token 2) and HT 9b
    (token 3), moves HT 128a's MA-RI[ row from token 26 to 29 and adds one withheld mark (HT 128a's GRA): 613 rows, 111
    withheld marks; R732's EDGE_ROWS and INNER_LOSSES do not move.
  OPEN_VARIANTS (sources 'R734:'): R734-08, GORILA V's corrigenda against Younger, the layer keeping its reading (22 in
    20 records); R734-09, Younger's letters KI+ME against his own number (HT 26b, HT 127b); R734-10, the keepers (KN Wa
    51, MY Zf 2, PE Zg 5); Younger's commentary on HT 9b's traces (S1); and, by decision Q5 B, the editions'
    alternatives (61: GORILA V's corrigenda apparatus, three apparatus readings in rows of other classes and R732's
    sampled alternatives, converted).
  RESOLVED_VARIANTS: R732's MA 6a variant (35 against Younger's 45), which step G5 settles; a new form that matches
    R732's variant by its locus and its 'R732:' source prefix (R732's variants are not R654 decisions).
  FLAGS (R734-11 and the sceptics): duplicate_record on each record emptied under decision Q1 A and KH 79's
    duplicate_record_emptied (after R732's flag, P10); concordance_uncertain on THE Zb 13 (Younger's THE Zb 11);
    reading_unsupported on HT 60 (decision Q7 A); uncounted_gap on PR Za 1, PK Za 12, KH 94 and PE 2 (decision Q4 A).
  NOTES (R734-12): the corrigenda census and its positive control, the editions' alternatives (decision Q5 B), GORILA
    I-IV's apparatus as a later census, HT 8a/8b's tabular re-layout, records hygiene, blank rows, the duplicate rule
    and census, the glyph strings of emptied records, MY Zf 1/2, PE Wy 5/PE Zg 5, KN Wa 51/KN Wb 51, lost signs, breaks
    after numerals, Younger's letters and numbers, leads, what R734 supersedes, step H, and where the layer and PR #14's
    build differ on purpose.
  LAYER_UPDATES: none (decision Q4 A moves no token that an inherited 'layer' entry reads).
Census (main()): the baseline-anchored guards; the G5 rows; step H on R732's layer and on R734's; the emptied records
  and their keepers (every legible sign of an emptied record is in its keeper, the one recorded exception aside); the
  lost-sign tokens and the uncounted gaps; the glyph-string census (the emptied records apart: they keep the site's
  strings); the word census (the standard damage filter and R705's lexicon); translatedWords; the annotations; the
  corrigenda census (LINA_R734_INPUTS, where present); every record whose text differs from PR #14's build
  (LINA_PR14_BUILD), each explained. main() reads build() and build(with_r734=False) (R732's layer) and the change logs
  of both. The report records this module's text sha256 (input_hashes), so that its test fails when the report is older
  than the tables.

Claim ceiling. Errata of the digital transcription against its printed editions and its own fields, the user's decisions
on duplicate records and writing conventions, and bookkeeping of open variants and flags. No reading, value, name or
affiliation beyond the listed, individually sourced corrections. GORILA (© École française d'Athènes) is cited by page;
no image is committed. Post hoc: nothing here was pre-registered.
Usage: r734_corrigenda_duplicates_errata.py (the PR build is read from LINA_PR14_BUILD, default
data/intake/local/lineara_pr14/LinearAInscriptions.js; the corrigenda census table from LINA_R734_INPUTS, default
data/intake/local/r734, its I1_corrigenda folder; each is used when it exists, and the recorded values stand where it is
absent). Standard library only; deterministic.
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
OUT_DIR = ROOT / "reports" / "r734"
OUT_JSON = OUT_DIR / "corrigenda_duplicates_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r734_corrigenda_duplicates_errata_results.txt"
BUILD = Path(os.environ.get("LINA_PR14_BUILD", ROOT / "data" / "intake" / "local" / "lineara_pr14" /
                            "LinearAInscriptions.js"))
BUILD_SHA256 = "2e191de5846ce51a087f9f44ce06536b2c05f381477691522c56fcd6a48a1a3f"     # R728's build of PR #14
INPUTS = Path(os.environ.get("LINA_R734_INPUTS", ROOT / "data" / "intake" / "local" / "r734"))
CORRIGENDA_TSV = INPUTS / "I1_corrigenda" / "classified_rows.tsv"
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


def both(old: str, new: str) -> dict:
    """The same fragment replacement in parsedInscription and transcription."""
    return {"parsedInscription": [(old, new)], "transcription": [(old, new)]}


def show(tokens: list) -> str:
    return " ".join(tokens).replace(DIVIDER, "DIVIDER")


# ---------------------------------------------------------------------------- step G5: the text corrections
# R732's format: record -> changes: the R734 change ids; after_steps: the correction classes earlier steps logged for it
# (M aside), checked when G5 runs; edits: [(kind, fields, index, [before tuples], [after tuples])], one tuple entry per
# field, run in order, each index the one the lists have when the edit runs; strings: {field: [(old fragment, new
# fragment[, kind])]}; string_kind: the log kind of the string rows whose fragment names none (default 'glyph_string');
# ref: the sources, short; evidence: what they show. An emptied record's edit replaces its whole token lists by nothing;
# its glyph strings keep the site's text (the user's words for KH 79, P14). The tables below are the synthesis's sketch
# composed under the user's decisions of 2026-10-24, with the three sceptics' corrections applied as they wrote them and
# GORILA's underdot written U+0323 throughout (S3's normalisation).
# ---- the glyphs step G5 names (lineara.xyz's code points, as the layer stores them)
B043 = "\U00010041"   # LINEAR B SYLLABLE B043 A3: MY Zf 2's glyph (Unicode's Linear A block has no AB 43)
N1 = "\U00010107"
N4 = "\U0001010A"
N5 = "\U0001010B"
N30 = "\U00010112"
N40 = "\U00010113"
DA = "\U00010600"
PA = "\U00010602"
DI = "\U00010606"
A = "\U00010607"
NI = "\U0001061D"
TI = "\U00010620"
JE = "\U00010627"
RI = "\U0001062D"
TA = "\U00010633"
KI = "\U00010638"
MI = "\U0001063B"     # LINEAR A SIGN AB073: MI
KU = "\U00010642"
GRA = "\U00010649"    # LINEAR A SIGN AB120: GRA
X164 = "\U00010650"   # LINEAR A SIGN AB164
X301 = "\U00010655"   # LINEAR A SIGN A301
OLE = "\U00010656"    # LINEAR A SIGN A302: OLE
X306 = "\U0001065A"   # LINEAR A SIGN A306
X307 = "\U0001065B"   # LINEAR A SIGN A307
A529 = "\U000106C9"   # LINEAR A SIGN A529: the site's SI+SE
A566 = "\U000106E6"   # LINEAR A SIGN A566: the site's *86+*188
GRAKU = "\U000106F2"  # LINEAR A SIGN A579: GRA+KU
HIDEB = "\U00010705"  # LINEAR A SIGN A602: HIDE+B (*180+B)
FJ = "\U00010746"     # LINEAR A SIGN A707 J: the fraction 1/2

TEXT = {
    "MA6a": {
        "changes": ["R734-01"], "after_steps": [],
        "edits": [("numeral_as_editions", LISTS, 4, [(N30 + N5, "35", "35")], [(N40 + N5, "45", "45")])],
        "strings": both(HIDEB + N30 + N5, HIDEB + N40 + N5),
        "string_kind": "numeral_as_editions",
        "ref": "GORILA V 75 (corrigenda to I 275, the first MA 6a row: facsimile with four stippled tens, normalised "
               "copy four tens and 3+2 units, tabular copy '45'); Younger MA 6 ('a.1 *180+B {*602} 45'); against "
               "GORILA I 275 ('*180+B 35') and every field of the record",
        "evidence": "GORILA V's corrigendum and Younger read 45 against every field's 35 (R715's numeral class, as "
                    "R732's ZA 22 .4 6 -> 7 from GORILA V 79). The token takes 45, and both glyph strings take it. "
                    "This settles R732's open variant (35 against Younger's 45; RESOLVED_VARIANTS). I1 verification "
                    "V22, V33, V39, V41"},
    "HT128a": {
        "changes": ["R734-01"], "after_steps": ["G3"],
        "edits": [("entry_both_editions_print", LISTS, 23,
                   [(GRAKU, "GRA+KU", "grain")],
                   [(LACUNA + GRA + LACUNA, "GRA", "grain"), (N1, "1", "1"), (NL, NL, NL),
                    (GRAKU, "GRA+KU", "grain")])],
        "strings": {"parsedInscription": [
                        (DI + LACUNA + NL + GRAKU + N4,
                         DI + LACUNA + NL + LACUNA + GRA + LACUNA + N1 + NL + GRAKU + N4)],
                    "transcription": [(NL + LACUNA + GRAKU + N4, NL + LACUNA + GRA + LACUNA + N1 + GRAKU + N4)]},
        "string_kind": "entry_both_editions_print",
        "ref": "GORILA V 74 (corrigenda to I 221, row HT 128a.4: normalised ']⌞GRA⌟ !' with the unit underdotted, "
               "tabular ']⌞GRA⌟ 1': a new first entry of line .4; the second .4 row is 'MA RỊ['); V 274 (']120[', "
               "class B, a damaged GRA, at HT 128a.2.4, the .4 underdotted; A 579 GRA+KU still at HT 128a.2.3.4, so "
               "the corrigendum adds an entry and does not replace ']GRA+KU 4'); Younger HT 128 ('a.4 GRA [+ • ] | 1' "
               "before 'a.4 GRA+KU {*579} | 4'); GORILA I 221 ('.4 ]GRA+KU 4 MA RI[', no entry before GRA+KU) and I "
               "220 (the drawing has strokes at the left of line .4 that I 221 does not transliterate); the record's "
               "transcription (a lacuna before GRA+KU at the start of line 4)",
        "evidence": "GORILA V's corrigendum and Younger both print a damaged GRA with 1 at the start of line .4, "
                    "before GRA+KU 4, and every field of the record lacks the entry. GORILA V's index keeps GRA+KU "
                    "at .4 (A 579 at HT 128a.2.3.4), so the entry is new and not a reading of GRA+KU 4. The lists "
                    "gain GRA (glyph LACUNA GRA LACUNA: the break V prints before it and the damage V 274 files as "
                    "']120[', Younger's '[+ • ]', as the layer writes HT 139's and KN 28a's damaged GRA) and 1, "
                    "glossed 'grain' and '1'. The label is GORILA V's simple GRA, as the layer writes token 7, where "
                    "Younger also prints 'GRA[+ • ]': his lost ligatured element is P13's sign-versus-complex-sign "
                    "difference, unrecorded (NOTES['leads (R734)']). The entry takes a token line of its own: the "
                    "record's token lines are Younger's rows one for one (a.1 *326 •, a.1 PA-RA •, a.1-2 "
                    "TU-RU-NU-SE-ME GRA 10, ..., a.3 DI[, a.4 GRA+KU 4, a.4 MA-RI[), not physical lines (GORILA I "
                    "221 has GRA+KU 4 and MA-RI[ on one line .4), and Younger prints 'a.4 GRA [+ • ] | 1' as a row "
                    "of its own, as V 74's tabular copy does (P11). parsedInscription follows the token lines; the "
                    "transcription keeps the physical line. Step H leaves the logogram unmarked (R731's wide line; "
                    "one more withheld mark), and its MA-RI[ row moves from token 26 to 29. 29 -> 32 tokens. I1 "
                    "verification V3, V38, V41"},
    "KNZc6": {
        "changes": ["R734-02"], "after_steps": ["G4"],
        "edits": [("line_break_as_editions", LISTS, 1,
                   [(A + DI + DA + KI + TI + PA + KU, "A-DI-DA-KI-TI-PA-KU", "A-DI-DA-KI-TI-PA-KU"),
                    (DIVIDER, DIVIDER, DIVIDER), (NL, NL, NL)],
                   [(NL, NL, NL), (A + DI + DA + KI + TI + PA + KU, "A-DI-DA-KI-TI-PA-KU", "A-DI-DA-KI-TI-PA-KU"),
                    (DIVIDER, DIVIDER, DIVIDER)])],
        "strings": {"parsedInscription": [(RI + A, RI + NL + A), (KU + DIVIDER + NL + NI, KU + DIVIDER + NI)]},
        "string_kind": "line_break_as_editions",
        "ref": "GORILA IV 121 (normalised '.1 *34 TI RI', '.2 A DI DA KI TI PA KU · NI JA NU '', '.3 JU ... ZU ''); "
               "GORILA V 199 (34-37-53 at KN Zc 6.1), 158 (08-07-01-67-37-03-81 at .2) and 194 (30-57-55 at .2); the "
               "record's transcription (breaks after RI and after NI-JA-NU's divider); Younger KN Zc 6 (no lineation: "
               "'3 circular registers'); the R732 sceptic's tested edit (S4)",
        "evidence": "GORILA prints three lines and V's index puts *34-TI-RI on .1 and A-DI-DA-KI-TI-PA-KU and "
                    "NI-JA-NU on .2. After R732-05's split, the lists and parsedInscription still carry the joined "
                    "token's line break, after the first divider (before NI-JA-NU), and none after *34-TI-RI. "
                    "Younger prints no lines, so no source contradicts GORILA. The break moves; parsedInscription "
                    "then equals the transcription and the glyph tokens. 9 tokens stay 9; step H's row and R732's "
                    "INNER_LOSSES entry stay at token 7"},
    "KAMZb1": {
        "changes": ["R734-03"], "after_steps": ["G4"],
        "edits": [],
        "strings": {"parsedInscription": [(DIVIDER + LACUNA + DIVIDER, LACUNA + LACUNA + LACUNA)]},
        "string_kind": "unread_signs_not_dividers",
        "ref": "Younger KAM Zb 1 ('NU-RO •-•-•', the bullets underlined and joined by hyphens: three unread signs), "
               "the only edition held; R732-13 (the user's decision of 2026-10-21, Q3 a: the token [?]-[?]-[?], glyph "
               "three lacunae) and its SY Zb 7 entry (both glyph strings gain the lacuna, 'so that parsedInscription "
               "equals the glyph token'); the user's decision of 2026-10-21 (Q2 A: parsedInscription completes the "
               "lost-sign notation and drops text the token lists no longer hold); R732's NOTES['leads (R732)'] and "
               "its sceptic (an optional fragment would align it); I3's census (KAM Zb 1 is the only record whose "
               "parsedInscription keeps divider glyphs that are not part of the site's lost-sign notation: LACUNA "
               "DIVIDER LACUNA, or LACUNA DIVIDER DIVIDER LACUNA for PK Za 11's two lost signs)",
        "evidence": "The two divider glyphs of parsedInscription are the site's conversion of two of Younger's three "
                    "unread signs (its DIVIDER LACUNA DIVIDER renders 'NU-RO •-•-•'); R732-13 turned the two divider "
                    "tokens into the one token [?]-[?]-[?] (glyph three lacunae), so no divider is left in the token "
                    "lists. Unlike the site's LACUNA DIVIDER LACUNA, which the layer keeps as its notation for one "
                    "lost sign and R732-12 completes (HT 29, PH 1a, HT 93a, HT 115b), DIVIDER LACUNA DIVIDER is no "
                    "lost-sign notation: read as written it is two dividers around a lacuna. Under Q2 A, "
                    "parsedInscription drops the dividers the lists no longer hold and writes the three lost signs "
                    "as the token's three lacunae, as R732-13 wrote SY Zb 7's unread sign; it then equals the "
                    "concatenated glyph tokens. The transcription keeps the site's text, and no token list changes"},
    "KH79": {
        "changes": ["R734-04"], "after_steps": ["G4"],
        "edits": [("duplicate_record_emptied", LISTS, 0,
                   [(LACUNA, LACUNA, LACUNA), (NL, NL, NL), (LACUNA + PA + DA + LACUNA, "PA-DA", "PA-DA"), (NL, NL, NL),
                    (LACUNA, LACUNA, LACUNA)],
                   [])],
        "strings": {},
        "ref": "GORILA III 95 (KH 79 ']-PA DA['); GORILA V 38-39 (KH 79+89, .3 ]-PA-DA-NI; KH 79 is the lower-left "
               "fragment); GORILA V 3 (Addenda, avant-propos: 'Les trois raccords affectant des pièces déjà éditées "
               "en tout (HT Wa 1733+1845) ou en partie (KH 79+89 et KH Wc 2044+fr.) dans un des volumes précédents "
               "ont été traités comme de nouveaux textes'), V 8 n. 1 and V 10; Younger KH 79+89 and KH 89 ('see KH "
               "79'); the user's decision of 2026-10-23 ('Empty KH 79's token lists ...; keep the record and its "
               "flag; glyph strings as the site has them')",
        "evidence": "KH 79's signs, ]PA-DA[, are line .3's first two signs of the join KH 79+89, which the layer "
                    "also holds (KH79+89 token 6 ]PA-DA-NI). By the user's decision the three token lists become "
                    "empty. The record, R732's flag and the site's glyph strings stay. Step H's row for token 2 "
                    "goes, and R732's G4 row stays as history"},
    "HTWa1733": {
        "changes": ["R734-05"], "after_steps": [],
        "edits": [("duplicate_record_emptied", LISTS, 0, [(X301, "*301", "*301")], [])],
        "strings": {},
        "ref": "GORILA II 58 (Wa 1733, HM 435.110); GORILA V 14 (HT Wa 1733 + 1845, HM 435.110 + HM Ac, sign 301); "
               "GORILA V 3 (Addenda, avant-propos: 'Les trois raccords affectant des pièces déjà éditées en tout (HT "
               "Wa 1733+1845) ou en partie (KH 79+89 et KH Wc 2044+fr.) dans un des volumes précédents ont été "
               "traités comme de nouveaux textes'), V 8 n. 1 and V 10; Younger HT Wa 1845+1733 and HT Wa 1725-1739",
        "evidence": "one of the two fragments of the nodule HT Wa 1733+1845, which the layer holds as HTWa1845+1733 "
                    "with the same *301: one nodule and one sign, counted twice; the join keeps the text"},
    "KHWc2096": {
        "changes": ["R734-05"], "after_steps": [],
        "edits": [("duplicate_record_emptied", LISTS, 0, [(X164, "*164", "textile?")], [])],
        "strings": {},
        "ref": "GORILA III 130 (KH Wc 2044, the fragment, *164); GORILA V 46 ('KH Wc 2044 + fr.', sign 164); GORILA V "
               "3 (Addenda, avant-propos: 'Les trois raccords affectant des pièces déjà éditées en tout (HT Wa "
               "1733+1845) ou en partie (KH 79+89 et KH Wc 2044+fr.) dans un des volumes précédents ont été traités "
               "comme de nouveaux textes'), V 8 n. 1 and V 10; Younger KH Wc 2044+2096 (Hallager 1996a, Roundel 2: "
               "82); KHWc2096's pictures are GORILA III 130's KH Wc 2044, KHWc2044's GORILA V 46's join (PR #14's "
               "picture check X2 agrees for KHWc2044)",
        "evidence": "Hallager's number for the fragment GORILA V joins to KH Wc 2044: one roundel and one sign, "
                    "counted twice; KHWc2044 (the edition's number of the join) keeps the text"},
    "KHWc2091": {
        "changes": ["R734-05"], "after_steps": [],
        "edits": [("duplicate_record_emptied", LISTS, 0, [(A566, "*86+*188", "*86+*188")], [])],
        "strings": {},
        "ref": "Younger KH Wc 2059+2091+2092 (one entry: GORILA III 136; Hallager 1996a, Roundel 2: 97); GORILA III "
               "136 (KH Wc 2059 in joined fragments; no entry for 2091 or 2092); byte-identical pictures in KHWc2059, "
               "2091, 2092",
        "evidence": "a fragment of the roundel KH Wc 2059, with the same picture and reading: one roundel counted "
                    "three times; KHWc2059 keeps the text"},
    "KHWc2092": {
        "changes": ["R734-05"], "after_steps": [],
        "edits": [("duplicate_record_emptied", LISTS, 0, [(A566, "*86+*188", "*86+*188")], [])],
        "strings": {},
        "ref": "as KHWc2091", "evidence": "as KHWc2091; KHWc2059 keeps the text"},
    "KHWc2089": {
        "changes": ["R734-05"], "after_steps": [],
        "edits": [("duplicate_record_emptied", LISTS, 0, [(LACUNA, LACUNA, LACUNA)], [])],
        "strings": {},
        "ref": "Younger KH Wc 2088+2089+fr (one entry: Hallager 1996a, Roundel 2: 126, '* vest.'); KHWc2089's picture "
               "fields name KHWc2088's files",
        "evidence": "part of the roundel KH Wc 2088+2089+fr, whose vestige KHWc2088 holds; only the count of records "
                    "with tokens moves (the token is a bare lacuna)"},
    "PEWy5": {
        "changes": ["R734-06"], "after_steps": ["G3"],
        "edits": [("duplicate_record_emptied", LISTS, 0,
                   [(OLE + X307, "OLE+*307", "OLE-*307"), (N1, "1", "1"), (FJ, "¹⁄₂", "¹⁄₂")],
                   [])],
        "strings": {},
        "ref": "Younger PE Zg 5 (Siteia Mus. 8606; Tsipopoulou & Hallager 1996: 38-39), the only edition held; "
               "byte-identical photographs and drawings in PEWy5 and PEZg5 and the same glyph strings",
        "evidence": "one object under two records; PE Zg 5 (the edition's number) keeps the text. R731-09's premise "
                    "for PE Wy 5 ('not in GORILA, Younger or SigLA') does not hold"},
    "KNWb50": {
        "changes": ["R734-06"], "after_steps": [],
        "edits": [("duplicate_record_emptied", LISTS, 0, [(X301, "*301", "*301")], [])],
        "strings": {},
        "ref": "Hallager, 'Four inscribed hanging nodules in the Heraklion Museum' (papers/KNWa50.pdf, the first "
               "edition: 'KN Wa 50, (HM 1236) ... Side B: inscription A 301'); Younger KN Wb 50 ('HMs 1236', 'a: "
               "*301')",
        "evidence": "one nodule, HM 1236, under two numbers; KNWa50 (the first edition's number) keeps the text"},
    "KNWb51": {
        "changes": ["R734-06"], "after_steps": [],
        "edits": [("duplicate_record_emptied", LISTS, 0, [(DIVIDER, DIVIDER, DIVIDER)], [])],
        "strings": {},
        "ref": "Hallager (papers/KNWa50.pdf: 'KN Wa 51 (HM 369)', AB 73 (MI) 'would not be incompatible with the "
               "remains'); Younger KN Wb 51 ('HMs 369', 'a: •')",
        "evidence": "one nodule, HM 369, under two numbers; KNWa51 keeps the text; KNWb51's only token is a divider "
                    "glyph that renders Younger's bullet (one unread sign, R709's class)"},
    "MYZf1": {
        "changes": ["R734-06"], "after_steps": [],
        "edits": [("duplicate_record_emptied", LISTS, 0, [(A529, "SI+SE", "SI+SE")], [])],
        "strings": {},
        "ref": "Palaima 2003 (papers/MYZf1.pdf, the record's source: 'the closest parallel ... is Linear B sign *43 = "
               "ai'; n. 18: Owens 1999 reads A 529); Younger MY Zf 2 (NMA 576, Palaima 2003, 'AI', 'the only "
               "appearance of AB 43'); MYZf1's names field lists MYZf2",
        "evidence": "one object, the Shaft Grave IV cauldron NMA 576, under two records with two readings of its one "
                    "sign; MYZf2 keeps the text (decision Q2 A/B), and A 529 is its open variant"},
    "MYZf2": {
        "changes": ["R734-06"], "after_steps": [],
        "edits": [("transliteration_not_glyphs", TLTR, 0, [(B043, B043)], [("AI", "AI")])],
        "strings": {},
        "ref": "Younger MY Zf 2 ('AI'); Palaima 2003 ('Linear B sign *43 = ai'); R732-08 (KH 79's transliteration "
               "written in glyphs took its label)",
        "evidence": "transliteratedWords and translatedWords hold the glyph U+10041 itself, Unicode's Linear B B043 "
                    "A3, because Unicode's Linear A block has no AB 43. The label takes Younger's and Palaima's "
                    "reading AI, and the glyph field keeps the site's code point"},
    "FOZc1": {
        "changes": ["R734-06"], "after_steps": [],
        "edits": [("duplicate_record_emptied", LISTS, 0, [(X306 + TA + JE, "*306-TA-JE", "*306-TA-JE")], [])],
        "strings": {},
        "ref": "Younger ARKH Zc 8 (HM 21.172; Sakellarakis 1975; 1997 fig. 295; Tholos Tomb E) and his AR Zf 2 note; "
               "FOZc1-Inscription.jpg is the inset drawing of ARKHZc8-Facsimile.jpg (compared on an upscaled crop); "
               "FOZc1 has no source and no Younger page",
        "evidence": "the same painted text and drawing under two records (Fourni = Phourni, the Archanes cemetery of "
                    "Tholos Tomb E); ARKHZc8 keeps the text; *306-TA-JE goes from two occurrences to one"},
    "HT9b": {
        "changes": ["R734-07"], "after_steps": [],
        "edits": [("illegible_sign_as_editions", TL, 3, [("WA-JA-PI",)], [("WA-JA-PI-[?]",)])],
        "strings": {},
        "ref": "GORILA V 71 (corrigenda to I 19, row HT 9b.1: tabular 'WẠ JẠ PỊ-[·]', one illegible sign after the "
               "hyphen) and V 222 ('54-57-39-[·]' at HT 9b.1, the three signs underdotted); Younger HT 9 ('b.1 "
               "WA-JA-PI-[ ]', the three signs underlined; his commentary on a.6-b.1: 'If b.1 recorded JE (JGY sees a "
               "possible 1 followed by a probable E), then PA3 might denote a correction: WA-JA-PI minus JE'); GORILA "
               "I 19 (normalised '.1 PA3 · WẠ JẠ PỊ-[ ]', hyphenated; tabular 'WẠ JẠ PỊ[ ]'; apparatus '.1 "
               "Traces en fin de ligne, RA pratiquement exclu', RA drawn as in *324-DI-RA at HT 9a .4 and 9b .3 on "
               "the same page); R732's TY 2 (.1a, .5a, .5b against .2b); the user's decision of 2026-10-24 (Q6 B)",
        "evidence": "GORILA V counts one illegible sign after PI, and both GORILA I's normalised copy ('PI-[ ]', "
                    "whose apparatus sees traces at the end of the line and practically excludes RA) and Younger's "
                    "transcription column ('-[ ]') attach the damaged stretch to the word with a hyphen: both "
                    "editions print a sign position in the word, which the record writes as a break. This is R732's "
                    "practice at TY 2 .1a, where Younger's hyphenated '*309b+[ ]-34-PU-PI' met GORILA V 76's "
                    "'[·]-34-PU-PI' and the layer writes [?]-*34-PU-PI over the glyph's lacuna, and at .5a and .5b, "
                    "where his hyphenated or '+'-joined '[ ]' met GORILA's one sign (RI, DA; open variants); at .2b "
                    "his '[ ]' follows PU without a hyphen, and GORILA's count stayed an open variant (decision Q6 "
                    "B). Younger's commentary sees in b.1 'a possible 1 followed by a probable E' and reckons "
                    "'WA-JA-PI minus JE', a quantity where his own column prints the word's lacuna: it is not "
                    "counted (R732's HT 10a) and is an open variant (decision Q5 B). The label counts and the glyph "
                    "keeps the site's WA JA PI LACUNA (R732's NOTES['lost signs (R732)']: the glyph field keeps the "
                    "site's rendering); translatedWords keeps 'WA-JA-PI', as a word keeps its gloss beside a lost "
                    "sign (TY 2's RU-KA and RI-WA-JU, HT 115b's A-I). Step H's row (WA-JA-PI[) goes; no filter moves"},
    "KNWa51": {
        "changes": ["R734-10"], "after_steps": [],
        "edits": [("unread_sign_as_editions", LISTS, 0, [(MI, "MI", "liquid?")], [(LACUNA, "[?]", "[?]")])],
        "strings": both(MI, LACUNA),
        "string_kind": "unread_sign_as_editions",
        "ref": "Hallager 1995, 'Four inscribed hanging nodules in the Heraklion Museum', Proceedings of the Danish "
               "Institute at Athens I (papers/KNWa50.pdf, the first edition) ('KN Wa 51 (HM 369) ... Side C (Fig. "
               "3b): two incised lines, Linear A inscription ?: vest.'; AB 73 (MI) 'would not be incompatible with "
               "the remains on Wa 51'); Younger KN Wb 51 ('HMs 369', 'a: •'), the same nodule",
        "evidence": "The first edition prints the sign as vestiges and offers MI only as compatible with them; "
                    "Younger prints one unread sign. Both editions stand against the record's MI (the plan's first "
                    "rule), as at R730's KH 94 .1, where the first edition's tentative A 510 is an open variant and "
                    "the layer follows the text. The token takes the layer's form for a lone unread sign ([?], glyph "
                    "lacuna, gloss '[?]'), and both glyph strings take the lacuna (a reading change, as at MA 6a). "
                    "MI is an OPEN_EDITION variant (decision Q5 B). KN Wb 51, the same nodule, is emptied (decision "
                    "Q1 A); its divider glyph rendered Younger's bullet"},
}

OPEN_VARIANTS = {
    # ---- R734-08: GORILA V's corrigenda against Younger (the layer keeps its reading); where the apparatus (decision
    #      Q5 B) adds a variant on the same record, it follows the record's corrigendum variants
    "HT9a": [
        {"locus": "line .1 (token 0)", "baseline": "SA-RO", "alternative": "SA-*315 (the second sign A 315)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 71 (corrigenda to I 19, row HT 9a.1: the second sign redrawn in both copies as a "
                   "cross with a filled knob at its foot) and GORILA V 197 ('31-315' at HT 9a.1, 17.2, 19.2 and "
                   "42[+]59.2, main readings; SA-RO is not indexed under 02, V 144-145); against GORILA I 19 (SA RO), "
                   "Younger HT 9 ('a.1 SA-RO') and every field of the record"},
    ],
    "HT17": [
        {"locus": "line .2 (token 7)", "baseline": "SA-RO", "alternative": "SA-*315",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 71 (corrigenda to I 35, row HT 17.2: the knobbed cross in the tabular copy) and "
                   "GORILA V 197 ('31-315' at HT 9a.1, 17.2, 19.2 and 42[+]59.2, main readings; SA-RO is not indexed "
                   "under 02, V 144-145); against Younger HT 17 ('.2 SA-RO') and every field of the record"},
    ],
    "HT19": [
        {"locus": "lines .2-3 (token 7)", "baseline": "SA-RO", "alternative": "SA-*315",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 71 (corrigenda to I 37, row HT 19.2-3: the knobbed cross in both copies) and "
                   "GORILA V 197 ('31-315' at HT 9a.1, 17.2, 19.2 and 42[+]59.2, main readings; SA-RO is not indexed "
                   "under 02, V 144-145); against Younger HT 19 ('.2-3 SA-RO') and every field of the record"},
    ],
    "HT42+59": [
        {"locus": "line .2 (token 12)", "baseline": "SA-RO", "alternative": "SA-*315",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 72 (corrigenda to I 81, row HT 42[+]59.2: the knobbed cross in both copies) and "
                   "GORILA V 197 ('31-315' at HT 9a.1, 17.2, 19.2 and 42[+]59.2, main readings; SA-RO is not indexed "
                   "under 02, V 144-145); against Younger HT 42[+]59 ('.2-3 SA-RO') and every field of the record"},
        {"locus": "line .3 (token 22, the damaged logogram at the end of the line)",
         "baseline": "OLE (a lacuna on both sides of the glyph)",
         "alternative": "OLE+KI (A 618), underdotted, with a question mark: apparatus 'p.-ê. OLE+KỊ ? à la fin.' "
                        "(the ligature drawn)", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 72 (corrigenda to I 81, row HT 42[+]59.3: apparatus 'p.-ê. [OLE+KI drawn, "
                   "underdotted] ? à la fin.'), which repeats GORILA I 81's apparatus ('.3 Traces compatibles avec "
                   "PA3 NU; peut-être OLE+KỊ à la fin.'; V 226 asterisks KU-PA3-NU at *HT 42[+]59.3, a reading for "
                   "the later GORILA I-IV census); against GORILA I 81's copies (']OLE[' at the end of .3), the "
                   "record and Younger (']OLE+[•][' at .3-5; his commentary '.3: perhaps KU-PA3-NU OLE+KI')"},
    ],
    "HT49a": [
        {"locus": "line .4 (token 15, the bare lacuna before 1)", "baseline": "bare lacuna (vestigia)",
         "alternative": "]-*315 (a sign read, A 315, underdotted, the end of a word; apparatus: perhaps ]SA-*315)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 72 (corrigenda to I 93, row HT 49a.4: ']-*315̣' in both copies; apparatus 'p.-ê. "
                   "]SẠ *315̣') and V 197 (']31-315' asterisked at HT 49a.4: the apparatus); against GORILA I 93 "
                   "('.4 ]vest. 1'), Younger HT 49 ('a.4 ] vesst. | 1') and the record"},
        {"locus": "line .3 (token 13)", "baseline": "SU-[?] (R732's correction of SU-KI)",
         "alternative": "SU-KI, SU-TU or SU-PU₂ (the second sign underdotted), 'difficiles': apparatus 'SU KỊ, SU "
                        "TỤ et SU PU2̣ difficiles.'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 72 (corrigenda to I 93, row HT 49a.3: text 'SU-[·]' (normalised) and 'SU-[·][' "
                   "(tabular), apparatus 'SU KỊ, SU TỤ et SU PU2̣ difficiles.'); KI is GORILA I 93's reading "
                   "(tabular 'SU KI['); against GORILA V's text, Younger ('a.3 SU-[•][') and the record; R732's "
                   "NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
        {"locus": "line .6 (token 29)", "baseline": "[?] (R732's correction of *370)",
         "alternative": "U or a second sign drawn like A 324 (an H-like shape with a curled upright), both "
                        "underdotted and 'difficiles': apparatus 'Ụ et [second sign]̣ difficiles'; GORILA I 93 had "
                        "the U-like sign in its text", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 72 (corrigenda to I 93, row HT 49a.6: text '[·]' in both copies, apparatus 'Ụ et "
                   "[a second sign, drawn] difficiles'); GORILA I 93's copies have a U-like sign in the logogram "
                   "column; V 299 does not index HT 49a under A 324; against Younger ('a.6 [•] | 1') and the record; "
                   "R732's NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "HT27b": [
        {"locus": "line .1 (token 5, the numeral after SA)", "baseline": "7 (no break after it)",
         "alternative": "7[ (a break after the numeral)", "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 71 (corrigenda to I 51, row HT 27b.1: tabular ']MI DA ' VIN+WA · SA 7[') against "
                   "GORILA I 51 (no break), Younger HT 27 ('b.1 ... SA | 7') and every field of the record (the "
                   "token's glyph has no lacuna); GORILA against Younger is an open variant (P5). R731's wide line "
                   "marks no numeral in the transliteration"},
    ],
    "HT31": [
        {"locus": "line .1 (token 0)", "baseline": "[?]-TI-SA", "alternative": "I-TI-SA (the first sign read I, AB 28)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 72 (corrigenda to I 59, row HT 31.1: 'I TI SA' in both copies, no underdot) and V "
                   "200 ('28-37-31' at HT 31.1); against GORILA I 59 ('[·]-TI SA'), Younger's transcription column "
                   "('.1 [•]-TI-SA • PU-KO •') and the record. Younger's commentary allows I-TI-SA ('.1: [•]-TI-SA "
                   "may be I-TI-SA'), and his summary of Duhoux 2000-2001 reads it ('the heading is either I-TI-SA or "
                   "I-TI-SA PU-KO'); his column is his text (R732's HT 10a, P2)"},
    ],
    "HT60": [
        {"locus": "line .2 (tokens 12-13)", "baseline": "¹⁄₄ 5 (the fraction glyph E, U+10743, then 5)",
         "alternative": "E 3 (the sign E, AB 38, underdotted, with three units: GORILA V); OLE 5 (GORILA I 115, "
                        "Younger)", "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 72 (corrigenda to I 115, row HT 60.2: normalised Ẹ and three units, tabular 'Ẹ "
                   "3'), V 203 (38 class A at HT 60.2̣) and V 317 (704 E does not list HT 60); against GORILA I 115 "
                   "('OLẸ 5̣') and Younger HT 60 ('.2 OLE | 5'). The record's fraction glyph is neither edition's "
                   "reading (a flag)"},
    ],
    "HT72": [
        {"locus": "line .1 (token 1, the [?] after SI-VIR+[?])", "baseline": "SI-VIR+[?] | [?] | bare lacuna",
         "alternative": "no illegible sign: SI-VIR-[ (GORILA V withdraws GORILA I 125's [·])",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 73 (corrigenda to I 125, row HT 72.1: 'SI VIR-[' in both copies) and V 208 "
                   "('41-100/102-[' at HT 72.1); against GORILA I 125 ('SI VIR-[·][' in both copies), Younger HT 72 "
                   "('.1 SI-VIR-[•][') and the record (token 1 [?], step A)"},
    ],
    "HT94a": [
        {"locus": "line .5 (tokens 38-39)", "baseline": "14 ¹⁄₂",
         "alternative": "]11, then a partly preserved CYP carrying the J (CYP ¹⁄₂): of GORILA I 151's 14, V keeps the "
                        "ten and one unit and takes the other strokes for CYP's", "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 73 (corrigenda to I 151, rows HT 94a.5: normalised ']−' ⌞CYP!⌟ J̣', tabular ']11' "
                   "and a second row '⌞CYP!⌟ ... J̣'), V 286 ('HT 94a.3.4.5' under 303) and V 320 (707 J at HT "
                   "94a.5); against GORILA I 151 ('.5 ]14 J'), Younger HT 94 ('a.5 ] 1 4 | J') and every field of the "
                   "record"},
    ],
    "HT103": [
        {"locus": "line .2 (tokens 5 and 7)", "baseline": "PA₃ | (line break) | DA-KU-SE-NE[",
         "alternative": "PA₃-DA-KU-SE-NE[ (one sign group; GORILA I's apparatus allows a divider after PA₃)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA I 171 (tabular '.2-3 PA3 DA KU SE NE[ ]6 J', one entry; apparatus 'Possibilité "
                   "éventuelle d'une interponction entre PA3 et DA'), GORILA V 73 (the row relabelled .2, PA3 "
                   "underdotted, one entry) and V 226 ('56-01-81-09-24[' at HT 103.2); against Younger HT 103 ('.2 "
                   "PA₃', '.2 DA-KU-SE-NE[ | ] 6 | J') and the record"},
        {"locus": "line .3 (token 8)", "baseline": "6",
         "alternative": "]8 (eight units drawn four over four, an underdot under the first): apparatus ']8̣ possible.'",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA V 73 (corrigenda to I 171, row HT 103.3: apparatus, a break and eight units drawn "
                   "four over four with an underdot under the first, then 'possible.'); against GORILA I 171 "
                   "(normalised ']' and six units, two of them drawn '!'; tabular ']6 J'), the record and Younger "
                   "('.2 DA-KU-SE-NE[ | ] 6 | J', 6 underlined)"},
    ],
    "HT122b": [
        {"locus": "line .6 (token 25)", "baseline": "97 (no break)", "alternative": "97[ (a break after the total)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 74 (corrigenda to I 209, row HT 122b.6: tabular '97̣[') against GORILA I 209 (no "
                   "break), Younger HT 122 ('b.6 PO-TO-KU-RO | 9 7') and every field of the record; P5"},
    ],
    "HT154.": [
        {"locus": "line .1 (token 3)", "baseline": "TI[", "alternative": "*21F[ (QIf, underdotted)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 75 (corrigenda to I 243, row HT 154.1: '*21f̣-[' in both copies) and V 176 "
                   "('21f-[', class D, at HT 154.1); against GORILA I 243 ('TI-['), Younger HT 154 ('.1 TI-[') and "
                   "every field of the record"},
    ],
    "PK1": [
        {"locus": "line .1 (token 1)", "baseline": "1", "alternative": "an anomalous stroke ('!', an uncertain unit)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 75 (corrigenda to I 281, row PK 1.1: tabular 'SI-[·]-NẸ TI !') against GORILA I "
                   "281 ('SI-[·]-NE TI 1'), Younger PK 1 ('.1 SI-[•]-NE-TI | 1') and every field of the record"},
        {"locus": "line .6 (token 32)", "baseline": "NI-MI", "alternative": "PU₂-MI (both signs underdotted)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 75 (corrigenda to I 281, row PK 1.6: tabular 'PU2̣ MỊ', apparatus 'NỊ MỊ "
                   "difficile.') and V 253 ('29-73' at PK 1.6); against GORILA I 281 ('NI MI'), Younger PK 1 ('.6 "
                   "NI-MI | 1') and every field of the record"},
        {"locus": "line .8 (token 45)", "baseline": "MA-TE-TI",
         "alternative": "MA-DA-TI (MA and DA underdotted): apparatus 'MẠ DẠ TI'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 75 (corrigenda to I 281, row PK 1.8: apparatus 'MẠ DẠ TI'); GORILA I 281's "
                   "apparatus '.8 MA DA TI n'est pas exclu'; V 263 ('80-01-37' at *PK 1.8, asterisked, beside "
                   "'80-04-37' at PK 1.8); against GORILA's text, the record and Younger ('.8 MA-TE-TI | 1', MA and "
                   "TE underlined; his commentary '.8 or: MA-DA-TI')"},
    ],
    "PH7b": [
        {"locus": "line .3 (token 10)", "baseline": "L ¹⁄₄ (L and E)",
         "alternative": "J E (the stacked fraction A 732, underdotted)", "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 75 (corrigenda to I 295, row PH 7b.3: tabular ']VINc̣' and the fraction E under J) "
                   "and V 318 (A 732 J E at PH 7b.3); against Younger PH 7 ('b.3 ] VINc | L E') and every field of "
                   "the record"},
    ],
    "HTWa1025": [
        {"locus": "token 0 (the fraction)", "baseline": "J (*905, the fraction glyph U+10746)",
         "alternative": "E (underdotted)", "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 77 (corrigenda to II 9, row HT Wa 1025α: an underdotted curved stroke) and V 317 "
                   "(704 E at Wa 1025α̣); against GORILA II 9 (PDF page 71: a hook, the J), Younger HT Wa 1025 ('a+g: "
                   "J *301') and every field of the record"},
    ],
    "ARKH3a": [
        {"locus": "line .1 (token 1)", "baseline": "GRA (AB120, U+10649)",
         "alternative": "*120B (A 120b, GRA with a double top bar; Unicode U+1064A)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 78 (corrigenda to III 9, row ARKH 3a.1: tabular '120b[') and V 275 ('120b[', class "
                   "C, at ARKH 3a.1 only); against GORILA III 9 ('GRA['), Younger ARKH 3 ('a.1 ]-KA-NE | GRA[') and "
                   "every field of the record"},
    ],
    "KH6": [
        {"locus": "line .5 (token 28)", "baseline": "PA[ (no break before PA)",
         "alternative": "][?]+PA[ (Younger: a lost element joined to PA, after a break)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 78 (corrigenda to III 27, row KH 6.5: 'PẠ[' in both copies, where III 27's "
                   "tabular copy has ']PA⌜ ⌝') with the record, against Younger KH 6 ('.5 ][ ]+PA['); the layer keeps "
                   "GORILA V's reading"},
        {"locus": "line .7 (token 41, after CYP+D)", "baseline": "¹⁄₂ (J)",
         "alternative": "1 (a unit; neither copy of GORILA V 78 underdots it: the one dot in the normalised column is "
                        "the underdot of PẠ[ on line .5)", "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 78 (corrigenda to III 27, row KH 6.7: normalised ']CYP+D' with one raised unit, "
                   "tabular ']CYP+D 1') and V 320 (707 J at KH 6.1.3.4.5.6 and *[.8], not .7); against GORILA III 27 "
                   "(']CYP+D J'), Younger KH 6 ('.6-7 PI-SA[ | ]*303+D | J') and every field of the record"},
    ],
    "KH30": [
        {"locus": "line .2 (token 5)", "baseline": "9 (no break after it)", "alternative": "9[ (a break after 9)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 78 (corrigenda to III 61, row KH 30.2: tabular ']NI 9 [') against GORILA III 61 "
                   "(']NI 9'), Younger KH 30 ('.2 ]FIC | 9') and every field of the record; P5"},
    ],
    "KH73": [
        {"locus": "line .1 (token 4)", "baseline": "A[", "alternative": "NI[ (NI underdotted)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: GORILA V 78 (corrigenda to III 91, row KH 73.1: 'NỊ[' in both copies) against GORILA III "
                   "91 ('A[' in both copies), Younger KH 73 ('.1 | A [') and every field of the record"},
        {"locus": "line .1 (token 2)", "baseline": "]L2",
         "alternative": "]J L2: the traces before L2 perhaps the fraction J (underdotted): apparatus '..., p.-ê. J̣'",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA V 78 (corrigenda to III 91, row KH 73.1: apparatus '..., p.-ê. J̣', extending III "
                   "91's '.1 Traces devant L2.') and V 321 (']J' at *KH 73.1̣, asterisked); against Younger ('.1 ] "
                   "L2', L2 underlined) and the record"},
    ],
    # ---- R734-09: Younger's letters KI+ME against his own number {*545} (P3)
    "HT26b": [
        {"locus": "line b.3 (token 12)", "baseline": "KI+MU",
         "alternative": "KI+ME (Younger: A 545 with ME, AB 13, as its second element)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: Younger HT 26 ('b.3 KI+ME {*545} 12'; his own number is GORILA's A 545 = 67+23) against "
                   "GORILA I 47 (the complex sign at b.3 with 12, no letters) and GORILA V p. XXIV (A 545 drawn, "
                   "formula 67+23), V 248 (A 545 67 +23 at HT 26b.3, 127b.5[[.6]]) and V 179; SigLA A545; the "
                   "record's glyph U+106D6 (Unicode's A545) labelled KI+MU in every field"},
    ],
    "HT127b": [
        {"locus": "line b.5 (token 17)", "baseline": "KI+MU",
         "alternative": "KI+ME (Younger: A 545 with ME, AB 13, as its second element)",
         "status": "OPEN_EDITION_VS_YOUNGER",
         "source": "R734: Younger HT 127 ('b.5 KI+ME {*545} 15', and the erased b.6 '[[ KI+ME {*545} 14 ]]', which "
                   "step E removed) against GORILA V p. XXIV (A 545 drawn, formula 67+23), V 248 (A 545 67 +23 at HT "
                   "26b.3, 127b.5[[.6]]) and V 179; SigLA A545; the record's glyph U+106D6 (Unicode's A545) labelled "
                   "KI+MU in every field"},
    ],
    # ---- R734-10: the duplicates' keepers (KN Wa 51: S2's correction, with the G5 edit)
    "KNWa51": [
        {"locus": "token 0",
         "baseline": "[?] (one unread sign: Younger 'a: •'; the first edition's 'Linear A inscription ?: vest.')",
         "alternative": "MI (AB 73), which the first edition offers only as 'not incompatible with the remains' (the "
                        "record's token before R734)", "status": "OPEN_EDITION",
         "source": "R734: Hallager 1995, 'Four inscribed hanging nodules in the Heraklion Museum', Proceedings of the "
                   "Danish Institute at Athens I (papers/KNWa50.pdf, the first edition): 'Side C (Fig. 3b): two "
                   "incised lines, Linear A inscription ?: vest.' and 'It is not certain that these incisions are "
                   "from a Linear A inscription: they do not fit with any known signs on hanging nodules, but AB 73 "
                   "(MI), with the upper part rather closed as found on several Hagia Triada tablets, would not be "
                   "incompatible with the remains on Wa 51'; Younger KN Wb 51 ('HMs 369', 'a: •'), the same nodule, "
                   "prints one unread sign. A first edition's tentative identification is an OPEN_EDITION alternative "
                   "(R730's KH 94 .1; decision Q5 B)",
         "layer": {"step": "G5", "reading": ["[?]"],
                   "note": "the editions' unread sign replaces the record's MI (both editions against the record)"}},
    ],
    "MYZf2": [
        {"locus": "token 0", "baseline": "AI (the site's glyph U+10041, Linear B B043 A3)",
         "alternative": "A 529 (SI+SE), the composite sign Owens 1999 reads (MYZf1's token before R734)",
         "status": "OPEN_EDITION",
         "source": "R734: Owens 1999, MELETEMATA 590 (not held), cited by Palaima 2003 n. 18 (papers/MYZf1.pdf), "
                   "against Palaima 2003 ('the closest parallel ... is Linear B sign *43 = ai') and Younger MY Zf 2 "
                   "('AI')"},
    ],
    "PEZg5": [
        {"locus": "tokens 0-1", "baseline": "OLE | *307",
         "alternative": "OLE+*307, one '+' token: R731-09's form for the same object under PE Wy 5, which classed OLE "
                        "with *307 as a logogram with an adjunct", "status": "OPEN_CONVENTION",
         "source": "R734: R731-09 (PEWy5, from the record's glyphs and facsimile only, 'not in GORILA, Younger or "
                   "SigLA') against Younger PE Zg 5 ('OLE *307 1 J', the two signs apart) and the drawing (two signs "
                   "side by side). R731-09 cited GORILA V's A 608-623 (OLE with a sign), but those join OLE with "
                   "syllabograms only (V p. XXV-XXVI: A 608 '302''07' to A 623 '302''78''07'), and no complex sign "
                   "joins OLE with A 307; R731's PE Ws, where Younger's '+' joined GRA+TI, is the precedent for the "
                   "one-token choice"},
    ],
    # ---- R734-07 and decision Q5 B: Younger's commentary on HT 9b's traces (S1)
    "HT9b": [
        {"locus": "line .1 (token 3)",
         "baseline": "WA-JA-PI-[?] (one illegible sign in the word: GORILA V 71 and 222; Younger's column 'WA-JA-PI-[ "
                     "]')",
         "alternative": "WA-JA-PI followed by a quantity: 'a possible 1 followed by a probable E' (the fraction JE, "
                        "if b.1 recorded JE)", "status": "OPEN_EDITION",
         "source": "R734: Younger's commentary on HT 9 a.6-b.1 ('assuming KU-RO = total, J=1/2, & E=1/4: the total "
                   "29+3J+2E equals 31, not 31+J+E. If b.1 recorded JE (JGY sees a possible 1 followed by a probable "
                   "E), then PA3 might denote a correction: WA-JA-PI minus JE'), against his own transcription column "
                   "('b.1 WA-JA-PI-[ ]'), GORILA V 71 and 222 ('WẠ JẠ PỊ-[·]', '54-57-39-[·]') and GORILA I 19 "
                   "(normalised 'WẠ JẠ PỊ-[ ]'; apparatus 'Traces en fin de ligne, RA pratiquement exclu'); a "
                   "reading Younger offers only in his commentary (decision Q5 B, as R732's HT 10a: his commentary "
                   "against his column)"},
    ],
    # ---- decision Q5 B: the editions' alternatives (the apparatus builder's V_APPARATUS, V_OTHER_CLASS and
    #      R732_CONVERTED variants, as S3 corrected them), loci on R732's layer, which G5 does not re-index here
    "HT3": [
        {"locus": "line .1 (tokens 2 and 4)", "baseline": "]MA[ | ]DI-NA[ (two damaged groups, on two token lines)",
         "alternative": "]MA-DI, one group (MA and DI underdotted): apparatus '.1 ]MẠ DỊ' (GORILA I 7's apparatus "
                        "had ']MA DI ! pas impossible', an unclear stroke where the text has NA)",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA V 70 (corrigenda to I 7, row HT 3.1: apparatus '.1 ]MẠ DỊ'; GORILA I 7's apparatus "
                   "had '.1 ]MA DI ! pas impossible') and V 159 and 263 (']80-07' at HT 3.*1, the asterisk marking "
                   "the apparatus, beside the main reading at HT 3.7); against GORILA I 7's text (normalised '.1 ]MA[ "
                   "]DI NA-[', tabular ']MA[' and ']DI NA-[') and the record. Younger's column prints both groups, "
                   "'.1 ] MA-DI | 2' and '.1 ] DI-NA-[' (DI twice); his 2 is GORILA I 7's '.2 ]2̣', which the layer "
                   "holds as token 5"},
        {"locus": "line .2 (token 7)", "baseline": "QE-RA₂-JA[",
         "alternative": "QE-RI-JA[ (RI underdotted): apparatus '.2 QE RỊ JA['", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 70 (corrigenda to I 7, row HT 3.2: apparatus '.2 QE RỊ JA['; GORILA I 7's "
                   "apparatus '.2 QE RI JA pas entièrement impossible') and V 260 ('78-53-57[' at *HT 3.2, "
                   "asterisked); against GORILA's text (I 7 'QE RA2 JA[', V 260 '78-76-57[' at HT 3.2), the record "
                   "and Younger ('.2 QE-RA₂-JA['; his commentary '.2 or: QE-RI-JA')"},
    ],
    "HT4": [
        {"locus": "line .2 (token 7)", "baseline": "PA-RE[",
         "alternative": "SI-RE[ (SI underdotted): apparatus 'SỊ RE (alii) pas impossible, mais moins bon'",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA V 70 (corrigenda to I 9, row HT 4.2: apparatus 'SỊ RE (alii) pas impossible, mais "
                   "moins bon', 'alii' underlined, Latin 'others') and V 208 ('41-27[' at *HT 4.2, asterisked); "
                   "against GORILA I 9's text (PA-RE after ]-DU-RI-TE and its numeral on line .2), the record and "
                   "Younger ('.3 PA-RE['; his commentary '.2 or: SI-RE[')"},
    ],
    "HT6b": [
        {"locus": "line .4 (token 11)", "baseline": "66",
         "alternative": "67, the seventh unit an unclear stroke: apparatus three tens, three tens and seven units "
                        "(four over three, the fourth upper unit drawn '!'), 'possible'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 70 (corrigenda to I 13, row HT 6b.4: apparatus, the numeral drawn as three tens, "
                   "three tens and seven units, the last drawn '!', then 'possible'); against GORILA I 13 (66 in both "
                   "copies), Younger ('b.4 DU-DA-MA | 66') and the record"},
        {"locus": "lines .2-3 (token 7)", "baseline": "MA-RI-[?]-I",
         "alternative": "MA-RI-RE-I: the second sign of .3 perhaps RE, remodelled from a cross-shaped sign, its right "
                        "appendix perhaps a palimpsest: GORILA I 13's apparatus '.3 Signe 2, peut-être RE remodelé à "
                        "partir d'un [cross-shaped sign], l'appendice à droite étant peut-être palimpsestique.'",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA I 13's apparatus (quoted in the alternative) and V 263 ('80-53-27-28' at *HT 6b.2-3, "
                   "asterisked, beside '80-53-[·]-28' at HT 6b.2-3); Younger's commentary ('b.2-3 or: MA-RI-RE-I'); "
                   "against GORILA's text (MA-RI-[·]-I), Younger's column ('b.2-3 MA-RI-[•]-I') and the record "
                   "(R732-03 wrote [?] for the site's RE); R732's NOTES['editions' alternatives (R732)'] (decision Q5 "
                   "B)"},
    ],
    "HT37": [
        {"locus": "line .6 (token 27)", "baseline": "[?]-QE",
         "alternative": "JA-QE (JA underdotted) or even *188-QE (*188 underdotted): apparatus 'JẠ QE ou même *188̣ "
                        "QE possibles.'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 72 (corrigenda to I 71, row HT 37.6: apparatus 'JẠ QE ou même *188̣ QE "
                   "possibles.'); GORILA I 71's apparatus offered JA QE at .6 ('Peut-être'); against GORILA's text (I "
                   "71 '.6 [·]-QE 17', V 260 '[·]-78' at HT 37.6), the record and Younger ('.6 [•]-QE | 17'; his "
                   "commentary '.6 or: JA-QE')"},
    ],
    "HT62+73": [
        {"locus": "HT 62 line .4 (token 24)", "baseline": "KA[",
         "alternative": "QE[ (underdotted), not impossible: apparatus 'QẸ[ pas impossible.'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 73 (corrigenda to I 117, row HT 62[+]73.4: apparatus 'QẸ[ pas impossible.'), "
                   "which repeats GORILA I 117's apparatus ('.4 QE[ pas impossible') with an underdot, and V 260 "
                   "('78[' at *62[+]73.4, asterisked); against GORILA I 117 ('KA['), the record and Younger ('.4 KA "
                   "['; his commentary '.4: KA[ or: QE[')"},
    ],
    "HT101": [
        {"locus": "line .5 (token 35, the quantity after OLE+KI)", "baseline": "2",
         "alternative": "2, 3, 2 ¹⁄₂ or ¹⁄₂ (the units drawn '!', J underdotted): apparatus '!!, !!!, !! J̣, J̣ "
                        "possibles.'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 73 (corrigenda to I 167, row HT 101.5: apparatus '!!, !!!, !! J̣, J̣ possibles.'); "
                   "against GORILA I 167 (normalised '... OLE+KI !!', tabular 'OLE+KI 2̣['), the record and Younger "
                   "('.5 OLE+KI {*618} | 2 [', 2 underlined)"},
    ],
    "HT106": [
        {"locus": "line .1 (after token 2, the numeral 6)", "baseline": "6 (a break after it; no fraction)",
         "alternative": "¹⁄₂ (the fraction J, underdotted and queried) at the end of the line: apparatus 'in fine (J̣ "
                        "?).'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 74 (corrigenda to I 173, rows HT 106.1: tabular 'CYP 6[ ]', which withdraws I "
                   "173's tabular J, and apparatus 'in fine (J̣ ?).', 'in fine' underlined) and V 320 (J at HT "
                   "106.*1.2, the asterisk marking the apparatus at .1); GORILA I 173's apparatus '.1 Trace après 6[ "
                   "]: peut-être septième unité ou partie de fraction'; against Younger ('.1 MI-NU-TE | *303 | 6 [') "
                   "and the record"},
    ],
    "HT108": [
        {"locus": "line .3 (token 15)", "baseline": "[?]-RA₂-TI",
         "alternative": "QA-RA₂-TI (QA underdotted): apparatus 'QẠ RA2 TI'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 74 (corrigenda to I 175, row HT 108.3: apparatus 'QẠ RA2 TI'); GORILA I 175's "
                   "apparatus offered ZU-RA2-TI ('peut-être') and QA RA2 TI ('moins vraisemblablement'); against "
                   "GORILA's text ('[·]-RA2 TI'), the record and Younger ('.3 [•]-RA₂-TI'; his commentary '.3 or: "
                   "QA-RA2-TI or: ZU-RA2-TI')"},
    ],
    "HT111b": [
        {"locus": "line .3 (token 13)", "baseline": "NA[",
         "alternative": "NA-WI[ (WI underdotted): apparatus 'NA WỊ['", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 74 (corrigenda to I 181, row HT 111b.3: apparatus 'NA WỊ['); GORILA I 181's "
                   "apparatus '.3 NA WI[ possible.'; against GORILA's text ('NA-['), the record and Younger ('b.3 "
                   "NA-[')"},
    ],
    "HT126a": [
        {"locus": "line .2 (token 5)", "baseline": "A-NA-[?]",
         "alternative": "A-NA-QA (QA underdotted), possible: apparatus 'A NA QẠ possible.'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 74 (corrigenda to I 217, row HT 126a.2: apparatus 'A NA QẠ possible.') and V 161 "
                   "('08-06-16' at *HT 126a.2, asterisked); against GORILA's text (I 217 'A NA-[·]', its apparatus "
                   "'un caillou rend le signe difficilement identifiable'; V 161 '08-06-[·]' at HT 126a.2), the "
                   "record and Younger ('a.2 A-NA-[•]'; his commentary 'a.2 or: A-NA-QA')"},
    ],
    "HT126b": [
        {"locus": "line .3 (token 11, the vestigia before ]TWE[)", "baseline": "a bare lacuna token (vestigia)",
         "alternative": "]QE-TI followed by an unclear stroke (QE and TI underdotted), possible: apparatus ']QẸ TỊ "
                        "! possible.'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 74 (corrigenda to I 217, row HT 126b.3: apparatus ']QẸ TỊ ! possible.'); against "
                   "GORILA I 217 ('.3 ]vest.[' before ']TWE['), Younger ('b.3 ] vest. [') and the record"},
    ],
    "HT128b": [
        {"locus": "line .2 (token 7)", "baseline": "RU-[?]-[?]",
         "alternative": "RU-WA-DA (WA and DA underdotted): apparatus 'RU WẠ DẠ' (GORILA I 221's apparatus: RU-WA-DA "
                        "or RU-WA-U)", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 74 (corrigenda to I 221, row HT 128b.2: apparatus 'RU WẠ DẠ'); GORILA I 221's "
                   "apparatus '.2 Peut-être RU WẠ DẠ ou RU WẠ Ụ.'; V 182 ('26-54-01' and '26-54-10' at *HT "
                   "128b.2, asterisked); against GORILA's text ('RU-[· ·]'; V 182 '26-[··]' at HT 128b.2), the record "
                   "and Younger ('b.2 RU-[••]'; his commentary 'b.2: RU-WA-DA or RU-WA-U.')"},
    ],
    "HT136a": [
        {"locus": "line .1 (the vestigia, which the token lists do not hold; before token 0)",
         "baseline": "no token for line .1 (the token lists begin with line .2's *21F 30)",
         "alternative": "]A-[ (A underdotted): apparatus 'Ạ-[.'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 74 (corrigenda to I 233, row HT 136a.1: apparatus 'Ạ-[.') and V 160 (']08-[' at "
                   "*HT 136a.1, asterisked); GORILA I 233's apparatus '.1 vest.: peut-être A-['; against GORILA's "
                   "text ('.1 ]vest.['), Younger ('a.1 ] vest. ['; his commentary 'a.1 or: ]A-[') and the record"},
    ],
    "HT144": [
        {"locus": "line .2 (token 3, the vestigia)", "baseline": "a bare lacuna token (vestigia)",
         "alternative": "]D (the fraction D, A 703, underdotted), perhaps: apparatus 'p.-ê. ]Ḍ' (the sign drawn like "
                        "a 2, as GORILA draws D)", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 75 (corrigenda to I 239, row HT 144.2: apparatus 'p.-ê. ]Ḍ', the sign drawn like "
                   "a 2) and V 317 (']D' under 703 D at *HT 144.2, asterisked, the locus underdotted: GORILA V's "
                   "index reads the apparatus sign as the fraction D, not the numeral 2); against GORILA I 239 ('.2 "
                   "]vest.'), Younger ('.2 ] vest. [') and the record"},
    ],
    "HT154a": [
        {"locus": "line .1 (token 0)", "baseline": "]TU-ME-PA-JA[",
         "alternative": "]TU-ME-PA followed by four units (TU and PA underdotted; the units drawn '!', two over two), "
                        "not impossible: apparatus ']TỤ ME PẠ !! !! pas impossible'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 75 (corrigenda to I 243, row HT 154 A.1: apparatus ']TỤ ME PẠ [four units drawn "
                   "'!', two over two] pas impossible') and V 249 (']69-13-03' at *HT 154A.1, asterisked, beside "
                   "']69-13-03-57[' at HT 154A.1); against GORILA's text, the record and Younger ('.1 ]TU-ME-PA-JA[', "
                   "TU, PA and JA underlined)"},
    ],
    "PH(?)31b": [
        {"locus": "line b.2 (token 8)", "baseline": "]DU-RI",
         "alternative": "]KU-DU-RI (KU underdotted), possible: apparatus ']KỤ DU RI possible'",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA V 75 (corrigenda to I 319, row PH(?)31b.2: apparatus ']KỤ DU RI possible; TỤ QẠ[ "
                   "idem', 'idem' underlined); against GORILA I 319 (']-DU RI' in both copies, the hyphen marking the "
                   "lost sign that the apparatus fills), Younger ('b.2 ]-DU-RI') and the record"},
        {"locus": "line b.2 (token 12)", "baseline": "TU[",
         "alternative": "TU-QA[ (TU and QA underdotted), possible ('idem'): apparatus 'TỤ QẠ[ idem'",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA V 75 (corrigenda to I 319, row PH(?)31b.2: apparatus ']KỤ DU RI possible; TỤ QẠ[ "
                   "idem') and V 249 ('69-16[' at *PH(?) 31b.2, asterisked); against GORILA I 319 ('TU-['), Younger "
                   "('TU-[') and the record"},
    ],
    "TY3b": [
        {"locus": "line b.2 (after token 11: the traces to the right of OLE+MI 11)",
         "baseline": "no token after OLE+MI 11 (the glyph field has a lacuna there)",
         "alternative": "OLE+QIf (A 611; QIf underdotted) in the traces: apparatus 'Traces à droite, non "
                        "incompatibles avec OLE+QIf̣'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 76 (corrigenda to I 329, the fourth row TY 3b.2: apparatus 'Traces à droite, non "
                   "incompatibles avec [A 611 drawn, underdotted]', for I 329's '... avec GRA suivi de chiffres') and "
                   "V 284 (A 611 at TY 3b.2̣, the line number underdotted); against Younger ('b.2 OLE+MI {*622} | 11 "
                   "[') and the record"},
    ],
    "KH5": [
        {"locus": "line .3 (token 14)", "baseline": "*301-NA",
         "alternative": "QI-NA (AB 21, 'q', for *301), less satisfactory than *301: apparatus 'q (AB21)', naming the "
                        "sign of GORILA III 25's '.3 q (L 48 b) moins satisfaisant que *301̣.'",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA V 78 (corrigenda to III 25, row KH 5.3: apparatus 'q (AB21) .....', the sign that "
                   "III 25's apparatus calls L 48 b) and GORILA III 25's apparatus ('.3 q (L 48 b) moins satisfaisant "
                   "que *301̣.'); against GORILA III 25's text ('.3 WI NA DU ... *301̣ NA'), Younger ('.3 WI-NA-DU • "
                   "| *301-NA •', 301 underlined) and the record"},
    ],
    "KH24": [
        {"locus": "line .2 (token 3)", "baseline": "]L2 (a lacuna and the fraction L2)",
         "alternative": "a second L2 (underdotted) before ]L2: apparatus '...avant ]L2̣, le second pouvant être un "
                        "autre L2̣ (ZA 11a)'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 78 (corrigenda to III 57, row KH 24.2: apparatus '...avant ]L2̣, le second pouvant "
                   "être un autre L2̣ (ZA 11a)', 'ZA 11a' underlined), completing III 57's apparatus '.2 Incertain si "
                   "[three drawn forms of L2]. Traces de deux signes avant ]L2.'; against Younger ('.2 ]L2') and the "
                   "record"},
    ],
    "KH57": [
        {"locus": "line .1 (token 2)", "baseline": "]TU[",
         "alternative": "]TU followed by the fraction K (underdotted): apparatus 'Trace à droite, sans doute Ḳ'",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA V 78 (corrigenda to III 79, row KH 57.1: apparatus 'Trace à droite, sans doute [K "
                   "drawn, underdotted]', for III 79's '.1 Traces à droite de TU.') and V 321 (K at *KH 57.1̣, "
                   "asterisked); against Younger ('.1 ]TU['; his commentary '.1: at right of ]TU, traces perhaps of "
                   "K[') and the record"},
    ],
    "KH61": [
        {"locus": "line .1 (token 2)", "baseline": "20",
         "alternative": "]NI 10 (NI, the fig logogram FIC, and the ten underdotted), possible: apparatus '.1 ]NỊ 10̣ "
                        ": possible.' (the ten drawn as one horizontal stroke)", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 78 (corrigenda to III 83, row KH 61.1: apparatus '.0 vest. (apparat)' and '.1 ]NỊ "
                   "[one ten, underdotted] : possible.'); GORILA III 83's apparatus '.1 Traces à gauche, pas "
                   "incompatibles avec NI'; against GORILA III 83's text ('.1 ]20['), the record and Younger ('.1 ] | "
                   "20 ['; his commentary '.1: ] vest. [ and .2 ]FIC 10[ equally possible')"},
    ],
    "ZA11a": [
        {"locus": "lines a.3-4 (tokens 12-16: 2 ¹⁄₄ | JU L L2)", "baseline": "]E-KU-RU 2 ¹⁄₄ | JU L L2",
         "alternative": "2 ¹⁄₄, an L-shaped sign (underdotted) and L L2 as one quantity of ]E-KU-RU, with no JU "
                        "entry: GORILA III 173's apparatus, whose sign V 79 names JU (AB65): '.4 JU (AB65) idéogramme "
                        "n'est pas la seule solution; \"2 [corner sign] Ḷ [L L2]\" serait également possible, "
                        "quoique dans ce cas le petit triangle dans le bas du signe reste sans explication.' (the "
                        "L-shaped sign is drawn like the J that III 173's normalised copy draws after VIN on .4)",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA V 79 (corrigenda to III 173, row ZA 11a.4, tabular column: apparatus 'JU "
                   "(AB65)....', the sign drawn and named for III 173's 'L 96') and GORILA III 173's apparatus "
                   "(quoted in the alternative); against GORILA III 173's text (tabular '.3-4 ]E KU RU 2̣ [corner "
                   "sign]' and '.4 JỤ [L L2]'), Younger ('a.3-4 ]E-KU-RU | 2 | E', 'a.4 JU | L L2') and the record"},
        {"locus": "line a.1 (token 0, the damaged space before TA₂)",
         "baseline": "DI-DI-KO-RA-ME[-]TA₂ (one group; R731's damaged-space notation)",
         "alternative": "DI-DI-KO-RA-ME | TA₂ (a word divider in the destroyed space): apparatus 'a.1 Petit espace "
                        "détruit devant TA2, lequel aurait éventuellement pu contenir une interponction.'",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA III 173's apparatus (normalised copy, quoted); against GORILA's copies ('ME⌊ ⌋TA2'), "
                   "Younger ('a.1 DI-DI-KO-RA-ME[-]TA 2') and the record; R732's normalised-copy divider census and "
                   "R732's NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "ZA14": [
        {"locus": "lines .1-.2 (tokens 1 and 4, the numerals 1)",
         "baseline": "ME-KI-DI 1 | *21F-*118 1 | PU-NI-KA-*363 3",
         "alternative": "ME-KI-DI | *21F-*118 | PU-NI-KA-*363 3: the two strokes read as the numeral 1 taken as word "
                        "dividers, one entry with 3; apparatus 'ME KI DI ' *21f *118 ' PU NI KA *363 3 est possible' "
                        "(the signs drawn, the ticks dividers, the 3 raised)", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 79 (corrigenda to III 181, row ZA 14.1 .2, tabular column: apparatus 'ME KI DI ' "
                   "*21f *118 ' / PU NI KA *363 3 est possible'; the last sign is drawn as *363 is in III 181 and in "
                   "V 194's '50-30-77-363' at ZA 14.2, the only entry for the group); against GORILA III 181's text "
                   "('ME KI DI 1', '*21f *118 1', 'PU NI KA *363 3'), the record and Younger ('.1 ME-KI-DI | 1', '.1 "
                   "QIf-*118 | 1', '.2 PU-NI-KA-SO | 3')"},
    ],
    "ZA26a": [
        {"locus": "line a.1 (token 2)", "baseline": "DI-DI[",
         "alternative": "DI-DI-KO[ (KO underdotted), possible: apparatus 'DI DI KỌ[ possible'",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA V 79 (corrigenda to III 203, the first row ZA 26a.1: apparatus 'DI DI KỌ[ "
                   "possible'); against GORILA III 203 ('DI DI-['), Younger ('a.1 SI-TE • DI-DI-[') and the record"},
    ],
    "HTZd155": [
        {"locus": "token 2 (the word-final *319)",
         "baseline": "NA-MA-MA-TI-TI-*319 (the I-shaped sign *319 in the word)",
         "alternative": "NA-MA-MA-TI-TI followed by *319 as a punctuation sign, perhaps: apparatus '*319 p.-ê. "
                        "ponctuation.' (the sign drawn)", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 80 (corrigenda to IV 131, row HT Zd 155: apparatus '[*319 drawn] p.-ê. "
                   "ponctuation.') and V 297 (319 among the punctuation signs, class A [5], at HT Zd *155, "
                   "asterisked; the main reading '06-80-80-37-37-319', class G); against Younger ('A-JU • "
                   "NA-MA-MA-TI-TI-*319') and the record; R732's NOTES['punctuation (R732)'] and R732's "
                   "NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "HTZd157+156": [
        {"locus": "HT Zd 156 (tokens 13-14: TA-JA and the fraction K)", "baseline": "TA-JA ¹⁄₁₆",
         "alternative": "TA and the final K perhaps punctuation signs, JA standing alone (TA underdotted): apparatus "
                        "'TẠ et K p.-ê. signes de ponctuation (cf. NẸ et *319).'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 80 (corrigenda to IV 133, the second row HT Zd 156: 'TẠ et K p.-ê. signes de "
                   "ponctuation (cf. NẸ et *319).') and V 228 (57, JA standing alone, at *HT Zd 156, asterisked); "
                   "against Younger ('... TA-JA K [') and the record; R732's NOTES['editions' alternatives (R732)'] "
                   "(decision Q5 B)"},
        {"locus": "HT Zd 157 (token 1, the word-final *319)", "baseline": "WI-JA-SU-MA-TI-TI-*319",
         "alternative": "WI-JA-SU-MA-TI-TI followed by *319 as a punctuation sign, perhaps: apparatus '*319 p.-ê. "
                        "signe de ponctuation.' (the sign drawn)", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 80 (corrigenda to IV 135, row HT Zd 157: apparatus '[*319 drawn] p.-ê. signe de "
                   "ponctuation.') and V 297 (319, class A [5], at HT Zd *157, asterisked; the main reading "
                   "'40-57-58-80-37-37-319', class G); against Younger ('• WI-JA-SU-MA-TI-TI-*319') and the record; "
                   "R732's NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "KN22a": [
        {"locus": "line a.2 (token 3)", "baseline": "]KA-JE[",
         "alternative": "]KA-JE-KO[ (KA and KO underdotted), possible: apparatus ']KẠ JE KỌ[ possible.'",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA V 75 (corrigenda to I 261, row KN 22a.2: text ']KẠ JE-[', apparatus ']KẠ JE KỌ[ "
                   "possible.'), which repeats GORILA I 261's apparatus ('.2 ]KA JE KỌ[ possible.') with an underdot "
                   "under KA, and V 258 (']77-46-70[' at *KN 22a.2, asterisked); against GORILA's text, the record "
                   "and Younger ('a.2 ] KA-JE-[', KA underlined; his commentary 'a.2 or: ]KA-JE-KO[')"},
    ],
    "PH19": [
        {"locus": "line .1 (token 0)", "baseline": "PI-O[",
         "alternative": "PI-TU[ (PI and TU underdotted), not impossible: apparatus 'PỊ TỤ[ pas impossible.'",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA V 75 (corrigenda to I 309, row PH 19.1: tabular '.1 PỊ Ọ[', apparatus 'PỊ TỤ[ "
                   "pas impossible.') and V 250 ('39-69[' at *PH 19.1, asterisked); against GORILA's text, the record "
                   "and Younger ('a.1 PI-O [', both underlined; his commentary '.1 or: PI-TU[ ?')"},
    ],
    "KNWc26": [
        {"locus": "face b (token 1)", "baseline": "NI-PI",
         "alternative": "ZU-PI (ZU underdotted), perhaps: apparatus 'p.-ê. ZỤ PI'", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 77 (corrigenda to II 85, row KN(?) Wc 26: text 'NỊ PI', apparatus 'p.-ê. ZỤ "
                   "PI'); against GORILA II 85 ('NI PI'), V 194 ('30-39' at KN(?) Wc 26b), Younger ('b: NI-PI') and "
                   "the record"},
        {"locus": "faces a-b (tokens 0-1)", "baseline": "RU-JA | NI-PI (two groups, one on each face)",
         "alternative": "RU-JA-NI-PI, one group across faces a-b", "status": "OPEN_EDITION",
         "source": "R734: GORILA V 182 ('26-57-30-39' at *KN(?) Wc 26a-b, asterisked, beside '26-57' at KN(?) Wc 26a) "
                   "and V 194 ('30-39' at KN(?) Wc 26b); against GORILA II 85 (RU JA on face a, NI PI on face b), "
                   "Younger ('a: RU-JA | b: NI-PI') and the record; R731's NOTES['cross-face census'] and R732's "
                   "NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "HT115b": [
        {"locus": "line .4 (token 23)", "baseline": "A-I-[?]-[?]",
         "alternative": "A-I-SA-KI or A-I-NI-KI (SA, NI and KI underdotted), 'possibles mais assez douteux': GORILA I "
                        "191's apparatus '.4 A I SẠ KỊ ou A I NỊ KỊ possibles mais assez douteux' (the signs "
                        "drawn); A-I-TI-KI: Younger's commentary 'b.4 or: A-I-TI-KI'", "status": "OPEN_EDITION",
         "source": "R734: GORILA I 191's apparatus and V 161 ('08-28-31-67' and '08-28-30-67' at *HT 115b.4, "
                   "asterisked, beside '08-28-[··]' at HT 115b.4); Younger HT 115 (column 'b.4 A-I-[••]', commentary "
                   "'b.4 or: A-I-TI-KI'); against GORILA's text, Younger's column and the record; R732's "
                   "NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "HT135b": [
        {"locus": "line .1 (token 2)", "baseline": "[?]-[?]-TA-NE[",
         "alternative": "[?]-*34-TA-NE[ (*34 underdotted): GORILA I 231's apparatus '.1 Peut-être [·]-*34̣ TA NE[.'; "
                        "Younger's commentary 'b.1 or: ][•]-*34-TA-NE['", "status": "OPEN_EDITION",
         "source": "R734: GORILA I 231's apparatus and Younger HT 135's commentary (both quoted); against GORILA's "
                   "text (I 231 '[· ·]-TA NE['), Younger's column ('b.1 ][••]-TA-NE[') and the record; R732's "
                   "NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "THEZb13": [
        {"locus": "token 0 (the first sign)", "baseline": "QI (AB 21, the editors' doubtful reading)",
         "alternative": "AB 02+• (RO with a dot), which could recall A 639: J.-P. Olivier's identification (pers. "
                        "comm.)", "status": "OPEN_EDITION",
         "source": "R734: Karnava and Nikolakopoulou 2005 (papers/THEZb13.pdf, the first edition), 220 n. 23 ('J.-P. "
                   "Olivier prefers to identify this sign as AB 02+•, which could remind us of A 639 (pers. comm.)'); "
                   "against the editors' text (AB 21, doubtful) and the record; not in GORILA; R732's "
                   "NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
        {"locus": "tokens 2-3 (120 and the first sign of the group)", "baseline": "120 | KA-A-SI-[?]-[?]-TE",
         "alternative": "220 | A-SI-[?]-[?]-TE: the fourth sign (KA, a rectangle with three dots) read as the numeral "
                        "100, its dots and those above A meaningless (J.-P. Olivier, pers. comm.), giving a wine "
                        "quantity of 220", "status": "OPEN_EDITION",
         "source": "R734: Karnava and Nikolakopoulou 2005, 221 n. 30 ('J.-P. Olivier suggests the identification of "
                   "the fourth sign with the numerical entry 100, whereas the 3 dots in the interior are, in his "
                   "opinion, meaningless; he extends the same observation to the dots above AB 08 (pers. comm.). In "
                   "case one chooses to regard the fourth sign as a numerical entry ... a wine quantity of 220'); "
                   "against the editors' text (A 588, '120', then 77-08-41-[[•-•-04]]) and the record; R732's "
                   "NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "THEtab.4": [
        {"locus": "token 0 (line a.3)", "baseline": "*21M (Boulotis 2008's main reading, R732-02)",
         "alternative": "CAPRA, AB 22f or AB 22m (*22F or *22M): 'or possibly' goats (Boulotis 2008, 78)",
         "status": "OPEN_EDITION",
         "source": "R734: Boulotis 2008 (papers/THE7.pdf, the record's source), p. 78: the incomplete ideogram before "
                   "7 'very probably' OVIS AB 21m, 'ἢ νὰ ἀπέδιδε ἐνδεχομένως αἰγοειδῆ (CAPRA: AB 22f, AB 22m)'; "
                   "against his main reading and the record; R732's OPEN_VARIANTS['THEtab.4'] records Younger's "
                   "unmarked OVIS at the same token; R732's NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "HT10a": [
        {"locus": "line a.3 (token 21)", "baseline": "10 (the erased 4 removed; R732-07)",
         "alternative": "14, the total of the erased and moved entries: Younger's commentary 'a.3: U-*325-ZA 4 *301 "
                        "10 was erased and moved, as the total 14 on line a.3 (Schoep 2002, p. 78)'",
         "status": "OPEN_EDITION",
         "source": "R734: Younger HT 10, commentary (quoted), after Schoep 2002, 78; against his own column ('a.3 "
                   "U-*325-ZA | 10 [[4 []]', the erasure brackets drawn as images), GORILA I 21 ('.3 U *325 ZA 10 "
                   "[[4[ ]]') and the record; R732 settled R654's 14/104 variant (RESOLVED_VARIANTS, decision "
                   "R652-HT10A) and recorded the commentary in R732's NOTES['editions' alternatives (R732)'] "
                   "(decision Q5 B; R734 records Younger's commentary at HT 9b the same way)"},
    ],
    "HT11a": [
        {"locus": "line .4 (token 13, the numeral after A-SU-JA)", "baseline": "1",
         "alternative": "a word divider instead of the numeral 1: apparatus '.4 Peut-être interponction au lieu de "
                        "1̣.'", "status": "OPEN_EDITION",
         "source": "R734: GORILA I 23's apparatus (tabular copy, quoted); against GORILA's copies (tabular '.3-4 A SU "
                   "JA 1̣'), Younger ('a.3-4 A-SU-JA | 1', 1 underlined) and the record; R732's normalised-copy "
                   "divider census and R732's NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "HT70": [
        {"locus": "line .1 (between tokens 2 and 3)", "baseline": "TE 30 (no divider)",
         "alternative": "a word divider after TE: apparatus '.1 Peut-être interponction après TE.' (TE drawn)",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA I 123's apparatus (normalised copy, quoted); against GORILA's copies (']FIC · TE "
                   "30['), Younger ('.1 ]FIC • TE | 30 [') and the record; R732's normalised-copy divider census and "
                   "R732's NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "HT84": [
        {"locus": "line .1 (token 0, after DU)", "baseline": "*21F-JA-DU[ (a break after DU)",
         "alternative": "after DU, perhaps an unclear stroke ('!') and then a sign: apparatus '.1 Traces après DỤ: "
                        "peut-être ! puis signe.' (DU drawn)", "status": "OPEN_EDITION",
         "source": "R734: GORILA I 129's apparatus (normalised copy, quoted); against GORILA's copies ('*21f JA "
                   "DỤ[') and the record; R732's normalised-copy divider census (neither copy, Younger nor the "
                   "record has it) and R732's NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "HT88": [
        {"locus": "line .6 (between tokens 33 and 34)", "baseline": "KU-RO 6 (no divider)",
         "alternative": "a word divider after KU-RO, extremely doubtful: apparatus '.6 Interponction après KU RO "
                        "extrêmement douteuse.' (KU-RO drawn)", "status": "OPEN_EDITION",
         "source": "R734: GORILA I 139's apparatus (normalised copy, where KU-RO ends line .6; quoted); against "
                   "GORILA's copies, Younger and the record; R732's normalised-copy divider census and R732's "
                   "NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "HT115a": [
        {"locus": "lines .1-.2 (token 6)", "baseline": "RI-TA-MA-NU-WI (one group)",
         "alternative": "RI-TA-MA | NU-WI (a word divider before NU-WI), possible: GORILA I 189's apparatus '.2 "
                        "Interponction possible devant NU WI.'; Younger's commentary 'a.1-2 or, more probably: • "
                        "NU-WI (see b.2)'", "status": "OPEN_EDITION",
         "source": "R734: GORILA I 189's apparatus (normalised copy) and Younger HT 115's commentary (both quoted); "
                   "against GORILA's copies (tabular '.1-2 RI SU MA NU WI 2'), Younger's column ('a.1-2 "
                   "RI-TA-MA-NU-WI | 2') and the record; R732's OPEN_VARIANTS['HT115a'] records SU for TA at the same "
                   "token; R732's normalised-copy divider census and R732's NOTES['editions' alternatives (R732)'] "
                   "(decision Q5 B)"},
    ],
    "PH7a": [
        {"locus": "line .2 (token 4, at the broken right end)", "baseline": "]U-DI-RI-KI[",
         "alternative": "a trace to the right, perhaps an unclear stroke ('!'): apparatus '.2 Trace à droite, "
                        "peut-être !.'; Younger's commentary reads it as the numeral 1 ('a.2 perhaps: ]U-DI-RI-KI "
                        "1[.')", "status": "OPEN_EDITION",
         "source": "R734: GORILA I 295's apparatus (normalised copy, quoted) and Younger PH 7's commentary (quoted); "
                   "against GORILA's copies, Younger's column ('a.2 ]U-DI-RI-KI[') and the record; R732's "
                   "normalised-copy divider census (an uncertain divider at the broken right end) and R732's "
                   "NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
        {"locus": "line .3 (token 6, at the broken right end)", "baseline": "]JA-RU-MA-NE[",
         "alternative": "a trace to the right, perhaps an unclear stroke ('!'): apparatus '.3 Trace à droite, "
                        "peut-être !.'; Younger's commentary reads it as the numeral 1 ('a.3 perhaps: ]JA-RU-MA-NE "
                        "1[.')", "status": "OPEN_EDITION",
         "source": "R734: GORILA I 295's apparatus (normalised copy, quoted) and Younger PH 7's commentary (quoted); "
                   "against GORILA's copies, Younger's column ('a.3 ]JA-RU-MA-NE[') and the record; R732's "
                   "normalised-copy divider census (an uncertain divider at the broken right end) and R732's "
                   "NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "KH29": [
        {"locus": "line .2 (token 4)", "baseline": "1",
         "alternative": "a word divider instead of the numeral 1, queried: apparatus '.2 ]1̣ : peut-être "
                        "interponction ?'", "status": "OPEN_EDITION",
         "source": "R734: GORILA III 61's apparatus (tabular copy, quoted); against GORILA's copies (']1'), Younger "
                   "and the record; R732's normalised-copy divider census and R732's NOTES['editions' alternatives "
                   "(R732)'] (decision Q5 B)"},
    ],
    "ARKH1a": [
        {"locus": "line a.6 (token 22, after NE)", "baseline": "]MI-KI-SA-NE[",
         "alternative": "after NE, a trace of a sign or of a word divider, queried: apparatus 'a.6 Trace de signe ou "
                        "d'interponction après NE?' (NE drawn)", "status": "OPEN_EDITION",
         "source": "R734: GORILA III 5's apparatus (quoted; V 78 assigns its first two notes to ARKH 1a); against "
                   "GORILA's copies (III 3), Younger ('a.6 ]MI-KI-SA-NE[') and the record; R732's normalised-copy "
                   "divider census and R732's NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "KH44": [
        {"locus": "line .2 (token 4, before *335)", "baseline": "*335 (the traces to its left not recorded)",
         "alternative": "DA (underdotted) in the traces to the left of *335: apparatus '.2 Traces à gauche; peut-être "
                        "DẠ.' (DA drawn as a vertical with a stub at the top right)", "status": "OPEN_EDITION",
         "source": "R734: GORILA III 71's apparatus (normalised copy, quoted); against GORILA's copies (']*335['), "
                   "Younger and the record; R732's normalised-copy divider census read the mark as a numeral 1 or "
                   "'!', but the drawn sign has DA's form (as V 182 draws DA in '01-26-24-04'); R732's "
                   "NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
    "ZA7a": [
        {"locus": "line a.1 (between tokens 0 and 1)", "baseline": "U-JU 5",
         "alternative": "a stylus stroke after JU, now in the break, that may not be accidental (R732's divider "
                        "census took it for a possible word divider): apparatus 'a.1 Coup de stylet [à présent dans "
                        "la cassure] après JU: incertain si accidentel ou non.'", "status": "OPEN_EDITION",
         "source": "R734: GORILA III 161's apparatus (normalised copy, quoted); against GORILA's copies, Younger and "
                   "the record; R732's normalised-copy divider census and R732's NOTES['editions' alternatives "
                   "(R732)'] (decision Q5 B)"},
    ],
    "ZA15a": [
        {"locus": "line a.1 (tokens 0-1)", "baseline": "*47-KU-NA | SA+VIN",
         "alternative": "*47-KU-NA-SA | VIN (a small vertical word divider before VIN, SA joining the word): "
                        "apparatus 'a.1 Si l'interponction devant VIN n'est pas accidentelle, lire *47 KU NA SA ' "
                        "VIN' and '.1 Peut-être petite interponction verticale devant VIN (cf. b.1 et .2).'; "
                        "Younger's commentary 'a.1: *47-KU-NA-SA VINa possible'", "status": "OPEN_EDITION",
         "source": "R734: GORILA III 183's apparatus (both copies, quoted, the signs drawn) and Younger ZA 15's "
                   "commentary; against GORILA's copies (tabular '*47 KU NA' and SA VIN in the logogram column), "
                   "Younger's column ('a.1 *47-KU-NA | SA VINa {*522}') and the record; R732's normalised-copy "
                   "divider census and R732's NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
        {"locus": "line a.4 (before token 11, MI-ZA-SE, the first group of the line)",
         "baseline": "ME+VIN | (line break) | MI-ZA-SE 3 (no divider)",
         "alternative": "a word divider before MI-ZA-SE (a small vertical trace before MI, the first sign of line "
                        "a.4), perhaps accidental: apparatus '.4 Petite trace verticale devant MI; peut-être "
                        "interponction mais peut-être accidentelle.' (the sign drawn as GORILA's copies draw MI on .4 "
                        "and in SA-MI-DA-E on .6)",
         "status": "OPEN_EDITION",
         "source": "R734: GORILA III 183's apparatus (normalised copy, quoted); against GORILA's copies (no mark "
                   "before MI), Younger ('a.4 MI-ZA-SE | 3') and the record; R732's normalised-copy divider census "
                   "(which read the drawn sign as *28B) and R732's NOTES['editions' alternatives (R732)'] (decision Q5 "
                   "B)"},
        {"locus": "line a.5 (token 19)", "baseline": "¹⁄₂ (the fraction J after 2)",
         "alternative": "a mark separating the two parts of the account, 'à la rigueur', instead of the fraction: "
                        "apparatus '.5 Après 2, signe qui ressemble à la fraction [et qu'on ne retrouverait pas dans "
                        "un des totaux de la face b] qui pourrait, à la rigueur, être une marque de séparation entre "
                        "les 2 parties du compte.'", "status": "OPEN_EDITION",
         "source": "R734: GORILA III 183's apparatus (tabular copy, quoted); against GORILA's copies ('SI PI KI 2 J'; "
                   "V 320 has J at ZA 15a.5), Younger ('a.5 SI-PI-KI | 2 | J') and the record; R732's normalised-copy "
                   "divider census (which quoted the note as 'like the fraction E': the hand reads 'la fraction [et "
                   "...]') and R732's NOTES['editions' alternatives (R732)'] (decision Q5 B)"},
    ],
}

RESOLVED_VARIANTS = {
    "MA6a": [
        {
            "match": {
                "locus": "token 4 (the numeral after HIDE+B)",
                "source_prefix": "R732:",
            },
            "decision": "R732-MA6a",
            "rows": [
                ["G5", "numeral_as_editions", "token 4", "35", "45"],
            ],
            "reading": ["45"],
            "glosses": ["45"],
            "reads": "alternative",
            "ref": "R734-01: GORILA V 75's corrigendum to GORILA I 275 reads 45 (four tens in all three copies), as "
                   "Younger does; R732's open variant (35 against Younger's 45) is settled",
        },
    ],
}
LAYER_UPDATES: list = []

FLAGS = {
    "KH79": ["duplicate_record_emptied: since R734 the token lists are empty (the user's decision of 2026-10-23). "
             "The signs, ]PA-DA[, are counted once, in KH79+89 (token 6 ]PA-DA-NI). The glyph strings keep the "
             "site's text, GORILA III 95's pre-join reading. R732's flag above describes the layer before R734; its "
             "last clause (PA-DA counted twice) no longer holds"],
    "THEZb13": ["concordance_uncertain: Younger's page THE Zb 11 may describe this pithos, which no Younger page "
                "carries. Younger: '(Bennett & Owens; Karnava, Horizons conf. forthcoming) pithos from House of the "
                "Ladies, with 4 signs', '.1: • • • VIN+TE 120'. For: both are Akrotiri pithoi with VIN+TE (A 588) "
                "before 120, and Younger cites Karnava, one of the first editors (Karnava and Nikolakopoulou 2005, "
                "the record's source), whose n. 27 knows A 588 elsewhere only at KN Zb 34. Against: Younger has "
                "three unread signs before VIN+TE and nothing after 120, where the first edition reads AB 21, '588', "
                "120 and 77-08-41-[[•-•-04]], six visible signs; and his findspot (the House of the Ladies) is not "
                "the edition's (trench 64A south of Xeste 2). The layer has no THE Zb 11 record. Younger reports a "
                "forthcoming paper, so his text is not recorded as a variant"],
    "HT60": ["reading_unsupported: tokens 12-13 hold the fraction glyph E (¹⁄₄) and 5. Neither edition reads a "
             "fraction there: GORILA V 72's corrigendum has the sign E (AB 38) with 3 (V 203; V 317's list for the "
             "fraction E omits HT 60), and GORILA I 115 and Younger have OLE with 5 (R734's open variant; decision "
             "Q7 A keeps the record's tokens)"],
    "HTWa1733": ["duplicate_record: one of the two fragments of the nodule HT Wa 1733+1845 (GORILA V 14 and V 3's "
                 "raccords; GORILA V 77: 'Wa 1845 : disparaît, raccordé à HT Wa 1733'; Younger HT Wa 1845+1733). The "
                 "layer holds the joined nodule as HTWa1845+1733, with the same *301; since R734 this record's token "
                 "lists are empty and its glyph strings are the site's (GORILA II 58's pre-join reading)"],
    "KHWc2096": ["duplicate_record: the fragment GORILA V 46 joins to KH Wc 2044 ('2044 + fr.'; Younger KH Wc "
                 "2044+2096). The layer holds the roundel's one sign, *164, as KHWc2044. This record's pictures are "
                 "GORILA III 130's KH Wc 2044 before the join; since R734 this record's token lists are empty and "
                 "its glyph strings are the site's"],
    "KHWc2091": ["duplicate_record: a fragment of the roundel KH Wc 2059 (Younger KH Wc 2059+2091+2092; GORILA III "
                 "136), with the same picture files and reading as KHWc2059, which keeps the text; since R734 this "
                 "record's token lists are empty and its glyph strings are the site's"],
    "KHWc2092": ["duplicate_record: a fragment of the roundel KH Wc 2059 (Younger KH Wc 2059+2091+2092; GORILA III "
                 "136), with the same picture files and reading as KHWc2059, which keeps the text; since R734 this "
                 "record's token lists are empty and its glyph strings are the site's"],
    "KHWc2089": ["duplicate_record: part of the roundel KH Wc 2088+2089+fr (Younger's one entry; Hallager 1996a, "
                 "Roundel 2: 126). KHWc2088 holds its vestige of a sign, and this record's picture fields name "
                 "KHWc2088's files; since R734 this record's token lists are empty and its glyph strings are the "
                 "site's"],
    "PEWy5": ["duplicate_record: the object Younger edits as PE Zg 5 (Siteia Mus. 8606; Tsipopoulou & Hallager 1996: "
              "38-39), with byte-identical pictures and the same text as PEZg5, which keeps the text. PE Wy 5 has no "
              "source; since R734 this record's token lists are empty and its glyph strings are the site's"],
    "KNWb50": ["duplicate_record: the nodule HM 1236, which Hallager's first edition numbers KN Wa 50 (KNWa50 keeps "
               "the text, *301); Younger's KN Wb 50; since R734 this record's token lists are empty and its glyph "
               "strings are the site's"],
    "KNWb51": ["duplicate_record: the nodule HM 369, which Hallager's first edition numbers KN Wa 51; KNWa51 keeps "
               "the text, since R734 the editions' unread sign ([?]), with the record's former MI (the first "
               "edition's 'not incompatible' identification) as an open variant. This is Younger's KN Wb 51, whose "
               "bullet the site wrote as a divider glyph; since R734 this record's token lists are empty and its "
               "glyph strings are the site's"],
    "MYZf1": ["duplicate_record: the flange of the Shaft Grave IV cauldron (NMA 576; Palaima 2003, this record's "
              "source). Younger edits it as MY Zf 2, and the layer holds it as MYZf2 (AI), which keeps the text. "
              "This record's A 529 (SI+SE, Owens 1999) is an open variant there; since R734 this record's token "
              "lists are empty and its glyph strings are the site's"],
    "FOZc1": ["duplicate_record: the painted larnax rim of Phourni Tholos E that Younger edits as ARKH Zc 8 (HM "
              "21.172; Sakellarakis 1975; 1997 fig. 295). This record's picture is the inset drawing of ARKHZc8's "
              "facsimile, and its text is the same *306-TA-JE; ARKHZc8 keeps the text; since R734 this record's "
              "token lists are empty and its glyph strings are the site's"],
    "PRZa1": ["uncounted_gap: token 0's [?] (TA-NA-SU-TE-[?]-KE) stands for a lacuna neither edition counts (GORILA "
              "IV 48, both copies 'TA NA SU TE[ ]-KE'; Younger 'TE[ ]-KE'). Younger's commentary cites Davis 2011, "
              "476, who reads one sign there ('DA or RO for the 5th sign'). Elsewhere the layer's [?] marks one sign "
              "position (decision Q4 A)"],
    "PKZa12": ["uncounted_gap: tokens 7 (]A-[?]-NE) and 9 (U-NA-RU-KA-[?]-JA-SI) carry a [?] for a lacuna that "
               "GORILA IV 38 does not count ('A[ ]-NE', 'U NA RU KA[ ]JA SI') and Younger estimates ('[ 2? ]', '[ 1? "
               "]'). GORILA IV 38's apparatus finds traces before NE compatible with A and traces after KA not "
               "incompatible with NA (V 160 asterisks ']A-[ ]A-NE'), and Younger's commentary calls ']A-[ ] A-NE' "
               "and 'U-NA-RU-KA-NA-JA-SI' possible: at token 9 both offer one sign (decision Q4 A)"],
    "KH94": ["uncounted_gap: token 6's [?] (I-[?]-ZA[) renders Younger's uncounted '[ ]' ('.2-3 I [ ] ZA['). The "
             "first edition prints two broken lines, not one group (R730's open variant) (decision Q4 A)"],
    "PE2": ["uncounted_gap: token 5's [?] (RU-PI-[?]-*305-MI) renders Younger's uncounted '[ ]' ('.2 RU-PI[ "
            "]-*305-MI'). SigLA reads two words, RU-PI-[?] and SA-*305-MI, one unread sign and then SA (R729's open "
            "variant), and the first edition is not held (decision Q4 A)"],
}

NOTES = {
    "census (R734 I1)": {
        "records": ["MA6a", "HT128a", "HT9b"],
        "note": "R734 read GORILA V's corrigenda, the whole table on pp. 70-80 (V p. IX: 'II. Corrigenda 69-80'; p. "
                "69 is the introduction): 382 rows (vol. I 248, II 37, III 73, IV 24), each on the 300-dpi renders, "
                "classified against R732's layer (all five fields) and Younger. AGREES 92, ALREADY_CORRECTED 24 "
                "(R732 12, R730 5, R731 5, R716 1, R717 1), CORRECTION 2 (MA 6a, HT 128a), OPEN_VARIANT 49 (24 new "
                "rows in 23 entries; 25 recorded by R730 10, R731 4, R732 11), NOTATION 74, NOT_A_TEXT_CHANGE 141 "
                "(apparatus 61; front matter, names and metadata 51; facsimile, description and dimensions 22; "
                "erased text 4; blank rows 2; vacat 1); by decision Q5 B (the user's decision of 2026-10-24) 32 of "
                "the 61 apparatus rows offer a reading and are open variants (NOTES['editions' alternatives "
                "(R734)']). Positive control: every row an earlier round applied comes out ALREADY_CORRECTED, and "
                "every row an earlier round recorded as an open variant comes out OPEN_VARIANT under that round. The "
                "only change of status is MA 6a, where R732's open variant becomes a correction. The earlier rounds' "
                "citations that V has no row for a record hold. Decision Q6 B (the user's decision of 2026-10-24) "
                "makes row 71-02 (HT 9b .1), an OPEN_VARIANT in this census, a correction (R734-07), so the layer "
                "applies three of the census's rows as corrections (MA 6a, HT 128a, HT 9b)"},
    "tabular re-layout against GORILA V's index (R734)": {
        "records": ["HT8a", "HT8b"],
        "note": "GORILA V 70 re-lays the tabular rows of HT 8a and 8b: PA3 goes in the isolated-sign column at the "
                "end of a.1, apart from KA-RA-TI, and *188 goes in the logogram column after SU-PU2 (b.1) and after "
                "PA3 (b.3, with an unclear stroke between them). GORILA V's own index keeps the sign groups: V 202 "
                "and 226 (56-77-60-37 at HT 8a.1-2), V 226 (56-188 at HT 8b.3) and V 233 (58-29-188 at HT 8b.1). "
                "Younger and every field of the record keep them too. By R730-03's rule (GORILA V's numbering "
                "governs over the tabular copies' columns; an item becomes its own token only where the tabular copy "
                "sets it apart and V indexes it apart), the layer keeps its tokens (P1)"},
    "records hygiene (R734)": {
        "records": ["KH79", "KH79+89", "HTWa1733", "HTWa1845+1733", "KHWc2044", "KHWc2096", "KNWc3", "KNWc29", "KNWc30",
                    "ARKHZc8", "PSIZa1", "PSIZa2", "THEZb5"],
        "note": "Rows of GORILA V 76-79 that concern records, not readings. KH 79 '+89, voyez Addenda et Raccords' "
                "(V 79) and HT Wa 1845 'disparaît, raccordé à HT Wa 1733' (V 77) are joins the layer duplicates "
                "(NOTES['duplicate records (R734)']). KH Wc 2044 '+f.' (V 79) is GORILA V 46's 'KH Wc 2044 + fr.', "
                "the layer's KHWc2044, whose fragment is KHWc2096. KN(?) Wc <24> is HT Wc 3004 and KN(?) Wc <25> is "
                "uninscribed (V 77); the layer has neither record. V 77 reads 'East Temple Repository' for KN Wc 3, "
                "29 and 30, where Younger heads Wc 3 and Wc 29 'West Temple Repository' (find-spot metadata). "
                "Metadata errata from I2's census, which are not text: ARKHZc8's site field 'Arkhalkhori' (the "
                "larnax comes from Phourni, Archanes), PSIZa1/2's 'Psykhro' (Pseira), KHWc2044's imageRightsURL (III "
                "p. 129, but its pictures are GORILA V 46's join; PR #14's picture check X2 confirms the pictures) "
                "and THEZb5's link (THE Zb 2's page). They are upstream candidates, and the user decides"},
    "blank rows (R734 I1)": {
        "records": ["HT18", "HT53a"],
        "note": "Two labelled rows print nothing legible in any column at 300 dpi: HT 18.3 (V 71) and HT 53a.4 (V "
                "72; GORILA I 103 has ']O RA[' normalised and 'RA-[' tabular). V's p. 69 footnote says the printer's "
                "cleaning removed about fifty punctuation marks. What these rows correct cannot be recovered from "
                "the print"},
    "duplicate records (R734)": {
        "records": ["KH79", "KH79+89", "HTWa1733", "HTWa1845+1733", "KHWc2096", "KHWc2044", "KHWc2091", "KHWc2092",
                    "KHWc2059", "KHWc2089", "KHWc2088", "PEWy5", "PEZg5", "KNWb50", "KNWa50", "KNWb51", "KNWa51",
                    "MYZf1", "MYZf2", "FOZc1", "ARKHZc8"],
        "note": "The rule since R734 (the user's decision of 2026-10-23 for KH 79; decision Q1 A of 2026-10-24 for "
                "the others): a record that holds another record's signs a second time keeps its record, its flags "
                "and its glyph strings as the site has them, and its three token lists are empty; a flag names the "
                "record that keeps the text. Emptied (decision Q1 A): KH 79 (KH 79+89 keeps it), HT Wa 1733 (HT Wa "
                "1845+1733), KH Wc 2096 (KH Wc 2044), KH Wc 2091 and 2092 (KH Wc 2059), KH Wc 2089 (KH Wc 2088), PE "
                "Wy 5 (PE Zg 5), KN Wb 50 and 51 (KN Wa 50, 51), MY Zf 1 (MY Zf 2) and FO Zc 1 (ARKH Zc 8). R734's "
                "I2 census on R732's layer covered (a) the nine '+' records: GORILA V 3 names exactly three joins of "
                "pieces already edited, and all three are duplicated in the layer; (b) one object under two records: "
                "Younger's single entries, 8 shared picture files, names that are another record's id, the same "
                "number under two series letters, and 14 museum numbers on two pages; (c) a text screen of 596 pairs "
                "that share a three-sign run. Of these, 195 are above the floor and all are false alarms: the "
                "libation formula, the faces of one document, entries shared by separate accounts, and the same "
                "label on separate objects. 25 identical streams with 2+ signs were also checked. Recall limits: "
                "duplicates of 1-2 signs are found only by external evidence, and the screen cannot tell two nodules "
                "with one seal and label from one nodule under two numbers. The records already empty in R732's "
                "layer (14: erasures, 'None' records and others) show that readers handle empty lists"},
    "glyph strings of emptied records (R734)": {
        "records": ["KH79", "HTWa1733", "KHWc2096", "KHWc2091", "KHWc2092", "KHWc2089", "PEWy5", "KNWb50", "KNWb51",
                    "MYZf1", "FOZc1"],
        "note": "An emptied record keeps the site's parsedInscription and transcription (the user's decision of "
                "2026-10-23 for KH 79: 'glyph strings as the site has them'; P14). This is an exception to decision "
                "Q2 A, under which parsedInscription drops text the token lists no longer hold (R732-12; KH Wc 2123 "
                "and SAM Wa 1 drop it). A census of strings against lists must skip these records"},
    "MY Zf 1 and MY Zf 2 (R734)": {
        "records": ["MYZf1", "MYZf2"],
        "note": "One object: the flange of the Shaft Grave IV cauldron, NMA 576 (Karo 1930 no. 576). MYZf1 held A "
                "529 (labelled SI+SE, Owens 1999's identification), the source PDF (Palaima 2003) and the names "
                "MYZf1, MYZf2. MYZf2 held AI, with Linear B's code point U+10041 (Unicode's Linear A block has no AB "
                "43) and the glyph as its transliteration and gloss. By decision Q2 A (2026-10-24) MYZf2 keeps the "
                "text, its transliteration and gloss take the label AI (the glyph field keeps U+10041), MYZf1 is "
                "emptied, and A 529 is MYZf2's open variant. The first publication, Grumach 1962 (Kadmos 1, 85-86; "
                "not held), likened the sign to AB 28 (L 100) and to Cretan Hieroglyphic CHIC 008 (Palaima 2003, 193)"},
    "PE Wy 5 and PE Zg 5 (R734)": {
        "records": ["PEWy5", "PEZg5"],
        "note": "One object (Siteia Mus. 8606). R731-09 wrote PE Wy 5's hyphenated OLE-*307 as one complex-logogram "
                "token, OLE+*307, on the premise that the object was 'not in GORILA, Younger or SigLA'. Younger "
                "edits it as PE Zg 5, with OLE and *307 apart, and PEZg5 holds them apart. By decision Q3 B "
                "(2026-10-24) PEZg5 keeps two tokens, with R731-09's form as an OPEN_CONVENTION variant. R731-09's "
                "class was also an extension: GORILA V's A 608-623 join OLE with syllabograms only, and none joins "
                "it with A 307 (V p. XXV-XXVI)"},
    "lost signs (R734)": {
        "records": ["HT9b", "PRZa1", "PKZa12", "KH94", "PE2"],
        "note": "HT 9b .1: GORILA V 71's corrigendum counts one illegible sign after PI, and V 222 indexes "
                "'54-57-39-[·]'. Younger prints 'PI-[ ]', with no count, and so does GORILA I 19's normalised copy "
                "(its apparatus sees traces at the end of the line and practically excludes RA). By decision Q6 B "
                "(the user's decision of 2026-10-24) the token is WA-JA-PI-[?], as at TY 2 .1a, where Younger's "
                "hyphenated '[ ]' met GORILA V's [·] (R732 writes [?]-*34-PU-PI), and at .5a and .5b, where his "
                "hyphenated or '+'-joined '[ ]' met GORILA's one sign; at .2b, with no hyphen, GORILA's count stayed "
                "an open variant. Younger's commentary, which sees in b.1 'a possible 1 followed by a probable E' "
                "('WA-JA-PI minus JE'), is an open variant (decision Q5 B). A [?] for a gap of unknown length stays "
                "where neither edition counts (R732's NOTES['lost signs (R732)']). R734's I3 census of the 86 [?] "
                "tokens outside complex signs finds five such gaps, at PR Za 1 token 0, PK Za 12 tokens 7 and 9, KH "
                "94 token 6 and PE 2 token 5. KN Ze 44 token 0 has no edition held. By decision Q4 A (the user's "
                "decision of 2026-10-24) each keeps its [?] and its record carries an 'uncounted_gap' flag (PR Za 1, "
                "PK Za 12 for two tokens, KH 94, PE 2); no reader moves, since no token changes. Two of the five "
                "gaps have a published one-sign reading: Davis 2011, 476 at PR Za 1 (DA or RO, cited by Younger) "
                "and, at PK Za 12 token 9, GORILA IV 38's apparatus and Younger's commentary (NA)"},
    "breaks after numerals (R734)": {
        "records": ["HT27b", "HT122b", "KH30", "HT64"],
        "note": "GORILA V's corrigenda print a break after a complete numeral at HT 27b .1 (7[), HT 122b .6 (97[) "
                "and KH 30 .2 (9[), where Younger and the record have none. GORILA V against Younger and the record "
                "is an open variant by the plan's first rule (P5). R731's wide line (the user's decision of "
                "2026-10-18) marks no numeral in the transliteration; the glyph field keeps the site's lacuna after "
                "a numeral where the site has one (203 of R732's 1,289 numeral tokens), and none of the three tokens "
                "has one. HT 64 .4's 6[ (GORILA I and V, against Younger and the record) is not a corrigendum change "
                "and is left for a census of breaks after numerals"},
    "Younger's letters and numbers (R734)": {
        "records": ["HT26b", "HT127b"],
        "note": "Younger reads KI+ME {*545} at HT 26 b.3 and HT 127 b.5. His number is GORILA V's A 545 = 67+23 "
                "(KI+MU), which the record's glyph U+106D6 encodes and labels. As at R730-04 (HT 23a), the layer "
                "takes Younger's letters as his reading. The difference is therefore an open variant (P3), with his "
                "number recorded in the source"},
    "leads (R734)": {
        "records": ["KH2", "KH5", "KH6", "KH14", "KH57", "KH61", "KH86", "ZA24a", "HT64", "KHWc2044", "HT128a",
                    "PKZa16", "KNZb35", "ZAZb3", "KH21", "ZA14", "HT136a"],
        "note": "Not R734's (no text change). Younger writes '+[ ]' (a lost ligatured element) where GORILA V files "
                "a damaged simple sign (V 286 class B ']303[' at KH 2.2, 5.4, 6.4, 14.3, 57.3, 61.4, 86.2.3; V 274 "
                "']120[' at ZA 24a.1 and at HT 128a.2.4, where Younger prints 'GRA[+ • ]' at a.1-2 and 'GRA [+ • ]' "
                "at a.4, the entry R734-01 adds). This sign-versus-complex-sign difference is unrecorded: the "
                "layer's plain label with a glyph lacuna follows GORILA, and a corpus-wide census of Younger's '+[ "
                "]' would decide it (P13). Other leads: a census of breaks after numerals (HT 64 .4); two "
                "GORILA-versus-Younger readings outside the corrigenda, not recorded: KH 21 .3 (GORILA III 55 reads "
                "the circle after *306 as the numeral 100, 'marques indéterminées à l'intérieur du cercle', and only "
                "its apparatus reads DU in the traces; Younger and the layer read *306-QE-DU[) and ZA 14 .2 (Younger "
                "PU-NI-KA-SO; GORILA III 181 and V 194 PU-NI-KA-*363, the layer's); GORILA V's Addenda (pp. 1-68), "
                "which the corrigenda census did not read (KH Wc 2044 '+f.'); transliterations written in glyphs for "
                "fraction compounds (PH 7b token 10, KH 6 token 52, KH 30 token 2, KH 73 token 2, HT 60 token 18), "
                "noticed in the synthesis's dumps and not censused; the duplicate screen's recall for 1-2-sign "
                "records; HT 136a's line .1, whose vestigia no token holds (GORILA I 233 and Younger print "
                "']vest.['; its apparatus variant's locus is 'before token 0'), records hygiene; token-line breaks "
                "that the transcription does not print at PK Za 16 (after its divider), KN Zb 35 (before NI 2) and "
                "ZA Zb 3 (after VIN 32), unchecked against GORILA (S1's census of the Z-series records whose glyphs "
                "equal their transcription's: KN Zc 6 was the only one whose token break sat away from the editions' "
                "break; where a word runs over a physical line break, at IO Za 16, KN Za 10, KO Za 1, PK Za 11 and "
                "PK Za 14, the token break follows the word)"},
    "superseded (R734)": {
        "records": ["KNZc6", "KAMZb1", "MA6a", "KNWc26", "HT6a", "ARKH5", "HT103"],
        "note": "R734's notes supersede earlier ones where R734 changes what they describe. In R732's NOTES['records "
                "hygiene (R732)'] and NOTES['leads (R732)'], these items are now settled: KH 79's token lists "
                "(decided), KN Zc 6's line breaks (R734-02), KAM Zb 1's parsedInscription (R734-03), Younger's THE "
                "Zb 11 (a flag), Younger's HT 26 b.3 KI+ME (an open variant), the unknown-gap notation (decision Q4) "
                "and a full census of GORILA V's corrigenda (done). R732's OPEN_VARIANTS['MA6a'] is resolved, and "
                "R732's flag on KH 79 is annotated by R734's. Two evidence sentences of R732's TEXT are superseded "
                "with them: TEXT['KNZc6'] ('the token lists keep parsedInscription's lines'; since R734 KN Zc 6's "
                "token lines and parsedInscription follow GORILA IV 121's lines and the record's transcription) and "
                "TEXT['KAMZb1'] ('the glyph strings keep the site's DIVIDER LACUNA DIVIDER, as step A leaves them'; "
                "since R734 its parsedInscription writes the token's three lacunae, and its transcription keeps the "
                "site's text). R731's NOTES['KH 103, PE Ws, PE Wy 5'] and R731-09's premise for PE Wy 5 are "
                "superseded (Younger edits it as PE Zg 5), and R731's NOTES['complex signs'] and ['translatedWords'] "
                "no longer describe PE Wy 5, whose lists R734 empties. R732's NOTES['editions' alternatives (R732)'] "
                "and R731's NOTES['cross-face census'] sentence on KN Wc 26's RU-JA-NI-PI are superseded: their "
                "alternatives are open variants since R734 (decision Q5 B), except HT 6a .2 and ARKH 5 .1, whose "
                "notes dismiss a divider, and HT 103 .2, whose alternative is the layer's segmentation. R732's and "
                "earlier modules stay pinned and unedited; R729's to R732's errata modules read R710's build() and "
                "must not be re-run after R734"},
    "step H (R734)": {
        "records": ["KH79", "HT9b", "HT128a"],
        "note": "R734 keeps R732's step H unchanged: R731's rule with R732's edge marks. G5 removes step H's row on "
                "KH 79 (token 2, ]PA-DA[) and, by decision Q6 B, the row on HT 9b (token 3, WA-JA-PI[). HT 128a's "
                "new GRA adds one withheld mark (R731's wide line marks no logogram), and its MA-RI[ row moves from "
                "token 26 to token 29: step H writes 613 rows (R732: 615) and withholds 111 marks (R732: 110). "
                "R732's EDGE_ROWS and INNER_LOSSES do not move (decision Q4 A keeps the five uncounted gaps' [?] in "
                "INNER_LOSSES)"},
    "R734 vs PR #14": {
        "records": ["FOZc1", "HT128a", "HT9b", "HTWa1733", "KAMZb1", "KH79", "KHWc2089", "KHWc2091", "KHWc2092",
                    "KHWc2096", "KNWa51", "KNWb50", "KNWb51", "KNZc6", "MA6a", "MYZf1", "MYZf2", "PEWy5"],
        "note": "since R734 the layer differs on purpose from PR #14's build in step G5's records (step H's marks "
                "set aside): none of R734's corrections is in PR #14 (commits 1-10 at c0f074c, or commits 11-13 as "
                "specified). R734's upstream list names a later addition (MA 6a's 45, HT 128a's ]GRA 1, KN Zc 6's "
                "line breaks on top of commit 11's split), the lost-sign follow-up (HT 9b's WA-JA-PI-[?]; KAM Zb 1's "
                "token is already in it), two erratum candidates of the site (MY Zf 2's transliteration written in "
                "glyphs, now AI, commit 11's N11 class; KN Wa 51's MI, now the editions' unread sign; the user's "
                "call) and PR-body notes for the duplicates. The emptied records, the uncounted-gap flags and the "
                "variants are the layer's own"},
    "KN Wa 51 and KN Wb 51 (R734)": {
        "records": ["KNWa51", "KNWb51"],
        "note": "One nodule, HM 369 (Hallager 1995's KN Wa 51; Younger's KN Wb 51). The first edition prints its "
                "inscription as vestiges ('two incised lines, Linear A inscription ?: vest.') and offers AB 73 (MI) "
                "only as 'not incompatible with the remains'; Younger prints one unread sign. The site's KNWa51 read "
                "MI and its KNWb51 wrote Younger's bullet as a divider glyph. Since R734 KNWb51 is emptied (decision "
                "Q1 A) and KNWa51 holds the editions' unread sign, with MI as an OPEN_EDITION variant (R730's KH 94 "
                ".1; decision Q5 B)"},
    "editions' alternatives (R734)": {
        "records": ["ARKH1b", "ARKH4a", "ARKH5", "HT103", "HT115a", "HT125a", "HT131a", "HT19", "HT28b", "HT34", "HT39",
                    "HT41a", "HT49a", "HT52a", "HT68", "HT6a", "HT8a", "HT94a", "HT96a", "HT97a", "HTWc3017", "KH13",
                    "KH21", "KH61", "KH87", "PH8a", "ZA11a", "ZA11b", "ZA14", "ZA15a"],
        "note": "Since R734 (the user's decision Q5 B of 2026-10-24) a reading that an edition offers only as an "
                "alternative (an apparatus reading, an 'or:' of Younger's commentary, a first edition's 'or "
                "possibly') is a per-record OPEN_EDITION variant, against R732's rule of a note (R732's P3): the 32 "
                "rows of GORILA V's corrigenda apparatus (pp. 70-80; 61 rows) that offer a reading (33 variants), "
                "three apparatus readings in rows of other classes (KN 22a .2, PH 19 .1, KN(?) Wc 26) and R732's "
                "sampled alternatives (25 variants); two more by the same rule: Younger's commentary on HT 9b .1 (S1) "
                "and the first edition's 'not incompatible' MI at KN Wa 51 (S2). The remarks that offer no reading "
                "stay here: traces (HT 41a .1, 52a .1, 68 .2, 94a .4, 125a .2, PH 8a .1-3, KH 87 .2), erasures and "
                "palimpsests (HT 8a .5 RE over an erased sign, 19 .3, 34 .5, 39 .3, 49a .8, 97a passim, 115a .1-9 and "
                ".6 (readings of erased text), 131a .2, HT Wc 3017b, KH 61 .2 [[QE]], ZA 11a, 11b and 14), the order "
                "of writing at HT 96a .1, dismissals (HT 28b .4 '! sans doute accident', HT 6a .2 'sans doute "
                "accidentelle', ARKH 5 .1 'sans doute pas d'interponction', ZA 15a .2 'sans doute une marque "
                "accidentelle'), notes moved or withdrawn (HT 97a .3 to .4, ARKH 1b's notes to ARKH 1a, ARKH 4a .3 "
                "withdrawn), cross-references (KH 13 .3) and readings the layer already has (KH 21 .3 DU, HT 103 .2's "
                "separate PA₃). Not censused: GORILA I-IV's own apparatus, a later census (GORILA V's index marks "
                "apparatus readings with an asterisk), and Younger's 'or:' commentary"},
    "GORILA I-IV's apparatus, a later census (R734)": {
        "records": ["HT11a", "HT9b", "HT37", "HT4", "HT11b", "HT106", "HT6a", "HT6b", "HT111a", "HT111b", "HT82",
                    "HT70", "KH79", "ZA26a", "ARKH1a", "ARKH5", "ARKH4a", "PH30", "ZA9", "ZA4a", "KN32a", "PKZa12",
                    "PKZa11", "PKZa9", "HT140", "HT113", "MAZb8", "THEZb1", "THEZb4", "HT99a", "HT110b", "KH6", "KH27",
                    "KH14", "KH11", "HT154c", "HT42+59", "HT88", "KH61", "HT101", "ARKH3a", "KNZc6", "HT3", "HT52a",
                    "HT49a", "HT94b", "ARKH4b", "KH73", "HT41b"],
        "note": "Not R734's text: decision Q5 B (the user's decision of 2026-10-24) makes an edition's alternative "
                "an open variant, and R734 built them from GORILA V's corrigenda apparatus (pp. 70-80) and R732's "
                "sampled alternatives, with two at R734's own loci (Younger's commentary on HT 9b .1, the first "
                "edition's MI at KN Wa 51); GORILA I-IV's own apparatus is a later census. Scope: every apparatus "
                "note on the transliteration pages of GORILA I (HT, KN, MA, PK, PA, PH, TY tablets), II (nodules, "
                "roundels), III (ARKH, KH, ZA ...) and IV (other inscriptions); only the corrigenda's rows (V 70-80) "
                "and R732's sample are built here. Method: (a) GORILA V's index (pp. 137-333) marks with an asterisk "
                "every apparatus reading that forms an indexed group or sign: a complete finding aid for readings of "
                "signs; (b) the pages themselves for apparatus notes on numerals, fractions, dividers and traces, "
                "which the index does not hold as groups; (c) the same classes as here: a reading offered (possible, "
                "pas impossible, peut-être, pas exclu, difficile, moins satisfaisant, à la rigueur) is a variant; a "
                "dismissal (sans doute accidentel, sans doute pas), traces, erasures and palimpsests are remarks. "
                "Seen in passing (not built): HT 11a.1 A-RU-RA-SU / A-RU-RA-TA (V 161, V 182 asterisked; GORILA I "
                "23); HT 9b.2 A-RU (V 161 '*b.2'; GORILA I 19 'A RU pas exclu'; S1's lead); HT 37.5 A-NA (V 161 "
                "asterisked; Younger '.5 or: A-NA'); HT 4.2 ]SU-DU-RI-TE and ]TA-DU-RI-TE (GORILA I 9 'possibles'); "
                "HT 11b.1 SA-RA2 for RU-RA2 (GORILA I 23 'pas entièrement impossible'); HT 106.3 DA-[·]: GORILA I "
                "173 '.3 DA ?? difficile mais non impossible'; HT 37: GORILA I 71 '.1 Traces à droite, peut-être "
                "...', '.5 ... une lecture ... n'est toutefois pas exclue'; HT 6a .5 and .7, HT 6b .5-6: numerals "
                "'plus probable que' / 'ne saurait être exclu' (GORILA I 13); HT 111a.2 'pratiquement aussi bon', HT "
                "111b.1 ']-|||| n'est pas exclu' (GORILA I 181); HT 82.1 'Trace de signe à droite de T ou T' (GORILA "
                "I 129); HT 70.4 ']vest.[: peut-être [sign]' (GORILA I 123); KH 79 ']-*-DA[ n'est pas impossible' "
                "(GORILA III 95; KH 79 is emptied by R734); ZA 26a.1 'Peut-être ... TE 1, etc.' (the printed divider "
                "perhaps the numeral 1; GORILA III 203); ARKH 1a.5 A-PA-RU[ (V 160 asterisked; GORILA III 5), ARKH "
                "5.3 A-DA[ (V 160; GORILA III 17 'Peut-être'); ARKH 4a.1 ']78-30-59[' (V 260 asterisked); PH 30.2 "
                "']80-27', ZA 9.2 ']80-60' (V 263 asterisked); ZA 4a.2 ']39-26-09[' (V 182 asterisked); KN(?) 32a.1, "
                "PK Za 12c, PK Za 11a-b (three), PK Za 9.2, HT 140.3, HT 113.3, MA Zb 8, THE Zb 1, THE Zb 4 "
                "(asterisked on V 159-161, 194, 208, 228); fractions: J at HT 99a.*2, 110b.*1, KH 6 [.8], KH *27 "
                "[.2], KH *14.3 (V 320-321); K L2 at KH 11.*4.6 (V 321); J E at HT *154C.2 (V 320); HT 42[+]59.3 "
                "KU-PA3-NU (V 226 asterisked; GORILA I 81 'Traces compatibles avec PA3 NU'); HT 88.4: the divider "
                "after KI-RO 'assez douteux' (GORILA I 139), an apparatus doubt about a divider the layer writes "
                "(token 13); PK Za 12c: A before NE and NA after KA (GORILA IV 38's apparatus; V 160 ']08-[ ]08-24' "
                "asterisked; Younger 'possible'); KH 61.2 VINc? before 1 (GORILA III 83 'peut-être ..., cf. KH 18'; "
                "Younger '.2 perhaps: VINc before 1 MA'); HT 101.6 OLIV+TU? on the left (GORILA I 167 'Peut-être ... "
                "à gauche'); ARKH 3a.1 ]RI-KA-NE (GORILA III 9 'pas entièrement incompatible avec RI'; Younger 'a.1 "
                "or:'); KN Zc 6 .1 sign 3 and .3 sign 7 (GORILA IV 121's apparatus: '.1 s.3 [a sign] ou [a sign] "
                "difficiles; [a sign] exclu', '.3 s.7 [a sign] possible'; S1's lead). Younger's 'or:' commentary is a "
                "source of alternatives of its own (e.g. HT 3 .5 ]SI-TU-RI-RE, HT 4 .2 ]TA-DU-RI-TE / ]SU-DU-RI-TE, "
                "HT 11 b.1 ]DE-PA3 and SA-RA2, HT 52 a.2 DI-KA-TU[, HT 106 .3 DA-ME, HT 111 a.2 QA-RE-[, HT 49 a.1 "
                "]QA-RA2-DU, HT 94 b.4 RA-RI-DE-ME-TE, ARKH 4 b.2 ]OVISf-RE, KH 73 .3 A-SU[ / A-TA[, HT 41 b.1 ]SU[ / "
                "]TA[, HT 42[+]59 .1 SA-TA, HT 70 .4 VIR); converting it would be a census like GORILA I-IV's"},
}

CENSUS_SUMMARY = {
    "corrigenda": {
        "pages": "GORILA V 70-80 (V p. IX: 'II. Corrigenda 69-80'; p. 69 is the introduction)",
        "rows": 382,
        "by_volume": {
            "I": 248,
            "II": 37,
            "III": 73,
            "IV": 24,
        },
        "classes": {
            "AGREES": 92,
            "ALREADY_CORRECTED": 24,
            "CORRECTION": 2,
            "OPEN_VARIANT": 49,
            "NOTATION": 74,
            "NOT_A_TEXT_CHANGE": 141,
        },
        "already_corrected_by": {
            "R732": 12,
            "R730": 5,
            "R731": 5,
            "R716": 1,
            "R717": 1,
        },
        "open_variant_rows": {
            "new": 24,
            "new_entries": 23,
            "recorded_earlier": 25,
        },
        "not_a_text_change": {
            "apparatus": 61,
            "front_matter_names_metadata": 51,
            "facsimile_description_dimensions": 22,
            "erased_text": 4,
            "blank_rows": 2,
            "vacat": 1,
        },
        "corrections_applied": ["MA6a", "HT128a", "HT9b"],
        "positive_control": "every row an earlier round applied is ALREADY_CORRECTED and every row an earlier round "
                            "recorded as an open variant is OPEN_VARIANT under that round",
    },
    "duplicates": {
        "plus_records": 9,
        "gorila_v_raccords": 3,
        "shared_picture_files": 8,
        "museum_numbers_on_two_pages": 14,
        "text_screen_pairs": 596,
        "above_floor": 195,
        "false_alarms_above_floor": 195,
        "identical_streams_2_plus_signs": 25,
        "true_duplicate_records": 11,
        "groups": 10,
        "emptied": [
            "KH79",
            "HTWa1733",
            "KHWc2096",
            "KHWc2091",
            "KHWc2092",
            "KHWc2089",
            "PEWy5",
            "KNWb50",
            "KNWb51",
            "MYZf1",
            "FOZc1",
        ],
    },
    "lost_signs": {
        "lost_sign_tokens_outside_complex_signs": 86,
        "uncounted_gaps": 5,
        "uncounted_gap_records": 4,
        "no_edition_held": ["KNZe44"],
    },
    "apparatus": {
        "v_rows": 61,
        "v_rows_with_a_reading": 32,
        "v_apparatus_variants": 33,
        "v_other_class_variants": 3,
        "r732_converted_variants": 25,
        "excluded_rows": {
            "70-20": [
                "HT8a",
                "HT 8a.5",
                "'RE sur [[ ? ]] ?' (one erased sign, two wavy strokes, underdotted)",
                "erased text under RE; the layer keeps no erased text (R708 C2, R709 part B)",
            ],
            "71-19": ["HT19", "HT 19.3", "'ME sur [[ ]]'", "an erasure under a live sign; no reading"],
            "72-01": [
                "HT28b",
                "HT 28b.4",
                "'JA ! *21F (! sans doute accident)'",
                "the apparatus dismisses the mark as doubtless accidental (the tabular row 71-42 drops it); no reading",
            ],
            "72-08": [
                "HT34",
                "HT 34.5",
                "'[four tens, five units] : [units] p.-ê. sur [[ ]]'",
                "the units of 245 perhaps over an erasure; no reading",
            ],
            "72-12": ["HT39", "HT 39.3", "'[a ten] sur [[ ]]'", "an erasure under a numeral; no reading"],
            "72-14": ["HT41a", "HT 41a.1", "'vestigia'", "traces; the layer's bare lacuna agrees"],
            "72-28": ["HT49a", "HT 49a.8", "'sur [[ ]]'", "an erasure; no reading"],
            "72-32": ["HT52a", "HT 52a.1", "'Traces à droite.'", "traces; no reading"],
            "73-05": ["HT68", "HT 68.2", "'Trace à gauche.'", "traces; no reading"],
            "73-24": ["HT94a", "HT 94a.4", "'Trace à gauche.'", "traces; no reading"],
            "73-29": [
                "HT96a",
                "HT 96a.1",
                "'second TI sur début de KU' (and TI redrawn in the facsimile)",
                "the order of writing (the second TI over the start of KU); no alternative reading",
            ],
            "73-33": ["HT97a", "HT 97a.1-6", "'Traces de [[ ]] passim.'", "traces of erasures; no reading"],
            "73-34": [
                "HT97a",
                "HT 97a.3",
                "'lire 4 au lieu de 3.'",
                "moves GORILA I 159's note '.3 DI!! sur [[ ]]' to line .4 (GORILA I's apparatus: the later census); "
                "no reading",
            ],
            "74-09": [
                "HT115a",
                "HT 115a.1-9",
                "'sauf en .1, tous les points sont sans doute accidentels. .2 [[*301 ! E? DU?]] préférable ? ! sur "
                "[[4]]'",
                "the dots outside line .1 doubtless accidental (the layer has dividers in line .1 only) and an "
                "alternative reading of erased text (the layer keeps none)",
            ],
            "74-11": [
                "HT115a",
                "HT 115a.6",
                "'ou [[RỊ SỤ MẠ !!]]'",
                "an alternative reading of an erased line (Younger's a.6 [[RI-SU-MA [vest.]]]); the layer keeps no "
                "erased text",
            ],
            "74-27": ["HT125a", "HT 125a.2", "'Trace à droite.'", "traces; no reading"],
            "74-38": ["HT131a", "HT 131a.2", "'QA sur [[ ]].'", "an erasure under a live sign; no reading"],
            "75-28": ["PH8a", "PH 8a.1-3", "'Traces à gauche.'", "traces; no reading"],
            "77-20": ["HTWc3017", "HT Wc 3017b", "'apparat: sur [[ ]].'", "an erasure; no reading (cited by R729)"],
            "78-01": [
                "ARKH1b",
                "ARKH 1b",
                "'Les deux premières notes se rapportent à ARKH 1a (cf. p. 3).'",
                "reassigns GORILA III 5's first two notes to ARKH 1a: a.6 'Trace de signe ou d'interponction après "
                "NE?' is converted under R732_CONVERTED; a.5 'Peut-être A PA RU[' is GORILA III's apparatus (V 160 "
                "asterisks it; LATER_CENSUS); no reading of its own",
            ],
            "78-05": [
                "ARKH4a",
                "ARKH 4a.3",
                "'apparat: supprimer la note.'",
                "withdraws III 13's note '.3 Peut-être [ ] E ?[ ?'; no reading",
            ],
            "78-21": [
                "KH13",
                "KH 13.3",
                "'apparat: HT Wa <1021bis>, Wc 3016, Wc 3020.'",
                "cross-references; no reading",
            ],
            "78-26": [
                "KH21",
                "KH 21.3",
                "'apparat: p.-ê. DỤ' (DU drawn, for III 55's 'Traces à droite de [the circle]; peut-être [sign]')",
                "the reading it offers (DU in the traces after the circle) is the layer's own last sign of "
                "*306-QE-DU[ (LEADS: GORILA's text reads the circle as the numeral 100 where Younger and the layer "
                "read QE)",
            ],
            "78-36": [
                "KH61",
                "KH 61.2",
                "'apparat: [[QẸ]].'",
                "an erased sign under MA (III 83 'MA sur [[QE]]'); no reading",
            ],
            "79-05": ["KH87", "KH 87.2", "'apparat: Traces à gauche (supprimer la note 1)'", "traces; no reading"],
            "79-14": ["ZA11a", "ZA 11a.1-6", "'apparat: palimpseste'", "a palimpsest; no reading"],
            "79-15": [
                "ZA11a",
                "ZA 11a.3",
                "'apparat:' and the fraction J drawn, underdotted ('J̣')",
                "redraws the sign of III 173's '.3 Traces après J.' (traces); no reading",
            ],
            "79-18": ["ZA11b", "ZA 11b.1-3", "'apparat: palimpseste'", "a palimpsest; no reading"],
            "79-19": ["ZA14", "ZA 14", "'apparat: probablement palimpseste'", "a palimpsest; no reading"],
        },
        "other_class_apparatus": {
            "75-06": ["KN22a", "NOTATION", "']KẠ JE KỌ[ possible.'", "VARIANT (V_OTHER_CLASS)"],
            "75-31": ["PH19", "NOTATION", "'PỊ TỤ[ pas impossible.'", "VARIANT (V_OTHER_CLASS)"],
            "77-22": ["KNWc26", "NOTATION", "'p.-ê. ZỤ PI'", "VARIANT (V_OTHER_CLASS)"],
            "72-24": [
                "HT49a",
                "ALREADY_CORRECTED",
                "'SU KỊ, SU TỤ et SU PU2̣ difficiles.'",
                "VARIANT (R732_CONVERTED, R732's NOTE item)",
            ],
            "72-26": [
                "HT49a",
                "ALREADY_CORRECTED",
                "'Ụ et [second sign] difficiles'",
                "VARIANT (R732_CONVERTED, R732's NOTE item)",
            ],
            "72-25": [
                "HT49a",
                "OPEN_VARIANT",
                "'p.-ê. ]SẠ *315̣'",
                "COVERED: the plan's OPEN_VARIANTS['HT49a'] (line .4) carries it in its alternative ('apparatus: "
                "perhaps ]SA-*315'); a separate entry would duplicate it",
            ],
            "75-19": [
                "PK1",
                "OPEN_VARIANT",
                "'NỊ MỊ difficile.'",
                "NO VARIANT: the layer's own reading; the plan's OPEN_VARIANTS['PK1'] (line .6) opposes it to GORILA "
                "V's PU₂-MI and cites the apparatus",
            ],
            "75-37": [
                "PH(?)31b",
                "NOTATION",
                "'RỊ RU MA TI possible.'",
                "NO VARIANT: the layer's own reading; R732's OPEN_VARIANTS['PH(?)31b'] (b.4) records GORILA's "
                "[?]-RU-MA-TI",
            ],
            "78-39": [
                "KH74",
                "ALREADY_CORRECTED",
                "'*301+MI est sans doute un signe en ligature (cf. KH Wc 2054, 2055 et KH Wc 2064, 2099).'",
                "NO VARIANT: affirms the ligature the layer writes as one token since R730 (label *805+MI)",
            ],
            "71-06": [
                "HT11b",
                "NOTATION",
                "']DẸ NỤ'",
                "NO VARIANT: agrees with the layer's ]DE-NU (GORILA I 23's own apparatus, ']DE NU moins "
                "vraisemblable; SA RA2 pas entièrement impossible', belongs to the later census)",
            ],
            "76-17": [
                "TY3a",
                "AGREES",
                "(GORILA I 327's apparatus 'OLE+MI pas impossible')",
                "NO VARIANT: now GORILA V 76's text and the layer's reading",
            ],
            "72-33": ["HT53a", "AGREES", "'Traces à droite.'", "NO VARIANT: traces"],
            "71-02": [
                "HT9b",
                "OPEN_VARIANT",
                "(GORILA I 19's apparatus 'Traces en fin de ligne, RA pratiquement exclu')",
                "NO VARIANT here: GORILA I's apparatus, which excludes RA; HT 9b's corrected token and S1's Younger "
                "variant are elsewhere in R734",
            ],
            "73-41": [
                "HT103",
                "OPEN_VARIANT",
                "(GORILA I 171's apparatus: a divider between PA3 and DA)",
                "NO VARIANT: the layer's segmentation; the plan's OPEN_VARIANTS['HT103'] cites it",
            ],
            "71-21": [
                "HT20",
                "ALREADY_CORRECTED",
                "(GORILA I 37's apparatus 'F F peut-être sur [[ ]]')",
                "NO VARIANT: an erasure note (GORILA I's apparatus)",
            ],
            "72-23": [
                "HT47b",
                "NOTATION",
                "(GORILA I 91's apparatus 'Trace pour 1 seul signe à gauche')",
                "NO VARIANT: traces (GORILA I's apparatus)",
            ],
        },
        "r732_conversion": [
            ["HT Zd 155's final *319 perhaps punctuation (V 80; V 297)", "MAPPED to V_APPARATUS (I1 row 80-18)"],
            ["HT Zd 157's final *319 perhaps punctuation (V 80; V 297)", "MAPPED to V_APPARATUS (I1 row 80-21)"],
            [
                "HT Zd 156's TA and final K perhaps punctuation, JA alone (V 80; V 228)",
                "MAPPED to V_APPARATUS (I1 row 80-20)",
            ],
            ["KN Wc 26's RU-JA-NI-PI across faces a-b (V 182)", "CONVERTED (tokens 0-1)"],
            ["HT 49a .6 a U-like sign or a second shape (GORILA I 93; V 72)", "CONVERTED (token 29)"],
            ["HT 49a .3 SU-KI, SU-TU or SU-PU2 (V 72; GORILA I 93)", "CONVERTED (token 13)"],
            ["HT 6b .2-3 RE remodelled (GORILA I 13; V 263)", "CONVERTED (token 7)"],
            ["HT 115b .4 two four-sign readings (GORILA I 191; Younger 'or: A-I-TI-KI')", "CONVERTED (token 23)"],
            ["HT 135b [·]-*34-TA-NE (GORILA I 231; Younger 'or:')", "CONVERTED (token 2)"],
            ["THE Zb 13's first sign AB 02+• (Karnava and Nikolakopoulou 2005, n. 23)", "CONVERTED (token 0)"],
            ["THE Zb 13's fourth sign as 100, giving 220 (n. 30)", "CONVERTED (tokens 2-3)"],
            ["THE tab.4 a.3 'or possibly' CAPRA AB 22f or 22m (Boulotis 2008, 78)", "CONVERTED (token 0)"],
            ["HT 10a, Younger's commentary: the total 14 on a.3 (after Schoep 2002, 78)", "CONVERTED (token 21)"],
            ["divider census: HT 11a .4", "CONVERTED"],
            ["divider census: HT 70 .1", "CONVERTED"],
            ["divider census: HT 84 .1", "CONVERTED"],
            ["divider census: HT 88 .6", "CONVERTED"],
            ["divider census: HT 115a .2", "CONVERTED"],
            ["divider census: PH 7a .2 and .3", "CONVERTED (two variants)"],
            ["divider census: KH 29 .2", "CONVERTED"],
            ["divider census: ARKH 1a a.6", "CONVERTED"],
            ["divider census: KH 44 .2", "CONVERTED (the drawn sign is DA, not a divider)"],
            ["divider census: ZA 7a a.1", "CONVERTED"],
            ["divider census: ZA 11a a.1", "CONVERTED"],
            [
                "divider census: ZA 15a a.1, a.4, a.5",
                "CONVERTED (three variants; at a.4 the drawn sign is MI, before which the trace stands, not *28B as "
                "the census read it; its '.2 La trace devant QE est sans doute une marque accidentelle mais faite par "
                "le stylet' offers none)",
            ],
            [
                "divider census: HT 6a .2",
                "LEFT OUT: GORILA I 13's apparatus '.2 \"Ponctuation\" après NI sans doute accidentelle.' dismisses "
                "the mark (no reading)",
            ],
            [
                "divider census: ARKH 5 .1",
                "LEFT OUT: GORILA III 17's apparatus '.1 Sans doute pas d'interponction entre DU et NI.' denies a "
                "divider (no reading)",
            ],
            [
                "divider census: HT 103 .2",
                "LEFT OUT: GORILA I 171's divider between PA3 and DA is the layer's own segmentation (PA₃ apart from "
                "DA-KU-SE-NE[); the plan's OPEN_VARIANTS['HT103'] cites it",
            ],
        ],
        "corrections_to_i1": {
            "70-12": "the middle sign is RI (53), underdotted, not RA2: V 70 'QE RỊ JA[' and V 260 '78-53-57[' at *HT "
                     "3.2",
            "70-13": "the underlined word is 'alii' (Latin 'others'), which I1 wrote '(alü)'",
            "70-20": "one erased sign drawn as two wavy strokes (perhaps RA2), not two signs (no consequence: "
                     "excluded)",
            "73-42": "the numeral is eight units, four over four, with an underdot under the first (native 150-dpi "
                     "scan of V PDF p. 126, x 560-595, y 1460-1495), not ']5'",
            "74-37": "the middle sign is WA (54): V 182 '26-54-01', '26-54-10' at *HT 128b.2; GORILA I 221's apparatus",
            "75-05": "no '?' after ME; the '4?' is four units drawn '!' (two over two)",
            "75-20": "'MẠ DẠ TI': no '?' and no underdot under TI",
            "75-36": "the second pair is TU-QA[ (16), not TU-KO: V 249 '69-16[' at *PH(?) 31b.2",
            "78-35": "the second element is a ten (one horizontal stroke, underdotted), not a fraction: ']NỊ 10̣'",
            "79-20": "the last sign of the second line is *363, as drawn in III 181 and V 194 (50-30-77-363), not NE; "
                     "the alternative is word dividers for the two numerals 1",
        },
    },
    "sceptics": {
        "S1": {
            "items": 7,
            "CONFIRMED": 3,
            "CORRECTED": 4,
            "REFUTED": 0,
        },
        "S2": {
            "items": 20,
            "CONFIRMED": 14,
            "CORRECTED": 6,
            "REFUTED": 0,
        },
        "S3": {
            "items": 101,
            "CONFIRMED": 75,
            "CORRECTED": 26,
            "REFUTED": 0,
        },
    },
    "source": "R734's investigations (I1 GORILA V's corrigenda, I2 duplicate records, I3 R732's leads), the apparatus "
              "builder and the three sceptics (local inputs, not committed)",
}

# ---------------------------------------------------------------------------- the records step G5 empties, the gaps
# the KH 79 rule (the user's decision of 2026-10-23; decision Q1 A for the others): each emptied record and the record
# that keeps its text
DUPLICATES = {"KH79": "KH79+89", "HTWa1733": "HTWa1845+1733", "KHWc2096": "KHWc2044", "KHWc2091": "KHWc2059",
              "KHWc2092": "KHWc2059", "KHWc2089": "KHWc2088", "PEWy5": "PEZg5", "KNWb50": "KNWa50", "KNWb51": "KNWa51",
              "MYZf1": "MYZf2", "FOZc1": "ARKHZc8"}
# an emptied record whose keeper reads the object's sign otherwise: the difference is the keeper's open variant
KEEPER_READS_OTHERWISE = {"MYZf1": "MYZf2 reads AI (Palaima 2003, Younger); A 529 (SI+SE, Owens 1999) is its open "
                                   "variant (decision Q2 A)"}
# the gaps of unknown length that keep '[?]' (decision Q4 A), (record, token index), each with an uncounted_gap flag
UNCOUNTED_GAPS = [("PRZa1", 0), ("PKZa12", 7), ("PKZa12", 9), ("KH94", 6), ("PE2", 5)]
# step G5's records whose text equals PR #14's build (none: every G5 record differs from it on purpose), and the other
# fields the build moves in them (KH 79's GORILA link, as R732 recorded it; the layer keeps the site's values)
G5_EQUAL_TO_BUILD: list = []
OUTSIDE = {"KH79": {"imageRightsURL": ["papers/GORILA-Vol3.pdf#page=118", "papers/GORILA-Vol3.pdf#page=119"]}}
RESOLUTION_UPDATES: dict = {}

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
        if not all(isinstance(fr, tuple) and len(fr) in (2, 3) and all(isinstance(x, str) for x in fr) and
                   (len(fr) == 2 or fr[2]) for reps in spec["strings"].values() for fr in reps):
            raise AssertionError(f"{rid}: a glyph-string fragment is not (old, new) or (old, new, kind)")
        if not spec["edits"] and not spec["strings"]:
            raise AssertionError(f"{rid}: an entry changes nothing")
        if not spec.get("changes") or not spec.get("ref") or not spec.get("evidence"):
            raise AssertionError(f"{rid}: every record names its changes, ref and evidence")
        if not all(re.fullmatch(r"R734-(0[1-9]|1[0-2])", c) for c in spec["changes"]):
            raise AssertionError(f"{rid}: an unknown change id")
        if not set(spec["after_steps"]) <= {"A", "B", "B2", "C", "E", "F", "G", "G2", "T", "G3", "G4"}:
            raise AssertionError(f"{rid}: unknown earlier step")
        emptied = [e for e in spec["edits"] if e[0] == "duplicate_record_emptied"]
        if emptied and rid not in DUPLICATES:
            raise AssertionError(f"{rid}: a record is emptied that DUPLICATES does not name")
    for rid, keeper in DUPLICATES.items():
        spec = TEXT.get(rid)
        if (spec is None or len(spec["edits"]) != 1 or spec["edits"][0][:3] != ("duplicate_record_emptied", LISTS, 0)
                or spec["edits"][0][4] or spec["strings"]):
            raise AssertionError(f"{rid}: an emptied record has one edit that empties its three lists from token 0, "
                                 "and its glyph strings stay the site's")
        flagged = any(f.startswith("duplicate_record") for f in FLAGS.get(rid, []))
        if keeper == rid or keeper in DUPLICATES or not flagged:
            raise AssertionError(f"{rid}: an emptied record names another record that keeps the text, and a flag")
    for rid, _ in UNCOUNTED_GAPS:
        if not any(f.startswith("uncounted_gap: ") for f in FLAGS.get(rid, [])):
            raise AssertionError(f"{rid}: an uncounted gap without its flag")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            if set(v) - {"locus", "baseline", "alternative", "status", "source", "layer"} or not v["source"].startswith(
                    "R734:"):
                raise AssertionError(f"{rid}: an open variant has unknown keys or no 'R734:' source")
            if "layer" in v and (set(v["layer"]) != {"step", "reading", "note"} or not isinstance(v["layer"]["reading"],
                                                                                               list)):
                raise AssertionError(f"{rid}: a 'layer' entry has unknown keys")
    for rid, entries in RESOLVED_VARIANTS.items():
        for e in entries:
            if (set(e) != {"match", "decision", "rows", "reading", "glosses", "reads", "ref"}
                    or set(e["match"]) != {"locus", "source_prefix"} or len(e["reading"]) != len(e["glosses"])
                    or not all(len(r) == 5 and r[0] == "G5" for r in e["rows"]) or e["reads"] != "alternative"):
                raise AssertionError(f"{rid}: a resolution has unknown keys or rows of another step")
    for u in LAYER_UPDATES:
        if set(u) - {"record", "match", "pop", "check", "note"} or not u["note"].startswith("R734:"):
            raise AssertionError(f"{u['record']}: a layer update has unknown keys or no 'R734:' note")
    for rid, fl in FLAGS.items():
        if not all(re.match(r"[a-z_]+: ", f) for f in fl):
            raise AssertionError(f"{rid}: a flag does not begin with its kind")
    for k, n in NOTES.items():
        if set(n) != {"records", "note"} or not isinstance(n["records"], list):
            raise AssertionError(f"NOTES[{k!r}]: each note names its records and its text")
    if NOTES["R734 vs PR #14"]["records"] != sorted(set(TEXT) - set(G5_EQUAL_TO_BUILD)):
        raise AssertionError("NOTES['R734 vs PR #14'] names every G5 record that differs from the build")
    if set(OUTSIDE) - set(TEXT):
        raise AssertionError("OUTSIDE names a record step G5 does not touch")


_check_tables()


# ---------------------------------------------------------------------------- the step

def in_step(rec: dict) -> bool:
    """The three token lists have the same length, with dividers and line breaks at the same indices (R731's test)."""
    lists = [rec.get(f) or [] for f in LISTS]
    if len({len(x) for x in lists}) > 1:
        return False
    return all(len({x[k] == mark for x in lists}) == 1 for mark in (DIVIDER, NL) for k in range(len(lists[0])))


def _simulate(rid: str, rec: dict):
    """One G5 record's edits and fragments run on copies, in order: (lists, strings, failures). An empty old fragment
    sets a field only where it is empty."""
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
            if old == "":
                if strings[f] != "":
                    bad.append(f"{rid}.{f}: an empty fragment sets an empty field only; the field is not empty")
                    break
                strings[f] = new
                continue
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
    if not bad and any(e[0] == "duplicate_record_emptied" for e in spec["edits"]) and any(lists[f] for f in LISTS):
        bad.append(f"{rid}: an emptied record keeps tokens after its edit")
    return lists, strings, bad


def record_guards(rid: str, rec: dict) -> list:
    """The failures of one G5 record against the tokens and fragments its edits expect (empty when all hold)."""
    return _simulate(rid, rec)[2]


def guards(base: dict) -> list:
    """The baseline-anchored G5 records (after_steps []): every edit's expected baseline tokens and fragments. The other
    records are guarded inside R710's build, where step G5 runs."""
    bad = []
    for rid in sorted(TEXT):
        if not TEXT[rid]["after_steps"]:
            bad += record_guards(rid, base[rid]) if rid in base else [f"{rid}: not in the baseline"]
    return bad


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's G5 corrections in place. Returns the log entries [(kind, locus, before, after, ref)]; a
    parsedInscription and transcription with the same fragment list share one row, as in R728-R732; a string row's kind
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


# ---------------------------------------------------------------------------- R734's annotation pass

def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def resolution_failures(rid: str, res: dict, corpus: dict, rows: set, r729, r730, r731, r732) -> list:
    """The checks an inherited resolution's own round made, repeated on the new layer (empty when all hold): R729's and
    R730's by R731's checker, R729's six with the text R731's step T wrote (as R732 re-checks them), R732's as R732
    made them (its rows are in the change log, and its reading occurs once with its glosses)."""
    if res["round"] in ("R729", "R730"):
        bad = r731._resolution_failures(rid, res, corpus, rows, r729, r730)
        if res["round"] == "R729" and res["translatedWords"].startswith("in step since R731's step T: "):
            bad = [b for b in bad if "(legacy)" not in b]
            if r732._r731_resolution_text(rid, res, corpus, r729) != res["translatedWords"]:
                bad.append(f"{rid}: R731's translatedWords text no longer describes the layer")
        return bad
    if res["round"] == "R732":
        e = [x for x in r732.RESOLVED_VARIANTS.get(rid, []) if x["decision"] == res["decision"]]
        if len(e) != 1:
            return [f"{rid}: R732's resolution {res['decision']} is not in its table"]
        e, bad = e[0], []
        for step, *row in e["rows"]:
            if (rid, step, *row) not in rows:
                bad.append(f"{rid}: the step {step} row {row} is gone")
        tw, trw = corpus[rid].get("transliteratedWords") or [], corpus[rid].get("translatedWords") or []
        n = len(e["reading"])
        pos = [i for i in range(len(tw) - n + 1) if tw[i:i + n] == e["reading"]]
        if len(pos) != 1 or trw[pos[0]:pos[0] + n] != e["glosses"]:
            bad.append(f"{rid}: R732's reading does not occur once with its glosses")
        return bad
    return [f"{rid}: an inherited resolution of round {res['round']}"]


def _layer_entry(rid: str, lay: dict, corpus: dict, log_rows: list, r731) -> dict:
    """R734's own 'layer' entry, checked as R730-R732 check theirs: a row of its step holds the reading (as a run of
    tokens), and the reading occurs once in transliteratedWords."""
    after = " ".join(lay["reading"])
    if not r731._row_holds(log_rows, rid, lay["step"], show(lay["reading"]), exact=False):
        raise AssertionError(f"R734 {rid}: no step {lay['step']} row holds {after!r}")
    if not r731._occurs_once(corpus[rid].get("transliteratedWords") or [], lay["reading"]):
        raise AssertionError(f"R734 {rid}: {after!r} does not occur once in transliteratedWords")
    return {"round": "R734", "step": lay["step"], "reading": after, "note": lay["note"]}


def annotate(corpus: dict, variants: dict, resolved: dict, flags: dict, log_rows: list, held: dict, decisions: list,
             r729=None, r730=None, r731=None, r732=None):
    """R734's annotation pass, run by R710's build after step H. The inherited variants, resolutions and flags come from
    R732's tail, run on a copy of the corpus forked after step G4. Every inherited 'layer' entry and resolution is
    re-checked against the new transliteratedWords and change log, each as its round checked it (R732's own resolutions
    as R732 made them, which R731's checker does not know), and so are the tokens and held marks that R731's and R732's
    LAYER_UPDATES point at; a failure must be covered by LAYER_UPDATES or RESOLUTION_UPDATES, and any other failure
    raises, as does an update that covers nothing. Moves R732's MA 6a variant, which step G5 settles, to
    resolved_variants (matched by locus and source prefix), and adds R734's open variants (their 'layer' entries
    checked) and flags. Returns (variants, resolved, flags)."""
    r729 = r729 or _load_mod("r729_for_r734", "analysis/r729_open_items_errata.py")
    r730 = r730 or _load_mod("r730_for_r734", "analysis/r730_complex_signs_errata.py")
    r731 = r731 or _load_mod("r731_for_r734", "analysis/r731_open_leads_errata.py")
    r732 = r732 or _load_mod("r732_for_r734", "analysis/r732_fields_round_errata.py")
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    resolved = {k: copy.deepcopy(v) for k, v in resolved.items()}
    flags = {k: list(v) for k, v in flags.items()}
    rows = {tuple(r[:6]) for r in log_rows}
    # 1. the inherited 'layer' entries (R729-R732), re-checked
    layer_fail = []
    for rid in sorted(set(variants) | set(resolved)):
        for x in variants.get(rid, []) + resolved.get(rid, []):
            if "layer" in x and not r731._layer_holds(rid, x["layer"], corpus, log_rows):
                layer_fail.append((rid, x["locus"], x["layer"]["reading"]))
    covered = {(u["record"], u["match"]["locus"], u["match"]["layer_reading"]) for u in LAYER_UPDATES
               if u.get("pop") == "layer"}
    stray = [f for f in layer_fail if f not in covered]
    if stray:
        raise AssertionError(f"R734: inherited 'layer' entries fail on the new layer: {stray}")
    unused = sorted(covered - set(layer_fail))
    if unused:
        raise AssertionError(f"R734: a layer update pops an entry that still holds: {unused}")
    # 2. the inherited resolutions
    for rid in sorted(resolved):
        for x in resolved[rid]:
            res = x["resolution"]
            bad = resolution_failures(rid, res, corpus, rows, r729, r730, r731, r732)
            if bad and RESOLUTION_UPDATES.get(rid, {}).get("decision") != res["decision"]:
                raise AssertionError(f"R734: an inherited resolution fails on the new layer: {bad}")
    # 3. R731's and R732's notes point at their tokens (and R731's at its held marks)
    for u in list(r731.LAYER_UPDATES) + list(r732.LAYER_UPDATES):
        tw = corpus[u["record"]].get("transliteratedWords") or []
        bad = [i for i, tok in u.get("check", {}).items() if i >= len(tw) or tw[i] != tok]
        if "held" in u and held.get((u["record"], u["held"]["token"])) != (u["held"]["label"], u["held"]["mark"]):
            bad.append("held")
        if bad:
            raise AssertionError(f"R734: an inherited note on {u['record']} no longer points at its tokens ({bad})")
    # 4. R734's updates of inherited variants
    for u in LAYER_UPDATES:
        rid, m = u["record"], u["match"]
        hits = [x for x in variants.get(rid, []) if x.get("locus") == m["locus"]
                and x.get("source", "").startswith(m["source_prefix"])
                and ("layer_reading" not in m or x.get("layer", {}).get("reading") == m["layer_reading"])]
        if len(hits) != 1 or "note" in hits[0]:
            raise AssertionError(f"R734 {rid}: the variant at {m['locus']!r} is not open exactly once without a note")
        tw = corpus[rid].get("transliteratedWords") or []
        for i, tok in u.get("check", {}).items():
            if tw[i] != tok:
                raise AssertionError(f"R734 {rid}: token {i} is {tw[i]!r}, not {tok!r}")
        if u.get("pop"):
            hits[0].pop(u["pop"])
        hits[0]["note"] = u["note"]
    # 5. R732's variants that step G5 settles (matched by their locus and source prefix)
    for rid, entries in sorted(RESOLVED_VARIANTS.items()):
        for e in entries:
            m = e["match"]
            hits = [x for x in variants.get(rid, []) if x.get("locus") == m["locus"]
                    and x.get("source", "").startswith(m["source_prefix"])]
            if len(hits) != 1:
                raise AssertionError(f"R734 {rid}: the variant to resolve is not open exactly once ({len(hits)})")
            for step, *row in e["rows"]:
                if (rid, step, *row) not in rows:
                    raise AssertionError(f"R734 {rid}: the step {step} row {row} is not in the change log")
            tw, trw = corpus[rid].get("transliteratedWords") or [], corpus[rid].get("translatedWords") or []
            n = len(e["reading"])
            pos = [i for i in range(len(tw) - n + 1) if tw[i:i + n] == e["reading"]]
            if len(pos) != 1 or trw[pos[0]:pos[0] + n] != e["glosses"]:
                raise AssertionError(f"R734 {rid}: the reading does not occur once with its glosses")
            hit = hits[0]
            variants[rid].remove(hit)
            if not variants[rid]:
                del variants[rid]
            resolved.setdefault(rid, []).append({**hit, "resolution": {
                "round": "R734", "decision": e["decision"], "step": ", ".join(r[0] for r in e["rows"]),
                "reading": " ".join(e["reading"]), "reads": e["reads"], "ref": e["ref"],
                "translatedWords": "in step since R734's step G5: " + "; ".join(
                    f"'{g}' for {t}" for g, t in zip(e["glosses"], e["reading"]))}})
    # 6. R734's own variants and flags
    for rid, vs in OPEN_VARIANTS.items():
        if rid not in corpus:
            raise AssertionError(f"R734: open variant on {rid}, which is not a record")
        for v in vs:
            v = copy.deepcopy(v)
            if "layer" in v:
                v["layer"] = _layer_entry(rid, v["layer"], corpus, log_rows, r731)
            variants[rid] = variants.get(rid, []) + [v]
    for rid, fl in FLAGS.items():
        if rid not in corpus:
            raise AssertionError(f"R734: a flag on {rid}, which is not a record")
        flags[rid] = flags.get(rid, []) + list(fl)
    return variants, resolved, flags


# ---------------------------------------------------------------------------- censuses

def read_build(path: Path) -> dict:
    """The PR build's inscriptions map, parsed with the repository's reader (tools/lineara_js_to_json.py)."""
    spec = importlib.util.spec_from_file_location("lineara_js_to_json_r734", ROOT / "tools" / "lineara_js_to_json.py")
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


SOURCE_ROUNDS = ("R728:", "R729:", "R730:", "R731:", "R732:", "R734:")


def _explained(rid: str, layer: dict, notes: dict) -> list:
    why = [k for k, n in notes.items() if rid in n["records"]]
    ov = (layer[rid].get("r710") or {}).get("open_variants", [])
    if any(v.get("source", "").startswith(SOURCE_ROUNDS) for v in ov):
        why.append("open_variant")
    return why


def build_check(layer: dict, build: dict, undo: dict, notes: dict) -> dict:
    """Step G5's records in the regenerated layer against the PR build (transliteratedWords without step H's marks),
    and the other fields in which the build differs from the layer in G5's records."""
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


def census(base: dict, build: dict, layer: dict, undo: dict, notes: dict) -> dict:
    """Every record whose text differs from the PR build (step H's marks set aside): whether the build changes it
    against the baseline, the layer's correction classes, and what explains the difference. A record that differs
    must be listed in R729's to R734's NOTES or carry an R728-R734 open variant."""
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


def step_h_rows(pre_rows: list, rows: list, pre_held: dict, held: dict, edge_ref: str) -> dict:
    """Step H on R732's layer against R734's, counted by (record, token before H, mark): the rows that go and come with
    step G5, R732-04's edge marks on both layers, and the withheld marks by label on both layers."""
    old = collections.Counter((r[0], r[4], r[5]) for r in pre_rows if r[1] == "H")
    new = collections.Counter((r[0], r[4], r[5]) for r in rows if r[1] == "H")
    edge = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] == edge_ref)
    edge_pre = sorted((r[0], int(r[3].split()[1])) for r in pre_rows if r[1] == "H" and r[6] == edge_ref)
    loci = lambda rr: {(r[0], r[4], r[5]): r[3] for r in rr if r[1] == "H"}  # noqa: E731
    lo, ln = loci(pre_rows), loci(rows)
    moved = sorted([k[0], k[1], k[2], lo[k], ln[k]] for k in set(lo) & set(ln) if lo[k] != ln[k])
    lab_pre = collections.Counter(tok for tok, _ in pre_held.values())
    lab_new = collections.Counter(tok for tok, _ in held.values())
    return {"r732_rows": sum(old.values()), "r734_rows": sum(new.values()),
            "gone": sorted(list(x) for x in (old - new).elements()),
            "added": sorted(list(x) for x in (new - old).elements()),
            "moved": moved, "edge": [list(x) for x in edge], "edge_unchanged": edge == edge_pre,
            "withheld": [sum(lab_pre.values()), sum(lab_new.values())],
            "withheld_labels_moved": {k: [lab_pre.get(k, 0), lab_new.get(k, 0)]
                                      for k in sorted(set(lab_pre) | set(lab_new))
                                      if lab_pre.get(k, 0) != lab_new.get(k, 0)}}


def inner_losses(rows: list, edge_ref: str) -> list:
    """Step H's rows by R731's rule (edge marks aside) that keep a [?] inside a word: (record, token index)."""
    return [(r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] != edge_ref and "-[?]-" in r[5]]


def signs(tokens: list) -> set:
    """The legible signs and numerals of a record's tokens: '-' and '+' parts, edge marks stripped, lost signs, line
    breaks, dividers and lacunae aside."""
    out = set()
    for t in tokens:
        if t in (NL, DIVIDER) or LACUNA in t:
            continue
        for p in re.split(r"[-+]", t):
            p = p.lstrip("]").rstrip("[")
            if p and p != LOST:
                out.add(p)
    return out


def duplicate_census(pre: dict, layer: dict) -> dict:
    """The emptied records against their keepers: the tokens each held on R732's layer, that its lists are empty and
    its glyph strings the site's on the new layer, and whether its legible signs are all in its keeper's tokens there
    (an exception must be recorded in KEEPER_READS_OTHERWISE); the records with tokens and the empty records on both
    layers."""
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    rec_out = {}
    for rid, keeper in DUPLICATES.items():
        before = pre[rid].get("transliteratedWords") or []
        s_rid, s_keep = signs(before), signs(layer[keeper].get("transliteratedWords") or [])
        rec_out[rid] = {"keeper": keeper, "tokens_r732": show(before).replace(NL, "/"),
                        "keeper_tokens": show(layer[keeper].get("transliteratedWords") or []).replace(NL, "/"),
                        "empty": all(not (layer[rid].get(f) or []) for f in LISTS),
                        "strings_the_sites": all(layer[rid].get(f) == base[rid].get(f) for f in STRINGS),
                        "signs": sorted(s_rid), "signs_missing_in_keeper": sorted(s_rid - s_keep),
                        "keeper_reads_otherwise": KEEPER_READS_OTHERWISE.get(rid)}
    with_tokens = lambda lay: sorted(r for r, x in lay.items() if x.get("words"))  # noqa: E731
    empty = lambda lay: sorted(r for r, x in lay.items() if not (x.get("words") or []))  # noqa: E731
    return {"records": rec_out,
            "unexplained": sorted(r for r, x in rec_out.items() if not x["empty"] or not x["strings_the_sites"]
                                  or bool(x["signs_missing_in_keeper"]) != bool(x["keeper_reads_otherwise"])),
            "records_with_tokens": [len(with_tokens(pre)), len(with_tokens(layer))],
            "empty_records": [len(empty(pre)), len(empty(layer))],
            "now_empty": sorted(set(empty(layer)) - set(empty(pre)))}


def lost_sign_census(layer: dict) -> dict:
    """The tokens that carry a lost sign's [?] outside a complex sign, by where the [?] stands, and the uncounted gaps
    (each a [?] inside a word, in a record with its flag)."""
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
    sign), on R732's layer and on the new layer, with the types each loses and gains (R732's adoption census)."""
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
    """R732's census, extended to step G5: every record's three token lists (none is expected out of step), and, in the
    records an earlier step corrected (F, G and G2 aside, which set translatedWords themselves), the tokens that step
    changed in place while translatedWords keeps the baseline's gloss: a relabel that keeps the site's gloss by design
    (step C, step G3), a word with a lost sign that keeps the word's gloss (steps G4 and G5: its label without the [?]
    parts is the baseline's), or a stale gloss (none is expected)."""
    fixes = {"*319": "*904", "*559": "*560"}
    g3_relabels = {(rid, before[0][0], after[0][0]) for rid, spec in r731.TEXT.items()
                   for _, fields, _, before, after in spec["edits"] if fields == TL and len(before) == len(after) == 1}
    out_of_step = sorted(rid for rid, rec in layer.items() if not in_step(rec))
    stale, design = {}, {"C": [], "G3": [], "G4": [], "G5": []}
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


def corrigenda_census(rows: list) -> dict:
    """I1's classification of GORILA V's corrigenda rows (LINA_R734_INPUTS), counted by class, against the recorded
    summary; the rows step G5 applies as corrections (decision Q6 B adds HT 9b's OPEN_VARIANT row)."""
    by_class = dict(sorted(collections.Counter(r["class"] for r in rows).items()))
    corr = sorted({r["record"] for r in rows if r["class"] == "CORRECTION"})
    return {"rows": len(rows), "classes": by_class,
            "as_recorded": by_class == dict(sorted(CENSUS_SUMMARY["corrigenda"]["classes"].items()))
            and len(rows) == CENSUS_SUMMARY["corrigenda"]["rows"],
            "correction_rows": corr}


def annotation_counts(layer: dict) -> dict:
    ann = [r.get("r710") or {} for r in layer.values()]
    return {"open_variants": sum(len(a.get("open_variants", [])) for a in ann),
            "open_variant_records": sum(1 for a in ann if a.get("open_variants")),
            "resolved_variants": sum(len(a.get("resolved_variants", [])) for a in ann),
            "resolved_variant_records": sum(1 for a in ann if a.get("resolved_variants")),
            "flags": sum(len(a.get("flags", [])) for a in ann),
            "flag_records": sum(1 for a in ann if a.get("flags"))}


# ---------------------------------------------------------------------------- main

def _jsonable(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


def _read_tsv(path: Path):
    if not path.exists():
        return None
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    w("=" * 78)
    w("R734 -- GORILA V'S CORRIGENDA, DUPLICATE RECORDS AND R732'S MECHANICAL LEADS, AS DATA (post hoc)")
    w("=" * 78)
    w()
    bad = guards(base)
    anchored = [rid for rid in sorted(TEXT) if not TEXT[rid]["after_steps"]]
    w(f"GUARDS   {len(anchored)} baseline-anchored G5 records: {'all hold' if not bad else 'FAIL: ' + '; '.join(bad)}; "
      f"the {len(TEXT) - len(anchored)} others are guarded inside R710's build")
    if bad:
        raise SystemExit("the baseline differs from the tokens R734 was written against")
    r710 = _load_mod("r710_for_r734", "analysis/r710_current_corpus.py")
    r731, r732 = r710.r731, r710.r732
    _, layer, log, *_ = r710.build()
    pre, pre_log = r710.build(with_r734=False)[1:3]                 # R732's layer
    undo = h_undo(log.rows)
    rows_g5 = [r for r in log.rows if r[1] == "G5"]
    by_change = collections.Counter(c for spec in TEXT.values() for c in spec["changes"])
    w(f"STEP G5  {len(TEXT)} records, {len(rows_g5)} rows; records by change group: " + ", ".join(
        f"{k} {v}" for k, v in sorted(by_change.items())))
    for rid in sorted(TEXT):
        for _, _, kind, locus, before, after, _ in [r for r in rows_g5 if r[0] == rid]:
            w(f"  {rid:<12} {kind:<30} {locus:<44} '{before}' -> '{after}'".replace("\n", "/").replace(LACUNA, "#"))
        w(f"               {', '.join(TEXT[rid]['changes'])}; tokens {len(pre[rid].get('words') or [])} -> "
          f"{len(layer[rid].get('words') or [])}")
    w()
    hr = step_h_rows(pre_log.rows, log.rows, pre_log.held, log.held, r732.EDGE_REF)
    inner = inner_losses(log.rows, r732.EDGE_REF)
    w(f"STEP H   R732's rule, unchanged: rows {hr['r732_rows']} -> {hr['r734_rows']}; edge marks {len(hr['edge'])} "
      f"(R732's EDGE_ROWS: {hr['edge_unchanged'] and sorted(map(tuple, hr['edge'])) == sorted(r732.EDGE_ROWS)})")
    w(f"         {len(hr['gone'])} rows go with step G5: " + "; ".join(f"{a} {b} -> {c}" for a, b, c in hr["gone"]))
    w(f"         {len(hr['added'])} rows come with it: " + ("; ".join(f"{a} {b} -> {c}" for a, b, c in hr["added"])
                                                             or "none"))
    moved_h = "; ".join(f"{a} {b} -> {c}: {d} -> {e}" for a, b, c, d, e in hr["moved"])
    w(f"         rows that move: {moved_h or 'none'}")
    w(f"         withheld marks (R731's wide line) {hr['withheld'][0]} -> {hr['withheld'][1]}; labels that move: " +
      ", ".join(f"{k} {a} -> {b}" for k, (a, b) in hr["withheld_labels_moved"].items()))
    w("         rows by R731's rule with a [?] inside a word: " + ", ".join(f"{a} {i}" for a, i in inner) +
      f" (R732's INNER_LOSSES: {sorted(inner) == sorted(r732.INNER_LOSSES)})")
    if not hr["edge_unchanged"] or sorted(map(tuple, hr["edge"])) != sorted(r732.EDGE_ROWS) or \
            sorted(inner) != sorted(r732.INNER_LOSSES):
        raise SystemExit("step H's edge marks or inner losses moved")
    w()
    dup = duplicate_census(pre, layer)
    w(f"DUPLICATES {len(DUPLICATES)} records emptied by the KH 79 rule (decision Q1 A); records with tokens "
      f"{dup['records_with_tokens'][0]} -> {dup['records_with_tokens'][1]}, empty records {dup['empty_records'][0]} -> "
      f"{dup['empty_records'][1]}")
    for rid, x in dup["records"].items():
        w(f"  {rid:<11} ({x['tokens_r732']}) kept by {x['keeper']} ({x['keeper_tokens']}); signs in the keeper: "
          f"{'all' if not x['signs_missing_in_keeper'] else 'not ' + ', '.join(x['signs_missing_in_keeper'])}"
          + (f" ({x['keeper_reads_otherwise']})" if x["keeper_reads_otherwise"] else "")
          + f"; lists empty {x['empty']}, glyph strings the site's {x['strings_the_sites']}")
    if dup["unexplained"]:
        raise SystemExit(f"emptied records that are not as recorded: {dup['unexplained']}")
    ls_pre, ls = lost_sign_census(pre), lost_sign_census(layer)
    w(f"LOST SIGNS tokens with a [?] outside a complex sign: {ls_pre['tokens']} in {ls_pre['records']} records -> "
      f"{ls['tokens']} in {ls['records']} ({ls['by_position']}); uncounted gaps keep their [?] and carry the flag: "
      f"{ls['uncounted_gaps_hold']} (" + ", ".join(f"{r} {i} {t}" for r, i, t, *_ in ls["uncounted_gaps"]) + ")")
    if not ls["uncounted_gaps_hold"]:
        raise SystemExit("an uncounted gap is not as recorded")
    gs_pre, gs = glyph_string_census(pre), glyph_string_census(layer)
    gs_moves = glyph_string_moves(gs_pre, gs)
    emptied_differ = sorted(r for r in gs["differing_records"] if r in DUPLICATES)
    w(f"GLYPH STRINGS parsedInscription equal to the concatenated glyph tokens / differs / empty: {gs_pre['equal']} / "
      f"{gs_pre['differs']} / {gs_pre['empty']} -> {gs['equal']} / {gs['differs']} / {gs['empty']} "
      f"({len(emptied_differ)} of the differing records are emptied records, which keep the site's strings); "
      + "; ".join(f"{k.replace('_', ' ')}: {', '.join(v) or 'none'}" for k, v in gs_moves.items()))
    wc = word_census(pre, layer)
    for name, label in (("standard", "standard damage filter (R687/R692/R698)"), ("r705", "R705's lexicon")):
        c = wc[name]
        w(f"WORDS    {label}: {c['types'][0]} types / {c['tokens'][0]} tokens -> {c['types'][1]} / {c['tokens'][1]}; "
          f"types lost: {', '.join(c['types_lost']) or 'none'}; gained: {', '.join(c['types_gained']) or 'none'}; "
          f"tokens moved: " + (", ".join(f"{t} {a} -> {b}" for t, (a, b) in c["tokens_moved"].items()) or "none"))
    res = translated_words_residue(base, layer, undo, r731)
    w(f"TRANSLATEDWORDS records out of step: {res['n_out_of_step']}; stale glosses: {res['n_stale_in_place']}; kept by "
      f"design: " + "; ".join(f"{k} {', '.join(v)}" for k, v in res["kept_by_design"].items()))
    if res["n_out_of_step"] or res["n_stale_in_place"]:
        raise SystemExit("a record's token lists are out of step, or a gloss is stale")
    w()
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    cg_rows = _read_tsv(CORRIGENDA_TSV)
    if cg_rows is not None:
        cg = corrigenda_census(cg_rows)
        cg["input_sha256"] = text_sha(CORRIGENDA_TSV)
        if not cg["as_recorded"]:
            raise SystemExit("the corrigenda census is not the recorded one")
    else:
        cg = prev.get("corrigenda_census")
        w(f"CORRIGENDA CENSUS not present ({CORRIGENDA_TSV.name}); the recorded census stands")
    if cg:
        w(f"CORRIGENDA GORILA V 70-80, {cg['rows']} rows: " + ", ".join(f"{k} {v}" for k, v in cg["classes"].items()) +
          f"; as recorded: {cg['as_recorded']}; correction rows {', '.join(cg['correction_rows'])} (decision Q6 B adds "
          f"HT 9b's)")
    w()
    ann_pre, ann = annotation_counts(pre), annotation_counts(layer)
    n_ov = sum(len(v) for v in OPEN_VARIANTS.values())
    w(f"OPEN VARIANTS (R734: {n_ov} in {len(OPEN_VARIANTS)} records; not applied):")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            lay = f"; layer, step {v['layer']['step']}: {' '.join(v['layer']['reading'])}" if "layer" in v else ""
            w(f"  {rid:<11} {v['locus']}: {v['baseline']} (kept) / {v['alternative']} ({v['status']}{lay})")
    w("RESOLVED (R732's variants step G5 settles): " + "; ".join(
        f"{rid} {e['decision']} -> {' '.join(e['reading'])} ({e['reads']})" for rid, es in RESOLVED_VARIANTS.items()
        for e in es))
    w("LAYER UPDATES: " + ("; ".join(f"{u['record']} {u['match']['locus']}" for u in LAYER_UPDATES) or "none"))
    w(f"FLAGS    {', '.join(sorted(FLAGS))}")
    w(f"LAYER    open variants {ann_pre['open_variants']} in {ann_pre['open_variant_records']} records -> "
      f"{ann['open_variants']} in {ann['open_variant_records']}; resolved {ann_pre['resolved_variants']} -> "
      f"{ann['resolved_variants']} (in {ann['resolved_variant_records']} records); flags {ann_pre['flags']} on "
      f"{ann_pre['flag_records']} records -> {ann['flags']} on {ann['flag_records']}")
    layer_json = json.dumps(layer, ensure_ascii=False, indent=0) + "\n"           # R710's serialisation
    committed = CURRENT.exists() and CURRENT.read_text(encoding="utf-8") == layer_json
    layer_sha = hashlib.sha256(layer_json.encode("utf-8")).hexdigest()
    w(f"         R710's build sha256 {layer_sha[:16]}...; the committed layer is this build: {committed}")
    w()
    notes = {**{f"R729 {k}": v for k, v in r710.r729.NOTES.items()},
             **{f"R730 {k}": v for k, v in r710.r730.NOTES.items()},
             **{f"R731 {k}": v for k, v in r731.NOTES.items()},
             **{f"R732 {k}": v for k, v in r732.NOTES.items()}, **NOTES}
    check = cen = None
    if BUILD.exists() and hashlib.sha256(BUILD.read_bytes()).hexdigest() == BUILD_SHA256:
        build = read_build(BUILD)
        check = build_check(layer, build, undo, notes)
        cen = census(base, build, layer, undo, notes)
        if (check["unexplained"] or cen["unexplained"] or check["equal_to_build"] != G5_EQUAL_TO_BUILD
                or not check["other_fields_as_recorded"]):
            raise SystemExit("the layer differs from the PR build where nothing explains it")
    else:
        w(f"PR BUILD not present ({BUILD.name}, sha256 {BUILD_SHA256[:16]}...); the recorded check stands")
        check, cen = prev.get("build_check"), prev.get("census")
    if check:
        w(f"PR BUILD sha256 {BUILD_SHA256[:16]}...: step G5's records equal to the build: "
          f"{', '.join(check['equal_to_build']) or 'none'}; the other "
          f"{len(check['text']) - len(check['equal_to_build'])} differ, each explained; other fields the build moves "
          f"in G5's records are the recorded ones: {check['other_fields_as_recorded']}")
    if cen:
        w(f"CENSUS   the layer's text differs from the build in {len(cen['differs'])} records (step H's marks set "
          f"aside); {len(cen['build_changes_baseline'])} of them are records the build changes; equal: "
          f"{cen['equal_to_build']}")
        for k, v in sorted(cen["by_class"].items()):
            w(f"  classes {k}: {len(v)}")
        w(f"  unexplained: {', '.join(cen['unexplained']) or 'none'}")
    w()
    for k, note in NOTES.items():
        w(f"NOTE {k}: {note['note']}")
    result = {"round": "r734", "post_hoc": True, "build_sha256": BUILD_SHA256,
              "decisions": "the user's decisions of 2026-10-24: Q1 A (the KH 79 rule, which the user decided on "
                           "2026-10-23, extends to the ten other true duplicates: record, flags and the site's glyph "
                           "strings kept, the three token lists emptied, a flag names the record that keeps the text);"
                           " Q2 A (MY Zf 2 keeps the text, its transliteration and gloss labelled AI); Q3 B (PE Zg 5 "
                           "keeps OLE | *307, R731-09's OLE+*307 an OPEN_CONVENTION variant); Q4 A (the five gaps of "
                           "unknown length keep [?], with an uncounted_gap flag); Q5 B (an edition's alternative is a "
                           "per-record OPEN_EDITION variant: GORILA V's corrigenda apparatus and R732's sampled "
                           "alternatives, GORILA I-IV's apparatus a later census); Q6 B (HT 9b .1 WA-JA-PI-[?]; HT 31 "
                           "an open variant); Q7 A (HT 60 keeps 1/4 5, both editions' readings in one open variant, a "
                           "reading_unsupported flag); and the sceptics' corrections, among them S2's KN Wa 51 (the "
                           "editions' unread sign for MI)",
              "text": TEXT, "open_variants": OPEN_VARIANTS, "resolved_variants": RESOLVED_VARIANTS,
              "layer_updates": LAYER_UPDATES, "resolution_updates": RESOLUTION_UPDATES, "flags": FLAGS, "notes": NOTES,
              "duplicates": DUPLICATES, "keeper_reads_otherwise": KEEPER_READS_OTHERWISE,
              "uncounted_gaps": UNCOUNTED_GAPS, "outside": OUTSIDE, "census_summary": CENSUS_SUMMARY,
              "g5_rows": [list(r) for r in rows_g5],
              "g5_records": {rid: {f: layer[rid].get(f) for f in TEXT_FIELDS} for rid in sorted(TEXT)},
              "step_h": {**hr, "inner_losses": inner}, "duplicate_census": dup,
              "lost_signs": {"r732": ls_pre, "r734": ls},
              "glyph_strings": {"r732": gs_pre, "r734": gs, "moves": gs_moves,
                                "emptied_records_differ": emptied_differ},
              "word_census": wc, "translated_words": res, "corrigenda_census": cg,
              "annotations": {"r732": ann_pre, "r734": ann},
              "build_check": check, "census": cen,
              "layer": {"sha256": layer_sha, "committed": committed, **ann},
              "input_hashes": {"baseline": text_sha(BASELINE),
                               "r734_module": text_sha(ROOT / "analysis" / "r734_corrigenda_duplicates_errata.py")}}
    result = _jsonable(result)                                            # tuples as lists, as the report stores them
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
