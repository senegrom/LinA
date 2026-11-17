"""
R737 -- R736'S FINDS AND THE CURRENT CORPUS: STEP G7, AS DATA (post hoc)
========================================================================

Why. R736's census of Younger's bullets changed no data and left six places to the user: two readings that Younger
changed after the site copied his commentary (IO Za 2 .2, PE Zb 7 .b), five lost elements of complex signs that the
layer neither wrote nor recorded (CR Zg 3, KH 8 .3, MA 6 a.1, c.1 and c.2), SY Za 3's run of signs, and four lone
bullets at the edge of a text that may be unread signs (PSI Za 2, KN 49, SY Za 11, SY Za 12). The user decided all
six on 2026-11-15, each as it was recommended when R736's results were reported to the user (the recommendations
stand in no committed text; DECISIONS records what was decided). This module records the outcome as data. R710's
build applies it behind build(with_r737): it forks a fifth time, after step G6 (a copy runs R735's tail exactly as
before, which gives the inherited annotations), then runs step G7, R732's step H unchanged and R737's annotation
pass.

What is recorded.
  TEXT (step G7, after G6 and before H), one record in R732's to R735's format.
    R737-01  IO Za 2 .2: the last word reads I-DA-[?]. GORILA V 19 reads DA as the second sign, and so does Younger
             in the last state of his page (DA underlined, with one unread sign after it), where his page of 2019,
             which the site copied, had two unread signs. Both editions now give I, DA and a third sign position
             (R735-13). The token takes DA in its glyph and its transliteration, and both glyph strings take it before
             the site's mark of the illegible sign; the gloss stays. It settles R731's open variant.
  OPEN_VARIANTS (sources 'R737:'), not applied.
    R737-02  PE Zb 7 .b: Younger's later reading, JA-WA-VIR (100/102) and a bracketed bullet, against JA-WA-PI 1 in
             his page of 2019 and in the record. He does not say which sign replaces which, and the edition he cites
             (Hallager 2008, 359) is not held.
    R737-04  CR Zg 3: Younger's 'VINum+[bullet]/FIC' ("doubtful signs") against the record's three sign tokens, of
             which the third, VIN+RA, is in no source held.
  FLAGS (notes on a record).
    R737-03  KH 8 .3, MA 6 a.1, c.1 and c.2 (lost_element_not_in_label): the token is a complex sign with a lost
             element in both editions, but its label is the site's name of the plain sign (VIR+[?], HIDE+[?]) and its
             glyph's lacuna stands for a break as well. No token form is changed.
    R737-04  CR Zg 3 (attribution_disputed): Del Freo and Zurbach 2011, 86 list the stone among the doubtful
             documents. The flag is not one of the six decisions: it records what the look at that page found.
    R737-06  PSI Za 2, KN 49, SY Za 11, SY Za 12 (divider_or_unread_sign): the divider renders a lone bullet of
             Younger's at the edge of the text, which may be a sign that he could not read.
  LAYER_UPDATES.
    R737-05  SY Za 3: a note on R732's open variant. Younger's own page prints the run with no space and no hyphen
             at the three joints that the site's copy left open, so the copy hid no spacing there. The variant stays
             open and no sign is written (ArchEph 2008 is not held).
  RESOLVED_VARIANTS: R731's IO Za 2 variant (GORILA's DA against Younger's illegible sign), which step G7 settles.
  NOTE_CHECKS_SUPERSEDED: R735's note on that variant checks the token I-[?]-[?], which step G7 rewrites.
  NOTES (R737-07): the decisions, the reading, the lost elements, the lone bullets, how Younger's later pages are
    used, leads that stay open, step H, and what R737 supersedes.
  Step H: R732's, unchanged. No row moves: 607 rows, 11 edge marks, 111 withheld marks.
Census (main()): step G7's row; step H on R735's layer and on R737's; the edit against R735's layer (the token, its
  glyph, the two strings, and nothing else); the lost-sign tokens; the glyph-string census; the word census;
  translatedWords; the annotations; R736's census run again on both layers (on R735's layer it must reproduce R736's
  committed rows; on the new layer the five candidates and IO Za 2's group must take R737's reasons and no candidate
  may be left; LINA_YOUNGER_COMMENTARY); and the records whose text differs from PR #14's final build
  (LINA_PR14_FINAL_BUILD), which must be those of R735's layer. main() reads build() and build(with_r737=False)
  (R735's layer). The report records this module's text sha256 (input_hashes), so that its test fails when the report
  is older than the tables.

Claim ceiling. Errata of the digital transcription against its printed editions and its own fields, and bookkeeping
of open variants and flags, on the user's decisions of 2026-11-15. No reading, value, name or affiliation beyond the
listed, individually sourced correction. GORILA (© École française d'Athènes) is cited by page; no image is committed.
Younger's pages are cited from the Wayback Machine's captures (local inputs, not committed). Post hoc: nothing here
was pre-registered.
Usage: r737_younger_census_errata.py (the site's copy of Younger's commentary is read from LINA_YOUNGER_COMMENTARY
and PR #14's final build from LINA_PR14_FINAL_BUILD; each is used when it is present as pinned, and the recorded
values stand where it is absent). Standard library only; deterministic.
"""
from __future__ import annotations

import collections
import copy
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
OUT_DIR = ROOT / "reports" / "r737"
OUT_JSON = OUT_DIR / "younger_census_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r737_younger_census_errata_results.txt"
R736_REPORT = ROOT / "reports" / "r736" / "younger_bullets_census.json"
PRE_R737_SHA256 = "34cde29883b2af4f063eb5d15bcbbc86d068b679118332a19df74c5057e72d5c"     # R735's layer
LISTS = ("words", "transliteratedWords", "translatedWords")
WT = ("words", "transliteratedWords")
TL = ("transliteratedWords",)
TLTR = ("transliteratedWords", "translatedWords")
STRINGS = ("parsedInscription", "transcription")
TEXT_FIELDS = LISTS + STRINGS
NL = "\n"
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
BULLET = "•"
G7_CHANGES = ("R737-01",)
EARLIER_STEPS = {"A", "B", "B2", "C", "E", "F", "G", "G2", "T", "G3", "G4", "G5", "G6"}
# the user's decisions of 2026-11-15 on the six places R736 left open (each as recommended when R736 was reported)
DECISIONS = {
    "IO Za 2 .2": "write I-DA-[?]: both editions now give I, DA and a third sign position (R737-01)",
    "PE Zb 7 .b": "Younger's later reading is an open variant; no change of the text without Hallager 2008 (R737-02)",
    "KH 8 .3, MA 6 a.1, c.1, c.2": "a note on the four tokens, not a new token form (R737-03)",
    "CR Zg 3": "an open variant, after a look at GORILA V and at Del Freo and Zurbach 2011, 86 (R737-04)",
    "SY Za 3": "R732's open variant stays, with what Younger's own page shows; the signs are not written until "
               "ArchEph 2008 is at hand (R737-05)",
    "four lone bullets": "one note, no change of the text: PSI Za 2, KN 49, SY Za 11, SY Za 12 (R737-06)",
}


def show(tokens: list) -> str:
    return " ".join(tokens).replace(DIVIDER, "DIVIDER")


# ---------------------------------------------------------------------------- step G7: the text correction
# R732's to R735's format: record -> changes: the R737 change ids; after_steps: the correction classes earlier steps
# logged for it (M aside), checked when G7 runs; edits: [(kind, fields, index, [before tuples], [after tuples])], one
# tuple entry per field, run in order, each index the one the lists have when the edit runs; strings: {field: [(old
# fragment, new fragment[, kind])]}; string_kind: the log kind of the string rows whose fragment names none; ref: the
# sources, short; evidence: what they show.
I = "\U0001061A"      # LINEAR A SIGN AB028  # noqa: E741
DA = "\U00010600"     # LINEAR A SIGN AB001

