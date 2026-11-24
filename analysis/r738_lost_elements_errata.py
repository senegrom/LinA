"""
R738 -- LOST ELEMENTS OF COMPLEX SIGNS AND SKO ZC 1: STEP G8, AS DATA (post hoc)
================================================================================

Why. R737 left four tokens as the site wrote them and flagged them (lost_element_not_in_label on KH 8, MA 6a and MA
6c): both editions print a complex sign with a lost element there, and the token is the site's name of the plain sign
(VIR+[?], HIDE+[?]). The user's answer of 2026-11-22 left the token form to the lead, and the lead's decision of
2026-11-23 is to write the element in the layer's notation for a lost element of a complex sign, '+[ ]' (thirteen
tokens before R738), as R730's step G2 did at TY 3a. The same answers asked for Younger's reading of SKO Zc 1's
fragment B, ]QA-KI-TI[, to be recorded as an open variant: the layer reads the first edition's ]QA-KI-ZU[ since step
F, and R728-C06, which cites the edition and PR #14, says that no other reading is published (the site's copy of
Younger's commentary lacks his transcription of that page). This module records both as data. R710's build applies
it behind build(with_r738): it forks a sixth time, after step G7 (a copy runs R737's tail exactly as before, which
gives the inherited annotations), then runs step G8, R732's step H unchanged and R738's annotation pass.

What is recorded.
  TEXT (step G8, after G7 and before H), three records in R732's to R737's format, one change id.
    R738-01  KH 8 .3 token 19 VIR+[?] -> VIR+[?]+[ ]; MA 6a .1 token 0, MA 6c .1 token 3 and .2 token 6 HIDE+[?] ->
             HIDE+[?]+[ ]. transliteratedWords only: the glyph, the gloss and both glyph strings stay, as at TY 3a.
             The '[?]' is part of the site's name of the sign (A 100/102 is VIR+[?] and AB 180 is HIDE+[?] wherever
             they stand); the '+[ ]' is the element that is not read: GORILA V's list prints it as '[·]' (A 567,
             A 599), Younger as '[•]'. MA 6b and MA 6d keep HIDE+[?]: both editions print the plain sign there.
  FLAGS_WITHDRAWN: R737's three flags lost_element_not_in_label (KH 8, MA 6a, MA 6c), named by their exact text in
    R737's module. They say "No token form is changed", which step G8 makes false; R738's pass removes each, and raises
    unless it finds each exactly once.
  OPEN_VARIANTS (sources 'R738:'), not applied.
    R738-02  SKO Zc 1 token 3: Younger's ]QA-KI-TI[ against the first edition's ]QA-KI-ZU[, which the layer follows
             since step F (R728-C06); the text does not change.
  RESOLVED_VARIANTS, RESOLUTION_UPDATES, LAYER_UPDATES, NOTE_CHECKS_SUPERSEDED, FLAGS: empty, with their checks.
  NOTES: the user's answers, the lead's decision, the lost elements, SKO Zc 1, step H, what R738
    supersedes, and leads.
  Step H: R732's, unchanged. No row moves: 607 rows, 11 edge marks, 111 withheld marks (none of the four tokens takes
    a mark or is withheld, before G8 or after).
Census (main()): step G8's rows and its edit against R737's layer (the four tokens of transliteratedWords and nothing
  else; glyphs, glosses and glyph strings kept); step H on R737's layer and on R738's; the lost-sign tokens; the glyph
  strings; the word census; translatedWords (R735's residue sees MA 6a and MA 6c as stale, since its rule knows no
  step G8: with G8's four tokens set aside nothing is stale, and the edit census shows the glosses kept); the
  annotations, derived again from the tables key by key; the tokens with '+[ ]' (13 -> 17); R736's census run again on
  both layers (on R737's layer with R737's reasons it must give what R737's report records; on the new layer the four
  rows move to LINA_NOTATION and no candidate is left; LINA_YOUNGER_COMMENTARY); and the records whose text differs from
  PR #14's final build (LINA_PR14_FINAL_BUILD), which grow by the step G8 records that did not differ before. main()
  reads build() and build(with_r738=False) (R737's layer). The report records this module's text sha256
  (input_hashes), so that its test fails when the report is older than the tables.

Claim ceiling. Errata of the digital transcription against its printed editions, in the layer's own notation, and
bookkeeping of an open variant and of flags, on the user's answers of 2026-11-22 and the lead's decision of 2026-11-23.
No reading, value, name or affiliation beyond the listed, individually sourced correction. What the editions print at
KH 8 and MA 6 is quoted from R737's flags, which were checked on the pages in R737; GORILA (© École française
d'Athènes) is cited by page and no image is committed. Younger's pages are cited from the Wayback Machine's captures
(local inputs, not committed). Post hoc: nothing here was pre-registered.
Usage: r738_lost_elements_errata.py (the site's copy of Younger's commentary is read from LINA_YOUNGER_COMMENTARY and
PR #14's final build from LINA_PR14_FINAL_BUILD; each is used when it is present as pinned, and the recorded values
stand where it is absent). Standard library only; deterministic.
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
OUT_DIR = ROOT / "reports" / "r738"
OUT_JSON = OUT_DIR / "lost_elements_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r738_lost_elements_errata_results.txt"
R736_REPORT = ROOT / "reports" / "r736" / "younger_bullets_census.json"
R737_REPORT = ROOT / "reports" / "r737" / "younger_census_errata.json"
PRE_R738_SHA256 = "8c6ee7ec29b3e0336342a5506b1b731bf1486d80a04279d399ca1ad81c423385"     # R737's layer
PRE_R738_LOG_SHA256 = "93a2f6f0f287515455efb3bc32d13367a4aced6880a14ca82f9cb5508c5e9769"  # R737's change log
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
LOST_ELEMENT = "+[ ]"
G8_CHANGES = ("R738-01",)
EARLIER_STEPS = {"A", "B", "B2", "C", "E", "F", "G", "G2", "T", "G3", "G4", "G5", "G6", "G7"}
KIND = "lost_element_as_both_editions"
# the user's answers of 2026-11-22 (record: the lead's file of the answers) and the lead's decision
DECISIONS = {
    "KH 8 .3, MA 6 a.1, c.1, c.2": "the user left the token form to the lead (answer of 2026-11-22: 'no idea you "
        "decide'); the lead's decision of 2026-11-23: the lost element is written, VIR+[?]+[ ] and HIDE+[?]+[ ], as "
        "at TY 3a, and R737's three flags are withdrawn (R738-01)",
    "SKO Zc 1": "the user's answer of 2026-11-22 ('do it'): Younger's ]QA-KI-TI[ is an open variant; the text does "
        "not change (R738-02)",
}


def show(tokens: list) -> str:
    return " ".join(tokens).replace(DIVIDER, "DIVIDER")


def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_R737 = _load_mod("r737_for_r738", "analysis/r737_younger_census_errata.py")     # pinned; read, never re-run

# ---------------------------------------------------------------------------- step G8: the text correction
# R732's to R737's format: record -> changes: the R738 change ids; after_steps: the correction classes earlier steps
# logged for it (M aside), checked when G8 runs; edits: [(kind, fields, index, [before tuples], [after tuples])], one
# tuple entry per field, run in order, each index the one the lists have when the edit runs; strings: {field: [(old
# fragment, new fragment[, kind])]} (none here); ref: the sources, short; evidence: what they show.
_DECIDED = ("the user's answer of 2026-11-22 left the form to the lead; the lead's decision of 2026-11-23")
_NOTATION = ("The '[?]' of the token is part of the site's name of the sign, which the site writes so wherever the "
             "sign stands; '+[ ]' is the layer's notation for a lost element of a complex sign, which thirteen "
             "tokens had before R738, two of them (TY 3a's NE+KI+[ ] and KI+[ ]) written by R730's step G2 where "
             "the site's token had none. It stands for an element that GORILA V's list prints as lost ('[ ]', six "
             "of the thirteen) and for one that it prints as not identified ('[·]', seven of them, and the four of "
             "step G8). As at TY 3a, only transliteratedWords changes: the glyph, the gloss and both glyph strings "
             "stay. Step H writes no row on the token, before step G8 or after (R731's rule marks no logogram, and "
             "R732-04's edge marks leave out tokens with '+'). R737's flag lost_element_not_in_label on the record "
             "is withdrawn (FLAGS_WITHDRAWN). ")
_SIX = ("MA 6b and MA 6d keep HIDE+[?]: both editions print the plain sign there (R737's flags). ")

TEXT = {
    "KH8": {
        "changes": ["R738-01"], "after_steps": ["E", "T", "G4"],
        "edits": [
            (KIND, TL, 19, [("VIR+[?]",)], [("VIR+[?]+[ ]",)]),
        ],
        "strings": {},
        "ref": "GORILA III 33 (A 100/102 with a bracketed dot in ligature and a break after it, in both copies; the "
               "apparatus '.3 Signe en ligature avec' the sign 'non identifiable'); GORILA V p. XXV (A 567, "
               "100/102+[·]; at KH 8.3 by R730's census of GORILA V's printed attestations); Younger KH 8 "
               "('VIR+[•]['); R737's flag lost_element_not_in_label on KH 8 (R737 FLAGS['KH8']), which R738 "
               "withdraws; " + _DECIDED,
        "evidence": "Both editions print a complex sign whose second element is not read at KH 8 .3: GORILA III 33 "
                    "prints A 100/102 with a bracketed dot in ligature and a break after it, in both copies (its "
                    "apparatus: the element is 'non identifiable'), and GORILA V files "
                    "the sign as A 567, 100/102+[·]; Younger prints 'VIR+[•]['. The site's token is its name of A "
                    "100/102, VIR+[?], and the lacuna that closes the glyph stands for a break as well, so neither "
                    "field told the lost element apart (R737's flag). The token now reads VIR+[?]+[ ]. " + _NOTATION
                    + "The glyph stays VIR LACUNA and the gloss the site's 'VIR+[?]'. " + _DECIDED},
    "MA6a": {
        "changes": ["R738-01"], "after_steps": ["G5"],
        "edits": [
            (KIND, TL, 0, [("HIDE+[?]",)], [("HIDE+[?]+[ ]",)]),
        ],
        "strings": {},
        "ref": "GORILA I 275 (two short strokes on top of AB 180, in both copies: traces of the element, no bracket); "
               "GORILA V p. XXV (A 599, 180+[·] with 180 underdotted; at MA 6a by R730's census of GORILA V's "
               "printed attestations); Younger MA 6 (']*180+[•]'); R737's flag lost_element_not_in_label on MA 6a "
               "(R737 FLAGS['MA6a']), which R738 withdraws; " + _DECIDED,
        "evidence": "Both editions print a complex sign whose second element is not read at MA 6a .1: GORILA I 275 "
                    "draws two short strokes on top of AB 180 in both copies (traces of the element, with no "
                    "bracket), and GORILA V files the sign as A 599, 180+[·] with 180 "
                    "underdotted; Younger prints ']*180+[•]'. The site's token is its name of AB 180, HIDE+[?], and "
                    "the lacuna that closes the glyph stands for a break as well, so neither field told the lost "
                    "element apart (R737's flag). The token now reads HIDE+[?]+[ ]. " + _NOTATION + _SIX
                    + "The glyph stays LACUNA HIDE LACUNA and the gloss the site's 'hide?'. " + _DECIDED},
    "MA6c": {
        "changes": ["R738-01"], "after_steps": [],
        "edits": [
            (KIND, TL, 3, [("HIDE+[?]",)], [("HIDE+[?]+[ ]",)]),
            (KIND, TL, 6, [("HIDE+[?]",)], [("HIDE+[?]+[ ]",)]),
        ],
        "strings": {},
        "ref": "GORILA I 277 (AB 180 with an empty bracket in ligature at both places, in both copies); GORILA V p. "
               "XXV (A 599, 180+[·] with 180 underdotted; at MA 6c.1 and c.2 by R730's census of GORILA V's printed "
               "attestations); Younger MA 6 ('*180+[•]' and ']*180+[•]'); R737's flag lost_element_not_in_label on "
               "MA 6c (R737 FLAGS['MA6c']), which R738 withdraws; " + _DECIDED,
        "evidence": "Both editions print a complex sign whose second element is not read at MA 6c .1 and .2: "
                    "GORILA I 277 prints AB 180 with an empty bracket in ligature at both places, in both copies, and "
                    "GORILA V files the sign as A 599, 180+[·] with 180 underdotted; Younger prints '*180+[•]' and "
                    "']*180+[•]'. The "
                    "site's tokens are its name of AB 180, HIDE+[?], and the lacuna that closes each glyph stands for "
                    "a break as well, so neither field told the lost element apart (R737's flag). Both tokens now "
                    "read HIDE+[?]+[ ]. " + _NOTATION + _SIX + "The glyphs stay HIDE LACUNA and LACUNA HIDE LACUNA "
                    "and the glosses the site's 'hide?'. No earlier step corrected the record, so the edits run at "
                    "the baseline's indices. " + _DECIDED},
}

OPEN_VARIANTS = {
    "SKOZc1": [{
        "locus": "token 3 (fragment B)",
        # 'baseline' holds the reading that the layer keeps at the locus, as in R734's variants; the site's own
        # token, QA-KI-TI, is named in 'alternative' and in the 'layer' entry's note
        "baseline": "]QA-KI-ZU[ (the layer's reading since step F, after the first edition, Perna, Kanta and Tyree "
                    "2005, 327: ']AB 16-AB 67-AB 79[', each sign underdotted)",
        "alternative": "]QA-KI-TI[ (Younger: 'fragment 2: ]QA-KI-TI[', each sign underlined; the site's token read "
                       "QA-KI-TI before step F)",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R738: Younger SKO Zc 1 ('fragment 1: ]vest. • NA-TU-*301-NE[', 'fragment 2: ]QA-KI-TI[', with QA, "
                  "KI and TI each underlined, as TU and 301 are; the same text in the Wayback Machine's captures of "
                  "2019-04-16 and of 2023-11-03, the last state of his page) against the first edition, which he cites "
                  "and the layer follows since step F (R728-C06): M. Perna, A. Kanta and L. Tyree 2005, 327 (']AB "
                  "16-AB 67-AB 79[', QA-KI-ZU, each sign underdotted; the third sign 'is compatible with AB 79, "
                  "particularly in its variant that appears in the painted clay inscription KN Zc 6.3' and 'presents "
                  "a dot rather than a line within the oval'; pp. 327-328 do not mention TI). The site's token before "
                  "step F, QA-KI-TI, is the reading that Younger prints. R728-C06 cites the edition and PR #14 and "
                  "says 'No other reading of fragment B is published'; the site's copy of Younger's commentary lacks "
                  "both lines of his transcription (its page holds the heading and the remark on fragment 1). That "
                  "sentence of R728's is superseded. Found by the review of PR #14's commit 26 (2026-11-20); the "
                  "user's decision of 2026-11-22 (an open variant)",
        # the brief's step F is set to H: step F's row writes QA-KI-ZU, and only step H's row holds ]QA-KI-ZU[, the
        # token as it stands (R735's MI 2 entry is step H's for the same reason)
        "layer": {"step": "H", "reading": ["]QA-KI-ZU["],
                  "note": "step F (R728-C06) wrote the first edition's ZU for the baseline's TI; step H marks the "
                          "breaks at both ends"},
    }],
}

# R737's flags that step G8 makes false: record -> the flag's exact text as R737's module holds it
FLAGS_WITHDRAWN = {rid: [_R737.FLAGS[rid][0]] for rid in ("KH8", "MA6a", "MA6c")}
WITHDRAWN_BECAUSE = ("step G8 writes the lost element in the token (R738-01), so the flag's 'No token form is changed' "
                     "no longer holds and the label now shows the lost element")

RESOLVED_VARIANTS: dict = {}
RESOLUTION_UPDATES: dict = {}
LAYER_UPDATES: list = []
NOTE_CHECKS_SUPERSEDED: list = []
FLAGS: dict = {}

_FOUR = "KH 8 .3 VIR+[?]+[ ], MA 6 a.1 HIDE+[?]+[ ], c.1 HIDE+[?]+[ ] and c.2 HIDE+[?]+[ ]"
NOTES = {
    "the user's answers of 2026-11-22 (R738)": {
        "records": ["KH8", "MA6a", "MA6c", "SKOZc1"],
        "note": "two of the user's four answers of 2026-11-22 change the layer (DECISIONS): the token form at KH 8 .3 "
                "and MA 6 a.1, c.1 and c.2, which the user left to the lead ('no idea you decide'), and an open "
                "variant for Younger's ]QA-KI-TI[ at SKO Zc 1 ('do it'). The answers reached the session on "
                "2026-11-23. The other two answers change no data in this round (the push of three local commits, "
                "and a census of Younger's last text against the layer, left to the next round)"},
    "the lead's decision (R738)": {
        "records": ["KH8", "MA6a", "MA6c"],
        "note": "the user's answer of 2026-11-22 left the token form to the lead; the lead's decision of 2026-11-23 "
                "writes the element in the layer's notation for a lost element of a complex sign, '+[ ]', after the "
                "site's name of the sign: both editions print an element that is not read at the four places "
                "(R737's flags), and R730's step G2 wrote '+[ ]' at TY 3a where the site's token had none. The "
                "lead's recommendation of 2026-11-13, a flag and no new token form, which the user's decision of "
                "2026-11-15 followed, was made without that precedent, which the review of R737 found. Where the "
                "editions differ on such an element (PH(?) 31a .3, R731's open variant) or Younger alone prints "
                "one (CR Zg 3, R737's open variant), the layer writes no '+[ ]'. "
                "Reversible: build(with_r738=False) is R737's layer"},
    "lost elements of complex signs (R738)": {
        "records": ["KH8", "MA6a", "MA6c"],
        "note": "since R738 the layer writes a lost element of a complex sign as '+[ ]' in seventeen tokens: the "
                "thirteen of R737's note (eleven the site's, two written by R730's step G2 at TY 3a) and the four "
                "that step G8 writes, " + _FOUR + ". In the four the '[?]' is part of the site's name of the sign "
                "(A 100/102 is VIR+[?], AB 180 is HIDE+[?] wherever they stand) and the '+[ ]' is the lost element; "
                "the glyph, the gloss and both glyph strings are the site's. GORILA V's list of complex signs "
                "prints the element as lost, '[ ]', at six of the thirteen and as not identified, '[·]', at seven "
                "of them and at the four of step G8 (A 567 100/102+[·], A 599 180+[·]; R730's census of its "
                "printed attestations): the layer writes '+[ ]' for both. MA 6b and MA 6d keep HIDE+[?], where "
                "both editions print the plain sign. At CR Zg 3 Younger's 'VINum+[•]/FIC' stays R737's open "
                "variant. The analysis scripts do not all read the two brackets as the layer names them: under "
                "R547's damage rule, which R559 and R572 share, '+[ ]' is damage and '+[?]' an unidentified member "
                "of a ligature, not damage, so to the scripts that use that rule the four tokens are damaged "
                "logograms, as the thirteen are; R525's parsers (R733) and R736's census read '[?]' in a '+' token "
                "as part of a label, and R555's line tables count a '+[ ]' token as a clean type"},
    "SKO Zc 1 (R738)": {
        "records": ["SKOZc1"],
        "note": "the layer reads fragment B ]QA-KI-ZU[ since step F (R728-C06, after the first edition, Perna, Kanta "
                "and Tyree 2005, 327), and Younger reads ]QA-KI-TI[ in both archived states of his page: an open "
                "variant (OPEN_EDITION_VS_YOUNGER), with no change of the text. The site's copy of his commentary "
                "holds the page's heading and the remark on fragment 1 but neither line of his transcription; "
                "R728-C06, which cites the edition and PR #14, says that no other reading of fragment B is "
                "published. The site's QA-KI-TI is the reading that Younger prints. The variant's field "
                "'baseline' holds the reading that the layer keeps, ]QA-KI-ZU[, as in R734's variants; the site's "
                "token is named in its 'alternative' and in the note of its 'layer' entry, which is step H's "
                "(step F's row writes QA-KI-ZU without the edge marks)"},
    "step H (R738)": {
        "records": ["KH8", "MA6a", "MA6c"],
        "note": "R738 keeps R732's step H unchanged (R731's wide line with R732-04's edge marks). Step G8 moves no "
                "row: none of the four tokens takes a mark, before G8 or after (R731's rule marks no logogram, "
                "and R732-04's edge marks leave out tokens with '+'), and none of them is a "
                "withheld mark. No row of step H is on a token with '+'. Step H writes 607 rows, 11 of them edge "
                "marks; 111 marks stay withheld; R732's INNER_LOSSES do not move"},
    "superseded (R738)": {
        "records": ["KH8", "MA6a", "MA6c", "SKOZc1"],
        "note": "R738's notes supersede earlier ones where it changes what they describe; the earlier modules stay "
                "pinned and unedited. R737's three flags lost_element_not_in_label (KH 8, MA 6a, MA 6c) are "
                "withdrawn from the layer: their 'No token form is changed' no longer holds. R737 "
                "NOTES['lost elements of complex signs (R737)'] ('the tokens stay and a flag on each record says so'; "
                "'a form the layer does not have') and R737's DECISIONS entry for KH 8 .3, MA 6 a.1, c.1, c.2 ('a "
                "note on the four tokens, not a new token form') describe the layer before R738: the tokens no "
                "longer stay. R728's evidence for SKO Zc 1 ('No other reading of fragment B is published') is "
                "superseded by R738-02: Younger reads ]QA-KI-TI[. R737's errata module reads R710's build() and must "
                "not be re-run after R738: its census describes R737's layer, which its tests rebuild with "
                "build(with_r738=False)"},
    "R736's census on the new layer (R738)": {
        "records": ["KH8", "MA6a", "MA6c"],
        "note": "run again on the new layer, R736's census gives the four rows of KH 8 .3 and MA 6 a.1, c.1 and c.2 "
                "the outcome LINA_NOTATION through R738's reasons (CENSUS_REASONS), each with a check on the token "
                "of KH 8, MA 6a or MA 6c. R736's own matcher does not find Younger's '+[•]' in the new tokens: "
                "for KH 8 it finds no token that holds the group, and for the three rows of MA 6 it names MA 6b, "
                "the first record of the tablet whose token holds the bare sign. The record that the report's rows "
                "name for MA 6 is the matcher's, not a statement about MA 6b, where both editions print the plain "
                "sign"},
    "leads (R738)": {
        "records": ["KH8", "MA6a", "MA6c", "SKOZc1"],
        "note": "recorded, not acted on. How many other pages of the site's copy of Younger's commentary lack lines "
                "of his transcription, as SKO Zc 1's page does, is not known; the next round, the census of "
                "Younger's last text against the layer, counts them. Upstream: the four tokens of step G8 now differ "
                "from lineara.xyz and from PR #14's final build, which keep the site's VIR+[?] and HIDE+[?]; a lead "
                "for upstream, which is the user's call"},
}

# ---------------------------------------------------------------------------- step H, the build, R736's census
# step H's edge marks and inner losses, which step G8 does not move (R737's tables), and its row and mark counts
EDGE_ROWS_R738 = [("GO2r", 15), ("HT135b", 2), ("HT49a", 2), ("HT79+83", 12), ("IOZa11", 0), ("IOZa13", 0), ("KH7a", 0),
                  ("KH90", 2), ("KN22c", 2), ("PKZa9", 2), ("ZA4a", 6)]
INNER_LOSSES = [("KH94", 6), ("KNZc6", 7), ("KNZe44", 0), ("PE2", 5), ("PKZa12", 7), ("PKZa12", 9), ("PRZa1", 0)]
H_ROWS, H_WITHHELD = 607, 111
# the tokens with a lost element of a complex sign ('+[ ]'), before and after step G8, and the four it adds
LOST_ELEMENT_TOKENS = (13, 17)
LOST_ELEMENT_ADDED = [("KH8", 19, "VIR+[?]+[ ]"), ("MA6a", 0, "HIDE+[?]+[ ]"), ("MA6c", 3, "HIDE+[?]+[ ]"),
                      ("MA6c", 6, "HIDE+[?]+[ ]")]
# R735's translatedWords residue on the new layer, which knows no step G8: the G8 records it sees, as stale (KH 8 is
# outside it, as step E changed its length); with G8's tokens set aside, none
RESIDUE_SEES_G8 = {"G5+G8": ["MA6a"], "G8": ["MA6c"]}
# R736's census on the new layer: the reasons of the rows that R738 moves, in R736's format (see its EXPLAINED)
_WRITTEN = ("a lost element of a complex sign: the layer writes it as '+[ ]' since R738 (R738-01), after the site's "
            "name of the sign, whose '[?]' is part of the name")
CENSUS_REASONS = [
    {"page": "KH8", "unit": "VIR+[" + BULLET + "][", "code": "LINA_NOTATION", "why": _WRITTEN,
     "check": ("token", "KH8", "VIR+[?]+[ ]")},
    {"page": "MA6", "label": "a", "unit": "*180+[" + BULLET + "]", "code": "LINA_NOTATION", "why": _WRITTEN,
     "check": ("token", "MA6a", "HIDE+[?]+[ ]")},
    {"page": "MA6", "label": "c", "unit": "*180+[" + BULLET + "]", "code": "LINA_NOTATION", "why": _WRITTEN,
     "check": ("token", "MA6c", "HIDE+[?]+[ ]")},
]
# the rows of R736's census that move between R737's layer (R737's reasons) and the new one (R738's, then R737's):
# (page, the row's label, outcome on R737's layer, outcome on the new layer)
CENSUS_MOVES = [("KH8", ".3", "NOTE_ON_RECORD", "LINA_NOTATION"), ("MA6", "a.1", "NOTE_ON_RECORD", "LINA_NOTATION"),
                ("MA6", "c.1", "NOTE_ON_RECORD", "LINA_NOTATION"), ("MA6", "c.2", "NOTE_ON_RECORD", "LINA_NOTATION")]
# the rows that hold one of R737's own reasons on its layer and do not move: (page, label, outcome)
R737_REASONS_KEPT = [["CRZg3", "", "VARIANT"], ["IOZa2", "", "LATER_READING"]]
# the records whose text differs from PR #14's final build: on R737's layer (R737's census) and on the new one
FINAL_BUILD_DIFFERS = (154, 156)
FINAL_BUILD_NEWLY_DIFFERING = ["MA6a", "MA6c"]

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _check_tables() -> None:
    for rid, spec in TEXT.items():
        if set(spec) - {"changes", "after_steps", "edits", "strings", "string_kind", "ref", "evidence"}:
            raise AssertionError(f"{rid}: a G8 entry has unknown keys")
        for kind, fields, i, before, after in spec["edits"]:
            if not before or fields not in (LISTS, WT, TL, TLTR):
                raise AssertionError(f"{rid}: an edit replaces nothing or does not name the field constants")
            if any(len(t) != len(fields) for t in before + after):
                raise AssertionError(f"{rid}: a token does not have one entry per field")
            if fields != TL or kind != KIND or len(before) != 1 or len(after) != 1:
                raise AssertionError(f"{rid}: step G8 relabels one token of transliteratedWords per edit, of its kind")
            if after[0][0] != before[0][0] + LOST_ELEMENT or LOST_ELEMENT in before[0][0]:
                raise AssertionError(f"{rid}: a G8 edit adds the lost element '+[ ]' to the site's label, and only it")
        if not set(spec["strings"]) <= set(STRINGS) or spec["strings"]:
            raise AssertionError(f"{rid}: step G8 changes no glyph string")
        if not spec["edits"]:
            raise AssertionError(f"{rid}: an entry changes nothing")
        if not spec.get("changes") or not spec.get("ref") or not spec.get("evidence"):
            raise AssertionError(f"{rid}: every record names its changes, ref and evidence")
        if not all(c in G8_CHANGES for c in spec["changes"]):
            raise AssertionError(f"{rid}: an unknown change id, or one that is not step G8's")
        if not set(spec["after_steps"]) <= EARLIER_STEPS:
            raise AssertionError(f"{rid}: unknown earlier step")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            if (set(v) - {"layer"} != {"locus", "baseline", "alternative", "status", "source"}
                    or not v["source"].startswith("R738:")):
                raise AssertionError(f"{rid}: an open variant lacks a key, has an unknown one or no 'R738:' source")
            if "layer" in v and (set(v["layer"]) != {"step", "reading", "note"} or not isinstance(v["layer"]["reading"],
                                                                                               list)):
                raise AssertionError(f"{rid}: a 'layer' entry has unknown keys")
    for rid, fl in FLAGS_WITHDRAWN.items():
        if (not fl or len(set(fl)) != len(fl) or not all(f in _R737.FLAGS.get(rid, []) for f in fl)
                or not all(f.startswith("lost_element_not_in_label: ") for f in fl)):
            raise AssertionError(f"{rid}: a withdrawn flag is not one of R737's lost_element_not_in_label flags")
        if rid not in TEXT:
            raise AssertionError(f"{rid}: a flag is withdrawn on a record that step G8 does not correct")
    if RESOLVED_VARIANTS or RESOLUTION_UPDATES or LAYER_UPDATES or NOTE_CHECKS_SUPERSEDED or FLAGS:
        raise AssertionError("R738 resolves no variant, notes none, supersedes no note check and adds no flag: "
                             "annotate() has no code for an entry in those tables")
    for k, n in NOTES.items():
        if (set(n) != {"records", "note"} or not isinstance(n["records"], list)
                or n["records"] != sorted(set(n["records"]))):
            raise AssertionError(f"NOTES[{k!r}]: each note names its records, sorted and once each, and its text")
    for e in CENSUS_REASONS:
        if (set(e) - {"page", "unit", "label", "code", "why", "check"}
                or e["check"][0] not in ("variant", "flag", "token")):
            raise AssertionError(f"a census reason for {e['page']} has unknown keys or an unknown check")
    named = set(TEXT) | set(OPEN_VARIANTS) | set(FLAGS_WITHDRAWN)
    if named != set(NOTES["the user's answers of 2026-11-22 (R738)"]["records"]):
        raise AssertionError("NOTES[\"the user's answers of 2026-11-22 (R738)\"] names exactly the records that "
                             "R738's tables change")
    if set(TEXT) != set(FLAGS_WITHDRAWN) or set(TEXT) != set(NOTES["the lead's decision (R738)"]["records"]):
        raise AssertionError("the lead's decision covers step G8's records, and each of them loses R737's flag")


_check_tables()


# ---------------------------------------------------------------------------- the step

def in_step(rec: dict) -> bool:
    """The three token lists have the same length, with dividers and line breaks at the same indices (R731's test)."""
    lists = [rec.get(f) or [] for f in LISTS]
    if len({len(x) for x in lists}) > 1:
        return False
    return all(len({x[k] == mark for x in lists}) == 1 for mark in (DIVIDER, NL) for k in range(len(lists[0])))


def _simulate(rid: str, rec: dict):
    """One G8 record's edits run on copies, in order: (lists, strings, failures)."""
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
    """The failures of one G8 record against the tokens its edits expect (empty when all hold)."""
    return _simulate(rid, rec)[2]


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's G8 corrections in place. Returns the log entries [(kind, locus, before, after, ref)], one per
    edit (step G8 changes no glyph string)."""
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
    for kind, fields, *_ in spec["edits"]:
        for f in fields:
            rec[f] = lists[f]
    return log


# ---------------------------------------------------------------------------- R738's annotation pass

def _layer_entry(rid: str, lay: dict, corpus: dict, log_rows: list, r731) -> dict:
    """R738's own 'layer' entry, checked as R730-R737 check theirs: a row of its step holds the reading (as a run of
    tokens), and the reading occurs once in transliteratedWords."""
    after = " ".join(lay["reading"])
    if not r731._row_holds(log_rows, rid, lay["step"], show(lay["reading"]), exact=False):
        raise AssertionError(f"R738 {rid}: no step {lay['step']} row holds {after!r}")
    if not r731._occurs_once(corpus[rid].get("transliteratedWords") or [], lay["reading"]):
        raise AssertionError(f"R738 {rid}: {after!r} does not occur once in transliteratedWords")
    return {"round": "R738", "step": lay["step"], "reading": after, "note": lay["note"]}


def stored_variant(v: dict) -> dict:
    """An entry of OPEN_VARIANTS as the layer stores it (its 'layer' entry with the round and the reading as text)."""
    v = copy.deepcopy(v)
    if "layer" in v:
        lay = v["layer"]
        v["layer"] = {"round": "R738", "step": lay["step"], "reading": " ".join(lay["reading"]), "note": lay["note"]}
    return v


def resolution_failures(rid: str, res: dict, corpus: dict, rows: set, r729, r730, r731, r732, r734, r735,
                        r737) -> list:
    """The checks an inherited resolution's own round made, repeated on the new layer (empty when all hold): R729's to
    R734's as R735 repeats them, and R737's own as R737 made them (its rows are in the change log, its reading occurs
    once with its glosses, and the stored resolution is the one its table entry yields)."""
    if res["round"] != "R737":
        return r735.resolution_failures(rid, res, corpus, rows, r729, r730, r731, r732, r734)
    es = [e for e in r737.RESOLVED_VARIANTS.get(rid, []) if e["decision"] == res["decision"]]
    if len(es) != 1:
        return [f"{rid}: R737's resolution {res['decision']} is not in its table"]
    e, bad = es[0], []
    for step, *row in e["rows"]:
        if (rid, step, *row) not in rows:
            bad.append(f"{rid}: the step {step} row {row} is gone")
    tw, trw = corpus[rid].get("transliteratedWords") or [], corpus[rid].get("translatedWords") or []
    n = len(e["reading"])
    pos = [i for i in range(len(tw) - n + 1) if tw[i:i + n] == e["reading"]]
    if len(pos) != 1 or trw[pos[0]:pos[0] + n] != e["glosses"]:
        bad.append(f"{rid}: R737's reading does not occur once with its glosses")
    if r737.resolution_of(e) != res:
        bad.append(f"{rid}: the stored resolution is not the one R737's table yields")
    return bad


def annotate(corpus: dict, variants: dict, resolved: dict, flags: dict, log_rows: list, held: dict, decisions: list,
             r729=None, r730=None, r731=None, r732=None, r734=None, r735=None, r737=None):
    """R738's annotation pass, run by R710's build after step H. The inherited variants, resolutions and flags come from
    R737's tail, run on a copy of the corpus forked after step G7. Every inherited 'layer' entry and resolution is
    re-checked against the new transliteratedWords and change log, each as its round checked it (R737's own resolution
    as R737 made it), and so are the tokens and held marks that R731's to R737's notes point at; any failure raises
    (R738's tables cover none). Removes R737's three flags lost_element_not_in_label, each found exactly once by its
    text, and adds R738's open variant (its 'layer' entry checked) after the inherited ones. `decisions` (R654's) is
    not read: the signature is that of R729's to R737's passes. Returns (variants, resolved, flags)."""
    r729 = r729 or _load_mod("r729_for_r738", "analysis/r729_open_items_errata.py")
    r730 = r730 or _load_mod("r730_for_r738", "analysis/r730_complex_signs_errata.py")
    r731 = r731 or _load_mod("r731_for_r738", "analysis/r731_open_leads_errata.py")
    r732 = r732 or _load_mod("r732_for_r738", "analysis/r732_fields_round_errata.py")
    r734 = r734 or _load_mod("r734_for_r738", "analysis/r734_corrigenda_duplicates_errata.py")
    r735 = r735 or _load_mod("r735_for_r738", "analysis/r735_pr14_final_errata.py")
    r737 = r737 or _R737
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    resolved = {k: copy.deepcopy(v) for k, v in resolved.items()}
    flags = {k: list(v) for k, v in flags.items()}
    rows = {tuple(r[:6]) for r in log_rows}
    # 1. the inherited 'layer' entries (R729-R735; R737 wrote none), re-checked: every one must hold
    layer_fail = []
    for rid in sorted(set(variants) | set(resolved)):
        for x in variants.get(rid, []) + resolved.get(rid, []):
            if "layer" in x and not r731._layer_holds(rid, x["layer"], corpus, log_rows):
                layer_fail.append((rid, x["locus"], x["layer"]["reading"]))
    if layer_fail:
        raise AssertionError(f"R738: inherited 'layer' entries fail on the new layer: {layer_fail}")
    # 2. the inherited resolutions (R729-R734 and R737): every one must hold
    for rid in sorted(resolved):
        for x in resolved[rid]:
            bad = resolution_failures(rid, x["resolution"], corpus, rows, r729, r730, r731, r732, r734, r735, r737)
            if bad:
                raise AssertionError(f"R738: an inherited resolution fails on the new layer: {bad}")
    # 3. R731's to R737's notes point at their tokens (and R731's at its held marks), but for the checks that R737
    #    superseded (R737's NOTE_CHECKS_SUPERSEDED): those must fail in every token they name, as R737 recorded, and
    #    the tokens must be the ones R737 recorded; R738 supersedes none (NOTE_CHECKS_SUPERSEDED is empty)
    superseded = {(e["record"], e["locus"], e["round"]): e for e in r737.NOTE_CHECKS_SUPERSEDED}
    failed = set()
    for rnd, mod in (("R731", r731), ("R732", r732), ("R734", r734), ("R735", r735), ("R737", r737)):
        for u in mod.LAYER_UPDATES:
            tw = corpus[u["record"]].get("transliteratedWords") or []
            bad = [i for i, tok in u.get("check", {}).items() if i >= len(tw) or tw[i] != tok]
            if "held" in u and held.get((u["record"], u["held"]["token"])) != (u["held"]["label"], u["held"]["mark"]):
                bad.append("held")
            if bad:
                key = (u["record"], u["match"]["locus"], rnd)
                e = superseded.get(key)
                if (e is None or u.get("check") != e["check"] or set(bad) != set(e["check"])
                        or any(i >= len(tw) or tw[i] != tok for i, tok in e["now"].items())):
                    raise AssertionError(f"R738: an inherited note ({rnd}) on {u['record']} no longer points at its "
                                         f"tokens ({bad})")
                failed.add(key)
    if failed != set(superseded):
        raise AssertionError(f"R738: a check that R737 superseded holds again: {sorted(set(superseded) - failed)}")
    # 4. R737's three flags that step G8 makes false: each found exactly once, and removed
    for rid, fl in sorted(FLAGS_WITHDRAWN.items()):
        for f in fl:
            n = flags.get(rid, []).count(f)
            if n != 1:
                raise AssertionError(f"R738 {rid}: the flag to withdraw occurs {n} times among the inherited flags")
            flags[rid].remove(f)
        if not flags[rid]:
            del flags[rid]
    # 5. R738's own variants (and flags: none)
    for rid, vs in OPEN_VARIANTS.items():
        if rid not in corpus:
            raise AssertionError(f"R738: open variant on {rid}, which is not a record")
        for v in vs:
            v = copy.deepcopy(v)
            if "layer" in v:
                v["layer"] = _layer_entry(rid, v["layer"], corpus, log_rows, r731)
            variants[rid] = variants.get(rid, []) + [v]
    for rid, fl in FLAGS.items():
        if rid not in corpus:
            raise AssertionError(f"R738: a flag on {rid}, which is not a record")
        flags[rid] = flags.get(rid, []) + list(fl)
    return variants, resolved, flags


# ---------------------------------------------------------------------------- censuses

def _h_by_index(rows: list) -> dict:
    return {(r[0], int(r[3].split()[1])): (r[4], r[5]) for r in rows if r[1] == "H"}


def step_h(pre_rows: list, rows: list, pre_held: dict, held: dict, edge_ref: str) -> dict:
    """Step H on R737's layer against R738's, row by row, keyed by (record, token index): the rows that go and come
    (none is expected), R732-04's edge marks, the rows by R731's rule that keep a [?] inside a word, the withheld marks,
    and the four tokens of step G8 (none has a row or a withheld mark on either layer)."""
    old, new = _h_by_index(pre_rows), _h_by_index(rows)
    edge = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] == edge_ref)
    inner = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] != edge_ref and "-[?]-" in r[5])
    g8 = sorted((rid, i) for rid, spec in TEXT.items() for _, _, i, *_ in spec["edits"])
    return {"r737_rows": len(old), "r738_rows": len(new),
            "gone": [[*k, *old[k]] for k in sorted(set(old) - set(new))],
            "added": [[*k, *new[k]] for k in sorted(set(new) - set(old))],
            "changed": [[*k, *old[k], *new[k]] for k in sorted(set(old) & set(new)) if old[k] != new[k]],
            "edge": [list(x) for x in edge], "edge_as_recorded": edge == sorted(EDGE_ROWS_R738),
            "inner_losses": [list(x) for x in inner], "inner_losses_as_recorded": inner == sorted(INNER_LOSSES),
            "withheld": [len(pre_held), len(held)], "withheld_equal": pre_held == held,
            "g8_tokens_marked_or_held": [list(k) for k in g8 if k in old or k in new or k in pre_held or k in held]}


def g8_edit(pre: dict, layer: dict) -> dict:
    """Step G8's edit against R737's layer, field by field: each of TEXT's records moves in exactly the tokens of
    transliteratedWords that its entry names; their glyphs and glosses, the glyph strings and every other token stay;
    and every other record's text is R737's."""
    out = {}
    for rid, spec in sorted(TEXT.items()):
        a, b = pre[rid], layer[rid]
        tokens = []
        for kind, fields, i, before, after in spec["edits"]:
            tokens.append({"token": i, "r737": a["transliteratedWords"][i], "r738": b["transliteratedWords"][i],
                           "as_recorded": a["transliteratedWords"][i] == before[0][0]
                           and b["transliteratedWords"][i] == after[0][0],
                           "glyph": b["words"][i], "glyph_kept": a["words"][i] == b["words"][i],
                           "gloss": b["translatedWords"][i],
                           "gloss_kept": a["translatedWords"][i] == b["translatedWords"][i]})
        edited = {("transliteratedWords", i) for _, _, i, *_ in spec["edits"]}
        others = [(f, k) for f in LISTS for k in range(max(len(a[f]), len(b[f])))
                  if (f, k) not in edited and (k >= len(a[f]) or k >= len(b[f]) or a[f][k] != b[f][k])]
        out[rid] = {"tokens": tokens, "other_tokens_moved": [list(x) for x in others],
                    "strings_kept": all(a[f] == b[f] for f in STRINGS)}
    moved = sorted(r for r in layer if {k: v for k, v in layer[r].items() if k != "r710"}
                   != {k: v for k, v in pre[r].items() if k != "r710"})
    holds = (moved == sorted(TEXT) and all(
        all(t["as_recorded"] and t["glyph_kept"] and t["gloss_kept"] for t in e["tokens"])
        and not e["other_tokens_moved"] and e["strings_kept"] for e in out.values()))
    return {"records_whose_text_moves": moved, "edits": out, "holds": holds}


def lost_element_tokens(layer: dict) -> list:
    """The tokens that write a lost element of a complex sign ('+[ ]'): (record, token index, token)."""
    return [(rid, i, t) for rid, rec in sorted(layer.items())
            for i, t in enumerate(rec.get("transliteratedWords") or []) if LOST_ELEMENT in t]


def g8_undo() -> dict:
    """{(record, token index): the token before step G8}, from TEXT."""
    return {(rid, i): before[0][0] for rid, spec in TEXT.items() for _, _, i, before, _ in spec["edits"]}


ANNOTATION_KEYS = ("corrections", "open_variants", "resolved_variants", "flags")


def annotation_moves(pre: dict, layer: dict) -> dict:
    """The records whose 'r710' annotation moves between R737's layer and R738's, with the keys that move. For every
    record the new annotation is derived again from R737's and R738's tables, key by key, and compared: the corrections
    gain G8 before H in step G8's records and nowhere else; the flags are R737's less the withdrawn ones; the open
    variants are R737's with R738's after them, as the layer stores them; the resolutions are R737's. So nothing
    inherited is lost, doubled or moved, in a named record or in any other, and nothing new differs from the tables."""
    def ann(lay, rid, key):
        return (lay[rid].get("r710") or {}).get(key, [])
    out, wrong = {}, {}
    for rid in sorted(layer):
        moved = [k for k in ANNOTATION_KEYS if ann(pre, rid, k) != ann(layer, rid, k)]
        if moved:
            out[rid] = moved
        if set((layer[rid].get("r710") or {})) - set(ANNOTATION_KEYS):
            wrong.setdefault(rid, []).append("an unknown key")
        old = [c for c in ann(pre, rid, "corrections") if c != "H"]
        want = old + (["G8"] if rid in TEXT else []) + [c for c in ann(pre, rid, "corrections") if c == "H"]
        if ann(layer, rid, "corrections") != want:
            wrong.setdefault(rid, []).append("corrections")
        kept = list(ann(pre, rid, "flags"))
        for f in FLAGS_WITHDRAWN.get(rid, []):
            if kept.count(f) != 1:
                wrong.setdefault(rid, []).append("a withdrawn flag")
            else:
                kept.remove(f)
        if ann(layer, rid, "flags") != kept + FLAGS.get(rid, []):
            wrong.setdefault(rid, []).append("flags")
        if ann(layer, rid, "open_variants") != ann(pre, rid, "open_variants") + [stored_variant(v) for v in
                                                                                 OPEN_VARIANTS.get(rid, [])]:
            wrong.setdefault(rid, []).append("open_variants")
        if ann(layer, rid, "resolved_variants") != ann(pre, rid, "resolved_variants"):
            wrong.setdefault(rid, []).append("resolved_variants")
    named = set(TEXT) | set(OPEN_VARIANTS) | set(FLAGS_WITHDRAWN) | set(FLAGS)
    return {"records": out, "as_named": set(out) == named, "not_as_the_tables_say": wrong,
            "holds": set(out) == named and not wrong}


def _row_moves(before: list, after: list, names: tuple) -> list:
    return [{"page": a["page"], "label": a["label"], "class": a["class"], "unit": a["unit"],
             names[0]: a["outcome"], names[1]: b["outcome"], "layer_token": [a["layer_token"], b["layer_token"]],
             "why": b["why"]}
            for a, b in zip(before, after) if a != b]


def r736_census(layer737: dict, layer: dict, r737=None):
    """R736's census, run again with R736's own functions on R737's layer and on the new one (None when the site's
    copy of Younger's commentary is not on this machine). On R737's layer, with R737's reasons tried first, it must give
    what R737's report records: R736's committed rows but for R737's moved rows, which take the outcomes, tokens and
    reasons R737 recorded, the outcome counts of R737's report, and R736's dividers. On the new layer R738's reasons are
    tried first and then R737's: the rows that move must be CENSUS_MOVES, CR Zg 3 and IO Za 2 keep R737's reasons, no
    candidate may be left, and no divider's answer may move."""
    r737 = r737 or _R737
    r736 = _load_mod("r736_for_r738", "analysis/r736_younger_bullets_census.py")
    if not r736.COMMENTARY.is_dir():
        return None
    ident = r736.commentary_identity(r736.COMMENTARY)
    if (ident["files"], ident["sha256"]) != (r736.COMMENTARY_FILES, r736.COMMENTARY_SHA256):
        raise SystemExit(f"the commentary copy is not R736's pinned one: {ident}")
    committed = json.loads(R736_REPORT.read_text(encoding="utf-8"))["current"]
    recorded = json.loads(R737_REPORT.read_text(encoding="utf-8"))["r736_census"]
    loaded = r736.load_pages(r736.COMMENTARY, list(layer))
    leads = r736.r734_lead_records()
    saved = list(r736.EXPLAINED)
    try:
        r736.EXPLAINED[:0] = r737.CENSUS_REASONS
        before = _jsonable(r736.census(loaded["pages"], layer737, leads))
        r736.EXPLAINED[:] = saved
        r736.EXPLAINED[:0] = CENSUS_REASONS + r737.CENSUS_REASONS
        after = _jsonable(r736.census(loaded["pages"], layer, leads))
    finally:
        r736.EXPLAINED[:] = saved
    strip = lambda d: {k: v for k, v in d.items() if k != "note"}  # noqa: E731
    if not (len(committed["rows"]) == len(before["rows"]) == len(after["rows"])):
        raise SystemExit("R736's census finds another number of groups on R737's layer or on the new one")
    by = [dict(sorted(collections.Counter(r["outcome"] for r in x["rows"]).items())) for x in (before, after)]
    r737_moves = _row_moves(committed["rows"], before["rows"], ("r735", "r737"))
    reproduces = (r737_moves == recorded["rows_moved"] and by[0] == recorded["by_outcome"]["r737"]
                  and before["dividers"] == [strip(d) for d in committed["dividers"]])
    moved = [{"page": a["page"], "label": a["label"], "class": a["class"], "unit": a["unit"],
              "r737": a["outcome"], "r738": b["outcome"], "layer_token": [a["layer_token"], b["layer_token"]],
              "record": [a["record"], b["record"]], "match": [a.get("match"), b.get("match")],
              "keys_that_move": sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), "why": b["why"]}
             for a, b in zip(before["rows"], after["rows"]) if a != b]
    own = {e["why"] for e in r737.CENSUS_REASONS}             # the rows that hold R737's own reasons on its layer
    kept = [[b["page"], b["label"], b["outcome"]] for a, b in zip(before["rows"], after["rows"])
            if a["why"] in own and a == b]
    return {"commentary": ident, "reproduces_r737_on_r737_layer": reproduces,
            "groups": [len(before["rows"]), len(after["rows"])], "by_outcome": {"r737": by[0], "r738": by[1]},
            "rows_moved": moved,
            "rows_moved_as_recorded": sorted((m["page"], m["label"], m["r737"], m["r738"]) for m in moved)
            == sorted(CENSUS_MOVES),
            "r737_reasons_kept": kept,
            "candidates_on_the_new_layer": [r["page"] for r in after["rows"] if r["outcome"] == "CANDIDATE"],
            "dividers_checked": len(after["dividers"]), "dividers_equal": before["dividers"] == after["dividers"]}


