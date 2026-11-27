"""
R740 -- YOUNGER'S LATER TEXT AND THE PRINTED EDITIONS: STEP G9, AS DATA (post hoc)
==================================================================================

Why. R739's census compared the two archived states of Younger's pages (2019, which the site copied, and the last
one, of 2023) and found places where his later text differs from the layer and nothing recorded names it, and entries
that only the last state has. It changed no data and left them to the user, who decided them on 2026-11-25
(DECISIONS): where the printed edition and Younger's later text agree against the record the text is corrected; where
they differ, an open variant; where his later text changes something that the layer does not take over, a note;
the documents that Del Freo and Zurbach 2011 list as doubtful get a flag, as CR Zg 3 did in R737. This module records
the decisions as data, and beside them what the lead added (DECISIONS names it): the flag of doubt on six more
documents that the list marks, and the finds of the round's data review, which an independent reviewer made on the
raw sources before any long run. R710's build applies the module behind build(with_r740): it forks a seventh time,
after step G8 (a copy runs R738's tail exactly as before, which gives the inherited annotations), then runs step G9,
R732's step H unchanged and R740's annotation pass.

What is recorded.
  TEXT (step G9, after G8 and before H), four records in R732's to R738's format, one change id each.
    R740-01  HT 154 .1 token 3 TI -> *21F[ (GORILA V 75's corrigendum and V 176's index; Younger's last state QIf-[):
             glyph, transliteration and gloss, and both glyph strings; step G9 writes the break, so step H's row on
             the token goes. R734's open variant is resolved.
    R740-02  PK Za 27: a lacuna and a divider before JA-SA-SA-RA-ME, a divider after it, and U-NA-KA with a lacuna in
             its glyph for the whole word U-NA-KA-NA-SI (step H writes U-NA-KA[); the line break stays, after the new
             divider; both glyph strings follow. The first edition's restoration of NA-SI is not written: neither
             its transcription nor Younger prints it.
    R740-03  LACH Za 1: a lacuna before MI in the glyph (step H writes ]MI), and SE and the fraction ³⁄₄ (A 732) as two
             tokens for the word SE-JE; both glyph strings take the lacuna.
    R740-04  HT 97b: SA, *332 and ¹⁄₄ for SA-RA₂, the three signs that GORILA draws, that Younger's last state prints
             and that the record's transcription stores; parsedInscription follows. R732's open variant is resolved.
  OPEN_VARIANTS (sources 'R740:'), not applied: eleven, on HT 8b, KH 21, PH 22a, ZA Zg 34, MA Zb 15, PE Zg 6, LACH Za
    1, HT 97b and PK Za 27 (the last three with a 'layer' entry), and on DRA Zg 1 and THE Zb 15 (the first edition
    alone against the record).
  RESOLVED_VARIANTS: R734's HT 154 variant and R732's HT 97b variant, which step G9 settles (R737's format).
  LAYER_UPDATES: notes on six inherited variants (HT 9a, HT 17, HT 19, HT 42+59: sign 315 in Younger's later rows; KH
    94: his later row; PE Zg 5: the name PE Wy 5 has sources), each open once without a note.
  FLAGS_REPLACED: the texts of R734's duplicate_record flag on PE Wy 5 ('PE Wy 5 has no source') and of R732's
    script_mixed flag on SAM Wa 1 (the seal's text as Younger printed it in 2019), replaced in place.
  FLAGS: 29, of the kinds attribution_disputed (thirteen records of documents that Del Freo and Zurbach 2011 list as
    doubtful: of the list's twenty such documents eighteen have a record, three of the records carried a flag of it,
    KN sceau's holds no text and gets none, and THE fr. vase gets concordance_uncertain on two records),
    concordance_uncertain, younger_later_text and reading_unverified.
  NOTE_CHECKS_SUPERSEDED, RESOLUTION_UPDATES: empty, with their checks.
  LIST_PAGES, LIST_DOUBTFUL, LIST_EXCLUDED, LIST_UNPUBLISHED, YOUNGER_CITATIONS, LIST_OTHER: Del Freo and Zurbach
    2011's list (pp. 86-93) as the lead read it on the page images, and as the round's reviewer read it independently;
    they go into the report, not into the layer.
  NOTES: the user's answers, step G9, the variants, the doubtful documents, Younger's later text, step H, what R740
    supersedes, R739's census on the new layer, the list, and leads.
  Step H: R732's, unchanged. The row on HT 154 .1's token goes (TI -> TI[); rows on LACH Za 1's token 0 (MI -> ]MI)
    and on PK Za 27's token 5 (U-NA-KA -> U-NA-KA[) come; nothing is withheld that was not: 607 rows before and 608
    after, 11 edge marks, 111 withheld marks.
Census (main()): step G9's edit against R738's layer, field by field (step H's marks set aside); step H on both
  layers; the tokens with '+[ ]'; the lost-sign tokens, the glyph strings, the word census and the translatedWords
  residue on both layers; the annotations, derived again from the tables key by key; R739's census on the new layer
  from the tables alone (every outcome that moves, by CENSUS_MOVES, with a check that holds on the new layer and fails
  on R738's; every other check of R739's tables still holds; no candidate left); the records whose text differs from
  PR #14's final build (LINA_PR14_FINAL_BUILD); Del Freo and Zurbach's list (its page images in LINA_R740_INPUTS when
  present, and its two columns of status and the entry 'inédit' of its column of editions against the new layer, in
  three tables: doubtful, excluded and unpublished). main() reads
  build() and build(with_r740=False) (R738's layer). The report records this module's text sha256 (input_hashes), so
  that its test fails when the report is older than the tables.

Claim ceiling. Errata of the digital transcription against its printed editions, where the printed edition and the
last state of Younger's page agree, and bookkeeping of open variants, notes and flags, on the user's decisions of
2026-11-25 and, where DECISIONS says so, on the lead's own judgement, which the user can strike. No reading, value,
name or affiliation beyond the listed, individually sourced corrections. GORILA (© École française d'Athènes) and the
first editions are cited by page and no image is committed. Younger's pages are cited from the Wayback Machine's
captures, and Del Freo and Zurbach 2011 from Persée's page images (local inputs, not committed). Post hoc: nothing
here was pre-registered.
Usage: r740_younger_later_text_errata.py (PR #14's final build is read from LINA_PR14_FINAL_BUILD and the page images
of Del Freo and Zurbach's list from LINA_R740_INPUTS; each is used when it is present as pinned, and the recorded
values stand where it is absent). Standard library only; deterministic.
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
OUT_DIR = ROOT / "reports" / "r740"
OUT_JSON = OUT_DIR / "younger_later_text_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r740_younger_later_text_errata_results.txt"
R737_REPORT = ROOT / "reports" / "r737" / "younger_census_errata.json"
R739_REPORT = ROOT / "reports" / "r739" / "younger_later_pages_census.json"
INPUTS = Path(os.environ.get("LINA_R740_INPUTS", ROOT / "data" / "intake" / "local" / "r740"))
LIST_FOLDER = INPUTS / "persee_delfreo_zurbach_2011" / "pages"
PRE_R740_SHA256 = "cd5066754f164a09220a809b2c9565cd679479590908a92391f7409f6c1ccec7"     # R738's layer
PRE_R740_LOG_SHA256 = "49e964153ecb4e4b9e665fbcc33df48c7d556ef856fff4be6880adc73212d824"  # R738's change log
LISTS = ("words", "transliteratedWords", "translatedWords")
WT = ("words", "transliteratedWords")
TL = ("transliteratedWords",)
TLTR = ("transliteratedWords", "translatedWords")
STRINGS = ("parsedInscription", "transcription")
TEXT_FIELDS = LISTS + STRINGS
NL = "\n"
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
LOST_ELEMENT = "+[ ]"
EARLIER_STEPS = {"A", "B", "B2", "C", "E", "F", "G", "G2", "T", "G3", "G4", "G5", "G6", "G7", "G8"}
VARIANT_STATUSES = ("OPEN_EDITION", "OPEN_EDITION_VS_YOUNGER")
FLAG_KINDS = ("attribution_disputed", "concordance_uncertain", "younger_later_text", "reading_unverified")
REPLACED_FLAG_KINDS = ("duplicate_record", "script_mixed")


def show(tokens: list) -> str:
    return " ".join(tokens).replace(DIVIDER, "DIVIDER")


def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_R738 = _load_mod("r738_for_r740", "analysis/r738_lost_elements_errata.py")     # pinned; read, never re-run

# ----------------------------------- the tables (the lead's, 2026-11-25; revised after the data review, 2026-11-27)
# R732's to R738's formats. TEXT: record -> changes: the R740 change ids; after_steps: the correction classes earlier
# steps logged for it (M aside), checked when G9 runs; edits: [(kind, fields, index, [before tuples], [after tuples])],
# one tuple entry per field, run in order, each index the one the lists have when the edit runs; strings: {field:
# [(old fragment, new fragment[, kind])]}; string_kind: the log kind of the string rows; ref: the sources, short;
# evidence: what they show. Every string that the layer or its change log carries is in TEXT[...]['ref'],
# OPEN_VARIANTS, RESOLVED_VARIANTS, LAYER_UPDATES, FLAGS_REPLACED and FLAGS; NOTES and the 'evidence' texts go into the
# report only. Indices are those of the token lists when the edit runs (no earlier step re-indexes any of the four
# records).

# glyphs (as the layer's 'words' hold them)
TI, S21F = "\U00010620", "\U00010610"                      # AB 37 TI; AB 21f, the layer's *21F
SA, RA2, A332, FR_E = "\U0001061E", "\U0001063D", "\U00010678", "\U00010743"    # SA, RA2, A 332, the fraction E (A 704)
JA, RA, ME = "\U00010631", "\U00010634", "\U0001060B"
U, NA, KA, SI = "\U00010609", "\U00010605", "\U0001063E", "\U00010624"
MI, SE, FR_JE = "\U0001063B", "\U00010608", "\U00010755"   # MI, SE, the fraction JE (A 732)
JASASARAME = JA + SA + SA + RA + ME
UNAKANASI = U + NA + KA + NA + SI
UNAKA = U + NA + KA

G9_CHANGES = ("R740-01", "R740-02", "R740-03", "R740-04")
_DECIDED = "the user's decision of 2026-11-25"
_LEAD = "the lead's addition after R740's data review, reported to the user with the round"
_LAST_HT = "the Wayback Machine's capture of 2023-12-08"        # HTtexts.html, the last state
_LAST_MISC = "the Wayback Machine's capture of 2023-11-03"      # misctexts.html, the last state

DECISIONS = {
    "the adoption round": "the user's answer of 2026-11-25 to the lead's proposal of 2026-11-24, place by place: 'yes, "
        "run the adoption round as you proposed'",
    "HT 154 .1, PK Za 27, LACH Za 1, HT 97b": "adopt where the edition and Younger's later text agree against the "
        "record (R740-01 to R740-04); what they do not share stays an open variant (LACH Za 1, HT 97b). At PK Za 27 "
        "the lead first wrote the first edition's restoration into the token (U-NA-KA[-NA-SI) and took the line "
        "break out; the round's data review showed that neither the edition's transcription nor Younger prints the "
        "restoration, and the token is U-NA-KA[, with the restorations as an open variant; the line break stays, "
        "at the word boundary nearest the corner, as the layer places it since step G2",
    "HT 8b, KH 21 .3, PH 22a, ZA Zg 34, MA Zb 15, PE 6": "open variants; the text does not change",
    "PH 9a, PH 9b, sign 315, PK Zb 24, SA We 4": "notes on the records; the tokens stay. As data: flags of the new "
        "kind younger_later_text where Younger's later text is his own (PH 9a, PH 9b, HT 62+73, KH 82, SA We 4); "
        "flags of the kind concordance_uncertain where it joins two documents that the first edition keeps apart "
        "(PK Zb 24, and PK Zg 22 with it); and notes on the open variants that quote his text of 2019 (sign 315 at "
        "HT 9a, HT 17, HT 19 and HT 42+59; KH 94; PE Zg 5)",
    "the documents that Del Freo and Zurbach 2011 mark doubtful": "a flag on each record, as at CR Zg 3 (R737): the "
        "seven that R739 knew and the proposal named, namely the five that the list marks on p. 86, the page that "
        "R737 held (ARG Zg 1, ARM Zg 1, DRA Zg 1, TEL Zb 1 as HAR Zb 1, IN Zb 1), and the two whose doubt the last "
        "state of Younger's page reports (KN Ze <56>, LACH Za 1)",
    "PK Zb 26, POR Zf 2, VRY Zb 2": "a note on each record. As data: flags of the kind reading_unverified, and of the "
        "kind concordance_uncertain for VRY Zb 2, which the list excludes as an isolated sign while the record "
        "holds two",
    "the token form at KH 8 and MA 6": "kept as R738 wrote it (the user's answer of 2026-11-25: 'yes, keep your "
        "token-form decision')",
    "the lead's additions": "not in the proposal that the user answered; reported to the user with the round, and "
        "each can be struck without touching the rest of the tables (a strike changes the layer's bytes: the chain "
        "runs again, and the counts in the documents and tests change with it). (1) The flag of doubt on six more "
        "documents that the list marks: KN Wc 23, KN Wy 43, NE Za 1, PK Zb <23>, TI Zb 1, and THE Zb 14 (the record "
        "THE Zb 15); of the list's other marked documents, KN sceau's record holds no text and gets no flag, and THE "
        "fr. vase gets the concordance flags of (2). (2) After the round's data review: the open variants on DRA Zg "
        "1 and THE Zb 15 (the "
        "first edition alone against the record); the flags concordance_uncertain on MA Zb 15, THE Zb 7, THE Zb 5 "
        "and MIL Zb 4; the flags reading_unverified on MIL Zb 2 and MIL Zb 3; and the new text of R732's flag on "
        "SAM Wa 1",
}

# ---------------------------------------------------------------------------------------- step G9: the text
TEXT = {
    "HT154.": {
        "changes": ["R740-01"], "after_steps": [],
        "edits": [
            ("sign_as_both_editions", LISTS, 3, [(TI + LACUNA, "TI", "TI")], [(S21F + LACUNA, "*21F[", "*21F")]),
        ],
        "strings": {
            "parsedInscription": [(TI + LACUNA, S21F + LACUNA)],
            "transcription": [(TI + LACUNA, S21F + LACUNA)],
        },
        "string_kind": "sign_as_both_editions",
        "ref": "GORILA V 75 (corrigenda to I 243, row HT 154.1: '*21f-[' with 21f underdotted, in both copies) and "
               "V 176 ('21f-[', class D, at HT 154.1), against GORILA I 243 ('TI-[' with TI underdotted, in both "
               "copies); Younger HT 154 in the last state of his page (" + _LAST_HT + ": '.1 QIf-[' in the "
               "statement column, QIf underlined; the heading cites 'GORILA I: 242-243; V: 75') against his page of "
               "2019, which the site copied ('.1 TI-['); R734's open variant on token 3; R739's census (CHANGES, HT "
               "154); " + _DECIDED,
        "evidence": "GORILA I 243 printed TI, underdotted, and a break at HT 154 .1. GORILA V 75's corrigendum "
                    "prints another sign there, underdotted too, which V 176's index files as 21f at the head of a "
                    "sign-group ('21f-['). Younger's page of 2019, which the site copied, had TI-[ with GORILA I "
                    "and the record; in the last state of his page he reads QIf-[, underlined, and cites GORILA V "
                    "75. So the edition, in its corrigenda, and Younger now read the same sign against the record, "
                    "and R734's open variant (GORILA V against GORILA I, Younger and the record) is settled "
                    "(RESOLVED_VARIANTS). The token takes the sign in its glyph, its transliteration and its "
                    "gloss, as step F did at SKO Zc 1 and step G4 at PR Za 1 when a syllabic sign was read "
                    "otherwise; the layer's label of sign 21f is *21F (as in *21F-TU-NE). Step G9 writes the break "
                    "mark itself: R731's step H withholds a mark from a single sign written by number, as from a "
                    "logogram, but GORILA V 176 files the sign as the first of a sign-group, with its hyphen, and "
                    "Younger sets 'QIf-[' in his statement column, so the token is a word fragment, as R731's "
                    "WORD_FRAGMENTS are (PH 15b, PH 17a, PH 26). Step H's row on the token (TI to TI[) goes, and no "
                    "mark is withheld. Both glyph strings take the sign (the fragment TI LACUNA occurs once in "
                    "each). The layer does not mark the doubt (GORILA's underdots, on the old sign and on the new "
                    "one, and Younger's underlining), as it marks no doubtful sign."},
    "PKZa27": {
        "changes": ["R740-02"], "after_steps": [],
        "edits": [
            ("dividers_and_break_as_both_editions", LISTS, 0,
             [(JASASARAME, "JA-SA-SA-RA-ME", "this dedication"), (NL, NL, NL),
              (UNAKANASI, "U-NA-KA-NA-SI", "requesting")],
             [(LACUNA, LACUNA, LACUNA), (DIVIDER, DIVIDER, DIVIDER),
              (JASASARAME, "JA-SA-SA-RA-ME", "this dedication"), (DIVIDER, DIVIDER, DIVIDER), (NL, NL, NL),
              (UNAKA + LACUNA, "U-NA-KA", "U-NA-KA")]),
        ],
        "strings": {
            "parsedInscription": [(JASASARAME + NL + UNAKANASI,
                                   LACUNA + DIVIDER + JASASARAME + DIVIDER + NL + UNAKA + LACUNA)],
            "transcription": [(JASASARAME + NL + UNAKANASI,
                               LACUNA + DIVIDER + JASASARAME + DIVIDER + NL + UNAKA + LACUNA)],
        },
        "string_kind": "dividers_and_break_as_both_editions",
        "ref": "Knappett, Del Freo and Zurbach 2017, the first edition (papers/PKZa27.pdf), 73-74 (eight signs, "
               "'separated by a word divider into two groups of five and three signs', and 'Just before the "
               "five-signs sequence there is another word divider'; the first sequence 'begins on the small side of "
               "the fragment (side a) and continues on the longer side (side b)'), 78 (the transcription: the signs "
               "in two lines, '.a' with a break, a divider and three signs, '.b' with two signs, a divider, three "
               "signs and '-[', and the note '.b Traces at right compatible with' NA, underdotted; then one line of "
               "sign numbers, '.a-b ] , AB 57-31-31-60-13 , 10-06-77-[' with 10 underdotted) and 79 (the last "
               "sequence 'can be restored as' U-NA-KA-[NA-SI] or U-NA-KA-NA[-SI]: restorations, which the "
               "transcription does not print); Younger PK Za 27, an entry that the last state of his page adds ("
               + _LAST_MISC + ": 'a-b:] • JA-SA-SA-RA-ME • U-NA-KA-[', U underlined; no restoration); R736's "
               "census and R737's note of leads (the dividers); R739's census (ADDED, PK Za 27); " + _DECIDED
               + "; the round's data review (the restoration is not written)",
        "evidence": "The record wrote the two words with a line break between them and no divider, and the second "
                    "word whole, U-NA-KA-NA-SI. The first edition prints the signs in two lines, .a and .b (the "
                    "corner between the faces falls after JA-SA-SA), and its line of sign numbers as one, '.a-b'; "
                    "Younger prints one line, 'a-b:'. Both have a break, a word divider, JA-SA-SA-RA-ME, a word "
                    "divider, and U-NA-KA with a hyphen into the break, and neither prints a sign after it: NA-SI "
                    "is the edition's restoration (p. 79), offered beside a second one, and Younger does not "
                    "restore. They agree against the record, so the layer takes their text: a lacuna token and a "
                    "divider before the first word, a divider after it, and the second word as far as it is read, "
                    "the glyphs U NA KA and a lacuna, to which step H adds the break mark, U-NA-KA[, as PK Za 20 "
                    "has ]U-NA-KA[. The gloss follows the reading: 'U-NA-KA', the site's gloss of the token at PK "
                    "Za 20, not 'requesting', its gloss of the whole word. The line break stays, after the new "
                    "divider: where a word runs across a corner, the site's KO Za 1 and the layer since step G2 "
                    "(the user's decision of 2026-10-14) put the break at the word boundary nearest the corner (KO "
                    "Za 1 after I-DA-A and before I-PI-NA-MA; IO Za 12, PK Za 11's A-SA-SA-RA-ME and PK Za 16 "
                    "before the word; IO Za 16, KN Za 10 and PK Za 14 after it). Here the corner falls after "
                    "JA-SA-SA, two signs before the word's end, so the break follows the word and its divider: the "
                    "record's break is the layer's rendering of the edition's corner, not an error. Both glyph "
                    "strings follow, each keeping its line break; the transcription keeps the site's break "
                    "between the words: unlike the transcriptions of those records, it never marked the corner. "
                    "The lead's first version "
                    "took the line break out and wrote the restoration into the token, as U-NA-KA[-NA-SI in R731's "
                    "notation A, which IO Za 9 has for the same word; the round's data review showed the "
                    "difference: at IO Za 9 the editions print the restored signs, here the transcription stops at "
                    "the break. The two restorations are an open variant. The layer does not mark the doubt on U."},
    "LACHZa1": {
        "changes": ["R740-03"], "after_steps": [],
        "edits": [
            ("break_as_both_editions", WT, 0, [(MI, "MI")], [(LACUNA + MI, "MI")]),
            ("logogram_and_fraction_not_a_word", LISTS, 4, [(SE + FR_JE, "SE-JE", "SE-JE")],
             [(SE, "SE", "SE"), (FR_JE, "³⁄₄", "³⁄₄")]),
        ],
        "strings": {
            "parsedInscription": [(MI + DIVIDER, LACUNA + MI + DIVIDER)],
            "transcription": [(MI + DIVIDER, LACUNA + MI + DIVIDER)],
        },
        "string_kind": "break_as_both_editions",
        "ref": "Finkelberg, Uchitel and Ussishkin 1996, the first edition (papers/LACHZa1.pdf), 195 (the inscription "
               "'is presently broken on both sides'), 197 ('five signs, a numeral, and two word divider marks'; the "
               "line of sign numbers begins '-*7]3(?)' and ends '*09 *732', the line of Linear B values reads "
               "'-m]i(?) ' ri-da-u ' SE JE[') "
               "and 198 (the first sign 'badly broken' and 'the last syllable of the first word of the "
               "inscription'; '*732 (JE) is a fractional sign'); Younger LACH Za 1, an entry that the last state "
               "of his page adds (" + _LAST_MISC + ": 'a.1 | ]MI* RI-DA-U | SE | | J E', SE in the logogram column "
               "and J E in the fraction column); R739's census (ADDED, LACH Za 1); " + _DECIDED,
        "evidence": "The record wrote MI, a divider, RI-DA-U, a divider and a word SE-JE, with no break. The first "
                    "edition reads five signs, a numeral and two word dividers: the last syllable of a first word "
                    "whose beginning is lost, then RI-DA-U, then SE and the fraction sign *732, JE. Its bracket "
                    "stands inside the first sign, '-*7]3(?)' and '-m]i(?)': only the lower angle of the sign "
                    "survives (p. 198), and the reading has a question mark. Younger prints ']MI*', with an "
                    "asterisk that his page does not explain, RI-DA-U, the logogram SE and the fractions J E. They "
                    "agree against the record in two points, and step G9 writes both: a loss before MI, and SE as a "
                    "logogram followed by a fraction, not a word SE-JE. For the loss the glyph of token 0 takes a "
                    "lacuna before MI, and step H writes ]MI, as it does at HT 135a; the layer's ]MI stands for a "
                    "sign that is itself partly lost and doubtful, and the layer marks neither. For the fraction "
                    "the token SE-JE becomes SE and the layer's label of the glyph A 732, which the record already "
                    "stores (the label it has in every other token of that glyph); the glosses follow. R739's "
                    "census named the second point alone. What the two do not share stays an open variant: the "
                    "break after the fraction, which the edition prints in its line of Linear B values and not in "
                    "its line of sign numbers (p. 195 has the inscription broken on both sides); the fraction as "
                    "one sign or as J and E; and the two word dividers, which the edition and the record have and "
                    "Younger does not print. The site's gloss of MI, 'liquid?', stays, as at HT 135a."},
    "HT97b": {
        "changes": ["R740-04"], "after_steps": [],
        "edits": [
            ("signs_as_both_editions", LISTS, 0, [(SA + RA2, "SA-RA₂", "SA-RA₂")],
             [(SA, "SA", "SA"), (A332, "*332", "*332"), (FR_E, "¹⁄₄", "¹⁄₄")]),
        ],
        "strings": {
            "parsedInscription": [(SA + RA2, SA + A332 + FR_E)],
        },
        "string_kind": "signs_as_both_editions",
        "ref": "GORILA I 159 (side b: three signs in both copies, SA and two more) and GORILA V 73 (corrigenda to I "
               "159, tabular copy: the three signs, each underdotted); GORILA V 196 (SA by itself at HT 97b), V 301 "
               "(332 standing alone, class A, at HT 97b and HT 107.3) and V 317 (the fraction E, A 704, at HT 97b); "
               "Younger HT 97 in the last state of his page (" + _LAST_HT + ": 'b. | SA-*332 E' in the logogram "
               "column, *332 and E underlined; 'I give the reading that GORILA draws') against his page of 2019, "
               "which the site copied ('b. SA-RA2', both signs underlined); the record's transcription, which "
               "stores SA, A 332 and A 704; R732's open variant on token 0; R739's census (CHANGES, HT 97); "
               + _DECIDED,
        "evidence": "The record's token lists and its parsedInscription held Younger's reading of 2019, SA-RA2, "
                    "while its transcription stored GORILA's three signs (SA, A 332, the fraction E), and R732 "
                    "recorded GORILA's reading as an open variant. In the last state of his page Younger gives "
                    "'the reading that GORILA draws', SA, *332 and E, and keeps SA-RA2 only as a question ('Is it "
                    "possible that the signgroup on HT 97b is a badly written *31-*76 SA-RA2', then pictures of the "
                    "two signs and a question mark). GORILA V's index files each of the three by itself at HT 97b: "
                    "SA (V 196), 332 (V 301, class A) and the fraction E (V 317). So the edition and Younger now "
                    "read the same three signs against the token lists, and R732's variant is settled "
                    "(RESOLVED_VARIANTS). The three tokens are SA, *332 (the label that HT 107 .3 has for the "
                    "glyph) and the layer's label of the fraction E; the glyphs are the ones that the record's "
                    "transcription already stores, and the glosses follow. parsedInscription takes them; "
                    "transcription is unchanged. How the signs are grouped stays open: GORILA V files SA and 332 "
                    "apart, and Younger joins them with a hyphen. The layer does not mark the doubt (the "
                    "corrigendum's underdots on all three signs, Younger's underlining of *332 and E)."},
}

# ------------------------------------------------------------------------------------------ open variants
OPEN_VARIANTS = {
    "HT8b": [{
        "locus": "lines .1 and .3 (tokens 0 and 7)",
        "baseline": "SU-PU₂-*188 and PA₃-*188 (two groups, each with *188 as its last sign)",
        "alternative": "SU-PU₂ | *188 and PA₃ | a mark | *188: *188 set apart as a logogram, and after PA₃ a mark "
                       "(the columns of GORILA V 70's corrigendum; Younger's main table in the last state of his "
                       "page, which sets PA₃ in the logogram column and reads the mark as a numeral 1, underlined)",
        "status": "OPEN_EDITION",
        "source": "R740: GORILA V 70 (corrigenda to I 17, rows HT 8b.1 and b.3: *188 in the logogram column after "
                  "SU PU2 and after PA3; after PA3 a mark in both copies, an upright stroke with a dot beneath it, "
                  "in the tabular copy outside the number column) against GORILA V's own index, which keeps the "
                  "groups 58-29-188 (V 233) and 56-188 (V 226), and every field of the record. Younger HT 8 in the "
                  "last state of his page (" + _LAST_HT + ") follows the corrigendum's columns in his main table "
                  "('b.1 | SU-PU2 | *188 | 1', 'b.3 | | PA3 | 1' with the 1 underlined, 'b.3 | | *188 | 2'; the "
                  "heading cites GORILA V 70), where his page of 2019, which the site copied, had 'SU-PU2-*188' and "
                  "'PA3-*188'. The second table of his entry still writes the two groups, his remarks at HT 63 and "
                  "PSE Zb 1 the first of them, and his remark on the sum ('new list with b.3-4: 5 2 1 EF J 1 F = 9 "
                  "JE FF') is word for word that of 2019, written before the new 1. R734 read the corrigendum and "
                  "kept the tokens by R730-03's rule (GORILA V's index keeps the groups), 'as Younger and every "
                  "field do': his main table no longer does. What the mark after PA3 is (a unit, as Younger reads "
                  "it, a divider or an editorial mark) is not decided. R739's census (CHANGES, HT 8; GORILA V 70 "
                  "read for it); " + _DECIDED + " (an open variant; the tokens stay)",
    }],
    "KH21": [{
        "locus": "line .3 (token 10)",
        "baseline": "*306-QE-DU[ (one group of three signs: Younger's text of 2019, which the record has)",
        "alternative": "*306, then a circle read as the numeral 100 (underdotted), then traces to the right of the "
                       "circle, perhaps DU, then the break (GORILA III 55 with V 78's corrigendum); Younger's page "
                       "in its last state: *306-QE-U[",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R740: GORILA III 55 (after *306 a circle with a mark inside, then the break; the tabular copy "
                  "reads the circle as the numeral 100, underdotted, with 'marques indéterminées à "
                  "l'intérieur du cercle'; the apparatus of the normalised copy adds traces to the right of the "
                  "circle, 'peut-être' a sign with a dot under it, AB 10 (U) by GORILA V's table of signs, p. "
                  "XXII) and GORILA V 78 (corrigenda to III 55: that sign replaced by another, underdotted, AB 51 "
                  "(DU) by the same table); against Younger KH 21, who reads the circle as QE in both states of his "
                  "page ('.3 *306-QE-DU[' in 2019, which the site copied, and '.3 *306-QE-U[' in the last state, "
                  + _LAST_MISC + "; QE and the third sign underlined in both), and every field of the record. No "
                  "page of the edition reads the circle as QE. The two signs of the apparatus and of the "
                  "corrigendum were identified by their shapes against GORILA V's table. R739's census (CHANGES, KH "
                  "21; III 55, V 78 and V p. XXII read for it); " + _DECIDED + " (an open variant; the text does "
                  "not change)",
    }],
    "PH22a": [{
        "locus": "side a (token 0)",
        "baseline": "]J J (token 0 is the glyphs themselves: a lacuna, then the fraction sign J twice; GORILA I 311 "
                    "and Younger's page of 2019)",
        "alternative": "E E[ (Younger's page in its last state): the fraction E twice, and the break on the right",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R740: Younger PH 22 in the last state of his page (" + _LAST_MISC + ": 'a | E E[' in the fraction "
                  "column; 'a: GORILA reads the fraction as [J J, but if fraction J is 1/2, that makes little sense "
                  "without special pleading; E E[ (i.e., 1/4 1/4) makes slightly better sense') against GORILA I 311 "
                  "(its one transcription of the side: ']' and the fraction J twice, so GORILA's break mark is not "
                  "the '[' of his remark; no apparatus; the drawing on I 310 has the two signs), his page of 2019, "
                  "which the site copied (']J J'), and every field of the record. R739's census (CHANGES, PH 22; "
                  "GORILA I 310-311 read for it); " + _DECIDED + " (an open variant)",
    }],
    "ZAZg34": [{
        "locus": "token 0",
        "baseline": "WA (the site's label of AB 54, the sign that is TELA as a logogram; Younger's page of 2019: "
                    "TELA, after Raison-Pope 1994)",
        "alternative": "A (AB 08; Younger's page in its last state): a haftless double ax set vertically",
        "status": "OPEN_EDITION",
        "source": "R740: Younger ZA Zg 34 in the last state of his page (" + _LAST_MISC + ": '.a-.b | A | 60', "
                  "neither underlined; 'JGY would amend Raison-Pope (TELA 60) to read a haftless double ax set "
                  "vertically (which is common) plus the number 60'; the same heading says that 'the weight carried "
                  "6 dots in two vertical rows and a sign', while his row keeps 60) against his page of 2019, which "
                  "the site copied ('TELA | 60', both underlined), and the record's WA. Raison-Pope 1994, 320, "
                  "which he cites, is not held; not in GORILA. R739's census (CHANGES, ZA Zg 34); " + _DECIDED
                  + " (an open variant)",
    }],
    "MAZb15": [{
        "locus": "token 0",
        "baseline": "*405-VS-*906 (the site's label; the glyphs are the vase sign A 405 and A 708, the fraction K, "
                    "¹⁄₁₆ in the layer's labels: the text '*405VAS+K' that Younger prints, in both states of his "
                    "page, under 'MA Zb no. unknown')",
        "alternative": "*405VAS+E? (Younger's page in its last state, under the new heading MA Zb 15): the vase "
                       "sign with E, and a question mark",
        "status": "OPEN_EDITION",
        "source": "R740: Younger MA Zb 15, an entry that the last state of his page adds (" + _LAST_MISC + ": '(Del "
                  "FReo & Zurbach 2011, 89; Pelon 1995, 575-569, fig. 5 & 6) jug base', '*405VAS+E?'), against "
                  "every field of the record. Both states of his page have another entry, which the last state "
                  "keeps beside the new one: 'MA Zb no. unknown (MA Mus. Strat. P89P33) (Perna 2003: 346, pl. "
                  "LXVIIIg), globular jug', '*405VAS+K', '*405VAS bucket with 2 low-placed vertical handles', "
                  "'Perna 2003: presumably the fraction [1/16] refers either to capacity or weight of the vessel'. "
                  "The record's text is that entry's, while the site's two pictures of the record (a sherd in two "
                  "photographs, and a drawing that marks the centre of a round base) fit the 'jug base' and the "
                  "'fig. 5 & 6' of the new one. Del Freo and Zurbach 2011, 89 (BCH 135; read on Persée's page "
                  "image for R740), list one inscribed vase from Malia, MA Zb 15, with Pelon 1995, p. 584-589, "
                  "fig. 5-6, as its first edition, not among the doubtful documents. Whether Younger's two entries "
                  "are one vase, read once with K and once with E, was not established: neither Pelon 1995 nor "
                  "Perna 2003 is held (the record's flag). R739's census (ADDED, MA Zb 15); " + _DECIDED + " (an "
                  "open variant); the baseline's wording and the second entry are the round's data review's",
    }],
    "PEZg6": [{
        "locus": "lines .1 and .2 (tokens 0-6)",
        "baseline": "I-NA-[?]-TE, a ruling, TA-NA-MA-JE, a ruling (no divider after either word; Younger's page "
                    "of 2019)",
        "alternative": "I-NA-[•]-TE •, a ruling, TA-NA-MA-JE • and 'inf mut' (Younger's page in its last "
                       "state): a divider after each word, no ruling after the second, and the text broken below",
        "status": "OPEN_EDITION",
        "source": "R740: Younger PE 6 (PE Zg 6 in his page of 2019) in the last state of his page (" + _LAST_MISC
                  + ": '.1: I-NA-[•]-TE •', a ruling, '.2: TA-NA-MA-JE •', 'inf mut'; the heading: "
                  "'folded half, page tablet (Del Freo & Zurbach 2011, p. 91; Hallager 2012, p. 267-269, fig. 3, "
                  "\"terracotta rod\")') against his page of 2019, which the site copied (the two words, each "
                  "followed by a ruling, no divider), and the record's token lists (the divider between two "
                  "lacunae in its glyph strings is the site's way of writing the unread sign, '[•]'). Del Freo and "
                  "Zurbach 2011, 91 (BCH 135), list the document as PE <6> with Hallager 2012, p. 267-269, fig. 3 "
                  "[PE Zg 6], as its first edition (read on Persée's page image for R740); the edition is not "
                  "held. The dividers are R736's find, which R737's note of leads held; the ruling is R739's "
                  "(CHANGES, PE Zg 6); " + _DECIDED + " (an open variant)",
    }],
    "LACHZa1": [{
        "locus": "tokens 4-5 (the logogram and the fraction) and the end of the text",
        "baseline": "SE | ³⁄₄ (the layer's reading since step G9: the logogram, then the fraction "
                    "sign A 732, JE, as one sign; no break after it; a divider before SE)",
        "alternative": "the first edition: a break after the fraction ('SE JE[', in its line of Linear B values); "
                       "Younger: the fractions J and E as two signs ('SE | J E'), no break after them, and no word "
                       "divider",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R740: Finkelberg, Uchitel and Ussishkin 1996, 195 (the inscription 'is presently broken on both "
                  "sides'), 197 ('five signs, a numeral, and two word divider marks'; '-m]i(?) ' ri-da-u ' SE JE[' "
                  "in Linear B values, while the line of sign numbers ends '*09 *732' with no bracket) and 198 "
                  "('*732 (JE) is a fractional sign, the numeric value of which is probably 3/4', 'a regular "
                  "combination of two signs (*707 =J + *704 = E) written one above the other. Of the two "
                  "components of the sign only the lower one has fully survived') against Younger LACH Za 1, an "
                  "entry that the last state of his page adds (" + _LAST_MISC + ": 'a.1 | ]MI* RI-DA-U | SE | | J "
                  "E'). They agree in what step G9 writes (R740-03): a loss before MI (the edition's bracket "
                  "stands inside the sign, '-m]i(?)', of which only the lower angle survives; Younger's ']MI*' "
                  "has an asterisk that his page does not explain), and SE as a logogram followed by a fraction. "
                  "They differ in the break after the fraction, which only the edition prints; in the fraction, "
                  "one sign for the edition (the record's glyph, A 732) and J and E for Younger; and in the two "
                  "word dividers, which the edition and the record have and Younger does not print. R739's census "
                  "(ADDED, LACH Za 1; the edition read for it); " + _DECIDED,
        "layer": {"step": "G9", "reading": ["SE", "³⁄₄"],
                  "note": "step G9 (R740-03) set the fraction apart from the logogram; the site's token was the "
                          "word SE-JE"},
    }],
    "HT97b": [{
        "locus": "tokens 0-1",
        "baseline": "SA | *332 (two tokens: GORILA V's index files each sign by itself)",
        "alternative": "SA-*332 (Younger's page in its last state): one group, followed by the fraction E; he asks "
                       "whether the group is a badly written SA-RA2, his reading of 2019 and the site's",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R740: GORILA V 196 (SA by itself at HT 97b), V 301 (332 standing alone, class A, at HT 97b and HT "
                  "107.3) and V 317 (the fraction E at HT 97b) against Younger HT 97 in the last state of his page ("
                  + _LAST_HT + ": 'b. | SA-*332 E' in the logogram column, *332 and E underlined and SA not, where "
                  "GORILA V 73 underdots all three; 'I give the reading that GORILA draws (GORILA 1, pp. 158) but "
                  "the resulting signgroup *31-*332 *704/E is not listed in its \"Index des Signes\", vol. 5, p. "
                  "197; it is cited as if sign *332 were by itself, GORILA 5, p. 301', where the page numbers are "
                  "his (the reading is on I 159, and SA by itself on V 196); 'Is it possible that the signgroup on "
                  "HT 97b is a badly written *31-*76 SA-RA2', then pictures of the two signs, then '? (see "
                  "Homepage, section 10c).'). The three signs are step G9's text (R740-04); the hyphen that joins "
                  "SA and *332 is Younger's. R739's census (CHANGES, HT 97); " + _DECIDED,
        "layer": {"step": "G9", "reading": ["SA", "*332", "¹⁄₄"],
                  "note": "step G9 (R740-04) wrote the three signs that GORILA draws and that Younger's last state "
                          "prints; the site's token was SA-RA₂, his reading of 2019"},
    }],
    "PKZa27": [{
        "locus": "token 5 (the end of the text)",
        "baseline": "U-NA-KA[ (the layer's reading since step G9: three signs and the break, as the first "
                    "edition's transcription and Younger print)",
        "alternative": "the first edition's two restorations: U-NA-KA[-NA-SI, the word of the libation formula, "
                       "or U-NA-KA-NA[-SI, with the small incision before the break as the upright of a second NA "
                       "('one should not exclude the reading'); the edition also allows a word divider there",
        "status": "OPEN_EDITION",
        "source": "R740: Knappett, Del Freo and Zurbach 2017, 74 ('The three-sign sequence is followed by a small, "
                  "somewhat curved incision just before the lacuna. Such a small incision could be either a word "
                  "divider or a part of a missing fourth sign'), 78 (the transcription ends '10-06-77-[', 10 "
                  "underdotted, with the note '.b Traces at right compatible with' NA, underdotted; 'one should "
                  "not exclude the reading AB 10-06-77-06[', with 10 and the second 06 underdotted), 79 (the "
                  "sequence 'can be restored as' U-NA-KA-[NA-SI] or U-NA-KA-NA[-SI], the second 'if we admit that "
                  "the small segment on the right of AB 77 corresponds to the vertical line of a second AB 06') "
                  "and 80 (the reading 'has a solid basis and clearly fits the so-called' libation formula). "
                  "Younger PK Za 27 prints three signs and the break ('U-NA-KA-[', U underlined) and no "
                  "restoration. The layer writes what both print (R740-02). " + _DECIDED + "; the round's data "
                  "review (the restorations are a variant, not the text)",
        "layer": {"step": "H", "reading": ["U-NA-KA["],
                  "note": "step G9 (R740-02) wrote the three signs and the lacuna in the glyph, and step H the "
                          "break mark; the site's token was the whole word U-NA-KA-NA-SI"},
    }],
    "DRAZg1": [{
        "locus": "token 0",
        "baseline": "DA-DU-*301[ (three signs and a break)",
        "alternative": "DA-DU-*301-[?]-[?] (the first edition): five signs, the last two present and not read",
        "status": "OPEN_EDITION",
        "source": "R740: Fol and Schmitt 2000, the first edition (papers/DRAZg1.pdf: Praehistorische Zeitschrift "
                  "75, 56-62), 56 ('five signs are engraved retrograde'; 'The last two signs remain problematic'), "
                  "60 ('a sequence of five signs written retrograde') and 61 ('is to be read in its entirety as AB "
                  "01-51-301-[•]-[•]', the three numbers underdotted), against every field of the record, which "
                  "has a break where the edition prints two unread signs. Younger DRA Zg 1, an entry that the last "
                  "state of his page adds (" + _LAST_MISC + "), prints no text, so the edition stands alone "
                  "against the record: an open variant, not a correction (" + _LEAD + ")",
    }],
    "THEZb15": [{
        "locus": "tokens 0-1",
        "baseline": "RE-SA | 2 (the site's signs, AB 27 and AB 31, and the numeral)",
        "alternative": "SE-*332 | 2 (the edition's tentative 'AB 09-A 332 2'): AB 09, 'a doubtful A 332' turned on "
                       "its side, and two strokes read as units",
        "status": "OPEN_EDITION",
        "source": "R740: Tzachili and Karnava 2016, the edition after autopsy and the record's own link "
                  "(papers/THEZb15.pdf: 'An inscribed lychnos base from Akrotiri, Thera', Minos 39, 27-40), 33 "
                  "('The inscription can be tentatively transcribed as follows: AB 09-A 332 2'), 34 ('only the "
                  "first sign (from the left) can be said to be readily recognisable') and 35 ('we are entitled to "
                  "suggest a doubtful A 332'; the third sign makes one 'think of a sign of logographic value (i.e. "
                  "a logogram, a numeral or a fraction)', and its strokes 'recall the strokes for units'), against "
                  "every field of the record: its glyphs are AB 27 and AB 31, RE-SA, which the edition does not "
                  "read. Younger has no entry for the object, so the edition stands alone against the record: an "
                  "open variant, not a correction (" + _LEAD + ")",
    }],
}

# ----------------------------------------------------- inherited variants that step G9 settles (R737's format)
RESOLVED_VARIANTS = {
    "HT154.": [{
        "match": {"locus": "line .1 (token 3)", "source_prefix": "R734:"},
        "decision": "R734-HT154",
        "rows": [["G9", "sign_as_both_editions", "token 3", "TI", "*21F["]],
        "reading": ["*21F["],
        "glosses": ["*21F"],
        "reads": "alternative",
        "ref": "R740-01: Younger's page in its last state (capture of 2023-12-08) reads QIf-[, underlined, the sign "
               "of GORILA V 75's corrigendum and of V 176's index, where his page of 2019 read TI-[ with GORILA I "
               "and the record; R734's open variant (GORILA V against GORILA I, Younger and the record) is "
               "settled, and the token takes the sign",
    }],
    "HT97b": [{
        "match": {"locus": "token 0", "source_prefix": "R732:"},
        "decision": "R732-HT97b",
        "rows": [["G9", "signs_as_both_editions", "token 0", "SA-RA₂", "SA *332 ¹⁄₄"]],
        "reading": ["SA", "*332", "¹⁄₄"],
        "glosses": ["SA", "*332", "¹⁄₄"],
        "reads": "alternative",
        "ref": "R740-04: Younger's page in its last state (capture of 2023-12-08) gives 'the reading that GORILA "
               "draws', SA, *332 and the fraction E, where his page of 2019 read SA-RA2, and GORILA V's index files "
               "SA, 332 and the fraction E each by itself at HT 97b (V 196, 301, 317); R732's open variant "
               "(GORILA against Younger and the token lists) is settled, and the three signs are written. How "
               "Younger groups them is R740's open variant",
    }],
}

# ----------------------------- notes on inherited variants (R737's LAYER_UPDATES format; each open once, no note yet)
_315 = ("R740: the source cites Younger in the words of his page of 2019 ('SA-RO'). Since 30 April 2023 he cites "
        "sign 315 as '*315/RO' in his rows, RO underlined, and prints 'SA-*315/RO' here (" + _LAST_HT + "). His "
        "homepage says why: GORILA's volume 5 cites *315 at this place{place}, its volumes of the texts draw 'it as "
        "if it were simply sign A02 RO', and 'I have followed their lead and have cited the sign as *315/RO'. So he "
        "now has the number that GORILA V reads, beside the RO that he read before and that the record has: he is "
        "no longer simply the other side of this variant. The variant stays open and the token is not changed "
        "(R739's census; " + _DECIDED + ": a note)")
# (the lead's VARIANT_NOTES, named LAYER_UPDATES as R731's to R737's tables are)
LAYER_UPDATES = [
    {"record": "HT9a", "match": {"locus": "line .1 (token 0)", "source_prefix": "R734:"},
     "check": {0: "SA-RO"}, "note": _315.format(place=" (his list has it as HT 9a.2)")},
    {"record": "HT17", "match": {"locus": "line .2 (token 7)", "source_prefix": "R734:"},
     "check": {7: "SA-RO"}, "note": _315.format(place="")},
    {"record": "HT19", "match": {"locus": "lines .2-3 (token 7)", "source_prefix": "R734:"},
     "check": {7: "SA-RO"}, "note": _315.format(place="")},
    {"record": "HT42+59", "match": {"locus": "line .2 (token 12)", "source_prefix": "R734:"},
     "check": {12: "SA-RO"}, "note": _315.format(place="")},
    {"record": "KH94", "match": {"locus": "line .1 (token 2)", "source_prefix": "R730:"},
     "check": {2: "QA+[?]+PU"},
     "note": "R740: the source quotes Younger's note of 2019, 'perhaps QA2+[?]+PU {*510}'. In the last state of his "
             "page (" + _LAST_MISC + ") the note is gone and the row itself has the number: '] QA+[ ]+PU {*510}', QA "
             "underlined. The variant stays open (R739's census; " + _DECIDED + ": a note)"},
    {"record": "PEZg5", "match": {"locus": "tokens 0-1", "source_prefix": "R734:"},
     "check": {0: "OLE", 1: "*307"},
     "note": "R740: the source quotes R731-09's 'not in GORILA, Younger or SigLA' for the name PE Wy 5. The last "
             "state of Younger's page (" + _LAST_MISC + ") has the text under that name, 'PE Wy 5' with '(formerly PE "
             "Zg 5)', and Del Freo and Zurbach 2011, 90 (BCH 135), list the document as PE Wy 5 (Tsipopoulou and "
             "Hallager 1996, p. 38-39, fig. 15; read on Persée's page image for R740), with no other name in "
             "brackets: by their note 39 the column holds the names of the first editions or of the Rapports, and a "
             "first edition's other name stands in brackets. So the name has sources, and both take the two names "
             "for one object, as R734's duplicate flag on PE Wy 5 concluded from the pictures. The variant stays "
             "open, and the text stays under PE Zg 5, where R734 left it (R739's census; " + _DECIDED + ": a note)"},
]

# -------------------------------------- inherited flags whose text R740 replaces: record -> [(old text, new text)]
# (the old text must be found exactly once among the inherited flags; the new one takes its place)
FLAGS_REPLACED = {
    "PEWy5": [(
        "duplicate_record: the object Younger edits as PE Zg 5 (Siteia Mus. 8606; Tsipopoulou & Hallager 1996: "
        "38-39), with byte-identical pictures and the same text as PEZg5, which keeps the text. PE Wy 5 has no "
        "source; since R734 this record's token lists are empty and its glyph strings are the site's",
        "duplicate_record: the object that Younger edited as PE Zg 5 in his page of 2019 (Siteia Mus. 8606; "
        "Tsipopoulou & Hallager 1996: 38-39), with byte-identical pictures and the same text as PEZg5, which keeps "
        "the text. The name PE Wy 5 is the one that Del Freo and Zurbach 2011, 90 (BCH 135; read on Persée's page "
        "image for R740), print with Tsipopoulou and Hallager 1996, p. 38-39, fig. 15, and no other name in "
        "brackets (their note 39: the column holds the names of the first editions or of the Rapports, and a first "
        "edition's other name stands in brackets); the last state of Younger's page has it too ('formerly PE Zg "
        "5'). R734 wrote 'PE Wy 5 has no source' from his page of 2019. Which of the two records should hold the "
        "text, R740 does not decide. Since R734 this record's token lists are empty and its glyph strings are the "
        "site's"),
    ],
    "SAMWa1": [(
        "script_mixed: the cushion-seal impression (Cretan Hieroglyphic 042-019, CHIC #137; Younger 'H: JA-SA "
        "<-SA-RA>', A-SA in his Hieroglyphic commentary) is not Linear A, and <-SA-RA> is his supplement, not on "
        "the object; R732 removed the tokens JA-SA | SA-RA; the incised TE 10 K stays (CHIC: 'Linear A (?)')",
        "script_mixed: the cushion-seal impression (Cretan Hieroglyphic 042-019, CHIC #137) is not Linear A. "
        "Younger's page of 2019, which the site copied, printed its text as 'H: JA-SA <-SA-RA>' (A-SA in his "
        "Hieroglyphic commentary; <-SA-RA> was his supplement, not on the object); the last state of his page ("
        + _LAST_MISC + "), where the entry is SA Wa 1, prints it as A-SA, with no supplement, on face b ('b: "
        "retrograde: | A-SA | ladder design across the top'), and the Linear A text on face a ('a, retrograde: | TE "
        "| 10 K'). R732 removed the tokens JA-SA | SA-RA; the incised TE 10 K stays (CHIC: 'Linear A (?)'). Del "
        "Freo and Zurbach 2011, 92 (BCH 135; read on Persée's page image for R740), list the nodule, CMS V Suppl. "
        "1B (1993), no. 327, as SA We 3 (R740: the text of R732's flag, replaced)"),
    ],
}

# ------------------------------------------------------------------------------------------------ new flags
_DFZ = "Del Freo and Zurbach 2011, {page} (BCH 135; read on Persée's page image for R740)"
_DOUBT = "among the doubtful documents ('documents douteux')"
_NOT_CHANGED = "The tokens are not changed (R739's census; " + _DECIDED + ": a flag)"
_EXTENDED = ("The tokens are not changed (the list's mark was read for R740; the lead's extension of " + _DECIDED
             + " to every document that the list marks, reported to the user with the round)")
_MILETOS = ("under a numbering of the Miletos documents that follows the Rapport 2001-2005 and that the edition of "
            "the material and the Supplement will change (note 64, p. 89)")
FLAGS = {
    # ---- the documents that the list marks doubtful, and whose record holds a text with no note of it
    "ARGZg1": ["attribution_disputed: " + _DFZ.format(page="86") + " list 'ARG fr. pierre' " + _DOUBT + ", as "
               "unpublished ('inédit'; note 40: Protonotariou-Deilaki 1990, p. 81, fig. 28); the last state of "
               "Younger's page cites the list at ARG Zg 1 ('doubtful inscription'). No edition is held. "
               + _NOT_CHANGED],
    "ARMZg1": ["attribution_disputed: " + _DFZ.format(page="86") + " list 'ARM Zg 1' " + _DOUBT + ", with "
               "Témoignages, p. 127, 146, pl. CXLVI, as its first edition; the last state of Younger's page "
               "cites the list ('doubtful inscription'). No edition is held. " + _NOT_CHANGED],
    "DRAZg1": ["attribution_disputed: " + _DFZ.format(page="86") + " list 'DRA Zg 1' " + _DOUBT + ", with Fol, "
               "Schmitt 2000, p. 56-62, fig. 1-2, as its first edition; the last state of Younger's page adds the "
               "entry with no reading and cites the list ('doubtful inscription'). The first edition "
               "(papers/DRAZg1.pdf: A. Fol and R. Schmitt, 'A Linear A Text on a Clay Reel from Drama, South-East "
               "Bulgaria?', Praehistorische Zeitschrift 75, 2000, 56-62) reads 'a sequence of five signs written "
               "retrograde' (p. 60), 'AB 01-51-301-[•]-[•]' with the numbers underdotted and the last "
               "two signs not identified (p. 61), thinks of 'a local imitation of an imported piece as the most "
               "likely interpretation', the inscription then imitating 'the signs seen on such an import', and "
               "concludes: 'It cannot be judged therefore to be an inscription in ‘classical’ Linear A' "
               "(p. 61). The record's DA-DU-*301[ has the first three signs and a break where the edition prints "
               "two unread signs (R740's open variant). " + _NOT_CHANGED],
    "TELZb1": ["attribution_disputed: " + _DFZ.format(page="86") + " list 'HAR Zb 1' " + _DOUBT + ", with Oren et "
               "al. 1996, p. 91-118, fig. 1a, pl. XI [TEL Zb 1], as its first edition (note 44: the prefix HAR will "
               "replace TEL); the last state of Younger's page, where the entry is HAR Zb 1, cites the list's page "
               "and does not say that it marks the document. The first edition is not held. A. Karnava 2005 "
               "(papers/TELZb1.pdf: 'The Tel Haror Inscription and Crete: A Further Link', Aegaeum 25, 837-843) "
               "calls the text 'three signs either in the Cretan Hieroglyphic script or in Linear A' and reports "
               "that its editor, J.-P. Olivier, 'does not consider it a genuine inscription, but a graffito', "
               "probably of logograms, 'FIG', 'TELA+TE' and a bull's head; she herself finds it 'preferable, "
               "however, to call the total of these signs an inscription, since it fits the -now- classic "
               "definition given by the same editor, i.e. a minimum of 2 signs' (p. 838), and prints no syllabic "
               "values. The record's MU, WA-TE and NI are the site's syllabic labels of the three signs. "
               + _NOT_CHANGED],
    "INZb1": ["attribution_disputed: " + _DFZ.format(page="86") + " list 'IN Zb 1' " + _DOUBT + ", with Perna "
              "2011, p. 42-43, fig. 19, as its first edition; the last state of Younger's page adds the entry with "
              "NU-RO and cites the list's page without the doubt. The first edition (papers/INZb1.pdf: M. Perna in "
              "A. Kanta and K. Davaras (eds), ΕΛΟΥΘΙΑ "
              "ΧΑΡΙΣΤΗΙΟΝ, Heraklion 2011, 42-43) reads two "
              "signs, AB 55-02, 'NU-RO' if they are read with the values of Linear B, says that they have the same "
              "form in Linear A and in Linear B, and assigns the inscription to Linear A from the shape, the clay "
              "and the slip of the miniature vase and because Linear B has no inscriptions of this type; it does "
              "not call the inscription doubtful. The same volume's catalogue of the vases (no. 18, p. 55) speaks "
              "of three symbols of Linear A ('τρία σύμβολα "
              "Γραμμικής Α') and refers to Perna's page. "
              + _NOT_CHANGED],
    "KNZe56": ["attribution_disputed: " + _DFZ.format(page="89") + " list 'KN Ze <56>' " + _DOUBT + ", with Hood "
               "1997, p. 111-118, fig. 1, pl. 1, as its first edition; the last state of Younger's page adds the "
               "entry with no reading and cites the list with a question mark of his own ('?\"doubtful "
               "document\"'). Hood 1997 is not held. " + _NOT_CHANGED],
    "LACHZa1": ["attribution_disputed: " + _DFZ.format(page="89") + " list 'LACH Za 1' " + _DOUBT + ", with "
                "Finkelberg, Uchitel, Ussishkin 1996, p. 195-207, fig. 1-2, as its first edition; the last state of "
                "Younger's page adds the entry and cites the list ('doubtful inscription'). The first edition "
                "itself calls the identification as Linear A preliminary (p. 199: 'the inscription can preliminarily "
                "be identified as written in Linear A'). The text is step G9's (R740-03; " + _DECIDED + ": a flag)"],
    "KNWc23": ["attribution_disputed: " + _DFZ.format(page="88") + " list 'KN Wc 23' " + _DOUBT + " (note 53: "
               "excluded from GORILA, vol. II p. LVI: 'la rondelle III 4 de Brice 1961 … ne porte pas à "
               "notre avis un signe d'écriture'), with ILA III 4 (pl. XXVI) as its first edition; Younger KN Wc "
               "23 quotes GORILA II lvi ('no written signs') and prints the logogram WE+WE, where the record has "
               "RA₂; the last state of his page cites the list's page and ILA III 4, pl. XXVI, and does not say "
               "that the list marks the document. No edition is held. " + _EXTENDED],
    "KNWc43": ["attribution_disputed: " + _DFZ.format(page="88") + " list 'KN Wy 43' " + _DOUBT + ", with Minoan "
               "Roundel II, p. 169 [KN Wc 43], as its first edition (note 56: reclassified from Wc to Wy, Rapport "
               "1991-1995, p. 424); the last state of Younger's page has the entry as KN Wy 43 ('formerly KN Wc, "
               "43'), cites the list for the name and does not say that it marks the document. No edition is "
               "held. " + _EXTENDED],
    "NEZa1": ["attribution_disputed: " + _DFZ.format(page="90") + " list 'NE Za 1' " + _DOUBT + ", with Godart "
              "1989, p. 281-283, fig. 1-3, as its first edition. The first edition (papers/NEZa1.pdf: L. Godart, "
              "'Appendice A. L'iscrizione NE Za 1', in Scavi a Nerokourou, Kydonias I, Roma 1989, 281-283) reads two "
              "signs on a small fragment of a stone vase, ']28 - 01[' with 01 underdotted, from a plasticine cast "
              "and not from the original ('L'iscrizione è appena visibile'), and adds traces on the left that "
              "perhaps belonged to the group ('a meno che si tratti di ]-28-01['); it calls the text an "
              "inscription in Linear A. The record's ]I-DA[ is its reading. Younger NE Za 1 does not cite the "
              "list. " + _EXTENDED],
    "PKZb23": ["attribution_disputed: " + _DFZ.format(page="91") + " list 'PK Zb <23>' " + _DOUBT + ", with Schoep "
               "1998, p. 267, fig. 21, pl. 50b, as its first edition. The first edition (papers/PKZb24.pdf: BSA 93, "
               "264 and 267) takes the graffito on the pithos rim for a drawing: 'Rather than representing a badly "
               "drawn AB 87 (KA), it is a doodle of a chariot'. Younger PK Zb 23 prints 'KA[' and notes Schoep's "
               "'doodle of chariot'; the record's KA[ is his. Younger does not cite the list. " + _EXTENDED],
    "TIZb1": ["attribution_disputed: " + _DFZ.format(page="93") + " list 'TI Zb 1' " + _DOUBT + ", with Olivier "
              "1988, p. 255, 262-263, fig. 1:11, 4:11, as its first edition. Olivier 1988 is not held. Younger TI "
              "Zb 1 does not cite the list. " + _EXTENDED],
    "THEZb15": ["attribution_disputed: " + _DFZ.format(page="93") + " list 'THE Zb 14' " + _DOUBT + ", with Maffre "
                "1972, p. 25-26, fig. 4-5, as its first edition. The record carries the names THEZb15 and THEZb14, "
                "and its own link (papers/THEZb15.pdf: I. Tzachili and A. Karnava, 'An inscribed lychnos base from "
                "Akrotiri, Thera', Minos 39, 2016, 27-40) is the object's edition after autopsy: it numbers the "
                "inscription THE Zb 15 after Boulotis 2008 and Karnava 2008b, 'and not del Freo 2008 and Karnava "
                "2008a, where no mention of this inscribed object is made' (n. 7), cites the same entry of Maffre "
                "('graffite incisé composé apparemment de trois signes', p. 26, no. 33, fig. 4, 5) and "
                "holds that 'The incisions can in fact qualify as an inscription' (p. 32); it does not cite the "
                "list of 2011, where the object has the number 14. Younger has no entry for the object. What the "
                "edition reads is R740's open variant. "
                + _EXTENDED],
    # ---- a record that may not be the document whose name or text it carries
    "THEZb7": ["concordance_uncertain: the record carries the names TEZ4 and THEfr.vase, those of a document that "
               + _DFZ.format(page="93") + " list as 'THE fr. vase' " + _DOUBT + ", with CTLA, p. 308 (TE Z 4), as "
               "its edition (note 85: excluded from GORILA, vol. IV p. XXI: 'TE Z 4 [inscription douteuse]'; note "
               "86: Michailidou 2000-2001, p. 12-15, fig. 3, pl. Va). Younger, in both states of his page, heads "
               "this text, A-JE, THE Zb 7 ('vessel fragment', with Raison-Pope 1994, 291, and no number) and gives "
               "Raison-Pope's Z4 to another vase, his THE Zb 6 ('(NMA 1110), jug (Raison-Pope 1994, 291: Z4)', 'JE "
               "(sign, not fraction)'), whose text the layer holds under THEZb5. Which of the two vases is the "
               "list's doubtful document was not established: CTLA and Michailidou 2000-2001 are not held. The "
               "token is not changed (" + _LEAD + ")"],
    "THEZb5": ["concordance_uncertain: Younger, in both states of his page, gives Raison-Pope's Z4 to this vase, his "
               "THE Zb 6 ('(NMA 1110), jug (Raison-Pope 1994, 291: Z4)', 'JE (sign, not fraction)'; the record "
               "carries the names TEZ5 and THEZb6, and the site's commentary is that entry). "
               + _DFZ.format(page="93") + " list CTLA's TE Z 4 as 'THE fr. vase' " + _DOUBT + " (note 85: excluded "
               "from GORILA, vol. IV p. XXI: 'TE Z 4 [inscription douteuse]'). The names TEZ4 and THEfr.vase are "
               "carried by the record THEZb7 (A-JE, Younger's THE Zb 7, 'vessel fragment'). Which of the two vases "
               "is the list's doubtful document was not established: CTLA and Michailidou 2000-2001 are not held. "
               "The token is not changed (" + _LEAD + ")"],
    "MAZb15": ["concordance_uncertain: the record's text, the vase sign with the fraction K, is the one that Younger "
               "prints, in both states of his page, under 'MA Zb no. unknown (MA Mus. Strat. P89P33) (Perna 2003: "
               "346, pl. LXVIIIg), globular jug'; the last state adds beside it 'MA Zb 15 (Del FReo & Zurbach 2011, "
               "89; Pelon 1995, 575-569, fig. 5 & 6) jug base', '*405VAS+E?' (R740's open variant). "
               + _DFZ.format(page="89") + " list one inscribed vase from Malia, MA Zb 15 (Pelon 1995, p. 584-589, "
               "fig. 5-6). Whether his two entries are one vase was not established: neither Pelon 1995 nor Perna "
               "2003 is held. The token is not changed (" + _LEAD + ")"],
    "MILZb4": ["concordance_uncertain: " + _DFZ.format(page="90") + " list 'MIL Zb 4' in the column of excluded "
               "documents, as an isolated sign ('Signe isolé'), unpublished ('inédit'; note 67: Rapport "
               "2001-2005, p. 210), " + _MILETOS + ". The record holds two signs, RE-*86, with a photograph and a "
               "drawing; they are lineara.xyz's, and no source for them is held. The last state of Younger's page "
               "has no entry and says at MIL Zb 1 that the list, citing the Rapport 2001-2005, p. 210, records 7 "
               "more texts from Miletos, 'all unpublished; 3 of these have a single, isolated sign'. Whether the "
               "record is the list's document was not established. The token is not changed (" + _LEAD + ")"],
    "PKZb24": ["concordance_uncertain: the record's one token, VIN, is the text of Younger's page of 2019, which "
               "the site copied ('VINum'). The last state of his page (" + _LAST_MISC + ") prints no text for PK Zb "
               "24 and says that the object is 'probably the same amphora handle as Zg 22 below'. The first edition "
               "(Schoep 1998, papers/PKZb24.pdf: BSA 93, 264-268, fig. 21) has two objects: Wy 22, part of a "
               "pierced clay disc with 'at least three signs', and Zb 24, the handle of an amphora that 'shows a "
               "WINE logogram (AB 131), deeply incised after firing'; Del Freo and Zurbach 2011, 91 (BCH 135; read "
               "on Persée's page image for R740), list both, PK Wy 22 and PK Zb 24. So the record's VIN is the "
               "first edition's reading, and the identification with Zg 22 is Younger's own. The token is not "
               "changed (R739's census; " + _DECIDED + ": a note)"],
    "PKZg22": ["concordance_uncertain: in the last state of his page (" + _LAST_MISC + ") Younger calls the object "
               "a pithos handle, 'probably the same pithos handle as PK Zb 24', and notes that Del Freo and Zurbach "
               "2011 cite it as PK Wy 22. The first edition (Schoep 1998, papers/PKZb24.pdf: BSA 93, 266-267, fig. "
               "21) has Wy 22 as 'Part of a pierced clay disc' with 'at least three signs' and Zb 24 as another "
               "object, an amphora handle, and reads no WINE logogram on the disc: 'The top sign is a hapax "
               "although graphically it resembles A 344 on Haghia Triada tablet HT 96a,4', with 'a possibility that "
               "both the sign of Wy 22 and A 344 are related to' AB 131; 'The sign in the centre of the disc is "
               "probably erased'; and of the bottom sign, 'the sign seems to be unique'. The record's VIN, and the "
               "second VIN of its transcription, are Younger's text ('VINum [[VINum]]', the second erased, in both "
               "states of his page). The token is not changed (R739's census; " + _DECIDED + " on PK Zb 24: a "
               "note, which the lead set on this record too)"],
    "VRYZb2": ["concordance_uncertain: " + _DFZ.format(page="93") + " list 'VRY Zb 2' in the column of excluded "
               "documents, as an isolated sign ('Signe isolé'), unpublished ('inédit'; note 87: Rapport "
               "2001-2005, p. 207), and the last state of Younger's page adds the entry with no text ('isolated "
               "sign (unpublished)'). The record holds two signs, PO-SA, and links I. Tzachili and K. "
               "Georgakopoulos, 'Ενεπίγραφες "
               "μαρτυρίες από το "
               "ιερό κορυφής του "
               "Βρύσινα' (papers/VRYZb2.pdf, pp. 289-297), which names its "
               "items by inventory number and none as VRY Zb 2. Its sherd Π 24906 (pp. 294-295, fig. 8) has "
               "two incised signs that 'very probably belong to Linear A' "
               "('πιθανότατα "
               "ανήκουν στη "
               "Γραμμική Α'): the first preferably a variant of "
               "AB 34, with AB 11 not excluded, the second AB 31. PO-SA is AB 11-31, the reading of the first sign "
               "that the paper does not prefer. Whether the record is that sherd, and whether either is the "
               "list's document, was not established. The token is not changed (R739's census; " + _DECIDED
               + ": a note)"],
    # ---- Younger's later text, where no token and no variant changes
    "PH9a": ["younger_later_text: token 0, *317-QE-*353. In the last state of his page (" + _LAST_MISC + ") Younger "
             "prints ']|*317-QE-*353', a break mark and a bar before the group, and labels the side 'a1-2'; his "
             "page of 2019, which the site copied, had the group with nothing before it. GORILA I 298 prints no "
             "break before the group, in either copy, and the record's glyphs have none. What the bar stands for, "
             "his page does not say. The token is not changed (R739's census; " + _DECIDED + ": a note)"],
    "PH9b": ["younger_later_text: token 0, *412-VS-VIN. In the last state of his page (" + _LAST_MISC + ") Younger "
             "prints the vase sign without its number (']VAS VINa', then the numeral 1 and J J; his page of 2019, "
             "which the site copied, had ']*412VAS VINa' with 412 underlined, and no numeral): GORILA V 314 cites "
             "*412VAS at PH 9b, he says, 'but the drawing is obviously of an animal-head rhyton'. The numeral 1 "
             "that he now prints is GORILA I 298's and the record's. The token keeps the site's label of the sign "
             "(R739's census; GORILA V 314 was not read; " + _DECIDED + ": a note)"],
    "HT62+73": ["younger_later_text: token 47 (HT 73 .3), SA-RO-QE[. In the last state of his page (" + _LAST_HT
                + ") Younger prints 'SA-*315/RO-QE[', RO underlined: since 30 April 2023 he cites sign 315 as "
                "'*315/RO', and every place where his page of 2019 had SA-RO now has SA-*315/RO. GORILA reads RO "
                "here (I 117: a plain cross in both copies; V 196 indexes the group as 31-02-78[, and V 197 does "
                "not list the place under 31-315), and the list on his homepage of the places where GORILA's "
                "volume 5 cites *315 does not name it: the change looks like the replacement of a string, not a "
                "reading of the place. The token is not changed (R739's census; " + _DECIDED + ": a note)"],
    "KH82": ["younger_later_text: token 7 (line .3), *315. In the last state of his page (" + _LAST_MISC + ") "
             "Younger prints ']*315/RO', RO underlined, where his page of 2019, which the site copied, had ']*315': "
             "his way of citing sign 315 since 30 April 2023, the number of GORILA's volume 5 beside the RO that "
             "its volumes of the texts draw. The token keeps the sign's number (R739's census; " + _DECIDED
             + ": a note)"],
    "SAMWe4": ["younger_later_text: the record's one token, *800, stands where Younger's page of 2019, which the "
               "site copied, printed 'b. A+TE (or A609=A302+A, or A+A303)'. The last state of his page (" + _LAST_MISC
               + "), where the entry is SA We 4, drops that line and describes the seal impression alone, with "
               "'(A ?)' beside its left part. Del Freo and Zurbach 2011, 92 (BCH 135; read on Persée's page "
               "image for R740), list SA We 4 with CMS V Suppl. 3,2 (2004), no. 343, not among the doubtful "
               "documents; CMS is not held. The token is not changed (R739's census; " + _DECIDED + ": a note)"],
    # ---- unpublished in the list of 2011, and the record holds a text that links no publication
    "PKZb26": ["reading_unverified: " + _DFZ.format(page="91") + " list 'PK Zb 26' as unpublished ('inédit'; "
               "note 78: Rapport 2001-2005, p. 205), and the last state of Younger's page adds the entry with no "
               "text ('unpublished'). The record's TO-PA3-DI is lineara.xyz's; no edition is held. Both states of "
               "Younger's page have an unnumbered 'PK Zb ?' ('AIA meetings, 3 January 2004: pithos sherd, written "
               "retrograde', 'A-PA3-DI['), whose text is token 0 of the record PKZb?, a record that also holds "
               "the text of his next unnumbered entry, a conical cup fragment (that record's flag); it differs from "
               "this record's in the first sign and the break, and whether the two are one sherd was not "
               "established. "
               "The token is not changed (R739's census; " + _DECIDED + ": a note)"],
    "PORZf2": ["reading_unverified: " + _DFZ.format(page="91") + " list 'POR Zf 2' as unpublished ('inédit'; "
               "note 79: Rapport 2001-2005, p. 206), and the last state of Younger's page adds the entry with no "
               "text ('unpublished'). The record's TU-PI-TA is lineara.xyz's; no source for it is held. The token "
               "is not changed (R739's census; " + _DECIDED + ": a note)"],
    "MILZb2": ["reading_unverified: " + _DFZ.format(page="90") + " list 'MIL Zb 2' as unpublished ('inédit'; "
               "note 65: Rapport 2001-2005, p. 210), " + _MILETOS + "; the last state of Younger's page has no "
               "entry and says at MIL Zb 1 that the list, citing that Rapport, records 7 more texts from Miletos, "
               "'all unpublished'. The record's PA₃-PU₂ is lineara.xyz's; no source for it is held. The token is "
               "not changed (" + _LEAD + ")"],
    "MILZb3": ["reading_unverified: " + _DFZ.format(page="90") + " list 'MIL Zb 3' as unpublished ('inédit'; "
               "note 66: Rapport 2001-2005, p. 210), " + _MILETOS + "; the last state of Younger's page has no "
               "entry and says at MIL Zb 1 that the list, citing that Rapport, records 7 more texts from Miletos, "
               "'all unpublished'. The record's SI-TE is lineara.xyz's; no source for it is held. The token is "
               "not changed (" + _LEAD + ")"],
}

# -------------------------------- R739's census on the new layer: the outcomes that move, with a check on the layer
# (page, entry of 2019 or added entry, the CHANGES 'kind' or None, outcome before, outcome on the new layer, check)
CENSUS_MOVES = [
    ("HTtexts", "HT 154", "a sign", "VARIANT", "LAYER_HAS_IT", ("token", "HT154.", "*21F[")),
    ("HTtexts", "HT 97", "signs", "VARIANT", "LAYER_HAS_IT", ("tokens", "HT97b", ["SA", "*332", "¹⁄₄"])),
    ("HTtexts", "HT 8", "the division into tokens; a numeral", "CANDIDATE", "VARIANT",
     ("variant", "HT8b", "lines .1 and .3", "*188 set apart")),
    ("HTtexts", "HT 62 [+] 73", "a sign named otherwise", "CANDIDATE", "FLAG",
     ("flag", "HT62+73", "younger_later_text")),
    ("misctexts", "KH 21", "signs", "CANDIDATE", "VARIANT", ("variant", "KH21", "line .3", "numeral 100")),
    ("misctexts", "KH 82", "a sign named otherwise", "CANDIDATE", "FLAG", ("flag", "KH82", "younger_later_text")),
    ("misctexts", "PK Zb 24", "a text removed", "CANDIDATE", "FLAG", ("flag", "PKZb24", "concordance_uncertain")),
    ("misctexts", "PH 22", "signs; the side of the break", "CANDIDATE", "VARIANT",
     ("variant", "PH22a", "side a", "E E[")),
    ("misctexts", "PH 9", "a numeral; a sign's number withdrawn", "CANDIDATE", "FLAG",
     ("flag", "PH9b", "younger_later_text")),
    ("misctexts", "PH 9", "a break mark", "CANDIDATE", "FLAG", ("flag", "PH9a", "younger_later_text")),
    ("misctexts", "ZA Zg 34", "a sign", "CANDIDATE", "VARIANT", ("variant", "ZAZg34", "token 0", "double ax")),
    ("misctexts", "PE Zg 6", "a ruling", "CANDIDATE", "VARIANT", ("variant", "PEZg6", "lines .1 and .2",
                                                                 "inf mut")),
    ("misctexts", "PE Zg 6", "dividers", "LEAD", "VARIANT", ("variant", "PEZg6", "lines .1 and .2",
                                                            "a divider after each word")),
    ("misctexts", "SAM We 4", "a text removed", "CANDIDATE", "FLAG", ("flag", "SAMWe4", "younger_later_text")),
    # the entries that only the last state has
    ("misctexts", "LACH Za 1", None, "CANDIDATE", "LAYER_HAS_IT", ("tokens", "LACHZa1", ["SE", "³⁄₄"])),
    ("misctexts", "MA Zb 15", None, "CANDIDATE", "VARIANT", ("variant", "MAZb15", "token 0", "*405VAS+E?")),
    ("misctexts", "PK Za 27", None, "CANDIDATE", "LAYER_HAS_IT", ("token", "PKZa27", "U-NA-KA[")),
]

# ---------------------------------------------------------------------------- Del Freo and Zurbach 2011
# Del Freo and Zurbach 2011 (BCH 135, 73-97), section III, 'Liste des documents et des éditions princeps
# respectives', pp. 86-93: what the lead read on the eight page images (2026-11-25). The list has four
# columns: Documents | Documents douteux (an X) | Documents exclus (a reason) | Éditions. These tables go
# into the report, not into the layer. The images are local inputs and are never committed:
# LINA_R740_INPUTS (default data/intake/local/r740), folder persee_delfreo_zurbach_2011/pages. Page 86 is
# the image that R737 fetched on 2026-11-15; pages 87 to 93 were read on 2026-11-25 in Persée's own page
# viewer with a browser driven by a script (Playwright's Chromium). The script's check for the words of a human
# check fired on the article page: they belong to the hidden widget of the PDF download, a captcha, which was
# not touched (the note on the list says what was loaded).
LIST_PAGES = {            # file -> sha256
    "p0086_1431.jpg": "352e1dadbf6e34c5047c57d5f3b97a80e5b04a8533254a3633db982999ff623e",
    "p0087_1431.jpg": "e7060602452c87a5c090c0342088e2c5ac587577762b50a97db69c20f3830c5a",
    "p0088_1431.jpg": "d97967b7f1543bc7c0e866da834afa7cea0459a46ed7aad20707f028498919c8",
    "p0089_1431.jpg": "b4834825fc6a6acf8dacf56f456f7085054369d6f5048738284131f3746ff37c",
    "p0090_1431.jpg": "e8a20b2ca84a3584edc0a9c6b6eded2e5f23e6c0959e96e23b1ecc06061d10c1",
    "p0091_1431.jpg": "664a71c77afb1dd4847c556a2e4f71b36da94ca908ba2e68cb84593696b52eb9",
    "p0092_1431.jpg": "3ed9cac6e4da0c938af78c1c1414df82e9751475d04bf7e5c392de9d19527a43",
    "p0093_1431.jpg": "b0e8e52007f17eb15a08c72f81ee7e52b8490db2bcfb9699d40d9a92019927ae",
}

# Every document with an X in the column 'Documents douteux' on pp. 86-93 (twenty): the page, the name as the list
# prints it, the cell 'Éditions' (with its footnotes), the record of the corpus or None, and how the record was
# identified. 'flag' says what the layer does: R737 (flagged before), R740 (flagged attribution_disputed by this
# round), OTHER_SOURCE (a flag of the same kind from another source, left as it is), CONCORDANCE (a record carries the
# document's names, another source gives its number to another record, and both records carry a flag
# concordance_uncertain), NO_TEXT (a record of that name without text: no flag), None (no record).
LIST_DOUBTFUL = [
    (86, "ARG fr. pierre", "inédit (n. 40: Protonotariou-Deilaki 1990, p. 81, fig. 28)", "ARGZg1",
     "Younger's entry ARG Zg 1 cites the list's page for it", "R740"),
    (86, "ARM Zg 1", "Témoignages, p. 127, 146, pl. CXLVI", "ARMZg1", "the name", "R740"),
    (86, "CR (?) Zg 3", "CMS XI (1988), no. 311", "CRZg3", "the name", "R737"),
    (86, "DRA Zg 1", "Fol, Schmitt 2000, p. 56-62, fig. 1-2", "DRAZg1", "the name", "R740"),
    (86, "HAR Zb 1", "Oren et al. 1996, p. 91-118, fig. 1a, pl. XI [TEL Zb 1] (n. 44: the prefix HAR will replace "
                     "TEL in the Supplement)", "TELZb1", "the list's own '[TEL Zb 1]'", "R740"),
    (86, "IN Zb 1", "Perna 2011, p. 42-43, fig. 19", "INZb1", "the name", "R740"),
    (88, "KN Wc 23", "ILA III 4 (pl. XXVI) (n. 53: excluded from GORILA, vol. II p. LVI; n. 54: Minoan Roundel, vol. "
                     "II, p. 160)", "KNWc23", "the name", "R740"),
    (88, "KN Wy 43", "Minoan Roundel, vol. II, p. 169 [KN Wc 43] (n. 56: reclassified from Wc to Wy, Rapport "
                     "1991-1995, p. 424)", "KNWc43", "the list's own '[KN Wc 43]'; the record's name KNWy43", "R740"),
    (89, "KN Ze <56>", "Hood 1997, p. 111-118, fig. 1, pl. 1", "KNZe56", "the name", "R740"),
    (89, "KN fr. vase", "inédit (n. 61)", None, "no record of that name", None),
    (89, "KN sceau", "PoM I, p. 669-670, fig. 490 (n. 62: excluded from GORILA, vol. IV p. XXI: 'V 12 "
                     "[hiéroglyphique crétois?]', and from CHIC; n. 63: CMS II 3 (1984), no. 23)", "KNsceau",
     "the name; the record's token lists and glyph strings are empty; Younger's 'KN Zg no no.' and his KN Zg 58 cite "
     "CMS II 3, no. 23", "NO_TEXT"),
    (89, "LACH Za 1", "Finkelberg, Uchitel, Ussishkin 1996, p. 195-207, fig. 1-2", "LACHZa1", "the name", "R740"),
    (89, "MI Zb 3", "Catalogue of Cycladic Antiquities, vol. I, p. 350-351; vol. II, fig. 261, pl. 606", "MIZb3",
     "the name", "OTHER_SOURCE"),
    (90, "MIL fr. vase", "inédit (n. 71: not mentioned in the Rapport 2001-2005)", None, "no record of that name",
     None),
    (90, "NE Za 1", "Godart 1989, p. 281-283, fig. 1-3", "NEZa1", "the name", "R740"),
    (91, "PK Zb <23>", "Schoep 1998, p. 267, fig. 21, pl. 50b", "PKZb23", "the name", "R740"),
    (92, "PYR Zb 5", "inédit (n. 80: Rapport 1991-1995, p. 428-429)", "PYRZb5", "the name", "OTHER_SOURCE"),
    (93, "THE Zb 14", "Maffre 1972, p. 25-26, fig. 4-5", "THEZb15",
     "the record's names THEZb15 and THEZb14, and its edition (Tzachili and Karnava 2016), which cites Maffre 1972, "
     "p. 26, no. 33, fig. 4, 5", "R740"),
    (93, "THE fr. vase", "CTLA, p. 308 (TE Z 4) (n. 85: excluded from GORILA, vol. IV p. XXI: 'TE Z 4 [inscription "
                         "douteuse]'; n. 86: Michailidou 2000-2001, p. 12-15, fig. 3, pl. Va)", "THEZb7",
     "the record's names TEZ4 and THEfr.vase; Younger gives Raison-Pope's Z4 to his THE Zb 6, which is the record "
     "THEZb5: not established", "CONCORDANCE"),
    (93, "TI Zb 1", "Olivier 1988, p. 255, 262-263, fig. 1:11, 4:11", "TIZb1", "the name", "R740"),
]

# Every document with an entry in the column 'Documents exclus' on pp. 86-93 (26: nineteen uninscribed roundels,
# which the list sets in braces, six isolated signs and one nodule without an inscription): the page, the name, the
# reason as printed, the cell 'Éditions', the record or None, and the record against the reason: NO_RECORD; NO_TEXT
# (the record holds no sign and no divider); AGREES (it holds one sign); UNREAD_ONLY (it holds a divider before a
# break and no sign, and its flag divider_or_unread_sign says that the divider may be an unread sign: not against
# 'Signe isolé'); DIFFERS (it holds a sign-group, and carries a flag concordance_uncertain).
_MR = "Minoan Roundel, vol. II, p. "
LIST_EXCLUDED = [
    (86, "{CR Wc 2}", "Anépigraphe", _MR + "9", None, "NO_RECORD"),
    (86, "{HT Wc 3023}", "Anépigraphe", _MR + "33", "HTWc3023", "NO_TEXT"),
    (88, "{KH Wc 2119}", "Anépigraphe", _MR + "152", None, "NO_RECORD"),
    (88, "{KH Wc 2120}", "Anépigraphe", _MR + "153", None, "NO_RECORD"),
    (88, "{KN Wc 41}", "Anépigraphe", _MR + "166-167", None, "NO_RECORD"),
    (88, "{KN Wc 44}", "Anépigraphe", _MR + "170", None, "NO_RECORD"),
    (88, "{KN Wc 45}", "Anépigraphe", _MR + "171", None, "NO_RECORD"),
    (88, "{KN Wc 46}", "Anépigraphe", _MR + "172", None, "NO_RECORD"),
    (88, "{KN (?) Wc 47}", "Anépigraphe", _MR + "173", None, "NO_RECORD"),
    (89, "{MA Wc 12}", "Anépigraphe", _MR + "179", None, "NO_RECORD"),
    (89, "{MA Wc 13}", "Anépigraphe", _MR + "180", None, "NO_RECORD"),
    (89, "{MA Wc 14}", "Anépigraphe", _MR + "181", None, "NO_RECORD"),
    (90, "MIL Zb 4", "Signe isolé", "inédit (n. 67: Rapport 2001-2005, p. 210)", "MILZb4", "DIFFERS"),
    (90, "MIL Zb 5", "Signe isolé", "inédit (n. 68: ibid.)", None, "NO_RECORD"),
    (90, "MIL Zb 6", "Signe isolé", "inédit (n. 69: ibid.)", None, "NO_RECORD"),
    (91, "PE Zb 8", "Signe isolé", "Hallager 2012, p. 272, fig. 5", "PEZb8", "AGREES"),
    (91, "{PH Wc 49}", "Anépigraphe", _MR + "191", None, "NO_RECORD"),
    (91, "{PH Wc 50}", "Anépigraphe", _MR + "192", None, "NO_RECORD"),
    (91, "{PH Wc 51}", "Anépigraphe", _MR + "193", None, "NO_RECORD"),
    (91, "PH Wb 53", "Pas d'inscription (n. 76: the grooves on the nodule are not traces of writing)",
     _MR + "225 [PH Wb 55] (n. 77)", "PHWb55", "NO_TEXT"),
    (92, "PSE Zb 2", "Signe isolé", "Floyd 1995, p. 40-47, fig. 2, pl. 1b", "PSIZa2", "UNREAD_ONLY"),
    (92, "{PYR Wc 3}", "Anépigraphe", _MR + "195", None, "NO_RECORD"),
    (92, "{SA Wc 1}", "Anépigraphe", "CMS V Suppl. 1B (1993), no. 326 (n. 81: " + _MR + "199)", None, "NO_RECORD"),
    (92, "{SA Wc 2}", "Anépigraphe", "CMS V Suppl. 1B (1993), no. 325 (n. 82: ibid., p. 200-201)", None, "NO_RECORD"),
    (93, "{TY Wc 6}", "Anépigraphe", _MR + "204", None, "NO_RECORD"),
    (93, "VRY Zb 2", "Signe isolé", "inédit (n. 87: Rapport 2001-2005, p. 207)", "VRYZb2", "DIFFERS"),
]

# Every row whose cell 'Éditions' is 'inédit' on pp. 86-93 (22): the page, the name, its footnote and its other
# columns, the record or None, and what the layer has: NO_RECORD; NO_TEXT (the record holds no sign); NAME_ONLY (the
# name is a second name of another document's record); LINKED (the record holds a text and its imageRightsURL names
# a source, which was not read for this round); FLAGGED (the record holds a text and carries a flag
# attribution_disputed, concordance_uncertain or reading_unverified).
LIST_UNPUBLISHED = [
    (86, "ARG fr. pierre", "n. 40: Protonotariou-Deilaki 1990, p. 81, fig. 28; marked doubtful", "ARGZg1", "FLAGGED"),
    (86, "ARKH Zb <10>", "n. 41: Rapport 1996-2000, p. 189; only the profile of the vase is published", "ARKHZc8",
     "NAME_ONLY"),
    (87, "KAST Wy 1", "n. 46: Rapport 2001-2005, p. 203-204", None, "NO_RECORD"),
    (88, "KH 101", "n. 50: Rapport 2006-2010, p. 9", "KH101", "LINKED"),
    (88, "KH 102", "n. 51: ibid.", "KH102", "LINKED"),
    (88, "KH Wc 2124", "n. 52: ibid., p. 8", "KHWc2124", "LINKED"),
    (89, "KN fr. vase", "n. 61; marked doubtful", None, "NO_RECORD"),
    (90, "MIL Zb 2", "n. 65: Rapport 2001-2005, p. 210", "MILZb2", "FLAGGED"),
    (90, "MIL Zb 3", "n. 66: ibid.", "MILZb3", "FLAGGED"),
    (90, "MIL Zb 4", "n. 67: ibid.; excluded as an isolated sign", "MILZb4", "FLAGGED"),
    (90, "MIL Zb 5", "n. 68: ibid.; excluded as an isolated sign", None, "NO_RECORD"),
    (90, "MIL Zb 6", "n. 69: ibid.; excluded as an isolated sign", None, "NO_RECORD"),
    (90, "MIL Zb 7", "n. 70: ibid.", None, "NO_RECORD"),
    (90, "MIL fr. vase", "n. 71: not mentioned in the Rapport 2001-2005; marked doubtful", None, "NO_RECORD"),
    (90, "MO Zb 2", "n. 72: Kentro 10 (Winter 2007-2008), p. 3; Rapport 2006-2010, p. 9", "MOZb2?", "NO_TEXT"),
    (90, "MO Zb 3", "n. 73: ibid.", "MOZb3?", "NO_TEXT"),
    (90, "MO Zb 4", "n. 74: Rapport 2006-2010, p. 9", None, "NO_RECORD"),
    (91, "PK Zb 26", "n. 78: Rapport 2001-2005, p. 205", "PKZb26", "FLAGGED"),
    (91, "POR Zf 2", "n. 79: ibid., p. 206", "PORZf2", "FLAGGED"),
    (92, "PYR Zb 5", "n. 80: Rapport 1991-1995, p. 428-429; marked doubtful", "PYRZb5", "LINKED"),
    (93, "VRY Zb 2", "n. 87: Rapport 2001-2005, p. 207; excluded as an isolated sign", "VRYZb2", "FLAGGED"),
    (93, "ZA Zb <39>", "n. 88: Rapport 1996-2000, p. 191 [Zb 35: numérotation erronée], and Rapport 2001-2005, p. "
                       "208", "ZAZb39", "NO_TEXT"),
]

# R739's rows for pages 87 to 93 (its DEL_FREO: the entries of Younger's last state that cite the list with a status,
# doubtful, uninscribed or unpublished, or for a name), and three more entries for which this round writes data (KN
# Wc 23, MA Zb 15, PE 6), each against the page: (Younger's entry, the page he cites, the page where the list has it,
# the name there, what the list prints, verdict). Verdicts: HOLDS, HOLDS_PAGE_DIFFERS, HOLDS_AND_MORE (the list says
# more than he cites). A selection: the last state cites the list 64 times (counted for this round by the lead and
# by the reviewer) in 63 entries (the lead's count), most often for the page alone.
YOUNGER_CITATIONS = [
    ("KAST Wy 1", 87, 87, "KAST Wy 1", "inédit (n. 46: Rapport 2001-2005, p. 203-204)", "HOLDS"),
    ("KE 6", 87, 87, "KE 6", "n. 47: 'Fragment anépigraphe de tablette'; Caskey 1970, p. 109, fig. 2:2, pl. I:2a-b",
     "HOLDS"),
    ("KH 93", 87, 87, "KH 93", "n. 48: 'Id.' (an uninscribed fragment of a tablet); Hallager, Vlasakis 1986, p. 115, "
                               "fig. 1, pl. 1", "HOLDS"),
    ("KN Wb 50", 88, 89, "KN Wa 50", "Hallager 1995, p. 9-10, fig. 1", "HOLDS_PAGE_DIFFERS"),
    ("KN Wc 23", 88, 88, "KN Wc 23", "marked doubtful; ILA III 4 (pl. XXVI) (n. 53: excluded from GORILA; n. 54: "
                                     "Minoan Roundel, vol. II, p. 160)", "HOLDS_AND_MORE"),
    ("KN Wy 43", 88, 88, "KN Wy 43", "marked doubtful; Minoan Roundel, vol. II, p. 169 [KN Wc 43]", "HOLDS_AND_MORE"),
    ("KN 49 tablet?", 89, 89, "KN 49", "Schoep 2007, p. 131-134, fig. 4.6 (no. 68), pl. 46 [KN Wy 49] (n. 57: "
                                       "recovered among the Wy and classed as a tablet, Rapport 2001-2005, p. 204)",
     "HOLDS"),
    ("KN Ze <56>", 89, 89, "KN Ze <56>", "marked doubtful, with no question mark; Hood 1997, p. 111-118, fig. 1, "
                                         "pl. 1", "HOLDS"),
    ("LACH Za 1", 89, 89, "LACH Za 1", "marked doubtful; Finkelberg, Uchitel, Ussishkin 1996, p. 195-207, fig. 1-2",
     "HOLDS"),
    ("MA Zb 15", 89, 89, "MA Zb 15", "Pelon 1995, p. 584-589, fig. 5-6 (his entry has 'Pelon 1995, 575-569, fig. 5 & "
                                     "6')", "HOLDS"),
    ("MI Zb 3", 89, 89, "MI Zb 3", "marked doubtful; Catalogue of Cycladic Antiquities, vol. I, p. 350-351", "HOLDS"),
    ("MO Zb 4", 90, 90, "MO Zb 4", "inédit (n. 74: Rapport 2006-2010, p. 9)", "HOLDS"),
    ("PE 6", 91, 91, "PE <6>", "Hallager 2012, p. 267-269, fig. 3 [PE Zg 6] (n. 75: the authors prefer to take the "
                               "document for a tablet)", "HOLDS"),
    ("PK Zb 26", 91, 91, "PK Zb 26", "inédit (n. 78: Rapport 2001-2005, p. 205)", "HOLDS"),
    ("PK Zg 22", 91, 91, "PK Wy 22", "Schoep 1998, p. 266-267, fig. 21, pl. 50a", "HOLDS"),
    ("POR Zf 2", 91, 91, "POR Zf 2", "inédit (n. 79: Rapport 2001-2005, p. 206)", "HOLDS"),
    ("VRY Zb 2", 93, 93, "VRY Zb 2", "in the column of excluded documents: 'Signe isolé'; inédit (n. 87: Rapport "
                                     "2001-2005, p. 207)", "HOLDS"),
    ("ZA Zb <39>", 93, 93, "ZA Zb <39>", "inédit (n. 88: Rapport 1996-2000, p. 191 [Zb 35: numérotation erronée], "
                                         "and Rapport 2001-2005, p. 208)", "HOLDS"),
]

# Other rows and notes of pp. 86-93 that the round's texts cite: (page, name, what the list prints)
LIST_OTHER = [
    (86, "note 39", "'La colonne « Documents » contient les classements et numérotations utilisés dans les éditions "
                    "princeps ou les Rapports. Si un document a été reclassé ou a changé de numéro, le classement et "
                    "la numérotation de l'édition princeps sont mentionnés entre crochets dans la colonne "
                    "« Éditions ».'"),
    (86, "ARKH Zc 8", "Archanès, vol. I, p. 332, fig. 295"),
    (89, "KN Zb <53>", "CTLA2, p. 238 (KN Z 36) (n. 58)"),
    (89, "MA Zb 15", "Pelon 1995, p. 584-589, fig. 5-6"),
    (89, "MIL Zb 1", "Niemeier 1996, p. 87-99, fig. 1, pl. 1b (n. 64: the numbering of the Miletos documents is that "
                     "of the Rapport 2001-2005, p. 210, and will be changed in the first edition of the material and "
                     "in the Supplement)"),
    (90, "PE Wy 5", "Tsipopoulou, Hallager 1996, p. 38-39, fig. 15"),
    (91, "PE <6>", "Hallager 2012, p. 267-269, fig. 3 [PE Zg 6] (n. 75: the classification as a 'terracotta rod' and "
                   "the prefix Zg are 'peu convaincante'; the authors prefer to take the document for a tablet)"),
    (91, "PE Zb 7", "Hallager 2012, p. 271, fig. 4"),
    (91, "PK Wy 22", "Schoep 1998, p. 266-267, fig. 21, pl. 50a"),
    (91, "PK Zb 24", "Schoep 1998, p. 267-268, fig. 21, pl. 50c"),
    (92, "SA We 3", "CMS V Suppl. 1B (1993), no. 327"),
    (92, "SA We 4", "CMS V Suppl. 3,2 (2004), no. 343"),
    (92, "SY Za 3", "Muhly, Olivier 2008, p. 205-207, fig. 5 (n. 83: the two fragments of GORILA V, p. 66-67, joined "
                    "with two new ones, one of them inscribed)"),
    (92, "THE Zg 5", "Michailidou 1992-1993, p. 7-24, fig. 1-2, pl. I-IV (n. 84: the numbering of the Thera documents "
                     "is that of the Rapport 2001-2005, p. 210)"),
    (93, "THE Zb 6", "Boulotis 2008, p. 69-70, fig. 8α-β"),
]

# ---------------------------------------------------------------------------- the module's own tables
# notes of earlier rounds whose token check step G9 makes fail, because R740 resolves their variant (R737's format):
# none is expected
NOTE_CHECKS_SUPERSEDED: list = []
RESOLUTION_UPDATES: dict = {}

NOTES = {
    "the user's answers of 2026-11-25 (R740)": {
        "records": ["ARGZg1", "ARMZg1", "DRAZg1", "HT154.", "HT17", "HT19", "HT42+59", "HT62+73", "HT8b", "HT97b",
                    "HT9a", "INZb1", "KH21", "KH82", "KH94", "KNWc23", "KNWc43", "KNZe56", "LACHZa1", "MAZb15",
                    "MILZb2", "MILZb3", "MILZb4", "NEZa1", "PEWy5", "PEZg5", "PEZg6", "PH22a", "PH9a", "PH9b",
                    "PKZa27", "PKZb23", "PKZb24", "PKZb26", "PKZg22", "PORZf2", "SAMWa1", "SAMWe4", "TELZb1",
                    "THEZb15", "THEZb5", "THEZb7", "TIZb1", "VRYZb2", "ZAZg34"],
        "note": "R739's census left its finds to the user. The lead's proposal of 2026-11-24 named a treatment for "
                "each place, and the user answered on 2026-11-25: 'yes, run the adoption round as you proposed'; on "
                "the token form that R738 chose at KH 8 and MA 6: 'yes, keep your token-form decision'; on the "
                "upstream pull request: 'send nothing upstream until the adoption round has settled LinA's own "
                "text, then at most text corrections'. DECISIONS holds the treatments. Not everything in the "
                "tables was in the proposal. The lead extended the flag of doubt from the seven documents that "
                "R739 knew (five marked on the list's p. 86, the page then held, and two whose doubt Younger "
                "reports) to six more documents that the list marks (on pp. 88-93; of its other marked documents, KN "
                "sceau's record holds no text and gets no flag, and THE fr. vase gets concordance flags on two "
                "records). And after the round's data review (an independent reviewer's recount of the raw sources, "
                "made before opening the lead's tables, and its findings on the tables, in three rounds before any "
                "long run, the third of which returned wording alone), the lead added two open variants (DRA Zg 1, "
                "THE Zb 15), six flags (MA Zb 15, THE Zb 7, "
                "THE Zb 5, MIL Zb 4, MIL Zb 2, MIL Zb 3) and one replaced flag text (SAM Wa 1), took the first "
                "edition's restoration out of PK Za 27's token, and corrected the wording of several sources. The "
                "review proposed the variant on DRA Zg 1 and the flags on MA Zb 15, THE Zb 7 and MIL Zb 4, pointed "
                "to the record THE Zb 15 and asked for one flag text on SAM Wa 1; the variant on THE Zb 15 and the "
                "flags on THE Zb 5, MIL Zb 2 and MIL Zb 3 are the lead's own, which the review's second round "
                "checked. DECISIONS names the additions as the lead's; they are reported to the user with the "
                "round, and each can be struck without touching the rest of the tables. A strike changes the "
                "layer's bytes: the chain runs again (no re-run value should move, the tokens being the same: the "
                "adoption stops if one does), and the counts in the documents and tests change with it."},
    "step G9 (R740)": {
        "records": ["HT154.", "HT97b", "LACHZa1", "PKZa27"],
        "note": "Step G9 runs after G8 and before H, on four records. HT 154 .1: token 3 reads *21F[ for TI (GORILA "
                "V 75's corrigendum and V 176's index, and Younger's last state; GORILA I's TI was itself "
                "underdotted); the step writes the break mark itself, because step H marks no lone numbered sign "
                "and the token is a word fragment, and step H's row on the token goes. PK Za 27: a lacuna token "
                "and a divider before JA-SA-SA-RA-ME, a divider after it, and U-NA-KA with a lacuna in its glyph "
                "for the whole word U-NA-KA-NA-SI; the line break stays, after the new divider: the word "
                "boundary nearest the corner, as at KO Za 1 and since step G2 (the first edition's two lines break "
                "after JA-SA-SA, two signs before the word's end); the gloss of the fragment is the site's at PK "
                "Za 20. LACH Za 1: a lacuna before MI in the glyph, and SE and the fraction as two tokens for the "
                "word SE-JE. HT 97b: SA, *332 and the fraction E for SA-RA₂. Each change is what the printed "
                "edition and the last state of Younger's page share against the record; what they do not share is "
                "an open variant. PR #14's final build has, at these four records, the text that the layer had "
                "before the step: they differ from it by this step."},
    "open variants (R740)": {
        "records": ["DRAZg1", "HT8b", "HT97b", "KH21", "LACHZa1", "MAZb15", "PEZg6", "PH22a", "PKZa27", "THEZb15",
                    "ZAZg34"],
        "note": "Eleven open variants are recorded and not applied. Six are places where Younger's later text reads "
                "otherwise than the record and the edition does not decide for him or is not held: HT 8b (*188 set "
                "apart, and a mark after PA₃), KH 21 .3 (GORILA's numeral 100 against his QE), PH 22a (his E E[ "
                "against GORILA's ]J J), ZA Zg 34 (his double ax), MA Zb 15 (his E? against the K of the record, "
                "which is the text of another entry of his), PE Zg 6 (his dividers and 'inf mut'). Three belong to "
                "step G9's records and say what the edition and Younger do not share: LACH Za 1 (the break after "
                "the fraction, J and E, the dividers), HT 97b (SA and *332 as one group or two), PK Za 27 (the "
                "first edition's two restorations). Two are the round's data review's, where the first edition "
                "stands alone against the record and Younger prints no text: DRA Zg 1 (two unread signs where the "
                "record has a break) and THE Zb 15 (SE-*332 where the record has RE-SA). The round's rule did not "
                "let these two become corrections, since a correction needs the edition and Younger's later text "
                "together; they are candidates for a later round, on the user's word."},
    "the doubtful documents (R740)": {
        "records": ["ARGZg1", "ARMZg1", "DRAZg1", "INZb1", "KNWc23", "KNWc43", "KNZe56", "LACHZa1", "NEZa1", "PKZb23",
                    "TELZb1", "THEZb15", "TIZb1"],
        "note": "Del Freo and Zurbach 2011 mark twenty documents of their list with an X in the column 'Documents "
                "douteux' (LIST_DOUBTFUL). Three carried a flag of the kind attribution_disputed before: CR Zg 3 "
                "(R737), and MI Zb 3 and PYR Zb 5 from other sources. R740 flags thirteen more records: the seven "
                "that R739 knew, on the user's decision (the five that the list marks on p. 86, the page that R737 "
                "held: ARG Zg 1, ARM Zg 1, DRA Zg 1, TEL Zb 1 as HAR Zb 1, IN Zb 1; and the two whose doubt the "
                "last state of Younger's page reports: KN Ze <56>, LACH Za 1), and six that the list marks on pp. "
                "88-93, which R739 had not read, the lead's extension (KN Wc 23, KN Wy 43 as the record KN Wc 43, "
                "NE Za 1, PK Zb <23>, TI Zb 1, and THE Zb 14 as the record THE Zb 15, which the lead identified "
                "after the data review through the edition of 2016: it cites Maffre 1972, p. 26, no. 33, the "
                "list's first edition). Of the other "
                "four, two have no record (KN fr. vase, MIL fr. vase), one has a record without text (KN sceau), "
                "and one, 'THE fr. vase', is CTLA's TE Z 4, a number that two sources give to two records (THE Zb "
                "7 by the site's names, THE Zb 5 by Younger's 'Z4'): both carry a flag concordance_uncertain. The "
                "list prints an X and no reason. Each flag therefore says what the first edition, or the edition "
                "that is held, says, where one was read: IN Zb 1's and NE Za 1's editions do not doubt, LACH Za "
                "1's calls its identification preliminary, DRA Zg 1's thinks of an imitation, TEL Zb 1's editor "
                "is reported by Karnava 2005 to see a graffito of logograms (the first edition is not held), PK Zb "
                "<23>'s sees a doodle of a chariot, and the edition of THE Zb 15 that is held (Tzachili and "
                "Karnava 2016, not the list's Maffre 1972) argues for an inscription. A flag changes no token and "
                "no count; whether doubtful documents are set aside in "
                "an analysis is that analysis's question."},
    "Younger's later text (R740)": {
        "records": ["HT17", "HT19", "HT42+59", "HT62+73", "HT9a", "KH82", "KH94", "PEZg5", "PH9a", "PH9b", "PKZb24",
                    "PKZg22", "SAMWa1", "SAMWe4"],
        "note": "Where the last state of Younger's page changes something that the layer does not take over and no "
                "variant holds, the record carries a note. Five flags of the new kind younger_later_text: PH 9a (a "
                "break mark and a bar before the group, which GORILA does not print), PH 9b (the vase sign without "
                "its number), HT 62+73 and KH 82 (his way of citing sign 315 since 30 April 2023, '*315/RO'; at HT "
                "73 .3 GORILA V does not list the place under 31-315, so the change looks like the replacement of "
                "a string), SAM We 4 (he drops the line that the record's *800 stands for). Two flags of the kind "
                "concordance_uncertain: PK Zb 24 and PK Zg 22, which his last state takes for one handle, while "
                "the first edition and the list have two objects, an amphora handle with a WINE logogram and a "
                "clay disc on which the edition reads no WINE logogram (the record's VIN at PK Zg 22 is Younger's "
                "text). Six notes on inherited open variants that quote his text of 2019: sign 315 at HT 9a, HT "
                "17, HT 19 and HT 42+59 (he now prints SA-*315/RO: the number that GORILA V reads beside the RO "
                "that the record has), KH 94 (the note 'perhaps QA2+[?]+PU {*510}' is gone and the row has the "
                "number) and PE Zg 5 (the name PE Wy 5). R732's flag on SAM Wa 1 quoted the seal's text from his "
                "page of 2019; its text is replaced (he now prints A-SA, with no supplement)."},
    "step H (R740)": {
        "records": ["HT154.", "LACHZa1", "PKZa27"],
        "note": "Step H is R732's, unchanged. Against R738's layer one row goes and two come: HT 154 .1's token 3 "
                "(TI to TI[) goes, because step G9 writes the sign with its break mark; LACH Za 1's token 0 (MI to "
                "]MI) and PK Za 27's token 5 (U-NA-KA to U-NA-KA[) come, from the lacunae that step G9 writes into "
                "the glyphs. 607 rows before and 608 after; the 11 edge marks, the inner losses and the 111 "
                "withheld marks are R738's."},
    "superseded (R740)": {
        "records": ["HT154.", "HT97b", "PEWy5", "PEZg5", "SAMWa1"],
        "note": "What R740 makes obsolete in the layer's own texts. Two open variants are settled by step G9 and "
                "move to resolved_variants with their fields unchanged: R734's on HT 154 .1 (GORILA V against "
                "GORILA I, Younger and the record) and R732's on HT 97b (GORILA against Younger and the token "
                "lists). Two flag texts are replaced in place (FLAGS_REPLACED): R734's duplicate_record flag on PE "
                "Wy 5 said 'PE Wy 5 has no source', from Younger's page of 2019, but the name is the list's, hence "
                "the first edition's or the Rapports' by the list's note 39, and Younger's last state has it; "
                "R732's script_mixed flag on SAM Wa 1 quoted the seal's text with Younger's supplement of 2019. "
                "One note says that a variant's source is overtaken: PE Zg 5's 'not in GORILA, Younger or SigLA'. "
                "Not decided here: which of the records PE Zg 5 and PE Wy 5 should hold the text. R734 kept it "
                "under PE Zg 5 because PE Wy 5 seemed to have no source; that ground is gone, the text stays where "
                "it is, and the question is put to the user."},
    "R739's census on the new layer (R740)": {
        "records": ["HT154.", "HT62+73", "HT8b", "HT97b", "KH21", "KH82", "LACHZa1", "MAZb15", "PEZg6", "PH22a",
                    "PH9a", "PH9b", "PKZa27", "PKZb24", "SAMWe4", "ZAZg34"],
        "note": "R739's census, run again on the new layer from R739's own tables (CENSUS_MOVES): seventeen rows "
                "move, each from the outcome that R739 recorded, with a check that holds on the new layer and "
                "fails on R738's. The eleven candidates among the changed places: five are open variants (HT 8, KH "
                "21, PH 22, ZA Zg 34, PE Zg 6's ruling) and six carry a flag (HT 62+73, KH 82, PK Zb 24, PH 9 "
                "twice, SAM We 4). The three candidates among the added entries: two are in the text (LACH Za 1, "
                "PK Za 27) and one is an open variant (MA Zb 15). Two places that R739 found as open variants are "
                "in the text (HT 154, HT 97), and one lead is a variant (PE Zg 6's dividers). No candidate is "
                "left. The classes of the added entries describe an entry against the record's text and do not "
                "change when a record is flagged: the six entries of the class RECORD_HAS_TEXT keep it, and five "
                "of their records now carry a flag (DRA Zg 1, KN Ze <56>, PK Zb 26, POR Zf 2, VRY Zb 2; the sixth "
                "is KN Zb <53>, the record KN Zb 56), as do IN Zb 1 (LAYER_HAS_IT) and the two renamed entries (KN "
                "Wy 43; PE Wy 5, whose flag text is replaced). R739's committed report keeps every result: it "
                "describes R738's layer, which its script now rebuilds, and one line of it changes, the sha256 of "
                "that script (input_hashes.script)."},
    "the list of Del Freo and Zurbach 2011 (R740)": {
        "records": ["ARGZg1", "ARKHZc8", "ARMZg1", "CRZg3", "DRAZg1", "HTWc3023", "INZb1", "KH101", "KH102",
                    "KHWc2124", "KNWc23", "KNWc43", "KNZe56", "KNsceau", "LACHZa1", "MAZb15", "MILZb2", "MILZb3",
                    "MILZb4", "MIZb3", "MOZb2?", "MOZb3?", "NEZa1", "PEWy5", "PEZb8", "PEZg5", "PEZg6", "PHWb55",
                    "PKZb23", "PKZb24", "PKZb26", "PKZg22", "PORZf2", "PSIZa2", "PYRZb5", "SAMWa1", "SAMWe4",
                    "TELZb1", "THEZb15", "THEZb5", "THEZb7", "TIZb1", "VRYZb2", "ZAZb39"],
        "note": "Del Freo and Zurbach 2011 (BCH 135, 73-97), section III, 'Liste des documents et des éditions "
                "princeps respectives', pp. 86-93, lists the documents found or published since GORILA in four "
                "columns: the document, an X for a doubtful one, a reason for an excluded one, and the first "
                "edition. R737 held one page image (p. 86). For R740 the user asked for the article to be read in "
                "a real browser (Playwright), with the rule to stop at any human check: the browser was Chromium, "
                "driven by a script. The script's own check for the words of a human check fired on the "
                "article's page ('captcha', 'not a robot'): the words are in the page's HTML, in the hidden "
                "widget of the PDF download, which was not touched; the lead judged that the page itself is served "
                "with no human check, and went on. In two runs within three minutes the script loaded the "
                "article's page twice; the second run's log lists, in the site's own page viewer, the images of "
                "twelve pages (the article's first two, and 85 to 94), and the first run kept no list of its "
                "requests; the images of pages 87 to 93 were kept and are local inputs "
                "(LIST_PAGES pins them; they are not committed). Persée's robots.txt disallows the whole site to "
                "every client but four named search engines; the lead took the user's instruction to cover the "
                "visit and reported it to the user, whose call it is. The round's reviewer "
                "read the eight pages independently before opening the lead's tables; the two readings agree on "
                "every row used here, and the reviewer's found three things that the lead's had missed (the "
                "record KN sceau, and THE Zb 14 and THE fr. vase as names of records). What the round takes from "
                "the list: the twenty doubtful documents (LIST_DOUBTFUL; the note on the doubtful documents); the "
                "26 excluded ones (LIST_EXCLUDED): nineteen uninscribed roundels and one nodule without an "
                "inscription, of which the layer has two records, both without text, and six isolated signs, of "
                "which four have a record: PE Zb 8 holds one sign, as the list says; PSE Zb 2 holds a bullet "
                "before a break, which may be that sign unread (its flag of R737); and VRY Zb 2 and MIL Zb 4 hold "
                "two signs, which makes it uncertain that they are the list's documents (flags "
                "concordance_uncertain); the 22 documents that the list gives as unpublished (LIST_UNPUBLISHED): "
                "eleven have a record with a text of their own, of which four name a source in their "
                "imageRightsURL, which was not read for this round (KH 101, KH 102, KH Wc 2124, PYR Zb 5), and "
                "seven carry a flag (PK Zb 26, POR Zf 2, MIL Zb 2 and MIL Zb 3: reading_unverified; ARG Zg 1, MIL "
                "Zb 4 and VRY Zb 2 as above); a twelfth, ARKH Zb <10>, is a second name of the record ARKH Zc 8, "
                "whose text is ARKH Zc 8's own (that record has no source link and no flag); the names (PE Wy "
                "5, PE <6>, PK Wy 22, SA We 3 for the nodule that the layer calls SAM Wa 1; by the list's note 39 "
                "its names are those of the first editions or of the Rapports, with a first edition's other name "
                "in brackets); and its statement that the numbering of the Miletos documents will change (note "
                "64). YOUNGER_CITATIONS checks, on the pages, eighteen entries of Younger's last state: all hold; "
                "one cites page 88 for a document on page 89 (KN Wa 50), two do not say that the list marks the "
                "document (KN Wy 43, KN Wc 23), and one has other page numbers for Pelon 1995 than the list (MA Zb "
                "15). His last state cites the list 64 times (the lead's count and the reviewer's) in 63 entries "
                "(the lead's count), most often for the page alone."},
    "leads (R740)": {
        "records": ["ARGZg1", "DRAZg1", "HT154.", "HT8b", "HT97b", "KH101", "KH102", "KH21", "KHWc2124", "KNsceau",
                    "LACHZa1", "MAZb15", "MILZb2", "MILZb3", "MILZb4", "PEWy5", "PEZg5", "PEZg6", "PH9b", "PKZa27",
                    "PKZb26", "PKZb?", "PKZg22", "PYRZb5", "THEZb15", "THEZb5", "THEZb7", "ZAZg34"],
        "note": "Not acted on. (1) DRA Zg 1 and THE Zb 15: the first edition against the record (open variants; "
                "candidates for a correction, on the user's word). (2) PE Zg 5 and PE Wy 5: which record should "
                "hold the text. (3) THE Zb 7 and THE Zb 5: CTLA and Michailidou 2000-2001 would say which vase is "
                "TE Z 4. (4) MA Zb 15: Pelon 1995 and Perna 2003 would say whether Younger's two entries are one "
                "vase; the site's label *405-VS-*906 is the layer's only *906, and its second glyph is the "
                "fraction K. (5) PK Zb 26 and token 0 of the record PK Zb ?, which holds two of Younger's "
                "unnumbered entries (its flag): perhaps one sherd. (6) PK Za 27: the first "
                "edition's corner falls after JA-SA-SA; the record's transcription keeps its line break after the "
                "word, and no field marks the corner. (7) Fields that the layer does not correct: ARG Zg 1's site "
                "reads Arkhalkhori (a grave stele from Argos, by Younger and the list); PK Zg 22's support reads "
                "Stone object (the first edition: a clay disc); KN sceau's support reads Tablet (a seal, by the "
                "list); ZA Zg 34's support reads Stone vessel (a stone weight, by Younger); KH 21's imageRightsURL "
                "opens the page before its own; THE Zb 5's gloss '3/4' takes JE for the fraction, where Younger "
                "says 'sign, not fraction'. (8) The list's unpublished documents whose records name a source in "
                "their imageRightsURL (KH 101, KH 102, KH Wc 2124, PYR Zb 5) were not read against it. (9) PE Zg 6: "
                "Hallager 2012 is not held; the list's authors prefer to take the document for a tablet (note "
                "75). (10) HT 8b: what the mark after PA₃ is. (11) GORILA V 314 (PH 9b's *412VAS) was not read. "
                "(12) The round compared the list's two columns of status, and the entry 'inédit' of its column of "
                "editions, with the records (three tables: doubtful, excluded, unpublished), not the readings of "
                "the editions that it names. (13) MIL Zb 2, MIL Zb 3 and MIL Zb 4: the glyph strings hold lacunae "
                "that the token lists do not. (14) The glosses of step G9 (translatedWords, which no script run on "
                "the layer reads): LACH Za 1's ]MI keeps the site's gloss of a lone MI, 'liquid?', as HT 135a's "
                "]MI does before its numeral, although the edition reads the sign as the end of a word; HT 154's "
                "*21F[ and HT 97b's SA, which the step writes anew, take their labels and not the site's glosses "
                "of the lone signs ('ewe', 'flax'). The lead kept the one and wrote the others; one rule for "
                "the three would change the layer's bytes."},
}

# ---------------------------------------------------------------------------- step H, the build, R739's census
# step H on R738's layer against R740's, keyed by (record, token index): the row that goes (step G9 writes the break
# itself) and the rows that come (the lacuna before MI, the lacuna after U-NA-KA); R738's edge marks and inner
# losses do not move
H_GONE = [("HT154.", 3, "TI", "TI[")]
H_ADDED = [("LACHZa1", 0, "MI", "]MI"), ("PKZa27", 5, "U-NA-KA", "U-NA-KA[")]
H_ROWS, H_WITHHELD = (607, 608), 111        # the rows on R738's layer and on R740's; the withheld marks
# the tokens with a lost element of a complex sign ('+[ ]'), on R738's layer and on R740's
LOST_ELEMENT_TOKENS = (17, 17)
# the records whose text differs from PR #14's final build: on R738's layer (R738's census) and on the new one
FINAL_BUILD_DIFFERS = (156, 160)
FINAL_BUILD_NEWLY_DIFFERING = ["HT154.", "HT97b", "LACHZa1", "PKZa27"]
CENSUS_KINDS = ("token", "tokens", "variant", "flag")

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _kind(flag: str) -> str:
    return flag.split(": ", 1)[0] if ": " in flag else ""


def _named() -> set:
    return (set(TEXT) | set(OPEN_VARIANTS) | set(RESOLVED_VARIANTS) | {u["record"] for u in LAYER_UPDATES}
            | set(FLAGS_REPLACED) | set(FLAGS))


def _check_tables() -> None:
    used = set()
    for rid, spec in TEXT.items():
        if set(spec) - {"changes", "after_steps", "edits", "strings", "string_kind", "ref", "evidence"}:
            raise AssertionError(f"{rid}: a G9 entry has unknown keys")
        for kind, fields, i, before, after in spec["edits"]:
            if not before or fields not in (LISTS, WT, TL, TLTR):
                raise AssertionError(f"{rid}: an edit replaces nothing or does not name the field constants")
            if any(len(t) != len(fields) for t in before + after):
                raise AssertionError(f"{rid}: a token does not have one entry per field")
            if not isinstance(i, int) or not kind:
                raise AssertionError(f"{rid}: an edit names its kind and its index")
        if not set(spec["strings"]) <= set(STRINGS):
            raise AssertionError(f"{rid}: unknown glyph string")
        if not all(isinstance(fr, tuple) and len(fr) in (2, 3) and all(isinstance(x, str) for x in fr) and
                   (len(fr) == 2 or fr[2]) and fr[0] != fr[1] for reps in spec["strings"].values() for fr in reps):
            raise AssertionError(f"{rid}: a glyph-string fragment is not (old, new) or (old, new, kind)")
        if spec["strings"] and not spec.get("string_kind"):
            raise AssertionError(f"{rid}: an entry that changes a glyph string names its string_kind")
        if not spec["edits"] and not spec["strings"]:
            raise AssertionError(f"{rid}: an entry changes nothing")
        if not spec.get("changes") or not spec.get("ref") or not spec.get("evidence"):
            raise AssertionError(f"{rid}: every record names its changes, ref and evidence")
        if not all(c in G9_CHANGES for c in spec["changes"]):
            raise AssertionError(f"{rid}: an unknown change id, or one that is not step G9's")
        used |= set(spec["changes"])
        if not set(spec["after_steps"]) <= EARLIER_STEPS:
            raise AssertionError(f"{rid}: unknown earlier step")
    if used != set(G9_CHANGES):
        raise AssertionError("every change id of step G9 is used by a record")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            if (set(v) - {"layer"} != {"locus", "baseline", "alternative", "status", "source"}
                    or not v["source"].startswith("R740:") or v["status"] not in VARIANT_STATUSES):
                raise AssertionError(f"{rid}: an open variant lacks a key, has an unknown one, no 'R740:' source or "
                                     f"an unknown status")
            if "layer" in v and (set(v["layer"]) != {"step", "reading", "note"} or not isinstance(v["layer"]["reading"],
                                                                                               list)):
                raise AssertionError(f"{rid}: a 'layer' entry has unknown keys")
    for rid, entries in RESOLVED_VARIANTS.items():
        for e in entries:
            if (set(e) != {"match", "decision", "rows", "reading", "glosses", "reads", "ref"}
                    or set(e["match"]) != {"locus", "source_prefix"} or len(e["reading"]) != len(e["glosses"])
                    or not all(len(r) == 5 and r[0] == "G9" for r in e["rows"]) or e["reads"] != "alternative"
                    or not e["ref"].startswith("R740-")):
                raise AssertionError(f"{rid}: a resolution has unknown keys or rows of another step")
            if rid not in TEXT:
                raise AssertionError(f"{rid}: a variant is resolved on a record that step G9 does not correct")
    for u in LAYER_UPDATES:
        if set(u) - {"record", "match", "pop", "check", "note"} or not u["note"].startswith("R740:"):
            raise AssertionError(f"{u['record']}: a layer update has unknown keys or no 'R740:' note")
        if set(u["match"]) - {"locus", "source_prefix", "layer_reading"} or not {"locus", "source_prefix"} <= set(
                u["match"]):
            raise AssertionError(f"{u['record']}: a layer update matches by locus, source prefix and 'layer' reading")
        if not all(isinstance(k, int) for k in u.get("check", {})):
            raise AssertionError(f"{u['record']}: a layer update checks tokens by their index")
        if u.get("pop", "layer") != "layer" or ("pop" in u) != ("layer_reading" in u["match"]):
            raise AssertionError(f"{u['record']}: a layer update pops a 'layer' entry, which it names by its reading")
    if RESOLUTION_UPDATES:
        raise AssertionError("R740 rewrites no inherited resolution: annotate() has no code for an entry here")
    resolved = {(rid, e["match"]["locus"]) for rid, es in RESOLVED_VARIANTS.items() for e in es}
    for e in NOTE_CHECKS_SUPERSEDED:
        if (not isinstance(e, dict) or set(e) != {"record", "locus", "round", "check", "now"}
                or sorted(e["check"]) != sorted(e["now"])):
            raise AssertionError(f"a superseded note check names its record, locus, round, check and tokens now: {e!r}")
        if (e["record"], e["locus"]) not in resolved:
            raise AssertionError("a superseded note check belongs to a variant that R740 does not resolve")
    for rid, reps in FLAGS_REPLACED.items():
        for old, new in reps:
            if (old == new or _kind(old) != _kind(new) or _kind(old) not in REPLACED_FLAG_KINDS
                    or not re.match(r"[a-z_]+: ", old)):
                raise AssertionError(f"{rid}: a replaced flag keeps its kind and changes its text")
    for rid, fl in FLAGS.items():
        if not fl or not all(_kind(f) in FLAG_KINDS and f.startswith(_kind(f) + ": ") for f in fl):
            raise AssertionError(f"{rid}: a flag does not begin with a known kind and ': '")
    for k, n in NOTES.items():
        if (set(n) != {"records", "note"} or not isinstance(n["records"], list)
                or n["records"] != sorted(set(n["records"]))):
            raise AssertionError(f"NOTES[{k!r}]: each note names its records, sorted and once each, and its text")
    for row in CENSUS_MOVES:
        if (len(row) != 6 or row[0] not in ("HTtexts", "misctexts") or not row[1] or row[3] == row[4]
                or not isinstance(row[5], tuple) or row[5][0] not in CENSUS_KINDS):
            raise AssertionError(f"a census move names its page, entry, kind, two outcomes and a check: {row!r}")
    if _named() != set(NOTES["the user's answers of 2026-11-25 (R740)"]["records"]):
        raise AssertionError("NOTES[\"the user's answers of 2026-11-25 (R740)\"] names exactly the records that "
                             "R740's tables change")
    if set(TEXT) != set(NOTES["step G9 (R740)"]["records"]):
        raise AssertionError("NOTES['step G9 (R740)'] names exactly step G9's records")
    doubtful = {rid for rid, fl in FLAGS.items() if any(_kind(f) == "attribution_disputed" for f in fl)}
    if doubtful != set(NOTES["the doubtful documents (R740)"]["records"]):
        raise AssertionError("NOTES['the doubtful documents (R740)'] names exactly the records flagged as doubtful")
    if {r[5][1] for r in CENSUS_MOVES} != set(NOTES["R739's census on the new layer (R740)"]["records"]):
        raise AssertionError("NOTES[\"R739's census on the new layer (R740)\"] names exactly the records of the "
                             "census's moves")


_check_tables()


# ---------------------------------------------------------------------------- the step

def in_step(rec: dict) -> bool:
    """The three token lists have the same length, with dividers and line breaks at the same indices (R731's test)."""
    lists = [rec.get(f) or [] for f in LISTS]
    if len({len(x) for x in lists}) > 1:
        return False
    return all(len({x[k] == mark for x in lists}) == 1 for mark in (DIVIDER, NL) for k in range(len(lists[0])))


def _simulate(rid: str, rec: dict):
    """One G9 record's edits and fragments run on copies, in order: (lists, strings, failures)."""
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
    """The failures of one G9 record against the tokens and fragments its edits expect (empty when all hold)."""
    return _simulate(rid, rec)[2]


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's G9 corrections in place. Returns the log entries [(kind, locus, before, after, ref)]; a
    parsedInscription and transcription with the same fragment list share one row, as in R728-R737; a string row's kind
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


# ---------------------------------------------------------------------------- R740's annotation pass

def _layer_entry(rid: str, lay: dict, corpus: dict, log_rows: list, r731) -> dict:
    """R740's own 'layer' entry, checked as R730-R738 check theirs: a row of its step holds the reading (as a run of
    tokens), and the reading occurs once in transliteratedWords."""
    after = " ".join(lay["reading"])
    if not r731._row_holds(log_rows, rid, lay["step"], show(lay["reading"]), exact=False):
        raise AssertionError(f"R740 {rid}: no step {lay['step']} row holds {after!r}")
    if not r731._occurs_once(corpus[rid].get("transliteratedWords") or [], lay["reading"]):
        raise AssertionError(f"R740 {rid}: {after!r} does not occur once in transliteratedWords")
    return {"round": "R740", "step": lay["step"], "reading": after, "note": lay["note"]}


def stored_variant(v: dict) -> dict:
    """An entry of OPEN_VARIANTS as the layer stores it (its 'layer' entry with the round and the reading as text)."""
    v = copy.deepcopy(v)
    if "layer" in v:
        lay = v["layer"]
        v["layer"] = {"round": "R740", "step": lay["step"], "reading": " ".join(lay["reading"]), "note": lay["note"]}
    return v


def resolution_of(e: dict) -> dict:
    """The 'resolution' that R740 writes on a variant it resolves, from the variant's entry in RESOLVED_VARIANTS."""
    return {"round": "R740", "decision": e["decision"], "step": ", ".join(r[0] for r in e["rows"]),
            "reading": " ".join(e["reading"]), "reads": e["reads"], "ref": e["ref"],
            "translatedWords": "in step since R740's step G9: " + "; ".join(
                f"'{g}' for {t}" for g, t in zip(e["glosses"], e["reading"]))}


def resolution_failures(rid: str, res: dict, corpus: dict, rows: set, r729, r730, r731, r732, r734, r735, r737,
                        r738=None) -> list:
    """The checks an inherited resolution's own round made, repeated on a layer (empty when all hold): R729's to
    R737's as R738 repeats them, and R740's own as R740 made them (its rows are in the change log, its reading occurs
    once with its glosses, and the stored resolution is the one its table entry yields)."""
    r738 = r738 or _R738
    if res["round"] != "R740":
        return r738.resolution_failures(rid, res, corpus, rows, r729, r730, r731, r732, r734, r735, r737)
    es = [e for e in RESOLVED_VARIANTS.get(rid, []) if e["decision"] == res["decision"]]
    if len(es) != 1:
        return [f"{rid}: R740's resolution {res['decision']} is not in its table"]
    e, bad = es[0], []
    for step, *row in e["rows"]:
        if (rid, step, *row) not in rows:
            bad.append(f"{rid}: the step {step} row {row} is gone")
    tw, trw = corpus[rid].get("transliteratedWords") or [], corpus[rid].get("translatedWords") or []
    n = len(e["reading"])
    pos = [i for i in range(len(tw) - n + 1) if tw[i:i + n] == e["reading"]]
    if len(pos) != 1 or trw[pos[0]:pos[0] + n] != e["glosses"]:
        bad.append(f"{rid}: R740's reading does not occur once with its glosses")
    if resolution_of(e) != res:
        bad.append(f"{rid}: the stored resolution is not the one R740's table yields")
    return bad


def annotate(corpus: dict, variants: dict, resolved: dict, flags: dict, log_rows: list, held: dict, decisions: list,
             r729=None, r730=None, r731=None, r732=None, r734=None, r735=None, r737=None, r738=None):
    """R740's annotation pass, run by R710's build after step H. The inherited variants, resolutions and flags come from
    R738's tail, run on a copy of the corpus forked after step G8. In this order: (1) every inherited 'layer' entry
    (R729-R738) is re-checked against the new transliteratedWords and change log, and must hold unless it sits on a
    variant that this pass resolves; (2) every inherited resolution (R729-R737) is re-checked as its round made it; (3)
    the tokens and held marks that R731's to R738's notes point at, but for the checks that R737 superseded (which
    must fail as R737 recorded) and those that NOTE_CHECKS_SUPERSEDED names (none), on a variant this pass resolves;
    (4) R740's notes on inherited variants, each open exactly once without a note, its tokens as the check names them;
    (5) the inherited variants that step G9 settles move to 'resolved_variants' (their fields unchanged), each with
    its rows in the change log and its reading once with its glosses; (6) FLAGS_REPLACED: each old text found exactly
    once among the record's inherited flags, and the new text put in its place; (7) R740's own variants (their 'layer'
    entries checked) and flags, after the inherited ones. Any failure raises. `decisions` (R654's) is not read: the
    signature is that of R729's to R738's passes. Returns (variants, resolved, flags)."""
    r729 = r729 or _load_mod("r729_for_r740", "analysis/r729_open_items_errata.py")
    r730 = r730 or _load_mod("r730_for_r740", "analysis/r730_complex_signs_errata.py")
    r731 = r731 or _load_mod("r731_for_r740", "analysis/r731_open_leads_errata.py")
    r732 = r732 or _load_mod("r732_for_r740", "analysis/r732_fields_round_errata.py")
    r734 = r734 or _load_mod("r734_for_r740", "analysis/r734_corrigenda_duplicates_errata.py")
    r735 = r735 or _load_mod("r735_for_r740", "analysis/r735_pr14_final_errata.py")
    r738 = r738 or _R738
    r737 = r737 or r738._R737
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    resolved = {k: copy.deepcopy(v) for k, v in resolved.items()}
    flags = {k: list(v) for k, v in flags.items()}
    rows = {tuple(r[:6]) for r in log_rows}
    resolving = {(rid, e["match"]["locus"]) for rid, es in RESOLVED_VARIANTS.items() for e in es}
    # 1. the inherited 'layer' entries (R729-R738), re-checked: each must hold, unless its variant is resolved here
    layer_fail = []
    for rid in sorted(set(variants) | set(resolved)):
        for x in variants.get(rid, []) + resolved.get(rid, []):
            if "layer" in x and not r731._layer_holds(rid, x["layer"], corpus, log_rows):
                layer_fail.append((rid, x["locus"], x["layer"]["reading"]))
    stray = [f for f in layer_fail if f[:2] not in resolving]
    if stray:
        raise AssertionError(f"R740: inherited 'layer' entries fail on the new layer: {stray}")
    # 2. the inherited resolutions (R729-R734 and R737; R735 and R738 made none): every one must hold
    for rid in sorted(resolved):
        for x in resolved[rid]:
            bad = r738.resolution_failures(rid, x["resolution"], corpus, rows, r729, r730, r731, r732, r734, r735,
                                           r737)
            if bad:
                raise AssertionError(f"R740: an inherited resolution fails on the new layer: {bad}")
    # 3. R731's to R738's notes point at their tokens (and R731's at its held marks), but for the checks that R737
    #    superseded (as R738's pass handles them: each must fail in every token it names, with the tokens R737
    #    recorded) and those that R740 supersedes (NOTE_CHECKS_SUPERSEDED, on a variant this pass resolves; none)
    superseded = {(e["record"], e["locus"], e["round"]): e for e in r737.NOTE_CHECKS_SUPERSEDED}
    own = {(e["record"], e["locus"], e["round"]): e for e in NOTE_CHECKS_SUPERSEDED}
    if set(superseded) & set(own):
        raise AssertionError("R740 supersedes a note check that R737 superseded")
    failed = set()
    for rnd, mod in (("R731", r731), ("R732", r732), ("R734", r734), ("R735", r735), ("R737", r737),
                     ("R738", r738)):
        for u in mod.LAYER_UPDATES:
            tw = corpus[u["record"]].get("transliteratedWords") or []
            bad = [i for i, tok in u.get("check", {}).items() if i >= len(tw) or tw[i] != tok]
            if "held" in u and held.get((u["record"], u["held"]["token"])) != (u["held"]["label"], u["held"]["mark"]):
                bad.append("held")
            if bad:
                key = (u["record"], u["match"]["locus"], rnd)
                e = superseded.get(key) or own.get(key)
                if (e is None or (key in own and key[:2] not in resolving) or u.get("check") != e["check"]
                        or set(bad) != set(e["check"])
                        or any(i >= len(tw) or tw[i] != tok for i, tok in e["now"].items())):
                    raise AssertionError(f"R740: an inherited note ({rnd}) on {u['record']} no longer points at its "
                                         f"tokens ({bad})")
                failed.add(key)
    if failed != set(superseded) | set(own):
        raise AssertionError(f"R740: a superseded note check holds: {sorted((set(superseded) | set(own)) - failed)}")
    # 4. R740's notes on inherited variants
    for u in LAYER_UPDATES:
        rid, m = u["record"], u["match"]
        hits = [x for x in variants.get(rid, []) if x.get("locus") == m["locus"]
                and x.get("source", "").startswith(m["source_prefix"])
                and ("layer_reading" not in m or x.get("layer", {}).get("reading") == m["layer_reading"])]
        if len(hits) != 1 or "note" in hits[0]:
            raise AssertionError(f"R740 {rid}: the variant at {m['locus']!r} is not open exactly once without a note")
        tw = corpus[rid].get("transliteratedWords") or []
        for i, tok in u.get("check", {}).items():
            if i >= len(tw) or tw[i] != tok:
                raise AssertionError(f"R740 {rid}: token {i} is not {tok!r}")
        if u.get("pop"):
            hits[0].pop(u["pop"])
        hits[0]["note"] = u["note"]
    # 5. inherited variants that step G9 settles
    for rid, entries in sorted(RESOLVED_VARIANTS.items()):
        for e in entries:
            m = e["match"]
            hits = [x for x in variants.get(rid, []) if x.get("locus") == m["locus"]
                    and x.get("source", "").startswith(m["source_prefix"])]
            if len(hits) != 1:
                raise AssertionError(f"R740 {rid}: the variant to resolve is not open exactly once ({len(hits)})")
            for step, *row in e["rows"]:
                if (rid, step, *row) not in rows:
                    raise AssertionError(f"R740 {rid}: the step {step} row {row} is not in the change log")
            tw, trw = corpus[rid].get("transliteratedWords") or [], corpus[rid].get("translatedWords") or []
            n = len(e["reading"])
            pos = [i for i in range(len(tw) - n + 1) if tw[i:i + n] == e["reading"]]
            if len(pos) != 1 or trw[pos[0]:pos[0] + n] != e["glosses"]:
                raise AssertionError(f"R740 {rid}: the reading does not occur once with its glosses")
            hit = hits[0]
            variants[rid].remove(hit)
            if not variants[rid]:
                del variants[rid]
            resolved.setdefault(rid, []).append({**hit, "resolution": resolution_of(e)})
    # 6. inherited flags whose text R740 replaces, in place
    for rid, reps in sorted(FLAGS_REPLACED.items()):
        for old, new in reps:
            n = flags.get(rid, []).count(old)
            if n != 1:
                raise AssertionError(f"R740 {rid}: the flag to replace occurs {n} times among the inherited flags")
            flags[rid][flags[rid].index(old)] = new
    # 7. R740's own variants and flags
    for rid, vs in OPEN_VARIANTS.items():
        if rid not in corpus:
            raise AssertionError(f"R740: open variant on {rid}, which is not a record")
        for v in vs:
            v = copy.deepcopy(v)
            if "layer" in v:
                v["layer"] = _layer_entry(rid, v["layer"], corpus, log_rows, r731)
            variants[rid] = variants.get(rid, []) + [v]
    for rid, fl in FLAGS.items():
        if rid not in corpus:
            raise AssertionError(f"R740: a flag on {rid}, which is not a record")
        flags[rid] = flags.get(rid, []) + list(fl)
    return variants, resolved, flags


# ---------------------------------------------------------------------------- censuses

def _without_h(rid: str, rec: dict, undo: dict) -> dict:
    """A record's five text fields with step H's marks taken out of transliteratedWords (R735's without_h)."""
    out = {f: copy.deepcopy(rec.get(f)) for f in TEXT_FIELDS}
    out["transliteratedWords"] = [undo.get((rid, i), t) for i, t in enumerate(rec.get("transliteratedWords") or [])]
    return out


def g9_edit(pre: dict, layer: dict, pre_undo: dict, undo: dict) -> dict:
    """Step G9's edit against R738's layer, field by field, step H's marks set aside on both layers: each of TEXT's
    records, with its edits and fragments run on R738's text, gives the new text in every field (the fields that stay
    are named); and every other record's text is R738's."""
    out = {}
    for rid, spec in sorted(TEXT.items()):
        a, b = _without_h(rid, pre[rid], pre_undo), _without_h(rid, layer[rid], undo)
        lists, strings, bad = _simulate(rid, a)
        want = {**lists, **strings}
        out[rid] = {"fields": {f: {"moves": a[f] != b[f], "as_recorded": b[f] == want[f]} for f in TEXT_FIELDS},
                    "fields_that_stay": [f for f in TEXT_FIELDS if a[f] == b[f]],
                    "lengths": [len(a["words"] or []), len(b["words"] or [])], "guards": bad}
    moved = sorted(r for r in layer if {k: v for k, v in layer[r].items() if k != "r710"}
                   != {k: v for k, v in pre[r].items() if k != "r710"})
    holds = moved == sorted(TEXT) and all(not e["guards"] and all(x["as_recorded"] for x in e["fields"].values())
                                          for e in out.values())
    return {"records_whose_text_moves": moved, "edits": out, "holds": holds}


def _h_by_index(rows: list) -> dict:
    return {(r[0], int(r[3].split()[1])): (r[4], r[5]) for r in rows if r[1] == "H"}


def step_h(pre_rows: list, rows: list, pre_held: dict, held: dict, edge_ref: str, r738=None) -> dict:
    """Step H on R738's layer against R740's, row by row, keyed by (record, token index): the rows that go and come
    (H_GONE and H_ADDED), the rows that change (none), R732-04's edge marks and the rows by R731's rule that keep a [?]
    inside a word (R738's, unmoved), and the withheld marks (the same)."""
    r738 = r738 or _R738
    old, new = _h_by_index(pre_rows), _h_by_index(rows)
    edge = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] == edge_ref)
    inner = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] != edge_ref and "-[?]-" in r[5])
    gone = [[*k, *old[k]] for k in sorted(set(old) - set(new))]
    added = [[*k, *new[k]] for k in sorted(set(new) - set(old))]
    changed = [[*k, *old[k], *new[k]] for k in sorted(set(old) & set(new)) if old[k] != new[k]]
    return {"r738_rows": len(old), "r740_rows": len(new), "gone": gone, "added": added, "changed": changed,
            "as_recorded": (gone == [list(x) for x in H_GONE] and added == [list(x) for x in H_ADDED]
                            and not changed),
            "edge": [list(x) for x in edge], "edge_as_recorded": edge == sorted(r738.EDGE_ROWS_R738),
            "inner_losses": [list(x) for x in inner], "inner_losses_as_recorded": inner == sorted(r738.INNER_LOSSES),
            "withheld": [len(pre_held), len(held)], "withheld_equal": pre_held == held}