TEXT = {
    "IOZa2": {
        "changes": ["R737-01"], "after_steps": ["A", "G2", "G6"],
        "edits": [
            ("sign_as_both_editions", WT, 15,
             [(I + LACUNA, "I-[?]-[?]")],
             [(I + DA + LACUNA, "I-DA-[?]")]),
        ],
        "strings": {
            "parsedInscription": [(I + LACUNA + DIVIDER + LACUNA, I + DA + LACUNA + DIVIDER + LACUNA)],
            "transcription": [(I + LACUNA + DIVIDER + LACUNA, I + DA + LACUNA + DIVIDER + LACUNA)],
        },
        "string_kind": "sign_as_both_editions",
        "ref": "GORILA V 19 (the copy by faces 'c.2 DA-[' and the continuous copy '... TE U TI NU · I DA-[': DA with "
               "no dot under it, a hyphen and a break; read on the page in R737); GORILA V 188 ('28-01-[' at IO Za "
               "2b-c.2, unstarred: three sign positions by V 137 item 2; R735 TEXT['IOZa2']); Younger IO Za 2 in the "
               "last state of his page (the Wayback Machine's capture of 2023-11-03: '.2: SI-RU-TE • "
               "TA-NA-RA-TE-U-TI-NU • I-DA-•[', DA underlined; the commentary keeps 'for the second sign, GORILA "
               "reads DA, but it could be something else') against his page of 2019, which the site copied "
               "('I-•-•['); R736's census (REVISION_NOTES['IO Za 2']); R731's open variant on token 15; the user's "
               "decision of 2026-11-15",
        "evidence": "R735-13 wrote the token I-[?]-[?] on the site's copy of Younger, with GORILA's DA as R731's "
                    "open variant: Younger then read two unread signs after I. In the last state of his page he "
                    "prints DA as the second sign, doubtful (underlined), and one unread sign after it, so both "
                    "editions now read I and DA and place a third sign position (GORILA's hyphen into the break, "
                    "which its index counts as a sign; Younger's unread sign). The token takes DA in its "
                    "transliteration and in its glyph (I DA LACUNA; a reading both editions print goes into the "
                    "glyph, as in R732-01), and its closing [?] stays R735-13's. Both glyph strings take DA before "
                    "the site's mark of one illegible sign (I LACUNA DIVIDER LACUNA becomes I DA LACUNA DIVIDER "
                    "LACUNA; the fragment occurs once in each, checked): they read I, DA and one illegible sign in "
                    "the site's notation, which decision Q2 A of 2026-10-21 keeps. The mark changes what it stands "
                    "for: step A and R735 read it as the second sign, and R735-13's third position had no mark in "
                    "the strings (as the final [?] of SY Za 1, ARKH 4a and ZA 6a has only the strings' closing "
                    "lacuna); now the second sign is read and the mark stands for the third, as R732-12 completes "
                    "the site's lost-sign notation where the layer reads a lost sign. translatedWords keeps the "
                    "site's gloss of the token, 'I' (a relabelled token keeps the site's gloss, R731 step T); the "
                    "site's gloss of the complete word I-DA, 'Mt Ida' (PK Za 18, ZA 24a), is not taken for a word "
                    "that goes on. Step H writes no row on the token before or after (it ends with [?]). The layer "
                    "does not mark Younger's doubt, as it marks no underdotted sign. R731's variant is settled "
                    "(RESOLVED_VARIANTS)."},
}

OPEN_VARIANTS = {
    "PEZb7": [
        {"locus": "line .b (tokens 2-3)", "baseline": "JA-WA-PI | 1",
         "alternative": "JA-WA-VIR (100/102) [•] (Younger's page in its last state): three signs, the third "
                        "A 100/102, and a bracketed bullet, where his page of 2019 and the record have JA-WA-PI "
                        "and the numeral 1",
         "status": "OPEN_EDITION",
         "source": "R737: Younger PE Zb 7 in the last state of his page (the Wayback Machine's capture of "
                   "2023-11-03: '.a: ]-A', '.b: JA-WA-VIR (100/102) [•]'; 'line b, last sign is a tall vertical "
                   "stroke, perhaps too tall to be a number; a small arc at its base might refer to sign *60, RA?'; "
                   "and still 'the PI looks similar to those on PK Za 8b and 10') against his page of 2019, which "
                   "the site copied (']-A', 'JA-WA-PI 1'; 'the number 1 is a tall vertical stroke, perhaps too tall "
                   "to be a number'), and every field of the record. Younger does not say which sign of 2019 each "
                   "sign of the later text replaces: by position VIR stands for PI and the bracketed bullet for the "
                   "numeral, but the remark's 'last sign', the tall stroke, may be either, and the remark still "
                   "speaks of the PI. Hallager 2008, 359, the edition he cites, is not held; not in GORILA (V 129's "
                   "concordance has no Petras); R736's census (REVISION_NOTES['PE Zb 7']); the user's decision of "
                   "2026-11-15 (an open variant; the text does not change without the edition)"},
    ],
    "CRZg3": [
        {"locus": "token 0 (with tokens 1-4, the record's alternatives)",
         "baseline": "VIN ≈ NI ≈ VIN+RA (three sign tokens with the site's '≈' between them; token 0's glyph is "
                     "VIN LACUNA)",
         "alternative": "VINum+[•]/FIC (Younger): a wine sign with a lost or unread element in ligature, or the fig "
                        "sign; two alternatives, both 'doubtful signs'",
         "status": "OPEN_EDITION",
         "source": "R737: Younger CR Zg 3 ('(?) (Hermitage 511; CMS XI, no. 311: burnt amydaloid sealstone)', "
                   "'VINum+[•]/FIC' with VINum and FIC underlined, 'JGY: doubtful signs'; the last state of his page "
                   "adds 'Del Freo & Zurbach 2011, p. 86'), the only transcription held. Not in GORILA (V 128's "
                   "concordance: Crete (?) has one Zf). Del Freo and Zurbach 2011, 86 (BCH 135, the list of "
                   "documents and their first editions; read on Persée's page image in R737) list 'CR (?) Zg 3' "
                   "among the doubtful documents, with CMS XI (1988) no. 311 as its first edition, and print no "
                   "reading; CMS XI is not held. The record's transliteration writes no lost element (token 0 is "
                   "VIN; its glyph's lacuna renders Younger's '+[•]', and step H marks no logogram), and its third "
                   "alternative, VIN+RA (U+106FF, as at ZA 6b and ZA 15b), is in no source held. R736's census (a "
                   "candidate); the user's decision of 2026-11-15 (an open variant)"},
    ],
}

# inherited variants that step G7 settles (R734's format; matched by their locus and source prefix)
RESOLVED_VARIANTS = {
    "IOZa2": [
        {
            "match": {"locus": "line .2 (token 15)", "source_prefix": "R731:"},
            "decision": "R731-IOZa2",
            "rows": [
                ["G7", "sign_as_both_editions", "words, transliteratedWords token 15", "I-[?]-[?]", "I-DA-[?]"],
            ],
            "reading": ["I-DA-[?]"],
            "glosses": ["I"],
            "reads": "alternative",
            "ref": "R737-01: Younger's page in its last state (capture of 2023-11-03) reads the second sign as DA "
                   "(underlined: doubtful), the sign that GORILA V 19 prints with no dot, so R731's open variant "
                   "(GORILA's DA against Younger's illegible sign) is settled; the token keeps the third sign "
                   "position that R735-13 wrote, and the site's gloss 'I'. R735's note above describes the layer "
                   "before R737",
        },
    ],
}
RESOLUTION_UPDATES: dict = {}

# notes on inherited variants (R735's format): the variant is matched by its locus and source prefix and must be
# open exactly once without a note; 'check' names tokens the note relies on
LAYER_UPDATES = [
    {"record": "SYZa3",
     "match": {"locus": "between tokens 1 and 2 (the glyph strings' SI LACUNA TE LACUNA SI)", "source_prefix": "R732:"},
     "check": {1: "SE-KA-NA-SI[", 2: "SI-RU-TE"},
     "note": "R737: Younger's own page, in the Wayback Machine's captures of 2019-04-16 and 2023-11-03, prints the "
             "run as ']•-•-•SE-KA-NA-SI[•]TE[' with no space and no hyphen at its three joints (after the third "
             "bullet, before the bracketed bullet and after it), so the site's copy hid no spacing there (R736's "
             "census). As he sets no hyphen there either, his text does not say whether they are one group, which "
             "stays open. The fragment's edition, ArchEph 2008, 198-9 and 205-7, is not held: the variant stays "
             "and no sign is written (the user's decision of 2026-11-15)"},
]
# notes of earlier rounds whose token check step G7 makes fail, because R737 resolves their variant: the record, the
# locus of the variant, the round of the note, the note's check as that round wrote it, and the tokens that stand
# there now. Each must fail on the new layer in exactly that check, and no other note's check may fail.
NOTE_CHECKS_SUPERSEDED = [
    {"record": "IOZa2", "locus": "line .2 (token 15)", "round": "R735", "check": {15: "I-[?]-[?]"},
     "now": {15: "I-DA-[?]"}},
]

_NOT_CHANGED = "No token form is changed (R736's candidate; the user's decision of 2026-11-15)"
_BULLET = ("Younger writes a divider so, and also a sign that he could not read (KN Wb 51 'a: •', MI 2 '.1 PU-•['); "
           "at the edge of a text, with no group on one side of it, his text does not say which, and he is the only "
           "edition held")