def final_build(base: dict, pre: dict, layer: dict, pre_undo: dict, undo: dict, r710, r737=None):
    """The layer's text against PR #14's final build, with R735's census functions and R729's to R738's notes (None when
    the build is not on this machine): on R737's layer, with R737's notes, the records that differ are R737's; on the
    new layer they are those and step G8's records that did not differ before, each explained; G8's records' fields
    that differ are listed for both layers."""
    r737 = r737 or _R737
    r735 = r710.r735
    if not r735.final_build_present():
        return None
    build = r735.read_final_build(r735.FINAL_BUILD)
    notes_old = {**r735.notes_up_to(r710, True), **r737.NOTES}
    rounds_old = r735.SOURCE_ROUNDS + ("R737:",)
    old = r735.census(base, build, pre, pre_undo, notes_old, rounds_old)
    new = r735.census(base, build, layer, undo, {**notes_old, **NOTES}, rounds_old + ("R738:",))
    a, b = set(old["differs"]), set(new["differs"])
    return {"head": r735.FINAL_BUILD_HEAD, "sha256": r735.FINAL_BUILD_SHA256,
            "differs": [len(old["differs"]), len(new["differs"])],
            "equal": [old["equal_to_build"], new["equal_to_build"]],
            "differ_on_the_new_layer_only": sorted(b - a), "differ_on_r737_layer_only": sorted(a - b),
            "unexplained": new["unexplained"], "unexplained_on_r737_layer": old["unexplained"],
            "g8_records": {rid: {"r737": old["differs"].get(rid, {}).get("fields", []),
                                 "r738": new["differs"].get(rid, {}).get("fields", []),
                                 "explained_by": new["differs"].get(rid, {}).get("explained_by", [])}
                           for rid in sorted(TEXT)}}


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
    w("R738 -- LOST ELEMENTS OF COMPLEX SIGNS AND SKO ZC 1: STEP G8, AS DATA (post hoc)")
    w("=" * 78)
    w()
    w("DECISIONS  the user's answers of 2026-11-22, and the lead's decision of 2026-11-23:")
    for k, v in DECISIONS.items():
        w(f"  {k}: {v}")
    r710 = _load_mod("r710_for_r738", "analysis/r710_current_corpus.py")
    r731, r732, r735, r737 = r710.r731, r710.r732, r710.r735, r710.r737
    _, layer, log, *_ = r710.build()
    pre, pre_log = r710.build(with_r738=False)[1:3]                 # R737's layer
    undo, pre_undo = r735.h_undo(log.rows), r735.h_undo(pre_log.rows)
    layer_json = json.dumps(layer, ensure_ascii=False, indent=0) + "\n"           # R710's serialisation
    committed = CURRENT.exists() and CURRENT.read_text(encoding="utf-8") == layer_json
    layer_sha = hashlib.sha256(layer_json.encode("utf-8")).hexdigest()
    pre_sha = hashlib.sha256((json.dumps(pre, ensure_ascii=False, indent=0) + "\n").encode("utf-8")).hexdigest()
    pre_log_sha = hashlib.sha256(log_text(pre_log.rows).encode("utf-8")).hexdigest()
    if (pre_sha, pre_log_sha) != (PRE_R738_SHA256, PRE_R738_LOG_SHA256):
        raise SystemExit("R710's build(with_r738=False) is not R737's layer and change log")
    rows_g8 = [r for r in log.rows if r[1] == "G8"]
    w()
    w(f"STEP G8  {len(TEXT)} records, {len(rows_g8)} rows:")
    for rid, _, kind, locus, before, after, _ in rows_g8:
        w(f"  {rid:<8} {kind:<30} {locus:<32} '{before}' -> '{after}'")
    edit = g8_edit(pre, layer)
    w(f"         against R737's layer the text moves in {', '.join(edit['records_whose_text_moves'])} alone, in the "
      f"tokens named, in transliteratedWords, with glyphs, glosses and glyph strings kept: {edit['holds']}")
    if not edit["holds"]:
        raise SystemExit("step G8 moves something its table does not name")
    hr = step_h(pre_log.rows, log.rows, pre_log.held, log.held, r732.EDGE_REF)
    w(f"STEP H   R732's rule, unchanged: rows {hr['r737_rows']} -> {hr['r738_rows']}; gone {len(hr['gone'])}, added "
      f"{len(hr['added'])}, changed {len(hr['changed'])}; edge marks {len(hr['edge'])} (as recorded: "
      f"{hr['edge_as_recorded']}); inner losses as recorded: {hr['inner_losses_as_recorded']}; withheld marks "
      f"{hr['withheld'][0]} -> {hr['withheld'][1]} (the same marks: {hr['withheld_equal']}); G8's tokens marked or "
      f"held on either layer: {len(hr['g8_tokens_marked_or_held'])}")
    if (hr["gone"] or hr["added"] or hr["changed"] or not hr["edge_as_recorded"] or not hr["inner_losses_as_recorded"]
            or not hr["withheld_equal"] or hr["r738_rows"] != H_ROWS or hr["withheld"][1] != H_WITHHELD
            or hr["g8_tokens_marked_or_held"] or sorted(EDGE_ROWS_R738) != sorted(r737.EDGE_ROWS_R737)
            or sorted(INNER_LOSSES) != sorted(r737.INNER_LOSSES)):
        raise SystemExit("step H is not as recorded")
    w()
    ls_pre, ls = r735.lost_sign_census(pre), r735.lost_sign_census(layer)
    w(f"LOST SIGNS tokens with a [?] outside a complex sign: {ls_pre['tokens']} in {ls_pre['records']} records -> "
      f"{ls['tokens']} in {ls['records']} ({ls_pre['by_position']} -> {ls['by_position']}); uncounted gaps keep their "
      f"[?] and carry the flag: {ls['uncounted_gaps_hold']}")
    if not ls["uncounted_gaps_hold"] or ls_pre != ls:
        raise SystemExit("the lost-sign census moves, or an uncounted gap is not as recorded")
    gs_pre, gs = r735.glyph_string_census(pre), r735.glyph_string_census(layer)
    gs_moves = r735.glyph_string_moves(gs_pre, gs)
    w(f"GLYPH STRINGS parsedInscription equal to the concatenated glyph tokens / differs / empty: {gs_pre['equal']} / "
      f"{gs_pre['differs']} / {gs_pre['empty']} -> {gs['equal']} / {gs['differs']} / {gs['empty']}; "
      + "; ".join(f"{k.replace('_', ' ')}: {', '.join(v) or 'none'}" for k, v in gs_moves.items()))
    if gs_pre != gs:
        raise SystemExit("the glyph-string census moves")
    wc = r735.word_census(pre, layer)
    for name, label in (("standard", "standard damage filter (R687/R692/R698)"), ("r705", "R705's lexicon")):
        c = wc[name]
        w(f"WORDS    {label}: {c['types'][0]} types / {c['tokens'][0]} tokens -> {c['types'][1]} / {c['tokens'][1]}; "
          f"types lost: {', '.join(c['types_lost']) or 'none'}; gained: {', '.join(c['types_gained']) or 'none'}; "
          f"tokens moved: " + (", ".join(f"{t} {a} -> {b}" for t, (a, b) in c["tokens_moved"].items()) or "none"))
        if c["types_lost"] or c["types_gained"] or c["tokens_moved"]:
            raise SystemExit("the word census moves")
    raw = r735.translated_words_residue(base, layer, undo, r731)
    res = r735.translated_words_residue(base, layer, {**undo, **g8_undo()}, r731)
    res_pre = r735.translated_words_residue(base, pre, pre_undo, r731)
    out_of_step = sorted(rid for rid, rec in layer.items() if not in_step(rec))
    w(f"TRANSLATEDWORDS records out of step: {len(out_of_step)}; R735's residue on the new layer, which knows no step "
      f"G8: stale {raw['stale_in_place']} (G8's records that it sees; KH 8 is outside it, as step E changed its "
      f"length); with G8's four tokens set aside: {res['n_stale_in_place']} stale, the same census as on R737's layer: "
      f"{res == res_pre}; G8's glosses kept: "
      f"{all(t['gloss_kept'] for e in edit['edits'].values() for t in e['tokens'])}")
    if out_of_step or res["n_stale_in_place"] or res != res_pre or raw["stale_in_place"] != RESIDUE_SEES_G8:
        raise SystemExit("a record's token lists are out of step, or a gloss is stale")
    plus_pre, plus = lost_element_tokens(pre), lost_element_tokens(layer)
    added = sorted(set(plus) - set(plus_pre))
    w(f"LOST ELEMENTS tokens with '+[ ]': {len(plus_pre)} -> {len(plus)}; added: "
      + ", ".join(f"{rid} {i} {t}" for rid, i, t in added) + f"; none goes: {set(plus_pre) <= set(plus)}")
    if ((len(plus_pre), len(plus)) != LOST_ELEMENT_TOKENS or added != sorted(LOST_ELEMENT_ADDED)
            or not set(plus_pre) <= set(plus)):
        raise SystemExit("the tokens with '+[ ]' are not as recorded")
    w()
    ann_pre, ann = r735.annotation_counts(pre), r735.annotation_counts(layer)
    moves = annotation_moves(pre, layer)
    w(f"OPEN VARIANTS (R738: {sum(len(v) for v in OPEN_VARIANTS.values())} in {len(OPEN_VARIANTS)} record; not "
      f"applied):")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            w(f"  {rid:<8} {v['locus']}: {v['baseline']} (kept) / {v['alternative']} ({v['status']}); layer entry: "
              f"step {v['layer']['step']}, {' '.join(v['layer']['reading'])}")
    w("FLAGS WITHDRAWN (R737's, by their exact text): " + "; ".join(
        f"{rid} {f.split(':')[0]}" for rid, fl in sorted(FLAGS_WITHDRAWN.items()) for f in fl))
    w(f"LAYER    open variants {ann_pre['open_variants']} in {ann_pre['open_variant_records']} records -> "
      f"{ann['open_variants']} in {ann['open_variant_records']}; resolved {ann_pre['resolved_variants']} -> "
      f"{ann['resolved_variants']} (in {ann['resolved_variant_records']} records); flags {ann_pre['flags']} on "
      f"{ann_pre['flag_records']} records -> {ann['flags']} on {ann['flag_records']}; corrections "
      f"{len(pre_log.rows)} in {len(pre_log.by_rec)} records -> {len(log.rows)} in {len(log.by_rec)}")
    w(f"         the annotations move in {len(moves['records'])} records, those that R738's tables name, each as its "
      f"table says: {moves['holds']}")
    if not moves["holds"]:
        raise SystemExit(f"the annotations do not move as R738's tables say: {moves}")
    w(f"         R710's build sha256 {layer_sha[:16]}... (R737's layer {pre_sha[:16]}..., change log "
      f"{pre_log_sha[:16]}...); the committed layer is this build: {committed}")
    w()
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    cen = r736_census(pre, layer, r737)
    if cen is None:
        cen = prev.get("r736_census")
        w("R736'S CENSUS  the site's copy of Younger's commentary is not on this machine: the recorded values stand")
    elif (not cen["reproduces_r737_on_r737_layer"] or not cen["rows_moved_as_recorded"]
          or cen["candidates_on_the_new_layer"] or not cen["dividers_equal"]
          or cen["r737_reasons_kept"] != R737_REASONS_KEPT):
        raise SystemExit(f"R736's census on the two layers is not as recorded: {cen}")
    if cen:
        w(f"R736'S CENSUS  run again on both layers ({cen['groups'][1]} groups of the census's class, "
          f"{cen['dividers_checked']} dividers checked): on R737's layer, with R737's reasons, it gives what R737's "
          f"report records: {cen['reproduces_r737_on_r737_layer']}")
        w("         outcomes on R737's layer: " + ", ".join(f"{k} {v}" for k, v in cen["by_outcome"]["r737"].items()))
        w("         outcomes on the new layer: " + ", ".join(f"{k} {v}" for k, v in cen["by_outcome"]["r738"].items()))
        for m in cen["rows_moved"]:
            w(f"  {m['page']:<6} {m['label']:<5} {m['unit']:<16} {m['r737']} -> {m['r738']} (matcher "
              f"{m['match'][0]} -> {m['match'][1]}, record {m['record'][0]} -> {m['record'][1]})")
        w("         R737's reasons kept: " + ", ".join(" ".join(x for x in k if x) for k in cen["r737_reasons_kept"])
          + f"; candidates left: {', '.join(cen['candidates_on_the_new_layer']) or 'none'}; no divider's answer "
          f"moves: {cen['dividers_equal']}")
    fb = final_build(base, pre, layer, pre_undo, undo, r710, r737)
    if fb is None:
        fb = prev.get("final_build")
        w("FINAL BUILD  PR #14's final build is not on this machine: the recorded values stand")
    elif (fb["unexplained"] or fb["unexplained_on_r737_layer"] or tuple(fb["differs"]) != FINAL_BUILD_DIFFERS
          or fb["differ_on_r737_layer_only"] or fb["differ_on_the_new_layer_only"] != FINAL_BUILD_NEWLY_DIFFERING
          or not all("transliteratedWords" in v["r738"] for v in fb["g8_records"].values())):
        raise SystemExit(f"the layer against PR #14's final build is not as recorded: {fb}")
    if fb:
        w(f"FINAL BUILD  {fb['head']} (sha256 {fb['sha256'][:16]}...): the layer's text differs from it in "
          f"{fb['differs'][0]} records on R737's layer and in {fb['differs'][1]} on the new one; newly differing: "
          f"{', '.join(fb['differ_on_the_new_layer_only']) or 'none'}; unexplained: "
          f"{', '.join(fb['unexplained']) or 'none'}; G8's records' fields that differ: "
          + "; ".join(f"{rid} {', '.join(v['r737']) or 'none'} -> {', '.join(v['r738'])}"
                      for rid, v in fb["g8_records"].items()))
    w()
    for k, note in NOTES.items():
        w(f"NOTE {k}: {note['note']}")
    result = {"round": "r738", "post_hoc": True,
              "decisions": DECISIONS,
              "decided": "the user, 2026-11-22 (SKO Zc 1); the lead, 2026-11-23, on the user's answer that left the "
                         "token form to the lead (KH 8 .3, MA 6 a.1, c.1, c.2)",
              "text": TEXT, "open_variants": OPEN_VARIANTS, "flags_withdrawn": FLAGS_WITHDRAWN,
              "withdrawn_because": WITHDRAWN_BECAUSE, "resolved_variants": RESOLVED_VARIANTS,
              "layer_updates": LAYER_UPDATES, "note_checks_superseded": NOTE_CHECKS_SUPERSEDED,
              "resolution_updates": RESOLUTION_UPDATES, "flags": FLAGS, "notes": NOTES,
              "census_reasons": CENSUS_REASONS, "census_moves": CENSUS_MOVES,
              "edge_rows": EDGE_ROWS_R738, "inner_losses": INNER_LOSSES,
              "g8_rows": [list(r) for r in rows_g8],
              "g8_records": {rid: {f: layer[rid].get(f) for f in TEXT_FIELDS} for rid in sorted(TEXT)},
              "g8_edit": edit, "step_h": hr,
              "lost_signs": {"r737": ls_pre, "r738": ls},
              "glyph_strings": {"r737": gs_pre, "r738": gs, "moves": gs_moves},
              "word_census": wc,
              "translated_words": {"residue": res, "residue_without_g8_set_aside": raw["stale_in_place"]},
              "lost_element_tokens": {"r737": plus_pre, "r738": plus, "added": added},
              "annotations": {"r737": ann_pre, "r738": ann, "moves": moves},
              "corrections": {"r737": [len(pre_log.rows), len(pre_log.by_rec)],
                              "r738": [len(log.rows), len(log.by_rec)]},
              "r736_census": cen, "final_build": fb,
              "layer": {"sha256": layer_sha, "committed": committed, "r737_sha256": pre_sha,
                        "r737_changelog_sha256": pre_log_sha, **ann},
              "input_hashes": {"baseline": text_sha(BASELINE),
                               "r738_module": text_sha(ROOT / "analysis" / "r738_lost_elements_errata.py")}}
    result = _jsonable(result)                                            # tuples as lists, as the report stores them
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