ANNOTATION_KEYS = ("corrections", "open_variants", "resolved_variants", "flags")


def annotation_moves(pre: dict, layer: dict) -> dict:
    """The records whose 'r710' annotation moves between R738's layer and R740's, with the keys that move. For every
    record the new annotation is derived again from R738's layer and R740's tables, key by key, and compared: the
    corrections gain G9 before H in step G9's records, and H where step H adds a row to a record that had none
    (H_ADDED), and nowhere else; the flags are R738's with FLAGS_REPLACED's texts in place and R740's after them; the
    open variants are R738's, less the ones R740 resolves, with R740's notes on the ones it annotates, and R740's own
    after them, as the layer stores them; the resolutions are R738's with R740's after them, each holding its
    variant's fields unchanged and the resolution that its table entry yields. So nothing inherited is lost, doubled
    or moved, in a named record or in any other, and nothing new differs from the tables."""
    def ann(lay, rid, key):
        return (lay[rid].get("r710") or {}).get(key, [])

    def hit(v, m):
        return v.get("locus") == m["locus"] and v.get("source", "").startswith(m["source_prefix"])
    h_added = {r[0] for r in H_ADDED}
    out, wrong = {}, {}
    for rid in sorted(layer):
        moved = [k for k in ANNOTATION_KEYS if ann(pre, rid, k) != ann(layer, rid, k)]
        if moved:
            out[rid] = moved
        if set((layer[rid].get("r710") or {})) - set(ANNOTATION_KEYS):
            wrong.setdefault(rid, []).append("an unknown key")
        old = ann(pre, rid, "corrections")
        want = ([c for c in old if c != "H"] + (["G9"] if rid in TEXT else [])
                + (["H"] if "H" in old or rid in h_added else []))
        if ann(layer, rid, "corrections") != want:
            wrong.setdefault(rid, []).append("corrections")
        kept = list(ann(pre, rid, "flags"))
        for a, b in FLAGS_REPLACED.get(rid, []):
            if kept.count(a) != 1:
                wrong.setdefault(rid, []).append("a replaced flag")
            else:
                kept[kept.index(a)] = b
        if ann(layer, rid, "flags") != kept + FLAGS.get(rid, []):
            wrong.setdefault(rid, []).append("flags")
        settled = [e["match"] for e in RESOLVED_VARIANTS.get(rid, [])]
        keep, gone = [], []
        for v in copy.deepcopy(ann(pre, rid, "open_variants")):
            if any(hit(v, m) for m in settled):
                gone.append(v)
                continue
            for u in LAYER_UPDATES:
                if u["record"] == rid and hit(v, u["match"]):
                    v["note"] = u["note"]
            keep.append(v)
        if ann(layer, rid, "open_variants") != keep + [stored_variant(v) for v in OPEN_VARIANTS.get(rid, [])]:
            wrong.setdefault(rid, []).append("open_variants")
        res, old_res = ann(layer, rid, "resolved_variants"), ann(pre, rid, "resolved_variants")
        new_res = res[len(old_res):]
        if (res[:len(old_res)] != old_res
                or [{k: v for k, v in x.items() if k != "resolution"} for x in new_res] != gone
                or [x.get("resolution") for x in new_res]
                != [resolution_of(e) for e in RESOLVED_VARIANTS.get(rid, [])]):
            wrong.setdefault(rid, []).append("resolved_variants")
    named = _named()
    return {"records": out, "as_named": set(out) == named, "not_as_the_tables_say": wrong,
            "holds": set(out) == named and not wrong}