FLAGS = {
    "KH8": ["lost_element_not_in_label: token 19 (line .3), VIR+[?], is a complex sign with a lost element. GORILA "
            "III 33 prints A 100/102 with a bracketed dot in ligature and a break after it, in both copies, and "
            "its apparatus has '.3 Signe en ligature avec' the sign 'non identifiable'; GORILA V files the sign as "
            "A 567, 100/102+[·] (p. XXV; at KH 8.3 by R730's census of GORILA V's printed attestations); Younger "
            "prints 'VIR+[•]['. The label is the site's name of A 100/102 wherever the sign stands (17 tokens "
            "VIR+[?] standing alone whose glyph has no lacuna), and the lacuna that closes the glyph stands for a "
            "break as well (HT 68 .1, Younger 'VIR['), so neither field tells the lost element apart. "
            + _NOT_CHANGED],
    "MA6a": ["lost_element_not_in_label: token 0 (line .1), HIDE+[?], is a complex sign with a lost element. GORILA "
             "I 275 draws two short strokes on top of AB 180 in both copies; GORILA V files the sign as A 599, "
             "180+[·] with 180 underdotted (p. XXV; at MA 6a by R730's census of GORILA V's printed attestations); "
             "Younger prints ']*180+[•]'. The label is the site's name of AB 180 wherever the sign stands (MA 6b "
             "and MA 6d, where both editions print the plain sign), and the lacuna that closes the glyph stands "
             "for a break as well, so neither field tells the lost element apart. " + _NOT_CHANGED],
    "MA6c": ["lost_element_not_in_label: tokens 3 (line .1) and 6 (line .2), HIDE+[?], are a complex sign with a "
             "lost element. GORILA I 277 prints AB 180 with an empty bracket in ligature at both places, in both "
             "copies; GORILA V files the sign as A 599, 180+[·] with 180 underdotted (p. XXV; at MA 6c.1 and c.2 "
             "by R730's census of GORILA V's printed attestations); Younger prints '*180+[•]' and ']*180+[•]'. The "
             "label is the site's name of AB 180 wherever the sign stands (MA 6b and MA 6d, where both editions "
             "print the plain sign), and the lacuna that closes the glyph stands for a break as well, so neither "
             "field tells the lost element apart. " + _NOT_CHANGED],
    "CRZg3": ["attribution_disputed: Del Freo and Zurbach 2011, 86 (BCH 135) list 'CR (?) Zg 3' among the doubtful "
              "documents ('documents douteux'), with CMS XI (1988) no. 311 as its first edition; Younger heads the "
              "entry 'CR Zg 3 (?)' and calls its signs doubtful. Not in GORILA (V 128); CMS XI is not held"],
    "PSIZa2": ["divider_or_unread_sign: token 0, a divider, renders Younger's lone bullet before the break ('•[', "
               "the whole text). " + _BULLET + " (Floyd 1995, Kadmos 34, 39-48, which he cites for the two pithoi "
               "from Pseira, is not held; not in GORILA: V 129's concordance has no Pseira). Younger's entry is a "
               "pithos rim fragment from Pseira (PS 4163; PSE Zb 2 in the last state of his page); the record's "
               "fields site and support (Psykhro, 'Stone vessel') are lineara.xyz's. The token is not changed "
               "(R736's census; the user's decision of 2026-11-15)"],
    "KN49": ["divider_or_unread_sign: token 0, a divider, renders Younger's lone bullet after the break (']• L[' in "
             "his page of 2019, where the entry is KN Wa 40; a table row '.1 ]•' with 'L[' in its last state, where "
             "it is KN 49). " + _BULLET + " (Macdonald and Schoep 1992 and Schoep 2007a, which he cites, are not "
             "held). The token is not changed (R736's census; the user's decision of 2026-11-15)"],
    "SYZa11": ["divider_or_unread_sign: token 0, a divider, renders Younger's lone bullet at the start of the text "
               "('• RO-QA[', RO and QA underlined). " + _BULLET + " (ArchEph 2008, 199 and 214-15, is not held; not "
               "in GORILA: V 129's concordance has three documents from Symi). The token is not changed (R736's "
               "census; the user's decision of 2026-11-15)"],
    "SYZa12": ["divider_or_unread_sign: token 0, a divider, renders Younger's first bullet, which follows the "
               "opening break and is underlined (']• A-•['; R735 wrote the second bullet, A-[?]). " + _BULLET +
               " (ArchEph 2008, 199 and 215-16, is not held; not in GORILA: V 129). The site's drawing has a "
               "slanted stroke there (R735 NOTES['records hygiene (R735)']). The token is not changed (R736's "
               "census; the user's decision of 2026-11-15)"],
}

NOTES = {
    "R736's finds (R737)": {
        "records": ["CRZg3", "IOZa2", "KH8", "KN49", "MA6a", "MA6c", "PEZb7", "PSIZa2", "SYZa11", "SYZa12", "SYZa3"],
        "note": "R736's census changed no data and left six places to the user, who decided all six on 2026-11-15, "
                "each as it was recommended when R736's results were reported to the user (DECISIONS; the "
                "recommendations stand in no committed text). One changes the text (IO Za 2 .2, step G7); two "
                "are open variants (PE Zb 7 .b, CR Zg 3); two are notes, written as flags (the lost elements at KH "
                "8 .3 and MA 6; the four lone bullets); one adds a note to an open variant that stays (SY Za 3). "
                "The flag attribution_disputed on CR Zg 3 is not one of the six: it records what the look at Del "
                "Freo and Zurbach 2011, 86, which the decision on CR Zg 3 asked for, found"},
    "IO Za 2 .2 (R737)": {
        "records": ["IOZa2"],
        "note": "since R737 the last word of line .2 reads I-DA-[?]: DA is GORILA V 19's reading and, since the "
                "last state of his page, Younger's (doubtful); the third sign position is R735-13's. The glyph "
                "token is I DA LACUNA, both glyph strings take DA before the site's mark of the illegible sign, "
                "and the gloss stays 'I'. R731's open variant is resolved. PR #14's final build follows the site's "
                "copy of Younger's page of 2019 and writes the second sign as lost: the layer now differs from it "
                "in that sign (a lead for upstream; the user's call)"},
    "lost elements of complex signs (R737)": {
        "records": ["CRZg3", "KH8", "MA6a", "MA6c"],
        "note": "the layer writes a lost element of a complex sign as '+[ ]' in thirteen tokens: in eleven the "
                "site's token has it (HT 34's E+[ ], HT 39's KU+[ ] and DU+[ ]), and at TY 3a R730's step G2 wrote "
                "it for the site's NE-KI and KI (NE+KI+[ ] and KI+[ ]: GORILA V's A 514 and A 544, Younger's '+[ "
                "]'). At KH 8 .3 and MA 6 a.1, c.1 and c.2 the evidence is of TY 3a's kind (a complex sign of "
                "GORILA V with a lost element, Younger's '+[•]'), but the site's token is its name of the plain "
                "sign, VIR+[?] and HIDE+[?], whose '[?]' is part of the name: the label does not show the lost "
                "element, and written as at TY 3a it would be VIR+[?]+[ ] and HIDE+[?]+[ ], a form the layer does "
                "not have. By the user's decision the tokens stay and a flag on each record says so; the "
                "decision was taken on a report to the user that did not name the precedent at TY 3a. At CR Zg 3 the "
                "record's VIN has the lacuna in its glyph only (step H marks no logogram), and Younger's "
                "'VINum+[•]/FIC' is the open variant. R736's five candidates are these"},
    "lone bullets at the edge of a text (R737)": {
        "records": ["KN49", "PSIZa2", "SYZa11", "SYZa12"],
        "note": "four dividers of the layer render a lone bullet of Younger's at the edge of a text for which he "
                "is the only edition held: before the break (PSI Za 2), after it (KN 49, SY Za 12) or at the start "
                "of the text (SY Za 11). A bullet is his divider and also his sign that could not be read, and "
                "with no group on one side of it his text does not decide. Each record carries the flag "
                "divider_or_unread_sign; no token changes. Where an edition or an earlier step gave a reason, the "
                "layer already holds such a bullet as an open variant (HT W 231 C, MI 2 .4, HT 28 b.6, KH 12 .2) "
                "or reads it as a sign (KN Wa 51)"},
    "Younger's later pages (R737)": {
        "records": ["IOZa2", "PEZb7"],
        "note": "the site copied Younger's commentary as it stood in 2019; his pages changed until 2023, and from "
                "2024-02-24 on the archive holds error pages (R736, part 2: the Wayback Machine's captures, local "
                "inputs). R737 uses "
                "the last state as Younger's reading: where it agrees with GORILA against the site's copy, the "
                "layer takes the reading both editions print (IO Za 2 .2); where it differs from his own page of "
                "2019 and no edition is held, the later reading is an open variant (PE Zb 7 .b). R736 compared "
                "the bullets of the two states, not the readings: what else Younger changed is not known"},
    "leads (R737)": {
        "records": ["IOZa2", "PEZb7", "PEZg6", "PKZa27", "PSIZa1", "PSIZa2"],
        "note": "recorded, not acted on. PSI Za 1 and PSI Za 2: Younger's entries are a pithos shoulder fragment "
                "and a pithos rim fragment from Pseira (PS 4370, PS 4163; Floyd 1995), which he renamed PSE Zb 1 "
                "and PSE Zb 2 in the last state of his page; the records, which carry the later names as second "
                "names, file both under Psykhro as stone vessels (site and support are metadata, step M's class). "
                "PE Zg 6: in Younger's last "
                "state the entry is PE 6, with a divider after each of its two words; the record has none (R736). "
                "PK Za 27: the entry that Younger added has two dividers that the record, which links its own "
                "edition, lacks (R736). Upstream: IO Za 2 .2 and PE Zb 7 .b bear on PR #14, which follows the "
                "site's copy of Younger's page of 2019; any step there is the user's call"},
    "step H (R737)": {
        "records": ["IOZa2"],
        "note": "R737 keeps R732's step H unchanged (R731's wide line with R732-04's edge marks). Step G7 moves no "
                "row: token 15 of IO Za 2 ends with [?] before and after, and its glyph's closing lacuna is that "
                "sign's. Step H writes 607 rows, 11 of them edge marks; 111 marks stay withheld; R732's "
                "INNER_LOSSES do not move"},
    "superseded (R737)": {
        "records": ["CRZg3", "IOZa2", "KH8", "MA6a", "MA6c"],
        "note": "R737's notes supersede earlier ones where it changes what they describe; the earlier modules stay "
                "pinned and unedited. R735's note on R731's IO Za 2 variant ('the alternative I-DA[ ... stays "
                "open') and R735 NOTES['lost signs (R735)']'s 'IO Za 2 .2 I-[?]-[?]' describe the layer before "
                "R737: the token is I-DA-[?] and the variant is resolved. R736's census describes R735's layer: "
                "its five candidates carry R737's variant and flags, and IO Za 2's group, written there, is "
                "Younger's reading of 2019. R735's errata module reads R710's build() and must not be re-run after "
                "R737: its census describes R735's layer, which its tests rebuild with build(with_r737=False)"},
}

