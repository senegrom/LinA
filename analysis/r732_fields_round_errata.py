"""
R732 -- R731'S OPEN LEADS AND THE TWO CENSUSES IT DID NOT DO, AS DATA: LOST SIGNS, READINGS, GLYPH STRINGS (post hoc)
=====================================================================================================================

Why. R731 left leads: lost signs that the record writes as a sign, a break, a bare lacuna token or nothing; readings both
editions print against the record's sign (HT Zd 157+156's NE, TL Za 1's SI, the sheep and goat logograms); errors that
live only in the glyph strings; erased text that step H writes as a break; text that is not Linear A; and the two
censuses R731 did not do (GORILA's normalised copies, divider by divider, and GORILA V's sign groups across lines). Five
investigations (lost signs; glyph strings; readings; erasures and records hygiene; the two censuses), a synthesis
(twenty change groups R732-01..20), the user's decisions of 2026-10-21 (Q1-Q6, all as recommended, and two additions
from the sign-reader collation) and six sceptics (143 items confirmed, 14 corrected, 2 refuted) decide how the current
corpus treats them. This module records the outcome as data. R710's build applies it behind build(with_r732): it forks
after step G3 (a copy runs R731's tail exactly as before, which gives the inherited annotations), then runs step G4,
R732's step H (R731's rule with R732-04's edge marks on lost-sign tokens) and R732's annotation pass.

What is recorded.
  TEXT (step G4, after G3 and before H), 87 records in R731's format: each names the R732 change groups, the earlier
    steps that touched it and the tokens its edits expect; glyph strings change by named fragments that occur exactly
    once (an empty parsedInscription is set only where it is empty); every record ends with its three token lists in
    step.
    R732-01  readings both editions print against the record's sign: HT Zd 157+156 (NE twice; HT Zd 157's word-final
             *319), TL Za 1 (the SI the token dropped), HT 17 (*164 for a private-use code point; 38 for 37), ZA 22 (7
             for 6, GORILA V 79's corrigendum).
    R732-02  the sheep and goat logograms that contradict GORILA V 176-178 and Younger (19 tokens in 15 records), and THE
             tab.4's two signs, where Boulotis 2008 (the record's source) reads OVIS (the sceptics' correction adds the
             first line's 21m).
    R732-03  lost signs both editions print that the record writes as a sign, a break or nothing: HT 115b .4, HT 62 .1,
             KN Za 18's last group and KN Za 19 (set apart), HT 49a .3 (not KI) and .6 (not *370), HT 6b .2-3 (not RE),
             TY 2 .2a and .4.
    R732-05  signs and sign groups the editions set apart and the record joins: KN Zc 6, HT 96a, PH(?)31b, KH 97a, THE
             Zb 13.
    R732-06  line breaks no source prints: HT Zd 157+156 (one line), TL Za 1 (after U-NA-KA-NA-SI).
    R732-07  erased text: HT 10a (10, the 4 erased), KH Wc 2123 (the whole inscription), KH 99 and THE Zb 3 (an erasure,
             not a break).
    R732-08  numerals, order and transliteration not in the sources: THE Zb 13's second 120, PS Za 2's '6', HT 111b's
             order, KH 79's transliteration written in glyphs.
    R732-09  glyph-string errors (lines filed under the wrong record, dividers, single signs, duplicates, an empty
             parsedInscription); the two refuted items (KO(?) Zf 2, PH Zb 5) are open variants instead.
    R732-10  U+10762 (A802) and U+10760 (A800) where both editions read RA and TE (decision Q6 A).
    R732-11  the lost-sign rule (decision Q1 A): bracket-only lacuna tokens join their [?] token (11 in 10 records); one
             [?] per lost sign where the editions agree on the count (10 places in 9 records, ARKH 4a by the sceptics'
             correction, and with decision Q3 a Younger's counts at IO Za 11 and IO Za 12).
    R732-12  glyph strings (decision Q2 A): parsedInscription completes the site's lost-sign notation (HT 29, PH 1a, HT
             62+73 .3, HT 93a, HT 115b), drops PH(?)31a's divider glyph, and drops the text the token lists no longer
             hold; the transcription keeps the site's physical text.
    R732-13  post-GORILA records that misrender Younger's notation (decision Q3 a): KAM Zb 1, SY Zb 7, HT Zb 162.
    R732-14  TY 2 in GORILA V's structure, group | logogram | numeral (decision Q5 A), with the lost signs both editions
             print (four positions, by the sceptics' correction).
    R732-15  text that is not Linear A (decision Q4 A): SAM Wa 1's Hieroglyphic seal impression and Younger's supplement,
             PH 28b's graffito.
  Step H (R732-04, with the sceptics' correction): R731's rule, and a token whose only damage mark is a lost sign's [?]
    takes ']' / '[' where its glyph starts / ends with a lacuna that the [?] does not account for (edge_marks(); every
    other part on R731's wide line for multi-sign tokens). 615 rows; 10 come from the edge marks.
  OPEN_VARIANTS: readings the pages do not settle (R732-16, R732-17, TY 2's seven, the refuted KO(?) Zf 2 and PH Zb 5,
    MA 6a's 35 against Younger's 45).
  RESOLVED_VARIANTS: R654's HT 10a variant (14/104; the layer reads 10) and HT 17 variant (37/38; the layer reads 38),
    which step G4 settles.
  LAYER_UPDATES: KH 7a's inherited R730 variant, whose 'layer' reading the edge mark rewrites.
  FLAGS (R732-18 and the decisions): HT Zd 157+156, KN Wc 43, MI 2, PH 28b, PYR Wc 4, PYR Zb 5, PK Zb ?, SAM Wa 1 and
    KH 79 (a duplicate of KH 79+89's signs).
  NOTES (R732-19): the lost-sign rule, punctuation, mirrored signs, the OVIS label, the editions' alternatives, glyph
    strings, the two censuses, records hygiene, the erasure census, step H, TY 2, what R732 supersedes, where the layer
    and PR #14's build differ on purpose, and leads.
Census (main()): the baseline-anchored guards; the G4 rows; step H on R731's layer and on R732's (the rows that go and
  come with G4, the edge marks, the withheld marks by label, the inner losses); the bare-lacuna, glyph-string and
  animal-logogram censuses on both layers; the translatedWords residue; the two censuses of GORILA (the normalised-copy
  divider census and the line-range census, LINA_R732_INPUTS) mapped onto the new layer; every record whose text
  differs from PR #14's build (LINA_PR14_BUILD), each explained. main() reads build(), build(with_r732=False) (R731's
  layer) and the change logs of both. The report records this module's text sha256 (input_hashes), so that its test
  fails when the report is older than the tables.

Claim ceiling. Errata of the digital transcription against its printed editions and its own fields, writing conventions
the user decided, and bookkeeping of open variants. No reading, value, name or affiliation beyond the listed,
individually sourced corrections. GORILA (© École française d'Athènes) is cited by page; no image is committed. Post hoc:
nothing here was pre-registered.
Usage: r732_fields_round_errata.py (the PR build is read from LINA_PR14_BUILD, default
data/intake/local/lineara_pr14/LinearAInscriptions.js; the investigators' census tables from LINA_R732_INPUTS, default
data/intake/local/r732, its I5_censuses folder; each is used when it exists, and the recorded values stand where it is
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
OUT_DIR = ROOT / "reports" / "r732"
OUT_JSON = OUT_DIR / "fields_round_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r732_fields_round_errata_results.txt"
BUILD = Path(os.environ.get("LINA_PR14_BUILD", ROOT / "data" / "intake" / "local" / "lineara_pr14" /
                            "LinearAInscriptions.js"))
BUILD_SHA256 = "2e191de5846ce51a087f9f44ce06536b2c05f381477691522c56fcd6a48a1a3f"     # R728's build of PR #14
INPUTS = Path(os.environ.get("LINA_R732_INPUTS", ROOT / "data" / "intake" / "local" / "r732"))
DIVIDER_CENSUS_TSV = INPUTS / "I5_censuses" / "lead1_normalised_divider_census.tsv"
LINE_RANGE_TSV = INPUTS / "I5_censuses" / "lead2_line_range_census_final.tsv"
LISTS = ("words", "transliteratedWords", "translatedWords")
WT = ("words", "transliteratedWords")
TL = ("transliteratedWords",)
TLTR = ("transliteratedWords", "translatedWords")
STRINGS = ("parsedInscription", "transcription")
TEXT_FIELDS = LISTS + STRINGS
NL = "\n"
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
# syllabograms (lineara.xyz's labels and code points, as the layer stores them)
A, AU, DA, DE, DI, DU = "\U00010607", "\U00010644", "\U00010600", "\U00010626", "\U00010606", "\U0001062C"
I, JA, JU, KA, KE, KI, KU = "\U0001061A", "\U00010631", "\U00010636", "\U0001063E", "\U00010625", "\U00010638", "\U00010642"
MA, ME, MI, NA, NE, NI = "\U00010641", "\U0001060B", "\U0001063B", "\U00010605", "\U00010617", "\U0001061D"
PA, PI, PU, QI = "\U00010602", "\U00010622", "\U0001062B", "\U0001060F"
RA, RE, RI, RU, SA, SE, SI, SU = ("\U00010634", "\U00010619", "\U0001062D", "\U00010618", "\U0001061E", "\U00010608",
                                  "\U00010624", "\U00010632")
TA, TE, TI, TU, U, WA, WI = "\U00010633", "\U00010603", "\U00010620", "\U00010639", "\U00010609", "\U0001062E", "\U00010623"
# signs written by number and logograms
X21F, X21M, CAP, X22F, X22M = "\U00010610", "\U00010611", "\U00010612", "\U00010613", "\U00010614"
X34, X164, X180, X301, X304 = "\U0001061F", "\U00010650", "\U00010652", "\U00010655", "\U00010658"
X309, X309B, X309C = "\U0001065D", "\U0001065E", "\U0001065F"                # A 309a, b, c (labels *309, *309B, *309C)
X316, X317, A319, X323, X344, X370 = "\U00010668", "\U00010669", "\U0001066B", "\U0001066F", "\U00010684", "\U0001069E"
VIR, GRA, VIN, CYP = "\U00010647", "\U00010649", "\U0001064D", "\U00010657"
X401VAS, A651, QISI, KIMU = "\U000106A1", "\U00010729", "\U000106BD", "\U000106D6"   # *401VAS, *401+RU, QI+SI, KI+MU
VIR313B, GRAE, GRAKL, A588 = "\U000106EA", "\U000106F4", "\U000106F7", "\U000106FB"   # VIR+*313b, GRA+E, GRA+K+L, VIN+TE
OLEKI, CYPD = "\U00010713", "\U00010719"                                            # OLE+KI, CYP+D
A800, A802, X810, X811 = "\U00010760", "\U00010762", "\U0001076D", "\U0001076E"     # the site's *800, *802, *810, *811
PUA = "\U000FD1EB"                                       # a private-use code point (HT 17's glyph token and string)
# fractions and numerals
FB, FD, FE, FF, FJ, FL, FL2 = ("\U00010741", "\U00010742", "\U00010743", "\U00010744", "\U00010746", "\U00010748",
                               "\U00010749")
N1, N2, N3, N4, N5, N6, N7, N8 = ("\U00010107", "\U00010108", "\U00010109", "\U0001010A", "\U0001010B", "\U0001010C",
                                  "\U0001010D", "\U0001010E")
N10, N20, N30, N40, N60, N100 = "\U00010110", "\U00010111", "\U00010112", "\U00010113", "\U00010115", "\U00010119"
HT62_LINE2 = LACUNA + DIVIDER + LACUNA + NA + GRA + N10 + N5 + FE + KA + KU + N4 + LACUNA   # HT 62+73 .2, the site's glyphs
USER21 = "the user's decision of 2026-10-21"


def both(old: str, new: str) -> dict:
    """The same fragment replacement in parsedInscription and transcription."""
    return {"parsedInscription": [(old, new)], "transcription": [(old, new)]}


def _ovis(kind: str, i: int, glyph_before: str, label_before: str, gloss_before: str, glyph_after: str,
          label_after: str, gloss_after: str) -> tuple:
    return (kind, LISTS, i, [(glyph_before, label_before, gloss_before)], [(glyph_after, label_after, gloss_after)])


def show(tokens: list) -> str:
    return " ".join(tokens).replace(DIVIDER, "DIVIDER")


_G5_176 = "GORILA V 176-178 (the index of 21, 21f, 21m, 22, 22f, 22m)"
_Y_OVIS = "Younger (OVISf, OVISm, CAPm)"
# ---------------------------------------------------------------------------- step G4: the text corrections
# R731's format: record -> changes: the R732 change ids; after_steps: the correction classes earlier steps logged for it
# (M aside), checked when G4 runs; edits: [(kind, fields, index, [before tuples], [after tuples])], one tuple entry per
# field, run in order, each index the one the lists have when the edit runs; strings: {field: [(old fragment, new
# fragment[, kind])]} (an empty old fragment sets a field that is empty; a fragment's own kind names its log row where
# the record's fragments belong to different change groups); string_kind: the log kind of the string rows whose fragment
# names none (default 'glyph_string'); ref: the sources, short; evidence: what they show.
TEXT = {
    # ---- R732-01, R732-06: readings both editions print against the record's sign; line breaks no source prints
    "HTZd157+156": {
        "changes": ["R732-01", "R732-06"], "after_steps": ["C", "G3"],
        "edits": [("sign_the_record_dropped_and_ne_read", LISTS, 1,
                   [(WI + JA + SU + MA + TI + TI, "WI-JA-SU-MA-TI-TI", "WI-JA-SU-MA-TI-TI"), (A319, "*319", "*904")],
                   [(WI + JA + SU + MA + TI + TI + A319, "WI-JA-SU-MA-TI-TI-*319", "WI-JA-SU-MA-TI-TI"),
                    (LACUNA + NE, "NE", "NE")]),
                  ("ne_read", LISTS, 5, [(A319, "*319", "*904")], [(NE, "NE", "NE")]),
                  ("line_break_removed", LISTS, 15, [(FE + FF, "³⁄₈", "³⁄₈"), (NL, NL, NL), (TA + JA, "TA-JA", "TA-JA")],
                   [(FE + FF, "³⁄₈", "³⁄₈"), (TA + JA, "TA-JA", "TA-JA")]),
                  ("line_break_removed", LISTS, 11, [(FE, "¹⁄₄", "¹⁄₄"), (NL, NL, NL), (A319, "*319", "*904")],
                   [(FE, "¹⁄₄", "¹⁄₄"), (A319, "*319", "*904")]),
                  ("line_break_removed", LISTS, 7, [(FJ, "¹⁄₂", "¹⁄₂"), (NL, NL, NL), (A319, "*319", "*904")],
                   [(FJ, "¹⁄₂", "¹⁄₂"), (A319, "*319", "*904")]),
                  ("line_break_removed", LISTS, 3, [(N1, "1", "1"), (NL, NL, NL), (NE, "NE", "NE")],
                   [(N1, "1", "1"), (NE, "NE", "NE")])],
        "strings": {"parsedInscription": [
            (TI + TI + A319 + N1 + NL + A319 + N1 + FJ + NL + A319 + N2 + FE + NL + A319 + N3 + FE + FF + NL + TA + JA,
             TI + TI + A319 + LACUNA + NE + N1 + NE + N1 + FJ + A319 + N2 + FE + A319 + N3 + FE + FF + TA + JA)]},
        "string_kind": "readings_and_line_breaks",
        "ref": "GORILA IV 133 (HT Zd 156, both copies ']NE 1 NE 1 J I 2 E I 3 E F TA JA K[', NE underdotted, one line) "
               "and 135 (HT Zd 157, facsimile, normalised and tabular copies 'WI JA SU MA TI TI I', one line); GORILA V 180 "
               "(24 at HT Zd 156 twice) and V 297 (class G 40-57-58-80-37-37-319 at HT Zd 157); Younger HT Zd 157+156 "
               "('• WI-JA-SU-MA-TI-TI-*319 [ ] NE 1 NE 1 J *319 2 E *319 3 EF TA-JA K [', one line); the record's "
               "transcription (NE twice, no line break)",
        "evidence": "Both editions read NE at HT Zd 156's first two entries and a word-final I (A 319) at the end of HT Zd "
                    "157; the record's transcription has the two NE. The token lists and parsedInscription write A319 "
                    "four times, one per numeral group, on five lines: the tabulation of M. Valério that Younger quotes in "
                    "his HT Zd 155 commentary, not either edition's text. Token 1 takes the final *319, the new token 2 "
                    "HT Zd 156's opening break and NE (GORILA ']NE', Younger '[ ] NE'; step H writes ]NE), token 5's *319 "
                    "becomes NE, and the four line breaks go (both editions print each graffito, and Younger the join, on "
                    "one line; the record has no break at their junction, P1). The joined token keeps its first part's "
                    "site gloss, WI-JA-SU-MA-TI-TI, as words the record splits do (R730-12; the sceptic's correction); the "
                    "two NE take the site's gloss of NE. The tokens go from 19 to 15; the transcription already reads "
                    "HT Zd 156's NE and is one line"},
    "TLZa1": {
        "changes": ["R732-01", "R732-06"], "after_steps": [],
        "edits": [("line_break_and_sign_the_token_dropped", LISTS, 7,
                   [(NL, NL, NL), (U + NA + KA + NA + LACUNA, "U-NA-KA-NA", "U-NA-KA-NA")],
                   [(U + NA + KA + NA + SI + LACUNA, "U-NA-KA-NA-SI", "requesting"), (NL, NL, NL)])],
        "strings": {},
        "ref": "GORILA IV 59 (both copies 'b JA SA SA RA ME  U NA KA NA SI[' with NA and SI underdotted, 'c ]-NA MA SI "
               "RU['); GORILA V 167 (10-06-77-06-41, class D, at TL Za 1b); Younger TL Za 1 ('b: JA-SA-SA-RA-ME • "
               "U-NA-KA-NA-[SI', 'c: I-PI]-NA-MA SI-RU-[TE'); the record's parsedInscription and transcription ('... U NA "
               "KA NA SI LACUNA NL LACUNA NA MA ...')",
        "evidence": "Both editions end face b with U-NA-KA-NA-SI (GORILA reads SI, Younger restores it) and begin face c "
                    "with ]-NA-MA, and the record's glyph strings hold SI and break the line after it; the token lists "
                    "drop SI and break the line before U-NA-KA-NA. The token takes SI (glyph U NA KA NA SI LACUNA), the "
                    "line break moves after it, and translatedWords takes the site's gloss of U-NA-KA-NA-SI ('requesting': "
                    "IO Za 2, IO Za 9, KO Za 1, PK Za 27). Step H writes U-NA-KA-NA-SI[; RESTORED_SIGNS' tokens 9 and 10 "
                    "keep their indices. Younger's restored SI is an open variant (P4: no restoration is added)"},
    "HT17": {
        "changes": ["R732-01"], "after_steps": [],
        "edits": [("private_use_not_a_sign", LISTS, 0, [(RA + PUA + TI, "RA-" + PUA + "-TI", "RA-" + PUA + "-TI")],
                   [(RA + X164 + TI, "RA-*164-TI", "RA-*164-TI")]),
                  ("numeral_as_editions", LISTS, 5, [(N30 + N7, "37", "37")], [(N30 + N8, "38", "38")])],
        "strings": {"parsedInscription": [(RA + PUA + TI, RA + X164 + TI), (N30 + N7, N30 + N8, "numeral_as_editions")],
                    "transcription": [(N30 + N7, N30 + N8, "numeral_as_editions")]},
        "string_kind": "private_use_not_a_sign",
        "ref": "GORILA I 35 (.1 'RA *164 TI · TE · VIN 38', both copies); GORILA V 239 (60-164a-37 at HT 17.1); Younger "
               "HT 17 ('.1 RA-*164a-TI • TE • VIN 38'); the record's transcription (AB164)",
        "evidence": "words, parsedInscription, transliteratedWords and translatedWords hold U+FD1EB, a private-use code "
                    "point, as the middle sign of RA-?-TI; the transcription has AB164 (U+10650), and GORILA (both copies, "
                    "V 239's index) and Younger read *164. The token and parsedInscription take AB164, transliteratedWords "
                    "RA-*164-TI and translatedWords the label (the site's gloss repeated the private-use character; P5). "
                    "The line's numeral is 37 in every field and 38 in both editions: it takes 38, which settles R654's "
                    "open variant R652-HT17 (37 / 38; RESOLVED_VARIANTS)"},
    # ---- R732-02: the sheep and goat logograms (GORILA V 176-178 and Younger against the record)
    "HT132": {
        "changes": ["R732-02"], "after_steps": ["C"],
        "edits": [_ovis("ovis_not_cap", 7, X22F, "*22F", "she-goat", X21F, "*21F", "ewe")],
        "strings": {"parsedInscription": [(DIVIDER + X22F + N20, DIVIDER + X21F + N20)]},
        "ref": "GORILA V 176 (21f at HT 132.2); GORILA I 229; Younger HT 132 ('.1-2 QA-RE-TO • OVISf 27'); the record's "
               "transcription (*21F)",
        "evidence": "GORILA V's index, GORILA I 229's copies and Younger read OVISf (AB 21f) after QA-RE-TO, as the "
                    "record's transcription does; the token lists and parsedInscription have *22F (CAPf). The token takes "
                    "*21F with the site's gloss of *21F, 'ewe' (a gloss follows an adopted reading, P5)"},
    "KN28a": {
        "changes": ["R732-02"], "after_steps": [],
        "edits": [_ovis("ovis_not_cap", 4, LACUNA + X22F, "*22F", "she-goat", LACUNA + X21F, "*21F", "ewe")],
        "strings": both(X22F, X21F),
        "ref": "GORILA V 177 (21f at KN 28a.2, class F ']21f'); GORILA I 263; Younger KN 28 ('a.2 ]OVISf 1[')",
        "evidence": "Both editions read OVISf where every field of the record has *22F; all five fields take *21F, "
                    "translatedWords 'ewe'"},
    "ZA26a": {
        "changes": ["R732-02"], "after_steps": [],
        "edits": [_ovis("ovis_not_cap", 4, LACUNA + X22F, "*22F", "she-goat", LACUNA + X21F, "*21F", "ewe")],
        "strings": {"parsedInscription": [(X22F, X21F)]},
        "ref": "GORILA V 176 (21f at ZA 26a.2); GORILA III 203; Younger ZA 26 ('a.2 ]OVISf 13'); the record's transcription",
        "evidence": "Both editions and the record's transcription read OVISf; the token lists and parsedInscription take "
                    "*21F, translatedWords 'ewe'"},
    "ZA26b": {
        "changes": ["R732-02"], "after_steps": [],
        "edits": [_ovis("ovis_not_cap", 0, LACUNA + X22F, "*22F", "she-goat", LACUNA + X21F, "*21F", "ewe")],
        "strings": {"parsedInscription": [(X22F, X21F)]},
        "ref": "GORILA V 176 (21f at ZA 26b.1); GORILA III 203; Younger ZA 26 ('b.1 ]OVISf 7'); the record's transcription",
        "evidence": "Both editions and the record's transcription read OVISf; the token lists and parsedInscription take "
                    "*21F, translatedWords 'ewe'"},
    "HT20": {
        "changes": ["R732-02"], "after_steps": [],
        "edits": [_ovis("cap_not_ovis", 11, X21M, "*21M", "ram", X22M, "*22M", "he-goat")],
        "strings": both(X21M, X22M),
        "ref": "GORILA V 178 (22m at HT 20.3) and V 71 (corrigenda to HT 20); GORILA I 37; Younger HT 20 ('.4 CAPm F')",
        "evidence": "Both editions read CAPm (AB 22m) where every field of the record has *21M (OVISm); all five fields take "
                    "*22M, translatedWords 'he-goat'"},
    "HT64": {
        "changes": ["R732-02"], "after_steps": [],
        "edits": [_ovis("cap_not_ovis", 11, X21M, "*21M", "ram", X22M, "*22M", "he-goat")],
        "strings": both(X21M, X22M),
        "ref": "GORILA V 178 (22m at HT 64.4); GORILA I 119; Younger HT 64 ('.4 CAPm 6')",
        "evidence": "Both editions read CAPm where every field of the record has *21M; all five fields take *22M, "
                    "translatedWords 'he-goat'"},
    "KNWc29": {
        "changes": ["R732-02"], "after_steps": [],
        "edits": [_ovis("cap_not_ovis", 0, X21M, "*21M", "ram", X22M, "*22M", "he-goat")],
        "strings": both(X21M, X22M),
        "ref": "GORILA V 178 (22m at KN Wc 29, underdotted); GORILA II 85; Younger KN Wc 29 ('CAPm')",
        "evidence": "Both editions read CAPm where every field of the record has *21M; all five fields take *22M, "
                    "translatedWords 'he-goat'"},
    "HT38": {
        "changes": ["R732-02"], "after_steps": ["G2"],
        "edits": [_ovis("ovis_not_cap", 11, CAP, "CAP", "goat", QI, "QI", "sheep")],
        "strings": both(CAP, QI),
        "ref": "GORILA V 176 (21, class A, at HT 38.2); GORILA I 73; Younger HT 38 ('.2 OVIS 3'); the label of KH Wc 2102 and "
               "PH Wc 44 (QI, 'sheep'; P2)",
        "evidence": "Both editions read the unmarked sheep logogram OVIS (AB 21) where every field of the record has CAP "
                    "(the unmarked goat, AB 22). All five fields take AB021 with the layer's label for the sign standing "
                    "alone, QI, and the site's gloss 'sheep', as at KH Wc 2102 and PH Wc 44 (NOTES['OVIS label (R732)'])"},
    "KHWc2063": {
        "changes": ["R732-02"], "after_steps": [],
        "edits": [_ovis("ovis_not_cap", 0, CAP, "CAP", "goat", QI, "QI", "sheep")],
        "strings": both(CAP, QI),
        "ref": "GORILA V 176 (21 at KH Wc 2063); GORILA III 138; Younger KH Wc 2063 ('OVIS 9['); the label of KH Wc 2102 "
               "and PH Wc 44 (QI, 'sheep'; P2)",
        "evidence": "Both editions read OVIS where every field of the record has CAP; all five fields take AB021, labelled "
                    "QI, glossed 'sheep' (NOTES['OVIS label (R732)'])"},
    "PH(?)31a": {
        "changes": ["R732-02", "R732-12"], "after_steps": ["G3"],
        "edits": [_ovis("ovis_not_cap", 12, X22F + LACUNA, "*22F", "she-goat", X21F + LACUNA, "*21F", "ewe")],
        "strings": {"parsedInscription": [(X22F, X21F), (DIVIDER + LACUNA + NE, LACUNA + NE)]},
        "ref": "GORILA V 176 (21f at PH(?) 31a.2.4,b.1); GORILA I 319; Younger PH(?) 31 ('a.2 OVISf [', 'a.3 •]+NE 1'); the "
               "record's transcription (*21F); R731-04 (the divider the token lists no longer hold)",
        "evidence": "Both editions and the record's transcription read OVISf at line .2, where the token lists and "
                    "parsedInscription have *22F: they take *21F, translatedWords 'ewe'. parsedInscription also drops "
                    "the divider glyph before NE, which renders Younger's bullet of a lost element (a.3 •]+NE; R731-04) "
                    "and which the token lists no longer hold (decision Q2 A); the transcription keeps the site's text "
                    "(the sceptic's correction)"},
    "PH(?)31b": {
        "changes": ["R732-02", "R732-05"], "after_steps": [],
        "edits": [_ovis("ovis_not_cap", 31, X22M, "*22M", "he-goat", X21M, "*21M", "ram"),
                  ("sign_and_logogram_apart", LISTS, 14, [(LACUNA + NE + X22M, "NE-*22M", "NE-*22M")],
                   [(LACUNA + NE, "NE", "NE"), (X22M, "*22M", "he-goat")])],
        "strings": {},
        "ref": "GORILA I 319 (b.3: ]NE, underdotted, in the word column, '22m 1' in the logogram column; b.5 OVISm, drawn as "
               ".3's last and .4's OVISm); GORILA V 180 (]24, class F, at PH(?) 31b.3), 178 (22m, class A [4], at PH(?) "
               "31b.2.3) and 177 (21m at PH(?) 31b.3.4.5); Younger PH(?) 31 ('b.3 ]NE | CAPm | 1', 'b.5 A-MI-DA-O | OVISm | "
               "1['); the record's parsedInscription and transcription (b.5 *21M); the sign-reader collation of "
               "2026-10-21 (" + USER21 + ")",
        "evidence": "At b.5 both editions read OVISm (AB 21m) where the token lists have *22M (the glyph strings already have "
                    "*21M): the token takes *21M, translatedWords 'ram'. At b.3 both editions set ]NE apart from the goat "
                    "logogram and GORILA V indexes them apart; the record joins them as one hyphenated token, which step "
                    "H wrote ]NE-*22M. They are written apart: ]NE (the site's gloss of NE) and *22M ('he-goat'), as "
                    "R730's twelve splits; step H writes ]NE. The tokens go from 33 to 34. The b.5 correction runs first, "
                    "at the index it has before the split"},
    "HT136a": {
        "changes": ["R732-02", "R732-09"], "after_steps": [],
        "edits": [_ovis("ovis_not_cap", 0, LACUNA + X22F, "*22F", "she-goat", LACUNA + X21F, "*21F", "ewe")],
        "strings": {"parsedInscription": [(LACUNA + X22F + N30, LACUNA + X21F + N30, "ovis_not_cap")],
                    "transcription": [(N20 + N3 + LACUNA + NL + LACUNA,
                                       X21F + N30 + LACUNA + NL + N20 + N3 + LACUNA + NL + LACUNA)]},
        "string_kind": "line_of_another_record",
        "ref": "GORILA I 233 ('.2 ]OVISf 30[' in both copies, '.3 ]23['); GORILA V 176 (21f, class A, at HT 136a.2); Younger "
               "HT 136 ('a.2 ]OVISf 30[', 'a.3 ]23['); HT 135b's transcription (the line '*21F 30 #')",
        "evidence": "The token lists and parsedInscription read *22F 30; GORILA, GORILA V's index and Younger read OVISf, "
                    "and so does the line the site's transcription filed under HT 135b ('*21F 30 #'), which HT 136a's "
                    "transcription lacks (it begins at line .3). The token takes *21F with the site's gloss 'ewe', and the "
                    "line returns to the transcription verbatim, before '23 # / #' (the sceptic's correction: the site's "
                    "line as it stands, with no lacuna added)"},
    "KH6": {
        "changes": ["R732-02", "R732-09"], "after_steps": [],
        "edits": [_ovis("cap_not_ovis", 19, LACUNA + X21M, "*21M", "ram", LACUNA + X22M, "*22M", "he-goat")],
        "strings": {"parsedInscription": [(LACUNA + X21M + N1, LACUNA + X22M + N1)],
                    "transcription": [(CYPD + AU + RE + TE, CYPD + FJ + AU + RE + TE)]},
        "ref": "GORILA III 27 ('.5 ]CAPm 1', '.7 ]CYP+D J AU RE TE · *306 1' in both copies); GORILA V 178 (22m at KH 6.5); "
               "Younger KH 6 ('.5 ] CAPm 1', '.6-7 PI-SA[ ]*303+D J', '.7 AU-RE-TE • *306 1'); the record's "
               "transcription (*22M)",
        "evidence": "Line .5's animal is CAPm in GORILA III 27, GORILA V 178's index, Younger and the record's "
                    "transcription; the token lists and parsedInscription have *21M: they take *22M, translatedWords "
                    "'he-goat'. The transcription drops the fraction J after line .7's CYP+D, which every other field and "
                    "both editions have; it gains it"},
    "ZA9": {
        "changes": ["R732-02", "R732-10", "R732-11"], "after_steps": ["A", "T"],
        "edits": [_ovis("ovis_not_cap", 25, X22F, "*22F", "she-goat", X21F, "*21F", "ewe"),
                  _ovis("ovis_not_cap", 21, X22F, "*22F", "she-goat", X21F, "*21F", "ewe"),
                  ("bracket_token_joined", LISTS, 15,
                   [(A + TA + NA + LACUNA, "A-TA-NA-[?]", "A-TA-NA"), (LACUNA, LACUNA, LACUNA)],
                   [(A + TA + NA + LACUNA + LACUNA, "A-TA-NA-[?]", "A-TA-NA")])],
        "strings": {"parsedInscription": [(JU + X22F, JU + X21F), (TE + X22F, TE + X21F)],
                    "transcription": [(LACUNA + A802 + QISI, LACUNA + RA + QISI), (SI + A802 + NL, SI + RA + NL),
                                      (WI + A802 + RE, WI + RA + RE)]},
        "ref": "GORILA III 167 (.2 ]-RA QI+SI 5[, .3 ]RO SI RA, '.4-5 A TA NA-[·] QI+SI 2', .5 [·]-MA JU OVISf 2, .6 WI RA RE "
               "MI TE OVISf 1); GORILA V 176 (21f at ZA 9.5.6) and 239-241 (sign 60 at ZA 9.2, .3, .6); Younger ZA 9 ('.4-5 "
               "A-TA-NA-[•] | OVIS+SI 2', '.5 [•]-MA-JU OVISf 2', '.6 WI-RA-RE-MI-TE OVISf 1'); the record's transcription "
               "(*21F twice)",
        "evidence": "Lines .5 and .6 end with OVISf in GORILA, GORILA V's index, Younger and the record's transcription; the "
                    "token lists and parsedInscription have *22F: they take *21F, translatedWords 'ewe' (R732-02). The "
                    "transcription writes A802 for the three RA of lines .2, .3 and .6, which every other field and both "
                    "editions read RA: it takes RA (R732-10, decision Q6 A). Token 16, a bare lacuna, is only the site's "
                    "closing bracket of A-TA-NA's lost sign (LACUNA DIVIDER LACUNA, where step A read the divider): its "
                    "glyph joins A-TA-NA-[?], and the tokens go from 27 to 26 (R732-11, decision Q1 A; the logogram edits "
                    "run first, at indices the join does not move)"},
    "ZA22": {
        "changes": ["R732-02", "R732-11", "R732-01"], "after_steps": ["A", "T"],
        "edits": [_ovis("ovis_not_cap", 18, X22F, "*22F", "she-goat", X21F, "*21F", "ewe"),
                  ("numeral_as_editions", LISTS, 14, [(LACUNA + N6, "6", "6")], [(LACUNA + N7, "7", "7")]),
                  _ovis("ovis_not_cap", 11, X22F, "*22F", "she-goat", X21F, "*21F", "ewe"),
                  ("bracket_token_joined", LISTS, 9, [(RA + LACUNA, "RA-[?]", "RA"), (LACUNA, LACUNA, LACUNA)],
                   [(RA + LACUNA + LACUNA, "RA-[?]", "RA")]),
                  _ovis("ovis_not_cap", 4, X22M, "*22M", "he-goat", X21M, "*21M", "ram"),
                  _ovis("ovis_not_cap", 2, LACUNA + X22F + LACUNA, "*22F", "she-goat", LACUNA + X21F + LACUNA, "*21F",
                        "ewe")],
        "strings": {"parsedInscription": [(LACUNA + X22F + LACUNA + NL, LACUNA + X21F + LACUNA + NL), (X22M, X21M),
                                          (LACUNA + X22F + N1, LACUNA + X21F + N1), (X22F + N100, X21F + N100),
                                          (LACUNA + N6, LACUNA + N7)],
                    "transcription": [(LACUNA + N6, LACUNA + N7)]},
        "ref": "GORILA V 176-177 (21f at ZA 22.1.3.5, 21m at ZA 22.2); GORILA III 199 ('.3 RA-[·] *22F 1[' in the tabular "
               "copy, the sign drawn as 21f); Younger ZA 22 ('.1 ]OVISf[', '.2 OVISm 1[', '.3 RA-[•] | OVISf | 1 [', '.5 "
               "OVISf 100['); the record's transcription (*21F *21M *21F *21F). Line .4: GORILA V 79 (corrigenda to III "
               "199, row ZA 22.4: the normalised copy adds a seventh unit, underdotted, to the six; tabular ']7', 7 "
               "underdotted) and Younger ZA 22 ('.4 DU-JU[ | 7[', 7 underlined), against GORILA III 199 ('.4 ]6') and "
               "every field of the record",
        "evidence": "Both editions and the record's transcription read OVISf at lines .1, .3 and .5 and OVISm at .2; the "
                    "token lists and parsedInscription have *22F and *22M: they take *21F and *21M, translatedWords "
                    "'ewe' and 'ram' (R732-02). Token 10, a bare lacuna, is only the site's closing bracket of RA's lost "
                    "sign: its glyph joins RA-[?], and the tokens go from 20 to 19 (R732-11). Line .4's numeral is 6 in "
                    "every field, GORILA III 199's reading; GORILA V 79's corrigendum reads 7 (the seventh unit "
                    "underdotted) and so does Younger (underlined): the token takes 7 (glyph LACUNA 7), translatedWords "
                    "'7', and both glyph strings take it (R732-01, R715's numeral class; the layer encodes no underdot). "
                    "The numeral edit runs before the join, at the index it has before it"},
    "THEtab.4": {
        "changes": ["R732-02"], "after_steps": [],
        "edits": [_ovis("ovis_not_cap", 3, LACUNA + CAP, "CAP", "goat", LACUNA + X21F, "*21F", "ewe"),
                  _ovis("ovis_not_cap", 0, LACUNA + CAP, "CAP", "goat", LACUNA + X21M, "*21M", "ram")],
        "strings": {"parsedInscription": [(LACUNA + CAP + N40, LACUNA + X21F + N40), (LACUNA + CAP + N7, LACUNA + X21M + N7)],
                    "transcription": [(LACUNA + CAP + N40, LACUNA + X21F + N40), (LACUNA + CAP + N7, LACUNA + X21M + N7)]},
        "ref": "Boulotis 2008 ('Oi pinakides Grammikis A apo to Akrotiri (THE 7-12)', the record's source papers/THE7.pdf; "
               "THE 7 = the layer's THE tab.4): p. 77 n. 26 (the reading A 306 of Boulotis 1998, 409, withdrawn), p. 78 "
               "(the lowest line: OVIS AB 21f with 46; the line before: the numeral 7 with an incomplete ideogram, very "
               "probably OVIS AB 21m, possibly CAPRA AB 22f or 22m) and the English summary; Younger THE tablet 4 ('a.3 "
               "]OVIS 7[', 'a.4 ]OVIS 46[', '3, 4. A306=OVIS')",
        "evidence": "The record's source reads a sheep on both lines, where every field of the record has CAP (AB022, the "
                    "unmarked goat): OVIS f with 46, and with 7 very probably OVIS m; Younger reads OVIS on both (after the "
                    "withdrawn A 306). Neither prints CAP. Token 3 takes *21F ('ewe') and token 0 *21M ('ram'), the "
                    "source's main readings (the sceptics' correction adds token 0); Younger's unmarked OVIS is an open "
                    "variant at both, and the source's 'possibly CAPRA' an alternative (NOTES['editions' alternatives "
                    "(R732)']). Not in GORILA"},
    # ---- R732-03: lost signs both editions print that the record writes as a sign, a break or nothing
    "HT115b": {
        "changes": ["R732-03", "R732-11", "R732-12"], "after_steps": [],
        "edits": [("lost_sign_not_written", TL, 23, [("A-I",)], [("A-I-[?]",)]),
                  ("lost_sign_count", TL, 23, [("A-I-[?]",)], [("A-I-[?]-[?]",)])],
        "strings": {"parsedInscription": [(I + LACUNA + N1, I + LACUNA + DIVIDER + LACUNA + N1)]},
        "string_kind": "lost_sign_notation_completed",
        "ref": "GORILA I 191 (normalised '.4 A I-[· ·] ! *306+MI ! KU TA[', tabular '.4 A I-[· ·] 1'; apparatus 'possibles "
               "mais assez douteux'); Younger HT 115 ('b.4 A-I-[••] 1'); the record's transcription (A I LACUNA DIVIDER "
               "LACUNA 1, the site's lost-sign notation)",
        "evidence": "Both editions print two lost signs joined to A-I by a hyphen, and the transcription writes the site's "
                    "lost-sign notation there; the token lists and parsedInscription have A I LACUNA only, so step A, "
                    "which reads parsedInscription, could not detect it, and step H wrote A-I[. The token takes step A's "
                    "form A-I-[?] (R732-03), then one [?] per lost sign, A-I-[?]-[?] (R732-11, decision Q1 A); the word "
                    "keeps its gloss and its glyph (labels count, P7). parsedInscription completes the site's notation "
                    "(R732-12, decision Q2 A), which breaks its equality with the concatenated glyph tokens; the "
                    "transcription is unchanged"},
    "HT62+73": {
        "changes": ["R732-03", "R732-09", "R732-11", "R732-12"], "after_steps": ["A", "T", "G3"],
        "edits": [("lost_sign_not_written", TL, 0, [("SA-RA",)], [("[?]-SA-RA",)]),
                  ("lost_sign_count", TL, 0, [("[?]-SA-RA",)], [("[?]-[?]-SA-RA",)])],
        "strings": {"transcription": [(VIN + LACUNA + NL + LACUNA + N10 + N8,
                                       VIN + LACUNA + NL + HT62_LINE2 + NL + LACUNA + N10 + N8)],
                    "parsedInscription": [(TI + LACUNA + DIVIDER + N6, TI + LACUNA + DIVIDER + LACUNA + N6)]},
        "ref": "HT 62 .1: GORILA I 117 (normalised '.1 [· ·]SA RA · TE · VIN[', tabular '.1 [· ·]SA RA ' TE ' VIN[') and "
               "GORILA V 197 ('[..]-31-60' at HT 62[+]73.1, one group, two lost signs); Younger HT 62[+]73 ('.1 "
               "[•-•]SA-RA • TE • VINa ['). Line .2: GORILA I 117 ('[·]-NA GRA 15 E KA KU 4[', both copies); Younger "
               "('.2 ][•]-NA GRA 15 E', '.2 KA-KU 4['); HT 61's transcription. Line .3: GORILA I 117 and V 73 ('*28B "
               "TI-[·] 6'); Younger ('.3 Ib-TI-[•] 6'); the record's transcription",
        "evidence": "Line .1: both editions open the line with two lost signs (GORILA V 197 attaches them to SA-RA as one "
                    "group; GORILA I's copies print no hyphen); the record writes a break (step H's ]SA-RA). The token "
                    "takes [?]-SA-RA (R732-03), then [?]-[?]-SA-RA (R732-11, decision Q1 A); the word keeps its gloss and "
                    "glyph. No edge mark is due: both editions open the line with '[' and print no ']'. Line .2, which the "
                    "token lists and parsedInscription hold and both editions print, is missing from the transcription "
                    "and stands in HT 61's: it returns verbatim between lines .1 and .3 (R732-09). Line .3: "
                    "parsedInscription completes the site's lost-sign notation, LACUNA DIVIDER LACUNA, which the "
                    "transcription has (R732-12, decision Q2 A)"},
    "KNZa18": {
        "changes": ["R732-03", "R732-11"], "after_steps": ["A", "T"],
        "edits": [("lost_sign_set_apart", LISTS, 5, [(JA + WA + LACUNA, "JA-WA-[?]", "JA-WA")],
                   [(JA + WA + LACUNA, "JA-WA", "JA-WA"), (LACUNA, "[?]", "[?]")]),
                  ("bracket_token_joined", LISTS, 2, [(LACUNA, LACUNA, LACUNA), (LACUNA + JA, "[?]-JA", "JA")],
                   [(LACUNA + LACUNA + JA, "[?]-JA", "JA")]),
                  ("lost_sign_count", TL, 2, [("[?]-JA",)], [("[?]-[?]-[?]-JA",)]),
                  ("lost_sign_count", TL, 0, [("[?]-JA",)], [("[?]-[?]-JA",)])],
        "strings": {},
        "ref": "GORILA IV 13 (both copies '][· ·]-JA ! [· · ·]-JA ! JA WA-[ ][·]['); Younger KN Za 18 ('][• •]-JA • [• • "
               "•]-JA • JA-WA-[ ] [•][')",
        "evidence": "Both editions print two lost signs before the first JA, three before the second, and after JA-WA a "
                    "break, then a lost sign between breaks apart from the word. Step A wrote JA-WA-[?]: the lost sign is "
                    "set apart as its own token [?] and JA-WA keeps the break (step H writes JA-WA[; R732-03). Token 2, a "
                    "bare lacuna, is only the site's opening bracket of the second group's lost signs: its glyph joins "
                    "[?]-JA (R732-11). The counts follow both editions: [?]-[?]-JA and [?]-[?]-[?]-JA (decision Q1 A); "
                    "the glosses stay JA. The record keeps 6 tokens"},
    "KNZa19": {
        "changes": ["R732-03"], "after_steps": ["A", "T"],
        "edits": [("lost_sign_set_apart", LISTS, 0, [(LACUNA + KE + JU + MI + LACUNA, "KE-JU-MI-[?]", "KE-JU-MI")],
                   [(LACUNA + KE + JU + MI + LACUNA, "KE-JU-MI", "KE-JU-MI"), (LACUNA, "[?]", "[?]")])],
        "strings": {},
        "ref": "GORILA IV 15 (both copies '.1 ]-KE JU MI[ ][·]['); Younger KN Za 19 ('.1: ]-KE-JU-MI[ ][•][')",
        "evidence": "Both editions print KE-JU-MI between breaks and, apart from it, a lost sign between breaks; step A "
                    "wrote KE-JU-MI-[?]. The lost sign is set apart as its own token [?]; KE-JU-MI keeps its glyph, and "
                    "step H writes ]KE-JU-MI[ (R731's rule). 5 tokens become 6"},
    "HT49a": {
        "changes": ["R732-03"], "after_steps": ["A", "T"],
        "edits": [("lost_sign_not_a370", LISTS, 29, [(X370, "*370", "*370")], [(LACUNA, "[?]", "[?]")]),
                  ("illegible_sign_follows_editions", LISTS, 13, [(SU + KI + LACUNA, "SU-KI", "SU-KI")],
                   [(SU + LACUNA + LACUNA, "SU-[?]", "SU-[?]")])],
        "strings": {"parsedInscription": [(NL + X370 + N1, NL + LACUNA + N1),
                                          (SU + KI + LACUNA, SU + LACUNA + LACUNA, "illegible_sign_follows_editions")],
                    "transcription": [(N1 + X370 + N1, N1 + LACUNA + N1),
                                      (SU + KI + LACUNA, SU + LACUNA + LACUNA, "illegible_sign_follows_editions")]},
        "string_kind": "lost_sign_not_a370",
        "ref": "GORILA V 72 (corrigenda to I 93, row HT 49a.6: '[·]' in both copies; apparatus: a U-like sign and a second "
               "shape, 'difficiles'); GORILA I 93 (a U-like sign, underdotted, in the logogram column); GORILA V 310 (370 "
               "only at HT Wa 1854); Younger HT 49 ('a.6 | | [•] | 1'). Line .3: GORILA V 72 (corrigenda to I 93, row HT "
               "49a.3: normalised 'SU-[·]', tabular 'SU-[·][', apparatus 'SU KI, SU TU et SU PU2 difficiles') against "
               "GORILA I 93's tabular '.3 SU KI[', which it supersedes; Younger HT 49 ('a.3 SU-[•][')",
        "evidence": "GORILA's corrigendum and Younger both print one illegible sign in line .6's logogram column; no source "
                    "reads A 370 there (GORILA V indexes 370 only at HT Wa 1854; the drawing's flag-headed stroke is the "
                    "shape the site encoded). The token takes step A's form for a lone illegible sign ([?], glyph LACUNA, "
                    "gloss '[?]'), as at HT 29 and HT 95b; both glyph strings take one LACUNA for the sign no edition "
                    "reads (P6). Line .3 is the same class: GORILA V 72's corrigendum replaces GORILA I 93's SU KI[ with "
                    "SU-[·][ (KI, TU and PU2 only as readings its apparatus calls 'difficiles'), and Younger prints "
                    "SU-[•][; the record's KI is GORILA I 93's superseded reading, as HT 6b's RE is only GORILA's "
                    "apparatus. Token 13 takes SU-[?] (glyph SU LACUNA LACUNA: the sign as one LACUNA, then the break's), "
                    "translatedWords follows the reading (P5) and both glyph strings take it (P6); step H's SU-KI[ row "
                    "goes (the notation writes no '[' after a final [?]). Line .7's TU-SU-PU2 agrees with V 72 and "
                    "Younger"},
    "HT6b": {
        "changes": ["R732-03", "R732-10"], "after_steps": [],
        "edits": [("illegible_sign_follows_editions", LISTS, 7, [(MA + RI + RE + I, "MA-RI-RE-I", "MA-RI-RE-I")],
                   [(MA + RI + LACUNA + I, "MA-RI-[?]-I", "MA-RI-[?]-I")])],
        "strings": {"parsedInscription": [(RI + RE + I, RI + LACUNA + I)],
                    "transcription": [(RI + RE + I, RI + LACUNA + I), (A802 + TI + SE, RA + TI + SE)]},
        "ref": "GORILA I 13 (tabular '.2-3 MA RI-[·]-I 3'; apparatus '.3 Signe 2, peut-être [RE] remodelé' and '.2-3 "
               "Peut-être MA RI RE I'; '.2 RA TI SE 1'); GORILA V 191, 220 and 263 (main entry 80-53-[.]-28 at HT 6b.2-3; "
               "80-53-27-28 only asterisked) and 239 (60-37-09 at HT 6b.2); Younger HT 6 ('b.2-3 MA-RI-[•]-I 3', 'b.2 "
               "RA-TI-SE 1')",
        "evidence": "Both editions' main readings have an illegible third sign; the record writes RE, which only GORILA's "
                    "apparatus offers ('peut-être'). The token takes MA-RI-[?]-I (glyph LACUNA for the sign), and both "
                    "glyph strings take the reading too (P6: where the site's strings hold a sign no edition reads, they "
                    "take the reading); translatedWords follows the reading, since the site's gloss spells the RE no "
                    "edition reads (P5). The transcription also writes A802 for the RA of RA-TI-SE, which every other "
                    "field and both editions read RA: it takes RA (R732-10, decision Q6 A)"},
    # ---- R732-03, R732-14: TY 2 in GORILA V's structure, with the lost signs both editions print
    "TY2": {
        "changes": ["R732-03", "R732-14"], "after_steps": ["E", "T"],
        "edits": [("sign_group_and_logogram_apart", LISTS, 33, [(LACUNA + X309B + RI + JU, "*309B-RI-JU", "*309B-RI-JU")],
                   [(LACUNA + RI + JU, "RI-JU", "RI-JU"), (X309B, "*309B", "*309B")]),
                  ("sign_group_and_logogram_apart", LISTS, 30, [(X309 + RI + WA + JU, "*309-RI-WA-JU", "*309-RI-WA-JU")],
                   [(RI + LACUNA + WA + JU, "RI-[?]-WA-JU", "RI-WA-JU"), (X309, "*309", "*309")]),
                  ("sign_group_and_logogram_apart", LISTS, 27, [(X309C + RU + KA, "*309C-RU-KA", "*309C-RU-KA")],
                   [(LACUNA + RU + KA, "[?]-RU-KA", "RU-KA"), (X309C, "*309C", "*309C")]),
                  ("sign_group_and_logogram_apart", LISTS, 24, [(X309C + DA + JU, "*309C-DA-JU", "*309C-DA-JU")],
                   [(DA + LACUNA + JU, "DA-[?]-JU", "DA-JU"), (X309C, "*309C", "*309C")]),
                  ("sign_group_and_logogram_apart", LISTS, 16, [(X309 + RI + JU + LACUNA, "*309-RI-JU", "*309-RI-JU")],
                   [(RI + JU, "RI-JU", "RI-JU"), (X309 + LACUNA, "*309", "*309")]),
                  ("sign_group_and_logogram_apart", LISTS, 12,
                   [(PA + DA + RU, "PA-DA-RU", "PA-DA-RU"), (X309 + JU + KI, "*309-JU-KI", "*309-JU-KI")],
                   [(PA + DA + RU + JU + KI, "PA-DA-RU-JU-KI", "PA-DA-RU-JU-KI"), (X309, "*309", "*309")]),
                  ("sign_group_and_logogram_apart", LISTS, 9, [(X309 + DA + PU + LACUNA, "*309-DA-PU", "*309-DA-PU")],
                   [(DA + PU + LACUNA, "DA-PU", "DA-PU"), (X309, "*309", "*309")]),
                  ("sign_group_and_logogram_apart", LISTS, 6, [(X309B + KI + PU, "*309B-KI-PU", "*309B-KI-PU")],
                   [(LACUNA + KI + PU, "[?]-KI-PU", "KI-PU"), (X309B, "*309B", "*309B")]),
                  ("sign_group_and_logogram_apart", LISTS, 0,
                   [(X309B + LACUNA + X34 + PU + PI, "*309B-*34-PU-PI", "*309B-*34-PU-PI")],
                   [(LACUNA + X34 + PU + PI, "[?]-*34-PU-PI", "*34-PU-PI"), (X309B, "*309B", "*309B")])],
        "strings": {"parsedInscription": [
            (LACUNA + X309B + RI + JU, LACUNA + RI + JU + X309B), (X309 + RI + WA + JU, RI + LACUNA + WA + JU + X309),
            (X309C + RU + KA, LACUNA + RU + KA + X309C), (X309C + DA + JU, DA + LACUNA + JU + X309C),
            (X309 + RI + JU + LACUNA, RI + JU + X309 + LACUNA), (PA + DA + RU + X309 + JU + KI, PA + DA + RU + JU + KI + X309),
            (X309 + DA + PU + LACUNA, DA + PU + LACUNA + X309), (X309B + KI + PU, LACUNA + KI + PU + X309B),
            (X309B + LACUNA + X34 + PU + PI, LACUNA + X34 + PU + PI + X309B)],
            "transcription": [(X309B + KI + PU, X309B + LACUNA + KI + PU, "lost_sign_not_written"),
                              (X309C + DA + JU, X309C + DA + LACUNA + JU, "lost_sign_not_written"),
                              (X309C + RU + KA, X309C + LACUNA + RU + KA, "lost_sign_not_written"),
                              (X309 + RI + WA + JU, X309 + RI + LACUNA + WA + JU, "lost_sign_not_written")]},
        "string_kind": "sign_group_and_logogram_apart",
        "ref": "GORILA V 76 (corrigenda to I 325, Tabulaire, rows .1a-.6b: the sign groups in the word column, 309a/b/c in "
               "the logogram column, then the numeral: '.1a [·]-34-PU-PI', '.2a [·]-KI?-PU', '.2b [·]-DA PU-[·]', '.3a "
               "PA-DA-RU-JU-KI', '.3b RI-[·]-JU', '.4 RI-DA-[·]-JU', '.5a RI RU KA', '.5b RI DA WA JU', '.6a ]RI-JU'); V 291 "
               "(309a, 309b, 309c only as isolated logograms, class A [4]; no ligature row); V 199 ([·]-34-50-39 at TY "
               "2.1); V 146 and 183 (03-01-26-65-67 at TY 2.3; 53-26-77 at TY 2.5); Younger TY 2 (ligatures: "
               "'*309b+[ ]-34-PU-PI', '*309b+[•]+KI+PU', '*309c+DA-[•]-JU', '*309c+[ ]-RU-KA', '*309a+RI+[ ]-WA-JU', ...); "
               "GORILA I 325 ('[ ]' at .5b); " + USER21 + " (Q5 A)",
        "evidence": "GORILA V separates every sign group from its 309 sign and numbers no complex sign of 309; Younger "
                    "writes ligatures; the record's hyphenated words, 309 first, are printed by neither. By the user's "
                    "decision Q5 A each group and its logogram are separate tokens in V 76's order (group | logogram | "
                    "numeral), as R730 split the tokens GORILA sets apart; .3a follows GORILA (PA-DA-RU-JU-KI | *309). "
                    "Both editions print a sign position the record lacks at four places: before KI (.2a), between DA "
                    "and JU (.4), before RU (.5a: GORILA RI, Younger '[ ]') and between RI and WA (.5b: GORILA DA, Younger "
                    "and GORILA I '[ ]'); the layer writes [?] at each (R732-03, and the sceptic's correction for .5a and "
                    ".5b), with GORILA's readings there as open variants. The groups keep the site's gloss of the group "
                    "without its 309 sign; the logograms take their labels. parsedInscription follows the token lists (9 "
                    "reorders); the transcription keeps the site's order and gains the four lacunae. 39 tokens become "
                    "47; step H's four rows on the old tokens go and it writes DA-PU[ and ]RI-JU"},
    # ---- R732-05: signs and sign groups the editions set apart and the record joins
    "HT96a": {
        "changes": ["R732-05"], "after_steps": [],
        "edits": [("signs_apart", LISTS, 21, [(X323 + X344, "*323-*344", "*323-*344")],
                   [(X323, "*323", "*323"), (X344, "*344", "*344")]),
                  ("signs_apart", LISTS, 14, [(X323 + X317, "*323-*317", "*323-*317")],
                   [(X323, "*323", "*323"), (X317, "*317", "*317")])],
        "strings": {},
        "ref": "GORILA I 157 (normalised '.3 ... *323 · *317 1', '.4 PI TA RA · 1 *323 *344 1'; tabular '.3 *323 ' *317 1', "
               "'.4 *323 *344 1'); GORILA V 298 (323, A [2], at HT 96a.3.4), 296 (317, A [4], at HT 96a.3) and 304 (344, A "
               "[4], at HT 96a.4): isolated signs, no group and no complex sign; Younger HT 96 ('a.3 *323 *317 1', 'a.4 "
               "*323 *344 1', both pairs in his logogram column, without a hyphen)",
        "evidence": "GORILA V indexes *323, *317 and *344 as isolated signs and lists no group or complex sign of them; "
                    "Younger writes both pairs as two logograms. The record joins each pair into one hyphenated token, "
                    "which every syllabic word filter counted as a word (R730-03's class). Each pair becomes two tokens; "
                    "translatedWords takes each sign's label (the site glosses *323 and *317 elsewhere by their labels; "
                    "*344 occurs only here). The glyph strings do not change. GORILA's divider at .3 is an open variant. "
                    "38 tokens become 40; step H's ]KU-MA-RO row moves from token 26 to 28"},
    "KNZc6": {
        "changes": ["R732-05"], "after_steps": [],
        "edits": [("groups_apart_at_line_break", LISTS, 0,
                   [(X34 + TI + RI + A + DI + DA + KI + TI + PA + KU, "*34-TI-RI-A-DI-DA-KI-TI-PA-KU",
                     "*34-TI-RI-A-DI-DA-KI-TI-PA-KU")],
                   [(X34 + TI + RI, "*34-TI-RI", "*34-TI-RI"),
                    (A + DI + DA + KI + TI + PA + KU, "A-DI-DA-KI-TI-PA-KU", "A-DI-DA-KI-TI-PA-KU")])],
        "strings": {},
        "ref": "GORILA IV 121 (normalised '.1 *34 TI RI', '.2 A DI DA KI TI PA KU · NI JA NU ''); GORILA V 199 (34-37-53 at "
               "KN Zc 6.1) and V 158 (08-07-01-67-37-03-81 at KN Zc 6.2); Younger KN Zc 6 ('*34-TI-RI A-DI-DA-KI-TI-PA-KU • "
               "NI-JA-NU • ...', the two apart; his note treats A-DI-DA-KI-TI-PA-KU as a word); the record's transcription "
               "(a line break after RI)",
        "evidence": "GORILA writes *34-TI-RI on line .1 and A-DI-DA-KI-TI-PA-KU at the start of line .2, and GORILA V "
                    "indexes them as two sign groups, not one across lines .1-2; Younger writes two words. The record "
                    "joins them in one token. Neither edition prints a divider between them, so none is added; the token "
                    "lists keep parsedInscription's lines. Both take their labels as glosses (neither occurs elsewhere). "
                    "8 tokens become 9; step H's row and R731's inner loss move from token 6 to 7. The line break no "
                    "source prints before NI-JA-NU is a lead (NOTES['leads (R732)'])"},
    "KH97a": {
        "changes": ["R732-05"], "after_steps": [],
        "edits": [("sign_groups_apart", LISTS, 0, [(LACUNA + RE + A + JA + LACUNA, "RE-A-JA", "RE-A-JA")],
                   [(LACUNA + RE, "RE", "RE"), (A + JA + LACUNA, "A-JA", "A-JA")])],
        "strings": {},
        "ref": "Andreadaki-Vlasaki and Hallager 2007, 8-9 (KH97.pdf, the first edition: '.1 ]RE , A-JA['; 'On side a there "
               "seems to be part of two sign groups'); Younger KH 97 ('.a1 ]RE A-JA ['); SigLA KH 97a (RE, A-JA, NA)",
        "evidence": "The first edition, Younger and SigLA set RE apart from A-JA; the record joins them, and step H wrote "
                    "]RE-A-JA[. They are written apart, ]RE and A-JA[ (the site's glosses RE and A-JA); 5 tokens become 6. "
                    "The first edition's comma is an open variant (Younger and SigLA print no divider)"},
    # ---- R732-08, R732-11, R732-05: THE Zb 13 (the record's own source, the first edition)
    "THEZb13": {
        "changes": ["R732-08", "R732-11", "R732-05"], "after_steps": [],
        "edits": [("numeral_not_in_edition", LISTS, 3, [(N100 + N20, "120", "120")], []),
                  ("lost_sign_count", TL, 2, [("KA-A-SI-TE",)], [("KA-A-SI-[?]-[?]-TE",)]),
                  ("signs_set_apart", LISTS, 0, [(QI + A588, "QI-VIN+TE", "QI-VIN+TE")],
                   [(QI, "QI", "sheep"), (A588, "VIN+TE", "wine")])],
        "strings": both(TE + N100 + N20, TE),
        "string_kind": "numeral_not_in_edition",
        "ref": "Karnava and Nikolakopoulou 2005, 219-221 and Fig. 4 (papers/THEZb13.pdf, the record's source: 'six visible "
               "signs and a numerical entry'; transnumeration ''21' '588' 120 77-08-41-[[•-•-04]]'; AB 21 'stands somewhat "
               "apart'; the distortion of the wet clay took up the space of two signs, whose remains are visible; the "
               "seventh sign TE 'although half-erased'); lineara.xyz's image map (the second 120's boxes on the distorted "
               "stretch)",
        "evidence": "The edition prints one numeral; the record's second 120, after TE, sits in the image map on the stretch "
                    "where the edition reads its two obliterated signs: it goes from the three lists and both glyph "
                    "strings (R732-08). The two signs inside the distortion are lost signs, not a scribal erasure: the "
                    "token writes them, KA-A-SI-[?]-[?]-TE (R732-11, decision Q1 A; labels count, the glyph keeps the "
                    "site's one lacuna, P7). QI and VIN+TE, which the edition quotes apart, are written apart with the "
                    "site's glosses 'sheep' and 'wine' (R732-05). 4 tokens stay 4; THE Zb 13 leaves R731's INNER_LOSSES"},
    # ---- R732-07: erased text
    "HT10a": {
        "changes": ["R732-07", "R732-12"], "after_steps": [],
        "edits": [("erased_text_removed", LISTS, 21, [(N10 + N4 + LACUNA, "14", "14")], [(N10, "10", "10")])],
        "strings": {"parsedInscription": [(N10 + N4 + LACUNA, N10)]},
        "ref": "GORILA I 21 (normalised and tabular '.3 U *325 ZA 10 [[4[ ]]', the lacuna inside the erasure brackets); "
               "Younger HT 10 ('a.3 U-*325-ZA 10 [[4 []]', the erasure brackets drawn as images)",
        "evidence": "Both editions print 10 on line .3 with an erased 4 whose break lies inside the erasure; every field of "
                    "the record merges them into 14. Step E's class (HT 34 37 -> 30, HT 46b 6 -> 2): the token takes 10 "
                    "(glyph 10; the erased 4 and its lacuna go), translatedWords '10', and parsedInscription drops the "
                    "erased text (decision Q2 A; the transcription keeps it). R654's variant R652-HT10A (14 / 104) is "
                    "superseded: the layer reads neither (RESOLVED_VARIANTS). Younger's erasure of lines .2a-.3 is an open "
                    "variant (GORILA prints them live)"},
    "KHWc2123": {
        "changes": ["R732-07", "R732-12"], "after_steps": [],
        "edits": [("erased_text_removed", LISTS, 0, [(X810 + PI + KA, "*810-PI-KA", "*810-PI-KA")], [])],
        "strings": {"parsedInscription": [(X810 + PI + KA, "")]},
        "ref": "Andreadaki-Vlasaki and Hallager 2007, 13-14 and Fig. 5 (KH97.pdf, the first edition: 'Attempt to erase signs "
               "before impressions'; '[[A 373 , AB 39-77 (PI-KA)]]'); Younger KH Wc 2123 ('[[ bird {*373} PI-KA ]]', the "
               "brackets drawn as images); not in GORILA",
        "evidence": "The first edition and Younger agree that the whole inscription is erased; by steps B and E (HT 86b's "
                    "and MA 4b's erased faces) the token goes and the record keeps empty token lists; parsedInscription "
                    "drops the text (decision Q2 A), the transcription keeps the site's glyphs. Even live it would be two "
                    "items (the bird sign, perhaps a logogram, A 373 for the site's *810, and PI-KA). The syllabic word "
                    "lists lose the hapax *810-PI-KA"},
    "KH99": {
        "changes": ["R732-07", "R732-12"], "after_steps": [],
        "edits": [("erased_text_removed", WT, 0, [(LACUNA + PA + RI + DE + LACUNA, "PA-RI-DE")],
                   [(LACUNA + PA + RI + DE, "PA-RI-DE")])],
        "strings": {"parsedInscription": [(LACUNA + PA + RI + DE + LACUNA, LACUNA + PA + RI + DE)]},
        "ref": "Andreadaki-Vlasaki and Hallager 2007, 10-11 and Fig. 3 (KH97.pdf; the paper's KH 98: '.1 ]PA-RI-DE [[•]]'; "
               "'The last sign in line 1 is erased and difficult to read'); Younger KH 99 ('old number KH 98': ']PA-RI-DE "
               "[[•]]', the brackets drawn as images); SigLA KH 99 (occ 4, an erasure)",
        "evidence": "The first edition, Younger and SigLA read PA-RI-DE, then apart an erased sign; no break is printed after "
                    "DE. The site's trailing lacuna renders the erased sign, and step H wrote ]PA-RI-DE[: by the erasure "
                    "convention the lacuna leaves the glyph token and parsedInscription (decision Q2 A), and step H writes "
                    "]PA-RI-DE. translatedWords keeps PA-RI-DE"},
    "THEZb3": {
        "changes": ["R732-07", "R732-12"], "after_steps": [],
        "edits": [("erased_text_removed", WT, 0, [(A + NE + LACUNA, "A-NE")], [(A + NE, "A-NE")])],
        "strings": {"parsedInscription": [(A + NE + LACUNA, A + NE)]},
        "ref": "GORILA IV 103 (both copies 'A NE [[      ]]', empty double brackets, no break; apparatus 'NE en partie "
               "effacé'); Younger THE Zb 3 ('A-NE[[ ]]')",
        "evidence": "Both editions print an empty erasure after A-NE, not a break; the site's lacuna renders it and step H "
                    "wrote A-NE[. As at KH 99 the lacuna leaves the glyph token and parsedInscription, and A-NE becomes a "
                    "clean two-sign word (a hapax). The partly effaced NE stays live, as THE Zb 13's half-erased TE does"},
    # ---- R732-08: numerals, order and transliteration not in the sources
    "PSZa2": {
        "changes": ["R732-08", "R732-10"], "after_steps": [],
        "edits": [("estimate_not_a_numeral", LISTS, 4, [(LACUNA + N6 + LACUNA + JA + TI, N6 + "-JA-TI", N6 + "-JA-TI")],
                   [(LACUNA + JA + TI, "JA-TI", "JA-TI")])],
        "strings": {"parsedInscription": [(LACUNA + N6 + LACUNA + JA, LACUNA + JA)],
                    "transcription": [(LACUNA + N6 + LACUNA + JA, LACUNA + JA),
                                      (SA + SA + A802 + ME, SA + SA + RA + ME, "sign_read_ra")]},
        "string_kind": "estimate_not_a_numeral",
        "ref": "GORILA IV 54 ('.2 TA NA I *301 TI · [   ]JA TI · JA SA SA RA ME ·', tabular the same; apparatus 'Trace d'un "
               "signe dans la cassure à droite'); GORILA V 240 (57-31-31-60-13 at PS Za 2.2: RA, R732-10); Younger PS Za 2 "
               "('.2 TA-NA-I-*301-TI • [ 6? ]-JA-TI • JA-SA-SA-RA-ME •')",
        "evidence": "Every field writes the token as LACUNA NUMBER-SIX LACUNA JA TI ('6-JA-TI'): the 6 is Younger's '[ 6? "
                    "]', his estimate of the lost signs (compare his '.1 24?? ]-RE-I-KE'), not a sign; GORILA prints a "
                    "lacuna and ]JA TI. The token becomes ]JA-TI's base JA-TI (glyph LACUNA JA TI; step H writes ]JA-TI; "
                    "translatedWords the label, since the site's gloss repeated the numeral glyph), and both glyph strings "
                    "take one LACUNA (P6). The transcription also reads RA for its A802 in JA-SA-SA-RA-ME (R732-10)"},
    "HT111b": {
        "changes": ["R732-08"], "after_steps": [],
        "edits": [("token_order_as_editions", LISTS, 11,
                   [(NA + LACUNA, "NA", "NA"), (LACUNA + NI, "NI", "figs"), (N1 + LACUNA, "1", "1")],
                   [(LACUNA + NI, "NI", "figs"), (N1 + LACUNA, "1", "1"), (NA + LACUNA, "NA", "NA")])],
        "strings": {"parsedInscription": [(NA + LACUNA + LACUNA + NI + N1 + LACUNA, LACUNA + NI + N1 + LACUNA + NA + LACUNA)]},
        "string_kind": "token_order",
        "ref": "GORILA I 181 (normalised '.3 ]NI 1[ ] NA-[', NA underdotted; tabular '.3 ]NI 1[ ]' then '.3 NA-['); Younger "
               "HT 111 ('b.3 ]FIC 1 [ ]', then 'NA-['); the record's transcription ('NI 1 … NA')",
        "evidence": "The token lists and parsedInscription put NA[ before ]NI 1 on line .3; GORILA (both copies), Younger and "
                    "the record's transcription have ]NI 1[ ] NA-[. The three tokens take the editions' order, and "
                    "parsedInscription follows (it then equals the transcription there); step H's NA[ row moves from token "
                    "11 to 13, and NI alone stays unmarked (the fig logogram)"},
    "KH79": {
        "changes": ["R732-08"], "after_steps": [],
        "edits": [("transliteration_not_glyphs", TLTR, 2, [(LACUNA + PA + DA + LACUNA, LACUNA + PA + DA + LACUNA)],
                   [("PA-DA", "PA-DA")])],
        "strings": {},
        "ref": "GORILA III 95 (']-PA DA[', PA underdotted, both copies; apparatus ']-(three-bar sign)-DA[ n'est pas "
               "impossible'); GORILA V 38-39 and Younger KH 79+89 (the join, '.3 ]-PA-DA-NI')",
        "evidence": "transliteratedWords and translatedWords hold the glyphs LACUNA PA DA LACUNA instead of a "
                    "transliteration, so no word reader saw the token; GORILA III 95 reads ]-PA-DA[. They take PA-DA "
                    "(step H then writes ]PA-DA[); the glyph field is unchanged. KH 79 is part of the join KH 79+89, which "
                    "the layer also holds (its ]PA-DA-NI): a flag records the duplicate (the sceptic's correction); "
                    "whether KH 79's token lists should be emptied is a structural question for the user"},
    # ---- R732-09: glyph-string errors of the site
    "HT61": {
        "changes": ["R732-09"], "after_steps": [],
        "edits": [],
        "strings": {"transcription": [(N6 + LACUNA + NL + HT62_LINE2, N6 + LACUNA)]},
        "string_kind": "line_of_another_record",
        "ref": "GORILA I 115 (HT 61: '.1 ]MI-TI · GRA+KU 6[', '.2-4 ]vacant'); GORILA I 117 (HT 62[+]73 .2 '[·]-NA GRA 15 E "
               "KA KU 4[', both copies); Younger HT 61 ('.1 ]MI-TI • GRA+KU 6[', '.2-4 vacant') and HT 62[+]73 ('.2 "
               "][•]-NA GRA 15 E', '.2 KA-KU 4[')",
        "evidence": "HT 61's transcription has a second line, LACUNA DIVIDER LACUNA NA GRA 10 5 E KA KU 4 LACUNA, which no "
                    "other field of the record has; both editions give HT 61 one line. The line is HT 62+73's line .2 in "
                    "the site's notation, which HT 62+73's transcription lacks: it goes here and returns there"},
    "HT28b": {
        "changes": ["R732-09"], "after_steps": [],
        "edits": [],
        "strings": {"transcription": [(U + MI + DIVIDER + NL + NA + SI + SA, U + MI + NL + NA + SI + DIVIDER + SA)]},
        "string_kind": "divider_moved",
        "ref": "GORILA I 53 (normalised '.1 A SI JA KA · U MI', '.2 NA SI · SA RA2 GRA 20'; tabular '.1-2 A SI JA KA · U MI "
               "NA SI ·'); Younger HT 28 ('b.1-2 A-SI-JA-KA • U-MI-NA-SI •'); the record's token lists and "
               "parsedInscription",
        "evidence": "The transcription writes a divider at the end of line .1, inside the word U-MI-NA-SI, and none after "
                    "it; both editions read the divider after NA-SI, as the token lists and parsedInscription do. It moves "
                    "after SI"},
    "PKZa12": {
        "changes": ["R732-09"], "after_steps": ["G3"],
        "edits": [],
        "strings": {"parsedInscription": [(SI + LACUNA + RA, SI + LACUNA + LACUNA + RA),
                                          (A + LACUNA + NE, A + LACUNA + LACUNA + NE),
                                          (KA + LACUNA + N1 + LACUNA + JA, KA + LACUNA + LACUNA + JA),
                                          (PA + LACUNA + JA + LACUNA + JA, PA + LACUNA + LACUNA + JA + LACUNA + JA)],
                    "transcription": [(LACUNA + RU + LACUNA + LACUNA + RA, LACUNA + SI + LACUNA + LACUNA + RA),
                                      (A + PA + DU + LACUNA, A + PA + DU + PA + LACUNA)]},
        "ref": "GORILA IV 38 (b ']SI-[ ]RA ME[', c 'A[ ]-NE ! U NA RU KA[ ]JA SI', d 'A PA DU PA-[ ]JA[ ]JA PA QA'; RU only in "
               "the apparatus, 'traces à droite compatibles avec RU'); Younger PK Za 12 (b ']SI-[' with ']SI-RU[ "
               "possible', c 'U-NA-RU-KA[ 1? ]JA-SI', d 'A-PA-DU-PA-['); the record's token lists",
        "evidence": "parsedInscription writes LACUNA NUMBER-ONE LACUNA inside U-NA-RU-KA[ ]JA-SI, where GORILA prints a "
                    "lacuna and Younger '[ 1? ]', his estimate of the lost signs; the numeral goes, and parsedInscription "
                    "takes the token lists' lacunae (one per bracket), so that it equals the concatenated glyph tokens. "
                    "The transcription writes RU for face b's SI (RU is only the editions' reading of traces after SI) and "
                    "drops the second PA of A-PA-DU-PA-[ (both editions): it reads SI and gains PA. No reading moves"},
    "KH13": {
        "changes": ["R732-09"], "after_steps": ["G2"],
        "edits": [],
        "strings": {"transcription": [(X304 + FB, X304 + LACUNA + CYP + FB)]},
        "ref": "GORILA III 43 ('.3 ]E L2 *304[ ] CYP B'; tabular '*304[ ] CYP B['); GORILA V 286 (A 632 at KH 13.3); Younger "
               "KH 13 ('.3 *304[ ] *303 B[')",
        "evidence": "The transcription reads E L2 *304 B; every other field and both editions have CYP (A303) after *304 "
                    "(the complex sign A 632, R730's *304+CYP). The transcription gains LACUNA CYP, as words and "
                    "parsedInscription write it"},
    "KH85": {
        "changes": ["R732-09"], "after_steps": ["G3"],
        "edits": [],
        "strings": {"transcription": [(X304 + FD, X304 + LACUNA + LACUNA + CYP + LACUNA + FD)]},
        "ref": "GORILA III 99 ('.3 ]*304[ ]CYP D['; tabular ']*304[' and ']CYP D['); GORILA V 286-287 (A 633, R731-08); "
               "Younger KH 85 ('.3 ]*304[' / ']*303[ D[')",
        "evidence": "The transcription reads *304 D; the token lists (since R731 the complex sign *304+CYP), "
                    "parsedInscription and both editions have CYP between *304 and D. The transcription gains LACUNA "
                    "LACUNA CYP LACUNA, copying R731-08's glyph token (the lacuna between CYP and D is Younger's)"},
    "KH83": {
        "changes": ["R732-09"], "after_steps": [],
        "edits": [],
        "strings": {"transcription": [(N5 + X401VAS + A, N5 + A651)]},
        "ref": "GORILA III 99 ('.2 ]-15 *401VAS+RU[', tabular '] 15' and '*401VAS+RU['); GORILA V 311 (A 651 401VAS+26 at KH "
               "83.2; A 650 only asterisked); Younger KH 83 ('.2 *401VAS+RU {*651}[')",
        "evidence": "After 15 the transcription writes the vase with the adjunct A (A401-VAS AB08, the site's spelling of A "
                    "650); the token lists, parsedInscription, both editions and GORILA V 311 read *401VAS+RU (A651) "
                    "there. The transcription takes A651. The vase with A that Younger and GORILA's apparatus put before "
                    "15 is an open variant"},
    "HT27b": {
        "changes": ["R732-09"], "after_steps": ["A", "G2"],
        "edits": [],
        "strings": {"transcription": [(LACUNA + VIN + GRA + DIVIDER, LACUNA + VIN + DIVIDER + GRA + DIVIDER),
                                      (N4 + VIN + SI + NL, N4 + VIN + DIVIDER + SI + DIVIDER + NL)]},
        "string_kind": "divider_restored",
        "ref": "GORILA I 51 (normalised '.2 ]VIN · GRA · SA 1 RE 14 VIN · SI ·'; tabular '.2 ]VIN · GRA ·  SA 1' and '.2 ]VIN "
               "· SI · ['); Younger HT 27 ('b.2 ]VINa • GRA • SA 1', 'VINa •SI• {*590}['); the record's token lists and "
               "parsedInscription",
        "evidence": "On line .2 the transcription lacks the dividers after the first VIN, after the second VIN and after "
                    "SI, which the token lists and parsedInscription have and both editions print; they go in. GORILA V "
                    "277's complex signs A 597 and A 590 there are open variants"},
    "HT42+59": {
        "changes": ["R732-09"], "after_steps": [],
        "edits": [],
        "strings": {"transcription": [(RE + TE + OLEKI, RE + TU + OLEKI)]},
        "ref": "GORILA I 81 ('.6 ]-RE TU OLE+KI'); GORILA V 250 (']-27-69' at HT 42[+]59.6); Younger HT 42[+]59 ('.6-7 "
               "]-RE-TU OLE+KI[')",
        "evidence": "The transcription writes TE for the TU of ]RE-TU; every other field, both editions and GORILA V's index "
                    "read TU"},
    "KH24": {
        "changes": ["R732-09"], "after_steps": [],
        "edits": [],
        "strings": {"transcription": [(LACUNA + FL + FL2, LACUNA + FL2)]},
        "ref": "GORILA III 57 ('.2 ]L2', underdotted; apparatus: the form uncertain between three L-shapes, 'traces de deux "
               "signes avant'); Younger KH 24 ('.2 ]L2')",
        "evidence": "The transcription writes L L2 on line .2; every other field and both editions read L2 alone"},
    "KH7a": {
        "changes": ["R732-09"], "after_steps": ["A", "T"],
        "edits": [],
        "strings": {"transcription": [(KI + VIR + N4, KI + VIR313B + N4)]},
        "ref": "GORILA III 29 ('.3-4 QA TI KI' / 'VIR+*313b 4', drawn with the man-sign of .2-3 and .4-5); Younger KH 7 ('a.4 "
               "QA-TI-KI VIR+*313b {*571} 4')",
        "evidence": "The transcription writes plain VIR (A100-102) on line .4; every other field and both editions have "
                    "VIR+*313b, as on lines .2-3 and .4-5. It takes A571 (U+106EA). Step H's edge mark writes token 0's "
                    "break (]NE-[?]-KI; R732-04), which LAYER_UPDATES notes on R730's variant"},
    "KYZg1": {
        "changes": ["R732-09"], "after_steps": [],
        "edits": [],
        "strings": {"parsedInscription": [(GRAE + GRAE, GRAE)]},
        "string_kind": "duplicated_glyph",
        "ref": "GORILA IV 166 (a clay weight: the photograph, the drawing and both copies show one sign, GRA+E); Younger KY Zg "
               "1 ('GRA+E {*581}')",
        "evidence": "parsedInscription writes GRA+E twice; the object bears one sign, and every other field has one"},
    "HTWc3024": {
        "changes": ["R732-09"], "after_steps": [],
        "edits": [],
        "strings": {"parsedInscription": [(X22F + X22F, X22F)]},
        "string_kind": "duplicated_glyph",
        "ref": "Younger HT Wc 3024 ('a: A-RA-TU-ME | b: OVISf | 6'); not in GORILA; the record's words and transcription",
        "evidence": "parsedInscription writes the side b logogram twice; every other field and Younger have one sign. "
                    "Whether it is Younger's OVISf or the record's *22F is an open variant"},
    "KHZc106": {
        "changes": ["R732-09"], "after_steps": [],
        "edits": [],
        "strings": {"parsedInscription": [("", SA + SA + RA + ME)]},
        "string_kind": "missing_glyph_string",
        "ref": "the record's words and transcription (SA SA RA ME); no edition held locally (post-GORILA, no Younger file)",
        "evidence": "parsedInscription is empty while words and the transcription hold SA SA RA ME; it takes the token "
                    "glyphs (an internal fix: the reading and the site name stay unverified). The empty fragment sets the "
                    "field only where it is empty"},
    "HT135b": {
        "changes": ["R732-09", "R732-11"], "after_steps": ["A", "T"],
        "edits": [("lost_sign_count", TL, 2, [("[?]-TA-NE",)], [("[?]-[?]-TA-NE",)])],
        "strings": {"transcription": [(N2 + NL + X21F + N30 + LACUNA, N2)]},
        "string_kind": "line_of_another_record",
        "ref": "GORILA I 231 (normalised '.1 [· ·]-TA NE[', tabular '.1 ][· ·]-TA NE[', '.2 ]2', '.3-4 vacant'); Younger HT "
               "135 ('b.1 ][••]-TA-NE[', 'b.2 2'); GORILA I 233 and Younger HT 136 (HT 136a's '.2 ]OVISf 30[')",
        "evidence": "Both editions' main reading has two lost signs before TA-NE: the token takes [?]-[?]-TA-NE (R732-11, "
                    "decision Q1 A), and step H's edge mark adds the break after NE ([?]-[?]-TA-NE[; R732-04). The "
                    "transcription's last line, *21F 30 LACUNA, is HT 136a's line .2, which neither edition prints on HT "
                    "135b: it goes (R732-09) and returns to HT 136a"},
    # ---- R732-10: A802 and A800 where both editions read RA and TE (decision Q6 A)
    "PRZa1": {
        "changes": ["R732-10"], "after_steps": [],
        "edits": [("sign_read_ra", LISTS, 4, [(A + SA + SA + A802 + ME, "A-SA-SA-*802-ME", "A-SA-SA-*802-ME")],
                   [(A + SA + SA + RA + ME, "A-SA-SA-RA-ME", "A-SA-SA-RA-ME")])],
        "strings": both(SA + SA + A802 + ME, SA + SA + RA + ME),
        "string_kind": "sign_read_ra",
        "ref": "GORILA IV 48 (tabular 'c A SA SA RA ME'; the normalised copy and IV 47's drawing draw RA and ME reversed) and "
               "V 161 (08-31-31-60-13 at PR Za 1c); Younger PR Za 1 ('c: A-SA-SA-RA-ME'); " + USER21 + " (Q6 A)",
        "evidence": "Both editions read RA (AB 60) and GORILA V lists the group; U+10762 is Unicode's A802, which the site "
                    "labels *802 and which a font draws like a reversed RA, the shape GORILA draws here. All five fields "
                    "take RA (U+10634), translatedWords the site's gloss of A-SA-SA-RA-ME elsewhere; GORILA's reversed RA "
                    "and ME are recorded in NOTES['mirrored signs (R732)']"},
    "HT103": {
        "changes": ["R732-10"], "after_steps": [],
        "edits": [],
        "strings": {"transcription": [(KI + A802 + N5, KI + RA + N5)]},
        "ref": "GORILA I 171 (tabular '.5 KI-RA 5 J') and V 241 (67-60 at HT 103.5); Younger HT 103 ('.5 KI-RA 5 J'); " +
               USER21 + " (Q6 A)",
        "evidence": "The transcription writes A802 for the RA of KI-RA; every other field and both editions read RA"},
    "ZA10a": {
        "changes": ["R732-10"], "after_steps": [],
        "edits": [],
        "strings": {"transcription": [(NA + A800 + N1, NA + TE + N1)]},
        "ref": "GORILA III 169 (tabular '.1 TA NA TE 2' and '.2 A TA NA TE 1', the same TE); Younger ZA 10 ('a.2 A-TA-NA-TE "
               "1'); " + USER21 + " (Q6 A)",
        "evidence": "The transcription writes A800 for the TE of A-TA-NA-TE (line .2) but TE in TA-NA-TE (line .1); "
                    "GORILA's tabular copy draws both alike, and its normalised copy draws line .2's TE with a forked foot "
                    "(the shape the site encoded as A800) and line .1's without; every other field and Younger read TE"},
    "ZA10b": {
        "changes": ["R732-10"], "after_steps": [],
        "edits": [],
        "strings": {"transcription": [(DE + A800 + N5, DE + TE + N5)]},
        "ref": "GORILA III 171 (tabular '.3 MA KI DE TE 5'); Younger ZA 10 ('b.3 MA-KI-DE-TE 5'); " + USER21 + " (Q6 A)",
        "evidence": "The transcription writes A800 for the TE of MA-KI-DE-TE; every other field and both editions read TE"},
    # ---- R732-11: the lost-sign rule (decision Q1 A): bracket-only lacuna tokens joined; counts
    "HT128b": {
        "changes": ["R732-11"], "after_steps": ["A", "T"],
        "edits": [("bracket_token_joined", LISTS, 7, [(RU + LACUNA, "RU-[?]", "RU"), (LACUNA, LACUNA, LACUNA)],
                   [(RU + LACUNA + LACUNA, "RU-[?]", "RU")]),
                  ("lost_sign_count", TL, 7, [("RU-[?]",)], [("RU-[?]-[?]",)])],
        "strings": {},
        "ref": "GORILA I 221 (both copies '.2 RU-[· ·] GRA+KU 6 [': nothing between the brackets and GRA+KU); Younger HT 128 "
               "('b.2 RU-[••] GRA+KU 6')",
        "evidence": "Token 8, a bare lacuna, is only the site's closing bracket of RU's lost signs (nothing stands between "
                    "the brackets and GRA+KU): its glyph joins RU-[?], and both editions' count gives RU-[?]-[?] (decision "
                    "Q1 A); the word keeps its gloss RU. 13 tokens become 12"},
    "HT95b": {
        "changes": ["R732-11"], "after_steps": ["A", "T"],
        "edits": [("bracket_token_joined", LISTS, 7, [(LACUNA, "[?]", "[?]"), (LACUNA, LACUNA, LACUNA)],
                   [(LACUNA + LACUNA, "[?]", "[?]")]),
                  ("bracket_token_joined", LISTS, 6, [(LACUNA, LACUNA, LACUNA), (LACUNA + LACUNA, "[?]", "[?]")],
                   [(LACUNA + LACUNA + LACUNA, "[?]", "[?]")])],
        "strings": {},
        "ref": "GORILA I 155 (normalised '.2 [·]' before DA-ME; the tabular copy gives '[·]' a row of its own; apparatus "
               "'[·]: difficilement lisible'); Younger HT 95 ('b.2 [•]' alone in the logogram column)",
        "evidence": "Tokens 6 and 8, bare lacunae, are only the site's brackets of the one lost sign both editions print on a "
                    "row of its own (step A's [?] at token 7): their glyphs join it, one token [?] (glyph three lacunae). "
                    "24 tokens become 22"},
    "KH91": {
        "changes": ["R732-11"], "after_steps": ["A", "G2"],
        "edits": [("bracket_token_joined", LISTS, 3, [(LACUNA, "[?]", "[?]"), (LACUNA, LACUNA, LACUNA)],
                   [(LACUNA + LACUNA, "[?]", "[?]")])],
        "strings": {},
        "ref": "GORILA V 45 (tabular '.1 ][·]', then '.1 GRA 1' on the next row; normalised '.1 [·] GRA ! VIN ['); Younger KH "
               "91 ('.1 ][•]', then '.1 GRA 1')",
        "evidence": "Token 4, a bare lacuna, is only the site's closing bracket of the lost sign (step A's [?] at token 3): "
                    "its glyph joins it. Token 2, the break both editions print before the sign (']['), stays. 30 tokens "
                    "become 29; step H's ZU[ row moves from token 15 to 14"},
    "KN22c": {
        "changes": ["R732-11"], "after_steps": ["A", "T"],
        "edits": [("bracket_token_joined", LISTS, 2, [(LACUNA, LACUNA, LACUNA), (LACUNA + NA + LACUNA, "[?]-NA", "NA")],
                   [(LACUNA + LACUNA + NA + LACUNA, "[?]-NA", "NA")])],
        "strings": {},
        "ref": "GORILA I 261 (normalised '.1 ]MA SU MI · [·]-NA[', tabular '.1 [·]-NA['); Younger KN 22 ('c.1 ]MA-SU-MI • "
               "[•]-NA[')",
        "evidence": "Token 2, a bare lacuna, is only the site's opening bracket of the lost sign before NA: its glyph joins "
                    "[?]-NA. Step H's edge mark then writes the break both editions print after NA ([?]-NA[; R732-04). 6 "
                    "tokens become 5"},
    "PKZa11": {
        "changes": ["R732-11"], "after_steps": ["A", "G2", "G3"],
        "edits": [("bracket_token_joined", LISTS, 16, [(SI + RU + LACUNA, "SI-RU-[?]", "SI-RU"), (LACUNA, LACUNA, LACUNA)],
                   [(SI + RU + LACUNA + LACUNA, "SI-RU-[?]", "SI-RU")])],
        "strings": {},
        "ref": "GORILA IV 34 (face d and the continuous copy: 'SI RU-[·] · I NA JA PA QA'); Younger PK Za 11 ('SI-RU-[•] • "
               "I-NA-JA-PA-QA')",
        "evidence": "Token 17, a bare lacuna, is only the site's closing bracket of SI-RU's lost sign: its glyph joins "
                    "SI-RU-[?]. 20 tokens become 19"},
    "PLZf1": {
        "changes": ["R732-11"], "after_steps": ["A", "T", "G3"],
        "edits": [("bracket_token_joined", LISTS, 12, [(LACUNA, LACUNA, LACUNA), (LACUNA + I + LACUNA, "[?]-I-[?]", "I")],
                   [(LACUNA + LACUNA + I + LACUNA, "[?]-I-[?]", "I")])],
        "strings": {},
        "ref": "GORILA IV 161 (the normalised copy ends '· [·]-I-[·]'); Younger PL Zf 1 ('NI-NU-NI • [•]-I-[•]')",
        "evidence": "Token 12, a bare lacuna, is only the site's opening bracket of the first lost sign, which R731-12's "
                    "[?]-I-[?] already writes (R731 noted the sign shown twice): its glyph joins the token. 14 tokens "
                    "become 13"},
    "TY3a": {
        "changes": ["R732-11"], "after_steps": ["A", "G2"],
        "edits": [("bracket_token_joined", LISTS, 23,
                   [(A + DU + LACUNA, "A-DU-[?]", '"assessment"?'), (LACUNA, LACUNA, LACUNA)],
                   [(A + DU + LACUNA + LACUNA, "A-DU-[?]", '"assessment"?')]),
                  ("lost_sign_count", TL, 23, [("A-DU-[?]",)], [("A-DU-[?]-[?]",)])],
        "strings": {},
        "ref": "GORILA I 327 (both copies '.3 A DU-[· ·] OLE+KI 51'; apparatus '.3 Traces de deux signes après A DU-['); "
               "Younger TY 3 ('a.3 A-DU-[••] OLE+KI 51')",
        "evidence": "Token 24, a bare lacuna, is only the site's closing bracket of A-DU's lost signs: its glyph joins "
                    "A-DU-[?], and both editions' count gives A-DU-[?]-[?] (decision Q1 A); the word keeps its gloss. 67 "
                    "tokens become 66; R730's GORILA_NUMBERS token 60 (A 544, KI+[ ]) is token 59 on this layer"},
    "HT122a": {
        "changes": ["R732-11"], "after_steps": ["A", "T"],
        "edits": [("lost_sign_count", TL, 10, [("PA-[?]",)], [("PA-[?]-[?]",)])],
        "strings": {},
        "ref": "GORILA I 207 (tabular '.2-3 PA-[· ·]['); GORILA V 146 ('03-[..][' at HT 122a.2-3); Younger HT 122 ('a.2-3 "
               "PA-[••][')",
        "evidence": "GORILA V's index and Younger print two lost signs after PA (GORILA I's tabular copy too; its normalised "
                    "copy opens .3 with 'vest.['): PA-[?]-[?] (decision Q1 A). The break after the lost signs is not "
                    "written (the notation writes no '[' after a final [?])"},
    "MI2": {
        "changes": ["R732-11"], "after_steps": ["A", "G2"],
        "edits": [("lost_sign_count", TLTR, 6, [("[?]", "[?]")], [("[?]-[?]", "[?]-[?]")])],
        "strings": {},
        "ref": "GORILA V 57 (both copies '.3 ][· ·] *401+RA['); Younger MI 2 ('.3 ][••] *401VAS+RA {*652}[')",
        "evidence": "Both editions print two lost signs between breaks on line .3; step A wrote one [?]. The token takes "
                    "[?]-[?] in transliteratedWords and, as its label, in translatedWords (decision Q1 A)"},
    "IOZa11": {
        "changes": ["R732-11"], "after_steps": ["A", "T", "G3"],
        "edits": [("lost_sign_count_younger", TLTR, 0, [("NA-[?]-DA-DA-[?]", "NA-[?]-DA-DA-[?]")],
                   [("NA-[?]-DA-DA-[?]-[?]-[?]", "NA-[?]-DA-DA-[?]-[?]-[?]")])],
        "strings": {},
        "ref": "Younger IO Za 11 ('.a: ]-NA-[•]-DA-DA-[• • •][  ]'), the only edition held (not in GORILA: V 104's "
               "concordance; Karetsou, Godart and Olivier 1985 not held); " + USER21 + " (Q1 A and Q3 a)",
        "evidence": "Younger prints three lost signs after DA-DA, where step A writes one [?]: the token takes "
                    "NA-[?]-DA-DA-[?]-[?]-[?], in transliteratedWords and, as the merged word's label, in translatedWords "
                    "(decision Q1 A with Q3 a, Younger alone). Step H's edge mark writes the break before NA that R731's "
                    "leads noted (]NA-[?]-DA-DA-[?]-[?]-[?]; R732-04)"},
    "IOZa12": {
        "changes": ["R732-11"], "after_steps": ["A", "G2"],
        "edits": [("lost_sign_count_younger", TLTR, 0, [("[?]", "[?]")], [("[?]-[?]", "[?]-[?]")])],
        "strings": {},
        "ref": "Younger IO Za 12 ('.a: ][• •] • JA-SA-'), the only edition held (not in GORILA: V 104; the first edition not "
               "held); " + USER21 + " (Q1 A and Q3 a)",
        "evidence": "Younger prints two lost signs between breaks where step A writes one [?]: [?]-[?] (decision Q1 A with "
                    "Q3 a)"},
    "ARKH4a": {
        "changes": ["R732-11"], "after_steps": ["A", "T"],
        "edits": [("lost_sign_count", TLTR, 9, [("A-[?]-JU", "A-[?]-JU")], [("A-[?]-[?]-JU", "A-[?]-[?]-JU")])],
        "strings": {},
        "ref": "GORILA V 160 ('08-[··]-65' at ARKH 4a.2-3, a main reading); GORILA III 13 (normalised 'A-[' at the end of .2 "
               "and a half-bracketed stroke before JU; tabular 'A-[    ]-JU'); Younger ARKH 4 ('a.2-3 A-[•]-•-JU 4')",
        "evidence": "GORILA V's index counts two lost signs between A and JU, and Younger two signs (one lost, one unread); "
                    "step A wrote one [?] for the site's LACUNA DIVIDER LACUNA. The token takes A-[?]-[?]-JU in "
                    "transliteratedWords and, as the merged word's label, in translatedWords (decision Q1 A; added by the "
                    "sceptic's correction, the parallel of HT 122a); the glyph keeps the site's two lacunae (P7)"},
    # ---- R732-12: the glyph strings (decision Q2 A)
    "HT29": {
        "changes": ["R732-12"], "after_steps": ["A", "T", "G3"],
        "edits": [],
        "strings": {"parsedInscription": [(LACUNA + DIVIDER + N1, LACUNA + DIVIDER + LACUNA + N1)]},
        "string_kind": "lost_sign_notation_completed",
        "ref": "GORILA I 55 (tabular '.2 ][·] 1'); Younger HT 29 ('.2 ][•] 1'); the record's transcription (LACUNA DIVIDER "
               "LACUNA 1)",
        "evidence": "parsedInscription writes LACUNA DIVIDER without the closing lacuna that the transcription has at the "
                    "lost sign R731-04 wrote; it completes the site's notation (decision Q2 A)"},
    "PH1a": {
        "changes": ["R732-12"], "after_steps": ["G3"],
        "edits": [],
        "strings": {"parsedInscription": [(X316 + DIVIDER + FL2, X316 + LACUNA + DIVIDER + LACUNA + FL2)]},
        "string_kind": "lost_sign_notation_completed",
        "ref": "GORILA I 287 and V 75 ('[ ]' over L2); Younger PH 1 ('a.1 … *316 [•] L2 ['); the record's transcription (*316 "
               "LACUNA DIVIDER LACUNA L2)",
        "evidence": "parsedInscription writes a bare divider where the transcription has the site's lost-sign notation at "
                    "the lost sign R731-04 wrote; it completes it (decision Q2 A)"},
    "HT93a": {
        "changes": ["R732-12"], "after_steps": ["G2", "G3"],
        "edits": [],
        "strings": {"parsedInscription": [(TI + LACUNA + DIVIDER + N3, TI + LACUNA + DIVIDER + LACUNA + N3)]},
        "string_kind": "lost_sign_notation_completed",
        "ref": "GORILA I 147 (tabular '.6-7 O TI-[·] 3'); Younger HT 93 ('O-TI-[•] 3'); the record's transcription",
        "evidence": "parsedInscription writes LACUNA DIVIDER without the closing lacuna that the transcription has at the "
                    "lost sign R731-04 wrote; it completes the site's notation (decision Q2 A)"},
    "ARKH1b": {
        "changes": ["R732-12"], "after_steps": ["B", "T"], "edits": [],
        "strings": {"parsedInscription": [(NL + LACUNA + NA + N8, "")]},
        "string_kind": "erased_text_removed",
        "ref": "R709 part B (step B's erased tokens [11, 12], NA 8); GORILA III 5",
        "evidence": "parsedInscription keeps the text step B removed from the token lists; it drops it (decision Q2 A); the "
                    "transcription keeps the site's physical text"},
    "ARKH3a": {
        "changes": ["R732-12"], "after_steps": ["B", "T"], "edits": [],
        "strings": {"parsedInscription": [(LACUNA + N2 + NL + X317 + N2, LACUNA + N2)]},
        "string_kind": "erased_text_removed",
        "ref": "R709 part B (step B's erased tokens [14, 15], *317 2); GORILA III 9",
        "evidence": "parsedInscription keeps the text step B removed; it drops it (decision Q2 A)"},
    "HT115a": {
        "changes": ["R732-12"], "after_steps": ["B", "G2"], "edits": [],
        "strings": {"parsedInscription": [(NL + X301 + U + RA, ""), (RI + SU + MA, ""),
                                          (NL + SU + N2 + FD + LACUNA + NL + LACUNA, "")]},
        "string_kind": "erased_text_removed",
        "ref": "R709 part B (step B's erased tokens of HT 115a); GORILA I 189",
        "evidence": "parsedInscription keeps the text step B removed; it drops it (decision Q2 A)"},
    "HT127b": {
        "changes": ["R732-12"], "after_steps": ["E", "T"], "edits": [],
        "strings": {"parsedInscription": [(NL + KIMU + N10 + N4, "")]},
        "string_kind": "erased_text_removed",
        "ref": "R715 ERASED_LIVE (step E: [[KI+MU 14]]); GORILA I 219",
        "evidence": "parsedInscription keeps the entry step E removed; it drops it (decision Q2 A)"},
    "HT34": {
        "changes": ["R732-12"], "after_steps": ["E", "T"], "edits": [],
        "strings": {"parsedInscription": [(N7, "")]},
        "string_kind": "erased_text_removed",
        "ref": "R715 ERASED_LIVE (step E: KI-RO 37 = 30 + [[7]]); GORILA I 65",
        "evidence": "parsedInscription keeps the erased 7 that step E removed from the numeral; it drops it (decision Q2 A)"},
    "HT36": {
        "changes": ["R732-12"], "after_steps": ["E", "G2"], "edits": [],
        "strings": {"parsedInscription": [(N20, ""), (NL + N6, "")]},
        "string_kind": "erased_text_removed",
        "ref": "R715 ERASED_LIVE (step E: 64 = [[20]] + 44, and [[6]]); GORILA I 69",
        "evidence": "parsedInscription keeps the erased 20 and 6 that step E removed; it drops them (decision Q2 A)"},
    "HT46b": {
        "changes": ["R732-12"], "after_steps": ["E", "T"], "edits": [],
        "strings": {"parsedInscription": [(N4, "")]},
        "string_kind": "erased_text_removed",
        "ref": "R715 ERASED_LIVE (step E: 6 = 2 + [[4]]); GORILA I 89",
        "evidence": "parsedInscription keeps the erased 4 that step E removed; it drops it (decision Q2 A)"},
    "HT86b": {
        "changes": ["R732-12"], "after_steps": ["B", "T"], "edits": [],
        "strings": {"parsedInscription": [(A + KA + RU + DIVIDER + NL + KU + NI + SU + GRAKL + N20 + NL + SA + RU + N20 + NL +
                                           DI + DE, "")]},
        "string_kind": "erased_text_removed",
        "ref": "R709 part B and R708 (HT 86b's erased draft, the whole face); GORILA I 141",
        "evidence": "parsedInscription keeps the face step B removed; it drops it (decision Q2 A), as the token lists are "
                    "empty"},
    "KH8": {
        "changes": ["R732-12"], "after_steps": ["E", "T"], "edits": [],
        "strings": {"parsedInscription": [(FJ + NL + NI, "")]},
        "string_kind": "erased_text_removed",
        "ref": "R715 ERASED_LIVE (step E: KH 8's erased entry); GORILA III 33",
        "evidence": "parsedInscription keeps the entry step E removed; it drops it (decision Q2 A)"},
    "MA4b": {
        "changes": ["R732-12"], "after_steps": ["E", "T"], "edits": [],
        "strings": {"parsedInscription": [(A + LACUNA + LACUNA + JA + X180 + N100 + N20 + N3 + NL + N100 + N60, "")]},
        "string_kind": "erased_text_removed",
        "ref": "R715 ERASED_LIVE (step E: MA 4b's erased face); GORILA I 273",
        "evidence": "parsedInscription keeps the face step E removed; it drops it (decision Q2 A), as the token lists are "
                    "empty"},
    "PKZg22": {
        "changes": ["R732-12"], "after_steps": ["E", "T"], "edits": [],
        "strings": {"parsedInscription": [(VIN + VIN, VIN)]},
        "string_kind": "erased_text_removed",
        "ref": "R715 ERASED_LIVE (step E, on Younger: VIN-VIN -> VIN)",
        "evidence": "parsedInscription keeps the erased VIN that step E removed; it drops it (decision Q2 A)"},
    "ZA21b": {
        "changes": ["R732-12"], "after_steps": ["B", "T"], "edits": [],
        "strings": {"parsedInscription": [(NL + ME, "")]},
        "string_kind": "erased_text_removed",
        "ref": "R709 part B (step B's erased token [12], ME); GORILA III 197",
        "evidence": "parsedInscription keeps the sign step B removed; it drops it (decision Q2 A)"},
    # ---- R732-13: post-GORILA records that misrender Younger's notation (decision Q3 a)
    "KAMZb1": {
        "changes": ["R732-13"], "after_steps": [],
        "edits": [("unread_signs_not_dividers", LISTS, 1, [(DIVIDER, DIVIDER, DIVIDER), (DIVIDER, DIVIDER, DIVIDER)],
                   [(LACUNA + LACUNA + LACUNA, "[?]-[?]-[?]", "[?]-[?]-[?]")])],
        "strings": {},
        "ref": "Younger KAM Zb 1 ('NU-RO •-•-•', the bullets underlined, joined by hyphens, after Raison-Pope 1994, 225), "
               "the only edition held; not in GORILA (V p. 104); " + USER21 + " (Q3 a)",
        "evidence": "Younger never joins dividers with hyphens: a bare bullet inside a group is his unread sign, and "
                    "underlining marks doubt. He prints a group of three doubtful unread signs after NU-RO; the record's "
                    "two dividers are the site's conversion of his bullets. They become one token [?]-[?]-[?] (glyph three "
                    "lacunae; its label as gloss); the glyph strings keep the site's DIVIDER LACUNA DIVIDER, as step A "
                    "leaves them. 3 tokens become 2"},
    "SYZb7": {
        "changes": ["R732-13"], "after_steps": [],
        "edits": [("unread_signs_written", WT, 0, [(LACUNA + RA + KI + NI + SE, "RA-KI-NI-SE")],
                   [(LACUNA + RA + KI + LACUNA + NI + SE, "[?]-RA-KI-[?]-NI-SE")])],
        "strings": both(KI + NI, KI + LACUNA + NI),
        "string_kind": "unread_sign_written",
        "ref": "Younger SY Zb 7 ('•-RA-KI-•-NI-SE', SE underlined; 'the first sign could be any with a single upright "
               "hastus'; 'the 4th sign could be ZU over [[WA]]'), the only edition held (ArchEph 2008 not held); not in "
               "GORILA (V p. 112); " + USER21 + " (Q3 a)",
        "evidence": "The record drops Younger's fourth sign, which makes a false adjacent pair KI-NI, and writes his first "
                    "unread sign as a break (step H's ]RA-KI-NI-SE). The token takes [?]-RA-KI-[?]-NI-SE (glyph LACUNA RA "
                    "KI LACUNA NI SE; the word keeps its gloss); both glyph strings gain the lacuna, so that "
                    "parsedInscription equals the glyph token"},
    "HTZb162": {
        "changes": ["R732-13"], "after_steps": [],
        "edits": [("numeral_apart", LISTS, 0, [(DI + N3 + TI + DU, "DI-" + N3 + "-TI-DU", "DI-" + N3 + "-TI-DU")],
                   [(DI, "DI", "DI"), (N3, "3", "3"), (TI + DU, "TI-DU", "TI-DU")])],
        "strings": {},
        "ref": "Younger HT Zb 162 ('DI 3 TI-DU', every sign underlined; after La Rosa-Carratelli 1987, not held), the only "
               "edition held; not in GORILA (V 87: 'HT 162-1000 vacantes'); " + USER21 + " (Q3 a)",
        "evidence": "The one token DI-3-TI-DU holds the numeral glyph 3 inside a hyphenated word; Younger prints DI, the "
                    "numeral 3 and TI-DU apart. Three tokens, with their labels as glosses; TI-DU becomes a clean hapax"},
    # ---- R732-15: text that is not Linear A (decision Q4 A)
    "SAMWa1": {
        "changes": ["R732-15", "R732-12"], "after_steps": [],
        "edits": [("other_script_removed", LISTS, 0, [(JA + SA, "JA-SA", "JA-SA"), (SA + RA, "SA-RA", "SA-RA")], [])],
        "strings": {"parsedInscription": [(JA + SA + LACUNA + SA + RA + LACUNA, "")]},
        "string_kind": "other_script_removed",
        "ref": "Younger SAM Wa 1 ('H: JA-SA <-SA-RA>': the nodulus impressed by a cushion seal carrying the Hieroglyphic "
               "inscription CHIC #137, MM II context; his angle brackets supply what is not written) and his Hieroglyphic "
               "#137 (042-019, 'A-SA <-SA-RA>'; CHIC: 'Linear A (?)' for the incised signs); not in GORILA; " + USER21 +
               " (Q4 A)",
        "evidence": "Tokens 0-1 are not Linear A text: JA-SA transliterates the two Hieroglyphic signs of a seal impression "
                    "(042 is the double axe, A in AB values), and SA-RA is Younger's supplement, not on the object. They "
                    "leave the token lists and parsedInscription (decisions Q4 A and Q2 A); the transcription keeps the "
                    "site's text; the incised TE 10 K stays. A flag records it"},
    "PH28b": {
        "changes": ["R732-15", "R732-12"], "after_steps": [],
        "edits": [("graffito_not_a_sign", LISTS, 11, [(X811, "*811", "*811")], [])],
        "strings": {"parsedInscription": [(NL + X811, "")]},
        "string_kind": "graffito_not_a_sign",
        "ref": "GORILA I 315 ('.3 ]6 [[graffito]]', the drawing between double brackets with dots under them in both copies; "
               "apparatus 'graffito peut-être inscrit lorsque l'argile était sèche'); Younger PH 28 ('b.3 [[graffito]]'); " +
               USER21 + " (Q4 A)",
        "evidence": "Both editions treat the mark as a graffito between double brackets, not a sign; the record encodes it "
                    "as the sign *811 on an unassigned code point. The token leaves the token lists and parsedInscription "
                    "(decisions Q4 A and Q2 A); the transcription keeps the site's text. A flag records it"},
}

# ---------------------------------------------------------------------------- step H (R732-04)
# R731's wide line, copied (the test checks it against R731's SYLLABOGRAMS and NUMBERED)
WIDE_LINE = frozenset((
    "A", "AU", "DA", "DE", "DI", "DU", "E", "I", "JA", "JE", "JU", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MU",
    "NA", "NE", "NI", "NU", "NWA", "O", "PA", "PA₃", "PI", "PO", "PU", "PU₂", "QA", "QE", "QI", "RA", "RA₂", "RE", "RI",
    "RO", "RU", "SA", "SE", "SI", "SU", "TA", "TA₂", "TE", "TI", "TO", "TU", "TWE", "U", "WA", "WI", "ZA", "ZE", "ZO",
    "ZU"))
NUMBERED = re.compile(r"^\*\d+[A-Z]?$")
EDGE_REF = "glyph field lacuna; lost-sign token (R732)"
LOST = "[?]"


def edge_marks(rid: str, tok: str, glyph: str):
    """R732-04 (with the sceptic's correction): (form, ref) for a token whose only damage mark is a lost sign's [?], None
    for any other. The token takes ']' where its glyph starts with a lacuna and the token does not start with [?], and
    '[' where its glyph ends with one and the token does not end with [?]; every other part must be on R731's wide line
    for a multi-sign token (a syllabic value, NI included, or a sign written by number); '+' tokens are excluded. Step H
    calls it only where R731's rule leaves the token unmarked (mark_damage gives None for a token that carries [?])."""
    if LOST not in tok or "+" in tok:
        return None
    rest = tok.replace(LOST, "")
    if "[" in rest or "]" in rest or "?" in rest:
        return None
    parts = [p for p in tok.split("-") if p != LOST]
    if not parts or not all(p in WIDE_LINE or NUMBERED.match(p) for p in parts):
        return None
    lead = glyph.startswith(LACUNA) and not tok.startswith(LOST)
    trail = glyph.endswith(LACUNA) and not tok.endswith(LOST)
    if not (lead or trail):
        return None
    return ("]" if lead else "") + tok + ("[" if trail else ""), EDGE_REF


# the edge marks R732's step H writes (record, token index on the R732 layer), and the real losses: step H's rows by
# R731's rule that keep a [?] inside a word (R731's INNER_LOSSES moved: KN Zc 6's row from token 6 to 7; THE Zb 13 and TY
# 2 leave, since G4 writes their [?])
EDGE_ROWS = [("HT135b", 2), ("HT49a", 2), ("HT79+83", 12), ("IOZa11", 0), ("IOZa13", 0), ("KH7a", 0), ("KH90", 2),
             ("KN22c", 2), ("PKZa9", 2), ("ZA4a", 6)]
INNER_LOSSES = [("KH94", 6), ("KNZc6", 7), ("KNZe44", 0), ("PE2", 5), ("PKZa12", 7), ("PKZa12", 9), ("PRZa1", 0)]


# ---------------------------------------------------------------------------- recorded, not applied
_Y76 = "R732: GORILA V 76 (corrigenda to I 325, Tabulaire) against Younger TY 2"
OPEN_VARIANTS = {
    # ---- R732-16: dividers one edition prints (the normalised-copy divider census) and KH 97a's comma
    "HT32": [{"locus": "line .1 (after token 0)", "baseline": "*307, no divider",
              "alternative": "word divider (U+10101) after *307", "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R732: GORILA I 60 (drawing: a dot between *307 and SA) and I 61 (normalised '.1 *307 · SA RA2 · "
                        "*308 J ...'; tabular row '.1 *307 '' with a tick); GORILA V 71-72 have no row for HT 32; "
                        "against Younger (HT 32 '.1 * 307' on its own row, '.1 SA-RA₂ • *308 J') and every field of "
                        "the record"}],
    "HT96a": [{"locus": "line .3 (between tokens 14 and 15)", "baseline": "*323 | *317, no divider",
               "alternative": "word divider (U+10101) between *323 and *317", "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R732: GORILA I 157 (normalised '*323 · *317 1', tabular '*323 ' *317 1'; the drawing I 156 "
                         "shows the dot) against Younger ('a.3 *323 *317 1', no bullet) and the record"},
              {"locus": "line .5 (tokens 29-30)", "baseline": "DIVIDER | DIVIDER between ]KU-MA-RO and TE-NI",
               "alternative": "one word divider (GORILA)", "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R732: GORILA I 156 (drawing: one dot after RO) and I 157 (normalised '.5 ]KU MA RO · TE NI 20'), "
                         "GORILA V 73 (one tick added to the tabular row .5); against Younger ('a.5 ]KU-MA-RO •' and, in "
                         "the logogram column, an underlined, i.e. uncertain, '• TE FIC 20') and the record (two divider "
                         "tokens in all five fields)"}],
    "PH28b": [{"locus": "line .1 (before token 6, the numeral 102)", "baseline": "no divider",
               "alternative": "an uncertain word divider (U+10101) after the break, before 102",
               "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R732: GORILA I 314 (drawing: a filled dot at the top line before 100) and I 315 (normalised '.1 "
                         "]· O ||', the dot not a ten (tabular 102); tabular '.1 ]! 102[', an uncertain divider); GORILA V "
                         "75 has no row for PH 28b; against Younger ('b.1 ] vest. [ 102[', traces, no bullet) and the "
                         "record; HT 25b.1's class (R731)"}],
    "KH10": [{"locus": "line .3 (after token 12)", "baseline": "QA-*118, no divider",
              "alternative": "a partly preserved word divider (U+10101) after QA-*118", "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R732: GORILA III 37 (both copies 'I PA SA JA ' QA *118 ⌞'⌟', the tick in half brackets; the "
                        "drawing III 36 shows stipple after *118); GORILA V 78 has no row for KH 10; against Younger (KH "
                        "10 '.3 I-PA-SA-JA • QA-*118', '.3-4 A-KI-PI-E-TE GRA 90') and the record"}],
    "PKZa15": [{"locus": "token 0 (before JA)", "baseline": "]JA-DI-KI-TE-TE-DU-PU₂-RE[, no divider",
                "alternative": "a word divider (U+10101) between the trace at the break and JA",
                "status": "OPEN_EDITION_VS_YOUNGER",
                "source": "R732: GORILA IV 41 (normalised and tabular '] ' JA DI KI TE TE DU PU2 RE['; apparatus 'Trace de "
                          "signe à gauche, p.-ê. ]JA'; the facsimile shows a short stroke between the edge trace and JA); "
                          "GORILA V 80 has no row for PK Za 15; against Younger (']-• JA-DI-KI-TE-TE-DU-PU₂-RE[', note "
                          "'perhaps ]-JA': his bullet hangs on the break by a hyphen, an unread sign, as at MI 2 'PU-•[') "
                          "and the record"}],
    "HT49a": [{"locus": "line .2 (token 5)", "baseline": "]TA-NA-TI | DIVIDER | 1",
               "alternative": "no divider: ]TA-NA-TI 1", "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R732: GORILA I 93 (normalised '.2 ]TA NA TI ' [', the short raised stroke the numeral 1, as at "
                         ".3 and .4; tabular '.2 ]TA NA TI ... 1[' with no tick); GORILA V 72's rows for HT 49a do not "
                         "touch .2; against Younger ('a.2 ] TA-NA-TI • 1 [') and the record"}],
    "TLZa1": [{"locus": "face b (token 6)", "baseline": "JA-SA-SA-RA-ME | DIVIDER", "alternative": "no divider",
               "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R732: GORILA IV 59 (the continuous copy in standard forms: a space and no mark between ME and U; "
                         "the face copy draws a short vertical stroke under the right end of ME's top bar, which may be "
                         "part of the drawn ME) and IV 58 (the facsimile: no mark between ME and U); GORILA V 80's row for "
                         "TL Za 1 concerns face a only; against Younger ('b: JA-SA-SA-RA-ME • U-NA-KA-NA-[SI') and the "
                         "record"},
              {"locus": "line .2 (token 7)", "baseline": "U-NA-KA-NA (token 8, line .3)",
               "alternative": "U-NA-KA-NA[-SI (SI restored)", "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R732: Younger TL Za 1 ('b: ... U-NA-KA-NA-[SI') against GORILA IV 59 ('U NA KA NA SI[', SI read, "
                         "underdotted), V 167 (10-06-77-06-41 at TL Za 1b) and the record's glyph strings",
               "layer": {"step": "H", "reading": ["U-NA-KA-NA-SI["],
                         "note": "R732 writes GORILA's SI, which the record's glyph strings hold and its token had dropped; "
                                 "the layer encodes no underdot"}}],
    "KH97a": [{"locus": "line .1 (between tokens 0 and 1)", "baseline": "no divider",
               "alternative": "word divider (U+10101), the first edition's comma", "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R732: Andreadaki-Vlasaki and Hallager 2007, 8 (KH97.pdf: '.1 ]RE , A-JA[', a small stroke in the "
                         "drawing) against Younger KH 97 ('.a1 ]RE A-JA [') and SigLA KH 97a"}],
    # ---- R732-17: readings the editions do not share
    "HT115a": [{"locus": "lines .1-.2 (token 6)", "baseline": "RI-TA-MA-NU-WI", "alternative": "RI-SU-MA-NU-WI (SU for TA)",
                "status": "OPEN_EDITION_VS_YOUNGER",
                "source": "R732: GORILA I 189 (normalised .1 ends RI SU MA, the second sign drawn with 58's closed top; "
                          "tabular '.1-2 RI SU MA NU WI 2'), GORILA V 74 (corrigendum: the row redrawn with RI and SU "
                          "underdotted) and V 233 (53-58-80-55-40 at HT 115a.1-2, under sign 58); against Younger ('a.1-2 "
                          "RI-TA-MA-NU-WI 2') and the record"}],
    "HT97b": [{"locus": "token 0", "baseline": "SA-RA₂",
               "alternative": "SA | *332 | E (fraction): GORILA's reading, which the record's transcription stores",
               "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R732: GORILA I 159 (both copies: SA, a sign like 7 with a bar, then 7) and GORILA V 301 (332 "
                         "standing alone, class A, at HT 97b and HT 107.3); the record's transcription (SA A332 A704-E); "
                         "against Younger HT 97 ('b. SA-RA2', both underlined; 'GORILA seems to read SA *332 E "
                         "(fraction)') and the token lists"}],
    "KH83": [{"locus": "line .2 (before token 5)", "baseline": "no sign before 15",
              "alternative": "*401VAS+A (A 650, no code point; the site spells it A401-VAS AB08) before 15",
              "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R732: Younger KH 83 ('.2 ]*401VAS+A {*650} 15', A uncertain; the first adjunct looks like NU or "
                        "PA3) and GORILA V 311 (A 650 at *KH 83.2, asterisked: GORILA III 99's apparatus); against GORILA "
                        "III 99's lines ('.2 ]-15 *401VAS+RU[', tabular '] 15') and the token lists"}],
    "HT128b": [{"locus": "line .1 (token 3)", "baseline": "VIR+[?]-*329", "alternative": "*21F-*329 (OVISf before *329)",
                "status": "OPEN_EDITION_VS_YOUNGER",
                "source": "R732: GORILA V 176 (21f-329 at HT 128b.1) against Younger HT 128 ('b.1 VIR-*329') and every "
                          "field of the record"}],
    "HTWc3024": [{"locus": "token 2", "baseline": "*22F", "alternative": "*21F (OVISf)", "status": "OPEN_EDITION",
                  "source": "R732: Younger HT Wc 3024 ('b: OVISf'), the only edition read (post-GORILA; Hallager 1996 not "
                            "held); every field of the record has *22F"}],
    "THEtab.4": [{"locus": "token 3 (line a.4)", "baseline": "CAP", "alternative": "OVIS, unmarked (Younger: '3, 4. "
                                                                                  "A306=OVIS')",
                  "status": "OPEN_EDITION_VS_YOUNGER",
                  "source": "R732: Younger THE tablet 4 ('a.4 ]OVIS 46['; '3, 4. A306=OVIS', the A 306 reading of Boulotis "
                            "1998, 409, which papers/THE7.pdf n. 26 withdraws) against Boulotis 2008 (papers/THE7.pdf, the "
                            "record's source: OVIS f, AB 21f, with 46; p. 78 and the English summary)",
                  "layer": {"step": "G4", "reading": ["*21F"], "note": "Boulotis 2008's reading (R732-02)"}},
                 {"locus": "token 0 (line a.3)", "baseline": "CAP",
                  "alternative": "OVIS, unmarked (Younger, uncertain: '3, 4. A306=OVIS')",
                  "status": "OPEN_EDITION_VS_YOUNGER",
                  "source": "R732: Younger ('a.3 ]OVIS 7[', OVIS underlined; '3. I see only 3'; '3, 4. A306=OVIS', the A "
                            "306 reading of Boulotis 1998, 409, which papers/THE7.pdf n. 26 withdraws) against Boulotis "
                            "2008 (papers/THE7.pdf p. 78: the numeral 7 with an incomplete ideogram, very probably OVIS AB "
                            "21m; or possibly CAPRA AB 22f or 22m, an alternative recorded in NOTES['editions' "
                            "alternatives (R732)'])",
                  "layer": {"step": "G4", "reading": ["*21M"], "note": "Boulotis 2008's main reading (R732-02)"}}],
    "SYZa3": [{"locus": "between tokens 1 and 2 (the glyph strings' SI LACUNA TE LACUNA SI)",
               "baseline": "SE-KA-NA-SI[ | SI-RU-TE (no TE token)",
               "alternative": "]•-•-• SE-KA-NA-SI [•] TE [ca. 10] SI-RU-TE: three unread signs before SE, and a lost sign "
                              "and TE after SI (SE and TE 'rather doubtful')",
               "status": "OPEN_EDITION",
               "source": "R732: Younger SY Za 3 (the second fragment after ArchEph 2008, 198-9, 205-7, not held); GORILA V "
                         "66-67 prints the first fragment only (A-TA-I-*301-WA[ ca. 20 ]SI-RU-TE); the record's "
                         "parsedInscription and transcription carry the TE; whether SE-KA-NA-SI, the lost sign and TE are "
                         "one group is not settled (the mirror's HTML drops the spacing)"}],
    "HT27b": [{"locus": "line .2 (tokens 7-9)", "baseline": "VIN | DIVIDER | GRA",
               "alternative": "VIN+GRA, one complex sign (A 597 ]131a'120')", "status": "OPEN_EDITION",
               "source": "R732: GORILA V 277 (A 597 ]131a'120' at HT 27b.2.6, drawn with the dot between VIN and GRA) "
                         "against GORILA I 51 (both copies '.2 ]VIN · GRA ·'), Younger ('b.2 ]VINa • GRA • SA 1') and the "
                         "record"},
              {"locus": "line .2 (tokens 17-20)", "baseline": "VIN | DIVIDER | SI | DIVIDER",
               "alternative": "VIN+SI, one complex sign (A 590 ]131a'41')", "status": "OPEN_EDITION",
               "source": "R732: GORILA V 277 (A 590 ]131a'41' at HT 27b.2, drawn ']VIN.SI.') against GORILA I 51, Younger "
                         "('VINa •SI• {*590}[') and the record"}],
    "HT10a": [{"locus": "lines .2a and .2-3 (tokens 14-18)", "baseline": "U-*325-ZA 4 | *301 6 (live)",
               "alternative": "both entries erased (Younger [[U-*325-ZA 4 *301 6]])", "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R732: Younger HT 10 (erasure brackets drawn as images) against GORILA I 21 (both copies live; "
                         "apparatus '.2a ... écrit après DA RE 16 J et peut-être sur [[16 J]]') and every field of the "
                         "record"}],
    "PH(?)31b": [{"locus": "line b.4 (token 26)", "baseline": "RI-RU-MA-TI",
                  "alternative": "[?]-RU-MA-TI (a lost sign before RU; RI only in GORILA V 75's apparatus)",
                  "status": "OPEN_EDITION_VS_YOUNGER",
                  "source": "R732: GORILA I 319 (normalised '.4 [·]![·]-RU MA TI') and V 75 (corrigendum, tabular '[·]-RU "
                            "MA TI'; apparatus 'RI? RU MA TI possible') against Younger PH(?) 31 ('b.4 RI-RU-MA-TI', RI "
                            "underlined; his note on the stroke left of RU) and the record"},
                 {"locus": "line b.5 (token 31)", "baseline": "A-MI-DA-O", "alternative": "]A-MI-DA-O (a break before A)",
                  "status": "OPEN_EDITION_VS_YOUNGER",
                  "source": "R732: GORILA I 319 (tabular '.5 ]A MI DA O') and V 75 (corrigendum '.5 ]A MI DA O') against "
                            "Younger ('b.5 A-MI-DA-O OVISm 1[') and the record"}],
    # ---- R732-14: TY 2 (decision Q5 A): Younger's ligatures and GORILA's other readings, loci on the R732 layer
    "TY2": [{"locus": "lines .1-.6 (the nine sign groups beside a 309 sign)",
             "baseline": "*309X-group, one hyphenated token (309 first)",
             "alternative": "Younger's ligatures: the 309 sign and the group as one complex sign ('*309b+[ ]-34-PU-PI', "
                            "'*309b+[•]+KI+PU', '*309a+DA+PU[ ]', '*309a+JU-KI', '*309a+RI-JU[', '*309c+DA-[•]-JU', "
                            "'*309c+[ ]-RU-KA', '*309a+RI+[ ]-WA-JU', '[ ]*309b+RI-JU')",
             "status": "OPEN_EDITION_VS_YOUNGER",
             "source": _Y76 + " (his logogram column); GORILA V 291 numbers no complex sign of 309 and indexes 309a/b/c as "
                              "isolated logograms (class A [4]); the layer writes GORILA V's structure since R732-14 "
                              "(group | logogram | numeral)"},
            {"locus": "line .2b (tokens 11-12)", "baseline": "*309-DA-PU[",
             "alternative": "[?]-DA-PU-[?] (GORILA: a lost sign before DA and one after PU)",
             "status": "OPEN_EDITION_VS_YOUNGER",
             "source": _Y76 + " ('*309a+DA+PU[ ] 10'); GORILA '[·]-DA-PU-[·] | 309a | 10'",
             "layer": {"step": "H", "reading": ["DA-PU["],
                       "note": "R732-14 sets the group apart from *309 (tokens 11-12); step H marks its break"}},
            {"locus": "line .3a (tokens 15-16)", "baseline": "PA-DA-RU | *309-JU-KI",
             "alternative": "PA-DA-RU | *309+JU-KI (Younger's main reading; his note allows the ligature with "
                            "PA-DA-RU-JU-KI)",
             "status": "OPEN_EDITION_VS_YOUNGER",
             "source": _Y76 + " ('.2-3 | PA-DA-RU | *309a+JU-KI | 100'); GORILA 'PA-DA-RU-JU-KI | 309a | 100'",
             "layer": {"step": "G4", "reading": ["PA-DA-RU-JU-KI", "*309"], "note": "GORILA V 76's .3a (R732-14)"}},
            {"locus": "line .3b (tokens 19-20)", "baseline": "*309-RI-JU[",
             "alternative": "RI-[?]-JU | *309B (GORILA: a lost sign between RI and JU; 309b, underdotted)",
             "status": "OPEN_EDITION_VS_YOUNGER",
             "source": _Y76 + " ('*309a+RI-JU['); GORILA 'RI-[·]-JU | 309b[ ]' and V 291 (309b at TY 2.3b, b underdotted)",
             "layer": {"step": "G4", "reading": ["RI-JU", "*309"], "note": "the record's signs in GORILA V's structure"}},
            {"locus": "line .4 (token 28)", "baseline": "*309C-DA-JU",
             "alternative": "RI-DA-[?]-JU (GORILA: RI, underdotted, before DA)", "status": "OPEN_EDITION_VS_YOUNGER",
             "source": _Y76 + " ('*309c+DA-[•]-JU'); GORILA 'RI-DA-[·]-JU | 309c | 17[ ]'",
             "layer": {"step": "G4", "reading": ["DA-[?]-JU", "*309C"],
                       "note": "the lost sign both editions print (R732-03), in GORILA V's structure"}},
            {"locus": "line .5a (token 32)", "baseline": "*309C-RU-KA",
             "alternative": "RI-RU-KA (GORILA, RI underdotted; the layer's [?] writes Younger's '[ ]')",
             "status": "OPEN_EDITION_VS_YOUNGER",
             "source": _Y76 + " ('*309c+[ ]-RU-KA 30'); GORILA 'RI RU KA | 309c | 30' and V 183 (53-26-77 at TY 2.5, 53 "
                              "underdotted)",
             "layer": {"step": "G4", "reading": ["[?]-RU-KA", "*309C"],
                       "note": "the sign position both editions print, written [?] (the sceptic's correction)"}},
            {"locus": "line .5b (tokens 36-37)", "baseline": "*309-RI-WA-JU",
             "alternative": "RI-DA-WA-JU with *309B (GORILA V; the layer's [?] writes the '[ ]' of Younger and GORILA I "
                            "325)",
             "status": "OPEN_EDITION_VS_YOUNGER",
             "source": _Y76 + " ('*309a+RI+[ ]-WA-JU 160'); GORILA 'RI DA WA JU | 309b | 160' and V 291 (309b at TY 2.5b); "
                              "GORILA I 325 (both copies: 309a with RI, '[ ]', WA)",
             "layer": {"step": "G4", "reading": ["RI-[?]-WA-JU", "*309"],
                       "note": "the sign position both editions print, written [?] (the sceptic's correction)"}}],
    # ---- the two refuted glyph-string items (R732-09): GORILA against Younger
    "KO(?)Zf2": [{"locus": "token 0 (sign 5)", "baseline": "A-RA-KO-KU-ZU-WA-SA-TO-MA-RO-AU-TA-DE-PO-NI-ZA",
                  "alternative": "QA for ZU (A-RA-KO-KU-QA-WA-...): GORILA's reading, which the record's transcription "
                                 "stores",
                  "status": "OPEN_EDITION_VS_YOUNGER",
                  "source": "R732: GORILA IV 159 (tabular copy: sign 5 in 16's form) and GORILA V 172 "
                            "('-81-16-54-31-05-80-02-' at KO(?) Zf 2, under 16; absent from 79's index, V 262); the "
                            "record's transcription; against Younger ('A-RA-KO-KU-ZU-WA-...') and the token lists"}],
    "PHZb5": [{"locus": "token 0 (sign 2)", "baseline": "WA-PI-TI-NA-RA₂",
               "alternative": "WI for PI (WA-WI-TI-NA-RA₂): GORILA's reading (underdotted), which the record's "
                              "transcription stores",
               "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R732: GORILA IV 94 (both copies) and GORILA V 206 ('54-40-37-06-76', 40 underdotted, at PH Zb 5, "
                         "under 40; absent from 39's index, V 204-205); the record's transcription; against Younger "
                         "('WA-PI-TI-NA-RA2', PI uncertain) and the token lists"}],
    # ---- from the sign-reader collation of 2026-10-21 (the user's addition)
    "MA6a": [{"locus": "token 4 (the numeral after HIDE+B)", "baseline": "35", "alternative": "45 (Younger)",
              "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R732: Younger MA 6 ('a.1 *180+B {*602} 45') against GORILA I 275 ('*180+B 35', three tens) and "
                        "every field of the record; the sign-reader collation of 2026-10-21 (" + USER21 + ")"}],
}
# R654 variants that step G4 settles: moved to resolved_variants (R729's and R730's convention), R654's fields unchanged
RESOLVED_VARIANTS = {
    "HT10a": [{"decision": "R652-HT10A", "rows": [["G4", "erased_text_removed", "token 21", "14", "10"]],
               "reading": ["U-*325-ZA", "10"], "glosses": ["U-*325-ZA", "10"], "reads": "superseded_erasure_removed",
               "ref": "R732-07: GORILA I 21 ('.3 U *325 ZA 10 [[4[ ]]') and Younger HT 10 ('a.3 U-*325-ZA 10 [[4 []]', the "
                      "erasure brackets drawn as images) read 10 with an erased 4; neither 14 nor R636's 104 is the "
                      "reading. Younger's commentary ('U-*325-ZA 4 *301 10 was erased and moved, as the total 14 on line "
                      "a.3', after Schoep 2002, 78) contradicts his own transcription column"}],
    "HT17": [{"decision": "R652-HT17", "rows": [["G4", "numeral_as_editions", "token 5", "37", "38"]],
              "reading": ["38"], "glosses": ["38"], "reads": "alternative",
              "ref": "R732-01: GORILA I 35 (.1 'VIN 38', both copies) and Younger HT 17 ('.1 RA-*164a-TI • TE • VIN 38') "
                     "read 38, R654's alternative; every field of the record had 37"}],
}
# inherited variants whose 'layer' reading or locus R732 moves. Each matches exactly one inherited variant (its locus,
# source prefix and, where given, its 'layer' reading), which has no 'note' yet; 'pop' removes its 'layer' entry; 'check'
# names the layer's tokens the note points at
LAYER_UPDATES = [
    {"record": "KH7a", "match": {"locus": "line .1 (tokens 0-1)", "source_prefix": "R730:", "layer_reading": "NE-[?]-KI"},
     "pop": "layer", "check": {0: "]NE-[?]-KI"},
     "note": "R732: R732-04's edge mark writes the break before NE that the glyph field and both of R730's sources print "
             "(GORILA III 29 ']NE-[·]-KI', Younger ']NE-[•]-KI'); the token reads ]NE-[?]-KI, step A's merge with step "
             "H's mark, and the variant's alternative (GORILA V 78's A 641) stays open"},
]
# inherited resolutions whose translatedWords text R732 rewrites (none: R729's six texts, which R731 rewrote, still
# describe the layer, and the annotation pass checks it)
RESOLUTION_UPDATES: dict = {}
FLAGS = {
    "HTZd157+156": ["unread_mark: GORILA IV 135 draws a full-height stroke before WI in all three copies (the tabular "
                    "copy a bare bar, not its numeral '1' and not its divider tick); no source reads it; Younger prints "
                    "one bullet; only the normalised copy has the dot that R731-02 restored as the divider (the facsimile "
                    "and the tabular copy have none)"],
    "KNWc43": ["bracket_token_undetermined: token 0 (a bare lacuna) may be side a's vestigia or the opening bracket of "
               "side b's lost sign (Younger 'a: vestigia | b: [•]'); not in GORILA (V 109's concordance), the first "
               "editions (Brice 1961, Hallager 1996a) not held locally"],
    "MI2": ["token_lines: the token lists hold three line breaks between the lost signs of .3 ([?]-[?] under Q1 A/C, "
            "R732-11) and *401+RA, which GORILA V 57 and Younger set on the same line .3, and none before the ruling and "
            "KA of .4; the glyph strings have the editions' lines (records hygiene)"],
    "PH28b": ["token_lines: the token lists put all five line breaks before the first numeral, so no token line matches "
              "a line of GORILA I 315 (b.1 ]·102, b.2 ]2 and *304 6, b.3 ]6 and the graffito) or of the record's own "
              "glyph strings (parsedInscription 6 lines in the baseline, 5 once R732-12 drops the graffito; "
              "transcription 4 lines) (records hygiene)",
              "non_script_mark: R732 removed token 11 (*811, U+1076E), which renders the graffito GORILA I 315 and "
              "Younger print in double brackets on line .3 (GORILA's apparatus: 'graffito peut-être inscrit lorsque "
              "l'argile était sèche'); the transcription keeps the site's text, and parsedInscription drops it under Q2 "
              "A/B (R732-12)"],
    "PYRWc4": ["glyph_strings_only_sign: both glyph strings end with the site's *829 (U+1076F, an unassigned code point "
               "in Unicode's Linear A block U+10600-U+1077F), side b's logogram, which Younger (the only edition held; "
               "Rehak and Younger 1995 and Hallager 1996, vol. 2: 196-97, not held) calls unknown ('looks like a double "
               "Linear B *141/AURUM'); the token lists omit it"],
    "PYRZb5": ["attribution_disputed: classified as Linear A (AB 04-57) by Olivier 1999, 428-429; Ferrara, Weingarten and "
               "Cadogan 2016 (SMEA NS 2, 95) find possible, and perhaps more convincing, Cretan Hieroglyphic parallels and "
               "transcribe it 025-056 (cf. Petras Hh 016d)"],
    "PKZb?": ["conflated_documents: token 0 (A-PA₃-DI[) is a pithos sherd presented at the AIA meetings of 3 January 2004 "
              "(written retrograde), and tokens 2-3 (RE ¹⁄₃; Younger 'RE B') a conical cup fragment published by Hood "
              "1964; Younger heads both 'PK Zb ?' on one page; the record's images show the conical cup; neither is in "
              "GORILA (V p. 110)"],
    "SAMWa1": ["script_mixed: the cushion-seal impression (Cretan Hieroglyphic 042-019, CHIC #137; Younger 'H: JA-SA "
               "<-SA-RA>', A-SA in his Hieroglyphic commentary) is not Linear A, and <-SA-RA> is his supplement, not on "
               "the object; R732 removed the tokens JA-SA | SA-RA; the incised TE 10 K stays (CHIC: 'Linear A (?)')"],
    "KH79": ["duplicate_record: GORILA V 38-39 joins KH 79 and KH 89 as KH 79+89 (.3 ]-PA-DA-NI; Younger KH 79+89 .3 "
             "]-PA-DA-NI), which the layer also holds as KH79+89 (token 6 ]PA-DA-NI); KH79 keeps GORILA III 95's pre-join "
             "reading of the same signs (]PA-DA[), so readers that keep damaged words (R727) count the pair PA-DA twice"],
}
# the build's other changes to step G4's records, which are not readings (GORILA links: the layer, the build)
_OUTSIDE = {
    "ARKH4a": ["papers/GORILA-Vol3.pdf#page=35", "papers/GORILA-Vol3.pdf#page=37"],
    "HT115b": ["papers/GORILA-Vol1.pdf#page=224", "papers/GORILA-Vol1.pdf#page=226"],
    "HT27b": ["papers/GORILA-Vol1.pdf#page=84", "papers/GORILA-Vol1.pdf#page=86"],
    "KH13": ["papers/GORILA-Vol3.pdf#page=66", "papers/GORILA-Vol3.pdf#page=67"],
    "KH24": ["papers/GORILA-Vol3.pdf#page=80", "papers/GORILA-Vol3.pdf#page=81"],
    "KH6": ["papers/GORILA-Vol3.pdf#page=50", "papers/GORILA-Vol3.pdf#page=51"],
    "KH79": ["papers/GORILA-Vol3.pdf#page=118", "papers/GORILA-Vol3.pdf#page=119"],
    "KH7a": ["papers/GORILA-Vol3.pdf#page=52", "papers/GORILA-Vol3.pdf#page=53"],
    "KH8": ["papers/GORILA-Vol3.pdf#page=56", "papers/GORILA-Vol3.pdf#page=57"],
    "KH83": ["papers/GORILA-Vol3.pdf#page=122", "papers/GORILA-Vol3.pdf#page=123"],
    "KH85": ["papers/GORILA-Vol3.pdf#page=122", "papers/GORILA-Vol3.pdf#page=123"],
    "KHWc2063": ["papers/GORILA-Vol3.pdf#page=162", "papers/GORILA-Vol3.pdf#page=163"],
    "KYZg1": ["papers/GORILA-Vol4.pdf#page=208", "papers/GORILA-Vol4.pdf#page=209"],
    "PKZa11": ["papers/GORILA-Vol4.pdf#page=74", "papers/GORILA-Vol4.pdf#page=75"],
    "PKZa12": ["papers/GORILA-Vol4.pdf#page=78", "papers/GORILA-Vol4.pdf#page=79"],
    "PLZf1": ["papers/GORILA-Vol4.pdf#page=203", "papers/GORILA-Vol4.pdf#page=204"],
    "PSZa2": ["papers/GORILA-Vol4.pdf#page=94", "papers/GORILA-Vol4.pdf#page=95"],
    "THEZb3": ["papers/GORILA-Vol4.pdf#page=145", "papers/GORILA-Vol4.pdf#page=146"],
    "TLZa1": ["papers/GORILA-Vol4.pdf#page=100", "papers/GORILA-Vol4.pdf#page=101"],
    "ZA10a": ["papers/GORILA-Vol3.pdf#page=192", "papers/GORILA-Vol3.pdf#page=193"],
    "ZA10b": ["papers/GORILA-Vol3.pdf#page=192", "papers/GORILA-Vol3.pdf#page=195"],
    "ZA21b": ["papers/GORILA-Vol3.pdf#page=218", "papers/GORILA-Vol3.pdf#page=221"],
    "ZA22": ["papers/GORILA-Vol3.pdf#page=222", "papers/GORILA-Vol3.pdf#page=223"],
    "ZA26a": ["papers/GORILA-Vol3.pdf#page=226", "papers/GORILA-Vol3.pdf#page=227"],
    "ZA26b": ["papers/GORILA-Vol3.pdf#page=226", "papers/GORILA-Vol3.pdf#page=227"],
    "ZA9": ["papers/GORILA-Vol3.pdf#page=190", "papers/GORILA-Vol3.pdf#page=191"],
}
OUTSIDE = {rid: {"imageRightsURL": v} for rid, v in sorted(_OUTSIDE.items())}
# where the layer and PR #14's build differ on purpose, the conventions R732 applies, what it supersedes, and leads; the
# census needs every record whose text differs from the build to be listed in R729's, R730's, R731's or R732's NOTES or
# to carry an R728-R732 open variant
G4_EQUAL_TO_BUILD: list = []
NOTES = {
    "R732 vs PR #14": {
        "records": sorted(set(TEXT) - set(G4_EQUAL_TO_BUILD)),
        "note": "since R732 the layer differs on purpose from PR #14's build in step G4's records (step H's marks set "
                "aside): none of R732's corrections is in the build (PR #14's head, 7bd94cc), which keeps the site's "
                "readings there; R732's upstream lists name a later addition to PR #14 (the readings, the sheep and "
                "goat logograms, word divisions, line breaks, erasures as [[ ]], the glyph-string errors, RA and TE) "
                "and a lost-sign follow-up (the counts and Younger's unread signs); the step H marks, the bracket "
                "tokens, the glyph-string policy and TY 2's structure are the layer's own"},
    "lost signs (R732)": {
        "records": ["HT115b", "HT122a", "HT128b", "HT135b", "HT29", "HT49a", "HT62+73", "HT79+83", "HT93a", "HT95b",
                    "IOZa11", "IOZa12", "IOZa13", "KH7a", "KH90", "KH91", "KN22c", "KNZa18", "KNZa19", "MI2", "PH(?)31a",
                    "PH1a", "PKZa11", "PKZa9", "PLZf1", "TY3a", "ZA22", "ZA4a", "ZA9", "THEZb13", "HT6b", "TY2", "KNWc43",
                    "HT72", "ARKH4a", "PRZa1", "PKZa12", "KAMZb1", "SYZb7"],
        "note": "how the layer writes a lost sign since R732 (the user's decisions Q1 A and Q2 A of 2026-10-21): one [?] "
                "per lost sign in transliteratedWords where R732 read both editions' count (HT 128b, TY 3a, KN Za 18 "
                "twice, HT 122a, HT 135b, MI 2, HT 115b, HT 62 .1, THE Zb 13 and ARKH 4a, and with decision Q3 a "
                "Younger's counts at IO Za 11 and IO Za 12), hyphenated into the word the editions attach it to, or its "
                "own token where they set it apart (KN Za 18's last group, KN Za 19); an unread sign Younger prints in a "
                "group is written the same way (KAM Zb 1, SY Zb 7). The counts are a sample, not a census: elsewhere step "
                "A writes one [?] per detection and step H one per glyph-field lacuna, and such a [?] may still stand "
                "for more than one sign (the screening's unread candidates, e.g. HT 31, HT 6, HT 60, HT 97a, PH 3, PH 8, "
                "ARKH 2, CR Zg 3, HT 42+59, HT 123+124a, MA 10, are not read on GORILA's pages); a "
                "[?] for a gap of unknown length stays where neither edition counts (PR Za 1's TA-NA-SU-TE-[?]-KE: "
                "GORILA IV 48 and Younger 'TE[ ]-KE'; PK Za 12, Younger '2?'). The labels count, and the glyph field keeps "
                "the site's rendering (its lacunae do not count signs; P7). A lacuna token that is only a bracket of the "
                "lost sign is no token (its glyph joins the [?] token), while a bare lacuna token that also stands for a "
                "break the editions print stays (HT 72 token 2, KH 91 token 2), as does KN Wc 43's (flag). A lost-sign "
                "token takes step H's edge marks where its glyph has a lacuna the [?] does not account for (R732-04); the "
                "notation cannot show a break the editions print before a leading [?] or after a final [?] (KN Za 18 "
                "token 0, MI 2, IO Za 13, HT 135b and KH 90's opening breaks, HT 122a's and HT 49a .3's closing ones). "
                "Where the site's strings hold a sign no edition reads (HT 49a's A370 and KI, HT 6b's RE) they take the "
                "reading; elsewhere they "
                "keep the site's lost-sign notation, which parsedInscription completes (decision Q2 A)"},
    "punctuation (R732)": {
        "records": ["HTZd155", "HTZd157+156", "HT132"],
        "note": "GORILA V 80 calls the I-shaped sign of HT Zd 155 and 157 perhaps punctuation in its apparatus, and V 297 "
                "indexes 319 as a punctuation sign (class A [5]) at HT Zd 156 twice in its main text and at HT Zd 155 and "
                "157 in its apparatus; V 180 indexes HT Zd 156's second NE as a punctuation sign too. The remark is about "
                "the sign's function, not its identity: V 297 indexes every one of them under 319, so step C's *904 -> "
                "*319 relabels stand at HT 132, HT Zd 155 and HT Zd 156's two I. At HT Zd 156's first two entries the "
                "stored glyph was itself wrong (NE; R732-01). The layer writes a sign token whatever its function, as "
                "Younger does"},
    "mirrored signs (R732)": {
        "records": ["PRZa1", "TLZa1", "HT6b", "HT103", "PSZa2", "ZA9", "ZA10a", "ZA10b"],
        "note": "the site encodes GORILA's normalised-copy shapes in seven records: a reversed RA, which it writes as "
                "U+10762 (Unicode's A802), in PR Za 1's every field (GORILA IV 47-48 draws PR Za 1c's RA and ME "
                "reversed) and in the transcriptions of HT 6b, HT 103, PS Za 2 and ZA 9 (three times), and a forked-foot "
                "TE, which it writes as U+10760 (A800), in the transcriptions of ZA 10a and ZA 10b; it stores TL Za 1's "
                "reversed RA (GORILA IV 59) and PR Za 1's reversed ME as RA and ME. The tabular copies and GORILA V's "
                "index read RA (60), ME (13) and TE (04). By the user's decision Q6 A the layer writes RA and TE "
                "(R732-10) and encodes no drawn shapes. U+10760-U+10767 also stand elsewhere in the layer as the code "
                "points of other signs (*805 at KH 74 and KH Wc 2054, 2055, 2065; *806 PYR 1; *800 SAM We 4; *801 THE "
                "tab.6; R730's NOTES['A805/A806 labels'] for their labels), which R732 does not touch"},
    "OVIS label (R732)": {
        "records": ["HT38", "KHWc2063", "KHWc2102", "PHWc44"],
        "note": "AB021 standing alone is the OVIS logogram (GORILA V 176: 21, class A [4], at HT 38.2, KH Wc 2063, 2102 "
                "and PH Wc 44; Younger OVIS). The layer labels it QI with the gloss 'sheep', as the site writes KH Wc 2102 "
                "and PH Wc 44, just as NI alone is the fig logogram FIC. R732-02 gives HT 38 and KH Wc 2063 the same "
                "label (P2); the marked signs keep the site's labels *21F (ewe), *21M (ram), *22F (she-goat), *22M "
                "(he-goat) and CAP (goat, the unmarked AB022)"},
    "editions' alternatives (R732)": {
        "records": ["HTZd155", "HTZd157+156", "KNWc26", "HT49a", "HT6b", "HT115b", "HT135b", "THEZb13", "THEtab.4",
                    "HT10a"],
        "note": "readings an edition offers as an alternative and does not print in its text, read in R732; recorded here, "
                "not as open variants, as R731 recorded KN Wc 26's (NOTES['cross-face census']; P3); a sample, not a "
                "census (GORILA's apparatus holds many more): HT Zd 155's and 157's final I perhaps a punctuation sign "
                "(GORILA V 80; V 297 asterisked); HT Zd 156's TA and final K perhaps punctuation signs, JA alone (V 80; V "
                "228 asterisked); KN Wc 26's RU-JA-NI-PI across faces a-b (V 182 asterisked); HT 49a .6 a U-like sign "
                "(GORILA I 93) or a second shape (V 72's apparatus, 'difficiles'); HT 49a .3 SU-KI, SU-TU or SU-PU2, "
                "'difficiles' (V 72's apparatus; KI is GORILA I 93's reading); HT 6b .2-3 RE remodelled (GORILA I 13's "
                "apparatus; V 263 asterisked); HT 115b .4 two four-sign readings ('possibles mais assez douteux', GORILA I "
                "191; Younger 'or: A-I-TI-KI'); HT 135b [·]-*34-TA-NE (GORILA I 231's apparatus and Younger's 'or:'); THE "
                "Zb 13's first sign AB 02+• and its fourth sign as the numeral 100, giving 220 (Karnava and "
                "Nikolakopoulou 2005, 220 n. 23 and 221 n. 30, after J.-P. Olivier); THE tab.4's line a.3, 'or possibly' "
                "CAPRA AB 22f or 22m (Boulotis 2008, 78); HT 10a, Younger's commentary that the total 14 stood on line "
                "a.3 (after Schoep 2002, 78), against his own transcription column; and 15 records where GORILA's "
                "apparatus mentions a possible divider that neither copy prints (the divider census, e.g. HT 6a .2, HT "
                "11a .4, HT 70 .1, ZA 15a, ARKH 5 .1)"},
    "glyph strings (R732)": {
        "records": ["HT10a", "PK1", "PH12a", "PH13a", "PH13c", "PH14a", "PH14b", "HTWa1623", "KHWc2057", "KHWc2033",
                    "HTWa1021bis"],
        "note": "the transcription keeps the physical lineation and order (HT 10a's interlinear line, PK 1's rulings, the "
                "right-to-left PH lames), as at KH 43 (R730); the group transcriptions with superscript members (18 "
                "records) are a site convention that groups by similarity (HT Wa 1623 lists members as *805 whose own "
                "records read *301; KH Wc 2057 leads with *86+*188 where the record reads *337+*188; KH Wc 2033 leads with "
                "*164 where the record reads O); HT Wa 1021bis's A807 is R729's open variant. parsedInscription follows "
                "the decision Q2 A (R732-12): it completes the site's lost-sign notation where the layer reads a lost "
                "sign, and drops the text the token lists no longer hold; the transcription keeps the site's physical "
                "text, erasures included. I2's 257 lacuna-notation differences between the strings and the token lists "
                "were classified, not checked on the pages (a lead)"},
    "normalised-copy divider census": {
        "records": ["HT32", "HT49a", "HT96a", "PH28b", "KH10", "PKZa15", "TLZa1", "PH28a", "HT46a", "ARKH3a", "HT118",
                    "HT87", "HTWc3008"],
        "note": "R732 read GORILA I-V's normalised copies record by record (537 records: every GORILA-linked tablet of "
                "volumes I and III, volumes IV and V, and the 32 nodules and roundels of volume II with a sign group or a "
                "divider; 388 dividers), with the tabular copy, the drawing and V 70-80's corrigenda; a dot or short "
                "stroke counts as a divider only where the tabular copy has no numeral there. 502 records agree, 21 "
                "differ only where an R729-R731 variant is recorded and MA 4b only in its erased face, which step E "
                "removes; 8 open variants in 7 records (R732-16) and HT 96a's two signs (R732-05). Not variants: PH 28a "
                "(only the side of the line break differs; R730-12 keeps a "
                "divider with its word), HT 46a .1 and ARKH 3a .1 (dots V 72 and V 78 withdraw), HT 118, HT 87 and HT Wc "
                "3008 (GORILA's copies disagree; the tabular copy or V's index agrees with the record). Not censused: 836 "
                "single-sign nodules and roundels of vol. II and 106 of vol. III; the 502 'agree' rows were read once"},
    "line-range census": {
        "records": ["KNZc6", "KNZb40", "HT6b", "HT115a", "HT122a", "ARKH4a", "TY2", "HT86b"],
        "note": "R732 scanned GORILA V's index (pp. 137-315) for loci with line ranges: 111 entries (103 main readings, 8 "
                "asterisked) in 70 records; on R731's layer 97 main readings were one token, KN Zb 40 is split (R731's "
                "open variant), HT 86b's is erased text (step B), HT 6b and HT 115a differed in a reading and HT 122a and "
                "ARKH 4a in the number of lost signs. R732 corrects HT 6b (R732-03), HT 122a and ARKH 4a (R732-11), and "
                "records HT 115a as an open variant. Reverse direction: of 146 places where a word token ends a line and "
                "another opens the next with no divider, only KN Zb 40 is one group in GORILA V; of 94 tokens straddling "
                "a transcription line break, all but KN Zc 6 (R732-05) are accounted for. Scan recall about 0.93 per "
                "index entry (339 of 364), and 21 of 21 on six pages read by eye"},
    "records hygiene (R732)": {
        "records": ["KN49", "KHZb98", "MOZb2?", "MOZb3?", "PKZb26", "PKZb?", "THEZb13", "KH97a", "KH99", "KH100",
                    "KHWc2123", "THEtab.4", "PYRZb5", "KH79", "KH79+89", "SAMWa1"],
        "note": "KN 49: Younger's page is headed KN Wa 40 (Macdonald and Schoep 1992, MM IIA: 'the inscription could just "
                "as well be Hieroglyphic'); that KN 49 and KN Wa 40 are one document rests on the site's file mapping and "
                "the matching ']• L['. KH Zb 98 is the 2007 paper's KH Zb 1; its editors lean to Linear A. MO Zb 2? and MO "
                "Zb 3? were announced in KENTRO 10 (2007-2008), p. 3, with no reading printed. PK Zb 26 (TO-PA3-DI) may be "
                "PK Zb ?'s sherd (unverified). KH 79 and KH 79+89 hold the same signs twice: GORILA V 38-39 and Younger "
                "join KH 79 and KH 89, and the layer also keeps KH 79 with GORILA III 95's pre-join reading (a flag; "
                "whether KH 79's token lists should be emptied is the user's call, like decision Q4). SAM Wa 1's seal "
                "impression is Cretan Hieroglyphic (decision Q4 A). Sources held in the lineara.xyz mirror and read in "
                "R732: THEZb13.pdf (Karnava and Nikolakopoulou 2005, the first edition), KH97.pdf (Andreadaki-Vlasaki and "
                "Hallager 2007, the first edition, whose KH 98 and KH 99 are the layer's KH 99 and KH 100), THE7.pdf "
                "(Boulotis 2008, the record's source: THE 7 = the layer's THE tab.4; his preliminary report of 1998 is "
                "not held), PYRZb5.pdf (Ferrara, Weingarten and Cadogan 2016), MOZb2.pdf (KENTRO 10)"},
    "erasure census (R732)": {
        "records": ["HT10a", "KH99", "KHWc2123", "SYZb7", "THEZb3", "THEZb13"],
        "note": "Younger draws erasure brackets as images (openerase/closeerase) on 4 pages (HT 10, KH 99, KH Wc 2123, SY "
                "Zb 7), which R715's text scan missed; R732's census of all 57 erased segments on 44 Younger pages adds "
                "R732-07's corrections. THE Zb 13's [[•-•-04]] is an accident of the wet clay after incision (Karnava and "
                "Nikolakopoulou 2005, 219), not a scribal erasure: the layer writes the two signs as lost (decision Q1 "
                "A) and keeps TE, which the editors read 'although half-erased'"},
    "step H (R732)": {
        "records": ["HT135b", "HT49a", "HT79+83", "IOZa11", "IOZa13", "KH7a", "KH90", "KN22c", "KNZa19", "PKZa9",
                    "ZA4a", "KNZc6", "THEZb13", "TY2"],
        "note": "R732's step H (behind build(with_r732)) keeps R731's rule and adds R732-04's edge marks: a token whose "
                "only damage mark is a lost sign's [?] takes ']' / '[' where its glyph starts / ends with a lacuna the "
                "[?] does not account for (10 rows: HT 135b, HT 49a, HT 79+83, IO Za 11, IO Za 13, KH 7a, KH 90, KN 22c, "
                "PK Za 9, ZA 4a; KN Za 19's ]KE-JU-MI[ comes from R731's rule once R732-03 sets the lost sign apart). "
                "Every other part must be on R731's wide line for a multi-sign token (a syllabic value, NI included, or a "
                "sign written by number; the sceptic's correction), and '+' tokens are excluded. No filter moves: the "
                "tokens already carried [?]. R731's INNER_LOSSES list moves: KN Zc 6's row from token 6 to 7 (R732-05); "
                "THE Zb 13's and TY 2's rows go (step G4 writes their [?]). R731's module stays pinned; this module "
                "carries its own lists (EDGE_ROWS, INNER_LOSSES)"},
    "TY2 (R732)": {
        "records": ["TY2"],
        "note": "GORILA I 325 (1976) drew TY 2's syllabograms on or beside the 309 circles; GORILA V 76 (1985) corrects "
                "the tabular text, setting each sign group in the word column and the 309 sign in the logogram column, "
                "and V 291 indexes all twelve 309 signs as isolated logograms (no complex sign of 309), V 199 the group "
                "[·]-34-50-39 without 309b, V 146 and 183 the group PA-DA-RU-JU-KI (03-01-26-65-67) at TY 2.3. Younger "
                "reads ligatures (his note on .2-3: the ligature may be with PA-DA-RU-JU-KI). R564's *309 family (C28; "
                "'base *309 x12 with syllabic tails') rests on the baseline's hyphenated tokens, which neither edition "
                "prints. V 76 also corrects I 325's 80 to 160 at .5b (the record and Younger have 160). Both editions "
                "print a sign position the record lacks at four places: before KI (.2a), between DA and JU (.4), before "
                "RU (.5a) and between RI and WA (.5b); the layer writes [?] at each (R732-03 and the sceptic's correction), "
                "with GORILA's RI and DA at .5a and .5b as open variants. The structure follows the user's decision Q5 A; "
                "the standard damage filter loses five *309-words and PA-DA-RU and gains two groups, PA-DA-RU-JU-KI and "
                "RI-JU"},
    "superseded (R732)": {
        "records": [],
        "note": "R732's notes supersede, where R732 changes what they describe: R731's NOTES['leads'] for the items R732 "
                "settles (IO Za 11's leading ']' and Younger's three lost signs; PL Zf 1's first lost sign shown twice and "
                "the twelve records of bare lacuna tokens; HT Zd 155-157's I-shaped sign and HT Zd 157+156's *319 and NE; "
                "TL Za 1's SI; PR Za 1's *802; HT 49a's *370; Younger's OVISf and CAPm against *22F and *21M; TY 2's *309 "
                "readings; ARKH 4a's gap, now counted; THE Zb 13's [[•-•-04]]; KH 99's erased sign; KAM Zb 1 and SY Za "
                "3's [•] TE, an open variant; the glyph-string errors; the 'PK Zb ?' record and SAM Wa 1); R731's "
                "NOTES['step H'] and the corpus README where they cite THE Zb 13, ARKH 4a and IO Za 11 as a [?] for more "
                "than one sign; R731's NOTES['R709 part A (R731)'], whose five dividers that step A missed gain a sixth, "
                "HT 115b .4, where the divider of the site's lost-sign notation stands in the transcription only (R731's "
                "NOTES['leads'] had listed HT 115b's transcription '~|~' among the glyph-string-only errors; it is a lost "
                "sign step A missed); R731's INNER_LOSSES; R730's "
                "GORILA_NUMBERS['TY3a'] token 60, which is token 59 on R732's layer. R731's and earlier modules stay "
                "pinned and unedited; R729's, R730's and R731's errata modules read R710's build() and must not be re-run "
                "after R732"},
    "leads (R732)": {
        "records": [],
        "note": "not R732's (no text change): KN Zc 6's line break before NI-JA-NU, which no source prints, and the one "
                "after *34-TI-RI that GORILA IV 121, GORILA V's loci and the record's transcription print (a tested "
                "edit is in the sceptic's report, R732-06's class); KH 79's token lists (a duplicate of KH 79+89; the "
                "user's call); KAM Zb 1's parsedInscription, which keeps the site's DIVIDER LACUNA DIVIDER (an optional "
                "fragment would align it with the token lists); Younger's THE Zb 11, which may describe THE Zb 13's "
                "pithos; the bullets the lost-sign screening flagged but did not read on GORILA's pages (NOTES['lost "
                "signs (R732)']); I2's lacuna-notation differences (NOTES['glyph strings (R732)']); I1's screening of "
                "Younger's bullets in 35 documents (low confidence); HT Zd 157+156's unread stroke before WI (a flag); "
                "the PH(?)31b facsimile's image map, one sign off at boxes 24-27 (upstream); Younger's HT 26 b.3 KI+ME "
                "{*545} against the record's KI+MU (noticed in the sign-reader collation, not checked); the sign "
                "identities read off GORILA's drawings only (KO(?) Zf 2 and PH Zb 5 were GORILA V readings, not errors: "
                "check V's index first); GORILA's apparatus alternatives beyond the sample in NOTES['editions' "
                "alternatives (R732)']; splitting 'PK Zb ?' (decision Q4 A flags it); a notation for a gap of unknown "
                "length"},
}
# the censuses behind R732's changes, as the investigations reported them (inputs not committed)
CENSUS_SUMMARY = {
    "lost_signs": {"bare_lacuna_tokens_beside_a_lost_sign": 14, "records": 12, "joined": 11, "joined_records": 10,
                   "stay": ["HT72 token 2", "KH91 token 2", "KNWc43 token 0"],
                   "counts_both_editions": 10, "count_records": 9, "counts_added_by_the_sceptics": ["ARKH4a"],
                   "counts_younger_alone": ["IOZa11", "IOZa12"], "edge_marks_on_r731_layer": 11},
    "glyph_strings": {"parsedInscription": {"equal": 1595, "differs": 113, "empty": 13},
                      "transcription": {"equal": 575, "differs": 251, "empty": 895},
                      "transcription_lacuna_notation_ops": 213, "parsedInscription_lacuna_notation_ops": 44,
                      "site_error_records": 21},
    "animal_logograms": {"tokens_corrected": 19, "records": 15, "the_tab4": 2,
                         "by_change": {"*22F->*21F": 11, "*22M->*21M": 2, "*21M->*22M": 4, "CAP->QI": 2, "CAP->*21F": 1,
                                       "CAP->*21M": 1},
                         "open_variants": ["HT128b", "HTWc3024", "THEtab.4"]},
    "erasures": {"younger_erased_segments": 57, "younger_pages": 44, "pages_with_image_brackets": 4},
    "normalised_copy_dividers": {"records": 537, "dividers": 388, "agree": 502, "known_variant": 22,
                                 "open_variants": 8, "open_variant_records": 7, "not_variants": 6, "not_censused": 6},
    "line_ranges": {"index_entries": 111, "main_readings": 103, "asterisked": 8, "records": 70, "one_token": 97,
                    "recall": "339 of 364 (about 0.93)"},
    "a80x": {"records_with_A802_or_A800_for_RA_or_TE": 7},
    "source": "R732's investigations (I1-I5) and synthesis (local inputs, not committed), with the sceptics' corrections",
}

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
        if not all(re.fullmatch(r"R732-(0[1-9]|1[0-5])", c) for c in spec["changes"]):
            raise AssertionError(f"{rid}: an unknown change id")
        if not set(spec["after_steps"]) <= {"A", "B", "B2", "C", "E", "G", "G2", "T", "G3"}:
            raise AssertionError(f"{rid}: unknown earlier step")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            if set(v) - {"locus", "baseline", "alternative", "status", "source", "layer"} or not v["source"].startswith(
                    "R732:"):
                raise AssertionError(f"{rid}: an open variant has unknown keys or no 'R732:' source")
            if "layer" in v and (set(v["layer"]) != {"step", "reading", "note"} or not isinstance(v["layer"]["reading"],
                                                                                               list)):
                raise AssertionError(f"{rid}: a 'layer' entry has unknown keys")
    for rid, entries in RESOLVED_VARIANTS.items():
        for e in entries:
            if set(e) != {"decision", "rows", "reading", "glosses", "reads", "ref"} or len(e["reading"]) != len(
                    e["glosses"]) or not all(len(r) == 5 and r[0] == "G4" for r in e["rows"]):
                raise AssertionError(f"{rid}: a resolution has unknown keys or rows of another step")
            if e["reads"] not in ("alternative", "superseded_erasure_removed"):
                raise AssertionError(f"{rid}: unknown 'reads'")
    for u in LAYER_UPDATES:
        if set(u) - {"record", "match", "pop", "check", "note"} or not u["note"].startswith("R732:"):
            raise AssertionError(f"{u['record']}: a layer update has unknown keys or no 'R732:' note")
    if set(OUTSIDE) - set(TEXT):
        raise AssertionError("OUTSIDE names a record step G4 does not touch")
    for k, n in NOTES.items():
        if set(n) != {"records", "note"} or not isinstance(n["records"], list):
            raise AssertionError(f"NOTES[{k!r}]: each note names its records and its text")
    if len(WIDE_LINE) != 59 or any(r not in TEXT and r not in ("HT79+83", "IOZa13", "KH90", "PKZa9", "ZA4a")
                                   for r, _ in EDGE_ROWS):
        raise AssertionError("step H's tables are inconsistent")


_check_tables()


# ---------------------------------------------------------------------------- the step

def in_step(rec: dict) -> bool:
    """The three token lists have the same length, with dividers and line breaks at the same indices (R731's test)."""
    lists = [rec.get(f) or [] for f in LISTS]
    if len({len(x) for x in lists}) > 1:
        return False
    return all(len({x[k] == mark for x in lists}) == 1 for mark in (DIVIDER, NL) for k in range(len(lists[0])))


def _simulate(rid: str, rec: dict):
    """One G4 record's edits and fragments run on copies, in order: (lists, strings, failures). An empty old fragment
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
    return lists, strings, bad


def record_guards(rid: str, rec: dict) -> list:
    """The failures of one G4 record against the tokens and fragments its edits expect (empty when all hold)."""
    return _simulate(rid, rec)[2]


def guards(base: dict) -> list:
    """The baseline-anchored G4 records (after_steps []): every edit's expected baseline tokens and fragments. The other
    records are guarded inside R710's build, where step G4 runs."""
    bad = []
    for rid in sorted(TEXT):
        if not TEXT[rid]["after_steps"]:
            bad += record_guards(rid, base[rid]) if rid in base else [f"{rid}: not in the baseline"]
    return bad


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's G4 corrections in place. Returns the log entries [(kind, locus, before, after, ref)]; a
    parsedInscription and transcription with the same fragment list share one row, as in R728-R731; a string row's kind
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


def provenance(rid: str, n_before: int) -> list:
    """For a G4 record whose transliteratedWords had n_before tokens before G4: for each token after G4, the set of
    earlier token indices it comes from (an edit that keeps the count maps one to one; any other gives each new token
    the whole replaced slice, so that moved tokens are followed too)."""
    prov = [{i} for i in range(n_before)]
    for kind, fields, i, before, after in TEXT[rid]["edits"]:
        if "transliteratedWords" not in fields or len(before) == len(after):
            continue
        merged = set().union(*prov[i:i + len(before)]) if before else set()
        prov[i:i + len(before)] = [set(merged) for _ in after]
    return prov


# ---------------------------------------------------------------------------- R732's annotation pass

def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _variant(d) -> dict:
    """An R654 decision as R710 records an open variant."""
    return {"locus": d.locus, "baseline": d.baseline, "alternative": d.alternative, "status": d.status, "source": d.source}


def _layer_entry(rid: str, lay: dict, corpus: dict, log_rows: list, r731) -> dict:
    """R732's own 'layer' entry, checked as R730 and R731 check theirs: a row of its step holds the reading (as a run of
    tokens), and the reading occurs once in transliteratedWords."""
    after = " ".join(lay["reading"])
    if not r731._row_holds(log_rows, rid, lay["step"], show(lay["reading"]), exact=False):
        raise AssertionError(f"R732 {rid}: no step {lay['step']} row holds {after!r}")
    if not r731._occurs_once(corpus[rid].get("transliteratedWords") or [], lay["reading"]):
        raise AssertionError(f"R732 {rid}: {after!r} does not occur once in transliteratedWords")
    return {"round": "R732", "step": lay["step"], "reading": after, "note": lay["note"]}


def _r731_resolution_text(rid: str, res: dict, corpus: dict, r729) -> str | None:
    """The translatedWords text R731 wrote for one of R729's resolutions, recomputed on `corpus` (None where the reading
    does not occur once)."""
    e = next((x for x in r729.RESOLVED_VARIANTS.get(rid, []) if x["decision"] == res["decision"]), None)
    if e is None:
        return None
    tw, trw = corpus[rid].get("transliteratedWords") or [], corpus[rid].get("translatedWords") or []
    n = len(e["reading"])
    pos = [i for i in range(len(tw) - n + 1) if tw[i:i + n] == e["reading"]]
    if len(pos) != 1 or len(trw) != len(tw):
        return None
    return "in step since R731's step T: " + "; ".join(f"'{g}' for {t}" for g, t in zip(trw[pos[0]:pos[0] + n],
                                                                                         e["reading"]))


def annotate(corpus: dict, variants: dict, resolved: dict, flags: dict, log_rows: list, held: dict, decisions: list,
             r729=None, r730=None, r731=None):
    """R732's annotation pass, run by R710's build after R732's step H. The inherited variants, resolutions and flags come
    from R731's tail, run on a copy of the corpus forked after step G3. Every inherited 'layer' entry and resolution is
    re-checked against the new transliteratedWords and change log, as its round checked it (R729's six resolutions, whose
    translatedWords text R731 rewrote, by that text), and so are the tokens and held marks R731's LAYER_UPDATES point at;
    a failure must be covered by LAYER_UPDATES or RESOLUTION_UPDATES, which are then applied, and any other failure
    raises, as does an update that covers nothing. Moves the R654 variants step G4 settles to resolved_variants, and adds
    R732's open variants (their 'layer' entries checked) and flags. Returns (variants, resolved, flags)."""
    r729 = r729 or _load_mod("r729_for_r732", "analysis/r729_open_items_errata.py")
    r730 = r730 or _load_mod("r730_for_r732", "analysis/r730_complex_signs_errata.py")
    r731 = r731 or _load_mod("r731_for_r732", "analysis/r731_open_leads_errata.py")
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    resolved = {k: copy.deepcopy(v) for k, v in resolved.items()}
    flags = {k: list(v) for k, v in flags.items()}
    rows = {tuple(r[:6]) for r in log_rows}
    dec = {d.decision_id: d for d in decisions}
    # 1. the inherited entries, re-checked
    layer_fail = []
    for rid in sorted(set(variants) | set(resolved)):
        for x in variants.get(rid, []) + resolved.get(rid, []):
            if "layer" in x and not r731._layer_holds(rid, x["layer"], corpus, log_rows):
                layer_fail.append((rid, x["locus"], x["layer"]["reading"]))
    covered = {(u["record"], u["match"]["locus"], u["match"]["layer_reading"]) for u in LAYER_UPDATES
               if u.get("pop") == "layer"}
    stray = [f for f in layer_fail if f not in covered]
    if stray:
        raise AssertionError(f"R732: inherited 'layer' entries fail on the new layer: {stray}")
    unused = sorted(covered - set(layer_fail))
    if unused:
        raise AssertionError(f"R732: a layer update pops an entry that still holds: {unused}")
    for rid in sorted(resolved):
        for x in resolved[rid]:
            res = x["resolution"]
            bad = r731._resolution_failures(rid, res, corpus, rows, r729, r730)
            if res["round"] == "R729" and res["translatedWords"].startswith("in step since R731's step T: "):
                bad = [b for b in bad if "(legacy)" not in b]        # step T put the gloss in step (R731)
                if _r731_resolution_text(rid, res, corpus, r729) != res["translatedWords"]:
                    bad.append(f"{rid}: R731's translatedWords text no longer describes the layer")
            if bad and RESOLUTION_UPDATES.get(rid, {}).get("decision") != res["decision"]:
                raise AssertionError(f"R732: an inherited resolution fails on the new layer: {bad}")
    for u in r731.LAYER_UPDATES:                                     # R731's notes point at tokens and held marks
        tw = corpus[u["record"]].get("transliteratedWords") or []
        bad = [i for i, tok in u.get("check", {}).items() if i >= len(tw) or tw[i] != tok]
        if "held" in u and held.get((u["record"], u["held"]["token"])) != (u["held"]["label"], u["held"]["mark"]):
            bad.append("held")
        if bad:
            raise AssertionError(f"R732: R731's note on {u['record']} no longer points at its tokens ({bad})")
    # 2. the updates
    for u in LAYER_UPDATES:
        rid, m = u["record"], u["match"]
        hits = [x for x in variants.get(rid, []) if x.get("locus") == m["locus"]
                and x.get("source", "").startswith(m["source_prefix"])
                and ("layer_reading" not in m or x.get("layer", {}).get("reading") == m["layer_reading"])]
        if len(hits) != 1 or "note" in hits[0]:
            raise AssertionError(f"R732 {rid}: the variant at {m['locus']!r} is not open exactly once without a note")
        tw = corpus[rid].get("transliteratedWords") or []
        for i, tok in u.get("check", {}).items():
            if tw[i] != tok:
                raise AssertionError(f"R732 {rid}: token {i} is {tw[i]!r}, not {tok!r}")
        if u.get("pop"):
            hits[0].pop(u["pop"])
        hits[0]["note"] = u["note"]
    # 3. the R654 variants step G4 settles
    for rid, entries in sorted(RESOLVED_VARIANTS.items()):
        for e in entries:
            d = dec[e["decision"]]
            v = _variant(d)
            if d.record_id != rid or d.decision_class != "OPEN_VARIANT":
                raise AssertionError(f"R732 {rid}: {e['decision']} is not an open variant of this record")
            hits = [x for x in variants.get(rid, []) if {k: x.get(k) for k in v} == v]
            if len(hits) != 1:
                raise AssertionError(f"R732 {rid}: {e['decision']} is not open exactly once")
            for step, *row in e["rows"]:
                if (rid, step, *row) not in rows:
                    raise AssertionError(f"R732 {rid}: the step {step} row {row} is not in the change log")
            tw, trw = corpus[rid].get("transliteratedWords") or [], corpus[rid].get("translatedWords") or []
            n = len(e["reading"])
            pos = [i for i in range(len(tw) - n + 1) if tw[i:i + n] == e["reading"]]
            if len(pos) != 1 or trw[pos[0]:pos[0] + n] != e["glosses"]:
                raise AssertionError(f"R732 {rid}: the reading does not occur once with its glosses")
            hit = hits[0]
            variants[rid].remove(hit)
            if not variants[rid]:
                del variants[rid]
            resolved.setdefault(rid, []).append({**hit, "resolution": {
                "round": "R732", "decision": e["decision"], "step": ", ".join(r[0] for r in e["rows"]),
                "reading": " ".join(e["reading"]), "reads": e["reads"], "ref": e["ref"],
                "translatedWords": "in step since R732's step G4: " + "; ".join(
                    f"'{g}' for {t}" for g, t in zip(e["glosses"], e["reading"]))}})
    # 4. R732's own variants and flags
    for rid, vs in OPEN_VARIANTS.items():
        if rid not in corpus:
            raise AssertionError(f"R732: open variant on {rid}, which is not a record")
        for v in vs:
            v = copy.deepcopy(v)
            if "layer" in v:
                v["layer"] = _layer_entry(rid, v["layer"], corpus, log_rows, r731)
            variants[rid] = variants.get(rid, []) + [v]
    for rid, fl in FLAGS.items():
        if rid not in corpus:
            raise AssertionError(f"R732: a flag on {rid}, which is not a record")
        flags[rid] = flags.get(rid, []) + list(fl)
    return variants, resolved, flags


# ---------------------------------------------------------------------------- censuses

def read_build(path: Path) -> dict:
    """The PR build's inscriptions map, parsed with the repository's reader (tools/lineara_js_to_json.py)."""
    spec = importlib.util.spec_from_file_location("lineara_js_to_json_r732", ROOT / "tools" / "lineara_js_to_json.py")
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
    if any(v.get("source", "").startswith(("R728:", "R729:", "R730:", "R731:", "R732:"))
           for v in (layer[rid].get("r710") or {}).get("open_variants", [])):
        why.append("open_variant")
    return why


def build_check(layer: dict, build: dict, undo: dict, notes: dict) -> dict:
    """Step G4's records in the regenerated layer against the PR build (transliteratedWords without step H's marks),
    and the other fields in which the build differs from the layer in G4's records."""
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
    return {"text": text, "equal_to_build": sorted(rid for rid, t in text.items() if t["equal"]),
            "other_fields_moved_by_the_build": other, "other_fields_as_recorded": other == OUTSIDE,
            "unexplained": [rid for rid, t in text.items() if not t["equal"] and not t["explained_by"]]}


def census(base: dict, build: dict, layer: dict, undo: dict, notes: dict) -> dict:
    """Every record whose text differs from the PR build (step H's marks set aside): whether the build changes it against
    the baseline, the layer's correction classes, and what explains the difference. A record that differs must be listed
    in R729's, R730's, R731's or R732's NOTES or carry an R728-R732 open variant."""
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


def _strip_lost(tok: str) -> str:
    """A label with its [?] parts and edge marks removed (a word with a lost sign keeps the word's gloss)."""
    parts = [p.lstrip("]").rstrip("[") for p in tok.split("-")]
    return "-".join(p for p in parts if p != LOST)


def translated_words_residue(base: dict, layer: dict, undo: dict, r731) -> dict:
    """R731's census, extended to step G4: every record's three token lists (none is expected out of step), and, in the
    records an earlier step corrected (F, G and G2 aside, which set translatedWords themselves), the tokens that step
    changed in place while translatedWords keeps the baseline's gloss: a relabel that keeps the site's gloss by design
    (step C, step G3), a word with a lost sign that keeps the word's gloss (step G4: its label without the [?] parts is
    the baseline's), or a stale gloss (none is expected)."""
    fixes = {"*319": "*904", "*559": "*560"}
    g3_relabels = {(rid, before[0][0], after[0][0]) for rid, spec in r731.TEXT.items()
                   for _, fields, _, before, after in spec["edits"] if fields == TL and len(before) == len(after) == 1}
    out_of_step = sorted(rid for rid, rec in layer.items() if not in_step(rec))
    stale, design = {}, {"C": [], "G3": [], "G4": []}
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


def step_h_rows(pre_rows: list, rows: list, pre_held: dict, held: dict) -> dict:
    """Step H on R731's layer against R732's, counted by (record, token before H): the rows that go and come with step G4,
    the edge marks R732-04 adds, and the withheld marks by label on both layers."""
    old = collections.Counter((r[0], r[4], r[5]) for r in pre_rows if r[1] == "H")
    new = collections.Counter((r[0], r[4], r[5]) for r in rows if r[1] == "H")
    edge = [(r[0], int(r[3].split()[1]), r[4], r[5]) for r in rows if r[1] == "H" and r[6] == EDGE_REF]
    gone, added = old - new, new - old
    lab_pre = collections.Counter(tok for tok, _ in pre_held.values())
    lab_new = collections.Counter(tok for tok, _ in held.values())
    return {"r731_rows": sum(old.values()), "r732_rows": sum(new.values()), "edge_rows": len(edge),
            "edge": [list(x) for x in edge],
            "gone": sorted(list(x) for x in gone.elements()),
            "added": sorted(list(x) for x in added.elements() if (x[0], x[1], x[2]) not in
                            {(e[0], e[2], e[3]) for e in edge}),
            "withheld": [sum(lab_pre.values()), sum(lab_new.values())],
            "withheld_labels_moved": {k: [lab_pre.get(k, 0), lab_new.get(k, 0)] for k in sorted(set(lab_pre) | set(lab_new))
                                      if lab_pre.get(k, 0) != lab_new.get(k, 0)}}


def inner_losses(rows: list) -> list:
    """Step H's rows by R731's rule (edge marks aside) that keep a [?] inside a word: (record, token index)."""
    return [(r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] != EDGE_REF and "-[?]-" in r[5]]


def bare_lacuna_census(layer: dict) -> list:
    """Tokens that are a bare lacuna (transliteratedWords LACUNA) beside a token that carries [?]: (record, index)."""
    out = []
    for rid, rec in sorted(layer.items()):
        tw = rec.get("transliteratedWords") or []
        for i, t in enumerate(tw):
            if t == LACUNA and ((i > 0 and LOST in tw[i - 1]) or (i + 1 < len(tw) and LOST in tw[i + 1])):
                out.append([rid, i])
    return out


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
    """The records whose glyph-string class moves between two censuses of the same records: now equal, now empty, now
    differing (a record that is neither differing nor empty is equal)."""
    not_equal = {k: set(c["differing_records"]) | set(c["empty_records"]) for k, c in (("b", before), ("a", after))}
    return {"now_equal": sorted(not_equal["b"] - not_equal["a"]),
            "now_empty": sorted(set(after["empty_records"]) - set(before["empty_records"])),
            "now_differing": sorted(set(after["differing_records"]) - set(before["differing_records"]))}


ANIMALS = ("*21F", "*21M", "*22F", "*22M", "CAP", "QI")


def animal_census(layer: dict) -> dict:
    """The sheep and goat logograms standing alone in transliteratedWords, by label."""
    c = collections.Counter(t for rec in layer.values() for t in (rec.get("transliteratedWords") or []) if t in ANIMALS)
    return {k: c.get(k, 0) for k in ANIMALS}


def _norm_group(s: str) -> str:
    """GORILA V's group notation as the layer's labels write it: [.] one lost sign, [..] two; edge marks dropped;
    subscript digits as digits (GORILA's PA3, the layer's PA₃)."""
    s = s.replace("[..]", LOST + "-" + LOST).replace("[.]", LOST).replace("[··]", LOST + "-" + LOST).replace("[·]", LOST)
    s = s.translate(str.maketrans({"₂": "2", "₃": "3"}))
    return "-".join(p.lstrip("]").rstrip("[") for p in s.strip().split("-") if p.strip("[]"))


def line_range_census(rows: list, pre: dict, layer: dict, undo: dict, undo_pre: dict) -> dict:
    """The line-range census (GORILA V's sign groups with line ranges, classified by I5 on R731's layer) mapped through
    step G4's provenance onto the new layer: each main reading's tokens (step H's marks set aside); where they are R731's,
    I5's class stands, and where step G4 moves them, the new token is classified again (one token that reads GORILA V's
    group, lost-sign counts compared and edge marks set aside; one token that differs; split; removed)."""
    out = {"main_readings": 0, "by_state": {}, "moved": [], "aliases": {}}
    states_pre, states_new = collections.Counter(), collections.Counter()
    for r in rows:
        if r["asterisked"]:
            continue
        out["main_readings"] += 1
        rid = r["record"]
        group = _norm_group(r["gorila_v_group"])
        if rid not in pre:                                # the census's key for a record the layer names otherwise
            m = re.search(r"record (\S+?):", r["note"])
            if not m or m.group(1) not in pre:
                raise AssertionError(f"line-range census: {rid} is not a record")
            out["aliases"][rid] = rid = m.group(1)
        olds = [int(x) for x in re.findall(r"\[(\d+)\]", r["layer_tokens"])]
        if not olds and r["layer_state"] != "removed_erased":   # no index given: the token that reads the group
            tw0 = pre[rid]["transliteratedWords"]
            olds = [i for i, t in enumerate(tw0) if _norm_group(undo_pre.get((rid, i), t)) == group][:1]
        idx = olds
        if rid in TEXT and olds:
            prov = provenance(rid, len(pre[rid]["transliteratedWords"]))
            idx = sorted({n for n, p in enumerate(prov) for o in olds if o in p})

        def words_of(rec, tokens, und):
            return [und.get((rid, i), rec["transliteratedWords"][i]) for i in tokens
                    if rec["transliteratedWords"][i] not in (NL, DIVIDER)]
        w0, w1 = words_of(pre[rid], olds, undo_pre), words_of(layer[rid], idx, undo)
        s0 = r["layer_state"]
        if w1 == w0:
            s1 = s0
        elif not w1:
            s1 = "removed_erased"
        elif len(w1) > 1:
            s1 = "split"
        else:
            s1 = "one_token" if _norm_group(w1[0]) == group else "one_token_differs"
        states_pre[s0] += 1
        states_new[s1] += 1
        if (s0, w0) != (s1, w1):
            out["moved"].append({"locus": r["locus"], "record": rid, "gorila_v_group": r["gorila_v_group"],
                                 "r731": [s0, w0], "r732": [s1, w1]})
    out["by_state"] = {"r731": dict(sorted(states_pre.items())), "r732": dict(sorted(states_new.items()))}
    return out


def divider_census(rows: list, layer: dict) -> dict:
    """The normalised-copy divider census against the new layer's annotations: every record whose proposal is an open
    variant carries an R732 variant, and every record whose difference is already recorded carries an earlier variant or
    a correction (MA 4b: step E removed the erased face)."""
    missing = []
    n_open = n_known = 0
    for r in rows:
        ann = layer.get(r["record"], {}).get("r710") or {}
        ov = ann.get("open_variants", [])
        if r["proposal"].startswith("OPEN_VARIANT"):
            n_open += 1
            if not any(v["source"].startswith("R732:") for v in ov):
                missing.append(r["record"])
        elif r["class"] == "KNOWN_OPEN_VARIANT":
            n_known += 1
            if not ov and not [c for c in ann.get("corrections", []) if c not in ("M", "H")]:
                missing.append(r["record"])
    return {"rows": len(rows), "open_variant_rows": n_open, "known_variant_rows": n_known, "missing": missing}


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
    w("R732 -- R731'S OPEN LEADS AND THE TWO CENSUSES IT DID NOT DO, AS DATA (post hoc)")
    w("=" * 78)
    w()
    bad = guards(base)
    anchored = [rid for rid in sorted(TEXT) if not TEXT[rid]["after_steps"]]
    w(f"GUARDS   {len(anchored)} baseline-anchored G4 records: {'all hold' if not bad else 'FAIL: ' + '; '.join(bad)}; "
      f"the {len(TEXT) - len(anchored)} others are guarded inside R710's build")
    if bad:
        raise SystemExit("the baseline differs from the tokens R732 was written against")
    r710 = _load_mod("r710_for_r732", "analysis/r710_current_corpus.py")
    _, layer, log, *_ = r710.build()
    pre, pre_log = r710.build(with_r732=False)[1:3]                 # R731's layer
    undo, undo_pre = h_undo(log.rows), h_undo(pre_log.rows)
    rows_g4 = [r for r in log.rows if r[1] == "G4"]
    by_change = collections.Counter(c for spec in TEXT.values() for c in spec["changes"])
    w(f"STEP G4  {len(TEXT)} records, {len(rows_g4)} rows; records by change group: " + ", ".join(
        f"{k} {v}" for k, v in sorted(by_change.items())))
    for rid in sorted(TEXT):
        for _, _, kind, locus, before, after, _ in [r for r in rows_g4 if r[0] == rid]:
            w(f"  {rid:<12} {kind:<38} {locus:<36} '{before}' -> '{after}'".replace("\n", "/").replace(LACUNA, "#"))
        w(f"               {', '.join(TEXT[rid]['changes'])}; tokens {len(pre[rid]['words'])} -> "
          f"{len(layer[rid]['words'])}")
    w()
    hr = step_h_rows(pre_log.rows, log.rows, pre_log.held, log.held)
    inner = inner_losses(log.rows)
    w(f"STEP H   rows {hr['r731_rows']} -> {hr['r732_rows']}; R732-04's edge marks {hr['edge_rows']}: " + "; ".join(
        f"{a} token {i}: {b} -> {c}" for a, i, b, c in hr["edge"]))
    w(f"         {len(hr['gone'])} rows go with step G4's edits: " + "; ".join(f"{a} {b} -> {c}" for a, b, c in hr["gone"]))
    w(f"         {len(hr['added'])} rows come with them: " + "; ".join(f"{a} {b} -> {c}" for a, b, c in hr["added"]))
    w(f"         withheld marks (R731's wide line) {hr['withheld'][0]} -> {hr['withheld'][1]}; labels that move: " +
      ", ".join(f"{k} {a} -> {b}" for k, (a, b) in hr["withheld_labels_moved"].items()))
    w(f"         rows by R731's rule with a [?] inside a word (INNER_LOSSES): " + ", ".join(f"{a} {i}" for a, i in inner))
    if sorted(tuple(x[:2]) for x in hr["edge"]) != sorted(EDGE_ROWS) or sorted(inner) != sorted(INNER_LOSSES):
        raise SystemExit("step H's edge marks or inner losses are not the recorded ones")
    w()
    bl_pre, bl = bare_lacuna_census(pre), bare_lacuna_census(layer)
    w(f"LOST SIGNS bare lacuna tokens beside a [?] token: {len(bl_pre)} in {len({r for r, _ in bl_pre})} records -> "
      f"{len(bl)} in {len({r for r, _ in bl})} ({', '.join(f'{r} {i}' for r, i in bl)})")
    gs_pre, gs = glyph_string_census(pre), glyph_string_census(layer)
    gs_moves = glyph_string_moves(gs_pre, gs)
    w(f"GLYPH STRINGS parsedInscription equal to the concatenated glyph tokens / differs / empty: {gs_pre['equal']} / "
      f"{gs_pre['differs']} / {gs_pre['empty']} -> {gs['equal']} / {gs['differs']} / {gs['empty']}; " + "; ".join(
          f"{k.replace('_', ' ')}: {', '.join(v) or 'none'}" for k, v in gs_moves.items()))
    an_pre, an = animal_census(pre), animal_census(layer)
    w("ANIMALS  sheep and goat logograms standing alone: " + ", ".join(f"{k} {an_pre[k]} -> {an[k]}" for k in ANIMALS))
    r731 = r710.r731
    res = translated_words_residue(base, layer, undo, r731)
    w(f"TRANSLATEDWORDS records out of step: {res['n_out_of_step']}; stale glosses: {res['n_stale_in_place']}; kept by "
      f"design: " + "; ".join(f"{k} {', '.join(v)}" for k, v in res["kept_by_design"].items()))
    if res["n_out_of_step"] or res["n_stale_in_place"]:
        raise SystemExit("a record's token lists are out of step, or a gloss is stale")
    w()
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    lr_rows, dv_rows = _read_tsv(LINE_RANGE_TSV), _read_tsv(DIVIDER_CENSUS_TSV)
    if lr_rows is not None:
        lrc = line_range_census(lr_rows, pre, layer, undo, undo_pre)
        lrc["input_sha256"] = text_sha(LINE_RANGE_TSV)
    else:
        lrc = prev.get("line_range_census")
        w(f"LINE-RANGE CENSUS not present ({LINE_RANGE_TSV.name}); the recorded census stands")
    if lrc:
        w(f"LINE RANGES (GORILA V's sign groups across lines, {lrc['main_readings']} main readings): R731 "
          f"{lrc['by_state']['r731']} -> R732 {lrc['by_state']['r732']}; moved: " + "; ".join(
              f"{m['record']} {m['gorila_v_group']}: {m['r731'][0]} -> {m['r732'][0]} {' | '.join(m['r732'][1])}"
              for m in lrc["moved"]))
    if dv_rows is not None:
        dvc = divider_census(dv_rows, layer)
        dvc["input_sha256"] = text_sha(DIVIDER_CENSUS_TSV)
        if dvc["missing"]:
            raise SystemExit(f"the divider census names records without their variant: {dvc['missing']}")
    else:
        dvc = prev.get("divider_census")
        w(f"DIVIDER CENSUS not present ({DIVIDER_CENSUS_TSV.name}); the recorded census stands")
    if dvc:
        w(f"DIVIDERS (GORILA's normalised copies, {dvc['rows']} rows): {dvc['open_variant_rows']} rows proposing an open "
          f"variant and {dvc['known_variant_rows']} with a known one, each carried by its record: {not dvc['missing']}")
    w()
    ann = {rid: rec["r710"] for rid, rec in layer.items() if "r710" in rec}
    n_open = sum(len(a.get("open_variants", [])) for a in ann.values())
    n_open_recs = sum(1 for a in ann.values() if a.get("open_variants"))
    n_ov = sum(len(v) for v in OPEN_VARIANTS.values())
    w(f"OPEN VARIANTS (R732: {n_ov} in {len(OPEN_VARIANTS)} records; not applied):")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            lay = f"; layer, step {v['layer']['step']}: {' '.join(v['layer']['reading'])}" if "layer" in v else ""
            w(f"  {rid:<11} {v['locus']}: {v['baseline']} (kept) / {v['alternative']} ({v['status']}{lay})")
    w("RESOLVED (R654's variants step G4 settles): " + "; ".join(
        f"{rid} {e['decision']} -> {' '.join(e['reading'])} ({e['reads']})" for rid, es in RESOLVED_VARIANTS.items()
        for e in es))
    w("LAYER UPDATES: " + "; ".join(f"{u['record']} {u['match']['locus']}" + (" ('layer' removed)" if u.get("pop") else "")
                                    for u in LAYER_UPDATES))
    w(f"FLAGS    {', '.join(sorted(FLAGS))}")
    w(f"LAYER    open variants {n_open} in {n_open_recs} records; resolved "
      f"{sum(len(a.get('resolved_variants', [])) for a in ann.values())} in "
      f"{sum(1 for a in ann.values() if a.get('resolved_variants'))} records; flags on "
      f"{', '.join(sorted(rid for rid, a in ann.items() if a.get('flags')))}")
    layer_json = json.dumps(layer, ensure_ascii=False, indent=0) + "\n"           # R710's serialisation
    committed = CURRENT.exists() and CURRENT.read_text(encoding="utf-8") == layer_json
    layer_sha = hashlib.sha256(layer_json.encode("utf-8")).hexdigest()
    w(f"         R710's build sha256 {layer_sha[:16]}...; the committed layer is this build: {committed}")
    w()
    notes = {**{f"R729 {k}": v for k, v in r710.r729.NOTES.items()},
             **{f"R730 {k}": v for k, v in r710.r730.NOTES.items()},
             **{f"R731 {k}": v for k, v in r731.NOTES.items()}, **NOTES}
    check = cen = None
    if BUILD.exists() and hashlib.sha256(BUILD.read_bytes()).hexdigest() == BUILD_SHA256:
        build = read_build(BUILD)
        check = build_check(layer, build, undo, notes)
        cen = census(base, build, layer, undo, notes)
        if (check["unexplained"] or cen["unexplained"] or check["equal_to_build"] != G4_EQUAL_TO_BUILD
                or not check["other_fields_as_recorded"]):
            raise SystemExit("the layer differs from the PR build where nothing explains it")
    else:
        w(f"PR BUILD not present ({BUILD.name}, sha256 {BUILD_SHA256[:16]}...); the recorded check stands")
        check, cen = prev.get("build_check"), prev.get("census")
    if check:
        w(f"PR BUILD sha256 {BUILD_SHA256[:16]}...: step G4's records equal to the build: "
          f"{', '.join(check['equal_to_build']) or 'none'}; the other {len(check['text']) - len(check['equal_to_build'])} "
          f"differ, each explained; other fields the build moves in G4's records (GORILA links) are the recorded ones: "
          f"{check['other_fields_as_recorded']}")
    if cen:
        w(f"CENSUS   the layer's text differs from the build in {len(cen['differs'])} records (step H's marks set aside); "
          f"{len(cen['build_changes_baseline'])} of them are records the build changes; equal: {cen['equal_to_build']}")
        for k, v in sorted(cen["by_class"].items()):
            w(f"  classes {k}: {len(v)}")
        w(f"  unexplained: {', '.join(cen['unexplained']) or 'none'}")
    w()
    for k, note in NOTES.items():
        w(f"NOTE {k}: {note['note']}")
    result = {"round": "r732", "post_hoc": True, "build_sha256": BUILD_SHA256,
              "decisions": "the user's decisions of 2026-10-21, all as recommended: Q1 A (one [?] per lost sign where "
                           "both editions agree on the count, and bracket-only lacuna tokens joined to their [?]); Q2 A "
                           "(parsedInscription completes the lost-sign notation and drops the text the token lists no "
                           "longer hold; the transcription keeps the site's text); Q3 a (correct Younger-only records "
                           "where they misrender his notation); Q4 A (SAM Wa 1's JA-SA | SA-RA and PH 28b's *811 leave "
                           "the token lists, with flags; flags on PK Zb ? and PYR Zb 5); Q5 A (TY 2 in GORILA V's "
                           "structure); Q6 A (RA and TE for A802 and A800); and two additions from the sign-reader "
                           "collation (PH(?)31b token 31 *22M -> *21M; MA 6a's 35 against Younger's 45, an open variant)",
              "text": TEXT, "step_h_rule": {"wide_line": sorted(WIDE_LINE), "numbered": NUMBERED.pattern,
                                            "edge_ref": EDGE_REF, "edge_rows": EDGE_ROWS, "inner_losses": INNER_LOSSES},
              "open_variants": OPEN_VARIANTS, "resolved_variants": RESOLVED_VARIANTS, "layer_updates": LAYER_UPDATES,
              "resolution_updates": RESOLUTION_UPDATES, "flags": FLAGS, "notes": NOTES, "outside": OUTSIDE,
              "census_summary": CENSUS_SUMMARY,
              "g4_rows": [list(r) for r in rows_g4],
              "g4_records": {rid: {f: layer[rid].get(f) for f in TEXT_FIELDS} for rid in sorted(TEXT)},
              "step_h": {**hr, "inner_losses": inner},
              "lost_signs": {"bare_lacuna_r731": bl_pre, "bare_lacuna_r732": bl},
              "glyph_strings": {"r731": gs_pre, "r732": gs, "moves": gs_moves}, "animals": {"r731": an_pre, "r732": an},
              "translated_words": res, "line_range_census": lrc, "divider_census": dvc,
              "build_check": check, "census": cen,
              "layer": {"sha256": layer_sha, "committed": committed, "open_variants": n_open,
                        "open_variant_records": n_open_recs},
              "input_hashes": {"baseline": text_sha(BASELINE),
                               "r732_module": text_sha(ROOT / "analysis" / "r732_fields_round_errata.py")}}
    result = _jsonable(result)                                            # tuples as lists, as the report stores them
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