def r739_census(pre: dict, layer: dict) -> dict:
    """R739's census on the new layer, from R739's tables alone (no local input). Each row of CENSUS_MOVES names an
    entry of R739's CHANGES (by page, entry and kind) or of its ADDED (by page and entry, kind None), whose outcome must
    be the row's 'before'; the row's check must hold on the new layer and fail on R738's. Every other entry of CHANGES
    must still pass its own check on the new layer, and every other entry of ADDED its own condition (NO_TEXT: no
    record of the entry holds a text; RECORD_HAS_TEXT: one does; its records exist). The places by outcome before are
    those of R739's committed report; after the moves no CANDIDATE is left in either table."""
    r739 = _load_mod("r739_for_r740", "analysis/r739_younger_later_pages_census.py")
    report = json.loads(R739_REPORT.read_text(encoding="utf-8"))
    r737_notes = json.loads(R737_REPORT.read_text(encoding="utf-8"))["notes"]
    leads = r739.r736.r734_lead_records()
    after_changes = [e["outcome"] for e in r739.CHANGES]
    after_added = {(p, n): v[0] for p, t in r739.ADDED.items() for n, v in t.items()}
    rows, problems, moved_changes, moved_added = [], [], set(), set()
    for page, entry, kind, before, after, chk in CENSUS_MOVES:
        if kind is None:
            key = (page, entry)
            found = key in after_added
            outcome = after_added.get(key)
            if found:
                moved_added.add(key)
                after_added[key] = after
        else:
            hits = [i for i, e in enumerate(r739.CHANGES)
                    if (e["page"], e["entry"], e.get("kind")) == (page, entry, kind)]
            found = len(hits) == 1
            outcome = r739.CHANGES[hits[0]]["outcome"] if found else None
            if found:
                moved_changes.add(hits[0])
                after_changes[hits[0]] = after
        new_holds = r739.check_holds(chk, layer, leads, r737_notes)
        old_holds = r739.check_holds(chk, pre, leads, r737_notes)
        old_check = r739.CHANGES[hits[0]].get("check") if kind is not None and found else None
        row = {"page": page, "entry": entry, "kind": kind, "before": before, "after": after, "check": list(chk),
               "found": found, "outcome_as_recorded": outcome == before, "holds_on_the_new_layer": new_holds,
               "fails_on_r738_layer": not old_holds,
               "r739_check": list(old_check) if old_check else None,
               "r739_check_on_the_new_layer": (r739.check_holds(old_check, layer, leads, r737_notes)
                                               if old_check else None)}
        rows.append(row)
        if not (found and outcome == before and new_holds and not old_holds):
            problems.append(f"{page} {entry} {kind}: {row}")
    unmoved_failing = []
    for i, e in enumerate(r739.CHANGES):
        if i not in moved_changes and not r739.check_holds(e.get("check"), layer, leads, r737_notes):
            unmoved_failing.append(f"CHANGES {e['page']} {e['entry']}: {e.get('check')!r}")
    for page, table in r739.ADDED.items():
        for n, (oc, recs, *_rest) in table.items():
            if (page, n) in moved_added:
                continue
            text = [any(t for t in (layer.get(r, {}).get("transliteratedWords") or []) if t != NL) for r in recs]
            if (any(r not in layer for r in recs) or (oc == "NO_TEXT" and any(text))
                    or (oc == "RECORD_HAS_TEXT" and not any(text))):
                unmoved_failing.append(f"ADDED {page} {n}: {oc}")
    count = lambda xs: dict(sorted(collections.Counter(xs).items()))  # noqa: E731
    by = {"changes": {"before": count(e["outcome"] for e in r739.CHANGES), "after": count(after_changes)},
          "added": {"before": count(v[0] for t in r739.ADDED.values() for v in t.values()),
                    "after": count(after_added.values())}}
    recorded = (by["changes"]["before"] == report["census"]["places_by_outcome"]
                and by["added"]["before"] == report["added"]["by_outcome"])
    left = ([f"CHANGES {e['page']} {e['entry']}" for i, e in enumerate(r739.CHANGES) if after_changes[i] == "CANDIDATE"]
            + [f"ADDED {p} {n}" for (p, n), oc in after_added.items() if oc == "CANDIDATE"])
    return {"moves": rows, "problems": problems, "unmoved_checks_failing": unmoved_failing,
            "places_by_outcome": by, "before_as_r739_report": recorded, "candidates_left": left,
            "holds": not problems and not unmoved_failing and recorded and not left}