# ---------------------------------------------------------------------------- step H, the build, R736's census
# step H's edge marks and inner losses, which step G7 does not move (R735's tables), and its row and mark counts
EDGE_ROWS_R737 = [("GO2r", 15), ("HT135b", 2), ("HT49a", 2), ("HT79+83", 12), ("IOZa11", 0), ("IOZa13", 0), ("KH7a", 0),
                  ("KH90", 2), ("KN22c", 2), ("PKZa9", 2), ("ZA4a", 6)]
INNER_LOSSES = [("KH94", 6), ("KNZc6", 7), ("KNZe44", 0), ("PE2", 5), ("PKZa12", 7), ("PKZa12", 9), ("PRZa1", 0)]
H_ROWS, H_WITHHELD = 607, 111
# R736's census on the new layer: the reasons of the rows that R737 moves, in R736's format (see its EXPLAINED), with
# two outcomes that R736 does not have: NOTE_ON_RECORD (a flag of the record holds the place, by the user's decision)
# and LATER_READING (the group is that of Younger's page of 2019, which the site copied; the layer writes the reading
# of his later page, which GORILA shares)
_FLAGGED = ("a lost element of a complex sign that the token's label cannot show (the site's name of the plain "
            "sign): the record's flag lost_element_not_in_label holds it (R737-03)")
CENSUS_REASONS = [
    {"page": "CRZg3", "unit": "VINum+[" + BULLET + "]", "code": "VARIANT",
     "why": "a lost element of the wine sign, or the fig sign: the layer keeps the record's three sign tokens and "
            "records Younger's reading as an open variant (R737-04)",
     "check": ("variant", "CRZg3", "token 0", "VINum+[" + BULLET + "]/FIC")},
    {"page": "KH8", "unit": "VIR+[" + BULLET + "][", "code": "NOTE_ON_RECORD", "why": _FLAGGED,
     "check": ("flag", "KH8", "lost_element_not_in_label: token 19")},
    {"page": "MA6", "label": "a", "unit": "*180+[" + BULLET + "]", "code": "NOTE_ON_RECORD", "why": _FLAGGED,
     "check": ("flag", "MA6a", "lost_element_not_in_label: token 0")},
    {"page": "MA6", "label": "c", "unit": "*180+[" + BULLET + "]", "code": "NOTE_ON_RECORD", "why": _FLAGGED,
     "check": ("flag", "MA6c", "lost_element_not_in_label: tokens 3 (line .1) and 6 (line .2)")},
    {"page": "IOZa2", "unit": "I-" + BULLET + "-" + BULLET + "[", "code": "LATER_READING",
     "why": "Younger's reading of 2019, which the site copied: the last state of his page reads I-DA and one unread "
            "sign, as GORILA V 19 reads DA, and the layer writes I-DA-[?] (R737-01)",
     "check": ("token", "IOZa2", "I-DA-[?]")},
]
# the rows of R736's census that move between R735's layer and the new one: (page, the row's label, outcome on
# R735's layer, outcome on the new layer)
CENSUS_MOVES = [("CRZg3", "", "CANDIDATE", "VARIANT"), ("IOZa2", "", "WRITTEN", "LATER_READING"),
                ("KH8", ".3", "CANDIDATE", "NOTE_ON_RECORD"), ("MA6", "a.1", "CANDIDATE", "NOTE_ON_RECORD"),
                ("MA6", "c.1", "CANDIDATE", "NOTE_ON_RECORD"), ("MA6", "c.2", "CANDIDATE", "NOTE_ON_RECORD")]
# IO Za 2 .2's last word as Younger's page prints it in its last state, in the form of the site's copy
LATER_UNIT = "I-DA-" + BULLET + "["
# the records whose text differs from PR #14's final build on R735's layer and on the new one (R735's census): 154
FINAL_BUILD_DIFFERS = 154

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _check_tables() -> None:
    for rid, spec in TEXT.items():
        if set(spec) - {"changes", "after_steps", "edits", "strings", "string_kind", "ref", "evidence"}:
            raise AssertionError(f"{rid}: a G7 entry has unknown keys")
        for kind, fields, i, before, after in spec["edits"]:
            if not before or fields not in (LISTS, WT, TL, TLTR):
                raise AssertionError(f"{rid}: an edit replaces nothing or does not name the field constants")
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
        if not all(c in G7_CHANGES for c in spec["changes"]):
            raise AssertionError(f"{rid}: an unknown change id, or one that is not step G7's")
        if not set(spec["after_steps"]) <= EARLIER_STEPS:
            raise AssertionError(f"{rid}: unknown earlier step")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            if (set(v) - {"layer"} != {"locus", "baseline", "alternative", "status", "source"}
                    or not v["source"].startswith("R737:")):
                raise AssertionError(f"{rid}: an open variant lacks a key, has an unknown one or no 'R737:' source")
            if "layer" in v and (set(v["layer"]) != {"step", "reading", "note"} or not isinstance(v["layer"]["reading"],
                                                                                               list)):
                raise AssertionError(f"{rid}: a 'layer' entry has unknown keys")
    for rid, entries in RESOLVED_VARIANTS.items():
        for e in entries:
            if (set(e) != {"match", "decision", "rows", "reading", "glosses", "reads", "ref"}
                    or set(e["match"]) != {"locus", "source_prefix"} or len(e["reading"]) != len(e["glosses"])
                    or not all(len(r) == 5 and r[0] == "G7" for r in e["rows"]) or e["reads"] != "alternative"):
                raise AssertionError(f"{rid}: a resolution has unknown keys or rows of another step")
    for u in LAYER_UPDATES:
        if set(u) - {"record", "match", "pop", "check", "note"} or not u["note"].startswith("R737:"):
            raise AssertionError(f"{u['record']}: a layer update has unknown keys or no 'R737:' note")
        if set(u["match"]) - {"locus", "source_prefix", "layer_reading"} or not {"locus", "source_prefix"} <= set(
                u["match"]):
            raise AssertionError(f"{u['record']}: a layer update matches by locus, source prefix and 'layer' reading")
        if not all(isinstance(k, int) for k in u.get("check", {})):
            raise AssertionError(f"{u['record']}: a layer update checks tokens by their index")
        if u.get("pop", "layer") != "layer" or ("pop" in u) != ("layer_reading" in u["match"]):
            raise AssertionError(f"{u['record']}: a layer update pops a 'layer' entry, which it names by its reading")
    if RESOLUTION_UPDATES:
        raise AssertionError("R737 rewrites no inherited resolution: annotate() has no code for an entry here")
    resolved = {(rid, e["match"]["locus"]) for rid, es in RESOLVED_VARIANTS.items() for e in es}
    for e in NOTE_CHECKS_SUPERSEDED:
        if (not isinstance(e, dict) or set(e) != {"record", "locus", "round", "check", "now"}
                or sorted(e["check"]) != sorted(e["now"])):
            raise AssertionError(f"a superseded note check names its record, locus, round, check and tokens now: {e!r}")
        if (e["record"], e["locus"]) not in resolved:
            raise AssertionError("a superseded note check belongs to a variant that R737 does not resolve")
    for rid, fl in FLAGS.items():
        if not all(re.match(r"[a-z_]+: ", f) for f in fl):
            raise AssertionError(f"{rid}: a flag does not begin with its kind")
    for k, n in NOTES.items():
        if (set(n) != {"records", "note"} or not isinstance(n["records"], list)
                or n["records"] != sorted(set(n["records"]))):
            raise AssertionError(f"NOTES[{k!r}]: each note names its records, sorted and once each, and its text")
    for e in CENSUS_REASONS:
        if (set(e) - {"page", "unit", "label", "code", "why", "check"}
                or e["check"][0] not in ("variant", "flag", "token")):
            raise AssertionError(f"a census reason for {e['page']} has unknown keys or an unknown check")
    named = set(TEXT) | set(OPEN_VARIANTS) | set(RESOLVED_VARIANTS) | {u["record"] for u in LAYER_UPDATES} | set(FLAGS)
    if named != set(NOTES["R736's finds (R737)"]["records"]):
        raise AssertionError("NOTES[\"R736's finds (R737)\"] names exactly the records that R737's tables change")