def final_build(base: dict, pre: dict, layer: dict, pre_undo: dict, undo: dict, r710, r738=None):
    """The layer's text against PR #14's final build, with R735's census functions and R729's to R740's notes (None when
    the build is not on this machine): on R738's layer, with R738's notes, the records that differ are R738's; on the
    new layer they are those and step G9's records that did not differ before, each explained; G9's records' fields
    that differ are listed for both layers."""
    r738 = r738 or _R738
    r735, r737 = r710.r735, r710.r737
    if not r735.final_build_present():
        return None
    build = r735.read_final_build(r735.FINAL_BUILD)
    notes_old = {**r735.notes_up_to(r710, True), **r737.NOTES, **r738.NOTES}
    rounds_old = r735.SOURCE_ROUNDS + ("R737:", "R738:")
    old = r735.census(base, build, pre, pre_undo, notes_old, rounds_old)
    new = r735.census(base, build, layer, undo, {**notes_old, **NOTES}, rounds_old + ("R740:",))
    a, b = set(old["differs"]), set(new["differs"])
    return {"head": r735.FINAL_BUILD_HEAD, "sha256": r735.FINAL_BUILD_SHA256,
            "differs": [len(old["differs"]), len(new["differs"])],
            "equal": [old["equal_to_build"], new["equal_to_build"]],
            "differ_on_the_new_layer_only": sorted(b - a), "differ_on_r738_layer_only": sorted(a - b),
            "unexplained": new["unexplained"], "unexplained_on_r738_layer": old["unexplained"],
            "g9_records": {rid: {"r738": old["differs"].get(rid, {}).get("fields", []),
                                 "r740": new["differs"].get(rid, {}).get("fields", []),
                                 "explained_by": new["differs"].get(rid, {}).get("explained_by", [])}
                           for rid in sorted(TEXT)}}


def _signs_of(rec) -> list:
    """A record's tokens that hold a sign: line breaks, lone lacunae and dividers set aside."""
    return [t for t in ((rec or {}).get("transliteratedWords") or []) if t not in (NL, LACUNA, DIVIDER)]


def _flag_kinds_of(rec) -> set:
    return {_kind(f) for f in ((rec or {}).get("r710") or {}).get("flags", [])}


def list_census(layer: dict) -> dict:
    """Del Freo and Zurbach's list against the new layer. Its page images, when the folder is on this machine (None
    otherwise), must be the pinned files. LIST_DOUBTFUL: a row marked R737, R740 or OTHER_SOURCE names a record that
    holds a text and carries a flag attribution_disputed (the rows marked R740 are exactly the records that FLAGS
    flags so); CONCORDANCE, a record that holds a text and carries a flag concordance_uncertain; NO_TEXT, a record
    without a sign; None, no record. LIST_EXCLUDED: NO_RECORD; NO_TEXT, a record without a sign and without a
    divider; AGREES, a record whose text is one sign; UNREAD_ONLY, a record with a divider, no sign and a flag
    divider_or_unread_sign; DIFFERS, a record whose text has a sign-group and that carries a flag
    concordance_uncertain. LIST_UNPUBLISHED: NO_RECORD; NO_TEXT; NAME_ONLY; LINKED, a record with a text whose
    imageRightsURL names a source; FLAGGED, a record with a text and a flag attribution_disputed,
    concordance_uncertain or reading_unverified. So no record of an unpublished document holds a text without a
    named source or a flag."""
    pages = None
    if LIST_FOLDER.is_dir():
        pages = {f: hashlib.sha256((LIST_FOLDER / f).read_bytes()).hexdigest() == h if (LIST_FOLDER / f).is_file()
                 else False for f, h in LIST_PAGES.items()}
    bad = []
    for page, name, _, rid, _, flag in LIST_DOUBTFUL:
        rec = layer.get(rid) if rid else None
        signs, kinds = _signs_of(rec), _flag_kinds_of(rec)
        if flag is None:
            ok = rid is None
        elif flag == "NO_TEXT":
            ok = rec is not None and not signs and "attribution_disputed" not in kinds
        elif flag == "CONCORDANCE":
            ok = rec is not None and bool(signs) and "concordance_uncertain" in kinds
        else:
            ok = (flag in ("R737", "R740", "OTHER_SOURCE") and rec is not None and bool(signs)
                  and "attribution_disputed" in kinds)
        if not ok:
            bad.append(f"doubtful: {name} ({rid}) is not as its row says ({flag})")
    for page, name, _, _, rid, verdict in LIST_EXCLUDED:
        rec = layer.get(rid) if rid else None
        signs, kinds = _signs_of(rec), _flag_kinds_of(rec)
        tokens = (rec or {}).get("transliteratedWords") or []
        ok = {"NO_RECORD": rid is None,
              "NO_TEXT": rec is not None and not signs and DIVIDER not in tokens,
              "AGREES": rec is not None and len(signs) == 1 and "-" not in signs[0],
              "UNREAD_ONLY": (rec is not None and not signs and DIVIDER in tokens
                              and "divider_or_unread_sign" in kinds),
              "DIFFERS": (rec is not None and any("-" in t for t in signs)
                          and "concordance_uncertain" in kinds)}.get(verdict, False)
        if not ok:
            bad.append(f"excluded: {name} ({rid}) is not as its row says ({verdict})")
    for page, name, _, rid, verdict in LIST_UNPUBLISHED:
        rec = layer.get(rid) if rid else None
        signs, kinds = _signs_of(rec), _flag_kinds_of(rec)
        ok = {"NO_RECORD": rid is None,
              "NO_TEXT": rec is not None and not signs,
              "NAME_ONLY": rec is not None and name.replace(" ", "") in (rec.get("names") or [])[1:],
              "LINKED": rec is not None and bool(signs) and bool(rec.get("imageRightsURL")),
              "FLAGGED": (rec is not None and bool(signs)
                          and bool(kinds & {"attribution_disputed", "concordance_uncertain",
                                            "reading_unverified"}))}.get(verdict, False)
        if not ok:
            bad.append(f"unpublished: {name} ({rid}) is not as its row says ({verdict})")
    marked = {r[3] for r in LIST_DOUBTFUL if r[5] == "R740"}
    flagged = {rid for rid, fl in FLAGS.items() if any(_kind(f) == "attribution_disputed" for f in fl)}
    count = lambda xs: dict(sorted(collections.Counter(str(x) for x in xs).items()))  # noqa: E731
    return {"pages": pages, "pages_as_pinned": None if pages is None else all(pages.values()),
            "rows": len(LIST_DOUBTFUL), "with_record": sum(1 for r in LIST_DOUBTFUL if r[3]),
            "by_flag": count(r[5] for r in LIST_DOUBTFUL), "by_page": count(r[0] for r in LIST_DOUBTFUL),
            "marked_r740_as_flagged": marked == flagged, "problems": bad,
            "excluded": {"rows": len(LIST_EXCLUDED), "by_reason": count(r[2].split(" (")[0] for r in LIST_EXCLUDED),
                         "by_verdict": count(r[5] for r in LIST_EXCLUDED)},
            "unpublished": {"rows": len(LIST_UNPUBLISHED), "by_verdict": count(r[4] for r in LIST_UNPUBLISHED)},
            "younger_citations": count(r[5] for r in YOUNGER_CITATIONS),
            "other_rows": len(LIST_OTHER)}