_check_tables()


# ---------------------------------------------------------------------------- the step

def in_step(rec: dict) -> bool:
    """The three token lists have the same length, with dividers and line breaks at the same indices (R731's test)."""
    lists = [rec.get(f) or [] for f in LISTS]
    if len({len(x) for x in lists}) > 1:
        return False
    return all(len({x[k] == mark for x in lists}) == 1 for mark in (DIVIDER, NL) for k in range(len(lists[0])))


def _simulate(rid: str, rec: dict):
    """One G7 record's edits and fragments run on copies, in order: (lists, strings, failures)."""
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
    """The failures of one G7 record against the tokens and fragments its edits expect (empty when all hold)."""
    return _simulate(rid, rec)[2]


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's G7 corrections in place. Returns the log entries [(kind, locus, before, after, ref)]; a
    parsedInscription and transcription with the same fragment list share one row, as in R728-R735; a string row's kind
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


# ---------------------------------------------------------------------------- R737's annotation pass

def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _layer_entry(rid: str, lay: dict, corpus: dict, log_rows: list, r731) -> dict:
    """R737's own 'layer' entry, checked as R730-R735 check theirs: a row of its step holds the reading (as a run of
    tokens), and the reading occurs once in transliteratedWords."""
    after = " ".join(lay["reading"])
    if not r731._row_holds(log_rows, rid, lay["step"], show(lay["reading"]), exact=False):
        raise AssertionError(f"R737 {rid}: no step {lay['step']} row holds {after!r}")
    if not r731._occurs_once(corpus[rid].get("transliteratedWords") or [], lay["reading"]):
        raise AssertionError(f"R737 {rid}: {after!r} does not occur once in transliteratedWords")
    return {"round": "R737", "step": lay["step"], "reading": after, "note": lay["note"]}


def resolution_of(e: dict) -> dict:
    """The 'resolution' that R737 writes on a variant it resolves, from the variant's entry in RESOLVED_VARIANTS."""
    return {"round": "R737", "decision": e["decision"], "step": ", ".join(r[0] for r in e["rows"]),
            "reading": " ".join(e["reading"]), "reads": e["reads"], "ref": e["ref"],
            "translatedWords": "in step since R737's step G7: " + "; ".join(
                f"'{g}' for {t}" for g, t in zip(e["glosses"], e["reading"]))}


def annotate(corpus: dict, variants: dict, resolved: dict, flags: dict, log_rows: list, held: dict, decisions: list,
             r729=None, r730=None, r731=None, r732=None, r734=None, r735=None):
    """R737's annotation pass, run by R710's build after step H. The inherited variants, resolutions and flags come from
    R735's tail, run on a copy of the corpus forked after step G6. Every inherited 'layer' entry and resolution is
    re-checked against the new transliteratedWords and change log, each as its round checked it, and so are the tokens
    and held marks that R731's to R735's notes point at. A failing 'layer' entry must be one that LAYER_UPDATES pops
    (R737 pops none), a failing note check one that NOTE_CHECKS_SUPERSEDED names, with the check and the new tokens
    it expects, on a variant that this pass resolves; any other failure raises, a failing resolution always, and so
    does an entry of those two tables that covers nothing. Adds R737's note to SY Za 3's variant, moves R731's IO Za
    2 variant, which step G7 settles, to 'resolved_variants' (its fields unchanged, R735's note included), and adds
    R737's open variants and flags after the inherited ones. `decisions` (R654's) is not read: the signature is that
    of R729's to R735's passes. Returns (variants, resolved, flags)."""
    r729 = r729 or _load_mod("r729_for_r737", "analysis/r729_open_items_errata.py")
    r730 = r730 or _load_mod("r730_for_r737", "analysis/r730_complex_signs_errata.py")
    r731 = r731 or _load_mod("r731_for_r737", "analysis/r731_open_leads_errata.py")
    r732 = r732 or _load_mod("r732_for_r737", "analysis/r732_fields_round_errata.py")
    r734 = r734 or _load_mod("r734_for_r737", "analysis/r734_corrigenda_duplicates_errata.py")
    r735 = r735 or _load_mod("r735_for_r737", "analysis/r735_pr14_final_errata.py")
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    resolved = {k: copy.deepcopy(v) for k, v in resolved.items()}
    flags = {k: list(v) for k, v in flags.items()}
    rows = {tuple(r[:6]) for r in log_rows}
    # 1. the inherited 'layer' entries (R729-R735), re-checked
    layer_fail = []
    for rid in sorted(set(variants) | set(resolved)):
        for x in variants.get(rid, []) + resolved.get(rid, []):
            if "layer" in x and not r731._layer_holds(rid, x["layer"], corpus, log_rows):
                layer_fail.append((rid, x["locus"], x["layer"]["reading"]))
    covered = {(u["record"], u["match"]["locus"], u["match"]["layer_reading"]) for u in LAYER_UPDATES
               if u.get("pop") == "layer"}
    stray = [f for f in layer_fail if f not in covered]
    if stray:
        raise AssertionError(f"R737: inherited 'layer' entries fail on the new layer: {stray}")
    unused = sorted(covered - set(layer_fail))
    if unused:
        raise AssertionError(f"R737: a layer update pops an entry that still holds: {unused}")
    # 2. the inherited resolutions (R729-R734; R735 made none): every one must hold
    for rid in sorted(resolved):
        for x in resolved[rid]:
            bad = r735.resolution_failures(rid, x["resolution"], corpus, rows, r729, r730, r731, r732, r734)
            if bad:
                raise AssertionError(f"R737: an inherited resolution fails on the new layer: {bad}")
    # 3. R731's to R735's notes point at their tokens (and R731's at its held marks), but for the notes whose variant
    #    this pass resolves: there the note's check must be the one recorded, must fail in every token it names, and
    #    the tokens must be the ones recorded for the new layer
    superseded = {(e["record"], e["locus"], e["round"]): e for e in NOTE_CHECKS_SUPERSEDED}
    resolving = {(rid, e["match"]["locus"]) for rid, es in RESOLVED_VARIANTS.items() for e in es}
    failed = set()
    for rnd, mod in (("R731", r731), ("R732", r732), ("R734", r734), ("R735", r735)):
        for u in mod.LAYER_UPDATES:
            tw = corpus[u["record"]].get("transliteratedWords") or []
            bad = [i for i, tok in u.get("check", {}).items() if i >= len(tw) or tw[i] != tok]
            if "held" in u and held.get((u["record"], u["held"]["token"])) != (u["held"]["label"], u["held"]["mark"]):
                bad.append("held")
            if bad:
                key = (u["record"], u["match"]["locus"], rnd)
                e = superseded.get(key)
                if (e is None or key[:2] not in resolving or u.get("check") != e["check"] or set(bad) != set(e["check"])
                        or any(i >= len(tw) or tw[i] != tok for i, tok in e["now"].items())):
                    raise AssertionError(f"R737: an inherited note on {u['record']} no longer points at its tokens "
                                         f"({bad})")
                failed.add(key)
    if failed != set(superseded):
        raise AssertionError(f"R737: a superseded note check still holds: {sorted(set(superseded) - failed)}")
    # 4. R737's notes on inherited variants
    for u in LAYER_UPDATES:
        rid, m = u["record"], u["match"]
        hits = [x for x in variants.get(rid, []) if x.get("locus") == m["locus"]
                and x.get("source", "").startswith(m["source_prefix"])
                and ("layer_reading" not in m or x.get("layer", {}).get("reading") == m["layer_reading"])]
        if len(hits) != 1 or "note" in hits[0]:
            raise AssertionError(f"R737 {rid}: the variant at {m['locus']!r} is not open exactly once without a note")
        tw = corpus[rid].get("transliteratedWords") or []
        for i, tok in u.get("check", {}).items():
            if i >= len(tw) or tw[i] != tok:
                raise AssertionError(f"R737 {rid}: token {i} is not {tok!r}")
        if u.get("pop"):
            hits[0].pop(u["pop"])
        hits[0]["note"] = u["note"]
    # 5. inherited variants that step G7 settles
    for rid, entries in sorted(RESOLVED_VARIANTS.items()):
        for e in entries:
            m = e["match"]
            hits = [x for x in variants.get(rid, []) if x.get("locus") == m["locus"]
                    and x.get("source", "").startswith(m["source_prefix"])]
            if len(hits) != 1:
                raise AssertionError(f"R737 {rid}: the variant to resolve is not open exactly once ({len(hits)})")
            for step, *row in e["rows"]:
                if (rid, step, *row) not in rows:
                    raise AssertionError(f"R737 {rid}: the step {step} row {row} is not in the change log")
            tw, trw = corpus[rid].get("transliteratedWords") or [], corpus[rid].get("translatedWords") or []
            n = len(e["reading"])
            pos = [i for i in range(len(tw) - n + 1) if tw[i:i + n] == e["reading"]]
            if len(pos) != 1 or trw[pos[0]:pos[0] + n] != e["glosses"]:
                raise AssertionError(f"R737 {rid}: the reading does not occur once with its glosses")
            hit = hits[0]
            variants[rid].remove(hit)
            if not variants[rid]:
                del variants[rid]
            resolved.setdefault(rid, []).append({**hit, "resolution": resolution_of(e)})
    # 6. R737's own variants and flags
    for rid, vs in OPEN_VARIANTS.items():
        if rid not in corpus:
            raise AssertionError(f"R737: open variant on {rid}, which is not a record")
        for v in vs:
            v = copy.deepcopy(v)
            if "layer" in v:
                v["layer"] = _layer_entry(rid, v["layer"], corpus, log_rows, r731)
            variants[rid] = variants.get(rid, []) + [v]
    for rid, fl in FLAGS.items():
        if rid not in corpus:
            raise AssertionError(f"R737: a flag on {rid}, which is not a record")
        flags[rid] = flags.get(rid, []) + list(fl)
    return variants, resolved, flags