def _jsonable(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


def log_text(rows: list) -> str:
    """R710's change-log serialisation."""
    return "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
        "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in rows)


# ---------------------------------------------------------------------------- main

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    w("=" * 78)
    w("R740 -- YOUNGER'S LATER TEXT AND THE PRINTED EDITIONS: STEP G9, AS DATA (post hoc)")
    w("=" * 78)
    w()
    w("DECISIONS  the user's decisions of 2026-11-25, and what the lead added:")
    for k, v in DECISIONS.items():
        w(f"  {k}: {v}")
    r710 = _load_mod("r710_for_r740", "analysis/r710_current_corpus.py")
    r731, r732, r735, r738 = r710.r731, r710.r732, r710.r735, r710.r738
    _, layer, log, *_ = r710.build()
    pre, pre_log = r710.build(with_r740=False)[1:3]                 # R738's layer
    undo, pre_undo = r735.h_undo(log.rows), r735.h_undo(pre_log.rows)
    layer_json = json.dumps(layer, ensure_ascii=False, indent=0) + "\n"           # R710's serialisation
    committed = CURRENT.exists() and CURRENT.read_text(encoding="utf-8") == layer_json
    layer_sha = hashlib.sha256(layer_json.encode("utf-8")).hexdigest()
    pre_sha = hashlib.sha256((json.dumps(pre, ensure_ascii=False, indent=0) + "\n").encode("utf-8")).hexdigest()
    pre_log_sha = hashlib.sha256(log_text(pre_log.rows).encode("utf-8")).hexdigest()
    if (pre_sha, pre_log_sha) != (PRE_R740_SHA256, PRE_R740_LOG_SHA256):
        raise SystemExit("R710's build(with_r740=False) is not R738's layer and change log")
    rows_g9 = [r for r in log.rows if r[1] == "G9"]
    w()
    w(f"STEP G9  {len(TEXT)} records, {len(rows_g9)} rows:")
    for rid, _, kind, locus, before, after, _ in rows_g9:
        w(f"  {rid:<8} {kind:<42} {locus:<34} '{show([before]).replace(NL, '/')}' -> "
          f"'{show([after]).replace(NL, '/')}'")
    edit = g9_edit(pre, layer, pre_undo, undo)
    for rid, e in edit["edits"].items():
        w(f"         {rid:<8} fields that move: {', '.join(f for f, x in e['fields'].items() if x['moves'])}; that "
          f"stay: {', '.join(e['fields_that_stay']) or 'none'}; tokens {e['lengths'][0]} -> {e['lengths'][1]}")
    w(f"         against R738's layer the text moves in {', '.join(edit['records_whose_text_moves'])} alone, each "
      f"field as its edits and fragments give it (step H's marks set aside): {edit['holds']}")
    if not edit["holds"]:
        raise SystemExit("step G9 moves something its table does not name")
    hr = step_h(pre_log.rows, log.rows, pre_log.held, log.held, r732.EDGE_REF, r738)
    w(f"STEP H   R732's rule, unchanged: rows {hr['r738_rows']} -> {hr['r740_rows']}; gone "
      + (", ".join(f"{g[0]} {g[1]} {g[3]}" for g in hr["gone"]) or "none") + "; added "
      + (", ".join(f"{g[0]} {g[1]} {g[3]}" for g in hr["added"]) or "none")
      + f"; changed {len(hr['changed'])}; edge marks {len(hr['edge'])} (as recorded: {hr['edge_as_recorded']}); "
      f"inner losses as recorded: {hr['inner_losses_as_recorded']}; withheld marks {hr['withheld'][0]} -> "
      f"{hr['withheld'][1]} (the same marks: {hr['withheld_equal']})")
    if (not hr["as_recorded"] or not hr["edge_as_recorded"] or not hr["inner_losses_as_recorded"]
            or not hr["withheld_equal"] or (hr["r738_rows"], hr["r740_rows"]) != H_ROWS
            or hr["withheld"][1] != H_WITHHELD):
        raise SystemExit(f"step H is not as recorded: {hr}")
    plus_pre, plus = r738.lost_element_tokens(pre), r738.lost_element_tokens(layer)
    w(f"LOST ELEMENTS tokens with '+[ ]': {len(plus_pre)} -> {len(plus)}; the same tokens: {plus_pre == plus}")
    if (len(plus_pre), len(plus)) != LOST_ELEMENT_TOKENS or plus_pre != plus:
        raise SystemExit("the tokens with '+[ ]' are not as recorded")
    w()
    ls_pre, ls = r735.lost_sign_census(pre), r735.lost_sign_census(layer)
    w(f"LOST SIGNS tokens with a [?] outside a complex sign: {ls_pre['tokens']} in {ls_pre['records']} records -> "
      f"{ls['tokens']} in {ls['records']} ({ls_pre['by_position']} -> {ls['by_position']}); uncounted gaps keep their "
      f"[?] and carry the flag: {ls['uncounted_gaps_hold']}; moves: {ls_pre != ls}")
    if not ls["uncounted_gaps_hold"]:
        raise SystemExit("an uncounted gap is not as recorded")
    gs_pre, gs = r735.glyph_string_census(pre), r735.glyph_string_census(layer)
    gs_moves = r735.glyph_string_moves(gs_pre, gs)
    w(f"GLYPH STRINGS parsedInscription equal to the concatenated glyph tokens / differs / empty: {gs_pre['equal']} / "
      f"{gs_pre['differs']} / {gs_pre['empty']} -> {gs['equal']} / {gs['differs']} / {gs['empty']}; "
      + "; ".join(f"{k.replace('_', ' ')}: {', '.join(v) or 'none'}" for k, v in gs_moves.items()))
    wc = r735.word_census(pre, layer)
    for name, label in (("standard", "standard damage filter (R687/R692/R698)"), ("r705", "R705's lexicon")):
        c = wc[name]
        w(f"WORDS    {label}: {c['types'][0]} types / {c['tokens'][0]} tokens -> {c['types'][1]} / {c['tokens'][1]}; "
          f"types lost: {', '.join(c['types_lost']) or 'none'}; gained: {', '.join(c['types_gained']) or 'none'}; "
          f"tokens moved: " + (", ".join(f"{t} {a} -> {b}" for t, (a, b) in c["tokens_moved"].items()) or "none"))
    res = r735.translated_words_residue(base, layer, undo, r731)
    res_pre = r735.translated_words_residue(base, pre, pre_undo, r731)
    out_of_step = sorted(rid for rid, rec in layer.items() if not in_step(rec))
    w(f"TRANSLATEDWORDS records out of step: {len(out_of_step)}; R735's residue, stale in place: "
      f"{res_pre['stale_in_place']} -> {res['stale_in_place']}; the same census as on R738's layer: {res == res_pre}")
    if out_of_step:
        raise SystemExit("a record's token lists are out of step")
    w()
    ann_pre, ann = r735.annotation_counts(pre), r735.annotation_counts(layer)
    moves = annotation_moves(pre, layer)
    w(f"OPEN VARIANTS (R740: {sum(len(v) for v in OPEN_VARIANTS.values())} in {len(OPEN_VARIANTS)} records; not "
      f"applied):")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            lay = (f"; layer entry: step {v['layer']['step']}, {' '.join(v['layer']['reading'])}" if "layer" in v
                   else "")
            w(f"  {rid:<8} {v['locus']} ({v['status']}){lay}")
    w("RESOLVED (step G9 settles them): " + "; ".join(f"{rid} {e['match']['locus']} ({e['match']['source_prefix']} "
                                                      f"{e['decision']})" for rid, es in RESOLVED_VARIANTS.items()
                                                     for e in es))
    w("NOTES ON VARIANTS: " + "; ".join(f"{u['record']} {u['match']['locus']}" for u in LAYER_UPDATES))
    w("FLAGS REPLACED: " + "; ".join(f"{rid} {_kind(a)}" for rid, reps in FLAGS_REPLACED.items() for a, _ in reps))
    w("FLAGS: " + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(
        _kind(f) for fl in FLAGS.values() for f in fl).items())) + f" ({sum(len(v) for v in FLAGS.values())} on "
      f"{len(FLAGS)} records)")
    w(f"LAYER    open variants {ann_pre['open_variants']} in {ann_pre['open_variant_records']} records -> "
      f"{ann['open_variants']} in {ann['open_variant_records']}; resolved {ann_pre['resolved_variants']} -> "
      f"{ann['resolved_variants']} (in {ann['resolved_variant_records']} records); flags {ann_pre['flags']} on "
      f"{ann_pre['flag_records']} records -> {ann['flags']} on {ann['flag_records']}; corrections "
      f"{len(pre_log.rows)} in {len(pre_log.by_rec)} records -> {len(log.rows)} in {len(log.by_rec)}")
    w(f"         the annotations move in {len(moves['records'])} records, those that R740's tables name, each as its "
      f"table says: {moves['holds']}")
    if not moves["holds"]:
        raise SystemExit(f"the annotations do not move as R740's tables say: {moves}")
    w(f"         R710's build sha256 {layer_sha[:16]}... (R738's layer {pre_sha[:16]}..., change log "
      f"{pre_log_sha[:16]}...); the committed layer is this build: {committed}")
    w()
    cen = r739_census(pre, layer)
    w(f"R739'S CENSUS  on the new layer, from R739's tables: {len(cen['moves'])} places move, each from the outcome "
      f"R739 recorded, with a check that holds on the new layer and fails on R738's: {not cen['problems']}")
    for m in cen["moves"]:
        w(f"  {m['page']:<9} {m['entry']:<12} {(m['kind'] or '(added)'):<40} {m['before']} -> {m['after']}")
    w(f"         every other check of R739's tables holds on the new layer: {not cen['unmoved_checks_failing']}; "
      f"places by outcome as R739's report: {cen['before_as_r739_report']}")
    for t in ("changes", "added"):
        w(f"         {t}: " + ", ".join(f"{k} {v}" for k, v in cen["places_by_outcome"][t]["before"].items()) + " -> "
          + ", ".join(f"{k} {v}" for k, v in cen["places_by_outcome"][t]["after"].items()))
    w(f"         candidates left: {', '.join(cen['candidates_left']) or 'none'}")
    if not cen["holds"]:
        raise SystemExit(f"R739's census on the new layer is not as recorded: {cen}")
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    fb = final_build(base, pre, layer, pre_undo, undo, r710, r738)
    if fb is None:
        fb = prev.get("final_build")
        w("FINAL BUILD  PR #14's final build is not on this machine: the recorded values stand")
    elif (fb["unexplained"] or fb["unexplained_on_r738_layer"] or fb["differs"][0] != FINAL_BUILD_DIFFERS[0]
          or fb["differ_on_r738_layer_only"]
          or fb["differs"][1] != FINAL_BUILD_DIFFERS[1]
          or fb["differ_on_the_new_layer_only"] != FINAL_BUILD_NEWLY_DIFFERING):
        raise SystemExit(f"the layer against PR #14's final build is not as recorded: {fb}")
    if fb:
        w(f"FINAL BUILD  {fb['head']} (sha256 {fb['sha256'][:16]}...): the layer's text differs from it in "
          f"{fb['differs'][0]} records on R738's layer and in {fb['differs'][1]} on the new one; newly differing: "
          f"{', '.join(fb['differ_on_the_new_layer_only']) or 'none'}; unexplained: "
          f"{', '.join(fb['unexplained']) or 'none'}; G9's records' fields that differ: "
          + "; ".join(f"{rid} {', '.join(v['r738']) or 'none'} -> {', '.join(v['r740']) or 'none'}"
                      for rid, v in fb["g9_records"].items()))
    lc = list_census(layer)
    if lc["pages"] is None:
        w("LIST     the page images of Del Freo and Zurbach's list are not on this machine: their pins are not checked")
    elif not lc["pages_as_pinned"]:
        raise SystemExit(f"the page images of the list are not the pinned files: {lc['pages']}")
    else:
        w(f"LIST     the {len(lc['pages'])} page images of Del Freo and Zurbach's list are the pinned files")
    w(f"         doubtful documents {lc['rows']} ({lc['with_record']} with a record): by flag "
      + ", ".join(f"{k} {v}" for k, v in lc["by_flag"].items())
      + f"; the rows marked R740 are FLAGS' attribution_disputed records: {lc['marked_r740_as_flagged']}")
    w(f"         excluded documents {lc['excluded']['rows']}: "
      + ", ".join(f"{k} {v}" for k, v in lc["excluded"]["by_reason"].items()) + "; against the layer: "
      + ", ".join(f"{k} {v}" for k, v in lc["excluded"]["by_verdict"].items()))
    w(f"         unpublished documents {lc['unpublished']['rows']}: "
      + ", ".join(f"{k} {v}" for k, v in lc["unpublished"]["by_verdict"].items()))
    w(f"         every row of the three tables is as the layer has it: {not lc['problems']}")
    w("         Younger's citations of the list: " + ", ".join(f"{k} {v}" for k, v in lc["younger_citations"].items())
      + f"; other rows and notes cited: {lc['other_rows']}")
    if lc["problems"] or not lc["marked_r740_as_flagged"]:
        raise SystemExit(f"the list's documents are not as the layer holds them: {lc['problems']}")
    w()
    for k, note in NOTES.items():
        w(f"NOTE {k}: {note['note']}")
    result = {"round": "r740", "post_hoc": True,
              "decisions": DECISIONS,
              "decided": "the user, 2026-11-25; the lead's additions are named in DECISIONS",
              "text": TEXT, "open_variants": OPEN_VARIANTS, "resolved_variants": RESOLVED_VARIANTS,
              "layer_updates": LAYER_UPDATES, "note_checks_superseded": NOTE_CHECKS_SUPERSEDED,
              "resolution_updates": RESOLUTION_UPDATES, "flags_replaced": FLAGS_REPLACED, "flags": FLAGS,
              "census_moves": CENSUS_MOVES, "notes": NOTES,
              "list_pages": LIST_PAGES, "list_doubtful": LIST_DOUBTFUL, "list_excluded": LIST_EXCLUDED,
              "list_unpublished": LIST_UNPUBLISHED, "younger_citations": YOUNGER_CITATIONS,
              "list_other": LIST_OTHER,
              "g9_rows": [list(r) for r in rows_g9],
              "g9_records": {rid: {f: layer[rid].get(f) for f in TEXT_FIELDS} for rid in sorted(TEXT)},
              "g9_edit": edit, "step_h": hr,
              "lost_element_tokens": {"r738": len(plus_pre), "r740": len(plus)},
              "lost_signs": {"r738": ls_pre, "r740": ls},
              "glyph_strings": {"r738": gs_pre, "r740": gs, "moves": gs_moves},
              "word_census": wc,
              "translated_words": {"r738": res_pre, "r740": res},
              "annotations": {"r738": ann_pre, "r740": ann, "moves": moves},
              "corrections": {"r738": [len(pre_log.rows), len(pre_log.by_rec)],
                              "r740": [len(log.rows), len(log.by_rec)]},
              "r739_census": cen, "final_build": fb,
              "list": {k: v for k, v in lc.items() if k not in ("pages", "pages_as_pinned")},
              "layer": {"sha256": layer_sha, "committed": committed, "r738_sha256": pre_sha,
                        "r738_changelog_sha256": pre_log_sha, **ann},
              "input_hashes": {"baseline": text_sha(BASELINE),
                               "r740_module": text_sha(ROOT / "analysis" / "r740_younger_later_text_errata.py")}}
    result = _jsonable(result)                                            # tuples as lists, as the report stores them
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