# ---------------------------------------------------------------------------- censuses

def _h_by_index(rows: list) -> dict:
    return {(r[0], int(r[3].split()[1])): (r[4], r[5]) for r in rows if r[1] == "H"}


def step_h(pre_rows: list, rows: list, pre_held: dict, held: dict, edge_ref: str) -> dict:
    """Step H on R735's layer against R737's, row by row, keyed by (record, token index): the rows that go and come
    (none is expected), R732-04's edge marks, the rows by R731's rule that keep a [?] inside a word, and the
    withheld marks."""
    old, new = _h_by_index(pre_rows), _h_by_index(rows)
    edge = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] == edge_ref)
    inner = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] != edge_ref and "-[?]-" in r[5])
    return {"r735_rows": len(old), "r737_rows": len(new),
            "gone": [[*k, *old[k]] for k in sorted(set(old) - set(new))],
            "added": [[*k, *new[k]] for k in sorted(set(new) - set(old))],
            "changed": [[*k, *old[k], *new[k]] for k in sorted(set(old) & set(new)) if old[k] != new[k]],
            "edge": [list(x) for x in edge], "edge_as_recorded": edge == sorted(EDGE_ROWS_R737),
            "inner_losses": [list(x) for x in inner], "inner_losses_as_recorded": inner == sorted(INNER_LOSSES),
            "withheld": [len(pre_held), len(held)], "withheld_equal": pre_held == held}


def g7_edit(pre: dict, layer: dict) -> dict:
    """Step G7's edit against R735's layer, field by field: each of TEXT's records moves in exactly the tokens and the
    string fragments that its entry names, and every other record's text is R735's."""
    out = {}
    for rid, spec in sorted(TEXT.items()):
        a, b = pre[rid], layer[rid]
        tokens = []
        for kind, fields, i, before, after in spec["edits"]:
            for col, f in enumerate(fields):
                tokens.append({"field": f, "token": i, "r735": a[f][i:i + len(before)],
                               "r737": b[f][i:i + len(after)],
                               "as_recorded": a[f][i:i + len(before)] == [t[col] for t in before]
                               and b[f][i:i + len(after)] == [t[col] for t in after]})
        edited = {(f, i) for _, fields, i, *_ in spec["edits"] for f in fields}
        others = [(f, k) for f in LISTS for k in range(max(len(a[f]), len(b[f])))
                  if (f, k) not in edited and (k >= len(a[f]) or k >= len(b[f]) or a[f][k] != b[f][k])]
        strings = {f: {"as_recorded": b[f] == _replaced(a[f], spec["strings"].get(f, [])),
                       "moved": a[f] != b[f]} for f in STRINGS}
        out[rid] = {"tokens": tokens, "other_tokens_moved": [list(x) for x in others], "strings": strings,
                    "gloss_kept": [a["translatedWords"][i] == b["translatedWords"][i]
                                   for _, fields, i, *_ in spec["edits"] if "translatedWords" not in fields]}
    moved = sorted(r for r in layer if {k: v for k, v in layer[r].items() if k != "r710"}
                   != {k: v for k, v in pre[r].items() if k != "r710"})
    holds = (moved == sorted(TEXT) and all(
        all(t["as_recorded"] for t in e["tokens"]) and not e["other_tokens_moved"] and all(e["gloss_kept"])
        and all(s["as_recorded"] for s in e["strings"].values()) for e in out.values()))
    return {"records_whose_text_moves": moved, "edits": out, "holds": holds}


def _replaced(text: str, reps: list) -> str:
    for old, new, *_ in reps:
        text = text.replace(old, new, 1)
    return text


ANNOTATION_KEYS = ("corrections", "open_variants", "resolved_variants", "flags")


def annotation_moves(pre: dict, layer: dict) -> dict:
    """The records whose 'r710' annotation moves between R735's layer and R737's, with the keys that move. For every
    record the new annotation is derived again from R735's and R737's tables, key by key, and compared: the
    corrections gain G7 before H in step G7's records and nowhere else; the flags are R735's with R737's after
    them; the open variants are R735's, less the ones R737 resolves, with R737's note on the ones it annotates, and
    R737's own after them; the resolutions are R735's with R737's after them, each holding its variant's fields
    unchanged and the resolution that its table entry yields. So nothing inherited is lost, doubled or moved, in a
    named record or in any other, and nothing new differs from the tables."""
    def ann(lay, rid, key):
        return (lay[rid].get("r710") or {}).get(key, [])

    def hit(v, m):
        return v.get("locus") == m["locus"] and v.get("source", "").startswith(m["source_prefix"])
    out, wrong = {}, {}
    for rid in sorted(layer):
        moved = [k for k in ANNOTATION_KEYS if ann(pre, rid, k) != ann(layer, rid, k)]
        if moved:
            out[rid] = moved
        if set((layer[rid].get("r710") or {})) - set(ANNOTATION_KEYS):
            wrong.setdefault(rid, []).append("an unknown key")
        old = [c for c in ann(pre, rid, "corrections") if c != "H"]
        want = old + (["G7"] if rid in TEXT else []) + [c for c in ann(pre, rid, "corrections") if c == "H"]
        if ann(layer, rid, "corrections") != want:
            wrong.setdefault(rid, []).append("corrections")
        if ann(layer, rid, "flags") != ann(pre, rid, "flags") + FLAGS.get(rid, []):
            wrong.setdefault(rid, []).append("flags")
        settled = [e["match"] for e in RESOLVED_VARIANTS.get(rid, [])]
        kept, gone = [], []
        for v in copy.deepcopy(ann(pre, rid, "open_variants")):
            if any(hit(v, m) for m in settled):
                gone.append(v)
                continue
            for u in LAYER_UPDATES:
                if u["record"] == rid and hit(v, u["match"]):
                    v["note"] = u["note"]
            kept.append(v)
        if ann(layer, rid, "open_variants") != kept + OPEN_VARIANTS.get(rid, []):
            wrong.setdefault(rid, []).append("open_variants")
        res, old_res = ann(layer, rid, "resolved_variants"), ann(pre, rid, "resolved_variants")
        new_res = res[len(old_res):]
        if (res[:len(old_res)] != old_res
                or [{k: v for k, v in x.items() if k != "resolution"} for x in new_res] != gone
                or [x.get("resolution") for x in new_res] != [resolution_of(e) for e in RESOLVED_VARIANTS.get(rid, [])]):
            wrong.setdefault(rid, []).append("resolved_variants")
    named = set(TEXT) | set(OPEN_VARIANTS) | set(RESOLVED_VARIANTS) | {u["record"] for u in LAYER_UPDATES} | set(FLAGS)
    return {"records": out, "as_named": set(out) == named, "not_as_the_tables_say": wrong,
            "holds": set(out) == named and not wrong}


def r736_census(pre: dict, layer: dict):
    """R736's census, run again with R736's own functions on R735's layer and on the new one (None when the site's
    copy of Younger's commentary is not on this machine). On R735's layer it must reproduce the rows and the dividers
    of R736's committed report. On the new layer R737's reasons are tried first: the rows that move must be
    CENSUS_MOVES, no candidate may be left, and no divider's answer may move."""
    r736 = _load_mod("r736_for_r737", "analysis/r736_younger_bullets_census.py")
    if not r736.COMMENTARY.is_dir():
        return None
    ident = r736.commentary_identity(r736.COMMENTARY)
    if (ident["files"], ident["sha256"]) != (r736.COMMENTARY_FILES, r736.COMMENTARY_SHA256):
        raise SystemExit(f"the commentary copy is not R736's pinned one: {ident}")
    committed = json.loads(R736_REPORT.read_text(encoding="utf-8"))["current"]
    loaded = r736.load_pages(r736.COMMENTARY, list(layer))
    leads = r736.r734_lead_records()
    before = _jsonable(r736.census(loaded["pages"], pre, leads))
    saved = list(r736.EXPLAINED)
    r736.EXPLAINED[:0] = CENSUS_REASONS
    try:
        after = _jsonable(r736.census(loaded["pages"], layer, leads))
    finally:
        r736.EXPLAINED[:] = saved
    strip = lambda d: {k: v for k, v in d.items() if k != "note"}  # noqa: E731
    reproduces = (before["rows"] == committed["rows"]
                  and before["dividers"] == [strip(d) for d in committed["dividers"]])
    if len(before["rows"]) != len(after["rows"]):
        raise SystemExit("R736's census finds another number of groups on the new layer")
    moved = [{"page": a["page"], "label": a["label"], "class": a["class"], "unit": a["unit"],
              "r735": a["outcome"], "r737": b["outcome"], "layer_token": [a["layer_token"], b["layer_token"]],
              "why": b["why"]}
             for a, b in zip(before["rows"], after["rows"]) if a != b]
    by = [dict(sorted(collections.Counter(r["outcome"] for r in x["rows"]).items())) for x in (before, after)]
    # the reading of Younger's later page, which the copy does not hold, matched directly with R736's matcher: it is
    # written on the new layer and was not on R735's (LATER_READING rests on R737's own reason; this does not)
    later = [list(r736.match(LATER_UNIT, ["IOZa2"], lay)) for lay in (pre, layer)]
    return {"commentary": ident, "reproduces_r736_on_r735_layer": reproduces,
            "groups": [len(before["rows"]), len(after["rows"])], "by_outcome": {"r735": by[0], "r737": by[1]},
            "rows_moved": moved,
            "rows_moved_as_recorded": sorted((m["page"], m["label"], m["r735"], m["r737"]) for m in moved)
            == sorted(CENSUS_MOVES),
            "candidates_on_the_new_layer": [r["page"] for r in after["rows"] if r["outcome"] == "CANDIDATE"],
            "dividers_checked": len(after["dividers"]), "dividers_equal": before["dividers"] == after["dividers"],
            "later_reading": {"unit": LATER_UNIT, "r735": later[0], "r737": later[1],
                              "written_on_the_new_layer_only": later[0][0] != "WRITTEN"
                              and later[1] == ["WRITTEN", "IOZa2", "I-DA-[?]"]}}


def final_build(base: dict, pre: dict, layer: dict, pre_undo: dict, undo: dict, r710):
    """The layer's text against PR #14's final build, with R735's census functions and R729's to R737's notes (None when
    the build is not on this machine): the records that differ on R735's layer and on the new one must be the same,
    each explained, and IO Za 2's fields that differ are listed for both layers."""
    r735 = r710.r735
    if not r735.final_build_present():
        return None
    build = r735.read_final_build(r735.FINAL_BUILD)
    notes = {**r735.notes_up_to(r710, True), **NOTES}
    rounds = r735.SOURCE_ROUNDS + ("R737:",)
    old = r735.census(base, build, pre, pre_undo, notes, rounds)
    new = r735.census(base, build, layer, undo, notes, rounds)
    return {"head": r735.FINAL_BUILD_HEAD, "sha256": r735.FINAL_BUILD_SHA256,
            "differs": [len(old["differs"]), len(new["differs"])],
            "equal": [old["equal_to_build"], new["equal_to_build"]],
            "same_records_differ": sorted(old["differs"]) == sorted(new["differs"]),
            "unexplained": new["unexplained"],
            "g7_records": {rid: {"r735": old["differs"].get(rid, {}).get("fields", []),
                                 "r737": new["differs"].get(rid, {}).get("fields", [])} for rid in sorted(TEXT)}}


def _jsonable(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


# ---------------------------------------------------------------------------- main

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    w("=" * 78)
    w("R737 -- R736'S FINDS AND THE CURRENT CORPUS: STEP G7, AS DATA (post hoc)")
    w("=" * 78)
    w()
    w("DECISIONS  the user's, of 2026-11-15, on the six places R736 left open:")
    for k, v in DECISIONS.items():
        w(f"  {k}: {v}")
    r710 = _load_mod("r710_for_r737", "analysis/r710_current_corpus.py")
    r731, r732, r735 = r710.r731, r710.r732, r710.r735
    _, layer, log, *_ = r710.build()
    pre, pre_log = r710.build(with_r737=False)[1:3]                 # R735's layer
    undo, pre_undo = r735.h_undo(log.rows), r735.h_undo(pre_log.rows)
    layer_json = json.dumps(layer, ensure_ascii=False, indent=0) + "\n"           # R710's serialisation
    committed = CURRENT.exists() and CURRENT.read_text(encoding="utf-8") == layer_json
    layer_sha = hashlib.sha256(layer_json.encode("utf-8")).hexdigest()
    pre_sha = hashlib.sha256((json.dumps(pre, ensure_ascii=False, indent=0) + "\n").encode("utf-8")).hexdigest()
    if pre_sha != PRE_R737_SHA256:
        raise SystemExit("R710's build(with_r737=False) is not R735's layer")
    rows_g7 = [r for r in log.rows if r[1] == "G7"]
    w()
    w(f"STEP G7  {len(TEXT)} record, {len(rows_g7)} rows:")
    for rid, _, kind, locus, before, after, _ in rows_g7:
        w(f"  {rid:<8} {kind:<24} {locus:<38} '{before}' -> '{after}'".replace(LACUNA, "#").replace(DIVIDER, "|"))
    edit = g7_edit(pre, layer)
    w(f"         against R735's layer the text moves in {', '.join(edit['records_whose_text_moves'])} alone, in the "
      f"token and the two string fragments named, with the gloss kept: {edit['holds']}")
    if not edit["holds"]:
        raise SystemExit("step G7 moves something its table does not name")
    hr = step_h(pre_log.rows, log.rows, pre_log.held, log.held, r732.EDGE_REF)
    w(f"STEP H   R732's rule, unchanged: rows {hr['r735_rows']} -> {hr['r737_rows']}; gone {len(hr['gone'])}, added "
      f"{len(hr['added'])}, changed {len(hr['changed'])}; edge marks {len(hr['edge'])} (as recorded: "
      f"{hr['edge_as_recorded']}); inner losses as recorded: {hr['inner_losses_as_recorded']}; withheld marks "
      f"{hr['withheld'][0]} -> {hr['withheld'][1]} (the same marks: {hr['withheld_equal']})")
    if (hr["gone"] or hr["added"] or hr["changed"] or not hr["edge_as_recorded"] or not hr["inner_losses_as_recorded"]
            or not hr["withheld_equal"] or hr["r737_rows"] != H_ROWS or hr["withheld"][1] != H_WITHHELD
            or sorted(EDGE_ROWS_R737) != sorted(r735.EDGE_ROWS_R735)
            or sorted(INNER_LOSSES) != sorted(r735.INNER_LOSSES)):
        raise SystemExit("step H is not as recorded")
    w()
    ls_pre, ls = r735.lost_sign_census(pre), r735.lost_sign_census(layer)
    w(f"LOST SIGNS tokens with a [?] outside a complex sign: {ls_pre['tokens']} in {ls_pre['records']} records -> "
      f"{ls['tokens']} in {ls['records']} ({ls_pre['by_position']} -> {ls['by_position']}); uncounted gaps keep their "
      f"[?] and carry the flag: {ls['uncounted_gaps_hold']}")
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
    out_of_step = sorted(rid for rid, rec in layer.items() if not in_step(rec))
    w(f"TRANSLATEDWORDS records out of step: {len(out_of_step)}; stale glosses (R735's census, which leaves out the "
      f"records of F, G and G2, IO Za 2 among them): {res['n_stale_in_place']}; IO Za 2's token keeps the site's "
      f"gloss: {all(e['gloss_kept'] for e in edit['edits'].values())}")
    if out_of_step or res["n_stale_in_place"]:
        raise SystemExit("a record's token lists are out of step, or a gloss is stale")
    w()
    ann_pre, ann = r735.annotation_counts(pre), r735.annotation_counts(layer)
    moves = annotation_moves(pre, layer)
    w(f"OPEN VARIANTS (R737: {sum(len(v) for v in OPEN_VARIANTS.values())} in {len(OPEN_VARIANTS)} records; not "
      f"applied):")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            w(f"  {rid:<8} {v['locus']}: {v['baseline']} (kept) / {v['alternative']} ({v['status']})")
    w("RESOLVED (variants step G7 settles): " + "; ".join(
        f"{rid} {e['decision']} ({' '.join(e['reading'])})" for rid, es in RESOLVED_VARIANTS.items() for e in es))
    w("NOTES ON VARIANTS: " + "; ".join(f"{u['record']} {u['match']['locus']}" for u in LAYER_UPDATES)
      + "; note checks that give way: " + "; ".join(
          f"{e['record']} {e['locus']} ({e['round']}: " + ", ".join(
              f"token {i} {tok} -> {e['now'][i]}" for i, tok in e["check"].items()) + ")"
          for e in NOTE_CHECKS_SUPERSEDED))
    w("FLAGS    " + "; ".join(f"{rid} {fl[0].split(':')[0]}" for rid, fl in sorted(FLAGS.items())))
    w(f"LAYER    open variants {ann_pre['open_variants']} in {ann_pre['open_variant_records']} records -> "
      f"{ann['open_variants']} in {ann['open_variant_records']}; resolved {ann_pre['resolved_variants']} -> "
      f"{ann['resolved_variants']} (in {ann['resolved_variant_records']} records); flags {ann_pre['flags']} on "
      f"{ann_pre['flag_records']} records -> {ann['flags']} on {ann['flag_records']}")
    w(f"         the annotations move in {len(moves['records'])} records, those that R737's tables name, each as its "
      f"table says: {moves['holds']}")
    if not moves["holds"]:
        raise SystemExit(f"the annotations do not move as R737's tables say: {moves}")
    w(f"         R710's build sha256 {layer_sha[:16]}... (R735's layer {pre_sha[:16]}...); the committed layer is this "
      f"build: {committed}")
    w()
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    cen = r736_census(pre, layer)
    if cen is None:
        cen = prev.get("r736_census")
        w("R736'S CENSUS  the site's copy of Younger's commentary is not on this machine: the recorded values stand")
    elif (not cen["reproduces_r736_on_r735_layer"] or not cen["rows_moved_as_recorded"]
          or cen["candidates_on_the_new_layer"] or not cen["dividers_equal"]
          or not cen["later_reading"]["written_on_the_new_layer_only"]):
        raise SystemExit(f"R736's census on the two layers is not as recorded: {cen}")
    if cen:
        w(f"R736'S CENSUS  run again on both layers ({cen['groups'][1]} groups of the census's class, "
          f"{cen['dividers_checked']} dividers checked): on R735's layer it reproduces R736's committed rows and "
          f"dividers: {cen['reproduces_r736_on_r735_layer']}")
        w(f"         outcomes on R735's layer: " + ", ".join(f"{k} {v}" for k, v in cen["by_outcome"]["r735"].items()))
        w(f"         outcomes on the new layer: " + ", ".join(f"{k} {v}" for k, v in cen["by_outcome"]["r737"].items()))
        for m in cen["rows_moved"]:
            w(f"  {m['page']:<6} {m['label']:<5} {m['unit']:<16} {m['r735']} -> {m['r737']}")
        w(f"         candidates left: {', '.join(cen['candidates_on_the_new_layer']) or 'none'}; no divider's answer "
          f"moves: {cen['dividers_equal']}; Younger's later {cen['later_reading']['unit']}, matched directly: "
          f"{cen['later_reading']['r735'][0]} on R735's layer, {' '.join(cen['later_reading']['r737'])} on the new one")
    fb = final_build(base, pre, layer, pre_undo, undo, r710)
    if fb is None:
        fb = prev.get("final_build")
        w("FINAL BUILD  PR #14's final build is not on this machine: the recorded values stand")
    elif (not fb["same_records_differ"] or fb["unexplained"] or fb["differs"] != [FINAL_BUILD_DIFFERS] * 2):
        raise SystemExit(f"the layer against PR #14's final build is not as recorded: {fb}")
    if fb:
        w(f"FINAL BUILD  {fb['head']} (sha256 {fb['sha256'][:16]}...): the layer's text differs from it in "
          f"{fb['differs'][0]} records on R735's layer and in {fb['differs'][1]} on the new one, the same records; "
          f"unexplained: {', '.join(fb['unexplained']) or 'none'}; IO Za 2's fields that differ: "
          + "; ".join(f"{', '.join(v['r735'])} -> {', '.join(v['r737'])}" for v in fb["g7_records"].values()))
    w()
    for k, note in NOTES.items():
        w(f"NOTE {k}: {note['note']}")
    result = {"round": "r737", "post_hoc": True,
              "decisions": DECISIONS,
              "decided": "the user, 2026-11-15, each as it was recommended when R736's results were reported to the user",
              "text": TEXT, "open_variants": OPEN_VARIANTS, "resolved_variants": RESOLVED_VARIANTS,
              "layer_updates": LAYER_UPDATES, "note_checks_superseded": NOTE_CHECKS_SUPERSEDED,
              "resolution_updates": RESOLUTION_UPDATES, "flags": FLAGS, "notes": NOTES,
              "census_reasons": CENSUS_REASONS, "census_moves": CENSUS_MOVES,
              "edge_rows": EDGE_ROWS_R737, "inner_losses": INNER_LOSSES,
              "g7_rows": [list(r) for r in rows_g7],
              "g7_records": {rid: {f: layer[rid].get(f) for f in TEXT_FIELDS} for rid in sorted(TEXT)},
              "g7_edit": edit, "step_h": hr,
              "lost_signs": {"r735": ls_pre, "r737": ls},
              "glyph_strings": {"r735": gs_pre, "r737": gs, "moves": gs_moves},
              "word_census": wc, "translated_words": res,
              "annotations": {"r735": ann_pre, "r737": ann, "moves": moves},
              "r736_census": cen, "final_build": fb,
              "layer": {"sha256": layer_sha, "committed": committed, "r735_sha256": pre_sha, **ann},
              "input_hashes": {"baseline": text_sha(BASELINE),
                               "r737_module": text_sha(ROOT / "analysis" / "r737_younger_census_errata.py")}}
    result = _jsonable(result)                                            # tuples as lists, as the report stores them
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
